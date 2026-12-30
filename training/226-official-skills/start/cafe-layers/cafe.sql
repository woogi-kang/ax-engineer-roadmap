DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS menus;
DROP TABLE IF EXISTS users;

CREATE TABLE menus (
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
  menu_id integer NOT NULL REFERENCES menus (id),
  user_id integer NOT NULL REFERENCES users (id),
  qty integer NOT NULL CHECK (qty BETWEEN 1 AND 10),
  status text NOT NULL DEFAULT '접수'
);

INSERT INTO menus (name, price, sold_out) VALUES
  ('아메리카노', 4500, false),
  ('라떼', 5000, true),
  ('모카', 5500, false),
  ('녹차', 4800, false);

INSERT INTO users (name, password_hash) VALUES
  ('전화 주문', '$argon2id$v=19$m=65536,t=3,p=4$hus4ngkR9rfemFnAayGdlA$R+l2DO9soxCNRuIBl5qMwOWVH2OaaBhO95xdLcjM8PA');
