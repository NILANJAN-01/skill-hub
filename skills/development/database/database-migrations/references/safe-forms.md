# Safe forms

Checked against the PostgreSQL and MySQL 8.4 documentation. Not run against your database: rehearse on a copy.

## PostgreSQL

Start each schema migration with a limit, so that it gives up instead of blocking everyone:

```sql
SET lock_timeout = '5s';
```

| Change | Blocks | Safe form |
|---|---|---|
| Add an index | Writes, for the whole build | `CREATE INDEX CONCURRENTLY ...`, outside a transaction |
| Add a column | Briefly | Fine when nullable or with a constant default |
| Column with a default that differs per row (`gen_random_uuid()`, `random()`), identity, or stored generated | Everything, while the table is rewritten | Add it nullable, set the default, backfill in batches |
| Add a foreign key or check | Writes or everything, during the scan | `ADD CONSTRAINT ... NOT VALID`, then `VALIDATE CONSTRAINT` in a separate transaction |
| `SET NOT NULL` | Everything, during the scan | Add `CHECK (col IS NOT NULL) NOT VALID`, validate it, `SET NOT NULL` (skips the scan), drop the check |
| Add a unique constraint or primary key | Everything, during the build | `CREATE UNIQUE INDEX CONCURRENTLY`, then `ADD CONSTRAINT ... USING INDEX` |
| Change a type | Usually everything, during a rewrite | New column and the five steps |

## MySQL (InnoDB)

State what you expect. The statement then fails at once instead of quietly blocking:

```sql
ALTER TABLE orders ADD COLUMN note VARCHAR(200), ALGORITHM=INSTANT;
ALTER TABLE orders ADD INDEX idx_customer (customer_id), ALGORITHM=INPLACE, LOCK=NONE;
```

- Adding, dropping and renaming a column can be `INSTANT`. Adding a secondary index is `INPLACE` and allows writes.
- Changing a column's type copies the table and blocks writes. Use the five steps, or an online schema change tool.
- Each schema statement commits by itself. Put one change in each migration.

## Backfill in batches

Repeat until no row changes. Keep each batch under about a second.

```sql
UPDATE customers SET full_name = name
WHERE id IN (SELECT id FROM customers WHERE full_name IS NULL ORDER BY id LIMIT 1000);
```

MySQL does not accept `LIMIT` in that subquery; use ranges of `id` instead.

## Example: rename `name` to `full_name`

1. `ALTER TABLE customers ADD COLUMN full_name text;`
2. Deploy code that writes both columns and still reads `name`.
3. Backfill. Check that `SELECT count(*) FROM customers WHERE full_name IS DISTINCT FROM name` gives 0.
4. Deploy code that reads `full_name` and still writes both.
5. When a rollback is no longer likely, deploy code that does not use `name`. Then drop it.

Sources: [ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html), [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html), [InnoDB online DDL](https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-operations.html).
