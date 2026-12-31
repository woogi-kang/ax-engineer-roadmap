# 실습 칸 (바로 쳐 보기)

챕터 화면의 "바로 쳐 보기"는 챕터 폴더의 `practice.json`을 읽어요. 칸은 일곱 가지예요. 대개 한 챕터에 한 가지만 쓰고, 131~137이나 178, 179처럼 섞어 쓰면 칸마다 `kind`를 적어요.

| 종류 | 챕터 | 실행 | 수업 출력이 오는 곳 |
| --- | --- | --- | --- |
| `python` | 12~28, 45~46, 129~137, 138~143, 145~147, 149~176, 178~179, 182, 184~186, 192~193, 200~201, 203, 210~213 | 브라우저 안 Pyodide(파이썬 3.14) | 기초(12~28)와 45는 챕터 `tools/run_nb.py`나 `tools/practice.py`를 실행한 출력, 46과 129부터는 칸의 코드나 맞는 답을 파이썬 3.14로 실행한 출력 |
| `sql` | 36~43, 116, 136, 148, 178 | 브라우저 안 PGlite(PostgreSQL 19) | 43까지는 챕터 `tools/demo.py`가 실제 `postgres:18` psql에서 담은 `tools/out.json`, 116과 148은 PGlite로 실행한 출력, 136은 `postgres:18` psql로 실행한 출력, 178은 PostgreSQL 17.8 psql로 실행한 출력 |
| `js` | 66~72, 76~78, 137, 177, 187, 222~223 | 브라우저 안 자바스크립트 | 수업 코드를 실행한 출력 |
| `dom` | 74~75 | 작은 화면(iframe) 안의 자바스크립트 | 수업 코드를 실행한 화면과 콘솔 |
| `react` | 83~93, 99, 104~112, 222 | 작은 화면(iframe) 안의 React | 수업 코드를 실행한 화면과 콘솔 |
| `html` | 54~65 | 작은 화면(iframe) 안의 HTML과 CSS | 수업 코드를 그린 화면 |
| `replay` | 01~11, 29~35, 44, 47~53, 80~82, 94~98, 100~103, 113~115, 117~128, 131~137, 178~183, 188~191, 194~202, 204~209, 214~218, 222~223 | 실행하지 않아요. 친 명령이 맞으면 수업 출력을 보여 줘요 | 덱의 터미널 화면, `tools/out.json`, `tools/demo-output.txt`, 노트북 챕터는 `tools/demo.log` |

번외는 `dev-setup`, `terminal-path-help`가 `replay`, `agent-harness`가 `python`, `react-internals`가 `react`, 나머지 React 번외 셋이 `dom`이에요. 어디서 온 출력인지는 파일마다 `source`에 적어요.
138부터의 AI 챕터는 브라우저에서 모델을 부르지 않아요. 모델 답이 필요한 칸은 수업에서 받은 기록이나 답을 정해 둔 함수를 쓰고, 그 사실을 `source`나 칸의 `diff`에 적어요.
148은 PGlite에 pgvector가 없어서 거리 연산을 같은 식의 함수로 만들어 써요.

32는 MySQL과 PostgreSQL 화면을 읽는 챕터라, 수업에서 실제로 친 SQL을 따라 치면 그 화면이 나오는 재생형이에요(프롬프트 `mysql>`, `cafe=#`은 step의 `ps`).
47~53(머신러닝)은 브라우저에서 돌리지 않고, 수업에서 실제 Jupyter 커널로 실행한 출력을 보여 줘요. 셀 하나가 step 하나이고, 여러 줄 코드는 칸에 그대로 붙여 넣어 Ctrl+Enter(Mac은 Cmd+Enter)로 실행해요. 그림이 나오는 셀은 `note`로 슬라이드를 보라고 알려요.

## practice.json

```json
{
  "v": 1,
  "kind": "python",
  "source": "어디서 온 출력인지",
  "setup": "SQL만: 칸마다 먼저 넣는 준비 SQL(38~43은 sports.sql)",
  "packages": ["numpy", "pandas"],
  "cells": [
    { "id": "r2c3", "chain": "r2", "page": 6, "title": "장 제목", "part": "1. 문자열과 출력",
      "code": "word[6]", "expect": ["IndexError: string index out of range"], "err": true,
      "diff": "수업 화면과 다른 이유(있을 때만)" }
  ]
}
```

- `chain`이 같은 칸은 한 커널(파이썬), 한 데이터베이스 흐름(SQL)이에요. 칸을 실행하면 같은 `chain`의 앞 칸을 먼저 조용히 실행해서 수업과 같은 상태를 만들어요.
- `hidden: true`는 덱에 없는 앞 칸이에요. 화면에는 안 나오고 앞 칸으로만 써요.
- `noseed: true`는 SQL에서 `setup`을 넣지 않는 칸이에요.
- 칸에 `kind`를 적으면 그 칸만 다른 종류예요. 한 강의에서 SQL, 파이썬, 재생형을 섞을 때 써요(178). `chain`은 같은 종류끼리만 이어요.
- 재생형 칸은 `code`, `expect` 대신 `steps: [{ "cmd", "out", "cwd"? }]`예요. 터미널이 아니라 노트북 셀이면 칸에 `"nb": true`를 적어요. `$` 대신 셀 번호가 붙고 파이썬 색을 입혀요.
- `html` 칸의 미리보기는 `meta` 줄을 빼고 그려요. `charset`과 `viewport`는 iframe 안에서 효과가 없어서 화면은 그대로예요. 그래서 viewport 값을 바꿔 보는 칸은 만들지 않아요. 실제 페이지를 F12 기기 툴바로 보게 해요.
- `diff`는 브라우저 엔진의 출력이 수업 출력과 다른 칸과 고쳐 보는 칸에 적어요. 화면에 노란 줄로 나와요. `` `코드` ``는 코드 모양으로 보여요.
- 고쳐 보는 칸은 일부러 틀린 코드를 `code`에 넣고, 고친 뒤에 나와야 할 출력을 `expect`에, 무엇을 고칠지를 `diff`에 적어요. 그대로 실행하면 출력이 달라서 `practice-check`가 "다름(메모 있음)"으로 세요. 고친 답은 저절로 실행하지 않으니 직접 돌려 보고 적어요. 다른 칸에 영향을 주지 않게 `chain`을 따로 붙여요.

## 전체 화면으로 풀기

파이썬, SQL, 자바스크립트 칸이 있는 강의는 주소 끝에 `#practice`를 붙이면 화면을 다 쓰는 "직접 해 보기"(`components/practice/PracticeScreen.tsx`)가 열려요. 문제는 `practice.json`의 `title`, `diff`를 보여 주고, 결과는 `expect`와 줄마다 견줘요. 섞어 쓴 강의의 재생형 칸도 같이 나와요.
그림이나 설명을 따로 쓰고 싶은 문제는 `components/practice/scenes.tsx`에 강의 폴더와 칸 `id`로 적어요. 적어 둔 문제가 그 강의에서 처음 열려요.

## 만들기

`practice.json`의 첫 모양은 아래 스크립트로 만들어요. 그 뒤에 손으로 넣거나 쪽을 고친 칸이 많아서, 파일이 이미 있으면 스크립트가 멈춰요. 처음부터 다시 만들 때만 끝에 `--force`를 붙이고, 손으로 고친 칸을 git에서 다시 옮겨요. `diff` 메모는 남아요(같은 id, 같은 코드일 때).

```bash
cd site/scripts/practice
# 파이썬: ipykernel, nbclient, nbformat(45는 numpy, pandas도)이 든 파이썬으로 수업 셀을 다시 실행해 모아요
python harvest_nb.py ../../../13-python-strings-lists > /tmp/13.json
python3 build_python.py /tmp/13.json                       # 45는 --packages numpy,pandas
# SQL: tools/out.json과 tools/demo.py의 scene(pre=, keep=)을 읽어요
python3 build_sql.py 36-sql-basics
# 재생형: 덱의 터미널 화면에서, 또는 tools/out.json, tools/demo-output.txt에서
python3 build_replay.py 02-git-basics
python3 build_replay_out.py 35-docker-cli
python3 build_replay_db.py 32-database-basics   # tools/out.json의 mysql, psql 화면
python3 build_replay_nb.py 53-logistic-regression   # tools/demo.log의 노트북 셀 출력(47~53)
```

## React 실습 칸의 Tailwind

React와 Next.js 칸(84~)의 클래스는 `engines/practice-tailwind.css`에서 와요. 사이트에는 Tailwind를 설치하지 않고, 진짜 Tailwind로 한 번 만든 CSS를 레포에 둬요. 교안, 슬라이드, 확인 문제, 실습 칸에 나온 이름과 그 옆의 값(`p-4`를 배웠으면 `p-5`도)이 들어 있어요.

`practice-check.mjs`는 교안에 적힌 클래스가 이 CSS에 있는지도 봐요. 없는 이름이 나오면 Tailwind가 깔린 앱 폴더를 주고 다시 만들어요.

```bash
node scripts/practice/tailwind.mjs ~/my-cafe
```

직접 만든 CSS의 이름이거나 일부러 틀리게 적은 이름이면 `scripts/practice/tailwind.mjs`의 `NOT_TAILWIND`에 적어요.

## 수업 출력과 대조하기

`npm run build` 뒤 `postbuild`가 `scripts/practice-check.mjs`로 파이썬, SQL 칸을 모두 실행해서 수업 출력과 견줘요. 다른 칸에 `diff` 메모가 없으면 빌드가 실패해요. 차이를 읽고 이유를 적을 때는 `node scripts/practice-check.mjs 36 --accept`로 메모 자리를 만든 뒤 문장을 고쳐요. 줄 끝 빈칸과 메모리 주소(`at 0x…`)는 보지 않아요.

## 엔진 파일

`scripts/copy-engines.mjs`가 빌드 전에 `engines/*.mjs`와 npm의 Pyodide 코어, PGlite를 `public/engines/`에 복사해요. CDN 대신 같은 사이트에서 내보내요. 그래서 학교나 회사 망에서 CDN이 막혀도 돌아가고, 엔진 버전은 `package.json`이 정해요. 처음 실행할 때만 받아요(파이썬 약 13MB, SQL 약 16MB). numpy, pandas 같은 패키지도 같은 사이트에 둬요. 빌드할 때 `practice.json`의 `packages`와 그 패키지가 기대는 패키지를 Pyodide 공식 CDN에서 `site/.pyodide-packages/`에 한 번 받아 두고, 잠금 파일(`pyodide-lock.json`)의 sha256과 맞는지 본 뒤 복사해요.

CDN(`cdn.jsdelivr.net`)이 막힌 곳에서는 패키지를 받지 못해도 경고만 남기고 빌드를 이어 가요. 그 빌드에서는 패키지를 쓰는 챕터(45)의 칸이 실행되지 않고, `practice-check`도 그 챕터를 건너뛰어요. 받기를 아예 건너뛰려면 `SKIP_PYODIDE_PACKAGES=1 npm run build`로 쳐요. Cloudflare 빌드(`CF_PAGES`)와 CI에서는 꼭 받아야 해서, 받지 못하면 빌드가 멈춰요.
