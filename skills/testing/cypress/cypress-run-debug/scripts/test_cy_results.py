import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cy_results as r  # noqa: E402

FIX = HERE / "fixtures"  # reports written by a real Cypress 16.5.0 run


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        return r.main(list(args)), out.getvalue()


class RealReports(unittest.TestCase):
    def test_each_failure_is_classified_with_its_line(self):
        code, out = run(str(FIX / "broken.xml"), "--json")
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(sorted(f["kind"] for f in data["failures"]),
                         ["assertion", "element-not-found", "removed-api", "removed-api", "request-never-happened"])
        first = next(f for f in data["failures"] if f["kind"] == "element-not-found")
        self.assertEqual(first["at"], "cypress/e2e/broken.cy.js:4")
        self.assertEqual(data["rerun"], 'npx cypress run --spec "cypress/e2e/broken.cy.js"')

    def test_folder_totals_and_text(self):
        code, out = run(str(FIX))
        self.assertEqual(code, 1)
        self.assertIn("7 test(s): 2 passed, 5 failed, 0 skipped", out)

    def test_all_passed(self):
        self.assertEqual(run(str(FIX / "passing.xml"))[0], 0)

    def test_nothing_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "bad.xml").write_text("<not xml", encoding="utf-8")
            self.assertEqual(run(tmp)[0], 2)


if __name__ == "__main__":
    unittest.main()
