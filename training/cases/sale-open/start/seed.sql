-- 상품 3,000개와 주문 1,000,000건을 만들어요. 데이터베이스 컨테이너를 처음 켤 때 한 번만 실행돼요.
CREATE TABLE products (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL,
  price integer NOT NULL CHECK (price > 0)
);

CREATE TABLE orders (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id integer NOT NULL REFERENCES products (id),
  qty integer NOT NULL CHECK (qty BETWEEN 1 AND 10)
);

INSERT INTO products (name, price)
SELECT
  (ARRAY['스프링노트', '볼펜', '필통', '가위', '엽서', '스탬프'])[1 + n % 6] || ' ' || n || '번',
  1000 + (n * 37 % 90) * 100
FROM generate_series(1, 3000) AS n;

SELECT setseed(0.2);

INSERT INTO orders (product_id, qty)
SELECT 1 + floor(3000 * random() ^ 2)::int * 1237 % 3000, 1 + floor(random() * 3)::int
FROM generate_series(1, 1000000);

VACUUM ANALYZE;
