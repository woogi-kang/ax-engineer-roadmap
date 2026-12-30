import io

import pytest
from PIL import Image

import photos
import worker


def picture(kind="JPEG", size=(1600, 900), **more):
    file = io.BytesIO()
    Image.new("RGB", size, "brown").save(file, kind, **more)
    return file.getvalue()


def send(client, headers, data, menu_id=1, name="latte.jpg"):
    files = {"file": (name, data, "image/jpeg")}
    return client.post(f"/menus/{menu_id}/photos", files=files, headers=headers)


def saved_files():
    return [*photos.BOX.iterdir(), *photos.INBOX.iterdir()]


def status_of(client, photo):
    [found] = [p for p in client.get("/menus/1/photos").json() if p["id"] == photo["id"]]
    return found["status"]


def test_worker_makes_it_small(client, owner):
    photo = send(client, owner, picture()).json()
    assert photo["status"] == "줄이는 중"
    assert client.get(f"/photos/{photo['id']}").status_code == 404
    worker.work_once()
    assert status_of(client, photo) == "완료"
    res = client.get(f"/photos/{photo['id']}")
    assert res.headers["content-type"] == "image/webp"
    assert Image.open(io.BytesIO(res.content)).size == (1200, 675)
    assert list(photos.INBOX.iterdir()) == []


def test_cut_photo_fails_alone(client, owner):
    cut = send(client, owner, picture()[:3000]).json()
    good = send(client, owner, picture()).json()
    worker.work_once()
    worker.work_once()
    assert (status_of(client, cut), status_of(client, good)) == ("실패", "완료")


def test_same_job_twice_is_fine(client, owner):
    photo = send(client, owner, picture()).json()
    worker.work_once()
    worker.jobs.add_job("photo", photo["id"])
    worker.work_once()
    assert status_of(client, photo) == "완료"


def test_worker_brings_back_only_its_own(client, owner):
    send(client, owner, picture())
    worker.jobs.store.lmove("jobs:waiting", "jobs:working:a", "RIGHT", "LEFT")
    worker.bring_back("jobs:working:b")
    assert worker.jobs.store.llen("jobs:waiting") == 0
    worker.bring_back("jobs:working:a")
    assert worker.jobs.store.llen("jobs:waiting") == 1


def test_only_owner_can_send(client, guest):
    assert send(client, guest, picture()).status_code == 403
    assert send(client, {}, picture()).status_code == 401
    assert saved_files() == []


@pytest.mark.parametrize(
    "data",
    [b"not a photo", picture("GIF"), picture("PNG", (10000, 6000))],
    ids=["text", "gif", "too many pixels"],
)
def test_bad_photo_is_400(client, owner, data):
    assert send(client, owner, data).status_code == 400
    assert client.get("/menus/1/photos").json() == []
    assert saved_files() == []


def test_too_big_file_is_413(client, owner):
    assert send(client, owner, b"0" * (11 * 1024 * 1024)).status_code == 413


def test_no_menu_leaves_no_file(client, owner):
    assert send(client, owner, picture(), menu_id=999).status_code == 404
    assert saved_files() == []


def test_name_and_place_are_gone(client, owner):
    tags = Image.Exif()
    tags[0x0112] = 6
    tags.get_ifd(0x8825)[1] = "N"
    photo = send(client, owner, picture(exif=tags), name="../../evil.jpg").json()
    worker.work_once()
    [path] = saved_files()
    assert "evil" not in path.name
    with Image.open(io.BytesIO(client.get(f"/photos/{photo['id']}").content)) as small:
        assert small.size == (675, 1200)
        assert not small.getexif()
