"""LangSmith 대신 내 컴퓨터가 기록을 받아서, 무슨 글자가 나가는지 세어 봐요. 계정과 키가 없어도 돼요."""
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8899
sent = []


class Receiver(BaseHTTPRequestHandler):
    """LangSmith인 척하고, 받은 글자를 sent에 모아요."""

    def answer(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b"{}")

    def do_GET(self) -> None:
        self.answer()

    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers["Content-Length"]))
        sent.append(body.decode("utf-8", errors="replace"))
        self.answer()

    def log_message(self, *args) -> None:
        pass


# 이 프로그램 안에서만 켜요. 주소가 내 컴퓨터라서 아무것도 밖으로 나가지 않아요.
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_ENDPOINT"] = f"http://127.0.0.1:{PORT}"
os.environ["LANGSMITH_API_KEY"] = "practice"
os.environ["LANGSMITH_DISABLE_RUN_COMPRESSION"] = "true"  # 받은 글자를 바로 읽으려고 압축을 꺼요.

from langchain_core.tracers.langchain import wait_for_all_tracers  # noqa: E402

from pii_langsmith import MESSAGES, ask_hidden, hide_phone, model  # noqa: E402
from tracing import LocalTracer  # noqa: E402


def report(title: str) -> None:
    text = "".join(sent)
    print(f"{title}: 전화번호 {text.count('010-1234-5678')}번, <전화번호> {text.count('<전화번호>')}번")
    sent.clear()


server = HTTPServer(("127.0.0.1", PORT), Receiver)
threading.Thread(target=server.serve_forever, daemon=True).start()

model.invoke(MESSAGES, {"callbacks": [LocalTracer(anonymizer=hide_phone)]})
wait_for_all_tracers()
report("환경 변수로 저절로 붙은 기록기가 보낸 것")

ask_hidden()
wait_for_all_tracers()
report("가리는 클라이언트가 보낸 것")
