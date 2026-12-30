#!/usr/bin/env python3
"""Profile a CSV or TSV file: rows, column types, missing values, ranges, duplicates and likely data problems.

    python csv_profile.py sales.csv
    python csv_profile.py sales.csv --by region --sum amount    # totals per group
    python csv_profile.py sales.csv --json

It reads the file and changes nothing. No cell values are printed for columns whose name looks personal (email,
phone, name, address ...) unless --show-personal is given. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

MISSING = {"", "na", "n/a", "nan", "null", "none", "-", "?"}
NUMBER = re.compile(r"^[-+]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?(?:[eE][-+]?\d+)?$")
DATE = re.compile(r"^(?:\d{4}-\d{1,2}-\d{1,2}(?:[T ].*)?|\d{1,2}[/.]\d{1,2}[/.]\d{2,4})$")
SLASH_DATE = re.compile(r"^(\d{1,2})[/.](\d{1,2})[/.]\d{2,4}$")
PERSONAL = re.compile(r"(?i)e-?mail|phone|mobile|address|birth|passport|iban|ssn|(?:^|[_ ])(?:first|last|full|user|customer)?"
                      r"[_ ]?name$")


def read_rows(path: Path, delimiter: str = "") -> tuple:
    """(header, rows, delimiter, encoding)"""
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "cp1252", "latin-1"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if not delimiter:
        first = text.split("\n", 1)[0]
        delimiter = max(",;\t|", key=first.count)
    rows = [r for r in csv.reader(text.splitlines(keepends=True), delimiter=delimiter) if r]
    if not rows:
        raise ValueError("the file is empty")
    return [h.strip() for h in rows[0]], rows[1:], delimiter, encoding


def number(value: str):
    value = value.strip()
    return float(value.replace(",", "")) if NUMBER.match(value) else None


def kind(value: str) -> str:
    value = value.strip()
    return "number" if NUMBER.match(value) else "date" if DATE.match(value) else "text"


def profile_column(name: str, values: list, show: bool) -> dict:
    present = [v.strip() for v in values if v.strip().lower() not in MISSING]
    # one code such as 00123 makes the whole column text: as numbers, the zeros would be lost
    codes = any(re.match(r"^0\d+$", v) for v in present)
    kinds = Counter("text" if codes else kind(v) for v in present)
    main = kinds.most_common(1)[0][0] if kinds else "empty"
    out = {"name": name, "type": main, "missing": len(values) - len(present), "distinct": len(set(present)),
           "warnings": []}
    warn = out["warnings"].append
    odd = len(present) - kinds[main]
    if odd and odd <= len(present) * 0.2:
        warn(f"{odd} value(s) are not a {main}")
    elif odd:
        out["type"] = "mixed"
    if main == "number" and not odd:
        nums = sorted(number(v) for v in present)
        out.update(min=nums[0], median=statistics.median(nums), mean=round(statistics.fmean(nums), 4), max=nums[-1],
                   sum=round(sum(nums), 4))
        if len(nums) >= 8:
            q1, _, q3 = statistics.quantiles(nums, n=4)
            far = [n for n in nums if n < q1 - 3 * (q3 - q1) or n > q3 + 3 * (q3 - q1)]
            if far and q3 > q1:
                warn(f"{len(far)} value(s) far outside the usual range")
    if main == "date":
        parts = [SLASH_DATE.match(v) for v in present]
        parts = [(int(m.group(1)), int(m.group(2))) for m in parts if m]
        if parts and all(a <= 12 and b <= 12 for a, b in parts):
            warn("day and month cannot be told apart (01/02): ask which comes first")
        elif any(a > 12 for a, _ in parts) and any(b > 12 for _, b in parts):
            warn("mixes day-first and month-first dates")
        iso = [v for v in present if v[:4].isdigit()]
        if len(iso) == len(present):
            out.update(min=min(iso), max=max(iso))
    if main == "text":
        folded = defaultdict(set)
        for v in set(present):
            folded[re.sub(r"\s+", " ", v).lower()].add(v)
        same = sum(1 for g in folded.values() if len(g) > 1)
        if same:
            warn(f"{same} value(s) are written in more than one way (capitals or spaces)")
        if show and out["distinct"] <= 50:
            out["top"] = Counter(present).most_common(5)
    if any(v != v.strip() for v in values):
        warn("some values have spaces around them")
    return out


def profile(path: Path, delimiter: str = "", show_personal: bool = False) -> dict:
    header, rows, delimiter, encoding = read_rows(path, delimiter)
    width = len(header)
    bad = [i for i, r in enumerate(rows, 2) if len(r) != width]
    good = [r for r in rows if len(r) == width]
    warnings = []
    if bad:
        warnings.append(f"{len(bad)} row(s) have the wrong number of cells and are left out (first: record {bad[0]})")
    if len(set(header)) < width or "" in header:
        warnings.append("column names are empty or repeated")
    copies = len(good) - len({tuple(r) for r in good})
    if copies:
        warnings.append(f"{copies} row(s) are exact copies of another row")
    if encoding not in ("utf-8-sig", "utf-16"):
        warnings.append(f"not UTF-8: read as {encoding}; check that accented letters look right")
    columns = [profile_column(h, [r[i] for r in good], show_personal or not PERSONAL.search(h))
               for i, h in enumerate(header)]
    return {"file": path.name, "rows": len(good), "delimiter": delimiter, "encoding": encoding, "warnings": warnings,
            "columns": columns}


def group_totals(path: Path, by: str, total: str, delimiter: str = "") -> dict:
    header, rows, _, _ = read_rows(path, delimiter)
    for name in (by, total):
        if name not in header:
            raise ValueError(f"no column {name!r}; columns: {', '.join(header)}")
    b, t = header.index(by), header.index(total)
    sums, counts, skipped = defaultdict(float), Counter(), 0
    for r in rows:
        value = number(r[t]) if len(r) == len(header) else None
        if value is None:
            skipped += 1
            continue
        sums[r[b].strip()] += value
        counts[r[b].strip()] += 1
    groups = [{"group": g, "rows": counts[g], "sum": round(s, 4)} for g, s in sorted(sums.items(), key=lambda x: -x[1])]
    return {"by": by, "sum_of": total, "skipped_rows": skipped, "groups": groups}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--delimiter", default="", help="default: found from the first line")
    ap.add_argument("--by", help="with --sum: the column to group by")
    ap.add_argument("--sum", help="with --by: the column to add up")
    ap.add_argument("--show-personal", action="store_true", help="also print values of columns that look personal")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if bool(args.by) != bool(args.sum):
        ap.error("use --by and --sum together")
    try:
        if args.by:
            result = group_totals(args.file, args.by, args.sum, args.delimiter)
        else:
            result = profile(args.file, args.delimiter, args.show_personal)
    except (OSError, ValueError, csv.Error) as e:
        print(f"cannot read {args.file}: {e}", file=sys.stderr)
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.by:
        for g in result["groups"]:
            print(f"{g['sum']:>16,.2f}  {g['rows']:>7} row(s)  {g['group'] or '(empty)'}")
        print(f"{result['skipped_rows']} row(s) skipped: no number in {args.sum}")
    else:
        print(f"{result['file']}: {result['rows']} rows, {len(result['columns'])} columns, {result['encoding']}")
        for w in result["warnings"]:
            print(f"  ! {w}")
        for c in result["columns"]:
            span = f"  {c['min']} .. {c['max']}" if "min" in c else ""
            mid = f"  median {c['median']}  mean {c['mean']}  sum {c['sum']}" if "median" in c else ""
            print(f"  {c['name']}: {c['type']}, {c['missing']} missing, {c['distinct']} distinct{span}{mid}")
            if c.get("top"):
                print("      " + ", ".join(f"{v} ({n})" for v, n in c["top"]))
            for w in c["warnings"]:
                print(f"      ! {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
