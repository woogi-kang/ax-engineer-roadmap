#!/bin/bash
# srv.sh dev <log> | stop : r120의 Next 개발 서버(포트 3120)만 켜고 꺼요.
# srv.sh emu <log> | emustop : r120의 Firebase 에뮬레이터만 켜고 꺼요.
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export NEXT_TELEMETRY_DISABLED=1 NEXT_FONT_GOOGLE_MOCKED_RESPONSES=/home/claude/ax-engineer-roadmap/training/111-next-query-mutation/tools/fontmock.js
PROJ=/home/claude/w/r120
cd $PROJ
mine() { for p in /proc/[0-9]*; do c=$(tr '\0' ' ' < $p/cmdline 2>/dev/null); [ "$(readlink $p/cwd)" = $PROJ ] || continue
  case "$1:$c" in nx:*next-server*|nx:*"next dev"*|nx:*next/dist/*|nx:*"bin/next "*) echo $(basename $p);; fb:*emulators:start*|fb:*java*) echo $(basename $p);; esac; done; }
case $1 in
  stop) for p in $(mine nx); do kill $p 2>/dev/null; done; sleep 2; for p in $(mine nx); do kill -9 $p 2>/dev/null; done ;;
  dev) rm -rf .next; setsid nohup npx next dev -p 3120 > "$2" 2>&1 < /dev/null & for i in $(seq 1 40); do curl -s -o /dev/null localhost:3120/ && break; sleep 1; done ;;
  emu) setsid nohup npx firebase emulators:start --project demo-next-cafe > "$2" 2>&1 < /dev/null & for i in $(seq 1 60); do grep -q "All emulators ready" "$2" && break; sleep 1; done ;;
  emustop) for p in $(mine fb); do kill $p 2>/dev/null; done; sleep 3; for p in $(mine fb); do kill -9 $p 2>/dev/null; done ;;
esac
echo "next: $(mine nx | tr '\n' ' ') emu: $(mine fb | tr '\n' ' ')"
