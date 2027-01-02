"""택배사 세 곳을 대신해 배송비를 응답하는 연습용 서버예요. 코드는 읽지 않아도 돼요.

실행: uv run fee_server.py        세 곳 모두 1초 뒤에 응답해요
      uv run fee_server.py 10     새벽배송만 10초 뒤에 응답해요
종료: Ctrl+C
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FEES = {"/quick": ("빠른배송", 3500), "/town": ("동네배송", 3000), "/dawn": ("새벽배송", 2500)}
DAWN_WAIT = float(sys.argv[1]) if len(sys.argv) > 1 else 1


class FeeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in FEES:
            self.answer(404, {"detail": "없는 택배사예요"})
            return
        time.sleep(DAWN_WAIT if self.path == "/dawn" else 1)
        company, fee = FEES[self.path]
        self.answer(200, {"company": company, "fee": fee})

    def answer(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except ConnectionError:
            pass


class FeeServer(ThreadingHTTPServer):
    request_queue_size = 200


if __name__ == "__main__":
    print("배송비 서버를 켰어요. http://127.0.0.1:9000", flush=True)
    try:
        FeeServer(("127.0.0.1", 9000), FeeHandler).serve_forever()
    except KeyboardInterrupt:
        print("배송비 서버를 껐어요")
