import psycopg
from psycopg.rows import dict_row

DSN = "host=localhost port=5432 dbname=gym_pt user=postgres password=cafe1234"

CLASS_SQL = """
SELECT c.title, c.capacity, COUNT(b.booking_id) AS booked
FROM classes c
LEFT JOIN bookings b ON b.class_id = c.class_id
WHERE c.class_id = %s
GROUP BY c.class_id, c.title, c.capacity
"""

FOUND_SQL = "SELECT booking_id FROM bookings WHERE member_id = %s AND class_id = %s"

INSERT_SQL = "INSERT INTO bookings (member_id, class_id) VALUES (%s, %s)"


def book(conn, member_id, class_id):
    c = conn.execute(CLASS_SQL, (class_id,)).fetchone()
    if not c:
        print(f"{class_id}번 수업은 없어요")
        return

    found = conn.execute(FOUND_SQL, (member_id, class_id)).fetchone()
    if found:
        print(f"{member_id}번 회원은 이미 「{c['title']}」을(를) 예약했어요")
        return

    if c["booked"] >= c["capacity"]:
        print(f"「{c['title']}」은(는) 정원 {c['capacity']}명이 다 찼어요")
        return

    conn.execute(INSERT_SQL, (member_id, class_id))
    print(f"{member_id}번 회원이 「{c['title']}」을(를) 예약했어요 ({c['booked'] + 1}/{c['capacity']}명)")


with psycopg.connect(DSN, row_factory=dict_row) as conn:
    book(conn, 3, 6)    # 박지후가 어깨 재활을 예약해요
    book(conn, 3, 6)    # 같은 예약을 한 번 더
    book(conn, 10, 6)   # 임소율도 어깨 재활을 예약해요
    book(conn, 4, 99)   # 없는 수업 번호
