# 스터디 모집 게시판

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Next.js | 응용 | 6시간 | Next.js 1~19강 |

<!-- /curriculum:top -->

> 모집 글 목록, 글마다 상세 페이지, 글쓰기 폼, 검색이 있는 스터디 모집 게시판을 만들고 Vercel에 올려요. Next.js 과목에서 배운 폴더 라우팅, 특수 파일, 서버 컴포넌트와 `"use client"`, Server Action과 Zod, `useOptimistic`, 주소에 둔 검색어, 메타데이터, 빌드와 배포를 카페 대신 새 소재에 옮겨 써요.

## 완성하면

Next 서버가 `data/posts.json`의 모집 글을 읽어 목록과 상세 화면을 HTML로 만들어 브라우저에 넘기고, 브라우저의 글쓰기 폼과 마감 버튼은 Server Action으로 서버에 저장을 맡겨요. 주소는 `/`(목록), `/posts/p3`(상세), `/new`(글쓰기) 세 개예요. 색과 꾸밈(className)은 마음대로 골라도 돼요.

![완성 화면: 검색칸에 "파이썬"을 넣고 남은 자리 많은 순으로 정렬한 모집 글 목록](./img/study-board-list.png)

**기대 결과**
- `npm run dev` 뒤 `/`에 글이 새 글부터 나와요. 시작 파일의 6개는 "주말 아침 SQL 문제 풀이"(p6)부터 "SQL 기초 문법 한 바퀴"(p1)까지이고, 마감한 p2 줄 끝에만 `· 마감`이 붙어요.
- `/?q=파이썬&sort=seats`를 새 탭에서 열면 "파이썬 클래스 복습 모임", "파이썬 데이터 분석 스터디" 두 글이 이 순서로 나와요.
- `/posts/p3`에서 "신청하기"를 누르면 옆의 `1 / 5명`이 `2 / 5명`으로, 버튼은 "신청 취소"로 바뀌어요. 글쓴이 메뉴의 "모집 중" 버튼은 누르자마자 "마감"으로 바뀌어요.
- `/new`에서 빈칸으로 보내면 칸마다 빨간 안내가 나오고 적은 값이 남아요. 맞게 보내면 새 글의 상세 페이지로 가고, `data/posts.json` 맨 앞에 그 글이 저장돼요.
- `/posts/p99`에는 "찾는 글이 없어요."가 나오고, 글을 읽는 동안에는 "모집 글을 불러오는 중이에요…"가 먼저 보여요.
- `npm run build`가 통과하고, `/posts/p3`의 탭 제목이 `Next.js 처음부터 같이 읽기 | 스터디 모집`이에요.

**결과물**
| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `posts.json` | `data/` | 모집 글. 시작 파일의 6개 앞에 새 글이 쌓여요 |
| `posts.ts` | `data/` | `getPosts`, `addPost`, `togglePostClosed` |
| `layout.tsx` | `app/` | 메뉴 줄, 탭 제목 틀(`template`) |
| `page.tsx` | `app/` | 목록 `/`, 검색어와 정렬 |
| `page.tsx` | `app/posts/[id]/` | 상세 페이지, 글 제목을 탭 제목으로 |
| `page.tsx` | `app/new/` | 글쓰기 페이지 |
| `loading.tsx`, `error.tsx`, `not-found.tsx` | `app/` | 기다림, 오류, 없는 주소 화면 |
| `actions.ts` | `app/` | Server Action `createPost`, `toggleClosed` |
| `JoinButton.tsx`, `CloseButton.tsx`, `PostForm.tsx`, `PostFilter.tsx` | `components/` | `"use client"` 컴포넌트 넷 |
| Vercel 주소 | 배포 | 목록, 상세, 검색이 열려요 |

마지막에 `npm run build`를 치면 Route 표가 이렇게 나와요.

```text
Route (app)
┌ ◐ /
├ ○ /_not-found
├ ○ /new
└   /posts/[id]
  └ ◐ /posts/[id]
```

## 준비

- `node -v`가 `v26`으로 시작하는지 봐요(예: `v26.14.0`). 버전이 다르면 [Node.js와 npm 설치](../../80-nvm-npm)의 nvm으로 바꿔요.
- 홈 폴더에서 `npx create-next-app@latest study-board`를 치고 "Yes, use recommended defaults"를 골라요. 카페 예제 `~/next-cafe`와는 따로 만들어요.
- `cd study-board` 뒤 `mkdir data`로 폴더를 만들고, 시작 파일 [posts.json](./starter/posts.json)을 받아 `data/posts.json`에 넣어요. 모집 글 6개가 최신 글부터 들어 있어요.
- 글 하나는 이런 모양이에요. 칸 이름과 모양은 바꾸지 않아요. 다음 Supabase 미니 프로젝트에서 이 모양 그대로 데이터베이스로 옮겨요.

  ```json
  {
    "id": "p1",
    "title": "SQL 기초 문법 한 바퀴",
    "topic": "SQL",
    "place": "온라인",
    "capacity": 10,
    "joined": 5,
    "closed": false,
    "body": "SELECT부터 GROUP BY까지 2주 동안 매일 한 장씩 풀고 서로 답을 비교해요.",
    "createdAt": "2026-12-01"
  }
  ```

  `capacity`는 모집 인원, `joined`는 지금까지 신청한 사람 수, `closed`는 마감했는지예요.
- 파이썬 서버는 켜지 않아요. 글은 처음부터 Next 서버가 `data/posts.json`에서 읽고 써요.
- `npm run dev`를 켜 두고 `http://localhost:3000`에서 확인하며 만들어요.

## 단계

### 1. 폴더로 주소 셋을 만들어요

**목표**: `/`, `/new`, `/posts/글번호` 세 주소가 열리고, 모든 화면 맨 위에 같은 메뉴 줄이 보여요.

**할 일**
1. `app/page.tsx`는 `h1` 하나(스터디 모집)만 남기고 줄여요.
2. `app/posts/[id]/page.tsx`와 `app/new/page.tsx`를 만들어요.
3. 상세 페이지는 `params`에서 꺼낸 `id`를 `<h1>{id}번 글</h1>`처럼 그대로 보여 줘요.
4. `app/layout.tsx`의 `html`을 `lang="ko"`로 바꿔요.
5. `app/layout.tsx`의 `{children}` 위에 `Link`로 "모집 글"(`/`)과 "글쓰기"(`/new`) 메뉴 줄을 한 번만 적어요.
6. `/`, `/new`, `/posts/p3`, `/posts/abc`를 차례로 열어요.

**꼭 지킬 것**
- 상세 페이지 폴더 이름은 대괄호까지 `[id]`예요. 주소의 글 번호가 `params`의 `id`로 들어와요.
- 메뉴 줄은 `app/layout.tsx`에만 적어요. 페이지마다 따로 적지 않아요.

**완료 기준**
- `/posts/p3`에는 `p3번 글`, `/posts/abc`에는 `abc번 글`이 보여요.
- `/`, `/new`, `/posts/p3` 세 화면 모두 맨 위에 "모집 글", "글쓰기" 메뉴 줄이 있어요.

<details><summary>힌트</summary>

`params`는 Promise라서 `const { id } = await params;`로 꺼내고, 그래서 page 함수에 `async`를 붙여요. 터미널에서 폴더를 만들 때는 대괄호를 따옴표로 감싸요(`mkdir -p "app/posts/[id]"`). 상세 페이지 왼쪽 아래에 뜨는 `1 Issue`는 주소 값을 기다리는 동안 보여 줄 화면이 없다는 알림이에요. 2단계에서 `app/loading.tsx`를 두면 `1 Insight`로 바뀌어요.

</details>

다시 볼 강의: [설치와 프로젝트 구조](../../95-nextjs-setup), [파일 기반 라우팅](../../96-next-routing)

### 2. 기다림, 오류, 없는 주소 화면을 만들어요

**목표**: 글을 읽는 동안, 오류가 났을 때, 없는 주소를 열었을 때 보일 화면 세 개가 `app` 바로 아래에 생겨요.

**할 일**
1. `app/loading.tsx`에 "모집 글을 불러오는 중이에요…" 한 줄을 그려요.
2. `app/error.tsx`에 "글을 불러오지 못했어요."와 다시 시도 버튼을 그려요. 버튼은 `retry()`를 불러요.
3. `app/not-found.tsx`에 "찾는 글이 없어요."와 목록으로 가는 `Link`를 그려요.
4. `app/page.tsx`를 `async`로 바꾸고 `await new Promise((r) => setTimeout(r, 2000));`를 잠깐 넣은 뒤 `/`를 새로 고쳐요.
5. 그 줄 대신 `throw new Error("시험");`을 넣고 `/`를 새로 고쳐요.
6. 아무 데도 맞지 않는 `/hello`를 열어요.
7. 4번과 5번에서 넣은 줄을 지워요.

**완료 기준**
- 기다리는 줄을 넣었을 때 `/`에 2초 동안 "모집 글을 불러오는 중이에요…"가 나와요.
- `throw` 줄을 넣었을 때 "글을 불러오지 못했어요."와 다시 시도 버튼이 나와요.
- `/hello`에 "찾는 글이 없어요."와 목록으로 가는 링크가 나와요.
- 넣은 줄을 지우면 `/`가 바로 "스터디 모집" 제목을 보여 줘요.

<details><summary>힌트</summary>

`error.tsx`는 버튼을 눌러야 해서 맨 첫 줄에 `"use client";`가 있어야 해요. 세 파일을 `app` 바로 아래에 두면 그 아래 주소(`/posts/[id]`, `/new`)도 모두 맡아요.

`/posts/p3`에 남는 `1 Insight`는 목록에서 상세 페이지로 넘어갈 때 바로 보여 줄 화면이 없다는 알림이에요. 화면과 build에는 영향이 없으니 그대로 두고 넘어가도 돼요. 없애려면 `app/loading.tsx`를 `app/posts/[id]/`에도 복사해요. 3단계에서 없는 글(`/posts/p99`)을 열 때 뜨는 `1 Issue`도 같이 사라져요.

</details>

다시 볼 강의: [App Router 특수 파일](../../97-next-special-files)

### 3. 서버에서 글을 읽고, 신청 버튼만 브라우저로 보내요

**목표**: 서버가 `data/posts.json`의 글로 목록과 상세 페이지를 그리고, 신청 버튼 하나만 브라우저에서 움직여요.

**할 일**
1. `data/posts.ts`를 만들어요. 글 모양 `type Post`, `readFile`로 `data/posts.json`을 읽는 `readPosts()`, 그리고 `"use cache"`, `cacheLife("hours")`, `cacheTag("posts")`를 단 `getPosts()`를 적어요. [폼과 Server Action](../../104-next-server-actions)에서 고친 카페의 `data/menus.ts`와 같은 모양이에요.
2. `/`는 `getPosts()`로 받은 글을 `map`으로 그려요. 글마다 제목은 `/posts/글번호`로 가는 `Link`이고, 그 아래에 `파이썬 · 온라인 · 3/8명`처럼 주제, 모일 곳, 인원(신청한 수/모집 인원)을 적어요. 마감한 글에는 `· 마감`을 붙여요.
3. 상세 페이지는 `find`로 주소의 `id`와 같은 글을 찾아 제목, 주제, 모일 곳, 날짜, 소개를 그려요. 없으면 `notFound()`를 불러요.
4. `components/JoinButton.tsx`만 `"use client"`로 만들어요. 서버 page가 `capacity`, `joined`, `closed`를 props로 넘기고, 버튼은 `useState`로 신청했는지만 기억해요.
   - 버튼 옆에 `1 / 5명`처럼 인원을 적어요. 누르면 "신청하기"가 "신청 취소"로 바뀌고 인원이 하나 늘어요. 다시 누르면 되돌아가요.
   - 자리가 다 찼으면 회색 "자리가 없어요" 버튼이 되고 눌리지 않아요.
   - 마감한 글이면 버튼 대신 "모집이 끝났어요"를 보여 줘요.
5. `getPosts()` 안에 `console.log("posts.json에서 글을 읽어요");`를 넣어 둬요.
6. `/`를 새로 고친 뒤 브라우저 Console, `npm run dev` 터미널, 소스 보기(`Ctrl+U`)를 차례로 열어요.

**꼭 지킬 것**
- 이 단계에서 만드는 파일 가운데 `"use client"`는 `components/JoinButton.tsx`에만 붙여요. page 파일과 `data/posts.ts`는 서버에서 돌아요.
- 인원은 예시 답안에서 두 곳의 모양이 달라요. 목록은 빈칸 없이 `3/8명`, 신청 버튼 옆은 빈칸을 넣어 `1 / 5명`이에요. 한쪽으로 맞춰도 괜찮아요.

**완료 기준**
- `/`에 글 6개가 p6("주말 아침 SQL 문제 풀이")부터 p1("SQL 기초 문법 한 바퀴")까지 나오고, p2 줄만 `파이썬 · 강남역 · 6/6명 · 마감`처럼 `· 마감`으로 끝나요.
- `/posts/p3`에서 "신청하기"를 누르면 `1 / 5명`이 `2 / 5명`으로, 버튼이 "신청 취소"로 바뀌어요. 새로 고치면 `1 / 5명`으로 돌아가요.
- `/posts/p5`는 `4 / 4명` 옆에 회색 "자리가 없어요", `/posts/p2`는 "모집이 끝났어요"가 보여요.
- `posts.json에서 글을 읽어요`가 `npm run dev` 터미널에 찍혀요. 브라우저 Console에도 나오지만 앞에 회색 `Cache` 표시가 붙어 있어요. 서버에서 찍은 로그를 개발 서버가 Console에 옮겨 보여 준 거예요. 브라우저에서 돈 코드의 로그에는 이런 표시가 없어요.
- 소스 보기에 글 제목이 이미 들어 있어요.

![app 폴더의 파일이 어느 주소를 맡고, 어느 파일이 서버에서, 어느 파일이 브라우저에서 도는지 보여 주는 대응도](./img/study-board-routes.png)

<details><summary>힌트</summary>

이번 글 번호는 `"p3"`처럼 글자라서 카페 메뉴처럼 `Number(id)`로 바꾸지 않고 `p.id === id`로 비교해요. 파일 경로는 `path.join(process.cwd(), "data", "posts.json")`이에요. 신청은 이 단계에서 브라우저 화면에서만 바뀌고 파일에는 저장되지 않아요. 새로 고치면 처음 인원으로 돌아가는 게 맞아요.

</details>

다시 볼 강의: [서버 컴포넌트와 클라이언트 컴포넌트](../../98-next-server-client), [서버에서 데이터 가져오기](../../99-next-fetch), [캐싱과 재검증](../../100-next-cache)

### 4. 글쓰기 폼을 Server Action으로 만들어요

**목표**: `/new`의 폼이 Server Action으로 다섯 칸을 검사하고, 맞으면 새 글을 `data/posts.json` 맨 앞에 저장한 뒤 그 글의 상세 페이지로 가요.

**할 일**
1. `npm install zod`로 Zod를 넣어요.
2. `data/posts.ts`에 `addPost(title, topic, place, capacity, body)`를 더해요. 번호는 `p` 뒤에 글 수 더하기 1, `joined`는 0, `closed`는 `false`예요. 새 글을 `[post, ...posts]`로 맨 앞에 넣어 다시 써요. 그러면 파일 순서가 곧 최신순이에요.
3. `app/actions.ts` 맨 위에 `"use server";`를 적고 `createPost(prevState, formData)`를 만들어요. 다섯 칸을 Zod 스키마로 검사해요. 괄호 안은 예시 답안의 안내 문구예요.
   - 제목: 1자에서 40자까지 ("제목을 적어 주세요", "제목은 40자까지 적을 수 있어요")
   - 주제, 모일 곳: 비우면 안 돼요 ("주제를 적어 주세요", "모일 곳을 적어 주세요")
   - 인원: 2명에서 20명 사이의 정수 ("인원은 숫자로 적어 주세요", "인원은 정수로 적어 주세요", "인원은 2명 이상이어야 해요", "인원은 20명까지 받을 수 있어요")
   - 소개: 10자 이상 ("소개는 10자 이상 적어 주세요")
4. 검사에 걸리면 `message`("입력한 내용을 확인해 주세요"), `z.flattenError(...).fieldErrors`로 만든 `errors`, 적은 값 `values`를 돌려줘요. 통과하면 `addPost`로 저장하고 `updateTag("posts")`를 부른 뒤 `redirect`로 새 글의 상세 페이지로 보내요.
5. `components/PostForm.tsx`는 `"use client"`와 `useActionState`로 만들어요. 칸마다 아래에 첫 번째 오류를 빨간 글씨로 그리고, `defaultValue={state.values?.title}`처럼 적은 값을 되살려요. 보내는 동안에는 버튼을 회색으로 막아요.
6. `app/new/page.tsx`에서 이 폼을 그려요.
7. 제목과 모일 곳을 비우고 인원 `1`, 소개 `짧아요`로 보내요.
8. 다섯 칸을 맞게 채워 다시 보내요.

**꼭 지킬 것**
- 폼 칸의 `name`은 `title`, `topic`, `place`, `capacity`, `body`예요. `posts.json`의 칸 이름과 같게 둬요.
- 안내 문구를 위와 다르게 적어도 되지만, 그러면 아래 완료 기준의 문구도 내 문구로 바꿔 봐요.

**완료 기준**
- 7번에서는 저장되지 않고, 칸 아래에 "제목을 적어 주세요", "모일 곳을 적어 주세요", "인원은 2명 이상이어야 해요", "소개는 10자 이상 적어 주세요"가 나와요. 인원 칸의 `1`과 소개 칸의 `짧아요`는 그대로 남아요.
- 8번에서는 `/posts/p7`로 가요. `/` 맨 위에 새 글이 보이고, `data/posts.json` 맨 앞에 `"id": "p7"` 글이 생겨요.

![제목·모일 곳이 비고 인원과 소개가 짧아 칸마다 빨간 안내가 붙은 글쓰기 폼](./img/study-board-form-errors.png)

<details><summary>힌트</summary>

인원은 `z.coerce.number({ error: "..." }).int("...")`에 `.min(2, "...")`, `.max(20, "...")`를 이어 붙여요. 글자에 쓰던 `min`과 `max`를 숫자에도 똑같이 써요. 날짜는 `createdAt: new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Seoul" })` 한 줄을 그대로 적으면 `"2026-12-20"` 모양이 나와요. `sv-SE`는 날짜를 이 모양으로 적는 스웨덴 표기예요. `toISOString()`은 세계 표준시로 적어서, 한국에서 아침 9시 전에 쓴 글에 하루 전 날짜가 붙어요. `updateTag`는 꼭 `redirect` 위에 적어요. `redirect` 아래 줄은 돌지 않아서 상세 페이지가 옛 목록을 읽고 "찾는 글이 없어요."가 나와요.

</details>

다시 볼 강의: [폼과 Server Action](../../104-next-server-actions), [폼 결과와 오류 표시 (useActionState)](../../105-next-action-state)

### 5. 모집 마감 버튼을 먼저 바꿔 보여 줘요

**목표**: 상세 페이지의 마감 버튼이 서버 답을 기다리지 않고 먼저 바뀌고, 서버가 실패하면 원래 값으로 돌아와요.

**할 일**
1. `data/posts.ts`에 `togglePostClosed(id)`를 더해요. 그 글의 `closed`를 뒤집어 다시 써요. 없는 번호면 `throw`해요.
2. `app/actions.ts`에 Server Action `toggleClosed(id)`를 더해요. 저장한 뒤 `updateTag("posts")`를 불러요.
3. `components/CloseButton.tsx`를 `"use client"`로 만들어 상세 페이지 아래 "글쓴이 메뉴" 옆에 둬요.
4. `useOptimistic`으로 누르자마자 "모집 중"과 "마감"을 바꿔 보여 주고, `useTransition`의 `isPending`으로 "저장하는 중"을 보여 줘요. 서버가 실패하면 "서버에 저장하지 못해서 되돌렸어요"를 띄워요.
5. `/posts/p3`에서 버튼을 눌러 마감한 뒤 `/`로 가요.
6. `toggleClosed` 안에 2초 기다리는 줄을 잠깐 넣고 다시 눌러요.
7. 그 줄 대신 `throw new Error("시험");`을 넣고 눌러요.
8. 넣은 줄을 지워요.

**꼭 지킬 것**
- 함수 이름 `togglePostClosed(id)`, `toggleClosed(id)`는 바꾸지 않아요. 다음 Supabase 미니 프로젝트가 이 이름을 그대로 써요.

**완료 기준**
- 5번에서 버튼이 "마감"이 되고 신청 버튼 자리가 "모집이 끝났어요"로 바뀌어요. `/`의 p3 줄 끝에 `· 마감`이 붙어요.
- 6번에서는 버튼 글자가 먼저 바뀌고, 2초 동안 옆에 "저장하는 중"이 보여요.
- 7번에서는 "서버에 저장하지 못해서 되돌렸어요"가 뜨고 버튼이 누르기 전 글자로 돌아가요.

![상세 페이지: 글 정보, 신청하기 버튼과 인원, 글쓴이 메뉴의 모집 중 버튼과 저장하는 중 표시](./img/study-board-detail.png)

<details><summary>힌트</summary>

`setOptimisticClosed(...)`와 `await toggleClosed(id)`는 둘 다 `startTransition(async () => { ... })` 안에 적어요. 실패는 그 안에서 `try`와 `catch`로 잡아요. 서버 답이 오면 page가 새 `closed`를 props로 다시 넘겨서 먼저 바꿔 둔 값이 진짜 값으로 바뀌어요.

</details>

다시 볼 강의: [낙관적 업데이트 (useOptimistic)](../../106-next-optimistic)

### 6. 검색어와 정렬을 주소에 둬요

**목표**: 검색어(`q`)와 정렬(`sort`)이 주소에 실리고, 서버가 그 값으로 거르고 줄 세운 목록을 그려요.

**할 일**
1. `app/page.tsx`가 `{ searchParams }: PageProps<"/">`를 받아 `q`와 `sort`를 꺼내요.
2. `q`가 제목이나 주제에 들어 있는 글만 남겨요.
3. `sort`가 `seats`면 남은 자리(`capacity - joined`)가 많은 순서로 줄 세우고, 없으면 파일 순서(최신순) 그대로 둬요.
4. 맞는 글이 없으면 `"자바"에 맞는 글이 없어요`처럼 적어요.
5. `components/PostFilter.tsx`를 `"use client"`로 만들어 검색칸과 정렬 상자(최신순, 남은 자리 많은 순)를 그려요.
6. 값이 바뀌면 `useSearchParams`, `usePathname`, `useRouter`와 `URLSearchParams`로 주소만 `router.replace`로 바꿔요. 값을 비우면 그 칸을 주소에서 지워요.
7. 정렬 상자에는 `value`로 주소의 `sort`를 묶고, 검색칸은 `useRef`와 `useEffect`로 주소의 `q`가 바뀌면 따라가게 해요. 다른 링크로 옮겨 가도 옛 값이 남지 않아요.
8. 검색칸에 "파이썬"을 치고 정렬을 "남은 자리 많은 순"으로 바꾼 뒤, 주소를 복사해 새 탭에서 열어요.
9. 원래 탭에서 위쪽 메뉴의 "모집 글"을 눌러요.

**꼭 지킬 것**
- 주소의 이름은 `q`와 `sort`, 정렬 값은 `seats`예요. `/?q=파이썬&sort=seats`가 그대로 열려야 해요.

**완료 기준**
- 검색칸에 "파이썬"을 치면 주소가 `/?q=파이썬`으로 바뀌고 "파이썬 클래스 복습 모임"(p4), "파이썬 데이터 분석 스터디"(p2) 두 글이 남아요.
- 검색칸을 비우고 "남은 자리 많은 순"을 고르면 시작 파일의 글은 p4, p1, p6, p3, p5, p2 순서예요. 남은 자리가 같은 글은 원래 순서를 지켜요. 4단계에서 쓴 글은 남은 자리 수에 맞는 곳에 끼어요.
- 검색칸에 "자바"를 치면 `"자바"에 맞는 글이 없어요`가 나와요.
- 새 탭에서 연 `/?q=파이썬&sort=seats`도 같은 글이 같은 순서로 나와요.
- 메뉴의 "모집 글"을 누르면 주소가 `/`가 되고, 검색칸은 비고 정렬 상자는 최신순으로 돌아가요.

<details><summary>힌트</summary>

`searchParams`도 Promise라서 `await`로 꺼내요. 값은 글자, 배열, `undefined` 중 하나라서 `typeof q === "string" ? q : ""`로 글자일 때만 써요. 이제 `/`가 요청마다 만들어져서 build 표에서 ◐가 되는데, 2단계의 `app/loading.tsx`가 있어서 build가 멈추지 않아요. 메뉴를 눌렀는데 검색칸에 글자가 남으면 `defaultValue`만 쓴 거예요. `defaultValue`는 칸을 처음 만들 때 한 번만 쓰여요.

</details>

다시 볼 강의: [URL로 검색 상태 관리하기](../../108-next-url-state)

### 7. 탭 제목을 붙이고 build한 뒤 Vercel에 올려요

**목표**: 페이지마다 탭 제목이 붙고, `npm run build`를 통과한 게시판이 Vercel 주소에서 열려요.

**할 일**
1. `app/layout.tsx`의 `metadata`를 `title: { default: "스터디 모집", template: "%s | 스터디 모집" }`과 게시판 설명으로 바꿔요.
2. `app/new/page.tsx`에는 `metadata`로 `title: "모집 글 쓰기"`를 적어요.
3. 상세 페이지에는 `generateMetadata({ params })`로 글 제목을 탭 제목으로, 주제와 모일 곳과 인원을 설명으로 넣어요. 없는 글이면 `title: "없는 글"`이에요.
4. `npm run build`를 쳐요.
5. 켜 둔 `npm run dev`를 Ctrl+C로 끄고 `npm start`로 띄워요. `/posts/p3`, `/posts/p99`, `/new`를 열어요.
6. 커밋하고 GitHub에 올린 뒤 Vercel에서 Import, Deploy 해요. 이 프로젝트는 환경 변수가 없어요.
7. Vercel 주소에서 목록, 상세, 검색을 열어요.

**꼭 지킬 것**
- Vercel의 서버는 파일에 쓸 수 없어서 글쓰기와 마감은 저장되지 않아요. 이 둘은 내 컴퓨터의 `npm run dev`나 `npm start`에서 확인해요.
- 다음 Supabase 미니 프로젝트에서 `getPosts`, `addPost`, `togglePostClosed`의 이름은 그대로 두고 안쪽만 데이터베이스로 바꿔요. 이름을 바꾸지 않아요.

**완료 기준**
- `npm run build`가 통과하고 Route 표가 완성하면의 표와 같아요(`/`와 `/posts/[id]`가 ◐).
- 탭 제목이 `/posts/p3`는 `Next.js 처음부터 같이 읽기 | 스터디 모집`, `/posts/p99`는 `없는 글 | 스터디 모집`, `/new`는 `모집 글 쓰기 | 스터디 모집`이에요.
- Vercel 주소에서 목록, 상세 페이지, `/?q=파이썬` 검색이 열려요.

<details><summary>힌트</summary>

`create-next-app`이 이미 `git init`을 해 뒀어요. `git status --short`로 `node_modules`와 `.next`가 빠져 있는지 보고, `gh repo create study-board --public --source=. --remote=origin`과 `git push origin main`으로 올려요. build 중 `Failed to type check.`가 나오면 그 위 줄에 나온 파일과 줄 번호부터 봐요.

</details>

다시 볼 강의: [메타데이터와 SEO](../../101-next-metadata), [빌드와 배포](../../103-next-deploy)

## 마무리 체크리스트

- [ ] `/`, `/posts/p3`, `/new`가 열리고, `/posts/p99`에는 "찾는 글이 없어요."가 나와요
- [ ] 소스 보기에 글 제목이 들어 있고, `"use client"`는 `JoinButton`, `CloseButton`, `PostForm`, `PostFilter`, `error.tsx`에만 있어요
- [ ] 빈칸으로 보내면 칸마다 빨간 안내가 나오고 적은 값이 남아 있어요. 맞게 보내면 `data/posts.json` 맨 앞에 새 글이 생겨요
- [ ] `/posts/p3`의 신청 버튼이 `1 / 5명`을 `2 / 5명`으로 바꾸고, 마감 버튼은 서버 답보다 먼저 바뀌며 서버가 실패하면 원래 값으로 돌아가요
- [ ] `/?q=파이썬&sort=seats`를 새 탭에서 열어도 "파이썬 클래스 복습 모임", "파이썬 데이터 분석 스터디"가 이 순서로 나와요
- [ ] `npm run build`가 통과하고, `/posts/p3`의 탭 제목이 `Next.js 처음부터 같이 읽기 | 스터디 모집`이에요

## 더 해 보기

- 신청도 Server Action으로 `joined`를 1 올려 저장해 보세요. 자리가 다 찼거나 마감한 글이면 서버에서 막고, 버튼은 `useOptimistic`으로 먼저 바꿔요. ([낙관적 업데이트 (useOptimistic)](../../106-next-optimistic))
- 내가 신청한 글 번호를 Zustand store에 `persist`로 기억해 두고, 메뉴 줄에 "신청한 글 2개"처럼 보여 주세요. ([전역 상태 관리 (Context, Zustand)](../../109-next-zustand))
- Route Handler `app/api/posts/route.ts`를 만들고, 새 페이지에서 TanStack Query의 `useQuery`로 5초마다 모집 현황을 다시 받아 보세요. ([TanStack Query: 조회와 캐시](../../110-next-tanstack-query))

## 예시 답안

다 해 본 뒤에 비교해 보세요. 이름과 꾸밈(className)이 달라도 화면과 동작이 같으면 괜찮아요. 핵심 파일은 [solution](./solution) 폴더에 있고, 프로젝트에서는 아래 자리에 둬요.

| solution 파일 | 프로젝트 안 자리 |
| --- | --- |
| `posts.ts` | `data/posts.ts` |
| `actions.ts` | `app/actions.ts` |
| `home-page.tsx` | `app/page.tsx` |
| `post-page.tsx` | `app/posts/[id]/page.tsx` |
| `JoinButton.tsx` | `components/JoinButton.tsx` |
| `PostForm.tsx` | `components/PostForm.tsx` |
| `CloseButton.tsx` | `components/CloseButton.tsx` |
| `PostFilter.tsx` | `components/PostFilter.tsx` |

`data/posts.ts`

```ts
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { cacheLife, cacheTag } from "next/cache";

export type Post = {
  id: string;
  title: string;
  topic: string;
  place: string;
  capacity: number;
  joined: number;
  closed: boolean;
  body: string;
  createdAt: string;
};

const FILE = path.join(process.cwd(), "data", "posts.json");

async function readPosts(): Promise<Post[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

export async function getPosts(): Promise<Post[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("posts");
  console.log("posts.json에서 글을 읽어요");
  return readPosts();
}

export async function addPost(
  title: string,
  topic: string,
  place: string,
  capacity: number,
  body: string,
): Promise<Post> {
  const posts = await readPosts();
  const post = {
    id: `p${posts.length + 1}`,
    title,
    topic,
    place,
    capacity,
    joined: 0,
    closed: false,
    body,
    createdAt: new Date().toLocaleDateString("sv-SE", {
      timeZone: "Asia/Seoul",
    }),
  };
  await writeFile(FILE, JSON.stringify([post, ...posts], null, 2));
  return post;
}

export async function togglePostClosed(id: string): Promise<Post> {
  const posts = await readPosts();
  const post = posts.find((p) => p.id === id);
  if (!post) {
    throw new Error(`없는 글이에요: ${id}`);
  }
  post.closed = !post.closed;
  await writeFile(FILE, JSON.stringify(posts, null, 2));
  return post;
}
```

`app/actions.ts`

```ts
"use server";

import { updateTag } from "next/cache";
import { redirect } from "next/navigation";
import { z } from "zod";
import { addPost, togglePostClosed } from "@/data/posts";

const PostSchema = z.object({
  title: z
    .string()
    .trim()
    .min(1, "제목을 적어 주세요")
    .max(40, "제목은 40자까지 적을 수 있어요"),
  topic: z.string().trim().min(1, "주제를 적어 주세요"),
  place: z.string().trim().min(1, "모일 곳을 적어 주세요"),
  capacity: z.coerce
    .number({ error: "인원은 숫자로 적어 주세요" })
    .int("인원은 정수로 적어 주세요")
    .min(2, "인원은 2명 이상이어야 해요")
    .max(20, "인원은 20명까지 받을 수 있어요"),
  body: z.string().trim().min(10, "소개는 10자 이상 적어 주세요"),
});

export type PostFormState = {
  message: string;
  errors?: {
    title?: string[];
    topic?: string[];
    place?: string[];
    capacity?: string[];
    body?: string[];
  };
  values?: {
    title: string;
    topic: string;
    place: string;
    capacity: string;
    body: string;
  };
};

export async function createPost(
  prevState: PostFormState,
  formData: FormData,
): Promise<PostFormState> {
  const values = {
    title: String(formData.get("title") ?? ""),
    topic: String(formData.get("topic") ?? ""),
    place: String(formData.get("place") ?? ""),
    capacity: String(formData.get("capacity") ?? ""),
    body: String(formData.get("body") ?? ""),
  };
  const result = PostSchema.safeParse(values);

  if (!result.success) {
    return {
      message: "입력한 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      values,
    };
  }

  const { title, topic, place, capacity, body } = result.data;
  const post = await addPost(title, topic, place, capacity, body);
  updateTag("posts");
  redirect(`/posts/${post.id}`);
}

export async function toggleClosed(id: string) {
  await togglePostClosed(id);
  updateTag("posts");
}
```

`app/page.tsx`

```tsx
import Link from "next/link";
import PostFilter from "@/components/PostFilter";
import { getPosts } from "@/data/posts";

export default async function Home({ searchParams }: PageProps<"/">) {
  const { q, sort } = await searchParams;
  const keyword = typeof q === "string" ? q : "";
  const posts = await getPosts();

  const list = posts.filter(
    (p) => p.title.includes(keyword) || p.topic.includes(keyword),
  );
  if (sort === "seats") {
    list.sort((a, b) => b.capacity - b.joined - (a.capacity - a.joined));
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-indigo-900">스터디 모집</h1>
      <PostFilter />
      {list.length === 0 && (
        <p className="mt-6 text-lg text-indigo-700">
          &quot;{keyword}&quot;에 맞는 글이 없어요
        </p>
      )}
      <ul className="mt-6 space-y-3">
        {list.map((p) => (
          <li key={p.id} className="rounded-xl border border-indigo-200 p-4">
            <Link href={`/posts/${p.id}`} className="text-xl font-bold">
              {p.title}
            </Link>
            <p className="mt-1 text-indigo-700">
              {p.topic} · {p.place} · {p.joined}/{p.capacity}명
              {p.closed && " · 마감"}
            </p>
          </li>
        ))}
      </ul>
    </main>
  );
}
```

solution 폴더에 없는 작은 파일이에요. `app/layout.tsx`는 `create-next-app`이 만든 글꼴 줄을 그대로 두고 바뀐 곳만 적었어요.

`app/layout.tsx` (바뀐 곳)

```tsx
export const metadata: Metadata = {
  title: {
    default: "스터디 모집",
    template: "%s | 스터디 모집",
  },
  description: "같이 공부할 사람을 찾는 스터디 모집 게시판이에요",
};
```

```tsx
<html lang="ko" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
  <body className="min-h-full flex flex-col">
    <nav className="flex gap-6 bg-indigo-900 px-10 py-4 text-lg font-bold text-white">
      <Link href="/">모집 글</Link>
      <Link href="/new">글쓰기</Link>
    </nav>
    {children}
  </body>
</html>
```

`app/loading.tsx`

```tsx
export default function Loading() {
  return (
    <p className="p-10 text-xl text-indigo-700">모집 글을 불러오는 중이에요…</p>
  );
}
```

`app/error.tsx`

```tsx
"use client";

export default function Error({ retry }: { retry: () => void }) {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-red-700">글을 불러오지 못했어요.</p>
      <button
        className="mt-4 rounded-full bg-red-700 px-5 py-2 text-white"
        onClick={() => retry()}
      >
        다시 시도
      </button>
    </main>
  );
}
```

`app/not-found.tsx`

```tsx
import Link from "next/link";

export default function NotFound() {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-indigo-900">찾는 글이 없어요.</p>
      <Link href="/" className="mt-4 inline-block text-indigo-700 underline">
        모집 글 목록으로
      </Link>
    </main>
  );
}
```

`app/new/page.tsx`

```tsx
import type { Metadata } from "next";
import PostForm from "@/components/PostForm";

export const metadata: Metadata = {
  title: "모집 글 쓰기",
};

export default function NewPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-indigo-900">모집 글 쓰기</h1>
      <PostForm />
    </main>
  );
}
```

`npm run build`, `npm start`로 띄운 뒤 다른 터미널에서 curl로 받은 HTML을 확인했어요. 목록은 파일 순서(최신순)예요.

```text
$ curl -s localhost:3000/ | grep -o 'href="/posts/[^"]*">[^<]*'
href="/posts/p6">주말 아침 SQL 문제 풀이
href="/posts/p5">Git 충돌 같이 풀어 볼 사람
href="/posts/p4">파이썬 클래스 복습 모임
href="/posts/p3">Next.js 처음부터 같이 읽기
href="/posts/p2">파이썬 데이터 분석 스터디
href="/posts/p1">SQL 기초 문법 한 바퀴
```

검색어와 정렬을 주소에 실어 보내면 서버가 거르고 줄 세운 HTML이 와요. 남은 자리가 같은 글은 원래 순서를 지켜요.

```text
$ curl -s -G localhost:3000/ --data-urlencode "q=파이썬" | grep -o 'href="/posts/[^"]*">[^<]*'
href="/posts/p4">파이썬 클래스 복습 모임
href="/posts/p2">파이썬 데이터 분석 스터디
$ curl -s -G localhost:3000/ --data-urlencode "sort=seats" | grep -o 'href="/posts/[^"]*">[^<]*'
href="/posts/p4">파이썬 클래스 복습 모임
href="/posts/p1">SQL 기초 문법 한 바퀴
href="/posts/p6">주말 아침 SQL 문제 풀이
href="/posts/p3">Next.js 처음부터 같이 읽기
href="/posts/p5">Git 충돌 같이 풀어 볼 사람
href="/posts/p2">파이썬 데이터 분석 스터디
```

탭 제목은 페이지마다 이렇게 붙어요.

```text
$ curl -s localhost:3000/posts/p3 | grep -o '<title>[^<]*</title>'
<title>Next.js 처음부터 같이 읽기 | 스터디 모집</title>
$ curl -s localhost:3000/posts/p99 | grep -o '<title>[^<]*</title>'
<title>없는 글 | 스터디 모집</title>
$ curl -s localhost:3000/new | grep -o '<title>[^<]*</title>'
<title>모집 글 쓰기 | 스터디 모집</title>
```

글쓰기 폼에 제목과 모일 곳을 비우고 인원 1, 소개 "짧아요"를 보내면 저장되지 않고 칸 아래에 "제목을 적어 주세요", "모일 곳을 적어 주세요", "인원은 2명 이상이어야 해요", "소개는 10자 이상 적어 주세요"가 나와요. 맞게 채워 보내면(제목 앞뒤에 빈칸을 넣었어요) `/posts/p7`로 가고, 파일 맨 앞에 앞뒤 빈칸이 빠진 제목과 숫자 인원으로 저장돼요. 날짜는 보낸 날이에요.

```text
$ head -12 data/posts.json
[
  {
    "id": "p7",
    "title": "React 훅 같이 정리해요",
    "topic": "React",
    "place": "온라인",
    "capacity": 4,
    "joined": 0,
    "closed": false,
    "body": "useState와 useEffect를 예제 하나씩 만들며 정리해요.",
    "createdAt": "2026-12-20"
  },
```

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
