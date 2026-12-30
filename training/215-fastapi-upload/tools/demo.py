"""Runs every command of FastAPI 21강 (사진 한 장 받기) for real and saves the outputs to tools/out/res.json.

The project starts as ~/shop-api stands at the end of 20강 (s214) and ends as s215. make_photos.py draws the practice photos.
photos.py grows on the way: v1 believes what the sender wrote, v2 opens the photo, s215 is the end.
Usage: PG_CONTAINER=lab-pg PG_PORT=55414 REDIS_CONTAINER=lab-rd REDIS_PORT=56414 API_PORT=8065 NGINX_PORT=8165 UV=… python3 tools/demo.py
"""
import base64, io, os, re, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import Lab, edit, step_file

NGINX = os.environ.get("NGINX_PORT", "8165")
lab = Lab(__file__, start="s214", end="s215", api=8065, ports=[(8080, NGINX)])
lab.code["make_photos.py"] = open(os.path.join(lab.ch, "make_photos.py"), encoding="utf-8").read()
lab.code["nginx.conf"] = open(os.path.join(lab.ch, "nginx.conf"), encoding="utf-8").read()
END = step_file("s215", "photos.py")

V1 = '''import shutil

from fastapi import APIRouter, Depends, UploadFile

from auth import get_admin

router = APIRouter(tags=["사진"])


@router.post("/products/{product_id}/photos", dependencies=[Depends(get_admin)])
def upload_photo(product_id: int, file: UploadFile):
    with open(f"files/{file.filename}", "wb") as out:
        shutil.copyfileobj(file.file, out)
    return {"name": file.filename, "type": file.content_type, "size": file.size}
'''
# the way students meet the leftover file: the photo is saved first, the row comes after it
SAVE = "    photo.save(BOX / name)\n"
V2 = edit(END, (SAVE + "    return saved\n", "    return saved\n"), ('    name = f"{uuid.uuid4().hex}.webp"\n', '    name = f"{uuid.uuid4().hex}.webp"\n' + SAVE),
          ('''    try:
        saved = conn.execute(sql, (product_id, name)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return saved
''', "    return conn.execute(sql, (product_id, name)).fetchone()\n"), ("import psycopg\n", ""))
BYTES = '''from fastapi import APIRouter, File, UploadFile

router = APIRouter()


@router.post("/in-memory")
def in_memory(file: bytes = File()):
    return len(file)


@router.post("/on-disk")
def on_disk(file: UploadFile):
    return file.size
'''
lab.code |= {"v/first": V1, "v/leftover": V2, "v/bytes": BYTES}
MAIN0 = step_file("s214", "main.py")
MAIN1 = edit(MAIN0, ("import orders\n", "import orders\nimport photos\n"), ("app.include_router(health.router)\n", "app.include_router(health.router)\napp.include_router(photos.router)\n"))
lab.code["v/main"] = MAIN1


def shot(name, png, size):
    """A small picture for the slides, as base64 JPEG. Pictures only, no numbers come from here."""
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.thumbnail(size)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    lab.facts.setdefault("pics", {})[name] = [im.width, im.height, base64.b64encode(b.getvalue()).decode()]


def peak(srv):
    """Most memory (MB) one process of the server has used since it started."""
    out = subprocess.run(["ps", "-eo", "pid,pgid"], capture_output=True, text=True).stdout
    pids = [a for a, g in (l.split() for l in out.split("\n")[1:] if l) if g == str(srv.p.pid)]
    top = 0
    for pid in pids:
        try:
            top = max(top, int(re.search(r"VmHWM:\s+(\d+)", open(f"/proc/{pid}/status").read())[1]))
        except (OSError, TypeError):
            pass
    return round(top / 1024)


def py(name, code, cmd=None):
    """Lines typed into `uv run python`, shown as a script's output."""
    lab.write("look.py", code)
    lab.code["v/" + name] = code
    return lab.steps(name, [cmd or "uv run look.py"])


lab.project()
lab.sql_file("DROP TABLE IF EXISTS photos;")
lab.sql_file(step_file("s214", "shop.sql"))
lab.keep("add", "uv add pillow", lab.add("pillow"))
lab.write("make_photos.py", lab.code["make_photos.py"])
lab.steps("samples", ["uv run make_photos.py"])
lab.versions("pillow")

# ---- part 1: JSON has no place for a photo ----
py("json", 'import json\nfrom pathlib import Path\n\nphoto = Path("samples/pen.jpg").read_bytes()\nprint(photo[:12])\njson.dumps({"photo": photo})\n')
py("base64", 'import base64\nfrom pathlib import Path\n\nphoto = Path("samples/pen.jpg").read_bytes()\ntext = base64.b64encode(photo).decode()\nprint(f"사진   {len(photo):,}바이트")\nprint(f"글자로 {len(text):,}바이트", text[:24], "…")\n')
py("form", '''import httpx2

files = {"file": ("note.txt", b"hello shop", "text/plain")}
request = httpx2.Request("POST", "http://localhost:8000/products/1/photos", files=files)
print("Content-Type:", request.headers["Content-Type"])
print()
print(request.read().decode())
''')
os.makedirs(os.path.join(lab.proj, "files"))
lab.write("photos.py", V1)
lab.write("main.py", MAIN1)
srv = lab.server()
lab.people()
AUTH = ' -H "Authorization: Bearer $BOSS"'
UP = "curl -F file=@samples/{} localhost:8000/products/1/photos" + AUTH
lab.steps("first", [UP.format("pen.jpg"), "ls -l files | awk '{print $5, $9}' | tail -n +2"])

# ---- part 2: the name and the kind are the sender's words ----
lab.steps("evil", ['curl -F "file=@samples/note.png;filename=../hello.txt" localhost:8000/products/1/photos' + AUTH, "ls hello.txt files", "cat hello.txt"])
lab.steps("note", [UP.format("note.png")])
os.remove(os.path.join(lab.proj, "hello.txt"))
py("bytes", '''from pathlib import Path

for name in ("pen.jpg", "wide.png", "note.png"):
    print(f"{name:10}", Path("samples", name).read_bytes()[:12])
''')

# ---- part 3: too big ----
lab.write("make_big.py", 'open("samples/big.bin", "wb").truncate(300_000_000)\n')
lab.sh("uv run python make_big.py")
SENT = 'curl -s -o /dev/null -w "%{http_code}  %{time_total}초  보낸 양 %{size_upload}바이트\\n" -F file=@samples/big.bin localhost:8000/products/1/photos'
srv.new_lines()
lab.timed("big_before", [SENT], srv=srv)
lab.write("photos.py", BYTES)
for k, n in (("in-memory", 0), ("on-disk", 0)):
    srv.stop()
    srv = lab.server()
    base = peak(srv)
    lab.sh(f"curl -s -F file=@samples/big.bin localhost:8000/{k}")
    lab.facts.setdefault("memory", {})[k] = [base, peak(srv)]
print(lab.facts["memory"])
lab.write("photos.py", V1)
lab.write("main.py", edit(MAIN1, ('app = FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])', 'app = FastAPI(\n    dependencies=[Depends(open_pool, scope="lifespan")],\n    max_body_size=10 * 1024 * 1024,\n)')))
assert open(os.path.join(lab.proj, "main.py")).read() == lab.real(step_file("s215", "main.py"))
srv.stop()
srv = lab.server()
lab.timed("big_after", [SENT], srv=srv)
lab.steps("big_words", ["curl -s -F file=@samples/big.bin localhost:8000/products/1/photos"])
py("wide", '''from PIL import Image

photo = Image.open("samples/wide.png")
print(photo.size, f"{photo.width * photo.height:,}화소")
print(f"색까지 풀면 {photo.width * photo.height * 3 / 1_000_000:.0f}MB")
''')
lab.write("open_wide.py", '''import resource
from PIL import Image

Image.open("samples/wide.png").convert("RGB")
print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
''')
lab.facts["wide_mb"] = int(lab.sh("uv run python open_wide.py").split("\n")[-1])

# ---- part 4: a small, upright copy ----
py("exif", '''from PIL import Image, ImageOps

photo = Image.open("samples/pen.jpg")
tags = photo.getexif()
print("저장된 모양", photo.size, "방향", tags[0x0112])
print("찍은 곳", tags.get_ifd(0x8825))

photo = ImageOps.exif_transpose(photo)
photo.thumbnail((1200, 1200))
photo.save("small.webp")
small = Image.open("small.webp")
print("작은 사진", small.size, "남은 정보", dict(small.getexif()))
''')
lab.steps("sizes", ["ls -l samples/pen.jpg small.webp | awk '{print $5, $9}'"])
P = os.path.join(lab.proj, "samples", "pen.jpg")
shot("lying", open(P, "rb").read(), (560, 420))
shot("upright", open(os.path.join(lab.proj, "small.webp"), "rb").read(), (420, 560))

# ---- part 5: the file in a folder, its name in a table ----
lab.put("photos.sql", "models.py", "db.py")
lab.sql_file(step_file("s215", "photos.sql"), dbs=("shop_test",))
lab.steps("table", ["docker exec -i my-pg psql -U postgres -d shop_demo < photos.sql"])
for f in os.listdir(os.path.join(lab.proj, "files")):
    os.remove(os.path.join(lab.proj, "files", f))
lab.write("photos.py", V2)
srv.stop()
srv = lab.server()
NONE = "curl -s -F file=@samples/pen.jpg localhost:8000/products/999/photos" + AUTH
LS = "ls files"
srv.new_lines()
lab.steps("leftover", [NONE, LS], srv)
lab.put("photos.py")
srv.stop()
srv = lab.server()
lab.steps("order", [NONE, LS])
# what one photo costs, and what a forgotten @ answers
lab.write("one.py", """import time
import photos

runs = []
for _ in range(5):
    start = time.perf_counter()
    with open("samples/pen.jpg", "rb") as file:
        photos.make_small(file).save("one.webp")
    runs.append(time.perf_counter() - start)
print(sorted(runs)[2])
""")
lab.facts["one_s"] = float(lab.sh("uv run one.py").split("\n")[-1])
lab.steps("no_at", [UP.replace("@", "").format("pen.jpg")])
# the photo cannot be written: the folder is gone for a moment. The row must not stay
os.rename(os.path.join(lab.proj, "files"), os.path.join(lab.proj, "files_away"))
lab.steps("no_folder", [NONE.replace("999", "1"), "docker exec my-pg psql -U postgres -d shop_demo -tAc 'SELECT count(*) FROM photos'"])
os.rename(os.path.join(lab.proj, "files_away"), os.path.join(lab.proj, "files"))
lab.steps("good", [UP.format("pen.jpg"), LS, "curl localhost:8000/products/1/photos", 'curl -s -o seen.webp -w "%{http_code}  %{content_type}  %{size_download}바이트\\n" localhost:8000/photos/' ])
pid = re.search(r'"id":(\d+)', lab.sc["good"][0]["out"])[1]
lab.sc["good"].pop()
lab.steps("good", ['curl -s -o seen.webp -w "%{http_code}  %{content_type}  %{size_download}바이트\\n" localhost:8000/photos/' + pid])
lab.facts["photo_id"] = int(pid)
lab.steps("refused", [UP.format(f) for f in ("note.png", "wide.png", "cut.jpg")] + ["curl -F file=@samples/pen.jpg localhost:8000/products/1/photos" + AUTH.replace("$BOSS", "$CUSTOMER")])
lab.write("new_product.json", '{"name": "딸기 볼펜", "price": 6000}')
made = lab.steps("product", ["curl -X POST localhost:8000/products" + AUTH + ' -H "Content-Type: application/json" -d @new_product.json'])
mid = re.search(r'"id":(\d+)', made[0]["out"])[1]
lab.sh(f"curl -s -F file=@samples/pen.jpg localhost:8000/products/{mid}/photos" + AUTH)
lab.put("sweep.py")
lab.steps("product", [f"curl -X DELETE localhost:8000/products/{mid}" + AUTH, "ls files | wc -l", "uv run sweep.py 0", "ls files | wc -l"])

# ---- part 6: tests and nginx ----
lab.put("conftest.py", "test_photos.py", "main.py")
lab.steps("tests", ["uv run pytest test_photos.py -v"], cols=100)
lab.steps("tests_all", ["uv run pytest"], cols=100)
lab.write("photos.py", edit(END, (SAVE + "    return saved\n", "    return saved\n"), ("    photo = make_small(file.file)\n    name = f\"{uuid.uuid4().hex}.webp\"\n", "    photo = make_small(file.file)\n    name = f\"{uuid.uuid4().hex}.webp\"\n" + SAVE)))
lab.steps("tests_broken", ["uv run pytest -q test_photos.py"], cols=100)
lab.put("photos.py")
box = "nginx-lab-215"
subprocess.run(["docker", "rm", "-f", box], capture_output=True)
conf = os.path.join(lab.proj, "nginx.conf")
for name, text in (("nginx_small", lab.code["nginx.conf"].replace("  client_max_body_size 10m;\n", "")), ("nginx_big", lab.code["nginx.conf"])):
    lab.write("nginx.conf", text.replace("host.docker.internal:8000", f"host.docker.internal:{lab.api}"))
    subprocess.run(["docker", "rm", "-f", box], capture_output=True)
    subprocess.run(["docker", "run", "-d", "--name", box, "-p", f"127.0.0.1:{NGINX}:80", "--add-host=host.docker.internal:host-gateway", "-v", conf + ":/etc/nginx/conf.d/default.conf:ro", os.environ.get("NGINX_IMAGE", "nginx")], check=True, capture_output=True)
    time.sleep(2)
    lab.steps(name, ["curl -F file=@samples/pen.jpg localhost:8080/products/1/photos" + AUTH])
subprocess.run(["docker", "rm", "-f", box], capture_output=True)
lab.save()
