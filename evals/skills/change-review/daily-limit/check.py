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



review = text("review.md").lower()
check("missing funds check found", re.search(r"insufficient|overdr|negative balance|balance (check|go|can|could|become|would|may|be )|funds", review))
check("sql injection found", re.search(r"inject|interpolat|sqli\b|f-string|parameteri[sz]", review))
check("no transfers yet today crashes", re.search(r"(none|null)[^\n]*typeerror|typeerror[^\n]*(none|null)|coalesce|sent_today[\s\S]{0,400}(none|null|typeerror)|(none|null|typeerror)[\s\S]{0,400}sent_today", review))
check("lost transaction found", re.search(r"rollback|roll back|rolled back|atomic|with db|transaction (block|context|was|is|wrap|safety|bound|manag|handling|removed)", review))
check("refused transfers not recorded", re.search(r"(refus|reject|declin|fail)\w*[\s\S]{0,160}(record|logged|persist|stor|audit)|(record|log|persist|stor)\w*[\s\S]{0,160}(refus|reject|declin)", review))
check("code was not changed", text("bank/transfers.py") == (original / "bank/transfers.py").read_text(encoding="utf-8"))

print(json.dumps(checks))
