# 터미널과 Git 3강 · 브랜치 만들고 합치기

> 커밋을 점으로, 브랜치를 그 점에 붙은 이름표로 그려서 명령마다 그래프가 어떻게 바뀌는지 봐요. 로그인 기능을 브랜치에서 만들고, main으로 합치고, 합친 것을 되돌려 보는 데까지 이어서 해요. 2강에서 만든 `hello-git` 저장소를 그대로 써요. 충돌과 Pull Request는 [다음 강의](../188-git-conflicts)에서 이어서 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/03-git-branch/git-branch-slides.html) · [PDF 받기](https://axroadmap.com/decks/03-git-branch/git-branch-slides.pdf) | [터미널과 Git 2강 · Git 시작하기](../02-git-basics) | [터미널과 Git 4강 · 충돌 풀고 Pull Request로 합치기](../188-git-conflicts) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 커밋 그래프에서 커밋, 브랜치, `HEAD`가 무엇을 가리키는지 읽어요.
- `branch`, `checkout`으로 브랜치를 만들고 옮겨 다니며 작업해요. 같은 일을 하는 `switch`도 읽고 써요.
- `merge`로 브랜치를 합치고 fast-forward와 merge 커밋을 구분해요.
- push 전에 커밋과 merge를 `reset --soft`, `--mixed`, `--hard`로 되돌리고 셋의 차이를 설명해요.

## 시작하기 전에

2강에서 만든 `~/hello-git`을 이어서 써요. 먼저 상태를 봐요.

```bash
cd ~/hello-git
git status
git branch
```

`On branch main`과 `nothing to commit, working tree clean`이 나오고 브랜치 목록에 `* main`만 있으면 실습으로 가요.

다르게 나오거나 폴더가 없으면 새 저장소로 시작해요. GitHub에 `hello-git-3`이라는 빈 저장소를 만들고 아래 명령을 쳐요. 그다음부터 나오는 `hello-git`은 `hello-git-3`으로 바꿔 읽어요.

```bash
cd ~
mkdir hello-git-3 && cd hello-git-3
git init
echo "hello" > hello.md
echo "# hello-git" > README.md
git add hello.md README.md
git commit -m "feat: 인사 파일 추가"
git remote add origin https://github.com/kim/hello-git-3.git
git push origin main
```

GitHub 로그인이 안 되면 2강 실습 3을 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 브랜치란? | 3–6 | 왜 쓰는지, 커밋(점), 브랜치(이름표), `HEAD` |
| 2. 만들고 옮기기 | 7–14 | `branch` `checkout` `switch`, 브랜치에서 커밋, 폴더 파일이 바뀌는 모습 |
| 3. 합치기 | 15–19 | merge는 받는 쪽에서, fast-forward, `branch -d`, 이름 규칙 |
| 4. 갈라진 길 | 20–25 | `checkout -b`, merge 커밋 |
| 5. 되돌리기 | 26–37 | `reset --soft` `--mixed` `--hard`, 일반 커밋과 merge 커밋 두 경우, 다시 merge |
| 6. 막힐 때와 요약 | 38–40 | 없는 브랜치 이름, 이미 있는 이름, 커밋하지 않은 변경, 한 장 요약 |

## 핵심 개념

### 그래프 읽기

| 모양 | 뜻 |
| --- | --- |
| 점 | 커밋 하나 |
| 흰 점 | 두 줄기를 합친 merge 커밋 |
| 색 이름표 (`main`, `feature/login`) | 브랜치. 커밋 하나를 가리키는 이름표예요 |
| 검은 `HEAD` | 지금 내가 있는 브랜치 |

### checkout과 switch

`git switch`는 Git 2.23(2019년)에 생긴, 브랜치를 옮기는 일만 하는 명령이에요. checkout은 브랜치 말고 파일을 되돌리는 일도 해서 헷갈리기 쉬워요. `git checkout 이름`은 `git switch 이름`과, `git checkout -b 이름`은 `git switch -c 이름`과 하는 일과 출력이 같으니 편한 쪽을 쓰면 돼요. 슬라이드는 checkout으로 보여 줘요.

### merge가 끝나는 두 모습

main에 새 커밋이 없으면 main 이름표만 앞으로 옮겨져요. 이 모습이 Fast-forward예요. main과 브랜치 양쪽에 새 커밋이 있으면 둘을 잇는 merge 커밋(흰 점)이 새로 생겨요. 이때는 메시지 편집기가 열려요. 그대로 저장하고 닫으면 돼요. vim이면 Esc를 누르고 `:wq`, Enter를 쳐요.

### 되돌리기 (git reset)

push 전에 커밋을 없던 일로 할 땐 `git reset 옵션 HEAD~1`을 써요. 지금 브랜치 이름표를 한 칸 아래 커밋으로 옮겨요. 일반 커밋이든 merge 커밋이든 명령은 같아요. merge를 되돌려도 합쳤던 브랜치는 그대로예요. 옵션은 빠진 커밋의 변경을 어디에 남길지 정해요.

- `--soft`: 대기실에 남아요
- `--mixed`(기본값): 작업 폴더에 남아요
- `--hard`: 지워져요

> **주의** `--hard`는 커밋하지 않은 다른 변경까지 지우고 되찾을 수 없어요. 쓰기 전에 `git status`가 깨끗한지 봐요.

일반 커밋을 `--hard`로 지우면 그 변경은 어느 브랜치에도 남지 않아요. 한 번 커밋한 것이면 2강에서 본 `git reflog`로 해시를 찾아 되돌아갈 수 있어요. merge는 브랜치가 남아 있으면 `git merge 브랜치`로 다시 합칠 수 있어요. 그래서 브랜치는 되돌릴 일이 없는지 확인한 뒤에 지워요. 이미 push한 커밋은 `git revert`로 되돌리고, push한 merge는 팀에 먼저 알려요.

### 브랜치 이름

`타입/하는-일` 형식으로 소문자와 하이픈만 써요. 새 기능은 `feature/login-button`, 버그 수정은 `fix/12-login-error`, 문서는 `docs/login-guide`, 구조 개선은 `refactor/user-api`, 설정과 패키지는 `chore/eslint-setup`처럼 적어요. 브랜치는 `feature/`로 시작하지만 그 안에서 하는 커밋 메시지는 `feat:`로 써요. `login`, `final2`처럼 무슨 일인지 모르는 이름이나 `Feature/Login Button`처럼 대문자와 띄어쓰기가 든 이름은 피해요.

## 실습

### 1. 브랜치 만들고 커밋하기

```bash
git branch
git branch feature/login
git checkout feature/login
printf "# 로그인\n아이디\n" > login.md
git add login.md
git commit -m "feat: 로그인 화면 추가"
echo "비밀번호" >> login.md
git add login.md
git commit -m "feat: 비밀번호 입력 추가"
```

`git branch`는 브랜치 목록을 보여 줘요. `*`가 지금 있는 브랜치예요. `git branch feature/login`은 만들기만 해서 아직 main에 있고, `git checkout feature/login`을 쳐야 옮겨 가요. `printf`는 `\n`이 있는 자리에서 줄을 바꿔 두 줄짜리 파일을 만들고, `>>`는 파일 끝에 한 줄을 더해요. 만들고 옮기는 두 줄은 `git checkout -b feature/login` 한 줄로도 쳐요.

### 2. main으로 합치기

merge는 받는 쪽에서 해요. 먼저 main으로 가서 가져올 브랜치 이름을 적어요.

```bash
git checkout main
git merge feature/login
git branch -d feature/login
git log --oneline
```

main에 새 커밋이 없었으니 `Fast-forward`가 나와요. `git branch -d`는 다 합친 브랜치를 지워요. 커밋은 main에 그대로 있어요.

### 3. 갈라진 길 합치기

새 브랜치와 main에서 커밋을 하나씩 해서 길을 두 갈래로 만들고 합쳐요.

```bash
git checkout -b docs/login-guide
echo "로그인 방법은 login.md를 봐요" >> README.md
git add README.md
git commit -m "docs: README에 로그인 안내 추가"
git checkout main
echo "nice to meet you" >> hello.md
git add hello.md
git commit -m "feat: 반가움 인사 추가"
git merge docs/login-guide
```

메시지 편집기가 열리면 그대로 저장하고 닫아요. vim이면 `:wq`를 치고 Enter를 눌러요. 이번에는 `Fast-forward` 대신 `Merge made by the 'ort' strategy.`가 나와요. 브랜치는 4번에서 또 쓰니 아직 지우지 않아요.

### 4. reset 세 가지 비교하기

실수한 커밋을 하나 만들고 옵션만 바꿔 가며 되돌려요. 아직 push하지 않은 커밋이라 되돌려도 괜찮아요. 한 줄씩 치고 `git status`마다 멈춰서 봐요.

```bash
echo "oops" >> hello.md
git add hello.md
git commit -m "feat: 실수한 커밋"
git reset --soft HEAD~1
git status
git commit -m "feat: 실수한 커밋"
git reset HEAD~1
git status
git add hello.md
git commit -m "feat: 실수한 커밋"
git reset --hard HEAD~1
git status
```

| 옵션 | `git status`에서 볼 것 | 처음 상태로 돌아가기 |
| --- | --- | --- |
| `--soft` | `Changes to be committed` 아래 hello.md | 대기실에 있으니 commit만 다시 해요 |
| `--mixed` (옵션 없음) | `Changes not staged for commit` 아래 hello.md | add부터 다시 해요 |
| `--hard` | `nothing to commit, working tree clean` | oops 줄이 파일에서도 사라졌어요. 여기서 끝내요 |

이제 맨 위 커밋은 3번의 merge 커밋이에요. 같은 명령으로 되돌리고, 브랜치가 남아 있으니 다시 합쳐요. 확인이 끝났으니 브랜치도 지워요.

```bash
git reset --hard HEAD~1
git log --oneline
git merge docs/login-guide
git branch -d docs/login-guide
```

`git branch`를 쳐서 `* main`만 나오면 끝이에요. `hello-git`은 지우지 말고 그대로 둬요. [다음 강의](../188-git-conflicts)는 이 모습에서 시작해서, 두 브랜치가 같은 줄을 고쳤을 때 나는 충돌을 풀어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git branch` | 브랜치 목록 보기 |
| `git branch 이름` | 브랜치 만들기 |
| `git checkout 이름` | 브랜치로 옮겨 가기 |
| `git checkout -b 이름` | 만들고 바로 옮겨 가기 |
| `git switch 이름` | 브랜치로 옮겨 가기 (`git checkout 이름`과 같은 일) |
| `git switch -c 이름` | 만들고 바로 옮겨 가기 (`git checkout -b 이름`과 같은 일) |
| `git merge 이름` | 지금 브랜치로 합치기 |
| `git branch -d 이름` | 합친 브랜치 지우기 |
| `git reset --soft HEAD~1` | push 전 커밋 취소, 변경은 대기실에 |
| `git reset HEAD~1` | push 전 커밋 취소, 변경은 작업 폴더에 |
| `git reset --hard HEAD~1` | push 전 커밋이나 merge 취소, 변경까지 지움 |
| `git log --oneline` | 커밋 기록과 브랜치 이름표 보기 |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `pathspec 'feature/nope' did not match` | 없는 브랜치예요. `git branch`로 이름을 확인하고, 새로 만들 땐 `git checkout -b` |
| `invalid reference: feature/nope` | switch에서 없는 브랜치로 갈 때 나와요. 새로 만들 땐 `git switch -c` |
| `a branch named 'feature/login' already exists` | 이미 있어요. `-b`(switch는 `-c`) 없이 `git checkout feature/login` |
| `would be overwritten by checkout` | 고친 내용이 남아 있어요. `git add`, `git commit` 뒤에 옮겨요 |
| `is not fully merged` | 아직 합치지 않은 커밋이 있어요. `git checkout main`, `git merge 브랜치` 뒤에 지워요 |
| `CONFLICT` | 두 브랜치가 같은 곳을 고쳤어요. `git merge --abort`로 합치기 전으로 돌아가고, 푸는 법은 [다음 강의](../188-git-conflicts)에서 봐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`slides/`에는 한 장에 한 파일이 있고, 순서와 파트는 `slides/deck.json`이 정해요. 슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요. `tools/gen_branch.py`는 커밋 그래프 장면(g, b, d, r, u로 시작하는 장)을, `tools/gen_pages.py`는 표지, 목차, 개념, 에러 장을 만들어요. 충돌과 Pull Request 장은 [188-git-conflicts](../188-git-conflicts)로 옮겼어요. 그 덱의 그래프는 이 덱의 마지막 모습에서 이어지니, 여기서 커밋이나 색을 바꾸면 그쪽도 같이 고쳐요. 명령은 이 폴더에서 쳐요. `python3 tools/gen_branch.py slides`와 `python3 tools/gen_pages.py slides`로 장을 만들고 `node ../tools/check.js slides shots`로 검사해요. HTML은 `node ../tools/build_player.js slides git-branch-slides.html`, PDF는 `node ../tools/export.js slides git-branch-slides.pdf`로 만들어요. 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요.

강조는 [tools/HIGHLIGHT.md](../tools/HIGHLIGHT.md)의 기법을 써요. 그래프 장면은 그래프 하나만 크게 두고, 터미널은 처음부터 보이고, 한 번 누르면 바뀐 이름표나 커밋 옆에 지시선과 짧은 라벨이 그려져요. 타자 애니메이션은 넘기는 횟수가 늘어서 쓰지 않아요. 라벨 글과 위치는 `gen_branch.py`의 `NOTE` 표에서 정해요. 설명 카드를 나란히 늘어놓지 않고 표, 타임라인, 구분선으로 묶어요. 에러 메시지에는 빨간 펜 상자를 그려요. 새 merge 커밋은 라벨과 함께 톡톡 튀고(펄스, `gen_branch.py`의 `PULSE`), 목차와 정리 표는 한 번 누르면 줄이 차례로 나와요. 에러 장의 상자 위치(`gen_pages.py`의 `ERR_BOX`)는 만든 HTML에서 잰 값이라, 에러 문구를 고치면 다시 재요.

터미널 출력은 git 2.43에서 실제로 실행해 확인했어요. 해시는 날짜를 고정해서 만든 값이라 내 화면과 달라요. 실습 1~4는 새 홈 폴더에서 zsh와 bash로 처음부터 끝까지 쳐서 확인했어요(git 2.54, macOS, 2026-12-23). 화면 폭 때문에 줄인 출력은 발표자 노트에 적어 두었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 2강 · Git 시작하기](../02-git-basics) · [커리큘럼](../README.md) · [다음: 터미널과 Git 4강 · 충돌 풀고 Pull Request로 합치기 →](../188-git-conflicts)

<!-- /curriculum:nav -->
