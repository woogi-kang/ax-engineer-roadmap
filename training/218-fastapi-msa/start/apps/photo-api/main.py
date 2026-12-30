import uuid
from pathlib import Path

import httpx2
from fastapi import Depends, FastAPI, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, ImageOps
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    dsn: str
    shop_url: str = "http://127.0.0.1:8000"


settings = Settings()
PHOTO_COLS = 'id, product_id AS "productId"'
BOX = Path("files")
BOX.mkdir(exist_ok=True)
KINDS = ["JPEG", "PNG", "WEBP"]
MAX_PIXELS = 50_000_000
shop_api = httpx2.Client(base_url=settings.shop_url, timeout=2)
pool = ConnectionPool(settings.dsn, kwargs={"row_factory": dict_row}, max_size=10, open=False)


def open_pool():
    with pool:
        yield


def get_conn():
    with pool.connection() as conn:
        yield conn


app = FastAPI(
    dependencies=[Depends(open_pool, scope="lifespan")], max_body_size=10 * 1024 * 1024
)


def ask_shop(path, headers=None):
    try:
        res = shop_api.get(path, headers=headers)
        if res.is_server_error:
            res.raise_for_status()
        return res
    except httpx2.HTTPError:
        raise HTTPException(status_code=503, detail="쇼핑몰 서버에 물어볼 수 없어요")


def get_admin(authorization: str = Header(default="")):
    res = ask_shop("/users/me", {"Authorization": authorization})
    if res.status_code != 200:
        raise HTTPException(status_code=401, detail="다시 로그인해 주세요")
    if not res.json()["isAdmin"]:
        raise HTTPException(status_code=403, detail="관리자만 할 수 있어요")


def check_product(product_id: int):
    if ask_shop(f"/products/{product_id}").status_code != 200:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")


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


@app.post(
    "/products/{product_id}/photos",
    status_code=201,
    dependencies=[Depends(get_admin), Depends(check_product)],
)
def upload_photo(product_id: int, file: UploadFile, conn=Depends(get_conn, scope="function")):
    photo = make_small(file.file)
    name = f"{uuid.uuid4().hex}.webp"
    sql = f"INSERT INTO photos (product_id, name) VALUES (%s, %s) RETURNING {PHOTO_COLS}"
    saved = conn.execute(sql, (product_id, name)).fetchone()
    photo.save(BOX / name)
    return saved


@app.get("/photos")
def read_photos(
    productId: list[int] = Query(max_length=500), conn=Depends(get_conn, scope="function")
):
    sql = f"SELECT {PHOTO_COLS} FROM photos WHERE product_id = ANY(%s) ORDER BY id"
    return conn.execute(sql, (productId,)).fetchall()


@app.get("/photos/{photo_id}")
def show_photo(photo_id: int, conn=Depends(get_conn, scope="function")):
    row = conn.execute("SELECT name FROM photos WHERE id = %s", (photo_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{photo_id}번 사진은 없어요")
    return FileResponse(BOX / row["name"])
