-- 로컬 스택에서 대시보드 대신 버킷을 만들 때만 써요. 수업은 대시보드에서 만들어요.
insert into storage.buckets (id, name, public) values ('menu-images', 'menu-images', true);
insert into storage.buckets (id, name, public) values ('receipts', 'receipts', false);
