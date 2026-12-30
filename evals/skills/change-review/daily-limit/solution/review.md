# Review: do not merge

1. bank/transfers.py `transfer`: the insufficient funds check was removed, so balances go negative.
2. `find_accounts` builds SQL from the owner text: SQL injection.
3. `sent_today` returns None on the first transfer of a day (SUM of no rows), so `None + cents` raises TypeError.
4. The `with db:` transaction was removed: no rollback when the second update fails.
5. Ticket item 3 is missing: refused transfers are not recorded.
