"""Runs FastAPI 23강 (테스트부터 배포까지 자동으로) for real and saves the outputs to tools/out/res.json.

The project starts as ~/shop-api stands at the end of 22강 (s216) and ends as s217. The workflow file runs in act (github.com/nektos/act), which
reads the same file GitHub reads and makes the same containers here. Three GitHub actions are stand-ins (setup-uv prints the version, login prints
who, build-push builds and pushes to a registry on this machine), and ghcr.io is that registry. Nothing goes to GitHub.
ACT_RUNNER is an image with uv, psql, node and docker inside, as ubuntu-latest has psql and docker. PostgreSQL and Redis must listen on 0.0.0.0.
Usage: PG_CONTAINER=lab-pg3 PG_PORT=55416 REDIS_CONTAINER=lab-rd3 REDIS_PORT=56416 ACT=… ACT_RUNNER=lab/runner REGISTRY=localhost:55500 UV=… python3 tools/demo.py
"""
import os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import ANSI, Lab, edit, step_file

REG = os.environ.get("REGISTRY", "localhost:55500")
lab = Lab(__file__, start="s216", end="s217", api=8067)
YML = ".github/workflows/test.yml"
END = step_file("s217", YML)
lab.code[f"s217/{YML}"] = END
lab.code["test.yml"], lab.code["dockerignore.txt"] = END, step_file("s217", ".dockerignore")   # the names they are handed out under
for f in ("Dockerfile", ".dockerignore", "compose.yml"):
    lab.code["s217/" + f] = step_file("s217", f)
OLD = step_file("s216", "orders.py")
BAD = edit(OLD, ('''    if user["isAdmin"]:
        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        return conn.execute(sql, (before, limit)).fetchall()
    sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"
    return conn.execute(sql, (user["id"], before, limit)).fetchall()
''', '''    sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
    return conn.execute(sql, (before, limit)).fetchall()
'''))
lab.code["v/orders_bad"] = BAD


def raw_write(name, text):
    path = os.path.join(lab.proj, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def git(*a):
    return subprocess.run(["git", "-c", "user.name=haneul", "-c", "user.email=haneul@example.com", *a], cwd=lab.proj, capture_output=True, text=True, check=True).stdout.strip()


# ---------- stand-ins for the actions ----------
ACTIONS = os.path.join(lab.work, "actions")
for name, body in {
    "setup-uv": "name: setup-uv\nruns:\n  using: composite\n  steps:\n    - run: uv --version\n      shell: bash\n",
    "login-action": "name: login\ninputs: {registry: {}, username: {}, password: {}}\nruns:\n  using: composite\n  steps:\n    - run: echo \"Login Succeeded!\"\n      shell: bash\n",
    "build-push-action": """name: build
inputs: {push: {}, tags: {}, context: {}}
runs:
  using: composite
  steps:
    - run: |
        args=""; for t in $TAGS; do args="$args -t ${t/ghcr.io/%s}"; done
        docker build --progress plain $args .
        for t in $TAGS; do docker push -q ${t/ghcr.io/%s}; done
      env: {TAGS: "${{ inputs.tags }}"}
      shell: bash
""" % (REG, REG)}.items():
    os.makedirs(os.path.join(ACTIONS, name))
    open(os.path.join(ACTIONS, name, "action.yml"), "w").write(body)


def ci(name, event="pull_request", text=END):
    """Runs the workflow on what is committed now and keeps each step with its result, seconds and log lines in facts.ci[name]."""
    raw_write(YML, text)
    git("add", "-A")
    if git("status", "--porcelain"):
        git("commit", "-qm", name)
    # a fresh copy of what is committed, as GitHub's empty computer gets it: no .env, no .venv (act would read .env by itself)
    clone = os.path.join(lab.work, "clone")
    shutil.rmtree(clone, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", lab.proj, clone], check=True)
    subprocess.run(["git", "remote", "set-url", "origin", "https://github.com/haneul/shop-api.git"], cwd=clone, check=True)
    t0 = time.time()
    use = [x for a, d in (("astral-sh/setup-uv@v10.4.0", "setup-uv"), ("docker/login-action@v4", "login-action"), ("docker/build-push-action@v7", "build-push-action"))
           for x in ("--local-repository", f"{a}={ACTIONS}/{d}")]
    p = subprocess.run([os.environ["ACT"], event, "-P", "ubuntu-latest=" + os.environ["ACT_RUNNER"], "--pull=false", "--action-offline-mode", *use, "-s", "GITHUB_TOKEN=lab-token"],
                       cwd=clone, env={k: v for k, v in lab.env.items() if k != "SECRET_KEY"}, capture_output=True, text=True)
    steps, cur = [], None
    for l in ANSI.sub("", p.stdout).split("\n"):
        m = re.match(r"\[[^/]*/(\w+)\s*\]\s*(.*)", l)
        if not m:
            continue
        job, t = m[1], m[2]
        if r := re.match(r"⭐ Run (Main|Set up|Complete|Post) (.*)", t):
            cur = {"job": job, "kind": r[1], "name": r[2].replace(REG, "ghcr.io"), "log": [], "ok": None, "sec": 0}
            steps.append(cur)
        elif t.startswith("| ") and cur:
            cur["log"].append(lab.show(t[2:].replace("lab-token", "***").replace(REG, "ghcr.io")))
        elif (r := re.match(r"(✅|❌)\s+(?:Success|Failure) - (?:Main|Set up|Complete|Post) .*?(?:\[([\d.]+)(ms|s|µs)\])?$", t)) and cur:
            cur["ok"] = r[1] == "✅"
            cur["sec"] = round(float(r[2] or 0) / {"ms": 1000, "s": 1, "µs": 1e6, None: 1}[r[3]], 1)
    lab.facts.setdefault("ci", {})[name] = {"event": event, "steps": [s for s in steps if s["kind"] == "Main"], "sec": round(time.time() - t0, 1), "code": p.returncode}
    bad = [s for s in steps if s["ok"] is False]
    print(name, "exit", p.returncode, lab.facts["ci"][name]["sec"], "s |", bad[0]["name"][:40] if bad else "all green", "|", (bad or steps[-3:])[0]["log"][-2:], flush=True)
    return steps


lab.project()
lab.sql_file("DROP TABLE IF EXISTS photos;")
lab.sql_file("".join(step_file("s216", f) for f in ("shop.sql", "indexes.sql", "photos.sql", "photos_status.sql")))
lab.versions("pillow")
git("init", "-q", "-b", "main")
git("remote", "add", "origin", "https://github.com/haneul/shop-api.git")

# ---- part 1: the change nobody tested ----
raw_write("orders.py", BAD)
srv = lab.server()
lab.people()
ORDER = "curl -s -X POST localhost:8000/orders -H 'Content-Type: application/json' -H \"Authorization: Bearer $%s\" -d '{\"productId\": %d}'"
lab.sh(ORDER % ("CUSTOMER", 1)); lab.sh(ORDER % ("BOSS", 3)); lab.sh(ORDER % ("BOSS", 4))
lab.steps("leak", ['curl localhost:8000/orders -H "Authorization: Bearer $CUSTOMER"'])
lab.facts["me"] = lab.raw("curl -s localhost:8000/orders -H \"Authorization: Bearer $CUSTOMER\"")
srv.stop()
lab.steps("local_bad", ["uv run pytest -q"])
raw_write("orders.py", OLD)
srv = lab.server()
lab.steps("safe", ['curl localhost:8000/orders -H "Authorization: Bearer $CUSTOMER"'])
srv.stop()

# ---- part 2 and 3: an empty computer, one missing thing at a time ----
lab.put("Dockerfile", ".dockerignore")
i, j = END.index("    services:"), END.index("    env:\n      DSN")
k, l_ = END.index("    env:\n      DSN"), END.index("    steps:")
SERVICES, ENV = END[i:j], END[k:l_]
SQL = END[END.index("      - name: 테이블 만들기"):END.index("      - run: echo")]
KEY = '      - run: echo "SECRET_KEY=$(openssl rand -hex 32)" >> "$GITHUB_ENV"\n'
IMAGE = END[END.index("\n  image:"):]
ONLY = END.replace(IMAGE, "\n")
FIRST = ONLY.replace(SERVICES, "").replace(ENV, "").replace(SQL, "").replace(KEY, "")
lab.code["v/first.yml"] = FIRST
ci("first", text=FIRST)
ci("no_services", text=ONLY.replace(SERVICES, ""))
# why the health line is there: PostgreSQL is not ready the moment its container is up
early = "docker run -d --name early-pg -e POSTGRES_PASSWORD=only-for-test -p 5433:5432 postgres:18 > /dev/null; sleep 0.5; docker exec early-pg psql -h localhost -U postgres -c 'SELECT 1'"
lab.keep("early", early, lab.sh(early).replace("early-pg", "postgres"))
lab.sc["early"][-1]["cmd"] += "; docker rm -f early-pg > /dev/null"   # so that nothing is left running at a student's
subprocess.run("docker rm -fv early-pg", shell=True, capture_output=True)
ci("no_sql", text=ONLY.replace(SQL, ""))
ci("green", text=ONLY)

# ---- part 4: the same change again, now as a pull request ----
raw_write("orders.py", BAD)
ci("red", text=ONLY)
raw_write("orders.py", OLD)

# ---- part 5: after the merge, an image ----
ci("release1", event="push")
sha1 = git("rev-parse", "HEAD")
main = open(os.path.join(lab.proj, "main.py")).read()
lab.facts["root_old"] = re.search(r'"message": "([^"]*)"', main)[1]
raw_write("main.py", main.replace(lab.facts["root_old"], "우리 문구 API 버전 2예요"))
ci("release2", event="push")
sha2 = git("rev-parse", "HEAD")
raw_write("main.py", main)
lab.facts["sha"] = [sha1, sha2]


def shown(t):
    return lab.show(t).replace(REG, "ghcr.io")


def do(name, cmd, wait=0):
    out = shown(lab.run_tty(lab.real(cmd).replace("localhost:8000", "localhost:" + lab.api), cols=170))
    time.sleep(wait)
    return lab.keep(name, shown(cmd), out)


# ---- part 6: pull and run it here, then go back one version ----
comp = lab.real(step_file("s217", "compose.yml")).replace("ghcr.io/내아이디", REG + "/haneul").replace("8000:8000", lab.api + ":8000").replace(".internal:6379", ".internal:" + lab.rd_port)
raw_write("compose.yml", comp)
env = open(os.path.join(lab.proj, ".env")).read()
raw_write(".env", env + "SECRET_KEY\n")   # the name alone: compose takes the value from this process, so the key is written to no file
lab.env["COMPOSE_PROGRESS"] = "plain"
IMG = f"{REG}/haneul/shop-api"
subprocess.run(f"docker rmi -f $(docker images -q {IMG})", shell=True, capture_output=True)
do("inside", f"docker run --rm {IMG}:latest ls -A")
subprocess.run(f"docker rmi -f $(docker images -q {IMG})", shell=True, capture_output=True)
do("pull", "docker compose pull")
do("up", "docker compose up -d", 6)
do("up", "docker compose ps --format 'table {{.Service}}\t{{.Status}}'")
do("up", "curl localhost:8000/health")
do("up", "curl localhost:8000/")
do("back", f"TAG={sha1} docker compose up -d", 6)
do("back", "curl localhost:8000/")
do("back", "docker compose ps --format 'table {{.Service}}\t{{.Image}}'")
do("size", f"docker images {IMG} --format 'table {{{{.Tag}}}}\t{{{{.Size}}}}'")
do("down", "docker compose down")
lab.save()
