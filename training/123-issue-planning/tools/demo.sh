#!/usr/bin/env bash
# Runs every gh and git command the deck shows, so the slides carry real output.
# gh cannot log in to the real github.com from a script, so github.com and api.github.com point to
# tools/mock_github.py (a self-signed certificate). gh 2.89 and git 2.43 run unchanged; only the
# answers from "GitHub" come from the mock.
# Everything runs inside its own network and mount namespace (unshare): its own loopback, its own
# /etc/hosts and its own /home, so the machine's /etc/hosts, port 443 and /home are left alone.
# Needs root, unshare, openssl and python3 (standard library only).
# Usage: bash tools/demo.sh > tools/demo-output.txt 2> /tmp/issue-demo.err
set -eu
TOOLS=$(cd "$(dirname "$0")" && pwd)
if [ "${1:-}" != "inner" ]; then
  exec unshare -n -m bash "$TOOLS/demo.sh" inner
fi
python3 - <<'EOF'
import socket, fcntl, struct
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
flags = struct.unpack("16sH", fcntl.ioctl(s, 0x8913, struct.pack("16sH", b"lo", 0)))[1]
fcntl.ioctl(s, 0x8914, struct.pack("16sH", b"lo", flags | 1))   # bring loopback up
EOF
WORK=$(mktemp -d)
trap 'cat "$WORK/mock.log" >&2 2>/dev/null; [ -n "${DEMO_KEEP:-}" ] && echo "kept $WORK" >&2 || rm -rf "$WORK"' EXIT
cd "$WORK"
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 2 -subj "/CN=demo-ca" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout srv.key -out srv.csr -subj "/CN=github.com" 2>/dev/null
printf "subjectAltName=DNS:github.com,DNS:api.github.com\n" > ext
openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out srv.crt -days 2 -extfile ext 2>/dev/null
cat srv.crt ca.crt > chain.crt
printf "127.0.0.1 localhost\n127.0.0.1 github.com api.github.com\n" > hosts
mount --bind "$WORK/hosts" /etc/hosts
mkdir -p home repos tools
cp "$TOOLS"/mock_github.py "$TOOLS"/demo.py "$TOOLS"/drive.py tools/   # /home is replaced next, and this folder may live under it
TOOLS="$WORK/tools"
mount --bind "$WORK/home" /home
for phase in before main; do
  rm -rf repos/* home/*
  python3 "$TOOLS/mock_github.py" "$WORK/repos" "$WORK" 2>> mock.log &
  MOCK=$!
  sleep 1
  GH_DEMO_CA="$WORK/ca.crt" GH_DEMO_REPOS="$WORK/repos" python3 "$TOOLS/demo.py" "$phase"
  kill $MOCK
  wait $MOCK 2>/dev/null || true
done
