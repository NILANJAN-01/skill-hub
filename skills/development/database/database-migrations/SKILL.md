---
name: database-migrations
description: "Change a live database schema without downtime or lost data: expand, backfill, switch, contract, with a script that finds locking and destructive SQL in PostgreSQL and MySQL migrations. Use when adding, renaming, retyping or dropping a column, table, index or constraint, or when a migration locks, times out or must be rolled back."
license: MIT
compatibility: The audit script needs Python 3.8+ (standard library only) and reads .sql files. The process fits any SQL database and migration tool.
metadata:
  title: "Database migrations"
  category: database-tools
---

# Database migrations

**The failure this prevents:** a migration that worked on a small test database, then locked the production table or deleted a column the running app still reads.

`scripts/` and `references/` are inside this skill's folder.

## When to use

- Any schema change to a database with real data, and reviewing one.
- A migration hangs, times out or failed halfway.

## When NOT to use

- A throwaway database with no data to keep: change it directly.

## Procedure

1. **Learn the facts.** Database and version, table size, traffic, migration tool, how the app is deployed. Ask for the row count if you cannot read it. "Small" today may not be small in production.
2. **Assume old and new code run at the same time.** During a deployment, and after a rollback, they do. Every step must work with both.
3. **Split the change into steps**, each its own migration and deployment:

   | Step | What happens |
   |---|---|
   | Expand | Add the new column, table or index. Nothing uses it yet |
   | Write both | The app writes old and new |
   | Backfill | Copy old rows in small batches, outside the schema migration |
   | Switch | The app reads the new one. Compare old and new first |
   | Contract | Days later, stop writing the old one; then drop it |

   Adding a nullable column needs only the first step. A rename or type change needs them all.
4. **Write the SQL** with the safe forms in [references/safe-forms.md](references/safe-forms.md). For a migration written in code, print its SQL and review that.
5. **Audit it:**
   ```bash
   python scripts/migration_audit.py db/migrations
   python scripts/migration_audit.py db/migrations --dialect mysql
   ```
   Every finding needs a fix or a written reason ("table has 200 rows").
6. **Rehearse on a copy** with production-like size and data rules: run it, time it, run the old app's tests against the new schema, then undo it.
7. **Say how to go back**, per step. A dropped column comes back only from a backup, so "roll back" is not an answer for the contract step.

**Finished when:** each step was run on a copy and timed, works with the old and the new code, and has a way back.

## Report

> **Steps:** ... **Locks:** which table, how long on the copy. **Way back:** per step. **Not checked:** ...

## Safety rules for the agent

- Never run a migration, or any write, on production or a shared database. Give the user the commands.
- Before `DROP`, `TRUNCATE`, or `UPDATE`/`DELETE` without `WHERE`: show what is lost, and ask.
- Never edit a migration that has already run anywhere else. Add a new one.
- Use masked or invented data in copies, not real personal data.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Migration waits, then all queries wait | It queues behind a long query, and everything queues behind it. Set a short lock timeout and retry |
| `CREATE INDEX CONCURRENTLY cannot run inside a transaction block` | Switch off the migration tool's transaction for that file |
| Concurrent index build failed | PostgreSQL leaves an `INVALID` index: drop it concurrently, then build again |
| Failed halfway | PostgreSQL undoes a schema change inside a transaction. MySQL commits each statement: check what exists before you rerun |
| Backfill slows the app | Smaller batches with a pause, by primary key; watch replica delay |
