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
