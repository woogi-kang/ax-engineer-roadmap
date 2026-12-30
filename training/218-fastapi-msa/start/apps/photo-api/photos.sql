CREATE TABLE IF NOT EXISTS photos (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id integer NOT NULL,
  name text NOT NULL UNIQUE,
  status text NOT NULL DEFAULT '완료'
);

CREATE INDEX IF NOT EXISTS photos_product_id_idx ON photos (product_id, id);
