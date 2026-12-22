from langgraph.checkpoint.memory import InMemorySaver

from reply_graph import build

graph = build(InMemorySaver())
saved = graph.get_state({"configurable": {"thread_id": "review-1"}})
print("values:", saved.values)
print("next:", saved.next)
