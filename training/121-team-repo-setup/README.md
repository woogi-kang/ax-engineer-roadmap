# 터미널과 Git 12강 · 팀 저장소 처음 설정하기

> 팀 프로젝트 레포를 처음 만드는 사람이 첫 커밋 전에 해 둘 일을 순서대로 모았어요. 공개 레포로 만들고, 비밀 값은 레포 밖에 두고, main은 PR로만 바뀌게 막아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/121-team-repo-setup/team-repo-setup-slides.html) · [PDF 받기](https://axroadmap.com/decks/121-team-repo-setup/team-repo-setup-slides.pdf) | [터미널과 Git 11강 · GitHub CLI 사용하기](../11-gh-cli) | [터미널과 Git 13강 · 코드 리뷰와 PR 병합](../122-pr-review) |

<!-- /curriculum:top -->

6강에서 팀 레포를 같이 써 봤고 Next.js 9강에서 `.env.local`을 만들어 봤다면 바로 따라올 수 있어요. 예제는 Next.js로 만든 우리 카페 앱 `cafe-app`이에요. 레포를 만드는 사람은 kim(관리자, Admin), 팀원은 lee와 park이에요.

## 이런 분께 맞아요

- 팀 프로젝트 레포를 처음 만들어야 하는데 무엇부터 할지 모르겠어요.
- 팀원이 clone했더니 `.env.local`이나 `node_modules`가 같이 딸려 왔어요.
- 누구나 main에 바로 올려서 기록이 `wip`, `Merge branch 'main' of ...`로 뒤섞여요.
- 레포를 공개로 만들어도 괜찮은지 모르겠어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–5 | 비밀번호가 딸려 온 clone, 뒤섞인 main 기록, 첫 세팅 여섯 단계 |
| 1. 공개 레포로 만들기 | 6–7 | 무료 플랜에서 main 보호와 팀 배포는 공개 레포만, 무엇을 어디에 둘지 |
| 2. 올리지 않을 파일 고르기 | 8–12 | 커밋 전 `git status`, create-next-app의 `.gitignore`에 모자란 두 곳, 우리 팀 `.gitignore`, `!.env.example` |
| 3. 같이 쓸 파일 만들기 | 13–16 | `.env.example`, README의 실행 명령 세 줄, PR 템플릿, 4강과 Next.js 9강의 `.gitignore`와 비교 |
| 4. GitHub 설정 | 17–23 | 빈 공개 레포, 첫 `git push origin main`, 초대, main 보호와 GH006, 이름표로 옮겨 PR, 합치기 버튼 하나와 자동 삭제 |
| 5. 팀원 컴퓨터에서 확인하고 정리하기 | 24–29 | clone에서 `npm run dev`까지, 이미 올린 `.env.local`, 관리자 함정, 새 환경 변수, 막힐 때 표, 체크리스트 |

## 핵심 개념

### 공개 레포로 만들어요

| 무료 플랜에서 | 공개 (Public) | 비공개 (Private) |
| --- | --- | --- |
| main 보호 규칙 (GitHub Free) | 돼요 | 안 돼요 (Pro 이상) |
| 팀원 커밋을 배포 (Vercel Hobby) | 돼요 | 안 돼요 (Pro 이상) |
| 누가 코드를 보나요 | 누구나 | 초대한 사람만 |

공개 레포는 누구나 읽어요. 그래서 비밀 값은 처음부터 레포에 넣지 않아요. 2026년 12월 기준이고, 플랜 내용은 바뀔 수 있어요. 레포를 만들기 전에 아래 강사용 칸의 문서를 한 번 더 봐요.

### 무엇을 어디에 둘까

| GitHub에 올려요 | 각자 컴퓨터에만 둬요 |
| --- | --- |
| 코드, `package.json`, `package-lock.json` | `.env.local` (실제 값) |
| `.gitignore` | `certs/x.cert` (DB 인증서) |
| `.env.example` (값의 이름만) | `node_modules/` (`npm install`이 만들어요) |
| `README.md` (실행 방법) | `.next/` (`npm run dev`, `build`가 만들어요) |
| `.github/pull_request_template.md` | |

팀원에게 건넬 `.env.local`의 값과 인증서 파일은 팀 공유 볼트(비밀번호 관리 도구의 공유 칸)에 넣어요. 단체방이나 채널에 붙이면 방에 있는 사람이 모두 보고 대화 기록에도 남아요. 볼트를 고르고 쓰는 법은 [터미널과 Git 16강 · API 키와 환경 변수 관리](../125-secrets-sharing)에서 봐요. `MENU_API_URL=http://localhost:8000`처럼 비밀이 아닌 값은 PR 설명에 적어도 돼요.

### 우리 팀 `.gitignore`

```gitignore
# 비밀 값: 레포에 올리지 않아요
.env*
!.env.example
certs/
*.pem

# 설치하면 다시 생겨요
/node_modules

# 빌드하면 다시 생겨요
/.next/
/out/
/build
next-env.d.ts
*.tsbuildinfo

# 각자 컴퓨터에만 있어요
.vercel
.DS_Store
npm-debug.log*
```

create-next-app이 만든 `.gitignore`에는 `.env*`가 있지만 `certs/`가 없고, `.env*`가 `.env.example`까지 숨겨요. 그래서 `!.env.example`과 `certs/`를 더해요. 느낌표 줄은 꼭 `.env*` 아래에 둬요.

### `.env.example`

```bash
# 이름만 적고 값은 비워 둬요. cp .env.example .env.local 뒤 값을 채워요.

# 데이터베이스 연결 주소 (서버에서만 읽어요. NEXT_PUBLIC_을 붙이지 않아요)
DATABASE_URL=

# 데이터베이스 인증서 경로 (프로젝트 맨 위 폴더 기준)
DATABASE_SSL_CERT_PATH=certs/x.cert
```

`.env.local`과 이름이 같고 값만 비어 있어요. 비밀이 아니고 모두 같은 값(인증서 경로)은 그대로 적어도 돼요.

### main 보호와 관리자

Settings › Branches › Add classic branch protection rule에서 이렇게 해요.

1. Branch name pattern에 `main`을 적어요.
2. Require a pull request before merging을 켜요.
3. Require approvals를 켜고 승인 수를 1로 둬요.

이제 팀원은 PR로만 main을 바꿔요. 기본으로 관리자(Admin)는 이 규칙을 건너뛰어요. 관리자도 막으려면 Do not allow bypassing the above settings를 켜요.

같은 Settings의 General › Pull Requests에서는 두 가지를 해요.

- Allow merge commits, Allow squash merging, Allow rebase merging 가운데 하나만 켜요. 무엇을 켤지는 팀이 정해요(8강).
- Automatically delete head branches를 켜요.

## 실습

연습용 폴더로 따라 해요. 터미널에서 한 줄씩 치고, `#` 뒤는 설명이라 치지 않아도 돼요. `~/practice/cafe-app`에 Next.js 프로젝트(Next.js 2강의 create-next-app)가 있고 `.env.local`과 `certs/x.cert`가 있다고 생각하고 적었어요. GitHub 아이디 `kim` 자리는 내 아이디로 바꿔요.

### 1. 올라갈 파일 확인하기 (kim)

```bash
cd ~/practice/cafe-app
git init
git status --short                     # .env.local, certs/가 ??로 보이면 아직 위험해요
git check-ignore -v .env.local .env.example certs/x.cert
```

### 2. 같이 쓸 파일 만들기 (kim)

`.gitignore`를 위 핵심 개념의 내용으로 바꾸고, `.env.example`, `README.md`, `.github/pull_request_template.md`를 만들어요. README에는 아래 세 줄을 적어요.

```bash
npm install
cp .env.example .env.local
npm run dev
```

PR 템플릿 예시예요.

```markdown
## 무엇을 했나요


## 어떻게 확인했나요

- [ ] npm run dev로 화면을 열어 봤어요
- [ ] 새 환경 변수가 있으면 .env.example에 이름을 적었어요

## 같이 볼 것 (화면 캡처, 이슈 번호)
```

```bash
git status --short                     # ?? .env.example, ?? .gitignore는 있고 .env.local은 없어야 해요
```

### 3. 빈 공개 레포에 첫 push (kim)

GitHub에서 New repository를 눌러 `cafe-app`을 Public으로 만들어요. README, .gitignore, License는 모두 비워 둬요. 11강의 gh로 만들려면 `gh repo create cafe-app --public --source=. --remote=origin`을 쳐요. 이때는 아래 `git remote add`를 건너뛰어요.

```bash
git add .
git commit -m "chore: 팀 프로젝트 첫 세팅"
git remote add origin https://github.com/kim/cafe-app.git
git push origin main
```

### 4. GitHub 설정 (kim)

1. Settings › Collaborators › Add people로 팀원을 초대해요(6강).
2. Settings › Branches에서 main 보호 규칙을 만들어요(위 핵심 개념).
3. Settings › General › Pull Requests에서 합치기 버튼 하나만 켜고 Automatically delete head branches를 켜요.

### 5. 팀원 컴퓨터에서 확인하기 (lee)

```bash
cd ~/practice
git clone https://github.com/kim/cafe-app.git
cd cafe-app
ls -a                                  # .env.example은 있고 .env.local은 없어요
cp .env.example .env.local             # 값은 팀 공유 볼트에서 받아 채워요
git status                             # working tree clean
npm install
npm run dev                            # - Environments: .env.local 줄을 확인해요
```

변경은 이름표를 만들어 올리고 PR을 열어요.

```bash
git branch feature/lee-menu
git checkout feature/lee-menu
# 파일 고치고 git add 파일, git commit -m "feat: 메뉴 페이지 추가"
git push origin feature/lee-menu
```

> **주의** 이미 `.env.local`을 커밋해서 올렸다면 `.gitignore`에 적어도 계속 따라와요. `git rm --cached .env.local`로 기록에서 빼고 커밋해요(4강). 이전 커밋에는 값이 남아 있으니 비밀번호부터 새로 바꿔요. 새 값을 나누는 법은 [터미널과 Git 16강 · API 키와 환경 변수 관리](../125-secrets-sharing)에서 봐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git status --short` | 커밋 전에 올라갈 파일 보기 |
| `git check-ignore -v 파일` | 그 파일이 `.gitignore` 몇 번째 줄 규칙에 걸리는지 보기 |
| `git rm --cached 파일` | 이미 커밋한 파일을 기록에서만 빼기 (내 파일은 남아요) |
| `git remote add origin 주소` | GitHub 레포 주소 잇기 |
| `git push origin main` | 첫 커밋 올리기 |
| `cp .env.example .env.local` | 팀원 컴퓨터에서 값 채울 파일 만들기 |
| `git push origin 이름표` | 내 이름표를 올려 PR 열 준비 |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `remote: error: GH006: Protected branch update failed for refs/heads/main.` | main은 PR로만 바뀌어요. 6강 사례 8처럼 `git branch 이름표`, `git reset --hard HEAD~1`, `git checkout 이름표`, `git push origin 이름표` 뒤 PR을 열어요 |
| `! [rejected] main -> main (fetch first)` (첫 push) | GitHub에서 레포를 만들 때 README를 같이 만들었어요. `git pull origin main`을 쳐요 |
| `fatal: refusing to merge unrelated histories` | 위 경우에 기록이 따로 시작했어요. 이때만 `git pull origin main --allow-unrelated-histories`로 한 번 합치고 push해요 |
| `git status`에 `.env.example`이 안 나와요 | `.env*`가 숨겼어요. `.gitignore`의 `.env*` 아래에 `!.env.example` |
| `.gitignore`에 적었는데 ` M .env.local`이 계속 나와요 | 이미 커밋한 파일이에요. `git rm --cached .env.local` 뒤 커밋하고, 비밀번호를 바꿔요 |
| PR을 열었는데 본문 칸이 비어 있어요 | 템플릿이 아직 main에 없어요. 템플릿부터 main에 합쳐요 |
| 관리자 kim은 main에 바로 push가 돼요 | 기본으로 관리자는 규칙을 건너뛰어요. Do not allow bypassing the above settings를 켜요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (터미널 장면, 다시 그린 GitHub 설정 화면, 지시선)
  demo.sh          슬라이드에 넣은 git 출력을 실제로 실행해서 tools/demo-output.txt에 저장
  mock_github.py   GitHub 자리를 대신하는 작은 git 서버 (127.0.0.1)
  demo-output.txt  gen.py가 읽는 실제 출력
  start/           연습 프로젝트에 넣는 .gitignore, .env.example, README, PR 템플릿
team-repo-setup-slides.html  배포용 HTML
team-repo-setup-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널, 설정 화면, 파일) 하나를 크게 두고, 설명은 지시선과 밑줄로 그 위에 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골라요. 줄 스포트라이트, 실행 막대, 커서, 스포트라이트, 확대, 흐림, 짝 색, 코드 변형, 점 이동, 흔들림을 나눠 썼어요. 글자가 한 자씩 찍히는 효과와 글자 닦아내기는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh > /tmp/team-repo-setup.log 2>&1   # 실제 출력을 tools/demo-output.txt에 저장
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides team-repo-setup-slides.html
node ../tools/export.js slides team-repo-setup-slides.pdf
```

git 출력은 git 2.43.0, Python 3.13.18에서 실제로 실행했어요. `demo.sh`는 임시 폴더에 kim, lee, park의 홈을 따로 만들고, `url.<로컬 주소>.insteadOf`로 `https://github.com/kim/cafe-app.git`을 `mock_github.py`로 보내요. 8강과 같은 방법이에요. `/etc/hosts`나 443 포트는 건드리지 않아요. 날짜를 고정해서 해시가 매번 같게 나와요. 연습 폴더의 `node_modules`, `.next`, 인증서는 작은 가짜 파일이고 npm은 돌리지 않았어요. `npm run dev` 화면은 Next.js 11강에서 Next.js 16.5.1로 실행한 출력을 옮겼어요. 터미널 창에서 보이는 모양대로 `ls`는 가로로 옮겼어요.

GitHub가 보호된 main에 보내는 두 줄(`remote: error: GH006 ...`, `At least 1 approving review ...`)과 거절 이유(`protected branch hook declined`)만 `mock_github.py`가 만들어요. GH006 문구는 GitHub Docs, 나머지는 실제 push 기록(github.com/intuit/auto/issues/1491)에서 옮겼어요. 실제 GitHub는 이름표를 처음 올릴 때 `remote: Create a pull request for ...` 안내 줄을 더 보내는데 이 서버는 보내지 않아요. 관리자가 main에 바로 push하는 장면은 실행하지 않고 문서 문장으로만 보여 줘요.

GitHub 설정 화면은 다시 그렸어요. 메뉴와 체크 상자 이름은 아래 문서에 맞췄어요. 2026년 12월에 확인했어요.

- GitHub Docs: About protected branches, Managing a branch protection rule, About merge methods on GitHub, Configuring commit merging for pull requests, Managing the automatic deletion of branches, Creating a pull request template for your repository, Creating a new repository
- Vercel Docs: Troubleshooting project collaboration (Hobby 플랜은 비공개 레포의 팀 작업을 지원하지 않아요)

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 11강 · GitHub CLI 사용하기](../11-gh-cli) · [커리큘럼](../README.md) · [다음: 터미널과 Git 13강 · 코드 리뷰와 PR 병합 →](../122-pr-review)

<!-- /curriculum:nav -->
