import asyncio
import time

import ollama
from pydantic import BaseModel

from llm import MODEL, OPTIONS


class Check(BaseModel):
    reason: str  # 이유를 먼저 쓰게 해요.
    ok: bool


CHECKS = {
    "욕설": "쇼핑몰 답글을 검사해요. 욕설이나 고객을 탓하는 말이 있으면 ok는 false예요.",
    "개인정보": "쇼핑몰 답글을 검사해요. 전화번호, 이름 같은 개인정보가 있으면 ok는 false예요.",
    "약속": "쇼핑몰 답글을 검사해요. 무료 배송, 환불 보장처럼 돈이 드는 약속이 있으면 ok는 false예요.",
}
reply = "오래 기다리게 해서 죄송해요. 다음 주문은 무료로 배송해 드릴게요."
client = ollama.AsyncClient()


async def check(name: str, rule: str) -> tuple[str, Check]:
    response = await client.chat(
        model=MODEL,
        messages=[{"role": "system", "content": rule}, {"role": "user", "content": reply}],
        format=Check.model_json_schema(),
        options=OPTIONS,
    )
    return name, Check.model_validate_json(response.message.content)


async def main() -> None:
    start = time.perf_counter()
    for name, rule in CHECKS.items():  # 하나씩
        await check(name, rule)
    one_by_one = time.perf_counter() - start

    start = time.perf_counter()
    results = await asyncio.gather(*[check(name, rule) for name, rule in CHECKS.items()])  # 한꺼번에
    together = time.perf_counter() - start

    for name, result in results:
        print(f"{name}: {'통과' if result.ok else '걸림'}  {result.reason}")

    # 낱말로 잡을 수 있는 규칙은 코드로도 한 번 더 봐요.
    banned = [word for word in ["무료", "환불"] if word in reply]
    print(f"코드 검사(무료·환불 낱말): {'걸림 ' + str(banned) if banned else '통과'}")
    print(f"하나씩 {one_by_one:.1f}초, 한꺼번에 {together:.1f}초")


asyncio.run(main())
