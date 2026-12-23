# 터미널과 Git 18강 · 변경 이력 추적하기 (log, blame)

> 팀 레포에서 "이 줄은 언제, 누가, 왜 바꿨지?"가 궁금할 때 `git log`, `git blame`, `git show`로 커밋을 찾고 PR까지 따라가요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/127-history-search/history-search-slides.html) · [PDF 받기](https://axroadmap.com/decks/127-history-search/history-search-slides.pdf) | [터미널과 Git 18강 · 푸시한 커밋 되돌리기](../126-undo-after-push) | [터미널과 Git 20강 · Windows·Mac 혼합 팀 설정](../128-mixed-os-team) |

<!-- /curriculum:top -->

2강(log), 4강(diff), 5강(그래프), 6강(팀 레포)을 마친 뒤에 봐요. 실습 4번은 13강에서 합친 PR을 따라가요. 예제는 kim, lee, park 세 사람이 같이 고치는 우리 카페 레포 `cafe-app`이고, 메뉴 파일 `menu.json`의 아메리카노 가격이 4500원에서 4300원으로 바뀐 사정을 따라가요.

## 이런 분께 맞아요

- 팀원이 "이거 언제 바뀌었어요?"라고 물으면 `git log --oneline`을 위에서부터 한 줄씩 열어 봐요.
- 커밋 제목만 보고 찾다가 엉뚱한 커밋을 열어요.
- GitHub에서 파일을 열었는데 누가 어느 줄을 고쳤는지 보는 법을 몰라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 4300원이 언제부터였는지 묻는 장면, 파일 → 줄 → 커밋 → PR로 좁혀 가는 큰 그림 |
| 1. 파일의 기록 | 4–6 | `git log --oneline -- 파일`, `-p`로 바뀐 줄까지 보기와 pager의 `q`, `-S "글자"` |
| 2. 한 줄의 마지막 손 | 7–9 | `git blame` 읽기, `-L 2,2`로 줄 범위, 들여쓰기 커밋을 건너뛰는 `-w` |
| 3. 커밋에서 PR까지 | 10–13 | `git show`로 메시지 본문 읽기, Merge 줄에서 PR 번호 찾기, 그 PR에 든 커밋인지 확인하기, GitHub의 History와 Blame |
| 4. 함정과 실제 상황 | 14–16 | 파일 이름 오타와 `--`, 손님 질문에 답하기, 지운 줄 찾기 |
| 정리 | 17 | 질문 → 명령 표 |

## 핵심 개념

### 질문을 좁혀 가는 순서

| 질문 | 볼 단위 | 명령 |
| --- | --- | --- |
| 이 파일을 바꾼 커밋은? | 파일 | `git log --oneline -- 파일` |
| 이 줄을 마지막에 바꾼 커밋은? | 줄 | `git blame -L 줄,줄 파일` |
| 왜 바꿨지? | 커밋 | `git show 해시` |
| 어디서 이야기했지? | PR | Merge 줄이나 제목 끝의 `(#번호)`, GitHub 검색 |

2강에서 배운 `git log --oneline`은 레포 전체 기록이에요. 뒤에 `-- 파일`을 붙이면 그 파일을 바꾼 커밋만 남아요. 빼기 두 개(`--`)는 "여기부터는 파일 이름"이라는 표시예요.

### `git log -S`와 `git blame`의 차이

- `git blame`은 지금 파일에 **남아 있는 줄**마다 마지막으로 바꾼 커밋을 붙여요. 지운 줄은 나오지 않아요.
- `git log -S "글자"`는 그 글자가 **생기거나 사라진** 커밋을 찾아요. 지운 줄을 찾을 때는 이쪽을 써요.
- 들여쓰기만 바꾼 커밋은 `-S`에 걸리지 않지만(찾는 글자가 나온 횟수가 그대로예요) `blame`에서는 그 줄을 가져가요. 그럴 땐 `git blame -w`로 공백 변화를 건너뛰어요.

### 해시 자리 수

`git log --oneline`은 7자리, `git blame`과 5강의 Git Graph는 8자리로 보여 줘요. 앞부분이 같으면 같은 커밋이고, `git show`에는 어느 쪽을 넣어도 돼요.

### 커밋에서 PR로

GitHub의 Merge pull request 버튼으로 합치면 기록에 `Merge pull request #15 from kim/feature/park-sale` 줄이 생겨요. `#15`가 PR 번호이고, 줄 끝은 합친 이름표예요. 찾은 커밋보다 위에 있는 Merge 줄 가운데 그 작업의 이름표가 적힌 줄을 골라요. 바로 위 줄이 늘 그 커밋의 PR은 아니에요. 다른 PR이 먼저 합쳐졌을 수도 있고, PR 없이 main에 바로 올린 커밋일 수도 있어요.

맞게 골랐는지는 그 PR이 들여온 커밋만 뽑아서 확인해요. 슬라이드의 `cafe-app`에서는 이렇게 쳐요.

```bash
git log --oneline 8fbc9d7^1..8fbc9d7
```

```
8fbc9d7 Merge pull request #15 from kim/feature/park-sale
dbe17f0 feat: 겨울 할인 아메리카노 4300원
```

`8fbc9d7^1`은 17강에서 본 1번 부모, 곧 합치기 전의 main이에요. 그다음부터 합친 커밋까지 새로 들어온 것만 나와요. `dbe17f0`이 있으니 #15가 맞아요. 전체 기록에서 #15 줄 아래에 있던 `79e8147`은 여기에 없어요. PR 없이 main에 바로 올린 커밋이에요.

Squash and merge(8강)로 합친 레포에는 Merge 줄이 없어요. `feat: 겨울 할인 아메리카노 4300원 (#15)`처럼 커밋 제목 끝의 `(#번호)`가 PR 번호예요. 둘 다 안 보이면 GitHub 레포의 Pull requests 검색칸에 커밋 해시를 7자리 이상 넣거나, 터미널에서 `gh pr list --search 해시 --state merged`를 쳐요.

GitHub에서 파일을 열면 위쪽의 History가 `git log -- 파일`, 파일 칸 위의 Blame이 `git blame 파일`과 같은 기록을 보여 줘요.

## 실습

6강에서 만든 팀 레포 `~/practice/team-intro`에서 해요. 13강에서 README.md에 모임 규칙을 넣은 PR을 따라가요. 레포마다 커밋이 달라서 해시와 이름은 내 화면에 나온 값으로 바꿔 쳐요.

### 1. 파일 하나의 기록

```bash
cd ~/practice/team-intro
git log --oneline
git log --oneline -- README.md
git log -p -- README.md
```

첫 번째는 레포 전체 기록이고, 두 번째는 README.md를 바꾼 커밋만 남아요. `-p`를 붙이면 바뀐 줄까지 나와요. 맨 아래에 `:`이 보이면 Space로 다음 쪽을 보고 `q`로 나가요.

### 2. 글자로 찾기

```bash
git log -S "모임 규칙" --oneline
```

`docs: 모임 규칙 추가` 커밋이 나와요. 13강을 안 했다면 README.md에 있는 다른 낱말로 바꿔 쳐요.

### 3. 줄의 마지막 손

```bash
git blame README.md
git blame -L 3,3 README.md
git blame -w README.md
```

줄마다 해시 8자리, 이름, 날짜, 줄 번호가 나와요. `-L 3,3`은 3번 줄만 보여 줘요. 내 README.md에서 `## 모임 규칙`이 다른 줄에 있으면 VS Code 왼쪽의 줄 번호로 바꿔 쳐요. `-w`는 공백만 바꾼 커밋을 건너뛰어요.

해시 앞에 `^`가 붙은 줄은 레포의 첫 커밋이 쓴 줄이에요. 다음 실습의 `git show`에는 `^`를 빼고 넣어요. 붙인 채로 치면 오류도 없이 아무것도 안 나와요.

### 4. 커밋에서 PR까지

`git blame`에서 본 `## 모임 규칙` 줄의 해시로 커밋을 열고, 기록에서 Merge 줄을 찾아요.

```bash
git show 해시
git log --oneline
```

찾은 커밋보다 위에 `Merge pull request #번호 from …/feature/meeting-rules` 줄이 있어요. 줄 끝의 이름표가 모임 규칙 작업이에요. 이 줄 맨 앞의 해시를 `머지해시` 두 자리에 넣어요.

```bash
git log --oneline 머지해시^1..머지해시
```

`docs: 모임 규칙 추가`가 보이면 PR 번호를 맞게 찾은 거예요. 13강에서 더한 `docs: 모임 장소 추가`도 같이 나와요. 6강에서 만든 `docs: 팀 이름을 깃벗으로 정하기`는 없어요. main에 바로 올린 커밋이라 PR이 없어요.

12강부터 15강까지 만든 `cafe-app`이 있다면 Squash로 합친 기록도 봐요.

```bash
cd ~/practice/cafe-app
git log --oneline -5
```

Merge 줄이 없고, 제목 끝에 `(#번호)`가 붙어 있어요.

13강을 건너뛰어서 PR이 없다면 17강 실습 4번에서 만든 `Merge branch 'feature/menu-board'` 줄로 해 봐요. PR 번호는 없지만, 들어온 커밋을 뽑는 명령은 똑같아요.

GitHub에서 `team-intro` 레포를 열고 `README.md`를 누른 뒤, History와 Blame 버튼도 눌러 봐요.

> **주의** `git log -p`, `git blame`처럼 출력이 길면 pager 화면이 열려요. 명령이 안 먹는 것처럼 보이면 `q`를 눌러 나와요. [터미널 환경에 적응하기](../extras/terminal-path-help) 번외의 설명서 화면 장과 같은 화면이에요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git log --oneline -- 파일` | 그 파일을 바꾼 커밋 목록 |
| `git log -p -- 파일` | 커밋마다 바뀐 줄까지 |
| `git log -S "글자" --oneline` | 그 글자가 생기거나 사라진 커밋 |
| `git blame 파일` | 줄마다 마지막으로 바꾼 커밋, 사람, 시각 |
| `git blame -L 시작,끝 파일` | 그 줄 범위만 |
| `git blame -w 파일` | 공백만 바꾼 커밋은 건너뛰기 |
| `git show 해시` | 커밋 하나의 메시지 본문과 diff (4강) |
| `git log --oneline 머지해시^1..머지해시` | 그 PR이 들여온 커밋만 |
| `q` | pager 화면 나가기 |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `fatal: ambiguous argument 'menu.jsn': unknown revision or path not in the working tree.` | 파일 이름 오타예요. git이 커밋 이름인지 파일 이름인지 몰라요. `ls`로 이름을 보고, 파일 이름 앞에 `--`를 붙여요 |
| `git log --oneline -- menu.jsn`이 아무것도 안 찍어요 | `--` 뒤 이름이 틀려도 에러가 안 나요. 결과가 비면 `ls`로 파일 이름부터 확인하고 Tab으로 자동 완성해요 |
| `fatal: no such path 'menu.jsn' in HEAD` | `git blame` 파일 이름 오타예요. `ls`로 이름을 확인해요 |
| `fatal: file menu.json has only 5 lines` | `-L`의 줄 번호가 파일보다 커요. VS Code 왼쪽 줄 번호를 다시 봐요 |
| `git show ^6b14726`이 아무것도 안 찍어요 | 해시 앞의 `^`는 레포의 첫 커밋이라는 표시예요. 빼고 `git show 6b14726`으로 쳐요 |
| `fatal: ambiguous argument '머지해시^1..머지해시'` | 글자를 그대로 쳤어요. 두 자리 모두 `git log --oneline`에서 본 Merge 줄의 해시로 바꿔요 |
| 화면 맨 아래에 `:`이나 `(END)`만 보여요 | pager 화면이에요. `q` |
| 찾는 줄이 `git blame`에 안 나와요 | 이미 지운 줄이에요. `git log -S "그 줄의 글자" --oneline -- 파일`로 사라진 커밋을 찾아요 |
| `blame`이 들여쓰기 정리 커밋만 보여 줘요 | `git blame -w 파일`로 공백 변화를 건너뛰어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (demo-output.txt를 읽어서 터미널 줄을 채워요)
  demo.sh          임시 폴더에 cafe-app 레포를 만들고 슬라이드의 명령을 실제로 실행
  demo-output.txt  demo.sh의 출력 (커밋 날짜를 고정해서 해시가 늘 같아요)
history-search-slides.html  배포용 HTML
history-search-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널, 그림, GitHub 화면) 하나를 크게 두고, 설명은 카드 대신 지시선과 밑줄로 그 위에 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골라요. 줄 스포트라이트와 실행 막대로 한 줄씩 읽고, 같은 커밋은 색이 들어오고, 작은 창은 큰 터미널 가장자리로 밀려 들어와요. 커밋 본문은 한 번 확대하고, 에러 장은 터미널이 한 번 흔들려요. 글자가 한 자씩 찍히는 효과는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh > tools/demo-output.txt
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides history-search-slides.html
node ../tools/export.js slides history-search-slides.pdf
```

터미널 출력은 git 2.54.0에서 실제로 실행했어요. `demo.sh`는 `mktemp -d`로 만든 임시 폴더에서 `git -c user.name=kim ...`처럼 세 사람 이름으로 커밋을 만들고, `GIT_PAGER=cat`으로 pager 없이 실행한 뒤 폴더를 지워요. GitHub 버튼으로 합친 merge 커밋은 `git merge --no-ff`(8강)로, Squash로 합친 커밋은 `git merge --squash`로 흉내 냈어요. 슬라이드의 pager 맨 아래 `:`, VS Code 창, GitHub 화면은 그림으로 그렸어요.

확인한 문서:

- https://git-scm.com/docs/git-log (`-- <path>`, merge 커밋은 `-S`에 걸리지 않는다는 설명)
- https://git-scm.com/docs/gitdiffcore (`-S`는 찾는 글자가 나온 횟수가 달라진 커밋만 찾아요)
- https://git-scm.com/docs/git-blame (`-L`, `-w`)
- https://docs.github.com/en/repositories/working-with-files/using-files/viewing-and-understanding-files (Blame 버튼, Blame 화면)
- https://docs.github.com/en/pull-requests/committing-changes-to-your-project/viewing-and-comparing-commits/differences-between-commit-views (파일 History)
- https://docs.github.com/en/pull-requests/reference/commits (커밋 화면)
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-merging-for-pull-requests (merge 커밋 메시지의 PR 번호)
- https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests (커밋 해시로 PR 검색, 7자리 이상)

History 버튼 자리는 문서에 적혀 있지 않아서 실제 GitHub 화면 배치를 기준으로 그렸어요. 수업 전에 실제 레포에서 한 번 눌러 보세요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 18강 · 푸시한 커밋 되돌리기](../126-undo-after-push) · [커리큘럼](../README.md) · [다음: 터미널과 Git 20강 · Windows·Mac 혼합 팀 설정 →](../128-mixed-os-team)

<!-- /curriculum:nav -->
