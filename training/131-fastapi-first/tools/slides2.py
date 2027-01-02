# Slides of the deck "첫 FastAPI 서버", part 5 to the end, then the order, the toc and deck.json. Run through gen.py.


def short(rows):
    """Keeps the command, the status line and the body of an -i output (the notes say the headers were cut)."""
    out, body = [], False
    for kind, t in rows:
        if kind in ("cmd", "ok", "err") or body:
            out.append((kind, t))
        if kind == "out" and t == "":
            body = True
    return [r for r in out if r[1] != ""]


def first_log(text):
    return next(r for r in srv_lines(text) if '"' in r[1])


S5 = DEV["s131"]

# =====================================================================================================================
# Part 5: reading the answers
# =====================================================================================================================
P5 = "5. curl로 응답 읽기"

o = [sec("curl_i")] + H(P5, "curl -i로 상태 줄, 헤더, 본문 읽기")
ci = step_of(S5, "curl -i localhost:8000/products")
rows = ROWS(ci["cmd"], scene_out(ci), wrap_keep(scene_out(ci), ['"soldOut":true'], 76, 94))
tc = tterm(96, 196, 1728, rows, 29, "터미널 2 · 요청")
o.append(tc.html())
o.append(tc.box(1, 1, "200 OK", RESP))
i_h0 = 2
i_blank = next(k for k, r in enumerate(rows) if k > 1 and r[1] == "")


def bracket(order, i0, i1, text, color, sub=None, x=1000):
    y0, y1 = tc.ly(i0) + 6, tc.ly(i1 + 1) - 6
    lab = f'<b style="font-size:28px;font-weight:900;color:{lt(color)}">{e(text)}</b>' + (f'<span style="margin-left:14px;font-size:22px;color:#C9D1D9">{e(sub)}</span>' if sub else "")
    return [f'<div{fade(order)} style="position:absolute;left:{x}px;top:{y0:.0f}px;width:14px;height:{y1 - y0:.0f}px;box-sizing:border-box;border:4px solid {lt(color)};border-left:none;border-radius:0 8px 8px 0"></div>',
            p(f"position:absolute;left:{x + 30}px;top:{(y0 + y1) / 2 - 21:.0f}px;white-space:nowrap", lab, fade(order))]


o += bracket(1, 1, 1, "상태 줄", RESP, "HTTP 버전, 상태 코드, 이유")
o += bracket(2, i_h0, i_blank - 1, "헤더", HDR, "보낸 서버, 본문의 길이와 형식")
o.append(tc.mark(2, next(k for k, r in enumerate(rows) if r[1].startswith("server:")), "server: uvicorn", HDR))
o.append(tc.mark(2, next(k for k, r in enumerate(rows) if r[1].startswith("content-type:")), "content-type: application/json", HDR))
o.append(tint(3, tc.x + 16, tc.ly(i_blank + 1), tc.w - 32, (len(rows) - i_blank - 1) * tc.fs * tc.lh, BODY, 0.22, dark=True))
o.append(tag(tc.x + 24, tc.top + tc.h + 36, "본문: read_products가 반환한 리스트. 한 줄이 길어서 접혀 보여요", BODY, 3, 26, lead=False))
o.append(caption(tc.top + tc.h + 100, "server 헤더에는 요청을 받은 프로그램이 나와요. uvicorn은 헤더 이름을 소문자로 보내요", 4))
W("curl_i", o, "2강에서 쓴 -i 옵션을 붙여 /products를 다시 요청해요. 맨 위 HTTP/1.1 200 OK가 상태 줄이고, 그 아래 이름과 값으로 된 줄이 헤더예요. 빈 줄 다음부터는 본문이에요. server: uvicorn은 요청을 받은 프로그램이 uvicorn이라는 뜻이에요. content-type: application/json은 본문의 형식이 JSON이라고 알려 주고, content-length: 225는 본문의 길이가 225바이트라고 알려 줘요. 2강 연습 서버는 Content-Type처럼 첫 글자를 대문자로 썼는데 uvicorn은 소문자로 보내요. 헤더 이름은 대소문자를 구분하지 않아서 뜻은 같아요.")

# the server log line
o = [sec("log")] + H(P5, "서버 로그 한 줄 읽기")
ln = first_log(ci["server"])[1]
big = Term(96, 200, 1728, [("info", ln)], 40, "터미널 1 · 서버")
o.append(big.html())
parts = [("▕", "막대 색: 청록은 INFO(알림)", "#39C5CF", 1), (ln.split()[1], "요청을 보낸 주소와 포트 번호", CLI, 2),
         ('"GET /products HTTP/1.1"', "받은 요청의 첫 줄", REQ, 3), (ln.split()[-1], "응답한 상태 코드", SRV, 4)]
ly0 = big.top + big.h + 40
for k, (wd, txt, c, od) in enumerate(parts):
    x_, y_, w_, h_ = big.word(0, wd)
    if wd == "▕":      # the glyph draws its bar on the right edge of the cell
        x_, w_ = x_ + w_ - 12, 20
    o.append(underline(od, x_, x_ + w_, y_ + h_ - 2, c if c != "#39C5CF" else TEAL, 6))
    ty = ly0 + (len(parts) - 1 - k) * 58
    o.append(poly([(x_ + w_ / 2, y_ + h_ + 4), (x_ + w_ / 2, ty + 18)], c if c != "#39C5CF" else TEAL, od, 3, 10))
    o.append(p(f"position:absolute;left:{x_ + w_ / 2 + 16:.0f}px;top:{ty}px;font-size:26px;font-weight:700;color:{c if c != '#39C5CF' else TEAL};white-space:nowrap", e(txt), fade(od)))
more = [first_log(step_of(S5, c)["server"]) for c in ("curl -i localhost:8000/products/2", "curl -i -X POST localhost:8000/products")]
pl = [l for l in clean(step_of(pr["steps"], "curl -i localhost:8000/products")["server"]).split("\n") if l.strip()]
yy = ly0 + 4 * 58 + 30
tl_ = tterm(96, yy, 1728, more, 26, "터미널 1 · 서버 · 같은 서버의 다른 로그", fade(5))
o.append(tl_.html())
o.append(tl_.box(5, 0, "404", RED, nth=len(re.findall("404", more[0][1])) - 1))
o.append(tl_.box(5, 1, "405", RED, nth=len(re.findall("405", more[1][1])) - 1))
t2 = tterm(96, tl_.top + tl_.h + 20, 1728, [("log", pl[0])], 26, "2강 연습 서버의 같은 요청", fade(5))
o.append(t2.html())
W("log", o, "서버 로그를 한 줄 확대했어요. 맨 앞 막대의 청록은 INFO 등급이에요. 그다음 127.0.0.1은 요청을 보낸 컴퓨터의 주소이고, 콜론 뒤 숫자는 curl이 쓴 포트예요. 서버의 8000번과는 다른 번호이고 요청마다 바뀌어요. 따옴표 안은 받은 요청의 첫 줄로, 메서드와 경로, HTTP 버전이 들어 있어요. 마지막 숫자는 응답한 상태 코드예요. 가운데 터미널은 같은 서버가 404와 405로 응답한 기록이고, 다음 두 장에서 이유를 확인해요. 맨 아래는 2강 연습 서버가 같은 요청을 받았을 때의 기록이에요. 모양은 달라도 보낸 곳, 요청, 상태 코드는 똑같이 들어 있어요. uvicorn을 직접 실행하면 막대 대신 INFO:라는 글자가 나와요.")

# 404
o = [sec("nf")] + H(P5, "등록하지 않은 주소에는 404와 detail이 와요")
n1 = step_of(S5, "curl -i localhost:8000/products/2")
r1 = ROWS(n1["cmd"], scene_out(n1))
t1 = tterm(96, 196, 1728, r1, 22, "터미널 2 · 요청 · 오늘 서버")
o.append(t1.html())
o.append(t1.box(1, 1, "404 Not Found", RED))
o.append(t1.box(2, len(r1) - 1, '"detail"', RED))
o.append(tag(t1.xs(len(r1) - 1, r1[-1][1]) + 40, t1.y(len(r1) - 1), "FastAPI가 만든 오류 본문", lt(RED), 2, 26))
n2 = step_of(S5, "curl -i localhost:8000/orders")
r2 = short(ROWS(n2["cmd"], scene_out(n2)))
t2 = tterm(96, t1.top + t1.h + 20, 1728, r2, 22, "터미널 2 · 요청 · 오늘 서버", fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, "404 Not Found", RED))
p9 = step_of(pr["steps"], "curl -i localhost:8000/products/9")
r3 = short(ROWS(p9["cmd"], scene_out(p9)))
t3 = tterm(96, t2.top + t2.h + 20, 1728, r3, 22, "터미널 · 2강 연습 서버", fade(4))
o.append(t3.html())
o.append(t3.box(4, len(r3) - 1, '"error"', OR))
o.append(tag(t3.xs(len(r3) - 1, r3[-1][1]) + 40, t3.y(len(r3) - 1), "연습 서버는 error, FastAPI는 detail", lt(OR), 4, 26))
o.append(caption(t3.top + t3.h + 26, "/products/2는 4강, /orders는 5강에서 만들어요", 5, size=28))
W("nf", o, "2강 연습 서버는 /products/2에 볼펜 하나를 보내 줬어요. 오늘 서버에는 그 주소를 등록하지 않아서 404 Not Found가 와요. 본문 {\"detail\":\"Not Found\"}도 FastAPI가 만들었어요. /orders도 아직 없어서 404예요. 맨 아래는 연습 서버에서 없는 9번 상품을 요청했을 때의 응답이에요. 상태 코드는 같지만 오류 이유가 들어 있는 키가 달라요. 연습 서버는 error, FastAPI는 detail을 써요. 화면에서 오류 이유를 보여 주려면 이 키로 값을 꺼내야 해요. 아래 두 터미널은 헤더를 줄였어요. /products/2는 4강, /orders는 5강에서 만들어요.")

# 405
o = [sec("na")] + H(P5, "주소는 맞고 메서드가 다르면 405와 allow 헤더가 와요")
na = step_of(S5, "curl -i -X POST localhost:8000/products")
rows = ROWS(na["cmd"], scene_out(na))
t1 = tterm(96, 196, 1728, rows, 32, "터미널 2 · 요청")
o.append(t1.html())
o.append(t1.under(1, 0, "-X POST", REQ))
o.append(t1.box(2, 1, "405 Method Not Allowed", RED))
i_al = next(k for k, r in enumerate(rows) if r[1].startswith("allow:"))
o.append(t1.box(3, i_al, "allow: GET", HDR))
o.append(tag(t1.xs(i_al, rows[i_al][1]) + 40, t1.y(i_al), "이 주소에서 쓸 수 있는 메서드", lt(HDR), 3, 28))
ed = py_ed(96, t1.top + t1.h + 40, 1100, ['@app.get("/products")'], start=18, fs=40, attrs=fade(4))
o.append(ed.html())
o.append(ed.boxw(4, 0, "get", RED))
o.append(tag(1240, ed.cy(0), "지금은 GET만 등록했어요", INK, 4, 28, w=584))
W("na", o, "/products에 POST를 보내요. 주소는 등록돼 있지만 GET만 받게 만들어서 405 Method Not Allowed가 와요. allow 헤더에는 이 주소에서 쓸 수 있는 메서드가 적혀 있어요. 2강 연습 서버가 Allow: GET을 보낸 것과 같은 규칙이에요. 404가 오면 주소를, 405가 오면 메서드를 확인해요. 405 응답과 allow 헤더는 FastAPI가 등록된 주소와 메서드를 보고 만들어서, 우리 코드에는 이 내용이 없어요. POST를 받는 @app.post는 5강에서 써요.")

# saving restarts the server
o = [sec("reload")] + H(P5, "main.py를 저장하면 서버가 다시 시작해요")
YJ = S131[:9] + ['    {"id": 5, "name": "지우개", "price": 5200, "soldOut": False},'] + S131[9:10]
assert "\n".join(YJ) + "\n" + "\n".join(S131[10:]) + "\n" == RES["files"]["s131"].replace(S131[8] + "\n", S131[8] + "\n" + YJ[9] + "\n")
ed = py_ed(96, 196, 1728, YJ[8:11], start=9, fs=24)
o.append(ed.html())
o.append(ed.tint(1, 1, 1, SRV, 0.3))
o.append(tag(1180, ed.cy(1), "연습용이에요. 확인한 뒤 지우고 저장해요", lt(OR), 1, 26, lead=False))
yr = srv_lines(DEV["eraser_reload"])
ts = tterm(96, ed.top + ed.h + 20, 1728, yr, 21, "터미널 1 · 서버 (켜 둔 그대로)", fade(2))
o.append(ts.html())
o.append(ts.lsp(2, 0))
o.append(tag(1180, ts.y(0), "파일이 바뀐 것을 감지했어요 (노랑: WARNING)", lt(OR), 2, 24, lead=False))
o.append(ts.lsp(3, 1, len(yr) - 1))
o.append(tag(1180, ts.y(3), "앱을 종료하고 새 코드로 다시 시작해요", lt(SRV), 3, 24, lead=False))
o.append(lspot_off(4))
yc = DEV["eraser"][0]
rows = ROWS(yc["cmd"], scene_out(yc), wrap_keep(scene_out(yc), ['"name":"지우개"']))
tcy = tterm(96, ts.top + ts.h + 20, 1728, rows, 21, "터미널 2 · 요청", fade(4))
o.append(tcy.html())
i_y = next(k for k, r in enumerate(rows) if "지우개" in r[1])
o.append(tcy.mark(4, i_y, "지우개", SRV))
W("reload", o, "서버를 켜 둔 채로 상품에 지우개를 추가하고 저장해요. 서버 터미널에 노란 막대로 시작하는 로그가 나와요. main.py가 바뀐 것을 WatchFiles가 감지해서 앱을 다시 시작한다는 뜻이에요. 노랑은 WARNING 등급이지만 오류가 난 것은 아니에요. 이어서 앱이 종료되고 새 코드로 시작돼요. Application startup complete가 다시 나온 뒤 curl을 보내면 지우개까지 다섯 개가 와요. 확인했으면 지우개 줄을 지우고 저장하세요. 다음 강의는 상품 네 개로 시작해요.")

# =====================================================================================================================
# Part 6: /docs and /openapi.json
# =====================================================================================================================
P6 = "6. /docs와 openapi.json"
OA = json.loads(scene_out(step_of(S5, "curl localhost:8000/openapi.json")))
SW_GET, SW_BG, SW_INK = "#61AFFE", "#EBF3FB", "#3B4151"


def bframe(x, y, w, h, url, inner, attrs="", tid=None):
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:56px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + f'</div><div style="position:absolute;left:0;top:56px;width:{w}px;height:{h - 56}px">{inner}</div></div>')


def opblock(x, y, w, path, summary, tid=None, attrs="", h=64):
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:2px solid {SW_GET};background:{SW_BG};border-radius:6px;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 12px">'
            + p(f"width:88px;height:40px;border-radius:4px;background:{SW_GET};text-align:center;line-height:40px;font-family:{SANS};font-size:20px;font-weight:700;color:#FFFFFF", "GET")
            + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{SW_INK};white-space:nowrap", e(path))
            + p(f"font-family:{SANS};font-size:22px;color:{SW_INK};white-space:nowrap", e(summary)) + '</div>')


o = [sec("docs")] + H(P6, "/docs에서 API 문서 보기")
title = OA["info"]["title"]
ver = OA["info"]["version"]
ops = [(path, v["get"]["summary"]) for path, v in OA["paths"].items()]
inner = (p(f"position:absolute;left:40px;top:34px;font-family:{SANS};font-size:44px;font-weight:700;color:{SW_INK}", e(title))
         + p(f"position:absolute;left:{40 + sans_w(title, 44) + 24:.0f}px;top:30px;padding:2px 12px;border-radius:40px;background:#7D8492;font-family:{SANS};font-size:16px;font-weight:700;color:#FFFFFF", e(ver))
         + p(f"position:absolute;left:{40 + sans_w(title, 44) + 24 + sans_w(ver, 16) + 24 + 12:.0f}px;top:30px;padding:2px 12px;border-radius:40px;background:#89BF04;font-family:{SANS};font-size:16px;font-weight:700;color:#FFFFFF", "OAS " + OA["openapi"][:3])
         + p(f"position:absolute;left:40px;top:104px;font-family:{SANS};font-size:22px;color:#4990E2;text-decoration:underline", "/openapi.json")
         + p(f"position:absolute;left:40px;top:180px;width:1080px;padding-bottom:14px;border-bottom:1px solid #D8DDE4;font-family:{SANS};font-size:30px;font-weight:700;color:{SW_INK}", "default"))
for k, (pth, sm) in enumerate(ops):
    inner += opblock(40, 250 + k * 112, 1080, pth, sm, tid=f"op{k}", h=84)
o.append(bframe(96, 196, 1160, 560, "127.0.0.1:8000/docs", inner))
o.append(note(96, 772, 1160, "재구성 그림: 이 서버의 실제 /openapi.json으로 Swagger UI 화면을 다시 그렸어요", GRAY, 22))
fx_ = 1300
o.append(p(f"position:absolute;left:{fx_}px;top:200px;font-size:26px;font-weight:700;color:{SUB}", "main.py의 함수 이름", fade(1)))
for k, (fn_, deco) in enumerate([("home", '@app.get("/")'), ("read_products", '@app.get("/products")')]):
    yk = 196 + 56 + 250 + k * 112 + 42
    o.append(p(f"position:absolute;left:{fx_}px;top:{yk - 50}px;font-family:{MONO};font-size:24px;color:{GRAY};white-space:nowrap", e(deco), fade(1)))
    o.append(p(f"position:absolute;left:{fx_}px;top:{yk - 14}px;font-family:{MONO};font-size:30px;font-weight:700;color:{FN};white-space:nowrap", f"def {fn_}()", fade(1)))
    o.append(arrow(fx_ - 10, yk + 4, 96 + 40 + 1080 + 10, yk + 4, FN, 2, 4, 14))
o.append(tag(fx_, 722, "함수 이름이 설명으로 나와요", FN, 2, 26, lead=False))
o.append(caption(838, "서버를 켠 채로 브라우저 주소창에 127.0.0.1:8000/docs를 입력해요", 3))
o.append(why("등록한 주소가 문서에도 나와서, 화면 개발자가 코드를 읽지 않고도 요청을 보내 볼 수 있어요.", 4))
W("docs", o, "서버를 켠 채로 브라우저에서 http://127.0.0.1:8000/docs를 열어요. 실행할 때 Documentation at에 나온 주소예요. Swagger UI라는 문서 화면에 우리가 등록한 주소 두 개가 보여요. 오른쪽의 Home과 Read Products는 함수 이름 home과 read_products에서 왔어요. 밑줄은 띄어쓰기로, 각 단어의 첫 글자는 대문자로 바뀌었어요. 코드에 주소를 추가하면 이 화면에도 한 줄이 추가돼요. 2강의 API 명세는 사람이 직접 적은 표였지만, 이 화면은 FastAPI가 코드를 읽어 만들어요. 이 그림은 서버의 실제 openapi.json으로 다시 그렸고, 실제 화면과는 색과 간격이 조금 달라요.")

# openapi.json
o = [sec("openapi")] + H(P6, "/docs는 /openapi.json을 읽어 화면을 그려요")
oc = step_of(S5, "curl localhost:8000/openapi.json")
rows = ROWS(oc["cmd"], scene_out(oc), wrap_keep(scene_out(oc), ['"summary":"Home"', '"summary":"Read Products"', '"/products":', '"/":']))
to = tterm(96, 196, 1728, rows, 22, "터미널 2 · 요청")
o.append(to.html())
for k, r in enumerate(rows):
    for wd in ('"summary":"Home"', '"summary":"Read Products"'):
        if wd in r[1]:
            o.append(to.mark(1, k, wd, FN))
    for wd in ('"/":', '"/products":'):
        if wd in r[1]:
            o.append(to.mark(1, k, wd, REQ))
TREE = [("openapi", '"3.1.0"', 0, GRAY), ("info", '{"title": "FastAPI", "version": "0.1.0"}', 0, GRAY), ("paths", "", 0, INK),
        ('"/"', "", 1, REQ), ("get", "", 2, REQ), ("summary", '"Home"', 3, FN), ("responses", "{200: …}", 3, GRAY),
        ('"/products"', "", 1, REQ), ("get", "", 2, REQ), ("summary", '"Read Products"', 3, FN), ("responses", "{200: …}", 3, GRAY)]
ty0 = to.top + to.h + 36
o.append(p(f"position:absolute;left:96px;top:{ty0}px;font-size:26px;font-weight:700;color:{SUB}", "같은 내용을 들여쓰기로 나눠 적었어요 (responses 안은 줄였어요)", fade(2)))
o.append(f'<div{STAGGER(2, 50)} style="position:absolute;left:96px;top:{ty0 + 46}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:40px;display:flex;flex-direction:row;align-items:center;padding-left:{40 * d}px">'
                   + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{c};white-space:pre", e(k_) + ":") + p(f"margin-left:14px;font-family:{MONO};font-size:26px;color:{SUB};white-space:pre", e(v_)) + '</div>' for k_, v_, d, c in TREE) + '</div>')
o.append(tag(980, ty0 + 46 + 3 * 40 + 20, "주소마다 메서드, 설명, 응답이 들어 있어요", INK, 3, 26, lead=False))
W("openapi", o, "/docs에 나온 주소 목록은 같은 서버의 /openapi.json에서 가져와요. curl로 요청하면 FastAPI가 우리 코드의 주소, 메서드, 함수 이름을 모아 만든 JSON이 와요. 한 줄로 와서 읽기 어려우니 아래에 들여쓰기로 나눠 적었어요. paths 안에 /와 /products가 있고, 각각 get 아래에 summary와 responses가 있어요. API를 이런 형식의 문서로 적는 표준을 OpenAPI라고 해요. 다른 개발 도구도 /docs처럼 이 JSON을 읽어 어떤 주소가 있는지 알아내요. 아래쪽 responses의 내용은 줄였어요.")

# Try it out
o = [sec("tryit")] + H(P6, '"Try it out"으로 브라우저에서 요청 보내기')
hdr_i = [l for l in scene_out(ci).split("\n")[1:5]]
body_products = json.loads(scene_out(step_of(S5, "curl localhost:8000/products")))
pretty = json.dumps(body_products, ensure_ascii=False, indent=2).split("\n")
BW = 1120
inner = opblock(30, 24, BW - 60, "/products", "Read Products", h=60)
inner += f'<div style="position:absolute;left:30px;top:84px;width:{BW - 60}px;height:700px;box-sizing:border-box;border:2px solid {SW_GET};border-top:none;background:{SW_BG}"></div>'
inner += p(f"position:absolute;left:56px;top:104px;font-family:{SANS};font-size:22px;font-weight:700;color:{SW_INK}", "Parameters")
inner += p(f"position:absolute;left:{BW - 220}px;top:96px;width:150px;height:40px;box-sizing:border-box;border:2px solid #888;border-radius:4px;text-align:center;line-height:36px;font-family:{SANS};font-size:20px;font-weight:700;color:{SW_INK};background:#FFFFFF", "Try it out", ' id="btn-try"')
inner += p(f"position:absolute;left:56px;top:150px;font-family:{SANS};font-size:20px;font-style:italic;color:{SW_INK}", "No parameters")
inner += p(f"position:absolute;left:56px;top:196px;width:{BW - 112}px;height:44px;border-radius:4px;background:#4990E2;text-align:center;line-height:44px;font-family:{SANS};font-size:22px;font-weight:700;color:#FFFFFF", "Execute", ' id="btn-exec"')
res_html = (p(f"position:absolute;left:56px;top:262px;font-family:{SANS};font-size:20px;font-weight:700;color:{SW_INK}", "Curl")
            + f'<div style="position:absolute;left:56px;top:292px;width:{BW - 112}px;height:92px;border-radius:4px;background:#333333;padding:8px 16px;box-sizing:border-box">'
            + "".join(p(f"font-family:{MONO};font-size:18px;line-height:25px;color:#FFFFFF;white-space:pre", e(l)) for l in ["curl -X 'GET' \\", "  'http://127.0.0.1:8000/products' \\", "  -H 'accept: */*'"]) + '</div>'
            + p(f"position:absolute;left:56px;top:396px;font-family:{SANS};font-size:20px;font-weight:700;color:{SW_INK}", "Request URL")
            + p(f"position:absolute;left:56px;top:426px;width:{BW - 112}px;height:36px;box-sizing:border-box;border-radius:4px;background:#333333;padding:0 16px;line-height:36px;font-family:{MONO};font-size:18px;color:#FFFFFF", "http://127.0.0.1:8000/products")
            + p(f"position:absolute;left:56px;top:478px;font-family:{SANS};font-size:20px;font-weight:700;color:{SW_INK}", "Server response")
            + p(f"position:absolute;left:56px;top:512px;font-family:{SANS};font-size:20px;color:{SW_INK}", "Code")
            + p(f"position:absolute;left:180px;top:512px;font-family:{SANS};font-size:20px;color:{SW_INK}", "Details")
            + p(f"position:absolute;left:56px;top:552px;font-family:{MONO};font-size:22px;font-weight:700;color:{SW_INK}", "200", ' id="sw200"')
            + f'<div style="position:absolute;left:180px;top:548px;width:{(BW - 236) // 2 - 10}px;height:216px;border-radius:4px;background:#333333;padding:8px 14px;box-sizing:border-box;overflow:hidden">'
            + "".join(p(f"font-family:{MONO};font-size:17px;line-height:24px;color:#FFFFFF;white-space:pre", e(l)) for l in pretty[:7] + ["  …"]) + '</div>'
            + f'<div style="position:absolute;left:{180 + (BW - 236) // 2 + 10}px;top:548px;width:{(BW - 236) // 2 - 10}px;height:216px;border-radius:4px;background:#333333;padding:8px 14px;box-sizing:border-box;overflow:hidden">'
            + "".join(p(f"font-family:{MONO};font-size:17px;line-height:24px;color:#FFFFFF;white-space:pre", e(" " + l + " ")) for l in hdr_i) + '</div>')
inner += f'<div{rise(3)} style="position:absolute;left:0;top:0;width:{BW}px;height:800px">{res_html}</div>'
o.append(bframe(96, 196, BW, 56 + 780, "127.0.0.1:8000/docs#/default/read_products_products_get", inner, tid="tryframe"))
o.append(cursor(1, target="btn-try"))
o.append(cursor(2, target="btn-exec"))
o.append(cursor_off(3))
lg = first_log(step_of(S5, "curl localhost:8000/products")["server"])
o.append(p(f"position:absolute;left:1260px;top:200px;width:564px;font-size:26px;font-weight:700;line-height:1.45;color:{INK}", "Execute를 누르면 브라우저가 이 요청을 보내요", fade(3)))
tl2 = tterm(1236, 300, 600, [lg], 17, "터미널 1 · 서버", fade(3))
o.append(tl2.html())
o.append(p(f"position:absolute;left:1260px;top:{300 + tl2.h + 20}px;width:564px;font-size:24px;line-height:1.5;color:{SUB}", "서버 터미널에도 로그가 한 줄 남아요", fade(3)))
o.append(p(f"position:absolute;left:1260px;top:560px;width:564px;font-size:24px;line-height:1.5;color:{SUB}", "Curl에는 같은 요청을 보내는 curl 명령이 나와요", fade(3)))
o.append(note(1260, 900, 564, "재구성 그림: 응답 본문과 헤더, 서버 로그는 같은 서버에서 받은 실제 값이에요", GRAY, 20))
W("tryit", o, "GET /products를 눌러 펼친 다음 Try it out과 파란 Execute를 차례로 눌러요. 그러면 브라우저가 서버에 GET /products를 보내요. Curl에는 같은 요청을 보내는 curl 명령이, Request URL에는 요청한 주소가 나와요. Server response의 200이 상태 코드이고, 아래 왼쪽은 응답 본문, 오른쪽은 응답 헤더예요. 본문은 Swagger UI가 줄을 나눠 보여 줘요. 서버 터미널에도 GET /products 로그가 추가돼요. 4강부터는 쿼리와 본문도 이 화면에서 입력해 보낼 수 있어요. 이 그림은 Swagger UI 화면을 다시 그린 것이고, 본문과 헤더, 서버 로그는 같은 서버에 curl로 요청해서 받은 값이에요. Curl의 명령은 Mac 브라우저에서 Execute를 눌렀을 때 나온 것과 같아요. 명령 끝의 accept: */*는 어떤 형식의 응답이든 받겠다는 뜻이에요. 실제 화면에서는 스크롤해야 본문을 끝까지 볼 수 있어요.")

# =====================================================================================================================
# Part 7: the earlier servers
# =====================================================================================================================
P7 = "7. 앞 강의와 비교"

o = [sec("cmp_table")] + H(P7, "8000번 포트에서 실행한 세 서버 비교")
w_post = kinds(clean(pst["out"]))[0][1].split(" ", 1)[1].split(" (")[0]
cols = [("", 260), ("React 13강 http.server", 520), ("2강 shop_server.py", 440), ("오늘 FastAPI", 508)]
srvh = lambda t: next(l for l in clean(t).split("\n") if l.lower().startswith("server:")).split(": ", 1)[1]
CR = [("실행 명령", "uv run python -m http.server 8000", "uv run shop_server.py", "uv run fastapi dev"),
      ("응답을 만드는 방법", "폴더의 파일을 그대로 보내요", "코드 191줄로 직접 만들어요", "함수가 반환한 값을 보내요"),
      ("POST /orders", w_post, "201 Created", "404 (5강에서 만들어요)"),
      ("server 헤더", srvh(pst["out"]), srvh(p201["out"]), srvh(ci["out"])),
      ("코드", "파이썬 표준 라이브러리에 있어요", "내려받아 실행만 했어요", "20줄을 직접 적어요")]
colors = {(r, 3): SRV for r in range(len(CR))}
colors[(2, 1)] = RED
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in CR], 24, 104, attrs=STAGGER(1, 90), colors=colors, mono_cols=(1, 2, 3)))
o.append(caption(860, "http.server는 있는 파일을 보내고, 연습 서버와 FastAPI는 코드를 실행해 응답을 만들어요", 2))
W("cmp_table", o, "지금까지 8000번 포트에서 실행한 서버 세 개를 비교했어요. React 13강의 http.server는 폴더의 products.json을 그대로 보내고, POST에는 501로 응답해요. 2강의 연습 서버는 191줄 코드로 주소를 나누고 응답을 만들어서 주문도 받아요. 오늘 만든 FastAPI 서버는 우리가 쓴 함수의 반환값을 보내요. /orders 함수가 아직 없어서 지금은 404이고, 5강에서 만들어요. 어느 서버가 응답했는지는 server 헤더로 구분해요. SimpleHTTP와 BaseHTTP는 파이썬 표준 라이브러리의 서버이고, uvicorn은 오늘 설치한 서버예요. 501, 201, 404와 server 헤더는 같은 POST를 세 서버에 보내 확인한 값이에요.")

# web server and app server
o = [sec("cmp_roles")] + H(P7, "파일을 보내는 웹 서버, 응답을 만드는 앱 서버")
o.append(p(f"position:absolute;left:96px;top:210px;font-size:34px;font-weight:900;color:{GRAY}", "웹 서버", fade(1)))
o.append(p(f"position:absolute;left:96px;top:262px;font-size:26px;color:{SUB}", "nginx (Docker와 데이터베이스 3강), http.server", fade(1)))
o.append(nbox(96, 320, 300, 130, "GET /products/", CLI, None, 1, fs=28))
o.append(arrow(404, 385, 540, 385, REQ, 1, 5, 16))
o.append(nbox(548, 320, 330, 130, "index.html", GRAY, "폴더에 있는 파일", 1, fs=28))
o.append(p(f"position:absolute;left:96px;top:478px;width:800px;font-size:28px;line-height:1.45;font-weight:700;color:{INK};word-break:keep-all", "폴더의 파일을 그대로 보내요. 로고나 화면 파일처럼 누가 요청해도 같은 것에 써요", fade(1)))
o.append(f'<div{fade(2)} style="position:absolute;left:960px;top:210px;width:2px;height:400px;background:{LINE}"></div>')
o.append(p(f"position:absolute;left:1024px;top:210px;font-size:34px;font-weight:900;color:{SRV}", "앱 서버", fade(2)))
o.append(p(f"position:absolute;left:1024px;top:262px;font-size:26px;color:{SUB}", "FastAPI와 uvicorn, 2강 연습 서버", fade(2)))
o.append(nbox(1024, 320, 300, 130, "GET /products", CLI, None, 2, fs=28))
o.append(arrow(1332, 385, 1468, 385, REQ, 2, 5, 16))
o.append(nbox(1476, 320, 348, 130, "read_products()", FN, "코드를 실행해 응답 만들기", 2, fs=28))
o.append(p(f"position:absolute;left:1024px;top:478px;width:800px;font-size:28px;line-height:1.45;font-weight:700;color:{INK};word-break:keep-all", "요청마다 코드를 실행해 응답을 만들어요. 주문이나 품절 여부처럼 바뀌는 값에 써요", fade(2)))
yy = 680
o.append(nbox(96, yy, 260, 120, "클라이언트", CLI, None, 3, fs=30))
o.append(arrow(364, yy + 60, 520, yy + 60, REQ, 3, 5, 16))
o.append(nbox(528, yy, 330, 120, "nginx :80", GRAY, "요청을 받아 나눠 보내요", 3, fs=30))
o.append(poly([(866, yy + 40), (1040, yy - 10), (1180, yy - 10)], GRAY, 3, 4, 14))
o.append(poly([(866, yy + 80), (1040, yy + 130), (1180, yy + 130)], SRV, 3, 4, 14))
o.append(p(f"position:absolute;left:1190px;top:{yy - 28}px;font-family:{MONO};font-size:26px;color:{GRAY};white-space:pre", "/        → 화면 파일 (nginx가 직접)", fade(3)))
o.append(p(f"position:absolute;left:1190px;top:{yy + 112}px;font-family:{MONO};font-size:26px;font-weight:700;color:{SRV};white-space:nowrap", "/api/... → FastAPI :8000", fade(3)))
o.append(caption(890, "실제 서비스에서는 nginx가 앞에서 요청을 받아 둘로 나눠요. 배포 준비는 19강에서 다뤄요", 4, SUB, 28))
W("cmp_roles", o, "Docker와 데이터베이스 3강에서 나온 웹 서버와 앱 서버를 비교해요. 웹 서버는 폴더에서 파일을 찾아 그대로 보내요. nginx와 React 13강의 http.server가 여기에 속해요. 앱 서버는 요청이 올 때마다 코드를 실행해서 응답을 만들고, 오늘 만든 서버가 앱 서버예요. 로고 그림이나 화면 파일은 누가 요청해도 같으니 웹 서버로 충분하지만, 주문이나 품절 여부는 요청할 때마다 달라질 수 있어서 앱 서버가 필요해요. 실제 서비스에서는 nginx가 앞에서 요청을 받아 화면 파일은 직접 보내고, /api로 시작하는 요청은 FastAPI로 넘겨요. Docker와 데이터베이스 3강에서 본 리버스 프록시예요. 배포하기 전에 서버에서 준비할 것은 19강에서 다뤄요. 아래 그림은 구조를 설명하는 그림이고 실행 결과가 아니에요.")

# =====================================================================================================================
# Part 8: errors
# =====================================================================================================================
P8 = "8. 자주 나는 오류"

o = [sec("e_conn")] + H(P8, "Failed to connect: 서버가 꺼져 있어요")
st = srv_lines(DEV["stopped"])
ts = tterm(96, 196, 1728, st[-2:] + [("cmd", "")], 30, "터미널 1 · 서버 (꺼진 뒤)")
o.append(ts.html())
o.append(tag(ts.xs(2, "") + 40, ts.y(2), "프롬프트가 나왔으면 서버가 꺼진 거예요", lt(SUB), 1, 26))
oc_ = SC["off"][0]
tc = tterm(96, ts.top + ts.h + 40, 1728, ROWS(oc_["cmd"], scene_out(oc_)), 30, "터미널 2 · 요청", tid="offterm")
o.append(tc.html())
o.append(tc.box(2, 1, "curl: (7) Failed to connect", RED))

o.append(tag(tc.x + 24, tc.top + tc.h + 40, "상태 코드도 본문도 없어요. 요청이 서버에 도착하지 못했어요", RED, 2, 28, lead=False))
o.append(caption(tc.top + tc.h + 110, "uv run fastapi dev를 다시 실행하고, Application startup complete가 나온 뒤에 요청을 보내요", 3, size=28))
W("e_conn", o, "서버를 실행하지 않고 curl을 보내면 curl: (7) Failed to connect가 나와요. 8000번 포트에서 기다리는 프로그램이 없어서 연결하지 못했다는 뜻이에요. 2강에서 포트 번호를 잘못 적었을 때도 같은 오류가 나왔어요. 상태 코드가 없으면 코드보다 서버가 실행 중인지 먼저 확인해요. 위쪽 서버 터미널처럼 Stopping reloader process 아래에 프롬프트가 나와 있으면 서버가 꺼진 거예요. 다시 실행하고 Application startup complete가 나온 뒤 요청을 보내요. 터미널을 닫거나 VS Code를 종료해도 서버가 함께 꺼져요.")

o = [sec("e_port")] + H(P8, "Address already in use: 8000번을 이미 쓰고 있어요")
sec_ = srv_lines(DEV["second"])
rows = [("cmd", "uv run fastapi dev")] + sec_
t2 = tterm(96, 196, 1728, rows, 28, "터미널 3 · 서버를 하나 더 실행", tid="portterm")
o.append(t2.html())
i_e = next(k for k, r in enumerate(rows) if "Errno" in r[1])
o.append(t2.box(1, i_e, rows[i_e][1].split("▕", 1)[1].strip(), RED))
o.append(shake(1, "portterm"))
o.append(tag(t2.xs(i_e, rows[i_e][1]) + 40, t2.y(i_e), "8000번 포트가 이미 사용 중 (Mac은 Errno 48)", lt(RED), 1, 26))
i_s = next(k for k, r in enumerate(rows) if "Server started at" in r[1])
o.append(t2.mark(2, i_s, "Server started at", GRAY, 0, 0.3))
o.append(tag(t2.x + 1000, t2.y(i_s), "이 줄이 나와도 실행되지 않았어요", lt(SUB), 2, 24, lead=False))
o.append(caption(t2.top + t2.h + 34, "먼저 실행한 터미널에서 Ctrl+C로 꺼요. 앞 강의의 서버는 오류 없이 함께 켜지기도 하니 모두 끄고 시작해요", 3, size=28))
W("e_port", o, "터미널 1에서 서버를 켜 둔 것을 잊고 다른 터미널에서 uv run fastapi dev를 또 실행했어요. 앞부분은 평소와 같아서 켜진 것처럼 보이지만, 마지막에 빨간 막대와 함께 [Errno 98] Address already in use가 나와요. 다른 프로그램이 8000번 포트를 쓰고 있다는 뜻이에요. 98은 Linux의 번호이고 Mac에서는 [Errno 48]로 나와요. 먼저 실행한 터미널에서 Ctrl+C로 끄고 다시 실행해요. Mac에서는 2강의 연습 서버나 React 13강의 http.server가 켜져 있어도 fastapi dev가 오류 없이 실행됐어요. http.server와 함께 실행했을 때는 curl localhost:8000/products에 http.server가 404 File not found로 응답했어요. curl -i의 server 헤더가 uvicorn이 아니면 앞 강의의 서버를 찾아 꺼요. 빈 줄은 줄였어요.")

o = [sec("e_find")] + H(P8, "Could not find a default file: main.py가 없어요")
nm = srv_lines(SC["no_main"]["out"])
rows1 = [("cmd", "uv run fastapi dev")] + [("err" if "Could not" in r[1] else r[0], r[1]) for r in nm]
t1 = tterm(96, 196, 1728, rows1, 24, "터미널 1 · main.py를 server.py로 바꾼 뒤")
o.append(t1.html())
i_c = next(k for k, r in enumerate(rows1) if "Could not" in r[1])
o.append(t1.box(1, i_c, "Could not find a default file to run", RED))
sp = srv_lines(SC["server_py"]["start"])
rows2 = [("cmd", "uv run fastapi dev server.py")] + [r for r in sp if "Using import string" in r[1] or "Server started" in r[1]] + [("dim", "(나머지 줄은 13쪽과 같아서 줄였어요)")]
t2 = tterm(96, t1.top + t1.h + 24, 1728, rows2, 24, "터미널 1 · 파일 이름을 적어 주면", fade(2))
o.append(t2.html())
o.append(t2.under(2, 0, "server.py", GR))
o.append(t2.mark(2, 1, "server:app", SRV))
ra = srv_lines(SC["renamed_app"]["start"])
rows3 = [("cmd", "uv run fastapi dev")] + [r for r in ra if "Using import string" in r[1]] + [("dim", "(나머지 줄은 13쪽과 같아서 줄였어요)")]
t3 = tterm(96, t2.top + t2.h + 24, 1728, rows3, 24, "터미널 1 · main.py에서 app을 shop = FastAPI()로 바꾸면", fade(3))
o.append(t3.html())
o.append(t3.mark(3, 1, "main:shop", OR))
o.append(tag(t3.x + 24, t3.top + t3.h + 30, "변수 이름이 app이 아니어도 찾아요. 수업에서는 app으로 써요", OR, 3, 26, lead=False))
o.append(caption(t3.top + t3.h + 80, "fastapi dev는 main.py, app.py, api.py 순서로 파일을 찾아요. 수업에서는 main.py로 써요", 4, size=28))
W("e_find", o, "main.py의 이름을 server.py로 바꾸고 uv run fastapi dev를 실행하면 Could not find a default file to run이 나와요. 파일 이름을 적지 않으면 main.py, app.py, api.py 순서로 찾는데 셋 다 없기 때문이에요. uv run fastapi dev server.py처럼 파일 이름을 적으면 그 파일의 app을 찾아 실행해요. 변수 이름은 app 대신 shop으로 바꿔도 실행돼요. app이 없으면 파일 안에서 FastAPI 앱 객체를 찾기 때문이에요. 이때 출력에는 main:shop이 나와요. 수업에서는 파일 이름은 main.py, 변수 이름은 app으로 계속 써요.")

o = [sec("e_null")] + H(P8, "return을 빠뜨리면 200이 와도 본문은 null이에요")
NR = S131[17:20]
NR = [NR[0], NR[1], "    products"]
ed = py_ed(96, 196, 1100, NR, start=18, fs=40)
o.append(ed.html())
o.append(ed.boxw(1, 2, "products", RED))
o.append(tag(1240, ed.cy(2), "return이 빠졌어요", RED, 1, 30))
nr_ = DEV["noret"][0]
rows = ROWS(nr_["cmd"], scene_out(nr_))
tn = tterm(96, ed.top + ed.h + 40, 1728, rows, 28, "터미널 2 · 요청", fade(2))
o.append(tn.html())
o.append(tn.box(2, 1, "200 OK", GR))
o.append(tn.box(3, len(rows) - 1, "null", RED))
o.append(tag(tn.xs(len(rows) - 1, "null") + 40, tn.y(len(rows) - 1), "함수가 반환한 None이 null로 바뀌었어요", lt(RED), 3, 26))
o.append(caption(tn.top + tn.h + 34, "오류 메시지는 나오지 않아요. 본문이 null이면 함수에 return이 있는지 확인해요", 4))
W("e_null", o, "read_products에서 return을 빼고 products만 적었어요. 파이썬 문법으로는 맞는 코드라 서버가 실행되고 요청에도 200 OK로 응답해요. 하지만 본문은 null이에요. 파이썬 프로그래밍 8강에서 배운 것처럼 return이 없는 함수는 None을 반환하고, FastAPI는 None을 JSON의 null로 바꿔요. 서버 로그에도 200으로 남고 오류 메시지는 나오지 않아요. 본문이 null이면 그 주소의 함수에 return이 있는지 확인하고, return products로 고쳐요.")

o = [sec("e_syntax")] + H(P8, "문법 오류가 있는 채로 저장하면 서버가 응답하지 않아요")
ed = py_ed(96, 196, 1000, ["def read_products()"], start=19, fs=36)
o.append(ed.html())
o.append(ed.boxw(1, 0, "()", RED))
o.append(tag(1140, ed.cy(0), "줄 끝의 : 를 빠뜨렸어요", RED, 1, 28))
sr = srv_lines(DEV["syntax_reload"])
i_tb = next(k for k, r in enumerate(sr) if r[1].startswith("Traceback"))
i_f = next(k for k, r in enumerate(sr) if "shop-api/main.py" in r[1])
n_down = i_tb - 2
keep = sr[:1] + [("dim", f"  (앱이 종료되는 {n_down}줄은 줄였어요)")] + sr[i_tb - 1:i_tb + 1] + [("dim", f"  (… Traceback 가운데 {i_f - i_tb - 1}줄은 줄였어요 …)")] + [("err" if r[1].startswith("SyntaxError") else "fa", r[1]) for r in sr[i_f:]]
ts = tterm(96, ed.top + ed.h + 24, 1728, keep, 22, "터미널 1 · 서버 (켜 둔 그대로)", fade(2))
o.append(ts.html())
o.append(ts.box(2, len(keep) - 1, keep[-1][1], RED))
i_fl = next(k for k, r in enumerate(keep) if "shop-api/main.py" in r[1])
o.append(ts.mark(2, i_fl, "line 19", OR))
sy = DEV["syntax"]
tc = tterm(96, ts.top + ts.h + 20, 1728, [("cmd", sy[0]["cmd"]), ("fa", clean(sy[0]["out"]).strip())], 24, "터미널 2 · 요청", fade(3))
o.append(tc.html())
o.append(tag(tc.x + 420, tc.y(1), "응답이 오지 않아 Ctrl+C로 중단했어요", lt(RED), 3, 26, lead=False))
o.append(caption(tc.top + tc.h + 28, "마지막 줄의 SyntaxError와 줄 번호를 보고 고친 뒤 저장하면 다시 시작해요", 4, size=28))
W("e_syntax", o, "def read_products() 끝의 콜론을 빼고 저장했어요. 서버가 앱을 다시 시작하려고 main.py를 읽다가 문법 오류가 나서 멈췄어요. Traceback은 FastAPI 1강에서처럼 맨 아래부터 읽어요. SyntaxError: expected ':'는 콜론이 필요하다는 뜻이고, 그 위의 File 줄은 main.py의 19번째 줄을 가리켜요. 이때 curl을 보내면 오류도 응답도 오지 않아요. 8000번 포트는 파일을 확인하는 프로그램이 열어 두고 있지만 응답할 앱이 없기 때문이에요. 화면에서는 기다리다가 Ctrl+C로 중단했어요. curl에 -m 5를 붙이면 5초 뒤 curl: (28) Operation timed out으로 끝나요. 콜론을 넣고 저장하면 앱이 다시 시작되고 상품 목록이 와요. 서버를 껐다가 켜지 않아도 돼요. Traceback의 가운데 줄은 줄였어요.")

# =====================================================================================================================
# Part 9: real situations
# =====================================================================================================================
P9 = "9. 실제 상황"

o = [sec("x_same")] + H(P9, "2강의 요청을 오늘 서버에 그대로 보내기")
pm = step_of(pr["steps"], 'curl "localhost:8000/products?maxPrice=5000"')
fm = step_of(S5, 'curl "localhost:8000/products?maxPrice=5000"')
cnt = lambda t: len(json.loads(scene_out({"out": t})))
cols = [("2강의 명령", 700), ("2강 연습 서버", 360), ("오늘 FastAPI 서버", 668)]
XR = [("curl localhost:8000/products", f"상품 {cnt(step_of(pr['steps'], 'curl localhost:8000/products')['out'])}개", f"상품 {cnt(step_of(S5, 'curl localhost:8000/products')['out'])}개 (한 줄로 와요)"),
      ('curl "localhost:8000/products?maxPrice=5000"', f"상품 {cnt(pm['out'])}개", f"상품 {cnt(fm['out'])}개, 조건이 무시됐어요 · 4강"),
      ("curl localhost:8000/products/2", "볼펜 하나" if '"볼펜"' in step_of(pr["steps"], "curl localhost:8000/products/2")["out"] else "?", scene_out(step_of(S5, "curl localhost:8000/products/2")) + " · 4강"),
      ("curl -X POST …/orders -H … -d …", "201, 주문 1번", scene_out(step_of(S5, "curl -X POST localhost:8000/orders " + POST1.split("orders ", 1)[1])) + " · 5강"),
      ("curl -i -X POST localhost:8000/products", "405, Allow: GET", "405, allow: GET")]
colors = {(0, 2): SRV, (4, 2): SRV, (1, 2): OR, (2, 2): OR, (3, 2): OR}
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in XR], 25, 104, attrs=STAGGER(1, 100), colors=colors, mono_cols=(0,)))
o.append(caption(820, "상품 목록과 405 응답은 연습 서버와 같아요. 주황 줄은 아직 만들지 않은 기능이에요", 2))
o.append(note(96, 890, 1728, "maxPrice를 붙여도 오류 없이 네 개가 와요. FastAPI는 함수에 적지 않은 쿼리를 무시해요.", None, 26, fade(3)))
W("x_same", o, "2강에서 연습 서버에 보낸 명령을 오늘 서버에 그대로 보냈어요. 상품 목록은 똑같이 네 개가 와요. 연습 서버는 줄을 나눠서, FastAPI는 한 줄로 보내지만 값은 같아요. /products에 POST를 보내면 두 서버 모두 405로 응답하고 GET만 쓸 수 있다고 알려 줘요. 주황 줄은 아직 만들지 않은 기능이에요. 연습 서버는 maxPrice=5000을 붙이면 5,500원인 필통을 빼고 세 개를 보내지만, 오늘 서버는 네 개를 모두 보내요. FastAPI는 함수에 적지 않은 쿼리를 오류 없이 무시해요. /products/2와 POST /orders는 404예요. 상품 조회와 가격 조건은 4강에서, 주문은 5강에서 만들어요.")

o = [sec("x_change")] + H(P9, "재입고한 볼펜의 품절 풀기")
LT_ = [l.replace('"soldOut": True', '"soldOut": False') if "볼펜" in l else l for l in S131[5:7]]
ed = py_ed(96, 196, 1728, LT_, start=6, fs=30)
o.append(ed.html())
o.append(ed.boxw(1, 1, "False", SRV))
o.append(tag(ed.end(1) + 60, ed.cy(1), "True → False, 저장", lt(SRV), 1, 26, lead=False))
lr = srv_lines(DEV["pen_reload"])
ts = tterm(96, ed.top + ed.h + 24, 1728, [lr[0], lr[-1]], 26, "터미널 1 · 서버 (가운데 줄은 줄였어요)", fade(2))
o.append(ts.html())
lc = DEV["pen"][0]
rows = ROWS(lc["cmd"], scene_out(lc), wrap_keep(scene_out(lc), ['"볼펜","price":5000,"soldOut":false'], 76, 110))
tl = tterm(96, ts.top + ts.h + 24, 1728, rows, 25, "터미널 2 · 요청", fade(3))
o.append(tl.html())
i_l = next(k for k, r in enumerate(rows) if '"name":"볼펜"' in r[1])
seg = '"soldOut":false'
k_l = rows[i_l][1].index('"name":"볼펜"')
o.append(tl.box(3, i_l, seg, SRV, nth=rows[i_l][1][:k_l].count(seg)))
o.append(caption(tl.top + tl.h + 34, "저장만 해도 다음 요청부터 바뀐 값이 와요. 확인했으면 True로 되돌려요", 4))
W("x_change", o, "품절이던 볼펜이 다시 들어왔어요. main.py의 볼펜 줄에서 soldOut을 False로 바꾸고 저장해요. 서버 터미널에 WatchFiles 로그가 나오고 앱이 다시 시작돼요. 가운데 줄은 줄였어요. curl을 보내면 볼펜의 soldOut이 false로 와요. 서버 한 곳만 바꾸면 이 주소로 상품을 받는 웹 화면, 앱, 사내 화면이 모두 바뀐 값을 받아요. 지금은 품절 하나를 풀 때도 코드를 고쳐야 해요. 7강에서는 요청을 보내 상품을 수정하고, 8강에서는 데이터베이스에 저장해요. 다음 강의는 볼펜이 품절인 상태로 시작하니 True로 되돌려 저장하세요.")

o = [sec("x_react")] + H(P9, "9강에서 React와 Next.js가 요청할 주소")
o.append(nbox(96, 230, 420, 150, "React 앱", CLI, "localhost:5173", 1, fs=34))
o.append(nbox(96, 470, 420, 150, "Next.js 서버", CLI, "localhost:3000", 2, fs=34))
o.append(nbox(1404, 330, 420, 190, "FastAPI", SRV, "localhost:8000 · GET /products", None, fs=40))
o.append(arrow(524, 305, 1396, 395, REQ, 1, 5, 18))
o.append(arrow(524, 545, 1396, 455, REQ, 2, 5, 18))
o.append(label(960, 300, 'fetch("/api/products")', REQ, 1, 26))
o.append(label(960, 560, 'fetch("http://localhost:8000/products")', REQ, 2, 26))
cols = [("", 300), ("앞에서 요청한 주소", 700), ("9강에서 요청할 주소", 728)]
RR = [("React 13강", 'fetch("/api/products.json")', 'fetch("/api/products")'),
      ("Next.js 6강", 'fetch("http://localhost:8000/api/products.json")', 'fetch("http://localhost:8000/products")')]
o.append(table(96, 680, 1728, cols, [[e(c) for c in r] for r in RR], 24, 80, attrs=rise(3), colors={(0, 2): SRV, (1, 2): SRV}, mono_cols=(1, 2)))
o.append(caption(930, "9강에서는 products.json 파일 대신 오늘 만든 함수의 응답을 받아요", 4))
W("x_react", o, "9강에서는 React와 Next.js 화면을 오늘 만든 서버에 연결해요. React 13강에서는 React 앱이 Vite의 proxy를 거쳐 http.server의 products.json을 받았고, Next.js 6강에서는 Next 서버가 같은 파일을 8000번 포트에서 받았어요. 이제 http.server 대신 FastAPI 서버를 실행하고 요청 주소를 /products로 바꿔요. 파일 대신 함수의 반환값을 받으니, 7강에서 만들 기능으로 상품을 수정하면 화면에도 바뀐 값이 나와요. 브라우저가 5173번에서 8000번으로 직접 요청할 때 막히는 CORS도 9강에서 해결해요. 이 장은 설명하는 그림이고 실행 결과가 아니에요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + H(PW, "오류 메시지별 원인과 해결")
cols = [("메시지", 720), ("원인", 520), ("해결", 488)]
TRB = [("zsh: no matches found: fastapi[standard]", "zsh가 [ ]를 파일 이름 패턴으로 읽어요", '"fastapi[standard]"처럼 감싸요'),
       ("curl: (7) Failed to connect … port 8000", "서버가 꺼져 있어요", "uv run fastapi dev로 실행해요"),
       ("[Errno 98] Address already in use", "8000번이 이미 사용 중이에요(Mac 48)", "먼저 실행한 터미널에서 Ctrl+C"),
       ("Could not find a default file to run", "main.py가 없어요", "파일 이름을 main.py로 바꿔요"),
       ('{"detail":"Not Found"} (404)', "등록하지 않은 주소예요", "@app.get의 주소와 비교해요"),
       ('{"detail":"Method Not Allowed"} (405)', "그 주소에서 쓸 수 없는 메서드예요", "allow 헤더를 확인해요"),
       ("200인데 본문이 null", "return을 빠뜨렸어요", "함수에 return을 적어요"),
       ("SyntaxError, curl이 멈춰요", "문법 오류로 앱이 시작되지 않아요", "맨 아래 줄을 읽고 고쳐 저장해요")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 24, 82, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 나온 오류를 메시지별로 모았어요. 위 네 줄은 설치하거나 서버를 실행할 때, 아래 네 줄은 서버가 실행된 뒤에 만나요. curl: (7)은 요청이 서버에 도착하지 못한 경우이고, 404와 405는 서버가 요청을 받아 응답한 경우예요.")

o = [sec("recap")] + H(PW, "하려는 일과 쓰는 코드")
RCP = [("새 API 프로젝트 만들기", "uv init --no-package", 'uv add "fastapi[standard]"', CLI),
       ("앱 만들기", "FastAPI()", "app = FastAPI()", SRV),
       ("주소와 함수 연결하기", "@app.get + def + return", '@app.get("/products")', FN),
       ("서버 실행하기", "fastapi dev", "uv run fastapi dev", SRV),
       ("응답과 로그 확인하기", "curl -i, 서버 터미널", "curl -i localhost:8000/products", RESP),
       ("API 문서 보기", "/docs, /openapi.json", "http://127.0.0.1:8000/docs", HDR)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:500px;font-size:28px;color:{INK}", e(when)) + p(f"width:470px;font-family:{MONO};font-size:25px;font-weight:700;color:{c};white-space:nowrap", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "4강에서는 오늘 404가 나온 /products/2로 상품 하나를 조회하고, 오늘 무시된 ?maxPrice=5000으로 5,000원 이하인 상품만 골라요.") + '</div>')
W("recap", o, "하려는 일마다 쓰는 명령과 코드를 정리했어요. 새 API 프로젝트는 uv init --no-package와 uv add로 만들어요. main.py에서는 app = FastAPI()로 앱을 만들고, @app.get 아래 함수에서 값을 반환해요. 서버는 uv run fastapi dev로 실행하고 Ctrl+C로 종료해요. 응답은 curl -i와 서버 로그로, 주소 목록은 /docs로 확인해요. 4강에서는 주소에 적힌 상품 번호를 경로 매개변수로, 가격 조건을 쿼리 매개변수로 받아요. 그러면 오늘 404가 나온 /products/2에서 상품 하나가 오고, 네 개가 모두 오던 maxPrice 요청에서는 조건에 맞는 상품만 와요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + H("한 장 요약", "서버를 만들고 실행하고 확인하는 명령과 코드")
CA = [("uv init --no-package shop-api", "새 프로젝트"), ('uv add "fastapi[standard]"', "FastAPI와 서버 설치"), ("uv run fastapi dev", "main.py의 app 실행"),
      ("Ctrl+C", "서버 종료 (서버 터미널에서)"), ("curl -i localhost:8000/products", "상태 줄, 헤더, 본문 보기"), ("127.0.0.1:8000/docs", "API 문서 화면")]
CB = [("from fastapi import FastAPI", "FastAPI 가져오기"), ("app = FastAPI()", "앱 만들기"), ('@app.get("/products")', "GET /products가 오면"),
      ("def read_products():", "이 함수를 실행해요"), ("    return products", "반환값이 JSON 본문이 돼요"), ("True · False · None", "true · false · null")]


def sheet(x, title, color, rows, kw, w=840, fs=23):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", e(title))]
    y = 250
    for a_, b_ in rows:
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:{kw}px;flex:none;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:pre", e(a_))
                   + p(f"flex:1;font-size:24px;color:{INK};word-break:keep-all", e(b_)) + '</div>')
        y += 88
    return out


o += sheet(96, "명령과 주소", CLI, CA, 470)
o += sheet(984, "main.py", FN, CB, 460)
W("cheatsheet", o, "왼쪽은 프로젝트를 만들고 서버를 실행하고 확인하는 명령이고, 오른쪽은 main.py에서 쓴 코드예요. 오른쪽 마지막 줄에는 파이썬 값이 JSON에서 어떻게 바뀌는지 적었어요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "API 서버가 필요한 이유", "why", "api"), ("Tool", HDR, "프로젝트 만들기", "init", "pyproject"),
         ("Play", SRV, "가장 작은 서버", "code_app", "stop"), ("Database", FN, "상품 주소 추가하기", "code_menus", "code_route"),
         ("Search", RESP, "curl로 응답 읽기", "curl_i", "reload"), ("Book", PUR, "/docs와 openapi.json", "docs", "tryit"),
         ("Link", OR, "앞 강의와 비교", "cmp_table", "cmp_roles"), ("Warning", RED, "자주 나는 오류", "e_conn", "e_syntax"),
         ("Star", TEAL, "실제 상황", "x_same", "x_react")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "api", "init", "zsh", "add", "pyproject", "code_app", "code_home", "dev", "first_curl", "stop",
        "code_menus", "code_route", "curl_i", "log", "nf", "na", "reload", "docs", "openapi", "tryit", "cmp_table", "cmp_roles",
        "e_conn", "e_port", "e_find", "e_null", "e_syntax", "x_same", "x_change", "x_react", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    raise SystemExit(f"missing: {[w for w in want if w not in ORDER]} extra: {[w for w in ORDER if w not in want]}")
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 5) * 884, 210 + (i % 5) * 132
    rng = f"{page[a_]}–{page[b_]}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:112px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:980px;top:{210 + 4 * 132 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["cheatsheet"]}쪽에는 오류 표와 정리, 한 장 요약이 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 React 13강의 파이썬 서버가 주문을 받지 못하는 것을 확인하고, 오늘 만들 서버의 구조와 API 표를 봐요. 2파트에서 shop-api 프로젝트를 만들어 FastAPI를 설치하고, 3파트에서 8줄짜리 서버를 실행해 curl로 요청해요. 4파트에서는 상품 주소를 추가해요. 5파트에서는 curl -i와 서버 로그로 응답을 읽고, 저장하면 서버가 다시 시작되는 것을 확인해요. 6파트는 /docs 문서 화면, 7파트는 앞 강의의 서버와 비교, 8파트는 자주 나는 오류, 9파트는 실제 상황이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": RES["ran_at"]}, "lists": "js", "title": "첫 FastAPI 서버", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
