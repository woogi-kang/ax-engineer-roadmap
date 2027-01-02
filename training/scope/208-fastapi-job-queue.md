# 208 오래 걸리는 일 맡기기 범위

208 `fastapi-job-queue`(오래 걸리는 일 맡기기, FastAPI 18강)는 영수증 메일을 보낸 뒤에 응답해서 주문한 고객이 3초를 기다리는 장면에서 시작해요. 응답을 먼저 보내고(`BackgroundTasks`), 서버가 강제 종료돼도 사라지지 않게 작업을 Redis의 큐에 저장하고, 따로 실행한 작업자가 처리해요. 17강 끝의 `~/shop-api`(s207)를 이어 써요.

## 끝나면 할 수 있는 일

- 응답에 필요한 일과 나중에 해도 되는 일을 나누고, `BackgroundTasks`로 충분한지 판단해요.
- Redis의 리스트와 해시로 작업 큐를 만들고, 작업자를 따로 실행해서 하나씩 처리해요.
- 오래 걸리는 요청에 `202`와 `Location`으로 응답하고, `GET /jobs/{job_id}`로 상태를 알려 줘요.
- 강제 종료된 작업자의 작업을 대기 큐로 되돌리고, 두 번 실행돼도 괜찮게 멱등 키를 추가해요.
- 작업자를 실행하지 않고 `work_once()`로 큐를 테스트해요.

## 앞에서 배운 것

- `httpx2`의 요청과 `timeout`, 스레드 40개, `sales.py`(205), `scope="function"`(206의 코드), Redis 컨테이너와 `INCR`, `EXPIRE`, 테스트가 쓰는 1번 데이터베이스(207의 코드), 멱등 키(178), `get_admin`(191), `monkeypatch`와 `dependency_overrides`(190, 205~207의 코드).
- 여기서 처음 나오는 것: `BackgroundTasks`, 작업 큐와 작업자, `LPUSH`, `LRANGE`, `BLMOVE`, `LMOVE`, `LREM`, `HSET`, `HGETALL`, `202`, 응답의 `Location` 헤더를 직접 추가하기, 프로그램을 강제 종료하는 실험.

## 다루는 것

- 등록한 작업이 서버의 메모리에만 있어서 꺼지면 사라지는 것, 기본 `scope`에서는 주문이 저장되기 전에 백그라운드 작업이 실행되는 것, 60명이 동시에 주문하면 `BackgroundTasks`를 써도 늦게 응답하는 것.
- 대기 큐(`jobs:waiting`)와 처리 중 목록(`jobs:working`), 상태 네 가지, 실패한 이유 저장하기.
- redis-py 8이 응답을 5초까지만 기다려서 `BLMOVE`의 0이 오류가 되는 것.
- 되돌린 작업이 메일을 두 번 보내는 것과 멱등 키.
- `bring_back`이 작업자 하나를 전제로 하는 것, 주문은 저장됐지만 큐에 넣지 못하는 경우, RQ와 Celery 비교.

## 다루지 않는 것

- 정해진 시각에 실행하기, Kafka, 작업 여러 개를 순서대로 잇기, RQ와 Celery를 설치해 쓰기.
- 실패한 작업 자동 재시도, 되돌린 횟수 세기, 여러 작업자, outbox(이름만). 35쪽과 노트에서 무엇이 더 필요한지만 적어요.
- 처리 중인 요청을 마치고 종료하기(19강).

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s208`이고 테스트는 46개예요. `receipt.py`, `jobs.py`, `worker.py`가 늘었고 `settings.py`에 `mail_url`이 있어요. `orders`에는 주문할 때의 가격을 저장하는 `unit_price` 열이 생겼고, 영수증은 이 값으로 계산해요. `GET /reports/sales`는 없어지고 `POST /reports`와 `GET /jobs/{job_id}`가 생겼어요.

## 근거

- 화면과 숫자는 `208-fastapi-job-queue/tools/demo.py`가 2026-12-28에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, redis-py 8.2.1, Redis 8.12.2로 실행한 결과예요. 시간은 세 번 재서 가운데 값을 썼어요.
- 백그라운드 작업이 실행되는 순서는 FastAPI 공식 문서의 [Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)와 [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), 큐와 처리 중 목록을 함께 쓰는 방법은 Redis의 [LMOVE](https://redis.io/docs/latest/commands/lmove/), 비교표는 [RQ](https://python-rq.org/docs/)와 [Celery](https://docs.celeryq.dev/en/stable/) 공식 문서에서 확인했어요(2026-12-28).
- redis-py의 5초는 7.4.0과 8.0.0의 코드를 비교해 8 버전부터 기본값인 것을 확인했어요.
- Windows와 Mac에서는 실행하지 않았어요.
