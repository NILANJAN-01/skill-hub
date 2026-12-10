"""Tests for install_rules.py: dry run, install, update in place, remove, the hook and refusals."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import install_rules  # noqa: E402

HAS_GIT = shutil.which("git") is not None


def run(*args):
    """Run the command line quietly; return (exit code, stdout)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = install_rules.main(list(args))
    return code, out.getvalue()


def text(path):
    """The file's text."""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class InstallRules(unittest.TestCase):
    """Writing the rules block and the checker into a project."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, name):
        return os.path.join(self.project, name)

    def test_dry_run_writes_nothing(self):
        code, out = run("install", "--project", self.project)
        self.assertEqual(code, 0)
        self.assertIn("dry run", out)
        self.assertEqual(os.listdir(self.project), [])

    def test_install_creates_agents_md_and_copies_checker(self):
        run("install", "--project", self.project, "--yes")
        agents = text(self.path("AGENTS.md"))
        self.assertIn(install_rules.START, agents)
        self.assertIn("python tools/review_check.py scan", agents)
        self.assertNotIn("{check}", agents)
        self.assertIn(install_rules.CHECKER_MARK, text(self.path("tools/review_check.py")))

    def test_other_agent_files_get_the_block_unless_they_point_at_agents_md(self):
        os.makedirs(self.path(".github"))
        with open(self.path("GEMINI.md"), "w", encoding="utf-8") as fh:
            fh.write("# Gemini rules\n\nUse tabs.\n")
        with open(self.path(".github/copilot-instructions.md"), "w", encoding="utf-8") as fh:
            fh.write("See AGENTS.md for all rules.\n")
        run("install", "--project", self.project, "--yes")
        gemini = text(self.path("GEMINI.md"))
        self.assertTrue(gemini.startswith("# Gemini rules\n\nUse tabs.\n"))
        self.assertIn(install_rules.START, gemini)
        self.assertNotIn(install_rules.START, text(self.path(".github/copilot-instructions.md")))

    def test_rerun_is_idempotent_and_remove_restores(self):
        with open(self.path("AGENTS.md"), "w", encoding="utf-8") as fh:
            fh.write("# Team rules\n\nBe kind.\n")
        run("install", "--project", self.project, "--yes")
        code, out = run("install", "--project", self.project, "--yes")
        self.assertIn("nothing to do", out)
        self.assertEqual(text(self.path("AGENTS.md")).count(install_rules.START), 1)
        run("remove", "--project", self.project, "--yes")
        self.assertEqual(text(self.path("AGENTS.md")), "# Team rules\n\nBe kind.\n")

    def test_foreign_checker_is_not_overwritten(self):
        os.makedirs(self.path("tools"))
        with open(self.path("tools/review_check.py"), "w", encoding="utf-8") as fh:
            fh.write("print('mine')\n")
        with self.assertRaises(SystemExit):
            run("install", "--project", self.project, "--yes")
        self.assertEqual(text(self.path("tools/review_check.py")), "print('mine')\n")
        run("install", "--project", self.project, "--vendor", "scripts", "--yes")
        self.assertIn("python scripts/review_check.py scan", text(self.path("AGENTS.md")))

    def test_status(self):
        run("install", "--project", self.project, "--yes")
        code, out = run("status", "--project", self.project)
        self.assertIn("has the readability rules", out)
        self.assertIn("present", out)

    def test_missing_project(self):
        self.assertEqual(run("install", "--project", self.path("nope"))[0], 2)


@unittest.skipUnless(HAS_GIT, "git is not installed")
class Hook(unittest.TestCase):
    """The pre-commit hook."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = self.tmp.name
        subprocess.run(["git", "init", "-q"], cwd=self.project, check=True)
        self.hook = os.path.join(self.project, ".git", "hooks", "pre-commit")

    def tearDown(self):
        self.tmp.cleanup()

    def test_hook_install_and_remove(self):
        run("install", "--project", self.project, "--hook", "--yes")
        hook = text(self.hook)
        self.assertIn(install_rules.HOOK_MARK, hook)
        self.assertIn("tools/review_check.py\" scan --staged --only safe --no-call-map --fail-on safe", hook)
        run("remove", "--project", self.project, "--hook", "--yes")
        self.assertFalse(os.path.exists(self.hook))

    def test_foreign_hook_is_kept(self):
        os.makedirs(os.path.dirname(self.hook), exist_ok=True)
        with open(self.hook, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\nnpm test\n")
        code, out = run("install", "--project", self.project, "--hook", "--yes")
        self.assertIn("was not written by this script", out)
        self.assertEqual(text(self.hook), "#!/bin/sh\nnpm test\n")


if __name__ == "__main__":
    unittest.main()
