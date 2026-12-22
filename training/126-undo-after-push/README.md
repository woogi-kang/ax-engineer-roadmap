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

`~/practice/team-intro`에서 해요. 팀원과 같이 하기 어렵다면 GitHub에 연습용 레포를 하나 만들어 혼자 해도 돼요.

### 1. 실수한 커밋 하나 되돌리기

```bash
git log --oneline                 # 되돌릴 커밋의 해시를 찾아요
git show 1d726d0                  # 무엇을 바꿨는지 확인해요
git revert --no-edit 1d726d0      # 되돌리는 커밋을 만들어요
git log --oneline                 # Revert "..." 커밋이 맨 위에 생겨요
git push origin main
```

`--no-edit`를 빼면 편집기(vim)가 열려요. 메시지를 그대로 두고 Esc, `:wq`, Enter로 저장하고 닫아요.

### 2. 여러 커밋과 충돌

```bash
git revert --no-edit 32e9d32 e062c30   # 새것부터 차례로 적어요
git revert --no-edit 4aab595           # 뒤 커밋이 같은 줄을 고쳤다면 CONFLICT
git status                             # You are currently reverting commit 4aab595.
# README.md의 충돌 표시를 고치고 저장
git add README.md
git revert --continue                  # 편집기가 열리면 저장하고 닫아요
git revert --abort                     # 고치기 전에 그만두고 싶을 때
```

### 3. PR로 합친 merge 커밋 되돌리기

```bash
git log -1 4eb1e87                     # Merge: 줄에 부모 해시 두 개
git revert -m 1 --no-edit 4eb1e87      # 1번 부모(main) 기준으로 되돌리기
git push origin main
git revert --no-edit 30f8e40           # 나중에 다시 넣을 때: 되돌린 커밋을 revert
```

GitHub에서는 합쳐진 PR 화면 아래쪽 **Revert** 버튼을 눌러요. 되돌리는 새 PR이 만들어지고, 그 PR을 합쳐야 main이 바뀌어요. 쓰기 권한(write)이 있어야 버튼이 보여요.

### 4. push했는지 확인하기

```bash
git fetch origin
git log --oneline     # origin/main 표시보다 위는 아직 내 컴퓨터에만 있어요
```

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
| `! [rejected]        main -> main (non-fast-forward)` | push한 커밋을 reset으로 지웠어요 | `git pull origin main`으로 다시 받은 뒤 revert해요. `--force`는 쓰지 않아요 |
| `Already up to date.` | 되돌린 PR 이름표를 다시 merge했어요 | 되돌린 커밋을 `git revert --no-edit 해시`로 한 번 더 되돌려요 |
| 편집기가 열리고 터미널이 멈춰요 | 커밋 메시지 화면이에요 | Esc, `:wq`, Enter. VS Code가 편집기면 탭을 닫아요 |
| revert했는데 비밀 값이 GitHub 기록에 보여요 | revert는 기록을 지우지 않아요 | 키를 새로 발급받아 옛 키를 못 쓰게 해요. 16강 "API 키와 환경 변수 관리"를 봐요 |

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
