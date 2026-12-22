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
- `.env.local`에는 2강의 서비스 계정 값(`FIREBASE_PROJECT_ID`, `FIREBASE_CLIENT_EMAIL`, `FIREBASE_PRIVATE_KEY`)과 에뮬레이터 주소(`FIRESTORE_EMULATOR_HOST`, `FIREBASE_AUTH_EMULATOR_HOST`), 1강의 `NEXT_PUBLIC_FIREBASE_*` 값이 있어요.
- 에뮬레이터는 1강에서 배운 대로 `npx firebase emulators:start --project demo-next-cafe`로 켜요. Firestore 8080, Auth 9099, Emulator UI 4000이에요.
- 테스트 계정은 사장님 `owner@example.com`, 손님 `a@example.com`, 직원 `staff@example.com`이에요. 셋 다 `/login`에서 가입해요.
- Next.js 17강의 `refetchInterval`과 Next.js 18강의 `useMutation`, `invalidateQueries`를 기억하면 비교가 쉬워요.
- 다루지 않아요: Cloud Storage(Blaze 요금제가 필요해요), Cloud Functions, 푸시 알림(FCM), 오프라인 저장 켜기, `admin` 표시를 빼는 스크립트, Realtime Database.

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

```tsx
// components/MyOrders.tsx (useEffect 부분)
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

- 구독이 두 개예요. `onAuthStateChanged`는 로그인 상태를, `onSnapshot`은 주문을 지켜봐요. 계정이 바뀌면 이전 계정의 주문 구독부터 끊고, 화면을 떠나면 둘 다 끊어요.
- `getDocs`는 `await`로 기다리고 `try`로 오류를 잡았어요. `onSnapshot`은 바로 돌아오니 오류는 셋째 칸의 함수로 받아요.

```tsx
// components/OrderAdmin.tsx (useEffect 부분)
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

```
// firestore.rules (orders 부분)
match /orders/{id} {
  allow read: if request.auth != null
              && (request.auth.uid == resource.data.userId
                  || request.auth.token.admin == true);
  allow write: if false;
}
```

- `request.auth.token`은 로그인한 사람의 ID 토큰에 든 값이에요. `admin`은 Firebase가 미리 정한 칸이 아니라 우리가 계정에 붙이는 표시이고, 이런 표시를 커스텀 클레임이라고 불러요.
- 표시는 `scripts/make-admin.mjs`가 Admin SDK의 `setCustomUserClaims`로 붙여요. 표시는 다음에 새 ID 토큰이 나올 때 실리고, 3강의 `__session` 쿠키는 로그인할 때의 표시를 그대로 가져요. 그래서 표시를 붙인 뒤에는 다시 로그인해요.
- 관리자 확인은 세 군데에서 해요. 화면은 `proxy.ts`가 403 "관리자만 볼 수 있어요"로 막고, Server Action 셋(메뉴 추가, 품절, 삭제)은 첫 줄의 `requireAdmin()`이, 주문 PATCH와 DELETE는 403 JSON으로 막아요. 브라우저가 직접 읽는 주문은 규칙이 지켜요.

```ts
// lib/auth.ts (더한 부분)
// 관리자 작업 앞에서 한 번 더 확인해요
export async function requireAdmin(): Promise<SessionUser> {
  const user = await getUser();
  if (!user?.admin) {
    throw new Error("관리자만 할 수 있어요");
  }
  return user;
}
```

- 메뉴 사진은 Storage에 올리지 않아요. Cloud Storage for Firebase는 2024년 9월에 발표된 변경으로 이제 Blaze 요금제에서만 쓸 수 있고(1강), 이 과정은 무료 Spark 요금제로 끝까지 가요. `data/menus.ts`의 `MENU_IMAGES` 다섯 경로 가운데 하나를 고르고, 메뉴 문서에는 `/images/latte.jpg` 같은 경로만 적어요.

## 실습

1. 가장 작은 예제부터 해요. 이 폴더의 `tools/practice/listen-menu.mjs`와 `change-price.mjs`를 `~/next-cafe/scripts/`에 복사해요. 에뮬레이터를 켜고 2강의 `seed-menus.mjs`로 메뉴를 넣어 둔 상태에서, 터미널 1에서 지켜보기를 켜요.

```bash
node scripts/listen-menu.mjs
```

2. 터미널 2에서 1번 메뉴의 가격을 세 번 바꿔요. 2강에서 본 `credentials` 경고 한 줄이 같이 찍혀도 괜찮아요.

```bash
node --env-file=.env.local scripts/change-price.mjs 1 4800
node --env-file=.env.local scripts/change-price.mjs 1 5000
node --env-file=.env.local scripts/change-price.mjs 1 5200
```

```
1번 메뉴를 4800원으로 바꿨어요
1번 메뉴를 5000원으로 바꿨어요
1번 메뉴를 5200원으로 바꿨어요
```

터미널 1에는 이렇게 찍혀요. 세 번째 알림에서 `stop()`을 불렀으니 5200원으로 바꿨을 때는 아무것도 찍히지 않아요.

```
1번째 알림: 아메리카노 4500원
2번째 알림: 아메리카노 4800원
3번째 알림: 아메리카노 5000원
구독을 끊었어요
```

3. `components/MyOrders.tsx`의 `getDocs`를 핵심 개념의 `onSnapshot`으로 바꾸고, `components/OrderAdmin.tsx`의 `useQuery`를 `onSnapshot`으로 바꿔요. `useMutation`은 남기고 `onSuccess`의 `invalidateQueries`는 지워요. `/admin/orders`의 `page.tsx`에서 `prefetchQuery`와 `HydrationBoundary`도 지워요. 3강에서는 누구나 여는 화면이라 주문한 사람을 뺐어요. 이제 규칙이 관리자에게만 모든 주문을 내주니 `{o.customer} 님 · {o.total}원`으로 되돌려요.
4. `firestore.rules`의 orders 읽기 조건에 `|| request.auth.token.admin == true`를 더해요. 에뮬레이터는 저장하면 규칙을 다시 읽어요.
5. `scripts/make-admin.mjs`를 만들고 사장님 계정에 표시를 붙여요.

```bash
node --env-file=.env.local scripts/make-admin.mjs owner@example.com
```

```
owner@example.com 계정을 관리자로 표시했어요 (uid: 2SxvVtaCaSmqwrVTHFyuZAtYfCbL)
다시 로그인해야 새 표시가 토큰에 들어가요
```

6. `lib/auth.ts`에 `admin`과 `requireAdmin()`을 더하고, `proxy.ts`가 `verifySessionCookie`로 쿠키를 확인해 `/admin`에서 `admin`이 없으면 403을 돌려주게 해요. matcher는 `["/my-orders", "/admin/:path*"]`예요. 사장님으로 `/admin/orders`를 열면 "관리자만 볼 수 있어요"(403)가 나와요. 5번 뒤에 새로 고쳐도 403이에요. 로그아웃하고 다시 로그인하면 200이 되고 주문 관리 화면이 나와요.
7. 창 두 개를 나란히 열어요. 왼쪽은 사장님의 `/admin/orders`, 오른쪽은 손님 a의 `/my-orders`예요. 왼쪽에서 완료로 바꾸기를 누르면 두 화면이 새로 고치지 않고 같이 완료로 바뀌어요. 손님 a가 새로 주문하면 왼쪽 맨 위에 새 줄이 생겨요.
8. `app/api/orders/route.ts`에서 GET과 `lib/order-api.ts`의 `fetchOrders`를 지워요. 관리자 화면이 `onSnapshot`으로 읽으니 쓰는 곳이 없어요. 지우기 전에는 로그인하지 않아도 모든 주문이 나와요. 3강에서 이메일과 uid는 뺐지만 무엇이 몇 잔 팔렸는지는 그대로 보여요.

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:3000/api/orders
curl -s localhost:3000/api/orders
```

```
200
[{"id":1,"items":[{"menuId":1,"name":"아메리카노","price":4500,"qty":2}],"total":9000,"status":"완료","createdAt":"2026-12-22T13:24:56.092Z"},{"id":2,"items":[{"menuId":3,"name":"모카","price":5500,"qty":1}],"total":5500,"status":"준비 중","createdAt":"2026-12-22T13:24:57.424Z"}]
```

지운 뒤에는 같은 주소에 GET이 없어요.

```
405
```

9. 손님 a로 로그인한 브라우저의 Console에서 주문 상태를 바꾸는 PATCH를 보내 봐요. 상태 코드 403과 아래 본문이 와요. 로그아웃하고 보내도 같아요. 로그아웃한 채로 `/admin`을 열면 307로 `/login`에 가요.

```js
const r = await fetch("/api/orders/2", {
  method: "PATCH",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ status: "완료" }),
});
console.log(r.status, await r.text());
```

```
{"error":"관리자만 할 수 있어요"}
```

10. `data/menus.ts`에 `MENU_IMAGES`를 `as const`로 적고, `app/admin/actions.ts`의 스키마에 `image: z.enum(MENU_IMAGES, "사진을 골라 주세요")`를 더해요. `MenuForm`에 `name="image"`인 select를 넣고, 바닐라 라떼 5500원에 라떼 사진을 골라 메뉴 추가를 눌러요. "바닐라 라떼 메뉴를 추가했어요"가 나오고 `/menu` 맨 아래에 라떼 그림 카드가 생겨요. 개발자 도구로 select에 `/images/ghost.jpg`를 끼워 넣고 보내면 "사진을 골라 주세요"와 "입력한 내용을 확인해 주세요"가 나와요.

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
| `node --env-file=.env.local scripts/make-admin.mjs owner@example.com` | 표시 붙이는 스크립트를 실행해요 |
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

## 자료

아래 문서를 2026-12-17에 읽고 슬라이드와 이 문서에 옮겼어요.

| 내용 | 문서 | 읽은 날 |
| --- | --- | --- |
| `onSnapshot`의 첫 호출은 지금 내용으로 바로 오고, 내용이 바뀔 때마다 다시 불려요. 돌려받은 함수로 끊어요 | [Get realtime updates with Cloud Firestore](https://firebase.google.com/docs/firestore/query-data/listen) | 2026-12-17 |
| 리스너는 결과에 문서가 추가되거나 바뀔 때마다 읽기 1번, 오프라인 저장을 켠 리스너가 30분 넘게 끊기면 새 쿼리로 세요, 결과가 없어도 쿼리마다 읽기 1번 | [Understand Cloud Firestore billing](https://firebase.google.com/docs/firestore/pricing) (2026-12-14 갱신본) | 2026-12-17 |
| 커스텀 클레임은 1000바이트까지, 다음 새 ID 토큰에 실려요, `getIdToken(true)`로 새로 받아요, 접근 권한에만 써요 | [Control access with custom claims and security rules](https://firebase.google.com/docs/auth/admin/custom-claims) (2026-12-14 갱신본) | 2026-12-17 |
| 세션 쿠키는 ID 토큰과 같은 클레임을 가져요, 유효 기간은 5분~2주 | [Manage session cookies](https://firebase.google.com/docs/auth/admin/manage-cookies) | 2026-12-17 |
| 보안 규칙은 거르개가 아니에요. 쿼리는 전부 되거나 전부 막혀요 | [Securely query data](https://firebase.google.com/docs/firestore/security/rules-query) | 2026-12-17 |
| Spark의 하루 무료 한도: 읽기 50,000, 쓰기 20,000 | [Firebase pricing](https://firebase.google.com/pricing) | 2026-12-17 |
| Cloud Storage for Firebase는 기본 버킷도 Blaze 요금제가 필요해요 | [FAQs about changes to Cloud Storage for Firebase announced in September 2024](https://firebase.google.com/docs/storage/faqs-storage-changes-announced-sept-2024) | 2026-12-17 |

24쪽의 하루 216,000번과 90번은 잰 값이 아니라 요금 문서의 규칙으로 한 계산이에요(관리자 화면 하나를 10시간, 주문 30개). Manage session cookies와 Securely query data 문서에는 갱신 날짜가 보이지 않았어요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json          장 순서와 파트 구분
  *.html             한 장에 한 파일 (1920x1080, 발표자 노트는 <aside>)
tools/
  pages/f119/        3강 끝 모양의 파일 (git show f119:<파일>)
  pages/f120/        4강 끝 모양의 파일 (git show f120:<파일>)
  pages/poll|count|leak|nofilter/   variants를 덮어쓴 파일 (슬라이드에 보여 주는 용도)
  variants/          실험용으로 태그 위에 덮어쓰는 파일
    poll/            3강 OrderAdmin에 refetchInterval: 5000
    count/           4강 MyOrders 알림 함수에 console.log("주문 알림", …)
    leak/            count에서 정리 함수를 뺀 것
    nofilter/        4강 MyOrders 쿼리에서 where를 뺀 것
  practice/          listen-menu.mjs, change-price.mjs (2파트 실습 파일)
  capture/
    use.sh           클론을 태그로 맞추고 포트를 4강용으로 바꾼 뒤 variants를 덮어써요
    srv.sh           next dev(3120)와 에뮬레이터를 켜고 꺼요
    cap.mjs          Playwright로 두 브라우저를 열어 화면, 시간, 상태 코드를 받아요
    curl.sh          GET /api/orders의 curl 명령과 출력을 그대로 적어요
    claim-token.mjs  직원 계정 토큰의 admin 값과 permission-denied를 웹 SDK로 확인해요
    mini.mjs         listen-menu와 change-price를 시간과 함께 실행해요
    touch-order.mjs  Admin SDK로 주문 하나의 상태를 바꿔요 (구독 수 세기 실험)
    run.sh           위 순서를 처음부터 끝까지 돌려요
  collect.py         캡처 폴더를 out/res.json, out/shots/로 모으고 pages/를 만들어요
  out/res.json       슬라이드에 넣은 실제 출력
  out/shots/         슬라이드에 넣은 실제 화면
  out/pending_shots.json   콘솔 화면 자리 목록
  base.py, gen.py    편집기, 브라우저, 터미널, 규칙 카드 그림
  slides.py          장 내용
firebase-realtime-slides.html   배포용 HTML
firebase-realtime-slides.pdf    슬라이드 PDF (Git에 올리지 않아요)
```

- 코드는 next-cafe 저장소의 태그 `f119`에서 시작해 `f120`에서 끝나요. `git diff f119 f120`이 이 챕터의 코드 전부예요. 새로 생긴 파일은 `scripts/make-admin.mjs`이고, 고친 파일은 `components/MyOrders.tsx`, `components/OrderAdmin.tsx`, `app/admin/orders/page.tsx`, `app/api/orders/route.ts`, `app/api/orders/[id]/route.ts`, `lib/order-api.ts`, `lib/auth.ts`, `proxy.ts`, `firestore.rules`, `data/menus.ts`, `app/admin/actions.ts`, `components/MenuForm.tsx`예요. `listen-menu.mjs`와 `change-price.mjs`는 태그에 없는 실습 파일이라 `tools/practice/`에 따로 뒀어요.
- 출력은 firebase 13.5.1(웹 SDK), firebase-admin 14.7.0, firebase-tools 16.0.0의 Emulator Suite, Next.js 16.5.1, Node.js v26.14.0에서 받았어요. 실제 Firebase 프로젝트와 Google 계정은 쓰지 않았어요(프로젝트 아이디 `demo-next-cafe`).
- 다른 챕터와 같은 컴퓨터에서 찍느라 포트를 바꿔서 띄웠어요. next dev 3120, Firestore 8380, websocket 9180, Auth 9399, Emulator UI 4300이에요. `collect.py`가 출력에 남은 포트를 수업 기본값 3000, 8080, 9099, 4000으로 바꿔 적었어요. 슬라이드의 주소 표시줄도 기본값으로 그렸어요.
- 콘솔 화면 두 장(20쪽 `console-storage-blaze.png`, 30쪽 `console-firestore-usage.png`)은 실제 Google 계정이 필요해서 점선 칸(콘솔 화면 자리)으로 뒀어요. 무엇을 어디서 찍는지는 `tools/out/pending_shots.json`에 있어요.
- 시간(2.18초, 2.19초, 27ms, 13ms, 4.4초, 4.5초, 1.0초, 60초에 11번)은 Playwright로 띄운 브라우저 둘을 한 컴퓨터에서 돌려 잰 값이에요. 버튼을 누르거나 주문 요청이 끝난 때부터 글자가 화면에 나타난 때까지예요. 한 번 잰 값이라 돌릴 때마다 조금씩 달라요.
- 25쪽의 1번과 12번은 `count`, `leak` 변형에서 손님 a로 메뉴와 내 주문을 다섯 번 오간 뒤 `touch-order.mjs`로 주문 하나를 바꾸고, 그 뒤에 찍힌 "주문 알림" 줄을 센 값이에요. 개발 모드(StrictMode)라 정리 함수가 없으면 들어올 때마다 구독이 2개씩 남아요.
- 테스트 계정은 에뮬레이터에만 있는 `owner@example.com`, `a@example.com`, `staff@example.com`이에요. 비밀번호는 저장소에 두지 않고 실행할 때 `TEST_PW`로 넘겨요. 화면의 uid는 에뮬레이터가 만든 값이에요.
- `.env.local`의 비공개 키는 덱과 README에 넣지 않았어요. `collect.py`가 출력에 키나 토큰이 섞이면 `-----BEGIN PRIVATE KEY-----\nMIIE…`처럼 가려요.
- `make-admin.mjs`는 표시를 붙이기만 해요. 빼는 스크립트는 태그에 없어요. 표시를 빼도 이미 만든 세션 쿠키는 만료될 때까지(3강에서 만든 쿠키는 5일) 옛 표시를 가져요.
- 이 환경은 Google Fonts에 닿지 않아 next dev는 Next.js 18강의 `fontmock.js`를 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 넘겨 글꼴 응답만 흉내 냈어요.

```bash
# 1. 출력과 화면을 처음부터 다시 받아요 (챕터 폴더에서, 클론은 /home/claude/w/r120)
TEST_PW=… bash tools/capture/run.sh
# 2. 캡처 폴더를 res.json, shots/, pages/로 모아요 (포트를 기본값으로 바꾸고 키를 가려요)
python3 tools/collect.py /home/claude/w/cap120 /home/claude/w/r120
# 3. 장 만들기와 검사
python3 tools/gen.py slides
node ../tools/build_player.js slides firebase-realtime-slides.html
node ../tools/export.js slides firebase-realtime-slides.pdf
node ../tools/check.js slides /home/claude/review/120check
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-realtime-slides.html /home/claude/review/120
```

- `run.sh`는 `use.sh`로 태그를 바꿔 가며 `cap.mjs`의 단계(signups, why119, get119, poll119, f120, count, nofilter, emuui)를 차례로 부르고, 끝나면 dev 서버와 에뮬레이터를 끄고 클론을 `f120`으로 되돌려요. 단계 하나만 다시 받을 때는 `use.sh`, `srv.sh emu <로그>`, `srv.sh dev <로그>`를 먼저 부르고 `node tools120/capture/cap.mjs <단계>`를 클론에서 실행해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Firebase 3강 · 로그인 (Auth)](../119-firebase-auth) · [커리큘럼](../README.md) · [다음: FastAPI 1강 · 예외 처리, 파일, 타입 힌트 →](../129-python-errors-files)

<!-- /curriculum:nav -->
