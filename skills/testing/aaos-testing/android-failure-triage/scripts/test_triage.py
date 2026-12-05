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
import triage as t  # noqa: E402

FIX = HERE / "fixtures"


def quiet(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = t.main(args)
    return code, out.getvalue(), err.getvalue()


HAVE_SIBLINGS = all(t.find_analyzer(k, HERE / "triage.py") for k in t.ANALYZERS)


class Classify(unittest.TestCase):
    def test_each_input_kind(self):
        self.assertEqual(t.classify(FIX / "build.log"), ["gradle"])
        self.assertEqual(t.classify(FIX / "logcat.txt"), ["logcat"])
        self.assertEqual(t.classify(FIX / "results"), ["junit"])

    def test_unrelated_file_is_not_guessed(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "notes.txt")
            p.write_text("hello\n", encoding="utf-8")
            self.assertEqual(t.classify(p), [])


class Redact(unittest.TestCase):
    def test_secrets_are_masked_and_source_locations_kept(self):
        text = t.redact("Authorization: Bearer abcdefghijklmnop token=s3cretvalue user jane@example.com "
                        "at com.shop.Sync.run(Sync.kt:42)")
        for secret in ("abcdefghijklmnop", "s3cretvalue", "jane@example.com"):
            self.assertNotIn(secret, text)
        self.assertIn("Sync.kt:42", text)


@unittest.skipUnless(HAVE_SIBLINGS, "needs the three analyzer skills next to this one")
class Run(unittest.TestCase):
    def test_three_inputs_make_one_ranked_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err = quiet(["run", str(FIX / "results"), str(FIX / "logcat.txt"), str(FIX / "build.log"),
                                    "--out", tmp + "/new/folder"])
            self.assertEqual(code, 1, err)
            data = json.loads(Path(tmp, "new/folder/triage.json").read_text(encoding="utf-8"))
            report = Path(tmp, "new/folder/TRIAGE.md").read_text(encoding="utf-8")
        self.assertEqual([f["kind"] for f in data["findings"]], ["build", "device", "test"])
        self.assertIn("Could not resolve", report)
        self.assertIn("CartService.kt:17", report)
        self.assertIn("CartTest#addsTax", report)
        self.assertIn("## Bug ticket draft", report)
        self.assertNotIn("s3cretvalue", report)
        self.assertEqual(data["skipped"], [])

    def test_unrecognised_input_is_listed_not_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp, "notes.txt")
            other.write_text("hello\n", encoding="utf-8")
            code, _, _ = quiet(["run", str(FIX / "logcat.txt"), str(other), "--out", tmp])
            self.assertEqual(code, 1)
            self.assertIn("**not analysed:**", Path(tmp, "TRIAGE.md").read_text(encoding="utf-8"))
            self.assertEqual(quiet(["run", str(other), "--out", tmp])[0], 2)

    def test_installed_side_by_side(self):
        with tempfile.TemporaryDirectory() as tmp:
            names = ["android-failure-triage"] + [a[0] for a in t.ANALYZERS.values()]
            for name in names:
                (source,) = HERE.parents[3].glob("*/*/" + name)
                shutil.copytree(source, Path(tmp, name), ignore=shutil.ignore_patterns("__pycache__"))
            done = subprocess.run([sys.executable, str(Path(tmp, names[0], "scripts", "triage.py")), "run",
                                   str(FIX / "build.log"), "--out", str(Path(tmp, "out"))],
                                  capture_output=True, text=True)
        self.assertEqual(done.returncode, 1, done.stderr)

    def test_missing_input(self):
        self.assertEqual(quiet(["run", "no-such-file"])[0], 2)


class Pilot(unittest.TestCase):
    def test_record_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = str(Path(tmp, "p.csv"))
            add = ["pilot", "add", "--file", f, "--case"]
            self.assertEqual(quiet(add + ["A", "--manual-minutes", "40", "--assisted-minutes", "10",
                                          "--correct", "yes"])[0], 0)
            self.assertEqual(quiet(add + ["B", "--manual-minutes", "20", "--assisted-minutes", "35",
                                          "--correct", "no"])[0], 0)
            code, out, _ = quiet(["pilot", "report", "--file", f, "--hourly-rate", "60"])
            self.assertEqual(code, 0)
            self.assertIn("saved 15 (25%)", out)
            self.assertIn("1 correct, 0 partly, 1 wrong (50% correct)", out)
            self.assertIn("15.00", out)
            self.assertIn("WARNING", out)
            self.assertEqual(quiet(add + ["A", "--manual-minutes", "1", "--assisted-minutes", "1",
                                          "--correct", "yes"])[0], 2)
            self.assertEqual(quiet(add + ["C", "--manual-minutes", "0", "--assisted-minutes", "1",
                                          "--correct", "yes"])[0], 2)

    def test_tokens_and_older_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp, "p.csv")
            f.write_text("case,manual_minutes,assisted_minutes,correct,note\nOLD,30,10,yes,\n", encoding="utf-8")
            add = ["pilot", "add", "--file", str(f), "--manual-minutes", "20", "--assisted-minutes", "5",
                   "--correct", "yes", "--case"]
            self.assertEqual(quiet(add + ["NEW", "--manual-tokens", "1000", "--assisted-tokens", "250"])[0], 0)
            self.assertEqual(quiet(add + ["BAD", "--manual-tokens", "-1"])[0], 2)
            cases = t.load_cases(f)
            _, out, _ = quiet(["pilot", "report", "--file", str(f)])
        self.assertEqual([c["case"] for c in cases], ["OLD", "NEW"])
        self.assertIn("AI tokens on 1 of 2 cases: without the tool 1000, with it 250 (75% saved)", out)

    def test_empty_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(quiet(["pilot", "report", "--file", str(Path(tmp, "none.csv"))])[0], 2)


if __name__ == "__main__":
    unittest.main()
