-- Supabase SQL Editor에 붙여 넣고 Run을 눌러요
create table posts (
  id text primary key,
  title text not null,
  topic text not null,
  place text not null,
  capacity integer not null check (capacity > 0),
  joined integer not null default 0 check (joined >= 0),
  closed boolean not null default false,
  body text not null,
  created_at timestamptz not null default now(),
  -- 글을 쓴 사람(5단계). 옮겨 온 옛 글은 비어 있어요
  user_id uuid references auth.users (id) on delete set null,
  -- 대표 사진의 공개 주소(6단계). 사진이 없으면 비어 있어요
  image text
);

-- 브라우저용 API(publishable 키)로는 못 읽게 막아 둬요. 서버의 pg 연결은 그대로 읽어요.
alter table posts enable row level security;
