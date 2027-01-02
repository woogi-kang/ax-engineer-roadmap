from typing import Literal

import ollama
from pydantic import BaseModel, ValidationError

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
SYSTEM = """문구 쇼핑몰의 단체 주문 글을 셋 중 하나로 나눠요. 오늘은 2026-03-10 화요일이에요.
- 사람: 합쳐서 30개가 넘거나, 알레르기나 피해야 하는 소재 이야기가 있거나, 스탬프를 이틀 전보다 늦게 주문하거나, 변경·취소·불만이에요.
- 되묻기: 상품과 개수, 날짜, 시각, 받는 방법 가운데 빠진 것이 있어요.
- 접수: 모두 적혀 있어요.

글: 4월 2일 오전 11시에 가위 8개 가지러 갈게요.
답: {"reason": "상품과 개수, 날짜, 시각, 받는 방법이 모두 있음", "verdict": "접수"}
글: 테이프 12개 퀵 되나요? 다음 달 5일이에요.
답: {"reason": "시각이 없음", "verdict": "되묻기"}
글: 지난주에 맞춘 명찰 취소할게요.
답: {"reason": "취소", "verdict": "사람"}"""


class Verdict(BaseModel):
    reason: str  # 이유를 먼저 쓰게 해요
    verdict: Literal["접수", "되묻기", "사람"]


def by_model(text: str) -> str:
    """모델이 규칙을 읽고 판정까지 해요."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"글: {text}\n답:"}],
        format=Verdict.model_json_schema(),
        options={"temperature": 0, "seed": 7, "num_predict": 200},
    )
    try:
        return Verdict.model_validate_json(response.message.content).verdict
    except ValidationError:
        return "검사 실패"
