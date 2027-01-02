-- 숫자 세 개짜리 벡터로 pgvector를 먼저 연습해요.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE toy (
    id   serial PRIMARY KEY,
    name text,
    v    vector(3)
);

INSERT INTO toy (name, v) VALUES
    ('노트',       '[0.9, 0.1, 0.0]'),
    ('스프링노트', '[0.85, 0.15, 0.05]'),
    ('휴무',       '[0.0, 0.2, 0.9]');

SELECT name, v <=> '[0.88, 0.12, 0.02]' AS distance
FROM toy
ORDER BY distance
LIMIT 2;
