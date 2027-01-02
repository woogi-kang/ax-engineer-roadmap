"""143강 README에 넣는 출력을 실제로 실행해서 만들어요.

    uv run --with ollama --with pydantic tools/gen_responses.py

결과는 tools/out/143-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


done = subprocess.run([sys.executable, "evaluate.py"], capture_output=True, text=True, cwd=SRC)
full = (done.stdout + done.stderr).strip()
save("143-01", full)

lines = full.splitlines()
a_start = lines.index("===== A안 =====")
b_start = lines.index("===== B안 =====")
a_lines = lines[a_start + 1:b_start]
b_lines = lines[b_start + 1:]
save("143-02", "\n".join(l for l in a_lines if l.startswith("X ")) or "(A안이 틀린 문장이 없어요)")

# 평가셋의 마지막 두 문장이 인젝션 문장이에요.
a_rows = [l for l in a_lines if l[:2] in ("O ", "X ")]
b_rows = [l for l in b_lines if l[:2] in ("O ", "X ")]
save("143-03", "A안\n" + "\n".join(a_rows[-2:]) + "\nB안\n" + "\n".join(b_rows[-2:]))

sys.path.insert(0, str(SRC))
from evaluate import Verdict  # noqa: E402
from pydantic import ValidationError  # noqa: E402

try:
    Verdict.model_validate_json('{"label": "긍정", "reason": "종이"}')
except ValidationError as error:
    first = str(error).splitlines()
    save("143-04", "`" + " ".join(first[:3]).strip() + "`")
