SET lock_timeout = '2s';
UPDATE orders SET paid_price = unit_price WHERE paid_price IS NULL;
ALTER TABLE orders ALTER COLUMN unit_price DROP NOT NULL;
