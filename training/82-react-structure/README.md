# React 3강 · 프로젝트 구조 이해하기

> 2강에서 `npm create vite@latest`로 만든 `~/my-cafe`의 파일을 하나씩 열어 읽어요. `index.html`은 거의 비어 있는데 화면이 어디서 오는지, `index.html`에서 `main.tsx`를 거쳐 `App.tsx`까지 화면이 만들어지는 길을 따라가요. 자바스크립트 8강의 `querySelector`와 `append`, HTML과 CSS 7강의 CSS, 1강의 `package.json`을 이어서 비교해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/82-react-structure/react-structure-slides.html) · [PDF 받기](https://axroadmap.com/decks/82-react-structure/react-structure-slides.pdf) | [React 2강 · Vite로 프로젝트 만들기](../81-vite-react) | [React 4강 · TypeScript 기초](../83-ts-basics) |

<!-- /curriculum:top -->

## 학습 목표

- `my-cafe` 폴더에서 고치는 곳(`src`, `index.html`)과 그대로 두는 곳(설정 파일, `node_modules`)을 나눠요.
- `index.html`, `main.tsx`, `App.tsx` 순서로 화면이 만들어지는 길을 설명해요.
- 소스 보기(Ctrl+U)와 개발자 도구 Elements가 왜 다른지 말해요.
- `App.tsx`의 `return` 안이 화면이고, JSX는 `className`, `{ }`, 바깥 태그 하나가 HTML과 다르다는 것을 알아요.
- 그림은 `src/assets`에 두고 `import`하고, 이름 그대로 써야 하는 파일은 `public`에 둬요.
- `npm run dev`와 `npm run build`가 `package.json`의 `scripts`를 실행한다는 것을 알아요.
- 자주 나는 오류 여섯 가지를 메시지로 알아보고 고쳐요.

## 시작하기 전에

- 2강에서 만든 `~/my-cafe` 프로젝트를 써요. 폴더가 없으면 2강 실습 1~2번의 명령으로 새로 만들어요. 이번 실습은 `App.tsx`를 비우고 시작해서 새로 만든 프로젝트로도 똑같이 할 수 있어요.
- HTML과 CSS 1강(HTML 뼈대)과 7강(CSS), 자바스크립트 8강(DOM, `querySelector`, `append`), React 1강(`package.json`과 `npm install`)을 이어서 써요.
- VS Code 터미널은 `my-cafe` 폴더에서 열어요. 프롬프트에 `my-cafe`가 보이는지 먼저 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 화면은 어디서 오나요 | 3~7 | 빈 `index.html`과 꽉 찬 화면, 소스 보기와 Elements, 큰 그림, 폴더 지도, `App.tsx` 다섯 줄로 바꾸기 |
| 2 · index.html → main.tsx → App.tsx | 8~14 | `#root`와 `script`, `createRoot`와 `render`(자바스크립트 8강과 비교), `App` 함수와 JSX, `.tsx`를 JS로 바꾸는 Vite, CSS `import` |
| 3 · 나머지 폴더와 설정 파일 | 15~18 | `src/assets`와 `public`, `package.json`의 `scripts`, 설정 파일 표, `npm run build`와 `dist` |
| 비교 | 19 | 자바스크립트 8강의 `~/js-web`과 3강의 `~/my-cafe` |
| 4 · 오류와 함정 | 20~25 | `#root` 안에 적은 글자, 빠진 `export default`, 두 덩어리 JSX, 바꾼 id, 더블클릭으로 열기, 프로젝트 밖의 `npm run dev` |
| 5 · 실제 상황 | 26~28 | 우리 카페 첫 화면, 탭 이름과 언어, 고칠 파일 고르기(포트 3000) |
| 정리 | 29~30 | 화면이 나오는 길과 한 장 요약 |

## 핵심 개념

```
index.html          빈 자리 <div id="root"></div>와 main.tsx를 부르는 script
   ↓ script
src/main.tsx        #root를 찾아(getElementById) App을 그려 넣어요(render)
   ↓ import
src/App.tsx         return ( ) 안의 JSX가 화면이에요

npm run dev(Vite)   브라우저가 못 읽는 .tsx를 JS로 바꿔서 건네요
```

- 소스 보기는 서버가 보낸 파일 그대로라 `#root`가 비어 있어요. Elements는 JS가 채운 지금의 DOM이라 화면 내용이 다 있어요. 자바스크립트 8강에서 본 차이와 같아요.
- `render`는 자바스크립트 8강의 `querySelector`로 찾고 `append`로 붙이는 일을 한 번에 해요. 태그 하나가 아니라 `App`에 적힌 화면 전체를 그려 넣어요.
- JSX는 HTML과 거의 같아요. `class` 대신 `className`, 중괄호 안은 JS 값, `return` 안은 바깥 태그 하나(`<> </>`)로 감싸요.
- 화면 글자는 `App.tsx`, 탭 이름과 언어는 `index.html`, 페이지 전체에 쓸 모양은 `src/index.css`, App에서 쓸 모양은 `src/App.css`, 도구 설정은 설정 파일에서 고쳐요.
- CSS가 어디까지 적용될지는 파일이 아니라 선택자가 정해요. `App.css`에 `p`를 적으면 App 밖에 있는 `p`까지 페이지의 모든 `p`가 바뀌어요. `.cafe ul`처럼 클래스 이름으로 좁혀 적어요.

| 폴더와 파일 | 하는 일 | 고치나요 |
| --- | --- | --- |
| `index.html` | 첫 페이지, 빈 자리 `#root` | 탭 이름과 `lang`만 |
| `src/` | 우리가 고치는 코드와 그림 | 자주 |
| `public/` | 이름 그대로 쓰는 파일(`favicon.svg`) | 가끔 |
| `vite.config.ts` | Vite 설정(포트 등) | 필요할 때 |
| `tsconfig*.json` | TypeScript 검사 규칙 | 거의 안 고쳐요(4강) |
| `.oxlintrc.json` | `npm run lint` 검사 규칙 | 거의 안 고쳐요 |
| `package.json` | `scripts`와 패키지 목록 | npm이 고쳐요 |
| `node_modules/` | `npm install`이 받은 패키지 | 열지 않아요 |

## 실습

2강에서 띄운 개발 서버가 꺼져 있으면 `my-cafe` 폴더에서 다시 켜요.

```bash
cd ~/my-cafe
npm run dev
```

```
> my-cafe@0.0.0 dev
> vite

  VITE v8.4.1  ready in 151 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

1. 브라우저에서 `http://localhost:5173`을 열고 Ctrl+U(Mac `Cmd+Option+U`)로 소스 보기를 봐요. `<div id="root"></div>`가 비어 있어요.
2. F12(Mac `Cmd+Option+I`)의 Elements를 열어 같은 `div` 안에 `section`, `h1`, `button`이 들어 있는지 봐요.
3. `src/App.tsx`를 열어 내용을 모두 지우고 아래 다섯 줄만 남긴 뒤 저장해요. 새로고침 없이 화면이 바뀌고 터미널에 `hmr update /src/App.tsx`가 찍혀요.

```tsx
function App() {
  return <h1>우리 카페</h1>;
}

export default App;
```

4. 우리 카페 첫 화면을 만들어요. `src/App.tsx`와 `src/App.css`를 아래처럼 바꿔요.

```tsx
import "./App.css";

function App() {
  return (
    <main className="cafe">
      <h1>우리 카페</h1>
      <p>오늘의 메뉴</p>
      <ul>
        <li>아메리카노 4500원</li>
        <li>라떼 5000원</li>
        <li>모카 5500원</li>
      </ul>
    </main>
  );
}

export default App;
```

```css
.cafe {
  padding: 56px 24px;
}

.cafe ul {
  list-style: none;
  padding: 0;
  font-size: 24px;
  line-height: 2;
}
```

5. `index.html`의 `lang="en"`을 `lang="ko"`로, `<title>my-cafe</title>`를 `<title>우리 카페</title>`로 바꿔요. 탭 이름이 바뀌어요.
6. 개발 서버를 `Ctrl+C`로 끄고 완성본을 만들어 봐요. `dist` 폴더가 생겨요.

```bash
npm run build
```

```
> my-cafe@0.0.0 build
> tsc -b && vite build

vite v8.4.5 building client environment for production...
✓ 17 modules transformed.
dist/index.html                   0.46 kB │ gzip:  0.32 kB
dist/assets/index-B4QWZlOP.css    1.87 kB │ gzip:  0.84 kB
dist/assets/index-CZC6EO2T.js   218.85 kB │ gzip: 68.38 kB
✓ built in 509ms
```

4~5번을 마치고 실제로 실행한 결과예요. 이름 뒤의 글자와 크기는 조금 다를 수 있어요. 18쪽 화면은 템플릿 그대로일 때라 `20 modules`이고, `react`, `vite`, `hero`로 시작하는 그림 세 줄이 더 있어요. 새 `App.tsx`는 그림을 `import`하지 않아서 `src/assets`에 파일이 있어도 `dist`에는 들어가지 않아요. 15쪽에서 본 규칙 그대로예요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버 켜기(`localhost:5173`), 저장하면 바로 반영 |
| `npm run build` | 올릴 완성본을 `dist`에 만들기 |
| `npm run preview` | 만든 `dist`를 미리 띄우기 |
| `npm run lint` | oxlint로 코드 검사 |
| `cd my-cafe` | 프로젝트 폴더로 들어가기 |

| 키 | 하는 일 |
| --- | --- |
| `Ctrl+C` | 개발 서버 끄기 |
| `Ctrl+U` | 소스 보기(Mac `Cmd+Option+U`) |
| `F12` | 개발자 도구 Elements, Console(Mac `Cmd+Option+I`) |
| `Ctrl+Shift+F` | VS Code 전체 검색, 화면 글자로 고칠 파일 찾기(Mac `Cmd+Shift+F`) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| (오류 없이 글자가 사라져요) | `index.html`의 `#root` 안에 글자를 적었어요. React가 덮어써요. | 화면 글자는 `App.tsx`에 적어요. |
| `Uncaught SyntaxError: The requested module '/src/App.tsx' does not provide an export named 'default'` | `App.tsx` 마지막 줄 `export default App`이 빠졌어요. | 마지막 줄을 되살려 저장하고 새로고침(F5, Mac `Cmd+R`)해요. 불러오다 멈춘 페이지는 저장만으로 다시 그려지지 않아요. |
| `[PARSE_ERROR] Adjacent JSX elements must be wrapped in an enclosing tag.` | `return` 안에 태그를 두 덩어리로 나란히 적었어요. | `<> </>`로 감싸요. |
| `Uncaught Error: Target container is not a DOM element.` | `index.html`의 `id="root"`를 다른 이름으로 바꿨어요. | `index.html`과 `main.tsx`의 이름을 같게 맞춰요. |
| `Access to script at 'file:///src/main.tsx' from origin 'null' has been blocked by CORS policy` | `index.html`을 더블클릭해서 `file://`로 열었어요. | `npm run dev`가 알려 준 `localhost:5173`으로 열어요. |
| `npm error enoent Could not read package.json` | `my-cafe` 밖(홈 폴더 등)에서 `npm run dev`를 쳤어요. | `cd my-cafe`로 들어가서 다시 쳐요. |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  files/           장면마다 바꿔 넣는 파일(hello, inroot, noroot, noexport, twoparents, cafe, port)
  demo.js          create-vite 9.4.0 템플릿을 /Users/haneul/my-cafe에 두고 Vite 개발 서버와 Chromium으로 화면, Console, DOM, 터미널 출력을 out/에 저장해요
  gen.py           이 챕터의 장 생성 (base.py, slides.py, slides2.py를 불러요)
react-structure-slides.html 배포용 HTML
react-structure-slides.pdf  슬라이드 PDF
```

- 템플릿은 `npm create vite@latest my-cafe -- --template react-ts --no-interactive`(create-vite 9.4.0, Vite 8.4.1, React 19.3.1, TypeScript 7.0.2, oxlint)로 만들었어요. 2강에서 Oxlint를 고른 프로젝트와 같아요.
- 브라우저 화면은 Playwright Chromium으로 실제로 찍었고, Console과 Elements 칸은 그때 받은 실제 값을 그렸어요. 리눅스 글꼴이라 수강생 화면과 모양이 조금 다를 수 있어요.
- 실습 6번의 출력은 2026-12-22에 macOS에서 Vite 8.4.5로 4~5번을 마친 폴더를 실제로 빌드한 결과예요. 21쪽의 새로고침 순서도 같은 날 Chromium에서 확인했어요.
- 칸을 넘는 긴 코드 줄은 끝을 `…`로 줄여 보여 줘요.
- `useState`, `onClick`(이벤트), props, 컴포넌트 나누기(6강), TypeScript 문법과 `!`(4강), Tailwind(5강), 배포는 3강에서 다루지 않아요.

```bash
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides react-structure-slides.html
node ../tools/export.js slides react-structure-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 2강 · Vite로 프로젝트 만들기](../81-vite-react) · [커리큘럼](../README.md) · [다음: React 4강 · TypeScript 기초 →](../83-ts-basics)

<!-- /curriculum:nav -->
