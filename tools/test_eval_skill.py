"""Tests for eval_skill.py with a fake agent: no network, no cost."""
import argparse
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_skill as e  # noqa: E402

# Writes answer.txt only when it can see the skill, and tries to leave a file for the other arm.
AGENT = """import pathlib, sys
sys.stdin.read()
seen = pathlib.Path("skills/demo/SKILL.md").exists()
pathlib.Path("answer.txt").write_text("right" if seen and not pathlib.Path("leak").exists() else "wrong")
pathlib.Path("leak").write_text("x")
"""
CHECK = """import json, pathlib, sys
p = pathlib.Path(sys.argv[1]) / "answer.txt"
print(json.dumps([{"name": "answer", "ok": p.exists() and p.read_text() == "right"}]))
"""


class Verdicts(unittest.TestCase):
    def test_verdict(self):
        self.assertEqual(e.verdict((0, 5), (5, 5)), "helps")
        self.assertEqual(e.verdict((5, 5), (0, 5)), "hurts")
        self.assertEqual(e.verdict((5, 5), (5, 5)), "too easy")
        self.assertEqual(e.verdict((2, 5), (2, 5)), "no gain")
        self.assertEqual(e.verdict((3, 5), (4, 5)), "no gain")
        self.assertEqual(e.verdict((1, 2), (2, 2)), "inconclusive")     # too few runs to say anything
        self.assertEqual(e.verdict((0, 0), (5, 5)), "inconclusive")

    def test_chance_matches_known_values(self):
        self.assertAlmostEqual(e.chance(0, 3, 3, 3), 1 / 20)
        self.assertAlmostEqual(e.chance(5, 5, 5, 5), 1.0)


class Runs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.case = base / "cases" / "demo" / "one"
        for rel, text in (("workspace/a.txt", "a"), ("solution/answer.txt", "right"), ("prompt.txt", "do it"),
                          ("check.py", CHECK)):
            (self.case / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.case / rel).write_text(text, encoding="utf-8")
        self.skill = base / "demo"
        self.skill.mkdir()
        (self.skill / "SKILL.md").write_text("skill", encoding="utf-8")
        self.agent = base / "agent.py"
        self.agent.write_text(AGENT, encoding="utf-8")
        for name, value in (("CASES", base / "cases"), ("RESULTS", base / "results"),
                            ("skill_dirs", lambda: [self.skill])):
            patcher = mock.patch.object(e, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_eval(self, *argv):
        ap = argparse.ArgumentParser()
        e.add_arguments(ap)
        command = f'"{Path(sys.executable).as_posix()}" "{self.agent.as_posix()}"'
        args = ap.parse_args(["demo", "--agent-cmd", command, "--skills-dir", "skills", "--model-name", "fake", *argv])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = e.run(args)
        return code, out.getvalue()

    def test_measures_both_arms_in_separate_folders(self):
        code, _ = self.run_eval("--yes", "--trials", "3")
        self.assertEqual(code, 0)
        result = json.loads((e.RESULTS / "demo.json").read_text(encoding="utf-8"))
        self.assertEqual([result["arms"][a]["passed"] for a in e.ARMS], [0, 3])
        self.assertEqual((result["status"], result["errors"]), ("helps", 0))
        self.assertEqual(sorted(p.name for p in (self.case / "workspace").iterdir()), ["a.txt"])
        self.assertEqual(e.catalog_status(self.skill)["status"], "helps")
        (self.skill / "SKILL.md").write_text("changed", encoding="utf-8")
        self.assertEqual(e.catalog_status(self.skill)["status"], "outdated")

    def test_nothing_runs_without_yes(self):
        code, out = self.run_eval()
        self.assertEqual(code, 0)
        self.assertIn("Nothing was run", out)
        self.assertFalse(e.RESULTS.exists())

    def test_a_broken_agent_is_an_error_not_a_failed_task(self):
        self.agent.write_text("raise SystemExit(3)", encoding="utf-8")
        _, out = self.run_eval("--yes", "--trials", "1")
        self.assertIn("nothing recorded", out)
        self.assertFalse((e.RESULTS / "demo.json").exists())

    def test_check_cases_finds_a_check_that_proves_nothing(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(e.check_cases(["demo"]), 0)
            (self.case / "check.py").write_text('print(\'[{"name": "x", "ok": true}]\')', encoding="utf-8")
            self.assertEqual(e.check_cases(["demo"]), 1)

    def test_hash_is_the_same_on_every_system(self):
        """Linux and Windows order 'SKILL.md' and 'references' differently; the hash must not depend on it."""
        (self.skill / "a.md").write_text("a", encoding="utf-8")
        expected = hashlib.sha256(b"SKILL.mdskilla.mda").hexdigest()[:16]
        self.assertEqual(e.content_hash(self.skill), expected)

    def test_never_measured(self):
        self.assertEqual(e.catalog_status(self.skill), {})


if __name__ == "__main__":
    unittest.main()
