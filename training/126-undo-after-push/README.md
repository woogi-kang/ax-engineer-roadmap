# 터미널과 Git 17강 · 푸시한 커밋 되돌리기

> 이미 push한 커밋이 잘못됐을 때 기록을 지우지 않고 되돌리는 커밋을 하나 더 올리는 방법(`git revert`)을 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/126-undo-after-push/undo-after-push-slides.html) · [PDF 받기](https://axroadmap.com/decks/126-undo-after-push/undo-after-push-slides.pdf) | [터미널과 Git 16강 · API 키와 환경 변수 관리](../125-secrets-sharing) | [터미널과 Git 18강 · 변경 이력 추적하기 (log, blame)](../127-history-search) |

<!-- /curriculum:top -->

2강에서 `git revert`를 한 번 쳐 봤고, 6강 케이스 8에서 push 전이면 `reset`으로 고친다고 배웠어요. 6강은 이미 push했다면 팀에 알리라고 하고 끝났어요. 이 챕터가 그다음 이야기예요. 2강, 6강, 7강, 8강을 마친 뒤에 봐요. 예제는 6강의 `~/practice/team-intro`(kim, lee, park)와 우리 카페 `cafe-app`이에요.

## 이런 분께 맞아요

- 잘못된 커밋을 이미 push했는데, 팀원이 벌써 pull해 갔어요.
- 합친 PR을 통째로 되돌려야 해요.
- `git reset`으로 지우고 다시 push하면 왜 안 되는지 궁금해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3–4 | push한 실수가 팀원 컴퓨터에도 퍼지는 장면, push 전과 뒤의 큰 그림 |
| 1. revert 한 번 | 5–9 | 커밋 찾기, 편집기와 `--no-edit`, revert 커밋이 남기는 기록, push와 pull |
| 2. 여러 커밋과 충돌 | 10–12 | 새것부터 되돌리기, revert 충돌, `--continue`와 `--abort` |
| 3. merge 커밋과 PR | 13–17 | `-m` 없이 멈추는 merge 커밋, 두 부모와 `-m 1`, GitHub의 Revert 버튼 |
| 4. reset과 비교 | 18–19 | reset 뒤 push 거절(non-fast-forward), `--force`가 지우는 팀원의 커밋 |
| 5. 실제 상황 | 20–22 | 되돌린 PR 다시 넣기(revert의 revert), 비밀 값을 push했을 때, push했는지 보기 |
| 정리 | 23–24 | push 전과 뒤 표, 막힐 때 표 |

## 핵심 개념

### push 전에는 고쳐 쓰고, push 뒤에는 하나 더 써요

| | push 전 (내 컴퓨터에만) | push 뒤 (GitHub과 팀원에게도) |
| --- | --- | --- |
| 혼자 쓰는 레포 | `git reset HEAD~1` 뒤 고쳐서 다시 커밋 (2강). 고친 내용은 파일에 남아요 | `git revert --no-edit 해시`, `git push origin main` |
| 팀 레포 | `git status`가 깨끗한지 보고 `git branch 이름` 뒤 `git reset --hard HEAD~1` (6강 케이스 8) | `git revert --no-edit 해시`, PR이면 `-m 1`이나 Revert 버튼 |

push한 커밋은 GitHub과 팀원 컴퓨터에도 있어요. reset으로 내 컴퓨터에서만 지우면 push가 거절되고, `--force`로 밀어 올리면 그사이 팀원이 올린 커밋까지 지워져요. revert는 실수한 커밋을 그대로 두고, 그 커밋이 한 일을 거꾸로 하는 새 커밋을 만들어요. 기록이 어긋나지 않아서 팀원은 평소처럼 pull만 하면 돼요.

> **주의** `git reset --hard`는 커밋하지 않은 변경까지 지워요. 고쳐서 다시 커밋할 때는 `--hard`를 붙이지 않아요. 팀 레포에서도 치기 전에 `git status`로 커밋하지 않은 변경이 없는지 봐요.

### revert 커밋이 남기는 기록

```text
5ba62c5 (HEAD -> main) Revert "chore: 안 쓰는 파일 정리"
1d726d0 (origin/main, origin/HEAD) chore: 안 쓰는 파일 정리
```

실수한 커밋은 그대로 있고, 그 위에 `Revert "..."` 커밋이 쌓여요. 메시지 본문의 `This reverts commit 1d726d0...` 줄이 어느 커밋을 되돌렸는지 알려 줘요.

### merge 커밋과 `-m 1`

PR을 Create a merge commit으로 합친 커밋은 부모가 둘이에요. `git log -1 해시`의 `Merge: 97cb7b9 5404e6d`에서 앞이 1번 부모(합치기 전 main), 뒤가 2번 부모(PR 이름표의 끝)예요. `git revert -m 1 해시`는 main 쪽에서 볼 때 그 합치기가 들여온 변경을 빼요. GitHub에서 합친 PR은 main이 늘 1번 부모라서 거의 언제나 `-m 1`이에요.

### 되돌린 PR을 다시 넣을 때

PR 이름표의 커밋은 이미 main 기록 안에 있어서 다시 merge해도 `Already up to date.`가 나오고 아무것도 안 바뀌어요. 되돌린 커밋을 한 번 더 revert하면 돌아와요. git 2.43은 이 커밋 메시지를 `Reapply "..."`로 적어요.

## 실습

6강에서 만든 `~/practice/team-intro`에서 해요. 되돌릴 커밋은 실습마다 직접 만들어요. 연습 커밋이 GitHub의 main에 올라가니, 팀원과 같이 쓰는 레포라면 미리 알려요. 팀원 레포를 건드리고 싶지 않으면 11강 실습 3번처럼 `undo-lab` 레포를 새로 만들고, 첫 줄의 `team-intro`를 `undo-lab`으로 바꿔서 해요.

해시는 사람마다 달라요. `해시`라고 적힌 자리에는 `git log --oneline`에서 본 내 화면의 값 7자리를 넣어요.

### 1. 실수한 커밋 하나 되돌리기

회의록 파일을 올린 뒤, 안 쓰는 파일인 줄 알고 지워서 push한 상황을 만들어요.

```bash
cd ~/practice/team-intro
git checkout main
git pull origin main
echo "- 월요일 10시에 만나요" > meeting.md
git add meeting.md
git commit -m "docs: 회의 시간 적기"
rm meeting.md
git add meeting.md
git commit -m "chore: 안 쓰는 파일 정리"
git push origin main
```

`chore: 안 쓰는 파일 정리` 커밋의 해시를 찾아 되돌려요.

```bash
git log --oneline
git show 해시
git revert --no-edit 해시
git log --oneline
ls
git push origin main
```

`git log --oneline` 맨 위에 `Revert "chore: 안 쓰는 파일 정리"`가 생기고, `ls`에 `meeting.md`가 돌아와요. `--no-edit`를 빼면 편집기(vim)가 열려요. 메시지를 그대로 두고 Esc, `:wq`, Enter로 저장하고 닫아요.

### 2. 커밋 두 개 되돌리기

같은 파일을 이어서 고친 커밋 두 개를 만들어요.

```bash
echo "# 공지" > notice.md
git add notice.md
git commit -m "feat: 공지 추가"
echo "- 장소는 3층 회의실이에요" >> notice.md
git add notice.md
git commit -m "docs: 공지에 장소 적기"
git push origin main
git log --oneline -2
```

위에 나온 해시가 새것(장소), 아래가 옛것(공지)이에요. 새것부터 적어요.

```bash
git revert --no-edit 새해시 옛해시
git log --oneline -4
git push origin main
```

`Revert` 커밋이 두 개 생기고 `notice.md`가 사라져요.

### 3. 충돌이 나는 되돌리기

같은 줄을 세 번 고쳐요.

```bash
echo "# 깃벗" > team.md
git add team.md
git commit -m "docs: 팀 이름 정하기"
echo "# 깃벗 팀" > team.md
git add team.md
git commit -m "docs: 팀 이름에 팀 붙이기"
echo "# 깃벗 팀 (3명)" > team.md
git add team.md
git commit -m "docs: 팀 이름 뒤에 인원 적기"
git push origin main
git log --oneline -3
```

가운데 커밋 `docs: 팀 이름에 팀 붙이기`를 되돌려요. 뒤 커밋이 같은 줄을 또 고쳤으니 충돌이 나요.

```bash
git revert --no-edit 해시
git status
```

`CONFLICT (content): Merge conflict in team.md`가 나오고, `git status`에 `You are currently reverting commit`이 보여요. 그만두는 연습부터 해요.

```bash
git revert --abort
git status
git revert --no-edit 해시
```

`--abort`를 치면 되돌리기 전으로 돌아가요. 다시 충돌이 나면 VS Code로 `team.md`를 열어 충돌 표시를 지우고 `# 깃벗 (3명)` 한 줄만 남겨 저장해요. 그다음 끝까지 마쳐요.

```bash
git add team.md
git revert --continue
git push origin main
```

`git revert --continue`를 치면 편집기가 열려요. 그대로 저장하고 닫아요.

### 4. PR로 합친 merge 커밋 되돌리기

PR을 Create a merge commit으로 합친 것과 같은 모양을 터미널에서 만들어요. `--no-ff`는 8강에서 본 옵션이에요.

```bash
git checkout -b feature/menu-board
echo "# 메뉴판" > menu-board.md
git add menu-board.md
git commit -m "feat: 메뉴판 추가"
git checkout main
git merge --no-ff --no-edit feature/menu-board
git push origin main
git log --oneline -3
```

맨 위 `Merge branch 'feature/menu-board'`의 해시로 해 봐요.

```bash
git log -1 해시
git revert --no-edit 해시
```

`git log -1`에는 부모 해시 두 개가 적힌 `Merge:` 줄이 있어요. `-m` 없이 되돌리면 `is a merge but no -m option was given.`으로 멈춰요. 1번 부모인 main을 기준으로 되돌려요.

```bash
git revert -m 1 --no-edit 해시
ls
git push origin main
```

`ls`에서 `menu-board.md`가 사라져요. 나중에 메뉴판을 다시 넣기로 했다면, 다시 merge해도 들어오지 않아요. 되돌린 커밋을 한 번 더 되돌려요.

```bash
git merge feature/menu-board
git log --oneline -1
git revert --no-edit 되돌린커밋해시
ls
git push origin main
```

`git merge`는 `Already up to date.`라고만 답하고, 되돌린 커밋을 revert하면 `menu-board.md`가 돌아와요.

GitHub에서는 합쳐진 PR 화면 아래쪽 **Revert** 버튼을 눌러요. 되돌리는 새 PR이 만들어지고, 그 PR을 합쳐야 main이 바뀌어요. 쓰기 권한(write)이 있어야 버튼이 보여요.

### 5. push했는지 확인하기

```bash
echo "- 화요일은 쉬어요" >> meeting.md
git add meeting.md
git commit -m "docs: 쉬는 날 적기"
git fetch origin
git log --oneline -3
```

`origin/main` 표시보다 위에 있는 커밋은 아직 내 컴퓨터에만 있어요. push 전이니 `git reset HEAD~1`로 커밋만 취소해도 돼요.

```bash
git reset HEAD~1
git status
```

`meeting.md`가 `modified`로 보여요. 커밋만 사라지고 적은 줄은 남았어요. 실습을 마쳤으면 `git restore meeting.md`로 치워요(7강).

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git revert 해시` | 그 커밋을 거꾸로 하는 새 커밋을 만들어요 (편집기가 열려요) |
| `git revert --no-edit 해시` | 메시지를 그대로 쓰고 편집기 없이 만들어요 |
| `git revert --no-edit 새해시 옛해시` | 여러 커밋을 적은 순서대로 하나씩 되돌려요 |
| `git revert --continue` | 충돌을 고치고 add한 뒤 되돌리기를 마저 끝내요 |
| `git revert --abort` | 되돌리기 전 상태로 돌아가요 |
| `git revert -m 1 해시` | merge 커밋을 1번 부모(main) 기준으로 되돌려요 |
| `git log -1 해시` | 커밋 한 개의 전체 메시지와 `Merge:` 부모를 봐요 |
| `git fetch origin` | GitHub의 최신 위치(`origin/main`)만 받아 와요 |

## 문제 해결

| 보이는 것 | 까닭 | 이렇게 해요 |
| --- | --- | --- |
| `error: commit 4eb1e87... is a merge but no -m option was given.` | merge 커밋이에요 | `git revert -m 1 --no-edit 해시` |
| `CONFLICT (content): Merge conflict in README.md` | 되돌릴 줄을 뒤 커밋이 또 고쳤어요 | 충돌 표시를 고치고 `git add`, `git revert --continue`. 그만두려면 `git revert --abort` |
| `error: Your local changes to the following files would be overwritten by merge:`<br>`fatal: revert failed` | 되돌릴 파일을 고치던 중이에요. 아직 아무것도 안 바뀌었어요 | 고치던 것을 커밋하거나 `git stash`(7강)로 치운 뒤 다시 revert해요 |
| `! [rejected]        main -> main (non-fast-forward)` | push한 커밋을 reset으로 지웠어요 | `git pull origin main`으로 다시 받은 뒤 revert해요. `--force`는 쓰지 않아요 |
| `Already up to date.` | 되돌린 PR 이름표를 다시 merge했어요 | 되돌린 커밋을 `git revert --no-edit 해시`로 한 번 더 되돌려요 |
| 편집기가 열리고 터미널이 멈춰요 | 커밋 메시지 화면이에요 | Esc, `:wq`, Enter. VS Code가 편집기면 탭을 닫아요 |
| revert했는데 비밀 값이 GitHub 기록에 보여요 | revert는 기록을 지우지 않아요 | 키를 새로 발급받아 옛 키를 못 쓰게 해요. 16강 "API 키와 환경 변수 관리"를 봐요 |
| 비밀 값을 넣은 커밋을 revert했더니 내 `.env`가 없어졌어요 | 파일을 넣은 커밋을 되돌려서 내 폴더에서도 빠졌어요 | `.gitignore`에 `.env`를 적은 뒤 파일을 새로 만들고 새 키를 넣어요. 다음에는 `git rm --cached .env`로 빼요. 내 파일은 남아요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```text
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (터미널, 커밋 점 그림, 다시 그린 GitHub PR 화면)
  demo.sh          슬라이드에 넣은 git 출력을 임시 폴더에서 실제로 실행
  demo-output.txt  demo.sh가 남긴 출력 (gen.py가 이 파일을 읽어요)
undo-after-push-slides.html  배포용 HTML
undo-after-push-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널이나 커밋 점 그림) 하나를 크게 두고, 설명은 카드 대신 지시선과 밑줄로 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골라요. 터미널 장은 줄 스포트라이트와 실행 막대로 한 줄씩 읽고, 같은 해시는 같은 색이 들어와요. 큰 그림 장은 되돌리는 커밋이 kim, GitHub, lee 순서로 움직이고, 충돌 장은 충돌 표시가 고친 한 줄로 모여요. lee의 파일이 사라지는 장면에서만 터미널이 흔들려요. 글자가 한 자씩 찍히는 효과는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh               # tools/demo-output.txt를 다시 만들어요
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides undo-after-push-slides.html
node ../tools/export.js slides undo-after-push-slides.pdf
```

- 터미널 출력은 git 2.43.0에서 실제로 실행했어요. `mktemp -d` 임시 폴더에 bare 원격 하나와 사람마다 클론을 하나씩 두고, `insteadOf`로 주소를 `https://github.com/kim/team-intro.git`처럼 보이게 했어요. 해시가 늘 같게 커밋 시각을 고정했고, 그 때문에 커밋 결과 아래에 생기는 ` Date:` 줄은 옮기지 않았어요.
- 스크립트에는 터미널이 없어서 `git revert`가 편집기를 열지 않아요. 편집기 장면과 `--continue`는 `--edit`를 붙여 실행하고, git이 편집기에 넘긴 파일을 그대로 옮겼어요. vim 창 모양은 다시 그린 것이에요.
- `ls` 출력은 터미널 창에서 보이는 모양대로 가로로 옮겼어요.
- PR #3, #4의 merge 커밋은 GitHub의 Create a merge commit과 같은 모양이 되게 `git merge --no-ff`로 만들었어요. Revert 버튼이 하는 일은 이름표 `revert-3-feature/menu`를 만들어 `git revert -m 1`을 하고 PR로 합치는 순서로 따라 했어요.
- GitHub PR 화면은 공식 문서를 보고 다시 그린 화면이에요. 문서에 적힌 것은 합쳐진 PR 아래쪽의 Revert 버튼, 새 PR이 만들어진다는 것, 쓰기 권한이 필요하다는 것, 충돌이 나면 커밋을 하나씩 되돌려야 할 수 있다는 것이에요. 새 PR의 이름표 이름 `revert-3-feature/menu`, 제목 `Revert "feat: 메뉴판 추가"`, 본문 `Reverts kim/team-intro#3`은 문서에 없어서 실제 화면과 다를 수 있어요.
- `git revert`를 되돌린 커밋의 `Reapply "..."` 메시지는 git 2.43 기준이에요. 그보다 오래된 git은 `Revert "Revert "...""`로 적어요.
- 확인한 문서(2026-12): [Reverting a pull request](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/reverting-a-pull-request) (GitHub Docs), [git-revert](https://git-scm.com/docs/git-revert) (git 2.54.0에서 마지막으로 바뀐 판). `-m`은 1부터 세는 부모 번호이고, merge 커밋을 되돌리면 나중 merge는 그 merge의 조상이 아닌 커밋의 변경만 들여온다는 설명이 여기에 있어요. 터미널에서 치면 편집기가 열리는 것이 기본이라는 것도 같은 문서에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 16강 · API 키와 환경 변수 관리](../125-secrets-sharing) · [커리큘럼](../README.md) · [다음: 터미널과 Git 18강 · 변경 이력 추적하기 (log, blame) →](../127-history-search)

<!-- /curriculum:nav -->
