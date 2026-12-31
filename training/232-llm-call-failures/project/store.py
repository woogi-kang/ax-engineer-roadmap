"""끝난 리뷰를 하나씩 저장해요. 다시 실행하면 저장한 리뷰는 건너뛰어요."""

import sqlite3

conn = sqlite3.connect("results.db", autocommit=True)
conn.execute("""
    CREATE TABLE IF NOT EXISTS verdicts (
        job TEXT, review_id INTEGER, status TEXT NOT NULL, label TEXT, reason TEXT, tokens INTEGER,
        PRIMARY KEY (job, review_id)
    )
""")


def done_ids(job):
    """이 작업에서 이미 저장한 리뷰 번호예요."""
    return {row[0] for row in conn.execute("SELECT review_id FROM verdicts WHERE job = ?", (job,))}


def save(job, review_id, status, answer, tokens):
    label, reason = (answer.label, answer.reason) if answer else (None, None)
    conn.execute(
        "INSERT OR REPLACE INTO verdicts VALUES (?, ?, ?, ?, ?, ?)",
        (job, review_id, status, label, reason, tokens),
    )


def summary(job):
    """상태와 분류마다 몇 건인지 세요."""
    sql = "SELECT status, label, count(*) FROM verdicts WHERE job = ? GROUP BY 1, 2 ORDER BY 3 DESC"
    return conn.execute(sql, (job,)).fetchall()
