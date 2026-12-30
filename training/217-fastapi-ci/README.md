# FastAPI 23강 · 테스트부터 배포까지 자동으로

> 22강까지 만든 쇼핑몰 API에는 테스트가 66개 있어요. PR을 올릴 때마다 GitHub Actions가 이 테스트를 실행하게 하고, 실패한 PR은 병합하지 못하게 막아요. 병합된 코드는 Docker 이미지로 만들어 GitHub의 이미지 저장소에 올려요. 마지막에는 그 이미지를 받아 실행하고 이전 이미지로 되돌려 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/217-fastapi-ci/fastapi-ci-slides.html) · [PDF 받기](https://axroadmap.com/decks/217-fastapi-ci/fastapi-ci-slides.pdf) | [FastAPI 22강 · 여러 장을 나눠 처리하기](../216-fastapi-bulk-upload) | [FastAPI 24강 · 서버를 나눌지 정하기](../218-fastapi-msa) |

<!-- /curriculum:top -->

## 학습 목표

- 워크플로 파일을 읽고 언제, 어디서, 어떤 명령이 실행되는지 설명해요.
- 러너에 PostgreSQL, Redis, 테이블, 비밀 키를 준비해서 테스트를 실행해요.
- 테스트가 실패한 PR은 병합하지 못하게 main 규칙을 설정해요.
- 병합된 코드로 이미지를 만들어 `ghcr.io`에 올려요.
- `docker compose`로 이미지를 받아 실행하고, 문제가 있으면 이전 이미지로 되돌려요.

## 시작하기 전에

- FastAPI 22강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행했을 때 `66 passed`가 나오면 돼요.
- GitHub 계정이 필요하고, 터미널과 Git 12강에서처럼 `gh`에 로그인해 둬야 해요. 레포는 **공개**로 만들어요. 무료 계정은 공개 레포에서만 병합을 막는 규칙을 켤 수 있어요. 공개 레포에서는 테스트를 실행하는 GitHub의 기본 서버도 무료예요.
- `my-pg`와 `my-redis` 컨테이너를 실행해 둬요. Windows에서는 Git Bash를 열고 `export MSYS_NO_PATHCONV=1`을 먼저 실행해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 테스트 없이 병합한 PR | 3~6 | 조회 코드를 합친 PR, 다른 사람의 주문이 보이는 목록, CI와 CD |
| 2 · 워크플로 파일 작성하기 | 7~10 | `on`, `jobs`, `steps`, 첫 실행의 오류, 러너에 없는 네 가지 |
| 3 · 러너에 테스트 환경 만들기 | 11~15 | `services`, 접속 준비 확인, SQL 파일, 비밀 키 |
| 4 · 실패한 PR의 병합 막기 | 16~19 | PR의 실패 표시, 로그 읽기, main 보호 규칙, 고쳐서 다시 올리기 |
| 5 · 통과한 코드로 이미지 만들기 | 20~24 | `needs`, Dockerfile, 태그 두 개, 토큰 권한, 이미지 공개 |
| 6 · 이미지 실행하고 되돌리기 | 25~29 | `compose.yml`, `pull`과 `up`, `TAG`, 되돌아가지 않는 테이블 |
| 정리 | 30~32 | 오류 해결 표, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3~5쪽)

`orders.py`에서 다섯 줄을 지우고 두 줄을 추가한 PR이 올라왔어요. 관리자와 고객의 주문 조회 코드가 비슷해서 하나로 합쳤다는 내용이었고, 끝에 "실행해 봤어요"라고 적혀 있었어요. 리뷰한 사람은 짧아진 코드를 보고 바로 승인했어요.

병합한 코드로 서버를 실행하자, 한 건만 주문한 고객의 목록에 세 건이 나왔어요. 나머지 두 건은 다른 사람의 주문이었어요. 고객 조회에만 있던 `user_id` 조건을 코드를 합치면서 지웠기 때문이에요. 서버는 `200`으로 응답했으니 로그에도 오류가 없었어요. 이 조건을 확인하는 테스트는 13강과 20강에서 이미 만들어 뒀어요. 병합하기 전에 `uv run pytest`를 실행했다면 15초 안에 테스트 2개가 실패했을 거예요.

### 배우는 내용 (6~7쪽)

테스트를 실행하는 일을 GitHub Actions에 맡겨요. GitHub Actions는 레포에 올린 파일을 읽어 테스트나 배포 같은 작업을 자동으로 실행하는 GitHub의 기능이에요.

| 용어 | 뜻 |
| --- | --- |
| CI(지속적 통합) | 여러 사람의 코드를 자주 합치고, 합칠 때마다 자동으로 테스트하는 방식 |
| CD(지속적 제공) | 테스트를 통과한 코드를 언제든 배포할 수 있게 자동으로 준비하는 방식 |
| 워크플로 | 언제, 어디서, 무엇을 실행할지 적은 `.github/workflows`의 yml 파일 |
| 러너 | 워크플로의 작업을 실행하는 서버. 작업마다 새로 만들고 끝나면 없애요 |

```mermaid
flowchart TB
    P["PR 올리기"] --> T["테스트<br/>GitHub 러너"]:::hot
    T -->|"실패"| F["병합할 수 없음<br/>고쳐서 다시 올리기"]
    T -->|"통과"| M["main에 병합"]
    M --> I["이미지 만들기<br/>ghcr.io에 올리기"]
    I --> R["이미지를 받아<br/>실행하기"]
```

PR을 올리고 병합하는 일, 이미지를 받아 실행하는 일은 사람이 해요. 테스트와 이미지 만들기는 GitHub가 맡아요.

### 필요한 이유 (5, 15~16쪽)

병합하기 전에 테스트를 실행하자고 팀에서 정해 둬도 급할 때는 빠뜨리기 쉬워요. 앞의 PR처럼 "실행해 봤어요"라는 말만 있으면 무엇을 확인했는지도 알 수 없어요. 같은 PR로 워크플로를 실행하면 `2 failed, 64 passed`가 나와요. PR 화면에도 실패했다고 표시되니, 리뷰하는 사람도 병합하기 전에 알게 돼요.

러너는 매번 새로 만들어지고 레포에 있는 파일만 받아요. 파일을 커밋하지 않았거나 내 컴퓨터에만 있는 설정을 쓰는 코드라면 러너에서 테스트가 실패해요. 그래서 이런 문제도 배포하기 전에 PR에서 찾아요.

### 러너에 테스트 환경 만들기 (8~15쪽)

내 컴퓨터에 준비해 둔 `.env`, `my-pg`, `my-redis`, 테이블은 러너에 없어서 첫 실행은 실패해요. 필요한 설정을 추가할 때마다 `pytest` 결과가 아래처럼 바뀌어요.

| 워크플로에 적은 것 | `pytest` 결과 |
| --- | --- |
| 코드 받기, `uv sync`, `pytest` | `dsn`과 `secret_key`가 없어서 시작하자마자 멈춤 |
| 위의 설정 + PostgreSQL, Redis, 접속 주소, 비밀 키 | 테이블이 없어서 7개 통과, 8개 실패, 51개 오류 |
| 위의 설정 + SQL 파일 4개 실행 | 66개 모두 통과 |

PostgreSQL과 Redis는 `services`에 적어요. PostgreSQL은 컨테이너가 시작된 뒤에도 몇 초 동안 접속을 받지 못해서, `--health-cmd`로 준비됐는지 확인한 다음에 단계를 시작해요. 이 설정이 없으면 코드는 그대로인데 어떤 날은 통과하고 어떤 날은 `Connection refused`로 실패해요. 로그인 토큰에 서명할 `SECRET_KEY`는 실행할 때마다 새로 만들어요. 테스트용 데이터베이스는 러너와 함께 사라지니 그 비밀번호는 파일에 적어도 돼요. 실제 서비스의 비밀번호나 API 키는 적지 마세요. 작업에 꼭 필요하면 레포 설정의 Secrets에 저장하고 이름으로 불러와요.

### 실패한 PR의 병합 막기 (16~19쪽)

테스트가 실패했다고 표시돼도 처음에는 병합 버튼을 누를 수 있어요. 레포의 Settings › Branches에서 main 규칙을 열고 `Require status checks to pass before merging`을 켠 다음 `test`를 골라야 병합이 막혀요. 최근 7일 안에 통과한 적이 있는 작업만 고를 수 있어서, 워크플로를 한 번 통과시킨 뒤에 켜요.

테스트가 실패해도 PR을 새로 만들 필요는 없어요. 고친 커밋을 같은 브랜치에 올리면 테스트가 다시 실행되고, 통과하면 병합할 수 있어요.

### 통과한 코드로 이미지 만들기 (20~24쪽)

`image` 작업에 `needs: test`를 적으면 `test`가 통과해야 시작해요. PR 단계에서는 이미지가 필요 없으니 `if` 조건으로 main에 병합됐을 때만 실행해요. 이미지에는 태그를 두 개 붙여서 GitHub가 운영하는 이미지 저장소 `ghcr.io`에 올려요.

| 태그 | 가리키는 이미지 | 사용하는 경우 |
| --- | --- | --- |
| `latest` | 가장 최근에 만든 이미지 | 새 버전을 실행할 때 |
| 40글자 커밋 번호 | 그 커밋으로 만든 이미지 | 이전 버전으로 되돌릴 때 |

저장소에 로그인할 때는 GitHub가 작업마다 발급하는 `GITHUB_TOKEN`을 쓰니 비밀번호를 따로 저장하지 않아도 돼요. 이미지를 올리는 `packages: write` 권한은 `image` 작업에만 주세요. `test` 작업은 PR에 올라온 코드를 그대로 실행해요. 이 작업에 읽기 권한만 줘야 PR에 악성 코드가 섞여 있어도 이미지를 바꾸지 못해요.

### 이미지 실행하고 되돌리기 (25~28쪽)

`docker compose pull`로 새 이미지를 받고 `docker compose up -d`로 실행해요. 새 버전에 문제가 있으면 `TAG=커밋_번호 docker compose up -d`로 이전 이미지를 실행해요. 이미 만들어 둔 이미지라서 코드를 고치고 다시 만들 때까지 기다리지 않아도 돼요.

데이터베이스는 이미지에 들어 있지 않아서 함께 되돌아가지 않아요. 새 버전에서 기본값이 있는 열을 추가했다면 이전 코드도 그대로 동작하지만, 열 이름을 바꾸거나 열을 지웠다면 이전 코드에서 오류가 나요. 테이블을 바꾸는 SQL은 자동으로 실행되지 않으니, 새 이미지를 실행하기 전에 직접 실행해요.

### 장단점

| 비교 항목 | 직접 테스트하고 배포하기 | GitHub Actions |
| --- | --- | --- |
| 병합 전 테스트 | 잊고 병합하기도 해요 | PR마다 자동으로 실행해요 |
| 결과를 기다리는 시간 | 내 컴퓨터에서 15초 | 테스트 환경 준비까지 합쳐 32초. 내 컴퓨터에서 잰 값이고, GitHub에서는 러너를 만드는 시간이 더 걸려요 |
| 내 컴퓨터에만 있는 파일이나 설정 | 테스트가 통과해서 빠뜨린 줄 몰라요 | 러너에 없어서 테스트가 실패해요 |
| 이전 버전으로 되돌리기 | 이전 코드를 받아 패키지를 다시 맞추고 실행해요 | 커밋 번호로 이전 이미지를 실행해요 |
| 관리할 파일 | 따로 없어요 | 워크플로, Dockerfile, `compose.yml`. SQL 파일이나 환경 변수가 늘면 워크플로도 고쳐야 해요 |

테스트로 만들어 두지 않은 문제는 자동으로 실행해도 찾지 못해요. 앞의 PR이 실패한 것도 고객의 목록에 자기 주문만 나오는지 확인하는 테스트를 미리 만들어 뒀기 때문이에요.

### 선택 기준 (18~19, 29쪽)

- 여러 사람이 병합하거나 코딩 에이전트가 PR을 올리는 레포에서는 테스트를 자동으로 실행하고 병합 규칙도 함께 켜요.
- 서버에 배포하는 앱이면 이미지 만들기까지 추가해요. 배포하지 않는 연습용 레포에는 테스트 작업만 있어도 충분해요.
- 테스트가 없는 프로젝트에서는 워크플로보다 테스트를 먼저 작성해요.
- 테스트가 10분을 넘으면 오래 걸리는 것만 골라 병합한 뒤에 따로 실행해요.
- 서버가 새 이미지를 받아 실행하는 일까지 자동으로 하려면 클라우드 서비스에 맞는 설정이 필요해요. 이 설정은 AWS와 GCP 과목에서 다뤄요.

## 실습

### 1. 준비하기

실습에 쓸 파일 세 개를 내려받아요. `dockerignore.txt`는 `.dockerignore`로 이름을 바꿔요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/217-fastapi-ci/{Dockerfile,dockerignore.txt,compose.yml}"
mv dockerignore.txt .dockerignore
```

지금까지 만든 코드를 커밋하고, 공개하면 안 되는 파일이 들어 있는지 확인해요.

```bash
git add .
git commit -m "feat: 여러 장 올리기"
git ls-files | grep env
git log --oneline -- .env
```

`git ls-files`에는 `.env.example`만 나오고, `git log`에는 아무것도 나오지 않아야 해요. `git log`에 커밋이 나오면 예전에 `.env`를 커밋한 적이 있는 거예요. 지금 지워도 커밋 기록에 비밀 값이 남아 있으니 이 레포는 공개하지 마세요. 코드만 새 폴더에 복사해 `git init`부터 다시 하고, `.env`에 있던 비밀 값도 새로 만들어요.

GitHub에 레포가 없으면 두 줄을 모두 실행하고, 이미 있으면 `git push`만 실행해요.

```bash
gh repo create shop-api --public --source=. --remote=origin
git push origin main
```

### 2. 첫 워크플로 올리기

`ci` 브랜치와 `.github/workflows` 폴더를 만들고, 이 폴더에 `test.yml`을 아래 내용으로 작성해요.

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

커밋해서 PR을 올리고 결과를 기다려요.

```bash
git add .
git commit -m "ci: PR마다 테스트 실행하기"
git push origin ci
gh pr create --fill
gh pr checks --watch
```

실행 중인 작업이 없다고 나오면 몇 초 뒤에 `gh pr checks --watch`를 다시 실행해요. 이번에는 `test`가 실패해야 정상이에요. `gh run view --log-failed`를 실행하고 목록에서 방금 실패한 항목을 고르면, 로그에서 `dsn`과 `secret_key`가 없다는 오류를 볼 수 있어요.

### 3. 러너에 테스트 환경 추가하기

`runs-on` 줄과 `steps:` 줄 사이에 데이터베이스와 접속 주소를 추가해요.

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

`uv sync` 줄과 `pytest` 줄 사이에는 테이블과 비밀 키를 만드는 단계를 추가해요.

```yaml
      - name: 테이블 만들기
        run: |
          for file in shop.sql indexes.sql photos.sql photos_status.sql; do
            psql -v ON_ERROR_STOP=1 -h localhost -U postgres -d shop_test -f $file
          done
      - run: echo "SECRET_KEY=$(openssl rand -hex 32)" >> "$GITHUB_ENV"
```

들여쓰기가 틀리면 GitHub가 파일을 읽지 못해요. 오류가 나면 완성된 파일과 비교해요.

```bash
curl -o check.yml https://axroadmap.com/decks/217-fastapi-ci/test.yml
diff --strip-trailing-cr .github/workflows/test.yml check.yml
rm check.yml
```

맨 아래의 `image` 작업만 다르다고 나오면 맞게 적은 거예요. 이 작업은 5번에서 추가해요. 앞으로 PR을 올리고 병합할 때마다 아래 여섯 줄을 실행해요. 이번에는 PR이 이미 있으니 `gh pr create`만 빼고, `브랜치_이름`에 `ci`를 적어요. 커밋을 올리면 테스트가 다시 실행되고, 통과하면 마지막 줄로 병합해요.

```bash
git add .
git commit -m "무엇을 했는지"
git push origin 브랜치_이름
gh pr create --fill
gh pr checks --watch
gh pr merge --squash --delete-branch
```

### 4. 실패한 PR의 병합 막기

레포의 Settings › Branches에서 터미널과 Git 13강에서 만든 main 규칙을 열어요. 규칙이 없으면 Add classic branch protection rule을 누르고 Branch name pattern에 `main`을 적어요. 아래처럼 설정하고 맨 아래에서 저장해요.

| 설정 | 할 일 |
| --- | --- |
| Require a pull request before merging | 켜요. 혼자 연습할 때는 승인 항목을 꺼요 |
| Require status checks to pass before merging | 켜고 `test`를 검색해서 골라요 |
| Do not allow bypassing the above settings | 켜요. 켜지 않으면 레포 관리자인 나에게는 규칙이 적용되지 않아요 |

3쪽의 PR을 똑같이 만들어 병합이 막히는지 확인해요. `git switch -c tidy`로 브랜치를 만들고, `orders.py`의 `read_orders`에서 `if user["isAdmin"]:`부터 함수 끝까지를 아래 두 줄로 바꿔요.

```python
    sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
    return conn.execute(sql, (before, limit)).fetchall()
```

3번의 여섯 줄 가운데 `gh pr checks --watch`까지 실행해요. 테스트가 실패하고 PR 화면의 병합 버튼을 누를 수 없게 돼요. Details를 눌러 로그에서 `FAILED`로 시작하는 줄을 찾아보세요. 확인한 뒤에는 PR을 닫고 main으로 돌아와요.

```bash
git switch main
gh pr close tidy --delete-branch
```

### 5. 이미지 만들기

`git switch -c image`로 브랜치를 만들고, `test.yml` 맨 아래에 `image` 작업을 추가해요. `image:`의 들여쓰기는 `test:`와 똑같이 맞춰요.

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

GitHub 아이디에 대문자가 있으면 `${{ github.repository }}` 두 곳에 소문자로 `아이디/shop-api`를 적어요. 3번의 여섯 줄로 PR을 올리고 병합해요. `image` 작업은 병합된 뒤에 실행되고, 진행 상황은 Actions 탭에서 볼 수 있어요. 작업이 끝나면 프로필 › Packages › `shop-api` › Package settings에서 Change visibility를 눌러 이미지를 공개로 바꿔요. **한번 공개하면 비공개로 되돌릴 수 없어요.** 비공개로 두려면 `docker login ghcr.io`를 실행하고, 비밀번호 자리에 `read:packages` 권한만 있는 토큰(classic)을 입력해요.

### 6. 이미지 받아 실행하기

`compose.yml`의 `내아이디`를 내 GitHub 아이디로 바꿔요. 대문자가 있어도 소문자로 적어요. 실행 중인 서버와 작업자는 먼저 종료해요.

```bash
docker compose pull
docker compose up -d
```

서버가 응답하기까지 5초쯤 걸려요. `Connection reset`이나 `Empty reply`가 나오면 잠깐 기다렸다가 다시 요청해요. 30초가 지나도 같은 오류가 나오면 `docker compose logs app`으로 로그를 확인해요.

```bash
curl localhost:8000/health
curl localhost:8000/
```

`{"status":"ok"}`가 나오면 컨테이너에서 `my-pg`까지 연결된 거예요.

### 7. 새 버전 실행하고 되돌리기

`git switch -c second`로 브랜치를 만들고, `main.py`의 `우리 문구 API예요`를 `우리 문구 API 버전 2예요`로 바꿔요. 3번의 여섯 줄로 PR을 올리고 병합한 뒤 `image` 작업이 끝날 때까지 기다려요. 그다음 새 버전을 실행하고 커밋 번호를 출력해요. `up`을 실행한 다음에는 5초쯤 기다렸다가 `curl`을 실행해요.

```bash
docker compose pull
docker compose up -d
curl localhost:8000/
git switch main
git pull origin main
git log --format=%H
```

`curl`을 실행하면 바뀐 문구가 나와요. `git log`가 출력한 번호 가운데 둘째 줄이 5번에서 병합한 커밋이에요. 이 번호로 이전 이미지를 실행하면 처음 문구가 다시 나와요.

```bash
TAG=이전_커밋_번호 docker compose up -d
curl localhost:8000/
docker compose down
```

### 변형: 코드 검사 추가하기

ruff는 코드를 실행하지 않고 안 쓰는 `import`나 정의하지 않은 이름을 찾는 도구예요. `uv add --dev ruff`로 설치하고 `uv run ruff check --select F --fix .`으로 지금 있는 문제를 고쳐요. 그다음 `test.yml`의 `pytest` 앞에 `- run: uv run ruff check --select F .` 한 줄을 추가해요. 안 쓰는 `import`를 일부러 하나 넣고 PR을 올려 `test`가 실패하는지 보고, 지운 다음 다시 올려 통과하는지 확인해요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `on: pull_request` | PR에 커밋이 올라올 때마다 워크플로 실행하기 |
| `services:` | 테스트하는 동안 컨테이너 함께 실행하기 |
| `needs: test` | `test`가 통과한 다음에만 시작하기 |
| `gh pr checks --watch` | 작업이 끝날 때까지 기다리며 결과 보기 |
| `gh run view --log-failed` | 실패한 단계의 로그만 보기 |
| `docker compose pull` | 새 이미지 받기 |
| `TAG=번호 docker compose up -d` | 그 커밋으로 만든 이미지 실행하기 |

## 문제 해결

| 오류나 증상 | 원인 | 해결 |
| --- | --- | --- |
| Actions 탭에 아무것도 나오지 않아요 | 워크플로 폴더 이름이 달라요 | 파일을 `.github/workflows/`로 옮기기 |
| `Connection refused`, 5432 | `services`나 `--health-cmd` 줄이 없어요 | `postgres`의 `options` 확인하기 |
| `relation "photos" does not exist` | 워크플로의 목록에 SQL 파일이 빠졌어요 | `테이블 만들기` 단계에 파일 이름 추가하기 |
| `repository name must be lowercase` | 아이디나 레포 이름에 대문자가 있어요 | `tags`에 소문자로 직접 적기 |
| `docker compose pull`이 `denied` | 이미지가 비공개예요 | 공개로 바꾸거나 `docker login ghcr.io` 실행하기 |
| 병합 규칙의 목록에 `test`가 없어요 | 최근 7일 안에 통과한 적이 없어요 | 워크플로를 먼저 한 번 통과시키기 |
| `invalid reference format` | `compose.yml`에 `내아이디`가 그대로 있어요 | 내 GitHub 아이디를 소문자로 적기 |
| `port is already allocated` | 다른 서버가 8000번 포트를 쓰고 있어요 | 실행 중인 FastAPI 서버 종료하기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s217`에 있어요. `demo.py`는 `s216`에서 시작하고 5분쯤 걸려요. [act](https://github.com/nektos/act)와 이미지 저장소(`registry:3`)가 필요하고, PostgreSQL과 Redis는 다른 컨테이너에서도 접속할 수 있게 `127.0.0.1`을 빼고 실행해요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 55416:5432 -d postgres:18
docker run --name lab-rd -p 56416:6379 -d redis:8
docker run --name lab-reg -p 127.0.0.1:55500:5000 -d registry:3
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
ACT=$(which act) ACT_RUNNER=my/runner REGISTRY=localhost:55500 API_PORT=8067 PG_PORT=55416 REDIS_PORT=56416 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7, act 0.2.99, Docker Compose 5.8.1. 2026년 12월 30일에 Linux에서 실행했어요.
- **GitHub에서 직접 실행해 보지는 않았어요.** 같은 `test.yml`을 내 컴퓨터에서 act로 실행했고, `setup-uv`, `login-action`, `build-push-action`은 같은 일을 하는 짧은 액션으로 바꿨어요. 이미지는 내 컴퓨터에 만든 저장소에 올리고 주소만 `ghcr.io`로 바꿔 적었어요. 수업 전에 연습용 레포에서 한 번 실행해 보세요.
- `ACT_RUNNER`는 `catthehacker/ubuntu:act-latest`에 `uv`와 `postgresql-client`를 추가한 이미지예요. GitHub의 `ubuntu-latest`에는 psql이 설치돼 있어요.
- 무료 계정에서는 공개 레포에만 규칙을 켤 수 있다는 것, 7일 조건, 패키지가 비공개로 시작하고 공개한 뒤에는 되돌릴 수 없다는 것은 2026년 12월에 GitHub 문서에서 확인했어요. GitHub 화면은 다시 그린 그림이에요. M 칩 Mac에서 `linux/amd64` 이미지를 실행하는 것과 Windows에서의 실습은 확인하지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 22강 · 여러 장을 나눠 처리하기](../216-fastapi-bulk-upload) · [커리큘럼](../README.md) · [다음: FastAPI 24강 · 서버를 나눌지 정하기 →](../218-fastapi-msa)

<!-- /curriculum:nav -->
