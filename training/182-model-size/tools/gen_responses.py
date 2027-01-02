"""182강의 터미널 출력을 실제로 받아요. 결과는 tools/out/182-NN.txt에 담겨요.

    python3 tools/gen_responses.py          # memory.py, num_ctx별 메모리
    python3 tools/gen_responses.py quant    # 같은 모델의 Q4와 Q8
    python3 tools/gen_responses.py talk     # 대화 화면의 /set parameter
    python3 tools/gen_responses.py talk8192 # 8192로 바꿔 물은 뒤의 ollama ps
    python3 tools/gen_responses.py long     # 긴 회의록의 첫 안건을 컨텍스트 4096토큰과 16384토큰에서 묻기
"""
import fcntl
import json
import os
import pty
import re
import select
import struct
import sys
import termios
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture, clean  # noqa: E402

c = Capture(__file__)
SRC = str(c.here.parent / "src")
M = "qwen3:4b-instruct-2507-q4_K_M"
Q8, Q4 = "hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0", "hf.co/unsloth/Qwen3-0.6B-GGUF:Q4_K_M"


def talk(cmd, lines):
    """대화 화면(>>>)은 진짜 터미널에서만 열려서 가짜 터미널(pty)로 쳐요"""
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp("/bin/sh", ["/bin/sh", "-c", cmd])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 160, 0, 0))
    time.sleep(1)
    got = b""
    for line in lines + [None]:
        end = time.time() + 6
        while time.time() < end:
            if select.select([fd], [], [], 0.7)[0]:
                try:
                    got += os.read(fd, 65536)
                except OSError:
                    break
            elif b">>>" in got:
                break
        if line:
            os.write(fd, line.encode() + b"\r")
            time.sleep(0.5)
    os.waitpid(pid, 0)
    text = clean(got.decode(errors="ignore"))
    text = text[text.find(">>>"):].replace("Send a message (/? for help)", "")
    return re.sub(r"\n{2,}", "\n", text).strip()


def load(model, ctx):
    body = json.dumps({"model": model, "prompt": "", "options": {"num_ctx": ctx}})
    c.raw(f"curl -s localhost:11434/api/generate -d '{body}'")
    return c.raw("ollama ps")


if "quant" in sys.argv:
    c.sh("182-05", "ollama ls", keep=["NAME", "Qwen3-0.6B"])
    ask = "'수령 창구는 월요일에 쉬고, 화요일부터 일요일까지 오전 10시에 열어요. 월요일에 가도 되나요? 한 문장으로 답해 주세요.'"
    for k, m in (("182-06", Q4), ("182-07", Q8), ("182-08", M)):
        think = " --think=false" if m != M else ""
        c.sh(k, f"ollama run {m}{think} --verbose {ask}")
elif "talk" in sys.argv:  # talk-only
    c.save("182-04", talk(f"ollama run {M}", ["/set parameter num_ctx 8192", "/show parameters", "/bye"]))
elif "talk8192" in sys.argv:  # 대화 화면에서 8192로 바꿔 한 번 묻고 나온 뒤의 ps
    talk(f"ollama run {M}", ["/set parameter num_ctx 8192", "안녕", "/bye"])
    c.sh("182-09", "ollama ps")
elif "long" in sys.argv:
    minutes = ["회의록", "1번 안건: 겨울 상품 이름을 눈꽃노트로 정했다."]
    minutes += [f"{i}번 안건: {i}번 창고의 연필 재고를 세었고 {i * 3}개가 남아 다음 주에 다시 세기로 했다." for i in range(2, 220)]
    minutes += ["", "질문: 1번 안건에서 정한 상품 이름은 무엇인가요? 한 문장으로 답해 주세요."]
    text = "\n".join(minutes)

    def ask(path, ctx, **body):
        body = {"model": M, "stream": False, "options": {"num_ctx": ctx}, **body}
        req = urllib.request.Request(f"http://{os.environ.get('OLLAMA_HOST', '127.0.0.1:11434')}{path}", json.dumps(body).encode())
        try:
            r = json.load(urllib.request.urlopen(req, timeout=100))
        except urllib.error.HTTPError as err:
            return json.load(err)["error"]
        return f"읽은 조각 {r['prompt_eval_count']}개 | {(r.get('response') or r['message']['content']).strip()}"

    # 명령에 글을 붙여 한 번 묻기(ollama run 모델 "글")는 /api/generate, 대화 화면은 /api/chat을 써요
    once = [f"{ctx}토큰 | {ask('/api/generate', ctx, prompt=text)}" for ctx in (4096, 16384)]
    c.save("182-10", "\n".join(once))
    c.save("182-11", ask("/api/chat", 4096, messages=[{"role": "user", "content": text}]))
else:
    c.sh("182-01", "python3 memory.py", cwd=SRC)
    for k, ctx in (("182-02", 4096), ("182-03", 16384)):
        c.save(k, load(M, ctx))
