-- 3차원 연습 벡터로 pgvector를 먼저 손에 익혀요.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE toy (
    id   serial PRIMARY KEY,
    name text,
    v    vector(3)
);

INSERT INTO toy (name, v) VALUES
    ('라떼',     '[0.9, 0.1, 0.0]'),
    ('카페라떼', '[0.85, 0.15, 0.05]'),
    ('주차',     '[0.0, 0.2, 0.9]');

SELECT name, v <=> '[0.88, 0.12, 0.02]' AS distance
FROM toy
ORDER BY distance
LIMIT 2;
