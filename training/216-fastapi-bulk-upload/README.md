# FastAPI 22강 · 여러 장을 나눠 처리하기

> 21강의 코드로 사진 스무 장을 한 요청에 보내면 응답까지 5.7초가 걸리고, 잘못된 파일이 하나만 있어도 한 장도 저장되지 않아요. 사진을 한 장씩 따로 보내고 크기 줄이기는 18강의 작업자에게 맡겨서, 기다리는 시간을 0.3초로 줄여요. 작업자를 네 개로 늘린 다음에는 같은 사진을 두 번 처리하는 문제도 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/216-fastapi-bulk-upload/fastapi-bulk-upload-slides.html) · [PDF 받기](https://axroadmap.com/decks/216-fastapi-bulk-upload/fastapi-bulk-upload-slides.pdf) | [FastAPI 21강 · 사진 한 장 받기](../215-fastapi-upload) | [FastAPI 23강 · 테스트부터 배포까지 자동으로](../217-fastapi-ci) |

<!-- /curriculum:top -->

## 학습 목표

- `list[UploadFile]`로 여러 파일을 받고, 한 요청에 묶는 방법과 한 장씩 보내는 방법을 비교해요.
- 브라우저, 서버, 작업자 가운데 어디에서 시간이 오래 걸리는지 재요.
- 브라우저에서 동시에 네 장까지만 보내고, 실패한 사진만 다시 보내요.
- 사진 크기 줄이기를 작업 큐에 넣고, 접수한 사진의 상태를 화면에 보여 줘요.
- 작업자를 여러 개 실행하고, 같은 작업이 두 번 실행돼도 결과가 같게 만들어요.

## 시작하기 전에

- FastAPI 21강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행했을 때 `64 passed`가 나오면 준비가 끝난 거예요.
- `my-pg`와 `my-redis` 컨테이너가 필요해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- 터미널을 네 개까지 쓰고, 모두 `~/shop-api` 폴더에서 열어요. Windows에서는 Git Bash를 쓰고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 실행해요.
- 이 강의의 시간은 코어가 네 개인 Linux에서 잰 값이라 내 컴퓨터에서는 다르게 나와요. Mac과 Windows에서는 실행해 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 한 요청에 여러 장 보내기 | 3~7 | `list[UploadFile]`, 413 오류, 파일 하나 때문에 모두 실패하는 문제, 파일마다 결과 받기, 두 방법 비교 |
| 2 · 시간이 오래 걸리는 부분 찾기 | 8~10 | 크기를 줄이는 시간, 시간을 줄일 수 있는 세 곳, 스레드로 나누기 |
| 3 · 브라우저에서 네 장씩 보내기 | 11~15 | `Promise.all`, 동시에 1·4·20장을 보낼 때의 시간과 메모리, 화면, 다시 보내기 |
| 4 · 크기 줄이기를 작업자에게 맡기기 | 16~20 | `202`, `status` 열, `inbox` 폴더, `shrink.py` |
| 5 · 작업자 여러 개 실행하기 | 21~24 | 작업자 1·2·4개의 시간, 두 번 처리하는 문제, 작업자마다 처리 중 목록 |
| 6 · 다른 기능에 적용하기 | 25~29 | 네 방법의 시간과 메모리, RAG 문서, 저장소로 바로 올리기, 상한, 테스트 |
| 정리 | 30~32 | 오류 해결 표, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3~5쪽)

관리자가 신상품 사진 열 장을 골라 한꺼번에 올렸는데, 확장자만 `.png`인 텍스트 파일이 하나 섞여 있었어요. 3.1초를 기다려서 받은 응답은 "JPEG, PNG, WebP 사진만 올릴 수 있어요" 한 줄이었어요. 정상인 사진 열 장까지 저장되지 않았고, 열한 개 가운데 어느 파일이 잘못됐는지도 알 수 없었어요.

정상인 사진만 올릴 때도 오래 기다려야 했어요. 스무 장을 보냈더니 서버가 한 장씩 차례로 크기를 줄이느라 5.7초가 지나서야 응답했고, 그동안 화면에는 아무 변화가 없었어요.

### 배우는 내용 (7, 9쪽)

사진을 한 장씩 따로 보내고, 일을 브라우저와 쇼핑몰 서버와 작업자가 나눠 맡게 해요. 브라우저는 동시에 네 장까지 보내고, 쇼핑몰 서버는 사진이 맞는지 확인하고 원본만 저장한 뒤 바로 응답해요. 크기를 줄이는 일은 18강에서 만든 작업자가 해요. 작업자는 서버와 따로 실행하는 프로그램이고, 대기 큐에서 작업을 하나씩 꺼내 처리해요.

### 필요한 이유 (13, 21, 25쪽)

사진 스무 장을 다섯 가지 방법으로 보내면서 시간과 메모리를 쟀어요.

| 보내는 방법 | 응답을 기다린 시간 | 스무 장을 모두 볼 수 있을 때까지 | 서버 메모리 |
| --- | --- | --- | --- |
| 한 요청에 묶기 | 5.7초 | 5.7초 | 208MB |
| 한 장씩, 동시에 4장 | 1.7초 | 1.7초 | 491MB |
| 한 장씩, 동시에 20장 | 1.8초 | 1.9초 | 971MB |
| 동시에 4장, 작업자 1개 | 0.3초 | 6.2초 | 175MB |
| 동시에 4장, 작업자 4개 | 0.6초 | 2.0초 | 175MB |

한 장씩 동시에 보내는 것만으로도 기다리는 시간이 1.7초로 줄었지만, 서버가 여러 사진을 함께 처리하느라 메모리를 두 배 넘게 썼어요. 크기 줄이기를 작업자에게 맡기자 서버는 1초 안에 응답했고 메모리도 가장 적게 썼어요. 다만 작업자가 하나일 때는 사진을 모두 볼 수 있을 때까지 6.2초가 걸려서 한 요청에 묶었을 때보다 빠르지 않았고, 네 개로 늘리자 2.0초로 줄었어요. 작업자가 쓰는 메모리는 재지 않았어요.

### 파일마다 따로 요청하기 (3~7쪽)

`files: list[UploadFile]`로 적으면 폼에서 이름이 `files`인 필드를 모두 리스트로 받아요. 이때 크기 제한과 트랜잭션은 파일 하나하나가 아닌 요청 전체에 적용돼요. 2.2MB 사진 열 장을 묶으면 22MB라서 21강에서 정한 10MB 제한에 걸려 `413`이 나와요. 제한을 늘려도 파일 하나가 잘못되면 데이터베이스에 저장한 행이 모두 롤백돼요. 폴더에 저장한 파일은 롤백되지 않으니, 앞에서 저장한 열 개가 그대로 남았어요.

파일마다 `try`로 처리하면 저장된 파일과 실패한 파일을 나눠 응답할 수 있어요. 하지만 응답은 모든 파일을 처리한 뒤에야 오고, 연결이 끊기면 처음부터 다시 보내야 해요. 한 장씩 보내면 21강의 서버 코드를 그대로 쓰면서 실패한 사진만 다시 보낼 수 있어요.

### 시간이 오래 걸리는 부분 찾기 (8~10쪽)

크기를 줄이는 코드만 따로 실행했더니 스무 장에 5.8초가 걸렸어요. 한 요청에 묶어 보내고 기다린 시간의 거의 전부가 이 계산에 걸린 시간이에요. 같은 계산을 스레드 네 개로 나누면 1.5초, 프로세스 네 개로 나누면 1.6초가 걸렸어요.

15강의 매출 계산은 스레드로 나눠도 빨라지지 않았는데 사진 크기 줄이기는 빨라졌어요. 파이썬 코드로 계산할 때는 GIL 때문에 한 번에 스레드 하나만 실행돼요. 반면 Pillow는 C 언어로 만든 코드로 계산하고, 계산하는 동안 GIL을 풀어서 여러 스레드가 함께 계산해요.

### 브라우저에서 동시에 네 장까지 보내기 (11~15쪽)

`upload.html`의 `sendNext`는 배열에서 사진을 하나 꺼내 보내고, 응답이 오면 다음 사진을 꺼내요. `Promise.all(Array.from({ length: 4 }, sendNext))`로 이 함수를 네 번 호출하면 동시에 네 장까지 전송돼요. 네 장을 묶어서 보내고 모두 끝나기를 기다리는 방법과 달리, 한 장이 오래 걸려도 나머지 세 전송은 계속돼요.

동시에 보내는 수를 20으로 늘려도 시간은 줄지 않았어요. 코어가 네 개라서 크기를 동시에 네 장까지만 줄일 수 있기 때문이에요. 하지만 압축을 푼 사진은 한 장에 메모리를 36MB씩 써서, 서버 메모리는 491MB에서 971MB로 늘었어요.

### 크기 줄이기를 작업자에게 맡기기 (16~20쪽)

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant S as 쇼핑몰 서버
    participant W as 작업자
    B->>S: 사진 한 장
    Note over S: 확인하고 원본 저장
    S-->>B: 202, 줄이는 중
    S->>W: 대기 큐로 작업 전달
    Note over W: 크기 줄이고 상태 변경
    B->>S: 상태 조회 (1초마다)
    S-->>B: 완료
```

서버는 파일 앞부분만 읽어 종류와 화소 수를 확인하고, 원본을 `inbox` 폴더에 저장한 뒤 `202`로 응답해요. 작업은 테이블의 행이 커밋된 다음 큐에 넣어요. 커밋하기 전에 넣으면 작업자가 아직 없는 행을 조회할 수 있어요.

`photos` 테이블에는 `status` 열을 추가해서 `줄이는 중`, `완료`, `실패` 가운데 하나를 저장해요. 뒷부분이 잘린 사진은 작업자가 끝까지 읽어야 문제를 알 수 있어서, 접수된 뒤에 `실패`로 바뀌어요. 그래서 화면은 `202`를 받은 뒤에도 상태를 계속 조회해요.

### 작업자를 여러 개 실행하기 (21~24쪽)

18강의 작업자는 시작할 때 처리 중 목록(`jobs:working`)에 남은 번호를 대기 큐(`jobs:waiting`)로 되돌려요. 작업자를 두 개 실행하면 나중에 시작한 작업자가 먼저 실행한 작업자의 작업까지 되돌려요. 실제로 실행해 보니 두 작업자가 8번 작업을 한 번씩 처리했어요. `jobs:working:a`, `jobs:working:b`처럼 목록을 작업자마다 따로 두자 스무 장을 정확히 스무 번 처리했어요.

목록을 나눠도, 크기를 줄인 직후에 작업자가 꺼지면 다시 시작할 때 같은 작업을 또 실행해요. 그래서 `shrink` 함수는 `inbox`에 원본이 없으면 이미 끝난 작업으로 보고 상태를 바꾸지 않아요.

### 장단점 (7, 25쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 한 요청에 묶기 | 모두 저장하거나 모두 취소할 수 있어요 | 크기 제한을 늘려야 하고, 모두 끝날 때까지 진행 상황을 알 수 없어요 |
| 한 장씩, 동시에 네 장 | 서버 코드를 고치지 않아도 되고, 실패한 사진만 다시 보내요 | 서버가 여러 사진을 함께 처리해서 메모리를 더 써요 |
| 작업자가 크기 줄이기 | 스무 장을 보내도 1초 안에 응답하고, 서버가 메모리를 적게 써요 | 작업자와 Redis를 계속 실행해 둬야 하고, 사진은 몇 초 뒤에 볼 수 있어요 |

### 선택 기준 (7, 25~28쪽)

- 하루에 사진 한두 장을 올리는 쇼핑몰이라면 21강의 코드로 충분해요.
- 입사 지원 서류처럼 하나라도 빠지면 안 되는 파일은 한 요청에 묶어요.
- 상품 사진처럼 서로 관계없는 파일은 한 장씩 보내고, 동시에 보내는 수는 서버의 코어 수를 보고 정해요.
- 여러 장을 자주 올리거나 한 파일을 처리하는 데 몇 초씩 걸리면 작업자에게 맡겨요. PDF에서 텍스트를 뽑아 RAG에 넣는 일도 마찬가지예요.
- 파일이 아주 많으면 브라우저가 S3 같은 저장소로 바로 올리게 해요. 이 강의에서는 순서만 보고 코드는 만들지 않아요.

## 실습

### 1. 준비하기

실습 파일을 받아요. `sweep.py`, `conftest.py`, `test_photos.py`는 21강에서 받은 파일을 덮어써요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/216-fastapi-bulk-upload/{send_photos.py,compare_shrink.py,make_photos.py,upload.html,photos_status.sql,sweep.py,conftest.py,test_photos.py}"
uv run make_photos.py 20
```

`samples` 폴더에 `product01.jpg`부터 `product20.jpg`까지 생기고, 크기를 모두 더하면 43MB예요. `uv run fastapi run`으로 서버를 실행한 뒤 다른 터미널에서 관리자 토큰을 받아요. `복사한_토큰` 자리에는 응답에 있는 `access_token` 값을 넣어요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
export BOSS=복사한_토큰
```

21강과 달리 `export`를 붙여야 `send_photos.py`가 토큰을 읽을 수 있어요. 토큰은 30분 동안만 쓸 수 있으니 `401`이 나오면 다시 받아요. 새로 받은 `conftest.py`와 `sweep.py`는 실습 4까지 마쳐야 실행돼요. 그 전에 `uv run pytest`를 실행하면 `No module named 'shrink'` 오류가 나요.

### 2. 한 요청에 묶어 보내기

21강의 `photos.py` 맨 아래에 이 함수를 추가하고 서버를 다시 실행해요.

```python
@router.post(
    "/products/{product_id}/photos/all",
    status_code=201,
    dependencies=[Depends(get_admin)],
    max_body_size=100 * 1024 * 1024,
)
def upload_all(
    product_id: int, files: list[UploadFile], conn=Depends(get_conn, scope="function")
):
    results = []
    for file in files:
        try:
            photo = upload_photo(product_id, file, conn)
            results.append({"name": file.filename, "id": photo["id"]})
        except HTTPException as error:
            results.append({"name": file.filename, "error": error.detail})
    return results
```

```bash
uv run send_photos.py all 10 samples/note.png
uv run send_photos.py all 20
```

첫 번째 명령을 실행하면 열 장은 저장되고 `note.png`에만 오류가 나와요. 두 번째 명령은 스무 장을 모두 처리할 때까지 응답이 오지 않아요. 함수 본문을 `return [upload_photo(product_id, file, conn) for file in files]` 한 줄로 바꾸고 서버를 다시 실행한 뒤 첫 번째 명령을 다시 보내면, 텍스트 파일 하나 때문에 모두 실패하고 `files` 폴더에 파일만 남아요. 확인이 끝나면 `upload_all` 함수를 지워요.

### 3. 동시에 보내는 수 바꾸기

서버 코드는 21강 그대로 두고, 동시에 보내는 수만 바꿔서 시간을 재요. 첫 번째 숫자가 동시에 보내는 수예요.

```bash
uv run send_photos.py 1 20
uv run send_photos.py 4 20
uv run send_photos.py 20 20
```

코어가 네 개인 컴퓨터에서는 4로 늘릴 때까지만 빨라졌고, 20으로 늘려도 시간이 거의 같았어요. 서버가 쓰는 메모리는 Windows의 작업 관리자나 Mac의 활성 상태 보기에서 python을 찾아 확인해요. 크기를 줄이는 시간만 따로 재려면 `uv run compare_shrink.py`를 실행해요.

### 4. 크기 줄이기를 작업자에게 맡기기

데이터베이스 두 곳의 `photos` 테이블에 `status` 열을 추가해요. 이미 저장된 사진의 상태는 `완료`가 돼요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < photos_status.sql
docker exec -i my-pg psql -U postgres -d shop_test < photos_status.sql
```

`models.py`의 `Photo` 클래스 맨 아래에 `status: str`를 추가하고, `db.py`의 `PHOTO_COLS`는 `'id, product_id AS "productId", status'`로 바꿔요.

`photos.py`의 위쪽에서 `import` 줄을 아래 네 줄에 맞게 추가하거나 바꿔요. `ImageOps`는 이 파일에서 더 쓰지 않으니 지워요. 원본을 저장할 `INBOX`는 `BOX`와 같은 방법으로 추가하고, 나머지 줄은 그대로 둬요.

```python
import shutil
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from PIL import Image
from jobs import add_job

INBOX = Path("inbox")
INBOX.mkdir(exist_ok=True)
```

`make_small`을 `check_photo`로 바꿔요. 사진 전체를 읽지 않고 파일 앞부분에서 종류와 화소 수만 확인해요.

```python
def check_photo(file):
    try:
        photo = Image.open(file, formats=KINDS)
        if photo.width * photo.height > MAX_PIXELS:
            raise Image.DecompressionBombError
    except Image.DecompressionBombError:
        raise HTTPException(status_code=400, detail="사진은 5천만 화소까지 올릴 수 있어요")
    except (OSError, SyntaxError, ValueError):
        raise HTTPException(status_code=400, detail="JPEG, PNG, WebP 사진만 올릴 수 있어요")
    file.seek(0)
```

화면 파일을 보내는 함수를 추가하고 `upload_photo`를 바꿔요.

```python
@router.get("/upload")
def show_upload():
    return FileResponse("upload.html")


@router.post("/products/{product_id}/photos", status_code=202, dependencies=[Depends(get_admin)])
def upload_photo(
    product_id: int,
    file: UploadFile,
    tasks: BackgroundTasks,
    conn=Depends(get_conn, scope="function"),
) -> Photo:
    check_photo(file.file)
    name = f"{uuid.uuid4().hex}.webp"
    sql = f"""
    INSERT INTO photos (product_id, name, status) VALUES (%s, %s, '줄이는 중')
    RETURNING {PHOTO_COLS}
    """
    try:
        saved = conn.execute(sql, (product_id, name)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    with open(INBOX / name, "wb") as out:
        shutil.copyfileobj(file.file, out)
    tasks.add_task(add_job, "photo", saved["id"])
    return saved
```

`GET /photos/{photo_id}`는 완료된 사진만 보내도록 SQL과 오류 안내를 고쳐요.

```python
    sql = "SELECT name FROM photos WHERE id = %s AND status = '완료'"
    row = conn.execute(sql, (photo_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{photo_id}번 사진은 없거나 아직 준비 중이에요")
```

`shrink.py`를 새로 만들어요.

```python
from PIL import Image, ImageOps

import photos
from db import connect


def shrink(photo_id):
    with connect() as conn:
        row = conn.execute("SELECT name FROM photos WHERE id = %s", (photo_id,)).fetchone()
    if row is None or not (photos.INBOX / row["name"]).exists():
        return f"{photo_id}번 사진은 할 일이 없어요"
    source = photos.INBOX / row["name"]
    try:
        with Image.open(source, formats=photos.KINDS) as photo:
            small = ImageOps.exif_transpose(photo)
    except FileNotFoundError:
        return f"{photo_id}번 사진은 할 일이 없어요"
    except (OSError, SyntaxError, ValueError):
        status = "실패"
    else:
        small.thumbnail((1200, 1200))
        small.save(photos.BOX / row["name"])
        status = "완료"
    with connect() as conn:
        conn.execute("UPDATE photos SET status = %s WHERE id = %s", (status, photo_id))
    source.unlink(missing_ok=True)
    return f"{photo_id}번 사진 {status}"
```

`worker.py`에는 위쪽에 `from shrink import shrink`를 추가하고, `run` 함수의 마지막 `return` 앞에 두 줄을 추가해요.

```python
    if job["kind"] == "photo":
        return shrink(int(job["target"]))
```

`.gitignore`에 `inbox/`를 추가하고 서버를 다시 실행해요. 작업자를 실행하기 전에 사진을 한 장 보내요.

```bash
curl -F file=@samples/pen.jpg localhost:8000/products/1/photos -H "Authorization: Bearer $BOSS"
curl localhost:8000/products/1/photos
```

방금 보낸 사진의 상태가 `줄이는 중`으로 나와요. 새 터미널에서 `uv run worker.py`로 작업자를 실행하고 목록을 다시 조회하면 `완료`로 바뀌어 있어요.

### 5. 화면에서 올리기

브라우저에서 `http://localhost:8000/upload`를 열고 `boss` 계정으로 로그인해요. `samples` 폴더에서 사진 여러 장과 `note.png`를 함께 골라요. 파일을 고르는 창에 `note.png`가 보이지 않으면 모든 파일을 표시하도록 바꿔요. 올리기를 누르면 `note.png`에만 거절된 이유와 **다시** 버튼이 나와요.

### 6. 작업자를 여러 개로 늘리기

작업자마다 처리 중 목록을 따로 쓰도록 `worker.py`를 고쳐요. 맨 위에 `import sys`를 추가하고, `work_once`와 `bring_back` 함수에서 `mine`이 들어가는 아래 다섯 줄을 바꿔요. 아래에 없는 줄은 그대로 둬요.

```python
def work_once(mine=jobs.WORKING):
    job_id = jobs.store.blmove(jobs.WAITING, mine, 1, "RIGHT", "LEFT")

    jobs.store.lrem(mine, 1, job_id)

def bring_back(mine=jobs.WORKING):
    while jobs.store.lmove(mine, jobs.WAITING, "RIGHT", "RIGHT"):
```

파일 맨 아래의 `bring_back()`은 아래 두 줄로 바꿔요. 명령 뒤에 적은 이름을 붙여 처리 중 목록의 이름을 정하는 코드예요. 그 아래 `while` 문의 `work_once()`도 `work_once(mine)`으로 바꿔요.

```python
    mine = f"{jobs.WORKING}:{sys.argv[1]}" if len(sys.argv) > 1 else jobs.WORKING
    bring_back(mine)
```

실행 중인 작업자를 `Ctrl+C`로 종료하고, 터미널마다 `uv run worker.py a`, `uv run worker.py b`처럼 다른 이름으로 다시 실행해요. 그다음 `uv run send_photos.py 4 20`으로 스무 장을 보내요. 두 개만 실행해도 차이를 확인할 수 있어요. 응답을 기다린 시간은 작업자 수와 관계없이 1초 안이었고, 모두 준비되기까지 걸린 시간은 작업자를 늘리자 줄었어요. 하나일 때는 6.2초, 두 개일 때는 3.2초였어요.

### 7. 테스트 실행하기

`uv run pytest`를 실행해서 `66 passed`가 나오면 끝이에요. 테스트는 Redis의 1번 데이터베이스를 따로 쓰기 때문에 작업자를 종료하지 않아도 돼요.

### 변형: 처리가 멈춘 사진 찾기

테이블에 행을 저장한 다음 큐에 넣기 전에 서버가 꺼지면, 사진의 상태가 `줄이는 중`에서 바뀌지 않아요. 10분이 지나도 `줄이는 중`인 사진을 찾아 큐에 다시 넣는 `requeue.py`를 만들어 보세요. `photos` 테이블에는 시각을 저장하는 열이 없으니 `inbox`에 있는 파일의 수정 시각을 확인해요. 시각을 비교하는 코드는 `sweep.py`에 있어요. 두 번 처리해도 결과가 같으니, 아직 큐에서 기다리는 사진이 조금 섞여도 괜찮아요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `files: list[UploadFile]` | 한 요청에 담긴 여러 파일 받기 |
| `Promise.all(Array.from({ length: 4 }, sendNext))` | 동시에 네 개까지 보내기 |
| `status_code=202` | 접수했고 처리는 끝나지 않았다고 응답하기 |
| `ALTER TABLE … ADD COLUMN … DEFAULT` | 있던 행에 기본값을 채우며 열 추가하기 |
| `uv run worker.py a` | a라는 이름으로 작업자 실행하기 |
| `docker exec my-redis redis-cli LLEN jobs:waiting` | 대기 큐에 있는 작업 수 확인하기 |

## 문제 해결

| 증상이나 오류 | 원인 | 해결 |
| --- | --- | --- |
| 사진이 계속 `줄이는 중`이에요 | 작업자를 실행하지 않았어요 | `uv run worker.py a` 실행하기 |
| 작업자 화면에 `할 일이 없어요`가 나와요 | 다른 폴더에서 실행해서 `inbox`의 원본을 찾지 못했어요 | `~/shop-api`에서 다시 실행하기 |
| 꺼진 작업자가 처리하던 작업이 그대로예요 | 다른 이름으로 다시 실행했어요 | 꺼지기 전과 같은 이름으로 실행하기 |
| `column "status" does not exist` | `photos_status.sql`을 실행하지 않았어요 | `shop_demo`와 `shop_test`에 모두 실행하기 |
| 같은 작업이 두 번 나와요 | 두 작업자의 이름이 같아요 | `a`, `b`처럼 다른 이름으로 실행하기 |
| `KeyError: 'BOSS'` | 토큰을 환경 변수로 넣지 않았어요 | `export BOSS=복사한_토큰` 실행하기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s216`에 있어요. `demo.py`는 `s215`에서 시작하고 5분쯤 걸려요. 시간을 재는 동안에는 같은 컴퓨터에서 다른 프로그램을 실행하지 마세요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55414:5432 -d postgres:18
docker run --name lab-rd -p 127.0.0.1:56414:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8066 PG_PORT=55414 REDIS_PORT=56414 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-bulk-upload-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, redis-py 8.2.1, PostgreSQL 18.7. 2026년 12월 30일에 코어가 네 개인 Linux에서 실행했어요. 화면의 포트는 8000, 5432, 6379로 바꿔 적었어요. 시간은 세 번 재서 가운데 값을 적었고, 메모리는 서버 프로세스가 가장 많이 쓴 값이에요. 같은 컴퓨터에서 보냈기 때문에 인터넷으로 전송하는 시간은 들어 있지 않아요.
- `upload.html`은 jsdom으로 로그인, 네 장씩 보내기, 다시 버튼을 확인했어요. 실제 브라우저에서 보이는 모습은 확인하지 못했어요. RAG 문서를 처리하는 시간과 S3가 요청을 거절하는 동작은 확인하지 않았어요. 슬라이드 노트에도 적었어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 21강 · 사진 한 장 받기](../215-fastapi-upload) · [커리큘럼](../README.md) · [다음: FastAPI 23강 · 테스트부터 배포까지 자동으로 →](../217-fastapi-ci)

<!-- /curriculum:nav -->
