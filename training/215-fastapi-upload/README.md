# FastAPI 21강 · 사진 한 장 받기

> 휴대폰으로 찍은 상품 사진을 받아 고객에게 보여 주는 기능을 만들어요. 먼저 `UploadFile`로 받는 다섯 줄짜리 코드를 만들고, 너무 큰 파일과 이름을 바꾼 파일을 일부러 보내서 무엇이 잘못되는지 확인해요. 그다음 크기와 종류를 확인하고, 방향을 바로잡아 작게 줄인 사진은 폴더에, 파일 이름은 테이블에 저장해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/215-fastapi-upload/fastapi-upload-slides.html) · [PDF 받기](https://axroadmap.com/decks/215-fastapi-upload/fastapi-upload-slides.pdf) | [FastAPI 20강 · 느린 조회 찾아 고치기](../214-fastapi-slow-query) | [FastAPI 22강 · 여러 장을 나눠 처리하기](../216-fastapi-bulk-upload) |

<!-- /curriculum:top -->

## 학습 목표

- `multipart/form-data` 요청의 형식을 확인하고, `UploadFile`로 파일을 받아요.
- 요청에 적힌 파일 이름과 종류를 그대로 믿지 않고, Pillow로 열어 확인한 뒤 새 이름으로 저장해요.
- `max_body_size`로 요청 크기를 제한하고, 압축을 풀기 전에 화소 수를 확인해요.
- 사진의 방향을 바로잡고 줄여서 저장하고, 촬영 위치가 빠졌는지 확인해요.
- 파일과 파일 이름을 폴더와 테이블에 나눠 저장하고, 한쪽만 실패했을 때 남는 파일을 처리해요.
- 잘못된 파일을 보내는 테스트를 작성하고, nginx의 1MB 제한을 앱에 맞춰 늘려요.

## 시작하기 전에

- FastAPI 20강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행했을 때 `55 passed`가 나오면 준비가 끝난 거예요. `my-pg`와 `my-redis` 컨테이너가 필요해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- 터미널을 두 개 써요. Windows에서는 Git Bash를 쓰고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 실행해요.
- 연습용 사진은 `make_photos.py`를 실행하면 만들어져요. 내 휴대폰 사진을 써도 되지만, 아이폰 사진은 JPEG로 바꿔야 해요.
- 이 강의의 화면은 코어가 네 개인 Linux에서 실행한 결과이고, Mac과 Windows에서는 실행해 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 폼으로 사진 받기 | 3~6 | JSON과 base64, `multipart/form-data`, `UploadFile` |
| 2 · 파일 이름과 종류 확인하기 | 7~11 | `../`가 든 이름, `Content-Type`, 첫 바이트, `Image.open`, 새 이름 |
| 3 · 파일 크기와 화소 수 제한하기 | 12~16 | 300MB와 401, `max_body_size`, 메모리, 화소 수 |
| 4 · 방향을 바로잡고 줄여서 저장하기 | 17~20 | EXIF 방향, 촬영 위치, `thumbnail`, HEIC |
| 5 · 파일은 폴더에, 이름은 테이블에 | 21~27 | `photos.sql`, 남는 파일, 저장 순서, 사진 주소, `sweep.py` |
| 6 · 배포 전에 확인하기 | 28~31 | 거절하는 단계, 테스트, nginx, 더 정해야 하는 것 |
| 정리 | 32~34 | 오류 해결 표, 한 장 요약 |

## 핵심 개념

### 실무 상황 (6~7, 12쪽)

상품 담당자가 휴대폰으로 찍은 사진을 관리자 화면에서 바로 등록하고 싶다고 했어요. 파일을 받아 `files` 폴더에 저장하는 함수는 다섯 줄로 끝났고, 2.2MB짜리 볼펜 사진도 잘 저장됐어요.

배포하기 전에 문제가 될 만한 요청을 일부러 보내 봤어요. 파일 이름을 `../hello.txt`로 적었더니 `files` 폴더 밖에 저장됐어요. 이름이 `../main.py`였다면 서버 코드를 덮어썼을 거예요. 로그인하지 않고 300MB 파일을 보냈을 때는 `401`로 거절됐지만, 서버가 300MB를 모두 받은 뒤였어요.

### 배우는 내용

파일 업로드는 클라이언트가 보낸 파일을 서버가 받아 저장하는 기능이에요. 이 강의에서는 사진 한 장을 받아 요청 크기, 파일 종류, 화소 수를 차례로 확인해요. 화소(픽셀)는 사진을 이루는 점이에요. 확인을 통과한 사진은 방향을 바로잡고 작게 줄여서 새 이름으로 저장해요. 파일은 폴더에, 파일 이름과 상품 번호는 PostgreSQL 테이블에 저장해요.

### 필요한 이유 (8, 12~19쪽)

받은 파일을 그대로 저장할 때와 확인하고 줄여서 저장할 때를 비교했어요. 숫자는 이 강의의 코드로 잰 값이에요.

| 보낸 파일 | 확인하지 않을 때 | 확인하고 줄일 때 |
| --- | --- | --- |
| 로그인하지 않고 보낸 300MB 파일 | 300MB를 모두 받고 `401` | 본문을 받지 않고 `413` |
| 확장자만 `.png`인 텍스트 파일 | 저장돼요 | `400` |
| 1억 4,400만 화소인 17KB PNG | 저장돼요. 색까지 풀면 432MB예요 | `400` |
| 휴대폰으로 찍은 2.2MB 사진 | 2.2MB 그대로 저장되고, 촬영 위치도 남아요 | 128KB로 저장되고, 촬영 위치가 빠져요 |

### 폼으로 파일 받기 (3~6쪽)

사진 파일의 내용은 바이트라서 JSON에 바로 넣을 수 없어요. base64를 쓰면 바이트를 문자열로 바꿔 보낼 수 있지만, 크기가 3분의 1 늘고 서버가 JSON 전체를 메모리에 올려야 해요. 그래서 파일을 보낼 때는 본문을 여러 필드로 나누는 `multipart/form-data` 형식을 써요. 파일을 넣는 필드에는 필드 이름, 파일 이름, 종류를 적고, 파일의 바이트를 바꾸지 않고 넣어요.

FastAPI 함수의 매개변수를 `file: UploadFile`로 적으면 폼에서 이름이 `file`인 필드를 받아요. `UploadFile`은 1MB가 넘는 내용을 메모리 대신 임시 파일에 두고 조금씩 읽어요. 300MB를 받으면서 서버 메모리를 재 보니 `file: bytes`로 받으면 155MB에서 397MB로 늘었고, `UploadFile`로 받으면 155MB 그대로였어요.

### 이름과 종류를 다시 정하기 (7~11쪽)

파일 이름과 `Content-Type`은 요청을 보내는 쪽에서 적은 문자열이에요. 이름을 저장할 경로에 그대로 붙이면 `../`로 폴더를 벗어날 수 있어요. 종류는 브라우저나 `curl`이 확장자만 보고 정할 때가 많아서, 텍스트를 저장한 `note.png`도 `image/png`로 표시돼요.

그래서 파이썬 이미지 라이브러리인 Pillow의 `Image.open(file, formats=[…])`으로 파일을 열어 JPEG, PNG, WebP인지 확인해요. `Image.open`은 파일의 앞부분만 읽기 때문에 중간에 잘린 사진은 거르지 못해요. 잘린 사진은 그다음에 실행하는 `exif_transpose`가 사진을 끝까지 읽을 때 오류가 나요. 확인을 마친 사진은 `uuid.uuid4().hex`로 만든 새 이름으로 저장해요.

### 바이트와 화소 수를 따로 제한하기 (12~16쪽)

폼은 본문을 끝까지 받아야 읽을 수 있고, `Depends`로 넣은 로그인 확인은 그다음에 실행돼요. 로그인 확인만으로는 큰 요청을 막지 못하니, `FastAPI(max_body_size=…)`를 설정해서 10MB가 넘는 본문은 받기 전에 `413`으로 거절해요.

본문 크기만 제한하면 연습용 `wide.png` 같은 파일은 통과해요. 한 가지 색으로 채운 이 사진은 1억 4,400만 화소인데도 파일이 17KB예요. 압축을 풀지 않아도 `Image.open`으로 가로와 세로를 알 수 있으니, 두 값을 곱해서 5천만 화소가 넘으면 `400`으로 거절해요.

### 방향을 바로잡고 줄이기 (17~20쪽)

휴대폰은 세워서 찍은 사진도 옆으로 눕혀 저장하고, 돌릴 방향과 촬영 위치를 EXIF라는 정보로 함께 저장해요. `ImageOps.exif_transpose`로 사진을 실제로 돌리고, `thumbnail`로 긴 쪽을 1200화소에 맞춘 다음 `.webp`로 저장해요. 새 파일에는 EXIF가 없어서 촬영 위치가 남지 않아요. 방향 번호도 함께 빠지기 때문에, 사진은 저장하기 전에 돌려야 해요.

### 테이블에 먼저 저장하기 (21~27쪽)

테이블에 저장한 행은 트랜잭션으로 되돌릴 수 있지만, 폴더에 저장한 파일은 자동으로 지워지지 않아요. 파일을 먼저 저장하는 코드에서 없는 999번 상품에 사진을 올렸더니 테이블에는 행이 없고 파일만 남았어요. 그래서 사진을 확인한 다음 테이블에 이름을 저장하고, 파일은 마지막에 저장하도록 순서를 바꿨어요. 이제 999번 상품에 올리면 `404`로 끝나고 새 파일이 생기지 않아요. 파일을 저장하다 실패하면 트랜잭션이 테이블의 행도 되돌려요.

상품을 삭제하면 테이블의 사진 행은 함께 삭제되지만 파일은 폴더에 남아요. 남은 파일은 `sweep.py`를 실행해서 지워요. 폴더와 테이블을 비교해 테이블에 없는 파일만 지우는 프로그램이에요. 사진을 보여 주는 주소는 `/photos/4`처럼 번호만 받고, 파일 이름은 테이블에서 조회해요.

### 장단점 (21, 27, 31쪽)

| 저장하는 곳 | 장점 | 단점 |
| --- | --- | --- |
| 서버의 폴더와 테이블 | 따로 쓰는 서비스가 없고, 테이블에는 이름만 저장해서 데이터베이스가 커지지 않아요 | 서버가 두 대면 폴더를 함께 쓰지 못해요. 테이블에 없는 파일을 정리하는 프로그램도 필요해요 |
| PostgreSQL 테이블 | 사진과 상품 정보를 한 트랜잭션으로 저장해서 파일만 남는 일이 없어요 | 사진이 만 장이면 테이블이 몇 GB가 되고, 백업과 복사가 느려져요 |
| S3 같은 저장소와 테이블 | 서버가 여러 대여도 같은 파일을 읽어요 | 저장소를 따로 설정해야 하고, 테이블에 없는 파일도 정리해야 해요 |

### 선택 기준 (31쪽)

- 서버가 한 대이고 상품 사진처럼 공개하는 파일이라면 이 강의처럼 폴더에 저장해요.
- 서버를 두 대 이상 실행할 계획이라면 S3 같은 저장소를 써요. S3에 파일을 저장하는 방법은 AWS와 GCP 과목 7강에서 배워요.
- 신분증이나 진단서처럼 공개하면 안 되는 파일은 어디에 저장하든 요청마다 권한을 확인해요.
- PDF 같은 문서를 받을 때도 크기, 종류, 저장할 이름을 같은 순서로 확인해요. 여러 장을 한꺼번에 받는 방법은 22강에서 다뤄요.

## 실습

### 1. 준비하기

강의에서 쓰는 파일을 내려받고 Pillow를 추가해요. 쓰던 `conftest.py`는 새 파일로 덮어써요. 새 파일은 테스트할 때 사진을 임시 폴더에 저장해요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/215-fastapi-upload/{make_photos.py,photos.sql,sweep.py,test_photos.py,conftest.py,nginx.conf}"
uv add pillow
uv run make_photos.py
mkdir -p files
```

`samples` 폴더에 옆으로 누운 볼펜 사진 `pen.jpg`, 절반만 있는 `cut.jpg`, 텍스트 파일 `note.png`, 1억 4,400만 화소인 `wide.png`가 생겨요. 업로드한 사진과 연습용 사진이 레포에 올라가지 않도록 `.gitignore`에 `files/`와 `samples/`를 한 줄씩 추가해요.

<details>
<summary>슬라이드에서 실행한 look.py</summary>

슬라이드 3, 4, 5, 9, 15, 18쪽의 출력은 `look.py`의 내용을 바꿔 가며 `uv run look.py`를 실행한 결과예요. 실습에는 필요하지 않아요. 아래는 사진의 EXIF를 출력하는 18쪽 코드예요.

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

### 2. UploadFile로 사진 받기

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

`main.py`에서 `import orders` 아래에 `import photos`를 추가하고, 마지막 `include_router` 아래에 `app.include_router(photos.router)`를 추가해요. 그다음 `uv run fastapi run`으로 서버를 실행해요. `run`은 코드를 고쳐도 자동으로 다시 시작하지 않으니, 고칠 때마다 `Ctrl+C`로 종료하고 다시 실행해요.

다른 터미널에서 관리자로 로그인하고 사진을 올려요. 첫 응답의 `access_token` 값을 `복사한_토큰` 자리에 붙여 넣어요. 토큰은 30분 동안 쓸 수 있고, 만료되면 다시 로그인해요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl -F file=@samples/pen.jpg localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
```

이번에는 파일 이름을 `../hello.txt`로 바꿔 보내고, 이어서 텍스트 파일 `note.png`도 올려요. 바꿔 보낼 이름은 꼭 `../hello.txt`로만 적으세요. 다른 이름을 적으면 내 파일을 덮어쓸 수 있어요.

```bash
curl -F "file=@samples/note.png;filename=../hello.txt" localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
cat hello.txt && rm hello.txt
curl -F file=@samples/note.png localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
```

`hello.txt`가 `files` 폴더 밖에 저장됐어요. `note.png`는 텍스트 파일인데도 종류가 `image/png`로 표시되고 그대로 저장됐어요.

### 3. 300MB 막기

300MB짜리 빈 파일을 만들고, 토큰 없이 보내요.

```bash
uv run python -c "open('samples/big.bin', 'wb').truncate(300_000_000)"
curl -s -o /dev/null -w "%{http_code}  %{time_total}초  보낸 양 %{size_upload}바이트\n" -F file=@samples/big.bin localhost:8000/products/1/photos
```

응답은 `401`인데 보낸 양은 300MB로 나와요. `main.py`에서 `app`을 만드는 줄을 아래처럼 바꾸고, 서버를 다시 실행한 다음 같은 `curl` 명령을 한 번 더 보내요.

```python
app = FastAPI(
    dependencies=[Depends(open_pool, scope="lifespan")],
    max_body_size=10 * 1024 * 1024,
)
```

이번에는 `413`이 나오고 보낸 양이 0바이트예요. 확인했으면 `rm samples/big.bin`으로 파일을 지워요.

### 4. 테이블 추가하기

`photos.sql`을 두 데이터베이스에서 실행해요. `shop_test`는 테스트에서 쓰는 데이터베이스예요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < photos.sql
docker exec -i my-pg psql -U postgres -d shop_test < photos.sql
```

`db.py`의 `USER_COLS` 위에 `PHOTO_COLS = 'id, product_id AS "productId"'` 한 줄을 추가해요. `models.py`에는 `class UserIn` 위에 아래 클래스를 추가하고, 위아래를 두 줄씩 비워요.

```python
class Photo(BaseModel):
    id: int
    productId: int
```

### 5. 사진을 확인하고 저장하기

`photos.py`의 내용을 모두 아래 코드로 바꿔요.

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

실습 2에서 올린 파일을 지우고 서버를 다시 실행해요. 텍스트 파일, 잘린 사진, 화소가 너무 많은 사진을 차례로 보내고, 없는 999번 상품에도 올려 봐요. 정상 사진은 마지막에 보내요.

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

처음 네 번은 거절된 이유가 나오고, `ls files`를 실행하면 폴더가 비어 있어요. 마지막에 보낸 정상 사진만 저장돼요. 응답에 나온 `id`를 넣어 브라우저에서 `http://localhost:8000/photos/1` 같은 주소를 열면 방향을 바로잡은 사진이 보여요. 저장 순서가 바뀌면 파일만 남는 것도 확인해 봐요. `photo.save` 줄을 `sql = …` 위로 옮기고 서버를 다시 실행한 뒤 999번 상품에 올리면 `files`에 파일이 하나 늘어요. 확인했으면 줄을 원래 자리로 옮기고 서버를 다시 실행해요.

### 6. 남은 파일 지우기

새 상품에 사진을 올린 다음 그 상품을 삭제해요. 주소의 `5`는 첫 응답에 나온 상품 번호로 바꿔요.

```bash
curl -X POST localhost:8000/products -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"name": "딸기 볼펜", "price": 6000}'
curl -F file=@samples/pen.jpg localhost:8000/products/5/photos -H "Authorization: Bearer $BOSS"
curl -X DELETE localhost:8000/products/5 -H "Authorization: Bearer $BOSS"
ls files
uv run sweep.py 0
ls files
```

상품을 삭제한 뒤에도 남아 있던 파일이 `sweep.py`를 실행하면 지워져요. `sweep.py`는 꼭 서버와 같은 폴더, 같은 데이터베이스를 쓰는 환경에서 실행하세요. 다른 데이터베이스와 비교하면 정상 사진까지 지울 수 있어요.

### 7. 테스트 실행하기

```bash
uv run pytest
```

`64 passed`가 나오면 돼요. 20강의 55개에 `test_photos.py`의 테스트 9개가 더해진 수예요.

### 8. nginx를 거쳐 올리기

내려받은 `nginx.conf`에서 `client_max_body_size` 줄 앞에 `#`을 붙여 주석으로 만들고 nginx를 실행해요. FastAPI 서버는 계속 실행해 둬요.

```bash
docker run -d --name photo-nginx -p 8080:80 --add-host=host.docker.internal:host-gateway -v ./nginx.conf:/etc/nginx/conf.d/default.conf:ro nginx
curl -F file=@samples/pen.jpg localhost:8080/products/1/photos -H "Authorization: Bearer $BOSS"
```

`413`이 나오고 응답 끝에 nginx의 버전이 적혀 있어요. nginx가 거절해서 FastAPI 서버의 로그에는 이 요청이 없어요. `#`을 지우고 nginx를 다시 시작하면 사진이 저장돼요.

```bash
docker restart photo-nginx
curl -F file=@samples/pen.jpg localhost:8080/products/1/photos -H "Authorization: Bearer $BOSS"
docker rm -f photo-nginx
```

### 변형: 사진 삭제하기

관리자만 쓸 수 있는 `DELETE /photos/{photo_id}`를 만들어요. 테이블의 행과 파일 가운데 무엇을 먼저 지울지 정하고, 없는 번호에는 `404`로 응답해요. 삭제한 뒤 행과 파일이 모두 없어졌는지 확인하는 테스트도 추가해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `file: UploadFile` | 폼에서 이름이 `file`인 필드 받기 |
| `curl -F file=@사진.jpg 주소` | 파일 하나를 폼으로 보내기 |
| `FastAPI(max_body_size=10 * 1024 * 1024)` | 본문이 10MB를 넘는 요청을 `413`으로 거절하기 |
| `Image.open(file, formats=["JPEG", "PNG", "WEBP"])` | 허용한 형식의 사진만 열기 |
| `ImageOps.exif_transpose(photo)` | EXIF에 적힌 방향대로 사진 돌리기 |
| `photo.thumbnail((1200, 1200))` | 비율을 지키면서 긴 쪽을 1200화소로 줄이기 |
| `FileResponse(경로)` | 파일로 응답하기 |
| `client_max_body_size 10m;` | nginx에서 받을 본문 크기 정하기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `relation "photos" does not exist` | `photos.sql`을 실행하지 않았어요 | `shop_demo`와 `shop_test`에 각각 실행하기 |
| `422`와 `Field required` | 폼의 필드 이름이 `file`이 아니에요 | `-F file=@samples/pen.jpg`로 보내기 |
| `422`와 `Expected UploadFile` | `@`가 없어서 파일 대신 문자열로 보냈어요 | `file=` 뒤에 `@` 추가하기 |
| `413`인데 앱 로그에 기록이 없어요 | nginx에서 거절했어요 | `client_max_body_size` 늘리기 |
| `cannot drop table products` | `shop.sql`을 다시 실행했는데 `photos`가 `products`를 가리켜서 삭제하지 못했어요. 이때 주문과 회원은 이미 지워졌고, 상품은 두 번씩 들어가 있어요 | `DROP TABLE photos;`를 실행한 뒤 `shop.sql`, `photos.sql`을 차례로 다시 실행하고 `boss`도 다시 만들기 |
| `/photos/1`이 `500`이에요 | 테이블에는 있는데 `files`에 파일이 없어요 | 서버를 실행한 폴더에 `files`가 있는지 확인하기 |
| 아이폰 사진이 `400`이에요 | HEIC 형식이에요 | JPEG로 바꿔서 보내기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s215`에 있어요. `demo.py`는 같은 폴더의 `s214`에서 시작하고 1분쯤 걸려요. 시스템 파이썬에 Pillow가 설치돼 있어야 해요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55414:5432 -d postgres:18
docker run --name lab-rd -p 127.0.0.1:56414:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8065 NGINX_PORT=8165 PG_PORT=55414 REDIS_PORT=56414 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py && node ../tools/build_player.js slides fastapi-upload-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, psycopg 3.3.10, PostgreSQL 18.7. 2026년 12월 30일에 코어가 네 개인 Linux에서 실행했어요. 화면의 포트는 8000, 5432, 6379, 8080으로, 경로는 `/Users/haneul`로 바꿔 적었어요.
- `max_body_size`는 주소마다 따로 정할 수도 있어요. 둘 다 정하면 경로 함수에 적은 값을 써요. 설치된 FastAPI 코드에서 확인했어요. 깨진 사진 6,000개를 만들어 `make_small`에 넣었을 때 나온 오류는 `OSError`, `SyntaxError`, `ValueError`, `DecompressionBombError` 네 가지였어요. JPEG, PNG, WebP 파일의 바이트를 무작위로 바꾸고 자른 것이라 모든 경우를 확인한 것은 아니에요.
- `HTTPException` 객체를 파일 맨 위에 하나 만들어 두고 여러 번 `raise`하면, 오류에 붙는 호출 기록(traceback)이 계속 이어져서 그때의 변수까지 메모리에 남아요. 그래서 이 강의에서는 거절할 때마다 새로 만들어요. 13강 `auth.py`의 `LOGIN_AGAIN`에는 이 문제가 남아 있어요.
- 새로 저장한 WebP에는 색 프로필도 빠져서, 색 영역이 넓은 휴대폰 사진은 색이 조금 다르게 보일 수 있어요. 연습용 사진은 프로그램으로 그린 그림이라 실제 사진과 줄어드는 비율이 달라요. 아이폰에서 올릴 때 JPEG로 바꿔 주는지는 확인하지 못했어요.
- 근거: 실행 결과와 설치된 FastAPI, Starlette, Pillow의 코드, FastAPI 문서의 [요청에서 파일 받기](https://fastapi.tiangolo.com/tutorial/request-files/)와 [요청 크기 제한](https://fastapi.tiangolo.com/advanced/request-body-limits/)을 2026년 12월 30일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 20강 · 느린 조회 찾아 고치기](../214-fastapi-slow-query) · [커리큘럼](../README.md) · [다음: FastAPI 22강 · 여러 장을 나눠 처리하기 →](../216-fastapi-bulk-upload)

<!-- /curriculum:nav -->
