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

o = [sec("curl_i")] + H(P5, "-i로 보면 2강에서 읽은 네 칸이 그대로 있어요")
ci = step_of(S5, "curl -i localhost:8000/products")
rows = ROWS(ci["cmd"], scene_out(ci), wrap_keep(scene_out(ci), ['"soldOut":true'], 76, 94))
tc = tterm(96, 196, 1728, rows, 29, "터미널 2 · 고객")
o.append(tc.html())
o.append(tc.box(1, 1, "200 OK", RESP))
i_h0 = 2
i_blank = next(k for k, r in enumerate(rows) if k > 1 and r[1] == "")


def bracket(order, i0, i1, text, color, sub=None, x=1000):
    y0, y1 = tc.ly(i0) + 6, tc.ly(i1 + 1) - 6
    lab = f'<b style="font-size:28px;font-weight:900;color:{lt(color)}">{e(text)}</b>' + (f'<span style="margin-left:14px;font-size:22px;color:#C9D1D9">{e(sub)}</span>' if sub else "")
    return [f'<div{fade(order)} style="position:absolute;left:{x}px;top:{y0:.0f}px;width:14px;height:{y1 - y0:.0f}px;box-sizing:border-box;border:4px solid {lt(color)};border-left:none;border-radius:0 8px 8px 0"></div>',
            p(f"position:absolute;left:{x + 30}px;top:{(y0 + y1) / 2 - 21:.0f}px;white-space:nowrap", lab, fade(order))]


o += bracket(1, 1, 1, "상태 줄", RESP, "HTTP 버전, 번호, 이유")
o += bracket(2, i_h0, i_blank - 1, "헤더", HDR, "본문에 대한 설명")
o.append(tc.mark(2, next(k for k, r in enumerate(rows) if r[1].startswith("server:")), "server: uvicorn", HDR))
o.append(tc.mark(2, next(k for k, r in enumerate(rows) if r[1].startswith("content-type:")), "content-type: application/json", HDR))
o.append(tint(3, tc.x + 16, tc.ly(i_blank + 1), tc.w - 32, (len(rows) - i_blank - 1) * tc.fs * tc.lh, BODY, 0.22, dark=True))
o.append(tag(tc.x + 24, tc.top + tc.h + 36, "본문: read_products가 return한 리스트. 터미널 폭에서 접혀 보여요", BODY, 3, 26, lead=False))
o.append(caption(tc.top + tc.h + 100, "server: uvicorn이 이 요청을 받은 프로그램이에요. 헤더 이름은 소문자로 와요", 4))
W("curl_i", o, "2강에서 배운 -i를 붙여 /products를 다시 불러요. 맨 위 HTTP/1.1 200 OK가 상태 줄, 그 아래 이름: 값 줄들이 헤더, 빈 줄 하나, 그리고 본문이에요. 2강의 네 칸 그대로예요. server: uvicorn은 이 요청을 받아 준 프로그램이 uvicorn이라는 뜻이에요. content-type: application/json은 FastAPI가 본문을 JSON으로 바꿔 보냈다고 알려 주는 헤더예요. content-length 225는 본문이 225바이트라는 뜻이에요. 2강 연습 서버는 Content-Type처럼 첫 글자를 대문자로 썼는데, uvicorn은 소문자로 보내요. 2강에서 본 것처럼 헤더 이름은 대소문자를 가리지 않아서 뜻은 같아요. 본문은 한 줄이지만 터미널 폭보다 길어서 접혀 보여요." + CURLN)

# the server log line
o = [sec("log")] + H(P5, "서버 터미널의 줄 하나에 누가, 무엇을, 어떻게 됐는지 있어요")
ln = first_log(ci["server"])[1]
big = Term(96, 200, 1728, [("info", ln)], 40, "터미널 1 · 서버")
o.append(big.html())
parts = [("▕", "막대 색: 청록은 INFO(알림)", "#39C5CF", 1), (ln.split()[1], "보낸 곳: 내 컴퓨터와 그쪽 포트 번호", CLI, 2),
         ('"GET /products HTTP/1.1"', "받은 요청의 첫 줄", REQ, 3), (ln.split()[-1], "돌려준 상태 코드", SRV, 4)]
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
tl_ = tterm(96, yy, 1728, more, 26, "터미널 1 · 서버 · 같은 서버의 다른 줄", fade(5))
o.append(tl_.html())
o.append(tl_.box(5, 0, "404", RED, nth=len(re.findall("404", more[0][1])) - 1))
o.append(tl_.box(5, 1, "405", RED, nth=len(re.findall("405", more[1][1])) - 1))
t2 = tterm(96, tl_.top + tl_.h + 20, 1728, [("log", pl[0])], 26, "2강 연습 서버의 같은 요청", fade(5))
o.append(t2.html())
W("log", o, "서버 터미널의 한 줄을 크게 놓고 읽어요. 맨 앞 막대는 기록의 등급을 색으로 보여 줘요. 청록은 INFO, 알림이에요. 다음 127.0.0.1과 콜론 뒤 숫자는 요청을 보낸 곳이에요. 내 컴퓨터의 curl이 보냈고, 숫자는 curl 쪽 포트라서 요청마다 바뀌어요. 따옴표 안이 받은 요청의 첫 줄, 메서드와 경로와 HTTP 버전이에요. 끝 숫자가 돌려준 상태 코드예요. 아래는 같은 서버가 404와 405를 돌려준 줄이에요. 이 둘은 다음 두 장에서 봐요. 맨 아래는 2강 연습 서버가 같은 요청에 남긴 줄이에요. 시각이 들어 있고 모양은 달라도, 누가 무엇을 보냈고 몇 번으로 답했는지는 같아요. uvicorn을 따로 켜면 막대 대신 INFO: 글자가 나오지만, 이 과목에서는 fastapi dev로만 켜요." + DEVN)

# 404
o = [sec("nf")] + H(P5, "만들지 않은 주소는 404와 detail로 답해요")
n1 = step_of(S5, "curl -i localhost:8000/products/2")
r1 = ROWS(n1["cmd"], scene_out(n1))
t1 = tterm(96, 196, 1728, r1, 22, "터미널 2 · 고객 · 오늘 서버")
o.append(t1.html())
o.append(t1.box(1, 1, "404 Not Found", RED))
o.append(t1.box(2, len(r1) - 1, '"detail"', RED))
o.append(tag(t1.xs(len(r1) - 1, r1[-1][1]) + 40, t1.y(len(r1) - 1), "FastAPI가 알아서 만든 오류 본문", lt(RED), 2, 26))
n2 = step_of(S5, "curl -i localhost:8000/orders")
r2 = short(ROWS(n2["cmd"], scene_out(n2)))
t2 = tterm(96, t1.top + t1.h + 20, 1728, r2, 22, "터미널 2 · 고객 · 오늘 서버", fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, "404 Not Found", RED))
p9 = step_of(pr["steps"], "curl -i localhost:8000/products/9")
r3 = short(ROWS(p9["cmd"], scene_out(p9)))
t3 = tterm(96, t2.top + t2.h + 20, 1728, r3, 22, "터미널 · 2강 연습 서버", fade(4))
o.append(t3.html())
o.append(t3.box(4, len(r3) - 1, '"error"', OR))
o.append(tag(t3.xs(len(r3) - 1, r3[-1][1]) + 40, t3.y(len(r3) - 1), "연습 서버는 error, FastAPI는 detail", lt(OR), 4, 26))
o.append(caption(t3.top + t3.h + 26, "/products/2는 4강, /orders는 5강에서 만들어요", 5, size=28))
W("nf", o, "2강 연습 서버에서는 /products/2가 볼펜을 줬어요. 오늘 서버에 보내면 404 Not Found예요. 아직 그 주소에 함수를 달지 않았으니까요. 본문은 FastAPI가 알아서 만든 {\"detail\":\"Not Found\"}예요. /orders도 같은 404예요. 아래는 연습 서버가 없는 9번 상품에 준 404예요. 번호는 같아도 본문의 이름이 달라요. 연습 서버는 error, FastAPI는 detail이라는 이름에 이유를 담아요. 화면에서 오류 이유를 꺼낼 때 이 이름을 써요. 아래 두 칸은 헤더 줄을 줄였어요. /products/2는 4강, /orders는 5강에서 만들어요." + CURLN + " 맨 아래는 2강 연습 서버를 같은 방법으로 켜고 보낸 결과예요.")

# 405
o = [sec("na")] + H(P5, "주소는 있는데 메서드가 다르면 405와 allow 헤더가 와요")
na = step_of(S5, "curl -i -X POST localhost:8000/products")
rows = ROWS(na["cmd"], scene_out(na))
t1 = tterm(96, 196, 1728, rows, 32, "터미널 2 · 고객")
o.append(t1.html())
o.append(t1.under(1, 0, "-X POST", REQ))
o.append(t1.box(2, 1, "405 Method Not Allowed", RED))
i_al = next(k for k, r in enumerate(rows) if r[1].startswith("allow:"))
o.append(t1.box(3, i_al, "allow: GET", HDR))
o.append(tag(t1.xs(i_al, rows[i_al][1]) + 40, t1.y(i_al), "이 주소에 쓸 수 있는 메서드", lt(HDR), 3, 28))
ed = py_ed(96, t1.top + t1.h + 40, 1100, ['@app.get("/products")'], start=18, fs=40, attrs=fade(4))
o.append(ed.html())
o.append(ed.boxw(4, 0, "get", RED))
o.append(tag(1240, ed.cy(0), "GET만 달았어요. POST는 5강의 @app.post", INK, 4, 28, w=584))
W("na", o, "이번에는 /products에 POST를 보내 봐요. 주소는 있는데 그 주소에 GET만 달아 뒀어요. 그래서 FastAPI는 405 Method Not Allowed로 답하고, allow 헤더에 쓸 수 있는 메서드 GET을 적어 줘요. 2강 연습 서버가 Allow: GET을 붙인 것과 같은 약속이에요. 404는 주소가 없을 때, 405는 주소는 있는데 메서드가 없을 때예요. POST를 받는 @app.post는 5강에서 써요. 이 405와 allow 헤더도 우리가 따로 쓴 코드 없이 FastAPI가 만들어 줘요." + CURLN)

# saving restarts the server
o = [sec("reload")] + H(P5, "저장하면 서버가 스스로 다시 켜져요")
YJ = S131[:9] + ['    {"id": 5, "name": "지우개", "price": 5200, "soldOut": False},'] + S131[9:10]
assert "\n".join(YJ) + "\n" + "\n".join(S131[10:]) + "\n" == RES["files"]["s131"].replace(S131[8] + "\n", S131[8] + "\n" + YJ[9] + "\n")
ed = py_ed(96, 196, 1728, YJ[8:11], start=9, fs=24)
o.append(ed.html())
o.append(ed.tint(1, 1, 1, SRV, 0.3))
o.append(tag(1180, ed.cy(1), "실험이에요. 확인하면 지우고 저장해요", lt(OR), 1, 26, lead=False))
yr = srv_lines(DEV["eraser_reload"])
ts = tterm(96, ed.top + ed.h + 20, 1728, yr, 21, "터미널 1 · 서버 (켜 둔 그대로)", fade(2))
o.append(ts.html())
o.append(ts.lsp(2, 0))
o.append(tag(1180, ts.y(0), "저장을 알아챘어요 (노랑: WARNING)", lt(OR), 2, 24, lead=False))
o.append(ts.lsp(3, 1, len(yr) - 1))
o.append(tag(1180, ts.y(3), "앱을 끄고 새로 읽어 다시 켜요", lt(SRV), 3, 24, lead=False))
o.append(lspot_off(4))
yc = DEV["eraser"][0]
rows = ROWS(yc["cmd"], scene_out(yc), wrap_keep(scene_out(yc), ['"name":"지우개"']))
tcy = tterm(96, ts.top + ts.h + 20, 1728, rows, 21, "터미널 2 · 고객", fade(4))
o.append(tcy.html())
i_y = next(k for k, r in enumerate(rows) if "지우개" in r[1])
o.append(tcy.mark(4, i_y, "지우개", SRV))
W("reload", o, "서버를 켜 둔 채로 상품에 지우개 한 줄을 더하고 저장해 봐요. 서버 터미널에 노란 막대 줄이 찍혀요. WatchFiles가 main.py가 바뀐 걸 알아채고 다시 읽겠다는 뜻이에요. 노랑은 WARNING 등급인데, 잘못됐다는 뜻이 아니라 눈여겨보라는 알림이에요. 이어서 앱을 끄고 새 코드로 다시 켜요. Application startup complete가 다시 나오면 준비가 끝난 거예요. 같은 curl을 보내면 지우개까지 다섯 개가 와요. 끄고 다시 켤 필요가 없어요. 이 실험은 확인했으면 지우개 줄을 지우고 저장해서 되돌려요. 수업 코드는 상품 네 개로 이어가요." + DEVN + CURLN)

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


o = [sec("docs")] + H(P6, "/docs를 열면 우리 API가 문서로 그려져요")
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
o.append(tag(fx_, 722, "함수 이름이 설명 글자가 돼요", FN, 2, 26, lead=False))
o.append(caption(838, "브라우저 주소창에 127.0.0.1:8000/docs를 열면, 서버가 이 문서 화면을 내줘요", 3))
o.append(why("코드에 주소를 달기만 하면 문서가 저절로 생겨서, 화면을 만드는 사람이 따로 묻지 않아도 돼요.", 4))
W("docs", o, "서버를 켠 채로 브라우저에서 http://127.0.0.1:8000/docs를 열어요. fastapi dev가 Documentation at으로 알려 준 주소예요. Swagger UI라는 문서 화면이 열리고, 우리가 단 두 주소가 GET 상자 두 개로 보여요. 오른쪽 글자 Home과 Read Products는 함수 이름 home과 read_products에서 왔어요. 밑줄을 띄어쓰기로, 첫 글자를 대문자로 바꿨어요. 코드에 주소를 하나 더 달면 이 화면에도 저절로 한 줄이 늘어요. 2강에서 손으로 쓴 API 표가 여기서는 코드에서 바로 만들어져요. 화면은 이 서버의 실제 openapi.json으로 다시 그린 재구성 그림이에요. 실제 화면은 색과 간격이 조금 달라요.")

# openapi.json
o = [sec("openapi")] + H(P6, "/docs 화면은 /openapi.json이라는 JSON을 읽어서 그려요")
oc = step_of(S5, "curl localhost:8000/openapi.json")
rows = ROWS(oc["cmd"], scene_out(oc), wrap_keep(scene_out(oc), ['"summary":"Home"', '"summary":"Read Products"', '"/products":', '"/":']))
to = tterm(96, 196, 1728, rows, 22, "터미널 2 · 고객")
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
o.append(p(f"position:absolute;left:96px;top:{ty0}px;font-size:26px;font-weight:700;color:{SUB}", "같은 내용을 칸별로 나눠 본 모양 (responses 안은 줄였어요)", fade(2)))
o.append(f'<div{STAGGER(2, 50)} style="position:absolute;left:96px;top:{ty0 + 46}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:40px;display:flex;flex-direction:row;align-items:center;padding-left:{40 * d}px">'
                   + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{c};white-space:pre", e(k_) + ":") + p(f"margin-left:14px;font-family:{MONO};font-size:26px;color:{SUB};white-space:pre", e(v_)) + '</div>' for k_, v_, d, c in TREE) + '</div>')
o.append(tag(980, ty0 + 46 + 3 * 40 + 20, "주소마다 메서드, 설명, 응답이 적혀 있어요", INK, 3, 26, lead=False))
W("openapi", o, "/docs 화면은 어디서 주소 목록을 알아낼까요? 같은 서버의 /openapi.json을 curl로 불러 보면 답이 있어요. FastAPI가 우리 코드에서 주소와 메서드, 함수 이름을 모아 만든 JSON이에요. 한 줄로 붙어 있어서 터미널 끝에서 접혀 보여요. 아래는 같은 내용을 칸별로 나눠 본 모양이에요. paths 안에 / 와 /products가 있고, 각각 get 아래에 summary와 responses가 있어요. 이런 모양의 문서를 OpenAPI라고 불러요. /docs는 이 JSON을 읽어서 화면을 그리고, 다른 도구도 이 JSON을 읽어 API를 알아내요. 아래 칸별 모양은 터미널 출력을 사람이 읽기 좋게 나눠 적은 것이고, responses 안의 내용은 줄였어요." + CURLN)

# Try it out
o = [sec("tryit")] + H(P6, '"Try it out"과 "Execute"를 누르면 진짜 요청이 가요')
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
tl2 = tterm(1260, 300, 564, [lg], 18, "터미널 1 · 서버", fade(3))
o.append(tl2.html())
o.append(p(f"position:absolute;left:1260px;top:{300 + tl2.h + 20}px;width:564px;font-size:24px;line-height:1.5;color:{SUB}", "서버 터미널에 curl로 보낼 때와 같은 줄이 찍혀요", fade(3)))
o.append(p(f"position:absolute;left:1260px;top:560px;width:564px;font-size:24px;line-height:1.5;color:{SUB}", "Curl 칸은 같은 요청을 curl 명령으로 적은 모양이에요", fade(3)))
o.append(note(1260, 900, 564, "재구성 그림: 응답 본문과 헤더, 서버 줄은 같은 서버에서 받은 실제 값이에요", GRAY, 20))
W("tryit", o, "GET /products 상자를 누르면 펼쳐져요. 오른쪽 Try it out을 누르고, 파란 Execute를 누르면 브라우저가 진짜로 GET /products를 보내요. 아래에 Curl 칸에는 같은 요청을 curl 명령으로 적은 모양이, Request URL에는 보낸 주소가 나와요. Server response의 200이 상태 코드이고, 왼쪽 검은 칸이 응답 본문, 오른쪽이 응답 헤더예요. 본문은 Swagger UI가 보기 좋게 줄을 나눠 보여 줘요. 서버 터미널에도 GET /products 200 줄이 쌓여요. 4강부터 쿼리와 본문을 보낼 때 이 화면에서 칸을 채워 바로 보내 볼 수 있어요. 이 장은 재구성 그림이에요. Swagger UI 화면을 다시 그렸고, 본문과 헤더, 서버 줄은 같은 서버에 curl로 받은 실제 값이에요. Curl 칸은 Mac의 브라우저에서 실제로 Execute를 눌러 나온 글자예요. 'accept: */*'는 어떤 모양의 답이든 받겠다는 뜻이에요. 실제 화면에서는 응답 본문이 길어 칸 안에서 스크롤돼요.")

# =====================================================================================================================
# Part 7: the earlier servers
# =====================================================================================================================
P7 = "7. 앞 강의와 비교"

o = [sec("cmp_table")] + H(P7, "같은 8000번이라도 답을 만드는 방법이 달라요")
w_post = kinds(clean(pst["out"]))[0][1].split(" ", 1)[1].split(" (")[0]
cols = [("", 260), ("React 13강 http.server", 520), ("2강 shop_server.py", 440), ("오늘 FastAPI", 508)]
srvh = lambda t: next(l for l in clean(t).split("\n") if l.lower().startswith("server:")).split(": ", 1)[1]
CR = [("켜는 명령", "uv run python -m http.server 8000", "uv run shop_server.py", "uv run fastapi dev"),
      ("답을 만드는 법", "폴더의 파일을 그대로", "191줄 코드가 직접", "함수가 return한 값"),
      ("POST /orders", w_post, "201 Created", "404 (5강에서 만들어요)"),
      ("server 헤더", srvh(pst["out"]), srvh(p201["out"]), srvh(ci["out"])),
      ("코드는 누가", "파이썬에 들어 있어요", "받아서 켜기만", "우리가 20줄")]
colors = {(r, 3): SRV for r in range(len(CR))}
colors[(2, 1)] = RED
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in CR], 24, 104, attrs=STAGGER(1, 90), colors=colors, mono_cols=(1, 2, 3)))
o.append(caption(860, "http.server는 있는 파일을 내주고, 연습 서버와 FastAPI는 코드가 답을 만들어요", 2))
W("cmp_table", o, "지금까지 8000번에서 만난 서버 셋을 나란히 놓았어요. React 13강의 http.server는 폴더에 있는 products.json을 찾아 그대로 내줘요. 그래서 POST를 보내면 501이에요. 2강의 연습 서버는 191줄 코드가 주소를 나누고 답을 만들어서 주문을 받아요. 오늘 FastAPI 서버는 우리가 쓴 함수가 답을 만들어요. /orders 함수는 아직 없어서 404이고, 5강에서 만들어요. server 헤더를 보면 누가 답했는지 알 수 있어요. 앞의 둘은 파이썬 표준 라이브러리, 오늘은 uvicorn이에요. 표의 501, 201, 404와 server 헤더는 모두 같은 POST를 세 서버에 실제로 보낸 결과예요.")

# web server and app server
o = [sec("cmp_roles")] + H(P7, "nginx는 파일을 주는 웹 서버, FastAPI는 답을 만드는 앱 서버예요")
o.append(p(f"position:absolute;left:96px;top:210px;font-size:34px;font-weight:900;color:{GRAY}", "웹 서버", fade(1)))
o.append(p(f"position:absolute;left:96px;top:262px;font-size:26px;color:{SUB}", "nginx (Docker와 데이터베이스 3강), http.server", fade(1)))
o.append(nbox(96, 320, 300, 130, "GET /products/", CLI, None, 1, fs=28))
o.append(arrow(404, 385, 540, 385, REQ, 1, 5, 16))
o.append(nbox(548, 320, 330, 130, "index.html", GRAY, "폴더에 있는 파일", 1, fs=28))
o.append(p(f"position:absolute;left:96px;top:478px;width:800px;font-size:28px;line-height:1.45;font-weight:700;color:{INK};word-break:keep-all", "있는 파일을 찾아 그대로 보내요. 카운터에서 진열된 빵을 집어 주는 일이에요", fade(1)))
o.append(f'<div{fade(2)} style="position:absolute;left:960px;top:210px;width:2px;height:400px;background:{LINE}"></div>')
o.append(p(f"position:absolute;left:1024px;top:210px;font-size:34px;font-weight:900;color:{SRV}", "앱 서버", fade(2)))
o.append(p(f"position:absolute;left:1024px;top:262px;font-size:26px;color:{SUB}", "FastAPI와 uvicorn, 2강 연습 서버", fade(2)))
o.append(nbox(1024, 320, 300, 130, "GET /products", CLI, None, 2, fs=28))
o.append(arrow(1332, 385, 1468, 385, REQ, 2, 5, 16))
o.append(nbox(1476, 320, 348, 130, "read_products()", FN, "코드를 실행해 답을 만들어요", 2, fs=28))
o.append(p(f"position:absolute;left:1024px;top:478px;width:800px;font-size:28px;line-height:1.45;font-weight:700;color:{INK};word-break:keep-all", "요청이 올 때마다 코드를 실행해 답을 만들어요. 주문받은 음료를 만드는 출고예요", fade(2)))
yy = 680
o.append(nbox(96, yy, 260, 120, "고객", CLI, None, 3, fs=30))
o.append(arrow(364, yy + 60, 520, yy + 60, REQ, 3, 5, 16))
o.append(nbox(528, yy, 330, 120, "nginx :80", GRAY, "앞에서 받아 나눠요", 3, fs=30))
o.append(poly([(866, yy + 40), (1040, yy - 10), (1180, yy - 10)], GRAY, 3, 4, 14))
o.append(poly([(866, yy + 80), (1040, yy + 130), (1180, yy + 130)], SRV, 3, 4, 14))
o.append(p(f"position:absolute;left:1190px;top:{yy - 28}px;font-family:{MONO};font-size:26px;color:{GRAY};white-space:pre", "/        → 화면 파일 (nginx가 바로)", fade(3)))
o.append(p(f"position:absolute;left:1190px;top:{yy + 112}px;font-family:{MONO};font-size:26px;font-weight:700;color:{SRV};white-space:nowrap", "/api/... → FastAPI :8000", fade(3)))
o.append(caption(890, "실제 서비스는 둘을 같이 써요. 배포는 이 과목에서 다루지 않아요", 4, SUB, 28))
W("cmp_roles", o, "Docker와 데이터베이스 3강에서 nginx를 웹 서버라고 부르고, FastAPI 같은 것을 앱 서버라고 이름만 말했어요. 오늘 그 앱 서버를 직접 만든 거예요. 웹 서버는 요청이 오면 폴더에서 파일을 찾아 그대로 보내요. React 13강의 http.server도 같은 일을 했어요. 앱 서버는 요청이 올 때마다 코드를 실행해서 그때그때 답을 만들어요. 그날의 상품, 품절, 주문처럼 바뀌는 답은 앱 서버의 일이에요. 실제 서비스에서는 nginx를 앞에 두고 화면 파일은 nginx가 바로 주고, /api 같은 주소는 뒤의 FastAPI에 넘겨요. Docker와 데이터베이스 3강의 리버스 프록시예요. 그렇게 묶어 배포하는 일은 이 과목에서 다루지 않아요. 아래 그림은 설명을 위한 그림이고 실행한 결과가 아니에요.")

# =====================================================================================================================
# Part 8: errors
# =====================================================================================================================
P8 = "8. 자주 나는 오류"

o = [sec("e_conn")] + H(P8, "서버를 켜지 않고 curl을 보내면 Failed to connect예요")
st = srv_lines(DEV["stopped"])
ts = tterm(96, 196, 1728, st[-2:] + [("cmd", "")], 30, "터미널 1 · 서버 (꺼진 뒤)")
o.append(ts.html())
o.append(tag(ts.xs(2, "") + 40, ts.y(2), "프롬프트가 돌아왔으면 서버는 꺼져 있어요", lt(SUB), 1, 26))
oc_ = SC["off"][0]
tc = tterm(96, ts.top + ts.h + 40, 1728, ROWS(oc_["cmd"], scene_out(oc_)), 30, "터미널 2 · 고객", tid="offterm")
o.append(tc.html())
o.append(tc.box(2, 1, "curl: (7) Failed to connect", RED))

o.append(tag(tc.x + 24, tc.top + tc.h + 40, "번호도 본문도 없어요. 요청이 서버까지 가지 못했어요", RED, 2, 28, lead=False))
o.append(caption(tc.top + tc.h + 110, "서버 터미널에서 uv run fastapi dev를 다시 켜고, Application startup complete를 본 뒤에 보내요", 3, size=28))
W("e_conn", o, "가장 자주 만나는 오류예요. 서버 터미널을 보면 Stopping reloader process 아래에 프롬프트가 돌아와 있어요. 서버가 꺼졌다는 뜻이에요. 이 상태로 curl을 보내면 curl: (7) Failed to connect가 나와요. 8000번에서 기다리는 프로그램이 없어서 연결 자체를 못 했어요. 2강에서 포트를 잘못 적었을 때 본 오류와 같아요. 상태 코드가 없으면 요청이 서버까지 가지 못한 거예요. 서버 터미널에서 다시 켜고, Application startup complete가 나온 뒤에 보내요. 터미널을 닫거나 VS Code를 끄면 서버도 같이 꺼져요." + CURLN)

o = [sec("e_port")] + H(P8, "같은 서버를 두 번 켜면 Address already in use예요")
sec_ = srv_lines(DEV["second"])
rows = [("cmd", "uv run fastapi dev")] + sec_
t2 = tterm(96, 196, 1728, rows, 28, "터미널 3 · 서버를 하나 더 켜 봄", tid="portterm")
o.append(t2.html())
i_e = next(k for k, r in enumerate(rows) if "Errno" in r[1])
o.append(t2.box(1, i_e, rows[i_e][1].split("▕", 1)[1].strip(), RED))
o.append(shake(1, "portterm"))
o.append(tag(t2.xs(i_e, rows[i_e][1]) + 40, t2.y(i_e), "8000번은 이미 쓰고 있어요 (Mac은 Errno 48)", lt(RED), 1, 26))
i_s = next(k for k, r in enumerate(rows) if "Server started at" in r[1])
o.append(t2.mark(2, i_s, "Server started at", GRAY, 0, 0.3))
o.append(tag(t2.x + 1000, t2.y(i_s), "이 줄이 보여도 켜지지 않았어요", lt(SUB), 2, 24, lead=False))
o.append(caption(t2.top + t2.h + 34, "먼저 켠 터미널에서 Ctrl+C로 꺼요. 앞 강의의 서버는 이 오류 없이 같이 켜지기도 하니 모두 끄고 시작해요", 3, size=28))
W("e_port", o, "터미널 1에서 서버를 켜 둔 것을 잊고, 다른 터미널에서 uv run fastapi dev를 또 치면 이렇게 나와요. 앞쪽 안내는 평소처럼 나와서 켜진 것 같지만, 마지막 빨간 막대 줄이 [Errno 98] Address already in use예요. 8000번 문을 이미 다른 서버가 쓰고 있다는 뜻이에요. 번호 98은 Linux에서 찍은 값이고, Mac에서는 같은 오류가 [Errno 48]로 나와요. 먼저 켠 터미널을 찾아 Ctrl+C로 끄고 다시 켜요. Mac에서 앞 강의의 서버를 켜 둔 채면 더 헷갈려요. 2강 연습 서버나 React 13강의 http.server가 켜져 있어도 fastapi dev가 이 오류 없이 켜졌어요. http.server와 같이 켰을 때는 curl localhost:8000/products에 http.server가 404 File not found로 답했어요. 누가 답했는지는 curl -i의 server 줄로 알 수 있어요. uvicorn이 아니면 앞 강의의 서버를 꺼요. 빨간 막대는 ERROR 등급이에요. 빈 줄은 줄였어요." + DEVN)

o = [sec("e_find")] + H(P8, "main.py가 아니면 fastapi dev가 파일을 못 찾아요")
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
o.append(tag(t3.x + 24, t3.top + t3.h + 30, "app이 아닌 이름도 찾아 주지만, 수업에서는 app으로 써요", OR, 3, 26, lead=False))
o.append(caption(t3.top + t3.h + 80, "fastapi dev는 main.py, app.py, api.py 순으로 파일을 찾아요. 파일 이름은 main.py로 둬요", 4, size=28))
W("e_find", o, "main.py 이름을 server.py로 바꾸고 uv run fastapi dev를 치면 Could not find a default file to run이 나와요. fastapi dev는 이름을 적지 않으면 main.py, app.py, api.py 순서로 파일을 찾는데 셋 다 없어서예요. uv run fastapi dev server.py처럼 파일 이름을 적어 주면 server.py의 app을 찾아 켜요. 반대로 app 이름을 shop로 바꾸는 건 괜찮아요. fastapi dev가 app을 먼저 찾고, 없으면 파일 안의 FastAPI 앱을 찾아 main:shop로 켜요. 그래도 다른 강의와 자료가 모두 main.py와 app을 쓰니 그대로 둬요." + DEVN)

o = [sec("e_null")] + H(P8, "return을 빼먹으면 200인데 본문이 null이에요")
NR = S131[17:20]
NR = [NR[0], NR[1], "    products"]
ed = py_ed(96, 196, 1100, NR, start=18, fs=40)
o.append(ed.html())
o.append(ed.boxw(1, 2, "products", RED))
o.append(tag(1240, ed.cy(2), "return이 빠졌어요", RED, 1, 30))
nr_ = DEV["noret"][0]
rows = ROWS(nr_["cmd"], scene_out(nr_))
tn = tterm(96, ed.top + ed.h + 40, 1728, rows, 28, "터미널 2 · 고객", fade(2))
o.append(tn.html())
o.append(tn.box(2, 1, "200 OK", GR))
o.append(tn.box(3, len(rows) - 1, "null", RED))
o.append(tag(tn.xs(len(rows) - 1, "null") + 40, tn.y(len(rows) - 1), "함수가 돌려준 None이 JSON null로", lt(RED), 3, 26))
o.append(caption(tn.top + tn.h + 34, "오류가 아니라서 서버는 200을 줘요. 본문이 null이면 return 줄부터 봐요", 4))
W("e_null", o, "read_products 안에 return을 빼고 products만 적었어요. 파이썬 입장에서는 틀린 코드가 아니라서 서버는 그대로 켜지고, 요청에도 200 OK를 줘요. 그런데 본문이 null이에요. 파이썬 프로그래밍 8강에서 본 것처럼 return이 없는 함수는 None을 돌려줘요. FastAPI는 그 None을 JSON의 null로 바꿔 보냈어요. 오류 메시지가 없어서 찾기 어려운 함정이에요. 200인데 본문이 null이면 그 주소의 함수에 return이 있는지부터 봐요. 확인한 뒤에는 return products로 되돌려요." + CURLN)

o = [sec("e_syntax")] + H(P8, "문법 오류가 있으면 저장해도 앱이 뜨지 않아요")
ed = py_ed(96, 196, 1000, ["def read_products()"], start=19, fs=36)
o.append(ed.html())
o.append(ed.boxw(1, 0, "()", RED))
o.append(tag(1140, ed.cy(0), "줄 끝의 : 를 빼먹었어요", RED, 1, 28))
sr = srv_lines(DEV["syntax_reload"])
i_tb = next(k for k, r in enumerate(sr) if r[1].startswith("Traceback"))
i_f = next(k for k, r in enumerate(sr) if "shop-api/main.py" in r[1])
n_down = i_tb - 2
keep = sr[:1] + [("dim", f"  (앱을 끄는 {n_down}줄은 줄였어요)")] + sr[i_tb - 1:i_tb + 1] + [("dim", f"  (… Traceback 가운데 {i_f - i_tb - 1}줄은 줄였어요 …)")] + [("err" if r[1].startswith("SyntaxError") else "fa", r[1]) for r in sr[i_f:]]
ts = tterm(96, ed.top + ed.h + 24, 1728, keep, 22, "터미널 1 · 서버 (켜 둔 그대로)", fade(2))
o.append(ts.html())
o.append(ts.box(2, len(keep) - 1, keep[-1][1], RED))
i_fl = next(k for k, r in enumerate(keep) if "shop-api/main.py" in r[1])
o.append(ts.mark(2, i_fl, "line 19", OR))
sy = DEV["syntax"]
tc = tterm(96, ts.top + ts.h + 20, 1728, [("cmd", sy[0]["cmd"]), ("fa", clean(sy[0]["out"]).strip())], 24, "터미널 2 · 고객", fade(3))
o.append(tc.html())
o.append(tag(tc.x + 420, tc.y(1), "답이 오지 않아 멈춰 있다가, Ctrl+C로 그만뒀어요", lt(RED), 3, 26, lead=False))
o.append(caption(tc.top + tc.h + 28, "마지막 줄의 SyntaxError와 줄 번호를 보고 고친 뒤 저장하면 다시 켜져요", 4, size=28))
W("e_syntax", o, "def read_products() 끝의 콜론을 빼먹고 저장했어요. 서버는 앞 장처럼 저장을 알아채고 앱을 다시 켜려다, main.py를 읽는 데서 멈춰요. 긴 Traceback은 오류가 난 길이에요. FastAPI 1강에서 배운 대로 맨 아래부터 읽어요. SyntaxError: expected ':'가 콜론이 필요하다는 뜻이고, 그 위 File 줄이 main.py의 19번째 줄을 가리켜요. 이때 curl을 보내면 오류도 답도 없이 멈춰 있어요. 8000번 문은 지켜보는 프로그램이 잡고 있는데, 답할 앱이 없어서예요. 한참 기다리다 Ctrl+C로 그만뒀어요. curl에 -m 5를 붙이면 5초 뒤 curl: (28) Operation timed out으로 끝나요. 콜론을 넣고 저장하면 서버가 다시 켜지고 같은 curl에 상품이 와요. 서버를 껐다 켤 필요는 없어요. 가운데 Traceback의 중간 줄은 줄였어요." + DEVN + CURLN)

# =====================================================================================================================
# Part 9: real situations
# =====================================================================================================================
P9 = "9. 실제 상황"

o = [sec("x_same")] + H(P9, "2강에서 보낸 curl을 오늘 서버에 그대로 보내 봐요")
pm = step_of(pr["steps"], 'curl "localhost:8000/products?maxPrice=5000"')
fm = step_of(S5, 'curl "localhost:8000/products?maxPrice=5000"')
cnt = lambda t: len(json.loads(scene_out({"out": t})))
cols = [("2강의 명령", 700), ("2강 연습 서버", 360), ("오늘 FastAPI 서버", 668)]
XR = [("curl localhost:8000/products", f"상품 {cnt(step_of(pr['steps'], 'curl localhost:8000/products')['out'])}개", f"상품 {cnt(step_of(S5, 'curl localhost:8000/products')['out'])}개 (한 줄로 붙여서)"),
      ('curl "localhost:8000/products?maxPrice=5000"', f"상품 {cnt(pm['out'])}개", f"상품 {cnt(fm['out'])}개, 조건을 아직 몰라요 · 4강"),
      ("curl localhost:8000/products/2", "볼펜 하나" if '"볼펜"' in step_of(pr["steps"], "curl localhost:8000/products/2")["out"] else "?", scene_out(step_of(S5, "curl localhost:8000/products/2")) + " · 4강"),
      ("curl -X POST …/orders -H … -d …", "201, 주문 1번", scene_out(step_of(S5, "curl -X POST localhost:8000/orders " + POST1.split("orders ", 1)[1])) + " · 5강"),
      ("curl -i -X POST localhost:8000/products", "405, Allow: GET", "405, allow: GET")]
colors = {(0, 2): SRV, (4, 2): SRV, (1, 2): OR, (2, 2): OR, (3, 2): OR}
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in XR], 25, 104, attrs=STAGGER(1, 100), colors=colors, mono_cols=(0,)))
o.append(caption(820, "메서드와 주소가 같으면 같은 답이 와요. 주황 줄은 아직 함수를 달지 않은 요청이에요", 2))
o.append(note(96, 890, 1728, "maxPrice를 붙여도 오류가 아니라 네 개가 와요. FastAPI는 함수가 받지 않는 쿼리를 그냥 지나쳐요.", None, 26, fade(3)))
W("x_same", o, "2강에서 연습 서버에 보낸 명령을 오늘 서버에 그대로 보내 봤어요. 상품 목록은 같은 네 개가 와요. 연습 서버는 줄을 나눠 보냈고 FastAPI는 한 줄로 붙여 보내지만, JSON 값은 같아요. /products에 POST를 보내면 둘 다 405와 GET만 된다는 헤더예요. 주황 줄은 아직 만들지 않은 기능이에요. 가격 조건을 붙여도 오류 없이 네 개가 다 와요. FastAPI는 함수가 받겠다고 적지 않은 쿼리는 그냥 지나쳐요. /products/2와 주문은 404예요. 4강과 5강에서 이 줄을 하나씩 채우면 연습 서버와 같은 답이 와요. 연습 서버 칸은 2강의 연습 서버를 같은 방법으로 켜고 보낸 결과예요." + CURLN)

o = [sec("x_change")] + H(P9, "볼펜 품절이 풀렸어요. True를 False로 바꾸고 저장해요")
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
tl = tterm(96, ts.top + ts.h + 24, 1728, rows, 25, "터미널 2 · 고객", fade(3))
o.append(tl.html())
i_l = next(k for k, r in enumerate(rows) if '"name":"볼펜"' in r[1])
seg = '"soldOut":false'
k_l = rows[i_l][1].index('"name":"볼펜"')
o.append(tl.box(3, i_l, seg, SRV, nth=rows[i_l][1][:k_l].count(seg)))
o.append(caption(tl.top + tl.h + 34, "끄지 않고 저장만 해도 바로 바뀌어요. 확인했으면 True로 되돌려요", 4))
W("x_change", o, "쇼핑몰에서 볼펜 우유가 들어와 품절이 풀렸다고 해 봐요. main.py의 볼펜 줄에서 soldOut을 True에서 False로 바꾸고 저장해요. 서버 터미널에 WatchFiles 줄이 찍히고, 앞 장에서 본 다시 켜기 줄들이 지나가요. 가운데 줄은 줄였어요. curl을 보내면 볼펜의 soldOut이 false로 와요. 서버를 끄고 다시 켤 필요가 없어요. 다만 이 서버는 상품이 코드에 있어서, 바꿀 때마다 코드를 고쳐야 해요. 7강에서는 요청으로 상품을 고치고, 8강에서는 데이터베이스에 둬요. 수업 코드는 볼펜이 품절인 모양으로 이어가니, 확인했으면 True로 되돌려 저장해요." + DEVN + CURLN)

o = [sec("x_react")] + H(P9, "9강에서는 React와 Next.js 화면이 이 주소를 불러요")
o.append(nbox(96, 230, 420, 150, "React 앱", CLI, "localhost:5173", 1, fs=34))
o.append(nbox(96, 470, 420, 150, "Next.js 서버", CLI, "localhost:3000", 2, fs=34))
o.append(nbox(1404, 330, 420, 190, "FastAPI", SRV, "localhost:8000 · GET /products", None, fs=40))
o.append(arrow(524, 305, 1396, 395, REQ, 1, 5, 18))
o.append(arrow(524, 545, 1396, 455, REQ, 2, 5, 18))
o.append(label(960, 300, 'fetch("/api/products")', REQ, 1, 26))
o.append(label(960, 560, 'fetch("http://localhost:8000/products")', REQ, 2, 26))
cols = [("", 300), ("앞에서 부른 주소", 700), ("9강에서 부를 주소", 728)]
RR = [("React 13강", 'fetch("/api/products.json")', 'fetch("/api/products")'),
      ("Next.js 6강", 'fetch("http://localhost:8000/api/products.json")', 'fetch("http://localhost:8000/products")')]
o.append(table(96, 680, 1728, cols, [[e(c) for c in r] for r in RR], 24, 80, attrs=rise(3), colors={(0, 2): SRV, (1, 2): SRV}, mono_cols=(1, 2)))
o.append(caption(930, "products.json 파일 대신, 오늘 만든 함수가 답해요", 4))
W("x_react", o, "9강 예고예요. React 13강에서 React 앱은 Vite proxy를 거쳐 http.server의 products.json을 불렀고, Next.js 6강에서는 Next 서버가 같은 파일을 8000번에서 받아 왔어요. 9강에서는 같은 자리에 오늘 만든 FastAPI 서버를 두고, 주소를 /products로 바꿔요. 파일을 내주던 서버 대신 함수가 답하니까, 7강에서 상품을 고치면 화면에도 바로 나와요. 브라우저가 5173번에서 8000번을 직접 부를 때 막히는 CORS를 FastAPI 쪽에서 푸는 방법도 9강에서 봐요. 이 장은 9강 내용을 미리 그린 그림이고, 여기서 실행한 결과는 없어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + H(PW, "막힐 때 보는 표")
cols = [("메시지", 720), ("원인", 520), ("해결", 488)]
TRB = [("zsh: no matches found: fastapi[standard]", "zsh가 [ ]를 파일 이름 패턴으로 읽어요", '"fastapi[standard]"로 감싸요'),
       ("curl: (7) Failed to connect … port 8000", "서버가 꺼져 있어요", "uv run fastapi dev로 켜요"),
       ("[Errno 98] Address already in use", "8000번에 서버가 이미 있어요(Mac 48)", "켜 둔 터미널에서 Ctrl+C"),
       ("Could not find a default file to run", "main.py가 없어요", "파일 이름을 main.py로"),
       ('{"detail":"Not Found"} (404)', "함수를 달지 않은 주소예요", "@app.get의 주소와 비교해요"),
       ('{"detail":"Method Not Allowed"} (405)', "그 주소에 없는 메서드예요", "allow 헤더를 봐요"),
       ("200인데 본문이 null", "return을 빠뜨렸어요", "return 줄을 넣어요"),
       ("SyntaxError, curl이 멈춰요", "문법 오류로 앱이 안 떠요", "맨 아래 줄을 보고 고쳐 저장해요")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 24, 82, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 메시지 칸의 글자로 찾아서 원인과 해결을 봐요. 위 네 줄은 서버를 켜기 전이나 켤 때, 아래 네 줄은 서버가 켜진 뒤에 만나요. 번호가 없는 curl (7)은 서버까지 가지 못한 경우이고, 404와 405는 서버가 FastAPI의 약속대로 답한 경우예요.")

o = [sec("recap")] + H(PW, "오늘 배운 것을 언제 쓰나요")
RCP = [("새 API 프로젝트를 만들어요", "uv init --no-package", 'uv add "fastapi[standard]"', CLI),
       ("서버 앱 하나를 만들어요", "FastAPI()", "app = FastAPI()", SRV),
       ("주소 하나에 답해요", "@app.get + def + return", '@app.get("/products")', FN),
       ("서버를 켜요", "fastapi dev", "uv run fastapi dev", SRV),
       ("응답과 기록을 봐요", "curl -i, 서버 터미널", "curl -i localhost:8000/products", RESP),
       ("API 문서를 봐요", "/docs, /openapi.json", "http://127.0.0.1:8000/docs", HDR)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:500px;font-size:28px;color:{INK}", e(when)) + p(f"width:470px;font-family:{MONO};font-size:25px;font-weight:700;color:{c};white-space:nowrap", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "4강에서는 /products/2로 상품 하나만 꺼내고, ?maxPrice=5000으로 가격을 걸러요. 오늘 404가 났던 /products/2와 조건을 그냥 지나치던 maxPrice가 제대로 답해요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 새 API 프로젝트는 uv init --no-package와 큰따옴표로 감싼 uv add로 시작해요. app = FastAPI()로 앱 하나를 만들고, 주소마다 @app.get을 단 함수가 return으로 답해요. 서버는 uv run fastapi dev로 켜고 Ctrl+C로 꺼요. 답은 curl -i와 서버 터미널의 줄로 확인하고, 문서는 /docs에서 봐요. 4강에서는 주소의 번호로 상품 하나를 꺼내는 경로 매개변수와, 가격으로 거르는 쿼리 매개변수를 함수에 받아요. 오늘 404였던 /products/2와 네 개가 다 왔던 maxPrice 요청이 제대로 답하게 돼요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + H("한 장 요약", "첫 FastAPI 서버를 만들고 켜고 확인할 때 쓰는 것")
CA = [("uv init --no-package shop-api", "새 프로젝트"), ('uv add "fastapi[standard]"', "FastAPI와 서버 설치"), ("uv run fastapi dev", "main.py의 app 켜기"),
      ("Ctrl+C", "서버 끄기 (서버 터미널에서)"), ("curl -i localhost:8000/products", "상태 줄, 헤더, 본문 보기"), ("127.0.0.1:8000/docs", "API 문서 화면")]
CB = [("from fastapi import FastAPI", "FastAPI 가져오기"), ("app = FastAPI()", "앱 하나 = 서버"), ('@app.get("/products")', "GET /products가 오면"),
      ("def read_products():", "이 함수를 불러요"), ("    return products", "값이 JSON 본문으로"), ("True · False · None", "true · false · null")]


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
W("cheatsheet", o, "오늘 쓴 명령과 코드를 한 장에 모았어요. 왼쪽은 프로젝트를 만들고 서버를 켜고 확인하는 명령, 오른쪽은 main.py에서 쓴 모양이에요. 마지막 줄은 파이썬 값이 JSON에서 어떻게 바뀌는지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", CLI, "왜 API 서버인가요", "why", "api"), ("Tool", HDR, "프로젝트 만들기", "init", "pyproject"),
         ("Play", SRV, "가장 작은 서버", "code_app", "stop"), ("Database", FN, "상품 주소 더하기", "code_products", "code_route"),
         ("Search", RESP, "curl로 응답 읽기", "curl_i", "reload"), ("Book", PUR, "/docs와 openapi.json", "docs", "tryit"),
         ("Link", OR, "앞 강의와 비교", "cmp_table", "cmp_roles"), ("Warning", RED, "자주 나는 오류", "e_conn", "e_syntax"),
         ("Star", TEAL, "실제 상황", "x_same", "x_react")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "api", "init", "zsh", "add", "pyproject", "code_app", "code_home", "dev", "first_curl", "stop",
        "code_products", "code_route", "curl_i", "log", "nf", "na", "reload", "docs", "openapi", "tryit", "cmp_table", "cmp_roles",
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
t.append(f'<p style="position:absolute;left:980px;top:{210 + 4 * 132 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 React 13강의 파이썬 서버가 주문을 못 받는 장면에서 시작해서, 오늘 만들 서버의 큰 그림과 API 표를 봐요. 2파트는 shop-api 프로젝트를 만들고 FastAPI를 설치해요. 3파트는 8줄짜리 가장 작은 서버를 켜고 curl로 불러요. 4파트는 상품 주소를 더해요. 5파트는 curl -i와 서버 터미널로 응답을 읽고, 저장하면 서버가 다시 켜지는 걸 봐요. 6파트는 /docs 문서 화면, 7파트는 앞에서 만난 서버들과 비교, 8파트는 자주 나는 오류, 9파트는 실제 상황이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": RES["ran_at"]}, "lists": "js", "title": "첫 FastAPI 서버", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
