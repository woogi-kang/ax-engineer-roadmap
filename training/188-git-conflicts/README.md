# 터미널과 Git 4강 · 충돌 풀고 Pull Request로 합치기

> 두 브랜치가 같은 줄을 고치면 Git이 멈추고 어느 쪽을 남길지 물어봐요. 이 충돌을 직접 만들어 풀고, 브랜치를 GitHub에 올려 Pull Request로 합치고, 내 컴퓨터의 main을 다시 맞추는 데까지 해요. 3강에서 쓰던 `hello-git` 저장소를 그대로 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/188-git-conflicts/git-conflicts-slides.html) · [PDF 받기](https://axroadmap.com/decks/188-git-conflicts/git-conflicts-slides.pdf) | [터미널과 Git 3강 · 브랜치 만들고 합치기](../03-git-branch) | [터미널과 Git 5강 · 변경 내용 비교하기 (diff)](../04-git-diff) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 충돌 표시에서 내 브랜치 내용과 합치려는 쪽 내용을 구분해요.
- 충돌 메시지를 보고 종류를 알아낸 뒤 직접 풀어요.
- 풀다가 꼬이면 `merge --abort`로 합치기 전으로 돌아가요.
- 브랜치를 GitHub에 올리고 Pull Request로 합쳐요.
- 합친 뒤 main으로 가서 fetch, pull로 맞추고 다음 브랜치를 최신 main에서 만들어요.

## 시작하기 전에

브랜치를 만들고 merge로 합치는 법은 [3강](../03-git-branch)에서 배워요. 처음이면 3강부터 해요.

3강 실습을 끝낸 `~/hello-git`을 이어서 써요. 3강을 `hello-git-3`에서 했으면 그 폴더에서 이어 해요. 먼저 상태를 봐요.

```bash
cd ~/hello-git
git status
git branch
cat login.md
```

`On branch main`과 `nothing to commit, working tree clean`이 나오고, 브랜치 목록에 `* main`만 있고, `login.md`가 `# 로그인`, `아이디`, `비밀번호` 세 줄이면 실습으로 가요.

다르게 나오거나 폴더가 없으면 새 저장소로 시작해요. [2강](../02-git-basics) 실습 1의 처음 설정을 마친 컴퓨터에서 해요. GitHub에 `hello-git-conflict`라는 빈 저장소를 만들고 아래 명령을 쳐요. 그다음부터 나오는 `hello-git`은 `hello-git-conflict`로 바꿔 읽어요.

```bash
cd ~
mkdir hello-git-conflict && cd hello-git-conflict
git init
printf "hello\nnice to meet you\n" > hello.md
printf "# hello-git\n로그인 방법은 login.md를 봐요\n" > README.md
printf "# 로그인\n아이디\n비밀번호\n" > login.md
git add hello.md README.md login.md
git commit -m "feat: 로그인 화면 추가"
git remote add origin https://github.com/kim/hello-git-conflict.git
git push origin main
```

이렇게 시작하면 커밋이 하나뿐이라 `git log`가 슬라이드보다 짧아요. 파일 내용은 같아서 실습은 똑같이 돼요. GitHub 로그인이 안 되면 2강 실습 3을 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 충돌 풀기 | 3–10 | 3강에서 이어서 시작, 충돌이 나는 때, 표시 읽기, `merge --abort`, 고치고 커밋 |
| 2. GitHub에서 함께 | 11–21 | `push origin 브랜치`, Pull Request, main으로 가서 `fetch`, `pull`, 다음 브랜치, GitHub Flow |
| 3. 충돌 시나리오 | 22–33 | 바로 옆 줄, 지움 vs 고침, 같은 이름 새 파일(실습 3에서 직접), pull과 Pull Request(보기만) |
| 4. 막힐 때와 요약 | 34–36 | 되돌리는 명령 고르기, 지워지지 않는 브랜치, 한 장 요약 |

## 핵심 개념

그래프의 점, 이름표, `HEAD`를 읽는 법은 [3강](../03-git-branch)과 같아요. 보라 이름표(`origin/main`)는 GitHub에 있는 브랜치 위치예요.

### 충돌이 나는 때

| 두 브랜치가 고친 곳 | 결과 |
| --- | --- |
| 서로 다른 파일 | Git이 알아서 합쳐요 |
| 같은 파일의 멀리 떨어진 줄 | Git이 알아서 합쳐요 |
| 같은 줄이나 바로 옆 줄 | 충돌. 사람이 골라요 |
| 한쪽은 파일을 지우고 한쪽은 고침 | 충돌. 사람이 골라요 |

### 충돌 푸는 순서

`<<<<<<< HEAD` 아래는 지금 내 브랜치 내용이고, `=======` 아래는 합치려는 쪽 내용이에요. 헷갈리면 `git merge --abort`로 합치기 전으로 돌아가요.

파일 안에 표시가 생긴 충돌은 늘 이 순서로 풀어요.

1. `git status`로 충돌 난 파일을 찾아요.
2. 파일을 열어 `<<<<<<<`, `=======`, `>>>>>>>` 사이에서 남길 내용만 두고 표시 세 줄을 지워요.
3. `git add 파일`, `git commit -m "fix: 충돌 해결"`을 차례로 쳐요.

### 합친 뒤 내 main 맞추기

`git fetch origin`은 GitHub의 새 커밋을 받아만 와요. 그래서 `git log --oneline origin/main` 맨 위에 `Merge pull request`가 보여도 내 main은 아직 그대로예요. `git pull origin main`까지 쳐야 내 main이 GitHub과 같아져요. 그다음 합친 브랜치를 지우고, 다음 일을 할 브랜치를 최신 main에서 만들어요.

브랜치 하나가 합쳐질 때마다 이 순서를 반복해요. pull 하기 전의 main에서 새 브랜치를 만들면 방금 합친 커밋 없이 시작해서 나중에 충돌이 나기 쉬워요.

### 언제 무엇으로 되돌리나

push 전이면 reset, push 후면 revert를 써요.

| 상황 | 명령 | 볼 것 |
| --- | --- | --- |
| 충돌이 나서 merge가 멈췄어요 | `git merge --abort` | 합치기 전으로 돌아가요 |
| 커밋했는데 아직 push 전이에요 | `git reset HEAD~1` | 고친 내용은 작업 폴더에 남아요 |
| merge를 끝냈고 아직 push 전이에요 | `git reset --hard HEAD~1` | 커밋하지 않은 변경도 지워지니 `git status`가 깨끗한지 먼저 봐요 |
| push까지 했어요 | `git revert 커밋` | merge 커밋이면 팀에 먼저 알려요 |

## 실습

### 1. 충돌 만들고 풀기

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

두 제목 가운데 무엇을 남길지 헷갈리면, 커밋하기 전에 `git merge --abort`로 돌아가서 다시 합쳐요.

`login.md`를 에디터로 열어 `# 로그인하기`, `아이디`, `비밀번호` 세 줄만 남기고 저장해요. 아래 첫 줄은 같은 세 줄로 파일을 새로 쓰는 명령이라, 에디터로 고쳤으면 빼고 쳐요.

```bash
printf "# 로그인하기\n아이디\n비밀번호\n" > login.md
git add login.md
git commit -m "fix: 로그인 제목 충돌 해결"
git branch -d feature/login-title
```

### 2. Pull Request로 합치기

여기까지는 혼자 쓰던 저장소라 main을 직접 올려요. 그다음부터는 브랜치를 올리고 PR로 합쳐요.

```bash
git push origin main
git checkout -b feature/login-button
echo "로그인 버튼" >> login.md
git add login.md
git commit -m "feat: 로그인 버튼 추가"
git push origin feature/login-button
```

Pull Request(PR)는 내 브랜치를 main에 합쳐 달라는 요청이에요. GitHub 저장소 화면에서 `Compare & pull request`를 누르고, 제목을 확인한 뒤 `Create pull request`를 눌러요. 이어서 `Merge pull request`와 `Confirm merge`를 차례로 눌러요. `Compare & pull request`가 안 보이면 `Pull requests` 탭의 `New pull request`에서 내 브랜치를 고르고 `Create pull request`를 눌러요. 제목을 확인한 뒤 한 번 더 눌러요.

그다음 합친 쪽 브랜치인 main으로 가서 내 컴퓨터도 맞춰요.

```bash
git checkout main
git fetch origin
git log --oneline origin/main
git pull origin main
git branch -d feature/login-button
git checkout -b feature/login-error
```

`git log --oneline origin/main` 맨 위에 `Merge pull request`가 보이면 GitHub에서 잘 합쳐진 거예요. 안 보이면 `Confirm merge`까지 눌렀는지 봐요.

### 3. 충돌 종류별로 만들어 보기

슬라이드 22–27쪽의 충돌 세 가지를 직접 만들고 풀어요. `hello-git`은 그대로 두고 새 연습 폴더에서 해요. GitHub은 쓰지 않아요. 세 가지가 한 저장소에서 이어지니 위에서부터 차례로 쳐요.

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

`nothing to commit, working tree clean`이 나오면 세 가지를 모두 푼 거예요. 다음 강의는 다시 `~/hello-git`에서 해요. 시나리오 5와 6(28–32쪽)은 팀원이 GitHub에 먼저 올려야 생기는 충돌이라 여기서는 보기만 해요. 29쪽의 `git config --global pull.rebase false`만 지금 한 번 쳐 두고, 충돌은 [터미널과 Git 7강](../06-team-repo)에서 팀 레포로 만들고 풀어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git merge 이름` | 지금 브랜치로 합치기 |
| `git merge --abort` | 충돌 난 merge 취소 |
| `git status` | 충돌이 남은 파일 보기 |
| `git add 파일` | 이 파일의 충돌을 풀었다고 표시하기 |
| `git rm 파일` | 파일을 지우고 대기실에 올리기 |
| `git push origin 이름` | 브랜치를 GitHub에 올리기 |
| `git fetch origin` | GitHub의 새 커밋을 받아만 오기 |
| `git log --oneline origin/main` | GitHub 쪽 main 기록 보기 |
| `git pull origin main` | 받아서 지금 브랜치에 합치기 |
| `git branch -d 이름` | 합친 브랜치 지우기 |
| `git config --global pull.rebase false` | pull할 때 merge로 합치기 (처음 한 번) |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `CONFLICT (content)` | 같은 줄이나 바로 옆 줄을 양쪽에서 고쳤어요. 위의 "충돌 푸는 순서"대로 풀어요 |
| `CONFLICT (modify/delete)` | 한쪽은 파일을 지우고 한쪽은 고쳤어요. 지우려면 `git rm 파일`, 남기려면 `git add 파일`, 그다음 commit |
| `CONFLICT (add/add)` | 양쪽이 같은 이름의 새 파일을 만들었어요. 위의 "충돌 푸는 순서"대로 풀어요 |
| `fatal: Need to specify how to reconcile divergent branches.` | 내 main과 GitHub main이 갈라진 채 pull했어요. `git config --global pull.rebase false`를 한 번 치고 다시 `git pull origin main` |
| PR 화면의 `This branch has conflicts` | PR을 올린 사이 main이 같은 곳을 바꿨어요. 내 브랜치에서 `git pull origin main`, 충돌을 풀고 `git push origin 브랜치` |
| `is not fully merged` | 아직 합치지 않은 커밋이 있어요. `git checkout main`, `git merge 브랜치` 뒤에 지워요. PR로 합쳤으면 `git pull origin main`부터 해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`slides/`에는 한 장에 한 파일이 있고, 순서와 파트는 `slides/deck.json`이 정해요. 슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요. `tools/gen_branch.py`는 커밋 그래프 장면(start와 c, p로 시작하는 장)을, `tools/gen_pages.py`는 표지, 목차, 충돌 시나리오, PR, 정리 장을 만들어요. 명령은 이 폴더에서 쳐요. `python3 tools/gen_branch.py slides`와 `python3 tools/gen_pages.py slides`로 장을 만들고 `node ../tools/check.js slides shots`로 검사해요. HTML은 `node ../tools/build_player.js slides git-conflicts-slides.html`, PDF는 `node ../tools/export.js slides git-conflicts-slides.pdf`로 만들어요. 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요.

이 강의는 72장이던 [03-git-branch](../03-git-branch)에서 충돌부터 뒤쪽을 나눠 만들었어요. 그래프는 3강 덱의 마지막 모습에서 이어지고 해시, 이름, 색이 같아요. 강조는 [tools/HIGHLIGHT.md](../tools/HIGHLIGHT.md)의 기법을 써요. 라벨 글과 위치는 `gen_branch.py`의 `NOTE` 표에서 정해요. 충돌과 에러 메시지에는 빨간 펜 상자를 그려요. push가 거절되는 장 하나만 그 줄이 흔들리고, PR 충돌 장 하나만 경고 상자로 다가가요. 에러 장의 상자 위치(`gen_pages.py`의 `ERR_BOX`)는 만든 HTML에서 잰 값이라, 에러 문구를 고치면 다시 재요.

터미널 출력은 git 2.43에서 실제로 실행해 확인했어요. 해시는 날짜를 고정해서 만든 값이라 내 화면과 달라요. 충돌 시나리오 2~6은 시나리오마다 저장소를 따로 만들어 실행했어요. 시작하기 전에의 준비 명령과 실습 1~3은 새 홈 폴더에서 zsh와 bash로 처음부터 끝까지 다시 쳤고, 3강 실습을 끝낸 저장소에서도 같은 결과가 나왔어요(git 2.54, macOS, 2026-12-23). GitHub 자리에는 내 컴퓨터의 연습용 저장소를 썼어요. 17쪽 로그는 조금 달라요. git 2.54는 fetch할 때 `origin/HEAD`도 만들어서 `(origin/main, origin/HEAD)`로 나와요. 35쪽 메시지는 git 2.54의 모습이에요. 화면 폭 때문에 줄인 출력은 발표자 노트에 적어 두었어요.

Pull Request를 만들고 합치는 버튼 이름과 순서는 GitHub 문서 [Creating a pull request](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request), [Merging a pull request](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request), [Hello World](https://docs.github.com/en/get-started/using-github/hello-world)에서 확인했어요(2026-12-23). GitHub에 로그인해서 눌러 보지는 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 3강 · 브랜치 만들고 합치기](../03-git-branch) · [커리큘럼](../README.md) · [다음: 터미널과 Git 5강 · 변경 내용 비교하기 (diff) →](../04-git-diff)

<!-- /curriculum:nav -->
