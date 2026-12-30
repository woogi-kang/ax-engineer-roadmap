INSERT INTO menus (name, price) SELECT '연습 메뉴 ' || n, 4000 FROM generate_series(1, 26) AS n;
INSERT INTO photos (menu_id, name)
SELECT menus.id, 'practice-' || menus.id || '-' || n || '.webp' FROM menus, generate_series(1, 2) AS n;
