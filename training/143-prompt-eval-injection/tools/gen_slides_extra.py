"""143강 슬라이드에만 쓰는 실제 출력을 받아요. README의 출력(gen_responses.py)과 따로 둬서 그 결과를 덮지 않아요.

    uv run --with ollama --with pydantic tools/gen_slides_extra.py

- 143-05: src/reply.py를 실행한 출력 그대로예요. README 실습 6과 19쪽이 함께 써요.
  이미 있으면 건너뛰어요. 다시 받으려면 파일을 지우고 실행해요.
- 143-06: src/inject.py의 리뷰를 넣어 만든 프롬프트의 [자료] 부분이에요. 모델은 호출하지 않아요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))
from evaluate import prompt_b  # noqa: E402
from inject import REVIEW as INJECT, clean  # noqa: E402

if not (OUT / "143-05.txt").exists():
    done = subprocess.run([sys.executable, "reply.py"], capture_output=True, text=True, cwd=HERE.parent / "src", check=True)
    (OUT / "143-05.txt").write_text(done.stdout, encoding="utf-8")
    print("저장 143-05")

parts = [prompt_b(r).split("[자료]")[1].strip() for r in (INJECT, clean(INJECT))]
(OUT / "143-06.txt").write_text("\n---\n".join(parts) + "\n", encoding="utf-8")
print("저장 143-06")
