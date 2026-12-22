-- Storage 정책. 버킷 두 개(menu-images 공개, receipts 비공개)는 대시보드 Storage에서 먼저 만들어요.

-- 로그인한 사람은 menu-images에 사진을 올려요. 손님도 들어가니 실습 4에서 사장님만으로 좁혀요
create policy "로그인하면 메뉴 사진을 올려요"
on storage.objects for insert to authenticated
with check (bucket_id = 'menu-images');

-- receipts는 첫 폴더가 내 아이디일 때만 올리고 봐요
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
