# Slides of the deck "첫 FastAPI 서버", cover to part 4. Run through gen.py, which defines the helpers.
import math

POST1 = "curl -i -X POST localhost:8000/orders -H \"Content-Type: application/json\" -d '{\"productId\": 1, \"qty\": 2}'"
TITLE_ROOM = 1728


def title_w(t):
    t = re.sub(r"<[^>]+>", "", t)
    return sum(52 * (1.0 if '가' <= ch <= '힣' else 0.56) for ch in html.unescape(t))


def H(part, title):
    """Eyebrow and title; a title that would wrap onto the content stops the build."""
    if title_w(title) > TITLE_ROOM:
        raise SystemExit("title too long: " + title)
    return head(part, title)


def poly(pts, color, order=None, width=5, head_=18, dash=False, wipe=False):
    """A line through pts with an arrow head at the last point."""
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head_ * math.cos(ang - 0.45), y2 - head_ * math.sin(ang - 0.45)
    hx2, hy2 = x2 - head_ * math.cos(ang + 0.45), y2 - head_ * math.sin(ang + 0.45)
    at = (WIPE(order) if wipe else fade(order)) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path{da} d="{d}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def tterm(x, y, w, rows, fs, title, attrs="", tid=None, where=""):
    """A terminal whose lines are checked against its width."""
    t = Term(x, y, w, rows, fs, title, attrs, tid)
    check_fit(t, where or title)
    return t


def body_rows(text, cols=100):
    return [("out", w_) for l in text.rstrip("\n").split("\n") for w_ in wrap(l, cols)]


def srv_lines(text):
    """Server terminal rows of a fastapi dev chunk (blank lines dropped; the notes say so)."""
    return log_rows(text)


def step_of(lst, cmd):
    return next(s for s in lst if s["cmd"] == cmd)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 3강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">첫 FastAPI<br>서버</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">함수 하나가<br>주소 하나의 답을 만들어요</p>']
cov.append(p(f"position:absolute;left:1120px;top:170px;width:660px;height:96px;box-sizing:border-box;border-radius:16px;border:4px solid #E79A2C;background:#252C3A;text-align:center;line-height:88px;font-family:{MONO};font-size:34px;font-weight:700;color:#F2B66D", "GET /products", rise(2)))
cov.append(f'<div{rise(3)} style="position:absolute;left:1120px;top:380px;width:660px;height:230px;box-sizing:border-box;border-radius:16px;border:4px solid #5BC48A;background:#1F1F1F;padding:30px 36px;display:flex;flex-direction:column;justify-content:center;gap:10px">'
           + "".join(p(f"font-family:{MONO};font-size:30px;white-space:pre", py_line(l)) for l in ['@app.get("/products")', "def read_products():", "    return products"]) + '</div>')
cov.append(p(f"position:absolute;left:1120px;top:724px;width:660px;height:96px;box-sizing:border-box;border-radius:16px;border:4px dashed #4FC1C8;background:#252C3A;text-align:center;line-height:88px;font-family:{MONO};font-size:28px;font-weight:700;color:#5FD3D9", '[{"id":1,"name":"스프링노트",…}]', rise(4)))
cov.append(arrow(1450, 272, 1450, 372, "#E79A2C", 3, 5, 18))
cov.append(arrow(1450, 616, 1450, 716, "#4FC1C8", 4, 5, 18, dash=True))
W("cover", cov, "오늘은 2강에서 고객 쪽으로 보낸 요청을 받는 서버를 직접 만들어요. 주소와 메서드를 함수 바로 위에 적어 두면, 그 요청이 올 때 FastAPI가 그 함수를 불러요. 함수가 돌려준 파이썬 리스트는 JSON이 되어 고객에게 가요. 오른쪽 세 칸이 오늘 배울 전부예요. 요청 GET /products, 그 요청에 답할 함수, 그리고 JSON 응답이에요. 프로젝트는 ~/shop-api 하나이고, 이번 과목 13강까지 이 폴더를 계속 키워요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why an API server
# =====================================================================================================================
P1 = "1. 왜 API 서버인가요"

o = [sec("why")] + H(P1, "React 13강의 파이썬 서버에 주문을 보내면 501로 막혀요")
WHY = SC["why"]
g, pst = WHY["steps"]
prow = kinds(clean(pst["out"]))
N_HTML = len(clean(pst["out"]).split("\n\n", 1)[1].strip("\n").split("\n"))
rows = ([("cmd", "cd ~/cafe-server"), ("cmd", g["cmd"])] + kinds(clean(g["out"]).rstrip("\n")) + [("cmd", pst["cmd"])] + prow[:1]
        + [r for r in prow if r[1].startswith("Content-Type")] + [("dim", f"(아래 HTML {N_HTML}줄은 줄였어요)")])
tc = tterm(96, 196, 1728, rows, 22, "터미널 · 고객", tid="whyterm")
o.append(tc.html())
o.append(tc.mark(1, 3, "스프링노트", GR, 0, 0.3))
o.append(tag(tc.x + 1100, tc.y(4), "상품 가져가기(GET)는 돼요", lt(GR), 1, 26))
i_p = next(k for k, r in enumerate(rows) if r[1] == pst["cmd"])
o.append(tc.under(2, i_p, "-X POST", REQ))
o.append(tc.under(2, i_p, "-d '{\"productId\": 1, \"qty\": 2}'", BODY))
o.append(tc.box(3, i_p + 1, "501 Unsupported method ('POST')", RED))
o.append(shake(3, "whyterm"))
sl = [l for l in clean(WHY["start"] + g["server"] + pst["server"]).split("\n") if l.strip()]
ts = Term(96, tc.top + tc.h + 24, 1728, [("out", sl[0])] + [("err" if "501" in l else "log", l) for l in sl[1:]], 22, "서버 터미널 · uv run python -m http.server 8000", fade(4))
check_fit(ts, "why server")
o.append(ts.html())
o.append(caption(ts.top + ts.h + 22, "이 서버는 폴더의 파일을 내주기만 해요. 주문을 받으려면 답을 만드는 서버가 있어야 해요", 5, size=28))
W("why", o, "React 13강에서 products.json을 내주던 파이썬 서버를 다시 켰어요. 상품을 가져가는 GET은 잘 돼요. 이번에는 2강에서 연습 서버에 보낸 주문을 똑같이 보내 봐요. 서버는 501 Unsupported method, 그 일은 할 줄 모른다고 답해요. 서버 터미널에도 code 501 줄이 찍혀요. http.server는 폴더에 있는 파일을 찾아 그대로 내주는 서버라서, 주문처럼 받은 내용을 보고 답을 만들어야 하는 일은 못 해요. 아래 HTML " + str(N_HTML) + "줄은 501을 설명하는 기본 페이지라서 줄였어요. 봤으면 이 서버는 Ctrl+C로 꺼요. 켜 둔 채로 오늘 서버를 켜면 엉뚱한 서버가 답할 수 있어요." + CURLN.replace(f"{VER}을 uv 0.14.0과 Python 3.15.3으로 켜고", "React 13강의 http.server를 uv 0.14.0과 Python 3.15.3으로 켜고"))

# the practice server works, but nobody read it
o = [sec("why2")] + H(P1, "2강 연습 서버는 주문을 받지만, 그 191줄은 읽은 적이 없어요")
pr = SC["practice"]
p201 = step_of(pr["steps"], POST1)
k201 = kinds(scene_out(p201))
rows = [("cmd", "cd ~/http-lab"), ("cmd", POST1), k201[0], k201[-1], ("cmd", SC["wc_practice"]["cmd"]), ("out", scene_out(SC["wc_practice"]))]
tp = tterm(96, 196, 1728, rows, 24, "터미널 · 고객 (연습 서버를 켜 둔 채로)")
o.append(tp.html())
o.append(tp.box(1, 2, "201 Created", RESP))
o.append(tp.mark(2, 5, scene_out(SC["wc_practice"]), RED, 0, 0.3))
o.append(tag(tp.xs(5, rows[5][1]) + 40, tp.y(5), "wc -l: 파일의 줄 수를 세요", lt(SUB), 2, 26))
by = tp.top + tp.h + 70
n_p = int(scene_out(SC["wc_practice"]).split()[0])
n_m = int(scene_out(SC["wc_main"]).split()[0])
SCALE = 6.6
o.append(p(f"position:absolute;left:96px;top:{by}px;font-size:28px;font-weight:700;color:{GRAY}", "2강 연습 서버 · shop_server.py (표준 라이브러리, 읽지 않았어요)", fade(3)))
o.append(f'<div{WIPE(3)} style="position:absolute;left:96px;top:{by + 50}px;width:{n_p * SCALE:.0f}px;height:60px;border-radius:10px;background:#C9CDD5"></div>')
o.append(p(f"position:absolute;left:{96 + n_p * SCALE + 24:.0f}px;top:{by + 48}px;font-size:48px;font-weight:900;color:{GRAY}", f"{n_p}줄", COUNT(3)))
o.append(p(f"position:absolute;left:96px;top:{by + 150}px;font-size:28px;font-weight:700;color:{SRV}", "오늘 만들 main.py · FastAPI (한 줄씩 다 읽어요)", fade(4)))
o.append(f'<div{WIPE(4)} style="position:absolute;left:96px;top:{by + 200}px;width:{n_m * SCALE:.0f}px;height:60px;border-radius:10px;background:{SRV}"></div>')
o.append(p(f"position:absolute;left:{96 + n_m * SCALE + 24:.0f}px;top:{by + 198}px;font-size:48px;font-weight:900;color:{SRV}", f"{n_m}줄", COUNT(4)))
tw_ = Term(1224, by + 140, 600, [("cmd", SC["wc_main"]["cmd"]), ("out", scene_out(SC["wc_main"]))], 24, "터미널 · shop-api (오늘 끝)", fade(4))
check_fit(tw_, "wc main")
o.append(tw_.html())
o.append(caption(by + 330, "같은 상품과 같은 약속을, 읽을 수 있는 20줄로 직접 만들어요", 5))
W("why2", o, "2강의 연습 서버는 주문을 받아요. 같은 POST에 201 Created가 왔어요. 그런데 이 서버는 받아서 켜기만 했지, 안을 읽지는 않았어요. wc -l은 파일의 줄 수를 세는 명령이에요. shop_server.py는 191줄이에요. 주소를 나누고, 본문을 읽고, 헤더를 붙이는 일을 파이썬 표준 라이브러리로 하나하나 짜서 길어요. 오늘 만들 main.py는 20줄이에요. 주소를 나누고 JSON으로 바꾸는 일은 FastAPI가 맡고, 우리는 어떤 주소에 무엇을 돌려줄지만 적어요. 아래 오른쪽 터미널은 오늘 수업이 끝났을 때의 main.py를 센 결과예요. 연습 서버도 확인했으면 Ctrl+C로 꺼요." + CURLN)

# big picture
o = [sec("big")] + H(P1, "uvicorn이 요청을 받고, FastAPI가 고른 함수가 답을 만들어요")
yb = 300
o.append(nbox(96, yb, 300, 200, "고객", CLI, "curl · 브라우저", None, fs=40))
o.append(p(f"position:absolute;left:96px;top:{yb + 214}px;width:300px;text-align:center;font-size:22px;color:{GRAY}", "9강부터 React, Next.js도"))
o.append(nbox(520, yb, 330, 200, "uvicorn", SRV, "8000번에서 요청 받기", 2, fs=40))
fx, fw = 974, 470
o.append(f'<div{rise(3)} style="position:absolute;left:{fx}px;top:{yb - 20}px;width:{fw}px;height:240px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {SRV};padding:22px 26px;display:flex;flex-direction:column;gap:12px">'
         + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{SRV}", "FastAPI app")
         + p(f"font-size:22px;color:{SUB}", "경로와 메서드로 함수 고르기")
         + p(f"font-family:{MONO};font-size:25px;color:{GRAY};white-space:pre", "GET /      → home()")
         + p(f"font-family:{MONO};font-size:25px;font-weight:700;color:{INK};white-space:pre;background:rgba(178,106,0,.14);border-radius:6px", "GET /products → read_products()") + '</div>')
o.append(nbox(1564, yb, 260, 200, "read_products()", FN, "return products", 4, fs=30))
o.append(poly([(400, yb + 70), (514, yb + 70)], REQ, 1, 5, 16))
o.append(poly([(854, yb + 70), (968, yb + 70)], REQ, 2, 5, 16))
o.append(poly([(1448, yb + 70), (1558, yb + 70)], FN, 4, 5, 16))
o.append(svgpath("big-go", f"M150,{yb - 60} L1180,{yb - 60}"))
o.append(dot(1180, yb - 60, "GET /products", REQ, PATH(1, "big-go", 1800), 26))
resp = [(1694, yb + 206), (1694, yb + 330), (246, yb + 330), (246, yb + 252)]
o.append(poly(resp, RESP, 5, 5, 18, dash=True, wipe=True))
o.append(svgpath("big-back", f"M1600,{yb + 330} L560,{yb + 330}"))
o.append(dot(560, yb + 330, "200 · JSON", RESP, PATH(5, "big-back", 1600), 26))
o.append(label(1020, yb + 384, "return한 리스트 → JSON 글자", RESP, 5, 24, mono=False))
o.append(caption(820, "API 서버는 정해 둔 주소에, 약속한 모양으로 답하는 서버예요", 5))
o.append(note(96, 890, 1728, "uvicorn과 FastAPI는 uv add 한 번에 같이 들어와요(2파트). 우리가 쓰는 코드는 오른쪽 함수 칸이에요.", None, 26, fade(5)))
W("big", o, "오늘 만들 서버의 큰 그림이에요. 고객이 GET /products를 보내면 먼저 uvicorn이 받아요. uvicorn은 8000번에서 기다리다 요청을 받아 주는 프로그램이에요. 받은 요청은 FastAPI 앱에 넘어가요. FastAPI는 경로와 메서드를 보고 어느 함수가 답할지 골라요. GET /products면 read_products 함수예요. 함수는 상품 리스트를 return하고, FastAPI가 그 리스트를 JSON 글자로 바꿔 응답에 담아요. 응답은 2강처럼 청록 점선으로 고객에게 돌아가요. 우리가 직접 쓰는 코드는 맨 오른쪽 함수뿐이에요. 2강에서 API를 서버가 정해 둔 주소와 약속이라고 했어요. API 서버는 그 약속대로 답하는 서버예요.")

# the API sheet for this subject
o = [sec("api")] + H(P1, "API 표를 먼저 정하고, 이번 과목에서 한 줄씩 채워요")
cols = [("메서드", 270), ("주소", 470), ("답", 620), ("언제", 368)]
AR = [("GET", "/", '{"message": …}', "3강 · 오늘"),
      ("GET", "/products", "상품 네 개", "3강 · 오늘"),
      ("GET", "/products/{product_id}", "상품 하나", "4강"),
      ("GET", "/products?maxPrice=5000", "가격으로 거른 상품", "4강"),
      ("POST", "/orders", "주문 받기", "5강"),
      ("", "(오류일 때)", "404, 201 같은 알맞은 번호", "6강"),
      ("POST PUT DELETE", "/products, /products/{product_id}", "상품 더하고 고치고 지우기", "7강"),
      ("", "(그대로)", "PostgreSQL에 저장", "8강"),
      ("", "(그대로)", "React, Next.js 화면에서 부르기", "9강")]
colors = {(0, 0): REQ, (1, 0): REQ, (0, 3): SRV, (1, 3): SRV, (0, 1): INK, (1, 1): INK}
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in AR], 26, 66, attrs=STAGGER(1, 70), colors=colors, mono_cols=(0, 1), dim_rows=range(2, 9)))
o.append(caption(870, "오늘은 위 두 줄이에요. 2강 연습 서버의 표를 이번에는 우리 손으로 만들어요", 2))
W("api", o, "API는 2강에서 본 것처럼 서버가 정해 둔 주소와 약속이에요. 이번 과목 3강부터 9강까지 만들 API를 표 하나에 적었어요. 오늘은 위 두 줄, 인사말을 주는 GET /와 상품 네 개를 주는 GET /products만 만들어요. 4강에서는 상품 하나와 가격으로 거르기, 5강에서는 주문 받기를 더해요. 6강은 상황에 맞는 상태 코드, 7강은 상품 고치기, 8강은 PostgreSQL 저장, 9강은 React와 Next.js 화면에서 부르기예요. 회색 줄은 아직 없는 기능이에요. 오늘 서버에 보내면 어떻게 되는지는 5파트에서 봐요.")

# =====================================================================================================================
# Part 2: the project
# =====================================================================================================================
P2 = "2. 프로젝트 만들기"

o = [sec("init")] + H(P2, "1강처럼 uv init --no-package로 shop-api를 만들어요")
m0 = scene_out(SC["cat_main0"]).split("\n")
rows = [("cmd", "cd ~"), ("cmd", SC["init"]["cmd"]), ("out", scene_out(SC["init"])), ("cmd", "cd shop-api"), ("cmd", "ls"),
        ("out", scene_out(SC["ls"])), ("cmd", "cat main.py")] + [("out", l) for l in m0]
ti = tterm(96, 196, 1728, rows, 30, "터미널 · 홈 폴더")
o.append(ti.html())
o.append(ti.under(1, 1, "--no-package", REQ))
o.append(tag(ti.xs(1, rows[1][1]) + 40, ti.y(1), "src/ 폴더 없이 main.py 하나로 시작해요", lt(REQ), 1, 26))
o.append(ti.mark(2, 5, "main.py", SRV))
o.append(ti.mark(2, 5, "pyproject.toml", SRV))
o.append(tint(3, ti.x + 16, ti.ly(7), ti.w - 32, len(m0) * ti.fs * ti.lh, "#FFFFFF", 0.06, dark=True))
o.append(tag(ti.x + 760, ti.y(9), "uv가 넣어 둔 연습 코드예요. 지우고 FastAPI 코드를 써요", lt(SUB), 3, 26, w=900))
o.append(caption(ti.top + ti.h + 36, "shop-api는 이번 과목 13강까지 계속 키우는 프로젝트예요", 4))
W("init", o, "FastAPI 1강에서 shop-orders를 만든 것과 같은 방법으로 시작해요. 홈 폴더에서 uv init --no-package shop-api를 치면 shop-api 폴더가 생겨요. uv 0.12부터는 그냥 uv init이 src 폴더가 있는 패키지 모양을 만들어서, main.py 하나로 시작하려고 --no-package를 붙여요. 폴더로 들어가 ls를 치면 README.md, main.py, pyproject.toml이 보여요. .python-version과 .gitignore, .git은 이름이 점으로 시작해서 ls에 안 보여요. main.py에는 uv가 넣어 둔 연습 코드가 있는데, 오늘은 이 내용을 지우고 FastAPI 코드를 써요. 이 폴더를 이번 과목 13강까지 계속 키워요." + UVN)

# zsh and the brackets
o = [sec("zsh")] + H(P2, "대괄호가 든 이름은 큰따옴표로 감싸서 설치해요")
zc = SC["zsh"][0]
zout = [l for l in clean(zc["out"]).split("\n") if l.startswith("zsh:")]
tz = tterm(96, 196, 1728, [("cmd", zc["cmd"]), ("err", zout[0])], 30, "터미널 · Mac(zsh) · 따옴표 없이", tid="zterm")
o.append(tz.html())
o.append(tz.box(1, 1, "no matches found", RED))

o.append(tag(tz.xs(1, zout[0]) + 40, tz.y(1), "zsh가 [ ]를 파일 이름 패턴으로 읽어요", lt(RED), 1, 26))
# the name, piece by piece
nx, ny, nfs = 96, tz.top + tz.h + 60, 64
a_, b_ = "fastapi", "[standard]"
wa, wb = tw(a_, nfs), tw(b_, nfs)
o.append(p(f"position:absolute;left:{nx}px;top:{ny}px;font-family:{MONO};font-size:{nfs}px;font-weight:700;color:{SRV};white-space:pre;border-bottom:8px solid {SRV}", a_, rise(2)))
o.append(p(f"position:absolute;left:{nx + wa:.0f}px;top:{ny}px;font-family:{MONO};font-size:{nfs}px;font-weight:700;color:{HDR};white-space:pre;border-bottom:8px solid {HDR}", b_, rise(2)))
o.append(p(f"position:absolute;left:{nx}px;top:{ny + 110}px;width:{wa:.0f}px;text-align:center;font-size:26px;font-weight:700;color:{SRV}", "패키지 이름", fade(2)))
o.append(p(f"position:absolute;left:{nx + wa + 20:.0f}px;top:{ny + 110}px;font-size:26px;font-weight:700;color:{HDR};white-space:nowrap", "같이 설치할 묶음 이름 (서버 uvicorn, fastapi dev 명령 …)", fade(2)))
tq = tterm(96, ny + 190, 1728, [("cmd", SC["add"]["cmd"])] + [("out", l) for l in scene_out(SC["add"]).split("\n")[:2]], 30, "터미널 · Mac(zsh) · 큰따옴표로 감싸서", fade(3))
o.append(tq.html())
o.append(tq.under(3, 0, '"fastapi[standard]"', GR))
o.append(tag(tq.xs(0, SC["add"]["cmd"]) + 40, tq.y(0), "글자 그대로 uv에 가요", lt(GR), 3, 26))
o.append(why("[ ]는 셸이 파일 이름 패턴으로 읽어요. 큰따옴표로 감싸야 글자 그대로 uv에 넘어가요.", 4))
W("zsh", o, "FastAPI는 fastapi[standard]라는 이름으로 설치해요. 대괄호 안의 standard는 같이 설치할 묶음 이름이에요. 이 묶음에 서버 프로그램 uvicorn과 fastapi dev 명령이 들어 있어요. 그런데 Mac 기본 셸인 zsh에서 따옴표 없이 치면 no matches found가 나고, uv는 실행되지도 않아요. zsh는 대괄호를 파일 이름 패턴으로 읽어서, 그런 이름의 파일을 찾다가 못 찾은 거예요. 2강에서 쿼리의 물음표를 큰따옴표로 감싼 것과 같은 이유예요. 큰따옴표로 감싸면 글자 그대로 uv에 넘어가요. Windows Git Bash는 맞는 파일이 없으면 대괄호를 그대로 넘겨서 따옴표 없이도 되지만, 같은 습관으로 감싸 둬요. bash가 그대로 넘기는 것은 echo fastapi[standard]로 실제로 확인했어요. zsh 화면은 zsh 5.9로 실제로 실행한 결과예요." + UVN)

# what uv add brought
o = [sec("add")] + H(P2, "uv add 한 번에 FastAPI와 서버 프로그램이 같이 들어와요")
al = scene_out(SC["add"]).split("\n")
plus = [l for l in al if l.startswith(" + ")]
KEEP = [("fastapi==", "주소와 함수를 잇는 틀", SRV), ("fastapi-cli==", "fastapi dev 명령", SRV), ("pydantic==", "5강에서 받은 값 검사", GRAY),
        ("starlette==", "FastAPI의 밑바탕", GRAY), ("uvicorn==", "8000번에서 요청을 받는 서버", SRV), ("watchfiles==", "저장하면 다시 켜기", GRAY)]
kept = [next(l for l in plus if l.startswith(" + " + k)) for k, _, _ in KEEP]
rows = [("cmd", SC["add"]["cmd"])] + [("out", l) for l in al[:4]] + [("out", l) for l in kept] + [("dim", f"(+ 줄 {len(plus)}개 중 {len(kept)}개만 남겼어요)")]
ta = tterm(96, 196, 1728, rows, 30, "터미널 · shop-api")
o.append(ta.html())
o.append(ta.mark(1, 4, al[3].split(" in ")[0], SRV, 0, 0.3))
for k, (pkg, what, c) in enumerate(KEEP):
    i = 5 + k
    o.append(tag(ta.x + 720, ta.y(i), what, lt(c), 2, 26))
o.append(caption(ta.top + ta.h + 30, f"FastAPI 하나를 넣으면, FastAPI가 쓰는 패키지까지 {len(plus)}개가 같이 들어와요", 3))
W("add", o, f"큰따옴표로 감싼 이름으로 설치해요. uv가 Python 3.15.3으로 .venv 가상환경을 만들고, 필요한 패키지를 찾아 {len(plus)}개를 설치해요. 목록은 길어서 오늘 볼 여섯 줄만 남겼어요. fastapi는 주소와 함수를 잇는 틀이에요. fastapi-cli는 곧 쓸 fastapi dev 명령이에요. uvicorn은 8000번에서 요청을 받는 서버 프로그램이에요. pydantic은 5강에서 고객이 보낸 값을 검사할 때 써요. starlette은 FastAPI가 밑바탕으로 쓰는 패키지이고, watchfiles는 파일을 저장하면 서버를 다시 켜 주는 일을 해요. fastapi-cli, uvicorn, watchfiles는 standard 묶음 덕분에 들어왔고, pydantic과 starlette은 묶음 없이 fastapi만 설치해도 같이 들어와요. 쓴 버전은 FastAPI 0.168.3, fastapi-cli 0.0.34, Uvicorn 0.58.0, Starlette 1.11.2, Pydantic 2.14.4예요. 이 화면은 받아 둔 캐시가 있어서 1초 안에 끝났어요. 처음 설치할 때는 내려받는 시간이 더 걸려요." + UVN)

# pyproject.toml and uv.lock
o = [sec("pyproject")] + H(P2, "pyproject.toml에 한 줄이 생기고, uv.lock에 버전이 적혀요")
tl = scene_out(SC["cat_toml"]).split("\n")
rows = [("cmd", "cat pyproject.toml")] + [("out", l) for l in tl] + [("cmd", "ls"), ("out", scene_out(SC["ls2"])), ("cmd", "cat .python-version"), ("out", scene_out(SC["cat_pyver"]))]
tt = tterm(96, 196, 1728, rows, 26, "터미널 · shop-api")
o.append(tt.html())
i_dep = next(k for k, r in enumerate(rows) if "fastapi[standard]" in r[1])
o.append(tt.mark(1, i_dep, '"fastapi[standard]>=0.168.3"', SRV))
o.append(tag(tt.xs(i_dep, rows[i_dep][1]) + 40, tt.y(i_dep), "uv add가 적은 줄. 0.168.3 이상", lt(SRV), 1, 26))
i_ls = len(rows) - 3
o.append(tt.mark(2, i_ls, "uv.lock", HDR))
o.append(tag(tt.xs(i_ls, rows[i_ls][1]) + 40, tt.y(i_ls), "설치한 패키지 59개의 정확한 버전", lt(HDR), 2, 26))
o.append(tt.mark(3, len(rows) - 1, "3.15", CLI))
o.append(tag(tt.xs(len(rows) - 1, "3.15") + 40, tt.y(len(rows) - 1), "이 프로젝트의 파이썬 버전", lt(CLI), 3, 26))
o.append(why("세 파일을 Git에 올리면 다른 컴퓨터에서도 uv sync 한 번으로 같은 버전을 받아요.", 4))
W("pyproject", o, "uv add는 설치만 하지 않고 기록도 남겨요. pyproject.toml의 dependencies에 fastapi[standard]>=0.168.3 줄이 생겼어요. 0.168.3 이상을 쓴다는 뜻이에요. 폴더에는 uv.lock이 새로 생겼어요. 같이 들어온 59개 패키지의 정확한 버전이 적혀 있어요. .python-version에는 3.15가 있어요. 이 세 파일은 Git에 올리고, 가상환경 .venv는 올리지 않아요. 다른 컴퓨터나 팀원은 터미널과 Git 10강의 uv sync 한 번으로 같은 버전을 받아요." + UVN)

# =====================================================================================================================
# Part 3: the smallest server
# =====================================================================================================================
P3 = "3. 가장 작은 서버"

o = [sec("code_app")] + H(P3, "FastAPI를 불러와 app 하나를 만들면, 그게 서버예요")
ed = py_ed(96, 196, 1100, HOME_ONLY, fs=38)
o.append(ed.html())
o.append(ed.lsp(1, 0))
o.append(tag(1240, ed.cy(0) - 18, "FastAPI를 가져와요", INK, 1, 28, w=584))
o.append(note(1240, ed.cy(0) + 12, 584, "파이썬 프로그래밍 17강의 from import", GRAY, 24, fade(1)))
o.append(ed.lsp(2, 2))
o.append(tag(1240, ed.cy(2) - 18, "앱 하나를 만들어 app에 담아요", SRV, 2, 28, w=584))
o.append(note(1240, ed.cy(2) + 12, 584, "파이썬 프로그래밍 13강의 붕어빵 찍기와 같은 모양", GRAY, 24, fade(2)))
o.append(lspot_off(3))
o.append(ed.tint(3, 5, 3, FN, 0.22))
o.append(tag(1240, ed.cy(6), "주소와 함수는 이 app에 달아요 (다음 장)", FN, 3, 28, w=584))
o.append(caption(ed.top + ed.h + 40, "uv가 넣어 둔 main.py를 지우고 이 8줄로 바꿔요", 4))
o.append(why("app 하나에 주소를 모두 달아 두면, 서버 하나가 여러 주소에 답해요.", 5))
W("code_app", o, "main.py를 열어 uv가 넣어 둔 내용을 지우고 이 8줄을 써요. 첫 줄은 설치한 fastapi 패키지에서 FastAPI를 가져와요. 파이썬 프로그래밍 17강의 from 모듈 import 이름과 같은 모양이에요. 셋째 줄 app = FastAPI()는 앱 하나를 만들어 app이라는 이름에 담아요. 파이썬 프로그래밍 13강에서 붕어빵 틀로 붕어빵을 찍은 것처럼, FastAPI라는 틀로 앱 하나를 찍었어요. 이 app이 서버 전체예요. 아래 세 줄은 이 app에 주소 하나와 함수 하나를 다는 코드이고, 다음 장에서 읽어요. 이름 app은 다른 이름이어도 되지만, fastapi dev가 먼저 찾는 이름이라 app으로 써요.")

# the decorator
o = [sec("code_home")] + H(P3, '@app.get("/")는 GET /가 오면 아래 함수를 부르라는 표시예요')
ed = py_ed(96, 196, 1100, HOME_ONLY, fs=38)
o.append(ed.html())
i_d = 5
o.append(ed.under(1, i_d, ".get", REQ))
o.append(ed.under(1, i_d, '"/"', REQ))
o.append(tag(1240, ed.cy(i_d), "메서드 GET, 경로 /", REQ, 1, 30, w=584))
o.append(ed.tint(2, 6, 1, FN, 0.28))
o.append(tag(1240, ed.cy(6), "그 요청이 오면 부를 함수", FN, 2, 30, w=584))
o.append(ed.tint(3, 7, 1, RESP, 0.25))
o.append(tag(1240, ed.cy(7), "return한 값이 응답 본문이 돼요", RESP, 3, 30, w=584))
ry = ed.top + ed.h + 60
o.append(dot(400, ry + 30, "GET /", REQ, rise(4), 30))
o.append(arrow(520, ry + 30, 820, ry + 30, GRAY, 4, 4, 16))
o.append(dot(980, ry + 30, "home()", FN, rise(4), 30))
o.append(arrow(1120, ry + 30, 1360, ry + 30, GRAY, 4, 4, 16))
o.append(dot(1590, ry + 30, '{"message": …}', RESP, rise(4), 30))
o.append(why("주소와 메서드를 함수 바로 위에 적어 두면, 어떤 요청에 어떤 함수가 답하는지 한눈에 보여요.", 5))
W("code_home", o, "@로 시작하는 줄을 데코레이터라고 불러요. app.get은 GET 메서드, 괄호 안의 \"/\"는 경로예요. 그래서 @app.get(\"/\")는 누가 GET /를 보내면 바로 아래 함수를 불러 달라고 app에 적어 두는 표시예요. 파이썬 프로그래밍 16강의 @property처럼 함수 바로 위에 붙여요. 데코레이터가 안에서 어떻게 동작하는지는 이 과목에서 다루지 않아요. 아래 home 함수는 딕셔너리를 return해요. 이 값이 고객에게 가는 응답 본문이 돼요. 함수 이름 home은 우리가 정했어요. 주소와 상관없는 이름이어도 되지만, 무슨 일을 하는지 알아보기 쉽게 지어요. 경로 함수는 모두 def로 써요.")

# uv run fastapi dev
o = [sec("dev")] + H(P3, "uv run fastapi dev가 main.py의 app을 찾아 서버를 켜요")
dl = srv_lines(DEV["start"])
rows = [("cmd", "uv run fastapi dev")] + dl
td = tterm(96, 196, 1728, rows, 24, "터미널 · shop-api · 서버")
o.append(td.html())
fi = lambda s: next(k for k, r in enumerate(rows) if s in r[1])
i_imp, i_srv, i_doc, i_watch, i_ok = fi("Using import string"), fi("Server started at"), fi("Documentation at"), fi("Will watch"), fi("startup complete")
TX = 1310
o.append(td.lsp(1, i_imp))
o.append(tag(TX, td.y(i_imp), "main.py의 app을 찾았어요", lt(SRV), 1, 26))
o.append(td.lsp(2, i_srv, 2))
o.append(tag(TX, td.y(i_srv) + td.fs * 0.75, "이 주소로 불러요. 문서는 /docs", lt(CLI), 2, 26))
o.append(td.lsp(3, i_watch))
o.append(tag(TX, td.y(i_watch), "저장하면 다시 켜요", lt(OR), 3, 26))
o.append(td.lsp(4, i_ok))
o.append(tag(TX, td.y(i_ok), "요청을 기다려요", lt(SRV), 4, 26))
o.append(lspot_off(5))
o.append(why("fastapi dev 한 명령이 app 찾기, 서버 켜기, 저장하면 다시 켜기를 같이 해요.", 5))
W("dev", o, "shop-api 폴더에서 uv run fastapi dev를 쳐요. fastapi dev는 main.py를 찾아 그 안의 app을 스스로 찾아요. Using import string: main:app이 main.py 파일의 app이라는 뜻이에요. 그 아래 entrypoint 안내는 찾는 곳을 pyproject.toml에 적어 둘 수 있다는 팁이고, 오늘은 쓰지 않아요. Server started at의 http://127.0.0.1:8000이 서버 주소예요. 127.0.0.1은 localhost와 같은, 내 컴퓨터를 가리키는 주소예요. Documentation at의 /docs는 6파트에서 열어요. Logs 아래 줄들은 uvicorn이 남기는 기록이에요. Will watch for changes는 이 폴더를 지켜보다 파일을 저장하면 서버를 다시 켜겠다는 뜻이고, Application startup complete가 나오면 요청을 받을 준비가 끝난 거예요. 줄 앞 막대의 색은 기록의 등급이에요. 청록은 알림(INFO)이에요. 빈 줄은 줄였어요." + DEVN)

# the first request
o = [sec("first_curl")] + H(P3, "새 터미널에서 curl을 보내면, 서버 터미널에 한 줄이 쌓여요")
hm = DEV["home"][0]
tc = tterm(96, 196, 1728, [("cmd", hm["cmd"]), ("out", scene_out(hm))], 48, "터미널 2 · 고객")
o.append(tc.html())
o.append(tc.mark(1, 1, scene_out(hm), RESP, 0, 0.3))
o.append(tag(tc.xs(1, scene_out(hm)) + 40, tc.y(1), "home()이 return한 딕셔너리", lt(RESP), 1, 28))
srows = [r for r in srv_lines(DEV["start"]) if "startup complete" in r[1]] + srv_lines(hm["server"])
ts = tterm(96, tc.top + tc.h + 100, 1728, srows, 36, "터미널 1 · 서버 (켜 둔 그대로)", fade(2))
o.append(ts.html())
o.append(arrow(1500, tc.top + tc.h + 10, 1500, ts.top - 10, REQ, 2, 5, 16))
o.append(ts.box(3, 1, '"GET / HTTP/1.1"', REQ))
o.append(ts.box(3, 1, "200", SRV, nth=0 if srows[1][1].count("200") == 1 else 1))
o.append(tag(ts.xs(1, srows[1][1]) + 40, ts.y(1), "받은 요청과 돌려준 번호", lt(SUB), 3, 28))
o.append(caption(ts.top + ts.h + 40, "서버 터미널은 켜 둔 채로 두고, 고객 역할은 VS Code에서 터미널을 하나 더 열어서 해요", 4, size=28))
o.append(caption(ts.top + ts.h + 96, "Mac에서는 본문 끝에 %가 붙어 보여요. 줄바꿈 없이 끝났다는 zsh의 표시이고, 응답에는 없는 글자예요", 4, size=28))
W("first_curl", o, "서버를 켠 터미널은 요청을 기다리느라 다른 명령을 받지 않아요. VS Code 터미널 창의 + 버튼으로 터미널을 하나 더 열어 고객 역할을 해요. curl localhost:8000/을 치면 home 함수가 return한 딕셔너리가 JSON으로 와요. Mac의 zsh에서는 본문 바로 뒤에 색이 뒤집힌 %가 하나 붙어 보여요. FastAPI는 본문 끝에 줄바꿈을 넣지 않고, zsh는 줄바꿈 없이 끝난 출력 뒤에 이 표시를 붙여요. 응답에 든 글자가 아니에요. 서버 터미널에는 한 줄이 새로 찍혀요. 따옴표 안의 GET / HTTP/1.1은 받은 요청이고, 끝의 200은 잘 처리했다는 상태 코드예요. 2강에서 연습 서버 터미널에 쌓이던 줄과 같은 역할이에요. 요청을 보낼 때마다 이렇게 한 줄씩 쌓여요." + CURLN)

# Ctrl+C
o = [sec("stop")] + H(P3, "서버는 서버 터미널에서 Ctrl+C로 꺼요")
st = srv_lines(DEV["stopped"])
rows = [("info", srv_lines(DEV["start"])[-1][1])] + [(("fa", "^C") if r[1].strip() == "^C" else r) for r in st]
tk = tterm(96, 300, 1728, rows, 38, "터미널 1 · 서버")
o.append(tk.html())
o.append(keys(1, 96, 210, "Ctrl+C", 34))
o.append(p(f"position:absolute;left:352px;top:218px;font-size:28px;font-weight:700;color:{SUB}", "Mac도 control+C예요 (⌘ 아니에요)", fade(1)))
i_sd = next(k for k, r in enumerate(rows) if "Shutting down" in r[1])
i_rl = next(k for k, r in enumerate(rows) if "Stopping reloader" in r[1])
o.append(tk.lsp(2, i_sd, i_rl - i_sd + 1))
o.append(tag(1100, tk.y(i_sd + 1), "앱을 정리하고 끝내요", lt(SUB), 2, 26))
o.append(lspot_off(3))
o.append(tk.mark(3, i_rl, "Stopping reloader process", OR))
o.append(tag(tk.xs(i_rl, rows[i_rl][1]) + 40, tk.y(i_rl), "지켜보기도 멈춰요", lt(OR), 3, 26))
o.append(caption(tk.top + tk.h + 40, "끄면 8000번이 비어요. 다시 켤 때는 ↑ 키로 방금 친 명령을 불러와요", 4))
W("stop", o, "서버를 끌 때는 서버가 돌고 있는 터미널을 누르고 Ctrl+C를 눌러요. Mac도 command가 아니라 control이에요. 화면에 ^C가 찍히고, 앱을 정리하는 Shutting down 줄들이 나와요. 마지막 Stopping reloader process는 파일을 지켜보던 일까지 멈췄다는 뜻이에요. 이제 8000번은 비어 있어요. 다시 켤 때는 위쪽 화살표 키로 방금 친 uv run fastapi dev를 불러와 Enter를 쳐요. 이 화면은 수업 끝에 서버를 끈 결과라서 프로세스 번호가 앞 장과 달라요." + DEVN)

# =====================================================================================================================
# Part 4: the products
# =====================================================================================================================
P4 = "4. 상품 주소 더하기"

o = [sec("code_products")] + H(P4, "상품은 2강 연습 서버와 같은 네 개를 리스트에 담아요")
ed = py_ed(96, 196, 1728, S131[4:10], start=5, fs=30, unsaved=False)
o.append(ed.html())
o.append(ed.tint(1, 1, 4, SRV, 0.18))
o.append(ed.boxw(2, 2, "True", BODY))
pc = step_of(pr["steps"], "curl localhost:8000/products")
prs = [("cmd", pc["cmd"])] + [("out", l) for l in scene_out(pc).split("\n")]
tpc = tterm(96, ed.top + ed.h + 40, 1728, prs, 24, "터미널 · 2강 연습 서버에 보냈던 요청", fade(3))
o.append(tpc.html())
o.append(tpc.box(3, 3, "true", BODY))
o.append(tag(tpc.xs(3, prs[3][1]) + 40, tpc.y(3), "파이썬 True가 JSON true로", lt(BODY), 3, 26))
o.append(caption(tpc.top + tpc.h + 30, "아직 데이터베이스가 없어서 코드 안의 리스트에 둬요. 8강에서 PostgreSQL로 옮겨요", 4, size=28))
W("code_products", o, "app = FastAPI() 아래에 상품 리스트를 더해요. 딕셔너리 네 개를 담은 리스트예요. 파이썬 프로그래밍 4강의 딕셔너리 리스트 모양이에요. id, name, price, soldOut 네 칸과 네 상품은 2강 연습 서버가 내주던 것과 똑같아요. 그래서 2강에서 보낸 요청을 오늘 서버에도 그대로 보내 볼 수 있어요. 다른 점은 True와 False예요. 파이썬은 대문자로 시작하고, JSON은 소문자 true, false예요. 아래는 2강에서 연습 서버에 보냈던 요청의 결과예요. 아직 데이터베이스가 없어서 상품을 코드 안 리스트에 둬요. 서버를 껐다 켜도 같은 상품이 나오는 건 코드에 적혀 있어서예요. 8강에서 PostgreSQL로 옮겨요." + " 아래 터미널은 2강의 연습 서버를 같은 방법으로 켜고 실제로 보낸 결과예요.")

# GET /products
o = [sec("code_route")] + H(P4, "read_products가 return한 리스트가 JSON 배열로 와요")
ed = py_ed(96, 196, 1000, S131[12:20], start=13, fs=32)
o.append(ed.html())
o.append(ed.tint(1, 5, 3, SRV, 0.22))
o.append(ed.under(1, 5, '"/products"', REQ))
CV = [("dict  {…}", "객체 {…}"), ("list  […]", "배열 […]"), ('str  "볼펜"', '"볼펜"'), ("int  4500", "4500"), ("True / False", "true / false"), ("None", "null")]
cvh = 56
o.append(p(f"position:absolute;left:1150px;top:196px;width:674px;font-size:26px;font-weight:700;color:{SUB}", "파이썬 값 → JSON (자바스크립트 7강)", fade(2)))
o.append(f'<div{STAGGER(2, 60)} style="position:absolute;left:1150px;top:244px;width:674px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:{cvh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:300px;font-family:{MONO};font-size:26px;color:{FN};white-space:pre", e(a)) + p(f"width:60px;font-size:26px;color:{GRAY}", "→")
                   + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{RESP};white-space:pre", e(b)) + '</div>' for a, b in CV) + '</div>')
mc = step_of(DEV["s131"], "curl localhost:8000/products")
mrows = ROWS(mc["cmd"], scene_out(mc), wrap_keep(scene_out(mc), ['"soldOut":true']))
tm = tterm(96, max(ed.top + ed.h, 244 + cvh * 6) + 50, 1728, mrows, 23, "터미널 2 · 고객")
o.append(tm.html())
i_t = next(k for k, r in enumerate(mrows) if '"soldOut":true' in r[1])
o.append(tm.box(3, i_t, '"soldOut":true', BODY))
o.append(tm.mark(3, 1, "[", RESP, 0, 0.5))
o.append(why("return에 파이썬 값을 주면 FastAPI가 JSON으로 바꿔 줘서, json.dumps를 직접 부르지 않아요.", 4))
W("code_route", o, "home 아래에 주소를 하나 더 달아요. @app.get(\"/products\")는 GET /products가 오면 바로 아래 read_products를 부르라는 표시예요. read_products는 위에서 만든 products 리스트를 그대로 return해요. 서버를 켜 둔 채로 저장하고 curl localhost:8000/products를 보내면 상품 네 개가 JSON 배열로 와요. 저장하면 서버가 스스로 다시 켜지는데, 그 모습은 5파트에서 봐요. 오른쪽 표처럼 FastAPI가 파이썬 값을 JSON으로 바꿔요. 딕셔너리는 객체, 리스트는 배열, True는 true, None은 null이에요. FastAPI 1강에서 json.dumps로 직접 바꾸던 일을 FastAPI가 대신해요. 대신 띄어쓰기 없이 한 줄로 붙여서 보내서, 긴 줄은 터미널 끝에서 접혀 보여요." + CURLN)
