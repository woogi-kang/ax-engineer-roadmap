# 스터디 게시판에 로그인과 대표 사진 붙이기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Supabase | 응용 | 4시간 | Supabase 1~4강 |

<!-- /curriculum:top -->

> Next.js 과목에서 만든 스터디 모집 게시판의 글을 Supabase의 `posts` 표로 옮기고, 로그인한 사람만 글을 쓰고 자기 글만 마감하게 해요. 글마다 대표 사진도 올려요. Supabase 과목에서 배운 연결 문자열, `pg`와 `lib/db.ts`, 이메일 로그인과 `getClaims`, Storage 버킷과 정책을 카페 앱이 아닌 다른 앱에 다시 붙여 봐요.

## 완성하면

Vercel의 Next 서버가 글은 `pg`로 Supabase Postgres의 `posts` 표에서 읽고 쓰고, 로그인한 사람은 `@supabase/ssr`의 `getClaims()`로 확인하고, 사진은 Storage의 공개 버킷 `post-images`에 올려요. 브라우저는 사진을 Storage 공개 주소에서 바로 받아요.

![구조도: 브라우저, Vercel의 Next 서버, Supabase의 Postgres·Auth·Storage 사이에서 연결 문자열, publishable 키, 사진 주소가 오가는 길](./img/study-board-supabase-architecture.png)

**기대 결과**
- `data/posts.json`을 지운 뒤에도 `/`에 옮겨 온 글 6개가 "주말 아침 SQL 문제 풀이"(p6)부터 새 글 순서로 나와요.
- 로그아웃한 채 `curl -si http://localhost:3000/new | head -2`를 치면 `HTTP/1.1 307 Temporary Redirect`와 `location: /login`이 나와요.
- `a@example.com`으로 쓴 글은 `posts` 표의 `user_id` 칸에 a의 아이디가 적혀요. 상세 페이지의 "글쓴이 메뉴"는 a에게만 보이고, b와 로그아웃한 사람, 옮겨 온 옛 글 6개에는 안 보여요.
- 사진을 골라 쓴 글은 상세 페이지 맨 위에 사진이 나오고, `image` 칸에 `/storage/v1/object/public/post-images/`가 든 공개 주소가 적혀요.
- Vercel 주소에서 a로 사진과 함께 쓴 글이 SQL Editor의 `posts` 표에 새 줄로, Storage의 `post-images`에 새 파일로 생겨요.

**결과물**
| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `posts.sql`, `storage.sql` | `db/` | `posts` 표와 RLS, `post-images` 올리기 정책 |
| `move-posts.mjs` | 프로젝트 맨 위 | `posts.json`의 글 6개를 한 번 옮기는 스크립트. 다 옮기면 지워요 |
| `db.ts` | `lib/` | `pg`의 `Pool` 하나 |
| `posts.ts` | `data/` | 이름은 그대로, 안쪽만 SQL로 바꾼 `getPosts`, `addPost`, `togglePostClosed` |
| `server.ts`, `proxy.ts` | `lib/supabase/` | Supabase 3강에서 가져온 서버용 Supabase와 세션 새로 고침(`/new` 지키기) |
| `proxy.ts` | 프로젝트 맨 위 | 요청마다 `updateSession`을 불러요 |
| `actions.ts`, `page.tsx` | `app/login/` | 가입, 로그인, 로그아웃과 로그인 화면 |
| `LoginForm.tsx`, `UserMenu.tsx` | `components/` | 로그인 폼, 위쪽 메뉴의 내 메일과 로그아웃 |
| `actions.ts` | `app/` | 글쓴이와 사진을 더한 `createPost`, 내 글만 바꾸는 `toggleClosed` |
| `page.tsx` | `app/posts/[id]/` | 대표 사진, 내 글일 때만 글쓴이 메뉴 |
| `.env.local`, `.env.example` | 프로젝트 맨 위 | `DATABASE_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` |
| Vercel 주소 | 배포 | 로그인, 사진과 함께 글쓰기 |

## 준비

- `node -v`가 `v26`으로 시작하는지 봐요(예: `v26.14.0`).
- Next.js 미니 프로젝트 [스터디 모집 게시판](../study-board)을 끝낸 폴더, 또는 그 예시 답안에서 시작해요. `data/posts.json`에 글 6개가 있고, `data/posts.ts`의 `getPosts`, `addPost`, `togglePostClosed`와 `app/actions.ts`의 `createPost`, `toggleClosed`, `components/PostForm.tsx`, `components/CloseButton.tsx`가 있는 상태예요.
- 게시판에서 직접 쓴 글(p7 등)이나 마감한 글이 있으면 시작 파일 [posts.json](../study-board/starter/posts.json)을 다시 받아 `data/posts.json`에 덮어써요. 아래 완료 기준은 처음 글 6개로 적었어요.
- supabase.com 계정과, [빌드와 배포](../../103-next-deploy)에서 만든 Vercel 계정을 써요. 무료 계정은 Supabase 프로젝트를 2개까지 만들어요. 카페 앱 프로젝트와 합쳐 2개면 돼요.
- 연습 계정은 예시 주소 `a@example.com`, `b@example.com`으로 만들어요. 진짜 이메일은 쓰지 않아요.
- 4단계의 로그인 파일 7개는 [로그인과 사용자별 데이터](../../115-supabase-auth)(Supabase 3강)에서 가져와요. 그 강의를 따라 한 `~/next-cafe`가 있으면 거기서 복사하고, 없으면 강의의 실습 3번과 4번에 걸린 파일 링크에서 받아요. 파일마다 찾을 곳은 4단계 표에 있어요.
- 이 프로젝트의 시작 파일은 없어요. 예시 답안의 파일이 프로젝트 어디로 가는지는 예시 답안 맨 위 표에 있어요.

## 단계

### 1. Supabase 프로젝트를 만들고 값 세 개를 챙겨요

**목표**: Supabase에 `study-board` 프로젝트가 생기고, 메모장에 연결 문자열, 프로젝트 주소, publishable 키 세 값이 모여요.

**할 일**
1. supabase.com에서 New project로 `study-board` 프로젝트를 만들어요. 지역은 서울 근처로 골라요.
2. Database password는 Generate로 만들고 따로 적어 둬요.
3. 위쪽 Connect를 눌러 Transaction pooler 연결 문자열(6543번 포트)을 메모장에 옮겨요.
4. 같은 창의 Framework 탭에서 Next.js와 App Router를 고르고, 나오는 프로젝트 주소와 publishable 키를 메모장에 옮겨요.

**꼭 지킬 것**
- secret 키는 복사하지 않아요. 이 프로젝트 어디에도 쓰지 않아요.

**완료 기준**
- 메모장의 연결 문자열이 `:6543`을 담고 있고, `[YOUR-PASSWORD]` 자리가 적어 둔 비밀번호로 바뀌어 있어요.
- 메모장에 프로젝트 주소와 publishable 키가 있고, secret 키는 없어요.

<details><summary>힌트</summary>

연결 문자열의 `[YOUR-PASSWORD]`는 대괄호까지 지우고 적어 둔 비밀번호로 바꿔요. 비밀번호에 `@`가 있으면 `%40`으로 바꿔요. 셋 중 어느 값을 몇 단계에서 쓰는지 메모 옆에 적어 두면 헷갈리지 않아요.

</details>

다시 볼 강의: [Supabase 소개](../../113-supabase-intro)

### 2. posts 표를 만들고 JSON 글을 옮겨요

**목표**: Supabase에 `posts` 표가 생기고, `data/posts.json`의 글 6개가 그 표로 한 번 옮겨져요.

**할 일**
1. `db/posts.sql`을 만들어 SQL Editor에서 실행해요.
   - `id`는 `"p1"` 같은 글자라서 `text primary key`예요. 주소 `/posts/p1`이 그대로 열려요.
   - `capacity`는 0보다 커야 하고, `joined`와 `closed`, `created_at`에는 기본값을 둬요.
   - 5단계와 6단계에서 쓸 `user_id`(`auth.users`의 `id`를 가리켜요)와 `image` 열도 지금 같이 만들어요.
   - 표를 만든 뒤 RLS를 켜고 정책은 만들지 않아요.
2. `npm install pg server-only`와 `npm install -D @types/pg`로 패키지를 설치해요.
3. `.env.local`에 `DATABASE_URL`을 넣고, `.env.example`에는 이름과 모양만 적어요.
4. 프로젝트 맨 위에 `move-posts.mjs`를 만들어 `data/posts.json`을 읽고 글마다 `insert`해요. 값은 `$1`부터 `$9`까지 자리로 따로 보내요. 마지막에 `select count(*)`로 센 수를 찍어요.
5. `node --env-file=.env.local move-posts.mjs`로 한 번만 실행해요.
6. SQL Editor에서 `select id, title, joined, capacity, closed, user_id from posts order by created_at desc;`를 실행해요.

**꼭 지킬 것**
- 열 이름은 `posts.json`의 칸과 같게 하되 `created_at`, `user_id`처럼 밑줄로 적어요.
- `move-posts.mjs`는 한 번만 돌려요.

**완료 기준**
- 5번 출력에 `p6 주말 아침 SQL 문제 풀이`부터 `p1 SQL 기초 문법 한 바퀴`까지 글 6줄이 찍히고, 마지막 줄이 `posts 표에 6개가 있어요`예요.
- 6번 결과가 여섯 줄이고, `closed`는 p2만 참, `user_id`는 모두 비어 있어요.

<details><summary>힌트</summary>

`--env-file`을 빠뜨리면 `connect ECONNREFUSED 127.0.0.1:5432`가 나와요. 두 번 실행하면 `duplicate key value violates unique constraint "posts_pkey"`로 멈춰요. 이미 옮겨졌다는 뜻이니 그대로 두면 돼요.

</details>

다시 볼 강의: [데이터베이스 사용하기](../../114-supabase-database), [제약 조건으로 테이블 설계하기](../../37-sql-constraints)

### 3. 게시판이 posts 표를 읽게 바꿔요

**목표**: `data/posts.json` 없이 게시판의 목록, 상세, 글쓰기, 마감이 모두 `posts` 표로 돌아가요.

**할 일**
1. `lib/db.ts`에 `server-only`와 `Pool` 하나를 둬요. `DATABASE_URL`이 없으면 오류를 던지고, dev에서는 `globalThis`에 걸어 둬요.
2. `data/posts.ts`의 함수 이름(`getPosts`, `addPost`, `togglePostClosed`)은 그대로 두고 속만 SQL로 바꿔요.
3. `getPosts`는 `"use cache"`와 `cacheTag("posts")`를 그대로 두고 `order by created_at desc`로 새 글부터 읽어요. 안에 `console.log("DB에서 글을 읽어요");`를 넣어요.
4. 표의 한 줄을 앱의 `Post` 모양으로 옮기는 `toPost`를 만들어요. `created_at`은 `toLocaleDateString("sv-SE", { timeZone: "Asia/Seoul" })`로 `"2026-12-06"` 같은 한국 날짜 글자로 바꿔요.
5. `addPost`는 `` `p${Date.now()}` ``로 새 번호를 지어 `insert ... returning`해요. `togglePostClosed`는 `update ... where id = $1 returning`이에요.
6. `data/posts.json`과 `move-posts.mjs`를 지우고 `npm run dev`로 `/`와 `/posts/p6`을 열어요.

**꼭 지킬 것**
- 함수 이름과 인자를 바꾸지 않아요. 그래야 페이지와 컴포넌트를 고치지 않아도 돼요.

**완료 기준**
- `data/posts.json`이 없는데도 `/`에 글 6개가 p6부터 p1까지 나와요.
- `/posts/p6`의 날짜가 `2026-12-06`으로 보여요.
- `npm run dev` 터미널에 `DB에서 글을 읽어요`가 찍혀요.

<details><summary>힌트</summary>

`toPost` 없이 `pool.query<Post>`로 줄을 그대로 돌려주면 타입 검사는 조용해요. 하지만 열 이름이 `created_at`이라 화면의 `post.createdAt`은 비어요. 카페 앱의 `sold_out`과 `soldOut`처럼 이름을 옮기는 곳을 한 군데 둬요.

</details>

다시 볼 강의: [데이터베이스 사용하기](../../114-supabase-database)

### 4. 이메일로 가입하고 로그인해요

**목표**: `/login`에서 가입하고 로그인할 수 있고, 로그인하지 않은 사람은 `/new`를 열지 못해요.

**할 일**
1. `npm install @supabase/supabase-js @supabase/ssr`로 설치해요.
2. `.env.local`과 `.env.example`에 `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`를 더하고 `npm run dev`를 껐다 켜요.
3. 대시보드의 Authentication › Sign In / Providers › Email에서 Confirm email을 꺼요.
4. [로그인과 사용자별 데이터](../../115-supabase-auth)(Supabase 3강)의 로그인 파일 7개를 아래 자리에 만들어요.

   | 이 프로젝트의 파일 | 3강에서 찾는 곳 | 이 프로젝트에서 바꿀 곳 |
   | --- | --- | --- |
   | `lib/supabase/server.ts` | 실습 3번 | 그대로 |
   | `lib/supabase/proxy.ts` | 실습 3번의 코드 칸 | 지키는 주소 `/my-orders` → `/new`. 실습 7번에서 더한 사장님 확인(`isAdmin`)은 넣지 않아요. 다 바꾼 모양은 [supabase-proxy.ts](./solution/supabase-proxy.ts) |
   | `proxy.ts` (프로젝트 맨 위) | 실습 3번 | 그대로 |
   | `app/login/actions.ts` | 실습 4번 | `signUp`, `signIn`의 `redirect("/my-orders")` → `redirect("/")` |
   | `components/LoginForm.tsx` | 실습 4번 | 그대로 |
   | `app/login/page.tsx` | 실습 4번 | 그대로 (`LoginForm`만 그려요) |
   | `components/UserMenu.tsx` | 실습 4번 | 그대로 |
5. `app/layout.tsx`의 메뉴 줄 오른쪽에 `<Suspense fallback={null}><UserMenu /></Suspense>`를 넣어요.
6. 로그아웃한 채 `curl -si http://localhost:3000/new | head -2`를 쳐요.
7. `/login`에서 `a@example.com`과 6자 이상 비밀번호로 가입해요.

**꼭 지킬 것**
- `proxy.ts`는 `app` 폴더가 아니라 `package.json` 옆에 둬요.
- 두 값의 이름은 `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` 그대로예요. 3강 파일이 이 이름으로 읽어요.
- 이 단계에서는 글쓰기 화면만 막혀요. 마감 버튼은 로그아웃한 사람도 누를 수 있고, 5단계에서 막아요. 그 전에는 배포하지 않아요.

**완료 기준**
- 6번 출력이 `HTTP/1.1 307 Temporary Redirect`와 `location: /login` 두 줄이에요.
- 7번 뒤 바로 `/`로 가고, 위쪽 메뉴에 `a@example.com`과 "로그아웃" 버튼이 보여요. 이제 `/new`가 열려요.

<details><summary>힌트</summary>

모든 페이지가 500이고 `Your project's URL and Key are required`가 보이면 두 값의 이름이 틀렸거나 dev를 다시 켜지 않은 거예요. 로그인하지 않았는데 `/new`가 열리면 `proxy.ts`가 `app` 폴더 안에 있는지 봐요. `package.json` 옆에 있어야 해요.

</details>

다시 볼 강의: [로그인과 사용자별 데이터](../../115-supabase-auth)

### 5. 글쓴이를 적고 내 글만 마감해요

**목표**: 새 글의 `user_id` 칸에 쓴 사람의 아이디가 적히고, 그 사람만 자기 글을 마감할 수 있어요.

**할 일**
1. `createPost`에서 zod 검사를 통과하면 `getClaims()`의 `sub`를 꺼내요. 없으면 "로그인하고 글을 써 주세요"를 돌려줘요.
2. `data/posts.ts`의 `Post` 타입, 표에서 읽는 열 목록, `toPost`에 `userId`(표에서는 `user_id`)를 더해요. `addPost`도 `userId`를 받아 `user_id` 열에 넣어요.
3. `togglePostClosed(id, userId)`는 `where id = $1 and user_id = $2`로 바꿔요. 바뀐 줄이 없으면 오류를 던져요.
4. `toggleClosed`도 `getClaims()`에서 꺼낸 아이디를 넘겨요. 없으면 "로그인하고 마감해 주세요" 오류를 던져요.
5. 상세 페이지는 로그인한 사람의 `sub`와 `post.userId`가 같을 때만 "글쓴이 메뉴"를 보여 줘요.
6. a로 글을 하나 쓰고 그 글의 "모집 중" 버튼을 눌러요.
7. 로그아웃한 뒤 `b@example.com`으로 가입해서 같은 글과 `/posts/p6`을 열어요.
8. SQL Editor에서 `select p.id, u.email, p.title, p.closed from posts p join auth.users u on u.id = p.user_id;`를 실행해요.

**꼭 지킬 것**
- 글쓴이 아이디는 폼이 아니라 로그인 토큰(`getClaims()`의 `sub`)에서만 꺼내요. 폼에는 아이디 칸을 두지 않아요.

**완료 기준**
- 6번에서 a의 글 상세 페이지에 "글쓴이 메뉴"가 보이고, 버튼이 "마감"으로 바뀌어요.
- 7번에서 b에게는 a의 글에도, 옮겨 온 p6에도 "글쓴이 메뉴"가 없어요.
- 8번 결과에 a가 쓴 글이 `a@example.com`과 함께 한 줄 나와요. 옮겨 온 글 6개는 `user_id`가 비어서 나오지 않아요.

![로그아웃한 사람, a, b가 각각 /new 열기, a의 글 마감 버튼 보기, 마감 요청으로 표 바꾸기를 할 수 있는지 보여 주는 표](./img/study-board-supabase-who-can.png)

<details><summary>힌트</summary>

버튼을 숨기는 것만으로는 막지 못해요. Server Action은 누구나 부를 수 있는 POST 주소라서, 실제로 막는 건 서버의 `where user_id = $2`예요. 글쓴이 메뉴가 아무에게도 안 보이면 `toPost`에 `userId`가 빠졌는지 봐요.

상세 페이지를 열 때마다 `npm run dev` 터미널에 `Error: Route "/posts/[id]": Next.js encountered uncached data during prerendering or a navigation.`이 찍히고 화면에 `1 Insight`가 떠요. 로그인한 사람을 확인하는 동안 바로 보여 줄 화면이 없다는 알림이에요. 글쓴이 메뉴와 build는 그대로 되니 두어도 돼요. 없애려면 `app/loading.tsx`를 `app/posts/[id]/`에도 복사해요.

</details>

다시 볼 강의: [로그인과 사용자별 데이터](../../115-supabase-auth)

### 6. 글마다 대표 사진을 올려요

**목표**: 글쓰기 폼에서 고른 사진이 Storage의 `post-images`에 올라가고, 상세 페이지 맨 위에 보여요.

**할 일**
1. Storage에서 `post-images` 버킷을 만들고 Public bucket을 켜요. Supabase 4강 실습 1번처럼 파일 크기는 4MB까지, 종류는 `image/jpeg`, `image/png`, `image/webp`만 받게 정해요.
2. `db/storage.sql`에 로그인한 사람(`authenticated`)이 `post-images`에 올릴 수 있는 insert 정책을 적어 SQL Editor에서 실행해요.
3. `components/PostForm.tsx`의 버튼 위에 `<input name="photo" type="file" accept="image/*" />`를 더해요.
4. `createPost`에서 사진을 골랐을 때만 `upload`로 올리고, `getPublicUrl`로 받은 주소를 `addPost`의 마지막 인자로 넘겨 `image` 열에 적어요. `image`도 `Post` 타입, 열 목록, `toPost`에 더해요.
5. `next.config.ts`의 `images.remotePatterns`에 `` new URL(`${process.env.NEXT_PUBLIC_SUPABASE_URL}/storage/v1/object/public/**`) ``를 더해요.
6. 상세 페이지 맨 위에 `post.image`가 있을 때만 `next/image`로 사진을 보여 줘요.
7. a로 1MB보다 작은 사진을 골라 글을 하나 써요.

**꼭 지킬 것**
- 버킷 이름은 `post-images`, 폼 칸 이름은 `photo`예요.
- 파일 이름은 사람이 아니라 코드가 지어요(올린 시각과 원래 확장자).

**완료 기준**
- 7번 글의 상세 페이지 맨 위에 고른 사진이 보여요.
- SQL Editor에서 그 글의 `image` 칸이 `<프로젝트 주소>/storage/v1/object/public/post-images/<올린 시각>.<확장자>` 모양이에요.
- Storage의 `post-images` 버킷에 같은 이름의 파일이 있어요. 사진 없이 쓴 글은 `image` 칸이 비어 있고 사진 자리도 없어요.

![대표 사진이 맨 위에 있고 위쪽 메뉴에 로그인한 메일이 보이는 상세 페이지](./img/study-board-supabase-detail-photo.png)

<details><summary>힌트</summary>

정책 없이 올리면 "사진을 못 올렸어요: new row violates row-level security policy"가 나와요. 사진은 1MB보다 작은 것으로 해 봐요. Server Action은 기본으로 1MB까지만 받아요.

</details>

다시 볼 강의: [파일 저장소 (Storage)](../../116-supabase-storage)

### 7. Vercel에 배포하고 배포한 곳에서 글을 써 봐요

**목표**: Vercel 주소에서도 로그인하고 사진과 함께 글을 쓸 수 있어요.

**할 일**
1. `git status`로 `.env.local`이 커밋 목록에 없는지 봐요.
2. 게시판을 GitHub에 올리고 Vercel에 연결해요. 스터디 모집 게시판에서 이미 연결한 폴더라면 커밋하고 `git push origin main`만 쳐요. 어느 쪽이든 바로 도는 배포는 값이 없어서 멈추는 게 맞아요.
3. Vercel의 Settings › Environment Variables에 `DATABASE_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` 세 값을 넣고 다시 배포해요.
4. 배포한 주소에서 a로 로그인해 사진과 함께 글을 써요.
5. SQL Editor의 `posts` 표와 Storage의 `post-images`를 열어요.

**꼭 지킬 것**
- `DATABASE_URL`에는 `NEXT_PUBLIC_`을 붙이지 않아요. secret 키는 Vercel에도 넣지 않아요.

**완료 기준**
- GitHub 저장소에 `.env.local`이 없어요.
- 배포한 주소의 `/`에 옮겨 온 글 6개가 나와요.
- 4번에서 쓴 글이 `posts` 표에 새 줄로, `post-images`에 새 파일로 생겨요.

<details><summary>힌트</summary>

빌드 기록에 `TypeError: Invalid URL`이 있으면 `NEXT_PUBLIC_SUPABASE_URL`이 없는 거예요. `next.config.ts`가 이 값으로 사진 주소를 만들어서 가장 먼저 멈춰요. `getPosts`는 빌드할 때 표를 읽어서, `DATABASE_URL`이 없어도 빌드가 멈춰요. `NEXT_PUBLIC_` 값은 빌드할 때 코드에 적히니 바꾼 뒤에는 다시 배포해요.

</details>

다시 볼 강의: [빌드와 배포](../../103-next-deploy), [데이터베이스 사용하기](../../114-supabase-database), [로그인과 사용자별 데이터](../../115-supabase-auth)

## 마무리 체크리스트

- [ ] `data/posts.json`을 지웠는데도 `/`에 옮겨 온 글 6개가 p6부터 새 글 순서로 나와요
- [ ] 로그인하지 않고 `/new`를 열면 `/login`으로 가요(curl로 `307`과 `location: /login`)
- [ ] a로 쓴 글의 `user_id` 칸에 a의 아이디가 있고, 글쓴이 메뉴는 a에게만 보여요. 옮겨 온 옛 글에는 아무에게도 보이지 않아요
- [ ] 사진을 골라 쓴 글의 `image` 칸에 `post-images` 공개 주소가 들어 있고, 상세 페이지 맨 위에 사진이 나와요
- [ ] `DATABASE_URL`에는 `NEXT_PUBLIC_`이 붙지 않았고, secret 키는 어디에도 넣지 않았어요
- [ ] 배포한 주소에서 쓴 글이 SQL Editor의 `posts` 표에 보여요

## 더 해 보기

- 사진을 `<내 아이디>/<올린 시각>.<확장자>` 경로에 올리고, 영수증 정책처럼 첫 폴더가 내 아이디일 때만 올리게 정책을 바꿔 보세요. ([파일 저장소 (Storage)](../../116-supabase-storage))
- 신청하기 버튼을 Server Action으로 바꿔 `joined`를 표에서 1 올려 보세요. `where id = $1 and joined < capacity`를 붙이면 자리가 없을 때 바뀌는 줄이 0이 돼요.
- 내가 쓴 글만 모아 보는 `/my-posts`를 만들어 보세요. 카페 앱의 `/my-orders`처럼 `where user_id = $1`로 읽어요. ([로그인과 사용자별 데이터](../../115-supabase-auth))

## 예시 답안

다 해 본 뒤에 비교해 보세요. 함수 안의 줄 순서나 이름이 달라도 화면과 표가 같으면 괜찮아요. 파일은 [solution](./solution) 폴더에 모두 있어요. 3강에서 가져와 그대로 쓰는 파일(`lib/supabase/server.ts`, 맨 위 `proxy.ts`, 로그인 화면)은 넣지 않았어요. 찾을 곳은 4단계 표에 있어요.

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

같은 `select`를 psql로 돌린 출력이에요. SQL Editor에서는 같은 값이 표로 나와요.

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
    createdAt: row.created_at.toLocaleDateString("sv-SE", {
      timeZone: "Asia/Seoul",
    }),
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

가입과 로그인, 사진 올리기, Vercel 배포는 각자의 Supabase와 Vercel 계정에서 되는 일이라 출력 없이 코드만 실었어요. 6단계의 상세 페이지 그림은 클라우드 프로젝트 대신 내 컴퓨터에 띄운 연습용 서버에 연결해 찍었어요. 실제 화면은 [로그인과 사용자별 데이터](../../115-supabase-auth)와 [파일 저장소 (Storage)](../../116-supabase-storage)의 실습 화면과 같은 흐름이에요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
