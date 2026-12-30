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
