# React 14강 · 로딩과 오류 상태 처리

> 13강에서는 `useEffect` 안에서 `fetch`와 `async`/`await`로 파이썬 서버의 `api/menus.json`을 받아 왔어요. 서버가 빠르고 멀쩡할 때만 잘 돌아가요. 서버가 느리면 메뉴가 올 때까지 "찾는 메뉴가 없어요"가 뜨고, 서버가 꺼져 있으면 아무 안내 없이 같은 화면이 남아요. 이번에는 `loading`과 `error` state를 더하고, 자바스크립트 10강에서 배운 `try` `catch` `finally`를 `fetch`에 붙여 불러오는 중, 실패, 성공 세 화면을 나눠 보여 줘요. 수업에서 `try`와 `catch`를 `async` 함수 밖에 두었더니 오류가 잡히지 않았던 일도 시간 순서로 풀어요. 실습은 13강까지 고친 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/93-react-loading-error/react-loading-error-slides.html) · [PDF 받기](https://axroadmap.com/decks/93-react-loading-error/react-loading-error-slides.pdf) | [React 13강 · 서버에서 데이터 불러오기](../92-react-fetch) | [React 15강 · 화면 단위 테스트](../222-react-testing) |

<!-- /curriculum:top -->

## 학습 목표

- 서버 요청 하나에 기다리는 중, 성공, 실패 세 상태가 있다는 것을 설명할 수 있어요.
- `loading`을 `useState(true)`로 만들고 기다리는 동안 안내 글을 그릴 수 있어요.
- `error`를 `useState<string | null>(null)`로 만들고 실패했을 때 안내 글을 그릴 수 있어요.
- `try` `catch` `finally`를 `async` 함수 안 `await` 둘레에 넣고, `loading`은 `finally`에서 한 번만 꺼요.
- `res.ok`를 확인하고 `throw new Error(...)`를 던져 404나 500도 `catch`로 받을 수 있어요.
- `try`로 `loadMenus();`를 부르기만 하면 `catch`가 받지 못하는 까닭을 시간 순서로 설명하고 고칠 수 있어요.
- `useEffect(async () => ...)`가 왜 안 되는지 알고 안쪽에 `async function`을 만들어 불러요.
- `tryCount` 숫자 state로 다시 시도 버튼을 만들 수 있어요.

## 시작하기 전에

- 13강까지 고친 `~/my-cafe`에서 시작해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요. `~/cafe-server/api/menus.json`은 앱 폴더 밖이라 시작 파일에 없어요. 없으면 [13강 실습 1번](../92-react-fetch)으로 만들어요.
- VS Code에서 `my-cafe` 폴더를 열고 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 봐요.
- 13강에서 만든 파이썬 서버(`uv run python -m http.server 8000`)와 `api/menus.json`, Vite의 `server.proxy`(`/api`를 `http://localhost:8000`으로)가 있어야 해요. 서버를 껐다 켜는 장면이 나와요.
- 9강의 `useState` `useEffect`, 13강의 `fetch`와 `async`/`await`, 자바스크립트 10강의 `try` `catch` `finally`, 자바스크립트 5강의 `filter`, 자바스크립트 11강의 펼치기를 배운 것으로 써요.
- 이 챕터는 13강 다음이에요. 13강의 `MenuList`가 `useEffect` 안에서 `loadMenus` 함수를 만들어 부르는 모양에서 시작해요.
- 파일은 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 다루지 않아요: axios, React Query, 백엔드 쪽 CORS 설정, debounce.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 서버가 느리면 3초 동안 "찾는 메뉴가 없어요", 서버가 꺼지면 같은 화면이 계속, 요청 하나의 세 상태 |
| 2 · loading state | 6~8 | `loading`을 `true`로 시작해 안내 글 그리기, 답을 받은 뒤 `setLoading(false)`, 서버가 꺼지면 계속 불러오는 중 |
| 3 · try / catch / finally | 9~14 | 자바스크립트 10강의 모양 다시 보기, `loadMenus` 안에 세 블록, 성공과 실패가 갈라지는 길, `res.ok` 확인 뒤 `throw`, `error` 글 그리기, `finally`에 `loading` 끄기 |
| 4 · 수업에서 막혔던 곳 | 15~21 | `try`가 `loadMenus();`만 부르면 `catch`가 안 불리는 것, Console 번호로 순서 보기, 시간 순서 그림 두 장(옮기기 전과 뒤), `await`가 있어야 `try`가 열려 있는 것, 함수 안으로 옮기기, `useEffect(async ...)` |
| 5 · 오류와 함정 | 22~23 | `catch`에서 `setError`를 빼면 "없어요"로 보이는 것, 다시 시도 때 `error`를 안 비운 것 |
| 6 · 실제 상황 | 24~27 | `tryCount`로 다시 시도 버튼, 서버를 끄고 켜며 세 화면 확인, `loading`과 `error` 값에 따른 화면, 서버 끄기와 주소 틀리기와 느린 서버로 직접 확인하기 |
| 정리 | 28~30 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```tsx
const [loading, setLoading] = useState(true);
const [error, setError] = useState<string | null>(null);

useEffect(() => {
  async function loadMenus() {
    try {
      const res = await fetch("/api/menus.json", { cache: "no-cache" });
      if (!res.ok) {
        throw new Error(`서버 응답 오류: ${res.status}`);
      }
      const data = await res.json();
      setMenus(data);
    } catch (err) {
      console.error(err);
      setError("메뉴를 불러오지 못했어요");
    } finally {
      setLoading(false);
    }
  }
  loadMenus();
}, []);
```

- `try`는 `await`가 있는 줄을 감싸요. `async` 함수는 안에서 난 오류를 부른 곳으로 던지지 않아요. 거부된(rejected) `Promise`에 담아 돌려줘요. `loadMenus();`처럼 `await` 없이 부르면 `try`는 그 `Promise`를 기다리지 않고 끝나서 `catch`가 불리지 않아요. 첫 `await`보다 먼저 `throw`해서 `try`가 아직 실행 중일 때도 마찬가지예요.
- `{ cache: "no-cache" }`는 13강에서 붙인 그대로 둬요. 이 옵션이 없으면 서버를 꺼도 브라우저가 받아 둔 메뉴를 다시 써서 오류 화면이 안 나올 수 있어요. 슬라이드의 `fetch`에는 이 옵션이 없어요.
- `fetch`는 404나 500도 "답이 왔다"며 끝나요. `res.ok`를 확인해 직접 `throw`해야 `catch`가 받아요.
- 성공해도 실패해도 `loading`은 꺼야 해서 `finally`에 한 번만 적어요.
- 안내 글은 `{loading && ...}`, `{error && ...}`, `{!loading && !error && shown.length === 0 && ...}` 세 갈래로 나눠요. 메뉴 카드를 그리는 `shown.map`은 그대로 둬요.
- `useEffect`에 넘기는 함수는 정리 함수만 돌려줄 수 있어서 `async`를 붙이지 않고, 안쪽에 `async function`을 만들어 불러요.

## 실습

13강의 `MenuList.tsx`를 이어서 고쳐요. 파이썬 서버를 켠 터미널과 `npm run dev`를 켠 터미널을 따로 둬요.

```bash
cd ~/cafe-server
uv run python -m http.server 8000
```

```bash
cd ~/my-cafe
npm run dev
```

1. `MenuList.tsx`에 `loading`과 `error` state를 만들어요.
2. `loadMenus` 안에 `try` `catch` `finally`를 넣고, `await fetch` 다음에 `res.ok`를 확인해요.
3. 9강에서 적은 `{shown.length === 0 && (...)}` 덩어리를 아래 세 덩어리로 바꿔요. 옛 덩어리를 남겨 두면 서버가 꺼졌을 때 오류 글과 "찾는 메뉴가 없어요"가 같이 나와요.

   ```tsx
   {loading && (
     <p className="mt-6 text-center text-lg text-amber-700">
       메뉴를 불러오는 중이에요…
     </p>
   )}
   {error && (
     <p className="mx-auto mt-6 max-w-sm rounded-xl bg-red-50 p-4 text-center font-bold text-red-700">
       {error}
     </p>
   )}
   {!loading && !error && shown.length === 0 && (
     <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>
   )}
   ```

4. 불러오는 중 화면을 눈으로 봐요. 내 컴퓨터의 서버는 금방 답해서 그냥 열면 안내 글이 안 보여요. `try` 안의 `fetch` 줄 바로 위에 3초를 기다리는 줄을 잠깐 넣고 새로고침해요. "메뉴를 불러오는 중이에요…"가 3초 동안 보이면 이 줄을 지워요.

   ```tsx
   await new Promise((resolve) => setTimeout(resolve, 3000));
   ```

5. 파이썬 서버를 `Ctrl+C`로 끄고 페이지를 새로 열어 "메뉴를 불러오지 못했어요"가 뜨는지 봐요.
6. 다시 시도 버튼을 달아요. 서버는 아직 켜지 않아요. `const [tryCount, setTryCount] = useState(0);`을 만들고, `loadMenus`의 `try` 위에 `setLoading(true);`와 `setError(null);`을 적어요. 메뉴를 불러오는 `useEffect`의 대괄호는 `[tryCount]`로 바꿔요. `{error && (...)}` 덩어리는 아래처럼 버튼이 있는 상자로 바꿔요.

   ```tsx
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
   ```

   페이지를 새로 열어 버튼이 보이면 서버를 다시 켜고 눌러요. 메뉴가 나오면 돼요.
7. 주소를 `/api/menu.json`으로 틀려서 404가 `catch`로 오는지 봐요. Console에 `Error: 서버 응답 오류: 404`가 나와요. 다 봤으면 주소를 원래대로 고쳐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `useState(true)` | 기다리는 중으로 시작하는 `loading` state를 만들어요 |
| `useState<string \| null>(null)` | 안내 글이나 `null`을 담는 `error` state를 만들어요 |
| `if (!res.ok) { throw new Error(...) }` | 404나 500도 실패로 던져 `catch`로 보내요 |
| `} finally { setLoading(false); }` | 성공해도 실패해도 한 번 `loading`을 꺼요 |
| `useEffect(..., [tryCount])` | `tryCount`가 바뀌면 다시 불러와요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Uncaught (in promise) Error: 서버 응답 오류: 502` | `try`가 함수 밖에서 `loadMenus();`만 불렀어요 | `try`와 `catch`를 함수 안 `await` 둘레로 옮겨요 |
| `SyntaxError: Unexpected token '<', "<!DOCTYPE "... is not valid JSON` | 404 HTML을 JSON으로 읽었어요 | `res.json()` 앞에 `if (!res.ok) { throw ... }`를 넣어요 |
| `Failed to execute 'json' on 'Response': Unexpected end of JSON input` | 서버가 꺼져 빈 답이 왔어요 | `res.ok`로 먼저 거르고 서버를 켜요 |
| `Argument of type '() => Promise<void>' is not assignable to parameter of type 'EffectCallback'.` | `useEffect(async () => ...)`로 썼어요 | 안쪽에 `async function`을 만들어 불러요 |
| `'setError' is declared but its value is never read.` | `catch`에서 `setError`를 안 불렀어요 | `catch` 안에 `setError(...)`를 적어요 |
| 서버를 껐는데도 메뉴 카드가 그대로 나와요 | 브라우저가 받아 둔 답을 다시 썼어요 | `fetch`에 `{ cache: "no-cache" }`를 붙였는지 봐요 |
| 화면에 계속 "불러오는 중이에요" | `setLoading(false)`에 닿지 못해요 | `finally` 안으로 옮겨요 |
| 오류 글과 메뉴 카드가 같이 보여요 | 다시 시도할 때 `error`를 안 비웠어요 | 시작할 때 `setError(null)`을 불러요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/             이 챕터를 시작할 때의 my-cafe 파일 (앞 챕터를 끝낸 모양)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         단계마다 my-cafe의 src 파일을 만들어요 (tools/pages/)
  demo.js          파이썬 서버를 켜고 끄며 Vite, Chromium으로 단계마다 화면을 찍어 tools/out/에 저장해요
  base.py          편집기, 브라우저, Console, VS Code 밑줄 메시지 그림
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
react-loading-error-slides.html   배포용 HTML
react-loading-error-slides.pdf    슬라이드 PDF
```

- 화면 캡처, Console, VS Code 빨간 밑줄 메시지는 `demo.js`가 실제로 실행한 값이에요. Node.js v26.14.0, Vite 8.4.2, React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, 리눅스의 Chromium을 썼어요. 글꼴이 수강생 화면과 다를 수 있어요.
- 서버가 느린 화면은 서버 대신 Playwright가 요청을 3초 늦춰 찍었어요. 개발 중 `StrictMode`가 effect를 두 번 실행해서 Console 줄이 두 번씩 찍히지만, 슬라이드에는 한 번씩만 옮겼어요.
- 슬라이드의 `fetch`는 `{ cache: "no-cache" }` 없이 찍었어요. 실습에서 이 옵션을 빼면 받아 둔 답 때문에 서버를 꺼도 카드가 나올 수 있어요.
- 이 덱은 13강의 끝 모양(`useEffect` 안의 `async function loadMenus`와 `/api/menus.json`, Vite proxy)을 이어 써요. 13강의 코드가 바뀌면 `tools/pages.py`의 `base92` 단계를 같이 고쳐요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides react-loading-error-slides.html
node ../tools/export.js slides react-loading-error-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 13강 · 서버에서 데이터 불러오기](../92-react-fetch) · [커리큘럼](../README.md) · [다음: React 15강 · 화면 단위 테스트 →](../222-react-testing)

<!-- /curriculum:nav -->
