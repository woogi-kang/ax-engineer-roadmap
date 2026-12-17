#!/bin/bash
# Gathers every output of the 119 deck from the Firebase Emulator Suite and `next dev`, in lesson order.
#   PROJ  next-cafe clone with tags f118 and f119 (node_modules installed, .env.local pointing at the emulator)
#   CAP   where the raw outputs go (t/*.txt, shots/*.png, texts.json)
#   PORT  next dev port; FS, WS, AU, UI, HUB, LG  emulator ports. The lesson uses 3000, 8080, 9099 and 4000;
#         this machine runs four lessons at once, so the working tree gets other ports (never committed) and
#         collect.py writes the lesson's ports back into the captured text.
# Usage: PROJ=~/w/r119 CAP=$PROJ/captures bash tools/capture.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${PROJ:?}" "${CAP:=$PROJ/captures}" "${PORT:=3119}" "${FS:=8280}" "${WS:=9170}" "${AU:=9299}" "${UI:=4200}" "${HUB:=4420}" "${LG:=4520}"
export NEXT_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 FIREBASE_CLI_EXPERIMENTS= CI=1
mkdir -p "$CAP/t" "$CAP/shots"
rm -f "$CAP/texts.json"
BASE="http://localhost:$PORT"
PID=demo-next-cafe

use() {  # check out a lesson's end state, keep .env.local, node_modules and captures, then move the ports
  git -C "$PROJ" checkout -q -f "$1"
  git -C "$PROJ" clean -fdq -e .env.local -e node_modules -e captures -e .next
  node -e '
    const fs = require("fs"), f = process.argv[1], j = JSON.parse(fs.readFileSync(f));
    const [fs_, ws, au, ui, hub, lg] = process.argv.slice(2).map(Number);
    j.emulators.firestore = { port: fs_, websocketPort: ws };
    j.emulators.auth = { port: au };
    j.emulators.ui = { enabled: true, port: ui };
    j.emulators.hub = { port: hub };
    j.emulators.logging = { port: lg };
    fs.writeFileSync(f, JSON.stringify(j, null, 2) + "\n");
  ' "$PROJ/firebase.json" "$FS" "$WS" "$AU" "$UI" "$HUB" "$LG"
  sed -i "s/127.0.0.1\", 8080/127.0.0.1\", $FS/; s#127.0.0.1:9099#127.0.0.1:$AU#" "$PROJ/lib/firebase/client.ts"
}
dev_stop() {
  for pid in $(pgrep -f "$PROJ/node_modules/.bin/next"); do pkill -P "$pid" 2>/dev/null; kill "$pid" 2>/dev/null; done
  for pid in $(pgrep -f next-server); do [ "$(readlink /proc/$pid/cwd)" = "$PROJ" ] && kill "$pid"; done
  sleep 1
}
dev() {  # fresh next dev, log in $CAP/t/dev-$1.log
  dev_stop; rm -rf "$PROJ/.next"
  (cd "$PROJ" && setsid nohup ./node_modules/.bin/next dev -p "$PORT" > "$CAP/t/dev-$1.log" 2>&1 < /dev/null &)
  for i in $(seq 90); do curl -s -o /dev/null "$BASE/" && break; sleep 0.5; done
  curl -s -o /dev/null "$BASE/menu"; curl -s -o /dev/null "$BASE/login"; curl -s -o /dev/null "$BASE/cart"
}
shots() { (cd "$PROJ" && BASE="$BASE" OUT="$CAP" UIBASE="http://127.0.0.1:$UI" REVOKE="$HERE/revoke.cjs" node "$HERE/shots.js" "$@"); }
variant() {  # f119 plus the files of tools/variants/$1
  use f119; cp -r "$HERE/variants/$1/." "$PROJ/"; dev "$1"
}
emu_stop() {
  for pid in $(pgrep -f "firebase emulators:start --project $PID"); do [ "$(readlink /proc/$pid/cwd)" = "$PROJ" ] && kill "$pid"; done
  for i in $(seq 40); do curl -s -o /dev/null "http://127.0.0.1:$AU/" || curl -s -o /dev/null "http://127.0.0.1:$FS/" || break; sleep 1; done
  sleep 2
}
reset() {
  curl -s -X DELETE "http://127.0.0.1:$AU/emulator/v1/projects/$PID/accounts" > /dev/null
  curl -s -X DELETE "http://127.0.0.1:$FS/emulator/v1/projects/$PID/databases/(default)/documents" > /dev/null
}
sess() { node -e 'const t=require(process.argv[1]); console.log(t[process.argv[2]])' "$CAP/texts.json" "$1"; }
post() {  # POST /api/orders with an optional cookie; status line and body
  local ck=()
  [ -n "$1" ] && ck=(-b "__session=$1")
  curl -s -i -X POST "$BASE/api/orders" "${ck[@]}" -H "Content-Type: application/json" -d '{"items":[{"menuId":4,"qty":1}]}' \
    | tr -d '\r' | sed -n '1p;$p'
}

emu_start() {  # start the emulators from the working tree; they read firebase.json and firestore.rules now
  emu_stop
  (cd "$PROJ" && setsid nohup npx firebase emulators:start --project "$PID" > "$CAP/t/emu-$1.log" 2>&1 < /dev/null &)
  for i in $(seq 120); do curl -s -o /dev/null "http://127.0.0.1:$AU/" && curl -s -o /dev/null "http://127.0.0.1:$UI/" && break; sleep 1; done
  sleep 3
  reset
  (cd "$PROJ" && node --env-file=.env.local scripts/seed-menus.mjs) > "$CAP/t/seed.txt" 2>&1
}

# 1. why: 118's cart asks for a name, and anyone can read every order on /orders (118's emulators and rules)
use f118
emu_start f118
echo '[]' > "$PROJ/data/orders.json"
dev f118
shots why
git -C "$PROJ" checkout -q -- data/orders.json

# 2. 119: restart the emulators so they load 119's rules (a rules file swapped by git checkout is not always
#    picked up by the watcher), then proxy, login page, sign-up, orders of a and b, the emulator UI
use f119
emu_start f119
dev f119
curl -si "$BASE/my-orders" | tr -d '\r' | head -3 > "$CAP/t/curl-myorders.txt"
shots login orders emu errors
A="$(sess session_a)"
{
  echo "## no cookie";   post ""
  echo "## fake cookie"; post "abc"
  echo "## a's cookie";  post "$A"
} > "$CAP/t/curl-api.txt"
curl -s -H "Authorization: Bearer owner" "http://127.0.0.1:$FS/v1/projects/$PID/databases/(default)/documents/orders" > "$CAP/t/orders-rest.json"
shots desync logout
cp "$CAP/t/dev-f119.log" "$CAP/t/dev-f119-main.log"

# 3. revoke: the same session cookie before and after revokeRefreshTokens
shots fresh
A2="$(sess session_fresh)"
{
  echo "## before"; post "$A2"
  echo "## revoke"; (cd "$PROJ" && node --env-file=.env.local "$HERE/revoke.cjs" a@example.com)
  sleep 1
  echo "## after";  post "$A2"
} > "$CAP/t/curl-revoke.txt" 2>&1
shots revoked

# 4. variants
variant e_no_where
shots nowhere
variant e_raw_message
shots raw
variant e_form_uid
B_ID="$(curl -s -H "Authorization: Bearer owner" -H "Content-Type: application/json" \
  -X POST "http://127.0.0.1:$AU/identitytoolkit.googleapis.com/v1/projects/$PID/accounts:query" -d '{}' \
  | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).userInfo.find(u=>u.email==="b@example.com").localId))')"
(export B_ID; shots formuid)
curl -s -H "Authorization: Bearer owner" "http://127.0.0.1:$FS/v1/projects/$PID/databases/(default)/documents/orders" > "$CAP/t/orders-rest-formuid.json"
curl -s -H "Authorization: Bearer owner" -H "Content-Type: application/json" \
  -X POST "http://127.0.0.1:$AU/identitytoolkit.googleapis.com/v1/projects/$PID/accounts:query" -d '{}' > "$CAP/t/accounts.json"

use f119
dev_stop
[ -n "$KEEP_EMU" ] || emu_stop
echo "done: $CAP"
