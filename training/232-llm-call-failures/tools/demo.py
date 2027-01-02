"""Runs every command of LLM API와 프롬프팅 7강 against start/model_server.py and saves what they printed to tools/out/*.txt.

Needs a Python with start/pyproject.toml's packages (uv sync). Takes about eight minutes; the last part needs Ollama:
  PYTHON=/path/to/.venv/bin/python python3 tools/demo.py            # all
  PYTHON=… python3 tools/demo.py limits ollama                      # only these
Timed runs are repeated three times and kept as <name>_1..3; gen.py shows the middle one."""

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
PY = os.environ["PYTHON"]
SHOWN = "/Users/haneul/practice/review-job"
ENV = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()} | {"PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1", "NO_COLOR": "1", "COLUMNS": "100"}
os.makedirs(OUT, exist_ok=True)
tmp = os.path.realpath(tempfile.mkdtemp())
work = os.path.join(tmp, "review-job")
shutil.copytree(os.path.join(CH, "project"), work, ignore=shutil.ignore_patterns("*.db", ".venv", "__pycache__", ".pytest_cache"))
server = None


def restart():
    global server
    stop()
    server = subprocess.Popen([PY, "model_server.py"], cwd=work, env=ENV)
    time.sleep(3)


def stop():
    if server:
        server.terminate()
        server.wait()


def save(name, shown, text):
    text = text.replace(os.path.dirname(os.path.dirname(PY)), SHOWN + "/.venv").replace(work, SHOWN)
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as f:
        f.write(f"$ {shown}\n{text.rstrip()}\n")
    print("==", name, "\n" + "\n".join(text.rstrip().split("\n")[-6:]), flush=True)


def run(name, script, env="", cut=None, args=()):
    """uv run <script>, with the environment variables a learner types in front. cut stops it with Ctrl+C after that many seconds."""
    extra = dict(kv.split("=", 1) for kv in env.split())
    cmd = [PY, "-m", "pytest"] if script == "pytest" else [PY, script]
    p = subprocess.Popen([*cmd, *args], cwd=work, env=ENV | extra, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if cut:
        time.sleep(cut)
        p.send_signal(signal.SIGINT)
    text = p.communicate()[0]
    save(name, " ".join(x for x in (env, "uv run", script, *args) if x), text)


def clean(*files):
    for f in files:
        if os.path.exists(os.path.join(work, f)):
            os.remove(os.path.join(work, f))


BINS = '''
import asyncio, json, random, time, httpx2, call
from ask import HEADERS, MODEL_URL, make_payload
reviews = [json.loads(l) for l in open("reviews.jsonl", encoding="utf-8")][:100]
async def go(wait):
    call.wait_time, at = wait, []
    async with httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS, timeout=call.TIMEOUT) as client:
        real = client.post
        async def post(*a, **k):
            at.append(time.monotonic())
            return await real(*a, **k)
        client.post = post
        await asyncio.gather(*(call.send(client, make_payload(r["text"])) for r in reviews), return_exceptions=True)
    bins = [0] * 24
    for t in at:
        bins[min(23, int((t - at[0]) * 2))] += 1
    await asyncio.sleep(2)
    return bins
async def main():
    same = await go(lambda n, after=0: after + 2 ** (n - 1))
    print(json.dumps({"same": same, "mixed": await go(lambda n, after=0: after + random.uniform(0, 2 ** (n - 1)))}))
asyncio.run(main())
'''


def rush():
    run("rush", "rush.py")


def errors():
    run("errors", "try_errors.py")


def timeouts():
    run("timeouts", "try_timeout.py")
    run("layers", "try_layers.py")


def herd():
    for k in "123":
        run("herd_" + k, "try_herd.py")
    p = subprocess.run([PY, "-c", BINS], cwd=work, env=ENV, capture_output=True, text=True)
    save("herd_bins", "0.5초마다 보낸 요청 수 (tools/demo.py)", p.stdout + p.stderr)


def limits():
    for k in "123":
        run("limits_" + k, "try_limits.py")


def answers():
    run("answers", "try_answers.py")


def classify():
    clean("results.db")
    run("wrong_key", "classify.py", "MODEL_KEY=wrong-key")
    run("stop", "classify.py", cut=7)
    run("resume", "classify.py")
    run("again", "classify.py")


def quotas():
    clean("usage.db")
    run("quota", "try_quota.py")


def tests():
    run("tests", "pytest")


def ollama():
    env = "MODEL_URL=http://127.0.0.1:11434/v1 MODEL=qwen3:4b-instruct-2507-q4_K_M MODEL_SECONDS=120 AT_ONCE=1"
    run("ollama", "classify.py", env, args=("5",))
    p = subprocess.run([PY, "-c", "import sqlite3; [print(*r) for r in sqlite3.connect('results.db').execute(\"SELECT review_id, status, label, reason, tokens FROM verdicts WHERE job LIKE '%qwen3%' ORDER BY 1\")]"], cwd=work, env=ENV, capture_output=True, text=True)
    save("ollama_rows", "results.db의 qwen3 답", p.stdout + p.stderr)


def versions():
    code = "import sys, sqlite3, importlib.metadata as m; print('Python', sys.version.split()[0]); print('SQLite', sqlite3.sqlite_version); [print(n, m.version(n)) for n in ('fastapi', 'uvicorn', 'httpx2', 'pydantic', 'pytest')]"
    p = subprocess.run([PY, "-c", code], capture_output=True, text=True, env=ENV)
    save("versions", "버전", p.stdout)


ALL = [rush, errors, timeouts, herd, limits, answers, classify, quotas, tests, versions, ollama]
want = sys.argv[1:]
try:
    for step in ALL:
        if not want or step.__name__ in want:
            restart()
            step()
finally:
    stop()
    shutil.rmtree(tmp)
