CREATE TABLE IF NOT EXISTS photos (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id integer NOT NULL REFERENCES products (id) ON DELETE CASCADE,
  name text NOT NULL UNIQUE
);

CREATE INDEX IF NOT EXISTS photos_product_id_idx ON photos (product_id, id);
