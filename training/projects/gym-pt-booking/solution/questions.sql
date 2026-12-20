-- 운영자가 묻는 질문 10개와 답

-- 1. 이용 중인 회원 가운데 전화번호를 남기지 않은 사람은 누구예요?
SELECT member_id, name, joined_on
FROM members
WHERE status = '이용중' AND phone IS NULL;

-- 2. 12월 수업 중 수강료가 20만 원 이상인 수업을 비싼 순서로 보여 주세요.
SELECT title AS 수업, fee AS 수강료, capacity AS 정원
FROM classes
WHERE class_month = '2026-12' AND fee >= 200000
ORDER BY fee DESC;

-- 3. 수업마다 시간대(오전, 오후, 저녁)를 붙여 주세요.
SELECT class_id, title, start_time,
       CASE
           WHEN start_time < '12:00' THEN '오전'
           WHEN start_time < '18:00' THEN '오후'
           ELSE '저녁'
       END AS 시간대
FROM classes
ORDER BY start_time;

-- 4. 수업마다 예약이 몇 건이고, 평균 몇 번 나왔어요?
SELECT class_id, COUNT(*) AS 예약수, ROUND(AVG(visits), 1) AS 평균출석
FROM bookings
GROUP BY class_id
ORDER BY class_id;

-- 5. 예약을 5건 이상 받은 트레이너는 누구예요?
SELECT t.name AS 트레이너, COUNT(*) AS 예약수
FROM bookings b
JOIN classes c ON b.class_id = c.class_id
JOIN trainers t ON c.trainer_id = t.trainer_id
GROUP BY t.name
HAVING COUNT(*) >= 5
ORDER BY 예약수 DESC;

-- 6. 회원 이름을 붙인 예약표에 출석 등급을 달아 주세요.
SELECT b.booking_id, m.name AS 회원, c.title AS 수업, b.visits AS 출석,
       CASE
           WHEN b.visits >= 6 THEN '꾸준'
           WHEN b.visits >= 3 THEN '보통'
           ELSE '분발'
       END AS 등급
FROM bookings b
JOIN members m ON b.member_id = m.member_id
JOIN classes c ON b.class_id = c.class_id
ORDER BY b.booking_id;

-- 7. 맡은 수업이 하나도 없는 트레이너가 있어요?
SELECT t.trainer_id, t.name, t.specialty
FROM trainers t
LEFT JOIN classes c ON t.trainer_id = c.trainer_id
WHERE c.class_id IS NULL;

-- 8. 연말 인사 문자를 보낼 명단: 트레이너와 이용 중인 회원을 한 명단으로
SELECT '트레이너' AS 구분, name FROM trainers
UNION ALL
SELECT '회원', name FROM members WHERE status = '이용중';

-- 9. 출석이 전체 평균보다 많은 예약은 누구의 어느 수업이에요?
SELECT m.name AS 회원, b.class_id, b.visits
FROM bookings b
JOIN members m ON b.member_id = m.member_id
WHERE b.visits > (SELECT AVG(visits) FROM bookings)
ORDER BY b.visits DESC, b.class_id;

-- 10. 자리가 다 찬 수업은 어디예요?
SELECT c.class_id, c.title, c.capacity, cnt.booked AS 예약수
FROM (
    SELECT class_id, COUNT(*) AS booked
    FROM bookings
    GROUP BY class_id
) AS cnt
JOIN classes c ON cnt.class_id = c.class_id
WHERE cnt.booked >= c.capacity
ORDER BY c.class_id;
