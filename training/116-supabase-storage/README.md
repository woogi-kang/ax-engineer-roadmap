# Supabase 4강 · 파일 저장소 (Storage)

> Next.js 19강에서 `/admin`으로 추가한 메뉴는 사진이 늘 `/images/new.jpg`였어요. `public` 폴더에 사진을 더 넣어도 켜 둔 서버는 그 파일을 모르고, 배포한 사이트라면 사진 한 장마다 다시 배포해야 해요. 이번에는 사진과 영수증 같은 파일을 Supabase Storage의 버킷에 두고, 표에는 그 주소만 적어요. 역할은 3강까지와 같아요. 표 읽기와 쓰기는 서버에서 pg로 하고, 파일은 supabase-js의 Storage로 로그인 세션을 실어 올려요. 그래서 `storage.objects`의 정책이 실제로 열고 막아요. 실습은 3강에서 이어 쓰는 `~/next-cafe`와 1강에서 만든 Supabase 클라우드 프로젝트로 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/116-supabase-storage/supabase-storage-slides.html) · [PDF 받기](https://axroadmap.com/decks/116-supabase-storage/supabase-storage-slides.pdf) | [Supabase 3강 · 로그인과 사용자별 데이터](../115-supabase-auth) | [Firebase 1강 · Firebase 소개와 요금제](../117-firebase-intro) |

<!-- /curriculum:top -->

## 학습 목표

- `public` 폴더에 사진을 더 넣는 방법이 왜 사장님 화면에서 쓸 수 없는지 설명할 수 있어요.
- 공개 버킷(`menu-images`)과 비공개 버킷(`receipts`)을 만들고 차이를 말할 수 있어요.
- `db/storage.sql`의 정책 세 개가 각각 무엇을 누구에게 여는지 읽고, 메뉴 사진은 사장님만 올리게 좁힐 수 있어요.
- `/admin` 폼에서 고른 사진을 `upload`로 올리고, `getPublicUrl`로 받은 주소를 `addMenu`의 세 번째 인자로 넘겨 pg로 `menus.image`에 적을 수 있어요.
- `next.config.ts`의 `images.remotePatterns`에 Storage 주소를 허락할 수 있어요.
- 영수증을 첫 폴더가 내 아이디인 경로로 올리고, `createSignedUrl(경로, 60)`으로 60초 동안만 열리는 주소를 만들 수 있어요.
- 표는 서버 코드가 지키고 파일은 Storage 정책이 지킨다는 역할 나누기를 실제 요청으로 보여 줄 수 있어요.
- `new row violates row-level security policy`, `Invalid key`, `The resource already exists`, `Body exceeded 1 MB limit.`을 읽고 고칠 수 있어요.

## 시작하기 전에

- 3강의 끝 상태를 써요. `~/next-cafe`의 `data/menus.ts`와 `data/orders.ts`는 `lib/db.ts`의 pg로 표를 읽고 써요. `lib/supabase/server.ts`, `lib/auth.ts`, 맨 위 `proxy.ts`, `/login`, `/my-orders`가 있어요. `a@example.com`은 사장님(`ADMIN_USER_ID`), `b@example.com`은 손님이에요. `/admin`은 사장님만 열어요.
- `.env.local`의 `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `DATABASE_URL`은 Next.js 9강에서 배운 대로 둬요. 배포한 사이트는 3강 실습 7에서 넣은 Vercel 환경 변수를 그대로 써요. 버킷과 정책은 프로젝트마다 따로 있으니, 배포하기 전에 운영용 프로젝트에도 버킷 두 개를 만들고 `db/storage.sql`을 운영용 사장님의 번호로 고쳐 실행해요.
- 슬라이드의 출력과 화면은 로컬 Supabase에서 받아서 주소가 `127.0.0.1`로 보여요. 내 화면에는 `<프로젝트>.supabase.co`로 나와요. 로컬 Supabase로 따라 하면 실습 6에서 `/menu`의 새 사진이 깨져요. 문제 해결 표의 `private IP` 줄을 봐요.
- 폼은 Next.js 11강의 Server Action과 Next.js 12강의 `useActionState`를 그대로 써요.
- 올릴 사진을 하나 준비해요. 1MB보다 작은 사진으로 시작하고, 큰 사진은 5파트에서 따로 해 봐요.
- 다루지 않아요: 사진 크기 바꾸기(Image Transformations), 큰 파일 나눠 올리기, 브라우저에서 바로 올리기, 지운 메뉴의 사진 정리.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | Next.js 19강의 메뉴 추가는 사진이 늘 `new.jpg`, 켜 둔 서버에 넣은 `public` 사진은 404, 표는 pg로 쓰고 파일은 supabase-js로 Storage에 올리는 큰 그림 |
| 2 · 가장 작은 예제 | 6~12 | `menu-images`를 Public으로, `receipts`는 Public을 끄고 만들기, `/admin` 폼의 사진 칸, `createMenu`의 `upload`, 정책이 없을 때 막히는 장면, `db/storage.sql`의 첫 정책, 다시 올려서 생긴 `storage.objects` 한 줄 |
| 3 · 하나씩 보기 | 13~24 | 손님이 Storage로 바로 보내면(예측 문제), 사장님만 올리게 정책 좁히기, 코드가 짓는 파일 이름, `getPublicUrl`은 주소 글자만, `addMenu`의 세 번째 인자, `remotePatterns`, `/menu`의 새 사진, 영수증 정책과 `uploadReceipt`, 60초 서명 주소, 60초 뒤 닫히는 주소, b 계정이 못 여는 a의 영수증 |
| 4 · 비교 | 25~26 | 공개 버킷과 비공개 버킷, 표는 서버 코드가 지키고 파일은 Storage 정책이 지켜요 |
| 5 · 오류와 함정 | 27~31 | 한글 파일 이름의 `Invalid key`, 같은 이름의 `already exists`, 확장자 없는 한글 이름, 1MB 넘는 사진, `bodySizeLimit` |
| 6 · 실제 상황 | 32~34 | 사장님이 사진과 함께 메뉴 올리기, 손님이 영수증을 올리고 1분 안에 열기, 클라우드 프로젝트에서 달라지는 것 |
| 정리 | 35~37 | 막혔을 때 보는 표, 언제 쓰는지, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    B["브라우저"] -->|"사진 파일"| S["Next 서버<br/>createMenu"]:::hot
    S -->|"supabase-js<br/>upload"| K[("Storage 버킷 menu-images<br/>storage.objects 정책이<br/>열고 막아요")]
    S -->|"pg<br/>insert"| T[("menus 표<br/>image 칸 (주소 글자)")]
```

`/menu` 화면의 `next/image`는 Next 서버에 사진을 달라고 해요. Next 서버가 `menus.image`의 주소로 Storage에서 사진을 받아 크기를 줄여 줘요.

- 버킷은 파일을 담는 곳이에요. 공개 버킷의 파일은 주소만 알면 누구나 열어요. 비공개 버킷의 파일은 정책이 허락한 사람이 만든 서명 주소로만 열려요.
- 올린 파일 하나하나는 `storage.objects` 표의 한 줄이고, 이 표에는 RLS가 켜져 있어요. 버킷만 만들고 정책이 없으면 로그인해도 올리기가 막혀요.
- `menus`와 `orders` 표에는 정책을 만들지 않아요. 서버가 pg(`postgres` 역할)로 쓰니 권한은 서버 코드가 확인해요. Storage는 supabase-js가 로그인 세션으로 요청하니 정책이 실제로 지켜요.

```ts
// app/admin/actions.ts (createMenu 가운데)
let image: string | undefined;
const photo = formData.get("photo");
if (photo instanceof File && photo.size > 0) {
  const supabase = await createClient();
  // 파일 이름은 코드가 정해요. 올린 시각 + 원래 확장자.
  const ext = photo.name.split(".").pop();
  const path = `${Date.now()}.${ext}`;
  const { error } = await supabase.storage
    .from("menu-images")
    .upload(path, photo);
  if (error) {
    return { message: `사진을 못 올렸어요: ${error.message}`, values };
  }
  image = supabase.storage.from("menu-images").getPublicUrl(path).data
    .publicUrl;
}

const menu = await addMenu(result.data.name, result.data.price, image);
```

- `createMenu` 맨 앞에는 3강에서 넣은 사장님 확인 줄이 그대로 있어야 해요. 위 코드는 그 아래, `addMenu` 바로 앞에 더해요.
- `getPublicUrl`에는 `await`가 없어요. 서버에 묻지 않고 프로젝트 주소, `storage/v1/object/public`, 버킷 이름, 경로를 이어 붙인 글자예요. 없는 파일 이름을 줘도 주소가 나와요.
- `addMenu`는 3강까지 이름과 가격만 받았어요. 오늘 세 번째 자리에 `image = "/images/new.jpg"`를 더해요. 사진을 고르지 않으면 기본값이 들어가고, 고르면 Storage 주소가 `insert into menus (name, price, image)`로 들어가요.

```ts
// next.config.ts (images 부분)
images: {
  remotePatterns: [
    { protocol: "https", hostname: "raw.githubusercontent.com", pathname: "/woogi-kang/**" },
    // Supabase Storage 공개 버킷의 사진
    new URL(`${process.env.NEXT_PUBLIC_SUPABASE_URL}/storage/v1/object/public/**`),
  ],
},
```

```sql
-- db/storage.sql (첫 정책은 실습 4에서 사장님만으로 좁혀요)
create policy "로그인하면 메뉴 사진을 올려요"
on storage.objects for insert to authenticated
with check (bucket_id = 'menu-images');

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
```

- 영수증 경로는 `<내 아이디>/<올린 시각>.<확장자>`예요. `uploadReceipt`는 아이디를 폼이 아니라 `getClaims()`의 `sub`에서 꺼내요. `storage.foldername(name)`은 경로를 폴더 이름의 배열로 나누고, PostgreSQL 배열은 1부터 세서 `[1]`이 첫 폴더예요.
- `Receipts`는 `list(userId)`로 내 폴더의 파일을 읽고, 파일마다 `createSignedUrl(경로, 60)`으로 주소를 만들어요. 주소 끝의 `token`에는 `url`, `scope`, `iat`, `exp`가 들어 있고 `exp`와 `iat`의 차이가 60초예요.

## 실습

1. 대시보드 Storage에서 New bucket을 눌러 `menu-images`를 만들고 Public bucket을 켜요. 같은 방법으로 `receipts`를 만들되 Public bucket은 꺼 둬요. `menu-images`에는 같은 창에서 두 가지를 더 정해요.

- Restrict file size를 켜고 4MB로 정해요.
- Restrict MIME types를 켜고 `image/jpeg`, `image/png`, `image/webp`만 적어요.

사진 칸에 쓸 `accept="image/*"`는 고르는 창에서 사진만 보여 주는 설정이고, 다른 파일이 오는 것을 막지는 못해요. 버킷에 정해 두면 맞지 않는 파일을 Storage가 거절해요([Supabase 문서](https://supabase.com/docs/guides/storage/buckets/creating-buckets#restricting-uploads), 2026-12-23 확인).

```
     id      |    name     | public
-------------+-------------+--------
 menu-images | menu-images | t
 receipts    | receipts    | f
```

2. 오늘 고치거나 새로 만드는 파일 전체는 [src](./src)에서 받아요. 먼저 `data/menus.ts`의 `addMenu`가 세 번째 인자로 사진 주소를 받게 고쳐요.

```ts
export async function addMenu(
  name: string,
  price: number,
  image = "/images/new.jpg",
): Promise<Menu> {
  const { rows } = await pool.query<MenuRow>(
    "insert into menus (name, price, image) values ($1, $2, $3) returning id, name, price, sold_out, image",
    [name, price, image],
  );
  return toMenu(rows[0]);
}
```

`components/MenuForm.tsx`의 가격 칸 다음에 `<input name="photo" type="file" accept="image/*" />`를 더하고, `app/admin/actions.ts`의 `createMenu`에 핵심 개념의 올리기 코드를 넣어요. 사장님(a)으로 로그인해서 바닐라 라떼와 사진을 골라 메뉴 추가를 눌러요. 정책이 없어서 이렇게 막혀요. 메뉴 줄도 들어가지 않아요.

```
사진을 못 올렸어요: new row violates row-level security policy
```

3. `db/storage.sql`을 SQL Editor에 붙여 넣고 Run을 눌러요. SQL Editor에는 `Success. No rows returned`가 나와요(11쪽처럼 `psql`로 실행하면 `CREATE POLICY`가 세 번 나와요). 다시 올리면 "바닐라 라떼 메뉴를 추가했어요"가 나오고 `storage.objects`에 한 줄이 생겨요.

```
  bucket_id  |       name        |               owner_id
-------------+-------------------+--------------------------------------
 menu-images | 1797311946943.jpg | c9c2b1e7-ab3c-4453-9655-e463384b1ce4
```

4. 첫 정책은 `to authenticated`라서 손님도 올릴 수 있어요. 3강에서 `/admin`을 막았지만 Storage는 주소가 따로 있어요. 요청에 쓰는 publishable 키도 브라우저에 실어도 되게 만든 키라서 비밀이 아니에요. next-cafe 맨 위에 `try-upload.mjs`를 만들어 화면을 거치지 않고 올려 봐요.

```js
import { readFile } from "node:fs/promises";
import { createClient } from "@supabase/supabase-js";

const [file, email, password] = process.argv.slice(2);
const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL,
  process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY,
);

if (email) {
  const { error } = await supabase.auth.signInWithPassword({ email, password });
  if (error) throw error;
}

const { data, error } = await supabase.storage
  .from("menu-images")
  .upload(`try-${Date.now()}.jpg`, await readFile(file), {
    contentType: "image/jpeg",
  });
console.log(error ? `막혔어요: ${error.message}` : `올라갔어요: ${data.path}`);
```

`vanilla.jpg`와 `비밀번호`는 내 것으로 바꿔요. 첫 줄은 로그인하지 않은 요청이고, 둘째 줄은 손님 b예요.

```bash
node --env-file=.env.local try-upload.mjs vanilla.jpg
node --env-file=.env.local try-upload.mjs vanilla.jpg b@example.com '비밀번호'
```

```
막혔어요: new row violates row-level security policy
올라갔어요: try-1797946315369.jpg
```

로그인하지 않으면 `anon` 역할이라 막히지만, 가입한 손님은 누구나 공개 버킷에 파일을 넣어요. `사장님 UID`를 3강에서 `ADMIN_USER_ID`에 넣은 값으로 바꾸고 SQL Editor에서 Run을 눌러 정책을 좁혀요. `db/storage.sql`의 첫 정책도 아래 `create policy`로 바꿔 둬요.

```sql
drop policy "로그인하면 메뉴 사진을 올려요" on storage.objects;
create policy "사장님만 메뉴 사진을 올려요"
on storage.objects for insert to authenticated
with check (
  bucket_id = 'menu-images'
  and (select auth.uid()) = '사장님 UID'
);
```

b로 다시 올리면 `막혔어요`, `a@example.com`으로 올리면 `올라갔어요`가 나와요. 확인이 끝나면 `try-upload.mjs`를 지우고, 대시보드 Storage에서 `try-`로 시작하는 사진도 지워요.

5. 공개 주소를 로그인 없이 열어 봐요.

```bash
curl -s -o /dev/null -w "%{http_code} %{content_type} %{size_download}\n" "<menus.image의 주소>"
```

```
200 image/jpeg 29594
```

6. `next.config.ts`에 `remotePatterns` 줄을 더하고 `/menu`를 열어요. 저장하면 개발 서버가 스스로 다시 켜져요. 이 줄이 없으면 "메뉴를 불러오지 못했어요" 화면과 함께 개발 서버에 이 문장이 찍혀요.

```
Invalid src prop (…/storage/v1/object/public/menu-images/1797311946943.jpg) on `next/image`, hostname "127.0.0.1" is not configured under images in your `next.config.js`
```

7. `/my-orders`에 영수증 칸을 넣어요. `app/my-orders` 폴더에 새 파일 세 개를 만들어요.

- [actions.ts](./src/app/my-orders/actions.ts): 영수증을 내 아이디 폴더에 올리는 `uploadReceipt`예요.
- [ReceiptForm.tsx](./src/app/my-orders/ReceiptForm.tsx): 파일 칸과 버튼이에요. Next.js 12강의 `useActionState`로 `uploadReceipt`를 불러요.
- [Receipts.tsx](./src/app/my-orders/Receipts.tsx): 내 폴더의 목록과 60초짜리 링크를 보여 줘요.

[page.tsx](./src/app/my-orders/page.tsx)에서는 두 컴포넌트를 import하고, 주문 목록 다음의 `</main>` 바로 위에 아래 세 줄을 넣어요. `userId`는 3강에서 `getClaims`로 꺼낸 값이에요.

```tsx
<h2 className="mt-10 text-2xl font-bold text-amber-900">영수증</h2>
<ReceiptForm />
<Receipts userId={userId} />
```

a로 로그인해서 영수증을 올려요. 링크를 눌러 열고, 1분이 지난 뒤 같은 링크를 다시 열어 봐요.

```
200 image/png 22897
```

```
{"statusCode":"400","error":"InvalidJWT","message":"\"exp\" claim timestamp check failed","code":"InvalidJWT"}
```

8. `/my-orders`를 새로고침하면 새 주소가 만들어져서 다시 열려요. b로 로그인하면 영수증 목록이 비어 있어요. b가 a의 경로로 주소를 만들거나 올리려 하면 정책이 막아요.

```
createSignedUrl: error Object not found
list: []
upload: error new row violates row-level security policy
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `supabase.storage.from("menu-images").upload(path, photo)` | 버킷에 파일을 올려요 |
| `supabase.storage.from("menu-images").getPublicUrl(path).data.publicUrl` | 공개 버킷 파일의 주소 글자를 만들어요 |
| `addMenu(name, price, image)` | 사진 주소를 pg로 `menus.image`에 적어요 |
| `supabase.storage.from("receipts").list(userId)` | 내 폴더의 파일 목록을 받아요 |
| `supabase.storage.from("receipts").createSignedUrl(path, 60)` | 60초 동안 열리는 주소를 만들어요 |
| `create policy … on storage.objects for insert to authenticated` | 로그인한 사람에게 올리기를 열어요. 손님도 들어가요 |
| `(select auth.uid()) = '사장님 UID'` | 정책 조건에 더하면 사장님만 올려요 |
| `(storage.foldername(name))[1] = (select auth.uid())::text` | 첫 폴더가 내 아이디인 파일만 허락해요 |
| `new URL(`${process.env.NEXT_PUBLIC_SUPABASE_URL}/storage/v1/object/public/**`)` | `next/image`에 공개 버킷 주소를 허락해요 |
| `experimental: { serverActions: { bodySizeLimit: "4mb" } }` | Server Action이 받는 폼 크기 한도를 올려요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `사진을 못 올렸어요: new row violates row-level security policy` | `storage.objects`에 정책이 없거나, 정책에 적은 사장님 번호와 로그인한 계정이 달라요 | `db/storage.sql`을 실행하고, 정책의 번호가 `ADMIN_USER_ID`와 같은지 봐요 |
| `upload: error new row violates row-level security policy` (영수증) | 경로의 첫 폴더가 내 아이디가 아니에요 | 경로를 `getClaims()`의 `sub`로 시작해요 |
| `Invalid key: 라떼 사진.jpg` | 경로에 한글이 있어요. 빈칸만 있는 이름(`my photo.jpg`)은 올라가요 | 이름은 코드가 지어요(`Date.now()`와 확장자) |
| `Invalid key: 1797312109079.바닐라` | 확장자 없는 한글 이름이라 `split(".").pop()`이 이름 전체를 돌려줘요 | 확장자가 있는 파일을 골라요 |
| `The resource already exists` | 같은 경로의 파일이 이미 있어요 | 올릴 때마다 새 이름을 써요 |
| `Error: Body exceeded 1 MB limit.`, `POST /admin 500` | Server Action은 기본 1MB까지 받아요. 사진은 Storage에 닿지도 못해요 | 먼저 사진을 줄여요. 큰 사진을 받아야 하면 `bodySizeLimit`을 `"4mb"`까지 올려요. Vercel 함수는 요청 하나를 기본 4.5MB까지만 받아서([Vercel 문서](https://vercel.com/docs/functions/limitations), 2026-12-23 확인) 더 올려도 배포한 곳에서는 막혀요 |
| `mime type … is not supported` | 버킷의 Restrict MIME types에 없는 종류의 파일이에요 | jpg, png, webp 사진을 골라요 |
| 개발 서버의 `hostname "…" is not configured under images` | `next.config.ts`의 `remotePatterns`에 Storage 주소가 없어요 | 실습 6의 줄을 더해요. 운영 빌드에서는 이 문장 없이 사진만 깨지고, 사진 주소를 열면 `"url" parameter is not allowed`가 보여요 |
| 빌드나 `npm run dev`가 `TypeError: Invalid URL`, `input: 'undefined/storage/v1/object/public/**'`로 멈춰요 | `NEXT_PUBLIC_SUPABASE_URL`이 없어서 `next.config.ts`가 주소를 못 만들어요 | 내 컴퓨터는 `.env.local`, Vercel은 환경 변수에 값을 넣고 다시 빌드해요 |
| `/menu`의 새 사진만 깨지고 개발 서버에 `hostname resolved to private IP ["127.0.0.1"]` | 로컬 Supabase를 쓰고 있어요. Next는 내 컴퓨터 안의 주소에서 받는 사진을 기본으로 거절해요 | 클라우드 프로젝트로 해요. 로컬로 계속하려면 개발하는 동안만 `next.config.ts`의 `images`에 `dangerouslyAllowLocalIP: true`를 넣고, 배포하기 전에 지워요. 켜 두면 서버가 내부 주소에 요청하게 만드는 길이 생겨요([Next.js 문서](https://nextjs.org/docs/app/api-reference/components/image#dangerouslyallowlocalip), 2026-12-22 확인) |
| `"exp" claim timestamp check failed` | 서명 주소의 60초가 지났어요 | `/my-orders`를 새로고침해 새 주소를 받아요 |
| `Object not found` | 경로가 틀렸거나, 남의 폴더라 select 정책이 막았어요 | 내 폴더의 파일인지 확인해요 |
| `Bucket not found` (HTTP 400) | 비공개 버킷 파일을 공개 주소로 열었어요 | `createSignedUrl`을 써요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json          장 순서와 파트 구분
  *.html             한 장에 한 파일 (1920x1080, 발표자 노트는 <aside>)
tools/
  pages/s115/        3강 끝 모양의 파일 (git show s115:<파일>)
  pages/s116/        4강 끝 모양의 파일 (git show s116:<파일>)
  pages/detour/      잠깐 바꿔 본 파일: 고른 이름 그대로 쓰는 actions.ts, bodySizeLimit을 넣은 next.config.ts
  capture/           실제 출력과 화면을 받은 스크립트 (Playwright, supabase-js, Pillow)
  collect.py         작업 폴더의 captures/를 out/res.json과 out/shots/로 옮겨요 (token과 키는 가려요)
  out/res.json       슬라이드에 넣은 실제 출력
  out/shots/         슬라이드에 넣은 실제 화면
  base.py, gen.py    편집기, 브라우저, 터미널, psql 그림
  slides.py          장 내용
supabase-storage-slides.html   배포용 HTML
supabase-storage-slides.pdf    슬라이드 PDF (Git에 올리지 않아요)
```

- 코드는 next-cafe 저장소의 태그 `s115`에서 시작해 `s116`에서 끝나요. `git diff s115 s116`이 이 챕터의 코드 전부예요. 새로 생긴 파일은 `db/storage.sql`, `app/my-orders/actions.ts`, `Receipts.tsx`, `ReceiptForm.tsx`이고, 고친 파일은 `app/admin/actions.ts`, `components/MenuForm.tsx`, `data/menus.ts`, `next.config.ts`, `app/my-orders/page.tsx`예요.
- 출력은 Supabase CLI 3.6.0의 로컬 스택, supabase-js 2.120.0, @supabase/ssr 0.12.7, pg 8.23.1, Next.js 16.5.1(Turbopack), React 19.3.1, Node.js v26.14.0에서 받았어요. 주소의 `127.0.0.1:58321`은 클라우드에서 `<프로젝트>.supabase.co`예요. 로컬 스택의 포트는 수업 기본값(54321)과 달라요.
- 버킷 만들기 화면(6, 7쪽)은 로컬 Studio에서 찍었어요. 클라우드 대시보드 화면 두 장은 강사 계정에서 2026-12-16에 찍었어요. 6쪽 `dash-new-bucket.png`는 비어 있는 Create file bucket 창이라 이름 `menu-images`와 Public 스위치는 슬라이드 위 표시로 알려 줘요. 34쪽 `dash-buckets.png`는 연습으로 만든 `test` 버킷(PUBLIC)이 보이는 목록이에요. 조직 이름, 프로젝트 이름, 프로필 사진은 모자이크로 가렸어요. 두 장은 1배 해상도라 `Shot(..., dpr=1)`로 넣었어요.
- 로컬 스택은 주소가 `127.0.0.1`이라 Next 16의 이미지 최적화가 사설 주소라며 거절해요(`hostname resolved to private IP`). `/menu` 화면(18, 32쪽)은 찍는 동안만 `next.config.ts`에 `images.dangerouslyAllowLocalIP: true`를 넣고 찍은 뒤 되돌렸어요. 수강생 코드와 클라우드 프로젝트에는 필요 없어요. `tools/pages/detour/next.config.ts`에는 31쪽 실험을 찍을 당시의 `dangerouslyAllowLocalIP` 줄도 그대로 남아 있어요.
- 버킷에 크기와 종류 제한을 거는 단계는 클라우드 프로젝트에서 직접 해 보지 않았어요. 칸 이름은 6쪽의 클라우드 화면에서, `mime type … is not supported`는 Supabase Storage 저장소의 오류 코드(github.com/supabase/storage, 2026-12-23 확인)에서 옮겼어요.
- 실습 칸의 정책 SQL은 `storage.objects`, `storage.foldername`, `auth.uid()`를 흉내 낸 작은 표로 브라우저 안 PostgreSQL에서 돌아요. 오류 문장 끝의 `for table "objects"`는 데이터베이스가 붙이는 말이라 Storage의 응답에는 없어요.
- 13쪽과 실습 4의 `try-upload.mjs` 출력은 로컬 스택이 아니라, 같은 정책을 넣은 PGlite와 Storage 응답을 흉내 낸 연습 서버에서 받았어요. 사장님만 올리게 좁힌 정책은 태그 `s116`에 없어요.
- 31쪽의 화면과 터미널은 `bodySizeLimit`이 `"5mb"`일 때 찍었어요. Vercel 한도에 맞춰 `"4mb"`로 바꾼 뒤 1.7MB 사진이 올라가는 것을 연습 서버에서 다시 확인했어요(2026-12-23).
- 화면을 찍을 때 개발 서버의 N 표시와 오류 창은 가렸어요. 30쪽 1MB 오류만 오류 창을 그대로 찍었어요(`NOHIDE=1`).
- 테스트 계정은 로컬 스택에만 있는 `a@example.com`, `b@example.com`이에요. 비밀번호는 저장소에 두지 않고 실행할 때 `TEST_PW`로 넘겨요. 사진은 Pillow로 그린 그림이고, 영수증은 Chromium으로 그린 그림이에요.
- 서명 주소의 `token`과 publishable key는 덱과 README에서 앞 글자만 남기고 가렸어요.
- 23쪽의 +8초, +85초, +96초는 같은 주소를 연 시각에서 `iat`를 뺀 값이에요.

```bash
# 1. 작업 폴더를 s115로 맞추고 로컬 스택에 표와 계정을 만들어요
/home/claude/w/use.sh s115 /home/claude/w/r116
psql "$DATABASE_URL" -f db/menus.sql && psql "$DATABASE_URL" -f db/orders.sql
TEST_PW=… node tools/signup.mjs
# 2. 3강 끝 화면을 찍고, s116으로 바꿔 버킷을 만들고 정책 전후를 찍어요
/home/claude/w/use.sh s116 /home/claude/w/r116
node tools/studio.cjs create
TEST_PW=… node tools/cap.cjs upload a@example.com "바닐라 라떼" 6000 vanilla.jpg s116-nopolicy-login
psql "$DATABASE_URL" -f db/storage.sql
TEST_PW=… node tools/cap.cjs upload - "바닐라 라떼" 6000 vanilla.jpg s116-policy-logout
TEST_PW=… node tools/cap.cjs upload a@example.com "바닐라 라떼" 6000 vanilla.jpg s116-policy-login
TEST_PW=… node tools/cap.cjs receipt a@example.com receipt.png s116-receipt-a
# 3. 장 만들기와 검사 (챕터 폴더에서)
python3 tools/collect.py /home/claude/w/r116/captures
python3 tools/gen.py slides
node ../tools/build_player.js slides supabase-storage-slides.html
node ../tools/export.js slides supabase-storage-slides.pdf
node ../tools/check.js slides /home/claude/review/116/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js supabase-storage-slides.html /home/claude/review/116/played
```

- `tools/capture/` 스크립트는 작업 폴더의 `tools/`에 복사해서 실행해요. `../.env.local`과 `../captures/`를 기준으로 써요. `srv.sh dev <로그>`와 `srv.sh stop`은 이 작업 폴더의 Next 서버(포트 3116)만 켜고 꺼요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Supabase 3강 · 로그인과 사용자별 데이터](../115-supabase-auth) · [커리큘럼](../README.md) · [다음: Firebase 1강 · Firebase 소개와 요금제 →](../117-firebase-intro)

<!-- /curriculum:nav -->
