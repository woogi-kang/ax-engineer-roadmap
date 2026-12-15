-- 114강이 끝난 모양
create table menus (
  id bigint generated always as identity primary key,
  name text not null,
  price integer not null,
  sold_out boolean not null default false,
  created_at timestamptz not null default now()
);
insert into menus (name, price, sold_out) values
  ('아메리카노', 4500, false),
  ('라떼', 5000, true),
  ('모카', 5500, false),
  ('녹차', 4800, false);
alter table menus enable row level security;
create policy "누구나 메뉴를 읽어요" on menus for select to anon, authenticated using (true);

-- 115강이 끝난 모양
create table orders (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  menu_id bigint not null references menus (id),
  qty integer not null check (qty > 0),
  created_at timestamptz not null default now()
);
alter table orders enable row level security;
create policy "내 주문만 봐요" on orders for select to authenticated using ((select auth.uid()) = user_id);
create policy "내 주문만 넣어요" on orders for insert to authenticated with check ((select auth.uid()) = user_id);
