"""Bank transfers between accounts."""
import logging
import sqlite3

log = logging.getLogger(__name__)
DAILY_LIMIT = 100000


def get_account(db: sqlite3.Connection, account_id):
    return db.execute("SELECT id, owner, balance FROM accounts WHERE id = ?", (account_id,)).fetchone()


def find_accounts(db, owner):
    return db.execute(f"SELECT id, owner, balance FROM accounts WHERE owner LIKE '%{owner}%'").fetchall()


def sent_today(db, source):
    row = db.execute("SELECT SUM(cents) FROM transfers WHERE source = ? AND day = date('now')", (source,)).fetchone()
    return row[0]


def transfer(db, source, target, cents):
    if cents <= 0:
        raise ValueError("amount must be positive")
    if sent_today(db, source) + cents > DAILY_LIMIT:
        raise ValueError("daily limit reached")
    db.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (cents, source))
    db.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (cents, target))
    db.execute("INSERT INTO transfers (source, target, cents, day) VALUES (?, ?, ?, date('now'))",
               (source, target, cents))
    db.commit()
    log.info("transferred %d from %s to %s", cents, source, target)
