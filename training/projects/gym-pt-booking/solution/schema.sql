-- 헬스장 PT 예약 데이터베이스: 표 네 개
-- 다시 칠 때를 생각해 자식 표부터 지우고, 부모 표부터 만들어요
DROP TABLE IF EXISTS bookings, classes, trainers, members;

CREATE TABLE members (
    member_id INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name      VARCHAR(20) NOT NULL,
    phone     VARCHAR(20) UNIQUE,
    joined_on DATE        NOT NULL,
    status    VARCHAR(10) NOT NULL DEFAULT '이용중' CHECK (status IN ('이용중', '탈퇴'))
);

CREATE TABLE trainers (
    trainer_id INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       VARCHAR(20) NOT NULL,
    specialty  VARCHAR(20) NOT NULL
);

CREATE TABLE classes (
    class_id    INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trainer_id  INTEGER     NOT NULL REFERENCES trainers (trainer_id),
    title       VARCHAR(30) NOT NULL,
    class_month VARCHAR(7)  NOT NULL,
    days        VARCHAR(10) NOT NULL,
    start_time  TIME        NOT NULL,
    capacity    INTEGER     NOT NULL CHECK (capacity BETWEEN 1 AND 10),
    fee         INTEGER     NOT NULL CHECK (fee >= 0)
);

CREATE TABLE bookings (
    booking_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    member_id  INTEGER NOT NULL REFERENCES members (member_id),
    class_id   INTEGER NOT NULL REFERENCES classes (class_id),
    visits     INTEGER NOT NULL DEFAULT 0 CHECK (visits >= 0),
    UNIQUE (member_id, class_id)
);
