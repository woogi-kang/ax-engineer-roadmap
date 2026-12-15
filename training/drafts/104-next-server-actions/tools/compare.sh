#!/bin/bash
# compare.sh: createMenu 끝 줄을 넷으로 바꿔 가며 build, start 하고 메뉴를 하나 더한 뒤 각 주소에 새 메뉴가 보이는지 세요.
# PROJ(기본 ~/next-cafe)는 104 끝 모양이어야 해요. app/admin/actions.ts와 data/menus.json은 끝나면 처음 모양으로 되돌려요.
PROJ=${PROJ:-$HOME/next-cafe}; PORT=${PORT:-3000}; HERE=$(cd "$(dirname "$0")" && pwd)
cd "$PROJ" || exit 1
killtree() { for c in $(pgrep -P $1); do killtree $c; done; kill $1 2>/dev/null; }
cp app/admin/actions.ts /tmp/actions.ts.orig; cp data/menus.json /tmp/menus.json.orig
for V in none refresh revalidatePath updateTag; do
  cp /tmp/menus.json.orig data/menus.json
  case $V in
    none) IMP=''; CALL='';;
    refresh) IMP='import { refresh } from "next/cache";'; CALL='  refresh();';;
    revalidatePath) IMP='import { revalidatePath } from "next/cache";'; CALL='  revalidatePath("/admin");';;
    updateTag) IMP='import { updateTag } from "next/cache";'; CALL='  updateTag("menus");';;
  esac
  printf '"use server";\n\n%s\nimport { addMenu } from "@/data/menus";\n\nexport async function createMenu(formData: FormData) {\n  const name = String(formData.get("name"));\n  const price = Number(formData.get("price"));\n  await addMenu(name, price);\n%s\n}\n' "$IMP" "$CALL" > app/admin/actions.ts
  npx next build > /tmp/build-$V.log 2>&1 || { echo "build 실패: $V"; continue; }
  npx next start -p $PORT > /tmp/start-$V.log 2>&1 &
  SP=$!
  for i in $(seq 1 30); do grep -q Ready /tmp/start-$V.log && break; sleep 0.5; done
  PORT=$PORT bash "$HERE/post.sh" 바닐라라떼 5800 > /dev/null
  sleep 1
  echo "== $V"
  echo "/admin     $(curl -s http://localhost:$PORT/admin | grep -c 바닐라라떼)"
  echo "/menu      $(curl -s http://localhost:$PORT/menu | grep -c 바닐라라떼)"
  echo "/api/menus $(curl -s http://localhost:$PORT/api/menus | grep -c 바닐라라떼)"
  echo "menus.json $(grep -c 바닐라라떼 data/menus.json)"
  killtree $SP; sleep 1
done
cp /tmp/actions.ts.orig app/admin/actions.ts; cp /tmp/menus.json.orig data/menus.json
