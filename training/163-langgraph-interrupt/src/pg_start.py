from langgraph.checkpoint.postgres import PostgresSaver

from reply_graph import build

DB = "postgresql://postgres:shop1234@localhost:5432/postgres"
config = {"configurable": {"thread_id": "review-42"}}

with PostgresSaver.from_conn_string(DB) as saver:
    saver.setup()  # 저장용 테이블을 처음 한 번 만들어요. 이미 있으면 그대로 둬요.
    graph = build(saver)
    result = graph.invoke({"review": "주문하고 일주일을 기다렸어요."}, config)
    print("멈춤:", result["__interrupt__"][0].value["draft"])
    print("프로그램을 끝내요. 승인은 나중에 pg_resume.py로 해요.")
