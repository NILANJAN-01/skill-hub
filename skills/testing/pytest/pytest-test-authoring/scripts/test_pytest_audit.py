import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pytest_audit as a  # noqa: E402

FIX = HERE / "fixtures"


def audit(name):
    return a.audit_source(name, (FIX / name).read_text(encoding="utf-8"))


class Audit(unittest.TestCase):
    def test_every_rule(self):
        found = {(f["rule"], f["test"]) for f in audit("sample_bad.py")}
        self.assertEqual(found, {
            ("shadowed-test", "test_total"), ("tuple-assert", "test_total"), ("no-assert", "test_runs_only"),
            ("returns-value", "test_returns"), ("sleep", "test_slow"), ("environ-write", "test_slow"),
            ("broad-raises", "test_slow"), ("swallowed-error", "test_slow"), ("missing-reason", "test_later"),
            ("uncollected-class", "TestCart")})

    def test_good_suite_is_clean(self):
        self.assertEqual(audit("sample_good.py"), [])

    def test_helpers_in_conftest_are_not_tests(self):
        self.assertEqual(a.audit_source("conftest.py", "def test_helper():\n    pass\n"), [])


class Command(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            return a.main(list(args)), out.getvalue()

    def test_exit_codes_and_unreadable_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "test_a.py").write_text("def test_x():\n    assert (1, 2)\n", encoding="utf-8")
            Path(tmp, "test_b.py").write_text("def (:\n", encoding="utf-8")
            self.assertEqual(self.run_main(tmp)[0], 0)
            code, out = self.run_main(tmp, "--fail-on", "error")
        self.assertEqual(code, 1)
        self.assertIn("not read:", out)
        self.assertEqual(self.run_main("no-such-folder")[0], 2)


if __name__ == "__main__":
    unittest.main()
