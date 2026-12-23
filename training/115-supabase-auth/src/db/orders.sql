-- Supabase SQL Editor에 붙여 넣고 Run을 눌러요
create table orders (
  id integer generated always as identity primary key,
  user_id uuid references auth.users (id) on delete set null,
  customer text not null,
  items jsonb not null,
  total integer not null,
  status text not null default '준비 중' check (status in ('준비 중', '완료')),
  created_at timestamptz not null default now()
);

-- menus처럼 브라우저용 API로는 못 읽게 막아 둬요.
alter table orders enable row level security;
