-- upsert를 써 보려고 잠깐 더한 정책이에요. 끝 상태에서는 지웠어요(drop policy).
create policy "로그인하면 메뉴 사진을 바꿔요"
on storage.objects for update to authenticated
using (bucket_id = 'menu-images');
create policy "누구나 메뉴 사진을 봐요"
on storage.objects for select to anon, authenticated
using (bucket_id = 'menu-images');
