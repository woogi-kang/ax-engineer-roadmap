# 116 실제 출력 모으기

브라우저 없이 로컬 Supabase 스택(CLI 3.6.0, project_id w116, API 58321)과 `npm run dev`(localhost:3000)로 모은 출력이에요. 결과는 `../out/res.json`에 모았어요.

순서
1. `python3 images.py` (이미지 폴더 안에서): 메뉴 사진 1~4.png, receipt.png, 60MB big.bin을 Pillow로 그려요. 받은 사진은 쓰지 않아요.
2. `../sql/start_114_115.sql`(113~115 끝 상태 대역), `../sql/buckets_local.sql`, `alter table menus add column image_path text;`
3. `node s1.mjs s1.json`: 정책 없이 올리기
4. 정책 "로그인하면 메뉴 사진을 올려요" 추가 뒤 `node s2.mjs s2.json`: 올리기, 같은 이름 다시, upsert, 로그아웃 상태, 한글 이름
5. `../sql/upsert_detour.sql`을 하나씩 더하며 `node s3.mjs`: upsert에 update, select 정책이 다 필요한지
6. receipts 정책 두 개 추가 뒤 `node s4.mjs s4.json`, 그 뒤 curl로 공개 주소와 서명 주소(바로, 5초 뒤, 60초 뒤)
7. `node s5.mjs s5big.json big`(60MB), 버킷에 1MB와 이미지 종류 제한을 건 뒤 `node s5.mjs s5bucket.json bucket`
8. `app_flow.py`: 화면의 폼을 그대로 POST해서(JS 없이 보내는 폼) 로그인, 메뉴 사진 올리기, 영수증 올리기

환경 변수: API, KEY(로컬 스택의 publishable 키), IMG(이미지 폴더), SUPA_JS(supabase-js 경로). 테스트 계정은 로컬 스택에만 있는 a@example.com, b@example.com이에요.
