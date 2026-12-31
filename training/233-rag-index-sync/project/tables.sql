CREATE TABLE IF NOT EXISTS help_chunks (
    id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    doc       text NOT NULL,          -- 원본 파일 이름
    no        int  NOT NULL,          -- 문서 안의 문단 번호
    title     text NOT NULL,
    scope     text NOT NULL,          -- 고객, 상담팀, 관리자
    starts_on date NOT NULL,          -- 시행일
    ends_on   date,                   -- 종료일. 없으면 NULL
    content   text NOT NULL,
    hash      text NOT NULL,          -- content의 SHA-256
    model     text NOT NULL,          -- 벡터를 만든 임베딩 모델
    embedding vector(1024) NOT NULL,
    UNIQUE (model, doc, no)
);

CREATE TABLE IF NOT EXISTS help_syncs (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model       text NOT NULL,
    finished_at timestamptz NOT NULL DEFAULT now(),
    summary     text NOT NULL
);
