# 207 Redis로 캐시와 요청 제한 범위

207 `fastapi-redis`(Redis로 캐시와 요청 제한, FastAPI 17강)는 메뉴판을 100번 열면 데이터베이스에도 100번 접속하는 장면에서 시작해요. Redis를 컨테이너로 켜서 메뉴를 60초 담아 두고, 로그인을 1분에 다섯 번으로 막고, 서버 두 개로 갈라진 16강의 대화방을 이어요. 16강 끝의 `~/cafe-api`(s206)를 이어 써요.

## 끝나면 할 수 있는 일

- `redis-cli`로 `set`, `get`, `del`, `ex`, `ttl`, `incr`, `expire`, `subscribe`, `publish`를 써요.
- 캐시에 없을 때만 데이터베이스에서 읽어 담고, 접속이 몇 번으로 줄었는지 세요.
- 저장이 끝난 다음에 캐시를 지우고, 그래도 수명을 남겨 두는 까닭을 말해요.
- `incr`와 `expire`를 묶어 횟수를 세고 429와 `Retry-After`를 보내요. 못 막는 시도도 말해요.
- Redis가 꺼졌을 때 기능마다 어떻게 할지 정해요.
- pub/sub와 `asyncio.create_task`로 두 서버의 대화방을 이어요.

## 앞에서 배운 것

- 컨테이너와 `docker exec`, `yield` 의존성과 `with`(136), `Settings`와 `.env`(189), `conftest.py`와 `monkeypatch`(190), 로그인과 `get_admin`(191), `scope="function"`(204), `async`, `await`, `gather`(205), WebSocket 대화방(16강, s206의 `chat.py`).
- 여기서 처음 나오는 것: Redis와 `redis-cli`, 키와 수명, `redis` 패키지, `json.dumps`와 `json.loads`로 담기, cache-aside, `pipeline`, 429와 `Retry-After`, pub/sub, `asyncio.create_task`와 `cancel`, `async for`, `redis.asyncio`, Redis의 번호 붙은 칸.

## 다루는 것

- 파이썬 변수에 담으면 서버마다 답이 달라지는 것, 모두에게 같은 답인지 먼저 묻는 것.
- `Depends(get_conn)`을 남기면 캐시에 있어도 접속하는 것.
- 저장 전에 지우면 다른 손님이 옛 가격을 다시 담는 것, 의존성이 끝나는 순서, 순서를 바꾸면 되살아나는 것, 남는 좁은 틈.
- `nx=True`와 `pipeline`을 빼면 생기는 일, 맞는 비밀번호로 들어오면 횟수를 지우는 것.
- `redis.Redis(host=…)`의 기본값이 꺼진 Redis에 10번 다시 시도하는 것, `socket_timeout`.
- 모델을 바꾼 뒤 옛 모양의 목록 때문에 나는 500, 사람마다 다른 답을 담으면 생기는 일.
- 테스트는 Redis의 1번 칸을 쓰는 것.

## 다루지 않는 것

- 목록, 해시 같은 다른 자료형(18강에서 필요한 것만), 영구 저장 설정, 클러스터, Lua 스크립트, 스트림.
- IP로 세기와 프록시 뒤의 손님 주소(19강), 기록 남기기와 `/health`(19강), 작업 큐(18강). 38쪽에서 이름만 적어요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s207`이고 테스트는 41개예요. `cache.py`와 `test_cache.py`가 늘었고 `settings.py`에 `redis_url`이 있어요. `chat.py`에서 `rooms`가 사라졌어요.

## 근거

- 화면과 숫자는 `207-fastapi-redis/tools/demo.py`가 2026-12-28에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, redis(파이썬) 8.2.1, Redis 8.12.2로 실행한 결과예요. 시간은 세 번 재서 가운데 값을 썼고, 다시 시도하는 시간은 다섯 번을 모두 적었어요. 전체 값은 `tools/out/res.json`에 있어요.
- 옛 가격이 다시 담기는 장면은 `db.py`에서 저장을 1초 늦춰 크게 만들었어요. 늦추지 않으면 600번에 0번이거나 1번이었어요.
- Windows와 Mac에서는 실행하지 않았어요.
