-- 연습용 주문 1,000,000건을 넣어요. 고객도 1,000명 더해요.
-- 되돌리기: TRUNCATE orders; DELETE FROM users WHERE name LIKE '연습고객%';
INSERT INTO users (name, password_hash)
SELECT '연습고객' || n, '로그인하지 않아요' FROM generate_series(1, 1000) AS n
ON CONFLICT (name) DO NOTHING;

SELECT setseed(0.2);

INSERT INTO orders (product_id, user_id, qty, status, unit_price)
SELECT
  product_id, user_id, qty, status,
  (SELECT price FROM products WHERE products.id = picked.product_id)
FROM (
  SELECT
    m.ids[1 + floor(random() * cardinality(m.ids))::int] AS product_id,
    u.ids[1 + floor(random() * cardinality(u.ids))::int] AS user_id,
    1 + floor(random() * 3)::int AS qty,
    CASE WHEN n > 999970 THEN '접수' ELSE '완료' END AS status
  FROM generate_series(1, 1000000) AS n,
    (SELECT array_agg(id ORDER BY id) AS ids FROM products) AS m,
    (SELECT array_agg(id ORDER BY id) AS ids FROM users) AS u
) AS picked;

VACUUM ANALYZE orders;
SELECT count(*) AS "주문 수" FROM orders;
