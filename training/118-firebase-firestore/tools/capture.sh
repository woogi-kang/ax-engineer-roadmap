#!/bin/bash
# Gathers every output of the 118 deck from the Firebase Emulator Suite and the next-cafe app, in lesson order.
#   PROJ  next-cafe clone with tags f117 and f118 (node_modules already installed, .env.local with the FIREBASE_* values)
#   CAP   where the raw outputs go (t/*.txt, t/*.log, shots/*.png, texts.json)
#   PORT  next dev port (3118 here; the lesson uses 3000)
# The emulators run on 8180 (Firestore), 9199 (Auth), 4100 (UI) here so they do not clash with other work; the lesson
# uses the defaults 8080, 9099, 4000. setports() writes those ports into the working tree only (never committed), and
# collect.py turns them back into the defaults in the captured text.
# Usage: PROJ=/home/claude/w/r118 CAP=/home/claude/w/r118-cap bash tools/capture.sh   (NPM=1 also redoes npm install)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${PROJ:?}" "${CAP:=$PROJ/captures}" "${PORT:=3118}"
FS=8180; UIP=4100
export NEXT_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1
mkdir -p "$CAP/t" "$CAP/shots"
rm -f "$CAP/texts.json"
BASE="http://localhost:$PORT"
DOCS="http://127.0.0.1:$FS/emulator/v1/projects/demo-next-cafe/databases/(default)/documents"

setports() {  # the agreed offset ports, in the working tree only
  (cd "$PROJ" && node -e '
const fs=require("fs");const j=JSON.parse(fs.readFileSync("firebase.json"));
Object.assign(j.emulators,{firestore:{port:8180,websocketPort:9160},auth:{port:9199},ui:{enabled:true,port:4100},hub:{port:4410},logging:{port:4510}});
fs.writeFileSync("firebase.json",JSON.stringify(j,null,2)+"\n");'
   sed -i 's/"127.0.0.1", 8080/"127.0.0.1", 8180/; s#127.0.0.1:9099#127.0.0.1:9199#' lib/firebase/client.ts)
}
use() {  # check out a lesson's end state, keeping .env.local, node_modules and captures
  git -C "$PROJ" checkout -q -f "$1"
  git -C "$PROJ" clean -fdq -e .env.local -e node_modules -e captures -e .next -e '*-debug.log'
  setports
}
emu_start() {
  curl -s -o /dev/null "http://127.0.0.1:$UIP/" && return 0
  (cd "$PROJ" && setsid nohup npx firebase emulators:start --project demo-next-cafe > "$CAP/t/emulators.log" 2>&1 < /dev/null &)
  for i in $(seq 90); do curl -s -o /dev/null "http://127.0.0.1:$UIP/" && break; sleep 1; done
}
emu_stop() {  # the emulators started from PROJ only
  for pid in $(pgrep -f "emulators:start --project demo-next-cafe"); do
    [ "$(readlink /proc/$pid/cwd)" = "$PROJ" ] && kill -INT "$pid" 2>/dev/null
  done
  for i in $(seq 60); do curl -s -o /dev/null "http://127.0.0.1:$UIP/" || break; sleep 1; done
}
wipe() { curl -s -X DELETE "$DOCS" > /dev/null; }
dev_stop() {
  for pid in $(pgrep -f "$PROJ/node_modules/.bin/next"); do pkill -P "$pid" 2>/dev/null; kill "$pid" 2>/dev/null; done
  for pid in $(pgrep -f next-server); do [ "$(readlink /proc/$pid/cwd)" = "$PROJ" ] && kill "$pid"; done
  sleep 1
}
dev() {  # fresh next dev, log in $CAP/t/dev-$1.log
  dev_stop; rm -rf "$PROJ/.next"
  (cd "$PROJ" && setsid nohup ./node_modules/.bin/next dev -p "$PORT" > "$CAP/t/dev-$1.log" 2>&1 < /dev/null &)
  for i in $(seq 60); do curl -s -o /dev/null "$BASE/" && break; sleep 0.5; done
}
build() {  # next build, log in $CAP/t/build-$1.log (a failing build is a result here, not a stop)
  dev_stop; rm -rf "$PROJ/.next"
  (cd "$PROJ" && ./node_modules/.bin/next build > "$CAP/t/build-$1.log" 2>&1) || true
}
shots() { (cd "$PROJ" && BASE="$BASE" UI="http://127.0.0.1:$UIP" OUT="$CAP" node "$HERE/shots.js" "$@"); }
variant() {  # f118 plus the files of tools/variants/$1
  use f118; cp -r "$HERE/variants/$1/." "$PROJ/"
}
mark() { wc -l < "$CAP/t/dev-$1.log" > "$CAP/t/mark-$1-$2.txt"; }   # log line count after a step
runjs() {  # copy a script of tools/ into the project, run it with .env.local, remove it
  cp "$HERE/$1" "$PROJ/$1"; (cd "$PROJ" && node --env-file=.env.local "$1" > "$CAP/t/$2" 2>&1) || true; rm -f "$PROJ/$1"
}
cp "$PROJ/.env.local" "$CAP/env.good"

# 0. npm install firebase-admin server-only on a fresh copy at f117 (node_modules of PROJ are shared, never installed into)
if [ -n "$NPM" ]; then
  T=$(mktemp -d); git clone -q "$PROJ" "$T/app"; git -C "$T/app" checkout -q f117
  (cd "$T/app" && npm ci --prefer-offline --no-audit --no-fund > /dev/null 2>&1 && npm install firebase-admin server-only > "$CAP/t/npm-install.txt" 2>&1)
  rm -rf "$T"
fi

# 1. why: 117's /admin writes data/menus.json
use f117
emu_start; wipe
dev f117
shots why
git -C "$PROJ" -c color.status=never status --short -- data > "$CAP/t/why-gitstatus.txt"
tail -8 "$PROJ/data/menus.json" > "$CAP/t/why-menus-tail.txt"
git -C "$PROJ" checkout -q data/menus.json

# 2. 118: seed, Emulator UI, the app on Firestore (restart the emulators so they load 118's firestore.rules)
use f118
emu_stop; emu_start; wipe
(cd "$PROJ" && node --env-file=.env.local scripts/seed-menus.mjs > "$CAP/t/seed.txt" 2>&1)
(cd "$PROJ" && node scripts/seed-menus.mjs > "$CAP/t/seed-noenv.txt" 2>&1) || true
shots emu
dev f118
curl -s -o /dev/null "$BASE/menu"; sleep 1; mark f118 menu1
curl -s -o /dev/null "$BASE/menu"; sleep 1; mark f118 menu2
shots menu
shots admin; sleep 1; mark f118 add
(export DOC=5 NAME=emu-add; shots emu)
shots toggle; sleep 1; mark f118 toggle
shots del; sleep 1; mark f118 del
(export DOC=3 NAME=emu-toggle; shots emu)

# 3. two admins at once, deleting a missing document
runjs race.mjs race.txt
curl -s -X DELETE "$DOCS/menus/5" > /dev/null; curl -s -X DELETE "$DOCS/menus/6" > /dev/null
runjs try-delete.mjs delete.txt
git -C "$PROJ" diff --stat f117 f118 > "$CAP/t/diff-stat.txt"

# 4. the web SDK in the browser: read menus yes, write menus no
variant e_browser_write
dev tryw
shots tryw

# 5. the private key without its newlines: a .env.local line without quotes
use f118
sed 's/^FIREBASE_PRIVATE_KEY="\(.*\)"$/FIREBASE_PRIVATE_KEY=\1/' "$CAP/env.good" > "$PROJ/.env.local"
grep '^FIREBASE_PRIVATE_KEY' "$PROJ/.env.local" | cut -c1-60 > "$CAP/t/env-unquoted.txt"
dev unquoted-replace
curl -s -o /dev/null -w "%{http_code}\n" "$BASE/menu" > "$CAP/t/curl-unquoted-replace.txt"
variant e_no_replace
sed 's/^FIREBASE_PRIVATE_KEY="\(.*\)"$/FIREBASE_PRIVATE_KEY=\1/' "$CAP/env.good" > "$PROJ/.env.local"
dev noreplace
curl -s -o /dev/null -w "%{http_code}\n" "$BASE/menu" > "$CAP/t/curl-noreplace.txt"
(export NAME=err-noreplace NOHIDE=1; shots page)
cp "$CAP/env.good" "$PROJ/.env.local"

# 6. builds: the good one, no values (a fresh Vercel project), a client component with lib/firebase/admin, NEXT_PUBLIC_ key
use f118
build ok
grep -v -E '^(FIREBASE_|FIRESTORE_)' "$CAP/env.good" > "$PROJ/.env.local"
build noenv
cp "$CAP/env.good" "$PROJ/.env.local"
variant e_client_admin
build serveronly
variant e_leak
{ cat "$CAP/env.good"; grep '^FIREBASE_PRIVATE_KEY=' "$CAP/env.good" | sed 's/^/NEXT_PUBLIC_/'; } > "$PROJ/.env.local"
build leak
(cd "$PROJ" && grep -rl "BEGIN PRIVATE KEY" .next/static > "$CAP/t/leak-files.txt"; grep -rho "BEGIN PRIVATE KEY-----[^\"]\{0,20\}" .next/static | head -1 > "$CAP/t/leak-grep.txt") || true
cp "$CAP/env.good" "$PROJ/.env.local"; rm "$CAP/env.good"

use f118
dev_stop; emu_stop
echo "done: $CAP"
