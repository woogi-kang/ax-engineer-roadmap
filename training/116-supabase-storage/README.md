# 116 · Supabase 4: Storage

> 115에서 로그인을 붙인 `~/next-cafe`에 메뉴 사진과 영수증 파일을 더해요. 사진은 `public` 폴더나 표 칸이 아니라 Supabase Storage의 버킷에 두고, `menus` 표에는 경로만 적어요. 공개 버킷 `menu-images`는 누구나 여는 주소로 메뉴판에 보이고, 비공개 버킷 `receipts`는 115의 로그인과 정책으로 "내 폴더만" 열고, 링크는 60초 동안만 열려요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/116-supabase-storage/supabase-storage-slides.html) · [PDF 받기](https://axroadmap.com/decks/116-supabase-storage/supabase-storage-slides.pdf) | [115 · Supabase 3: Auth](../115-supabase-auth) | 준비 중 |

<!-- /curriculum:top -->

## 학습 목표

- 큰 파일을 `public` 폴더나 표 칸에 두지 않고 버킷에 두는 까닭을 설명할 수 있어요.
- 대시보드에서 공개 버킷과 비공개 버킷을 만들 수 있어요.
- `storage.objects`에 insert 정책을 더하고 `upload`로 파일을 올릴 수 있어요.
- 파일 이름을 코드가 정하고, `menus.image_path`에 경로만 적을 수 있어요.
- `getPublicUrl`이 주소만 만든다는 것을 알고, `next/image`에 Supabase 주소를 허락할 수 있어요.
- 비공개 버킷에서 `createSignedUrl`로 60초짜리 주소를 만들 수 있어요.
- `(storage.foldername(name))[1] = (select auth.uid())::text` 정책으로 "내 폴더만" 올리고 보게 할 수 있어요.
- `new row violates row-level security policy`, `Invalid key`, `Body exceeded 1 MB limit` 같은 오류를 읽고 고칠 수 있어요.

## 시작하기 전에

- 113에서 만든 Supabase 프로젝트, 114의 `menus`, `orders` 표와 정책, 115의 로그인(`lib/supabase/server.ts`, `proxy.ts`, `/login`, `/orders`)을 그대로 써요.
- `~/next-cafe`에서 `npm run dev`를 켜 두고, 115에서 만든 테스트 계정으로 로그인한 채로 해요.
- 사진은 휴대폰 사진이나 직접 그린 그림을 써요. 1MB가 넘는 사진은 줄여서 올려요(문제 해결 표 참고).
- 다루지 않아요: 이미지 크기 바꾸기(Image Transformations, 유료 요금제), 큰 파일을 나눠 올리기(TUS), 브라우저에서 바로 올리기, 지운 파일 정리.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | `public` 폴더 사진은 바꿀 때마다 배포, 표 칸에 base64로 넣으면 16 kB가 7896 kB, 버킷에 파일 두고 표에는 경로 |
| 2 · 가장 작은 예제 | 6~9 | 대시보드에서 `menu-images` 공개 버킷 만들기, 정책 없이 올리면 막히는 장면, insert 정책 하나 더하고 올리기, `getPublicUrl` 주소를 curl로 열기 |
| 3 · 하나씩 보기 | 10~18 | 파일 이름 정하기, `image_path` 칸과 update 정책, `getPublicUrl`은 주소만, `next/image`의 `remotePatterns`, 관리자 화면 `/admin/menus`, 비공개 버킷의 공개 주소, 60초 서명 주소, 내 폴더 정책, `/orders`의 영수증 목록 |
| 4 · 비교 | 19~20 | 공개 버킷과 비공개 버킷, 같은 이름에 덮어쓰기(upsert)와 새 이름으로 올리기 |
| 5 · 오류와 함정 | 21~23 | RLS 오류의 여러 얼굴, 허락하지 않은 주소의 `next/image`, 1MB 넘는 사진과 Server Action |
| 6 · 실제 상황 | 24~26 | 사장님이 올리고 손님이 보는 메뉴판, 손님마다 자기 영수증, 어떤 파일을 공개 버킷에 둘까 |
| 정리 | 27~29 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저 ──파일──▶ Next 서버(Server Action) ──upload──▶ Supabase Storage 버킷
                         │
                         └──update image_path──▶ menus 표 (경로 글자만)
```

- 버킷은 파일을 담는 폴더예요. 공개 버킷의 파일은 주소만 알면 누구나 열고, 비공개 버킷의 파일은 정책이 허락한 사람만 서명 주소로 열어요.
- 올리기, 보기, 지우기는 모두 `storage.objects` 표에 줄을 쓰고 읽는 일이라 114의 RLS 정책이 그대로 적용돼요. 버킷이 있어도 정책이 없으면 올리기가 막혀요.

```ts
// app/admin/menus/actions.ts (가운데 부분)
const ext = file.name.split(".").pop();
const path = `${id}-${Date.now()}.${ext}`;

const { error } = await supabase.storage
  .from("menu-images")
  .upload(path, file);

await supabase.from("menus").update({ image_path: path }).eq("id", id);
```

- 파일 이름은 코드가 정해요. 손님 파일 이름에는 한글이나 빈칸이 있을 수 있는데, Storage는 `Invalid key: 메뉴.png`로 막아요.
- 같은 이름에 다시 올리면 `The resource already exists`가 나요. `upsert: true`로 덮어쓰면 정책이 셋(insert, update, select) 필요하고, 화면에는 한동안 옛 사진이 보여요. 그래서 올릴 때마다 새 이름을 써요.

```ts
// data/menus.ts (가운데 부분)
const { data } = supabase.storage.from("menu-images").getPublicUrl(path);
// 주소만 만들어요. 네트워크 요청은 없어요.
```

```ts
// next.config.ts
const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      new URL(`${process.env.NEXT_PUBLIC_SUPABASE_URL}/storage/v1/object/public/**`),
    ],
  },
};
```

```sql
-- receipts: 첫 폴더가 내 아이디일 때만
create policy "내 폴더에만 영수증을 올려요"
on storage.objects for insert to authenticated
with check (
  bucket_id = 'receipts'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);
```

- 영수증 경로는 `<내 아이디>/<올린 시각>.png`예요. `storage.foldername(name)`은 경로를 `/`로 나눈 폴더 목록이고 `[1]`이 첫 폴더예요.
- `createSignedUrl(path, 60)`은 60초 뒤에 닫히는 주소를 만들어요. 다른 사람이 같은 경로로 만들면 `Object not found`가 나요.

## 실습

강의에서 쓰는 SQL은 [`tools/sql/116.sql`](tools/sql/116.sql)에 한 벌로 있어요. 버킷 두 개는 SQL보다 먼저 대시보드 Storage에서 만들어요.

1. 대시보드 Storage에서 `menu-images`를 Public으로, `receipts`를 Public 끄고 만들어요.
2. 정책 없이 관리자 화면에서 사진을 올려 오류를 봐요.

```
new row violates row-level security policy
```

3. SQL Editor에서 `116.sql`의 1, 2번(`image_path` 칸과 insert 정책)을 실행하고 다시 올려요. 공개 주소를 터미널에서 열어 봐요.

```bash
curl -s -o /dev/null -w "%{http_code} %{content_type} %{size_download}\n" "<getPublicUrl 주소>"
```

```
200 image/png 5395
```

4. 3번(menus update 정책)이 없으면 올리기는 되는데 `image_path`가 그대로예요. `update`는 오류 없이 `data: []`로 끝나요. 정책을 실행하고 다시 올려요.
5. `next.config.ts`에 `images.remotePatterns`를 적고 `npm run dev`를 다시 켠 뒤 `/menu`를 열어요.
6. 4번 정책 둘을 실행하고 `/orders`에서 영수증을 올려요. 링크를 눌러 열고, 1분 뒤 같은 링크를 다시 열어 봐요.

```
{"statusCode":"400","error":"InvalidJWT","message":"\"exp\" claim timestamp check failed","code":"InvalidJWT"}
```

7. 다른 계정으로 로그인해 `/orders`를 열면 영수증 목록이 비어 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `supabase.storage.from("menu-images").upload(path, file)` | 버킷에 파일을 올려요 |
| `supabase.storage.from("menu-images").getPublicUrl(path)` | 공개 버킷 파일의 주소를 만들어요(요청 없음) |
| `supabase.storage.from("receipts").createSignedUrl(path, 60)` | 60초 동안 열리는 주소를 만들어요 |
| `supabase.storage.from("receipts").list(userId)` | 폴더 안 파일 목록을 받아요 |
| `alter table menus add column image_path text;` | 메뉴에 사진 경로 칸을 더해요 |
| `create policy ... on storage.objects for insert to authenticated` | 로그인한 사람에게 올리기를 허락해요 |
| `(storage.foldername(name))[1] = (select auth.uid())::text` | 첫 폴더가 내 아이디인 파일만 허락해요 |
| `images: { remotePatterns: [new URL(...)] }` | `next/image`에 Supabase 주소를 허락해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `new row violates row-level security policy` | `storage.objects`에 insert 정책이 없거나, 로그인하지 않았거나, 첫 폴더가 내 아이디가 아니에요 | 정책과 로그인, 경로를 확인해요 |
| `The resource already exists` | 같은 이름의 파일이 이미 있어요 | 올릴 때마다 `${id}-${Date.now()}`처럼 새 이름을 써요 |
| `upsert: true`인데 `new row violates row-level security policy` | 덮어쓰기에는 insert, update, select 정책이 모두 필요해요 | 새 이름으로 올리거나 정책 셋을 다 둬요 |
| `Invalid key: 메뉴.png` | 파일 이름에 한글이 있어요 | 이름은 코드가 정해요 |
| 오류 없이 `image_path`가 그대로 | `menus`에 update 정책이 없어요 | `116.sql`의 3번 정책을 실행해요 |
| `hostname "…" is not configured under images in your next.config.js` | `next/image`에 Supabase 주소를 허락하지 않았어요 | `remotePatterns`를 적고 개발 서버를 다시 켜요 |
| `{"statusCode":"404","error":"Bucket not found",…}` (HTTP 400) | 비공개 버킷 파일에 `getPublicUrl` 주소를 썼어요 | `createSignedUrl`을 써요 |
| `"exp" claim timestamp check failed` | 서명 주소의 시간이 지났어요 | 페이지를 새로고침해 새 주소를 받아요 |
| `Object not found` | 다른 사람의 경로로 서명 주소를 만들었어요(정책이 막아요) | 내 아이디 폴더의 파일만 써요 |
| `Error: Body exceeded 1 MB limit.` | Server Action은 1MB가 넘는 본문을 받지 않아요 | 사진을 줄이거나 `serverActions.bodySizeLimit`을 늘려요 |
| `The object exceeded the maximum allowed size` | 버킷에 정한 크기 제한을 넘었어요 | 버킷 설정의 크기 제한이나 파일 크기를 확인해요 |
| `mime type text/plain is not supported` | 버킷에 허락한 파일 종류가 아니에요 | 버킷 설정의 허용 MIME type을 확인해요 |
| 사진을 바꿨는데 옛 사진이 보여요 | 같은 이름으로 덮어써서 `next/image`가 저장해 둔 옛 사진을 줘요 | 새 이름으로 올려요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages/s115/      115 끝 모양의 next-cafe 파일 (이 덱의 시작)
  pages/final/     116 끝 모양 (app/admin/menus, app/orders 영수증, data/menus.ts, next.config.ts)
  pages/upsert/    덮어쓰기로 돌아가 본 actions.ts (비교 장)
  pages/e_host/    images 설정이 없는 next.config.ts (오류 장)
  sql/116.sql      수강생이 SQL Editor에서 실행하는 SQL
  sql/*.sql        로컬 스택 준비(114, 115 표와 정책, 버킷), 덮어쓰기 실험
  capture/         supabase-js와 curl, psql로 실제 출력을 받은 스크립트와 순서(CAPTURE.md)
  out/res.json     슬라이드에 넣은 실제 출력
  demo.js          Chromium으로 화면을 찍는 스크립트 (아직 실행 전)
  base.py          편집기, 브라우저, 터미널 그림 (99 덱과 같은 도구)
  gen.py           장 생성 (slides.py를 실행)
supabase-storage-slides.html   배포용 HTML
supabase-storage-slides.pdf    슬라이드 PDF
```

- 출력은 Supabase CLI 3.6.0의 로컬 스택(수업의 클라우드 프로젝트 대신), supabase-js 2.120.0, @supabase/ssr 0.12.7, Next.js 16.5.1, React 19.3.1, Node.js v26.14.0에서 받은 값이에요. 주소의 호스트(`127.0.0.1:58321`)는 클라우드에서 `<프로젝트>.supabase.co`예요.
- 테스트 계정 `a@example.com`, `b@example.com`은 로컬 스택에만 있어요. 사진은 Pillow로 그린 그림이에요.
- 로컬 스택에서는 Next 16이 `127.0.0.1` 사진을 최적화하지 않아서 `images.dangerouslyAllowLocalIP: true`가 있어야 화면에 보여요. 클라우드에서는 필요 없어서 수강생 코드에는 넣지 않았어요. `demo.js`가 찍는 동안만 넣고 되돌려요.
- 대시보드 화면(New bucket, 정책 편집기)은 클라우드 프로젝트에서만 찍을 수 있어서 아직 "촬영 전" 칸이에요. 브라우저 화면 다섯 장도 `demo.js`를 실행하기 전까지 "촬영 전" 칸이에요.
- `/admin/menus`에서 Server Action을 보낸 뒤 개발 서버에 115의 `UserMenu`에서 나오는 `Date.now()` 경고가 찍혀요. 페이지는 200으로 열려요.

```bash
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides supabase-storage-slides.html
node ../tools/export.js slides supabase-storage-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 115 · Supabase 3: Auth](../115-supabase-auth) · [커리큘럼](../README.md)

<!-- /curriculum:nav -->
