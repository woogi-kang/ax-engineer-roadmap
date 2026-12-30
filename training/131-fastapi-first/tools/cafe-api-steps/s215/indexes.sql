CREATE INDEX IF NOT EXISTS orders_user_id_idx ON orders (user_id, id);
CREATE INDEX IF NOT EXISTS orders_status_id_idx ON orders (status, id);
