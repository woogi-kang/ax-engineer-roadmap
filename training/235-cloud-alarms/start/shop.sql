CREATE TABLE products (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL,
  price integer NOT NULL CHECK (price > 0)
);

CREATE TABLE orders (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id integer NOT NULL REFERENCES products (id),
  qty integer NOT NULL CHECK (qty BETWEEN 1 AND 10),
  unit_price integer NOT NULL CHECK (unit_price > 0)
);

INSERT INTO products (name, price) VALUES ('스프링노트', 4500), ('볼펜', 5000), ('필통', 5500), ('가위', 4800);
