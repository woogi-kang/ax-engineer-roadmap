"""담당자의 휴대폰 역할이에요. 알람이 오면 화면에 출력하고, 정기 신호가 끊겨도 알려요."""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

NAMES = {"firing": "울림", "resolved": "해결", "page": "지금 확인", "ticket": "근무 시간에 확인"}
last_beat = None


def write(text):
    print(f"{time.strftime('%H:%M:%S')} {text}\n", end="", flush=True)


class Inbox(BaseHTTPRequestHandler):
    def do_POST(self):
        global last_beat
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/heartbeat":
            if last_beat is None:
                write("[신호] 정기 신호가 들어와요")
            last_beat = time.monotonic()
        else:
            for alert in body["alerts"]:
                labels, notes = alert["labels"], alert["annotations"]
                level = NAMES.get(labels.get("severity"), "급한 정도 없음")
                name = f"{labels['alertname']} {labels.get('path', '')}".rstrip()
                line = f"[{NAMES[alert['status']]}] {level} | {name}"
                if alert["status"] == "firing":
                    line += f" | {notes.get('summary', '')}"
                    if "runbook" in notes:
                        line += f"\n         할 일: {notes['runbook']}"
                write(line)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


def watch_beat():
    global last_beat
    while True:
        time.sleep(1)
        if last_beat and time.monotonic() - last_beat > 60:
            write("[신호] 60초 동안 정기 신호가 없어요. 알람 경로부터 확인하세요")
            last_beat = None


Thread(target=watch_beat, daemon=True).start()
ThreadingHTTPServer(("0.0.0.0", 8080), Inbox).serve_forever()
