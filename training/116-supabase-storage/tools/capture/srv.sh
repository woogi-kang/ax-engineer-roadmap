#!/bin/bash
# srv.sh stop | start <log> | dev <log> : r116의 Next 서버(포트 3116)만 켜고 꺼요.
export PATH=/tmp/n26/node_modules/node/bin:$PATH NEXT_TELEMETRY_DISABLED=1 NEXT_FONT_GOOGLE_MOCKED_RESPONSES=/home/claude/w/fontmock/fontmock.js
cd /home/claude/w/r116
mine() { for p in /proc/[0-9]*; do c=$(tr '\0' ' ' < $p/cmdline 2>/dev/null); [ "$(readlink $p/cwd)" = /home/claude/w/r116 ] && case "$c" in *next-server*|*"next dev"*|*"next start"*|*next/dist/bin*) echo $(basename $p);; esac; done; }
case $1 in
  stop) for p in $(mine); do kill $p 2>/dev/null; done; sleep 2; for p in $(mine); do kill -9 $p 2>/dev/null; done ;;
  start) setsid nohup npx next start -p 3116 > "$2" 2>&1 < /dev/null & sleep 6 ;;
  dev) setsid nohup npx next dev -p 3116 > "$2" 2>&1 < /dev/null & sleep 8 ;;
esac
mine | tr '\n' ' '; echo
