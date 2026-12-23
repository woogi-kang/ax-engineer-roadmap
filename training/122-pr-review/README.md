# 터미널과 Git 13강 · 코드 리뷰와 PR 병합

> 11강에서는 PR을 열자마자 `gh pr merge`로 합쳤어요. 이번에는 합치기 전에 다른 사람이 한 번 읽고 댓글, 제안, 승인을 남기는 흐름을 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/122-pr-review/pr-review-slides.html) · [PDF 받기](https://axroadmap.com/decks/122-pr-review/pr-review-slides.pdf) | [터미널과 Git 13강 · 팀 저장소 처음 설정하기](../121-team-repo-setup) | [터미널과 Git 15강 · 이슈로 업무 나누기](../123-issue-planning) |

<!-- /curriculum:top -->

6강과 11강을 마친 뒤에 봐요. 6강에서 만든 `kim/team-intro` 레포를 그대로 쓰고, PR을 여는 사람은 kim, 리뷰하는 사람은 lee예요.

## 이런 분께 맞아요

- 조별 프로젝트에서 PR을 열기만 하고 아무도 안 본 채 합쳐요.
- 리뷰를 부탁받았는데 어디를 눌러 무엇을 남겨야 할지 모르겠어요.
- 리뷰에서 고치라는 말을 들었는데 PR을 새로 열어야 하는지 헷갈려요.
- 웹에서 제안을 커밋한 뒤 push가 거절됐어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3–4 | 리뷰 없이 합쳐서 main에 들어간 고장 난 링크, 리뷰가 낀 PR의 한 바퀴 |
| 1. 리뷰 요청하기 | 5–6 | `gh pr create --reviewer`, 웹 Reviewers 칸, 리뷰어의 `gh pr status` |
| 2. 리뷰 남기기 | 7–11 | Files changed의 한 줄 댓글과 여러 줄 댓글, 제안(suggestion), Comment·Approve·Request changes, `gh pr checkout`, `gh pr review` |
| 3. 반영하고 합치기 | 12–17 | 리뷰 결과 읽기, Commit suggestion, 같은 이름표에 push, Resolve conversation과 다시 요청, 승인, merge |
| 4. 함정과 규칙 | 18–21 | 제안 커밋 뒤 push 거절, 승인 1개 규칙, 초안(Draft) PR, 좋은 리뷰 댓글 |
| 정리 | 22–23 | 막힐 때 표, 한 장 요약 |

## 핵심 개념

### 리뷰가 낀 PR의 순서

```
PR 열기(kim) → 리뷰어 지정 → 리뷰 남기기(lee)
                                  │ Request changes
                                  ▼
                 다시 요청 ← 같은 이름표에 고쳐서 push(kim)
                                  │
승인(lee, Approve) → 합치기(kim, gh pr merge)
```

고칠 게 남아 있으면 가운데 고리를 몇 번이든 돌아요. 11강에서는 PR을 열고 바로 합치기로 갔어요.

### 리뷰를 남기는 세 가지 방법

| 방법 | 어디서 | 언제 |
| --- | --- | --- |
| 한 줄 댓글 | Files changed에서 줄 위 파란 `+` | 특정 줄에 할 말이 있을 때 |
| 여러 줄 댓글 | 첫 줄 번호 클릭, 끝 줄 Shift+클릭, 그다음 `+` | 몇 줄을 묶어 할 말이 있을 때 |
| 제안(suggestion) | 댓글 칸의 제안 아이콘 → ```` ```suggestion ```` 블록 | 고칠 글자가 분명할 때. PR을 연 사람이 Commit suggestion 한 번으로 받아들여요 |

### 리뷰를 마칠 때 고르는 셋

| 고르는 것 | 뜻 | 보호 규칙이 켜져 있을 때 |
| --- | --- | --- |
| Comment | 의견만 남겨요. 승인도 거절도 아니에요 | 승인 수에 들어가지 않아요 |
| Approve | 이대로 합쳐도 돼요 | 승인 1개로 세요 |
| Request changes | 고친 뒤에 다시 볼게요 | 이 상태로는 합칠 수 없어요 |

PR을 연 사람은 자기 PR에 Approve와 Request changes를 할 수 없어요.

### 고친 것은 같은 이름표에

PR은 "이 이름표를 main에 합쳐 달라"는 요청이에요. 같은 이름표에 커밋을 더 push하면 PR에 저절로 붙어요. 새 PR을 만들지 않아요. 웹에서 Commit suggestion을 눌렀다면 그 커밋은 GitHub에만 있으니 터미널에서 `git pull origin 이름표`부터 해요.

### 좋은 리뷰 댓글

- 사람이 아니라 코드를 말해요. "오타 투성이네요"가 아니라 "14번 줄 '먼져'는 '먼저'가 맞아요".
- 이유를 적어요. "장소가 없으면 처음 온 사람이 헤매요."
- 고칠 방법을 제안하거나 물어봐요. "한 줄 넣으면 어때요?"
- 승인할 때도 무엇을 봤는지 한 줄 남겨요.

## 실습

두 사람이 짝을 지어 6강의 `~/practice/team-intro`에서 해요. A가 kim, B가 lee 역할이에요. B는 6강에서 협업자로 초대받아 있어야 해요. 각자 자기 컴퓨터에서 치고, `B의아이디`는 B의 GitHub 아이디로 바꿔요. `번호`에는 `gh pr create`가 마지막에 보여 주는 주소의 끝 숫자를 넣어요.

### 혼자 한다면

GitHub 계정 하나로도 승인만 빼고 다 해 볼 수 있어요. 같은 레포를 `git clone https://github.com/내아이디/team-intro.git team-intro-lee`로 하나 더 받아서 B의 컴퓨터로 써요. 아래 표에 적힌 곳만 다르게 해요.

| 실습 | 혼자 할 때 |
| --- | --- |
| 1 | `gh pr create`에서 `--reviewer B의아이디`를 빼요 |
| 2 | `~/practice/team-intro-lee`에서 쳐요. 내 PR에 줄 댓글과 제안을 남기고, Review changes에서 Comment를 골라 보내요. `gh pr review`는 `--request-changes` 대신 `--comment`를 붙여요 |
| 3 | 다시 요청하는 단계만 건너뛰어요 |
| 4 | `--approve` 줄을 건너뛰고 바로 합쳐요. 승인하는 장면은 학습 사이트의 바로 쳐 보기 칸에서 따라 쳐요 |
| 5 | 리뷰어를 더하는 마지막 명령을 빼요 |

내가 연 PR은 내가 승인할 수 없어요. 그래서 main에 승인 규칙을 걸었다면 혼자서는 합칠 수 없으니, 연습하는 동안 규칙을 꺼 둬요.

### 1. A: PR 열고 리뷰 요청하기

```bash
cd ~/practice/team-intro
git checkout main
git pull origin main
git checkout -b feature/meeting-rules
```

VS Code로 README.md를 열어 맨 아래에 붙여 넣어요. 가운데 줄의 `먼져`는 B가 찾을 오타예요.

```markdown

## 모임 규칙

- 모임은 매주 화요일 저녁 8시예요.
- 늦으면 단톡방에 먼져 알려요.
- 회의록은 돌아가며 써요.
```

마지막 줄 끝에서 Enter를 한 번 친 뒤 저장하고 올려요.

```bash
git add README.md
git commit -m "docs: 모임 규칙 추가"
git push origin feature/meeting-rules
gh pr create --title "docs: 모임 규칙 추가" --body "README에 모임 규칙 세 줄을 적었어요" --reviewer B의아이디
```

### 2. B: 받아 보고 리뷰 남기기

```bash
cd ~/practice/team-intro
gh pr status
gh pr checkout 번호
tail -4 README.md
```

`gh pr status`의 `Requesting a code review from you` 아래에 PR이 보여요. `gh pr checkout`은 PR의 이름표를 받아 그리로 옮겨 가요.

웹 PR 화면의 Files changed 탭에서 오타 줄에 제안(suggestion)을, 규칙 세 줄에 여러 줄 댓글을 남겨요. 댓글에는 모이는 장소도 적어 달라고 써요. 그다음 Review changes에서 Request changes를 골라 보내요. 터미널로 보내려면 이렇게 쳐요.

```bash
gh pr review 번호 --request-changes -b "오타 하나와 장소 한 줄을 댓글로 남겼어요"
```

### 3. A: 반영하고 다시 요청하기

웹에서 제안 아래 Commit suggestion을 누르고 Commit changes까지 눌러요. 그 커밋은 GitHub에만 있으니 터미널에서 먼저 받아요.

```bash
gh pr view 번호
git pull origin feature/meeting-rules
```

`gh pr view`의 Reviewers 줄에는 `Changes requested`가 보여요. README.md를 열어 맨 아래에 `- 장소는 온라인 회의방이에요.` 한 줄을 더하고 저장해요.

```bash
git add README.md
git commit -m "docs: 모임 장소 추가"
git push origin feature/meeting-rules
```

웹 Conversation 탭에서 댓글마다 답글을 달고 Resolve conversation을 누른 뒤, Reviewers의 B 옆 다시 요청 아이콘을 눌러요.

### 4. B: 승인하고 A: 합치기

B가 바뀐 곳을 받아서 보고 승인해요.

```bash
git pull origin feature/meeting-rules
gh pr review 번호 --approve
```

A가 Reviewers 줄의 `Approved`를 확인하고 합쳐요.

```bash
gh pr view 번호
gh pr merge 번호 --merge
git checkout main
git pull origin main
```

### 5. 초안 PR 열어 보기

```bash
git checkout -b feature/kim-photo
echo "사진: 준비 중" >> kim.md
git add kim.md
git commit -m "docs: kim 사진 자리 추가"
git push origin feature/kim-photo
gh pr create --draft --title "docs: kim 사진 자리 추가" --body "사진은 다음 주에 넣을게요"
gh pr view 번호
```

이번 PR의 번호는 1번 실습과 달라요. `gh pr view`의 첫 줄 상태가 `Draft`예요. 리뷰 받을 준비가 되면 초안을 풀고 요청해요.

```bash
gh pr ready 번호
gh pr edit 번호 --add-reviewer B의아이디
```

> **주의** 3번에서 Commit suggestion을 누른 뒤 `git pull` 없이 push하면 거절돼요. 거절되면 `git pull origin feature/meeting-rules`로 받아 합친 뒤 다시 push해요. vim이 열리면 6강처럼 Esc, `:wq`, Enter예요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `gh pr create --reviewer 아이디` | PR을 열면서 리뷰어 지정 |
| `gh pr edit 번호 --add-reviewer 아이디` | 이미 연 PR에 리뷰어 더하기 (다시 요청할 때도) |
| `gh pr status` | 내 PR과 나에게 온 리뷰 요청 보기 |
| `gh pr checkout 번호` | PR의 이름표를 받아 그리로 옮겨 가기 |
| `gh pr review 번호 --request-changes -b "..."` | 고쳐 달라고 리뷰 보내기 (`-r`) |
| `gh pr review 번호 --approve` | 승인 (`-a`) |
| `gh pr review 번호 --comment -b "..."` | 의견만 남기기 (`-c`) |
| `gh pr view 번호` | Reviewers 줄과 리뷰 본문 보기 |
| `gh pr create --draft` / `gh pr ready 번호` | 초안으로 열기 / 리뷰 받을 준비 끝 (`--undo`로 되돌리기) |
| `gh pr merge 번호 --merge` | 승인 뒤 합치기 |

줄마다 다는 댓글과 제안은 gh에 없어서 웹 Files changed 탭에서 해요.

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `! [rejected]  feature/meeting-rules -> feature/meeting-rules (fetch first)` | 웹에서 Commit suggestion으로 만든 커밋이 내 컴퓨터에 없어요. `git pull origin feature/meeting-rules` 뒤 다시 push |
| `fatal: Need to specify how to reconcile divergent branches.` | pull 설정이 없어요. 6강처럼 `git config --global pull.rebase false`를 한 번 치고 다시 pull해요 |
| `X Pull request kim/team-intro#5 is not mergeable: the base branch policy prohibits the merge.` | main에 승인 규칙이 켜져 있고 승인이 모자라요. 리뷰어에게 승인을 받아요. `--admin`으로 건너뛰지 않아요 |
| `gh pr status`에 `- Review required` | 아직 아무도 승인하지 않았어요. `gh pr edit 번호 --add-reviewer 아이디`로 요청해요 |
| `gh pr view`의 첫 줄이 `Draft • ...` | 초안 PR이라 합칠 수 없어요. `gh pr ready 번호` |
| 내 PR에 Approve가 안 눌려요 | PR을 연 사람은 자기 PR을 승인할 수 없어요. 다른 사람에게 요청해요 |
| 고친 걸 올리려고 PR을 또 열었어요 | 같은 이름표에 push하면 처음 PR에 붙어요. 새로 연 PR은 닫아요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (터미널, 다시 그린 GitHub 화면, 지시선과 태그)
  demo.sh          슬라이드에 넣은 출력을 실제로 실행 (unshare로 따로 떼어 낸 네트워크와 /home에서, root 필요)
  demo.py          kim, lee, park 세 사람의 명령 순서 (demo.sh가 불러요)
  drive.py         명령을 가상 터미널(200칸)에서 돌리고 화면에 남는 글자만 옮겨요
  mock_github.py   연습용 GitHub (github.com과 api.github.com 흉내, PR·리뷰·보호 규칙)
  demo-output.txt  demo.sh 실행 결과. gen.py가 이 파일에서 출력을 옮겨요
pr-review-slides.html  배포용 HTML
pr-review-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널이나 다시 그린 GitHub 화면) 하나를 크게 두고, 뜻은 그 줄에 붙은 태그와 지시선으로 말해요. 다른 사람의 터미널이나 결과 화면은 주인공 가장자리에 걸친 작은 창으로 들어와요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골랐어요. 웹 화면 장은 커서와 스포트라이트로 누를 곳을 짚고, 터미널 장은 실행 막대와 줄 스포트라이트로 한 줄씩 읽어 줘요. 제안 장은 바뀐 글자에만 색이 들어오고, 승인 장은 Changes requested가 Approved로 바뀌어요. push가 거절되는 장과 첫 장에서는 터미널이 살짝 흔들려요. 글자가 한 자씩 찍히는 효과는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh > tools/demo-output.txt   # 실제 출력 다시 만들기 (root)
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides pr-review-slides.html
node ../tools/export.js slides pr-review-slides.pdf
```

터미널 출력은 gh 2.89.0과 git 2.43.0을 그대로 실행한 결과예요. 스크립트로는 진짜 github.com에 세 사람으로 로그인할 수 없어서 11강처럼 `tools/mock_github.py`가 github.com과 api.github.com 자리에서 답해요. gh가 보내는 GraphQL 질의와 git의 HTTPS push, pull은 그대로 오가고, 답만 연습용 서버가 해요. `demo.sh`는 `unshare --net --mount`로 따로 떼어 낸 네트워크와 빈 `/home`에서 돌아서 이 컴퓨터의 `/etc/hosts`와 다른 작업을 건드리지 않아요. 커밋 날짜를 고정해서 커밋 번호(해시)는 다시 돌려도 같아요. 웹 화면(Files changed, Reviewers 칸, 제안, Review changes 창, Commit suggestion 창, Conversation 탭, 초안 PR의 Ready for review)은 실제 화면을 단순하게 다시 그린 그림이에요. Commit suggestion 커밋은 데모에서 따로 만든 clone에서 같은 모양(작성자 kim, 커미터 GitHub, `Co-authored-by: lee`)으로 push했어요.

이 자료를 처음 계획할 때는 `gh pr checkout 2`를 예로 들었지만, 2번은 11강에서 이미 합친 PR이라 이 자료는 #3(park, 리뷰 없이 합친 PR), #4(리뷰를 거친 PR), #5(초안과 승인 규칙)을 써요.

확인한 GitHub 문서 (2026-12-17):

- 리뷰 남기기, Comment·Approve·Request changes의 뜻, 여러 줄 댓글: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request
- 줄 댓글, 제안 블록, Resolve conversation: https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/commenting-on-a-pull-request
- Commit suggestion, Add suggestion to batch, Co-authored-by, 다시 리뷰 요청: https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/incorporating-feedback-in-your-pull-request
- 승인이 필요한 PR, 자기 PR 승인 불가, 관리자의 우회: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/approving-a-pull-request-with-required-reviews
- 보호 브랜치(GitHub Free는 공개 레포만): https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
- 초안 PR: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests
- 초안과 Ready for review 바꾸기: https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/changing-the-stage-of-a-pull-request
- `gh pr review`: https://cli.github.com/manual/gh_pr_review (gh 2.89.0의 `gh pr review --help`와 같이 확인)

웹 합치기 칸에 승인이 모자랄 때 뜨는 정확한 문구는 문서에서 확인하지 못해서 슬라이드에 그리지 않았어요. 승인 규칙을 켜는 화면은 [터미널과 Git 12강 · 팀 저장소 처음 설정하기](../121-team-repo-setup)에서 다뤄요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 13강 · 팀 저장소 처음 설정하기](../121-team-repo-setup) · [커리큘럼](../README.md) · [다음: 터미널과 Git 15강 · 이슈로 업무 나누기 →](../123-issue-planning)

<!-- /curriculum:nav -->
