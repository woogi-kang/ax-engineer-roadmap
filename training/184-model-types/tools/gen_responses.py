"""184강의 출력을 실제로 받아요. 결과는 tools/out/184-NN.txt에 담겨요. 실행: python3 tools/gen_responses.py [번호 …]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture  # noqa: E402

c = Capture(__file__)
ONLY = sys.argv[1:]
SRC = str(c.here.parent / "src")
UV = "uv run --no-project --python 3.13 --with ollama==0.6.5 --with pydantic python "
QW = "qwen3:4b-instruct-2507-q4_K_M"
JOBS = [
    ("184-01", f"ollama run {QW} './img/receipt_shop.png 합계가 얼마예요?'", {}),
    ("184-02", "ollama show qwen3.5:2b", {}),
    ("184-03", "ollama run qwen3.5:2b --think=false './img/receipt_shop.png 합계가 얼마예요? 한 문장으로 답해 주세요.'", {}),
    ("184-04", UV + "receipt.py img/receipt_shop.png", {}),
    ("184-05", UV + "receipt.py img/receipt_refund.png", {}),
    ("184-06", "ollama show qwen3-embedding:0.6b", {}),
    ("184-07", "ollama run qwen3-embedding:0.6b '스프링노트' | cut -c1-120", {}),
    ("184-08", "ollama run qwen3.5:2b --think=false './img/receipt_shope.png 합계가 얼마예요? 한 문장으로 답해 주세요.'", {}),
    ("184-10", UV + "receipt.py img/receipt_wrong.png", {}),
    ("184-11", UV + "-c 'from receipt import read_receipt; print(read_receipt(\"img/receipt_shop.png\").model_dump_json())'", {}),
    ("184-12", UV + "-c 'from receipt import read_receipt; print(read_receipt(\"img/receipt_refund.png\").model_dump_json())'", {}),
    ("184-13", UV + "-c 'from receipt import read_receipt; print(read_receipt(\"img/receipt_wrong.png\").model_dump_json())'", {}),
    ("184-14", UV + "receipt.py img/receipt_shope.png 2>&1 | tail -1", {}),
    ("184-16", UV + "names.py", {}),
    ("184-15", "ollama show d3:2b", {"keep": ["decision", "vision"]}),
    ("184-09", f"ollama show {QW}", {"keep": ["tools", "completion", "thinking", "vision"]}),
]
for case_id, cmd, kw in JOBS:
    if not ONLY or case_id in ONLY:
        c.sh(case_id, cmd, cwd=SRC, **kw)
