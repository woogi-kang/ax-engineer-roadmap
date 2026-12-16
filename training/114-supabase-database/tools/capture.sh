#!/bin/bash
# 114 덱의 실제 출력을 다시 받는 순서예요. 한 줄씩 보면서 치는 것을 권해요(dev 서버를 켜 두고 파일을 바꾸는 장면이 있어요).
# 준비: next-cafe 저장소(태그 s112, s114), 로컬 Supabase 스택(DB 56322, API 56321, Studio 56323), Node 26.14.0, npm 11.21.3.
# PROJ: 실습 폴더(next-cafe 복제), CAP: 출력을 모을 곳. 끝나면 tools/out/으로 옮기고 비밀번호를 가려요(아래 맨 끝).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
PROJ=${PROJ:-/home/claude/w/r114}; CAP=${CAP:-$PROJ/captures}; mkdir -p "$CAP/shots"
DBPW=${DBPW:?로컬 스택의 DB 비밀번호를 DBPW에 넣어요}
DBURL=postgresql://postgres:$DBPW@127.0.0.1:56322/postgres
psqlq() { PGPASSWORD=$DBPW psql -h 127.0.0.1 -p 56322 -U postgres -d postgres "$@"; }
dev() { (cd "$PROJ" && setsid npx next dev -p 3114 > "$CAP/$1" 2>&1 & echo $! > /tmp/dev114.pid); sleep 7; }
devoff() { kill -- -$(cat /tmp/dev114.pid); sleep 2; }
shot() { node "$HERE/shot.js" "$@"; }   # VH=2500 로 세로를 늘리면 아래 고정 아이콘이 카드를 가리지 않아요

# 1. npm install 출력: s112에서 npm ci 한 깨끗한 복제에서
#    git clone next-cafe r114-npm && git checkout s112 && npm ci
#    npm install pg server-only > npm-install-pg.txt ; npm install -D @types/pg > npm-install-types.txt

# 2. 112의 /admin에서 메뉴를 더하면 바뀌는 것은 내 컴퓨터의 data/menus.json
/home/claude/w/use.sh s112 "$PROJ"
dev dev-s112.log
shot http://localhost:3114/admin "$CAP/shots/s112-admin-add.png" '[{"fill":"input[name=name]","value":"바닐라라떼"},{"fill":"input[name=price]","value":"6000"},{"click":"text=메뉴 추가"},{"text":"바닐라라떼 메뉴를 추가했어요"}]'
(cd "$PROJ" && git status --short > "$CAP/s112-git-status.txt"; tail -8 data/menus.json > "$CAP/s112-menus-tail.txt"; git checkout data/menus.json)

# 3. SQL Editor(로컬 Studio)에서 db/menus.sql, psql로 같은 SQL의 출력
git -C /home/claude/w/next-cafe show s114:db/menus.sql > /tmp/menus114.sql
psqlq -f /tmp/menus114.sql > "$CAP/psql-menus-sql.txt"
psqlq -c "select id, name, price, sold_out, image from menus order by id;" > "$CAP/psql-select.txt"
psqlq -c "drop table menus;"; node "$HERE/studio.js" sql "$CAP/shots/studio-sql.png"; node "$HERE/studio.js" table "$CAP/shots/studio-table.png"
curl -s -w '\nHTTP %{http_code}\n' "http://127.0.0.1:56321/rest/v1/menus?select=id,name,price" -H "apikey: $(cd /home/claude/sb114 && supabase status -o json | node -pe 'JSON.parse(require("fs").readFileSync(0)).PUBLISHABLE_KEY')" > "$CAP/dataapi-publishable.txt"

# 4. dev를 켠 채 .env.local에 DATABASE_URL을 더하면 Reload env
printf '\n# Supabase 데이터베이스 (서버에서만 읽어요)\nDATABASE_URL=%s\n' "$DBURL" >> "$PROJ/.env.local"; sleep 4
cp "$HERE/try.mjs" "$HERE/try2.mjs" "$HERE/try3.mjs" "$PROJ/"
(cd "$PROJ" && node --env-file=.env.local try.mjs > "$CAP/try1.txt"; node try.mjs > "$CAP/try-noenv.txt" 2>&1 || true
 node --env-file=.env.local try2.mjs > "$CAP/try2.txt"; node --env-file=.env.local try3.mjs > "$CAP/try3.txt" 2>&1 || true)
psqlq -c "delete from menus where id > 4;" || true

# 5. getMenus 첫 모양(rows를 그대로 Menu로): 라떼가 품절인데 주문 버튼이 보여요. tsc는 조용해요
mkdir -p "$PROJ/lib"; git -C /home/claude/w/next-cafe show s114:lib/db.ts > "$PROJ/lib/db.ts"; cp "$HERE/variants/menus-first.ts" "$PROJ/data/menus.ts"; sleep 3
VH=2500 shot http://localhost:3114/menu "$CAP/shots/first-menu.png" '[{"wait":1500}]'
devoff

# 6. s114 끝 모양: /menu, /admin 메뉴 추가와 품절, psql로 표 확인, /api/menus
/home/claude/w/use.sh s114 "$PROJ"; dev dev-s114.log
VH=2500 shot http://localhost:3114/menu "$CAP/shots/final-menu.png" '[{"wait":1500}]'
shot http://localhost:3114/admin "$CAP/shots/final-admin-add.png" '[{"fill":"input[name=name]","value":"바닐라라떼"},{"fill":"input[name=price]","value":"6000"},{"click":"text=메뉴 추가"},{"text":"바닐라라떼 메뉴를 추가했어요"}]'
psqlq -c "select id, name, price, sold_out from menus order by id;" > "$CAP/psql-after-add.txt"
shot http://localhost:3114/admin "$CAP/shots/final-admin-toggle.png" '[{"click":"li:has-text(\"모카\") button"},{"wait":1500}]'
psqlq -c "select id, name, price, sold_out from menus order by id;" > "$CAP/psql-after-toggle.txt"
curl -s localhost:3114/api/menus > "$CAP/api-menus.json"; devoff

# 7. 오류: DATABASE_URL 없음(dev), 값을 다시 넣으면 Reload env, 틀린 비밀번호(dev를 다시 켜야 새 값을 써요)
cp "$PROJ/.env.local" /tmp/env114.good; grep -v DATABASE_URL /tmp/env114.good > "$PROJ/.env.local"
dev dev-nourl.log; shot http://localhost:3114/menu "$CAP/shots/err-nourl.png" '[{"wait":2500}]'
cp /tmp/env114.good "$PROJ/.env.local"; sleep 3; shot http://localhost:3114/menu "$CAP/shots/after-reload.png" '[{"wait":1500}]'
sed -i "s#postgres:$DBPW@#postgres:wrongpass@#" "$PROJ/.env.local"; sleep 3
shot http://localhost:3114/admin /tmp/x.png '[{"click":"li:has-text(\"모카\") button"},{"wait":2000}]'   # 옛 Pool이 남아 그대로 저장돼요
devoff; dev dev-wrongpw.log; shot http://localhost:3114/menu "$CAP/shots/err-wrongpw.png" '[{"wait":2500}]'; devoff
cp /tmp/env114.good "$PROJ/.env.local"

# 8. globalThis가 없을 때와 있을 때 Pool 개수(lib/db.ts에 console.log를 잠깐 넣어요)
#    없을 때: lib/db.ts를 4번 저장하며 /admin 품절 버튼 누르기 -> dev-noglobal.log의 "새 Pool을 만들어요" 10번
#    있을 때: 같은 순서 -> dev-global.log 2번 그대로. 끝나면 git checkout lib/db.ts

# 9. next build: 성공, DATABASE_URL 없음, 클라이언트 컴포넌트가 lib/db를 import, NEXT_PUBLIC_DATABASE_URL
b() { (cd "$PROJ" && rm -rf .next && npm run build > "$CAP/$1" 2>&1; echo "exit $?" >> "$CAP/$1"); }
b build-ok.log
grep -v DATABASE_URL /tmp/env114.good > "$PROJ/.env.local"; b build-nourl.log; cp /tmp/env114.good "$PROJ/.env.local"
cp "$HERE/variants/KioskBoard-bad.tsx" "$PROJ/components/KioskBoard.tsx"; b build-serveronly.log
cp "$HERE/variants/KioskBoard-leak.tsx" "$PROJ/components/KioskBoard.tsx"; echo "NEXT_PUBLIC_DATABASE_URL=$DBURL" >> "$PROJ/.env.local"; b build-leak.log
(cd "$PROJ" && grep -o 'postgresql://[^"]*' .next/static/chunks/*.js > "$CAP/leak-cmd.txt"; git checkout components/KioskBoard.tsx); cp /tmp/env114.good "$PROJ/.env.local"

# 9-1. 메뉴 삭제(s114, s114-move 위에 더한 커밋): 바닐라라떼를 다시 넣고 /admin의 삭제를 눌러요.
#      글꼴은 NEXT_FONT_GOOGLE_MOCKED_RESPONSES=/home/claude/w/fontmock/fontmock.js와 127.0.0.1:3912의 mock.woff2로 받아요.
/home/claude/w/use.sh s114 "$PROJ"
psqlq -q -c "delete from menus where id > 4; alter table menus alter column id restart with 5; update menus set sold_out = (id in (2,3));"
dev dev-del.log
shot http://localhost:3114/admin "$CAP/shots/final-admin-del-before.png" '[{"fill":"input[name=name]","value":"바닐라라떼"},{"fill":"input[name=price]","value":"6000"},{"click":"text=메뉴 추가"},{"text":"바닐라라떼 메뉴를 추가했어요"}]'
shot http://localhost:3114/admin "$CAP/shots/final-admin-del-after.png" '[{"click":"li:has-text(\"바닐라라떼\") button:has-text(\"삭제\")"},{"wait":2500}]'
psqlq -c "select id, name, price, sold_out from menus order by id" > "$CAP/psql-after-delete.txt"
devoff

# 10. tools/out으로 옮기면서 색 코드를 지우고 비밀번호를 가려요
# for f in *.txt *.log *.json; do sed -E "s/\x1b\[[0-9;]*[A-Za-z]//g; s/\r//g; s/postgres:$DBPW@/postgres:pos●●●●●@/g; s/postgres:wrongpass@/postgres:wro●●●●●@/g" $f > $HERE/out/$f; done
