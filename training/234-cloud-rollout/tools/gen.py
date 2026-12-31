"""Generates every slide of "조금씩 배포하고 되돌리기" (AWS와 GCP 13강) and slides/deck.json.

Story: v2 went to everyone at once and a quarter of the orders failed; the old image had lost its name. Part 1 gives every image its own
tag. Part 2 sends 5% to v2 with nginx, compares both versions, and measures that a reload drops nothing. Part 3 writes the limits down
before the deploy and lets rollout.py raise or roll back. Part 4 is the small shop: two requests say nothing. Part 5 is what an image
cannot undo, a renamed column, and the add, copy, drop order. Part 6 reads the real commands and chooses a method.

Real output: tools/demo.py (tools/out/*). Code is read from start/ and project/. The gcloud and aws commands were read in the documents
and not run.
Roles: old version slate, new version teal, traffic split purple, limits orange, right green, wrong red; AWS orange, GCP blue in part 6.
Stageshow principles: one focal terminal, code or picture a slide; labels sit on the thing; the notes explain, the slide keeps one caption;
comparisons change one thing (the same traffic, 100% and 5%).
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa: E402,F403

d = deck(sys.argv[1], "조금씩 배포하고 되돌리기", 13)
OLD, NEW, SPLIT, RULE, BAD = DATA, ME, NET, OR, ERR
RUNN = " 출력은 2026년 12월 31일에 내 컴퓨터의 Docker로 실행한 결과예요."
DOCS = " 이 명령은 2026년 12월 31일에 공식 문서로 확인했고, 실제 계정에서는 실행하지 않았어요."
N = json.load(open(os.path.join(HERE, "out", "numbers.json"), encoding="utf-8"))
MIN = json.load(open(os.path.join(HERE, "out", "minute.json"), encoding="utf-8"))
ORDER = ["cover", "toc", "hook", "latest", "tags", "map", "split", "smoke", "five", "minute", "reload", "rules", "judge", "rollback", "fixed", "swap", "after",
         "few", "odds", "small", "rename", "why", "expand", "both", "move", "steps", "ways", "gcloud", "ecs", "express", "work", "skip", "trouble", "recap", "cheatsheet"]


def fails(lines, kind="주문"):
    """(sent, failed) of one kind from the output of traffic.py."""
    l = next(l for l in lines if l.startswith(kind))
    return tuple(int(n) for n in re.findall(r"\d+", l))


def table_(y, cols, rows, order=1, fs=30, rowh=96, colors=None, mono=()):
    return table(96, y, 1728, cols, rows, fs=fs, rowh=rowh, attrs=STAGGER(order, 70), colors=colors, mono_cols=mono)


# cover ---------------------------------------------------------------------------------------------------------------
art = [T(1080, 236, "v2로 보내는 요청", 34, "#DDE2EC", attrs=rise(1))]
for k, (n, w, col, t) in enumerate(((5, 60, "#5FD3D9", "기준 확인"), (25, 200, "#5FD3D9", "기준 확인"), (100, 620, "#5FD3D9", "배포 완료"), (0, 8, "#FF8A80", "기준을 넘으면"))):
    y = 310 + k * 124
    art += [f'<div{WIPE(2 + (k == 3))} style="position:absolute;left:1080px;top:{y}px;width:{w}px;height:78px;border-radius:10px;background:{col}"></div>',
            T(1080 + min(w, 200) + 24 if n < 100 else 1110, y + 12, f"{n}% &#160; {t}", 36, "#F6F5F1" if n < 100 else INK, attrs=fade(2 + (k == 3)))]
d.cover(["조금씩 배포하고", "되돌리기"], ["새 버전에 문제가 있어도", "적은 주문만 실패하게 해요"], art,
        "새 버전을 일부 요청에만 먼저 보내고, 문제가 있으면 이전 버전으로 되돌리는 방법을 배워요. 6강에서 이미지를 클라우드에 배포하는 명령을 읽었어요. 새 버전을 모두에게 한 번에 보내면, 새 버전에 오류가 있을 때 모든 고객이 겪게 돼요. 오늘은 내 컴퓨터의 Docker에서 v1과 v2를 함께 실행하고 nginx로 요청을 나눠요. 되돌리는 기준을 먼저 정해 두고, 비율을 올리거나 되돌리는 일은 스크립트에 맡겨요. 클라우드 계정과 카드는 필요 없어요.")

# part 1 --------------------------------------------------------------------------------------------------------------
E1 = "1. 되돌릴 이미지에 이름 붙이기"
sent, bad = fails(out_lines("once"))
o = d.page("hook", E1, "v2를 배포하자 주문 네 건 중 한 건이 실패했어요")
t = Term(96, 200, 1728, rows_all("once"), 50, "터미널 · 고객 대신 1초에 50번씩 요청을 보냈어요", sid="hook")
c = Code(96, 200 + t.h + 40, 1728, "DISCOUNTS = {1: 10, 2: 0, 3: 20}\n…\n        price = product[\"price\"] * (100 - DISCOUNTS[order.product_id]) // 100", "app/main.py · v2에서 추가한 할인", "py", 35, attrs=rise(2))
o += [t.html(), t.box(1, 2, f"실패 {bad}건", BAD), c.html(), c.box(3, 0, "{1: 10, 2: 0, 3: 20}", BAD)]
o.append(caption(200 + t.h + c.h + 100, "4번 상품인 가위의 할인율이 빠져서, 가위를 주문하면 KeyError로 500이 나요.", 3, size=42))
d.save("hook", o, "v2에는 상품마다 할인율을 적용하는 코드가 들어 있어요. 개발자는 1번 상품을 주문해 보고 할인된 금액이 맞는 것을 확인한 다음 모든 고객에게 배포했어요. 그런데 할인율을 적은 딕셔너리에 4번 상품인 가위가 없어요. 가위를 주문하면 KeyError가 나고 고객은 500 오류를 받아요. 상품 네 개를 고르게 주문하는 요청을 20초 동안 보냈더니 "
       f"주문 {sent}건 가운데 {bad}건이 실패했어요. 상품 목록은 한 건도 실패하지 않아서 화면만 보면 잘 되는 것처럼 보여요." + RUNN, part=("p1", "되돌릴 이미지에 이름 붙이기"))

o = d.page("latest", E1, "latest로 다시 만들면 이전 이미지는 목록에서 사라져요")
L = out_lines("latest")
rows = [("cmd", l[2:]) if l.startswith("$ ") else ("out", l) for l in L]
t = Term(96, 200, 1728, rows, 34, "터미널 · v1과 v2를 같은 이름으로 만들었어요", sid="latest")
ids = [l.split()[1] for l in L if l.startswith("shop-latest:")]
o += [t.html(), t.box(1, t.find(ids[0]), ids[0], OLD), t.box(2, t.find(ids[1]), ids[1], NEW)]
o.append(caption(200 + t.h + 56, f"둘째 목록에는 {ids[0]}이 없어요. 되돌리려면 v1 코드를 찾아 이미지를 다시 만들어야 해요.", 3, size=38))
o.append(caption(200 + t.h + 140, "고객의 주문이 실패하는 동안 어느 커밋이 v1이었는지부터 찾게 돼요.", 4, BAD, 38))
d.save("latest", o, "이전 버전으로 되돌리려면 이전 이미지가 어느 것인지 알아야 해요. 태그를 적지 않으면 이미지 이름은 latest가 돼요. 같은 이름으로 다시 만들면 latest가 새 이미지를 가리키고, 이전 이미지에는 이름이 남지 않아요. 두 목록의 ID를 비교해 보면 앞의 이미지가 사라졌어요. Docker 버전에 따라 이름 자리에 none이라고 나오기도 해요. 그때도 none이 여러 개면 어느 것이 v1인지 알 수 없어요. 이미지 저장소에 올렸을 때도 마찬가지라, latest만 올리면 되돌릴 이미지를 고르기 어려워요." + RUNN)

o = d.page("tags", E1, "이미지마다 다른 태그를 붙이고, 덮어쓰지 못하게 해요")
t = Term(96, 200, 1728, rows_all("tags"), 35, "터미널", sid="tags")
c = Code(96, 200 + t.h + 34, 1728, "gcloud artifacts repositories update shop --location=asia-northeast3 --immutable-tags\naws ecr put-image-tag-mutability --repository-name shop-api --image-tag-mutability IMMUTABLE",
         "읽기만 해요 · 이미 있는 태그로 올리면 거절하는 설정", "sh", 28, attrs=rise(2))
o += [t.html(), t.box(1, 0, "shop-rollout:v2", NEW), t.box(1, t.find("shop-rollout:v1 "), "shop-rollout:v1", OLD), c.html(), c.mark(2, 0, "--immutable-tags", GCP), c.mark(2, 1, "IMMUTABLE", AWS)]
o.append(caption(200 + t.h + c.h + 86, "회사에서는 GitHub Actions가 커밋 번호를 태그로 붙여요. 이미지만 보고도 어느 코드인지 찾을 수 있어요.", 3, size=36))
d.save("tags", o, "이미지를 만들 때마다 다른 태그를 붙이면 이전 이미지가 이름과 함께 남아요. 실습에서는 v1, v2처럼 붙여요. 회사에서는 커밋 번호를 많이 써요. FastAPI 23강의 워크플로가 커밋 번호 태그를 붙였어요. 태그를 붙여도 누군가 같은 태그로 다시 올리면 내용이 바뀌어요. 그래서 이미지 저장소에 태그를 덮어쓰지 못하게 하는 설정을 켜요. 위 줄은 GCP의 Artifact Registry, 아래 줄은 AWS의 ECR이에요. 이 설정을 켜면 이미 있는 태그로 올리는 요청을 거절해요." + DOCS)

o = d.page("map", E1, "두 버전을 함께 실행하고 nginx가 요청을 나눠요")
o.append(plate(96, 380, 250, 170, "#FFFFFF", INK, 16, rise(1), cell("고객 요청", 38, INK)))
o.append(arrow(356, 465, 476, 465, INK, 1, 6, 20))
o.append(plate(490, 360, 330, 210, "#FFFFFF", SPLIT, 16, rise(1), cell("nginx", 44, SPLIT, True) + cell("비율대로 나누기", 30, SUB), 5))
o.append(arrow(830, 430, 1062, 300, OLD, 2, 8, 0) + label(915, 338, "95%", OLD, 2, 36))
o.append(arrow(830, 500, 1062, 630, NEW, 2, 4, 0) + label(915, 594, "5%", NEW, 2, 36))
o.append(svgpath("way-old", "M830,430 L1062,300") + svgpath("way-new", "M830,500 L1062,630"))
o.append(f'<div{PATH(2, "way-old")} style="position:absolute;left:1046px;top:284px;width:32px;height:32px;border-radius:50%;background:{OLD}"></div>'
         f'<div{PATH(2, "way-new")} style="position:absolute;left:1046px;top:614px;width:32px;height:32px;border-radius:50%;background:{NEW}"></div>')
o.append(plate(1066, 220, 330, 160, "#FFFFFF", OLD, 16, rise(2), cell("stable", 42, OLD, True) + cell("이전 버전 v1", 30, SUB), 5))
o.append(plate(1066, 550, 330, 160, "#FFFFFF", NEW, 16, rise(2), cell("canary", 42, NEW, True) + cell("새 버전 v2", 30, SUB), 5))
o.append(arrow(1406, 300, 1550, 420, INK, 2, 5, 18) + arrow(1406, 630, 1550, 510, INK, 2, 5, 18))
o.append(plate(1560, 380, 264, 170, "#FFFFFF", INK, 16, rise(2), cell("PostgreSQL", 36, INK) + cell("함께 써요", 30, SUB)))
o.append(plate(490, 780, 906, 130, "#FFF6E6", RULE, 16, rise(3), cell("rollout.py: 기록을 읽고 기준과 비교해 비율을 바꿔요", 34, RULE), 4))
o.append(arrow(600, 580, 600, 768, RULE, 3, 5, 18) + arrow(710, 768, 710, 582, RULE, 3, 5, 18))
o.append(T(420, 650, "요청 기록", 30, RULE, attrs=fade(3)) + T(734, 650, "비율 바꾸기", 30, RULE, attrs=fade(3)))
o.append(caption(948, "클라우드에서는 로드 밸런서가 요청을 나누고, 배포 서비스가 기준을 보고 비율을 바꿔요.", 4, size=34))
d.save("map", o, "실습에서는 두 버전을 함께 실행하고 nginx가 요청을 나눠요. nginx는 Docker 3강에서 리버스 프록시로 썼어요. 이번에는 똑같은 앱 두 개로 요청을 나누는 로드 밸런서로 써요. stable은 지금 모든 고객이 쓰는 버전이고, canary는 새 버전이에요. 새 버전을 일부 요청에만 먼저 보내는 배포 방법을 카나리 배포라고 해요. rollout.py는 nginx가 남긴 요청 기록에서 두 버전의 결과를 세고, 미리 정한 기준과 비교해서 비율을 올리거나 0으로 바꿔요. 두 버전이 데이터베이스 하나를 함께 쓴다는 점은 다섯 번째 파트에서 다시 나와요.")

# part 2 --------------------------------------------------------------------------------------------------------------
E2 = "2. 요청 5%만 새 버전으로 보내기"
o = d.page("split", E2, "split.conf의 숫자 하나로 비율을 정해요")
c = Code(96, 200, 730, "split_clients $request_id $target {\n    5%  canary;\n    *    stable;\n}", "door/split.conf", "nginx", 32)
c2 = Code(850, 200, 974, S("start/door/shop.conf", "log_format"), "door/shop.conf의 뒷부분", "nginx", 25, lh=1.6)
o += [c.html(), c2.html(), c.mark(1, 1, "5%", SPLIT), c.mark(1, 0, "$target", NEW), c2.mark(2, c2.find("proxy_pass"), "$target", NEW), c2.mark(3, c2.find("log_format"), "$target", NEW)]
o.append(sides(96, 200 + c.h + 50, 730, [("요청마다 버전을 정해요", "$request_id는 요청마다 다른 글자예요. nginx가 이 글자로 5%를 골라 $target에 canary를 넣어요.", SPLIT, 1),
                                         ("정한 버전으로 넘겨요", "proxy_pass가 $target에 적힌 서버로 요청을 보내요.", NEW, 2)], 34, 32))
o.append(caption(900, "기록에도 $target을 남겨야 오류가 어느 버전에서 났는지 나눠 셀 수 있어요.", 3, size=36))
d.save("split", o, "비율은 split.conf 파일에 따로 적어요. split_clients는 요청을 비율대로 나누는 nginx 설정이에요. 첫 줄의 $request_id는 nginx가 요청마다 새로 만드는 글자예요. 이 글자를 숫자로 바꿔 5%에 들면 $target에 canary를, 나머지는 stable을 넣어요. 오른쪽 shop.conf는 $target에 적힌 서버로 요청을 넘기고, 같은 값을 기록에도 남겨요. 요청마다 새로 고르기 때문에 한 고객이 이번에는 v1을, 다음에는 v2를 쓸 수 있어요. 고객마다 한 버전을 계속 쓰게 하려면 $request_id 자리에 회원 번호 같은 고정된 값을 넣어요. upstream에 weight를 적는 방법도 있지만, 어느 버전이 답했는지 남기려면 설정이 더 필요해서 이 방법을 골랐어요. 화면에 없는 shop.conf의 윗부분에는 컨테이너의 주소를 1초마다 다시 찾는 resolve가 있어요. 이 설정이 없으면 새 버전의 컨테이너가 꺼졌을 때 nginx가 설정을 다시 읽지 못해서 0%로 되돌릴 수 없어요.", part=("p2", "요청 5%만 새 버전으로 보내기"))

o = d.page("smoke", E2, "고객에게 보내기 전에 새 버전에 직접 요청해 봐요")
t = Term(96, 200, 1728, rows_all("smoke"), 38, "터미널 · 18201번은 새 버전으로 바로 연결돼요", sid="smoke")
o += [t.html(), t.box(1, 1, "18201", NEW), t.box(2, t.find('"total":8100'), '"total":8100', OK)]
y = 200 + t.h + 50
o.append(sides(96, y, 1728, [("4,500원짜리 노트 두 권이 10% 할인돼서 8,100원이에요", "켜지는지, 데이터베이스에 연결되는지, 금액이 맞는지 고객의 요청 없이 확인했어요.", OK, 2),
                             ("가위를 주문해 보지 않아서 오류는 못 찾았어요", "직접 해 보는 시험은 생각해 낸 경우만 확인해요. 고객의 실제 요청에는 네 상품이 모두 들어 있어요.", BAD, 3)], 40, 36))
o.append(caption(930, "Cloud Run에서는 --tag, ECS에서는 테스트용 리스너가 같은 일을 해요.", 4, size=34))
d.save("smoke", o, "비율을 올리기 전에 새 버전에 직접 요청을 보내 봐요. compose 파일에서 canary만 18201번 포트를 열어 뒀어요. 버전을 확인하고 1번 상품을 두 개 주문했더니 할인된 금액이 나왔어요. 여기서 서버가 켜지지 않거나 금액이 틀리면 고객에게 한 건도 보내지 않고 멈출 수 있어요. 하지만 이 시험은 통과했는데도 가위의 오류는 남아 있어요. 사람이 고른 요청만 보냈기 때문이에요. 그래서 다음 단계로 실제 요청의 일부를 보내요. Cloud Run은 태그를 붙인 버전에 따로 주소를 주고, ECS는 테스트용 요청을 받는 자리를 따로 만들 수 있어요." + RUNN)

F = out_lines("five")
s_, c_ = (next(l for l in F if l.startswith(k)) for k in ("stable", "canary"))
_, f5 = fails(F)
o = d.page("five", E2, "전체로 보면 작은 오류율이 새 버전만 보면 12%예요")
t = Term(96, 200, 1728, rows_all("five"), 36, "터미널 · 5%로 바꾸고 1초에 50번씩 20초", sid="five")
o += [t.html(), t.box(1, t.find("stable"), re.search(r"오류율 +[\d.]+%", s_)[0], OK), t.box(2, t.find("canary"), re.search(r"오류율 +[\d.]+%", c_)[0], BAD)]
y = 200 + t.h + 50
allrate = f5 / 1000 * 100
o.append(sides(96, y, 1728, [(f"두 버전을 합치면 1,000건 가운데 {f5}건, {allrate:.1f}%예요", "전체 오류율만 보면 새 버전 때문인지, 원래 있던 오류인지 구분하기 어려워요.", INK, 3),
                             ("같은 시간의 v1과 비교해요", "데이터베이스가 느려졌다면 두 버전이 함께 나빠져요. v2만 나쁘면 새 버전을 의심해요.", OK, 4)], 40, 36))
o.append(caption(935, "p95는 요청 100건을 빠른 순서로 세웠을 때 95번째 시간이에요. 느린 쪽 5%를 볼 때 써요.", 5, size=34))
assert re.search(r"오류율 +12\.", c_), c_
d.save("five", o, f"5%로 바꾸고 요청 1,000건을 보냈어요. 주문 500건 가운데 실패한 것은 {f5}건이에요. 모두에게 보냈을 때보다 훨씬 적어요. measure.py는 nginx 기록을 $target으로 나눠서 세요. 전체로 보면 오류율이 {allrate:.1f}%라 눈에 잘 띄지 않는데, 새 버전만 보면 {re.search(r'[\d.]+%', c_)[0]}예요. 같은 시간의 이전 버전은 한 건도 실패하지 않았어요. 배포 전과 후를 비교하면 그사이 바뀐 요청량이나 데이터베이스 상태까지 섞여요. 같은 시간에 두 버전을 나란히 비교하면 새 버전 때문에 생긴 차이만 볼 수 있어요. 구글의 SRE 워크북도 전후 비교보다 이 방법을 권해요. 요청을 무작위로 나누니 몇 건이 새 버전으로 가는지는 실행할 때마다 달라요." + RUNN)

A = sorted(fails(r)[1] for r in MIN["all"])
C = sorted(fails(r)[1] for r in MIN["canary"])
o = d.page("minute", E2, "같은 1분 동안 실패한 주문을 비교했어요")
for k, (h_, s2, v, col) in enumerate((("모두에게 한 번에", "사람이 알아채고 되돌릴 때까지 계속 실패해요", A[1], BAD), ("5%부터, 기준을 넘으면 되돌리기", "rollout.py가 0%로 바꾼 뒤에는 실패가 없어요", C[1], OK))):
    y = 230 + k * 250
    o.append(T(96, y, h_, 42, INK, attrs=rise(k + 1)) + T(96, y + 176, s2, 30, SUB, attrs=rise(k + 1), weight=400))
    w = max(1300 * v / A[1], 14)
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:96px;top:{y + 74}px;width:{w:.0f}px;height:86px;border-radius:10px;background:{col}"></div>')
    o.append(T(96 + w + 28, y + 80, f"{v}건", 52, col, attrs=COUNT(k + 1)))
o.append(caption(760, f"1초에 50번씩 1분, 주문은 {fails(MIN['all'][0])[0]:,}건이에요. 세 번 실행한 가운데 값이에요(각각 {A[0]}~{A[2]}건, {C[0]}~{C[2]}건).", 3, size=34))
o.append(caption(850, "실패가 아예 없어지지는 않아요. 피해를 적게 하고 빨리 멈추는 방법이에요.", 4, BAD, 38))
d.save("minute", o, f"같은 v2를 두 가지 방법으로 배포하고 1분 동안 실패한 주문을 셌어요. 모두에게 한 번에 보냈을 때는 가운데 값이 {A[1]}건이에요. 이 숫자는 사람이 알아챌 때까지 계속 늘어나요. 5%부터 보내고 기준을 넘으면 되돌리게 했을 때는 {C[1]}건이에요. 판단은 다음 파트에서 만들 rollout.py가 했어요. 조금씩 배포해도 처음 몇 건은 실패해요. 오류를 봐야 되돌릴 수 있기 때문이에요. 결제처럼 한 건도 실패하면 안 되는 기능은 배포 전 테스트를 더 촘촘히 하고, 다음에 볼 기능 스위치도 함께 써요. 세 번씩 실행했고 요청을 나누는 것이 무작위라 숫자는 매번 달라요." + RUNN)

rl = [sum(fails(r, k)[1] for k in ("목록", "주문")) for r in N["reload20"]]
rs = sorted(sum(fails(r, k)[1] for k in ("목록", "주문")) for r in N["restart"])
assert rl == [0, 0, 0], rl
slow = [x.split() for x in N["slow"]]
assert all(x[0] == "200" for x in slow)
o = d.page("reload", E2, "reload로 비율을 바꾸면 처리 중인 요청이 끊기지 않아요")
t = Term(96, 200, 1728, [("cmd", "docker compose exec door nginx -s reload")], 40, "터미널 · 비율을 바꾼 뒤 설정 다시 읽기", sid="reload")
o += [t.html(), t.mark(1, 0, "reload", SPLIT)]
y = 200 + t.h + 46
R = [["30초 동안 reload 20번", "1,500건 가운데 0건"], ["2초 넘게 걸리는 요청을 처리하는 동안 reload", f"200으로 끝까지 답했어요 ({float(sorted(slow, key=lambda q: float(q[1]))[1][1]):.1f}초)"], ["30초 동안 컨테이너 다시 시작 1번", f"1,500건 가운데 {rs[1]}건"]]
o.append(table_(y, [("바꾼 방법", 960), ("실패한 요청", 768)], R, 2, 38, 118, {(0, 1): OK, (1, 1): OK, (2, 1): BAD}))
o.append(caption(under(y, R, 118), "이전 설정으로 일하던 프로세스는 맡은 요청을 끝낸 뒤에 종료돼요.", 3, size=38))
d.save("reload", o, f"split.conf를 고친 뒤에는 nginx가 설정을 다시 읽게 해요. nginx는 새 설정에 오류가 없는지 먼저 확인하고, 새 설정을 쓰는 프로세스를 시작해요. 이전 프로세스는 새 요청을 받지 않고, 처리하던 요청을 끝낸 다음 종료돼요. 1초에 50번씩 요청을 보내면서 reload를 스무 번 했는데 세 번 모두 실패가 없었어요. 데이터베이스를 잠가 2초 넘게 걸리게 만든 요청도 끝까지 처리됐어요. 반면 컨테이너를 다시 시작하면 그동안 연결할 곳이 없어서 실패해요. 가운데 값이 {rs[1]}건이고 {rs[0]}건에서 {rs[2]}건 사이였어요. 비율을 바꿀 때는 docker compose restart를 쓰지 마세요." + RUNN)

# part 3 --------------------------------------------------------------------------------------------------------------
E3 = "3. 기준을 정하고 스크립트에 맡기기"
o = d.page("rules", E3, "되돌리는 기준을 배포하기 전에 파일에 적어요")
c = Code(96, 200, 800, S("project/rules.json"), "rules.json", "json", 34)
o.append(c.html())
RL = [("steps", "비율을 올리는 순서예요", SPLIT), ("watch_seconds", "단계마다 40초를 지켜보고, 5초마다 확인해요", INK), ("min_requests", "새 버전이 60건보다 적게 받았으면 통과시키지 않아요", RULE), ("stop_errors", "오류가 3건 이상이고 오류율이 1%를 넘으면 바로 되돌려요", BAD), ("max_p95_ms", "느려진 것도 되돌리는 이유예요", RULE)]
for k, (key, s2, col) in enumerate(RL):
    i = c.find(f'"{key}"')
    o.append(c.mark(k + 1, i, f'"{key}"', col))
    o.append(tag(930, c.y(i), s2, col, k + 1, 31))
o.append(caption(200 + c.h + 46, "배포를 시작한 뒤에 정하면 “조금만 더 보자”고 미루기 쉬워요. 숫자는 팀에서 함께 정해요.", 5, size=38))
o.append(caption(200 + c.h + 124, "40초와 60건은 실습을 빨리 끝내려고 고른 값이에요. AWS 문서는 5~10%로 시작해 10~30분 보라고 권해요.", 5, SUB, 32))
d.save("rules", o, "되돌리는 기준은 배포하기 전에 적어요. 오류가 나기 시작한 뒤에 정하면 원인을 조금만 더 찾아보자며 결정을 미루게 돼요. 5%, 25%, 100% 순서로 올리고 단계마다 40초를 지켜봐요. 오류가 세 건 이상이고 오류율이 1%를 넘으면 40초를 기다리지 않고 되돌려요. 통과시킬 때는 새 버전이 요청을 60건 이상 받았는지도 확인해요. 여기 적은 숫자는 실습을 빨리 끝내려고 고른 값이에요. AWS의 ECS 카나리 문서는 요청의 5~10%로 시작하고, 단계마다 보통 10~30분을 보라고 해요. 기준은 평소 오류율보다 조금 높게 잡아야 해요. 평소에도 오류가 0.5% 나는 서비스에 0.1%를 적으면 매번 되돌아가요.", part=("p3", "기준을 정하고 스크립트에 맡기기"))

o = d.page("judge", E3, "나쁜 버전은 빨리 멈추고, 좋은 버전은 끝까지 보고 통과시켜요")
c = Code(96, 200, 1080, S("project/rollout.py", "def judge", 15), "rollout.py", "py", 27)
o.append(c.html())
for k, (n, x, col) in enumerate((('return "오류율 초과"', "기다리지 않고 되돌려요", BAD), ('return "기다리기"', "40초가 될 때까지 다시 확인해요", INK), ('return "요청 부족"', "판단할 만큼 못 봤어요", RULE), ('return "통과"', "다음 비율로 올려요", OK))):
    i = c.find(n)
    a_ = (i - 2, i - 1, i - 1, i)[k]
    o.append(c.lsp(k + 1, a_, i - a_ + 1, lt(col)))
    o.append(tag(1210, c.y(i), x, col, k + 1, 32))
o.append(lspot_off(5))
o.append(caption(200 + c.h + 40, "“통과”가 아니면 모두 0%로 되돌려요. 요청이 부족한 버전을 5%에 남겨 두지 않아요.", 5, size=36))
d.save("judge", o, "judge 함수는 새 버전의 숫자를 받아서 다음에 할 일을 정해요. 첫 번째 조건은 되돌리는 조건이에요. 오류가 세 건 이상이고 비율이 기준을 넘으면 시간이 남아 있어도 바로 되돌려요. 한두 건은 우연일 수 있어서 세 건까지는 기다려요. 두 번째는 시간이 남았으면 기다리는 조건이에요. 시간이 다 됐는데 요청이 60건보다 적으면 요청 부족이라고 답해요. 그다음 오류율과 p95를 마지막으로 확인하고, 모두 괜찮을 때만 통과예요. 요청 부족도 0%로 되돌려요. 아무도 지켜보지 않는 동안 확인이 안 된 버전이 계속 일부 고객에게 나가면 안 되기 때문이에요.")

RB = out_lines("rollback")
last = RB[-1]
o = d.page("rollback", E3, "v2를 다시 배포하자 스크립트가 스스로 되돌렸어요")
rows = [("cmd", RB[0][2:])] + [("err" if "초과" in l else "out", l) for l in RB[1:]]
t = Term(96, 200, 1728, rows, 35, "터미널 · 다른 터미널에서는 요청을 계속 보내고 있어요", sid="rollback")
o += [t.html(), t.box(1, len(rows) - 2, "오류율 초과", BAD)]
y = 200 + t.h + 44
c = Code(96, y, 830, S("project/door/split.conf"), "door/split.conf · 되돌린 뒤", "nginx", 30, attrs=rise(2))
o += [c.html()]
secs = int(re.search(r"(\d+)초", RB[-2])[1])
o.append(sides(970, y + 10, 854, [(f"{secs}초 만에 멈췄어요", "40초를 채우지 않고, 오류 3건을 확인한 때에 되돌렸어요.", BAD, 2), ("canary 줄이 없어졌어요", "다음 요청부터 모두 v1이 받아요. v2 컨테이너는 원인을 찾을 수 있게 남겨 둬요.", OLD, 3)], 34, 34))
d.save("rollback", o, f"같은 v2를 이번에는 rollout.py로 배포했어요. 다른 터미널에서는 traffic.py가 고객 대신 요청을 보내고 있어요. 5초마다 새 버전이 받은 요청과 오류를 세다가 {secs}초에 오류가 세 건이 되고 오류율이 1%를 넘었어요. 스크립트는 split.conf에서 canary 줄을 지우고 nginx에 reload를 보냈어요. 사람이 화면을 보고 있지 않아도 되돌아갔어요. v2 컨테이너는 지우지 않아요. 고객의 요청은 더 가지 않고, 컨테이너의 기록에는 오류가 남아 있어서 원인을 찾을 때 써요. 스크립트를 Ctrl+C로 멈추거나 중간에 오류가 나도 finally에서 0%로 되돌려요. 컴퓨터가 꺼지거나 터미널 창을 닫으면 finally도 실행되지 않으니 split.conf를 직접 확인해요. 새 버전의 컨테이너가 배포 중에 꺼져도 되돌아가요. nginx가 502로 응답하고, 이것도 5xx 오류로 세기 때문이에요." + RUNN)

FX = out_lines("fixed")
o = d.page("fixed", E3, "고친 v3는 5%, 25%, 100%를 지나 배포가 끝났어요")
FS = "font-family:" + MONO + ";font-size:32px;font-weight:700;line-height:1.5;color:#D4D4D4;white-space:pre;position:absolute;left:36px;top:22px"
def fix_line(tid, attrs, mid):  # noqa: E302
    parts = [("a", 'price = product["price"] * (100 - DISCOUNTS', ""), *mid, ("z", ") // 100", "")]
    return (f'<div id="{tid}"{attrs} style="position:absolute;left:96px;top:200px;width:1728px;height:92px;border-radius:16px;background:#1F1F1F">'
            + p(FS, "".join(tok(k_, e(t_).replace(" ", "&#160;"), st) for k_, t_, st in parts)) + "</div>")
morph = [fix_line("fix-a", MORPH_FROM(), [("b1", "[", f"color:{LT[BAD]}"), ("id", "order.product_id", ""), ("b2", "]", f"color:{LT[BAD]}")]),  # noqa: E305
         fix_line("fix-b", MORPH(1, "fix-a"), [("g", ".get(", f"color:{LT[OK]}"), ("id", "order.product_id", ""), ("d", ", 0)", f"color:{LT[OK]}")])]
passes = [l for l in FX if "통과" in l]
assert len(passes) == 3
rows = [("cmd", FX[0][2:])]
for l in passes:
    rows += [("dim", "…"), ("ok", l)]
rows.append(("out", FX[-1]))
t = Term(96, 324, 1728, rows, 34, "터미널 · 단계마다 마지막 줄만 옮겼어요", sid="fixed", attrs=rise(2))
o += [*morph, t.html()]
for k, (l, w) in enumerate(zip(passes, ("5%", "25%", "100%"))):
    o.append(t.box(3, t.find(l), w, SPLIT))
o.append(caption(324 + t.h + 40, "25%에서는 같은 40초 동안 요청을 다섯 배쯤 봐요. 5%에서 우연히 안 보인 오류를 여기서 한 번 더 찾아요.", 4, size=35))
d.save("fixed", o, "할인율을 적지 않은 상품은 0%로 계산하게 고치고 v3 이미지를 만들었어요. 같은 태그 v2를 다시 쓰지 않고 새 태그를 붙여요. rollout.py로 배포하니 세 단계를 모두 통과했어요. 비율을 올릴수록 같은 시간에 새 버전이 받는 요청이 늘어서, 드물게 나는 오류나 요청이 많을 때 느려지는 문제를 더 잘 볼 수 있어요. 100%에서도 40초를 지켜본 다음 배포를 마쳐요. 그때까지 v1을 실행해 두기 때문에 100%에서 문제가 나도 바로 되돌릴 수 있어요. 화면에는 단계마다 마지막 줄만 옮겼고, 실제로는 5초마다 한 줄씩 나와요." + RUNN)

o = d.page("swap", E3, "배포가 끝나면 stable도 새 버전으로 바꿔요")
W = [["배포 전", "v1 &#160;100%", "v2(실패한 버전)", ""], ["단계마다", "v1 &#160;95 → 75 → 0%", "v3 &#160;5 → 25 → 100%", "v1으로 바로 되돌려요"], ["stable 바꾸기", "v3로 새로 만들어요", "v3 &#160;100%", "고객은 canary의 v3를 써요"], ["배포 후", "v3 &#160;100%", "v3 &#160;0%", "다음 배포는 canary부터 시작해요"]]
o.append(table_(210, [("때", 280), ("stable", 420), ("canary", 430), ("", 598)], W, 1, 35, 118, {(r, 1): OLD for r in range(4)} | {(r, 2): NEW for r in range(4)}))
o.append(caption(under(210, W, 118), "요청을 받지 않는 컨테이너만 새로 만들어요. 순서가 바뀌면 고객의 요청이 켜지는 중인 서버로 가요.", 2, size=37))
o.append(caption(under(210, W, 118) + 78, "지금 버전은 .env의 STABLE과 CANARY에 적혀 있어요.", 3, SUB, 34))
d.save("swap", o, "100%를 통과한 뒤에 할 일이 하나 더 있어요. stable 컨테이너에는 아직 v1이 실행 중이에요. 이대로 두면 다음 배포에서 되돌아갈 버전이 v1이 돼요. rollout.py는 요청이 모두 canary로 가는 동안 stable을 v3로 새로 만들고, 준비가 끝나면 요청을 stable로 돌려요. 컨테이너를 새로 만드는 동안에는 요청을 받을 수 없어서, 항상 요청이 가지 않는 쪽만 바꿔요. v3를 배포하는 200초 동안 보낸 요청 10,000건은 한 건도 실패하지 않았어요. 배포가 끝나면 stable은 v3이고 canary는 비어 있는 자리가 돼요. 다음 버전은 다시 canary부터 시작해요. compose 파일은 버전을 .env의 STABLE과 CANARY에서 읽어요.")

RE = out_lines("releases")
o = d.page("after", E3, "되돌린 뒤에 확인하고 적어 둘 것")
CK = [("오류가 멈췄나요", "uv run measure.py 500에서 canary가 0건이고 stable의 오류가 평소와 같은지 봐요", OK), ("잘못 저장된 데이터가 있나요", "새 버전이 저장한 주문의 금액을 확인하고, 틀린 주문은 따로 고쳐요", BAD), ("고객에게 알려야 하나요", "실패한 주문의 수와 시간을 세고 문의 담당자에게 전해요", INK), ("다음 배포 전에 할 일", "원인, 추가할 테스트, 다시 배포할 사람을 적어요", RULE)]
for k, (h_, s2, col) in enumerate(CK):
    y = 206 + k * 118
    o.append(badge(96, y + 8, k + 1, col, k + 1, 64) + T(190, y, h_, 38, INK, attrs=rise(k + 1)) + T(190, y + 54, s2, 30, SUB, attrs=rise(k + 1), weight=400))
rows = pick("releases", ("cmd", "$ cat"), ("err", "오류율 초과"), ("err", "요청 부족"), "…", ("ok", "v3 배포 완료"))
t = Term(96, 700, 1728, rows, 30, "터미널 · rollout.py가 배포할 때마다 한 줄씩 남겨요", sid="after", attrs=rise(5))
o.append(t.html())
d.save("after", o, "비율을 0으로 바꿨다고 일이 끝나지는 않아요. 먼저 오류가 정말 멈췄는지 봐요. 다음은 데이터예요. v2가 실패한 주문은 저장되지 않았지만, 다른 오류였다면 틀린 금액이 저장됐을 수도 있어요. 이미지를 되돌려도 이미 저장된 데이터는 그대로예요. 실패한 주문이 몇 건이고 몇 시부터 몇 시까지였는지 세어서 고객 문의를 받는 사람에게 전해요. 마지막으로 원인과 추가할 테스트를 적어요. 이번에는 상품 네 개를 모두 주문해 보는 테스트가 필요해요. rollout.py가 남긴 기록에는 시각, 버전, 멈춘 단계와 이유가 있어서 나중에 배포와 오류를 맞춰 볼 때 써요." + RUNN)

# part 4 --------------------------------------------------------------------------------------------------------------
E4 = "4. 요청이 적은 서비스"
FW = out_lines("few")
fl = FW[-2]
fc, fe = (int(re.search(p_, fl)[1]) for p_ in (r"요청 (\d+)건", r"오류 (\d+)건"))
o = d.page("few", E4, f"1초에 두 번 오는 서비스에서는 40초 동안 {fc}건만 봤어요")
t = Term(96, 200, 1728, [("cmd", FW[0][2:]), ("out", FW[1]), ("dim", "…"), ("err", fl), ("out", FW[-1])], 36, "터미널 · 오류가 있는 v2를 다시 배포, 요청은 1초에 2번", sid="few")
o += [t.html(), t.box(1, t.find("요청 부족"), "요청 부족", RULE), t.box(1, t.find("요청 부족"), f"요청 {fc}건", RULE)]
o.append(sides(96, 200 + t.h + 56, 1728, [("80건쯤 보내면 5%는 네 건이에요", f"무작위로 나눠서 이번에는 {fc}건이 갔어요. 오류가 한 건이면 비율이 크게 움직여서 {re.search(r'[\d.]+%', fl.split('(')[1])[0]}가 됐어요.", RULE, 2),
                                          ("최소 요청 수가 없었다면", "우연히 한 건도 실패하지 않으면 오류율 0%로 통과해서, 오류가 있는 v2가 25%로 올라가요.", BAD, 3)], 44, 36))
d.save("few", o, f"이번에는 요청을 1초에 두 번만 보내면서 오류가 있는 v2를 배포했어요. 40초 동안 온 요청은 80건쯤이고, 그 5%는 네 건이에요. 실제로는 {fc}건이 새 버전으로 갔어요. 한 건만 실패해도 비율이 크게 뛰고, 한 건도 실패하지 않으면 0%가 돼서 오류율로는 판단할 수 없어요. min_requests가 없었다면 우연히 모두 성공했을 때 오류가 있는 버전이 통과해요. 오류율을 볼 때는 항상 몇 건 가운데 몇 건인지 함께 봐요." + RUNN, part=("p4", "요청이 적은 서비스"))

OD = out_lines("odds")
V = [re.search(r"([\d.]+)%$", l)[1] for l in OD[1:]]
o = d.page("odds", E4, "오류가 있어도 한 건도 못 볼 확률을 계산했어요")
c = Code(96, 200, 1728, S("project/odds.py", "for rate"), "odds.py", "py", 25)
o += [c.html(), c.mark(1, 2, "(1 - rate) ** count", RULE), c.tag(1, 0, "(1 - 오류율)을 요청 수만큼 곱하면 모두 성공할 확률이에요", RULE, size=30)]
y = 200 + c.h + 50
for k, (h_, vs, col) in enumerate((("v2처럼 12.5%가 실패하는 버전", V[:3], NEW), ("100건에 1건이 실패하는 버전", V[3:], BAD))):
    yy = y + k * 250
    o.append(T(96, yy, h_, 38, INK, attrs=rise(k + 1)))
    for j, (n, v) in enumerate(zip((2, 60, 300), vs)):
        x = 96 + j * 588
        o.append(T(x, yy + 62, f"요청 {n}건", 30, SUB, attrs=rise(k + 1), weight=400))
        w = max(3.6 * float(v), 4)
        o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:{x}px;top:{yy + 112}px;width:{w:.0f}px;height:54px;border-radius:8px;background:{col}"></div>' + T(x + w + 16, yy + 112, v + "%", 38, col, attrs=fade(k + 1)))
o.append(caption(950, f"1% 오류는 요청 60건을 봐도 두 번에 한 번 이상({V[4]}%) 놓치고, 300건을 봐야 {V[5]}%로 줄어요.", 3, size=35))
d.save("odds", o, f"요청이 몇 건이면 충분한지 계산해 봤어요. 요청 한 건이 성공할 확률은 1에서 오류율을 뺀 값이고, 이 값을 요청 수만큼 곱하면 모두 성공할 확률이 나와요. 오류가 있는 버전에서는 그 확률이 오류를 한 건도 못 볼 확률이에요. v2처럼 12.5%가 실패하는 버전은 두 건만 보면 {V[0]}%의 확률로 놓치지만, 60건을 보면 거의 놓치지 않아요. 하지만 100건에 한 건꼴로 실패하는 버전은 60건을 봐도 {V[4]}%의 확률로 놓쳐요. 300건을 봐야 {V[5]}%로 줄어요. 찾고 싶은 오류가 드물수록 요청을 더 많이 봐야 해요. rules.json의 60건은 v2처럼 크게 고장 난 버전을 찾는 숫자예요.")

o = d.page("small", E4, "요청이 적으면 다른 방법으로 확인해요")
SM = [["1,000건", "이틀", "두 벌 두고 직접 시험한 뒤 한 번에 전환"], ["10,000건", "4시간 48분", "비율을 25~50%로 올리고 지켜보기"], ["100,000건", "29분", "5%부터 시작하기"], ["1,000,000건", "3분", "1%부터 시작해도 돼요"]]
o.append(table_(210, [("하루 요청 수", 420), ("5%로 100건을 보는 시간", 560), ("고를 방법", 748)], SM, 1, 38, 122, {(r, 1): RULE for r in range(4)}))
o.append(caption(under(210, SM, 122), "요청이 하루 종일 고르게 온다고 보고 계산했어요. 새벽에 배포하면 더 오래 걸려요.", 2, SUB, 34))
o.append(caption(under(210, SM, 122) + 76, "작은 쇼핑몰이라면 버전 태그와 되돌리는 명령을 먼저 갖추고, 카나리는 요청이 늘었을 때 시작해요.", 3, size=37))
d.save("small", o, "하루 요청 수에 따라 5%로 100건을 보려면 얼마나 걸리는지 계산했어요. 하루 1,000건이면 5%는 50건이라 100건을 보는 데 이틀이 걸려요. 그동안 두 버전을 함께 관리해야 하고, 다음 배포도 밀려요. 이럴 때는 새 버전을 따로 준비해서 테스트용 주소로 주요 기능을 모두 확인한 뒤 한 번에 전환하는 편이 나아요. 전환한 다음 이전 버전을 잠시 남겨 두면 되돌리기도 쉬워요. 하루 10만 건이면 29분이라 5%부터 시작할 만해요. 표의 오른쪽 열은 공식 기준이 아니라 이 강의에서 고른 기준이에요.")

# part 5 --------------------------------------------------------------------------------------------------------------
E5 = "5. 되돌아가지 않는 데이터베이스"
rs2, rf2 = fails(out_lines("rename"))
assert rs2 == rf2
o = d.page("rename", E5, "열 이름을 바꾸자 이전 버전의 주문이 모두 실패했어요")
R = out_lines("rename")
K = "RENAME COLUMN unit_price TO paid_price"
t = Term(96, 200, 1728, flow(rows_all("rename"), 1728, 30, [K]), 30, "터미널 · stable은 v3", sid="rename")
U = [("cmd", l[2:]) if l.startswith("$ ") else ("err", l) for l in out_lines("undefined")]
t2 = Term(96, 200 + t.h + 26, 1728, flow(U, 1728, 27), 27, "터미널 · v3의 기록", sid="rename", attrs=rise(2))
o += [t.html(), t.mark(1, None, K, SPLIT), t.box(1, t.find("주문 "), f"실패 {rf2}건", BAD), t2.html()]
o.append(caption(200 + t.h + t2.h + 60, "할인한 가격을 저장하게 되면서 unit_price를 paid_price로 바꾸려고 했어요.", 3, size=36))
o.append(caption(200 + t.h + t2.h + 130, "v3 코드는 unit_price에 저장해요. 새 버전을 배포했다가 v3로 되돌려도 같은 오류가 나요.", 3, BAD, 36))
d.save("rename", o, "할인을 추가한 뒤로 orders 테이블의 unit_price에는 할인한 가격이 저장돼요. 이름만 보면 정가인지 할인한 가격인지 헷갈려서 paid_price로 바꾸기로 했어요. 열 이름을 바꾸자마자 실행 중이던 v3의 주문이 모두 실패했어요. 새 버전은 아직 배포하지도 않았어요. 새 열 이름을 쓰는 버전을 배포하면 새 버전에서는 주문이 돼요. 하지만 그 버전에 다른 문제가 있어서 v3로 되돌리면, v3는 없어진 열에 저장하려다가 또 실패해요. 이미지는 되돌아갔지만 테이블은 되돌아가지 않았어요. FastAPI 14강에서 배운 테이블 변경 파일을 써도 마찬가지예요." + RUNN, part=("p5", "되돌아가지 않는 데이터베이스"))

o = d.page("why", E5, "배포하는 동안에는 두 버전이 테이블 하나를 함께 써요")
for k, (h_, a_, b_, col) in enumerate((("이름을 한 번에 바꾸기", "v3 → unit_price가 없어서 오류", "새 버전 → paid_price에 저장", BAD), ("두 열을 함께 두기", "v3 → unit_price에 저장", "새 버전 → 두 열에 모두 저장", OK))):
    y = 214 + k * 350
    o.append(T(96, y, h_, 42, col, attrs=rise(k + 1)))
    for j, (tx, c3) in enumerate(((a_, OLD), (b_, NEW))):
        nm, rest = tx.split(" → ")
        yy = y + 78 + j * 104
        o.append(plate(96, yy, 230, 84, "#FFFFFF", c3, 14, rise(k + 1), cell(nm, 34, c3), 4) + arrow(340, yy + 42, 440, yy + 42, c3, k + 1, 5, 18))
        wrong = "오류" in rest
        o.append(T(466, yy + 16, rest, 36, BAD if wrong else INK, attrs=rise(k + 1)))
    cols = ["paid_price"] if not k else ["unit_price", "paid_price"]
    for j, nm in enumerate(cols):
        o.append(plate(1250 + j * 296, y + 116, 274, 110, "#FFFFFF", SPLIT, 12, rise(k + 1), cell(nm, 32, SPLIT, True), 4))
    o.append(T(1250, y + 66, "orders 테이블", 30, SUB, attrs=rise(k + 1)))
o.append(caption(920, "이전 버전과 새 버전이 모두 동작하는 상태를 한 번 거친 뒤에 이전 열을 지워요.", 3, size=38))
d.save("why", o, "카나리 배포에서는 이전 버전과 새 버전이 같은 시간에 같은 테이블을 써요. 차례로 교체하는 배포도 교체하는 동안에는 마찬가지예요. 그래서 테이블은 두 버전이 모두 쓸 수 있는 모양이어야 해요. 이름을 한 번에 바꾸면 둘 가운데 한 버전은 반드시 오류가 나요. 새 열을 추가하고 이전 열도 남겨 두면 두 버전이 함께 동작하고, 되돌려도 오류가 나지 않아요. 이렇게 먼저 더하고, 데이터를 옮기고, 마지막에 지우는 순서를 expand and contract, 또는 parallel change라고 불러요.")

es, ef = fails(out_lines("expand"))
assert ef == 0
o = d.page("expand", E5, "먼저 새 열을 추가해요. v3의 주문은 그대로 돼요")
c = Code(96, 200, 1728, S("project/expand.sql"), "expand.sql", "sql", 36)
t = Term(96, 200 + c.h + 30, 1728, pick("expand", ("cmd", "< expand.sql"), ("out", "ALTER TABLE"), ("cmd", "traffic.py"), ("out", "주문 ")), 30, "터미널 · 결과에서 두 줄만 옮겼어요", sid="expand", attrs=rise(2))
o += [c.html(), c.mark(1, 1, "ADD COLUMN paid_price integer", OK), c.mark(3, 0, "lock_timeout = '2s'", RULE), t.html(), t.box(2, t.find("주문 "), "실패 0건", OK)]
o.append(sides(96, 200 + c.h + t.h + 80, 1728, [("빈 값을 허용해야 해요", "v3의 코드에는 paid_price가 없어서 값을 넣지 않아요. NOT NULL을 적으면 v3의 주문이 실패해요.", OK, 2),
                                                ("lock_timeout은 기다리는 시간의 한도예요", "ALTER TABLE이 앞의 긴 작업을 기다리면 뒤에 온 주문도 함께 기다려요. 2초가 지나면 포기하고 나중에 다시 해요.", RULE, 3)], 30, 33))
d.save("expand", o, "첫 단계는 새 열을 추가하는 일이에요. v3의 코드에는 새 열이 없어서 값을 넣지 않고, 그 자리에는 NULL이 들어가요. 그래서 처음부터 NOT NULL을 적으면 안 돼요. 열을 추가한 뒤에도 v3의 주문은 한 건도 실패하지 않았어요. 뒤에 붙은 CHECK는 unit_price에 있던 0보다 커야 한다는 규칙을 새 열에도 옮긴 거예요. 빠뜨리면 나중에 unit_price를 지울 때 이 규칙도 함께 없어져요. 첫 줄의 lock_timeout도 실제 서비스에서는 꼭 넣어요. ALTER TABLE은 테이블을 잠깐 혼자 써야 해요. 누군가 오래 걸리는 조회를 하고 있으면 그 작업이 끝나기를 기다리고, 그 뒤에 온 주문도 함께 기다려요. 2초 안에 잠그지 못하면 이 명령만 실패하고 주문은 계속 처리돼요. 실패하면 한가한 시간에 다시 실행해요." + RUNN)

BT = out_lines("both")
o = d.page("both", E5, "v4는 두 열에 함께 저장해요")
c = Code(96, 200, 1728, 'sql = "INSERT INTO orders (product_id, qty, unit_price, paid_price) VALUES (%s, %s, %s, %s) RETURNING id"\nsaved = conn.execute(sql, (order.product_id, order.qty, price, price)).fetchone()', "app/main.py · v4", "py", 28)
passes = [l for l in BT if "통과" in l]
assert len(passes) == 3 and "배포 완료" in BT[-1]
t = Term(96, 200 + c.h + 30, 1728, [("cmd", BT[0][2:])] + [x for l in passes for x in (("dim", "…"), ("ok", l))] + [("out", BT[-1])], 32, "터미널 · 단계마다 마지막 줄만 옮겼어요", sid="both", attrs=rise(2))
o += [c.html(), c.mark(1, 0, "unit_price, paid_price", OK), c.mark(1, 1, "price, price", OK), t.html()]
o.append(caption(200 + c.h + t.h + 70, "5%와 25% 단계에서 v3와 v4가 같은 테이블에 저장했고, 두 버전 모두 오류가 없었어요.", 3, size=36))
o.append(caption(200 + c.h + t.h + 140, "v3로 되돌려도 unit_price에 모든 주문의 가격이 있어요.", 3, OK, 36))
d.save("both", o, "둘째 단계로 두 열에 같은 값을 저장하는 v4를 배포해요. 5%와 25% 단계에서는 v3와 v4가 동시에 주문을 저장했는데 오류가 없었어요. v4에 문제가 있어서 v3로 되돌려도, v4가 저장한 주문에도 unit_price가 있어서 v3가 그대로 읽을 수 있어요. 같은 값을 두 번 저장하는 코드는 이전 버전으로 되돌릴 수 있게 잠깐만 쓰고, v5에서 지워요." + RUNN)

MV = out_lines("move")
o = d.page("move", E5, "이전 주문의 값을 옮기고 v5를 배포해요")
c = Code(96, 200, 1728, S("project/move.sql"), "move.sql", "sql", 28)
nums = [re.findall(r"\d+", l) for l in MV if re.match(r"\s*\d+ \| +\d+$", l)]
assert len(nums) == 2 and nums[1][0] == nums[1][1], nums
rows = pick("move", ("cmd", "SELECT count"), ("out", "orders | filled"), ("out", "---"), ("out", nums[0][0] + " | "), "…", ("cmd", "< move.sql"), ("out", "UPDATE"), "…", ("out", nums[1][0] + " | "))
t = Term(96, 200 + c.h + 28, 1728, flow(rows, 1728, 25), 25, "터미널 · 옮기기 전과 후", sid="move", attrs=rise(1), lh=1.42)
o += [c.html(), c.mark(2, 1, "WHERE paid_price IS NULL", OK), c.mark(4, 2, "DROP NOT NULL", RULE), t.html()]
o.append(tag(1010, t.y(t.find(nums[0][0] + " | ")), f"{int(nums[0][0]) - int(nums[0][1]):,}건이 비어 있어요", LT[BAD], 1, 30))
last_i = len(t.rows) - 1
o.append(tag(1010, t.y(last_i), "모두 채워졌어요", LT[OK], 3, 30))
o.append(caption(200 + c.h + t.h + 60, "v5는 paid_price에만 저장해요. 그 전에 unit_price가 비어 있어도 되게 바꿔요.", 4, size=34))
V5 = out_lines("only_new")[-1]
assert "배포 완료" in V5
d.save("move", o, f"v4를 배포한 뒤에도 그 전에 받은 주문의 paid_price는 비어 있어요. 전체 {int(nums[0][0]):,}건 가운데 {int(nums[0][0]) - int(nums[0][1]):,}건이에요. move.sql은 비어 있는 줄에만 unit_price의 값을 넣어요. 이렇게 이전 데이터를 채우는 일을 백필이라고 해요. 셋째 줄은 v5를 위한 준비예요. v5는 unit_price에 값을 넣지 않는데, 이 열이 NOT NULL이면 v5의 주문이 실패해요. 그래서 비어 있어도 되게 먼저 바꿔요. 준비가 끝나면 paid_price에만 저장하는 v5를 rollout.py로 배포해요. 실습에서는 한 번에 옮겼지만, 주문이 수백만 건이면 번호를 나눠 조금씩 옮겨요. 한 번에 고치면 그 줄들이 끝날 때까지 잠겨요." + RUNN)

CT = out_lines("contract")
assert fails(CT)[1] == 0
o = d.page("steps", E5, "이전 열을 지우기 전까지는 바로 앞 버전으로 되돌릴 수 있어요")
ST = [["더하기", "ADD COLUMN paid_price", "v3", "그대로 v3"], ["둘 다 저장", "", "v4", "v3"], ["옮기기", "UPDATE, DROP NOT NULL", "v4", "v3"], ["새 열만 저장", "", "v5", "v4"], ["지우기", "DROP COLUMN unit_price", "v5", "없어요"]]
o.append(table_(206, [("순서", 330), ("테이블 변경", 640), ("실행하는 버전", 380), ("되돌릴 수 있는 버전", 378)], ST, 1, 36, 106, {(4, 3): BAD, (4, 1): BAD} | {(r, 3): OK for r in range(4)}, mono=(1,)))
o.append(caption(under(206, ST, 106), "v5를 며칠 써 보고 되돌릴 일이 없다고 판단한 뒤에 이전 열을 지워요.", 2, size=38))
o.append(caption(under(206, ST, 106) + 74, "열을 추가하는 배포와 지우는 배포를 같은 날 하지 마세요.", 3, BAD, 36))
d.save("steps", o, "열 이름 하나를 바꾸는 일을 다섯 단계로 나눴어요. 오른쪽 열을 보면 네 번째 단계까지는 문제가 생겼을 때 바로 앞 버전으로 되돌릴 수 있어요. 마지막에 이전 열을 지우면 그 열에 저장하는 v4와 v3는 오류가 나요. 그래서 지우기는 되돌릴 일이 없다고 판단한 뒤에 해요. 주문이 많은 테이블이라면 SET NOT NULL도 따로 준비해요. 모든 줄에 값이 있는지 확인하는 동안 테이블을 잠그기 때문이에요. AWS의 엔지니어들이 쓴 글에서는 준비하는 배포와 바꾸는 배포 사이에 보통 며칠을 둔다고 해요. 마지막 단계는 잊기 쉬워요. 두 열이 계속 남으면 새로 온 사람은 어느 열이 맞는지 알 수 없으니, 처음에 지울 날짜와 담당자를 함께 적어 둬요. 실습에서는 다섯 단계를 이어서 하고, 마지막에도 주문이 실패하지 않는 것을 확인해요." + RUNN)

# part 6 --------------------------------------------------------------------------------------------------------------
E6 = "6. 실무에서 쓰는 방식"
o = d.page("ways", E6, "다섯 가지 배포 방법을 고르는 기준")
WY = [["한 번에 바꾸기", "이전 이미지로 다시 배포", "바꾸는 동안 잠깐 멈춰요", "연습, 멈춰도 되는 사내 도구"], ["차례로 바꾸기(rolling)", "이전 버전으로 다시 차례로", "바꾸는 동안 두 버전이 섞여요", "서버가 여러 대인 보통 서비스"],
      ["두 벌 두기(blue/green)", "남겨 둔 이전 벌로 전환", "전환할 때 서버가 두 배", "요청이 적고 전환 전에 시험할 때"], ["조금씩(canary)", "비율을 0으로", "두 버전의 숫자를 나눠 봐야 해요", "요청이 많고 오류의 손해가 클 때"],
      ["기능 스위치(feature flag)", "스위치를 꺼요", "조건문이 늘고, 나중에 지워야 해요", "배포와 기능 공개를 나눌 때"]]
o.append(table_(200, [("방법", 430), ("되돌리기", 380), ("더 드는 것", 470), ("고르는 경우", 448)], WY, 1, 30, 118, {(r, 0): c3 for r, c3 in enumerate((INK, INK, OLD, NEW, RULE))}))
o.append(caption(under(200, WY, 118), "섞어 써도 돼요. 새 버전은 카나리로 배포하고, 위험한 기능은 스위치를 끈 채로 넣어요.", 2, size=36))
d.save("ways", o, "배포 방법은 다섯 가지로 나눠 볼 수 있어요. 한 번에 바꾸기는 가장 단순하지만 바꾸는 동안 서비스가 멈춰요. 차례로 바꾸기는 서버를 몇 대씩 교체해요. 영어로는 rolling이라고 해요. 두 벌 두기는 새 버전을 한 벌 더 준비해서 시험한 다음 한 번에 전환해요. 이전 벌이 남아 있어서 되돌리기가 빨라요. 카나리는 오늘 해 본 방법이에요. 기능 스위치는 새 코드를 배포해 두고, 설정값으로 기능을 켜거나 끄는 방법이에요. 배포를 다시 하지 않고도 기능을 끌 수 있지만, 켰을 때와 껐을 때를 모두 테스트해야 하고 다 쓴 스위치는 지워야 해요. LLM 운영 5강에서 새 프롬프트를 일부 고객에게 먼저 내보낸 것도 카나리예요.", part=("p6", "실무에서 쓰는 방식"))

G = """gcloud run deploy shop-api --region asia-northeast3 \\
  --image asia-northeast3-docker.pkg.dev/프로젝트_ID/shop/shop-api:커밋번호 \\
  --no-traffic --tag v2
gcloud run services update-traffic shop-api --region asia-northeast3 --to-tags v2=5
gcloud run services update-traffic shop-api --region asia-northeast3 --to-latest
gcloud run services update-traffic shop-api --region asia-northeast3 \\
  --to-revisions shop-api-00012-abc=100"""
o = d.page("gcloud", E6, "Cloud Run은 배포와 비율 바꾸기가 명령 두 개로 나뉘어요")
c = Code(96, 200, 1728, G, "읽기만 해요 · GCP Cloud Run", "sh", 30)
o.append(c.html())
for k, (i, w, col) in enumerate(((2, "--no-traffic --tag v2", SPLIT), (3, "--to-tags v2=5", NEW), (4, "--to-latest", OK), (6, "--to-revisions shop-api-00012-abc=100", BAD))):
    o.append(c.mark(k + 1, i, w, col))
y = 200 + c.h + 34
for k, (a_, b_, col) in enumerate((("0%로 배포", "태그가 붙은 주소로 직접 시험해요", SPLIT), ("5% 보내기", "숫자를 바꿔 다시 실행하면 비율이 올라가요", NEW), ("모두 보내기", "가장 새 버전이 100%를 받아요", OK), ("되돌리기", "이전 버전(revision)의 이름을 적어요", BAD))):
    o.append(T(96, y + k * 62, a_, 34, col, attrs=rise(k + 1)) + T(400, y + 2 + k * 62, b_, 32, INK, attrs=rise(k + 1), weight=400))
o.append(caption(y + 268, "비율을 한 번 나누면 다음 배포도 그 비율을 따라요. --to-latest를 빠뜨리면 새 버전을 배포해도 고객에게 안 보여요.", 5, BAD, 32))
d.save("gcloud", o, "Cloud Run에서는 배포할 때마다 버전이 하나씩 생기고 이것을 revision이라고 불러요. no-traffic을 붙이면 새 버전을 0%로 배포해요. tag를 함께 적으면 그 버전만 여는 주소가 생겨서, 실습의 18201번처럼 직접 시험할 수 있어요. 그다음 update-traffic으로 5%를 보내고, 숫자를 올려 가며 다시 실행해요. to-latest는 가장 새 버전에 모두 보내요. 되돌릴 때는 이전 버전의 이름을 적고 100을 적어요. 처리 중인 요청은 끝까지 처리된다고 문서에 적혀 있어요. 이 문서에는 오류율을 보고 스스로 되돌리는 설정이 나오지 않아요. 그래서 rollout.py 같은 스크립트나 배포 도구가 숫자를 보고 이 명령을 실행하게 만들어요." + DOCS)

A_ = """aws ecs update-service --cluster shop --service shop-api --task-definition shop-api:12 \\
  --deployment-configuration '{
    "strategy": "CANARY",
    "canaryConfiguration": {"canaryPercent": 5.0, "canaryBakeTimeInMinutes": 10},
    "bakeTimeInMinutes": 10,
    "alarms": {"alarmNames": ["shop-api-5xx"], "enable": true, "rollback": true}
  }'
aws ecs stop-service-deployment --service-deployment-arn 배포_ARN --stop-type ROLLBACK"""
o = d.page("ecs", E6, "ECS는 비율, 기다리는 시간, 알람을 배포 설정에 적어요")
c = Code(96, 200, 1728, A_, "읽기만 해요 · AWS ECS", "sh", 30)
o.append(c.html())
AR = [(3, '"canaryPercent": 5.0', "처음 보낼 비율", SPLIT), (3, '"canaryBakeTimeInMinutes": 10', "5%를 지켜보는 시간(분)", RULE), (4, '"bakeTimeInMinutes": 10', "100%로 바꾼 뒤 이전 버전을 남겨 두는 시간(분)", OLD), (5, '"rollback": true', "CloudWatch 알람이 울리면 되돌려요. 새 버전의 요청만 세는 알람을 써요", BAD), (7, "--stop-type ROLLBACK", "사람이 직접 멈추고 되돌리는 명령", BAD)]
y = 200 + c.h + 40
for k, (i, w, s2, col) in enumerate(AR):
    o.append(c.mark(k + 1, i, w, col))
    o.append(T(96, y + k * 64, w.split(":")[0].strip('"') if k < 4 else "stop-service-deployment", 30, col, mono=True, attrs=rise(k + 1)) + T(720, y - 2 + k * 64, s2, 32, INK, attrs=rise(k + 1), weight=400))
d.save("ecs", o, "ECS에서는 배포 설정에 전략을 적어 두면 ECS가 비율을 바꿔요. strategy에 CANARY를 적고, 처음 보낼 비율과 지켜볼 시간을 적어요. ECS의 카나리는 5% 다음에 바로 100%예요. 나눠서 올리고 싶으면 LINEAR를 골라요. 우리가 rules.json에 적은 오류율과 p95는 CloudWatch 알람으로 만들어요. CloudWatch는 AWS의 지표와 기록을 모으는 서비스예요. 알람은 새 버전이 받은 요청만 세게 만들어요. 로드 밸런서 전체를 세면 9쪽에서 본 것처럼 5%에서 난 오류가 작은 오류율로 묻혀요. 알람이 판단하는 데 걸리는 시간도 지켜보는 시간보다 짧아야 해요. 알람이 울리면 이전 버전으로 되돌리게 rollback을 true로 적어요. 배포를 시작할 때 이미 울리고 있는 알람은 ECS가 그 배포 동안 보지 않아요. bakeTimeInMinutes는 모두 새 버전으로 바꾼 다음 이전 버전을 남겨 두는 시간이에요. 마지막 명령은 사람이 문제를 먼저 발견했을 때 써요. 카나리를 쓰려면 로드 밸런서에 새 버전을 연결할 자리도 미리 만들어 둬야 해요." + DOCS)

o = d.page("express", E6, "ECS Express Mode는 카나리가 기본이에요")
X = [("5%", "새 버전으로 먼저 보내요", SPLIT), ("3분", "지켜본 뒤 100%로 바꾸고, 3분 더 지켜봐요", RULE), ("1%", "4xx와 5xx를 합친 오류율이 3분 안에 두 번 넘으면 되돌려요", BAD)]
for k, (n, s2, col) in enumerate(X):
    y = 206 + k * 118
    o.append(T(96, y, n, 64, col, attrs=rise(k + 1)) + T(330, y + 22, s2, 36, INK, attrs=rise(k + 1)))
o.append(line(96, 572, 1728))
o.append(sides(96, 602, 1728, [("4xx도 세요", "비밀번호를 틀린 401이나 없는 상품의 404가 평소에 1%를 넘는 서비스는 문제가 없어도 되돌아갈 수 있어요.", BAD, 4), ("요청이 적으면", "3분 동안 5%가 몇 건인지 세어 봐요. 문서에는 최소 요청 수가 나오지 않아요.", RULE, 4),
                               ("배포 회로 차단기로는 v2의 오류를 못 찾아요", "새 컨테이너가 켜지지 않거나 상태 확인에 실패하면 멈춰요. v2는 둘 다 통과하니 주문의 오류율은 CloudWatch 알람으로 봐요.", AWS, 5)], 24, 32))
d.save("express", o, "6강에서 읽은 ECS Express Mode는 설정을 적지 않아도 카나리로 배포해요. 문서에 따르면 5%를 새 버전으로 보내고, 3분을 지켜본 다음 100%로 바꿔요. 그 뒤로 3분을 더 보고 이전 컨테이너를 정리해요. 4xx와 5xx를 더한 오류율이 1%를 넘은 측정이 3분 안에 두 번 나오면 되돌려요. 여기서 두 가지를 조심해요. 우리 measure.py는 5xx만 세지만 Express Mode는 4xx도 세요. 또 요청이 적은 서비스에서는 3분 동안 몇 건밖에 못 볼 수 있어요. 배포 회로 차단기라는 설정도 있어요. 영어로는 deployment circuit breaker예요. 차례로 바꾸는 배포에서 새 컨테이너가 계속 켜지지 않거나 상태 확인에 실패하면 멈추고, 설정에 따라 되돌려요. v2처럼 상태 확인은 통과하는데 주문만 실패하는 문제는 찾지 못해서 알람이 필요해요." + DOCS.replace("이 명령은", "이 동작은"))

o = d.page("work", E6, "실습 코드에 회사에서 더하는 것")
WK = [["태그 v1, v2", "커밋 번호 태그, 덮어쓰기 금지", "같은 태그의 내용이 바뀌어요"], ["5xx와 p95", "주문 수, 결제 성공률도 비교", "오류 없이 금액만 틀리면 몰라요"], ["요청마다 무작위", "회원 번호로 나눠 버전 고정", "한 고객이 두 화면을 오가요"], ["내 컴퓨터의 rollout.py", "배포 서비스와 알람", "노트북이 꺼지면 5%에 남아요"], ["한 번에 UPDATE", "나눠서 옮기기", "주문이 많으면 오래 잠겨요"]]
o.append(table_(204, [("실습 코드", 500), ("회사에서 더하는 것", 640), ("없으면 생기는 일", 588)], WK, 1, 34, 118, {(r, 1): OK for r in range(5)} | {(r, 2): BAD for r in range(5)}))
o.append(caption(under(204, WK, 118), "가장 먼저 더할 것은 첫 줄이에요. 이전 이미지를 찾을 수 있어야 나머지 방법도 쓸 수 있어요.", 2, size=37))
d.save("work", o, "실습 코드를 회사에서 쓰려면 다섯 가지를 더해요. 이미지에는 커밋 번호를 붙이고 덮어쓰지 못하게 해요. 오류율과 속도만 보면 놓치는 문제도 있어요. 할인 계산이 틀려서 반값에 팔아도 상태 코드는 201이에요. 그래서 1분에 들어온 주문 수, 결제 성공률, 평균 주문 금액처럼 업무와 관련된 숫자도 두 버전으로 나눠 비교해요. 화면이 크게 바뀌는 배포라면 고객마다 한 버전을 계속 쓰게 해요. rollout.py는 내 컴퓨터에서 실행하니, 노트북이 꺼지면 비율이 5%에 남은 채 아무도 지켜보지 않아요. 회사에서는 배포 서비스나 GitHub Actions에서 실행하고, 되돌렸을 때 팀에 알림을 보내요. 비율을 바꾸는 권한도 정해진 사람과 배포 도구에만 줘요.")

o = d.page("skip", E6, "카나리 배포가 필요 없는 경우도 많아요")
SK = [("먼저 갖춰요", OK, ["이미지마다 다른 태그", "이전 버전으로 되돌리는 명령 한 줄", "되돌리기를 실제로 한 번 해 보기", "테이블은 더하고, 옮기고, 지우기"]), ("요청이 늘면 시작해요", RULE, ["요청을 5%만 나눠 보내기", "두 버전의 오류율과 p95 비교", "기준을 넘으면 스스로 되돌리기"])]
for k, (h_, col, L_) in enumerate(SK):
    x = 96 + k * 900
    o.append(T(x, 214, h_, 48, col, attrs=rise(k + 1)))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:{x}px;top:296px;width:800px;height:6px;background:{col}"></div>')
    for j, s2 in enumerate(L_):
        o.append(T(x, 340 + j * 92, s2, 40, INK, attrs=rise(k + 1) + DELAY(90 * (j + 1)), weight=400))
o.append(caption(760, "사내 직원 20명이 쓰는 도구라면 한 번에 바꾸고, 문제가 있을 때 되돌리는 것으로 충분해요.", 3, size=38))
o.append(caption(850, "카나리를 쓰면 두 버전을 함께 실행하고 숫자를 나눠 보는 일이 배포마다 생겨요.", 4, SUB, 36))
d.save("skip", o, "작은 서비스가 처음부터 카나리를 갖출 필요는 없어요. 왼쪽 네 가지는 서비스 크기와 상관없이 먼저 갖춰요. 특히 되돌리는 명령은 평소에 한 번 실행해 봐요. 급할 때 처음 해 보면 이전 버전의 이름을 모르거나 권한이 없어서 막힐 수 있어요. 오른쪽은 요청이 많아져서 5%로도 충분히 판단할 수 있을 때 시작해요. 사내 직원 몇십 명이 쓰는 도구라면 한 번에 바꾸고 문제가 생겼을 때 되돌려도 돼요. 카나리를 쓰면 두 버전을 동시에 실행하고, 테이블도 두 버전에 맞추고, 숫자를 나눠 봐야 해요. 이 일이 실패한 주문 몇 건을 줄이는 것보다 더 부담되면 쓰지 않아요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["The \"STABLE\" variable is not set", ".env 파일이 없어요", ".env.example을 .env로 복사해요"], ["canary could not be resolved", "canary 컨테이너가 꺼졌어요", "docker compose up -d --wait로 다시 켜요"],
           ["계속 요청 0건, 요청 부족", "traffic.py가 끝났거나 너무 적게 보내요", "다른 터미널에서 다시 실행해요"], ["column \"unit_price\" … does not exist", "이전 버전이 쓰는 열을 바꿨어요", "열 이름을 되돌리고 새 열을 추가해요"],
           ["비율을 바꿨는데 그대로예요", "nginx가 설정을 다시 읽지 않았어요", "nginx -s reload를 실행해요"]],
          "실습에서 자주 만나는 문제 다섯 가지예요. 첫 줄은 compose가 버전을 읽을 .env가 없을 때 나와요. 둘째 줄은 새 버전의 컨테이너가 꺼졌을 때 door의 로그에 나와요. 이때도 0%로 되돌릴 수는 있어요. 셋째 줄은 요청을 보내는 쪽을 확인해요. rollout.py는 요청을 만들지 않고 nginx의 기록만 읽어요. 넷째 줄은 다섯 번째 파트에서 본 오류예요. 마지막 줄처럼 파일만 고치고 reload를 하지 않으면 이전 비율이 그대로 쓰여요.",
          cols=(("메시지·증상", 660), ("원인", 540), ("해결", 528)), fs=27, rowh=128)
d.recap([("이미지를 만들 때마다", "새 태그", "docker build -t shop-rollout:v2 …", OLD), ("일부 요청만 보낼 때", "split_clients", "5%  canary;", SPLIT), ("설정을 바꾼 뒤", "nginx -s reload", "docker compose exec door nginx -s reload", SPLIT),
         ("배포하기 전에", "rules.json", "오류율, p95, 최소 요청 수, 보는 시간", RULE), ("열 이름을 바꿀 때", "더하기, 옮기기, 지우기", "expand.sql → move.sql → contract.sql", OK), ("클라우드에서", "비율과 알람", "update-traffic · deployment-configuration", GCP)],
        "다음 강의에서는 주문이 실패하면 담당자에게 알람을 보내고, 장애에 대응하는 순서를 정해요.",
        "오늘 쓴 방법을 언제 쓰는지로 모았어요. 이미지마다 다른 태그를 붙이는 일은 오늘부터 할 수 있어요. 요청이 많은 서비스라면 일부 요청에만 먼저 보내고, 배포하기 전에 적어 둔 기준으로 올리거나 되돌려요. 이미지는 되돌릴 수 있지만 데이터베이스는 되돌아가지 않으니, 테이블은 두 버전이 함께 쓸 수 있게 나눠서 바꿔요. 다음 강의에서는 배포와 상관없이 생기는 장애를 지표와 알람으로 알아채고, 정해 둔 순서대로 대응해요.")
d.cheatsheet("조금씩 배포하고 되돌리기 한 장", ("실습 명령", NEW, [("docker build -t 이름:v2", "버전마다 다른 태그로 만들어요"), ("split.conf의 5%", "새 버전으로 보낼 비율이에요"), ("nginx -s reload", "요청을 끊지 않고 비율을 바꿔요"), ("uv run measure.py", "두 버전의 오류율과 p95를 나눠 세요"), ("uv run rollout.py v2", "기준에 맞춰 올리거나 되돌려요"), ("releases.txt", "배포와 되돌린 이유가 남아요")]),
             ("클라우드와 낱말", SPLIT, [("--no-traffic --tag", "0%로 배포하고 직접 시험해요"), ("update-traffic", "Cloud Run의 비율을 바꿔요"), ("\"strategy\": \"CANARY\"", "ECS가 비율을 나눠 배포해요"), ("bake time", "비율을 바꾼 뒤 지켜보는 시간이에요"), ("p95", "빠른 순서로 95%째 요청의 시간이에요"), ("expand, contract", "열을 더하고, 옮긴 뒤 지워요")]),
             "왼쪽은 실습에서 쓴 명령과 파일이고 오른쪽은 클라우드의 명령과 낱말이에요. 명령은 길어서 앞부분만 적었어요. 전체 명령은 교안의 실습과 실무에서 쓰는 방식에 있어요. bake time은 새 버전을 그대로 두고 지켜보는 시간이에요. ECS에서는 카나리 단계와 배포가 끝난 뒤에 한 번씩, 두 번 정해요.", kw=(380, 360))

PARTS = [("Tool", OLD, "되돌릴 이미지에 이름 붙이기", "hook", "map"), ("Activity", SPLIT, "요청 5%만 새 버전으로 보내기", "split", "reload"), ("Settings", RULE, "기준을 정하고 스크립트에 맡기기", "rules", "after"),
         ("Search", BAD, "요청이 적은 서비스", "few", "small"), ("Database", OK, "되돌아가지 않는 데이터베이스", "rename", "steps"), ("Cloud", GCP, "실무에서 쓰는 방식", "ways", "skip")]
d.finish(ORDER, PARTS,
         "모두에게 한 번에 배포했다가 주문이 실패한 장면에서 시작해요. 1파트에서 이미지마다 태그를 붙여 되돌릴 버전을 남기고, 2파트에서 nginx로 요청을 5%만 새 버전에 보내요. 3파트에서는 되돌리는 기준을 파일에 적고 스크립트가 비율을 올리거나 되돌리게 해요. 4파트는 요청이 적은 서비스에서 5%로 판단하기 어려운 이유를 계산으로 확인해요. 5파트에서는 이미지처럼 되돌릴 수 없는 테이블을 안전하게 바꿔요. 6파트에서 Cloud Run과 ECS의 명령을 읽고, 서비스 크기에 맞는 배포 방법을 골라요.")
