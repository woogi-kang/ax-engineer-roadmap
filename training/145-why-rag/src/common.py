from pathlib import Path

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
MANUAL = Path(__file__).resolve().parent.parent / "data" / "manual"


def load_manual() -> dict[str, str]:
    """매뉴얼 폴더의 .md 파일을 {파일 이름: 내용}으로 읽어요."""
    docs = {}
    for path in sorted(MANUAL.glob("*.md")):
        docs[path.name] = path.read_text(encoding="utf-8")
    return docs


def ask(prompt: str) -> tuple[str, int]:
    """프롬프트를 보내고, 답과 모델이 읽은 토큰 수를 함께 받아요."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip(), response.prompt_eval_count
