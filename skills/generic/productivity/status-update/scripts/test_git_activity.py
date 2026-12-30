import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import git_activity as g  # noqa: E402


class Parsing(unittest.TestCase):
    def test_parse_and_group(self):
        log = "\x1eabc\x1f2026-01-02\x1fPAY-12: add refunds\n\n3\t1\ta.py\n-\t-\tb.png\n\x1edef\x1f2026-01-01\x1fTidy up\n"
        rows = g.parse(log)
        self.assertEqual([r["files"] for r in rows], [2, 0])
        self.assertEqual(list(g.by_ticket(rows)), ["PAY-12", "no ticket"])

    def test_ticket_forms(self):
        for subject, ticket in (("Fix #42", "#42"), ("AB2-7 x", "AB2-7"), ("use utf-8", None), ("a&#39; b", None)):
            found = g.TICKET.search(subject)
            self.assertEqual(found.group(0) if found else None, ticket, subject)


@unittest.skipUnless(shutil.which("git"), "needs git")
class Repository(unittest.TestCase):
    def test_only_the_named_author(self):
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                subprocess.run(["git", "-C", tmp, *args], check=True, capture_output=True)
            git("init")
            git("config", "user.email", "me@example.com")
            git("config", "user.name", "Me")
            git("config", "commit.gpgsign", "false")
            Path(tmp, "a.txt").write_text("a", encoding="utf-8")
            git("add", "a.txt")
            git("commit", "-m", "PAY-1: mine")
            git("commit", "--allow-empty", "--author=Other <other@example.com>", "-m", "PAY-2: theirs")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(g.main([tmp, "--json"]), 0)
            (groups,) = json.loads(out.getvalue()).values()
            self.assertEqual(list(groups), ["PAY-1"])
            self.assertEqual(groups["PAY-1"][0]["files"], 1)

    def test_not_a_repository(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(g.main([str(Path(tmp) / "none"), "--author", "x"]), 2)


if __name__ == "__main__":
    unittest.main()
