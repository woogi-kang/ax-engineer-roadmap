# FastAPI 26강 · 부하 테스트

> 신청이 열리는 시각이나 출근 시간처럼, 사람이 한꺼번에 들어올 때만 느려지는 서비스가 있어요. 기능 테스트는 모두 통과하니 미리 알기 어려워요. 이 강의에서는 사용자 50명이 함께 들어오는 순간을 Locust로 만들고, 어디에서 기다리는지 찾아 고쳐요. 기준을 먼저 적어 두고 고치기 전과 뒤를 견줘요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/225-fastapi-load-test/fastapi-load-test-slides.html) · [PDF 받기](https://axroadmap.com/decks/225-fastapi-load-test/fastapi-load-test-slides.pdf) | [FastAPI 25강 · 화면과 API를 함께 보기](../224-fullstack-e2e) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- 로그인하고, 읽느라 쉬고, 다시 누르는 사용자를 코드로 적어요.
- 가운데 값 대신 느린 5%를 읽고, 재기 전에 기준을 적어요.
- 가벼운 요청이 무거운 요청 뒤에서 기다리는 자리를 찾아 줄을 나눠요.
- 부하, 스트레스, 스파이크, 오래 켜기가 무엇을 보는지 구별해요.
- 고장마다 화면, API, E2E, 부하 테스트 가운데 무엇이 알려 주는지 정해요.

## 시작하기 전에

- **부하는 내 컴퓨터에서 켠 서버에만 보내요.** 남의 서버에 요청을 몰아 보내면 공격이에요. 배포한 우리 서버에도 오늘은 안 해요.
- 실습 앱은 앞 강의부터 이어 온 주문 앱이에요. 실습과 슬라이드에서는 사용자를 손님(`Guest`), 목록 조회(`GET /menus`)를 메뉴판이라고 불러요.
- [FastAPI 25강](../224-fullstack-e2e) 끝의 `~/cafe-api`에서 이어 해요. 화면 폴더 `~/my-cafe`는 마지막에 E2E를 돌릴 때만 써요.
- 25강을 안 했으면 23강 끝의 `~/cafe-api`에 [`e2e_reset.py`](../224-fullstack-e2e/start/cafe-api/e2e_reset.py)를 넣고 `docker exec my-pg createdb -U postgres shop_e2e`를 쳐요.
- `my-pg`와 `my-redis` 컨테이너를 켜요. 브라우저 탭, 화상 회의처럼 CPU를 쓰는 프로그램은 닫아요.
- Windows는 Git Bash에서 쳐요.
- 다루지 않아요: 컴퓨터 여러 대로 나눠 보내기, 배포한 서버에 보내기, 화면이 그려지는 빠르기 재기.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 점심시간에만 느린 메뉴판 | 3~6 | 모두 통과, 50명일 때의 목록, `load.py`가 못 본 것, 진짜 사용 모습 |
| 2 · 손님을 코드로 적기 | 7~13 | `.env.load`, `HttpUser`, `on_start`, `@task`, 명령, 웹 화면 |
| 3 · 숫자를 읽고 기준 정하기 | 14~17 | 표 읽기, 느린 5%, 재는 시간, 기준과 종료 코드 |
| 4 · 메뉴판이 왜 기다릴까 | 18~24 | 비밀번호 해시, 번호표 열 장, 늘려 보기, 줄 나누기, 다시 재기 |
| 5 · 부하의 네 가지 모양 | 25~30 | 네 가지 이름, 0ms로 통과, `Viewer`, 200명, 늘려 가기, 5분 |
| 6 · 언제 무엇을 돌릴까 | 31~32 | 돌리는 때, 고장과 테스트 짝짓기 |
| 정리 | 33~35 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 어떤 상황에서 필요한가요? (3~6쪽)

아침 아홉 시에 사내 시스템이 느려진다는 문의가 와요. 개발자가 열어 보면 멀쩡해요. 문의한 사람은 목록 화면만 열었고, 서버 기록에는 오류가 하나도 없어요. 아홉 시에는 모두가 한꺼번에 로그인하고, 혼자 확인하는 열 시에는 아무도 로그인하지 않거든요.

지금까지 쓴 테스트는 이런 고장을 못 알려 줘요. 한 번에 한 명씩, 답이 맞는지만 보니까요. 실습 앱에서도 혼자 열면 2ms인 목록이, 50명이 함께 로그인하는 동안에는 느린 쪽 요청이 1초 가까이 걸려요. 상태 코드는 모두 200이에요.

### 무엇을, 왜 배우나요?

부하 테스트는 많은 사용자가 동시에 쓰는 상황을 만들어서 얼마나 빨리 답하는지 재는 일이에요. 서비스를 공개하기 전에 재 보면 코드를 고칠지, 컴퓨터를 늘릴지 정할 수 있어요. 원인을 모르고 컴퓨터부터 늘리면 돈은 나가는데 느린 것은 남기도 해요.

19강의 `load.py`는 주소 하나를 쉬지 않고 불렀어요. 서버가 어디까지 버티는지 볼 때 알맞아요. 오늘은 로그인과 조회와 등록이 섞인 진짜 사용 모습을 만들어요. 여러 요청이 섞일 때만 생기는 문제를 보려는 거예요.

### 장점과 한계 (31~32쪽)

| 장점 | 한계 |
| --- | --- |
| 사람이 몰릴 때만 생기는 고장을 미리 봐요 | 답이 맞는지는 거의 안 봐요. 기능 테스트를 함께 돌려야 해요 |
| 고치기 전과 뒤를 숫자로 견줘요 | 숫자는 컴퓨터마다 달라요. 내 컴퓨터의 숫자로 실제 서버의 한계를 말할 수 없어요 |
| 코드로 고칠 문제인지, 컴퓨터가 모자란 문제인지 가려 줘요 | 준비가 많고, 빌려 쓰는 컴퓨터에서는 빠르기가 그때그때 달라요. PR마다 돌리기보다 큰 변경이나 행사 전에 해요 |

### 느린 5%를 봐요 (14~16쪽)

느린 5%는 요청 100개를 빠른 순서로 세웠을 때 95번째 요청이 걸린 시간이에요. 다른 곳에서는 p95라고 적어요.

| 볼 것 | 까닭 |
| --- | --- |
| `95%` 칸 | 가운데 값이 3ms여도 뒤쪽 사람은 1초 가까이 기다릴 수 있어요 |
| `# reqs` | 한 번도 못 쟀으면 0ms로 나와요 |
| 사용자 수, 속도, 시간 | 같은 서버도 15초를 재면 940ms, 30초를 재면 280ms예요. 견줄 때는 똑같이 맞춰요 |

재기 전에 얼마면 괜찮은지도 적어요. 숫자를 보고 나서 정하면 늘 괜찮다고 하게 돼요. 실습에서는 500ms로 정하고, 넘으면 명령이 실패로 끝나게 해요.

### 무거운 일과 가벼운 일이 한 줄에 서면 (18~23쪽)

19강에서 한 번에 열 요청만 데이터베이스 연결을 쓰도록 번호표(`asyncio.Semaphore`) 열 장을 만들었어요. 가입과 로그인은 비밀번호를 계산하는 동안에도 번호표를 쥐고 있어요. 50명이 함께 로그인하면 로그인이 열 장을 모두 쥐고, 금방 끝날 목록 조회는 그 뒤에서 기다려요.

| 바꾼 것 | 50명, 목록의 느린 5% | 200명 |
| --- | --- | --- |
| 그대로 | 940ms | 6.6초 |
| 연결 10개를 40개로 | 72ms | 5.6초 |
| 서버 프로세스를 네 개로 | 66ms | 3.7초 |
| 로그인용 번호표 두 장 | 6ms | 11ms |

수를 늘린 두 방법은 50명에는 통했지만 200명에서 다시 느려졌어요. 무거운 일만 따로 줄을 세우니 200명이 와도 목록 조회가 기다리지 않아요. 비밀번호 계산은 일부러 느리게 만든 것이라 가볍게 바꾸지 않아요.

### 부하의 네 가지 모양 (25~30쪽)

| 이름 | 만드는 상황 | 보는 것 |
| --- | --- | --- |
| 부하 | 예상한 만큼 들어와요 | 기준 안에 드는지 |
| 스트레스 | 계속 늘어나요 | 어디부터 느려지는지 |
| 스파이크 | 갑자기 몰려요 | 버티고 돌아오는지 |
| 오래 켜기 | 계속 켜 둬요 | 메모리와 연결이 안 느는지 |

### 코드로 풀 것과 컴퓨터로 풀 것 (28~29쪽)

줄을 나눠도 로그인은 빨라지지 않아요. 계산할 비밀번호의 수가 그대로니까요. 사용자가 두 배면 로그인도 두 배쯤 걸려요. 여기서부터는 코어가 더 있어야 해요. 그 전에 그만큼 몰릴 일이 정말 있는지부터 물어봐요.

## 실습

다 쓴 파일은 [완성 코드](../131-fastapi-first/tools/cafe-api-steps/s225)의 `locustfile.py`와 `auth.py`예요. 숫자는 컴퓨터마다 달라요. 흐름이 같으면 돼요.

### 1. 준비하기 (7~8쪽)

테스트용 데이터베이스를 보는 설정 파일을 만들어요. 비밀번호가 들어 있으니 커밋하지 않게 적어요.

```bash
cd ~/cafe-api
sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load
echo 'REDIS_URL=redis://localhost:6379/2' >> .env.load
echo .env.load >> .gitignore
echo .env.load >> .dockerignore
uv add --dev locust
```

첫 번째 터미널에서 표를 새로 만들고 서버를 켜요. 앞으로 **테스트할 때마다** `Ctrl+C`로 끄고 이 두 줄을 다시 쳐요.

```bash
uv run --env-file .env.load e2e_reset.py
uv run --env-file .env.load fastapi run --host 127.0.0.1
```

두 번째 터미널에서 메뉴판과 로그인을 한 번씩 재요.

```bash
cd ~/cafe-api
curl -s -o /dev/null -w "%{time_total}초\n" localhost:8000/menus
curl -s -o /dev/null -w "%{time_total}초\n" localhost:8000/token -d "username=haneul" -d "password=cafe-pass-1"
```

### 2. 메뉴판만 보는 손님 (9쪽)

`locustfile.py`를 만들어요.

```python
from locust import HttpUser, between, task


class Guest(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)

    @task(6)
    def read_menus(self):
        self.client.get("/menus")
```

한 명만 보내서 오류가 없는지 봐요.

```bash
uv run locust --headless -u 1 -r 1 -t 5s --only-summary
```

`/menus` 줄의 `# fails`가 0이면 돼요. 서버가 `--env-file` 없이 켜졌으면 연습용 `shop_demo`에 사용자가 쌓이니, 첫 번째 터미널의 명령을 한 번 더 봐요.

### 3. 로그인하고 주문하는 손님 (10~14쪽)

맨 위 한 줄을 이렇게 바꿔요.

```python
from random import randint
from uuid import uuid4

from locust import HttpUser, between, task

PASSWORD = "cafe-pass-1"
```

`wait_time` 아래에 들어올 때 할 일을 적어요.

```python
    def on_start(self):
        name = f"load-{uuid4().hex[:8]}"
        self.client.post("/users", json={"name": name, "password": PASSWORD})
        res = self.client.post("/token", data={"username": name, "password": PASSWORD})
        token = res.json()["access_token"]
        self.client.headers["Authorization"] = f"Bearer {token}"
```

맨 아래에 할 일 두 가지를 더해요.

```python
    @task(3)
    def read_menu(self):
        self.client.get(f"/menus/{randint(1, 4)}", name="/menus/{id}")

    @task(1)
    def order(self):
        self.client.post("/orders", json={"menuId": 1, "qty": 1})
        self.client.get("/orders")
```

쉰 명을 한꺼번에 보내요.

```bash
uv run locust --headless -u 50 -r 50 -t 15s --only-summary
```

테스트용 데이터베이스를 쓰고 있는지 한 번 확인해요. `0`이 나와야 해요.

```bash
docker exec my-pg psql -U postgres -d shop_demo -tc "SELECT count(*) FROM users WHERE name LIKE 'load-%'"
```

`GET /menus` 줄에서 50% 칸과 95% 칸을 견줘 봐요. 그래프로 보고 싶으면 `uv run locust --web-host 127.0.0.1`을 치고 `http://127.0.0.1:8089`를 열어요.

### 4. 기준 적기 (17쪽)

`from locust import` 줄의 `between,` 뒤에 `events,`를 넣고, 파일 맨 아래에 더해요.

```python
@events.quitting.add_listener
def check(environment, **kwargs):
    menus = environment.stats.get("/menus", "GET")
    slow = menus.get_response_time_percentile(0.95)
    failed = environment.stats.total.fail_ratio
    print(f"메뉴판 느린 5% {slow:.0f}ms, 실패 {failed:.1%}")
    if slow > 500:
        environment.process_exit_code = 1
```

서버를 새로 켜고 3번의 명령을 다시 친 다음 바로 `echo $?`를 쳐요. `echo $?`는 방금 끝난 명령이 남긴 숫자를 보여 줘요. `0`이면 성공, `1`이면 기준을 넘었거나 실패한 요청이 있는 거예요. 컴퓨터가 빨라서 `0`이 나오면 `-u 100 -r 100`으로 늘려요.

### 5. 로그인만 따로 줄 세우기 (18~23쪽)

`auth.py` 맨 위에 `import asyncio`를 넣고, `LOGIN_AGAIN` 아래에 더해요.

```python
login_turns = asyncio.Semaphore(2)


async def wait_login():
    async with login_turns:
        yield


slow = [Depends(wait_login, scope="function")]
```

비밀번호를 계산하는 곳은 `create_user`와 `login` 두 곳이에요. 함수 위쪽 줄을 하나씩 바꿔요.

```python
@router.post("/users", status_code=201, dependencies=slow)
```

```python
@router.post("/token", dependencies=slow)
```

서버를 새로 켜고 똑같은 명령을 쳐요. 메뉴판의 느린 5%가 크게 줄고 `echo $?`가 `0`이에요. 로그인 시간은 거의 그대로예요.

### 6. 틀리지 않았는지 보기 (24쪽)

켜 둔 서버를 끄고 돌려요.

```bash
uv run pytest -q
cd ~/my-cafe && npx playwright test
```

`66 passed`와 `4 passed`가 나오면 `~/cafe-api`를 커밋해요. `locustfile.py`도 함께 넣어요.

### 7. 200명 보내기 (26~28쪽)

`auth.py`의 `dependencies=slow` 두 곳을 잠깐 지우고 서버를 새로 켜요. 짧게 200명을 보내요.

```bash
cd ~/cafe-api
uv run locust --headless -u 200 -r 200 -t 8s --only-summary
```

느린 5%가 `0ms`이고 `/menus` 줄의 `# reqs`가 0이면, 아무도 메뉴판까지 못 간 거예요. 0이 아니면 `-t 4s`로 줄여 봐요. `spawn rate is very high`라는 경고는 한꺼번에 보내서 나온 거라 그냥 둬요. `check` 위에 메뉴판만 보는 손님을 더해요.

```python
class Viewer(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)
    fixed_count = 10

    @task
    def read_menus(self):
        self.client.get("/menus")
```

서버를 새로 켜고 `-t 20s`로 다시 보내 봐요. 이번에는 몇 초가 나와요. `dependencies=slow` 두 곳을 되돌리고 한 번 더 보내서 견줘요. 끝나면 `locustfile.py`를 다시 커밋해요.

### 8. 늘려 가기와 오래 켜기 (29~30쪽)

`-u`와 `-r`을 50, 100, 200, 400으로 바꿔 가며 30초씩 보내고, `POST /token`의 가운데 값이 어떻게 변하는지 적어요. 시간이 있으면 `-t 5m`으로 보내 놓고 다른 터미널에서 연결 수를 봐요. 서버가 쓰는 메모리는 작업 관리자나 활성 상태 보기에서 `python`을 찾아봐요.

```bash
docker exec my-pg psql -U postgres -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_e2e'"
```

### 변형: 사장님도 들어와요

사장님 한 명이 가게를 보고 있어요. `Boss` 클래스를 만들어 `boss`로 로그인하고, 3~5초마다 `/orders`를 보게 해요. 200명이 몰릴 때 사장님의 주문 목록은 얼마나 걸리나요? 힌트: 가입은 안 해도 돼요. `e2e_reset.py`가 넣어 뒀어요. `fixed_count`는 1이고, `name`으로 손님의 `/orders`와 따로 세요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `uv run --env-file .env.load …` | 이 파일의 값을 환경 변수로 넣고 실행하기 |
| `uv run locust --headless -u 50 -r 50 -t 15s --only-summary` | 50명이 한꺼번에 와서 15초 동안 쓰기 |
| `uv run locust --web-host 127.0.0.1` | 그래프로 보기 (8089번) |
| `echo $?` | 방금 끝난 명령의 종료 코드 보기 |
| `@task(6)`, `fixed_count = 10` | 얼마나 자주, 늘 몇 명 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `ConnectionRefusedError` | 서버가 안 켜졌어요 | 첫 번째 터미널에서 `fastapi run`을 켜요 |
| `KeyError: 'access_token'` | 로그인이 거절됐어요 | `uv run locust Guest --headless -u 1 -r 1 -t 5s --only-summary`로 한 명만 보내 `# fails`를 봐요 |
| 연습용 앱에 `load-`로 시작하는 사용자가 생겼어요 | 서버를 `--env-file` 없이 켰어요 | 서버를 끄고 `uv run --env-file .env.load fastapi run --host 127.0.0.1`로 다시 켜요 |
| `테스트용 저장소가 아니라서 지우지 않았어요` | `--env-file`을 빼먹었어요 | `uv run --env-file .env.load e2e_reset.py` |
| `database "shop_e2e" does not exist` | 25강의 데이터베이스가 없어요 | `docker exec my-pg createdb -U postgres shop_e2e` |
| 느린 5%가 `0ms`인데 통과해요 | 메뉴판을 한 번도 못 쟀어요 | `# reqs`를 보고 `Viewer`를 넣어요 |
| 돌릴 때마다 숫자가 많이 달라요 | 다른 프로그램도 CPU를 써요 | 프로그램을 닫고 세 번 재서 가운데 값을 써요 |
| `429`가 나와요 | 한 이름으로 여러 번 로그인했어요 | 이름에 `uuid4`를 넣어요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/cafe-api-steps/s225`예요. 25강 끝(`s224`)에 `locustfile.py`를 더하고 `auth.py`를 고쳤어요. `demo.py`는 25분쯤 걸리고 8000번을 써요. 5분짜리 테스트가 들어 있어요. 재는 동안 다른 프로그램을 돌리지 않아요.

```bash
PG_CONTAINER=my-pg REDIS_CONTAINER=my-redis APP=~/my-cafe python3 tools/demo.py
CAFE_API=~/cafe-api node tools/shots.js && python3 tools/gen.py slides && python3 tools/practice.py
```

- 버전: Locust 2.49.0, uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7, Redis 8. 2026년 12월 30일에 코어 네 개짜리 Linux에서 실행했어요.
- 서버와 Locust를 같은 컴퓨터에서 돌렸어요. 테스트마다 표를 새로 만들고 서버를 새로 켰어요. 고치기 전과 뒤는 다섯 번, 해결책과 번호표 수 비교는 세 번 돌려 가운데 값을 적었고, 200명과 늘려 가기는 한 번씩이에요.
- 슬라이드의 표는 칸을 줄여 옮겼어요. Locust가 줄 앞에 붙이는 시각과 컴퓨터 이름은 뺐어요.
- Windows와 Mac에서는 돌려 보지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 25강 · 화면과 API를 함께 보기](../224-fullstack-e2e) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
