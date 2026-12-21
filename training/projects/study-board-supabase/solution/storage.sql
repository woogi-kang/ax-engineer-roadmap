-- Storage 정책. 공개 버킷 post-images는 대시보드 Storage에서 먼저 만들어요.

-- 로그인한 사람은 post-images에 사진을 올려요
create policy "로그인하면 글 사진을 올려요"
on storage.objects for insert to authenticated
with check (bucket_id = 'post-images');
