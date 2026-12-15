# 115 · Supabase 3: 로그인과 내 주문

> 114에서는 next-cafe가 Supabase의 `menus` 표를 읽었어요. 이번에는 이메일과 비밀번호로 가입, 로그인, 로그아웃을 붙이고, `orders` 표에 RLS 정책 두 개를 달아서 로그인한 사람이 자기 주문만 넣고 자기 주문만 보게 해요. 폼은 104와 105에서 배운 Server Action과 `useActionState`로 만들어요. 91의 localStorage 장바구니와 달리 주문은 표에 남아서, 같은 계정이면 어느 기기에서 열어도 같은 주문이 보여요. 실습은 114에서 이어 쓰는 `~/next-cafe`와 로컬 Supabase(`npx supabase start`)로 해요.

<!-- curriculum:top -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:top -->

## 학습 목표

- `@supabase/ssr`의 파일 셋(`lib/supabase/client.ts`, `server.ts`, `proxy.ts`)과 맨 위 `proxy.ts`가 각각 무슨 일을 하는지 설명할 수 있어요.
- Server Action으로 `signUp`, `signInWithPassword`, `signOut`을 부르고, `useActionState`로 오류 글자를 폼 아래에 보여 줄 수 있어요.
- 서버에서 지금 누구인지 알 때 `getSession`이 아니라 `getClaims`를 쓰는 까닭을 말할 수 있어요.
- 로그인하지 않은 사람이 `/orders`를 열면 `/login`으로 보낼 수 있어요.
- `orders` 표에 RLS를 켜고 "내 주문만 봐요", "내 주문만 넣어요" 정책을 달 수 있어요.
- 주문을 넣을 때 `user_id`를 폼이 아니라 토큰의 `sub`에서 꺼내 넣을 수 있어요.
- 화면에서만 막는 것과 표(RLS, check)에서 막는 것의 차이를 실제 요청으로 보여 줄 수 있어요.
- 수업용 클라우드 프로젝트에서 Confirm email을 끄는 까닭(기본 메일 한도)을 설명할 수 있어요.

## 시작하기 전에

- 114의 끝 상태를 써요. `~/next-cafe`에 `.env.local`(`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`), `lib/supabase/server.ts`, `data/menus.ts`(`getMenus`, `getMenu`)가 있고, Supabase에는 `menus` 표와 "누구나 메뉴를 읽어요" 정책이 있어요.
- 104의 Server Action(`"use server"`, `form action`)과 105의 `useActionState`를 배운 것으로 써요. 이 챕터는 바로 앞 번호가 아니어도 두 챕터가 꼭 필요해요.
- 91의 localStorage 장바구니, 97의 `loading.tsx`, 99의 `async` page를 다시 떠올려요.
- 실습 계정은 로컬 스택에만 있는 예시 주소(`a@example.com`, `b@example.com`)로 만들어요. 진짜 이메일이나 개인 정보는 쓰지 않아요.
- 클라우드 프로젝트로 할 때는 Authentication의 Email 설정에서 Confirm email을 먼저 꺼요(6파트).
- 다루지 않아요: 소셜 로그인(설정 화면만 봐요), 비밀번호 재설정, 매직 링크, 2단계 인증(MFA), 관리자 역할, profiles 표와 트리거.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 관리자가 보면 모두의 주문이 한 표에 섞인 장면, 91의 장바구니가 다른 기기에서 비는 장면, 브라우저와 Next 서버와 Supabase를 오가는 로그인 큰 그림 |
| 2 · 가장 작은 예제 | 6~12 | 패키지 둘과 파일 셋, 쿠키를 읽고 쓰는 `server.ts`, 맨 위 `proxy.ts`와 `getClaims`, `signUp`과 `signIn` Server Action, 버튼마다 `formAction`, 첫 가입(303, 쿠키, `auth.users`), 머리글의 이메일과 로그아웃 |
| 3 · 하나씩 보기 | 13~20 | 토큰 속 claims, `getClaims`와 `getSession`, `/orders`의 307, `orders` 표와 정책 두 개, 로그인 안 한 select는 0줄(예상 문제), a와 b와 관리자가 본 표, `addOrder`의 `user_id`, 로그아웃 |
| 4 · 비교 | 21~22 | 91의 장바구니와 주문 표, 화면에서 막기와 표에서 막기 |
| 5 · 오류와 함정 | 23~26 | 로그인 폼의 빨간 글자, `user_id`를 빼먹은 RLS 오류, `app` 안에 둔 `proxy.ts`, `Date.now()` 오류와 `connection()` |
| 6 · 실제 상황 | 27~29 | 수업용 클라우드 설정(Confirm email 끄기, 한 시간 2통), 메일 확인을 켠 흐름(Mailpit), 정책 없는 수정과 삭제는 0줄 |
| 정리 | 30~32 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저 ──이메일·비번──▶ Next 서버 (Server Action) ──▶ Supabase Auth
   ▲                         │                              │
   └──── 쿠키(세션) ◀────────┴──────── 세션(토큰) ◀─────────┘

다음 요청마다: 쿠키 → proxy.ts(확인, 새로 고침) → page → orders 표(RLS: 내 줄만)
```

```sql
-- Supabase SQL Editor
create table orders (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  menu_id bigint not null references menus (id),
  qty integer not null check (qty > 0),
  created_at timestamptz not null default now()
);
alter table orders enable row level security;
create policy "내 주문만 봐요" on orders
  for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "내 주문만 넣어요" on orders
  for insert to authenticated
  with check ((select auth.uid()) = user_id);
```

```ts
// app/login/actions.ts (일부)
"use server";

export async function signIn(
  prev: AuthState,
  formData: FormData,
): Promise<AuthState> {
  const supabase = await createClient();
  const { error } = await supabase.auth.signInWithPassword({
    email: String(formData.get("email")),
    password: String(formData.get("password")),
  });
  if (error) {
    return { message: error.message };
  }
  revalidatePath("/", "layout");
  redirect("/orders");
}
```

```ts
// app/orders/actions.ts (일부): 주인은 토큰에서 꺼내요
const { data } = await supabase.auth.getClaims();
const userId = data?.claims?.sub;

const { error } = await supabase.from("orders").insert({
  user_id: userId,
  menu_id: Number(formData.get("menu_id")),
  qty: Number(formData.get("qty")),
});
```

- `getClaims`는 쿠키의 토큰이 진짜인지 확인한 뒤 안의 정보를 꺼내 줘요. `getSession`은 쿠키에 적힌 그대로라 서버에서 믿지 않아요.
- `proxy.ts`는 프로젝트 맨 위에 둬요. 요청마다 낡은 토큰을 새로 받아 쿠키를 바꿔 줘요.
- RLS가 읽기를 막으면 에러 대신 빈 결과(0줄)가 와요. 넣기를 막으면 `new row violates row-level security policy`가 와요.
- Cache Components가 켜진 프로젝트에서는 `server.ts`의 `createClient` 맨 앞에 `await connection()`을 둬요.

## 실습

1. 패키지를 깔아요.

```bash
cd ~/next-cafe
npm install @supabase/supabase-js @supabase/ssr
```

2. SQL Editor에서 위 `orders` SQL을 돌려요(`tools/sql/115_orders.sql`).
3. `lib/supabase/client.ts`, `lib/supabase/proxy.ts`, 맨 위 `proxy.ts`를 만들고, `server.ts`에 `await connection()`을 더해요. 파일은 [tools/pages/final](tools/pages/final)에 있어요.
4. `app/login`(page, actions), `components/LoginForm.tsx`, `components/UserMenu.tsx`, `app/orders`(page, actions, loading), `components/OrderForm.tsx`를 만들고 `app/layout.tsx`의 nav에 "내 주문"과 `UserMenu`를 넣어요.
5. 로그인하지 않고 `/orders`를 열어요.

```bash
curl -i http://localhost:3000/orders
```

```
HTTP/1.1 307 Temporary Redirect
location: /login
```

6. `/login`에서 `a@example.com`, `secret123`으로 가입하기를 눌러요. 개발 서버 터미널에 이렇게 찍혀요(시간은 매번 달라요).

```
 POST /login 303 in 122ms (next.js: 6ms, proxy.ts: 4ms, application-code: 111ms)
 GET /orders 200 in 106ms (next.js: 8ms, proxy.ts: 4ms, application-code: 94ms)
```

7. 아메리카노 2잔을 넣어요. 다른 브라우저(또는 시크릿 창)에서 `b@example.com`으로 가입하고 모카 1잔을 넣어요. 서로의 주문이 안 보이는지 확인해요.
8. 예상해 봐요: 로그인하지 않은 사람이 `orders`를 select하면 몇 줄이 나올까요? 앱 밖에서 직접 요청해 본 결과예요(`tools/rls_probe.mjs`).

```
anon select           200  []   (0줄, 에러 없음)
anon insert           401  42501  new row violates row-level security policy for table "orders"
a select              200  1줄 (id 1, menu_id 1, qty 2)
b select              200  1줄 (id 3, menu_id 3, qty 1)
a가 b 번호로 insert    403  42501  new row violates row-level security policy for table "orders"
a가 b의 줄 update      200  []   (바뀐 줄 0)
a가 전부 delete        200  []   (지운 줄 0)
```

9. 관리자 계정으로 본 표와 견줘요(SQL Editor나 psql).

```
 id |     email     |    name    | qty 
----+---------------+------------+-----
  1 | a@example.com | 아메리카노 |   2
  3 | b@example.com | 모카       |   1
(2 rows)
```

10. 머리글의 로그아웃을 누르고 다시 `/orders`를 열면 `/login`으로 가요. a로 다시 로그인하면 아메리카노 2잔이 그대로 있어요.

강사 시연: 잔 수 칸의 `min=1`을 개발자 도구로 건너뛰고 0을 보내면 `new row for relation "orders" violates check constraint "orders_qty_check"`가 와요. 화면이 아니라 표가 막는다는 것을 보여 줘요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install @supabase/supabase-js @supabase/ssr` | Supabase 클라이언트와 쿠키 도우미를 깔아요 |
| `supabase.auth.signUp({ email, password })` | 가입해요 |
| `supabase.auth.signInWithPassword({ email, password })` | 로그인해요 |
| `supabase.auth.signOut()` | 로그아웃해요(쿠키가 지워져요) |
| `supabase.auth.getClaims()` | 토큰을 확인하고 claims(`sub`, `email`, `role`…)를 꺼내요 |
| `useActionState(action, { message: "" })` | action의 결과를 state로 받아요 |
| `<button formAction={action}>` | 그 버튼으로 보낼 때만 쓸 action을 정해요 |
| `alter table … enable row level security` | RLS를 켜요(정책 없는 일은 다 막혀요) |
| `create policy … for select … using (…)` | 읽을 줄을 골라요 |
| `create policy … for insert … with check (…)` | 넣을 줄을 검사해요 |
| `await connection()` | 여기부터는 요청이 와야 그린다고 Next에 알려요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Invalid login credentials` | 계정이 없거나 비밀번호가 틀려요 | 다시 입력하거나 가입하기 |
| `Password should be at least 6 characters.` | 가입할 때 비밀번호가 짧아요 | 6자 이상으로 |
| `User already registered` | 이미 가입한 이메일로 가입하기를 눌렀어요 | 로그인 버튼으로 |
| `Email not confirmed` | 메일 확인이 켜진 프로젝트에서 링크를 누르기 전에 로그인 | 수업용은 Confirm email을 꺼요 |
| `new row violates row-level security policy for table "orders"` | `user_id`가 없거나 내 번호가 아니에요 | `getClaims`의 `sub`를 `user_id`에 넣어요 |
| `violates check constraint "orders_qty_check"` | 잔 수가 0 이하예요 | 1 이상으로 |
| `Invalid Refresh Token: Already Used` (터미널, 한 시간 뒤 로그인이 풀림) | `proxy.ts`가 `app` 안에 있어서 아무도 쿠키를 새로 고치지 않아요 | 프로젝트 맨 위로 옮겨요 |
| `Next.js encountered the unstable value \`Date.now()\` while prerendering` | 로그인한 뒤 supabase-js가 현재 시각을 읽는데 Next가 미리 그리려 해요 | `createClient` 맨 앞에 `await connection()` |
| `Using the user object as returned from supabase.auth.getSession() … could be insecure!` | 서버에서 `getSession`을 썼어요 | `getClaims`로 바꿔요 |
| 에러 없이 수정이나 삭제가 안 돼요 | 그 동작의 정책이 없어요(0줄) | `for update`, `for delete` 정책을 달아요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages/           next-cafe 상태: s114(시작), final(끝), e_*(오류 변형, final 위에 덮어써요), scenarios.json
  sql/             114_menus.sql, 115_orders.sql
  nojs.py          자바스크립트 없이 폼을 보내는 작은 세션(Server Action의 숨은 칸을 읽어 multipart로 보내요)
  capture.py       가입, 로그인, 주문, 로그아웃 순서를 따라가며 상태 코드, 쿠키 이름, 빨간 글자를 모아요
  rls_probe.mjs    앱 밖에서 supabase-js로 orders 표를 직접 요청해요 (next-cafe 폴더에서 실행)
  signed_in.py, confirm.py, expiry.py   변형별 시나리오 (로그인 뒤 화면, 메일 확인, 토큰 만료)
  assemble.py      모은 출력을 tools/out/res.json으로 묶어요 (키와 토큰은 넣지 않아요)
  demo.js          브라우저 화면을 찍어요 (Playwright, 아직 실행 전)
  base.py          편집기, 브라우저, 터미널 그림 (99 덱과 같은 도구)
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
supabase-auth-slides.html   배포용 HTML (브라우저 그림을 찍은 뒤 만들어요, 아직 없어요)
supabase-auth-slides.pdf    슬라이드 PDF (같은 때 만들어요, 아직 없어요)
```

- 터미널 줄, 상태 코드, 쿠키 이름, 오류 문장, psql 표는 로컬 Supabase(supabase CLI 3.6.0)와 `next dev`(Next.js 16.5.1, React 19.3.1, `@supabase/ssr` 0.12.7, `@supabase/supabase-js` 2.120.0, Prettier 3.10.3, Node.js v26.14.0)로 실제 실행한 값이에요. 다른 실습과 포트가 겹치지 않게 개발 서버는 3115번에서 돌렸어요. 상태 코드와 주소는 3000번과 같아요.
- 이 덱을 만든 컴퓨터에는 Chromium이 없어서 브라우저 그림은 아직 "캡처 대기" 자리예요. `node tools/demo.js`로 찍으면 `tools/out/shots/`에 저장되고, `gen.py`를 다시 돌리면 들어가요. 남은 그림 목록은 `tools/out/pending_shots.json`에 있어요.
- 클라우드 대시보드 그림(`cloud_confirm_email`, `cloud_smtp`)과 한 시간 메일 한도를 넘겼을 때의 오류 문장은 수업용 클라우드 프로젝트에서 강사가 찍어 넣어요. 로컬은 Mailpit이 메일을 받아서 한도가 걸리지 않아요.
- `proxy.ts`를 `app` 안에 둔 실험은 로컬 `config`의 `jwt_expiry`를 30초로 줄여서 했어요. 실제 기본값은 3600초예요.
- 기본 메일 서버의 한도(한 시간 2통, 팀원 주소만)와 새 클라우드 프로젝트의 Confirm email 기본값은 바뀔 수 있어서, 수업 전에 대시보드에서 다시 봐요. `getSession` 경고 문장은 개발 서버 터미널에 실제로 찍힌 글이고, 파일 셋의 모양은 Supabase 공식 Next.js 안내를 따랐어요.
- `server.ts`의 `await connection()`은 114의 파일에도 영향을 줘요. 114의 `server.ts`를 고치면 `tools/pages/s114`와 `final`을 같이 고쳐요.

```bash
npx supabase start
psql "$DB_URL" -f tools/sql/114_menus.sql -f tools/sql/115_orders.sql
BASE=http://localhost:3000 python3 -I tools/capture.py /tmp/cap/final.json
(cd ~/next-cafe && cp ~/fullstack/training/115-supabase-auth/tools/rls_probe.mjs . && node --env-file=.env.local rls_probe.mjs > /tmp/cap/rls.json; rm rls_probe.mjs)
python3 tools/assemble.py /tmp/cap
PROJ=~/next-cafe node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides supabase-auth-slides.html
node ../tools/export.js slides supabase-auth-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:nav -->
