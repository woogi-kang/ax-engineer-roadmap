"""Runs every command of FastAPI 22강 (여러 장을 나눠 처리하기) for real and saves the outputs to tools/out/res.json.

The project starts as ~/shop-api stands at the end of 21강 (s215) and ends as s216. First twenty photos go in one request, then one by one,
then the shrinking moves to worker.py, one worker and more. Memory is the most one process of the server used (VmHWM).
Usage: PG_CONTAINER=lab-pg PG_PORT=55414 REDIS_CONTAINER=lab-rd REDIS_PORT=56414 API_PORT=8066 UV=… python3 tools/demo.py
"""
import os, re, statistics, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import Lab, Server, edit, step_file

lab = Lab(__file__, start="s215", end="s216", api=8066)
for f in ("send_photos.py", "compare_shrink.py", "make_photos.py"):
    lab.code[f] = open(os.path.join(lab.ch, f), encoding="utf-8").read()
OLD = step_file("s215", "photos.py")
ALL = '''

@router.post("/products/{product_id}/photos/all", status_code=201, dependencies=[Depends(get_admin)])
def upload_all(
    product_id: int, files: list[UploadFile], conn=Depends(get_conn, scope="function")
) -> list[Photo]:
    return [upload_photo(product_id, file, conn) for file in files]
'''
BIG = ALL.replace('''@router.post("/products/{product_id}/photos/all", status_code=201, dependencies=[Depends(get_admin)])
''', '''@router.post(
    "/products/{product_id}/photos/all",
    status_code=201,
    dependencies=[Depends(get_admin)],
    max_body_size=100 * 1024 * 1024,
)
''')
EACH = BIG.replace(''' -> list[Photo]:
    return [upload_photo(product_id, file, conn) for file in files]
''', ''':
    results = []
    for file in files:
        try:
            photo = upload_photo(product_id, file, conn)
            results.append({"name": file.filename, "id": photo["id"]})
        except HTTPException as error:
            results.append({"name": file.filename, "error": error.detail})
    return results
''')
assert EACH != BIG != ALL
lab.code |= {"v/all": ALL, "v/big": BIG, "v/each": EACH}
WORKER_OLD = edit(step_file("s215", "worker.py"), ("from sales import ORDER_COUNTS, total_sales\n", "from sales import ORDER_COUNTS, total_sales\nfrom shrink import shrink\n"),
                  ("    return str([total", '    if job["kind"] == "photo":\n        return shrink(int(job["target"]))\n    return str([total'))
lab.code["v/worker_shared"] = WORKER_OLD
SEND = "uv run send_photos.py "


def empty():
    for box in ("files", "inbox"):
        for f in os.listdir(os.path.join(lab.proj, box)) if os.path.isdir(os.path.join(lab.proj, box)) else []:
            os.remove(os.path.join(lab.proj, box, f))
    lab.psql("", ["TRUNCATE photos RESTART IDENTITY"], keep=False)
    subprocess.run(["docker", "exec", lab.rd, "redis-cli", "FLUSHDB"], capture_output=True)


def peak(srv):
    """Most memory (MB) one process of the server has used since it started."""
    out = subprocess.run(["ps", "-eo", "pid,pgid"], capture_output=True, text=True).stdout
    top = 0
    for pid, g in (l.split() for l in out.split("\n")[1:] if l):
        if g == str(srv.p.pid):
            try:
                top = max(top, int(re.search(r"VmHWM:\s+(\d+)", open(f"/proc/{pid}/status").read())[1]))
            except (OSError, TypeError):
                pass
    return round(top / 1024)


def fresh(code=None):
    """A server that has served nothing yet, with empty folders and tables."""
    global srv
    srv.stop()
    if code is not None:
        lab.write("photos.py", code)
    empty()
    srv = lab.server()
    lab.tokens()


def waited(name, cmd, times=3, code=None):
    """Runs cmd on a fresh server a few times; keeps the run with the middle waiting time, all times and the memory in facts."""
    runs = []
    for _ in range(times):
        fresh(code)
        o = lab.sh(cmd)
        runs.append((float(re.search(r"기다린 시간\s+([\d.]+)초", o)[1]), peak(srv), o))
    mid = statistics.median_low(r[0] for r in runs)
    lab.keep(name, cmd, next(r[2] for r in runs if r[0] == mid))
    lab.facts.setdefault("wait", {})[name] = {"seconds": [r[0] for r in runs], "memory": [r[1] for r in runs]}
    print(lab.facts["wait"][name])


lab.project()
lab.sql_file("DROP TABLE IF EXISTS photos;")
lab.sql_file(step_file("s215", "shop.sql") + step_file("s215", "photos.sql"))
for f in ("send_photos.py", "compare_shrink.py", "make_photos.py"):
    lab.write(f, lab.code[f])
lab.sh("uv run make_photos.py")
lab.steps("samples", ["uv run make_photos.py 20 | tail -4"])
# small copies for the slides, as base64 JPEG. Pictures only, no numbers come from here
import base64, io
from PIL import Image, ImageOps
for k in range(1, 9):
    im = ImageOps.exif_transpose(Image.open(os.path.join(lab.proj, "samples", f"product{k:02d}.jpg"))).convert("RGB")
    im.thumbnail((360, 360))
    box = io.BytesIO()
    im.save(box, "JPEG", quality=80)
    lab.facts.setdefault("pics", {})[f"m{k}"] = [im.width, im.height, base64.b64encode(box.getvalue()).decode()]
lab.facts["bytes"] = sum(os.path.getsize(os.path.join(lab.proj, "samples", f"product{n:02d}.jpg")) for n in range(1, 21))
lab.versions("pillow")

# ---- part 1: many in one request ----
lab.write("photos.py", OLD + ALL)
srv = lab.server()
lab.people()
lab.steps("too_big", [SEND + "all 10"])
fresh(OLD + BIG)
lab.steps("one_bad", [SEND + "all 10 samples/note.png", "docker exec my-pg psql -U postgres -d shop_demo -c 'SELECT count(*) FROM photos'", "ls files | wc -l"])
fresh(OLD + EACH)
lab.steps("each", [SEND + "all 10 samples/note.png"])

# ---- part 2: where the seconds go ----
waited("all20", SEND + "all 20", code=OLD + EACH)
lab.steps("compare", ["uv run compare_shrink.py"])
runs = [lab.sh("uv run compare_shrink.py") for _ in range(2)]
lab.facts["compare"] = [[float(x) for x in re.findall(r"([\d.]+)초", o)] for o in [lab.sc["compare"][0]["out"], *runs]]
print(lab.facts["compare"])

# ---- part 3: one by one, how many together ----
for n in (1, 4, 20):
    waited(f"together{n}", SEND + f"{n} 20", code=OLD)

# ---- part 4: the shrinking goes to the worker ----
srv.stop()
lab.put("photos.py", "shrink.py", "db.py", "models.py", "worker.py", "photos_status.sql", "upload.html", "sweep.py")
lab.steps("status", ["docker exec -i my-pg psql -U postgres -d shop_demo < photos_status.sql"])
lab.sql_file(step_file("s216", "photos_status.sql"), dbs=("shop_test",))
empty()
srv = lab.server()
lab.tokens()
AUTH = ' -H "Authorization: Bearer $BOSS"'
lab.steps("accept", ["curl -i -F file=@samples/pen.jpg localhost:8000/products/1/photos" + AUTH, "curl localhost:8000/products/1/photos", "ls inbox files"], srv)
work = lab.server("uv run worker.py", port=1, ready="작업을 기다려요")
time.sleep(2)
lab.keep("worker1", "uv run worker.py", "\n".join(work.first + work.new_lines(0.5)))
lab.steps("ready", ["curl localhost:8000/products/1/photos", "ls inbox files"])
lab.steps("mixed", [SEND + "4 10 samples/note.png samples/cut.jpg"])
work.new_lines()

# ---- part 5: one, two, four workers ----
for n in (1, 2, 4):
    runs = []
    for _ in range(3):
        work.stop(); [w.stop() for w in globals().get("more", [])]
        fresh()
        more = [lab.server(f"uv run worker.py {name}", port=1 + k, ready="작업을 기다려요") for k, name in enumerate("abcd"[:n])]
        o = lab.sh(SEND + "4 20")
        runs.append((float(re.search(r"되기까지 ([\d.]+)초", o)[1]), float(re.search(r"기다린 시간\s+([\d.]+)초", o)[1]), peak(srv), o))
    mid = statistics.median_low(r[0] for r in runs)
    lab.keep(f"workers{n}", SEND + "4 20", next(r[3] for r in runs if r[0] == mid))
    lab.facts.setdefault("workers", {})[str(n)] = {"ready": [r[0] for r in runs], "wait": [r[1] for r in runs], "memory": [r[2] for r in runs]}
    print(n, lab.facts["workers"][str(n)])
[w.stop() for w in more]

# two workers that share one "working" list, as in 18강
lab.write("worker.py", WORKER_OLD)
fresh()
a = lab.server("uv run worker.py", port=1, ready="작업을 기다려요")
sender = subprocess.Popen(["bash", "-c", lab.real(SEND + "4 20").replace("uv ", lab.uv + " ", 1)], cwd=lab.proj, env=lab.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(2.2)
b = lab.server("uv run worker.py", port=2, ready="작업을 기다려요")
sender.communicate()
time.sleep(1)
la, lb = a.first + a.new_lines(0), b.first + b.new_lines(0)
ids = [l.split("번")[0] for l in la + lb if re.match(r"\d+번 작업", l)]
twice = sorted({i for i in ids if ids.count(i) > 1}, key=int)
lab.keep("shared_a", "uv run worker.py", "\n".join(la)); lab.keep("shared_b", "uv run worker.py", "\n".join(lb))
lab.facts["twice"] = twice
print("done twice:", twice, len(ids))
a.stop(); b.stop()
lab.put("worker.py")
fresh()
a = lab.server("uv run worker.py a", port=1, ready="작업을 기다려요")
sender = subprocess.Popen(["bash", "-c", lab.real(SEND + "4 20").replace("uv ", lab.uv + " ", 1)], cwd=lab.proj, env=lab.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(2.2)
b = lab.server("uv run worker.py b", port=2, ready="작업을 기다려요")
sender.communicate()
time.sleep(1)
la, lb = a.first + a.new_lines(0), b.first + b.new_lines(0)
ids = [l.split("번")[0] for l in la + lb if re.match(r"\d+번 작업", l)]
lab.keep("own_a", "uv run worker.py a", "\n".join(la)); lab.keep("own_b", "uv run worker.py b", "\n".join(lb))
lab.facts["own"] = [len(ids), len(set(ids))]
print("own lists:", lab.facts["own"])
a.stop(); b.stop(); srv.stop()

# ---- part 6: tests ----
lab.put("conftest.py", "test_photos.py")
lab.steps("tests", ["uv run pytest test_photos.py -v"], cols=100)
lab.steps("tests_all", ["uv run pytest"], cols=100)
lab.save()
