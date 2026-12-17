#!/bin/bash
# Gathers every output of the 117 deck in lesson order, from the next-cafe clone and the Firebase Emulator Suite.
#   PROJ  next-cafe clone with tags f112 and f117 (node_modules already installed, .env.local with the demo values)
#   CAP   where the raw outputs go (t/*.txt, shots/*.png, texts.json)
#   PORT  next dev port (3117 here; the lesson uses 3000, collect.py writes 3000 back)
#   J21   a JDK 21 folder, for the "Java version before 25" error
# The emulator runs on the lesson's own ports (auth 9099, firestore 8080, ui 4000) with project id demo-next-cafe.
# Usage: PROJ=~/w/r117 CAP=~/w/cap117 bash tools/capture.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${PROJ:?}" "${CAP:=$PROJ/captures}" "${PORT:=3117}" "${J21:=/usr/lib/jvm/java-21-openjdk-amd64}"
export NEXT_TELEMETRY_DISABLED=1
mkdir -p "$CAP/t" "$CAP/shots"
rm -f "$CAP/texts.json" "$CAP"/t/*
BASE="http://localhost:$PORT"
FS="http://127.0.0.1:8080/v1/projects/demo-next-cafe/databases/(default)/documents"

use() {  # check out a lesson's end state, keeping .env.local, node_modules and captures
  git -C "$PROJ" checkout -q -f "$1"
  git -C "$PROJ" clean -fdq -e .env.local -e node_modules -e captures -e .next
}
mine() { for pid in $(pgrep -f "$1"); do [ "$(readlink /proc/$pid/cwd)" = "$PROJ" ] && echo "$pid"; done; return 0; }
dev_stop() {
  for pid in $(mine "node_modules/.bin/next dev"); do kill -- -"$(ps -o pgid= -p "$pid" | tr -d ' ')" 2>/dev/null || true; done
  sleep 1
}
dev() {  # fresh next dev, log in $CAP/t/dev-$1.log
  dev_stop; rm -rf "$PROJ/.next"
  (cd "$PROJ" && setsid nohup ./node_modules/.bin/next dev -p "$PORT" > "$CAP/t/dev-$1.log" 2>&1 < /dev/null &)
  for i in $(seq 60); do curl -s -o /dev/null "$BASE/" && break; sleep 0.5; done
}
emu_stop() {  # Ctrl+C on the CLI: it shuts the emulators down itself
  for pid in $(mine "node_modules/.bin/firebase emulators:start"); do kill -INT "$pid"; done
  for i in $(seq 30); do [ -z "$(mine cloud-firestore-emulator)" ] && break; sleep 1; done
}
emu() {  # npx firebase emulators:start [extra flags], log in $CAP/t/emu-$1.log, waits for "All emulators ready"
  local n=$1; shift
  (cd "$PROJ" && setsid nohup npx firebase emulators:start --project demo-next-cafe "$@" > "$CAP/t/emu-$n.log" 2>&1 < /dev/null &)
  for i in $(seq 90); do grep -q "All emulators ready" "$CAP/t/emu-$n.log" && break; sleep 1; done
}
shots() { (cd "$PROJ" && BASE="$BASE" OUT="$CAP" node "$HERE/shots.js" "$@"); }
run() {  # run a command in PROJ, write "$ cmd" lines are added by collect.py; keep stdout and stderr together
  local out=$1; shift
  (cd "$PROJ" && "$@") > "$CAP/t/$out.txt" 2>&1 || echo "[exit $?]" >> "$CAP/t/$out.txt"
}
rules() {  # swap firestore.rules while the emulator runs; it reloads the file by itself ("Rules updated.")
  if [ "$1" = f117 ]; then git -C "$PROJ" show f117:firestore.rules > "$CAP/rules.tmp"; else cp "$HERE/variants/$1/firestore.rules" "$CAP/rules.tmp"; fi
  cp "$CAP/rules.tmp" "$PROJ/firestore.rules"
  sleep 2
  # the watcher can fire twice (once on the emptied file): wait until the last reload compiled without an error
  for i in $(seq 40); do
    last=$(grep -E "Change detected|Rules updated|ERROR" "$CAP/t/emu-start.log" | tail -2 | tr '\n' '|')
    case "$last" in *ERROR*) [ $((i % 4)) = 0 ] && cp "$CAP/rules.tmp" "$PROJ/firestore.rules" ;; *"Rules updated"*) break ;; esac
    sleep 0.5
  done
  rm -f "$CAP/rules.tmp"
  sleep 1
}

emu_stop; dev_stop

# 1. why: 112's order goes into data/orders.json, /about has nowhere to leave a word
use f112
echo '[]' > "$PROJ/data/orders.json"
dev f112
shots why
git -C "$PROJ" -c color.status=never status --short > "$CAP/t/why-status.txt"
dev_stop
use f112

# 2. 117: what the install added, the CLI version, Java 21 refused
use f117
run npm-ls npm ls firebase firebase-tools
run fb-version npx firebase --version
(export JAVA_HOME="$J21" PATH="$J21/bin:$PATH"; run java21 timeout 120 npx firebase emulators:start --project demo-next-cafe)
(export JAVA_HOME="$J21" PATH="$J21/bin:$PATH"; java -version 2>&1 | grep version > "$CAP/t/java21-version.txt")
java -version 2>&1 | grep version > "$CAP/t/java-version.txt"

# 3. the emulator, the smallest example, the Emulator UI
emu start
run hello-1 node scripts/hello-firestore.mjs
run hello-2 node scripts/hello-firestore.mjs "아메리카노가 진해요"
curl -s "$FS/reviews" > "$CAP/t/rest-reviews.json"
dev f117
shots reviews ui
run hello-101 node scripts/hello-firestore.mjs "$(printf '가%.0s' $(seq 101))"

# 4. test-mode rules: open (anyone writes anything) and expired (nobody reads)
rules e_test_open
run hello-101-open node scripts/hello-firestore.mjs "$(printf '가%.0s' $(seq 101))"
rules e_test_expired
(export NAME=about-expired; shots load)
run hello-expired node scripts/hello-firestore.mjs
rules f117
cp "$CAP/t/emu-start.log" "$CAP/t/emu-rules.log"

# 5. connecting the emulator again with another host after the first request
cp "$HERE/variants/e_twice/scripts/hello-twice.mjs" "$PROJ/scripts/"
run twice node scripts/hello-twice.mjs
rm "$PROJ/scripts/hello-twice.mjs"

# 6. the emulator stopped: the page and the script
emu_stop
cp "$CAP/t/emu-start.log" "$CAP/t/emu-stopped.log"
(export NAME=about-noemu WAIT=12000; shots load)
run hello-noemu timeout 20 node scripts/hello-firestore.mjs

# 7. started again: the data is gone
emu again
run hello-again node scripts/hello-firestore.mjs
emu_stop

# 8. keeping the data: --export-on-exit writes a folder at Ctrl+C, --import reads it at the next start
(cd "$PROJ" && npx firebase emulators:start --help) > "$CAP/t/emu-help.txt" 2>&1
rm -rf "$PROJ/emulator-data"
emu keep1 --export-on-exit=./emulator-data
run hello-keep1 node scripts/hello-firestore.mjs
emu_stop
ls -R "$PROJ/emulator-data" > "$CAP/t/keep-ls.txt"
emu keep2 --import=./emulator-data --export-on-exit
run hello-keep2 node scripts/hello-firestore.mjs "아메리카노가 진해요"
emu_stop
git -C "$PROJ" -c color.status=never status --short > "$CAP/t/keep-status.txt"
rm -rf "$PROJ/emulator-data"
dev_stop
use f117
echo "done: $CAP"
