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

o = [sec("r422")] + head(P4, "detail에 막힌 위치와 이유가 적혀 있어요")
tc = cterm(96, 196, 1728, "e422", 0, 20)
o.append(tc.html())
i_s = tc.find("422")
o.append(tc.box(1, i_s, "422 Unprocessable Content", RED))
det = json.loads(body_of("e422", 0))
cd = Card(96, tc.top + tc.h + 24, 900, mini_json(det), 23, "같은 응답을 줄을 나눠 적은 것", RED, rise(2))
o.append(cd.html())
TAGS = [('"type"', "이유: missing, 필드가 없어요", RED), ('"loc"', "위치: body 안의 productId", OR), ('"msg"', "사람이 읽을 설명", SUB), ('"input"', "모델이 받은 본문 전체", BODY)]
for k, (nd, t_, c) in enumerate(TAGS):
    i_ = cd.find(nd)
    o.append(cd.mark(3 + k, i_, cd.lines[i_].strip().rstrip(","), c, 0, 0.18))
    o.append(tag(1040, cd.y(i_), t_, c, 3 + k, 28, mono=False))
W("r422", o, "productId를 빼고 보내면 422 Unprocessable Content가 와요. 서버가 요청을 받기는 했지만 내용을 처리할 수 없다는 뜻이에요. 응답이 한 줄로 길게 와서 아래에 줄을 나눠 적었어요. detail은 리스트이고, 막힌 필드마다 항목이 하나씩 들어 있어요. type은 막힌 이유이고 missing은 필드가 없다는 뜻이에요. loc는 위치예요. 4강에서는 첫 번째 값이 path나 query였는데 이번에는 body라서 본문에서 막혔다는 걸 알 수 있어요. msg는 사람이 읽을 설명이고 input은 모델이 받은 값이에요. 필드 자체가 없을 때는 본문 전체가 input에 들어 있어요. 오류를 고칠 때는 type과 loc부터 읽으세요.")

o = [sec("e_types")] + head(P4, "int_parsing과 json_invalid 구분하기")
t1 = cterm(96, 196, 1728, "e422", 1, 26, "터미널 · 수량을 글자로 보냈을 때", lh=1.6)
o.append(t1.html())
o.append(t1.under(1, 0, '"두 개"', BODY))
i_ = t1.find('"int_parsing"')
o.append(t1.box(1, i_, '"int_parsing"', RED))
o.append(note(96, t1.top + t1.h + 12, 1728, "int_parsing: 정수 필드에 정수로 바꿀 수 없는 글자를 보냈어요", RED, 26, fade(1)))
t2 = cterm(96, t1.top + t1.h + 76, 1728, "e422", 2, 26, "터미널 · 본문에 작은따옴표를 썼을 때", fade(2), lh=1.6)
o.append(t2.html())
o.append(t2.under(2, 0, "\"{'productId': 1, 'qty': 2}\"", BODY))
i_ = t2.find('"json_invalid"')
o.append(t2.box(3, i_, '"json_invalid"', RED))
o.append(note(96, t2.top + t2.h + 12, 1728, "json_invalid: JSON 문법이 틀려서 필드 검사는 시작하지 못했어요", RED, 26, fade(3)))
o.append(caption(t2.top + t2.h + 90, "앞에서 본 missing, less_than_equal과 함께 자주 만나는 type이에요", 4, SUB, 28))
W("e_types", o, "위쪽 요청은 qty에 두 개라는 글자를 보냈어요. type은 int_parsing이고 loc는 body와 qty예요. 보낸 글자는 input에 그대로 들어 있어요. qty를 숫자로 고쳐서 보내면 돼요. 아래쪽 요청은 본문에 작은따옴표를 썼어요. 2강 연습 서버에서는 400을 받았던 요청이에요. FastAPI의 type은 json_invalid예요. JSON을 읽는 단계에서 막혀서 필드는 검사하지 않았어요. ctx의 error는 이름을 큰따옴표로 감싸야 한다는 뜻이고, 1강에서 json.loads가 낸 JSONDecodeError의 문구와 같아요. loc의 1은 문제가 된 글자의 위치예요. 0부터 세니 여는 중괄호 바로 다음의 작은따옴표를 가리켜요.")

o = [sec("e_ctype")] + head(P4, "Content-Type이 없으면 FastAPI는 422로 응답해요")
t1 = cterm(96, 196, 1728, "e422", 3, 25, "터미널 · 우리 서버 (FastAPI)", keep=drop_headers, lh=1.6)
o.append(t1.html())
o.append(t1.box(1, t1.find("422"), "422 Unprocessable Content", RED))
i_ = t1.find('"model_attributes_type"')
o.append(t1.box(2, i_, '"model_attributes_type"', RED))
o.append(tag(t1.xs(0, t1.lines[0][1]) + 30, t1.y(0), "-H 없이 -d만 적었어요", lt(REQ), 1, 26))
f = F130["no_ctype"]
t2 = raw_term(96, t1.top + t1.h + 40, 1728, f["cmd"], f["out"], 25, "터미널 · 2강 연습 서버 (shop_server.py)", fade(3), keep=drop_headers, lh=1.6)
o.append(t2.html())
o.append(t2.box(3, t2.find("415"), "415 Unsupported Media Type", RED))
o.append(caption(t2.top + t2.h + 40, "상태 코드는 달라도 원인은 같아요. -H \"Content-Type: application/json\"을 추가해요", 4, size=30))
W("e_ctype", o, "curl에서 -H를 빼고 -d만 적으면 Content-Type이 JSON으로 설정되지 않아요. 2강 연습 서버는 이 요청에 415 Unsupported Media Type으로 응답했는데 FastAPI는 422로 응답해요. Content-Type이 JSON이 아니면 FastAPI는 본문을 JSON으로 읽지 않고 문자열 그대로 모델에 넘겨요. 문자열에서는 필드를 꺼낼 수 없어서 type이 model_attributes_type이 되고, input에는 보낸 문자열 전체가 들어가요. 헤더를 추가하거나 2강에서 배운 --json으로 보내면 돼요. 아래 화면은 2강에서 연습 서버를 실행해 얻은 실제 출력이에요.")

o = [sec("conv")] + head(P4, "문자열 \"2\"는 정수 2로 바꿔서 저장해요")
tm = multi(96, 196, 1728, [("e422", 4), ("e422", 5)], 26, "터미널 · 우리 서버 (FastAPI)", lh=1.7)
o.append(tm.html())
o.append(tm.under(1, 0, '"qty": "2"', BODY))
i_ = tm.find('"qty":2')
o.append(tm.box(2, i_, '"qty":2', SRV))
o.append(tag(tm.xs(i_, tm.lines[i_][1]) + 30, tm.y(i_), "따옴표 없는 정수 2로 저장됐어요", lt(SRV), 2, 26))
f = F130["qty_str"]
t2 = raw_term(96, tm.top + tm.h + 40, 1728, f["cmd"], f["out"], 25, "터미널 · 2강 연습 서버 (shop_server.py)", fade(3), keep=drop_headers, lh=1.6)
o.append(t2.html())
o.append(t2.box(3, t2.find("400"), "400 Bad Request", RED))
o.append(caption(t2.top + t2.h + 40, "Pydantic은 정수로 바꿀 수 있는 문자열은 바꿔서 받고, \"두 개\"처럼 못 바꾸면 422로 막아요", 4, size=30))
W("conv", o, "qty를 따옴표로 감싸 문자열 2로 보내요. 우리 서버는 200으로 받고, 목록을 조회하면 qty가 따옴표 없는 정수 2로 저장돼 있어요. Pydantic은 값을 검사하면서 필드의 타입으로 바꿀 수 있는 값은 바꿔요. 두 개처럼 정수로 바꿀 수 없는 문자열만 int_parsing으로 막아요. 그래서 함수 안에서 order.qty는 늘 정수예요. 2강 연습 서버는 같은 요청을 400으로 막았어요. 아래 화면은 2강의 실제 출력이고 헤더 줄은 생략했어요.")

# =====================================================================================================================
# Part 5: /docs
# =====================================================================================================================
P5 = "5. /docs에서 본문 보기"

OA = RES["openapi"]
o = [sec("docs")] + head(P5, "/docs의 POST /orders에 요청 본문이 나와요")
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
o.append(tag(1310, 797, "OrderIn에서 만든 예시 본문", MDL, 1, 28, mono=False))
o.append(note(1340, 839, 484, "productId는 정수라서 0, qty는 기본값 1", SUB, 24, fade(1)))
o.append(tag(1310, 667, "Try it out으로 값을 고쳐 보내요", REQ, 2, 28, mono=False))
o.append(tag(1310, 560, "GET과 POST의 주소가 같아요", SRV, 3, 28, mono=False))
W("docs", o, "브라우저에서 127.0.0.1:8000/docs를 열면 POST /orders와 GET /orders가 추가돼 있어요. POST /orders를 펼치면 Request body에 required 표시가 있고 예시 본문이 나와요. productId는 정수라서 0, qty는 기본값인 1이에요. 이 예시는 OrderIn에서 만들어져요. Try it out을 누르고 본문을 고친 다음 Execute를 누르면 curl로 보낼 때와 같은 요청이 가고, 422 응답도 여기서 확인할 수 있어요. 이 화면은 캡처한 사진이 아니에요. 실제 서버의 openapi.json에 있는 주소, 요약, 버전으로 Swagger UI의 모양을 다시 그렸고, 예시 값 0과 1은 Swagger UI가 스키마에서 예시를 만드는 규칙에 따라 적었어요.")

o = [sec("schema")] + head(P5, "API 문서도 OrderIn 클래스에서 만들어져요")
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
o.append(note(96, es.top + es.h + 40, 860, "/docs 맨 아래 Schemas에도 같은 내용이 있어요. FastAPI가 클래스를 읽어 이 JSON을 만들고, Swagger UI가 화면에 보여 줘요.", SUB, 26, fade(6)))
o.append(why("검사와 문서가 같은 클래스에서 나와서, le=10을 고치면 문서의 최댓값도 바뀌어요.", 7))
W("schema", o, "/docs 맨 아래에 있는 Schemas의 OrderIn은 서버가 /openapi.json으로 보내는 이 JSON에서 나와요. 같은 색끼리 비교해 보세요. productId: int는 properties의 productId가 되고, 기본값이 없어서 required 목록에도 들어가요. default=1은 default, ge=1은 minimum, le=10은 maximum이 됐어요. 화면을 개발하는 사람은 이 문서를 보고 어떤 본문을 보내야 하는지 확인해요. 2강에서는 API 문서를 표로 직접 정리했는데, FastAPI는 코드에서 문서를 만들어요. 오른쪽은 실제 openapi.json의 일부이고 짧은 필드는 한 줄로 모아 적었어요.")

# =====================================================================================================================
# Part 6: fetch and comparisons
# =====================================================================================================================
P6 = "6. fetch와 앞 강의 비교"

o = [sec("fetch")] + head(P6, "2강의 fetch 코드로 우리 서버에 주문해요")
cl = NR["post"]["code"].rstrip("\n").split("\n")
ef = Ed(96, 196, 1060, cl, fname="main.js", fs=24, start=1, path="web › main.js", lang="JS")
o.append(ef.html())
iM, iH, iB = ef.find("method"), ef.find("headers"), ef.find("body")
o.append(ef.tint(1, iM, 1, REQ, 0.3))
o.append(ef.tint(1, iH, 1, HDR, 0.3))
o.append(ef.tint(1, iB, 1, BODY, 0.3))
tm = Term(1200, 196, 624, wrap([("cmd", "node main.js")] + [("out", l) for l in NR["post"]["out"].split("\n")], 624, 22), 22, "터미널 · Node로 실행", fade(2))
o.append(tm.html())
o.append(tm.mark(2, 1, "200 OK", RESP))
o.append(tm.box(3, 2, "null", OR))
o.append(tag(tm.xs(2, "null") + 26, tm.y(2), "Location이 없어요", lt(OR), 3, 24))
o.append(f'<div{rise(4)} style="position:absolute;left:1200px;top:{tm.top + tm.h + 30}px;width:624px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};padding:20px 24px">'
         + p(f"font-size:22px;font-weight:700;color:{SUB}", "2강 연습 서버의 응답")
         + p(f"margin-top:8px;font-family:{MONO};font-size:24px;font-weight:700;color:{GRAY}", "201 Created")
         + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{GRAY}", "/orders/1")
         + p(f"margin-top:10px;font-size:24px;color:{INK}", "6강에서 상태 코드를 201로 바꿔요") + '</div>')
ts = sterm(96, ef.top + ef.h + 30, 1060, NR["post"]["server"], 20, "서버 터미널", fade(5))
o.append(ts.html())
W("fetch", o, "2강에서 연습 서버에 주문을 보낸 fetch 코드를 고치지 않고 우리 서버에 보내요. method, headers, body는 curl의 -X, -H, -d와 같은 역할을 해요. 응답으로 200 OK와 주문이 와요. 2강 연습 서버와 다른 점은 두 가지예요. 상태 코드가 201 대신 200이고, Location 헤더가 없어서 res.headers.get이 null을 반환해요. 연습 서버는 새 주문의 주소를 Location으로 알려 줬어요. 상태 코드는 6강에서 201로 바꾸고, React와 Next.js 화면에서 이 코드로 주문을 보내는 것은 9강에서 해요." + NODEN)

o = [sec("fetch422")] + head(P6, "fetch로 받은 422는 res.ok로 확인해요")
cl = NR["bad"]["code"].rstrip("\n").split("\n")
eb = Ed(96, 196, 1060, cl, fname="main.js", fs=26, lh=1.7, start=1, path="web › main.js", lang="JS")
o.append(eb.html())
iB = eb.find("body")
x_, y_, w_, h_ = eb.word(iB, "qty: 50")
o.append(tint(1, x_ - 3, y_ + 4, w_ + 6, h_ - 8, RED, 0.35, dark=True))
tm = Term(1200, 196, 624, wrap([("cmd", "node main.js")] + [("out", l) for l in NR["bad"]["out"].split("\n")], 624, 22), 22, "터미널 · Node로 실행", fade(2), None, 1.8)
o.append(tm.html())
o.append(tm.box(2, 1, "422 false", RED))
o.append(eb.tint(3, eb.find("data.detail"), 1, RED, 0.25))
o.append(tm.mark(3, 2, tm.lines[2][1], RED, 0, 0.25))
o.append(note(1200, tm.top + tm.h + 30, 624, "React 14강처럼 res.ok로 성공과 실패를 나누고, 실패하면 detail[0].msg에서 이유를 읽어요.", INK, 26, fade(4)))
W("fetch422", o, "이번에는 qty 50을 fetch로 보내요. 2강에서 본 것처럼 fetch는 서버가 응답하기만 하면 상태 코드가 422여도 오류를 던지지 않아요. res.status는 422이고 res.ok는 false예요. 본문은 curl로 받은 것과 같아서 data.detail[0].msg로 첫 번째 이유를 꺼내요. React 14강에서 res.ok를 확인하고 throw했던 것처럼 처리하면 돼요. msg는 영어 문장이니, 사용자에게 보여 줄 때는 type을 보고 한국어 안내 문구를 고르는 편이 좋아요.")

o = [sec("cmp_param")] + head(P6, "경로, 쿼리, 본문을 고르는 기준")
pr = [row("params", 0)["out"], row("params", 1)["out"]]
loc_p = json.dumps(json.loads(clean(pr[0]))["detail"][0]["loc"], ensure_ascii=False)
loc_q = json.dumps(json.loads(clean(pr[1]))["detail"][0]["loc"], ensure_ascii=False)
loc_b = json.dumps(json.loads(body_of("e422", 0))["detail"][0]["loc"], ensure_ascii=False)
cols = [("값의 위치", 170), ("요청", 390), ("함수 매개변수", 480), ("422의 loc", 380), ("쓰는 경우", 308)]
CR = [("경로 (4강)", "GET /products/2", "product_id: int", loc_p, "하나를 가리킬 때"),
      ("쿼리 (4강)", "/products?maxPrice=5000", "maxPrice: int | None = None", loc_q, "조건으로 거를 때"),
      ("본문 (5강)", "POST /orders + JSON", "order: OrderIn", loc_b, "새로 만들 때")]
colors = {(2, 0): BODY, (2, 2): MDL}
o.append(table(96, 210, 1728, cols, [[e(c) for c in r_] for r_ in CR], 26, 150, attrs=STAGGER(1, 110), colors=colors, mono_cols=(1, 2, 3)))
o.append(caption(840, "주소의 중괄호 이름과 같은 매개변수는 경로, int처럼 값이 하나인 타입은 쿼리, 모델은 본문에서 읽어요", 2, SUB, 28))
W("cmp_param", o, "상품 2번처럼 하나를 가리킬 때는 경로, 5,000원 이하처럼 조건으로 거를 때는 쿼리, 새 주문처럼 만들 내용을 보낼 때는 본문을 써요. FastAPI는 주소의 중괄호와 이름이 같은 매개변수를 경로에서 읽어요. 나머지 가운데 int처럼 값이 하나인 타입은 쿼리에서, BaseModel을 상속한 클래스는 본문에서 읽어요. 422가 오면 loc의 첫 번째 값인 path, query, body로 어느 쪽을 고칠지 구분해요. 표에 있는 loc는 products/abc, maxPrice=abc, productId를 뺀 본문을 각각 보내서 받은 실제 값이에요.")

ML = RES["manual"]["code"].split("\n")
i_def = next(k for k, l in enumerate(ML) if l.startswith("def check_order"))
i_ret = next(k for k, l in enumerate(ML) if l.strip().startswith("return {"))
NMAN = i_ret - i_def + 1
o = [sec("cmp_manual")] + head(P6, f"직접 검사하면 {NMAN}줄, OrderIn은 3줄이에요")
em = Ed(96, 196, 980, ML[:i_ret + 1], fname="check_manual.py", fs=20, start=1, path="shop-api › check_manual.py", lang="PY")
o.append(em.html())
o.append(p(f"position:absolute;left:{96 + 980 - 220}px;top:{196 + 70}px;padding:6px 16px;border-radius:10px;background:#3A3A3A;font-size:22px;font-weight:700;color:#E3B341", "참고, 읽기만"))
o.append(em.lsp(1, i_def, NMAN, GRAY))
o.append(lspot_off(2))
e3 = ed(1120, 196, 704, "final", 16, 18, 22, attrs=fade(2))
o.append(e3.html())
mo = RES["manual"]["out"].split("\n")
tm = Term(1120, e3.top + e3.h + 30, 704, [("cmd", "uv run python check_manual.py")] + [("out", l) for l in mo], 21, "터미널 · 직접 작성한 검사 (참고)", fade(3))
o.append(tm.html())
o.append(note(1120, tm.top + tm.h + 22, 704, "OrderIn도 여섯 본문의 통과와 실패가 똑같아요. 실패하면 type과 loc까지 알려 줘요.", INK, 25, fade(4)))
W("cmp_manual", o, "모델 없이 1강에서 배운 문법만으로 같은 검사를 작성한 코드예요. json.loads로 본문을 읽고, 필드가 있는지, 정수인지, 1부터 10까지인지 if로 하나씩 확인해요. 함수만 " + str(NMAN) + "줄이에요. 오른쪽 터미널은 이 함수에 본문 여섯 개를 넣은 결과이고, 통과와 실패가 OrderIn을 썼을 때와 같아요. 직접 작성하면 필드가 늘 때마다 if도 늘고, 처음 걸린 오류 하나만 알려 줘요. 모델은 필드마다 한 줄이면 되고 막힌 필드를 모두 detail에 담아 줘요. 비교하려고 만든 코드라 따라 입력하지 않아도 돼요.")

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
P7 = "7. 오류와 함정"

o = [sec("e_bracket")] + head(P7, "order[\"productId\"]로 꺼내면 500 오류가 나요")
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
rows = [(logkind(l), l) for l in log[:3]] + [("dim", f"  … (FastAPI와 라이브러리 코드 {cut}줄 생략)")] + [(logkind(l) if not l.startswith("TypeError") else "elog", l) for l in log[i_main:]]
ts = Term(96, max(ek.top + ek.h, tc.top + tc.h) + 30, 1728, wrap(rows, 1728, 22), 22, "서버 터미널 · uv run fastapi dev", fade(2))
o.append(ts.html())
i_t = ts.find("TypeError")
o.append(ts.box(3, i_t, ts.lines[i_t][1], RED))
o.append(ts.box(3, ts.find("main.py"), "line " + str(lb), OR))
o.append(caption(ts.top + ts.h + 34, "order는 OrderIn 객체라서 값을 점으로 꺼내요. order.productId로 고치면 200이 와요", 4, size=30))
W("e_bracket", o, "딕셔너리를 쓰던 습관대로 order[\"productId\"]로 꺼낸 코드예요. 저장할 때는 오류가 없다가 주문을 보내면 500 Internal Server Error가 와요. 응답에는 이유가 나오지 않으니 서버 터미널을 봐야 해요. Traceback은 1강에서처럼 맨 아래부터 읽어요. TypeError: 'OrderIn' object is not subscriptable은 OrderIn 객체에 대괄호를 쓸 수 없다는 뜻이고, 바로 위에 main.py의 " + str(lb) + "번째 줄이 나와요. 422가 오면 보낸 본문을 고치고, 500이 오면 서버 코드를 고쳐요. 실제 Traceback은 " + str(len(log) - 1) + "줄이라 FastAPI와 라이브러리의 코드가 나온 가운데 줄을 생략했고, 응답의 헤더 줄도 생략했어요.")

o = [sec("e_reload")] + head(P7, "main.py를 저장하면 받은 주문이 사라져요")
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
o.append(caption(max(ts.top + ts.h, tc.top + tc.h) + 40, "orders는 메모리에만 있어서 서버가 다시 시작하면 빈 리스트가 돼요. 8강에서 PostgreSQL에 저장해요", 4, size=28))
W("e_reload", o, "주문을 하나 넣고 목록을 조회하면 그 주문이 들어 있어요. 이 상태에서 main.py를 저장해 봐요. 코드를 고치지 않고 저장만 해도 서버 터미널에 WatchFiles detected changes in 'main.py'. Reloading이 나오고 서버가 다시 시작해요. fastapi dev는 파일이 저장될 때마다 서버를 다시 시작하기 때문이에요. 다시 조회하면 빈 리스트예요. 서버가 시작하면서 orders = []를 다시 실행했어요. Ctrl+C로 종료하고 다시 실행해도 마찬가지예요. 실습하면서 코드를 고치면 주문이 사라지니 필요할 때 다시 넣으세요. 8강에서 PostgreSQL에 저장하면 서버를 다시 시작해도 남아요. 이 화면은 스크립트로 같은 내용의 파일을 다시 저장해서 얻었어요.")

o = [sec("e_holes")] + head(P7, "없는 99번 상품과 품절인 볼펜도 주문돼요")
tm = multi(96, 196, 1728, [("holes", 0), ("holes", 1), ("holes", 2)], 26, "터미널 · 주문 보내기", lh=1.7)
o.append(tm.html())
o.append(tm.box(1, tm.find('{"id":1,"productId":99'), '"productId":99', RED))
o.append(tm.box(2, tm.find('{"id":2,"productId":2'), '"productId":2', RED))
t2 = multi(96, tm.top + tm.h + 30, 1728, [("holes", 3), ("holes", 4)], 26, "터미널 · 상품 확인하기", fade(3), lh=1.7)
o.append(t2.html())
o.append(t2.mark(3, 1, t2.lines[1][1], RED, 0, 0.25))
o.append(t2.box(4, 3, '"soldOut":true', RED))
o.append(caption(t2.top + t2.h + 40, "OrderIn은 필드, 타입, 범위만 검사해요. 상품이 있는지와 품절인지는 6강에서 products를 조회해 확인해요", 5, size=28))
W("e_holes", o, "productId 99와 2는 모두 정수라서 모델의 검사를 통과하고 주문 목록에 저장돼요. 하지만 4강에서 만든 상품 조회로 확인하면 99번은 없는 상품이고, 2번 볼펜은 soldOut이 true예요. OrderIn에는 상품 목록에 관한 규칙이 없어서 이런 주문을 막지 못해요. 상품이 있는지, 품절인지는 함수 안에서 products를 조회해서 확인해야 해요. 이런 주문을 상태 코드와 함께 거절하는 방법은 6강에서 배워요.")

o = [sec("e_200")] + head(P7, "새 주문을 만들어도 상태 코드는 200이에요")
t1 = cterm(96, 196, 840, "a", 0, 24, "터미널 · 우리 서버 (FastAPI)", lh=1.85)
o.append(t1.html())
o.append(t1.box(1, t1.find("200 OK"), "200 OK", OR))
f = F130["post201"]
t2 = raw_term(984, 196, 840, f["cmd"], f["out"], 24, "터미널 · 2강 연습 서버", fade(2), lh=1.85)
o.append(t2.html())
o.append(t2.box(2, t2.find("201 Created"), "201 Created", RESP))
o.append(t2.box(2, t2.find("Location"), "Location: /orders/1", RESP))
o.append(caption(max(t1.top + t1.h, t2.top + t2.h) + 40, "상태 코드를 따로 정하지 않으면 FastAPI는 성공한 요청에 200으로 응답해요. 6강에서 201로 바꿔요", 3, size=28))
W("e_200", o, "2강에서는 POST로 새 데이터를 만들면 201 Created와 Location 헤더로 응답한다고 배웠어요. 오른쪽 연습 서버의 응답이 그래요. 우리 서버는 200 OK로 응답하고 Location 헤더도 없어요. FastAPI에서는 상태 코드를 따로 정하지 않으면 성공 응답이 200이에요. 주문은 저장됐지만, 200만 보고는 새 주문이 만들어졌는지 단순한 조회였는지 알 수 없어요. 6강에서 상태 코드를 201로 정하고, 응답의 필드를 모델로 정하고, 없는 상품과 품절 상품을 거절해요. 오른쪽 화면은 2강에서 얻은 실제 출력이에요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"

o = [sec("x_americano")] + head(P8, "상품 확인, 주문, 목록 조회를 차례로 보내요")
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
W("x_americano", o, "고객이 스프링노트를 주문하는 과정을 처음부터 따라가요. 먼저 GET /products/1로 상품이 있고 품절이 아닌지 확인해요. 그다음 2개를 주문하면 200 OK와 함께 1번 주문이 와요. 마지막으로 GET /orders를 보내면 그 주문이 목록에 있어요. 서버 터미널에는 세 요청이 차례로 남아요. 지금은 요청을 보내는 쪽에서 상품을 확인했지만, 6강부터는 서버가 주문을 받을 때 확인해요.")

o = [sec("x_default")] + head(P8, "qty를 뺀 주문과 1로 적은 주문은 결과가 같아요")
tm = multi(96, 196, 1728, [("x_default", 0), ("x_default", 1), ("x_default", 2)], 27, lh=2.3)
o.append(tm.html())
o.append(tm.under(1, 0, "-d '{\"productId\": 4}'", BODY))
o.append(tm.under(1, tm.find('"qty": 1}'), "-d '{\"productId\": 4, \"qty\": 1}'", BODY))
ig = len(tm.lines) - 1
o.append(tm.box(2, tm.find('"qty":1'), '"qty":1', SRV))
o.append(tm.box(2, tm.find('"qty":1', 1), '"qty":1', SRV))
o.append(caption(tm.top + tm.h + 50, "qty에 기본값이 있어서 생략해도 돼요. React 앱에서도 한 개를 주문할 때는 qty 없이 보내도 돼요", 3, size=30))
W("x_default", o, "가위 한 개를 두 번 주문해요. 첫 번째 요청에는 productId만 있고, 두 번째 요청에는 qty 1도 있어요. 두 주문 모두 qty가 1로 저장돼요. 첫 번째 주문의 수량은 3파트에서 정한 Field(default=1)의 값이에요. 반대로 productId는 기본값이 없어서 빼면 422가 와요.")

o = [sec("x_many")] + head(P8, "--json으로 주문 세 건을 이어서 보내요")
tm = multi(96, 196, 1728, [("x_many", 0), ("x_many", 1), ("x_many", 2), ("x_many", 3)], 24)
o.append(tm.html())
o.append(tm.under(1, 0, "--json", REQ))
o.append(tag(tm.xs(0, tm.lines[0][1]) + 40, tm.y(0), "-X POST, 헤더 두 개, -d를 대신해요", lt(REQ), 1, 24))
il = len(tm.lines) - 1
o.append(tm.lsp(2, tm.find('[{"id":1'), len(tm.lines) - tm.find('[{"id":1'), SRV))
o.append(lspot_off(3))
ts = sterm(96, tm.top + tm.h + 26, 1728, sum((slog("x_many", k) for k in range(4)), []), 22, "서버 터미널 · uv run fastapi dev", fade(3))
o.append(ts.html())
W("x_many", o, "주문이 연달아 들어오는 상황이에요. 2강에서 배운 --json을 쓰면 -X POST, Content-Type과 Accept 헤더, -d를 옵션 하나로 줄여요. 스프링노트 2개, 수량을 뺀 필통, 가위 3개를 차례로 주문해요. id는 1, 2, 3으로 늘고 필통의 수량은 기본값인 1이에요. GET /orders에서 세 주문을 모두 확인해요. 서버 터미널에는 POST 세 줄과 GET 한 줄이 남아요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
PW = "정리"

o = [sec("trouble")] + head(PW, "오류 메시지로 원인 찾기")
cols = [("메시지", 640), ("원인", 560), ("해결", 528)]
TRB = [('404 {"detail":"Not Found"}', "POST /orders를 받는 함수가 없어요", '@app.post("/orders")를 추가해요'),
       ('"loc":["query","productId"]', "매개변수 타입을 int로 적었어요", "order: OrderIn으로 받아요"),
       ('"missing" · ["body","product_id"]', "본문에 필드가 없거나 이름이 달라요", "두 곳 모두 productId로 적어요"),
       ('"int_parsing"', '정수 필드에 "두 개"를 보냈어요', "2처럼 숫자로 보내요"),
       ('"less_than_equal" · "greater_than_equal"', "qty가 1~10을 벗어났어요", "범위 안의 수량을 보내요"),
       ('"json_invalid"', "작은따옴표나 끝 쉼표를 썼어요", "JSON은 큰따옴표, 바깥은 작은따옴표"),
       ('"model_attributes_type"', "Content-Type 헤더를 빠뜨렸어요", '-H "Content-Type: …"이나 --json'),
       ("500 · 'OrderIn' object is not subscriptable", 'order["productId"]로 꺼냈어요', "order.productId로 꺼내요"),
       ("GET /orders가 []", "파일을 저장해 서버가 다시 시작했어요", "주문을 다시 넣어요. 8강에서 DB에 저장")]
o.append(table(96, 190, 1728, cols, [[e(c) for c in r_] for r_ in TRB], 22, 78, colors={(r_, 0): RED for r_ in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "이번 강의에서 나온 오류를 모았어요. 422는 type으로 찾고 loc로 어느 필드인지 확인해요. 422가 오면 보낸 본문을, 500이 오면 서버 코드를 먼저 봐요. 마지막 줄은 오류는 아니지만, 주문을 메모리에만 저장하고 있어서 생기는 일이에요.")

o = [sec("recap")] + head(PW, "하려는 일과 쓰는 코드")
RCP = [("POST 요청 받기", "@app.post", '@app.post("/orders")', REQ),
       ("본문의 필드 정하기", "BaseModel", "class OrderIn(BaseModel):", MDL),
       ("함수에서 본문 받기", "모델 타입 매개변수", "def create_order(order: OrderIn):", MDL),
       ("받은 값 꺼내기", "점(.)", "order.productId", SRV),
       ("기본값과 범위 정하기", "Field", "Field(default=1, ge=1, le=10)", MDL),
       ("요청이 막힌 이유 찾기", "422의 detail", '"type", "loc", "msg"', RED)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:78px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:470px;font-size:28px;color:{INK}", e(when)) + p(f"width:380px;font-size:26px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:740px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 6강")
         + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "주문을 만들면 201로 응답하고, 없는 상품과 품절 상품은 HTTPException으로 거절해요. 응답의 필드도 모델로 정해요.") + '</div>')
W("recap", o, "@app.post로 새 주문을 받고, BaseModel을 상속한 클래스로 본문의 필드를 정했어요. 필드 이름은 JSON과 똑같이 적어요. 매개변수 타입을 이 클래스로 적으면 본문이 객체로 들어오고, 값은 점으로 꺼내요. 생략할 수 있는 값과 범위는 Field로 정하고, 422가 오면 detail에서 type과 loc를 읽어요. 다음 6강에서는 상태 코드를 201로 바꾸고, 이번에 막지 못한 없는 상품과 품절 상품 주문을 거절해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", BODY, "본문으로 받는 이유", "why", "big"), ("Code", MDL, "BaseModel로 본문 받기", "model", "get_orders"),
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("recap", 0)}쪽에 오류 메시지 표와 정리가 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f_:
    f_.write("\n".join(t) + "\n<aside>" + e("1파트에서는 2강의 주문 요청이 우리 서버에서 404로 막히는 것을 보고, 쿼리로 받는 방법과 본문으로 받는 방법을 비교해요. 2파트에서 BaseModel과 @app.post로 주문을 받는 코드를 완성하고, 3파트에서 수량의 기본값과 범위를 정해요. 4파트에서는 422 응답을 읽어요. 5파트에서 /docs에 나온 본문과 스키마를 확인하고, 6파트에서 fetch로 주문을 보내고 4강, 1강에서 쓴 방법과 비교해요. 7파트에는 자주 하는 실수와 모델이 막지 못하는 주문이 있고, 8파트에서는 주문 과정을 처음부터 끝까지 따라가요. 출력을 얻은 환경은 3쪽과 24쪽 노트에 적었어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "POST와 Pydantic으로 주문 받기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f_:
    json.dump(deck, f_, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
