from typing import Literal

import ollama
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
RULES = """손님 문의를 읽고 분류 하나를 골라요.
- 배송: 배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실
- 교환: 받은 물건을 다른 물건이나 새 물건으로 바꾸고 싶음
- 결제: 결제 오류, 이중 결제, 환불, 영수증, 할인과 쿠폰
- 기타: 위 셋에 해당하지 않는 문의"""


class Question(BaseModel):
    text: str


class Answer(BaseModel):
    label: Literal["배송", "교환", "결제", "기타"]


app = FastAPI()


@app.post("/classify")
def classify(question: Question):
    try:
        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": RULES},
                {"role": "user", "content": question.text},
            ],
            format=Answer.model_json_schema(),
            options={"temperature": 0, "num_ctx": 4096},
        )
    except ConnectionError:
        raise HTTPException(status_code=503, detail="Ollama 서버가 꺼져 있어요")
    return Answer.model_validate_json(response.message.content)


app.mount("/", StaticFiles(directory="static", html=True))
