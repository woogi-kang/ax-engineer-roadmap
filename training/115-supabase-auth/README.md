# Supabase 3강 · 로그인과 사용자별 데이터

> Next.js 19강의 `/cart`는 이름 칸 하나로 주문을 받아서, 이름이 같으면 누구 주문인지 가릴 수 없어요. 주문은 프로젝트 안 `data/orders.json`에 쌓여서 배포한 뒤에는 서버끼리 나눠 쓰지도 못해요. 이번에는 Supabase Auth로 이메일 가입과 로그인을 붙이고, 주문을 Supabase의 `orders` 표로 옮겨요. 누가 주문했는지는 폼이 아니라 로그인 토큰에서 꺼내고, `/my-orders`에서는 내 주문만 보여요. 마지막으로 관리 화면과 주문 API를 사장님 계정만 쓰게 막아요. 로그인은 `@supabase/supabase-js`와 `@supabase/ssr`이 맡고, 표는 2강처럼 서버의 `pg`로 읽고 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/115-supabase-auth/supabase-auth-slides.html) · [PDF 받기](https://axroadmap.com/decks/115-supabase-auth/supabase-auth-slides.pdf) | [Supabase 2강 · 데이터베이스 사용하기](../114-supabase-database) | [Supabase 4강 · 파일 저장소 (Storage)](../116-supabase-storage) |

<!-- /curriculum:top -->

## 학습 목표

- `@supabase/supabase-js`와 `@supabase/ssr`을 설치하고 `.env.local`에 `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`를 넣을 수 있어요.
- `DATABASE_URL`(서버만 읽는 비밀 값), publishable 키(브라우저에 보여도 되는 값), secret 키(이번에는 쓰지 않는 값)의 차이를 말할 수 있어요.
- `lib/supabase/server.ts`, `lib/supabase/proxy.ts`, 프로젝트 맨 위 `proxy.ts`가 각각 무슨 일을 하는지 설명할 수 있어요.
- Next.js 11강의 Server Action과 Next.js 12강의 `useActionState`로 가입, 로그인, 로그아웃 폼을 만들 수 있어요.
- 서버에서 지금 누구인지 알 때 `getSession`이 아니라 `getClaims`를 쓰는 까닭을 말할 수 있어요.
- `orders` 표를 만들고 `data/orders.ts`를 `pg`로 바꿔서, 로그인한 사람의 주문만 넣고 읽을 수 있어요.
- `user_id`를 폼으로 받으면 왜 안 되는지 실제 장면으로 설명할 수 있어요.
- `lib/auth.ts`의 `isAdmin`으로 관리 화면, 주문 API, Server Action을 사장님 계정만 쓰게 막고, 쿠키 없는 `curl`에 401이 오는지 확인할 수 있어요.
- publishable 키로 부른 Data API가 표 권한과 RLS 가운데 어느 쪽에서 막혔는지 응답을 보고 말할 수 있어요.

## 시작하기 전에

- 2강의 끝 상태를 써요. `~/next-cafe`에 `lib/db.ts`(`pg`의 `Pool`), `data/menus.ts`, `.env.local`의 `DATABASE_URL`이 있고, Supabase에는 `menus` 표(RLS 켬, 정책 없음)가 있어요. 주문은 아직 `data/orders.json`에 있어요.
- Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`, Next.js 10강의 Vercel 환경 변수, Next.js 11강의 Server Action, Next.js 12강의 `useActionState`를 배운 것으로 써요. 바로 앞 강의가 아니어도 Next.js 11강과 12강이 꼭 필요해요.
- 실습 계정은 예시 주소 `a@example.com`, `b@example.com`으로 만들어요. 진짜 이메일이나 개인 정보는 쓰지 않아요.
- 클라우드 프로젝트로 할 때는 Authentication의 Sign In / Providers에서 Email을 펼치고 Confirm email을 먼저 꺼요(6파트). 켜 두면 기본 메일 발송 한도에 걸리고, 예시 주소로는 메일을 받을 수 없어요.
- 슬라이드의 화면과 출력은 로컬 Supabase 스택(`npx supabase start`)으로 찍었어요. 클라우드 프로젝트에서도 같은 순서로 따라 하면 돼요.
- 지금은 `/orders`(주문 현황), `/admin`(관리), `/api/orders`(주문 API)가 누구에게나 열려 있어요. **실습 7에서 막기 전에는 배포하지 않아요.** 실습에서는 `a@example.com`이 사장님, `b@example.com`이 손님이에요.
- 다루지 않아요: 소셜 로그인, 비밀번호 재설정, 매직 링크, 2단계 인증, 사장님이 여러 명일 때 쓰는 역할 표, RLS 정책 만들기, 브라우저에서 표를 직접 읽는 코드.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 이름이 같은 두 주문, 프로젝트 안 파일에 쌓이는 `orders.json`, 로그인은 supabase-js이고 주문 표는 pg라는 큰 그림 |
| 2 · 가장 작은 예제 | 6~14 | 패키지 둘 설치, `.env.local`의 두 값과 `.env.example`, 보여도 되는 키와 숨기는 키, `server.ts`, `lib/supabase/proxy.ts`, 맨 위 `proxy.ts`와 307, Server Action 셋, `LoginForm`의 `formAction`, 첫 가입 |
| 3 · 하나씩 보기 | 15~25 | `UserMenu`, 쿠키 속 토큰, `getClaims`와 `getSession`, `db/orders.sql`, `data/orders.ts`의 읽기와 추가, 상태 바꾸기와 지우기, `/cart`의 로그인 확인, a와 b의 내 주문, 표 전체와 사장님 확인(`isAdmin`, 401과 403), 브라우저용 API로 부른 `orders`(예상 문제), 역할 나누기 |
| 4 · Next.js 19강과 비교 | 26~28 | Next.js 19강과 3강의 주문과 관리 화면, `user_id`를 폼으로 받았을 때, 토큰에서 꺼낼 때 |
| 5 · 오류와 함정 | 29~32 | 로그인 화면의 영어 메시지, `connection()`을 뺀 `Date.now()` 오류, `app` 안에 둔 `proxy.ts`, 두 값을 빼먹은 500 |
| 6 · 실제 상황 | 33~35 | 메일 확인을 켠 흐름(로컬 Mailpit), 클라우드의 Confirm email과 메일 한도, 사장님 확인 뒤에 운영용 프로젝트로 하는 Vercel 배포 |
| 정리 | 36~38 | 막힐 때 보는 표, 오늘 배운 것, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant N as Next 서버
    participant A as Supabase Auth
    participant D as orders 표
    B->>N: 이메일과 비밀번호<br/>(Server Action)
    N->>A: 로그인
    A-->>N: 토큰
    N-->>B: 쿠키 (토큰)
    Note over B,N: 다음 요청마다 쿠키가 따라가요
    B->>N: 쿠키와 함께 page 요청
    N->>A: proxy.ts: getClaims,<br/>토큰 새로 고침
    N->>D: page, Server Action:<br/>data/orders.ts와<br/>pg로 읽고 쓰기
```

역할은 이렇게 나눠요.

| 무엇 | 누가 | 쓰는 값 |
| --- | --- | --- |
| 가입, 로그인, 로그아웃, 지금 누구인지 | `@supabase/ssr`의 `createServerClient` | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` |
| `orders`, `menus` 표 읽기와 쓰기 | 서버의 `pg` (`lib/db.ts`) | `DATABASE_URL` (서버만, `NEXT_PUBLIC_` 없음) |
| 모든 주문 보기, 주문 상태와 메뉴 바꾸기 | 서버의 `lib/auth.ts`가 사장님인지 먼저 확인 | `ADMIN_USER_ID` (서버만) |
| 브라우저에서 Data API로 표 부르기 | 쓰지 않아요 | 표 권한이 없으면 오류, 있어도 정책이 없어서 `[]`가 와요 |

- `DATABASE_URL`에는 데이터베이스 비밀번호가 들어 있어요. 서버만 읽고 `NEXT_PUBLIC_`을 붙이지 않아요. `pg`는 `postgres` 역할로 붙어서 RLS를 거치지 않아요. 그래서 누가 무엇을 읽는지는 서버 코드가 `where user_id = $1`로 정해요.
- publishable 키는 Supabase Auth와 Data API에 붙는 공개 값이에요. 브라우저에 보여도 돼요. 이 키로는 표 권한(`GRANT`)을 준 표만, 그 안에서도 RLS 정책이 허락한 줄만 보여요. 정책이 없는 `orders`는 한 줄도 보이지 않아요.
- secret 키는 RLS를 건너뛰는 관리용 값이에요. 로그인에는 필요 없고, 서버에서는 이미 `pg`가 표를 다루니 이번에는 넣지 않아요.

`getClaims`는 토큰의 서명을 확인한 뒤 claims를 돌려줘요. `getSession`은 쿠키에 적힌 값을 그대로 믿어서, 서버에서 사람을 확인하는 데 쓰면 안 돼요. 서버에서 `getSession`의 `user`를 꺼내면 dev 터미널에 `Using the user object as returned from supabase.auth.getSession() ... could be insecure!`로 시작하는 경고가 실제로 찍혀요.

## 실습

### 1. 패키지 설치

```bash
cd ~/next-cafe
npm install @supabase/supabase-js @supabase/ssr
```

`added 15 packages, and audited 425 packages in 2s`처럼 나오면 됐어요. 설치 중에 `npm warn ERESOLVE` 경고가 몇 줄 보일 수 있어요. eslint 쪽 경고라 그대로 둬요.

### 2. `.env.local`과 `.env.example`

Supabase 대시보드의 Connect 창에서 Framework 탭을 열고 Next.js와 App Router를 고르면 두 값이 보여요. `.env.local`에 2강의 `DATABASE_URL` 아래로 더해요.

```dotenv
NEXT_PUBLIC_SUPABASE_URL=https://[PROJECT-REF].supabase.co
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
```

`.env.example`에도 위 두 줄을 그대로 적어 둬요. 진짜 값은 넣지 않고, 다음 사람이 이름을 복사해 갈 수 있게요. `.env.local`을 고친 뒤에는 `npm run dev`를 껐다 켜요.

### 3. 서버용 Supabase와 두 `proxy.ts`

오늘 새로 만들거나 고치는 파일은 [src](./src)에서 받아요. 실습 7까지 끝낸 모양이라, `lib/supabase/proxy.ts`만 지금 단계의 코드를 아래에 따로 적었어요.

- [lib/supabase/server.ts](./src/lib/supabase/server.ts): 서버에서 쓰는 Supabase를 만드는 `createClient`예요. 맨 앞의 `await connection()`을 빼먹지 않아요.
- [proxy.ts](./src/proxy.ts): 프로젝트 맨 위, `package.json` 옆에 둬요. `updateSession`을 부르고, `matcher`로 그림 파일과 `_next`의 정적 파일만 빼요. Next 16에서는 예전 `middleware.ts`의 새 이름이에요.
- `lib/supabase/proxy.ts`: 요청의 쿠키로 Supabase를 만들고 `getClaims`를 불러 토큰을 새로 고쳐요. 로그인하지 않았는데 `/my-orders`로 오면 `/login`으로 보내요.

```ts
import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";

export async function updateSession(request: NextRequest) {
  let supabaseResponse = NextResponse.next({ request });

  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return request.cookies.getAll();
        },
        setAll(cookiesToSet, headers) {
          cookiesToSet.forEach(({ name, value }) =>
            request.cookies.set(name, value),
          );
          supabaseResponse = NextResponse.next({ request });
          cookiesToSet.forEach(({ name, value, options }) =>
            supabaseResponse.cookies.set(name, value, options),
          );
          Object.entries(headers).forEach(([key, value]) =>
            supabaseResponse.headers.set(key, value),
          );
        },
      },
    },
  );

  // createServerClient와 getClaims 사이에는 다른 코드를 넣지 않아요.
  const { data } = await supabase.auth.getClaims();
  const user = data?.claims;

  if (!user && request.nextUrl.pathname.startsWith("/my-orders")) {
    const url = request.nextUrl.clone();
    url.pathname = "/login";
    return NextResponse.redirect(url);
  }

  return supabaseResponse;
}
```

`setAll`은 새로 받은 토큰을 두 곳에 적어요. `request.cookies`에 적으면 이번에 그릴 페이지가 새 토큰을 읽고, `supabaseResponse.cookies`에 적으면 브라우저가 새 토큰을 저장해요. 비워 둬도 오류는 나지 않아요. 대신 브라우저에 옛 토큰이 남아서 나중에 로그인이 풀릴 수 있어요.

로그인하지 않고 불러 보면 proxy가 페이지보다 먼저 돌려보내요.

```bash
curl -si http://localhost:3000/my-orders | head -2
```

```
HTTP/1.1 307 Temporary Redirect
location: /login
```

### 4. 로그인 화면

- [app/login/actions.ts](./src/app/login/actions.ts): `"use server"` 파일에 `signUp`, `signIn`, `signOut` 세 Action을 둬요. 오류가 나면 `{ message: error.message }`를 돌려주고, 성공하면 `revalidatePath("/", "layout")` 뒤에 `/my-orders`로 보내요. 로그아웃은 `/login`으로 보내요.
- [components/LoginForm.tsx](./src/components/LoginForm.tsx): Next.js 12강처럼 `useActionState`를 두 번 쓰고, 로그인 버튼과 가입하기 버튼에 각각 `formAction`을 달아요. 폼은 하나인데 버튼마다 다른 Action이 불려요. [app/login/page.tsx](./src/app/login/page.tsx)가 이 폼을 보여 줘요.
- [components/UserMenu.tsx](./src/components/UserMenu.tsx): `getClaims`의 `email`이 있으면 이메일과 로그아웃 버튼을, 없으면 로그인 링크를 보여 줘요. [app/layout.tsx](./src/app/layout.tsx)의 메뉴 줄에 `내 주문` 링크와 `<Suspense fallback={null}><UserMenu /></Suspense>`를 더해요.

`/login`에서 `a@example.com`과 6자 이상 비밀번호로 가입하면 바로 로그인되고 `/my-orders`로 가요. 그 화면은 실습 6에서 만들어서 지금은 404 화면("없는 주소예요.")이 나와요. 위쪽 메뉴에 이메일과 로그아웃 버튼이 보이면 로그인된 거예요.

### 5. 주문 표와 `data/orders.ts`

Supabase SQL Editor에 `db/orders.sql`을 붙여 넣고 Run을 눌러요.

```sql
create table orders (
  id integer generated always as identity primary key,
  user_id uuid references auth.users (id) on delete set null,
  customer text not null,
  items jsonb not null,
  total integer not null,
  status text not null default '준비 중' check (status in ('준비 중', '완료')),
  created_at timestamptz not null default now()
);

-- menus처럼 브라우저용 API로는 못 읽게 막아 둬요.
alter table orders enable row level security;
```

[data/orders.ts](./src/data/orders.ts)는 함수 이름(`getOrders`, `addOrder`, `updateOrderStatus`, `deleteOrder`)을 그대로 두고 안만 `pool.query`로 바꿔요. 파일을 읽고 쓰던 `FILE`과 `saveOrders`는 지우고, 표의 줄을 `Order`로 옮기는 `toOrder`를 만들어요. `addOrder`에는 세 번째 인자 `userId`를 더하고, 내 주문을 읽는 `getMyOrders(userId)`를 새로 만들어요. `/orders`와 `/admin/orders`는 그대로 `getOrders`로 모든 주문을 읽어요. 아직 누구나 열 수 있고, 실습 7에서 막아요.

```ts
type OrderRow = {
  id: number;
  customer: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  created_at: Date;
};

const COLUMNS = "id, customer, items, total, status, created_at";

function toOrder(row: OrderRow): Order {
  return {
    id: row.id,
    customer: row.customer,
    items: row.items,
    total: row.total,
    status: row.status,
    createdAt: row.created_at.toISOString(),
  };
}
```

주문 상태 바꾸기와 지우기도 SQL만 바꿔요. Next.js 14강에서 만든 `app/api/orders/[id]/route.ts`의 PATCH와 DELETE는 결과가 `undefined`나 `false`면 404를 보내요. 그 부분은 그대로 두고, 누가 부르는지는 실습 7에서 확인해요.

- `update`와 `delete`에는 꼭 `where id = $1`을 붙여요. 빼면 표의 모든 주문이 바뀌거나 지워져요.
- `returning`을 붙이면 바뀐 줄을 다시 `select`하지 않고 바로 받아요. 없는 번호면 `rows`가 비어요.
- `rowCount`는 `pg`가 알려 주는 지운 줄 수예요. 0이면 그 번호의 주문이 없었던 거예요.

### 6. 장바구니와 내 주문

- [app/cart/actions.ts](./src/app/cart/actions.ts): 검사를 통과한 뒤 아래 코드로 `getClaims`의 `sub`를 꺼내고, `addOrder`의 세 번째 인자로 넘겨요.
- [app/my-orders/page.tsx](./src/app/my-orders/page.tsx): `getClaims`의 `sub`가 없으면 `/login`으로 보내고, 있으면 `getMyOrders(userId)`를 보여 줘요. 기다리는 동안 보일 [loading.tsx](./src/app/my-orders/loading.tsx)도 둬요.

```ts
const supabase = await createClient();
const { data } = await supabase.auth.getClaims();
const userId = data?.claims?.sub;
if (!userId) {
  return { message: "로그인하고 주문해 주세요", customer };
}
```

로그아웃한 채 장바구니에서 주문하면 "로그인하고 주문해 주세요"가 보여요. `a@example.com`으로 로그인해 주문하고, 로그아웃한 뒤 `b@example.com`으로 가입해서 이름 칸에 같은 이름을 넣고 주문해요. 각자의 `/my-orders`에는 자기 주문만 보여요. 표에는 둘 다 있어요. SQL Editor에서 `select o.id, u.email, o.customer, o.total from orders o join auth.users u on u.id = o.user_id order by o.id;`를 돌리면 1번은 a, 2번은 b의 주문이고 `customer`는 둘 다 같아요.

### 7. 관리 화면과 주문 API를 사장님만 쓰게 막기

로그인을 확인하는 곳은 아직 장바구니와 `/my-orders`뿐이에요. 로그인하지 않은 터미널에서 `curl -s http://localhost:3000/api/orders`를 쳐 보면 모든 손님의 주문이 이름까지 나와요. 같은 주소에 `PATCH`와 `DELETE`를 보내면 남의 주문이 바뀌고 지워져요. `/admin`의 메뉴 추가와 삭제도, Next.js 7강에서 만든 `/api/revalidate/menus`로 캐시를 비우는 일도 누구나 할 수 있어요.

SQL Editor에서 `select id, email from auth.users;`를 돌려 `a@example.com`의 `id`를 복사하고, `.env.local`에 `ADMIN_USER_ID=복사한 id`를 더해요. `.env.example`에는 이름만 적어요. 서버만 읽는 값이라 `NEXT_PUBLIC_`을 붙이지 않아요. 수업에서는 Confirm email을 꺼서 남의 이메일로도 가입할 수 있으니, 이메일이 아니라 번호로 확인해요.

```ts
// lib/auth.ts (새 파일)
import "server-only";
import { createClient } from "@/lib/supabase/server";

// 지금 로그인한 사람의 번호예요. 로그인하지 않았으면 undefined예요.
export async function getUserId() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  return data?.claims?.sub;
}

// 번호가 있고, 그 번호가 ADMIN_USER_ID와 같을 때만 사장님이에요.
export function isAdmin(userId: string | undefined) {
  return Boolean(userId) && userId === process.env.ADMIN_USER_ID;
}

// 사장님이면 null, 아니면 거절하는 응답을 돌려줘요.
export async function denyUnlessAdmin() {
  const userId = await getUserId();
  if (isAdmin(userId)) return null;
  return userId
    ? Response.json({ error: "사장님만 할 수 있어요" }, { status: 403 })
    : Response.json({ error: "로그인해 주세요" }, { status: 401 });
}
```

`Boolean(userId)`를 빼면 안 돼요. `ADMIN_USER_ID`를 깜빡 빼먹으면 그 값도 `undefined`라서, 로그인하지 않은 사람이 사장님으로 통과해요. 이제 아래 함수들의 맨 앞에서 확인해요. 쓰는 이름은 파일마다 `@/lib/auth`에서 import해요.

```ts
// app/api/orders/route.ts의 GET, app/api/orders/[id]/route.ts의 PATCH와 DELETE
// app/api/revalidate/menus/route.ts와 app/api/revalidate/notice/route.ts의 GET
const denied = await denyUnlessAdmin();
if (denied) return denied;
// app/api/orders/route.ts의 POST. 아래쪽 addOrder의 세 번째 인자로 userId를 넘겨요
const userId = await getUserId();
if (!userId) {
  return Response.json({ error: "로그인하고 주문해 주세요" }, { status: 401 });
}
// app/admin/actions.ts의 createMenu, toggleSoldOut, removeMenu
if (!isAdmin(await getUserId())) throw new Error("사장님만 할 수 있어요");
// app/admin/orders/page.tsx의 await connection(); 바로 아래
if (!isAdmin(await getUserId())) redirect("/login");
```

화면은 `lib/supabase/proxy.ts`가 막아요. `/my-orders`를 보던 `if`의 조건을 `blocked`로 바꾸고, 막힌 손님은 `/my-orders`로, 로그인하지 않은 사람은 `/login`으로 보내요.

```ts
const path = request.nextUrl.pathname;
const adminPage = path.startsWith("/admin") || path.startsWith("/orders");
const blocked = adminPage
  ? !isAdmin(user?.sub)
  : !user && path.startsWith("/my-orders");
```

화면을 막아도 API와 Server Action은 따로 부를 수 있는 공개 주소예요. 그래서 proxy에만 맡기지 않고 함수 안에서도 확인해요([Next.js 인증 안내](https://nextjs.org/docs/app/guides/authentication), 2026-12-22 확인). 손님은 이제 `/orders`를 못 여니 `components/OrderForm.tsx`의 "주문 현황 보기" 링크도 `/my-orders`로 가는 "내 주문 보기"로 바꿔요. 고친 파일 전체는 [src](./src)의 같은 자리에 있어요.

dev를 껐다 켜고, 쿠키가 없는 `curl`로 확인해요.

```bash
curl -si -X DELETE http://localhost:3000/api/orders/1 | sed -n '1p;$p'
curl -si http://localhost:3000/api/revalidate/menus | sed -n '1p;$p'
curl -si http://localhost:3000/admin | grep -E '^HTTP|^location'
```

```
HTTP/1.1 401 Unauthorized
{"error":"로그인해 주세요"}
HTTP/1.1 401 Unauthorized
{"error":"로그인해 주세요"}
HTTP/1.1 307 Temporary Redirect
location: /login
```

맨 처음의 `curl -s http://localhost:3000/api/orders`도 이제 주문 대신 같은 거절을 돌려줘요. 손님 계정도 봐요. 브라우저에서 b로 로그인하고 `http://localhost:3000/api/orders`를 열면 `{"error":"사장님만 할 수 있어요"}`가 보이고, `/admin`을 열면 `/my-orders`로 가요. a로 로그인하면 `/admin`과 `/admin/orders`가 열리고 주문 상태도 바뀌어요. 캐시를 비우는 주소도 a로 로그인한 브라우저에서 열면 전처럼 `{"revalidated":true}`가 와요.

배포는 여기까지 확인한 뒤에 해요. 지금 쓰는 프로젝트에는 `a@example.com` 같은 연습 계정과 주문이 들어 있어서, 배포한 사이트는 [2강 실습 8](../114-supabase-database)에서 정한 대로 운영용 프로젝트에 연결해요.

1. 1강처럼 운영용 프로젝트를 만들고, SQL Editor에서 `db/menus.sql`과 `db/orders.sql`을 차례로 실행해요.
2. Vercel의 Environment Variables에서 Production만 골라 운영용 프로젝트의 `DATABASE_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`를 넣고 배포해요. `DATABASE_URL` 끝에는 `?uselibpqcompat=true&sslmode=require`를 붙여요. Preview에는 `.env.local`의 연습용 값을 넣어요.
3. 배포한 사이트에서 사장님 계정으로 가입해요. 새 프로젝트는 Confirm email이 켜져 있어서 메일의 링크를 눌러야 가입이 끝나요. 기본 메일은 프로젝트 팀원 주소로만 오니 Supabase에 가입한 이메일을 쓰고, 그 전에 Authentication의 URL Configuration에서 Site URL을 배포 주소로 바꿔요. 계정은 프로젝트마다 따로 저장돼서 `id`도 달라요. 운영용 프로젝트의 SQL Editor에서 `id`를 조회해 Production의 `ADMIN_USER_ID`에 넣고 다시 배포해요. 넣기 전에는 누구도 `/admin`을 열지 못해요.

배포한 주소에 `/api/orders`를 붙여 쿠키 없는 `curl`로 401이 오는지 봐요.

### 8. (따라 치지 않아도 돼요) Data API로 orders 부르기

publishable 키에 a의 토큰까지 실어 `orders`를 부르면 무엇이 올지 먼저 예상해 봐요. `$PK`는 publishable 키, `$TOK`는 a로 로그인해서 받은 토큰이에요.

```bash
curl -s -i "$API/rest/v1/orders?select=*" -H "apikey: $PK" \
  -H "Authorization: Bearer $TOK" | sed -n '1p;$p'
```

Data API는 표 권한(`GRANT`)을 준 표만 열어 줘요. 1강에서 Grant API access 칸의 체크를 풀었다면 `orders`에도 권한이 없어요.

| 프로젝트 | 읽을 때 | 넣을 때 |
| --- | --- | --- |
| 표 권한이 없어요 | `permission denied for table orders` | 같은 오류가 와요 |
| 표 권한이 있어요 | `200`과 빈 배열 `[]` | `403`, `new row violates row-level security policy for table "orders"` |

a의 주문이 표에 있는데도 어느 쪽이든 읽지 못해요. 권한이 없으면 표부터 막히고, 권한이 있어도 정책이 없으면 RLS가 줄을 모두 가려요. 둘 다 정상이고, 표는 서버의 `pg`로만 다뤄요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install @supabase/supabase-js @supabase/ssr` | 로그인에 쓰는 패키지 둘을 설치해요 |
| `curl -si http://localhost:3000/my-orders` | 로그인하지 않았을 때 307과 `location: /login`이 오는지 봐요 |
| `curl -si http://localhost:3000/api/orders` | 쿠키 없이 주문 API를 불렀을 때 401이 오는지 봐요 |
| SQL Editor에서 `db/orders.sql` 실행 | `orders` 표를 만들고 RLS를 켜요 |
| `select … from orders o join auth.users u on u.id = o.user_id` | 주문마다 누가 했는지 이메일로 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Your project's URL and Key are required to create a Supabase client!`, 모든 페이지가 500 | `.env.local`에 두 값이 없거나 이름이 틀렸어요 | `.env.example`에서 이름을 복사하고 dev를 다시 켜요 |
| `Invalid login credentials` | 비밀번호가 틀렸거나 아직 가입하지 않았어요 | 가입하기를 먼저 누르거나 비밀번호를 확인해요 |
| `User already registered` | 이미 가입한 이메일로 가입하기를 눌렀어요 | 로그인 버튼을 눌러요 |
| `Password should be at least 6 characters.` | 비밀번호가 6자보다 짧아요 | 6자 이상으로 적어요 |
| `Email not confirmed` | Confirm email이 켜져 있어요 | 메일의 확인 링크를 누르거나, 수업에서는 Confirm email을 꺼요 |
| `Email address not authorized.` | Supabase 기본 메일은 프로젝트 팀원 주소로만 보내요 | 수업에서는 Confirm email을 꺼요. 실제 서비스는 메일 서비스(SMTP)를 따로 연결해요 |
| ``unstable value `Date.now()` while prerendering`` | `server.ts`에서 `await connection()`이 빠졌어요 | `createClient` 맨 앞에 `await connection()`을 둬요 |
| 로그인하지 않았는데 `/my-orders`가 200, dev 로그에 `proxy.ts` 시간이 없어요 | `proxy.ts`를 `app` 안에 뒀어요 | 프로젝트 맨 위, `package.json` 옆으로 옮겨요 |
| `Using the user object as returned from supabase.auth.getSession() ... could be insecure!` | 서버에서 `getSession`으로 사람을 확인했어요 | `getClaims`의 claims를 써요 |
| a로 로그인했는데 `/admin`을 열면 `/my-orders`로 가요 | `ADMIN_USER_ID`가 없거나 a의 `id`와 달라요 | `auth.users`의 `id`를 다시 복사하고 dev를 껐다 켜요 |
| publishable 키로 `orders`를 불렀더니 `permission denied for table orders` | 이 키의 역할에 표 권한이 없어요 | 정상이에요. 표는 서버가 `pg`로 읽어요 |
| publishable 키로 `orders`를 불렀더니 `[]` | 표 권한은 있고 RLS 정책이 없어요 | 정상이에요. 표는 서버가 `pg`로 읽어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

- `slides/`: `deck.json`(순서와 파트), 한 장에 한 파일인 `*.html`(1920×1080, 발표자 노트는 `<aside>`). 합친 파일은 `supabase-auth-slides.html`이고, PDF는 커밋하지 않아요.
- `tools/capture.sh`, `shots.js`: s114와 s115 next-cafe, 로컬 Supabase 스택에서 수업 순서대로 명령을 실행하고 Playwright로 화면을 찍어요. `variants/`는 오류 장면용으로 s115 위에 덮어쓰는 파일이에요(e_getsession, e_no_connection, e_proxy_in_app, e_form_user_id).
- `tools/collect.py`: 출력을 `tools/out/res.json`으로, 화면을 `tools/out/shots/`로 모아요. 키는 앞부분만 남겨요.
- `tools/base.py`, `gen.py`, `slides.py`: 편집기·터미널·브라우저 그림, 장 생성, 38장의 내용이에요.
- 코드는 바꾸지 않아요. 시작은 next-cafe 태그 `s114`, 끝은 `s115`예요. 오류 장면은 `tools/variants/`의 파일을 `s115` 위에 잠깐 덮어써서 재현하고, 끝나면 `s115`로 되돌려요.
- 출력은 Node.js v26.14.0, npm 11.21.3, Next.js 16.5.1, React 19.3.1, `@supabase/supabase-js` ^2.120.0, `@supabase/ssr` ^0.12.7, `pg` ^8.23.1, psql 16.15에서 받았어요.
- 로컬 Supabase 스택은 스택 폴더 `/home/claude/sb115`, API 57321, DB 57322, Studio 57323, Mailpit 57324번 포트예요. `capture.sh`가 처음에 `supabase db reset`을 하고 2강의 `db/menus.sql`을 psql로 넣어요.
- `next dev`는 다른 작업과 겹치지 않게 3115번 포트에서 켰어요. 슬라이드의 주소 칸과 curl 줄은 수업 기준인 3000번으로 그렸어요. 상태 코드와 경로는 같아요. 33쪽의 Mailpit 주소 칸은 로컬 기본값인 54324번으로 그렸어요. 실제 캡처는 57324번에서 받았어요. 화면 캡처에서는 Next 개발 표시기를 숨겼어요. 30쪽만 오류 배지를 보여 주려고 표시기를 그대로 뒀어요(`NOHIDE=1`).
- 키와 비밀번호는 로컬 기본값이라도 슬라이드와 이 문서에 넣지 않아요. `collect.py`가 `sb_publishable_`, `sb_secret_`의 앞 네 글자만 남기고, 연결 문자열의 비밀번호는 `****`로 가려요. 쿠키 속 토큰은 claims만 풀어서 보여 줘요. 예시 계정의 비밀번호는 `capture.sh`와 `shots.js` 안에만 있어요.
- 27쪽은 `e_form_user_id` 변형으로, a로 로그인한 채 숨은 칸의 값을 b의 id로 바꿔 주문한 실제 결과예요. 이 변형은 수업용 잘못된 예라 `s115`에는 없어요.
- 24쪽(예상 문제)은 새 표에 권한을 저절로 주는 로컬 Supabase에서 받은 출력이에요. 표 권한이 없을 때의 문장은 PGlite에서 `anon`과 `authenticated` 역할로 읽고 넣어 확인했어요(2026-12-22). `$TOK`는 a의 비밀번호로 Auth의 token 주소에서 받은 값이에요. 응답 머리글이 길어서 `sed -n '1p;$p'`로 상태 줄과 본문 줄만 남겼어요.
- 30쪽(`connection()`을 뺀 경우)은 `next dev`에서만 오류가 보여요. 같은 변형으로 `next build`를 돌리면 오류 없이 통과해요(`captures/build-e_no_connection.log`).
- 33쪽(메일 확인 흐름)은 스택 설정(`supabase/config.jsonc`)의 `auth.email.enable_confirmations`를 `true`로 바꾸고 스택을 다시 띄운 뒤 `CONFIRM=1`로 찍었어요. 이미 가입한 a, b와 섞이지 않게 새 예시 주소 `c@example.com`을 썼어요. 찍은 뒤에는 설정을 `false`로 되돌렸어요.
- 메일 한도(한 시간 2통, 팀원 주소만)와 `Email address not authorized.`는 Supabase 문서의 Auth SMTP 안내(supabase.com/docs/guides/auth/auth-smtp)를 2026-12에 읽은 값이에요. 클라우드에서 직접 받아 본 출력은 아니에요.
- 실습 7의 사장님 확인은 태그 `s115`에 없어요. `s115`를 그대로 켜면 쿠키 없는 `curl`로 주문을 넣고(201) 읽고(200) 지울(204) 수 있어요. 실습 7의 코드는 `s115` 위에 더해 따로 돌려 봤어요(2026-12-22). 이때 데이터베이스는 PGlite, 로그인은 Supabase Auth의 응답을 흉내 낸 로컬 서버였고, 진짜 Supabase 프로젝트로는 돌려 보지 않았어요. 23쪽 아래 터미널과 실습 7의 출력이 그 결과예요. 10쪽의 토큰을 새로 고치는 실습 칸은 같은 흉내 서버에서 토큰 수명을 120초로 줄이고 받은 출력이에요(2026-12-23).
- 34쪽과 35쪽의 대시보드 화면은 캡처가 아니라 다시 그린 그림이에요. `tools/mock/`의 HTML을 `node ../tools/mockshot.js <html> tools/out/shots/<이름>.png 1000 570`으로 그렸어요. 메뉴 이름, 설명 문장, 단추 모양은 실제 화면과 다를 수 있고, 값(`abcdefghijklmnop.supabase.co`, `00000000-0000-…`)은 예시예요. 그림 아래에도 다시 그린 화면이라고 적었어요. 실제 화면을 찍으면 `cloud_confirm_email.png`(34쪽, Confirm email을 끈 모습)와 `vercel_env_supabase.png`(35쪽, 네 값을 넣은 모습)를 바꿔 넣고 `gen.py`를 다시 실행해요.

다시 만들 때는 이 챕터 폴더에서 `PROJ`(next-cafe), `SB`(로컬 스택), `CAP`(출력 폴더)를 정하고 `NODE_PATH`를 `training/site/node_modules`로 둬요. `bash tools/capture.sh`, `python3 tools/collect.py $CAP $PROJ`, `python3 tools/gen.py slides` 다음에 `../tools/`의 `build_player.js`, `export.js`, `check.js`, `boxcheck.js`를 차례로 돌려요. 33쪽만 `enable_confirmations`를 `true`로 바꾸고 스택을 다시 띄운 뒤 `CONFIRM=1`을 붙여 `capture.sh`를 한 번 더 돌려요. `capture.sh`를 돌리기 전에 로컬 스택(`/home/claude/sb115`), Next.js 19강의 공지 서버(127.0.0.1:8000), 폰트 대역 서버(127.0.0.1:3912)가 켜져 있어야 해요. 원본 출력은 `/home/claude/w/r115/captures/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Supabase 2강 · 데이터베이스 사용하기](../114-supabase-database) · [커리큘럼](../README.md) · [다음: Supabase 4강 · 파일 저장소 (Storage) →](../116-supabase-storage)

<!-- /curriculum:nav -->
