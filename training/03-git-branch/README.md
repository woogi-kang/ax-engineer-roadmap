# 터미널과 Git 3강 · 브랜치 만들고 합치기

> 커밋을 점으로, 브랜치를 그 점에 붙은 이름표로 그려서 명령마다 그래프가 어떻게 바뀌는지 봐요. 로그인 기능을 브랜치에서 만들고, 합치고, 충돌을 풀고, Pull Request로 팀과 합치는 데까지 이어서 해요. 2강에서 만든 `hello-git` 저장소를 그대로 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/03-git-branch/git-branch-slides.html) · [PDF 받기](https://axroadmap.com/decks/03-git-branch/git-branch-slides.pdf) | [터미널과 Git 2강 · Git 시작하기](../02-git-basics) | [터미널과 Git 4강 · 변경 내용 비교하기 (diff)](../04-git-diff) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 커밋 그래프에서 커밋, 브랜치, `HEAD`가 무엇을 가리키는지 읽어요.
- `branch`, `checkout`으로 브랜치를 만들고 옮겨 다니며 작업해요. 같은 일을 하는 `switch`도 읽고 써요.
- `merge`로 브랜치를 합치고 fast-forward와 merge 커밋을 구분해요.
- push 전에 커밋과 merge를 `reset --soft`, `--mixed`, `--hard`로 되돌리고 셋의 차이를 설명해요.
- 충돌 메시지를 보고 종류를 알아낸 뒤 직접 풀어요.
- 브랜치를 GitHub에 올리고 Pull Request로 합쳐요.
- 합친 뒤 main으로 가서 fetch, pull로 맞추고 다음 브랜치를 최신 main에서 만들어요.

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
| 5. 되돌리기 | 26–38 | `reset --soft` `--mixed` `--hard`, 일반 커밋과 merge 커밋 두 경우, 다시 merge |
| 6. 충돌 풀기 | 39–45 | 충돌이 나는 때, 표시 읽기, 고치고 커밋, `merge --abort` |
| 7. GitHub에서 함께 | 46–56 | `push origin 브랜치`, Pull Request, main으로 가서 `fetch`, `pull`, 다음 브랜치, GitHub Flow |
| 8. 충돌 시나리오 | 57–68 | 바로 옆 줄, 지움 vs 고침, 같은 이름 새 파일(실습 7에서 직접), pull과 Pull Request(보기만) |
| 9. 문제 해결 | 69–71 | 자주 나는 에러 |
| 요약 | 72 | 한 장 요약 |

## 핵심 개념

### 그래프 읽기

| 모양 | 뜻 |
| --- | --- |
| 점 | 커밋 하나 |
| 흰 점 | 두 줄기를 합친 merge 커밋 |
| 색 이름표 (`main`, `feature/login`) | 브랜치. 커밋 하나를 가리키는 이름표예요 |
| 검은 `HEAD` | 지금 내가 있는 브랜치 |
| 보라 이름표 (`origin/main`) | GitHub에 있는 브랜치 위치 |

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

### 5. 충돌 만들고 풀기

`login.md` 첫 줄을 두 브랜치에서 다르게 고쳐서 일부러 충돌을 내요.

```bash
git checkout -b feature/login-title
printf "# 로그인하기\n아이디\n비밀번호\n" > login.md
git add login.md
git commit -m "feat: 로그인 제목 바꾸기"
git checkout main
printf "# 로그인 페이지\n아이디\n비밀번호\n" > login.md
git add login.md
git commit -m "feat: 로그인 제목 다듬기"
git merge feature/login-title
cat login.md
```

`CONFLICT (content): Merge conflict in login.md`가 나오고, 파일에 충돌 표시가 생겨요.

```
<<<<<<< HEAD
# 로그인 페이지
=======
# 로그인하기
>>>>>>> feature/login-title
아이디
비밀번호
```

`login.md`를 에디터로 열어 `# 로그인하기`, `아이디`, `비밀번호` 세 줄만 남기고 저장해요. 아래 첫 줄은 같은 세 줄로 파일을 새로 쓰는 명령이라, 에디터로 고쳤으면 빼고 쳐요.

```bash
printf "# 로그인하기\n아이디\n비밀번호\n" > login.md
git add login.md
git commit -m "fix: 로그인 제목 충돌 해결"
git branch -d feature/login-title
```

파일 안에 표시가 생긴 충돌은 늘 이 순서로 풀어요.

1. `git status`로 충돌 난 파일을 찾아요.
2. 파일을 열어 `<<<<<<<`, `=======`, `>>>>>>>` 사이에서 남길 내용만 두고 표시 세 줄을 지워요.
3. `git add 파일`, `git commit -m "fix: 충돌 해결"`을 차례로 쳐요.

`<<<<<<< HEAD` 아래는 지금 내 브랜치 내용이고, `=======` 아래는 합치려는 쪽 내용이에요. 헷갈리면 `git merge --abort`로 합치기 전으로 돌아가요.

### 6. Pull Request로 합치기

여기까지는 혼자 쓰던 저장소라 main을 직접 올려요. 그다음부터는 브랜치를 올리고 PR로 합쳐요.

```bash
git push origin main
git checkout -b feature/login-button
echo "로그인 버튼" >> login.md
git add login.md
git commit -m "feat: 로그인 버튼 추가"
git push origin feature/login-button
```

GitHub에서 Pull Request를 만들고 Merge 버튼으로 합쳐요. 그다음 합친 쪽 브랜치인 main으로 가서 내 컴퓨터도 맞춰요.

```bash
git checkout main
git fetch origin
git log --oneline origin/main
git pull origin main
git branch -d feature/login-button
git checkout -b feature/login-error
```

`git fetch origin`은 GitHub의 새 커밋을 받아만 와요. 그래서 `git log --oneline origin/main` 맨 위에 `Merge pull request`가 보여도 내 main은 아직 그대로예요. `git pull origin main`까지 쳐야 내 main이 GitHub과 같아져요. 그다음 합친 브랜치를 지우고, 다음 일을 할 브랜치를 최신 main에서 만들어요.

브랜치 하나가 합쳐질 때마다 이 순서를 반복해요. pull 하기 전의 main에서 새 브랜치를 만들면 방금 합친 커밋 없이 시작해서 나중에 충돌이 나기 쉬워요.

### 7. 충돌 종류별로 만들어 보기

슬라이드 57–62쪽의 충돌 세 가지를 직접 만들고 풀어요. `hello-git`은 그대로 두고 새 연습 폴더에서 해요. GitHub은 쓰지 않아요. 세 가지가 한 저장소에서 이어지니 위에서부터 차례로 쳐요.

```bash
mkdir ~/conflict-lab && cd ~/conflict-lab
git init
printf "아이디\n비밀번호\n" > login.md
echo "임시 로그인 화면" > old-login.md
git add login.md old-login.md
git commit -m "feat: 로그인 화면 추가"
```

**붙어 있는 줄.** 브랜치에서는 첫째 줄을, main에서는 바로 아래 둘째 줄을 고쳐요.

```bash
git checkout -b feature/login-email
printf "이메일\n비밀번호\n" > login.md
git add login.md
git commit -m "feat: 아이디를 이메일로 바꾸기"
git checkout main
printf "아이디\n비밀번호 (8자 이상)\n" > login.md
git add login.md
git commit -m "feat: 비밀번호 안내 추가"
git merge feature/login-email
cat login.md
```

서로 다른 줄인데 `CONFLICT (content): Merge conflict in login.md`가 나와요. Git이 붙어 있는 줄을 한 덩어리로 봐서 그래요. `cat`으로 보면 양쪽의 두 줄이 통째로 표시 안에 들어 있어요. 양쪽에서 바뀐 줄을 하나씩 골라 남겨요. 에디터로 고쳤으면 `printf` 줄은 빼고 쳐요.

```bash
printf "이메일\n비밀번호 (8자 이상)\n" > login.md
git add login.md
git commit -m "fix: 로그인 입력 충돌 해결"
```

**지움과 고침.** 브랜치에서는 `old-login.md`를 지우고, main에서는 그 파일에 한 줄을 더해요. `git rm`은 파일을 지우고 지운 것까지 대기실에 올려요.

```bash
git checkout -b chore/remove-old-login
git rm old-login.md
git commit -m "chore: 옛 로그인 화면 삭제"
git checkout main
echo "아이디" >> old-login.md
git add old-login.md
git commit -m "feat: 옛 로그인 화면에 아이디 추가"
git merge chore/remove-old-login
git status
```

`CONFLICT (modify/delete)`로 시작하는 줄이 나오고, `git status`에는 `deleted by them: old-login.md`가 보여요. them은 합치려는 브랜치예요. 이번에는 파일 안에 충돌 표시가 없어요. 지울지 남길지만 정하면 되고, 여기서는 지워요. 남기려면 `git rm` 대신 `git add old-login.md`를 치고 커밋해요.

```bash
git rm old-login.md
git commit -m "chore: 옛 로그인 화면 삭제 반영"
```

**같은 이름의 새 파일.** 브랜치와 main에서 `signup.md`를 따로 만들어요.

```bash
git checkout -b feature/signup
echo "- 이메일" > signup.md
git add signup.md
git commit -m "feat: 회원가입에 이메일 추가"
git checkout main
echo "- 전화번호" > signup.md
git add signup.md
git commit -m "feat: 회원가입에 전화번호 추가"
git merge feature/signup
cat signup.md
```

`CONFLICT (add/add): Merge conflict in signup.md`가 나오고, 파일 전체가 표시 안에 들어 있어요. 회원가입 항목은 둘 다 필요하니 두 줄을 모두 남겨요.

```bash
echo "- 이메일" > signup.md
echo "- 전화번호" >> signup.md
git add signup.md
git commit -m "fix: 회원가입 항목 합치기"
git status
```

`nothing to commit, working tree clean`이 나오면 세 가지를 모두 푼 거예요. 다음 강의는 다시 `~/hello-git`에서 해요. 시나리오 5와 6(63–67쪽)은 팀원이 GitHub에 먼저 올려야 생기는 충돌이라 여기서는 보기만 해요. 64쪽의 `git config --global pull.rebase false`만 지금 한 번 쳐 두고, 충돌은 [터미널과 Git 6강](../06-team-repo)에서 팀 레포로 만들고 풀어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git branch` | 브랜치 목록 보기 |
| `git branch 이름` | 브랜치 만들기 |
| `git checkout 이름` | 브랜치로 옮겨 가기 |
| `git checkout -b 이름` | 만들고 바로 옮겨 가기 |
| `git switch 이름`, `git switch -c 이름` | checkout과 같은 일 (브랜치 전용) |
| `git merge 이름` | 지금 브랜치로 합치기 |
| `git branch -d 이름` | 합친 브랜치 지우기 |
| `git merge --abort` | 충돌 난 merge 취소 |
| `git reset HEAD~1` | push 전 커밋 취소, 변경은 작업 폴더에 |
| `git reset --hard HEAD~1` | push 전에 끝낸 merge 되돌리기 |
| `git rm 파일` | 파일을 지우고 대기실에 올리기 |
| `git push origin 이름` | 브랜치를 GitHub에 올리기 |
| `git config --global pull.rebase false` | pull할 때 merge로 합치기 (처음 한 번) |
| `git log --oneline` | 커밋 기록과 브랜치 이름표 보기 |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `pathspec 'feature/nope' did not match` | 없는 브랜치예요. `git branch`로 이름을 확인하고, 새로 만들 땐 `git checkout -b` |
| `invalid reference: feature/nope` | switch에서 없는 브랜치로 갈 때 나와요. 새로 만들 땐 `git switch -c` |
| `a branch named 'feature/login' already exists` | 이미 있어요. `-b`(switch는 `-c`) 없이 `git checkout feature/login` |
| `would be overwritten by checkout` | 고친 내용이 남아 있어요. `git add`, `git commit` 뒤에 옮겨요 |
| `is not fully merged` | 아직 합치지 않은 커밋이 있어요. `git checkout main`, `git merge 브랜치` 뒤에 지워요 |
| `CONFLICT (content)` | 같은 줄이나 바로 옆 줄을 양쪽에서 고쳤어요. 실습 5의 순서대로 풀어요 |
| `CONFLICT (modify/delete)` | 한쪽은 파일을 지우고 한쪽은 고쳤어요. 지우려면 `git rm 파일`, 남기려면 `git add 파일`, 그다음 commit |
| `CONFLICT (add/add)` | 양쪽이 같은 이름의 새 파일을 만들었어요. 실습 5의 순서대로 풀어요 |
| `fatal: Need to specify how to reconcile divergent branches.` | 내 main과 GitHub main이 갈라진 채 pull했어요. `git config --global pull.rebase false`를 한 번 치고 다시 `git pull origin main` |
| PR 화면의 `This branch has conflicts` | PR을 올린 사이 main이 같은 곳을 바꿨어요. 내 브랜치에서 `git pull origin main`, 충돌을 풀고 `git push origin 브랜치` |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`slides/`에는 한 장에 한 파일이 있고, 순서와 파트는 `slides/deck.json`이 정해요. 슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요. `tools/gen_branch.py`는 커밋 그래프 장면(g, b, d, r, u, c, p로 시작하는 장)을, `tools/gen_pages.py`는 표지, 목차, 개념, 충돌 시나리오, PR, 에러 장을 만들어요. 명령은 이 폴더에서 쳐요. `python3 tools/gen_branch.py slides`와 `python3 tools/gen_pages.py slides`로 장을 만들고 `node ../tools/check.js slides shots`로 검사해요. HTML은 `node ../tools/build_player.js slides git-branch-slides.html`, PDF는 `node ../tools/export.js slides git-branch-slides.pdf`로 만들어요. 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요.

강조는 [tools/HIGHLIGHT.md](../tools/HIGHLIGHT.md)의 기법을 써요. 그래프 장면은 그래프 하나만 크게 두고, 터미널은 처음부터 보이고, 한 번 누르면 바뀐 이름표나 커밋 옆에 지시선과 짧은 라벨이 그려져요. 타자 애니메이션은 넘기는 횟수가 늘어서 쓰지 않아요. 라벨 글과 위치는 `gen_branch.py`의 `NOTE` 표에서 정해요. 설명 카드를 나란히 늘어놓지 않고 표, 타임라인, 구분선으로 묶어요. 충돌과 에러 메시지에는 빨간 펜 상자를 그려요. 새 merge 커밋은 라벨과 함께 톡톡 튀고(펄스, `gen_branch.py`의 `PULSE`), 목차와 정리 표는 한 번 누르면 줄이 차례로 나와요. push가 거절되는 장 하나만 그 줄이 흔들리고, PR 충돌 장 하나만 경고 상자로 다가가요. 에러 장의 상자 위치(`gen_pages.py`의 `ERR_BOX`)는 만든 HTML에서 잰 값이라, 에러 문구를 고치면 다시 재요.

터미널 출력은 git 2.43에서 실제로 실행해 확인했어요. 해시는 날짜를 고정해서 만든 값이라 내 화면과 달라요. 충돌 시나리오 2~6은 시나리오마다 저장소를 따로 만들어 실행했어요. 실습 7은 새 홈 폴더에서 zsh와 bash로 처음부터 끝까지 쳐서 확인했어요(git 2.54, macOS, 2026-12-23). 화면 폭 때문에 줄인 출력은 발표자 노트에 적어 두었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 2강 · Git 시작하기](../02-git-basics) · [커리큘럼](../README.md) · [다음: 터미널과 Git 4강 · 변경 내용 비교하기 (diff) →](../04-git-diff)

<!-- /curriculum:nav -->
