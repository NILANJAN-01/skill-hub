import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estimate as e  # noqa: E402


def task(low, likely, high, chance=100.0, name="t"):
    return {"task": name, "low": low, "likely": likely, "high": high, "chance": chance}


class Simulate(unittest.TestCase):
    def test_certain_work_has_no_range(self):
        r = e.simulate([task(2, 2, 2), task(3, 3, 3)], runs=100)
        self.assertEqual((r["p50"], r["p95"], r["most_uncertain"]), (5, 5, []))

    def test_long_tails_make_the_total_larger_than_the_likely_sum(self):
        r = e.simulate([task(1, 2, 10)] * 5, runs=2000)
        self.assertGreater(r["p50"], r["sum_of_likely"])
        self.assertTrue(r["p50"] < r["p80"] < r["p95"] < 50)
        self.assertEqual(r, e.simulate([task(1, 2, 10)] * 5, runs=2000))

    def test_risk_counts_only_sometimes(self):
        r = e.simulate([task(1, 1, 1), task(10, 10, 10, 30)], runs=2000)
        self.assertEqual((r["p50"], r["p80"], r["sum_of_likely"]), (1, 11, 1))


class Command(unittest.TestCase):
    def run_with(self, text):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            path = Path(tmp) / "t.csv"
            path.write_text(text, encoding="utf-8")
            return e.main([str(path)]), out.getvalue() + err.getvalue()

    def test_output(self):
        code, out = self.run_with("task,low,likely,high,chance\nLogin,2,4,12,\nOld data is broken,5,8,20,30\n")
        self.assertEqual(code, 0)
        self.assertIn("80%", out)
        self.assertIn("Login", out)

    def test_bad_files(self):
        for text in ("task,low,likely,high\nx,5,4,9\n", "task,low,likely,high\nx,a,4,9\n", "task,low\nx,1\n",
                     "task,low,likely,high\n"):
            self.assertEqual(self.run_with(text)[0], 2, text)


if __name__ == "__main__":
    unittest.main()
