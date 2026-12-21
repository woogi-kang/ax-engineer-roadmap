from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        now = datetime.now().strftime("%H:%M:%S")
        page = f"<h1>우리 카페</h1><p>지금 시각 {now}</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


HTTPServer(("", 8001), Handler).serve_forever()
