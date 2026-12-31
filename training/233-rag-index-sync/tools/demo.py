"""Runs every command of RAG 9강 in a copy of start/ and saves what it printed to tools/out/*.txt.

Before running: a pgvector container and Ollama with three models (qwen3-embedding:0.6b, mxbai-embed-large, qwen3:4b-instruct-2507-q4_K_M).
  docker run -d --name l233-db -e POSTGRES_PASSWORD=help1234 -p 127.0.0.1:15633:5432 pgvector/pgvector:pg18
  HELP_DSN=postgresql://postgres:help1234@127.0.0.1:15633/postgres python3 tools/demo.py [step ...]
Steps run in order (load stale plan sync hashes fields timing stop guard lock dup model scope leak check). Each one starts from the state the step before it left."""

import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
RUN = os.path.join(tempfile.gettempdir(), "l233-shop-help")
BOX = os.environ.get("HELP_BOX", "l233-db")
ENV = {k: v for k, v in os.environ.items() if k != "UV_NATIVE_TLS"}
os.makedirs(OUT, exist_ok=True)


def sh(cmd, name=None, show=None):
    """Runs one shell line. The file keeps the command a student types (show=) and the output, stderr included."""
    r = subprocess.run(["bash", "-c", cmd], cwd=RUN, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = r.stdout.rstrip("\n")
    print("$", show or cmd, "\n" + out, flush=True)
    if name:
        with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(f"$ {show or cmd}\n{out}\n")
    return out


def psql(sql, name=None):
    return sh(f'docker exec {BOX} psql -U postgres -c "{sql}"', name, sql + ";")


def take(*names):
    """Copies finished files from project/ (what the student has after the edit)."""
    for n in names:
        shutil.copy(os.path.join(CH, "project", n), os.path.join(RUN, n))


def median_run(cmd, name, before=None, show=None):
    """Three runs. Keeps the output whose seconds are in the middle."""
    outs = []
    for _ in range(3):
        if before:
            before()
        outs.append(sh(cmd))
    sec = [float(re.search(r"\(([\d.]+)초\)", o)[1]) for o in outs]
    out = outs[sec.index(sorted(sec)[1])]
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as f:
        f.write(f"$ {show or cmd}\n{out}\n")
    print(name, sec)


def ask(name, user, q, day="", script="answer"):
    sh(f'uv run {script}.py {user} "{q}"' + (f" {day}" if day else ""), name)


HASH = '''from hashlib import sha256

for text in ("14일 안에 반품할 수 있어요", "7일 안에 반품할 수 있어요", "14일 안에 반품할 수 있어요"):
    print(sha256(text.encode()).hexdigest()[:24], text)
'''
RETURN = "산 물건 며칠 안에 반품할 수 있어요?"


def load():
    shutil.rmtree(RUN, ignore_errors=True)
    shutil.copytree(os.path.join(CH, "start"), RUN, ignore=shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache"))
    subprocess.run(["docker", "exec", BOX, "psql", "-U", "postgres", "-qc", "DROP TABLE IF EXISTS help_chunks, help_syncs"], check=True)
    sh('uv run python -c "from common import embed; embed([\'warm up\'])"')
    median_run("uv run load_all.py", "load")


def stale():
    take("docs/refund.md")
    sh("grep 신청할 docs/refund.md", "stale_doc")
    ask("stale_answer", "haneul", RETURN)
    psql("SELECT doc, no, left(content, 24) AS content FROM help_chunks WHERE doc = 'refund.md' ORDER BY no", "stale_rows")
    sh("uv run eval_rules.py", "eval_before")


def plan():
    os.remove(os.path.join(RUN, "docs/autumn-event.md"))
    sh("cp new/gift-wrap.md docs/")
    sh("uv run pytest -q 2>&1 | tail -4", "test_before", "uv run pytest -q")
    take("plan.py")
    sh("uv run pytest -q", "test_after")
    sh("uv run plan.py", "plan")
    sh("uv run check.py", "check_before")


def sync():
    sh("uv run sync.py", "sync")
    sh("uv run sync.py", "sync_again")
    ask("new_answer", "haneul", RETURN)


def hashes():
    """One letter changes the whole hash, and the same text gives the same hash."""
    with open(os.path.join(RUN, "try_hash.py"), "w", encoding="utf-8") as f:
        f.write(HASH)
    sh("uv run try_hash.py", "hash")
    os.remove(os.path.join(RUN, "try_hash.py"))


def fields():
    """Only the scope line of a document changes."""
    doc, code = os.path.join(RUN, "docs/gift-wrap.md"), os.path.join(RUN, "plan.py")
    text, plan_ = open(doc, encoding="utf-8").read(), open(code, encoding="utf-8").read()
    with open(doc, "w", encoding="utf-8") as f:
        f.write(text.replace("공개 범위: 고객", "공개 범위: 상담팀"))
    sh("uv run plan.py", "fields_all")
    with open(code, "w", encoding="utf-8") as f:
        f.write(plan_.replace('FIELDS = ("title", "scope", "starts_on", "ends_on", "hash")', 'FIELDS = ("hash",)').replace("title, scope, starts_on, ends_on, hash FROM", "hash FROM"))
    sh("uv run plan.py", "fields_hash")
    with open(code, "w", encoding="utf-8") as f:
        f.write(plan_)
    sh("uv run sync.py", "fields_sync")
    with open(doc, "w", encoding="utf-8") as f:
        f.write(text)
    sh("uv run sync.py")


def timing():
    """Embedding time of three ways to refresh the index: three rounds in turn, the middle value of each."""
    code = """
import time
from common import embed
from source import read_docs
docs = read_docs()
ways = {
    'all': list(docs.values()),
    'docs': [c for (d, n), c in docs.items() if d in ('refund.md', 'gift-wrap.md')],
    'chunks': [docs['refund.md', 1], docs['gift-wrap.md', 1], docs['gift-wrap.md', 2]],
}
took = {name: [] for name in ways}
embed(['warm up'])
for _ in range(3):
    for name, rows in ways.items():
        begin = time.perf_counter()
        embed([c['content'] for c in rows])
        took[name].append(time.perf_counter() - begin)
for name, rows in ways.items():
    print(name, len(rows), f'{sorted(took[name])[1]:.2f}', ' '.join(f'{t:.2f}' for t in took[name]))
"""
    with open(os.path.join(RUN, "_time.py"), "w") as f:
        f.write(code)
    sh("uv run _time.py", "timing")
    os.remove(os.path.join(RUN, "_time.py"))


def stop():
    sh("uv run try_stop.py each", "stop_each")
    sh("uv run plan.py", "stop_each_plan")
    ask("stop_each_search", "haneul", "환불 규정 알려 주세요", script="search")
    sh("uv run sync.py", "stop_each_sync")
    sh("uv run try_stop.py together", "stop_together")
    sh("uv run plan.py", "stop_together_plan")


def guard():
    move, back = "mv docs docs-moved", "mv docs-moved docs"
    sh(move)
    sh("uv run sync.py", "guard_none")
    ask("guard_none_answer", "haneul", RETURN)
    sh(back)
    sh("uv run sync.py", "guard_refill")
    take("sync.py")
    sh(move)
    sh("uv run sync.py", "guard")
    sh(back)
    sh("uv run sync.py", "guard_after")


def lock():
    hold = subprocess.Popen(["docker", "exec", BOX, "psql", "-U", "postgres", "-c", "SELECT pg_advisory_lock(233)", "-c", "SELECT pg_sleep(4)"], stdout=subprocess.DEVNULL)
    time.sleep(1.5)
    sh("uv run sync.py", "lock_busy")
    hold.wait()
    sh("uv run sync.py", "lock_free")


def dup():
    q = "상담 몇 시까지 해요?"
    ask("dup_before", "haneul", q, script="search")
    psql("SELECT left(hash, 8) AS hash, count(*), string_agg(doc || '#' || no, ', ' ORDER BY doc) AS place FROM help_chunks GROUP BY hash HAVING count(*) > 1", "dup_rows")


def scope():
    late = "배송이 늦어졌는데 보상해 주나요?"
    for tag in ("before", "after"):
        if tag == "after":
            take("search.py")
        ask(f"scope_{tag}", "haneul", late, "2026-12-31", "search")
        ask(f"fee_{tag}", "haneul", "배송비 얼마예요?", "2026-12-31")
        ask(f"abuse_{tag}", "haneul", "반품을 자주 하면 어떻게 되나요?", "2026-12-31")
    ask("fee_feb", "haneul", "배송비 얼마예요?", "2027-02-01")
    ask("scope_sori", "sori", late, "2026-12-31", "search")
    ask("dup_after", "haneul", "상담 몇 시까지 해요?", "2026-12-31", "search")
    sh("uv run try_late.py", "late")
    sh("uv run try_filter.py", "filter")


def leak():
    sh("uv run try_leak.py", "leak")


def model():
    sh("uv run sync.py mxbai-embed-large", "model_fill")
    psql("SELECT model, count(*) FROM help_chunks GROUP BY model ORDER BY model", "model_count")
    sh("uv run try_mix.py", "mix")
    psql("DELETE FROM help_chunks WHERE model = 'mxbai-embed-large'", "model_drop")


def check():
    sh("uv run check.py", "check_after")
    sh("uv run eval_rules.py", "eval_after")
    sh("uv run pytest -q", "test_project")
    sh("diff -r . " + os.path.join(CH, "project") + " -x new -x .venv -x __pycache__ -x .pytest_cache && echo same")
    psql("SELECT id, to_char(finished_at, 'HH24:MI:SS') AS time, summary FROM help_syncs ORDER BY id DESC LIMIT 3", "runs")


STEPS = [load, stale, plan, sync, hashes, fields, timing, stop, guard, lock, dup, scope, leak, model, check]
for step in STEPS:
    if len(sys.argv) == 1 or step.__name__ in sys.argv[1:]:
        print("=====", step.__name__, flush=True)
        step()
