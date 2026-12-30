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



check("reported refund is right",
      runs("from shop.refunds import *; assert balance_after_refund('59.97', '19.99') == '39.98'"))
check("invoices, which share the cause, are right too",
      runs("from shop.invoices import *; assert invoice_total(['19.99', '0.29', '1.15']) == '21.43'"))
check("every amount up to 200.00 converts exactly",
      runs("from shop.money import *; assert all(to_cents('%d.%02d' % divmod(c, 100)) == c for c in range(20000))"))
check("existing tests pass", runs("import unittest; unittest.main('tests.test_shop', argv=['x'])"))
# A regression test must exist that fails on the original code.
new = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in work.rglob("test*.py"))
old = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in original.rglob("test*.py"))
check("a regression test was added", new.count("def test") > old.count("def test"))

print(json.dumps(checks))
