# 터미널과 Git 5강 · 커밋 기록 한눈에 보기

> VS Code 확장 Git Graph를 설치해서 터미널로 만든 커밋과 브랜치를 그림으로 봐요. 명령은 지금처럼 터미널에서 치고, 친 결과를 Git Graph로 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/05-git-graph/git-graph-slides.html) · [PDF 받기](https://axroadmap.com/decks/05-git-graph/git-graph-slides.pdf) | [터미널과 Git 4강 · 변경 내용 비교하기 (diff)](../04-git-diff) | [터미널과 Git 6강 · 함께 작업하고 충돌 해결하기](../06-team-repo) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- VS Code에 Git Graph 확장을 설치하고 저장소를 열어요.
- 점(커밋), 이름표(브랜치), HEAD, origin/main을 화면에서 찾아요.
- commit, push, fetch, pull, checkout, merge를 친 뒤 그림이 어떻게 바뀌는지 말해요.
- 커밋 줄을 눌러 그 커밋에서 바뀐 파일을 봐요.

## 시작하기 전에

VS Code가 필요해요. 아직 없으면 [실습 1](#1-vs-code와-git-graph-설치하고-열기)에서 같이 설치해요.

연습 저장소는 4강까지 쓴 `hello-git`을 이어서 써요. 먼저 상태를 봐요.

```bash
cd ~/hello-git
git status
git branch
git log --oneline
```

아래 세 가지가 맞으면 바로 시작해요.

| 확인할 것 | 다르면 |
| --- | --- |
| `On branch main`과 `nothing to commit, working tree clean`이 나와요 | `git checkout main`으로 가고, 고친 파일은 add, commit 해요 |
| 브랜치 목록에 `* main`만 있어요 | `git branch -d 이름`으로 지워요. `not fully merged`가 나오면 `git merge 이름`으로 합친 뒤 지워요 |
| 기록 첫 줄에 `main`과 `origin/main`이 같이 있어요 | `git push origin main`을 쳐요 |

폴더가 없거나 상태가 많이 다르면 새 저장소로 시작해요. GitHub에 `hello-git-5`라는 빈 저장소를 만들고 아래 명령을 쳐요. 그다음부터 나오는 `hello-git`은 `hello-git-5`로 바꿔 읽어요.

```bash
cd ~
mkdir hello-git-5 && cd hello-git-5
git init
echo "# hello-git" > README.md
printf "# 로그인\n아이디\n비밀번호\n" > login.md
git add README.md login.md
git commit -m "feat: 로그인 화면 추가"
git remote add origin https://github.com/kim/hello-git-5.git
git push origin main
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–4 | `git log --oneline`으로는 안 보이는 갈래, Git Graph가 어디서 기록을 읽는지 |
| 1. 설치하고 열기 | 5–6 | 확장 탭에서 설치, 여는 법 세 가지 |
| 2. 화면 읽기 | 7–10 | 표의 칸, 위가 최신, 굵은 이름표와 빈 점, origin/main |
| 3. 명령 치고 확인하기 | 11–21 | 고치기, commit, push, fetch, pull, checkout -b, 브랜치 커밋, 갈라지기, merge, 커밋 상세 |
| 4. 막힐 때와 실제 상황 | 22–26 | 메뉴 대신 터미널, 안 열리거나 안 바뀔 때, 그림 보고 push와 pull 고르기, 다 쓴 브랜치 지우기, 정리 |

## 핵심 개념

### 화면 읽기

| 보이는 것 | 뜻 |
| --- | --- |
| 점 하나 | 커밋 하나. 맨 위가 가장 최근이에요 |
| 굵은 글씨에 색 테두리인 이름표 | 지금 있는 브랜치. 터미널의 `HEAD ->`와 같아요 |
| 속이 빈 점 | HEAD가 가리키는 커밋 |
| `main` 이름표 옆의 기울어진 `origin` | `main`과 `origin/main`이 같은 커밋 |
| `origin/main` 이름표가 따로 있음 | GitHub과 차이가 있어요. 한 줄로 이어져 있으면 위에 있는 쪽이 앞서요 |
| `origin/HEAD` 이름표 | GitHub 저장소의 기본 브랜치 표시예요. `origin/main`과 같은 자리에 붙고, git 버전에 따라 안 보이기도 해요. 수업에서는 따로 볼 일이 없어요 |
| 맨 위 회색 빈 점 `Uncommitted Changes (1)` | 아직 커밋하지 않은 파일 1개 |
| 오른쪽 커밋 번호 | 8자리. 터미널의 7자리와 앞부분이 같아요 |

Git Graph는 내 컴퓨터에 있는 기록만 읽어서 그려요. 팀원이 GitHub에 올린 커밋은 `git fetch origin`을 쳐야 나타나요.

3강 슬라이드는 시간이 왼쪽에서 오른쪽으로 흘러요. Git Graph는 아래에서 위로 쌓여요.

### 그림을 보고 명령 고르기

| 그림 | 칠 명령 |
| --- | --- |
| 한 줄로 이어져 있고 `main`이 `origin/main`보다 위 | `git push origin main` |
| 한 줄로 이어져 있고 `origin/main`이 `main`보다 위 | `git pull origin main` |
| `main`과 `origin/main`이 두 줄로 갈라져 있음 | `git pull origin main`으로 합친 뒤 `git push origin main` |
| `main \| origin`으로 붙어 있음 | 할 일 없음 |

두 줄로 갈라졌다는 건 나도 커밋했고 팀원도 커밋했다는 뜻이에요. Git Graph는 날짜순으로 쌓기 때문에 내가 나중에 커밋했으면 `main`이 맨 위에 있어요. 그래도 GitHub에는 내가 모르는 커밋이 있어서 바로 push하면 거절돼요.

pull이 `fatal: Need to specify how to reconcile divergent branches.`로 멈추면 `git config --global pull.rebase false`를 한 번 치고 다시 pull해요.

### 명령은 터미널에 쳐요

Git Graph에서 커밋이나 이름표를 오른쪽 클릭하면 checkout, merge, reset 같은 메뉴가 나와요. 수업에서는 메뉴를 쓰지 않아요. 명령은 터미널에 치고 Git Graph로는 결과만 확인해요. 터미널에 남아야 오류가 났을 때 읽고 고칠 수 있어요. Fetch 버튼 대신 `git fetch origin`을 쳐요.

## 실습

### 1. VS Code와 Git Graph 설치하고 열기

VS Code가 이미 있으면 4번부터 해요.

1. [code.visualstudio.com](https://code.visualstudio.com)에서 내 운영체제에 맞는 설치 파일을 받아요.
2. Mac은 받은 `.dmg` 파일을 열고 `Visual Studio Code`를 Applications(응용 프로그램) 폴더로 끌어다 놓아요. Windows는 받은 `.exe` 파일을 실행하고 안내대로 넘겨요.
3. VS Code를 열어요. 메뉴가 영어로 나와도 괜찮아요. 아래에 한국어 화면의 이름을 괄호로 같이 적었어요.
4. 왼쪽 막대에서 확장 아이콘을 눌러요. Windows는 `Ctrl+Shift+X`, Mac은 `Cmd+Shift+X`예요.
5. 검색창에 `git graph`를 쳐요.
6. 만든 사람이 mhutchie인 Git Graph에서 Install(설치)을 눌러요.
7. File > Open Folder(파일 > 폴더 열기)로 `hello-git` 폴더를 열어요. `Restricted Mode`(제한 모드)라는 안내나 폴더를 믿느냐는 창이 나오면 Trust(신뢰)를 골라요. 내가 만든 폴더라 괜찮아요. 제한 모드에서는 Git Graph가 꺼져 있어요.
8. 아래 상태 표시줄의 Git Graph를 눌러요. 소스 제어 탭 위의 그래프 아이콘이나 명령 팔레트의 `Git Graph: View Git Graph (git log)`로도 열려요.

터미널 창은 VS Code 옆에 같이 띄워 둬요. 명령은 터미널에 치고 결과는 Git Graph로 봐요.

마크다운 파일이 꾸며진 모습도 여기서 볼 수 있어요. 왼쪽 파일 목록에서 `README.md`를 열고 Windows는 `Ctrl+Shift+V`, Mac은 `Cmd+Shift+V`를 눌러요.

### 2. main에서 커밋하고 push하기

터미널에서 한 줄씩 치고, 줄마다 Git Graph가 어떻게 바뀌는지 봐요.

```bash
echo "로그인 버튼" >> login.md
git status
git add login.md
git commit -m "feat: 로그인 버튼 추가"
git push origin main
```

| 명령 | Git Graph에서 볼 것 |
| --- | --- |
| `git status` | 맨 위에 `Uncommitted Changes (1)`이 있어요 |
| `git commit` | `main`이 `origin/main`보다 위로 가요 |
| `git push origin main` | `main` 이름표 옆에 `origin`이 붙어요 |

### 3. GitHub에만 있는 커밋 받아 오기

팀원이 GitHub에 커밋을 올린 상황을 혼자 만들어 봐요. GitHub 웹에서 파일을 고치면 내 컴퓨터에는 없는 커밋이 생겨요.

1. 브라우저에서 GitHub의 `hello-git` 저장소를 열고 `README.md`를 눌러요.
2. 파일 오른쪽 위의 연필 아이콘을 눌러요.
3. 맨 아래에 `GitHub 웹에서 고쳤어요`를 한 줄 더해요.
4. Commit changes...를 눌러요. 커밋 메시지 칸에 `docs: README에 한 줄 추가`를 적고 `main` 브랜치에 바로 커밋해요.

Git Graph는 아직 그대로예요. 이제 터미널에서 받아 와요.

```bash
git fetch origin
git status
git pull origin main
```

`git status`에는 이렇게 나와요.

```
On branch main
nothing to commit, working tree clean
```

`git status`는 GitHub이 앞섰다고 알려 주지 않아요. Git Graph에서는 바로 보여요.

| 명령 | Git Graph에서 볼 것 |
| --- | --- |
| `git fetch origin` | 새 커밋이 맨 위에 생기고 `origin/main`이 `main`보다 위로 가요 |
| `git pull origin main` | `main`이 `origin/main`까지 따라 올라가요 |

### 4. 길이 갈라졌다가 만나는 모습 보기

```bash
git checkout -b feature/login
echo "비밀번호 찾기" >> login.md
git add login.md
git commit -m "feat: 비밀번호 찾기 추가"
git checkout main
echo "실행 방법은 준비 중이에요" >> README.md
git add README.md
git commit -m "docs: README에 실행 방법 추가"
git merge feature/login
git push origin main
git branch -d feature/login
```

| 명령 | Git Graph에서 볼 것 |
| --- | --- |
| `git checkout -b feature/login` | 같은 점에 `feature/login` 이름표가 더 붙어요 |
| 첫 번째 `git commit` | `feature/login`만 위로 가요 |
| 두 번째 `git commit` | 길이 둘로 갈라져요 |
| `git merge feature/login` | 두 선이 merge 커밋에서 만나요 |
| `git branch -d feature/login` | 이름표만 사라지고 점과 선은 남아요 |

`git merge`에서 vim이 열리면 Esc를 누른 뒤 `:wq`와 Enter를 쳐요.

### 5. 커밋 하나 들여다보기

Git Graph에서 `docs: README에 실행 방법 추가` 줄을 한 번 눌러요. 아래에 상세 정보와 바뀐 파일이 펼쳐지고, 파일 이름 옆에 `(+1|-0)`이 나와요. 한 줄 넣고 지운 줄은 없다는 뜻이에요. 파일 이름을 누르면 4강에서 본 diff 화면이 열려요.

같은 커밋을 터미널에서도 봐요. `HEAD~1`은 지금 커밋(merge 커밋)의 바로 앞 커밋이에요.

```bash
git show HEAD~1
```

```
commit aac99740d3c5f338a119c6259bc774675f231fdd
Author: 홍길동 <gildong@example.com>
Date:   Wed Dec 23 00:44:59 2026 +0900

    docs: README에 실행 방법 추가

diff --git a/README.md b/README.md
index 5c9c0fb..245bc33 100644
--- a/README.md
+++ b/README.md
@@ -1,3 +1,4 @@
 # hello-git
 로그인 방법은 login.md를 봐요
 GitHub 웹에서 고쳤어요
+실행 방법은 준비 중이에요
```

`+`로 시작하는 줄이 한 개, `-`로 시작하는 줄이 없어요. Git Graph의 `(+1|-0)`과 같아요. `+++`와 `---`로 시작하는 줄은 파일 이름이라 세지 않아요.

## 명령어 요약

| 명령 | Git Graph에서 달라지는 것 |
| --- | --- |
| `git commit` | 지금 브랜치 위에 점이 하나 생겨요 |
| `git push origin main` | `origin/main`이 `main` 자리로 와요 |
| `git fetch origin` | GitHub에만 있던 커밋이 생기고 `origin/main`이 옮겨 가요 |
| `git pull origin main` | `main`이 `origin/main`까지 따라가요 |
| `git checkout -b 브랜치` | 같은 점에 이름표가 하나 더 붙어요 |
| `git checkout 브랜치` | 굵은 이름표와 속이 빈 점이 옮겨 가요 |
| `git merge 브랜치` | 갈라진 두 선이 새 점에서 만나요 |
| `git branch -d 브랜치` | 이름표만 사라져요 |
| `git show 해시` | 그림은 그대로예요. 커밋 줄을 눌렀을 때와 같은 내용이 터미널에 나와요 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `No Git repositories were found`가 나와요 | 저장소가 아닌 폴더를 열었어요. File > Open Folder로 `git init`을 한 `hello-git` 폴더를 열어요 |
| 상태 표시줄에 Git Graph가 안 보여요 | 확장이 설치됐는지 확장 탭에서 봐요. 위쪽에 `Restricted Mode` 안내가 있으면 폴더를 신뢰하도록 바꿔요. 명령 팔레트에서 `git graph`를 쳐서 열어도 돼요 |
| 팀원이 올린 커밋이 안 보여요 | Git Graph는 내 컴퓨터에 받아 둔 기록만 보여 줘요. `git fetch origin`을 쳐요 |
| 명령을 쳤는데 그림이 그대로예요 | 보통 저절로 바뀌어요. 안 바뀌면 Git Graph 탭 오른쪽 위 새로고침 아이콘을 눌러요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (VS Code와 Git Graph 화면을 HTML과 SVG로 그림)
  measure.js       장을 그려 보고 id가 있는 요소의 위치를 rects.json에 저장 (동그라미, 연결선 자리)
  rects.json       measure.js가 만든 위치 (gen.py가 읽어요)
  demo.sh          실습을 새 저장소에서 다시 실행해 실제 출력 확인
git-graph-slides.html  배포용 HTML
git-graph-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/graph-demo
python3 tools/gen.py slides
node tools/measure.js slides
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides git-graph-slides.html
node ../tools/export.js slides git-graph-slides.pdf
```

터미널 출력과 해시는 `tools/demo.sh`로 git 2.43에서 실제로 실행해 옮겼어요. 날짜를 고정해서 해시가 매번 같게 나와요. GitHub 자리는 내 컴퓨터의 빈 저장소로 대신하고 주소만 `https://github.com/kim/hello-git.git`으로 보이게 했어요. Git Graph 화면은 확장 소스(mhutchie/vscode-git-graph)의 기본 설정을 따라 그렸어요. 이름표 모양, 선 색(#0085D9, #D9008F), HEAD 빈 점, 8자리 커밋 번호가 그 예예요. status의 안내 문구처럼 화면 폭 때문에 뺀 줄은 발표자 노트에 적어 두었어요.

장 배치는 Stageshow 스킬(github.com/benjitaylor/skills)의 원칙을 따랐어요. 장마다 Git Graph 창 하나를 주인공으로 크게 두고 아래로 잘리게 했어요. 터미널은 창 오른쪽 가장자리에 걸친 작은 창으로 두고, 설명은 카드 대신 제목 한 줄과 그림 위 연결선으로 붙였어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 4강 · 변경 내용 비교하기 (diff)](../04-git-diff) · [커리큘럼](../README.md) · [다음: 터미널과 Git 6강 · 함께 작업하고 충돌 해결하기 →](../06-team-repo)

<!-- /curriculum:nav -->
