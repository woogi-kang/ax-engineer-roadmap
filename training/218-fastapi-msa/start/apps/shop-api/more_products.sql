INSERT INTO products (name, price) SELECT '연습 상품 ' || n, 4000 FROM generate_series(1, 26) AS n;
INSERT INTO photos (product_id, name)
SELECT products.id, 'practice-' || products.id || '-' || n || '.webp' FROM products, generate_series(1, 2) AS n;
