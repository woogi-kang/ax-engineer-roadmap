# FastAPI 21강 · 사진 한 장 받기

> 상품 목록에 사진을 붙이려고 해요. 파일을 받는 코드는 다섯 줄이면 되지만, 그대로 열어 두면 로그인하지 않은 사람이 보낸 300MB도 끝까지 받고, 파일 이름에 적은 `../` 때문에 폴더 밖에 저장돼요. 크기와 종류를 확인하고, 작게 줄여 새 이름으로 저장하고, 표에는 이름만 적어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/215-fastapi-upload/fastapi-upload-slides.html) · [PDF 받기](https://axroadmap.com/decks/215-fastapi-upload/fastapi-upload-slides.pdf) | [FastAPI 20강 · 느린 조회 찾아 고치기](../214-fastapi-slow-query) | [FastAPI 22강 · 여러 장을 나눠 처리하기](../216-fastapi-bulk-upload) |

<!-- /curriculum:top -->

## 학습 목표

- 파일이 JSON이 아니라 폼에 담겨 오는 모양을 보고 `UploadFile`로 받아요.
- 파일 이름과 종류를 믿지 않고, `Pillow`로 열어 확인한 뒤 새 이름을 지어요.
- `max_body_size`로 바이트를, 화소 수로 펼친 크기를 막아요.
- 사진을 바로 세우고 줄여서 저장하고, 찍은 곳 정보가 빠지는 것을 확인해요.
- 파일은 폴더에, 이름은 표에 두고, 한쪽만 실패했을 때 남는 것을 다뤄요.
- 나쁜 파일을 보내는 테스트를 쓰고, nginx의 1MB 제한을 맞춰요.

## 시작하기 전에

- FastAPI 20강 끝의 `~/shop-api`에서 이어 해요. `uv run pytest`가 `55 passed`인 상태면 돼요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- 터미널을 두 개 써요. Windows는 Git Bash에서 치고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.
- 사진은 `make_photos.py`가 그려 줘요. 내 휴대폰 사진으로 해도 돼요. 아이폰이라면 JPEG로 바꿔서 써요.
- 이 교안의 화면은 코어 네 개짜리 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 사진은 JSON에 안 들어가요 | 3~6 | base64, 폼에 담긴 파일, `UploadFile` |
| 2 · 보낸 사람이 적은 말은 믿지 않아요 | 7~11 | `../` 이름, 종류, 첫 바이트, `Image.open`, 새 이름 |
| 3 · 너무 큰 것은 일찍 막아요 | 12~16 | 300MB와 401, `max_body_size`, 메모리, 화소 수 |
| 4 · 작고 바로 선 사진으로 저장해요 | 17~20 | 방향, 찍은 곳, 줄이기, HEIC |
| 5 · 파일은 폴더에, 표에는 이름 | 21~27 | `photos.sql`, 남는 파일, 순서, 보여 주기, 치우기 |
| 6 · 서비스에 붙이기 전에 | 28~31 | 막는 자리, 테스트, nginx, 더 생각할 것 |
| 정리 | 32~34 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 파일은 폼에 담겨 와요 (3~6쪽)

JSON에는 바이트를 넣을 수 없어요. 글자로 바꾸면(base64) 3분의 1이 커져요. 그래서 `multipart/form-data`라는 모양으로 보내요. 칸마다 이름, 파일 이름, 종류를 적고 내용은 그대로 넣어요. FastAPI에서는 `file: UploadFile`이라고 적으면 이름이 `file`인 칸을 받아요. 1MB가 넘으면 디스크에 두고 조금씩 읽어서 메모리를 거의 안 써요.

### 믿을 것은 내용뿐이에요 (7~11쪽)

파일 이름과 `Content-Type`은 보낸 쪽이 적은 글자예요. 이름을 경로에 붙이면 `../`로 폴더를 벗어나요. 확장자가 `.png`인 글자 파일도 `image/png`라고 적혀 와요. 그래서 `Image.open(file, formats=[…])`으로 열어 보고, 저장할 이름은 `uuid.uuid4().hex`로 새로 지어요.

### 크기는 두 번 봐요 (12~16쪽)

| 무엇을 | 어디서 | 넘으면 |
| --- | --- | --- |
| 요청의 바이트 | `FastAPI(max_body_size=…)` | 413. 받기 전에 막아요 |
| 사진의 화소 수 | `photo.width * photo.height` | 400. 펴기 전에 막아요 |

폼은 끝까지 받아야 풀 수 있어서 로그인 확인보다 받기가 먼저예요. 제한이 없으면 401로 거절할 요청도 300MB를 다 받아요. 17KB짜리 PNG가 1억 4,400만 화소일 수도 있어요.

### 새로 저장하면 세 가지가 풀려요 (17~19쪽)

`ImageOps.exif_transpose`로 바로 세우고, `thumbnail`로 줄이고, `.webp`로 저장해요. 2.2MB가 128KB가 되고, 누운 사진이 서고, 찍은 곳 정보가 빠져요. 저장하기 전에 세워야 해요.

### 표에 먼저, 파일은 나중에 (21~27쪽)

표는 실패하면 스스로 되돌리지만 폴더는 못 되돌려요. 그래서 사진 확인, 표에 적기, 파일 저장 순서로 해요. 상품을 지울 때처럼 그래도 남는 파일은 `sweep.py`가 표와 견줘서 치워요. 보여 줄 때는 파일 이름 대신 번호를 받아요.

## 실습

### 1. 준비하기

파일을 받고 Pillow를 더해요. `conftest.py`는 새것으로 바꿔요. 테스트할 때 사진을 임시 폴더에 두게 한 줄이 늘었어요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/215-fastapi-upload/{make_photos.py,photos.sql,sweep.py,test_photos.py,conftest.py,nginx.conf}"
uv add pillow
uv run make_photos.py
mkdir -p files
```

`samples` 폴더에 `pen.jpg`(누운 사진), `cut.jpg`(반만 남은 사진), `note.png`(글자 파일), `wide.png`(1억 4,400만 화소)가 생겨요. `.gitignore`에 두 줄을 더해요. 올린 사진과 연습용 사진은 레포에 안 올려요.

```
files/
samples/
```

<details>
<summary>슬라이드에서 돌려 본 look.py</summary>

슬라이드 3, 4, 9, 15, 18쪽은 `look.py`라는 파일 하나를 고쳐 가며 `uv run look.py`로 돌렸어요. 안 해도 다음으로 넘어갈 수 있어요. 사진을 연 모습을 보는 18쪽 코드는 이래요.

```python
from PIL import Image, ImageOps

photo = Image.open("samples/pen.jpg")
tags = photo.getexif()
print("저장된 모양", photo.size, "방향", tags[0x0112])
print("찍은 곳", tags.get_ifd(0x8825))

photo = ImageOps.exif_transpose(photo)
photo.thumbnail((1200, 1200))
photo.save("small.webp")
small = Image.open("small.webp")
print("작은 사진", small.size, "남은 정보", dict(small.getexif()))
```

</details>

### 2. 다섯 줄로 받아 보기

`photos.py`를 만들어요.

```python
import shutil

from fastapi import APIRouter, Depends, UploadFile

from auth import get_admin

router = APIRouter(tags=["사진"])


@router.post("/products/{product_id}/photos", dependencies=[Depends(get_admin)])
def upload_photo(product_id: int, file: UploadFile):
    with open(f"files/{file.filename}", "wb") as out:
        shutil.copyfileobj(file.file, out)
    return {"name": file.filename, "type": file.content_type, "size": file.size}
```

`main.py`의 `import orders` 아래에 `import photos`, 마지막 `include_router` 아래에 한 줄을 더하고 `uv run fastapi run`으로 켜요. 코드를 고칠 때마다 껐다 켜요.

```python
app.include_router(photos.router)
```

다른 터미널에서 관리자 토큰을 받아 사진을 올려요. `=` 뒤에 응답의 `access_token` 글자를 붙여요. 토큰은 30분짜리예요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl -F file=@samples/pen.jpg localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
```

이번에는 부숴 봐요. 이름은 꼭 `../hello.txt`로만 해요. 다른 이름을 적으면 내 파일이 정말 바뀌어요.

```bash
curl -F "file=@samples/note.png;filename=../hello.txt" localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
cat hello.txt
rm hello.txt
curl -F file=@samples/note.png localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
```

`files` 폴더 밖에 파일이 생겼고, 글자 파일도 `image/png`라고 적혀 들어왔어요.

### 3. 300MB 막기

300MB짜리 빈 파일을 만들어 토큰 없이 보내요.

```bash
uv run python -c "open('samples/big.bin', 'wb').truncate(300_000_000)"
curl -s -o /dev/null -w "%{http_code}  %{time_total}초  보낸 양 %{size_upload}바이트\n" -F file=@samples/big.bin localhost:8000/products/1/photos
```

`401`인데 300MB를 다 보냈어요. `main.py`에서 `app`을 만드는 줄을 바꾸고 서버를 다시 켜서 같은 명령을 쳐요.

```python
app = FastAPI(
    dependencies=[Depends(open_pool, scope="lifespan")],
    max_body_size=10 * 1024 * 1024,
)
```

이제 `413`이고 보낸 양이 0이에요. 다 봤으면 `rm samples/big.bin`으로 지워요.

### 4. 표 더하기

`photos.sql`을 두 데이터베이스에 넣어요. `shop_test`는 테스트가 써요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < photos.sql
docker exec -i my-pg psql -U postgres -d shop_test < photos.sql
```

`db.py`의 `USER_COLS` 위에 한 줄, `models.py`의 `class UserIn` 위에 클래스 하나를 더해요. 클래스 위아래는 두 줄씩 비워요.

```python
PHOTO_COLS = 'id, product_id AS "productId"'
```

```python
class Photo(BaseModel):
    id: int
    productId: int
```

### 5. 안전하게 받기

`photos.py`를 통째로 바꿔요.

```python
import uuid
from pathlib import Path

import psycopg
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, ImageOps

from auth import get_admin
from db import PHOTO_COLS, get_conn
from models import Photo

router = APIRouter(tags=["사진"])
BOX = Path("files")
BOX.mkdir(exist_ok=True)
KINDS = ["JPEG", "PNG", "WEBP"]
MAX_PIXELS = 50_000_000


def make_small(file):
    try:
        photo = Image.open(file, formats=KINDS)
        if photo.width * photo.height > MAX_PIXELS:
            raise Image.DecompressionBombError
        photo = ImageOps.exif_transpose(photo)
    except Image.DecompressionBombError:
        raise HTTPException(status_code=400, detail="사진은 5천만 화소까지 올릴 수 있어요")
    except (OSError, SyntaxError, ValueError):
        raise HTTPException(status_code=400, detail="JPEG, PNG, WebP 사진만 올릴 수 있어요")
    photo.thumbnail((1200, 1200))
    return photo


@router.post("/products/{product_id}/photos", status_code=201, dependencies=[Depends(get_admin)])
def upload_photo(product_id: int, file: UploadFile, conn=Depends(get_conn, scope="function")) -> Photo:
    photo = make_small(file.file)
    name = f"{uuid.uuid4().hex}.webp"
    sql = f"INSERT INTO photos (product_id, name) VALUES (%s, %s) RETURNING {PHOTO_COLS}"
    try:
        saved = conn.execute(sql, (product_id, name)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    photo.save(BOX / name)
    return saved


@router.get("/products/{product_id}/photos")
def read_photos(product_id: int, conn=Depends(get_conn, scope="function")) -> list[Photo]:
    sql = f"SELECT {PHOTO_COLS} FROM photos WHERE product_id = %s ORDER BY id"
    return conn.execute(sql, (product_id,)).fetchall()


@router.get("/photos/{photo_id}")
def show_photo(photo_id: int, conn=Depends(get_conn, scope="function")):
    row = conn.execute("SELECT name FROM photos WHERE id = %s", (photo_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{photo_id}번 사진은 없어요")
    return FileResponse(BOX / row["name"])
```

2번에서 올린 연습용 파일을 지우고 서버를 다시 켜요. 나쁜 것부터 보내고, 마지막에 진짜 사진을 보내요.

```bash
rm files/pen.jpg files/note.png
curl -F file=@samples/note.png localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
curl -F file=@samples/cut.jpg localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
curl -F file=@samples/wide.png localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
curl -F file=@samples/pen.jpg localhost:8000/products/999/photos -H "Authorization: Bearer $BOSS"
ls files
curl -F file=@samples/pen.jpg localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
curl localhost:8000/products/1/photos
ls -l files
```

앞의 넷은 `400`이나 `404`의 까닭을 알려 주고 폴더는 비어 있어요. 마지막 답의 `id`를 브라우저 주소에 넣어 `http://localhost:8000/photos/1`처럼 열면 바로 선 사진이 보여요. `photo.save` 줄을 `sql` 위로 옮기고 999번에 다시 올려 보면 파일만 남는 것도 볼 수 있어요. 본 다음 되돌려요.

### 6. 남은 파일 치우기

새 상품을 만들어 사진을 올리고, 상품을 지워요. `5`는 새 상품의 번호로 바꿔요.

```bash
curl -X POST localhost:8000/products -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"name": "딸기 볼펜", "price": 6000}'
curl -F file=@samples/pen.jpg localhost:8000/products/5/photos -H "Authorization: Bearer $BOSS"
curl -X DELETE localhost:8000/products/5 -H "Authorization: Bearer $BOSS"
ls files
uv run sweep.py 0
ls files
```

상품을 지워도 파일은 남고, `sweep.py`가 표에 없는 것만 지워요. 이 파일은 꼭 서버가 쓰는 폴더와 데이터베이스에서 돌려요.

### 7. 테스트 돌리기

```bash
uv run pytest
```

`64 passed`면 돼요. `test_photos.py`의 테스트 아홉 개가 늘었어요.

### 8. nginx를 앞에 두기

받은 `nginx.conf`에서 `client_max_body_size` 줄 앞에 `#`을 붙이고 nginx를 켜요. 서버는 그대로 켜 둬요.

```bash
docker run -d --name photo-nginx -p 8080:80 --add-host=host.docker.internal:host-gateway -v ./nginx.conf:/etc/nginx/conf.d/default.conf:ro nginx
curl -F file=@samples/pen.jpg localhost:8080/products/1/photos -H "Authorization: Bearer $BOSS"
```

답은 `413`이고 끝에 nginx라고 적혀 있어요. 앱의 기록에는 아무것도 없어요. `#`을 지우고 다시 켜면 올라가요.

```bash
docker restart photo-nginx
curl -F file=@samples/pen.jpg localhost:8080/products/1/photos -H "Authorization: Bearer $BOSS"
docker rm -f photo-nginx
```

### 변형: 사진 지우기

`DELETE /photos/{photo_id}`를 만들어 관리자만 사진을 지우게 해요. 표의 줄과 파일 가운데 무엇을 먼저 지울지 정하고, 없는 번호에는 `404`로 답해요. 테스트도 하나 더해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `file: UploadFile` | 폼에서 이름이 `file`인 칸 받기 |
| `curl -F file=@사진.jpg 주소` | 파일 하나를 폼에 담아 보내기 |
| `FastAPI(max_body_size=10 * 1024 * 1024)` | 10MB가 넘는 요청을 413으로 막기 |
| `Image.open(file, formats=["JPEG", "PNG", "WEBP"])` | 정한 종류로만 열어 보기 |
| `ImageOps.exif_transpose(photo)` | 적힌 방향대로 바로 세우기 |
| `photo.thumbnail((1200, 1200))` | 비율을 지켜 긴 쪽을 1200으로 줄이기 |
| `FileResponse(경로)` | 파일을 답으로 보내기 |
| `client_max_body_size 10m;` | nginx가 받을 크기 정하기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `relation "photos" does not exist` | `photos.sql`을 안 넣었어요 | `shop_demo`와 `shop_test` 두 곳에 넣기 |
| `422`와 `Field required` | 폼의 이름이 `file`이 아니에요 | `-F file=@samples/pen.jpg` |
| `422`와 `Expected UploadFile` | `@`를 빼먹어서 파일이 아니라 글자로 갔어요 | `file=` 뒤에 `@` 붙이기 |
| `413`인데 앱 기록이 없어요 | nginx가 막았어요 | `client_max_body_size` 맞추기 |
| `cannot drop table products` | `shop.sql`을 다시 넣는데 `photos`가 `products`를 가리켜요. 이때 주문과 회원은 이미 지워졌고 상품은 두 벌이에요 | `DROP TABLE photos;` 뒤에 `shop.sql`, `photos.sql`을 다시 넣고 `boss`도 다시 만들기 |
| `/photos/1`이 `500`이에요 | 표에는 있는데 `files`에 파일이 없어요 | 서버를 켠 폴더와 `files` 확인하기 |
| 아이폰 사진이 `400`이에요 | HEIC 형식이에요 | JPEG로 바꿔 보내기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s215`에 있어요. `demo.py`는 같은 폴더의 `s214`에서 시작해요. 1분쯤 걸려요. 시스템 파이썬에 Pillow가 있어야 해요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55414:5432 -d postgres:18
docker run --name lab-rd -p 127.0.0.1:56414:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8065 NGINX_PORT=8165 PG_PORT=55414 REDIS_PORT=56414 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-upload-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, psycopg 3.3.10, PostgreSQL 18.7. 2026년 12월 30일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 8000, 5432, 6379, 8080과 `/Users/haneul`로 바꿔 적었어요.
- `max_body_size`는 주소마다 따로 적을 수도 있어요. 안쪽에 적은 것이 이겨요. 설치된 FastAPI 코드에서 확인했어요.
- 깨진 사진 6,000개를 만들어 넣어 `OSError`, `SyntaxError`, `ValueError`, `DecompressionBombError` 네 가지만 나오는 것을 봤어요. JPEG, PNG, WebP를 무작위로 바꾸고 자른 것이라 모든 경우는 아니에요.
- `HTTPException`을 파일 맨 위에 하나 만들어 두고 거듭 `raise`하면, 오류에 붙는 과정(traceback)이 계속 이어져서 그때의 변수까지 메모리에 남아요. 그래서 이 강의는 막을 때마다 새로 만들어요. 13강 `auth.py`의 `LOGIN_AGAIN`에는 이 문제가 남아 있어요.
- 새 WebP에는 색 프로필도 빠져요. 넓은 색으로 찍은 휴대폰 사진은 색이 조금 달라질 수 있어요.
- 연습용 사진은 그림이라 실제 사진과 줄어드는 비율이 달라요. 아이폰이 올릴 때 JPEG로 바꿔 주는지는 확인하지 못했어요.
- 근거: 실행 결과와 설치된 FastAPI, Starlette, Pillow의 코드, FastAPI 문서의 [요청에서 파일 받기](https://fastapi.tiangolo.com/tutorial/request-files/)와 [요청 크기 제한](https://fastapi.tiangolo.com/advanced/request-body-limits/)을 2026년 12월 30일에 봤어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 20강 · 느린 조회 찾아 고치기](../214-fastapi-slow-query) · [커리큘럼](../README.md) · [다음: FastAPI 22강 · 여러 장을 나눠 처리하기 →](../216-fastapi-bulk-upload)

<!-- /curriculum:nav -->
