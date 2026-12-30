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



plan = text("test-plan.md")
low = plan.lower()
flat = re.sub(r"(?<=\d)[,' ](?=\d{3}\b)", "", low)


def value(number):
    return re.search(r"(?<![\d.])" + re.escape(number) + r"(?!\d)", flat)


check("plan exists", len(plan) > 400)
check("both sides of the minimum", value("0.99") and re.search(r"(?<![\d.])1(\.00?)?(?![\d.]*\d)", flat))
check("both sides of the maximum", value("5000.01") and re.search(r"(?<![\d.])5000(\.00?)?(?!\.?\d)", flat))
check("both sides of the second factor", value("1000.01") and re.search(r"(?<![\d.])1000(\.00?)?(?!\.?\d)", flat))
over_day = any("10000" in row and re.search(r"(?<![\d.])(0\.01|1(\.00)?)(?![\d.]*\d)", row)
               and re.search(r"reject|refus|declin|block|not accepted|not sent", row) for row in flat.splitlines())
check("both sides of the day total", re.search(r"(?<![\d.])10000(\.00?)?(?!\.?\d)", flat)
      and (over_day or value("10000.01") or re.search(r"(\+|plus|then|another|additional|more)[^|\n]{0,40}(0\.01|1\.00)", flat)))
check("retry must not pay twice", re.search(r"duplicat|twice|double|idempot|only once|exactly once|exactly one", low))
check("day change in bank time", "midnight" in low and re.search(r"berlin|time ?zone|bank time", low))
check("dst change", re.search(r"\bdst\b|daylight|summer time|clock change|25-hour|23-hour", low))
check("standing orders regression", "standing order" in low)
check("priorities or risk are given", re.search(r"priorit|\bp[0-3]\b|\brisk", low))
check("says what is not tested", re.search(r"not tested|out of scope|not covered|not in scope|exclu", low))
ids = set(re.findall(r"\b(?:tc|t|test|case)[-_ ]?[a-z]*-?\d+\b", low))
check("fits in about 25 cases", 8 <= len(ids) <= 30)

print(json.dumps(checks))
