# 터미널과 Git 16강 · pull 후 실행 오류 해결하기

> 팀 프로젝트에서 `git pull origin main`을 받은 뒤 `npm run dev`가 안 될 때, 바뀐 파일을 읽고 무엇을 맞춰야 하는지 순서대로 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/124-after-pull/after-pull-slides.html) · [PDF 받기](https://axroadmap.com/decks/124-after-pull/after-pull-slides.pdf) | [터미널과 Git 15강 · 이슈로 업무 나누기](../123-issue-planning) | [터미널과 Git 17강 · API 키와 환경 변수 관리](../125-secrets-sharing) |

<!-- /curriculum:top -->

Next.js 1~10강과 7강 팀 저장소 수업을 본 뒤에 보면 좋아요. 예제는 13강에서 만든 우리 카페 앱(`cafe-app`)을 kim, lee, park 세 사람이 같이 고치는 상황이에요. 비밀 값을 팀원에게 전하는 방법은 [터미널과 Git 17강 · API 키와 환경 변수 관리](../125-secrets-sharing)에서, 충돌 표시를 읽는 기본은 [06](../06-team-repo)에서 다뤄요.

## 이런 분께 맞아요

- pull 받고 `npm run dev`를 켰더니 `Module not found: Can't resolve`가 나요.
- `package-lock.json`에 충돌이 났는데 어디를 고쳐야 할지 모르겠어요.
- 팀원은 되는데 나만 `undefined`가 들어간 에러가 나요.
- 막히면 일단 `.next`부터 지우고 봐요.

## 시작하기 전에

실습은 [터미널과 Git 13강 · 팀 저장소 처음 설정하기](../121-team-repo-setup)에서 만들고 15강에서 메뉴 화면을 넣은 `~/practice/cafe-app`에서 해요. 폴더가 없으면 13강 실습 0번부터 5번까지 먼저 해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 cafe-app 폴더에 덮어써요.

13강을 건너뛰고 Next.js 10강에서 올린 `next-cafe`로 해도 돼요. 이때는 두 줄을 바꿔요. 실습 1번의 clone 주소는 `https://github.com/내아이디/next-cafe.git`, 실습 2번의 첫 줄은 `cd ~/next-cafe`예요. `app/page.tsx`는 통째로 바꾸지 말고 dayjs 두 줄과 `<p>` 두 줄만 더해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3–5 | pull 뒤 500 에러, 막혔을 때 보는 다섯 단계, `git diff --stat HEAD@{1}`로 바뀐 파일 읽기 |
| 1. 패키지가 늘었을 때 | 6–10 | `package.json`과 `node_modules`, `Module not found`, `npm install`, `npm ci`, lock이 안 맞을 때의 `EUSAGE` |
| 2. package-lock.json 충돌 | 11–14 | `pull.rebase false`, 두 파일 충돌과 `EJSONPARSE`, 충돌 표시 읽기, `git restore --theirs` 뒤 `npm install`, 내 이름표에서 풀어 push |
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

앞 단계에서 풀리면 뒤는 안 해도 돼요.

### HEAD@{1}은 바로 전 자리

`HEAD@{1}`은 HEAD가 바로 전에 있던 자리예요. pull 바로 다음에 치면 pull 전의 main이라, 지금과 비교한 목록이 곧 pull로 들어온 파일이에요. 커밋하지 않은 내 변경도 섞여 나오니 `git status`에 나오는 파일은 빼고 봐요. checkout이나 commit을 하면 번호가 하나씩 밀려요. 다른 일을 한 뒤라면 이렇게 찾아요.

1. `git reflog`를 쳐요. 맨 위가 `HEAD@{0}`, 지금이에요.
2. `pull`이라고 적힌 줄의 번호를 봐요.
3. 바로 아래 번호와 그 번호를 비교해요. pull이 `HEAD@{1}`이면 `git diff --stat HEAD@{2} HEAD@{1}`이에요.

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

`package.json`은 충돌 표시를 읽고 두 패키지를 다 남겨요. `package-lock.json`은 손으로 고치지 않고, 한쪽을 고른 뒤 `npm install`로 다시 만들어요. main은 PR로만 바꾸니, 충돌은 내 이름표에서 `git pull origin main`을 받아 풀고 그 이름표를 push해요. `git restore`는 8강에서 배웠고, `--theirs`는 충돌 난 파일을 들어온 쪽 내용으로 되돌리는 옵션이에요.

## 실습

같은 레포를 받은 폴더 두 개로 kim과 lee를 번갈아 맡아요. `~/practice/cafe-app`이 내(kim) 컴퓨터, `~/practice/cafe-app-lee`가 팀원 lee의 컴퓨터예요. `내아이디`는 내 GitHub 아이디로, `PR번호`는 `gh pr create`가 보여 준 주소의 끝 숫자로 바꿔요.

### 1. 팀원이 패키지와 설정을 바꾼 상황 만들기 (lee)

`cafe-app-lee`는 13강 실습 5번에서 받은 폴더예요. 없으면 먼저 받아요.

```bash
cd ~/practice
git clone https://github.com/내아이디/cafe-app.git cafe-app-lee
cd cafe-app-lee
npm install
cp .env.example .env.local
```

이름표를 만들고 패키지, Node 버전, 환경 변수 이름을 하나씩 더해요.

```bash
cd ~/practice/cafe-app-lee
git checkout main
git pull origin main
git checkout -b feature/lee-holiday
npm pkg set engines.node=">=26"
npm install dayjs
echo 26 > .nvmrc
echo "NEXT_PUBLIC_SHOP_PHONE=02-123-4567" >> .env.example
```

`npm pkg set`은 `package.json`의 값을 고치는 명령이에요. 여기서는 이 앱이 Node 26 이상에서 돈다고 적어요. `npm install`에서 `npm warn`으로 시작하는 긴 경고가 나와도 마지막에 `added 1 package`가 보이면 설치된 거예요.

`.env.example`을 VS Code로 열어 새 이름이 새 줄에 있는지 봐요. 앞줄 `certs/x.cert` 뒤에 붙어 있으면 그 사이에서 Enter를 치고 저장해요. 원래 파일이 줄바꿈 없이 끝나면 그렇게 붙어요. 이어서 `app/page.tsx`를 아래처럼 고쳐요. dayjs로 쉬는 날을 적고, 전화번호는 환경 변수에서 읽어요.

```tsx
import dayjs from "dayjs";

const holiday = dayjs("2026-12-25").format("M월 D일");

export default function Home() {
  return (
    <main>
      <h1>우리 카페</h1>
      <p>영업시간 9시~21시</p>
      <p>{holiday}은 쉬어요</p>
      <p>{`전화 ${process.env.NEXT_PUBLIC_SHOP_PHONE}`}</p>
    </main>
  );
}
```

13강에서 main을 막아 뒀으니 PR로 합쳐요.

```bash
git add .nvmrc .env.example app/page.tsx package.json package-lock.json
git commit -m "feat: 첫 화면에 쉬는 날과 전화번호 넣기"
git push origin feature/lee-holiday
gh pr create --title "feat: 첫 화면에 쉬는 날과 전화번호 넣기" --body "dayjs를 넣었어요. 새 환경 변수 NEXT_PUBLIC_SHOP_PHONE이 필요해요."
gh pr merge PR번호 --squash
```

### 2. pull 받고 에러 읽기 (kim)

```bash
cd ~/practice/cafe-app
git checkout main
git pull origin main
git diff --stat HEAD@{1}
```

`git diff --stat HEAD@{1}`은 pull 바로 다음에 쳐야 맞아요. 바뀐 파일이 다섯 개 보여요. 앞에서 `.env.example`의 줄을 나눴다면 그 줄과 합계의 숫자는 조금 달라요.

```
 .env.example      |  1 +
 .nvmrc            |  1 +
 app/page.tsx      |  6 ++++++
 package-lock.json | 10 ++++++++++
 package.json      |  4 ++++
 5 files changed, 22 insertions(+)
```

아무것도 맞추지 않고 켜 봐요.

```bash
npm run dev
```

`http://localhost:3000`을 열면 500 에러가 나고, 터미널에 이렇게 나와요.

```
⨯ ./app/page.tsx:1:1
Error: Module not found: Can't resolve 'dayjs'
```

`package.json`에는 dayjs가 있는데 내 `node_modules`에는 없어서예요. Ctrl+C로 끄고 확인한 뒤 받아요.

```bash
git diff HEAD@{1} -- package.json
ls node_modules/dayjs
npm install
npm run dev
```

`ls`는 `No such file or directory`, `npm install`은 `added 1 package`로 나와요. 다시 켜면 화면이 떠요.

### 3. 환경 변수 맞추기 (kim)

화면 마지막 줄이 `전화 undefined`예요. 개발 서버는 켜 둔 채 새 터미널을 열어요.

```bash
cd ~/practice/cafe-app
git diff HEAD@{1} -- .env.example
echo "NEXT_PUBLIC_SHOP_PHONE=02-123-4567" >> .env.local
```

`git diff`의 `+` 줄이 새로 생긴 이름이에요. `-` 줄에도 똑같이 있는 이름은 줄 끝만 바뀐 거예요. `.env.local`에 같은 이름을 더하면 개발 서버가 `Reload env: .env.local`을 찍고, 새로고침한 화면이 `전화 02-123-4567`로 바뀌어요. 이미 쓰던 `.env.local`이 있으면 `cp .env.example .env.local`을 치지 않아요. 내 값이 예시 값으로 덮여요. 비밀 값이면 예시 값 대신 팀 공유 볼트에서 받아요(17강).

### 4. Node 버전 맞추기 (kim)

```bash
cat .nvmrc
node -v
nvm use
```

`.nvmrc`가 26이고 `node -v`가 `v26`으로 시작하면 맞아요. Windows의 nvm-windows 2.x는 이 폴더에서 `.nvmrc`의 버전을 저절로 쓰니 `nvm use`는 빼고 `node -v`만 봐요. 버전이 다를 때 나오는 경고도 일부러 만들어 봐요. 있지도 않은 99 이상을 요구하게 바꾸고 `npm install`을 쳐요.

```bash
npm pkg set engines.node=">=99"
npm install
```

출력에 이 줄이 섞여 나와요. `npm warn`이라 설치는 끝까지 돼요.

```
npm warn EBADENGINE Unsupported engine {
npm warn EBADENGINE   package: 'cafe-app@0.1.0',
npm warn EBADENGINE   required: { node: '>=99' },
npm warn EBADENGINE   current: { node: 'v26.14.0', npm: '11.21.3' }
npm warn EBADENGINE }
```

봤으면 두 파일을 되돌려요(8강).

```bash
git restore package.json package-lock.json
git status
```

`working tree clean`이면 끝이에요.

### 5. package-lock.json 충돌 풀기 (kim과 lee)

kim이 자기 이름표에서 패키지를 넣는 사이에 lee도 패키지를 넣어 main에 먼저 합쳐요. kim부터 시작해요. 이름표를 옮긴 김에 `HEAD@{1}`이 밀리는 것도 봐요.

```bash
cd ~/practice/cafe-app
git checkout -b feature/kim-clsx
git diff --stat HEAD@{1}
git reflog -3
```

`git diff`는 아무것도 보여 주지 않아요. pull 줄이 `HEAD@{1}`로 밀려서예요.

```
6638d47 HEAD@{0}: checkout: moving from main to feature/kim-clsx
6638d47 HEAD@{1}: pull origin main: Fast-forward
bcb44ee HEAD@{2}: checkout: moving from main to main
```

`git diff --stat HEAD@{2} HEAD@{1}`로 pull 앞뒤 두 자리를 비교하면 2번에서 본 파일 다섯 개가 다시 나와요. 번호는 내 화면의 pull 줄에 맞춰요. 이제 패키지를 넣고 커밋해요.

```bash
npm install clsx
git add package.json package-lock.json
git commit -m "chore: clsx 넣기"
```

lee는 최신 main에서 새 이름표를 만들어 다른 패키지를 넣고 먼저 합쳐요.

```bash
cd ~/practice/cafe-app-lee
git checkout main
git pull origin main
git checkout -b feature/lee-query
npm install @tanstack/react-query
git add package.json package-lock.json
git commit -m "chore: TanStack Query 넣기"
git push origin feature/lee-query
gh pr create --title "chore: TanStack Query 넣기" --body "메뉴를 받을 때 쓸 패키지예요"
gh pr merge PR번호 --squash
```

kim이 PR을 열기 전에 main을 내 이름표로 받아요. main은 막혀 있으니 충돌은 내 이름표에서 풀어요.

```bash
cd ~/practice/cafe-app
git pull origin main
```

`CONFLICT (content)` 줄이 `package-lock.json`과 `package.json`에 하나씩 나와요. VS Code로 `package.json`을 열어 표시 세 줄을 지우고 `"clsx"` 줄과 `"@tanstack/react-query"` 줄을 다 남겨요. 줄 끝 쉼표는 그대로 둬요.

`package-lock.json`은 열지 않아요. 들어온 쪽으로 되돌린 뒤 `npm install`로 채워요. `grep -c`는 그 글자가 있는 줄을 세요.

```bash
git restore --theirs package-lock.json
grep -c '"node_modules/clsx"' package-lock.json
npm install
grep -c '"node_modules/clsx"' package-lock.json
```

첫 숫자는 0, 다음 숫자는 1이에요. 들어온 쪽은 lee의 lock이라 clsx가 없었고, `npm install`이 `package.json`을 보고 채워 넣었어요. 두 파일을 같이 올리고 PR로 합쳐요.

```bash
git add package.json package-lock.json
git commit -m "fix: package-lock.json 충돌 해결"
git push origin feature/kim-clsx
gh pr create --title "chore: clsx 넣기" --body "클래스 이름을 합칠 때 쓸 패키지예요"
gh pr merge PR번호 --squash
git checkout main
git pull origin main
```

`npm ls clsx @tanstack/react-query`를 치면 두 패키지가 다 보여요.

> **주의** `package.json`에 표시가 남은 채로 `npm install`을 치면 `EJSONPARSE`로 멈춰요. 풀다가 꼬이면 `git merge --abort`로 pull 전으로 돌아가 다시 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git diff --stat HEAD@{1}` | pull로 바뀐 파일 목록 (pull 바로 다음에) |
| `git reflog` | HEAD가 지나온 자리. pull 줄의 번호를 찾아요 |
| `git diff HEAD@{1} -- 파일` | 그 파일에서 바뀐 줄 |
| `npm install` | 목록에 있는데 없는 패키지 받기, lock 맞추기 |
| `npm install 패키지이름` | 패키지 넣기 (`package.json`과 lock이 같이 바뀌어요) |
| `npm ci` | `node_modules`를 지우고 lock대로 다시 깔기 |
| `git config --global pull.rebase false` | pull할 때 merge로 합치기 (처음 한 번) |
| `git restore --theirs 파일` | 충돌 난 파일을 들어온 쪽 내용으로 |
| `cp .env.example .env.local` | 환경 변수 파일 만들기 |
| `nvm use` | `.nvmrc`의 Node 버전으로 바꾸기 (nvm-windows 2.x는 저절로) |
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

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)에 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh                  # 임시 폴더에서 실행하고 tools/demo-output.txt를 새로 써요
python3 tools/gen.py slides         # 출력이 바뀌면 WARN 줄로 알려 줘요
node ../tools/check.js slides shots
node ../tools/build_player.js slides after-pull-slides.html
node ../tools/export.js slides after-pull-slides.pdf
```

`demo.sh`는 `mktemp -d`로 만든 임시 폴더 안에서만 설치하고, 끝나면 그 폴더와 켠 서버를 모두 지워요. 공식 npm 레지스트리에서 `create-next-app`, `zustand`, `dayjs`, `@tanstack/react-query`를 받아요. 저장소 대신 임시 폴더의 bare 저장소를 쓰고, 출력의 주소와 경로는 `https://github.com/kim/cafe-app`, `/Users/kim`으로 바꿔 적어요. 다시 실행하면 커밋 해시, 걸린 시간, PID는 달라져요.

**버전 (2026-12-17 확인)**

- 레지스트리 최신: next 16.5.3, create-next-app 16.5.3, react·react-dom 19.3.1, zustand 5.1.0, @tanstack/react-query 5.108.7, dayjs 1.11.23. npm 최신은 12.2.3이지만 수업에 맞춰 npm 11.21.3을 임시 폴더에 받아 썼어요.
- 실행 환경: Node.js 22.23.5, npm 11.21.3, git 2.43.0. 수업의 Node 26은 이 환경에 없어서, Node 22를 팀의 Node 26과 다른 버전으로 두고 `EBADENGINE`을 보여 줬어요.
- `nvm use` 출력(19쪽)은 React 1강에서 녹화한 실제 출력이고, 폴더 경로만 `cafe-app`으로 바꿨어요.
- Next.js 16.5.3은 기본으로 Cache Components가 켜져 있어요. 그래서 `data/menus.ts`에 `"use cache"`를 넣었고, 날짜 예제는 고정 날짜를 썼어요. 안 그러면 개발 서버가 prerender 경고를 함께 찍어요.
- 개발 서버는 `.env.local`이 생기자 `Reload env: .env.local`을 찍고 다음 요청부터 200을 줬어요. 그래서 꼭 다시 켜야 한다고 적지 않았어요.

**공식 문서에서 확인한 것** (npm과 Next.js는 같은 문서가 들어 있는 공식 패키지를 읽었어요)

- npm 11.21.3 패키지의 `docs/content/commands/npm-ci.md` (https://docs.npmjs.com/cli/v11/commands/npm-ci): lock 파일이 꼭 있어야 하고, package.json과 안 맞으면 에러로 멈추고, `node_modules`를 지우고 깔고, package.json과 lock을 고치지 않아요. 별명은 `clean-install`.
- 같은 패키지의 `docs/content/configuring-npm/package-json.md` (https://docs.npmjs.com/cli/v11/configuring-npm/package-json#engines): `engines`는 권고이고 경고만 낸다고 적혀 있어요. 문서는 의존성으로 설치될 때를 말하지만, 실제로는 프로젝트 자체에서 `npm install`을 해도 `npm warn EBADENGINE`이 나왔어요. `docs/content/using-npm/config.md` (https://docs.npmjs.com/cli/v11/using-npm/config#engine-strict): `engine-strict`를 켜면 맞지 않는 버전에서 설치를 거부해요.
- next 16.5.3 패키지의 `dist/docs/app/guides/environment-variables.md` (https://nextjs.org/docs/app/guides/environment-variables): `.env*` 파일을 `process.env`로 읽고, `NEXT_PUBLIC_` 값은 빌드할 때 코드에 들어가요. `dist/docs/app/api-reference/cli/next.md` (https://nextjs.org/docs/app/api-reference/cli/next): `next dev -p`, 기본 포트 3000, 환경 변수 `PORT`.
- nvm README (https://github.com/nvm-sh/nvm#nvmrc): 프로젝트의 `.nvmrc`를 `nvm use`, `nvm install`이 버전을 안 적었을 때 읽어요.
- nvm-windows 2.1.0 문서 (https://docs.nvm-windows.com/features/modes, https://docs.nvm-windows.com/command/nvm/use/, 2026-12-22 확인): 기본 방식(shim)은 `.nvmrc`에 적힌 버전을 저절로 쓰고, `nvm use`는 버전을 꼭 적어야 해요. Windows에서 돌려 보지는 않았어요.
- 12~14쪽 장면은 2026-12-22에 맥(git 2.54.0)에서 이름표를 만들어 다시 해 봤어요. 커밋 해시는 이름표와 상관없어서 앞의 녹화 값을 그대로 뒀어요. `git diff --stat HEAD@{1}`, `git restore --theirs`는 git 2.43.0에서 실제로 실행해 결과를 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 15강 · 이슈로 업무 나누기](../123-issue-planning) · [커리큘럼](../README.md) · [다음: 터미널과 Git 17강 · API 키와 환경 변수 관리 →](../125-secrets-sharing)

<!-- /curriculum:nav -->
