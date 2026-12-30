# FastAPI 23강 · 테스트부터 배포까지 자동으로

> 동료가 겹치는 코드를 정리한 PR을 병합했더니 손님에게 남의 주문이 보여요. 잡아 줄 테스트는 있었는데 아무도 안 돌렸어요. GitHub이 PR마다 대신 테스트를 돌리게 하고, 통과한 코드만 이미지로 만들어 받아서 켜요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/217-fastapi-ci/fastapi-ci-slides.html) · [PDF 받기](https://axroadmap.com/decks/217-fastapi-ci/fastapi-ci-slides.pdf) | [FastAPI 22강 · 여러 장을 나눠 처리하기](../216-fastapi-bulk-upload) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- `.github/workflows`의 파일을 읽고, 언제 어디서 무엇을 하는지 말해요.
- 빈 컴퓨터에 PostgreSQL, Redis, 표, 비밀 키를 채워 테스트를 돌려요.
- 실패한 PR은 병합하지 못하게 막아요.
- 병합된 코드로 이미지를 만들어 GitHub 창고에 올려요.
- `docker compose`로 받아 켜고, 이상하면 앞의 이미지로 되돌려요.

## 시작하기 전에

- FastAPI 22강 끝의 `~/cafe-api`에서 이어 해요. `uv run pytest`가 `66 passed`인 상태면 돼요.
- GitHub 계정과 `gh` 로그인이 필요해요. 터미널과 Git 12강에서 했어요.
- 레포는 **공개**로 만들어요. 병합 막기는 무료 계정이면 공개 레포에서만 켤 수 있고, 공개 레포는 GitHub의 기본 컴퓨터를 무료로 써요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. Windows는 Git Bash에서 치고 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 테스트를 안 돌린 병합 하나 | 3~6 | 깔끔해 보이는 PR, 남의 주문, CI와 CD |
| 2 · 빈 컴퓨터에 시킬 일 적기 | 7~10 | `on`, `jobs`, `steps`, 첫 실패, 빠진 네 가지 |
| 3 · 빈 컴퓨터에 없는 것 채우기 | 11~15 | `services`, 준비 확인, SQL 파일, 비밀 키 |
| 4 · 실패하면 병합하지 못하게 | 16~19 | 빨간 X, 기록 읽기, main 보호, 다시 올리기 |
| 5 · 통과한 코드만 이미지로 | 20~24 | `needs`, Dockerfile, 이름표 두 개, 권한, 공개하기 |
| 6 · 받아서 켜고, 되돌리기 | 25~29 | `compose.yml`, `pull`과 `up`, `TAG`, 표는 안 돌아가요 |
| 정리 | 30~32 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 매번 빈 컴퓨터에서 시작해요 (7~15쪽)

GitHub Actions는 PR마다 새 리눅스 컴퓨터를 켜서 파일에 적힌 대로 해요. 내 컴퓨터에만 있던 `.env`, `my-pg`, `my-redis`, 표가 거기에는 없어요. 그래서 처음에는 실패하고, 하나씩 채우면 앱을 켜는 방법이 파일로 남아요. PostgreSQL은 컨테이너가 떠도 몇 초 동안 접속을 못 받아서 `--health-cmd`로 기다려요.

### 규칙을 켜야 막혀요 (16~19쪽)

X가 떠도 병합 버튼은 눌려요. Settings › Branches의 main 규칙에서 `Require status checks to pass before merging`을 켜고 `test`를 골라요. 최근 7일 안에 통과한 적이 있는 이름만 고를 수 있으니 한 번 통과시킨 다음 켜요.

### 이미지에는 이름표가 두 개예요 (20~24쪽)

| 이름표 | 가리키는 것 | 쓰는 때 |
| --- | --- | --- |
| `latest` | 가장 새 이미지 | 새 판을 켤 때 |
| 커밋 번호 마흔 글자 | 그 커밋으로 만든 이미지 | 앞의 판으로 되돌릴 때 |

이미지를 올리는 일에만 `packages: write` 권한을 줘요. `GITHUB_TOKEN`은 GitHub이 일마다 만들어 주는 열쇠라 우리가 넣을 비밀 값이 없어요.

### 표는 안 돌아가요 (28쪽)

앞의 이미지를 켜도 데이터베이스는 그대로예요. 칸을 더하는 것은 안전하고, 이름을 바꾸거나 지우는 것은 옛 코드를 망가뜨려요. SQL 파일은 새 이미지를 켜기 전에 직접 넣어요.

## 실습

### 1. 준비하기

파일을 받아요. `dockerignore.txt`는 이름을 바꿔요. 점으로 시작하는 이름이라 따로 드려요.

```bash
cd ~/cafe-api
curl -O "https://axroadmap.com/decks/217-fastapi-ci/{Dockerfile,dockerignore.txt,compose.yml}"
mv dockerignore.txt .dockerignore
```

지금까지 한 것을 커밋하고, 공개해도 되는지 봐요.

```bash
git add .
git commit -m "feat: 여러 장 올리기"
git ls-files | grep env
git log --oneline -- .env
```

앞의 명령에는 `.env.example`만, 뒤의 명령에는 아무것도 안 나와야 해요. 뒤에 무엇이 나오면 `.env`가 옛 커밋에 남아 있는 거예요. 지금 지워도 기록에서 읽을 수 있으니 이 폴더를 공개하지 않아요. 코드만 새 폴더에 복사해서 `git init`부터 다시 하고, `.env`에 있던 비밀 값은 새로 만들어요.

아직 GitHub에 레포가 없다면 만들어요. 이미 있다면 마지막 줄만 쳐요.

```bash
gh repo create cafe-api --public --source=. --remote=origin
git push origin main
```

### 2. 첫 워크플로 올리기

브랜치를 만들고 `.github/workflows` 폴더에 `test.yml`을 만들어요.

```bash
git switch -c ci
mkdir -p .github/workflows
```

```yaml
name: 테스트와 이미지
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.0
      - run: uv sync --locked
      - run: uv run pytest -q
```

```bash
git add .
git commit -m "ci: PR마다 테스트 돌리기"
git push origin ci
gh pr create --fill
gh pr checks --watch
```

확인이 없다고 나오면 몇 초 뒤에 다시 쳐요. `test`가 실패해요. `gh run view --log-failed`를 치고 목록에서 방금 실패한 것을 고르면 기록에 `dsn`과 `secret_key`가 없다고 나와요.

### 3. 빠진 것 채우기

`runs-on` 줄과 `steps:` 줄 사이에 넣어요.

```yaml
    services:
      postgres:
        image: postgres:18
        env:
          POSTGRES_DB: shop_test
          POSTGRES_PASSWORD: only-for-test
        ports: ["5432:5432"]
        options: --health-cmd "pg_isready -h localhost -U postgres" --health-interval 2s --health-retries 15
      redis:
        image: redis:8
        ports: ["6379:6379"]
    env:
      DSN: host=localhost port=5432 dbname=shop_test user=postgres password=only-for-test
      PGPASSWORD: only-for-test
```

`uv sync` 다음, `pytest` 앞에 넣어요.

```yaml
      - name: 표 만들기
        run: |
          for file in cafe.sql indexes.sql photos.sql photos_status.sql; do
            psql -v ON_ERROR_STOP=1 -h localhost -U postgres -d shop_test -f $file
          done
      - run: echo "SECRET_KEY=$(openssl rand -hex 32)" >> "$GITHUB_ENV"
```

띄어쓰기가 틀리면 GitHub이 못 읽어요. 막히면 다 쓴 파일과 견줘요.

```bash
curl -o check.yml https://axroadmap.com/decks/217-fastapi-ci/test.yml
diff --strip-trailing-cr .github/workflows/test.yml check.yml
rm check.yml
```

지금은 맨 아래의 `image` 부분만 다르면 돼요. 커밋해서 같은 브랜치에 올리면 다시 돌아요. 초록이 되면 병합해요.

```bash
git add .
git commit -m "ci: PostgreSQL과 Redis 켜기"
git push origin ci
gh pr checks --watch
gh pr merge --squash --delete-branch
```

앞으로 PR을 올릴 때는 이 여섯 줄을 그대로 써요. 브랜치 이름과 글만 바꿔요.

```bash
git add .
git commit -m "무엇을 했는지"
git push origin 브랜치_이름
gh pr create --fill
gh pr checks --watch
gh pr merge --squash --delete-branch
```

### 4. 실패하면 막기

레포의 Settings › Branches에서 main 규칙을 열어요. 없으면 Add classic branch protection rule을 누르고 Branch name pattern에 `main`을 적어요. 터미널과 Git 13강의 규칙에 한 칸을 더 켜는 거예요. 다 켰으면 맨 아래에서 저장해요.

| 설정 | 어떻게 |
| --- | --- |
| Require a pull request before merging | 켜요. 혼자 연습하면 승인은 꺼요 |
| Require status checks to pass before merging | 켜고 `test`를 찾아 골라요 |
| Do not allow bypassing the above settings | 켜요. 안 켜면 레포 주인인 나는 안 막혀요 |

이제 동료의 PR을 흉내 내요. `git switch -c tidy`로 브랜치를 만들고, `orders.py`의 `read_orders`에서 `if user["isAdmin"]:`부터 함수 끝까지를 두 줄로 바꿔요.

```python
    sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
    return conn.execute(sql, (before, limit)).fetchall()
```

3번의 여섯 줄 가운데 다섯째 줄까지 쳐요. X가 뜨고 병합 버튼이 막혀요. Details에서 `FAILED`로 시작하는 줄을 찾아요. 다 봤으면 PR을 닫고 돌아와요.

```bash
git switch main
gh pr close tidy --delete-branch
```

### 5. 이미지 만들기

`git switch -c image`로 브랜치를 만들고, `test.yml` 맨 아래에 붙여요. `image:`는 `test:`와 같은 칸에서 시작해요.

```yaml
  image:
    needs: test
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v7
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v7
        with:
          context: .
          push: true
          tags: |
            ghcr.io/${{ github.repository }}:latest
            ghcr.io/${{ github.repository }}:${{ github.sha }}
```

내 아이디에 대문자가 있으면 `${{ github.repository }}` 자리에 소문자로 `아이디/cafe-api`를 적어요. 3번의 여섯 줄로 올리고 병합해요. 병합된 다음에 `image`가 돌아요. Actions 탭에서 봐요.

프로필 › Packages › `cafe-api` › Package settings에서 Change visibility를 눌러 공개로 바꿔요. **한번 공개하면 비공개로 되돌릴 수 없어요.** 비공개로 두고 싶으면 `docker login ghcr.io`를 하고 `read:packages` 권한만 있는 토큰(classic)을 넣어요.

### 6. 받아서 켜기

`compose.yml`의 `내아이디`를 소문자로 바꿔 적어요. 켜 둔 서버와 작업자는 먼저 꺼요.

```bash
docker compose pull
docker compose up -d
```

서버가 켜지는 데 5초쯤 걸려요. `Connection reset`이나 `Empty reply`가 나오면 잠깐 기다렸다 다시 쳐요. 30초가 지나도 같으면 `docker compose logs app`을 봐요.

```bash
curl localhost:8000/health
curl localhost:8000/
```

`{"status":"ok"}`가 나오면 컨테이너가 `my-pg`에 닿은 거예요.

### 7. 새 판을 켜고 되돌리기

`main.py`의 `우리 카페 API예요`를 다른 글로 바꾸고, `git switch -c second`로 만든 브랜치에서 3번의 여섯 줄을 쳐요. `image`가 끝나면 5번에서 만든 앞의 이미지로 되돌려 봐요. `up`을 친 다음에는 5초쯤 기다렸다 `curl`을 쳐요.

먼저 새 판을 켜고, 번호 목록에서 둘째 줄이 앞의 병합 커밋이에요.

```bash
docker compose pull
docker compose up -d
curl localhost:8000/
git switch main
git pull origin main
git log --format=%H
```

```bash
TAG=앞의_커밋_번호 docker compose up -d
curl localhost:8000/
docker compose down
```

### 변형: 글 모양 검사 끼워 넣기

`uv add --dev ruff`를 하고 `uv run ruff check --select F --fix .`을 쳐요. 안 쓰는 `import`처럼 틀림없는 것만 찾아 지워 줘요. 그다음 `pytest` 앞에 `- run: uv run ruff check --select F .` 한 줄을 더해요. 안 쓰는 `import`를 일부러 하나 넣고 PR을 올려 X가 뜨는지 봐요. 지우고 다시 올리면 초록이에요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `on: pull_request` | PR에 커밋이 올라올 때마다 돌리기 |
| `services:` | 테스트하는 동안 컨테이너를 옆에 켜기 |
| `needs: test` | `test`가 통과한 다음에만 시작하기 |
| `gh pr checks --watch` | 확인이 끝날 때까지 지켜보기 |
| `gh run view --log-failed` | 실패한 단계의 기록만 보기 |
| `docker compose pull` | 새 이미지 받기 |
| `TAG=번호 docker compose up -d` | 그 번호의 이미지로 켜기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| Actions 탭에 아무것도 없어요 | 폴더 이름이 달라요 | `.github/workflows/` 안에 두기 |
| `Connection refused`, 5432 | `services`나 `--health-cmd` 줄이 없어요 | `postgres`의 `options` 확인하기 |
| `relation "photos" does not exist` | SQL 파일을 빼먹었어요 | 표 만들기 단계에 파일 이름 더하기 |
| `repository name must be lowercase` | 아이디나 레포 이름에 대문자가 있어요 | `tags`에 소문자로 직접 적기 |
| `docker compose pull`이 `denied` | 이미지가 비공개예요 | 공개로 바꾸거나 `docker login ghcr.io` |
| 규칙에서 `test`를 못 찾아요 | 최근 7일 안에 통과한 적이 없어요 | 먼저 한 번 통과시키기 |
| `invalid reference format` | `compose.yml`의 `내아이디`를 안 바꿨어요 | 소문자 아이디로 바꾸기 |
| `port is already allocated` | 8000번을 다른 서버가 써요 | 켜 둔 `fastapi run` 끄기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/cafe-api-steps/s217`에 있어요. `demo.py`는 `s216`에서 시작하고 5분쯤 걸려요. [act](https://github.com/nektos/act)와 이미지 저장소(`registry:3`)가 필요하고, PostgreSQL과 Redis는 컨테이너에서도 닿게 `127.0.0.1`을 빼고 켜요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 55416:5432 -d postgres:18
docker run --name lab-rd -p 56416:6379 -d redis:8
docker run --name lab-reg -p 127.0.0.1:55500:5000 -d registry:3
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
ACT=$(which act) ACT_RUNNER=my/runner REGISTRY=localhost:55500 API_PORT=8067 PG_PORT=55416 REDIS_PORT=56416 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7, act 0.2.99, Docker Compose 5.8.1. 2026년 12월 30일에 Linux에서 실행했어요.
- **GitHub에서 직접 돌려 보지는 않았어요.** 같은 `test.yml`을 act로 돌렸고, `setup-uv`, `login-action`, `build-push-action` 세 개는 같은 일을 하는 짧은 대역으로 바꿨어요. 이미지는 내 컴퓨터의 저장소에 올렸고 주소만 `ghcr.io`로 바꿔 적었어요. 수업 전에 연습 레포에서 한 번 돌려 봐요.
- `ACT_RUNNER`는 `catthehacker/ubuntu:act-latest`에 `uv`와 `postgresql-client`를 더한 이미지예요. GitHub의 `ubuntu-latest`에는 psql이 들어 있어요.
- 공개 레포와 7일 조건, 패키지가 비공개로 시작하는 것, 되돌릴 수 없는 공개는 2026년 12월에 GitHub 문서에서 확인했어요.
- GitHub 화면은 다시 그린 그림이에요. M 칩 Mac에서 `linux/amd64` 이미지를 켜는 것과 Windows는 확인하지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 22강 · 여러 장을 나눠 처리하기](../216-fastapi-bulk-upload) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
