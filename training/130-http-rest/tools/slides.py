# Slides of deck 105, cover to part 4. Run through gen.py, which defines the helpers.
POST1 = SC["orders"][1]["cmd"]   # curl -i -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'


def srv_log(scene, upto=None):
    """Server log lines a student sees: the start line, then one line per request (the script's readiness probe GET / is left out)."""
    rows = SC[scene]
    first = rows[-1]["stopped"][0] if "stopped" in rows[-1] else ""
    lines = [first] if first else []
    for r in rows[:upto]:
        lines += r.get("server", [])
    return [l for l in lines if '"GET / HTTP' not in l]


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 2강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">HTTP와<br>REST 기초</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">고객은 요청을 보내고<br>서버는 번호와 함께 답해요</p>']
cov.append(nbox(1120, 190, 300, 130, "curl", "#7FA6F2", "고객", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(1480, 190, 300, 130, "서버", "#5BC48A", ":8000", 2, fill="#252C3A", subc="#C9D2E3"))
for x_ in (1270, 1630):
    cov.append(f'<div{fade(2)} style="position:absolute;left:{x_ - 2}px;top:330px;width:4px;height:440px;background:#3A4356"></div>')
cov.append(arrow(1284, 500, 1616, 500, "#E79A2C", 3, 5, 20))
cov.append(arrow(1616, 690, 1284, 690, "#4FC1C8", 4, 5, 20, dash=True))
cov.append(svgpath("cov-req", "M1330,450 L1450,450"))
cov.append(svgpath("cov-res", "M1570,640 L1450,640"))
cov.append(p(f"position:absolute;left:1325px;top:422px;width:250px;padding:8px 0;border-radius:12px;background:#E79A2C;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "POST /orders", PATH(3, "cov-req", 1300)))
cov.append(p(f"position:absolute;left:1325px;top:612px;width:250px;padding:8px 0;border-radius:12px;background:#4FC1C8;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "201 Created", PATH(4, "cov-res", 1300)))
W("cover", cov, "오늘은 고객과 서버가 주고받는 말, HTTP를 배워요. Docker와 데이터베이스 3강에서 curl로 nginx를 불렀고, React 13강에서 fetch로 products.json을 받았고, Next.js 6강에서는 Next 서버가 파이썬 서버에 물었어요. 그때마다 오간 것이 HTTP 요청과 응답이에요. 오늘은 그 안을 열어서 메서드, 상태 코드, 헤더, 본문을 하나씩 읽고, 주소를 짜는 약속인 REST까지 봐요. FastAPI로 서버를 직접 만들 때도 이 말들을 그대로 써요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why, big picture, the practice server
# =====================================================================================================================
P1 = "1. 왜 HTTP를 알아야 하나요"

o = [sec("why")] + head(P1, "React 13강의 파이썬 서버는 상품을 내주기만 하고, 주문은 못 받아요")
g_cmd, g_out, _ = cmdout("why", 0)
p_cmd, p_out, _ = cmdout("why", 1)
prow = kinds(p_out)
rows = [("cmd", "cd ~/cafe-server"), ("cmd", g_cmd)] + kinds(g_out) + [("cmd", p_cmd)] + prow[:1] + [r for r in prow if r[1].startswith("Content-Type")] + [("dim", "(아래 HTML 21줄은 줄였어요)")]
tc = Term(96, 196, 1728, rows, fit(rows, 1728, 24), "터미널 · 고객")
o.append(tc.html().replace('<div style="position:absolute', '<div id="whyterm" style="position:absolute', 1))
i_g = 2
o.append(tc.mark(1, i_g + 1, "스프링노트", GR, 0, 0.3))
o.append(tag(tc.x + 1100, tc.y(i_g + 2), "가져가기(GET)는 돼요", lt(GR), 1, 28))
i_p = next(k for k, r in enumerate(rows) if r[1] == p_cmd)
o.append(tc.under(2, i_p, '-X POST', REQ))
o.append(tc.under(2, i_p, '-d \'{"name": "딸기볼펜", "price": 6000}\'', BODY))
o.append(tc.box(3, i_p + 1, "501 Unsupported method ('POST')", RED))
o.append(shake(3, "whyterm"))
sl = SC["why"][1]["server"]
ts = sterm(96, tc.top + tc.h + 28, 1728, sl, 22, "서버 터미널 · uv run python -m http.server 8000", fade(4))
o.append(ts.html())
o.append(caption(ts.top + ts.h + 24, "주문을 받으려면 \"새로 만들어 주세요\"라는 말을 알아듣는 서버가 있어야 해요", 5, size=28))
W("why", o, "React 13강에서 켠 파이썬 서버를 다시 켜고 curl로 불러 봐요. 상품을 가져가는 요청은 잘 돼요. 이번에는 같은 주소에 딸기볼펜을 새로 넣어 달라고 보내 봐요. -X POST와 -d가 그 부탁인데, 자세한 뜻은 3파트에서 봐요. 서버는 501 Unsupported method, 그 일은 할 줄 모른다고 답해요. 서버 터미널에도 501이 찍혀요. http.server는 폴더의 파일을 내주기만 하는 서버라서 그래요. 주문을 받는 서버를 만들려면 고객이 무엇을 보내고 서버가 무엇을 돌려주는지부터 알아야 해요. 그 말이 오늘 배울 HTTP예요. 아래 HTML 21줄은 501을 설명하는 기본 페이지라서 줄였어요." + CURLN.replace("연습 서버(shop_server.py)를 uv 0.14.0과 Python 3.15.3으로 켜고", "React 13강의 http.server를 uv 0.14.0과 Python 3.15.3으로 켜고"))

# big picture
o = [sec("big")] + head(P1, "고객이 요청을 보내면, 서버는 응답 하나로 답해요")
o.append(nbox(96, 300, 380, 220, "고객", CLI, "클라이언트", None, fs=40))
o.append(nbox(1444, 300, 380, 220, "서버", SRV, "localhost:8000", None, fs=40))
o.append(arrow(486, 360, 1434, 360, REQ, 1, 5, 22, wipe=True))
o.append(arrow(1434, 460, 486, 460, RESP, 3, 5, 22, dash=True, wipe=True))
o.append(svgpath("big-go", "M560,360 L1200,360"))
o.append(svgpath("big-back", "M1360,460 L720,460"))
o.append(dot(1200, 360, "POST /orders", REQ, PATH(2, "big-go", 1500), 26))
o.append(dot(720, 460, "201 Created", RESP, PATH(4, "big-back", 1500), 26))
o.append(label(960, 312, "요청 (request)", REQ, 1, 26, mono=False))
o.append(label(960, 512, "응답 (response)", RESP, 3, 26, mono=False))
# what the two sides have been so far
CL = [("Docker", "curl"), ("HTML", "브라우저 주소창과 form"), ("React·Next", "fetch")]
SV = [("Docker", "nginx"), ("React", "파이썬 http.server"), ("Next.js", "Next 서버")]
o.append(p(f"position:absolute;left:96px;top:600px;font-size:28px;font-weight:900;color:{CLI}", "지금까지 만난 고객", fade(5)))
o.append(p(f"position:absolute;left:1124px;top:600px;width:700px;text-align:right;font-size:28px;font-weight:900;color:{SRV}", "지금까지 만난 서버", fade(5)))
o.append(f'<div{STAGGER(5, 90)} style="position:absolute;left:96px;top:660px;width:700px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:64px;display:flex;flex-direction:row;align-items:center;gap:20px;border-top:2px solid {LINE}">'
                   + p(f"width:130px;font-size:24px;font-weight:700;color:{GRAY}", e(n)) + p(f"font-size:28px;color:{INK}", e(t)) + '</div>' for n, t in CL) + '</div>')
o.append(f'<div{STAGGER(5, 90)} style="position:absolute;left:1124px;top:660px;width:700px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:64px;display:flex;flex-direction:row;align-items:center;justify-content:flex-end;gap:20px;border-top:2px solid {LINE}">'
                   + p(f"font-size:28px;color:{INK}", e(t)) + p(f"width:110px;text-align:right;font-size:24px;font-weight:700;color:{GRAY}", e(n)) + '</div>' for n, t in SV) + '</div>')
o.append(caption(920, "누가 보내고 누가 받든 오가는 말은 같아요. 그 약속 이름이 HTTP예요", 6, SUB, 28, x=96, w=1728))
W("big", o, "오늘의 큰 그림이에요. 왼쪽 고객이 서버에 부탁을 보내요. 이것을 요청이라고 해요. 서버는 부탁 하나에 답 하나를 돌려줘요. 이것을 응답이라고 해요. 오늘 장에서는 요청은 주황 실선으로 오른쪽으로, 응답은 청록 점선으로 왼쪽으로 그려요. 고객은 지금까지 여러 모양으로 만났어요. Docker와 데이터베이스 3강의 curl, HTML과 CSS 1강과 5강의 브라우저 주소창과 form, React 13강과 Next.js 6강의 fetch예요. 서버도 Docker와 데이터베이스 3강의 nginx, React 13강의 http.server, Next.js 6강의 Next 서버를 만났어요. 서버를 직접 만들 때는 FastAPI 같은 도구를 써요. 고객과 서버가 무엇이든 오가는 말의 모양은 같아요. 그 약속이 HTTP, HyperText Transfer Protocol이에요.")

# the practice server
o = [sec("start")] + head(P1, "3쪽에서 켠 서버를 끄고, 연습 서버를 받아서 켜요")
d_cmd, d_out, _ = cmdout("download", 0)
l_cmd, l_out, _ = cmdout("download", 1)
start_line = SC["start"][0]["out"].split("\n")[0]
rows = [("cmd", "mkdir ~/http-lab"), ("cmd", "cd ~/http-lab"), ("cmd", d_cmd)] + [("dim", l) for l in d_out.split("\n")] + [("cmd", l_cmd), ("out", l_out), ("cmd", "uv run shop_server.py"), ("ok", start_line)]
ts = Term(96, 196, 1728, rows, fit(rows, 1728, 28), "터미널 · http-lab")
o.append(ts.html())
i_d = 2
o.append(ts.under(1, i_d, "-O", REQ))
o.append(tag(ts.xs(1, "cd ~/http-lab") + 80, ts.y(1), "-O: 받은 내용을 주소 끝 이름 그대로 파일로 저장해요", REQ, 1, 26, lead=False))
o.append(ts.mark(2, len(rows) - 3, "shop_server.py", SRV))
o.append(ts.lsp(3, len(rows) - 1))
o.append(lspot_off(4))
o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 40}px;width:1080px;font-size:28px;line-height:1.5;font-weight:700;color:{INK}", "이 터미널은 서버가 쓰고 있어요. 켜 둔 채로 새 터미널을 열어 고객 역할을 해요", fade(4)))
o.append(p(f"position:absolute;left:1240px;top:{ts.top + ts.h + 44}px;font-size:26px;font-weight:700;color:{SUB}", "끌 때는 서버 터미널에서", fade(5)))
o.append(keys(5, 1560, ts.top + ts.h + 30, "Ctrl+C", 28))
o.append(why("오늘은 서버 코드를 짜지 않아요. 미리 만든 서버로 요청과 응답만 봐요.", 6))
W("start", o, "오늘 쓸 연습 서버를 받아서 켜요. 그 전에 3쪽에서 켠 http.server를 그 터미널에서 Ctrl+C로 꺼요. 둘 다 8000번을 써서, 켜 둔 채로는 연습 서버가 Address already in use 오류를 내고 켜지지 않아요. 홈 폴더에 http-lab 폴더를 만들고 들어가서, curl -O로 파일을 받아요. -O는 받은 내용을 주소 끝의 이름 그대로 파일로 저장하는 옵션이에요. ls로 shop_server.py가 생긴 걸 보고, uv run shop_server.py로 켜요. 파이썬 기본 기능만 써서 설치할 패키지는 없어요. 쇼핑몰 연습 서버를 켰어요가 나오면 8000번에서 기다리는 중이에요. 이 터미널은 서버가 쓰고 있으니 그대로 두고, VS Code에서 터미널을 하나 더 열어 고객 역할을 해요. 끌 때는 서버 터미널에서 Ctrl+C를 눌러요. 서버 안의 코드는 읽지 않아도 돼요. 같은 일을 하는 서버를 FastAPI로 직접 만들 수도 있어요. 받는 화면은 같은 파일을 연습용 서버에 올려 실제로 받은 결과예요." + CURLN)

# =====================================================================================================================
# Part 2: reading a request and a response
# =====================================================================================================================
P2 = "2. 요청과 응답 읽기"

o = [sec("first")] + head(P2, "curl로 주소를 부르면, 서버 터미널에 한 줄이 찍혀요")
tc = cterm(96, 196, 1728, "read", 0, 30, "터미널 · 고객")
o.append(tc.html())
o.append(tc.mark(1, 0, "localhost:8000/products", CLI))
log = srv_log("read", 1)
ts = sterm(96, tc.top + tc.h + 60, 1728, log, 26, "서버 터미널", fade(2))
o.append(ts.html())
o.append(arrow(1500, tc.top + tc.h + 6, 1500, ts.top - 6, REQ, 2, 5, 16))
o.append(ts.box(3, 1, '"GET /products HTTP/1.1"', REQ))
o.append(ts.box(3, 1, "200", SRV))
o.append(tag(ts.xs(1, log[1]) + 40, ts.y(1), "받은 요청과 돌려준 번호", lt(SUB), 3, 26))
o.append(caption(ts.top + ts.h + 40, "요청 하나에 응답 하나, 서버 터미널에는 한 줄씩 쌓여요", 4))
W("first", o, "새 터미널에서 curl localhost:8000/products를 쳐요. 상품 네 개가 JSON 배열로 와요. React 13강의 products.json과 같은 상품이에요. 서버 터미널을 보면 한 줄이 새로 찍혀 있어요. 누가 보냈는지, 언제인지, 그리고 따옴표 안에 GET /products HTTP/1.1, 끝에 200이 있어요. GET은 가져가겠다는 요청이고 200은 잘 처리했다는 번호예요. 요청을 하나 보낼 때마다 이런 줄이 하나씩 쌓여요. 앞으로 고객 터미널과 서버 터미널을 나란히 보면서 무엇이 오가는지 확인해요." + CURLN)

# the address
o = [sec("url")] + head(P2, "주소 하나에 어디로, 무엇을, 어떤 조건으로가 다 들어 있어요")
PARTS_URL = [("http://", "프로토콜", "어떤 약속으로", GRAY), ("localhost", "호스트", "어느 컴퓨터에", CLI), (":8000", "포트", "몇 번 문으로", SRV),
             ("/products", "경로", "무엇을", REQ), ("?maxPrice=5000", "쿼리", "어떤 조건으로", HDR)]
x = 140
fs_u = 60
for k, (t_, nm, desc, c) in enumerate(PARTS_URL):
    w_ = tw(t_, fs_u) * 0.976 + 44
    o.append(p(f"position:absolute;left:{x:.0f}px;top:270px;width:{w_:.0f}px;height:100px;box-sizing:border-box;border-bottom:8px solid {c};text-align:center;font-family:{MONO};font-size:{fs_u}px;line-height:90px;font-weight:700;color:{c};white-space:nowrap", e(t_), rise(1 + k) if k else ""))
    o.append(p(f"position:absolute;left:{x + w_ / 2 - 150:.0f}px;top:396px;width:300px;text-align:center;font-size:30px;font-weight:900;color:{c}", e(nm), fade(1 + k) if k else ""))
    o.append(p(f"position:absolute;left:{x + w_ / 2 - 150:.0f}px;top:444px;width:300px;text-align:center;font-size:26px;color:{SUB}", e(desc), fade(1 + k) if k else ""))
    x += w_ + 6
# two paths, two answers
r0 = cmdout("read", 0)
r1 = cmdout("read", 1)
tA = Term(96, 580, 840, [("cmd", r0[0]), ("dim", "(앞 장의 상품 4개 배열)")], 22, "목록")
tB = Term(984, 580, 840, [("cmd", r1[0]), ("out", r1[1])], 22, "하나")
o.append(tA.html().replace('<div style="position:absolute', f'<div{fade(6)} style="position:absolute', 1))
o.append(tB.html().replace('<div style="position:absolute', f'<div{fade(7)} style="position:absolute', 1))
o.append(tA.under(6, 0, "/products", REQ))
o.append(tB.under(7, 0, "/products/2", REQ))
o.append(note(96, 580 + tB.h + 36, 1728, "curl에서는 앞의 http://를 빼고 적어도 돼요. React 13강에서 5173번과 8000번을 다른 출처로 본 것도 이 주소의 포트가 달라서였어요.", None, 26, fade(8)))
o.append(why("경로는 \"무엇을\", 쿼리는 \"어떤 조건으로\"를 나눠 적어서, 같은 경로에 조건만 바꿔 물을 수 있어요.", 9))
W("url", o, "주소를 조각으로 나눠 읽어요. http://는 어떤 약속으로 말할지, localhost는 어느 컴퓨터인지, :8000은 그 컴퓨터의 몇 번 문인지예요. 그 뒤의 /products가 경로이고 무엇을 원하는지를 말해요. 물음표 뒤의 maxPrice=5000은 쿼리라고 하고, 조건을 붙여요. 쿼리는 5파트에서 직접 보내 봐요. 아래는 경로만 다른 두 요청이에요. /products는 상품 목록 전체를, /products/2는 2번 상품 하나를 줘요. curl에서는 http://를 빼고 적어도 알아서 붙여요. React 13강에서 5173번 앱이 8000번 서버를 부르다 CORS로 막힌 것도 이 주소의 포트가 달라서였어요." + CURLN)

# curl -i
o = [sec("dash_i")] + head(P2, "-i를 붙이면 본문 앞의 번호와 헤더까지 보여요")
tc = cterm(96, 196, 1180, "read", 2, 32, "터미널 · 고객")
o.append(tc.html())
o.append(tc.under(1, 0, "-i", REQ))
# right-side brackets for the four parts
def bracket(order, i0, i1, text, color, sub=None):
    y0, y1 = tc.ly(i0) + 6, tc.ly(i1 + 1) - 6
    lab = f'<b style="font-size:30px;font-weight:900;color:{color}">{e(text)}</b>' + (f'<span style="margin-left:16px;font-size:24px;color:{SUB}">{e(sub)}</span>' if sub else "")
    return [f'<div{fade(order)} style="position:absolute;left:1300px;top:{y0:.0f}px;width:14px;height:{y1 - y0:.0f}px;box-sizing:border-box;border:4px solid {color};border-left:none;border-radius:0 8px 8px 0"></div>',
            p(f"position:absolute;left:1336px;top:{(y0 + y1) / 2 - 22:.0f}px;white-space:nowrap", lab, fade(order))]
o += bracket(2, 1, 1, "상태 줄", RESP, "HTTP 버전, 번호, 이유")
o += bracket(3, 2, 5, "헤더", HDR, "본문에 대한 설명")
o += bracket(4, 6, 6, "빈 줄", GRAY, "여기까지가 머리예요")
o += bracket(5, 7, 7, "본문", BODY, "우리가 원하던 내용")
o.append(tc.box(2, 1, "200 OK", RESP))
o.append(caption(tc.top + tc.h + 40, "-i 없이 보던 것은 맨 아래 본문뿐이었어요", 6, SUB, 28, w=1180))
o.append(why("본문만 보면 성공인지 실패인지 모를 때가 있어요. 번호와 헤더를 보면 무슨 일이 있었는지 알아요.", 7))
W("dash_i", o, "curl에 -i를 붙이면 응답 전체를 보여 줘요. 맨 위 HTTP/1.1 200 OK가 상태 줄이에요. HTTP 버전, 상태 번호, 그 번호의 이유가 차례로 있어요. 그 아래 이름: 값 줄들이 헤더예요. 서버 이름, 보낸 시각, 본문의 종류와 길이처럼 본문에 대한 설명이 들어 있어요. 빈 줄 하나가 머리와 몸을 나눠요. 마지막 줄이 본문이고, -i 없이 보던 것은 이 본문뿐이었어요. 실제 터미널에서는 헤더 이름이 굵게 보여요. Date는 이 화면을 찍은 시각이라 수강생 화면과 달라요." + CURLN)

# curl -v
o = [sec("dash_v")] + head(P2, "-v를 붙이면 내가 보낸 요청까지 보여요")
tc = cterm(96, 196, 1180, "read", 3, 23, "터미널 · 고객")
o.append(tc.html())
rws = tc.lines
i_req = next(k for k, r in enumerate(rws) if r[1].startswith("> GET"))
i_res = next(k for k, r in enumerate(rws) if r[1].startswith("< HTTP"))
o.append(tc.under(1, 0, "-v", REQ))
o.append(tc.lsp(2, i_req, 5, REQ))
o.append(tc.box(2, i_req, "GET /products/2 HTTP/1.1", REQ))
o.append(tag(1320, tc.y(i_req + 2), "> 줄: 내가 보낸 요청. 첫 줄과 헤더가 있어요", REQ, 2, 28, lead=False, w=500))
o.append(tc.lsp(3, i_res, 6, RESP))
o.append(tag(1320, tc.y(i_res + 2), "< 줄: 서버가 보낸 응답. -i로 본 것과 같아요", RESP, 3, 28, lead=False, w=500))
o.append(lspot_off(4))
o.append(tag(1320, tc.y(2), "* 줄은 curl이 연결하며 하는 일", GRAY, 4, 26, lead=False, w=500))
W("dash_v", o, "-v는 더 자세히 보여 줘요. 별표로 시작하는 줄은 curl이 서버에 연결하는 과정이에요. 꺾쇠가 오른쪽을 보는 줄이 내가 보낸 요청이에요. 첫 줄 GET /products/2 HTTP/1.1은 메서드, 경로, HTTP 버전이에요. 그 아래 Host, User-Agent, Accept는 curl이 알아서 붙인 요청 헤더예요. 빈 줄 뒤가 서버가 보낸 응답이고, -i로 본 것과 같아요. 요청도 응답처럼 첫 줄, 헤더, 빈 줄, 본문의 모양이에요. GET은 보낼 본문이 없어서 빈 줄에서 끝나요." + CURLN)

# =====================================================================================================================
# Part 3: methods
# =====================================================================================================================
P3 = "3. 메서드로 할 일 말하기"

o = [sec("post")] + head(P3, "POST로 주문을 만들면, 201과 새 주문의 주소가 와요")
tc = cterm(96, 220, 1728, "orders", 1, 26, "터미널 · 고객", tid="postterm")
o.append(tc.html())
o.append(tc.under(1, 0, "-X POST", REQ))
def seg_c(needle):
    x_, y_, w_, h_ = tc.word(0, needle)
    return x_ + w_ / 2
o.append(label(seg_c("-X POST"), tc.top - 24, "-X 메서드", REQ, 1, 26, mono=False))
o.append(tc.under(2, 0, '-H "Content-Type: application/json"', HDR))
o.append(label(seg_c('-H "Content-Type: application/json"'), tc.top - 24, "-H 헤더", HDR, 2, 26, mono=False))
o.append(tc.under(3, 0, "-d '{\"productId\": 1, \"qty\": 2}'", BODY))
o.append(label(seg_c("-d '{\"productId\": 1, \"qty\": 2}'"), tc.top - 24, "-d 본문", BODY, 3, 26, mono=False))
o.append(tc.box(4, 1, "201 Created", RESP))
o.append(tc.box(5, 4, "Location: /orders/1", RESP))
o.append(tag(tc.xs(4, "Location: /orders/1") + 40, tc.y(4), "새 주문이 사는 주소", lt(RESP), 5, 26))
tg = cterm(96, tc.top + tc.h + 30, 1728, "orders", 2, 26, "터미널 · 고객", fade(6))
o.append(tg.html())
o.append(tg.mark(6, 2, '{"id": 1, "productId": 1, "qty": 2, "status": "접수"}', SRV, 0, 0.28))
o.append(why("-X로 할 일, -H로 본문 설명, -d로 본문을 나눠 적어야 서버가 무엇을 하라는지 알아요.", 7))
W("post", o, "이제 주문을 넣어 봐요. -X POST는 새로 만들어 달라는 메서드예요. -H는 헤더를 하나 붙이는 옵션이고, Content-Type: application/json은 본문이 JSON이라는 설명이에요. -d 뒤의 작은따옴표 안이 본문, 1번 상품 2개예요. 서버는 201 Created로 답해요. 200이 아니라 201인 건 새로 만들었다는 뜻이에요. Location 헤더는 새로 생긴 주문의 주소 /orders/1을 알려 줘요. 본문에는 서버가 붙여 준 id와 접수 상태가 있어요. GET /orders로 다시 보면 주문 한 줄이 생겨 있어요. 명령이 길면 Docker와 데이터베이스 7강에서 배운 대로 줄 끝 역슬래시로 나눠 쳐도 돼요." + CURLN)

# the two messages
o = [sec("msg")] + head(P3, "요청과 응답은 같은 네 칸짜리 편지예요")
vo = cmdout("verbose", 0)[1].split("\n")
req = [l[2:] for l in vo if l.startswith("> ") and l[2:].strip()]
res_ = [l[2:] for l in vo if l.startswith("< ") and l[2:].strip()]
body_req = '{"productId": 1, "qty": 2}'
body_res = next(l for l in vo if l.startswith('{"id"'))


def letter(x, title, color, start, heads, body, order, w=780):
    fsz = 25
    out = [p(f"position:absolute;left:{x}px;top:196px;font-size:30px;font-weight:900;color:{color}", e(title), fade(order))]
    y = 252
    rows_ = [(start, color, "시작 줄")] + [(h, HDR, None) for h in heads] + [("", GRAY, "빈 줄")] + [(body, BODY, "본문")]
    html_rows = []
    for k, (t_, c, _) in enumerate(rows_):
        bg = "rgba(90,59,184,0.07)" if c == HDR else ("transparent" if not t_ else ("rgba(162,59,114,0.08)" if c == BODY else "rgba(255,255,255,0)"))
        html_rows.append(f'<div style="height:{fsz * 1.9:.0f}px;display:flex;align-items:center;padding:0 22px;background:{bg};border-bottom:1px dashed {LINE}">'
                         + p(f"font-family:{MONO};font-size:{fsz}px;font-weight:{700 if c != HDR else 400};color:{c if c != HDR else INK};white-space:pre", e(t_) or "&#160;") + '</div>')
    h_ = len(rows_) * round(fsz * 1.9) + 8
    out.append(f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h_}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {color};overflow:hidden;padding-top:4px">' + "".join(html_rows) + '</div>')
    return out, y, h_, len(rows_)


lo, ly_, lh_, n = letter(256, "요청 (curl이 보낸 것)", REQ, req[0], req[1:], body_req, 1, 740)
o += lo
ro, ry_, rh_, rn = letter(1024, "응답 (서버가 보낸 것)", RESP, res_[0], res_[1:], body_res, 2, 800)
o += ro
row_h = round(25 * 1.9)
for k, (txt, c, at) in enumerate([("시작 줄", None, 0), ("헤더", HDR, 1), ("빈 줄", GRAY, None), ("본문", BODY, None)]):
    pass
# labels between the letters
mids = [(ly_ + 4 + row_h / 2, "시작 줄", INK), (ly_ + 4 + row_h * (1 + len(req[1:]) / 2), "헤더", HDR),
        (ly_ + 4 + row_h * (1 + len(req[1:])) + row_h / 2, "빈 줄", GRAY), (ly_ + 4 + row_h * (2 + len(req[1:])) + row_h / 2, "본문", BODY)]
for yy, t_, c in mids:
    o.append(p(f"position:absolute;left:96px;top:{yy - 18:.0f}px;width:140px;text-align:right;font-size:26px;font-weight:900;color:{c}", e(t_), fade(3)))
o.append(caption(max(ly_ + lh_, ry_ + rh_) + 40, "요청의 첫 줄은 메서드와 경로, 응답의 첫 줄은 상태 번호예요", 4))
W("msg", o, "앞 장의 POST를 -v로 보내서 요청과 응답을 나란히 놓았어요. 둘 다 네 칸이에요. 맨 위가 시작 줄이에요. 요청의 시작 줄에는 메서드와 경로가, 응답의 시작 줄에는 상태 번호가 있어요. 그 아래가 헤더이고, 요청에는 curl이 붙인 Host, User-Agent, Accept와 우리가 붙인 Content-Type이, 응답에는 서버가 붙인 Location과 Content-Type이 있어요. Content-Length는 본문이 몇 바이트인지예요. 빈 줄 다음이 본문이에요. curl -v는 요청 본문을 화면에 찍지 않아서, 왼쪽 본문은 -d로 보낸 글자를 옮겨 적었어요. 오늘 배우는 것은 모두 이 네 칸 중 하나예요." + CURLN)

# PATCH
o = [sec("patch")] + head(P3, "PATCH는 보낸 칸만 바꿔요")
tg = cterm(96, 196, 1728, "orders", 3, 30, "터미널 · 고객")
o.append(tg.html())
o.append(tg.mark(1, 1, '"status": "접수"', GRAY))
tp = cterm(96, tg.top + tg.h + 36, 1728, "orders", 4, 28, "터미널 · 고객", fade(2))
o.append(tp.html())
o.append(tp.under(2, 0, "-X PATCH", REQ))
o.append(tp.under(2, 0, "-d '{\"status\": \"완료\"}'", BODY))
o.append(tp.mark(3, len(tp.lines) - 1, '"status": "완료"', SRV))
o.append(tp.mark(4, len(tp.lines) - 1, '"productId": 1, "qty": 2', CLI, 0, 0.25))
o.append(tag(tp.xs(len(tp.lines) - 1, tp.lines[-1][1]) + 40, tp.y(len(tp.lines) - 1), "상품과 잔 수는 그대로", lt(CLI), 4, 26))
W("patch", o, "만든 주문을 고쳐 봐요. 먼저 GET /orders/1로 보면 상태가 접수예요. 음료를 다 만들었으면 상태만 완료로 바꾸면 돼요. 이때 PATCH를 써요. 주소는 주문 하나의 주소 /orders/1이고, 본문에는 바꿀 칸 status 하나만 적어요. 응답의 본문을 보면 status만 완료가 됐고 productId와 qty는 그대로예요. 상태 번호는 200 OK예요." + CURLN)

# PUT
o = [sec("put")] + head(P3, "PUT은 통째로 바꿔서, 빠진 칸이 있으면 막혀요")
t1 = cterm(96, 196, 1728, "orders", 5, 22, "터미널 · 고객")
o.append(t1.html())
o.append(t1.under(1, 0, "-X PUT", REQ))
o.append(t1.under(1, 0, "-d '{\"productId\": 3}'", BODY))
o.append(t1.box(2, len(t1.lines) - 1, '"qty가 빠졌어요"', RED))
o.append(t1.box(2, 1, "400 Bad Request", RED))
t2 = cterm(96, t1.top + t1.h + 30, 1728, "orders", 6, 22, "터미널 · 고객", fade(3))
o.append(t2.html())
o.append(t2.mark(4, len(t2.lines) - 1, '"productId": 3, "qty": 1', SRV))
o.append(t2.box(5, len(t2.lines) - 1, '"status": "접수"', OR))
o.append(tag(t2.xs(len(t2.lines) - 1, t2.lines[-1][1]) + 40, t2.y(len(t2.lines) - 1), "안 보낸 status는 처음 값으로", lt(OR), 5, 26))
W("put", o, "PUT도 고치는 메서드인데, PATCH와 달리 주문 전체를 보낸 것으로 바꿔요. 상품만 3번으로 바꾸려고 productId 하나만 보내면 400 Bad Request와 qty가 빠졌어요가 와요. 주문 하나를 통째로 갈아 끼우려면 필요한 칸이 다 있어야 하니까요. productId와 qty를 다 보내면 200이고 주문이 바뀌어요. 그런데 앞 장에서 완료로 바꾼 status가 다시 접수가 됐어요. 보내지 않은 칸은 처음 값으로 돌아가요. 그래서 한두 칸만 바꿀 때는 PATCH, 전체를 새것으로 바꿀 때는 PUT을 써요. 빠진 칸을 어떻게 처리할지는 서버마다 정하는 일이고, 이 연습 서버는 이렇게 정했어요." + CURLN)

# DELETE
o = [sec("delete")] + head(P3, "DELETE는 204로 답하고, 두 번째는 404예요")
dw = 840
t1 = cterm(96, 196, dw, "orders", 7, 22, "터미널 · 고객")
o.append(t1.html())
o.append(t1.box(1, 1, "204 No Content", RESP))
o.append(note(96, t1.top + t1.h + 14, dw, "204는 \"지웠어요, 돌려줄 본문은 없어요\"예요. 빈 줄 아래가 비어 있어요", RESP, 24, fade(1)))
t2 = cterm(96, t1.top + t1.h + 100, dw, "orders", 8, 22, "터미널 · 고객", fade(2))
o.append(t2.html())
o.append(t2.box(2, 1, "404 Not Found", RED))
t3 = cterm(984, 196, dw, "orders", 9, 22, "터미널 · 고객", fade(3))
o.append(t3.html())
o.append(t3.box(3, 1, "405 Method Not Allowed", RED))
o.append(t3.box(4, 4, "Allow: GET", HDR))
o.append(note(984, t3.top + t3.h + 14, dw, "상품 목록은 지울 수 없어요. 405와 함께 쓸 수 있는 메서드를 Allow 헤더로 알려 줘요", HDR, 24, fade(4)))
W("delete", o, "주문을 지울 때는 DELETE예요. 처음 지우면 204 No Content가 와요. 잘 지웠고 돌려줄 본문은 없다는 뜻이라서, 빈 줄 아래가 비어 있어요. 같은 요청을 한 번 더 보내면 이미 없는 주문이라 404 Not Found예요. 오른쪽은 상품 목록 주소에 DELETE를 보낸 경우예요. 이 서버는 상품을 가져가기만 하게 만들어서 405 Method Not Allowed로 답하고, Allow 헤더에 쓸 수 있는 메서드 GET을 적어 줘요." + CURLN)

# methods table
o = [sec("methods")] + head(P3, "다섯 메서드를 주소 두 개에 나눠 써요")
cols = [("메서드", 230), ("주소", 300), ("하는 일", 380), ("성공하면", 330), ("SQL 1강의 SQL", 488)]
MR = [("GET", "/orders", "목록 보기", "200 OK", "SELECT"),
      ("GET", "/orders/1", "하나 보기", "200 OK", "SELECT … WHERE id = 1"),
      ("POST", "/orders", "새로 만들기", "201 Created", "INSERT"),
      ("PUT", "/orders/1", "통째로 바꾸기", "200 OK", "UPDATE (모든 열)"),
      ("PATCH", "/orders/1", "일부 바꾸기", "200 OK", "UPDATE (적은 열만)"),
      ("DELETE", "/orders/1", "지우기", "204 No Content", "DELETE … WHERE id = 1")]
colors = {}
for r in range(len(MR)):
    colors[(r, 0)] = REQ
    colors[(r, 3)] = RESP
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in MR], 28, 88, attrs=STAGGER(1, 110), colors=colors, mono_cols=(0, 1, 3, 4)))
o.append(caption(860, "주소는 무엇을, 메서드는 어떻게를 맡아요", 2))
W("methods", o, "오늘 쓴 메서드를 표로 모았어요. 주소는 /orders와 /orders/1 두 가지뿐인데, 메서드를 바꿔서 여섯 가지 일을 해요. GET은 보기, POST는 만들기, PUT은 통째로 바꾸기, PATCH는 일부 바꾸기, DELETE는 지우기예요. SQL 1강에서 배운 SQL과 짝을 지어 보면 SELECT, INSERT, UPDATE, DELETE와 같은 일이에요. 성공했을 때 오는 번호도 일마다 달라요. 목록 전체에 POST, 주문 하나에 PUT, PATCH, DELETE를 보내는 짝을 기억해 두면 FastAPI로 서버 코드를 짤 때 그대로 써요.")

# =====================================================================================================================
# Part 4: status codes
# =====================================================================================================================
P4 = "4. 상태 코드 읽기"

o = [sec("codes")] + head(P4, "상태 코드는 앞자리 하나로 다섯 무리를 나눠요")
CG = [("1xx", "잠깐만요", "기다리는 중이라는 알림. 직접 볼 일은 거의 없어요", GRAY, []),
      ("2xx", "됐어요", "부탁을 잘 처리했어요", GR, [("200", "React 13강, 오늘"), ("201", "오늘"), ("204", "오늘")]),
      ("3xx", "다른 데 있어요", "다른 주소나 저장해 둔 것을 쓰라는 안내", PUR, [("304", "React 13강 두 번째 요청")]),
      ("4xx", "고객 실수예요", "보낸 요청에 문제가 있어요", OR, [("400", "오늘"), ("404", "HTML과 CSS 3강, Next.js 3강"), ("405", "오늘"), ("415", "5파트")]),
      ("5xx", "서버 문제예요", "요청은 맞는데 서버가 못 했어요", RED, [("500", "React 14강"), ("501", "1쪽"), ("502", "Docker 3강"), ("504", "Docker 3강")])]
rows_ = []
for k, (g, nm, desc, c, ex) in enumerate(CG):
    chips = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:2px;min-width:110px">'
                    + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(n)) + p(f"font-size:19px;color:{GRAY};white-space:nowrap", e(w_)) + '</div>' for n, w_ in ex)
    rows_.append(f'<div style="height:128px;display:flex;flex-direction:row;align-items:center;gap:30px;border-top:2px solid {LINE}">'
                 + p(f"width:150px;flex:none;font-family:{MONO};font-size:50px;font-weight:900;color:{c}", e(g))
                 + f'<div style="width:560px;flex:none;display:flex;flex-direction:column;gap:4px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(nm)) + p(f"font-size:23px;color:{SUB};word-break:keep-all", e(desc)) + '</div>'
                 + f'<div style="display:flex;flex-direction:row;gap:18px">{chips}</div></div>')
o.append(f'<div{STAGGER(1, 120)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(caption(870, "번호 밑은 그 번호를 처음 만난 강의예요", 2, SUB, 26))
W("codes", o, "응답의 첫 줄에 오는 세 자리 번호가 상태 코드예요. 앞자리 하나만 봐도 무슨 일인지 알 수 있어요. 2로 시작하면 잘 됐다는 뜻이에요. 오늘 본 200, 201, 204가 여기예요. 3으로 시작하면 다른 곳을 보라는 안내예요. React 13강에서 StrictMode가 두 번째로 보낸 요청에 온 304가 저장해 둔 걸 그대로 쓰라는 뜻이었어요. 4로 시작하면 고객이 보낸 요청에 문제가 있어요. HTML과 CSS 3강과 Next.js 3강에서 본 404가 대표예요. 5로 시작하면 요청은 맞는데 서버가 처리하지 못했어요. React 14강의 500, 첫 장의 501, Docker와 데이터베이스 3강에서 nginx가 낸 502와 504가 여기예요. 1로 시작하는 번호는 직접 볼 일이 거의 없어요.")

# who fixes it
o = [sec("who")] + head(P4, "4xx는 보낸 쪽이, 5xx는 서버 쪽이 고쳐요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:34px;font-weight:900;color:{OR}", "4xx · 요청을 고쳐요"))
o.append(p(f"position:absolute;left:1124px;top:196px;font-size:34px;font-weight:900;color:{RED}", "5xx · 서버를 고쳐요", fade(3)))
W4 = [("400", "qty가 빠졌어요", "본문을 채워요"), ("404", "1번 주문은 없어요", "주소의 번호를 봐요"), ("405", "Allow: GET", "메서드를 바꿔요"), ("415", "Content-Type이 …", "-H를 붙여요")]
rows4 = "".join(f'<div{DIM("w4")} style="height:118px;display:flex;flex-direction:row;align-items:center;gap:24px;border-top:2px solid {LINE}">'
                + p(f"width:100px;flex:none;font-family:{MONO};font-size:40px;font-weight:900;color:{OR}", n)
                + f'<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(m)) + p(f"font-size:28px;font-weight:700;color:{INK}", e(f_)) + '</div></div>' for n, m, f_ in W4)
o.append(f'<div{STAGGER(1, 120)} style="position:absolute;left:96px;top:260px;width:860px;display:flex;flex-direction:column">' + rows4 + '</div>')
W5 = [("500", "React 14강에서 코드가 throw한 오류", "서버 코드를 고쳐요"), ("501", "http.server는 POST를 몰라요", "기능을 만들어요"), ("502", "nginx 뒤의 앱이 못 받았어요", "뒤쪽 서버를 봐요")]
rows5 = "".join(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;gap:24px;border-top:2px solid {LINE}">'
                + p(f"width:100px;flex:none;font-family:{MONO};font-size:40px;font-weight:900;color:{RED}", n)
                + f'<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:24px;color:{SUB};white-space:nowrap", e(m)) + p(f"font-size:28px;font-weight:700;color:{INK}", e(f_)) + '</div></div>' for n, m, f_ in W5)
o.append(f'<div{STAGGER(3, 120)} style="position:absolute;left:1124px;top:260px;width:700px;display:flex;flex-direction:column">' + rows5 + '</div>')
o.append(f'<div{fade(3)} style="position:absolute;left:1040px;top:200px;width:2px;height:720px;background:{LINE}"></div>')
o.append(caption(880, "번호부터 보고, 내 요청을 고칠지 서버를 볼지 정해요", 4))
W("who", o, "4로 시작하는 번호는 보낸 요청을 고치면 풀려요. 오늘 이 서버가 낸 400, 404, 405, 415를 모았어요. 본문을 채우고, 주소의 번호를 보고, 메서드를 바꾸고, Content-Type 헤더를 붙이면 돼요. 415는 5파트에서 직접 만나요. 5로 시작하는 번호는 서버 쪽에서 풀어야 해요. 500은 서버 코드를 고치기 전에는 다시 보내도 같을 때가 많아요. 503처럼 서버가 잠깐 바쁘거나 점검 중일 때 오는 번호는 조금 뒤에 다시 보내면 풀릴 수 있어요. 서버를 직접 만들 때는 우리 서버가 고객에게 알맞은 번호를 돌려주는 것도 우리 일이 돼요.")
