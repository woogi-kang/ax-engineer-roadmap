# Slides of deck 107, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8 = "5. Server Action도 POST", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"


def short_id(v, n=10):
    return v[:n] + "…"


# =====================================================================================================================
# Part 5: a Server Action is a POST too
# =====================================================================================================================
o = [sec("sa1")] + head(P5, "품절 버튼을 누르면 브라우저가 /admin에 POST를 보내요")
bA = Browser(96, 196, 560, "admin_before", url="localhost:3000/admin", h_css=470)
o.append(bA.html(bA.img("admin_clicked", fade(2))))
bt = RES["shots"]["admin_before"]["button"][3]["rect"]
cx_, cy_ = bA.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)
o.append(cursor(1, cx_, cy_))
o.append(cursor_off(2))
o.append(tag(96, 196 + bA.h + 40, "모카: 판매 중 → 품절", ACTC, 2, 26, lead=False))
CR = RES["click"]["requests"][0]
CS = RES["click"]["responses"][0]
SECS = [("General", [("Request URL", CR["url"], INK), ("Request Method", CR["method"], SND), ("Status Code", f'{CS["status"]} OK', OKC)]),
        ("Request Headers", [("accept", CR["headers"]["accept"], HDR), ("content-type", CR["headers"]["content-type"], HDR), ("next-action", CR["headers"]["next-action"], ACTC)]),
        ("Request Payload", [("", CR["body"], INK)])]
nh, nhh, ng = netp(720, 196, 1104, SECS, 21, attrs=rise(3), name="admin")
o.append(nh)
ya, ha = ng["next-action"]
o.append(box(4, 720 + 34, ya - 2, 1104 - 50, ha + 4, ACTC, 4, 8))
LG = [("out", l) for l in logl("click", "/admin", "toggleSoldOut")]
tg, tgh, tgl = term(720, 196 + nhh + 26, 1104, LG, 21, "npm run dev", rise(5))
o.append(tg)
FX = 16  # the ƒ glyph falls back to a wider font, measured on the capture
o.append(underline(5, FX + 720 + 24 + tw(LG[1][1][:LG[1][1].index("toggleSoldOut")], 21), FX + 720 + 24 + tw(LG[1][1][:LG[1][1].index("toggleSoldOut") + len("toggleSoldOut(3)")], 21), tgl(1) + 14, ACTC, 5))
W("sa1", o, "이제 11강에서 만든 Server Action을 HTTP 눈으로 다시 봐요. 관리 화면에서 모카의 판매 중 버튼을 누르면 품절로 바뀌어요. 이때 브라우저는 지금 페이지 주소인 /admin으로 POST 요청을 보내요. 헤더의 next-action에 어느 함수인지 번호가 적혀 있고, accept는 text/x-component, 화면 조각으로 답해 달라는 뜻이에요. 본문은 함수에 넘긴 인자 [3], 모카의 번호예요. dev 서버 터미널에도 POST /admin 200과 함께 그 요청이 부른 함수 toggleSoldOut(3)이 찍혀요. Server Action은 Next가 이 요청을 대신 만들어 주는 것이었어요." + SHOT + NET + DEVLOG)

o = [sec("sa2")] + head(P5, "같은 요청을 curl로 보내도 모카가 품절로 바뀌어요")
FS = 22
ah = C("action")["out"].split("\n")
rows = [("cmd", C("action")["cmd"]), ("ok2", ah[0])] + [("hdr", l) for l in ah[1:] if l.split(":")[0] in ("Cache-Control", "x-action-revalidated", "Content-Type")]
th, thh, tl, idx, wr = T(96, 196, 1180, rows, FS, "터미널")
o.append(th)
xa = tword(96, FS, wr, tl, "Next-Action")
o.append(underline(1, xa[0], xa[0] + xa[2], xa[1] + xa[3] - 4, ACTC, 5))
LG = [("out", l) for l in logl("action_curl", "/admin", "toggleSoldOut")]
tg, tgh, tgl = term(96, 196 + thh + 26, 1180, LG, FS, "npm run dev", rise(2))
o.append(tg)
bC = Browser(1330, 196, 494, "admin_curl", url="localhost:3000/admin", h_css=470, attrs=rise(3))
o.append(bC.html())
mr = RES["shots"]["admin_curl"]["li"][2]["rect"]
o.append(box(4, *bC.rect(mr, 2), ACTC, 4, 8))
o.append(why("버튼과 똑같은 요청을 직접 보내 보면 Server Action도 결국 HTTP 요청이라는 게 보여요", 5))
W("sa2", o, "브라우저가 보낸 요청을 curl로 똑같이 보내 봐요. 주소는 /admin, 메서드는 POST예요. Next-Action 헤더에 함수 번호를, Accept와 Content-Type은 브라우저와 같게, 본문은 [3]이에요. Origin 헤더는 다른 사이트에서 몰래 보낸 요청을 막으려고 Next가 확인하는 값이라 같이 적어요. 함수 번호는 프로젝트마다, dev와 build마다 달라서 내 번호는 .next/dev/server/app/admin/page/server-reference-manifest.json에서 toggleSoldOut 옆의 값을 찾아 넣어요. 보내면 200이 오고, dev 터미널에 버튼을 눌렀을 때와 같은 두 줄이 찍히고, 관리 화면을 새로 열면 모카가 품절이에요. 서버가 보기에 버튼과 이 curl은 같은 요청이에요. 응답 본문은 화면 조각 데이터라 읽을 일은 없어요." + TERM + " 응답 헤더는 상태 줄과 세 줄만 남겼어요." + SHOT)

o = [sec("sa3")] + head(P5, "JavaScript가 없어도 메뉴 추가 폼은 POST로 가요")
NR = RES["nojs"]["requests"][0]
NS = RES["nojs"]["responses"][0]
fd = []
for part in NR["body"].split("\r\n--")[0:]:
    mm = re.search(r'name="([^"]+)"\r\n\r\n(.*?)\r\n', part + "\r\n", re.S)
    if mm:
        fd.append((mm.group(1), mm.group(2)))
fdv = []
for k_, v_ in fd:
    if k_ == "$ACTION_1:0":
        v_ = v_.replace(json.loads(v_)["id"], short_id(json.loads(v_)["id"]))
    if k_ == "$ACTION_KEY":
        v_ = short_id(v_)
    fdv.append((k_, v_ if v_ else "(빈 값)", ACTC if k_.startswith("$ACTION") else INK))
SECS = [("General", [("Request URL", NR["url"], INK), ("Request Method", NR["method"], SND)]),
        ("Request Headers", [("content-type", "multipart/form-data; boundary=----WebKit…", HDR)]),
        ("Form Data", fdv),
        ("Response Headers", [("content-type ", NS["headers"]["content-type"], HDR)])]
nh, nhh, ng = netp(96, 196, 1120, SECS, 20, name="admin")
o.append(nh)
yA, hA = ng["$ACTION_1:0"]
o.append(box(1, 96 + 34, yA - 2, 1120 - 50, hA + 4, ACTC, 4, 8))
yN, hN = ng["name"]
o.append(box(2, 96 + 34, yN - 2, 1120 - 50, 2 * hN + 4, INK, 4, 8))
yR, hR = ng["content-type "]
o.append(box(3, 96 + 34, yR - 2, 1120 - 50, hR + 4, HDR, 4, 8))
bN = Browser(1280, 196, 544, "admin_nojs", url="localhost:3000/admin", h_css=560, attrs=rise(3))
o.append(bN.html())
LG = [("out", l) for l in logl("nojs", "/admin")]
tg, tgh, _, _, _ = T(1280, 196 + bN.h + 26, 544, LG, 18, "npm run dev", rise(4))
o.append(tg)
W("sa3", o, "Server Action을 받은 form은 JavaScript가 꺼져 있어도 돌아가요. Chromium에서 JavaScript를 끄고 관리 화면의 메뉴 추가 폼에 바닐라라떼, 5800을 넣어 보냈어요. 이번에는 브라우저가 HTML과 CSS 5강에서 본 보통 폼처럼 /admin에 POST를 보내요. content-type은 multipart/form-data, 폼 칸을 나눠 담는 모양이에요. Form Data에는 우리가 넣은 name과 price 말고도 $ACTION으로 시작하는 칸이 있어요. $ACTION_1:0의 id가 createMenu의 함수 번호예요. 헤더 대신 본문에 번호를 담은 거예요. 응답은 화면 조각이 아니라 HTML 페이지 전체이고, 바닐라라떼 메뉴를 추가했어요가 보여요. JavaScript가 있든 없든 Server Action은 POST 요청이에요." + NET + " 함수 번호와 $ACTION_KEY는 앞 열 자만 남기고 줄였어요. 화면은 JavaScript를 끈 Chromium에서 찍었어요." + DEVLOG)

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "우리 앱 안에서는 Server Action, 밖에서 부를 땐 Route Handler")
CMP = [("부르는 쪽", "우리 앱의 폼과 컴포넌트 (번호를 알면 밖에서도)", "누구나: Console, curl, 다른 앱"), ("주소", "페이지 주소 (POST /admin)", "내가 정한 주소 (/api/orders)"),
       ("어느 일인지", "Next-Action 헤더의 함수 번호", "메서드와 주소"), ("본문", "Next가 만들어요 ([3], FormData)", "내가 정해요 (JSON)"),
       ("응답", "화면 조각 (text/x-component)", "내가 정해요 (JSON과 상태 코드)")]
rows_ = [f'<div style="height:80px;display:flex;flex-direction:row;align-items:center">' + p("width:300px", "")
         + p(f"width:714px;font-size:32px;font-weight:900;color:{ACTC}", "Server Action (11~13강)") + p(f"flex:1;font-size:32px;font-weight:900;color:{SRV}", "Route Handler (14강)") + '</div>']
for k, (a_, b_, c_) in enumerate(CMP):
    rows_.append(f'<div style="height:112px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:300px;font-size:28px;font-weight:700;color:{SUB}", e(a_))
                 + p(f"width:714px;font-size:28px;color:{INK}", e(b_))
                 + p(f"flex:1;font-size:28px;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(caption(890, "관리 화면 버튼은 Server Action 그대로, 키오스크와 주방 화면은 /api/orders를 불러요", 2, SUB, 30))
W("cmp1", o, "두 가지를 나란히 놓아 봐요. Server Action은 우리 앱의 폼과 컴포넌트가 쓰라고 만든 함수예요. 번호를 알면 밖에서도 부를 수 있으니 값 검사는 여기서도 해요. 주소는 페이지 주소이고, 어느 함수인지는 Next-Action 헤더의 번호로 정해요. 본문과 응답 모양도 Next가 정해요. 그래서 우리 앱 안에서 쓰기에는 가장 편해요. Route Handler는 내가 주소와 메서드를 정하고 본문과 응답도 JSON으로 정해요. 누구나 부를 수 있어요. 관리 화면의 품절 버튼과 메뉴 추가는 Server Action 그대로 두고, 6강의 키오스크와 17강, 18강의 주방 화면처럼 다른 화면이나 다른 앱이 부를 일은 /api/orders로 해요.")

o = [sec("cmp2")] + head(P6, "참고 · axios는 JSON 바꾸기와 400 확인을 대신 해 줘요")
AX = RES["axios"]["code"].split("\n")
a0 = next(i for i, l in enumerate(AX) if l.startswith("const res"))
a1 = next(i for i, l in enumerate(AX) if l.startswith("await axios.delete"))
FCODE = POSTC[:12] + ["if (!res.ok) {", "  // 400, 404도 여기로 와요", "}"]
o.append(p(f"position:absolute;left:96px;top:190px;font-size:28px;font-weight:900;color:{SND}", "fetch (이 수업)"))
ef = Ed(96, 240, 840, FCODE, fname="fetch", fs=21, path="브라우저에 들어 있어요")
o.append(ef.html())
o.append(p(f"position:absolute;left:984px;top:190px;font-size:28px;font-weight:900;color:{GRAY}", f"axios {RES['axios']['version']} (참고)", rise(1)))
ea = Ed(984, 240, 840, AX[a0:a1], fname="axios-run.mjs", fs=21, path="npm install axios", attrs=rise(1))
o.append(ea.html())
OUTA = [("cmd", "node axios-run.mjs")] + [("out", l) for l in RES["axios"]["out"].strip().split("\n")]
ta, tah, tal = term(984, 240 + ea.h + 24, 840, OUTA, 20, "터미널", rise(2))
o.append(ta)
o.append(ea.under(3, ea.find("axios.post"), "axios.post", GRAY))
o.append(ea.under(4, ea.find("catch"), "catch (error)", ERRC))
W("cmp2", o, "참고로 axios라는 패키지도 많이 써요. 같은 주문을 axios로 보내면 객체를 그대로 넘겨도 axios가 JSON.stringify와 Content-Type을 대신 해 줘요. 응답 본문도 res.data에 이미 객체로 들어 있어요. 가장 큰 차이는 400이나 404가 오면 axios는 오류를 던져서 catch로 간다는 거예요. fetch는 그런 응답도 그냥 받아서 res.ok를 직접 봐야 했죠. 이 수업은 브라우저와 Next에 들어 있는 fetch를 써요. 설치가 필요 없고, 이 덱에서 본 요청 한 통의 모양이 그대로 보여요. 오른쪽 결과는 axios 1.22.0을 설치해 실제로 실행한 출력이에요. 회사 코드에서 axios를 보면 같은 요청을 다르게 쓴 것이라고 읽으면 돼요." + TERM)

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P7, "JSON.stringify를 빠뜨리면 본문이 [object Object]가 돼요")
c1, c1h, g1 = cons(96, 196, 980, [("in", RES["console"]["nostringify"]["code"])] + crow("nostringify"), 22)
o.append(c1)
NQ = RES["console"]["nostringify"]["requests"][0]
SECS = [("Request Headers", [("content-type", NQ["headers"]["content-type"], HDR)]), ("Request Payload", [("", NQ["body"], ERRC)])]
nh, nhh, ng = netp(1120, 196, 704, SECS, 22, attrs=rise(2), name="orders")
o.append(nh)
yb, hb = ng[""]
o.append(box(3, 1120 + 40, yb - 2, tw(NQ["body"], 22) + 16, hb + 4, ERRC, 4, 8))
o.append(tag(1120, 196 + nhh + 44, "객체를 글자로 바꾼 결과예요", ERRC, 3, 26, lead=False))
CF = ['body: JSON.stringify({ customer: "바다", items: [{ menuId: 1, qty: 1 }] }),']
cc, cch, _ = code_card(96, 196 + c1h + 60, 1728, [S("var", "body") + ": " + f'<span{MARK(4)} style="background:rgba(31,138,76,.35);border-radius:6px">' + S("var", "JSON") + "." + S("fn", "stringify") + "(</span>" + e(CF[0][len("body: JSON.stringify("):-3]) + f'<span{MARK(4)} style="background:rgba(31,138,76,.35);border-radius:6px">)</span>,'], 24, rise(4), title="고친 줄", lang="JS")
o.append(cc)
W("er1", o, "이제 자주 나는 실수를 봐요. 첫째, body에 객체를 그대로 넣었어요. fetch는 객체를 JSON으로 바꿔 주지 않고 글자로 바꾸는데, 객체를 글자로 바꾸면 [object Object]가 돼요. 오른쪽처럼 Content-Type은 JSON이라고 해 놓고 실제 본문은 [object Object]가 가요. 서버의 request.json()은 이걸 JSON으로 읽지 못해서 .catch가 null을 주고, zod가 400과 주문 내용을 확인해 주세요를 돌려줘요. 400이 나오면 먼저 보낸 본문을 의심해요. body를 JSON.stringify로 감싸면 고쳐져요." + CONS + NET)

o = [sec("er2")] + head(P7, "method를 빠뜨리면 GET이라 body를 못 보내요")
c2, c2h, g2 = cons(96, 196, 1200, [("in", RES["console"]["nomethod"]["code"])] + crow("nomethod"), 24, tid="er2c")
o.append(c2)
yU, hU = g2[1]
o.append(f'<div id="er2u" style="position:absolute;left:96px;top:{yU}px;width:1200px;height:{hU}px"></div>')
o.append(shake(1, "er2c"))
o.append(card(1340, 196, 484, 330, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "method를 안 적으면 GET이에요")
              + p(f"margin-top:12px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "GET은 본문이 없는 요청이라 fetch가 보내기 전에 멈춰요"), 2, ERRC))
o.append(card(1340, 560, 484, 200, p(f"font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "요청이 나가지 않아서 dev 터미널에는 아무 줄도 없어요"), 3, GRAY))
cc, cch, _ = code_card(96, 196 + c2h + 60, 1200, [f'<span{MARK(4)} style="background:rgba(31,138,76,.35);border-radius:6px">' + S("var", "method") + ": " + S("str", '"POST"') + ",</span>"], 26, rise(4), title="빠진 줄", lang="JS")
o.append(cc)
W("er2", o, "둘째, method를 빠뜨렸어요. fetch는 method를 적지 않으면 GET으로 보내요. GET은 읽기라서 본문이 없는 요청이에요. 그런데 body가 있으니 Chrome의 fetch가 요청을 보내기도 전에 TypeError를 던져요. 메시지는 GET이나 HEAD 요청은 본문을 가질 수 없다는 뜻이에요. 요청이 나가지 않았으니 dev 서버 터미널에는 아무 줄도 안 찍혀요. 서버 로그가 조용하면 요청이 서버에 닿지도 않았다는 신호예요. method: \"POST\"를 적으면 고쳐져요. 이 메시지는 Chrome의 것이에요. 다른 브라우저나 Node.js의 fetch는 문구가 달라요." + CONS)

o = [sec("er3")] + head(P7, "204에 res.json()을 부르면 SyntaxError가 나요")
c3, c3h, g3 = cons(96, 196, 940, [("in", RES["console"]["json204"]["code"])] + crow("json204"), 22)
o.append(c3)
y3, h3 = g3[2]
o.append(underline(1, 96 + 52, 96 + 52 + tw(crow("json204")[1][1], 22), y3 + h3 - 10, ERRC, 5))
FS = 20
d2 = C("delete_204")["out"].split("\n")
rows = [("cmd", C("delete_204")["cmd"]), ("ok2", d2[0]), ("dim", "(본문 없음)")]
th, thh, tl, idx, wr = T(1070, 196, 754, rows, FS, "터미널 · 21쪽의 204", rise(2))
o.append(th)
o.append(tag(1070, 196 + thh + 44, "읽을 JSON이 없어요", ERRC, 2, 26, lead=False))
o.append(card(96, 196 + c3h + 60, 1728, 120, p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "204는 res.status나 res.ok만 봐요. 지웠는지는 그걸로 충분해요"), 3, OKC, pad="30px 34px"))
W("er3", o, "셋째, DELETE의 응답에 습관처럼 res.json()을 불렀어요. 21쪽에서 본 대로 DELETE는 204, 본문 없는 응답이에요. res.json()은 빈 본문을 JSON으로 읽으려다 Unexpected end of JSON input, JSON이 시작하자마자 끝났다는 SyntaxError를 던져요. 지우기는 서버에서 이미 됐는데 화면 코드만 멈춘 거예요. 204는 res.status나 res.ok만 보면 돼요. 받은 응답마다 res.json()을 부르는 코드를 만들 때는 상태가 204인지 먼저 확인해요." + CONS + TERM)

o = [sec("er4")] + head(P7, "return을 빠뜨리면 500인데 주문은 저장돼요")
NRL = RES["files"]["noreturn"].split("\n")
en = Ed(96, 196, 900, NRL[32:41], fname="route.ts", fs=23, start=33, path="next-cafe › app › api › orders › route.ts", squig={2: "Response.json(order, { status: 201 });"})
o.append(en.html())
o.append(tag(96, 196 + en.h + 40, "return이 없어서 만든 응답을 버려요", ERRC, None, 26, lead=False))
FS = 19
LE = logl("noreturn", "POST /api", "⨯")
rows = [("cmd", C("noreturn")["cmd"]), ("err", status("noreturn")), ("out", "")] + [srow(l) for l in LE]
th, thh, tl, idx, wr = T(1040, 196, 784, rows, FS, "터미널 · 응답과 dev 로그", rise(1))
o.append(th)
rows2 = [("cmd", C("noreturn_get")["cmd"]), ("out", C("noreturn_get")["out"].strip())]
t2, t2h, t2l, idx2, wr2 = T(1040, 196 + thh + 24, 784, rows2, FS, "터미널 · 목록 다시 읽기", rise(2))
o.append(t2)
o.append(tag(1040, 196 + thh + 24 + t2h + 40, "500인데 주문은 들어가 있어요", ERRC, 2, 26, lead=False))
cc, cch, _ = code_card(96, 196 + en.h + 100, 900, ["    " + f'<span{MARK(3)} style="background:rgba(31,138,76,.35);border-radius:6px">' + S("ctl", "return") + "</span> " + S("var", "Response") + "." + S("fn", "json") + "(" + S("var", "order") + ", { " + S("var", "status") + ": " + S("num", "201") + " });"], 22, rise(3), title="고친 줄", lang="TS")
o.append(cc)
W("er4", o, "넷째는 서버 쪽 실수예요. POST에서 Response.json 앞의 return을 빠뜨렸어요. 응답을 만들기는 했는데 돌려주지 않고 버린 거예요. 함수가 아무것도 돌려주지 않으니 Next가 500으로 답하고, dev 터미널에 No response is returned from route handler, Response를 받아야 하는데 undefined를 받았다는 오류를 찍어요. 그런데 목록을 다시 읽어 보면 주문은 들어가 있어요. addOrder는 이미 orders.json에 저장했거든요. 손님은 실패한 줄 알고 다시 보내서 주문이 두 번 들어갈 수 있어요. 500이 나왔다고 아무 일도 안 일어난 게 아니에요. return을 붙이면 고쳐져요. VS Code는 이 줄에 빨간 줄을 긋지 않아요. 빨간 물결선은 문제의 줄을 짚으려고 그렸어요." + TERM + " 오류 줄은 작업용 프로젝트의 route.ts에서 return을 잠시 지우고 받은 실제 메시지예요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P8, "관리 화면에서 품절로 바꾸면 주문 API도 바로 400이에요")
FS = 19
rows = http_rows("s_post1", keep=(), blank=False)
th, thh, tl, idx, wr = T(96, 196, 1180, rows, FS, "터미널 · npm start")
o.append(th)
bS = Browser(1330, 196, 494, "start_admin_before", url="localhost:3000/admin", h_css=470)
o.append(bS.html(bS.img("start_admin_soldout", fade(2))))
bt = RES["shots"]["start_admin_before"]["button"][4]["rect"]
cx_, cy_ = bS.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)
o.append(cursor(1, cx_, cy_))
o.append(cursor_off(2))
o.append(tag(1330, 196 + bS.h + 40, "녹차: 판매 중 → 품절", ACTC, 2, 26, lead=False))
rows2 = http_rows("s_post2", keep=(), blank=False)
t2, t2h, t2l, idx2, wr2 = T(96, 196 + thh + 30, 1180, rows2, FS, "터미널 · 같은 주문을 다시", rise(3))
o.append(t2)
xx = tword(96, FS, wr2, t2l, "녹차는 지금 품절이에요")
o.append(underline(4, xx[0], xx[0] + xx[2], xx[1] + xx[3] - 4, ERRC, 5))
o.append(card(96, 196 + thh + 30 + t2h + 40, 1180, 150, p(f"font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "toggleSoldOut의 updateTag(\"menus\")가 getMenus의 저장을 지워서, API도 새 메뉴를 읽어요"), 5, SRV))
W("rt1", o, "실제 가게처럼 npm run build 뒤 npm start로 띄우고 써 봐요. 녹차를 주문하면 201이 와요. 그런데 녹차가 다 떨어져서 관리 화면에서 품절 버튼을 눌렀어요. 같은 주문을 다시 보내면 바로 400, 녹차는 지금 품절이에요가 와요. getMenus는 7강에서 1시간 저장을 붙였는데 어떻게 바로 알았을까요? 13강의 toggleSoldOut이 updateTag(\"menus\")로 menus 꼬리표가 붙은 저장을 지웠기 때문이에요. 다음 주문에서 addOrder가 getMenus를 부르면 menus.json을 새로 읽어요. 화면의 Server Action과 주문 API가 같은 메뉴 데이터를 보고 있어요." + TERM + " 응답 헤더는 상태 줄만 남겼어요." + SHOT)

o = [sec("rt2")] + head(P8, "menus.json을 손으로 고치면 계속 품절일 수 있어요")
HE = RES["files"]["handEdited"].split("\n")
h0 = next(i for i, l in enumerate(HE) if '"name": "녹차"' in l) - 2
eh = Ed(96, 196, 640, HE[h0:h0 + 7], fname="menus.json", fs=24, start=h0 + 1, path="next-cafe › data › menus.json")
o.append(eh.html())
o.append(eh.boxw(1, eh.find("soldOut"), '"soldOut": false', OKC))
o.append(tag(96, 196 + eh.h + 40, "손으로 판매 중으로 고치고 저장", FIL, 1, 26, lead=False))
FS = 19
rows = http_rows("s_post3", keep=(), blank=False) + [("out", "")] + http_rows("s_reval", keep=(), blank=False) + [("out", "")] + http_rows("s_post4", keep=(), blank=False)
th, thh, tl, idx, wr = T(780, 196, 1044, rows, FS, "터미널 · npm start")
o.append(th)
for k, (nd, c_, nth) in enumerate([('"녹차는 지금 품절이에요"', ERRC, 0), ('{"revalidated":true}', SRV, 0), ("201 Created", OKC, 0)]):
    xx = tword(780, FS, wr, tl, nd, nth)
    o.append(box(2 + k, xx[0] - 3, xx[1] + 2, xx[2] + 6, xx[3] - 4, c_, 4, 6))
o.append(card(96, 196 + eh.h + 110, 640, 240, p(f"font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "getMenus는 1시간 저장(7강)이라 옛 메뉴를 봐요. 파일만 고치면 Next는 몰라요")
              + p(f"margin-top:12px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "관리 화면 버튼을 쓰거나 /api/revalidate/menus를 열어요"), 5, SRV))
W("rt2", o, "이번에는 관리 화면 대신 data/menus.json을 손으로 열어 녹차의 soldOut을 false로 고쳤어요. 그런데 주문을 보내면 여전히 녹차는 지금 품절이에요가 와요. getMenus는 7강에서 붙인 1시간 저장이라, 파일이 바뀐 것을 모르고 저장해 둔 옛 메뉴를 써요. 관리 화면 버튼은 updateTag로 저장을 지웠지만 손으로 고친 파일은 아무도 알려 주지 않았어요. 7강에서 만든 /api/revalidate/menus를 열면 revalidated true가 오고, 다시 보낸 주문은 201이에요. 메뉴는 되도록 관리 화면이나 API로 바꾸고, 파일을 직접 고쳤다면 저장을 지워요." + TERM + " 응답 헤더는 상태 줄만 남겼어요.")

o = [sec("rt3")] + head(P8, "orders.json의 쉼표 하나로 목록 API가 500이에요")
BR = RES["files"]["broken"].rstrip("\n").split("\n")
eb = Ed(96, 196, 1728, BR, fname="orders.json", fs=22, path="next-cafe › data › orders.json")
o.append(eb.html())
xb = eb.cx(1, BR[1][:-1])
o.append(box(1, xb - 2, eb.ly(1) + 3, tw(",", eb.fs) + 6, eb.fs * 1.5 - 6, ERRC, 4, 6))
FS = 19
LE = [l for l in RES["log"]["broken"].split("\n") if l.strip() and "POST" not in l]
rows = [("cmd", C("broken")["cmd"]), ("err", status("broken")), ("out", "")] + [srow(l) for l in LE]
th, thh, tl, idx, wr = T(96, 196 + eb.h + 30, 1100, rows, FS, "터미널 · 응답과 dev 로그", rise(2))
o.append(th)
jg = next(j for j, (k, l) in enumerate(wr) if "getOrders" in l)
o.append(box(3, 108, tl(jg) - 15, tw(wr[jg][1], FS) + 26, 30, SRV, 4, 8))
rows2 = [("cmd", C("fixed")["cmd"]), ("out", C("fixed")["out"].strip())]
t2, t2h, t2l, idx2, wr2 = T(1236, 196 + eb.h + 30, 588, rows2, FS, "쉼표를 지운 뒤", rise(4))
o.append(t2)
o.append(card(1236, 196 + eb.h + 30 + t2h + 30, 588, 220, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "JSON은 마지막 칸 뒤에 쉼표를 못 둬요(자바스크립트 7강). 500이면 dev 로그의 at 줄로 파일을 찾아요"), 4, GRAY))
W("rt3", o, "주문 목록을 정리하려고 orders.json을 손으로 고치다 마지막 칸 뒤에 쉼표를 남겼어요. 자바스크립트 7강에서 본 대로 JSON은 끝 쉼표를 허락하지 않아요. GET /api/orders를 부르면 500이 와요. 500은 서버 코드가 터졌다는 뜻이니 브라우저가 아니라 dev 터미널을 봐요. SyntaxError와 함께 at getOrders (data/orders.ts:27:15) 줄이 있고, 아래 코드 조각이 JSON.parse 줄을 짚어요. 우리 코드의 getOrders가 orders.json을 읽다 터졌다는 뜻이에요. 쉼표를 지우거나 []로 되돌리면 다시 읽혀요. 실제 가게라면 사람이 파일을 직접 고치지 않게 데이터베이스를 써요. 그건 백엔드 수업에서 다뤄요." + TERM + " 오류 줄은 작업용 프로젝트의 orders.json을 잠시 이렇게 바꾸고 받은 실제 메시지예요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("405 Method Not Allowed", "그 메서드의 함수가 없어요", "메서드, 주소, 함수 이름 확인"),
      ("404와 HTML 본문", "그 주소에 route.ts가 없어요", "폴더와 파일 이름 확인"),
      ('400 {"error":"주문 내용을 확인해 주세요"}', "zod 검사, [object Object] 본문", "JSON.stringify, qty 1 이상"),
      ('404 {"error":"없는 주문이에요"}', "없는 번호, 이미 지운 번호", "GET으로 번호 확인"),
      ("TypeError: …GET/HEAD method cannot have body", "fetch에 method를 빠뜨렸어요", 'method: "POST"'),
      ("SyntaxError: Unexpected end of JSON input", "204에 res.json()", "res.status만 봐요"),
      ("No response is returned from route handler", "return을 빠뜨렸어요. 저장은 됐어요", "return Response.json(…)"),
      ("500 · SyntaxError … is not valid JSON", ".catch 없음, 또는 orders.json이 깨짐", ".catch(() => null), 쉼표"),
      ("손으로 품절을 풀었는데 계속 400", "getMenus가 1시간 저장(7강)", "버튼, /api/revalidate/menus")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{MONO};font-size:21px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:540px;font-size:24px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:24px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "요청이 막히면 이 표를 봐요. 왼쪽에서 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 넷은 1, 3, 4파트에서 본 응답이에요. 가운데 셋은 7파트의 함정이고, 아래 둘은 7파트와 8파트에서 본 500과 계속 품절인 메뉴예요. .catch가 없는 request.json()은 잘못된 본문을 받으면 400 대신 500을 내요. 그래서 POST에 .catch(() => null)을 붙였어요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("주문 목록을 읽어요", "GET /api/orders", "200, await connection()", SND),
       ("주문을 넣어요", "POST /api/orders", "201, 이름과 가격은 서버가", SND),
       ("상태만 바꿔요", "PATCH /api/orders/1", "200, 없으면 404", SND),
       ("주문을 지워요", "DELETE /api/orders/1", "204, 본문 없음", SND),
       ("결과를 확인해요", "res.ok, res.status", "fetch는 404에도 안 멈춰요", OKC),
       ("응답을 통째로 봐요", "curl -i, curl -v", "상태 줄, 헤더, 본문", GRAY),
       ("우리 앱 버튼과 폼", "Server Action", "이것도 POST 요청", ACTC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:520px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:620px;font-family:{MONO};font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:26px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 목록은 GET, 넣기는 POST, 상태만 바꾸기는 PATCH, 지우기는 DELETE예요. 잘되면 각각 200, 201, 200, 204가 와요. fetch는 400이나 404에도 멈추지 않으니 res.ok와 res.status로 확인해요. 응답을 통째로 보고 싶으면 curl -i, 보내는 요청까지 보려면 curl -v를 써요. 우리 앱의 버튼과 폼은 Server Action 그대로 써요. 그것도 POST 요청이에요. 인증 헤더와 로그인, CORS, REST 설계 규칙, 데이터베이스는 다음에 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "보내는 쪽과 받는 쪽에 쓰는 줄")
CA = [("fetch", 'await fetch("/api/orders", {\n  method: "POST",\n  headers: { "Content-Type": "application/json" },\n  body: JSON.stringify(주문),\n});'),
      ("확인", "res.status · res.ok\n204면 res.json() 부르지 않기"),
      ("curl", "curl -i 주소\ncurl -i -X PATCH 주소/1 -H \"…\" -d '{…}'")]
CB = [("route.ts", "export async function POST(request: Request)\nawait request.json().catch(() => null)"),
      ("돌려주기", "Response.json(값, { status: 201 })\nnew Response(null, { status: 204 })"),
      ("하지 않기", "body에 객체 그대로\nreturn 빠뜨리기\n가격을 손님 값으로")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 56 + 40 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:136px;flex:none;font-size:28px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:23px;line-height:40px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "보내는 쪽", SND, CA, 880)
o += sheet(1016, "받는 쪽 (Route Handler)", SRV, CB, 808)
W("cheatsheet", o, "보내는 쪽과 받는 쪽에 쓰는 줄을 한 장에 모았어요. 왼쪽은 fetch와 curl이에요. method, headers, body 세 칸을 채우고, 결과는 res.status와 res.ok로 봐요. 오른쪽은 Route Handler예요. 메서드 이름으로 함수를 내보내고, request.json()에 .catch를 붙여 읽고, Response.json에 상태 코드를 적어 돌려줘요. 아래는 오늘 본 세 가지 실수예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SND, "가장 작은 예제", "min1", "min3"), ("Search", SND, "하나씩 보기", "methods", "curlopts"),
         ("Code", SRV, "쓰기 API 만들기", "routefile", "delete"), ("PaperPlane", ACTC, "Server Action도 POST", "sa1", "sa3"), ("Activity", OR, "비교하기", "cmp1", "cmp2"),
         ("Warning", RED, "오류와 함정", "er1", "er4"), ("Star", TEAL, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "methods", "status", "ctype", "fetchopts", "resok", "curlopts",
        "routefile", "get", "post", "fill", "r201", "patch", "delete", "sa1", "sa2", "sa3", "cmp1", "cmp2", "er1", "er2", "er3", "er4",
        "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 13강까지의 앱에 주문을 보내 보는 장면과 큰 그림이에요. 2파트는 curl로 GET 하나, Console로 POST 하나를 보내고 dev 서버 로그를 읽어요. 3파트는 메서드, 상태 코드, Content-Type, fetch와 curl의 세 칸, res.ok를 하나씩 봐요. 4파트는 주문 API를 GET, POST, PATCH, DELETE 차례로 만들어요. 5파트는 Server Action도 POST 요청이라는 것을 확인해요. 6파트는 Server Action과 Route Handler, fetch와 axios 비교, 7파트는 자주 나는 실수 넷, 8파트는 품절과 손으로 고친 파일, 깨진 orders.json이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T06:00:00Z"}, "lists": "js", "title": "HTTP 요청과 API 만들기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
