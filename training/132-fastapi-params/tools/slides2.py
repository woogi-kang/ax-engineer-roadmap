# Slides of FastAPI 4강, part 5 to the cheatsheet, then the toc and deck.json. Run through gen.py after slides.py.

QN = lno("s132", '@app.get("/products")')      # 18 in the end code

# =====================================================================================================================
# Part 5: the query parameter
# =====================================================================================================================
P5 = "5. 쿼리 매개변수"

o = [sec("query_code")] + head(P5, "주소에 없는 매개변수는 쿼리에서 꺼내요")
eq = ed(96, 196, 1180, "s132", QN, PATHN + 1, 32)
o.append(eq.html())
o.append(eq.under(1, 0, '"/products"', QRYC))
o.append(T(eq.left + eq.w + 24, eq.cy(0), "주소에 maxPrice 칸이 없어요", QRYC, 1, 26))
o.append(eq.boxw(1, 1, "maxPrice", QRYC))
o.append(T(eq.left + eq.w + 24, eq.cy(1), "그래서 쿼리에서 꺼내요", QRYC, 1, 26))
o.append(eq.under(2, 1, "int | None", HINT))
o.append(eq.under(3, 1, "= None", HINT))
cy_ = eq.top + eq.h + 70
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{cy_}px;width:820px;height:92px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#FFFFFF;border:3px solid {HINT};display:flex;align-items:center;gap:18px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{HINT};white-space:nowrap", "int | None") + p(f"font-size:26px;color:{INK};white-space:nowrap", "숫자이거나 없음 (1강의 X | None)") + '</div>')
o.append(f'<div{rise(3)} style="position:absolute;left:956px;top:{cy_}px;width:868px;height:92px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#FFFFFF;border:3px solid {HINT};display:flex;align-items:center;gap:18px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{HINT};white-space:nowrap", "= None") + p(f"font-size:26px;color:{INK};white-space:nowrap", "기본값이 있으면 안 보내도 돼요") + '</div>')
o.append(eq.tint(4, 7, 2, PATHC, 0.16))
o.append(T(eq.left + eq.w + 24, eq.cy(7), "주소에 있는 이름은 경로에서", PATHC, 4, 26))
o.append(why("주소 모양은 /products 그대로 두고, 조건만 붙였다 뗐다 할 수 있어요.", 5))
W("query_code", o, "이번엔 상품 목록 함수에 매개변수 maxPrice를 더해요. 데코레이터의 주소는 3강 그대로 /products이고 중괄호가 없어요. FastAPI는 주소에 없는 매개변수를 쿼리, 물음표 뒤에서 찾아요. 아래 read_product의 product_id는 주소에 있으니 경로에서 꺼내고요. 이름 하나로 어디서 꺼낼지가 정해져요. 타입 힌트 int | None은 1강에서 본 모양이에요. 숫자이거나 없음이라는 뜻이에요. 뒤의 = None은 파이썬 프로그래밍 9강의 기본값이에요. 기본값이 있으니 고객이 maxPrice를 안 보내도 돼요. 쿼리 이름을 maxPrice처럼 대문자를 섞어 쓴 건 2강 연습 서버와 같은 주소를 받으려고예요. 파이썬 변수는 보통 max_price처럼 쓰지만, 고객이 보내는 이름과 같아야 해서 이렇게 적었어요.")

o = [sec("query_none")] + head(P5, "쿼리를 안 보내면 None, 보내면 숫자가 들어와요")
en = ed(96, 196, 1728, "s132", QN, QN + 4, 34)
o.append(en.html())
o.append(en.lsp(1, 2, 2, QRYC))
o.append(en.lsp(2, 4, 1, QRYC))
o.append(lspot_off(3))
tl = cterm(96, en.top + en.h + 76, 840, "query", "curl localhost:8000/products", 22, attrs=fade(1))
trr = cterm(984, en.top + en.h + 76, 840, "query", 'curl "localhost:8000/products?maxPrice=5000"', 22, attrs=fade(2))
o.append(tl.html())
o.append(trr.html())
o.append(label(96 + 420, en.top + en.h + 40, "maxPrice = None → 4개", QRYC, 1, 26))
o.append(label(984 + 420, en.top + en.h + 40, "maxPrice = 5000 → 3개", QRYC, 2, 26))
o.append(en.boxw(3, 2, "is None", QRYC))
o.append(why("is None은 값이 없는지 물을 때 써요. 0을 보내도 없음으로 착각하지 않아요.", 3))
W("query_none", o, "쿼리를 안 보내고 /products만 부르면 maxPrice에 기본값 None이 들어가요. if maxPrice is None이 참이라 상품 전체를 돌려줘요. 3강과 같은 결과예요. ?maxPrice=5000을 붙이면 FastAPI가 글자 5000을 숫자로 바꿔 maxPrice에 넣어요. 그러면 if를 지나 마지막 줄에서 5000원 이하만 골라요. is None은 None인지 물을 때 쓰는 파이썬 문법이에요. if not maxPrice로 물으면 안 되는 이유가 있어요. 파이썬 프로그래밍 6강에서 0은 False라고 했죠. 실제로 if not maxPrice로 바꾸고 ?maxPrice=0을 보냈더니 상품 넷이 다 왔어요. is None으로 물으면 빈 목록 []이 와요. 0원 이하인 상품은 없으니 이쪽이 맞아요." + ONELINE + CURLN)

o = [sec("query_filter")] + head(P5, "컴프리헨션이 maxPrice 이하인 상품만 골라 담아요")
CODEQ = code_lines("s132")[QN + 3].strip()
fsq = 40
qx = 96 + 40
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:96px;box-sizing:border-box;padding:0 40px;border-radius:14px;background:{ED_BG};display:flex;align-items:center">'
         + p(f"font-family:{MONO};font-size:{fsq}px;white-space:pre", py_line(CODEQ)) + '</div>')
for k, (part, txt, c) in enumerate([("[m", "담을 값", GRAY), ("for m in products", "하나씩 꺼내서", GRAY), ('if m["price"] <= maxPrice', "조건이 맞을 때만", QRYC)]):
    i = CODEQ.index(part)
    x1 = qx + tw(CODEQ[:i], fsq) + (tw("[", fsq) if part == "[m" else 0)
    w_ = tw(part[1:] if part == "[m" else part, fsq)
    o.append(underline(1 + (k == 2), x1, x1 + w_, 286, c if c != GRAY else "#9AA3B2", 4))
    o.append(p(f"position:absolute;left:{x1 + w_ / 2 - 160:.0f}px;top:306px;width:320px;text-align:center;font-size:24px;font-weight:700;color:{c}", txt, fade(1 + (k == 2))))
MP = [("스프링노트", 4500), ("볼펜", 5000), ("필통", 5500), ("가위", 4800)]
for k, (nm, pr) in enumerate(MP):
    ok = pr <= 5000
    x = 96 + k * 440
    col = GR if ok else GRAY
    o.append(f'<div{rise(3)}{DELAY(k * 140)} style="position:absolute;left:{x}px;top:380px;width:408px;height:230px;box-sizing:border-box;padding:22px 28px;border-radius:16px;background:{"#FFFFFF" if ok else "#ECEAE4"};border:3px solid {col};display:flex;flex-direction:column;gap:10px">'
             + p(f"font-size:30px;font-weight:900;color:{INK if ok else GRAY}", nm)
             + p(f"font-family:{MONO};font-size:28px;color:{QRYC if ok else GRAY};white-space:nowrap", f"{pr} &lt;= 5000")
             + p(f"font-size:28px;font-weight:900;color:{col}", "담아요" if ok else "빼요") + '</div>')
t45 = cterm(96, 660, 1728, "query", 'curl "localhost:8000/products?maxPrice=4500"', 26, attrs=fade(4))
o.append(t45.html())
o.append(t45.under(4, 0, "4500", QRYC))
o.append(T(t45.end(1) + 30, t45.y(1), "4500원도 들어가요. <=는 이하예요", lt(QRYC), 4, 26))
o.append(why("컴프리헨션 한 줄이 for, if, append 세 줄을 대신해서, 고른 목록을 바로 돌려줄 수 있어요.", 5))
W("query_filter", o, "마지막 줄은 파이썬 프로그래밍 12강의 리스트 컴프리헨션이에요. products에서 m을 하나씩 꺼내, m의 price가 maxPrice 이하일 때만 m을 새 리스트에 담아요. maxPrice가 5000이면 스프링노트 4500, 볼펜 5000, 가위 4800이 담기고 필통 5500은 빠져요. 볼펜은 품절이지만 가격 조건만 보니까 들어가요. 4500을 보내면 스프링노트 하나만 와요. 작거나 같다(<=)라서 4500원도 들어가요. 카드는 컴프리헨션이 하는 일을 그린 그림이고, 아래 터미널은 실제 결과예요." + CURLN)

o = [sec("query_req")] + head(P5, "기본값을 지우면 필수가 되고, 빼먹으면 422예요")
a = lno("required", '@app.get("/products")')
er = ed(96, 196, 1100, "required", a, a + 2, 30)
o.append(er.html())
o.append(er.under(1, 1, "maxPrice: int", RED))
o.append(T(er.left + 24, er.top + er.h + 34, "= None을 지웠어요. 이제 maxPrice는 꼭 보내야 해요", RED, 1, 26, lead=False))
tq = cterm(96, er.top + er.h + 80, 1100, "required", "curl -i localhost:8000/products", 24)
o.append(tq.html())
o.append(tq.box(2, 1, "422 Unprocessable Content", RED))
ib = tq.find('"type":"missing"')
o.append(tq.box(3, ib, '"type":"missing"', RED))
o.append(tq.box(3, tq.find('"query","maxPrice"'), '["query","maxPrice"]', RED))
o.append(tq.box(3, tq.find('"Field required"'), '"Field required"', RED))
cols = [("매개변수", 290), ("고객이 안 보내면", 294)]
RQ = [[C("maxPrice: int", INK), "422 missing"], [C("= None", HINT) + " 붙임", "None이 들어가요"], [C("= 5000", HINT) + " 붙임", "5000이 들어가요"]]
o.append(table(1240, 196, 584, cols, RQ, 24, 92, attrs=STAGGER(4, 120), colors={(0, 1): RED}))
o.append(note(1240, 196 + 80 + 3 * 92 + 30, 584, "기본값이 있으면 선택, 없으면 필수예요. 파이썬 프로그래밍 9강의 기본값과 같은 규칙이에요.", INK, 26, fade(5)))
W("query_req", o, "기본값 = None을 지우면 어떻게 될까요? 저장하고 ?maxPrice 없이 /products를 불러 봐요. 422가 와요. type이 missing, 빠졌다는 뜻이고, loc은 query의 maxPrice, msg는 Field required, 꼭 있어야 한다는 뜻이에요. input은 보낸 값이 없어서 null이에요. ?maxPrice=5000을 붙이면 잘 와요. 함수의 기본값 규칙과 같아요. 기본값이 있는 매개변수는 안 줘도 되고, 없는 매개변수는 꼭 줘야 해요. 다만 파이썬 함수는 TypeError로 멈추고, FastAPI는 422로 고객에게 알려 줘요. 오른쪽 표의 = 5000 줄은 같은 규칙을 적어 본 거예요. 확인이 끝나면 = None을 다시 붙여요." + ONELINE + CURLN)

o = [sec("query_abc")] + head(P5, "2강과 같은 ?maxPrice=abc에, 400 대신 422가 와요")
r2a = R2["scenes"]["read"][6]
rows2 = [("cmd", r2a["cmd"])] + kinds(clean(r2a["out"]).rstrip("\n"))
t2_ = Term(96, 196, 1728, rows2, fit(rows2, 1728, 23), "터미널 · 2강 연습 서버(shop_server.py)")
o.append(t2_.html())
o.append(t2_.box(1, 1, "400 Bad Request", OR))
o.append(T(t2_.end(len(rows2) - 1) + 30, t2_.y(len(rows2) - 1), "2강: 우리가 짠 오류 문장", lt(OR), 1, 24))
tq = cterm(96, t2_.top + t2_.h + 30, 1728, "query", 'curl -i "localhost:8000/products?maxPrice=abc"', 23, attrs=fade(2))
o.append(tq.html())
o.append(tq.box(2, 1, "422 Unprocessable Content", RED))
il = tq.find('"loc":["query","maxPrice"]')
o.append(tq.box(3, il, '"loc":["query","maxPrice"]', RED))
o.append(T(tq.end(il) + 30, tq.y(il), "첫 칸이 query, 쿼리에서 꺼낸 값", lt(RED), 3, 24))
W("query_abc", o, "2강에서 연습 서버에 ?maxPrice=abc를 보내면 400 Bad Request와 maxPrice는 숫자로 적어 주세요가 왔어요. 연습 서버는 숫자로 바꾸는 코드와 그 문장을 직접 짜 두었어요. 우리 서버에는 그런 코드가 없어요. 힌트 int | None만 적었는데 FastAPI가 422로 막아 줘요. loc의 첫 칸이 이번에는 query예요. 4파트의 경로 422는 path였죠. loc 첫 칸만 봐도 경로가 틀렸는지 쿼리가 틀렸는지 알 수 있어요. 위 터미널은 2강 덱을 만들 때 실제로 실행한 결과예요." + ONELINE + CURLN)

# =====================================================================================================================
# Part 6: path or query, and /docs
# =====================================================================================================================
P6 = "6. 경로와 쿼리 나눠 쓰기"

o = [sec("pvq")] + head(P6, "하나를 가리키면 경로, 고르는 조건이면 쿼리예요")
cols = [("", 300), ("경로 매개변수", 714), ("쿼리 매개변수", 714)]
PQ = [("주소", C("/products/3", PATHC), C("/products?maxPrice=5000", QRYC)),
      ("데코레이터", C('"/products/{product_id}"', PATHC), C('"/products"', QRYC) + " (이름을 안 적어요)"),
      ("함수", C("product_id: int", PATHC), C("maxPrice: int | None = None", QRYC)),
      ("안 보내면", "주소가 달라져서 다른 함수가 받아요", "기본값이 들어가요. 기본값이 없으면 422예요"),
      ("언제", "하나를 가리킬 때 (3번 상품, 7번 주문)", "거르기, 정렬처럼 고르는 조건 (5000원 이하)")]
o.append(table(96, 200, 1728, cols, [list(r) for r in PQ], 27, 108, attrs=STAGGER(1, 110)))
o.append(caption(880, "2강의 REST 주소와 같아요. /orders/7은 경로로, 조건은 ? 뒤에 붙여요", 2, SUB, 28))
W("pvq", o, "둘을 나란히 놓고 언제 무엇을 쓸지 정리해요. 경로 매개변수는 데코레이터 주소에 중괄호로 이름을 적고, 하나를 가리킬 때 써요. 3번 상품, 7번 주문처럼요. 2강에서 REST 주소를 짤 때 /orders/7처럼 하나는 경로에 번호를 넣었던 것과 같아요. 쿼리 매개변수는 주소에 적지 않고 함수에만 적어요. 목록에서 거르거나 정렬하는 것처럼 고르는 조건에 써요. 쿼리는 안 보내도 기본값으로 돌아가요. 경로는 빼면 주소 자체가 달라져서, /products/3에서 3을 빼면 목록 함수가 받아요.")

# /docs, reconstructed from openapi.json
o = [sec("docs")] + head(P6, "/docs에 매개변수 칸이 생겼어요")
API = RES["openapi"]
pm = API["paths"]["/products"]["get"]["parameters"][0]
pp = API["paths"]["/products/{product_id}"]["get"]["parameters"][0]
SW_BLUE, SW_BG = "#61AFFE", "#EBF3FB"


def sw_op(y, path, summary, params, order, open_=True):
    rows = []
    hh = 56
    head_ = (f'<div style="height:{hh}px;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 18px;border-bottom:{"2px solid " + SW_BLUE if open_ else "none"}">'
             + p(f"width:96px;height:40px;border-radius:6px;background:{SW_BLUE};text-align:center;font-family:{SANS};font-size:22px;line-height:40px;font-weight:700;color:#FFFFFF", "GET")
             + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:#3B4151;white-space:nowrap", e(path)) + p(f"font-family:{SANS};font-size:22px;color:#3B4151", e(summary)) + '</div>')
    body = ""
    h = hh
    if open_:
        body += (f'<div style="height:44px;display:flex;align-items:center;padding:0 22px;background:#FFFFFFCC;border-bottom:1px solid #D9DEE5">'
                 + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:#3B4151", "Parameters") + '</div>')
        body += (f'<div style="height:38px;display:flex;flex-direction:row;align-items:center;padding:0 22px;border-bottom:1px solid #D9DEE5">'
                 + p(f"width:340px;font-family:{SANS};font-size:19px;font-weight:700;color:#3B4151", "Name") + p(f"font-family:{SANS};font-size:19px;font-weight:700;color:#3B4151", "Description") + '</div>')
        for nm, req, typ, where in params:
            body += (f'<div style="height:108px;display:flex;flex-direction:row;align-items:center;padding:0 22px">'
                     + f'<div style="width:340px;display:flex;flex-direction:column;gap:2px">'
                     + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:#3B4151;white-space:nowrap", e(nm) + (f'<span style="color:#F93E3E"> *</span><span style="font-size:16px;color:#F93E3E"> required</span>' if req else ""))
                     + p(f"font-family:{MONO};font-size:19px;color:#3B4151;white-space:nowrap", e(typ))
                     + p(f"font-family:{MONO};font-size:19px;font-style:italic;color:#909090;white-space:nowrap", e(f"({where})")) + '</div>'
                     + p(f"height:40px;width:300px;box-sizing:border-box;border:1px solid #D9DEE5;border-radius:4px;background:#FFFFFF;font-family:{SANS};font-size:19px;line-height:38px;padding-left:12px;color:#B0B0B0", e(nm)) + '</div>')
        h = hh + 44 + 38 + 108 * len(params)
    return (f'<div{rise(order) if order else ""} style="position:absolute;left:136px;top:{y}px;width:1648px;height:{h}px;box-sizing:border-box;border:2px solid {SW_BLUE};border-radius:8px;background:{SW_BG};overflow:hidden">'
            + head_ + body + '</div>'), h


typ_m = "{0} | ({0} | {1})".format(*(x["type"] for x in pm["schema"]["anyOf"]))      # what Swagger UI prints for int | None
typ_p = pp["schema"]["type"]
y0 = 196 + 56 + 92
br = [f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:754px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
      f'<div style="height:56px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
      + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
      + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043", "localhost:8000/docs") + '</div>'
      + f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 40px">'
      + p(f"font-family:{SANS};font-size:40px;font-weight:700;color:#3B4151", e(API["info"]["title"]))
      + p(f"padding:2px 10px;border-radius:30px;background:#7D8492;font-family:{SANS};font-size:17px;color:#FFFFFF", e(API["info"]["version"]))
      + p(f"padding:2px 10px;border-radius:30px;background:#89BF04;font-family:{SANS};font-size:17px;color:#FFFFFF", "OAS " + e(API["openapi"][:3])) + '</div></div>']
o += br
h1_, hA = sw_op(y0, "/", "Home", [], None, False)
o.append(h1_)
op2, hB = sw_op(y0 + hA + 14, "/products", "Read Products", [(pm["name"], pm["required"], typ_m, pm["in"])], 1)
o.append(op2)
op3, hC = sw_op(y0 + hA + 14 + hB + 14, "/products/{product_id}", "Read Product", [(pp["name"], pp["required"], typ_p, pp["in"])], 2)
o.append(op3)
ybB = y0 + hA + 14 + 56 + 44 + 38
ybC = y0 + hA + 14 + hB + 14 + 56 + 44 + 38
o.append(T(860, ybB + 54, "(query): 쿼리 칸, 별표가 없어서 선택", QRYC, 1, 26))
o.append(T(860, ybC + 54, "(path): 경로 칸, * required는 꼭 넣어야 해요", PATHC, 2, 26))
o.append(p(f"position:absolute;left:96px;top:970px;width:1728px;font-size:24px;color:{GRAY}", "재구성 그림: 실제 /openapi.json의 parameters를 Swagger UI 모양으로 그렸어요", fade(3)))
W("docs", o, "3강에서 본 /docs를 다시 열어 봐요. 매개변수를 적었더니 칸이 생겼어요. GET /products에는 maxPrice 칸이 있고 (query)라고 적혀 있어요. 별표가 없어서 비워 둬도 돼요. GET /products/{product_id}에는 product_id 칸이 있고 (path), 빨간 별표와 required가 붙어요. 경로 칸은 꼭 채워야 하니까요. 타입 힌트에서 온 integer도 보여요. Try it out을 누르면 이 칸에 값을 넣어 직접 요청을 보낼 수 있어요. 이 장은 서버가 실제로 돌려준 /openapi.json의 parameters(이름, in, required, schema)를 Swagger UI 모양으로 다시 그린 그림이에요. 실제 화면과 글꼴과 간격이 조금 달라요. maxPrice의 integer | (integer | null)은 Swagger UI가 int | None을 적는 모양이에요. 숫자이거나 없음으로 읽어요.")

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
P7 = "7. 자주 나는 오류와 함정"

o = [sec("e_name")] + head(P7, "{id}와 product_id처럼 이름이 다르면, 쿼리로 착각해요")
a = lno("mismatch", '@app.get("/products/{id}")')
em = ed(96, 196, 1100, "mismatch", a, a + 1, 34)
o.append(em.html())
o.append(em.boxw(1, 0, "{id}", RED))
o.append(em.boxw(1, 1, "product_id", RED))
o.append(T(em.end(0) + 30, em.cy(0), "이름이 달라요", lt(RED), 1, 28))
tm = cterm(96, em.top + em.h + 36, 1100, "mismatch", "curl -i localhost:8000/products/3", 26)
o.append(tm.html())
o.append(tm.box(2, 1, "422 Unprocessable Content", RED))
il = tm.find('"loc":["query","product_id"]')
o.append(tm.box(2, il, '"loc":["query","product_id"]', RED))
pmm = RES["openapi_mismatch"]["paths"]["/products/{id}"]["get"]["parameters"][0]
o.append(f'<div{rise(3)} style="position:absolute;left:1240px;top:196px;width:584px;box-sizing:border-box;padding:22px 26px;border-radius:16px;background:#FFFFFF;border:3px solid {RED};display:flex;flex-direction:column;gap:8px">'
         + p(f"font-size:24px;font-weight:700;color:{SUB}", "openapi.json이 본 product_id")
         + "".join(p(f"font-family:{MONO};font-size:26px;color:{RED if k == 'in' else INK};white-space:nowrap", e(f'"{k}": {json.dumps(pmm[k])}')) for k in ("name", "in", "required")) + '</div>')
tf = cterm(1240, 470, 584, "mismatch", "curl localhost:8000/products/3", 22, "터미널 · 이름을 맞춘 뒤", fade(4), nth=1, min_fs=17)
o.append(tf.html())
o.append(p(f"position:absolute;left:1240px;top:{470 + tf.h + 20}px;width:584px;font-size:26px;line-height:1.5;font-weight:700;color:{GR}", "{product_id}로 고치면 필통이 와요", fade(4)))
W("e_name", o, "데코레이터에는 {id}, 매개변수에는 product_id라고 이름을 다르게 적었어요. 서버는 오류 없이 켜져요. 그런데 /products/3을 부르면 422가 와요. loc을 보면 query의 product_id가 빠졌대요. FastAPI는 주소에 없는 이름 product_id를 쿼리 매개변수로 보고, ?product_id=를 기다린 거예요. 주소의 {id} 칸 값 3은 받을 매개변수가 없어서 버려졌어요. openapi.json에도 product_id가 in query로 적혀 있어요. 실제로 ?product_id=3을 붙이면 필통이 오긴 해요. 데코레이터를 {product_id}로 고치면 바로 필통이 와요. 422의 loc에 query가 보이는데 경로 매개변수를 쓰려던 거라면 이름부터 맞춰 봐요." + ONELINE + CURLN)

o = [sec("e_case")] + head(P7, "maxprice처럼 대소문자가 틀리면, 조건이 그냥 무시돼요")
tl = cterm(96, 196, 840, "query", 'curl "localhost:8000/products?maxprice=5000"', 26, "터미널 · 소문자 maxprice")
trr = cterm(984, 196, 840, "query", 'curl "localhost:8000/products?maxPrice=5000"', 26, "터미널 · 대문자 P maxPrice", fade(3))
o.append(tl.html())
o.append(trr.html())
o.append(tl.box(1, 0, "maxprice", RED))
o.append(tl.mark(2, tl.find("필통"), '"name":"필통"', RED, 0, 0.35))
o.append(T(96, max(tl.top + tl.h, trr.top + trr.h) + 40, "오류도 422도 없이 200이에요. 모르는 쿼리 이름은 버리고, maxPrice는 기본값 None이에요", RED, 2, 26, lead=False))
o.append(trr.box(3, 0, "maxPrice", GR))
ts = sterm(96, max(tl.top + tl.h, trr.top + trr.h) + 100, 1728, step("query", 'curl "localhost:8000/products?maxprice=5000"')["server"] + step("query", 'curl "localhost:8000/products?maxPrice=5000"')["server"], 28, attrs=fade(4))
o.append(ts.html())
W("e_case", o, "쿼리 이름을 소문자 maxprice로 보냈어요. 5000원 이하만 와야 하는데 필통까지 넷이 다 와요. 오류도 422도 없고 200이에요. 쿼리 이름은 대소문자를 가려요. FastAPI는 모르는 이름 maxprice를 그냥 버리고, maxPrice는 안 왔으니 기본값 None을 써요. 그래서 전체 목록이 와요. 결과가 이상한데 오류가 없으면 쿼리 이름의 철자와 대소문자부터 봐요. 오른쪽처럼 P를 대문자로 쓰면 셋만 와요." + ONELINE + CURLN)

o = [sec("e_slash")] + head(P7, "/products/처럼 끝에 /를 붙이면, 307로 다른 주소를 알려 줘요")
t1 = cterm(96, 196, 1728, "query", "curl localhost:8000/products/", 26)
t1.lines.append(("dim", "(아무것도 안 나와요)"))
t1.h = int(52 + 16 + len(t1.lines) * t1.fs * t1.lh + 18)
o.append(t1.html())
t2 = cterm(96, t1.top + t1.h + 26, 1728, "query", "curl -i localhost:8000/products/", 26, attrs=fade(1))
o.append(t2.html())
o.append(t2.box(1, 1, "307 Temporary Redirect", OR))
o.append(t2.box(2, t2.find("location"), "location: http://localhost:8000/products", OR))
o.append(T(t2.end(t2.find("location")) + 30, t2.y(t2.find("location")), "끝 / 없는 주소로 가 보세요", lt(OR), 2, 26))
t3 = cterm(96, t2.top + t2.h + 26, 1728, "query", "curl -L localhost:8000/products/", 22, attrs=fade(3))
o.append(t3.html())
o.append(t3.under(3, 0, "-L", GR))
o.append(T(t3.xs(0, t3.lines[0][1]) + 40, t3.y(0), "-L: location을 따라가요", lt(GR), 3, 24))
o.append(why("끝 /가 있고 없고는 다른 주소예요. 데코레이터에 적은 그대로 불러요.", 4))
W("e_slash", o, "주소 끝에 슬래시를 붙여 /products/로 부르면 아무것도 안 나와요. -i로 보면 307 Temporary Redirect예요. 2강에서 본 3xx, 다른 데를 보라는 번호예요. location 헤더가 끝 슬래시가 없는 /products로 가 보라고 알려 줘요. 데코레이터에는 /products로 적었으니 /products/는 다른 주소인데, FastAPI가 친절하게 맞는 주소를 알려 준 거예요. curl은 따라가지 않아서 빈 화면이고, -L을 붙이면 location을 따라가서 목록을 받아요. 브라우저와 fetch는 알아서 따라가요. 그래도 요청이 두 번 오가니 처음부터 데코레이터에 적은 주소 그대로 불러요. 터미널의 location 줄은 curl이 누를 수 있는 링크로 보여 줘요." + ONELINE + CURLN)

o = [sec("e_zsh")] + head(P7, "Mac의 zsh에서는 ?가 든 주소를 큰따옴표로 감싸요")
ZR = SC["zsh"]["rows"]
zrows = [("cmd", ZR[0]["cmd"]), ("err", ZR[0]["out"]), ("cmd", ZR[1]["cmd"])] + out_rows(ZR[1]["out"], 1728, 32)
tz = Term(96, 196, 1728, zrows, fit(zrows, 1728, 32), "터미널 · Mac(zsh)")
o.append(tz.html())
o.append(tz.box(1, 1, "zsh: no matches found", RED))
o.append(T(tz.end(1) + 30, tz.y(1), "curl을 부르기도 전에 zsh가 막았어요", lt(RED), 1, 24))
o.append(tz.under(2, 2, '"localhost:8000/products?maxPrice=5000"', GR))
ts = sterm(96, tz.top + tz.h + 40, 1728, SC["zsh"]["server"], 32, attrs=fade(3))
o.append(ts.html())
o.append(T(96, ts.top + ts.h + 40, "서버 터미널에는 따옴표를 붙인 요청 한 줄만 왔어요", GR, 3, 26, lead=False))
W("e_zsh", o, "2강에서 본 함정이 우리 서버에서도 그대로예요. Mac의 기본 셸 zsh는 물음표를 파일 이름 패턴으로 읽어요. 따옴표 없이 치면 no matches found를 내고 curl을 실행하지도 않아요. 그래서 서버 터미널에는 아무것도 안 와요. 주소를 큰따옴표로 감싸면 잘 가요. 서버 터미널에도 따옴표를 붙인 요청 한 줄만 찍혔어요. Windows Git Bash는 따옴표 없이도 되지만 같은 습관으로 감싸 둬요. zsh 화면은 zsh 5.9로 실제로 실행한 결과예요." + ONELINE + CURLN)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"

o = [sec("x_cheap")] + head(P8, "5000원 이하 상품만: 2강의 curl을 그대로 보내요")
r5 = R2["scenes"]["read"][5]
rows2 = [("cmd", r5["cmd"])] + kinds(clean(r5["out"]).rstrip("\n"))
t2_ = Term(96, 196, 1728, rows2, fit(rows2, 1728, 28), "터미널 · 2강 연습 서버(shop_server.py)")
o.append(t2_.html())
tq = cterm(96, t2_.top + t2_.h + 30, 1728, "query", 'curl "localhost:8000/products?maxPrice=5000"', 28, "터미널 · 4강 우리 서버(FastAPI)", fade(1))
o.append(tq.html())
for k, nm in enumerate(("스프링노트", "볼펜", "가위")):
    o.append(t2_.mark(2, t2_.find(nm), nm, SRV, 0, 0.3))
    o.append(tq.mark(2, tq.find(nm), nm, SRV, 0, 0.3))
o.append(T(96, tq.top + tq.h + 40, "같은 세 상품이에요. 연습 서버는 상품마다 줄을 바꿔 보냈고, FastAPI는 한 줄로 보내요", INK, 3, 26, lead=False))
W("x_cheap", o, "첫 번째 상황이에요. 고객 앱이 5000원 이하 상품만 보여 주고 싶어요. 2강에서 연습 서버에 보냈던 curl 줄을 한 글자도 안 바꾸고 우리 서버에 보내 봐요. 주소와 쿼리 이름 maxPrice가 같아서 그대로 돼요. 스프링노트, 볼펜, 가위, 같은 세 상품이 와요. 다른 건 모양뿐이에요. 연습 서버는 사람이 읽기 좋게 줄을 바꿔 보냈고, FastAPI는 띄어쓰기 없이 한 줄로 보내요. JSON으로 읽으면 같은 값이에요. 위 터미널은 2강 덱을 만들 때 실제로 실행한 결과예요." + ONELINE + CURLN)

o = [sec("x_one")] + head(P8, "2강 연습 서버에 보내던 curl 다섯 줄을 맞춰 봐요")


def status_of(out):
    m = re.search(r"HTTP/1\.1 (\d{3})", clean(out))
    return m.group(1) if m else None


def log_status(lines):
    for l in lines:
        m = re.search(r'" (\d{3})', l)
        if m:
            return m.group(1)


R2R = R2["scenes"]["read"]
ours = {r["cmd"]: r for r in SC["query"] if "cmd" in r}
CMP = [("curl localhost:8000/products", R2R[0], ours["curl localhost:8000/products"], "상품 4개", "상품 4개", "같아요", GR),
       ('curl "localhost:8000/products?maxPrice=5000"', R2R[5], ours['curl "localhost:8000/products?maxPrice=5000"'], "상품 3개", "상품 3개", "같아요", GR),
       ("curl -i localhost:8000/products/2", R2R[2], ours["curl -i localhost:8000/products/2"], "볼펜", "볼펜", "같아요", GR),
       ("curl -i localhost:8000/products/9", R2R[4], ours["curl -i localhost:8000/products/9"], '"error"', '"message"', "6강에서 404로", RED),
       ('curl -i "localhost:8000/products?maxPrice=abc"', R2R[6], ours['curl -i "localhost:8000/products?maxPrice=abc"'], '"error"', '"detail"', "번호와 칸이 달라요", OR)]
cols = [("보낸 curl", 700), ("2강 연습 서버", 340), ("4강 우리 서버", 340), ("", 348)]
rows_, colors = [], {}
for r, (c_, a_, b_, da, db, verdict, vc) in enumerate(CMP):
    sa = status_of(a_["out"]) or log_status(a_["server"])
    sb = status_of(b_["out"]) or log_status(b_["server"])
    rows_.append([e(c_), f"{sa} · {e(da)}", f"{sb} · {e(db)}", e(verdict)])
    colors[(r, 3)] = vc
    if sa != sb:
        colors[(r, 2)] = vc
o.append(table(96, 200, 1728, cols, rows_, 24, 104, attrs=STAGGER(1, 120), colors=colors, mono_cols=(0,)))
o.append(caption(860, "상품 주소는 다 받아요. 남은 건 없는 번호의 404와 주문(/orders)이에요", 2, SUB, 28))
W("x_one", o, "두 번째 상황이에요. 2강에서 연습 서버에 보냈던 상품 요청 다섯 줄을 우리 서버에도 그대로 보내고 결과를 맞춰 봤어요. 목록, 5000원 이하, 2번 볼펜은 번호도 내용도 같아요. 9번은 연습 서버가 404, 우리 서버는 200이에요. 6강에서 맞춰요. abc는 연습 서버가 400과 error, 우리 서버는 422와 detail이에요. 이건 FastAPI의 약속이라 그대로 써요. 표의 번호는 두 서버의 실제 응답 상태 줄과 서버 로그에서 옮겼어요. 2강의 주문 주소 /orders는 5강부터 만들어요.")

o = [sec("x_mix")] + head(P8, "싼 상품을 고르고, 그 번호로 하나를 자세히 봐요")
rows = []
for c_ in ['curl "localhost:8000/products?maxPrice=5000"', "curl localhost:8000/products/4", 'curl "localhost:8000/products/3?maxPrice=5000"']:
    c2, out_, _ = cmdout("query", c_)
    rows += [("cmd", c2)] + out_rows(out_, 1728, 32)
tx = Term(96, 196, 1728, rows, fit(rows, 1728, 32), "터미널 · 고객")
o.append(tx.html())
i4 = tx.find("curl localhost:8000/products/4")
o.append(tx.under(1, i4, "/4", PATHC))
o.append(tx.mark(1, i4 + 1, '"name":"가위"', SRV, 0, 0.3))
o.append(T(tx.end(i4) + 30, tx.y(i4), "목록에서 고른 4번", lt(PATHC), 1, 24))
i3 = tx.find("products/3?maxPrice")
o.append(tx.under(2, i3, "?maxPrice=5000", QRYC))
o.append(tx.box(3, i3 + 1, '"price":5500', RED))
o.append(T(tx.end(i3 + 1) + 30, tx.y(i3 + 1), "5500원인데 왔어요", lt(RED), 3, 24))
o.append(caption(tx.top + tx.h + 36, "read_product는 maxPrice를 받지 않아서, 그 쿼리는 버려져요", 4, size=28))
o.append(note(96, tx.top + tx.h + 96, 1728, "쿼리는 그 주소의 함수가 받는 이름만 써요. 하나를 볼 때 조건이 필요하면 그 함수에 매개변수를 더해요.", None, 26, fade(4)))
W("x_mix", o, "세 번째 상황이에요. 고객 앱이 먼저 5000원 이하 목록을 보여 주고, 고객이 가위를 누르면 4번 하나를 자세히 불러요. 목록은 쿼리, 하나는 경로예요. 마지막 줄은 일부러 섞어 봤어요. /products/3에 ?maxPrice=5000을 붙였는데 5500원 필통이 와요. 이 주소를 받는 함수 read_product에는 maxPrice 매개변수가 없어서, FastAPI가 그 쿼리를 버렸어요. 7파트의 대소문자 함정과 같은 이유예요. 쿼리는 함수가 받는 이름만 쓸 수 있어요." + ONELINE + CURLN)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
cols = [("보이는 것", 760), ("원인", 520), ("해결", 448)]
TRB = [('{"detail":"Not Found"}', "그 주소의 함수가 없어요", "데코레이터 주소와 철자를 봐요"),
       ('있는 번호인데 "…번 상품은 없어요"', "product_id에 힌트가 없어 글자예요", "product_id: int를 붙여요"),
       ('422 · "loc":["path","product_id"]', "경로 값이 숫자가 아니에요", "주소에 숫자를 넣어요"),
       ('422 · "loc":["query","maxPrice"]', "쿼리 값이 숫자가 아니거나 빠졌어요", "값을 고치거나 = None을 붙여요"),
       ('422 · "loc":["query","product_id"]', "{id}와 product_id 이름이 달라요", "두 이름을 똑같이 맞춰요"),
       ("조건을 줬는데 전부 와요", "쿼리 이름 대소문자가 달라요", "maxPrice 그대로 적어요"),
       ("아무것도 안 나와요 (307)", "끝에 /를 붙였어요", "/products로 불러요"),
       ("zsh: no matches found", "zsh가 ?를 파일 이름으로 읽어요", "주소를 큰따옴표로 감싸요")]
o.append(table(96, 192, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 86, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 오류와 함정을 한 표에 모았어요. 422가 오면 detail의 loc부터 봐요. 첫 칸이 path면 경로 값, query면 쿼리 값이 문제예요. 오류 없이 결과만 이상한 함정이 둘이에요. 힌트가 없어서 늘 없다고 하는 것, 쿼리 이름의 대소문자가 달라 조건이 무시되는 것이에요. 이럴 땐 print로 값과 type()을 찍어 보거나, 쿼리 이름의 철자를 봐요.")

o = [sec("recap")] + head(PW, "오늘 배운 것을 언제 쓰나요")
RCP = [("하나를 가리켜요", "경로 매개변수", '@app.get("/products/{product_id}")', PATHC),
       ("조건으로 골라요", "쿼리 매개변수", "def read_products(maxPrice: int | None = None):", QRYC),
       ("글자를 숫자로 받아요", "타입 힌트", "product_id: int", HINT),
       ("안 보내도 되게 해요", "기본값", "= None", HINT),
       ("왜 막혔는지 읽어요", "422의 detail", '"loc": ["query", "maxPrice"]', RED)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:420px;flex:none;font-size:28px;color:{INK}", e(when)) + p(f"width:340px;flex:none;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:700px;width:1728px;box-sizing:border-box;padding:28px 36px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:column;gap:14px">'
         + f'<div style="display:flex;flex-direction:row;gap:28px">' + p(f"width:120px;flex:none;font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 5강") + p(f"font-size:28px;line-height:1.45;color:{INK}", "주소 말고 본문으로 주문을 받아요. POST /orders와 Pydantic의 BaseModel이에요.") + '</div>'
         + f'<div style="display:flex;flex-direction:row;gap:28px">' + p(f"width:120px;flex:none;font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "남은 문제") + p(f"font-size:28px;line-height:1.45;color:{INK}", "없는 9번이 200이에요. 6강에서 404로 고쳐요.") + '</div></div>')
W("recap", o, "하나를 가리킬 때는 경로 매개변수, 조건으로 고를 때는 쿼리 매개변수예요. 타입 힌트를 붙이면 FastAPI가 글자를 숫자로 바꿔 주고, 못 바꾸면 422로 막아요. 기본값이 있으면 안 보내도 되고, 없으면 꼭 보내야 해요. 422가 오면 detail의 loc과 input을 읽어요. 다음 5강에서는 주소가 아니라 요청 본문으로 주문을 받아요. 2강에서 curl -d로 보내던 그 JSON이에요. 없는 번호에 200을 주는 문제는 6강에서 고쳐요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "4강 끝 코드: main.py의 아래쪽 두 함수")
ec = ed(96, 196, 1240, "s132", QN, PATHN + 5, 30)
o.append(ec.html())
o.append(ec.tint(None, 1, 1, QRYC, 0.18))
o.append(ec.tint(None, 7, 2, PATHC, 0.18))
SIDE = [(1, "쿼리 매개변수 · 선택", QRYC), (4, "maxPrice 이하만 골라요", QRYC), (7, "경로 매개변수 · 필수", PATHC), (12, "없으면 200 · 6강에서 고쳐요", RED)]
for i, txt, c in SIDE:
    o.append(T(ec.left + ec.w + 24, ec.cy(i), txt, c, None, 24))
o.append(p(f"position:absolute;left:96px;top:{ec.top + ec.h + 30}px;width:1728px;font-size:24px;line-height:1.5;color:{SUB}", "1~17줄(불러오기, app, products, home)은 3강 그대로예요. 실행: uv run fastapi dev"))
W("cheatsheet", o, "오늘 끝 코드의 아래쪽이에요. 1줄부터 17줄까지는 3강과 같아요. read_products에 쿼리 매개변수 maxPrice를 더했고, 경로 매개변수를 받는 read_product를 새로 만들었어요. 5강은 이 코드에서 시작해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "왜 매개변수가 필요한가요", "why", "big"), ("Link", PATHC, "경로 매개변수", "path_code", "path_none"),
         ("Code", HINT, "타입 힌트가 하는 일", "hint_trap", "hint_cmp"), ("Activity", RED, "422 읽기", "e422", "who422"),
         ("Search", QRYC, "쿼리 매개변수", "query_code", "query_abc"), ("Settings", SRV, "경로와 쿼리 나눠 쓰기", "pvq", "docs"),
         ("Warning", RED, "자주 나는 오류와 함정", "e_name", "e_zsh"), ("Star", TEAL, "실제 상황", "x_cheap", "x_mix")]
want = ["cover", "toc", "why", "why2", "big", "path_code", "path_in", "path_loop", "path_none", "hint_trap", "hint_why", "hint_int", "hint_cmp",
        "e422", "detail", "who422", "query_code", "query_none", "query_filter", "query_req", "query_abc", "pvq", "docs",
        "e_name", "e_case", "e_slash", "e_zsh", "x_cheap", "x_one", "x_mix", "trouble", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때 보는 표, 정리, 끝 코드예요. 시작 코드는 3강 끝의 ~/shop-api/main.py예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 상품 하나를 보려고 함수를 번호마다 만들다 막히는 장면에서 시작해요. 2파트는 경로 매개변수, 3파트는 타입 힌트가 왜 꼭 필요한지, 4파트는 422 응답 읽기예요. 5파트는 쿼리 매개변수, 6파트는 경로와 쿼리를 언제 쓰는지와 /docs예요. 7파트는 자주 나는 오류와 함정, 8파트는 2강의 curl을 우리 서버에 그대로 보내 보는 실제 상황이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "경로와 쿼리 매개변수", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
