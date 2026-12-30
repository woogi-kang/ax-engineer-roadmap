"""정전처럼 프로그램을 갑자기 꺼요. 코드는 읽지 않아도 돼요.

쓰기: uv run crash.py fastapi       쇼핑몰 서버를 꺼요
      uv run crash.py worker.py     작업자를 꺼요
Ctrl+C는 하던 일을 정리할 틈을 주지만, 이 파일은 틈을 주지 않아요. 이 폴더에서 켠 프로그램만 찾아요.
"""

import json
import os
import signal
import subprocess
import sys

name = sys.argv[1]
if sys.platform == "win32":
    ask = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,CommandLine | ConvertTo-Json"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True).stdout
    rows = json.loads(out.decode("utf-8-sig", errors="replace"))
    programs = [(r["ProcessId"], r["ParentProcessId"], r["CommandLine"] or "") for r in rows]
else:
    out = subprocess.run(["ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True).stdout
    rows = [line.split(None, 2) for line in out.splitlines()]
    programs = [(int(r[0]), int(r[1]), r[2]) for r in rows if len(r) == 3]

found = [pid for pid, _, command in programs if sys.prefix in command and name in command and pid != os.getpid()]
for pid in found:
    found += [child for child, parent, _ in programs if parent == pid and child not in found]
for pid in found:
    try:
        os.kill(pid, signal.SIGTERM if sys.platform == "win32" else signal.SIGKILL)
    except OSError:
        pass
print(f"{name}를 갑자기 껐어요" if found else f"켜져 있는 {name}를 못 찾았어요")
