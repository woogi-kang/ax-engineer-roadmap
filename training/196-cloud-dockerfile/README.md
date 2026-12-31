# AWS와 GCP 5강 · 앱을 이미지로 묶기

> 내 컴퓨터에서 잘 돌던 카페 API를 다른 컴퓨터에서 켜려면 uv, 파이썬, 패키지, 데이터베이스 주소가 모두 맞아야 해요. 이번에는 Dockerfile 여섯 줄로 앱과 실행 환경을 한 덩어리로 묶어요. 묶은 뒤에 만나는 문제 네 가지(밖에서 안 열림, 비밀번호가 딸려 감, 데이터베이스를 못 찾음, 고칠 때마다 느림)를 하나씩 고쳐요. 다음 강의에서 이 이미지를 AWS와 GCP에 올려요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/196-cloud-dockerfile/cloud-dockerfile-slides.html) · [PDF 받기](https://axroadmap.com/decks/196-cloud-dockerfile/cloud-dockerfile-slides.pdf) | [AWS와 GCP 4강 · SSH로 서버에 들어가기](../195-cloud-ssh) | [AWS와 GCP 6강 · 컨테이너로 배포하기](../197-cloud-deploy) |

<!-- /curriculum:top -->

> 출력 칸은 Docker 29.10.2로 실제로 받은 결과예요. 이미지 ID, 걸린 시간, 크기는 컴퓨터마다 달라요.

## 학습 목표

- Dockerfile의 `FROM`, `WORKDIR`, `COPY`, `RUN`, `CMD`가 각각 언제 실행되는지 말해요.
- 컨테이너 안의 `127.0.0.1`이 내 컴퓨터가 아니라는 것을 알고, 서버를 `0.0.0.0`에서 켜요.
- 데이터베이스 주소와 비밀 키를 켤 때 환경 변수로 줘서, 같은 이미지를 여러 곳에서 켜요.
- `.dockerignore`로 비밀번호 파일이 이미지에 들어가지 않게 막아요.
- 복사하는 순서를 바꿔 다시 만드는 시간을 줄여요.
- 에이전트가 쓴 Dockerfile을 빌드, 요청, 파일 목록 세 가지로 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `docker run -p`, `docker logs`, 이미지와 컨테이너 | Docker와 데이터베이스 1강 |
| `docker compose up -d` | Docker와 데이터베이스 2강 |
| FastAPI로 만든 API 서버와 `uv` | FastAPI 13강 |
| 로컬 모델로 도는 Claude Code, `show_run.py` | AI 에이전트와 하네스 2강 |

8000번 포트를 써요. 켜 둔 `fastapi dev`가 있으면 먼저 `Ctrl+C`로 꺼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 새 서버에 없는 다섯 가지, Dockerfile의 줄이 실행되는 때 |
| 2 · 첫 이미지 | 5~9 | 가장 짧은 Dockerfile, `127.0.0.1`과 `0.0.0.0` |
| 3 · 비밀 값과 데이터베이스 | 10~15 | 딸려 간 `.env`, `.dockerignore`, 켤 때 주는 값, compose |
| 4 · 빠르게 다시 만들기 | 16~18 | 층과 `CACHED`, 복사하는 순서 |
| 5 · 올리기 전에 | 19~21 | `PORT`, CPU 종류, 이미지 저장소 |
| 6 · 에이전트에게 맡기면 | 22~23 | 규칙이 없을 때와 있을 때, 확인할 세 가지 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 줄 | 하는 일 | 언제 |
| --- | --- | --- |
| `FROM` | 시작할 이미지를 골라요 | 만들 때 |
| `WORKDIR` | 이미지 안에서 일할 폴더를 정해요 | 만들 때 |
| `COPY` | 내 파일을 이미지에 넣어요 | 만들 때 |
| `RUN` | 명령을 실행하고 그 결과를 이미지에 남겨요 | 만들 때 |
| `CMD` | 컨테이너를 켤 때 실행할 명령을 적어 둬요 | 켤 때 |

- 이미지는 층으로 쌓여요. 어떤 줄이 바뀌면 그 줄부터 아래를 다시 만들고, 위는 지난번 것을 써요.
- 설정은 이미지에 넣지 않고 켤 때 환경 변수로 줘요. 그래야 내 컴퓨터와 클라우드에서 같은 이미지를 써요.

## 실습

[start](./start)의 앱은 FastAPI 13강 끝의 `~/shop-api`와 기능이 같고, 상품 대신 카페 메뉴를 쓰는 예제예요. `~/shop-api`는 건드리지 않고 이 폴더만 써요. 새 폴더에 옮기고 `.env`를 만들어요. FastAPI 과목에서 쓰던 `.env`를 복사해도 돼요. 19강까지 마친 코드로 해도 같은 Dockerfile과 compose로 켜져요. 이 강의에는 Redis가 없어서 기록에 Redis 경고가 남고, Redis를 쓰는 기능만 안 돼요.

```bash
mkdir -p ~/practice && cp -r start ~/practice/cafe-api
cd ~/practice/cafe-api
openssl rand -hex 32
```

나온 64글자를 `SECRET_KEY`에 넣어 `.env`로 저장해요.

```text
DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"
SECRET_KEY=여러분이_만든_64글자
ALLOW_ORIGIN=http://localhost:5173
```

### 1. 가장 짧은 Dockerfile

`Dockerfile`이라는 이름으로 저장해요. 확장자는 없어요.

```dockerfile
FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
COPY . .
RUN uv sync --locked --no-dev
CMD ["uv", "run", "--no-dev", "fastapi", "dev", "main.py"]
```

- `COPY . .`의 앞 점은 내 폴더, 뒤 점은 이미지 안의 `/app`이에요.
- `--locked`는 `uv.lock`에 적힌 버전 그대로 깔고, 맞지 않으면 멈춰요. `--no-dev`는 `pytest`처럼 개발할 때만 쓰는 패키지를 빼요.

```bash
docker build -t cafe-api .
docker image ls cafe-api
```

```
 => CACHED [2/4] WORKDIR /app    0.0s
 => [3/4] COPY . .    0.0s
 => [4/4] RUN uv sync --locked --no-dev    1.3s
…
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
cafe-api:latest   0d49de15699b        386MB         94.7MB
```

### 2. 켰는데 안 열려요

서버가 켜지는 데 3~5초 걸려요. `docker logs cafe`에 `Uvicorn running`이 나온 뒤에 `curl`을 쳐요.

```bash
docker run -d --name cafe -p 8000:8000 cafe-api
curl http://localhost:8000/
docker logs cafe
```

```
curl: (56) Recv failure: Connection reset by peer
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

서버는 켜졌어요. 그런데 `127.0.0.1`에서 들어요. 이 주소는 **컨테이너 자기 자신**이라, 밖에서 온 요청은 받지 않아요. `fastapi dev`는 개발용이라 이렇게 켜지고, `fastapi run`은 모든 주소를 뜻하는 `0.0.0.0`에서 들어요. Dockerfile 마지막 줄의 `dev`를 `run`으로 바꿔요.

```bash
docker build -t cafe-api .
docker rm -f cafe
docker run -d --name cafe -p 8000:8000 cafe-api
curl http://localhost:8000/
```

```
{"message":"우리 카페 API예요"}
```

같은 `Connection reset`이 나오면 아직 켜지는 중이니 몇 초 뒤에 다시 불러요. 메뉴는 어떨까요? `my-pg`가 켜져 있어도 결과는 같아요.

```bash
curl http://localhost:8000/menus
docker logs cafe
```

```
Internal Server Error
psycopg.OperationalError: connection failed: connection to server at "127.0.0.1", port 5432 failed: Connection refused
```

까닭은 같아요. `DSN`의 `host=localhost`가 컨테이너 자신을 가리켜요. 그런데 이 `DSN`은 어떻게 이미지 안에 들어갔을까요?

### 3. 비밀번호가 딸려 갔어요

`COPY . .`는 폴더의 모든 것을 넣어요. 이미지 안의 `.env`를 읽어 봐요.

```bash
docker run --rm cafe-api cat .env
```

```
DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"
SECRET_KEY=여러분이_만든_64글자
ALLOW_ORIGIN=http://localhost:5173
```

이 이미지를 저장소에 올리면 받는 사람 누구나 비밀번호와 비밀 키를 읽어요. `.gitignore`에 `.env`를 적어 뒀어도 소용없어요. Docker는 `.dockerignore`를 봐요. 새로 만들어요.

```text
.venv
__pycache__
.env
*.env
.git
```

`.venv`도 빼요. 내 컴퓨터용으로 깔린 패키지라 이미지 안에서는 맞지 않을 수 있어요. 다시 만들어 켜 봐요.

```bash
docker build -t cafe-api .
docker run --rm cafe-api ls -A
docker run --rm cafe-api
```

목록에서 `.env`가 없어졌어요. 보이는 `.venv`는 이미지 안에서 `uv sync`가 새로 만든 거예요. 앱은 켜지지 않아요.

```
ValidationError: 2 validation errors for Settings
dsn
  Field required [type=missing, input_value={}, input_type=dict]
secret_key
  Field required [type=missing, input_value={}, input_type=dict]
```

`settings.py`가 값을 못 찾아서 멈췄어요. 원하던 결과예요. 값이 이미지에 없으니, 켤 때 주면 돼요. 이미 저장소에 올린 뒤라면 파일을 빼는 것으로는 모자라요. 옛 이미지가 남아 있으니 비밀번호와 키부터 바꿔요.

### 4. 값은 켤 때 줘요

컨테이너에 줄 값을 파일 두 개에 적어요. 앱이 볼 `api.env`예요. 여기서는 따옴표를 쓰지 않아요. `docker run`은 따옴표도 값으로 넘겨요.

```text
DSN=host=db dbname=shop_demo user=postgres password=cafe1234
SECRET_KEY=여러분이_만든_64글자
```

데이터베이스가 볼 `db.env`예요.

```text
POSTGRES_DB=shop_demo
POSTGRES_PASSWORD=cafe1234
```

둘 다 `.gitignore`에도 `*.env` 한 줄로 더해요. 이제 앱과 데이터베이스를 함께 켜요. [project/compose.yaml](./project/compose.yaml)을 폴더에 넣어요.

```yaml
services:
  api:
    build: .
    image: cafe-api
    ports:
      - "8000:8000"
    env_file: api.env
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:18
    env_file: db.env
    volumes:
      - ./cafe.sql:/docker-entrypoint-initdb.d/cafe.sql:ro
    healthcheck:
      test: pg_isready -U postgres -d shop_demo -h localhost
      interval: 2s
      retries: 15
```

- `env_file`은 파일의 줄을 환경 변수로 줘요. `settings.py`는 `.env`가 없으면 환경 변수에서 읽으니 앱 코드는 고칠 것이 없어요.
- `host=db`의 `db`는 아래 서비스 이름이에요. 같은 compose 안에서는 이름으로 찾아가요.
- `healthcheck`와 `depends_on`은 데이터베이스가 요청을 받을 수 있을 때까지 앱을 켜지 않고 기다리게 해요.
- `/docker-entrypoint-initdb.d`에 넣은 SQL은 데이터베이스가 처음 만들어질 때 한 번 실행돼요.

```bash
docker rm -f cafe
docker compose up -d --build
docker compose ps --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
curl http://localhost:8000/menus
```

```
SERVICE   STATUS                   PORTS
api       Up Less than a second    0.0.0.0:8000->8000/tcp
db        Up 3 seconds (healthy)   5432/tcp
[{"id":1,"name":"아메리카노","price":4500,"soldOut":false},{"id":2,"name":"라떼","price":5000,"soldOut":true},{"id":3,"name":"모카","price":5500,"soldOut":false},{"id":4,"name":"녹차","price":4800,"soldOut":false}]
```

`db`에는 화살표가 없어요. 데이터베이스는 앱만 부를 수 있고 밖에서는 안 보여요. 클라우드에서도 이렇게 둬요.

### 5. 글자 하나 고쳤는데 다시 깔아요

`main.py`의 인사말 한 글자를 고치고 다시 만들면, 바뀌지 않은 패키지까지 다시 깔아요.

```
 => CACHED [2/4] WORKDIR /app    0.0s
 => [3/4] COPY . .    0.0s
 => [4/4] RUN uv sync --locked --no-dev    0.7s
```

`COPY . .`가 바뀌어서 그 아래를 모두 다시 했어요. 거의 안 바뀌는 목록을 먼저 복사하고, 자주 바뀌는 코드는 나중에 복사해요.

```dockerfile
FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
COPY pyproject.toml uv.lock .
RUN uv sync --locked --no-dev
COPY . .
CMD ["uv", "run", "--no-dev", "fastapi", "run", "main.py"]
```

한 번 만들고, 인사말을 다시 고쳐서 또 만들어요.

```
 => CACHED [2/5] WORKDIR /app    0.0s
 => CACHED [3/5] COPY pyproject.toml uv.lock .    0.0s
 => CACHED [4/5] RUN uv sync --locked --no-dev    0.0s
 => [5/5] COPY . .    0.1s
```

전체가 4.6초에서 0.3초로 줄었어요. 패키지가 많은 앱일수록 차이가 커요.

### 6. 클라우드에 올리기 전에 볼 것

**포트.** Cloud Run은 어느 포트에서 들을지 `PORT` 환경 변수로 알려 줘요. `fastapi run`은 이 값을 읽어요.

```bash
docker compose down
docker run -d --name cafe -p 9000:8080 -e PORT=8080 --env-file api.env cafe-api
docker logs cafe
curl http://localhost:9000/
```

```
INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
{"message":"우리 카페 API예요"}
```

**CPU 종류.** 이미지는 만든 컴퓨터의 CPU에 맞춰져요.

```bash
docker image inspect cafe-api --format '{{.Os}}/{{.Architecture}}'
```

```
linux/amd64
```

M 시리즈 Mac에서는 `linux/arm64`가 나와요. Cloud Run은 `linux/amd64`를 받고, ECS는 작업 정의에 적은 CPU와 이미지의 CPU를 맞춰요. 올릴 이미지는 `docker build --platform linux/amd64 -t cafe-api .`로 만들어요. Mac에서는 흉내 내며 만들어서 더 걸려요.

**이미지를 두는 곳.** 내 컴퓨터의 이미지를 클라우드가 가져가려면 저장소에 올려야 해요. AWS에서는 ECR, GCP에서는 Artifact Registry예요. 이름만 다르고 둘 다 `docker push`로 올려요. 명령은 6강에서 봐요.

### 7. 같은 일을 에이전트에게

Dockerfile을 지우고 Claude Code에게 맡겨요. 강의 폴더의 `project`에서 규칙 파일 [CLAUDE.md](./project/CLAUDE.md)와 `show_run.py`를 내 폴더로 옮기고 시작해요.

```bash
rm Dockerfile
claude -p "이 폴더의 FastAPI 앱을 이미지로 만들 Dockerfile을 규칙대로 써 주세요." \
  --model qwen3-4b-32k --tools "Read,Write" --allowedTools "Read" "Write" \
  --output-format stream-json --verbose | uv run show_run.py
cat Dockerfile
```

```dockerfile
FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
# Copy pyproject.toml and uv.lock first, then sync
COPY pyproject.toml uv.lock /app/
RUN uv sync --locked --no-dev
# Copy the rest of the code
COPY . .
# Start the app
CMD ["uv", "run", "--no-dev", "fastapi", "run", "main.py"]
```

규칙을 적어 주고 세 번 돌렸더니 세 번 모두 빌드됐고 첫 주소가 답했어요. 규칙 없이 부탁했을 때는 uv가 없는 이미지에서 `uv sync`를 부르는 Dockerfile을 썼고, 빌드가 멈췄어요. 에이전트는 두 경우 모두 "만들었다"고 답했어요. 그래서 사람이 세 가지를 직접 확인해요.

1. **빌드가 되나요?** `docker build -t cafe-api .`
2. **밖에서 답하나요?** `docker rm -f cafe` 뒤에 `docker run -d --name cafe -p 8000:8000 --env-file api.env cafe-api`로 켜고 `curl http://localhost:8000/`
3. **들어가면 안 되는 파일이 있나요?** `docker run --rm cafe-api ls -A`

에이전트에게 Bash를 주지 않아서, 파일은 쓰지만 이미지를 만들거나 올리지는 못해요.

다 했으면 지워요.

```bash
docker rm -f cafe
docker compose down
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker build -t 이름 .` | 지금 폴더의 Dockerfile로 이미지를 만들어요 |
| `docker build --platform linux/amd64 -t 이름 .` | 클라우드 서버의 CPU에 맞춰 만들어요 |
| `docker run -e 이름=값 이미지` | 환경 변수를 하나 주고 켜요 |
| `docker run --env-file 파일 이미지` | 파일에 적은 환경 변수를 모두 줘요 |
| `docker compose up -d --build` | 이미지를 다시 만들고 모두 켜요 |
| `docker run --rm 이미지 ls -A` | 이미지 안의 파일을 봐요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Recv failure: Connection reset by peer` | 앱이 아직 켜지는 중이거나 컨테이너 안의 `127.0.0.1`에서만 들어요 | 몇 초 뒤에도 같으면 `docker logs`의 주소를 보고 `fastapi run`으로 켜요 |
| `connection to server at "127.0.0.1", port 5432 failed` | `localhost`가 컨테이너 자신을 가리켜요 | `DSN`의 `host`를 데이터베이스 서비스 이름으로 줘요 |
| `ValidationError: 2 validation errors for Settings` | 이미지에 `.env`가 없고 환경 변수도 안 줬어요 | `--env-file api.env`나 compose의 `env_file`로 줘요 |
| `port is already allocated` | 8000번을 다른 컨테이너가 써요 | `docker ps`로 찾아 끄거나 `-p 8001:8000` |
| `uv: not found` | 시작 이미지에 uv가 없어요 | `FROM astral/uv:…`를 써요 |
| `Extra inputs are not permitted` | `.env`에 `settings.py`가 모르는 이름이 있어요 | 데이터베이스용 값은 `db.env`로 옮겨요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

- `start/`는 FastAPI 13강 끝 코드(`131-fastapi-first/tools/shop-api-steps/s191`에서 상품 이름을 바꾸기 전 모습)이고, `project/`는 이 강의의 끝 모습이에요. FastAPI 19강 끝 코드(`s209`)도 같은 Dockerfile과 compose로 켜서 `/`, `/menus`, `/health`가 200으로 답하는 것을 확인했어요(2026-12-28).
- `python3 tools/demo.py`가 1~6절의 출력을 `tools/out/196-NN.txt`에 다시 받아요. 1분쯤 걸리고, 만든 이미지와 컨테이너는 지워요. README의 빌드 화면은 줄 끝의 빈칸을 줄이고 필요한 줄만 옮겼어요.
- 2026-12-28 클라우드 작업 컴퓨터(linux/amd64)에서 받았어요. Docker 29.10.2, Compose 5.8.1, 이미지 안 uv 0.14.0이에요. `linux/arm64`와 `--platform` 빌드는 여기서 돌려 보지 않았어요. 강사 Mac에서 확인해요.
- 7절은 Claude Code 2.1.358과 `qwen3-4b-32k`로 이 폴더의 `start/`를 두고 세 번 받았어요. 규칙 없이 부탁한 시험은 작은 연습 앱으로 한 번 했어요. 옮긴 결과는 `tools/out/196-15`, `196-16`에, 에이전트의 답까지 담은 기록은 이름 끝에 `-runs`가 붙은 파일에 있어요.
- `port is already allocated`와 `uv: not found`는 표준 문구예요. 설정과 상태 확인 주소처럼 앱 코드를 고치는 일은 FastAPI 과목이 맡아요.
- 6절은 문서로 확인했어요(2026-12-28). [Cloud Run 문제 해결](https://docs.cloud.google.com/run/docs/troubleshooting)(`0.0.0.0`, `PORT`, `linux/amd64`), [ECS의 ARM 지정](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-arm-specifying.html)

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 4강 · SSH로 서버에 들어가기](../195-cloud-ssh) · [커리큘럼](../README.md) · [다음: AWS와 GCP 6강 · 컨테이너로 배포하기 →](../197-cloud-deploy)

<!-- /curriculum:nav -->
