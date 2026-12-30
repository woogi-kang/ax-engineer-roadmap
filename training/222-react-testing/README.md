# React 15강 · 화면 단위 테스트

> 14강까지 만든 `my-cafe`에는 버튼과 조건이 많아졌어요. 한 줄을 고칠 때마다 손으로 다 눌러 볼 수 없어서, 조건 지우기 버튼에서 분류 한 줄이 빠져도 아무도 몰라요. 이번에는 눌러 보고 확인하는 일을 코드로 적어요. Vitest와 Testing Library로 테스트 일곱 개를 쓰고, 서버가 없는 곳에서 `fetch`의 답까지 직접 정해요. 마지막에는 앱을 여섯 번 고장 내서 우리 테스트가 무엇을 잡고 무엇을 놓치는지 세어 봐요. 실습은 14강까지 고친 `~/my-cafe`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/222-react-testing/react-testing-slides.html) · [PDF 받기](https://axroadmap.com/decks/222-react-testing/react-testing-slides.pdf) | [React 14강 · 로딩과 오류 상태 처리](../93-react-loading-error) | [Next.js 1강 · Next.js 소개](../94-why-nextjs) |

<!-- /curriculum:top -->

## 학습 목표

- 테스트 하나를 그리기, 누르기, 확인하기 세 걸음으로 쓸 수 있어요.
- `vite.config.ts`의 `test` 칸과 `setup.ts`가 하는 일을 말하고, 빠졌을 때 나오는 메시지로 원인을 찾아요.
- 버튼과 제목을 `getByRole`로, 그 밖의 글을 `getByText`로 찾아요.
- 지금 있어야 하면 `getBy`, 없어야 하면 `queryBy`, 조금 뒤에 뜨면 `await findBy`를 골라요.
- `vi.stubGlobal`로 `fetch`를 바꿔서 서버 없이 `App` 전체를 테스트하고, 500인 날도 만들어요.
- `await`가 빠져서 통과한 테스트를 찾아 고칠 수 있어요.
- 단위 테스트가 못 잡는 고장 두 가지(요청 주소, CSS로 숨은 버튼)를 예로 들 수 있어요.

## 시작하기 전에

- 14강까지 고친 `~/my-cafe`에서 시작해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- 파이썬 서버는 켜지 않아도 돼요. 오늘 테스트는 서버 없이 돌아가요.
- 10강의 props로 함수 넘기기, 11강의 조건 네 가지와 `reset`, 12강의 `localStorage`, 14강의 `loading`과 `error`, 다시 시도 버튼을 배운 것으로 써요. 자바스크립트 12강의 `await`도 나와요.
- 파이썬 프로그래밍 19강의 [pytest](../176-pytest)와 같은 생각이에요. 안 들었어도 돼요.
- 다루지 않아요: 화면 사진 비교(스냅숏), 커버리지 숫자, Jest, MSW, 훅만 따로 테스트하기, 진짜 브라우저로 보기(Next.js 21강).

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 눈으로만 확인하면 | 3~5 | 조건 지우기에서 분류가 안 지워지는 장면, 눌러 볼 조합 32가지, 그리고 누르고 확인하는 세 걸음 |
| 2 · 첫 테스트 | 6~12 | 도구 다섯 개, `vite.config.ts`와 `setup.ts`, 장바구니 합계 테스트, 일부러 실패시키기, 설정을 빠뜨린 메시지 두 가지 |
| 3 · 손님처럼 찾고 누르기 | 13~16 | 역할과 글자로 찾기, `getBy` `queryBy` `findBy`, 빼기 누르고 `vi.fn`으로 확인하기, 클래스로 찾으면 깨지는 까닭 |
| 4 · 서버 없이 App 전체 보기 | 17~24 | 서버가 없어서 뜨는 오류 화면, 가짜 `fetch`, 늦게 뜨는 메뉴 기다리기, 두 번 담기와 찾기와 품절, 500과 다시 시도, 조건 지우기, 테스트마다 치우기 |
| 5 · 통과했는데 틀린 경우 | 25~27 | `await`가 빠진 테스트, 틀린 주소, CSS로 숨은 버튼 |
| 6 · 실제 상황 | 28~30 | 고장 여섯 개를 내고 세기, 무엇부터 적을지, `npm test`를 켜 두고 쓰기 |
| 정리 | 31~33 | 막혔을 때 보는 표, 언제 쓰는지, 한 장 요약 |

## 핵심 개념

### 화면이 멀쩡해 보이는데 왜 테스트가 필요한가요

조건 지우기를 누르면 검색어가 비워지고 메뉴도 나와요. 그래서 된 것처럼 보여요. 그런데 차 분류를 고른 뒤에 눌러 보면 차 버튼이 그대로 눌려 있어요. `reset`에서 `setCategory("전체");` 한 줄이 빠졌거든요. 타입 검사도 빌드도 이 고장을 몰라요.

메뉴 찾기의 조건을 섞으면 2 × 4 × 2 × 2로 32가지예요. 고칠 때마다 다 눌러 볼 수 없으니, 눌러 보는 순서를 파일에 적어 두고 컴퓨터가 다시 누르게 해요.

### 테스트는 어디에서 도나요

브라우저 창은 뜨지 않아요. `jsdom`이라는 가짜 화면이 Node 안에 있고, Testing Library가 거기에 컴포넌트를 그려요. 창을 띄우지 않아서 일곱 개가 2초 안에 끝나요. 대신 CSS로 꾸민 모양과 진짜 서버는 못 봐요.

### 무엇으로 찾아야 오래가나요

손님은 초록색 `rounded-full`을 찾지 않고 담기 버튼을 찾아요. 테스트도 그렇게 찾으면 색이나 태그 안쪽을 고쳐도 깨지지 않아요. `<button>`의 역할은 `button`, `<h2>`의 역할은 `heading`이에요.

| 찾는 말 | 못 찾으면 | 이럴 때 써요 |
| --- | --- | --- |
| `getByRole(...)` | 바로 실패해요 | 지금 꼭 있어야 할 때 |
| `queryByRole(...)` | `null`을 돌려줘요 | 없어야 하는 것을 확인할 때 |
| `await findByRole(...)` | 1초 기다린 뒤 실패해요 | 서버 답처럼 늦게 뜰 때 |

`findBy` 앞에 `await`를 빠뜨리면 메뉴가 아니라 `Promise`를 확인해요. `Promise`는 비어 있는 값이 아니라서, 메뉴에 없는 붕어빵을 찾아도 통과해요.

### 서버가 없는데 메뉴는 어디서 오나요

`App`을 그냥 그리면 14강에서 만든 오류 안내가 떠요. 브라우저는 `/api/menus.json` 앞에 `http://localhost:5173`을 붙여 주는데, 테스트에는 그 주소가 없거든요. 개발 서버를 켜 둬도 똑같이 실패해요. 그래서 `fetch`라는 이름에 우리 함수를 끼우고, 답도 우리가 적어요.

```tsx
const ask = vi.fn();

beforeEach(() => {
  ask.mockReset();
  ask.mockImplementation(async () => Response.json(menus));
  vi.stubGlobal("fetch", ask);
});
```

가짜는 내가 적은 대로만 답해요. 앱이 주소를 틀리게 적어도 메뉴를 주니까 테스트는 통과해요. 진짜 서버와 맞는지는 함께 켜 보는 테스트가 봐야 해요.

### 하나만 돌리면 통과하는데 전부 돌리면 왜 실패하나요

앞 테스트의 흔적이 남아서예요. 12강부터 장바구니를 `localStorage`에 담아요. 치우지 않으면 앞 손님이 담은 한 잔이 다음 테스트에도 있어서 1잔이 아니라 2잔이 돼요. `setup.ts`의 `afterEach`가 화면, 저장한 장바구니, 가짜 `fetch`를 테스트마다 치워요.

## 실습

테스트를 다 쓴 파일은 [완성 파일](./project/)에 있어요. 먼저 직접 쓰고 막힐 때만 봐요.

### 1. 도구를 설치하고 설정해요 (6~8쪽)

```bash
cd ~/my-cafe
npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom
```

`vite.config.ts`의 첫 줄을 바꾸고 `test` 칸을 더해요. `plugins`와 `server`는 그대로 둬요.

```ts
import { defineConfig } from "vitest/config";
```

```ts
  test: {
    environment: "jsdom",
    setupFiles: "./src/setup.ts",
  },
```

`package.json`의 `scripts`에서 `"dev"` 아래에 한 줄을 더해요.

```json
    "test": "vitest",
```

`src/setup.ts`를 만들어요.

```ts
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.unstubAllGlobals();
});
```

### 2. 장바구니부터 테스트해요 (9~11쪽)

`src/components/Cart.test.tsx`를 만들어요.

```tsx
import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import Cart from "./Cart";

const items = [
  { id: 1, name: "아메리카노", price: 4500, qty: 2 },
  { id: 3, name: "모카", price: 5500, qty: 1 },
];

test("합계는 가격과 수량을 곱해 더해요", () => {
  render(<Cart items={items} onRemove={() => {}} onClear={() => {}} />);
  expect(screen.getByText("합계 14500원")).toBeInTheDocument();
});
```

```bash
npx vitest run
```

```
 RUN  v5.1.2 /home/me/my-cafe

 ✓ src/components/Cart.test.tsx (1 test) 35ms

 Test Files  1 passed (1)
      Tests  1 passed (1)
   Start at  03:18:47
   Duration  756ms (environment 73%, setup 13%, transform 7%, tests 6%, import 1%, worker 1%)
```

통과했으면 `Cart.tsx`에서 `total`을 계산하는 줄의 `* c.qty`를 지우고 다시 돌려요. 화면 내용 가운데 합계가 10000으로 나와요. 확인했으면 되돌려요.

### 3. 빼기를 눌러요 (13~15쪽)

`Cart.test.tsx` 맨 위에 `userEvent`를 불러오고, `vitest`에서 `vi`도 가져와요. 그다음 아래에 테스트를 더해요.

```tsx
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
```

```tsx
test("빼기를 누르면 그 메뉴 번호를 알려 줘요", async () => {
  const onRemove = vi.fn();
  render(<Cart items={items} onRemove={onRemove} onClear={() => {}} />);
  await userEvent.click(screen.getAllByRole("button", { name: "빼기" })[1]);
  expect(onRemove).toHaveBeenCalledWith(3);
});
```

`npx vitest run`을 쳐서 `Tests  2 passed (2)`가 나오면 돼요.

### 4. App 전체를 테스트해요 (17~23쪽)

`src/App.test.tsx`를 만들어요. 먼저 가짜 서버와 첫 테스트예요.

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import App from "./App";

const menus = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false, category: "커피" },
  { id: 2, name: "라떼", price: 5000, soldOut: true, category: "커피" },
  { id: 4, name: "녹차", price: 4800, soldOut: false, category: "차" },
];
const ask = vi.fn();

beforeEach(() => {
  ask.mockReset();
  ask.mockImplementation(async () => Response.json(menus));
  vi.stubGlobal("fetch", ask);
});

test("같은 메뉴를 두 번 담으면 한 줄에 두 잔이에요", async () => {
  render(<App />);
  const [americano] = await screen.findAllByRole("button", { name: "담기" });
  await userEvent.click(americano);
  await userEvent.click(americano);
  expect(screen.getByText("장바구니 2잔")).toBeInTheDocument();
  expect(screen.getByText(/아메리카노 × 2/)).toBeInTheDocument();
});
```

`npx vitest run`이 통과하면 하나씩 더해요. 한 개 더할 때마다 돌려 봐요.

```tsx
test("품절 메뉴에는 담기 버튼이 없어요", async () => {
  render(<App />);
  const buttons = await screen.findAllByRole("button", { name: "담기" });
  expect(buttons).toHaveLength(2);
});

test("이름으로 찾으면 맞는 메뉴만 남아요", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "녹차" });
  await userEvent.type(screen.getByPlaceholderText("메뉴 찾기"), "녹");
  expect(screen.getByRole("heading", { name: "녹차" })).toBeInTheDocument();
  const americano = screen.queryByRole("heading", { name: "아메리카노" });
  expect(americano).not.toBeInTheDocument();
});

test("서버가 500이면 안내와 다시 시도가 나와요", async () => {
  ask.mockResolvedValueOnce(
    Response.json({ detail: "서버 오류" }, { status: 500 }),
  );
  render(<App />);
  const retry = await screen.findByRole("button", { name: "다시 시도" });
  expect(screen.getByText("메뉴를 불러오지 못했어요")).toBeInTheDocument();
  await userEvent.click(retry);
  const tea = await screen.findByRole("heading", { name: "녹차" });
  expect(tea).toBeInTheDocument();
});

test("조건 지우기를 누르면 처음 목록으로 돌아가요", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "녹차" });
  await userEvent.click(screen.getByRole("button", { name: "차" }));
  expect(screen.getByText("1개")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "조건 지우기" }));
  expect(screen.getByText("3개")).toBeInTheDocument();
});
```

모두 일곱 개가 통과해요.

```
 RUN  v5.1.2 /home/me/my-cafe

 ✓ src/components/Cart.test.tsx (2 tests) 138ms
 ✓ src/App.test.tsx (5 tests) 319ms

 Test Files  2 passed (2)
      Tests  7 passed (7)
   Start at  03:18:54
   Duration  1.25s (environment 54%, tests 23%, transform 10%, setup 9%, import 4%)
```

`ask.mockReset()`은 앞 테스트에서 적어 둔 답과 기록을 비워요. `서버 응답 오류: 500`이라는 빨간 글이 같이 나와요. 500을 받았을 때 앱의 `console.error`가 찍은 거예요. 테스트가 통과했으면 괜찮아요.

### 5. 앱을 고장 내 봐요 (25~28쪽)

하나씩 고치고 `npx vitest run`을 돌린 다음 되돌려요. 돌리기 전에 몇 개가 실패할지 먼저 적어 봐요.

| 번호 | 파일 | 이렇게 바꿔요 |
| --- | --- | --- |
| 1 | `App.tsx` | `qty: c.qty + 1`을 `qty: c.qty`로 |
| 2 | `MenuList.tsx` | `reset`에서 `setCategory("전체");` 지우기 |
| 3 | `Cart.tsx` | `total` 줄의 `c.price * c.qty`를 `c.price`로 |
| 4 | `MenuList.tsx` | `if (!res.ok)`를 `if (false)`로 |
| 5 | `MenuList.tsx` | `/api/menus.json`을 `/api/menu.json`으로 |
| 6 | `MenuCard.tsx` | 담기 버튼 `className` 맨 앞에 `hidden ` 넣기 |

1~4번은 하나씩 실패해요. 4번은 `menus.filter is not a function`이라는 오류도 같이 나와요. 500 답을 메뉴로 알고 그리다가 화면이 통째로 멈춘 거예요. `Tests` 줄이 `1 failed | 6 passed`면 맞아요. 5번과 6번은 일곱 개가 모두 통과해요. 5번은 서버를 켜고 브라우저로 열면 메뉴가 안 나오고, 6번은 담기 버튼이 안 보여요. 그래도 테스트는 몰라요. 이런 고장은 Next.js 21강에서 진짜 브라우저로 잡아요.

다 했으면 여섯 곳을 모두 되돌렸는지 확인해요.

```bash
npx vitest run
```

### 6. 켜 두고 써요 (30쪽)

```bash
npm test
```

그대로 두고 `Cart.tsx`를 고쳐 저장해 봐요. 이어진 테스트만 바로 다시 돌아요. `q`를 누르면 꺼져요.

조건 지우기 테스트는 분류만 봐요. 검색어와 품절도 같은 모양으로 확인하게 더해 봐요. 녹을 적고 품절 빼기를 켠 다음 조건 지우기를 누르면 3개로 돌아와야 해요.

하나 더 써 보고 싶으면 "비우기를 누르면 아직 담은 메뉴가 없어요가 나와요"라는 테스트를 `App.test.tsx`에 써 봐요. 아메리카노를 하나 담고, 비우기를 누르고, 글을 확인하면 돼요. 다 쓰면 `handleClear`를 고장 내서 실패하는지도 봐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm test` | 켜 두고, 파일을 저장할 때마다 이어진 테스트를 다시 돌려요 |
| `npx vitest run` | 전부 한 번 돌리고 끝나요 |
| `npx vitest run src/components/Cart.test.tsx` | 그 파일만 돌려요 |
| `render(<App />)` | 가짜 화면에 컴포넌트를 그려요 |
| `screen.getByRole("button", { name: "담기" })` | 역할과 글자로 찾아요 |
| `await userEvent.click(버튼)` | 사람처럼 눌러요 |
| `await userEvent.type(칸, "녹")` | 글자를 하나씩 쳐요 |
| `expect(찾은 것).toBeInTheDocument()` | 화면에 있는지 확인해요 |
| `vi.fn()` | 무엇을 받고 불렸는지 적어 두는 가짜 함수를 만들어요 |
| `vi.stubGlobal("fetch", ask)` | `fetch`를 가짜로 바꿔 끼워요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ReferenceError: document is not defined` | 가짜 화면이 안 켜졌어요 | `vite.config.ts`의 `test` 칸에 `environment: "jsdom"`을 적어요. 아래에 `reading 'clear'` 오류가 하나 더 나와도 원인은 같아요 |
| `Error: Invalid Chai property: toBeInTheDocument` | `setup.ts`를 안 읽었어요 | `setupFiles: "./src/setup.ts"`와 파일 자리를 봐요 |
| `Unable to find role="heading" and name "녹차"` | 아직 안 떴거나 글자가 달라요 | `await findByRole`로 기다리고, 출력에 붙은 화면 내용에서 글자를 확인해요 |
| `Found multiple elements with the role "heading" and name "녹차"` | 앞 테스트의 화면이 남았거나 진짜로 여러 개예요 | `setup.ts`의 `cleanup()`을 보고, 여러 개가 맞으면 `getAllByRole`을 써요 |
| `Failed to parse URL from /api/menus.json` | `fetch`를 가짜로 안 바꿨어요 | `beforeEach`에 `vi.stubGlobal("fetch", ask)`를 넣어요 |
| 하나만 돌리면 통과, 전부 돌리면 실패 | 앞 테스트가 저장한 장바구니가 남았어요 | `afterEach`에서 `localStorage.clear()`를 불러요 |
| 앱을 고장 내도 통과 | `findBy` 앞에 `await`가 없어요 | `await`를 붙이고, 다시 고장 내서 실패하는지 봐요 |
| `test`에 빨간 줄 (`vite.config.ts`) | `defineConfig`를 `vite`에서 가져왔어요 | `vitest/config`에서 가져와요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/             이 챕터를 시작할 때의 my-cafe 파일 (14강을 끝낸 모양)
project/           테스트를 다 쓴 파일 (vite.config.ts, src/setup.ts, 테스트 두 개)
slides/            한 장에 한 파일, deck.json은 순서와 파트
tools/
  demo.py          고장과 설정 빠뜨리기 21가지를 my-cafe 복사본에서 돌려 tools/out/*.txt에 저장해요
  shots.js         Vite와 Chromium으로 화면을 찍어 tools/out/*.png에 저장해요
  base.py          TSX 색, 화면 캡처, 옆 설명 (223~225강도 같이 써요)
  gen.py           장 생성
  practice.py      practice.json 생성
```

- 출력은 2026-12-30에 Node.js 26.14.0, Vitest 5.1.2, @testing-library/react 16.3.3, user-event 14.6.15, jest-dom 8.0.0, jsdom 31.3.0, React 19.3.1, Vite 8.4로 리눅스에서 돌린 결과예요. 걸린 시간은 컴퓨터마다 달라요. Windows와 Mac에서는 돌려 보지 않았어요.
- Vitest는 AI 에이전트가 돌린다고 판단하면 통과한 줄을 줄여서 보여 줘요. `demo.py`는 그 환경 변수를 빼고 돌려요.
- 32가지는 검색어를 비움과 적음 두 가지로 쳐서 센 값이에요.
- `watch.txt`와 `install.txt`는 터미널에서 직접 켜고 옮긴 출력이에요.

```bash
APP=~/my-cafe python3 tools/demo.py
APP=~/my-cafe node tools/shots.js
python3 tools/gen.py slides
python3 tools/practice.py
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides react-testing-slides.html
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 14강 · 로딩과 오류 상태 처리](../93-react-loading-error) · [커리큘럼](../README.md) · [다음: Next.js 1강 · Next.js 소개 →](../94-why-nextjs)

<!-- /curriculum:nav -->
