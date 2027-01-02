"""170강 슬라이드에만 쓰는 출력을 실제로 받아요(README의 출력과 따로).

이 폴더에서 실행해요.

    uv run --with ollama tools/gen_slides_extra.py

170-04: 같은 짧은 질문을 (1) 규칙만, (2) 도구 설명 두 개를 붙여, (3) 도구 설명과 앞 대화 여섯 줄을 붙여 보내고
입력 토큰 수(prompt_eval_count)를 출력해요. 답 길이는 보지 않으니 num_predict=1로 한 토큰만 받아요.
결과는 tools/out/170-04.txt에만 저장해요. README의 출력(170-01~03)은 건드리지 않아요.
"""

from pathlib import Path

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
OUT = Path(__file__).resolve().parent / "out"
SYSTEM = "쇼핑몰 주문 도우미예요. 짧게 답해요."
QUESTION = {"role": "user", "content": "스프링노트 얼마예요?"}
TOOLS = [
    {"type": "function", "function": {
        "name": "get_price", "description": "상품 이름으로 가격을 알려 줘요.",
        "parameters": {"type": "object", "properties": {"product": {"type": "string", "description": "상품 이름, 예: 스프링노트"}}, "required": ["product"]}}},
    {"type": "function", "function": {
        "name": "get_order", "description": "주문 번호로 주문 내용과 상태를 알려 줘요.",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string", "description": "주문 번호, 예: O-12"}}, "required": ["order_id"]}}},
]
HISTORY = [
    {"role": "user", "content": "안녕하세요, 오늘 수령 창구 몇 시까지 해요?"},
    {"role": "assistant", "content": "오늘은 오후 9시까지 열어요."},
    {"role": "user", "content": "플라스틱 링도 있어요?"},
    {"role": "assistant", "content": "네, 스프링노트와 바인더를 플라스틱 링으로 바꿀 수 있어요."},
    {"role": "user", "content": "3만 원어치 사면 배송비 무료예요?"},
    {"role": "assistant", "content": "네, 30,000원부터는 배송비가 무료예요."},
]


def count(label: str, messages: list, tools: list | None = None) -> str:
    response = ollama.chat(model=MODEL, messages=messages, tools=tools,
                           options={"temperature": 0, "seed": 7, "num_predict": 1})
    return f"{label:<16} 입력 {response.prompt_eval_count:>4}토큰"


system = {"role": "system", "content": SYSTEM}
lines = [
    count("규칙 + 질문", [system, QUESTION]),
    count("+ 도구 설명 2개", [system, QUESTION], TOOLS),
    count("+ 앞 대화 6줄", [system, *HISTORY, QUESTION], TOOLS),
]
(OUT / "170-04.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
