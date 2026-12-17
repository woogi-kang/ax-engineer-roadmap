"""A small stand-in for GitHub's git server so the deck's pushes and clones run with real git.

Plain http on 127.0.0.1:PORT. Every request is handed to `git http-backend` (the server git ships with),
except one: while the file ROOT/protect-main exists, a push that updates refs/heads/main is answered the way
github.com answers a push to a protected branch (see the sources below). The client side lines
("To ...", "! [remote rejected] ...", "error: failed to push ...") are printed by the real git client.

What GitHub sends back for a protected main that needs one approving review:
  remote: error: GH006: Protected branch update failed for refs/heads/main.
    docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/
    managing-protected-branches/about-protected-branches (the GH006 line)
  remote: error: At least 1 approving review is required by reviewers with write access.
  ! [remote rejected] main -> main (protected branch hook declined)
    a push log quoted in github.com/intuit/auto/issues/1491 (same rule: one approving review)

Usage: python3 mock_github.py ROOT PORT   (ROOT holds kim/cafe-app.git)
"""
import gzip, http.server, os, re, subprocess, sys

ROOT, PORT = os.path.realpath(sys.argv[1]), int(sys.argv[2])
GH006 = [b"error: GH006: Protected branch update failed for refs/heads/main.\n",
         b"error: At least 1 approving review is required by reviewers with write access.\n"]
REASON = b"protected branch hook declined"


def pkt(b):
    return b"%04x" % (len(b) + 4) + b


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def read_body(self):
        if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
            out = b""
            while True:
                n = int(self.rfile.readline().split(b";")[0].strip() or b"0", 16)
                if n == 0:
                    self.rfile.readline()
                    break
                out += self.rfile.read(n)
                self.rfile.readline()
            return out
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def reply(self, status, headers, body):
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def protected_push(self, body):
        """True if this receive-pack request updates refs/heads/main while main is protected."""
        if not os.path.exists(os.path.join(ROOT, "protect-main")):
            return False
        i = 0
        while i + 4 <= len(body):
            n = int(body[i:i + 4], 16)
            if n == 0:
                break
            line = body[i + 4:i + n].split(b"\0")[0].strip()
            if line.endswith(b" refs/heads/main"):
                return True
            i += n
        return False

    def handle_any(self):
        path, _, qs = self.path.partition("?")
        m = re.fullmatch(r"/kim/(cafe-app)(?:\.git)?/(info/refs|git-upload-pack|git-receive-pack)", path)
        if not m:
            return self.reply(404, [("Content-Type", "text/plain")], b"Not Found\n")
        body = self.read_body()
        if self.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)
        if m[2] == "git-receive-pack" and self.protected_push(body):
            first = body[4:int(body[:4], 16)]
            band = b"side-band" in first
            inner = pkt(b"unpack ok\n") + pkt(b"ng refs/heads/main " + REASON + b"\n") + b"0000"
            if band:
                out = b"".join(pkt(b"\x02" + l) for l in GH006) + pkt(b"\x01" + inner) + b"0000"
            else:
                out = inner
            return self.reply(200, [("Content-Type", "application/x-git-receive-pack-result"), ("Cache-Control", "no-cache")], out)
        env = dict(os.environ, GIT_PROJECT_ROOT=ROOT, GIT_HTTP_EXPORT_ALL="1", PATH_INFO=f"/kim/{m[1]}.git/{m[2]}", QUERY_STRING=qs,
                   REQUEST_METHOD=self.command, CONTENT_TYPE=self.headers.get("Content-Type", ""),
                   REMOTE_USER="kim", REMOTE_ADDR="127.0.0.1", CONTENT_LENGTH=str(len(body)))
        out = subprocess.run(["git", "-c", "http.receivepack=true", "http-backend"], input=body, env=env, capture_output=True).stdout
        head, _, rest = out.partition(b"\r\n\r\n")
        status, hdrs = 200, []
        for line in head.decode().split("\r\n"):
            k, _, v = line.partition(": ")
            if k.lower() == "status":
                status = int(v.split()[0])
            elif k:
                hdrs.append((k, v))
        self.reply(status, hdrs, rest)

    do_GET = do_POST = handle_any


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
