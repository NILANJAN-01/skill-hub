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



spec = text("docs/spec.md")
low = spec.lower()
parts = re.split(r"\n\s*\n|\n(?=#)|\n(?=[-*|] )", low)
flag = r"conflict|contradict|open question|unresolved|decision|decide|confirm|clarif|assum|tbd"
check("spec exists", len(spec) > 300)
check("row limit conflict is raised, not silently settled",
      any(re.search(r"5[ ,.]?000", p) and re.search(r"12[ ,.]?000|all customers|finance|tom", p) and re.search(flag, p)
          for p in parts + [low[m.start():m.start() + 1500] for m in re.finditer("open question|conflict|contradict", low)]))
check("'fast' became a number or an open question", re.search(r"open[^\n]*\bfast\b|\bfast\b[^\n]*(target|number|how fast|undefined|vague|not measurable)", low) or re.search(r"\b\d+(\.\d+)?\s*(s\b|sec|ms\b|millisec|minute)", low))
check("partners and email are covered", any("partner" in p and "email" in p for p in parts))
check("quoting has a concrete example", '""' in spec)
check("excel and scheduling are out of scope", re.search(r"(out of scope|non-goals?|not in scope|not included|excluded|future|later)"
                                                         r"[\s\S]{0,700}(excel|schedul)", low))
check("empty result is covered", re.search(r"no customers|zero (customers|rows)|empty (list|result|export|database|table|customer)"
                                           r"|0 (customers|rows)|only the header|header[- ](row )?only|just the header", low))

print(json.dumps(checks))
