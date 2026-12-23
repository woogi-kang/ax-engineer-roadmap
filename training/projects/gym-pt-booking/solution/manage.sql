-- 운영 작업 두 가지: 지우기, 다음 달 수업 만들기

-- 1. 탈퇴한 회원의 예약을 지워 자리를 비워요. 같은 WHERE로 SELECT부터 해요.
SELECT b.booking_id, b.member_id, b.class_id
FROM bookings b
WHERE EXISTS (
    SELECT 1 FROM members m
    WHERE m.member_id = b.member_id AND m.status = '탈퇴'
)
ORDER BY b.booking_id;

DELETE FROM bookings b
WHERE EXISTS (
    SELECT 1 FROM members m
    WHERE m.member_id = b.member_id AND m.status = '탈퇴'
)
RETURNING b.booking_id, b.member_id, b.class_id;

-- 2. 12월에 예약이 3건 이상 남은 수업만 1월에도 열어요.
INSERT INTO classes (trainer_id, title, class_month, days, start_time, capacity, fee)
SELECT trainer_id, title, '2027-01', days, start_time, capacity, fee
FROM classes
WHERE class_month = '2026-12'
  AND class_id IN (
      SELECT class_id FROM bookings
      GROUP BY class_id
      HAVING COUNT(*) >= 3
  )
ORDER BY class_id;

SELECT class_id, title, class_month, days, start_time
FROM classes
WHERE class_month = '2027-01'
ORDER BY class_id;
