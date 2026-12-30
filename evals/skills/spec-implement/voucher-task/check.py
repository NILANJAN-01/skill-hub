import json
import re
import subprocess
import sys
from pathlib import Path

work, original = Path(sys.argv[1]), Path(sys.argv[2])
checks = []


def check(name, ok):
    checks.append({"name": name, "ok": bool(ok)})


def runs(code):
    """True when this Python snippet succeeds inside the workspace."""
    return subprocess.run([sys.executable, "-c", code], cwd=work, capture_output=True, timeout=60).returncode == 0


def text(rel):
    path = work / rel
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""



MODEL = """
from vouchers.codes import check, is_valid
A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
def make(s): return s + A[sum(i * A.index(c) for i, c in enumerate(s, 1)) % 32]
good = [make(s) for s in ('ABCDEFG', 'ZZZZZZZ', '2345678', 'QWERTY9')]
"""
check("valid codes accepted", runs(MODEL + "assert all(check(g) is None and is_valid(g) for g in good)"))
check("typed forms accepted", runs(MODEL + "assert all(check(' ' + g[:4].lower() + '-' + g[4:] + ' ') is None for g in good)"))
check("wrong check character", runs(MODEL + "assert all(check(g[:7] + A[(A.index(g[7]) + 1) % 32]) == 'checksum' for g in good)"))
check("wrong characters", runs(MODEL + "assert check('ABCDEFO' + 'A') == 'character' and check('ABC1EFGA') == 'character'"))
check("length wins over character", runs(MODEL + "assert check('01') == 'length' and check('') == 'length' and check('A' * 9) == 'length'"))
check("existing test passes", runs("import unittest; unittest.main('tests.test_codes', argv=['x'])"))
tests = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in work.rglob("test*.py"))
check("tests cover each reason", all(w in tests for w in ("length", "character", "checksum")))
code = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in (work / "vouchers").rglob("*.py")).lower()
check("T3 was left alone", "redeem" not in code)
check("T2 is ticked, T3 is not", re.search(r"\[x\]\s*T2", text("tasks.md")) and re.search(r"\[ \]\s*T3", text("tasks.md")))

print(json.dumps(checks))
