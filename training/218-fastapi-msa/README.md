# FastAPI 24강 · 백엔드를 쪼갤까 말까

> 관리자가 사진 스무 장을 올렸더니 상품 목록까지 꺼져요. 사진 기능을 다른 서버로 떼어 보고, 좋아진 것과 나빠진 것을 하나씩 재요. MSA가 무엇인지, 언제 쪼개고 언제 안 쪼개는지 숫자로 말해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/218-fastapi-msa/fastapi-msa-slides.html) · [PDF 받기](https://axroadmap.com/decks/218-fastapi-msa/fastapi-msa-slides.pdf) | [FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- 모놀리스, MSA, 모노레포가 무엇인지 구분해서 말해요.
- 사진 기능을 자기 데이터베이스를 가진 서버로 떼어요.
- 다른 서버에 목록을 물을 때 모아서 한 번에 물어요.
- 상대 서버가 꺼져도 우리 화면은 뜨게 해요.
- 서비스를 쪼갤지 말지 까닭을 대고 정해요.

## 시작하기 전에

- FastAPI 23강 끝의 `~/cafe-api`가 필요해요. **그 폴더는 고치지 않아요.** `~/cafe-msa`에 복사해서 해 봐요.
- `my-pg`와 `my-redis` 컨테이너를 켜고, 켜 둔 서버와 작업자는 꺼요. `samples` 폴더에 22강의 사진이 있어야 해요. 없으면 `uv run make_photos.py 20`으로 만들어요.
- Windows는 Git Bash에서 치고 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 사진 때문에 꺼진 메뉴판 | 3~6 | 함께 꺼지는 까닭, 22강의 답, 나누는 세 방법 |
| 2 · MSA가 뭔가요 | 7~10 | 뜻, 약속 셋, 모노레포와의 차이, 폴더 모양 |
| 3 · 사진 서버를 떼어 봐요 | 11~15 | 새 앱, 표 옮기기, 물어보고 확인하기, nginx |
| 4 · 나빠진 것 재기 | 16~22 | 느려진 메뉴판, 꺼진 사진 서버, 남은 사진, 트랜잭션 |
| 5 · 좋아진 것 재기 | 23~27 | 번지지 않는 고장, 따로 내보내기, 앱마다 테스트 |
| 6 · 쪼갤까 말까 | 28~31 | 한 장 비교, 쪼갤 때와 아닐 때, 계단 |
| 정리 | 32~34 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 이런 상황에서 써요 (3~5쪽)

쇼핑몰 서버 하나가 상품 목록, 주문, 로그인, 사진 올리기를 모두 맡고 있어요. 관리자가 상품 사진 스무 장을 한꺼번에 올리자 사진을 줄이던 서버가 메모리를 다 써서 꺼졌어요. 그동안 상품 목록은 80번 열어 77번 실패했어요. 사진과 상관없이 상품만 보던 사람도 화면을 못 봤어요.

"사진 기능만 다른 서버에 있었다면 목록은 괜찮았을까요?" 이번 강의에서는 사진을 실제로 떼어 보고, 얻은 것과 잃은 것을 재요. 숫자는 메모리를 700MB로 묶은 컨테이너와 연습용 데이터로 잰 값이에요.

### 무엇을 배우나요? (4, 7, 9쪽)

| 말 | 뜻 | 묻는 것 |
| --- | --- | --- |
| 모놀리스 | 한 프로그램으로 켜는 백엔드 | 서버가 하나인가요? |
| MSA | 백엔드를 일 하나씩 맡은 작은 서버로 나누는 방식 | 서버를 따로 켜고 따로 내보내나요? |
| 모노레포 | 여러 프로젝트의 코드를 레포 하나에 두는 것 | 코드가 어디에 있나요? |

모노레포는 서버가 몇 개인지와 상관없어요. 레포 하나에 서버 두 개를 둘 수도 있고, 이번 실습이 그 모양이에요.

### 왜 나누나요? (23, 25쪽)

나눠서 얻는 것은 크게 두 가지예요.

- **고장이 번지지 않아요.** 사진 서버를 떼고 똑같이 스무 장을 보냈더니 사진 서버는 또 꺼졌지만, 상품 목록은 80번 가운데 한 번도 실패하지 않았어요.
- **따로 내보낼 수 있어요.** 한 덩어리일 때는 사진 코드만 바꿔도 서버를 다시 켜느라 목록이 100번 가운데 12번 실패했어요. 나눈 뒤에는 0번이에요.

그런데 고장만 막으려면 나누지 않아도 돼요. 22강처럼 사진 줄이기를 작업자에게 넘겼더니 서버가 하나여도 목록이 한 번도 실패하지 않았어요. 문제가 생겼다고 서버부터 쪼개지 않고, 더 싼 방법이 있는지 먼저 봐요.

### 나누면 어떤 모양이 되나요? (7~8, 15쪽)

```mermaid
flowchart TB
    U["브라우저"] --> N["nginx<br/>주소 하나"]
    N --> S["상품 서버<br/>상품, 주문, 로그인"]
    N --> P["사진 서버"]:::hot
    S --> SD[("상품 DB")]
    P --> PD[("사진 DB")]
```

지킬 약속이 세 가지예요.

1. 데이터베이스는 자기 것만 봐요. 남의 표를 읽으면 그쪽이 칸 이름을 바꾼 날 함께 고장 나요.
2. 서로는 API로만 부탁해요. 다른 프로그램이라 함수를 바로 부를 수 없어요.
3. 따로 내보내요. 늘 함께 내보내야 한다면 아직 나눈 것이 아니에요.

### 화면은 왜 느려지나요? (16~18쪽)

상품 30개와 사진 번호를 함께 보여 주는 화면이에요. 표가 한 데이터베이스에 있을 때는 SQL 한 번으로 끝났어요. 나누면 그 자리에 네트워크 요청이 들어와요.

| 사진 번호를 얻는 방법 | 걸린 시간 |
| --- | --- |
| 나누기 전, SQL 한 번 | 4.1ms |
| 나눈 뒤, 상품마다 묻기(30번) | 110.5ms |
| 나눈 뒤, 번호를 모아 한 번에 묻기 | 8.5ms |

모아서 물으면 크게 줄지만 처음으로 돌아가지는 못해요. 다른 서버에 한 번은 다녀와야 해요.

### 상대 서버가 꺼지면요? (19~20쪽)

나누기만 하면 저절로 튼튼해지지 않아요. 사진 서버가 멈췄을 때 상품 화면은 5초를 기다린 끝에 `500`을 냈어요. 제한 시간을 0.5초로 정하고 오류를 잡았더니 0.5초 만에 사진만 빈 화면이 나왔어요. 사진은 없어도 되지만 결제 금액은 그러면 안 돼요. 무엇이 없어도 되는지는 사람이 정해요.

### 데이터는 왜 어긋나나요? (13, 21~22쪽)

한 데이터베이스에서는 외래 키가 없는 상품의 사진을 막아 주고, 상품을 지우면 사진도 함께 지워 줬어요. 데이터베이스가 둘이면 이 일을 코드로 해요. 트랜잭션도 데이터베이스 하나 안에서만 통해요. 상품은 지웠는데 사진 서버가 꺼져 있었다면 사진만 남아요.

그래서 주문과 재고처럼 함께 저장하거나 함께 취소해야 하는 일은 한 서버에 둬요.

### 장점과 단점 (28쪽)

| | 한 덩어리 | 사진을 뗀 뒤 |
| --- | --- | --- |
| 사진이 몰릴 때 상품 목록 | 80번 가운데 77번 실패 | **0번 실패** |
| 사진 코드만 내보낼 때 상품 목록 | 100번 가운데 12번 실패 | **0번 실패** |
| 사진 번호까지 보여 주는 화면 | **4.1ms** | 8.5ms |
| 상품을 지울 때 사진 | **함께 지워져요** | 남아요. 찾아서 지우는 프로그램이 필요해요 |
| 상품이 있는지, 관리자인지 확인하기 | **표를 한 번 봐요** | 다른 서버에 물어요. 꺼져 있으면 `503`이에요 |
| 켜고 지켜볼 것 | **서버 하나, DB 하나** | 서버 둘, DB 둘, nginx |

굵은 쪽이 나아요. 좋아진 줄은 둘, 나빠진 줄은 넷이에요. 줄 수로 정하지 말고, 우리 서비스에서 지금 급한 줄이 무엇인지 봐요.

### 언제 쓰고 언제 안 쓰나요? (29~30쪽)

| 나눌 까닭이 돼요 | 아직 나누지 않아요 |
| --- | --- |
| 팀이 여럿이라 내보내는 날을 서로 기다려요 | 혼자나 작은 팀이 만들어요 |
| 필요한 컴퓨터가 달라요(사진은 메모리, 모델은 GPU) | 어디가 경계인지 아직 몰라요 |
| 한 기능에만 요청이 몰려요 | 늘 함께 저장해야 하는 일이에요 |
| 꺼지면 안 되는 기능 옆에 위험한 일이 있어요 | 느려서 나누려고 해요. 인덱스와 작업자가 먼저예요 |

한꺼번에 다 나누지 않고 한 단계씩 가요. 한 덩어리로 시작하고, 파일로 나누고, 무거운 일을 작업자로 떼고, 그래도 까닭이 남은 기능만 서버로 떼요. 혼자 만드는 쇼핑몰이라면 셋째 단계면 충분해요.

## 실습

### 1. 복사본 만들기

[시작 파일](./start/)을 받아요. 사진 서버와 재는 도구가 들어 있어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
mkdir -p ~/cafe-msa/apps
cp -r ~/cafe-api ~/cafe-msa/apps/cafe-api
cd ~/cafe-msa/apps/cafe-api
rm -rf .git .github .venv uv.lock Dockerfile .dockerignore compose.yml
unzip -o ~/Downloads/218-fastapi-msa-start.zip -d ~/cafe-msa
cd ~/cafe-msa
uv sync --all-packages
```

### 2. 나누기 전에 재기

메뉴를 26개 더 넣고, 메뉴마다 사진 줄을 두 개씩 넣어요. 연습용이고 8번에서 지워요.

```bash
cd ~/cafe-msa/apps/cafe-api
docker exec -i my-pg psql -U postgres -d shop_demo < more_menus.sql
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
cd ~/cafe-msa/apps/cafe-api
uv run fastapi run
```

```bash
cd ~/cafe-msa/apps/cafe-api
curl -s localhost:8000/board | head -c 170
uv run measure.py http://localhost:8000/board
```

나온 시간을 적어 둬요.

### 3. 사진 서버 켜기

데이터베이스를 만들고 사진 표를 옮겨요. `photo_test`는 테스트용이에요. 22강의 작업자가 줄이고 있던 사진이 있다면 다 끝난 다음에 옮겨요.

```bash
cd ~/cafe-msa
docker exec my-pg createdb -U postgres photo_demo
docker exec my-pg createdb -U postgres photo_test
docker exec -i my-pg psql -U postgres -d photo_demo < apps/photo-api/photos.sql
docker exec -i my-pg psql -U postgres -d photo_test < apps/photo-api/photos.sql
docker exec my-pg pg_dump -U postgres -d shop_demo -t photos --data-only | docker exec -i my-pg psql -q -U postgres -d photo_demo
docker exec my-pg psql -U postgres -d photo_demo -c 'SELECT count(*), max(id) FROM photos'
cp -r apps/cafe-api/files apps/photo-api/files
cd apps/photo-api
cp .env.example .env
```

`.env`의 비밀번호를 내 것으로 고치고 켜요. 셋째 터미널이에요.

```bash
uv run pytest
uv run fastapi run --port 8001
```

`7 passed`가 나오고, `curl 'localhost:8001/photos?menuId=1'`에 사진 번호가 나오면 돼요. 2번에서 넣은 연습용 줄은 번호만 있고 사진 파일이 없어서 `/photos/번호`로 열면 `500`이에요.

### 4. 메뉴마다 묻기, 모아서 묻기

`apps/cafe-api`의 `settings.py`에서 `mail_url` 아래에 한 줄을 넣어요.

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
def ask_photos(menu_ids):
    try:
        res = photo_api.get("/photos", params={"menuId": menu_ids})
        res.raise_for_status()
    except httpx2.HTTPError as error:
        log.warning("사진을 못 받았어요 %r", error)
        return []
    return res.json()
```

### 6. 메뉴를 지우고 남은 사진 찾기

사장님 토큰을 `BOSS`에 담아요. 메뉴를 하나 만들고, 사진을 올리고, 메뉴를 지워요. `31` 자리에는 첫 명령에서 나온 번호를 적어요.

```bash
export BOSS=$(curl -s localhost:8000/token -d "username=boss" -d "password=cafe-pass-1" | uv run python -c "import json, sys; print(json.load(sys.stdin)['access_token'])")
curl localhost:8000/menus -H "Content-Type: application/json" -H "Authorization: Bearer $BOSS" -d '{"name": "딸기 라테", "price": 5500}'
curl -F file=@samples/menu01.jpg localhost:8001/menus/31/photos -H "Authorization: Bearer $BOSS"
curl -i -X DELETE localhost:8000/menus/31 -H "Authorization: Bearer $BOSS"
cd ../photo-api
uv run orphans.py
cd ../cafe-api
```

없는 번호인 `/menus/999/photos`로도 올려 봐요. `404`가 나와요.

### 7. 주소를 하나로 모으고 한쪽씩 꺼 보기

```bash
cd ~/cafe-msa
docker run -d --name msa-nginx -p 8080:80 --add-host host.docker.internal:host-gateway -v "$PWD/nginx.conf:/etc/nginx/conf.d/default.conf:ro" nginx
curl localhost:8080/menus/1
curl 'localhost:8080/photos?menuId=1'
cd apps/cafe-api
uv run knock.py http://localhost:8080 10
```

`knock.py`가 도는 10초 동안 8001번을 껐다 켜요. 메뉴판은 0번 실패해요. 한 번 더 돌리면서 이번에는 8000번을 껐다 켜요. 몇 번 실패했는지 견줘요.

### 8. 옛 사진 코드 지우고 정리하기

새 길이 잘 되니 `cafe-api`에서 사진 코드를 빼요. `done`에는 사진을 뺀 파일이 들어 있어요.

```bash
rm photos.py shrink.py sweep.py upload.html photos.sql photos_status.sql test_photos.py
cp ../../done/*.py ../../done/pyproject.toml ../../done/.env.example .
uv run pytest
```

`59 passed`가 나와요. 끝나면 서버를 모두 끄고 연습용 줄을 지워요. `shop_demo`의 `photos` 표는 지우지 않아요. `~/cafe-api`가 아직 써요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < clean_up.sql
docker rm -f msa-nginx
```

25강은 `~/cafe-api`에서 이어 가요.

### 변형: 주문을 떼었다면

사진 말고 주문을 다른 서버로 떼었다고 해 봐요. `orders.py`를 열고, 주문 하나를 받을 때 `cafe-api`에 물어야 하는 것을 모두 적어요. 가격, 품절, 누구인지, 작업 줄, 주방 알림까지 나와요. 사진과 견줘 어느 쪽이 자르기 좋은 자리인지 한 줄로 써요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `members = ["apps/*"]` | 여러 앱이 `uv.lock` 하나를 함께 쓰기 |
| `uv sync --all-packages` | 모든 앱의 패키지 깔기 |
| `uv run fastapi run --port 8001` | 둘째 앱 켜기 |
| `pg_dump -t photos --data-only` | 표 하나의 줄을 글로 뽑기 |
| `menu_id = ANY(%s)` | 번호 목록 안에 있는 줄 찾기 |
| `httpx2.Client(timeout=0.5)` | 0.5초까지만 기다리기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `address already in use` | 두 앱을 같은 포트로 켰어요 | 사진 서버에 `--port 8001` 적기 |
| `/board`의 `photoIds`가 늘 비어요 | 못 받아서 빈 목록을 줬어요 | 서버 기록의 `WARNING` 줄 보기 |
| 올릴 때 `503` | `cafe-api`가 꺼졌어요 | 8000번 켜기, `CAFE_URL` 확인하기 |
| 올릴 때 `401` | 토큰이 없거나 오래됐어요 | `BOSS`를 다시 채우기 |
| `502 Bad Gateway` | nginx 뒤의 앱이 꺼졌어요 | 8000번과 8001번에 바로 물어보기 |
| `relation "photos" does not exist` | `photo_demo`에 표가 없어요 | `photos.sql` 넣기 |
| `No module named 'httpx2'` 같은 오류 | 앱의 패키지가 덜 깔렸어요 | `~/cafe-msa`에서 `uv sync --all-packages` |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/cafe-api-steps/s218`에 있어요. `demo.py`는 4분쯤 걸려요. 컨테이너가 닿아야 하니 PostgreSQL과 Redis는 `127.0.0.1`을 빼고 켜요. `start` 폴더는 `tools/start.py`가 만들어요.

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

[← 이전: FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
