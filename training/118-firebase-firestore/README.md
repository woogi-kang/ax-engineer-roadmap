# Firebase 2강 · Firestore 데이터베이스

> 1강까지 메뉴는 프로젝트 안 `data/menus.json` 파일에 있었어요. `/admin`에서 메뉴를 더하면 소스 코드 폴더의 파일이 바뀌고, 배포한 서버가 여러 대면 서버마다 파일이 따로 놀아요. 이번에는 메뉴를 Firestore의 `menus` 컬렉션으로 옮기고, 읽기, 추가, 품절, 삭제를 모두 Next 서버의 Admin SDK로 해요. 1강에서 브라우저가 쓰던 웹 SDK는 메뉴를 읽기만 하고, 쓰기는 보안 규칙으로 막아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/118-firebase-firestore/firebase-firestore-slides.html) · [PDF 받기](https://axroadmap.com/decks/118-firebase-firestore/firebase-firestore-slides.pdf) | [Firebase 1강 · Firebase 소개와 요금제](../117-firebase-intro) | [Firebase 3강 · 로그인 (Auth)](../119-firebase-auth) |

<!-- /curriculum:top -->

## 학습 목표

- `firebase-admin`과 `server-only`를 설치하고, 서비스 계정 키의 세 값을 `NEXT_PUBLIC_` 없이 `.env.local`에 넣을 수 있어요.
- `lib/firebase/admin.ts`의 `server-only`, `getApps()[0] ??`, `cert`, `replace(/\\n/g, "\n")`가 각각 왜 있는지 말할 수 있어요.
- `data/menus.ts`의 함수 이름을 그대로 두고 속만 Firestore로 바꿀 수 있어요. 문서 ID는 `String(id)`, 읽기는 `orderBy("id")`예요.
- 다음 메뉴 번호와 품절 바꾸기를 `runTransaction`으로 묶어야 하는 까닭을 실제 출력으로 설명할 수 있어요.
- `"use cache"`와 `updateTag("menus")` 덕분에 Firestore를 언제 읽는지 dev 로그로 확인할 수 있어요.
- 보안 규칙에 `menus`를 읽기만 열고, Admin SDK는 그 규칙을 건너뛴다는 것을 설명할 수 있어요.
- Admin SDK, 웹 SDK, Supabase 2강의 `pg`, Supabase 3강의 `supabase-js`를 "어디서 도는지"와 "규칙을 지나는지"로 나눠 말할 수 있어요.

## 시작하기 전에

- 1강의 끝 상태를 써요. `~/next-cafe`에 웹 SDK(`firebase`)와 `lib/firebase/client.ts`, 손님 한마디(`reviews`)용 `firestore.rules`, `firebase.json`이 있어요. 메뉴는 아직 `data/menus.json`에 있어요.
- Firebase Emulator Suite를 1강처럼 켜요. 프로젝트 ID는 `demo-next-cafe`예요. `demo-`로 시작하는 ID는 클라우드에 연결하지 않는 연습용이에요.
- Next.js 7강의 `"use cache"`, `cacheLife`, `cacheTag`, `updateTag`, Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`, Next.js 10강의 Vercel 환경 변수, Next.js 11강의 Server Action, Supabase 2강의 `server-only`와 `node --env-file`을 배운 것으로 써요.
- 슬라이드의 출력과 화면은 모두 에뮬레이터에 붙인 앱에서 받았어요. 서비스 계정 키도 실습 3에서 만드는 연습용 키예요. 콘솔과 Google 계정 없이 끝까지 할 수 있어요.
- 다루지 않아요: 실시간 구독(`onSnapshot`), 복합 색인, 하위 컬렉션, 로그인(3강), 주문 옮기기(3강), Cloud Functions.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | `/admin`의 추가가 `data/menus.json`을 바꾸는 장면, 1강 규칙으로는 메뉴를 브라우저에 맡길 수 없는 까닭, 두 길(웹 SDK와 Admin SDK) 큰 그림 |
| 2 · 가장 작은 예제 | 6~13 | 패키지 설치, 서비스 계정 키 파일, `.env.local`의 세 값과 `.env.example`, `lib/firebase/admin.ts`, `seed-menus.mjs`, 에뮬레이터 UI의 `menus`, `getMenus`, `/menu`와 dev 로그 |
| 3 · 하나씩 보기 | 14~20 | `addMenu`와 트랜잭션, 관리자 둘이 동시에 더하는 실험, `toggleMenuSoldOut`, `deleteMenu`와 삭제 버튼, `updateTag`와 dev 로그, 규칙에 `menus` 더하기, 1강에서 바뀐 파일 |
| 4 · 비교 | 21~22 | 1강의 파일과 2강의 Firestore, Admin SDK·웹 SDK·`pg`·`supabase-js` |
| 5 · 오류와 함정 | 23~28 | 브라우저에서 쓰면 `PERMISSION_DENIED`, 클라이언트 컴포넌트에서 `admin.ts`, 키에 `NEXT_PUBLIC_`, `Failed to parse private key.`, `credentials` 경고, `--env-file`을 뺀 seed |
| 6 · 실제 상황 | 29~31 | Vercel의 세 값, `next build`도 Firestore를 읽어요, 읽은 문서 수와 무료 한도 |
| 정리 | 32~34 | 막힐 때 보는 표, 오늘 배운 것, 한 장 요약 |

## 핵심 개념

```
브라우저 ──웹 SDK(firebase)──▶ 보안 규칙 ──▶ Firestore
                                menus: 읽기만 허락, 쓰기는 false

브라우저 ──/admin 폼──▶ Next 서버 (Server Action)
                         └▶ data/menus.ts ▶ lib/firebase/admin.ts (Admin SDK, 서비스 계정 키)
                                            └──────────────▶ Firestore  (규칙을 거치지 않아요)
```

| 무엇 | 누가 | 쓰는 값 |
| --- | --- | --- |
| 메뉴 읽기, 추가, 품절, 삭제 | 서버의 Admin SDK (`firebase-admin`) | `FIREBASE_PROJECT_ID`, `FIREBASE_CLIENT_EMAIL`, `FIREBASE_PRIVATE_KEY` (서버만, `NEXT_PUBLIC_` 없음) |
| 손님 한마디 쓰기, 메뉴 읽기 실험 | 브라우저의 웹 SDK (`firebase`, 1강) | `NEXT_PUBLIC_FIREBASE_*` (보여도 되는 값) |
| 누가 무엇을 할 수 있는지 | `firestore.rules` | 웹 SDK에만 적용돼요 |

- 서비스 계정 키는 프로젝트의 모든 데이터를 읽고 쓰는 열쇠예요. Firebase 문서는 서버용 라이브러리가 보안 규칙을 모두 건너뛴다고 적어요. 그래서 키는 서버에만 두고, 키 파일은 저장소에 올리지 않아요.
- 웹 SDK 설정값(`NEXT_PUBLIC_FIREBASE_API_KEY` 같은 값)은 브라우저에 보여도 돼요. 이 값으로 들어오면 규칙이 허락한 것만 할 수 있어요.
- Supabase 2강·3강과 짝지으면 Admin SDK는 `pg`(비밀 값, RLS를 건너뜀), 웹 SDK는 publishable 키를 쓰는 `supabase-js`(공개 값, RLS를 지남)와 같은 자리예요.

```ts
// lib/firebase/admin.ts
import "server-only";
import { cert, getApps, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";

// 서비스 계정 키로 접속해요. 이 키가 있으면 보안 규칙을 건너뛰어요.
const app =
  getApps()[0] ??
  initializeApp({
    credential: cert({
      projectId: process.env.FIREBASE_PROJECT_ID,
      clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
      // .env 파일에는 줄바꿈이 \n 글자로 들어 있어요
      privateKey: process.env.FIREBASE_PRIVATE_KEY?.replace(/\\n/g, "\n"),
    }),
  });

export const adminDb = getFirestore(app);
```

- `import "server-only"`: 이 파일을 클라이언트 컴포넌트가 불러오면 빌드가 멈춰요(5파트).
- `getApps()[0] ??`: `next dev`는 파일을 고칠 때마다 모듈을 다시 읽어요. 이미 만든 앱이 있으면 그것을 써요.
- `replace(/\\n/g, "\n")`: 키를 큰따옴표 없이 붙여 넣으면 `\n`이 두 글자로 남아요. 그때 진짜 줄바꿈으로 바꿔 줘요. 큰따옴표로 감싸면 Next가 이미 줄바꿈으로 바꿔 줘서 아무 일도 하지 않아요.
- `.env.local`에 `FIRESTORE_EMULATOR_HOST`가 있으면 Admin SDK는 클라우드 대신 에뮬레이터로 가요. 연습할 때만 넣어요.

Supabase 2강의 Postgres와 짝지으면 이래요.

| Firestore | Supabase 2강의 Postgres |
| --- | --- |
| 컬렉션 `menus` | 표 `menus` |
| 문서 `"2"` | `id`가 2인 줄 |
| 필드 `soldOut` | 칸 `sold_out` |

표를 미리 만들지 않아요. 문서를 처음 쓰면 컬렉션이 생겨요. 문서 ID는 글자라서 메뉴 번호를 `String(id)`로 바꿔 쓰고, 정렬과 다음 번호를 위해 문서 안에도 숫자 `id` 필드를 넣어요.

## 실습

### 1. 1강의 저장이 어디로 가는지 보기

1강 상태에서 `/admin`으로 바닐라라떼 6000원을 더한 뒤 확인해요.

```bash
git status --short -- data
```

```
 M data/menus.json
```

메뉴가 소스 코드와 같은 폴더의 파일에 들어갔어요. 확인했으면 `git checkout data/menus.json`으로 되돌려요.

### 2. 패키지 설치

```bash
cd ~/next-cafe
npm install firebase-admin server-only
```

```
added 33 packages, and audited 1057 packages in 3s

242 packages are looking for funding
  run `npm fund` for details

7 moderate severity vulnerabilities

To address issues that do not require attention, run:
  npm audit fix

To address all issues (including breaking changes), run:
  npm audit fix --force

Run `npm audit` for details.
```

설치 전에 `npm warn ERESOLVE` 경고가 여러 줄 나와요. eslint 쪽 경고라 그대로 둬요. `moderate` 7개는 1강에서 설치한 `firebase-tools` 쪽에서 와요. `npm audit fix --force`는 다른 패키지의 큰 버전을 바꿀 수 있어서 수업에서는 치지 않아요.

### 3. 서비스 계정 키와 `.env.local`

Admin SDK는 서비스 계정 키가 있어야 켜져요. 에뮬레이터는 이 키가 진짜인지 확인하지 않지만, `cert`가 읽을 수 있는 모양이어야 해요. 그래서 연습용 키를 하나 만들어요. Firebase 콘솔과 Google 계정은 필요 없어요. `scripts/make-demo-key.mjs`를 만들어요.

```js
// scripts/make-demo-key.mjs
// 에뮬레이터 연습용 서비스 계정 값을 만들어 .env.local 끝에 더해요.
// 실행: node scripts/make-demo-key.mjs
import { appendFileSync, readFileSync } from "node:fs";
import { generateKeyPairSync } from "node:crypto";

const FILE = ".env.local";
if (readFileSync(FILE, "utf8").includes("FIREBASE_PRIVATE_KEY=")) {
  console.log(".env.local에 이미 FIREBASE_PRIVATE_KEY가 있어요. 아무것도 바꾸지 않았어요");
  process.exit(0);
}

const { privateKey } = generateKeyPairSync("rsa", {
  modulusLength: 2048,
  publicKeyEncoding: { type: "spki", format: "pem" },
  privateKeyEncoding: { type: "pkcs8", format: "pem" },
});
// 여러 줄짜리 키를 \n 글자가 든 한 줄로 바꿔요
const oneLine = privateKey.replaceAll("\n", "\\n");

appendFileSync(
  FILE,
  `
FIREBASE_PROJECT_ID=demo-next-cafe
FIREBASE_CLIENT_EMAIL=firebase-adminsdk@demo-next-cafe.iam.gserviceaccount.com
FIREBASE_PRIVATE_KEY="${oneLine}"
FIRESTORE_EMULATOR_HOST=127.0.0.1:8080
`,
);
console.log("연습용 키를 만들어 .env.local에 네 줄을 더했어요");
```

```bash
node scripts/make-demo-key.mjs
```

```
연습용 키를 만들어 .env.local에 네 줄을 더했어요
```

`.env.local`을 열면 1강에서 넣은 값 아래에 네 줄이 더 있어요. 키는 만들 때마다 다르고 한 줄이 아주 길어서 여기서는 가운데를 줄였어요. 아래 글을 복사하지 말고 스크립트가 넣은 값을 그대로 써요.

```
FIREBASE_PROJECT_ID=demo-next-cafe
FIREBASE_CLIENT_EMAIL=firebase-adminsdk@demo-next-cafe.iam.gserviceaccount.com
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nMIIE…-----END PRIVATE KEY-----\n"
FIRESTORE_EMULATOR_HOST=127.0.0.1:8080
```

이 키는 내 컴퓨터에서 만든 것이라 진짜 Firebase 프로젝트에는 들어가지 못해요. `.env.local`을 고친 뒤에는 `npm run dev`를 껐다 켜요.

`.env.example`에는 이름만 적어요.

```
# 서비스 계정 키 JSON에서 옮겨요 (서버 전용, NEXT_PUBLIC_ 붙이지 않아요)
FIREBASE_PROJECT_ID=
FIREBASE_CLIENT_EMAIL=
FIREBASE_PRIVATE_KEY=
# 에뮬레이터로 연습할 때만 127.0.0.1:8080
FIRESTORE_EMULATOR_HOST=
```

클라우드 프로젝트에 붙일 때는 콘솔에서 받은 진짜 키로 바꿔요. Firebase 콘솔 › 프로젝트 설정 › 서비스 계정 › 새 비공개 키 생성을 누르면 JSON 키 파일이 내려와요. 이 파일은 코드 폴더 밖에 두고 저장소에 올리지 않아요. `project_id`, `client_email`, `private_key` 세 칸을 옮기고, `private_key`는 파일에 적힌 `\n`을 그대로 둔 채 큰따옴표로 감싸 한 줄로 붙여 넣어요. `FIRESTORE_EMULATOR_HOST` 줄은 지워요.

### 4. `lib/firebase/admin.ts`와 메뉴 옮기기

`lib/firebase/admin.ts`는 핵심 개념의 코드예요. 메뉴 네 개는 스크립트로 한 번 옮겨요.

```js
// scripts/seed-menus.mjs
// data/menus.json을 Firestore menus 컬렉션에 한 번 옮겨요.
// 실행: node --env-file=.env.local scripts/seed-menus.mjs
import { readFile } from "node:fs/promises";
import { cert, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});
const db = getFirestore();

const menus = JSON.parse(await readFile("data/menus.json", "utf8"));
const batch = db.batch();
for (const menu of menus) {
  batch.set(db.collection("menus").doc(String(menu.id)), menu);
}
await batch.commit();
console.log(`메뉴 ${menus.length}개를 옮겼어요`);
```

에뮬레이터를 1강과 같은 명령으로 켜고, 이 터미널은 그대로 둬요.

```bash
npx firebase emulators:start --project demo-next-cafe
```

새 터미널을 열어 메뉴를 옮겨요.

```bash
node --env-file=.env.local scripts/seed-menus.mjs
```

```
The `credentials` option is deprecated. Please use the `auth` object constructor instead. For more details, see https://cloud.google.com/docs/authentication/external/externally-sourced-credentials.
메뉴 4개를 옮겼어요
```

첫 줄 경고는 그대로 둬요(문제 해결 표). `batch`는 네 문서를 한꺼번에 보내고, 모두 성공하거나 모두 실패해요. `http://127.0.0.1:4000/firestore`의 에뮬레이터 UI를 열면 `menus` 컬렉션에 문서 `1`부터 `4`까지 보여요.

### 5. `data/menus.ts`를 Firestore로

함수 이름(`getMenus`, `addMenu`, `toggleMenuSoldOut`)과 돌려주는 모양은 그대로라서 페이지는 고치지 않아요. `deleteMenu`는 새로 더해요.

```ts
// data/menus.ts (일부)
// 문서 ID는 메뉴 번호를 글자로 바꾼 값이에요 ("1", "2", ...)
const menusRef = adminDb.collection("menus");

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("Firestore에서 메뉴를 읽어요");
  const snap = await menusRef.orderBy("id").get();
  return snap.docs.map((doc) => doc.data() as Menu);
}

export async function addMenu(name: string, price: number): Promise<Menu> {
  // 마지막 번호를 읽고 새 번호로 쓰는 일을 한 번에 해요
  return adminDb.runTransaction(async (tx) => {
    const last = await tx.get(menusRef.orderBy("id", "desc").limit(1));
    const id = (last.docs[0]?.get("id") ?? 0) + 1;
    const menu = { id, name, price, soldOut: false, image: "/images/new.jpg" };
    tx.create(menusRef.doc(String(id)), menu);
    return menu;
  });
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  const ref = menusRef.doc(String(id));
  return adminDb.runTransaction(async (tx) => {
    const snap = await tx.get(ref);
    if (!snap.exists) {
      throw new Error(`없는 메뉴예요: ${id}`);
    }
    const menu = snap.data() as Menu;
    menu.soldOut = !menu.soldOut;
    tx.update(ref, { soldOut: menu.soldOut });
    return menu;
  });
}

export async function deleteMenu(id: number): Promise<void> {
  await menusRef.doc(String(id)).delete();
}
```

- 트랜잭션 안에서는 읽기(`tx.get`)를 먼저, 쓰기(`tx.create`, `tx.update`)를 나중에 해요. 읽은 문서가 그사이 바뀌면 Firestore가 함수를 처음부터 다시 돌려요.
- `tx.create`는 같은 ID의 문서가 이미 있으면 실패해요. 남의 메뉴를 덮어쓰지 않아요.
- `delete()`는 없는 문서를 지워도 오류가 나지 않아요. Supabase 2강의 `rowCount`처럼 지운 개수를 알려 주지 않아요.

`app/admin/actions.ts`에는 `removeMenu`를 더하고, `app/admin/page.tsx`의 줄마다 삭제 버튼을 달아요.

```ts
export async function removeMenu(id: number) {
  await deleteMenu(id);
  updateTag("menus");
}
```

```tsx
<form action={removeMenu.bind(null, m.id)}>
  <button className="text-sm text-red-700 underline">삭제</button>
</form>
```

`npm run dev`로 `/menu`를 열면 seed에서 `soldOut: true`였던 라떼가 품절로 나와요. dev 터미널에는 처음 한 번만 진짜로 읽은 줄이 찍히고, 그 뒤에는 `Cache`로 시작하는 줄만 나와요. `Cache` 줄은 캐시가 저장해 둔 로그를 다시 보여 준 거예요.

```
Firestore에서 메뉴를 읽어요
 Cache  Firestore에서 메뉴를 읽어요
 GET /menu 200 in 548ms (next.js: 31ms, application-code: 517ms)
 Cache  Firestore에서 메뉴를 읽어요
…
 GET /menu 200 in 80ms (next.js: 1.6ms, application-code: 78ms)
```

`/admin`에서 메뉴를 더하거나 품절을 바꾸면 Server Action의 `updateTag("menus")`가 캐시를 지워서, 바로 다음 화면을 그릴 때 한 번 더 진짜로 읽어요.

### 6. 규칙에 `menus` 더하기

`firestore.rules`의 `reviews` 아래에 더해요.

```
// 메뉴: 브라우저에서는 읽기만. 쓰기는 서버(Admin SDK)만 해요
match /menus/{id} {
  allow read: if true;
  allow write: if false;
}
```

규칙 파일을 저장하면 에뮬레이터 터미널에 `Rules updated.`가 뜨고 새 규칙을 써요. 이 줄이 안 보일 때만 에뮬레이터를 껐다 켜요. 끄면 옮긴 메뉴가 사라지니 `scripts/seed-menus.mjs`를 다시 실행해요. 브라우저에서 웹 SDK로 메뉴를 읽으면 `읽기 성공: 문서 4개`가 나오고, 쓰려고 하면 막혀요(5파트). 그런데 seed와 `/admin`의 추가는 잘 됐어요. Admin SDK는 이 규칙을 지나지 않기 때문이에요.

### 7. (따라 치지 않아도 돼요) 관리자 둘이 같은 순간에 메뉴를 더하면

`tools/race.mjs`는 바닐라라떼와 콜드브루를 `Promise.allSettled`로 동시에 더해요. 먼저 트랜잭션 없이 마지막 번호를 읽고 따로 `create`하고, 다음에 `addMenu`와 같은 트랜잭션으로 해요. 무엇이 나올지 먼저 예상해 봐요.

```bash
node --env-file=.env.local race.mjs
```

```
[트랜잭션 없이]
  실패: 6 ALREADY_EXISTS: entity already exists: EntityRef[partitionRef=dev~demo-next-cafe, path=/menus/5]
  콜드브루 5번으로 더했어요
[트랜잭션으로]
  바닐라라떼 6번으로 더했어요
  콜드브루 5번으로 더했어요
```

트랜잭션 없이는 둘 다 마지막 번호 4를 읽고 5번을 만들려다 하나가 실패해요. 트랜잭션으로 하면 늦은 쪽이 다시 읽고 6번으로 들어가요. 첫 줄의 `credentials` 경고는 위 출력에서 뺐어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install firebase-admin server-only` | 서버용 Firebase와 서버 전용 표시를 설치해요 |
| `npx firebase emulators:start --project demo-next-cafe` | 1강처럼 에뮬레이터를 켜요. 규칙은 저장하면 다시 읽어요 |
| `node scripts/make-demo-key.mjs` | 연습용 서비스 계정 키를 만들어 `.env.local`에 넣어요 |
| `node --env-file=.env.local scripts/seed-menus.mjs` | `data/menus.json`의 메뉴 네 개를 `menus` 컬렉션에 옮겨요 |
| `npm run dev` | `/menu`, `/admin`을 열고 dev 로그에서 진짜 읽기와 `Cache` 줄을 봐요 |
| `git diff --stat f117 f118` | 1강에서 바뀐 파일을 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `FirebaseError: [code=permission-denied]: PERMISSION_DENIED: false for 'update' @ L14` | 브라우저의 웹 SDK로 `menus`에 썼어요. `L14`는 `firestore.rules`의 `allow write: if false;` 줄이에요 | 메뉴는 Server Action에서 서버가 바꿔요 |
| `You're importing a module that depends on "server-only" into a React Client Component module.` | `"use client"` 컴포넌트가 `lib/firebase/admin.ts`를 불러왔어요 | 서버 컴포넌트에서 읽어 props로 넘기거나 `/api/menus`를 불러요 |
| `FirebaseAppError: Failed to parse private key.` (`seed-menus.mjs`를 실행할 때) | 교안이나 슬라이드의 줄인 키(`MIIE…`)를 그대로 붙여 넣었어요 | `.env.local`에서 `FIREBASE_PROJECT_ID`부터 네 줄을 지우고 `node scripts/make-demo-key.mjs`를 다시 실행해요 |
| `Error: Failed to parse private key.` (원인 칸 `DECODER routines::unsupported`), `/menu`가 500 | 키를 큰따옴표 없이 붙여 넣어 `\n`이 두 글자로 남았고, `replace`가 없어요 | `admin.ts`의 `replace(/\\n/g, "\n")`를 두고, 키는 큰따옴표로 감싸요 |
| `Service account object must contain a string "project_id" property.`, `next build`가 `/api/menus`에서 멈춰요 | 빌드하는 곳에 세 값이 없어요 | `.env.local`이나 Vercel 환경 변수에 세 값을 넣어요 |
| `TypeError: Cannot read properties of undefined (reading 'replace')` | `node`로 seed를 돌리면서 `.env.local`을 읽지 않았어요 | `node --env-file=.env.local scripts/seed-menus.mjs` |
| ``The `credentials` option is deprecated. Please use the `auth` object constructor instead.`` | 우리 코드에는 `credentials`가 없어요. `cert`로 넘긴 키를 패키지 안쪽에서 다룰 때 찍혀요 | 그대로 둬요. 메뉴도 옮겨지고 빌드도 성공해요 |
| `6 ALREADY_EXISTS: entity already exists` (메뉴 추가) | 다음 번호를 트랜잭션 밖에서 정했어요 | `runTransaction` 안에서 읽고 `tx.create`해요 |
| 규칙을 고쳤는데 그대로예요 | 파일을 저장하지 않았거나, 에뮬레이터가 바뀐 파일을 놓쳤어요 | 저장한 뒤 터미널에 `Rules updated.`가 뜨는지 보고, 안 뜨면 에뮬레이터를 껐다 켜고 메뉴를 다시 옮겨요 |
| 빌드는 되는데 `.next/static`에 키가 보여요 | 키 이름에 `NEXT_PUBLIC_`을 붙였어요 | 이름에서 `NEXT_PUBLIC_`을 빼고, 이미 배포했다면 콘솔에서 그 키를 지우고 새로 만들어요 |

## 자료

아래 문서를 2026-12-16~17에 읽고 슬라이드와 이 문서에 옮겼어요.

| 내용 | 문서 | 읽은 날 |
| --- | --- | --- |
| Admin SDK 설치, 서비스 계정 키(새 비공개 키 생성), `cert`로 앱 만들기 | [Add the Firebase Admin SDK to your server](https://firebase.google.com/docs/admin/setup) | 2026-12-16 |
| 서버용 라이브러리는 보안 규칙을 모두 건너뛰고 IAM으로 권한을 받아요 | [Get started with Cloud Firestore Security Rules](https://firebase.google.com/docs/firestore/security/get-started) | 2026-12-16 |
| 트랜잭션은 읽기를 쓰기보다 먼저 하고, 함수가 여러 번 돌 수 있어요 | [Transactions and batched writes](https://firebase.google.com/docs/firestore/manage-data/transactions) | 2026-12-16 |
| `FIRESTORE_EMULATOR_HOST`가 있으면 Admin SDK가 에뮬레이터로 가요 | [Connect your app to the Cloud Firestore Emulator](https://firebase.google.com/docs/emulator-suite/connect_firestore) | 2026-12-16 |
| 문서를 읽고 쓰고 지운 수만큼 세고, 결과가 없는 쿼리도 읽기 1번, 무료 한도는 태평양 시간 자정 무렵에 다시 채워져요 | [Understand Cloud Firestore billing](https://firebase.google.com/docs/firestore/pricing) | 2026-12-17 |
| Spark의 하루 무료 한도: 읽기 50,000, 쓰기 20,000, 지우기 20,000 | [Firebase pricing](https://firebase.google.com/pricing) | 2026-12-17 |

`credentials` 경고가 어디서 찍히는지는 문서에서 찾지 못했어요. 우리 코드에 그 단어가 없고, 경고가 나도 결과가 같다는 것까지만 직접 확인했어요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  capture.sh       f117과 f118 next-cafe, 에뮬레이터에서 수업 순서대로 명령을 실행하고 화면을 찍어요
  shots.js         capture.sh가 부르는 Playwright 화면 캡처
  race.mjs         관리자 둘이 동시에 메뉴를 더하는 실험 (트랜잭션 없이, 트랜잭션으로)
  try-delete.mjs   없는 문서 99를 지워 보는 실험
  variants/        오류 장면용으로 f118 위에 덮어쓰는 파일 (e_browser_write, e_client_admin, e_leak, e_no_replace)
  collect.py       capture.sh의 출력을 tools/out/res.json으로 모으고, 쓰는 화면을 tools/out/shots/로 복사해요. 키와 포트를 바꿔 적어요
  base.py          편집기, 터미널, 브라우저 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        34장의 내용
  out/             res.json, shots/*.png, pending_shots.json
firebase-firestore-slides.html   배포용 HTML
firebase-firestore-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 바꾸지 않아요. 시작은 next-cafe 태그 `f117`, 끝은 `f118`이에요. 오류 장면은 `tools/variants/`의 파일을 `f118` 위에 잠깐 덮어써서 재현하고, 끝나면 `f118`로 되돌려요.
  - `e_browser_write`: `/try-write` 실험 페이지(웹 SDK로 `menus` 읽기, 문서 1에 `setDoc`). 19쪽과 23쪽
  - `e_client_admin`: `"use client"`인 `KioskBoard.tsx`가 `adminDb`를 불러요. 24쪽
  - `e_leak`: `.env.local`에 `NEXT_PUBLIC_FIREBASE_PRIVATE_KEY`를 더하고 `KioskBoard.tsx`에서 찍어요. 25쪽. `grep`으로 `.next/static/chunks/`의 파일 하나에서 키를 찾았어요
  - `e_no_replace`: `admin.ts`에서 `replace`를 뺐어요. `.env.local`의 키도 큰따옴표 없이 바꿔 넣고 찍었어요. 큰따옴표로 감싼 키는 `replace`가 없어도 Next가 줄바꿈으로 바꿔서 이 오류가 나지 않아요. 26쪽
- 출력은 Node.js v26.14.0, npm 10.9.9, Next.js 16.5.1, React 19.3.1, `firebase-admin` ^14.7.0, `firebase` ^13.5.1, `firebase-tools` 16.0.0, `server-only` ^0.0.1, Java 25(에뮬레이터)에서 받았어요.
- 다른 작업과 겹치지 않게 포트를 옮겨서 찍었어요. dev 3118, Firestore 8180, websocket 9160, Auth 9199, UI 4100, hub 4410, logging 4510이에요. `collect.py`가 출력 글자의 포트를 수업 기준인 3000, 8080, 9099, 4000으로 바꿔 적었어요. 상태 코드와 경로는 같아요. 에뮬레이터 로그의 `::1` 경고 줄은 이 환경에서만 나온 것이라 슬라이드에 넣지 않았고, 이 줄들의 hub, logging 포트 숫자는 바꾸지 않았어요.
- 에뮬레이터 프로젝트는 `demo-next-cafe`예요. 서비스 계정 키는 연습용으로 만든 RSA 키예요. 슬라이드와 이 문서에는 `-----BEGIN PRIVATE KEY-----\nMIIE…`까지만 남기고 가렸어요(`collect.py`).
- Admin SDK 코드를 돌릴 때는 꼭 `FIRESTORE_EMULATOR_HOST`가 있는지 확인해요. 없으면 `demo-` 프로젝트라도 클라우드 주소로 나가려고 해요.
- 화면 캡처에서는 Next 개발 표시기를 숨겼어요. 26쪽만 오류 화면을 보여 주려고 그대로 뒀어요.
- 30쪽의 빌드 실패는 `.env.local`에서 `FIREBASE_`와 `FIRESTORE_`로 시작하는 줄을 모두 지우고, 성공은 에뮬레이터를 켠 채로 `npm run build`를 돌려 받았어요. 빌드 중에도 Firestore를 읽어서 에뮬레이터가 켜져 있어야 해요.
- 클라우드 프로젝트에서 받은 출력은 없어요. Vercel 배포, 클라우드 오류 문구, 실제 콘솔 화면은 확인하지 않았어요. 키 파일의 칸 이름은 `project_id`가 오류 메시지에 나온 것만 직접 확인했고, 나머지 칸은 Admin SDK 문서와 `cert`가 받는 이름을 따랐어요.
- `f118`에서 알아 둘 점: `deleteMenu`는 문서가 있는지 보지 않아서 없는 번호도 조용히 성공해요(17쪽에서 일부러 보여 줘요). `data/menus.json`은 seed에 쓰려고 그대로 남아 있어요.
- 콘솔 화면 두 장은 실제 Google 계정이 있어야 찍을 수 있어서 점선 자리만 두었어요. 찍으면 같은 이름으로 `tools/out/shots/`에 넣고 `gen.py`를 다시 실행해요. 목록은 `tools/out/pending_shots.json`에도 있어요.
  - `console_service_account.png` (7쪽): Firebase 콘솔 › 프로젝트 설정 › 서비스 계정 › 새 비공개 키 생성 버튼과 확인 창의 키 생성 버튼
  - `vercel_env_firebase.png` (29쪽): Vercel › 프로젝트 › Settings › Environment Variables에 `FIREBASE_PROJECT_ID`, `FIREBASE_CLIENT_EMAIL`, `FIREBASE_PRIVATE_KEY`를 더한 모습. 값은 가려요

다시 만들기(이 챕터 폴더에서):

```bash
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers
PROJ=/home/claude/w/r118 CAP=/home/claude/w/r118/captures bash tools/capture.sh
python3 tools/collect.py /home/claude/w/r118/captures /home/claude/w/r118
python3 tools/gen.py slides                   # slides/*.html, deck.json, out/pending_shots.json
node ../tools/build_player.js slides firebase-firestore-slides.html
node ../tools/export.js slides firebase-firestore-slides.pdf
node ../tools/check.js slides /home/claude/review/118/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-firestore-slides.html /home/claude/review/118/played
```

`capture.sh`를 돌리기 전에 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 해요. 에뮬레이터와 dev 서버는 `capture.sh`가 켜고 끝나면 꺼요. 원본 출력은 `/home/claude/w/r118/captures/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Firebase 1강 · Firebase 소개와 요금제](../117-firebase-intro) · [커리큘럼](../README.md) · [다음: Firebase 3강 · 로그인 (Auth) →](../119-firebase-auth)

<!-- /curriculum:nav -->
