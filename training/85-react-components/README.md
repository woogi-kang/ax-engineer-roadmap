# React 6강 · 컴포넌트 만들기

> 5강에서 Tailwind로 꾸민 메뉴판은 제목과 카드 세 장이 `App.tsx` 한 파일에 다 들어 있어요. 카드마다 담기 버튼을 붙이면 같은 코드가 세 번 생기고, 버튼 모양을 바꾸다 한 곳을 빠뜨리기 쉬워요. 이번에는 화면을 이름 붙은 조각(컴포넌트)으로 나눠 `components` 폴더의 파일에 담고, `export default`로 내보내 `import`로 다시 모아요. 실습은 2강에서 만든 `~/my-cafe` 프로젝트를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/85-react-components/react-components-slides.html) · [PDF 받기](https://axroadmap.com/decks/85-react-components/react-components-slides.pdf) | [React 5강 · Tailwind CSS로 스타일링](../84-tailwind-css) | [React 7강 · props로 데이터 전달하기](../86-react-props) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 코드를 여러 군데 복사하면 무엇이 불편한지 말할 수 있어요.
- 화면 조각을 돌려주는 함수(컴포넌트)를 만들고 `<OrderButton />`처럼 태그로 부를 수 있어요.
- 컴포넌트 이름을 대문자로 시작해야 하는 까닭을 알아요. 소문자는 HTML 태그로 읽혀요.
- `src/components`에 컴포넌트 파일을 만들고 `export default`로 내보내 `import`로 가져올 수 있어요.
- `import` 경로를 import를 적은 파일의 폴더에서 출발해 적을 수 있어요.
- `export default`와 이름 붙여 내보내기(`export function`)의 차이, 가져올 때 중괄호를 쓰는지를 구별해요.
- "두 번 이상 쓰거나, 이름 붙일 만한 덩어리면 나눠요"라는 기준으로 너무 크게(안 나눔)와 너무 잘게를 피할 수 있어요.
- `Failed to resolve import`, `does not provide an export named`, `Adjacent JSX elements must be wrapped` 같은 오류를 읽고 고칠 수 있어요.

## 시작하기 전에

- 2강에서 만든 `~/my-cafe`(Vite, React, TypeScript)와 5강의 Tailwind 설정을 그대로 써요. VS Code에서 `my-cafe` 폴더를 열고 터미널에서 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 브라우저로 봐요.
- 5강의 마지막 `App.tsx`(제목과 메뉴 카드 세 장)에서 출발해요. 이 챕터는 머리말에 영업시간 한 줄과 아래 가게 정보(꼬리말)를 더해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- 파일은 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 자바스크립트 4강의 함수와 `return`, HTML과 CSS 3강의 상대 경로(`./`), 파이썬 프로그래밍 17강의 파이썬 모듈과 `import`를 이어서 생각해요.
- 담기 버튼은 아직 눌러도 아무 일이 없어요. 누르면 일하게 만드는 이벤트와 state, 컴포넌트에 값을 넘기는 props는 다음 챕터에서 배워요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 나누나요 | 3~7 | 담기 버튼을 세 번 복사한 코드, 한 곳을 빠뜨린 버튼, 화면을 이름 붙은 조각으로 보는 큰 그림, 가장 작은 컴포넌트, 한 곳만 고쳐 세 버튼이 바뀌는 장면 |
| 2 · 파일로 떼어 내기 | 8~13 | `components` 폴더와 `OrderButton.tsx`, `export default`, `import`와 경로, Header MenuList Footer 떼어 내기, `export default`를 함수 앞에 붙이기, 같은 폴더에서 가져오기 |
| 3 · 두 가지 내보내기 | 14~16 | 이름 붙여 내보내기와 중괄호, 두 방법 비교표, 파이썬 프로그래밍 17강, 자바스크립트 4강, HTML과 CSS 6강, 자바스크립트 8강과 나란히 보기 |
| 4 · 얼마나 나눌까요 | 17~20 | 하나도 안 나눈 38줄 `App.tsx`, 파일 13개로 너무 잘게 나눈 경우, 알맞게 나눈 5개, 나눌지 묻는 두 질문 |
| 5 · 오류와 함정 | 21~27 | 틀린 파일 이름, 잘못 출발한 경로, 빠진 `export default`, 중괄호 짝, 소문자 이름, 바깥 태그 둘, 빠진 `return` |
| 6 · 실제 상황 | 28~30 | 오늘의 추천 띠 끼워 넣기, 디저트 목록에서 담기 버튼 같이 쓰기, 버튼 모양을 파일 하나만 고쳐 바꾸기 |
| 정리 | 31~33 | 막힐 때, 언제 무엇을 쓰는지와 다음에 배울 props, 한 장 요약 |

## 핵심 개념

```
App.tsx              전체를 모아요
├─ <Header />        머리말        components/Header.tsx
├─ <MenuList />      메뉴 목록     components/MenuList.tsx
│   └─ <OrderButton />  ×3        components/OrderButton.tsx
└─ <Footer />        꼬리말        components/Footer.tsx
```

- 컴포넌트는 화면 조각(JSX)을 돌려주는 함수예요. 부를 때는 `OrderButton()`이 아니라 `<OrderButton />`처럼 태그로 적어요.
- 이름은 대문자로 시작해요. `<button>`처럼 소문자로 시작하면 React가 HTML 태그로 알아들어요.
- 컴포넌트 하나를 파일 하나에 두고, 파일 이름은 컴포넌트 이름과 같게 적어요(`OrderButton.tsx`).
- 다른 파일이 쓰게 하려면 `export default 이름;`으로 내보내고, 쓰는 쪽에서 `import 이름 from "경로";`로 가져와요. 경로는 import를 적은 파일이 있는 폴더에서 출발하고, 끝의 `.tsx`는 빼도 돼요. `export default`로 내보낸 것은 가져오는 쪽에서 이름을 마음대로 정할 수 있지만, 헷갈리지 않게 파일 이름과 같게 맞춰요.
- `export function Footer()`처럼 이름 붙여 내보내면 `import { Footer } from ...`처럼 중괄호로 가져와요. 이 수업은 `export default`로 맞춰 써요.
- `return` 안에는 바깥 태그가 하나만 있어야 해요. 감쌀 태그가 마땅치 않으면 빈 태그 `<> </>`(Fragment)로 감싸요.
- 나누는 기준은 두 가지예요. 두 번 이상 쓰는 조각(`OrderButton`)이거나, 한 번만 써도 이름만 보고 화면 어디인지 알 만한 덩어리(`Header`, `MenuList`, `Footer`)면 나눠요. 담기 두 글자, 주소 한 줄처럼 따로 부를 이름이 애매한 조각은 그대로 둬요.

## 실습

### 1. 개발 서버 켜기

```bash
cd ~/my-cafe
npm run dev
```

```
> my-cafe@0.0.0 dev
> vite

  VITE v8.4.1  ready in 539 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

`ready in` 뒤의 숫자는 컴퓨터마다 달라요. 서버를 켜 둔 채로 파일을 저장하면 브라우저가 바로 바뀌어요.

### 2. 담기 버튼을 컴포넌트로 만들기

`src/App.tsx`의 `App` 함수 위에 `OrderButton` 함수를 적고, 카드 세 장에 `<OrderButton />`을 한 줄씩 넣어요.

```tsx
function OrderButton() {
  return (
    <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">
      담기
    </button>
  );
}
```

버튼 모양을 바꿀 때는 이 함수의 `className` 한 줄만 고쳐요. 세 버튼이 같이 바뀌어요.

### 3. 파일로 떼어 내기

탐색기에서 `src` 폴더를 오른쪽 클릭(Mac은 control을 누른 채 클릭)하고 New Folder로 `components`를 만들어요. 그 안에 New File로 `OrderButton.tsx`, `Header.tsx`, `MenuList.tsx`, `Footer.tsx`를 만들어요.

`src/components/OrderButton.tsx`

```tsx
function OrderButton() {
  return (
    <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">
      담기
    </button>
  );
}

export default OrderButton;
```

`src/components/Header.tsx`

```tsx
export default function Header() {
  return (
    <header>
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 카페 메뉴
      </h1>
      <p className="mt-2 text-center text-amber-700">
        매일 9시부터 21시까지 열어요
      </p>
    </header>
  );
}
```

`src/components/MenuList.tsx`(같은 폴더의 `OrderButton`을 가져와요)

```tsx
import OrderButton from "./OrderButton";

function MenuList() {
  return (
    <section>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg text-amber-700">4500원</p>
        <OrderButton />
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">라떼</h2>
        <p className="mt-2 text-lg text-amber-700">5000원</p>
        <OrderButton />
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">모카</h2>
        <p className="mt-2 text-lg text-amber-700">5500원</p>
        <OrderButton />
      </div>
    </section>
  );
}

export default MenuList;
```

`src/components/Footer.tsx`

```tsx
function Footer() {
  return (
    <footer className="mt-10 text-center text-sm text-amber-700">
      우리구 커피로 1 · 전화 02-123-4567
    </footer>
  );
}

export default Footer;
```

### 4. App.tsx에서 모으기

`src/App.tsx`를 아래처럼 바꿔요. 15줄로 화면 순서가 한눈에 보여요.

```tsx
import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";

function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header />
      <MenuList />
      <Footer />
    </main>
  );
}

export default App;
```

저장하면 카드와 버튼은 그대로고, 머리말의 영업시간과 맨 아래 꼬리말만 새로 생겨요. 코드는 파일 다섯 개로 나뉘었어요.

### 5. 이름 붙여 내보내기 맛보기

`Footer.tsx`를 `export function Footer() { ... }`로 바꾸고 맨 아래 `export default Footer;`를 지우면, `App.tsx`에서는 중괄호로 가져와야 해요.

```tsx
import { Footer } from "./components/Footer";
```

확인했으면 이 수업 방식(`export default`)으로 되돌려 둬요.

### 6. 더 해 보기: 추천 띠와 디저트 목록

28~30쪽에 나오는 화면이에요. `src/components`에 파일 두 개를 만들고 `App.tsx`에 끼워 넣어요.

<details>
<summary>전체 코드 보기</summary>

`src/components/TodayBanner.tsx`

```tsx
function TodayBanner() {
  return (
    <p className="mx-auto mt-6 max-w-sm rounded-xl bg-amber-900 p-4 text-center font-bold text-white">
      오늘의 추천: 바닐라 라떼 10% 할인
    </p>
  );
}

export default TodayBanner;
```

`src/components/DessertList.tsx`(`OrderButton`을 그대로 가져다 써요)

```tsx
import OrderButton from "./OrderButton";

function DessertList() {
  return (
    <section>
      <h2 className="mt-10 text-center text-2xl font-bold text-amber-900">
        디저트
      </h2>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">치즈케이크</h2>
        <p className="mt-2 text-lg text-amber-700">6000원</p>
        <OrderButton />
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">쿠키</h2>
        <p className="mt-2 text-lg text-amber-700">3000원</p>
        <OrderButton />
      </div>
    </section>
  );
}

export default DessertList;
```

`src/App.tsx`

```tsx
import Header from "./components/Header";
import TodayBanner from "./components/TodayBanner";
import MenuList from "./components/MenuList";
import DessertList from "./components/DessertList";
import Footer from "./components/Footer";

function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header />
      <TodayBanner />
      <MenuList />
      <DessertList />
      <Footer />
    </main>
  );
}

export default App;
```

</details>

저장하면 머리말 아래에 추천 띠가, 메뉴 아래에 치즈케이크와 쿠키가 나와요. 이제 `OrderButton.tsx`의 글자를 `담기 +`로 바꿔 보세요. 버튼 다섯 개가 함께 바뀌어요.

7강은 4번까지 한 모양에서 시작해요. 해 봤으면 `App.tsx`를 4번 코드로, 버튼 글자를 `담기`로 되돌려 둬요. 새로 만든 파일 두 개는 남겨 둬도 화면에 나오지 않아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜고 `http://localhost:5173`에서 화면을 봐요 |
| `function OrderButton() { return (...); }` | 화면 조각을 돌려주는 컴포넌트를 만들어요 |
| `<OrderButton />` | 컴포넌트를 태그처럼 놓아요 |
| `export default OrderButton;` | 파일의 대표 컴포넌트를 내보내요 |
| `export default function Header() { }` | 만들면서 바로 내보내요 |
| `import OrderButton from "./OrderButton";` | 다른 파일의 컴포넌트를 가져와요 |
| `export function Footer() { }` | 이름을 붙여 내보내요 |
| `import { Footer } from "./components/Footer";` | 이름 붙여 내보낸 것을 중괄호로 가져와요 |
| `<> </>` | 바깥 태그 없이 여러 태그를 하나로 묶어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Failed to resolve import "./components/Heder" from "src/App.tsx". Does the file exist?` | 경로나 파일 이름이 틀렸어요 | 파일 이름을 대소문자까지 똑같이 적어요 |
| `Failed to resolve import "./components/OrderButton" from "src/components/MenuList.tsx"` | `components` 안에서 또 `components`를 찾았어요 | 같은 폴더면 `"./OrderButton"`이에요 |
| 저장했는데 화면이 그대로고 Console에 `Failed to reload /src/...`가 떠요 | 고친 파일을 읽지 못해 고치기 전 화면이 남아 있어요. 주로 아래 두 줄이 원인이에요 | 새로고침하면 화면이 하얘지고 진짜 오류가 나와요. 그 메시지를 아래에서 찾아요 |
| `does not provide an export named 'default'`(Console, 새로고침하면 화면이 하얘요) | `export default`를 빠뜨렸거나, 이름 붙여 내보낸 것을 중괄호 없이 가져왔어요 | 맨 아래 `export default 이름;`을 적거나 `import { 이름 }`으로 가져와요 |
| `does not provide an export named 'Header'` | `export default`로 내보낸 것을 중괄호로 가져왔어요 | `import Header from ...`처럼 중괄호를 빼요 |
| `OrderButton is not defined`(Console, 화면이 하얘요) | `<OrderButton />`만 적고 `import` 줄을 빠뜨렸어요 | 파일 맨 위에 `import OrderButton from "./OrderButton";`을 적어요 |
| `<orderButton /> is using incorrect casing. Use PascalCase for React components` | 컴포넌트 이름이 소문자로 시작해요 | 함수 이름과 태그를 대문자로 시작하게 고쳐요 |
| `Adjacent JSX elements must be wrapped in an enclosing tag` | `return` 안에 바깥 태그가 둘이에요 | `<header>`나 빈 태그 `<> </>`로 감싸요 |
| 오류 없이 한 조각만 안 보여요 | 컴포넌트에서 `return`을 빠뜨렸어요 | VS Code가 `<Header />` 아래에 긋는 빨간 밑줄(`cannot be used as a JSX component`)을 보고 `return (...)`을 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         단계마다 my-cafe의 src 파일을 만들어요 (tools/pages/)
  demo.js          단계마다 Prettier, tsc, Vite 개발 서버, Chromium을 실제로 돌려 결과를 tools/out/에 저장해요
  base.py          편집기, 탐색기, 브라우저, Console, Vite 오류 화면 그림
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
react-components-slides.html   배포용 HTML
react-components-slides.pdf    슬라이드 PDF
start/                         실습을 시작할 때의 my-cafe 파일 (5강 끝)
```

- 화면 캡처, Console, Vite 빨간 화면, VS Code 빨간 밑줄 메시지는 모두 `demo.js`가 실제로 실행한 값이에요. Node.js v22.23.5, create-vite 9.4.0(Vite 8.4.1), React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, Chromium 158을 썼어요. 23쪽의 `Failed to reload` 줄만 Vite 8.4.5에서 개발 서버를 켜 둔 채 저장해 얻은 메시지예요.
- 프로젝트는 `/Users/haneul/my-cafe`에 두고 실행해서 오류 메시지의 경로가 수강생 화면과 비슷하게 나와요. VS Code 창과 탐색기 모양은 그림으로 그렸어요.
- props, state, 이벤트는 아직 배우지 않아서 넣지 않았어요. 그래서 메뉴 카드는 컴포넌트로 만들지 않고, 세 번 쓰는 조각은 모양이 같은 담기 버튼으로 골랐어요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides react-components-slides.html
node ../tools/export.js slides react-components-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 5강 · Tailwind CSS로 스타일링](../84-tailwind-css) · [커리큘럼](../README.md) · [다음: React 7강 · props로 데이터 전달하기 →](../86-react-props)

<!-- /curriculum:nav -->
