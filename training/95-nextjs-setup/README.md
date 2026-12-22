# Next.js 2강 · 설치와 프로젝트 구조

> `npx create-next-app@latest next-cafe` 한 줄로 Next.js 프로젝트를 만들고, 명령이 묻는 질문을 하나씩 읽어요. 만들어진 `app/layout.tsx`, `app/page.tsx`, `public/`, 설정 파일이 무슨 일을 하는지 React 2강, 3강의 Vite 프로젝트와 나란히 놓고 비교해요. React 1강의 nvm과 `package.json`, React 5강의 Tailwind, React 6강의 컴포넌트를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/95-nextjs-setup/nextjs-setup-slides.html) · [PDF 받기](https://axroadmap.com/decks/95-nextjs-setup/nextjs-setup-slides.pdf) | [Next.js 1강 · Next.js 소개](../94-why-nextjs) | [Next.js 3강 · 파일 기반 라우팅](../96-next-routing) |

<!-- /curriculum:top -->

## 학습 목표

- `npx create-next-app@latest 폴더 이름`으로 Next.js 프로젝트를 만들어요.
- 추천 기본값 질문과 `No, customize settings`를 골랐을 때 나오는 질문 아홉 개를 읽어요.
- `app/layout.tsx`는 모든 페이지를 감싸는 틀이고, `app/page.tsx`는 주소 `/`의 화면이라는 것을 설명해요.
- `npm run dev`로 개발 서버(`localhost:3000`)를 켜고, 저장하면 바로 바뀌는 것(Fast Refresh)을 확인해요.
- Vite 프로젝트의 `index.html`, `App.tsx`, `dist`가 Next.js에서 어느 파일로 바뀌는지 짝지어요.
- 자주 나는 오류 여섯 가지를 메시지로 알아보고 고쳐요.

## 시작하기 전에

- Node.js 26(수업 기준)이 있어야 해요. Next.js 16은 Node.js 20.9 이상에서만 켜져요. React 1강의 nvm으로 `node -v`를 먼저 봐요.
- React 1강(`npm init`, `package.json`), 2~3강(Vite 프로젝트 만들기와 구조), 4강(TypeScript), 5강(Tailwind), 6강(컴포넌트)을 이어서 써요.
- 1강에서 Next.js가 왜 필요한지 봤어요. 이 챕터는 그 프로젝트를 직접 만들어요.
- 명령은 홈 폴더(`~`)에서 쳐요. 같은 이름의 `next-cafe` 폴더가 이미 있으면 멈춰요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 왜 만들기 도구를 쓰나요 | 3~6 | 손으로 세우다 막히는 장면 두 개, 명령 한 줄이 하는 일, 가장 짧은 세 줄 |
| 2 · 만들기 명령과 질문 | 7~12 | 명령 네 조각, 추천 기본값 질문, 회색 줄 여덟 칸 풀이, 하나씩 묻는 질문, 설치 출력 |
| 3 · 만들어진 폴더 읽기 | 13~19 | 폴더 지도, `package.json`, `layout.tsx`, `page.tsx`, 틀과 내용, `globals.css`와 `public`, 설정 파일 |
| 4 · 개발 서버 켜기 | 20~22 | `npm run dev` 출력, 저장하면 바로 바뀌는 화면, `npm run build`와 `npm start` |
| 비교 | 23~24 | Vite 프로젝트와 파일 짝 맞추기, 소스 보기 비교 |
| 5 · 오류와 함정 | 25~28 | Node.js 18, 대문자 이름과 겹친 폴더, 두 번 켠 서버, 빠진 `export default` |
| 6 · 실제 상황 | 29~31 | 우리 카페 첫 화면, React 6강 컴포넌트를 `@/`로 불러오기, 고칠 파일 고르기 |
| 정리 | 32~33 | 오늘 배운 것과 한 장 요약 |

## 핵심 개념

```
npx create-next-app@latest next-cafe
   질문(추천 기본값 Yes)
   틀 복사(app/, public/, 설정 파일)
   npm install(next, react, react-dom 등 349개)
npm run dev
   http://localhost:3000
```

```
next-cafe/
  app/
    layout.tsx      모든 페이지를 감싸는 틀(html, body, 탭 이름)
    page.tsx        주소 / 의 화면
    globals.css     모든 페이지에 쓰는 CSS(@import "tailwindcss";)
  public/           그림 파일, /next.svg처럼 이름만으로 열려요
  .next/            Next.js가 만드는 결과물, 손대지 않아요
  package.json      scripts와 부품 목록
  next.config.ts    Next.js 설정
  tsconfig.json     TypeScript 설정, 짧은 경로 @/*
  eslint.config.mjs npm run lint가 읽는 규칙
  AGENTS.md         AI 코딩 도구에게 주는 안내
```

- 주소 `/`를 열면 Next.js가 `layout.tsx`의 `{children}` 자리에 `page.tsx`를 끼워 한 페이지를 만들어요. React 3강에서 `main.tsx`가 직접 하던 일을 Next.js는 파일 이름만 보고 해요.
- `page.tsx`의 함수는 꼭 `export default`로 내보내요. Next.js가 default 함수를 찾아 화면으로 써요.
- 탭 이름은 `layout.tsx`의 `metadata`의 `title`, 언어는 `html` 태그의 `lang`에서 고쳐요.
- 소스 보기(Ctrl+U)를 열면 Vite 프로젝트는 빈 `#root`뿐이지만, Next.js는 서버가 `page.tsx`를 미리 실행해서 `h1` 글자까지 HTML에 담아 보내요.

| Vite(React 2강, 3강) | Next.js(2강) | 하는 일 |
| --- | --- | --- |
| `npm create vite@latest` | `npx create-next-app@latest` | 프로젝트 만들기 |
| `index.html` | `app/layout.tsx` | 첫 HTML, 탭 이름과 `lang` |
| `src/App.tsx` | `app/page.tsx` | 첫 화면 내용 |
| `src/index.css` | `app/globals.css` | 전체 CSS |
| `public/` | `public/` | 이름 그대로 쓰는 파일 |
| `vite.config.ts` | `next.config.ts` | 도구 설정 |
| `dist/` | `.next/` | build 결과 |
| `localhost:5173` | `localhost:3000` | 개발 서버 주소 |

질문 아홉 개(`No, customize settings`를 골랐을 때)와 추천 기본값이에요.

| 질문 | 추천 기본값 | 뜻 |
| --- | --- | --- |
| TypeScript? | Yes | React 4강의 TypeScript로 만들어요. |
| Which linter? | ESLint | ESLint, Biome, None 중 하나예요. |
| React Compiler? | No | 다시 그리는 일을 자동으로 줄이는 도구예요. |
| Tailwind CSS? | Yes | React 5강의 Tailwind를 미리 연결해요. |
| `src/` directory? | No | `app` 폴더를 맨 위에 둬요. |
| Cache Components? | Yes | 서버에서 만든 결과를 저장해 두고 다시 쓰는 기능이에요(7강). |
| customize the import alias? | No | 짧은 경로 `@/*`를 그대로 써요. |
| AGENTS.md? | Yes | AI 코딩 도구용 안내 파일을 만들어요. |
| anonymized agent feedback? | Yes | AI 도구 사용 의견을 익명으로 보내요. |

## 실습

1. Node 버전을 확인해요. 26이 아니면 React 1강처럼 `nvm use 26`을 쳐요.

```bash
node -v
```

```
v26.14.0
```

2. 홈 폴더에서 프로젝트를 만들어요. 처음이면 `Ok to proceed? (y)`에 `y`, 추천 기본값 질문에는 그대로 Enter를 눌러요.

```bash
cd ~
npx create-next-app@latest next-cafe
```

```
Need to install the following packages:
create-next-app@16.5.1
Ok to proceed? (y) y
✔ Would you like to use the recommended Next.js defaults? › Yes, use recommended defaults
Creating a new Next.js app in /Users/haneul/next-cafe.

Using npm.

Initializing project with template: app-tw


Installing dependencies:
- next
- react
- react-dom

Installing devDependencies:
- @tailwindcss/turbopack
- @types/node
- @types/react
- @types/react-dom
- eslint
- eslint-config-next
- tailwindcss
- typescript

added 349 packages, and audited 350 packages in 19s

Generating route types...
✓ Types generated successfully

Success! Created next-cafe at /Users/haneul/next-cafe
```

출력 중간의 `npm warn ERESOLVE` 경고 세 줄, 후원(funding) 안내, 맨 아래 안내 문단은 줄였어요. 경고가 나와도 만들기는 끝까지 돼요.

3. 폴더에 들어가 개발 서버를 켜요. 브라우저로 `http://localhost:3000`을 열어요.

```bash
cd next-cafe
npm run dev
```

```
> next-cafe@0.1.0 dev
> next dev

▲ Next.js 16.5.1 (Turbopack)
- Local:         http://localhost:3000
- Network:       http://192.0.2.2:3000
✓ Ready in 211ms
✓ Running next.config.ts took 34ms
- Cache Components enabled
- Partial Prefetching enabled
- Experiments (use with caution):
  ✓ agentFeedback
```

`Network` 줄의 주소는 컴퓨터마다 달라요.

4. VS Code로 `next-cafe` 폴더를 열고 `app/page.tsx`의 `h1` 글자를 `우리 카페에 어서 오세요`로 바꿔 저장해요. 새로고침 없이 화면이 바뀌어요.
5. 우리 카페 첫 화면을 만들어요. `app/page.tsx`를 모두 지우고 아래처럼 바꿔요.

```tsx
export default function Home() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 카페
      </h1>
      <p className="mt-2 text-center text-amber-700">
        매일 9시부터 21시까지 열어요
      </p>
    </main>
  );
}
```

6. `app/layout.tsx`에서 탭 이름과 언어를 바꿔요. `metadata`의 `title`과 `description`, `html` 태그의 `lang`만 고치고 나머지 줄은 그대로 둬요.

```tsx
export const metadata: Metadata = {
  title: "우리 카페",
  description: "우리 카페 메뉴와 영업시간",
};
```

```tsx
    <html
      lang="ko"
```

7. `next-cafe` 맨 위에 `components` 폴더를 만들고, 아래 접은 칸의 파일 네 개를 그 안에 만들어요. React 6강에서 만든 메뉴판과 한 글자도 다르지 않아요. React 14강까지 고친 `my-cafe`의 `components`를 그대로 복사하면 `useState`와 `useEffect` 때문에 Build Error가 나요. 까닭은 5강에서 봐요.

<details>
<summary>components 폴더에 만들 파일 네 개</summary>

```tsx
// components/OrderButton.tsx
function OrderButton() {
  return (
    <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">
      담기
    </button>
  );
}

export default OrderButton;
```

```tsx
// components/Header.tsx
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

```tsx
// components/MenuList.tsx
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

```tsx
// components/Footer.tsx
function Footer() {
  return (
    <footer className="mt-10 text-center text-sm text-amber-700">
      우리구 커피로 1 · 전화 02-123-4567
    </footer>
  );
}

export default Footer;
```

</details>

네 파일을 저장했으면 `app/page.tsx`에서 `@/`로 불러요.

```tsx
import Header from "@/components/Header";
import MenuList from "@/components/MenuList";
import Footer from "@/components/Footer";

export default function Home() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header />
      <MenuList />
      <Footer />
    </main>
  );
}
```

8. 개발 서버를 `Ctrl+C`로 끄고 완성본을 만들어 켜 봐요. 결과는 `.next` 폴더에 담겨요.

```bash
npm run build
npm start
```

```
Route (app)
┌ ○ /
└ ○ /_not-found


○  (Static)  prerendered as static content
```

`npm run build` 출력의 맨 아래 부분이에요. 템플릿 그대로일 때 실행한 결과예요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npx create-next-app@latest next-cafe` | Next.js 프로젝트 만들기 |
| `cd next-cafe` | 프로젝트 폴더로 들어가기 |
| `npm run dev` | 개발 서버 켜기(`localhost:3000`), 저장하면 바로 반영 |
| `npm run build` | 올릴 완성본을 `.next`에 만들기 |
| `npm start` | 만든 완성본으로 서버 켜기 |
| `npm run lint` | ESLint로 코드 검사 |
| `nvm use 26` | 수업 Node 버전으로 바꾸기(React 1강) |

| 키 | 하는 일 |
| --- | --- |
| `↑` `↓` `Enter` | 질문에서 보기 고르기 |
| `Ctrl+C` | 개발 서버 끄기 |
| `Ctrl+U` | 소스 보기(Mac `Cmd+Option+U`) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `You are using Node.js 18.20.8. For Next.js, Node.js version ">=20.9.0" is required.` | Node.js 18에서 `npm run dev`를 쳤어요. | `nvm use 26`(Windows는 관리자 Git Bash에서 `nvm use 26`) 뒤 다시 켜요. |
| `Could not create a project called "NextCafe" because of npm naming restrictions:` | 폴더 이름에 대문자를 썼어요. | `next-cafe`처럼 소문자와 줄표로 적어요. |
| `The directory next-cafe contains files that could conflict:` | 같은 이름의 폴더가 이미 있어요. | 다른 이름을 쓰거나, 필요 없는 폴더면 지우고 다시 쳐요. |
| `⨯ Another next dev server is already running.` | 같은 프로젝트에서 `npm run dev`를 한 번 더 쳤어요. | 이미 켠 서버(`localhost:3000`)를 그대로 쓰거나 그 터미널에서 `Ctrl+C`로 끄고 다시 켜요. |
| `⚠ Port 3000 is in use by an unknown process, using available port 3001 instead.` | 다른 프로젝트 서버가 3000번을 쓰고 있어요. | 알려 준 3001번으로 열거나, 앞 서버를 끄고 다시 켜요. |
| `The default export is not a React Component in "/page"` | `page.tsx` 함수 앞의 `export default`를 지웠어요. | `export default function Home()`으로 다시 적어요. |
| `Module not found: Can't resolve '@/component/Header'` | `@/components`의 `s`를 빠뜨렸어요. | 폴더 이름과 똑같이 `@/components/Header`로 적어요. |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  files/           장면마다 바꿔 넣는 파일(cafe, comp, components85, noexport)
  demo.py          HOME=/Users/haneul에서 create-next-app, npm run dev, build, start와 오류 장면을 가상 터미널(pexpect, pyte)로 실제로 실행해 out/term.json에 저장해요
  shots.js         Playwright Chromium으로 브라우저 화면을 out/shots/에 찍어요
  gen.py           이 챕터의 장 생성 (base.py, term.py, slides.py, slides2.py를 불러요)
nextjs-setup-slides.html 배포용 HTML
nextjs-setup-slides.pdf  슬라이드 PDF
```

- 2026-12-14에 Node.js v26.14.0, npm 11.21.3, create-next-app 16.5.1, Next.js 16.5.1(npm latest), React 19.3.1로 실제로 실행했어요. Node.js 18 장면은 v18.20.8이에요.
- 질문 화면과 출력은 리눅스에서 실행했고 경로만 `/Users/haneul`로 맞췄어요. Windows 명령은 실행해 보지 않았어요.
- 브라우저 화면은 Playwright Chromium으로 찍었어요. 리눅스 글꼴이라 수강생 화면과 모양이 조금 다를 수 있어요.
- 긴 출력은 경고와 안내 문단을 빼고 보여 주고, 긴 파일은 VS Code처럼 접은 모양으로 보여 줘요. 장마다 노트에 무엇을 뺐는지 적었어요.
- 여러 페이지와 폴더 라우팅(3강), `loading.tsx` `error.tsx` `not-found.tsx` 같은 특수 파일(4강), 서버 컴포넌트와 `'use client'`(5강), 데이터 받기(6강)와 Cache Components(7강), `src/` 폴더 쓰기, React Compiler, Biome, 배포는 2강에서 다루지 않아요.

```bash
python3 tools/demo.py
node tools/shots.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides nextjs-setup-slides.html
node ../tools/export.js slides nextjs-setup-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 1강 · Next.js 소개](../94-why-nextjs) · [커리큘럼](../README.md) · [다음: Next.js 3강 · 파일 기반 라우팅 →](../96-next-routing)

<!-- /curriculum:nav -->
