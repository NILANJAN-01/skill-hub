import json
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_examples as ve  # noqa: E402

BASH = ve.find_bash()


def problems(markdown):
    return ve.verify([("sample", markdown)], BASH)["sample"]["problems"]


class Mark(unittest.TestCase):
    def test_only_skills_with_run_examples_are_marked(self):
        self.assertTrue(ve.is_verified("git-x", "```bash\ngit status\n```\n"))
        self.assertFalse(ve.is_verified("git-x", "```sh\ngit push\n```\n"))
        self.assertFalse(ve.is_verified("adb-x", "```bash\nadb devices\n```\n"))

    def test_catalog_marks_match(self):
        catalog = json.loads((ve.ROOT / "catalog.json").read_text(encoding="utf-8"))
        for s in catalog["skills"]:
            text = (ve.ROOT / s["path"] / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(bool(s.get("examples_verified")), ve.is_verified(s["name"], text), s["name"])


@unittest.skipUnless(BASH and shutil.which("git"), "needs git and bash")
class Examples(unittest.TestCase):
    def test_working_example_passes(self):
        self.assertEqual(problems("```bash\ngit status -sb\ngit log --oneline -2\n```\n"), [])

    def test_unknown_option_is_reported(self):
        self.assertTrue(problems("```bash\ngit status --no-such-flag\n```\n"))

    def test_failing_command_is_reported(self):
        self.assertTrue(problems("```bash\ngit switch nowhere\necho done\n```\n"))

    def test_expected_conflict_is_accepted(self):
        self.assertEqual(problems("```bash\ngit merge topic    # conflicts\ngit merge --abort\n```\n"), [])

    def test_line_marked_failing_must_fail(self):
        found = problems("```bash\ngit status    # fails\n```\n")
        self.assertIn("marked as failing", found[0])

    def test_sh_block_is_only_syntax_checked(self):
        result = ve.verify([("sample", "```sh\nsudo reboot\n```\n```sh\nif then\n```\n")], BASH)["sample"]
        self.assertEqual((result["run"], result["syntax"], len(result["problems"])), (0, 2, 1))

    def test_blocks_do_not_share_state(self):
        text = "```bash\ngit switch -c once\n```\n```bash\ngit switch -c once\n```\n"
        self.assertEqual(problems(text), [])


if __name__ == "__main__":
    unittest.main()
