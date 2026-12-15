#!/bin/bash
# 브라우저 JS가 Server Action을 부를 때와 같은 요청(Next-Action 머리글)을 curl로 보내 돌려받은 값을 봐요.
# npm run dev를 켠 뒤 /cart와 /admin을 한 번씩 열어 두고 쳐요.
#   bash tools/action.sh place '[{"menuId":1,"qty":2}]' '하늘'   # placeOrder(장바구니 JSON, 이름)
#   bash tools/action.sh toggle 3                                # toggleSoldOut(메뉴 번호)
# PORT(기본 3000)와 PROJ(기본 ~/next-cafe)로 주소와 프로젝트 폴더를 바꿔요.
BASE=http://localhost:${PORT:-3000}
MAN=$(find "${PROJ:-$HOME/next-cafe}/.next" -path "*server/server-reference-manifest.json" | head -1)
aid() { python3 -c "import json,sys;d=json.load(open(sys.argv[1]))['node'];print([k for k,v in d.items() if v['exportedName']==sys.argv[2]][0])" "$MAN" "$1"; }
if [ "$1" = place ]; then
  # FormData 칸은 _1_ 이름으로 먼저, 인자 목록 0은 맨 뒤에 보내요(React가 보내는 순서)
  curl -s -X POST "$BASE/cart" -H "Origin: $BASE" -H "Accept: text/x-component" -H "Next-Action: $(aid placeOrder)" \
    --form-string "_1_items=$2" --form-string "_1_customer=$3" --form-string '0=[{"message":""},"$K1"]' | grep -v '^0:\|^1:D'
elif [ "$1" = toggle ]; then
  curl -s -X POST "$BASE/admin" -H "Origin: $BASE" -H "Accept: text/x-component" -H "Next-Action: $(aid toggleSoldOut)" \
    --form-string "0=[$2]" -o /dev/null -w "HTTP %{http_code}\n"
fi
