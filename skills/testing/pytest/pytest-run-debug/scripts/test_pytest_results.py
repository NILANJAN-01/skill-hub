import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pytest_results as r  # noqa: E402

FIX = HERE / "fixtures"  # reports written by a real pytest 9.2 run


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        return r.main(list(args)), out.getvalue()


class RealReports(unittest.TestCase):
    def check(self, name):
        code, out = run(str(FIX / name), "--json")
        self.assertEqual(code, 1)
        return {f["id"]: f for f in json.loads(out)["failures"]}

    def test_kinds_and_node_ids_in_both_formats(self):
        expected = {
            "tests/test_import.py": "collection",
            "tests/test_broken.py::TestBroken::test_needs_missing_fixture": "missing-fixture",
            "tests/test_broken.py::TestBroken::test_fixture_setup_fails": "setup-error",
            "tests/test_broken.py::TestBroken::test_wrong_total": "assertion",
            "tests/test_broken.py::test_type_error[1]": "exception",
            "tests/test_broken.py::test_unexpected_pass": "strict-xpass",
        }
        for name in ("broken.xml", "broken-xunit2.xml"):
            with self.subTest(report=name):
                self.assertEqual({i: f["kind"] for i, f in self.check(name).items()}, expected)

    def test_causes_say_what_happened(self):
        found = self.check("broken.xml")
        self.assertIn("nosuchpackage", found["tests/test_import.py"]["cause"])
        self.assertIn("no_such_fixture", found["tests/test_broken.py::TestBroken::test_needs_missing_fixture"]["cause"])
        self.assertIn("localhost:5432", found["tests/test_broken.py::TestBroken::test_fixture_setup_fails"]["cause"])

    def test_flaky_across_runs_and_all_passed(self):
        passing = ('<testsuites><testsuite><testcase classname="tests.test_broken" name="test_unexpected_pass"/>'
                   "</testsuite></testsuites>")
        with tempfile.TemporaryDirectory() as tmp:
            ok = Path(tmp, "ok.xml")
            ok.write_text(passing, encoding="utf-8")
            self.assertEqual(run(str(ok))[0], 0)
            _, out = run(str(ok), str(FIX / "broken.xml"), "--json")
        self.assertEqual(json.loads(out)["flaky"], ["tests/test_broken.py::test_unexpected_pass"])

    def test_nothing_readable(self):
        self.assertEqual(run("no-such-report.xml")[0], 2)


if __name__ == "__main__":
    unittest.main()
