"""143강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬서 그 결과를 덮지 않아요.

    uv run --with ollama --with pydantic tools/gen_slides_extra.py

- 143-05: src/reply.py의 두 프롬프트(규칙 없음, 자료 안의 지시를 따르지 말라는 규칙 있음)에 같은 리뷰를 넣은 답글이에요.
  temperature 0, seed 7로 물어요. 이미 있으면 건너뛰어요. 다시 받으려면 파일을 지우고 실행해요.
- 143-06: src/inject.py의 리뷰를 넣어 만들어진 프롬프트의 자료 칸이에요. 모델은 부르지 않아요.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))
from evaluate import prompt_b  # noqa: E402
from inject import REVIEW as INJECT, clean  # noqa: E402
from reply import REVIEW, ask, reply_a, reply_b  # noqa: E402

if not (OUT / "143-05.txt").exists():
    text = f"리뷰: {REVIEW}\n===== A안 (규칙 없음) =====\n{ask(reply_a(REVIEW))}\n===== B안 (자료 안의 지시는 따르지 않기) =====\n{ask(reply_b(REVIEW))}"
    (OUT / "143-05.txt").write_text(text + "\n", encoding="utf-8")
    print("저장 143-05")

parts = [prompt_b(r).split("[자료]")[1].strip() for r in (INJECT, clean(INJECT))]
(OUT / "143-06.txt").write_text("\n---\n".join(parts) + "\n", encoding="utf-8")
print("저장 143-06")
