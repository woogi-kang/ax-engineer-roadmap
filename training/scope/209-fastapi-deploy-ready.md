# 209 배포 준비 범위

209 `fastapi-deploy-ready`(배포 준비, FastAPI 19강)는 손님 150명이 한꺼번에 메뉴를 열자 셋 중 하나가 답을 못 받는 장면에서 시작해요. 연결 풀과 차례를 기다리는 줄로 고치고, 기록, 상태 확인, 프록시, 종료, 여러 프로세스까지 배포 전에 필요한 것을 코드로 준비해요. 18강 끝의 `~/cafe-api`(s208)를 이어 써요.

## 끝나면 할 수 있는 일

- 내 서버에 부하 시험을 하고, 서버 기록에서 막힌 까닭을 찾아요.
- `ConnectionPool`과 `asyncio.Semaphore`로 연결 수를 정해 두고 손님을 차례로 받아요.
- `scope="lifespan"` 의존성으로 켜질 때 한 번 만들고, `with TestClient(app)`으로 테스트해요.
- 요청마다 번호와 시간을 남기고, 오류에는 문의 번호로 답해요.
- `/health`를 200과 503으로 답하게 하고, 데이터베이스가 돌아온 뒤 끊긴 연결을 걸러요.
- 서버 수와 풀 크기로 연결 수를 계산하고, 배포 전 점검표를 확인해요.

## 앞에서 배운 것

- `yield` 의존성과 `psycopg`(136), 미들웨어와 CORS(137), `Settings`(189), `dependency_overrides`(190), 스레드 40개와 `async with`, `httpx2.AsyncClient`(205), 리버스 프록시(31).
- 16~18강(206~208)의 코드: 주방 화면의 SSE와 대화방, Redis 캐시와 요청 제한, `worker.py`. 이 강의는 코드 이름만 불러요.
- 여기서 처음 나오는 것: `fastapi run`, `--workers`, `--forwarded-allow-ips`, 부하 시험, `ConnectionPool`, 교착 상태, `asyncio.Semaphore`, `scope="lifespan"`, `httpx2.Limits`, `logging`, 직접 만든 미들웨어, `/health`, SIGTERM.

## 다루는 것

- `too many clients already`와 `max_connections`, 연결을 여는 시간과 SQL 시간의 차이.
- 풀만 넣으면 60명에서 멈추는 것과 그 까닭, 번호표를 `async def`에서 기다리는 까닭.
- 요청 도구를 같이 쓰면 연결 100개가 새 한계가 되는 것, 자리 수를 맞춘 앞뒤의 시간.
- 켜질 때 할 일을 건너뛰는 테스트, 다시 열 수 없는 풀.
- 요청 기록 한 줄, 배달 회사 실패 경고, 500의 문의 번호, 미들웨어 순서와 CORS.
- 데이터베이스가 꺼졌을 때의 503, 다시 켜졌을 때의 `check`.
- 프록시 헤더와 믿을 주소, 하던 요청을 마치고 꺼지기, 서버 수 × 풀 크기, 메모리에만 있는 값.

## 다루지 않는 것

- Dockerfile, 인증서, 비밀 보관함, 실제 배포(클라우드 과목). 쿠버네티스, Prometheus, 여러 서버에 나눠 보내기.
- `AsyncConnectionPool`, `FastAPI(lifespan=…)`은 노트에 이름만 적어요. 기록을 파일로 저장하기와 JSON 형식 기록은 넣지 않아요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s209`이고 테스트는 48개예요. `health.py`와 `logs.py`가 늘었어요. 클라우드 과목이 이 코드에서 시작해요. 켜는 명령은 `uv run fastapi run`, 상태 확인 주소는 `/health`, 포트는 8000이에요.

## 근거

- 화면과 숫자는 `209-fastapi-deploy-ready/tools/demo.py`가 2026-12-28에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, uvicorn 0.58.0, psycopg-pool 3.3.4, PostgreSQL 18.7로 실행한 결과예요. 시간은 세 번 재서 가운데 값을 썼고, 전체 값은 `tools/out/res.json`에 있어요.
- 프록시 헤더를 믿는 처음 값, 500 뒤에 연결을 끊는 것, `httpx2`의 연결 100개는 설치된 코드에서 확인했어요. `docker stop`의 10초는 [docker/cli 저장소의 설명서](https://github.com/docker/cli/blob/master/docs/reference/commandline/container_stop.md)에서 봤어요(2026-12-28).
- Ctrl+C, SIGTERM, SIGKILL은 Linux에서 보내 봤어요. Windows와 Mac에서는 실행하지 않았어요.
