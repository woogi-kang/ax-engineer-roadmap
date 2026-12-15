create table orders (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  menu_id bigint not null references menus (id),
  qty integer not null check (qty > 0),
  created_at timestamptz not null default now()
);
alter table orders enable row level security;
create policy "내 주문만 봐요" on orders
  for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "내 주문만 넣어요" on orders
  for insert to authenticated
  with check ((select auth.uid()) = user_id);
