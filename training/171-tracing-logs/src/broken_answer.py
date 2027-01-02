"""깨진 답이 왔을 때 구간에 무엇이 남는지 봐요. 모델은 호출하지 않아요."""

from rag import Answer
from telemetry import exporter, tracer
from traced_rag import parse

BROKEN = '{"answer": "010-1234-5678로 연락드릴게요"}'  # sources가 빠진 답이에요

for name, read in [("Answer.model_validate_json()", Answer.model_validate_json), ("parse()", parse)]:
    print("==", name)
    try:
        with tracer.start_as_current_span("validate"):
            read(BROKEN)
    except ValueError:  # pydantic의 ValidationError도 ValueError예요
        span = exporter.spans[-1]
        print(span.status.description)
        saved = str(dict(span.events[0].attributes))
        print("전화번호가 구간에 남았어요" if "010-1234-5678" in saved else "전화번호가 구간에 없어요")
    print()
