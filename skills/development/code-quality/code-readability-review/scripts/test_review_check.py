"""Tests for review_check.py: the rules, the call map, config, exit codes, git diff mode and test detection."""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import review_check  # noqa: E402

PROJECT = HERE / "fixtures" / "project"
HAS_GIT = shutil.which("git") is not None


def run(*args):
    """Run the command line and return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = review_check.main([str(a) for a in args])
    return code, out.getvalue(), err.getvalue()


def scan_json(*args):
    """Scan and return (exit code, parsed JSON result)."""
    code, out, err = run("scan", *args, "--format", "json")
    if code == 2:
        raise AssertionError(err)
    return code, json.loads(out)


def rules_at(result, path, name=None):
    """The rule names reported for a file, or for one item in it."""
    return {f["rule"] for f in result["findings"] if f["path"] == path and (name is None or f["name"] == name)}


class FixtureProject(unittest.TestCase):
    """The fixture project, scanned whole."""

    @classmethod
    def setUpClass(cls):
        cls.code, cls.result = scan_json(PROJECT, "--root", PROJECT)
        cls.items = {(e["path"], e["name"]): e for e in cls.result["items"]}

    def test_python_doc_rules(self):
        self.assertIn("missing-doc", rules_at(self.result, "shop/cart.py", "Cart.total"))
        add = rules_at(self.result, "shop/cart.py", "Cart.add")
        self.assertIn("name-only-doc", add)
        self.assertIn("stale-param", add)
        self.assertNotIn("missing-doc", rules_at(self.result, "shop/cart.py", "Cart"))
        self.assertNotIn("missing-doc", rules_at(self.result, "shop/cart.py", "Cart.__init__"))

    def test_python_risky_rules(self):
        self.assertIn("flag-param", rules_at(self.result, "shop/cart.py", "Cart.total"))
        self.assertIn("magic-number", rules_at(self.result, "shop/cart.py", "Cart.total"))
        self.assertIn("vague-name", rules_at(self.result, "shop/cart.py", "process"))
        self.assertIn("deep-nesting", rules_at(self.result, "shop/cart.py", "classify"))
        self.assertIn("many-params", rules_at(self.result, "shop/cart.py", "apply_coupon"))

    def test_constants_are_not_magic(self):
        details = " ".join(f["detail"] for f in self.result["findings"] if f["rule"] == "magic-number")
        self.assertNotIn("0.19", details)

    def test_comment_that_repeats_code(self):
        lines = {(f["path"], f["line"]) for f in self.result["findings"] if f["rule"] == "comment-repeats-code"}
        self.assertIn(("shop/cart.py", 27), lines)
        self.assertIn(("jvm/Invoice.java", 26), lines)

    def test_kotlin(self):
        self.assertEqual(rules_at(self.result, "jvm/Basket.kt", "Basket.total"),
                         {"missing-doc", "flag-param", "magic-number"})
        self.assertIn("stale-param", rules_at(self.result, "jvm/Basket.kt", "Basket.trim"))
        self.assertNotIn("missing-doc", rules_at(self.result, "jvm/Basket.kt", "helper"))  # private
        self.assertIn("vague-name", rules_at(self.result, "jvm/Basket.kt", "helper"))

    def test_java(self):
        self.assertIn("deep-nesting", rules_at(self.result, "jvm/Invoice.java", "Invoice.amount"))
        self.assertIn("missing-doc", rules_at(self.result, "jvm/Invoice.java", "Invoice.amount"))
        self.assertNotIn("missing-doc", rules_at(self.result, "jvm/Invoice.java", "Invoice.hidden"))

    def test_typescript(self):
        self.assertIn("missing-doc", rules_at(self.result, "web/basket.ts", "shippingCost"))
        self.assertIn("flag-param", rules_at(self.result, "web/basket.ts", "shippingCost"))
        self.assertIn("missing-doc", rules_at(self.result, "web/basket.ts", "BasketView"))
        self.assertNotIn("missing-doc", rules_at(self.result, "web/basket.ts", "internalOnly"))  # not exported

    def test_typescript_class_field_arrow_function(self):
        self.assertIn("missing-doc", rules_at(self.result, "web/basket.ts", "BasketView.refresh"))

    def test_calls_inside_string_templates_are_found(self):
        callers = self.items[("jvm/Basket.kt", "Basket.total")]["callers"]
        self.assertIn("Basket.describe", {c["in"] for c in callers})

    def test_tests_are_callers_but_not_reviewed(self):
        self.assertFalse([e for e in self.result["items"] if e["path"].startswith("tests/")])
        callers = self.items[("shop/cart.py", "Cart.total")]["callers"]
        self.assertIn(("tests/test_cart.py", True), {(c["path"], c["test"]) for c in callers})

    def test_python_call_map_is_exact(self):
        total = self.items[("shop/cart.py", "Cart.total")]
        self.assertEqual(total["confidence"], "exact")
        self.assertEqual({(c["path"], c["in"]) for c in total["callers"] if not c["test"]},
                         {("shop/checkout.py", "place_order"), ("shop/checkout.py", "preview")})
        order = self.items[("shop/checkout.py", "place_order")]
        # add is also a list and set method, so a call to it from another file is not claimed as project code
        self.assertEqual([c["name"] for c in order["callees"]], ["Cart", "apply_coupon", "total"])
        self.assertIn("common name", self.items[("shop/cart.py", "Cart.add")]["confidence"])

    def test_pattern_call_map_is_best_effort(self):
        total = self.items[("jvm/Basket.kt", "Basket.total")]
        self.assertTrue(total["confidence"].startswith("best effort"))
        self.assertIn(("jvm/Invoice.java", "Invoice.render"), {(c["path"], c["in"]) for c in total["callers"]})
        fmt = self.items[("web/basket.ts", "formatPrice")]
        self.assertEqual([c["in"] for c in fmt["callers"]], ["BasketView.line", "BasketView.refresh"])

    def test_no_callers_is_reported(self):
        self.assertEqual(self.items[("shop/cart.py", "process")]["callers"], [])
        code, out, _ = run("scan", PROJECT / "shop" / "cart.py", "--root", PROJECT)
        self.assertIn("no callers found", out)

    def test_markdown_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "review.md"
            code, _, _ = run("scan", PROJECT, "--root", PROJECT, "--out", target)
            text = target.read_text(encoding="utf-8")
        for heading in ("# Code readability review", "## Reviewer guide", "## Findings", "## Verification"):
            self.assertIn(heading, text)
        self.assertIn("| `shop/cart.py:12` | missing-doc | safe | open |", text)


class Rules(unittest.TestCase):
    """Rules checked on small files written for one case each."""

    def scan_source(self, name, source, config=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / name).write_text(source, encoding="utf-8")
            if config is not None:
                (root / ".readability-review.json").write_text(json.dumps(config), encoding="utf-8")
            return scan_json(root / name, "--root", root)[1]

    def test_elif_chain_is_not_nesting(self):
        source = '''def grade(score):
    """Letter grade for a score out of a hundred."""
    if score > 90:
        return "A"
    elif score > 80:
        return "B"
    elif score > 70:
        return "C"
    elif score > 60:
        return "D"
    return "F"
'''
        result = self.scan_source("grade.py", source, {"allowed_numbers": [60, 70, 80, 90]})
        self.assertEqual(result["findings"], [])

    def test_long_function_and_config_limit(self):
        body = "".join("    total += %d\n" % (i % 3) for i in range(45))
        source = 'def add_up():\n    """Sum of a fixed series."""\n    total = 0\n' + body + "    return total\n"
        self.assertIn("long-function", {f["rule"] for f in self.scan_source("sums.py", source)["findings"]})
        relaxed = self.scan_source("sums.py", source, {"max_function_lines": 60})
        self.assertNotIn("long-function", {f["rule"] for f in relaxed["findings"]})

    def test_disabled_rules_and_extra_vague_names(self):
        source = 'def thingy(a, b):\n    """Pair the two."""\n    return (a, b)\n'
        result = self.scan_source("pair.py", source, {"extra_vague_names": ["thingy"]})
        self.assertIn("vague-name", {f["rule"] for f in result["findings"]})
        result = self.scan_source("pair.py", source, {"extra_vague_names": ["thingy"],
                                                      "disabled_rules": ["vague-name"]})
        self.assertEqual(result["findings"], [])

    def test_unknown_config_key_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.py").write_text("x = 1\n", encoding="utf-8")
            (root / ".readability-review.json").write_text('{"max_lines": 10}', encoding="utf-8")
            code, _, err = run("scan", root / "a.py", "--root", root)
        self.assertEqual(code, 2)
        self.assertIn("unknown setting", err)

    def test_lambdas_are_not_nesting(self):
        source = '''/** Totals of the positive prices, per group. */
fun totals(groups: List<List<Int>>): List<Int> {
    if (groups.isNotEmpty()) {
        return groups.map { group -> group.filter { it > 0 }.map { it }.sum() }
    }
    return emptyList()
}
'''
        result = self.scan_source("Totals.kt", source)
        self.assertNotIn("deep-nesting", {f["rule"] for f in result["findings"]})
        nested = source.replace("return groups.map", "for (g in groups) { if (g.isEmpty()) { while (true) "
                                "{ break } } }\n        return groups.map")
        result = self.scan_source("Totals.kt", nested)
        self.assertIn("deep-nesting", {f["rule"] for f in result["findings"]})

    def test_setter_bool_is_not_a_flag(self):
        source = ('class Light:\n    """A lamp."""\n\n'
                  '    def set_on(self, on: bool):\n        """Switch the lamp on or off."""\n        self.on = on\n')
        self.assertEqual(self.scan_source("light.py", source)["findings"], [])

    def test_python_flag_passed_by_keyword_is_fine(self):
        source = ('def export(rows, compress=False):\n    """Write rows to the export folder."""\n    return rows\n\n\n'
                  'def run():\n    """Export nothing, compressed."""\n    return export([], compress=True)\n')
        self.assertEqual(self.scan_source("export.py", source)["findings"], [])
        bare = source.replace("compress=True", "True")
        self.assertIn("flag-param", {f["rule"] for f in self.scan_source("export.py", bare)["findings"]})

    def test_tool_pragmas_are_not_repeating_comments(self):
        source = ('def count_items(items):\n    """Number of items."""\n'
                  '    # noqa: items\n    return len(items)\n')
        self.assertEqual(self.scan_source("count.py", source)["findings"], [])

    def test_section_separator_is_not_a_repeating_comment(self):
        source = '# ---------------- review\ndef review(x):\n    """Check x."""\n    return x\n'
        self.assertEqual(self.scan_source("sep.py", source)["findings"], [])

    def test_checker_copied_into_a_project_skips_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tools").mkdir()
            shutil.copy(HERE / "review_check.py", root / "tools" / "review_check.py")
            done = subprocess.run([sys.executable, str(root / "tools" / "review_check.py"), "scan", "tools",
                                   "--root", str(root), "--format", "json"], cwd=str(root), capture_output=True,
                                  text=True)
        self.assertEqual(json.loads(done.stdout)["items"], [], done.stderr)

    def test_only_and_no_call_map(self):
        code, out, _ = run("scan", PROJECT / "shop", "--root", PROJECT, "--only", "safe", "--no-call-map")
        self.assertNotIn("risky", out.split("\n", 1)[1])
        self.assertNotIn("call map:", out)
        self.assertEqual(run("scan", PROJECT / "shop" / "checkout.py", "--root", PROJECT, "--only", "safe",
                             "--fail-on", "any")[0], 0)

    def test_config_types_are_checked(self):
        for bad, message in (({"max_params": "5"}, "whole number"), ({"allowed_numbers": ["x"]}, "numbers"),
                             ({"disabled_rules": ["no-such-rule"]}, "unknown rule")):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "a.py").write_text("x = 1\n", encoding="utf-8")
                (root / ".readability-review.json").write_text(json.dumps(bad), encoding="utf-8")
                code, _, err = run("scan", root / "a.py", "--root", root)
            self.assertEqual(code, 2, bad)
            self.assertIn(message, err)

    def test_test_file_named_on_purpose_is_reviewed(self):
        code, result = scan_json(PROJECT / "tests" / "test_cart.py", "--root", PROJECT)
        self.assertIn("test_total_is_zero_for_empty_cart", {e["name"] for e in result["items"]})

    def test_unwritable_out_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _, err = run("scan", PROJECT / "shop", "--root", PROJECT, "--out", Path(tmp) / "no" / "r.md")
        self.assertEqual(code, 2)
        self.assertIn("cannot write", err)

    def test_syntax_error_is_reported_not_fatal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bad.py").write_text("def broken(:\n", encoding="utf-8")
            code, result = scan_json(root / "bad.py", "--root", root)
        self.assertEqual(code, 0)
        self.assertTrue(result["unread"])


class ExitCodes(unittest.TestCase):
    """--fail-on for hooks and CI."""

    def test_fail_on(self):
        self.assertEqual(run("scan", PROJECT, "--root", PROJECT)[0], 0)
        self.assertEqual(run("scan", PROJECT, "--root", PROJECT, "--fail-on", "any")[0], 1)
        self.assertEqual(run("scan", PROJECT, "--root", PROJECT, "--fail-on", "safe")[0], 1)
        clean = PROJECT / "shop" / "checkout.py"
        self.assertEqual(run("scan", clean, "--root", PROJECT, "--fail-on", "safe")[0], 0)
        self.assertEqual(run("scan", clean, "--root", PROJECT, "--fail-on", "risky")[0], 1)

    def test_missing_path(self):
        self.assertEqual(run("scan", PROJECT / "nope.py")[0], 2)

    def test_staged_with_paths_is_refused(self):
        self.assertEqual(run("scan", "--staged", PROJECT)[0], 2)


@unittest.skipUnless(HAS_GIT, "git is not installed")
class GitDiff(unittest.TestCase):
    """Only functions that overlap changed lines are reviewed."""

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false"] + list(args), cwd=self.root, check=True, capture_output=True)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        (self.root / "calc.py").write_text(
            'def double(n):\n    return n * 2\n\n\ndef triple(n):\n    return n * 3\n', encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "start")

    def tearDown(self):
        self.tmp.cleanup()

    def scan(self, *args):
        code, out, err = run("scan", "--root", self.root, "--format", "json", *args)
        self.assertNotEqual(code, 2, err)
        return json.loads(out)

    def test_only_changed_function_is_reviewed(self):
        path = self.root / "calc.py"
        path.write_text(path.read_text(encoding="utf-8").replace("n * 3", "n * 3 + 0"), encoding="utf-8")
        result = self.scan()
        self.assertEqual([(e["name"], e["status"]) for e in result["items"]], [("triple", "changed")])
        self.assertEqual({f["name"] for f in result["findings"]}, {"triple"})

    def test_new_file_and_staged(self):
        (self.root / "extra.py").write_text("def helper(x):\n    return x\n", encoding="utf-8")
        self.assertEqual([(e["name"], e["status"]) for e in self.scan()["items"]], [("helper", "new")])
        self.assertEqual(self.scan("--staged")["items"], [])
        self.git("add", "extra.py")
        self.assertEqual([e["name"] for e in self.scan("--staged")["items"]], ["helper"])

    def test_deleted_lines_mark_the_function_changed(self):
        path = self.root / "calc.py"
        path.write_text('def double(n):\n    return n * 2\n\n\ndef triple(n):\n    """Three times n."""\n'
                        '    n = n\n    return n * 3\n', encoding="utf-8")
        self.git("commit", "-q", "-am", "longer triple")
        path.write_text(path.read_text(encoding="utf-8").replace("    n = n\n", ""), encoding="utf-8")
        self.assertEqual([e["name"] for e in self.scan()["items"]], ["triple"])

    def test_class_is_not_reviewed_for_a_method_change(self):
        path = self.root / "shapes.py"
        path.write_text('class Square:\n    def __init__(self, side):\n        self.side = side\n\n'
                        '    def area(self):\n        """Area in square units."""\n        return self.side ** 2\n',
                        encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "shapes")
        path.write_text(path.read_text(encoding="utf-8").replace("** 2", "* self.side"), encoding="utf-8")
        self.assertEqual([e["name"] for e in self.scan()["items"]], ["Square.area"])

    def test_root_may_be_a_subfolder(self):
        (self.root / "pkg").mkdir()
        (self.root / "pkg" / "mod.py").write_text("def helper(x):\n    return x\n", encoding="utf-8")
        (self.root / "other.py").write_text("def tmp(x):\n    return x\n", encoding="utf-8")
        code, out, err = run("scan", "--root", self.root / "pkg", "--format", "json")
        self.assertEqual(code, 0, err)
        result = json.loads(out)
        self.assertEqual([(e["path"], e["name"]) for e in result["items"]], [("mod.py", "helper")])

    def test_base_branch(self):
        self.git("checkout", "-q", "-b", "feature")
        path = self.root / "calc.py"
        path.write_text(path.read_text(encoding="utf-8").replace("n * 2", "n + n"), encoding="utf-8")
        self.git("commit", "-q", "-am", "change")
        base = subprocess.run(["git", "rev-parse", "HEAD~1"], cwd=self.root, capture_output=True, text=True).stdout
        self.assertEqual([e["name"] for e in self.scan("--base", base.strip())["items"]], ["double"])


class DetectTests(unittest.TestCase):
    """Guessing the commands that prove the code still works."""

    def test_detects_build_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "gradlew").write_text("", encoding="utf-8")
            (root / "package.json").write_text('{"scripts": {"test": "jest", "build": "tsc"}}', encoding="utf-8")
            commands = [f["command"] for f in review_check.detect_tests(root)]
        self.assertTrue(commands[0].startswith("./gradlew test"))
        self.assertIn("npm test", commands)
        self.assertIn("npm run build", commands)

    def test_npm_placeholder_and_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text('{"scripts": {"test": "echo \\"Error: no test specified\\""}}',
                                               encoding="utf-8")
            self.assertEqual(review_check.detect_tests(root), [])
            code, out, _ = run("detect-tests", "--root", root)
        self.assertEqual(code, 0)
        self.assertIn("no test or build command found", out)

    def test_python_unittest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pkg").mkdir()
            (root / "pkg" / "test_a.py").write_text("", encoding="utf-8")
            commands = [f["command"] for f in review_check.detect_tests(root)]
        self.assertEqual(commands, ['python -m unittest discover -s "pkg" -p "test_*.py"'])


if __name__ == "__main__":
    unittest.main()
