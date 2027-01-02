"""고객마다 하루에 쓸 토큰 수를 제한해요."""

import sqlite3
from datetime import datetime, timedelta, timezone

LIMIT = 3000
KST = timezone(timedelta(hours=9))


def connect(path):
    conn = sqlite3.connect(path, autocommit=True)
    conn.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT, customer TEXT, tokens INTEGER, PRIMARY KEY (day, customer))")
    return conn


conn = connect("usage.db")


def reserve(customer, need):
    """need만큼 미리 더해요. 한도 안이면 날짜를, 넘으면 None을 반환해요."""
    day = datetime.now(KST).date().isoformat()
    if need > LIMIT:
        return None
    rows = conn.execute(
        """
        INSERT INTO usage VALUES (?, ?, ?)
        ON CONFLICT (day, customer) DO UPDATE SET tokens = tokens + excluded.tokens
        WHERE tokens + excluded.tokens <= ?
        RETURNING tokens
        """,
        (day, customer, need, LIMIT),
    ).fetchall()
    return day if rows else None


def settle(day, customer, need, used):
    """미리 더한 need를 실제로 쓴 used로 바꿔요."""
    conn.execute(
        "UPDATE usage SET tokens = tokens + ? WHERE day = ? AND customer = ?",
        (used - need, day, customer),
    )


def used_today(customer):
    day = datetime.now(KST).date().isoformat()
    row = conn.execute("SELECT tokens FROM usage WHERE day = ? AND customer = ?", (day, customer)).fetchone()
    return row[0] if row else 0
