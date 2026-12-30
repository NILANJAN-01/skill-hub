import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import docker_audit as d  # noqa: E402

BAD = """FROM node
ARG NPM_TOKEN
ENV DB_PASSWORD=hunter2 TOKEN_FILE=/run/x
COPY . .
RUN npm ci
RUN apt-get install -y \\
    # a comment inside
    curl
ADD config.json /app/
COPY .env /app/
CMD node server.js
"""


def rules(text):
    return [(f["rule"], f["line"]) for f in d.audit_source(text)]


class Audit(unittest.TestCase):
    def test_bad_file(self):
        self.assertEqual(sorted(rules(BAD), key=lambda r: (r[1], r[0])), [
            ("runs-as-root", 1), ("unversioned-base", 1), ("secret-in-image", 2), ("secret-in-image", 3),
            ("install-after-copy", 4), ("apt-lists-kept", 6), ("apt-without-update", 6),
            ("add-instead-of-copy", 9), ("secret-in-image", 10), ("shell-form", 11)])

    def test_the_example_in_the_skill_is_clean(self):
        text = (HERE.parent / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(rules(re.search(r"```dockerfile\n(.*?)```", text, re.S).group(1)), [])

    def test_stages_registries_and_users(self):
        self.assertEqual(rules("FROM reg.io:5000/a/b:1 AS base\nUSER app\nFROM base\nRUN x\n"), [])
        self.assertEqual(rules("FROM reg.io:5000/a/b\nUSER 1000:1000\n"), [("unversioned-base", 1)])
        self.assertEqual(rules("FROM a:1\nUSER app\nUSER root\n"), [("runs-as-root", 3)])
        self.assertEqual(rules("FROM scratch\nUSER 1\nCOPY --from=x . .\n"), [])

    def test_cache_mounts_and_global_tools_are_fine(self):
        self.assertEqual(rules("FROM a:1\nRUN --mount=type=cache,id=x,target=/var/lib/apt apt-get install -y git\n"
                               "COPY . .\nRUN npm i -g corepack\nUSER app\n"), [])

    def test_here_document_is_part_of_run(self):
        text = "FROM a:1\nRUN <<EOF\napt-get update\napt-get install -y curl\nrm -rf /var/lib/apt/lists/*\nEOF\nUSER app\n"
        self.assertEqual(rules(text), [])


class Command(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            return d.main(list(args)), out.getvalue()

    def test_ignore_file_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_main(tmp)[0], 2)
            (Path(tmp) / "Dockerfile").write_text("FROM a:1\nCOPY x y\nUSER app\n", encoding="utf-8")
            self.assertIn("no-dockerignore", self.run_main(tmp)[1])
            (Path(tmp) / ".dockerignore").write_text(".git\n", encoding="utf-8")
            self.assertEqual(self.run_main(tmp, "--fail-on", "warn")[0], 0)
            (Path(tmp) / "Dockerfile").write_text(BAD, encoding="utf-8")
            self.assertEqual(self.run_main(tmp, "--fail-on", "error")[0], 1)


if __name__ == "__main__":
    unittest.main()
