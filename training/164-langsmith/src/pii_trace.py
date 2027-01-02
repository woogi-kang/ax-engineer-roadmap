from pathlib import Path

from langchain.chat_models import init_chat_model
from langsmith.anonymizer import create_anonymizer

from tracing import LocalTracer, save

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
hide_phone = create_anonymizer([{"pattern": r"010-\d{4}-\d{4}", "replace": "<전화번호>"}])

question = "내일 오후 2시에 스탬프 방문 수령을 예약하고 싶어요. 010-1234-5678로 연락 주세요."
for name, anonymizer in [("plain", None), ("hidden", hide_phone)]:
    tracer = LocalTracer(anonymizer=anonymizer)
    model.invoke([
        {"role": "system", "content": "당신은 '우리 문구'의 방문 수령 예약 도우미예요. 해요체로 한 문장만 답해요."},
        {"role": "user", "content": question},
    ], {"callbacks": [tracer]})
    path = Path(f"traces_{name}.jsonl")
    save(tracer, path)
    text = path.read_text(encoding="utf-8")
    print(f"== {path.name}: 전화번호 {text.count('010-1234-5678')}번, <전화번호> {text.count('<전화번호>')}번")
