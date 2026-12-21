from review_graph import graph

for update in graph.stream({"review": "주문하고 20분을 기다렸어요."}, stream_mode="updates"):
    for node, change in update.items():
        print(f"[{node}]", change)
