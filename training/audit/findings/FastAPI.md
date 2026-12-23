# FastAPI 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| 예외 처리, 파일, 타입 힌트 (`training/129-python-errors-files`) | 전부 | 0 | 2 | 5 | 보강 |
| HTTP와 REST 기초 (`training/130-http-rest`) | 전부 | 1 | 2 | 5 | 보강 |

## 예외 처리, 파일, 타입 힌트

`training/129-python-errors-files` · 판정 `보강` · 실행 확인 `전부`

실행 메모: uv 0.14.0, Python 3.15.3(macOS)에서 README 1~10번을 차례로 치고, tools/scenes.py의 41개 장면을 모두 다시 돌려 tools/out.json과 대조했어요. 설치 줄과 폴더 주소 말고는 같았고, 3.14.11에서도 마지막 줄이 같았어요. 10번만 적힌 숫자와 달라요(129-2). Windows에서는 돌리지 않았어요.

공통 문제 표시: R2, R4, R5, R6

### 큼 · 129-1 · `training/129-python-errors-files/README.md:13`

- 원문: `## 학습 목표`
- 문제: 학습 목표가 아홉 가지인데 확인하는 문제도, 직접 고쳐 볼 실습 칸도 없어요. 스스로 답해 보는 곳은 31쪽 실험("w"와 "a") 하나뿐이라 except, raise, JSON, 타입 힌트는 맞게 이해했는지 알 길이 없어요.
- 근거(원문대조): 폴더에 quiz.json과 practice.json이 없어요. site/content/experiments.json의 129 항목은 "w"로 여는 한 장면이에요.
- 고칠 방법: 파트마다 2~3문제를 넣어요(오류가 난 줄 뒤에 무엇이 찍히나, 어느 except로 가나, "w"로 두 번 열면 몇 줄인가). 실습 칸은 Pyodide로 돌아가니 try/except 고치기와 orders.json에 이어 적기 두 칸을 만들어요.
- 작업 크기: 중

### 큼 · 129-2 · `training/129-python-errors-files/README.md:281`

- 원문: `` `main.py`를 두 번 실행하면 두 번째는 3건부터 이어서 세요. ``
- 문제: 실습을 순서대로 하면 8번에서 만든 orders.json에 주문 3건이 이미 들어 있어요. 그 폴더에서 10번을 처음 실행하면 "지금까지 1건"이 아니라 "지금까지 4건"이 나오고, 두 번째는 6건부터예요. 책과 다른 숫자가 나오는데 이유를 말해 주지 않아요.
- 근거(실행): uv 0.14.0, Python 3.15.3에서 README 2~10번을 차례로 실행했어요. 10번 첫 실행: "아메리카노 접수, 지금까지 4건", "모카 접수, 지금까지 5건". 두 번째: 6건, 7건. orders.json을 지우고 실행하면 적힌 대로 1건, 2건이에요.
- 고칠 방법: 10번 첫 줄에 "8번에서 쓴 orders.json을 지우고 시작해요"를 넣어요. 이어서 "지우지 않고 실행하면 몇 건부터일까요?"를 예상 문제로 쓰면 파일에 남는다는 핵심도 확인돼요.
- 작업 크기: 소

### 작음 · 129-4 · `training/129-python-errors-files/README.md:122`

- 원문: `def take(q):`
- 문제: finally가 왜 필요한지 이 예제로는 알 수 없어요. finally를 지우고 print를 try 상자 밖에 그냥 적어도 같은 네 줄이 나와요. 12쪽도 같은 예제예요.
- 근거(실행): 두 모양을 나란히 실행했더니 출력이 같았어요. 잡지 않은 KeyError가 나는 경우에만 달라져서, finally 쪽은 안내가 찍힌 뒤 멈추고 그냥 적은 쪽은 안내 없이 멈췄어요.
- 고칠 방법: 잡지 않은 오류가 나는 호출을 하나 더해 "finally가 없으면 진동벨 안내가 나올까요?"를 예상하게 하고 두 결과를 나란히 보여 줘요.
- 작업 크기: 소

### 작음 · 129-3 · `training/129-python-errors-files/README.md:281`

- 원문: `전체 코드는 31~37쪽과`
- 문제: 10번 실습은 본문에 코드가 없고 쪽과 파일로 안내해요. store.py, main.py, summary.py는 35~37쪽에만 있고, 함께 적은 tools/scenes.py에는 코드가 파이썬 문자열 안에 들어 있어서 그대로 복사해 쓰기 어려워요. 출력에는 summary.py 결과도 빠졌어요.
- 근거(원문대조): 슬라이드 31~34쪽에는 이 코드가 없고 35~37쪽에 있어요. scenes.py의 STORE, X_MAIN, X_SUM은 따옴표 세 개로 감싼 문자열이에요.
- 고칠 방법: 세 파일의 코드를 본문에 넣고 쪽 번호를 35~37로 고쳐요. summary.py의 출력도 적어요.
- 작업 크기: 소

### 작음 · 129-5 · `training/129-python-errors-files/slides/h-none.html:12`

- 원문: `(파이썬 프로그래밍 9강)`
- 문제: 29쪽 아래 상자에서 "프로그래밍 9강)" 줄이 상자 아래 테두리에 걸쳐 보여요.
- 근거(화면): 29쪽 화면을 1920x1080으로 열어 봤어요.
- 고칠 방법: 상자 높이를 한 줄 늘리거나 "(9강)"으로 줄여요.
- 작업 크기: 소

### 작음 · 129-6 · `training/129-python-errors-files/slides/t-finally.html:15`

- 원문: `76 JS 예외 처리의 finally와 같은 일이에요.`
- 문제: 발표자 노트가 강의를 폴더 번호로 불러요. 화면의 다른 곳은 "자바스크립트 10강"처럼 과목과 강 번호로 적어서, 노트를 읽는 수강생은 76이 무엇인지 몰라요. slides/f-open.html:18의 "54 HTML에서 본 UTF-8", slides/j-why.html:13의 "72 자바스크립트에서 배운 JSON"도 같아요.
- 근거(원문대조): 세 줄의 원문을 README 23~27줄의 표기(자바스크립트 10강, 자바스크립트 7강)와 대조했어요.
- 고칠 방법: "자바스크립트 10강", "HTML과 CSS 1강", "자바스크립트 7강"으로 바꿔요.
- 작업 크기: 소

### 작음 · 129-7 · `training/129-python-errors-files/slides/w-big.html:18`

- 원문: `요청으로 JSON이 들어오면 타입 힌트를 붙인 함수가 받고`
- 문제: 7쪽 아래 그림은 {"menu": "라떼", "qty": 2} JSON이 def add_order(menu: str, qty: int)로 바로 들어가는 것처럼 그렸어요. FastAPI에서 이렇게 적으면 JSON 본문이 아니라 주소의 쿼리로 받아서 422 오류가 나요. 다음 강의에서 그대로 따라 하면 막혀요.
- 근거(실행): FastAPI 0.168.4 TestClient로 같은 모양의 함수를 만들어 JSON을 보내니 422, {"type":"missing","loc":["query","menu"]}가 나왔어요. 공식 문서도 int, str 같은 타입은 쿼리로 읽는다고 해요(https://fastapi.tiangolo.com/tutorial/body/, 2026-12-22 확인).
- 고칠 방법: 그림의 함수를 def add_order(order: Order)로 바꾸고 Order는 5파트의 클래스와 이어 줘요. 아니면 요청 칸을 쿼리 주소로 바꿔요.
- 작업 크기: 소

## HTTP와 REST 기초

`training/130-http-rest` · 판정 `보강` · 실행 확인 `전부`

실행 메모: curl 8.7.1, Node 26.14.0, Python 3.15.3에서 README 2~5번과 슬라이드의 오류 장면을 모두 다시 보냈어요. 다른 작업과 겹치지 않게 포트를 5430~5434로 바꿨어요. 연습 서버 파일은 스테이징 주소에서 받아지는 것까지 확인했고, 운영 주소는 아직 404예요. Windows에서는 돌리지 않았어요.

공통 문제 표시: R2, R4, R5, R6

### 심각 · 130-1 · `training/130-http-rest/slides/start.html:14`

- 원문: `uv run cafe_server.py로 켜요. 파이썬 기본 기능만 써서`
- 문제: 3쪽에서 React 13강의 http.server를 8000번에 켜고 POST를 보내 501을 봐요. 5쪽은 그 서버를 끄라는 말 없이 같은 8000번에 연습 서버를 켜요. 따라 하면 OSError로 바로 꺼지는데, 켜기 전에 찍는 "카페 연습 서버를 켰어요"가 먼저 보여서 켜진 줄 알아요. 이어서 curl localhost:8000/menus를 치면 옛 서버가 404를 돌려줘요. 문제 해결 표에도 이 오류가 없어요.
- 근거(실행): 같은 포트에 python -m http.server를 켜 둔 채 cafe_server.py를 실행했어요(포트만 5430번대로 바꿈). "카페 연습 서버를 켰어요" 다음에 "OSError: [Errno 48] Address already in use"가 났고, curl은 "HTTP/1.0 404 File not found", "Server: SimpleHTTP"를 받았어요. cafe_server.py는 서버를 열기 전에 안내 문장을 찍어요.
- 고칠 방법: 5쪽 첫 줄에 "3쪽에서 켠 서버를 Ctrl+C로 꺼요"를 넣고, 문제 해결 표에 Address already in use 줄을 더해요. cafe_server.py는 포트를 연 다음에 안내 문장을 찍게 바꿔요.
- 작업 크기: 소
- 재확인: 심각 그대로. 슬라이드 순서대로 3쪽의 http.server를 켠 채 5쪽 cafe_server.py를 켜니(포트만 18431로 바꿈, 맥, 파이썬 3.13·3.14·3.15) '카페 연습 서버를 켰어요'가 찍힌 뒤 OSError: [Errno 48] Address already in use로 꺼졌고, curl은 옛 서버의 404와 501을 받았어요. 끄라는 말과 이 오류의 해결이 README, 29쪽, 34쪽 표 어디에도 없어요. 다만 README 실습만 처음부터 따라 하면 http.server를 켜지 않아 막히지 않아요.

### 큼 · 130-2 · `training/130-http-rest/README.md:13`

- 원문: `## 학습 목표`
- 문제: 메서드, 상태 코드, 헤더, REST 주소처럼 구별해야 하는 내용이 많은데 문제와 실습 칸이 하나도 없어요. 스스로 답해 보는 곳은 32쪽 실험(POST 두 번) 하나예요.
- 근거(원문대조): 폴더에 quiz.json과 practice.json이 없어요. experiments.json의 130 항목은 POST와 DELETE를 두 번 보내는 장면이에요.
- 고칠 방법: 파트마다 2~3문제(이 응답은 누가 고쳐야 하나, 이 주소에서 경로와 쿼리는 어디인가, 415와 400 고르기)를 넣어요. 실습 칸은 실제로 받은 curl 출력을 보여 주는 재생형으로 만들어요.
- 작업 크기: 중

### 큼 · 130-3 · `training/130-http-rest/slides/x_twice.html:8`

- 원문: `같은 PATCH를 두 번 보내면 두 번 다 완료라서 결과가 같아요.`
- 문제: 32쪽 표는 PATCH를 "다시 보내도 괜찮아요"로 묶고, 실험의 풀이도 "그래서 PATCH는 다시 보내도 괜찮고"라고 일반 규칙처럼 말해요. status를 완료로 바꾸는 이 예제에서만 맞는 말이에요. 수량을 1 늘리는 PATCH라면 두 번 보낼 때 2가 늘어요. 반대로 두 번 보내도 되는 PUT은 표에 없어요.
- 근거(공식문서): RFC 9110 9.2.2는 PUT, DELETE와 안전한 메서드만 멱등이라고 정하고, RFC 5789 2절은 PATCH가 멱등이 아니라고 적어요(https://www.rfc-editor.org/rfc/rfc9110.txt, https://www.rfc-editor.org/rfc/rfc5789.txt, 2026-12-22 확인). experiments.json:3628에도 같은 문장이 있어요. 이 서버에서 status를 완료로 바꾸는 PATCH를 두 번 보내니 두 번 다 200에 같은 주문이 왔어요.
- 고칠 방법: "이 PATCH는 값을 정해 주는 요청이라 두 번 보내도 같아요. 1 늘리기처럼 지금 값에 더하는 PATCH는 달라져요"로 고치고, 표에 PUT 줄을 더해요. 실험 풀이도 맞춰요.
- 작업 크기: 소

### 작음 · 130-4 · `training/130-http-rest/README.md:197`

- 원문: `/orders/1`
- 문제: 실습 3번에서 이미 주문을 만들었으면 5번의 fetch는 /orders/2와 id: 2를 돌려줘요. 출력에는 1로 적혀 있고, 아래 설명은 "서버를 켠 뒤 처음 만든 주문부터 1"이라고만 해서 내 화면의 2가 맞는지 바로 알기 어려워요.
- 근거(실행): README 2~5번을 한 서버에서 차례로 실행했더니 5번은 "/orders/2", "{ id: 2, menuId: 3, qty: 1, status: '접수' }"였어요.
- 고칠 방법: 출력을 2로 바꾸거나 "앞에서 주문을 하나 만들었다면 2가 나와요"를 덧붙여요.
- 작업 크기: 소

### 작음 · 130-5 · `training/130-http-rest/cafe_server.py:1`

- 원문: `105 HTTP와 REST 기초에서 쓰는 연습용 카페 서버예요.`
- 문제: 수강생이 내려받는 파일 첫 줄에 옛 번호 105가 남아 있어요. 지금 105는 Next.js 강의예요.
- 근거(원문대조): 폴더 번호는 130이고 training/105-next-action-state가 따로 있어요.
- 고칠 방법: "FastAPI 2강 HTTP와 REST 기초"로 바꿔요.
- 작업 크기: 소

### 작음 · 130-8 · `training/130-http-rest/slides/cover.html:12`

- 원문: `201 Created`
- 문제: 표지 그림에서 201 Created가 적힌 점선 화살표의 머리가 손님이 아니라 서버 쪽을 가리켜요. 응답이 돌아온다는 뜻과 반대로 보여요.
- 근거(화면): 1쪽 화면을 열어 화살표 머리 방향을 확인했어요.
- 고칠 방법: 점선 화살표의 머리를 손님 쪽으로 돌려요.
- 작업 크기: 소

### 작음 · 130-6 · `training/130-http-rest/slides/fetch.html:4`

- 원문: `http-lab › node › main.js`
- 문제: 슬라이드의 편집기 경로는 http-lab 안의 node 폴더인데 README는 ~/http-lab에 바로 main.js를 만들라고 해요. node 폴더를 만드는 단계는 어디에도 없어요. slides/e_body.html:5, 9와 slides/e_404.html:4도 같아요.
- 근거(원문대조): README:177 "~/http-lab에 main.js를 만들고"와 슬라이드 경로 표시를 대조했어요.
- 고칠 방법: 슬라이드 경로를 http-lab › main.js로 바꿔요.
- 작업 크기: 소

### 작음 · 130-7 · `training/130-http-rest/slides/who.html:10`

- 원문: `5로 시작하는 번호는 같은 요청을 다시 보내도 그대로예요.`
- 문제: 17쪽 노트대로면 5xx는 다시 보내도 소용없다고 이해해요. 503처럼 잠시 바쁜 서버는 조금 뒤 다시 보내면 되는 경우가 많아요.
- 근거(공식문서): RFC 9110 15.6.4는 503을 일시적인 과부하나 점검으로 잠깐 처리하지 못하는 상태로 설명하고 Retry-After를 둘 수 있다고 해요(https://www.rfc-editor.org/rfc/rfc9110.txt, 2026-12-22 확인).
- 고칠 방법: "500은 서버 코드를 고쳐야 하고, 503은 잠시 뒤 다시 보내면 풀릴 수 있어요"로 나눠 적어요.
- 작업 크기: 소
