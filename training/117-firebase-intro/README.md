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

- Next.js 19강 끝 모양의 `~/next-cafe`에서 시작해요. Supabase를 붙인 폴더가 있거나 앞 강의 파일이 없으면 실습 0에서 [시작 파일](./start/)로 새로 만들어요.
- JDK 25 이상이 있어야 해요. 에뮬레이터는 Java로 돌아요. 설치는 실습 0에서 해요.
- React 13강의 `~/cafe-server`에서 `uv run python -m http.server 8000`을 켜 둬요. 메뉴 화면의 공지를 여기서 받아요.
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

```mermaid
flowchart LR
    B["브라우저<br/>next-cafe 화면<br/>웹 SDK firebase"]
    N["Next 서버<br/>Admin SDK<br/>firebase-admin"]
    subgraph P["Firebase 프로젝트"]
        A["Authentication<br/>가입과 로그인 · 3강"]
        R["보안 규칙<br/>firestore.rules"]:::hot --> F[("Firestore<br/>컬렉션과 문서<br/>1강~4강")]
        O["이름만 봐요<br/>Storage, Hosting,<br/>App Hosting, Functions"]:::off
    end
    B --> A
    B -->|"addDoc, getDocs …"| R
    B ~~~ O
    N -->|"규칙을 건너뛰어요 · 2강"| F
```

- Firebase 콘솔에서 프로젝트를 하나 만들면 그 안에 여러 제품이 같이 있어요. 이 과정은 Firestore와 Authentication만 써요.
- Supabase 2강에서는 Next 서버가 `pg`로 표를 읽고, 브라우저는 표에 닿지 못하게 막았어요. Firestore는 브라우저의 웹 SDK가 바로 문서를 읽고 써요. 그 대신 `firestore.rules`가 요청마다 허락할지 정해요. 규칙에 적지 않은 일은 모두 막혀요.
- `firebaseConfig`(apiKey, authDomain, projectId, appId)는 비밀이 아니에요. 어느 프로젝트로 가는지 알려 주는 값이라 `NEXT_PUBLIC_`을 붙여 브라우저에 보내요. 2강의 `FIREBASE_PRIVATE_KEY`는 규칙을 건너뛰는 진짜 비밀이라 서버에만 둬요.
- Firestore는 컬렉션 안에 문서를 둬요. 컬렉션은 첫 문서를 쓸 때 저절로 생기고, `addDoc`은 20글자 자동 ID를 만들어요. 시각은 `serverTimestamp()`로 Firestore가 적게 해요.
- 연습은 에뮬레이터로 해요. 프로젝트 ID를 `demo-`로 시작하게 주면 콘솔 프로젝트 없이 켜지고, 에뮬레이터 밖의 진짜 서비스에는 닿지 않아요.

Supabase의 표와 Firestore의 문서를 견준 표는 슬라이드 19쪽과 20쪽에 있어요.

Spark와 Blaze ([firebase.google.com/pricing](https://firebase.google.com/pricing), 2026-12-22에 읽은 값)

| 항목 | Spark | Blaze |
| --- | --- | --- |
| 가격 | 무료 | 쓴 만큼 나중에 청구, 카드 등록 |
| Firestore 저장 | 1 GiB | Spark만큼은 무료, 넘으면 요금 |
| 문서 쓰기 · 읽기 · 지우기 | 하루 20,000 · 50,000 · 20,000번 | 같은 무료량이 들어 있어요 |
| 내보내는 데이터 | 월 10 GiB | 같은 무료량이 들어 있어요 |
| Authentication | 월 사용자 50,000명 (전화번호 로그인은 안 돼요) | 같은 무료량이 들어 있어요 |
| Hosting | 저장 10 GB, 하루 360 MB 전송 | 같은 무료량이 들어 있어요 |
| Storage · Functions · App Hosting | 쓸 수 없어요 | 쓸 수 있어요 |

Storage는 2024년 9월에 발표된 변경으로 이제 Blaze 요금제가 있어야 해요. Firebase 문서에 "Cloud Storage for Firebase (even default buckets) now requires projects to be on the pay-as-you-go Blaze pricing plan."이라고 적혀 있어요. Spark 프로젝트는 버킷에 접근할 수 없고 버킷 API가 402나 403 오류를 돌려줘요. 그래서 이 과정은 카드를 등록하지 않고, 메뉴 사진은 `public/images`에 둬요(4강). 요금과 한도는 바뀔 수 있으니 수업 전에 한 번 더 확인해요.

## 실습

### 0. 시작 폴더와 JDK 준비하기

Supabase 1강~4강을 따라 했다면 `~/next-cafe`에 Supabase가 붙어 있어요. 그 폴더는 이름을 바꿔 남겨 두고 새로 만들어요. `create-next-app`이 묻는 말에는 추천 기본값을 골라요.

```bash
cd ~
mv next-cafe next-cafe-supabase
npx create-next-app@latest next-cafe
```

[시작 파일](./start/)을 받아 `unzip -o ~/Downloads/117-firebase-intro-start.zip -d ~/next-cafe`로 덮어써요. `.gitignore`처럼 점으로 시작하는 파일은 Finder에 안 보여서 명령으로 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요. 이 파일은 Next.js 19강 끝 모양이에요. 메뉴 사진은 들어 있지 않아서 앞 폴더에서 가져와요.

```bash
cd ~/next-cafe
cp -r ../next-cafe-supabase/public/images public/
cp .env.example .env.local
npm install zod zustand @tanstack/react-query @tanstack/react-query-devtools
git add .
git commit -m "feat: Next.js 19강 끝 모양에서 시작하기"
```

앞 폴더가 없으면 `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`, `new.jpg`라는 이름으로 넣어요. `npm run dev`를 켜서 메뉴, 장바구니, 주문 현황, 가게 소개, 관리 화면이 열리는지 봐요.

JDK는 아래 명령으로 설치해요. 도중에 컴퓨터 암호를 물을 수 있어요.

| 컴퓨터 | 명령 |
| --- | --- |
| macOS | `brew install --cask temurin@25` |
| Windows | `winget install --id EclipseAdoptium.Temurin.25.JDK -e` |

터미널을 새로 열고 `java -version`을 쳐요. 첫 줄이 `openjdk version "25.0.5.1"`처럼 25 이상이면 돼요. 더 낮으면 에뮬레이터가 켜지지 않아요.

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

`npm ls firebase firebase-tools`를 치면 설치한 버전이 나와요. 이 강의의 출력은 firebase 13.5.1, firebase-tools 16.0.0으로 받았어요.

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
npx firebase emulators:start --project demo-next-cafe
```

```
i  emulators: Detected demo project ID "demo-next-cafe", emulated services will use a demo configuration and attempts to access non-emulated services for this project will fail.
✔  All emulators ready! It is now safe to connect your app.
i  View Emulator UI at http://127.0.0.1:4000/
```

중요한 세 줄만 옮겼어요. Authentication은 9099번, Firestore는 8080번 포트에서 떠요.

이 터미널은 켜 둔 채로 두고, 다른 명령은 새 터미널에서 쳐요. 에뮬레이터가 남기는 파일은 커밋하지 않게 `.gitignore` 끝에 더해요.

```
# firebase
firebase-debug.log
firestore-debug.log
ui-debug.log
.firebase/
```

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

1. Google 계정으로 [console.firebase.google.com](https://console.firebase.google.com/)에 로그인해 새 프로젝트를 만들고 이름을 `next-cafe`로 적어요. 중간에 묻는 Gemini in Firebase와 Google Analytics는 선택 사항이라 켜지 않아도 돼요. 마지막에 Create project를 눌러요. 요금제는 Spark 그대로 둬요.
2. 프로젝트 첫 화면의 Web 아이콘을 누르고, 앱 닉네임을 적고, Register app을 누르면 `firebaseConfig`가 나와요. apiKey, authDomain, projectId, appId 넷을 `.env.local`에 옮겨요. 이 값은 Settings > General 탭의 Your apps에서 다시 볼 수 있어요.
3. 왼쪽 메뉴의 Databases & Storage > Firestore에서 Create database를 눌러요. 에디션을 물으면 Standard edition, 위치는 서울(`asia-northeast3`), 규칙 모드는 프로덕션 모드(Production mode)를 고르고 Create를 눌러요. 위치는 만든 뒤에 바꿀 수 없어요. 테스트 모드는 누구나 읽고 덮어쓰는 규칙으로 시작해요.

순서와 영문 이름은 [웹 앱에 Firebase 추가](https://firebase.google.com/docs/web/setup), [Firestore 빠른 시작](https://firebase.google.com/docs/firestore/quickstart) 문서를 2026-12-23에 보고 적었어요. Databases & Storage는 [한국어 요금 문서](https://firebase.google.com/docs/firestore/pricing?hl=ko)에 데이터베이스 및 스토리지로 적혀 있어요. 메뉴가 한국어라 찾기 어려우면 문서가 쓰는 주소 `https://console.firebase.google.com/project/_/firestore`로 바로 열어요.

수업에서는 에뮬레이터용 값을 `.env.local` 끝에 넣어요. 데모 프로젝트라 apiKey와 appId는 아무 글자나 돼요. `.env.example`에는 같은 이름을 값 없이 적어 둬요.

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

`components/Reviews.tsx`를 새로 만들어요. 읽기와 쓰기를 맡는 부분이에요. import, state, 화면까지 있는 전체 코드는 [Reviews.tsx](../118-firebase-firestore/start/components/Reviews.tsx)에 있어요. 그대로 옮겨요.

```tsx
async function load() {
  const q = query(collection(db, "reviews"), orderBy("createdAt", "desc"), limit(5));
  const snap = await getDocs(q);
  setReviews(snap.docs.map((d) => ({ id: d.id, text: d.data().text })));
}

useEffect(() => {
  load().catch((e) => setError(e.message));
}, []);

async function submit(e: React.FormEvent) {
  e.preventDefault();
  setError("");
  try {
    await addDoc(collection(db, "reviews"), {
      text,
      createdAt: serverTimestamp(),
    });
    setText("");
    await load();
  } catch (err) {
    setError((err as Error).message);
  }
}
```

- `load`는 `createdAt`이 최근인 것부터 다섯 개를 한 번 읽어요.
- `submit`은 `addDoc`으로 문서를 더하고 목록을 다시 읽어요. 규칙에 막히면 오류 글을 입력 칸 아래에 보여 줘요.

`app/about/page.tsx`에는 두 줄을 더해요. 한 줄은 맨 위 import이고, 한 줄은 `</main>` 바로 앞이에요.

```tsx
import Reviews from "@/components/Reviews";
```

```tsx
      <Reviews />
```

`npm run dev`로 개발 서버를 켜고 http://localhost:3000/about 에서 한마디를 남겨요. 새 글이 목록 맨 위에 붙어요. 스크립트로 쓴 문서도 같은 목록에 보여요.

### 8. `firestore.rules`가 쓰기를 막는 장면

실습 3에서 만든 규칙은 `reviews`를 누구나 읽게 하고, `text`가 글자이면서 1자부터 100자까지일 때만 새로 쓰게 해요. 101자를 남기면 입력 칸 아래에 `PERMISSION_DENIED: false for 'create' @ L7`이 떠요. 스크립트로 보내도 같아요. `@ L7`은 `firestore.rules`의 7번째 줄이에요. 그 줄에서 시작하는 `allow create`가 거짓이 됐어요.

규칙도 바꿔 봐요. `100`을 `5`로 고쳐 저장하면 에뮬레이터 터미널에 아래 두 줄이 뜨고, 그때부터 여섯 글자만 돼도 막혀요. 앞에서 쓴 한마디는 그대로 있어요. 확인한 뒤 `100`으로 되돌려 저장해요.

```
i  firestore: Change detected, updating rules...
✔  firestore: Rules updated.
```

이 규칙은 `text`만 봐요. 다른 필드를 덧붙이거나 `createdAt`에 엉뚱한 시각을 넣어도 통과해요. 실제로 쓸 서비스라면 `allow create: if` 뒤에 두 조건을 더해요. 연습 앱에서는 넣지 않고 넘어가요.

```
request.resource.data.keys().hasOnly(['text', 'createdAt'])
&& request.resource.data.createdAt == request.time
```

### 9. 에뮬레이터 데이터 남기기

에뮬레이터는 끄면 데이터가 사라져요. 남기려면 켤 때 옵션을 붙여요.

```bash
npx firebase emulators:start --project demo-next-cafe --export-on-exit=./emulator-data
```

`Ctrl+C`로 끄면 `./emulator-data`에 써 두고 `✔  Export complete`를 찍어요. 다음에는 그 폴더를 읽으면서 켜요.

```bash
npx firebase emulators:start --project demo-next-cafe --import=./emulator-data --export-on-exit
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
| `firebase-tools no longer supports Java version before 25` | JDK가 25보다 낮아요 | 실습 0의 명령으로 JDK 25를 설치하고 새 터미널을 열어요 |
| 목록이 비어 있고 오류 글도 없어요, Console에 `Could not reach Cloud Firestore backend` | 에뮬레이터가 꺼져 있어요 | 에뮬레이터 터미널에 `All emulators ready!`가 있는지 봐요 |
| 스크립트가 `UNAVAILABLE … ECONNREFUSED 127.0.0.1:8080`만 찍고 끝나지 않아요 | 에뮬레이터가 꺼져 있어요 | Ctrl+C로 멈추고 에뮬레이터부터 켜요 |
| `PERMISSION_DENIED … false for 'create' @ L7` | 규칙의 조건을 넘었어요 | 글자 수와 필드 이름을 확인해요 |
| 101자를 남겼는데 그대로 저장돼요 | `firestore.rules` 없이 켜서 모두 허락하고 있어요. 나중에 만든 파일은 읽지 않아요 | 파일을 만들었는지 보고 에뮬레이터를 껐다 켜요. 앞에서 쓴 한마디는 사라져요 |
| `false for 'list' @ L6` | 테스트 모드 규칙의 날짜가 지났어요 | 날짜를 늘리지 말고 컬렉션마다 허락할 일을 적어요 |
| `Firestore has already been started and its settings can no longer be changed` | 첫 요청 뒤에 다른 주소로 다시 연결했어요 | 연결은 `client.ts` 한 곳에서만 해요 |
| 다시 켰더니 데이터가 없어요 | 에뮬레이터는 데이터를 메모리에만 둬요 | `--export-on-exit`와 `--import`를 붙여요 |

## 강사용

출처와 확인한 날, 파일 구조, 덱을 다시 만드는 법은 [tools/README.md](./tools/README.md)에 있어요.

---

<!-- curriculum:nav -->

[← 이전: Supabase 4강 · 파일 저장소 (Storage)](../116-supabase-storage) · [커리큘럼](../README.md) · [다음: Firebase 2강 · Firestore 데이터베이스 →](../118-firebase-firestore)

<!-- /curriculum:nav -->
