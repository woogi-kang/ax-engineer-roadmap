# 208 오래 걸리는 일 맡기기 범위

208 `fastapi-job-queue`(오래 걸리는 일 맡기기, FastAPI 18강)는 영수증 메일을 보내느라 주문한 손님이 3초를 기다리는 장면에서 시작해요. 답을 먼저 보내고(`BackgroundTasks`), 꺼져도 사라지지 않게 할 일을 Redis의 줄에 적고, 따로 켠 작업자가 처리해요. 17강 끝의 `~/cafe-api`(s207)를 이어 써요.

## 끝나면 할 수 있는 일

- 답에 꼭 필요한 일과 나중에 해도 되는 일을 나누고, `BackgroundTasks`로 충분한지 판단해요.
- Redis의 목록과 해시로 작업 큐를 만들고, 작업자를 따로 켜서 하나씩 처리해요.
- 오래 걸리는 일에 `202`와 `Location`으로 답하고, `GET /jobs/{job_id}`로 상태를 알려 줘요.
- 갑자기 꺼진 작업자의 일을 되살리고, 두 번 해도 괜찮게 멱등 키를 붙여요.
- 작업자를 켜지 않고 `work_once()`로 큐를 테스트해요.

## 앞에서 배운 것

- `httpx2`의 요청과 `timeout`, 스레드 40개, `sales.py`(205), `scope="function"`(206의 코드), Redis 컨테이너와 `INCR`, `EXPIRE`, 테스트가 쓰는 1번 칸(207의 코드), 멱등 키(178), `get_admin`(191), `monkeypatch`와 `dependency_overrides`(190, 205~207의 코드).
- 여기서 처음 나오는 것: `BackgroundTasks`, 작업 큐와 작업자, `LPUSH`, `LRANGE`, `BLMOVE`, `LMOVE`, `LREM`, `HSET`, `HGETALL`, `202`, 응답의 `Location` 헤더를 직접 적기, 프로그램을 갑자기 끄는 실험.

## 다루는 것

- 맡긴 일이 서버의 메모리에만 있어서 꺼지면 사라지는 것, 기본 `scope`에서는 주문이 저장되기 전에 맡긴 일이 도는 것, 60명이 몰리면 `BackgroundTasks`도 손님을 기다리게 하는 것.
- 기다리는 줄과 하는 중인 줄, 상태 네 가지, 실패한 이유 남기기.
- redis-py 8이 답을 5초까지만 기다려서 `BLMOVE`의 0이 오류가 되는 것.
- 되살린 작업이 메일을 두 번 보내는 것과 멱등 키.
- `bring_back`이 작업자 하나를 전제로 하는 것, 주문은 저장됐는데 줄에 못 적는 틈, RQ와 Celery 비교.

## 다루지 않는 것

- 정해진 시각에 돌리기, Kafka, 작업 여러 개를 순서로 엮기, RQ와 Celery를 설치해 쓰기.
- 실패한 작업을 저절로 다시 하기, 되살린 횟수 세기, 여러 작업자, outbox(이름만). 35쪽과 노트에서 무엇이 더 필요한지만 적어요.
- 기록 남기기와 하던 일을 마치고 꺼지기(19강).

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s208`이고 테스트는 46개예요. `receipt.py`, `jobs.py`, `worker.py`가 늘었고 `settings.py`에 `mail_url`이 있어요. `GET /reports/sales`는 없어지고 `POST /reports`와 `GET /jobs/{job_id}`가 생겼어요.

## 근거

- 화면과 숫자는 `208-fastapi-job-queue/tools/demo.py`가 2026-12-28에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, redis-py 8.2.1, Redis 8.12.2로 실행한 결과예요. 시간은 세 번 재서 가운데 값을 썼어요.
- 맡긴 일이 도는 순서는 FastAPI 공식 문서의 [Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)와 [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), 줄 두 개를 쓰는 방법은 Redis의 [LMOVE](https://redis.io/docs/latest/commands/lmove/), 비교표는 [RQ](https://python-rq.org/docs/)와 [Celery](https://docs.celeryq.dev/en/stable/) 공식 문서에서 확인했어요(2026-12-28).
- redis-py의 5초는 7.4.0과 8.0.0의 코드를 견줘 8판부터 기본값인 것을 확인했어요.
- Windows와 Mac에서는 실행하지 않았어요.
