# FastAPI 26강 · 부하 테스트

> 고객 50명이 함께 로그인하면 상품 목록까지 1초 가까이 걸리는 문제를 Locust로 재현하고 고쳐요. 고객이 가입하고, 상품을 보고, 주문하는 순서를 파이썬 코드로 적은 뒤, 느린 5%가 500ms를 넘으면 실패하게 기준을 정해요. 같은 조건으로 고치기 전과 후를 재서 비교하고, 고객을 400명까지 늘려 어디서 한계가 오는지도 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/225-fastapi-load-test/fastapi-load-test-slides.html) · [PDF 받기](https://axroadmap.com/decks/225-fastapi-load-test/fastapi-load-test-slides.pdf) | [FastAPI 25강 · 화면과 API를 함께 보기](../224-fullstack-e2e) | [FastAPI 27강 · 상황에 맞는 상태 코드 고르기](../227-fastapi-status-codes) |

<!-- /curriculum:top -->

## 학습 목표

- 가입하고 로그인한 뒤 몇 초씩 쉬면서 상품을 보고 주문하는 고객의 행동을 코드로 적어요.
- 응답 시간은 가운데 값 대신 느린 5%(p95)로 판단하고, 통과 기준은 재기 전에 정해요.
- 로그인처럼 오래 걸리는 요청 때문에 다른 요청이 기다리는 곳을 찾아 고쳐요.
- 부하, 스트레스, 스파이크, 오래 켜기 테스트가 각각 무엇을 확인하는지 구별해요.
- 화면, API, E2E, 부하 테스트 가운데 어떤 테스트로 문제를 찾을 수 있는지 판단해요.

## 시작하기 전에

- **부하는 내 컴퓨터에서 켠 서버에만 보내요.** 허락 없이 다른 사람의 서버에 요청을 몰아 보내면 공격이에요. 이 강의에서는 배포한 우리 서버에도 보내지 않아요.
- [FastAPI 25강](../224-fullstack-e2e)을 마친 `~/shop-api`를 이어서 써요. 화면 폴더 `~/my-shop`은 실습 6번에서 E2E 테스트를 실행할 때만 써요.
- 25강을 안 했으면 23강 끝의 `~/shop-api`에 [`e2e_reset.py`](../224-fullstack-e2e/start/shop-api/e2e_reset.py)를 넣고 `docker exec my-pg createdb -U postgres shop_e2e`를 실행해요. 이때는 실습 6번의 `npx playwright test`를 건너뛰어요.
- `my-pg`와 `my-redis` 컨테이너를 켜요. 브라우저 탭이나 화상 회의처럼 CPU를 쓰는 프로그램은 닫아요.
- Windows에서는 명령을 Git Bash에서 실행해요.
- 컴퓨터 여러 대로 나눠 보내기, 배포한 서버에 보내기, 화면이 그려지는 속도 재기는 다루지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 낮 12시에만 느린 상품 목록 | 3~6 | 기능 테스트 결과, 50명일 때의 상품 목록, `load.py`로 보이지 않는 문제, 실제 고객의 행동 |
| 2 · 고객의 행동을 코드로 적기 | 7~13 | `.env.load`, `HttpUser`, `on_start`, `@task`, 실행 명령, 웹 화면 |
| 3 · 결과 읽고 통과 기준 정하기 | 14~17 | 표 읽기, 느린 5%, 재는 시간, 기준과 종료 코드 |
| 4 · 상품 목록이 느려지는 원인 고치기 | 18~24 | 비밀번호 해시, 연결 자리 10개, 연결과 프로세스 늘려 보기, 로그인 자리 제한, 다시 재기 |
| 5 · 부하 테스트의 네 종류 | 25~30 | 네 종류의 목적, 0ms로 통과한 테스트, `Viewer`, 200명, 400명, 5분 |
| 6 · 테스트마다 실행하는 시점 | 31~32 | 테스트를 실행하는 때, 문제와 테스트 짝짓기 |
| 정리 | 33~35 | 문제 해결 표, 한 장 요약 |

## 핵심 개념

### 사람이 몰릴 때만 느려지는 상황 (3~6쪽)

쇼핑몰에서 매일 낮 12시에 할인 쿠폰을 나눠 주기 시작한 뒤로, 그 시각만 되면 상품 목록이 늦게 뜬다는 문의가 들어와요. 담당자가 1시에 열어 보면 바로 뜨고, 서버 로그에도 오류가 없어요. 쿠폰을 받으려면 로그인해야 해서 12시에는 고객이 한꺼번에 로그인하지만, 1시에는 로그인하는 고객이 거의 없기 때문이에요.

기능 테스트로도 이 문제를 찾지 못해요. 요청을 한 번에 하나씩 보내고 응답 내용이 맞는지만 확인하거든요. 쇼핑몰 API의 상품 목록은 혼자 요청하면 2ms가 걸리지만, 50명이 함께 로그인하는 동안에는 느린 요청이 1초 가까이 걸려요. 그때도 상태 코드는 모두 200이에요.

### 부하 테스트로 알 수 있는 것 (5~6쪽)

부하 테스트는 여러 고객이 동시에 쓰는 상황을 만들어 응답 시간을 재는 테스트예요. 서비스를 공개하거나 큰 행사를 열기 전에 해 보면 코드를 고쳐야 하는지, 서버를 늘려야 하는지 판단할 수 있어요. 원인을 모른 채 서버부터 늘리면 비용만 늘고 느린 문제는 그대로 남기도 해요.

19강의 `load.py`는 주소 하나에 요청을 쉬지 않고 보내서 서버가 1초에 몇 번까지 처리하는지 쟀어요. 이번에는 Locust라는 도구로 가입, 로그인, 상품 조회, 주문을 섞어서 실제 고객처럼 요청해요. 로그인 때문에 상품 목록이 느려지는 문제는 두 요청을 함께 보내야 나타나기 때문이에요.

### 장점과 한계 (31~32쪽)

| 장점 | 한계 |
| --- | --- |
| 고객이 몰릴 때만 생기는 문제를 공개하기 전에 찾아요 | 응답 내용이 맞는지는 거의 확인하지 않아서 기능 테스트도 함께 실행해야 해요 |
| 고치기 전과 후를 숫자로 비교해요 | 결과가 컴퓨터마다 달라서, 내 컴퓨터에서 잰 값으로 실제 서버의 한계를 말할 수 없어요 |
| 코드를 고쳐야 하는 문제인지, 서버 성능이 부족한 문제인지 구분할 수 있어요 | 준비할 것이 많고, GitHub Actions처럼 빌려 쓰는 컴퓨터에서는 실행할 때마다 속도가 달라요 |

준비할 것이 많아서 PR마다 실행하기는 어려워요. 로그인처럼 오래 걸리는 기능을 추가했을 때나 큰 행사를 앞두고 실행해요.

### 느린 5%로 판단하기 (14~17쪽)

가운데 값만 보면 일부 고객이 오래 기다린 것을 놓쳐요. 실습에서도 상품 목록의 가운데 값은 3ms였지만 느린 쪽 요청은 1초 가까이 걸렸어요. 그래서 요청 100개를 빠른 순서로 세웠을 때 95번째 요청이 걸린 시간을 봐요. 이 강의에서는 "느린 5%"라고 부르고, 실무에서는 p95라고 적어요.

요청 수(`# reqs`)도 함께 확인해요. 요청을 한 번도 보내지 못하면 느린 5%가 0ms로 나와서 통과한 것처럼 보여요. 비교할 때는 고객 수, 접속 속도, 재는 시간을 똑같이 맞춰요. 로그인이 몰리는 처음 몇 초만 느려서, 같은 서버도 15초 동안 재면 940ms, 30초 동안 재면 280ms가 나왔어요.

통과 기준은 재기 전에 정해요. 결과를 먼저 보면 나온 숫자에 맞춰 기준을 느슨하게 잡기 쉬워요. 실습에서는 500ms로 정하고, 넘으면 명령이 실패로 끝나게 해요.

### 로그인이 몰리면 상품 목록도 느려지는 이유 (18~23쪽)

19강에서 `asyncio.Semaphore(10)`으로 데이터베이스 연결을 쓰는 요청을 한 번에 열 개로 제한했어요. 이렇게 동시에 실행되는 수를 제한하는 도구를 세마포어라고 해요. 자리가 열 개 있고, 자리를 얻은 요청만 연결을 쓰는 방식이에요.

가입과 로그인은 비밀번호를 해시하는 동안에도 이 자리를 돌려주지 않아요. 50명이 함께 로그인하면 로그인 요청이 열 자리를 모두 차지해요. 금방 끝나는 상품 목록도 자리를 얻어야 실행되기 때문에 앞의 로그인이 끝날 때까지 기다려요.

| 바꾼 것 | 50명일 때 상품 목록의 느린 5% | 200명일 때 |
| --- | --- | --- |
| 고치기 전 | 940ms | 6.6초 |
| 연결 10개를 40개로 | 72ms | 5.6초 |
| 서버 프로세스를 네 개로 | 66ms | 3.7초 |
| 로그인 자리를 두 개로 제한 | 6ms | 11ms |

50명은 15초 동안 쟀어요. 200명은 상품 목록만 보는 고객 열 명을 넣어 20초 동안 쟀어요. 연결이나 프로세스를 늘리면 50명까지는 빨라졌지만 200명에서 다시 느려졌어요. 로그인용 세마포어를 자리 두 개로 따로 만들면 로그인이 연결 자리를 두 개까지만 써요. 남은 여덟 자리를 상품 목록이 쓸 수 있어서 200명이 몰려도 11ms가 나왔어요.

비밀번호 해시는 유출됐을 때 원래 비밀번호를 알아내기 어렵도록 일부러 느리게 만든 계산이에요. 속도를 높이려고 더 가벼운 방식으로 바꾸면 안 돼요.

### 부하 테스트의 네 종류 (25~30쪽)

| 이름 | 만드는 상황 | 확인하는 것 |
| --- | --- | --- |
| 부하(load) | 예상한 만큼 고객이 접속해요 | 정한 기준을 지키는지 |
| 스트레스(stress) | 고객을 계속 늘려요 | 몇 명부터 느려지는지 |
| 스파이크(spike) | 고객이 갑자기 몰려요 | 버티고 원래 속도로 돌아오는지 |
| 오래 켜기(soak) | 같은 부하를 오래 유지해요 | 메모리와 연결 수가 계속 늘지 않는지 |

### 컴퓨터를 늘려야 할 때 (28~29쪽)

로그인 자리를 따로 제한해도 로그인 자체는 빨라지지 않아요. 해시할 비밀번호 수가 그대로여서, 고객이 두 배가 되면 로그인 시간도 두 배쯤 걸려요. 로그인까지 빨라져야 하면 CPU 코어를 늘려야 해요. 비용이 드는 일이니 그만큼 고객이 몰릴 일이 실제로 있는지 먼저 확인해요.

## 실습

완성한 코드는 [s225 폴더](../131-fastapi-first/tools/shop-api-steps/s225)의 `locustfile.py`와 `auth.py`예요. 시간은 컴퓨터마다 다르게 나오니, 아래 숫자와 같은지보다 고친 뒤에 줄어드는지를 확인해요.

### 1. 준비하기 (7~8쪽)

테스트용 데이터베이스에 연결하는 설정 파일을 만들고 Locust를 설치해요. 설정 파일에는 비밀번호가 있으니, 커밋하거나 이미지에 넣는 일이 없도록 `.gitignore`와 `.dockerignore`에 적어요.

```bash
cd ~/shop-api
sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load
echo 'REDIS_URL=redis://localhost:6379/2' >> .env.load
echo .env.load >> .gitignore
echo .env.load >> .dockerignore
uv add --dev locust
```

첫 번째 터미널에서 테이블을 새로 만들고 서버를 켜요. 앞으로 **테스트할 때마다** 서버를 `Ctrl+C`로 끄고 이 두 줄을 다시 실행해요.

```bash
uv run --env-file .env.load e2e_reset.py
uv run --env-file .env.load fastapi run --host 127.0.0.1
```

두 번째 터미널에서 상품 목록과 로그인의 응답 시간을 한 번씩 재요.

```bash
cd ~/shop-api
curl -s -o /dev/null -w "%{time_total}초\n" localhost:8000/products
curl -s -o /dev/null -w "%{time_total}초\n" localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
```

### 2. 상품 목록만 보는 고객 (9쪽)

`locustfile.py`를 만들어요.

```python
from locust import HttpUser, between, task


class Customer(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)

    @task(6)
    def read_products(self):
        self.client.get("/products")
```

고객 한 명만 보내서 오류가 없는지 확인해요.

```bash
uv run locust --headless -u 1 -r 1 -t 5s --only-summary
```

`/products` 줄의 `# fails`가 0이면 돼요. 서버를 `--env-file` 없이 켜면 다음 단계부터 실습용 `shop_demo`에 고객이 저장되니, 첫 번째 터미널의 명령을 한 번 더 확인해요.

### 3. 로그인하고 주문하는 고객 (10~14쪽)

맨 위의 import 한 줄을 다음 코드로 바꿔요.

```python
from random import randint
from uuid import uuid4

from locust import HttpUser, between, task

PASSWORD = "shop-pass-1"
```

고객마다 처음에 한 번 가입하고 로그인하도록 `wait_time` 아래에 추가해요.

```python
    def on_start(self):
        name = f"load-{uuid4().hex[:8]}"
        self.client.post("/users", json={"name": name, "password": PASSWORD})
        res = self.client.post("/token", data={"username": name, "password": PASSWORD})
        token = res.json()["access_token"]
        self.client.headers["Authorization"] = f"Bearer {token}"
```

클래스 맨 아래에 상품 하나 보기와 주문하기를 추가해요.

```python
    @task(3)
    def read_product(self):
        self.client.get(f"/products/{randint(1, 4)}", name="/products/{id}")

    @task(1)
    def order(self):
        self.client.post("/orders", json={"productId": 1, "qty": 1})
        self.client.get("/orders")
```

고객 50명을 한꺼번에 보내요.

```bash
uv run locust --headless -u 50 -r 50 -t 15s --only-summary
```

실습용 `shop_demo`에 저장된 테스트 고객이 없는지 확인해요. `0`이 나와야 해요.

```bash
docker exec my-pg psql -U postgres -d shop_demo -tc "SELECT count(*) FROM users WHERE name LIKE 'load-%'"
```

Locust 결과의 두 번째 표에서 `GET /products` 줄의 50% 열과 95% 열을 비교해요. 그래프로 보고 싶으면 `uv run locust --web-host 127.0.0.1`을 실행하고 `http://127.0.0.1:8089`를 열어요.

### 4. 기준 적기 (17쪽)

`from locust import` 줄의 `between,` 뒤에 `events,`를 넣고, 파일 맨 아래에 아래 코드를 추가해요.

```python
@events.quitting.add_listener
def check(environment, **kwargs):
    products = environment.stats.get("/products", "GET")
    slow = products.get_response_time_percentile(0.95)
    failed = environment.stats.total.fail_ratio
    print(f"상품 목록 느린 5% {slow:.0f}ms, 실패 {failed:.1%}")
    if slow > 500:
        environment.process_exit_code = 1
```

서버를 새로 켜고 3번의 `locust` 명령을 다시 실행한 다음 바로 `echo $?`를 실행해요. 방금 끝난 명령의 종료 코드가 나와요. `0`이면 성공이고, `1`이면 기준을 넘었거나 실패한 요청이 있는 거예요. 컴퓨터가 빨라서 `0`이 나오면 `-u 100 -r 100`으로 늘려요.

### 5. 로그인 자리를 두 개로 제한하기 (18~23쪽)

`auth.py` 맨 위에 `import asyncio`를 넣고, `LOGIN_AGAIN` 아래에 추가해요.

```python
login_turns = asyncio.Semaphore(2)


async def wait_login():
    async with login_turns:
        yield


slow = [Depends(wait_login, scope="function")]
```

비밀번호를 해시하는 함수는 `create_user`와 `login`이에요. 두 함수의 데코레이터 줄을 차례로 아래처럼 바꿔요.

```python
@router.post("/users", status_code=201, dependencies=slow)
```

```python
@router.post("/token", dependencies=slow)
```

서버를 새로 켜고 4번과 같은 명령을 실행해요. 상품 목록의 느린 5%가 크게 줄고 `echo $?`는 `0`이 나와요. 로그인 시간은 거의 그대로예요.

### 6. 기능 테스트 다시 실행하기 (24쪽)

켜 둔 서버를 끄고 실행해요.

```bash
uv run pytest -q
cd ~/my-shop && npx playwright test
```

`66 passed`와 `4 passed`가 나오면 `~/shop-api`의 변경을 `locustfile.py`까지 함께 커밋해요.

### 7. 200명 보내기 (26~28쪽)

고치기 전의 상태를 보려고 `auth.py`의 `dependencies=slow` 두 곳을 잠시 지우고 서버를 새로 켜요. 그런 다음 200명을 8초 동안 보내요.

```bash
cd ~/shop-api
uv run locust --headless -u 200 -r 200 -t 8s --only-summary
```

느린 5%가 `0ms`이고 `/products` 줄의 `# reqs`가 0이면, 200명이 모두 가입과 로그인을 기다리느라 상품 목록을 한 번도 요청하지 못했다는 뜻이에요. 0이 아니면 `-t 4s`로 줄여 봐요. `spawn rate is very high`라는 경고는 200명을 한꺼번에 보내서 나오는 것이라 무시해도 돼요.

로그인이 밀려 있어도 상품 목록의 응답 시간을 재도록, `@events.quitting.add_listener` 줄 위에 상품 목록만 보는 고객을 추가해요.

```python
class Viewer(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)
    fixed_count = 10

    @task
    def read_products(self):
        self.client.get("/products")
```

서버를 새로 켜고 시간을 `-t 20s`로 바꿔 다시 보내요. 이번에는 느린 5%가 몇 초로 나와요. 지웠던 `dependencies=slow` 두 곳을 되돌리고 서버를 새로 켠 다음, 같은 명령을 한 번 더 실행해서 비교해요. 끝나면 `locustfile.py`를 다시 커밋해요.

### 8. 고객 늘리기와 오래 켜기 (29~30쪽)

`-u`와 `-r`을 50, 100, 200, 400으로 바꿔 가며 30초씩 보내고, `POST /token`의 가운데 값을 적어 비교해요. 시간이 있으면 고객 50명으로 `-t 5m`을 실행해 두고 다른 터미널에서 연결 수를 조회해요. 서버가 쓰는 메모리는 작업 관리자나 활성 상태 보기에서 `python`을 찾아 확인해요.

```bash
docker exec my-pg psql -U postgres -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_e2e'"
```

### 변형: 주문을 확인하는 관리자 추가하기

고객이 몰리는 동안에도 관리자는 주문 목록을 계속 새로고침해요. `Boss` 클래스를 만들어 `boss`로 로그인하고, 3~5초마다 `/orders`를 요청하게 해요. 200명이 몰릴 때 관리자의 주문 목록은 얼마나 걸리나요?

힌트: `boss` 계정은 `e2e_reset.py`가 이미 만들어 두어서 가입하지 않아도 돼요. `fixed_count`는 1로 정하고, `name`을 넣어 고객의 `/orders`와 따로 기록해요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `uv run --env-file .env.load …` | `.env.load`의 값을 환경 변수로 넣고 실행하기 |
| `uv run locust --headless -u 50 -r 50 -t 15s --only-summary` | 고객 50명을 한꺼번에 보내고 15초 동안 재기 |
| `uv run locust --web-host 127.0.0.1` | 웹 화면에서 그래프로 보기 (8089번 포트) |
| `echo $?` | 방금 끝난 명령의 종료 코드 보기 |
| `@task(6)`, `fixed_count = 10` | 함수를 고르는 비율, 항상 유지할 고객 수 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ConnectionRefusedError` | 서버가 켜져 있지 않아요 | 첫 번째 터미널에서 `fastapi run` 명령을 실행해요 |
| `KeyError: 'access_token'` | 로그인이 거절됐어요 | `uv run locust Customer --headless -u 1 -r 1 -t 5s --only-summary`로 한 명만 보내서 어느 주소의 `# fails`가 0이 아닌지 확인해요 |
| 실습용 `shop_demo`에 이름이 `load-`로 시작하는 고객이 생겼어요 | 서버를 `--env-file` 없이 켰어요 | 서버를 끄고 `uv run --env-file .env.load fastapi run --host 127.0.0.1`로 다시 켜요 |
| `테스트용 저장소가 아니라서 지우지 않았어요` | `--env-file`을 빠뜨렸어요 | `uv run --env-file .env.load e2e_reset.py`를 실행해요 |
| `database "shop_e2e" does not exist` | 25강에서 만든 데이터베이스가 없어요 | `docker exec my-pg createdb -U postgres shop_e2e`를 실행해요 |
| 느린 5%가 `0ms`인데 통과해요 | 상품 목록을 한 번도 요청하지 못했어요 | `# reqs`를 확인하고 `Viewer`를 추가해요 |
| 실행할 때마다 숫자가 많이 달라요 | 다른 프로그램도 CPU를 써요 | 프로그램을 닫고 세 번 재서 가운데 값을 써요 |
| `429`가 나와요 | 같은 이름으로 여러 번 로그인했어요 | `uuid4`로 고객마다 다른 이름을 만들어요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s225`예요. 25강 끝(`s224`)에 `locustfile.py`를 추가하고 `auth.py`를 고쳤어요. `demo.py`는 5분짜리 테스트까지 포함해 25분쯤 걸리고 8000번 포트를 써요. 재는 동안 다른 프로그램은 실행하지 마세요.

```bash
PG_CONTAINER=my-pg REDIS_CONTAINER=my-redis APP=~/my-shop python3 tools/demo.py
SHOP_API=~/shop-api node tools/shots.js && python3 tools/gen.py slides && python3 tools/practice.py
```

- 버전: Locust 2.49.0, uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7, Redis 8. 2026년 12월 30일에 코어 네 개짜리 Linux에서 실행했어요.
- 서버와 Locust를 같은 컴퓨터에서 실행했어요. 테스트마다 테이블을 새로 만들고 서버를 새로 켰어요. 고치기 전과 후는 다섯 번, 다른 해결 방법과 로그인 자리 수 비교는 세 번 실행해서 가운데 값을 적었어요. 200명과 고객을 늘리는 테스트는 한 번씩만 쟀어요.
- 슬라이드의 표는 열을 줄여 옮겼어요. Locust가 줄 앞에 붙이는 시각과 컴퓨터 이름은 뺐어요.
- Windows와 Mac에서는 실행해 보지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 25강 · 화면과 API를 함께 보기](../224-fullstack-e2e) · [커리큘럼](../README.md) · [다음: FastAPI 27강 · 상황에 맞는 상태 코드 고르기 →](../227-fastapi-status-codes)

<!-- /curriculum:nav -->
