# Next.js 1강 · Next.js 소개

> React 1강부터 14강까지 Vite와 React로 `~/my-cafe` 메뉴판을 만들었어요. 화면은 잘 나오는데, 소스 보기로 열면 메뉴가 한 줄도 없고 JavaScript를 끄면 하얀 화면이에요. 이번에는 같은 메뉴판을 Next.js로 만든 `next-cafe`와 나란히 놓고, 서버가 보내는 HTML이 어떻게 다른지, 라이브러리와 프레임워크가 무엇이 다른지, 언제 Next.js를 고르는지 봐요. `next-cafe`를 직접 만드는 건 2강에서 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/94-why-nextjs/why-nextjs-slides.html) · [PDF 받기](https://axroadmap.com/decks/94-why-nextjs/why-nextjs-slides.pdf) | [React 15강 · 화면 단위 테스트](../222-react-testing) | [Next.js 2강 · 설치와 프로젝트 구조](../95-nextjs-setup) |

<!-- /curriculum:top -->

## 학습 목표

- Vite 앱이 보내는 HTML에는 빈 `<div id="root">`만 있고, 화면은 브라우저의 JavaScript가 그린다는 것을 소스 보기로 확인할 수 있어요.
- 브라우저에서 그리기(CSR)와 서버에서 그리기(SSR)를 그림으로 설명할 수 있어요.
- 하이드레이션이 "이미 그려진 HTML에 JS가 동작을 붙이는 일"이라는 것을 알아요.
- 라이브러리(내가 부르는 도구)와 프레임워크(내 코드를 불러 주는 틀)의 차이를 `main.tsx`와 `page.tsx`로 설명할 수 있어요.
- Next.js 프로젝트에는 `index.html`과 `main.tsx`가 없고 `app/page.tsx`와 `app/layout.tsx`가 그 일을 한다는 것을 알아요.
- 세 가지 질문(주소가 여러 개인가, 검색되거나 공유되는가, 서버에서 할 일이 있는가)으로 Vite와 Next.js 중에 고를 수 있어요.

## 시작하기 전에

- React 2강의 `~/my-cafe`(Vite, React, TypeScript)와 React 13강의 파이썬 서버, React 14강의 loading과 error 화면까지 만든 상태를 봐요. React 3강에서 배운 소스 보기(`Ctrl+U`, Mac `Cmd+Option+U`)를 다시 써요.
- React 1강에서 맞춘 Node.js 26을 써요. Next.js 16은 Node.js 20.9 이상이 있어야 켜져요.
- 슬라이드의 `next-cafe` 화면은 Next.js 16.5.1로 미리 만든 결과예요. 직접 만드는 법(`create-next-app`)과 폴더 하나하나는 2강에서 봐요.
- 다루지 않아요: `create-next-app` 선택 화면(2강), 파일 기반 라우팅(3강), `layout` `loading` `error` `not-found` 같은 특수 파일(4강), 서버 컴포넌트와 `'use client'`(5강), 서버에서 데이터 받기와 Route Handler(6강), 배포, Pages Router.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · Vite 앱에서 막히는 곳 | 3~6 | my-cafe 소스 보기의 빈 `div`, JavaScript를 끄면 하얀 화면, 느린 휴대폰에서 메뉴까지 2.0초 걸리는 워터폴, 주소와 서버와 첫 HTML을 하나씩 붙여야 하는 것 |
| 2 · 큰 그림 | 7~11 | 브라우저에서 그리기와 서버에서 그리기, 하이드레이션, React를 품은 Next.js와 2~6강 지도, 라이브러리와 프레임워크(누가 누구를 부르나), `index.html`과 `main.tsx`가 없는 Next.js 폴더, React 공식 문서의 권고 |
| 3 · 같은 메뉴판을 Next.js로 | 12~14 | `app/page.tsx`는 React 코드 그대로, 소스 보기에 메뉴 4개가 들어 있는 HTML, JavaScript를 꺼도 읽히는 메뉴판 |
| 4 · 비교하기 | 15~17 | 같은 느린 휴대폰에서 2.0초와 1.0초, Vite와 Next.js 비교표, 고르는 질문 세 가지 |
| 5 · 오류와 함정 | 18~21 | Node.js 18에서 멈추는 `npm run dev`, `page.tsx`에 그대로 쓴 `useState`, `page.tsx`에서 읽은 `localStorage`, `dist` 대신 생기는 `.next`와 `npm start` |
| 6 · 실제 상황 | 22~24 | 가게 정보 페이지의 링크 미리보기(`metadata`), 우리 카페의 세 가지 화면 고르기, my-cafe 조각이 Next.js에서 갈 곳 |
| 정리 | 25~26 | 언제 무엇을 쓰는지 표, 오늘 나온 말과 명령 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph CSR["브라우저에서 그리기 (CSR, Vite 앱)"]
        direction LR
        A["서버가 보낸<br/>빈 HTML + JS"] --> B["JS 받기"] --> C["데이터 받기"] --> D["그리기<br/>다 끝나야 보여요"]:::hot
    end
    subgraph SSR["서버에서 그리기 (SSR, Next.js 앱)"]
        direction LR
        E["서버에서<br/>React 실행"] --> F["내용이 찬 HTML<br/>바로 보여요"]:::hot --> G["JS 받기"] --> H["버튼이 살아나요<br/>(하이드레이션)"]
    end
    CSR ~~~ SSR
```

- 라이브러리는 내가 불러 쓰는 도구예요. my-cafe의 `main.tsx`가 `createRoot(...).render(<App />)`로 React를 불렀어요.
- 프레임워크는 정해진 자리의 내 코드를 불러 주는 틀이에요. 주소 `/`의 화면은 Next.js가 `app/page.tsx`에서 내보낸 함수를 불러 만들어요. 그래서 파일 이름과 자리가 정해져 있어요.
- 함수를 부르는 때는 서버마다 달라요. 개발 서버(`npm run dev`)는 페이지를 열 때마다 불러요. 완성본은 `npm run build` 때 미리 불러 HTML로 저장해 두고, 손님이 오면 `npm start`로 켠 서버가 그 HTML을 보내요. 손님이 올 때마다 함수를 부르는 페이지도 있는데, 뒤 강의에서 만들어요.
- React 공식 문서(react.dev)는 새 앱을 프레임워크로 시작하라고 권하고, Create React App 중단 발표(2025년 2월 14일)에서 "앱에 라우팅이 필요하다면, 프레임워크를 쓰는 편이 나을 거예요"라고 적었어요. Vite로 직접 만드는 길도 함께 안내해요.
- 주소가 하나이고 로그인한 직원만 쓰는 화면이면 Vite + React로도 충분해요. 주소가 여러 개이거나, 검색되고 공유되거나, 서버에서 할 일이 있으면 Next.js가 편해요.

## 실습

이 챕터의 실습은 my-cafe로 해요. `next-cafe`는 2강에서 만들어요.

1. my-cafe를 켜고 소스 보기로 열어요.

```bash
cd ~/my-cafe
npm run dev
```

브라우저에서 `http://localhost:5173`을 열고 `Ctrl+U`(Mac `Cmd+Option+U`)를 눌러요. `<body>` 안에 아래 두 줄만 있어요(개발 서버가 넣는 `script` 줄은 빼고 옮겼어요).

```
<div id="root"></div>
<script type="module" src="/src/main.tsx"></script>
```

2. JavaScript를 끄고 다시 열어요. 크롬에서 `F12`를 누르고 `Ctrl+Shift+P`(Mac `Cmd+Shift+P`)로 명령 칸을 연 뒤 `Disable JavaScript`를 골라 새로고침해요. 하얀 화면이 나와요. 다 본 뒤 같은 칸에서 `Enable JavaScript`를 골라 되돌려요.

3. Next.js를 켤 Node.js 버전인지 확인해요. 20.9보다 낮으면 React 1강의 `nvm use 26`으로 바꿔요.

```bash
node -v
```

```
v26.14.0
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `node -v` | Node.js 버전 확인 (Next.js 16은 20.9 이상, 수업은 26) |
| `npm run dev` | 개발 서버 켜기 (Vite는 5173번, Next.js는 3000번) |
| `npm run build` | 빌드 (Vite는 `dist`, Next.js는 `.next` 폴더) |
| `npm start` | Next.js에서 빌드한 앱을 서버로 켜기 |
| `Ctrl+U` | 소스 보기로 서버가 보낸 HTML 확인 (Mac `Cmd+Option+U`) |

## 문제 해결

오류 창의 버전 옆에 `(stale)`이 보이면 더 새 버전의 Next.js가 나왔다는 표시예요. 수업은 그대로 해도 돼요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `You are using Node.js 18.20.8. For Next.js, Node.js version ">=20.9.0" is required.` | Node.js가 낮아요 | `nvm use 26`, Mac에서 새 터미널에도 쓰려면 `nvm alias default 26` |
| ``You're importing a module that depends on `useState` into a React Server Component module.`` | Next.js의 `page.tsx`는 처음에 서버에서 돌아서 `useState`를 바로 못 써요 | 누르면 바뀌는 부분을 브라우저용 컴포넌트로 떼어 `'use client'`를 붙여요(5강) |
| `TypeError: Cannot read properties of undefined (reading 'getItem')` | 서버에는 브라우저의 `localStorage`가 없어요 | `localStorage`를 쓰는 부분도 브라우저용 컴포넌트로 옮겨요(5강) |
| `npm run build` 뒤 `dist` 폴더가 없어요 | Next.js는 `.next` 폴더를 만들어요 | `npm start`로 켜요. Next.js 앱은 Node.js가 도는 곳에 올려요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  setup.sh         /tmp/work에 my-cafe(Vite), next-cafe(Next.js), cafe-server를 만들어요
  vite/            my-cafe에 덮어쓸 파일 (React 14강의 끝 모양)
  next/            next-cafe에 덮어쓸 파일 (app/page.tsx, app/about/page.tsx, app/layout.tsx 등)
  errors/          빨간 화면을 찍을 때 잠깐 바꿔 넣는 page.tsx 두 개
  cafe-server/     파이썬 서버가 여는 api/menus.json
  demo.js          세 서버를 켜고 HTML, 화면, 오류, 빌드 출력, 느린 휴대폰 측정을 tools/out/에 저장해요
  base.py          편집기, 브라우저, 터미널 그림
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
why-nextjs-slides.html   배포용 HTML
why-nextjs-slides.pdf    슬라이드 PDF
```

- 버전: Next.js 16.5.1(2026-12-07 공개, create-next-app `--yes` 기본값: TypeScript, ESLint, Tailwind CSS, App Router, Turbopack), React 19.3.1, Vite 8.4.2, Tailwind CSS 4.3, Node.js v26.14.0, 리눅스의 Chromium. 글꼴이 수강생 화면과 다를 수 있어요.
- 느린 휴대폰은 크롬 개발자 도구 프로토콜로 지연 300ms, 700kbit/s, CPU 4배 느리게 꾸며 빌드한 두 앱을 세 번씩 열고 가운데 값을 썼어요. 컴퓨터와 네트워크에 따라 숫자는 달라져요.
- Node.js 18 장면은 Node.js 18.20.8로 실제로 실행했어요. Next.js 빌드 출력의 앞부분은 줄였어요.

```bash
bash tools/setup.sh
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides why-nextjs-slides.html
node ../tools/export.js slides why-nextjs-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 15강 · 화면 단위 테스트](../222-react-testing) · [커리큘럼](../README.md) · [다음: Next.js 2강 · 설치와 프로젝트 구조 →](../95-nextjs-setup)

<!-- /curriculum:nav -->
