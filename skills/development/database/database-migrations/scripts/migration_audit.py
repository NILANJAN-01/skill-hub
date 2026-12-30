#!/usr/bin/env python3
"""Find SQL in migrations that locks a busy table, rewrites it, deletes data or breaks the running app.

    python migration_audit.py db/migrations                    # PostgreSQL
    python migration_audit.py db/migrations --dialect mysql
    python migration_audit.py 042_add_index.sql --fail-on error   # for CI; also: warn

It reads .sql files; no database is contacted. Tables created in the same file are new and empty, so locks on
them are not reported. Down migrations (*.down.sql) are skipped. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LEVELS = ["info", "warn", "error"]
TOKENS = re.compile(r"--[^\n]*|/\*.*?\*/|'(?:''|\\.|[^'\\])*'|(\$\w*\$).*?\1", re.S)
NAME = r"(?:IF\s+(?:NOT\s+)?EXISTS\s+)?(?:ONLY\s+)?([\w.\"`]+)"
PER_ROW = r"DEFAULT\s+\(?\s*(?:gen_random_uuid|uuid_generate_v\d|uuidv\d|random|clock_timestamp|timeofday|nextval)\b"


def statements(sql: str) -> list:
    """[(line number, statement)] with comments, strings and dollar-quoted bodies blanked."""
    def blank(m):
        text = m.group(0)
        return "''" + re.sub(r"[^\n]", "", text) if text[0] in "'$" else re.sub(r"[^\n]", " ", text)
    clean, out, at = TOKENS.sub(blank, sql), [], 0
    for part in clean.split(";"):
        body = part.strip()
        if body:
            line = clean.count("\n", 0, at + len(part) - len(part.lstrip())) + 1
            out.append((line, re.sub(r"\s+", " ", body)))
        at += len(part) + 1
    return out


def bare(name: str) -> str:
    return name.replace('"', "").replace("`", "").split(".")[-1].lower()


def audit_source(sql: str, dialect: str = "postgres") -> list:
    out, new, in_transaction, limited, locks = [], set(), False, False, 0
    pg = dialect == "postgres"

    def has(pattern, text):
        return re.search(pattern, text, re.I)

    def add(rule, level, line, advice):
        out.append({"rule": rule, "level": level, "line": line, "advice": advice})

    for n, s in statements(sql):
        if has(r"^(BEGIN|START TRANSACTION)\b", s):
            in_transaction = True
        elif has(r"^(COMMIT|END|ROLLBACK)\b", s):
            in_transaction = False
        if has(r"\block_timeout\b|\block_wait_timeout\b", s):
            limited = True
        m = has(r"^CREATE\s+(?:\w+\s+)?TABLE\s+" + NAME, s)
        if m:
            new.add(bare(m.group(1)))
        if has(r"^DROP\s+TABLE\b", s):
            add("drop-table", "error", n, "deletes the data, and the running app may still use the table")
        if has(r"^TRUNCATE\b", s):
            add("deletes-all-rows", "error", n, "empties the table")
        if has(r"^(?:UPDATE|DELETE)\b", s) and not has(r"\bWHERE\b", s):
            add("no-where", "error", n, "changes every row in one transaction: add WHERE, and work in batches")
        m = has(r"^CREATE\s+(?:UNIQUE\s+)?INDEX\s+(CONCURRENTLY\s+)?.*?\bON\s+(?:ONLY\s+)?([\w.\"`]+)", s)
        if m and pg and bare(m.group(2)) not in new:
            if not m.group(1):
                add("blocking-index", "error", n, "blocks writes while it builds: CREATE INDEX CONCURRENTLY")
            elif in_transaction:
                add("concurrent-in-transaction", "error", n, "CONCURRENTLY cannot run inside a transaction")
        m = has(r"^ALTER\s+TABLE\s+" + NAME, s)
        if not m or bare(m.group(1)) in new:
            continue
        locks = locks or n
        if has(r"\bDROP\s+(?:COLUMN\b|(?!CONSTRAINT|DEFAULT|NOT|INDEX|KEY|PRIMARY|FOREIGN|CHECK|IDENTITY|EXPRESSION|PARTITION)\w)", s):
            add("drop-column", "error", n, "deletes data; first release an app version that does not use the column")
        if has(r"\bRENAME\s+(?!CONSTRAINT|INDEX|KEY)", s) or has(r"\bCHANGE\s+(?:COLUMN\s+)?\S+", s) and not pg:
            add("rename", "error", n, "the running app still uses the old name: add new, copy, switch, then drop")
        if has(r"\bADD\s+(?:COLUMN\s+)?(?!CONSTRAINT|INDEX|KEY|UNIQUE|PRIMARY|FOREIGN|CHECK)[^,]*\bNOT\s+NULL\b", s) \
                and not has(r"\bDEFAULT\b|\bGENERATED\b|\bSERIAL\b|\bBIGSERIAL\b", s):
            add("required-column", "error", n, "fails when the table has rows, and old code does not fill it: "
                "add it nullable or with a default")
        if pg:
            if has(PER_ROW, s) and has(r"\bADD\b", s) or has(r"\bADD\b.*\b(?:SMALL|BIG)?SERIAL\b|\bADD\s+(?:COLUMN\s+)?[^,]*\bGENERATED\b", s) \
                    and not has(r"\bVIRTUAL\b", s):
                add("table-rewrite", "warn", n, "a value per row rewrites the whole table under a full lock: add it "
                    "nullable, set the default, then fill in batches")
            if has(r"\bADD\b.*\b(?:FOREIGN\s+KEY|REFERENCES|CHECK)\b", s) and not has(r"\bNOT\s+VALID\b", s):
                add("constraint-scan", "warn", n, "checks every row while holding a lock: NOT VALID, then VALIDATE "
                    "CONSTRAINT later")
            if has(r"\bADD\b.*\b(?:UNIQUE|PRIMARY\s+KEY)\b", s) and not has(r"\bUSING\s+INDEX\b", s):
                add("blocking-index", "error", n, "builds an index under a full lock: build it CONCURRENTLY, then "
                    "ADD CONSTRAINT ... USING INDEX")
            if has(r"\bSET\s+NOT\s+NULL\b", s):
                add("not-null-scan", "warn", n, "reads the whole table under a full lock unless a valid CHECK "
                    "(column IS NOT NULL) exists")
            if has(r"\bALTER\s+(?:COLUMN\s+)?\S+\s+(?:SET\s+DATA\s+)?TYPE\b", s):
                add("type-change", "warn", n, "usually rewrites the table under a full lock: use a new column")
        else:
            if has(r"\bMODIFY\b", s):
                add("type-change", "warn", n, "a type change copies the table and blocks writes: use a new column")
            if not has(r"\bALGORITHM\s*=\s*(?:INSTANT|INPLACE)\b", s):
                add("no-algorithm", "info", n, "add ALGORITHM=INSTANT, or ALGORITHM=INPLACE, LOCK=NONE, so it fails "
                    "instead of blocking")
    if pg and locks and not limited:
        add("no-lock-timeout", "info", locks, "start with SET lock_timeout = '5s', so it gives up instead of blocking everyone")
    return sorted(out, key=lambda f: f["line"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="a migrations folder or one .sql file")
    ap.add_argument("--dialect", choices=["postgres", "mysql"], default="postgres")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["warn", "error"], help="exit 1 when something this serious is found")
    args = ap.parse_args(argv)
    files = [args.path] if args.path.is_file() else sorted(
        p for p in args.path.rglob("*.sql") if not re.search(r"(?:^|[._-])down\.sql$", p.name))
    if not files:
        print(f"no .sql files: {args.path} (for migrations written in code, print their SQL first)", file=sys.stderr)
        return 2
    found = []
    for p in files:
        text = p.read_text(encoding="utf-8-sig", errors="replace")
        found += [dict(f, file=p.as_posix()) for f in audit_source(text, args.dialect)]
    if args.json:
        print(json.dumps({"files": len(files), "findings": found}, indent=2))
    else:
        for f in found:
            print(f"{f['level']:<5} {f['file']}:{f['line']}  {f['rule']}: {f['advice']}")
        print(f"{len(files)} file(s), {len(found)} finding(s)")
    return int(bool(args.fail_on) and any(LEVELS.index(f["level"]) >= LEVELS.index(args.fail_on) for f in found))


if __name__ == "__main__":
    sys.exit(main())
