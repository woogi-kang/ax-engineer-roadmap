from review_graph import graph
from tracing import LocalTracer, show

tracer = LocalTracer()
for review in ["상담원이 친절해요!", "주문하고 일주일을 기다렸어요."]:
    graph.invoke({"review": review}, {"callbacks": [tracer]})

for n, trace in enumerate(tracer.traces, start=1):
    print(f"== 실행 기록 {n}: {trace.inputs['review']}")
    show(trace)
    print()
