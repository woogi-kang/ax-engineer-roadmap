-- Supabase SQL Editor에 붙여 넣고 Run을 눌러요
create table menus (
  id integer generated always as identity primary key,
  name text not null,
  price integer not null check (price > 0),
  sold_out boolean not null default false,
  image text not null default '/images/new.jpg',
  created_at timestamptz not null default now()
);

-- 브라우저용 API(anon 키)로는 못 읽게 막아 둬요. 서버의 pg 연결은 그대로 읽어요.
alter table menus enable row level security;

insert into menus (name, price, sold_out, image) values
  ('아메리카노', 4500, false, '/images/americano.jpg'),
  ('라떼', 5000, true, '/images/latte.jpg'),
  ('모카', 5500, false, '/images/mocha.jpg'),
  ('녹차', 4800, false, '/images/greentea.jpg');
