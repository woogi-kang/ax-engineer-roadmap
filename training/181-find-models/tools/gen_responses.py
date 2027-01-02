"""181강의 터미널 출력을 실제로 받아요. 결과는 tools/out/181-NN.txt에 저장돼요. 실행: python3 tools/gen_responses.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture  # noqa: E402

c = Capture(__file__)
Q8, Q4 = "hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0", "hf.co/unsloth/Qwen3-0.6B-GGUF:Q4_K_M"
M = "qwen3:4b-instruct-2507-q4_K_M"
c.sh("181-01", f"ollama show {M}")
c.sh("181-02", f"ollama pull {Q8}", last=3)
c.sh("181-03", f"ollama run {Q8} --think=false '라떼를 한 문장으로 소개해 주세요.'")
c.sh("181-04", f"ollama show {Q8}")
c.sh("181-05", f"ollama show {M} --license | head -3")
c.sh("181-06", "ollama pull hf.co/Qwen/Qwen3-0.6B-GGUF:Q9_9", last=1)
c.sh("181-07", "ollama pull hf.co/Qwen/Qwen3-0.6B", last=1)
c.sh("181-08", "ollama pull hf.co/google/gemma-3-1b-it-qat-q4_0-gguf", last=1)
c.sh("181-09", "ollama ls", keep=["NAME", "Qwen3-0.6B"])
