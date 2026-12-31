# Supabase 2강 · 데이터베이스 사용하기

> Next.js 19강의 `~/next-cafe`는 메뉴를 `data/menus.json` 파일에 적어요. 내 노트북에서는 잘 되지만, 배포하면 서버마다 파일을 따로 가져서 사장님이 더한 메뉴를 다른 서버의 손님은 못 봐요. 이 챕터에서는 1강에서 만든 Supabase 프로젝트의 Postgres에 `menus` 표를 만들고, Next 서버가 `pg`로 그 표에 직접 붙어 읽고 써요. 연결 문자열은 `.env.local`의 `DATABASE_URL`에 두고, `lib/db.ts`가 서버 전용 Pool 하나를 만들어 나눠 써요. `data/menus.ts`의 함수 이름은 그대로 두고 속만 SQL로 바꿔서, `/menu`와 `/admin`은 한 줄도 고치지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/114-supabase-database/supabase-database-slides.html) · [PDF 받기](https://axroadmap.com/decks/114-supabase-database/supabase-database-slides.pdf) | [Supabase 1강 · Supabase 소개](../113-supabase-intro) | [Supabase 3강 · 로그인과 사용자별 데이터](../115-supabase-auth) |

<!-- /curriculum:top -->

## 학습 목표

- 파일에 저장하는 방식이 배포한 뒤에 왜 깨지는지 말할 수 있어요.
- SQL Editor에서 `db/menus.sql`을 실행해 `menus` 표를 만들고, RLS가 켜져 있고 정책이 없다는 것을 확인할 수 있어요.
- `npm install pg server-only`와 `npm install -D @types/pg`로 패키지를 설치하고, 셋이 각각 무슨 일을 하는지 알아요.
- 연결 문자열을 `.env.local`의 `DATABASE_URL`에 넣고, `NEXT_PUBLIC_`을 붙이면 안 되는 까닭을 설명할 수 있어요.
- `lib/db.ts`에서 `server-only`와 `Pool`로 서버 전용 연결 묶음을 하나만 만들고, 왜 `globalThis`에 걸어 두는지 말할 수 있어요.
- `data/menus.ts`의 `getMenus`, `addMenu`, `toggleMenuSoldOut`을 SQL로 바꾸고, 값은 `$1`, `$2` 자리로 따로 보낼 수 있어요.
- `deleteMenu`로 메뉴를 지우고, `rowCount`로 정말 지웠는지 확인할 수 있어요.
- DB의 `sold_out`과 앱의 `soldOut`을 `toMenu` 한 곳에서 옮겨 담을 수 있어요.
- Connect 창에서 배포할 때 쓸 Transaction pooler 문자열을 고르고, 배포를 3강의 사장님 확인 뒤로 미루는 까닭을 말할 수 있어요.

## 시작하기 전에

- **이 강의를 마친 앱은 아직 배포하지 않아요.** `/admin`이 로그인을 확인하지 않아서, 공용 데이터베이스를 붙여 배포하면 주소를 아는 누구나 메뉴를 더하고 지울 수 있어요. 배포는 3강 실습 7에서 사장님 확인을 넣은 뒤에 해요.
- Next.js 19강에서 끝낸 `~/next-cafe`를 이어서 고쳐요. `/menu`, `/admin`(메뉴 추가와 품절 버튼), `/api/menus`, 키오스크 화면이 있고 Next.js 9강에서 만든 `.env.local`과 `.env.example`이 있어요. 공지 서버(`MENU_API_URL`, 127.0.0.1:8000)도 Next.js 19강처럼 켜 둬요.
- 1강에서 만든 Supabase 프로젝트와, 그때 적어 둔 데이터베이스 비밀번호를 써요.
- 슬라이드의 연습 화면은 강사 컴퓨터에 띄운 로컬 Supabase로 찍었어요. 수강생은 1강에서 만든 클라우드 프로젝트로 따라 해요. 주소와 포트가 다를 뿐 순서와 코드는 같아요.
- Docker와 데이터베이스 6강의 Postgres와 psql, SQL 1강~8강의 SQL(`create table`, `select`, `insert`, `update`, `where`), React 1강의 `npm install`, Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`, Next.js 10강의 Vercel 배포, Next.js 19강의 서버 액션과 `updateTag`를 배운 것으로 써요.
- 다루지 않아요: `@supabase/supabase-js`(3강 Auth, 4강 Storage에서 처음 써요), RLS 정책 만들기, Data API로 표 읽기, 표 사이 관계, 마이그레이션 도구, ORM. 주문(`data/orders.json`)은 이번 챕터에서 그대로 JSON 파일에 둬요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | Next.js 19강의 `/admin`이 바꾸는 것은 내 컴퓨터의 `data/menus.json`, 배포하면 서버마다 파일이 따로, 오늘 만들 길(브라우저, Next 서버, `DATABASE_URL`, Postgres, 쓰지 않는 Data API) |
| 2 · 가장 작은 예제 | 6~13 | SQL Editor에서 `db/menus.sql`, Table Editor와 RLS 확인, 패키지 설치, `.env.local`의 `DATABASE_URL`과 `Reload env`, `try.mjs`로 먼저 읽기, `lib/db.ts`, 품절인 라떼에 주문 버튼이 보이는 첫 `getMenus`, `toMenu` |
| 3 · 하나씩 보기 | 14~19 | `addMenu`의 `$1, $2`, `toggleMenuSoldOut`의 `update`, 바뀐 파일과 그대로인 페이지, `deleteMenu`의 `delete`와 `/admin`의 삭제 버튼, `globalThis`가 있을 때와 없을 때 Pool 개수, Data API는 `[]`이고 pg는 4줄 |
| 4 · 비교 | 20~21 | Next.js 19강의 파일 저장과 2강의 Postgres 저장, 서버의 pg와 Data API |
| 5 · 오류와 함정 | 22~27 | `DATABASE_URL` 없음, 틀린 비밀번호 `28P01`, 클라이언트 컴포넌트의 `lib/db`, `NEXT_PUBLIC_DATABASE_URL`이 `.next/static`에 새는 것, 값을 SQL에 이어 붙이기, `--env-file`을 빠뜨린 `node` |
| 6 · 실제 상황 | 28~32 | Connect 창의 Transaction pooler 문자열, 세 가지 연결 방식, `.env.example`에 자리 적기, 배포를 3강 뒤로 미루는 까닭과 운영용 프로젝트, 표를 읽는 빌드, prepared statement |
| 마무리 | 33~35 | 막힐 때, 정리, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    B["브라우저"] -->|"GET /menu"| N
    subgraph N["Next 서버"]
        direction TB
        P["app/menu/page.tsx<br/>getMenus() 그대로"] --> M["data/menus.ts<br/>함수 속만 SQL로"]:::hot --> L["lib/db.ts<br/>Pool 하나, server-only"]
    end
    N -->|"DATABASE_URL"| D[("Supabase Postgres<br/>menus 표, RLS 켜짐,<br/>정책 없음")]
    B -.->|"publishable 키"| A["Data API<br/>이 과정은 쓰지 않아요"]:::off
    A -.->|"표를 못 읽어요"| D
```

- 표는 서버의 `pg`로만 읽고 써요. `DATABASE_URL`의 사용자는 `postgres` 역할이고 표의 주인이라서 RLS를 건너뛰어요. 누가 무엇을 할 수 있는지는 서버 코드가 정해요.
- `menus` 표에는 RLS를 켜고 정책을 만들지 않아요. publishable 키로 Data API에 물으면 표 권한이 없는 프로젝트는 `42501` `permission denied for table menus` 오류를, 권한이 있는 프로젝트는 빈 배열 `[]`을 돌려줘요. 어느 쪽이든 브라우저는 표를 바로 읽지 못해요.
- `DATABASE_URL`에는 데이터베이스 비밀번호가 들어 있어요. `NEXT_PUBLIC_`을 붙이면 빌드할 때 브라우저용 파일에 글자 그대로 박혀요.
- `Pool`은 연결 몇 개를 열어 두고 요청마다 빌려줘요. dev 서버는 파일을 저장할 때마다 모듈을 다시 읽어서, `globalThis`에 걸어 두지 않으면 저장할 때마다 Pool이 새로 생겨요.
- 함수 이름(`getMenus`, `addMenu`, `toggleMenuSoldOut`)과 돌려주는 `Menu` 모양을 지켜서 부르는 쪽은 저장하는 곳이 바뀐 것을 몰라요.

`lib/db.ts` (태그 `s114`)

```ts
import "server-only";
import { Pool } from "pg";

const connectionString = process.env.DATABASE_URL;

if (!connectionString) {
  throw new Error("DATABASE_URL이 없어요. .env.local을 확인하세요.");
}

// dev 서버는 파일을 고칠 때마다 이 파일을 다시 읽어요.
// 그때마다 연결 묶음(Pool)을 새로 만들지 않게 globalThis에 하나만 둬요.
const globalForDb = globalThis as unknown as { pool?: Pool };

export const pool = globalForDb.pool ?? new Pool({ connectionString, max: 5 });

if (process.env.NODE_ENV !== "production") {
  globalForDb.pool = pool;
}
```

## 실습

### 1. Next.js 19강의 저장이 어디로 가는지 보기

`npm run dev`를 켜고 `/admin`에서 바닐라라떼를 6000원으로 추가한 뒤 터미널에서 확인해요.

```bash
git status --short
tail -8 data/menus.json
git restore data/menus.json
```

`data/menus.json`이 바뀌었다고 나와요. 연습으로 넣은 메뉴는 마지막 줄로 되돌려요.

### 2. 표 만들기

`db/menus.sql` 파일을 만들어요. 1강에서 만든 프로젝트의 대시보드에서 SQL Editor를 열고, 이 내용을 붙여 넣고 Run을 눌러요.

```sql
-- Supabase SQL Editor에 붙여 넣고 Run을 눌러요
create table menus (
  id integer generated always as identity primary key,
  name text not null,
  price integer not null check (price > 0),
  sold_out boolean not null default false,
  image text not null default '/images/new.jpg',
  created_at timestamptz not null default now()
);

-- 브라우저용 API(anon 키)로는 못 읽게 막아 둬요. 서버의 pg 연결은 그대로 읽어요.
alter table menus enable row level security;

insert into menus (name, price, sold_out, image) values
  ('아메리카노', 4500, false, '/images/americano.jpg'),
  ('라떼', 5000, true, '/images/latte.jpg'),
  ('모카', 5500, false, '/images/mocha.jpg'),
  ('녹차', 4800, false, '/images/greentea.jpg');
```

RLS가 켜져 있고 정책이 없는지 확인해요. 첫 문장은 `relrowsecurity`가 `t`, 둘째 문장은 `0`이 나와요.

```sql
select relname, relrowsecurity from pg_class where relname = 'menus';
select count(*) from pg_policies where tablename = 'menus';
```

### 3. 패키지 설치

```bash
npm install pg server-only
npm install -D @types/pg
```

`npm warn ERESOLVE` 줄이 여러 번 나오는데 eslint 패키지끼리의 버전 경고라서 이번 설치와는 상관없어요. 끝에 `found 0 vulnerabilities`가 나오면 돼요.

`pg`는 Node에서 Postgres에 붙는 드라이버예요. `server-only`는 서버에서만 쓰는 파일이라고 표시해요. `@types/pg`는 타입 정보라서 개발용(`-D`)으로 받아요. 설치된 버전은 `pg` 8.23.1, `server-only` 0.0.1, `@types/pg` 8.23.1이에요.

### 4. `.env.local`에 `DATABASE_URL` 넣기

1. 대시보드에서 1강의 프로젝트를 열고 위쪽의 Connect를 눌러요. Transaction pooler 문자열을 복사해요. 포트가 6543인 문자열이에요.
2. `.env.local` 맨 아래에 `DATABASE_URL=`을 적고 그 뒤에 붙여요.
3. `[YOUR-PASSWORD]`를 대괄호까지 지우고 1강에서 적어 둔 데이터베이스 비밀번호로 바꿔요. 화면에 따라 `[YOUR-DATABASE-PASSWORD]`처럼 보일 수 있어요. 비밀번호에 `@`, `:`, `/`가 있으면 퍼센트 인코딩해요(`@`는 `%40`).

```dotenv
# Supabase 데이터베이스 (서버에서만 읽어요)
DATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@[POOLER-HOST]:6543/postgres
```

- Connect 창의 "Transaction pooler uses IPv6 by default" 안내는 전용 풀러 이야기예요. 그 아래 "Shared pooler"로 적힌 문자열은 공유 풀러라 IPv4로 붙어요. 무료 플랜의 Direct 문자열(`db.[PROJECT-REF].supabase.co:5432`)은 IPv6로만 붙어서 쓰지 않아요.
- Transaction pooler는 prepared statement를 지원하지 않아요. `pg`는 쿼리에 `name`을 줄 때만 이름 붙인 문장을 만들어서, 이 과정의 코드처럼 `name` 없이 보내면 돼요.

`npm run dev`를 켠 채로 저장하면 터미널에 `Reload env: .env.local`이 떠요. 처음 넣을 때는 이걸로 충분해요. 값을 바꿀 때는 dev를 껐다 켜요(문제 해결 참고).

### 5. `try.mjs`로 먼저 읽고, `lib/db.ts`와 `data/menus.ts` 바꾸기

Next에 넣기 전에 next-cafe 맨 위에 `try.mjs`를 만들어 연결을 확인해요. 19쪽과 27쪽에서 한 번씩 더 실행하니 이 강의를 마칠 때 지워요.

```js
import { Pool } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

const result = await pool.query("select id, name, price, sold_out from menus order by id");
console.log(result.rowCount);
console.log(result.rows);

await pool.end();
```

```bash
node --env-file=.env.local try.mjs
```

```text
4
[
  { id: 1, name: '아메리카노', price: 4500, sold_out: false },
  { id: 2, name: '라떼', price: 5000, sold_out: true },
  { id: 3, name: '모카', price: 5500, sold_out: false },
  { id: 4, name: '녹차', price: 4800, sold_out: false }
]
```

그다음 `lib/db.ts`를 핵심 개념의 코드대로 만들고, `data/menus.ts`를 바꿔요. 함수 이름과 `Menu` 타입은 Next.js 19강 그대로예요.

```ts
import "server-only";
import { cacheLife, cacheTag } from "next/cache";
import { pool } from "@/lib/db";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

// DB의 열 이름은 sold_out, 앱의 이름은 soldOut이에요.
type MenuRow = {
  id: number;
  name: string;
  price: number;
  sold_out: boolean;
  image: string;
};

function toMenu(row: MenuRow): Menu {
  return {
    id: row.id,
    name: row.name,
    price: row.price,
    soldOut: row.sold_out,
    image: row.image,
  };
}

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("DB에서 메뉴를 읽어요");
  const { rows } = await pool.query<MenuRow>(
    "select id, name, price, sold_out, image from menus order by id",
  );
  return rows.map(toMenu);
}

export async function addMenu(name: string, price: number): Promise<Menu> {
  const { rows } = await pool.query<MenuRow>(
    "insert into menus (name, price) values ($1, $2) returning id, name, price, sold_out, image",
    [name, price],
  );
  return toMenu(rows[0]);
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  const { rows } = await pool.query<MenuRow>(
    "update menus set sold_out = not sold_out where id = $1 returning id, name, price, sold_out, image",
    [id],
  );
  if (rows.length === 0) {
    throw new Error(`없는 메뉴예요: ${id}`);
  }
  return toMenu(rows[0]);
}
```

`toMenu` 없이 `pool.query<Menu>`로 `rows`를 그대로 돌려주면 `npx tsc --noEmit`은 조용한데 `/menu`에서 품절인 라떼에 주문 버튼이 보여요. `<Menu>`는 타입을 붙여 줄 뿐 열 이름을 확인하지 않아서, 화면이 읽는 `menu.soldOut`이 `undefined`가 돼요. 다 바꿨으면 `data/menus.json`은 지워요.

### 6. 확인하기

`/menu`에서 라떼에 품절 표시가 붙는지 보고, `/admin`에서 바닐라라떼(6000원)를 추가해요. SQL Editor에서 `select id, name, price, sold_out from menus order by id;`를 실행하면 5번 줄에 바닐라라떼가 있어요.

`/admin`에서 모카의 품절 버튼을 누르면 3번 줄의 `sold_out`이 `t`로 바뀌어요. 확인했으면 한 번 더 눌러 `판매 중`으로 되돌려요. 다음 강의에서 모카를 주문해요. 같은 표를 publishable 키로 Data API에 물어볼 수도 있어요. 따라 치지 않아도 돼요.

```bash
URL=https://[PROJECT-REF].supabase.co
KEY=sb_publishable_…
curl -s -w '\nHTTP %{http_code}\n' "$URL/rest/v1/menus?select=id,name,price" -H "apikey: $KEY"
```

1강에서 Grant API access 칸의 체크를 푼 프로젝트는 `permission denied for table menus`(`42501`)가, 켜 둔 프로젝트는 `HTTP 200`과 빈 배열 `[]`이 와요. 둘 다 정상이에요.

### 7. 메뉴 지우기 더하기

Next.js 19강에는 없던 메뉴 삭제를 더해요. `/admin`에 로그인 확인이 없어서 이 버튼은 화면을 연 사람이면 누구나 눌러요. 내 컴퓨터에서만 켜는 동안은 괜찮지만, 3강에서 확인을 넣기 전에는 배포하지 않아요.

`data/menus.ts` 맨 아래에 `deleteMenu`를 붙여요.

```ts
export async function deleteMenu(id: number): Promise<void> {
  const { rowCount } = await pool.query("delete from menus where id = $1", [
    id,
  ]);
  if (rowCount === 0) {
    throw new Error(`없는 메뉴예요: ${id}`);
  }
}
```

- `where id = $1`이 지울 줄을 하나로 좁혀요. `where`를 빠뜨리면 표의 메뉴가 모두 지워져요.
- `delete`는 돌려받을 줄이 없어서 `rowCount`(지운 줄 수)를 봐요. 0이면 그런 메뉴가 없으니 `toggleMenuSoldOut`처럼 오류를 던져요.

`app/admin/actions.ts`의 import에 `deleteMenu`를 더하고, 맨 아래에 서버 액션을 붙여요.

```ts
export async function removeMenu(id: number) {
  await deleteMenu(id);
  updateTag("menus");
}
```

`app/admin/page.tsx`에서 `import { removeMenu } from "./actions";`를 더하고, 메뉴 줄의 `SoldOutToggle` 옆에 폼을 둬요. `bind(null, m.id)`가 그 줄의 id를 첫 인자로 미리 묶어 둬요. 서버 컴포넌트 안의 폼이라 클라이언트 컴포넌트를 새로 만들지 않아도 돼요.

```tsx
<form action={removeMenu.bind(null, m.id)}>
  <button className="text-sm text-red-700 underline">삭제</button>
</form>
```

`/admin`에서 바닐라라떼의 삭제를 누르면 목록에서 사라지고, 표에는 네 줄이 남아요.

### 8. `.env.example`에 자리 적기 (배포는 3강 뒤에 해요)

**지금은 배포하지 않아요.** 배포하면 주소를 아는 누구나 `/admin`에서 메뉴를 지울 수 있어요. 오늘은 `.env.example`에 이름과 모양만 적어 둬요.

```dotenv
# Supabase 데이터베이스 연결 문자열 (서버에서만 읽어요, NEXT_PUBLIC_을 붙이지 않아요)
# Supabase 대시보드 > Connect > Transaction pooler 값을 넣고 [YOUR-PASSWORD]를 바꿔요
DATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@[POOLER-HOST]:6543/postgres
```

Vercel에는 아직 `DATABASE_URL`을 넣지 않아요. 3강 실습 7에서 사장님 확인을 넣고 쿠키 없는 `curl`이 막히는 것을 본 뒤에 아래 두 가지를 준비하고 배포해요.

**운영용 프로젝트를 따로 만들어요.** 지금 쓰는 프로젝트에는 연습하며 바꾼 메뉴가 들어 있고, 3강에서는 예시 계정도 만들어요. 배포한 사이트에 `.env.local`과 같은 문자열을 넣으면 내 컴퓨터에서 메뉴를 지울 때 손님 화면에서도 사라져요. Vercel의 Production에는 새로 만든 운영용 프로젝트의 문자열을 넣고, `.env.local`과 Vercel의 Preview에는 지금 쓰는 연습용 프로젝트의 문자열을 넣어요. 새 프로젝트에는 표가 없으니 SQL Editor에서 `db/menus.sql`을 한 번 더 실행해요. 무료 플랜은 켜 둔 프로젝트가 2개까지라서 연습용과 운영용이면 한도가 차요([Supabase 요금 안내](https://supabase.com/docs/guides/platform/billing-on-supabase)).

**데이터베이스 연결을 암호화해요.** Supabase는 암호화하지 않은 연결도 기본으로 받고([SSL 안내](https://supabase.com/docs/guides/platform/ssl-enforcement)), `pg`는 따로 적지 않으면 암호화 없이 연결해요. 연결 문자열 맨 뒤에 `?uselibpqcompat=true&sslmode=require`를 붙이면 `lib/db.ts`를 고치지 않아도 암호화해요. 자체 서명 인증서를 넣은 로컬 Postgres 18에 연결하고 `pg_stat_ssl`을 조회하면 붙이기 전에는 `{ ssl: false, version: null }`, 붙인 뒤에는 `{ ssl: true, version: 'TLSv1.3' }`이 나와요. `?sslmode=require`만 붙이면 지금 `pg`는 인증서까지 확인해서 `Error: self-signed certificate in certificate chain`으로 멈춰요.

`.env.local`에도 똑같이 붙이고 dev를 껐다 켜서 `/menu`가 열리는지 봐요. 그다음 대시보드의 Database Settings, SSL Configuration에서 Enforce SSL on incoming connections를 켜면 암호화하지 않은 연결은 끊겨요. 이렇게 연결하면 주고받는 내용은 암호화하지만 서버의 인증서는 확인하지 않아요. 다른 서버가 Supabase인 척하는 것까지 막으려면 대시보드에서 인증서를 내려받아 `sslmode=verify-full&sslrootcert=인증서 파일 경로`로 적어요.

Vercel 같은 서버리스는 짧은 연결을 많이 열어서 6543번 Transaction pooler가 맞아요. `getMenus`는 빌드할 때 페이지를 미리 만들면서 표를 읽어서, 값이 없으면 빌드가 이렇게 멈춰요. 그래서 `DATABASE_URL`을 넣기 전에는 `git push origin main`을 해도 이 앱은 배포되지 않아요.

```text
Error: Failed to collect configuration for /api/menus
  [cause]: Error: DATABASE_URL이 없어요. .env.local을 확인하세요.
> Build error occurred
Error: Failed to collect page data for /api/menus
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install pg server-only` | Postgres 드라이버와 서버 전용 표시를 설치해요 |
| `npm install -D @types/pg` | `pg`의 타입을 개발용으로 설치해요 |
| `node --env-file=.env.local try.mjs` | `.env.local`을 읽고 스크립트로 표를 읽어요 |
| `select id, name, price, sold_out from menus order by id;` | 화면에서 바꾼 것이 표에 들어갔는지 봐요 |
| `npx tsc --noEmit` | 타입 오류를 봐요. 열 이름이 틀린 것은 찾지 못해요 |
| `npm run build` | 빌드할 때 표를 읽는지 확인해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `DATABASE_URL이 없어요. .env.local을 확인하세요.` | 줄이 없거나 이름이 달라요 | `.env.local`에 `DATABASE_URL` 줄을 넣고 저장해요. 처음 넣는 값은 dev를 끄지 않아도 `Reload env` 뒤에 읽어요 |
| `password authentication failed` (`28P01`) | 비밀번호가 틀렸어요 | 고친 뒤 dev를 껐다 켜요. 이미 만든 Pool은 옛 값을 계속 써요 |
| `connect ECONNREFUSED 127.0.0.1:5432` | `node`가 `.env.local`을 읽지 않았어요 | `node --env-file=.env.local`로 실행해요 |
| `You're importing a module that depends on "server-only" into a React Client Component` | 클라이언트 컴포넌트가 `lib/db`를 불렀어요 | 클라이언트 컴포넌트는 지금처럼 `/api/menus`를 fetch해요 |
| 품절인데 주문 버튼이 보여요 | `sold_out`을 `soldOut`으로 옮기지 않았어요 | `toMenu`를 거쳐 돌려줘요 |
| Data API가 `permission denied for table menus` (`42501`)를 돌려줘요 | publishable 키의 역할에 표 권한(`GRANT`)이 없어요 | 정상이에요. 표는 서버의 pg로 읽어요 |
| Data API가 `[]`를 돌려줘요 | 표 권한은 있고 RLS 정책이 없어요 | 정상이에요. 표는 서버의 pg로 읽어요 |
| 빌드에서 `Failed to collect page data` | 빌드 환경에 `DATABASE_URL`이 없어요 | 내 컴퓨터면 `.env.local`을 확인해요. Vercel이면 3강에서 사장님 확인을 넣은 뒤에 환경 변수를 넣고 다시 배포해요 |
| `.next/static`에서 연결 문자열이 보여요 | `NEXT_PUBLIC_DATABASE_URL`을 썼어요 | 이름은 `DATABASE_URL` 하나만 쓰고, 이미 올렸다면 데이터베이스 비밀번호를 바꿔요 |
| `self-signed certificate in certificate chain` | 연결 문자열에 `sslmode=require`만 적었어요 | 끝을 `?uselibpqcompat=true&sslmode=require`로 고쳐요 |
| `syntax error at or near "s"` (`42601`) | 값을 SQL 문자열에 이어 붙였어요 | 값은 `$1` 자리로 따로 보내요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

장 내용은 `tools/slides.py`(표지부터 3파트)와 `tools/slides2.py`(4파트부터 끝, 순서와 `deck.json`)에 있고, `tools/gen.py`가 둘을 읽어 `slides/*.html`을 만들어요. `tools/variants/`는 오류 장면에 잠깐 넣은 파일, `tools/out/`은 실제 출력과 화면이에요.

- 코드는 next-cafe 태그 `s112`에서 시작해 `s114`에서 끝나요. 이 챕터의 코드 전부는 `git diff s112 s114`예요. 저장하는 곳만 옮긴 상태는 태그 `s114-move`이고, 16쪽의 `git diff --stat`은 `s112`와 `s114-move`를 비교했어요. `s114`는 그 위에 메뉴 삭제(`data/menus.ts`의 `deleteMenu`, `app/admin/actions.ts`의 `removeMenu`, `app/admin/page.tsx`의 삭제 폼)를 더했어요. 옮기기에서 바뀐 파일은 `.env.example`, `data/menus.ts`, `db/menus.sql`(새 파일), `lib/db.ts`(새 파일), `package.json`, `package-lock.json`이고 `data/menus.json`을 지웠어요.
- 출력은 Node.js v26.14.0, npm 11.21.3, Next.js 16.5.1(Turbopack), pg 8.23.1, @types/pg 8.23.1, server-only 0.0.1, Supabase CLI 3.6.0으로 받았어요.
- Supabase는 수강생의 클라우드 프로젝트 대신 로컬 스택(`/home/claude/sb114`, API 56321, DB 56322, Studio 56323, Mailpit 56324)을 썼고, dev 서버는 3114번 포트에서 켰어요. 슬라이드에는 기본값 54321, 54322, 54323, 3000으로 바꿔 적었어요(`gen.py`의 `loc()`).
- SQL Editor와 Table Editor 화면(6~7쪽)은 로컬 Studio예요. 프로젝트 이름 자리와 왼쪽 메뉴 일부가 클라우드 대시보드와 달라요.
- 데이터베이스 비밀번호와 키는 로컬 기본값이어도 앞부분만 남기고 가렸어요(`pos•••••`, `sb_publishable_…`). `capture.sh` 10단계의 sed가 `tools/out/`으로 옮기면서 가려요. 비밀번호는 `DBPW` 환경 변수로 넘겨요.
- 터미널 장면은 실제 출력에서 필요한 줄만 옮겼어요. `npm install`의 `npm warn` 줄, 긴 오류의 나머지 줄, `git diff --stat`의 `package-lock.json` 줄의 `+` 표시는 잘랐고, `NEXT_PUBLIC_` 장면의 grep 결과는 한 줄을 두 줄로 나눠 옮겼어요.
- 18쪽의 Pool 개수는 `lib/db.ts`에 `console.log("새 Pool을 만들어요")`를 잠깐 넣고, dev를 켠 채 파일을 네 번 저장하며 `/admin`의 품절 버튼을 누른 로그예요(없을 때 10번, 있을 때 2번). 있을 때도 2번인 것은 dev 서버가 주 스레드와 작업 스레드에서 `lib/db.ts`를 한 번씩 불러오고, `globalThis`가 스레드마다 따로 있기 때문이에요(Next.js 16.5.1에서 `threadId`를 찍어 확인, 2026-12-23). `console.log`를 넣은 자리는 기록하지 않았어요.
- 23쪽의 틀린 비밀번호는 dev를 켠 채 값만 바꾸면 옛 Pool이 남아 그대로 저장돼서, dev를 다시 켠 뒤의 로그와 화면을 썼어요.
- 로컬 Data API는 키를 검사하지 않아서 키 없이 물어도 `[]`가 와요. 19쪽은 publishable 키를 붙인 요청만 보여 줘요.
- 28쪽의 Connect 창은 강사 계정에서 2026-12-15에 찍었어요. 프로젝트 ID는 모자이크로 가렸어요.
- 31쪽의 Vercel Environment Variables 화면(`vercel-env.png`)은 캡처가 아니라 다시 그린 그림이에요. 실제 화면을 찍지 않고 `tools/mock/vercel-env.html`을 `node ../tools/mockshot.js tools/mock/vercel-env.html tools/out/shots/vercel-env.png 820 560`으로 그렸어요. 메뉴와 단추 모양은 실제 Vercel과 다를 수 있고, 값(`postgres.prodabcdefghijk:example-password@…`)은 예시예요. 그림 아래에도 다시 그린 화면이라고 적었어요. 실제 화면을 찍으면 같은 이름으로 바꿔 넣고 `gen.py`를 다시 실행해요.
- 실습 8의 암호화 결과는 2026-12-31에 `postgres:18`(18.7) 컨테이너에 연습용 인증 기관으로 서명한 인증서를 넣고, Node.js 22.24.0과 `pg` 8.23.1(pg-connection-string 2.14.1)로 `select ssl, version from pg_stat_ssl where pid = pg_backend_pid()`를 조회한 결과예요. `pg_hba.conf`를 `hostssl`만 받게 바꾸면 붙이지 않은 문자열은 `no pg_hba.conf entry … no encryption`으로 거절되고, 붙인 문자열은 연결됐어요. `sslmode=verify-full&sslrootcert=./ca.crt`도 연결됐어요. 클라우드 풀러에서는 확인하지 않았어요. 풀러를 거치면 `pg_stat_ssl`은 풀러와 데이터베이스 사이의 연결을 보여 주니, 클라우드에서는 Enforce SSL을 켠 뒤에도 연결되는지로 확인해요. Vercel에서 `sslrootcert`를 쓰려면 인증서 파일이 배포에 들어가야 하는데 이 방법도 시험하지 않았어요.
- 운영용 프로젝트를 나누는 근거는 Supabase 문서 [Managing Environments](https://supabase.com/docs/guides/deployment/managing-environments), Production과 Preview에 다른 값을 넣는 법은 Vercel 문서 [Environment variables](https://vercel.com/docs/environment-variables), `sslmode` 값의 뜻은 [pg-connection-string README](https://github.com/brianc/node-postgres/tree/master/packages/pg-connection-string)와 [node-postgres SSL](https://node-postgres.com/features/ssl)이에요. 모두 2026-12-31에 확인했어요.
- 연결 문자열 세 가지의 주소, 포트, IPv4와 IPv6, 사용자 이름 모양과 prepared statement 내용은 Supabase 문서(Connect to your database)를 옮겼어요. 클라우드 Transaction pooler에서 next-cafe를 직접 실행해 보지는 않았어요.

다시 만들 때는 이 챕터 폴더에서 `python3 tools/gen.py slides`, `node ../tools/build_player.js slides supabase-database-slides.html`, `node ../tools/boxcheck.js slides` 순서로 쳐요. 출력과 화면을 다시 받는 순서는 `tools/capture.sh`에 있어요. 돌리기 전에 로컬 Supabase 스택, Next.js 19강의 공지 서버(127.0.0.1:8000), 글꼴 목업 서버(127.0.0.1:3912)를 켜고, 비밀번호와 작업 폴더를 `DBPW`, `PROJ`로 넘겨요. 8단계(Pool 개수)는 파일을 직접 저장하며 받는 장면이라 주석으로만 적었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Supabase 1강 · Supabase 소개](../113-supabase-intro) · [커리큘럼](../README.md) · [다음: Supabase 3강 · 로그인과 사용자별 데이터 →](../115-supabase-auth)

<!-- /curriculum:nav -->
