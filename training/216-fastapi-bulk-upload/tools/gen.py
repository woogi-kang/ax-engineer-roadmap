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
PK = V["packages"]
REALN = f" 출력은 uv 0.14.0, Python 3.15.3, FastAPI {PK['fastapi']}, Pillow {PK['pillow']}, PostgreSQL {V['server'].split()[0]}로 Linux에서 실행한 결과예요."
TIMEN = " 시간은 세 번 재서 가운데 값을 적었고, 컴퓨터마다 달라요."
END, HTML_ = CODE["s216/photos.py"], CODE["s216/upload.html"]
N1, N2, N3 = "한 요청에 여러 장 보내기", "시간이 오래 걸리는 부분 찾기", "브라우저에서 네 장씩 보내기"
N4, N5, N6 = "크기 줄이기를 작업자에게 맡기기", "작업자 여러 개 실행하기", "다른 기능에 적용하기"
P1, P2, P3, P4, P5, P6 = (f"{k + 1}. {n}" for k, n in enumerate((N1, N2, N3, N4, N5, N6)))
MB = FACTS["bytes"] / 1e6
W, WK, CMP = FACTS["wait"], FACTS["workers"], [sorted(x)[1] for x in zip(*FACTS["compare"])]
med = lambda xs: sorted(xs)[(len(xs) - 1) // 2]
all_s = med(W["all20"]["seconds"])
t_ = {n: med(W[f"together{n}"]["seconds"]) for n in (1, 4, 20)}
mem = {n: med(W[f"together{n}"]["memory"]) for n in (1, 4, 20)}
rd = {n: med(WK[str(n)]["ready"]) for n in (1, 2, 4)}
wt = {n: med(WK[str(n)]["wait"]) for n in (1, 2, 4)}
qmem = med(WK["4"]["memory"])
AUTHS = ' -H "Authorization: Bearer $BOSS"'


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
d.cover(["여러 장을", "나눠 처리하기"], ["상품 사진 스무 장을 한꺼번에", "올릴 때 기다리는 시간 줄이기"], art,
        "관리자가 상품 사진 스무 장을 한꺼번에 올리는 기능을 만들어요. 먼저 21강의 코드로 여러 장을 한 요청에 보내 보고 어떤 문제가 생기는지 확인해요. 그다음 사진 전송과 크기 줄이기를 나눠서 기다리는 시간을 줄여요. 오른쪽은 연습용 사진 스무 장 가운데 여덟 장이에요. 21강까지 만든 ~/shop-api에서 이어서 해요.")

# ================================================================ part 1
o = d.page("list", P1, "list[UploadFile]로 여러 파일을 한 번에 받기")
c1 = C(96, 200, 1728, CODE["v/all"].strip("\n"), "photos.py 맨 아래", 31, lh=1.75)
o.append(c1.html())
o += [c1.box(1, c1.find("product_id: int, files"), "files: list[UploadFile]", CLI), c1.box(2, c1.find("return ["), "upload_photo(product_id, file, conn)", SRV)]
yy = c1.top + c1.h + 60
o.append(note_box(96, yy, 830, "폼에 " + m("files", CLI) + "라는 필드가 여러 개 있으면 " + b("리스트", CLI) + "로 받아요.", CLI, 1, 35))
o.append(note_box(990, yy, 834, "21강에서 만든 함수를 " + b("한 장씩 호출해요", SRV) + ". 확인하고 줄이고 저장하는 코드는 그대로예요.", SRV, 2, 35))
o.append(caption(yy + 210, "요청을 보낼 주소는 /products/1/photos/all이에요", 3, size=42))
d.save("list", o, "매개변수를 list[UploadFile]로 적으면 같은 필드 이름으로 온 파일을 모두 리스트로 받아요. 브라우저에서는 input에 multiple을 적으면 파일을 여러 개 고를 수 있어요. 21강의 upload_photo는 POST 요청을 처리하는 함수지만, 보통 파이썬 함수처럼 인자를 직접 넣어 호출해도 돼요. 그래서 새로 쓴 코드가 몇 줄뿐이에요. 다음 쪽에서 이 주소로 사진 열 장을 보내요. 연습용 사진 스무 장은 uv run make_photos.py 20으로 만들어요.", part=("p1", N1))

o = d.page("toobig", P1, "한 요청에 열 장을 담으면 10MB 제한에 걸려요")
t1 = T(96, 196, 1728, rows("too_big", kind="err"), 31, "사진 열 장을 한 요청에")
o.append(t1.html())
o.append(t1.box(1, 1, "413", RED))
yy = t1.top + t1.h + 50
o.append(tiles(96, yy, 92, 10, 10, 1, colors={k: (SRV if k < 4 else RED) for k in range(10)}, labels={k: "2.2" for k in range(10) if k != 4}))
o.append(f'<div{fade(1)} style="position:absolute;left:{96 + 4.6 * 102:.0f}px;top:{yy - 16}px;width:5px;height:124px;background:{INK}"></div>')
o.append(say(96 + 4.6 * 102 + 16, yy + 102, "10MB", INK, 28, order=1))
o.append(note_box(1190, yy, 634, "한 장은 2.2MB, 열 장은 22MB예요. 21강에서 정한 " + b("10MB 제한", RED) + "을 넘어요.", RED, 1, 33))
c1 = C(96, yy + 180, 1000, '@router.post(\n    "/products/{product_id}/photos/all",\n    status_code=201,\n    dependencies=[Depends(get_admin)],\n    max_body_size=100 * 1024 * 1024,\n)', "photos.py", 25, lh=1.55, attrs=fade(2))
o.append(c1.html())
o.append(c1.box(3, 4, "max_body_size=100 * 1024 * 1024", OR))
o.append(note_box(1190, c1.top + 20, 634, "이 주소의 제한만 " + b("100MB", OR) + "로 늘릴 수 있지만, 로그인하지 않은 사람이 보낸 100MB도 끝까지 받게 돼요.", OR, 3, 33))
d.save("toobig", o, "사진 열 장을 한 요청에 담아 보냈더니 413으로 거절됐어요. 요청 하나의 크기를 10MB로 제한했기 때문이에요. 네모 하나가 2.2MB인 사진 한 장이고, 네 장까지만 들어가요. max_body_size는 주소마다 따로 정할 수 있어서, 이 주소만 100MB로 늘리면 열 장도 받아요. 다만 21강에서 확인한 것처럼 로그인은 요청 본문을 다 받은 다음에 확인해요. 제한을 늘린 만큼 로그인하지 않은 사람이 보낸 큰 요청도 받게 돼요. nginx의 제한도 함께 늘려야 해요. 명령을 실행하기 전에 export BOSS=…로 관리자 토큰을 넣어 뒀어요." + REALN)

o = d.page("onebad", P1, "텍스트 파일 하나 때문에 사진 열 장도 저장되지 않아요")
t1 = T(96, 196, 1728, rows("one_bad", 0, "err") + [("cmd", "docker exec my-pg psql … -c 'SELECT count(*) FROM photos'"), ("err", out("one_bad", 1).split("\n")[2].strip()), ("cmd", "ls files | wc -l"), ("err", out("one_bad", 2))], 28, "사진 열 장과 텍스트 파일 하나", lh=1.6)
o.append(t1.html())
o += [t1.box(1, 1, "400", RED), t1.box(2, 4, out("one_bad", 1).split("\n")[2].strip(), RED), t1.box(3, 6, out("one_bad", 2), RED)]
yy = t1.top + t1.h + 50
o.append(tiles(96, yy, 92, 11, 11, None, colors={k: (SUB if k < 10 else RED) for k in range(11)}))
o.append(note_box(1290, yy - 4, 534, "3초 넘게 기다렸는데 " + b("정상인 열 장", INK) + "도 다시 보내야 해요.", RED, 1, 32))
o.append(note_box(96, yy + 150, 830, "테이블은 " + b("0행", DB) + ". 한 요청이 트랜잭션 하나라서 모두 취소됐어요.", DB, 2, 34))
o.append(note_box(990, yy + 150, 834, "폴더에는 파일 " + b("10개", RED) + "가 남았어요. 앞의 열 장은 이미 저장한 뒤였어요.", RED, 3, 34))
o.append(caption(yy + 320, "데이터베이스 작업은 취소되지만 저장한 파일은 그대로 남아요", 4, size=40))
d.save("onebad", o, "사진 열 장 뒤에 텍스트 파일 note.png를 하나 넣었어요. 앞에서부터 한 장씩 확인하고 줄여서 저장하다가 열한 번째 파일에서 400 오류가 나요. 오류가 나면 요청의 트랜잭션이 롤백돼서 테이블에는 한 행도 남지 않아요. 하지만 폴더에 저장한 파일은 롤백되지 않아서 열 개가 그대로 있어요. 21강에서는 파일이 하나라서 테이블에 먼저 저장하는 것으로 해결했지만, 여러 장이면 앞의 사진 파일을 이미 저장한 다음에 뒤의 파일에서 실패할 수 있어요. 응답도 사진만 올릴 수 있다는 한 줄이라 관리자는 어느 파일이 잘못됐는지 알 수 없어요. psql 명령의 점 세 개 자리에는 -U postgres -d shop_demo가 있어요.")

o = d.page("each", P1, "파일마다 결과를 따로 담아 응답하기")
c1 = C(96, 190, 1100, part_of(CODE["v/each"], "    results = []", "zzz"), "photos.py", 26, lh=1.6)
o.append(c1.html())
o += [c1.box(1, c1.find("try:"), "try:", SRV), c1.box(2, c1.find("except HTTPException"), "except HTTPException as error:", OR)]
o.append(note_box(1250, 206, 574, "한 장이 실패해도 " + b("다음 파일", SRV) + "을 계속 처리해요.", SRV, 1, 33))
o.append(note_box(1250, 340, 574, "실패한 파일의 이름과 " + b("이유", OR) + "를 결과에 넣어요.", OR, 2, 33))
js = json.loads(out("each").split("\n")[0].split(" ", 1)[1])
row = lambda r: json.dumps(r, ensure_ascii=False)
t1 = T(96, c1.top + c1.h + 34, 1728, rows("each")[:1] + [("ok", "201  " + row(js[0])), ("dim", "     … (가운데 여덟 장은 생략)"), ("ok", "     " + row(js[9])), ("err", "     " + row(js[10]))], 28, "같은 파일 열한 개", fade(3), lh=1.6)
o.append(t1.html())
o.append(t1.box(4, 4, '"name": "note.png"', RED))
o.append(why("성공한 파일과 실패한 파일이 섞이면 상태 코드 하나로 알릴 수 없어서, 본문에 파일마다 적어요.", 5))
d.save("each", o, "for 문 안에서 파일마다 try를 써요. 실패하면 그 파일의 이름과 이유를 결과에 넣고 다음 파일을 처리해요. 이번에는 열 장이 저장되고 note.png에만 오류가 나왔어요. 이렇게 일부만 성공한 것을 부분 성공이라고 해요. 상태 코드가 201이어도 실패한 파일이 있을 수 있으니, 화면에서는 본문의 결과를 하나씩 확인해야 해요. 어느 파일이 잘못됐는지는 알게 됐지만 모든 파일을 처리한 뒤에야 응답이 와요. 스무 장을 보내면 그동안 화면에 진행 상황을 보여 줄 수 없고, 데이터베이스 연결 하나도 계속 차지해요.")

o = d.page("choose", P1, "한 요청에 묶기와 한 장씩 보내기 비교")
o.append(table(96, 196, 1728, [("", 420), ("한 요청에 묶기", 640), ("한 장씩 보내기", 668)],
               [["파일 하나가 잘못됐을 때", "코드로 따로 처리해야 해요", "그 한 장만 실패해요"], ["크기 제한", "모든 파일을 더한 크기로 늘려요", "한 장 크기면 충분해요"], ["중간에 연결이 끊겼을 때", "처음부터 다시 보내요", "남은 파일만 보내요"], ["진행 상황 표시", "모두 끝나야 알 수 있어요", "한 장 끝날 때마다 바뀌어요"], ["쓰는 경우", "하나라도 빠지면 접수할 수 없는 서류", "상품 사진, 사진첩, 문서 여러 개"]], 33, 116, attrs=STAGGER(1, 110),
               colors={(0, 1): OR, (1, 1): RED, (2, 1): RED, (3, 1): RED, (0, 2): SRV, (1, 2): SRV, (2, 2): SRV, (3, 2): SRV}))
o.append(caption(930, "상품 사진은 " + b("한 장씩", SRV) + " 보내고, 21강에서 만든 주소를 그대로 써요", 2, size=38))
d.save("choose", o, "둘 다 실제 서비스에서 쓰는 방법이에요. 계약서와 신분증처럼 모두 있어야 접수되는 서류는 한 요청에 묶어요. 하나라도 빠지면 모두 실패해야 하기 때문이에요. 상품 사진은 한 장이 실패해도 나머지를 쓸 수 있으니 따로 보내요. 한 장씩 보낼 때는 21강의 서버 코드를 그대로 쓰고, 여러 장을 나눠 보내는 코드만 3파트에서 화면에 만들어요. 앞에서 만든 /all 주소는 측정이 끝나면 지워요.")

# ================================================================ part 2
o = d.page("wait", P2, "기다린 시간은 거의 다 사진 크기를 줄이는 시간이에요")
r_ = [r for r in rows("all20") if r[1].startswith("기다린")]
t1 = T(96, 196, 1728, rows("all20")[:1] + [("dim", "201 … (응답 본문은 생략)")] + r_, 31, "사진 스무 장을 한 요청에")
o.append(t1.html())
o.append(t1.box(1, 2, f"{all_s:.1f}초", RED))
yy = t1.top + t1.h + 70
rest = max(all_s - CMP[0], 0.1)
wx = 1728 * rest / all_s
o.append(f'<div{WIPE(1)} style="position:absolute;left:96px;top:{yy + 56}px;width:{wx - 6:.0f}px;height:150px;border-radius:12px;background:{CLI}"></div>')
o.append(say(96, yy, "사진을 받아 폴더와 테이블에 저장하는 시간", CLI, 32, order=1))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{96 + wx:.0f}px;top:{yy + 56}px;width:{1728 - wx:.0f}px;height:150px;border-radius:12px;background:{RED}"></div>')
o.append(say(96 + wx + 40, yy + 96, f"스무 장의 크기를 줄이는 시간. 따로 재면 {CMP[0]:.1f}초", "#FFFFFF", 42, order=1))
o.append(note_box(96, yy + 260, 830, "한 장을 읽고 돌려서 줄이는 데 " + b(f"{CMP[0] / 20:.2f}초", RED) + "쯤 걸려요. 스무 장을 차례로 줄이면 스무 배가 돼요.", RED, 2, 35))
o.append(note_box(990, yy + 260, 834, "같은 컴퓨터에서 보내서 전송 시간이 짧아요. 인터넷으로 " + b(f"{MB:.0f}MB", CLI) + "를 보내면 더 오래 걸려요.", CLI, 2, 35))
d.save("wait", o, f"파일마다 결과를 알려 주도록 바꾼 코드에 스무 장을 보냈더니 응답까지 {all_s:.1f}초가 걸렸어요. 사진 크기를 줄이는 코드만 따로 실행해도 {CMP[0]:.1f}초가 걸려요. 기다린 시간의 거의 전부를 계산에 썼다는 뜻이에요. 15강에서 택배사의 응답을 기다릴 때는 CPU가 할 일이 없었지만, 이번에는 CPU가 계속 계산하고 있어요. 실제 서비스에서는 여기에 전송 시간이 더해져요. 1초에 5MB를 보내는 인터넷이라면 {MB:.0f}MB에 {MB / 5:.0f}초가 걸려요. 전송 시간은 직접 재지 않고 계산한 값이에요." + TIMEN, part=("p2", N2))

o = d.page("three", P2, "브라우저, 서버, 작업자에서 줄일 수 있는 시간")
COLS = [("브라우저", CLI, "사진을 보내는 시간", "여러 장을 동시에 보내요", "3파트"), ("쇼핑몰 서버", SRV, "다른 요청이 기다리는 시간", "스레드로 나눠 받고 동시에 받을 수를 정해요", "15강, 19강"), ("작업자", PUR, "사진 크기를 줄이는 시간", "큐에 넣고 여러 작업자가 꺼내 처리해요", "4파트, 5파트")]
for k, (n, c_, w1, w2, w3) in enumerate(COLS):
    x = 96 + k * 596
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:230px;width:536px;height:470px;box-sizing:border-box;border:4px solid {c_};border-radius:20px;background:#FFFFFF;padding:32px 36px;display:flex;flex-direction:column;gap:20px">'
             + p(f"font-size:46px;font-weight:900;color:{c_}", n) + p(f"font-size:26px;color:{SUB}", "줄이는 시간") + p(f"font-size:35px;font-weight:700;color:{INK};word-break:keep-all;line-height:1.35", w1)
             + p(f"font-size:26px;color:{SUB}", "나누는 방법") + p(f"font-size:33px;color:{INK};word-break:keep-all;line-height:1.4", w2) + "</div>")
    o.append(p(f"position:absolute;left:{x}px;top:640px;width:536px;text-align:center;font-size:29px;font-weight:700;color:{c_}", w3, fade(k + 1)))
    if k < 2:
        o.append(arrow(x + 542, 465, x + 590, 465, SUB, k + 2, 5, 16))
o.append(note_box(96, 760, 1728, "세 곳에서 줄일 수 있는 시간이 서로 달라요. 한 곳만 바꾸면 " + b("다음 단계가 느려서", RED) + " 전체 시간은 그대로일 수 있어요.", RED, 4, 37))
o.append(caption(900, "한 곳씩 바꾸고 그때마다 시간을 다시 재요", 5, size=40))
d.save("three", o, "왼쪽부터 사진이 처리되는 순서예요. 브라우저에서는 한 장의 응답이 올 때까지 기다리지 말고 여러 장을 동시에 보내요. 쇼핑몰 서버는 여러 요청을 함께 받아야 해요. 15강에서 본 스레드 40개와 19강에서 Semaphore로 정한 상한 10개를 그대로 써요. 작업자는 18강에서 만든 worker.py이고 크기 줄이기를 맡아요. 세 곳을 한꺼번에 바꾸면 무엇 때문에 빨라졌는지 알 수 없으니, 한 곳을 바꿀 때마다 다시 재요.")

o = d.page("threads", P2, "사진 크기 줄이기는 스레드로 나눠도 빨라져요")
t1 = T(96, 196, 820, rows("compare"), 31, "스무 장을 세 가지 방법으로 줄이기", lh=1.7)
o.append(t1.html())
top_ = CMP[0]
for k, (n, v_, c_) in enumerate((("차례로", CMP[0], RED), ("스레드 4", CMP[1], SRV), ("프로세스 4", CMP[2], SRV))):
    o.append(bar(1160, 216 + k * 112, 520 * v_ / top_, 84, c_, 1, label_=n, value=f"{v_:.1f}초", fs=30))
yy = 600
o.append(note_box(96, yy, 830, "15강의 매출 계산은 " + b("파이썬 코드", RED) + "였어요. GIL 때문에 스레드를 늘려도 한 번에 하나만 계산했어요.", RED, 2, 34))
o.append(note_box(990, yy, 834, "Pillow의 계산은 " + b("C 언어로 만든 코드", SRV) + "가 해요. 계산하는 동안 GIL을 풀어서 스레드 네 개가 함께 계산해요.", SRV, 2, 34))
o.append(caption(yy + 240, "스레드가 나은지 프로세스가 나은지는 짧은 코드로 재 보고 골라요", 3, size=40))
d.save("threads", o, f"사진 스무 장의 크기를 줄이는 코드만 따로 쟀어요. 차례로 하면 {CMP[0]:.1f}초, 스레드 네 개면 {CMP[1]:.1f}초, 프로세스 네 개면 {CMP[2]:.1f}초예요. 15강에서 파이썬으로 매출을 계산할 때는 스레드를 늘려도 빨라지지 않았어요. GIL은 한 번에 스레드 하나만 파이썬 코드를 실행하게 하는 규칙이에요. Pillow는 사진을 읽고 줄이는 동안 GIL을 풀어서 다른 스레드도 함께 실행돼요. numpy나 압축 라이브러리에도 이렇게 동작하는 기능이 있어요. 그래서 우리 서버의 스레드도 여러 사진을 동시에 줄일 수 있어요. compare_shrink.py는 실습 파일에 들어 있어요. 코어가 네 개인 컴퓨터에서 잰 값이라, 코어가 더 적으면 이만큼 빨라지지 않아요.")

# ================================================================ part 3
o = d.page("sendall", P3, "동시에 네 장까지만 보내는 코드")
sa = part_of("\n".join(l[2:] if l.startswith("  ") else l for l in HTML_.split("\n")), "async function sendAll", "async function watch").rstrip()
c1 = C(96, 196, 1130, "const TOGETHER = 4;\n\n" + sa, "upload.html", 28, lh=1.7, lang="js")
o.append(c1.html())
sp, last_ = lspots(c1, [("const waiting", 1, CLI), ("async function sendNext", 3, OR), ("await Promise.all", 1, SRV)])
o += sp
o.append(note_box(1280, 214, 544, m("waiting", CLI) + "은 아직 보내지 않은 사진의 배열이에요.", CLI, 1, 33))
o.append(note_box(1280, 370, 544, "한 장을 " + b("다 보내면", OR) + " 다음 사진을 꺼내요. 배열이 빌 때까지 반복해요.", OR, 2, 33))
o.append(note_box(1280, 570, 544, m("sendNext", SRV) + " 네 개를 동시에 실행하고 모두 끝나기를 기다려요.", SRV, 3, 33))
o.append(caption(c1.top + c1.h + 70, "19강에서는 서버가 동시에 처리할 수를 정했고, 여기서는 브라우저가 동시에 보낼 수를 정해요", last_, size=37))
d.save("sendall", o, "화면 파일 upload.html은 실습 파일로 받으니, 여기서는 사진을 네 장씩 보내는 부분만 읽어요. 자바스크립트 12강에서 배운 async와 await를 썼어요. waiting은 보낼 사진을 담은 배열이에요. sendNext는 shift로 배열의 맨 앞 사진을 꺼내서 보내고, 응답이 오면 다음 사진을 꺼내요. 자바스크립트 코드는 한 번에 한 줄씩 실행되기 때문에 두 sendNext가 같은 사진을 꺼내지 않아요. Array.from은 sendNext를 네 번 호출해서 Promise 네 개를 만들고, Promise.all은 네 개가 모두 끝날 때까지 기다려요. 스무 장을 한 번에 보내는 코드가 더 짧지만, 두 쪽 뒤에서 재 보면 네 장씩 보낼 때보다 빠르지 않아요.", part=("p3", N3))

o = d.page("lanes", P3, "먼저 끝난 전송이 다음 사진을 이어서 보내요")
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
o.append(note_box(96, 790, 830, "큰 사진 하나가 오래 걸려도 " + b("나머지 세 전송", CLI) + "은 계속 다음 사진을 보내요.", CLI, 2, 36))
o.append(note_box(990, 790, 834, "네 장씩 묶어서 보내면 " + b("가장 느린 한 장", RED) + "이 끝날 때까지 나머지 전송이 멈춰요.", RED, 2, 36))
o.append(caption(940, "5파트의 작업자들도 먼저 끝난 쪽이 다음 작업을 꺼내요", 3, size=37))
d.save("lanes", o, "사진 스무 장을 네 개씩 동시에 보내는 순서예요. 네모 안의 숫자는 사진 번호이고, 네모의 길이는 설명하려고 정한 값이라 잰 시간과 관계가 없어요. 먼저 끝난 전송이 다음 번호를 가져가요. 네 장이 모두 끝난 뒤에 다음 네 장을 보내는 방법도 있지만, 한 장이 느리면 나머지 세 전송이 그 한 장을 기다려야 해요. 끝날 때마다 하나씩 꺼내면 사진 크기가 달라도 네 전송이 고르게 나눠 보내요.")

o = d.page("howmany", P3, "동시에 보내는 수를 4에서 20으로 늘려도 더 빨라지지 않아요")
t1 = T(96, 190, 1728, rows("together4")[:3], 27, "한 장씩, 동시에 네 장까지")
o.append(t1.html())
yy = t1.top + t1.h + 30
o.append(table(96, yy, 1728, [("동시에 보낸 수", 330), ("기다린 시간", 660), ("서버가 가장 많이 쓴 메모리", 738)], [[f"{n}장", "", ""] for n in (1, 4, 20)], 34, 104))
for k, n in enumerate((1, 4, 20)):
    y = yy + 94 + k * 104 + (104 - 64) / 2
    c_ = {1: RED, 4: SRV, 20: OR}[n]
    o.append(bar(430, y, 420 * t_[n] / t_[1], 64, c_, 1 + k, value=f"{t_[n]:.1f}초", fs=32))
    o.append(bar(1090, y, 480 * mem[n] / max(mem.values()), 64, SRV if n != 20 else RED, 1 + k, value=f"{mem[n]:,}MB", fs=32))
o.append(note_box(96, yy + 470, 830, "코어가 네 개라서 크기를 " + b("동시에 네 장", SRV) + "까지만 줄일 수 있어요. 나머지는 차례를 기다려요.", SRV, 4, 34))
o.append(note_box(990, yy + 470, 834, "사진 한 장의 압축을 풀면 메모리를 " + b("36MB", RED) + " 써요. 돌리고 줄이는 동안에는 더 필요해요.", RED, 4, 34))
d.save("howmany", o, f"서버 코드는 21강 그대로 두고 보내는 수만 바꿔서 쟀어요. 한 장씩 차례로 보내면 {t_[1]:.1f}초, 동시에 네 장이면 {t_[4]:.1f}초, 스무 장이면 {t_[20]:.1f}초예요. 이 컴퓨터는 코어가 네 개라서 크기를 동시에 네 장까지만 줄일 수 있어요. 메모리는 {mem[4]}MB에서 {mem[20]:,}MB로 늘었어요. 가로 4000, 세로 3000픽셀에 픽셀마다 3바이트를 쓰니 압축을 푼 사진 한 장이 36MB예요. 사진을 똑바로 돌릴 때 한 벌이 더 생겨요. 서버는 19강의 Semaphore 때문에 요청을 동시에 열 개까지만 처리해요. 메모리가 작은 서버라면 사진 스무 장만으로도 메모리가 부족해서 꺼질 수 있어요. HTTP/1.1에서는 브라우저가 같은 서버에 연결을 보통 여섯 개까지만 열어서, 코드에서 스무 장을 동시에 보내도 실제로는 여섯 장씩 전송돼요." + TIMEN)

o = d.page("page", P3, "사진마다 진행 상태를 보여 주는 화면")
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
o.append(note_box(1240, 214, 584, "파일마다 " + b("상태", CLI) + "를 표시하고, 완료된 사진은 미리 보여 줘요.", CLI, 1, 34))
o.append(note_box(1240, 400, 584, "거절된 파일에는 " + b("이유와 다시 버튼", RED) + "이 나와요. 다른 사진은 계속 전송돼요.", RED, 2, 34))
o.append(note_box(1240, 610, 584, "맨 위에는 몇 장 가운데 몇 장을 보냈는지 " + b("전체 진행 상황", OR) + "이 나와요.", OR, 3, 34))
d.save("page", o, "실습 파일 upload.html의 화면을 옮겨 그린 그림이고, 사진은 연습용 사진이에요. 이 화면을 여는 주소와 “줄이는 중”이라는 상태는 4파트에서 서버를 고칠 때 만들어요. 로그인한 뒤 상품 번호를 적고 사진을 여러 장 골라요. 사진마다 상태가 기다리는 중, 보내는 중, 줄이는 중, 완료로 바뀌어요. 실패하면 서버가 보낸 이유와 다시 버튼이 나와요. 한 장씩 따로 보내기 때문에 사진마다 상태를 표시할 수 있어요. input에는 accept를 적어서 파일을 고르는 창에 사진만 보이게 했어요. 사용자가 이 설정을 바꿔 다른 파일을 고를 수 있으니 서버에서도 파일 종류를 확인해요.")

o = d.page("retry", P3, "실패한 사진 한 장만 다시 보내기")
sn = part_of("\n".join(l[2:] if l.startswith("  ") else l for l in HTML_.split("\n")), "async function send(row)", "async function sendAll").rstrip()
sn = sn[:sn.index("    const again")] + "    …\n  }\n}"
c1 = C(96, 186, 1180, sn, "upload.html", 25, lh=1.5, lang="js")
o.append(c1.html())
sp, last_ = lspots(c1, [('form.append("file"', 1, CLI), ("const why", 2, OR), ("} catch (error)", 3, RED)])
o += sp
o.append(note_box(1330, 210, 494, "보내는 " + b("주소와 필드 이름", CLI) + "은 21강과 같아요.", CLI, 1, 32))
o.append(note_box(1330, 410, 494, "응답이 400이어도 " + m("fetch", OR) + "는 오류를 내지 않아서 직접 확인해요.", OR, 2, 32))
o.append(note_box(1330, 620, 494, "연결이 끊겨도 " + m("catch", RED) + "가 실행돼요. 다시 버튼을 누르면 " + b("이 사진만", RED) + " 보내요.", RED, 3, 32))
d.save("retry", o, "사진 한 장을 보내는 함수예요. FormData에 파일을 넣으면 브라우저가 21강에서 본 multipart 형식으로 만들어요. 파일 사이를 나누는 구분선은 브라우저가 정하니 Content-Type 헤더는 직접 적지 않아요. fetch는 응답이 400이나 500이어도 오류를 내지 않아요. 그래서 res.ok를 확인하고 throw로 오류를 내요. 서버가 보낸 detail을 화면에 그대로 보여 주면 관리자가 무엇을 고쳐야 하는지 알 수 있어요. 점 세 개 자리에는 다시 버튼을 만드는 코드가 있어요. 서버가 사진을 저장했는데 응답을 받기 전에 연결이 끊긴 경우, 다시 보내면 같은 사진이 두 번 저장될 수 있어요. 상품 사진은 하나를 지우면 되지만 주문이라면 10강의 멱등 키가 필요해요.")

# ================================================================ part 4
o = d.page("handoff", P4, "서버는 바로 응답하고, 크기 줄이기는 작업자가 해요")
for k, (x, n, c_) in enumerate(((330, "브라우저", CLI), (930, "쇼핑몰 서버", SRV), (1530, "작업자", PUR))):
    o.append(lane(x, 200, 300, n, c_)); o.append(vline(x, 278, 860))
o += [step_on(330, 916, 370, "사진 한 장", CLI, 1, 28), step_on(930, 344, 460, "202 “줄이는 중”", SRV, 2, 28), step_on(930, 1516, 550, "대기 큐에 작업 넣기", OR, 2, 28)]
o.append(f'<div{rise(3)} style="position:absolute;left:1380px;top:590px;width:300px;height:110px;border-radius:12px;background:{PUR};display:flex;align-items:center;justify-content:center">' + p("font-size:30px;font-weight:700;color:#FFFFFF", "크기 줄이기 0.3초") + "</div>")
o += [step_on(330, 916, 760, "상태 조회 (1초마다)", CLI, 4, 28), step_on(930, 344, 840, "“완료”와 사진", SRV, 4, 28)]
o.append(caption(910, "202는 요청을 접수했고 아직 처리가 끝나지 않았다는 뜻이에요", 5, size=38))
d.save("handoff", o, "18강에서 영수증 메일을 작업 큐에 넣고 작업자가 보내게 했어요. 사진 크기 줄이기도 같은 방법으로 옮겨요. 쇼핑몰 서버는 원본을 저장하고 테이블에 한 행을 추가한 뒤 바로 202로 응답하고, 대기 큐에 작업을 넣어요. 작업자가 작업을 꺼내 크기를 줄이고, 끝나면 테이블의 상태를 완료로 바꿔요. 화면은 1초마다 목록을 요청해서 완료된 사진을 보여 줘요. 서버는 사진의 압축을 풀지 않으니 메모리도 덜 써요. Redis는 데이터를 메모리에 저장하기 때문에 큐에는 사진 파일 대신 번호만 넣어요.", part=("p4", N4))

o = d.page("status", P4, "photos 테이블에 status 열 추가하기")
c1 = C(96, 196, 1728, CODE["s216/photos_status.sql"].strip(), "photos_status.sql", 30, lh=2.0)
o.append(c1.html())
o += [c1.box(1, 0, "ADD COLUMN", DB), c1.box(2, 0, "DEFAULT '완료'", SRV)]
yy = c1.top + c1.h + 60
for k, (n, c_, s_) in enumerate((("줄이는 중", OR, "원본은 inbox 폴더에 있어요"), ("완료", SRV, "줄인 사진이 files 폴더에 있어요"), ("실패", RED, "사진 파일을 읽지 못했어요"))):
    x = 96 + (k * 640 if k < 2 else 640)
    y = yy if k < 2 else yy + 330
    o.append(nbox(x, y, 440, 170, n, c_, s_, 3, fs=42, mono=False))
o.append(arrow(556, yy + 85, 720, yy + 85, SRV, 3, 6, 20)); o.append(arrow(556, yy + 130, 720, yy + 400, RED, 3, 6, 20))
o.append(note_box(1240, yy - 6, 584, "이미 저장된 사진에는 기본값 " + b("완료", SRV) + "가 들어가요. 테이블을 새로 만들지 않아도 돼요.", SRV, 2, 33))
o.append(note_box(1240, yy + 330, 584, "14강에서 배운 " + b("테이블 변경", DB) + "이에요. 있던 행은 그대로 두고 열만 추가해요.", DB, 1, 33))
d.save("status", o, "사진이 어느 단계에 있는지 테이블에 저장해요. ALTER TABLE ADD COLUMN은 이미 있는 테이블에 열을 추가해요. 14강에서는 Alembic이 이 SQL을 만들어 줬고, 여기서는 직접 적어요. NOT NULL이라서 이미 있는 행에도 값이 필요한데, DEFAULT를 적으면 PostgreSQL이 그 값으로 채워요. 21강에서 올린 사진은 이미 줄여서 저장했으니 기본값을 완료로 정했어요. Redis에도 작업의 상태가 있지만 하루가 지나면 지워져요. 그래서 화면에 보여 줄 상태는 데이터베이스에 저장해요. 테스트가 쓰는 shop_test에도 같은 SQL을 실행해요.")

o = d.page("accept", P4, "서버는 파일 앞부분만 확인하고 원본을 저장해요")
c1 = C(96, 186, 1180, part_of(END, "    check_photo(file.file)", "@router.get"), "photos.py", 25, lh=1.6)
o.append(c1.html())
sp, last_ = lspots(c1, [("check_photo", 1, OR), ("'줄이는 중'", 1, DB), ("with open(INBOX", 2, CLI), ("tasks.add_task", 1, PUR)])
o += sp
o.append(note_box(1330, 200, 494, "종류와 화소 수는 " + b("앞부분", OR) + "만 읽어도 알 수 있어요", OR, 1, 30))
o.append(note_box(1330, 330, 494, "상태를 " + b("줄이는 중", DB) + "으로 저장해요", DB, 2, 30))
o.append(note_box(1330, 430, 494, b("원본", CLI) + "을 inbox 폴더에 그대로 저장해요", CLI, 3, 30))
o.append(note_box(1330, 560, 494, "커밋한 다음 큐에 넣어요. 먼저 넣으면 작업자가 " + b("아직 없는 행", RED) + "을 조회해요", PUR, 4, 30))
t1 = T(96, max(c1.top + c1.h, 660) + 28, 1728, [("cmd", cut(SC["accept"][0]["cmd"])), ("ok", next(l for l in out("accept").split("\n") if " 202 " in l)), ("out", out("accept").split("\n")[-1])], 27, "작업자를 실행하기 전에 한 장 보내기", fade(last_))
o.append(t1.html())
d.save("accept", o, "upload_photo 함수의 안쪽이에요. check_photo는 21강의 make_small에서 확인하는 부분만 남긴 함수예요. 파일 앞부분에 적힌 정보로 종류와 화소 수를 확인해요. 한 장에 0.3초쯤 걸리던 크기 줄이기는 여기서 하지 않아요. 원본은 inbox 폴더에 따로 저장하고, 이 폴더의 파일은 외부에 공개하지 않아요. add_task는 18강처럼 응답을 보낸 뒤에 작업을 큐에 넣어요. 그때는 행이 커밋돼 있어서 작업자가 바로 조회할 수 있어요. 커밋한 다음 큐에 넣기 전에 서버가 꺼지면 줄이는 중에서 바뀌지 않는 사진이 남아요. 이런 사진을 찾아 큐에 다시 넣는 코드는 실습의 변형 과제에서 만들어요. curl 명령의 점 세 개 자리에는 관리자 토큰을 넣는 헤더가 있어요.")

o = d.page("shrink", P4, "작업자가 크기를 줄이고 상태를 바꿔요")
c1 = C(96, 186, 1180, CODE["s216/shrink.py"].strip("\n").split("import connect\n\n\n")[1], "shrink.py", 23, lh=1.55)
o.append(c1.html())
sp, last_ = lspots(c1, [("if row is None", 2, SUB), ("    try:", 7, RED), ("    else:", 4, SRV), ("    with connect() as conn:\n" if False else "conn.execute(\"UPDATE", 1, DB), ("source.unlink", 1, OR)])
o += sp
o.append(note_box(1330, 200, 494, "행이나 원본이 없으면 끝내요. 이유는 24쪽에 있어요", SUB, 1, 29))
o.append(note_box(1330, 330, 494, b("파일을 끝까지", RED) + " 읽어요. 잘린 사진은 여기서 오류가 나요", RED, 2, 29))
o.append(note_box(1330, 460, 494, "21강의 줄이고 저장하는 코드예요", SRV, 3, 29))
o.append(note_box(1330, 590, 494, "테이블의 상태를 바꿔요", DB, 4, 29))
o.append(note_box(1330, 680, 494, "원본은 마지막에 지워요", OR, 5, 29))
c2 = C(1330, 790, 494, 'if job["kind"] == "photo":\n    return shrink(int(job["target"]))', "worker.py의 run 함수에 두 줄", 22, attrs=fade(last_), lang="py")
o.append(c2.html())
d.save("shrink", o, "작업자가 호출하는 함수예요. 사진 번호로 테이블에서 파일 이름을 조회하고, inbox의 원본을 열어서 크기를 줄여요. try 안에는 사진을 읽는 코드만 넣었어요. 저장하는 코드까지 넣으면 디스크가 가득 차서 난 오류도 실패로 처리돼서, 정상인 사진인데도 읽지 못한 사진으로 표시돼요. 저장하다가 난 오류는 worker.py가 받아서 Redis에 있는 작업의 상태를 실패로 바꾸고, 원본은 inbox에 그대로 남아요. 줄인 사진을 저장하고 상태를 바꾼 뒤 마지막에 원본을 지워요. 중간에 작업자가 꺼져도 원본이 남아 있어서 다시 처리할 수 있어요. 데이터베이스 연결은 조회할 때와 상태를 바꿀 때만 짧게 써요. 18강의 worker.py에는 import 한 줄과 오른쪽 아래의 두 줄을 추가해요.")

o = d.page("workline", P4, "작업자를 실행하면 상태가 “완료”로 바뀌어요")
wl = [l for l in out("worker1").split("\n") if l.strip()]
t1 = T(96, 196, 850, [("cmd", "uv run worker.py")] + [("ok" if "완료" in l else "out", l) for l in wl], 27, "작업자 터미널", lh=1.7)
t2 = T(970, 196, 854, [("cmd", "curl localhost:8000/products/1/photos"), ("err", out("accept", 1)), ("dim", "(작업자를 실행한 뒤)"), ("cmd", "curl localhost:8000/products/1/photos"), ("ok", out("ready", 0))], 25, "다른 터미널", lh=1.7)
o += [t1.html(), t2.html(), t2.box(1, 1, '"status":"줄이는 중"', OR), t2.box(2, 4, '"status":"완료"', SRV)]
yy = max(t1.top + t1.h, t2.top + t2.h) + 40
nm = re.findall(r"\w{32}\.webp", out("accept", 2))[0]
t3 = T(96, yy, 1728, rows("mixed"), 27, "사진 열 장, 텍스트 파일, 뒷부분이 잘린 사진", fade(3))
o.append(t3.html())
o.append(t3.box(4, t3.find("note.png") if False else [i for i, r in enumerate(t3.rows) if r[1].startswith("note.png")][0], "note.png  400", RED))
yy = t3.top + t3.h + 36
o.append(note_box(96, yy, 830, "텍스트 파일은 서버가 앞부분만 보고 " + b("바로 400", RED) + "으로 거절했어요.", RED, 4, 33))
o.append(note_box(990, yy, 834, "잘린 사진은 끝까지 읽어야 알 수 있어서, 접수한 뒤에 " + b("실패", OR) + "로 바뀌었어요.", OR, 5, 33))
d.save("workline", o, "작업자를 실행하기 전에 보낸 사진은 대기 큐에 있고 상태는 줄이는 중이에요. 작업자를 실행하면 바로 꺼내서 처리하고, 다시 조회하면 완료로 나와요. 아래는 사진 열 장에 문제가 있는 파일 두 개를 섞어 보낸 결과예요. 텍스트 파일은 서버가 확인하자마자 거절했어요. cut.jpg는 앞부분이 정상이라 서버의 확인을 통과했고, 작업자가 끝까지 읽다가 오류가 나서 실패로 바뀌었어요. 접수한 뒤에 실패하는 사진이 있으니 화면은 202를 받은 뒤에도 상태를 계속 조회해야 해요. 열두 개 가운데 열한 개를 접수했고, 볼 수 있는 사진은 열 장이에요.")

# ================================================================ part 5
o = d.page("workers", P5, f"작업자를 네 개로 늘리면 {rd[1]:.1f}초가 {rd[4]:.1f}초로 줄어요")
o.append(say(96, 196, "사진 스무 장의 크기를 모두 줄이기까지 걸린 시간", INK, 34))
for k, n in enumerate((1, 2, 4)):
    o.append(bar(330, 270 + k * 116, 1240 * rd[n] / rd[1], 88, {1: RED, 2: OR, 4: SRV}[n], 1 + (k > 0), label_=f"작업자 {n}개", value=f"{rd[n]:.1f}초", fs=34))
t1 = T(96, 640, 1060, [("cmd", "uv run worker.py a"), ("cmd", "uv run worker.py b"), ("cmd", "uv run worker.py c"), ("cmd", "uv run worker.py d")], 29, "터미널마다 하나씩", fade(2))
o.append(t1.html())
o.append(note_box(1220, 650, 604, "작업자가 몇 개든 관리자는 " + b("1초 안", SRV) + "에 응답을 받았어요.", SRV, 3, 33))
o.append(note_box(1220, 800, 604, "네 배로 빨라지지는 않아요. 서버와 데이터베이스도 " + b("같은 코어", RED) + "를 써요.", RED, 3, 33))
d.save("workers", o, f"작업자는 서버와 따로 실행하는 프로그램이라서, 늘리려면 터미널을 더 열고 worker.py를 또 실행해요. 이름을 a, b, c, d로 다르게 붙이는 이유는 다음 두 쪽에서 설명해요. 스무 장을 모두 처리하는 데 하나일 때 {rd[1]:.1f}초, 두 개일 때 {rd[2]:.1f}초, 네 개일 때 {rd[4]:.1f}초가 걸렸어요. 관리자가 응답을 기다린 시간은 {wt[1]:.1f}초에서 {wt[4]:.1f}초 사이예요. 작업자가 네 개일 때는 서버와 코어를 나눠 써서 응답이 조금 늦어졌어요. 코어 네 개를 쇼핑몰 서버, PostgreSQL, Redis, 작업자 네 개가 함께 써서 네 배로 빨라지지는 않아요. 작업자를 코어 수보다 많이 실행하면 시간은 더 줄지 않고 메모리만 더 써요." + TIMEN, part=("p5", N5))

o = d.page("shared", P5, "18강의 작업자를 두 개 실행하면 같은 사진을 두 번 처리해요")
A_, B_ = [l for l in out("shared_a").split("\n") if l.strip()], [l for l in out("shared_b").split("\n") if l.strip()]
tw_ = FACTS["twice"]
ia = next((i for i, l in enumerate(A_) if tw_ and l.startswith(tw_[0] + "번 작업")), len(A_) - 3)
t1 = T(96, 196, 850, [("cmd", "uv run worker.py")] + [("out", A_[0]), ("dim", "…")] + [("err" if tw_ and l.startswith(tw_[0] + "번 작업") else "out", l) for l in A_[max(1, ia - 1):ia + 2]], 28, "먼저 실행한 작업자", lh=1.95)
t2 = T(970, 196, 854, [("cmd", "uv run worker.py")] + [("err" if l.startswith("하다 만") or (tw_ and l.startswith(tw_[0] + "번 작업")) else "out", l) for l in B_[:5]], 28, "2초 뒤에 실행한 작업자", fade(1), lh=1.95)
o += [t1.html(), t2.html(), t2.box(2, next(i for i, r in enumerate(t2.rows) if r[1].startswith("하다 만")), "하다 만 작업을 대기 큐에 다시 넣었어요", RED)]
yy = max(t1.top + t1.h, t2.top + t2.h) + 50
o.append(nbox(96, yy, 420, 130, "처리 중 목록", RED, "jobs:working 하나", 3, fs=31, mono=False))
o.append(arrow(530, yy + 55, 690, yy + 55, RED, 3, 5, 18))
o.append(note_box(720, yy - 4, 1104, "두 작업자가 " + b("처리 중 목록 하나", RED) + "를 함께 써요. 나중에 실행한 작업자는 목록에 있는 번호를 중단된 작업으로 보고 대기 큐로 되돌려요.", RED, 3, 34))
o.append(caption(yy + 210, "먼저 실행한 작업자는 그 사진을 처리하고 있었어요", 4, size=39))
d.save("shared", o, f"18강의 worker.py는 시작할 때 bring_back으로 처리 중 목록의 번호를 대기 큐로 되돌려요. 작업자가 강제 종료됐을 때 중단된 작업을 다시 처리하려고 만든 함수예요. 작업자를 하나 더 실행하면 이 함수가 먼저 실행한 작업자가 처리하고 있는 작업까지 되돌려요. 그래서 이번 측정에서는 {', '.join(tw_) or '한'}번 작업을 두 작업자가 한 번씩 처리했어요. 사진이라면 같은 계산을 한 번 더 할 뿐이지만, 멱등 키가 없는 메일이었다면 고객에게 두 통이 나가요. 작업자가 하나일 때는 드러나지 않던 문제라서, 작업자를 늘릴 때 꼭 확인해야 해요. 터미널에 나온 “하다 만 작업을 대기 큐에 다시 넣었어요”는 18강의 코드에 적은 문구예요.")

o = d.page("own", P5, "작업자마다 처리 중 목록을 따로 두기")
c1 = C(96, 190, 1180, 'mine = f"{jobs.WORKING}:{sys.argv[1]}" if len(sys.argv) > 1 else jobs.WORKING\nbring_back(mine)', "worker.py 맨 아래", 70 / 3, lh=1.8)
o.append(c1.html())
c2 = C(96, c1.top + c1.h + 24, 1180, 'def work_once(mine=jobs.WORKING):\n    job_id = jobs.store.blmove(jobs.WAITING, mine, 1, "RIGHT", "LEFT")', "worker.py", 25, lh=1.8)
o.append(c2.html())
o += [c1.box(1, 0, 'f"{jobs.WORKING}:{sys.argv[1]}"', SRV), c1.box(2, 1, "bring_back(mine)", OR), c2.box(3, 1, "mine", SRV)]
o.append(note_box(1330, 200, 494, "이름이 a면 " + m("jobs:working:a", SRV) + "를 처리 중 목록으로 써요.", SRV, 1, 31))
o.append(note_box(1330, 370, 494, b("자기 목록", OR) + "에 남은 번호만 되돌려요.", OR, 2, 31))
yy = c2.top + c2.h + 50
o.append(nbox(96, yy + 60, 380, 110, "대기 큐", CLI, "모든 작업자가 함께 써요", 4, fs=31, mono=False))
for k, n in enumerate("ab"):
    o.append(arrow(490, yy + 115, 640, yy + 50 + k * 140, PUR, 4, 5, 18))
    o.append(nbox(660, yy + k * 140, 420, 110, f"작업자 {n}", PUR, f"jobs:working:{n}", 4, fs=31, mono=False))
o.append(note_box(1140, yy + 30, 684, f"작업자 두 개를 실행하고 다시 스무 장을 보냈더니 정확히 " + b(f"{FACTS['own'][0]}번", SRV) + " 처리했어요. 두 번 처리한 사진은 없어요.", SRV, 4, 34))
o.append(caption(yy + 330, "꺼진 작업자를 " + b("같은 이름", OR) + "으로 다시 실행해야 남은 작업을 되돌려요", 5, size=37))
d.save("own", o, "대기 큐는 함께 쓰고 처리 중 목록만 나눠요. sys.argv에는 명령 뒤에 적은 값이 들어 있어요. uv run worker.py a로 실행하면 이름이 a가 되고, 이름을 적지 않으면 18강과 똑같이 동작해요. BLMOVE는 대기 큐에서 번호를 꺼내 처리 중 목록에 넣는 일을 한 번에 해요. 그래서 두 작업자가 동시에 꺼내도 같은 번호를 가져가지 않아요. 작업자를 시작할 때는 자기 이름의 목록에 남은 번호만 대기 큐로 되돌려요. 두 작업자에게 같은 이름을 붙이면 같은 사진을 두 번 처리하는 문제가 다시 생겨요. Docker로 작업자를 여러 개 실행할 때는 컨테이너 이름처럼 서로 다른 값을 넘기면 돼요.", )

o = d.page("twice", P5, "같은 작업을 두 번 실행해도 결과가 같게 만들기")
c1 = C(96, 196, 1728, 'if row is None or not (photos.INBOX / row["name"]).exists():\n    return f"{photo_id}번 사진은 할 일이 없어요"', "shrink.py", 30, lh=1.8)
o.append(c1.html())
o.append(c1.box(1, 0, "not (photos.INBOX / row[\"name\"]).exists()", SRV))
yy = c1.top + c1.h + 60
o.append(table(96, yy, 1728, [("다시 실행되거나 할 일이 없어진 경우", 680), ("확인하지 않으면", 500), ("확인하면", 548)],
               [["크기를 줄인 뒤 처리 중 목록에서 지우기 직전에 꺼짐", "원본이 없어서 “실패”로 바뀌어요", "“할 일이 없어요”로 끝나요"], ["큐에서 기다리는 동안 상품과 사진을 지움", "행이 없어서 오류가 나요", "“할 일이 없어요”로 끝나요"]], 32, 124, attrs=STAGGER(2, 110), colors={(0, 1): RED, (1, 1): RED, (0, 2): SRV, (1, 2): SRV}))
o.append(note_box(96, yy + 390, 1728, "10강의 " + b("멱등 키", OR) + "처럼, 작업이 두 번 실행될 수 있다고 보고 " + b("결과가 같아지게", SRV) + " 만들어요.", SRV, 3, 36))
d.save("twice", o, "목록을 나눠도 같은 작업이 두 번 실행될 때가 있어요. 작업자가 크기를 줄이고 원본까지 지운 다음, 처리 중 목록에서 번호를 지우기 직전에 꺼지면 다시 실행할 때 그 번호를 또 처리해요. 원본이 있는지 확인하지 않으면 파일을 열지 못해서, 이미 완료된 사진의 상태가 실패로 바뀌어요. 그래서 원본이 없으면 끝난 작업으로 보고 바로 끝내요. 확인한 직후에 다른 작업자가 원본을 지울 수도 있어서, 파일을 여는 코드에도 FileNotFoundError를 따로 처리했어요. 작업 큐는 대부분 작업을 한 번 이상 실행한다고만 보장하니, 다른 일을 작업자에게 맡길 때도 두 번 실행되는 경우를 처리해야 해요. 같은 사진을 큐에 두 번 넣는 테스트는 29쪽에 있어요.")

# ================================================================ part 6
o = d.page("sum", P6, "보내는 방법에 따라 달라진 시간과 메모리")
o.append(table(96, 196, 1728, [("사진 20장을 보내는 방법", 660), ("관리자가 기다린 시간", 380), ("서버 메모리", 300), ("파일 하나가 잘못되면", 388)],
               [["한 요청에 묶어 차례로 처리", f"{all_s:.1f}초", f"{med(W['all20']['memory'])}MB", "코드로 따로 처리"], ["한 장씩, 동시에 4장", f"{t_[4]:.1f}초", f"{mem[4]}MB", "그 한 장만 실패"], ["한 장씩, 동시에 20장", f"{t_[20]:.1f}초", f"{mem[20]:,}MB", "그 한 장만 실패"], ["동시에 4장 + 작업자가 크기 줄이기", f"{wt[1]:.1f}~{wt[4]:.1f}초", f"{qmem}MB", "그 한 장만 실패"]], 34, 122, attrs=STAGGER(1, 120),
               colors={(0, 1): RED, (1, 1): OR, (2, 1): OR, (3, 1): SRV, (2, 2): RED, (3, 2): SRV, (0, 3): RED, (3, 3): SRV}))
o.append(note_box(96, 830, 1728, "작업자를 쓰면 줄인 사진은 " + b(f"{rd[4]:.1f}~{rd[1]:.1f}초 뒤", OR) + "에 볼 수 있어요. 따로 실행할 프로그램이 생기고, 화면은 상태를 계속 조회해야 해요.", OR, 2, 35))
o.append(caption(960, "하루에 사진 한두 장을 올리는 쇼핑몰이라면 21강의 코드로 충분해요", 3, size=37))
d.save("sum", o, f"네 가지 방법으로 스무 장을 보내면서 잰 값이에요. 관리자가 기다린 시간은 {all_s:.1f}초에서 1초 안으로 줄었고 서버가 쓰는 메모리도 줄었어요. 작업자가 쓰는 메모리는 재지 않아서 표에 없어요. 대신 관리할 것이 늘었어요. 작업자와 Redis를 계속 실행해 둬야 하고, 화면은 상태를 조회해야 하고, 같은 작업이 두 번 실행되는 경우도 처리해야 해요. 사진을 가끔 한 장씩 올리는 쇼핑몰이라면 21강의 코드를 쓰는 편이 간단해요. 여러 장을 자주 올리거나 한 장을 처리하는 데 몇 초씩 걸리면 작업자를 써요." + TIMEN, part=("p6", N6))

o = d.page("docs", P6, "RAG 문서를 올릴 때도 구조는 같아요")
o.append(table(96, 196, 1728, [("하는 일", 420), ("상품 사진", 600), ("RAG 문서 (나중에 배워요)", 708)],
               [["서버가 바로 하는 확인", "종류, 화소 수", "종류, 쪽 수, 크기"], ["작업자가 하는 일", "크기 줄이기, 0.3초", "텍스트를 뽑아 나누고 벡터로 바꾸기, 몇십 초"], ["상태", "줄이는 중, 완료, 실패", "읽는 중, 검색 가능, 실패"], ["작업자 수", "코어 수만큼", "GPU나 모델 서버가 동시에 받는 수만큼"], ["두 번 실행되면", "원본이 없으면 끝내기", "같은 문서의 조각을 지우고 다시 넣기"]], 32, 116, attrs=STAGGER(1, 110), colors={(1, 2): RED}))
o.append(caption(910, "접수하고 큐에 넣고 상태를 보여 주는 코드는 그대로 두고, 작업자가 호출하는 함수만 바꿔요", 2, size=35))
d.save("docs", o, "RAG는 질문과 관련된 문서를 찾아서 모델이 답할 때 근거로 쓰게 하는 방법이고, RAG 과목에서 배워요. RAG 서비스에서는 사용자가 PDF 여러 개를 한꺼번에 올려요. 텍스트를 뽑아 조각으로 나누고 벡터, 곧 숫자 묶음으로 바꾸는 데는 사진 크기를 줄일 때보다 훨씬 오래 걸려요. 요청 안에서 처리하면 응답이 오기 전에 브라우저가 연결을 끊을 수 있어서 작업 큐를 써요. 작업자 수를 정하는 기준은 사진과 달라요. 벡터로 바꾸는 계산은 GPU나 모델 서버가 하므로, 그쪽에서 동시에 받는 수에 맞춰요. 문서 처리 시간은 어림한 값이고 이 강의에서 재지 않았어요.")

o = d.page("direct", P6, "파일이 아주 많으면 브라우저가 저장소로 바로 올려요")
for k, (x, n, c_) in enumerate(((330, "브라우저", CLI), (930, "쇼핑몰 서버", SRV), (1530, "S3 같은 저장소", OR))):
    o.append(lane(x, 200, 340, n, c_)); o.append(vline(x, 278, 790))
o += [step_on(330, 916, 360, "올릴 주소 요청", CLI, 1, 28), step_on(930, 344, 450, "5분 동안 쓸 수 있는 주소", SRV, 1, 28), step_on(330, 1516, 560, "사진은 저장소로 바로", OR, 2, 30), step_on(330, 916, 660, "올렸다고 알림", CLI, 3, 28), step_on(930, 1516, 750, "파일이 있는지, 사진인지 확인", SRV, 3, 28)]
o.append(note_box(96, 830, 830, "2.2MB 파일이 서버를 거치지 않아요. 서버가 여러 대여도 " + b("사진은 한 저장소", SRV) + "에 모여요.", SRV, 4, 33))
o.append(note_box(990, 830, 834, "서버가 받은 적 없는 파일이라 " + b("올린 뒤에", RED) + " 확인해요. 최대 크기와 기한은 주소를 만들 때 정해요.", RED, 4, 33))
d.save("direct", o, "사진이나 영상이 아주 많으면 파일을 서버로 받지 않고 브라우저가 저장소로 바로 올리게 해요. 서버는 정해진 시간 동안만 쓸 수 있는 주소를 만들어 보내고, 이런 주소를 미리 서명한 URL이라고 해요. 브라우저는 그 주소로 파일을 보내고, 끝나면 서버에 알려요. 서버는 파일이 저장소에 있는지, 사진이 맞는지 확인한 뒤 크기 줄이기를 작업 큐에 넣어요. 이 강의에서는 순서만 보고 코드는 만들지 않아요. S3를 만들고 명령으로 파일을 올리는 방법은 AWS와 GCP 7강에 있어요. 기한이 지난 주소나 너무 큰 파일은 저장소가 거절하는데, 실제 S3에서 확인하지는 못했어요.")

o = d.page("caps", P6, "동시에 처리하는 수와 크기를 정해 둔 곳")
CP = [("브라우저", "한 화면에서 동시에 보내는 사진", "TOGETHER = 4", "화면이 열 개면 40장이 돼요", CLI), ("nginx, FastAPI", "요청 하나의 크기", "10MB", "한 장씩 보내서 늘리지 않아도 돼요", SRV), ("쇼핑몰 서버", "데이터베이스를 쓰는 요청", "Semaphore(10)", "19강에서 정했어요", SRV), ("작업자", "동시에 줄이는 사진", "실행한 작업자 수", "코어 수까지만 늘려요", PUR), ("대기 큐", "기다리는 작업", "제한 없음", "계속 늘면 작업자를 늘리거나 알림을 받아요", RED)]
o.append(table(96, 196, 1728, [("위치", 280), ("제한하는 것", 480), ("상한", 340), ("참고", 628)], [[e(a_), e(b_), m(c_), e(x_)] for a_, b_, c_, x_, _ in CP], 31, 118, attrs=STAGGER(1, 110), colors={(k, 0): q[4] for k, q in enumerate(CP)}))
o.append(caption(930, "상한이 하나도 없으면 요청이 몰렸을 때 자원이 먼저 부족해진 곳부터 멈춰요", 2, size=38))
d.save("caps", o, "지금까지 정한 상한을 위치별로 정리했어요. 브라우저의 4는 화면 하나에만 적용되는 값이라, 여러 사람이 함께 올리면 그만큼 늘어나요. 그래서 서버에도 상한이 따로 있어야 하고, 이 상한은 19강에서 Semaphore로 정했어요. 작업자는 하나가 한 번에 사진 한 장만 처리하니, 큐에 작업이 아무리 많아도 메모리를 더 쓰지 않아요. 대신 큐에 쌓이는 작업 수에는 제한이 없어요. 기다리는 작업 수는 redis-cli LLEN jobs:waiting으로 확인해요. 실제 서비스에서는 이 수를 계속 확인하고, 줄지 않고 늘기만 하면 작업자를 추가해요.")

o = d.page("tests", P6, "테스트에서 작업자의 함수를 직접 호출하기")
TS = CODE["s216/test_photos.py"]
c1 = C(96, 190, 1130, part_of(TS, "def test_cut_photo") + "\n\n\n" + part_of(TS, "def test_same_job") + "\n\n\n" + part_of(TS, "def test_worker_brings"), "test_photos.py", 23, lh=1.5)
o.append(c1.html())
o += [c1.under(1, c1.find("worker.work_once()"), "worker.work_once()", PUR), c1.under(2, c1.find('worker.jobs.add_job'), 'add_job("photo", photo["id"])', OR), c1.under(3, c1.find('bring_back("jobs:working:b")'), 'bring_back("jobs:working:b")', RED)]
o.append(note_box(1280, 200, 544, m("work_once()", PUR) + "를 호출하면 작업을 하나 처리해요. 작업자는 실행하지 않아도 돼요", PUR, 1, 30))
o.append(note_box(1280, 370, 544, "같은 사진을 큐에 " + b("두 번", OR) + " 넣어도 상태는 완료예요", OR, 2, 30))
o.append(note_box(1280, 500, 544, "b를 시작해도 " + b("a의 작업", RED) + "은 되돌리지 않아요", RED, 3, 30))
t1 = T(1270, 620, 554, [("cmd", "uv run pytest"), ("ok", re.search(r"\d+ passed in [\d.]+s", out("tests_all"))[0])], 28, "전체 테스트", fade(4))
o.append(t1.html())
d.save("tests", o, "18강처럼 테스트에서 worker.py의 work_once를 직접 호출해요. 한 번 호출할 때마다 작업을 하나 처리하니까, 처리하기 전의 상태와 처리한 뒤의 상태를 나눠서 확인할 수 있어요. 첫 번째 테스트는 뒷부분이 잘린 사진만 실패가 되고 함께 보낸 정상 사진은 완료가 되는지 확인해요. 같은 사진을 두 번 처리하는 테스트와, 다른 작업자의 목록을 되돌리지 않는지 확인하는 테스트도 있어요. upload.html 화면은 여기서 확인하지 않고, 브라우저를 움직이는 테스트는 25강에서 만들어요.")

d.trouble([("사진이 계속 “줄이는 중”이에요", "작업자를 실행하지 않았어요", "uv run worker.py a 실행"), ("작업자를 실행해도 그대로예요", "다른 폴더에서 실행했거나, 꺼진 작업자의 목록에 번호가 남았어요", "shop-api 폴더에서 같은 이름으로 실행"), ('column "status" does not exist', "photos_status.sql을 실행하지 않았어요", "shop_demo와 shop_test에 모두 실행"), ("같은 작업이 두 번 나와요", "두 작업자의 이름이 같아요", "a, b처럼 다른 이름으로 실행"),
           ("스무 장을 보내면 413이 나와요", "한 요청에 묶어 보냈어요", "한 장씩 보내기"), ("KeyError: 'BOSS'", "토큰을 환경 변수로 넣지 않았어요", "export BOSS=복사한_토큰"), ("upload.html을 고쳐도 화면이 그대로예요", "브라우저가 캐시에 저장한 파일을 보여 줘요", "새로 고침")],
          "사진 상태가 바뀌지 않으면 작업자가 실행되고 있는지부터 확인해요. 작업자는 서버와 같은 폴더에서 실행해야 해요. inbox와 files를 현재 폴더에서 찾기 때문에, 다른 폴더에서 실행하면 원본을 찾지 못하고 할 일이 없다고 나와요. 작업자가 처리하던 도중에 꺼졌다면 같은 이름으로 다시 실행해야 남은 작업을 되돌려요. 토큰은 30분 동안만 쓸 수 있으니 401이 나오면 다시 로그인해요.")
d.recap([("여러 장을 보낼 때", "한 장씩, 동시에 네 장", "Array.from({ length: 4 }, sendNext)", CLI),
         ("계산이 오래 걸릴 때", "작업 큐와 작업자", "tasks.add_task(add_job, \"photo\", id)", PUR),
         ("진행 상태를 보여 줄 때", "status 열", "'줄이는 중' → '완료' 또는 '실패'", DB),
         ("작업자를 늘릴 때", "작업자마다 처리 중 목록", "jobs:working:a, jobs:working:b", OR),
         ("두 번 실행될 수 있을 때", "원본이 있는지 확인", "없으면 끝난 작업", SRV)],
        "23강에서는 GitHub Actions가 병합하기 전에 테스트를 실행하고, 통과한 코드만 Docker 이미지로 만들게 해요.",
        "더 해 볼 과제는 처리가 멈춘 사진 찾기예요. 서버가 테이블에 행을 저장한 다음 큐에 넣기 전에 꺼지면, 그 사진의 상태는 줄이는 중에서 바뀌지 않아요. 10분이 지나도 줄이는 중인 사진을 찾아 큐에 다시 넣는 requeue.py를 만들어 보세요. photos 테이블에는 시각을 저장하는 열이 없으니 inbox에 있는 파일의 수정 시각을 확인해요. 시각을 비교하는 코드는 sweep.py에 있어요. 두 번 처리해도 결과가 같으니, 아직 큐에서 기다리는 사진이 조금 섞여도 괜찮아요. 완성한 코드는 커밋해요.")
d.cheatsheet("여러 장 나눠 처리하기", ("화면과 서버", CLI, [("<input type=\"file\" multiple>", "파일을 여러 개 고르기"), ("waiting.shift()", "배열의 맨 앞에서 꺼내기"), ("await Promise.all([…])", "모두 끝날 때까지 기다리기"), ("list[UploadFile]", "한 요청에 담긴 여러 파일 받기"), ("status_code=202", "접수했고 처리는 끝나지 않았다고 응답하기"), ("ADD COLUMN … DEFAULT", "있던 행에 기본값을 채우며 열 추가하기")]),
             ("작업자", PUR, [("uv run worker.py a", "a라는 이름으로 실행하기"), ("BLMOVE 큐1 큐2 …", "큐1에서 꺼내 큐2에 넣기"), ("bring_back(mine)", "자기 목록에 남은 번호 되돌리기"), ("LLEN jobs:waiting", "기다리는 작업 수 확인하기"), ("ThreadPoolExecutor(4)", "스레드 네 개로 나누기"), ("worker.work_once()", "테스트에서 작업 하나 처리하기")]),
             "왼쪽은 사진을 보내고 받는 코드, 오른쪽은 크기를 줄이는 작업자의 코드예요. BLMOVE는 redis-cli에서 직접 입력하지 않고 worker.py 안에서 써요. LLEN은 docker exec my-redis redis-cli 뒤에 붙여서 실행해요. 기다리는 작업 수가 줄지 않으면 작업자가 실행되고 있는지부터 확인해요.", kw=(450, 390))

ORDER = ["cover", "toc", "list", "toobig", "onebad", "each", "choose", "wait", "three", "threads", "sendall", "lanes", "howmany", "page", "retry", "handoff", "status", "accept", "shrink", "workline",
         "workers", "shared", "own", "twice", "sum", "docs", "direct", "caps", "tests", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, N1, "list", "choose"), ("Clock", OR, N2, "wait", "threads"), ("PaperPlane", CLI, N3, "sendall", "retry"),
                 ("Archive", DB, N4, "handoff", "workline"), ("Users", PUR, N5, "workers", "twice"), ("Link", SRV, N6, "sum", "tests")],
         "사진 스무 장을 한꺼번에 올리는 기능을 여섯 파트로 나눠 만들어요. 1파트에서는 한 요청에 묶어 보내면서 생기는 문제를 확인하고, 2파트에서는 시간이 오래 걸리는 부분을 재요. 3파트에서 브라우저 코드를, 4파트와 5파트에서 서버와 작업자를 고쳐요. 6파트에서는 네 방법의 시간과 메모리를 비교하고, 같은 구조를 RAG 문서에 적용하면 무엇이 달라지는지 봐요. 마지막 세 쪽은 오류 해결 표와 요약이에요.")
