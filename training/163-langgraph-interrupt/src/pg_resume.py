from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command

from reply_graph import build

DB = "postgresql://postgres:cafe1234@localhost:5432/postgres"
config = {"configurable": {"thread_id": "review-42"}}

with PostgresSaver.from_conn_string(DB) as saver:
    graph = build(saver)
    saved = graph.get_state(config)
    print("DB에서 꺼낸 상태:", saved.values["review"], "/", saved.next)

    result = graph.invoke(Command(resume={"action": "approve"}), config)
    print("승인 뒤 다음 노드:", graph.get_state(config).next)
    print("게시한 답글:", result["reply"])
