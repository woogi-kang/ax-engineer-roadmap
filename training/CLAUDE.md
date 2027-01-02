# 이 레포에서 작업할 때

풀스택 AI/AX 엔지니어 수강생에게 공유하는 학습 자료 레포예요. 수강생은 나이와 배경이 다양하고, 대부분 개발이 처음이에요.

## 작업 방식 (Claude와 강사 공통)

강의를 만들거나 수정할 때는 먼저 [강의 한 편을 만드는 법](COURSE-WORKFLOW.md)을 읽어요. 슬라이드를 만든 뒤 별도로 해설 교안을 쓰고, 내용 대조와 웹 동작 검토를 나눠 진행해요. 이 파일에는 모든 챕터에 걸리는 규칙이 있어요. 챕터별 진도는 [scope/](scope/README.md)에서, 슬라이드 제작 순서는 [덱 만들기 흐름](DECK-GUIDE.md)에서 확인해요.

1. 최신 `dev`와 작업 중인 변경을 먼저 확인해요. 작업 브랜치는 `dev`에서 만들고 PR도 `dev`로 열어요. 다른 작업이 넣은 내용은 남기고 이번 강의의 변경만 합쳐요.
2. 강사가 요청한 범위 안에서 진행해요. 초안, R2 업로드, PR, 운영 배포 중 어디까지 마쳤는지 구분해서 보고해요.
3. `dev`에 병합하면 dev.axroadmap.com에서 확인해요. `main` 병합(axroadmap.com 운영 배포)은 강사가 요청할 때만 하고, 병합한 뒤 GitHub의 README와 수강생이 보는 `axroadmap.com`을 모두 확인해요.

## 폴더 규칙

- 자료는 배우는 순서대로 `01-주제`, `02-주제`처럼 번호와 영문 소문자 이름으로 만들어요. 99까지는 두 자리, 100부터는 세 자리 번호예요(예: `01-linux-terminal`, `36-sql-basics`, `100-next-cache`). 지금 있는 챕터와 순서는 `curriculum.json`이 정해요. 빈 번호(73, 79 클래스)는 만들 챕터 자리라서 다른 챕터로 채우지 않아요.
- 폴더마다 수강생이 읽을 `README.md`를 둬요. 무엇을 배우는지, 어떤 순서로 보면 되는지, 꼭 기억할 명령을 적어요.
- 강의 폴더에 HTML과 PDF를 만들어요. HTML은 Git에, PDF는 R2에 올려요. 슬라이드를 고치면 둘 다 다시 만들어요. 만드는 스크립트는 맨 위 `tools/`의 `build_player.js`, `export.js`예요. 챕터 폴더에서 `node ../tools/build_player.js slides 주제-slides.html`처럼 쳐요.
- 새 내용은 만들기 전에 자리부터 정해요. 아래 순서로 처음 맞는 곳에 넣어요.
  1. 이미 있는 챕터의 보강이나 예시면 그 챕터의 파트로 넣어요.
  2. 넣었을 때 덱이 40장을 넘거나 파트가 6개를 넘으면, 같은 주제의 다음 챕터로 나눠요(예: 파이썬 기초 1, 2).
  3. 새 도구나 새 개념이면 맨 뒤 번호로 새 챕터를 만들어요.
  4. 배우는 순서와 상관없이 막혔을 때 보는 자료면 번외로 만들어요.
- main에 올린 챕터의 번호와 폴더 이름은 바꾸지 않아요. 슬라이드 주소와 수강생이 저장한 링크가 깨져요. 새 챕터는 중간에 끼우지 않고 뒤에 붙여요. 챕터를 나눌 때도 앞부분은 원래 폴더에 남겨요.
- 챕터 README는 400줄 아래로 둬요. 넘으면 먼저 덱과 겹치는 설명, 길게 옮긴 출력, 같은 내용을 되풀이한 문단을 덜어 내요. 덜어 내도 넘거나 덱이 40장을 넘으면 그때 챕터를 나눠요.
- 자료 단위는 "챕터"라고 불러요. README 커리큘럼 표와 챕터 README에는 슬라이드 장수(34장 같은 표시)를 적지 않아요. 챕터 README 맨 위 표는 슬라이드, 이전 챕터, 다음 챕터 세 칸이에요.
- README 표에서 내용이 제목보다 짧은 칸(예: `열기`)은 GitHub이 한글 제목을 글자 중간에서 끊어요. 제목과 짧은 셀은 글자 사이에 `&#8288;`(줄바꿈 막는 보이지 않는 문자)를 넣어요. 예: `슬&#8288;라&#8288;이&#8288;드`, `열&#8288;기`
- 슬라이드 HTML 조작은 `tools/build_player.js` 한 곳에서 정해요. 지금 동작과 눌러 보기 장 만드는 법은 [플레이어 조작과 화면](tools/PLAYER.md)에 있어요. 조작법을 바꾸면 그 문서와 맨 위 README의 키 표도 같이 고쳐요. 발표자 노트(`aside`)는 첫 문장이 굵은 요점으로 보이니, 첫 문장에 그 장의 요점을 적어요.
- 라이선스 표기는 한 곳에서 정해요. 문구는 `tools/deckrender.js`의 `COVER_LINE`(표지 맨 아래), `PLAYER_LINE`(플레이어 오른쪽 아래, 표지 제외, 상자와 겹치면 슬라이드 색 바탕을 깔아요), `PDF_LINE`(PDF 쪽마다 슬라이드 아래 44px 띠, 오른쪽에 쪽 번호)이에요. 장마다 따로 적지 않아요. 모든 자체 제작 교안과 코드는 MIT 라이선스(`© 2026 Woogi Kang (AX Engineer Roadmap) · MIT License`)로 공개해요. 문의는 woogi@memoriz.net이고, 레포 맨 위 README의 "라이선스" 절과 `NOTICE.md`(라이선스, 사용한 오픈 소스)에도 같은 내용이 있어요. 오른쪽 아래 구석(아래 16px, 오른쪽 28px, 글자 한 줄)에는 장의 글자를 두지 않아요.
- 장의 강조(스포트라이트, 커서 클릭, 펜 동그라미, 줄 스포트라이트, 코드 모핑, 확대 등 30가지 안팎)는 `tools/HIGHLIGHT.md` 표에서 상황에 맞게 골라 써요. 한 덱에 여러 기법을 고루 써요. 새 덱을 만들거나 강조를 고칠 때만 그 파일을 읽어요.
- 모든 챕터가 같이 쓰는 도구(`check.js`, `boxcheck.js`, `playshots.js`, `deckrender.js`, `build_player.js`, `export.js`, `highlight.py`, `icons/`)는 맨 위 `tools/`에 한 벌만 둬요. 챕터 `tools/`에는 그 챕터만 쓰는 `gen.py`, `demo.sh` 같은 파일만 둬요. 공용 도구를 고치면 모든 덱이 영향을 받으니, 한 덱을 다시 만들어서 전과 같은지 비교해요.
- 정규 챕터에 넣지 않는 보충 자료는 "번외"라고 불러요. `extras/주제`처럼 번호 없이 영문 소문자 이름으로 만들어요. (예: `extras/terminal-path-help`)
  - 번외도 README와 HTML, 제작 도구를 Git에 두고 PDF는 R2에 올려요.
  - 번외 README 맨 위 표는 슬라이드, 관련 챕터, 번외 목록 세 칸이에요.
  - 새 번외는 `curriculum.json`의 `extras`에 한 줄 더하고 `python3 tools/build_readme.py`를 쳐요. 맨 위 README의 "번외" 표와 `extras/README.md` 표가 같이 바뀌어요. 커리큘럼 표에는 넣지 않아요.
  - 번외도 수업 규칙과 아래 "덱 만들기 흐름"을 똑같이 따라요. 아직 안 배운 명령은 관련 챕터를 밝히고 써요.
- 과목마다 마지막에 배운 걸 혼자 다시 써 보는 "미니 프로젝트"를 하나씩 둬요. `projects/영문-이름/`에 README.md, 시작 파일 `starter/`, 예시 답안 `solution/`을 두고, `curriculum.json`의 `projects`에 한 줄(`dir`, `title`, `level`, `hours`, `goal`, `review`) 더한 뒤 `python3 tools/build_readme.py`를 쳐요. `review`는 복습하는 강의 번호 범위이고 한 과목 안에서만 골라요. README 절은 `## 완성하면`(구조 한 문장, 첫 그림, `**기대 결과**` 목록, `**결과물**` 표), `## 준비`, `## 단계`(`### 1. 제목`마다 `**목표**: 한 문장`, `**할 일**`, `**꼭 지킬 것**`(없으면 뺌), `**완료 기준**`, 그림 줄, `<details><summary>힌트</summary>`, `다시 볼 강의:` 줄), `## 마무리 체크리스트`(`- [ ] 항목`), `## 더 해 보기`, `## 예시 답안` 순서예요. 완료 기준과 기대 결과의 숫자와 문구는 예시 답안을 실제로 돌린 값만 써요. 그림은 `projects/이름/img/자리-이름.png`에 두고 README에 `![그림 설명](./img/자리-이름.png)` 한 줄로 걸어요. 파일이 없으면 사이트가 점선 자리로 보여 줘요. 그림은 `solution/`에 넣지 않아요(내려받기 버튼으로 보여요). 사이트는 `/lectures/projects/이름/`에 첫 그림, 실행 결과, 단계 줄을 보여 주고, 단계를 누르면 할 일과 완료 기준을 펼쳐요. 준비는 1단계 안에, 나머지 절은 맨 아래 "마무리" 줄 안에 있어요. 접힌 화면에 보이는 한 줄 설명, 실행 명령과 출력, 단계마다 나와야 할 글, 파일 목록은 `site/content/project-display.json`에 적어요. README나 예시 답안에 없는 글을 적으면 빌드가 멈춰요. 프로젝트도 그 과목에서 배운 범위와 수업 규칙을 따르고, 예시 답안 출력은 실제로 실행해서 옮겨요.
- 학생에게 알릴 변경(플레이어 조작, 여러 덱에 걸친 수정)은 릴리스 노트로 남겨요. `updates/날짜-주제/README.md`에 실제 덱 스크린샷(`img/`)과 같이 쓰고, 찍는 스크립트는 그 폴더 `tools/`에 둬요. 제목과 항목은 "슬라이드 보는 방법이 개선되었어요", "코드 복사 버튼이 추가되었어요"처럼 공지 말투로 써요. 목록은 `curriculum.json`의 `updates`에 한 줄(`dir`, `date`, `title`, `summary`) 더하고 `python3 tools/build_readme.py`를 쳐요. 맨 위 README에는 최근 3개만, `updates/README.md`에는 전부 나와요.
- 강의와 이어지지 않는 뉴스, 팁, 후기는 블로그에 써요. `blog/영문-이름/README.md` 하나가 글 하나이고, 제목과 날짜는 그 파일 맨 위에 적어요. `curriculum.json`에는 넣지 않아요. 강의를 듣다 막혔을 때 볼 자료는 번외, 강의나 사이트가 바뀐 소식은 릴리스 노트예요. 쓰는 법은 [블로그 글 쓰는 법](blog/README.md)에 있어요. 겪지 않은 일을 강사나 다른 사람의 후기로 쓰지 않아요.
- 챕터, 번외, 릴리스 노트 목록은 `curriculum.json` 한 곳에서만 고쳐요. `python3 tools/build_readme.py`가 맨 위 커리큘럼 표, 번외 표, 챕터 README 맨 위 표와 맨 아래 이동 링크를 만들어요. 만든 내용은 `<!-- curriculum:이름 -->`과 `<!-- /curriculum:이름 -->` 사이에만 들어가요. 그 사이를 README에서 직접 고치지 않아요. 올리기 전에 `python3 tools/build_readme.py --check`가 조용히 끝나는지 봐요.
- 커리큘럼 표는 챕터, 분류, 한 줄 목표, 슬라이드(`열기`), PDF(`받기`) 다섯 칸이에요. 번외 표는 제목, 다루는 내용, 슬라이드, PDF 네 칸이에요. 분류는 터미널, Git, GitHub, 파이썬, Docker, 데이터베이스, 웹, React, Next.js, Supabase, Firebase, AI, 클라우드 중 하나예요. 웹은 HTML(54~)부터, React는 nvm과 npm(80~)부터, Next.js는 왜 Next.js인가(94~)부터, Supabase는 왜 Supabase인가(113~)부터, Firebase는 소개와 무료 플랜(117~)부터, AI는 로컬 LLM은 언제 쓰나요(180~187)와 LLM은 어떻게 답을 만드나요(138~)부터 써요. 한 줄 목표는 "~해요"로 끝나는 한 문장이에요. 핵심 명령은 표에 넣지 않고 챕터 README 명령어 요약에 적어요(`curriculum.json`의 `commands`는 표에 나오지 않아요).
- 새 챕터 README는 `templates/chapter-README.md`를 복사해서 시작해요. 절 순서는 학습 목표, 시작하기 전에, 구성, 핵심 개념, 실습, 명령어 요약, 문제 해결, 강사용이에요.
- HTML과 PDF는 `https://axroadmap.com/decks/` 아래 같은 폴더의 주소로 연결해요. 수강생이 받는 PDF 링크는 맨 위 커리큘럼 표와 번외 표의 `PDF` 열(`받기`), 챕터와 번외 README 맨 위 표의 `PDF 받기`이고 `tools/build_readme.py`가 만들어요. 그래서 슬라이드를 고치면 PDF도 꼭 다시 만들어 HTML과 쪽 수를 맞춰요.

## 수업 규칙 (자료 내용)

- 자료(덱, README, 예제 코드, 샘플 데이터, 파일과 폴더 이름, 이미지, PDF)에 옛 과정 이름(영문 네 글자, 철자 K, A, N, T)과 그 과정 전용 예제를 쓰지 않아요. 대표 예시는 일반 프로그래밍 교재처럼 일반 이름(폴더 `~/practice`, 데이터베이스 `shop_demo`, 상호 "우리 문구" 등)으로 적어요. 여러 강의가 함께 쓰는 예제는 온라인 문구 쇼핑몰이고, 상품 이름과 가격은 [쇼핑몰 예제](templates/shop-example.md)의 표에서 골라요. 카페, 붕어빵처럼 일상에 빗대어 개념을 설명하지 않아요. 아직 카페가 남은 강의는 과목별로 바꾸는 중이니, 그 강의를 고칠 때 함께 바꿔요. 표지 브랜드는 "풀스택 AI/AX 엔지니어 · 번호"예요. 자체 제작 자료는 모두 MIT 라이선스로 공개해요. 새 덱은 올리기 전에 `git grep -i "k""ant"`(그림 데이터 `base64`는 제외)와 PDF 글자(`pdftotext`)에서 0건이어야 해요.
- 새 강의와 크게 고치는 강의에는 "실무에서 쓰는 방식" 절을 넣어요. 연습 코드를 회사 서비스에 쓸 때 더하는 것, 그것이 없으면 생기는 일, 근거 링크를 적고 하나 이상은 실습으로 해 봐요. 무엇을 넣을지는 [실무에서 쓰는 방식 고르기](COURSE-WORKFLOW.md#실무에서-쓰는-방식-고르기)의 여섯 질문으로 정해요. 맞는 내용이 없는 문법 강의에서는 이 절을 빼고 범위 파일에 이유를 적어요.
- 모든 장과 PDF의 모든 쪽에 MIT 라이선스 표기(`© 2026 Woogi Kang · AX Engineer Roadmap · MIT License`)가 있어야 해요. 표기는 위 "라이선스 표기" 규칙의 `COVER_LINE` `PLAYER_LINE` `PDF_LINE`으로만 넣고, 새 덱과 고친 덱은 PDF 쪽마다 "MIT License"가 있는지 확인해요.
- `git push -u`, `--set-upstream`, `push.autoSetupRemote`는 쓰지 않아요. push와 pull은 항상 `git push origin main`, `git pull origin main`처럼 끝까지 적어요.
- pull 설정은 `git config --global pull.rebase false`(merge로 합치기) 하나로 통일해요. `git pull --rebase`, `pull.rebase true`, `pull.ff only`는 쓰지 않아요. 08은 이 설정들을 비교로만 보여 주고, 설정을 바꾸게 하지 않아요. pull이 나오는 덱은 이 설정이 없을 때 나는 `fatal: Need to specify how to reconcile divergent branches.`와 해결을 함께 보여 줘요.
- 팀 실습의 사람과 색은 kim(파랑 #2459C9), lee(초록 #1F8A4C), park(주황 #B26A00), GitHub(보라 #5A3BB8)로 맞춰요. 팀 레포 주소 예시는 `https://github.com/kim/team-intro.git`이에요.
- GitHub과 비교할 땐 `git fetch origin` 뒤 `git log --oneline`과 `git log --oneline origin/main`을 봐요.
- `git log`에 `--graph`, `--all` 옵션은 쓰지 않아요. 자료, README, 슬라이드 모두 같아요.
- `git restore`와 `git stash`는 07 챕터에서만 다뤄요. 01~06 자료에는 넣지 않아요.
- `git rebase`, `git merge --squash`, `git merge --no-ff`, `git branch -D`는 08 챕터부터 다뤄요. 01~07 자료에는 넣지 않아요. rebase 실습은 연습용 저장소에서 push 전 커밋에만 하고, push한 브랜치와 main에서는 rebase하지 않는다고 함께 알려 줘요.
- 커밋은 `git add 파일` 뒤 `git commit -m "..."`으로 써요. `git commit -am`처럼 add를 합친 옵션은 배우지 않았으니 쓰지 않아요.
- 커밋 메시지는 Conventional Commits 형식(`feat:`, `fix:`, `docs:` …)으로 써요. 이 레포에 커밋할 때도 같아요.
- 터미널 출력은 실제 git으로 실행해 보고 그대로 옮겨요. 지어낸 출력은 넣지 않아요.
- VS Code Git Graph는 결과를 그림으로 확인할 때만 써요. checkout, merge, reset 같은 명령은 Git Graph 메뉴 대신 터미널에서 쳐요.
- 브랜치를 가리키는 말은 모든 덱에서 "이름표"로 통일해요. 꼬리표, 라벨처럼 다른 말을 섞지 않아요.
- gh(GitHub CLI)는 11 챕터부터 다뤄요. 설치는 macOS `brew install gh`, Windows `winget install --id GitHub.cli -e`로 적어요. 로그인은 `gh auth login`에서 GitHub.com, Login with a web browser, HTTPS, Authenticate Git Yes 순서로 골라요(gh 2.103부터 이 순서로 물어요). SSH와 토큰 붙여 넣기는 쓰지 않아요. `gh repo create`는 `이름 --public --source=. --remote=origin`으로 만들고 `--push`는 붙이지 않아요(upstream을 설정해요). push는 `git push origin main`으로 직접 쳐요. `gh pr create` 전에 `git push origin 브랜치`로 먼저 올려요. 레포 지우기 권한은 `gh auth refresh -h github.com -s delete_repo`로 더해요. gh 출력은 11의 `tools/demo.sh`(mock GitHub 앞에서 실제 gh 실행)로 만들어 옮겨요.
- 파이썬 프로젝트는 uv로 만들어요. 프로젝트는 `uv init --no-package 이름`으로 만들어요. uv 0.12부터 그냥 `uv init`은 `main.py` 대신 `src/` 패키지 구조를 만들어서 `uv run main.py`가 `Failed to spawn: main.py`로 멈춰요. 그 밖에 `uv run 파일`, `uv add 패키지`, `uv remove 패키지`, `uv sync`를 써요. `pip install`, `python -m venv`, `requirements.txt`는 09에서 예전 방식 비교로만 보여 주고 따라 치게 하지 않아요. 가상환경 직접 켜기는 uv가 만든 `.venv`에 한해 보여 줘요. macOS, Linux는 `source .venv/bin/activate`, Windows Git Bash는 `source .venv/Scripts/activate`, PowerShell은 `.venv\Scripts\activate`, 끄기는 `deactivate`예요. 실습 명령은 그래도 `uv run`을 기본으로 적어요. 다른 자료에 `pip install 패키지`가 나오면 `uv add 패키지`로 바꿔 적어요.
- Jupyter 노트북은 VS Code의 Python, Jupyter 확장(Microsoft)으로 열어요. 커널 패키지는 `uv add --dev ipykernel`로 넣고, 노트북 커널은 프로젝트의 `.venv`를 골라요. VS Code 알림의 Install 버튼(pip 설치)은 쓰지 않아요. 노트북 단축키는 Windows와 Mac을 나란히 적고, Mac 셀 실행은 VS Code 기본값인 `control+Enter`로 적어요(10 챕터).
- uv 설치는 macOS `brew install uv`, Windows `winget install --id=astral-sh.uv -e`로 적어요. curl, PowerShell 설치 스크립트는 쓰지 않아요.
- FastAPI 과목 앞 챕터(09~130)의 fastapi 예시는 `uv add fastapi`로만 넣어요. `fastapi[standard]`, uvicorn, `fastapi dev`로 서버 켜기는 쓰지 않고, `import fastapi` 뒤 `print("fastapi 버전:", fastapi.__version__)`처럼 불러오는 데까지만 보여 줘요. 서버를 켜는 FastAPI는 FastAPI 과목(131~)부터 공식 문서대로 `uv add "fastapi[standard]"`(대괄호 때문에 큰따옴표)와 `uv run fastapi dev`로 써요. 09 덱은 그대로 둬요.
- 파이썬 실행은 `uv run main.py`로 적어요. `python main.py`는 가상환경을 켠 상태, 예전 방식, 오류 예시에서만 써요. `.venv`는 GitHub에 올리지 않고, `pyproject.toml`, `uv.lock`, `.python-version`은 올려요.

### 챕터별 범위 (`scope/`)

챕터마다 무엇을 배우고 무엇은 다루지 않는지는 `scope/` 폴더에 챕터 폴더와 같은 이름의 파일로 둬요(예: `scope/36-sql-basics.md`). 이 파일에는 모든 챕터에 걸리는 규칙만 남겨요.

- 덱을 만들거나 고칠 때는 그 챕터의 범위 파일과 앞 챕터들의 범위 파일을 읽어요. 예제가 앞 챕터의 폴더, 이름, 끝 모양을 이어 쓰기 때문이에요.
- 앞에서 배운 문법인지 볼 때는 아래 표에서 그 주제의 파일을 찾아요. 파이썬 예제는 어느 챕터에서 쓰든 `scope/12-23-python-basics.md`와 `scope/24-28-python-class.md`를 따라요.
- 새 챕터는 범위가 정해지면 `scope/폴더이름.md`를 만들어요. CLAUDE.md에는 줄을 더하지 않아요. 동시에 도는 작업이 같은 파일을 고쳐 충돌하는 일도 줄어요.
- 강사가 전해 준 수업 진도는 `scope/class-log.md`에 날짜와 함께 더해요.

| 챕터 | 주제 | 범위 파일 |
| --- | --- | --- |
| 01~11 | 터미널, Git, uv, Jupyter, gh | 이 파일의 위 규칙 |
| 12~23 | 파이썬 기초 (변수부터 컴프리헨션까지) | `12-23-python-basics.md` |
| 24~28 | 클래스, 캡슐화, 모듈 | `24-28-python-class.md` |
| 29~35 | Docker, nginx, 데이터베이스 | 챕터별 파일 |
| 36~44 | SQL(PostgreSQL), psycopg | 챕터별 파일 |
| 45~53 | 데이터 다루기와 머신러닝 기초 | 챕터별 파일 |
| 54~65 | HTML, CSS | 챕터별 파일 |
| 66~79 | 자바스크립트 (73은 비어 있고, 클래스 79는 수업에서 배운 뒤 올려요) | 챕터별 파일 |
| 80~93 | React | 챕터별 파일 |
| 94~112 | Next.js | 챕터별 파일 |
| 113~116 | Supabase | 챕터별 파일 |
| 117~120 | Firebase (113~116과 같은 자리에서 시작) | 챕터별 파일 |
| 121~128 | 팀 프로젝트 실전 | 아직 없어요. 만들 때 챕터별 파일을 더해요 |
| 129~130 | FastAPI 과목 1~2강 (예외 처리·파일·타입 힌트, HTTP와 REST) | 챕터별 파일 |
| 131~137 | FastAPI 과목 3~9강 (첫 서버, 매개변수, Pydantic, 상태 코드, CRUD, PostgreSQL, 화면에 붙이기) | 챕터별 파일 |
| 180~183 | 로컬 LLM 시작하기 (배우는 순서는 138 앞) | `180-187-local-llm.md` |
| 138~144 | LLM API와 프롬프팅 (144는 비어 있어요) | `138-144-llm-api.md` |
| 184~187 | 로컬 모델 골라 쓰기 (배우는 순서는 143과 145 사이) | `180-187-local-llm.md` |
| 145~152 | RAG (벡터·그래프) | `145-152-rag.md` |
| 153~157 | 도구 호출과 MCP | `153-157-mcp.md` |
| 158~164 | LangChain과 LangGraph | `158-164-langchain-langgraph.md` |
| 165~169 | AI 에이전트와 하네스 | `165-169-agent-harness.md` |
| 170~174 | LLM 운영 | `170-174-llm-ops.md` |
| 번외 | 번외마다 | `extras-이름.md` |

## 덱 만들기 흐름 (준비부터 배포까지)

덱을 만들거나 고칠 때는 먼저 [덱 만들기 흐름](DECK-GUIDE.md)을 읽어요. 수업 기준 버전 표, 챕터 설계 틀, 장마다 지킬 것, 디자인 네 단계, 검수 목록이 있어요. 덱 스크립트 주석의 "CLAUDE.md 2-3"은 그 문서의 2-3절이에요. 해설이나 사이트만 고칠 때는 읽지 않아도 돼요.

## 학습 사이트와 실습 칸

학습 사이트는 `training/site/`에 있어요. Next.js로 정적 페이지를 만들고 Pages Functions에서 R2의 PDF를 제공해요. [사이트 실행과 배포](site/README.md)를 참고하세요.

- 원본은 레포예요. 사이트는 빌드할 때 `curriculum.json`, 덱 HTML, 챕터 README, 발표자 노트, `demo.py`·`demo.sh` 출력을 읽어 만들어요. 내용은 사이트에서 고치지 않고 레포에서 고쳐요.
- 모든 챕터를 무료로 공개해요. 로그인, 결제, 유료 강의 같은 플랫폼 기능은 넣지 않아요. 진도와 복습 표시는 브라우저(localStorage)에만 저장해요.
- 메인 강사님 사이트와 합치지 않고 따로 만들어요. 그 사이트의 강의 내용은 가져오지 않아요(강의마다 복제·재배포에 허락이 필요하다고 적혀 있어요).
- 배움 장치는 일곱 가지예요. 1 바로 쳐 보기, 2 파트 끝 확인 문제, 3 오류 모음, 4 먼저 볼 챕터 링크, 5 챕터별 과제와 단계별 힌트, 6 진도와 복습 표시, 7 용어 찾아보기. 1번은 챕터 폴더의 `practice.json`, 2번은 `quiz.json`에 있어요.
- 예제와 설명은 누구나 따라 할 일반 프로그래밍 예제로 써요. 수업 이름이 아니라 일반 이름(`my-pg`, `shop_demo`, `~/practice`, "우리 문구" 등)을 써요.
- 코드 칸의 문법 색(IDE처럼 키워드, 글자, 숫자, 함수 이름, 주석을 다른 색으로)은 사이트가 빌드할 때 저절로 입혀요(`site/lib/highlight.ts`). 색은 `site/app/tokens.css`의 `--syn-*` 하나로 정하고, 교안 코드 칸, 명령 카드, 실습 편집기, 확인 문제처럼 코드를 보여 주는 화면은 모두 이 색을 써요. 새 화면에 코드를 보여 줄 때도 같아요.
- 그래서 README의 코드 칸에는 언어 이름을 꼭 적어요. 따라 칠 터미널 명령은 ` ```bash `, 파이썬은 ` ```python `, SQL과 psql 문장은 ` ```sql `, compose 파일은 ` ```yaml `이에요. 그 밖에 `powershell`, `nginx`, `html`, `json`, `markdown`을 써요. 흐름도는 ` ```mermaid `로 그려요(규칙과 확인 순서는 [COURSE-WORKFLOW.md](COURSE-WORKFLOW.md)의 "흐름도". GitHub에서 본 것은 확인이 아니에요). 실행 결과, 폴더 구조처럼 따라 치지 않는 칸은 언어 이름 없이 ` ``` `만 적어서 색을 입히지 않아요. 명령과 출력이 섞인 칸은 둘로 나눠요.
- 명령어 요약 표의 명령은 칸마다 명령 하나만 `코드`로 적어요. 사이트가 첫 낱말로 터미널, SQL, 파이썬을 알아보고 색과 복사 버튼을 붙여요. 새 언어가 필요하면 `site/lib/highlight.ts`의 `LANGS`에 더해요.

**실습 칸**
- 실습은 되도록 많은 장에 넣어요.
- 파이썬(12~)은 Pyodide, SQL(32~43)은 PGlite로 브라우저에서 실행해요. 엔진은 Web Worker에서 돌리고, 수강생이 실습 칸에 손을 댈 때 받아요.
- SQL은 그때의 최신 PostgreSQL을 써요(2026-11 기준 PGlite 0.6.0, PostgreSQL 19). 수업 덱은 `postgres:18`이라, 결과가 다르게 나오는 장에는 "수업 화면과 다를 수 있어요"를 붙여요.
- 터미널, Git, Docker, psycopg(44)는 재생형 칸이 기본이에요. 수강생이 친 명령이 맞으면 `demo.sh`·`demo.py`로 미리 실행한 실제 출력을 보여 줘요. 지어낸 출력은 넣지 않아요.
- 터미널과 Git은 브라우저 안 리눅스(WebVM 등)로 자유 실습 칸을, Docker는 클라우드 실습 안내를 덧붙일 수 있어요. 첫 로딩과 라이선스를 먼저 시험해요. isomorphic-git은 메시지가 실제 git과 달라서 그림 그리기에만 써요.
- 실습 칸에는 코드 칸, 실행, 처음으로, 수업 출력과 비교 네 가지를 둬요. 비교할 정답 출력은 챕터의 `demo.py`가 만들어요.
- 확인 문제는 파트마다 2~3문제를 두고, 틀리면 다시 볼 장으로 이어요.
- 엔진 버전을 올리거나 덱을 고치면 모든 실습 칸을 자동으로 실행해서 수업 출력과 같은지 확인해요.
- 새 덱을 만들 때 실습 칸과 확인 문제도 같이 만들어요.

## 한국어 글쓰기 지침 (humanizer-kr)

사이트에 올리는 한국어는 모두 [humanizer-kr](https://github.com/hjongc/humanizer-kr) 스킬로 검토해요. 강의 README, 슬라이드와 발표자 노트, 실습, 확인 문제, 눌러 보기 칸, 미니 프로젝트, 사이트 화면의 설명 글이 모두 들어가요. 새로 쓴 글과 고친 글은 병합하기 전에 글을 쓰지 않은 세션이 검토하고, `training/korean-reviews/`에 읽은 글과 고친 문장을 기록해요. 기록이 없으면 CI가 막아요. 순서와 버전은 [강의 제작 순서의 한국어 검토](COURSE-WORKFLOW.md#한국어-검토)에 있어요. 검사 스크립트만 돌리지 말고, 처음부터 끝까지 한 문장씩 읽고 고쳐요.

스킬의 규칙과 아래 목록이 겹치면 이 레포의 말투(해요체)를 따라요. 커밋 메시지처럼 사이트에 안 올라가는 글도 아래 목록으로 한 번 훑어요.

**말투**
- 수강생에게 말하듯 해요체로 통일해요. 한 문서 안에서 "~합니다"와 "~해요"를 섞지 않아요. (README 표나 목록의 짧은 항목은 명사형으로 끝내도 돼요.)
- 한 문장에는 한 가지만 말해요. 쉼표로 세 개 이상 이어 붙이면 문장을 나눠요.
- 주어가 뻔하면 생략해요. "여러분은", "우리는", "사용자는"을 문장마다 붙이지 않아요.

**번역투와 AI 티 나는 표현 고치기**

| 이렇게 쓰지 말고 | 이렇게 |
| --- | --- |
| ~에 대해 알아보겠습니다 | ~를 봐요 / 바로 본론 |
| ~을 통해 ~할 수 있습니다 | ~로 ~해요 |
| ~하는 것이 중요합니다 | 왜 중요한지 바로 말하기 |
| ~되어집니다, ~되어진 | ~돼요, ~된 |
| ~라고 할 수 있습니다, ~인 것입니다 | ~예요 |
| 그것은, 이를, 이러한 | 가리키는 대상을 다시 적기 |
| 다양한, 효율적인, 핵심적인, 강력한, 혁신적인 | 구체적인 사실이나 숫자로 바꾸기, 아니면 빼기 |
| 결론적으로, 요약하자면, 이처럼 (마무리 문단) | 빼기. 마지막 문장은 할 일로 끝내기 |
| ~에 있어서, ~에 있어 | ~에서, ~할 때 |
| 가지고 있다 | 있다 |

**모양**
- 긴 대시(—)와 화살표 연쇄(A → B → C → D)로 문장을 잇지 않아요. 순서는 번호 목록으로 써요. (명령 흐름을 보여 주는 짧은 표기 `add → commit`은 괜찮아요.)
- 굵은 글씨는 한 단락에 한 번까지만 써요.
- 이모지와 느낌표는 쓰지 않아요. 경고가 필요하면 무엇이 왜 위험한지 한 줄로 적어요.
- 영어 용어는 처음 나올 때 한 번만 풀어 쓰고(예: 스테이징 영역(대기실)), 그 뒤로는 같은 말을 계속 써요.
- 같은 내용을 제목, 본문, 요약에서 반복하지 않아요.

**마지막 점검**
1. 소리 내어 읽었을 때 강사가 실제로 할 말처럼 들리나요?
2. 빼도 뜻이 그대로인 문장이 있나요? 있으면 빼요.
3. 수강생이 따라 칠 명령은 복사해서 바로 실행되나요?
