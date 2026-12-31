# FastAPI 18강 · 오래 걸리는 일 맡기기

> 주문을 저장한 뒤 영수증 메일을 보내는 작업을 요청 밖으로 옮겨요. 먼저 `BackgroundTasks`로 메일 발송을 응답 뒤로 미루고, 서버를 강제 종료해서 어떤 메일이 사라지는지 확인해요. 그다음에는 보낼 메일을 Redis의 작업 큐에 저장하고, 따로 실행한 작업자 프로그램이 하나씩 꺼내 보내게 바꿔요. 작업자도 일부러 강제 종료해 보면서, 중단된 작업을 다시 처리하고 같은 메일이 두 번 나가지 않게 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/208-fastapi-job-queue/fastapi-job-queue-slides.html) · [PDF 받기](https://axroadmap.com/decks/208-fastapi-job-queue/fastapi-job-queue-slides.pdf) | [FastAPI 17강 · Redis로 캐시와 요청 제한](../207-fastapi-redis) | [FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) |

<!-- /curriculum:top -->

## 학습 목표

- 응답하기 전에 끝내야 하는 일과 응답한 뒤에 해도 되는 일을 구분해요.
- `BackgroundTasks`로 응답을 먼저 보내고, 이 방법으로 충분한 경우와 부족한 경우를 설명해요.
- Redis의 리스트로 작업 큐를 만들고, 따로 실행한 작업자가 작업을 하나씩 꺼내 처리하게 해요.
- 오래 걸리는 요청에는 `202`와 `Location` 헤더로 응답하고, `GET /jobs/번호`로 진행 상태를 보여 줘요.
- 작업자가 강제 종료돼 중단된 작업을 다시 처리하고, 멱등 키로 같은 메일이 두 번 나가는 것을 막아요.

## 시작하기 전에

- FastAPI 17강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행했을 때 테스트 41개가 통과하면 준비가 끝난 거예요. [10강](../178-retry-idempotency)의 멱등 키와 [15강](../205-fastapi-concurrency)의 `httpx2`도 다시 써요.
- `my-pg`와 `my-redis` 컨테이너가 필요해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- 터미널 네 개를 모두 `~/shop-api`에서 열어요. 1번은 쇼핑몰 서버(`uv run fastapi dev`), 2번은 메일 서버(`uv run mail_server.py`), 3번은 `curl`로 요청 보내기, 4번은 작업자(`uv run worker.py`, 실습 4부터)에 써요. Windows에서는 Git Bash 창 네 개를 써요. 이 강의의 화면은 Linux에서 실행한 결과이고, Mac과 Windows에서는 실행해 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 응답이 3초 걸리는 주문 | 3~5 | 메일까지 보내고 응답하는 주문 함수, `receipt.py`, 저장과 메일에 걸린 시간 |
| 2 · 응답한 뒤에 메일 보내기 | 6~10 | `BackgroundTasks`, 강제 종료하면 사라지는 메일, `scope`와 저장 순서, 써도 되는 경우 |
| 3 · Redis에 작업 저장하기 | 11~15 | 큐와 작업자, `LPUSH`와 `BLMOVE`, `jobs.py`, 큐에 저장된 작업 확인 |
| 4 · 작업자로 하나씩 처리하기 | 16~20 | `worker.py`, 터미널 네 개, 대기 시간 0에서 나는 오류, 실패한 이유 저장 |
| 5 · 202로 접수하고 상태 알려 주기 | 21~24 | `202`와 `Location`, `report.py`, 상태 네 가지 |
| 6 · 작업자가 강제 종료됐을 때 | 25~29 | 중단된 작업, 대기 큐로 되돌리기, 두 번 나간 메일, 멱등 키 |
| 7 · 실제 상황 | 30~35 | 작업자 두 개, 큐에 저장하지 못한 주문, 테스트, RQ와 Celery, 남은 과제 |
| 정리 | 36~37 | 오류 해결 표, 일의 성격에 맞는 처리 방법 |

## 핵심 개념

### 실무 상황 (3~5쪽)

주문이 들어오면 고객에게 영수증 메일을 보내기로 하고, 주문을 저장하는 함수 끝에 메일 회사로 요청을 보내는 코드를 추가했어요. 메일은 잘 갔지만, 주문 버튼을 누르면 화면이 멈춘다는 문의가 고객센터에 들어왔어요. 기다리다가 버튼을 한 번 더 누른 고객도 있었어요.

걸린 시간을 재 보니 주문 요청 하나가 3.0초였고, 메일을 빼면 0.02초였어요. 고객에게는 주문이 저장됐다는 응답과 주문 번호만 있으면 되는데, 메일 회사가 메일을 보내고 응답할 때까지 3초를 더 기다리고 있었어요.

### 배우는 내용 (6, 11쪽)

오래 걸리는 일을 응답한 뒤로 미루는 방법은 두 가지예요. FastAPI의 `BackgroundTasks`는 응답을 보낸 뒤 같은 서버에서 함수를 실행해요. 작업 큐를 쓰면 서버는 할 일을 큐에 저장한 뒤 바로 응답하고, 따로 실행한 프로그램이 꺼내서 처리해요. 큐(queue)는 먼저 넣은 것을 먼저 꺼내는 자료 구조이고, 꺼내서 처리하는 프로그램을 작업자(worker)라고 해요. 큐는 17강에서 캐시로 쓴 Redis에 만들어요.

### 필요한 이유 (6~7, 10, 27쪽)

세 방법으로 같은 주문을 처리하면서 응답 시간과 나간 메일 수를 비교했어요.

| | 요청 안에서 바로 보내기 | `BackgroundTasks` | 작업 큐와 작업자 |
| --- | --- | --- | --- |
| 주문 응답 시간 | 3.0초 | 0.02초 | 0.02초 |
| 주문 3건을 넣고 바로 강제 종료했을 때 나간 메일 | 재지 않았어요 | 0통 | 3통 |
| 60명이 동시에 주문했을 때 가장 늦은 응답 | 재지 않았어요 | 3.5초 | 0.5초 |

응답 시간만 보면 `BackgroundTasks`도 충분해요. 하지만 서버를 강제 종료하자 저장된 주문 세 건의 메일이 한 통도 나가지 않았어요. 작업 큐를 쓴 코드에서는 작업자를 강제 종료했다가 다시 실행하자 세 통이 모두 나갔어요. 주문이 몰릴 때도 결과가 달랐어요. `BackgroundTasks`에 넘긴 `def` 함수는 요청을 처리하는 스레드 40개를 함께 써요. 스레드가 모두 메일을 보내고 있으면 뒤에 들어온 주문은 빈 스레드가 생길 때까지 기다려요.

### 주문할 때의 가격 저장하기 (4쪽)

영수증 금액은 고객이 주문할 때의 가격으로 계산해야 해요. `products` 테이블에는 지금 판매하는 가격만 있어서, `products.price`에 수량을 곱하면 상품 가격을 바꾼 뒤에 보낸 영수증의 금액이 달라져요. 4,500원짜리 스프링노트 두 개를 주문한 뒤 가격을 5,000원으로 올리고 영수증을 다시 보냈더니 9,000원이던 금액이 10,000원으로 나왔어요. 그래서 주문을 저장할 때 그때의 가격을 `orders`의 `unit_price` 열에 함께 저장하고, 영수증은 이 값으로 계산해요.

### 응답한 뒤에 실행하기 (6~10쪽)

경로 함수에서 `tasks: BackgroundTasks`를 받고 `tasks.add_task(send_receipt, saved["id"])`처럼 함수 이름과 값을 따로 넘겨요. 괄호를 붙여 `send_receipt(saved["id"])`로 적으면 그 자리에서 함수가 실행돼서 응답이 다시 3초가 돼요.

등록한 작업은 서버 프로세스의 메모리에만 있어요. `Ctrl+C`로 종료하면 서버가 하던 작업을 마치고 꺼지지만, 정전이나 메모리 부족으로 꺼지면 아직 끝나지 않은 작업이 사라져요. 주문이 언제 저장되는지도 확인해야 해요. `Depends(get_conn)`에 `scope="function"`이 없으면 백그라운드 작업이 끝난 다음에야 주문이 저장(commit)돼요. 메일 함수는 새 연결로 주문을 조회하기 때문에, 아직 저장되지 않은 주문을 찾지 못하고 `TypeError`를 내요. 고객은 이미 `201`을 받은 뒤라 메일이 실패한 것을 알 수 없어요.

### 작업 큐로 처리하기 (11~20쪽)

```mermaid
flowchart TB
    S["쇼핑몰 서버<br/>저장하고 바로 응답"] -->|"LPUSH"| Q["대기 큐<br/>jobs:waiting"]:::hot
    Q -->|"BLMOVE"| P["처리 중 목록<br/>jobs:working"]
    P -->|"작업 번호"| W["작업자<br/>메일 보내기"]
```

서버는 작업 번호를 만들고 `job:1` 같은 이름으로 종류, 대상, 상태를 저장한 뒤, 번호를 대기 큐에 넣어요. 작업자는 `BLMOVE`로 번호를 꺼내면서 처리 중 목록으로 옮겨요. 꺼내기와 옮기기가 한 명령이라서 작업자가 도중에 꺼져도 어떤 작업을 처리하고 있었는지 Redis에 남아요. 처리가 끝나면 결과를 저장하고 처리 중 목록에서 번호를 지워요(`LREM`).

메일 회사가 응답하지 않으면 작업자는 상태를 `실패`로 바꾸고 이유를 `result`에 저장한 뒤 다음 작업을 기다려요. 실패한 작업을 다시 시도하는 기능은 이번 코드에 없어요.

### 202로 접수하고 상태 알려 주기 (21~24쪽)

영수증 메일과 달리, 매출 보고서는 요청한 관리자가 나중에 결과를 받아야 해요. `POST /reports`는 작업을 큐에 넣고, 접수했지만 아직 처리하지 않았다는 뜻의 `202 Accepted`로 응답해요. `Location` 헤더에는 `/jobs/8`처럼 상태를 확인할 주소를 넣어요. 이 주소로 요청하면 `기다리는 중`, `하는 중`, `끝`, `실패` 가운데 지금 상태가 와요. 15강의 `GET /reports/sales`는 계산이 끝날 때까지 1.6초가 걸렸고, `POST /reports`는 0.02초 만에 응답했어요. 계산에 걸리는 시간은 줄지 않았지만, 관리자는 응답을 바로 받고 결과는 나중에 조회해요.

### 중단된 작업 다시 처리하기 (25~29쪽)

작업자가 강제 종료되면 번호가 처리 중 목록에 남아요. 다시 실행한 작업자는 대기 큐만 확인하므로 이 번호를 꺼내지 않아요. 그래서 작업자가 시작할 때 `bring_back()`으로 남은 번호를 대기 큐로 되돌려요.

되돌린 작업은 두 번 실행될 수 있어요. 메일이 나간 직후, 응답을 받기 전에 작업자가 꺼지면 다시 실행한 작업자는 메일이 나갔는지 알 수 없어서 처음부터 다시 보내요. 이때 `receipt-24`처럼 주문 번호로 만든 `Idempotency-Key`를 함께 보내면 메일 회사가 같은 키를 확인하고 두 번째 메일은 보내지 않아요. 메일 회사가 이 키를 지원할 때만 쓸 수 있는 방법이에요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `BackgroundTasks` | 코드 몇 줄만 고치면 되고, 따로 실행할 프로그램이 없어요 | 서버가 강제 종료되면 남은 작업이 사라져요. 요청을 처리하는 스레드를 함께 써요 |
| 직접 만든 작업 큐 | 서버나 작업자가 꺼져도 작업이 남고, 상태와 실패한 이유를 조회할 수 있어요 | 작업자를 하나만 실행해야 하고, 같은 작업이 두 번 실행될 수 있어요. Redis는 기본 설정에서 가끔만 디스크에 저장하므로, 실제 서비스에서는 `--appendonly yes` 옵션으로 실행해야 해요 |
| RQ, Celery | 여러 작업자, 재시도, 정해진 시각에 실행하는 기능이 들어 있어요 | 설정을 익혀야 해요. Windows에서는 RQ의 `SimpleWorker`만 쓸 수 있고, Celery는 Windows를 지원하지 않아요 |

### 선택 기준 (10, 34, 37쪽)

- 응답에 들어갈 값을 정하는 일은 요청 안에서 처리해요. 품절 확인과 주문 저장이 여기에 들어가요.
- 방문 기록처럼 금방 끝나고 하나쯤 빠져도 되는 일은 `BackgroundTasks`에 넘겨요.
- 영수증 메일처럼 꼭 처리해야 하거나 매출 보고서처럼 오래 걸리는 일은 작업 큐에 넣어요.
- 작업자를 여러 개 실행하거나 실패한 작업을 자동으로 재시도해야 하면 RQ나 Celery를 써요.

## 실습

### 1. 메일을 보낸 뒤 응답하기

3번 터미널에서 연습용 파일 두 개를 받아요. `mail_server.py`는 메일 회사 역할을 해요. 2초 동안 메일을 만들어 보내고 1초 뒤에 응답해요. `crash.py`는 정전이 난 것처럼 프로그램을 강제 종료해요.

```bash
curl -O "https://axroadmap.com/decks/208-fastapi-job-queue/{mail_server.py,crash.py}"
```

`settings.py`의 `redis_url` 아래에 `mail_url: str = "http://127.0.0.1:9100"`을 추가해요. `.env.example`의 맨 아래에도 `MAIL_URL=http://127.0.0.1:9100`을 적어 둬요. `.env`에 적지 않으면 `settings.py`의 기본값을 써요.

영수증 금액을 주문할 때의 가격으로 계산하도록 `orders` 테이블에 `unit_price` 열을 추가해요. 주문이 이미 있는 테이블에 `NOT NULL` 열을 바로 추가하면 넣을 값이 없어서 오류가 나요. 그래서 빈 열을 먼저 추가하고, 값을 채운 다음 `NOT NULL`을 설정해요. 지난 주문은 당시 가격을 알 수 없어서 지금 가격으로 채워요. 아래 세 줄을 `unit_price.sql`로 저장하고 두 데이터베이스에 한 번씩 실행해요.

```sql
ALTER TABLE orders ADD COLUMN unit_price integer CHECK (unit_price > 0);
UPDATE orders SET unit_price = (SELECT price FROM products WHERE products.id = orders.product_id);
ALTER TABLE orders ALTER COLUMN unit_price SET NOT NULL;
```

```bash
for db in shop_demo shop_test; do docker exec -i my-pg psql -U postgres -d $db < unit_price.sql; done
```

테이블을 새로 만들 때도 이 열이 생기도록 `shop.sql`에서 `orders`의 `qty` 줄 아래에 `unit_price integer NOT NULL CHECK (unit_price > 0),`를 추가해요. `orders.py`의 `create_order`에서는 `INSERT` 문을 `INSERT INTO orders (product_id, user_id, qty, unit_price) VALUES (%s, %s, %s, %s)`로 바꾸고, 그 아래 `execute`에 넘기는 값의 끝에 `product["price"]`를 추가해요. 그다음 `receipt.py`를 새로 만들어요.

```python
import httpx2

from db import connect
from settings import settings

SQL = """
SELECT products.name, orders.qty, orders.unit_price * orders.qty AS total
FROM orders JOIN products ON products.id = orders.product_id
WHERE orders.id = %s
"""


def send_receipt(order_id):
    with connect() as conn:
        order = conn.execute(SQL, (order_id,)).fetchone()
    text = f"{order_id}번 주문 {order['name']} {order['qty']}개 {order['total']}원"
    res = httpx2.post(
        settings.mail_url,
        json={"text": text},
        timeout=10,
    )
    res.raise_for_status()
    return text
```

`orders.py`에서 `from models import …` 줄 아래에 `from receipt import send_receipt`를 추가해요. `create_order`의 마지막 줄에서는 `return`을 `saved =`로 바꾸고, 그 아래에 `conn.commit()`, `send_receipt(saved["id"])`, `return saved`를 한 줄씩 추가해요(3쪽). `send_receipt`는 새 연결로 주문을 조회하므로 먼저 `commit`으로 저장해야 해요.

1번에서 `uv run fastapi dev`, 2번에서 `uv run mail_server.py`를 실행해요. 3번에서는 13강에서 만든 `boss`로 로그인해요. 첫 응답의 `access_token` 값을 `복사한_토큰` 자리에 붙여 넣고, 토큰과 주문 내용을 변수에 저장한 뒤 주문해요.

```bash
curl localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
AUTH="Authorization: Bearer 복사한_토큰"
ORDER='{"productId": 1, "qty": 2}'
curl -w '\n%{time_total}초\n' localhost:8000/orders -H "$AUTH" --json "$ORDER"
```

`-w`는 응답을 받은 뒤 걸린 시간을 출력하는 옵션이에요. 3초쯤 걸리고, 메일 서버에는 `메일을 보냈어요`가 나와요. 이번에는 상품 가격을 5,000원으로 바꾸고 방금 넣은 주문의 영수증을 다시 보내요. `주문_번호`에는 응답에서 받은 `id`를 적어요.

```bash
docker exec my-pg psql -U postgres -d shop_demo -c "UPDATE products SET price = 5000 WHERE id = 1"
uv run python -c "from receipt import send_receipt; print(send_receipt(주문_번호))"
docker exec my-pg psql -U postgres -d shop_demo -c "UPDATE products SET price = 4500 WHERE id = 1"
```

가격을 바꾼 뒤에도 `2번 주문 스프링노트 2개 9000원`처럼 주문할 때의 금액이 나와요. 마지막 명령은 가격을 되돌려요. `uv run pytest`는 실습 7에서 새 테스트 파일을 받은 뒤에 실행하세요. 그 전에 실행하면 테스트용 회원이 데이터베이스에 저장되거나, 테스트에서 만든 주문의 영수증 작업이 실제 큐에 들어가요.

### 2. 응답을 먼저 보내기

`orders.py`에서 세 군데를 고쳐요(6쪽).

1. 첫 줄을 `from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException`으로 바꿔요.
2. `create_order`의 매개변수에서 `order: OrderIn,` 바로 뒤, `user=` 앞에 `tasks: BackgroundTasks,`를 추가해요.
3. 함수 끝의 `conn.commit()`과 `send_receipt(…)` 두 줄을 `tasks.add_task(send_receipt, saved["id"])` 한 줄로 바꿔요. `send_receipt` 뒤에 괄호를 붙이지 마세요.

같은 주문을 다시 보내면 0.1초 안에 응답이 와요. 이번에는 주문 세 건을 넣고 바로 서버를 강제 종료해요. 메일을 만드는 2초 안에 종료해야 하니 두 줄을 한꺼번에 붙여 넣어요.

```bash
for i in 1 2 3; do curl localhost:8000/orders -H "$AUTH" --json "$ORDER"; echo; done
uv run crash.py fastapi
```

메일 서버에 `연결이 끊겨서 보내지 않았어요`가 세 번 나와요. 1번에서 서버를 다시 실행해도 이 메일 세 통은 나가지 않아요.

### 3. 작업을 큐에 넣기

작업을 Redis의 리스트에 저장하는 `jobs.py`를 만들어요. 왼쪽에 넣고 오른쪽에서 꺼내므로 먼저 넣은 작업부터 처리해요.

```python
from redis import Redis

from settings import settings

store = Redis.from_url(settings.redis_url, decode_responses=True)
WAITING = "jobs:waiting"
WORKING = "jobs:working"


def add_job(kind, target=""):
    job_id = store.incr("jobs:last")
    job = {"id": job_id, "kind": kind, "target": target, "status": "기다리는 중"}
    store.hset(f"job:{job_id}", mapping=job)
    store.lpush(WAITING, job_id)
    return job


def find_job(job_id):
    return store.hgetall(f"job:{job_id}")
```

`orders.py`에서 `from receipt import send_receipt`를 지우고, `from db import …` 줄 아래에 `from jobs import add_job`을 추가해요. `add_task`가 있는 줄은 `tasks.add_task(add_job, "receipt", saved["id"])`로 바꿔요. 주문을 두 번 보내고 `docker exec my-redis redis-cli LRANGE jobs:waiting 0 -1`을 실행하면 큐에 `2`와 `1`이 들어 있어요. 메일 서버에는 아무것도 나오지 않아요. `docker exec my-redis redis-cli HGETALL job:1`로는 1번 작업의 내용을 조회해요.

### 4. 작업자 실행하기

`worker.py`를 만들어요.

```python
import jobs
from receipt import send_receipt
from sales import ORDER_COUNTS, total_sales

ONE_DAY = 60 * 60 * 24


def run(job):
    if job["kind"] == "receipt":
        return send_receipt(int(job["target"]))
    return str([total_sales(count) for count in ORDER_COUNTS])


def work_once():
    job_id = jobs.store.blmove(jobs.WAITING, jobs.WORKING, 1, "RIGHT", "LEFT")
    if job_id is None:
        return
    name = f"job:{job_id}"
    jobs.store.hset(name, "status", "하는 중")
    try:
        done = {"status": "끝", "result": run(jobs.find_job(job_id))}
    except Exception as error:
        done = {"status": "실패", "result": str(error)}
    jobs.store.hset(name, mapping=done)
    jobs.store.expire(name, ONE_DAY)
    jobs.store.lrem(jobs.WORKING, 1, job_id)
    print(f"{job_id}번 작업 {done['status']}: {done['result']}", flush=True)


if __name__ == "__main__":
    print("작업을 기다려요", flush=True)
    try:
        while True:
            work_once()
    except KeyboardInterrupt:
        pass
```

4번 터미널에서 `uv run worker.py`를 실행하면 큐에 있던 두 건을 차례로 처리해요. 작업자는 `fastapi dev`와 달리 파일을 저장해도 다시 시작하지 않아요. 코드를 고쳤으면 `Ctrl+C`로 종료하고 다시 실행해요.

이번에는 2번의 메일 서버를 `Ctrl+C`로 종료하고 주문해요. 작업자 화면에 `실패: … Connection refused`가 나오지만, 작업자는 종료되지 않고 다음 작업을 기다려요. 확인했으면 메일 서버를 다시 실행해요.

### 5. 접수 번호로 응답하기

`models.py` 맨 아래에 응답 모델을 추가해요.

```python
class Job(BaseModel):
    id: int
    kind: str
    status: str
    result: str | None = None
```

`report.py`를 아래 코드로 바꿔요. 매출 계산은 이제 작업자가 `sales.py`의 함수로 해요.

```python
from fastapi import APIRouter, Depends, HTTPException, Response

from auth import get_admin
from jobs import add_job, find_job
from models import Job

router = APIRouter(tags=["작업"], dependencies=[Depends(get_admin)])


@router.post("/reports", status_code=202)
def start_report(response: Response) -> Job:
    job = add_job("report")
    response.headers["Location"] = f"/jobs/{job['id']}"
    return job


@router.get("/jobs/{job_id}")
def read_job(job_id: int) -> Job:
    job = find_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"{job_id}번 작업은 없어요")
    return job
```

보고서를 요청하고, 응답의 `location`에 나온 주소로 상태를 조회해요. 작업 번호는 사람마다 달라요.

```bash
curl -i -X POST localhost:8000/reports -H "$AUTH"
curl localhost:8000/jobs/4 -H "$AUTH"
```

`POST /reports`의 응답은 `202`이고, `location` 헤더에 상태를 확인할 주소가 있어요. 바로 조회하면 `하는 중`이 나오고, 몇 초 뒤에 조회하면 `끝`과 계산 결과가 나와요.

### 6. 작업자를 강제 종료하기

주문을 넣고 바로 작업자를 강제 종료해요. 두 줄을 한꺼번에 붙여 넣어요.

```bash
curl localhost:8000/orders -H "$AUTH" --json "$ORDER"
uv run crash.py worker.py
```

`docker exec my-redis redis-cli LRANGE jobs:working 0 -1`을 실행하면 처리 중 목록에 번호가 남아 있어요. 4번에서 작업자를 다시 실행해도 이 작업은 처리되지 않아요. `worker.py`의 `if __name__ …` 위에 번호를 되돌리는 함수를 추가하고, 그 블록의 첫 줄에 `bring_back()`을 적어 호출해요.

```python
def bring_back():
    while jobs.store.lmove(jobs.WORKING, jobs.WAITING, "RIGHT", "RIGHT"):
        print("하다 만 작업을 대기 큐에 다시 넣었어요", flush=True)
```

작업자를 `Ctrl+C`로 종료했다가 다시 실행하면 `하다 만 작업을 대기 큐에 다시 넣었어요`가 나오고 메일이 나가요. 이번에는 메일이 나간 뒤에 작업자를 종료해 봐요.

1. 2번에서 메일 서버를 종료하고 `uv run mail_server.py 8`로 실행해요. 메일을 보낸 뒤 6초가 더 지나야 응답하는 설정이에요.
2. 3번에서 주문을 넣고, 2번에 `메일을 보냈어요`가 나오면 3번에서 `uv run crash.py worker.py`를 실행해요.
3. 작업자를 다시 실행해요. 같은 메일이 한 번 더 나가요.
4. `receipt.py`의 `json=…` 줄 아래에 멱등 키 `headers={"Idempotency-Key": f"receipt-{order_id}"},`를 추가하고, 작업자를 종료했다가 다시 실행해요.
5. 2와 3을 한 번 더 해요. 이번에는 메일 서버에 `이미 보낸 메일이에요`가 나오고 메일은 다시 나가지 않아요.

### 7. 테스트하고 고쳐 보기

```bash
curl -O "https://axroadmap.com/decks/208-fastapi-job-queue/{conftest.py,test_jobs.py,test_report.py}"
```

파일을 받은 뒤 `uv run pytest`를 실행해서 `46 passed`가 나오면 완성이에요. 테스트는 Redis의 1번 데이터베이스를 써서, 작업자가 실행 중일 때 테스트해도 실제 작업에는 영향을 주지 않아요. `orders.py`의 `tasks.add_task(…)` 줄을 지우면 테스트가 몇 개 실패할지 먼저 적어 보고 실행해요. 1개가 실패해요. 확인한 뒤에는 코드를 되돌려요. 더 해 보고 싶으면 실패한 작업을 대기 큐에 다시 넣는 `POST /jobs/{job_id}/retry`를 만들어요. 상태가 `실패`가 아닌 작업이면 409로 응답해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `tasks.add_task(add_job, "receipt", 3)` | 응답을 보낸 뒤 실행할 함수 등록하기 |
| `LPUSH 큐 값` | 리스트의 왼쪽에 값 넣기 |
| `BLMOVE 큐1 큐2 RIGHT LEFT 1` | 큐1의 오른쪽 끝 값을 큐2의 왼쪽으로 옮기기. 큐1이 비었으면 1초까지 기다리기 |
| `LRANGE 큐 0 -1` | 리스트 전체 조회하기 |
| `HGETALL job:1` | 작업 하나의 필드와 값 모두 조회하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 상태가 계속 `기다리는 중`이에요 | 작업자가 실행 중이 아니에요 | 4번에서 `uv run worker.py`를 실행해요 |
| `null value in column "unit_price"` | `unit_price` 열은 추가했는데 `INSERT` 문을 고치지 않았어요 | 실습 1처럼 `INSERT` 문과 넘기는 값에 `unit_price`를 추가해요 |
| `'NoneType' object is not subscriptable` | 주문이 저장되기 전에 조회했어요 | `Depends(get_conn, scope="function")`인지 확인해요 |
| `Connection refused` | 메일 서버나 Redis가 꺼져 있어요 | 2번 터미널을 확인하고 `docker start my-redis`를 실행해요. Redis가 꺼지면 작업자도 종료되니 다시 실행해요 |
| `InFailedSqlTransaction`이 여러 번 나와요 | 실습 7 전에 테스트를 실행해서 회원이 저장됐어요 | `docker exec -i my-pg psql -U postgres -d shop_test < shop.sql` |
| 강제 종료했는데 메일이 나갔어요 | 2초가 지난 뒤에 종료했어요 | 주문과 `crash.py` 두 줄을 한꺼번에 붙여 넣어요. Windows에서 `crash.py`가 프로그램을 찾지 못하면 작업 관리자에서 `python.exe`를 끝내요 |
| 주문하면 `401`이 와요 | 로그인한 지 30분이 지나 토큰이 만료됐어요 | 다시 로그인해서 새 토큰을 `AUTH=`에 넣어요 |

## 강사용

```bash
PG_CONTAINER=fastapi-lab-208 REDIS_CONTAINER=redis-lab-208 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-job-queue-slides.html
```

- 완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s208`에 있어요. `demo.py`는 같은 폴더의 `s207`에서 시작해요. 두 컨테이너의 내용을 지우고 다시 만드니, 수업에 쓰는 `my-pg`, `my-redis` 말고 `demo.py` 맨 위에 적힌 명령으로 새 컨테이너를 만들어 실행하세요. 포트가 겹치면 `API_PORT`, `PG_PORT`, `REDIS_PORT`, `MAIL_PORT`로 바꿔요. 화면에는 8000, 5432, 6379, 9100으로 적혀요. 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, httpx2 2.18.1, redis-py 8.2.1, pytest 9.2.0, PostgreSQL 18.7, Redis 8.12.2. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 시간은 세 번 재서 가운데 값을 썼어요. 세 번의 값은 `tools/out/res.json`의 `facts.runs`에 있어요. 60명이 동시에 주문한 값은 `rush_bg`와 `rush_queue`예요.
- 2026년 12월 31일에 `unit_price`를 추가했어요. 화면의 출력은 달라지지 않아서 `demo.py`를 다시 실행하지 않고, `res.json`에 저장된 `orders.py`와 `receipt.py`의 코드만 바꿨어요. 화면의 시간은 12월 28일에 잰 값이에요. 실습 1의 열 추가와 가격 확인은 12월 31일에 PostgreSQL 18.7, Python 3.13.18로 실행했어요.
- `mail_server.py`는 메일을 만드는 2초 사이에 연결이 끊기면 보내지 않게 만들었어요. 실제 메일 회사는 요청을 받으면 연결이 끊겨도 끝까지 보내기도 해요. 그런 곳이라면 2파트에서 사라지는 것은 아직 보내지 못한 요청이에요. `crash.py`의 Windows 코드(PowerShell로 프로그램 목록 읽기)는 실행해 보지 못했어요. Linux에서는 쇼핑몰 서버와 작업자를 모두 종료해 봤어요. RQ와 Celery는 실행해 보지 않고 공식 문서와 PyPI에서 확인했어요. 근거: FastAPI의 [Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)와 [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), Redis의 [BLMOVE](https://redis.io/docs/latest/commands/blmove/)와 [LMOVE](https://redis.io/docs/latest/commands/lmove/), RQ의 [Workers](https://python-rq.org/docs/workers/)와 [Exceptions & Retries](https://python-rq.org/docs/exceptions/), Celery의 [Introduction](https://docs.celeryq.dev/en/stable/getting-started/introduction.html), [Tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html), [FAQ](https://docs.celeryq.dev/en/stable/faq.html)를 2026년 12월 28일에 확인했어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 17강 · Redis로 캐시와 요청 제한](../207-fastapi-redis) · [커리큘럼](../README.md) · [다음: FastAPI 19강 · 배포 준비 →](../209-fastapi-deploy-ready)

<!-- /curriculum:nav -->

