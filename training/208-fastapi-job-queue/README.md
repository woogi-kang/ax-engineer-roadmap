# FastAPI 18강 · 오래 걸리는 일 맡기기

> 주문이 들어올 때마다 영수증 메일을 보내느라 고객이 3초를 기다려요. 답을 먼저 보내고, 메일은 뒤에서 보내게 고쳐요. `BackgroundTasks`로 시작해서 서버가 갑자기 꺼지면 메일이 사라지는 것을 보고, 할 일을 Redis의 줄에 적어 작업자가 꺼내서 하게 만들어요. 작업자를 일부러 꺼 보면서, 하다 만 일을 되살리고 메일이 두 번 가지 않게 막아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/208-fastapi-job-queue/fastapi-job-queue-slides.html) · [PDF 받기](https://axroadmap.com/decks/208-fastapi-job-queue/fastapi-job-queue-slides.pdf) | [FastAPI 17강 · Redis로 캐시와 요청 제한](../207-fastapi-redis) | [FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) |

<!-- /curriculum:top -->

## 학습 목표

- 고객이 기다려야 하는 일과 나중에 해도 되는 일을 나눠요.
- `BackgroundTasks`로 답을 먼저 보내고, 이 도구로 충분한 때와 모자란 때를 말해요.
- Redis의 목록으로 작업 큐를 만들고, 따로 켠 작업자가 하나씩 꺼내 처리하게 해요.
- `202`와 `Location`으로 접수했다고 답하고, `GET /jobs/번호`로 상태를 알려 줘요.
- 갑자기 꺼진 작업자가 하다 만 일을 되살리고, 멱등 키로 같은 메일이 두 번 가는 것을 막아요.

## 시작하기 전에

- FastAPI 17강 끝의 `~/shop-api`에서 이어 해요. `uv run pytest`를 쳐서 41개가 통과하는 상태면 돼요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요. 교안의 화면은 Linux에서 실행한 결과이고, Mac과 Windows에서는 돌려 보지 못했어요.
- [FastAPI 10강](../178-retry-idempotency)의 멱등 키와 [15강](../205-fastapi-concurrency)의 `httpx2`를 다시 써요.
- 터미널을 네 개 써요. 모두 `~/shop-api`에서 켜고, 자리를 정해 두면 헷갈리지 않아요. Windows는 Git Bash 창 네 개를 써요.

| 번호 | 하는 일 | 켜는 명령 |
| --- | --- | --- |
| 1번 | 쇼핑몰 서버 | `uv run fastapi dev` |
| 2번 | 메일 서버 | `uv run mail_server.py` |
| 3번 | 요청 보내는 곳 | `curl …` |
| 4번 | 작업자 (4단계부터) | `uv run worker.py` |

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 고객이 영수증을 기다려요 | 3~5 | 3초 걸리는 주문, `receipt.py`, 누가 무엇을 기다리는지 |
| 2 · 답부터 하고 나중에 보내기 | 6~10 | `BackgroundTasks`, 꺼지면 사라지는 메일, `scope`의 함정, 충분한 때 |
| 3 · 할 일을 Redis에 적어 두기 | 11~15 | 큐와 작업자, `LPUSH`와 `BLMOVE`, `jobs.py`, 줄 들여다보기 |
| 4 · 작업자가 하나씩 처리하기 | 16~20 | `worker.py`, 터미널 네 개, 기다릴 시간 0의 함정, 실패한 이유 |
| 5 · 접수하고 나중에 알려 주기 | 21~24 | `202`와 `Location`, `report.py`, 상태 네 가지 |
| 6 · 작업자가 갑자기 꺼지면 | 25~29 | 멈춘 작업, 되살리기, 두 번 간 메일, 멱등 키 |
| 7 · 실제 상황 | 30~35 | 작업자 둘, 줄에 못 적는 틈, 테스트, RQ와 Celery, 남은 일 |
| 정리 | 36~37 | 막힐 때 보는 표, 무엇을 어디에 맡기는지 |

## 핵심 개념

### BackgroundTasks로 충분한 때는 언제인가요? (6~10쪽)

`tasks.add_task(함수, 값)`으로 적어 두면 FastAPI가 답을 보낸 뒤에 그 함수를 불러요. 할 일은 서버의 메모리에만 있어서 서버가 갑자기 꺼지면 함께 사라져요. `def` 함수는 요청을 받는 스레드 40개를 같이 써서, 오래 걸리는 일이 몰리면 새 고객도 기다려요. 하나쯤 사라져도 되는 짧은 일에 써요.

### 작업 큐와 작업자는 무엇인가요? (11~18쪽)

큐는 먼저 들어온 것부터 나가는 줄이에요. 서버는 할 일을 줄에 적고 바로 답해요. 작업자는 줄에서 하나씩 꺼내 처리하는, 따로 켠 프로그램이에요. 꺼낼 때 `BLMOVE`로 하는 중인 줄에 옮겨 두면, 하다가 꺼져도 무엇을 하던 중이었는지 남아요. Redis는 처음 설정으로는 가끔만 디스크에 적어서, Redis까지 갑자기 꺼지면 최근 작업이 사라져요. 진짜 서비스라면 `--appendonly yes`로 켜요.

### 되살린 작업은 왜 두 번 할 수 있나요? (28~29쪽)

작업자가 아는 것은 답을 못 받았다는 사실뿐이에요. 메일이 나간 뒤에 꺼졌어도 하다 만 일로 보고 처음부터 다시 해요. 그래서 주문 번호로 만든 `Idempotency-Key`를 함께 보내요. 다시 해도 키가 같아서 메일 회사가 한 번만 보내요.

### 언제 RQ나 Celery를 쓰나요? (30쪽, 34쪽)

오늘 코드는 작업자가 하나일 때만 맞아요. 둘을 켜면 나중에 켠 쪽이 남이 하고 있는 일까지 되돌려요. 작업자가 여럿이거나 실패한 작업을 저절로 다시 해야 하면 만들어진 도구를 골라요.

## 실습

### 1. 영수증을 보내고 답하기

3번 터미널에서 연습용 파일 두 개를 받아요. `mail_server.py`는 메일 회사를 흉내 내요. 2초 동안 메일을 만들어 보내고 1초 뒤에 답해요. `crash.py`는 정전처럼 프로그램을 갑자기 꺼요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/208-fastapi-job-queue/{mail_server.py,crash.py}"
```

`settings.py`의 `redis_url` 아래에 `mail_url: str = "http://127.0.0.1:9100"`을 더해요. `.env.example`의 맨 아래에도 `MAIL_URL=http://127.0.0.1:9100`을 적어 둬요. `.env`에는 안 적어도 이 값이 쓰여요.

`receipt.py`를 새로 만들어요.

```python
import httpx2

from db import connect
from settings import settings

SQL = """
SELECT products.name, orders.qty, products.price * orders.qty AS total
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

`orders.py`에서 `from models import …` 줄 아래에 `from receipt import send_receipt`를 더해요. `create_order`의 마지막 `return` 줄을 네 줄로 바꿔요. 메일 함수는 새 연결로 주문을 읽으니 먼저 `commit`으로 저장을 끝내요. `uv run pytest`는 7단계에서 새 테스트 파일을 받은 뒤에 돌려요. 그 전에 돌리면 테스트용 회원이 저장되거나, 테스트 주문의 영수증이 진짜 줄에 쌓여요.

```python
    saved = conn.execute(sql, (order.productId, user["id"], order.qty)).fetchone()
    conn.commit()
    send_receipt(saved["id"])
    return saved
```

1번에서 `uv run fastapi dev`, 2번에서 `uv run mail_server.py`를 켜요. 3번에서 13강에서 만든 `boss`로 로그인하고, 토큰과 주문을 변수에 담아 주문해요. `복사한_토큰` 자리에는 첫 응답의 `access_token` 글자를 붙여요.

```bash
curl localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
AUTH="Authorization: Bearer 복사한_토큰"
ORDER='{"productId": 1, "qty": 2}'
curl -w '\n%{time_total}초\n' localhost:8000/orders -H "$AUTH" --json "$ORDER"
```

`-w`는 답을 받은 뒤 걸린 시간을 찍어 줘요. 3초가 걸리고, 메일 서버에는 `메일을 보냈어요`가 찍혀요.

### 2. 답부터 보내기

`orders.py`를 세 군데 고쳐요. 첫 줄의 import를 `from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException`으로 바꾸고, `create_order`가 `tasks`를 받게 해요.

```python
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> Order:
```

끝의 네 줄에서 `conn.commit()`과 `send_receipt(…)`를 한 줄로 바꿔요. `send_receipt` 뒤에 괄호를 붙이지 않아요.

```python
    saved = conn.execute(sql, (order.productId, user["id"], order.qty)).fetchone()
    tasks.add_task(send_receipt, saved["id"])
    return saved
```

같은 주문을 보내면 0.1초도 안 걸려요. 이제 주문 세 건을 넣고 곧바로 서버를 꺼요. 메일을 만드는 2초 안에 꺼야 하니 두 줄을 한꺼번에 붙여 넣어요.

```bash
for i in 1 2 3; do curl localhost:8000/orders -H "$AUTH" --json "$ORDER"; echo; done
uv run crash.py fastapi
```

메일 서버에 `연결이 끊겨서 보내지 않았어요`가 세 번 찍혀요. 1번에서 서버를 다시 켜도 메일은 가지 않아요.

### 3. 할 일을 줄에 적기

`redis-cli`로 줄을 손으로 만들어 봐요. 줄의 왼쪽에 넣고 오른쪽에서 꺼내요.

```bash
docker exec my-redis redis-cli LPUSH todo A
docker exec my-redis redis-cli LPUSH todo B
docker exec my-redis redis-cli BLMOVE todo doing RIGHT LEFT 1
docker exec my-redis redis-cli DEL todo doing
```

먼저 넣은 A가 `doing`으로 옮겨져요. 같은 일을 하는 `jobs.py`를 만들어요.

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

`orders.py`에서 `from receipt import send_receipt`를 지우고, `from db import …` 줄 아래에 `from jobs import add_job`을 더해요. `add_task`에 맡기는 일도 바꿔요.

```python
    tasks.add_task(add_job, "receipt", saved["id"])
```

주문을 두 번 보내고 줄을 봐요. 메일 서버는 조용하고, 줄에는 `2`와 `1`이 서 있어요.

```bash
docker exec my-redis redis-cli LRANGE jobs:waiting 0 -1
docker exec my-redis redis-cli HGETALL job:1
```

### 4. 작업자 켜기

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

4번 터미널에서 `uv run worker.py`로 켜요. 쌓여 있던 두 건을 차례로 보내요. `fastapi dev`와 달리 작업자는 파일을 저장해도 다시 켜지지 않아요. 코드를 고치면 `Ctrl+C`로 끄고 다시 켜요.

2번의 메일 서버를 `Ctrl+C`로 끄고 주문해 봐요. 작업자에 `실패: … Connection refused`가 찍히고 작업자는 계속 켜져 있어요. 메일 서버를 다시 켜 둬요.

### 5. 접수 번호로 답하기

`models.py` 맨 아래에 응답 모델을 더해요.

```python
class Job(BaseModel):
    id: int
    kind: str
    status: str
    result: str | None = None
```

`report.py`를 이 코드로 바꿔요. 계산은 작업자가 `sales.py`로 해요.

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

보고서를 부탁하고, 응답의 `location`에 적힌 번호로 물어봐요. 번호는 사람마다 달라요.

```bash
curl -i -X POST localhost:8000/reports -H "$AUTH"
curl localhost:8000/jobs/4 -H "$AUTH"
```

`202`는 받아 뒀지만 아직 끝나지 않았다는 뜻이고, `Location`에는 확인할 주소가 들어 있어요. 바로 물으면 `하는 중`, 몇 초 뒤에 물으면 `끝`과 결과가 나와요.

### 6. 작업자를 갑자기 끄기

주문을 넣고 곧바로 작업자를 꺼요. 두 줄을 한꺼번에 붙여 넣어요.

```bash
curl localhost:8000/orders -H "$AUTH" --json "$ORDER"
uv run crash.py worker.py
```

`LRANGE jobs:working 0 -1`로 보면 번호가 하는 중인 줄에 남아 있어요. 4번에서 작업자를 다시 켜도 이 작업은 그대로예요. `worker.py`의 `if __name__ …` 위에 되돌리는 함수를 더하고, 그 아래에서 가장 먼저 불러요.

```python
def bring_back():
    while jobs.store.lmove(jobs.WORKING, jobs.WAITING, "RIGHT", "RIGHT"):
        print("하다 만 작업을 다시 줄에 세웠어요", flush=True)


if __name__ == "__main__":
    bring_back()
    print("작업을 기다려요", flush=True)
```

작업자를 `Ctrl+C`로 끄고 다시 켜면 `하다 만 작업을 다시 줄에 세웠어요`가 찍히고 메일이 나가요.

이번에는 메일이 나간 다음에 꺼 봐요. 2번에서 메일 서버를 끄고 `uv run mail_server.py 8`로 켜요. 보낸 뒤 6초가 더 지나야 답해요. 3번에서 주문을 넣고, 2번에 `메일을 보냈어요`가 보이면 `uv run crash.py worker.py`로 꺼요. 작업자를 다시 켜면 같은 메일이 한 번 더 나가요.

`receipt.py`의 `json=…` 줄 아래에 멱등 키를 더해요.

```python
        headers={"Idempotency-Key": f"receipt-{order_id}"},
```

작업자를 껐다 켠 뒤 같은 순서로 다시 해요. 이번에는 메일 서버가 `이미 보낸 메일이에요`라고 찍고 보내지 않아요.

### 7. 테스트하기

```bash
curl -O "https://axroadmap.com/decks/208-fastapi-job-queue/{conftest.py,test_jobs.py,test_report.py}"
uv run pytest
```

`46 passed`가 나오면 끝이에요. 테스트는 Redis의 다른 칸을 써서, 작업자를 켜 둔 채로 돌려도 돼요.

### 변형: 실패한 작업 다시 하기

`orders.py`의 `tasks.add_task(…)` 줄을 지우면 테스트 몇 개가 실패할지 먼저 적고 돌려 봐요. 1개가 실패해요. 되돌려요.
더 해 보려면 실패한 작업을 다시 줄에 세우는 `POST /jobs/{job_id}/retry`를 만들어요. 실패가 아닌 작업이면 409를 보내요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `tasks.add_task(add_job, "receipt", 3)` | 답을 보낸 뒤에 부를 함수 적어 두기 |
| `LPUSH 줄 값` | 줄의 왼쪽에 넣기 |
| `BLMOVE 줄1 줄2 RIGHT LEFT 1` | 줄1의 오른쪽 끝을 줄2로 옮기기. 비었으면 1초까지 기다리기 |
| `LRANGE 줄 0 -1` | 줄 전체 보기 |
| `HGETALL job:1` | 작업 하나에 적힌 것 보기 |
| `uv run worker.py` | 작업자 켜기 |
| `uv run crash.py worker.py` | 작업자를 갑자기 끄기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| 상태가 계속 `기다리는 중`이에요 | 작업자가 꺼져 있어요 | 4번에서 `uv run worker.py` |
| 고쳤는데 결과가 그대로예요 | 작업자는 저장해도 다시 켜지지 않아요 | `Ctrl+C`로 끄고 다시 켜기 |
| `Timeout reading from localhost:6379` | `blmove`의 기다릴 시간이 0이거나 5초 이상이에요 | 1로 고치기 |
| `'NoneType' object is not subscriptable` | 저장되기 전에 주문을 읽었어요 | `Depends(get_conn, scope="function")`인지 보기 |
| `Connection refused` | 메일 서버나 Redis가 꺼져 있어요 | 2번 터미널과 `docker start my-redis` 확인. Redis가 꺼지면 작업자도 꺼지니 다시 켜기 |
| `InFailedSqlTransaction`이 잔뜩 나와요 | 7단계 전에 테스트를 돌려서 회원이 저장됐어요 | `docker exec -i my-pg psql -U postgres -d shop_test < shop.sql` |
| 갑자기 껐는데 메일이 나갔어요 | 2초가 지난 뒤에 껐어요 | 주문과 `crash.py` 두 줄을 한꺼번에 붙여 넣기. Windows에서 `crash.py`가 못 찾으면 작업 관리자에서 `python.exe` 끝내기 |
| 주문이 `401`이에요 | 토큰이 30분을 지났어요 | 다시 로그인해서 `AUTH=`에 넣기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s208`에 있어요. `demo.py`는 같은 폴더의 `s207`에서 시작해요.

```bash
docker run --name fastapi-lab-208 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:5432:5432 -d postgres:18
for db in shop_demo shop_test; do docker exec fastapi-lab-208 createdb -U postgres $db; done
docker run --name redis-lab-208 -p 127.0.0.1:6379:6379 -d redis:8
PG_CONTAINER=fastapi-lab-208 REDIS_CONTAINER=redis-lab-208 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-job-queue-slides.html
```

- `demo.py`는 두 컨테이너의 내용을 지우고 다시 만들어요. 수업에 쓰는 `my-pg`, `my-redis` 말고 새 컨테이너로 돌려요. 포트가 겹치면 `API_PORT`, `PG_PORT`, `REDIS_PORT`, `MAIL_PORT`로 바꿔요. 화면에는 8000, 5432, 6379, 9100으로 적혀요. 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, httpx2 2.18.1, redis-py 8.2.1, pytest 9.2.0, PostgreSQL 18.7, Redis 8.12.2. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 시간은 세 번 재서 가운데 값을 썼어요. 세 번의 값은 `tools/out/res.json`의 `facts.runs`에 있어요. 60명이 한꺼번에 주문한 값은 `rush_bg`와 `rush_queue`예요.
- `mail_server.py`는 메일을 만드는 2초 사이에 연결이 끊기면 보내지 않게 만들었어요. 진짜 메일 회사는 요청을 받은 순간부터 끝까지 보내기도 해요. 그런 곳이라면 2파트에서 사라지는 것은 아직 보내지 못한 요청이에요. `crash.py`의 Windows 쪽(PowerShell로 프로그램 목록 읽기)은 돌려 보지 못했어요. Linux에서는 쇼핑몰 서버와 작업자를 모두 꺼 봤어요. RQ와 Celery는 돌려 보지 않고 공식 문서와 PyPI에서 확인했어요. 근거: FastAPI의 [Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)와 [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), Redis의 [BLMOVE](https://redis.io/docs/latest/commands/blmove/)와 [LMOVE](https://redis.io/docs/latest/commands/lmove/), RQ의 [Workers](https://python-rq.org/docs/workers/)와 [Exceptions & Retries](https://python-rq.org/docs/exceptions/), Celery의 [Introduction](https://docs.celeryq.dev/en/stable/getting-started/introduction.html), [Tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html), [FAQ](https://docs.celeryq.dev/en/stable/faq.html)를 2026년 12월 28일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 17강 · Redis로 캐시와 요청 제한](../207-fastapi-redis) · [커리큘럼](../README.md) · [다음: FastAPI 19강 · 배포 준비 →](../209-fastapi-deploy-ready)

<!-- /curriculum:nav -->
