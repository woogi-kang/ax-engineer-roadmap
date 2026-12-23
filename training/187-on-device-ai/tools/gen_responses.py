"""187강의 터미널 출력과 화면을 실제로 받아요. 결과는 tools/out/에 담겨요.

    OLLAMA_HOST=127.0.0.1:11434 NODE_PATH=../site/node_modules python3 tools/gen_responses.py 실습폴더

실습폴더는 uv init --no-package --python 3.13 on-device 와 uv add "fastapi[standard]" ollama 를 마친 폴더예요.
8000과 8766 포트가 비어 있어야 해요. 켠 서버는 이 스크립트가 끝나면서 멈춰요.
"""
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture, clean  # noqa: E402

c = Capture(__file__)
SRC = c.here.parent / "src"
LAB = Path(sys.argv[1]).resolve()
shutil.copy(SRC / "server.py", LAB)
shutil.copytree(SRC / "static", LAB / "static", dirs_exist_ok=True)


def serve(port, env=None):
    log = open(LAB / f"server-{port}.log", "w")
    cmd = ["uv", "run", "fastapi", "dev", "server.py"] + (["--port", str(port)] if port != 8000 else [])
    proc = subprocess.Popen(cmd, cwd=LAB, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                            env={**{k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}, "NO_COLOR": "1", **(env or {})})
    for _ in range(90):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2)
            return proc
        except OSError:
            time.sleep(1)
    os.killpg(proc.pid, signal.SIGTERM)
    raise SystemExit((LAB / f"server-{port}.log").read_text())


def shots(port, *names):
    print(subprocess.run(["node", str(c.here / "shots.cjs"), f"http://127.0.0.1:{port}", *names], check=True, capture_output=True, text=True).stdout)


# 읽기만 하는 Swift 코드도 macOS 26 이상과 Xcode가 있으면 실제로 컴파일해서 돌려 봐요
c.sh("187-06", f"xcrun swiftc -target arm64-apple-macos26.0 {SRC / 'apple.swift'} -o {LAB / 'apple'} && {LAB / 'apple'}")
good = bad = None
try:
    good = serve(8000)
    time.sleep(1)
    c.save("187-01", clean((LAB / "server-8000.log").read_text()).replace(str(LAB), "~/practice/on-device"))
    c.sh("187-02", """curl -s http://127.0.0.1:8000/classify -H "Content-Type: application/json" -d '{"text": "주문한 원두가 아직 안 왔어요"}'""")
    c.sh("187-03", """curl -s http://127.0.0.1:8000/classify -H "Content-Type: application/json" -d '{"text": "같은 금액이 두 번 빠져나갔어요"}'""")
    c.sh("187-04", """curl -s http://127.0.0.1:8000/classify -H "Content-Type: application/json" -d '{"message": "환불해 주세요"}'""")
    shots(8000, "none", "available", "unavailable", "downloadable", "file", "languages")
    bad = serve(8766, {"OLLAMA_HOST": "127.0.0.1:11999"})
    c.sh("187-05", """curl -s http://127.0.0.1:8766/classify -H "Content-Type: application/json" -d '{"text": "주문한 원두가 아직 안 왔어요"}'""")
    shots(8766, "error")
finally:
    for proc in (good, bad):
        if proc:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(30)
