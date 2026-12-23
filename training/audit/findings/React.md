# React 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| Node.js와 npm 설치 (`training/80-nvm-npm`) | 일부 | 1 | 1 | 3 | 보강 |
| Vite로 프로젝트 만들기 (`training/81-vite-react`) | 전부 | 0 | 0 | 8 | 유지 |
| 프로젝트 구조 이해하기 (`training/82-react-structure`) | 전부 | 0 | 3 | 4 | 보강 |
| TypeScript 기초 (`training/83-ts-basics`) | 전부 | 1 | 2 | 2 | 보강 |
| Tailwind CSS로 스타일링 (`training/84-tailwind-css`) | 일부 | 1 | 0 | 6 | 보강 |
| 컴포넌트 만들기 (`training/85-react-components`) | 일부 | 0 | 2 | 8 | 보강 |
| props로 데이터 전달하기 (`training/86-react-props`) | 일부 | 0 | 1 | 8 | 보강 |
| 리스트 렌더링 (map) (`training/87-react-lists`) | 일부 | 0 | 2 | 6 | 보강 |
| useState와 useEffect (`training/88-react-state-effect`) | 일부 | 1 | 4 | 7 | 다시 쓰기 |
| 함수를 props로 전달하기 (`training/89-react-function-props`) | 일부 | 0 | 1 | 8 | 보강 |
| 목록 필터링 (filter) (`training/90-react-filter`) | 일부 | 1 | 1 | 3 | 보강 |
| localStorage에 데이터 저장하기 (`training/91-react-localstorage`) | 일부 | 1 | 0 | 9 | 보강 |
| 서버에서 데이터 불러오기 (`training/92-react-fetch`) | 일부 | 2 | 0 | 5 | 보강 |
| 로딩과 오류 상태 처리 (`training/93-react-loading-error`) | 일부 | 1 | 2 | 2 | 보강 |

## Node.js와 npm 설치

`training/80-nvm-npm` · 판정 `보강` · 실행 확인 `일부`

실행 메모: npm init, npm install, npm start, npm run, 오류 다섯 가지, Node 18의 만들기 실패는 작업 폴더에서 돌려 같은 결과를 봤어요. nvm 설치와 버전 바꾸기는 컴퓨터 설정을 건드려서 미실행이고, 공식 저장소 문서와 설치 스크립트의 프로필 찾기 함수로 확인했어요. nvm-windows는 Windows가 없어 미실행이에요.

공통 문제 표시: R1, R2, R3, R4

### 심각 · 80-1 · `training/80-nvm-npm/README.md:78`

- 원문: `` 설치가 `~/.zshrc` 맨 아래에 nvm을 불러오는 세 줄을 더해요 ``
- 문제: `~/.zshrc`가 없는 새 Mac에서는 이 문장이 늘 틀려요. 셸 설정 파일이 하나도 없으면 설치가 세 줄을 더하지 않고 `Profile not found`만 찍어서, 새 터미널을 열어도 `command not found: nvm`이에요. 문제 해결(README:218, 23쪽)이 알려 주는 `tail -3 ~/.zshrc`는 `No such file`로 끝나고, 23쪽의 '없으면 설치 명령을 다시 쳐요'를 따라도 똑같이 실패해서 실습 2로 못 가요. Homebrew의 Next steps를 따라 `~/.zprofile`을 만든 Mac은 그 파일에 줄이 들어가서 nvm은 되고, `~/.zshrc`에 있다는 설명과 확인 명령만 틀려요. 같은 말이 6쪽, 23쪽, quiz e1 해설에도 있어요.
- 근거(실행): nvm v0.42.0 install.sh를 작업 폴더의 가짜 HOME과 NVM_DIR로 끝까지 돌렸어요(SHELL=/bin/zsh). (1) 설정 파일 없음: `=> Profile not found ... Create one of them and run this script again`, 새 `zsh -l -i`에서 `command not found: nvm`, `tail -3 ~/.zshrc`는 `No such file or directory`, 설치를 다시 쳐도 같은 결과. (2) `.zprofile`만 있음: `.zprofile`에 붙고 `nvm -v`는 0.42.0, `~/.zshrc`는 여전히 없음. (3) `.zshrc` 있음: 교안대로 세 줄. (1)에서 `touch ~/.zshrc` 뒤 다시 설치하니 0.42.0이 나왔어요. nvm v0.42.0 README의 macOS 문제 해결도 `.zshrc`는 'none is installed by default'라고 적어요. 앞 강의: 9강 README:89와 8쪽은 Homebrew 설치만 말하고 'Next steps'(`~/.zprofile`에 줄 넣기)는 말하지 않아요. Homebrew install.sh는 2025-06-23(커밋 38a0dc3)부터 Apple Silicon에서 `/etc/paths.d/homebrew`로 PATH를 잡아서, 그 단계를 건너뛰어도 새 터미널에서 brew가 돼요. 확인일 2026-12-22.
- 고칠 방법: 설치 명령 앞에 `touch ~/.zshrc`를 넣어요. 문제 해결 표와 23쪽에 `Profile not found`가 보이면 `touch ~/.zshrc` 뒤 설치 명령을 다시 치라고 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. v0.42.0 설치 스크립트 전체를 빈 HOME에서 돌리니 줄이 하나도 붙지 않아 새 로그인 zsh의 `nvm -v`가 `command not found: nvm`이었고, 23쪽대로 설치를 다시 쳐도 똑같이 실패해서 실습 1에서 막혀요. 새 Mac에는 `~/.zshrc`가 없고, 9강의 Homebrew를 거쳐도 `~/.zprofile`이 생긴다는 보장이 없어서 흔하게 만날 수 있는 조건이에요.

### 큼 · 80-2 · `training/80-nvm-npm/README.md:96`

- 원문: `winget install -e --id CoreyButler.NVMforWindows`
- 문제: Windows 수강생에게 2025년 1월에 멈춘 nvm-windows 1.2.2를 깔게 하고, 그 옛 판의 제약(관리자 권한, `.nvmrc` 안 읽음, default 없음)을 nvm-windows의 특징으로 가르쳐요. 지금 판은 v2이고 셋 다 달라졌어요. 옛 판에서도 구멍이 있어요. README:129와 188의 버전 없는 `nvm use`는 Windows에서 오류로 멈추는데 그 자리에 Windows 안내가 없어서, 학습 목표 3(README:17)을 Windows에서는 할 수 없어요. 같은 내용이 README:92, 113, 246, 11쪽, 12쪽, quiz n3에 있어요.
- 근거(공식문서): nvm-windows 공식 문서(https://docs.nvm-windows.com/install/installers , https://docs.nvm-windows.com/guide/upgrade-from-v1 , https://docs.nvm-windows.com/features/newv2)는 v2.1.0(2026-12-18)을 안내하고 설치 명령은 `winget install nvm-windows`(ID AuthorSoftware.NVMWindows)예요. v2는 관리자 권한이 필수가 아니고 `.nvmrc`를 읽고 alias를 지원해요. winget-pkgs에서 CoreyButler.NVMforWindows는 1.2.2까지만 있고 저자가 옛 ID를 정리하는 PR(442716, 446691)을 냈어요. 1.2.2 소스 nvm.go에는 버전 없이 `nvm use`를 치면 'A version argument is required but missing.'이 나오는 갈래가 있어요. Windows가 없어서 실행은 못 했어요. 확인일 2026-12-22.
- 고칠 방법: `winget install nvm-windows`(v2)로 바꾸고 README:92, 113, 199~200, 246과 11·12쪽, quiz n3을 v2 문서대로 고쳐요. 실제 Windows에서 한 번 돌려 출력도 바꿔요.
- 작업 크기: 중

### 작음 · 80-3 · `training/80-nvm-npm/README.md:102`

- 원문: `nvm install 26`
- 문제: 실습은 26 하나만 받아요. 버전이 하나뿐이라 `nvm use`로 버전이 바뀌는 것도, 새 터미널이 default로 돌아가는 것도, 1파트의 Node 18 실패도 직접 겪지 못해요. 교안의 `nvm ls` 출력에는 18, 22, 26 세 개가 있어서 수강생 화면과도 달라요.
- 근거(원문대조): README 실습 2의 명령은 nvm install 26, nvm ls, nvm use 26, nvm alias default 26뿐이에요. 1파트의 실패는 작업 폴더에 받은 Node 18.20.8로 `npm create vite@latest`를 쳐서 교안과 같은 styleText SyntaxError가 나는 것을 봤어요.
- 고칠 방법: `nvm install 18`을 더해 18로 바꿔 만들기 명령을 실패시켜 보고, 새 터미널에서 `node -v`를 본 다음 26으로 돌아오게 해요.
- 작업 크기: 소

### 작음 · 80-5 · `training/80-nvm-npm/slides/e-nonvm.html:4`

- 원문: `bash: nvm: command not found`
- 문제: Mac 터미널 그림인데 오류 줄은 리눅스 bash 문구예요. Mac 수강생이 보는 `zsh: command not found: nvm`은 화면에 없고 노트와 말로만 있어요. README:218도 bash 문구 하나만 있어서 메시지로 찾기 어려워요.
- 근거(화면): 23쪽 화면에서 프롬프트는 %(zsh)이고 오류 줄은 bash로 시작해요.
- 고칠 방법: 화면과 문제 해결 표에 `zsh: command not found: nvm`을 같이 적어요.
- 작업 크기: 소

### 작음 · 80-4 · `training/80-nvm-npm/slides/scripts.html:12`

- 원문: `어느 프로젝트든 npm start로 켜요`
- 문제: `scripts`에 `start`가 없는 프로젝트에서는 틀린 말이에요. 바로 다음 강의에서 만드는 my-cafe가 그래요. 28쪽 노트의 '어떤 Node 프로젝트를 받아도 이 세 줄로 시작해요'도 같아요. 같은 강의 25쪽과 28쪽 노트 뒷부분은 `npm run`으로 이름부터 보라고 바르게 말해요.
- 근거(실행): create-vite 9.4.2로 만든 my-cafe에서 `npm start`를 치니 `npm error Missing script: "start"`가 나왔어요.
- 고칠 방법: '이름은 프로젝트마다 달라서 npm run으로 먼저 봐요'로 바꿔요.
- 작업 크기: 소

## Vite로 프로젝트 만들기

`training/81-vite-react` · 판정 `유지` · 실행 확인 `전부`

실행 메모: create-vite 9.4.2로 만들기 질문, 폴더 구조, 설치, 개발 서버, HMR, lint(Oxlint와 ESLint), 포트 겹침, 같은 프로젝트 두 번 켜기, 이름 겹침, 질문 없이 만들기를 돌려 봤어요. 포트는 5173 대신 맡은 범위를 썼어요. Oxlint 규칙 수와 속도 배수는 다시 재지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 작음 · 81-3 · `training/81-vite-react/README.md:141`

- 원문: `` 서버를 켜 둔 채 `src/App.tsx`의 `Get started`를 `우리 카페`로 바꾸고 저장하면 ``
- 문제: 홈 폴더 터미널에서 시작한 뒤 바로 `src/App.tsx`를 고치라고 해요. VS Code에서 `my-cafe` 폴더를 여는 단계가 README 실습에 없어요.
- 근거(원문대조): README:22~141을 처음부터 읽었어요. File > Open Folder는 나오지 않아요.
- 고칠 방법: `npm install` 앞에 File > Open Folder로 `my-cafe`를 연다는 한 줄을 넣어요.
- 작업 크기: 소

### 작음 · rk-3-vite-5 · `training/81-vite-react/README.md:185`

- 원문: `` `sh: vite: command not found` (리눅스는 `sh: 1: vite: not found`) ``
- 문제: Windows 수강생은 npm이 cmd.exe로 스크립트를 돌려서 "'vite' is not recognized as an internal or external command"를 봐요. 표에서 같은 글자를 못 찾아요. 27쪽 슬라이드도 맥과 리눅스 메시지만 있어요.
- 근거(추론): 맥에서는 node_modules 없이 npm run dev를 쳐서 표의 메시지를 그대로 봤어요. Windows 메시지는 돌려 보지 못했고 npm이 Windows에서 cmd.exe를 쓴다는 점으로 판단했어요.
- 고칠 방법: 표의 같은 칸에 Windows 메시지를 하나 더 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 81-5 · `training/81-vite-react/README.md:212`

- 원문: `- - Oxlint는 AI 에이전트 환경 변수가 있으면`
- 문제: 목록 표시가 두 번 들어가 목록 안에 빈 목록이 하나 더 생겨요. 접힌 강사용 절이에요.
- 근거(원문대조): README:212 원문이에요.
- 고칠 방법: 앞의 `- `를 하나 지워요.
- 작업 크기: 소

### 작음 · 81-1 · `training/81-vite-react/practice.json:36`

- 원문: `.gitignore .oxlintrc.json README.md index.html package.json`
- 문제: 재생형 실습은 '수업에서 실제로 나온 화면'이라고 안내하는데 손으로 고친 줄이 섞여 있어요. `ls my-cafe`는 점으로 시작하는 파일을 보여 주지 않아요. lint 출력(93~100줄)은 README와 달리 줄여 적었고, 132줄의 ENOENT 메시지도 실제 줄과 달라요. 144줄의 `sh: 1: vite: not found`는 리눅스 문구라 Mac 수강생 화면과 달라요.
- 근거(실행): create-vite 9.4.2로 만든 폴더에서 `ls my-cafe`를 치니 숨은 파일은 나오지 않았어요. package.json이 없는 폴더의 `npm run dev`는 `npm error enoent Could not read package.json: Error: ENOENT: no such file or directory, open ...`을 찍었어요. `npm run lint`는 앞뒤 줄과 밑줄까지 나왔어요.
- 고칠 방법: `ls -a my-cafe`로 바꾸거나 숨은 파일을 빼고, lint와 ENOENT 줄은 실제 출력으로 바꿔요. vite를 못 찾는 줄은 Mac 문구를 먼저 보여 줘요.
- 작업 크기: 소

### 작음 · rk-3-vite-2 · `training/81-vite-react/slides/lint-why.html:12`

- 원문: `실행해서는 안 보이는 실수를 저장하기 전에 미리 알려 줘서`
- 문제: 저장하기 전에 알려 준다고 읽고 저장하지 않은 채 npm run lint를 치면 아무 경고도 안 나와요. 검사기는 저장된 파일을 읽어요.
- 근거(실행): README 145번째 줄은 "한 줄 넣고 저장한 뒤 쳐요"라고 적었고, 저장한 파일로 npm run lint를 돌렸을 때만 경고가 나왔어요.
- 고칠 방법: "화면을 열어 보기 전에 미리 알려 줘서"로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 81-2 · `training/81-vite-react/slides/pkg.html:14`

- 원문: `번역기 vite와 typescript`
- 문제: typescript를 번역기라고 불러요. 이 프로젝트에서 번역은 Vite가 하고 typescript는 타입 검사만 해요. 4강은 'Vite는 타입을 지우기만 하고 검사는 tsc가 해요'라고 가르쳐서 두 강의가 다르게 말해요.
- 근거(원문대조): 만든 프로젝트의 tsconfig.app.json 16줄이 `"noEmit": true`라서 tsc는 JS를 만들지 않아요. 83강 26쪽 노트와 대조했어요.
- 고칠 방법: '번역기 vite, 타입 검사기 typescript, 실수 검사기 oxlint'로 나눠요. 같은 장 노트도 고쳐요.
- 작업 크기: 소

### 작음 · 81-4 · `training/81-vite-react/slides/x-friend.html:21`

- 원문: `package-lock.json만 있어요`
- 문제: 30쪽 문장은 받은 폴더에 package.json과 package-lock.json만 있다고 하는데 옆 목록에는 src, index.html 같은 파일도 있어요. 노트는 '개수가 28개가 아니라 조금 다른데'라고 하는데 화면의 출력은 28 packages예요.
- 근거(화면): 30쪽 화면과 노트를 나란히 봤어요.
- 고칠 방법: 'node_modules만 없어요'로 바꾸고, 노트의 개수 설명은 지워요.
- 작업 크기: 소

### 작음 · rk-3-vite-1 · `training/81-vite-react/slides/x-oneshot.html:9`

- 원문: `기본값으로 답한 것과 같아요`
- 문제: 질문 세 개를 기본값으로 답하면 Oxlint, DevTools 없음, 설치 안 함이라고 읽혀요. 그런데 직접 질문을 받으면 세 번째 "Install with npm and start now?"는 처음부터 Yes에 놓여 있어서, 기본값이 No라고 외운 수강생은 Enter만 치고 설치와 서버 시작이 바로 일어나는 걸 봐요. 같은 말이 10번째 줄 노트와 quiz.json 189, 196번째 줄에도 있어요.
- 근거(원문대조): create-vite 9.4.0 소스를 npx 캐시에서 읽었어요. 세 번째 질문의 처음 값은 질문을 받을 때 Yes이고 --no-interactive를 붙이면 false예요. 14쪽 슬라이드도 Yes라고 적었어요. 명령은 실행하지 않았어요.
- 고칠 방법: "질문에 Oxlint, No, No로 답한 것과 같아요"로 고치고, 문제의 "기본값(Oxlint, No, No)"도 같이 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 프로젝트 구조 이해하기

`training/82-react-structure` · 판정 `보강` · 실행 확인 `전부`

실행 메모: 소스 보기와 Elements 차이, 다섯 줄로 바꾸기, 카페 첫 화면, 탭 이름, 빌드, 포트 바꾸기, 오류 여섯 가지를 Vite 8.4.5와 Chromium으로 돌려 봤어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · rx-1-82-react-structure-1 · `training/82-react-structure/README.md:158`

- 원문: `4~5번을 마친 뒤라면 파일 이름 뒤의 글자와 크기가 달라요`
- 문제: 실습을 순서대로 하면 6번은 반드시 4~5번을 마친 뒤예요. 그때는 이름과 크기만 다른 것이 아니라 줄 수가 달라요. `20 modules`가 `17 modules`가 되고, react.svg, vite.svg, hero.png 세 줄이 아예 나오지 않아요. 새 App.tsx가 그림을 import하지 않아서예요. 수강생은 그림 세 개가 빠진 이유를 어디서도 못 읽어요. 15쪽에서 배운 "import한 그림만 dist에 들어간다"를 확인할 좋은 장면인데 놓쳐요.
- 근거(실행): 81강을 끝낸 my-cafe에서 README 3~5번을 그대로 하고 `npm run build`를 쳤어요(Vite 8.4.5). `✓ 17 modules transformed.`와 index.html, css, js 세 줄만 나왔어요. 템플릿 그대로일 때는 20 modules와 그림 세 줄이 적힌 대로 나왔어요.
- 고칠 방법: 158줄에 4~5번을 마친 뒤의 실제 출력(17 modules, 파일 세 줄)을 싣고, 그림 세 줄이 사라진 것은 App.tsx가 더는 import하지 않아서라고 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 큼 · 82-1 · `training/82-react-structure/quiz.json:76`

- 원문: `` `App.css`는 `App.tsx`에서 불러 App 안의 모양을 꾸며요 ``
- 문제: '어떤 범위를 꾸미나요?'의 정답과 해설이 `App.css`는 App 안의 모양을 맡는다고 해서, import한 파일이 적용 범위를 정하는 것처럼 읽혀요. 실제 범위는 선택자가 정해요. 같은 강의의 '직접 해 보기'는 반대로 App 밖 문단도 바뀐다고 가르치는데, README:56, 14쪽 제목과 노트에는 그 말이 없어서 탭을 건너뛴 수강생은 '#root 안만'이라고 잘못 예측해요.
- 근거(실행): 준비된 my-cafe(Vite 8.4, React 19.3.1)에서 `#root` 밖에 문단 두 개를 두고 App.css에 `p { color: blue }`, `.vip { color: red }`를 넣어 Chromium으로 쟀어요. 안 문단과 밖 문단이 모두 rgb(0, 0, 255), 밖의 `.vip`는 rgb(255, 0, 0)이에요. 사이트의 82강 화면에서 탭 순서는 개념, 직접 해 보기, 실습, 바로 쳐 보기, 확인 문제, 찾아보기예요. '직접 해 보기'의 제목은 'App.css는 어디까지 적용될까?'이고 2단계 설명이 '파일을 App에서 불러왔어도 두 문단의 색이 바뀌어요'예요. 템플릿 App.css의 선택자(`.counter`, `.hero`, `#center` 등)와 실습 4의 `.cafe`는 App 안의 요소에만 맞고, 5강 실습은 App.css import를 지우고 Tailwind로 꾸며요(84강 README:105). 확인일 2026-12-22.
- 고칠 방법: 문제를 '무엇을 적어 두는 파일인가요?'로 바꾸고, 해설에 '적용 범위는 파일이 아니라 선택자가 정해요. App.css에 p를 적으면 페이지의 모든 p가 바뀌어요'를 넣어요. README:56과 14쪽에도 같은 한 줄을 더해요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. App.css의 `p` 규칙이 `#root` 밖 문단까지 파랗게 바꾸는 것을 확인해서, 범위를 'App 안'이라고 묻고 답하는 문장은 오해를 만들어요. 다만 확인 문제보다 앞에 있는 '직접 해 보기' 탭이 이 오해를 정면으로 바로잡고 템플릿과 실습 코드에서는 어긋나는 결과가 나오지 않아서, 심각이 아니라 본문과 실습이 서로 다르게 말하는 구멍이에요.

### 큼 · rx-1-82-react-structure-2 · `training/82-react-structure/slides/enoexport.html:12`

- 원문: `마지막 줄에 export default App을 되살리면 돌아와요`
- 문제: `export default App`을 지웠다가 되살리고 저장해도 화면은 하얀 채로 남아요. 새로고침(F5)을 눌러야 돌아와요. 7쪽에서 "새로고침 없이 바뀐다"고 배운 뒤라, 수강생은 되살린 코드가 아직 틀렸다고 생각하기 쉬워요. 문제 해결 표(README.md:182)도 "마지막 줄을 되살려요"까지만 적었어요. 또 이 강의의 5줄짜리 App.tsx로 하면 지우고 저장해도 화면이 비지 않고 Console에 `[vite] Failed to reload /src/App.tsx`가 나오며, 적힌 빈 화면과 SyntaxError는 새로고침한 뒤에 나와요.
- 근거(실행): Vite 8.4.5 개발 서버(5900)와 headless Chromium에서 지우고 저장 → 되살리고 저장 → 새로고침을 했어요. 카페 App과 템플릿 App은 지우자마자 #root가 비었고, 되살려 저장한 뒤 4초가 지나도 빈 채였으며, 새로고침해야 돌아왔어요(중간에 F5를 누르든 안 누르든 같음). 5줄 App은 지운 뒤에도 화면이 그대로였고, 새로고침해야 비면서 SyntaxError가 나왔으며, 그 상태에서는 되살려도 다시 새로고침해야 돌아왔어요.
- 고칠 방법: 노트와 182줄에 "되살린 뒤 새로고침(F5)해요. 파일을 불러오다 멈춘 페이지는 저장만으로 다시 그려지지 않아요"를 더하고, 지울 때도 새로고침하면 SyntaxError가 보인다고 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 82-4 · `training/82-react-structure/practice.json:87`

- 원문: `` Scripts available in my-cafe@0.0.0 via `npm run-script`: ``
- 문제: 재생형 실습의 출력이 실제와 달라요. `npm run`은 'via `npm run`'이라고 찍어요. `cat index.html`(45~55줄)은 favicon과 viewport 두 줄이 빠졌고, 162줄의 ENOENT 줄도 줄여 적었어요. 안내 문구는 '수업에서 실제로 나온 화면'이라고 말해요.
- 근거(실행): npm 11.21.3으로 my-cafe에서 `npm run`과 `cat index.html`을, package.json이 없는 폴더에서 `npm run dev`를 쳐서 비교했어요.
- 고칠 방법: tools의 실제 출력으로 다시 채워요. 줄였다면 줄였다는 표시를 넣어요.
- 작업 크기: 소

### 작음 · 82-3 · `training/82-react-structure/slides/recap.html:9`

- 원문: `main.tsx의 !, 타입 표기, 빨간 줄 오류`
- 문제: 느낌표(`getElementById('root')!`)를 4강에서 배운다고 세 번 예고하는데(9쪽 화면과 노트, 29쪽 화면과 노트) 4강은 느낌표를 다루지 않아요. 9쪽에 '꼭 있어요라고 알리는 표시'라는 한 줄 뜻은 있어요.
- 근거(원문대조): 83강 README와 슬라이드 32장, 퀴즈, 실습을 끝까지 읽고 80~94강에서도 찾아봤어요. 이 느낌표를 설명하는 곳이 없어요.
- 고칠 방법: 4강 16쪽('없을 수도 있는 값')에 `!`를 한 줄로 넣거나, 3강의 예고를 지워요.
- 작업 크기: 소

### 작음 · 82-2 · `training/82-react-structure/slides/smallest.html:3`

- 원문: `App.tsx를 세 줄로 바꾸면`
- 문제: 화면과 노트의 수가 달라요. 7쪽 제목은 세 줄, 화면 코드와 README:91은 다섯 줄이에요. 9쪽 노트는 main.tsx가 '아홉 줄이 전부'라고 하는데 화면은 10줄이에요. 7쪽 노트는 '글자가 왼쪽 위에' 붙었다고 하는데 화면과 14쪽 노트는 가운데예요.
- 근거(실행): 다섯 줄로 바꿔 Chromium으로 여니 h1의 text-align이 center였어요. 새로 만든 main.tsx는 10줄이에요.
- 고칠 방법: 제목을 '다섯 줄로', 9쪽 노트를 '열 줄', 7쪽 노트를 '위쪽 가운데'로 맞춰요.
- 작업 크기: 소

### 작음 · rx-1-82-react-structure-5 · `training/82-react-structure/slides/why.html:11`

- 원문: `가운데 큰 글씨 Get started를 우리 카페로 바꾸고 싶어요`
- 문제: 81강 실습에서 이미 `src/App.tsx`의 `Get started`를 `우리 카페`로 바꿨어요. 순서대로 온 수강생의 화면에는 Get started가 없고, 어느 파일을 고치는지도 벌써 알아요. "이 글자는 어디서 왔을까요?"라는 첫 질문이 힘을 잃어요.
- 근거(원문대조): 81강 README:141과 대조했어요. 81강까지 마친 폴더로 시작하니 h1이 "우리 카페"였어요.
- 고칠 방법: "지난 강의에서 App.tsx의 글자를 바꿨는데, index.html에는 그 글자가 없어요. 어떻게 화면에 나올까요?"로 시작해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## TypeScript 기초

`training/83-ts-basics` · 판정 `보강` · 실행 확인 `전부`

실행 메모: 슬라이드 코드 26개를 TypeScript 7.0.2와 7.1.2의 tsc, Node 26.14.0으로 돌려 오류 위치와 문구, 출력이 같은 것을 봤어요. my-cafe의 dev와 build 차이도 돌렸어요. VS Code의 말풍선 모양은 그림이라 확인하지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 83-1 · `training/83-ts-basics/README.md:223`

- 원문: `` 빨간 줄부터 고치고 `npx tsc --noEmit`으로 확인해요 ``
- 문제: 이 명령은 파일 이름이 빠져서 아무것도 검사하지 않아요. 이 칸은 `npm run dev`도 원인으로 들고 있어서 my-cafe에서 치게 되는데, 그러면 타입 오류가 있어도 조용히 끝나요. 이 강의는 '조용하면 통과예요'(README:113, 8쪽)라고 가르치니 수강생은 오류가 없다고 잘못 판단해요. `~/ts-basics`에서 치면 검사 대신 tsc 도움말이 나와요. quiz r2 해설(quiz.json:56)도 같은 명령을 적어요.
- 근거(실행): App.tsx에 `const shop: string = 1004`를 넣은 my-cafe에서 `npx tsc --noEmit`은 출력 없이 종료 코드 0이었어요. 같은 상태에서 `npx tsc -b`와 `npm run build`는 `src/App.tsx(9,9): error TS2322`를 냈어요. 맨 위 tsconfig.json이 `"files": []`와 references만 있어서예요. ts-basics에서는 'tsc: The TypeScript Compiler'로 시작하는 도움말이 나왔어요(TypeScript 7.1.2). 확인일 2026-12-22.
- 고칠 방법: '`~/ts-basics`에서는 `npx tsc --noEmit main.ts`, React 프로젝트에서는 `npx tsc -b`나 `npm run build`로 확인해요'로 나눠 적어요. quiz r2 해설에도 `main.ts`를 붙여요.
- 작업 크기: 소
- 재확인: 심각 그대로. 교안 버전 TypeScript 7.0.2에서 오류를 넣은 my-cafe에 `npx tsc --noEmit`을 치면 출력 없이 종료 코드 0이라, 이 강의가 가르친 '조용하면 통과'와 만나 오류가 없다고 잘못 판단해요. `~/ts-basics`에서는 오류를 고치기 전에도 뒤에도 도움말 144줄과 종료 코드 1만 나와서 확인이 되지 않아요.

### 큼 · 83-2 · `training/83-ts-basics/practice.json:35`

- 원문: `Size 타입을 \"S\" | \"M\" | \"L\"로 정하고 사이즈별 추가금을 계산해 봐요.`
- 문제: '바로 쳐 보기' 여섯 칸은 타입을 지우고 실행만 해요. 이 강의의 핵심은 틀린 값을 실행 전에 잡는 것인데, 칸에서 타입을 어겨도 빨간 줄도 오류도 안내도 없이 결과가 나와요. 여섯 칸의 목표도 모두 맞는 코드를 실행하는 것이라 오류 메시지를 읽는 연습(목표 6)이 없어요. 칸이 검사를 안 한다는 말도 화면에 없어요.
- 근거(실행): 공개 사이트의 이 강의에서 직접 고쳐 실행했어요. `const price: number = "사천오백"`은 '첫 가격: 사천오백', `const sizes: Size[] = ["S", "M", "XL"]`은 '사이즈 XL: 4500원'이 나왔고 오류 칸은 비어 있었어요. ReactCell.tsx는 sucrase의 typescript 변환만 써서 타입을 지워요. 확인일 2026-12-22.
- 고칠 방법: 칸 위에 '여기서는 타입을 지우고 실행만 해요. 검사는 VS Code와 npx tsc가 해요'를 적어요. 틀린 코드와 실제 tsc 출력을 보여 주고 고칠 곳을 고르는 칸(재생형)을 두세 개 더해요.
- 작업 크기: 중

### 큼 · rx-1-83-ts-basics-1 · `training/83-ts-basics/slides/emit.html:13`

- 원문: `생긴 main.js는 지워도 돼요`
- 문제: 10쪽은 `npx tsc main.ts`로 만든 main.js를 main.ts 옆에 놓고 비교하라고 해요. 그대로 VS Code에서 main.js를 열면, 멀쩡하던 main.ts의 addShot에 `Duplicate function implementation. ts(2393)` 빨간 줄이 생겨요. 다음 장처럼 `let price`가 있으면 `Cannot redeclare block-scoped variable 'price'.`가 나와요. main.js 탭을 닫으면 사라져요. "빨간 줄은 내 코드가 틀린 곳"이라고 배운 직후인데 이유가 어디에도 없고, 문제 해결 표(README.md:229)는 이 메시지를 "브라우저에 이미 있는 이름"이라며 이름을 바꾸라고 해서 엉뚱한 곳을 고치게 돼요.
- 근거(실행): 설치된 VS Code 1.151.1에 든 TypeScript 6.0.3 tsserver를, 확장 코드에서 읽은 기본 옵션(strict true, 폴더마다 프로젝트 하나)으로 켜고 두 파일을 열었어요. main.ts만 열면 빨간 줄 없음, main.js도 열면 1:10 ts(2393), main.js를 닫으면 다시 없음이었어요. `let price` 파일은 1:5 ts(2451)이었어요. VS Code 창에서 직접 보지는 않았어요.
- 고칠 방법: 10쪽 화면과 노트에 "main.js를 열어 두면 같은 이름이 두 번 있다고 main.ts에 빨간 줄이 생겨요. 비교가 끝나면 main.js를 지워요"를 넣고, README 229줄의 원인에 "같은 폴더의 main.js가 열려 있어요 → main.js를 지워요"를 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 83-4 · `training/83-ts-basics/README.md:222`

- 원문: `` `npx tsc`가 TypeScript를 못 찾아요 ``
- 문제: 설치하지 않은 폴더에서 실제로 보이는 문구가 표에 없어요. 이때 npx는 이름이 같은 다른 패키지 tsc를 받아 실행해서, 수강생은 '못 찾아요'가 아니라 엉뚱한 안내를 봐요. 30쪽 표도 'npx tsc가 안 돼요'라고만 적어요.
- 근거(실행): TypeScript를 설치하지 않은 폴더에서 `npx tsc -v`를 치니 'This is not the tsc command you are looking for'가 나왔어요(tsc@2.0.4).
- 고칠 방법: 메시지 칸에 `This is not the tsc command you are looking for`를 적어요.
- 작업 크기: 소

### 작음 · 83-3 · `training/83-ts-basics/slides/e-dev.html:9`

- 원문: `Found 1 error in src/App.tsx:9`
- 문제: 화면대로 `const shop: string = 1004` 한 줄만 더하면 오류가 두 개 나와요. h1 글자를 `{shop}`으로 바꿨다는 말은 노트에만 있어요.
- 근거(실행): 템플릿 App.tsx에 그 줄만 넣고 `npm run build`를 치니 TS2322와 TS6133('shop' is declared but its value is never read)이 같이 나왔어요. h1을 {shop}으로 바꾸면 하나만 나왔어요.
- 고칠 방법: 화면 코드에 `<h1>{shop}</h1>` 줄을 같이 보여 줘요.
- 작업 크기: 소

## Tailwind CSS로 스타일링

`training/84-tailwind-css` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Tailwind 4.3.5를 my-cafe에 넣고 첫 제목, 기본 모양 지우기, 여백, 카드, hover, 품절, 실수 다섯 가지를 Chromium의 계산된 값으로 쟀고 빌드 CSS도 봤어요. 모두 교안과 같았어요. 공식 문서 검색창과 Tailwind Play 화면은 열어 조작하지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 84-1 · `training/84-tailwind-css/practice.json:11`

- 원문: `클래스를 바꿔 보며 화면 변화를 확인해요.`
- 문제: '바로 쳐 보기'에는 Tailwind가 없고 손으로 고른 클래스 74개만 들어 있어요. 이 강의가 가르치는 이름을 넣으면 절반 넘게 아무 일도 일어나지 않아요(`text-3xl`, `text-amber-900`, `text-amber-700`, `p-10`, `max-w-sm`, `rounded-2xl`, `shadow-md`, `text-center`, `hover:bg-amber-100` 등). 이 강의는 '이름이 틀리면 조용히 무시돼요'(25쪽)라고 가르쳐서, 수강생은 맞게 적고도 철자를 틀린 줄 알아요. 클래스를 뺀 h1도 32px 굵은 글자로 나와 10쪽과 quiz w3의 설명과 반대예요. 안내 문구는 없어요. 예제도 본문과 다른 이름(`rounded-lg`, `max-w-md`)을 쓰고, 본문에서 안 다룬 `flex`, `gap-3`이 나와요.
- 근거(실행): ReactCell.tsx의 MINI_UTILS, tools/tw84.cjs, 2026-12-22
- 고칠 방법: 실습 칸에 Tailwind를 실제로 돌리거나(@tailwindcss/browser의 용량을 먼저 확인), 이 강의가 가르치는 이름과 기본 모양 지우기를 미니 CSS에 넣어요. 못 하면 칸 위에 쓸 수 있는 이름 목록과 Tailwind Play 링크를 적어요.
- 작업 크기: 중
- 재확인: 큼에서 심각으로 바꿈. 주 세션이 칸의 CSS와 화면을 확인했어요. 칸은 클래스를 바꿔 보라고 안내하는데, 본문이 가르친 text-3xl과 text-amber-900이 MINI_UTILS에 없고 태그 기본 모양을 지우는 규칙도 없어요. 배운 대로 바꾸면 학습 목표 3번과 반대되는 결과를 봐요. 처음 그대로 실행하면 정상이에요.

### 작음 · 84-4 · `training/84-tailwind-css/README.md:28`

- 원문: `https://tailwindcomponents.com/cheatsheet/`
- 문제: 치트시트 주소가 다른 회사 사이트로 옮겨졌어요. 열면 유료 상품 안내가 먼저 나와서 18쪽 그림을 보고 찾아간 수강생이 잘못 왔다고 느끼기 쉬워요. 목록에는 v4에서 이름이 바뀐 `bg-gradient-to-`가 남아 있고 새 이름 `bg-linear-to-`는 없어요.
- 근거(실행): Chromium으로 여니 https://www.creative-tim.com/twcomponents/cheatsheet/ 로 넘어갔어요. 페이지 안에 bg-gradient-to는 있고 bg-linear-to는 없었어요. 확인일 2026-12-22.
- 고칠 방법: 주소를 바뀐 곳으로 고치거나 치트시트를 빼고 공식 문서와 Play 둘만 남겨요. 18쪽과 32쪽도 맞춰요.
- 작업 크기: 소

### 작음 · rx-2-tailwind-css-6 · `training/84-tailwind-css/README.md:139`

- 원문: `<main className="min-h-screen bg-amber-50 p-10">`
- 문제: min-h-screen이 완성 코드마다 나오는데 README, 슬라이드 본문, 노트, 치트시트 어디에도 무슨 뜻인지 없어요. 실습 칸 s3, s4에는 flex items-center justify-between, flex-col gap-3도 설명 없이 나와요. flex와 grid 이름은 scope에서 이 강의 밖으로 정한 것이에요.
- 근거(원문대조): README와 slides/*.html에서 min-h-screen을 찾으면 코드 줄에만 나와요. practice.json 43줄의 목표가 flex-col과 gap-3을 설명 없이 써요.
- 고칠 방법: min-h-screen은 "화면 높이만큼 바탕색을 채워요"라고 한 줄 적고, 실습 칸은 배운 이름(mt-4 등)으로 바꾸거나 flex 이름을 한 줄로 풀어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rx-2-tailwind-css-5 · `training/84-tailwind-css/README.md:155`

- 원문: `6강에서 이 카드를 컴포넌트로 나눠요.`
- 문제: 6강에서 카드를 컴포넌트로 나눈다고 약속하는데, 6강은 담기 버튼과 머리말, 목록, 꼬리말만 나누고 카드는 그대로 둬요. 카드는 7강(props)에서 나눠요. 같은 말이 30쪽 노트(MenuCard 컴포넌트로 떼어 내서), 31쪽 "다음 85", 22쪽, 확인 문제 c2와 m2에도 있어요.
- 근거(원문대조): training/85-react-components/README.md 259줄 "메뉴 카드는 컴포넌트로 만들지 않고", 86 README 3줄 "6강에서 … 메뉴 카드는 컴포넌트로 만들지 않았어요"와 대조했어요.
- 고칠 방법: "6강에서 버튼과 구역을 컴포넌트로 나누고, 7강에서 카드까지 나눠요"로 모든 자리를 맞춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 84-2 · `training/84-tailwind-css/README.md:157`

- 원문: `` 품절 카드는 `border-gray-200 bg-gray-100`으로 흐리게 하고 ``
- 문제: 원래 있던 `bg-white`, `border-amber-200`을 지우라는 말이 없어요. 더하기만 하면 배경이 흰색 그대로예요. 26쪽에서 가르친 '같은 속성 이름 둘' 함정을 실습이 그대로 밟게 해요. 29쪽의 가격 색 `text-gray-400`과 그림자 빼기도 README에는 없어요.
- 근거(실행): `bg-white`와 `bg-gray-100`을 같이 적고 빌드한 CSS에서 `.bg-white`가 `.bg-gray-100`보다 뒤에 있어서 흰색이 이겨요(Tailwind 4.3.5).
- 고칠 방법: '`border-amber-200 bg-white shadow-md`를 `border-gray-200 bg-gray-100`으로 바꾸고'로 고치고, 완성한 품절 카드 코드를 붙여요.
- 작업 크기: 소

### 작음 · rx-2-tailwind-css-4 · `training/84-tailwind-css/slides/tools.html:4`

- 원문: `padding: 8px`
- 문제: 공식 문서 그림이 p-2 옆에 padding: 8px, p-4 옆에 padding: 16px이라고 적힌 표예요. 지금 문서의 표는 p-<number>와 padding: calc(var(--spacing) * <number>); 한 줄이에요. 수강생이 문서를 열면 8px이라는 글자가 없어서 어디를 봐야 하는지 몰라요. 문서에서 찾는 방법은 이 강의의 목표예요.
- 근거(공식문서): https://tailwindcss.com/docs/padding (2026-12-22 확인). 표 첫 줄이 p-<number> / padding: calc(var(--spacing) * <number>); 예요.
- 고칠 방법: 그림을 지금 문서 모양으로 바꾸고, "<number> 자리에 6을 넣으면 4px × 6 = 24px"로 읽는 법을 한 줄 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 84-3 · `training/84-tailwind-css/slides/xcard.html:7`

- 원문: `+ text-2xl font-bold`
- 문제: 28쪽의 단계별 목록대로 붙이면 그림과 다르게 나와요. 3단계 그림의 메뉴 이름은 갈색이고 가격은 더 큰데, 목록에는 `text-amber-900`과 `text-lg`가 없어요.
- 근거(원문대조): 28쪽 화면과 tools/scenes.js 6~7줄(`text-2xl font-bold text-amber-900`, `mt-2 text-lg text-amber-700`)을 대조했어요.
- 고칠 방법: 3단계 목록에 `text-amber-900`과 `text-lg`를 더해요.
- 작업 크기: 소

## 컴포넌트 만들기

`training/85-react-components` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 5강 끝 코드에서 시작해 README 1~5번을 모두 Vite 8.4.5, React 19.3.1, TS 7.0.2, Tailwind 4.3.5에서 켜고 Chromium으로 봤어요. 21~27쪽 오류 일곱 가지는 저장 직후와 새로고침 뒤를 따로 봤고, 실습 칸 다섯 개도 실행했어요. 28~30쪽 코드는 따로 치지 않았어요(실습 칸 s1, s4가 비슷한 내용이에요).

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 큼 · rx-2-react-components-2 · `training/85-react-components/practice.json:19`

- 원문: `OrderButton의 배경색(bg-blue-600)이나 글자를 한 곳만 고쳐`
- 문제: 실습 칸은 버튼 배경색을 바꿔 보라고 해요. 그런데 이 강의가 버튼에 쓴 색(bg-green-700, bg-amber-700, bg-amber-900)은 칸에 없어요. 7쪽처럼 bg-green-700으로 바꾸면 버튼 세 개가 모두 연한 회색 바탕에 흰 글자가 되어 글자가 거의 안 보여요. 오류도 안내도 없어서, 맞게 고친 수강생이 코드를 망가뜨렸다고 생각해요. 84강 실습 칸과 같은 원인(사이트가 Tailwind 대신 손으로 적은 CSS를 씀)이에요.
- 근거(실행): 사이트 미리보기(4178)의 85강 두 번째 칸에서 bg-blue-600을 bg-green-700으로, px-4를 px-5로 바꿔 실행했어요. 버튼 셋 모두 backgroundColor=rgb(239, 239, 239), color=rgb(255, 255, 255), paddingLeft=6px이었어요. bg-green-600은 rgb(22, 163, 74)로 됐어요. my-cafe에서는 bg-green-700이 초록이에요.
- 고칠 방법: 실습 칸에 진짜 Tailwind CSS를 넣거나, 목표 글에 되는 색을 적어요(예: bg-green-600, bg-red-500으로 바꿔 봐요).
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 큼 · 85-1 · `training/85-react-components/slides/enoexport.html:3`

- 원문: `export default를 빠뜨리면 화면이 하얗게 비어요`
- 문제: 이 강의는 개발 서버를 켜 둔 채 저장하며 따라 해요(README:82). 그 순서로 `export default`를 빠뜨리거나 중괄호 짝을 틀리면 화면은 하얘지지 않고 고치기 전 화면이 그대로 남아요. 새로고침해야 하얘져요. 23쪽 노트, 24쪽 노트(ebraces.html:16), 31쪽 표(trouble.html), README:233 모두 "화면이 하얘요"라고만 적었어요. 수강생은 화면이 멀쩡해서 저장이 안 됐거나 문제가 없다고 생각하고, 문제 해결 표에서도 자기 증상을 못 찾아요.
- 근거(실행): README 4번까지 만든 my-cafe(Vite 8.4.5, React 19.3.1)를 켜 두고 저장만 했어요. OrderButton의 export default를 지움: 화면 그대로, Console은 `[vite] ReferenceError: require is not defined`와 `[vite] Failed to reload /src/components/OrderButton.tsx`. Footer와 Header의 중괄호 짝을 틀림: 화면 그대로, Console은 `[vite] SyntaxError: ... does not provide an export named ...`. 셋 다 새로고침한 뒤에야 빈 화면과 `does not provide an export named` 오류가 나왔어요. 교안의 Vite 8.4.1에서는 돌려 보지 않았어요.
- 고칠 방법: 23쪽을 "저장하면 화면은 그대로고 Console에 Failed to reload가 떠요. 새로고침하면 하얗게 비어요" 두 장면으로 나눠요. 24쪽 노트, 31쪽 표, README:233의 증상도 "저장했는데 안 바뀌거나, 새로고침하면 하얘요"로 맞춰요.
- 작업 크기: 중

### 작음 · 85-2 · `training/85-react-components/README.md:201`

- 원문: `저장하면 화면은 나누기 전과 똑같아요.`
- 문제: 5강 끝 화면과 견주면 영업시간 한 줄과 꼬리말 한 줄이 늘어요. README:27에서 두 줄을 더한다고 미리 적었는데 여기서는 똑같다고 말해요.
- 근거(실행): 5강 끝 App.tsx에서 시작해 README 2~4번을 그대로 쳤어요. 전: 제목과 카드 세 장. 후: 여기에 `매일 9시부터 21시까지 열어요`와 `우리구 커피로 1 · 전화 02-123-4567`이 더 나왔어요.
- 고칠 방법: "카드와 버튼은 그대로고, 머리말의 영업시간과 꼬리말만 새로 생겼어요"로 고쳐요.
- 작업 크기: 소

### 작음 · rx-2-react-components-4 · `training/85-react-components/README.md:231`

- 원문: `Failed to resolve import "./components/Heder" from "src/App.tsx". Does the file exist?`
- 문제: 파일을 나눌 때 흔한 실수인 import 줄 빠뜨리기가 문제 해결 표와 오류 일곱 장에 없어요. MenuList.tsx에 <OrderButton />만 적고 맨 위 import를 안 적으면 화면이 하얘지고 "OrderButton is not defined"가 나와요. 표의 "오류 없이 한 조각만 안 보여요"와도 달라서 찾을 곳이 없어요.
- 근거(실행): MenuList.tsx의 첫 줄을 지우고 저장하니 #root가 비고 PAGEERROR "OrderButton is not defined"가 났어요. tsc는 TS2304 Cannot find name 'OrderButton'이에요. README와 slides에서 "is not defined"를 찾으면 0건이에요.
- 고칠 방법: 표에 한 줄을 더해요: OrderButton is not defined, 원인은 빠진 import 줄, 해결은 맨 위에 import OrderButton from "./OrderButton";
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 85-3 · `training/85-react-components/practice.json:11`

- 원문: `담기 버튼을 OrderButton 컴포넌트로 만들어`
- 문제: 바로 쳐 보기 다섯 칸 중 네 칸(s0, s2, s3, s4)이 "만들어 봐요", "나누고", "감싸", "써 봐요"라고 시키는데 코드가 이미 다 되어 있어요. 실행만 누르면 끝나서 직접 고치는 칸은 s1 하나예요.
- 근거(실행): 다섯 칸의 코드를 그대로 꺼내 실행했더니 고치지 않아도 목표 화면이 모두 나왔어요(tsc 오류 0건).
- 고칠 방법: s0는 버튼 코드 세 번 복사한 상태, s3은 감싸는 태그가 없는 상태처럼 고치기 전 코드에서 시작하게 하고 목표 화면을 적어 줘요.
- 작업 크기: 중

### 작음 · 85-6 · `training/85-react-components/practice.json:44`

- 원문: `크루아상`
- 문제: 29쪽 디저트는 치즈케이크와 쿠키 3000원, 28쪽 띠는 TodayBanner인데 실습 칸 s4는 치즈케이크와 크루아상 4200원, RecommendBanner예요. 같은 장(29쪽)에 이어진 칸이라 한 예제가 끊겨요.
- 근거(원문대조): 28~29쪽 코드와 practice.json s4 코드를 나란히 봤어요.
- 고칠 방법: s4의 이름과 메뉴를 28~29쪽과 맞춰요.
- 작업 크기: 소

### 작음 · 85-4 · `training/85-react-components/quiz.json:95`

- 원문: `화면을 컴포넌트로 나눌지 말지 결정할 때`
- 문제: 틀린 보기가 한눈에 보이는 문제가 있어요. w1, d1, d2, r1 네 문제는 강의를 안 봐도 풀려요("무조건", "Vite가 빌드를 거부해요" 같은 보기). w2, f1, err1도 약한 편이라 넓게 세면 13문제 중 7문제예요. 큼 기준인 절반에 걸쳐 있어요.
- 근거(추론): 13문제의 보기를 모두 읽고 강의 내용 없이 지울 수 있는 보기를 셌어요. 사람마다 다르게 셀 수 있어요.
- 고칠 방법: 틀린 보기를 실제로 하는 실수로 바꿔요. 예: d1에 "한 번만 쓰면 나누지 않아요"를 넣어 Header를 떠올리게 해요.
- 작업 크기: 소

### 작음 · rx-2-react-components-5 · `training/85-react-components/slides/twoways.html:4`

- 원문: `중괄호 없이`
- 문제: 비교표의 "가져올 때 이름" 칸이 이름 이야기가 아니라 "중괄호 없이"예요. 두 방법의 실제 차이는 default로 내보내면 가져오는 쪽이 이름을 마음대로 정할 수 있다는 점인데, 어디에도 없어요. 25쪽의 import orderButton이 import 줄에서는 오류가 안 나는 까닭도 이걸 알아야 설명돼요.
- 근거(원문대조): 15쪽 표와 노트, README 핵심 개념에서 이름을 바꿔 가져올 수 있다는 설명을 찾지 못했어요. MenuList.tsx에서 import orderButton으로 바꿔도 import 줄에는 tsc 오류가 없고 <orderButton /> 자리에만 TS2339가 나요.
- 고칠 방법: 그 칸을 "마음대로 정해요(파일 이름과 같게 맞추는 게 좋아요)"로 바꾸고, 25쪽 노트에서 이어 말해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 85-5 · `training/85-react-components/slides/vs.html:4`

- 원문: `28 파이썬 모듈`
- 문제: 16쪽 비교표 제목이 폴더 번호(28, 69, 59, 74)예요. README와 사이트는 파이썬 프로그래밍 17강, 자바스크립트 4강처럼 불러요.
- 근거(원문대조): vs.html:4의 표 제목이 `28 파이썬 모듈`, `69 JS 함수`, `59 HTML 태그`, `74 DOM`이에요. README:43은 과목 번호로 적었어요.
- 고칠 방법: 과목 번호로 바꿔요.
- 작업 크기: 소

### 작음 · rx-2-react-components-6 · `training/85-react-components/slides/xdessert.html:4`

- 원문: `DessertList.tsx`
- 문제: 29쪽의 DessertList.tsx는 13줄에서 잘려 쿠키 카드와 export default 줄이 안 보이고, App.tsx에 넣는 두 줄도 없어요. README에도 이 코드가 없어서 수강생이 따라 만들 수 없어요.
- 근거(원문대조): 29쪽 화면과 README 전체를 대조했어요. 빠진 부분을 직접 채워 my-cafe에서 돌리면 버튼 다섯 개가 나오고 30쪽의 결과와 같았어요.
- 고칠 방법: README 실습 끝에 "더 해 보기"로 TodayBanner와 DessertList의 전체 코드와 App.tsx 두 줄을 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## props로 데이터 전달하기

`training/86-react-props` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 6강 끝 코드에 README 2~6번을 이어서 Vite 8.4.5, React 19.3.1, TS 7.0.2, Tailwind 4.3.5에서 켜고 봤어요. 6번은 적힌 대로 하면 빈 화면이에요. 14쪽과 17~23쪽 장면, 실습 칸 다섯 개도 실행했어요. 24쪽 할인은 실습 칸 s4로만 보고, 25쪽 버튼 글자 넘기기는 실행하지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 큼 · 86-1 · `training/86-react-props/README.md:170`

- 원문: `` `MenuCard` 함수 첫 줄에 `console.log(props);`를 넣고(props로 받은 모양일 때) ``
- 문제: README 2~5번을 차례로 치면 `MenuCard`는 `({ name, price, size = "M" })`로 받는 모양이라, 적힌 줄을 넣으면 화면이 하얗게 비어요. 괄호 안의 조건만 있고 지금 코드를 그 모양으로 바꾸는 방법이 README에 없어요. 받는 줄만 바꾸면 `price is not defined`로 또 비고, 두 메시지는 문제 해결 표에 없어요.
- 근거(실행): Vite 8.4.5, React 19.3.1, TypeScript 7.0.2, Chromium으로 README 코드를 차례로 적용했어요. 6번 줄을 넣으면 빈 화면과 `props is not defined`(tsc는 Cannot find name 'props'), 받는 줄만 props로 바꾸면 `price is not defined`로 또 빈 화면이에요. 5번까지 한 상태에서도 안쪽 이름까지 모두 props.으로 바꾸면 적힌 여섯 줄이 그대로 나와요.
- 고칠 방법: `console.log({ name, price });`로 바꾸거나, 이 단계를 2번 바로 뒤(props로 받는 모양)로 옮기고 그때의 전체 코드를 보여 줘요. `props is not defined`를 문제 해결 표에 더해요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. 85강 README부터 이어서 5번까지 만든 뒤 적힌 줄을 넣으면 `props is not defined`로 화면이 비어요. 다만 같은 문장에 `props로 받은 모양일 때`라는 조건이 있고, props 모양 전체 코드가 8~9쪽과 첫 실습 칸에 있으며, 마지막 단계라 뒤가 막히지 않아요.

### 작음 · 86-2 · `training/86-react-props/README.md:159`

- 원문: `<MenuCard name="라떼" price={5000} />`
- 문제: 4번에서 라떼에 `size="L"`을 넘겨 L을 확인했는데, 5번의 전체 코드에는 `size="L"`이 빠져 있어요. 그대로 바꾸면 라떼가 M으로 돌아가는데 설명이 없어요.
- 근거(실행): 4번 끝 화면은 라떼 `L 사이즈`, 5번 코드를 그대로 넣은 뒤에는 `M 사이즈`였어요.
- 고칠 방법: 5번 코드의 라떼 줄에 `size="L"`을 넣어요.
- 작업 크기: 소

### 작음 · 86-4 · `training/86-react-props/practice.json:11`

- 원문: `부모에서 글자는 큰따옴표, 숫자는 중괄호로 넘기고`
- 문제: 바로 쳐 보기 다섯 칸이 모두 완성된 코드예요. "받아 그려 봐요", "만들어 봐요"라고 시키지만 고칠 것이 없고, 무엇을 바꾸면 무엇이 달라지는지도 안 적혀 있어요.
- 근거(실행): 다섯 칸의 코드를 그대로 꺼내 실행했더니 고치지 않아도 목표 화면이 모두 나왔어요(tsc 오류 0건).
- 고칠 방법: 칸마다 빠진 줄 하나나 바꿀 값을 줘요. 예: s2는 `size = "M"`을 뺀 상태, s3은 `{children}`이 빠진 상태에서 시작해요.
- 작업 크기: 중

### 작음 · 86-5 · `training/86-react-props/practice.json:44`

- 원문: `discount > 0 && (`
- 문제: 24쪽에 붙은 실습 칸 s4가 JSX 안의 `&&`를 써요. 골라 그리기는 다음 8강(87) 22~25쪽에서 처음 가르쳐요.
- 근거(원문대조): 24쪽 코드에는 `&&`가 없고 87 README의 학습 목표에 `&&`로 골라 그리기가 있어요.
- 고칠 방법: 취소선 가격을 빼고 24쪽처럼 `{salePrice}원`만 그려요.
- 작업 크기: 소

### 작음 · rx-2-react-props-3 · `training/86-react-props/slides/log.html:11`

- 원문: `두 번째 줄은 흐리게 나와요.`
- 문제: 흐리게 나오는 것은 브라우저에 React DevTools 확장을 깔았을 때예요. 이 과목은 확장을 깔라고 하지 않아서, 수강생 화면에는 똑같은 진하기로 두 줄씩 나와요. 노트에도 같은 말이 있어요.
- 근거(공식문서): https://react.dev/reference/react/StrictMode (2026-12-22 확인)에 React DevTools가 설치돼 있으면 두 번째 호출의 console.log가 조금 흐리게 보인다고 적혀 있어요. 확장 없는 Chromium에서 찍힌 여섯 줄에는 흐리게 하는 서식 문자가 없었어요. 80~93 README와 80~89 슬라이드에서 React DevTools 설치 안내를 찾지 못했어요.
- 고칠 방법: "React DevTools 확장을 깔았다면 두 번째 줄이 흐리게 보여요"로 고치거나 문장을 빼요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 86-3 · `training/86-react-props/slides/readonly.html:3`

- 원문: `받은 props를 고치면 화면이 하얗게 비어요`
- 문제: `props.price = ...`로 고칠 때만 맞는 말이에요. 11쪽부터 이 강의가 쓰는 `{ name, price }` 모양에서는 `price = price - 500;`이 오류도 밑줄도 없이 돌아요. 그 모양으로 해 본 수강생은 고쳐도 된다고 여기기 쉬워요. README:207도 같은 말만 해요.
- 근거(실행): 꺼내 받는 모양에 `price = price - 500;`을 넣었더니 4000원, 4500원, 5000원이 나왔고 Console 오류와 tsc 오류가 없었어요. props 모양에서는 적힌 대로 `Cannot assign to read only property`와 빈 화면이 나왔어요.
- 고칠 방법: 14쪽 노트와 README:45에 "꺼내 받은 price를 바꾸면 오류는 안 나지만, 받은 값과 보이는 값이 달라져 헷갈리니 새 변수에 담아요"를 더해요.
- 작업 크기: 소

### 작음 · 86-6 · `training/86-react-props/slides/recap.html:5`

- 원문: `87 map`
- 문제: 27쪽에서 다음 강의를 폴더 번호 87로 불러요. 노트와 README는 8강이라고 해요.
- 근거(원문대조): recap.html:5는 `87 map`, 같은 장 노트는 `다음 8강`이에요.
- 고칠 방법: 8강으로 고쳐요.
- 작업 크기: 소

### 작음 · rx-2-react-props-7 · `training/86-react-props/slides/trouble.html:5`

- 원문: `마지막 줄은 오류는 아니지만`
- 문제: 노트는 'children' is declared but its value is never read가 오류는 아니라고 해요. 이 프로젝트에서 npm run build를 하면 이 메시지로 빌드가 멈춰요. 화면이 뜬다고 넘기면 배포할 때 막혀요.
- 근거(실행): MenuSection.tsx에서 {children} 줄을 지우고 npm run build를 하니 error TS6133: 'children' is declared but its value is never read.로 끝나고 종료 값이 1이었어요.
- 고칠 방법: "화면은 뜨지만 npm run build는 이 메시지로 멈춰요"로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rx-2-react-props-5 · `training/86-react-props/slides/xbutton.html:8`

- 원문: `buttonText`
- 문제: 25쪽의 MenuCard 첫 줄에는 24쪽에서 더한 discount가 없고, type에 buttonText를 더하는 줄과 OrderButtonProps를 만드는 줄도 화면에 없어요. 24쪽 상태에서 25쪽에 보이는 줄만 바꾸면 화면이 하얘져요. README에는 23~25쪽 코드가 아예 없어요.
- 근거(실행): 24쪽까지 만든 my-cafe에서 25쪽의 세 부분을 그대로 바꿨어요. "discount is not defined"로 #root가 비었고, tsc는 TS2339(buttonText), TS2304(discount), TS2304(OrderButtonProps)였어요. 빠진 줄을 채우면 예약 버튼 두 개가 제대로 나왔어요.
- 고칠 방법: 25쪽 첫 줄에 discount = 0을 남기고 type 두 곳을 보여 줘요. README에 "더 해 보기"로 세 파일의 전체 코드를 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 리스트 렌더링 (map)

`training/87-react-lists` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 7강 끝 코드에 README 2~6번을 이어서 Vite 8.4.5, React 19.3.1, TS 7.0.2, Tailwind 4.3.5와 Node 26에서 실행했어요. 18~19쪽의 index와 id 비교는 메모를 적고 menu.ts를 저장해 그대로 재현됐어요. key 없음, key 겹침, 중괄호 빠짐, return 빠짐, soldOut 빠짐, 숫자 0도 적힌 대로예요. 29쪽(안쪽 div의 key), 32~33쪽은 실행하지 않았어요. 실습 칸 다섯 개는 실행했어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · 87-1 · `training/87-react-lists/practice.json:19`

- 원문: `id 모드로 바꾸면 라떼를 따라가요`
- 문제: 이 강의의 핵심을 손으로 해 보는 칸인데, 적힌 순서대로 하면 id 모드에서도 메모가 아메리카노에 붙어 있어요. index 모드에서 메모가 붙은 칸의 key가 1이고, 모드를 바꾸면 아메리카노의 id도 1이라 React가 같은 카드로 이어 써요. 모드를 바꿀 때 목록만 처음으로 돌리고 입력 칸의 글자는 비우지 못해서 생겨요. 수강생은 id도 소용없다고 거꾸로 배워요.
- 근거(실행): r87b 코드를 그대로 실행했어요. 라떼에 메모, 콜드브루 추가: 아메리카노에 붙음. id 모드로 바꿈: 아메리카노에 `얼음 적게`가 남음. 다시 추가: 여전히 아메리카노. 페이지를 새로 열고 처음부터 id 모드로 했을 때만 라떼를 따라갔어요.
- 고칠 방법: 목록을 감싼 div에 `key={useIndexKey ? "index" : "id"}`를 줘서 모드를 바꿀 때 입력 칸을 새로 만들거나, id 쪽 key를 `menu-1`처럼 겹치지 않게 해요. 두 방식을 나란히 놓고 메모를 미리 채워 두면 더 잘 보여요.
- 작업 크기: 소

### 큼 · 87-2 · `training/87-react-lists/practice.json:20`

- 원문: `import { useState } from`
- 문제: 바로 쳐 보기 다섯 칸 중 네 칸(r87b, r87c, r87d, r87e)의 코드가 `useState`, `onClick`, `onChange`를 써요. README:29는 state를 다음 강의에서 배운다고 하고, scope/87도 state 없이 보여 준다고 정했어요. r87c의 `Omit<Menu, "id">`는 어느 강의에서도 안 가르쳐요. 칸에는 "지금은 몰라도 돼요" 같은 말이 없어서 배운 map과 key를 찾기 전에 모르는 코드에 막혀요.
- 근거(원문대조): practice.json 20, 28, 36, 44줄의 코드가 모두 `import { useState }`로 시작해요. 80~86 README에서 useState를 가르친 곳은 없고, 82는 다루지 않는다고 적었어요. `Omit`은 54~86 README에 없어요.
- 고칠 방법: state 없이 데이터 줄을 고쳐 보는 칸으로 바꿔요. 예: r87c는 `soldOut: true`를 다른 메뉴로 옮기기, r87d는 `const count = 0`을 바꿔 보기. 버튼이 꼭 필요한 r87b는 버튼 부분을 접어 두고 볼 줄(`key=`)만 짚어 줘요.
- 작업 크기: 중

### 작음 · 87-3 · `training/87-react-lists/README.md:25`

- 원문: `` 7강의 `MenuCard`(props `name`, `price`)를 그대로 써요 ``
- 문제: 7강 README를 끝까지 따라 하면 `MenuCard`에는 `size`가 있고 `MenuList`는 `MenuSection`으로 감싸져 있어요. 이번 3~4번 코드로 바꾸면 "커피" 제목과 "M 사이즈" 줄이 사라지고 `MenuSection.tsx`는 안 쓰는 파일로 남는데 아무 말이 없어요.
- 근거(실행): 7강 끝 코드에서 이어서 쳤어요. 3번 뒤 "커피" 제목이, 4번 뒤 "M 사이즈" 네 줄이 화면에서 사라졌어요. 오류는 없었어요.
- 고칠 방법: 시작하기 전에에 "7강의 사이즈와 커피 구역은 이번에 빼고 시작해요. MenuSection.tsx는 그대로 둬도 돼요"를 적거나, 7강 끝에서 되돌려 둬요.
- 작업 크기: 소

### 작음 · 87-4 · `training/87-react-lists/README.md:110`

- 원문: `soldOut={m.soldOut}`
- 문제: 3번에서 `soldOut`을 넘기는데 `MenuCard`가 받는 것은 4번이에요. 그 사이 `MenuCard` 줄에 빨간 밑줄이 생기는데 곧 없어진다는 말이 없어요.
- 근거(실행): 3번까지 치고 tsc를 돌리면 `Property 'soldOut' does not exist on type 'IntrinsicAttributes & MenuCardProps'`가 나와요. 화면은 나오고, 4번까지 치면 사라져요.
- 고칠 방법: 3번 끝에 "빨간 밑줄은 4번에서 MenuCard가 soldOut을 받으면 없어져요"를 적거나 4번을 먼저 해요.
- 작업 크기: 소

### 작음 · 87-6 · `training/87-react-lists/practice.json:44`

- 원문: `치즈케이크", price: 6500`
- 문제: 31쪽과 85, 86강의 치즈케이크는 6000원인데 실습 칸은 6500원이고, 쿠키 대신 마들렌이에요.
- 근거(원문대조): 31쪽 menu.ts 코드와 practice.json r87e를 나란히 봤어요.
- 고칠 방법: 6000원과 쿠키 3000원으로 맞춰요.
- 작업 크기: 소

### 작음 · rx-3-react-lists-3 · `training/87-react-lists/slides/enoreturn.html:6`

- 원문: `← 중괄호 = 함수 몸통`
- 문제: 26쪽은 화살표 뒤의 중괄호가 함수 몸통이라고 말하는데, 빨간 네모는 같은 줄 맨 앞의 JSX 중괄호({menus.map의 {)에 쳐져 있어요. 두 중괄호를 구별하는 장에서 엉뚱한 쪽을 가리켜요.
- 근거(화면): 덱을 열고 26쪽에서 6초 기다린 뒤 찍은 화면에서 7번째 줄 맨 앞 {에 네모가 있어요(2026-12-22).
- 고칠 방법: 네모를 줄 끝 '=> {'의 중괄호로 옮겨요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 87-7 · `training/87-react-lists/slides/vs74.html:4`

- 원문: `74 DOM (main.js)`
- 문제: 16쪽 비교 제목이 폴더 번호 74와 87이에요.
- 근거(원문대조): vs74.html:4는 `74 DOM (main.js)`, 6줄은 `87 React (MenuList.tsx)`예요.
- 고칠 방법: 자바스크립트 8강, React 8강으로 고쳐요.
- 작업 크기: 소

### 작음 · 87-5 · `training/87-react-lists/slides/xdessert.html:12`

- 원문: `한 줄을 더했어요 (6강).`
- 문제: 31쪽 글이 "import 한 줄과 한 줄을 더했어요"로 보여요. 가운데 `<DessertList />`를 글자로 바꾸지 않아서 브라우저가 태그로 읽고 숨겼어요. 정작 무엇을 더했는지가 안 보여요.
- 근거(화면): xdessert.html:12에 `<DessertList />`가 그대로 들어 있고, 덱을 열어 보니 그 자리가 비어 있어요.
- 고칠 방법: `&lt;DessertList /&gt;`로 바꾸고 HTML과 PDF를 다시 만들어요.
- 작업 크기: 소

## useState와 useEffect

`training/88-react-state-effect` · 판정 `다시 쓰기` · 실행 확인 `일부`

실행 메모: README 실습 2~4의 코드를 그대로 Vite 8.4, React 19.3.1, TS 7.0.2, Tailwind 4.3.5에서 켜고 Chromium으로 눌러 봤어요. tsc 오류 0건, 수량·검색·탭 제목·타이머(1초에 1, 정리 없으면 2)가 적힌 대로예요. 오류 화면 다섯 가지와 32쪽 띠는 따로 돌리지 않았어요(실습 칸 r88e는 빌드 검사에서 실행).

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 88-1 · `training/88-react-state-effect/README.md:56`

- 원문: `state가 바뀐 컴포넌트만 다시 불리고`
- 문제: 부모의 state가 바뀌면 자식도 다시 불려요. 이 강의의 검색창에 `모`를 치면 state는 MenuList에 있는데 MenuCard(모카)도 다시 불려요. 8쪽 노트(slides/render.html:16)도 같은 말을 해요. 수강생은 검색할 때 카드가 안 불린다고 잘못 예측해요.
- 근거(실행): README 실습 코드의 MenuCard 첫 줄에 console.log를 넣고 실행했어요. 아메리카노 +는 아메리카노만 찍혔고, 검색창에 `모`를 치자 `call 모카 1`이 두 번 찍혔어요.
- 고칠 방법: "state가 바뀐 컴포넌트와 그 아래 자식이 다시 불려요. 카드의 +를 누르면 그 카드만, 검색창에 치면 MenuList와 그 안의 카드가 다시 불려요"로 고치고 8쪽 노트도 맞춰요. 새 장면 도구에서 두 경우를 나란히 보여 줘요.
- 작업 크기: 소
- 재확인: 심각 그대로. 실습 2, 3 코드에 console.log를 넣고 React 19로 돌리니 +는 그 카드만 불렀지만, 검색창에 카를 치자 state도 props도 그대로인 아메리카노와 모카 카드가 다시 불렸어요. React 문서도 바뀐 컴포넌트가 돌려준 자식을 이어서 부른다고 설명하고(react.dev/learn/render-and-commit, 2026-12-22 확인), 8쪽 노트에도 같은 틀린 일반화가 있어요.

### 큼 · 88-3 · `training/88-react-state-effect/README.md:51`

- 원문: `+ 누름 ─▶ setQty(1) ─▶ React가 MenuCard()를 다시 불러요 ─▶ 화면 1잔`
- 문제: 클릭 한 번 안에서 qty가 옛값으로 남고, 요청이 쌓이고, 함수가 다시 불리는 순서가 이 강의의 핵심 변화인데 멈춘 그림과 글뿐이에요. 직접 해 보기는 검색 목록과 탭 제목만 다뤄요.
- 근거(원문대조): 100-4, 105-4, 106-2, 120-2, 163-3 기록과 대조, 2026-12-22
- 고칠 방법: 클릭, 요청 줄, 다시 부르기, 화면을 한 단계씩 넘기는 장면 도구를 만들어요. 시작 수량과 +1/prev를 바꾸고 결과를 먼저 예상하게 해요.
- 작업 크기: 대
- 재확인: 큼 그대로. 다시 본 쪽은 실험 88이 옛값과 다시 그리기를 단계로 보여 준다며 작음을 냈어요. 하지만 이 강의의 중심 예제인 수량에서 부탁이 쌓이는 순서와 prev는 단계로 볼 곳이 없어요. 움직이는 칸이 일부 있는 100, 105, 106, 120, 163강에도 같은 이유로 큼을 줬으니 같은 잣대를 대요.

### 큼 · 88-2 · `training/88-react-state-effect/README.md:196`

- 원문: `칸을 비우면 네 메뉴가 다시 보이고 탭 제목은`
- 문제: 실습 2에서 만든 아메리카노 2잔이 검색했다 지우면 0잔으로 돌아가요. 걸러져 화면에서 사라진 카드는 state도 사라지기 때문인데 교안 어디에도 없어요. 31쪽 노트는 남아 있던 모카가 1잔 그대로라는 것만 말해요.
- 근거(실행): 아메리카노 2잔, 모카 1잔에서 `모`를 치고 비운 뒤 읽은 값: 아메리카노 0잔, 라떼 0잔, 모카 1잔, 녹차 0잔.
- 고칠 방법: 실습 3에 "검색 전 아메리카노 2잔이었다면 지운 뒤 몇 잔일까요?" 예측을 넣고, 화면에서 사라진 컴포넌트는 state도 버려진다는 것과 10강에서 state를 부모로 옮기면 풀린다는 것을 적어요.
- 작업 크기: 중

### 큼 · rx-3-react-state-effect-4 · `training/88-react-state-effect/README.md:200`

- 원문: `` 정리 함수(`return () => { ... }`)를 지우고 저장하면 1초에 2씩 올라가는 것도 확인해 봐요. ``
- 문제: 적힌 대로 정리 함수를 지우고 저장하면 숫자는 계속 1초에 1씩 올라가요. 저장할 때 Vite가 옛 타이머를 정리하고 새 useEffect를 한 번만 실행하기 때문이에요. 브라우저를 새로 고쳐야 2씩 올라가는데, 새로 고침 이야기는 이 강의 어디에도 없어요. 반대로 2씩 오르는 상태에서 정리 함수를 되돌려 저장하면 새로 고칠 때까지 2씩 올라가서, 문제 해결 표(README:257)대로 고친 수강생은 안 고쳐졌다고 생각해요.
- 근거(실행): 브라우저를 켜 둔 채 파일만 저장하며 6초씩 쟀어요(2026-12-22). 정리 함수 있음 6초/6초, 지우고 저장 6초/6초, 12초 더 기다린 뒤 6초/6초, 새로 고침 뒤 12초/6초. 따로 잰 5초 측정에서는 되돌리고 저장만 하면 14→24, 새로 고치면 1→6이에요.
- 고칠 방법: '지우고 저장한 뒤 브라우저를 새로 고쳐요'로 고치고, 되돌린 뒤에도 새로 고치라고 적어요. 저장만 했을 때 1씩 오르는 까닭을 한 줄로 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 큼 · rx-3-react-state-effect-5 · `training/88-react-state-effect/README.md:253`

- 원문: `` `useEffect` 안에서 그 state를 바꾸지 않거나 대괄호를 적어요 ``
- 문제: 이 해결대로 대괄호를 적어도 안 풀리는 경우가 흔해요. 22쪽 규칙 '대괄호에는 함수 안에서 쓰는 state를 적어요'를 따라 [qty]를 적으면 setQty(qty + 1)이 qty를 바꾸고, 바뀐 qty가 useEffect를 또 불러서 그대로 끝없이 돌아요. 28쪽의 고치는 법 2번과 33쪽 표도 같은 말이에요. 28쪽의 [qty] 화면은 setQty를 뺀 코드라서 대괄호만으로 고쳐진 것처럼 보여요. 목표(README:24)는 이 오류를 고치는 것이에요.
- 근거(실행): MenuCard에 useEffect(() => { setQty(qty + 1); }, [qty]);를 넣고 2.7초 뒤: 같은 오류 504번, 카드마다 26313잔. 대괄호를 []로 바꾸면 오류 없이 1잔에서 멈춰요(2026-12-22, Chromium).
- 고칠 방법: '바꾸는 state를 대괄호에 적으면 그대로 돌아요. 누를 때 바꿀 값이면 onClick으로 옮겨요'로 고치고, [qty]를 적어도 도는 장면을 28쪽에 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 88-6 · `training/88-react-state-effect/README.md:17`

- 원문: `지금 값, 바꾸는 함수, 처음 값으로 나눠 읽을 수 있어요`
- 문제: 이 목표와 객체 state를 확인하는 문제가 없어요.
- 근거(원문대조): 확인 문제 13개를 목표 10개와 대조했어요.
- 고칠 방법: 2파트에 두 문제를 바꿔 넣어요.
- 작업 크기: 소

### 작음 · 88-4 · `training/88-react-state-effect/README.md:69`

- 원문: `` 컴포넌트와 `useEffect`를 처음에 한 번 더 실행해 봐요 ``
- 문제: 컴포넌트 함수는 처음뿐 아니라 다시 그릴 때마다 두 번 불려요. 8쪽 화면도 +를 누른 뒤 같은 줄이 두 번 찍혀요. 처음에만 한 번 더 도는 것은 useEffect예요.
- 근거(실행): + 한 번 뒤 `call 아메리카노 1`이 두 번 찍혔어요.
- 고칠 방법: "컴포넌트는 그릴 때마다, useEffect는 처음에 한 번 더"로 나눠 적어요.
- 작업 크기: 소

### 작음 · 88-5 · `training/88-react-state-effect/quiz.json:38`

- 원문: `setQty((prev) => prev + 1);`
- 문제: s1 문제의 코드 칸에 정답이 그대로 보여요.
- 근거(원문대조): quiz.json 36~45줄. 정답 보기가 `setQty((prev) => prev + 1)`이에요.
- 고칠 방법: 코드 칸에는 틀린 코드(`setQty(qty + 1)` 두 줄)를 넣고 시작 수량 3일 때 결과를 물어요.
- 작업 크기: 소

### 작음 · 88-7 · `training/88-react-state-effect/slides/eloop2.html:12`

- 원문: `1.5초 만에 수백 번이 찍혔어요`
- 문제: 화면은 125번이라고 적었어요.
- 근거(원문대조): slides/eloop2.html의 화면 글자 '1.5초 동안 같은 오류가 125번 찍혔어요'와 노트를 대조했어요.
- 고칠 방법: 노트를 125번으로 맞춰요.
- 작업 크기: 소

### 작음 · rx-3-react-state-effect-9 · `training/88-react-state-effect/slides/enoimport.html:6`

- 원문: `Uncaught Error: useState is not defined`
- 문제: 30쪽 Console 그림은 'Uncaught Error'인데 실제 Console에는 'Uncaught ReferenceError'로 나와요. 10강 4쪽은 같은 종류의 오류를 ReferenceError로 바르게 적어서 두 강의가 달라요.
- 근거(실행): import 줄을 뺀 MenuCard를 Chromium으로 열고 CDP로 읽었어요: Uncaught ReferenceError: useState is not defined(2026-12-22).
- 고칠 방법: 'Uncaught ReferenceError: useState is not defined'로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 88-8 · `training/88-react-state-effect/slides/vs75.html:4`

- 원문: `75 · DOM`
- 문제: 17쪽 표지표가 폴더 번호(75, 88)예요. 사이트와 제목은 자바스크립트 9강, React 9강이라고 불러요.
- 근거(원문대조): 같은 장 제목은 '자바스크립트 9강에서는'이에요.
- 고칠 방법: '자바스크립트 9강 · DOM', 'React 9강 · state'로 바꿔요.
- 작업 크기: 소

### 작음 · 88-9 · `training/site/content/experiments.json:3188`

- 원문: `"88-react-state-effect"`
- 문제: 직접 해 보기의 메뉴는 세 개이고 탭 제목은 '메뉴 N개'라서 21쪽 코드(메뉴 네 개, '모 찾는 중')와 달라요.
- 근거(원문대조): experiments.json의 88 항목과 21쪽 코드를 대조했어요.
- 고칠 방법: 기준작에서 장면을 새로 만들 때 21쪽 코드와 같은 메뉴와 제목을 써요.
- 작업 크기: 소

## 함수를 props로 전달하기

`training/89-react-function-props` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 9강 끝 코드에 README 2~4번을 이어서 Vite 8.4.5, React 19.3.1, TS 7.0.2, Tailwind 4.3.5에서 켜고 눌러 봤어요. 완성 앱의 3잔, 14500원, 라 검색, 빼기, 비우기는 적힌 대로예요. 4, 11, 21, 22, 23쪽 오류도 재현했어요(21쪽은 3초에 9,593줄). 다시 불리는 컴포넌트도 셌어요. 24쪽은 실행하지 않았어요. 실습 칸 다섯 개는 실행했어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · 89-1 · `training/89-react-function-props/README.md:114`

- 원문: `` 담기 버튼에 `onClick={onAdd}`를 붙여요 ``
- 문제: 9강 끝의 `MenuCard`에는 담기 버튼이 없어요. −, 잔 수, + 줄과 `qty` state가 있어요. README는 이 줄을 담기 버튼으로 되돌리라는 말도, `qty`와 `minus`를 지우라는 말도 하지 않고, 3번과 4번에서도 `MenuCard.tsx` 전체를 보여 주지 않아요(README:142는 "3번에서 고친 모양"이라고만 해요). 버튼 코드는 8쪽 그림 일부와 접힌 노트에만 있어요. README만 보면 시작부터 막히고, 짐작해서 하면 어긋난 화면이 나와요.
- 근거(실행): 9강 끝 코드에서 README 2번을 따라 했더니 "담기" 버튼이 0개였어요. 짐작해 볼 두 가지도 해 봤어요. + 버튼에 onAdd를 붙이면 장바구니는 3잔인데 카드는 0잔 그대로예요. 8강의 OrderButton을 되살려 onClick을 붙이면 tsc 오류가 나고 눌러도 0잔이에요. 8쪽 버튼 코드를 옮겼을 때만 적힌 대로 됐어요.
- 고칠 방법: 2번에 고친 `MenuCard.tsx`와 `Header.tsx` 전체 코드를 넣고 "9강의 −, + 줄과 qty는 지워요. 잔 수는 이제 App이 가져요"를 먼저 적어요. 400줄을 넘기지 않게 명령어 요약을 줄여요.
- 작업 크기: 중

### 작음 · 89-7 · `training/89-react-function-props/README.md:27`

- 원문: `` 7강의 props(`MenuCard`에 `name`, `price`, `soldOut` 넘기기) ``
- 문제: `soldOut`은 8강에서 처음 넘겨요. 7강 README의 props는 `name`, `price`, `size`예요.
- 근거(원문대조): 86 README에는 soldOut이 없고 87 README:122에서 처음 더해요.
- 고칠 방법: "7강의 props, 8강의 soldOut"으로 나눠 적어요.
- 작업 크기: 소

### 작음 · 89-4 · `training/89-react-function-props/README.md:130`

- 원문: `const total = cart.reduce((sum, m) => sum + m.price, 0);`
- 문제: 3번의 결과에 `합계 14800원`이 나오는데, 합계를 화면 어디에 어떻게 그리는지 README에 없어요. 17쪽에만 있어요.
- 근거(실행): README에 적힌 것만 치면 합계 줄이 안 나오고 `'total' is declared but its value is never read.`가 떠요. 17쪽의 `<p>합계 {total}원</p>`을 넣자 3잔, 14800원이 나왔어요.
- 고칠 방법: App의 return에 들어갈 합계 한 줄을 README 코드에 넣어요.
- 작업 크기: 소

### 작음 · 89-2 · `training/89-react-function-props/README.md:312`

- 원문: `메뉴는 라떼만 남고 장바구니는 그대로예요`
- 문제: 9강에서는 검색했다 지우면 사라졌던 카드의 잔 수가 0으로 돌아가요. 이번 구조가 그 문제를 고치는데, 교안은 그렇게 연결하지 않아요. state를 부모로 올리는 까닭을 "모두 몇 잔인지 몰라서" 하나로만 설명하고, 19쪽의 9강과 10강 비교표에도 이 줄이 없어요.
- 근거(실행): 9강 끝 코드: 아메리카노 2잔, 모카 1잔에서 `모`를 치고 지우면 아메리카노 0잔, 모카 1잔이에요. 10강 끝 코드: 같은 일을 해도 3잔, 14500원이 그대로예요. 89의 해설, 슬라이드, 노트, 문제에서 카드가 사라지면 잔 수도 사라진다는 말을 찾지 못했어요.
- 고칠 방법: 4번 끝에 "9강에서 같은 검색을 했을 때 아메리카노 잔 수는 어떻게 됐나요?"를 묻고, 19쪽 표에 "검색해서 카드가 사라지면: 0으로 돌아가요 / 남아 있어요" 줄을 더해요. 88-2를 고칠 때 같이 해요.
- 작업 크기: 소

### 작음 · 89-5 · `training/89-react-function-props/practice.json:28`

- 원문: `type MenuCardProps = Menu & {`
- 문제: 실습 칸 r89c가 배운 적 없는 `Menu & { ... }`와 `{...m}`으로 props 펼치기를 써요. README:133과 267의 `type Menu`, `Cart, { type CartItem }`처럼 import 안에 type을 섞는 모양도 설명이 없어요. 7강에서는 `import type { ... }`만 배웠어요.
- 근거(원문대조): 54~88 README와 80~89 슬라이드에서 타입을 `&`로 합치기와 props 펼치기를 가르친 곳을 찾지 못했어요. 86 README:231은 `{...props}`를 다루지 않는다고 적었어요. 그대로 실행하면 돌아가요.
- 고칠 방법: r89c를 14쪽처럼 props를 하나씩 적는 모양으로 바꾸고, README:133 뒤에 "타입은 이름 앞에 type을 붙여 가져와요"를 한 줄 적어요.
- 작업 크기: 소

### 작음 · rx-3-react-function-props-4 · `training/89-react-function-props/quiz.json:193`

- 원문: `` `useState`의 set 함수는 `App`에서만 쓸 수 없기 때문이에요 ``
- 문제: r2의 세 번째 보기가 말이 안 되는 문장이라 무슨 오답인지 알 수 없어요. 'App에서만 쓸 수 있기 때문'을 잘못 적은 것으로 보여요.
- 근거(원문대조): quiz.json 193번째 줄을 문제와 대조했어요(2026-12-22).
- 고칠 방법: 'set 함수는 App에서 만든 것만 넘길 수 있기 때문이에요'처럼 뜻이 분명한 오답으로 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 89-3 · `training/89-react-function-props/slides/order.html:17`

- 원문: `React가 App을 다시 그리고, 카드도 새 props로 다시 그려요`
- 문제: 16쪽은 다섯 단계로 넘어가지만 다시 그리기는 마지막 한 단계뿐이에요. 그림에 App, MenuList, 모카 카드만 있고, 정작 숫자가 바뀌는 Header와 누르지 않은 카드가 없어요. 노트에는 Header와 카드들도 다시 그린다고 바르게 적었어요. 직접 해 보기와 README에는 다시 그리는 단계가 아예 없어요.
- 근거(실행): 완성 앱의 모든 컴포넌트에 console.log를 넣었어요. 모카 담기 한 번에 App, Header, MenuList, SearchBox, 카드 네 장, Cart, Footer가 모두 다시 불렸고, 검색 칸에 `모`를 치면 MenuList, SearchBox, 모카 카드만 다시 불렸어요. 16쪽을 단계별로 넘겨 보고 experiments.json의 네 장면을 읽었어요.
- 고칠 방법: 16쪽 그림에 Header를 넣고 5번을 "App을 다시 불러요, Header와 MenuList가 새 props를 받아요, 카드 네 장도 다시 불러요, 화면에서 바뀌는 곳은 Header의 숫자예요"로 나눠요. 88강에서 만들 장면 도구를 여기에 다시 써요.
- 작업 크기: 중

### 작음 · 89-6 · `training/89-react-function-props/slides/pass.html:4`

- 원문: `69`
- 문제: 10쪽(69, 75, 89), 17쪽(71 find), 19쪽(88, 89)에 폴더 번호가 남아 있어요. 같은 장의 제목과 노트는 자바스크립트 4강, 9강이라고 해요.
- 근거(원문대조): pass.html:4~6, cart.html:8, rule.html:6에서 확인했어요.
- 고칠 방법: 과목 번호로 바꿔요.
- 작업 크기: 소

### 작음 · rx-3-react-function-props-2 · `training/89-react-function-props/slides/xapp.html:20`

- 원문: `오른쪽은 담기를 세 번 누르고 '라'를 검색한 화면이에요.`
- 문제: 27쪽 노트는 오른쪽에 완성 화면이 있다고 하는데 슬라이드 오른쪽 3분의 1이 비어 있어요. 7~10강을 모은 완성 앱의 모습을 이 강의 슬라이드에서 볼 수 없어요.
- 근거(화면): 덱을 열고 27쪽에서 6초 기다린 뒤 찍은 화면이 비어 있고, xapp.html에 그림이 없어요(2026-12-22).
- 고칠 방법: tools/demo.js가 찍어 둔 완성 화면을 오른쪽에 넣거나 노트의 문장을 빼요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 목록 필터링 (filter)

`training/90-react-filter` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 10강 끝 프로젝트에 README 실습 1~3을 넣고 Chromium으로 눌렀어요. Node 예제(8~10, 22쪽)와 오류 장면(state에 담기, 덮어쓰기, return 없음, menus 그리기, 공백), 7쪽 Console도 돌렸고 적힌 값과 같아요. 16쪽의 filter 이어 쓰기와 21쪽의 pandas, SQL 비교 코드는 돌리지 않았어요. 사이트의 실습 칸은 코드만 읽었고 브라우저에서 따로 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 90-1 · `training/90-react-filter/README.md:122`

- 원문: `<MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />`
- 문제: 10강을 끝낸 `~/my-cafe`에 이 코드를 그대로 넣으면 담기 버튼이 고장 나요. 10강의 MenuCard는 `id`와 `onAdd`도 받는데, 이 챕터는 카드가 7강 모양(README:29)이라고 보고 두 값을 빼요. README:29를 따라 카드를 7강 모양으로 되돌리면 담기 버튼 자체가 없어져요. 12강은 10강에서 완성한 앱에 세 잔을 담으며 시작하니, 순서대로 배운 수강생은 12강 저장 실습에서 막혀요. 합치는 법은 강사용(README:206)에만 있는데 사이트는 강사용 절을 통째로 빼서 수강생이 볼 수 없어요. 그 안내대로 `onAdd`만 더해도 `id`가 없어서 오류 메시지 없이 0잔 그대로예요.
- 근거(실행): 10강 끝 프로젝트에 README 실습 1~3을 그대로 넣었어요. tsc: `TS2739 ... is missing the following properties from type 'MenuCardProps': id, onAdd`. 거르기는 적힌 대로 되지만 담기를 누르면 `onAdd is not a function`이 나고 장바구니는 0잔 그대로예요. `id={m.id} onAdd={onAdd}`를 넣으면 tsc 오류가 0건이에요.
- 고칠 방법: README:122를 `<MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} onAdd={onAdd} />`로 고치고, README:29를 "카드는 10강의 MenuCard 그대로예요"로 바꿔요. README:206의 합치는 법도 맞춰요. 슬라이드는 카드 줄이 나오는 장에만 "10강의 id와 onAdd는 그대로 둬요"를 적어요.
- 작업 크기: 중
- 재확인: 심각 그대로. 10강 끝 코드에 실습 1~3을 그대로 이어 붙이니 거르기는 적힌 대로 되지만, 담기를 누르면 `onAdd is not a function`이 나고 장바구니가 0잔에 멈췄어요. 이 상태로 12강에 가면 3잔을 담을 수 없어 저장과 새로고침 실습이 막히고, `id`와 `onAdd`를 남긴 코드에서는 3잔이 담기고 새로고침 뒤에도 3잔이었어요.

### 큼 · 90-2 · `training/90-react-filter/README.md:146`

- 원문: `디저트와 5000원 이하를 고르면 마들렌과 쿠키 두 장이 남고`
- 문제: 가격을 고르는 버튼과 조건 지우기 버튼을 만드는 코드가 README와 슬라이드 어디에도 없어요. `maxPrice` state, 조건 한 줄, `reset` 함수만 있고 `setMaxPrice(5000)`이나 `onClick={reset}`을 부르는 화면이 없어서, 적힌 대로만 하면 고를 것도 누를 것도 없어요. 실습 2의 분류 버튼과 체크박스도 README에는 없고 12~13쪽에만 있는데 그 쪽을 보라는 말이 없어요.
- 근거(원문대조): `setMaxPrice`를 찾으니 README 133, 142줄과 26쪽의 reset 줄뿐이에요. 완성 화면의 버튼은 제작용 `tools/pages/board`에만 있어요. 버튼 두 개를 직접 지어 넣은 뒤에야 마들렌과 쿠키 2장, 지우기 뒤 8장이 나왔어요. 실습 칸 r90d에 가격 버튼이 있지만 다른 예제(3000, 5000, 6000)예요.
- 고칠 방법: 실습 3에 `<button onClick={() => setMaxPrice(5000)}>5000원 이하</button>`과 `<button onClick={reset}>조건 지우기</button>` JSX를 넣어요. 실습 2에는 분류 버튼과 체크박스 JSX를 넣거나 "12~13쪽의 코드"라고 적어요.
- 작업 크기: 소

### 작음 · rx-4-90-4 · `training/90-react-filter/practice.json:20`

- 원문: `공백 때문에 찾는 메뉴가 0개예요`
- 문제: r90b 실습 칸은 결과가 0개이면 늘 "공백 때문에 찾는 메뉴가 0개예요"라고 말해요. 메뉴에 없는 낱말을 쳐도 공백 탓이라고 나와서 원인을 잘못 짚게 돼요.
- 근거(실행): 사이트 실습 칸 r90b에서 공백 없이 콜라를 쳤더니 같은 글이 나왔어요.
- 고칠 방법: 안내 글을 "찾는 메뉴가 0개예요"로 바꾸고, keyword !== keyword.trim()일 때만 공백 이야기를 덧붙여요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 90-3 · `training/90-react-filter/slides/lag.html:10`

- 원문: `모를 쳤어요`
- 문제: 18~19쪽의 "모를 치면 8장, 지우면 모카 1장"은 한글 키보드로 치면 그대로 나오지 않아요. 한글은 ㅁ, 모 순서로 들어가 한 글자에 두 번 바뀌어요. 한 박자 늦는다는 설명은 맞지만 장수가 달라서 따라 해 본 사람이 헷갈려요.
- 근거(실행): 18쪽 코드(`tools/pages/e_shownstate`)를 켜고 Chromium의 한글 조합 입력(CDP `Input.imeSetComposition`)으로 쳤어요. ㅁ: 8장, 모: 0장, 백스페이스 1번: 모카 1장, 2번: 0장. 글자를 한 번에 넣으면 표대로 8장, 1장이에요. 실제 키보드가 아니라 조합 입력을 흉내 낸 결과예요.
- 고칠 방법: 표 아래에 "한글은 ㅁ, 모처럼 나눠 들어가서 장수가 다를 수 있어요. 늘 한 번 전 값으로 걸러진다는 점만 봐요"를 적거나, 붙여넣기로 확인하게 해요.
- 작업 크기: 소

### 작음 · 90-4 · `training/90-react-filter/slides/recap.html:10`

- 원문: `서버에서 메뉴를 받아 오는 일은 수업에서 배운 뒤 이 메뉴판에 이어서 붙여요`
- 문제: 서버에서 받아 오는 13강이 이미 있는데 아직 없는 것처럼 적혀 있어요. 13강은 이 메뉴판(메뉴 8개, 분류)이 아니라 10강 모양에서 이어져서 "이 메뉴판에 이어서"도 맞지 않아요.
- 근거(원문대조): 30쪽 글과 13강 README:3("10강의 끝 모양에서 이어서")을 대조했어요.
- 고칠 방법: "서버에서 메뉴를 받아 오는 일은 13강에서 해요"로 바꾸고 노트의 "아직 배우지 않았어요"도 고쳐요.
- 작업 크기: 소

## localStorage에 데이터 저장하기

`training/91-react-localstorage` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 10강 끝 프로젝트에 README 실습 1~4를 순서대로 넣고 3잔 담기와 새로고침을 확인했어요. 저장만, effect로 읽기, 처음 값 함수, stringify 빼기, null, 깨진 값, 이름 오타, 비우기, 검색어 저장까지 돌렸고 적힌 결과와 같아요. 개발 서버와 빌드한 앱을 둘 다 봤어요. 사이트의 실습 칸은 코드만 읽었고 브라우저에서 따로 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4

### 심각 · rk-3-storage-1 · `training/91-react-localstorage/README.md:24`

- 원문: `10강에서 완성한 작은 카페 앱`
- 문제: 원인은 11강(90 폴더), 증상은 12강(91 폴더)이에요. 11강 README 29줄은 카드가 name, price, soldOut만 받는다고 하고 122줄 코드에는 id와 onAdd가 없어서, 같은 ~/my-cafe로 따라오면 11강에서 이미 담기가 끊겨요. 11강은 담기를 눌러 보라고 하지 않아 거기서는 드러나지 않아요. 12강은 '10강에서 완성한 앱을 그대로 써요'라고만 해서, 실습 2에서 담기를 누를 때 처음 막혀요. App의 cart와 handleAdd, Cart는 그대로 남아 있어 24줄의 설명과 견주어도 어디가 달라졌는지 알기 어려워요. 12강의 실습 코드 자체는 맞아요.
- 근거(실행): README의 코드 칸을 스크립트로 꺼내 붙이고 Vite 8.4.5, React 19, TypeScript 7.0.2, headless Chromium(5891번)에서 확인했어요. (1) 카드 파일은 10강, 카드 줄은 11강: tsc가 TS6133과 TS2739(id, onAdd 없음)로 끝나고, 담기를 누르면 onAdd is not a function, 0잔, cart는 []. (2) 11강 README 29줄대로 카드도 7강 모양: tsc는 TS6133, 눌러도 오류 없이 조용히 0잔, cart는 []. (3) 10강의 카드 줄(id, onAdd)을 남기고 필터만 더함: tsc 통과, 3잔, 14500원, F5 뒤에도 3잔. (4) 11강을 건너뛰고 10강 끝에서 시작: tsc 통과, 실습 2의 저장과 F5 뒤 [], 실습 3의 3잔, 실습 4의 깨진 값 막기가 모두 적힌 대로. 유일한 안내인 11강 README 206줄은 강사용 칸이고, 사이트는 site/lib/markdown.ts 173줄에서 '## 강사용' 뒤를 잘라 내요. 빌드된 90강, 91강 화면에서 '강사용'과 '합칠 때는'은 모두 0번 나와요.
- 고칠 방법: 먼저 11강을 고쳐요. README 122줄의 카드 줄에 id={m.id}와 onAdd={onAdd}를 남기고, 29줄도 '카드는 10강의 MenuCard를 그대로 써요'로 바꿔요(이렇게 하면 12강 실습이 모두 통과하는 것을 확인했어요). 12강 24줄에는 MenuList의 카드 줄과 MenuCard.tsx가 10강 모양인지 보는 코드와 '담기를 눌러 1잔이 되는지 확인해요'를 넣어요. MenuList에만 id와 onAdd를 넣는 첫 방법은 카드를 7강 모양으로 바꾼 수강생에게는 모자라요(TS2322, 여전히 0잔). 11강 206줄의 'onAdd={onAdd}를 더하면 돼요'도 id가 빠져 TS2741과 0잔이 나오니 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. 11강 README 122줄의 카드 줄을 그대로 붙인 상태에서 12강 실습 2~4를 하니, 담기를 세 번 눌러도 0잔이고 서랍은 []에서 안 바뀌어 '메뉴를 담으면 cart 값이 바뀌어요'와 '3잔 그대로'에 못 갔어요. 다시 이으라는 말은 11강과 12강의 README 본문, 슬라이드, 노트, 문제, 사이트 화면 어디에도 없어요.
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 91-1 · `training/91-react-localstorage/README.md:54`

- 원문: `` effect로 읽으면 저장 effect가 먼저 `[]`를 써서, 읽기 전에 서랍이 덮일 수 있어요 ``
- 문제: 17쪽의 코드와 Console은 읽기(3잔), 저장(`[]`), 다시 읽기(`[]`), 저장 순서라서 첫 읽기가 먼저예요. 덮이는 까닭은 StrictMode가 effect를 한 번 더 돌리기 때문인데, README와 문제 a1 해설(quiz.json:114)은 저장이 먼저라고만 해서 17쪽과 어긋나 보여요.
- 근거(실행): 17쪽 코드를 켰어요. 개발 서버에서는 읽기 3잔, 저장 [], 읽기 [], 저장 [] 순서로 찍히고 0잔이에요. `vite build`한 앱에서는 같은 코드로 3잔이 남았어요. 저장 effect를 위에 두면 빌드한 앱에서도 0잔이에요.
- 고칠 방법: README:54를 "effect로 읽으면 같은 순간에 저장 effect가 처음 값 []를 써요. 개발 서버는 effect를 한 번 더 돌려서 두 번째에는 []를 읽어요"로 고치고, a1 해설도 맞춰요. 배포한 앱에서도 두 effect의 순서를 바꾸면 덮인다고 한 줄 더해요.
- 작업 크기: 소

### 작음 · rk-3-storage-4 · `training/91-react-localstorage/README.md:55`

- 원문: `깨진 값에도 앱이 멈추지 않아요`
- 문제: JSON으로는 맞지만 배열이 아닌 값(null, 3)이면 try catch를 넣어도 화면이 비어요. 이 문장만 보면 어떤 값이 들어와도 괜찮다고 믿어요.
- 근거(실행): try catch 버전에서 cart를 "null"로 두면 "Cannot read properties of null (reading 'reduce')", "3"으로 두면 "cart.reduce is not a function"이 나왔어요. {깨짐과 [object Object]는 0잔으로 열렸어요.
- 고칠 방법: "JSON이 아닌 값에도"로 좁히고, 배열인지까지 보는 방법은 직접 해 보기에 있다고 한 줄 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rk-3-storage-5 · `training/91-react-localstorage/README.md:76`

- 원문: `Application 탭의 Local Storage에서 같은 값을 눈으로 확인해요`
- 문제: 위 다섯 줄의 마지막이 removeItem("count")예요. 다섯 줄을 다 치고 Application 탭을 열면 count가 없어서 "같은 값"을 찾을 수 없어요. 다섯 줄의 결과도 README에 없어요.
- 근거(실행): 다섯 줄을 차례로 치면 localStorage에 count가 남지 않아요.
- 고칠 방법: removeItem 앞에서 Application 탭을 보게 하고, 줄마다 나오는 값("3", "string", null)을 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rk-3-storage-9 · `training/91-react-localstorage/README.md:112`

- 원문: `catch (error) {`
- 문제: 그대로 넣고 81강에서 배운 npm run lint를 돌리면 쓰지 않은 error 경고가 나와요. 이유를 알려 주는 말이 없어요.
- 근거(실행): README 코드를 넣고 돌리니 "Catch parameter 'error' is caught but never used" 경고 1개가 나왔어요. tsc는 통과했어요.
- 고칠 방법: console.log(error.message)처럼 쓰거나, 경고가 나와도 된다고 한 줄 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rk-3-storage-6 · `training/91-react-localstorage/README.md:140`

- 원문: `` `SyntaxError ... is not valid JSON` ``
- 문제: 실습 4가 넣으라는 {깨짐 값의 메시지는 이 모양이 아니에요. try catch 없이 그 값을 넣은 수강생은 표에서 자기 메시지를 못 찾아요.
- 근거(실행): cart에 {깨짐을 넣고 새로고침하면 "Expected property name or '}' in JSON at position 1"이 나와요. "is not valid JSON"은 [object Object]를 넣었을 때 나와요.
- 고칠 방법: 표에 두 메시지를 나란히 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rk-3-storage-7 · `training/91-react-localstorage/practice.json:35`

- 원문: `"깨진 값 넣기\"를 누른 뒤 \"다시 불러오기\"를 눌러 보세요`
- 문제: 실습 칸에는 그 이름의 버튼이 없어요. 실제 버튼은 "깨진 값 넣고 불러오기"와 "정상 JSON 넣고 불러오기"이고, 한 번만 누르면 결과가 나와요.
- 근거(실행): 사이트에서 이 칸을 실행해 버튼 글자를 확인했어요.
- 고칠 방법: 목표 문장을 실제 버튼 이름에 맞춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 91-2 · `training/91-react-localstorage/slides/trouble.html:4`

- 원문: `16쪽`
- 문제: 막힐 때 보는 표의 "처음 값 자리에서 읽어요"가 16쪽을 가리켜요. 16쪽은 그 방법이 아니라 0잔이 되는 effect 읽기 장이고, 답은 18쪽이에요. "try / catch"도 23쪽이 아니라 24쪽이에요.
- 근거(화면): deck.json의 순서를 셌어요. 16번째는 loadfx(effect로 읽기), 18번째는 lazy(처음 값 자리), 23번째는 ebroken, 24번째는 etry예요. 29쪽 화면에서도 16쪽, 23쪽으로 보여요.
- 고칠 방법: 16쪽을 18쪽으로, 23쪽을 24쪽으로 고쳐요.
- 작업 크기: 소

### 작음 · rk-3-storage-8 · `training/91-react-localstorage/slides/why2.html:11`

- 원문: `App.tsx:33`
- 문제: 왼쪽 코드에서 console.log는 35번째 줄인데 Console은 App.tsx:33이라고 가리켜요. Console의 줄 번호로 코드를 찾는 연습이 어긋나요. order.html 21번째 줄의 "실제로 찍힌 줄"도 다섯 줄 가운데 넷만 옮겼어요.
- 근거(원문대조): 같은 파일 5번째 줄의 코드 칸에 35번이 붙어 있어요. order.html의 코드를 돌리면 저장 [] 줄이 하나 더 찍혀요.
- 고칠 방법: 두 번호를 맞추고, order.html에는 "앞의 네 줄"이라고 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rk-3-storage-2 · `training/91-react-localstorage/slides/xclear.html:12`

- 원문: `아예 서랍에서 이름을 빼고 싶을 때는`
- 문제: 이 말대로 handleClear에 removeItem을 넣어도 cart 이름은 안 사라져요. 비우기가 state를 []로 바꾸고, 저장 effect가 바로 "[]"를 다시 넣어요. 20번째 줄 노트도 같아요.
- 근거(실행): handleClear에서 setCart([]) 앞과 뒤에 각각 removeItem("cart")를 넣고 비우기를 눌렀어요. 두 번 모두 localStorage의 cart가 "[]"였어요.
- 고칠 방법: 저장 effect에서 장바구니가 비었을 때 removeItem을 부르게 하거나, "저장 effect가 있으면 []가 다시 들어가요"를 붙여요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 서버에서 데이터 불러오기

`training/92-react-fetch` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 실습 1~5를 10강 끝과 12강 끝 프로젝트에 그대로 넣어 돌렸고, 덱의 시작 코드로도 돌렸어요. CORS, await 빠뜨림, async effect, 404, proxy 없음, 서버 꺼짐, effect 밖의 fetch를 모두 켜 봤어요. 25~26쪽의 메뉴 한 줄 더하기와 검색은 돌리지 않았어요. 사이트의 실습 칸은 코드만 읽었고 브라우저에서 따로 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 92-1 · `training/92-react-fetch/README.md:127`

- 원문: `` `src/data/menu.ts`에는 `Menu` 타입만 남겨요 ``
- 문제: 10강이나 12강 끝의 `~/my-cafe`에서 그대로 하면 흰 화면이 돼요. 10강의 App은 `handleAdd`에서 `menus`를 import해 쓰는데 그 배열을 지우라고 하고, App을 고치라는 말은 없어요. README:27은 App이 Header, MenuList, Footer만 그린다고 적어서 10강의 진짜 끝(Cart가 있어요)과 달라요. README:146의 `onAdd: () => void`도 맞지 않아요. 덱은 장바구니를 뺀 다른 시작 코드로 만들었고 그 말은 접힌 강사용(README:260)에만 있어요. 14강도 이 코드를 이어 써요.
- 근거(실행): 10강 끝과 12강 끝 프로젝트에 실습 3, 4를 그대로 넣었어요. 둘 다 `SyntaxError: The requested module '/src/data/menu.ts' does not provide an export named 'menus'`가 나고 화면이 비어요. proxy까지 넣고 새로고침해도 같아요. tsc는 TS2724, TS7006, TS2322 세 건이에요. 덱의 시작 코드(tools/pages/ok)로는 카드 4장이 나와요.
- 고칠 방법: 실습 3에 App 고치기를 넣어요. `handleAdd(menu: Menu)`가 메뉴를 통째로 받게 하고, MenuList는 `onAdd: (menu: Menu) => void`와 `onAdd={() => onAdd(m)}`로 써요. 11강과 12강까지 이어진 코드에 넣어 보니 3잔 담기와 새로고침 뒤 3잔은 됐어요. 그런데 `menus.json`과 새 `Menu` 타입에 `category`가 없어서 TS2339가 한 건 남고, 11강의 커피 버튼을 누르면 0개가 나와요. 그래서 `menus.json`과 타입에 `category`를 넣거나, 11강의 분류 버튼을 지우는 단계를 실습에 적어야 해요. README:27, README:146, 15쪽 노트, 14강의 시작 코드도 같이 맞춰요.
- 작업 크기: 대
- 재확인: 심각 그대로. 10강 끝과 12강 끝 코드에서 `menu.ts`에 타입만 남기니 둘 다 `does not provide an export named 'menus'`로 흰 화면이 되고, proxy를 적은 뒤에도 파이썬 서버에 요청이 한 줄도 안 갔어요. 교안이 가정한 시작 코드(tools/pages/ok)에서는 적힌 대로 카드 네 장이 나오지만, 그 상태로 되돌리라는 말은 사이트에서 빠지는 강사용 절에만 있고 문제 해결 표에도 이 메시지가 없어요.

### 심각 · 92-2 · `training/92-react-fetch/README.md:204`

- 원문: `앱 코드는 한 글자도 안 고쳐도 4300원이 보여요`
- 문제: 가격을 고치고 바로 새로고침하면 4500원이 그대로 보일 때가 많아요. 파이썬 서버가 `Cache-Control`을 안 보내서 브라우저가 파일 나이의 10%쯤 되는 시간 동안 받아 둔 답을 다시 써요. 파일을 만든 지 30분이면 3분쯤이에요. 요청이 "두 줄 찍혀요"(README:195, 14쪽)도 한 줄이나 0줄이 돼요. 캐시 이야기가 없어서 수강생은 자기가 틀렸다고 생각해요. README:54의 "불러올 때마다 새 메뉴가 와요"도 같은 문제예요.
- 근거(실행): tools/cache92.cjs, python http.server, headless Chromium, 2026-12-22
- 고칠 방법: 코드를 `fetch("/api/menus.json", { cache: "no-store" })`로 바꾸고 "브라우저가 받아 둔 답을 다시 쓰지 않게 해요" 한 줄을 붙여요. 서버를 끄는 경우에서 이 방법이 듣는 것을 확인했어요. 14쪽의 200과 304는 두 줄 모두 200으로 바뀌니 다시 찍어요. 24쪽 실험 칸에 "캐시 때문에 옛 가격이 보일 때" 장면을 더하면 좋아요.
- 작업 크기: 중
- 재확인: 큼에서 심각으로 바꿈. 주 세션이 다시 재 봤어요. 만든 지 30분 된 파일과 하루 된 파일은 고치고 새로 고침해도 옛값이 나와요. 방금 만든 파일만 적힌 대로 바뀌어요. cache no-cache를 넣으면 풀려요.

### 작음 · rx-4-92-3 · `training/92-react-fetch/README.md:88`

- 원문: `Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ...`
- 문제: 리눅스에서 찍은 출력이라 맥 수강생 화면과 달라요. 맥은 주소가 ::로, 요청 줄은 127.0.0.1 대신 ::1로 시작해요. 14강 25쪽은 ::로 적어서 두 강의도 서로 달라요.
- 근거(실행): 이 맥에서 uv run python(3.14.1)으로 켜니 "Serving HTTP on :: port …"와 "::1 - - […]"가 찍혔어요.
- 고칠 방법: 출력 아래에 "맥에서는 0.0.0.0 자리에 ::, 127.0.0.1 자리에 ::1이 보여요. 뜻은 같아요"를 한 줄 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rx-4-92-4 · `training/92-react-fetch/README.md:227`

- 원문: `## 문제 해결`
- 문제: 이 실습에서 바로 만나기 쉬운 두 오류가 표에 없어요. 서버를 켠 터미널을 두고 다른 터미널에서 또 켜면 8000번이 이미 쓰인다는 오류가 나고, 메뉴를 더할 때 앞 줄의 쉼표를 빠뜨리면 카드가 모두 사라져요.
- 근거(실행): 같은 포트로 한 번 더 켜니 "OSError: [Errno 48] Address already in use", 쉼표를 뺀 menus.json은 "Expected ',' or ']' after array element in JSON at position …"이 났어요.
- 고칠 방법: 표에 두 줄을 더해요. 포트는 먼저 켠 터미널에서 Ctrl+C로 끄기, 쉼표는 앞 줄 끝을 확인하기로 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 92-3 · `training/92-react-fetch/slides/e_off.html:9`

- 원문: `TypeError: Failed to execute 'json' on 'Response': Unexpected end of JSON input`
- 문제: 서버가 꺼졌을 때 나는 오류의 종류가 `TypeError`로 적혀 있는데 실제는 `SyntaxError`예요. 14강 4쪽과 8쪽은 같은 오류를 `SyntaxError`로 적어서 두 강의가 서로 달라요. Vite 터미널의 글자도 Node.js 26에서는 `Error: connect ECONNREFUSED 127.0.0.1:8000`이 아니라 `AggregateError [ECONNREFUSED]:`로 나와요.
- 근거(실행): 파이썬 서버를 끄고 열었어요. Chromium 160: `SyntaxError: Unexpected end of JSON input`, `e instanceof SyntaxError`는 true. Vite 8.4.5, Node.js 26.14.0: `http proxy error: /api/menus.json` 다음 줄이 `AggregateError [ECONNREFUSED]:`.
- 고칠 방법: 23쪽의 `TypeError`를 `SyntaxError`로 고쳐요. 터미널 줄 옆에 "컴퓨터에 따라 AggregateError로 나와요. ECONNREFUSED만 찾으면 돼요"를 적고 문제 e3도 맞춰요.
- 작업 크기: 소

### 작음 · rx-4-92-5 · `training/92-react-fetch/slides/fetch3.html:4`

- 원문: `자바스크립트 12강 동기와 비동기`
- 문제: 10쪽에서 한 번 넘기면 새 제목 "13강 서버에서 받기"가 옛 제목 위에 덮이는데, 새 제목이 더 짧아서 옛 제목의 뒷부분 "기와 비동기"가 옆에 남아요.
- 근거(화면): 배포용 HTML을 1280×720으로 열어 10쪽을 끝까지 넘긴 뒤 3.5초 기다려도 "13강 서버에서 받기 ㅣ기와 비동기"로 보였어요. shots/92-react-fetch/10.jpg도 같아요.
- 고칠 방법: 새 제목의 바탕 너비를 옛 제목만큼 넓히거나, 옛 제목이 새 제목이 나올 때 사라지게 해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rx-4-92-6 · `training/92-react-fetch/slides/result.html:16`

- 원문: `92 const [menus, setMenus]`
- 문제: 화면에 폴더 번호가 강의 번호처럼 남아 있어요. 10쪽 편집기의 "92 · 메뉴 기다리기", 15쪽의 "89"와 "92"가 그래요. 수강생은 10강, 13강으로 알고 있고, 편집기 줄 번호로 읽힐 수도 있어요. 사이트의 직접 해 보기에도 "93번에서 배울 대기 안내"가 있어요.
- 근거(화면): 슬라이드 HTML과 site/content/experiments.json 3447행을 확인했어요. 15쪽의 두 줄은 앞에 줄 번호처럼 89, 92가 붙어 있어요.
- 고칠 방법: "10강", "13강"으로 바꾸고 직접 해 보기의 "93번"은 "14강"으로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 로딩과 오류 상태 처리

`training/93-react-loading-error` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 13강 README 코드가 흰 화면이 되어 덱의 시작 코드(base92)에서 이어서 돌렸어요. 느린 서버, 꺼진 서버, 404, res.ok 없음, setError 없음, 밖의 try, async effect, 다시 시도, error 안 비우기를 모두 봤어요. 느림과 502 일부는 Playwright로 답을 늦추거나 바꿔 만들었고, 서버를 끄고 켜는 실습은 진짜 파이썬 서버로 봤어요. 사이트의 실습 칸은 코드만 읽었고 브라우저에서 따로 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4

### 심각 · 93-1 · `training/93-react-loading-error/README.md:95`

- 원문: `` 파이썬 서버를 `Ctrl+C`로 끄고 페이지를 새로 열어 "메뉴를 불러오지 못했어요"가 뜨는지 봐요 ``
- 문제: 서버를 꺼도 메뉴 카드가 그대로 나와서 이 강의의 중심 실습을 할 수 없어요. 파이썬 서버가 `Last-Modified`만 보내고 `Cache-Control`을 안 보내서, 브라우저가 받아 둔 `menus.json`을 파일 나이의 10%쯤 되는 시간 동안 다시 써요. 10분 된 파일은 1분쯤, 어제 만든 파일이면 두 시간이 넘어요. 개발자 도구를 열어 두기만 해서는 달라지지 않고, 강력 새로고침도 소용없었어요. 오류 글이 안 나오니 5번의 다시 시도 버튼도 누를 수 없어요. 25쪽과 27쪽의 확인 순서도 같아요. 6번의 주소 오타(404)는 하루 된 파일에서도 적힌 대로 오류 안내가 나와요.
- 근거(실행): 강의 완성 코드(tools/pages/retry)로 서버를 켜고 한 번 연 뒤, 서버를 끄고 새로고침했어요. 파일을 막 만들었을 때만 오류 글이 나오고, 30분, 60분, 하루 지난 파일은 카드가 그대로 나왔어요. 설치된 Chrome 159에서도 60분 파일로 같았어요. `{ cache: "no-store" }`를 넣자 60분 파일에서도 오류 글이 나왔어요. 13강의 92-2와 원인이 같아요.
- 고칠 방법: 13강과 14강의 fetch를 모두 `fetch("/api/menus.json", { cache: "no-cache" })`로 바꾸고, 받아 둔 것을 쓰기 전에 서버에 꼭 물어보라는 뜻이라고 한 줄 적어요. 하루 된 파일로 재 보니 가격 고치기, 서버 끄기, 다시 시도가 모두 적힌 대로 됐고, 13강이 설명하는 200과 304 두 줄도 그대로 나왔어요. `no-store`도 화면은 같지만 요청 줄이 200 두 줄로 바뀌어서 13강 README:198, 14쪽, 문제 r2까지 고쳐야 해요. 급하면 README:95에 "F12 Network 탭의 Disable cache를 켜고, 개발자 도구를 연 채로"를 먼저 넣어요.
- 작업 크기: 중
- 재확인: 심각 그대로. 강의 완성 코드(tools/pages/retry)로 재 보니 `menus.json`이 10분, 1시간, 하루, 닷새 지난 경우 서버를 끄고 새로 열기, 새 탭, F5, 강력 새로고침을 해도 모두 메뉴 카드가 그대로 나왔어요. 오류 안내는 방금 만든 파일이거나 Disable cache를 켰을 때만 나왔고, 오류가 없으니 5번의 다시 시도 버튼도 없었어요.

### 큼 · rx-4-93-2 · `training/93-react-loading-error/slides/rt4.html:12`

- 원문: `서버가 늦게 답해요`
- 문제: 세 화면을 직접 만들어 보라고 하면서 느린 서버를 만드는 방법은 없어요. 27쪽 셋째 칸은 결과 화면만 있고 확인 순서 1~6에도 빠져 있어요. 내 컴퓨터의 서버는 바로 답해서 "불러오는 중이에요"가 눈에 안 보여요. 이 강의의 첫 장면과 loading의 까닭을 내 앱에서 확인할 수 없고, 코드를 맞게 적었는지도 알 수 없어요. 느린 화면은 덱을 만들 때 요청을 늦춰 찍었다는 말만 노트에 있어요.
- 근거(실행): 완성 코드를 로컬 서버로 열어 화면을 프레임마다 봤더니 불러오는 중 글이 떠 있는 시간이 세 번 모두 20~25ms였어요. README, 슬라이드, 노트에서 throttling, Slow, 늦추는 코드를 찾았지만 없었어요. 사이트 실습 칸 r93a에서만 1초 동안 볼 수 있어요.
- 고칠 방법: fetch 앞에 await new Promise((r) => setTimeout(r, 3000));을 잠깐 넣었다가 지우는 단계를 실습 3 뒤에 넣어요. 자바스크립트 12강에서 배운 모양이라 새 도구가 필요 없어요. 27쪽 확인 순서에도 한 줄 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 큼 · 93-3 · `training/site/content/experiments.json:3502`

- 원문: `메뉴보다 오류 화면을 먼저 보여 주는 조건에 걸려요`
- 문제: 23쪽 실험 칸은 error를 안 비우면 "다시 시도"만 보인다고 하고, 같은 23쪽 슬라이드와 README:119, 문제 e2는 오류 글과 메뉴가 같이 보인다고 해요. 실험 칸은 강의 코드와 다른 조건을 쓰는데 그 말이 없어서 같은 쪽에서 답이 둘이 돼요.
- 근거(실행): 23쪽 코드로 서버를 끈 채 열고, 켠 뒤 다시 시도를 눌렀어요. 기다리는 동안 불러오는 중 글과 오류 글이 같이 보였고, 답이 온 뒤에는 오류 글과 담기 버튼 3개가 같이 보였어요. 사이트 r93d도 둘 다 보여요. 같은 쪽의 직접 해 보기는 기다릴 때 "불러오는 중"만, 끝난 뒤 "오류 · 다시 시도"만 보여 줬어요.
- 고칠 방법: 실험 칸의 세 번째 장면과 정답을 "오류 글과 메뉴 4개가 같이"로 바꿔요. 30쪽 요약의 `{!loading && !error && …카드}`도 완성 코드에 맞춰 안내 글 조건으로 고쳐요.
- 작업 크기: 소
- 재확인: 작음에서 큼으로 바꿈. 낱말 차이가 아니라 같은 실수의 결과를 서로 다르게 가르쳐요. 직접 해 보기의 확인 질문은 "다시 시도"를 맞는 답, "메뉴 4개"를 틀린 답으로 두는데, 이 강의의 코드와 확인 문제 e2는 둘이 같이 보인다고 해요. 3493행의 "loading을 켜면 이전 오류 문구가 잠시 가려져요"도 이 강의 코드에서는 사실이 아니에요. 30쪽 요약과 README 75행도 카드에 조건이 있는 것처럼 적어 26쪽 완성 코드와 달라요.

### 작음 · 93-2 · `training/93-react-loading-error/README.md:84`

- 원문: `python3 -m http.server 8000`
- 문제: 13강은 `uv run python -m http.server 8000`으로 켰는데 여기서는 `python3`로 바뀌어요. README:27과 25쪽도 같아요. 수업대로 uv만 설치한 Windows에는 `python3` 명령이 없을 수 있어요. 레포 규칙도 실습 명령은 `uv run`이 기본이에요.
- 근거(원문대조): 13강 README:16과 14강 README:27, 84, slides/rt2.html:8, training/CLAUDE.md의 파이썬 규칙을 대조했어요. Windows에서 돌려 보지는 않았어요.
- 고칠 방법: 세 곳을 `uv run python -m http.server 8000`으로 맞춰요.
- 작업 크기: 소

### 작음 · rx-4-93-4 · `training/93-react-loading-error/README.md:94`

- 원문: `` 3. JSX에 `{loading && ...}`, `{error && ...}`, `{!loading && !error && shown.length === 0 && ...}`를 더해요. ``
- 문제: 9강에서 적은 shown.length === 0 줄을 바꾸라는 말이 없어 그대로 "더하면" 서버가 꺼졌을 때 오류 글과 "찾는 메뉴가 없어요"가 같이 나와요. 다시 시도 버튼의 JSX도 README에 없고, 슬라이드에서는 className 끝이 …로 잘려 그대로 옮길 수 없어요.
- 근거(실행): 13강을 마친 폴더에 1~3번을 적힌 대로 더하고 서버를 끄니 "메뉴를 불러오지 못했어요 | 찾는 메뉴가 없어요"가 함께 보였어요. 24쪽 57, 60, 61줄과 26쪽 57줄이 …로 끝나요.
- 고칠 방법: "9강의 없어요 줄은 이 줄로 바꿔요"를 적고, 실습 3과 5에 JSX 전체를 README 코드 칸으로 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.
