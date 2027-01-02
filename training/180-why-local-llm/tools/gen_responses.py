"""180강의 터미널 출력을 실제로 받아요. 결과는 tools/out/180-NN.txt에 저장돼요.

    python3 tools/gen_responses.py            # 서버가 켜져 있을 때
    python3 tools/gen_responses.py offline    # 외부 연결을 막은 서버에 질문할 때(README의 강사용 절)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture  # noqa: E402

c = Capture(__file__)
M = "qwen3:4b-instruct-2507-q4_K_M"
NOTICE = f'ollama run {M} "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."'
if "offline" in sys.argv:
    c.sh("180-06", "curl -sS -m 5 -I https://ollama.com")
    c.sh("180-07", NOTICE)
    c.sh("180-08", "ollama pull qwen3:0.6b", last=1)
    c.sh("180-09", "ollama run gpt-oss:20b-cloud 안녕", last=1)
else:
    c.sh("180-01", "ollama --version")
    c.sh("180-02", f"ollama pull {M}", last=3)
    c.sh("180-03", NOTICE)
    c.sh("180-04", "ollama ls", keep=["NAME", M])
    c.sh("180-05", "ollama ps")
    c.sh("180-10", f"ollama run {M} --verbose '내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요.'")
    c.sh("180-11", f"OLLAMA_HOST=127.0.0.1:11999 ollama run {M} 안녕")
    c.sh("180-12", "ollama run qwen3:4c 안녕", last=1)
    c.sh("180-13", f"ollama stop {M}; sleep 1; ollama ps")
    c.sh("180-14", "ollama rm qwen3:4c")
