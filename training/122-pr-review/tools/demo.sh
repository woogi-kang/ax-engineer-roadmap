#!/usr/bin/env bash
# Runs every gh and git command the deck shows, so the slides carry real output (tools/demo-output.txt).
# gh cannot log in to the real github.com from a script, so github.com and api.github.com point to
# tools/mock_github.py for the run (a self-signed certificate), as in 11-gh-cli. gh 2.89 and git 2.43 run
# unchanged; only the answers from "GitHub" come from the mock.
# Everything runs in its own network and mount namespace (unshare): its own loopback for port 443, its
# own /etc/hosts and an empty /home, so nothing on this machine changes and other runs are not touched.
# Needs root, unshare, openssl, python3. Usage: bash tools/demo.sh > tools/demo-output.txt
set -eu
TOOLS=$(cd "$(dirname "$0")" && pwd)
if [ "${1:-}" != "--inside" ]; then
  exec unshare --net --mount --fork bash "$TOOLS/demo.sh" --inside
fi
python3 - <<'PY'
import socket, fcntl, struct
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
flags = struct.unpack("16sH", fcntl.ioctl(s, 0x8913, struct.pack("16sH", b"lo", 0)))[1]
fcntl.ioctl(s, 0x8914, struct.pack("16sH", b"lo", flags | 1))   # bring the namespace's loopback up
PY
WORK=$(mktemp -d)
mount --make-rprivate / 2>/dev/null || true
mkdir "$WORK/tools"
cp "$TOOLS"/mock_github.py "$TOOLS"/drive.py "$TOOLS"/demo.py "$WORK/tools/"
TOOLS="$WORK/tools"
mount -t tmpfs tmpfs /home     # kim, lee and park get their own empty home folders
cd "$WORK"
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 2 -subj "/CN=demo-ca" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout srv.key -out srv.csr -subj "/CN=github.com" 2>/dev/null
printf "subjectAltName=DNS:github.com,DNS:api.github.com\n" > ext
openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out srv.crt -days 2 -extfile ext 2>/dev/null
cat srv.crt ca.crt > chain.crt
printf "127.0.0.1 localhost\n127.0.0.1 github.com api.github.com\n" > hosts
mount --bind hosts /etc/hosts
mkdir -p repos
export DEMO_PR_START=2
export GIT_AUTHOR_DATE="2026-12-17T10:00:00+09:00" GIT_COMMITTER_DATE="2026-12-17T10:00:00+09:00"
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 HOME="$WORK" python3 "$TOOLS/mock_github.py" "$WORK/repos" "$WORK" 2> mock.log &
MOCK=$!
trap 'kill $MOCK 2>/dev/null; [ -n "${DEMO_KEEP:-}" ] && cp mock.log gql.log "$DEMO_KEEP"/ 2>/dev/null' EXIT
sleep 1
GH_DEMO_CA="$WORK/ca.crt" GH_DEMO_REPOS="$WORK/repos" python3 "$TOOLS/demo.py"
[ -n "${DEMO_KEEP:-}" ] && cp mock.log gql.log "$DEMO_KEEP"/ 2>/dev/null || true
