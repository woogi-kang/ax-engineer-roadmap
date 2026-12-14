# a practice server like `python3 -m http.server 8000` that waits DELAY seconds before every answer
import http.server, os, sys, time
DELAY = float(os.environ.get("DELAY", "3"))
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        time.sleep(DELAY)
        super().do_GET()
http.server.ThreadingHTTPServer(("", int(sys.argv[1]) if len(sys.argv) > 1 else 8000), H).serve_forever()
