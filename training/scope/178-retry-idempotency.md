# 178 재시도와 중복 방지 범위

178 `retry-idempotency`(재시도와 중복 방지, FastAPI 3강)는 "답이 안 왔으니 주문이 안 들어갔겠지"가 틀리는 자리를 다뤄요. 새 폴더 `~/retry-lab`에서 파이썬 표준 라이브러리로 만든 주문 서버를 켜고, 주문은 저장됐는데 답만 잃어버리는 장면을 직접 만든 다음 같은 주문을 몇 번 보내도 한 건만 남게 고쳐요. 데이터베이스는 Docker와 데이터베이스 7강의 `my-pg`와 `shop_demo`를 그대로 써요. `~/sports-app`과 `~/http-lab`은 건드리지 않아요.

## 끝나면 할 수 있는 일

- 답이 오지 않은 요청이 어디에서 끊겼는지 손님은 알 수 없다는 것을 말하고, 표를 열어 확인해요.
- `INSERT ... ON CONFLICT`로 같은 값이 다시 와도 한 줄만 남게 하고, `RETURNING`으로 새로 넣었는지 구별해요.
- 주문마다 멱등 키를 붙여 보내고, 같은 키가 다시 오면 처음과 같은 답을, 내용이 다르면 422를 돌려줘요.
- 시간 초과와 503처럼 다시 보내 볼 것과 400처럼 다시 보내도 안 되는 것을 나누고, 기다리는 시간을 늘리고 흔들면서 정한 횟수만 다시 보내요.
- 끝까지 안 된 주문을 `dead_letter` 표에 모으고, 그대로 보낼 것과 고쳐 보낼 것을 나눠 다시 보내요.

## 앞에서 배운 것

- HTTP: `curl`, 메서드, 상태 코드, 요청 헤더, 같은 POST를 두 번 보내면 주문이 둘 생기는 것(FastAPI 2강).
- 파이썬: `try`와 `except`, `json`, `with open`(FastAPI 1강), `import`와 `if __name__ == "__main__":`(파이썬 프로그래밍 17강), 상속(15강).
- SQL: `UNIQUE`와 `NOT NULL`, IDENTITY 번호의 빈칸(SQL 2강), `RETURNING`(1강), `ALTER TABLE ... ADD COLUMN`(7강), `BEGIN`과 `COMMIT`, 창 두 개(8강), psycopg의 `with psycopg.connect(DSN) as conn:`과 `%s`(9강).
- 여기서 처음 나와서 뜻을 적는 것: `ON CONFLICT DO NOTHING`, `DO UPDATE`와 `excluded`, 멱등 키와 `Idempotency-Key` 헤더, `curl --max-time`, `urllib.request`, `uuid.uuid4()`, `time.sleep()`, `random.uniform()`, 상태 코드 408, 422, 429, 503.

## 다루는 것

- 막히는 순서대로: 답만 잃어버려 두 건이 된 주문, `ON CONFLICT` 가장 작은 예제, 창 두 개로 보는 기다림, 멱등 키로 세 번 보내도 한 건, 같은 키에 다른 내용(422)과 키 없음(400), 열 번을 동시에 보내도 한 건.
- 먼저 `SELECT`로 찾아보고 넣는 방법과의 비교. 실제로 동시에 보내면 여러 건이 들어가요.
- 요청 보내는 쪽은 표준 라이브러리 `urllib.request`예요. 파이썬으로 요청을 보내는 것은 처음이고, 새 패키지 없이 시간 초과와 오류 답을 모두 볼 수 있어서 골랐어요.
- 다시 보내기: 답 없음, 5xx, 408, 429만 다시 보내기, 1초에서 두 배씩 늘어나는 한도, 0부터 한도 사이에서 아무 값이나 고르기(AWS 글의 Full Jitter), 네 번에서 끝내기.
- 끝까지 안 된 주문: `dead_letter` 표, `DO UPDATE`로 횟수 쌓기, 내용이 그대로면 같은 키로, 내용을 고쳤으면 새 키로 다시 보내기.

## 다루지 않는 것

- FastAPI로 서버 만들기, 입력 확인, `Depends`로 연결 넘기기, 테스트. 뒤의 FastAPI 강의가 맡아요.
- 메시지 큐(RabbitMQ, SQS, Kafka)의 dead letter queue 설정, 서킷 브레이커, `Retry-After`를 읽어 기다리는 코드, 재시도 라이브러리. 이름이나 까닭만 한 줄로 적어요.
- 격리 수준, 잠금의 원리, `MERGE`, 부분 인덱스에 거는 `ON CONFLICT`.
- 멱등 키를 따로 저장하는 표와 만료시키는 코드. 결제 서비스가 하는 방법만 보여 줘요.
- 문자 보내기처럼 데이터베이스 바깥에서 일어나는 일을 한 번만 하기. 이 방법만으로는 안 된다고 밝혀요.

## 뒤 강의와 맞춘 말

- 이 강의는 FastAPI 3강부터 만드는 서버보다 앞에 있어요. 아직 합치지 않은 131~137강(PR 134)이 들어오면 아래 자리에 링크를 걸 수 있어요. 지금은 그 강의의 내용을 앞서 말하지 않아요.
  - 422를 처음 만나는 자리: 입력을 확인하는 강의와 오류 답을 정하는 강의.
  - `save_order(conn, ...)`: 데이터베이스 연결을 함수에 넘기는 강의.
  - 같은 POST를 두 번 보내면 주문이 둘 생기는 장면: 주문을 받는 강의.
- 131~137강이 먼저 합쳐지고 이 묶음이 그 뒤로 가면 과목 번호(FastAPI 3강)가 바뀌어요. 표지, 해설 제목, 이 파일의 번호를 함께 고쳐요.

## 다음 강의로 넘기는 모양

수강생은 `start/`의 시작 파일 일곱 개를 받아요. `save.py`는 고치고, `send_order.py`에는 `worth_retry`와 `send`를, `send_all.py`에는 `keep`을 적어 넣어요. `order_server.py`, `burst.py`, `resend.py`, `orders.json`은 고치지 않아요. 끝 모양은 `src/`에 있어요. 다음 강의는 이 폴더와 `cafe_order`, `dead_letter` 표를 쓰지 않아요.

## 근거

- 터미널 출력은 2026-12-23 macOS에서 uv 0.14.0, Python 3.14.1, psycopg 3.3.10, curl 8.7.1, PostgreSQL 17.8로 `tools/demo.py`를 실제로 실행했어요. 수강생은 `postgres:18` 컨테이너를 써요. 이 강의에서 쓰는 `ON CONFLICT`, `RETURNING`, `UNIQUE`, 두 창의 기다림은 PostgreSQL 18 문서의 설명과 같게 나왔고, 실습 칸의 SQL은 PostgreSQL 19(PGlite)에서도 같은 결과예요.
- `ON CONFLICT`는 PostgreSQL 18 문서의 INSERT와 Transaction Isolation을, 연결과 트랜잭션은 psycopg 3 문서를, `urlopen`의 `timeout`과 예외는 Python 3.14 문서를, 상태 코드와 `Retry-After`, 멱등 메서드는 RFC 9110(9.2.2, 10.2.3, 15절)과 RFC 6585를 2026-12-23에 확인했어요.
- `Idempotency-Key` 헤더는 2026-12-23에 아직 표준이 아니에요. IETF httpapi 작업 그룹의 초안 `draft-ietf-httpapi-idempotency-key-header-09`(2026-11-21)를 읽었어요.
- 기다리는 시간을 늘리고 흔드는 방법은 AWS Builders' Library의 "Timeouts, retries, and backoff with jitter"와 AWS Architecture Blog의 "Exponential Backoff And Jitter"를 읽었어요. 키를 얼마나 두는지는 Stripe API 문서를 예로 들었어요.
- 해설을 빈 폴더에서 그대로 따라 하는 검사는 Python 3.14.1과 3.15.3에서 했어요.
- 실습 칸은 SQL, 파이썬, 터미널 재생을 섞어요. 칸마다 종류를 다르게 적을 수 있게 사이트의 실습 칸을 조금 고쳤어요.
- Windows는 2026-12-23에 영어 Windows Server 2025의 Git Bash와 PostgreSQL 17로 돌렸어요. 한국어 Windows와 `postgres:18` 컨테이너에서는 돌려 보지 못했어요.
