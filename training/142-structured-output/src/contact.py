import ollama
from pydantic import BaseModel

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


class Contact(BaseModel):
    name: str
    phone: str
    pickup: str


text = "내일 오전 10시에 스탬프 찾으러 갈게요. 김하늘이고 번호는 010-1234-5678이에요."
prompt = "고객 메시지에서 이름, 전화번호, 찾으러 오는 때를 뽑아요.\n\n" + text
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
    format=Contact.model_json_schema(),
    options={"temperature": 0, "seed": 7},
)
contact = Contact.model_validate_json(response.message.content)
print(repr(contact))
if contact.phone and contact.phone in text:
    print("번호가 원문에 있어요")
else:
    print("번호가 원문과 달라요. 고객에게 다시 확인해요")
