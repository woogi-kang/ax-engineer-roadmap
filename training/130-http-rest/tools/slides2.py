# Slides of deck 105, part 5 to the end, then the order, the toc and deck.json. Run through gen.py.


def short(rows):
    """Keeps the status line and the body of an -i output (the notes say the headers were cut)."""
    out, body = [], False
    for k, (kind, t) in enumerate(rows):
        if kind in ("cmd", "ok", "err") or body:
            out.append((kind, t))
        if kind == "out" and t == "":
            body = True
    return out


def code_lines(key):
    return NR[key]["code"].rstrip("\n").split("\n")


def out_rows(key, kind="out"):
    return [(kind, l) for l in NR[key]["out"].split("\n")]


# =====================================================================================================================
# Part 5: headers, the query string, --json
# =====================================================================================================================
P5 = "5. 헤더와 쿼리"

o = [sec("ctype")] + head(P5, "Content-Type이 없으면 서버가 본문을 JSON으로 읽지 않아요")
t1 = cterm(96, 196, 1728, "errors", 0, 22, "요청을 보내는 터미널 · -H 없이")
o.append(t1.html())
o.append(t1.box(1, 1, "415 Unsupported Media Type", RED))
o.append(t1.mark(1, len(t1.lines) - 1, t1.lines[-1][1], RED, 0, 0.22))
t2 = cterm(96, t1.top + t1.h + 30, 1728, "orders", 1, 22, "요청을 보내는 터미널 · -H 추가 · id는 주문을 만든 순서라서 화면과 다를 수 있어요", fade(2))
o.append(t2.html())
o.append(t2.under(2, 0, '-H "Content-Type: application/json"', HDR))
o.append(t2.box(3, 1, "201 Created", RESP))
o.append(why("본문은 바이트로 전송돼서, 어떤 형식인지 헤더에 적어야 서버가 맞게 읽어요.", 4))
W("ctype", o, "두 명령은 -H 옵션만 달라요. 위처럼 -H를 빼고 보내면, 서버가 처리하지 않는 형식이라는 뜻의 415 Unsupported Media Type이 와요. -d만 적으면 curl은 본문을 form 형식이라고 표시해서 보내요. 연습 서버는 Content-Type이 application/json이 아니면 본문을 해석하지 않고 415로 응답해요. 아래처럼 Content-Type: application/json을 추가하면 201이 오고 주문이 만들어져요. 두 요청의 본문은 똑같아요. 응답에도 Content-Type이 있어서, 요청을 보낸 프로그램이 받은 본문을 어떤 형식으로 읽을지 알 수 있어요.")

# header table
o = [sec("headers")] + head(P5, "지금까지 나온 요청 헤더와 응답 헤더")
cols = [("헤더", 330), ("붙는 곳", 200), ("뜻", 560), ("실습에서 본 값", 638)]
HR = [("Host", "요청", "요청을 받을 서버", "localhost:8000"),
      ("User-Agent", "요청", "보낸 프로그램", "curl/8.5.0"),
      ("Accept", "요청", "받고 싶은 본문 형식", "*/*"),
      ("Content-Type", "둘 다", "본문의 형식", "application/json"),
      ("Content-Length", "둘 다", "본문의 길이(바이트)", "26"),
      ("Location", "응답", "새로 만든 데이터의 주소", "/orders/1"),
      ("Allow", "응답", "이 주소에서 쓸 수 있는 메서드", "GET"),
      ("Date · Server", "응답", "응답을 보낸 시각, 서버 프로그램", "BaseHTTP Python/3.15.3")]
colors = {(r, 0): HDR for r in range(len(HR))}
for r, row in enumerate(HR):
    colors[(r, 1)] = REQ if row[1] == "요청" else (RESP if row[1] == "응답" else INK)
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in HR], 26, 74, attrs=STAGGER(1, 90), colors=colors, mono_cols=(0, 3)))
o.append(note(96, 880, 1728, "로그인한 사용자를 확인할 때 쓰는 Authorization 헤더는 FastAPI 13강에서 다뤄요.", None, 26, fade(2)))
W("headers", o, "지금까지 터미널에 나온 헤더를 모았어요. Host, User-Agent, Accept는 curl이 요청에 자동으로 붙였어요. Content-Type과 Content-Length는 본문이 있으면 요청과 응답 양쪽에 붙어요. Location과 Allow는 서버가 응답에 붙였어요. Content-Length의 26은 10쪽에서 보낸 주문 본문의 길이예요. 헤더 이름은 대소문자를 구분하지 않아요. 로그인한 사용자를 확인하는 Authorization 헤더도 자주 쓰는데, FastAPI 13강에서 로그인을 만들 때 다뤄요.")

# query string
o = [sec("query")] + head(P5, "? 뒤에 이름=값을 적어 조건을 붙여요")
t1 = cterm(96, 196, 1728, "read", 5, 22, "요청을 보내는 터미널")
o.append(t1.html())
o.append(t1.under(1, 0, "?maxPrice=5000", HDR))
o.append(tag(t1.xs(0, t1.lines[0][1]) + 40, t1.y(0), "5000원 이하인 상품만 와요", lt(HDR), 1, 26))
t2 = cterm(96, t1.top + t1.h + 28, 1728, "read", 6, 22, "요청을 보내는 터미널", fade(2), keep=short)
o.append(t2.html())
o.append(t2.box(2, 1, "400 Bad Request", RED))
o.append(tag(t2.xs(2, t2.lines[2][1]) + 40, t2.y(2), "쿼리 값은 항상 문자열이에요 (Next.js 3강의 id처럼)", lt(SUB), 2, 24))
zc, zo, _ = cmdout("zsh", 0)
t3 = Term(96, t2.top + t2.h + 28, 1728, [("cmd", zc), ("err", zo)], 22, "터미널 · Mac(zsh) · 따옴표 없이", fade(3))
o.append(t3.html())
o.append(t3.box(3, 1, "no matches found", RED))
o.append(tag(t3.xs(1, zo) + 40, t3.y(1), "zsh가 ?를 파일을 찾는 기호로 읽어요", lt(RED), 3, 24))
o.append(why("경로는 그대로 두고 쿼리만 바꾸면, 같은 목록을 여러 조건으로 조회할 수 있어요.", 4))
W("query", o, "주소 끝에 물음표를 붙이고 이름=값을 적으면 쿼리예요. maxPrice=5000을 붙이면 5000원 이하인 상품 세 개만 와요. 경로는 /products 그대로예요. 조건이 여럿이면 HTML과 CSS 5강의 form 주소처럼 &로 연결해요. maxPrice=abc처럼 숫자가 아닌 값을 보내면 400이 와요. 쿼리 값은 Next.js 3강의 주소 id처럼 항상 문자열로 오고, 연습 서버는 그 문자열이 숫자인지 먼저 확인해요. 400 응답에서 헤더 줄은 생략했어요. 쿼리가 있는 주소는 큰따옴표로 감싸요. Mac의 기본 셸인 zsh는 물음표를 파일을 찾는 기호로 읽어요. 그래서 따옴표가 없으면 맞는 파일이 없다는 no matches found를 출력하고 curl을 실행하지 않아요. Windows의 Git Bash에서는 따옴표가 없어도 실행되지만, 큰따옴표로 감싸 두면 어느 셸에서나 쓸 수 있어요.")

# --json
o = [sec("json")] + head(P5, "--json 하나로 -X POST, -H, -d를 대신해요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{GRAY}", "옵션을 모두 적은 명령"))
t1 = cterm(96, 240, 1728, "twice", 0, 24, "요청을 보내는 터미널")
o.append(t1.html())
o.append(p(f"position:absolute;left:96px;top:{t1.top + t1.h + 30}px;font-size:28px;font-weight:900;color:{REQ}", "--json으로 줄인 명령", fade(1)))
t2 = cterm(96, t1.top + t1.h + 74, 1728, "verbose", 1, 24, "요청을 보내는 터미널", fade(1))
o.append(t2.html())
o.append(t2.under(1, 0, "--json", REQ))
vrows = [r for r in kinds(cmdout("verbose", 2)[1]) if r[1].startswith(">") and r[1].strip() != ">"]
t3 = Term(96, t2.top + t2.h + 30, 1728, [("cmd", SC["verbose"][2]["cmd"])] + vrows, 21, "요청을 보내는 터미널 · -v로 본 요청", fade(2))
o.append(t3.html())
iC = next(k for k, r in enumerate(t3.lines) if "Content-Type" in r[1])
iA = next(k for k, r in enumerate(t3.lines) if "Accept" in r[1])
o.append(t3.mark(3, iC, t3.lines[iC][1], HDR))
o.append(t3.mark(3, iA, t3.lines[iA][1], HDR))
o.append(tag(t3.xs(iC, t3.lines[iC][1]) + 40, t3.y(iC), "--json이 추가한 헤더", lt(HDR), 3, 24))
W("json", o, "JSON을 POST로 보낼 때마다 -X, -H, -d를 모두 적으면 명령이 길어져요. curl 7.82부터는 --json 하나로 줄여 쓸 수 있어요. --json 뒤에 본문을 적으면 POST로 보내고, Content-Type과 Accept를 application/json으로 추가해요. 맨 아래처럼 -v로 보면 두 헤더를 확인할 수 있어요. 다른 사람의 명령이나 문서에는 옵션을 모두 적은 명령도 많이 나오니 둘 다 읽을 수 있어야 해요. PATCH나 PUT으로 보낼 때는 -X PATCH처럼 메서드를 함께 적어요. curl이 7.82보다 오래된 버전이면 --json이 없으니 옵션을 모두 적어요. 버전은 curl --version으로 확인해요.")

# =====================================================================================================================
# Part 6: REST
# =====================================================================================================================
P6 = "6. REST로 주소 정하기"


def H(m, path, mkey, pkey, c):
    return tok(mkey, f'<span style="color:{c};font-weight:700">{e(m)}</span>', "min-width:150px") + " " + tok(pkey, f'<span style="color:#E6E6E6">{e(path)}</span>')


BEFORE = [H("GET", "/getProducts", "m1", "p1", "#61AFEF"), H("POST", "/addOrder", "m2", "p2", "#E5A050"),
          H("POST", "/updateOrderStatus?id=1", "m3", "p3", "#E5A050"), H("GET", "/deleteOrder?id=1", "m4", "p4", "#61AFEF")]
AFTER = [H("GET", "/products", "m1", "p1", "#61AFEF"), H("POST", "/orders", "m2", "p2", "#E5A050"),
         H("PATCH", "/orders/1", "m3", "p3", "#C678DD"), H("DELETE", "/orders/1", "m4", "p4", "#E06C75")]
o = [sec("rest")] + head(P6, "주소에는 대상만 적고, 할 일은 메서드로 구분해요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "주소에 할 일까지 적은 방식", ' data-pdf="hide"'))
cb, hb, cyb = code_card(96, 250, 1100, BEFORE, 36, ' id="rb"' + MORPH_FROM(), title="API 주소", lang="HTTP")
o.append(cb)
ca, ha, cya = code_card(96, 250, 1100, AFTER, 36, MORPH(1, "rb"), title="API 주소", lang="HTTP")
o.append(ca)
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{SRV};background:{CW};width:900px", "REST 방식", fade(1)))
o.append(tag(1240, cya(0) + 30, "대상은 명사로 적고, 목록은 복수형으로 써요", SRV, 2, 28, w=580))
o.append(tag(1240, cya(2) + 30, "할 일은 메서드로 나타내요", REQ, 3, 28, w=580))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{250 + ha + 50}px;width:1728px;display:flex;flex-direction:row;gap:40px">'
         + "".join(f'<div style="flex:1;border-top:4px solid {c};padding-top:14px">' + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(a)) + p(f"font-size:26px;color:{SUB};margin-top:6px", e(b)) + '</div>'
                   for a, b, c in [("/orders", "주문 목록. 조회하거나 새로 만들기", SRV), ("/orders/1", "주문 한 건. 조회, 수정, 삭제", CLI), ("?maxPrice=5000", "목록을 거르는 조건", HDR)]) + '</div>')
o.append(why("기능마다 주소를 따로 지으면 주소가 기능 수만큼 늘고, 이름 짓는 방식도 제각각이에요.", 5))
W("rest", o, "먼저 보이는 것은 주소에 할 일까지 적은 방식이에요. getProducts, addOrder, updateOrderStatus, deleteOrder처럼 기능마다 주소를 하나씩 정했어요. 이렇게 해도 동작하지만 주소가 기능 수만큼 늘고, 이름 짓는 방식도 사람마다 달라요. 마지막 줄처럼 GET으로 삭제하는 주소가 생기기도 해요. 다음으로 넘기면 REST 방식으로 바뀌어요. 주소에는 대상을 명사로 적고, 할 일은 3파트에서 배운 메서드로 구분해요. 주문 목록은 /orders, 주문 한 건은 /orders/1이고, 조건은 쿼리로 붙여요. REST는 Representational State Transfer의 약자예요. 많은 웹 API가 이 방식을 따라서, 처음 보는 API도 메서드와 주소를 보고 하는 일을 짐작할 수 있어요.")

# the API sheet
o = [sec("api")] + head(P6, "연습 서버의 API 명세")
cols = [("메서드", 200), ("주소", 300), ("보내는 본문", 470), ("성공", 330), ("실패", 428)]
AR = [("GET", "/products", "(쿼리 maxPrice)", "200 상품 목록", "400 숫자가 아닌 maxPrice"),
      ("GET", "/products/{id}", "", "200 상품 하나", "404 없는 번호"),
      ("GET", "/orders", "", "200 주문 목록", ""),
      ("POST", "/orders", '{"productId", "qty"}', "201 + Location", "400 빠진 필드, 415"),
      ("GET", "/orders/{id}", "", "200 주문 하나", "404"),
      ("PUT", "/orders/{id}", '{"productId", "qty", "status"}', "200", "400, 404"),
      ("PATCH", "/orders/{id}", "바꿀 필드만", "200", "400, 404"),
      ("DELETE", "/orders/{id}", "", "204", "404")]
colors = {}
for r in range(len(AR)):
    colors[(r, 0)] = REQ
    colors[(r, 3)] = RESP
    if AR[r][4]:
        colors[(r, 4)] = RED
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in AR], 25, 74, attrs=STAGGER(1, 80), colors=colors, mono_cols=(0, 1, 2)))
o.append(caption(880, "{id}에는 번호가 들어가요. 서버를 만들 때는 이 표의 한 줄이 함수 하나가 돼요", 2, SUB, 28))
W("api", o, "연습 서버가 받는 요청을 표로 정리했어요. 어떤 요청을 보내면 어떤 응답이 오는지 적은 문서를 API 명세라고 해요. 화면을 만드는 사람은 서버 코드를 열지 않고 이 표를 보면서 요청을 작성해요. 주소의 중괄호 id에는 번호가 들어가요. Next.js 3강의 [id] 폴더와 같은 역할이에요. 성공했을 때와 실패했을 때의 상태 코드를 함께 적어 두면, 화면을 만드는 사람이 오류 안내를 미리 준비할 수 있어요. FastAPI로 서버를 만들 때는 이 표의 한 줄을 함수 하나로 작성해요.")

# =====================================================================================================================
# Part 7: the same requests with fetch
# =====================================================================================================================
P7 = "7. fetch로 보내기"

o = [sec("fetch")] + head(P7, "fetch의 두 번째 인자에 메서드, 헤더, 본문을 적어요")
ef = Ed(96, 196, 1100, code_lines("post"), fname="main.js", fs=23, start=1, path="http-lab › main.js", lang="JS")
o.append(ef.html())
iM, iH, iB = ef.find("method"), ef.find("headers"), ef.find("body")
o.append(ef.tint(1, iM, 1, REQ, 0.3))
o.append(tag(1240, ef.cy(iM), "-X POST", REQ, 1, 28, mono=True))
o.append(ef.tint(2, iH, 1, HDR, 0.3))
o.append(tag(1240, ef.cy(iH), '-H "Content-Type: …"', HDR, 2, 28, mono=True))
o.append(ef.tint(3, iB, 1, BODY, 0.3))
o.append(tag(1240, ef.cy(iB), "-d '{…}' (자바스크립트 7강의 JSON.stringify)", BODY, 3, 28, mono=False))
tm = Term(1240, 620, 584, [("cmd", "node main.js")] + out_rows("post"), 20, "터미널 · node", fade(4))
o.append(tm.html())
o.append(tm.mark(5, 1, "201 Created", RESP))
o.append(tm.mark(5, 2, "/orders/1", RESP))
o.append(p(f"position:absolute;left:1240px;top:{tm.top + tm.h + 24}px;font-size:28px;font-weight:900;color:{RESP}", "curl -i로 받은 응답과 같아요", fade(5)))
o.append(why("두 번째 인자를 생략하면 GET으로 요청해요. 주문을 만들려면 method를 POST로 정해요.", 6))
W("fetch", o, "React 13강과 Next.js 6강에서는 fetch에 주소만 넘겼고, 그러면 GET으로 요청해요. 주문을 만드는 요청은 두 번째 인자에 객체를 넘겨서 보내요. method는 curl의 -X, headers는 -H, body는 -d에 해당해요. body에는 자바스크립트 7강에서 배운 JSON.stringify로 객체를 JSON 문자열로 바꿔 넣어요. 응답을 받으면 res.status와 res.statusText로 201 Created를, res.headers.get으로 Location 헤더를 읽어요. 본문은 React 13강처럼 await res.json()으로 읽어요. 서버 터미널에는 POST /orders와 201이 적힌 로그가 추가돼요. 브라우저의 fetch도 사용법이 같아서 React나 Next.js 화면에서도 이렇게 작성해요.")

# curl, fetch, form
o = [sec("fetchmap")] + head(P7, "같은 요청을 curl, fetch, form으로 보내는 방법")
cols = [("항목", 300), ("curl", 470), ("fetch", 560), ("HTML과 CSS 5강의 form", 398)]
FR = [("메서드", "-X POST", 'method: "POST"', 'method="post"'),
      ("헤더", '-H "Content-Type: …"', 'headers: { … }', "브라우저가 추가해요"),
      ("본문", "-d '{…}' 또는 --json", "body: JSON.stringify(…)", "입력란의 name=value"),
      ("상태 코드", "-i로 확인", "res.status, res.ok", "개발자 도구에서 확인"),
      ("응답 본문", "터미널에 출력돼요", "await res.json()", "새 페이지로 열려요")]
colors = {(r, 0): INK for r in range(len(FR))}
o.append(table(96, 196, 1728, cols, [[light(c) if k == 2 else e(c) for k, c in enumerate(r)] for r in FR], 26, 96, attrs=STAGGER(1, 100), colors=colors, mono_cols=(1, 2)))
o.append(caption(800, "적는 방법은 달라도 서버에는 모두 HTTP 요청으로 도착해요", 2))
o.append(note(96, 860, 1728, "form의 본문은 name=value 형식이라 Content-Type도 달라요. HTML과 CSS 5강에서는 post로 보내는 과정을 그림으로만 봤어요.", None, 26, fade(3)))
W("fetchmap", o, "요청을 보내는 세 가지 방법을 비교해요. 메서드, 헤더, 본문을 curl은 옵션으로, fetch는 객체의 속성으로, HTML과 CSS 5강의 form은 HTML 속성으로 정해요. 응답을 받은 뒤의 동작도 달라요. curl은 본문을 터미널에 출력하고, fetch는 응답 객체를 코드에 넘기고, form을 보낸 브라우저는 응답을 새 페이지로 열어요. 그래서 화면을 그대로 두고 데이터만 주고받을 때는 fetch를 써요. form의 상태 코드는 브라우저 개발자 도구의 Network 탭에서 확인해요. form이 보내는 본문은 JSON이 아니라 name=value 형식이에요.")

# =====================================================================================================================
# Part 8: errors
# =====================================================================================================================
P8 = "8. 자주 나는 오류"

o = [sec("e_json")] + head(P8, "JSON에 작은따옴표나 끝 쉼표가 있으면 400이 와요")
t1 = cterm(96, 196, 1728, "errors", 1, 22, "요청을 보내는 터미널 · 작은따옴표", keep=short)
o.append(t1.html())
o.append(t1.box(1, 0, "{'productId': 1, 'qty': 2}", RED))
o.append(t1.box(1, 1, "400 Bad Request", RED))
t2 = cterm(96, t1.top + t1.h + 28, 1728, "errors", 2, 22, "요청을 보내는 터미널 · 끝 쉼표", fade(2), keep=short)
o.append(t2.html())
o.append(t2.box(2, 0, '"qty": 2,}', RED))
t3 = Term(96, t2.top + t2.h + 28, 1728, [("cmd", SC["orders"][1]["cmd"].replace("curl -i ", "curl "))], 22, "고친 명령", fade(3))
o.append(t3.html())
o.append(t3.under(3, 0, "-d '{\"productId\": 1, \"qty\": 2}'", GR))
o.append(caption(t3.top + t3.h + 30, "JSON에는 큰따옴표만 쓰고 끝에 쉼표를 두지 않아요. 명령에서는 본문 전체를 작은따옴표로 감싸요", 4, size=28))
W("e_json", o, "본문의 JSON 문법이 틀리면 서버가 읽지 못하고 400으로 응답해요. 위 명령은 -d의 바깥을 큰따옴표로, 안을 작은따옴표로 감쌌어요. 자바스크립트 7강에서 본 것처럼 JSON에는 큰따옴표만 쓸 수 있어요. 가운데 명령은 마지막 필드 뒤에 쉼표를 남겼는데, 이것도 JSON 문법에 맞지 않아요. 고친 명령에서는 JSON 안에 큰따옴표를 쓰고 본문 전체를 작은따옴표로 감쌌어요. 작은따옴표로 감싸면 셸이 안쪽의 큰따옴표를 바꾸지 않아요. 응답의 헤더 줄은 생략했어요.")

o = [sec("e_body")] + head(P8, "JSON.stringify나 headers를 빠뜨려도 요청은 전송돼요")
for k, (key, x, label_, need, col_) in enumerate([("nostr", 96, "JSON.stringify를 빼면", "body", RED), ("noheader", 984, "headers를 빼면", "method", RED)]):
    ee = Ed(x, 250, 840, code_lines(key), fname="main.js", fs=21, start=1, path="http-lab › main.js", lang="JS", attrs=fade(1 + 2 * k) if k else "")
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:30px;font-weight:900;color:{col_}", label_, fade(1 + 2 * k) if k else ""))
    o.append(ee.html())
    if key == "nostr":
        o.append(ee.boxw(1, ee.find("body"), "body: { productId: 3, qty: 1 }", RED))
    else:
        o.append(ee.tint(3, ee.find("method"), 1, RED, 0.2))
        o.append(tag(x + 470, ee.cy(ee.find("method")), "headers 줄이 빠졌어요", RED, 3, 22))
    tm = Term(x, ee.top + ee.h + 24, 840, [("cmd", "node main.js")] + out_rows(key, "err"), 22, "터미널 · node", fade(2 + 2 * k))
    o.append(tm.html())
o.append(caption(940, "객체를 그대로 넣으면 문자열 \"[object Object]\"가 전송돼 400이, headers를 빼면 415가 와요", 5, size=28))
W("e_body", o, "fetch로 요청할 때 자주 빠뜨리는 두 가지예요. 왼쪽 코드는 body에 객체를 그대로 넣었어요. fetch는 오류를 내지 않고 객체를 문자열로 바꿔 보내요. 자바스크립트 7강에서 본 것처럼 [object Object]라는 문자열이 되고, 이것은 JSON이 아니라서 서버가 400으로 응답해요. 오른쪽 코드는 JSON.stringify는 썼지만 headers가 없어요. fetch는 문자열 본문에 text/plain이라는 Content-Type을 붙이고, 서버는 415로 응답해요. 두 코드 모두 오류 없이 끝까지 실행되니 상태 코드를 확인해야 실패한 것을 알 수 있어요.")

o = [sec("e_404")] + head(P8, "fetch는 404 응답을 받아도 오류를 내지 않아요")
ee = Ed(96, 196, 1000, code_lines("notfound"), fname="main.js", fs=23, start=1, path="http-lab › main.js", lang="JS")
o.append(ee.html())
tm = Term(1140, 196, 684, [("cmd", "node main.js")] + out_rows("notfound"), 26, "터미널 · node", fade(1))
o.append(tm.html())
o.append(tm.mark(2, 1, "여기까지 왔어요", SRV))
o.append(ee.tint(2, ee.find("여기까지"), 1, SRV, 0.25))
o.append(tm.box(3, 2, "404 false", RED))
o.append(tag(1140, tm.top + tm.h + 40, "res.ok가 false예요", RED, 3, 28, lead=False))
fix = ["if (!res.ok) {", '  throw new Error("요청 실패: " + res.status);', "}"]
ef = Ed(96, ee.top + ee.h + 40, 1000, fix, fname="React 14강의 코드", fs=26, start=4, path="", lang="JS", attrs=fade(4))
o.append(ef.html())
o.append(tag(1140, ef.top + ef.h / 2 + 20, "React 14강처럼 res.ok를 확인하고 직접 throw해요", GR, 4, 28, lead=False, w=680))
W("e_404", o, "없는 9번 주문을 지우는 요청을 fetch로 보냈어요. 서버는 404로 응답했는데, 코드는 다음 줄로 넘어가서 '여기까지 왔어요'를 출력해요. fetch는 서버의 응답을 받으면 상태 코드가 404든 500이든 오류를 내지 않아요. 서버에 연결하지 못했을 때처럼 응답을 받지 못한 경우에만 오류를 내요. 그래서 React 14강처럼 res.ok를 확인하고, false이면 직접 throw해서 catch에서 처리해요. 아래 세 줄이 React 14강에서 쓴 코드예요.")

o = [sec("e_conn")] + head(P8, "서버에 연결하지 못하면 상태 코드도 없어요")
t1 = cterm(96, 196, 1728, "errors", 4, 24, "요청을 보내는 터미널 · 포트를 8001로 잘못 적음")
o.append(t1.html())
o.append(t1.box(1, 0, "8001", RED))
o.append(t1.box(1, 1, "curl: (7) Failed to connect", RED))
off = NR["off"]["out"].split("\n")
keep_ = [l for l in off if "fetch failed" in l or "ECONNREFUSED" in l and "cause" in l or l.startswith("Node.js")]
t2 = Term(96, t1.top + t1.h + 40, 1728, [("cmd", "node main.js")] + [("err" if "fetch failed" in l or "cause" in l else "dim", l) for l in keep_], 24, "터미널 · node · 서버를 종료한 뒤", fade(2))
o.append(t2.html())
o.append(t2.box(3, 1, "fetch failed", RED))
o.append(t2.box(3, 2, "ECONNREFUSED", RED))
o.append(caption(t2.top + t2.h + 40, "상태 코드가 없으면 서버에 연결하지 못한 거예요. 서버 터미널과 포트를 먼저 확인해요", 4))
W("e_conn", o, "응답을 받지 못한 경우예요. 위 명령은 포트를 8001로 잘못 적었어요. 8001번에는 실행 중인 서버가 없어서 curl이 연결하지 못하고 (7) Failed to connect를 출력해요. 아래는 연습 서버를 Ctrl+C로 종료한 뒤 fetch를 실행한 결과예요. TypeError: fetch failed와 함께 원인으로 ECONNREFUSED가 나와요. 연결이 거부됐다는 뜻이고, Next.js 6강에서 Next 서버가 파이썬 서버에 연결하지 못했을 때도 같은 오류가 났어요. 두 경우 모두 상태 코드가 없어요. 서버가 실행 중인지, 포트가 맞는지부터 확인해요. node의 출력에서 오류 객체의 자세한 내용은 생략했어요.")

o = [sec("e_typo")] + head(P8, "주소나 값을 잘못 적으면 4xx가 와요")
t1 = cterm(96, 196, 1728, "errors", 5, 24, "요청을 보내는 터미널 · 경로 오타(s 빠짐)", keep=short)
o.append(t1.html())
o.append(t1.box(1, 0, "/product", RED))
o.append(t1.box(1, 1, "404 Not Found", RED))
t2 = cterm(96, t1.top + t1.h + 36, 1728, "errors", 6, 22, "요청을 보내는 터미널 · 숫자를 문자열로", fade(2), keep=short)
o.append(t2.html())
o.append(t2.box(3, 0, '"qty": "2"', RED))
o.append(t2.box(3, 1, "400 Bad Request", RED))
t3 = cterm(96, t2.top + t2.h + 36, 1728, "errors", 3, 22, "요청을 보내는 터미널 · 없는 상품", fade(4), keep=short)
o.append(t3.html())
o.append(t3.box(5, len(t3.lines) - 1, "9번 상품은 없어요", RED))
o.append(caption(t3.top + t3.h + 30, "4xx를 받으면 응답 본문에 적힌 이유부터 읽어요", 6, size=28))
W("e_typo", o, "위 명령은 /products를 /product로 적었어요. 서버에 없는 주소라서 404가 와요. 가운데 명령은 qty의 2를 큰따옴표로 감쌌어요. JSON에서 큰따옴표로 감싼 값은 문자열이라서, 숫자가 필요한 서버는 400으로 응답해요. 자바스크립트 7강에서 본 문자열과 숫자의 차이예요. 아래 명령은 없는 9번 상품을 주문했어요. 이 요청은 주소가 맞고 본문의 값이 잘못돼서 404가 아니라 400이 와요. 세 응답 모두 본문에 이유가 적혀 있으니 그것부터 읽어요. 헤더 줄은 생략했어요.")

# =====================================================================================================================
# Part 9: real situations
# =====================================================================================================================
P9 = "9. 실제 상황"

o = [sec("x_flow")] + head(P9, "주문 세 건을 받아 한 건은 완료하고 한 건은 취소해요")
rows = []
for k in range(len(SC["flow"]) - 1):
    c_, out_, _ = cmdout("flow", k)
    rows.append(("cmd", c_))
    rows += kinds(out_)
tf = Term(96, 196, 1728, rows, fit(rows, 1728, 22), "요청을 보내는 터미널")
o.append(tf.html())
cmd_idx = [k for k, r in enumerate(tf.lines) if r[0] == "cmd"]
for s, k in enumerate(cmd_idx):
    n_ = (cmd_idx[s + 1] - k) if s + 1 < len(cmd_idx) else len(tf.lines) - k
    o.append(tf.lsp(1 + s, k, n_, [REQ, REQ, REQ, CLI, RED, SRV][s]))
o.append(lspot_off(len(cmd_idx) + 1))
last = len(tf.lines) - 3
o.append(tf.mark(len(cmd_idx) + 1, last, '"status": "완료"', SRV))
o.append(caption(tf.top + tf.h + 30, "주문은 POST, 상태 변경은 PATCH, 취소는 DELETE, 확인은 GET", len(cmd_idx) + 2))
W("x_flow", o, "쇼핑몰에서 주문을 처리할 때 보내는 요청을 차례로 실행했어요. 고객 세 명이 스프링노트 2개, 필통 1개, 가위 1개를 주문해요. POST를 세 번 보내면 1번, 2번, 3번 주문이 만들어져요. 1번 주문은 출고를 마쳐서 PATCH로 상태를 완료로 바꿔요. 3번 고객은 주문을 취소해서 DELETE를 보내고, 204가 와요. 마지막으로 GET /orders를 보내면 완료된 1번과 접수 상태인 2번만 남아 있어요. 화살표 키로 넘기면 요청이 하나씩 강조돼요.")

o = [sec("x_twice")] + head(P9, "주문 버튼을 두 번 누르면 주문이 두 건 생겨요")
rows = []
for k in (0, 1, 2):
    c_, out_, _ = cmdout("twice", k)
    rows.append(("cmd", c_))
    rows += kinds(out_)
tt_ = Term(96, 196, 1728, rows, fit(rows, 1728, 22), "요청을 보내는 터미널 · 같은 POST를 두 번")
o.append(tt_.html())
o.append(tt_.box(1, 1, '"id": 1', REQ))
o.append(tt_.box(1, 3, '"id": 2', RED))
cols = [("메서드", 260), ("같은 요청을 두 번 보내면", 760), ("다시 보낼 때", 708)]
TR = [("POST", "주문이 두 건 생겨요 (1번, 2번)", "요청이 끝날 때까지 버튼을 막아 둬요"),
      ("PUT", "두 번 모두 보낸 값으로 바뀌어 결과가 같아요", "다시 보내도 괜찮아요"),
      ("PATCH", "상태를 완료로 바꾸는 요청이면 결과가 같아요", "수량을 1 늘리는 요청이면 2가 늘어요"),
      ("DELETE", "첫 번째는 204, 두 번째는 404", "상태 코드만 다르고, 주문은 지워져 있어요")]
colors = {(0, 0): REQ, (1, 0): REQ, (2, 0): REQ, (3, 0): REQ, (0, 1): RED}
o.append(table(96, tt_.top + tt_.h + 40, 1728, cols, [[e(c) for c in r] for r in TR], 26, 76, attrs=STAGGER(2, 120), colors=colors, mono_cols=(0,)))
W("x_twice", o, "고객이 주문 버튼을 빠르게 두 번 누르면 같은 POST가 두 번 전송돼요. 서버는 POST를 받을 때마다 새 주문을 만들어서, 내용이 같은 1번과 2번 주문이 생겨요. 같은 PUT을 두 번 보내면 두 번 모두 보낸 값으로 바뀌니 결과가 같아요. 상태를 완료로 바꾸는 PATCH도 두 번 보낸 결과가 같아요. 하지만 수량을 1 늘리는 PATCH는 두 번 보내면 2가 늘어요. HTTP 표준에서는 PUT과 DELETE를 여러 번 보내도 결과가 같은 메서드로 정했고, PATCH는 여기에 넣지 않았어요. 같은 DELETE를 두 번 보내면 처음에는 204, 두 번째에는 404가 오지만 주문이 지워진 결과는 같아요. POST를 보내는 버튼은 요청이 끝날 때까지 다시 누르지 못하게 막아 둬요. 표의 PUT, PATCH, DELETE도 같은 요청을 두 번씩 보내 확인했어요.")

o = [sec("x_members")] + head(P9, "회원 API의 메서드와 주소를 정해 봐요")
cols = [("하고 싶은 일", 520), ("주소에 동사를 적은 방식", 560), ("REST 방식", 648)]
MR = [("회원 목록 조회", "GET /getMembers", "GET /members"),
      ("회원 가입", "POST /createMember", "POST /members"),
      ("7번 회원 조회", "GET /getMember?id=7", "GET /members/7"),
      ("7번 회원 전화번호 바꾸기", "POST /updatePhone?id=7", "PATCH /members/7"),
      ("7번 회원 탈퇴", "POST /removeMember?id=7", "DELETE /members/7")]
rowsx = "".join(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                + p(f"width:520px;flex:none;font-size:28px;color:{INK}", e(a))
                + p(f"width:560px;flex:none;font-family:{MONO};font-size:25px;color:{GRAY};text-decoration:line-through", e(b))
                + p(f"width:648px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{SRV}", e(c), fade(2)) + '</div>' for a, b, c in MR)
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">'
         + f'<div style="height:56px;display:flex;flex-direction:row;align-items:center">' + "".join(p(f"width:{w_}px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(t_)) for t_, w_ in cols) + '</div>'
         + rowsx + '</div>')
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:760px;width:1728px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;align-items:center;padding:0 36px">'
         + p(f"font-size:28px;color:{INK}", "정답을 보기 전에 REST 방식의 메서드와 주소를 직접 적어 보세요") + '</div>')
o.append(caption(900, "주소 다섯 개가 /members와 /members/7 두 개로 줄었어요", 3))
W("x_members", o, "SQL 1강의 회원 테이블을 웹에서 조회하고 수정한다고 생각하고 회원 API의 메서드와 주소를 정해요. 가운데 열은 기능마다 주소에 동사를 적은 방식이에요. 정답을 보기 전에 오른쪽 열을 직접 적어 봐요. 회원 목록 /members에는 GET과 POST를, 회원 한 명 /members/7에는 GET, PATCH, DELETE를 보내요. 전화번호 하나만 바꾸니 PUT보다 PATCH가 맞아요. 주소를 정하는 연습이라 실행 결과는 없어요.")

# pick a number: seven requests to a library API, first without the answers and then with them
PICK = [("빌린 기록을 새로 만들었어요", "POST /loans", "201", "새 데이터가 생겼어요", GR),
        ("99번 책이 없어요", "GET /books/99", "404", "주소의 번호를 고쳐요", OR),
        ("기록을 지웠고, 응답에 보낼 내용이 없어요", "DELETE /loans/1", "204", "응답에 본문이 없어요", GR),
        ("JSON인데 Content-Type이 빠졌어요", "POST /loans", "415", "헤더를 추가해요", OR),
        ("책 목록을 가져왔어요", "GET /books", "200", "응답 본문에 목록이 있어요", GR),
        ("책 목록 주소에 DELETE를 보냈어요", "DELETE /books", "405", "메서드를 바꿔요", OR),
        ("JSON 끝에 쉼표가 하나 남았어요", "POST /loans", "400", "본문을 고쳐요", OR)]


def pick_rows(answers):
    out = []
    for k, (what, req, n, why_, c) in enumerate(PICK):
        out.append(f'<div style="height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:60px;flex:none;font-family:{MONO};font-size:28px;color:{GRAY}", str(k + 1))
                   + p(f"width:640px;flex:none;font-size:30px;font-weight:700;color:{INK}", e(what))
                   + p(f"width:380px;flex:none;font-family:{MONO};font-size:26px;color:{REQ}", e(req))
                   + p(f"width:150px;flex:none;font-family:{MONO};font-size:44px;font-weight:900;color:{c if answers else GRAY}", n if answers else "?", fade(k + 1) if answers else "")
                   + p(f"flex:1;font-size:28px;color:{INK}", e(why_) if answers else "", fade(k + 1) if answers else "") + '</div>')
    return f'<div style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


o = [sec("x_pick")] + head(P9, "상황에 맞는 상태 코드를 골라 봐요")
o.append(pick_rows(False))
o.append(p(f"position:absolute;left:96px;top:850px;font-size:28px;font-weight:700;color:{SUB}", "보기"))
for k, (n, c) in enumerate((("200", GR), ("201", GR), ("204", GR), ("400", OR), ("404", OR), ("405", OR), ("415", OR))):
    o.append(p(f"position:absolute;left:{260 + k * 150}px;top:838px;width:126px;height:62px;box-sizing:border-box;border:3px solid {c};border-radius:12px;background:#FFFFFF;font-family:{MONO};font-size:34px;font-weight:700;line-height:56px;text-align:center;color:{c}", n))
o.append(caption(930, "첫 자리부터 정해요. 요청을 처리했으면 2, 보낸 요청을 고쳐야 하면 4로 시작해요", 0))
W("x_pick", o, "지금까지는 상태 코드를 보고 뜻을 읽었는데, 이번에는 상황을 보고 알맞은 상태 코드를 골라요. 도서관 API이고, 보기의 상태 코드는 한 번씩만 써요. 첫 자리부터 정하면 쉬워요. 요청을 처리했으면 2로, 보낸 요청을 고쳐야 하면 4로 시작해요. 일곱 가지 가운데 성공이 셋, 요청을 고쳐야 하는 경우가 넷이에요. 종이에 상태 코드와 그렇게 고른 이유를 적은 다음 넘겨요.")

o = [sec("x_pick_a")] + head(P9, "2xx는 응답 내용으로, 4xx는 고칠 곳으로 구분해요")
o.append(pick_rows(True))
o.append(caption(850, "4xx 네 가지는 고칠 곳이 달라요. 400은 본문, 404는 주소, 405는 메서드, 415는 헤더예요", 7))
o.append(p("position:absolute;left:96px;top:906px;width:1728px;font-size:26px;line-height:1.5;color:%s" % SUB, "뒤 강의에 나오는 상태 코드까지 모아 고르는 연습은 FastAPI 27강에 있어요", fade(7)))
W("x_pick_a", o, "하나씩 넘기며 맞춰 봐요. 성공한 세 경우는 응답 내용으로 구분해요. 목록을 보냈으면 200, 새 데이터를 만들었으면 201, 보낼 내용이 없으면 204예요. 4로 시작하는 네 경우는 고칠 곳이 달라요. 쉼표가 남은 본문은 400, 주소의 99번은 404, 목록에 보낸 DELETE는 405, 빠진 헤더는 415예요. 연습 서버에 같은 종류의 요청을 보내면 이 상태 코드가 그대로 와요. 명령은 강의 글의 실습 6번에 있어요. 로그인이나 요청 제한을 만들면 401, 403, 429도 쓰게 되고, FastAPI 27강에서 그때까지 나온 상태 코드를 모아 다시 골라요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "문제가 생겼을 때 확인할 것")
cols = [("메시지", 700), ("원인", 520), ("해결", 508)]
TRB = [("curl: (7) Failed to connect", "서버가 꺼졌거나 포트가 달라요", "서버 터미널과 포트를 확인해요"),
       ("zsh: no matches found", "zsh가 ?를 파일을 찾는 기호로 읽어요", "주소를 큰따옴표로 감싸요"),
       ("415 Content-Type이 application/json이 아니에요", "-H나 headers를 빠뜨렸어요", "-H \"Content-Type: application/json\""),
       ("400 본문이 JSON 형식이 아니에요", "작은따옴표, 끝 쉼표, 빠진 JSON.stringify", "자바스크립트 7강의 JSON 문법에 맞춰요"),
       ("405 Method Not Allowed", "그 주소에서 쓸 수 없는 메서드예요", "Allow 헤더에 적힌 메서드를 써요"),
       ("TypeError: fetch failed", "서버에 연결하지 못했어요", "서버를 켜고 주소를 확인해요"),
       ("501 Unsupported method", "http.server는 POST를 처리하지 못해요", "주문은 연습 서버로 보내요")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 24, 88, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "지금까지 나온 오류를 표로 모았어요. 메시지로 찾아서 원인과 해결 방법을 확인해요. 상태 코드가 없는 curl (7)과 fetch failed는 서버에 연결하지 못한 경우예요. zsh의 오류는 요청을 보내기 전에 셸에서 났어요. 4로 시작하는 줄은 요청을 고치고, 501은 서버에 그 요청을 처리하는 코드가 없는 경우예요.")

o = [sec("recap")] + head(PW, "하려는 일에 따라 쓰는 명령")
RCP = [("상태 코드와 헤더 확인하기", "curl -i, -v", "curl -i localhost:8000/products/2", CLI),
       ("새 데이터 만들기", "POST → 201", "curl --json '{\"productId\": 1, \"qty\": 2}' localhost:8000/orders", REQ),
       ("일부 필드만 바꾸기", "PATCH → 200", "curl -X PATCH …/orders/1 --json '{\"status\": \"완료\"}'", REQ),
       ("삭제하기", "DELETE → 204", "curl -i -X DELETE localhost:8000/orders/1", REQ),
       ("조건에 맞는 데이터만 받기", "쿼리", "curl \"localhost:8000/products?maxPrice=5000\"", HDR),
       ("자바스크립트에서 보내기", "fetch", 'fetch(url, { method, headers, body })', SRV)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:520px;font-size:28px;color:{INK}", e(when)) + p(f"width:300px;font-family:{MONO};font-size:26px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:22px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "오늘은 요청을 보내고 응답을 읽었어요. 이런 요청을 받는 서버는 3강부터 FastAPI로 만들어요.") + '</div>')
W("recap", o, "하려는 일에 따라 무엇을 쓰는지 정리해요. 상태 코드와 헤더를 보려면 curl에 -i나 -v를 붙여요. 새 데이터를 만들 때는 POST를 쓰고 201이 와요. 일부 필드만 바꿀 때는 PATCH, 지울 때는 DELETE를 쓰고 204가 와요. 조건은 쿼리로 붙이고 주소를 큰따옴표로 감싸요. 자바스크립트에서는 fetch의 두 번째 인자에 메서드, 헤더, 본문을 적어요. 3강부터는 이런 요청을 받는 서버를 FastAPI로 만들어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "HTTP 요청을 보내고 읽을 때 쓰는 것")
CA = [("-i", "응답의 상태 줄과 헤더까지"), ("-v", "보낸 요청(>)과 받은 응답(<)"), ("-X 메서드", "GET이 아닌 메서드 정하기"), ('-H "이름: 값"', "헤더 하나 추가하기"),
      ("-d '본문'", "본문 보내기 (바깥은 작은따옴표)"), ("--json '본문'", "-X POST, -H 두 개, -d를 한 번에"), ("\"주소?a=1\"", "쿼리가 있는 주소는 큰따옴표로 감싸기")]
CB = [("GET POST PUT PATCH DELETE", "조회, 생성, 전체 수정, 일부 수정, 삭제"), ("2xx 3xx 4xx 5xx", "성공, 다른 곳 안내, 요청 오류, 서버 오류"),
      ("200 201 204", "성공, 새로 만듦, 본문 없음"), ("400 404 405 415", "고칠 곳: 본문, 주소, 메서드, Content-Type"),
      ("/orders · /orders/1", "목록과 한 건 (REST)"), ("res.ok", "상태 코드가 200번대일 때만 true")]


def sheet(x, title, color, rows, kw=330):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", e(title))]
    y = 250
    for a_, b_ in rows:
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:{kw}px;flex:none;font-family:{MONO};font-size:23px;font-weight:700;color:{color};white-space:nowrap", e(a_))
                   + p(f"flex:1;font-size:24px;color:{INK};word-break:keep-all", e(b_)) + '</div>')
        y += 88
    return out


o += sheet(96, "curl 옵션", CLI, CA, 280)
o += sheet(984, "HTTP 용어", REQ, CB, 400)
W("cheatsheet", o, "실습에서 쓴 curl 옵션과 HTTP 용어를 한 장에 모았어요. 왼쪽은 curl 옵션이에요. -i와 -v로 응답과 요청을 확인하고, -X, -H, -d로 메서드, 헤더, 본문을 정해요. --json은 이 세 옵션을 대신해요. 오른쪽에는 메서드 다섯 개, 상태 코드의 종류와 자주 보는 코드, REST 주소, fetch의 res.ok가 있어요. fetch는 404에도 오류를 내지 않으니 res.ok를 직접 확인해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "HTTP가 필요한 이유", "why", "start"), ("Search", RESP, "요청과 응답 읽기", "first", "dash_v"),
         ("PaperPlane", REQ, "메서드로 작업 구분하기", "post", "methods"), ("Activity", OR, "상태 코드 읽기", "codes", "who"),
         ("Settings", HDR, "헤더와 쿼리", "ctype", "json"), ("Link", SRV, "REST로 주소 정하기", "rest", "api"),
         ("Code", SRV, "fetch로 보내기", "fetch", "fetchmap"), ("Warning", RED, "자주 나는 오류", "e_json", "e_typo"),
         ("Star", TEAL, "실제 상황", "x_flow", "x_pick_a")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "big", "start", "first", "url", "dash_i", "dash_v", "post", "msg", "patch", "put", "delete", "methods",
        "codes", "who", "ctype", "headers", "query", "json", "rest", "api", "fetch", "fetchmap",
        "e_json", "e_body", "e_404", "e_conn", "e_typo", "x_flow", "x_twice", "x_members", "x_pick", "x_pick_a", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 5) * 884, 210 + (i % 5) * 132
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:112px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:980px;top:{210 + 4 * 132 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽에는 문제 해결 표, 명령 정리, 한 장 요약이 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 React 13강의 파이썬 서버에 POST를 보내 501을 받아 보고 연습 서버를 실행해요. 2파트에서는 curl의 -i와 -v로 요청과 응답을 읽고, 3파트에서는 주문을 만들고 수정하고 지우면서 메서드를 배워요. 4파트는 상태 코드, 5파트는 헤더와 쿼리, 6파트는 REST 방식으로 주소를 정하는 방법이에요. 7파트에서는 같은 요청을 fetch로 보내요. 8파트에서는 자주 나는 오류를 고치고, 9파트에서는 주문을 처리하는 과정을 따라간 뒤 상황에 맞는 상태 코드를 골라요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-19T16:00:00Z"}, "lists": "js", "title": "HTTP와 REST 기초", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
