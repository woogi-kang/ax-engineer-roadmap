# React 5강 · Tailwind CSS로 스타일링

> HTML과 CSS 7강, 8강에서는 `style.css`에 규칙을 적고 HTML에 class 이름을 붙였어요. 이번에는 2강에서 만든 `~/my-cafe` 프로젝트에 Tailwind CSS를 넣고, 이미 만들어 둔 클래스 이름(`p-6`, `rounded-2xl`, `text-amber-900`)을 `className`에 붙여서 모양을 내요. 이름은 외우지 않고 공식 문서, 치트시트, Tailwind Play에서 찾아 써요. 마지막에는 `App.tsx` 한 파일 안에서 우리 카페 메뉴 카드 세 장을 꾸며요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/84-tailwind-css/tailwind-css-slides.html) · [PDF 받기](https://axroadmap.com/decks/84-tailwind-css/tailwind-css-slides.pdf) | [React 4강 · TypeScript 기초](../83-ts-basics) | [React 6강 · 컴포넌트 만들기](../85-react-components) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 카드를 CSS 파일로 꾸밀 때와 Tailwind로 꾸밀 때 무엇이 다른지 말할 수 있어요.
- `npm install tailwindcss @tailwindcss/vite`, `vite.config.ts`의 `tailwindcss()`, `index.css`의 `@import "tailwindcss";` 세 가지로 Tailwind를 넣을 수 있어요.
- Tailwind를 넣으면 `h1`, `p`, `ul`의 기본 모양이 사라진다는 것을 알고, 모양을 클래스로 붙일 수 있어요.
- `p-6`, `mt-2`, `text-amber-900`, `rounded-2xl`을 "무엇"과 "얼마"로 나눠 읽고, 여백 한 칸이 4px라는 것을 써먹을 수 있어요.
- 여백, 너비와 가운데 놓기, 색, 글자 크기와 굵기, 테두리와 둥근 모서리와 그림자, `hover:`를 붙일 수 있어요.
- 모르는 이름은 하고 싶은 일을 CSS 속성 이름으로 바꿔 공식 문서에서 찾고, Tailwind Play에서 조합해 본 뒤 `className`으로 옮길 수 있어요.
- `class`로 적은 실수, 빠진 `@import`나 플러그인, 철자 틀린 이름, 같은 속성 이름 두 개, 변수로 조각낸 이름을 알아보고 고칠 수 있어요.

## 시작하기 전에

- 2강에서 만든 `~/my-cafe` 프로젝트(Vite, React, TypeScript)를 그대로 써요. VS Code로 폴더를 열고 터미널에서 `npm run dev`로 개발 서버를 켜요.
- 3강에서 본 `vite.config.ts`, `src/index.css`, `src/App.tsx`를 고쳐요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 없으면 [2강 실습 1~2번](../81-vite-react)으로 먼저 만들어요.
- HTML과 CSS 7강의 CSS 속성(`color`, `font-size`, `font-weight`, `background-color`, `text-decoration`)과 HTML과 CSS 8강의 박스 모델(`padding`, `margin`, `border`, `border-radius`, `max-width`, `margin: 0 auto`)을 알면 이름이 훨씬 빨리 읽혀요.
- 문서와 Play를 열 브라우저가 있으면 돼요. 공식 문서 https://tailwindcss.com/docs, 치트시트 https://www.creative-tim.com/twcomponents/cheatsheet/, Tailwind Play https://play.tailwindcss.com/
- 치트시트는 다른 회사가 만든 목록이라 유료 상품 안내가 먼저 보이고, `bg-gradient-to-`처럼 v4에서 바뀐 옛 이름도 남아 있어요(2026-12-23 확인). 훑어보는 데 쓰고, 쓸 이름은 공식 문서에서 한 번 더 확인해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 쓰고 어떻게 넣나 | 3~10 | CSS 파일로 꾸민 카드(이름 다섯 개, 파일 두 개), 같은 카드를 Tailwind로, 큰 그림과 빌드한 CSS, 설치, `vite.config.ts`, `index.css`, 가장 짧은 예제, 사라지는 기본 모양 |
| 2 · 클래스 이름 읽기 | 11~17 | 무엇과 얼마, 여백(`p` `m`, 한 칸 4px), `max-w-sm`과 `mx-auto`, 색과 진하기, 글자 크기와 굵기, 테두리와 모서리와 그림자, `hover:` |
| 3 · 찾아 쓰는 습관 | 18~20 | 공식 문서, 치트시트, Tailwind Play, 문서에서 찾는 네 단계, Play에서 옮길 때 `class`를 `className`으로 |
| 4 · CSS 파일과 비교 | 21~22 | `.card` 규칙과 클래스 이름 짝 맞추기, 어느 쪽이 편한지 |
| 5 · 자주 하는 실수 | 23~27 | `class`로 적기, 빠진 `@import`와 플러그인, 철자 틀린 이름, 같은 속성 이름 두 개, 변수로 조각낸 이름 |
| 6 · 메뉴 카드 완성하기 | 28~30 | 클래스를 하나씩 더해 카드 만들기, 품절 카드, 세 장짜리 메뉴판 |
| 정리 | 31~32 | 하고 싶은 일과 이름과 찾을 낱말, 한 장 치트시트 |

## 핵심 개념

```
App.tsx                Tailwind (Vite 플러그인)          CSS 파일              브라우저
className="p-6"   →    파일 글자를 훑어 이름을 찾아요   →   .p-6 {             →   규칙대로
                                                            padding: 24px; }       화면을 그려요
```

- Tailwind는 클래스 이름마다 CSS 규칙 하나를 미리 정해 둔 도구예요. `p-6`은 `padding: 24px`, `text-amber-900`은 진한 호박색 글자예요. 이름을 새로 짓지 않고 `App.css`도 만들지 않아요.
- 저장하면 Vite 안의 Tailwind 플러그인이 파일에 적힌 이름을 찾아 그 규칙만 CSS로 만들어요. 완성한 메뉴판을 빌드해 보니 `.p-6`은 있고 아무 데도 안 쓴 `.p-7`은 없었어요(CSS 파일 9.5 kB).
- 이름은 "무엇-얼마"예요. 여백 숫자는 한 칸이 4px라서 `p-6`은 24px, `mt-2`는 8px이에요. 앞의 `bg-` `text-` `border-`는 어디에 칠할지, 뒤의 `50`~`950`은 진하기예요.
- React의 JSX에서는 HTML의 `class` 대신 `className`이라고 적어요. `class`는 JS가 이미 다른 뜻으로 쓰는 낱말이에요.
- 이름은 외우지 않아요. 하고 싶은 일을 CSS 말(굵게는 `font-weight`)로 바꿔 공식 문서에서 찾고, Play에서 조합해 보고, `className`에 붙여요.

| 하고 싶은 일 | 오늘 쓴 이름 | 문서에서 찾을 낱말 |
| --- | --- | --- |
| 안쪽·바깥 여백 | `p-6` `px-10` `mt-2` `mx-auto` | padding, margin |
| 너비 | `max-w-sm` | max-width |
| 글자 | `text-3xl` `font-bold` `text-center` | font-size, font-weight, text-align |
| 색 | `text-amber-900` `bg-white` `border-amber-200` | color, background-color |
| 상자 | `border` `rounded-2xl` `shadow-md` | border, border-radius, box-shadow |
| 마우스 올렸을 때 | `hover:bg-amber-100` | hover |
| 품절 표시 | `line-through` `rounded-full` | text-decoration-line |

## 실습

### 1. Tailwind 넣기

2강에서 만든 `my-cafe` 폴더의 터미널에서 쳐요. 개발 서버가 켜져 있으면 `Ctrl+C`로 끄고 쳐요.

```bash
npm install tailwindcss @tailwindcss/vite
```

```
added 19 packages, and audited 54 packages in 3s

12 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
```

`vite.config.ts`에 두 줄을 더해요. 저장하면 Prettier가 큰따옴표와 `;`로 맞춰요.

```ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
});
```

`src/index.css`는 템플릿 내용 111줄을 모두 지우고 한 줄만 남겨요.

```css
@import "tailwindcss";
```

`src/App.tsx` 맨 위의 `import "./App.css";`를 지우고 아래처럼 바꿔요.

```tsx
function App() {
  return <h1 className="text-3xl font-bold text-amber-900">우리 카페</h1>;
}

export default App;
```

```bash
npm run dev
```

```
> my-cafe@0.0.0 dev
> vite


  VITE v8.4.1  ready in 237 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

`http://localhost:5173/`을 열면 진한 갈색의 굵은 30px 글자로 "우리 카페"가 보여요. 서버를 켜 둔 채 이름을 바꾸고 저장하면 화면이 바로 바뀌어요.

### 2. 메뉴 카드 한 장

이름을 하나씩 더하고 저장해서 화면을 보며 만들어요. `min-h-screen`은 높이를 적어도 화면만큼으로 잡아요. 카드가 한 장뿐이어도 바탕색이 화면 아래까지 차요. 다 만든 모양이에요.

```tsx
function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg text-amber-700">4500원</p>
      </div>
    </main>
  );
}

export default App;
```

가격을 굵게 하고 싶은데 이름이 기억나지 않으면 공식 문서 검색창에 `font-weight`를 쳐요. 표에서 `font-bold`(700)를 골라 가격 `p`의 `className`에 붙여요. 굵어지는 것을 봤으면 다시 지워요. 아래 완성 코드에는 없어요.

### 3. 메뉴판 완성

`h1` 제목(`text-center text-4xl font-bold text-amber-900`) 아래에 위 카드를 세 번 복사하고 메뉴 이름과 가격만 아메리카노 4500원, 라떼 5000원, 모카 5500원으로 바꿔요. 긴 `className`이 세 번 반복되는 것을 확인해 두세요. 6강에서 버튼과 구역을 컴포넌트로 나누고, 7강에서 카드까지 나눠요.

<details>
<summary>완성한 App.tsx</summary>

```tsx
function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 카페 메뉴
      </h1>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">아메리카노</h2>
        <p className="mt-2 text-lg text-amber-700">4500원</p>
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">라떼</h2>
        <p className="mt-2 text-lg text-amber-700">5000원</p>
      </div>
      <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
        <h2 className="text-2xl font-bold text-amber-900">모카</h2>
        <p className="mt-2 text-lg text-amber-700">5500원</p>
      </div>
    </main>
  );
}

export default App;
```

</details>

### 4. 품절 카드로 바꿔 보고 되돌리기

모카가 품절이라면 어떻게 보여 줄까요? 모카 카드만 고쳐요.

1. 카드 `div`에서 `border-amber-200`, `bg-white`, `shadow-md`, `hover:bg-amber-100`을 지우고 `border-gray-200`과 `bg-gray-100`을 적어요. 지우지 않고 더하기만 하면 `bg-white`가 이겨서 흰 카드 그대로예요. 26쪽에서 본 실수예요.
2. 메뉴 이름 위에 빨간 품절 표시 `span`을 넣고, 이름과 떨어지게 `h2`에 `mt-3`을 붙여요.
3. 메뉴 이름과 가격의 `amber` 색을 `text-gray-400`으로 바꾸고, 이름에 `line-through`를 붙여요.

```tsx
<div className="mx-auto mt-6 max-w-sm rounded-2xl border border-gray-200 bg-gray-100 p-6">
  <span className="rounded-full bg-red-600 px-3 py-1 text-sm font-bold text-white">
    품절
  </span>
  <h2 className="mt-3 text-2xl font-bold text-gray-400 line-through">
    모카
  </h2>
  <p className="mt-2 text-lg text-gray-400">5500원</p>
</div>
```

화면을 확인했으면 `Ctrl+Z`(Mac `Cmd+Z`)로 판매 중인 모카 카드로 되돌리고 저장해요. 6강은 품절이 아닌 카드 세 장에서 시작해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install tailwindcss @tailwindcss/vite` | Tailwind 본체와 Vite 플러그인을 설치해요 |
| `npm run dev` | 개발 서버를 켜요(`http://localhost:5173/`) |
| `import tailwindcss from "@tailwindcss/vite";` | `vite.config.ts`에서 플러그인을 불러와요 |
| `plugins: [react(), tailwindcss()]` | Vite에 Tailwind 플러그인을 끼워요 |
| `@import "tailwindcss";` | `index.css`에서 Tailwind 규칙을 모두 불러와요 |
| `className="p-6"` | JSX 태그에 클래스 이름을 붙여요 |
| `hover:bg-amber-100` | 마우스를 올렸을 때만 적용해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| Console의 `Invalid DOM property `class`. Did you mean `className`?` | HTML이나 Play에서 복사한 `class`를 그대로 적었어요. 화면은 나와요 | `class`를 `className`으로 바꿔요 |
| `error TS2322: ... Property 'class' does not exist on type ... Did you mean 'className'?` | 위와 같아요. 타입스크립트 검사(`npx tsc -b`)가 알려 줘요 | `className`으로 바꿔요 |
| 메시지 없음, `h1`이 32px 검정 글자 | `index.css`에 `@import "tailwindcss";`가 없어요 | 한 줄을 넣고 저장해요 |
| 메시지 없음, 모든 글자가 16px 검정 | `vite.config.ts`의 `plugins`에 `tailwindcss()`가 없어요 | 플러그인을 넣고 개발 서버를 다시 켜요 |
| 메시지 없음, 모양 하나만 안 나옴 | 이름 철자가 틀렸어요(예: `text-ambr-900`) | 공식 문서의 이름과 한 글자씩 맞춰 봐요 |
| 메시지 없음, 뒤에 적은 값이 안 이김 | `p-10 p-2`처럼 같은 속성 이름을 둘 붙였어요. 둘 다 40px이 돼요 | 같은 속성 이름은 하나만 남겨요 |
| 메시지 없음, 색이 안 나옴 | `bg-${color}-500`처럼 이름을 변수로 조각내 만들었어요 | `"bg-red-500"`처럼 이름을 통째로 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json                 슬라이드 순서와 파트 구분
  *.html                    한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py                    상수와 그리기 도구, slides.py와 tail.py를 실행
  base.py                   편집기, 글자 칠하기 같은 공용 조각(자바스크립트 8강에서 가져옴)
  slides.py                 장마다 내용
  tail.py                   목차와 deck.json
  scenes.js                 장마다 쓰는 App.tsx, index.css, vite.config.ts
  demo.js                   ~/my-cafe를 실제로 만들고 장면마다 캡처
  out/res.json              터미널 출력, Prettier로 정리한 파일, 브라우저에서 잰 값
  out/shots/                실제 Chromium 캡처
tailwind-css-slides.html    배포용 HTML
tailwind-css-slides.pdf     슬라이드 PDF
```

- `tools/demo.js`는 `/Users/haneul/my-cafe`에 `npm create vite@latest my-cafe -- --template react-ts`(create-vite 9.4.0)로 프로젝트를 만들고 `npm install`, `npm install tailwindcss @tailwindcss/vite`(Tailwind CSS 4.3.5)를 실행해요. 장면마다 파일을 쓰고 Prettier 3.8.1로 정리한 뒤, `npm run dev`(Vite 8.4.1)로 띄운 페이지를 Playwright Chromium(폭 480px, 2배)으로 찍고 `getComputedStyle` 값을 남겨요. `class` 장면은 `npx tsc -b` 출력도 남기고, 마지막에 `npm run build`로 만든 CSS 파일에 어떤 클래스가 들어갔는지 확인해요. Node.js는 v22.23.5예요.
- 공식 문서, 치트시트, Tailwind Play 화면은 이 환경에서 찍을 수 없어서 간단히 그린 그림이에요. 노트에 밝혀 뒀어요.
- 수업 프로젝트 이름은 교안에서 `my-cafe`로 적어요.

공용 도구(`check.js`, `boxcheck.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 있어요. 명령은 이 폴더에서 쳐요.

```bash
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides tailwind-css-slides.html
node ../tools/export.js slides tailwind-css-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 4강 · TypeScript 기초](../83-ts-basics) · [커리큘럼](../README.md) · [다음: React 6강 · 컴포넌트 만들기 →](../85-react-components)

<!-- /curriculum:nav -->
