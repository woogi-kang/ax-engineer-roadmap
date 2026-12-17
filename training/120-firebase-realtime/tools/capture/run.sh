#!/bin/bash
# 120 출력과 화면을 처음부터 다시 받아요. TEST_PW=… bash tools/capture/run.sh  (챕터 폴더에서)
# 결과: /home/claude/w/cap120/t/*, /home/claude/w/cap120/shots/*.png. 그다음 python3 tools/collect.py /home/claude/w/cap120
set -e
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers
HERE=$(cd "$(dirname "$0")" && pwd)
PROJ=/home/claude/w/r120
CAP=/home/claude/w/cap120
: "${TEST_PW:?TEST_PW를 넘겨 주세요}"
sync() { rm -rf $PROJ/tools120; mkdir -p $PROJ/tools120; cp -r $HERE $HERE/../practice $PROJ/tools120/; }
cap() { (cd $PROJ && node tools120/capture/cap.mjs "$@"); }
dev() { $HERE/srv.sh stop; $HERE/srv.sh dev $CAP/dev.log; }
resetdocs() { curl -s -X DELETE "http://127.0.0.1:8380/emulator/v1/projects/demo-next-cafe/databases/(default)/documents" > /dev/null; (cd $PROJ && node --env-file=.env.local scripts/seed-menus.mjs 2>/dev/null); }
$HERE/srv.sh stop; $HERE/srv.sh emustop
rm -rf $CAP; mkdir -p $CAP/t $CAP/shots
# 1. 119 끝 모양
$HERE/use.sh f119; sync
$HERE/srv.sh emu $CAP/emu.log
resetdocs; dev
cap signups; cap why119; cap get119; $HERE/curl.sh 119
# 2. 119에 5초 폴링을 더한 실험
$HERE/use.sh f119 poll; sync; dev
cap poll119
# 3. 120
$HERE/use.sh f120; sync; sleep 3; grep -n "rules" $CAP/emu.log | tail -3 || true
resetdocs; dev
cap f120; $HERE/curl.sh 120
(cd $PROJ && node --env-file=.env.local tools120/capture/claim-token.mjs)
# 4. 함정 실험(구독 수 세기, where 빼기)
for v in count leak; do $HERE/use.sh f120 $v; sync; dev; cap count $v; done
$HERE/use.sh f120 nofilter; sync; dev; cap nofilter
# 5. 가장 작은 예제와 에뮬레이터 UI
$HERE/use.sh f120; sync
(cd $PROJ && node tools120/capture/mini.mjs > /dev/null 2>&1)
cap emuui
$HERE/srv.sh stop; $HERE/srv.sh emustop
$HERE/use.sh f120 >/dev/null; rm -rf $PROJ/tools120 $PROJ/tmp120; git -C $PROJ checkout -q -f f120
echo done
