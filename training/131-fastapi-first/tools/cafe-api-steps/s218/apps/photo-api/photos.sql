CREATE TABLE IF NOT EXISTS photos (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  menu_id integer NOT NULL,
  name text NOT NULL UNIQUE,
  status text NOT NULL DEFAULT '완료'
);

CREATE INDEX IF NOT EXISTS photos_menu_id_idx ON photos (menu_id, id);
