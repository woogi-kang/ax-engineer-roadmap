# 터미널과 Git 15강 · 이슈로 업무 나누기

> 팀 프로젝트에서 할 일을 GitHub 이슈로 나누고, 담당자를 정하고, PR을 합치면 이슈가 저절로 닫히게 하는 방법을 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/123-issue-planning/issue-planning-slides.html) · [PDF 받기](https://axroadmap.com/decks/123-issue-planning/issue-planning-slides.pdf) | [터미널과 Git 14강 · 코드 리뷰와 PR 병합](../122-pr-review) | [터미널과 Git 16강 · pull 후 실행 오류 해결하기](../124-after-pull) |

<!-- /curriculum:top -->

7강에서 팀 레포를 만들고 12강에서 `gh issue create`를 한 번 쳐 봤다면 볼 수 있어요. 예제는 kim, lee, park 셋이 만드는 우리 카페 주문 앱(`kim/cafe-app`)이에요. PR 리뷰는 [터미널과 Git 14강 · 코드 리뷰와 PR 병합](../122-pr-review)에서 다뤄요.

## 이런 분께 맞아요

- 할 일을 단톡방에서 정하다 보니 같은 화면을 둘이 만든 적이 있어요.
- 누가 무엇을 맡았는지, 어디까지 끝났는지 물어봐야 알아요.
- PR을 합친 뒤에도 이슈가 열린 채로 쌓여 있어요.

## 시작하기 전에

실습은 [터미널과 Git 13강 · 팀 저장소 처음 설정하기](../121-team-repo-setup)에서 GitHub에 올린 `~/practice/cafe-app`에서 해요. 폴더가 없으면 13강 실습 0번부터 4번까지 먼저 해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 cafe-app 폴더에 덮어써요. gh는 12강에서 로그인했어야 하니 `gh auth status`로 확인해요.

Next.js를 아직 배우지 않았다면 7강의 `team-intro`에서 해도 돼요. 이때는 `cd ~/practice/team-intro`로 들어가고, `app/menu/page.tsx` 대신 `menu.md`에 메뉴 이름과 가격을 적어요. `npm run dev`는 건너뛰어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3–4 | 단톡방에서 정하면 생기는 일, 이슈에서 PR까지 한 줄로 보기 |
| 1. 좋은 이슈 쓰기 | 5–7 | 제목, 할 일 체크박스, 완료 조건, 이슈 템플릿 |
| 2. 담당자와 라벨 | 8–11 | `--assignee`, `--label`, `--assignee @me`, 라벨 두 개와 Milestone, `gh issue view` |
| 3. 이름표와 PR로 닫기 | 12–16 | 이름표와 커밋에 번호, PR 본문의 `Closes #3`, 합치면 닫히는 것, 닫는 낱말, main이 아닌 이름표 |
| 4. Projects 보드 | 17 | Todo, In Progress, Done 칸과 자동으로 옮기기 |
| 5. 실제 상황 | 18–19 | 너무 큰 이슈 쪼개기, 버그 제보 |
| 정리 | 20–21 | 막힐 때 표, 한 장 요약 |

## 핵심 개념

### 이슈 하나가 닫히기까지

1. 기능을 이슈로 적어요. `gh issue create`
2. 담당자를 한 명 정해요. `--assignee lee`
3. 이슈 번호를 넣은 이름표(브랜치)에서 작업해요. 번호가 3이면 `feature/3-menu-list`예요.
4. PR 본문에 `Closes #3`을 적어요.
5. PR을 main에 합치면 이슈 #3이 닫혀요.

### 좋은 이슈

| 칸 | 적는 것 | 예 |
| --- | --- | --- |
| 제목 | 만들 것을 한 줄로 | 메뉴 목록 화면 만들기 |
| 할 일 | `- [ ]` 체크박스 목록 | `- [ ] 가격에 천 단위 쉼표 넣기` |
| 완료 조건 | 보고 확인할 수 있는 기준 | /menu에서 메뉴 6개가 이름, 가격과 함께 보여요 |

자주 쓰는 모양은 `.github/ISSUE_TEMPLATE/` 폴더에 템플릿으로 저장해요. 파일 맨 위 `---` 사이에 `name`과 `about`을 꼭 적어야 하고, 기본 이름표(main)에 있어야 New issue 목록에 나와요.

### 닫는 낱말

`close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved` 뒤에 `#번호`를 적어요. 대문자와 콜론도 돼요. 여러 이슈는 `Closes #8, closes #9`처럼 번호마다 낱말을 붙여요.

PR이 기본 이름표(main)를 향할 때만 본문의 낱말이 동작해요. `dev` 같은 다른 이름표로 합치면 이슈가 열린 채로 남아서 `gh issue close`로 직접 닫아요. 커밋 메시지에 `(#3)`만 적으면 이슈 화면에 커밋이 연결될 뿐 닫히지는 않아요.

### 라벨과 보드

라벨은 기능 `enhancement`, 버그 `bug` 두 개면 충분해요. 둘 다 새 레포에 처음부터 있어요. Projects 보드는 이슈를 Todo, In Progress, Done 칸의 카드로 모아 보고, 이슈가 닫히거나 PR이 합쳐지면 카드가 Done으로 옮겨져요.

## 실습

팀원 자리의 `lee`는 팀원의 GitHub 아이디로 바꿔요. 혼자라면 `lee`와 `kim` 자리에 `@me`를 적어요. `@me`는 지금 로그인한 나예요.

이슈와 PR은 번호를 같이 세서 사람마다 번호가 달라요. `gh issue create`와 `gh pr create`가 마지막에 보여 주는 주소의 끝 숫자가 번호예요. 아래 명령의 `이슈번호`, `PR번호`, `큰이슈번호` 자리에는 내 화면에 나온 숫자를 넣어요.

### 1. 본문 파일을 만들고 이슈 만들기

VS Code로 `~/practice` 폴더에 `menu-list.md`를 만들고 아래 내용을 저장해요.

```markdown
메뉴 목록 화면을 만들어요.

## 할 일
- [ ] 메뉴 데이터 만들기 (이름, 가격)
- [ ] /menu 화면에 목록으로 보여 주기
- [ ] 가격에 천 단위 쉼표 넣기

## 완료 조건
- /menu에서 메뉴 6개가 이름, 가격과 함께 보여요
```

```bash
cd ~/practice/cafe-app
gh issue create --title "메뉴 목록 화면 만들기" --assignee lee --label enhancement --body-file ../menu-list.md
gh issue list --assignee lee
gh issue view 이슈번호
```

`gh issue create`는 `https://github.com/내아이디/cafe-app/issues/2`처럼 끝나요. 이 주소라면 이슈번호는 2예요. 맡은 사람은 자기 컴퓨터에서 `gh issue list --assignee @me`로 자기 일을 봐요.

### 2. 번호를 넣은 이름표에서 작업하고 PR로 닫기

```bash
git checkout main
git pull origin main
git checkout -b feature/이슈번호-menu-list
mkdir -p app/menu
```

`app/menu/page.tsx`를 만들고 아래 내용을 저장해요.

```tsx
const menus = [
  { id: 1, name: "아메리카노", price: 4500 },
  { id: 2, name: "라떼", price: 5000 },
  { id: 3, name: "모카", price: 5500 },
  { id: 4, name: "녹차", price: 4800 },
  { id: 5, name: "카푸치노", price: 5000 },
  { id: 6, name: "유자차", price: 5500 },
];

export default function MenuPage() {
  return (
    <main>
      <h1>메뉴</h1>
      <ul>
        {menus.map((menu) => (
          <li key={menu.id}>
            {menu.name} {menu.price.toLocaleString("ko-KR")}원
          </li>
        ))}
      </ul>
    </main>
  );
}
```

`npm run dev`를 켜고 `http://localhost:3000/menu`에서 메뉴 6개를 확인한 뒤 Ctrl+C로 꺼요. 이슈에 적은 완료 조건과 맞으면 올려요.

```bash
git add app/menu/page.tsx
git commit -m "feat: 메뉴 목록 화면 추가 (#이슈번호)"
git push origin feature/이슈번호-menu-list
gh pr create --title "feat: 메뉴 목록 화면" --body "Closes #이슈번호"
gh pr view PR번호
```

팀이면 14강처럼 리뷰와 승인을 받은 뒤에 합쳐요. 혼자라면 바로 합쳐요. 13강에서 합치기 버튼을 Squash 하나만 켰으니 `--squash`를 붙여요.

```bash
gh pr merge PR번호 --squash
gh issue list --state closed
git checkout main
git pull origin main
```

닫힌 이슈 목록에 `메뉴 목록 화면 만들기`가 나오면 돼요. 이슈를 직접 닫지 않았는데 PR을 합치면서 닫혔어요.

### 3. 큰 이슈 쪼개기

먼저 쪼갤 큰 이슈를 하나 만들어요. 주소 끝 숫자가 `큰이슈번호`예요.

```bash
gh issue create --title "장바구니 기능 만들기" --assignee kim --label enhancement --body "담기, 수량 바꾸기, 주문하기"
```

할 일마다 새 이슈를 만들고, 본문에 큰 이슈의 번호를 남겨요.

```bash
gh issue create --title "장바구니에 메뉴 담기" --assignee kim --label enhancement --body "#큰이슈번호에서 나눴어요"
gh issue create --title "장바구니 수량 바꾸기" --assignee lee --label enhancement --body "#큰이슈번호에서 나눴어요"
```

큰 이슈는 나눈 이슈의 번호를 댓글로 남기고 닫아요. `새번호1`과 `새번호2`는 방금 만든 두 이슈의 번호예요.

```bash
gh issue close 큰이슈번호 --comment "#새번호1, #새번호2로 나눴어요"
gh issue list
```

> **주의** `Closes #이슈번호`는 PR이 main으로 갈 때만 동작해요. `gh pr view PR번호`에서 `into main`인지 확인해요. `gh issue close`에 PR의 번호를 넣으면 그 PR이 닫히니, 치기 전에 번호를 한 번 더 봐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `gh issue create --assignee 아이디 --label 이름` | 담당자와 라벨을 붙여 이슈 만들기 |
| `gh issue create --body-file 파일` | 파일 내용을 본문으로 |
| `gh issue list --assignee @me` | 내가 맡은 이슈 |
| `gh issue list --label bug` | 버그 이슈만 |
| `gh issue list --state closed` | 닫힌 이슈 |
| `gh issue view 번호` | 이슈 하나 보기 (`--web`은 브라우저) |
| `gh issue edit 번호 --add-assignee 아이디` | 담당자 나중에 넣기 |
| `gh issue close 번호 --comment "글"` | 직접 닫고 댓글 남기기 |
| `gh label list` | 레포의 라벨 이름 보기 |
| `gh pr create --body "Closes #번호"` | 합치면 이슈를 닫는 PR |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `could not add label: 'feature' not found` | 레포에 없는 라벨 이름이에요. `gh label list`로 이름을 보고 `enhancement`처럼 그대로 적어요 |
| `GraphQL: Could not resolve to an issue or pull request with the number of 99.` | 없는 번호예요. `gh issue list`로 번호를 확인해요 |
| PR을 합쳤는데 이슈가 Open이에요 | PR 본문에 닫는 낱말이 없거나 PR이 main이 아닌 이름표로 갔어요. `gh issue close 번호` (슬라이드 16쪽) |
| `--project`로 이슈를 보드에 바로 넣고 싶어요 | `project` 권한이 먼저 필요해요(`gh issue create --help`의 안내). `gh auth refresh -s project` |
| 같은 이슈를 둘이 하고 있어요 | 담당자를 안 정했어요. `gh issue edit 번호 --add-assignee 아이디` |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (터미널, 다시 그린 이슈 화면, 보드)
  demo.sh          슬라이드의 gh, git 명령을 실제로 실행 (root 필요, 자기만의 네트워크와 /home에서 돌아요)
  demo.py          kim, lee, park으로 명령을 차례로 치고 화면에 남는 글자를 출력
  drive.py         가상 터미널(pty)에서 명령을 돌리고 화면 글자를 정리 (표준 라이브러리만)
  mock_github.py   github.com 대신 응답하는 작은 서버 (이슈, 담당자, 라벨, PR, 합치기, 닫는 낱말, git push)
  demo-output.txt  슬라이드에 옮긴 실행 결과
issue-planning-slides.html  배포용 HTML
issue-planning-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널, 다시 그린 이슈 화면, 보드) 하나를 크게 두고, 설명은 카드 대신 지시선과 밑줄로 그 위에 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골라요. 큰 그림은 #3 표시가 다섯 단계를 따라 움직이고, 이슈 화면은 스포트라이트로 한 칸씩 짚어요. Markdown과 체크박스는 같은 색으로 짝지어 보여 주고, main이 아닌 이름표로 합친 장면에서만 Open 줄이 흔들려요. 보드 장은 카드가 Done 칸으로 옮겨져요. 글자가 한 자씩 찍히는 효과는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요. 슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh > tools/demo-output.txt 2> /tmp/issue-demo.err   # 실제 출력 다시 받기
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides issue-planning-slides.html
node ../tools/export.js slides issue-planning-slides.pdf
```

터미널 출력은 gh 2.89.0, git 2.43.0, Python 3.13에서 실제로 실행했어요. 승인하고 Squash로 합치는 줄은 맥의 gh 2.107.0에서 같은 mock으로 받았어요. gh는 스크립트에서 진짜 github.com에 로그인할 수 없어서, `demo.sh`가 `unshare`로 따로 만든 네트워크 안에서 github.com과 api.github.com을 `mock_github.py`로 돌려요. gh와 git은 그대로 돌고 GitHub의 응답만 mock이 해요. 닫는 낱말이 main으로 합칠 때만 동작하는 규칙은 docs.github.com의 Linking a pull request to an issue를 보고 mock에 옮겼어요. 담당자를 처음 보는 아이디로 적었을 때의 응답은 진짜 GitHub에서만 확인할 수 있어서 옮기지 않았어요.

이슈 화면, 템플릿 목록, 단톡방, Projects 보드는 docs.github.com의 About issues, Configuring issue templates for your repository, Quickstart for Projects, Using the built-in automations를 보고 다시 그린 화면이에요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 14강 · 코드 리뷰와 PR 병합](../122-pr-review) · [커리큘럼](../README.md) · [다음: 터미널과 Git 16강 · pull 후 실행 오류 해결하기 →](../124-after-pull)

<!-- /curriculum:nav -->
