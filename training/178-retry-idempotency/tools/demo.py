"""슬라이드와 실습에 나오는 출력을 실제로 실행해서 tools/out/에 저장해요.

    python3 tools/demo.py 작업폴더 포트

- 작업 폴더는 비어 있거나 없어야 해요. 그 안에 uv(PATH)로 retry-lab을 만들고 start/와 src/의 파일을 차례대로 실행해요.
- 포트에는 이 스크립트만 쓰는 PostgreSQL이 켜져 있고 shop_demo 데이터베이스가 있어야 해요. 파일 속 port=5432를 이 포트로 바꿔 실행해요.
  psql은 환경 변수 PSQL로 정해요(없으면 PATH의 psql). 수강생은 같은 문장을 my-pg 컨테이너의 psql에서 실행해요.
- 가짜 터미널(pty)에서 실행해 화면에 나온 순서 그대로 저장해요. 작업 폴더의 경로는 /Users/haneul로 바꾸고, 새 가상 환경의 파이썬 경로는 짧게 줄여 적어요.
- 걸린 시간, 기다린 시간, 키(uuid)는 실행할 때마다 달라요. 저장한 값은 실제로 나온 값이에요.
"""
import json
import os
import pathlib
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
START, SRC, STAGES, OUT = HERE.parent / "start", HERE.parent / "src", HERE / "stages", HERE / "out"
ROOT, PORT = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
PSQL = os.environ.get("PSQL") or shutil.which("psql")
ROOT.mkdir(parents=True, exist_ok=True)
if any(ROOT.iterdir()):
    raise SystemExit(f"작업 폴더가 비어 있지 않아요: {ROOT}")
OUT.mkdir(exist_ok=True)
PROJ = ROOT / "retry-lab"
ENV = {k: v for k, v in os.environ.items() if k.startswith("UV_") or k == "TMPDIR"}
ENV |= {"HOME": str(ROOT), "PATH": f"{pathlib.Path(shutil.which('uv')).parent}:/usr/bin:/bin", "TERM": "xterm-256color",
        "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "PS1": "", "PSQL_HISTORY": "/dev/null", "PSQL_PAGER": "cat",
        "GIT_CONFIG_GLOBAL": "/dev/null", "PYTHONDONTWRITEBYTECODE": "1"}


def clean(text):
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text.replace("\r\n", "\n"))
    text = "\n".join(re.split(r"\r|\x1b\[2K", t.rstrip("\r"))[-1] for t in text.split("\n"))
    text = re.sub(r"(Using CPython [\d.]+).*", r"\1", text)
    return text.replace(str(ROOT), "/Users/haneul")


def save(name, text):
    (OUT / f"{name}.txt").write_text("\n".join(t.rstrip() for t in text.strip("\n").split("\n")) + "\n", encoding="utf-8")
    print(f"===== {name}\n{(OUT / f'{name}.txt').read_text(encoding='utf-8')}")


class Term:
    """가짜 터미널 하나예요."""

    def __init__(self, argv, cwd, rows=60, cols=160):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(cwd)
            os.execvpe(argv[0], argv, ENV)
        subprocess.run(["stty", "-f" if sys.platform == "darwin" else "-F", os.ttyname(os.open(os.ptsname(self.fd), os.O_RDWR | os.O_NOCTTY)),
                        "rows", str(rows), "cols", str(cols)], check=False)
        self.buf = ""

    def read(self, until=None, timeout=60, quiet=0.6):
        """until이 나올 때까지, 없으면 quiet초 동안 조용할 때까지 읽어요."""
        got, end = "", time.time() + timeout
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], quiet if until is None else 0.2)
            if r:
                try:
                    chunk = os.read(self.fd, 65536)
                except OSError:
                    break
                if not chunk:
                    break
                self.buf += chunk.decode("utf-8", "replace")
            elif until is None:
                break
            if until is not None and until in clean(self.buf):
                break
        else:
            raise SystemExit(f"{until!r}를 기다리다 멈췄어요:\n{self.buf}")
        got, self.buf = self.buf, ""
        return clean(got)

    def send(self, text):
        os.write(self.fd, text.encode("utf-8"))

    def close(self):
        os.close(self.fd)
        os.waitpid(self.pid, 0)


def sh(cmds, cwd=None):
    """명령을 차례로 실행하고 `$ 명령`과 화면을 이어 붙여요."""
    o = []
    for c in cmds:
        t = Term(["bash", "--norc", "--noprofile", "-c", c + "; printf '\\036'"], cwd or PROJ)
        text = t.read("\x1e", 180).replace("\x1e", "").rstrip("\n")
        t.close()
        o.append(f"$ {c}" + (f"\n{text}" if text else ""))
    return "\n".join(o)


class Server:
    def __init__(self, args=""):
        self.cmd = f"uv run order_server.py {args}".strip()
        self.t = Term(["bash", "--norc", "--noprofile", "-c", "exec " + self.cmd], PROJ)
        self.log = self.t.read("켰어요")

    def stop(self, wait=0.0):
        """wait초 뒤에 Ctrl+C로 끄고 지금까지 나온 화면을 반환해요."""
        time.sleep(wait)
        self.log += self.t.read(quiet=0.5)  # Ctrl+C는 아직 안 읽은 화면을 버려서 먼저 읽어요
        self.t.send("\x03")
        self.log += self.t.read("껐어요")
        self.t.close()
        return f"$ {self.cmd}\n" + self.log


class Psql:
    """psql 창 하나예요. -n으로 줄 편집을 꺼서 친 글자가 그대로 화면에 남아요."""

    def __init__(self):
        self.t = Term([PSQL, "-X", "-n", "-q", "-h", "localhost", "-p", PORT, "-U", "postgres", "-d", "shop_demo"], ROOT)
        self.t.read("shop_demo=# ")
        self.prompt = "shop_demo=# "
        self.type("\\set QUIET off")

    def type(self, sql, wait=True):
        """문장을 한 줄씩 입력하고, 다음 프롬프트가 나올 때까지의 화면을 반환해요."""
        *front, last = sql.split("\n")
        seen = self.prompt
        for line in front:
            self.t.send(line + "\n")
            seen += self.until(r"shop_demo[-(][*!]?# $")
        self.t.send(last + "\n")
        if not wait:
            self.seen = seen
            return ""
        return self.answer(seen)

    def until(self, pattern, timeout=30):
        got, end = "", time.time() + timeout
        while not re.search(r"(?:^|\n)" + pattern, got):
            if time.time() > end:
                raise SystemExit(f"psql이 답하지 않아요: {got}")
            got += self.t.read(quiet=0.1)
        return got

    def answer(self, seen):
        got = self.until(r"shop_demo=[*!]?# $")
        at = got.rindex("\n")
        self.prompt = got[at + 1:]
        return seen + got[:at]

    def run(self, *sqls):
        return "\n".join(self.type(s) for s in sqls)

    def quit(self):
        self.t.send("\\q\n")
        time.sleep(0.2)
        self.t.close()


def put(folder, *names):
    """파일을 프로젝트에 넣으면서 데이터베이스 포트만 바꿔요."""
    for n in names:
        text = (folder / n).read_text(encoding="utf-8")
        (PROJ / n).write_text(text.replace("port=5432", f"port={PORT}"), encoding="utf-8")


POST = "curl{} localhost:8000/orders{} --json '{}'"
ONE = '{"productId": 1, "qty": 2}'
KEY = """ -H 'Idempotency-Key: "lab-1"'"""

# ---------- 준비 ----------
save("setup", sh(["uv init --no-package retry-lab"], ROOT) + "\n$ cd retry-lab\n" + sh(['uv add "psycopg[binary]"']))
put(START, *[f.name for f in START.iterdir()])
db = Psql()
db.run("DROP TABLE IF EXISTS shop_order, dead_letter;")
save("table", db.run("CREATE TABLE shop_order (\n    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n    product_id INTEGER NOT NULL,\n    qty INTEGER NOT NULL CHECK (qty > 0)\n);"))

# ---------- 1. 응답이 오지 않은 주문 ----------
s = Server("slow 1")
save("lost", sh([POST.format(" --max-time 1", "", ONE)] * 2))
save("lost-srv", s.stop(3))
save("lost-db", db.run("SELECT * FROM shop_order;"))

# ---------- 2. ON CONFLICT ----------
save("alter", db.run("TRUNCATE shop_order RESTART IDENTITY;", "ALTER TABLE shop_order ADD COLUMN idem_key TEXT NOT NULL UNIQUE;"))
INS = "INSERT INTO shop_order (idem_key, product_id, qty)\nVALUES ('{}', 1, 2)"
save("dup", db.run(INS.format("k-1") + ";", INS.format("k-1") + ";"))
NOTHING = "\nON CONFLICT (idem_key) DO NOTHING"
save("nothing", db.run(INS.format("k-1") + NOTHING + ";", INS.format("k-2") + NOTHING + ";"))
save("returning", db.run(INS.format("k-2") + NOTHING + "\nRETURNING id;", INS.format("k-3") + NOTHING + "\nRETURNING id;"))
save("gap", db.run("SELECT * FROM shop_order ORDER BY id;"))
save("target", db.run(INS.format("k-4") + "\nON CONFLICT (product_id) DO NOTHING;"))

db2 = Psql()
waits = []
for name, last in (("k-5", "COMMIT;"), ("k-6", "ROLLBACK;")):
    q = f"INSERT INTO shop_order\n  (idem_key, product_id, qty)\nVALUES ('{name}', 1, 2)\nON CONFLICT (idem_key)\nDO NOTHING;"
    a = [db.type("BEGIN;"), db.type(q)]
    db2.type(q, wait=False)
    before = db2.t.read(quiet=1.5)
    if re.search(r"INSERT 0 \d", before):
        raise SystemExit("뒤 창이 기다리지 않았어요")
    a.append(db.type(last))
    waits.append({"key": name, "a": "\n".join(a).split("\n"), "b": (db2.answer(db2.seen + before)).split("\n")})
db2.quit()
(OUT / "wait.json").write_text(json.dumps(waits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("===== wait\n" + json.dumps(waits, ensure_ascii=False, indent=1))

# ---------- 3. 멱등 키 ----------
db.run("TRUNCATE shop_order RESTART IDENTITY;")
s = Server()
save("oldsave", sh([POST.format("", KEY, ONE)]))  # 테이블에는 키가 꼭 있어야 하는데 save.py는 아직 키를 넣지 않아요
save("oldsave-srv", s.stop())
put(SRC, "save.py")
db.run("TRUNCATE shop_order RESTART IDENTITY;")
s = Server("slow 2")
save("three", sh([POST.format(" --max-time 1", KEY, ONE)] * 3))
save("three-db", db.run("SELECT * FROM shop_order;"))
save("differ", sh([POST.format(" -i", KEY, '{"productId": 1, "qty": 5}'), POST.format(" -i", "", ONE)]))
save("three-srv", s.stop(3))
s = Server()
save("burst", sh(["uv run burst.py"]))
s.stop()
save("burst-db", db.run("SELECT count(*) FROM shop_order WHERE idem_key = 'burst-1';"))

# 비교: 저장하는 방법 세 가지에 열 번을 동시에 보내는 일을 다섯 번씩 해요. 앞의 둘은 실행할 때마다 결과가 달라요
check = {}
DROP, ADD = "ALTER TABLE shop_order DROP CONSTRAINT shop_order_idem_key_key;", "ALTER TABLE shop_order ADD UNIQUE (idem_key);"
for label, folder, name, sql in (("nounique", STAGES, "check_save.py", DROP), ("unique", STAGES, "check_save.py", ADD), ("conflict", SRC, "save.py", "SELECT 1;")):
    (PROJ / "save.py").write_text((folder / name).read_text(encoding="utf-8"), encoding="utf-8")
    db.run("TRUNCATE shop_order RESTART IDENTITY;", sql)
    check[label] = []
    for _ in range(5):
        db.run("TRUNCATE shop_order RESTART IDENTITY;")
        s = Server()
        text = sh(["uv run burst.py"])
        log = s.stop()
        count = db.run("SELECT count(*) FROM shop_order;")
        check[label].append({"burst": text.split("\n"), "log": log.split("\n"), "rows": int(re.search(r"^ +(\d+)$", count, re.M)[1])})
    print(label, [c["rows"] for c in check[label]], [c["burst"][1:] for c in check[label]])
(OUT / "check.json").write_text(json.dumps(check, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

# ---------- 4. 기다렸다 다시 보내기 ----------
db.run("TRUNCATE shop_order RESTART IDENTITY;")
put(SRC, "send_order.py")
full = (PROJ / "send_order.py").read_text(encoding="utf-8")
head = full[:full.index("def worth_retry")]
(PROJ / "send_order.py").write_text(head + (STAGES / "post_main.py").read_text(encoding="utf-8"), encoding="utf-8")
s = Server()
save("post", sh(["uv run send_order.py"]))
s.stop()
save("post-off", sh(["uv run send_order.py"]))
(PROJ / "send_order.py").write_text(full, encoding="utf-8")
put(START, "send_order.py")
s = Server("busy 2")
save("once", sh(["uv run send_order.py"]))  # 실습 5번: 받은 파일은 한 번만 보내요
s.stop()
put(SRC, "send_order.py")
s = Server("busy 2")
save("busy", sh(["uv run send_order.py"]))
save("busy-srv", s.stop())
save("off", sh(["uv run send_order.py"]))
(PROJ / "send_order.py").write_text(full.replace('{"productId": 1, "qty": 2}', '{"productId": 9, "qty": 2}'), encoding="utf-8")
s = Server()
save("bad", sh(["uv run send_order.py"]))
s.stop()
(PROJ / "send_order.py").write_text(full, encoding="utf-8")
(PROJ / "newkey.py").write_text((STAGES / "newkey.py").read_text(encoding="utf-8"), encoding="utf-8")
db.run("TRUNCATE shop_order RESTART IDENTITY;")
s = Server("slow 1")
save("newkey", sh(["uv run newkey.py"]))
s.stop(2)
save("newkey-db", db.run("SELECT * FROM shop_order;"))
(PROJ / "newkey.py").unlink()

# ---------- 5. 실패한 주문 모아 두기 ----------
db.run("TRUNCATE shop_order RESTART IDENTITY;")
save("dead-table", db.run("CREATE TABLE dead_letter (\n    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n    idem_key TEXT NOT NULL UNIQUE,\n    body TEXT NOT NULL,\n    reason TEXT NOT NULL,\n    tries INTEGER NOT NULL,\n    resent_at TIMESTAMPTZ\n);"))
UP = ("INSERT INTO dead_letter (idem_key, body, reason, tries)\nVALUES ('t-1', '{}', '503', 4)\nON CONFLICT (idem_key) DO UPDATE\n"
      "SET reason = excluded.reason, tries = dead_letter.tries + excluded.tries\nRETURNING id, reason, tries;")
save("upsert", db.run(UP, UP.replace("'503'", "'timed out'")))
db.run("TRUNCATE dead_letter RESTART IDENTITY;")
put(SRC, "send_all.py", "resend.py")
s = Server("slow 4")
save("all", sh(["uv run send_all.py"]))
save("all-db", db.run("SELECT id, idem_key, body, reason, tries FROM dead_letter;", "SELECT * FROM shop_order;"))
save("all-srv", s.stop(3))
s = Server()
save("resend1", sh(["uv run resend.py"]))
save("resend1-db", db.run("SELECT id, idem_key, reason, tries, resent_at IS NOT NULL AS done FROM dead_letter ORDER BY id;"))
save("fix", db.run("UPDATE dead_letter\nSET body = '{\"productId\": 4, \"qty\": 1}', idem_key = 'k1-0002-2'\nWHERE id = 2 RETURNING idem_key, body;"))
save("resend2", sh(["uv run resend.py"] * 2))
save("final-db", db.run("SELECT * FROM shop_order ORDER BY id;"))
save("again", sh(["uv run send_all.py"]))  # 실습 7번: 그대로 한 번 더 실행하면
save("again-db", db.run("SELECT count(*) FROM shop_order;", "SELECT id, idem_key, tries FROM dead_letter ORDER BY id;"))
s.stop()
save("versions", sh(["uv --version", "uv run python -V", "curl --version | head -1"]) + "\n" + db.run("SHOW server_version;"))
db.quit()
