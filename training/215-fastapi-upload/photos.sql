CREATE TABLE IF NOT EXISTS photos (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  menu_id integer NOT NULL REFERENCES menus (id) ON DELETE CASCADE,
  name text NOT NULL UNIQUE
);

CREATE INDEX IF NOT EXISTS photos_menu_id_idx ON photos (menu_id, id);
