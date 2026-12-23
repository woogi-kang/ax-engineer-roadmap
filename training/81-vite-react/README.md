# React 2강 · Vite로 프로젝트 만들기

> 1강에서 nvm으로 Node.js 26을 맞추고 `npm init`으로 `package.json`을 만들어 봤어요. 그런데 React 코드(TypeScript와 JSX로 쓴 `App.tsx`)는 자바스크립트 8강처럼 `script` 태그로 불러오면 브라우저가 첫 줄에서 멈춰요. 이번에는 `npm create vite@latest` 명령 한 줄로 React 프로젝트를 만들고, 만들 때 나오는 질문 세 개의 뜻을 하나씩 읽어요. `npm install`로 부품을 받고 `npm run dev`로 내 컴퓨터에서 켜 본 뒤, 기본 검사기 Oxlint와 ESLint를 같은 실수에 대 보고 차이를 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/81-vite-react/vite-react-slides.html) · [PDF 받기](https://axroadmap.com/decks/81-vite-react/vite-react-slides.pdf) | [React 1강 · Node.js와 npm 설치](../80-nvm-npm) | [React 3강 · 프로젝트 구조 이해하기](../82-react-structure) |

<!-- /curriculum:top -->

## 학습 목표

- `npm create vite@latest my-cafe -- --template react-ts`를 다섯 조각(`npm create`, `vite@latest`, 폴더 이름, `--`, `--template react-ts`)으로 나눠 읽을 수 있어요.
- `--`를 빼면 `--template`을 npm이 가져가서 질문이 처음부터 나온다는 것을 알아요.
- 만들 때 나오는 질문 세 개(Which linter to use?, Add Vite DevTools?, Install with npm and start now?)의 뜻을 알고 화살표 키와 Enter로 답할 수 있어요.
- `npm install`이 `package.json` 목록대로 부품을 받아 `node_modules`에 넣는다는 것과, `npm run dev`가 개발 서버를 켜서 `http://localhost:5173/`을 알려 준다는 것을 알아요.
- 저장하면 새로고침 없이 화면이 바뀌는 것(HMR)을 보고, `Ctrl+C`로 서버를 끌 수 있어요.
- Oxlint와 ESLint가 같은 실수를 찾는 모습을 비교하고, 어떤 때 무엇을 고르는지 말할 수 있어요.
- `Could not read package.json`, `vite: not found`, `Target directory ... is not empty`, `Port 5173 is in use`를 읽고 고칠 수 있어요.

## 시작하기 전에

- 1강에서 맞춘 Node.js 26을 써요. VS Code에서 Terminal 메뉴의 New Terminal로 터미널을 열고 `node -v`가 `v26`으로 시작하는지 봐요. 다르면 1강처럼 `nvm use 26`을 쳐요.
- 터미널은 홈 폴더(`~`)에서 시작해요. 프로젝트 폴더는 미리 만들지 않아요. 명령이 `my-cafe` 폴더를 직접 만들어요.
- 처음 한 번은 인터넷으로 create-vite와 부품을 받아요. 인터넷이 연결된 곳에서 해요.
- 만들어진 파일 하나하나(`index.html`, `main.tsx`, `App.tsx`, 설정 파일)는 3강에서 읽어요. 이 챕터는 `package.json`만 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~3 | 표지, 순서, Node 26과 홈 폴더에서 시작하기 |
| 1 · 왜 필요한가 | 4~5 | `script`로 부른 `App.tsx`가 첫 줄에서 멈추는 장면, Vite가 번역해서 보내는 큰 그림 |
| 2 · 만들기 명령과 선택 화면 | 6~15 | 명령 네 줄, 다섯 조각 읽기, `--`를 빼면 생기는 일, `react-ts`의 뜻, 처음 한 번 묻는 `Ok to proceed?`, 선택 화면 읽기, 질문 세 개, `Done. Now run:`과 만들어진 폴더 |
| 3 · 설치하고 켜기 | 16~21 | `package.json`, `npm install`과 `node_modules`, `npm run dev`와 localhost:5173, 저장하면 바로 바뀌는 HMR, `Ctrl+C`로 끄기, 터미널과 Git 10강의 uv와 비교 |
| 4 · Oxlint와 ESLint | 22~25 | 린터가 하는 일, 같은 실수를 두 검사기로, 비교표, 설정 파일 |
| 5 · 오류와 함정 | 26~29 | 홈 폴더에서 `npm run dev`, `npm install` 전에 켜기, 같은 이름으로 또 만들기, 서버 두 개 |
| 6 · 실제 상황 | 30~32 | 친구 프로젝트 받기, 질문 없이 한 번에 만들기, 다음 날 다시 켜기 |
| 정리 | 33~35 | 막혔을 때 보는 표, 언제 치는지, 한 장 요약 |

## 핵심 개념

```
npm create   vite@latest   my-cafe   --   --template react-ts
만드는 도구   create-vite    폴더 이름   여기부터는   React + TypeScript 틀
받아서 실행   가장 새 판                 create-vite에게
```

```
① npm create vite   폴더와 파일 만들기 (my-cafe/)
② npm install       package.json 목록대로 부품 받기 (node_modules/)
③ npm run dev       Vite 개발 서버 켜기 (http://localhost:5173/)
                    App.tsx(TypeScript, JSX)를 자바스크립트로 번역해서 브라우저에 보내요
```

- 브라우저는 자바스크립트만 읽어요. `App.tsx`의 `: string`(TypeScript)과 `<h1>{shop}</h1>`(JSX)은 그대로 못 읽어서, Vite가 중간에서 번역해 보내요.
- `--`는 경계선이에요. 그 뒤 옵션은 npm이 아니라 create-vite에게 넘어가요.
- `react-ts`는 프레임워크 React와 변형 TypeScript를 고른 것과 같아요. `--template`을 빼면 두 질문이 나와요.
- 질문 세 개의 수업 답은 Oxlint(기본값), No(기본값), No(↓로 옮기기)예요. 마지막을 No로 두면 `npm install`과 `npm run dev`를 직접 쳐서 무엇이 일어나는지 봐요.
- `package.json`의 `dependencies`는 화면을 그리는 부품(react, react-dom), `devDependencies`는 만들 때만 쓰는 도구(vite, typescript, oxlint, @types)예요.
- `node_modules`는 git에 올리지 않아요. 받은 사람이 `npm install`로 다시 만들어요. `package-lock.json`이 받은 판 번호를 적어 둬서 같은 판을 받아요.
- 린터는 실행하기 전에 코드 실수를 찾아 줘요. Oxlint는 Rust로 만들어 빠르고, ESLint는 오래 써 온 표준이라 플러그인이 많아요.

## 실습

출력은 Node.js v26.14.0, npm 11.21.3, create-vite 9.4.0, Vite 8.4.1로 실제로 실행한 결과예요. 걸린 시간과 숫자는 컴퓨터마다 조금 달라요.

### 1. 프로젝트 만들기

```bash
cd ~
npm create vite@latest my-cafe -- --template react-ts
```

처음 한 번은 create-vite를 받아도 되는지 물어요. `y`를 치고 Enter를 눌러요. 그다음 질문 세 개에 Enter, Enter, ↓와 Enter로 답해요.

```
Need to install the following packages:
create-vite@9.4.0
Ok to proceed? (y) y

> npx
> 'cva' my-cafe --template react-ts


create-vite v9.4.0

│
◇  Which linter to use?
│  Oxlint
│
◇  Add Vite DevTools?
│  No
│
◇  Install with npm and start now?
│  No
│
◇  Scaffolding project in /Users/haneul/my-cafe...
│
└  Done. Now run:

  cd my-cafe
  npm install
  npm run dev
```

### 2. 폴더를 열고 부품 받기

VS Code에서 File > Open Folder로 홈 폴더 안의 `my-cafe`를 열어요. 창이 바뀌면 Terminal > New Terminal로 터미널을 새로 열어요. 이 터미널은 `my-cafe` 폴더에서 시작해요. 폴더를 열지 않고 홈 폴더에 있던 터미널을 이어 쓴다면 `cd my-cafe`를 먼저 쳐요.

```bash
npm install
```

```
added 28 packages, and audited 29 packages in 6s

9 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
```

`node_modules` 폴더와 `package-lock.json`이 새로 생겨요.

### 3. 켜고 고쳐 보기

```bash
npm run dev
```

```
  VITE v8.4.1  ready in 229 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

Mac은 Cmd, Windows는 Ctrl을 누른 채 주소를 클릭하면 브라우저가 열려요. 서버를 켜 둔 채 `src/App.tsx`의 `Get started`를 `우리 카페`로 바꾸고 저장하면, 새로고침하지 않아도 제목이 바뀌고 터미널에 `hmr update /src/App.tsx` 줄이 찍혀요. 끌 때는 터미널을 누르고 `Ctrl+C`(Mac도 control+C)를 눌러요.

### 4. 검사기 돌려 보기

`src/App.tsx`의 `function App() {` 아래에 `const price = 4500`을 한 줄 넣고 저장한 뒤 쳐요.

```bash
npm run lint
```

```
  ⚠ eslint(no-unused-vars): Variable 'price' is declared but never used. Unused variables should start with a '_'.
   ╭─[src/App.tsx:8:9]
 7 │ function App() {
 8 │   const price = 4500
   ·         ──┬──
   ·           ╰── 'price' is declared here
 9 │   const [count, setCount] = useState(0)
   ╰────
  help: Consider removing this declaration.

Found 1 warning and 0 errors.
```

확인한 뒤 넣은 줄은 지워요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm create vite@latest my-cafe -- --template react-ts` | React와 TypeScript 틀로 `my-cafe` 프로젝트 만들기 |
| `npm create vite@latest admin-page -- --template react-ts --no-interactive` | 질문 없이 한 번에 만들기 (Oxlint, No, No로 답한 것과 같아요) |
| `cd my-cafe` | 만든 프로젝트 폴더로 들어가기 |
| `npm install` | `package.json` 목록대로 부품을 `node_modules`에 받기 |
| `npm run dev` | 개발 서버 켜기 (`http://localhost:5173/`) |
| `Ctrl+C` | 켜 둔 서버 끄기 (Mac도 control+C) |
| `npm run lint` | 검사기(Oxlint)로 코드 실수 찾기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Select a framework:`부터 물어요 | `--`를 빼서 `--template`을 npm이 가져갔어요 | `Ctrl+C`로 멈추고 `--`를 넣어 다시 쳐요 |
| `npm error enoent Could not read package.json` | 프로젝트 폴더 밖(홈 폴더 등)에서 쳤어요 | `cd my-cafe` 뒤 다시 쳐요 |
| `sh: vite: command not found` (리눅스는 `sh: 1: vite: not found`, Windows는 `'vite' is not recognized as an internal or external command`) | `npm install`을 하지 않아 `node_modules`가 없어요 | `npm install` 뒤 `npm run dev` |
| `Target directory "my-cafe" is not empty.` | 같은 이름의 폴더가 이미 있어요 | Cancel operation을 고르고 다른 이름으로 만들어요 |
| `Port 5173 is in use, trying another one...` | 다른 프로젝트의 서버가 5173번을 쓰고 있어요 | 터미널에 나온 새 주소(5174)로 열거나 안 쓰는 서버를 꺼요 |
| `Found another Vite dev process for this project` | 같은 프로젝트에서 서버를 또 켰어요 | 먼저 켠 터미널을 찾아 써요 |
| 브라우저에 사이트에 연결할 수 없음 (`ERR_CONNECTION_REFUSED`) | 서버가 꺼져 있어요 | `npm run dev`로 다시 켜요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 방법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py          ~/my-cafe를 만들고 켜는 모든 터미널 장면을 가상 터미널(100칸)에서 실제로 실행해 out/term.json에 색까지 적어요
  shots.js         Playwright Chromium으로 첫 화면, HMR(같은 창에서 저장 전과 후), 손으로 만든 index.html 오류, 서버를 끈 뒤 접속을 찍어요
  hand/            4쪽의 손으로 만든 index.html과 App.tsx
  out/             term.json, 브라우저 그림과 Console 값
  gen.py           lib.py, draw.py, s1.py, s2.py, s3.py를 차례로 실행해 장을 만들어요
vite-react-slides.html   배포용 HTML
vite-react-slides.pdf    슬라이드 PDF
```

- 터미널 줄은 `HOME=/Users/haneul`로 실제로 친 명령의 출력(색 포함)이고, 터미널 창과 VS Code 편집기는 그 출력으로 그린 그림이에요. npm 캐시는 `/tmp`에 두고 돌려서, 26쪽 로그 경로만 npm 기본값(`~/.npm`)으로 바꿔 적었어요.
- `npm install` 전 오류는 리눅스에서 실행해서 `sh: 1: vite: not found`로 나와요. Mac 문구는 노트와 문제 해결 표에 적었어요.
- Oxlint는 AI 에이전트 환경 변수가 있으면 짧은 출력으로 바뀌어서, `demo.py`가 그런 변수를 지우고 실행해요.
- Oxlint 규칙 수(885개 넘게)와 "50~100배 빠름"은 oxc.rs의 Oxlint 문서(2026-12 확인)에서 옮겼어요. 검사 시간은 `node_modules/.bin`의 oxlint와 eslint를 다섯 번씩 돌려 가장 짧은 값이에요.
- 이 챕터는 `index.html`에서 `main.tsx`, `App.tsx`로 이어지는 흐름과 파일마다의 역할, `npm run build`와 `dist`를 다루지 않아요(3강). nvm, `npm init`, `package.json` 기초, `.gitignore`의 `node_modules`는 1강에서 다뤄요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/demo.py
node tools/shots.js hmr
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides vite-react-slides.html
node ../tools/export.js slides vite-react-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 1강 · Node.js와 npm 설치](../80-nvm-npm) · [커리큘럼](../README.md) · [다음: React 3강 · 프로젝트 구조 이해하기 →](../82-react-structure)

<!-- /curriculum:nav -->
