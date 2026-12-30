"""Generates every slide of the deck "여러 장을 나눠 처리하기" (FastAPI 22강) and slides/deck.json.

Story: twenty photos at once. Part 1: one request for all, and what one bad file does to the rest. Part 2: where the seconds go, and the three
places that can share work: the browser, the server, the worker. Part 3: the browser sends four at a time. Part 4: the shrinking goes to the
worker. Part 5: more workers, and the list each of them needs. Part 6: the same shape elsewhere, tests. Then trouble, recap, cheatsheet.

Every terminal line, number and picture is real: tools/demo.py ran it and saved tools/out/res.json.
Usage: python3 tools/gen.py slides
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from apideck import *

use(__file__)
d = Deck(sys.argv[1], "여러 장을 나눠 처리하기", subject="FastAPI", n=22, created="2026-12-30T08:00:00Z")
REALN = real_note("pillow")
END, HTML_ = CODE["s216/photos.py"], CODE["s216/upload.html"]
P1, P2, P3 = "1. 열한 장 가운데 하나가 틀리면", "2. 5.8초는 어디서 나오나요", "3. 브라우저가 네 장씩 보내기"
P4, P5, P6 = "4. 줄이는 일은 작업자에게", "5. 작업자를 넷으로", "6. 다른 일에도 쓰기"
MB = FACTS["bytes"] / 1e6
W, WK, CMP = FACTS["wait"], FACTS["workers"], [sorted(x)[1] for x in zip(*FACTS["compare"])]
med = lambda xs: sorted(xs)[(len(xs) - 1) // 2]
all_s = med(W["all20"]["seconds"])
P2 = f"2. {all_s:.1f}초는 어디서 나오나요"
t_ = {n: med(W[f"together{n}"]["seconds"]) for n in (1, 4, 20)}
mem = {n: med(W[f"together{n}"]["memory"]) for n in (1, 4, 20)}
rd = {n: med(WK[str(n)]["ready"]) for n in (1, 2, 4)}
wt = {n: med(WK[str(n)]["wait"]) for n in (1, 2, 4)}
qmem = med(WK["4"]["memory"])
AUTHS = ' -H "Authorization: Bearer $BOSS"'
CLIN = " 명령 앞에 export BOSS=…로 관리자 토큰을 넣어 뒀어요."


def cut(c):
    return c.replace(AUTHS, " …")


def tiles(x, y, w, n, cols, order=None, gap=10, colors=None, labels=None):
    """n small squares standing for photos."""
    o = []
    for k in range(n):
        c_ = (colors or {}).get(k, CLI)
        o.append(f'<div style="position:absolute;left:{(k % cols) * (w + gap)}px;top:{(k // cols) * (w + gap)}px;width:{w}px;height:{w}px;border-radius:8px;background:{c_};display:flex;align-items:center;justify-content:center">'
                 + (p(f"font-size:{w * 0.4:.0f}px;font-weight:700;color:#FFFFFF", (labels or {}).get(k, "")) if (labels or {}).get(k) else "") + "</div>")
    return f'<div{rise(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{cols * (w + gap)}px;height:{((n + cols - 1) // cols) * (w + gap)}px">' + "".join(o) + "</div>"


# ---------------------------------------------------------------- cover
art = []
for k in range(8):
    art.append(pic(f"m{k + 1}", 1010 + (k % 4) * 200, 300 + (k // 4) * 260, 176, 2 + k // 4, frame="#F6F5F1"))
d.cover(["여러 장을", "나눠 처리하기"], ["사진 스무 장을 한꺼번에 올려도", "기다리지 않게 일을 나눠요"], art,
        "관리자가 상품 사진 스무 장을 한꺼번에 올려요. 한 장씩 고르게 할 수는 없어요. 21강의 코드를 그대로 여러 번 돌리면 무엇이 문제인지 보고, 보내는 일과 줄이는 일을 나눠서 기다리는 시간을 줄여요. 오른쪽은 연습용 사진 가운데 여덟 장이에요. 21강 끝의 ~/shop-api에서 이어 해요.")

# ================================================================ part 1
o = d.page("list", P1, "list[UploadFile]이면 여러 파일을 한 번에 받아요")
c1 = C(96, 200, 1728, CODE["v/all"].strip("\n"), "photos.py 맨 아래", 31, lh=1.75)
o.append(c1.html())
o += [c1.box(1, c1.find("product_id: int, files"), "files: list[UploadFile]", CLI), c1.box(2, c1.find("return ["), "upload_photo(product_id, file, conn)", SRV)]
yy = c1.top + c1.h + 60
o.append(note_box(96, yy, 830, "폼에 이름이 같은 칸이 여러 개 오면 " + b("목록", CLI) + "으로 받아요. 이름은 files예요.", CLI, 1, 35))
o.append(note_box(990, yy, 834, "21강의 함수를 " + b("한 장씩 다시 불러요", SRV) + ". 확인하고 줄이고 저장하는 코드는 그대로예요.", SRV, 2, 35))
o.append(caption(yy + 210, "잘 될 것 같지요. 사진 열 장을 보내 봐요", 3, size=42))
d.save("list", o, "매개변수를 list[UploadFile]로 적으면 같은 이름으로 온 파일을 모두 목록으로 받아요. 브라우저에서는 input에 multiple을 적으면 여러 장을 고를 수 있어요. 21강의 upload_photo는 주소에 붙은 함수지만 그냥 파이썬 함수이기도 해서, 인자를 직접 넣어 부를 수 있어요. 그래서 새로 쓴 코드는 몇 줄뿐이에요. 주소는 /products/1/photos/all이에요. 연습용 사진 스무 장은 uv run make_photos.py 20으로 만들어요.", part=("p1", "열한 장 가운데 하나가 틀리면"))

o = d.page("toobig", P1, "한 요청에 묶으면 크기 제한도 함께 걸려요")
t1 = T(96, 196, 1728, rows("too_big", kind="err"), 31, "사진 열 장을 한 요청에")
o.append(t1.html())
o.append(t1.box(1, 1, "413", RED))
yy = t1.top + t1.h + 50
o.append(tiles(96, yy, 92, 10, 10, 1, colors={k: (SRV if k < 4 else RED) for k in range(10)}, labels={k: "2.2" for k in range(10) if k != 4}))
o.append(f'<div{fade(1)} style="position:absolute;left:{96 + 4.6 * 102:.0f}px;top:{yy - 16}px;width:5px;height:124px;background:{INK}"></div>')
o.append(say(96 + 4.6 * 102 + 16, yy + 102, "10MB", INK, 28, order=1))
o.append(note_box(1190, yy, 634, "한 장은 2.2MB인데 열 장이면 22MB예요. 21강의 " + b("10MB 제한", RED) + "에 걸려요.", RED, 1, 33))
c1 = C(96, yy + 180, 1000, '@router.post(\n    "/products/{product_id}/photos/all",\n    status_code=201,\n    dependencies=[Depends(get_admin)],\n    max_body_size=100 * 1024 * 1024,\n)', "photos.py", 26, lh=1.55, attrs=fade(2))
o.append(c1.html())
o.append(c1.box(3, 4, "max_body_size=100 * 1024 * 1024", OR))
o.append(note_box(1190, c1.top + 20, 634, "이 주소만 " + b("100MB", OR) + "로 늘릴 수 있어요. 대신 로그인하지 않은 사람의 100MB도 받게 돼요.", OR, 3, 33))
d.save("toobig", o, "사진 열 장을 한 요청에 담았더니 413이에요. 앱 전체의 제한이 10MB라서, 묶는 만큼 빨리 차요. 막대의 네모 하나가 2.2MB예요. 네 장까지 들어가요. 주소에 max_body_size를 따로 적으면 그 주소에서는 안쪽에 적은 숫자를 써요. 100MB로 늘리면 열 장도 들어와요. 그런데 21강에서 본 것처럼 로그인 확인은 다 받은 다음이라, 아무나 100MB를 보낼 수 있게 돼요. nginx의 숫자도 같이 늘려야 해요. 묶어 보내는 방법의 첫 번째 값이에요." + CLIN + REALN)

o = d.page("onebad", P1, "하나가 사진이 아니면 나머지 열 장도 실패해요")
t1 = T(96, 196, 1728, rows("one_bad", 0, "err") + [("cmd", "docker exec my-pg psql … -c 'SELECT count(*) FROM photos'"), ("err", out("one_bad", 1).split("\n")[2].strip()), ("cmd", "ls files | wc -l"), ("err", out("one_bad", 2))], 28, "열 장에 글자 파일 하나를 섞어서", lh=1.6)
o.append(t1.html())
o += [t1.box(1, 1, "400", RED), t1.box(2, 4, out("one_bad", 1).split("\n")[2].strip(), RED), t1.box(3, 6, out("one_bad", 2), RED)]
yy = t1.top + t1.h + 50
o.append(tiles(96, yy, 92, 11, 11, None, colors={k: (SUB if k < 10 else RED) for k in range(11)}))
o.append(note_box(1290, yy - 4, 534, b("멀쩡한 열 장", INK) + "도 다시 보내야 해요. 3초 넘게 기다린 다음에요.", RED, 1, 32))
o.append(note_box(96, yy + 150, 830, "표는 " + b("0줄", DB) + ". 한 요청이 트랜잭션 하나라 모두 되돌아갔어요.", DB, 2, 34))
o.append(note_box(990, yy + 150, 834, "폴더에는 " + b("10개", RED) + "가 남았어요. 앞의 열 장은 이미 저장했거든요.", RED, 3, 34))
o.append(caption(yy + 320, "21강에서 막은 문제가 묶자마자 돌아왔어요", 4, size=40))
d.save("onebad", o, "열 장 뒤에 글자 파일 note.png를 하나 섞었어요. 앞에서부터 한 장씩 확인하고 줄이고 저장하다가 열한 번째에서 400이 나요. 오류가 나면 요청 하나의 트랜잭션이 모두 되돌아가서 표에는 한 줄도 없어요. 그런데 파일은 되돌릴 수 없으니 열 개가 남아요. 21강에서는 한 장이라 순서만 바꾸면 됐는데, 여러 장이면 앞의 것이 이미 저장된 다음에 뒤에서 실패해요. 관리자가 받는 답은 사진만 올릴 수 있다는 한 줄뿐이라, 어느 파일이 문제인지도 몰라요. psql 명령의 점 세 개 자리에는 -U postgres -d shop_demo가 있어요." + CLIN + REALN)

o = d.page("each", P1, "파일마다 결과를 따로 돌려주면 나아져요")
c1 = C(96, 190, 1100, part_of(CODE["v/each"], "    results = []", "zzz"), "photos.py", 26, lh=1.6)
o.append(c1.html())
o += [c1.box(1, c1.find("try:"), "try:", SRV), c1.box(2, c1.find("except HTTPException"), "except HTTPException as error:", OR)]
o.append(note_box(1250, 206, 574, "한 장이 실패해도 " + b("다음 장으로", SRV) + " 넘어가요.", SRV, 1, 33))
o.append(note_box(1250, 340, 574, "어느 파일이 " + b("왜 실패했는지", OR) + " 이름과 함께 알려 줘요.", OR, 2, 33))
js = json.loads(out("each").split("\n")[0].split(" ", 1)[1])
row = lambda r: json.dumps(r, ensure_ascii=False)
t1 = T(96, c1.top + c1.h + 34, 1728, rows("each")[:1] + [("ok", "201  " + row(js[0])), ("dim", "     … (가운데 여덟 장은 줄였어요)"), ("ok", "     " + row(js[9])), ("err", "     " + row(js[10]))], 28, "같은 열한 장", fade(3), lh=1.6)
o.append(t1.html())
o.append(t1.box(4, 4, '"name": "note.png"', RED))
o.append(why("일부만 성공한 답이에요. 상태 코드 하나로는 말할 수 없어서 본문에 하나씩 적어요.", 5))
d.save("each", o, "for 안에서 한 장씩 try로 감싸요. 실패하면 그 파일의 이름과 까닭을 적고 다음으로 넘어가요. 열 장은 저장되고 note.png만 오류로 나와요. 이런 답을 부분 성공이라고 해요. 보내는 쪽은 201만 보고 끝내면 안 되고 본문을 하나씩 확인해야 해요. 문제가 하나 풀렸지만 아직 모두 끝나야 답이 와요. 스무 장이면 그동안 화면은 아무 말도 못 해요. 데이터베이스 연결 하나도 내내 붙들고 있어요." + CLIN + REALN)

o = d.page("choose", P1, "묶어 보낼까요, 한 장씩 보낼까요")
o.append(table(96, 196, 1728, [("", 420), ("한 요청에 묶기", 640), ("한 장씩 보내기", 668)],
               [["하나가 틀리면", "코드로 따로 챙겨야 해요", "그 한 장만 실패해요"], ["크기 제한", "모두 더한 크기로 늘려야 해요", "한 장 크기면 돼요"], ["중간에 끊기면", "처음부터 다시 보내요", "남은 것만 보내요"], ["진행 표시", "다 끝나야 알아요", "한 장마다 바뀌어요"], ["어울리는 곳", "모두 성공하거나 모두 실패해야 할 때", "사진첩, 상품 사진, 문서 여러 개"]], 33, 116, attrs=STAGGER(1, 110),
               colors={(0, 1): OR, (1, 1): RED, (2, 1): RED, (3, 1): RED, (0, 2): SRV, (1, 2): SRV, (2, 2): SRV, (3, 2): SRV}))
o.append(caption(930, "상품 사진은 서로 상관없으니 " + b("한 장씩", SRV) + " 보내요. 21강의 주소를 그대로 써요", 2, size=38))
d.save("choose", o, "둘 다 실제로 쓰는 방법이에요. 계약서와 신분증처럼 두 장이 함께 있어야 뜻이 있는 것은 한 요청에 묶어요. 하나라도 빠지면 모두 실패하는 편이 맞아요. 상품 사진은 한 장이 실패해도 나머지는 쓸 수 있으니 따로 보내요. 한 장씩 보내면 서버 코드는 21강 그대로예요. 여러 장을 다루는 일은 화면이 맡아요. 3파트에서 화면을 만들어요. 앞에서 만든 /all 주소는 이제 지워도 돼요.")

# ================================================================ part 2
o = d.page("wait", P2, "거의 다 사진을 줄이는 시간이에요")
r_ = [r for r in rows("all20") if r[1].startswith("기다린")]
t1 = T(96, 196, 1728, rows("all20")[:1] + [("dim", "201 … (답은 줄였어요)")] + r_, 31, "스무 장을 한 요청에")
o.append(t1.html())
o.append(t1.box(1, 2, f"{all_s:.1f}초", RED))
yy = t1.top + t1.h + 70
rest = max(all_s - CMP[0], 0.1)
wx = 1728 * rest / all_s
o.append(f'<div{WIPE(1)} style="position:absolute;left:96px;top:{yy + 56}px;width:{wx - 6:.0f}px;height:150px;border-radius:12px;background:{CLI}"></div>')
o.append(say(96, yy, "받고 저장하고 표에 적는 시간은 잠깐이에요", CLI, 32, order=1))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{96 + wx:.0f}px;top:{yy + 56}px;width:{1728 - wx:.0f}px;height:150px;border-radius:12px;background:{RED}"></div>')
o.append(say(96 + wx + 40, yy + 96, f"사진 스무 장 줄이기. 따로 재면 {CMP[0]:.1f}초", "#FFFFFF", 42, order=1))
o.append(note_box(96, yy + 260, 830, "사진 하나를 펴고 돌리고 줄이는 데 " + b(f"{CMP[0] / 20:.2f}초", RED) + "쯤이에요. 스무 장이면 그대로 쌓여요.", RED, 2, 35))
o.append(note_box(990, yy + 260, 834, "내 컴퓨터 안이라 보내는 시간이 짧아요. 진짜 인터넷이면 " + b(f"{MB:.0f}MB", CLI) + "를 보내는 시간도 길어져요.", CLI, 2, 35))
d.save("wait", o, f"파일마다 결과를 주는 코드로 스무 장을 보냈어요. {all_s:.1f}초를 기다려요. 사진을 줄이는 코드만 따로 돌려 보니 스무 장에 {CMP[0]:.1f}초예요. 거의 전부가 계산하는 시간이에요. 15강에서 배송 회사를 기다릴 때는 컴퓨터가 노는 시간이었는데, 이번에는 컴퓨터가 정말 일하고 있어요. 실제 서비스에서는 여기에 보내는 시간이 더해져요. 집에서 올리는 속도가 1초에 5MB라면 {MB:.0f}MB에 {MB / 5:.0f}초가 걸려요. 이 숫자는 어림이에요." + CLIN + REALN + TIMEN, part=("p2", f"{all_s:.1f}초는 어디서 나오나요"))

o = d.page("three", P2, "나눌 수 있는 곳이 세 군데예요")
COLS = [("브라우저", CLI, "보내며 기다리는 시간", "여러 장을 동시에 보내요", "3파트"), ("쇼핑몰 API", SRV, "여러 고객의 요청", "일꾼 스레드와 번호표로 나눠 받아요", "15강, 19강"), ("작업자", PUR, "사진을 줄이는 계산", "줄에 세우고 여러 명이 꺼내 가요", "4파트, 5파트")]
for k, (n, c_, w1, w2, w3) in enumerate(COLS):
    x = 96 + k * 596
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:230px;width:536px;height:470px;box-sizing:border-box;border:4px solid {c_};border-radius:20px;background:#FFFFFF;padding:32px 36px;display:flex;flex-direction:column;gap:20px">'
             + p(f"font-size:46px;font-weight:900;color:{c_}", n) + p(f"font-size:26px;color:{SUB}", "맡은 것") + p(f"font-size:35px;font-weight:700;color:{INK};word-break:keep-all;line-height:1.35", w1)
             + p(f"font-size:26px;color:{SUB}", "나누는 방법") + p(f"font-size:33px;color:{INK};word-break:keep-all;line-height:1.4", w2) + "</div>")
    o.append(p(f"position:absolute;left:{x}px;top:640px;width:536px;text-align:center;font-size:29px;font-weight:700;color:{c_}", w3, fade(k + 1)))
    if k < 2:
        o.append(arrow(x + 542, 465, x + 590, 465, SUB, k + 2, 5, 16))
o.append(note_box(96, 760, 1728, "셋은 서로 다른 시간을 줄여요. 한 군데만 나누면 " + b("다음 자리에서 막혀요", RED) + ". 한 군데씩 켜면서 다시 재요.", RED, 4, 37))
o.append(caption(880, "파이썬 코드보다 먼저, 어느 시간을 줄이려는지 정해요", 5, size=40))
d.save("three", o, "오늘 강의의 지도예요. 브라우저는 파일을 보내며 기다려요. 한 장을 다 보낼 때까지 놀지 말고 여러 장을 같이 보내면 돼요. 쇼핑몰 API는 여러 요청을 한꺼번에 받아요. 15강에서 본 일꾼 스레드 40명과 19강에서 만든 번호표 열 장이 이미 나눠 받고 있어요. 작업자는 계산을 해요. 18강에서 만든 그 worker.py예요. 병렬 처리라는 말은 하나지만 줄이는 시간은 서로 달라요. 그래서 한 번에 다 고치지 않고 한 군데씩 켜며 재요.")

o = d.page("threads", P2, "사진 줄이기는 스레드로도 빨라져요")
t1 = T(96, 196, 820, rows("compare"), 31, "스무 장을 세 가지로 줄이기", lh=1.7)
o.append(t1.html())
top_ = CMP[0]
for k, (n, v_, c_) in enumerate((("차례로", CMP[0], RED), ("스레드 4", CMP[1], SRV), ("프로세스 4", CMP[2], SRV))):
    o.append(bar(1160, 216 + k * 112, 520 * v_ / top_, 84, c_, 1, label_=n, value=f"{v_:.1f}초", fs=30))
yy = 600
o.append(note_box(96, yy, 830, "15강의 매출 계산은 " + b("파이썬 코드", RED) + "였어요. GIL이라는 잠금 때문에 한 번에 한 스레드만 움직였어요.", RED, 2, 34))
o.append(note_box(990, yy, 834, "Pillow의 계산은 " + b("C 언어로 만든 부분", SRV) + "이에요. 그동안 이 잠금을 풀어 줘서 스레드 넷이 함께 일해요.", SRV, 2, 34))
o.append(caption(yy + 220, "“계산은 프로세스”도 어림이에요. 짧은 코드로 재 보고 골라요", 3, size=40))
d.save("threads", o, f"사진 스무 장을 줄이는 코드만 따로 재 봤어요. 차례로 하면 {CMP[0]:.1f}초, 스레드 넷이면 {CMP[1]:.1f}초, 프로세스 넷이면 {CMP[2]:.1f}초예요. 15강에서 파이썬으로 계산할 때는 스레드를 늘려도 그대로였어요. 파이썬에는 한 번에 한 스레드만 파이썬 코드를 돌리게 하는 잠금이 있거든요. 15강에서 GIL이라고 부른 규칙이에요. Pillow는 사진을 펴고 줄이는 동안 이 잠금을 풀어요. numpy나 압축 라이브러리도 비슷해요. 그래서 우리 서버의 일꾼 스레드도 사진을 여러 장 동시에 줄일 수 있어요. compare_shrink.py는 나눠 드리는 파일이에요. 코어 네 개인 컴퓨터에서 쟀어요. 코어가 적으면 덜 빨라져요." + REALN + TIMEN)

# ================================================================ part 3
o = d.page("sendall", P3, "전송 네 개가 남은 사진을 하나씩 가져가요")
sa = part_of("\n".join(l[2:] if l.startswith("  ") else l for l in HTML_.split("\n")), "async function sendAll", "async function watch").rstrip()
c1 = C(96, 196, 1130, "const TOGETHER = 4;\n\n" + sa, "upload.html", 28, lh=1.7, lang="js")
o.append(c1.html())
sp, last_ = lspots(c1, [("const waiting", 1, CLI), ("async function sendNext", 3, OR), ("await Promise.all", 1, SRV)])
o += sp
o.append(note_box(1280, 214, 544, m("waiting", CLI) + "은 아직 안 보낸 사진의 줄이에요.", CLI, 1, 33))
o.append(note_box(1280, 370, 544, "하나를 " + b("다 보내면", OR) + " 다음 사진을 꺼내요. 줄이 빌 때까지 되풀이해요.", OR, 2, 33))
o.append(note_box(1280, 570, 544, "이런 일꾼을 " + b("넷", SRV) + " 만들어 한꺼번에 돌려요.", SRV, 3, 33))
o.append(caption(c1.top + c1.h + 70, "19강의 번호표를 브라우저에 옮겨 놓은 모양이에요. 한 번에 네 장까지만 나가요", last_, size=37))
d.save("sendall", o, "화면 파일 upload.html은 나눠 드려요. 이 몇 줄만 읽어 봐요. 자바스크립트 12강에서 배운 async와 await예요. waiting은 보낼 사진의 목록이에요. sendNext는 줄에서 하나를 꺼내 보내고, 끝나면 또 꺼내요. shift는 배열의 맨 앞을 꺼내요. 자바스크립트는 한 번에 한 줄씩만 돌아서 둘이 같은 사진을 꺼낼 일이 없어요. Array.from은 sendNext를 네 번 불러 네 개의 약속을 만들고, Promise.all은 넷이 모두 끝나기를 기다려요. 스무 장을 한 번에 다 보내는 코드가 더 짧지만, 왜 그러지 않는지 다음다음 장에서 재 봐요.", part=("p3", "브라우저가 네 장씩 보내기"))

o = d.page("lanes", P3, "네 줄로 나눠 보내면 빈 시간이 없어요")
import random
rng, ends, bars_ = random.Random(4), [0, 0, 0, 0], []
for k in range(20):
    l = min(range(4), key=lambda i: ends[i])
    w_ = rng.randint(230, 330)
    bars_.append((l, ends[l], w_, k + 1)); ends[l] += w_ + 8
sc_ = 1500 / max(ends)
for l in range(4):
    o.append(say(96, 232 + l * 118, f"전송 {l + 1}", CLI, 30))
for l, x_, w_, n in bars_:
    o.append(block(260 + x_ * sc_, 214 + l * 118, w_ * sc_, 82, str(n), CLI if n % 2 else "#3F6FB5", 1, 28))
o.append(arrow(260, 710, 1790, 710, SUB, 1, 4, 18)); o.append(say(260, 724, "시간", SUB, 27))
o.append(note_box(96, 790, 830, "큰 사진이 하나 끼어도 " + b("나머지 세 줄", CLI) + "은 계속 보내요.", CLI, 2, 36))
o.append(note_box(990, 790, 834, "네 장씩 묶어 기다리는 방법은 " + b("가장 느린 한 장", RED) + "을 셋이 함께 기다려요.", RED, 2, 36))
o.append(caption(930, "먼저 끝난 쪽이 다음 것을 가져가는 이 모양을 5파트의 작업자도 써요", 3, size=37))
d.save("lanes", o, "사진 스무 장이 네 줄로 나뉘어 나가는 모습이에요. 네모의 길이는 설명용이고 숫자는 사진 번호예요. 먼저 끝난 줄이 다음 번호를 가져가요. 네 장을 보내고 모두 끝나기를 기다렸다가 다음 네 장을 보내는 코드도 많은데, 그러면 하나가 느릴 때 셋이 놀아요. 줄에서 꺼내 가는 방식은 저절로 고르게 나뉘어요. 작업 큐도 같은 모양이에요.")

o = d.page("howmany", P3, "스무 장을 한꺼번에 보낸다고 더 빨라지지 않아요")
t1 = T(96, 190, 1728, rows("together4")[:3], 27, "한 장씩, 한꺼번에 네 장까지")
o.append(t1.html())
yy = t1.top + t1.h + 30
o.append(table(96, yy, 1728, [("한꺼번에", 330), ("기다린 시간", 660), ("서버가 가장 많이 쓴 메모리", 738)], [[f"{n}장", "", ""] for n in (1, 4, 20)], 34, 104))
for k, n in enumerate((1, 4, 20)):
    y = yy + 94 + k * 104 + (104 - 64) / 2
    c_ = {1: RED, 4: SRV, 20: OR}[n]
    o.append(bar(430, y, 420 * t_[n] / t_[1], 64, c_, 1 + k, value=f"{t_[n]:.1f}초", fs=32))
    o.append(bar(1090, y, 480 * mem[n] / max(mem.values()), 64, SRV if n != 20 else RED, 1 + k, value=f"{mem[n]:,}MB", fs=32))
o.append(note_box(96, yy + 470, 830, "코어가 네 개라 " + b("한 번에 네 장", SRV) + "까지만 빨라져요. 나머지는 줄을 서요.", SRV, 4, 34))
o.append(note_box(990, yy + 470, 834, "펼친 사진 한 장이 메모리 " + b("36MB", RED) + "예요. 돌리고 줄이는 동안에는 더 들어요.", RED, 4, 34))
d.save("howmany", o, f"21강의 코드 그대로, 보내는 쪽만 바꿔 쟀어요. 한 장씩 차례로 보내면 {t_[1]:.1f}초, 네 장씩이면 {t_[4]:.1f}초, 스무 장을 한꺼번에 보내면 {t_[20]:.1f}초예요. 넷에서 스물로 늘려도 거의 그대로예요. 이 컴퓨터의 코어가 네 개라 한 번에 네 장만 줄일 수 있어요. 대신 메모리는 {mem[4]}MB에서 {mem[20]:,}MB로 늘어요. 4000 곱하기 3000 화소에 세 바이트씩이라 한 장을 펴면 36MB예요. 바로 세울 때 한 벌이 더 생기고, 서버에 있는 번호표 열 장 덕분에 한꺼번에 열 장까지만 펴요. 메모리가 작은 서버라면 여기서 꺼져요. 브라우저도 같은 서버에 보통 여섯 개까지만 연결하니 스무 개를 시켜도 여섯 개씩 나가요. HTTP/1.1일 때예요." + CLIN + REALN + TIMEN)

o = d.page("page", P3, "화면은 한 장마다 어디까지 갔는지 보여 줘요")
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1080px;height:760px;box-sizing:border-box;border:3px solid {LINE};border-radius:18px;background:#FFFFFF;overflow:hidden"><div style="height:58px;background:#E8E5DC;display:flex;align-items:center;padding:0 24px;font-family:{MONO};font-size:22px;color:{INK}">localhost:8000/upload</div></div>')
o.append(say(140, 276, "상품 사진 올리기", INK, 38, weight=900))
o.append(say(140, 340, "6장 가운데 3장을 보냈어요", SUB, 28, weight=400))
for k, (n, s_, c_, pn, od) in enumerate((("product01.jpg", "완료", SRV, "m1", 1), ("product02.jpg", "완료", SRV, "m2", 1), ("product03.jpg", "줄이는 중", OR, None, 1), ("product04.jpg", "보내는 중", CLI, None, 1), ("note.png", "JPEG, PNG, WebP 사진만 올릴 수 있어요", RED, None, 2), ("product05.jpg", "보내는 중", CLI, None, 1))):
    y = 402 + k * 90
    o.append(f'<div style="position:absolute;left:140px;top:{y + 84}px;width:990px;height:2px;background:{LINE}"></div>')
    if pn:
        o.append(pic(pn, 140, y + 2, 57, r=4))
    o.append(say(230, y + 18, n, INK, 29, weight=400))
    o.append(say(520, y + 18, s_, c_, 29, order=od))
o.append(f'<div{fade(2)} style="position:absolute;left:1050px;top:{402 + 4 * 90 + 16}px;width:80px;height:52px;border:2px solid {SUB};border-radius:8px;box-sizing:border-box;display:flex;align-items:center;justify-content:center">' + p(f"font-size:26px;color:{INK}", "다시") + "</div>")
o.append(note_box(1240, 214, 584, "파일마다 " + b("상태 한 줄", CLI) + "이에요. 끝난 것은 사진이 보여요.", CLI, 1, 34))
o.append(note_box(1240, 400, 584, "거절된 파일은 " + b("까닭과 다시 단추", RED) + "가 나와요. 다른 사진은 멈추지 않아요.", RED, 2, 34))
o.append(note_box(1240, 610, 584, "“20장 가운데 12장”처럼 " + b("전체 진행", OR) + "도 보여 줘요. 기다리는 사람은 이것부터 봐요.", OR, 3, 34))
d.save("page", o, "나눠 드리는 upload.html의 모습을 그린 그림이에요. 이 화면을 여는 주소와 상태는 4파트에서 서버를 고치면 생겨요. 사진은 연습용 사진이에요. 로그인하고 상품 번호를 적고 사진을 여러 장 골라요. 한 장마다 기다리는 중, 보내는 중, 줄이는 중, 완료로 바뀌어요. 실패하면 서버가 보낸 까닭이 그대로 나오고 다시 단추가 생겨요. 한 장씩 보내기로 한 덕분에 이 모든 것이 쉬워졌어요. 파일 고르기에는 accept를 적어서 사진만 보이게 해요. 그래도 서버의 확인은 그대로 둬요. accept는 화면의 편의일 뿐이에요.")

o = d.page("retry", P3, "실패한 한 장만 다시 보내요")
sn = part_of("\n".join(l[2:] if l.startswith("  ") else l for l in HTML_.split("\n")), "async function send(row)", "async function sendAll").rstrip()
sn = sn[:sn.index("    const again")] + "    …\n  }\n}"
c1 = C(96, 186, 1180, sn, "upload.html", 25, lh=1.5, lang="js")
o.append(c1.html())
sp, last_ = lspots(c1, [('form.append("file"', 1, CLI), ("const why", 2, OR), ("} catch (error)", 3, RED)])
o += sp
o.append(note_box(1330, 210, 494, "보내는 " + b("주소와 칸 이름", CLI) + "은 21강 그대로예요.", CLI, 1, 32))
o.append(note_box(1330, 410, 494, m("fetch", OR) + "는 400이어도 오류를 안 내요. 직접 봐야 해요.", OR, 2, 32))
o.append(note_box(1330, 600, 494, "인터넷이 끊긴 것도 여기로 와요. 단추를 누르면 " + b("이 한 장만", RED) + " 다시 보내요.", RED, 3, 32))
d.save("retry", o, "한 장을 보내는 함수예요. FormData에 파일을 담으면 브라우저가 21강에서 본 폼 모양으로 만들어 줘요. Content-Type은 직접 적지 않아요. 금을 뭘로 그었는지 브라우저만 알거든요. fetch는 답이 400이나 500이어도 성공으로 쳐요. 그래서 res.ok를 보고 직접 오류를 내요. 서버가 준 detail을 그대로 보여 주면 관리자가 무엇을 고칠지 알아요. 점 세 개 자리에는 다시 단추를 만드는 줄이 있어요. 답을 못 받고 끊긴 사진을 다시 보내면 같은 사진이 두 번 들어갈 수 있어요. 상품 사진은 하나를 지우면 되지만, 주문이라면 10강의 멱등 키를 붙여요.")

# ================================================================ part 4
o = d.page("handoff", P4, "답부터 하고, 줄이기는 작업자가 해요")
for k, (x, n, c_) in enumerate(((330, "브라우저", CLI), (930, "쇼핑몰 API", SRV), (1530, "작업자", PUR))):
    o.append(lane(x, 200, 300, n, c_)); o.append(vline(x, 278, 860))
o += [step_on(330, 916, 370, "사진 한 장", CLI, 1, 28), step_on(930, 344, 460, "202 “줄이는 중”", SRV, 2, 28), step_on(930, 1516, 550, "줄에 세우기", OR, 2, 28)]
o.append(f'<div{rise(3)} style="position:absolute;left:1380px;top:590px;width:300px;height:110px;border-radius:12px;background:{PUR};display:flex;align-items:center;justify-content:center">' + p("font-size:30px;font-weight:700;color:#FFFFFF", "줄이기 0.3초") + "</div>")
o += [step_on(330, 916, 760, "다 됐나요? (1초마다)", CLI, 4, 28), step_on(930, 344, 840, "“완료”와 사진", SRV, 4, 28)]
o.append(caption(910, "18강의 영수증 메일과 같은 모양이에요. 202는 “받았고, 나중에 할게요”예요", 5, size=38))
d.save("handoff", o, "18강에서 영수증 메일을 작업 큐에 맡겼어요. 사진 줄이기도 똑같이 맡겨요. 쇼핑몰 API는 원본을 저장하고 표에 적은 다음 바로 202로 답하고, 줄에 번호만 세워요. 작업자가 줄에서 꺼내 줄이고, 끝나면 표의 상태를 완료로 바꿔요. 화면은 1초마다 목록을 물어보고 완료가 된 사진을 보여 줘요. 서버는 이제 사진을 펴지 않으니 메모리도 덜 써요. 파일 자체를 줄에 넣지 않고 번호만 넣는 까닭은 Redis가 메모리에 담기 때문이에요.", part=("p4", "줄이는 일은 작업자에게"))

o = d.page("status", P4, "표에 상태 칸을 하나 더해요")
c1 = C(96, 196, 1728, CODE["s216/photos_status.sql"].strip(), "photos_status.sql", 31, lh=2.0)
o.append(c1.html())
o += [c1.box(1, 0, "ADD COLUMN", DB), c1.box(2, 0, "DEFAULT '완료'", SRV)]
yy = c1.top + c1.h + 60
for k, (n, c_, s_) in enumerate((("줄이는 중", OR, "원본은 inbox 폴더에 있어요"), ("완료", SRV, "작은 사진이 files 폴더에 있어요"), ("실패", RED, "열 수 없는 사진이었어요"))):
    x = 96 + (k * 640 if k < 2 else 640)
    y = yy if k < 2 else yy + 330
    o.append(nbox(x, y, 440, 170, n, c_, s_, 3, fs=42, mono=False))
o.append(arrow(556, yy + 85, 720, yy + 85, SRV, 3, 6, 20)); o.append(arrow(556, yy + 130, 720, yy + 400, RED, 3, 6, 20))
o.append(note_box(1240, yy - 6, 584, "이미 올린 사진은 모두 " + b("완료", SRV) + "가 돼요. 기본값 덕분에 지우고 다시 만들지 않아요.", SRV, 2, 33))
o.append(note_box(1240, yy + 330, 584, "14강에서 본 " + b("표 바꾸기", DB) + "예요. 있던 줄은 그대로 두고 칸만 더해요.", DB, 1, 33))
d.save("status", o, "사진이 지금 어떤 상태인지 표에 적어 둬요. ALTER TABLE ADD COLUMN은 있는 표에 칸을 더해요. 14강에서는 Alembic이 만들어 줬고, 여기서는 직접 적어요. NOT NULL이라 이미 있는 줄에도 값이 필요한데, DEFAULT를 적으면 PostgreSQL이 채워 줘요. 21강에서 올린 사진은 이미 줄여서 저장했으니 완료가 맞아요. 작업의 상태는 Redis에도 있지만 하루가 지나면 지워져요. 고객에게 보여 줄 상태는 데이터베이스에 둬요. shop_test에도 넣어야 테스트가 돌아요.")

o = d.page("accept", P4, "받는 함수에서는 펴지 않고 저장만 해요")
c1 = C(96, 186, 1180, part_of(END, "    check_photo(file.file)", "@router.get"), "photos.py", 25, lh=1.6)
o.append(c1.html())
sp, last_ = lspots(c1, [("check_photo", 1, OR), ("'줄이는 중'", 1, DB), ("with open(INBOX", 2, CLI), ("tasks.add_task", 1, PUR)])
o += sp
o.append(note_box(1330, 200, 494, b("싼 확인만", OR) + " 해요. 종류와 화소 수는 펴지 않아도 알아요", OR, 1, 30))
o.append(note_box(1330, 330, 494, "표 먼저. 상태는 " + b("줄이는 중", DB), DB, 2, 30))
o.append(note_box(1330, 430, 494, b("원본", CLI) + "을 inbox 폴더에 그대로 저장해요", CLI, 3, 30))
o.append(note_box(1330, 560, 494, "표가 확정된 다음 줄에 세워요. 먼저 세우면 작업자가 " + b("아직 없는 줄", RED) + "을 찾아요", PUR, 4, 30))
t1 = T(96, max(c1.top + c1.h, 660) + 28, 1728, [("cmd", cut(SC["accept"][0]["cmd"])), ("ok", next(l for l in out("accept").split("\n") if " 202 " in l)), ("out", out("accept").split("\n")[-1])], 27, "작업자를 켜기 전에 한 장", fade(last_))
o.append(t1.html())
d.save("accept", o, "upload_photo의 안쪽이에요. check_photo는 21강의 make_small에서 앞의 절반이에요. 파일의 머리말만 읽어 종류와 화소 수를 봐요. 21강에서 한 장에 0.3초쯤 걸리던 일이 빠졌어요. 원본은 inbox라는 다른 폴더에 저장해요. 밖으로 내주지 않는 폴더예요. add_task는 18강처럼 답을 보낸 뒤에 줄에 세우는 일을 해요. 그때는 표의 줄이 확정돼 있어서 작업자가 바로 찾을 수 있어요. 표를 확정한 다음 줄에 세우기 전에 서버가 꺼지면 줄이는 중에 멈춘 사진이 남아요. 이런 사진을 찾아 다시 세우는 것이 오늘의 해 보기예요." + REALN)

o = d.page("shrink", P4, "작업자는 번호를 받아 줄이고 상태를 바꿔요")
c1 = C(96, 186, 1180, CODE["s216/shrink.py"].strip("\n").split("import connect\n\n\n")[1], "shrink.py", 23, lh=1.55)
o.append(c1.html())
sp, last_ = lspots(c1, [("if row is None", 2, SUB), ("    try:", 7, RED), ("    else:", 4, SRV), ("    with connect() as conn:\n" if False else "conn.execute(\"UPDATE", 1, DB), ("source.unlink", 1, OR)])
o += sp
o.append(note_box(1330, 200, 494, "할 일이 없으면 그냥 끝내요. 5파트에서 까닭을 봐요", SUB, 1, 29))
o.append(note_box(1330, 330, 494, "끝까지 " + b("펴 보는 곳", RED) + "이에요. 반쪽 사진은 여기서 걸려요", RED, 2, 29))
o.append(note_box(1330, 460, 494, "21강의 줄이기와 저장이 그대로 왔어요", SRV, 3, 29))
o.append(note_box(1330, 590, 494, "고객이 볼 상태를 바꿔요", DB, 4, 29))
o.append(note_box(1330, 680, 494, "원본은 맨 마지막에 지워요", OR, 5, 29))
c2 = C(1330, 790, 494, 'if job["kind"] == "photo":\n    return shrink(int(job["target"]))', "worker.py의 run 함수에 두 줄", 22, attrs=fade(last_), lang="py")
o.append(c2.html())
d.save("shrink", o, "작업자가 부르는 함수예요. 사진 번호를 받아 표에서 이름을 찾고, inbox의 원본을 열어 줄여요. 사진을 펴는 줄만 try로 감쌌어요. 디스크가 꽉 차서 저장을 못 하는 것까지 실패로 적으면, 멀쩡한 사진을 못 쓰는 사진이라고 하게 돼요. 그런 오류는 밖으로 나가서 작업이 실패로 남고, 원본은 inbox에 그대로 있어요. 작은 사진을 저장하고, 상태를 바꾸고, 마지막에 원본을 지워요. 중간에 꺼져도 원본이 남아 있으니 다시 할 수 있어요. 연결은 필요한 순간에만 잠깐씩 빌려요. 18강의 worker.py에는 import 한 줄과 이 두 줄만 더해요.")

o = d.page("workline", P4, "작업자를 켜면 “완료”로 바뀌어요")
wl = [l for l in out("worker1").split("\n") if l.strip()]
t1 = T(96, 196, 850, [("cmd", "uv run worker.py")] + [("ok" if "완료" in l else "out", l) for l in wl], 27, "작업자 터미널", lh=1.7)
t2 = T(970, 196, 854, [("cmd", "curl localhost:8000/products/1/photos"), ("err", out("accept", 1)), ("dim", "(작업자를 켠 뒤)"), ("cmd", "curl localhost:8000/products/1/photos"), ("ok", out("ready", 0))], 25, "다른 터미널", lh=1.7)
o += [t1.html(), t2.html(), t2.box(1, 1, '"status":"줄이는 중"', OR), t2.box(2, 4, '"status":"완료"', SRV)]
yy = max(t1.top + t1.h, t2.top + t2.h) + 40
nm = re.findall(r"\w{32}\.webp", out("accept", 2))[0]
t3 = T(96, yy, 1728, rows("mixed"), 27, "글자 파일과 반쪽 사진을 섞어 열두 장", fade(3))
o.append(t3.html())
o.append(t3.box(4, t3.find("note.png") if False else [i for i, r in enumerate(t3.rows) if r[1].startswith("note.png")][0], "note.png  400", RED))
yy = t3.top + t3.h + 36
o.append(note_box(96, yy, 830, "글자 파일은 " + b("보내자마자 400", RED) + "이에요. 머리말만 봐도 아니까요.", RED, 4, 33))
o.append(note_box(990, yy, 834, "반쪽 사진은 받아 줬다가 " + b("실패", OR) + "가 돼요. 펴 봐야 아니까요. 나머지 열 장은 보여요.", OR, 5, 33))
d.save("workline", o, "작업자를 켜기 전에 보낸 사진은 줄에서 기다리고 있어요. 상태는 줄이는 중이에요. 작업자를 켜면 바로 꺼내 줄이고, 다시 물어보면 완료예요. 아래는 열 장에 이상한 파일 둘을 섞어 보낸 결과예요. 글자 파일은 싼 확인에서 바로 막혀요. cut.jpg는 앞부분이 멀쩡해서 통과했다가, 작업자가 끝까지 펴 보고서야 실패가 돼요. 그래서 화면은 답을 받은 다음에도 상태를 계속 물어봐야 해요. 열두 장 가운데 열한 장을 받았고 볼 수 있는 사진은 열 장이에요." + CLIN + REALN)

# ================================================================ part 5
o = d.page("workers", P5, f"작업자를 넷 켜면 {rd[1]:.1f}초가 {rd[4]:.1f}초가 돼요")
o.append(say(96, 196, "사진 스무 장이 모두 준비되기까지", INK, 34))
for k, n in enumerate((1, 2, 4)):
    o.append(bar(330, 270 + k * 116, 1240 * rd[n] / rd[1], 88, {1: RED, 2: OR, 4: SRV}[n], 1 + (k > 0), label_=f"작업자 {n}명", value=f"{rd[n]:.1f}초", fs=34))
t1 = T(96, 640, 1060, [("cmd", "uv run worker.py a"), ("cmd", "uv run worker.py b"), ("cmd", "uv run worker.py c"), ("cmd", "uv run worker.py d")], 29, "터미널마다 하나씩", fade(2))
o.append(t1.html())
o.append(note_box(1220, 650, 604, "관리자가 기다린 시간은 셋 다 " + b("1초 안", SRV) + "이에요. 줄이는 동안 화면은 이미 답을 받았어요.", SRV, 3, 33))
o.append(note_box(1220, 830, 604, "넷이라고 네 배는 아니에요. 서버와 데이터베이스도 " + b("같은 코어", RED) + "를 써요.", RED, 3, 33))
d.save("workers", o, f"작업자는 그냥 프로그램이라 터미널을 더 열어 또 켜면 돼요. 이름을 a, b, c, d로 다르게 붙여요. 까닭은 다음 장에서 봐요. 하나일 때 스무 장이 모두 준비되기까지 {rd[1]:.1f}초, 둘이면 {rd[2]:.1f}초, 넷이면 {rd[4]:.1f}초예요. 관리자가 보내고 기다린 시간은 {wt[1]:.1f}초에서 {wt[4]:.1f}초 사이예요. 작업자가 넷이면 서버도 코어를 나눠 써서 조금 늦어요. 처음의 {all_s:.1f}초와 견줘 봐요. 코어가 네 개인 컴퓨터에서 쇼핑몰 서버, PostgreSQL, Redis, 작업자 넷이 함께 돌아서 네 배는 안 돼요. 코어 수보다 많이 켜면 더 안 빨라지고 메모리만 써요." + CLIN + REALN + TIMEN, part=("p5", "작업자를 넷으로"))

o = d.page("shared", P5, "18강의 작업자를 둘 켜면 같은 사진을 두 번 줄여요")
A_, B_ = [l for l in out("shared_a").split("\n") if l.strip()], [l for l in out("shared_b").split("\n") if l.strip()]
tw_ = FACTS["twice"]
ia = next((i for i, l in enumerate(A_) if tw_ and l.startswith(tw_[0] + "번 작업")), len(A_) - 3)
t1 = T(96, 196, 850, [("cmd", "uv run worker.py")] + [("out", A_[0]), ("dim", "…")] + [("err" if tw_ and l.startswith(tw_[0] + "번 작업") else "out", l) for l in A_[max(1, ia - 1):ia + 2]], 28, "먼저 켠 작업자", lh=1.95)
t2 = T(970, 196, 854, [("cmd", "uv run worker.py")] + [("err" if l.startswith("하다 만") or (tw_ and l.startswith(tw_[0] + "번 작업")) else "out", l) for l in B_[:5]], 28, "2초 뒤에 켠 작업자", fade(1), lh=1.95)
o += [t1.html(), t2.html(), t2.box(2, next(i for i, r in enumerate(t2.rows) if r[1].startswith("하다 만")), "하다 만 작업을 다시 줄에 세웠어요", RED)]
yy = max(t1.top + t1.h, t2.top + t2.h) + 50
o.append(nbox(96, yy, 420, 130, "하는 중인 줄", RED, "jobs:working 하나", 3, fs=31, mono=False))
o.append(arrow(530, yy + 55, 690, yy + 55, RED, 3, 5, 18))
o.append(note_box(720, yy - 4, 1104, "둘이 " + b("하는 중인 줄 하나", RED) + "를 같이 써요. 나중에 켠 쪽은 거기 있는 일을 죽은 작업자가 남긴 것으로 알고 다시 줄에 세워요.", RED, 3, 34))
o.append(caption(yy + 210, "먼저 켠 쪽은 멀쩡히 일하고 있었어요. 혼자일 때만 맞는 코드였어요", 4, size=39))
d.save("shared", o, f"18강의 worker.py는 켜질 때 bring_back으로 하다 만 일을 다시 줄에 세워요. 갑자기 꺼졌다 다시 켜졌을 때 일을 잃지 않으려고 만들었어요. 그런데 작업자를 하나 더 켜면, 새 작업자가 먼저 있던 작업자의 하는 중인 일까지 되돌려요. 그래서 {', '.join(tw_) or '한'}번 작업을 두 작업자가 저마다 했어요. 사진이라면 힘만 낭비하지만, 멱등 키가 없는 메일이라면 두 통이 가요. 혼자 돌 때는 아무 문제도 없던 코드가 여럿이 되는 순간 틀리는 일은 아주 흔해요." + REALN)

o = d.page("own", P5, "하는 중인 줄을 작업자마다 따로 둬요")
c1 = C(96, 190, 1180, 'mine = f"{jobs.WORKING}:{sys.argv[1]}" if len(sys.argv) > 1 else jobs.WORKING\nbring_back(mine)', "worker.py 맨 아래", 25, lh=1.8)
o.append(c1.html())
c2 = C(96, c1.top + c1.h + 24, 1180, 'def work_once(mine=jobs.WORKING):\n    job_id = jobs.store.blmove(jobs.WAITING, mine, 1, "RIGHT", "LEFT")', "worker.py", 25, lh=1.8)
o.append(c2.html())
o += [c1.box(1, 0, 'f"{jobs.WORKING}:{sys.argv[1]}"', SRV), c1.box(2, 1, "bring_back(mine)", OR), c2.box(3, 1, "mine", SRV)]
o.append(note_box(1330, 200, 494, "이름을 a로 켜면 " + m("jobs:working:a", SRV) + "가 내 줄이에요.", SRV, 1, 31))
o.append(note_box(1330, 370, 494, b("내 줄만", OR) + " 되돌려요. 남이 하던 일은 안 건드려요.", OR, 2, 31))
yy = c2.top + c2.h + 50
o.append(nbox(96, yy + 60, 380, 110, "기다리는 줄", CLI, "모두 함께 써요", 4, fs=31, mono=False))
for k, n in enumerate("ab"):
    o.append(arrow(490, yy + 115, 640, yy + 50 + k * 140, PUR, 4, 5, 18))
    o.append(nbox(660, yy + k * 140, 420, 110, f"작업자 {n}", PUR, f"jobs:working:{n}", 4, fs=31, mono=False))
o.append(note_box(1140, yy + 30, 684, f"같은 시험을 다시 했더니 스무 장을 " + b(f"{FACTS['own'][0]}번", SRV) + " 줄였어요. 겹친 것이 없어요.", SRV, 4, 34))
o.append(caption(yy + 330, "꺼진 작업자는 " + b("같은 이름", OR) + "으로 다시 켜야 제 일을 찾아가요", 5, size=37))
d.save("own", o, "기다리는 줄은 함께 쓰고 하는 중인 줄만 나눠요. sys.argv는 명령 뒤에 붙인 글자예요. uv run worker.py a라고 켜면 a예요. 이름을 안 적으면 18강처럼 돌아요. BLMOVE는 한쪽 줄에서 꺼내 다른 줄에 넣는 일을 한 번에 해요. 그래서 둘이 동시에 꺼내도 같은 번호를 가져가지 않아요. 켜질 때는 내 이름의 줄만 되돌려요. 실제로 둘을 켜고 스무 장을 보냈더니 정확히 스무 번 일했어요. 이름을 똑같이 붙여 둘을 켜면 앞 장의 문제가 돌아와요. Docker로 여럿을 켤 때는 컨테이너 이름을 써요.", )

o = d.page("twice", P5, "그래도 두 번 할 수 있으니, 두 번 해도 괜찮게 만들어요")
c1 = C(96, 196, 1728, 'if row is None or not (photos.INBOX / row["name"]).exists():\n    return f"{photo_id}번 사진은 할 일이 없어요"', "shrink.py", 29, lh=1.8)
o.append(c1.html())
o.append(c1.box(1, 0, "not (photos.INBOX / row[\"name\"]).exists()", SRV))
yy = c1.top + c1.h + 60
o.append(table(96, yy, 1728, [("언제 두 번 하나요", 620), ("이 줄이 없으면", 560), ("이 줄이 있으면", 548)],
               [["다 하고 줄에서 빼기 직전에 꺼짐", "원본이 없어서 “실패”로 바뀌어요", "“할 일이 없어요”로 끝나요"], ["그사이 상품을 지움", "없는 사진을 찾다 오류", "“할 일이 없어요”로 끝나요"]], 32, 124, attrs=STAGGER(2, 110), colors={(0, 1): RED, (1, 1): RED, (0, 2): SRV, (1, 2): SRV}))
o.append(note_box(96, yy + 390, 1728, "10강의 " + b("멱등 키", OR) + "와 같은 생각이에요. 일을 맡길 때는 꼭 한 번보다 " + b("두 번 해도 같은 결과", SRV) + "를 목표로 해요.", SRV, 3, 36))
d.save("twice", o, "작업자가 사진을 다 줄이고 원본까지 지운 다음, 줄에서 번호를 빼기 직전에 꺼질 수 있어요. 다시 켜지면 그 번호를 또 해요. 확인하는 줄이 없으면 원본을 못 열어서 멀쩡히 완료된 사진이 실패로 바뀌어요. 그래서 원본이 없으면 이미 끝난 일로 보고 조용히 끝내요. 작업 큐를 쓰는 서비스는 대부분 적어도 한 번은 한다고 약속하지, 꼭 한 번만 한다고 약속하지 않아요. 그러니 일하는 쪽이 두 번 와도 괜찮게 만들어요. 테스트에도 같은 사진을 두 번 맡기는 것이 들어 있어요.")

# ================================================================ part 6
o = d.page("sum", P6, "한 군데씩 켤 때마다 이렇게 달라졌어요")
o.append(table(96, 196, 1728, [("사진 20장을 보내는 방법", 660), ("관리자가 기다린 시간", 380), ("서버 메모리", 300), ("하나가 틀리면", 388)],
               [["한 요청에 묶어 차례로", f"{all_s:.1f}초", f"{med(W['all20']['memory'])}MB", "코드로 챙겨야 해요"], ["한 장씩, 한꺼번에 4장", f"{t_[4]:.1f}초", f"{mem[4]}MB", "그 한 장만"], ["한 장씩, 한꺼번에 20장", f"{t_[20]:.1f}초", f"{mem[20]:,}MB", "그 한 장만"], ["4장씩 + 작업자가 줄이기", f"{wt[1]:.1f}~{wt[4]:.1f}초", f"{qmem}MB", "그 한 장만"]], 34, 122, attrs=STAGGER(1, 120),
               colors={(0, 1): RED, (1, 1): OR, (2, 1): OR, (3, 1): SRV, (2, 2): RED, (3, 2): SRV, (0, 3): RED, (3, 3): SRV}))
o.append(note_box(96, 850, 1728, "마지막 줄도 공짜는 아니에요. 작은 사진은 " + b(f"{rd[4]:.1f}~{rd[1]:.1f}초 뒤", OR) + "에 보이고, 켜 둘 프로그램과 물어보는 화면이 늘었어요.", OR, 2, 35))
o.append(caption(960, "하루에 사진 한두 장이면 21강의 코드로 충분해요", 3, size=37))
d.save("sum", o, f"오늘 잰 것을 한 표에 모았어요. 기다린 시간은 {all_s:.1f}초에서 1초 안으로 줄었고, 서버의 메모리도 줄었어요. 대신 복잡해졌어요. 작업자를 켜 둬야 하고, Redis가 필요하고, 화면은 상태를 물어봐야 하고, 두 번 하는 경우까지 생각해야 해요. 상품 사진을 가끔 한 장 올리는 쇼핑몰이라면 21강에서 멈추는 게 나아요. 여러 장을 자주 올리거나, 한 장 처리하는 데 몇 초씩 걸리는 일이라면 이쪽이에요. 숫자는 코어 네 개짜리 컴퓨터 한 대에서 잰 거예요." + TIMEN, part=("p6", "다른 일에도 쓰기"))

o = d.page("docs", P6, "RAG 문서 여러 개를 받을 때도 같은 모양이에요")
o.append(table(96, 196, 1728, [("하는 일", 420), ("상품 사진", 600), ("RAG 문서 (나중에 배워요)", 708)],
               [["싼 확인", "종류, 화소 수", "종류, 쪽 수, 크기"], ["오래 걸리는 일", "펴서 줄이기 0.3초", "글자를 뽑고 잘라 숫자로 바꾸기, 몇십 초"], ["상태", "줄이는 중, 완료, 실패", "읽는 중, 찾을 수 있음, 실패"], ["작업자 수", "코어 수만큼", "GPU나 모델이 받아 주는 만큼"], ["두 번 하면", "할 일이 없어요", "같은 문서의 조각을 지우고 다시 넣기"]], 32, 116, attrs=STAGGER(1, 110), colors={(1, 2): RED}))
o.append(caption(910, "바뀌는 것은 작업자가 부르는 함수 하나예요. 받고, 줄 세우고, 상태를 보여 주는 코드는 그대로예요", 2, size=35))
d.save("docs", o, "RAG는 문서에서 답의 근거를 찾아 주는 방법이에요. 뒤의 RAG 과목에서 배워요. 실제 서비스에서는 사용자가 PDF 여러 개를 올려요. 글자를 뽑고 조각으로 자르고 숫자 묶음으로 바꾸는 데는 사진보다 훨씬 오래 걸려요. 요청 안에서 하면 브라우저가 기다리다 끊어요. 그래서 받아 두고 줄에 세우는 모양이 거의 꼭 필요해요. 작업자 수를 정하는 기준은 달라요. 숫자로 바꾸는 계산은 GPU나 모델 서버가 하니 코어 수가 아니라 그쪽이 한꺼번에 받아 주는 수에 맞춰요. 문서 이야기의 시간은 어림이고, 이 강의에서 재지는 않았어요.")

o = d.page("direct", P6, "더 커지면 파일이 우리 서버를 안 거치게 해요")
for k, (x, n, c_) in enumerate(((330, "브라우저", CLI), (930, "쇼핑몰 API", SRV), (1530, "S3 같은 저장소", OR))):
    o.append(lane(x, 200, 340, n, c_)); o.append(vline(x, 278, 790))
o += [step_on(330, 916, 360, "사진 올릴게요", CLI, 1, 28), step_on(930, 344, 450, "5분 동안 쓸 수 있는 주소", SRV, 1, 28), step_on(330, 1516, 560, "사진은 저장소로 바로", OR, 2, 30), step_on(330, 916, 660, "다 올렸어요", CLI, 3, 28), step_on(930, 1516, 750, "정말 있는지, 사진인지 확인", SRV, 3, 28)]
o.append(note_box(96, 830, 830, "서버는 " + b("허락만", SRV) + " 하고 2.2MB씩 지나가지 않아요. 서버가 여러 대여도 폴더가 갈리지 않아요.", SRV, 4, 33))
o.append(note_box(990, 830, 834, "우리가 못 본 파일이라 " + b("올린 뒤에", RED) + " 확인해야 해요. 크기와 기한도 주소를 만들 때 정해요.", RED, 4, 33))
d.save("direct", o, "사진이나 영상이 아주 많으면 파일을 서버로 받지 않고, 브라우저가 저장소로 바로 올리게 해요. 서버는 정해진 시간 동안만 쓸 수 있는 주소를 만들어 줘요. 미리 서명한 주소라고 불러요. 브라우저는 그 주소로 파일을 보내고, 끝나면 서버에 알려요. 서버는 정말 올라왔는지, 사진이 맞는지 확인하고 작업자에게 줄이기를 맡겨요. 오늘은 그림으로만 봐요. S3를 만들고 명령으로 올리는 것은 AWS와 GCP 7강에 있어요. 제한 시간이 지난 주소와 너무 큰 파일은 저장소가 거절하는데, 진짜 S3로 확인하지는 못했어요.")

o = d.page("caps", P6, "한꺼번에 몇 개까지인지 자리마다 적어 둬요")
CP = [("브라우저", "한 번에 보내는 사진", "TOGETHER = 4", "화면마다. 고객이 열 명이면 40장", CLI), ("nginx, FastAPI", "요청 하나의 크기", "10MB", "한 장씩 보내니 늘리지 않아요", SRV), ("쇼핑몰 API", "데이터베이스를 쓰는 요청", "번호표 10장", "19강의 asyncio.Semaphore(10)", SRV), ("작업자", "동시에 줄이는 사진", "켠 작업자 수", "코어 수를 넘기지 않아요", PUR), ("기다리는 줄", "쌓인 일", "제한 없음", "길어지면 작업자를 늘리거나 알림을 받아요", RED)]
o.append(table(96, 196, 1728, [("자리", 320), ("무엇을", 440), ("몇까지", 360), ("알아 둘 것", 608)], [[e(a_), e(b_), m(c_), e(x_)] for a_, b_, c_, x_, _ in CP], 31, 118, attrs=STAGGER(1, 110), colors={(k, 0): q[4] for k, q in enumerate(CP)}))
o.append(caption(930, "어디에도 상한이 없으면 고객이 몰린 날 가장 약한 곳이 먼저 꺼져요", 2, size=38))
d.save("caps", o, "오늘까지 만든 상한을 자리마다 모았어요. 브라우저의 4는 화면 하나의 숫자라, 고객이 여럿이면 곱해져요. 그래서 서버에도 따로 상한이 있어야 해요. 19강의 번호표가 그 일을 해요. 작업자는 켠 수만큼만 일하니 줄이 아무리 길어도 메모리가 늘지 않아요. 이게 작업 큐의 큰 장점이에요. 대신 줄은 끝없이 길어질 수 있어요. 줄의 길이는 redis-cli LLEN jobs:waiting으로 봐요. 실제 서비스에서는 이 숫자를 지켜보다 길어지면 작업자를 늘려요.")

o = d.page("tests", P6, "작업자까지 테스트에서 한 걸음씩 돌려요")
TS = CODE["s216/test_photos.py"]
c1 = C(96, 190, 1130, part_of(TS, "def test_cut_photo") + "\n\n\n" + part_of(TS, "def test_same_job") + "\n\n\n" + part_of(TS, "def test_worker_brings"), "test_photos.py", 23, lh=1.5)
o.append(c1.html())
o += [c1.under(1, c1.find("worker.work_once()"), "worker.work_once()", PUR), c1.under(2, c1.find('worker.jobs.add_job'), 'add_job("photo", photo["id"])', OR), c1.under(3, c1.find('bring_back("jobs:working:b")'), 'bring_back("jobs:working:b")', RED)]
o.append(note_box(1280, 200, 544, m("work_once()", PUR) + "를 부르면 줄에서 하나를 꺼내 해요. 작업자를 따로 켜지 않아요", PUR, 1, 30))
o.append(note_box(1280, 370, 544, "같은 사진을 " + b("두 번", OR) + " 맡겨도 완료 그대로예요", OR, 2, 30))
o.append(note_box(1280, 500, 544, "b가 켜져도 " + b("a의 일", RED) + "은 안 돌아와요", RED, 3, 30))
t1 = T(1270, 620, 554, [("cmd", "uv run pytest"), ("ok", re.search(r"\d+ passed in [\d.]+s", out("tests_all"))[0])], 28, "모두 돌리기", fade(4))
o.append(t1.html())
d.save("tests", o, "18강에서처럼 작업자의 work_once를 테스트에서 직접 불러요. 한 번 부르면 일 하나를 해요. 그래서 줄이는 중인 순간과 완료된 순간을 나눠서 볼 수 있어요. 반쪽 사진은 받아 주지만 작업 뒤에 실패가 되고, 옆의 사진은 완료가 돼요. 같은 사진을 두 번 맡기는 테스트와, 다른 작업자의 줄을 건드리지 않는 테스트도 있어요. 화면인 upload.html은 여기서 확인하지 않아요. 브라우저를 움직이는 테스트는 25강에서 해요." + REALN)

d.trouble([("사진이 계속 “줄이는 중”이에요", "작업자가 안 켜져 있어요", "uv run worker.py a 켜기"), ("작업자를 켰는데 그대로예요", "다른 폴더에서 켰거나 다른 이름의 줄에 남았어요", "shop-api 폴더에서 같은 이름으로 켜기"), ('column "status" does not exist', "photos_status.sql을 안 넣었어요", "shop_demo와 shop_test 두 곳에 넣기"), ("같은 작업이 두 번 나와요", "작업자 둘의 이름이 같아요", "a, b처럼 다르게 켜기"),
           ("스무 장이 413이에요", "한 요청에 묶어 보냈어요", "한 장씩 보내기"), ("KeyError: 'BOSS'", "토큰을 내보내지 않았어요", "export BOSS=복사한_토큰"), ("upload.html이 옛 모양이에요", "브라우저가 담아 둔 것을 보여 줘요", "새로 고침")],
          "오늘 자주 만나는 화면이에요. 사진이 계속 줄이는 중이면 작업자부터 봐요. 작업자는 서버와 같은 폴더에서 켜야 해요. inbox와 files를 이름으로만 찾아서, 다른 폴더에서 켜면 원본을 못 찾고 할 일이 없다고 해요. 작업자가 하던 일을 두고 꺼졌다면 같은 이름으로 다시 켜야 그 일을 찾아가요. 토큰은 30분짜리라 오래 두면 다시 로그인해야 해요.")
d.recap([("여러 장을 보낼 때", "한 장씩, 네 장까지", "Array.from({ length: 4 }, sendNext)", CLI),
         ("오래 걸리는 계산을 뺄 때", "작업 큐", "tasks.add_task(add_job, \"photo\", id)", PUR),
         ("어디까지 됐는지 보일 때", "상태 칸", "'줄이는 중' → '완료' 또는 '실패'", DB),
         ("작업자를 늘릴 때", "작업자마다 내 줄", "jobs:working:a, jobs:working:b", OR),
         ("두 번 할 수 있을 때", "두 번 해도 같게", "원본이 없으면 끝난 일", SRV)],
        "23강에서는 동료가 테스트를 안 돌리고 병합해요. GitHub이 대신 테스트를 돌리고, 통과한 코드만 이미지로 만들게 해요.",
        "언제 무엇을 쓰는지 한 표에 모았어요. 해 보기는 멈춘 사진 찾기예요. 서버가 표에 적은 다음 줄에 세우기 전에 꺼지면, 사진이 줄이는 중에 영원히 머물러요. 10분이 넘은 줄이는 중 사진을 찾아 다시 줄에 세우는 requeue.py를 만들어 봐요. 힌트는 세 가지예요. photos 표에는 시각 칸이 없으니 inbox 파일의 시각을 봐요. sweep.py에 그 코드가 있어요. 두 번 맡겨도 괜찮게 만들어 뒀으니 조금 넉넉하게 세워도 돼요. 끝낸 코드는 커밋해요.")
d.cheatsheet("여러 장 나눠 처리하기", ("화면과 서버", CLI, [("<input type=\"file\" multiple>", "여러 장 고르기"), ("waiting.shift()", "줄의 맨 앞 꺼내기"), ("await Promise.all([…])", "모두 끝나기를 기다리기"), ("list[UploadFile]", "한 요청에 여러 파일 받기"), ("status_code=202", "받았고 나중에 할게요"), ("ADD COLUMN … DEFAULT", "있던 줄을 두고 칸 더하기")]),
             ("작업자", PUR, [("uv run worker.py a", "a라는 이름으로 켜기"), ("BLMOVE 기다림 내줄 …", "겹치지 않게 하나 꺼내기"), ("bring_back(mine)", "내가 하다 만 일만 되돌리기"), ("LLEN jobs:waiting", "기다리는 일의 수 보기"), ("ThreadPoolExecutor(4)", "스레드 네 개로 나누기"), ("worker.work_once()", "테스트에서 일 하나 하기")]),
             "오늘 쓴 것만 모았어요. 왼쪽은 보내고 받는 쪽, 오른쪽은 줄이는 쪽이에요. BLMOVE는 redis-cli에서 직접 칠 일은 거의 없고 worker.py 안에서 써요. LLEN은 docker exec my-redis redis-cli 뒤에 붙여요. 기다리는 일이 줄지 않으면 작업자가 켜져 있는지부터 봐요.", kw=(450, 390))

ORDER = ["cover", "toc", "list", "toobig", "onebad", "each", "choose", "wait", "three", "threads", "sendall", "lanes", "howmany", "page", "retry", "handoff", "status", "accept", "shrink", "workline",
         "workers", "shared", "own", "twice", "sum", "docs", "direct", "caps", "tests", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "열한 장 가운데 하나가 틀리면", "list", "choose"), ("Clock", OR, f"{all_s:.1f}초는 어디서 나오나요", "wait", "threads"), ("PaperPlane", CLI, "브라우저가 네 장씩 보내기", "sendall", "retry"),
                 ("Archive", DB, "줄이는 일은 작업자에게", "handoff", "workline"), ("Users", PUR, "작업자를 넷으로", "workers", "twice"), ("Link", SRV, "다른 일에도 쓰기", "sum", "tests")],
         "사진 스무 장을 한꺼번에 올려요. 1파트에서 한 요청에 묶어 보내 보고 무엇이 불편한지 봐요. 2파트에서 시간이 어디서 나오는지 재고, 나눌 수 있는 세 군데를 정해요. 3파트는 브라우저, 4파트와 5파트는 작업자예요. 6파트에서 앞뒤를 한 표로 견주고 다른 일에 옮겨 봐요. 끝에는 막힐 때 보는 표와 한 장 요약이 있어요.")
