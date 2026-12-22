# Firebase 1강 · Firebase 소개와 요금제

> Supabase 1강부터 4강까지는 next-cafe에 Supabase를 붙였어요. Firebase 1강부터 4강까지는 Next.js 19강 끝 모양의 `~/next-cafe`에서 다시 출발해 같은 일을 Firebase로 해요. 이 챕터에서는 Firebase 프로젝트 안에 무엇이 있는지, 무료 Spark 요금제로 어디까지 쓰는지, 왜 Storage는 빼는지 알아봐요. 그다음 `firebase`와 `firebase-tools`를 설치하고, 카드 등록도 Google 로그인도 없이 Emulator Suite를 켜서 Firestore에 첫 문서를 써요. 가게 소개 화면에는 손님 한마디를 붙여요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/117-firebase-intro/firebase-intro-slides.html) · [PDF 받기](https://axroadmap.com/decks/117-firebase-intro/firebase-intro-slides.pdf) | [Supabase 4강 · 파일 저장소 (Storage)](../116-supabase-storage) | [Firebase 2강 · Firestore 데이터베이스](../118-firebase-firestore) |

<!-- /curriculum:top -->

## 학습 목표

- Next.js 19강의 카페 앱에 무엇이 더 필요한지 말하고, 그 일을 맡는 Firebase 제품(Firestore, Authentication)을 짝지을 수 있어요.
- Storage, Hosting과 App Hosting, Functions가 무엇인지 이름으로 알고, 그중 Storage, App Hosting, Functions는 Spark에서 쓸 수 없다는 것을 알아요.
- Spark와 Blaze의 차이와 Spark의 Firestore, Authentication 한도를 말할 수 있어요.
- `npx firebase emulators:start --project demo-next-cafe`로 에뮬레이터를 켜고, 스크립트로 쓴 문서를 Emulator UI에서 찾을 수 있어요.
- `lib/firebase/client.ts`의 설정 값이 비밀이 아닌 까닭과, 앱을 하나만 만들고 에뮬레이터에 한 번만 연결하는 까닭을 설명할 수 있어요.
- `addDoc`, `serverTimestamp`, `query`, `orderBy`, `limit`, `getDocs`로 손님 한마디를 쓰고 읽어요.
- `firestore.rules`가 쓰기를 막을 때 나오는 `PERMISSION_DENIED … @ L7`을 읽고, 테스트 모드 규칙이 왜 위험한지 알아요.

## 시작하기 전에

- Next.js 19강 끝 모양의 `~/next-cafe`에서 시작해요. Supabase 1강~4강에서 Supabase를 붙인 폴더가 아니라 Next.js 19강 끝 모양이에요. `npm run dev`로 메뉴, 장바구니, 주문 현황, 가게 소개, 관리 화면이 열려야 해요.
- JDK 25 이상이 있어야 해요. 에뮬레이터는 Java로 돌아요. `java -version`으로 먼저 확인해요.
- Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`, Next.js 5강의 `"use client"`와 React 9강의 `useEffect`를 배운 것으로 써요.
- Google 계정과 Firebase 콘솔은 집에서 따라 할 때만 필요해요. 수업은 콘솔 없이 에뮬레이터로 해요. 카드는 등록하지 않아요.
- 다루지 않아요: 메뉴를 Firestore로 옮기기와 Admin SDK(2강), 주문 옮기기(3강), 가입과 로그인(3강), 실시간으로 받기(4강), 규칙을 콘솔 프로젝트에 올리기, Storage, Hosting, App Hosting, Functions, Blaze 요금제.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 주문이 `data/orders.json`에 쌓이는 모습, 손님 한마디를 남길 곳이 없는 가게 소개, Firebase 프로젝트의 큰 그림 |
| 2 · 가장 작은 예제 | 6~9 | `firebase`와 `firebase-tools` 설치, 에뮬레이터 켜기, `hello-firestore.mjs`로 첫 문서, Emulator UI |
| 3 · 하나씩 보기 | 10~18 | 이 과정에서 쓰는 제품, 콘솔에서 프로젝트·웹 앱·데이터베이스 만들기, `client.ts` 두 쪽, 손님 한마디 두 쪽, `firestore.rules` |
| 4 · 비교 | 19~22 | 표 한 줄과 문서 하나, Supabase와 Firebase, Spark와 Blaze, Storage가 Blaze 요금제인 까닭 |
| 5 · 오류와 함정 | 23~27 | Java 25 미만, 101자 쓰기와 `PERMISSION_DENIED`, 테스트 모드 규칙, 꺼진 에뮬레이터, 다른 주소로 다시 연결 |
| 6 · 실제 상황 | 28~30 | `.env.local`과 터미널 두 개, 에뮬레이터 데이터 남기기, 1강~4강 순서 |
| 마무리 | 31~33 | 막힐 때, 정리, 한 장 요약 |

## 핵심 개념

```
브라우저 (next-cafe 화면, 웹 SDK `firebase`)
   │  addDoc, getDocs …
   ▼
Firebase 프로젝트 ─┬─ 보안 규칙 firestore.rules ─▶ Firestore      컬렉션과 문서     1강~4강
                   ├─ Authentication                                가입과 로그인     3강
                   └─ (이름만) Storage, Hosting, App Hosting, Functions
Next 서버 ── Admin SDK `firebase-admin` (규칙을 건너뛰어요) ──▶ Firestore            2강
```

- Firebase 콘솔에서 프로젝트를 하나 만들면 그 안에 여러 제품이 같이 있어요. 이 과정은 Firestore와 Authentication만 써요.
- Supabase 2강에서는 Next 서버가 `pg`로 표를 읽고, 브라우저는 표에 닿지 못하게 막았어요. Firestore는 브라우저의 웹 SDK가 바로 문서를 읽고 써요. 그 대신 `firestore.rules`가 요청마다 허락할지 정해요. 규칙에 적지 않은 일은 모두 막혀요.
- `firebaseConfig`(apiKey, authDomain, projectId, appId)는 비밀이 아니에요. 어느 프로젝트로 가는지 알려 주는 값이라 `NEXT_PUBLIC_`을 붙여 브라우저에 보내요. 2강의 `FIREBASE_PRIVATE_KEY`는 규칙을 건너뛰는 진짜 비밀이라 서버에만 둬요.
- Firestore는 컬렉션 안에 문서를 둬요. 컬렉션은 첫 문서를 쓸 때 저절로 생기고, `addDoc`은 20글자 자동 ID를 만들어요. 시각은 `serverTimestamp()`로 Firestore가 적게 해요.
- 연습은 에뮬레이터로 해요. 프로젝트 ID를 `demo-`로 시작하게 주면 콘솔 프로젝트 없이 켜지고, 에뮬레이터 밖의 진짜 서비스에는 닿지 않아요.

Supabase와 Firestore

| | Supabase 2강 | Firestore |
| --- | --- | --- |
| 어디에 담나요 | 표 (열을 먼저 정해요) | 컬렉션 (첫 문서를 쓸 때 생겨요) |
| 하나를 부르는 이름 | 줄 (row) | 문서 (document) |
| ID | 1, 2, 3 (identity) | 20글자 자동 ID |
| 시각 | `default now()` | `serverTimestamp()` |
| 묻는 방법 | SQL | SDK 함수 (`query`, `orderBy`, `limit`) |
| 누가 데이터에 닿나요 | Next 서버가 `pg`로 | 브라우저가 웹 SDK로, 서버는 Admin SDK로 (2강) |
| 무엇이 지키나요 | 서버 코드 (표는 RLS로 닫아 둠) | 보안 규칙 `firestore.rules` |

Spark와 Blaze (firebase.google.com/pricing, 2026-12-17에 읽은 값)

| 항목 | Spark | Blaze |
| --- | --- | --- |
| 가격 | 무료 | 쓴 만큼 나중에 청구, 카드 등록 |
| Firestore 저장 | 1 GiB | Spark만큼은 무료, 넘으면 요금 |
| 문서 쓰기 · 읽기 · 지우기 | 하루 20,000 · 50,000 · 20,000번 | 같은 무료량이 들어 있어요 |
| 내보내는 데이터 | 월 10 GiB | 같은 무료량이 들어 있어요 |
| Authentication | 월 사용자 50,000명 (전화번호 로그인은 안 돼요) | 같은 무료량이 들어 있어요 |
| Hosting | 저장 10 GB, 하루 360 MB 전송 | 같은 무료량이 들어 있어요 |
| Storage · Functions · App Hosting | 쓸 수 없어요 | 쓸 수 있어요 |
| 새 계정 | | 조건이 맞으면 Google Cloud 크레딧 $300 |

Storage는 2024년 9월에 발표된 변경으로 이제 Blaze 요금제가 있어야 해요. Firebase 문서에 "Cloud Storage for Firebase (even default buckets) now requires projects to be on the pay-as-you-go Blaze pricing plan."이라고 적혀 있어요. Spark 프로젝트는 버킷에 접근할 수 없고 버킷 API가 402나 403 오류를 돌려줘요. 그래서 이 과정은 카드를 등록하지 않고, 메뉴 사진은 `public/images`에 둬요(4강). 요금과 한도는 바뀔 수 있으니 수업 전에 한 번 더 확인해요.

## 실습

### 1. Next.js 19강 앱에 무엇이 빠졌는지 보기

`npm run dev`로 next-cafe를 켜고 아메리카노 두 잔을 주문해요. 터미널을 하나 더 열어요.

```bash
git status --short
```

```
 M data/orders.json
```

주문이 내 노트북의 파일 하나에 적혔어요. 가게 소개(`/about`)를 열면 사진 아래가 끝이고 손님이 글을 남길 칸이 없어요. 확인한 뒤에는 `git restore data/orders.json`으로 되돌려요.

### 2. 설치하기

```bash
npm install firebase
npm install -D firebase-tools
```

`firebase`는 웹 SDK예요. `firebase-tools`는 `firebase` 명령을 주는 개발용 도구라서 `-D`로 devDependencies에 넣어요.

```bash
npm ls firebase firebase-tools
npx firebase --version
```

```
next-cafe@0.1.0 ~/next-cafe
+-- firebase-tools@16.0.0
`-- firebase@13.5.1
16.0.0
```

### 3. 에뮬레이터 켜기

`firebase.json`에 켤 에뮬레이터와 포트를 적어요.

```json
{
  "firestore": {
    "rules": "firestore.rules"
  },
  "emulators": {
    "auth": { "port": 9099 },
    "firestore": { "port": 8080 },
    "ui": { "enabled": true, "port": 4000 },
    "singleProjectMode": true
  }
}
```

`rules`에 적은 `firestore.rules`도 같은 폴더에 지금 만들어요. 누가 무엇을 읽고 쓸 수 있는지 정하는 파일이고, 한 줄씩 보는 일은 실습 8에서 해요.

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // 손님 한마디: 누구나 읽고, 100자까지 쓸 수 있어요
    match /reviews/{id} {
      allow read: if true;
      allow create: if request.resource.data.text is string
                    && request.resource.data.text.size() > 0
                    && request.resource.data.text.size() <= 100;
    }
  }
}
```

이 파일 없이 켜면 `Cloud Firestore rules file … does not exist.` 경고가 나오고, 에뮬레이터가 모든 읽기와 쓰기를 허락해요. 나중에 파일을 만들어도 다시 읽지 않아요.

```bash
java -version
npx firebase emulators:start --project demo-next-cafe
```

```
i  emulators: Starting emulators: auth, firestore
i  emulators: Detected demo project ID "demo-next-cafe", emulated services will use a demo configuration and attempts to access non-emulated services for this project will fail.
i  firestore: Firestore Emulator logging to firestore-debug.log
✔  firestore: Firestore Emulator was started in standard edition.
✔  firestore: Firestore Emulator UI websocket is running on 9150.
┌─────────────────────────────────────────────────────────────┐
│ ✔  All emulators ready! It is now safe to connect your app. │
│ i  View Emulator UI at http://127.0.0.1:4000/               │
└─────────────────────────────────────────────────────────────┘
┌────────────────┬────────────────┬─────────────────────────────────┐
│ Emulator       │ Host:Port      │ View in Emulator UI             │
├────────────────┼────────────────┼─────────────────────────────────┤
│ Authentication │ 127.0.0.1:9099 │ http://127.0.0.1:4000/auth      │
├────────────────┼────────────────┼─────────────────────────────────┤
│ Firestore      │ 127.0.0.1:8080 │ http://127.0.0.1:4000/firestore │
└────────────────┴────────────────┴─────────────────────────────────┘
  Emulator Hub host: 127.0.0.1 port: 4400
  Other reserved ports: 4500, 9150
```

이 터미널은 켜 둔 채로 두고, 다른 명령은 새 터미널에서 쳐요. `.gitignore`에는 `firebase-debug.log`, `firestore-debug.log`, `ui-debug.log`, `.firebase/`를 더해 두었어요.

### 4. 스크립트로 첫 문서 쓰기

`scripts/hello-firestore.mjs`예요.

```js
import { initializeApp } from "firebase/app";
import { getFirestore, connectFirestoreEmulator, collection, addDoc, getDocs, serverTimestamp } from "firebase/firestore";

const app = initializeApp({ projectId: "demo-next-cafe", apiKey: "demo-key" });
const db = getFirestore(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);

const ref = await addDoc(collection(db, "reviews"), {
  text: process.argv[2] ?? "라떼가 고소해요",
  createdAt: serverTimestamp(),
});
console.log("새 문서 ID:", ref.id);

const snap = await getDocs(collection(db, "reviews"));
for (const doc of snap.docs) console.log(doc.id, doc.data().text);
process.exit(0);
```

```bash
node scripts/hello-firestore.mjs
node scripts/hello-firestore.mjs "아메리카노가 진해요"
```

```
새 문서 ID: WhgWVZrQLdj4gRgo3ESU
WhgWVZrQLdj4gRgo3ESU 라떼가 고소해요
새 문서 ID: 4zYQxiYpgNO45WnzUR0q
4zYQxiYpgNO45WnzUR0q 아메리카노가 진해요
WhgWVZrQLdj4gRgo3ESU 라떼가 고소해요
```

ID는 실행할 때마다 달라요. 브라우저에서 http://127.0.0.1:4000 을 열고 Firestore 탭에서 `reviews` 컬렉션과 문서의 `text`, `createdAt` 필드를 찾아봐요.

### 5. (집에서) 콘솔 프로젝트 만들기

1. Google 계정으로 console.firebase.google.com에 들어가 새 프로젝트를 만들고 이름을 `next-cafe`로 적어요. 요금제는 Spark 그대로 둬요.
2. 프로젝트 설정의 내 앱에서 웹 앱을 등록하면 `firebaseConfig`가 나와요. apiKey, authDomain, projectId, appId 넷을 `.env.local`에 옮겨요.
3. Firestore Database에서 데이터베이스를 만들 때 프로덕션 모드를 골라요. 테스트 모드는 누구나 읽고 덮어쓰는 규칙으로 시작해요.

`.env.example`에는 이름만 적어 둬요.

```
# Firebase 콘솔 > 프로젝트 설정 > 내 앱에서 복사해요
NEXT_PUBLIC_FIREBASE_API_KEY=
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=
NEXT_PUBLIC_FIREBASE_PROJECT_ID=
NEXT_PUBLIC_FIREBASE_APP_ID=
# 에뮬레이터로 연습할 때만 1
NEXT_PUBLIC_FIREBASE_EMULATOR=
```

수업에서는 에뮬레이터용 값을 `.env.local`에 넣어요. 데모 프로젝트라 apiKey와 appId는 아무 글자나 돼요.

```
NEXT_PUBLIC_FIREBASE_API_KEY=demo-key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=demo-next-cafe.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=demo-next-cafe
NEXT_PUBLIC_FIREBASE_APP_ID=demo-app
NEXT_PUBLIC_FIREBASE_EMULATOR=1
```

### 6. `lib/firebase/client.ts`

```ts
import { initializeApp, getApps, getApp } from "firebase/app";
import { getFirestore, connectFirestoreEmulator } from "firebase/firestore";

// 브라우저에 그대로 보이는 값이에요. 비밀이 아니라 "어느 프로젝트인지" 알려 주는 주소예요.
const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
};

// 개발 서버가 파일을 다시 읽어도 앱은 한 번만 만들어요.
export const app = getApps().length ? getApp() : initializeApp(firebaseConfig);
export const db = getFirestore(app);

// 에뮬레이터로 연습할 때만 켜요. 한 번만 연결해야 해요.
const g = globalThis as { __emulatorConnected?: boolean };
if (process.env.NEXT_PUBLIC_FIREBASE_EMULATOR === "1" && !g.__emulatorConnected) {
  connectFirestoreEmulator(db, "127.0.0.1", 8080);
  g.__emulatorConnected = true;
}
```

- `getApps().length ? getApp() : initializeApp(...)`: 이미 만든 앱이 있으면 그 앱을 써요.
- `NEXT_PUBLIC_FIREBASE_EMULATOR === "1"`일 때만 에뮬레이터로 보내요. 진짜 프로젝트에 붙일 때는 이 값을 비워요.
- `globalThis`의 표시로 연결은 한 번만 해요. Supabase 2강에서 `Pool`을 `globalThis`에 하나만 두었던 것과 같은 방법이에요.

### 7. 손님 한마디 (`components/Reviews.tsx`, `/about`)

쓰기는 `addDoc`으로 해요.

```tsx
await addDoc(collection(db, "reviews"), {
  text,
  createdAt: serverTimestamp(),
});
```

읽기는 최근 다섯 개를 한 번 읽어요.

```tsx
const q = query(collection(db, "reviews"), orderBy("createdAt", "desc"), limit(5));
const snap = await getDocs(q);
setReviews(snap.docs.map((d) => ({ id: d.id, text: d.data().text })));
```

`npm run dev`로 개발 서버를 켜고 http://localhost:3000/about 에서 한마디를 남겨요. 새 글이 목록 맨 위에 붙어요. 스크립트로 쓴 문서도 같은 목록에 보여요.

### 8. `firestore.rules`가 쓰기를 막는 장면

실습 3에서 만든 규칙은 `reviews`를 누구나 읽게 하고, `text`가 글자이면서 1자부터 100자까지일 때만 새로 쓰게 해요. 101자를 남기면 입력 칸 아래에 `PERMISSION_DENIED: false for 'create' @ L7`이 떠요. 스크립트로 보내도 같아요.

```
[FirebaseError: 7 PERMISSION_DENIED: 
false for 'create' @ L7] {
  code: 'permission-denied',
```

`@ L7`은 `firestore.rules`의 7번째 줄이에요. 그 줄에서 시작하는 `allow create`가 거짓이 됐어요.

규칙도 바꿔 봐요. `100`을 `5`로 고쳐 저장하면 에뮬레이터 터미널에 아래 두 줄이 뜨고, 그때부터 여섯 글자만 돼도 막혀요. 앞에서 쓴 한마디는 그대로 있어요. 확인한 뒤 `100`으로 되돌려 저장해요.

```
i  firestore: Change detected, updating rules...
✔  firestore: Rules updated.
```

### 9. 에뮬레이터 데이터 남기기

에뮬레이터는 끄면 데이터가 사라져요. 남기려면 켤 때 옵션을 붙여요.

```bash
npx firebase emulators:start --project demo-next-cafe --export-on-exit=./emulator-data
```

`Ctrl+C`로 끄면 `./emulator-data`에 써 둬요. 다음에는 그 폴더를 읽으면서 켜요.

```bash
npx firebase emulators:start --project demo-next-cafe --import=./emulator-data --export-on-exit
```

```
i  Automatically exporting data using --export-on-exit "./emulator-data" please wait for the export to finish...
✔  Export complete
```

`git status --short`에 `?? emulator-data/`가 보이면 `.gitignore`에 `emulator-data/`를 더해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install firebase` | 웹 SDK를 설치해요 |
| `npm install -D firebase-tools` | `firebase` 명령을 개발용으로 설치해요 |
| `java -version` | JDK가 25 이상인지 봐요 |
| `npx firebase emulators:start --project demo-next-cafe` | 콘솔 프로젝트 없이 에뮬레이터를 켜요 |
| `node scripts/hello-firestore.mjs "글"` | `reviews`에 문서 하나를 쓰고 모두 읽어요 |
| `npm run dev` | 다른 터미널에서 개발 서버를 켜요 |
| `--export-on-exit=./emulator-data` | 끌 때 에뮬레이터 데이터를 폴더에 써 둬요 |
| `--import=./emulator-data` | 켤 때 그 폴더를 읽어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `firebase-tools no longer supports Java version before 25` | JDK가 25보다 낮아요 | JDK 25 이상을 설치하고 새 터미널을 열어요 |
| 목록이 비어 있고 오류 글도 없어요, Console에 `Could not reach Cloud Firestore backend` | 에뮬레이터가 꺼져 있어요 | 에뮬레이터 터미널에 `All emulators ready!`가 있는지 봐요 |
| 스크립트가 `UNAVAILABLE … ECONNREFUSED 127.0.0.1:8080`만 찍고 끝나지 않아요 | 에뮬레이터가 꺼져 있어요 | Ctrl+C로 멈추고 에뮬레이터부터 켜요 |
| `PERMISSION_DENIED … false for 'create' @ L7` | 규칙의 조건을 넘었어요 | 글자 수와 필드 이름을 확인해요 |
| 101자를 남겼는데 그대로 저장돼요 | `firestore.rules` 없이 켜서 모두 허락하고 있어요. 나중에 만든 파일은 읽지 않아요 | 파일을 만들었는지 보고 에뮬레이터를 껐다 켜요. 앞에서 쓴 한마디는 사라져요 |
| `false for 'list' @ L6` | 테스트 모드 규칙의 날짜가 지났어요 | 날짜를 늘리지 말고 컬렉션마다 허락할 일을 적어요 |
| `Firestore has already been started and its settings can no longer be changed` | 첫 요청 뒤에 다른 주소로 다시 연결했어요 | 연결은 `client.ts` 한 곳에서만 해요 |
| 다시 켰더니 데이터가 없어요 | 에뮬레이터는 데이터를 메모리에만 둬요 | `--export-on-exit`와 `--import`를 붙여요 |

## 출처

| 내용 | 출처 | 읽은 날 |
| --- | --- | --- |
| Spark와 Blaze의 한도, Blaze에서만 쓰는 제품, $300 크레딧 | firebase.google.com/pricing | 2026-12-17 |
| Storage가 Blaze 요금제인 까닭, 402·403 오류, `PROJECT_ID.firebasestorage.app` | FAQs about changes to Cloud Storage for Firebase announced in September 2024 | 2026-12-17 |
| API 키는 코드에 넣어도 돼요, 데이터는 보안 규칙이 지켜요 | Learn about using and managing API keys (2026-12-14 갱신본) | 2026-12-16 |
| 에뮬레이터 기본 포트, Node.js와 JDK 요구 사항 | Install, configure and integrate Local Emulator Suite (2026-12-14 갱신본) | 2026-12-16 |
| 테스트 모드와 프로덕션 모드 설명 | Get started with Cloud Firestore | 2026-12-16 |
| 문서와 컬렉션, 저절로 생기는 컬렉션 | Cloud Firestore Data model | 2026-12-16 |
| `allow read, write: if true;`를 쓰지 말 것, 콘솔의 기본 규칙 | Avoid insecure rules | 2026-12-16 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  capture.sh       next-cafe 클론에서 태그를 바꿔 가며 명령, 에뮬레이터, 개발 서버를 실제로 돌리고 출력을 모아요
  shots.js         Playwright로 앱 화면과 Emulator UI를 찍어요
  collect.py       capture.sh의 출력을 정리해 tools/out/res.json과 tools/out/shots/를 만들어요
  variants/        함정 장면에만 쓰는 파일 (e_test_open, e_test_expired, e_twice)
  base.py          편집기, 터미널, 브라우저 창 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        33장의 내용
  out/pending_shots.json   아직 못 찍은 콘솔 화면 목록
firebase-intro-slides.html   배포용 HTML
firebase-intro-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 next-cafe 태그 `f117`의 파일 그대로예요. 1장의 화면과 `git status`는 태그 `f112`예요.
- 출력은 `capture.sh`가 Node.js 26.14.0, Next.js 16.5.1, firebase 13.5.1(로그에는 `Firestore (13.5.0)`로 찍혀요), firebase-tools 16.0.0, OpenJDK 25.0.5.1로 받았어요. Java 21 오류 장면만 OpenJDK 21.0.13.1로 `JAVA_HOME`을 바꿔 받았어요.
- 개발 서버는 다른 작업과 겹치지 않게 3117번 포트에서 켰고, 슬라이드와 README에는 수업 포트 3000으로 바꿔 적었어요. 에뮬레이터는 기본 포트(Firestore 8080, Auth 9099, UI 4000) 그대로예요.
- 에뮬레이터 출력에서 강의 준비 컴퓨터에서만 나온 줄은 뺐어요. 공지 문구를 받아 오지 못했다는 줄(`Unable to fetch the CLI MOTD`), IPv6(`::1`) 포트 경고, 같은 데모 ID로 다른 에뮬레이터가 떠 있다는 경고예요. 슬라이드의 에뮬레이터 표는 글꼴 때문에 테두리 선을 뺐고, README에는 그대로 옮겼어요.
- 경로 `/home/claude/w/r117`은 `~/next-cafe`로 바꿔 적었어요. 문서 ID와 시각은 실행할 때마다 달라요.
- 함정 장면은 `tools/variants`의 파일을 클론 위에 잠깐 덮어 받았어요. 테스트 모드 규칙 두 개는 콘솔의 테스트 모드 규칙과 같은 모양(`request.time < timestamp.date(…)`)으로 쓴 것이고 날짜만 2027-01-16과 2026-12-01로 정했어요. 콘솔이 실제로 넣는 날짜와 주석은 확인하지 못했어요. 다른 주소로 다시 연결하는 장면은 `hello-twice.mjs`로 받았어요. 같은 주소로 다시 연결하면 SDK가 그냥 넘어간다는 것은 firebase 13.5.1의 소스와 실행 결과로 확인했어요.
- 에뮬레이터가 꺼진 장면의 Console에서는 오류 줄만 옮겼고, 강의 준비 컴퓨터의 네트워크 때문에 사진 한 장을 못 받은 `ERR_TUNNEL_CONNECTION_FAILED` 줄은 뺐어요.
- `.env.local`은 throwaway 값이라도 Firebase 줄(`NEXT_PUBLIC_FIREBASE_…`)만 옮겼고, 2강용 서버 키 줄은 넣지 않았어요.
- 콘솔 화면 세 장(11~13쪽)은 Google 계정이 있어야 해서 회색 점선 칸으로 두었어요. 찍을 화면과 메뉴는 `tools/out/pending_shots.json`에 있어요. `tools/out/shots/`에 같은 이름으로 넣고 `gen.py`를 다시 실행하면 칸 대신 그림이 들어가요.
- Firebase 문서의 설치 안내에는 JDK 11 이상이라고 적혀 있지만(2026-12-14 갱신본), firebase-tools 16.0.0은 25 미만에서 멈춰요. 23쪽은 실제 오류를 따랐어요.
- `demo-`로 시작하는 프로젝트 ID 설명은 문서 대신 CLI가 찍는 `Detected demo project ID` 줄을 따랐어요.

다시 만들기(이 챕터 폴더에서):

```bash
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules
bash tools/capture.sh                          # 클론 /home/claude/w/r117에서 출력과 화면을 받아요 (끝나면 f117로 돌아가요)
python3 tools/collect.py /tmp/fb/cap117 /home/claude/w/r117   # tools/out/res.json과 shots
python3 tools/gen.py slides                    # slides/*.html, deck.json, pending_shots.json
node ../tools/build_player.js slides firebase-intro-slides.html
node ../tools/export.js slides firebase-intro-slides.pdf
node ../tools/check.js slides /tmp/review117/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-intro-slides.html /tmp/review117/played
```

`capture.sh`를 돌리기 전에 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 하고, 8080·9099·4000·3117번 포트가 비어 있어야 해요. 다 받은 뒤에는 개발 서버와 에뮬레이터를 꺼요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Supabase 4강 · 파일 저장소 (Storage)](../116-supabase-storage) · [커리큘럼](../README.md) · [다음: Firebase 2강 · Firestore 데이터베이스 →](../118-firebase-firestore)

<!-- /curriculum:nav -->
