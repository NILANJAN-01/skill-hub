import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import route as r  # noqa: E402


def make_skill(root: Path, name: str, desc: str, compat: str = "") -> None:
    d = root / name
    d.mkdir(parents=True)
    c = f"compatibility: {compat}\n" if compat else ""
    (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {desc}\n{c}---\n\n# {name}\n", encoding="utf-8")


class Stemming(unittest.TestCase):
    def test_word_forms_share_a_stem(self):
        self.assertEqual(len({r.stem(w) for w in ("rebase", "rebases", "rebasing", "rebased")}), 1)
        self.assertEqual(r.stem("merge"), r.stem("merging"))
        self.assertEqual(r.stem("commits"), "commit")

    def test_rebase_reaches_the_rebasing_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            make_skill(root, "git-rebasing", "Rebase a branch onto another. Use when handling rebasing.")
            make_skill(root, "git-branch-management", "List, rename and delete git branches such as main.")
            reg = r.scan([str(root)], defaults=False)
            self.assertEqual(r.match("rebase my feature branch onto main", reg, {})[0]["skill"], "git-rebasing")


class NestedLayout(unittest.TestCase):
    def test_scan_finds_skills_in_area_and_group_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            make_skill(root, "flat-skill", "A flat skill. Use when testing.")
            make_skill(root / "testing" / "libs", "nested-skill", "A nested skill. Use when testing.")
            make_skill(root / "a" / "b" / "c", "too-deep", "Too deep. Use when testing.")
            reg = r.scan([str(root)], defaults=False)
            self.assertEqual(sorted(reg), ["flat-skill", "nested-skill"])


def registry(tmp: str) -> dict:
    root = Path(tmp) / "skills"
    make_skill(root, "android-logcat-analyzer", "Analyse Android logcat output, crashes, ANRs and bugreports")
    make_skill(root, "professional-writing", "Write blog posts, CVs, cover letters and technical documents")
    make_skill(root, "image-inspector", "Inspect an image or screenshot: colours, OCR text, size", "Needs ffmpeg-not-really")
    return r.scan([str(root)], defaults=False)


HUB_SKILLS = HERE.parents[3]


@unittest.skipUnless((HUB_SKILLS / "generic" / "ai-efficiency" / "token-optimizer" / "SKILL.md").is_file(),
                     "needs the skill-hub checkout")
class TokenSkillsRouting(unittest.TestCase):
    """The three token skills overlap; each prompt must reach the one that does the job."""

    CASES = {
        "reduce my token usage": "token-optimizer",
        "show me a token usage dashboard": "token-optimizer",
        "how many tokens did I use this week": "token-optimizer",
        "what skills did I use this week": "token-optimizer",
        "which skills do I use most": "token-optimizer",
        "this build log is huge, find the error": "token-optimizer",
        "shrink this json response": "token-optimizer",
        "give me an outline of this big file": "token-optimizer",
        "where did my tokens go": "token-optimizer",
        "I keep hitting the usage limit": "ai-token-saver",
        "how many tokens did the yt-lecture-overview skill save": "skill-token-meter",
        "find a skill for docker": "find-skills",
    }

    def test_token_prompts(self):
        reg = r.scan([str(HUB_SKILLS)], defaults=False)
        hints = r.load_hints()
        for prompt, skill in self.CASES.items():
            with self.subTest(prompt=prompt):
                part = r.route(prompt, reg, hints)["parts"][0]
                self.assertEqual(part["skill"], skill)
                self.assertNotEqual(part["confidence"], "low")


@unittest.skipUnless((HUB_SKILLS / "development" / "code-quality" / "code-documentation" / "SKILL.md").is_file(),
                     "needs the skill-hub checkout")
class DocumentationRouting(unittest.TestCase):
    """Writing documentation, judging one comment and drawing architecture go to different skills."""

    CASES = {
        "add proper comments to every function and class in my code": "code-documentation",
        "document this repository so new developers understand it": "code-documentation",
        "which functions have no docstring": "code-documentation",
        "this variable name is confusing, review my comment": "obvious-code",
        "generate architecture diagrams for this repo": "repo-architecture",
    }

    def test_documentation_prompts(self):
        reg = r.scan([str(HUB_SKILLS)], defaults=False)
        hints = r.load_hints()
        for prompt, skill in self.CASES.items():
            with self.subTest(prompt=prompt):
                self.assertEqual(r.route(prompt, reg, hints)["parts"][0]["skill"], skill)


@unittest.skipUnless((HUB_SKILLS / "testing" / "pytest" / "pytest-run-debug" / "SKILL.md").is_file(),
                     "needs the skill-hub checkout")
class CypressAndPytestRouting(unittest.TestCase):
    """Writing tests and explaining a failed run go to different skills."""

    CASES = {
        "write a cypress test for the login page": "cypress-test-authoring",
        "our cypress run failed in CI": "cypress-run-debug",
        "organise our pytest suite with conftest fixtures": "pytest-test-authoring",
        "pytest failed in CI with fixture not found": "pytest-run-debug",
        "write unit tests for cart.py and run them with pytest": "python-unit-test",
    }

    def test_prompts(self):
        reg = r.scan([str(HUB_SKILLS)], defaults=False)
        hints = r.load_hints()
        for prompt, skill in self.CASES.items():
            with self.subTest(prompt=prompt):
                self.assertEqual(r.route(prompt, reg, hints)["parts"][0]["skill"], skill)


class Stack(unittest.TestCase):
    """The project's own tools decide between rival skills."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, rel, text=""):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_detects_from_names_and_manifests(self):
        self.write("package.json", '{"devDependencies": {"@playwright/test": "1"}}')
        self.write("app/build.gradle.kts", 'plugins { id("com.android.application") }')
        self.write("app/src/Main.kt")
        self.assertEqual(r.detect_stack(self.root), {"web", "playwright", "gradle", "android", "kotlin"})

    def test_detects_delivery_files(self):
        self.write(".github/workflows/ci.yml")
        self.write("Dockerfile")
        self.write("db/migrations/001.sql")
        self.assertEqual(r.detect_stack(self.root), {"github-actions", "docker", "database"})

    def test_ignores_dependencies_and_hidden_folders(self):
        self.write("node_modules/x/cypress.config.js")
        self.write(".venv/lib/conftest.py")
        self.assertEqual(r.detect_stack(self.root), set())

    def test_stack_picks_between_rivals_and_a_named_tool_wins(self):
        skills = self.root / "installed"
        make_skill(skills, "cypress-test-authoring", "Write and review Cypress end-to-end tests")
        make_skill(skills, "playwright-test-authoring", "Write and review Playwright end-to-end tests")
        reg = r.scan([str(skills)], defaults=False)
        ask = "write end-to-end tests for the login page"
        for stack in ("cypress", "playwright"):
            part = r.route(ask, reg, {}, stack={stack})["parts"][0]
            self.assertEqual((part["skill"], part["confidence"] != "low"), (stack + "-test-authoring", True))
        self.assertEqual(r.route(ask, reg, {})["parts"][0]["confidence"], "low")
        part = r.route("write a cypress test", reg, {}, stack={"playwright"})["parts"][0]
        self.assertEqual(part["skill"], "cypress-test-authoring")

    def test_requires_words(self):
        skills = self.root / "installed"
        make_skill(skills, "rest-api-testing", "Test the REST API of a web application")
        reg = r.scan([str(skills)], defaults=False)
        hints = {"rest-api-testing": {"requires": ["test"]}}
        self.assertEqual(r.route("write a rest api", reg, hints)["parts"][0]["confidence"], "low")
        self.assertNotEqual(r.route("test the rest api", reg, hints)["parts"][0]["confidence"], "low")

    def test_naming_the_tool_is_enough(self):
        skills = self.root / "installed"
        make_skill(skills, "aosp-platform", "Build the platform, write sepolicy rules")
        reg = r.scan([str(skills)], defaults=False)
        self.assertNotEqual(r.route("sepolicy denies this", reg, {})["parts"][0]["confidence"], "low")

    def test_stacks_file_is_consistent(self):
        data = r.load_stacks()
        for skill, needs in data["gated"].items():
            self.assertTrue(set(needs) <= set(data["stacks"]), skill)


class Split(unittest.TestCase):
    def test_splits_sentences_bullets_and_actions(self):
        parts = r.split_request("Analyse this logcat and write a report.\n- tailor my cv\n2) check the screenshot")
        self.assertEqual(parts, ["Analyse this logcat", "write a report.", "tailor my cv", "check the screenshot"])

    def test_and_also_leaves_no_dangling_and(self):
        self.assertEqual(r.split_request("the pipeline is stuck and also slow"), ["the pipeline is stuck", "slow"])

    def test_urls_stay_whole(self):
        parts = r.split_request("Turn https://docs.example.com/a.b into a skill. Then explain it")
        self.assertEqual(parts[0], "Turn https://docs.example.com/a.b into a skill.")
        self.assertEqual(len(parts), 2)

    def test_levels(self):
        self.assertEqual(r.level_of("fix this typo"), "basic")
        self.assertEqual(r.level_of("migrate the whole pipeline end-to-end"), "advanced")


class Routing(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.reg = registry(self.tmp.name)
        self.hints = r.load_hints()

    def test_vague_prompt_still_routes_with_hints(self):
        res = r.route("my app keeps crashing", self.reg, self.hints)
        self.assertEqual(res["parts"][0]["skill"], "android-logcat-analyzer")
        self.assertIn("ASK THE USER FOR", r.render(res))          # no log given

    def test_input_present_clears_missing(self):
        res = r.route("why did app crash, see crash.log", self.reg, self.hints)
        self.assertEqual(res["parts"][0]["missing_inputs"], [])

    def test_multi_part_request_is_a_chain(self):
        res = r.route("Analyse crash.log for the crash. Then write a blog post about it.", self.reg, self.hints)
        self.assertEqual(res["load"], ["android-logcat-analyzer", "professional-writing"])
        self.assertTrue(res["chain"])
        self.assertIn("skill-orchestrator", r.render(res))

    def test_context_resolves_it(self):
        root = Path(self.tmp.name) / "skills"
        make_skill(root, "kotlin-unit-test", "Write and run unit tests for Kotlin code")
        make_skill(root, "python-unit-test", "Write and run unit tests for a Python file")
        reg = r.scan([str(root)], defaults=False)
        res = r.route("Look at my python file. Write unit tests for it.", reg, {})
        self.assertEqual(res["parts"][1]["skill"], "python-unit-test")

    def test_single_weak_word_is_low_confidence(self):
        res = r.route("clean this up", self.reg, {})
        for p in res["parts"]:
            self.assertIn(p["confidence"], (None, "low"))

    def test_no_match_is_handled_directly(self):
        res = r.route("what is the capital of France", self.reg, self.hints)
        self.assertEqual(res["load"], [])
        self.assertEqual(len(res["unmatched"]), 1)

    def test_catalog_suggests_not_installed(self):
        cat = Path(self.tmp.name) / "catalog.json"
        cat.write_text(json.dumps({"skills": [{"name": "video-inspector", "description": "Analyse a video recording, frames and black screens"}]}), encoding="utf-8")
        reg = dict(self.reg)
        reg.update(r.load_catalog(cat, reg))
        res = r.route("check the screen recording for a black screen", reg, self.hints)
        self.assertIsNone(res["parts"][0]["skill"])
        self.assertEqual(res["parts"][0]["not_installed_suggestion"], "video-inspector")

    def test_hints_file_is_valid(self):
        data = json.loads(r.HINTS_FILE.read_text(encoding="utf-8"))
        for name, h in data["skills"].items():
            for need in h.get("needs", []):
                self.assertIn(need, r.INPUT_PATTERNS, f"{name}: unknown need {need}")


class Cli(unittest.TestCase):
    def test_cli_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = registry(tmp)
            self.assertIn("professional-writing", reg)
            out = subprocess.run([sys.executable, str(HERE / "route.py"), "write my cover letter", "--json",
                                  "--no-default-roots", "--root", str(Path(tmp) / "skills")],
                                 capture_output=True, text=True, check=True, cwd=tmp).stdout
            self.assertEqual(json.loads(out)["load"], ["professional-writing"])


if __name__ == "__main__":
    unittest.main()
