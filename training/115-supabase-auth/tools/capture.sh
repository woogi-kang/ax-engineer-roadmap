#!/bin/bash
# Gathers every output of the 115 deck from a clean local stack, in lesson order.
#   PROJ  next-cafe clone with tags s114 and s115 (node_modules already installed)
#   SB    folder of the local Supabase project (supabase start already done)
#   CAP   where the raw outputs go (t/*.txt, shots/*.png, texts.json)
#   PORT  next dev port (3115 here; the lesson uses 3000, the status codes and paths are the same)
# Usage: PROJ=~/w/r115 SB=~/sb115 CAP=$PROJ/captures bash tools/capture.sh
# The confirm-email scene needs auth.email.enable_confirmations = true in the stack's config (see README 강사용).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${PROJ:?}" "${SB:?}" "${CAP:=$PROJ/captures}" "${PORT:=3115}"
SUPA="${SUPA:-npx supabase}"
export NEXT_TELEMETRY_DISABLED=1 SUPABASE_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1
mkdir -p "$CAP/t" "$CAP/shots"
rm -f "$CAP/texts.json"
BASE="http://localhost:$PORT"
ST="$(cd "$SB" && $SUPA status -o json 2>/dev/null)"
get() { node -e "console.log(JSON.parse(process.argv[1])[process.argv[2]])" "$ST" "$1"; }
API="$(get API_URL)"; PK="$(get PUBLISHABLE_KEY)"; SK="$(get SECRET_KEY)"; DB="$(get DB_URL)"
q() { psql "$DB" "$@"; }

use() {  # check out a lesson's end state, keeping .env.local, node_modules and captures
  git -C "$PROJ" checkout -q -f "$1"
  git -C "$PROJ" clean -fdq -e .env.local -e node_modules -e captures -e .next
}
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
shots() { (cd "$PROJ" && BASE="$BASE" OUT="$CAP" node "$HERE/shots.js" "$@"); }
variant() {  # s115 plus the files of tools/variants/$1, minus the files after it
  use s115; cp -r "$HERE/variants/$1/." "$PROJ/"; local v=$1; shift
  for r in "$@"; do rm -f "$PROJ/$r"; done
  dev "$v"
}

# 0. clean database, 114's menus table
(cd "$SB" && $SUPA db reset >/dev/null 2>&1)
use s114
q -f "$PROJ/db/menus.sql" > "$CAP/t/menus-sql.txt"
printf 'MENU_API_URL=http://localhost:8000\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567\nDATABASE_URL=%s\n' "$DB" > "$PROJ/.env.local"

# 1. why: 114's cart asks only for a name and writes data/orders.json
echo '[]' > "$PROJ/data/orders.json"
dev s114
shots why
git -C "$PROJ" -c color.status=never status --short -- data > "$CAP/t/why-gitstatus.txt"
cp "$PROJ/data/orders.json" "$CAP/t/why-orders.json"
# the two new values, added while next dev runs
printf 'NEXT_PUBLIC_SUPABASE_URL=%s\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=%s\n' "$API" "$PK" >> "$PROJ/.env.local"
sleep 4
cp "$CAP/t/dev-s114.log" "$CAP/t/dev-s114-env.log"

# 2. 115: the orders table, the proxy redirect, the Data API behind RLS
use s115
q -f "$PROJ/db/orders.sql" > "$CAP/t/orders-sql.txt" 2>&1
dev s115
curl -si "$BASE/my-orders" | head -3 > "$CAP/t/curl-myorders.txt"
{
  echo "## anon menus";  curl -s -i "$API/rest/v1/menus?select=*" -H "apikey: $PK" | sed -n '1p;$p'; echo
  echo "## anon orders"; curl -s -i "$API/rest/v1/orders?select=*" -H "apikey: $PK" | sed -n '1p;$p'; echo
  echo "## secret menus"; curl -s "$API/rest/v1/menus?select=id,name,price" -H "apikey: $SK"; echo
} > "$CAP/t/dataapi-1.txt"

# 3. sign up a, anonymous cart
shots login
q -c "select id, email, created_at from auth.users" > "$CAP/t/auth-users.txt"

# 4. a and b order, each sees only their own
shots orders
q -c "select o.id, u.email, o.customer, o.items, o.total from orders o left join auth.users u on u.id = o.user_id order by o.id" > "$CAP/t/orders-join.txt"
TOK="$(curl -s "$API/auth/v1/token?grant_type=password" -H "apikey: $PK" -H "Content-Type: application/json" -d '{"email":"a@example.com","password":"secret123"}' | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).access_token))')"
{
  echo "## anon orders"; curl -s -i "$API/rest/v1/orders?select=*" -H "apikey: $PK" | sed -n '1p;$p'; echo
  echo "## a orders";    curl -s -i "$API/rest/v1/orders?select=*" -H "apikey: $PK" -H "Authorization: Bearer $TOK" | sed -n '1p;$p'; echo
  echo "## a insert";    curl -s -i "$API/rest/v1/orders" -H "apikey: $PK" -H "Authorization: Bearer $TOK" -H "Content-Type: application/json" -d '{"customer":"민수","items":[],"total":0}' | sed -n '1p;$p'; echo
} > "$CAP/t/dataapi-2.txt"

# 5. login form errors
shots errors
cp "$CAP/t/dev-s115.log" "$CAP/t/dev-s115-main.log"

# 6. variants
shots forge  # s115 (getClaims) with a forged cookie
mv "$CAP/shots/forge.png" "$CAP/shots/forge-getclaims.png"
variant e_getsession
(export NAME=forge-getsession; shots forge)
(export NAME=getsession; shots signedin)
variant e_no_connection
(export NAME=noconn NOHIDE=1; shots signedin)
variant e_proxy_in_app proxy.ts
curl -si "$BASE/my-orders" | head -3 > "$CAP/t/curl-myorders-proxyinapp.txt"
curl -s "$BASE/my-orders" | grep -o 'http-equiv="refresh"[^>]*' | head -1 >> "$CAP/t/curl-myorders-proxyinapp.txt"
variant e_form_user_id
B_ID="$(q -Atc "select id from auth.users where email='b@example.com'")"
(export B_ID; shots formuid)
q -c "select o.id, u.email, o.items from orders o join auth.users u on u.id = o.user_id order by o.id" > "$CAP/t/orders-formuid.txt"

# the two NEXT_PUBLIC_SUPABASE_ values missing: proxy.ts throws on every page
use s115
cp "$PROJ/.env.local" "$CAP/env.bak"
grep -v NEXT_PUBLIC_SUPABASE "$CAP/env.bak" > "$PROJ/.env.local"
dev noenv
curl -s -o /dev/null -w "%{http_code}\n" "$BASE/menu" > "$CAP/t/curl-noenv.txt"
sleep 1
cp "$CAP/env.bak" "$PROJ/.env.local"; rm "$CAP/env.bak"

# 7. confirm email (only with enable_confirmations = true in the stack config)
if [ -n "$CONFIRM" ]; then
  use s115; dev confirm
  curl -s -X DELETE "$(get MAILPIT_URL)/api/v1/messages" > /dev/null
  shots confirm
fi

use s115
dev_stop
echo "done: $CAP"
