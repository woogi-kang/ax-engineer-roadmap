# 터미널과 Git 4강 · 변경 내용 비교하기 (diff)

> 2강의 네 칸 그림에서 diff가 어느 두 칸을 비교하는지 봐요. add 전, commit 전, merge 전에 무엇이 바뀌는지 확인하는 습관을 만들어요. 3강에서 쓰던 `hello-git` 저장소와 `login.md`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/04-git-diff/git-diff-slides.html) · [PDF 받기](https://axroadmap.com/decks/04-git-diff/git-diff-slides.pdf) | [터미널과 Git 4강 · 충돌 풀고 Pull Request로 합치기](../188-git-conflicts) | [터미널과 Git 6강 · 커밋 기록 한눈에 보기](../05-git-graph) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- `git diff`와 `git diff --staged`가 네 칸 중 어느 두 칸을 비교하는지 말해요.
- diff 출력에서 지운 줄(`-`), 넣은 줄(`+`), 위치(`@@`)를 읽어요.
- `git show`로 커밋 하나가 무엇을 바꿨는지 봐요.
- merge 전에 `git diff main...feature/login`으로 들어올 변경을 미리 봐요.
- 충돌이 났을 때 `git diff`로 충돌 난 곳을 찾아요.
- `.gitignore`로 올리면 안 되는 파일을 Git에서 빼요.

## 시작하기 전에

3강 실습이 끝나면 `feature/login-error` 브랜치에 있어요. main으로 돌아와서 `login.md`를 이번 강의의 첫 모습으로 맞춰요.

```bash
cd ~/hello-git
git status
git checkout main
git branch -d feature/login-error
printf "# 로그인\n아이디\n비밀번호\n" > login.md
git add login.md
git commit -m "chore: 4강 시작 상태로 맞추기"
git branch
```

- `git status`에 고친 파일이 나오면 먼저 add, commit 하고 시작해요.
- 커밋할 때 `nothing to commit`이 나오면 이미 같은 모습이에요. 그대로 넘어가요.
- 마지막 `git branch`에는 `* main`만 남아야 해요. 다른 브랜치가 더 있으면 `git branch -d 이름`으로 지워요.

폴더가 없거나 상태가 많이 다르면 새 저장소로 시작해요. GitHub에 `hello-git-4`라는 빈 저장소를 만들고 아래 명령을 쳐요.

```bash
cd ~
mkdir hello-git-4 && cd hello-git-4
git init
echo "# hello-git" > README.md
printf "# 로그인\n아이디\n비밀번호\n" > login.md
git add README.md login.md
git commit -m "feat: 로그인 화면 추가"
git remote add origin https://github.com/kim/hello-git-4.git
git push origin main
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. diff란? | 3–4 | status는 파일 이름만, diff는 바뀐 줄까지. 네 칸 중 어느 두 칸을 비교하나 |
| 2. git diff | 5–8 | add 전에 고친 줄 보기, 출력 읽는 법(`-`, `+`, `@@`), add 뒤엔 빈 화면 |
| 3. git diff --staged | 9–12 | 커밋될 내용 확인, add 뒤에 또 고쳤을 때, 커밋하고 나면 |
| 4. git show와 브랜치 비교 | 13–16 | 커밋 하나 들여다보기, 비교할 브랜치 만들기, merge 전에 점 세 개로 미리 보기, 순서를 바꾸면 뒤집히는 기호 |
| 5. .gitignore | 17–19 | `.env` 숨기기, 자주 적는 이름 |
| 6. 비교와 막힐 때 | 20–23 | status를 보고 명령 고르기, 아무것도 안 나올 때, 화면이 안 끝날 때, 이미 커밋한 파일 |
| 7. 실제 상황 | 24–28 | merge 전에 충돌 미리 보고 풀기, 커밋 전에 빠진 파일 찾기 |
| 요약 | 29 | 한 장 요약 |

## 핵심 개념

### 어느 두 칸을 비교하나

| 명령 | 비교하는 두 칸 | 언제 |
| --- | --- | --- |
| `git diff` | ① 작업 폴더와 ② 대기실 | add 전. status의 빨간 글씨 파일 |
| `git diff --staged` | ② 대기실과 ③ 마지막 커밋 | commit 전. status의 초록 글씨 파일 |
| `git show` | 커밋 하나와 바로 전 커밋 | commit 뒤 |
| `git diff main...feature/login` | 두 브랜치가 갈라진 커밋과 feature/login의 마지막 커밋 | merge 전 |

대기실이 비어 있으면 마지막 커밋과 같은 모습이 기준이 돼요. `--staged` 대신 `--cached`라고 써도 같아요.

### 출력 읽기

```
diff --git a/login.md b/login.md      어느 파일인지 (a/ = 예전, b/ = 지금)
index ef88ce3..7d67f3e 100644
--- a/login.md
+++ b/login.md
@@ -1,3 +1,4 @@                       예전 1번째 줄부터 3줄, 지금 1번째 줄부터 4줄
 # 로그인                              앞이 빈칸: 그대로인 줄
 아이디
-비밀번호                              - 지운 줄 (빨강)
+비밀번호 (8자 이상)                   + 넣은 줄 (초록)
+로그인 버튼
```

한 줄을 고치면 `-` 한 줄과 `+` 한 줄이 짝으로 나와요.

### merge 전에는 점 세 개로 비교해요

| 명령 | 보여 주는 것 |
| --- | --- |
| `git diff main...feature/login` | 갈라진 뒤 feature/login에서 바뀐 것. merge하면 main에 들어올 변경이에요 |
| `git diff main feature/login` | 두 브랜치가 지금 서로 다른 것 전부. main에서만 바뀐 것도 섞여 나와요 |
| `git diff feature/login main` | 바로 위와 같은 차이가 `+`와 `-`만 뒤집혀 나와요 |

갈라진 뒤에 main에서 `notice.md`를 새로 커밋했다고 해 봐요. 점 없이 비교하면 `notice.md`가 지워질 파일처럼 나와요. 하지만 merge해도 `notice.md`는 그대로 있어요. 그래서 merge 전에는 점 세 개를 쓰고, 받을 쪽 main을 앞에 써요.

충돌이 날지 미리 보려면 이름 순서를 바꿔 두 번 봐요.

```bash
git diff main...feature/login
git diff feature/login...main
```

첫 번째는 feature/login에서, 두 번째는 main에서 바뀐 줄이에요. 같은 줄을 양쪽에서 다르게 고쳤으면 merge할 때 충돌이 나요. 한쪽에만 나오는 줄은 충돌 없이 합쳐져요.

## 실습

### 1. add 전과 commit 전에 확인하기

```bash
printf "# 로그인\n아이디\n비밀번호 (8자 이상)\n로그인 버튼\n" > login.md
git diff
git add login.md
git diff
git diff --staged
git commit -m "feat: 로그인 화면에 안내와 버튼 추가"
git show
```

| 명령 | 볼 것 |
| --- | --- |
| 첫 번째 `git diff` | 고친 줄이 나와요 |
| 두 번째 `git diff` | add한 뒤라 아무것도 안 나와요 |
| `git diff --staged` | 커밋될 내용이 나와요 |
| `git show` | 방금 만든 커밋이 바꾼 것이 나와요 |

### 2. merge 전에 브랜치 비교하기

feature/login에서 `login.md`의 제목을 바꾸고 비밀번호 찾기 줄을 더해요. 그다음 main에서 `notice.md`를 만들어 두 브랜치가 갈라지게 해요.

```bash
git checkout -b feature/login
printf "# 로그인하기\n아이디\n비밀번호 (8자 이상)\n로그인 버튼\n비밀번호 찾기\n" > login.md
git add login.md
git commit -m "feat: 로그인 제목 바꾸고 비밀번호 찾기 추가"
git checkout main
echo "# 공지" > notice.md
git add notice.md
git commit -m "docs: 공지 파일 추가"
```

이제 merge 전에 비교해요. `--stat`은 파일 이름과 줄 수만 보여 줘요.

```bash
git diff main...feature/login
git diff --stat main...feature/login
git diff --stat main feature/login
```

점 세 개를 쓴 두 명령에는 `login.md`만 나와요. 마지막 명령에는 `notice.md`도 지워질 파일처럼 나와요.

합쳐서 확인하고, 다 쓴 브랜치를 지워요. 커밋 메시지 편집기가 열리면 그대로 저장하고 닫아요. vim이면 `:wq`를 치고 Enter를 눌러요.

```bash
git merge feature/login
ls
git branch -d feature/login
```

`ls`에 `notice.md`가 그대로 있어요.

### 3. 충돌 난 곳을 git diff로 찾기

이번에는 같은 줄을 양쪽에서 다르게 고쳐서 일부러 충돌을 내요. 합치기 전에 먼저 두 방향으로 비교해요.

```bash
git checkout -b feature/login-title
printf "# 로그인 화면\n아이디\n비밀번호 (8자 이상)\n로그인 버튼\n비밀번호 찾기\n" > login.md
git add login.md
git commit -m "feat: 로그인 제목 다듬기"
git checkout main
printf "# 로그인 페이지\n아이디\n비밀번호 (8자 이상)\n로그인 버튼\n비밀번호 찾기\n" > login.md
git add login.md
git commit -m "feat: 로그인 제목을 페이지로 바꾸기"
git diff main...feature/login-title
git diff feature/login-title...main
git merge feature/login-title
git diff
```

두 비교에 `-# 로그인하기`가 똑같이 나와요. 같은 줄을 양쪽에서 고쳤다는 뜻이라 merge가 `CONFLICT`로 멈춰요. 그 상태에서 치는 마지막 `git diff`는 충돌 난 곳만 보여 줘요.

```
@@@ -1,4 -1,4 +1,8 @@@
++<<<<<<< HEAD
 +# 로그인 페이지
++=======
+ # 로그인 화면
++>>>>>>> feature/login-title
  아이디
```

기호가 두 칸인 것은 두 브랜치와 각각 비교해서예요. `++`는 Git이 넣은 충돌 표시이고, 위쪽이 지금 있는 main, 아래쪽이 feature/login-title의 줄이에요.

`login.md`를 에디터로 열어 표시 세 줄과 `# 로그인 화면`을 지우고 저장해요. 아래 첫 줄은 같은 내용으로 파일을 새로 쓰는 명령이라, 에디터로 고쳤으면 빼고 쳐요.

```bash
printf "# 로그인 페이지\n아이디\n비밀번호 (8자 이상)\n로그인 버튼\n비밀번호 찾기\n" > login.md
git add login.md
git diff
git diff --staged
git commit -m "fix: 로그인 제목 충돌 해결"
git branch -d feature/login-title
```

`git add`를 하고 나면 두 `git diff` 모두 아무것도 안 나와요. main의 제목을 그대로 남겨서 main에 들어올 변경이 없기 때문이에요. feature/login-title의 제목을 골랐다면 `--staged`에 그 줄이 나와요.

### 4. 커밋 전에 빠진 파일 찾기

```bash
echo "회원가입 링크" >> login.md
echo "# 회원가입" > signup.md
git add login.md
git diff --staged --stat
git status
git add signup.md
git diff --staged --stat
git commit -m "feat: 회원가입 화면과 링크 추가"
```

두 파일을 만들었는데 첫 번째 `--stat`에는 `1 file changed`가 나와요. `git status`를 보면 `signup.md`가 Untracked로 남아 있어요. `signup.md`를 add한 뒤에는 `2 files changed`가 나와요.

### 5. .gitignore 만들기

```bash
echo "API_KEY=abc123" > .env
git status
echo ".env" > .gitignore
git status
git add .gitignore
git commit -m "chore: .env를 gitignore에 추가"
```

첫 번째 `git status`에는 `.env`가 빨간 글씨로 나와요. 두 번째에는 `.env`가 사라지고 `.gitignore`만 나와요.

`.gitignore`는 Git이 아직 모르는 파일에만 통해요. 로그 파일을 먼저 커밋한 뒤에 규칙을 적어서 확인해요.

```bash
echo "start" > app.log
git add app.log
git commit -m "chore: 로그 파일 추가"
echo "*.log" >> .gitignore
echo "error" >> app.log
git status
git rm --cached app.log
git status
git add .gitignore
git commit -m "chore: 로그 파일을 기록에서 빼기"
ls
git push origin main
```

첫 번째 `git status`에는 `*.log`를 적었는데도 `app.log`가 나와요. 이미 커밋해서 Git이 아는 파일이기 때문이에요. `git rm --cached`를 치면 `deleted: app.log`로 바뀌고, 커밋한 뒤 `ls`를 치면 파일은 폴더에 그대로 있어요.

마지막 줄은 오늘 만든 커밋을 GitHub에 올려요. 혼자 쓰는 연습 저장소라 main에 바로 올려요. 5강은 이 상태에서 이어져요.

자주 적는 것들이에요. 한 줄에 하나씩 쓰고, 끝에 `/`는 폴더, `*`는 아무 글자, `#`은 메모예요.

```
.env
node_modules/
__pycache__/
.venv/
*.log
.DS_Store
```

> **주의** 비밀 값을 이미 push했다면 `git rm --cached`로는 부족해요. 예전 커밋에 값이 남아 있으니 키를 새로 발급받아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git diff` | add 전에 고친 줄 보기 |
| `git diff --staged` | 커밋될 줄 보기 |
| `git show` | 마지막 커밋이 바꾼 것 보기 |
| `git show 해시` | 그 커밋이 바꾼 것 보기 |
| `git diff main...브랜치` | merge하면 main에 들어올 변경 보기 |
| `git diff main 브랜치` | 두 브랜치가 지금 어떻게 다른지 보기 |
| `git diff --stat` | 파일 이름과 바뀐 줄 수만 보기 |
| `git diff --staged --stat` | 커밋에 들어갈 파일 목록과 줄 수 보기 |
| `git rm --cached 파일` | 이미 커밋한 파일을 기록 대상에서 빼기 (파일은 남아요) |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `git diff`에 아무것도 안 나와요 | 이미 add했으면 `git diff --staged`, 이미 commit했으면 `git show`로 봐요 |
| 새로 만든 파일이 `git diff`에 안 나와요 | Untracked 파일은 안 나와요. `git add` 뒤에 `git diff --staged`로 봐요 |
| 화면 아래에 `:`나 `(END)`가 보이고 멈춰요 | 출력이 길어서 한 화면씩 보여 주는 중이에요. Space로 넘기고 `q`로 나와요 |
| `.gitignore`에 적었는데 status에 계속 나와요 | 이미 커밋한 파일이에요. `git rm --cached 파일` 뒤에 commit 해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (터미널이 주인공, 오른쪽 칸 그림은 비교하는 두 칸만 표시)
  demo.sh          실습을 새 저장소에서 다시 실행해 실제 출력 확인
git-diff-slides.html  배포용 HTML
git-diff-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/diff-demo
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides git-diff-slides.html
node ../tools/export.js slides git-diff-slides.pdf
```

터미널 출력은 `tools/demo.sh`로 git 2.43에서 실제로 실행해 옮겼어요. 날짜를 고정해서 해시가 매번 같게 나와요. 수강생 화면의 해시는 달라요. status의 안내 문구처럼 화면 폭 때문에 뺀 줄은 발표자 노트에 적어 두었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 4강 · 충돌 풀고 Pull Request로 합치기](../188-git-conflicts) · [커리큘럼](../README.md) · [다음: 터미널과 Git 6강 · 커밋 기록 한눈에 보기 →](../05-git-graph)

<!-- /curriculum:nav -->
