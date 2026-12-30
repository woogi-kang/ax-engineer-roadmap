import io

import pytest
from PIL import Image

import photos


def picture(kind="JPEG", size=(1600, 900), **more):
    file = io.BytesIO()
    Image.new("RGB", size, "brown").save(file, kind, **more)
    return file.getvalue()


def send(client, headers, data, menu_id=1, name="latte.jpg"):
    files = {"file": (name, data, "image/jpeg")}
    return client.post(f"/menus/{menu_id}/photos", files=files, headers=headers)


def saved_files():
    return list(photos.BOX.iterdir())


def test_owner_sends_and_guest_sees(client, owner):
    photo = send(client, owner, picture()).json()
    assert client.get("/menus/1/photos").json() == [photo]
    res = client.get(f"/photos/{photo['id']}")
    assert res.headers["content-type"] == "image/webp"
    assert Image.open(io.BytesIO(res.content)).size == (1200, 675)


def test_only_owner_can_send(client, guest):
    assert send(client, guest, picture()).status_code == 403
    assert send(client, {}, picture()).status_code == 401
    assert saved_files() == []


@pytest.mark.parametrize(
    "data",
    [b"not a photo", picture("GIF"), picture()[:3000], picture("PNG", (10000, 6000))],
    ids=["text", "gif", "cut", "too many pixels"],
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
    [path] = saved_files()
    assert "evil" not in path.name
    with Image.open(io.BytesIO(client.get(f"/photos/{photo['id']}").content)) as small:
        assert small.size == (675, 1200)
        assert not small.getexif()
