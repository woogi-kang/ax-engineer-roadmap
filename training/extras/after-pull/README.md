# 번외 · pull 받은 뒤 프로젝트가 안 돌아갈 때

> 정규 챕터에 들어가지 않는 번외 자료예요. 팀 프로젝트에서 `git pull origin main`을 받은 뒤 `npm run dev`가 안 될 때, 바뀐 파일을 읽고 무엇을 맞춰야 하는지 순서대로 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/after-pull/after-pull-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/after-pull/after-pull-slides.pdf) | [06 · 팀 레포에서 같이 작업하고 충돌 풀기](../../06-team-repo), [80 · React 1: nvm과 npm, Node 버전 고르고 패키지 받기](../../80-nvm-npm), [95 · Next.js 2: 설치와 프로젝트 구조](../../95-nextjs-setup), [102 · Next.js 9: 이미지, 폰트, 환경 변수](../../102-next-assets-env), [109 · Next.js 16: Context에서 Zustand로](../../109-next-zustand) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

94~103의 Next.js 수업과 06 팀 저장소 수업을 본 뒤에 보면 좋아요. 예제는 수업에서 만든 우리 카페 앱(`cafe-app`)을 kim, lee, park 세 사람이 같이 고치는 상황이에요. 비밀 값을 팀원에게 전하는 방법은 [번외 · 비밀 값 나누기와 새어 나갔을 때](../secrets-sharing)에서, 충돌 표시를 읽는 기본은 [06](../../06-team-repo)에서 다뤄요.

## 이런 분께 맞아요

- pull 받고 `npm run dev`를 켰더니 `Module not found: Can't resolve`가 나요.
- `package-lock.json`에 충돌이 났는데 어디를 고쳐야 할지 모르겠어요.
- 팀원은 되는데 나만 `undefined`가 들어간 에러가 나요.
- 막히면 일단 `.next`부터 지우고 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3–5 | pull 뒤 500 에러, 막혔을 때 보는 다섯 단계, `git diff --stat HEAD@{1}`로 바뀐 파일 읽기 |
| 1. 패키지가 늘었을 때 | 6–10 | `package.json`과 `node_modules`, `Module not found`, `npm install`, `npm ci`, lock이 안 맞을 때의 `EUSAGE` |
| 2. package-lock.json 충돌 | 11–14 | `pull.rebase false`, 두 파일 충돌과 `EJSONPARSE`, 충돌 표시 읽기, `git restore --theirs` 뒤 `npm install` |
| 3. 환경 변수가 늘었을 때 | 15–17 | `.env.example`과 `.env.local`, `Failed to parse URL from undefined`, 복사해서 채우기와 `Reload env` |
| 4. Node 버전과 마지막 점검 | 18–21 | `.nvmrc`와 `engines`, `EBADENGINE`, `nvm use`, 포트 3000, `.next` 캐시 |
| 실제 상황과 정리 | 22–25 | 여러 파일이 같이 바뀐 아침, 내가 바꿨을 때 같이 올릴 것, 막힐 때 표, 한 장 요약 |

## 핵심 개념

### 막혔을 때 보는 순서

1. 바뀐 파일 보기: pull 출력의 파일 목록, 지나갔으면 `git diff --stat HEAD@{1}`
2. 패키지 목록: `package.json`, `package-lock.json`이 있으면 `npm install`
3. 환경 변수: `.env.example`이 있으면 늘어난 이름을 `.env.local`에 채우기
4. Node 버전: `.nvmrc`, `engines`가 있으면 `nvm use`
5. 캐시와 포트: 앞에서 안 풀렸을 때만 `rm -rf .next`

앞 단계에서 풀리면 뒤는 안 해도 돼요. `HEAD@{1}`은 pull 바로 전의 내 main이라서, 지금과 비교하면 pull로 들어온 것만 보여요.

### 목록과 실제 파일

| 파일 | GitHub에 올라가나요 | 하는 일 |
| --- | :---: | --- |
| `package.json` | 올라가요 | 받을 패키지 목록 |
| `package-lock.json` | 올라가요 | npm이 적은 정확한 버전과 위치. 손으로 고치지 않아요 |
| `node_modules/` | 안 올라가요 | 실제 패키지 파일. 각자 `npm install`로 받아요 |
| `.env.example` | 올라가요 | 환경 변수 이름과 예시 값 |
| `.env.local` | 안 올라가요 | 내 컴퓨터의 진짜 값 |
| `.nvmrc` | 올라가요 | 팀이 쓰는 Node 버전 |

### npm install과 npm ci

| | `npm install` | `npm ci` |
| --- | --- | --- |
| `node_modules` | 있는 건 두고 없는 것만 받아요 | 지우고 처음부터 다시 깔아요 |
| `package-lock.json` | 필요하면 고쳐요 | 고치지 않아요 |
| lock과 `package.json`이 다르면 | lock을 맞춰요 | `EUSAGE` 에러로 멈춰요 |

pull 뒤에는 보통 `npm install`이면 돼요. `npm ci`는 lock에 적힌 그대로 깨끗하게 다시 깔고 싶을 때 써요.

### package-lock.json 충돌

`package.json`은 충돌 표시를 읽고 두 패키지를 다 남겨요. `package-lock.json`은 손으로 고치지 않고, 한쪽을 고른 뒤 `npm install`로 다시 만들어요. `git restore`는 07에서 배웠고, `--theirs`는 충돌 난 파일을 들어온 쪽 내용으로 되돌리는 옵션이에요.

## 실습

103에서 GitHub에 올린 `cafe-app`이 `~/practice/cafe-app`에 있다고 생각하고 적었어요. 같은 저장소를 폴더 하나에 더 clone해서 팀원 역할을 해요. `내아이디`는 내 GitHub 아이디로 바꿔요. `#` 뒤는 설명이라 치지 않아도 돼요.

### 1. 팀원이 패키지를 넣은 상황 만들기

```bash
cd ~/practice
git clone https://github.com/내아이디/cafe-app.git cafe-app-lee
cd cafe-app-lee
npm install
npm install dayjs                   # 팀원이 패키지를 넣어요
git add package.json package-lock.json
git commit -m "chore: dayjs 설치"
git push origin main
```

### 2. 내 폴더에서 pull 받고 읽기

```bash
cd ~/practice/cafe-app
git pull origin main
git diff --stat HEAD@{1}            # package.json, package-lock.json이 보여요
git diff HEAD@{1} -- package.json   # + "dayjs" 한 줄
ls node_modules/dayjs               # No such file or directory
npm install                         # added 1 package
ls node_modules/dayjs
npm run dev
```

### 3. 환경 변수 맞추기

```bash
git diff HEAD@{1} -- .env.example   # 늘어난 이름이 있는지 봐요
cp .env.example .env.local          # .env.local이 아예 없을 때만. 있으면 늘어난 줄만 더해요
cat .env.local
npm run dev                         # 시작 화면에 - Environments: .env.local
```

### 4. Node 버전 맞추기

```bash
cat .nvmrc
node -v
nvm use                             # Windows의 nvm-windows는 nvm use 26처럼 버전을 적어요
npm install
```

> **주의** `package-lock.json`에 충돌이 나면 파일을 열어 손으로 고치지 않아요. `package.json`만 고친 뒤 `git restore --theirs package-lock.json`, `npm install`, `git add package.json package-lock.json`, `git commit -m "fix: package-lock.json 충돌 해결"` 순서로 해요.

실습이 끝나면 `cafe-app-lee` 폴더는 지워도 돼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git diff --stat HEAD@{1}` | pull로 바뀐 파일 목록 |
| `git diff HEAD@{1} -- 파일` | 그 파일에서 바뀐 줄 |
| `npm install` | 목록에 있는데 없는 패키지 받기, lock 맞추기 |
| `npm install 패키지이름` | 패키지 넣기 (`package.json`과 lock이 같이 바뀌어요) |
| `npm ci` | `node_modules`를 지우고 lock대로 다시 깔기 |
| `git config --global pull.rebase false` | pull할 때 merge로 합치기 (처음 한 번) |
| `git restore --theirs 파일` | 충돌 난 파일을 들어온 쪽 내용으로 |
| `cp .env.example .env.local` | 환경 변수 파일 만들기 |
| `nvm use` | `.nvmrc`의 Node 버전으로 바꾸기 |
| `npm run dev -- -p 3001` | 포트를 정해서 개발 서버 켜기 |
| `rm -rf .next` | Next.js 캐시 지우기 (맨 마지막에) |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `Error: Module not found: Can't resolve 'zustand'` | 팀원이 패키지를 넣었는데 내 `node_modules`에 없어요. `npm install` |
| ``npm error `npm ci` can only install packages when your package.json and package-lock.json or npm-shrinkwrap.json are in sync.`` | `package.json`만 바뀌고 lock이 그대로예요. `npm install`로 lock을 맞추고 두 파일을 같이 커밋해요 |
| `fatal: Need to specify how to reconcile divergent branches.` | pull 방식 설정이 없어요. `git config --global pull.rebase false` 뒤에 다시 pull |
| `CONFLICT (content): Merge conflict in package-lock.json` | 둘 다 패키지를 넣었어요. `package.json`은 두 줄 다 남기고, lock은 `git restore --theirs` 뒤 `npm install` (슬라이드 14쪽) |
| `npm error code EJSONPARSE` | `package.json`에 충돌 표시가 남아 있어요. 충돌부터 풀어요 |
| `TypeError: Failed to parse URL from undefined/api/menus.json` | `.env.local`에 `MENU_API_URL`이 없어요. `.env.example`을 보고 채워요 |
| `npm warn EBADENGINE Unsupported engine` | 내 Node가 팀의 `engines` 조건과 달라요. `nvm use` 뒤 다시 `npm install` |
| `npm error code EBADENGINE` | 팀이 `.npmrc`에 `engine-strict=true`를 두었어요. `nvm use` 뒤 다시 설치 |
| `⚠ Port 3000 is in use by process 11329, using available port 3001 instead.` | 다른 프로그램이 3000을 써요. 브라우저에서 3001로 열어요 |
| `⨯ Another next dev server is already running.` | 같은 프로젝트를 이미 켜 뒀어요. 그 터미널에서 Ctrl+C로 끄거나 나온 주소로 들어가요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성. 터미널에 넣은 출력 줄을 demo-output.txt와 대조해요
  demo.sh          임시 폴더에서 kim, lee, park 세 사람의 cafe-app을 만들어 장면을 실제로 실행
  demo-output.txt  demo.sh가 남긴 출력
after-pull-slides.html  배포용 HTML
after-pull-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 터미널이나 파일 하나를 크게 두고, 설명은 지시선과 펜 표시로 그 위에 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골랐어요. 첫 실패 장면만 터미널이 흔들리고, 큰 그림은 점이 다섯 단계를 지나가요. 긴 `npm install` 출력은 화면이 따라 내려가고, `npm ci`의 350은 숫자가 올라가요. lock 충돌 장은 코드 모핑, 실행 막대, 값 바꾸기를 쓰고, 환경 변수 장은 코드의 자리와 에러의 `undefined`를 펜 곡선으로 이어요. 글자가 한 자씩 찍히는 효과는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../../tools)에 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh                  # 임시 폴더에서 실행하고 tools/demo-output.txt를 새로 써요
python3 tools/gen.py slides         # 출력이 바뀌면 WARN 줄로 알려 줘요
node ../../tools/check.js slides shots
node ../../tools/build_player.js slides after-pull-slides.html
node ../../tools/export.js slides after-pull-slides.pdf
```

`demo.sh`는 `mktemp -d`로 만든 임시 폴더 안에서만 설치하고, 끝나면 그 폴더와 켠 서버를 모두 지워요. 공식 npm 레지스트리에서 `create-next-app`, `zustand`, `dayjs`, `@tanstack/react-query`를 받아요. 저장소 대신 임시 폴더의 bare 저장소를 쓰고, 출력의 주소와 경로는 `https://github.com/kim/cafe-app`, `/Users/kim`으로 바꿔 적어요. 다시 실행하면 커밋 해시, 걸린 시간, PID는 달라져요.

**버전 (2026-12-17 확인)**

- 레지스트리 최신: next 16.5.3, create-next-app 16.5.3, react·react-dom 19.3.1, zustand 5.1.0, @tanstack/react-query 5.108.7, dayjs 1.11.23. npm 최신은 12.2.3이지만 수업에 맞춰 npm 11.21.3을 임시 폴더에 받아 썼어요.
- 실행 환경: Node.js 22.23.5, npm 11.21.3, git 2.43.0. 수업의 Node 26은 이 환경에 없어서, Node 22를 팀의 Node 26과 다른 버전으로 두고 `EBADENGINE`을 보여 줬어요.
- `nvm use` 출력(19쪽)은 80에서 녹화한 실제 출력이고, 폴더 경로만 `cafe-app`으로 바꿨어요.
- Next.js 16.5.3은 기본으로 Cache Components가 켜져 있어요. 그래서 `data/menus.ts`에 `"use cache"`를 넣었고, 날짜 예제는 고정 날짜를 썼어요. 안 그러면 개발 서버가 prerender 경고를 함께 찍어요.

**공식 문서에서 확인한 것**

이 환경에서는 docs.npmjs.com, nextjs.org, git-scm.com이 막혀 있어서, 같은 문서가 들어 있는 공식 패키지와 원본 저장소를 읽었어요.

- npm 11.21.3 패키지의 `docs/content/commands/npm-ci.md` (https://docs.npmjs.com/cli/v11/commands/npm-ci): lock 파일이 꼭 있어야 하고, package.json과 안 맞으면 에러로 멈추고, `node_modules`를 지우고 깔고, package.json과 lock을 고치지 않아요. 별명은 `clean-install`.
- 같은 패키지의 `docs/content/configuring-npm/package-json.md` (https://docs.npmjs.com/cli/v11/configuring-npm/package-json#engines): `engines`는 권고이고 경고만 낸다고 적혀 있어요. 문서는 의존성으로 설치될 때를 말하지만, 실제로는 프로젝트 자체에서 `npm install`을 해도 `npm warn EBADENGINE`이 나왔어요.
- 같은 패키지의 `docs/content/using-npm/config.md` (https://docs.npmjs.com/cli/v11/using-npm/config#engine-strict): `engine-strict`를 켜면 맞지 않는 버전에서 설치를 거부해요.
- next 16.5.3 패키지의 `dist/docs/app/guides/environment-variables.md` (https://nextjs.org/docs/app/guides/environment-variables): `.env*` 파일을 `process.env`로 읽고, `NEXT_PUBLIC_` 값은 빌드할 때 코드에 들어가요.
- 같은 패키지의 `dist/docs/app/api-reference/cli/next.md` (https://nextjs.org/docs/app/api-reference/cli/next): `next dev -p`, 기본 포트 3000, 환경 변수 `PORT`.
- nvm README (https://github.com/nvm-sh/nvm#nvmrc): 프로젝트의 `.nvmrc`를 `nvm use`, `nvm install`이 버전을 안 적었을 때 읽어요.
- `git diff --stat HEAD@{1}`, `git restore --theirs`는 git 2.43.0에서 실제로 실행해 결과를 확인했어요.

**브리프와 다르게 옮긴 곳**

- 환경 변수를 바꾼 뒤 개발 서버를 꼭 다시 켜야 한다고 하지 않았어요. Next.js 16.5.3 개발 서버는 `.env.local`이 생기자 `Reload env: .env.local`을 찍고 다음 요청부터 200을 줬어요. 그래서 "켤 때 읽고, 개발 중에는 파일이 바뀌면 다시 읽는다, 그래도 그대로면 껐다 켠다"로 적었어요.

</details>

---

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->
