# 205 동시 처리와 병렬 처리 범위

205 `fastapi-concurrency`(동시 처리와 병렬 처리, FastAPI 15강)는 1초 걸리는 배송비를 세 명이 동시에 조회했을 때 세 번째 응답이 3초 걸리는 장면에서 시작해요. 응답을 기다리는 시간은 겹치고(`async`, `await`, `asyncio.gather`), 계산은 프로세스로 나눠요. 13강 끝의 `~/shop-api`(s191)를 이어서 써요. 14강(204)의 코드는 쓰지 않아요.

## 끝나면 할 수 있는 일

- 동시에 보낸 요청의 응답 시간을 재고, 요청이 밀리는 이유를 설명해요.
- 함수 안에서 쓰는 라이브러리를 보고 `def`와 `async def`를 골라요.
- `httpx2.AsyncClient`로 택배사 세 곳에 동시에 요청하고, 2초 안에 응답한 곳만 보여 줘요.
- 오래 걸리는 계산을 `ProcessPoolExecutor`로 나누고, 나누지 않는 편이 나은 경우를 구분해요.
- 가짜 택배사(`MockTransport`)를 의존성으로 넣어 늦은 응답과 꺼진 서버를 테스트해요.

## 앞에서 배운 것

- `APIRouter`와 `Settings`(189), `dependency_overrides`와 `parametrize`(190), `get_admin`(191), `with`와 `yield` 의존성(136), `map`, `if __name__ == "__main__":`(파이썬 과목), JS의 `async`, `await`, `Promise.all`(78, 건너뛰어도 돼요).
- 여기서 처음 나오는 것: 파이썬의 `async def`, `await`, `async with`, `asyncio.gather`, `httpx2`의 `get`, `AsyncClient`, `timeout`, `raise_for_status`, `HTTPError`, `MockTransport`, 스레드와 프로세스, `ThreadPoolExecutor`, `ProcessPoolExecutor`, GIL.

## 다루는 것

- `async def` 안의 `time.sleep`이 다른 주소의 요청까지 막는 것, `async`를 지우면 풀리는 것, `def`는 동시에 40개까지 처리하는 것.
- 차례로 `await`하면 그대로 3초이고 `gather`로 1초가 되는 것, 결과는 적은 순서라는 것.
- 한 곳이 늦으면 모두 500이 되는 것, 제한 시간과 `except`, 오류를 조용히 넘겨도 되는 값과 안 되는 값.
- 계산에는 스레드가 도움이 안 되는 것, 프로세스를 만드는 데 드는 시간, SQL로 구할 수 있는 값은 SQL로 계산하는 것.
- 빠진 `await`, 빠진 `async`, `async def` 안의 `httpx2.get`(오류 없이 느려짐), `if __name__ == "__main__":`이 없는 스크립트.

## 다루지 않는 것

- `asyncio.create_task`, `TaskGroup`(발표자 노트에 이름만), 락과 세마포어, 비동기 psycopg, 비동기 테스트, GIL 없는 파이썬(노트에 있다는 것만), uvicorn의 worker 수.
- 요청 도구 하나를 앱이 시작할 때 만들어 함께 쓰기와 기록 남기기(19강), 캐시(17강), 작업 큐(18강), 실시간(16강). 34쪽에서 이름만 적어요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s205`이고 테스트는 29개예요. `delivery.py`, `report.py`, `sales.py`가 늘었고 `settings.py`에 `fee_url`이 있어요.

## 근거

- 화면과 숫자는 `205-fastapi-concurrency/tools/demo.py`가 2026-12-28에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, httpx2 2.18.1로 실행한 결과예요. 시간은 세 번 재서 가운데 값을 썼고, 전체 값은 `tools/out/res.json`에 있어요.
- `def`와 `async def`를 고르는 기준은 [FastAPI 공식 문서](https://fastapi.tiangolo.com/async/), `gather`의 순서와 오류는 [asyncio](https://docs.python.org/3/library/asyncio-task.html), 프로세스에 넘기는 함수의 조건은 [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html), 시작 방식은 [multiprocessing](https://docs.python.org/3/library/multiprocessing.html)에서 확인했어요(2026-12-28).
- spawn 방식은 Linux에서 같은 방식으로 바꿔 돌려 확인했어요. Windows와 Mac에서는 실행하지 않았어요.
