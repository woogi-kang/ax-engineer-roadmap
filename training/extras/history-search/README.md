# 번외 · 기록 거슬러 보기

> 정규 챕터에 들어가지 않는 번외 자료예요. 팀 레포에서 "이 줄은 언제, 누가, 왜 바꿨지?"가 궁금할 때 `git log`, `git blame`, `git show`로 커밋을 찾고 PR까지 따라가요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/history-search/history-search-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/history-search/history-search-slides.pdf) | [02 · Git 기본 흐름](../../02-git-basics), [04 · Git diff로 확인하기](../../04-git-diff), [05 · VS Code Git Graph로 기록 보기](../../05-git-graph), [06 · 팀 레포에서 같이 작업하고 충돌 풀기](../../06-team-repo) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

02(log), 04(diff), 05(그래프), 06(팀 레포)을 마친 뒤에 봐요. 예제는 kim, lee, park 세 사람이 같이 고치는 우리 카페 레포 `cafe-app`이고, 메뉴 파일 `menu.json`의 아메리카노 가격이 4500원에서 4300원으로 바뀐 사정을 따라가요.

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
| 3. 커밋에서 PR까지 | 10–12 | `git show`로 메시지 본문 읽기, Merge 줄과 GitHub 검색으로 PR 번호 찾기, GitHub의 History와 Blame |
| 4. 함정과 실제 상황 | 13–15 | 파일 이름 오타와 `--`, 손님 질문에 답하기, 지운 줄 찾기 |
| 정리 | 16 | 질문 → 명령 표 |

## 핵심 개념

### 질문을 좁혀 가는 순서

| 질문 | 볼 단위 | 명령 |
| --- | --- | --- |
| 이 파일을 바꾼 커밋은? | 파일 | `git log --oneline -- 파일` |
| 이 줄을 마지막에 바꾼 커밋은? | 줄 | `git blame -L 줄,줄 파일` |
| 왜 바꿨지? | 커밋 | `git show 해시` |
| 어디서 이야기했지? | PR | 커밋 위 Merge 줄, GitHub 검색 |

02에서 배운 `git log --oneline`은 레포 전체 기록이에요. 뒤에 `-- 파일`을 붙이면 그 파일을 바꾼 커밋만 남아요. 빼기 두 개(`--`)는 "여기부터는 파일 이름"이라는 표시예요.

### `git log -S`와 `git blame`의 차이

- `git blame`은 지금 파일에 **남아 있는 줄**마다 마지막으로 바꾼 커밋을 붙여요. 지운 줄은 나오지 않아요.
- `git log -S "글자"`는 그 글자가 **생기거나 사라진** 커밋을 찾아요. 지운 줄을 찾을 때는 이쪽을 써요.
- 들여쓰기만 바꾼 커밋은 `-S`에 걸리지 않지만(글자 수가 그대로예요) `blame`에서는 그 줄을 가져가요. 그럴 땐 `git blame -w`로 공백 변화를 건너뛰어요.

### 해시 자리 수

`git log --oneline`은 7자리, `git blame`과 05의 Git Graph는 8자리로 보여 줘요. 앞부분이 같으면 같은 커밋이고, `git show`에는 어느 쪽을 넣어도 돼요.

### 커밋에서 PR로

06에서 GitHub의 Merge pull request 버튼으로 합치면 그 커밋 바로 위에 `Merge pull request #15 from ...` 줄이 생겨요. 이 번호가 PR 번호예요. Merge 줄이 안 보이면 GitHub 레포의 Pull requests 검색칸에 커밋 해시를 7자리 이상 넣어요. GitHub에서 파일을 열면 위쪽의 History가 `git log -- 파일`, 파일 칸 위의 Blame이 `git blame 파일`과 같은 기록을 보여 줘요.

## 실습

06에서 만든 팀 레포 `~/practice/team-intro`에서 해요. 레포마다 커밋이 달라서 해시와 이름은 내 화면에 나온 값으로 바꿔 쳐요. `#` 뒤는 설명이라 치지 않아도 돼요.

### 1. 파일 하나의 기록

```bash
cd ~/practice/team-intro
git log --oneline                 # 레포 전체 기록 (02)
git log --oneline -- README.md    # README.md를 바꾼 커밋만
git log -p -- README.md           # 바뀐 줄까지. 맨 아래 : 이 보이면 Space로 다음 쪽, q로 나가기
```

### 2. 글자로 찾기

```bash
git log -S "소개" --oneline       # README.md에 있는 낱말 하나로 바꿔 쳐요
```

### 3. 줄의 마지막 손

```bash
git blame README.md               # 줄마다 해시 8자리, 이름, 날짜, 줄 번호
git blame -L 1,1 README.md        # 1번 줄만. VS Code 왼쪽 줄 번호를 그대로 적어요
git blame -w README.md            # 공백만 바꾼 커밋은 건너뛰기
```

### 4. 커밋에서 PR까지

```bash
git show 해시                     # blame에서 본 8자리를 그대로 넣어도 돼요
git log --oneline -8              # 그 커밋 위에 Merge pull request #번호 줄이 있는지 보기
```

GitHub에서 `team-intro` 레포를 열고 `README.md`를 누른 뒤, History와 Blame 버튼도 눌러 봐요.

> **주의** `git log -p`, `git blame`처럼 출력이 길면 pager 화면이 열려요. 명령이 안 먹는 것처럼 보이면 `q`를 눌러 나와요. [터미널 환경에 적응하기](../terminal-path-help) 번외의 설명서 화면 장과 같은 화면이에요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git log --oneline -- 파일` | 그 파일을 바꾼 커밋 목록 |
| `git log -p -- 파일` | 커밋마다 바뀐 줄까지 |
| `git log -S "글자" --oneline` | 그 글자가 생기거나 사라진 커밋 |
| `git blame 파일` | 줄마다 마지막으로 바꾼 커밋, 사람, 시각 |
| `git blame -L 시작,끝 파일` | 그 줄 범위만 |
| `git blame -w 파일` | 공백만 바꾼 커밋은 건너뛰기 |
| `git show 해시` | 커밋 하나의 메시지 본문과 diff (04) |
| `q` | pager 화면 나가기 |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `fatal: ambiguous argument 'menu.jsn': unknown revision or path not in the working tree.` | 파일 이름 오타예요. git이 커밋 이름인지 파일 이름인지 몰라요. `ls`로 이름을 보고, 파일 이름 앞에 `--`를 붙여요 |
| `git log --oneline -- menu.jsn`이 아무것도 안 찍어요 | `--` 뒤 이름이 틀려도 에러가 안 나요. 결과가 비면 `ls`로 파일 이름부터 확인하고 Tab으로 자동 완성해요 |
| `fatal: no such path 'menu.jsn' in HEAD` | `git blame` 파일 이름 오타예요. `ls`로 이름을 확인해요 |
| `fatal: file menu.json has only 5 lines` | `-L`의 줄 번호가 파일보다 커요. VS Code 왼쪽 줄 번호를 다시 봐요 |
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

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh > tools/demo-output.txt   # 실제 출력 다시 만들기
python3 tools/gen.py slides
node ../../tools/check.js slides shots
node ../../tools/build_player.js slides history-search-slides.html
node ../../tools/export.js slides history-search-slides.pdf
```

터미널 출력은 git 2.43.0(Python 3.13.18로 생성)에서 실제로 실행했어요. `demo.sh`는 `mktemp -d`로 만든 임시 폴더에서 `git -c user.name=kim ...`처럼 세 사람 이름으로 커밋을 만들고, `GIT_PAGER=cat`으로 pager 없이 실행한 뒤 폴더를 지워요. GitHub 버튼으로 합친 Merge 커밋은 `git merge --no-ff`(08)로 흉내 냈어요. 슬라이드의 pager 맨 아래 `:`, VS Code 창, GitHub 화면은 그림으로 그렸어요.

확인한 문서:

- https://git-scm.com/docs/git-log (`-- <path>`, Merge 커밋은 `-S`에 걸리지 않는다는 설명)
- https://git-scm.com/docs/gitdiffcore (`-S`는 글자 수가 달라진 커밋만 찾아요)
- https://git-scm.com/docs/git-blame (`-L`, `-w`)
- https://docs.github.com/en/repositories/working-with-files/using-files/viewing-and-understanding-files (Blame 버튼, Blame 화면)
- https://docs.github.com/en/pull-requests/committing-changes-to-your-project/viewing-and-comparing-commits/differences-between-commit-views (파일 History)
- https://docs.github.com/en/pull-requests/reference/commits (커밋 화면)
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-merging-for-pull-requests (Merge 커밋 메시지의 PR 번호)
- https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests (커밋 해시로 PR 검색, 7자리 이상)

History 버튼 자리는 문서에 적혀 있지 않아서 실제 GitHub 화면 배치를 기준으로 그렸어요. 수업 전에 실제 레포에서 한 번 눌러 보세요.

</details>

---

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->
