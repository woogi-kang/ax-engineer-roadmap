# FastAPI 10강 · 재시도와 중복 방지

> 응답을 일부러 늦추는 주문 서버에 같은 주문을 다시 보내서 두 건이 저장되는 상황을 만들어요. 그런 다음 주문마다 겹치지 않는 멱등 키를 붙이고 `INSERT ... ON CONFLICT`로 저장해서, 여러 번 보내도 한 건만 남게 고쳐요. 보내는 프로그램은 응답이 없으면 간격을 늘려 가며 네 번까지 보내요. 그래도 실패한 주문은 `dead_letter` 테이블에 모았다가 원인을 고쳐 다시 보내요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/178-retry-idempotency/retry-idempotency-slides.html) · [PDF 받기](https://axroadmap.com/decks/178-retry-idempotency/retry-idempotency-slides.pdf) | [FastAPI 9강 · React와 Next.js에 붙이기](../137-fastapi-frontend) | [FastAPI 11강 · 파일 나누기와 설정](../189-fastapi-structure) |

<!-- /curriculum:top -->

## 학습 목표

- 응답이 오지 않은 요청이 저장됐는지는 보낸 쪽에서 알 수 없다는 점을 설명하고, 테이블을 조회해 확인해요.
- `INSERT ... ON CONFLICT`로 같은 키를 여러 번 넣어도 한 행만 저장해요.
- 주문마다 멱등 키를 붙이고, 같은 키로 다른 내용이 오면 422로 응답해요.
- 다시 보낼 오류와 멈출 오류를 구별하고, 두 배씩 늘어나는 한도 안에서 기다릴 시간을 무작위로 정해 네 번까지만 보내요.
- 실패한 주문을 `dead_letter` 테이블에 저장하고, 같은 키로 보낼 주문과 새 키로 보낼 주문을 나눠요.

## 시작하기 전에

- FastAPI: `try`와 `except`, `json`([1강](../129-python-errors-files)), 메서드와 상태 코드, `curl`([2강](../130-http-rest)), 422([4강](../132-fastapi-params))
- SQL: `RETURNING`([1강](../36-sql-basics)), `UNIQUE`([2강](../37-sql-constraints)), `BEGIN`과 `COMMIT`([8강](../43-sql-transaction)), psycopg([9강](../44-python-postgres))
- 파이썬 프로그래밍: `import`와 `if __name__ == "__main__":`([17강](../28-python-modules))
- 컨테이너 `my-pg`(비밀번호 `cafe1234`)와 데이터베이스 `shop_demo`([Docker와 데이터베이스 7강](../35-docker-cli), SQL 1강)

SQL 9강의 `sports-app`과 FastAPI 9강까지 만든 `shop-api`는 그대로 두고 새 폴더에서 실습해요. 주문 서버는 응답을 일부러 늦추거나 503을 보내야 해서, 파이썬 표준 라이브러리로 미리 만들어 뒀어요. Windows에서는 Git Bash에 명령을 입력하세요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–2 | 표지, 오늘의 순서 |
| 1. 응답이 오지 않은 주문 | 3–7 | 요청이 끊기는 세 가지 경우, 사용할 파일과 테이블, 터미널 세 개, 두 건이 된 주문 |
| 2. ON CONFLICT | 8–13 | `UNIQUE` 오류, `DO NOTHING`, `RETURNING`, 중간에 비는 번호, 창 두 개로 동시에 넣기, `UNIQUE`가 없는 열의 오류 |
| 3. 멱등 키 | 14–20 | 키와 헤더, `save.py`, 세 번 보내도 한 건, 422와 400, 열 번을 동시에 보내기, `SELECT`를 먼저 하는 코드, 키를 새로 만드는 실수 |
| 4. 기다렸다 다시 보내기 | 21–28 | `urlopen`, 결과 세 가지, 다시 보낼 오류 고르기, `send`, 두 배씩 늘리는 한도, 무작위 대기, 멈추는 조건 |
| 5. 실패한 주문 모아 두기 | 29–35 | `dead_letter` 테이블, `DO UPDATE`, `send_all.py`, 같은 키와 새 키, `resend.py` |
| 6. 실제 서비스에서 쓸 때 | 36–37 | 결제 서비스의 멱등 키, 이 방법으로 막지 못하는 중복 |
| 정리 | 38–39 | 오류 해결 표, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3~4쪽)

고객센터에 "한 번 주문했는데 두 번 결제됐어요"라는 문의가 들어왔어요. 고객은 스프링노트 두 개를 담고 결제 버튼을 눌렀는데, 화면에 "응답이 오지 않았어요. 다시 시도해 주세요."가 나와서 버튼을 한 번 더 눌렀다고 해요.

주문 테이블을 조회하니 똑같은 주문이 두 건 있었어요. 첫 번째 요청도 저장을 마쳤지만, 응답이 고객에게 돌아가기 전에 연결이 끊긴 거예요. 고객은 9,000원짜리 주문을 한 번 했다고 생각하는데 18,000원이 청구됐어요.

### 배우는 내용 (5~7쪽)

첫 주문이 저장됐는지 모르는 상태에서 다시 보내도 한 건만 저장되게 만들어요. 응답이 없을 때 요청을 다시 보내는 것을 재시도(retry)라고 하고, 같은 요청을 여러 번 처리해도 한 번 처리한 것과 결과가 같은 성질을 멱등(idempotent)이라고 해요.

서버와 보내는 프로그램을 모두 고쳐요. 서버의 `save.py`는 같은 주문을 한 번만 저장하고, 보내는 쪽의 `send_order.py`는 같은 키를 붙여 다시 보내요. 재시도부터 넣으면 주문이 더 많이 중복될 수 있어서 서버를 먼저 고쳐요.

### 필요한 이유 (7, 16, 19쪽)

요청이 가다가 끊기면 주문이 저장되지 않고, 저장한 뒤 응답이 오다가 끊기면 주문이 남아 있어요. 보낸 쪽에는 둘 다 응답 없음으로 보여요. 다시 보내지 않으면 주문이 빠질 수 있고, 그대로 다시 보내면 두 건이 될 수 있어요. 아래는 실습 서버에 같은 주문을 보낸 결과예요.

| 보낸 방법 | 저장된 주문 |
| --- | --- |
| 키 없이 두 번 | 2건 |
| 같은 키를 붙여 세 번 | 1건 |
| 열 번을 동시에, `UNIQUE` 없이 `SELECT`로 확인한 뒤 저장 (다섯 번 측정) | 3건, 4건, 3건, 3건, 3건 |
| 열 번을 동시에, `ON CONFLICT`로 저장 (다섯 번 측정) | 모두 1건 |

### 같은 키를 한 번만 저장하기 (8~13쪽)

키를 저장할 `idem_key` 열에 `UNIQUE`를 걸면 같은 값을 두 번 넣을 수 없어요. 다만 두 번째 `INSERT`가 오류로 끝나서, 응답을 못 받아 다시 보낸 고객이 이번에는 오류를 받아요. 문장 끝에 `ON CONFLICT (idem_key) DO NOTHING`을 추가하면 키가 겹칠 때 오류 없이 저장을 건너뛰어요. `RETURNING id`까지 붙이면 실제로 저장한 행만 반환하므로, 한 행이 나오면 새 주문이고 0행이면 이미 저장한 주문이에요.

두 요청이 같은 키를 동시에 넣으면, 뒤에 온 요청은 먼저 온 요청의 트랜잭션이 끝날 때까지 기다려요. 먼저 온 요청이 `COMMIT`하면 뒤에 온 요청은 저장되지 않고 0행으로 끝나고, `ROLLBACK`하면 뒤에 온 요청이 저장돼요. 반면 `SELECT`로 확인한 다음 `INSERT`하는 코드는 여러 요청이 동시에 0행을 받고 각자 저장해서 3건이나 4건이 됐어요.

### 멱등 키로 같은 주문 구별하기 (14~20쪽)

상품과 수량이 같다고 같은 주문으로 볼 수는 없어요. 두 고객이 똑같이 스프링노트를 두 개씩 살 수도 있기 때문이에요. 그래서 주문마다 겹치지 않는 값을 하나 만들어 요청 헤더 `Idempotency-Key`에 적고, 이 값을 멱등 키라고 불러요. 서버는 키와 내용을 확인해 아래처럼 응답해요.

```mermaid
flowchart TB
    R["POST /orders<br/>Idempotency-Key"] -->|"키 없음"| E1["400"]
    R -->|"키 있음"| I["INSERT ...<br/>ON CONFLICT"]:::hot
    I -->|"새로 저장"| A["201<br/>새 주문 번호"]
    I -->|"0행"| S["SELECT로<br/>처음 주문 조회"]
    S -->|"내용이 같음"| B["201<br/>처음 주문 번호"]
    S -->|"내용이 다름"| E2["422"]
```

키는 주문이 생겼을 때 보내는 쪽에서 한 번만 만들고, 다시 보낼 때도 그대로 써요. 반복문 안에서 키를 만들면 보낼 때마다 값이 바뀌어서 서버가 모두 새 주문으로 저장해요(20쪽).

HTTP 표준에서 PUT과 DELETE는 멱등이지만 POST는 아니에요. `Idempotency-Key`는 결제 서비스들이 먼저 쓰던 헤더예요. 2026-12-23에는 아직 표준이 아니고, 인터넷 표준을 정하는 IETF의 초안 9판까지 나와 있어요. 이 강의에서 쓰는 422와 400은 그 초안이 권하는 상태 코드예요.

### 다시 보낼 오류와 대기 시간 정하기 (21~28쪽)

시간이 지나면 해결될 수 있는 오류일 때만 다시 보내요. 응답이 없거나, 서버가 바쁘거나(503을 비롯한 5xx), 요청이 늦게 도착했거나(408), 너무 자주 보냈을 때(429)예요. 400은 주문 내용이, 422는 키가 잘못됐다는 뜻이라 그대로 보내면 결과가 같아요. 키가 없는 POST는 다시 보낼 만한 오류를 받았더라도 두 건이 저장될 수 있으니 다시 보내지 마세요.

바로 다시 보내면 이미 바쁜 서버에 요청이 더 쌓이므로, 기다리는 한도를 1초, 2초, 4초로 두 배씩 늘려요. 하지만 모두 한도만큼 똑같이 기다리면 요청이 또 몰려요. 고객 20명의 앱이 같은 순간에 503을 받았다면 1초 뒤에 요청 20건이 다시 한꺼번에 도착해요. `random.uniform(0, wait)`로 0초부터 한도 사이의 시간을 무작위로 정하면 요청이 흩어져서, 26쪽의 계산에서는 가장 몰린 0.25초의 요청이 20건에서 9건으로 줄었어요.

### 실패한 주문 모아 두기 (29~35쪽)

네 번 보내도 실패했거나 400처럼 바로 멈춘 주문은 키, 내용, 이유, 보낸 횟수를 `dead_letter` 테이블에 저장해요. 다시 보낼 때는 저장한 이유를 보고 키를 정해요.

응답이 없었거나 503을 받은 주문은 이미 저장됐을 수도 있으니 같은 키로 그대로 보내요. 400을 받은 주문은 내용을 고쳐야 하고, 고치면 처음 것과 다른 주문이므로 새 키를 붙여요. 422를 받은 주문은 다른 주문에 쓴 키를 붙인 것이니 내용은 그대로 두고 키만 새로 만들어요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 요청이 끝날 때까지 버튼 막기 | 화면 코드만 고쳐서 빠르게 두 번 누르는 일을 막아요 | 응답이 없으면 버튼을 다시 열어야 해서 중복을 막지 못해요 |
| `SELECT`로 확인한 뒤 저장 | 요청이 하나씩 올 때는 한 건만 저장되고, `ON CONFLICT` 문법을 몰라도 쓸 수 있어요 | 동시에 열 번 보내면 3~4건이 저장됐어요. `UNIQUE`를 걸면 한 건만 남지만 열 번 가운데 1~2번은 500을 받았어요 |
| 멱등 키와 `ON CONFLICT` | 동시에 열 번 보내도 한 건만 저장되고 모두 201을 받아요 | 키 열이 필요하고, 보내는 쪽도 키를 만들어 보관해야 해요. 저장하지 못한 요청도 주문 번호를 하나씩 써서 중간 번호가 비어요 |

`ON CONFLICT`는 테이블에 중복으로 저장되는 일만 막아요. 저장한 다음 카드 결제를 요청하거나 문자를 보내는 코드는 같은 주문이 다시 오면 또 실행될 수 있어요. 상대 서비스도 멱등 키를 받으면 우리 키를 함께 보내고, 받지 않으면 문자 보내기 같은 할 일을 주문과 함께 테이블에 저장해 뒀다가 다른 프로그램이 처리하게 해요(37쪽).

### 선택 기준 (23, 36쪽)

- 주문, 결제, 예약, 쿠폰 발급처럼 두 번 처리되면 안 되는 POST에는 멱등 키를 써요.
- 조회하는 GET이나 정한 값으로 바꾸는 PUT은 여러 번 보내도 결과가 같아서 키가 없어도 돼요.
- 재시도는 응답 없음, 5xx, 408, 429에만 넣고 횟수를 정해요. 고객이 화면에서 기다리는 요청이면 횟수를 줄이고, 밤에 자동으로 실행하는 프로그램이면 늘려요.
- 다른 회사의 API에 다시 보낼 때는 키를 얼마나 보관하는지 문서에서 확인해요. Stripe는 적어도 24시간이 지난 키를 지우고, 지운 뒤에 같은 키가 오면 새 요청으로 처리해요.

## 실습

[시작 파일](./start/)을 받아 고쳐요. 완성한 코드는 [src/](./src/)에 있어요.

### 1. 폴더와 테이블 준비하기

```bash
cd ~
uv init --no-package retry-lab
cd retry-lab
uv add "psycopg[binary]"
```

받은 시작 파일 일곱 개를 모두 `retry-lab` 폴더에 넣고 VS Code로 폴더를 열어요. 터미널을 하나 더 열어 psql로 접속하고, 실습이 끝날 때까지 켜 둬요.

```bash
docker start my-pg
docker exec -it my-pg psql -U postgres -d shop_demo
```

```sql
CREATE TABLE shop_order (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id INTEGER NOT NULL,
    qty INTEGER NOT NULL CHECK (qty > 0)
);
```

### 2. 응답이 오지 않는 상황 만들기

터미널을 하나 더 열어 `cd ~/retry-lab`으로 이동하고 `uv run order_server.py slow 1`로 서버를 켜요. `slow 1`로 실행하면 처음 한 번은 주문을 저장한 뒤 3초 늦게 응답해요.

처음 터미널에서 아래 명령을 두 번 실행해 같은 주문을 보내요. `--max-time 1`은 응답을 1초까지만 기다리는 옵션이에요.

```bash
curl --max-time 1 localhost:8000/orders --json '{"productId": 1, "qty": 2}'
```

```
curl: (28) Operation timed out after 1003 milliseconds with 0 bytes received
{"id": 2, "productId": 1, "qty": 2}
```

첫 번째 주문은 오류로 끝났어요. 테이블에는 몇 건이 있을지 예상해 보고, psql에서 `SELECT * FROM shop_order;`를 실행해요. 1번과 2번, 내용이 똑같은 주문이 두 건 있어요. 첫 번째 주문도 저장됐고 응답만 오지 않은 거예요. 서버 터미널에도 첫 번째 주문을 저장하고 201을 기록한 줄이 있어요.

### 3. ON CONFLICT 연습하기

psql에서 테이블을 비우고 키를 저장할 열을 추가한 다음, 같은 키를 두 번 넣어요.

```sql
TRUNCATE shop_order RESTART IDENTITY;
ALTER TABLE shop_order ADD COLUMN idem_key TEXT NOT NULL UNIQUE;
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-1', 1, 2);
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-1', 1, 2);
```

첫 번째는 `INSERT 0 1`이 나오고, 두 번째는 `UNIQUE` 때문에 `duplicate key value violates unique constraint` 오류로 끝나요. 이번에는 끝에 `ON CONFLICT`를 붙여 실행하고, 키를 `'k-2'`로 바꿔 한 번 더 실행해요.

```sql
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-1', 1, 2)
ON CONFLICT (idem_key) DO NOTHING;
```

`k-1`의 결과는 `INSERT 0 0`, `k-2`는 `INSERT 0 1`이에요. 마지막 숫자가 실제로 저장한 행의 수라서, 키가 겹치면 오류 없이 0이 나와요. `k-2`를 넣은 문장의 `DO NOTHING` 뒤에 `RETURNING id`를 붙여 다시 실행하면 `(0 rows)`가 나와요. 키를 `'k-3'`으로 바꾸면 새 번호 `6`이 나와요. 저장하지 못한 `INSERT`도 번호를 하나씩 썼기 때문에 `3`이 아니에요.

이제 창 두 개에서 같은 키를 동시에 넣어요. 터미널을 하나 더 열어 psql로 접속하고 아래 순서대로 실행해요. 창 1에서 `COMMIT`을 실행하기 전까지 창 2에는 결과가 나오지 않아요.

| 순서 | 창 1 | 창 2 |
| :---: | --- | --- |
| 1 | `BEGIN;` | |
| 2 | `INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-5', 1, 2);` | |
| 3 | | `INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-5', 1, 2) ON CONFLICT (idem_key) DO NOTHING;` |
| 4 | `COMMIT;` | `INSERT 0 0`이 나와요 |

키를 `k-6`으로 바꾸고 4번에서 `ROLLBACK;`을 실행하면 창 2에 `INSERT 0 1`이 나와요. 확인했으면 창 2는 `\q`로 닫아요.

### 4. 같은 키는 한 번만 저장하기

`save.py`의 내용을 모두 지우고 아래 코드로 바꿔요. 실습 2번처럼 주문이 두 건 저장되는 일은 `ON CONFLICT (idem_key) DO NOTHING`이 막아요.

```python
def save_order(conn, key, product_id, qty):
    """주문을 저장하고 (상태 코드, 응답 본문)을 반환해요. 같은 키는 한 번만 저장해요."""
    if not key:
        return 400, {"error": "Idempotency-Key가 빠졌어요"}
    row = conn.execute(
        """
        INSERT INTO shop_order (idem_key, product_id, qty)
        VALUES (%s, %s, %s)
        ON CONFLICT (idem_key) DO NOTHING
        RETURNING id
        """,
        (key, product_id, qty),
    ).fetchone()
    if row is None:
        row = conn.execute(
            "SELECT id, product_id, qty FROM shop_order WHERE idem_key = %s", (key,)
        ).fetchone()
        if (row[1], row[2]) != (product_id, qty):
            return 422, {"error": "이 키로 받은 주문과 내용이 달라요"}
    return 201, {"id": row[0], "productId": product_id, "qty": qty}
```

psql에서 `TRUNCATE shop_order RESTART IDENTITY;`로 테이블을 비워요. 서버는 시작할 때 `save.py`를 읽으므로 Ctrl+C로 끄고 `uv run order_server.py slow 2`로 다시 켜요. 아래에서 첫 번째 명령은 세 번, 나머지는 한 번씩 실행해요. 두 번째 명령은 같은 키로 수량만 바꾼 주문이고, 세 번째 명령에는 키가 없어요.

```bash
curl --max-time 1 localhost:8000/orders -H 'Idempotency-Key: "lab-1"' --json '{"productId": 1, "qty": 2}'
curl localhost:8000/orders -H 'Idempotency-Key: "lab-1"' --json '{"productId": 1, "qty": 5}'
curl localhost:8000/orders --json '{"productId": 1, "qty": 2}'
uv run burst.py
```

```
curl: (28) Operation timed out after 1011 milliseconds with 0 bytes received
curl: (28) Operation timed out after 1002 milliseconds with 0 bytes received
{"id": 1, "productId": 1, "qty": 2}
{"error": "이 키로 받은 주문과 내용이 달라요"}
{"error": "Idempotency-Key가 빠졌어요"}
201 답 10번, 주문 번호 [6]
```

처음 두 번은 응답을 받지 못했지만, 세 번째에는 처음 저장한 주문의 번호 1을 받았어요. `burst.py`는 같은 주문 열 개를 동시에 보내는 프로그램이고, 열 번 모두 201과 같은 번호를 받았어요. psql에서 테이블을 조회하면 `lab-1`과 `burst-1`이 한 행씩 있어요. `burst-1`의 번호는 실행할 때마다 다를 수 있어요.

### 5. 기다렸다 다시 보내기

받은 `send_order.py`는 주문을 한 번만 보내요. 서버를 끄고 `uv run order_server.py busy 2`로 다시 켜요. 이렇게 실행하면 처음 두 번은 주문을 저장하지 않고 503을 보내요. 명령 터미널에서 `uv run send_order.py`를 실행하면 `(503, '{"error": "지금은 바빠요"}')`를 출력하고 바로 끝나요. 다시 보내도록 `if __name__` 줄 위에 함수 두 개를 추가하고, 맨 아래 `print(post_order(...))` 줄을 `send(key, {"productId": 1, "qty": 2})`로 바꿔요.

```python
def worth_retry(status):
    """다시 보내 볼 만한 결과면 True를 반환해요."""
    return status is None or status >= 500 or status in (408, 429)


def send(key, order, tries=4):
    """성공할 때까지 다시 보내고 (상태 코드, 응답 본문, 보낸 횟수)를 반환해요. tries번까지만 보내요."""
    wait = 1
    for n in range(1, tries + 1):
        status, text = post_order(key, order)
        print(f"  {n}번째: {status} {text}")
        if n == tries or not worth_retry(status):
            return status, text, n
        pause = random.uniform(0, wait)
        print(f"  {pause:.1f}초 기다려요 (길어야 {wait}초)")
        time.sleep(pause)
        wait = wait * 2
```

서버를 `busy 2`로 다시 켜고 실행하면 세 번째에 저장돼요.

```
키: 408d9987-3e09-46e1-b277-4a5986ca85dd
  1번째: 503 {"error": "지금은 바빠요"}
  1.0초 기다려요 (길어야 1초)
  2번째: 503 {"error": "지금은 바빠요"}
  0.9초 기다려요 (길어야 2초)
  3번째: 201 {"id": 2, "productId": 1, "qty": 2}
```

맨 아래 `productId`를 `9`로 바꿔 실행하면 400을 받은 뒤 다시 보내지 않고 끝나요. `1`로 되돌린 다음 서버를 끄고 실행하면 `Connection refused`가 네 번 나오고 멈춰요. 키, 기다린 시간, 주문 번호는 실행할 때마다 달라요. Windows에서는 `Connection refused` 대신 `timed out`이 나올 수 있어요. `None`이 네 번 나오면 결과가 같은 거예요.

### 6. 실패한 주문을 모아 다시 보내기

psql에서 `shop_order`를 비우고, 실패한 주문을 저장할 테이블을 만들어요.

```sql
TRUNCATE shop_order RESTART IDENTITY;
CREATE TABLE dead_letter (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    idem_key TEXT NOT NULL UNIQUE,
    body TEXT NOT NULL,
    reason TEXT NOT NULL,
    tries INTEGER NOT NULL,
    resent_at TIMESTAMPTZ
);
```

`send_all.py`는 `orders.json`의 주문을 차례로 보내고, 201을 받지 못한 주문을 `keep` 함수에 넘겨요. `# 실습 6번`으로 시작하는 주석을 지우고 그 자리에 `keep`을 적어요.

```python
def keep(key, order, reason, tries):
    """201을 받지 못한 주문을 dead_letter 테이블에 남겨요. 같은 키가 이미 있으면 이유와 횟수만 고쳐요."""
    with psycopg.connect(DSN) as conn:
        conn.execute(
            """
            INSERT INTO dead_letter (idem_key, body, reason, tries)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (idem_key) DO UPDATE
            SET reason = excluded.reason, tries = dead_letter.tries + excluded.tries
            """,
            (key, json.dumps(order), reason, tries),
        )
```

서버를 `uv run order_server.py slow 4`로 다시 켜고 `uv run send_all.py`를 실행해요. 첫째 주문은 네 번 모두 응답을 받지 못해요. 실행이 끝나면 psql에서 `SELECT id, idem_key, body, reason, tries FROM dead_letter;`로 실패한 주문을 조회해요.

```
 id | idem_key |            body            |               reason               | tries
----+----------+----------------------------+------------------------------------+-------
  1 | k1-0001  | {"productId": 1, "qty": 2} | None 답을 못 받았어요: timed out   |     4
  2 | k1-0002  | {"productId": 9, "qty": 1} | 400 {"error": "9번 상품은 없어요"} |     1
(2 rows)
```

`SELECT * FROM shop_order;`도 실행해요. `k1-0003`과 함께 `k1-0001`이 있어요. 보내는 쪽에는 실패로 기록됐지만 서버는 첫 번째 요청에서 저장을 마쳤어요. 새 키로 다시 보내면 두 건이 되므로, `resend.py`는 `dead_letter`에 저장해 둔 키를 그대로 써요. 서버를 `uv run order_server.py`로 다시 켜고 `uv run resend.py`를 실행해요. 첫째 주문은 201과 함께 처음 저장한 번호 1을 받아요. 둘째 주문은 상품 번호가 여전히 9라서 또 400이에요. 상품을 고치면 다른 주문이 되니 키도 함께 바꿔요.

```sql
UPDATE dead_letter
SET body = '{"productId": 4, "qty": 1}', idem_key = 'k1-0002-2'
WHERE id = 2 RETURNING idem_key, body;
```

`uv run resend.py`를 다시 실행하고 `SELECT * FROM shop_order ORDER BY id;`로 확인해요. 주문 세 개가 한 행씩 있어요.

### 7. 한 번 더 보냈을 때의 결과 예상하기

이 상태에서 `uv run send_all.py`를 한 번 더 실행하면 `shop_order`와 `dead_letter`는 각각 몇 행이 될까요? 먼저 예상해 보고 실행하세요.

<details>
<summary>답 보기</summary>

`shop_order`는 그대로 세 행이에요. `k1-0001`과 `k1-0003`은 이미 저장한 키라서 처음과 같은 주문 번호를 받아요. `dead_letter`는 두 행에서 세 행이 돼요. `orders.json`의 둘째 주문은 아직 9번 상품이라 또 400을 받아요. `dead_letter`에 있던 키는 `k1-0002-2`로 바꿨으니, `k1-0002`는 테이블에 없는 키라 새 행으로 저장돼요. 실패한 주문이 또 쌓이지 않게 하려면 `orders.json`의 주문도 함께 고쳐야 해요.

</details>

실습을 마쳤으면 서버는 Ctrl+C로 끄고 psql은 `\q`로 종료해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `INSERT ... ON CONFLICT (열) DO NOTHING` | `UNIQUE`를 건 열의 값이 겹치면 저장하지 않아요 |
| `INSERT ... ON CONFLICT (열) DO UPDATE SET 열 = excluded.열` | 값이 겹치면 기존 행을 새 값으로 고쳐요 |
| `curl --max-time 1 주소` | 응답을 1초까지만 기다려요 |
| `curl 주소 -H 'Idempotency-Key: "키"' --json '{...}'` | 멱등 키를 붙여 주문을 보내요 |
| `str(uuid.uuid4())` | 겹치지 않는 키를 만들어요 |
| `urlopen(req, timeout=1)` | 요청을 보내고 응답을 1초까지 기다려요 |
| `time.sleep(random.uniform(0, wait))` | 0초부터 `wait`초 사이에서 무작위로 정한 시간만큼 기다려요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `저장하다가 오류가 났어요`, 서버 터미널에 `null value in column "idem_key"` | `save.py`가 예전 코드이거나 서버를 다시 켜지 않았어요 | 실습 4번의 코드로 바꾸고 서버를 껐다 켜요 |
| `there is no unique or exclusion constraint matching the ON CONFLICT specification` | `ON CONFLICT` 괄호에 적은 열에 `UNIQUE`가 없어요 | 실습 3번의 `ALTER TABLE`을 실행했는지 확인해요 |
| 키를 붙였는데 주문이 두 건 저장돼요 | 다시 보낼 때마다 키를 새로 만들어요 | 키를 만드는 코드를 반복문 앞으로 옮겨요 |
| `Connection refused` | 주문 서버가 꺼졌어요 | 서버 터미널을 확인하고 서버를 다시 켜요 |
| 서버 터미널에 `500 OperationalError` | PostgreSQL에 접속하지 못했어요 | `docker start my-pg`를 실행해요 |
| `Address already in use`. Windows에서는 오류 없이 켜지지만, 주문을 보내도 새 서버 터미널에 아무것도 나오지 않아요 | 다른 서버가 8000번 포트를 쓰고 있어요 | `shop-api`처럼 먼저 켠 서버를 찾아 Ctrl+C로 꺼요 |
| psql 맨 아래에 `(END)`만 보이고 SQL이 입력되지 않아요 | 결과가 창보다 넓어서 psql이 `less`로 보여 주고 있어요 | `q`를 눌러 돌아와요 |
| psql에서 `INSERT`를 실행했는데 결과가 나오지 않아요 | 다른 창에서 같은 키를 넣고 `COMMIT`하지 않았어요 | 그 창에서 `COMMIT;`이나 `ROLLBACK;`을 실행해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 방법</summary>

`start/`는 수강생이 받는 시작 파일, `src/`는 완성한 코드, `tools/stages/`는 슬라이드에서 비교하는 코드예요. `tools/demo.py`는 가짜 터미널에서 서버, `curl`, psql을 실제로 실행하고 출력을 `tools/out/`에 저장해요. `tools/practice.py`는 이 출력과 새로 실행한 결과로 실습 칸을 만들어요. 두 스크립트 모두 전용 PostgreSQL이 필요하고, `demo.py`는 8000번 포트도 써요. `tools/jitter.py`는 26쪽 그림의 점을 계산해요. 19쪽의 숫자와 기다린 시간, 키는 실행할 때마다 달라요.

```bash
python3 tools/demo.py /tmp/retry-demo 55999
python3 tools/jitter.py
python3 tools/practice.py 55999
python3 tools/gen.py slides
node ../tools/build_player.js slides retry-idempotency-slides.html
```

출력은 2026-12-23 macOS에서 uv 0.14.0, Python 3.14.1, psycopg 3.3.10, curl 8.7.1, PostgreSQL 17.8로 만들었어요. Python 3.15.3, 영어 Windows Server 2025의 Git Bash(Python 3.15.3, PostgreSQL 17), `postgres:18` 컨테이너(PostgreSQL 18.7, 포트만 바꿔 실습 1번부터 7번까지), 브라우저 실습 칸의 PostgreSQL 19에서도 결과가 같았어요. 한국어 Windows에서는 실행해 보지 못했어요. 확인한 문서(2026-12-23): PostgreSQL 18의 [INSERT](https://www.postgresql.org/docs/18/sql-insert.html)와 [Read Committed](https://www.postgresql.org/docs/18/transaction-iso.html#XACT-READ-COMMITTED), [시퀀스와 ON CONFLICT](https://www.postgresql.org/docs/18/functions-sequence.html), [psycopg 트랜잭션](https://www.psycopg.org/psycopg3/docs/basic/transactions.html), Python 3.14의 [urllib.request](https://docs.python.org/3.14/library/urllib.request.html), RFC 9110의 [멱등 메서드](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)와 [Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3), [RFC 6585의 429](https://www.rfc-editor.org/rfc/rfc6585.html#section-4), [Idempotency-Key 초안 9판](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/), [Stripe의 멱등 키](https://docs.stripe.com/api/idempotent_requests), AWS의 [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)와 [Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/).

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 9강 · React와 Next.js에 붙이기](../137-fastapi-frontend) · [커리큘럼](../README.md) · [다음: FastAPI 11강 · 파일 나누기와 설정 →](../189-fastapi-structure)

<!-- /curriculum:nav -->
