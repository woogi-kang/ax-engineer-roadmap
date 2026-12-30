DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;

CREATE TABLE products (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL,
  price integer NOT NULL CHECK (price > 0),
  sold_out boolean NOT NULL DEFAULT false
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
  status text NOT NULL DEFAULT '접수'
);

INSERT INTO products (name, price, sold_out) VALUES
  ('스프링노트', 4500, false),
  ('볼펜', 5000, true),
  ('필통', 5500, false),
  ('가위', 4800, false);

INSERT INTO users (name, password_hash, is_admin) VALUES
  ('haneul', '$argon2id$v=19$m=65536,t=3,p=4$gZ4dv3PPCSZlIzgXObFkaQ$Ky6mO5ooE/SFNWNnPlOdEJfZPl7ci0YNBSg7JP8eQ8s', false),
  ('boss', '$argon2id$v=19$m=65536,t=3,p=4$UZhb7SZkpG0fQbljY6T9aw$GCWexGQ5039xRClB+vrP7euhzTpT0LBFOpS1RSFB1fI', true);

INSERT INTO orders (product_id, user_id, qty) VALUES
  (1, 1, 2),
  (3, 1, 1),
  (4, 1, 3);
