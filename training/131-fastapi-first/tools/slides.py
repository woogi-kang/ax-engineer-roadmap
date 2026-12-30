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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주소마다 함수 하나로<br>응답 만들기</p>']
cov.append(p(f"position:absolute;left:1120px;top:170px;width:660px;height:96px;box-sizing:border-box;border-radius:16px;border:4px solid #E79A2C;background:#252C3A;text-align:center;line-height:88px;font-family:{MONO};font-size:34px;font-weight:700;color:#F2B66D", "GET /products", rise(2)))
cov.append(f'<div{rise(3)} style="position:absolute;left:1120px;top:380px;width:660px;height:230px;box-sizing:border-box;border-radius:16px;border:4px solid #5BC48A;background:#1F1F1F;padding:30px 36px;display:flex;flex-direction:column;justify-content:center;gap:10px">'
           + "".join(p(f"font-family:{MONO};font-size:30px;white-space:pre", py_line(l)) for l in ['@app.get("/products")', "def read_products():", "    return products"]) + '</div>')
cov.append(p(f"position:absolute;left:1120px;top:724px;width:660px;height:96px;box-sizing:border-box;border-radius:16px;border:4px dashed #4FC1C8;background:#252C3A;text-align:center;line-height:88px;font-family:{MONO};font-size:28px;font-weight:700;color:#5FD3D9", '[{"id":1,"name":"스프링노트",…}]', rise(4)))
cov.append(arrow(1450, 272, 1450, 372, "#E79A2C", 3, 5, 18))
cov.append(arrow(1450, 616, 1450, 716, "#4FC1C8", 4, 5, 18, dash=True))
W("cover", cov, "2강에서는 curl로 서버에 요청을 보냈어요. 오늘은 그 요청을 받는 서버를 FastAPI로 직접 만들어요. 함수 바로 위에 메서드와 주소를 적어 두면, 그 요청이 들어왔을 때 FastAPI가 함수를 실행하고 반환값을 JSON으로 바꿔 보내요. 오른쪽 그림이 그 순서예요. GET /products 요청이 들어오면 read_products 함수가 실행되고, 상품 목록이 JSON으로 나가요. 프로젝트 폴더는 ~/shop-api이고, 다음 강의에서도 이 폴더에 기능을 추가해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why an API server
# =====================================================================================================================
P1 = "1. API 서버가 필요한 이유"

o = [sec("why")] + H(P1, "React 13강의 파이썬 서버는 주문을 받지 못해요")
WHY = SC["why"]
g, pst = WHY["steps"]
prow = kinds(clean(pst["out"]))
N_HTML = len(clean(pst["out"]).split("\n\n", 1)[1].strip("\n").split("\n"))
rows = ([("cmd", "cd ~/cafe-server"), ("cmd", g["cmd"])] + kinds(clean(g["out"]).rstrip("\n")) + [("cmd", pst["cmd"])] + prow[:1]
        + [r for r in prow if r[1].startswith("Content-Type")] + [("dim", f"(아래 HTML {N_HTML}줄은 줄였어요)")])
tc = tterm(96, 196, 1728, rows, 22, "터미널 · 요청", tid="whyterm")
o.append(tc.html())
o.append(tc.mark(1, 3, "스프링노트", GR, 0, 0.3))
o.append(tag(tc.x + 1100, tc.y(4), "상품 목록을 받는 GET은 성공해요", lt(GR), 1, 26))
i_p = next(k for k, r in enumerate(rows) if r[1] == pst["cmd"])
o.append(tc.under(2, i_p, "-X POST", REQ))
o.append(tc.under(2, i_p, "-d '{\"productId\": 1, \"qty\": 2}'", BODY))
o.append(tc.box(3, i_p + 1, "501 Unsupported method ('POST')", RED))
o.append(shake(3, "whyterm"))
sl = [l for l in clean(WHY["start"] + g["server"] + pst["server"]).split("\n") if l.strip()]
ts = Term(96, tc.top + tc.h + 24, 1728, [("out", sl[0])] + [("err" if "501" in l else "log", l) for l in sl[1:]], 22, "서버 터미널 · uv run python -m http.server 8000", fade(4))
check_fit(ts, "why server")
o.append(ts.html())
o.append(caption(ts.top + ts.h + 22, "이 서버는 폴더의 파일만 보내요. 주문을 받으려면 요청마다 코드를 실행하는 서버가 필요해요", 5, size=28))
W("why", o, "상품 목록은 고객이 보는 웹 화면, 휴대폰 앱, 직원이 쓰는 사내 화면에 모두 필요해요. 화면마다 파일을 복사해 두지 않으려면 세 곳 모두 한 서버에서 목록을 받아 가야 해요. 그래서 React 13강에서 쓴 파이썬 서버를 다시 실행했어요. products.json은 2강 실습 1번에서 받은 파일이에요. 상품 목록을 받는 GET은 성공해요. 이번에는 2강에서 연습 서버에 보냈던 주문을 이 서버에 보내요. 그러면 501 Unsupported method가 오고, 서버 터미널에도 code 501이 기록돼요. http.server는 폴더에서 파일을 찾아 그대로 보내는 서버라서, 주문 본문을 읽고 처리하는 일은 하지 못해요. 501을 설명하는 기본 HTML " + str(N_HTML) + "줄은 화면에서 줄였어요. 확인했으면 Ctrl+C로 이 서버를 꺼요. 켜 둔 채로 오늘 서버를 실행하면 다른 서버의 응답을 받을 수 있어요. 이 강의의 터미널 출력은 모두 실제로 실행한 결과예요. uv 0.14.0, Python 3.15.3, " + VER + ", curl 8.5.0을 썼고, 경로는 /Users/haneul로 맞췄어요. date 헤더는 실행한 시각이라 화면마다 달라요.")

# the practice server works, but nobody read it
o = [sec("why2")] + H(P1, "191줄짜리 연습 서버와 20줄로 만드는 FastAPI 서버")
pr = SC["practice"]
p201 = step_of(pr["steps"], POST1)
k201 = kinds(scene_out(p201))
rows = [("cmd", "cd ~/http-lab"), ("cmd", POST1), k201[0], k201[-1], ("cmd", SC["wc_practice"]["cmd"]), ("out", scene_out(SC["wc_practice"]))]
tp = tterm(96, 196, 1728, rows, 24, "터미널 · 요청 (연습 서버를 켜 둔 채로)")
o.append(tp.html())
o.append(tp.box(1, 2, "201 Created", RESP))
o.append(tp.mark(2, 5, scene_out(SC["wc_practice"]), RED, 0, 0.3))
o.append(tag(tp.xs(5, rows[5][1]) + 40, tp.y(5), "wc -l은 파일의 줄 수를 세는 명령이에요", lt(SUB), 2, 26))
by = tp.top + tp.h + 70
n_p = int(scene_out(SC["wc_practice"]).split()[0])
n_m = int(scene_out(SC["wc_main"]).split()[0])
SCALE = 6.6
o.append(p(f"position:absolute;left:96px;top:{by}px;font-size:28px;font-weight:700;color:{GRAY}", "2강 연습 서버 · shop_server.py (파이썬 표준 라이브러리로 작성)", fade(3)))
o.append(f'<div{WIPE(3)} style="position:absolute;left:96px;top:{by + 50}px;width:{n_p * SCALE:.0f}px;height:60px;border-radius:10px;background:#C9CDD5"></div>')
o.append(p(f"position:absolute;left:{96 + n_p * SCALE + 24:.0f}px;top:{by + 48}px;font-size:48px;font-weight:900;color:{GRAY}", f"{n_p}줄", COUNT(3)))
o.append(p(f"position:absolute;left:96px;top:{by + 150}px;font-size:28px;font-weight:700;color:{SRV}", "오늘 만들 main.py · FastAPI로 작성", fade(4)))
o.append(f'<div{WIPE(4)} style="position:absolute;left:96px;top:{by + 200}px;width:{n_m * SCALE:.0f}px;height:60px;border-radius:10px;background:{SRV}"></div>')
o.append(p(f"position:absolute;left:{96 + n_m * SCALE + 24:.0f}px;top:{by + 198}px;font-size:48px;font-weight:900;color:{SRV}", f"{n_m}줄", COUNT(4)))
tw_ = Term(1224, by + 140, 600, [("cmd", SC["wc_main"]["cmd"]), ("out", scene_out(SC["wc_main"]))], 24, "터미널 · shop-api (오늘 완성한 코드)", fade(4))
check_fit(tw_, "wc main")
o.append(tw_.html())
o.append(caption(by + 330, "주소를 나누고 JSON으로 바꾸는 일은 FastAPI에 맡기고, 우리는 반환할 값만 적어요", 5))
W("why2", o, "2강의 연습 서버에 같은 POST를 보내면 201 Created가 와요. 주문을 받는 서버는 이미 있지만, 2강에서는 내려받아 실행만 했고 코드는 읽지 않았어요. 파일의 줄 수를 세는 wc -l로 확인하면 shop_server.py는 191줄이에요. 주소를 나누고, 본문을 읽고, 헤더를 쓰는 코드를 파이썬 표준 라이브러리로 모두 적었기 때문이에요. FastAPI를 쓰면 이런 코드 대신 주소마다 무엇을 반환할지만 적으면 돼요. 오늘 완성할 main.py는 20줄이고, 오른쪽 아래 터미널이 그 줄 수를 센 결과예요. 다만 연습 서버에는 주문을 받고 고치고 지우는 기능도 들어 있어서, 줄 수의 차이가 모두 FastAPI 덕분은 아니에요. 확인했으면 연습 서버도 Ctrl+C로 꺼요.")

# big picture
o = [sec("big")] + H(P1, "요청은 uvicorn과 FastAPI를 거쳐 함수에 도착해요")
yb = 300
o.append(nbox(96, yb, 300, 200, "클라이언트", CLI, "curl · 브라우저", None, fs=40))
o.append(p(f"position:absolute;left:96px;top:{yb + 214}px;width:300px;text-align:center;font-size:22px;color:{GRAY}", "9강부터 React, Next.js도"))
o.append(nbox(520, yb, 330, 200, "uvicorn", SRV, "8000번 포트에서 요청 받기", 2, fs=40))
fx, fw = 974, 470
o.append(f'<div{rise(3)} style="position:absolute;left:{fx}px;top:{yb - 20}px;width:{fw}px;height:240px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {SRV};padding:22px 26px;display:flex;flex-direction:column;gap:12px">'
         + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{SRV}", "FastAPI app")
         + p(f"font-size:22px;color:{SUB}", "경로와 메서드로 함수 고르기")
         + p(f"font-family:{MONO};font-size:21px;color:{GRAY};white-space:pre", "GET /         → home()")
         + p(f"font-family:{MONO};font-size:21px;font-weight:700;color:{INK};white-space:pre;background:rgba(178,106,0,.14);border-radius:6px", "GET /products → read_products()") + '</div>')
o.append(nbox(1564, yb, 260, 200, "read_products()", FN, "return products", 4, fs=25))
o.append(poly([(400, yb + 70), (514, yb + 70)], REQ, 1, 5, 16))
o.append(poly([(854, yb + 70), (968, yb + 70)], REQ, 2, 5, 16))
o.append(poly([(1448, yb + 70), (1558, yb + 70)], FN, 4, 5, 16))
o.append(svgpath("big-go", f"M150,{yb - 60} L1180,{yb - 60}"))
o.append(dot(1180, yb - 60, "GET /products", REQ, PATH(1, "big-go", 1800), 26))
resp = [(1694, yb + 206), (1694, yb + 330), (246, yb + 330), (246, yb + 252)]
o.append(poly(resp, RESP, 5, 5, 18, dash=True, wipe=True))
o.append(svgpath("big-back", f"M1600,{yb + 330} L560,{yb + 330}"))
o.append(dot(560, yb + 330, "200 · JSON", RESP, PATH(5, "big-back", 1600), 26))
o.append(label(1020, yb + 384, "반환한 리스트 → JSON", RESP, 5, 24, mono=False))
o.append(caption(820, "API 서버는 정해 둔 주소로 요청을 받아 데이터로 응답하는 서버예요", 5))
o.append(note(96, 890, 1728, "uvicorn과 FastAPI는 uv add로 함께 설치해요(2파트). 우리는 main.py에 app과 함수를 적어요.", None, 26, fade(5)))
W("big", o, "요청 하나가 응답으로 돌아오는 길이에요. 클라이언트는 요청을 보내는 프로그램이고, 오늘은 curl과 브라우저를 써요. 클라이언트가 GET /products를 보내면 8000번 포트에서 기다리던 uvicorn이 받아서 FastAPI 앱에 넘겨요. FastAPI는 메서드와 경로를 보고 실행할 함수를 골라요. GET /products에는 read_products가 등록돼 있어요. 함수가 상품 리스트를 반환하면 FastAPI가 JSON으로 바꿔 응답 본문에 넣고, 이 응답이 청록 점선을 따라 클라이언트로 돌아가요. uvicorn과 FastAPI는 설치해서 쓰고, 우리가 적는 것은 app을 만드는 줄과 함수예요. 정해 둔 주소로 요청을 받아 데이터로 응답하는 서버를 API 서버라고 해요.")

# the API sheet for this subject
o = [sec("api")] + H(P1, "3강부터 9강까지 만들 API")
cols = [("메서드", 260), ("주소", 550), ("응답", 550), ("언제", 368)]
AR = [("GET", "/", '{"message": …}', "3강 · 오늘"),
      ("GET", "/products", "상품 네 개", "3강 · 오늘"),
      ("GET", "/products/{product_id}", "상품 하나", "4강"),
      ("GET", "/products?maxPrice=5000", "가격으로 거른 상품", "4강"),
      ("POST", "/orders", "주문 받기", "5강"),
      ("", "(결과에 따라)", "404, 201 등 상황에 맞는 상태 코드", "6강"),
      ("POST PUT DELETE", "/products, /products/{product_id}", "상품 등록, 수정, 삭제", "7강"),
      ("", "(그대로)", "PostgreSQL에 저장", "8강"),
      ("", "(그대로)", "React, Next.js 화면에서 요청", "9강")]
colors = {(0, 0): REQ, (1, 0): REQ, (0, 3): SRV, (1, 3): SRV, (0, 1): INK, (1, 1): INK}
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in AR], 26, 66, attrs=STAGGER(1, 70), colors=colors, mono_cols=(0, 1), dim_rows=range(2, 9)))
o.append(caption(870, "오늘은 맨 위 두 줄을 만들어요. 상품 목록의 주소와 모양은 2강 연습 서버와 같아요", 2))
W("api", o, "3강부터 9강까지 만들 API를 표로 정리했어요. 오늘은 인사말을 보내는 GET /와 상품 네 개를 보내는 GET /products를 만들어요. 4강에서는 상품 하나를 조회하고 가격으로 거르는 기능을, 5강에서는 주문 받기를 추가해요. 6강에서 상황에 맞는 상태 코드를 정하고, 7강에서 상품을 등록하고 수정하고 삭제해요. 8강에서는 데이터를 PostgreSQL에 저장하고, 9강에서는 React와 Next.js 화면에서 이 API에 요청을 보내요. 회색 줄은 아직 없는 기능이에요. 지금 요청하면 어떤 응답이 오는지는 5파트에서 확인해요.")

# =====================================================================================================================
# Part 2: the project
# =====================================================================================================================
P2 = "2. 프로젝트 만들기"

o = [sec("init")] + H(P2, "uv init --no-package로 shop-api 만들기")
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
o.append(tag(ti.x + 760, ti.y(9), "uv가 만든 예시 코드예요. 지우고 FastAPI 코드를 적어요", lt(SUB), 3, 26, w=900))
o.append(caption(ti.top + ti.h + 36, "shop-api 폴더는 다음 강의에서도 이어서 써요", 4))
W("init", o, "FastAPI 1강에서 shop-orders를 만들 때 쓴 명령이에요. 홈 폴더에서 uv init --no-package shop-api를 실행하면 shop-api 폴더가 생겨요. uv 0.12부터는 uv init만 쓰면 src 폴더가 있는 패키지 구조가 만들어져서, main.py 하나로 시작하려고 --no-package를 붙였어요. 폴더로 이동해 ls를 실행하면 README.md, main.py, pyproject.toml이 보여요. .python-version, .gitignore, .git도 있지만 이름이 점으로 시작해서 ls에는 나오지 않아요. main.py에는 uv가 만든 예시 코드가 들어 있어요. 3파트에서 이 코드를 지우고 FastAPI 코드를 적어요.")

# zsh and the brackets
o = [sec("zsh")] + H(P2, "대괄호가 있는 패키지 이름은 큰따옴표로 감싸요")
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
o.append(p(f"position:absolute;left:{nx + wa + 20:.0f}px;top:{ny + 110}px;font-size:26px;font-weight:700;color:{HDR};white-space:nowrap", "함께 설치할 묶음 이름 (서버 uvicorn, fastapi dev 명령 …)", fade(2)))
tq = tterm(96, ny + 190, 1728, [("cmd", SC["add"]["cmd"])] + [("out", l) for l in scene_out(SC["add"]).split("\n")[:2]], 30, "터미널 · Mac(zsh) · 큰따옴표로 감싸서", fade(3))
o.append(tq.html())
o.append(tq.under(3, 0, '"fastapi[standard]"', GR))
o.append(tag(tq.xs(0, SC["add"]["cmd"]) + 40, tq.y(0), "uv에 그대로 전달돼요", lt(GR), 3, 26))
o.append(why("zsh는 [ ]를 파일 이름 패턴으로 읽어요. 큰따옴표로 감싸야 이름이 uv에 그대로 전달돼요.", 4))
W("zsh", o, "FastAPI는 fastapi[standard]라는 이름으로 설치해요. 대괄호 안의 standard는 함께 설치할 패키지 묶음의 이름이고, 서버 프로그램 uvicorn과 fastapi dev 명령이 이 묶음에 들어 있어요. Mac의 기본 셸인 zsh에서 따옴표 없이 입력하면 no matches found가 나오고 uv는 실행되지 않아요. zsh가 대괄호를 파일 이름 패턴으로 읽어서 맞는 파일을 찾다가 멈췄기 때문이에요. 2강에서 물음표가 있는 주소를 큰따옴표로 감싼 것과 같은 이유예요. 큰따옴표로 감싸면 이름이 uv에 그대로 전달돼요. Windows의 Git Bash는 맞는 파일이 없으면 대괄호를 그대로 넘겨서 따옴표가 없어도 설치돼요. bash에서 echo fastapi[standard]를 실행해 확인했어요. 그래도 팀원 모두 같은 명령을 쓸 수 있게 따옴표로 감싸서 적어요. 위쪽 화면은 zsh 5.9에서 실행했어요.")

# what uv add brought
o = [sec("add")] + H(P2, "uv add로 FastAPI와 서버 프로그램 설치하기")
al = scene_out(SC["add"]).split("\n")
plus = [l for l in al if l.startswith(" + ")]
KEEP = [("fastapi==", "주소와 함수를 연결하는 프레임워크", SRV), ("fastapi-cli==", "fastapi dev 명령", SRV), ("pydantic==", "받은 값 검사 (5강)", GRAY),
        ("starlette==", "FastAPI가 바탕으로 쓰는 패키지", GRAY), ("uvicorn==", "8000번에서 요청을 받는 서버", SRV), ("watchfiles==", "파일이 바뀌었는지 확인", GRAY)]
kept = [next(l for l in plus if l.startswith(" + " + k)) for k, _, _ in KEEP]
rows = [("cmd", SC["add"]["cmd"])] + [("out", l) for l in al[:4]] + [("out", l) for l in kept] + [("dim", f"(설치 목록 {len(plus)}줄 가운데 {len(kept)}줄만 남겼어요)")]
ta = tterm(96, 196, 1728, rows, 30, "터미널 · shop-api")
o.append(ta.html())
o.append(ta.mark(1, 4, al[3].split(" in ")[0], SRV, 0, 0.3))
for k, (pkg, what, c) in enumerate(KEEP):
    i = 5 + k
    o.append(tag(ta.x + 720, ta.y(i), what, lt(c), 2, 26))
o.append(caption(ta.top + ta.h + 30, f"FastAPI가 사용하는 패키지까지 모두 {len(plus)}개가 설치돼요", 3))
W("add", o, f"uv가 Python 3.15.3으로 가상환경 .venv를 만들고 패키지 {len(plus)}개를 설치해요. 화면에는 오늘 볼 여섯 개만 남겼어요. fastapi는 주소와 함수를 연결하는 프레임워크이고, fastapi-cli에는 곧 쓸 fastapi dev 명령이 들어 있어요. uvicorn은 8000번 포트에서 요청을 받는 서버 프로그램이에요. watchfiles는 파일이 바뀌었는지 확인해서, 저장하면 서버를 다시 시작하게 해요. pydantic은 5강에서 받은 값을 검사할 때 쓰고, starlette은 FastAPI가 바탕으로 쓰는 패키지예요. fastapi-cli, uvicorn, watchfiles는 standard 묶음에 들어 있고, pydantic과 starlette은 묶음 없이 fastapi만 설치해도 함께 설치돼요. 이 화면은 내려받아 둔 캐시가 있어서 1초 안에 끝났어요. 처음 설치할 때는 내려받는 시간이 더 걸려요.")

# pyproject.toml and uv.lock
o = [sec("pyproject")] + H(P2, "pyproject.toml에는 버전 범위, uv.lock에는 정확한 버전")
tl = scene_out(SC["cat_toml"]).split("\n")
rows = [("cmd", "cat pyproject.toml")] + [("out", l) for l in tl] + [("cmd", "ls"), ("out", scene_out(SC["ls2"])), ("cmd", "cat .python-version"), ("out", scene_out(SC["cat_pyver"]))]
tt = tterm(96, 196, 1728, rows, 26, "터미널 · shop-api")
o.append(tt.html())
i_dep = next(k for k, r in enumerate(rows) if "fastapi[standard]" in r[1])
o.append(tt.mark(1, i_dep, '"fastapi[standard]>=0.168.3"', SRV))
o.append(tag(tt.xs(i_dep, rows[i_dep][1]) + 40, tt.y(i_dep), "uv add가 추가한 줄. 0.168.3 이상", lt(SRV), 1, 26))
i_ls = len(rows) - 3
o.append(tt.mark(2, i_ls, "uv.lock", HDR))
o.append(tag(tt.xs(i_ls, rows[i_ls][1]) + 40, tt.y(i_ls), "설치한 패키지 59개의 정확한 버전", lt(HDR), 2, 26))
o.append(tt.mark(3, len(rows) - 1, "3.15", CLI))
o.append(tag(tt.xs(len(rows) - 1, "3.15") + 40, tt.y(len(rows) - 1), "이 프로젝트의 파이썬 버전", lt(CLI), 3, 26))
o.append(why("세 파일을 Git에 올리면 다른 컴퓨터에서도 uv sync로 같은 버전을 설치해요.", 4))
W("pyproject", o, "uv add는 설치한 내용을 파일에도 남겨요. pyproject.toml의 dependencies에 fastapi[standard]>=0.168.3이 추가됐어요. 0.168.3 이상이면 쓸 수 있다는 뜻이에요. 새로 생긴 uv.lock에는 함께 설치한 패키지 59개의 정확한 버전이 적혀 있고, .python-version에는 이 프로젝트의 파이썬 버전 3.15가 적혀 있어요. 이 세 파일은 Git에 올리고 가상환경 .venv는 올리지 않아요. 레포를 받은 팀원은 터미널과 Git 10강에서 쓴 uv sync로 같은 버전을 설치해요.")

# =====================================================================================================================
# Part 3: the smallest server
# =====================================================================================================================
P3 = "3. 가장 작은 서버"

o = [sec("code_app")] + H(P3, "app = FastAPI()로 앱 만들기")
ed = py_ed(96, 196, 1100, HOME_ONLY, fs=38)
o.append(ed.html())
o.append(ed.lsp(1, 0))
o.append(tag(1240, ed.cy(0) - 18, "패키지에서 FastAPI를 가져와요", INK, 1, 28, w=584))
o.append(note(1240, ed.cy(0) + 12, 584, "파이썬 17강의 from … import", GRAY, 24, fade(1)))
o.append(ed.lsp(2, 2))
o.append(tag(1240, ed.cy(2) - 18, "앱 객체를 만들어 app에 저장해요", SRV, 2, 28, w=584))
o.append(note(1240, ed.cy(2) + 12, 584, "파이썬 13강에서 객체를 만들 때와 같은 문법", GRAY, 24, fade(2)))
o.append(lspot_off(3))
o.append(ed.tint(3, 5, 3, FN, 0.22))
o.append(tag(1240, ed.cy(6), "주소와 함수를 app에 등록해요 (다음 장)", FN, 3, 28, w=584))
o.append(caption(ed.top + ed.h + 40, "main.py의 예시 코드를 지우고 이 8줄을 적어요", 4))
o.append(why("주소를 모두 app 하나에 등록하면 서버 하나가 여러 주소의 요청을 처리해요.", 5))
W("code_app", o, "main.py를 열어 예시 코드를 지우고 이 8줄을 적어요. 첫 줄은 설치한 fastapi 패키지에서 FastAPI 클래스를 가져와요. 파이썬 프로그래밍 17강에서 배운 from 모듈 import 이름이에요. 셋째 줄의 FastAPI()는 앱 객체를 만들고, 그 객체를 app 변수에 저장해요. 13강에서 Product 클래스로 상품 객체를 만들 때와 같은 문법이에요. 앞으로 만드는 주소와 함수는 모두 이 app에 등록해요. 아래 세 줄이 주소 하나와 함수 하나를 등록하는 코드이고, 다음 장에서 읽어요. 변수 이름은 바꿔도 되지만 fastapi dev가 app을 가장 먼저 찾으니 app으로 써요.")

# the decorator
o = [sec("code_home")] + H(P3, '@app.get("/")로 주소와 함수 연결하기')
ed = py_ed(96, 196, 1100, HOME_ONLY, fs=38)
o.append(ed.html())
i_d = 5
o.append(ed.under(1, i_d, ".get", REQ))
o.append(ed.under(1, i_d, '"/"', REQ))
o.append(tag(1240, ed.cy(i_d), "메서드 GET, 경로 /", REQ, 1, 30, w=584))
o.append(ed.tint(2, 6, 1, FN, 0.28))
o.append(tag(1240, ed.cy(6), "그 요청이 오면 실행할 함수", FN, 2, 30, w=584))
o.append(ed.tint(3, 7, 1, RESP, 0.25))
o.append(tag(1240, ed.cy(7), "반환한 값이 응답 본문이 돼요", RESP, 3, 30, w=584))
ry = ed.top + ed.h + 60
o.append(dot(400, ry + 30, "GET /", REQ, rise(4), 30))
o.append(arrow(520, ry + 30, 820, ry + 30, GRAY, 4, 4, 16))
o.append(dot(980, ry + 30, "home()", FN, rise(4), 30))
o.append(arrow(1120, ry + 30, 1360, ry + 30, GRAY, 4, 4, 16))
o.append(dot(1590, ry + 30, '{"message": …}', RESP, rise(4), 30))
o.append(why("함수 바로 위에 메서드와 주소를 적으니, 어느 요청에 실행되는 함수인지 찾기 쉬워요.", 5))
W("code_home", o, "@로 시작하는 줄을 데코레이터라고 해요. 바로 아래 함수에 기능을 추가하는 문법이고, 파이썬 프로그래밍 16강의 @property도 데코레이터예요. app.get의 get은 GET 메서드, 괄호 안의 \"/\"는 경로예요. 그래서 이 줄을 적으면 GET / 요청이 왔을 때 아래 함수를 실행하도록 app에 등록돼요. 데코레이터가 안에서 어떻게 동작하는지는 이 과목에서 다루지 않아요. home 함수는 딕셔너리를 반환하고, 이 값이 응답 본문이 돼요. 함수 이름은 주소와 달라도 되니 하는 일을 알 수 있게 지어요. FastAPI 15강에서 async def를 배우기 전까지는 경로 함수를 모두 def로 만들어요.")

# uv run fastapi dev
o = [sec("dev")] + H(P3, "uv run fastapi dev로 서버 실행하기")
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
o.append(tag(TX, td.y(i_srv) + td.fs * 0.75, "서버 주소와 문서 주소예요", lt(CLI), 2, 26))
o.append(td.lsp(3, i_watch))
o.append(tag(TX, td.y(i_watch), "저장하면 다시 시작해요", lt(OR), 3, 26))
o.append(td.lsp(4, i_ok))
o.append(tag(TX, td.y(i_ok), "요청을 받을 준비가 됐어요", lt(SRV), 4, 26))
o.append(lspot_off(5))
o.append(why("fastapi dev가 app을 찾아 서버를 실행하고, 파일을 저장할 때마다 다시 시작해요.", 5))
W("dev", o, "shop-api 폴더에서 uv run fastapi dev를 실행해요. Using import string: main:app은 fastapi dev가 main.py를 찾고, 그 안에서 app도 찾았다는 뜻이에요. 그 아래 entrypoint 안내는 앱의 위치를 pyproject.toml에 적어 두는 방법이고, 오늘은 쓰지 않아요. 서버 주소는 Server started at에 적힌 http://127.0.0.1:8000이에요. 127.0.0.1은 localhost처럼 내 컴퓨터를 가리켜요. Documentation at의 /docs는 6파트에서 열어요. Logs 아래는 uvicorn이 남기는 로그예요. Will watch for changes는 이 폴더의 파일이 바뀌면 서버를 다시 시작한다는 뜻이고, Application startup complete가 나오면 요청을 받을 준비가 끝난 거예요. 로그 앞의 막대 색은 등급을 나타내고, 청록은 일반 알림인 INFO예요. 괄호 안의 프로세스 번호는 실행할 때마다 달라요. 화면에서는 빈 줄을 뺐어요.")

# the first request
o = [sec("first_curl")] + H(P3, "새 터미널을 열어 첫 요청 보내기")
hm = DEV["home"][0]
tc = tterm(96, 196, 1728, [("cmd", hm["cmd"]), ("out", scene_out(hm))], 48, "터미널 2 · 요청")
o.append(tc.html())
o.append(tc.mark(1, 1, scene_out(hm), RESP, 0, 0.3))
o.append(tag(tc.xs(1, scene_out(hm)) + 40, tc.y(1), "home()이 반환한 딕셔너리", lt(RESP), 1, 28))
srows = [r for r in srv_lines(DEV["start"]) if "startup complete" in r[1]] + srv_lines(hm["server"])
ts = tterm(96, tc.top + tc.h + 100, 1728, srows, 36, "터미널 1 · 서버 (켜 둔 그대로)", fade(2))
o.append(ts.html())
o.append(arrow(1500, tc.top + tc.h + 10, 1500, ts.top - 10, REQ, 2, 5, 16))
o.append(ts.box(3, 1, '"GET / HTTP/1.1"', REQ))
o.append(ts.box(3, 1, "200", SRV, nth=0 if srows[1][1].count("200") == 1 else 1))
o.append(tag(ts.xs(1, srows[1][1]) + 40, ts.y(1), "받은 요청과 상태 코드", lt(SUB), 3, 28))
o.append(caption(ts.top + ts.h + 40, "서버 터미널은 그대로 두고, VS Code에서 터미널을 하나 더 열어 요청을 보내요", 4, size=28))
o.append(caption(ts.top + ts.h + 96, "Mac에서는 본문 끝에 %가 보여요. 줄바꿈 없이 끝난 출력에 zsh가 붙이는 표시이고, 응답에는 없는 글자예요", 4, size=28))
W("first_curl", o, "서버를 실행한 터미널은 요청을 기다리고 있어서 다른 명령을 입력할 수 없어요. VS Code 터미널 창의 + 버튼으로 터미널을 하나 더 열고 curl localhost:8000/을 실행해요. home 함수가 반환한 딕셔너리가 JSON으로 와요. Mac에서는 본문 바로 뒤에 색이 뒤집힌 %가 하나 보여요. FastAPI는 본문 끝에 줄바꿈을 넣지 않는데, zsh는 줄바꿈 없이 끝난 출력 뒤에 이 표시를 붙여요. 응답에 들어 있는 글자는 아니에요. 서버 터미널에는 로그가 한 줄 추가돼요. 따옴표 안의 GET / HTTP/1.1이 받은 요청이고, 끝의 200이 응답한 상태 코드예요. 2강에서 연습 서버 터미널에 나오던 기록과 같은 내용이에요.")

# Ctrl+C
o = [sec("stop")] + H(P3, "서버를 실행한 터미널에서 Ctrl+C로 종료해요")
st = srv_lines(DEV["stopped"])
rows = [("info", srv_lines(DEV["start"])[-1][1])] + [(("fa", "^C") if r[1].strip() == "^C" else r) for r in st]
tk = tterm(96, 300, 1728, rows, 38, "터미널 1 · 서버")
o.append(tk.html())
o.append(keys(1, 96, 210, "Ctrl+C", 34))
o.append(p(f"position:absolute;left:352px;top:218px;font-size:28px;font-weight:700;color:{SUB}", "Mac에서도 ⌘가 아니라 control을 눌러요", fade(1)))
i_sd = next(k for k, r in enumerate(rows) if "Shutting down" in r[1])
i_rl = next(k for k, r in enumerate(rows) if "Stopping reloader" in r[1])
o.append(tk.lsp(2, i_sd, i_rl - i_sd + 1))
o.append(tag(1100, tk.y(i_sd + 1), "앱이 종료되는 과정이에요", lt(SUB), 2, 26))
o.append(lspot_off(3))
o.append(tk.mark(3, i_rl, "Stopping reloader process", OR))
o.append(tag(tk.xs(i_rl, rows[i_rl][1]) + 40, tk.y(i_rl), "파일을 확인하던 프로그램도 종료돼요", lt(OR), 3, 26))
o.append(caption(tk.top + tk.h + 40, "종료하면 8000번 포트가 비어요. 다시 실행할 때는 ↑ 키로 방금 쓴 명령을 불러와요", 4))
W("stop", o, "서버를 종료할 때는 서버가 실행 중인 터미널을 클릭하고 Ctrl+C를 눌러요. Mac에서도 command가 아니라 control이에요. ^C가 표시된 뒤 Shutting down부터 앱을 종료하는 로그가 이어지고, 마지막 Stopping reloader process는 파일을 확인하던 프로그램까지 종료됐다는 뜻이에요. 이제 8000번 포트가 비었어요. 다시 실행할 때는 위쪽 화살표 키로 방금 쓴 uv run fastapi dev를 불러와 Enter를 눌러요. 이 화면은 수업 코드를 모두 실행한 뒤 종료한 기록이라서 프로세스 번호가 앞 장과 달라요.")

# =====================================================================================================================
# Part 4: the products
# =====================================================================================================================
P4 = "4. 상품 주소 추가하기"

o = [sec("code_menus")] + H(P4, "딕셔너리 네 개로 상품 리스트 만들기")
ed = py_ed(96, 196, 1728, S131[4:10], start=5, fs=30, unsaved=False)
o.append(ed.html())
o.append(ed.tint(1, 1, 4, SRV, 0.18))
o.append(ed.boxw(2, 2, "True", BODY))
pc = step_of(pr["steps"], "curl localhost:8000/products")
prs = [("cmd", pc["cmd"])] + [("out", l) for l in scene_out(pc).split("\n")]
tpc = tterm(96, ed.top + ed.h + 40, 1728, prs, 24, "터미널 · 2강 연습 서버에 보냈던 요청", fade(3))
o.append(tpc.html())
o.append(tpc.box(3, 3, "true", BODY))
o.append(tag(tpc.xs(3, prs[3][1]) + 40, tpc.y(3), "파이썬 True는 JSON에서 true예요", lt(BODY), 3, 26))
o.append(caption(tpc.top + tpc.h + 30, "지금은 상품을 코드 안의 리스트에 저장하고, 8강에서 PostgreSQL로 옮겨요", 4, size=28))
W("code_menus", o, "app = FastAPI() 아래에 상품 리스트를 추가해요. 파이썬 프로그래밍 4강에서 본 것처럼 딕셔너리 네 개를 리스트에 넣은 모양이에요. 상품과 id, name, price, soldOut 키는 2강 연습 서버가 보내던 것과 같아서, 2강에서 보낸 요청을 오늘 서버에도 그대로 보내 비교할 수 있어요. 파이썬 코드에서는 True와 False를 쓰지만 JSON에서는 소문자 true와 false로 바뀌어요. 아래 터미널에서 연습 서버가 보낸 JSON을 확인해요. 아직 데이터베이스를 쓰지 않으니 상품은 코드에 적어 둬요. 서버를 다시 실행해도 같은 상품이 나오지만, 상품을 바꾸려면 코드를 고쳐야 해요. 8강에서 PostgreSQL로 옮겨요.")

# GET /products
o = [sec("code_route")] + H(P4, "read_products가 반환한 리스트는 JSON 배열로 와요")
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
tm = tterm(96, max(ed.top + ed.h, 244 + cvh * 6) + 50, 1728, mrows, 23, "터미널 2 · 요청")
o.append(tm.html())
i_t = next(k for k, r in enumerate(mrows) if '"soldOut":true' in r[1])
o.append(tm.box(3, i_t, '"soldOut":true', BODY))
o.append(tm.mark(3, 1, "[", RESP, 0, 0.5))
o.append(why("반환한 파이썬 값은 FastAPI가 JSON으로 바꿔요. json.dumps를 직접 쓰지 않아도 돼요.", 4))
W("code_route", o, "home 아래에 주소를 하나 더 등록해요. GET /products 요청이 오면 read_products가 실행되고, 위에서 만든 products 리스트를 반환해요. 저장한 뒤 curl localhost:8000/products를 보내면 상품 네 개가 JSON 배열로 와요. 서버를 다시 실행하지 않아도 되는 이유는 5파트에서 확인해요. 오른쪽 표는 FastAPI가 파이썬 값을 JSON으로 바꾸는 규칙이에요. 딕셔너리는 객체, 리스트는 배열, True는 true, None은 null이 돼요. FastAPI 1강에서는 이 변환을 json.dumps로 직접 했어요. 응답은 띄어쓰기 없이 한 줄로 오기 때문에 터미널 끝에서 접혀 보여요.")
