SET lock_timeout = '2s';
ALTER TABLE orders ADD COLUMN paid_price integer CHECK (paid_price > 0);
