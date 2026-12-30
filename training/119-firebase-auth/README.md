# Firebase 3강 · 로그인 (Auth)

> 2강까지 `/cart`는 이름 칸 하나로 주문을 받아서, 두 사람이 둘 다 민수라고 적으면 누구 주문인지 가릴 수 없어요. 주문 현황 `/orders`는 아무나 열 수 있어서 남의 주문도 다 보여요. 이번에는 Firebase Authentication으로 이메일 가입과 로그인을 붙이고, 주문을 Firestore의 `orders` 컬렉션으로 옮겨요. 로그인은 브라우저의 웹 SDK가 하고, 서버는 세션 쿠키로 누가 왔는지 확인해요. `/my-orders`는 브라우저가 웹 SDK로 읽는데, 보안 규칙이 로그인한 사람의 주문만 허락해요. Supabase 3강에서 Supabase로 만든 기능을 Firebase로 다시 만들고 둘을 비교해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/119-firebase-auth/firebase-auth-slides.html) · [PDF 받기](https://axroadmap.com/decks/119-firebase-auth/firebase-auth-slides.pdf) | [Firebase 2강 · Firestore 데이터베이스](../118-firebase-firestore) | [Firebase 4강 · 실시간 주문 현황 만들기](../120-firebase-realtime) |

<!-- /curriculum:top -->

## 학습 목표

- Firebase 콘솔의 Sign-in method에서 이메일/비밀번호와 Google을 켜는 자리를 알고, 연습은 Auth 에뮬레이터(9099)로 할 수 있어요.
- 브라우저의 `getAuth`와 서버의 `adminAuth`를 각각 만들고, `connectAuthEmulator`와 `FIREBASE_AUTH_EMULATOR_HOST`로 둘 다 에뮬레이터에 붙일 수 있어요.
- `signInWithEmailAndPassword`, `createUserWithEmailAndPassword`, `signInWithPopup`이 끝나면 ID 토큰을 `/api/session`에 보내고, 서버가 `createSessionCookie`로 `__session` 쿠키를 만드는 흐름을 설명할 수 있어요.
- 서버 코드가 `getUser()`의 `verifySessionCookie(value, true)` 하나로 사람을 확인하고, 주문의 `userId`를 폼이 아니라 세션에서 꺼내는 까닭을 말할 수 있어요.
- `orders` 규칙의 `request.auth.uid == resource.data.userId`와 쿼리의 `where("userId", "==", user.uid)`를 짝지어 쓰고, `where`를 빼면 `permission-denied`가 나는 까닭을 설명할 수 있어요.
- Supabase 3강의 `getClaims`와 서버 쪽 `where user_id = $1`, 3강의 세션 쿠키와 보안 규칙을 나란히 놓고 비교할 수 있어요.

## 시작하기 전에

- 2강의 끝 상태를 써요. `~/next-cafe`에 웹 SDK(`firebase`), Admin SDK(`firebase-admin`), `lib/firebase/client.ts`, `lib/firebase/admin.ts`, `menus` 컬렉션, `firestore.rules`, `firebase.json`이 있어요. 주문은 아직 `data/orders.json`에 있어요.
- 2강 폴더가 없으면 [1강 실습 0](../117-firebase-intro)처럼 새 앱을 만들고, 그 강의의 시작 파일 대신 이 강의의 [시작 파일](./start/)을 받아 `unzip -o ~/Downloads/119-firebase-auth-start.zip -d ~/next-cafe`로 덮어써요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요. 그다음 1강 실습 2와 2강 실습 2의 설치를 하고, 1강 실습 5의 `.env.local` 다섯 줄을 넣고, `node scripts/make-demo-key.mjs`로 연습용 키를 만들어요.
- 이번 강의를 마친 모양은 [완성 파일](../120-firebase-realtime/start/)에 있어요. 실습에는 새로 배우는 줄만 싣고, 파일 이름에 전체 코드 링크를 달았어요. 새 파일은 링크를 열어 통째로 옮기고, 있던 파일은 달라진 줄만 고쳐요.
- 새로 설치할 패키지는 없어요. 로그인은 이미 설치한 `firebase`의 `firebase/auth`, 서버 쪽은 `firebase-admin`의 `firebase-admin/auth`를 써요.
- Firebase Emulator Suite를 1강, 2강처럼 써요. 끄면 메뉴와 계정, 주문이 모두 사라지니 실습이 끝날 때까지 켜 둬요. 새로 켰으면 `scripts/seed-menus.mjs`로 메뉴를 다시 넣고, 계정도 다시 가입해요.
- Next.js 11강의 Server Action, Next.js 12강의 useActionState, Next.js 14강의 `/api/orders`와 Route Handler, Supabase 3강의 `proxy.ts`와 내 주문을 배운 것으로 써요.
- 예시 계정은 `a@example.com`과 `b@example.com`이에요. 비밀번호는 6자 이상 아무 값이나 넣어요.
- 다루지 않아요: 이메일 인증 메일, 비밀번호 재설정, 관리자 권한과 커스텀 클레임(4강), App Check, 실시간 주문 현황(4강).
- `/admin`, `/admin/orders`, 주문 상태를 바꾸고 지우는 API는 이번 강의가 끝나도 누구나 쓸 수 있어요. 관리자 확인은 4강에서 넣어요. 그 전에는 배포하지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 이름 칸 하나로 받은 주문(둘 다 민수), 로그인 흐름 큰 그림(웹 SDK, Next 서버, Firebase Auth), 로그인 상태가 두 곳(IndexedDB와 `__session` 쿠키) |
| 2 · 가장 작은 예제 | 6~12 | 콘솔 Sign-in method와 Auth 에뮬레이터, `client.ts`·`admin.ts`·`.env.example`, `LoginForm`의 세 버튼, `finish`와 `/api/session`, `lib/auth.ts`의 `getUser`, `proxy.ts`, a로 가입하고 에뮬레이터 UI에서 보기 |
| 3 · 하나씩 보기 | 13~20 | `__session` 쿠키와 claims, `AuthNav`와 로그아웃, 주문 폼에서 이름 칸 지우기, `placeOrder`의 `getUser`, `data/orders.ts`와 Firestore의 1번 주문, `orders` 규칙, `MyOrders`의 쿼리, a와 b로 확인 |
| 4 · Supabase 3강과 비교 | 21~22 | Supabase와 Firebase 한 표, Firestore 규칙과 RLS 정책 |
| 5 · 오류와 함정 | 23~27 | `where`를 빼면 `permission-denied`, uid를 폼으로 받으면 남의 이름으로 주문, `POST /api/orders`도 쿠키 확인, `document.cookie`는 빈 글자, 에뮬레이터와 클라우드의 오류 코드 차이 |
| 6 · 실제 상황 | 28~30 | 구글 로그인 준비(콘솔, 승인된 도메인), `revokeRefreshTokens`로 세션 끊기, 쿠키만 사라졌을 때 |
| 정리 | 31~33 | 막힐 때 보는 표, 오늘 배운 것, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant B as 브라우저<br/>웹 SDK firebase/auth
    participant N as Next 서버<br/>Admin SDK
    participant F as Firebase Auth
    B->>F: ① signInWithEmailAndPassword
    F-->>B: ② ID 토큰
    B->>N: ③ POST /api/session { idToken }
    N->>F: ④ createSessionCookie
    N-->>B: ⑤ Set-Cookie: __session (httpOnly, 5일)
    Note over B,N: ⑥ 다음 요청부터 쿠키가 따라가요<br/>verifySessionCookie(…, true)로 uid 확인
```

로그인한 뒤 주문을 읽는 길과 넣는 길은 달라요.

```mermaid
flowchart LR
    B["브라우저"] -->|"웹 SDK<br/>로그인 정보 실어 보냄"| R["보안 규칙"]:::hot
    R -->|"내 주문 읽기"| O[("Firestore<br/>orders")]
    B -->|"폼"| S["Server Action<br/>getUser()"] --> A["Admin SDK"]
    A -->|"주문 넣기<br/>규칙을 거치지 않아요"| O
```

- 로그인 상태는 두 곳에 있어요. 하나는 웹 SDK가 브라우저 IndexedDB에 저장한 로그인이에요. Firestore에 갈 때 쓰고, 토큰을 스스로 새로 고쳐요. 다른 하나는 우리 서버가 내려 준 `__session` 쿠키예요. 서버 코드가 쓰고, 5일 뒤 끝나요. 로그아웃할 때는 둘 다 지워요.
- 비밀번호는 브라우저와 Firebase Auth 사이에서만 오가요. 우리 서버는 ID 토큰만 받아요.
- 쿠키 이름 `__session`은 Firebase Hosting이 지우지 않고 넘겨 주는 이름이라 많이 써요.

Supabase 3강과 다른 점은 세 가지예요. 나란히 놓은 표는 21쪽에 있어요.

- 내 주문을 읽는 곳: Supabase 3강은 서버가 `where user_id = $1`로 읽었어요. 여기서는 브라우저가 읽고 보안 규칙이 남의 것을 막아요.
- `proxy.ts`가 하는 일: Supabase 3강은 요청마다 세션을 새로 고쳤어요. 여기서는 쿠키가 있는지만 봐요.
- 관리자 확인: Supabase 3강은 `ADMIN_USER_ID`로 `/admin`을 바로 막았어요. Firebase는 4강에서 계정에 `admin` 표시를 달아 막아요.

## 실습

### 1. 2강의 주문이 누구 것인지 보기

먼저 2강에서 바꾼 파일을 커밋해 둬요.

```bash
cd ~/next-cafe
git add .
git commit -m "feat: 메뉴를 Firestore로 옮기기"
```

한 터미널에서 에뮬레이터를 켜요.

```bash
npx firebase emulators:start --project demo-next-cafe
```

다른 터미널에서 메뉴를 넣고 앱을 켜요.

```bash
node --env-file=.env.local scripts/seed-menus.mjs
npm run dev
```

두 브라우저로 각자 주문하면서 이름에 둘 다 민수를 적어요. `/orders`를 열면 1번도 민수, 2번도 민수예요. 이 페이지는 아무나 열 수 있어요. 이번에 `/orders`를 지우고 `/my-orders`를 만들어요.

### 2. 로그인 방법 켜기와 에뮬레이터

클라우드 프로젝트라면 Firebase 콘솔의 Security > Authentication에서 Sign-in method 탭을 열고, Email/password와 Google을 각각 켜고 Save를 눌러요. 메뉴 이름은 2026-12-23에 [공식 문서](https://firebase.google.com/docs/auth/web/password-auth)로 확인했어요. 메뉴가 한국어라 찾기 어려우면 문서가 쓰는 주소 `https://console.firebase.google.com/project/_/authentication/providers`로 바로 열어요. 연습은 에뮬레이터로 해요. `firebase.json`의 `emulators`에는 1강부터 `auth` 9099번이 있어서, 실습 1에서 켠 터미널의 표에 Authentication `127.0.0.1:9099` 줄이 이미 있어요. 에뮬레이터는 콘솔 설정 없이 이메일 가입을 바로 받아요.

### 3. 브라우저와 서버에 Auth 만들기

`lib/firebase/client.ts`에 세 줄을 더해요. `import` 한 줄, `export const db` 아래의 `auth` 한 줄, `if` 안의 `connectAuthEmulator` 한 줄이에요.

```ts
import { getAuth, connectAuthEmulator } from "firebase/auth";

export const auth = getAuth(app);

// 에뮬레이터로 연습할 때만 켜요. 한 번만 연결해야 해요.
const g = globalThis as { __emulatorConnected?: boolean };
if (process.env.NEXT_PUBLIC_FIREBASE_EMULATOR === "1" && !g.__emulatorConnected) {
  connectFirestoreEmulator(db, "127.0.0.1", 8080);
  connectAuthEmulator(auth, "http://127.0.0.1:9099", { disableWarnings: true });
  g.__emulatorConnected = true;
}
```

`connectAuthEmulator`의 주소는 `http://`까지 써요. `disableWarnings`는 에뮬레이터를 쓴다는 띠를 화면에 띄우지 않는 옵션이에요.

`lib/firebase/admin.ts`에는 맨 위에 `import` 한 줄, 맨 끝에 `adminAuth` 한 줄을 더해요.

```ts
import { getAuth } from "firebase-admin/auth";

export const adminAuth = getAuth(app);
```

`.env.local`에 한 줄을 더하고, `.env.example`에는 이름만 `FIREBASE_AUTH_EMULATOR_HOST=`로 적어요.

```
FIREBASE_AUTH_EMULATOR_HOST=127.0.0.1:9099
```

이 값이 있으면 Admin SDK가 Auth 에뮬레이터로 가요. 에뮬레이터는 서명 없는 토큰을 만들기 때문에, Firebase 문서는 이 값을 배포 환경에 두지 말라고 적어요. `.env.local`을 고친 뒤에는 `npm run dev`를 껐다 켜요.

### 4. 로그인 화면과 세션 쿠키

새 파일 두 개를 만들어요. [app/login/page.tsx](../120-firebase-realtime/start/app/login/page.tsx)는 제목과 폼만 보여 주는 15줄짜리 페이지이고, [components/LoginForm.tsx](../120-firebase-realtime/start/components/LoginForm.tsx)는 입력 칸 두 개와 버튼 세 개가 있는 클라이언트 컴포넌트예요. 버튼 셋은 부르는 함수만 다르고, 모두 같은 `finish`로 끝나요.

```tsx
// 로그인이 끝나면 ID 토큰을 서버에 보내 세션 쿠키를 받아요
async function finish(user: User) {
  const idToken = await user.getIdToken();
  const res = await fetch("/api/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ idToken }),
  });
  if (!res.ok) {
    throw new Error("세션을 만들지 못했어요");
  }
  router.push("/my-orders");
  router.refresh();
}
```

로그인 버튼은 `signInWithEmailAndPassword`, 가입하기는 `createUserWithEmailAndPassword`, 구글로 로그인은 `signInWithPopup`을 `run`에 넘겨요. `run`은 실패했을 때 오류 코드를 `MESSAGES` 표에서 찾아 한국어로 보여 줘요. Firebase 문서에 따르면 가입에 성공하면 그 사람으로 바로 로그인돼요. 그래서 가입하기도 `finish`를 그대로 써요.

ID 토큰을 받는 쪽은 [app/api/session/route.ts](../120-firebase-realtime/start/app/api/session/route.ts)예요. `POST`가 세션 쿠키를 만들고 `DELETE`가 지워요. 맨 위에서 가져오는 `lib/auth.ts`는 실습 5에서 만들어요. 그때까지는 편집기에 빨간 줄이 보여요.

```ts
const session = await adminAuth.createSessionCookie(body.idToken, {
  expiresIn: FIVE_DAYS * 1000,
});
(await cookies()).set(SESSION_COOKIE, session, {
  maxAge: FIVE_DAYS,
  httpOnly: true,
  secure: true,
  sameSite: "lax",
  path: "/",
});
```

- `expiresIn`은 밀리초, 쿠키의 `maxAge`는 초예요. 둘 다 5일이에요. Firebase 문서에 따르면 세션 쿠키 기간은 5분부터 2주까지 정할 수 있어요.
- `httpOnly`라서 페이지의 자바스크립트는 이 쿠키를 읽지 못해요(5파트).
- `sameSite`와 `path`는 문서 예제에 없는 값을 더한 거예요. 거꾸로 문서에 있는 CSRF 토큰 확인과 5분 안에 로그인했는지 보는 `auth_time` 확인은 뺐어요. 실제 서비스에는 둘 다 넣는 편이 좋아요.

### 5. `getUser`와 `proxy.ts`

`lib/auth.ts`는 쿠키에 든 세션으로 누구인지 알아내는 함수예요.

```ts
import "server-only";
import { cookies } from "next/headers";
import { adminAuth } from "@/lib/firebase/admin";

export const SESSION_COOKIE = "__session";

export type SessionUser = { uid: string; name: string };

// 쿠키에 든 세션을 Firebase에 확인해요. 없거나 가짜면 null이에요.
export async function getUser(): Promise<SessionUser | null> {
  const value = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!value) {
    return null;
  }
  try {
    const decoded = await adminAuth.verifySessionCookie(value, true);
    return { uid: decoded.uid, name: decoded.name ?? decoded.email ?? "손님" };
  } catch {
    return null;
  }
}
```

두 번째 인자 `true`는 끊긴 세션인지도 확인하라는 뜻이에요. Firebase 문서에 따르면 요청이 한 번 더 들어가지만, `revokeRefreshTokens`로 끊은 세션과 지우거나 막은 계정을 바로 알아봐요(6파트).

`proxy.ts`는 Supabase 3강처럼 프로젝트 맨 위에 둬요.

```ts
import { NextResponse, type NextRequest } from "next/server";

// 세션 쿠키가 없으면 로그인 화면으로 보내요. 진짜인지는 서버에서 다시 확인해요.
export function proxy(request: NextRequest) {
  if (!request.cookies.has("__session")) {
    return NextResponse.redirect(new URL("/login", request.url));
  }
}

export const config = {
  matcher: ["/my-orders"],
};
```

```bash
curl -sI localhost:3000/my-orders
```

```
HTTP/1.1 307 Temporary Redirect
location: /login
```

### 6. a로 가입하기

`/login`에서 `a@example.com`과 6자 이상 비밀번호를 넣고 가입하기를 눌러요. 주소가 `/my-orders`로 바뀌면 성공이에요. 그 페이지는 실습 9에서 만들어서 지금은 404 화면이 나와요. 그때 브라우저가 보낸 요청이에요.

```
POST :9099 … /v1/accounts:signUp 200
POST :9099 … /v1/accounts:lookup 200
POST /api/session 200
```

에뮬레이터 UI(`http://127.0.0.1:4000/auth`)의 Authentication 탭에서 a의 User UID를 볼 수 있어요. 이 값이 곧 주문의 `userId`에 들어가요. DevTools의 Application › Cookies에는 `__session` 쿠키가 생겼고, HttpOnly와 Secure 칸이 켜져 있고, SameSite는 `Lax`, Path는 `/`예요.

쿠키를 풀어 보면 `user_id`, `email`, `sign_in_provider: "password"`가 있고, `exp`에서 `iat`를 빼면 432000초(5일)예요. 에뮬레이터 쿠키는 `alg`가 `none`이에요. 클라우드 프로젝트의 쿠키에는 서명이 붙고 `verifySessionCookie`가 그 서명을 확인해요.

### 7. 위쪽 메뉴와 로그아웃

새 파일 [components/AuthNav.tsx](../120-firebase-realtime/start/components/AuthNav.tsx)는 `onAuthStateChanged`로 로그인 상태를 지켜보다가, 로그인했으면 로그아웃 버튼을, 아니면 로그인 링크를 보여 줘요. 로그아웃은 두 곳을 다 지워요.

```tsx
async function logout() {
  await signOut(auth);
  await fetch("/api/session", { method: "DELETE" });
  router.push("/");
  router.refresh();
}
```

[app/layout.tsx](../120-firebase-realtime/start/app/layout.tsx)에서는 `import AuthNav from "@/components/AuthNav";`를 더하고, 위쪽 메뉴의 주문 현황 링크를 내 주문으로 바꾸고, `CartCount` 앞에 `AuthNav`를 넣어요.

```tsx
<Link href="/my-orders">내 주문</Link>
<Link href="/admin">관리</Link>
<AuthNav />
<CartCount />
```

로그인 자리가 로그아웃으로 바뀌어요. 누르면 `DELETE /api/session 204`가 가고 남은 쿠키는 없어요. 다시 로그인해 둬요.

### 8. 주문을 로그인한 사람으로

먼저 남의 주문을 모두 보여 주던 화면과 파일로 된 주문을 지워요. 예전 주문은 옮기지 않아요. 주인이 없는 주문이라서요.

```bash
rm -r app/orders components/OrderBoard.tsx data/orders.json
```

그다음 파일 여섯 개를 고쳐요.

| 파일 | 바꾸는 것 |
| --- | --- |
| [components/OrderForm.tsx](../120-firebase-realtime/start/components/OrderForm.tsx) | 이름 칸(`customer`)과 그 오류 표시를 지워요. 완료 화면의 링크는 `/my-orders`의 내 주문 보기로 바꿔요. `state.needLogin`이면 로그인하러 가기 링크를 보여 줘요 |
| [app/cart/actions.ts](../120-firebase-realtime/start/app/cart/actions.ts) | zod 검사와 `OrderFormState`에서 `customer`를 빼고 `needLogin`을 더해요. 맨 앞에서 `getUser()`를 불러요 |
| [app/api/orders/route.ts](../120-firebase-realtime/start/app/api/orders/route.ts) | `POST`에서도 `customer`를 빼고 맨 앞에서 `getUser()`를 불러요. 없으면 401이에요 |
| [data/orders.ts](../120-firebase-realtime/start/data/orders.ts) | 파일 대신 Firestore의 `orders` 컬렉션을 읽고 써요 |
| [lib/order-api.ts](../120-firebase-realtime/start/lib/order-api.ts) | `Order` 타입을 `OrderSummary`로 바꿔요 |
| [components/OrderAdmin.tsx](../120-firebase-realtime/start/components/OrderAdmin.tsx) | `{o.customer} 님` 자리에 주문한 메뉴를 넣어요 |

`placeOrder`에 새로 생긴 부분이에요. 로그인하지 않고 주문하기를 누르면 이 메시지와 로그인하러 가기 링크가 나와요.

```ts
const user = await getUser();
if (!user) {
  return { message: "로그인하고 주문해 주세요", needLogin: true };
}
```

`data/orders.ts`의 `addOrder`는 번호를 정하고 넣는 일을 2강의 `addMenu`처럼 트랜잭션으로 묶어요.

```ts
return adminDb.runTransaction(async (tx) => {
  const last = await tx.get(ordersRef.orderBy("id", "desc").limit(1));
  const order: Order = {
    id: (last.docs[0]?.get("id") ?? 0) + 1,
    // 누구 주문인지는 폼이 아니라 서버가 확인한 세션에서 가져와요
    userId: user.uid,
    customer: user.name,
    // … items, total, status, createdAt은 그대로예요
  };
  tx.create(ordersRef.doc(String(order.id)), order);
  return order;
});
```

이메일 가입에는 이름이 없어서 `customer`에는 이메일이 들어가요. a로 아메리카노 2잔을 주문하면 에뮬레이터의 `orders/1`에 `userId`(a의 uid), `customer: "a@example.com"`, `total: 9000`, `status: "준비 중"`이 들어가요.

주문에 이메일과 uid가 생겼으니 밖으로 나가는 길도 고쳐요. `GET /api/orders`와 주문 관리 화면 `/admin/orders`는 아직 로그인하지 않아도 열려요. 그래서 `getOrders`와 `updateOrderStatus`는 `toSummary`로 두 값을 뺀 모양(`OrderSummary`)만 돌려줘요. 로그인하지 않고 불러 봐요.

```bash
curl -s localhost:3000/api/orders
```

```
[{"id":1,"items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"준비 중","createdAt":"2026-12-22T13:24:56.092Z"}]
```

이메일과 uid는 없어요. 무엇을 주문했는지는 아직 누구나 볼 수 있어요. 4강에서 이 GET을 지워요.

### 9. 규칙과 내 주문

`firestore.rules`의 `menus` 아래에 더해요.

```
// 주문: 로그인한 손님이 자기 주문만 읽어요. 쓰기는 서버만 해요
match /orders/{id} {
  allow read: if request.auth != null
              && request.auth.uid == resource.data.userId;
  allow write: if false;
}
```

`request.auth`는 웹 SDK가 실어 보낸 로그인, `resource.data`는 읽으려는 문서의 내용이에요. 주문은 서버가 Admin SDK로 넣으니 `write: if false`에 막히지 않아요. 파일을 저장하면 에뮬레이터 터미널에 `Rules updated.`가 뜨고 새 규칙을 써요. 에뮬레이터는 끄지 않아요. 끄면 지금까지 만든 계정과 주문이 사라져요.

내 주문 화면은 [app/my-orders/page.tsx](../120-firebase-realtime/start/app/my-orders/page.tsx)와 [components/MyOrders.tsx](../120-firebase-realtime/start/components/MyOrders.tsx) 두 파일이에요. `page.tsx`는 `/login`처럼 제목과 컴포넌트만 보여 주고, 읽는 일은 `MyOrders`가 브라우저에서 해요. `onAuthStateChanged`로 로그인한 사람을 안 다음 이렇게 읽어요.

```tsx
// 보안 규칙이 "내 주문"만 허락하니까 쿼리에도 같은 조건을 넣어요
const q = query(collection(db, "orders"), where("userId", "==", user.uid));
const snap = await getDocs(q);
```

실습 8에서 a로 한 주문이 1번이에요. a로 `/my-orders`를 확인하고 로그아웃한 뒤, b로 가입해 모카 1잔을 주문해요. a의 `/my-orders`에는 `1번 아메리카노 2잔 · 9000원 · 준비 중`만, b의 `/my-orders`에는 `2번 모카 1잔 · 5500원 · 준비 중`만 보여요. 컬렉션에는 두 문서가 다 있어요.

### 10. 쿠키 없이 주문 보내 보기

화면 말고 `POST /api/orders`로 바로 보내도 `getUser()`를 지나요.

```bash
curl -i -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d '{"items":[{"menuId":4,"qty":1}]}'
```

`HTTP/1.1 401 Unauthorized`와 `{"error":"로그인이 필요해요"}`가 와요. 뒤에 `-H "Cookie: __session=abc"`를 붙여도 똑같아요. a의 진짜 쿠키로는 201과 함께 a의 주문이 생겨요(25쪽). DevTools의 `__session` 값을 복사해 `SESSION='붙여 넣은 값'`을 치고 `-H "Cookie: __session=$SESSION"`을 붙이면 돼요. 본문에 누구인지 적는 칸은 없어요. 세션을 끊는 29쪽 실험은 [revoke.cjs](./tools/revoke.cjs)를 `scripts/revoke.cjs`로 저장하고 `node --env-file=.env.local scripts/revoke.cjs a@example.com`으로 해 봐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npx firebase emulators:start --project demo-next-cafe` | Firestore와 Authentication 에뮬레이터를 켜요. 규칙은 저장하면 다시 읽어요 |
| `node --env-file=.env.local scripts/seed-menus.mjs` | 에뮬레이터를 새로 켰을 때 메뉴 네 개를 다시 넣어요(2강) |
| `npm run dev` | `/login`에서 가입하고, `/cart`에서 주문하고, `/my-orders`에서 내 주문을 봐요 |
| `curl -sI localhost:3000/my-orders` | 쿠키 없이 부르면 `307`과 `location: /login`이 와요 |
| `git status --short` | 2강 커밋 뒤에 바뀐 파일을 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `/my-orders`가 `/login`으로 돌아가요 | `__session` 쿠키가 없거나 지워졌어요 | `/login`에서 다시 로그인해요 |
| 로그인하고 주문해 주세요 | 쿠키가 가짜거나, 기간이 지났거나, 끊긴 세션이에요 | 다시 로그인해요 |
| `Property userId is undefined on object. for 'list' @ L18` (코드 `permission-denied`) | 쿼리에 `where`가 없어서 남의 문서가 섞일 수 있어요. 규칙은 거름망이 아니에요 | `where("userId", "==", user.uid)`를 넣어요 |
| `Firebase: Error (auth/wrong-password).` | 에뮬레이터의 예전 코드예요. `MESSAGES` 표에는 `auth/invalid-credential`만 있어요 | 연습 중에는 그대로 둬도 돼요. 표에 이 코드를 더하면 한국어로 나와요 |
| `Firebase: Error (auth/user-not-found).` | 가입하지 않은 메일이에요(에뮬레이터). 에뮬레이터를 껐다 켜도 계정이 사라져서 이렇게 떠요 | 가입하기부터 해요 |
| 로그아웃했는데 위쪽 메뉴가 로그아웃 그대로예요 | 쿠키만 지워지고 웹 SDK 로그인은 IndexedDB에 남았어요 | 로그아웃 버튼은 `signOut`과 `DELETE /api/session`을 둘 다 해요. 쿠키 기간이 지났다면 다시 로그인해요 |
| 규칙을 고쳤는데 그대로예요 | 파일을 저장하지 않았거나, 에뮬레이터가 바뀐 파일을 놓쳤어요 | 저장한 뒤 터미널에 `Rules updated.`가 뜨는지 봐요. 안 뜰 때만 에뮬레이터를 껐다 켜고 `seed-menus.mjs`와 가입부터 다시 해요 |

출처, 파일 구조, 다시 만드는 법은 [강사용 안내](./tools/README.md)에 있어요.

---

<!-- curriculum:nav -->

[← 이전: Firebase 2강 · Firestore 데이터베이스](../118-firebase-firestore) · [커리큘럼](../README.md) · [다음: Firebase 4강 · 실시간 주문 현황 만들기 →](../120-firebase-realtime)

<!-- /curriculum:nav -->
