# FastAPI 10강 · 재시도와 중복 방지

> 주문을 보냈는데 답이 오지 않아요. 다시 보냈더니 같은 주문이 두 건이에요. 첫 주문은 저장됐고 답만 사라진 거예요. 이 장면을 직접 만들어 본 다음, 몇 번을 다시 보내도 한 건만 남게 고쳐요. 그래도 안 된 주문은 표에 모아 두고 까닭을 고쳐 다시 보내요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/178-retry-idempotency/retry-idempotency-slides.html) · [PDF 받기](https://axroadmap.com/decks/178-retry-idempotency/retry-idempotency-slides.pdf) | [FastAPI 9강 · React와 Next.js에 붙이기](../137-fastapi-frontend) | [FastAPI 11강 · 파일 나누기와 설정](../189-fastapi-structure) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 답이 오지 않은 주문이 저장됐는지 아닌지 보낸 쪽은 알 수 없다는 것을 말하고, 표를 열어 확인해요.
- `INSERT ... ON CONFLICT`로 같은 값이 또 와도 한 줄만 남겨요.
- 주문마다 멱등 키를 붙이고, 같은 키에 다른 내용이 오면 422로 돌려보내요.
- 다시 보내 볼 오류와 그만둘 오류를 나누고, 기다리는 시간을 늘리고 흔들며 네 번까지만 보내요.
- 끝까지 안 된 주문을 `dead_letter` 표에 모으고, 같은 키로 보낼 것과 새 키로 보낼 것을 나눠요.

## 시작하기 전에

- FastAPI: `try`와 `except`, `json`([1강](../129-python-errors-files)), 메서드와 상태 코드, `curl`([2강](../130-http-rest)), 422([4강](../132-fastapi-params))
- SQL: `RETURNING`([1강](../36-sql-basics)), `UNIQUE`([2강](../37-sql-constraints)), `BEGIN`과 `COMMIT`([8강](../43-sql-transaction)), psycopg([9강](../44-python-postgres))
- 파이썬 프로그래밍: `import`와 `if __name__ == "__main__":`([17강](../28-python-modules))
- 컨테이너 `my-pg`(비밀번호 `cafe1234`)와 데이터베이스 `shop_demo`([Docker와 데이터베이스 7강](../35-docker-cli), SQL 1강)

SQL 9강의 `sports-app`과 FastAPI 9강까지 만든 `shop-api`는 건드리지 않아요. 새 폴더에서 해요. 이번 서버는 답을 일부러 늦추거나 끊을 수 있게 파이썬 표준 라이브러리로 미리 만들어 뒀어요. Windows는 Git Bash에서 명령을 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–2 | 표지, 오늘의 순서 |
| 1. 답만 잃어버린 주문 | 3–7 | 끊어지는 자리 세 곳, 만들 파일과 표, 터미널 세 개, 두 건이 된 주문 |
| 2. ON CONFLICT | 8–13 | `UNIQUE` 오류, `DO NOTHING`, `RETURNING`, 건너뛴 번호, 창 두 개로 보는 기다림, 제약이 없는 열의 오류 |
| 3. 멱등 키 | 14–20 | 키와 헤더, `save.py`, 세 번 보내도 한 건, 422와 400, 열 번을 한꺼번에, 먼저 찾아보고 넣기, 키를 새로 만드는 실수 |
| 4. 기다렸다 다시 하기 | 21–28 | `urlopen`, 결과 세 가지, 다시 보낼 것 고르기, `send`, 두 배씩 늘리기, 흔들기, 멈추는 때 |
| 5. 끝까지 안 된 주문 모으기 | 29–35 | `dead_letter` 표, `DO UPDATE`, `send_all.py`, 같은 키와 새 키, `resend.py` |
| 6. 실제 앱에서는 | 36–37 | 결제 서비스의 멱등 키, 이 방법으로 못 막는 것 |
| 정리 | 38–39 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 답이 안 왔으면 저장도 안 된 것 아닌가요?

아닐 수 있어요. 가는 길에 끊기면 저장되지 않고, 저장한 뒤 돌아오는 길에 끊기면 저장돼 있어요. 보낸 쪽에는 둘 다 "답 없음"으로 보여요. 그래서 다시 보내지 않으면 주문이 빠지고, 그냥 다시 보내면 두 건이 될 수 있어요.

### 멱등 키가 무엇인가요?

주문 하나에 하나씩 붙이는 글자예요. 멱등은 여러 번 해도 한 번 한 것과 결과가 같다는 뜻이에요. HTTP 규격에서 PUT과 DELETE는 원래 멱등이고 POST는 아니에요. POST에 키를 붙이면 서버가 같은 주문이 또 왔다는 것을 알아봐요. 키는 주문이 생겼을 때 보내는 쪽이 한 번 만들고, 다시 보낼 때는 그대로 써요.

키를 담는 `Idempotency-Key` 헤더는 2026-12-23에 아직 표준이 아니에요. IETF의 초안 9판까지 나와 있고, 이름은 결제 서비스들이 먼저 쓰던 것이에요. 이 강의의 422와 400은 초안이 권하는 번호를 따랐어요.

### 먼저 SELECT로 찾아보고 넣으면 안 되나요?

하나씩 보내면 잘 돼요. 같은 순간에 여러 개가 오면 모두 "없다"는 답을 듣고 저마다 넣어요. 같은 주문 열 개를 한꺼번에 보내는 일을 다섯 번 해 보니 3건, 4건, 3건, 3건, 3건이 들어갔어요. `UNIQUE`와 `ON CONFLICT`를 함께 쓰면 찾아보기와 넣기가 한 문장이라 다섯 번 모두 한 건이었어요.

### 어떤 오류에 다시 보내나요?

시간이 지나면 풀릴 일에만 다시 보내요. 답이 없거나, 서버가 바쁘거나(503 같은 5xx), 너무 늦게 닿았거나(408), 너무 자주 보냈을 때(429)예요. 400은 주문 내용이, 422는 키가 틀린 거라 그대로는 몇 번을 보내도 똑같아요. 키가 없는 POST는 이 기준에 맞아도 다시 보내지 않아요.

### 기다리는 시간은 왜 흔드나요?

고객 20명이 같은 순간에 503을 받고 모두 1초 뒤에 다시 보내면, 1초 뒤에 또 20명이 몰려요. 0초부터 한도 사이에서 저마다 다른 시간을 고르면 흩어져서 와요.

### 문자나 결제도 한 번만 가나요?

아니에요. `ON CONFLICT`가 막는 것은 표에 줄이 늘어나는 일이에요. 저장한 다음 문자를 보내거나 카드 결제를 부르는 일은 같은 주문이 다시 오면 또 일어나요. 상대 서비스도 멱등 키를 받으면 우리 키를 같이 보내고, 아니면 할 일을 주문과 함께 표에 적어 두고 꺼내 보내요. 37쪽에서 봐요.

## 실습

[시작 파일](./start/)을 받아 고쳐 가요. 끝난 모양은 [src/](./src/)에 있어요.

### 1. 폴더와 표 준비하기

```bash
cd ~
uv init --no-package retry-lab
cd retry-lab
uv add "psycopg[binary]"
```

받은 시작 파일 일곱 개를 모두 `retry-lab` 폴더에 넣고 VS Code로 폴더를 열어요. 터미널을 하나 더 열어 psql로 들어가요. 이 창은 끝날 때까지 켜 둬요.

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

### 2. 답만 잃어버리기

터미널을 하나 더 열어 `cd ~/retry-lab`으로 가고 `uv run order_server.py slow 1`로 서버를 켜요. `slow 1`은 처음 한 번을 저장한 뒤 3초 늦게 답하라는 뜻이에요.

처음 터미널에서 같은 주문을 두 번 보내요. `--max-time 1`은 1초까지만 기다려요.

```bash
curl --max-time 1 localhost:8000/orders --json '{"productId": 1, "qty": 2}'
curl --max-time 1 localhost:8000/orders --json '{"productId": 1, "qty": 2}'
```

```
curl: (28) Operation timed out after 1003 milliseconds with 0 bytes received
{"id": 2, "productId": 1, "qty": 2}
```

첫 줄은 실패로 보여요. 표에는 몇 건이 있을까요? psql에서 `SELECT * FROM shop_order;`를 쳐요.

```
 id | product_id | qty
----+---------+-----
  1 |       1 |   2
  2 |       1 |   2
(2 rows)
```

두 건이에요. 첫 주문은 저장됐고 답만 못 받았어요. 서버 터미널에도 첫 주문을 저장했다는 줄이 있어요.

### 3. ON CONFLICT 익히기

psql에서 표를 비우고 키를 적을 칸을 더한 다음, 같은 키를 두 번 넣어요.

```sql
TRUNCATE shop_order RESTART IDENTITY;
ALTER TABLE shop_order ADD COLUMN idem_key TEXT NOT NULL UNIQUE;
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-1', 1, 2);
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-1', 1, 2);
```

```
INSERT 0 1
ERROR:  duplicate key value violates unique constraint "shop_order_idem_key_key"
DETAIL:  Key (idem_key)=(k-1) already exists.
```

`UNIQUE`가 두 번째를 막았는데 오류로 끝나요. 문장 끝에 `ON CONFLICT`를 붙여 이미 있는 `k-1`과 처음 오는 `k-2`를 넣어요.

```sql
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-1', 1, 2)
ON CONFLICT (idem_key) DO NOTHING;
INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-2', 1, 2)
ON CONFLICT (idem_key) DO NOTHING;
```

`k-1`은 `INSERT 0 0`, `k-2`는 `INSERT 0 1`이에요. 뒤의 숫자가 정말로 넣은 줄 수라서, 겹치면 오류 대신 0줄이에요. 마지막 문장의 `DO NOTHING` 뒤에 `RETURNING id`를 붙여 한 번 더 치면 `(0 rows)`가 나오고, `'k-3'`으로 바꾸면 새 번호가 나와요. 번호가 `6`인 건 못 넣은 문장도 번호를 하나씩 썼기 때문이에요.

이번에는 창 두 개로 동시에 넣어요. 터미널을 하나 더 열어 psql로 들어가요. 창 1에서 `COMMIT`을 치기 전까지 창 2는 답이 없어요.

| 순서 | 창 1 | 창 2 |
| :---: | --- | --- |
| 1 | `BEGIN;` | |
| 2 | `INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-5', 1, 2);` | |
| 3 | | `INSERT INTO shop_order (idem_key, product_id, qty) VALUES ('k-5', 1, 2) ON CONFLICT (idem_key) DO NOTHING;` |
| 4 | `COMMIT;` | `INSERT 0 0`이 나와요 |

`k-6`으로 바꾸고 4번에서 `ROLLBACK;`을 치면 창 2에 `INSERT 0 1`이 나와요. 다 봤으면 창 2는 `\q`로 닫아요.

### 4. 같은 키는 한 번만 저장하기

`save.py`를 모두 지우고 이렇게 바꿔요. 2단계의 두 건을 한 건으로 만드는 줄은 `ON CONFLICT (idem_key) DO NOTHING`이에요.

```python
def save_order(conn, key, product_id, qty):
    """주문을 저장하고 (상태 코드, 돌려줄 내용)을 돌려줘요. 같은 키는 한 번만 저장해요."""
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

psql에서 `TRUNCATE shop_order RESTART IDENTITY;`로 표를 비워요. 서버는 켤 때 `save.py`를 읽으니까 Ctrl+C로 끄고 `uv run order_server.py slow 2`로 다시 켜요. 같은 주문을 세 번, 같은 키로 다섯 개짜리 주문을 한 번, 키 없이 한 번 보내요.

```bash
curl --max-time 1 localhost:8000/orders -H 'Idempotency-Key: "lab-1"' --json '{"productId": 1, "qty": 2}'
curl --max-time 1 localhost:8000/orders -H 'Idempotency-Key: "lab-1"' --json '{"productId": 1, "qty": 2}'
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

두 번은 답을 못 받았지만 셋째에 처음 주문의 번호 1을 받았어요. `burst.py`는 같은 주문 열 개를 한꺼번에 보내요. psql에서 표를 보면 `lab-1`과 `burst-1`이 한 줄씩 있어요. `burst-1`의 번호는 다를 수 있어요.

### 5. 기다렸다 다시 보내기

받은 `send_order.py`는 주문을 한 번만 보내요. 서버를 `uv run order_server.py busy 2`로 다시 켜요. 처음 두 번은 저장하지 않고 503을 보내는 서버예요. 그리고 `uv run send_order.py`를 돌려요.

```
키: 0a13eea9-5939-47b7-924a-212c616420e7
(503, '{"error": "지금은 바빠요"}')
```

한 번 만에 끝나 버렸어요. `if __name__` 줄 위에 함수 두 개를 더하고, 맨 아래 `print(post_order(...))` 줄을 `send(key, {"productId": 1, "qty": 2})`로 바꿔요.

```python
def worth_retry(status):
    """다시 보내 볼 만하면 True예요."""
    return status is None or status >= 500 or status in (408, 429)


def send(key, order, tries=4):
    """될 때까지 다시 보내고 (상태 코드, 답의 글자, 보낸 횟수)를 돌려줘요. tries번까지만 보내요."""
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

서버를 `busy 2`로 다시 켜고 돌리면 셋째에 들어가요.

```
키: 408d9987-3e09-46e1-b277-4a5986ca85dd
  1번째: 503 {"error": "지금은 바빠요"}
  1.0초 기다려요 (길어야 1초)
  2번째: 503 {"error": "지금은 바빠요"}
  0.9초 기다려요 (길어야 2초)
  3번째: 201 {"id": 2, "productId": 1, "qty": 2}
```

맨 아래 `productId`를 `9`로 바꿔 돌리면 400이라 한 번에 끝나요. `1`로 되돌리고 서버를 끈 다음 돌리면 `Connection refused`가 네 번 나오고 멈춰요. 키와 기다린 시간, 주문 번호는 할 때마다 달라요. Windows에서는 `Connection refused` 대신 `timed out`이 나올 수 있는데, `None`이 네 번이면 같은 결과예요.

### 6. 끝까지 안 된 주문 모으고 다시 보내기

psql에서 표를 비우고, 안 된 주문을 적을 표를 만들어요.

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

`send_all.py`는 `orders.json`의 주문을 차례로 보내고, 안 된 것을 `keep`에 넘겨요. `# 해설 6단계` 줄을 지우고 그 자리에 `keep`을 적어요.

```python
def keep(key, order, reason, tries):
    """끝까지 안 된 주문을 dead_letter 표에 남겨요. 같은 키가 이미 있으면 이유와 횟수만 고쳐요."""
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

서버를 `uv run order_server.py slow 4`로 켜고 `uv run send_all.py`를 돌려요. 첫 주문은 네 번 모두 답을 못 받아요. 끝나면 psql에서 표 두 개를 봐요.

```sql
SELECT id, idem_key, body, reason, tries FROM dead_letter;
SELECT * FROM shop_order;
```

```
 id | idem_key |          body           |               reason               | tries
----+----------+-------------------------+------------------------------------+-------
  1 | k1-0001  | {"productId": 1, "qty": 2} | None 답을 못 받았어요: timed out   |     4
  2 | k1-0002  | {"productId": 9, "qty": 1} | 400 {"error": "9번 상품은 없어요"} |     1
(2 rows)

 id | product_id | qty | idem_key
----+---------+-----+----------
  1 |       1 |   2 | k1-0001
  5 |       3 |   1 | k1-0003
(2 rows)
```

`k1-0001`은 안 된 주문으로 적혀 있는데 `shop_order`에 이미 있어요. 그래서 새 키로 보내면 두 건이 돼요. `resend.py`는 표에 적어 둔 키로 다시 보내요. 서버를 `uv run order_server.py`로 다시 켜고 `uv run resend.py`를 돌려요.

```
dead_letter 1번 k1-0001 {"productId": 1, "qty": 2}
  1번째: 201 {"id": 1, "productId": 1, "qty": 2}
dead_letter 2번 k1-0002 {"productId": 9, "qty": 1}
  1번째: 400 {"error": "9번 상품은 없어요"}
```

첫 주문은 처음 저장한 1번을 받았어요. 둘째는 내용이 틀려서 또 400이에요. 내용을 고치면 다른 주문이니 키도 새로 적어요.

```sql
UPDATE dead_letter
SET body = '{"productId": 4, "qty": 1}', idem_key = 'k1-0002-2'
WHERE id = 2 RETURNING idem_key, body;
```

`uv run resend.py`를 다시 돌리고 `SELECT * FROM shop_order ORDER BY id;`를 쳐요. 주문 세 개가 한 줄씩 있어요.

### 7. 직접 해 보기

지금 `uv run send_all.py`를 한 번 더 돌리면 `shop_order`와 `dead_letter`는 각각 몇 줄이 될까요? 먼저 맞혀 보고 돌려 봐요.

<details>
<summary>답 보기</summary>

`shop_order`는 그대로 세 줄이에요. `k1-0001`과 `k1-0003`은 이미 있는 키라 처음 답을 다시 받아요. `dead_letter`는 두 줄에서 세 줄이 돼요. `orders.json`의 둘째 주문은 아직 9번 상품이라 또 400이고, 표의 키를 `k1-0002-2`로 고쳐 뒀으니 `k1-0002`는 처음 보는 키예요. 고친 주문은 `orders.json`에도 고쳐 적어야 해요.

</details>

끝났으면 서버를 Ctrl+C로 끄고 psql은 `\q`로 나와요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `INSERT ... ON CONFLICT (열) DO NOTHING` | `UNIQUE`를 건 열이 겹치면 넣지 않아요 |
| `INSERT ... ON CONFLICT (열) DO UPDATE SET 열 = excluded.열` | 겹치면 있던 줄을 새 값으로 고쳐요 |
| `curl --max-time 1 주소` | 답을 1초까지만 기다려요 |
| `curl 주소 -H 'Idempotency-Key: "키"' --json '{...}'` | 키를 붙여 보내요 |
| `str(uuid.uuid4())` | 겹치지 않는 키를 만들어요 |
| `urlopen(req, timeout=1)` | 요청을 보내고 1초까지 기다려요 |
| `time.sleep(random.uniform(0, wait))` | 0초부터 `wait`초 사이에서 골라 쉬어요 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `저장하다가 오류가 났어요`, 서버에 `null value in column "idem_key"` | `save.py`가 옛 코드이거나 서버를 다시 켜지 않았어요 | 4단계 코드로 바꾸고 서버를 껐다 켜요 |
| `there is no unique or exclusion constraint matching the ON CONFLICT specification` | 괄호에 적은 열에 `UNIQUE`가 없어요 | 3단계의 `ALTER TABLE`을 했는지 봐요 |
| 키를 붙였는데 주문이 두 건이에요 | 다시 보낼 때마다 키를 새로 만들어요 | 키는 반복문 앞에서 한 번만 만들어요 |
| `Connection refused` | 주문 서버가 꺼졌어요 | 서버 터미널을 봐요 |
| 서버에 `500 OperationalError` | PostgreSQL에 접속하지 못했어요 | `docker start my-pg`를 쳐요 |
| `Address already in use`. Windows는 오류 없이 켜지는데, 주문을 보내도 새 서버 터미널이 조용해요 | 8000번을 다른 서버가 쓰고 있어요 | `shop-api`처럼 앞 강의에서 켠 서버를 Ctrl+C로 꺼요 |
| psql 맨 아래에 `(END)`만 보이고 SQL이 안 쳐져요 | 표가 창보다 넓어서 psql이 `less` 화면으로 열었어요 | `q`를 누르면 돌아와요 |
| psql의 `INSERT`가 답이 없어요 | 다른 창이 같은 키를 넣고 `COMMIT`을 안 했어요 | 그 창에서 `COMMIT;`이나 `ROLLBACK;`을 쳐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`start/`는 수강생이 받는 시작 파일, `src/`는 끝 모양, `tools/stages/`는 슬라이드에서 견주는 코드예요. `tools/demo.py`는 가짜 터미널에서 서버, `curl`, psql을 실제로 돌려 `tools/out/`에 남겨요. `tools/practice.py`는 그 화면과 새로 돌린 결과로 실습 칸을 써요. 둘 다 이 스크립트만 쓰는 PostgreSQL이 있어야 하고, `demo.py`는 8000번 포트도 써요. `tools/jitter.py`는 26쪽 그림의 점을 계산해요. 19쪽의 숫자와 기다린 시간, 키는 돌릴 때마다 달라요.

```bash
python3 tools/demo.py /tmp/retry-demo 55999
python3 tools/jitter.py
python3 tools/practice.py 55999
python3 tools/gen.py slides
node ../tools/build_player.js slides retry-idempotency-slides.html
```

출력은 2026-12-23 macOS에서 uv 0.14.0, Python 3.14.1, psycopg 3.3.10, curl 8.7.1, PostgreSQL 17.8로 만들었어요. Python 3.15.3으로도 실습을 처음부터 따라 해 보니 결과가 같았어요. 영어 Windows Server 2025의 Git Bash에서도 Python 3.15.3과 PostgreSQL 17로 따라 한 결과가 같았어요. `postgres:18` 컨테이너(PostgreSQL 18.7)에서도 1단계부터 7단계까지 포트만 바꿔 따라 했고 결과가 같았어요. 브라우저 실습 칸의 PostgreSQL 19에서도 같은 결과가 나와요. 한국어 Windows에서는 돌려 보지 못했어요.

확인한 문서(2026-12-23): PostgreSQL 18의 [INSERT](https://www.postgresql.org/docs/18/sql-insert.html)와 [Read Committed](https://www.postgresql.org/docs/18/transaction-iso.html#XACT-READ-COMMITTED), [시퀀스와 ON CONFLICT](https://www.postgresql.org/docs/18/functions-sequence.html), [psycopg 트랜잭션](https://www.psycopg.org/psycopg3/docs/basic/transactions.html), Python 3.14의 [urllib.request](https://docs.python.org/3.14/library/urllib.request.html), RFC 9110의 [멱등 메서드](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)와 [Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3), [RFC 6585의 429](https://www.rfc-editor.org/rfc/rfc6585.html#section-4), [Idempotency-Key 초안 9판](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/), [Stripe의 멱등 키](https://docs.stripe.com/api/idempotent_requests), AWS의 [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)와 [Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/).

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 9강 · React와 Next.js에 붙이기](../137-fastapi-frontend) · [커리큘럼](../README.md) · [다음: FastAPI 11강 · 파일 나누기와 설정 →](../189-fastapi-structure)

<!-- /curriculum:nav -->
