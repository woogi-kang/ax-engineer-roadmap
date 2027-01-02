import ollama

from guard import mask_pii

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
SYSTEM = "쇼핑몰 수령 예약 문의에 두 문장으로 답해요. 고객 연락처는 되풀이하지 않아요."

message = "토요일 2시에 상품 4개를 찾으러 가고 싶어요. 연락처는 010-1234-5678, 메일은 minji@example.com이에요."
masked = mask_pii(message)
print("원문:  ", message)
print("보낸 글:", masked)

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": masked}],
    options={"temperature": 0, "seed": 7},
)
print("답:    ", response.message.content)
