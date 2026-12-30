# Slides of FastAPI 5강, cover to part 3. Run through gen.py, which defines the helpers.
CURL2 = row("a", 0)["cmd"]   # curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}' localhost:8000/orders


def mini_json(obj, ind=0):
    """Pretty JSON where short lists and small objects stay on one line (easier to read on a slide)."""
    pad = "  " * ind
    one = json.dumps(obj, ensure_ascii=False, separators=(", ", ": "))
    if not isinstance(obj, (dict, list)) or len(one) <= 34 or (isinstance(obj, list) and all(not isinstance(v, (dict, list)) for v in obj)):
        return [one]
    if isinstance(obj, list):
        out = ["["]
        for k, v in enumerate(obj):
            sub = mini_json(v, ind + 1)
            sub[0] = "  " * (ind + 1) + sub[0].lstrip()
            if k < len(obj) - 1:
                sub[-1] += ","
            out += sub
        return out + [pad + "]"]
    out = ["{"]
    items = list(obj.items())
    for k, (key, v) in enumerate(items):
        sub = mini_json(v, ind + 1)
        sub[0] = "  " * (ind + 1) + json.dumps(key, ensure_ascii=False) + ": " + sub[0].lstrip()
        if k < len(items) - 1:
            sub[-1] += ","
        out += sub
    return out + [pad + "}"]


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 5강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">POST와 Pydantic으로<br>주문 받기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">본문으로 온 주문을 모델로 검사하고<br>통과한 주문만 저장해요</p>']
cov.append(p(f"position:absolute;left:1180px;top:210px;width:560px;padding:18px 0;border-radius:14px;background:#252C3A;border:3px solid #F29AC6;text-align:center;font-family:{MONO};font-size:30px;font-weight:700;color:#F29AC6",
             e('{"productId": 1, "qty": 2}'), rise(2)))
cov.append(arrow(1460, 306, 1460, 420, "#E0B48A", 3, 5, 20))
cov.append(nbox(1180, 430, 560, 200, "OrderIn", "#E0B48A", "productId: int · qty: 1~10", 3, fill="#252C3A", subc="#E8D2BC", fs=44))
cov.append(arrow(1460, 640, 1460, 760, "#7EE787", 4, 5, 20))
cov.append(p(f"position:absolute;left:1180px;top:772px;width:560px;padding:14px 0;border-radius:14px;background:#7EE787;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", "orders.append(new)", rise(4)))
W("cover", cov, "4강까지 만든 서버는 상품을 조회하는 요청만 받아요. 이번에는 같은 서버에 POST /orders를 추가해서 주문을 받고 저장해요. 주문은 2강에서 보낸 것처럼 요청 본문에 JSON으로 담겨 와요. 본문에 어떤 필드가 있어야 하는지는 Pydantic의 BaseModel을 상속한 클래스로 적어요. FastAPI는 그 클래스로 본문을 검사하고, 통과한 본문만 객체로 만들어 함수에 넘겨요. 틀린 본문에는 422로 응답해요. 사용한 버전은 FastAPI 0.168.3, Pydantic 2.14.4, Uvicorn 0.58.0, fastapi-cli 0.0.34, uv 0.14.0, Python 3.15.3이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why the body
# =====================================================================================================================
P1 = "1. 본문으로 받는 이유"

o = [sec("why")] + head(P1, "2강의 주문 요청을 우리 서버에 보내면 404예요")
tc = cterm(96, 196, 1728, "why", 0, 24, "터미널 · ~/shop-api 서버에 요청 보내기", tid="whyterm")
o.append(tc.html())
i_s = tc.find("404 Not Found")
o.append(tc.box(1, i_s, "404 Not Found", RED))
i_b = tc.find('{"detail"')
o.append(tc.mark(1, i_b, '{"detail":"Not Found"}', RED, 0, 0.3))
o.append(tag(tc.xs(i_b, '{"detail":"Not Found"}') + 30, tc.y(i_b), "주문을 받는 주소가 없어요", lt(RED), 1, 28))
o.append(shake(1, "whyterm"))
ts = sterm(96, tc.top + tc.h + 28, 1728, slog("why", 0), 22, "서버 터미널 · uv run fastapi dev", fade(2))
o.append(ts.html())
o.append(ts.box(2, 0, '"POST /orders HTTP/1.1" 404', RED))
yy = ts.top + ts.h + 44
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:28px;font-weight:700;color:{SUB}", "지금 받을 수 있는 요청", fade(3)))
x_ = 420
for k, t_ in enumerate(["GET /", "GET /products", "GET /products/{product_id}"]):
    o.append(mono_chip(x_, yy - 8, t_, SRV, fade(3), 26))
    x_ += tw(t_, 26) + 36 + 24
o.append(p(f"position:absolute;left:{x_:.0f}px;top:{yy - 8}px;padding:6px 18px;border-radius:12px;border:3px dashed {RED};font-family:{MONO};font-size:26px;font-weight:700;color:{RED};white-space:nowrap", "POST /orders ?", fade(4)))
o.append(caption(yy + 90, "상품을 조회하는 함수만 있고, 주문을 받는 함수는 아직 없어요", 5, size=30))
W("why", o, "4강에서 만든 shop-api 서버를 실행하고, 2강에서 연습 서버에 보냈던 주문 요청을 보내 봐요. 메서드는 POST, 헤더는 Content-Type: application/json, 본문은 1번 상품 2개예요. curl의 옵션 순서만 2강과 다르고 요청은 같아요. 응답은 404 Not Found예요. 지금 서버에는 GET 요청을 받는 함수 세 개만 있고 POST /orders를 받는 함수가 없기 때문이에요. 2강 연습 서버는 오류 이유를 error에 적었는데 FastAPI는 detail에 적는다는 점도 확인하세요. 이제 주문을 받는 함수를 만들어요." + CURLN)

# the 4강 way: query
o = [sec("why_q")] + head(P1, "쿼리로 받으면 주문은 만들어져요")
eq = ed(96, 196, 880, "query", 35, 44, 26)
o.append(eq.html())
o.append(eq.tint(1, 1, 1, HDR, 0.30))
o.append(tag(eq.left + 40, eq.top + eq.h + 34, "productId와 qty를 4강처럼 쿼리에서 읽어요", HDR, 1, 26, lead=False))
tq = cterm(1016, 196, 808, "query", 0, 22, "터미널", fade(2))
o.append(tq.html())
o.append(tq.mark(2, 0, "?productId=1&qty=2", HDR))
o.append(tq.mark(3, 1, tq.lines[1][1], SRV, 0, 0.25))
o.append(tag(1040, tq.top + tq.h + 34, "1번 상품 2개 주문이 만들어졌어요", SRV, 3, 26, lead=False))
ts = sterm(96, 760, 1728, slog("query", 0), 22, "서버 터미널 · uv run fastapi dev", fade(4))
o.append(ts.html())
o.append(ts.box(5, 0, "/orders?productId=1&qty=2", RED))
o.append(tag(ts.xs(0, ts.lines[0][1]) + 30, ts.y(0), "주문 내용이 서버 기록에 남아요", lt(RED), 5, 26))
W("why_q", o, "4강에서 배운 쿼리 매개변수로 먼저 받아 봐요. create_order의 매개변수 productId와 qty는 4강의 maxPrice처럼 쿼리에서 읽어요. 주소 끝에 ?productId=1&qty=2를 붙여 POST로 보내면 주문이 만들어져요. 그런데 서버 터미널에는 주문 내용이 주소와 함께 남아요. 상품 번호와 수량은 남아도 괜찮지만, 배송지나 전화번호를 이렇게 받으면 개인정보가 서버 기록에 그대로 쌓여요. 이 코드는 비교하려고 만든 중간 단계라서 이번 강의의 완성 코드에는 없어요.")

o = [sec("why_q2")] + head(P1, "본문에 담아 보낸 주문은 이 서버에서 422로 막혀요")
tc = cterm(96, 196, 1728, "query", 1, 24)
o.append(tc.html())
o.append(tc.under(1, 0, "-d '{\"productId\": 1, \"qty\": 2}'", BODY))
i_s = tc.find("422")
o.append(tc.box(2, i_s, "422 Unprocessable Content", RED))
i_b = tc.find('{"detail"')
o.append(tc.box(3, i_b, '"loc":["query","productId"]', RED))
o.append(tag(tc.xs(i_b, '{"detail":[{"type":"missing",'), tc.top + tc.h + 30, "쿼리(query)에서 productId를 찾았는데 없어요", RED, 3, 26, lead=False))
y0 = tc.top + tc.h + 90
o.append(p(f"position:absolute;left:96px;top:{y0}px;font-size:30px;font-weight:900;color:{SUB}", "보낸 요청", fade(4)))
o.append(p(f"position:absolute;left:300px;top:{y0 - 6}px;width:660px;padding:12px 24px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {REQ};font-family:{MONO};font-size:28px;font-weight:700;color:{REQ}", "POST /orders", fade(4)))
o.append(p(f"position:absolute;left:300px;top:{y0 + 84}px;width:660px;padding:12px 24px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {BODY};font-family:{MONO};font-size:28px;font-weight:700;color:{BODY}", e('{"productId": 1, "qty": 2}'), fade(4)))
o.append(tag(1000, y0 + 26, "서버는 쿼리에서 찾았는데, 주소에 쿼리가 없어요", RED, 5, 28))
o.append(tag(1000, y0 + 116, "주문은 본문에 들어 있어요", BODY, 5, 28))
o.append(caption(y0 + 200, "2강의 요청도, 나중에 만들 React 앱도 주문을 본문에 담아 보내요. 서버가 본문을 읽어야 해요", 6, size=28))
W("why_q2", o, "이번에는 2강처럼 -d로 주문을 본문에 담아 보내요. 쿼리로 받게 만든 서버는 422 Unprocessable Content로 응답해요. 응답의 loc에는 query와 productId가 있어요. 서버가 쿼리에서 productId를 찾았는데 없었다는 뜻이에요. 주문은 본문에 있으니 서버가 본문을 읽도록 고쳐야 해요. 2강의 요청도, 9강에서 연결할 React 앱도 주문을 본문에 JSON으로 담아 보내요. 422 응답을 읽는 방법은 4파트에서 자세히 봐요.")

# address or body
o = [sec("addr")] + head(P1, "주문 내용은 주소 대신 본문에 담아요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:32px;font-weight:900;color:{HDR}", "주소(쿼리)에 담으면", fade(1)))
ISS = [("항목이 늘수록 주소가 길어져요", "/orders?productId=1&qty=2&size=A5&color=blue&memo=…"),
       ("주소의 길이에는 한계가 있어요", "너무 긴 주소는 서버가 받지 않아요"),
       ("주소는 서버 기록에 그대로 남아요", '"POST /orders?productId=1&qty=2 HTTP/1.1"')]
for k, (a_, b_) in enumerate(ISS):
    yk = 280 + k * 200
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{yk}px;width:860px;height:170px;border-top:2px solid {LINE}">'
             + p(f"position:absolute;left:0;top:22px;font-size:30px;font-weight:700;color:{INK}", f'<span style="color:{HDR};font-weight:900;margin-right:16px">{k + 1}</span>' + e(a_))
             + p(f"position:absolute;left:40px;top:86px;font-family:{MONO if k != 1 else SANS};font-size:{24 if k != 1 else 26}px;color:{SUB};white-space:nowrap", e(b_)) + '</div>')
# the request letter (2강's four parts) with the body lit
LX, LW = 1080, 744
o.append(p(f"position:absolute;left:{LX}px;top:200px;font-size:32px;font-weight:900;color:{BODY}", "본문에 담으면 (요청의 네 부분)", fade(4)))
PARTS = [("시작 줄", "POST /orders HTTP/1.1", REQ), ("헤더", "Content-Type: application/json", HDR), ("빈 줄", "", GRAY), ("본문", '{"productId": 1, "qty": 2}', BODY)]
yk = 280
for k, (nm, t_, c) in enumerate(PARTS):
    hk = 140 if nm == "본문" else (56 if nm == "빈 줄" else 84)
    bg = "rgba(162,59,114,0.10)" if nm == "본문" else "#FFFFFF"
    bd = f"4px solid {BODY}" if nm == "본문" else f"2px solid {LINE}"
    o.append(f'<div{rise(4)} style="position:absolute;left:{LX}px;top:{yk}px;width:{LW}px;height:{hk}px;box-sizing:border-box;border-radius:12px;background:{bg};border:{bd};display:flex;flex-direction:row;align-items:center;gap:24px;padding:0 24px">'
             + p(f"width:110px;flex:none;font-size:24px;font-weight:900;color:{c}", e(nm)) + p(f"font-family:{MONO};font-size:{28 if nm == '본문' else 24}px;font-weight:700;color:{c if nm == '본문' else INK};white-space:nowrap", e(t_) or "&#160;") + '</div>')
    yk += hk + 14
o.append(tag(LX, yk + 40, "항목이 많거나 길어도 여기에 담아요", BODY, 5, 28, lead=False))
o.append(tag(LX, yk + 90, "주소에는 /orders만 남아요", BODY, 5, 28, lead=False))
o.append(why("새로 만들 내용을 본문에 담으면 항목이 늘어도 주소는 /orders 그대로예요.", 6))
W("addr", o, "주문을 주소에 담으면 세 가지가 불편해요. 항목이 늘 때마다 주소가 길어져요. 크기, 색, 배송 메모까지 붙이면 읽기 어려운 주소가 돼요. 주소의 길이에도 한계가 있어서 너무 길면 서버가 받지 않아요. 또 앞에서 본 것처럼 주소는 서버 기록에 그대로 남아요. 그래서 새로 만들 내용은 2강에서 본 요청의 네 부분 가운데 마지막인 본문에 담아요. 항목이 늘어도 주소는 /orders 그대로예요. 왼쪽 첫 번째 주소는 설명하려고 적은 예시이고, 세 번째 줄은 4쪽의 실제 서버 기록이에요.")

# big picture
o = [sec("big")] + head(P1, "요청 본문이 검사를 거쳐 저장되기까지")
BW, BH = 480, 170
BX = [96, 720, 1344]
R1, R2 = 250, 600
STEPS = [(BX[0], R1, '{"productId": 1, "qty": 2}', "① 요청 본문 (JSON 문자열)", BODY),
         (BX[1], R1, "OrderIn", "② 모델로 필드·타입·범위 검사", MDL),
         (BX[2], R1, "create_order(order)", "③ 함수가 객체를 받아요", SRV),
         (BX[2], R2, 'new = {"id": 1, …}', "④ 새 주문 딕셔너리", SRV),
         (BX[1], R2, "orders.append(new)", "⑤ 주문 목록에 추가", SRV),
         (BX[0], R2, '{"id":1,"productId":1,…}', "⑥ 응답 JSON", RESP)]
for k, (x0, y0, t_, s_, c) in enumerate(STEPS):
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x0}px;top:{y0}px;width:{BW}px;height:{BH}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:12px">'
             + p(f"font-family:{MONO};font-size:{30 if len(t_) < 24 else 26}px;font-weight:700;color:{c};white-space:nowrap", e(t_))
             + p(f"font-size:24px;color:{SUB};white-space:nowrap", e(s_)) + '</div>')
o.append(arrow(BX[0] + BW + 10, R1 + BH / 2, BX[1] - 10, R1 + BH / 2, REQ, 2, 5, 18, wipe=True))
o.append(arrow(BX[1] + BW + 10, R1 + BH / 2, BX[2] - 10, R1 + BH / 2, MDL, 3, 5, 18, wipe=True))
o.append(arrow(BX[2] + BW / 2, R1 + BH + 10, BX[2] + BW / 2, R2 - 10, SRV, 4, 5, 18, wipe=True))
o.append(arrow(BX[2] - 10, R2 + BH / 2, BX[1] + BW + 10, R2 + BH / 2, SRV, 5, 5, 18, wipe=True))
o.append(arrow(BX[1] - 10, R2 + BH / 2, BX[0] + BW + 10, R2 + BH / 2, RESP, 6, 5, 18, dash=True, wipe=True))
o.append(p(f"position:absolute;left:{BX[1] + 40}px;top:{R1 + BH + 40}px;width:{BW - 80}px;padding:10px 0;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {RED};text-align:center;font-size:24px;font-weight:700;color:{RED};white-space:nowrap", "실패하면 ③ 없이 422 응답", fade(3)))
o.append(caption(850, "직접 작성하는 코드는 ②의 클래스와 ③~⑤의 함수예요. JSON을 읽고 검사하는 일은 FastAPI와 Pydantic이 해요", 7, SUB, 28))
W("big", o, "요청이 저장되기까지의 순서예요. 처음에 온 본문은 JSON 형식의 문자열이에요. FastAPI가 이 문자열을 읽고, OrderIn 모델에 적힌 대로 필드가 다 있는지, 타입과 범위가 맞는지 검사해요. 문자열 \"2\"처럼 정수로 바꿀 수 있는 값은 정수로 바꿔요. 검사를 통과하면 create_order가 실행되고, 매개변수 order에 OrderIn 객체가 들어와요. 함수는 이 객체로 새 주문 딕셔너리를 만들어 orders에 추가하고 반환해요. FastAPI가 반환값을 JSON으로 바꿔 응답해요. 검사에 실패하면 함수는 실행되지 않고 422 응답이 바로 나가요. 앞으로 나오는 화면에서도 모델은 갈색, 본문은 자주색, 서버 코드는 초록색, 응답은 청록색으로 칠해요.")

# =====================================================================================================================
# Part 2: BaseModel
# =====================================================================================================================
P2 = "2. BaseModel로 본문 받기"

o = [sec("model")] + head(P2, "class OrderIn(BaseModel)로 본문의 필드를 정해요")
em = ed(96, 196, 1060, "a", 1, 18, 24)
o.append(em.html())
o.append(em.tint(1, 1, 1, MDL, 0.30))
o.append(tag(1200, em.cy(1), "3강에서 FastAPI와 함께 설치됐어요", MDL, 1, 26, mono=False))
o.append(em.lsp(2, 15, 1, MDL))
o.append(tag(1200, em.cy(15), "BaseModel을 상속한 클래스예요", MDL, 2, 26, mono=False))
o.append(note(1240, em.cy(15) + 18, 580, "파이썬 13~16강의 클래스와 상속", SUB, 22, fade(2)))
o.append(em.lsp(3, 16, 2, MDL))
o.append(tag(1200, em.cy(17) + 6, "필드 이름: 타입", MDL, 3, 26, mono=False))
o.append(note(1240, em.cy(17) + 24, 580, "1강에서 배운 타입 힌트와 같은 문법이에요", SUB, 22, fade(3)))
o.append(lspot_off(4))
o.append(em.tint(4, 12, 1, SRV, 0.25))
o.append(tag(1200, em.cy(12), "주문을 저장할 빈 리스트", SRV, 4, 26, mono=False))
o.append(why("본문의 필드와 타입을 클래스에 모아 적으면, FastAPI가 읽어서 요청마다 검사해요.", 5))
W("model", o, "main.py 맨 위에 from pydantic import BaseModel을 추가해요. Pydantic은 3강에서 fastapi[standard]를 설치할 때 함께 설치된 라이브러리예요. 그다음 주문 본문에 들어올 값을 클래스로 적어요. class OrderIn(BaseModel):은 BaseModel을 상속한 클래스를 만든다는 뜻이에요. 1강에서 읽어 보기만 했던 코드를 이번에는 직접 작성해요. 이렇게 데이터에 필요한 값을 정의한 클래스를 모델이라고 하고, 안에 적은 값 하나하나를 필드라고 해요. productId와 qty는 모두 정수 필드예요. __init__은 BaseModel이 만들어 주니 적지 않아요. 주문을 저장할 빈 리스트 orders도 만들어요. 지금은 두 필드가 모두 필수이고, 기본값은 3파트에서 추가해요.")

# the field names
o = [sec("name")] + head(P2, "필드 이름은 JSON과 똑같이 productId로 적어요")
NM = [("2강 요청 본문", '{"productId": 1, "qty": 2}', BODY), ("OrderIn의 필드", "productId: int", MDL), ("React 앱이 보낼 본문", "JSON.stringify({ productId: 3, qty: 1 })", CLI)]
for k, (h_, t_, c) in enumerate(NM):
    yk = 210 + k * 112
    o.append(p(f"position:absolute;left:96px;top:{yk + 18}px;width:330px;font-size:28px;font-weight:700;color:{c}", e(h_), fade(1)))
    k0 = t_.index("productId")
    o.append(p(f"position:absolute;left:440px;top:{yk}px;padding:12px 26px;border-radius:12px;background:#FFFFFF;border:3px solid {c};font-family:{MONO};font-size:32px;font-weight:700;color:{INK};white-space:pre",
               e(t_[:k0]) + f'<span{MARK(2)} style="background:rgba(178,106,0,0.28);border-radius:4px">productId</span>' + e(t_[k0 + len("productId"):]), fade(1)))
o.append(tag(1330, 361, "세 곳의 이름이 같아야 해요", OR, 2, 28, lead=False))
ts = cterm(96, 560, 1728, "snake", 0, 22, "터미널 · 필드 이름을 product_id로 바꾼 서버의 응답", fade(3), keep=drop_headers)
o.append(ts.html())
i_b = ts.find('{"detail"')
o.append(ts.box(4, i_b, '"loc":["body","product_id"]', RED))
o.append(ts.box(4, i_b, '"Field required"', RED))
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:{ts.top + ts.h + 26}px;width:1728px;height:96px;box-sizing:border-box;border-radius:14px;background:#FFF6E6;border:2px solid #E8C58A;display:flex;flex-direction:row;align-items:center;gap:22px;padding:0 28px">'
         + p(f"flex:none;font-size:26px;font-weight:900;color:{OR}", "product_id로 쓰지 않는 이유")
         + p(f"font-size:25px;line-height:1.4;color:{INK};word-break:keep-all", "파이썬 이름은 보통 product_id처럼 밑줄로 짓지만, 본문의 필드 이름은 요청을 보내는 쪽이 쓰는 JSON 이름과 같아야 해요.") + '</div>')
W("name", o, "파이썬에서는 이름을 보통 product_id처럼 소문자와 밑줄로 짓는데, OrderIn의 필드는 productId로 적었어요. FastAPI가 JSON의 이름과 모델의 필드 이름을 글자 그대로 비교하기 때문이에요. 2강의 요청도, 나중에 React에서 보낼 요청도 productId라는 이름을 써요. 모델의 필드만 product_id로 바꾸고 같은 요청을 보내면 422가 와요. loc가 body와 product_id이니, 본문에서 product_id를 찾지 못했다는 뜻이에요. 요청에 들어 있던 productId는 모델에 없는 이름이라 무시돼요. 서로 다른 두 이름을 연결하는 방법도 있지만 이 과정에서는 다루지 않아요. 터미널에 나온 응답에서 헤더 줄은 생략했어요.")

# @app.post with a model parameter
o = [sec("post_route")] + head(P2, "매개변수 타입이 모델이면 본문에서 읽어요")
ep = ed(96, 196, 1000, "a", 41, 55, 26)
o.append(ep.html())
o.append(ep.tint(1, 0, 3, SRV, 0.18))
o.append(tag(1140, ep.cy(1), "GET /orders: 저장된 주문 조회", SRV, 1, 26, mono=False))
o.append(ep.lsp(2, 5, 1, REQ))
o.append(tag(1140, ep.cy(5), "POST /orders: 새 주문 만들기", REQ, 2, 26, mono=False))
o.append(ep.lsp(3, 6, 1, MDL))
x_, y_, w_, h_ = ep.word(6, "order: OrderIn")
o.append(underline(3, x_, x_ + w_, y_ + h_ - 4, lt(MDL), 5))
o.append(tag(1140, ep.cy(6), "타입이 모델이면 본문에서 읽어요", MDL, 3, 26, mono=False))
o.append(lspot_off(4))
o.append(f'<div{rise(4)} style="position:absolute;left:1140px;top:{ep.cy(9):.0f}px;width:684px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};padding:22px 26px">'
         + p(f"font-size:24px;font-weight:700;color:{SUB}", "매개변수마다 값을 읽는 곳")
         + "".join(f'<div style="display:flex;flex-direction:row;gap:18px;margin-top:14px">' + p(f"width:330px;flex:none;font-family:{MONO};font-size:24px;font-weight:700;color:{c}", e(a_)) + p(f"font-size:24px;color:{INK}", e(b_)) + '</div>'
                   for a_, b_, c in [("product_id: int", "경로 (4강)", INK), ("maxPrice: int", "쿼리 (4강)", INK), ("order: OrderIn", "본문 (5강)", MDL)]) + '</div>')
o.append(why("매개변수의 이름과 타입으로 읽을 곳이 정해져서, 요청에서 값을 꺼내는 코드를 쓰지 않아요.", 5))
W("post_route", o, "함수를 두 개 추가해요. 위에 있는 GET /orders는 저장된 주문 리스트를 그대로 반환해요. 아래가 주문을 받는 함수예요. 데코레이터를 @app.get 대신 @app.post로 적으면 POST 요청을 받아요. 주소는 둘 다 /orders이고 메서드만 달라요. 매개변수는 order: OrderIn 하나예요. 4강에서 product_id: int는 경로에서, maxPrice: int는 쿼리에서 읽었어요. 매개변수의 타입이 BaseModel을 상속한 클래스이면 FastAPI는 요청 본문에서 읽어요. 본문을 OrderIn으로 검사하고 객체로 만들어 order에 넣어요.")

# first run
o = [sec("first_run")] + head(P2, "같은 요청을 다시 보내면 새 주문이 응답으로 와요")
tc = cterm(96, 196, 1728, "a", 0, 26, lh=1.8)
o.append(tc.html())
i_s = tc.find("200 OK")
o.append(tc.box(1, i_s, "200 OK", RESP))
i_b = tc.find('{"id"')
o.append(tc.mark(2, i_b, tc.lines[i_b][1], SRV, 0, 0.3))
o.append(tag(tc.xs(i_b, tc.lines[i_b][1]) + 30, tc.y(i_b), "함수가 반환한 new", lt(SRV), 2, 28))
ts = sterm(96, tc.top + tc.h + 36, 1728, slog("a", 0), 26, "서버 터미널 · uv run fastapi dev", fade(3), lh=1.6)
o.append(ts.html())
o.append(ts.box(3, 0, '"POST /orders HTTP/1.1" 200', SRV))
o.append(caption(ts.top + ts.h + 44, "3쪽에서 404가 왔던 요청 그대로예요. 이번에는 서버에 POST /orders를 받는 함수가 있어요", 4, size=30))
W("first_run", o, "코드를 저장하면 fastapi dev가 서버를 다시 시작해요. 3쪽에서 404가 왔던 요청을 그대로 다시 보내면 200 OK와 새 주문이 와요. id는 1, productId는 1, qty는 2, status는 접수예요. 2강 연습 서버가 보낸 주문과 필드가 같아요. FastAPI는 JSON을 띄어쓰기 없이 붙여서 보내지만 뜻은 같아요. 헤더 이름이 소문자인 것은 Uvicorn이 그렇게 적기 때문이에요. 2강에서는 201이었던 상태 코드가 200인 이유는 7파트에서 봐요.")

# order.productId
o = [sec("dot")] + head(P2, "order.productId처럼 점으로 값을 꺼내요")
edd = ed(96, 196, 1000, "a", 46, 55, 30, lh=1.6)
o.append(edd.html())
VALS = [(3, "len(orders) + 1", "1", SRV), (4, "order.productId", "1", MDL), (5, "order.qty", "2", MDL)]
for k, (i, w_, v, c) in enumerate(VALS):
    o.append(edd.lsp(1 + k, i, 1, c))
    o.append(tag(1150, edd.cy(i), f"{w_} → {v}", c, 1 + k, 28, lead=False, mono=True))
o.append(edd.lsp(4, 8, 1, SRV))
o.append(lspot_off(5))
# the object and the list
o.append(f'<div{rise(4)} style="position:absolute;left:1150px;top:{edd.ly(8) - 6:.0f}px;width:674px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {SRV};padding:16px 22px">'
         + p(f"font-size:22px;font-weight:700;color:{SUB}", "orders")
         + p(f"margin-top:8px;font-family:{MONO};font-size:22px;color:{INK};white-space:nowrap", e('[{"id":1,"productId":1,"qty":2,"status":"접수"}]')) + '</div>')
o.append(f'<div{fade(1)} style="position:absolute;left:96px;top:{edd.top + edd.h + 40}px;width:1728px;display:flex;flex-direction:row;align-items:center;gap:22px">'
         + p(f"font-size:26px;font-weight:700;color:{SUB}", "order에 들어 있는 값")
         + p(f"padding:8px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {MDL};font-family:{MONO};font-size:28px;font-weight:700;color:{MDL};white-space:nowrap", e("OrderIn(productId=1, qty=2)"))
         + p(f"font-size:26px;color:{SUB}", "OrderIn 클래스로 만든 객체예요") + '</div>')
o.append(why("검사를 통과한 객체만 들어오니, 필드가 있는지 함수에서 다시 확인하지 않아도 돼요.", 6))
W("dot", o, "함수 안을 한 줄씩 읽어요. order에는 OrderIn 객체가 들어 있어서 값을 점으로 꺼내요. order.productId는 1, order.qty는 2예요. 새 주문의 id는 len(orders) + 1이에요. 아직 저장된 주문이 없으니 1이 돼요. 이 값들로 딕셔너리를 만들고 status에는 접수를 넣어요. orders.append(new)로 리스트에 추가하고 new를 반환하면, FastAPI가 JSON으로 바꿔 응답해요. 점 대신 대괄호로 꺼내면 어떤 오류가 나는지는 7파트에서 확인해요.")

# GET /orders
o = [sec("get_orders")] + head(P2, "주문을 하나 더 넣고 GET /orders로 확인해요")
tm = multi(96, 196, 1728, [("a", 1), ("a", 2), ("a", 3)], 27, lh=1.8)
o.append(tm.html())
i1 = tm.find('"id":2')
o.append(tm.box(2, i1, '"id":2', SRV))
o.append(tag(tm.xs(i1, tm.lines[i1][1]) + 30, tm.y(i1), "len(orders) + 1 = 2", lt(SRV), 2, 28))
i3 = len(tm.lines) - 1
o.append(tm.lsp(3, i3, 1, SRV))
o.append(lspot_off(4))
ts = sterm(96, tm.top + tm.h + 36, 1728, slog("a", 1) + slog("a", 2) + slog("a", 3), 26, "서버 터미널 · uv run fastapi dev", fade(4), lh=1.7)
o.append(ts.html())
o.append(caption(ts.top + ts.h + 40, "주소는 /orders로 같고 GET은 조회, POST는 생성이에요. 2강에서 본 REST의 규칙이에요", 5, size=30))
W("get_orders", o, "GET /orders를 보내면 방금 만든 주문 하나가 리스트에 들어 있어요. 이번에는 3번 필통을 1개 주문해요. 이미 주문이 하나 있어서 len(orders) + 1은 2이고, 새 주문의 id도 2예요. 다시 조회하면 두 주문이 들어온 순서대로 나와요. 서버 터미널에도 세 요청이 한 줄씩 남아요. 화면에 다 담으려고 이 명령들에는 -i를 붙이지 않았어요.")

# =====================================================================================================================
# Part 3: default value and Field
# =====================================================================================================================
P3 = "3. 기본값과 Field"

o = [sec("default")] + head(P3, "qty에 기본값 1을 주면 수량을 빼도 받아요")
CW_ = 840
ea = ed(96, 196, CW_, "a", 16, 18, 34, lh=1.6)
o.append(ea.html())
o.append(p(f"position:absolute;left:96px;top:{ea.top + ea.h + 16}px;font-size:24px;font-weight:700;color:{SUB}", "변경 전: qty: int"))
ta = cterm(96, ea.top + ea.h + 64, CW_, "a", 4, 27, lh=1.65)
o.append(ta.html())
i_b = ta.find('"missing"')
o.append(ta.box(1, i_b, '"missing"', RED))
eb = ed(984, 196, CW_, "b", 16, 18, 34, attrs=fade(2), lh=1.6)
o.append(eb.html())
x_, y_, w_, h_ = eb.word(2, "= 1")
o.append(tint(2, x_ - 4, y_ + 4, w_ + 8, h_ - 8, OR, 0.35, dark=True))
o.append(p(f"position:absolute;left:984px;top:{eb.top + eb.h + 16}px;font-size:24px;font-weight:700;color:{OR}", "변경 후: qty: int = 1", fade(2)))
tb = cterm(984, eb.top + eb.h + 64, CW_, "b", 0, 27, attrs=fade(3), lh=1.65)
o.append(tb.html())
i_b = tb.find('"qty":1')
o.append(tb.box(4, i_b, '"qty":1', SRV))
o.append(why("수량이 없는 주문을 1개로 정해 두면, 하나만 살 때는 상품 번호만 보내도 돼요.", 5))
W("default", o, "4번 가위를 주문하면서 수량을 빼고 productId만 보내요. 왼쪽 모델은 qty가 필수라서 422로 막아요. type의 missing은 필드가 없다는 뜻이에요. 오른쪽처럼 qty: int = 1로 바꾸면 수량이 없는 주문을 1개로 저장해요. 함수의 매개변수에 기본값을 주던 문법과 같아요. 기본값이 있는 필드는 생략할 수 있고, 기본값이 없는 필드는 꼭 보내야 해요.")

o = [sec("hole_qty")] + head(P3, "수량 50개와 -3개도 그대로 저장돼요")
tm = multi(96, 196, 1728, [("b", 1), ("b", 2), ("b", 3)], 27, lh=2.1)
o.append(tm.html())
i50 = tm.find('"qty":50')
o.append(tm.box(1, i50, '"qty":50', RED))
im3 = tm.find('"qty":-3')
o.append(tm.box(2, im3, '"qty":-3', RED))
igc = max(k for k, r_ in enumerate(tm.lines) if r_[0] == "cmd")
o.append(tm.lsp(3, igc + 1, len(tm.lines) - igc - 1, RED))
o.append(lspot_off(4))
o.append(caption(tm.top + tm.h + 50, "정수인지만 검사해서 50도 -3도 통과했어요. 받을 수량의 범위는 따로 정해야 해요", 4, size=30))
W("hole_qty", o, "기본값을 추가한 서버에 몇 가지를 더 보내 봐요. 스프링노트 50개도, -3개도 주문으로 저장됐어요. 마지막 GET /orders의 응답에 두 주문이 그대로 있어요. 모델에는 qty가 정수라고만 적혀 있고, 50과 -3도 정수라서 검사를 통과한 거예요. 스프링노트는 4,500원이니 -3개 주문의 금액은 -13,500원이 돼요. 함수 안에서 if로 막을 수도 있지만, 다음 쪽에서는 모델에 범위를 적어요.")

o = [sec("field")] + head(P3, "Field(ge=1, le=10)로 1개부터 10개까지만 받아요")
ei = ed(96, 196, 1728, "final", 1, 2, 30)
o.append(ei.html())
x_, y_, w_, h_ = ei.word(1, ", Field")
o.append(tint(1, x_ - 2, y_ + 4, w_ + 6, h_ - 8, OR, 0.35, dark=True))
ef = ed(96, ei.top + ei.h + 28, 1728, "final", 16, 18, 38)
o.append(ef.html())
i_q = 2
for k, (w_, c, t_, tw_) in enumerate([("default=1", SRV, "빼면 1", 108), ("ge=1", MDL, "1 이상 (greater than or equal)", 342), ("le=10", MDL, "10 이하 (less than or equal)", 316)]):
    x_, y_, ww, hh = ef.word(i_q, w_)
    o.append(underline(2 + k, x_, x_ + ww, y_ + hh - 4, lt(c), 6))
    o.append(label(x_ + tw_ / 2, ef.top + ef.h + 40 + (k % 2) * 56, t_, c, 2 + k, 24, mono=False))
# the number line
NY = ef.top + ef.h + 190
NX0, STEP = 220, 120
o.append(f'<div{fade(5)} style="position:absolute;left:{NX0 - 112}px;top:{NY}px;width:{STEP * 12 + 172}px;height:4px;background:{GRAY}"></div>')
o.append(f'<div{fade(5)} style="position:absolute;left:{NX0 + STEP}px;top:{NY - 6}px;width:{STEP * 9}px;height:16px;border-radius:8px;background:{SRV}"></div>')
for v in [-3, 0, 1, 5, 10, 11, 50]:
    xv = NX0 + {-3: -0.6, 0: 0, 1: 1, 5: 5, 10: 10, 11: 11, 50: 12.2}[v] * STEP
    ok = 1 <= v <= 10
    o.append(p(f"position:absolute;left:{xv - 40:.0f}px;top:{NY + 26}px;width:80px;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{SRV if ok else RED}", str(v), fade(5)))
o.append(why("모델에 범위를 적으면 함수 안에 if를 쓰지 않아도 돼요. 범위를 벗어난 주문은 함수까지 오지 않아요.", 6))
W("field", o, "범위는 pydantic의 Field로 정해요. import에 Field를 추가하고, qty: int = 1을 qty: int = Field(default=1, ge=1, le=10)으로 바꿔요. default=1은 앞에서 쓴 = 1과 같은 기본값이에요. ge는 greater than or equal의 약자라 ge=1은 1 이상이고, le는 less than or equal의 약자라 le=10은 10 이하예요. 두 경계값인 1과 10도 받아요. 아래 수직선의 초록색 구간이 받는 수량이에요. 앞에서 저장됐던 50과 -3은 이제 막혀요. 이 모델이 이번 강의의 완성 코드에 들어가요.")

o = [sec("field_run")] + head(P3, "범위를 벗어난 주문 두 건과 통과한 주문 한 건")
tm = multi(96, 196, 1728, [("final", 0), ("final", 1), ("final", 2)], 26, lh=1.7)
o.append(tm.html())
for k, (nd, c) in enumerate([('"less_than_equal"', RED), ('"greater_than_equal"', RED)]):
    i_ = tm.find(nd)
    o.append(tm.box(1 + k, i_, nd, c))
i_ = tm.find('"qty":1')
o.append(tm.box(3, i_, '"qty":1', SRV))
ts = sterm(96, tm.top + tm.h + 30, 1728, slog("final", 0) + slog("final", 1) + slog("final", 2), 25, "서버 터미널 · uv run fastapi dev", fade(4), lh=1.6)
o.append(ts.html())
o.append(caption(ts.top + ts.h + 40, "422를 받은 두 요청에서는 함수가 실행되지 않아서, 세 번째 주문의 id가 1이에요", 5, size=30))
W("field_run", o, "Field를 추가한 서버에 세 가지를 보내요. qty 50은 422이고 type은 less_than_equal이에요. msg에는 10 이하여야 한다고 적혀 있어요. qty 0은 greater_than_equal, 1 이상이어야 한다는 뜻이에요. qty를 뺀 요청은 기본값 1로 받아서 이 서버의 첫 주문이 돼요. 앞의 두 요청에서는 함수가 실행되지 않아 orders가 비어 있었고, 그래서 세 번째 요청으로 만든 주문의 id가 1이에요.")
