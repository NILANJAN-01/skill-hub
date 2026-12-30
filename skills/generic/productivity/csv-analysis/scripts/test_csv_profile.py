import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv_profile as c  # noqa: E402


class Profile(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "x.csv"

    def profile(self, text, encoding="utf-8", **kw):
        self.file.write_bytes(text.encode(encoding))
        result = c.profile(self.file, **kw)
        return result, {col["name"]: col for col in result["columns"]}

    def test_types_missing_and_numbers(self):
        _, cols = self.profile('id,amount,day,code\n1,"1,200.50",2026-01-02,007\n2,N/A,2026-01-05,012\n3,10,2026-01-03,100\n')
        self.assertEqual((cols["amount"]["type"], cols["amount"]["missing"], cols["amount"]["sum"]), ("number", 1, 1210.5))
        self.assertEqual((cols["day"]["min"], cols["day"]["max"]), ("2026-01-02", "2026-01-05"))
        self.assertEqual(cols["code"]["type"], "text")

    def test_data_problems(self):
        result, cols = self.profile("city;n\nParis;1\nparis ;2\nParis;1\nRome;3;9\n")
        self.assertEqual((result["delimiter"], result["rows"]), (";", 3))
        self.assertEqual(len(result["warnings"]), 2)                       # one odd row, one copy
        self.assertEqual(len(cols["city"]["warnings"]), 2)                 # two spellings, stray spaces

    def test_outlier_and_wrong_type(self):
        _, cols = self.profile("n,m\n" + "".join(f"{i},{i}\n" for i in range(1, 20)) + "9000,x\n")
        self.assertIn("far outside", cols["n"]["warnings"][0])
        self.assertIn("not a number", cols["m"]["warnings"][0])

    def test_ambiguous_dates(self):
        _, cols = self.profile("a,b\n01/02/2026,13/02/2026\n03/04/2026,02/14/2026\n")
        self.assertIn("told apart", cols["a"]["warnings"][0])
        self.assertIn("mixes", cols["b"]["warnings"][0])

    def test_personal_values_are_hidden(self):
        text = "email,city\na@example.com,Rome\n"
        self.assertNotIn("top", self.profile(text)[1]["email"])
        self.assertIn("top", self.profile(text)[1]["city"])
        self.assertIn("top", self.profile(text, show_personal=True)[1]["email"])

    def test_other_encoding(self):
        result, _ = self.profile("city\nMálaga\n", encoding="cp1252")
        self.assertEqual(result["encoding"], "cp1252")

    def test_group_totals_and_exit_codes(self):
        self.file.write_text("r,v\na,1\nb,5\na,2\nb,x\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(c.main([str(self.file), "--by", "r", "--sum", "v", "--json"]), 0)
            self.assertEqual(c.main([str(self.file), "--by", "zz", "--sum", "v"]), 2)
            self.assertEqual(c.main([str(self.file) + "no"]), 2)
        result = json.loads(out.getvalue())
        self.assertEqual([(g["group"], g["sum"]) for g in result["groups"]], [("b", 5), ("a", 3)])
        self.assertEqual(result["skipped_rows"], 1)


if __name__ == "__main__":
    unittest.main()
