# 강의 한 편을 만드는 법

[English](COURSE-WORKFLOW.en.md) · [88강 교안 예시](88-react-state-effect/README.md) · [수강생용 강의 목록](https://axroadmap.com/lectures/)

**주제 선정 → 슬라이드·PDF 제작 → 해설 교안과 실습 작성 → 내용 검토 → PDF 업로드 → 사이트 검증 → 배포 확인**

수강생이 휴대폰에서 슬라이드를 먼저 보고, 아래로 스크롤하며 막힌 이유를 이해하고, 예제를 직접 바꿔 볼 수 있어야 합니다. 강의 한 편의 원본과 해설, 문제, 배포 정보를 한 PR에서 검토합니다.

> 통합 저장소로 처음 옮길 때는 [최초 전환](#최초-전환할-때만) 절을 먼저 읽습니다. 평소에는 아래 1~7단계를 따릅니다.

## Claude에 전달할 작업 요청

대괄호 안을 바꿔 전달합니다. 초안만 요청했다면 개발 서버에서 확인하고 1차 검토 결과까지 받습니다.

```text
training/COURSE-WORKFLOW.md를 기준으로 강의 한 편을 만들어 줘.
주제와 대상은 [주제 / 수강생이 이미 배운 내용]이야.
수업이 끝나면 [수강생이 혼자 할 수 있어야 하는 행동]을 할 수 있어야 해.
특히 [자주 틀리는 부분이나 실제 질문]을 [예제]로 설명해 줘.
이번 작업 범위는 [로컬 초안 / R2 업로드와 PR까지 / 승인한 운영 배포까지]야.

먼저 앞뒤 강의와 겹치는 내용을 확인하고, 이번에 뺄 내용도 정해 줘.
슬라이드와 PDF를 만든 다음 각 파트에 맞는 해설 교안과 예측 문제를 작성해 줘.
새로 쓴 한국어는 humanizer-kr 스킬로 검토하고, 고친 곳을 PR에 적어 줘.
1차로 모든 슬라이드를 해설과 실행 결과에 대조하고, 2차로 모바일과 PC에서 직접 조작해 봐.
완료한 단계, 확인한 쪽수와 링크, 실패하거나 아직 못 한 검사를 구분해서 알려 줘.
```

| 이번에 바꾸는 것 | 필요한 작업 |
| --- | --- |
| 새 강의 | 아래 절차를 처음부터 진행합니다. 번호, 목록, 공개일, 표지, 검색 결과도 확인합니다. |
| 슬라이드 또는 발표자 노트 | HTML·PDF를 다시 만들고 바뀐 쪽부터 교안, 문제, 이미지, 링크를 대조합니다. |
| 해설·실습·퀴즈만 | 슬라이드와 PDF가 같으면 R2 업로드를 생략합니다. 구성 표가 바뀌면 파트 이미지를 다시 찍습니다. |
| PDF 출력 오류만 | HTML이 같으면 CI가 다시 만들지 않습니다. PDF를 다시 만들어 모든 쪽을 HTML과 대조하고 `npm run pdf -- publish`로 직접 올립니다. 업로드 후 양쪽 다운로드 버튼을 확인합니다. |

## 1. 주제와 강의 번호를 정합니다

- `ax-engineer-roadmap`의 최신 `dev`를 기준으로 작업 브랜치를 만들고, PR도 `dev`로 엽니다. `dev`에 병합하면 dev.axroadmap.com에서 확인합니다. 먼저 `git status`로 진행 중인 변경을 확인합니다. 여러 강의를 병렬 제작할 때는 번호와 폴더를 먼저 나누고, 공용 목록은 한 사람이 합쳐서 검사합니다.
- [수업 규칙](CLAUDE.md)과 [챕터별 범위](scope/README.md), 앞뒤 강의를 읽고 **선수 지식, 이번 목표, 나중에 다룰 내용**을 정합니다. 목표는 “상태를 이해한다”보다 “버튼을 한 번 누르면 수량이 2 늘도록 고치고 그 이유를 설명한다”처럼 확인할 수 있게 씁니다.
- 정규 강의는 마지막 번호 다음에 추가합니다. 기존 주소는 유지합니다. 보충 수업은 `extras/주제`에 둡니다. 새 강의는 정규·번외 모두 [교안 틀](templates/chapter-README.md)을 강의 폴더에 `README.md`로 복사하고, 진도는 `scope/폴더이름.md`에 남깁니다. 아래 경로는 별도 표시가 없으면 `training/` 기준입니다.

### 작업 환경

저장소 루트에서 시작합니다. Node.js 26과 Python 3.11을 사용합니다. 아래 설치는 새 작업 환경에서 한 번 진행합니다. `npm ci`를 다시 실행했다면 별도로 설치한 Playwright도 다시 확인합니다.

```bash
cd training/site
npm ci
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy==2.2.6 pandas==2.2.3
npm install --no-save --package-lock=false playwright
npx playwright install chromium
```

이후 명령은 같은 터미널에서 이어서 실행합니다. 새 터미널에서는 `training/site`로 이동해 가상 환경을 켜고 아래 변수를 다시 설정합니다. 예시는 88강입니다. 폴더명과 HTML 파일명은 `curriculum.json`의 `dir`과 `slides`에 맞춥니다. 번외는 `LESSON=extras/agent-harness`처럼 경로 전체를 씁니다.

```bash
export NODE_PATH="$PWD/node_modules${NODE_PATH:+:$NODE_PATH}"
COURSE="$(cd .. && pwd)"
LESSON=88-react-state-effect
HTML=react-state-effect-slides.html
PDF="${HTML%.html}.pdf"
REVIEW="$(mktemp -d)"
```

기존 강의의 변경 전 PDF가 필요하면 **HTML을 고치기 전에** 5단계의 인증을 준비하고 `npm run pdf -- restore "$LESSON"`을 실행합니다. 이미 HTML을 바꿨다면 복원 명령이 기존 버전과의 차이를 감지해 중단합니다.

## 2. 한 예제를 끝까지 따라가는 슬라이드와 PDF를 만듭니다

1. 알고 있는 방법으로 시도하다 막히는 장면부터 보여 줍니다. 전체 흐름을 그린 뒤 최소 예제를 실행하고, 조건 하나를 바꿔 결과를 비교합니다. 자주 나는 오류와 실제 적용 예제로 마무리합니다.
2. 한 장에서 한 가지를 설명합니다. 40장 또는 6파트를 넘으면 분리합니다. [디자인](tools/DESIGN.md)과 [강조 효과](tools/HIGHLIGHT.md) 기준에 따라 변화가 일어나는 지점에만 모션을 둡니다. PDF에서도 마지막 상태만 보고 결과를 읽을 수 있게 합니다.
3. 강의 README의 `## 강사용`에 적힌 제작 명령으로 예제를 실행하고 `slides/`를 만듭니다. 새 강의는 재현 명령도 기록합니다. 일부 데모는 프로젝트 파일을 교체하므로 `PROJ` 등 대상 경로를 확인하고 실습용 복사본을 사용합니다.
4. `slides/deck.json`의 `order`가 실제 쪽 순서입니다. 각 장의 `<aside>`에는 강사가 짚어 줄 이유와 질문을 씁니다. 완성 HTML과 PDF는 같은 원본에서 만듭니다.

```bash
cd "$COURSE/$LESSON"
node "$COURSE/tools/build_player.js" slides "$HTML"
node "$COURSE/tools/export.js" slides "$PDF"
node "$COURSE/tools/check.js" slides "$REVIEW/raw"
node "$COURSE/tools/boxcheck.js" slides
node "$COURSE/tools/playshots.js" "$HTML" "$REVIEW/played"
```

## 3. 강사가 곁에 없어도 이해할 수 있게 해설을 씁니다

**강의 폴더의 `README.md`가 웹 교안입니다.** 슬라이드가 멈춘 순간 수강생이 물을 질문부터 씁니다. 수강생이 예상한 결과와 실제 결과를 비교하고, 차이를 만든 코드 한 줄을 짚습니다. 그 줄을 바꿔 다시 확인하는 방법까지 해요체로 씁니다. 서로 이어지는 장은 한 질문으로 묶습니다.

### 88강 11~12쪽 예시

> **버튼을 한 번 눌렀는데 왜 한 잔만 늘까요?**
>
> 지금 화면에 보이는 수량은 0잔이에요. 같은 클릭 안에서 `setQty(qty + 1)`을 두 번 호출해도 두 줄 모두 같은 `qty` 값 0을 읽어요. 그래서 두 번 다 1잔으로 바꿔 달라고 요청해요.
>
> 두 줄을 모두 `setQty(prev => prev + 1)`로 바꿔 보세요. 첫 번째 계산은 0을 받아 1을 돌려주고, 두 번째 계산은 그 1을 받아 2를 돌려줘요. 이번에는 한 번 눌러도 2잔이 돼요.
>
> 시작 수량이 3잔이면 두 방식의 결과는 각각 몇 잔일까요? 먼저 예상하고 클릭해 보세요. 첫 번째는 4잔, 두 번째는 5잔이에요.

### 웹에서 읽히는 구조

| README에 쓰는 절 | 수강생에게 필요한 내용 |
| --- | --- |
| `## 학습 목표` · `## 시작하기 전에` | 목표는 목록으로 적고 필요한 이전 강의, 시작 파일, 실행 상태를 명시합니다. |
| `## 구성` | 표 머리글은 `파트`, `쪽`, `내용` 순서입니다. `20~25`처럼 쓰면 첫 쪽으로 연결됩니다. 표지부터 마지막 장까지 범위가 맞아야 합니다. |
| `## 핵심 개념` | 파트별 질문, 원인, 같은 입력의 전후 차이를 설명합니다. 긴 화면은 짧은 예제와 그림으로 나눕니다. |
| `## 실습` | 수정할 파일, 실행 순서, 예상 결과, 한 가지 변형을 씁니다. 코드에는 언어를 붙이고 출력은 별도 블록에 둡니다. 이 제목 바로 앞에 사이트가 ‘직접 해 보기’를 넣습니다. |
| `## 명령어 요약` · `## 문제 해결` | 언제 쓸지, 실제 오류 문구, 원인, 수정 후 확인할 결과를 적습니다. |
| `## 강사용` | 재현 명령과 환경을 마지막에 둡니다. 이 제목부터 웹 교안에서 빠지지만 공개 Git에서는 읽을 수 있습니다. |

터미널에 붙여 넣는 bash 칸에는 `ls -a # 숨긴 파일까지`처럼 명령 뒤에 설명을 쓰지 않습니다. 맥의 zsh는 `#` 뒤까지 명령으로 읽습니다. 설명은 칸 밖의 글이나 표에 적습니다. `check-markdown.mjs`가 이런 줄을 찾으면 빌드를 멈춥니다. `.env.example`이나 `.gitignore`처럼 파일 내용을 보여 주는 칸은 bash가 아니라 `dotenv`, `gitignore`처럼 그 파일의 언어로 적습니다.

### 흐름도

일이 오가는 순서나 갈래는 글자 그림(`──▶`, `┌─┐`) 대신 Mermaid로 그립니다. 글자 그림은 휴대폰에서 줄이 접혀 화살표가 어긋납니다. 폴더 구조와 실행 결과는 지금처럼 언어 이름 없는 칸에 둡니다.

````markdown
```mermaid
flowchart LR
    B["브라우저"] -->|"POST /orders"| S["Next 서버<br/>값 검사하기"]:::hot
    S -->|"통과"| D[("orders 표")]
    S -->|"막히면"| E["422"]
```
````

- **종류**: 순서나 갈래는 `flowchart`, 요청과 응답이 여러 번 오가면 `sequenceDiagram`을 씁니다.
- **방향**: 가로로 이어지는 칸이 네 개까지면 `LR`, 더 길거나 화살표 글이 여러 개면 `TB`입니다. 휴대폰에서는 사이트가 `LR`을 `TB`로 바꿔 그리니 본문에 "왼쪽 칸", "오른쪽 칸"이라고 적지 않습니다. 강의 칸은 노트북에서 880px쯤이라, 가로 도해가 그보다 넓으면 글자가 작아지거나 오른쪽이 잘립니다. 전후 비교는 `subgraph` 두 개를 위아래로 놓고 `~~~`로 잇습니다. `subgraph` 안의 칸을 바깥 칸과 이으면 안쪽 `direction`이 무시되니, 방향이 다르면 `subgraph` 이름끼리 잇습니다.
- **크기**: 도해 하나에 칸 12개까지, 칸 하나에 세 줄 안팎입니다. 더 많으면 도해를 나누거나 설명을 아래 목록으로 뺍니다. 나란한 화살표에는 글을 모두 달거나 모두 뺍니다. 하나에만 달면 그 칸만 밀려나 줄이 어긋납니다. 한 줄은 한글 14자, 띄어쓰기 없는 영어 24자 안에서 `<br/>`로 나눕니다.
- **색**: 색, 글꼴, `%%{init}%%`, `classDef`를 적지 않습니다. 사이트가 밝은 화면과 어두운 화면에 맞춰 입힙니다. 가장 먼저 볼 칸에 `:::hot`, 이 강의에서 쓰지 않는 칸에 `:::off`만 붙입니다. `:::hot`은 되도록 한두 칸에만 쓰고, 색이 뜻을 가지면 도해 아래에 한 문장으로 적습니다.
- **글자**: 칸과 화살표의 글은 큰따옴표로 감쌉니다. 글 안의 큰따옴표는 `#quot;`, `<`와 `>`는 `#lt;`와 `#gt;`로 적습니다. 칸의 글을 `1.`이나 `-`, `+`로 시작하면 목록으로 읽히니 `①`처럼 적습니다.
- **내용**: 이름, 숫자, 순서는 본문, 슬라이드와 같아야 합니다. 식이나 긴 코드는 칸에 넣지 말고 도해 아래에 적습니다.

#### 흐름도 확인 순서

2026년 12월에 흐름도 85개를 옮기면서 GitHub 화면만 보고 다 됐다고 알렸다가, 사이트에서는 도해 8개가 강의 칸보다 넓어 잘리고 글자 그림 13개가 그대로 남아 있었습니다. 흐름도를 넣거나 고치면 아래 네 단계를 모두 마친 뒤에 다 됐다고 알립니다.

1. **자동 검사**: `training/site`에서 `node scripts/check-markdown.mjs`를 돌립니다. 문법 오류, 남은 글자 흐름도, 칸보다 넓은 가로 도해를 잡습니다. CI에서도 같은 검사가 돕니다.
2. **사이트 모양으로 보기**: `node scripts/flow-preview.mjs ../폴더/README.md`로 `design-review/flow-preview.html`을 만들어 브라우저로 엽니다. 넓은 화면(`?w=882`), 휴대폰(`?w=350`), 어두운 화면(`?t=dark`)을 모두 봅니다. 맨 아래 줄에 넘치거나 못 그린 도해가 적힙니다. GitHub는 글꼴, 폭, 색이 사이트와 달라서 GitHub에서 본 것은 확인으로 치지 않습니다.
3. **전부 보기**: 바꾼 도해는 표본이 아니라 모두 봅니다. 몇 개 중 몇 개를 봤는지 적고, 못 본 것이 있으면 그것도 적습니다.
4. **병합한 뒤**: dev 사이트에서 바꾼 강의를 다시 엽니다. 병합하기 전에는 dev 사이트에 예전 그림이 보이니, 병합을 여쭐 때 "아직 dev 사이트에는 안 보인다"는 말과 2단계의 그림을 함께 보냅니다.

색을 바꿀 때는 `site/components/MermaidRenderer.tsx`와 `mermaid.css`만 고칩니다.

### 내려받는 폴더

README에서 `[시작 파일](./start/)`처럼 폴더를 가리키면 사이트에서는 zip을 받는 링크가 됩니다. 폴더 이름은 `start`, `src`, `project`, `data`(`data/manual`처럼 바로 아래 폴더 포함), 미니 프로젝트의 `starter` 다섯 가지만 됩니다. 파일 하나를 가리키는 링크와 다른 폴더 링크는 그대로입니다. 번외는 `training/extras/<이름>/` 아래에 같은 이름으로 둡니다.

- `start`는 풀면 `src/App.tsx`처럼 앱 안의 경로가 바로 나옵니다. 앱 폴더에 덮어쓸 파일만 넣습니다.
- 미니 프로젝트의 `projects/<이름>/starter/`도 `start`처럼 풀립니다. 파일이 두 개 이상이면 README에 링크가 없어도 zip을 만들고, 화면의 ‘시작 파일 받기’ 버튼이 이 zip을 줍니다. 파일이 하나면 버튼이 그 파일을 바로 줍니다.
- `src`, `data`, `project`는 `src/…`처럼 폴더째 나옵니다. `project`도 폴더째인 것은 교안이 `cp -r project ~/cafe-app`처럼 통째로 옮기기 때문입니다.
- Git에 올라간 파일만 담으므로 새 파일은 `git add`를 해야 들어갑니다. 한글 이름과 `.gitignore`, `.github/`도 담습니다. `node_modules`, `.venv`, `__pycache__`는 뺍니다.
- 폴더가 없거나 비었을 때, `.env`나 `.env.local`처럼 비밀 값을 담는 파일이 있을 때 빌드가 멈춥니다. 이름만 적은 `.env.example`은 넣어도 됩니다.
- 받은 파일 이름은 `90-react-filter-start.zip`, `vocab-quiz-starter.zip`처럼 강의나 프로젝트 폴더 이름으로 시작합니다. 점으로 시작하는 파일은 Finder에 보이지 않으므로, 그런 파일이 있으면 교안에 `unzip -o ~/Downloads/123-issue-planning-start.zip -d ~/practice/cafe-app`처럼 푸는 명령을 적습니다. Git for Windows 2.56.1에는 `unzip`이 빠져 있으므로, Windows에서 대신 칠 `/c/Windows/System32/tar.exe -xf`(폴더를 정할 때는 `-C`)도 함께 적습니다.

### 직접 해 보기

상태가 단계마다 바뀌는 내용은 ‘장면’으로 만듭니다. 강의마다 `site/content/experiments/<폴더>.json` 파일을 하나 둡니다. 장면은 터미널, 코드, Git, 표, React 다섯 가지이고, 한 강의에 여러 개를 넣으려면 `scenes` 배열에 담습니다. 기준은 [88강의 장면 파일](site/content/experiments/88-react-state-effect.json)입니다. 1번 장면은 `setQty`를 두 번 부른 클릭 한 번, 2번은 다시 불리는 함수, 3번은 `useEffect`의 순서를 다룹니다.

#### React 장면

화면에 보일 값을 손으로 적지 않습니다. 장면 파일에는 코드와 설명만 쓰고, 단계별 화면, state, 쌓인 부탁, Console은 실제 React로 돌려 기록합니다.

1. `code`에 그 강의에서 배운 문법으로 짧은 컴포넌트를 씁니다. 바꿔 볼 자리는 `%이름%`으로 비우고 `knobs`에 선택지를 적습니다.
2. `steps`에 조작과 멈출 곳을 적습니다.
   - `do`는 조작 목록입니다. `{ "click": "+", "in": "모카" }`는 ‘모카’라고 적힌 카드의 + 버튼을 누릅니다. `{ "type": "모" }`는 입력창 글자를 통째로 바꾸고, `{ "wait": 1000 }`은 타이머를 1초 보냅니다.
   - `at`은 줄 번호, `event`(조작한 순간), `commit`(화면을 고친 순간), `end`(모두 끝난 뒤) 가운데 하나입니다. 줄 번호는 문장이 시작하는 줄을 적습니다. 다음 조작 전에는 앞 조작의 `end`까지 보여 줍니다.
   - 특정 조건에서만 나오는 단계에는 `only`를 적습니다. `line`, `label`, `note`는 `{ "by": "조건 이름" }`으로 조건마다 다르게 쓸 수 있습니다.
3. `cases`에 선택지 조합마다 `ask`, `options`, `answer`, `why`를 쓰고, `expect`에 정답의 근거를 아래 표대로 적습니다. 제목과 소개(`title`, `why`, `intro`)에서 답을 먼저 말하지 않습니다.
4. 설명에 들어갈 값은 숫자 대신 `{qty}`처럼 씁니다. 기록한 값이 들어갑니다. 앞 단계의 값은 `{앞.qty}`, 그 단계의 Console은 `{로그}`입니다.
5. 아래 명령으로 기록하고 검사합니다. 코드나 단계를 고치면 다시 기록합니다. 기록 파일은 `site/content/experiments/recorded/`에 생기고 Git에 함께 올립니다.

```bash
cd "$COURSE/site"
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON scripts/record-react.mjs "${LESSON##*/}"
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON scripts/check-try.mjs
```

| `expect` | 적는 것 | 통과 조건 |
| --- | --- | --- |
| `screen`, `title`, `log` | 화면 글자 한 줄, 탭 제목, 이 단계에 찍힌 Console 한 줄 | 기록에 그 줄이 있고, 줄 안에 정답만 있고 다른 보기는 없습니다. |
| `rows`, `calls` | 보기마다 하나씩. `rows`는 화면 글자 줄 전체, `calls`는 이 단계에서 불린 함수 | 정답에 적은 것만 기록과 같습니다. 적을 수 없는 보기는 `null`로 둡니다. |

`fetch`에 주소별 응답을, `storage`에 `localStorage`의 처음 값을 적으면 서버나 저장소를 쓰는 코드도 기록할 수 있습니다. 이때 시간은 `wait`로 보낸 만큼만 갑니다. `<select>`, `<textarea>`, `<form>`, 체크박스, `alert`, React가 오류나 경고를 내는 코드는 아직 기록하지 못합니다. 이런 코드를 넣으면 까닭을 적은 오류로 멈춥니다.

StrictMode를 끄고 기록합니다. 개발 중에 두 번 불리는 것과 다르면 장면의 `foot`에 밝힙니다.

#### 아직 장면으로 옮기지 않은 강의

[experiments.json](site/content/experiments.json)에 예측 문제를 하나 연결합니다. 장면 파일을 만들면 이 파일의 항목은 지웁니다. 코드, 파일 이름, 명령은 백틱으로 감싸면 화면에서 코드 모양이 됩니다. 새 칸을 만들 때는 글을 `components/lesson/Inline`으로 그립니다. 빠뜨리면 백틱이 글자로 보이고, `check-build.mjs`가 빌드에서 막습니다.

- `page`는 근거가 되는 쪽입니다. `name`과 `why`에는 관찰할 변화와 이유를 씁니다. `frames`는 두 단계 이상으로 나누고 각 단계의 값 배열 길이를 `labels`와 맞춥니다.
- `ask`, `answer`, `wrong`, `hint`로 예상과 오답 피드백을 만듭니다. `try`와 `check`에는 조건을 바꾼 질문과 정답의 근거를 씁니다. 원본과 조건이 다르면 무엇을 바꿨는지도 밝힙니다.
- 직접 조작할 기능이 구현된 경우에만 `lab`을 연결합니다.

정규 강의의 [코드 실습](site/scripts/practice/README.md)과 [확인 문제](site/README.md#확인-문제)는 각각 `practice.json`, `quiz.json`에 씁니다. 확인 문제는 본문에서 이미 답을 본 장면을 다시 묻지 말고 값이나 상황을 바꿉니다. `notes`에 오답마다 왜 틀렸는지 적습니다.

## 4. 사이트에 등록하고 1차로 내용을 검토합니다

| 파일 | 등록 및 검토 항목 |
| --- | --- |
| [curriculum.json](curriculum.json) | 정규는 `chapters`에 폴더·파일명·제목·분류·난이도·목표를 적고 `stages[].groups` 범위에 포함합니다. 폴더 번호가 범위 밖인 강의는 묶음의 `also`에 번호를 적고, `chapters`에서 배우는 순서대로 놓습니다. 번외는 `extras`에 폴더·파일명·제목·요약·관련 강의를 적습니다. |
| [course-display.json](site/content/course-display.json) | 목록의 `shortGoals`와 단계별 표시 범위를 확인합니다. 같은 순번의 `stages`가 있으면 사이트가 이쪽을 우선합니다. |
| [course-source.json](course-source.json) | 정규 강의만 `published`에 최초 공개일을 `YYYY-MM-DD`로 기록합니다. 수정일로 덮어쓰지 않습니다. |
| `site/content/experiments/<폴더>.json` 또는 [experiments.json](site/content/experiments.json) | 정규는 폴더명, 번외는 `extras/주제`를 키로 씁니다. 슬라이드 순서가 바뀌면 문제와 다시 보기 링크도 재확인합니다. |

새 강의이거나 슬라이드·구성 표를 바꿨다면 표지와 파트 첫 장을 다시 찍습니다. 번외도 촬영할 때는 마지막 폴더명만 씁니다. 해설만 바꿨다면 촬영 명령 두 줄은 건너뛰고 개발 서버를 실행합니다.

```bash
cd "$COURSE/site"
npm run covers -- "${LESSON##*/}"
node scripts/shoot-parts.mjs "${LESSON##*/}"
npm run dev
```

개발 서버에서 아래 항목을 확인한 뒤 서버를 종료합니다. 어긋난 내용이 있으면 원본을 고치고 영향을 받은 출력물을 다시 만듭니다. 강의별 검토 기록에는 ‘쪽 범위 · 해설 제목 · 예상 결과 · 실제 결과 · 고친 내용’을 남깁니다.

- [ ] **전체 대조** — 슬라이드 순서, 발표자 노트, PDF 쪽, 교안의 구성 표와 설명이 일치합니다. 표지와 정리도 포함합니다.
- [ ] **화면 검토** — 1920×1080에서 모든 장을 확인합니다. 강조가 있는 장은 시작·중간·끝과 PDF를 비교합니다. `check.js`의 겹침 경고는 실제 화면에서 판정하고 `boxcheck.js`의 `no text leaves its box`를 확인합니다.
- [ ] **한국어 검토** — 새로 쓰거나 고친 글을 아래 [한국어 검토](#한국어-검토) 순서로 읽고, 검토한 파일과 고친 곳을 PR 본문에 적습니다.
- [ ] **재현** — 수강생의 시작 파일부터 실습을 따라 합니다. 예측 문제의 정답·오답, 오류 재현, 수정 결과까지 확인합니다. 강사가 검토할 때는 변경 전후 같은 쪽을 나란히 제시합니다.

### 한국어 검토

사이트에 올리는 한국어는 모두 [humanizer-kr](https://github.com/hjongc/humanizer-kr) 스킬로 검토합니다. 강의 README, 슬라이드와 발표자 노트, 실습, 확인 문제, 눌러 보기 칸, 미니 프로젝트, 사이트 화면의 설명 글이 대상입니다. 이번 PR에서 새로 쓰거나 고친 글만 봅니다.

1. **스킬 읽기**: 세션에 `humanizer-kr`가 있으면 그 스킬을 씁니다. 없으면 레포 밖의 빈 폴더에 받아 `SKILL.md`와 `references/rewriting-playbook.md`를 끝까지 읽습니다. 지금 기준으로 삼는 버전은 커밋 `5e2dcf88d209214495077918f1c36a54f15542b3`(MIT)입니다. 버전을 올릴 때는 바뀐 내용을 읽고 이 줄도 고칩니다.

   ```bash
   git clone https://github.com/hjongc/humanizer-kr /tmp/humanizer-kr
   git -C /tmp/humanizer-kr checkout 5e2dcf88d209214495077918f1c36a54f15542b3
   ```

2. **최소 수정으로 다듬기**: 스킬의 작업 가운데 Clean up만 씁니다. 어색한 구절만 고치고 나머지 문장은 그대로 둡니다. 뜻, 숫자, 조건, 이름, 화면에 보이는 메뉴, 코드, 명령, 오류 글은 바꾸지 않습니다. 말투는 [글쓰기 지침](CLAUDE.md)의 해요체를 따릅니다. 문체 분석(`analyze`)과 의견 저장(`feedback`)은 글을 파일로 남기므로 쓰지 않습니다.
3. **점검 스크립트는 참고로 쓰기**: 스크립트는 코드와 경로의 기호도 문장 부호로 셉니다. 한국어 문장만 뽑아 돌리고, 나온 곳을 직접 읽고 고칠지 정합니다. 결과가 0건일 필요는 없고, 병합을 막는 검사로도 쓰지 않습니다.

   ```bash
   cd "$COURSE/site"
   node scripts/korean-prose.mjs "../$LESSON/README.md" "../$LESSON/quiz.json" > /tmp/prose.md
   python3 /tmp/humanizer-kr/skills/humanizer-kr/scripts/audit_korean_text.py /tmp/prose.md
   ```

4. **뜻 대조하고 적기**: 고치기 전과 후를 나란히 놓고 숫자, 조건, 이름이 그대로인지 봅니다. PR 본문의 `한국어 검토` 칸에 검토한 파일, 고친 곳, 못 본 곳을 적습니다. 스킬을 읽지 못했으면 검토했다고 적지 않습니다.

## 5. PDF 목록을 갱신하면 main 병합 뒤 CI가 R2에 올립니다

새 강의이거나 HTML이 바뀌었을 때만 목록을 갱신합니다. 해설만 수정했다면 6단계로 이동합니다.

공개 Git에는 HTML, 제작 원본, 교안, 예제, 이미지와 [PDF 목록](pdf-manifest.json)을 둡니다. PDF 자체는 비공개 버킷 `axroadmap-course-pdfs`에 둡니다. 배포 후에는 누구나 사이트에서 등록된 PDF를 받을 수 있습니다.

```bash
cd "$COURSE/site"
npm run pdf -- index "$LESSON"
```

`index`는 인증 없이 덱 HTML의 SHA-256만 목록에 `{ "htmlSha256": … }`로 적습니다. 이 기록이 갱신돼야 다음 단계의 README 검사와 빌드가 통과합니다. PR이 main에 병합되면 [Publish course PDFs](../.github/workflows/course-pdfs.yml) 워크플로우가 R2에 없는 PDF만 골라 CI에서 다시 만들고 `v2/<HTML SHA-256>/<파일명>`에 올린 뒤 다시 받아 대조합니다. 목록을 다시 커밋할 필요는 없습니다. 업로드가 끝나기 전 몇 분 동안은 새 강의의 PDF 버튼이 404를 돌려줍니다. 워크플로우가 실패하면 Actions에서 로그를 보고 다시 실행합니다.

워크플로우에는 저장소 Actions 시크릿 `CLOUDFLARE_ACCOUNT_ID`와 `CLOUDFLARE_API_TOKEN`(이 버킷만 대상으로 한 R2 Object Read & Write 토큰)이 필요합니다.

로컬에서 직접 올릴 때만 터미널에 같은 두 값을 설정합니다. 검증·복원에는 읽기 권한, 업로드에는 읽기와 쓰기 권한이 필요합니다. 토큰을 저장소나 보고서에 넣지 않습니다.

```bash
npm run pdf -- publish "$LESSON"   # 로컬 PDF를 v2 경로에 올리고 목록을 갱신
npm run pdf -- missing             # R2에 아직 없는 v2 PDF 목록
npm run pdf -- verify "$LESSON"
```

- 예전 강의의 `{ sha256, bytes, htmlSha256 }` 항목(v1)은 그대로 `v1/<PDF SHA-256>/<파일명>`에서 제공합니다. 그 강의의 HTML을 고치면 `index`가 v2 항목으로 바꿉니다.
- 기존 강의에서 HTML은 그대로인데 로컬 PDF가 없으면 `npm run pdf -- restore "$LESSON"`으로 복원합니다. 로컬 수정본은 덮어쓰지 않습니다. `verify`와 `restore`에서 폴더명을 빼면 전체를 처리합니다.
- 해시가 다르면 대상 폴더와 HTML의 제작 시점을 확인합니다. 목록을 손으로 맞추지 말고 확인한 원본에서 다시 만들고 `index`를 실행합니다. 서로 다른 강의의 작업이 같은 작업 폴더의 목록을 동시에 쓰지 않도록 합니다.

## 6. 통합본을 빌드하고 2차로 동작을 검토합니다

첫 터미널에서 아래 명령을 실행합니다. 로컬에서 기존 PDF 버튼도 시험하려면 5단계의 복원 명령으로 파일을 준비합니다.

```bash
cd "$COURSE/site"
python3 ../tools/build_readme.py
python3 ../tools/build_readme.py --check
python3 scripts/test_ax_projects.py
node --test engines/smoke.test.mjs
npm run typecheck
npm run build
npm run preview
```

`<!-- curriculum:… -->` 안의 표와 이동 링크는 자동 생성됩니다. 그 안에 해설을 쓰지 않습니다. 빌드와 CI는 로컬 PDF나 R2 인증 없이 실행되므로 실제 다운로드 검증은 따로 합니다.

다른 터미널에서 저장소 루트로 이동해 실행합니다. 예시 폴더를 이번 강의로 바꿉니다. `preview`의 기본 포트는 4178이고 검사 도구의 기본값은 8766이므로 주소를 명시합니다.

```bash
cd training/site
export BASE=http://127.0.0.1:4178
LESSON=88-react-state-effect
SHOTS="$(mktemp -d)"
SHOT="$SHOTS/light" npm run qa -- "$LESSON"
SHOT="$SHOTS/dark" THEME=dark npm run qa -- "$LESSON"
npm run qa:click
```

- [ ] 검사 로그에서 대상 화면 수가 1개 이상인지, 오류·깨진 링크·클릭 실패가 모두 0건인지 확인합니다. 공통 화면을 고쳤다면 필터 없이 전체를 검사합니다.
- [ ] `$SHOTS`에 저장한 390px와 1440px의 밝은 화면과 어두운 화면을 열어 봅니다. 강의 목록과 검색에는 한 번씩 나오고, 슬라이드 아래로 해설이 이어집니다. 코드·표·버튼이 화면 밖으로 밀리지 않습니다.
- [ ] 이번 강의의 목차, 구성 표, `#slide-N` 링크를 눌러 **실제 열린 슬라이드**와 번호를 대조합니다. 예측 문제, 오답 힌트, 다시 보기, 실습과 첨부 파일도 직접 확인합니다. 공통 클릭 검사는 일부 강의를 표본으로 사용합니다.
- [ ] 교안의 ‘PDF 받기’와 플레이어 안의 버튼으로 같은 PDF가 열립니다. 두 파일의 크기와 SHA-256을 목록과 대조합니다. 로컬 서버는 강의 폴더의 PDF를 사용하므로 Pages 미리보기에서 R2 경로도 검사합니다.

## 7. 배포하고 수강생 주소에서 확인합니다

1. `git diff --cached --stat`으로 커밋할 파일을 확인합니다. 강의 원본, 해설, 이미지, 목록 변경과 두 차례의 검토 결과를 한 PR에 담습니다. PDF 바이너리, 토큰, 임시 캡처는 제외합니다. 기수별 버전은 Git 태그로 남길 수 있습니다.
2. GitHub의 `Validate training site`와 Pages 미리보기를 확인합니다. PR까지만 요청받았다면 여기서 미리보기와 검사 결과를 전달합니다. 운영 배포까지 승인받으면 강사가 확인한 `dev`를 `main`에 병합하고 배포 결과를 확인합니다.
3. 로그인하지 않은 브라우저에서 [강의 목록](https://axroadmap.com/lectures/)을 열고 해당 강의로 들어갑니다. 정규 강의는 `/chapters/강의폴더/`, 번외는 `/extras/주제/`에서 확인합니다. 검색, 특정 쪽, 교안, 실습, PDF 양쪽 버튼을 재확인한 뒤 수강생에게 안내합니다.
4. 배포 후 문제가 생기면 직전 정상 배포로 되돌리고 원본과 목록을 같은 버전으로 맞춥니다. R2의 `v1/<PDF SHA-256>/<파일명>`과 `v2/<HTML SHA-256>/<파일명>`에 보관한 이전 파일은 복구에 씁니다.

**완료 보고 양식**

```text
강의명 / 작업 단계 / PR 또는 커밋 / 미리보기 또는 운영 URL
1차 검토 — 전체 __쪽 중 __쪽 확인, 수정한 설명과 재현 결과
R2 — 업로드·검증 결과 또는 생략 사유
2차 검토 — 기기 폭·테마, 이동·실습·다운로드 결과
운영 확인 — 확인한 주소, 실패·미확인 항목과 남은 작업
```

## 최초 전환할 때만

- 새 강의를 추가하기 전, 기존 저장소의 마지막 공개본과 통합본을 한 번 대조합니다. 아래 명령은 저장소 루트에서 실행합니다. 새 강의가 추가된 뒤에는 이관 검사를 반복하지 않습니다. 기존 체크아웃에는 `main`과 `develop` 이력이 필요합니다. 이 검사는 README 주소 변경과 97강의 대소문자 차이(`Loading` → `loading_uppercase`)를 반영합니다.
- 통합 저장소에 연결한 Pages 프로젝트에서 작업 폴더를 `training/site`, 빌드 명령을 `npm run build`, 결과 폴더를 `out`으로 설정합니다. 미리보기와 운영 환경 모두 [R2 바인딩](https://developers.cloudflare.com/pages/functions/bindings/) `COURSE_PDFS`를 위 버킷에 연결합니다. `functions/decks/[[path]].js`가 `/decks/` 아래 PDF를 제공하므로 정적 파일만 배포하면 PDF가 열리지 않습니다.
- 미리보기 검증 후 도메인을 전환하고 운영 주소를 확인합니다. 기존 `fullstack-ax-ai-engineer`에는 이관 안내와 이력을 남깁니다. 이후 새 강의는 통합 저장소에서만 관리합니다. 보관 처리해도 공개 Git 이력과 [이용 조건](../NOTICE.md)은 그대로입니다.

```bash
git -C ../fullstack-ax-ai-engineer fetch origin main develop
python3 training/tools/check_course_source.py ../fullstack-ax-ai-engineer
```
