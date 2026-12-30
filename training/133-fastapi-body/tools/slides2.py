# Slides of FastAPI 5강, part 4 to the end, then the order, the toc and deck.json. Run through gen.py.
F130 = RES["from130"]


def raw_term(x, y, w, cmd, out, fs=22, title="터미널", attrs="", keep=None, lh=1.5):
    rows = [("cmd", cmd)] + kinds(clean(out).rstrip("\n"))
    if keep:
        rows = keep(rows)
    return Term(x, y, w, wrap(rows, w, fs), fs, title, attrs, None, lh)


# =====================================================================================================================
# Part 4: reading a 422
# =====================================================================================================================
P4 = "4. 422 읽기"

o = [sec("r422")] + head(P4, "422 본문의 detail 한 칸에, 어디서 왜 막혔는지 적혀 있어요")
tc = cterm(96, 196, 1728, "e422", 0, 20)
o.append(tc.html())
i_s = tc.find("422")
o.append(tc.box(1, i_s, "422 Unprocessable Content", RED))
det = json.loads(body_of("e422", 0))
cd = Card(96, tc.top + tc.h + 24, 900, mini_json(det), 23, "같은 본문을 줄 바꿔 펼친 것", RED, rise(2))
o.append(cd.html())
TAGS = [('"type"', "왜: missing, 칸이 없어요", RED), ('"loc"', "어디: body 안의 productId", OR), ('"msg"', "사람이 읽는 설명", SUB), ('"input"', "모델에 들어온 본문 전체", BODY)]
for k, (nd, t_, c) in enumerate(TAGS):
    i_ = cd.find(nd)
    o.append(cd.mark(3 + k, i_, cd.lines[i_].strip().rstrip(","), c, 0, 0.18))
    o.append(tag(1040, cd.y(i_), t_, c, 3 + k, 28, mono=False))
W("r422", o, "4강에서 경로에 글자를 넣었을 때 본 422를 이번에는 본문으로 읽어요. productId를 빼고 보내면 422 Unprocessable Content가 와요. 요청 모양은 받았지만 내용을 처리할 수 없다는 번호예요. 본문은 한 줄로 와서 읽기 어려우니 아래에 줄을 바꿔 펼쳤어요. detail은 목록이고 막힌 칸마다 하나씩 들어 있어요. type은 막힌 이유의 이름이에요. missing은 칸이 없다는 뜻이에요. loc는 어디인지예요. body 안의 productId라서, 4강의 path나 query와 달리 본문에서 막혔다는 걸 알 수 있어요. msg는 사람이 읽는 설명, input은 모델에 들어온 값이에요. 칸이 빠진 경우라 본문 전체가 들어 있어요. 오류를 볼 때는 type과 loc부터 읽어요." + CURLN)

o = [sec("e_types")] + head(P4, "type을 보면 무엇을 고칠지 알아요")
t1 = cterm(96, 196, 1728, "e422", 1, 26, "터미널 · 고객 · 잔 수를 글자로", lh=1.6)
o.append(t1.html())
o.append(t1.under(1, 0, '"두 개"', BODY))
i_ = t1.find('"int_parsing"')
o.append(t1.box(1, i_, '"int_parsing"', RED))
o.append(note(96, t1.top + t1.h + 12, 1728, "int_parsing: 정수 자리에 정수로 바꿀 수 없는 글자가 왔어요", RED, 26, fade(1)))
t2 = cterm(96, t1.top + t1.h + 76, 1728, "e422", 2, 26, "터미널 · 고객 · 본문을 작은따옴표로", fade(2), lh=1.6)
o.append(t2.html())
o.append(t2.under(2, 0, "\"{'productId': 1, 'qty': 2}\"", BODY))
i_ = t2.find('"json_invalid"')
o.append(t2.box(3, i_, '"json_invalid"', RED))
o.append(note(96, t2.top + t2.h + 12, 1728, "json_invalid: JSON 모양부터 틀렸어요. 칸 검사까지 가지도 못해요", RED, 26, fade(3)))
o.append(caption(t2.top + t2.h + 90, "앞 장의 missing, 3파트의 less_than_equal과 함께 오늘 자주 볼 type이에요", 4, SUB, 28))
W("e_types", o, "type 이름만 봐도 고칠 곳이 보여요. 위는 qty에 두 개라는 글자를 보냈어요. int_parsing, 정수로 바꿀 수 없는 글자라는 뜻이에요. loc는 body, qty이고 input에 보낸 글자가 그대로 있어요. 아래는 2강에서 400을 받았던 작은따옴표 JSON이에요. FastAPI는 json_invalid로 답해요. JSON 모양부터 틀려서 칸 검사까지 가지 못했어요. ctx의 error에 큰따옴표로 감싼 이름이 필요하다는 파이썬 json 모듈의 설명이 들어 있어요. loc의 1은 막힌 글자의 자리예요. 리스트 번호처럼 0부터 세니, 여는 중괄호 바로 다음의 작은따옴표예요. 1강에서 json.loads가 낸 JSONDecodeError와 같은 문장이에요." + CURLN)

o = [sec("e_ctype")] + head(P4, "Content-Type을 빼면, 2강 연습 서버는 415, FastAPI는 422예요")
t1 = cterm(96, 196, 1728, "e422", 3, 25, "터미널 · 고객 · 우리 서버 (FastAPI)", keep=drop_headers, lh=1.6)
o.append(t1.html())
o.append(t1.box(1, t1.find("422"), "422 Unprocessable Content", RED))
i_ = t1.find('"model_attributes_type"')
o.append(t1.box(2, i_, '"model_attributes_type"', RED))
o.append(tag(t1.xs(0, t1.lines[0][1]) + 30, t1.y(0), "-H 없이 -d만 보냈어요", lt(REQ), 1, 26))
f = F130["no_ctype"]
t2 = raw_term(96, t1.top + t1.h + 40, 1728, f["cmd"], f["out"], 25, "터미널 · 고객 · 2강 연습 서버 (shop_server.py)", fade(3), keep=drop_headers, lh=1.6)
o.append(t2.html())
o.append(t2.box(3, t2.find("415"), "415 Unsupported Media Type", RED))
o.append(caption(t2.top + t2.h + 40, "번호는 달라도 고칠 곳은 같아요. -H \"Content-Type: application/json\"을 붙여요", 4, size=30))
W("e_ctype", o, "2강에서 -H를 빼고 보냈더니 연습 서버가 415 Unsupported Media Type으로 답했어요. 같은 요청을 우리 서버에 보내면 422예요. curl은 -d만 있으면 본문을 form 글자로 적어 보내요. FastAPI는 Content-Type이 JSON이 아니면 본문을 JSON으로 읽지 않고 글자 그대로 모델에 넣어 봐요. 그래서 type이 model_attributes_type, 칸을 꺼낼 수 있는 객체가 아니라는 뜻이고, input에는 보낸 글자가 통째로 들어 있어요. 서버마다 고른 번호가 다를 뿐 고칠 곳은 같아요. 헤더를 붙이거나 2강의 --json을 써요. 아래 연습 서버 화면은 2강에서 찍은 실제 출력을 그대로 옮겼어요." + CURLN)

o = [sec("conv")] + head(P4, "\"2\"처럼 숫자 글자는 2로 바꿔서 받아요")
tm = multi(96, 196, 1728, [("e422", 4), ("e422", 5)], 26, "터미널 · 고객 · 우리 서버 (FastAPI)", lh=1.7)
o.append(tm.html())
o.append(tm.under(1, 0, '"qty": "2"', BODY))
i_ = tm.find('"qty":2')
o.append(tm.box(2, i_, '"qty":2', SRV))
o.append(tag(tm.xs(i_, tm.lines[i_][1]) + 30, tm.y(i_), "따옴표 없는 숫자 2로 저장됐어요", lt(SRV), 2, 26))
f = F130["qty_str"]
t2 = raw_term(96, tm.top + tm.h + 40, 1728, f["cmd"], f["out"], 25, "터미널 · 고객 · 2강 연습 서버 (shop_server.py)", fade(3), keep=drop_headers, lh=1.6)
o.append(t2.html())
o.append(t2.box(3, t2.find("400"), "400 Bad Request", RED))
o.append(caption(t2.top + t2.h + 40, "Pydantic은 뜻이 분명한 글자를 타입에 맞게 바꿔요. 바꿀 수 없는 \"두 개\"만 422예요", 4, size=30))
W("conv", o, "qty를 따옴표로 감싼 글자 2로 보내 봐요. 2강 연습 서버는 400으로 막았어요. 우리 서버는 200으로 받고, 목록을 보면 qty가 따옴표 없는 숫자 2로 저장돼 있어요. Pydantic은 검사만 하지 않고 바꿀 수 있으면 타입에 맞게 바꿔요. 숫자로만 된 글자는 int로 바꿀 수 있어서 바꿔 준 거예요. 두 개처럼 바꿀 수 없을 때만 int_parsing으로 막아요. 그래서 함수 안의 order.qty는 늘 int예요. 아래 연습 서버 화면은 2강의 실제 출력이고 헤더 줄은 줄였어요." + CURLN)

# =====================================================================================================================
# Part 5: /docs
# =====================================================================================================================
P5 = "5. /docs에서 본문 보기"

OA = RES["openapi"]
o = [sec("docs")] + head(P5, "/docs의 POST /orders에 요청 본문 칸이 생겨요")
WX, WY, WW, WH = 96, 196, 1180, 770
op_rows = []
SW_C = {"get": ("#61AFFE", "#EBF3FB"), "post": ("#49CC90", "#E8F6F0")}
for pth, ms in OA["paths"].items():
    for m, x in ms.items():
        op_rows.append((m, pth, x.get("summary", "")))
sw = [f'<div style="position:absolute;left:{WX}px;top:{WY}px;width:{WW}px;height:{WH}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">',
      f'<div style="height:56px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
      + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
      + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043", "127.0.0.1:8000/docs") + '</div>',
      f'<div style="padding:22px 36px 0 36px">'
      + f'<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + p("font-family:Arial,sans-serif;font-size:34px;font-weight:700;color:#3B4151", e(OA["info"]["title"]))
      + p("padding:2px 10px;border-radius:12px;background:#7D8492;font-family:Arial,sans-serif;font-size:16px;font-weight:700;color:#FFFFFF", e(OA["info"]["version"]))
      + p("padding:2px 10px;border-radius:12px;background:#89BF04;font-family:Arial,sans-serif;font-size:16px;font-weight:700;color:#FFFFFF", "OAS " + e(OA["openapi"][:3])) + '</div>']
yy = 22 + 50 + 20
for m, pth, s_ in op_rows:
    c, bg = SW_C[m]
    open_ = (m, pth) == ("post", "/orders")
    sw.append(f'<div style="margin-top:10px;border:2px solid {c};border-radius:6px;background:{bg}">'
              f'<div style="height:50px;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 10px">'
              + p(f"width:90px;padding:6px 0;border-radius:4px;background:{c};text-align:center;font-family:Arial,sans-serif;font-size:18px;font-weight:700;color:#FFFFFF", m.upper())
              + p("font-family:'JetBrains Mono',monospace;font-size:21px;font-weight:700;color:#3B4151", e(pth))
              + p("font-family:Arial,sans-serif;font-size:19px;color:#3B4151", e(s_)) + '</div>')
    if open_:
        sw.append(f'<div id="sw-body" style="background:#FFFFFF;padding:14px 18px 18px 18px;border-top:2px solid {c}">'
                  f'<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between">'
                  + p("font-family:Arial,sans-serif;font-size:20px;font-weight:700;color:#3B4151", "Request body <span style='color:#FF0000;font-size:14px'>required</span>")
                  + p("padding:4px 14px;border:2px solid #888;border-radius:4px;font-family:Arial,sans-serif;font-size:17px;font-weight:700;color:#3B4151", "application/json")
                  + p("padding:4px 16px;border:2px solid #888;border-radius:4px;font-family:Arial,sans-serif;font-size:17px;font-weight:700;color:#3B4151", "Try it out") + '</div>'
                  + p("margin-top:12px;font-family:Arial,sans-serif;font-size:17px;color:#3B4151", "<b>Example Value</b> &#160;|&#160; Schema")
                  + f'<div style="margin-top:8px;padding:12px 18px;border-radius:4px;background:#333333;font-family:\'JetBrains Mono\',monospace;font-size:21px;line-height:1.5;white-space:pre;color:#FFFFFF">'
                  + e('{\n  "productId": 0,\n  "qty": 1\n}') + '</div></div>')
    sw.append('</div>')
sw.append('</div></div>')
o.append("".join(sw))
o.append(tag(1310, 797, "OrderIn에서 만든 본문 예시", MDL, 1, 28, mono=False))
o.append(note(1340, 839, 484, "productId는 정수라 0, qty는 기본값 1이 들어가요", SUB, 24, fade(1)))
o.append(tag(1310, 667, "Try it out으로 값을 고쳐 보내요", REQ, 2, 28, mono=False))
o.append(tag(1310, 560, "GET과 POST가 같은 /orders", SRV, 3, 28, mono=False))
W("docs", o, "브라우저에서 127.0.0.1:8000/docs를 열면 3강에서 본 Swagger UI에 POST /orders와 GET /orders가 생겨 있어요. POST /orders를 펼치면 Request body가 required로 표시되고, 본문 예시가 나와요. productId는 정수라서 0, qty는 기본값 1이 들어가 있어요. 이 예시는 우리가 적은 OrderIn에서 만든 거예요. Try it out을 누르면 본문을 고칠 수 있고, Execute를 누르면 curl로 보낸 것과 같은 요청이 가요. 422도 여기서 바로 볼 수 있어요. 이 장은 브라우저 화면을 찍은 것이 아니라, 실제 서버의 openapi.json에 있는 주소, 요약, 버전으로 Swagger UI 모양을 다시 그린 재구성 그림이에요. 예시 값 0과 1은 Swagger UI가 스키마에서 만드는 규칙을 따라 적었어요.")

o = [sec("schema")] + head(P5, "Schemas의 OrderIn은 우리가 적은 클래스에서 만들어져요")
es = ed(96, 196, 860, "final", 16, 18, 26)
o.append(es.html())
sch = OA["components"]["schemas"]["OrderIn"]
cj = Card(1000, 196, 824, mini_json(sch), 22, "openapi.json › components › schemas › OrderIn", MDL, fade(1))
o.append(cj.html())
PAIRS = [(1, "productId: int", '"productId"', '"required"', BL), (2, "default=1", '"default"', None, SRV), (2, "ge=1", '"minimum"', None, MDL), (2, "le=10", '"maximum"', None, MDL)]
for k, (li, w_, j1, j2, c) in enumerate(PAIRS):
    x_, y_, ww, hh = es.word(li, w_)
    o.append(tint(2 + k, x_ - 3, y_ + 3, ww + 6, hh - 6, c, 0.35, dark=True))
    for j in (j1, j2):
        if j:
            i_ = cj.find(j)
            o.append(cj.mark(2 + k, i_, cj.lines[i_].strip().rstrip(","), c, 0, 0.22))
o.append(note(96, es.top + es.h + 40, 860, "/docs 맨 아래 Schemas를 펼치면 같은 내용이 표로 보여요. FastAPI가 클래스를 읽어서 이 JSON을 만들고, Swagger UI가 그걸 그려요.", SUB, 26, fade(6)))
o.append(why("클래스 하나가 검사와 문서를 같이 만들어서, 코드와 문서가 어긋나지 않아요.", 7))
W("schema", o, "/docs 맨 아래 Schemas에는 OrderIn이 있어요. 그 내용은 서버의 /openapi.json에 있는 이 JSON이에요. 왼쪽 클래스와 같은 색끼리 짝지어 봐요. productId: int는 properties의 productId와 required 목록이 됐어요. 기본값이 없으니 꼭 와야 하는 칸이에요. default=1은 default 1, ge=1은 minimum 1, le=10은 maximum 10이 됐어요. 고객 쪽을 만드는 사람은 이 문서만 보고 어떤 본문을 보낼지 알아요. 2강에서 API 문서 표를 손으로 정리했는데, FastAPI는 코드에서 알아서 만들어 줘요. 오른쪽 JSON은 실제로 받은 openapi.json의 그 부분이고, 짧은 칸은 한 줄로 모아 적었어요.")

# =====================================================================================================================
# Part 6: fetch and comparisons
# =====================================================================================================================
P6 = "6. fetch와 앞 강의 비교"

o = [sec("fetch")] + head(P6, "2강의 fetch 코드를 그대로 우리 서버에 보내요")
cl = NR["post"]["code"].rstrip("\n").split("\n")
ef = Ed(96, 196, 1060, cl, fname="main.js", fs=24, start=1, path="web › main.js", lang="JS")
o.append(ef.html())
iM, iH, iB = ef.find("method"), ef.find("headers"), ef.find("body")
o.append(ef.tint(1, iM, 1, REQ, 0.3))
o.append(ef.tint(1, iH, 1, HDR, 0.3))
o.append(ef.tint(1, iB, 1, BODY, 0.3))
tm = Term(1200, 196, 624, wrap([("cmd", "node main.js")] + [("out", l) for l in NR["post"]["out"].split("\n")], 624, 22), 22, "터미널 · node", fade(2))
o.append(tm.html())
o.append(tm.mark(2, 1, "200 OK", RESP))
o.append(tm.box(3, 2, "null", OR))
o.append(tag(tm.xs(2, "null") + 26, tm.y(2), "Location이 없어요", lt(OR), 3, 24))
o.append(f'<div{rise(4)} style="position:absolute;left:1200px;top:{tm.top + tm.h + 30}px;width:624px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};padding:20px 24px">'
         + p(f"font-size:22px;font-weight:700;color:{SUB}", "2강 연습 서버에서는")
         + p(f"margin-top:8px;font-family:{MONO};font-size:24px;font-weight:700;color:{GRAY}", "201 Created")
         + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{GRAY}", "/orders/1")
         + p(f"margin-top:10px;font-size:24px;color:{INK}", "6강에서 번호를 201로 맞춰요") + '</div>')
ts = sterm(96, ef.top + ef.h + 30, 1060, NR["post"]["server"], 20, "서버 터미널", fade(5))
o.append(ts.html())
W("fetch", o, "2강에서 연습 서버에 주문을 보낸 fetch 코드를 한 글자도 바꾸지 않고 우리 서버에 보내요. method, headers, body 세 칸이 curl의 -X, -H, -d였죠. 결과는 200 OK와 주문 객체예요. 본문 모양은 같아요. 다른 점은 둘이에요. 상태가 201이 아니라 200이고, Location 헤더가 없어서 res.headers.get이 null을 돌려줘요. 연습 서버는 새 주문의 주소를 알려 줬는데 우리 서버는 아직 그 약속을 안 지켜요. 6강에서 번호를 201로 맞춰요. React나 Next 화면에서 주문 버튼을 누를 때도 이 코드를 그대로 써요. 화면에 붙이는 건 9강이에요." + NODEN)

o = [sec("fetch422")] + head(P6, "fetch에도 422가 오고, res.ok는 false예요")
cl = NR["bad"]["code"].rstrip("\n").split("\n")
eb = Ed(96, 196, 1060, cl, fname="main.js", fs=26, lh=1.7, start=1, path="web › main.js", lang="JS")
o.append(eb.html())
iB = eb.find("body")
x_, y_, w_, h_ = eb.word(iB, "qty: 50")
o.append(tint(1, x_ - 3, y_ + 4, w_ + 6, h_ - 8, RED, 0.35, dark=True))
tm = Term(1200, 196, 624, wrap([("cmd", "node main.js")] + [("out", l) for l in NR["bad"]["out"].split("\n")], 624, 22), 22, "터미널 · node", fade(2), None, 1.8)
o.append(tm.html())
o.append(tm.box(2, 1, "422 false", RED))
o.append(eb.tint(3, eb.find("data.detail"), 1, RED, 0.25))
o.append(tm.mark(3, 2, tm.lines[2][1], RED, 0, 0.25))
o.append(note(1200, tm.top + tm.h + 30, 624, "React 14강처럼 res.ok로 성공과 실패를 가르고, 실패면 detail[0].msg를 화면에 보여 줄 수 있어요.", INK, 26, fade(4)))
W("fetch422", o, "이번에는 qty 50을 fetch로 보내요. 2강에서 본 대로 fetch는 서버가 답만 하면 422여도 멈추지 않아요. res.status는 422, res.ok는 false예요. 본문은 curl로 본 것과 같은 detail 목록이라 data.detail[0].msg로 첫 번째 막힌 이유를 꺼낼 수 있어요. React 14강에서 res.ok를 보고 throw한 것처럼, 화면에서는 이 msg를 안내 문구로 바꿔 보여 주면 돼요. msg는 영어라서 화면에 그대로 내보내기보다 type을 보고 우리말 문구를 고르는 편이 좋아요." + NODEN)

o = [sec("cmp_param")] + head(P6, "4강의 경로·쿼리와 오늘의 본문, 담는 곳이 달라요")
pr = [row("params", 0)["out"], row("params", 1)["out"]]
loc_p = json.dumps(json.loads(clean(pr[0]))["detail"][0]["loc"], ensure_ascii=False)
loc_q = json.dumps(json.loads(clean(pr[1]))["detail"][0]["loc"], ensure_ascii=False)
loc_b = json.dumps(json.loads(body_of("e422", 0))["detail"][0]["loc"], ensure_ascii=False)
cols = [("담는 곳", 170), ("요청에서", 390), ("함수 매개변수", 480), ("막히면 loc", 380), ("언제", 308)]
CR = [("경로 (4강)", "GET /products/2", "product_id: int", loc_p, "하나를 가리킬 때"),
      ("쿼리 (4강)", "/products?maxPrice=5000", "maxPrice: int | None = None", loc_q, "조건을 붙일 때"),
      ("본문 (5강)", "POST /orders + JSON", "order: OrderIn", loc_b, "새로 만들 내용")]
colors = {(2, 0): BODY, (2, 2): MDL}
o.append(table(96, 210, 1728, cols, [[e(c) for c in r_] for r_ in CR], 26, 150, attrs=STAGGER(1, 110), colors=colors, mono_cols=(1, 2, 3)))
o.append(caption(840, "FastAPI는 매개변수 타입을 보고 읽을 곳을 정해요. 경로에 있는 이름이면 경로, int 같은 하나짜리 값이면 쿼리, 모델이면 본문이에요", 2, SUB, 28))
W("cmp_param", o, "4강과 오늘을 한 표에 놓아요. 경로는 상품 2번처럼 하나를 가리킬 때, 쿼리는 5000원 이하처럼 조건을 붙일 때, 본문은 새로 만들 주문의 내용을 보낼 때 써요. 함수에 적는 모양도 달라요. 주소의 중괄호 이름과 같은 매개변수는 경로, int 같은 값 하나짜리 매개변수는 쿼리, BaseModel을 물려받은 클래스면 본문이에요. 틀렸을 때 loc의 첫 칸이 path, query, body로 갈려서 어디를 고칠지 알 수 있어요. 표의 loc는 4강 코드에 products/abc와 maxPrice=abc를 보내서 실제로 받은 값이에요." + CURLN)

ML = RES["manual"]["code"].split("\n")
i_def = next(k for k, l in enumerate(ML) if l.startswith("def check_order"))
i_ret = next(k for k, l in enumerate(ML) if l.strip().startswith("return {"))
NMAN = i_ret - i_def + 1
o = [sec("cmp_manual")] + head(P6, f"1강 방식으로 직접 검사하면 {NMAN}줄, OrderIn은 3줄이에요")
em = Ed(96, 196, 980, ML[:i_ret + 1], fname="check_manual.py", fs=20, start=1, path="shop-api › check_manual.py", lang="PY")
o.append(em.html())
o.append(p(f"position:absolute;left:{96 + 980 - 220}px;top:{196 + 70}px;padding:6px 16px;border-radius:10px;background:#3A3A3A;font-size:22px;font-weight:700;color:#E3B341", "참고, 읽기만"))
o.append(em.lsp(1, i_def, NMAN, GRAY))
o.append(lspot_off(2))
e3 = ed(1120, 196, 704, "final", 16, 18, 22, attrs=fade(2))
o.append(e3.html())
mo = RES["manual"]["out"].split("\n")
tm = Term(1120, e3.top + e3.h + 30, 704, [("cmd", "uv run python check_manual.py")] + [("out", l) for l in mo], 21, "터미널 · 직접 짠 검사 (참고)", fade(3))
o.append(tm.html())
o.append(note(1120, tm.top + tm.h + 22, 704, "OrderIn도 같은 여섯 본문을 똑같이 가르고, 막을 때 type과 loc까지 알려 줘요.", INK, 25, fade(4)))
W("cmp_manual", o, "모델 없이 1강에서 배운 것만으로 같은 검사를 짜 봤어요. json.loads로 글자를 읽고, 깨진 JSON은 except로 잡고, 칸이 있는지, 정수인지, 숫자 글자면 바꾸고, 1부터 10까지인지 if로 하나씩 물어요. 함수만 " + str(NMAN) + "줄이에요. OrderIn은 세 줄로 같은 일을 해요. 오른쪽 터미널은 이 함수에 오늘 보낸 본문 여섯 개를 넣어 실제로 돌린 결과예요. 통과와 막음이 오늘 FastAPI의 결과와 같아요. 직접 짜면 칸이 늘 때마다 if가 늘고, 오류 문구도 손으로 정해야 해요. 모델은 칸 하나에 한 줄이고, 막힌 이유를 type과 loc로 같은 모양으로 알려 줘요. 이 코드는 비교용이라 따라 치지 않아도 돼요. uv 0.14.0, Python 3.15.3으로 실행했어요.")

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
P7 = "7. 오류와 함정"

o = [sec("e_bracket")] + head(P7, "order[\"productId\"]처럼 대괄호로 꺼내면 500이에요")
lb = line_no("bracket", 'order["productId"]')
ek = ed(96, 196, 860, "bracket", 47, 52, 26, squig={lb - 47: 'order["productId"]'})
o.append(ek.html())
# VS Code's red wavy line: the word is several colored tokens, so it is drawn on top
x_, y_, w_, h_ = ek.word(lb - 47, 'order["productId"]')
o.append(p(f"position:absolute;left:{x_:.0f}px;top:{y_:.0f}px;font-family:{MONO};font-size:{ek.fs}px;line-height:{h_:.1f}px;white-space:pre;color:transparent;text-decoration:underline wavy #F14C4C 2px;text-decoration-skip-ink:none;text-underline-offset:6px", 'order["productId"]'))
tc = cterm(996, 196, 828, "bracket", 0, 20, keep=drop_headers)
o.append(tc.html())
o.append(tc.box(1, tc.find("500"), "500 Internal Server Error", RED))
log = slog("bracket", 0)
i_main = max(k for k, l in enumerate(log) if "main.py" in l)
cut = i_main - 3
rows = [(logkind(l), l) for l in log[:3]] + [("dim", f"  … (FastAPI와 라이브러리 안을 지나간 {cut}줄 줄임)")] + [(logkind(l) if not l.startswith("TypeError") else "elog", l) for l in log[i_main:]]
ts = Term(96, max(ek.top + ek.h, tc.top + tc.h) + 30, 1728, wrap(rows, 1728, 22), 22, "서버 터미널 · uv run fastapi dev", fade(2))
o.append(ts.html())
i_t = ts.find("TypeError")
o.append(ts.box(3, i_t, ts.lines[i_t][1], RED))
o.append(ts.box(3, ts.find("main.py"), "line " + str(lb), OR))
o.append(caption(ts.top + ts.h + 34, "order는 OrderIn 객체라서 칸을 점으로 꺼내요. order.productId로 고치면 200이에요", 4, size=30))
W("e_bracket", o, "1강에서 딕셔너리를 다루던 습관대로 order[\"productId\"]로 꺼내 봐요. 코드를 저장할 때는 아무 일도 없다가, 주문을 보내면 500 Internal Server Error와 글자 한 줄이 와요. 고객 쪽에는 이유가 안 보여요. 서버 터미널을 보면 Traceback이 길게 찍혀요. 1강에서처럼 맨 아래부터 읽어요. TypeError: 'OrderIn' object is not subscriptable, OrderIn 객체에는 대괄호를 쓸 수 없다는 뜻이에요. 바로 위에 main.py의 " + str(lb) + "번째 줄이 있어요. 422는 고객 본문이 틀린 것이고, 500은 서버 코드가 틀린 것이에요. 2강의 4xx와 5xx 구분 그대로예요. 실제 Traceback은 " + str(len(log) - 1) + "줄인데 FastAPI와 라이브러리 안을 지나간 가운데 줄을 줄였고, 고객 터미널의 헤더 줄도 줄였어요." + CURLN)

o = [sec("e_reload")] + head(P7, "main.py를 저장하면 서버가 다시 켜지고, 주문이 비어요")
R_ = SC["reload"]
c0, o0, _ = cmdout("reload", 0)
c1, o1, _ = cmdout("reload", 1)
c3, o3, _ = cmdout("reload", 3)
rows = [("cmd", c0)] + drop_headers(kinds(o0)) + [("cmd", c1), ("out", o1), ("dim", "# VS Code에서 main.py를 저장했어요 (Cmd+S)"), ("cmd", c3), ("out", o3)]
tc = Term(96, 196, 860, wrap(rows, 860, 23), 23, lh=1.95)
o.append(tc.html())
o.append(tc.mark(1, tc.find('[{"id":1'), tc.lines[tc.find('[{"id":1')][1], SRV, 0, 0.25))
o.append(tc.box(3, len(tc.lines) - 1, "[]", RED))
o.append(tag(tc.xs(len(tc.lines) - 1, "[]") + 30, tc.y(len(tc.lines) - 1), "주문이 사라졌어요", lt(RED), 3, 26))
slines = slog("reload", 0) + slog("reload", 1) + R_[3]["server"] + slog("reload", 3)
ts = sterm(996, 196, 828, slines, 20, "서버 터미널 · uv run fastapi dev", fade(2), lh=2.04)
o.append(ts.html())
o.append(ts.box(2, ts.find("WatchFiles"), ts.lines[ts.find("WatchFiles")][1], OR))
o.append(caption(max(ts.top + ts.h, tc.top + tc.h) + 40, "orders는 메모리 속 리스트라 서버가 다시 켜지면 빈 리스트로 시작해요. 저장은 8강에서 PostgreSQL로 해요", 4, size=28))
W("e_reload", o, "주문을 하나 넣고 목록을 보면 들어 있어요. 이 상태에서 main.py를 저장해 봐요. 코드를 한 글자도 안 바꾸고 저장만 해도 돼요. 서버 터미널에 WatchFiles detected changes in main.py, Reloading이 찍히고 서버가 내려갔다 다시 켜져요. fastapi dev가 저장을 지켜보다가 다시 켜 주는 기능이에요. 다시 목록을 보면 빈 리스트예요. orders = []가 다시 실행됐으니까요. 1강에서 다시 실행하면 리스트의 주문이 사라지던 것과 같아요. Ctrl+C로 껐다 켜도 마찬가지예요. 수업 중에 코드를 고치면 넣어 둔 주문이 사라지니 놀라지 마세요. 8강에서 PostgreSQL에 저장하면 남아요. 이 장에서는 저장을 스크립트가 같은 내용으로 파일을 다시 써서 재현했어요." + CURLN)

o = [sec("e_holes")] + head(P7, "없는 99번 상품도, 품절인 볼펜도 주문이 받아져요")
tm = multi(96, 196, 1728, [("holes", 0), ("holes", 1), ("holes", 2)], 26, "터미널 · 고객 · 주문", lh=1.7)
o.append(tm.html())
o.append(tm.box(1, tm.find('{"id":1,"productId":99'), '"productId":99', RED))
o.append(tm.box(2, tm.find('{"id":2,"productId":2'), '"productId":2', RED))
t2 = multi(96, tm.top + tm.h + 30, 1728, [("holes", 3), ("holes", 4)], 26, "터미널 · 고객 · 상품 확인", fade(3), lh=1.7)
o.append(t2.html())
o.append(t2.mark(3, 1, t2.lines[1][1], RED, 0, 0.25))
o.append(t2.box(4, 3, '"soldOut":true', RED))
o.append(caption(t2.top + t2.h + 40, "OrderIn은 본문의 모양만 봐요. 상품이 있는지, 품절인지는 products를 찾아봐야 알아요. 6강에서 막아요", 5, size=28))
W("e_holes", o, "모델 검사를 통과했다고 다 받아도 되는 주문은 아니에요. productId 99는 정수니까 통과하고, 2번 볼펜도 정수니까 통과해요. 목록에 둘 다 쌓였어요. 그런데 4강에서 만든 상품 하나 보기로 확인하면 99번은 없는 상품이고, 볼펜은 soldOut이 true, 품절이에요. OrderIn은 칸과 타입과 범위만 보고 우리 상품 목록은 몰라요. 상품이 있는지, 품절인지는 함수 안에서 products를 찾아봐야 알아요. 이런 주문을 오류 번호와 함께 거절하는 방법은 6강에서 배워요." + CURLN)

o = [sec("e_200")] + head(P7, "새로 만들었는데 201이 아니라 200이고, Location도 없어요")
t1 = cterm(96, 196, 840, "a", 0, 24, "터미널 · 고객 · 우리 서버 (FastAPI)", lh=1.85)
o.append(t1.html())
o.append(t1.box(1, t1.find("200 OK"), "200 OK", OR))
f = F130["post201"]
t2 = raw_term(984, 196, 840, f["cmd"], f["out"], 24, "터미널 · 고객 · 2강 연습 서버", fade(2), lh=1.85)
o.append(t2.html())
o.append(t2.box(2, t2.find("201 Created"), "201 Created", RESP))
o.append(t2.box(2, t2.find("Location"), "Location: /orders/1", RESP))
o.append(caption(max(t1.top + t1.h, t2.top + t2.h) + 40, "FastAPI는 따로 정하지 않으면 늘 200이에요. 201로 답하는 법과 없는 상품 거절은 6강에서 해요", 3, size=28))
W("e_200", o, "2강에서 POST로 새로 만들면 201 Created와 Location 헤더가 온다고 배웠어요. 연습 서버는 그렇게 답했어요. 우리 서버는 200 OK이고 Location도 없어요. FastAPI는 우리가 정하지 않으면 성공 응답을 늘 200으로 보내요. 주문은 잘 만들어졌으니 틀린 건 아니지만, 2강의 약속과는 달라요. 다음 6강에서 상태 코드를 201로 정하는 법, 응답 모양을 정하는 법, 앞 장의 없는 상품과 품절 상품을 거절하는 법을 배워요. 아래 연습 서버 화면은 2강에서 찍은 실제 출력이에요." + CURLN)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"

o = [sec("x_americano")] + head(P8, "스프링노트가 있는지 보고, 2개 주문하고, 목록을 봐요")
tm = multi(96, 196, 1728, [("x_note", 0), ("x_note", 1), ("x_note", 2)], 23)
o.append(tm.html())
cmds = [k for k, r_ in enumerate(tm.lines) if r_[0] == "cmd"]
for k, ci in enumerate(cmds):
    nxt = cmds[k + 1] if k + 1 < len(cmds) else len(tm.lines)
    o.append(tm.lsp(1 + k, ci, nxt - ci, [CLI, REQ, SRV][k]))
o.append(lspot_off(4))
o.append(tm.box(1, 1, '"soldOut":false', CLI))
ts = sterm(96, tm.top + tm.h + 26, 1728, slog("x_note", 0) + slog("x_note", 1) + slog("x_note", 2), 22, "서버 터미널 · uv run fastapi dev", fade(4))
o.append(ts.html())
W("x_americano", o, "고객 한 명의 주문을 처음부터 따라가요. 먼저 4강의 상품 하나 보기로 1번 스프링노트가 있고 품절이 아닌지 봐요. 그다음 2개를 주문해요. 200 OK와 함께 1번 주문이 와요. 마지막으로 GET /orders를 보면 그 주문이 목록에 있어요. 서버 터미널에는 세 요청이 차례로 찍혀요. 화살표로 넘기면 요청이 하나씩 밝혀져요. 지금은 상품 확인을 고객이 직접 했지만, 6강부터는 서버가 주문을 받을 때 직접 확인해요." + CURLN)

o = [sec("x_default")] + head(P8, "가위 한 개는 qty를 빼도, 1을 적어도 같아요")
tm = multi(96, 196, 1728, [("x_default", 0), ("x_default", 1), ("x_default", 2)], 27, lh=2.3)
o.append(tm.html())
o.append(tm.under(1, 0, "-d '{\"productId\": 4}'", BODY))
o.append(tm.under(1, tm.find('"qty": 1}'), "-d '{\"productId\": 4, \"qty\": 1}'", BODY))
ig = len(tm.lines) - 1
o.append(tm.box(2, tm.find('"qty":1'), '"qty":1', SRV))
o.append(tm.box(2, tm.find('"qty":1', 1), '"qty":1', SRV))
o.append(caption(tm.top + tm.h + 50, "기본값이 있는 칸은 빼도 되는 칸이에요. React 앱에서도 한 개 주문은 qty 없이 보내도 돼요", 3, size=30))
W("x_default", o, "가위 한 개를 두 고객이 주문해요. 한 명은 qty 없이 productId만, 다른 한 명은 qty 1을 적어서 보내요. 두 주문 모두 qty 1로 저장돼요. 3파트의 Field(default=1)이 빈칸을 채웠어요. 고객 쪽 화면을 만들 때 한 개짜리 주문은 qty를 빼고 보내도 된다는 뜻이에요. 반대로 productId는 기본값이 없어서 빼면 422예요." + CURLN)

o = [sec("x_many")] + head(P8, "--json으로 주문 셋을 연달아 넣고, 목록을 봐요")
tm = multi(96, 196, 1728, [("x_many", 0), ("x_many", 1), ("x_many", 2), ("x_many", 3)], 24)
o.append(tm.html())
o.append(tm.under(1, 0, "--json", REQ))
o.append(tag(tm.xs(0, tm.lines[0][1]) + 40, tm.y(0), "2강의 줄여 쓰기: -X POST, -H 둘, -d", lt(REQ), 1, 24))
il = len(tm.lines) - 1
o.append(tm.lsp(2, tm.find('[{"id":1'), len(tm.lines) - tm.find('[{"id":1'), SRV))
o.append(lspot_off(3))
ts = sterm(96, tm.top + tm.h + 26, 1728, sum((slog("x_many", k) for k in range(4)), []), 22, "서버 터미널 · uv run fastapi dev", fade(3))
o.append(ts.html())
W("x_many", o, "점심시간처럼 주문이 몰리는 장면이에요. 2강에서 배운 --json을 쓰면 -X POST, Content-Type과 Accept 헤더, -d를 한 번에 적을 수 있어요. 스프링노트 2개, 필통은 잔 수 없이, 가위 3개를 차례로 넣어요. 번호가 1, 2, 3으로 붙고, 필통은 기본값 1개예요. GET /orders로 세 주문이 모두 보여요. 서버 터미널에도 POST 세 줄과 GET 한 줄이 찍혀요." + CURLN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
PW = "정리"

o = [sec("trouble")] + head(PW, "막히면 이 표에서 찾아요")
cols = [("메시지", 640), ("원인", 560), ("해결", 528)]
TRB = [('404 {"detail":"Not Found"}', "POST /orders 길을 안 만들었어요", '@app.post("/orders")를 더해요'),
       ('"loc":["query","productId"]', "매개변수를 모델이 아닌 int로 적었어요", "order: OrderIn으로 받아요"),
       ('"missing" · ["body","product_id"]', "본문에 칸이 없거나 이름이 달라요", "JSON 이름 그대로 productId"),
       ('"int_parsing"', '숫자 칸에 "두 개" 같은 글자', "따옴표 없는 숫자로 보내요"),
       ('"less_than_equal" · "greater_than_equal"', "qty가 1~10 밖이에요", "Field의 범위 안으로"),
       ('"json_invalid"', "작은따옴표, 끝 쉼표", "안은 큰따옴표, 바깥은 작은따옴표"),
       ('"model_attributes_type"', "Content-Type 헤더를 빠뜨렸어요", '-H "Content-Type: …"이나 --json'),
       ("500 · 'OrderIn' object is not subscriptable", 'order["productId"]로 꺼냈어요', "order.productId로 꺼내요"),
       ("GET /orders가 []", "저장이나 Ctrl+C로 서버가 다시 켜졌어요", "메모리라 그래요. 8강에서 DB에 저장")]
o.append(table(96, 190, 1728, cols, [[e(c) for c in r_] for r_ in TRB], 22, 78, colors={(r_, 0): RED for r_ in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 422는 type 이름으로 찾고, loc로 어느 칸인지 봐요. 422는 고객 본문을 고치는 일이고, 500은 서버 코드를 고치는 일이에요. 마지막 줄은 오류가 아니라 지금 서버가 주문을 메모리에만 두기 때문이에요.")

o = [sec("recap")] + head(PW, "오늘 배운 것을 언제 쓰나요")
RCP = [("새로 만들 내용을 받아요", "@app.post", '@app.post("/orders")', REQ),
       ("본문의 모양을 정해요", "BaseModel", "class OrderIn(BaseModel):", MDL),
       ("함수에서 본문을 받아요", "모델 타입 매개변수", "def create_order(order: OrderIn):", MDL),
       ("칸을 꺼내요", "점", "order.productId", SRV),
       ("빼도 되는 칸, 범위", "Field", "Field(default=1, ge=1, le=10)", MDL),
       ("왜 막혔는지 봐요", "422의 detail", '"type", "loc", "msg"', RED)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:78px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:470px;font-size:28px;color:{INK}", e(when)) + p(f"width:380px;font-size:26px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:740px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 6강")
         + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "응답 모양과 상태 코드를 정해요. 주문을 만들면 201로 답하고, 없는 상품과 품절 상품은 HTTPException으로 거절해요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 새로 만들 내용을 받을 때는 @app.post예요. 본문의 모양은 BaseModel을 물려받은 클래스로 적고, 칸 이름은 JSON 이름 그대로 써요. 함수 매개변수의 타입을 그 클래스로 적으면 본문이 객체로 들어오고, 칸은 점으로 꺼내요. 빼도 되는 칸과 범위는 Field로 정해요. 막히면 422의 detail에서 type과 loc를 읽어요. 다음 6강에서는 응답 쪽을 다듬어요. 주문을 만들면 201로 답하고, 오늘 구멍으로 남은 없는 상품과 품절 상품을 거절해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", BODY, "왜 본문으로 받나요", "why", "big"), ("Code", MDL, "BaseModel로 본문 받기", "model", "get_orders"),
         ("Settings", MDL, "기본값과 Field", "default", "field_run"), ("Warning", RED, "422 읽기", "r422", "conv"),
         ("Search", RESP, "/docs에서 본문 보기", "docs", "schema"), ("Link", CLI, "fetch와 앞 강의 비교", "fetch", "cmp_manual"),
         ("Activity", OR, "오류와 함정", "e_bracket", "e_200"), ("Star", TEAL, "실제 상황", "x_americano", "x_many")]
want = ["cover", "toc", "why", "why_q", "why_q2", "addr", "big", "model", "name", "post_route", "first_run", "dot", "get_orders",
        "default", "hole_qty", "field", "field_run", "r422", "e_types", "e_ctype", "conv", "docs", "schema",
        "fetch", "fetch422", "cmp_param", "cmp_manual", "e_bracket", "e_reload", "e_holes", "e_200",
        "x_americano", "x_default", "x_many", "trouble", "recap"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
SECTIONS.clear()
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("recap", 0)}쪽은 막힐 때 찾는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f_:
    f_.write("\n".join(t) + "\n<aside>" + e("1파트는 2강의 주문 요청이 우리 서버에서 404로 막히는 장면에서 시작해, 쿼리로 받아 보고 본문으로 받아야 하는 까닭을 봐요. 2파트는 BaseModel로 본문 모양을 적고 @app.post로 주문을 받아요. 3파트는 기본값과 Field로 잔 수를 다듬어요. 4파트는 422 본문을 읽어요. 5파트는 /docs에 생긴 본문 칸과 스키마, 6파트는 fetch와 4강·1강과의 비교예요. 7파트는 오류와 함정, 8파트는 실제 상황이에요. 이 장의 버전과 출력 방식은 장마다 노트 맨 아래에 적었어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "POST와 Pydantic으로 주문 받기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f_:
    json.dump(deck, f_, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
