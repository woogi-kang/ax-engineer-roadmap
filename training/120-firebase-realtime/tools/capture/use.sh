#!/bin/bash
# use.sh TAG [variant ...] : 작업 폴더(r120)를 코드 태그로 맞추고, 120 전용 포트를 적고, 실험용 파일(tools/variants/<이름>/)을 덮어써요.
# 포트(3120, 8380, 9180, 9399, 4300, 4430, 4530)는 이 작업 폴더에서만 쓰고 커밋하지 않아요. 슬라이드에는 수업 기본값(3000, 8080, 9099, 4000)으로 적어요.
set -e
PROJ=/home/claude/w/r120
HERE=$(cd "$(dirname "$0")/.." && pwd)
TAG=$1; shift
git -C $PROJ checkout -q -f "$TAG"
python3 - "$PROJ" <<'PY'
import json, sys, re
p = sys.argv[1]
f = json.load(open(p + "/firebase.json"))
em = f["emulators"]
em["auth"] = {"port": 9399}
em["firestore"] = {"port": 8380, "websocketPort": 9180}
em["ui"] = {"enabled": True, "port": 4300}
em["hub"] = {"port": 4430}
em["logging"] = {"port": 4530}
json.dump(f, open(p + "/firebase.json", "w"), indent=2)
c = open(p + "/lib/firebase/client.ts").read()
c = c.replace('"127.0.0.1", 8080', '"127.0.0.1", 8380').replace("127.0.0.1:9099", "127.0.0.1:9399")
open(p + "/lib/firebase/client.ts", "w").write(c)
PY
for v in "$@"; do cp -r "$HERE/variants/$v/." $PROJ/; echo "variant $v"; done
git -C $PROJ status --short
