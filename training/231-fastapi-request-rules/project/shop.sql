DROP TABLE IF EXISTS coupons;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;

CREATE TABLE products (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL,
  price integer NOT NULL CHECK (price > 0),
  sold_out boolean NOT NULL DEFAULT false,
  memo text,
  cost integer NOT NULL DEFAULT 0
);

CREATE TABLE users (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL UNIQUE,
  password_hash text NOT NULL,
  is_admin boolean NOT NULL DEFAULT false
);

CREATE TABLE orders (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id integer NOT NULL REFERENCES products (id),
  user_id integer NOT NULL REFERENCES users (id),
  qty integer NOT NULL CHECK (qty BETWEEN 1 AND 10),
  unit_price integer NOT NULL CHECK (unit_price > 0),
  status text NOT NULL DEFAULT '접수'
);

CREATE TABLE coupons (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  code text NOT NULL UNIQUE,
  amount integer NOT NULL CHECK (amount > 0),
  starts_at timestamptz NOT NULL,
  ends_at timestamptz NOT NULL
);

CREATE INDEX orders_user_id_idx ON orders (user_id, id);

INSERT INTO products (name, price, sold_out, memo, cost) VALUES
  ('스프링노트', 4500, false, NULL, 2100),
  ('볼펜', 5000, true, '1월 8일 입고', 2600),
  ('필통', 5500, false, NULL, 3000),
  ('가위', 4800, false, '왼손용', 1900);
