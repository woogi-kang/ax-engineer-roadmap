"""Runs the README lab from start/ with real Docker and saves every screen to tools/out/<name>.txt.

A saved file is "$ command" and its real output. The work folder is a copy of
start/ outside the repository; the edits the student types are made by edit() below and must end up equal to project/.
Usage: python3 tools/demo.py WORKDIR [section ...]   sections: latest first once five rollout few minute fix rename expand contract crash numbers clean
Containers: compose project l234-rollout, ports 18200 and 18201. Images: shop-rollout:v1..v5, shop-latest."""

import json
import os
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CH, OUT = os.path.dirname(HERE), os.path.join(HERE, "out")
LAB = os.path.abspath(sys.argv[1])
ENV = {k: v for k, v in os.environ.items() if k != "UV_NATIVE_TLS"} | {"COMPOSE_PROJECT_NAME": "l234-rollout", "CURL_HOME": LAB + "-curl"}
os.makedirs(LAB + "-curl", exist_ok=True)
with open(LAB + "-curl/.curlrc", "w") as f:
    f.write("silent\n")  # curl hides its progress on a real terminal; here its output is a pipe
PSQL = "docker compose exec -T db psql -U postgres -d shop_demo"


def sh(cmd, ok=True):
    r = subprocess.run(["bash", "-c", cmd], cwd=LAB, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
    if ok and r.returncode:
        sys.exit(f"{cmd}\n{r.stdout}")
    return r.stdout.rstrip("\n")


def save(name, *cmds, quiet=(), ok=True, cut=None):
    """Runs the commands as one screen. quiet: commands whose progress text is left out. cut(output) shortens a long one."""
    lines = []
    for c in cmds:
        out = sh(c, ok)
        if c in quiet:
            out = ""
        elif cut:
            out = cut(out)
        lines += ["$ " + c] + ([out] if out else [])
    text = "\n".join(lines) + "\n"
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write(text)
    print(f"--- {name}\n{text}", flush=True)
    return text


def edit(path, old, new):
    p = os.path.join(LAB, path)
    s = open(p, encoding="utf-8").read()
    assert s.count(old) == 1, (path, old, s.count(old))
    open(p, "w", encoding="utf-8").write(s.replace(old, new))


def split(percent):
    line = f"    {percent}%  canary;\n" if percent else ""
    open(os.path.join(LAB, "door/split.conf"), "w").write("split_clients $request_id $target {\n" + line + "    *    stable;\n}\n")
    sh("docker compose exec door nginx -t && docker compose exec door nginx -s reload")
    time.sleep(1)


def background(cmd):
    return subprocess.Popen(["bash", "-c", cmd], cwd=LAB, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")


def rollout(name, version, rate=50, seconds=200):
    """One deploy while traffic.py plays the customers. After a finished deploy its own result (every request of those 200 seconds) is
    added to tools/out/whole.txt."""
    t = background(f"uv run traffic.py {rate} {seconds}")
    time.sleep(3)
    if "배포 완료" not in save(name, f"uv run rollout.py {version}", ok=False):
        subprocess.run(["pkill", "-f", f"traffic.py {rate} {seconds}"])
        t.wait()
        return
    with open(os.path.join(OUT, "whole.txt"), "a", encoding="utf-8") as f:
        f.write(f"{version} 배포 중에 보낸 요청\n{t.communicate()[0]}")


def from_project(path):
    shutil.copy(os.path.join(CH, "project", path), os.path.join(LAB, path))


def latest():
    """The same tag built twice: the first image leaves the list."""
    global LAB
    keep, LAB = LAB, LAB + "-latest"
    shutil.rmtree(LAB, ignore_errors=True)
    shutil.copytree(os.path.join(CH, "start", "app"), LAB + "/app")
    b, ls = "docker build -t shop-latest app", "docker image ls shop-latest"
    one = save("latest", b, ls, quiet=(b,))
    open(LAB + "/app/main.py", "a").write("\n# v2\n")
    save("latest", b, ls, quiet=(b,))
    with open(os.path.join(OUT, "latest.txt")) as f:
        two = f.read()
    with open(os.path.join(OUT, "latest.txt"), "w") as f:
        f.write(one + two)
    sh("docker image rm shop-latest")
    LAB = keep


def first():
    open(os.path.join(LAB, ".env"), "w").write("STABLE=v1\nCANARY=v1\n")
    b, u = "docker build -t shop-rollout:v1 --build-arg VERSION=v1 app", "docker compose up -d --wait"
    save("up", b, u, "curl localhost:18200", quiet=(b, u))
    edit("app/main.py", "app = FastAPI(lifespan=open_pool)\n", "app = FastAPI(lifespan=open_pool)\nDISCOUNTS = {1: 10, 2: 0, 3: 20}\n")
    edit("app/main.py", 'price = product["price"]\n', 'price = product["price"] * (100 - DISCOUNTS[order.product_id]) // 100\n')
    b = "docker build -t shop-rollout:v2 --build-arg VERSION=v2 app"
    save("tags", b, "docker image ls shop-rollout", quiet=(b,))
    edit(".env", "CANARY=v1", "CANARY=v2")
    u = "docker compose up -d --wait canary"
    save("smoke", u, "curl localhost:18201", """curl localhost:18201/orders --json '{"product_id": 1, "qty": 2}'""", quiet=(u,))


def once():
    split(100)
    save("once", "uv run traffic.py 50 20")
    save("keyerror", "docker compose logs --no-log-prefix canary | grep Error | tail -1")


def five():
    split(5)
    save("five", "uv run traffic.py 50 20", "uv run measure.py 1000")
    split(0)


def rules():
    from_project("rules.json")
    a = open(os.path.join(CH, "project", "rollout.py")).read()
    body = a[a.index("    too_many ="):a.index("\n\ndef watch")]
    edit("rollout.py", '    return "통과" if time_is_up else "기다리기"\n', body)
    assert a == open(os.path.join(LAB, "rollout.py")).read()


def do_rollout():
    rules()
    rollout("rollback", "v2")
    save("rolled", "cat door/split.conf", "cat .env", "cat releases.txt")


def few():
    rollout("few", "v2", 2, 80)
    save("odds", "uv run odds.py")


def fix():
    edit("app/main.py", "DISCOUNTS[order.product_id]", "DISCOUNTS.get(order.product_id, 0)")
    b = "docker build -t shop-rollout:v3 --build-arg VERSION=v3 app"
    sh(b)
    rollout("fixed", "v3")
    save("after_fix", "curl localhost:18200", "cat .env")


def rename():
    save("rename", f'{PSQL} -c "ALTER TABLE orders RENAME COLUMN unit_price TO paid_price"', "uv run traffic.py 50 10")
    save("undefined", "docker compose logs --no-log-prefix stable | grep UndefinedColumn | tail -1")
    save("rename_back", f'{PSQL} -c "ALTER TABLE orders RENAME COLUMN paid_price TO unit_price"', "uv run traffic.py 50 10")


def expand():
    P = PSQL + " -v ON_ERROR_STOP=1"
    save("expand", f"{P} < expand.sql", "uv run traffic.py 50 10")
    edit("app/main.py", "qty, unit_price) VALUES (%s, %s, %s)", "qty, unit_price, paid_price) VALUES (%s, %s, %s, %s)")
    edit("app/main.py", "(order.product_id, order.qty, price)", "(order.product_id, order.qty, price, price)")
    sh("docker build -t shop-rollout:v4 --build-arg VERSION=v4 app")
    rollout("both", "v4")
    q = f'{PSQL} -c "SELECT count(*) AS orders, count(paid_price) AS filled FROM orders"'
    save("move", q, f"{P} < move.sql", q)


def contract():
    P = PSQL + " -v ON_ERROR_STOP=1"
    edit("app/main.py", "qty, unit_price, paid_price) VALUES (%s, %s, %s, %s)", "qty, paid_price) VALUES (%s, %s, %s)")
    edit("app/main.py", "(order.product_id, order.qty, price, price)", "(order.product_id, order.qty, price)")
    assert open(os.path.join(LAB, "app/main.py")).read() == open(os.path.join(CH, "project/app/main.py")).read()
    sh("docker build -t shop-rollout:v5 --build-arg VERSION=v5 app")
    rollout("only_new", "v5")
    save("contract", f"{P} < contract.sql", "uv run traffic.py 50 10", "curl localhost:18200")
    save("releases", "cat releases.txt")


def crash():
    """The new container dies during a deploy: its requests fail with 502 and the split still goes back to 0."""
    t = background("uv run traffic.py 50 60")
    killer = background("sleep 14 && docker compose kill canary")
    save("crash", "uv run rollout.py v5", "cat door/split.conf", ok=False)
    killer.wait()
    t.wait()
    save("crash_after", "uv run traffic.py 50 10")
    sh("docker compose up -d --wait canary")


def numbers():
    """Reload and restart under load, a slow request across a reload, the switch time, and failures in one minute."""
    res = {}

    def load(action, sec=30):
        t = background(f"uv run traffic.py 50 {sec}")
        time.sleep(4)
        action()
        out = t.communicate()[0].strip().split("\n")
        print(out, flush=True)
        return out

    def reload20():
        for _ in range(20):
            sh("docker compose exec door nginx -s reload")
            time.sleep(0.5)
    res["reload20"] = [load(reload20) for _ in range(3)]
    res["restart"] = [load(lambda: sh("docker compose restart door")) for _ in range(3)]
    slow = []
    for _ in range(3):
        lock = background(PSQL + ' -c "BEGIN" -c "LOCK TABLE products" -c "SELECT pg_sleep(3)" -c "COMMIT"')
        time.sleep(1)
        c = background("curl -s -o /dev/null -w '%{http_code} %{time_total}' localhost:18200/products")
        time.sleep(0.5)
        sh("docker compose exec door nginx -s reload")
        slow.append(c.communicate()[0])
        lock.wait()
    res["slow"] = slow
    sw = []
    for _ in range(3):
        a = time.monotonic()
        sh("uv run python -c \"import rollout; rollout.set_split(0)\"")
        sw.append(round(time.monotonic() - a, 2))
    res["switch"] = sw
    res["switch_median"] = statistics.median(sw)
    json.dump(res, open(os.path.join(OUT, "numbers.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


def minute():
    """The same minute of traffic: v2 to everyone, and v2 through rollout.py (needs the tables of shop.sql: run after first/rules)."""
    res = {"all": [], "canary": []}
    sh("sed -i 's/^STABLE=.*/STABLE=v1/; s/^CANARY=.*/CANARY=v2/' .env && docker compose up -d --wait stable canary")
    for _ in range(3):
        split(100)
        res["all"].append(sh("uv run traffic.py 50 60").split("\n"))
        split(0)
        t = background("uv run traffic.py 50 60")
        time.sleep(3)
        a = time.monotonic()
        last = sh("uv run rollout.py v2", ok=False).split("\n")
        res["canary"].append([*t.communicate()[0].strip().split("\n"), last[-1], round(time.monotonic() - a, 1)])
        print(res["all"][-1], res["canary"][-1], flush=True)
    json.dump(res, open(os.path.join(OUT, "minute.json"), "w"), ensure_ascii=False, indent=1)


def clean():
    save("clean", "docker compose down -v", quiet=("docker compose down -v",))


SECTIONS = {"latest": latest, "first": first, "once": once, "five": five, "rollout": do_rollout, "few": few, "minute": minute, "fix": fix,
            "rename": rename, "expand": expand, "contract": contract, "crash": crash, "numbers": numbers, "clean": clean}
if __name__ == "__main__":
    todo = sys.argv[2:] or list(SECTIONS)
    os.makedirs(OUT, exist_ok=True)
    if "fix" in todo:
        open(os.path.join(OUT, "whole.txt"), "w").close()
    if "first" in todo:
        subprocess.run(["docker", "compose", "down", "-v"], cwd=os.path.join(CH, "start"), env=ENV | {"STABLE": "v1", "CANARY": "v1"}, capture_output=True)
        shutil.rmtree(LAB, ignore_errors=True)
        shutil.copytree(os.path.join(CH, "start"), LAB, ignore=shutil.ignore_patterns("__pycache__"))
    for s in todo:
        SECTIONS[s]()
