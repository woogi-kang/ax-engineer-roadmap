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
- 새로 설치할 패키지는 없어요. 로그인은 이미 설치한 `firebase`의 `firebase/auth`, 서버 쪽은 `firebase-admin`의 `firebase-admin/auth`를 써요.
- Firebase Emulator Suite를 1강, 2강처럼 켜요. 프로젝트 ID는 `demo-next-cafe`예요. 에뮬레이터를 끄면 메뉴와 계정, 주문이 모두 사라지니 실습이 끝날 때까지 켜 둬요. 새로 켰으면 2강의 `scripts/seed-menus.mjs`로 메뉴를 다시 넣고, 계정도 다시 가입해요.
- Next.js 11강의 Server Action, Next.js 12강의 useActionState, Next.js 14강의 `/api/orders`와 Route Handler, Supabase 3강의 `proxy.ts`와 내 주문을 배운 것으로 써요.
- 예시 계정은 `a@example.com`과 `b@example.com`이에요. 비밀번호는 6자 이상 아무 값이나 넣어요.
- 슬라이드의 출력과 화면은 모두 에뮬레이터에 붙인 앱에서 받았어요. 실제 Google 계정이 있어야 찍을 수 있는 콘솔 화면 두 장은 자리만 두었어요.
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

```
브라우저 (웹 SDK firebase/auth)          Next 서버 (Admin SDK)              Firebase Auth
  ① signInWithEmailAndPassword ─────────────────────────────────────────▶
  ◀──────────────────────────────────────────────────────────────── ② ID 토큰
  ③ POST /api/session { idToken } ──▶ ④ createSessionCookie ─────────────▶
  ◀── ⑤ Set-Cookie: __session (httpOnly, 5일)
  ⑥ 다음 요청부터 쿠키가 따라가요 ──▶ verifySessionCookie(…, true) → uid

브라우저 ──웹 SDK(로그인 정보 실어 보냄)──▶ 보안 규칙 ──▶ Firestore orders  (내 주문 읽기)
브라우저 ──폼──▶ Server Action ──getUser()──▶ Admin SDK ──▶ Firestore orders  (주문 넣기, 규칙을 거치지 않아요)
```

| 무엇 | 누가 | 무엇으로 사람을 알아요 |
| --- | --- | --- |
| 가입, 로그인, 로그아웃 | 브라우저의 웹 SDK (`firebase/auth`) | 이메일과 비밀번호, 구글 계정 |
| 페이지와 API에서 누구인지 확인 | 서버의 `getUser()` (`lib/auth.ts`) | `__session` 쿠키를 `verifySessionCookie`로 확인한 `uid` |
| 주문 넣기 | 서버의 Admin SDK (`data/orders.ts`) | `getUser()`가 준 `uid`를 `userId`에 넣어요 |
| 내 주문 읽기 | 브라우저의 웹 SDK (`MyOrders`) | 보안 규칙의 `request.auth.uid` |

- 로그인 상태는 두 곳에 있어요. 하나는 웹 SDK가 브라우저 IndexedDB에 저장한 로그인이에요. Firestore에 갈 때 쓰고, 토큰을 스스로 새로 고쳐요. 다른 하나는 우리 서버가 내려 준 `__session` 쿠키예요. 서버 코드가 쓰고, 5일 뒤 끝나요. 로그아웃할 때는 둘 다 지워요.
- 비밀번호는 브라우저와 Firebase Auth 사이에서만 오가요. 우리 서버는 ID 토큰만 받아요.
- 쿠키 이름 `__session`은 Firebase Hosting이 지우지 않고 넘겨 주는 이름이라 많이 써요.

```ts
// lib/auth.ts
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

- `verifySessionCookie`의 두 번째 인자 `true`는 끊긴 세션인지도 확인하라는 뜻이에요. Firebase 문서에 따르면 요청이 한 번 더 들어가지만, `revokeRefreshTokens`로 끊은 세션과 지우거나 막은 계정을 바로 알아봐요(6파트).
- 쿠키가 없거나, 가짜거나, 기간이 지났으면 `null`이에요. Server Action과 Route Handler는 모두 이 함수로 사람을 확인해요.

Supabase 3강과 짝지으면 이래요.

| | 115 Supabase | 119 Firebase |
| --- | --- | --- |
| 서버가 아는 법 | `sb-…-auth-token` 쿠키, `getClaims` | `__session` 쿠키, `verifySessionCookie` |
| 사용자 번호 | claims의 `sub` | `uid` |
| 내 주문 읽기 | 서버가 `pg`로 `where user_id = $1` | 브라우저가 웹 SDK로 `where("userId", "==", uid)` |
| 남의 것 막기 | 서버 코드(RLS는 켜고 정책 없음) | 보안 규칙 `request.auth.uid == resource.data.userId` |
| `proxy.ts` | 요청마다 세션을 새로 고쳐요 | 쿠키가 있는지만 봐요 |

## 실습

### 1. 2강의 주문이 누구 것인지 보기

2강 상태에서 두 브라우저로 각자 주문하면서 이름에 둘 다 민수를 적어요. `/orders`를 열면 1번도 민수, 2번도 민수예요. 이 페이지는 아무나 열 수 있어요. 3강에서는 `/orders`와 `OrderBoard`를 지우고 `/my-orders`를 만들어요.

### 2. 로그인 방법 켜기와 에뮬레이터

클라우드 프로젝트라면 Firebase 콘솔 › 보안 › Authentication › Sign-in method 탭에서 이메일/비밀번호와 Google을 각각 사용 설정하고 저장해요. 연습은 에뮬레이터로 해요. `firebase.json`의 `emulators`에는 1강부터 `auth` 9099번이 있어요.

```bash
npx firebase emulators:start --project demo-next-cafe
```

```
┌────────────────┬────────────────┬─────────────────────────────────┐
│ Emulator       │ Host:Port      │ View in Emulator UI             │
├────────────────┼────────────────┼─────────────────────────────────┤
│ Authentication │ 127.0.0.1:9099 │ http://127.0.0.1:4000/auth      │
├────────────────┼────────────────┼─────────────────────────────────┤
│ Firestore      │ 127.0.0.1:8080 │ http://127.0.0.1:4000/firestore │
└────────────────┴────────────────┴─────────────────────────────────┘
```

에뮬레이터는 콘솔 설정 없이 이메일 가입을 바로 받아요.

### 3. 브라우저와 서버에 Auth 만들기

`lib/firebase/client.ts`에 `getAuth`와 `connectAuthEmulator`를 더해요.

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

`lib/firebase/admin.ts`의 끝에는 두 줄을 더해요.

```ts
import { getAuth } from "firebase-admin/auth";

export const adminAuth = getAuth(app);
```

`.env.example`에 한 칸을 더하고, `.env.local`에는 연습할 때만 값을 넣어요.

```
# 에뮬레이터로 연습할 때만 127.0.0.1:9099
FIREBASE_AUTH_EMULATOR_HOST=
```

```
FIREBASE_AUTH_EMULATOR_HOST=127.0.0.1:9099
```

이 값이 있으면 Admin SDK가 Auth 에뮬레이터로 가요. 에뮬레이터는 서명 없는 토큰을 만들기 때문에, Firebase 문서는 이 값을 배포 환경에 두지 말라고 적어요. `.env.local`을 고친 뒤에는 `npm run dev`를 껐다 켜요.

### 4. 로그인 화면과 세션 쿠키

`components/LoginForm.tsx`는 클라이언트 컴포넌트예요. 버튼 셋이 모두 `run`으로 감싼 같은 마무리를 해요.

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

async function run(signIn: () => Promise<{ user: User }>) {
  setError("");
  try {
    const { user } = await signIn();
    await finish(user);
  } catch (e) {
    const code = e instanceof FirebaseError ? e.code : "";
    setError(MESSAGES[code] ?? (e as Error).message);
  }
}
```

```tsx
<button onClick={() => run(() => signInWithEmailAndPassword(auth, email, password))}>로그인</button>
<button onClick={() => run(() => createUserWithEmailAndPassword(auth, email, password))}>가입하기</button>
<button onClick={() => run(() => signInWithPopup(auth, new GoogleAuthProvider()))}>구글로 로그인</button>
```

(버튼의 `className`은 줄였어요.) Firebase 문서에 따르면 가입에 성공하면 그 사람으로 바로 로그인돼요. 그래서 가입하기도 같은 `finish`로 끝나요.

ID 토큰을 받는 쪽은 `app/api/session/route.ts`예요.

```ts
const FIVE_DAYS = 60 * 60 * 24 * 5;

// 브라우저가 보낸 ID 토큰을 세션 쿠키로 바꿔요
export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (typeof body?.idToken !== "string") {
    return Response.json({ error: "idToken이 없어요" }, { status: 400 });
  }
  try {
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
    return Response.json({ ok: true });
  } catch {
    return Response.json({ error: "로그인을 확인하지 못했어요" }, { status: 401 });
  }
}

export async function DELETE() {
  (await cookies()).delete(SESSION_COOKIE);
  return new Response(null, { status: 204 });
}
```

- `expiresIn`은 밀리초, 쿠키의 `maxAge`는 초예요. 둘 다 5일이에요. Firebase 문서에 따르면 세션 쿠키 기간은 5분부터 2주까지 정할 수 있어요.
- `httpOnly`라서 페이지의 자바스크립트는 이 쿠키를 읽지 못해요(5파트).

### 5. `getUser`와 `proxy.ts`

`lib/auth.ts`는 핵심 개념의 코드예요. `proxy.ts`는 Supabase 3강처럼 프로젝트 맨 위에 둬요.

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

이 proxy는 쿠키가 있는지만 봐요. 진짜인지는 `getUser`가 확인해요.

### 6. a로 가입하기

`/login`에서 `a@example.com`과 6자 이상 비밀번호를 넣고 가입하기를 눌러요. `/my-orders`로 넘어가고 "아직 주문이 없어요"가 보여요. 위쪽 메뉴의 로그인 자리는 로그아웃으로 바뀌어요. 그때 브라우저가 보낸 요청이에요.

```
POST :9099 … /v1/accounts:signUp 200
POST :9099 … /v1/accounts:lookup 200
POST /api/session 200
```

에뮬레이터 UI(`http://127.0.0.1:4000/auth`)의 Authentication 탭에서 a의 User UID를 볼 수 있어요. 이 값이 곧 주문의 `userId`에 들어가요. 브라우저에 생긴 쿠키는 이래요(값은 503자라 싣지 않았어요).

| 칸 | 값 |
| --- | --- |
| name | `__session` |
| httpOnly | `true` |
| secure | `true` |
| sameSite | `Lax` |
| path | `/` |

쿠키를 풀어 보면 `user_id`, `email`, `sign_in_provider: "password"`가 있고, `exp`에서 `iat`를 빼면 432000초(5일)예요. 에뮬레이터 쿠키는 `alg`가 `none`이에요. 클라우드 프로젝트의 쿠키에는 서명이 붙고 `verifySessionCookie`가 그 서명을 확인해요.

### 7. 위쪽 메뉴와 로그아웃

`components/AuthNav.tsx`는 `app/layout.tsx`의 위쪽 메뉴에 들어가요. 같은 자리의 주문 현황 링크는 `/my-orders`의 내 주문으로 바꿔요.

```tsx
export default function AuthNav() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => onAuthStateChanged(auth, setUser), []);

  async function logout() {
    await signOut(auth);
    await fetch("/api/session", { method: "DELETE" });
    router.push("/");
    router.refresh();
  }

  if (!user) {
    return <Link href="/login">로그인</Link>;
  }
  return (
    <button onClick={logout} className="underline">
      로그아웃
    </button>
  );
}
```

로그아웃을 누르면 `DELETE /api/session 204`가 가고 남은 쿠키는 없어요.

### 8. 주문을 로그인한 사람으로

`components/OrderForm.tsx`에서 주문하는 분 이름 칸(`customer`)과 그 오류 표시를 지우고, `app/cart/actions.ts`의 zod 검사에서도 `customer`를 빼요. `placeOrder`는 맨 앞에서 `getUser()`를 불러요.

```ts
export async function placeOrder(
  prevState: OrderFormState,
  formData: FormData,
): Promise<OrderFormState> {
  const user = await getUser();
  if (!user) {
    return { message: "로그인하고 주문해 주세요", needLogin: true };
  }

  const result = OrderSchema.safeParse({ items: readItems(formData) });
  // … 검사 실패는 그대로예요
  const order = await addOrder(user, result.data.items);
  return { message: `${order.id}번 주문을 받았어요`, orderId: order.id };
}
```

로그인하지 않고 주문하기를 누르면 "로그인하고 주문해 주세요"와 "로그인하러 가기" 링크가 나와요. Next.js 14강의 `POST /api/orders`에도 같은 `getUser()` 확인을 넣어요(5파트).

`data/orders.ts`는 2강의 메뉴처럼 Firestore의 `orders` 컬렉션으로 옮겨요. `data/orders.json`은 지워요. 예전 주문은 옮기지 않아요. 주인이 없는 주문이라서요.

```ts
// 메뉴처럼 문서 ID는 주문 번호를 글자로 바꾼 값이에요
const ordersRef = adminDb.collection("orders");

export async function addOrder(
  user: { uid: string; name: string },
  lines: { menuId: number; qty: number }[],
): Promise<Order> {
  // … 메뉴에서 이름과 가격을 채우는 코드는 그대로예요
  return adminDb.runTransaction(async (tx) => {
    const last = await tx.get(ordersRef.orderBy("id", "desc").limit(1));
    const order: Order = {
      id: (last.docs[0]?.get("id") ?? 0) + 1,
      // 누구 주문인지는 폼이 아니라 서버가 확인한 세션에서 가져와요
      userId: user.uid,
      customer: user.name,
      items,
      total: items.reduce((sum, i) => sum + i.price * i.qty, 0),
      status: "준비 중",
      createdAt: new Date().toISOString(),
    };
    tx.create(ordersRef.doc(String(order.id)), order);
    return order;
  });
}
```

이메일 가입에는 이름이 없어서 `customer`에는 이메일이 들어가요. a로 아메리카노 2잔을 주문하면 에뮬레이터의 `orders/1`에 `userId`(a의 uid), `customer: "a@example.com"`, `total: 9000`, `status: "준비 중"`이 들어가요.

주문에 이메일과 uid가 생겼으니 밖으로 나가는 길도 고쳐요. `GET /api/orders`와 주문 관리 화면 `/admin/orders`는 로그인하지 않아도 열리고, 둘 다 `getOrders`가 준 주문을 그대로 내보내요. `data/orders.ts`에서 두 값을 뺀 모양만 돌려줘요.

```ts
// 화면과 API로 내보내는 모양이에요. 누구 주문인지(userId, customer)는 넣지 않아요
export type OrderSummary = Omit<Order, "userId" | "customer">;

function toSummary({ id, items, total, status, createdAt }: Order): OrderSummary {
  return { id, items, total, status, createdAt };
}

export async function getOrders(): Promise<OrderSummary[]> {
  const snap = await ordersRef.orderBy("id").get();
  return snap.docs.map((doc) => toSummary(doc.data() as Order));
}
```

상태를 바꾸는 `updateOrderStatus`도 `toSummary(order)`를 돌려줘요. `lib/order-api.ts`의 `Order` 타입은 `OrderSummary`로 바꾸고, `components/OrderAdmin.tsx`에서 `{o.customer} 님`이 있던 자리에는 주문한 메뉴를 넣어요.

```tsx
{o.items.map((i) => `${i.name} ${i.qty}잔`).join(", ")} · {o.total}원
```

로그인하지 않고 불러 봐요.

```bash
curl -s localhost:3000/api/orders
```

```
[{"id":1,"items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"준비 중","createdAt":"2026-12-22T13:24:56.092Z"}]
```

이메일과 uid는 나오지 않아요. 무엇을 주문했는지는 아직 누구나 볼 수 있어요. 4강에서 이 GET을 지워요.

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

`request.auth`는 웹 SDK가 실어 보낸 로그인, `resource.data`는 읽으려는 문서의 내용이에요. 주문은 서버가 Admin SDK로 넣으니 `write: if false`에 막히지 않아요. 파일을 저장하면 에뮬레이터 터미널에 `Rules updated.`가 뜨고 새 규칙을 써요. 에뮬레이터는 끄지 않아요. 끄면 실습 8에서 만든 계정과 주문이 사라져요.

`/my-orders` 안의 `components/MyOrders.tsx`는 브라우저에서 읽어요.

```tsx
useEffect(() => {
  return onAuthStateChanged(auth, async (user) => {
    if (!user) {
      setOrders([]);
      return;
    }
    try {
      // 보안 규칙이 "내 주문"만 허락하니까 쿼리에도 같은 조건을 넣어요
      const q = query(collection(db, "orders"), where("userId", "==", user.uid));
      const snap = await getDocs(q);
      const list = snap.docs.map((d) => d.data() as MyOrder);
      setOrders(list.sort((a, b) => b.id - a.id));
    } catch (e) {
      setError((e as Error).message);
    }
  });
}, []);
```

실습 8에서 a로 한 주문이 1번이에요. a로 `/my-orders`를 확인하고 로그아웃한 뒤, b로 가입해 모카 1잔을 주문해요. a의 `/my-orders`에는 `1번 아메리카노 2잔 · 9000원 · 준비 중`만, b의 `/my-orders`에는 `2번 모카 1잔 · 5500원 · 준비 중`만 보여요. 컬렉션에는 두 문서가 다 있어요.

### 10. (따라 치지 않아도 돼요) 쿠키에 따라 달라지는 `POST /api/orders`

```bash
curl -i -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d '{"items":[{"menuId":4,"qty":1}]}'
```

```
## 쿠키 없이
HTTP/1.1 401 Unauthorized
{"error":"로그인이 필요해요"}
## __session=abc
HTTP/1.1 401 Unauthorized
{"error":"로그인이 필요해요"}
## a의 쿠키
HTTP/1.1 201 Created
{"id":3,"userId":"s7wwct…","customer":"a@example.com","items":[{"menuId":4,"name":"녹차","price":4800,"qty":1}],"total":4800,"status":"준비 중", …}
```

본문에 누구인지 적는 칸이 없어요. 쿠키로만 정해져요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npx firebase emulators:start --project demo-next-cafe` | Firestore와 Authentication 에뮬레이터를 켜요. 규칙은 저장하면 다시 읽어요 |
| `node --env-file=.env.local scripts/seed-menus.mjs` | 에뮬레이터를 새로 켰을 때 메뉴 네 개를 다시 넣어요(2강) |
| `npm run dev` | `/login`에서 가입하고, `/cart`에서 주문하고, `/my-orders`에서 내 주문을 봐요 |
| `curl -sI localhost:3000/my-orders` | 쿠키 없이 부르면 `307`과 `location: /login`이 와요 |
| `git diff --stat f118 f119` | 2강에서 바뀐 파일을 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `/my-orders`가 `/login`으로 돌아가요 | `__session` 쿠키가 없거나 지워졌어요 | `/login`에서 다시 로그인해요 |
| 로그인하고 주문해 주세요 | 쿠키가 가짜거나, 기간이 지났거나, 끊긴 세션이에요 | 다시 로그인해요 |
| `Property userId is undefined on object. for 'list' @ L18` (코드 `permission-denied`) | 쿼리에 `where`가 없어서 남의 문서가 섞일 수 있어요. 규칙은 거름망이 아니에요 | `where("userId", "==", user.uid)`를 넣어요 |
| `Firebase: Error (auth/wrong-password).` | 에뮬레이터의 예전 코드예요. `MESSAGES` 표에는 `auth/invalid-credential`만 있어요 | 연습 중에는 그대로 둬도 돼요. 표에 이 코드를 더하면 한국어로 나와요 |
| `Firebase: Error (auth/user-not-found).` | 가입하지 않은 메일이에요(에뮬레이터). 에뮬레이터를 껐다 켜도 계정이 사라져서 이렇게 떠요 | 가입하기부터 해요 |
| 이미 가입한 이메일이에요 | `auth/email-already-in-use` | 로그인 버튼으로 들어가요 |
| 비밀번호는 6자 이상이어야 해요 | `auth/weak-password` | 6자 이상으로 적어요 |
| `{"error":"로그인이 필요해요"}` (401) | `POST /api/orders`에 쿠키가 없어요 | 로그인한 브라우저에서 보내요 |
| 로그아웃했는데 위쪽 메뉴가 로그아웃 그대로예요 | 쿠키만 지워지고 웹 SDK 로그인은 IndexedDB에 남았어요 | 로그아웃 버튼은 `signOut`과 `DELETE /api/session`을 둘 다 해요. 쿠키 기간이 지났다면 다시 로그인해요 |
| 규칙을 고쳤는데 그대로예요 | 파일을 저장하지 않았거나, 에뮬레이터가 바뀐 파일을 놓쳤어요 | 저장한 뒤 터미널에 `Rules updated.`가 뜨는지 봐요. 안 뜰 때만 에뮬레이터를 껐다 켜고 `seed-menus.mjs`와 가입부터 다시 해요 |
| ``The `credentials` option is deprecated.`` | 2강과 같은 경고예요 | 그대로 둬요 |

## 자료

아래 문서를 2026-12-14~16에 읽고 슬라이드와 이 문서에 옮겼어요.

| 내용 | 문서 | 읽은 날 |
| --- | --- | --- |
| 세션 쿠키 기간 5분~2주, `checkRevoked`는 요청이 한 번 더 들어가요, 예제의 `httpOnly`·`secure` | [Manage Session Cookies](https://firebase.google.com/docs/auth/admin/manage-cookies) | 2026-12-16 |
| 규칙은 거름망이 아니에요. 쿼리가 읽을 수 없는 문서를 돌려줄 수 있으면 실패해요 | [Securely query data](https://firebase.google.com/docs/firestore/security/rules-query) | 2026-12-16 |
| Auth 에뮬레이터는 서명 없는 토큰을 만들어요, `FIREBASE_AUTH_EMULATOR_HOST`를 배포에 두지 않아요, 팝업은 에뮬레이터의 화면으로 떠요 | [Connect your app to the Authentication Emulator](https://firebase.google.com/docs/emulator-suite/connect_auth) | 2026-12-16 |
| 구글 로그인 켜기, 승인된 도메인 | [Authenticate Using Google with JavaScript](https://firebase.google.com/docs/auth/web/google-signin) | 2026-12-16 |
| 가입하면 바로 로그인돼요, 비밀번호는 기본 6자 이상 | [Authenticate with Firebase using Password-Based Accounts](https://firebase.google.com/docs/auth/web/password-auth) | 2026-12-14 |
| 2023-09-15 이후 만든 프로젝트는 이메일 열거 보호가 기본으로 켜져서 `INVALID_LOGIN_CREDENTIALS`를 돌려줘요 | [Enable or disable email enumeration protection](https://cloud.google.com/identity-platform/docs/admin/email-enumeration-protection) | 2026-12-14 |

웹 SDK가 `INVALID_LOGIN_CREDENTIALS`를 `auth/invalid-credential`로 바꾸는 것은 설치된 `firebase` 패키지의 코드에서 확인했어요. 클라우드 프로젝트에서 직접 받아 본 오류는 아니에요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  capture.sh       f118과 f119 next-cafe, 에뮬레이터에서 수업 순서대로 명령을 실행하고 화면을 찍어요
  shots.js         capture.sh가 부르는 Playwright 화면 캡처 (가입, 로그인, 주문, 오류, 쿠키 지우기)
  revoke.cjs       a의 토큰을 revokeRefreshTokens로 끊는 실험 (29쪽)
  variants/        오류 장면용으로 f119 위에 덮어쓰는 파일 (e_no_where, e_form_uid, e_raw_message)
  collect.py       capture.sh의 출력을 tools/out/res.json으로 모으고, 쓰는 화면을 tools/out/shots/로 복사해요. 키, 토큰, 포트를 바꿔 적어요
  base.py          편집기, 터미널, 브라우저 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        33장의 내용
  out/             res.json, shots/*.png, pending_shots.json
firebase-auth-slides.html   배포용 HTML
firebase-auth-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 바꾸지 않아요. 시작은 next-cafe 태그 `f118`, 끝은 `f119`예요. 오류 장면은 `tools/variants/`의 파일을 `f119` 위에 잠깐 덮어써서 재현하고, 끝나면 `f119`로 되돌려요.
  - `e_no_where`: `MyOrders.tsx`가 `getDocs(collection(db, "orders"))`로 `where` 없이 읽고, 오류 코드와 메시지를 콘솔에 찍어요. 23쪽
  - `e_form_uid`: `OrderForm.tsx`에 숨은 칸 `userId`, `actions.ts`가 `formData.get("userId")`를 그대로 써요. a로 로그인한 채 DevTools에서 값을 b의 uid로 바꿔 주문했어요. 24쪽
  - `e_raw_message`: `MESSAGES` 표를 빼서 Firebase의 원래 메시지를 봐요. 덱에는 쓰지 않았어요
- 출력은 Node.js v26.14.0, Next.js 16.5.1, React 19.3.1, `firebase` ^13.5.1, `firebase-admin` ^14.7.0, `firebase-tools` 16.0.0, Java 25(에뮬레이터)에서 받았어요.
- 다른 작업과 겹치지 않게 포트를 옮겨서 찍었어요. dev 3119, Firestore 8280, websocket 9170, Auth 9299, UI 4200, hub 4420, logging 4520이에요. `capture.sh`의 `use`가 작업 폴더의 `firebase.json`과 `client.ts`만 이 포트로 바꾸고(커밋하지 않아요), `collect.py`가 출력 글자의 포트를 수업 기준인 3000, 8080, 9150, 9099, 4000, 4400, 4500으로 바꿔 적었어요. 상태 코드와 경로는 같아요.
- 에뮬레이터 프로젝트는 `demo-next-cafe`예요. 서비스 계정 키는 2강의 연습용 키예요. 슬라이드와 이 문서에는 `-----BEGIN PRIVATE KEY-----\nMIIE…`까지만 남기고 가렸어요. 쿠키와 ID 토큰 값(`eyJ…`)은 싣지 않고 claims만 풀어서 보여 줘요. 예시 계정의 비밀번호는 `shots.js` 안에만 있고, 에뮬레이터 계정 목록에서는 `localId`와 `email`만 남겼어요.
- 에뮬레이터는 `git checkout`으로 바뀐 규칙 파일을 놓칠 때가 있었어요. 그래서 `capture.sh`는 태그를 바꿀 때마다 에뮬레이터를 다시 켜고, 계정과 문서를 비운 뒤 메뉴를 다시 넣어요.
- 같은 기계에서 1강 작업이 `emulators:export`를 했을 때 그 요청이 이 에뮬레이터에도 닿았어요(`Received export request. Exporting data to …/r117/emulator-data`). 같은 프로젝트 ID `demo-next-cafe`라서 생긴 일로 보여요. 수업 화면에는 영향이 없었어요.
- 화면 캡처에서는 Next 개발 표시기를 숨겼어요. 이 환경은 Google Fonts에 닿지 않아 dev 로그에 글꼴 요청 실패가 찍혀요. 화면에는 영향이 없어요.
- 23쪽 메시지(`Property userId is undefined on object. for 'list' @ L18`)는 에뮬레이터의 것이에요. 클라우드의 메시지는 확인하지 않았고, 코드 `permission-denied`만 같다고 봤어요.
- 27쪽의 `auth/wrong-password`, `auth/user-not-found`는 에뮬레이터가 준 실제 화면이에요. 클라우드 쪽 `auth/invalid-credential`은 문서와 패키지 코드로 적었어요.
- 28쪽 구글 로그인 팝업은 이 환경에서 Google 서버에 닿지 않아 실행하지 못했어요. 코드와 콘솔 준비만 보여 줘요.
- 29쪽에서 `verifySessionCookie`에 `true`를 빼면 끊긴 세션도 통과한다는 것은 문서로 적었고, 실행하지 않았어요.
- 에뮬레이터 토큰은 서명이 없어서(`alg: none`), 가짜 쿠키를 만들어 통과시키는 실험은 하지 않았어요. 25쪽의 `__session=abc`는 JWT 모양도 아닌 값이에요.
- `f119`에서 알아 둘 점(수업 범위 밖이라 코드는 그대로 뒀어요)
  - `MESSAGES`에 에뮬레이터의 `auth/wrong-password`, `auth/user-not-found`가 없어서 영어 메시지가 그대로 나와요(27쪽).
  - `proxy.ts`는 쿠키가 있는지만 봐요. 진짜인지는 페이지와 액션의 `getUser()`가 확인해요.
  - 웹 SDK 로그인과 5일짜리 세션 쿠키가 어긋날 수 있어요(30쪽).
  - `GET /api/orders`, 주문 상태를 바꾸는 `PATCH`, 지우는 `DELETE`, `/admin`, `/admin/orders`는 로그인 확인 없이 열려 있어요. 이메일과 uid는 `OrderSummary`에서 빼요. 관리자 확인은 4강에서 넣어요.
- 콘솔 화면 두 장은 실제 Google 계정이 있어야 찍을 수 있어서 자리만 두었어요. 찍으면 같은 이름으로 `tools/out/shots/`에 넣고 `gen.py`를 다시 실행해요. 목록은 `tools/out/pending_shots.json`에 있어요.
  - `console_signin_method.png` (6쪽): Authentication › Sign-in method에서 이메일/비밀번호와 Google을 켠 화면
  - `console_google_popup.png` (28쪽): 배포한 `/login`에서 구글로 로그인을 눌러 뜬 계정 선택 창

다시 만들기(이 챕터 폴더에서):

```bash
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers
PROJ=/home/claude/w/r119 CAP=/home/claude/w/r119/captures bash tools/capture.sh
python3 tools/collect.py /home/claude/w/r119/captures /home/claude/w/r119
python3 tools/gen.py slides                   # slides/*.html과 deck.json
node ../tools/build_player.js slides firebase-auth-slides.html
node ../tools/export.js slides firebase-auth-slides.pdf
node ../tools/check.js slides /home/claude/review/119/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-auth-slides.html /home/claude/review/119/played
```

`capture.sh`를 돌리기 전에 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 해요. `capture.sh`는 끝나면 dev 서버와 에뮬레이터를 꺼요. 원본 출력은 `/home/claude/w/r119/captures/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Firebase 2강 · Firestore 데이터베이스](../118-firebase-firestore) · [커리큘럼](../README.md) · [다음: Firebase 4강 · 실시간 주문 현황 만들기 →](../120-firebase-realtime)

<!-- /curriculum:nav -->
