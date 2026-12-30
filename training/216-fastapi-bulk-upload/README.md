# FastAPI 22강 · 여러 장을 나눠 처리하기

> 사장님이 메뉴 사진 스무 장을 한꺼번에 올려요. 한 요청에 묶어 보냈더니 하나가 사진이 아니라서 나머지까지 실패하고, 잘 돼도 5.7초를 기다려요. 보내는 일과 줄이는 일을 나눠서, 기다리는 시간을 0.3초로 줄여요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/216-fastapi-bulk-upload/fastapi-bulk-upload-slides.html) · [PDF 받기](https://axroadmap.com/decks/216-fastapi-bulk-upload/fastapi-bulk-upload-slides.pdf) | [FastAPI 21강 · 사진 한 장 받기](../215-fastapi-upload) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- `list[UploadFile]`로 여러 파일을 받고, 한 요청에 묶을 때와 한 장씩 보낼 때를 견줘요.
- 시간이 드는 곳을 브라우저, 서버, 작업자 셋으로 나누고 하나씩 재요.
- 브라우저에서 한꺼번에 네 장까지만 보내고, 실패한 한 장만 다시 보내요.
- 사진 줄이기를 18강의 작업 큐에 맡기고 상태를 보여 줘요.
- 작업자를 여럿 켜고, 같은 일을 두 번 해도 괜찮게 만들어요.

## 시작하기 전에

- FastAPI 21강 끝의 `~/cafe-api`에서 이어 해요. `uv run pytest`가 `64 passed`인 상태면 돼요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- 터미널을 네 개까지 써요. 모두 `~/cafe-api` 폴더에서 열어요. Windows는 Git Bash에서 치고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.
- 이 교안의 시간은 코어 네 개짜리 Linux에서 잰 결과예요. 내 컴퓨터에서는 다르게 나와요. Mac과 Windows에서는 직접 돌려 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 열한 장 가운데 하나가 틀리면 | 3~7 | `list[UploadFile]`, 413, 모두 실패, 파일마다 결과, 묶기와 한 장씩 |
| 2 · 5.7초는 어디서 나오나요 | 8~10 | 줄이는 시간, 나눌 수 있는 세 군데, 스레드로 줄이기 |
| 3 · 브라우저가 네 장씩 보내기 | 11~15 | `Promise.all`, 1·4·20장의 시간과 메모리, 화면, 다시 보내기 |
| 4 · 줄이는 일은 작업자에게 | 16~20 | `202`, 상태 칸, `inbox`, `shrink.py` |
| 5 · 작업자를 넷으로 | 21~24 | 1·2·4명, 두 번 하는 일, 작업자마다 내 줄 |
| 6 · 다른 일에도 쓰기 | 25~29 | 한 표로 견주기, RAG 문서, 저장소로 바로, 상한, 테스트 |
| 정리 | 30~32 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 묶을지, 한 장씩 보낼지 (3~7쪽)

`files: list[UploadFile]`이면 이름이 `files`인 칸을 모두 목록으로 받아요. 그런데 한 요청은 크기 제한도 하나, 트랜잭션도 하나예요. 하나가 틀리면 모두 되돌아가요. 두 장이 함께 있어야 뜻이 있는 서류라면 그게 맞아요. 메뉴 사진처럼 서로 상관없는 파일은 한 장씩 보내는 편이 나아요.

### 나눌 수 있는 세 군데 (8~10쪽)

| 어디 | 줄어드는 시간 | 나누는 방법 |
| --- | --- | --- |
| 브라우저 | 보내며 기다리는 시간 | 한꺼번에 네 장까지 보내기 |
| 카페 API | 다른 손님이 기다리는 시간 | 일꾼 스레드, 번호표 |
| 작업자 | 줄이는 계산 | 줄에 세우고 여러 명이 꺼내 가기 |

15강의 매출 계산은 스레드로 나눠도 그대로였어요. 사진 줄이기는 스레드로도 빨라져요. Pillow의 계산은 C 언어로 만든 부분이 하고, 그동안 파이썬의 잠금(15강의 GIL)을 풀어 줘요.

### 받았다고 먼저 답하기 (16~20쪽)

카페 API는 싼 확인만 하고 원본을 `inbox`에 저장한 다음 `202`로 답해요. 줄이는 일은 작업자가 해요. 그래서 표에 `status` 칸이 필요해요. `줄이는 중`, `완료`, `실패` 가운데 하나예요. 끝까지 펴 봐야 아는 반쪽 사진은 답을 받은 다음에 `실패`가 돼요.

### 작업자가 여럿일 때 (21~24쪽)

18강의 작업자는 켜질 때 하는 중인 일을 모두 되돌려요. 둘이 되면 남이 하던 일까지 되돌려서 같은 일을 두 번 해요. 하는 중인 줄을 작업자마다 따로 둬요. 그래도 꺼지는 순간에 따라 두 번 할 수 있으니, 두 번 해도 결과가 같게 만들어요.

## 실습

### 1. 준비하기

파일을 받아요. `sweep.py`, `conftest.py`, `test_photos.py`는 21강의 것을 새것으로 바꿔요.

```bash
cd ~/cafe-api
curl -O "https://axroadmap.com/decks/216-fastapi-bulk-upload/{send_photos.py,compare_shrink.py,make_photos.py,upload.html,photos_status.sql,sweep.py,conftest.py,test_photos.py}"
uv run make_photos.py 20
```

`samples`에 `menu01.jpg`부터 `menu20.jpg`까지 생겨요. 모두 43MB예요. 서버를 켜고 다른 터미널에서 사장님 토큰을 받아 둬요. `=` 뒤에 응답의 `access_token` 글자를 붙여요.

```bash
uv run fastapi run
```

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=cafe-pass-1"
export BOSS=복사한_토큰
```

새 `conftest.py`와 `sweep.py`는 4번까지 고친 다음에 돌아가요. 그 전에는 `uv run pytest`가 `No module named 'shrink'`로 멈춰요.

21강과 달리 `export`를 붙여요. `send_photos.py`가 읽어야 해서예요. 토큰은 30분짜리라 `401`이 나오면 다시 받아요.

### 2. 한 요청에 묶어 보기

21강의 `photos.py` 맨 아래에 붙이고 서버를 껐다 켜요.

```python
@router.post(
    "/menus/{menu_id}/photos/all",
    status_code=201,
    dependencies=[Depends(get_admin)],
    max_body_size=100 * 1024 * 1024,
)
def upload_all(
    menu_id: int, files: list[UploadFile], conn=Depends(get_conn, scope="function")
):
    results = []
    for file in files:
        try:
            photo = upload_photo(menu_id, file, conn)
            results.append({"name": file.filename, "id": photo["id"]})
        except HTTPException as error:
            results.append({"name": file.filename, "error": error.detail})
    return results
```

```bash
uv run send_photos.py all 10 samples/note.png
uv run send_photos.py all 20
```

앞의 것은 열 장이 저장되고 `note.png`만 오류예요. 뒤의 것은 끝날 때까지 답이 없어요. `try`를 빼고 `return [upload_photo(menu_id, file, conn) for file in files]`로 바꾸면 하나 때문에 모두 실패하고, `files`에 파일만 남는 것도 볼 수 있어요. 다 봤으면 `upload_all`을 지워요.

### 3. 한 장씩, 한꺼번에 몇 장까지

보내는 쪽만 바꿔서 재요. 서버 코드는 21강 그대로예요.

```bash
uv run send_photos.py 1 20
uv run send_photos.py 4 20
uv run send_photos.py 20 20
```

첫째 숫자가 한꺼번에 보내는 수예요. 넷까지는 빨라지고 스물은 거의 그대로예요. 메모리는 작업 관리자나 활성 상태 보기에서 python을 찾아 봐요.

줄이는 계산만 따로 재고 싶으면 `uv run compare_shrink.py`를 쳐요.

### 4. 줄이는 일을 작업자에게 맡기기

표에 칸을 더해요. 두 데이터베이스 모두예요. 있던 사진은 `완료`가 돼요.

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < photos_status.sql
docker exec -i my-pg psql -U postgres -d shop_test < photos_status.sql
```

`db.py`의 `PHOTO_COLS`와 `models.py`의 `Photo`에 상태를 더해요.

```python
PHOTO_COLS = 'id, menu_id AS "menuId", status'
```

```python
class Photo(BaseModel):
    id: int
    menuId: int
    status: str
```

`photos.py`의 위쪽을 고쳐요. `import shutil`과 `from jobs import add_job`이 늘고, `BackgroundTasks`를 함께 가져와요. `ImageOps`는 빼요.

```python
import shutil
import uuid
from pathlib import Path

import psycopg
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image

from auth import get_admin
from db import PHOTO_COLS, get_conn
from jobs import add_job
from models import Photo

router = APIRouter(tags=["사진"])
BOX = Path("files")
INBOX = Path("inbox")
BOX.mkdir(exist_ok=True)
INBOX.mkdir(exist_ok=True)
```

`make_small`을 `check_photo`로 바꿔요. 펴지 않고 머리말만 봐요.

```python
def check_photo(file):
    try:
        photo = Image.open(file, formats=KINDS)
        if photo.width * photo.height > MAX_PIXELS:
            raise Image.DecompressionBombError
    except Image.DecompressionBombError:
        raise HTTPException(status_code=400, detail="사진은 5천만 화소까지 올릴 수 있어요")
    except FileNotFoundError:
        return f"{photo_id}번 사진은 할 일이 없어요"
    except (OSError, SyntaxError, ValueError):
        raise HTTPException(status_code=400, detail="JPEG, PNG, WebP 사진만 올릴 수 있어요")
    file.seek(0)
```

화면을 보여 주는 함수를 더하고, `upload_photo`를 바꿔요.

```python
@router.get("/upload")
def show_upload():
    return FileResponse("upload.html")


@router.post("/menus/{menu_id}/photos", status_code=202, dependencies=[Depends(get_admin)])
def upload_photo(
    menu_id: int,
    file: UploadFile,
    tasks: BackgroundTasks,
    conn=Depends(get_conn, scope="function"),
) -> Photo:
    check_photo(file.file)
    name = f"{uuid.uuid4().hex}.webp"
    sql = f"""
    INSERT INTO photos (menu_id, name, status) VALUES (%s, %s, '줄이는 중')
    RETURNING {PHOTO_COLS}
    """
    try:
        saved = conn.execute(sql, (menu_id, name)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    with open(INBOX / name, "wb") as out:
        shutil.copyfileobj(file.file, out)
    tasks.add_task(add_job, "photo", saved["id"])
    return saved
```

`GET /photos/{photo_id}`는 다 된 사진만 보여 주게 두 곳을 고쳐요.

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

`worker.py`에는 위에 `from shrink import shrink`를, `run` 함수의 마지막 `return` 앞에 두 줄을 더해요.

```python
    if job["kind"] == "photo":
        return shrink(int(job["target"]))
```

`.gitignore`에 `inbox/`를 더하고, 서버를 다시 켜요. 작업자를 켜기 전에 한 장 보내 봐요.

```bash
curl -F file=@samples/latte.jpg localhost:8000/menus/1/photos -H "Authorization: Bearer $BOSS"
curl localhost:8000/menus/1/photos
```

`줄이는 중`이에요. 새 터미널에서 작업자를 켜고 목록을 다시 보면 `완료`예요.

```bash
uv run worker.py
```

### 5. 화면에서 올리기

브라우저로 `http://localhost:8000/upload`를 열어요. `boss`와 비밀번호로 로그인하고, `samples`의 사진 여러 장에 `note.png`를 섞어 골라요. 파일 고르기 창에 `note.png`가 안 보이면 모든 파일 보기로 바꿔요. `note.png` 줄에만 까닭과 **다시** 단추가 나와요.

### 6. 작업자를 넷으로

`worker.py`의 네 곳을 고쳐요. 맨 위에 `import sys`를 더해요.

```python
def work_once(mine=jobs.WORKING):
    job_id = jobs.store.blmove(jobs.WAITING, mine, 1, "RIGHT", "LEFT")
```

`work_once`의 `lrem` 줄과 `bring_back`은 이렇게 바꿔요. `lrem` 아래의 `print` 줄은 그대로 둬요.

```python
    jobs.store.lrem(mine, 1, job_id)
```

```python
def bring_back(mine=jobs.WORKING):
    while jobs.store.lmove(mine, jobs.WAITING, "RIGHT", "RIGHT"):
```

맨 아래에서는 이름으로 내 줄을 정하고, `work_once(mine)`으로 불러요.

```python
    mine = f"{jobs.WORKING}:{sys.argv[1]}" if len(sys.argv) > 1 else jobs.WORKING
    bring_back(mine)
```

켜 둔 작업자를 `Ctrl+C`로 끄고, 터미널마다 이름을 다르게 붙여 켜요. 터미널이 많으면 둘만 켜도 돼요.

```bash
uv run worker.py a
```

```bash
uv run worker.py b
```

```bash
uv run send_photos.py 4 20
```

기다린 시간은 그대로이고, 모두 준비되기까지 걸린 시간이 줄어요.

### 7. 테스트 돌리기

```bash
uv run pytest
```

`66 passed`면 돼요. 작업자는 꺼도 켜도 상관없어요. 테스트는 Redis의 다른 칸을 써요.

### 변형: 멈춘 사진 찾기

표에 적은 다음 줄에 세우기 전에 서버가 꺼지면, 사진이 `줄이는 중`에 머물러요. 이런 사진을 찾아 다시 줄에 세우는 `requeue.py`를 만들어 봐요. `photos` 표에는 시각이 없으니 `inbox`에 있는 파일의 시각을 봐요. `sweep.py`에 그 코드가 있어요. 두 번 맡겨도 괜찮게 만들어 뒀으니 조금 넉넉하게 세워도 돼요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `files: list[UploadFile]` | 한 요청에 담긴 여러 파일 받기 |
| `Promise.all(Array.from({ length: 4 }, sendNext))` | 한꺼번에 네 개까지 보내기 |
| `status_code=202` | 받았고 나중에 하겠다고 답하기 |
| `ALTER TABLE … ADD COLUMN … DEFAULT` | 있던 줄을 두고 칸 더하기 |
| `uv run worker.py a` | a라는 이름으로 작업자 켜기 |
| `docker exec my-redis redis-cli LLEN jobs:waiting` | 기다리는 일의 수 보기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| 사진이 계속 `줄이는 중` | 작업자가 안 켜졌어요 | `uv run worker.py a` 켜기 |
| 작업자가 `할 일이 없어요`라고 해요 | 다른 폴더에서 켰어요 | `~/cafe-api`에서 다시 켜기 |
| 꺼진 작업자의 일이 안 돌아와요 | 다른 이름으로 켰어요 | 꺼지기 전과 같은 이름으로 켜기 |
| `column "status" does not exist` | `photos_status.sql`을 안 넣었어요 | `shop_demo`와 `shop_test` 두 곳에 넣기 |
| 같은 작업이 두 번 나와요 | 작업자 둘의 이름이 같아요 | `a`, `b`처럼 다르게 켜기 |
| `KeyError: 'BOSS'` | 토큰을 내보내지 않았어요 | `export BOSS=복사한_토큰` |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/cafe-api-steps/s216`에 있어요. `demo.py`는 같은 폴더의 `s215`에서 시작해요. 5분쯤 걸려요. 시간을 재는 동안 다른 일을 시키지 않아요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55414:5432 -d postgres:18
docker run --name lab-rd -p 127.0.0.1:56414:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8066 PG_PORT=55414 REDIS_PORT=56414 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-bulk-upload-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, redis-py 8.2.1, PostgreSQL 18.7. 2026년 12월 30일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 8000, 5432, 6379로 바꿔 적었어요.
- 시간은 세 번씩 잰 가운데 값이고, 메모리는 서버 프로세스가 가장 많이 쓴 값이에요. 보내는 쪽도 같은 컴퓨터라 인터넷으로 보내는 시간은 빠져 있어요.
- `upload.html`은 브라우저 없이 jsdom으로 로그인, 네 장씩 보내기, 다시 단추를 확인했어요. 진짜 브라우저의 모습은 못 봤어요.
- RAG 문서와 S3 이야기의 시간과 거절은 재지 않았어요. 슬라이드에도 어림이라고 적었어요.

</details>

<!-- curriculum:nav -->

[← 이전: FastAPI 21강 · 사진 한 장 받기](../215-fastapi-upload) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
