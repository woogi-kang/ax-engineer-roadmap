# 터미널과 Git 2강 · Git 시작하기

> 명령을 칠 때마다 파일이 어느 칸으로 가는지 보며 Git을 익혀요. 내 컴퓨터에 저장소를 만들고, GitHub에 올리고, 팀원과 주고받고, 실수를 되돌리는 데까지 이어서 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/02-git-basics/git-basics-slides.html) · [PDF 받기](https://axroadmap.com/decks/02-git-basics/git-basics-slides.pdf) | [터미널과 Git 1강 · 터미널 기본 명령어](../01-linux-terminal) | [터미널과 Git 3강 · 브랜치 만들고 합치기](../03-git-branch) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 작업 폴더, 대기실, 내 저장소, GitHub 네 칸으로 Git의 흐름을 설명해요.
- `git status`로 파일 상태를 읽고 `add`, `commit`으로 기록을 남겨요.
- GitHub 저장소를 연결해 `push origin main`, `pull origin main`, `clone`으로 주고받아요.
- 상황에 맞게 `reset`, `revert`, `reflog`로 커밋을 되돌려요.
- 커밋 메시지를 Conventional Commits 형식으로 써요.

## 시작하기 전에

- 1강에서 배운 `cd`, `ls`, `mkdir`, `echo`와 `>`, `>>`를 써요. Git도 1강에서 설치했어요.
- GitHub 계정이 하나 있어야 해요. 만드는 법과 첫 로그인은 실습 3에 있어요.
- 연습 저장소는 홈 폴더 아래 `~/hello-git`에 만들어요. 1강의 `~/practice` 안에서 만들면 저장소 안에 저장소가 생겨요. 6강까지 이 폴더를 이어서 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 개념 잡기 | 3–7 | 네 칸, 파일 상태 |
| 2. 혼자 기록하기 | 8–17 | `config` `init` `add` `commit`, 커밋 메시지 규칙 |
| 3. GitHub과 연결 | 18–22 | 빈 저장소 만들기, `remote add`, `push` |
| 4. 함께 작업하기 | 23–27 | `clone` `fetch` `pull` |
| 5. 되돌리기 | 28–34 | `reset` `reflog` `revert` |
| 6. 문제 해결 | 35–39 | `index.lock`, 자주 나는 에러, push 거절 뒤 pull 설정 |
| 요약 | 40 | 한 장 요약 |

## 핵심 개념

### 네 칸

`add`, `commit`, `push`, `pull`은 파일을 아래 네 칸 사이로 옮기는 명령이에요. `status`와 `log`는 옮기지 않고 보여 주기만 해요.

| 칸 | 이름 | 실제 위치 |
| :---: | --- | --- |
| ① | 작업 폴더 (Working Directory) | 내가 파일을 고치는 폴더 |
| ② | 대기실 (Staging Area) | `.git/index` |
| ③ | 내 저장소 (Local Repository) | `.git` 폴더 |
| ④ | 원격 저장소 (Remote) | GitHub |

```mermaid
flowchart LR
    W["① 작업 폴더"] -->|"git add"| S["② 대기실"] -->|"git commit"| R["③ 내 저장소"]:::hot -->|"git push<br/>origin main"| G["④ GitHub"]
    G -->|"git pull origin main"| W
```

### 파일 상태

| 상태 | 뜻 | `git status` 화면 |
| --- | --- | --- |
| Untracked | Git이 처음 보는 새 파일 | `Untracked files:` 아래 빨간 글씨 |
| Staged | add 해서 대기실에 올린 파일 | `Changes to be committed:` 아래 초록 글씨 |
| Committed | 마지막 커밋과 똑같은 파일 | `nothing to commit, working tree clean` |
| Modified | 커밋한 뒤에 고친 파일 | `Changes not staged for commit:` 아래 빨간 글씨 |

### 저장소와 이름표

| 용어 | 뜻 |
| --- | --- |
| Repository | 커밋 기록 보관함. 내 컴퓨터의 `.git`과 GitHub에 하나씩 있어요 |
| Index | 대기실의 정식 이름. `index.lock` 에러의 그 index예요 |
| Commit, 해시 | 저장된 한 시점과 그 고유 번호 |
| 브랜치 | 커밋에 붙이는 이름표. 3강에서 자세히 봐요 |
| `main` | 기본 브랜치. 최신 커밋에 붙은 이름표 |
| `HEAD` | 내가 지금 서 있는 곳 |
| `origin` | GitHub 주소의 별명. 명령어가 아니에요 |
| `origin/main` | 내 컴퓨터가 기억하는 GitHub의 main 위치 |

### 커밋 메시지

`타입: 무엇을 했는지` 형식으로 써요.

| 타입 | 쓰는 때 |
| --- | --- |
| `feat` | 새 기능 |
| `fix` | 버그 수정 |
| `docs` | README 같은 문서 |
| `style` | 동작은 그대로, 모양만 정리 |
| `refactor` | 동작은 그대로, 구조 개선 |
| `test` | 테스트 코드 |
| `chore` | 설정, 패키지 |

## 실습

이름, 이메일, 주소의 `kim`은 내 것으로 바꿔서 쳐요.

### 1. 처음 한 번만 설정

```bash
git config --global user.name "홍길동"
git config --global user.email "gildong@example.com"
git config --global init.defaultBranch main
```

### 2. 혼자 기록하기

```bash
cd ~
mkdir hello-git
cd hello-git
git init
echo "hello" > hello.md
git status
git add hello.md
git status
git commit -m "feat: 인사 파일 추가"
```

첫 번째 `git status`에서는 `hello.md`가 Untracked이고, `git add` 뒤 두 번째에서는 Staged예요.

슬라이드에서는 기호 두 개를 더 써요.

| 기호 | 뜻 |
| :---: | --- |
| `>>` | 파일 끝에 한 줄을 더해요. `>`로 치면 앞에 쓴 줄이 지워져요 |
| `&&` | 앞 명령이 성공하면 이어서 뒤 명령을 쳐요. `mkdir hello-git && cd hello-git`은 위의 두 줄과 같아요 |

### 3. GitHub 계정과 첫 로그인

GitHub은 push를 받을 때 누가 보냈는지 확인해요. 이때 GitHub 비밀번호는 통하지 않아요. Git Credential Manager(GCM)라는 프로그램이 브라우저 로그인 창을 띄우고, 한 번 로그인하면 기억해 둬요.

계정이 없으면 [github.com/signup](https://github.com/signup)에서 만들고, 메일 주소 확인까지 마쳐요. 그다음 내 컴퓨터에 맞게 GCM을 준비해요.

| 컴퓨터 | 준비 |
| --- | --- |
| Windows | Git for Windows에 들어 있어서 따로 설치하지 않아요 |
| Mac | [GCM 배포 페이지](https://github.com/git-ecosystem/git-credential-manager/releases/latest)의 Assets에서 이름이 `gcm-osx-arm64`로 시작하는 `.pkg` 파일을 받아 두 번 눌러 설치해요. 인텔 Mac은 `gcm-osx-x64`로 시작하는 파일이에요 |
| Linux | [GCM 설치 문서](https://github.com/git-ecosystem/git-credential-manager/blob/main/docs/install.md)에서 배포판에 맞는 방법을 따라요 |

터미널을 새로 열고 아래 명령을 쳐요. 버전 번호가 나오면 준비됐어요.

```bash
git credential-manager --version
```

다음 실습에서 처음 push하면 `Connect to GitHub` 창이 떠요.

1. `Sign in with your browser`를 눌러요.
2. 브라우저에서 GitHub에 로그인해요. 접근을 허용할지 물으면 허용해요.
3. 터미널로 돌아오면 push가 이어져요.

창이 뜨지 않고 바로 올라가면 이 컴퓨터에 이미 로그인 정보가 있는 거예요. 로그인 방법은 [GitHub 문서](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git)에서 확인했어요(2026-12-22).

### 4. GitHub에 올리기

GitHub에서 `hello-git`이라는 빈 저장소를 먼저 만들어요. README 추가는 체크하지 않아요. 명령은 `~/hello-git`에서 쳐요.

```bash
cd ~/hello-git
git remote add origin https://github.com/kim/hello-git.git
git remote -v
git push origin main
```

### 5. 받아 오기

팀원이 올린 커밋이 있어야 받아 볼 수 있어요. 혼자 할 때는 같은 저장소를 `hello-git-lee` 폴더에 한 벌 더 받아서 팀원 lee의 컴퓨터로 써요. 먼저 팀원 폴더에서 README를 만들어 올려요.

```bash
cd ~
git clone https://github.com/kim/hello-git.git hello-git-lee
cd hello-git-lee
ls
echo "# hello-git" > README.md
git add README.md
git commit -m "docs: README 추가"
git push origin main
```

`git clone 주소` 뒤에 이름을 적으면 그 이름으로 폴더가 생겨요. 적지 않으면 저장소 이름과 같은 `hello-git` 폴더가 생겨요.

이제 내 폴더로 돌아와서 받아요.

```bash
cd ~/hello-git
git fetch origin
git log --oneline origin/main
ls
git pull origin main
ls
```

| 명령 | 볼 것 |
| --- | --- |
| `git fetch origin` | 받아만 와요. `main -> origin/main` 줄이 나와요 |
| `git log --oneline origin/main` | GitHub 쪽 기록이에요. `docs: README 추가`가 맨 위에 있어요 |
| 첫 번째 `ls` | 아직 `hello.md`만 있어요 |
| `git pull origin main` | 받아서 합쳐요. `Fast-forward`가 나와요 |
| 두 번째 `ls` | `README.md`가 생겼어요 |

GitHub과 비교할 땐 `git fetch origin` 뒤에 기록을 봐요.

- `git log --oneline`에서 `main`이 `origin/main`보다 위에 있으면 `git push origin main`
- `git log --oneline origin/main`에서 `origin/main`이 `main`보다 위에 있으면 `git pull origin main`

이 과정은 `git push -u`를 쓰지 않아요. 그래서 `git status`는 GitHub보다 앞섰는지 뒤처졌는지 알려 주지 않아요.

## 커밋 되돌리기

push 했는지부터 확인해요.

| 상황 | 명령 | 결과 |
| --- | --- | --- |
| push 전 | `git reset HEAD~1` | 커밋만 취소하고 고친 내용은 작업 폴더에 남아요 |
| push 후 | `git revert 커밋해시` | 반대로 고친 커밋을 하나 더 쌓아요. 팀원 기록은 그대로예요 |
| reset을 잘못했을 때 | `git reflog` | 지운 커밋의 해시를 찾아 `git reset --hard 해시`로 돌아가요 |

`git revert`를 치면 커밋 메시지를 적는 편집기(보통 vim)가 열려요. 메시지가 이미 적혀 있으니 `:wq`를 치고 Enter를 누르면 커밋돼요. 편집기를 열고 싶지 않으면 `git revert --no-edit 커밋해시`로 쳐요.

reflog 기록은 기본 90일 동안 남아요. `reset`으로 떨어져 나온 커밋의 기록은 30일이라 되찾을 거면 일찍 찾아요([Git 문서](https://git-scm.com/docs/git-gc), 2026-12-22 확인).

> **주의** `git reset --hard`는 작업 폴더에서 고친 내용까지 지워요. 쓰기 전에 `git status`로 남은 변경이 없는지 확인해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git init` | 지금 폴더를 저장소로 만들기 |
| `git status` | 파일 상태 보기 |
| `git add 파일` | 대기실에 올리기 |
| `git commit -m "타입: 내용"` | 기록 남기기 |
| `git log --oneline` | 기록 보기 |
| `git remote add origin 주소` | GitHub 저장소 연결 |
| `git push origin main` | GitHub에 올리기 |
| `git clone 주소` | GitHub 저장소 처음 받기 |
| `git clone 주소 폴더이름` | 폴더 이름을 정해서 받기 |
| `git fetch origin` | 받아만 오기 |
| `git pull origin main` | 받아서 합치기 |
| `git reset HEAD~1` | push 전 커밋 취소 |
| `git revert 해시` | push 후 커밋 되돌리기 |

## 문제 해결

막히면 `git status`부터 쳐요.

| 이 문장이 보이면 | 지금 상태 | 다음 할 일 |
| --- | --- | --- |
| `No commits yet` | 커밋이 하나도 없어요 | `git add` 뒤 `git commit` |
| `Untracked files:` | ① 새 파일이 있어요 | `git add` |
| `Changes not staged for commit:` | ① 고쳤지만 add하지 않았어요 | `git add` |
| `Changes to be committed:` | ② 커밋을 기다려요 | `git commit` |
| `nothing to commit, working tree clean` | 모두 커밋했어요 | push했는지 `git log --oneline`으로 확인 |

에러 문장이 나왔을 때는 아래에서 찾아요.

| 메시지 | 원인과 해결 |
| --- | --- |
| `warning: ... LF will be replaced by CRLF` | Windows에서 `git add` 때 나올 수 있어요. 줄 끝 문자를 바꾸겠다는 경고이고 add는 됐어요. 자세한 것은 [20강](../128-mixed-os-team)에서 봐요 |
| `index.lock': File exists` | 다른 git 작업이 끝났는지 확인한 뒤 `rm .git/index.lock`으로 그 파일 하나만 지우고 다시 실행 (Windows Git Bash도 같아요) |
| `nothing added to commit` | 대기실이 비어 있어요. `git add` 먼저 |
| `remote origin already exists` | 이미 등록돼 있어요. `git remote -v`로 확인하고 바꿀 땐 `git remote set-url origin 새주소` |
| `'origin' does not appear to be a git repository` | 아직 등록하지 않았어요. `git remote add origin 주소` |
| `has no upstream branch` | `git push`만 쳤어요. `git push origin main`처럼 끝까지 적어요 |
| `Username for 'https://github.com':` | 브라우저 로그인 준비가 안 됐어요. Ctrl+C로 나와서 실습 3의 GCM 준비부터 해요 |
| `remote: Invalid username or token. Password authentication is not supported for Git operations.` | 비밀번호 자리에 GitHub 비밀번호를 넣었어요. 비밀번호로는 push할 수 없어요. 실습 3대로 GCM을 준비하고 다시 push해요. 이어서 `fatal: Authentication failed for ...` 줄도 나와요 |
| `! [rejected] ... (fetch first)` | GitHub에 내가 모르는 커밋이 있어요. `git pull origin main` 뒤에 다시 push. `--force`는 쓰지 않아요 |
| `fatal: Need to specify how to reconcile divergent branches.` | pull 설정이 없어요. `git config --global pull.rebase false`를 한 번 치고 `git pull origin main`을 다시 쳐요. vim이 열리면 `:wq`, Enter |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (네 칸 실습 장면, 강조 포함)
git-basics-slides.html  배포용 HTML
git-basics-slides.pdf   슬라이드 PDF
```

`slides/*.html`은 직접 고치지 말고 `tools/gen.py`를 고친 뒤 다시 만들어요. 강조 기법은 맨 위 [tools/HIGHLIGHT.md](../tools/HIGHLIGHT.md)에서 골라요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요. `check.js`는 Playwright가 필요하고, 끝에 장 이름을 붙이면 그 장만 검사해요.

```bash
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/check.js slides shots reflog
node ../tools/build_player.js slides git-basics-slides.html
node ../tools/export.js slides git-basics-slides.pdf
```

터미널 출력은 git 2.43에서 실제로 실행해 확인했어요. 해시는 이야기 흐름에 맞춰 고정한 값이라 내 화면과 달라요.

GitHub 로그인(실습 3)은 계정이 있어야 해서 실행하지 않았어요. 순서는 GitHub 문서로, 창에 나오는 글은 GCM 3.0.2 소스로 확인했어요(2026-12-22). 수업 전에 한 번 따라 해 보고 화면이 바뀌었는지 봐요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 1강 · 터미널 기본 명령어](../01-linux-terminal) · [커리큘럼](../README.md) · [다음: 터미널과 Git 3강 · 브랜치 만들고 합치기 →](../03-git-branch)

<!-- /curriculum:nav -->
