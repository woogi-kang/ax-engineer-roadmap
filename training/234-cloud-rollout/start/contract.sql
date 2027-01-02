SET lock_timeout = '2s';
ALTER TABLE orders ALTER COLUMN paid_price SET NOT NULL;
ALTER TABLE orders DROP COLUMN unit_price;
