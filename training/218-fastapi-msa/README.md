# FastAPI 24강 · 서버를 나눌지 정하기

> 상품 목록, 주문, 사진 업로드를 함께 처리하던 서버에서 사진 기능만 별도 서버로 분리하고, 전과 후의 실패 횟수와 응답 시간을 비교해요. 분리하면 장애가 번지지 않는 대신 조회가 느려지고 관리할 서버가 늘어나요. 측정한 결과로 MSA의 장단점과 서버를 나누는 기준을 정리해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/218-fastapi-msa/fastapi-msa-slides.html) · [PDF 받기](https://axroadmap.com/decks/218-fastapi-msa/fastapi-msa-slides.pdf) | [FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) | [FastAPI 25강 · 화면과 API를 함께 보기](../224-fullstack-e2e) |

<!-- /curriculum:top -->

## 학습 목표

- 모놀리스, MSA, 모노레포의 뜻을 구분해서 설명해요.
- 사진 기능을 전용 데이터베이스가 있는 서버로 분리해요.
- 다른 서버의 데이터 여러 건을 요청 한 번으로 조회해요.
- 다른 서버가 꺼져도 우리 화면은 열리게 해요.
- 서비스를 나눌지 판단하고 이유를 설명해요.

## 시작하기 전에

- FastAPI 23강까지 만든 `~/shop-api`가 필요해요. **이 폴더는 고치지 않고** `~/shop-msa`에 복사해서 실습해요. 25강부터 다시 `~/shop-api`를 이어서 써요.
- `my-pg`와 `my-redis` 컨테이너를 실행하고, 실행 중인 서버와 작업자는 종료해요.
- `samples` 폴더에 22강의 사진이 있어야 해요. 없으면 `~/shop-api`에서 `uv run make_photos.py 20`을 실행해 만들어요.
- Windows에서는 Git Bash를 쓰고, 터미널을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 입력해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 사진 업로드로 함께 멈춘 상품 목록 | 3~6 | 메모리를 다 쓴 서버, 22강의 작업자, 백엔드를 나누는 세 가지 방법 |
| 2 · MSA의 뜻과 규칙 | 7~10 | 뜻, 규칙 세 가지, 모노레포와의 차이, 폴더 구조 |
| 3 · 사진 서버 분리하기 | 11~15 | 새 앱, 테이블 옮기기, 상품과 관리자 확인, nginx |
| 4 · 나빠진 점 측정하기 | 16~22 | 느려진 조회, 꺼진 사진 서버, 삭제되지 않은 사진, 트랜잭션 |
| 5 · 좋아진 점 측정하기 | 23~27 | 번지지 않는 장애, 따로 배포하기, 앱마다 테스트하기 |
| 6 · 서버를 나눌지 판단하기 | 28~31 | 측정 결과 비교, 나눌 때와 미룰 때, 한 단계씩 나누기 |
| 정리 | 32~34 | 오류 해결 표, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3~5쪽)

쇼핑몰 서버 하나가 상품 목록, 주문, 로그인, 사진 업로드를 모두 처리하고 있어요. 관리자가 상품 사진 20장을 한꺼번에 올리자, 사진 크기를 줄이던 서버가 메모리를 다 쓰고 꺼졌어요. 사진과 상관없이 상품만 보던 고객도 화면을 열 수 없었고, 그동안 보낸 상품 목록 요청은 80번 중 77번 실패했어요.

사진 기능을 다른 서버로 분리하면 이런 장애는 막을 수 있지만 새로 생기는 문제도 있어서, 분리하기 전과 후를 같은 방법으로 측정해 비교해요. 이 글의 실패 횟수는 사진을 처리하는 서버의 메모리를 700MB로 제한했을 때의 값이고, 조회 시간은 메모리를 제한하지 않고 잰 값이에요. 둘 다 연습용 데이터로 측정했어요.

### 배우는 내용 (4, 7, 9쪽)

| 용어 | 뜻 |
| --- | --- |
| 모놀리스 | 모든 기능을 프로그램 하나로 실행하는 백엔드 |
| MSA | 백엔드를 기능별 작은 서버로 나누고, 서버마다 따로 실행하고 배포하는 방식 |
| 모노레포 | 여러 프로젝트의 코드를 레포 하나에 보관하는 방식 |

모놀리스와 MSA는 서버를 어떻게 나누는지, 모노레포는 코드를 어디에 보관하는지를 말해요. 서버가 여러 개여도 코드는 레포 하나에 둘 수 있고, 실습에서도 레포 하나에 서버 두 개를 만들어요.

### 필요한 이유 (23, 25쪽)

서버를 나누면 한 기능에 문제가 생겨도 다른 기능은 계속 쓸 수 있어요. 사진 서버를 분리하고 똑같이 20장을 올렸을 때 사진 서버는 또 꺼졌지만, 상품 목록 요청은 80번 모두 성공했어요.

배포할 때도 차이가 나요. 서버가 하나면 사진 코드만 바꿔도 전체를 다시 시작해야 해서, 그동안 상품 목록 요청이 100번 중 12번 실패했어요. 서버를 나누고 사진 서버만 배포했을 때는 한 번도 실패하지 않았어요.

하지만 상품 목록이 멈추는 문제만 해결한다면 서버를 나누지 않아도 돼요. 22강에서처럼 사진 크기를 줄이는 일을 작업자에게 맡겼더니, 서버가 하나여도 상품 목록 요청은 한 번도 실패하지 않았어요. 서버를 나누면 관리할 서버와 데이터베이스가 늘어나니, 작업자처럼 비용이 적게 드는 방법부터 검토하세요.

### 분리한 뒤의 구조 (7~8, 15쪽)

```mermaid
flowchart TB
    U["브라우저"] --> N["nginx<br/>주소 하나"]
    N --> S["상품 서버<br/>상품, 주문, 로그인"]
    N --> P["사진 서버"]:::hot
    S --> SD[("상품 DB")]
    P --> PD[("사진 DB")]
```

서버를 나눌 때는 다음 규칙을 지켜야 해요.

1. 서버마다 자기 데이터베이스만 사용해요. 다른 서버의 테이블을 직접 읽으면, 그쪽에서 열 이름을 바꾸는 순간 우리 서버에서도 오류가 나요.
2. 다른 서버의 기능이 필요하면 API로 요청해요. 서로 다른 프로그램이라 함수를 직접 호출할 수 없어요.
3. 서버를 하나씩 따로 배포할 수 있어야 해요. 항상 같이 배포해야 한다면 서버를 나눈 의미가 없어요.

### 조회 속도 (16~18쪽)

상품 30개와 각 상품의 사진 번호를 보여 주는 화면으로 비교했어요. 두 테이블이 한 데이터베이스에 있을 때는 SQL 한 번으로 조회했지만, 분리한 뒤에는 사진 서버에 네트워크 요청을 보내야 해요.

| 사진 번호를 조회하는 방법 | 걸린 시간 |
| --- | --- |
| 분리 전, SQL 한 번 | 4.1ms |
| 분리 후, 상품마다 요청(30번) | 110.5ms |
| 분리 후, 상품 번호를 모아 한 번에 요청 | 8.5ms |

상품마다 보내던 요청을 한 번으로 모으면 110.5ms가 8.5ms로 줄어요. 그래도 다른 서버와 통신하는 시간이 더해져서 분리하기 전보다는 느려요.

### 다른 서버가 꺼졌을 때 (19~20쪽)

서버를 나눠도 사진 서버에 요청을 보내는 화면은 함께 멈출 수 있어요. 처음 분리했을 때는 사진 서버가 멈추자 상품 화면도 5초를 기다린 뒤 `500` 오류를 냈어요. 사진 서버에 보내는 요청을 0.5초까지만 기다리고 실패하면 빈 목록을 쓰도록 고치자, 0.5초 만에 사진만 빠진 화면이 나왔어요.

사진은 없어도 상품 정보를 볼 수 있지만, 결제 금액은 빈칸으로 두고 넘어가면 안 돼요. 다른 서버가 응답하지 않을 때 어떤 데이터를 빼도 되는지 미리 정해 둬요.

### 데이터 불일치 (13, 21~22쪽)

데이터베이스가 하나일 때는 외래 키 덕분에 없는 상품에는 사진을 등록할 수 없었고, 상품을 삭제하면 사진도 함께 삭제됐어요. 데이터베이스를 나누면 상품이 있는지 확인하는 코드와 남은 사진을 찾아 지우는 코드를 직접 작성해야 해요. 트랜잭션도 데이터베이스 하나 안에서만 적용돼요. 상품을 삭제하면서 사진 서버에도 삭제를 요청하게 만들어도, 그때 사진 서버가 꺼져 있으면 사진만 남아요.

주문과 재고처럼 함께 저장하거나 함께 취소해야 하는 데이터는 한 서버에 둬요.

### 장단점 (28쪽)

| 비교 항목 | 서버 하나 | 사진 서버 분리 |
| --- | --- | --- |
| 사진을 많이 올릴 때 상품 목록 | 80번 중 77번 실패 | **0번 실패** |
| 사진 코드를 배포할 때 상품 목록 | 100번 중 12번 실패 | **0번 실패** |
| 사진 번호까지 보여 주는 화면 | **4.1ms** | 8.5ms(모아서 요청했을 때) |
| 상품을 삭제할 때 사진 | **함께 삭제돼요** | 남아요. 찾아서 지우는 프로그램이 필요해요 |
| 상품이 있는지, 관리자인지 확인 | **테이블을 한 번 조회해요** | 다른 서버에 요청해요. 그 서버가 꺼져 있으면 `503`이 나와요 |
| 관리할 대상 | **서버 1개, DB 1개** | 서버 2개, DB 2개, nginx |

굵은 글씨가 더 나은 쪽이에요. 장애와 배포 문제는 나아졌지만 조회는 느려졌고, 두 데이터베이스의 내용을 맞추고 서버를 관리하는 일이 늘었어요. 이 비용을 들여서라도 장애나 배포 문제를 해결해야 할 때 분리해요.

### 선택 기준 (29~30쪽)

| 분리를 검토할 때 | 아직 분리하지 않을 때 |
| --- | --- |
| 팀이 여럿이라 배포할 때마다 서로 기다려요 | 혼자 또는 작은 팀이 개발해요 |
| 기능마다 필요한 컴퓨터가 달라요(사진은 메모리, 모델은 GPU) | 기능을 어디서 나눠야 할지 아직 몰라요 |
| 한 기능에만 요청이 몰려요 | 항상 함께 저장해야 하는 데이터예요 |
| 결제처럼 꺼지면 안 되는 기능이 메모리를 많이 쓰는 작업과 한 서버에 있어요 | 응답이 느린 것이 문제예요. 인덱스와 작업자를 먼저 써 보세요 |

처음에는 서버 하나로 시작하고, 코드가 늘어나면 파일을 나눠요. 그다음 무거운 작업을 작업자에게 맡기고, 그래도 분리할 이유가 있는 기능만 별도 서버로 만들어요. 혼자 만드는 쇼핑몰이라면 작업자를 쓰는 단계로 충분해요.

## 실습

### 1. 복사본 만들기

[시작 파일](./start/)을 받아요. 사진 서버의 코드와 측정에 쓸 프로그램이 들어 있어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔서 실행해요.

```bash
mkdir -p ~/shop-msa/apps
cp -r ~/shop-api ~/shop-msa/apps/shop-api
cd ~/shop-msa/apps/shop-api
rm -rf .git .github .venv uv.lock Dockerfile .dockerignore compose.yml
unzip -o ~/Downloads/218-fastapi-msa-start.zip -d ~/shop-msa
cd ~/shop-msa
uv sync --all-packages
```

### 2. 분리하기 전에 측정하기

연습 상품 26개를 추가하고, 상품마다 사진 데이터를 두 개씩 넣어요. 처음에 있던 네 개와 합치면 상품은 30개예요. 측정에만 쓰는 데이터라서 실습 8에서 지워요.

```bash
cd ~/shop-msa/apps/shop-api
docker exec -i my-pg psql -U postgres -d shop_demo < more_products.sql
cp ../../boards/join.py board.py
```

`main.py`의 `import auth` 아래에 `import board`를, `app.include_router(photos.router)` 아래에 다음 줄을 추가해요.

```python
app.include_router(board.router)
```

`models.py` 맨 아래에 응답 모델을 추가해요.

```python
class BoardLine(BaseModel):
    id: int
    name: str
    photoIds: list[int]
```

첫 번째 터미널에서 서버를 실행하고, 두 번째 터미널에서 걸린 시간을 측정해요. 다음 실습에서도 서버와 측정은 서로 다른 터미널에서 실행해요.

```bash
cd ~/shop-msa/apps/shop-api
uv run fastapi run
```

```bash
cd ~/shop-msa/apps/shop-api
curl -s localhost:8000/board | head -c 170
uv run measure.py http://localhost:8000/board
```

`measure.py`가 출력한 시간을 적어 두고 실습 4의 결과와 비교해요.

### 3. 사진 서버 실행하기

두 번째 터미널에서 사진 서버의 데이터베이스를 만들고 `photos` 테이블을 옮겨요. `photo_test`는 테스트할 때 쓰는 데이터베이스예요. 22강에서 접수만 하고 줄이지 않은 사진이 있으면 `uv run worker.py a`로 먼저 모두 처리하고 작업자를 종료해요.

```bash
cd ~/shop-msa
docker exec my-pg createdb -U postgres photo_demo
docker exec my-pg createdb -U postgres photo_test
docker exec -i my-pg psql -U postgres -d photo_demo < apps/photo-api/photos.sql
docker exec -i my-pg psql -U postgres -d photo_test < apps/photo-api/photos.sql
docker exec my-pg pg_dump -U postgres -d shop_demo -t photos --data-only | docker exec -i my-pg psql -q -U postgres -d photo_demo
docker exec my-pg psql -U postgres -d photo_demo -c 'SELECT count(*), max(id) FROM photos'
cp -r apps/shop-api/files apps/photo-api/files
cd apps/photo-api
cp .env.example .env
```

`.env`의 비밀번호를 내 비밀번호로 바꿔요. 세 번째 터미널을 열어 테스트하고 서버를 실행해요.

```bash
cd ~/shop-msa/apps/photo-api
uv run pytest
uv run fastapi run --port 8001
```

`7 passed`가 나오고, 두 번째 터미널에서 `curl 'localhost:8001/photos?productId=1'`을 실행했을 때 사진 번호가 나오면 돼요. 실습 2에서 추가한 데이터에는 실제 사진 파일이 없어서 `/photos/번호`를 열면 `500`이 나와요.

### 4. 상품마다 요청하기, 모아서 요청하기

`apps/shop-api`의 `settings.py`에서 `mail_url` 아래에 사진 서버의 주소를 추가해요.

```python
    photo_url: str = "http://127.0.0.1:8001"
```

먼저 `board.py`를 상품마다 요청하는 `each.py`로 바꿔요. 8000번 서버를 다시 시작하고, 실습 2의 `measure.py` 명령으로 시간을 재요.

```bash
cd ~/shop-msa/apps/shop-api
cp ../../boards/each.py board.py
```

이번에는 번호를 모아 요청하는 `once.py`로 바꾸고, 서버를 다시 시작해 같은 방법으로 재요.

```bash
cp ../../boards/once.py board.py
```

| `board.py` | 내가 잰 시간 | 사진 서버에 보낸 요청 |
| --- | --- | --- |
| `join.py` (분리 전) | | 0번 |
| `each.py` | | 30번 |
| `once.py` | | 1번 |

### 5. 사진 서버가 꺼져도 상품 보여 주기

8001번 서버를 `Ctrl+C`로 종료하고 `curl -i localhost:8000/board`를 실행하면 `500`이 나와요. `safe.py`로 바꾸고 8000번 서버를 다시 시작해요.

```bash
cp ../../boards/safe.py board.py
```

`safe.py`는 사진 서버의 응답을 0.5초까지만 기다리고(`timeout=0.5`), 요청이 실패하면 `ask_photos`에서 빈 목록을 반환해요. 그래서 같은 주소를 다시 요청하면 `200`이 나오고 `photoIds`만 비어 있어요. 서버 기록에는 `사진을 못 받았어요`가 남아요. 확인했으면 8001번 서버를 다시 실행해요.

```python
def ask_photos(product_ids):
    try:
        res = photo_api.get("/photos", params={"productId": product_ids})
        res.raise_for_status()
    except httpx2.HTTPError as error:
        log.warning("사진을 못 받았어요 %r", error)
        return []
    return res.json()
```

### 6. 상품을 삭제하고 남은 사진 찾기

관리자 토큰을 `BOSS` 변수에 저장해요. 상품을 하나 등록하고 사진을 올린 다음, 그 상품을 삭제해요. `31`은 상품을 등록했을 때 응답에 나온 `id`로 바꿔요.

```bash
export BOSS=$(curl -s localhost:8000/token -d "username=boss" -d "password=shop-pass-1" | uv run python -c "import json, sys; print(json.load(sys.stdin)['access_token'])")
curl localhost:8000/products -H "Content-Type: application/json" -H "Authorization: Bearer $BOSS" -d '{"name": "젤펜세트", "price": 5500}'
curl -F file=@samples/product01.jpg localhost:8001/products/31/photos -H "Authorization: Bearer $BOSS"
curl -i -X DELETE localhost:8000/products/31 -H "Authorization: Bearer $BOSS"
cd ../photo-api
uv run orphans.py
cd ../shop-api
```

`orphans.py`는 방금 삭제한 상품에 남아 있는 사진의 번호를 출력해요. 없는 상품인 `/products/999/photos`로 사진을 올리면 `404`가 나와요.

### 7. 주소를 하나로 모으고 서버를 하나씩 다시 시작하기

nginx를 실행하면 두 서버에 보내는 요청을 8080번 주소 하나로 모을 수 있어요.

```bash
cd ~/shop-msa
docker run -d --name msa-nginx -p 8080:80 --add-host host.docker.internal:host-gateway -v "$PWD/nginx.conf:/etc/nginx/conf.d/default.conf:ro" nginx
curl localhost:8080/products/1
curl 'localhost:8080/photos?productId=1'
cd apps/shop-api
uv run knock.py http://localhost:8080 10
```

`knock.py`가 상품 목록을 요청하는 10초 동안 8001번 서버를 다시 시작해요. 상품 목록은 한 번도 실패하지 않아요. `knock.py`를 한 번 더 실행하고 이번에는 8000번 서버를 다시 시작해서, 실패한 횟수를 비교해요.

### 8. 원래 사진 코드 지우고 정리하기

사진 서버가 잘 동작하는 것을 확인했으니 `shop-api`에서 사진 코드를 지워요. `done` 폴더의 파일은 사진 코드를 뺀 완성 코드예요.

```bash
rm photos.py shrink.py sweep.py upload.html photos.sql photos_status.sql test_photos.py
cp ../../done/*.py ../../done/pyproject.toml ../../done/.env.example .
uv run pytest
```

`59 passed`가 나오면 서버를 모두 종료하고 실습 2에서 추가한 데이터를 지워요. `shop_demo`의 `photos` 테이블은 `~/shop-api`에서 계속 쓰니 지우지 마세요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < clean_up.sql
docker rm -f msa-nginx
```

### 변형: 주문을 분리한다면

사진 대신 주문을 다른 서버로 분리한다고 생각해 봐요. `orders.py`를 열고, 주문 하나를 받을 때 `shop-api`에 요청해야 하는 것을 모두 적어 보세요. 가격, 품절 여부, 주문한 사용자, 작업 큐, 출고 알림이 나오면 다 찾은 거예요. 그다음 사진과 주문 가운데 어느 쪽이 분리하기 좋은지, 이유와 함께 한 문장으로 적어요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `members = ["apps/*"]` | 여러 앱이 `uv.lock` 하나를 함께 쓰게 하기 |
| `uv sync --all-packages` | 모든 앱의 패키지 설치하기 |
| `uv run fastapi run --port 8001` | 사진 서버를 8001번 포트로 실행하기 |
| `pg_dump -t photos --data-only` | 테이블 하나의 데이터를 텍스트로 출력하기 |
| `product_id = ANY(%s)` | 번호 목록에 있는 행 찾기 |
| `httpx2.Client(timeout=0.5)` | 0.5초까지만 기다리기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `address already in use` | 두 앱이 같은 포트를 써요 | 사진 서버를 `--port 8001`로 실행하기 |
| `/board`의 `photoIds`가 늘 비어 있어요 | 사진을 못 받아 빈 목록을 반환했어요 | 서버 기록의 `WARNING`에서 이유 확인하기 |
| 사진을 올릴 때 `503` | `shop-api`가 꺼졌거나 주소가 달라요 | 8000번 서버를 실행하고 `SHOP_URL` 확인하기 |
| 사진을 올릴 때 `401` | 토큰이 없거나 만료됐어요 | 실습 6의 첫 명령으로 `BOSS`를 다시 저장하기 |
| `502 Bad Gateway` | nginx가 연결할 서버가 꺼졌어요 | 8000번과 8001번에 직접 요청해서 꺼진 서버 찾기 |
| `relation "photos" does not exist` | `photo_demo`에 테이블이 없어요 | 실습 3의 `photos.sql` 명령 실행하기 |
| `No module named 'httpx2'` 같은 오류 | 앱의 패키지를 모두 설치하지 않았어요 | `~/shop-msa`에서 `uv sync --all-packages` 실행하기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s218`에 있어요. `demo.py`는 4분쯤 걸려요. 다른 컨테이너에서도 접속해야 하므로 PostgreSQL과 Redis는 `127.0.0.1`을 빼고 실행해요. `start` 폴더는 `tools/start.py`가 만들어요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 55416:5432 -d postgres:18
docker run --name lab-rd -p 56416:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8068 PHOTO_PORT=8069 NGINX_PORT=8168 PG_PORT=55416 REDIS_PORT=56416 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/start.py && python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, PostgreSQL 18.7, nginx(alpine). 2026년 12월 30일에 Linux에서 실행했어요. 시간은 컴퓨터마다 달라요.
- 3, 5, 23, 24쪽은 메모리를 700MB로 제한한 컨테이너에서 실행한 결과예요. 23강의 Dockerfile로 `s215`, `s217`, `photo-api`의 이미지를 만들고 `docker run -m 700m --memory-swap 700m`으로 실행했어요. 21강 코드는 데이터베이스 연결이 열 개라 사진 열 장을 동시에 처리해요. 수업에서 보여 주려면 이미지를 미리 만들어 두세요.
- 25쪽은 같은 메모리로 실행 중인 컨테이너를 `docker restart`로 다시 시작한 결과예요.
- 22강의 작업 큐는 사진 서버로 옮기지 않았어요. 21강처럼 요청 안에서 사진을 줄여요. 응답에 `status`가 없어서 22강의 여러 장 올리기 화면은 고쳐야 쓸 수 있어요.
- 상태 확인을 필수로 지정한 레포에서 워크플로를 `paths`로 건너뛰면 그 확인이 대기 상태로 남아서 병합할 수 없어요. 2026년 12월에 GitHub 문서에서 확인했고, 워크플로를 실제로 실행해 보지는 않았어요.
- Windows와 Mac에서는 실행해 보지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) · [커리큘럼](../README.md) · [다음: FastAPI 25강 · 화면과 API를 함께 보기 →](../224-fullstack-e2e)

<!-- /curriculum:nav -->
