"""수업에서 메일 회사 역할을 하는 연습용 서버예요. 코드는 읽지 않아도 돼요.

사용법: uv run mail_server.py       2초 동안 메일을 만들어 보내고, 1초 뒤에 응답해요
        uv run mail_server.py 8     메일을 보낸 뒤 6초가 더 지나야 응답해요
메일을 만드는 2초 사이에 연결이 끊기면 보내지 않아요. Idempotency-Key가 같은 요청은 메일을 한 번만 보내요.
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from select import select


def show(line):
    # 줄바꿈까지 한 번에 써서, 메일 여러 통을 함께 처리해도 출력이 섞이지 않아요
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 3
sent = set()


class Mail(BaseHTTPRequestHandler):
    def do_POST(self):
        text = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["text"]
        key = self.headers["Idempotency-Key"]
        if key and key in sent:
            show(f"이미 보낸 메일이에요: {text}")
        elif select([self.connection], [], [], 2)[0]:
            show(f"연결이 끊겨서 보내지 않았어요: {text}")
            return
        else:
            sent.add(key)
            show(f"메일을 보냈어요: {text}")
            time.sleep(seconds - 2)
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def handle(self):
        try:
            super().handle()
        except ConnectionError:
            pass

    def log_message(self, *args):
        pass


show("메일 서버를 켰어요. http://127.0.0.1:9100")
try:
    ThreadingHTTPServer(("127.0.0.1", 9100), Mail).serve_forever()
except KeyboardInterrupt:
    pass
