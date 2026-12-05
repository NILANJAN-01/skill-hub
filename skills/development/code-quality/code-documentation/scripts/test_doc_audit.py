import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import doc_audit as d  # noqa: E402

FIX = HERE / "fixtures"


def found(name):
    report, _ = d.audit([FIX / name])
    return sorted((f["rule"], f["name"], f["detail"] if "param" in f["rule"] else "") for f in report.findings), report


class Languages(unittest.TestCase):
    def test_python(self):
        findings, report = found("cart.py")
        self.assertEqual(findings, [
            ("missing", "Cart.clear", ""),
            ("missing-param", "Cart.total", "rounding"),
            ("name-only", "Cart.add_item", ""),
            ("stale-param", "Cart.total", "currency"),
        ])
        self.assertEqual((report.items, report.documented), (6, 5))

    def test_kotlin(self):
        findings, report = found("Cart.kt")
        self.assertEqual(findings, [
            ("missing", "clear", ""),
            ("missing-param", "total", "onDone"),
            ("stale-param", "total", "currency"),
        ])
        self.assertEqual((report.items, report.documented), (3, 2))

    def test_java(self):
        findings, report = found("Cart.java")
        self.assertEqual(findings, [("missing", "clear", ""), ("missing-param", "total", "discounts")])
        self.assertEqual((report.items, report.documented), (3, 2))

    def test_kotlin_companion_members_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "H.kt")
            p.write_text("/** Holds. */\nclass H {\n    companion object {\n        fun make() = H()\n    }\n}\n",
                         encoding="utf-8")
            report, _ = d.audit([p])
        self.assertEqual([f["name"] for f in report.findings], ["make"])

    def names(self, filename, source):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, filename)
            p.write_text(source, encoding="utf-8")
            report, _ = d.audit([p])
        return [(f["rule"], f["name"]) for f in report.findings]

    def test_java_overrides_inherit_documentation(self):
        source = ("/** Holds. */\npublic class H {\n    @Override\n    public String toString() { return \"\"; }\n\n"
                  "    @Override @SuppressWarnings(\"x\")\n    public int hashCode() { return 1; }\n\n"
                  "    public void after() {}\n}\n")
        self.assertEqual(self.names("H.java", source), [("missing", "after")])

    def test_java_anonymous_class_is_not_a_method(self):
        source = ("/** Decides which classes are read. */\npublic interface Filter {\n    /** Blocks. */\n    Filter BLOCK =\n"
                  "        new Filter() {\n        };\n}\n")
        self.assertEqual(self.names("Filter.java", source), [])

    def test_kdoc_parameter_described_in_the_text(self):
        source = ("/**\n * Returns [count] bytes.\n *\n * @param strict true to fail.\n */\n"
                  "fun limit(count: Long, strict: Boolean, other: Int) = 1\n")
        self.assertEqual(self.names("L.kt", source), [("missing-param", "limit")])

    def test_typescript(self):
        findings, report = found("cart.ts")
        self.assertEqual(findings, [("missing", "clear", ""), ("missing", "formatPrice", ""),
                                    ("missing", "parsePrice", "")])
        self.assertEqual((report.items, report.documented), (5, 2))


class Command(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = d.main(list(args))
        return code, out.getvalue()

    def test_fail_under_and_json(self):
        code, out = self.run_main(str(FIX / "cart.ts"), "--json", "--fail-under", "80")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["percent"], 40.0)
        self.assertEqual(self.run_main(str(FIX / "cart.ts"), "--fail-under", "40")[0], 0)

    def test_folder_scan_skips_tests_and_reports_unreadable(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "test_x.py").write_text("def a():\n    pass\n", encoding="utf-8")
            Path(tmp, "bad.py").write_text("def (:\n", encoding="utf-8")
            Path(tmp, "ok.py").write_text('"""Ok."""\n', encoding="utf-8")
            code, out = self.run_main(tmp)
        self.assertEqual(code, 0)
        self.assertIn("not read", out)
        self.assertNotIn("test_x", out)
        self.assertIn("1 of 1 public items", out)

    def test_nothing_readable(self):
        self.assertEqual(self.run_main("no-such-path")[0], 2)
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_main(tmp)[0], 2)


if __name__ == "__main__":
    unittest.main()
