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
KINDS = ["JPEG", "PNG", "WEBP"]
MAX_PIXELS = 50_000_000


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


@router.get("/products/{product_id}/photos")
def read_photos(product_id: int, conn=Depends(get_conn, scope="function")) -> list[Photo]:
    sql = f"SELECT {PHOTO_COLS} FROM photos WHERE product_id = %s ORDER BY id"
    return conn.execute(sql, (product_id,)).fetchall()


@router.get("/photos/{photo_id}")
def show_photo(photo_id: int, conn=Depends(get_conn, scope="function")):
    sql = "SELECT name FROM photos WHERE id = %s AND status = '완료'"
    row = conn.execute(sql, (photo_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{photo_id}번 사진은 없거나 아직 준비 중이에요")
    return FileResponse(BOX / row["name"])
