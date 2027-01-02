import json
from pathlib import Path

import ollama
from pydantic import BaseModel

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data" / "replies.json").read_text(encoding="utf-8"))
JUDGE = """쇼핑몰 관리자의 리뷰 답글을 평가해요.
사과하는 말과 구체적으로 무엇을 고칠지가 모두 있으면 good은 true예요.
"더 노력할게요"처럼 무엇을 할지 없는 약속은 구체적이지 않아요."""


class Verdict(BaseModel):
    reason: str
    good: bool


agree = 0
for item in DATA:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": JUDGE}, {"role": "user", "content": item["reply"]}],
        format=Verdict.model_json_schema(),
        options={"temperature": 0, "seed": 7},
    )
    verdict = Verdict.model_validate_json(response.message.content)
    same = verdict.good == item["human"]
    agree += same
    mark = "같음" if same else "다름"
    print(f"{mark}  사람 {'O' if item['human'] else 'X'} 심판 {'O' if verdict.good else 'X'}  {item['reply']}")
    if not same:
        print(f"      심판의 이유: {verdict.reason}")

print(f"일치 {agree}/{len(DATA)}")
