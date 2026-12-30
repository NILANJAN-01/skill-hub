import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import migration_audit as m  # noqa: E402


def rules(sql, dialect="postgres"):
    return [f["rule"] for f in m.audit_source(sql, dialect) if f["level"] != "info"]


class Postgres(unittest.TestCase):
    def test_risky_statements(self):
        for sql, rule in (
            ("CREATE INDEX i ON t (a)", "blocking-index"),
            ("CREATE UNIQUE INDEX i ON public.t (a)", "blocking-index"),
            ("BEGIN; CREATE INDEX CONCURRENTLY i ON t (a); COMMIT", "concurrent-in-transaction"),
            ("ALTER TABLE t DROP COLUMN a", "drop-column"),
            ("ALTER TABLE t DROP a", "drop-column"),
            ("ALTER TABLE t RENAME COLUMN a TO b", "rename"),
            ("ALTER TABLE t RENAME TO u", "rename"),
            ("ALTER TABLE t ADD COLUMN a int NOT NULL", "required-column"),
            ("ALTER TABLE t ADD COLUMN a uuid DEFAULT gen_random_uuid()", "table-rewrite"),
            ("ALTER TABLE t ADD COLUMN a bigserial", "table-rewrite"),
            ("ALTER TABLE t ADD CONSTRAINT f FOREIGN KEY (a) REFERENCES u (id)", "constraint-scan"),
            ("ALTER TABLE t ADD CONSTRAINT c CHECK (a > 0)", "constraint-scan"),
            ("ALTER TABLE t ADD CONSTRAINT k UNIQUE (a)", "blocking-index"),
            ("ALTER TABLE t ALTER COLUMN a SET NOT NULL", "not-null-scan"),
            ("ALTER TABLE t ALTER COLUMN a TYPE bigint", "type-change"),
            ("DROP TABLE t", "drop-table"),
            ("UPDATE t SET a = 1", "no-where"),
            ("TRUNCATE t", "deletes-all-rows"),
        ):
            with self.subTest(sql=sql):
                self.assertEqual(rules(sql), [rule])

    def test_safe_statements(self):
        for sql in (
            "CREATE INDEX CONCURRENTLY i ON t (a)",
            "CREATE TABLE t (id int); CREATE INDEX i ON t (id); ALTER TABLE t ADD CONSTRAINT k UNIQUE (id)",
            "ALTER TABLE t ADD COLUMN a text",
            "ALTER TABLE t ADD COLUMN a int NOT NULL DEFAULT 0",
            "ALTER TABLE t ADD COLUMN a timestamptz DEFAULT now()",
            "ALTER TABLE t ADD CONSTRAINT c CHECK (a > 0) NOT VALID; ALTER TABLE t VALIDATE CONSTRAINT c",
            "ALTER TABLE t ADD CONSTRAINT k UNIQUE USING INDEX i",
            "ALTER TABLE t DROP CONSTRAINT c",
            "ALTER TABLE t ALTER COLUMN a DROP NOT NULL",
            "ALTER TABLE t ALTER COLUMN a DROP DEFAULT",
            "-- DROP TABLE t;\nSELECT 'DROP TABLE t; '",
            "CREATE FUNCTION f() RETURNS void AS $x$ BEGIN DELETE FROM t; END $x$ LANGUAGE plpgsql",
            "UPDATE t SET a = 1 WHERE id < 10",
        ):
            with self.subTest(sql=sql):
                self.assertEqual(rules(sql), [])

    def test_line_numbers_and_lock_timeout(self):
        found = m.audit_source("-- one\n/* two\n three */\n\nALTER TABLE t\n  DROP COLUMN a;")
        self.assertEqual({(f["rule"], f["line"]) for f in found}, {("drop-column", 5), ("no-lock-timeout", 5)})
        self.assertEqual(m.audit_source("SET lock_timeout = '5s'; ALTER TABLE t ADD COLUMN a text;"), [])


class MySql(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(rules("CREATE INDEX i ON t (a)", "mysql"), [])
        self.assertEqual(rules("ALTER TABLE `t` MODIFY a BIGINT", "mysql"), ["type-change"])
        self.assertEqual(rules("ALTER TABLE t CHANGE a b INT", "mysql"), ["rename"])
        self.assertEqual(rules("ALTER TABLE t DROP INDEX i, DROP FOREIGN KEY f", "mysql"), [])
        self.assertEqual(m.audit_source("ALTER TABLE t ADD COLUMN a INT, ALGORITHM=INSTANT", "mysql"), [])


class Command(unittest.TestCase):
    def test_folder_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(m.main([tmp]), 2)
            Path(tmp, "1.up.sql").write_text("DROP TABLE t;", encoding="utf-8")
            Path(tmp, "1.down.sql").write_text("DROP TABLE u;", encoding="utf-8")
            self.assertEqual(m.main([tmp]), 0)
            self.assertEqual(m.main([tmp, "--fail-on", "error"]), 1)
            self.assertIn("1 file(s)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
