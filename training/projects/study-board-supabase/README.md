# 스터디 게시판에 로그인과 대표 사진 붙이기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Supabase | 응용 | 4시간 | Supabase 1~4강 |

<!-- /curriculum:top -->

> Next.js 과목에서 만든 스터디 모집 게시판의 글을 Supabase의 `posts` 표로 옮기고, 로그인한 사람만 글을 쓰고 자기 글만 마감하게 해요. 글마다 대표 사진도 올려요. Supabase 과목에서 배운 연결 문자열, `pg`와 `lib/db.ts`, 이메일 로그인과 `getClaims`, Storage 버킷과 정책을 카페 앱이 아닌 다른 앱에 다시 붙여 봐요.

## 완성하면

- 글이 `data/posts.json` 파일이 아니라 Supabase의 `posts` 표에 있어요. 파일을 지워도 `/`에 글 6개가 그대로 나와요.
- 위쪽 메뉴에 로그인 링크가 생기고, 로그인하지 않고 `/new`를 열면 `/login`으로 가요.
- 새 글에는 쓴 사람의 아이디가 함께 적혀요. 상세 페이지의 마감 버튼은 그 글을 쓴 사람에게만 보이고, 다른 사람이 마감을 불러도 표가 바뀌지 않아요.
- 글쓰기 폼에서 사진을 고르면 Storage의 공개 버킷 `post-images`에 올라가고, 상세 페이지 맨 위에 그 사진이 나와요.
- Vercel에 배포한 주소에서도 로그인하고 사진과 함께 글을 쓸 수 있어요.

## 준비

- Next.js 미니 프로젝트([스터디 모집 게시판](../study-board))를 끝낸 폴더, 또는 그 예시 답안에서 시작해요. `data/posts.json`에 글 6개가 있고, `data/posts.ts`의 `getPosts`, `addPost`, `togglePostClosed`와 `app/actions.ts`의 `createPost`, `toggleClosed`가 있는 상태예요.
- supabase.com 계정과, Next.js 10강에서 만든 Vercel 계정을 써요. 무료 계정은 Supabase 프로젝트를 2개까지 만들어요. 카페 앱 프로젝트와 합쳐 2개면 돼요.
- 연습 계정은 예시 주소 `a@example.com`, `b@example.com`으로 만들어요. 진짜 이메일은 쓰지 않아요.
- 시작 파일은 없어요. 예시 답안의 파일은 아래 경로로 가요.

| 답안 파일 | 프로젝트 경로 | 단계 |
| --- | --- | --- |
| `posts.sql` | `db/posts.sql` | 2 |
| `move-posts.mjs` | `move-posts.mjs` (다 옮기면 지워요) | 2 |
| `db.ts` | `lib/db.ts` | 3 |
| `posts.ts` | `data/posts.ts` | 3, 5, 6 |
| `supabase-proxy.ts` | `lib/supabase/proxy.ts` | 4 |
| `actions.ts` | `app/actions.ts` | 5, 6 |
| `page.tsx` | `app/posts/[id]/page.tsx` | 5, 6 |
| `storage.sql` | `db/storage.sql` | 6 |

## 단계

### 1. Supabase 프로젝트를 만들고 값 세 개를 챙겨요

- supabase.com에서 New project로 `study-board` 프로젝트를 만들어요. 지역은 서울 근처로 골라요.
- Database password는 Generate로 만들고 따로 적어 둬요.
- 위쪽 Connect를 눌러 세 값을 메모장에 모아요. Transaction pooler 연결 문자열(6543번 포트), Framework 탭에서 Next.js와 App Router를 골랐을 때 나오는 프로젝트 주소와 publishable 키예요.
- secret 키는 복사하지 않아요.

<details><summary>힌트</summary>

연결 문자열의 `[YOUR-PASSWORD]`는 대괄호까지 지우고 적어 둔 비밀번호로 바꿔요. 비밀번호에 `@`가 있으면 `%40`으로 바꿔요. 셋 중 어느 값을 몇 단계에서 쓰는지 메모 옆에 적어 두면 헷갈리지 않아요.

</details>

다시 볼 강의: [Supabase 소개](../../113-supabase-intro)

### 2. posts 표를 만들고 JSON 글을 옮겨요

- `db/posts.sql`을 만들어 SQL Editor에서 실행해요. 열은 `posts.json`의 칸과 같고, 이름은 `created_at`처럼 밑줄로 적어요.
  - `id`는 `"p1"` 같은 글자라서 `text primary key`예요. 주소 `/posts/p1`이 그대로 열려요.
  - `capacity`는 0보다 커야 하고, `joined`와 `closed`, `created_at`에는 기본값을 둬요.
  - 5단계와 6단계에서 쓸 `user_id`(`auth.users`의 `id`를 가리켜요)와 `image` 열도 지금 같이 만들어요.
  - 표를 만든 뒤 RLS를 켜고 정책은 만들지 않아요.
- `npm install pg server-only`와 `npm install -D @types/pg`로 패키지를 설치해요.
- `.env.local`에 `DATABASE_URL`을 넣고, `.env.example`에는 이름과 모양만 적어요.
- 프로젝트 맨 위에 `move-posts.mjs`를 만들어 `data/posts.json`을 읽고 글마다 `insert`해요. 값은 `$1`부터 `$9`까지 자리로 따로 보내요.
- `node --env-file=.env.local move-posts.mjs`로 한 번만 실행하고, SQL Editor에서 6줄이 들어갔는지 봐요.

<details><summary>힌트</summary>

`--env-file`을 빠뜨리면 `connect ECONNREFUSED 127.0.0.1:5432`가 나와요. 두 번 실행하면 `duplicate key value violates unique constraint "posts_pkey"`로 멈춰요. 이미 옮겨졌다는 뜻이니 그대로 두면 돼요.

</details>

다시 볼 강의: [데이터베이스 사용하기](../../114-supabase-database), [제약 조건으로 테이블 설계하기](../../37-sql-constraints)

### 3. 게시판이 posts 표를 읽게 바꿔요

- `lib/db.ts`에 `server-only`와 `Pool` 하나를 둬요. `DATABASE_URL`이 없으면 오류를 던지고, dev에서는 `globalThis`에 걸어 둬요.
- `data/posts.ts`의 함수 이름(`getPosts`, `addPost`, `togglePostClosed`)은 그대로 두고 속만 SQL로 바꿔요. 그러면 페이지와 컴포넌트는 고치지 않아도 돼요.
- `getPosts`는 `"use cache"`와 `cacheTag("posts")`를 그대로 두고 `order by created_at desc`로 새 글부터 읽어요.
- 표의 한 줄을 앱의 `Post` 모양으로 옮기는 `toPost`를 만들어요. `created_at`은 `toISOString().slice(0, 10)`으로 `"2026-12-06"` 같은 글자로 바꿔요.
- `addPost`는 `` `p${Date.now()}` ``로 새 번호를 지어 `insert ... returning`해요. `togglePostClosed`는 `update ... where id = $1 returning`이에요.
- 확인이 끝나면 `data/posts.json`과 `move-posts.mjs`를 지워요.

<details><summary>힌트</summary>

`toPost` 없이 `pool.query<Post>`로 줄을 그대로 돌려주면 타입 검사는 조용해요. 하지만 열 이름이 `created_at`이라 화면의 `post.createdAt`은 비어요. 카페 앱의 `sold_out`과 `soldOut`처럼 이름을 옮기는 곳을 한 군데 둬요.

</details>

다시 볼 강의: [데이터베이스 사용하기](../../114-supabase-database)

### 4. 이메일로 가입하고 로그인해요

- `npm install @supabase/supabase-js @supabase/ssr`로 설치하고, `.env.local`과 `.env.example`에 `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`를 더해요.
- 대시보드의 Authentication › Sign In / Providers › Email에서 Confirm email을 꺼요.
- 3강의 파일을 가져와요. `lib/supabase/server.ts`, `lib/supabase/proxy.ts`, 맨 위 `proxy.ts`, `app/login/actions.ts`, `app/login/page.tsx`, `components/LoginForm.tsx`, `components/UserMenu.tsx`예요.
- 바꿀 곳은 둘이에요. `lib/supabase/proxy.ts`가 지키는 주소를 `/my-orders`에서 `/new`로, 로그인 Action이 보내는 곳을 `/my-orders`에서 `/`로 바꿔요.
- `app/layout.tsx`의 메뉴 줄 오른쪽에 `<Suspense fallback={null}><UserMenu /></Suspense>`를 넣어요.
- 로그아웃한 채 `curl -si http://localhost:3000/new | head -2`를 쳐서 `307`과 `location: /login`을 봐요.

<details><summary>힌트</summary>

모든 페이지가 500이고 `Your project's URL and Key are required`가 보이면 두 값의 이름이 틀렸거나 dev를 다시 켜지 않은 거예요. 로그인하지 않았는데 `/new`가 열리면 `proxy.ts`가 `app` 폴더 안에 있는지 봐요. `package.json` 옆에 있어야 해요.

</details>

다시 볼 강의: [로그인과 사용자별 데이터](../../115-supabase-auth)

### 5. 글쓴이를 적고 내 글만 마감해요

- `createPost`에서 zod 검사를 통과하면 `getClaims()`의 `sub`를 꺼내요. 없으면 "로그인하고 글을 써 주세요"를 돌려줘요.
- `addPost`에 `userId`를 더해 `user_id` 열에 넣어요. 폼에는 아이디 칸을 두지 않아요.
- `togglePostClosed(id, userId)`는 `where id = $1 and user_id = $2`로 바꿔요. 바뀐 줄이 없으면 오류를 던져요.
- `toggleClosed`도 `getClaims()`에서 꺼낸 아이디를 넘겨요.
- 상세 페이지는 로그인한 사람의 `sub`와 `post.userId`가 같을 때만 "글쓴이 메뉴"를 보여 줘요.
- a로 글을 쓰고 로그아웃한 뒤 b로 가입해서 같은 글을 열어 봐요. 마감 버튼이 없어야 해요. 옮겨 온 옛 글은 `user_id`가 비어 있어서 아무도 마감하지 못해요.

<details><summary>힌트</summary>

버튼을 숨기는 것만으로는 막지 못해요. Server Action은 누구나 부를 수 있는 POST 주소라서, 실제로 막는 건 서버의 `where user_id = $2`예요. 누가 쓴 글인지는 SQL Editor에서 `select p.id, u.email, p.title, p.closed from posts p join auth.users u on u.id = p.user_id;`로 봐요.

</details>

다시 볼 강의: [로그인과 사용자별 데이터](../../115-supabase-auth)

### 6. 글마다 대표 사진을 올려요

- Storage에서 `post-images` 버킷을 만들고 Public bucket을 켜요.
- `db/storage.sql`에 로그인한 사람(`authenticated`)이 `post-images`에 올릴 수 있는 insert 정책을 적어 실행해요.
- `components/PostForm.tsx`의 버튼 위에 `<input name="photo" type="file" accept="image/*" />`를 더해요.
- `createPost`에서 사진을 골랐을 때만 `upload`로 올리고, `getPublicUrl`로 받은 주소를 `addPost`의 마지막 인자로 넘겨 `image` 열에 적어요. 파일 이름은 코드가 지어요(올린 시각과 원래 확장자).
- `next.config.ts`의 `images.remotePatterns`에 `` new URL(`${process.env.NEXT_PUBLIC_SUPABASE_URL}/storage/v1/object/public/**`) ``를 더해요.
- 상세 페이지 맨 위에 `post.image`가 있을 때만 `next/image`로 사진을 보여 줘요.

<details><summary>힌트</summary>

정책 없이 올리면 "사진을 못 올렸어요: new row violates row-level security policy"가 나와요. 사진은 1MB보다 작은 것으로 해 봐요. Server Action은 기본으로 1MB까지만 받아요.

</details>

다시 볼 강의: [파일 저장소 (Storage)](../../116-supabase-storage)

### 7. Vercel에 배포하고 배포한 곳에서 글을 써 봐요

- 게시판을 GitHub에 올리고 Vercel에 연결해요. `.env.local`은 올라가지 않았는지 `git status`로 먼저 봐요.
- Vercel의 Settings › Environment Variables에 `DATABASE_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` 세 값을 넣고 다시 배포해요.
- 배포한 주소에서 a로 로그인해 사진과 함께 글을 써요. SQL Editor의 `posts` 표와 Storage의 `post-images`에 새 줄과 새 파일이 생겼는지 봐요.

<details><summary>힌트</summary>

`getPosts`는 빌드할 때 표를 읽어서, `DATABASE_URL`이 없으면 빌드가 멈춰요. `NEXT_PUBLIC_` 값은 빌드할 때 코드에 적히니 바꾼 뒤에는 다시 배포해요.

</details>

다시 볼 강의: [빌드와 배포](../../103-next-deploy), [데이터베이스 사용하기](../../114-supabase-database), [로그인과 사용자별 데이터](../../115-supabase-auth)

## 마무리 체크리스트

- [ ] `data/posts.json`을 지웠는데도 `/`에 옮겨 온 글 6개가 새 글부터 나와요
- [ ] 로그인하지 않고 `/new`를 열면 `/login`으로 가요
- [ ] a로 쓴 글의 글쓴이 메뉴가 b로 로그인하면 보이지 않고, 옮겨 온 옛 글에는 아무에게도 보이지 않아요
- [ ] 사진을 골라 쓴 글의 `image` 열에 Storage 공개 주소가 들어 있고, 상세 페이지에 사진이 나와요
- [ ] `DATABASE_URL`에는 `NEXT_PUBLIC_`이 붙지 않았고, secret 키는 어디에도 넣지 않았어요
- [ ] 배포한 주소에서 쓴 글이 SQL Editor의 `posts` 표에 보여요

## 더 해 보기

- 사진을 `<내 아이디>/<올린 시각>.<확장자>` 경로에 올리고, 영수증 정책처럼 첫 폴더가 내 아이디일 때만 올리게 정책을 바꿔 보세요. ([파일 저장소 (Storage)](../../116-supabase-storage))
- 신청하기 버튼을 Server Action으로 바꿔 `joined`를 표에서 1 올려 보세요. `where id = $1 and joined < capacity`를 붙이면 자리가 없을 때 바뀌는 줄이 0이 돼요.
- 내가 쓴 글만 모아 보는 `/my-posts`를 만들어 보세요. 카페 앱의 `/my-orders`처럼 `where user_id = $1`로 읽어요. ([로그인과 사용자별 데이터](../../115-supabase-auth))

## 예시 답안

다 해 본 뒤에 비교해 보세요. 함수 안의 줄 순서나 이름이 달라도 화면과 표가 같으면 괜찮아요. 파일은 [solution](./solution) 폴더에 모두 있어요. 3강에서 가져와 그대로 쓰는 파일(`lib/supabase/server.ts`, `proxy.ts`, 로그인 화면)은 넣지 않았어요.

`db/posts.sql`

```sql
-- Supabase SQL Editor에 붙여 넣고 Run을 눌러요
create table posts (
  id text primary key,
  title text not null,
  topic text not null,
  place text not null,
  capacity integer not null check (capacity > 0),
  joined integer not null default 0 check (joined >= 0),
  closed boolean not null default false,
  body text not null,
  created_at timestamptz not null default now(),
  -- 글을 쓴 사람(5단계). 옮겨 온 옛 글은 비어 있어요
  user_id uuid references auth.users (id) on delete set null,
  -- 대표 사진의 공개 주소(6단계). 사진이 없으면 비어 있어요
  image text
);

-- 브라우저용 API(publishable 키)로는 못 읽게 막아 둬요. 서버의 pg 연결은 그대로 읽어요.
alter table posts enable row level security;
```

psql로 같은 파일을 넣고 RLS를 확인한 출력이에요.

```text
CREATE TABLE
ALTER TABLE
```

```text
 relname | relrowsecurity
---------+----------------
 posts   | t
(1 row)

 count
-------
     0
(1 row)
```

`move-posts.mjs`

```js
// data/posts.json의 글을 posts 표로 한 번만 옮겨요. 다 옮기면 이 파일은 지워요.
import { readFile } from "node:fs/promises";
import { Pool } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

const posts = JSON.parse(await readFile("data/posts.json", "utf8"));

for (const p of posts) {
  await pool.query(
    `insert into posts (id, title, topic, place, capacity, joined, closed, body, created_at)
     values ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
    [p.id, p.title, p.topic, p.place, p.capacity, p.joined, p.closed, p.body, p.createdAt],
  );
  console.log(`${p.id} ${p.title}`);
}

const { rows } = await pool.query("select count(*) from posts");
console.log(`posts 표에 ${rows[0].count}개가 있어요`);

await pool.end();
```

```text
$ node --env-file=.env.local move-posts.mjs
p6 주말 아침 SQL 문제 풀이
p5 Git 충돌 같이 풀어 볼 사람
p4 파이썬 클래스 복습 모임
p3 Next.js 처음부터 같이 읽기
p2 파이썬 데이터 분석 스터디
p1 SQL 기초 문법 한 바퀴
posts 표에 6개가 있어요
```

```sql
select id, title, joined, capacity, closed, user_id from posts order by created_at desc;
```

```text
 id |           title            | joined | capacity | closed | user_id
----+----------------------------+--------+----------+--------+---------
 p6 | 주말 아침 SQL 문제 풀이    |      2 |        6 | f      |
 p5 | Git 충돌 같이 풀어 볼 사람 |      4 |        4 | f      |
 p4 | 파이썬 클래스 복습 모임    |      3 |        8 | f      |
 p3 | Next.js 처음부터 같이 읽기 |      1 |        5 | f      |
 p2 | 파이썬 데이터 분석 스터디  |      6 |        6 | t      |
 p1 | SQL 기초 문법 한 바퀴      |      5 |       10 | f      |
(6 rows)
```

`data/posts.ts` (가운데 부분)

```ts
const COLUMNS =
  "id, title, topic, place, capacity, joined, closed, body, created_at, user_id, image";

function toPost(row: PostRow): Post {
  return {
    id: row.id,
    title: row.title,
    topic: row.topic,
    place: row.place,
    capacity: row.capacity,
    joined: row.joined,
    closed: row.closed,
    body: row.body,
    createdAt: row.created_at.toISOString().slice(0, 10),
    userId: row.user_id,
    image: row.image,
  };
}

export async function getPosts(): Promise<Post[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("posts");
  console.log("DB에서 글을 읽어요");
  const { rows } = await pool.query<PostRow>(
    `select ${COLUMNS} from posts order by created_at desc`,
  );
  return rows.map(toPost);
}

// userId는 폼이 아니라 로그인 토큰(getClaims의 sub)에서 꺼낸 값만 넘겨요.
export async function addPost(
  title: string,
  topic: string,
  place: string,
  capacity: number,
  body: string,
  userId: string,
  image: string | null = null,
): Promise<Post> {
  const id = `p${Date.now()}`;
  const { rows } = await pool.query<PostRow>(
    `insert into posts (id, title, topic, place, capacity, body, user_id, image)
     values ($1, $2, $3, $4, $5, $6, $7, $8)
     returning ${COLUMNS}`,
    [id, title, topic, place, capacity, body, userId, image],
  );
  return toPost(rows[0]);
}

// 글쓴이가 맞을 때만 바꿔요. 남의 글이면 바뀐 줄이 없어요.
export async function togglePostClosed(
  id: string,
  userId: string,
): Promise<Post> {
  const { rows } = await pool.query<PostRow>(
    `update posts set closed = not closed
     where id = $1 and user_id = $2
     returning ${COLUMNS}`,
    [id, userId],
  );
  if (rows.length === 0) {
    throw new Error(`내 글이 아니거나 없는 글이에요: ${id}`);
  }
  return toPost(rows[0]);
}
```

`app/actions.ts` (`createPost`의 뒷부분과 `toggleClosed`)

```ts
  // 글쓴이는 폼이 아니라 로그인 토큰에서 꺼내요
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    return { message: "로그인하고 글을 써 주세요", values };
  }

  // 사진은 골랐을 때만 올려요. 파일 이름은 코드가 정해요(올린 시각 + 원래 확장자).
  let image: string | null = null;
  const photo = formData.get("photo");
  if (photo instanceof File && photo.size > 0) {
    const ext = photo.name.split(".").pop();
    const path = `${Date.now()}.${ext}`;
    const { error } = await supabase.storage
      .from("post-images")
      .upload(path, photo);
    if (error) {
      return { message: `사진을 못 올렸어요: ${error.message}`, values };
    }
    image = supabase.storage.from("post-images").getPublicUrl(path).data
      .publicUrl;
  }

  const { title, topic, place, capacity, body } = result.data;
  const post = await addPost(title, topic, place, capacity, body, userId, image);
  updateTag("posts");
  redirect(`/posts/${post.id}`);
}

export async function toggleClosed(id: string) {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    throw new Error("로그인하고 마감해 주세요");
  }
  await togglePostClosed(id, userId);
  updateTag("posts");
}
```

`app/posts/[id]/page.tsx` (바뀐 부분)

```tsx
  // 지금 로그인한 사람이 이 글을 썼는지 봐요
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const isMine = !!data?.claims?.sub && data.claims.sub === post.userId;

  return (
    <main className="p-10">
      {post.image && (
        <Image
          src={post.image}
          alt={post.title}
          width={640}
          height={360}
          className="mb-6 rounded-xl"
        />
      )}
      {/* 제목, 소개, 신청하기는 그대로예요 */}
      {isMine && (
        <div className="mt-6 flex items-center gap-3">
          <span className="text-gray-600">글쓴이 메뉴</span>
          <CloseButton id={post.id} closed={post.closed} />
        </div>
      )}
```

`db/storage.sql`

```sql
-- Storage 정책. 공개 버킷 post-images는 대시보드 Storage에서 먼저 만들어요.

-- 로그인한 사람은 post-images에 사진을 올려요
create policy "로그인하면 글 사진을 올려요"
on storage.objects for insert to authenticated
with check (bucket_id = 'post-images');
```

로그아웃한 채 글쓰기 주소를 부르면 proxy가 먼저 돌려보내요.

```text
$ curl -si http://localhost:3000/new | head -2
HTTP/1.1 307 Temporary Redirect
location: /login
```

가입과 로그인, 사진 올리기, Vercel 배포는 Supabase와 Vercel 계정이 있어야 해서 출력 없이 코드만 실었어요. 실제 화면은 [로그인과 사용자별 데이터](../../115-supabase-auth)와 [파일 저장소 (Storage)](../../116-supabase-storage)의 실습 화면과 같은 흐름이에요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
