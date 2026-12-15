# 114 · Supabase 2: 데이터베이스

> 99의 메뉴 화면은 파이썬 서버(92)의 `menus.json`을 받아 와서, 서버를 끄면 멈추고 가격 하나를 바꿔도 파일을 고쳐야 했어요. 이번에는 113에서 만든 Supabase 프로젝트의 SQL Editor에서 `menus` 표를 만들고, Next 서버가 `@supabase/supabase-js`와 `@supabase/ssr`로 그 표를 읽어요. `data/menus.ts`의 `getMenus`는 이름과 모양을 그대로 두고 안만 바꿔서 `/menu`, `/menu/[id]`, `/api/menus`가 모두 표를 읽어요. 표를 지키는 RLS를 직접 켜 보고, 자주 나는 오류를 실제 메시지로 봐요.

<!-- curriculum:top -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:top -->

## 학습 목표

- SQL Editor에서 `create table`, `insert`, `select`로 `menus` 표를 만들고 확인할 수 있어요.
- `lib/supabase/server.ts`의 `createClient`로 Next 서버에서 Supabase를 부를 수 있어요.
- `supabase.from("menus").select()`의 결과가 언제나 `data`와 `error` 두 칸이라는 것을 알고, `error`를 먼저 확인해 `throw`할 수 있어요.
- `eq`, `order`, `limit`, `ilike`, `maybeSingle`을 SQL의 `where`, `order by`, `limit`, `ilike`와 짝지어 쓸 수 있어요.
- 표의 칸 이름 `sold_out`에 맞춰 `Menu` 타입을 바꾸고, TypeScript가 알려 주는 곳을 따라 고칠 수 있어요.
- RLS를 켜고 읽기 정책을 만들 수 있고, 정책이 없을 때 오류 없이 `[]`가 오는 까닭을 설명할 수 있어요.
- 검색칸을 `?q=`와 `ilike`로 서버에서 찾게 바꿀 수 있어요.

## 시작하기 전에

- 113에서 만든 Supabase 프로젝트와, `~/next-cafe/.env.local`에 넣어 둔 `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`를 써요.
- 99에서 끝낸 `~/next-cafe`를 이어서 고쳐요. `data/menus.ts`의 `getMenus`, 97의 `app/menu/loading.tsx`, `error.tsx`, 상세 page의 `not-found.tsx`, 98의 `MenuCard`, `QtyButton`, `Notice`, 99의 `app/api/menus/route.ts`와 키오스크 화면이 그대로 있어요.
- 36~43의 SQL(`create table`, `select`, `where`, `order by`, `insert`, `update`, `delete`), 58의 GET 폼, 71의 구조 분해, 80의 `npm install`, 96의 `notFound()`를 배운 것으로 써요.
- 파이썬 서버는 이제 켜지 않아도 돼요.
- 다루지 않아요: 로그인과 로그인한 사람만 쓰는 정책, 브라우저에서 Supabase 부르기, Storage, 실시간 구독, `supabase gen types`로 타입 만들기(이름만 소개), 표 사이 관계.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 파이썬 서버를 끄면 `ECONNREFUSED`로 멈추는 99의 메뉴 화면, `menus.json`과 Docker Postgres와 Supabase 비교, 브라우저와 Next 서버와 Supabase(Data API, RLS, Postgres) 큰 그림 |
| 2 · 가장 작은 예제 | 6~11 | SQL Editor에서 표 만들기와 메뉴 넣기, 패키지 두 개 설치, `lib/supabase/server.ts`, `select()` 한 줄과 `'menus' is possibly 'null'`, `error`를 확인하면 메뉴가 떠요 |
| 3 · 하나씩 보기 | 12~18 | `data`와 `error`, `eq`, `order`와 `limit`, `ilike`를 SQL과 나란히, `getMenus`로 모으기, `Did you mean 'sold_out'?` 세 곳 고치기, `/menu`와 `/api/menus` |
| 4 · 99와 비교 | 19~20 | 99의 `getMenus`와 오늘의 `getMenus`, SQL과 supabase-js 한 표 |
| 5 · RLS와 오류 | 21~27 | RLS가 꺼지면 누구나 insert, RLS를 켜면 `[]`, 읽기 정책, 쓰기는 `42501`과 0줄, 틀린 표 이름, 틀린 환경 변수 이름, where 없는 update |
| 6 · 실제 상황 | 28~31 | 모카 품절을 SQL Editor에서 바꾸기, 상세 page의 `getMenu`와 `maybeSingle`, 검색칸 `?q=`와 `ilike`, 키오스크의 `/api/menus` |
| 정리 | 32~34 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저 ──GET /menu──▶ Next 서버 ──select()──▶ Supabase Data API ──RLS 검사──▶ Postgres (menus 표)
브라우저 ◀──HTML────── Next 서버 ◀──JSON────── Supabase
```

- 브라우저는 Supabase를 직접 부르지 않아요. 99처럼 Next 서버가 받아 와서 메뉴가 든 HTML을 보내요.
- Supabase는 Postgres 표마다 Data API라는 주소를 만들어 줘요. supabase-js의 `from`, `select`, `eq`는 그 주소를 부르는 함수예요.
- publishable 키는 공개해도 되는 키예요. 표를 지키는 일은 RLS(Row Level Security)와 정책이 맡아요. SQL로 만든 표는 RLS가 꺼진 채로 만들어져서, 직접 켜야 해요.

```ts
// lib/supabase/server.ts
import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

export async function createClient() {
  const cookieStore = await cookies();

  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        getAll() {
          return cookieStore.getAll();
        },
        setAll(cookiesToSet) {
          try {
            cookiesToSet.forEach(({ name, value, options }) =>
              cookieStore.set(name, value, options),
            );
          } catch {
            // Server Component에서는 쿠키를 바꿀 수 없어서 그냥 넘어가요.
          }
        },
      },
    },
  );
}
```

```ts
// data/menus.ts
import { createClient } from "@/lib/supabase/server";

export type Menu = {
  id: number;
  name: string;
  price: number;
  sold_out: boolean;
};

export async function getMenus(keyword = ""): Promise<Menu[]> {
  const supabase = await createClient();
  let query = supabase.from("menus").select("id, name, price, sold_out");
  if (keyword) {
    query = query.ilike("name", `%${keyword}%`);
  }
  const { data, error } = await query.order("id");
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}

export async function getMenu(id: number): Promise<Menu | null> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("menus")
    .select("id, name, price, sold_out")
    .eq("id", id)
    .maybeSingle();
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}
```

- 결과는 언제나 `{ data, error }`예요. 실패하면 `data`는 `null`이고 이유는 `error.message`에 있어요.
- `MenuCard`의 props 이름 `soldOut`은 그대로 두고, 넘기는 값만 `soldOut={m.sold_out}`으로 바꿔요.
- `maybeSingle()`은 줄이 없으면 오류 대신 `null`을 줘요. 상세 page는 `null`이면 `notFound()`를 불러요.

## 실습

1. SQL Editor에서 표를 만들고 메뉴를 넣어요.

```sql
create table menus (
  id bigint generated always as identity primary key,
  name text not null,
  price integer not null,
  sold_out boolean not null default false,
  created_at timestamptz not null default now()
);

insert into menus (name, price, sold_out)
values
  ('아메리카노', 4500, false),
  ('라떼', 5000, true),
  ('모카', 5500, false),
  ('녹차', 4800, false);

select id, name, price, sold_out from menus order by id;
```

```
 id |    name    | price | sold_out
----+------------+-------+----------
  1 | 아메리카노 |  4500 | f
  2 | 라떼       |  5000 | t
  3 | 모카       |  5500 | f
  4 | 녹차       |  4800 | f
(4 rows)
```

2. 패키지를 설치해요.

```bash
cd ~/next-cafe
npm install @supabase/supabase-js @supabase/ssr
```

```
added 15 packages, and audited 375 packages in 1s

141 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
```

3. `lib/supabase/server.ts`를 만들고, `data/menus.ts`를 위의 모양으로 바꿔요. `Menu` 타입을 `sold_out`으로 바꾸면 VS Code 문제 칸에 세 곳이 나와요.

```
app/api/menus/route.ts(5,47): error TS2551: Property 'soldOut' does not exist on type 'Menu'. Did you mean 'sold_out'?
app/menu/[id]/page.tsx(24,13): error TS2551: Property 'soldOut' does not exist on type 'Menu'. Did you mean 'sold_out'?
app/menu/page.tsx(19,24): error TS2551: Property 'soldOut' does not exist on type 'Menu'. Did you mean 'sold_out'?
```

4. 세 곳을 `sold_out`으로 고치고 `npm run dev`를 켠 뒤 `http://localhost:3000/menu`와 `http://localhost:3000/api/menus`를 열어요.

```
[{"id":1,"name":"아메리카노","price":4500,"sold_out":false},{"id":3,"name":"모카","price":5500,"sold_out":false},{"id":4,"name":"녹차","price":4800,"sold_out":false}]
```

5. RLS를 켜고 새로고침해 카드가 사라지는 것을 본 뒤 읽기 정책을 만들어요.

```sql
alter table menus enable row level security;

create policy "누구나 메뉴를 읽어요"
on menus for select
to anon, authenticated
using (true);

select policyname, cmd, roles from pg_policies where tablename = 'menus';
```

```
      policyname      |  cmd   |        roles
----------------------+--------+----------------------
 누구나 메뉴를 읽어요 | SELECT | {anon,authenticated}
(1 row)
```

6. 모카를 품절로 바꾸고 새로고침해요. 확인하면 `false`로 되돌려요.

```sql
update menus set sold_out = true where id = 3;
```

```
UPDATE 1
```

7. `app/menu/page.tsx`의 검색칸을 `<form action="/menu">`와 `<input name="q">`로 바꾸고, page에서 `searchParams`의 `q`를 `getMenus(q)`에 넘겨요. `components/MenuSearch.tsx`는 지워요. `카`를 치고 Enter를 누르면 `/menu?q=카`에 아메리카노와 모카가 나와요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install @supabase/supabase-js @supabase/ssr` | Supabase를 부르는 패키지 두 개를 설치해요 |
| `const supabase = await createClient();` | Next 서버에서 Supabase 클라이언트를 만들어요 |
| `supabase.from("menus").select("id, name")` | 표에서 칸을 골라 읽어요 |
| `.eq("sold_out", false)` | 칸이 값과 같은 줄만 남겨요 (`where … =`) |
| `.order("price", { ascending: false }).limit(2)` | 큰 값부터 두 줄 (`order by … desc limit 2`) |
| `.ilike("name", "%카%")` | 이름에 글자가 들어간 줄 (`ilike`) |
| `.eq("id", id).maybeSingle()` | 한 줄만, 없으면 `null` |
| `alter table menus enable row level security;` | 표의 RLS를 켜요 |
| `create policy "…" on menus for select to anon, authenticated using (true);` | 누구나 읽게 허락해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 오류 없이 `[] null`, 메뉴 화면이 비어요 | RLS를 켰는데 읽기 정책이 없어요 | `create policy … for select`를 만들어요 |
| `new row violates row-level security policy for table "menus"` (`42501`) | 쓰기 정책이 없어요 | 메뉴는 SQL Editor에서 고쳐요 |
| update, delete가 오류 없이 `[] null` | 고칠 수 있는 줄이 0개예요(쓰기 정책 없음) | SQL Editor에서 고쳐요 |
| `Could not find the table 'public.menu' in the schema cache` | `from` 안의 표 이름이 틀렸어요 | SQL Editor의 표 이름과 한 글자씩 비교해요 |
| `column menus.prize does not exist` (`42703`) | `select` 안의 칸 이름이 틀렸어요 | `hint`의 `Perhaps you meant …`를 봐요 |
| `Your project's URL and Key are required to create a Supabase client!` | 코드의 환경 변수 이름과 `.env.local`의 이름이 달라요 | 이름을 맞추고 `npm run dev`를 다시 켜요 |
| `UPDATE requires a WHERE clause` (`21000`) | supabase-js에서 조건 없이 `update`했어요 | `.eq("id", …)`를 붙여요 |
| `UPDATE 4`인데 한 줄만 바꾸려 했어요 | SQL Editor에서 `where`를 빼먹었어요 | `where`를 넣어 다시 고쳐요 |
| `error TS18047: 'menus' is possibly 'null'.` | `error`를 확인하지 않고 `data`를 썼어요 | `if (error) { throw … }`를 먼저 둬요 |
| `Did you mean 'sold_out'?` (`TS2551`) | 타입의 칸 이름을 바꿨어요 | `m.sold_out`으로 고쳐요 |
| `TypeError: fetch failed`, `ECONNREFUSED 127.0.0.1:8000` | 99의 `getMenus`가 꺼진 파이썬 서버를 불러요 | `getMenus`를 Supabase로 바꿔요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/           99의 끝 모양 (이 덱의 시작 파일)
  pages.py         start/에서 출발해 단계마다 next-cafe 파일을 만들고 (tools/pages/<단계>/),
                   SQL(sql.json), supabase-js 스크립트(scripts.json), 실행 순서(scenarios.json)를 적어요
  run.js           브라우저 없이 실행: SQL을 Postgres에서, 스크립트를 node --env-file로, 파일 단계마다
                   Prettier와 tsc, npm run dev가 보낸 HTML과 터미널 줄을 tools/out/res.json에 저장해요
  demo.js          같은 순서를 다시 돌리며 Chromium으로 화면을 찍어 tools/out/shots/에 저장해요
  base.py          편집기, 브라우저, 터미널 그림 (99 덱과 같은 도구)
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
supabase-database-slides.html   배포용 HTML
supabase-database-slides.pdf    슬라이드 PDF
```

- SQL 결과, supabase-js 출력, 오류 메시지, 터미널 줄, tsc 메시지, HTML의 글자는 `run.js`가 실제로 실행한 값이에요. 클라우드 대신 Supabase CLI 3.6.0의 로컬 스택(Postgres 17.12와 같은 Data API)을 썼어요. Next.js 16.5.1(create-next-app 16.5.1), React 19.3.1, TypeScript 5.9.3, Tailwind CSS 4.3.3, Prettier 3.8.1, Node.js v26.14.0, @supabase/supabase-js 2.120.0, @supabase/ssr 0.12.7이에요.
- SQL Editor와 Results 칸은 Studio 모양을 따라 그린 그림이고, 안의 결과는 같은 SQL을 `psql -U postgres`로 실행한 출력이에요. 클라우드 Studio의 결과 표시 문구와 다를 수 있어요.
- 브라우저 캡처가 아직 없는 장은 점선 칸에 파일 이름(`min.png`, `p3ok.png`, `rls_empty.png`, `policy.png`, `e_table.png`, `soldout.png`, `detail_3.png`, `final_q.png`)과 서버가 보낸 HTML의 글자를 보여 줘요. `node tools/demo.js`로 찍으면 다음 `gen.py`부터 캡처가 들어가요.
- `error.tsx`와 `not-found.tsx` 화면은 HTML이 아니라 브라우저가 그려서(loading 경계 안) 캡처로만 확인할 수 있어요.
- `.env.local`의 값은 슬라이드에서 줄여 보였어요. 로컬 publishable 키도 슬라이드와 코드에 넣지 않아요.
- 시작 파일은 99의 끝 모양이에요. 99가 바뀌면 `tools/start/`를 다시 복사해요.

```bash
cd ~/sb && npx supabase start
python3 tools/pages.py
PROJ=~/next-cafe SB=~/sb node tools/run.js
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides supabase-database-slides.html
node ../tools/export.js slides supabase-database-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:nav -->
