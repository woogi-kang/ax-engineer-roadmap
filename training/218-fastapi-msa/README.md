# FastAPI 24강 · 백엔드를 쪼갤까 말까

> 관리자가 사진 스무 장을 올렸더니 상품 목록까지 꺼져요. 사진 기능을 다른 서버로 떼어 보고, 좋아진 것과 나빠진 것을 하나씩 재요. MSA가 무엇인지, 언제 쪼개고 언제 안 쪼개는지 숫자로 말해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/218-fastapi-msa/fastapi-msa-slides.html) · [PDF 받기](https://axroadmap.com/decks/218-fastapi-msa/fastapi-msa-slides.pdf) | [FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) | [FastAPI 25강 · 화면과 API를 함께 보기](../224-fullstack-e2e) |

<!-- /curriculum:top -->

## 학습 목표

- 모놀리스, MSA, 모노레포가 무엇인지 구분해서 말해요.
- 사진 기능을 자기 데이터베이스를 가진 서버로 떼어요.
- 다른 서버에 목록을 물을 때 모아서 한 번에 물어요.
- 상대 서버가 꺼져도 우리 화면은 뜨게 해요.
- 우리 서비스를 쪼갤지 말지 까닭을 대고 정해요.

## 시작하기 전에

- FastAPI 23강 끝의 `~/shop-api`가 필요해요. **그 폴더는 고치지 않아요.** `~/shop-msa`에 복사해서 해 봐요.
- `my-pg`와 `my-redis` 컨테이너를 켜고, 켜 둔 서버와 작업자는 꺼요. `samples` 폴더에 22강의 사진이 있어야 해요. 없으면 `uv run make_photos.py 20`으로 만들어요.
- Windows는 Git Bash에서 치고 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 사진 때문에 꺼진 상품 목록 | 3~6 | 함께 꺼지는 까닭, 22강의 답, 나누는 세 방법 |
| 2 · MSA가 뭔가요 | 7~10 | 뜻, 약속 셋, 모노레포와의 차이, 폴더 모양 |
| 3 · 사진 서버를 떼어 봐요 | 11~15 | 새 앱, 표 옮기기, 물어보고 확인하기, nginx |
| 4 · 나빠진 것 재기 | 16~22 | 느려진 상품 목록, 꺼진 사진 서버, 남은 사진, 트랜잭션 |
| 5 · 좋아진 것 재기 | 23~27 | 번지지 않는 고장, 따로 내보내기, 앱마다 테스트 |
| 6 · 쪼갤까 말까 | 28~31 | 한 장 비교, 쪼갤 때와 아닐 때, 계단 |
| 정리 | 32~34 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 말 세 개 (4, 7, 9쪽)

| 말 | 뜻 |
| --- | --- |
| 모놀리스 | 한 프로그램으로 켜는 백엔드. 우리의 `shop-api`예요 |
| MSA | 백엔드를 일 하나씩 맡은 작은 서버로 나누는 방식. 서버마다 자기 데이터베이스를 갖고 따로 내보내고, 서로는 API로만 부탁해요 |
| 모노레포 | 여러 프로젝트의 코드를 레포 하나에 두는 것. 서버가 몇 개인지와는 상관없어요 |

### 함수를 부르던 자리에 네트워크가 들어와요 (17~20쪽)

상품 30개의 사진 번호를 상품마다 물으면 30번 다녀와요. 번호를 모아 한 번에 물어요. 그리고 상대는 꺼질 수도, 답을 안 줄 수도 있어요. `timeout`을 짧게 적고, 못 받으면 사진 없이 보여 줘요.

### 데이터베이스가 해 주던 일이 우리 일이 돼요 (13, 21, 22쪽)

외래 키가 없는 상품을 막아 주고, 상품을 지울 때 사진도 지워 줬어요. 데이터베이스가 둘이면 그 일을 코드로 해요. 트랜잭션도 데이터베이스 하나 안에서만 통해요. 함께 저장해야 하는 일은 나누지 않아요.

### 한 계단씩 올라가요 (29, 30쪽)

한 덩어리로 시작하고, 안에서 파일을 잘 나누고, 무거운 일을 작업자로 떼고, 그래도 까닭이 남은 부분만 서버로 떼요. 우리 문구는 셋째 계단이면 충분해요.

## 실습

### 1. 복사본 만들기

[시작 파일](./start/)을 받아요. 사진 서버와 재는 도구가 들어 있어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
mkdir -p ~/shop-msa/apps
cp -r ~/shop-api ~/shop-msa/apps/shop-api
cd ~/shop-msa/apps/shop-api
rm -rf .git .github .venv uv.lock Dockerfile .dockerignore compose.yml
unzip -o ~/Downloads/218-fastapi-msa-start.zip -d ~/shop-msa
cd ~/shop-msa
uv sync --all-packages
```

### 2. 나누기 전에 재기

상품을 26개 더 넣고, 상품마다 사진 줄을 두 개씩 넣어요. 연습용이고 8번에서 지워요.

```bash
cd ~/shop-msa/apps/shop-api
docker exec -i my-pg psql -U postgres -d shop_demo < more_products.sql
cp ../../boards/join.py board.py
```

`main.py`의 `import auth` 아래에 `import board`를, `app.include_router(photos.router)` 아래에 다음 줄을 넣어요.

```python
app.include_router(board.router)
```

`models.py` 맨 아래에 넣어요.

```python
class BoardLine(BaseModel):
    id: int
    name: str
    photoIds: list[int]
```

서버를 켜고, 새 터미널에서 재요. 앞으로도 서버와 재는 터미널을 따로 써요.

```bash
cd ~/shop-msa/apps/shop-api
uv run fastapi run
```

```bash
cd ~/shop-msa/apps/shop-api
curl -s localhost:8000/board | head -c 170
uv run measure.py http://localhost:8000/board
```

나온 시간을 적어 둬요.

### 3. 사진 서버 켜기

데이터베이스를 만들고 사진 표를 옮겨요. `photo_test`는 테스트용이에요. 22강의 작업자가 줄이고 있던 사진이 있다면 다 끝난 다음에 옮겨요.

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

`.env`의 비밀번호를 내 것으로 고치고 켜요. 셋째 터미널이에요.

```bash
uv run pytest
uv run fastapi run --port 8001
```

`7 passed`가 나오고, `curl 'localhost:8001/photos?productId=1'`에 사진 번호가 나오면 돼요. 2번에서 넣은 연습용 줄은 번호만 있고 사진 파일이 없어서 `/photos/번호`로 열면 `500`이에요.

### 4. 상품마다 묻기, 모아서 묻기

`apps/shop-api`의 `settings.py`에서 `mail_url` 아래에 한 줄을 넣어요.

```python
    photo_url: str = "http://127.0.0.1:8001"
```

`board.py`를 바꾸고, 8000번 서버를 껐다 켠 다음 재요. 두 파일을 차례로 해요.

```bash
cp ../../boards/each.py board.py
```

```bash
cp ../../boards/once.py board.py
```

| `board.py` | 내가 잰 시간 | 다녀온 횟수 |
| --- | --- | --- |
| `join.py` (나누기 전) | | 0 |
| `each.py` | | 30 |
| `once.py` | | 1 |

### 5. 사진 서버를 끄고도 뜨게 하기

8001번 서버를 `Ctrl+C`로 끄고 `curl -i localhost:8000/board`를 쳐요. `500`이 나와요. 이제 마지막 파일로 바꾸고 8000번을 껐다 켜요.

```bash
cp ../../boards/safe.py board.py
```

달라진 곳은 `timeout`과 `ask_photos`예요. 다시 열면 `200`이고 `photoIds`가 비어 있어요. 서버 기록에는 `사진을 못 받았어요`가 남아요. 다 봤으면 8001번을 다시 켜요.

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

### 6. 상품을 지우고 남은 사진 찾기

관리자 토큰을 `BOSS`에 담아요. 상품을 하나 만들고, 사진을 올리고, 상품을 지워요. `31` 자리에는 첫 명령에서 나온 번호를 적어요.

```bash
export BOSS=$(curl -s localhost:8000/token -d "username=boss" -d "password=shop-pass-1" | uv run python -c "import json, sys; print(json.load(sys.stdin)['access_token'])")
curl localhost:8000/products -H "Content-Type: application/json" -H "Authorization: Bearer $BOSS" -d '{"name": "딸기 라테", "price": 5500}'
curl -F file=@samples/product01.jpg localhost:8001/products/31/photos -H "Authorization: Bearer $BOSS"
curl -i -X DELETE localhost:8000/products/31 -H "Authorization: Bearer $BOSS"
cd ../photo-api
uv run orphans.py
cd ../shop-api
```

없는 번호인 `/products/999/photos`로도 올려 봐요. `404`가 나와요.

### 7. 주소를 하나로 모으고 한쪽씩 꺼 보기

```bash
cd ~/shop-msa
docker run -d --name msa-nginx -p 8080:80 --add-host host.docker.internal:host-gateway -v "$PWD/nginx.conf:/etc/nginx/conf.d/default.conf:ro" nginx
curl localhost:8080/products/1
curl 'localhost:8080/photos?productId=1'
cd apps/shop-api
uv run knock.py http://localhost:8080 10
```

`knock.py`가 도는 10초 동안 8001번을 껐다 켜요. 상품 목록은 0번 실패해요. 한 번 더 돌리면서 이번에는 8000번을 껐다 켜요. 몇 번 실패했는지 견줘요.

### 8. 옛 사진 코드 지우고 정리하기

새 길이 잘 되니 `shop-api`에서 사진 코드를 빼요. `done`에는 사진을 뺀 파일이 들어 있어요.

```bash
rm photos.py shrink.py sweep.py upload.html photos.sql photos_status.sql test_photos.py
cp ../../done/*.py ../../done/pyproject.toml ../../done/.env.example .
uv run pytest
```

`59 passed`가 나와요. 끝나면 서버를 모두 끄고 연습용 줄을 지워요. `shop_demo`의 `photos` 표는 지우지 않아요. `~/shop-api`가 아직 써요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < clean_up.sql
docker rm -f msa-nginx
```

25강은 `~/shop-api`에서 이어 가요.

### 변형: 주문을 떼었다면

사진 말고 주문을 다른 서버로 떼었다고 해 봐요. `orders.py`를 열고, 주문 하나를 받을 때 `shop-api`에 물어야 하는 것을 모두 적어요. 가격, 품절, 누구인지, 작업 줄, 출고 알림까지 나와요. 사진과 견줘 어느 쪽이 자르기 좋은 자리인지 한 줄로 써요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `members = ["apps/*"]` | 여러 앱이 `uv.lock` 하나를 함께 쓰기 |
| `uv sync --all-packages` | 모든 앱의 패키지 깔기 |
| `uv run fastapi run --port 8001` | 둘째 앱 켜기 |
| `pg_dump -t photos --data-only` | 표 하나의 줄을 글로 뽑기 |
| `product_id = ANY(%s)` | 번호 목록 안에 있는 줄 찾기 |
| `httpx2.Client(timeout=0.5)` | 0.5초까지만 기다리기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `address already in use` | 두 앱을 같은 포트로 켰어요 | 사진 서버에 `--port 8001` 적기 |
| `/board`의 `photoIds`가 늘 비어요 | 못 받아서 빈 목록을 줬어요 | 서버 기록의 `WARNING` 줄 보기 |
| 올릴 때 `503` | `shop-api`가 꺼졌어요 | 8000번 켜기, `SHOP_URL` 확인하기 |
| 올릴 때 `401` | 토큰이 없거나 오래됐어요 | `BOSS`를 다시 채우기 |
| `502 Bad Gateway` | nginx 뒤의 앱이 꺼졌어요 | 8000번과 8001번에 바로 물어보기 |
| `relation "photos" does not exist` | `photo_demo`에 표가 없어요 | `photos.sql` 넣기 |
| `No module named 'httpx2'` 같은 오류 | 앱의 패키지가 덜 깔렸어요 | `~/shop-msa`에서 `uv sync --all-packages` |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s218`에 있어요. `demo.py`는 4분쯤 걸려요. 컨테이너가 닿아야 하니 PostgreSQL과 Redis는 `127.0.0.1`을 빼고 켜요. `start` 폴더는 `tools/start.py`가 만들어요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 55416:5432 -d postgres:18
docker run --name lab-rd -p 56416:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8068 PHOTO_PORT=8069 NGINX_PORT=8168 PG_PORT=55416 REDIS_PORT=56416 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/start.py && python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, PostgreSQL 18.7, nginx(alpine). 2026년 12월 30일에 Linux에서 실행했어요. 시간은 컴퓨터마다 달라요.
- 3, 23, 24쪽의 꺼지는 장면은 메모리를 700MB로 묶은 컨테이너예요. 23강의 Dockerfile로 `s215`, `s217`, `photo-api`의 이미지를 만들고 `docker run -m 700m --memory-swap 700m`으로 켰어요. 21강 코드는 연결이 열 개라 사진 열 장을 한꺼번에 펼쳐요. 수업에서 보여 주려면 이미지를 미리 만들어 둬요.
- 25쪽은 같은 메모리에서 돌고 있는 컨테이너를 `docker restart`로 껐다 켠 결과예요.
- 사진 서버는 22강의 작업 줄을 옮기지 않았어요. 21강처럼 요청 안에서 줄여요. 답에 `status`가 없어서 22강의 여러 장 올리기 화면은 고치지 않으면 못 써요.
- 상태 확인을 꼭 통과하게 한 레포에서 `paths`로 건너뛴 워크플로는 기다리는 상태로 남아 병합이 막혀요. 2026년 12월에 GitHub 문서에서 확인했어요. 워크플로는 실제로 돌려 보지 않았어요.
- Windows와 Mac은 확인하지 못했어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) · [커리큘럼](../README.md) · [다음: FastAPI 25강 · 화면과 API를 함께 보기 →](../224-fullstack-e2e)

<!-- /curriculum:nav -->
