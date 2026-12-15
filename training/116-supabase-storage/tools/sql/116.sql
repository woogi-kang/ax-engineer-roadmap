-- 116 Supabase 4: Storage. SQL Editor에서 차례대로 실행해요.
-- 버킷 두 개(menu-images 공개, receipts 비공개)는 대시보드 Storage에서 먼저 만들어요.

-- 1. 메뉴에 사진 경로 칸
alter table menus add column image_path text;

-- 2. 로그인한 사람은 menu-images에 사진을 올려요
create policy "로그인하면 메뉴 사진을 올려요"
on storage.objects for insert to authenticated
with check (bucket_id = 'menu-images');

-- 3. 사진 경로를 menus에 적으려면 update 정책도 있어야 해요
create policy "로그인하면 메뉴 사진 경로를 바꿔요"
on menus for update to authenticated
using (true) with check (true);

-- 4. receipts는 첫 폴더가 내 아이디일 때만 올리고 봐요
create policy "내 폴더에만 영수증을 올려요"
on storage.objects for insert to authenticated
with check (
  bucket_id = 'receipts'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);
create policy "내 폴더 영수증만 봐요"
on storage.objects for select to authenticated
using (
  bucket_id = 'receipts'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);
