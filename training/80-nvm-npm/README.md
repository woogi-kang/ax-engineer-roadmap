# React 1강 · Node.js와 npm 설치

> 다음 시간부터 만들 React 프로젝트는 Node 20.19 이상에서만 만들어지고, 필요한 코드를 npm으로 받아 와요. 이번에는 Node를 버전별로 깔아 두고 골라 쓰는 nvm과, 프로젝트를 만들고 패키지를 받는 npm을 먼저 손에 익혀요. 자바스크립트 1강에서 쓴 `main.js`와 `node main.js`, 자바스크립트 7강의 `require`와 JSON, 터미널과 Git 10강의 uv를 이어서 비교해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/80-nvm-npm/nvm-npm-slides.html) · [PDF 받기](https://axroadmap.com/decks/80-nvm-npm/nvm-npm-slides.pdf) | [자바스크립트 12강 · 동기와 비동기](../78-js-async) | [React 2강 · Vite로 프로젝트 만들기](../81-vite-react) |

<!-- /curriculum:top -->

## 학습 목표

- Node 버전이 하나뿐이면 왜 막히는지, 18에서 멈추는 `npm create vite`로 말할 수 있어요.
- nvm으로 Node를 버전별로 받고(`nvm install`), 바꾸고(`nvm use`), 새 터미널의 버전을 정할 수 있어요(`nvm alias default`).
- 프로젝트 폴더에 `.nvmrc`를 두고 `nvm use`만 쳐서 그 프로젝트의 버전으로 바꿀 수 있어요.
- `npm init`의 질문에 답해 `package.json`을 만들고, 칸마다 무엇인지 읽을 수 있어요.
- `npm install 패키지`로 받은 코드를 `require`로 불러 쓰고, `scripts`에 적은 명령을 `npm start`, `npm run 이름`으로 실행할 수 있어요.
- `node_modules`를 GitHub에 올리지 않는 까닭을 알고 `.gitignore`에 적을 수 있어요.
- `nvm: command not found`, `ENOENT`, `Missing script`, 대문자 이름, `404 Not Found`를 읽고 고칠 수 있어요.

## 시작하기 전에

- 자바스크립트 1강에서 brew나 winget으로 Node.js를 깔았어요. Mac은 그대로 두고 nvm을 더 깔아도 돼요. Windows는 nvm-windows를 깔기 전에 자바스크립트 1강의 Node.js를 먼저 지워요.
- 터미널은 VS Code의 Terminal 메뉴 New Terminal로 열어요. Mac은 zsh, Windows는 Git Bash예요. Git Bash를 관리자 권한으로 열지 않아도 돼요.
- 자바스크립트 7강의 `require`와 JSON 모양, 터미널과 Git 10강의 uv(`uv init`, `uv add`, `.venv`)를 비교에 써요.
- 수업 기준 Node 버전은 26(v26.14.0, npm 11.21.3)이에요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 버전이 하나뿐이면 | 3~5 | Node 18에서 멈추는 `npm create vite`, 지우고 다시 깔기를 되풀이하는 장면, nvm과 npm 큰 그림 |
| 2 · nvm으로 Node 버전 고르기 | 6~12 | nvm 설치, `nvm install`과 `--lts`, `nvm ls`, `nvm use`, `nvm alias default`, `.nvmrc`, Mac과 Windows 비교 |
| 3 · npm init과 package.json | 13~15 | `npm init` 질문 열 개(npm 11의 `type` 포함), `package.json` 칸마다 읽기, `npm init -y` |
| 4 · 패키지 받고 실행하기 | 16~22 | `npm install dayjs`, `require`로 불러 쓰기, `scripts`와 `npm start`, `npm run`, `node_modules` 지우고 되살리기, `.gitignore`, 터미널과 Git 10강의 uv와 비교 |
| 5 · 자주 나는 오류 | 23~27 | `nvm: command not found`, `ENOENT`, `Missing script`, 대문자 이름, `404 Not Found` |
| 6 · 실제 상황 | 28~29 | 친구 프로젝트를 받아 켜기, Node 26으로 바꾸고 `npm create vite` 다시 치기 |
| 정리 | 30~32 | 막혔을 때 보는 표, 언제 무엇을 쓰는지, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph N["nvm (컴퓨터에 하나) · ~/.nvm/versions/node/"]
        direction LR
        U["nvm use 26"] --> A["v26.14.0<br/>npm 11.21.3"]:::hot
        U ~~~ B["v22.23.5<br/>npm 10.9.9"]
        U ~~~ C["v18.20.8<br/>npm 10.8.2"]
    end
    subgraph M["npm (프로젝트마다) · npm-practice/"]
        direction LR
        R["npm 저장소<br/>registry.npmjs.org"] --> I["npm install dayjs"]:::hot
        I --> D["package.json<br/>필요한 패키지 목록"]
        I --> E["package-lock.json<br/>받은 정확한 버전"]
        I --> F["node_modules/<br/>받은 코드<br/>(GitHub에 안 올려요)"]
    end
    N ~~~ M
```

- nvm은 Node를 버전별 서랍에 나눠 두고, `nvm use`로 지금 터미널이 쓸 서랍을 골라요. npm은 Node와 같은 서랍에 들어 있어서 Node를 바꾸면 npm 버전도 같이 바뀌어요.
- Mac의 `nvm use`는 지금 연 터미널에만 적용돼요. 새 터미널은 `default` 버전으로 시작해요. `nvm alias default 26`으로 바꿔요.
- `.nvmrc`는 프로젝트가 쓰는 Node 버전을 적은 파일이에요. 그 폴더에서 `nvm use`만 치면 적힌 버전으로 바뀌어요. GitHub에 같이 올려요.
- `package.json`은 프로젝트 정보 파일이에요. 이름(소문자, 띄어쓰기 없이), 처음 실행할 파일(`main`), 줄여 부를 명령(`scripts`), 필요한 패키지(`dependencies`)가 적혀요.
- `npm install 이름`은 받은 코드를 `node_modules`에 넣고 `package.json`과 `package-lock.json`에 적어요. 이름 없이 `npm install`만 치면 적힌 목록대로 다시 받아요.
- `node_modules`는 언제든 다시 만들 수 있고 커서 `.gitignore`에 적어 두고 올리지 않아요. 터미널과 Git 10강에서 `.venv`를 올리지 않은 것과 같아요.

| 할 일 | 파이썬 uv (터미널과 Git 10강) | Node npm (이번 강의) |
| --- | --- | --- |
| 프로젝트 만들기 | `uv init` | `npm init` |
| 목록 파일 | `pyproject.toml` | `package.json` |
| 정확한 버전 기록 | `uv.lock` | `package-lock.json` |
| 받은 코드가 사는 곳 | `.venv` | `node_modules` |
| 패키지 넣기 | `uv add 이름` | `npm install 이름` |
| 목록대로 다시 받기 | `uv sync` | `npm install` |
| 실행 | `uv run main.py` | `npm start` (`scripts`) |
| 언어 버전 적어 두기 | `.python-version` | `.nvmrc` (nvm) |

## 실습

### 1. nvm 설치

Mac은 터미널에 아래 두 줄을 쳐요. 첫 줄은 터미널이 켜질 때 읽는 설정 파일 `~/.zshrc`를 준비해요. 새 Mac에는 이 파일이 없어서, 바로 설치하면 `Profile not found`가 나오고 새 터미널에서도 nvm을 못 찾아요. 파일이 이미 있으면 `touch`는 내용을 바꾸지 않아요. 둘째 줄이 nvm 공식 설치 명령이에요.

```bash
touch ~/.zshrc
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
```

설치가 `~/.zshrc` 맨 아래에 nvm을 불러오는 세 줄을 더해요. 터미널을 닫고 새로 연 뒤 버전을 확인해요.

```bash
nvm -v
```

```
0.42.0
```

Windows는 이름이 같은 다른 프로그램 nvm-windows를 써요. 자바스크립트 1강에서 깐 Node.js가 남아 있으면 그 Node가 먼저 쓰일 수 있어서, 먼저 지우고 설치해요.

```bash
winget uninstall OpenJS.NodeJS.LTS
winget install nvm-windows
```

Git Bash를 닫고 새로 열어 `nvm env`를 쳐요. `Version` 줄에 2로 시작하는 번호가 보이면 끝이에요. 예전에 nvm-windows 1.1.7 이상을 깔아 두었으면 같은 설치 명령이 2.x로 올려 주고, 받아 둔 Node도 옮겨 줘요.

### 2. Node 받고 바꾸기

버전이 두 개 있어야 바꿔 볼 수 있어요. 18을 먼저 받고 26을 받아요.

```bash
nvm install 18
nvm install 26
nvm ls
```

Mac에서는 이렇게 나와요. 아래쪽 이름 목록은 뺐어요. `->`가 지금 쓰는 버전이고, `default`는 새 터미널이 쓸 버전이에요. 26 뒤의 숫자는 받은 날에 따라 달라요.

```
       v18.20.8
->     v26.14.0
default -> 18 (-> v18.20.8)
```

18로 바꾸고 2강에서 칠 명령을 미리 쳐 봐요. `Ok to proceed? (y)`가 나오면 Enter를 눌러요.

```bash
nvm use 18
npm create vite@latest my-cafe -- --template react-ts
```

여러 줄이 나오고 멈춰요. 그 가운데 이 줄이 보이면 3쪽과 같은 오류예요.

```
SyntaxError: The requested module 'node:util' does not provide an export named 'styleText'
```

26으로 바꾸고 버전을 확인해요. 같은 명령을 26에서 다시 치는 일은 2강에서 해요.

```bash
nvm use 26 && node -v && npm -v
```

```
Now using node v26.14.0 (npm v11.21.3)
v26.14.0
11.21.3
```

Mac은 터미널을 새로 열고 `node -v`를 쳐 봐요. 방금 26으로 바꿨는데 `v18.20.8`이 나와요. 처음 받은 18이 default라서 새 터미널은 18로 시작해요. default를 26으로 바꾸고 터미널을 한 번 더 새로 열면 `v26`으로 시작하는 번호가 나와요.

```bash
nvm alias default 26
```

```
default -> 26 (-> v26.14.0)
```

Windows는 `nvm use`로 고른 버전이 새 터미널에도 남아요. 그래서 default를 정하는 단계가 없어요.

### 3. 프로젝트 만들기

```bash
mkdir ~/npm-practice
cd ~/npm-practice
echo 26 > .nvmrc
nvm use
```

```
Found '/Users/haneul/npm-practice/.nvmrc' with version <26>
Now using node v26.14.0 (npm v11.21.3)
```

Windows는 마지막 줄을 `nvm use` 대신 `node -v`로 쳐요. nvm-windows 2.x는 `.nvmrc`가 있는 폴더에서 그 안에 적힌 버전을 저절로 써요.

`npm init`을 치고 질문에 답해요. description은 `우리 카페 연습 프로젝트`, entry point는 `main.js`, author는 내 이름이에요. 나머지는 Enter만 눌러요. npm 11부터 나오는 마지막 질문 `type: (commonjs)`도 Enter예요.

```bash
npm init
```

### 4. 패키지 받고 실행하기

```bash
npm install dayjs
```

```

added 1 package, and audited 2 packages in 482ms

found 0 vulnerabilities
```

`main.js`에 적어요.

```js
const dayjs = require("dayjs");

const today = dayjs("2026-12-07");
const open = today.add(30, "day");

console.log("오늘:", today.format("YYYY-MM-DD"));
console.log("30일 뒤 2호점 오픈:", open.format("YYYY-MM-DD"));
```

`package.json`의 `scripts`에 `"start": "node main.js",` 한 줄을 더하고 저장한 뒤 실행해요.

```bash
npm start
```

```

> npm-practice@1.0.0 start
> node main.js

오늘: 2026-12-07
30일 뒤 2호점 오픈: 2027-01-06
```

### 5. GitHub에 올릴 준비

프로젝트 폴더 맨 위에 `.gitignore`를 만들고 `node_modules`라고 한 줄 적어요. 받은 사람은 아래 세 줄로 켜요. Windows는 첫 줄을 `node -v`로 바꿔 버전만 확인해요.

```bash
nvm use
npm install
npm start
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `nvm -v` | nvm이 깔렸는지 버전으로 봐요. Windows는 `nvm env` |
| `nvm install 26` | 26번대 최신 Node를 받아요 |
| `nvm install --lts` | 오래 고쳐 주는 버전(LTS) 가운데 최신을 받아요. Windows는 `nvm install lts` |
| `nvm ls` | 깔아 둔 버전을 봐요 |
| `nvm use 26` | 이 터미널에서 쓸 Node를 바꿔요. Windows는 새 터미널에도 남아요 |
| `nvm alias default 26` | 새 터미널이 쓸 버전을 정해요 (Mac) |
| `nvm current` | 지금 쓰는 버전을 봐요 (Mac). `node -v`는 둘 다 돼요 |
| `nvm use` | `.nvmrc`에 적힌 버전으로 바꿔요 (Mac). Windows는 폴더에 들어가면 저절로 맞춰져요 |
| `npm init` | 질문에 답해 `package.json`을 만들어요 |
| `npm init -y` | 묻지 않고 기본값으로 만들어요 |
| `npm install dayjs` | 패키지를 받아 `node_modules`에 넣고 `package.json`에 적어요 |
| `npm install` | `package.json`에 적힌 패키지를 다시 받아요 |
| `npm start` | `scripts`의 `start` 명령을 실행해요 |
| `npm run` | `scripts` 목록을 봐요 |
| `npm run 이름` | `scripts`에 적힌 그 이름의 명령을 실행해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `SyntaxError: The requested module 'node:util' does not provide an export named 'styleText'` | Node 18에서 `npm create vite`를 쳤어요 | `node -v`로 보고 `nvm use 26` |
| `zsh: command not found: nvm` (Git Bash는 `bash: nvm: command not found`) | 설치 전부터 열려 있던 터미널이거나, `~/.zshrc`에 nvm을 불러오는 세 줄이 없어요 | 터미널을 닫고 새로 열어요. 그래도 안 되면 `tail -3 ~/.zshrc`로 세 줄이 있는지 봐요. 없으면 바로 아래 줄처럼 해요 |
| `=> Profile not found. Tried ~/.bashrc, ...` | 새 Mac이라 `~/.zshrc`가 없어서, 설치가 세 줄을 적지 못했어요 | `touch ~/.zshrc`를 치고 설치 명령을 다시 쳐요. 끝나면 터미널을 새로 열어요 |
| 새 터미널마다 18로 돌아가요 | default가 처음 받은 18이에요 | `nvm alias default 26` |
| `N/A: version "v20" is not yet installed.` | `.nvmrc`에 적힌 버전을 아직 받지 않았어요 | `nvm install`을 쳐요. 버전을 안 적으면 `.nvmrc`에 적힌 버전을 받아요 |
| Windows에서 `nvm use`만 치면 버전이 안 바뀌어요 | nvm-windows의 `nvm use`는 버전을 꼭 적어야 해요 | `.nvmrc`가 있는 폴더라면 안 쳐도 돼요. `node -v`로 확인해요 |
| `npm error enoent Could not read package.json` | `package.json`이 없는 폴더에서 쳤어요 | `pwd`로 보고 `cd`로 프로젝트 폴더에 들어가요 |
| `npm error Missing script: "dev"` | `scripts`에 그 이름이 없어요 | `npm run`으로 쓸 수 있는 이름을 봐요 |
| `Sorry, name can only contain URL-friendly characters and name can no longer contain capital letters.` | 이름에 대문자나 띄어쓰기를 썼어요 | 소문자와 빼기표로 적어요. 예: `cafe-shop` |
| `Error: Cannot find module 'dayjs'` | `node_modules`가 없어요 | `npm install` |
| `npm error 404  The requested resource 'dayjss@*' could not be found` | 패키지 이름 철자가 틀렸어요 | npmjs.com에서 이름을 찾아 그대로 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           이 챕터의 장 생성
  demo.py          슬라이드에 넣은 nvm, npm 출력을 실제로 실행 (결과는 out/all.json)
  run.py           가상 터미널로 명령을 치고 질문에 답하는 도구
  clean.py         터미널 출력을 화면에 남은 줄로 정리
nvm-npm-slides.html   배포용 HTML
nvm-npm-slides.pdf    슬라이드 PDF
```

- 설치 명령은 2026-12-19에 nvm 공식 README에서 확인한 최신 v0.42.0이에요. `nvm -v` 출력은 0.42.0으로 다시 쳤고, 다른 nvm 출력은 0.42.0에서도 버전 숫자 말고는 같은 줄이 나와요.
- 셸 설정 파일이 하나도 없는 빈 홈 폴더에서 0.42.0 설치 스크립트를 돌리면 `Profile not found`가 나오고 새 zsh에서 nvm을 못 찾아요. `touch ~/.zshrc` 뒤 다시 돌리면 세 줄이 들어가고 `nvm -v`가 0.42.0이에요(2026-12-22 macOS에서 실행).
- 출력은 리눅스(linux-x64)에서 nvm 0.41.0, Node v26.14.0(npm 11.21.3), v22.23.5(npm 10.9.9), v18.20.8(npm 10.8.2)로 실제로 실행해서 옮겼어요. 경로는 `/Users/haneul`로 맞췄어요. Mac에서는 다운로드 파일 이름이 `darwin-arm64`로 나와요.
- 실습 2의 `nvm ls`, 새 터미널의 `node -v`, `nvm alias default 26`은 2026-12-22에 macOS의 빈 홈 폴더에서 nvm 0.42.0으로 다시 쳐서 확인했어요. 그날 `nvm install 26`은 v26.15.1을 받았어요.
- Windows 칸은 [nvm-windows 공식 문서](https://docs.nvm-windows.com/)의 v2.1.0(2026-12-18) 안내대로 적은 명령이고 실행해 보지 않았어요(2026-12-22 확인). 2.x는 관리자 권한이 필요 없고, 기본 방식(shim)에서 `.nvmrc`를 읽어요. winget 이름도 1.x의 `CoreyButler.NVMforWindows`에서 `AuthorSoftware.NVMWindows`로 바뀌었어요.
- create-vite 9.4.0과 vite 8.4.1은 Node `^20.19.0 || >=22.12.0`을 바라요.

공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides nvm-npm-slides.html
node ../tools/export.js slides nvm-npm-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 자바스크립트 12강 · 동기와 비동기](../78-js-async) · [커리큘럼](../README.md) · [다음: React 2강 · Vite로 프로젝트 만들기 →](../81-vite-react)

<!-- /curriculum:nav -->
