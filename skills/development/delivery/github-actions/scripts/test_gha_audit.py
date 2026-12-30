import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gha_audit as g  # noqa: E402

SHA = "a" * 40
BAD = """name: x
on: pull_request_target
jobs:
  build:
    runs-on: ubuntu-latest
    permissions: write-all
    steps:
      - uses: actions/checkout@v7
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - uses: someone/thing@main
      - run: echo "${{ github.event.pull_request.title }}"
      - run: |
          curl -H "${{ secrets.TOKEN }}" https://example.com
          echo ${{ github.head_ref }}
"""
GOOD = f"""name: x
on: pull_request
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@{SHA} # v7
      - uses: ./.github/actions/local
      - env:
          TITLE: ${{{{ github.event.pull_request.title }}}}
        run: |
          # ${{{{ github.event.pull_request.title }}}} in a comment is harmless to report
          echo "$TITLE" "${{{{ github.sha }}}}"
  shared:
    uses: org/repo/.github/workflows/x.yml@{SHA}
"""


def rules(text):
    return [(f["rule"], f["line"]) for f in g.audit_source(text)]


class Audit(unittest.TestCase):
    def test_bad_workflow(self):
        self.assertEqual(rules(BAD), [
            ("no-timeout", 4), ("write-all", 6), ("unpinned-action", 8), ("untrusted-checkout", 10),
            ("unpinned-action", 11), ("script-injection", 12), ("secret-in-script", 14), ("script-injection", 15)])

    def test_good_workflow_is_clean(self):
        self.assertEqual(rules(GOOD), [])

    def test_missing_permissions(self):
        self.assertIn(("no-permissions", 1), rules(GOOD.replace("permissions:\n  contents: read\n", "")))

    def test_step_timeout_is_not_a_job_timeout(self):
        text = GOOD.replace("    timeout-minutes: 5\n", "").replace("      - uses: ./", "      - timeout-minutes: 5\n        uses: ./")
        self.assertEqual([r for r, _ in rules(text)], ["no-timeout"])


class Command(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            return g.main(list(args)), out.getvalue()

    def test_repository_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, ".github", "workflows")
            folder.mkdir(parents=True)
            (folder / "ci.yml").write_text(BAD, encoding="utf-8")
            code, out = self.run_main(tmp, "--json")
            self.assertEqual((code, json.loads(out)["files"]), (0, 1))
            self.assertEqual(self.run_main(tmp, "--fail-on", "error")[0], 1)
            (folder / "ci.yml").write_text(GOOD, encoding="utf-8")
            self.assertEqual(self.run_main(tmp, "--fail-on", "warn")[0], 0)
            self.assertEqual(self.run_main(tmp + "/none")[0], 2)


if __name__ == "__main__":
    unittest.main()
