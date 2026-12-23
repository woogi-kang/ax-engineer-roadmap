"""로컬 LLM 과목(180~187)의 터미널 출력을 실제로 실행해 tools/out에 담는 공용 도구예요.

    from ollama_capture import Capture
    c = Capture(__file__)
    c.sh("180-01", "ollama --version")

- 명령은 강의에 적은 글자 그대로 넘겨요. OLLAMA_HOST를 정해 두면 시험용 서버(예: 127.0.0.1:11555)로 실행하고,
  localhost:11434가 들어 있는 curl 명령도 그 주소로 바꿔 실행해요. 저장하는 글에는 11434로 적어요.
- 회전 표시와 화면 제어 문자는 지우고, 홈 폴더 경로는 ~로 바꿔요.
"""
import os
import re
import subprocess
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|[\u2800-\u28ff]")
HOST = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434").replace("http://", "")
NOISE = ("UV_NATIVE_TLS", "VIRTUAL_ENV")


def clean(text):
    text = ANSI.sub("", text.replace("\r\n", "\n"))
    lines = [line.split("\r")[-1].rstrip() for line in text.splitlines()]
    text = "\n".join(lines).strip("\n")
    return text.replace(str(Path.home()), "~").replace(HOST, "localhost:11434")


class Capture:
    def __init__(self, script):
        self.here = Path(script).resolve().parent
        self.out = self.here / "out"
        self.out.mkdir(exist_ok=True)

    def save(self, case_id, text):
        (self.out / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
        print(f"== {case_id}\n{text}\n", flush=True)
        return text

    def raw(self, cmd, cwd=None, timeout=170, stdin=None):
        env = {k: v for k, v in os.environ.items() if k not in NOISE}
        real = cmd.replace("localhost:11434", HOST)
        done = subprocess.run(real, shell=True, capture_output=True, text=True, env=env, cwd=cwd, timeout=timeout,
                              input=stdin if stdin is not None else "")
        return clean(done.stdout + done.stderr)

    def sh(self, case_id, cmd, keep=None, last=None, **kw):
        """keep: 이 글자가 든 줄만 남겨요. last: 마지막 몇 줄만 남겨요."""
        text = self.raw(cmd, **kw)
        if keep:
            text = "\n".join(line for line in text.splitlines() if any(k in line for k in keep))
        if last:
            text = "\n".join([line for line in text.splitlines() if line.strip()][-last:])
        return self.save(case_id, text)
