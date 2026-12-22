# 독서 기록 앱

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| React | 응용 | 5시간 | React 1~14강 |

<!-- /curriculum:top -->

> 읽은 책을 카드로 보여 주고, 제목이나 지은이로 찾고, 별점으로 거르고, 읽는 중과 다 읽음을 바꾸는 앱을 만들어요. React 과목에서 배운 Vite와 TypeScript, Tailwind, 컴포넌트와 props, map과 key, state와 함수 props, filter, localStorage, fetch와 loading·error를 프로젝트 하나에서 다시 써요.

## 완성하면

`BookList`가 파이썬 서버의 `books.json`을 받아 검색어와 별점으로 거른 뒤 `BookCard`로 그리고, `App`은 다 읽은 책 번호를 들고 `Header`와 `BookList`에 나눠 줘요.

![완성 화면: 제목과 다 읽은 책 수, 검색 칸, 별점 버튼 네 개, 책 카드 목록](./img/reading-log-final.png)

**기대 결과**
- 파이썬 서버와 `npm run dev`를 켜고 `http://localhost:5173`을 열면 맨 위에 `내 독서 기록`과 `다 읽은 책 0권`이 보여요. `책 목록을 불러오는 중이에요`가 잠깐 나온 뒤 `10권`과 카드 10장이 나와요.
- 검색 칸에 `오웰`을 치면 `2권`(동물농장, 1984)이에요. 검색어를 지우고 `4점 이상`을 누르면 `7권`이에요. `오웰`과 `5점 이상`을 같이 걸면 `1권`(1984)이에요. 없는 제목을 치면 `0권`과 `찾는 책이 없어요`가 나와요.
- 카드의 `다 읽었어요`를 누르면 제목 옆에 `다 읽음`이 붙고 위 숫자가 `다 읽은 책 1권`으로 올라요. 버튼은 `읽는 중으로 되돌리기`로 바뀌고, 누르면 되돌아가요.
- 새로고침해도 다 읽음 표시와 숫자가 그대로예요.
- 파이썬 서버를 끄고 새로고침하면 `책 목록을 불러오지 못했어요`와 `다시 시도` 버튼이 나와요. 서버를 다시 켜고 버튼을 누르면 `10권`이 돌아와요.
- `npm run build`가 `tsc -b`까지 지나 `✓ built in`으로 끝나요.

**결과물**
| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `App.tsx` | `~/reading-log/src/App.tsx` | 다 읽은 책 번호 state, localStorage 저장과 불러오기 |
| `Header.tsx` | `~/reading-log/src/components/Header.tsx` | 제목과 `다 읽은 책 n권` |
| `BookList.tsx` | `~/reading-log/src/components/BookList.tsx` | 서버에서 책 받기, 검색 칸, 별점 버튼, 불러오는 중과 오류 화면 |
| `BookCard.tsx` | `~/reading-log/src/components/BookCard.tsx` | 책 카드 한 장과 다 읽음 버튼 |
| `book.ts` | `~/reading-log/src/data/book.ts` | `Book` 타입 |
| `index.css` | `~/reading-log/src/index.css` | `@import "tailwindcss";` 한 줄 |
| `vite.config.ts` | `~/reading-log/vite.config.ts` | Tailwind 플러그인과 `/api` proxy |
| `books.json` | `~/book-server/api/books.json` | 시작 파일 그대로인 책 10권 |

## 준비

- Node.js: [Node.js와 npm 설치](../../80-nvm-npm)에서 맞춘 Node.js 26을 써요. `node -v`가 `v26`으로 시작하지 않으면 `nvm use 26`을 쳐요.
- uv: 7단계에서 파이썬 서버를 켤 때 써요. [파이썬 개발 환경 만들기](../../09-python-uv)에서 설치했고, `uv --version`이 판 번호를 찍으면 돼요.
- VS Code: [HTML 문서 구조](../../54-html-basics)에서 켠 Format On Save와 Prettier를 그대로 써요. 저장할 때 코드가 정리돼요.
- 터미널 두 개: 하나는 앱 폴더 `~/reading-log`에서 `npm run dev`를, 하나는 7단계에서 만들 서버 폴더 `~/book-server`에서 파이썬 서버를 켜 둬요.
- 시작 파일: [books.json](./starter/books.json) 하나예요. 책 10권이 JSON으로 적혀 있어요. 2단계에서는 코드 안으로 옮겨 쓰고, 7단계에서 서버 폴더로 옮겨요.
- 강의에서 쓰지 않은 라이브러리(화면 이동 라우터, 상태 관리 라이브러리 등)는 쓰지 않아요. `react`의 `useState`와 `useEffect`면 충분해요.
- 꾸미기는 강의에서 쓴 Tailwind 이름(`p-6`, `mt-4`, `mx-auto`, `max-w-sm`, `rounded-2xl`, `text-center` 같은 것)으로 해요. 색은 마음대로 골라도 돼요.

## 단계

### 1. 프로젝트를 만들고 Tailwind를 넣어요

**목표**: `http://localhost:5173`에 Tailwind 이름으로 꾸민 제목 한 줄만 보여요.

**할 일**
1. 홈 폴더에서 `npm create vite@latest reading-log -- --template react-ts`를 쳐요.
2. 질문 세 개에 답해요. Which linter to use?는 `Oxlint`(Enter), Add Vite DevTools?는 `No`(Enter), Install with npm and start now?는 `No`(↓와 Enter)예요.
3. `cd reading-log` 뒤 `npm install`로 부품을 받고, `npm install tailwindcss @tailwindcss/vite`로 Tailwind를 넣어요.
4. `vite.config.ts`의 `plugins`에 `tailwindcss()`를 더하고, `src/index.css`는 `@import "tailwindcss";` 한 줄만 남겨요.
5. `src/App.tsx`의 템플릿 내용을 모두 지우고 `<h1>` 하나만 그려요. 글은 `내 독서 기록`, `className`은 `text-center text-4xl font-bold`예요(색 이름은 마음대로 더해도 돼요). 맨 위의 `import "./App.css";`도 지워요.
6. `npm run dev`를 켜고 `http://localhost:5173`을 열어요.

**완료 기준**
- 화면에 `내 독서 기록` 한 줄만 가운데 크게 보이고, 템플릿의 로고와 버튼은 없어요.
- `h1`의 `className`을 잠깐 지우고 저장하면 제목이 본문 글자 크기로 작아져요. Tailwind가 `h1` 기본 모양을 지웠다는 뜻이에요. 확인했으면 다시 붙여요.

<details><summary>힌트</summary>

`--`를 빼고 치면 `--template`을 npm이 가져가서 프레임워크 질문부터 다시 나와요. `Port 5173 is in use`가 나오면 다른 프로젝트(카페 앱 등)의 개발 서버가 켜져 있는 거예요. 그 터미널에서 `Ctrl+C`로 끄고 다시 켜요.

</details>

다시 볼 강의: [Vite로 프로젝트 만들기](../../81-vite-react), [프로젝트 구조 이해하기](../../82-react-structure), [Tailwind CSS로 스타일링](../../84-tailwind-css)

### 2. Book 타입과 BookCard를 만들어요

**목표**: `Header` 아래에 서로 다른 책 카드 두 장이 보이고 `npm run build`가 타입 검사를 통과해요.

**할 일**
1. `src/data/book.ts`를 만들고 책 한 권의 모양을 `export type Book`으로 적어요. 칸은 `id`, `title`, `author`, `rating` 네 개예요. `title`과 `author`는 글자, `id`와 `rating`(1~5)은 숫자예요.
2. 같은 파일에 `export const books: Book[] =`를 적고, 그 뒤에 `books.json`의 내용을 통째로 붙여 넣어요. 끝에 `;`를 붙이고 저장해요.
3. `src/components/BookCard.tsx`를 만들어요. props로 `title`, `author`, `rating`을 받아 제목, 지은이, `별점 4점` 같은 글을 카드 한 장으로 그려요. props 모양은 `type BookCardProps`로 적어요.
4. `src/components/Header.tsx`를 만들고 1단계의 `내 독서 기록` 제목을 옮겨요.
5. `App.tsx`에서 `Header`를 그리고, 그 아래에 `<BookCard ... />` 두 줄을 직접 적어요. 두 줄에는 서로 다른 책을 넣어요.
6. `npm run build`를 쳐요. `npm run dev`는 타입을 검사하지 않아요.

**꼭 지킬 것**
- 파일 자리와 이름은 `src/data/book.ts`, `src/components/BookCard.tsx`, `src/components/Header.tsx`예요. 뒤 단계와 예시 답안이 이 자리를 써요.
- `rating`은 숫자로 넘겨요(`rating={5}`).

**완료 기준**
- `내 독서 기록` 아래에 제목, 지은이, `별점 n점`이 다른 카드 두 장이 보여요.
- `npm run build`가 `error TS`로 멈추지 않고 `✓ built in`으로 끝나요.

<details><summary>힌트</summary>

JSON을 붙여 넣으면 키에 큰따옴표가 붙어 있어요. TypeScript에서도 그대로 돌고, 저장하면 Prettier가 따옴표를 떼요. `rating="5"`처럼 따옴표로 넘기면 화면은 멀쩡해 보여도 `npm run build`가 `error TS2322: Type 'string' is not assignable to type 'number'.`로 멈춰요. 숫자는 `rating={5}`로 넘겨요.

</details>

다시 볼 강의: [TypeScript 기초](../../83-ts-basics), [컴포넌트 만들기](../../85-react-components), [props로 데이터 전달하기](../../86-react-props)

### 3. 책 배열을 map으로 그려요

**목표**: `books` 배열의 10권이 카드 10장으로 그려지고, 정해 둔 두 권에만 `다 읽음` 배지가 붙어요.

**할 일**
1. `src/components/BookList.tsx`를 만들고 `books`를 가져와 `books.map`으로 카드를 그려요. 카드마다 `key={b.id}`를 붙여요.
2. `App.tsx`의 손으로 적은 카드 두 줄을 지우고 `<BookList />` 한 줄로 바꿔요. 맨 위의 `BookCard` import도 `BookList` import로 바꿔요. 안 쓰는 import가 남으면 다음 단계의 build가 멈춰요.
3. 다 읽은 책 표시를 연습해요. `BookList` 안에 잠깐 `const doneIds = [1, 3];`을 두고, 카드에 `done={doneIds.includes(b.id)}`를 넘겨요.
4. `BookCard`가 `done: boolean`을 받아 `{done && ...}`로 제목 옆에 `다 읽음` 배지를 그리게 해요.

**완료 기준**
- 카드가 10장 보여요. 첫 카드는 `어린 왕자`, 마지막 카드는 `운수 좋은 날`이에요.
- `다 읽음` 배지는 어린 왕자와 동물농장 두 카드에만 붙어요.
- F12 Console에 `Each child in a list should have a unique "key" prop.` 경고가 없어요.

<details><summary>힌트</summary>

카드가 한 장도 안 나오면 `map` 화살표 함수를 `{ }`로 열고 `return`을 빠뜨렸는지 봐요. F12 Console에 `Each child in a list should have a unique "key" prop.`이 나오면 `key`를 `BookCard` 태그에 붙였는지 봐요. 카드 안의 div에 붙이면 안 돼요.

</details>

다시 볼 강의: [리스트 렌더링 (map)](../../87-react-lists)

### 4. 버튼으로 다 읽음을 바꿔요

**목표**: 카드의 버튼으로 다 읽음을 켜고 끄면 배지와 위 숫자가 함께 바뀌어요.

**할 일**
1. 다 읽은 책 번호 목록을 `App`의 state로 옮겨요. `useState<number[]>([])`로 빈 배열에서 시작하고, 3단계의 `const doneIds = [1, 3];`은 지워요.
2. `App`에 `handleToggle(id)` 함수를 만들어요. 목록에 있는 번호면 `filter`로 빼고, 없으면 펼치기(`[...doneIds, id]`)로 더해요.
3. `App`이 `BookList`에 `doneIds`와 `onToggle={handleToggle}`을 넘기고, `BookList`는 받은 `onToggle`과 `id`를 카드에 그대로 건네요.
4. `BookCard`에 버튼을 달고 `onClick={() => onToggle(id)}`로 불러요. 버튼 글은 삼항으로 `다 읽었어요`와 `읽는 중으로 되돌리기`를 바꿔요.
5. `Header`가 `doneCount`를 받아 `다 읽은 책 n권`을 보여 주게 하고, `App`이 `doneIds.length`를 넘겨요.

**꼭 지킬 것**
- `doneIds` state는 `App`에만 둬요. `Header`와 `BookList`는 props로 받아요.

**완료 기준**
- 처음에는 `다 읽은 책 0권`이고 배지가 하나도 없어요.
- 어린 왕자의 `다 읽었어요`를 누르면 `다 읽음` 배지가 붙고 `다 읽은 책 1권`이 되며, 버튼이 `읽는 중으로 되돌리기`로 바뀌어요.
- 같은 버튼을 한 번 더 누르면 배지가 사라지고 `다 읽은 책 0권`으로 돌아가요.
- `npm run build`가 오류 없이 끝나요.

![App의 doneIds가 Header와 BookList, BookCard로 내려가고 onToggle이 위로 올라오는 구조](./img/reading-log-components.png)

<details><summary>힌트</summary>

`doneIds`를 `App`에 두는 까닭은 `Header`(숫자)와 `BookList`(배지) 둘 다 이 값을 보기 때문이에요. 같이 보는 값은 가장 가까운 부모에 둬요. 버튼에 `onClick={onToggle(id)}`처럼 괄호를 붙여 적으면 그리는 동안 함수가 불려요. `npm run build`는 `Type 'void' is not assignable to type 'MouseEventHandler<HTMLButtonElement> | undefined'.`로 알려 줘요.

</details>

다시 볼 강의: [useState와 useEffect](../../88-react-state-effect), [함수를 props로 전달하기](../../89-react-function-props)

### 5. 검색어와 별점으로 걸러요

**목표**: 검색 칸과 별점 버튼 네 개로 카드를 거르고, 남은 권수를 보여 줘요.

**할 일**
1. `BookList`에 검색어 `keyword` state를 만들고 입력 칸에 `value`와 `onChange`를 연결해요. 칸의 placeholder는 `제목이나 지은이로 찾기`예요.
2. 별점 기준 `minRating` state를 만들어요(처음 값 `0`).
3. `[0, 3, 4, 5]` 배열을 `map`으로 돌려 `모든 별점`, `3점 이상`, `4점 이상`, `5점 이상` 버튼을 만들고, 고른 버튼만 진한 색이 되게 `className`을 삼항으로 골라요.
4. `books.filter`로 `shown`을 만들어요. 조건은 둘이에요. 제목이나 지은이에 검색어가 들어 있는지(`||`), 별점이 `minRating` 이상인지예요. 조건마다 이름 붙인 변수에 담고 `&&`로 이어요.
5. `shown.length`로 `n권`을 찍고, 0권이면 `찾는 책이 없어요`를 보여 줘요. 카드는 `shown.map`으로 그려요.

**꼭 지킬 것**
- `shown`은 state로 만들지 않아요. 그릴 때마다 `books`와 두 state에서 계산해요.

**완료 기준**
- 아무것도 안 걸면 `10권`이에요.
- `오웰`을 치면 `2권`(동물농장, 1984)이에요.
- 검색어를 지우고 `4점 이상`을 누르면 `7권`이고, 그 버튼만 진한 색이에요.
- `오웰`과 `5점 이상`을 같이 걸면 `1권`(1984)이에요. 없는 제목을 치면 `0권`과 `찾는 책이 없어요`가 나와요.

<details><summary>힌트</summary>

`shown`은 state로 만들지 않아요. 매번 그릴 때 `books`와 조건 두 state에서 계산하면 돼요. 검색어 끝에 공백이 붙어도 걸리도록 `keyword.trim()`을 써요. 개수는 맞는데 카드가 10장 그대로면 `books.map`으로 그렸는지 봐요.

</details>

다시 볼 강의: [목록 필터링 (filter)](../../90-react-filter)

### 6. 새로고침해도 기록이 남게 해요

**목표**: 다 읽음 표시가 `localStorage`에 남아서 새로고침해도 그대로예요.

**할 일**
1. `App`에 저장 effect를 더해요. `doneIds`가 바뀔 때마다 `localStorage`의 `doneIds` 칸에 `JSON.stringify`로 넣어요.
2. 불러오기는 `useState`의 처음 값 자리에서 함수로 해요. 꺼낸 값이 있으면 `JSON.parse`로 되돌리고, `null`이면 빈 배열이에요.
3. 읽는 코드를 `try` `catch`로 감싸서 서랍 값이 깨져 있어도 빈 배열로 시작하게 해요.
4. 어린 왕자와 동물농장을 차례로 다 읽음으로 바꾸고, F12의 Application 탭에서 Local Storage의 `doneIds` 값을 본 뒤 새로고침해요.

**꼭 지킬 것**
- 저장 칸 이름은 `doneIds`예요.

**완료 기준**
- Application 탭의 Local Storage에 `doneIds` 칸이 있고 값이 `[1,3]`이에요.
- 새로고침해도 두 카드의 `다 읽음` 배지와 `다 읽은 책 2권`이 그대로예요.
- Console에서 `localStorage.setItem("doneIds", "{깨짐")`을 치고 새로고침하면 앱이 멈추지 않고 `다 읽은 책 0권`으로 시작해요.

<details><summary>힌트</summary>

불러오기를 `useEffect(..., [])`로 하면 저장 effect가 먼저 빈 배열 `[]`를 써서 서랍을 덮을 수 있어요. 처음 값 함수 `useState<number[]>(() => { ... })`로 읽으면 이 문제가 없어요. 깨진 값은 Console에서 `localStorage.setItem("doneIds", "{깨짐")`을 쳐서 일부러 만들어 볼 수 있어요.

</details>

다시 볼 강의: [localStorage에 데이터 저장하기](../../91-react-localstorage)

### 7. 책 목록을 서버에서 받아요

**목표**: 책 목록을 파이썬 서버의 `books.json`에서 받아 오고, 기다리는 중과 실패를 화면에 따로 보여 줘요.

**할 일**
1. `mkdir -p ~/book-server/api`로 서버 폴더를 만들고 `books.json`을 `api` 폴더에 넣어요.
2. `~/book-server`에서 `uv run python -m http.server 8000`을 켜고, 브라우저로 `http://localhost:8000/api/books.json`을 먼저 열어요.
3. `src/data/book.ts`에서 `books` 배열을 지우고 `Book` 타입만 남겨요. 책 정보는 이제 서버 파일 한 곳에만 있어요.
4. `BookList`의 `books`를 `useState<Book[]>([])`로 바꾸고, `useEffect(..., [])` 안에 `async function loadBooks()`를 만들어 `fetch("/api/books.json", { cache: "no-cache" })`와 `await res.json()`으로 받아 와요.
5. `vite.config.ts`의 `defineConfig` 안에 `server.proxy`로 `"/api"`를 `"http://localhost:8000"`에 넘겨요.
6. `loading`(`useState(true)`)과 `error`(`useState<string | null>(null)`) state를 더해요. `loadBooks` 안의 `await` 둘레를 `try` `catch` `finally`로 감싸고, `res.ok`가 아니면 `throw new Error(...)`로 `catch`에 보내요. `catch`에서는 `setError("책 목록을 불러오지 못했어요")`, `setLoading(false)`는 `finally`에 한 번만 적어요.
7. 화면을 세 갈래로 나눠요. 기다리는 중에는 `책 목록을 불러오는 중이에요`, 오류면 오류 글과 `다시 시도` 버튼, 오류가 없으면 `n권`과 카드예요.
8. 다시 시도는 `tryCount` 숫자 state를 만들어 버튼이 1씩 올리게 하고, 그 값을 effect의 의존성 배열에 넣어 만들어요.
9. 서버 터미널에서 `Ctrl+C`로 서버를 끄고 새로고침해요. 서버를 다시 켜고 `다시 시도`를 눌러요.

**꼭 지킬 것**
- 주소는 `http://localhost:8000/...`이 아니라 `"/api/books.json"`으로 부르고, 8000번으로 넘기는 일은 `vite.config.ts`의 proxy가 맡아요.
- `fetch`에 붙인 `{ cache: "no-cache" }`는 빼지 않아요. 브라우저가 받아 둔 답이 있어도 바뀌었는지 서버에 먼저 묻게 하는 설정이에요. 없으면 서버를 꺼도 받아 둔 책 10권이 그대로 나올 수 있어요.
- `src/data/book.ts`에는 `Book` 타입만 남겨요.

**완료 기준**
- `http://localhost:8000/api/books.json`에 책 10권 JSON이 보여요. 앱이 책을 처음 받으면 서버 터미널에 `"GET /api/books.json HTTP/1.1" 200 -` 줄이 찍히고, 새로고침하면 번호가 `304`인 줄이 찍혀요. `304`는 파일이 그대로라서 내용을 다시 보내지 않았다는 뜻이에요.
- 앱에 `책 목록을 불러오는 중이에요`가 잠깐 보인 뒤 `10권`과 카드 10장이 나와요.
- 서버를 끄고 새로고침하면 `책 목록을 불러오지 못했어요`와 `다시 시도`가 나오고, 카드와 `n권`은 보이지 않아요.
- 서버를 켜고 `다시 시도`를 누르면 오류 글이 사라지고 `10권`이 돌아와요.

![브라우저의 /api 요청이 Vite proxy를 거쳐 파이썬 서버 8000번의 books.json으로 가는 흐름](./img/reading-log-proxy.png)

![불러오는 중, 오류와 다시 시도, 목록 세 화면](./img/reading-log-states.png)

<details><summary>힌트</summary>

Console에 `Unexpected token '<'`가 나오면 `proxy`가 없어서 앱의 HTML이 온 거예요. 서버를 껐는데도 카드가 그대로 나오면 `fetch`에 `{ cache: "no-cache" }`를 붙였는지 봐요. `useEffect(async () => ...)`처럼 effect 함수에 바로 `async`를 붙이지 말고, 안에 함수를 만들어 불러요. `try`를 `loadBooks();`를 부르는 바깥에 두면 `catch`가 불리지 않아요. 다시 시도할 때 오류 글과 카드가 같이 보이면 `loadBooks` 맨 앞에서 `setError(null)`을 불렀는지 봐요.

</details>

다시 볼 강의: [서버에서 데이터 불러오기](../../92-react-fetch), [로딩과 오류 상태 처리](../../93-react-loading-error)

## 마무리 체크리스트

- [ ] `npm run build`가 타입 검사(`tsc -b`)까지 오류 없이 `✓ built in`으로 끝나요
- [ ] 책 정보는 `~/book-server/api/books.json` 한 곳에만 있고, `src/data/book.ts`에는 `Book` 타입만 남았어요
- [ ] `오웰`은 `2권`, `4점 이상`은 `7권`, `오웰`과 `5점 이상`을 같이 걸면 `1권`(1984)이에요
- [ ] 다 읽음으로 바꾼 책이 새로고침 뒤에도 그대로예요
- [ ] 파이썬 서버를 끄면 `책 목록을 불러오지 못했어요`와 `다시 시도`가 나오고, 켠 뒤 누르면 `10권`이 돌아와요
- [ ] 라우터나 상태 관리 라이브러리 없이 `useState`와 `useEffect`만 썼어요

## 더 해 보기

- "읽는 중인 책만" 체크박스를 더해 보세요. `filter`에 조건 변수 하나를 더하면 돼요. `BookList`가 `doneIds`를 이미 받고 있어요.
- 검색어도 서랍에 남겨 보세요. 다시 열었을 때 마지막에 찾던 글자가 칸에 들어 있으면 돼요.
- 앱 코드는 그대로 두고 `books.json`에만 책 한 권을 더해 보세요. `id`는 11번을 쓰고, 새로고침하면 카드가 11장이 돼야 해요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 이름과 줄 순서가 달라도 화면에서 같은 일이 일어나면 괜찮아요. 파일은 [solution](./solution) 폴더에 있고, 프로젝트에서는 아래 자리에 들어가요.

| solution 파일 | 프로젝트 안 자리 |
| --- | --- |
| `App.tsx` | `src/App.tsx` |
| `Header.tsx` | `src/components/Header.tsx` |
| `BookList.tsx` | `src/components/BookList.tsx` |
| `BookCard.tsx` | `src/components/BookCard.tsx` |
| `book.ts` | `src/data/book.ts` |
| `vite.config.ts` | `vite.config.ts` (프로젝트 맨 위) |

`src/index.css`는 1단계의 `@import "tailwindcss";` 한 줄이에요. `books.json`은 시작 파일 그대로 `~/book-server/api/books.json`에 둬요.

`src/App.tsx`

```tsx
import { useEffect, useState } from "react";
import Header from "./components/Header";
import BookList from "./components/BookList";

function App() {
  const [doneIds, setDoneIds] = useState<number[]>(() => {
    try {
      const saved = localStorage.getItem("doneIds");
      return saved ? JSON.parse(saved) : [];
    } catch (error) {
      console.error(error);
      return [];
    }
  });

  useEffect(() => {
    localStorage.setItem("doneIds", JSON.stringify(doneIds));
  }, [doneIds]);

  function handleToggle(id: number) {
    if (doneIds.includes(id)) {
      setDoneIds(doneIds.filter((d) => d !== id));
      return;
    }
    setDoneIds([...doneIds, id]);
  }

  return (
    <main className="min-h-screen bg-sky-50 p-10">
      <Header doneCount={doneIds.length} />
      <BookList doneIds={doneIds} onToggle={handleToggle} />
    </main>
  );
}

export default App;
```

`src/components/BookList.tsx`

```tsx
import { useEffect, useState } from "react";
import BookCard from "./BookCard";
import type { Book } from "../data/book";

const ratings = [0, 3, 4, 5];
const activeBtn = "mx-1 rounded-full bg-sky-700 px-4 py-1 font-bold text-white";
const idleBtn = "mx-1 rounded-full bg-sky-100 px-4 py-1 font-bold text-sky-900";

type BookListProps = {
  doneIds: number[];
  onToggle: (id: number) => void;
};

function BookList({ doneIds, onToggle }: BookListProps) {
  const [books, setBooks] = useState<Book[]>([]);
  const [keyword, setKeyword] = useState("");
  const [minRating, setMinRating] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tryCount, setTryCount] = useState(0);

  const shown = books.filter((b) => {
    const word = keyword.trim();
    const matchWord = b.title.includes(word) || b.author.includes(word);
    const matchRating = b.rating >= minRating;
    return matchWord && matchRating;
  });

  useEffect(() => {
    async function loadBooks() {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch("/api/books.json", { cache: "no-cache" });
        if (!res.ok) {
          throw new Error(`서버 응답 오류: ${res.status}`);
        }
        const data = await res.json();
        setBooks(data);
      } catch (err) {
        console.error(err);
        setError("책 목록을 불러오지 못했어요");
      } finally {
        setLoading(false);
      }
    }

    loadBooks();
  }, [tryCount]);

  return (
    <section>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-sky-300 bg-white px-4 py-2"
        placeholder="제목이나 지은이로 찾기"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      <div className="mt-4 text-center">
        {ratings.map((r) => (
          <button
            key={r}
            className={minRating === r ? activeBtn : idleBtn}
            onClick={() => setMinRating(r)}
          >
            {r === 0 ? "모든 별점" : `${r}점 이상`}
          </button>
        ))}
      </div>
      {loading && (
        <p className="mt-6 text-center text-lg text-sky-700">
          책 목록을 불러오는 중이에요
        </p>
      )}
      {error && (
        <div className="mx-auto mt-6 max-w-sm rounded-xl bg-red-50 p-4 text-center font-bold text-red-700">
          <p>{error}</p>
          <button
            className="mt-3 rounded-full bg-red-700 px-5 py-2 text-white"
            onClick={() => setTryCount(tryCount + 1)}
          >
            다시 시도
          </button>
        </div>
      )}
      {!loading && !error && (
        <p className="mt-4 text-center text-sky-700">{shown.length}권</p>
      )}
      {!loading && !error && shown.length === 0 && (
        <p className="mt-4 text-center text-sky-700">찾는 책이 없어요</p>
      )}
      {shown.map((b) => (
        <BookCard
          key={b.id}
          id={b.id}
          title={b.title}
          author={b.author}
          rating={b.rating}
          done={doneIds.includes(b.id)}
          onToggle={onToggle}
        />
      ))}
    </section>
  );
}

export default BookList;
```

`src/components/BookCard.tsx`

```tsx
type BookCardProps = {
  id: number;
  title: string;
  author: string;
  rating: number;
  done: boolean;
  onToggle: (id: number) => void;
};

function BookCard({
  id,
  title,
  author,
  rating,
  done,
  onToggle,
}: BookCardProps) {
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-sky-200 bg-white p-6 shadow-md">
      <h2 className="text-2xl font-bold text-sky-900">
        {title}
        {done && (
          <span className="ml-2 rounded-full bg-green-100 px-3 py-1 text-sm font-bold text-green-700">
            다 읽음
          </span>
        )}
      </h2>
      <p className="mt-2 text-sky-700">{author}</p>
      <p className="mt-1 font-bold text-amber-600">별점 {rating}점</p>
      <button
        className="mt-4 rounded-full bg-sky-700 px-5 py-2 font-bold text-white"
        onClick={() => onToggle(id)}
      >
        {done ? "읽는 중으로 되돌리기" : "다 읽었어요"}
      </button>
    </div>
  );
}

export default BookCard;
```

`vite.config.ts`

```ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
```

`Header.tsx`와 `book.ts`는 [solution](./solution) 폴더에서 봐요.

이 답안으로 실제로 `npm run build`를 친 결과예요. 이 기록은 Node.js 26과 Vite 8.4.5로 돌렸어요. 판 번호와 시간, 파일 이름 뒤의 글자는 사람마다 달라요.

```text
$ npm run build

> reading-log@0.0.0 build
> tsc -b && vite build

vite v8.4.5 building client environment for production...
transforming...
✓ 19 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.46 kB │ gzip:  0.29 kB
dist/assets/index-rffEIk53.css   10.89 kB │ gzip:  2.85 kB
dist/assets/index-5xrGkvWg.js   221.72 kB │ gzip: 69.54 kB

✓ built in 489ms
```

서버 쪽 터미널이에요. 켜면 첫 줄이 나오고, `/api/books.json` 요청이 Vite proxy를 거쳐 올 때마다 요청 줄이 하나씩 찍혀요. 앱을 처음 열었을 때와 새로고침했을 때 두 줄씩이에요. 개발 중에는 StrictMode가 effect를 한 번 더 실행해서 그래요.

```text
$ uv run python -m http.server 8000
Serving HTTP on :: port 8000 (http://[::]:8000/) ...
::1 - - [22/Dec/2026 22:27:29] "GET /api/books.json HTTP/1.1" 200 -
::1 - - [22/Dec/2026 22:27:29] "GET /api/books.json HTTP/1.1" 304 -
::1 - - [22/Dec/2026 22:27:32] "GET /api/books.json HTTP/1.1" 304 -
::1 - - [22/Dec/2026 22:27:32] "GET /api/books.json HTTP/1.1" 304 -
```

맥에서 돌린 기록이에요. 컴퓨터에 따라 `::`는 `0.0.0.0`, `::1`은 `127.0.0.1`로 나와요.

서버를 끈 채로 `/api/books.json`을 부르면 `npm run dev`를 켠 터미널에 이렇게 찍혀요. 앱은 502 응답을 받아 오류 안내를 보여 줘요.

```text
10:43:58 AM [vite] http proxy error: /api/books.json
Error: connect ECONNREFUSED 127.0.0.1:8000
```

컴퓨터에 따라 둘째 줄이 `AggregateError [ECONNREFUSED]:`로 나오기도 해요. `localhost`의 두 주소(`::1`, `127.0.0.1`)에 모두 붙지 못했다는 말이라 뜻은 같아요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
