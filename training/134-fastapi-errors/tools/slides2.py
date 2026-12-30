# Slides of deck 134, part 4 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 4: next to earlier lessons
# =====================================================================================================================
P4 = "4. 앞 강의와 비교"

o = H("codes", P4, "2강의 상태 코드 중 우리 서버가 이제 쓰는 번호예요")
CODES = [("200", "OK", "상품 보기, 주문 목록", GR, True), ("201", "Created", "POST /orders 성공", GR, True), ("204", "No Content", "7강 상품 지우기에서 써요", GRAY, False),
         ("400", "Bad Request", "본문의 없는 상품, 품절", RED, True), ("404", "Not Found", "없는 상품 번호, 없는 주소", RED, True), ("405", "Method Not Allowed", "없는 메서드면 FastAPI가 보내요", GRAY, False),
         ("415", "Unsupported Media Type", "Content-Type이 없으면 422예요", GRAY, False), ("422", "Unprocessable Content", "요청 모양이 틀림 (4·5강)", RED, True), ("500", "Internal Server Error", "서버 코드 실수 (prise)", RED, True)]
cells = []
for k, (n, nm, d, c, used) in enumerate(CODES):
    x, y = 96 + (k % 3) * 584, 200 + (k // 3) * 236
    bg = "#FFFFFF" if used else "#EFEDE7"
    bd = c if used else "#D6D3CB"
    cells.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:560px;height:212px;box-sizing:border-box;border-radius:16px;background:{bg};border:3px solid {bd};padding:22px 28px;display:flex;flex-direction:column;gap:8px">'
                 + f'<div style="display:flex;flex-direction:row;align-items:baseline;gap:16px">' + p(f"font-family:{MONO};font-size:60px;font-weight:900;color:{c}", n)
                 + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{c if used else GRAY};white-space:nowrap", e(nm)) + '</div>'
                 + p(f"font-size:28px;font-weight:700;color:{INK if used else GRAY};word-break:keep-all", e(d)) + '</div>')
    need("codes", "cell " + n, 28 + tw(n, 60) + 16 + tw(nm, 22) + 28, 560)
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">' + "".join(cells) + '</div>')
o.append(caption(920, "흰 칸이 오늘 우리 서버에서 실제로 본 번호예요. 회색 칸은 아직 안 써요", 2, SUB, 26))
W("codes", o, "2강에서 배운 상태 코드표를 다시 꺼냈어요. 흰 칸이 오늘 우리 서버가 실제로 보낸 번호예요. 200은 상품 보기와 주문 목록, 201은 주문 만들기 성공이에요. 400은 본문의 상품이 없거나 품절일 때, 404는 없는 상품 번호와 없는 주소예요. 422는 4강과 5강에서 본 FastAPI의 모양 검사이고, 500은 prise처럼 서버 코드가 틀렸을 때예요. 4로 시작하는 번호는 고객이 고치고, 5로 시작하는 번호는 우리가 고쳐요. 204는 다음 7강에서 상품을 지울 때 써요. 405는 우리가 만들지 않은 메서드, 예를 들어 DELETE /products/1을 보내면 FastAPI가 알아서 보내요. 2강의 415 자리에는 FastAPI가 422로 답해요. 2강 연습 서버는 Content-Type을 빼면 415를 줬지만, FastAPI는 본문을 JSON으로 읽지 못한 것도 모양이 틀린 요청으로 보고 422를 줘요. 두 번호 모두 6강 끝 서버에 실제로 보내 확인했어요.")

# error vs detail
o = H("detail", P4, "2강 연습 서버는 error, FastAPI는 detail에 이유를 담아요")
o.append(sat_label(96, 196, "2강 연습 서버 · shop_server.py", GRAY, size=24))
o.append(sat_label(984, 196, "우리 서버 · FastAPI", GR, fade(1), 24))
tl = cterm(96, 236, 840, "practice", 0, 22, title="터미널 · http-lab")
tr = cterm(984, 236, 840, "final", 0, 22, attrs=fade(1))
o.append(tl.html())
o.append(tr.html())
o.append(tl.box(2, body_line(tl.lines), '"error"', RED))
o.append(tr.box(2, body_line(tr.lines), '"detail"', RED))
o.append(tl.mark(2, status_line(tl.lines), "404 Not Found", RESP))
o.append(tr.mark(2, status_line(tr.lines), "404 Not Found", RESP))
YY = max(tl.top + tl.h, tr.top + tr.h) + 40
fx = mcard(96, YY, 840, ["const data = await res.json();", "console.log(data.error);"], 24, "2강 연습 서버에 맞춘 코드", GRAY, attrs=fade(3))
fy = mcard(984, YY, 840, ["const data = await res.json();", "console.log(data.detail);"], 24, "우리 서버에 맞춘 코드", MDL, attrs=fade(3))
o.append(fx.html())
o.append(fy.html())
o.append(fx.mark(3, 1, "error", RED, alpha=0.25))
o.append(fy.mark(3, 1, "detail", RED, alpha=0.25))
o.append(caption(fy.top + fy.h + 30, "번호는 같아요. 이유를 담는 키 이름은 서버마다 정한 약속이에요", 4, SUB, 28))
need("detail", "bottom", fy.top + fy.h + 30 + 44, 1030)
W("detail", o, "같은 요청을 2강 연습 서버와 우리 서버에 보냈어요. 없는 9번 상품이라서 번호는 둘 다 404 Not Found예요. 다른 곳은 본문의 키 이름이에요. 연습 서버는 이유를 error에 담았고, FastAPI는 detail에 담아요. 헤더도 조금 달라요. 연습 서버는 Server: BaseHTTP를, FastAPI는 server: uvicorn을 소문자로 보내요. 고객 쪽 코드는 서버가 정한 키 이름에 맞춰야 해요. 연습 서버에 맞춘 data.error를 그대로 쓰면 undefined가 찍혀요. 우리 서버는 HTTPException이든 422든 늘 detail이라서, 고객 앱은 data.detail 하나만 보면 돼요. 다만 422의 detail은 글자가 아니라 목록이에요. 연습 서버는 품절을 보지 않아서 볼펜 주문을 201로 받아 줬어요." + CURLN)

# throw / raise / HTTPException
o = H("throw", P4, "throw, raise, HTTPException은 같은 자리에 있어요")
cols = [("", 290), ("자바스크립트 10강", 470), ("FastAPI 1강", 470), ("오늘", 498)]
CODE_C = lambda s: f'<span style="font-family:{MONO};font-size:22px">{s}</span>'
RT = [("일으키기", CODE_C(e('throw new Error("설명")')), CODE_C(e('raise ValueError("설명")')), CODE_C(e("raise HTTPException(") + "<br>" + e('  status_code=404,') + "<br>" + e('  detail="설명")'))),
      ("받는 곳", CODE_C("catch"), CODE_C("except"), "FastAPI가 받아서 응답으로"),
      ("아래 줄", "실행 안 해요", "실행 안 해요", "실행 안 해요"),
      ("받는 곳이 없으면", "프로그램이 멈춰요", "프로그램이 멈춰요", "서버는 그대로, 그 요청만 404")]
o.append(table(96, 210, 1728, cols, [list(r) for r in RT], 26, 140,
               colors={(0, 3): RED, (1, 3): RED, (3, 3): RED}, attrs=STAGGER(1, 120)))
need("throw", "code", tw("  status_code=404,", 22), 498 - 16)
need("throw", "code2", tw('throw new Error("설명")', 22), 470 - 16)
o.append(caption(930, "오늘 코드에 try가 없는 까닭: raise한 HTTPException은 FastAPI가 받아요", 2, INK, 28))
W("throw", o, "1강에서 raise를 처음 배우며 자바스크립트 10강의 throw와 나란히 놓았어요. 오늘의 raise HTTPException도 같은 줄에 놓여요. 셋 다 오류를 일으키고, 그 아래 줄은 실행하지 않아요. 다른 곳은 받는 쪽이에요. 자바스크립트는 catch가, 1강의 파이썬은 except가 받았어요. 받는 곳이 없으면 프로그램이 멈췄어요. 오늘은 우리가 try를 쓰지 않아도 FastAPI가 받아서 응답으로 바꿔 줘요. 그래서 서버는 멈추지 않고 그 요청에만 404를 보내고, 다음 요청을 계속 받아요. HTTPException을 직접 잡는 처리기를 만드는 방법도 있지만 이 수업에서는 다루지 않아요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
P5 = "5. 자주 나는 오류"

o = H("e_return", P5, "raise 대신 return하면 실패가 200으로 나가요")
L0 = line_no("ret_no", '@app.get("/products/{product_id}")')
er = ed(96, 196, 1728, "ret_no", L0 + 1, L0 + 4, 24)
o.append(er.html())
i_ret = er.find("return HTTPException")
o.append(er.boxw(1, i_ret, "return", RED))
o.append(sat_label(96, er.top + er.h + 26, "반환 타입이 없을 때", GRAY, fade(2), 24))
ta = cterm(96, er.top + er.h + 62, 1728, "ret_no", 0, 22, keep=short_i, attrs=fade(2))
o.append(ta.html())
o.append(ta.box(2, status_line(ta.lines), "200 OK", RED))
o.append(ta.box(2, body_line(ta.lines), '"status_code":404', OR))
o.append(sat_label(96, ta.top + ta.h + 26, "-> Product가 있을 때 (6강 끝 코드에서 raise만 return으로)", MDL, fade(3), 24))
tb2 = cterm(96, ta.top + ta.h + 62, 840, "ret_yes", 0, 22, keep=short_i, attrs=fade(3), lh=1.65)
o.append(tb2.html())
o.append(tb2.box(3, status_line(tb2.lines), "500 Internal Server Error", RED))
lgr = lterm(960, ta.top + ta.h + 62, 864, [l for l in tb_short(slog("ret_yes", 0)) if not l.startswith((" ▕", "Traceback", "  (", "  File"))], 18, attrs=fade(3))
o.append(lgr.html())
o.append(tag(960, max(tb2.top + tb2.h, lgr.top + lgr.h) + 34, "고치기: return을 raise로 바꿔요", GR, 4, 28, lead=False))
need("e_return", "bottom", max(tb2.top + tb2.h, lgr.top + lgr.h) + 34 + 30, 1030)
W("e_return", o, "raise 자리에 습관처럼 return을 쓰면 어떻게 될까요? 반환 타입이 없는 함수라면 FastAPI는 HTTPException 객체를 평범한 값으로 보고 그 안의 칸을 JSON으로 바꿔서 200 OK로 보내요. 본문에 status_code 404라고 적혀 있지만 상태 줄은 200이라서 res.ok는 true예요. 6강 끝 코드처럼 -> Product가 있으면 돌려준 HTTPException이 Product 모양이 아니라서 500과 ResponseValidationError가 나요. 서버 로그에 id, name, price, soldOut 네 칸이 모두 없다는 줄이 네 개 찍히는데, 한 줄만 보여 줬어요. 실패는 return이 아니라 raise예요." + CURLN)

o = H("e_str", P5, "status_code에 따옴표를 붙이면 500이에요")
L0 = line_no("strcode", 'status_code="404"')
es = ed(96, 196, 1728, "strcode", L0, L0, 26)
o.append(es.html())
o.append(es.boxw(1, 0, '"404"', RED))
o.append(tag(es.cx(0, es.lines[0]) + 30, es.cy(0), "숫자가 아니라 글자예요", lt(RED), 1, 24))
t6 = cterm(96, es.top + es.h + 36, 720, "strcode", 0, 22, keep=short_i, attrs=fade(2), lh=1.75)
o.append(t6.html())
o.append(t6.box(2, status_line(t6.lines), "500 Internal Server Error", RED))
lgs = lterm(860, es.top + es.h + 36, 964, tb_short(slog("strcode", 0)), 19, attrs=fade(3), lh=1.75)
o.append(lgs.html())
o.append(lgs.box(4, lgs.find("TypeError"), "TypeError", RED))
o.append(lgs.under(4, lgs.find("TypeError"), "'str' and 'int'", OR))
fixc = mcard(96, t6.top + t6.h + 30, 720, ['raise HTTPException(status_code=404, ...)'], 24, "고치기: 따옴표 없이 숫자로", GR, attrs=fade(5))
o.append(fixc.html())
need("e_str", "bottom", max(fixc.top + fixc.h, lgs.top + lgs.h), 1030)
W("e_str", o, "status_code에 404를 따옴표로 감싸 글자로 넘겼어요. raise까지는 잘 가요. 그런데 FastAPI가 응답을 만들면서 번호가 200보다 작은지 비교하다가 글자와 숫자는 비교할 수 없다는 TypeError가 나요. 결국 고객에게는 404가 아니라 500이 가요. 서버 로그에는 우리 raise 줄이 먼저 나오고, 그걸 처리하다 다른 오류가 났다는 During handling 줄 뒤에 TypeError가 찍혀요. 번호는 따옴표 없이 숫자로 적어요. 서버 로그의 라이브러리 안쪽 줄은 줄였어요." + CURLN)

o = H("e_import", P5, "HTTPException을 불러오지 않으면 NameError로 500이에요")
ei_ = ed(96, 196, 1728, "noimport", 1, 1, 30)
o.append(ei_.html())
o.append(ei_.under(1, 0, "from fastapi import FastAPI", RED))
o.append(tag(ei_.cx(0, ei_.lines[0]) + 40, ei_.cy(0), "HTTPException이 빠졌어요", lt(RED), 1, 26))
rows = trows("noimport", 1, short_i) + trows("noimport", 0, short_i)
t7 = Term(96, ei_.top + ei_.h + 36, 840, wrap(rows, 840, 22), 22, "터미널 · 고객", fade(2))
o.append(t7.html())
o.append(t7.box(2, status_line(t7.lines, 0), "200 OK", GR))
o.append(t7.box(3, status_line(t7.lines, 1), "500 Internal Server Error", RED))
lgi = lterm(984, ei_.top + ei_.h + 36, 840, tb_short(slog("noimport", 0)), 19, attrs=fade(3))
o.append(lgi.html())
o.append(lgi.box(4, lgi.find("NameError"), "NameError: name 'HTTPException' is not defined.", RED))
fixi = mcard(96, max(t7.top + t7.h, lgi.top + lgi.h) + 30, 1728, ["from fastapi import FastAPI, HTTPException"], 26, "고치기: 맨 윗줄에 같이 적어요", GR, attrs=fade(5))
o.append(fixi.html())
need("e_import", "bottom", fixi.top + fixi.h, 1030)
W("e_import", o, "맨 윗줄 import에 HTTPException을 빼먹으면 서버는 아무 말 없이 잘 켜져요. 1번 상품처럼 raise까지 가지 않는 요청도 200으로 잘 돼요. 없는 9번을 불러 raise 줄을 실행하는 순간 그 이름을 모른다는 NameError가 나고 500이 가요. 파이썬은 줄을 실행할 때 이름을 찾아서, 실행되지 않은 줄의 이름은 미리 알려 주지 않아요. 그래서 실패하는 경우를 일부러 한 번씩 보내 봐야 해요. 고칠 때는 맨 윗줄에 FastAPI와 나란히 HTTPException을 적어요. 로그 끝의 Did you mean은 파이썬이 비슷한 이름을 짐작해 준 것인데, 여기서는 맞지 않아요. 서버 로그의 라이브러리 안쪽 줄은 줄였어요." + CURLN)

o = H("e_404", P5, "detail이 영어 Not Found면 주소부터 틀렸어요")
tn = cterm(96, 236, 1728, "final", 3, 28, keep=short_i, lh=1.7)
o.append(sat_label(96, 196, "주소 오타 /products/9", GRAY, size=24))
o.append(tn.html())
o.append(tn.box(1, body_line(tn.lines), '"Not Found"', RED))
o.append(tag(tn.xs(body_line(tn.lines), tn.lines[body_line(tn.lines)][1]) + 40, tn.y(body_line(tn.lines)), "FastAPI가 쓴 말: 그런 주소가 없어요", lt(RED), 1, 26))
tm = cterm(96, tn.top + tn.h + 76, 1728, "final", 0, 28, keep=short_i, attrs=fade(2), lh=1.7)
o.append(sat_label(96, tn.top + tn.h + 36, "바른 주소 /products/9", GRAY, fade(2), 24))
o.append(tm.html())
o.append(tm.box(2, body_line(tm.lines), '"9번 상품은 없어요"', GR))
o.append(tag(tm.xs(body_line(tm.lines), tm.lines[body_line(tm.lines)][1]) + 40, tm.y(body_line(tm.lines)), "우리가 쓴 말: 주소는 맞고 9번이 없어요", lt(GR), 2, 26))
o.append(caption(tm.top + tm.h + 40, "번호가 같은 404라도 detail을 보면 어디를 고칠지 알아요", 3, INK, 28))
need("e_404", "bottom", tm.top + tm.h + 40 + 44, 1030)
W("e_404", o, "404가 왔는데 detail이 영어로 Not Found라면 우리 함수가 보낸 게 아니에요. 위는 products의 s를 빼먹은 /products/9예요. 그런 주소의 경로 함수가 없어서 FastAPI가 알아서 404와 Not Found를 보냈어요. 아래는 바른 주소 /products/9라서 read_product가 실행됐고, 우리가 raise로 넘긴 한국어 이유가 와요. 번호만 보면 둘 다 404지만 고칠 곳이 달라요. 위는 주소를, 아래는 번호를 고쳐요. 그래서 detail은 고객이 읽고 바로 알 만한 말로 적어요. 응답의 헤더 줄은 줄여서 보여 줬어요." + CURLN)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"

o = H("x_sold", P6, "품절 볼펜 주문은 400과 이유를 붙여 돌려보내요")
ex = ed(96, 196, 1728, "final", 67, 73, 25)
o.append(ex.html())
o.append(ex.tint(1, 5, 2, BODY, 0.2))
tx = cterm(96, ex.top + ex.h + 32, 1060, "final", 5, 22, attrs=fade(2))
o.append(tx.html())
o.append(tx.box(2, status_line(tx.lines), "400 Bad Request", RED))
o.append(tx.box(3, body_line(tx.lines), '"볼펜 상품은 품절이에요"', BODY))
lx = lterm(1200, ex.top + ex.h + 32, 624, slog("final", 5), 18, attrs=fade(2))
o.append(lx.html())
ph_y = lx.top + lx.h + 30
o.append(f'<div{rise(4)} style="position:absolute;left:1200px;top:{ph_y}px;width:624px;height:150px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:3px solid {CLI};padding:20px 26px;display:flex;flex-direction:column;gap:8px">'
         + p(f"font-size:22px;font-weight:700;color:{CLI}", "고객 앱 화면") + p(f"font-size:30px;font-weight:700;color:{INK}", "볼펜 상품은 품절이에요") + '</div>')
need("x_sold", "bottom", max(tx.top + tx.h, ph_y + 150), 1030)
W("x_sold", o, "점심시간에 볼펜이 다 떨어졌어요. 상품 딕셔너리의 soldOut을 True로 바꿔 둔 상태에서 고객이 볼펜을 주문해요. create_order는 find_product로 볼펜을 찾고, soldOut이 True라서 400과 함께 볼펜 상품은 품절이에요를 보내요. 주문 목록에는 아무것도 생기지 않아요. 고객 앱은 res.ok가 false인 걸 보고 detail을 그대로 화면에 띄우면 돼요. 이유 문장은 서버 한 곳에서만 정하니, 앱마다 따로 문구를 만들지 않아도 돼요. 오른쪽 아래 앱 화면은 이해를 돕는 그림이에요." + CURLN)

o = H("x_menu", P6, "상품 번호 하나로 200, 404, 422가 갈려요")
XM = [(1, "2번은 있어요. 품절이어도 상품은 보여 줘요", GR), (0, "9번은 없어요: 우리가 보낸 404", RED), (2, "abc는 번호 모양이 아니에요: FastAPI의 422 (4강)", RED)]
y = 196
for k, (i, msg, c) in enumerate(XM):
    t_ = cterm(96, y, 1728, "final", i, 22, keep=short_i, attrs=fade(k + 1) if k else "")
    o.append(t_.html())
    o.append(t_.mark(k + 1, status_line(t_.lines), t_.lines[status_line(t_.lines)][1].replace("HTTP/1.1 ", ""), c))
    o.append(tag(t_.xs(status_line(t_.lines), t_.lines[status_line(t_.lines)][1]) + 40, t_.y(status_line(t_.lines)), msg, lt(c), k + 1, 24))
    need("x_menu", f"tag {k}", t_.xs(status_line(t_.lines), t_.lines[status_line(t_.lines)][1]) + 40 + sw("← " + msg, 24), 1800)
    y = t_.top + t_.h + 24
need("x_menu", "bottom", y, 1030)
W("x_menu", o, "상품 상세 화면이 주소의 번호로 상품을 부른다고 생각해 봐요. 2번 볼펜은 품절이지만 상품은 있으니 200과 함께 soldOut true가 와요. 화면은 품절 표시를 그리면 돼요. 9번은 상품이 없으니 우리가 보낸 404와 이유가 와요. 화면은 없는 상품이라고 알려 주면 돼요. 주소에 abc가 들어오면 우리 함수까지 오지도 못하고 4강에서 본 422가 와요. product_id를 int로 적어 둔 덕분이에요. 같은 주소 모양에서도 번호를 보고 화면이 할 일을 가를 수 있어요. 응답의 헤더 줄은 줄였고, 긴 줄은 터미널처럼 다음 줄로 넘겼어요." + CURLN)

o = H("x_fetch", P6, "2강 fetch 코드로 res.ok와 res.status를 나눠 봐요")
code = NR["order_final"]["code"]
assert code == NR["order_start"]["code"]
jf = jsed(96, 196, 1000, code, 19)
o.append(jf.html())
i_ok = jf.find("if (res.ok)")
i_400 = jf.find("res.status === 400")
i_else = jf.find("} else {")
o.append(jf.tint(2, i_ok, 2, GR, 0.22))
o.append(jf.tint(3, i_400, 2, OR, 0.22))
o.append(jf.tint(4, i_else, 2, RED, 0.22))
o.append(sat_label(1140, 196, "5강 끝 서버", GRAY, fade(1), 24))
na = nterm(1140, 236, 684, NR["order_start"]["out"], 24, attrs=fade(1))
o.append(na.html())
o.append(sat_label(1140, na.top + na.h + 30, "6강 끝 서버", GR, fade(2), 24))
nb = nterm(1140, na.top + na.h + 70, 684, NR["order_final"]["out"], 24, attrs=fade(2))
o.append(nb.html())
o.append(nb.mark(2, 1, NR["order_final"]["out"].split("\n")[0], GR, alpha=0.3))
o.append(nb.mark(3, 2, NR["order_final"]["out"].split("\n")[1], OR, alpha=0.35))
o.append(nb.mark(3, 3, NR["order_final"]["out"].split("\n")[2], OR, alpha=0.35))
o.append(nb.mark(4, 4, NR["order_final"]["out"].split("\n")[3], RED, alpha=0.35))
need("x_fetch", "bottom", max(jf.top + jf.h, nb.top + nb.h), 1030)
W("x_fetch", o, "2강에서 fetch로 주문을 보낸 코드에 갈래를 더했어요. res.ok가 true면 주문 번호를 보여 주고, 400이면 서버가 보낸 detail을 그대로 보여 주고, 나머지는 수량을 다시 보라고 해요. 같은 코드로 1번 2개, 품절 볼펜, 없는 99번, 수량 0을 차례로 보냈어요. 5강 끝 서버에서는 세 주문이 다 성공으로 갈라져서 주문 번호 1, 2, 3이 생겼어요. 수량 0만 5강의 OrderIn 덕분에 422로 막혔어요. 6강 끝 서버에서는 1번만 201로 주문 번호 1을 받고, 볼펜과 99번은 400 갈래로 가서 서버가 쓴 이유가 찍혀요. 고객 코드는 한 글자도 바꾸지 않았고 서버의 번호만 바뀌었어요. 두 서버 모두 새로 켠 뒤 보냈어요." + NODEN)

# pick a number and who sends it: the seven answers of today's shop API, first hidden and then shown
PICK = [("주소의 99번 상품이 없어요", "GET /products/99", "404", "우리", "find_product 다음의 raise", OR),
        ("주문을 새로 만들었어요", "POST /orders", "201", "우리", "status_code=201", GR),
        ("수량에 0을 적었어요", "POST /orders", "422", "FastAPI", "OrderIn 검사에 걸려요", OR),
        ("본문의 99번 상품이 없어요", "POST /orders", "400", "우리", "create_order의 raise", OR),
        ("상품 목록을 돌려줬어요", "GET /products", "200", "FastAPI", "번호를 안 적으면 기본값이에요", GR),
        ("돌려줄 상품에 price가 없어요", "GET /products/3", "500", "FastAPI", "Product 검사에 걸려요", RED),
        ("볼펜이 품절이에요", "POST /orders", "400", "우리", "create_order의 raise", OR)]


def pick_rows(answers):
    out = []
    for k, (what, req, n, by, why_, c) in enumerate(PICK):
        need("x_pick_a" if answers else "x_pick", what, sw(what, 30), 540)
        at = fade(k + 1) if answers else ""
        out.append(f'<div style="height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:56px;flex:none;font-family:{MONO};font-size:28px;color:{GRAY}", str(k + 1))
                   + p(f"width:550px;flex:none;font-size:30px;font-weight:700;color:{INK}", e(what))
                   + p(f"width:300px;flex:none;font-family:{MONO};font-size:25px;color:{SUB}", e(req))
                   + p(f"width:140px;flex:none;font-family:{MONO};font-size:44px;font-weight:900;color:{c if answers else GRAY}", n if answers else "?", at)
                   + p(f"width:180px;flex:none;font-size:30px;font-weight:700;color:{(BL if by == '우리' else SUB) if answers else GRAY}", by if answers else "?", at)
                   + p(f"flex:1;font-size:26px;color:{INK};white-space:nowrap", e(why_) if answers else "", at) + '</div>')
    hd = "".join(p(f"width:{w_}px;flex:none;font-size:24px;font-weight:700;color:{SUB}", t_) for w_, t_ in ((606, "상황"), (300, "요청"), (140, "번호"), (180, "보내는 쪽")))
    return (f'<div style="position:absolute;left:96px;top:190px;width:1728px;display:flex;flex-direction:column"><div style="height:52px;display:flex;flex-direction:row;align-items:center">{hd}</div>'
            + "".join(out) + '</div>')


o = [sec("x_pick")] + head(P6, "번호와 보내는 쪽을 함께 골라 봐요")
o.append(pick_rows(False))
o.append(caption(890, "함수가 시작되기 전에 알 수 있나요, 상품 목록을 봐야 아나요? 이 두 가지를 물어요", 0))
W("x_pick", o, "오늘 만든 쇼핑몰 API에서 나온 번호를 직접 골라 봐요. 일곱 가지 상황마다 번호를 고르고, 그 번호를 FastAPI가 보내는지 우리 코드가 보내는지도 적어요. 고를 번호는 200, 201, 400, 404, 422, 500이고, 이 가운데 하나는 두 번 써요. 보내는 쪽이 헷갈리면 함수를 실행하기 전에 알 수 있는 일인지 생각해 봐요. 수량이 범위를 벗어난 것은 실행 전에 알 수 있지만, 상품이 있는지는 목록을 봐야 알 수 있어요. 함수가 돌려준 값의 모양이 틀린 것은 함수가 끝난 뒤 FastAPI가 검사해서 찾아요.")

o = [sec("x_pick_a")] + head(P6, "우리가 고른 번호는 네 줄이고, 세 줄은 FastAPI가 보내요")
o.append(pick_rows(True))
o.append(caption(876, "4번과 7번은 원인이 다르지만 번호가 같아요. 지금은 사람이 detail을 읽고 구별해요", 7))
o.append(p(f"position:absolute;left:96px;top:930px;width:1728px;font-size:26px;line-height:1.5;color:{SUB}", "품절에 다른 번호를 주는 작업과 전체 번호 고르기는 FastAPI 27강에서 해요", fade(7)))
W("x_pick_a", o, "하나씩 눌러 맞춰 봐요. 200은 번호를 적지 않았을 때 FastAPI가 쓰는 기본값이고, 201은 우리가 데코레이터에 적은 번호예요. 404와 400은 우리 함수의 raise가 보내요. 주소가 가리키는 것이 없으면 404, 본문에 적힌 값이 틀리면 400으로 정했어요. 422와 500은 FastAPI가 보내는데, 422는 들어오는 모양 OrderIn에, 500은 나가는 모양 Product에 맞지 않을 때 나와요. 4번과 7번은 원인이 다르지만 둘 다 400이에요. 지금은 화면이 안내 글만 보여 주면 되니 번호를 나눌 필요가 없어요. 품절일 때 화면이 다르게 동작해야 하면 번호도 나눠야 하는데, 이 작업은 FastAPI 27강에서 해요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = H("trouble", PW, "막힐 때 보는 표")
cols = [("메시지", 700), ("원인", 520), ("해결", 508)]
TRB = [('404 {"detail":"Not Found"}', "주소 오타, 그 주소의 함수가 없어요", "주소를 다시 봐요"),
       ('200 {"status_code":404, ...}', "raise 자리에 return을 썼어요", "raise HTTPException으로"),
       ("500 · ResponseValidationError", "돌려준 값이 응답 모델 모양과 달라요", "키 이름과 모델 칸을 맞춰요"),
       ("TypeError: '<' not supported ...", "status_code를 따옴표로 감쌌어요", "따옴표 없이 숫자로 적어요"),
       ("NameError: name 'HTTPException' ...", "import에서 빠졌어요", "from fastapi import에 더해요"),
       ("422 Unprocessable Content", "요청이 OrderIn이나 주소 모양과 달라요", "고객이 본문이나 주소를 고쳐요"),
       ("res.ok가 true인데 실패예요", "서버가 실패를 200으로 보내요", "서버에서 raise로 번호를 정해요")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
for r in TRB:
    need("trouble", r[0], tw(r[0], 23), 700 - 16)
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 메시지 칸의 글자로 찾아서 원인과 해결을 봐요. 404인데 detail이 영어면 주소부터, 200인데 본문에 status_code가 있으면 return을 의심해요. 500은 고객이 아니라 서버 코드를 고칠 일이라서 서버 터미널의 마지막 줄을 읽어요. 422만 고객 쪽 요청을 고쳐요.")

o = H("recap", PW, "오늘 배운 것을 언제 쓰나요")
RCP = [("찾는 일을 나눠요", "find_product() -> dict | None", MDL), ("없는 번호예요", "raise HTTPException(status_code=404, detail=...)", RED),
       ("본문 값이 틀렸어요", "raise HTTPException(status_code=400, detail=...)", RED), ("새로 만들었어요", '@app.post("/orders", status_code=201)', RESP),
       ("나가는 모양을 정해요", "class Product(BaseModel)  ·  -> Product", MDL), ("목록으로 돌려줘요", "-> list[Order]", MDL)]
rows_ = []
for when, code_, c in RCP:
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:460px;flex:none;font-size:28px;color:{INK}", e(when)) + p(f"flex:1;font-family:{MONO};font-size:25px;font-weight:700;color:{c};white-space:pre", e(code_)) + '</div>')
    need("recap", when, 460 + tw(code_, 25), 1728)
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 7강")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "상품을 만들고, 바꾸고, 지워요. 없는 번호는 오늘 만든 find_product와 404를 그대로 써요.") + '</div>')
need("recap", "next", 36 + sw("다음 7강", 28) + 28 + sw("상품을 만들고, 바꾸고, 지워요. 없는 번호는 오늘 만든 find_product와 404를 그대로 써요.", 28) + 36, 1728 * 2)
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 상품을 찾는 일은 find_product 하나로 나누고, 없으면 None을 돌려줘요. 주소의 번호가 없으면 404, 본문의 값이 틀리면 400을 raise HTTPException으로 보내요. 새로 만들면 데코레이터에 status_code=201을 적어요. 나가는 모양은 BaseModel 클래스로 적고 반환 타입 자리에 달아요. 목록이면 list[Order]예요. 다음 7강에서는 상품을 고객이 아니라 쇼핑몰이 만들고, 바꾸고, 지워요. 없는 상품 번호에는 오늘 만든 find_product와 404를 그대로 써요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "실패는 raise로, 성공은 모양과 번호로")
CA = [("raise HTTPException(...)", "실패를 알리고 함수를 끝내요"), ("status_code=404", "주소가 가리키는 게 없어요"), ("status_code=400", "본문 값이 틀렸어요"),
      ("detail=\"...\"", "고객이 읽을 이유, 본문 detail로"), ("raise 아래 줄", "실행되지 않아요"), ("return", "보낼 값을 넘기고 끝내요")]
CB = [("@app.post(..., status_code=201)", "성공 번호 바꾸기"), ("class Product(BaseModel)", "나가는 모양 적기"), ("-> Product, -> list[Product]", "반환 타입 자리에 달기"),
      ("모델에 없는 칸", "응답에서 빠져요"), ("모양이 틀린 값", "500, 이유는 서버 로그에"), ("detail이 Not Found", "주소부터 봐요")]


def sheet(x, title, color, rows, kw):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", e(title))]
    y = 250
    for a_, b_ in rows:
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:96px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:{kw}px;flex:none;font-family:{MONO if a_[0].isascii() else SANS};font-size:23px;font-weight:700;color:{color};white-space:nowrap", e(a_))
                   + p(f"flex:1;font-size:24px;color:{INK};word-break:keep-all", e(b_)) + '</div>')
        need("cheatsheet", a_, (tw(a_, 23) if a_[0].isascii() else sw(a_, 23)), kw - 10)
        need("cheatsheet", b_, sw(b_, 24), 840 - kw)
        y += 96
    return out


o += sheet(96, "실패 알리기", RED, CA, 390)
o += sheet(984, "응답 모델과 번호", MDL, CB, 480)
W("cheatsheet", o, "오늘 쓴 것을 한 장에 모았어요. 왼쪽은 실패를 알리는 쪽이에요. raise HTTPException에 번호와 이유를 넘기면 함수가 끝나고 FastAPI가 응답으로 바꿔요. 404는 주소, 400은 본문이에요. 오른쪽은 성공하는 쪽이에요. 성공 번호는 데코레이터의 status_code로, 나가는 모양은 응답 모델로 정해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "왜 번호를 직접 정하나요", "why", "big"), ("Warning", RED, "HTTPException으로 실패 알리기", "find", "s201"),
         ("Code", MDL, "응답 모델로 나가는 모양 정하기", "models", "check500"), ("Link", RESP, "앞 강의와 비교", "codes", "throw"),
         ("Wrench", RED, "자주 나는 오류", "e_return", "e_404"), ("Star", TEAL, "실제 상황", "x_sold", "x_pick_a")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why_app", "big", "find", "raise", "after", "ret_raise", "body400", "why400", "v422", "s201",
        "models", "in_out", "jobs", "docs", "filter", "check500", "codes", "detail", "throw", "e_return", "e_str", "e_import", "e_404",
        "x_sold", "x_menu", "x_fetch", "x_pick", "x_pick_a", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 210 + (i % 3) * 160
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:132px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
    need("toc", h, 56 + 24 + 44 + 24 + sw(h, 34) + 24 + 100, 844)
t.append(f'<p style="position:absolute;left:96px;top:{210 + 3 * 160 + 50}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때 보는 표, 정리, 한 장 요약이에요. 예제는 5강의 ~/shop-api를 이어서 고쳐요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 5강 끝 서버가 무엇을 보내도 200으로 답하는 장면에서 시작해서, raise와 return 두 길의 큰 그림을 봐요. 2파트는 find_product와 raise HTTPException으로 404와 400을 보내고, POST 성공에 201을 붙여요. 3파트는 응답 모델 Product와 Order를 반환 타입 자리에 달고, 문서, 거르기, 검사 세 가지 일을 실제로 확인해요. 4파트는 2강의 상태 코드, 연습 서버의 error, 1강과 자바스크립트 10강의 raise와 throw와 비교해요. 5파트는 자주 나는 오류, 6파트는 실제 상황이고, 마지막에 상황을 보고 번호를 골라 봐요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T07:00:00Z"}, "lists": "js", "title": "응답 모델과 상태 코드", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for sid, bx in BOXES.items():
    for k, (n1, x1, y1, w1, h1) in enumerate(bx):
        need(sid, f"{n1} {k} inside", max(x1 + w1, 0), 1880)
        need(sid, f"{n1} {k} bottom", y1 + h1, 1040)
        for n2, x2, y2, w2, h2 in bx[k + 1:]:
            ov = min(x1 + w1, x2 + w2) - max(x1, x2), min(y1 + h1, y2 + h2) - max(y1, y2)
            if ov[0] > 0 and ov[1] > 0:
                CHECKS.append((sid, f"{n1}@{x1:.0f},{y1:.0f} overlaps {n2}@{x2:.0f},{y2:.0f}", 1, 0))
bad = [c for c in CHECKS if c[2] > c[3]]
for sid, what, wd, room in bad:
    print(f"OVER {sid}: {what} {wd:.0f} > {room}")
print(len(ORDER), "slides,", len(CHECKS), "width checks,", len(bad), "over")
