"""Local preview of the static site and the allowlisted, separately stored PDFs."""
import hashlib
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parents[1]
COURSE = SITE.parent
PDFS = json.loads((COURSE / "pdf-manifest.json").read_text())


class Preview(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        route = urlsplit(path).path
        name = route.removeprefix("/decks/")
        if route.startswith("/decks/") and name in PDFS:
            source = (COURSE / name).resolve()
            if source.is_relative_to(COURSE) and source.is_file():
                pinned = PDFS[name].get("sha256")
                if pinned is None or hashlib.sha256(source.read_bytes()).hexdigest() == pinned:
                    return str(source)
        return super().translate_path(path)


if __name__ == "__main__":
    os.chdir(SITE / "out")
    with ThreadingHTTPServer(("127.0.0.1", int(os.getenv("PORT", "4178"))), Preview) as httpd:
        print(f"http://127.0.0.1:{httpd.server_port}/", flush=True)
        httpd.serve_forever()
