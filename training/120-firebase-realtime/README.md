# Firebase 4강 · 실시간 주문 현황 만들기

> 3강까지 만든 카페는 관리자가 주문을 완료로 바꿔도 손님의 `/my-orders`가 새로 고치기 전까지 그대로예요. Next.js 17강처럼 5초마다 다시 받으면 늦게 보이고, 바뀐 게 없어도 계속 물어봐요. 이번에는 Firestore의 `onSnapshot`으로 주문 문서를 지켜봐서, 문서가 바뀌면 열려 있는 관리자 화면과 손님 화면이 같이 바뀌게 해요. 관리자 화면은 브라우저가 모든 주문을 읽으니, 계정에 `admin` 표시(커스텀 클레임)를 붙이고 보안 규칙과 서버 코드가 그 표시를 확인하게 해요. 메뉴 사진은 Storage 대신 `public/images`에서 골라요. 실습은 3강에서 이어 쓰는 `~/next-cafe`와 Firebase 에뮬레이터로 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/120-firebase-realtime/firebase-realtime-slides.html) · [PDF 받기](https://axroadmap.com/decks/120-firebase-realtime/firebase-realtime-slides.pdf) | [Firebase 3강 · 로그인 (Auth)](../119-firebase-auth) | [FastAPI 1강 · 예외 처리, 파일, 타입 힌트](../129-python-errors-files) |

<!-- /curriculum:top -->

## 학습 목표

- 5초마다 다시 받기(Next.js 17강의 `refetchInterval`)가 왜 늦고 요청을 낭비하는지 숫자로 설명할 수 있어요.
- `onSnapshot(대상, 성공 함수, 오류 함수)`로 문서나 쿼리를 지켜보고, 돌려받은 함수로 구독을 끊을 수 있어요.
- `MyOrders`의 `getDocs`를 `onSnapshot`으로 바꾸고, `useEffect`의 정리 함수에서 로그인 구독과 주문 구독을 모두 끊을 수 있어요.
- `OrderAdmin`이 `orderBy("id", "desc")`로 모든 주문을 지켜보고, 상태 바꾸기는 그대로 PATCH와 Admin SDK로 하는 까닭을 말할 수 있어요.
- `scripts/make-admin.mjs`로 계정에 `admin: true`를 붙이고, 다시 로그인해야 403이 200이 되는 까닭을 세션 쿠키로 설명할 수 있어요.
- 규칙의 `request.auth.token.admin == true`, `proxy.ts`의 403, `requireAdmin()`, API의 403 JSON이 각각 무엇을 지키는지 나눠 말할 수 있어요.
- 리스너가 읽기를 어떻게 세는지 알고, 정리 함수를 빠뜨렸을 때와 쿼리가 규칙보다 넓을 때 생기는 일을 읽고 고칠 수 있어요.

## 시작하기 전에

- 3강의 끝 상태를 써요. `~/next-cafe`에 `/login`, `/api/session`의 `__session` 쿠키(5일), `lib/auth.ts`의 `getUser()`, `/my-orders`와 `components/MyOrders.tsx`(`getDocs`), Firestore `orders` 컬렉션이 있어요.
- 3강 폴더가 없으면 [1강 실습 0](../117-firebase-intro)처럼 새 앱을 만들고, 그 강의의 시작 파일 대신 이 강의의 [시작 파일](./start/)을 받아 `unzip -o ~/Downloads/120-firebase-realtime-start.zip -d ~/next-cafe`로 덮어써요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요. 그다음 1강 실습 2와 2강 실습 2의 설치를 하고, 1강 실습 5의 `.env.local` 다섯 줄을 넣고, `node scripts/make-demo-key.mjs`로 연습용 키를 만들어요. 마지막으로 `.env.local`에 `FIREBASE_AUTH_EMULATOR_HOST=127.0.0.1:9099`를 더해요.
- 새로 설치할 패키지는 없어요. 실습에는 새로 배우는 줄을 싣고, 긴 파일은 이름에 이번 강의를 마친 전체 코드 링크를 달았어요.
- 에뮬레이터는 끄면 메뉴와 계정, 주문이 모두 사라져요. 실습이 끝날 때까지 켜 둬요.
- 테스트 계정은 사장님 `owner@example.com`, 손님 `a@example.com`, 직원 `staff@example.com`이에요. 비밀번호는 6자 이상 아무 값이나 넣어요.
- Next.js 17강의 `refetchInterval`과 Next.js 18강의 `useMutation`, `invalidateQueries`를 기억하면 비교가 쉬워요.
- 다루지 않아요: Cloud Storage(Blaze 요금제가 필요해요), Cloud Functions, 푸시 알림(FCM), 오프라인 저장 켜기, `admin` 표시를 빼는 스크립트, Realtime Database.
- 배포는 실습 8까지 마친 뒤에 해요. 그 전에는 `/admin`과 주문 API를 누구나 쓸 수 있어요. 배포할 때는 30쪽처럼 규칙도 함께 올려요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 3강에서 완료로 바꿔도 10초 뒤 손님 화면은 준비 중, 5초마다 받으면 60초에 요청 11번과 1.0~4.5초 늦음, Firestore가 바뀐 문서를 지켜보는 화면에 보내는 큰 그림 |
| 2 · 가장 작은 예제 | 6~9 | 메뉴 문서 하나를 지켜보는 `listen-menu.mjs`, 다른 터미널에서 값을 바꾸면 오는 알림과 `stop()` 뒤의 침묵, `MyOrders`의 `onSnapshot`, 구독 두 개를 끊는 정리 함수 |
| 3 · 하나씩 보기 | 10~22 | `OrderAdmin`의 `orderBy("id", "desc")`, 관리자와 손님 화면이 같이 바뀌는 장면(2.18초, 2.19초), 새 주문 27ms, 규칙의 `token.admin`, `make-admin.mjs`, 403 → 403 → 200, 세션 쿠키가 옛 표시를 가진 까닭, `proxy.ts`, `requireAdmin()`과 API 403, 지운 GET `/api/orders`(405), Storage 대신 `public/images`, `MENU_IMAGES`와 `z.enum`, 사진 고르기 |
| 4 · 비교 | 23~24 | 5초마다 받기와 지켜보기 표, 리스너가 읽기를 세는 법과 하루 어림 계산 |
| 5 · 오류와 함정 | 25~27 | 정리 함수를 빠뜨리면 알림 1번이 12번, 표시를 붙여도 지금 토큰으로는 `permission-denied`, `where`를 빼면 통째로 막히는 쿼리 |
| 6 · 실제 상황 | 28~30 | 점심시간 주문 관리 화면, 새 직원에게 관리자 화면 열어 주기, 클라우드 프로젝트에서 규칙 배포와 사용량 보기 |
| 정리 | 31~34 | 막혔을 때 보는 표, 1강~4강 정리, Supabase와 Firebase 비교, 한 장 요약 |

## 핵심 개념

```
관리자 화면 ──onSnapshot(모든 주문)──┐            ┌──onSnapshot(내 주문)── 손님 화면
                                     ▼            ▼
                                Firestore orders 컬렉션
                                     ▲
                                     │ 문서 고치기 (Admin SDK)
관리자 화면 ──완료로 바꾸기 · PATCH──▶ Next 서버
```

- `onSnapshot`은 지켜보기를 시작하는 함수예요. 첫 알림은 지금 내용으로 바로 오고, 그 뒤로는 내용이 바뀔 때마다 한 번씩 와요. 돌려받은 함수를 부르면 지켜보기가 끝나요.
- 읽기는 화면이 보안 규칙을 거쳐 직접 지켜보고, 쓰기는 2강, 3강처럼 Next 서버가 Admin SDK로 해요. 그래서 완료로 바꾸기 뒤에 `invalidateQueries`가 필요 없어요. 문서가 바뀌면 지켜보는 화면에 바뀐 내용이 와요.

- `getDocs`는 `await`로 기다리고 `try`로 오류를 잡았어요. `onSnapshot`은 바로 돌아오니 오류는 셋째 칸의 함수로 받아요.
- 지켜보기를 끊지 않으면 화면을 떠나도 남아서 바뀐 문서를 계속 받아요. 그래서 `useEffect`의 정리 함수에서 끊어요.
- 관리자 화면은 브라우저가 모든 주문을 읽어요. 그래서 계정에 `admin: true`를 붙이고 규칙이 그 표시를 확인해요. `admin`은 Firebase가 미리 정한 칸이 아니라 우리가 붙이는 표시이고, 이런 표시를 커스텀 클레임이라고 불러요.
- 표시는 다음에 새 ID 토큰이 나올 때 실려요. 3강의 `__session` 쿠키는 로그인할 때의 표시를 그대로 가져요. 그래서 표시를 붙인 뒤에는 다시 로그인해요.
- 관리자인지는 네 군데에서 확인해요.

| 지키는 것 | 확인하는 곳 | 관리자가 아니면 |
| --- | --- | --- |
| `/admin` 화면 | `proxy.ts` | 403 "관리자만 볼 수 있어요" |
| 메뉴 추가, 품절, 삭제 | Server Action 첫 줄의 `requireAdmin()` | 오류를 던져서 쓰기 전에 멈춰요 |
| 주문 PATCH와 DELETE | `app/api/orders/[id]/route.ts` | 403 JSON |
| 브라우저가 직접 읽는 주문 | `firestore.rules` | `permission-denied` |

- 메뉴 사진은 Storage에 올리지 않아요. Cloud Storage for Firebase는 2024년 9월에 발표된 변경으로 이제 Blaze 요금제에서만 쓸 수 있고(1강), 이 과정은 무료 Spark 요금제로 끝까지 가요. `data/menus.ts`의 `MENU_IMAGES` 다섯 경로 가운데 하나를 고르고, 메뉴 문서에는 `/images/latte.jpg` 같은 경로만 적어요.

## 실습

### 1. 에뮬레이터 켜고 계정 만들기

먼저 3강에서 바꾼 파일을 커밋해 둬요.

```bash
cd ~/next-cafe
git add .
git commit -m "feat: 로그인과 내 주문 만들기"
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

`/login`에서 `a@example.com`으로 가입하고 아메리카노 2잔을 주문해요. 그다음 다른 브라우저(또는 시크릿 창)를 열어 `owner@example.com`으로 가입해요. 이제부터 먼저 연 창은 손님, 나중에 연 창은 사장님이에요.

### 2. 메뉴 문서 하나 지켜보기

세 번째 터미널을 열어요. `scripts/listen-menu.mjs`를 만들어요. `onSnapshot`의 첫 칸은 지켜볼 대상, 둘째 칸은 바뀔 때마다 불릴 함수예요.

```js
// 메뉴 문서 하나를 지켜보다가 바뀔 때마다 찍어요. 에뮬레이터에 붙어요.
// 실행: node scripts/listen-menu.mjs
import { initializeApp } from "firebase/app";
import {
  getFirestore, connectFirestoreEmulator, doc, onSnapshot,
} from "firebase/firestore";

const app = initializeApp({ projectId: "demo-next-cafe", apiKey: "demo-key" });
const db = getFirestore(app);
connectFirestoreEmulator(db, "127.0.0.1", 8080);

let count = 0;
const stop = onSnapshot(doc(db, "menus", "1"), (snap) => {
  count += 1;
  console.log(`${count}번째 알림: ${snap.get("name")} ${snap.get("price")}원`);
  if (count === 3) {
    stop(); // 구독을 끊어요. 이 뒤로는 문서가 바뀌어도 안 불려요
    console.log("구독을 끊었어요");
  }
});
```

값을 바꾸는 쪽은 `scripts/change-price.mjs`예요. [change-price.mjs](./tools/practice/change-price.mjs)를 열어 그대로 옮겨요. 2강의 seed 스크립트처럼 Admin SDK를 켜고, `update({ price })` 한 줄로 가격만 바꿔요. 이제 지켜보기를 켜요.

```bash
node scripts/listen-menu.mjs
```

네 번째 터미널에서 1번 메뉴의 가격을 세 번 바꿔요. 2강에서 본 `credentials` 경고 한 줄이 같이 찍혀도 괜찮아요.

```bash
node --env-file=.env.local scripts/change-price.mjs 1 4800
node --env-file=.env.local scripts/change-price.mjs 1 5000
node --env-file=.env.local scripts/change-price.mjs 1 5200
```

지켜보던 터미널에는 이렇게 찍혀요. 세 번째 알림에서 `stop()`을 불렀으니 5200원으로 바꿨을 때는 아무것도 찍히지 않아요. 끊은 뒤 1분쯤 지나면 스크립트도 끝나요. 바로 끄려면 `Ctrl+C`를 눌러요. 확인했으면 `node --env-file=.env.local scripts/change-price.mjs 1 4500`으로 가격을 되돌려요.

```
1번째 알림: 아메리카노 4500원
2번째 알림: 아메리카노 4800원
3번째 알림: 아메리카노 5000원
구독을 끊었어요
```

### 3. 손님 화면을 지켜보기로 바꾸기

[components/MyOrders.tsx](./tools/pages/f120/components/MyOrders.tsx)의 import에서 `getDocs`를 `onSnapshot`으로 바꾸고, `useEffect`를 이렇게 고쳐요.

```tsx
useEffect(() => {
  let stopOrders = () => {};
  const stopAuth = onAuthStateChanged(auth, (user) => {
    stopOrders();
    if (!user) {
      setOrders([]);
      return;
    }
    // 보안 규칙이 "내 주문"만 허락하니까 쿼리에도 같은 조건을 넣어요
    const q = query(collection(db, "orders"), where("userId", "==", user.uid));
    // 주문 문서가 바뀔 때마다 이 함수가 다시 불려요
    stopOrders = onSnapshot(
      q,
      (snap) => {
        const list = snap.docs.map((d) => d.data() as MyOrder);
        setOrders(list.sort((a, b) => b.id - a.id));
      },
      (e) => setError(e.message),
    );
  });
  // 화면을 떠나면 두 구독을 모두 끊어요
  return () => {
    stopOrders();
    stopAuth();
  };
}, []);
```

구독이 두 개예요. `onAuthStateChanged`는 로그인 상태를, `onSnapshot`은 주문을 지켜봐요. 계정이 바뀌면 이전 계정의 주문 구독부터 끊고, 화면을 떠나면 둘 다 끊어요.

### 4. 관리자 화면을 지켜보기로 바꾸기

[components/OrderAdmin.tsx](./tools/pages/f120/components/OrderAdmin.tsx)의 `useQuery`를 `useState` 둘과 `useEffect`로 바꿔요.

```tsx
const [orders, setOrders] = useState<Order[]>([]);
const [error, setError] = useState("");

useEffect(() => {
  // 새 주문이 들어오거나 상태가 바뀌면 바로 다시 그려요
  const q = query(collection(db, "orders"), orderBy("id", "desc"));
  return onSnapshot(
    q,
    (snap) => setOrders(snap.docs.map((d) => d.data() as Order)),
    (e) => setError(e.message),
  );
}, []);
```

- `useMutation`은 남기고 `onSuccess`의 `invalidateQueries`는 지워요. 문서가 바뀌면 `onSnapshot`이 받아요.
- 3강에서는 누구나 여는 화면이라 주문한 사람을 뺐어요. 이제 관리자만 보니 `{o.customer} 님 · {o.total}원`으로 되돌려요.
- [app/admin/orders/page.tsx](./tools/pages/f120/app/admin/orders/page.tsx)에서는 미리 받아 두던 코드를 지워요.

```diff
-export default async function AdminOrdersPage() {
-  await connection();
-  const queryClient = new QueryClient();
-  await queryClient.prefetchQuery({
-    queryKey: ["orders"],
-    queryFn: getOrders,
-  });
-
+export default function AdminOrdersPage() {

-      <HydrationBoundary state={dehydrate(queryClient)}>
-        <OrderAdmin />
-      </HydrationBoundary>
+      <OrderAdmin />
```

위쪽 import에서도 `connection`, `@tanstack/react-query`, `getOrders`를 지워요. 사장님 창에서 `/admin/orders`를 열면 주문 대신 빨간 오류가 나와요. 규칙이 아직 남의 주문을 막고 있어요.

### 5. 규칙과 서버가 관리자를 확인하게 하기

`firestore.rules`의 orders 읽기 조건에 관리자를 더해요. 둘 중 하나만 맞아도 되니 괄호로 묶어요. 에뮬레이터는 저장하면 규칙을 다시 읽어요.

```
allow read: if request.auth != null
            && (request.auth.uid == resource.data.userId
                || request.auth.token.admin == true);
```

[lib/auth.ts](./tools/pages/f120/lib/auth.ts)의 `SessionUser`에 `admin: boolean`을 더하고, `getUser()`가 돌려주는 값에도 `admin: decoded.admin === true`를 넣어요. 맨 아래에는 `requireAdmin()`을 더해요.

```ts
// 관리자 작업 앞에서 한 번 더 확인해요
export async function requireAdmin(): Promise<SessionUser> {
  const user = await getUser();
  if (!user?.admin) {
    throw new Error("관리자만 할 수 있어요");
  }
  return user;
}
```

3강의 `proxy.ts`는 쿠키가 있는지만 봤어요. 이번에는 쿠키가 진짜인지, 관리자인지까지 확인해요.

```ts
import { NextResponse, type NextRequest } from "next/server";
import { adminAuth } from "@/lib/firebase/admin";

// 로그인이 필요한 화면 앞에서 세션 쿠키를 확인해요
export async function proxy(request: NextRequest) {
  const session = request.cookies.get("__session")?.value;
  const user = session
    ? await adminAuth.verifySessionCookie(session, true).catch(() => null)
    : null;

  if (!user) {
    return NextResponse.redirect(new URL("/login", request.url));
  }
  if (request.nextUrl.pathname.startsWith("/admin") && user.admin !== true) {
    return new NextResponse("관리자만 볼 수 있어요", { status: 403 });
  }
}

export const config = {
  matcher: ["/my-orders", "/admin/:path*"],
};
```

쓰기도 막아요. 화면 없이 주소로 바로 부를 수 있어서예요.

- [app/admin/actions.ts](./tools/pages/f120/app/admin/actions.ts): `createMenu`, `toggleSoldOut`, `removeMenu`의 첫 줄에 `await requireAdmin();`을 넣어요.
- [app/api/orders/[id]/route.ts](./tools/pages/f120/app/api/orders/%5Bid%5D/route.ts): `PATCH`와 `DELETE`의 맨 앞에서 `getUser()`를 부르고, `admin`이 아니면 403과 `{ error: "관리자만 할 수 있어요" }`를 돌려줘요.

사장님 창에서 `/admin/orders`를 새로 고치면 "관리자만 볼 수 있어요"(403)가 나와요. 아직 표시를 붙이지 않았어요.

### 6. 사장님 계정에 표시 붙이기

`scripts/make-admin.mjs`를 만들어요. 관리자로 바꾸는 버튼을 화면에 두면 누구나 누를 수 있으니, 서버 키를 가진 사람만 스크립트로 해요.

```js
// 가입한 계정 하나를 관리자로 표시해요.
// 실행: node --env-file=.env.local scripts/make-admin.mjs owner@example.com
import { cert, initializeApp } from "firebase-admin/app";
import { getAuth } from "firebase-admin/auth";

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});

const email = process.argv[2];
const user = await getAuth().getUserByEmail(email);
await getAuth().setCustomUserClaims(user.uid, { admin: true });
console.log(`${email} 계정을 관리자로 표시했어요 (uid: ${user.uid})`);
console.log("다시 로그인해야 새 표시가 토큰에 들어가요");
```

```bash
node --env-file=.env.local scripts/make-admin.mjs owner@example.com
```

```
owner@example.com 계정을 관리자로 표시했어요 (uid: 2SxvVtaCaSmqwrVTHFyuZAtYfCbL)
다시 로그인해야 새 표시가 토큰에 들어가요
```

사장님 창을 새로 고쳐도 아직 403이에요. 쿠키에는 로그인할 때의 표시가 들어 있어요. `/`로 가서 로그아웃하고 다시 로그인한 뒤 `/admin/orders`를 열면 주문 관리 화면이 나와요.

### 7. 두 화면 나란히 보기

왼쪽에 사장님의 `/admin/orders`, 오른쪽에 손님 a의 `/my-orders`를 열어요. 왼쪽에서 완료로 바꾸기를 누르면 두 화면이 새로 고치지 않고 같이 완료로 바뀌어요. 손님 a가 새로 주문하면 왼쪽 맨 위에 새 줄이 생겨요. 문서가 바뀌어 두 화면에 닿는 순서는 사이트의 직접 해 보기에서 한 단계씩 넘겨 볼 수 있어요. 에뮬레이터가 없어도 돼요.

### 8. 열려 있던 GET 지우기

관리자 화면이 `onSnapshot`으로 읽으니 `GET /api/orders`는 쓰는 곳이 없어요. 지우기 전에 로그인 없이 불러 봐요. 3강에서 이메일과 uid는 뺐지만 무엇이 몇 잔 팔렸는지는 그대로 보여요.

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:3000/api/orders
curl -s localhost:3000/api/orders
```

```
200
[{"id":1,"items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"완료","createdAt":"2026-12-22T13:24:56.092Z"},{"id":2,"items":[{"menuId":3,"name":"모카","price":5500,"qty":1}],"total":5500,"status":"준비 중","createdAt":"2026-12-22T13:24:57.424Z"}]
```

[app/api/orders/route.ts](./tools/pages/f120/app/api/orders/route.ts)에서 `GET` 함수와 안 쓰게 된 import(`connection`, `getOrders`)를, [lib/order-api.ts](./tools/pages/f120/lib/order-api.ts)에서 `fetchOrders`를 지워요. 첫째 명령을 다시 치면 이제 `405`예요. 그 주소에 GET이 없다는 뜻이에요. `app/api/revalidate` 폴더도 통째로 지워요. 로그인하지 않은 사람도 메뉴와 공지 캐시를 비울 수 있는 주소이고, 메뉴 캐시는 이제 `/admin`의 Action이 `updateTag`로 비워요.

### 9. 손님이 상태를 바꾸려고 하면

손님 a의 브라우저 Console에서 PATCH를 보내 봐요. 403이 와요. 로그아웃하고 보내도 같아요. 로그아웃한 채로 `/admin`을 열면 307로 `/login`에 가요.

```js
const r = await fetch("/api/orders/1", { method: "PATCH", body: JSON.stringify({ status: "완료" }) });
console.log(r.status, await r.text());
```

```
403 {"error":"관리자만 할 수 있어요"}
```

### 10. 메뉴 사진 고르기

[data/menus.ts](./tools/pages/f120/data/menus.ts)에 고를 수 있는 사진 경로 다섯 개를 `MENU_IMAGES`로 적고 끝에 `as const`를 붙여요(21쪽). `addMenu`는 세 번째 인자 `image`를 받아 문서에 넣게 해요.

[app/admin/actions.ts](./tools/pages/f120/app/admin/actions.ts)의 스키마에 `image: z.enum(MENU_IMAGES, "사진을 골라 주세요")`를 더하고, `MenuFormState`와 `values`에도 `image`를 넣어요. [components/MenuForm.tsx](./tools/pages/f120/components/MenuForm.tsx)에는 `name="image"`인 select를 넣어요.

사장님 창의 `/admin`에서 바닐라 라떼 5500원에 라떼 사진을 골라 메뉴 추가를 눌러요. "바닐라 라떼 메뉴를 추가했어요"가 나오고 `/menu` 맨 아래에 라떼 그림 카드가 생겨요. 개발자 도구로 option의 값을 `/images/ghost.jpg`로 바꾸고 보내면 "사진을 골라 주세요"와 "입력한 내용을 확인해 주세요"가 나와요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `onSnapshot(doc(db, "menus", "1"), (snap) => {})` | 문서 하나를 지켜보고, 끊는 함수를 돌려줘요 |
| `onSnapshot(q, 성공 함수, 오류 함수)` | 쿼리 결과를 지켜봐요. 규칙에 막히면 오류 함수가 불려요 |
| `return () => { stopOrders(); stopAuth(); };` | 화면을 떠날 때 두 구독을 끊어요 |
| `query(collection(db, "orders"), orderBy("id", "desc"))` | 모든 주문을 번호가 큰 순서로 지켜봐요(관리자) |
| `where("userId", "==", user.uid)` | 규칙과 같은 조건으로 내 주문만 지켜봐요(손님) |
| `\|\| request.auth.token.admin == true` | 규칙에서 관리자 표시가 있는 사람에게 읽기를 열어요 |
| `getAuth().setCustomUserClaims(user.uid, { admin: true })` | 계정에 관리자 표시를 붙여요 |
| `await user.getIdToken(true)` | 아직 쓸 수 있는 토큰이 있어도 새로 받아요 |
| `await requireAdmin()` | Server Action 첫 줄에서 관리자인지 확인해요 |
| `image: z.enum(MENU_IMAGES, "사진을 골라 주세요")` | 목록에 있는 사진 경로만 받아요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 새로 고쳐야 바뀌어요 | `getDocs`가 남아 있어요 | `onSnapshot`으로 바꿨는지 봐요 |
| 알림이 여러 번 불려요(`console.log`가 겹쳐 찍혀요) | `useEffect`가 끊는 함수를 돌려주지 않아요. 화면을 떠나도 구독이 남아요 | `return () => { stopOrders(); stopAuth(); };` |
| `관리자만 볼 수 있어요` (`/admin/orders` 403, `make-admin` 뒤에도) | `__session` 쿠키는 로그인할 때의 표시를 가져요 | 로그아웃하고 다시 로그인해요 |
| `permission-denied` · `Property userId is undefined on object. for 'list' @ L18` (모든 주문) | 토큰에 `admin`이 없어요. 또는 규칙에 `token.admin` 줄이 없어요 | 다시 로그인하거나 `getIdToken(true)`, 규칙을 확인해요 |
| `Property userId is undefined on object. for 'list' @ L18` (내 주문) | 쿼리에 `where("userId", ...)`가 없어요. 규칙은 거르개가 아니에요 | 쿼리에 규칙과 같은 조건을 넣어요 |
| `{"error":"관리자만 할 수 있어요"}` (PATCH 403) | 관리자가 아닌 세션이에요 | 관리자 계정으로 로그인해요 |
| `405` (GET `/api/orders`) | 4강에서 GET을 지웠어요 | 주문 목록은 `onSnapshot`으로 읽어요 |
| `사진을 골라 주세요` | `MENU_IMAGES`에 없는 경로예요 | 목록과 `public/images`의 파일 이름을 맞춰요 |

에뮬레이터는 `Property userId is undefined on object. for 'list' @ L18`처럼 규칙의 몇째 줄에서 막혔는지 알려 줘요. 클라우드 프로젝트의 오류 글은 이보다 짧아요.

---

<!-- curriculum:nav -->

[← 이전: Firebase 3강 · 로그인 (Auth)](../119-firebase-auth) · [커리큘럼](../README.md) · [다음: FastAPI 1강 · 예외 처리, 파일, 타입 힌트 →](../129-python-errors-files)

<!-- /curriculum:nav -->
