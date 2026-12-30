# Slides of FastAPI 11강, cover to part 4. Run through gen.py, which defines the helpers.

def strip(k):
    """Where we are in the five moves: chips at the top right, the current one filled."""
    names = [("models", "models.py"), ("db", "db.py"), ("products", "products.py"), ("orders", "orders.py"), ("settings", "settings.py")]
    out = []
    for i, (n, f) in enumerate(names):
        c = FC[f]
        look = f"background:{c};color:#FFFFFF;border:3px solid {c}" if i == k else (f"background:#FFFFFF;color:{c};border:3px solid {c}" if i < k else f"background:#FFFFFF;color:#6A7180;border:3px solid {LINE}")
        out.append(p(f"padding:4px 16px;border-radius:999px;{look};font-family:{MONO};font-size:20px;font-weight:700;white-space:nowrap", f"{i + 1} {n}"))
    return f'<div style="position:absolute;right:96px;top:44px;display:flex;flex-direction:row;gap:12px">' + "".join(out) + '</div>'


def step_log(name, only=None):
    """The server's lines of one step: per saved file 'changes' and 'startup complete', then the three requests."""
    rows = []
    for r in SC["step_" + name]:
        ls = r.get("server", [])
        if "saved" in r:
            rows += [l for l in ls if "WatchFiles detected" in l or "startup complete" in l]
        elif r.get("cmd", "").startswith("curl"):
            rows += [l for l in ls if "HTTP/1.1" in l]
    return rows


def log_term(name, x, y, w, order, fs=21, tid=None):
    ts = S_(x, y, w, step_log(name), fs, "서버 터미널 · uv run fastapi dev", fade(order), tid=tid)
    return ts


def tail(lines, n):
    return [f"(위 {len(lines) - n}줄은 줄였어요)"] + lines[-n:]


def big_label(x, y, w, text, color=None, order=None, size=28):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;font-size:{size}px;line-height:1.5;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 11강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">파일 나누기와<br>설정</h1>',
       f'<p style="font-size:38px;line-height:1.45;color:#BFC6D4">main.py 한 파일을 여섯으로 나눠도<br>고객이 받는 답은 그대로예요</p>']
cov.append(nbox(1050, 440, 260, 200, "main.py", "#AFC0D6", f"{len(S137)}줄", None, fill="#252C3A", subc="#C9D2E3", fs=34))
CF = [("models.py", "#F29AC6"), ("db.py", "#E0A872"), ("products.py", "#7EE787"), ("orders.py", "#F2B66D"), ("settings.py", "#C4B2FF")]
cov.append(f'<div{STAGGER(2, 110)} style="position:absolute;left:1450px;top:190px;width:340px;display:flex;flex-direction:column;gap:28px">'
           + "".join(p(f"height:116px;box-sizing:border-box;border-radius:16px;border:4px solid {c};background:#252C3A;font-family:{MONO};font-size:32px;font-weight:700;line-height:108px;text-align:center;color:{c}", f) for f, c in CF) + '</div>')
for i, (f, c) in enumerate(CF):
    cov.append(arrow(1322, 540, 1436, 248 + i * 144, c, 2, 4, 14))
W("cover", cov, f"오늘은 쇼핑몰 API의 main.py를 여러 파일로 나눠요. 9강까지 만든 main.py는 {len(S137)}줄이고, 모델과 데이터베이스 연결, 상품, 주문, 비밀번호가 한 파일에 있어요. 이 파일을 models, db, products, orders, settings로 하나씩 옮겨서 여섯 파일로 만들어요. 옮길 때마다 서버를 켠 채로 같은 curl을 보내서 고객이 받는 답이 그대로인지 확인해요. 마지막에는 코드에 적힌 비밀번호를 .env로 빼요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why it does not just move
# =====================================================================================================================
P1 = "1. 왜 파일을 나누나요"


def group_of(i):
    """The file line i (0-based) of s137's main.py moves to."""
    a = lambda t: next(k for k, l in enumerate(S137) if l.startswith(t))
    if i < a("DSN"): return "imports"
    if i < a("app = "): return "db.py"
    if i < a("def get_conn"): return "main.py"
    if i < a("class ProductIn"): return "db.py"
    if i < a('@app.get("/")'): return "models.py"
    if i < a('@app.get("/products")'): return "main.py"
    if i < a('@app.get("/orders")'): return "products.py"
    return "orders.py"


o = [sec("onefile")] + head(P1, f"9강 끝의 main.py는 {len(S137)}줄이고, 다섯 가지 일이 섞여 있어요")
px, py, pw, lh = 96, 196, 560, 6.55
o.append(f'<div style="position:absolute;left:{px}px;top:{py}px;width:{pw}px;height:{len(S137) * lh + 32:.0f}px;border-radius:14px;background:{ED_BG}"></div>')
GC = {**FC, "imports": "#8B949E"}
for i, l in enumerate(S137):
    if l.strip():
        ind = len(l) - len(l.lstrip())
        o.append(f'<div style="position:absolute;left:{px + 24 + ind * 5.5:.0f}px;top:{py + 16 + i * lh:.1f}px;width:{min(len(l.strip()) * 5.5, 500 - ind * 5.5):.0f}px;height:4px;border-radius:2px;background:{lt(GC[group_of(i)]) if group_of(i) != "imports" else "#8B949E"}"></div>')
runs = []
for i in range(len(S137)):
    g = group_of(i)
    if runs and runs[-1][0] == g:
        runs[-1][2] = i
    else:
        runs.append([g, i, i])
NAMES = {("db.py", 0): "DB 주소와 비밀번호, 열 이름", ("db.py", 1): "연결 빌려주기 get_conn", ("main.py", 0): "앱 만들기와 CORS", ("main.py", 1): "home()",
         ("models.py", 0): "모델 네 개", ("products.py", 0): "상품 함수 다섯 개", ("orders.py", 0): "주문 함수 두 개", ("imports", 0): "import 다섯 줄"}
seen = {}
for g, a, b in runs:
    k = seen.get(g, 0); seen[g] = k + 1
    while b > a and not S137[b].strip():
        b -= 1
    y = py + 16 + (a + b + 1) / 2 * lh
    o.append(p(f"position:absolute;left:{px + pw + 26}px;top:{y - 19:.0f}px;font-size:25px;line-height:38px;font-weight:700;color:{GC[g] if g != 'imports' else GRAY};white-space:nowrap", f'<span style="font-family:{MONO};font-size:22px">{a + 1}~{b + 1}</span>&#160;&#160;{NAMES[(g, k)]}'))
ln = lambda t: next(k for k, l in enumerate(S137) if t in l) + 1
o.append(big_label(1240, 220, 584, "주문 수량 한도를 5개로 줄이려면", INK, 1, 32))
o.append(table(1240, 300, 584, [("고칠 자리", 400), ("줄", 184)], [["OrderIn의 le=10", f"{ln('qty: int = Field')}줄"], ["create_order 확인", f"{ln('def create_order')}줄"]], 28, 76, attrs=fade(1), colors={(0, 1): MAG, (1, 1): OR}))
o.append(big_label(1240, 560, 584, f"두 자리 사이가 {ln('def create_order') - ln('qty: int = Field')}줄이고, 그 사이에 상품 함수가 모두 끼어 있어요.", SUB, 2, 28))
o.append(big_label(1240, 740, 584, "로그인을 붙이면 함수와 모델이 더 늘어요. 그 전에 나눠 둬요.", RC, 3, 28))
W("onefile", o, f"9강 끝의 main.py를 줄마다 막대 하나로 그렸어요. 색은 하는 일이에요. import와 데이터베이스 주소, 앱과 CORS, 연결 함수, 모델 네 개, 상품 함수 다섯 개, 주문 함수 두 개가 {len(S137)}줄에 이어져 있어요. 주문 수량 한도를 줄이려면 {ln('qty: int = Field')}번째 줄의 모델을 고치고, 주문 함수가 있는 {ln('def create_order')}번째 줄로 내려가 확인해야 해요. 그 사이에 상품 함수가 다 끼어 있어요. 둘이서 한 명은 상품, 한 명은 주문을 고쳐도 같은 파일이라 Git에서 부딪히기 쉬워요. 13강에서 로그인을 붙이면 더 길어지니 지금 나눠 둬요.")

# the first try
o = [sec("move")] + head(P1, "상품 함수 다섯 개를 그대로 잘라 products.py에 붙이면 NameError예요")
TM, TMAIN = L(CODE["try_products"]), L(CODE["try_main"])
e1 = PYED(96, 196, 1080, TM, 1, 9, 24, fname="products.py", lines=[l for l in TM[:8]] + ["    …"])
i_im = next(k for k, l in enumerate(TMAIN) if l == "import products")
e2 = PYED(1206, 196, 618, TMAIN, i_im - 1, i_im + 1, 24, lines=TMAIN[i_im - 2:i_im + 1])
o += [e1.html(), e2.html()]
o.append(e1.boxw(1, 4, "app", RED, 4))
o.append(tag(1206, e2.top + e2.h + 46, "17강에서 배운 대로 import했어요", SUB, None, 26, lead=False))
R1 = SC["try_name"][0]
tl = R1["server"]
ts = S_(96, e1.top + e1.h + 18, 1728, tail(tl, 5), 22, attrs=fade(2))
o.append(ts.html())
o.append(ts.box(2, len(ts.lines) - 1, "NameError: name 'app' is not defined", RED))
tc = T(96, ts.top + ts.h + 18, 1728, [("cmd", R1["cmd"])] + [("err", l) for l in clean(R1["out"]).split("\n") if l.startswith("curl:")], 24, attrs=fade(3))
o.append(tc.html())
W("move", o, "파이썬 프로그래밍 17강에서 파일을 나누고 import로 불러오는 법을 배웠어요. 그대로 해 봐요. 상품 함수 다섯 개를 잘라 products.py에 붙이고, 필요한 import 두 줄을 적고, main.py에는 import products를 넣었어요. 저장하자마자 서버가 다시 켜지다가 멈춰요. 서버 터미널 맨 아래가 NameError, app이라는 이름이 없다는 말이에요. 함수 위의 @app.get이 app을 쓰는데, app은 main.py에 있어요. 이 상태에서 curl을 보내면 답이 오지 않아서 10강에서 쓴 --max-time으로 3초만 기다렸어요. 오류 화면은 끝의 다섯 줄만 옮겼어요." + REALN)

o = [sec("circular")] + head(P1, "app을 main.py에서 가져오면, 두 파일이 서로를 기다려요")
CM = L(CODE["circ_products"])
e1 = PYED(96, 196, 1000, CM, 1, 8, 24, fname="products.py", lines=CM[:8])
o.append(e1.html())
o.append(e1.tint(1, 3, 1, OR, 0.22))
bx, bw = 1190, 270
o.append(nbox(bx, 236, bw, 130, "main.py", RC, "import products", None, fs=30))
o.append(nbox(bx + bw + 94, 236, bw, 130, "products.py", GR, "app이 필요해요", None, fs=30))
o.append(arrow(bx + bw + 8, 272, bx + bw + 86, 272, GR, 2, 5, 16))
o.append(arrow(bx + bw + 86, 330, bx + bw + 8, 330, RED, 3, 5, 16))
STP = [("main.py를 위에서부터 읽어요", RC), ("import products에서 멈추고 products.py를 읽어요", GR), ("products.py가 main의 app을 찾아요", RED), ("app = FastAPI()는 아직 읽지 않았어요", RED)]
for k, (t_, c) in enumerate(STP):
    yy = 400 + k * 50
    o.append(badge(bx, yy, k + 1, c, k + 1 if k < 3 else 3, 36))
    o.append(p(f"position:absolute;left:{bx + 52}px;top:{yy}px;font-size:24px;line-height:36px;color:{INK};white-space:nowrap", e(t_), fade(k + 1 if k < 3 else 3)))
cl, cl2 = SC["try_circular"][0]["server"], SC["try_circular"][1]["server"]
ts = S_(96, 616, 1728, tail(cl, 5), 21, attrs=fade(4))
o.append(ts.html())
o.append(ts.under(4, next(k for k, (_, t) in enumerate(ts.lines) if t.startswith("ImportError")), "cannot import name 'PRODUCT_COLS' from 'main'", RED))
o.append(tag(96, ts.top + ts.h + 40, "서버를 껐다 다시 켜면 까닭까지 알려 줘요", SUB, 5, 25, lead=False))
ts2 = S_(96, ts.top + ts.h + 72, 1728, [next(l for l in cl2 if l.startswith("ImportError"))], 21, attrs=fade(5))
o.append(ts2.html())
i_c = next(k for k, (_, t) in enumerate(ts2.lines) if "circular import" in t)
o.append(ts2.box(5, i_c, "circular import", RED))
W("circular", o, "그럼 products.py에서 app을 가져오면 될까요? app과 함께 필요한 이름을 모두 main에서 import했어요. 이번에는 ImportError예요. 파이썬은 main.py를 위에서부터 한 줄씩 실행해요. import products에서 멈추고 products.py를 읽으러 가는데, products.py의 첫 부분이 다시 main에서 app을 찾아요. main은 아직 import 줄에 있어서 app = FastAPI()까지 가지 못했어요. 두 파일이 서로 상대를 기다리는 거예요. 이런 모양을 circular import, 서로 불러오는 import라고 해요. 오류에는 app 대신 PRODUCT_COLS가 나와요. import 줄에서 가장 앞에 적은 이름부터 찾다가 멈춘 거예요. 저장해서 다시 켜질 때는 main.py의 이름을 바꿔 보라는 말이 붙는데, 파이썬이 짐작한 말이라 따르지 않아도 돼요. Ctrl+C로 끄고 다시 켜면 partially initialized module, 그러니까 읽다 만 파일이라면서 circular import를 까닭으로 알려 줘요. products.py가 app 없이도 경로를 적을 수 있어야 이 고리가 끊겨요. 그 도구가 4파트의 APIRouter예요. 오류 화면은 끝부분만 옮겼어요." + REALN)

# =====================================================================================================================
# Part 2: the six files and the check
# =====================================================================================================================
P2 = "2. 큰 그림"
o = [sec("six")] + head(P2, "여섯 파일로 나누고, 불러오는 방향은 한쪽으로만 쇼핑몰 해요")
BW, BH = 300, 150
XS = [96, 500, 944, 1348]
BX = {"main.py": (XS[0], 400), "products.py": (XS[1], 250), "orders.py": (XS[1], 550), "models.py": (XS[2], 250), "db.py": (XS[2], 550), "settings.py": (XS[3], 550)}
SUBT = {"main.py": "앱 · CORS · 붙이기", "products.py": "상품 함수 5개", "orders.py": "주문 함수 2개", "models.py": "모델 4개", "db.py": "열 이름 · get_conn", "settings.py": "설정 읽기"}
def edge(a, b, ord_, c):
    (x1, y1), (x2, y2) = BX[a], BX[b]
    dy1 = BH / 2 + (18 if y2 > y1 + 10 else -18 if y2 < y1 - 10 else 0)
    dy2 = BH / 2 + (-18 if y2 > y1 + 10 else 18 if y2 < y1 - 10 else 0)
    return arrow(x1 + BW + 6, y1 + dy1, x2 - 8, y2 + dy2, c, ord_, 5, 16)
for (a, b, k) in [("main.py", "products.py", 1), ("main.py", "orders.py", 1), ("products.py", "models.py", 2), ("products.py", "db.py", 2), ("orders.py", "models.py", 2), ("orders.py", "db.py", 2), ("db.py", "settings.py", 3)]:
    o.append(edge(a, b, k, FC[a]))
for f, (x, y) in BX.items():
    o.append(nbox(x, y, BW, BH, f, FC[f], SUBT[f], None, fs=32))
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{SLATE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M246,556 L246,780 L1498,780 L1498,712"/><path d="M1490,728 L1498,712 L1506,728"/></g></svg>')
o.append(label(870, 780, "main.py도 settings를 불러와요 (CORS 출처)", SLATE, 3, 22, mono=False))
o.append(nbox(1520, 250, 304, 110, ".env", PUR, "비밀번호 · Git에 안 올려요", 4, fs=30, fill="#F1EDFB"))
o.append(arrow(1600, 540, 1672, 370, PUR, 4, 4, 14, dash=True))
o.append(caption(860, "화살표는 “불러와요(import)”예요. 되돌아오는 화살표가 없으면 서로 기다릴 일도 없어요", 5, size=32))
W("six", o, "끝 모양이에요. main.py는 앱을 만들고 라우터를 붙이는 일만 남아요. 상품 함수는 products.py, 주문 함수는 orders.py로 가요. 두 파일이 같이 쓰는 모델은 models.py, 열 이름과 연결은 db.py에 둬요. 비밀번호처럼 컴퓨터마다 다른 값은 settings.py가 .env에서 읽어요. 화살표는 불러오는 방향이에요. 왼쪽에서 오른쪽으로만 가고, products.py에서 main.py로 돌아가는 화살표는 없어요. 그래서 앞에서 본 circular import가 생기지 않아요. 오른쪽에 있는 파일부터 만들면 옮기는 동안에도 불러올 파일이 늘 먼저 있어요. 그래서 models, db, products, orders, settings 순서로 옮겨요. 공식 문서는 app 폴더 안에 routers 폴더를 또 두는데, 파일이 여섯 개뿐이라 한 폴더에 둬요.")

o = [sec("check")] + head(P2, "옮기기 전에 curl 세 줄을 보내고, 받은 답을 적어 둬요")
B4 = SC["before"]
rows = []
for r in B4[1:]:
    rows += [("cmd", r["cmd"]), ("out", clean(r["out"])), ("dim", "")]
tc = T(96, 196, 1728, rows[:-1], 26, "터미널 · 고객", min_fs=24)
o.append(tc.html())
i9 = tc.find("9번 상품은 없어요"); il = tc.find("품절이에요")
o.append(tc.mark(1, i9, "9번 상품은 없어요", GR))
o.append(tag(tc.xs(i9, tc.lines[i9][1]) + 30, tc.y(i9), "상품 함수의 404", lt(GR), 1, 26))
o.append(tc.mark(2, il, "볼펜 상품은 품절이에요", OR))
o.append(tag(tc.xs(il, tc.lines[il][1]) + 30, tc.y(il), "주문 함수의 400", lt(OR), 2, 26))
ts = S_(96, tc.top + tc.h + 26, 1728, [l for r in B4[1:] for l in r["server"] if " /docs " not in l and "openapi" not in l], 26, attrs=fade(3))
o.append(ts.html())
o.append(caption(ts.top + ts.h + 34, "셋 다 표를 바꾸지 않는 요청이에요. 몇 번을 보내도 같은 답이 와야 해요", 4, size=30))
W("check", o, "코드를 옮기다 보면 무언가 빠뜨리기 쉬워요. 그래서 기준을 먼저 정해요. curl 세 줄이에요. 첫째는 상품 목록, 둘째는 없는 9번 상품, 셋째는 품절인 볼펜 주문이에요. 상품 함수와 주문 함수, 데이터베이스 연결을 모두 지나가면서도 표에는 아무것도 넣지 않아요. 그래서 몇 번을 보내도 답이 같아요. 앞으로 한 파일을 옮길 때마다 이 세 줄을 다시 보내서, 본문이 지금과 같고 서버 터미널에 200, 404, 400이 찍히는지 봐요. 이렇게 하는 일은 그대로 두고 코드의 자리와 모양만 바꾸는 일을 리팩터링이라고 해요. 매번 손으로 보내는 일은 12강에서 테스트로 바꿔요." + REALN)

# =====================================================================================================================
# Part 3: models and db
# =====================================================================================================================
P3 = "3. 모델과 연결 옮기기"
M1, M2, M3, M4 = (STEP[k]["main.py"] for k in ("models", "db", "products", "orders"))


def upto(code, needle, extra=0):
    """The number of lines from the top to the line starting with needle."""
    return next(k for k, l in enumerate(code) if l.startswith(needle)) + 1 + extra


o = [sec("models")] + head(P3, "모델 네 개를 models.py로 옮기고, main.py에서 이름으로 불러와요") + [strip(0)]
MD = END["models.py"]
e1 = PYED(96, 196, 780, MD, 1, 23, 21, fname="models.py", lines=MD[:22] + ["    …"])
n = upto(M1, "from models")
e2 = PYED(906, 196, 918, M1, 1, n, 23)
o += [e1.html(), e2.html()]
o.append(e1.tint(1, 0, 1, MAG, 0.25))
o.append(e2.tint(1, n - 1, 1, MAG, 0.25))
o.append(tag(906, e2.top + e2.h + 40, "from pydantic 줄은 models.py로 같이 갔어요", MAG, 1, 25, lead=False))
ts = log_term("models", 906, e2.top + e2.h + 84, 918, 2, 20)
o.append(ts.html())
o.append(ts.mark(3, ts.find("200"), "200", GR)); o.append(ts.mark(3, ts.find("404"), "404", GR)); o.append(ts.mark(3, ts.find("400"), "400", GR))
o.append(caption(ts.top + ts.h + 22, "서버는 저장할 때마다 다시 켜졌고, 세 줄의 답도 그대로예요", 3, GR, 26, x=906, w=918))
W("models", o, "가장 먼저 모델을 옮겨요. 모델은 다른 코드를 부르지 않아서 떼어 내기 쉬워요. models.py를 새로 만들어 ProductIn, Product, OrderIn, Order를 그대로 붙이고, 맨 위에 pydantic에서 BaseModel과 Field를 불러오는 줄을 옮겨요. main.py에서는 클래스 네 개를 지우고 from models import로 이름을 불러와요. 서버는 켠 채로 둬요. models.py를 저장할 때 한 번, main.py를 저장할 때 한 번 다시 켜져요. 그다음 curl 세 줄을 다시 보내면 200, 404, 400이 찍히고 본문도 앞 장과 같아요. from 뒤에는 .py를 뺀 파일 이름을 적어요. 이름 네 개를 다 적었는지도 봐요. OrderIn을 빼먹으면 서버는 켜지는데 주문이 422가 돼요." + REALN)

o = [sec("order")] + head(P3, "새 파일을 먼저 저장하고, main.py는 그다음에 저장해요")
TO = SC["try_order"]
ts1 = S_(96, 262, 1728, tail(TO[0]["server"], 4), 24, attrs=fade(1), title="서버 터미널 · main.py를 먼저 저장했을 때")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{RED}", "models.py가 없는데 main.py가 먼저 불러오면", ))
o.append(ts1.html())
o.append(ts1.box(1, len(ts1.lines) - 1, "ModuleNotFoundError: No module named 'models'", RED))
y2 = ts1.top + ts1.h + 44
o.append(p(f"position:absolute;left:96px;top:{y2}px;font-size:30px;font-weight:700;color:{GR}", "models.py를 저장하면 서버가 스스로 다시 켜져요", fade(2)))
ts2 = S_(96, y2 + 62, 1728, [l for l in TO[1]["server"]], 24, attrs=fade(2))
o.append(ts2.html())
o.append(ts2.mark(3, ts2.find("Application startup complete"), "Application startup complete.", GR))
o.append(caption(ts2.top + ts2.h + 36, "오류가 나도 터미널을 끄지 말고, 빠진 파일을 저장한 뒤 맨 아래 줄을 봐요", 4, size=30))
W("order", o, "저장하는 순서도 중요해요. main.py를 먼저 저장하면 아직 없는 models.py를 불러오다가 ModuleNotFoundError로 멈춰요. 새 파일을 먼저 저장하고 main.py를 나중에 저장하면 서버가 멈추는 순간이 없어요. 순서를 틀렸어도 괜찮아요. fastapi dev는 멈춘 뒤에도 파일이 바뀌는지 계속 보고 있어요. 빠진 파일을 저장하면 다시 켜지고 Application startup complete가 찍혀요. 저장한 뒤에는 서버 터미널의 맨 아래 줄을 보는 버릇을 들여요. 위 오류 화면은 끝부분만 옮겼어요." + REALN)

o = [sec("db")] + head(P3, "주소, 열 이름, get_conn은 db.py로 옮겨요") + [strip(1)]
DB1 = STEP["db"]["db.py"]
e1 = PYED(96, 190, 1728, DB1, 1, len(DB1), 21, fname="db.py")
n = upto(M2, "from models")
o.append(e1.html())
o.append(e1.boxw(1, 3, "password=cafe1234", RED, 4))
o.append(tag(e1.end(3) + 30, e1.cy(3), "5파트에서 빼요", lt(RED), 1, 24))
e2 = PYED(96, e1.top + e1.h + 18, 850, M2, 1, n, 20)
o.append(e2.html())
o.append(e2.tint(2, n - 2, 1, DB, 0.3))
ts = log_term("db", 976, e2.top, 848, 3, 20)
o.append(ts.html())
o.append(tag(976, ts.top + ts.h + 32, "세 줄의 답이 그대로예요", GR, 3, 26, lead=False))
o.append(tag(e2.end(0) + 26, e2.cy(0), "지울 때의 오류를 잡느라 아직 써요", lt(SUB), 2, 21))
W("db", o, "둘째는 db.py예요. DSN, PRODUCT_COLS와 ORDER_COLS, get_conn 함수를 옮겨요. dict_row를 불러오는 줄도 get_conn만 쓰니 같이 가요. main.py에서는 세 이름을 db에서 불러와요. DSN은 get_conn 안에서만 쓰니 main.py가 알 필요가 없어요. import psycopg는 main.py에도 남겨요. 상품을 지우는 함수가 psycopg의 ForeignKeyViolation을 잡고 있어서예요. 비밀번호는 아직 코드에 있어요. 한 번에 두 가지를 바꾸면 어디서 틀렸는지 찾기 어려우니, 자리부터 옮기고 5파트에서 빼요. 이번에도 200, 404, 400이에요." + REALN)

# =====================================================================================================================
# Part 4: routers
# =====================================================================================================================
P4 = "4. 라우터로 함수 옮기기"
o = [sec("router")] + head(P4, "APIRouter에 경로를 모아 두고, include_router로 app에 붙여요")
TN = L(CODE["tiny"])
e1 = PYED(96, 196, 1000, TN, 1, len(TN), 27, fname="hello_router.py")
o.append(e1.html())
i_r, i_d, i_i = e1.find("router = "), e1.find("@router"), e1.find("include_router")
o.append(e1.tint(1, i_r, 1, GR, 0.25))
o.append(tag(e1.end(i_r) + 30, e1.cy(i_r), "app이 없어도 만들어요", lt(GR), 1, 25))
o.append(e1.boxw(2, i_d, "router", GR, 4))
o.append(tag(e1.end(i_d) + 30, e1.cy(i_d), "@app 자리에 @router", lt(GR), 2, 25))
o.append(e1.tint(3, i_i, 1, OR, 0.25))
o.append(tag(e1.end(i_i) + 30, e1.cy(i_i), "여기서 붙어요", lt(OR), 3, 25))
c1 = crows("tiny", "curl -i"); c2 = crows("tiny_off", "curl -i")
t1 = T(1126, 196, 698, c1, 24, "터미널 · 고객", fade(3))
o.append(t1.html())
o.append(p(f"position:absolute;left:1126px;top:{t1.top + t1.h + 44}px;width:698px;font-size:27px;font-weight:700;color:{RED}", "include_router 줄을 빼면", fade(4)))
t2 = T(1126, t1.top + t1.h + 100, 698, c2, 24, "터미널 · 고객", fade(4))
o.append(t2.html())
o.append(t2.box(4, 1, "404 Not Found", RED))
o.append(why("products.py가 main.py의 app을 몰라도 경로를 적을 수 있어요. 그래서 5쪽의 고리가 끊겨요.", 5))
W("router", o, "APIRouter는 경로를 모아 두는 상자예요. 가장 작은 예제로 봐요. router를 만들고, @app.get 자리에 @router.get을 적어요. 쓰는 법은 app과 같아요. 이 상자는 app이 없어도 만들 수 있어요. 마지막에 app.include_router로 붙이면 그때 경로가 app에 들어가요. 그 줄을 빼면 함수는 있는데 app이 몰라서 404예요. products.py는 router만 만들고, app과 붙이는 일은 main.py가 해요. 그러면 products.py가 main.py를 불러올 일이 없어서 circular import가 사라져요. 이 파일은 보여 주려고 따로 만든 거라 따라 치지 않아도 돼요." + REALN)

o = [sec("prefix")] + head(P4, 'prefix="/products"는 이 상자의 모든 경로 앞에 붙어요')
MN = END["products.py"]
i_rt = next(k for k, l in enumerate(MN) if l.startswith("router"))
e1 = PYED(96, 196, 1728, MN, i_rt + 1, i_rt + 1, 34, fname="products.py")
o.append(e1.html())
o.append(e1.boxw(1, 0, 'prefix="/products"', GR, 4))
o.append(e1.under(3, 0, 'tags=["상품"]', PUR))
cols = [("9강: main.py", 640), ("11강: products.py", 640), ("실제 주소", 448)]
old = [l for l in S137 if l.startswith("@app.") and "/products" in l]
new = [l for l in MN if l.startswith("@router.")]
def paint(l, w_, c):
    return e(l).replace(e(w_), f'<span style="color:{c};font-weight:700">{e(w_)}</span>', 1)
trs = []
for a, b in zip(old, new):
    m = re.search(r'\.(\w+)\("([^"]*)"', b)
    trs.append([paint(a, "/products", GR), e(b), f'{m.group(1).upper()} <span style="color:{GR};font-weight:700">/products</span>{e(m.group(2))}'])
o.append(table(96, 340, 1728, cols, trs, 25, 88, attrs=STAGGER(2, 100), mono_cols=(0, 1, 2)))
o.append(tag(96, 890, "tags는 /docs에서 묶어 보여 줄 이름이에요 (17쪽)", PUR, 3, 28, lead=False))
o.append(why("상품 주소가 바뀌어도 prefix 한 자리만 고치면 다섯 경로가 같이 바뀌어요.", 4))
W("prefix", o, "상품 경로 다섯 개는 모두 /products로 시작해요. APIRouter를 만들 때 prefix에 /products를 적으면, 이 상자에 담긴 모든 경로 앞에 붙어요. 그래서 함수 위에는 뒷부분만 남겨요. /products는 빈 글자가 되고, /products/{product_id}는 /{product_id}가 돼요. 실제 주소는 prefix와 뒷부분을 이어 붙인 거라 9강과 같아요. prefix는 /로 시작하고 /로 끝나지 않게 적어요. tags는 주소에 영향을 주지 않고, /docs에서 묶어 보여 줄 이름이에요.")

o = [sec("slash")] + head(P4, '"" 대신 "/"를 적으면 주소가 /products/로 바뀌어요')
SL = SC["slash"]
e1 = PYED(96, 196, 849, MN, i_rt + 4, i_rt + 4, 30, fname="products.py", lines=['@router.get("/")'])
e2 = PYED(975, 196, 849, MN, i_rt + 4, i_rt + 4, 30, fname="products.py", lines=['@router.get("")'])
o += [e1.html(), e2.html()]
o.append(e1.boxw(1, 0, '"/"', RED, 4)); o.append(e2.boxw(1, 0, '""', GR, 4))
r0 = no_headers([("cmd", SL[1]["cmd"])] + kinds(clean(SL[1]["out"]).rstrip("\n")), ("location",))
t1 = T(96, e1.top + e1.h + 28, 849, [r for r in r0 if r[1] != ""], 26, "터미널 · 고객", fade(2))
B1 = row_of("before", "curl localhost:8000/products")
t2 = T(975, t1.top, 849, [("cmd", B1["cmd"]), ("out", clean(B1["out"]))], 22, "터미널 · 고객", fade(3), min_fs=20)
o += [t1.html(), t2.html()]
o.append(t1.box(2, 1, "307 Temporary Redirect", RED))
i_loc = next(k for k, (kk, t) in enumerate(t1.lines) if t.startswith("location"))
o.append(t1.under(2, i_loc, t1.lines[i_loc][1], OR))
yb = max(t1.top + t1.h, t2.top + t2.h) + 40
o.append(big_label(96, yb, 849, "상품 대신 “/products/로 다시 물어보세요”가 와요. curl은 따라가지 않아서 본문이 비어요", RED, 2, 28))
o.append(big_label(975, yb, 849, "9강과 같은 주소, 같은 답이에요", GR, 3, 28))
o.append(table(96, yb + 130, 1728, [("함수 위에 적은 것", 620), ("prefix와 이어 붙인 주소", 620), ("/products로 물으면", 488)],
               [['@router.get("/")', "/products/", "307"], ['@router.get("")', "/products", "200"]], 28, 80, attrs=fade(4), colors={(0, 1): RED, (0, 2): RED, (1, 1): GR, (1, 2): GR}, mono_cols=(0, 1, 2)))
W("slash", o, "뒷부분을 빈 글자로 적는 게 어색해서 슬래시를 넣기 쉬워요. get과 post의 경로를 모두 슬래시로 적으면 주소가 /products/로 바뀌어요. 하나만 그렇게 적으면 307 대신 405가 오기도 해요. 고객이 전처럼 /products로 물으면 서버는 307과 함께 location 헤더로 /products/에 다시 물어보라고 답해요. 브라우저는 저절로 따라가지만 curl은 따라가지 않아서 빈 화면이에요. 옮기기 전과 주소가 달라졌으니 리팩터링이 아니라 변경이에요. 주소를 그대로 두려면 큰따옴표 두 개, 빈 글자를 적어요. 왼쪽 응답은 헤더를 location만 남기고 줄였어요." + REALN)

o = [sec("menus")] + head(P4, "products.py는 위쪽 일곱 줄과 @ 다섯 줄만 새로 적어요") + [strip(2)]
heads = []
for k, l in enumerate(MN):
    if l.startswith("@router"):
        heads.append(k)
e1 = PYED(96, 196, 1000, MN, 1, 13, 25, fname="products.py", lines=MN[:12] + ["        …"])
o.append(e1.html())
o.append(e1.tint(1, 0, 7, GR, 0.18))
o.append(e1.boxw(2, e1.find("@router"), "@router", GR, 4))
o.append(big_label(1140, 210, 684, "옮기는 순서", INK, None, 30))
TODO = [("위쪽 import와 router를 적어요", GR), ("main.py의 상품 함수 다섯 개를 잘라 붙여요", INK), ("@app을 @router로 바꿔요", GR), ('경로에서 /products를 지워요', GR), ("함수 본문은 건드리지 않아요", GRAY)]
for k, (t_, c) in enumerate(TODO):
    yy = 280 + k * 76
    o.append(badge(1140, yy, k + 1, c, None, 46).replace('<p style', f'<p{rise(1 + k)}{DIM("todo")} style', 1))
    o.append(p(f"position:absolute;left:1204px;top:{yy + 3}px;width:620px;font-size:28px;line-height:40px;color:{INK};word-break:keep-all", e(t_), rise(1 + k) + DIM("todo")))
al = e1.top + e1.h + 30
o.append(table(96, al, 1728, [("함수", 380), ("9강: main.py", 674), ("11강: products.py", 674)],
               [[e(re.match(r"def (\w+)", MN[h + 1]).group(1)), e(a), e(b)] for h, a, b in zip(heads, old, new)][1:], 23, 58, attrs=fade(4), mono_cols=(0, 1, 2)))
W("menus", o, "이제 products.py를 만들어요. 맨 위에 import와 router를 적어요. 이 파일이 쓰는 것만 불러오면 돼요. PRODUCT_COLS와 get_conn은 db에서, Product와 ProductIn은 models에서 와요. 그다음 main.py에서 상품 함수 다섯 개를 잘라 붙이고, 함수 위의 @app을 @router로, 경로의 /products를 지워요. 함수 이름과 매개변수, 본문의 SQL은 한 글자도 바꾸지 않아요. VS Code에서는 products.py에서 @app을 찾아 @router로 한꺼번에 바꾸면 빨라요. 첫 함수는 위 화면에 있고, 나머지 네 개는 아래 표에 있어요. products.py를 저장해도 아직 app에 붙이지 않아서 달라지는 건 없어요.")

o = [sec("include")] + head(P4, "main.py에서 함수를 지우고, include_router 한 줄로 붙여요") + [strip(2)]
n = upto(M3, "app.include_router")
e1 = PYED(96, 196, 960, M3, 1, n, 24)
o.append(e1.html())
i_m, i_i = e1.find("import products"), e1.find("include_router")
o.append(e1.tint(1, i_m, 1, GR, 0.25))
o.append(tag(e1.end(i_m) + 30, e1.cy(i_m), "파일을 통째로 불러와요", lt(GR), 1, 24))
o.append(e1.tint(2, i_i, 1, GR, 0.25))
o.append(tag(e1.end(i_i) + 30, e1.cy(i_i), "products.py 안의 router", lt(GR), 2, 24))
ts = log_term("products", 1086, 196, 738, 3, 19)
o.append(ts.html())
A3 = [r for r in SC["step_products"] if r.get("cmd", "").startswith("curl")]
tc = T(1086, ts.top + ts.h + 24, 738, [x for r in A3[1:] for x in (("cmd", r["cmd"]), ("out", clean(r["out"])))], 20, "터미널 · 고객", fade(3), min_fs=19)
o.append(tc.html())
o.append(caption(max(tc.top + tc.h, e1.top + e1.h) + 30, "상품 함수는 products.py에서, 주문 함수는 아직 main.py에서 답해요. 답은 그대로예요", 4, size=30))
W("include", o, "main.py에서는 상품 함수 다섯 개를 지우고 두 줄을 더해요. import products로 파일을 통째로 불러오고, app.include_router에 products.router를 넘겨요. products.router는 products.py 안에 있는 router라는 뜻이에요. from products import router라고 적지 않는 까닭은 orders.py에도 router가 있어서예요. 파일 이름을 앞에 붙이면 어느 router인지 바로 보여요. psycopg를 불러오는 줄과 Product, ProductIn은 상품 함수만 썼으니 같이 지웠어요. 주문 함수는 아직 main.py에 있어요. 반만 옮긴 지금도 서버는 켜져 있고, 세 줄의 답이 그대로예요. 여기서 멈추고 내일 이어서 해도 돼요. 목록을 받는 첫 curl은 자리가 좁아 뺐고, 답은 7쪽과 같았어요." + REALN)

o = [sec("orders")] + head(P4, f"주문 함수까지 옮기면 main.py는 {len(M4)}줄이에요") + [strip(3)]
OD = END["orders.py"]
e1 = PYED(96, 196, 1000, OD, 1, 14, 22, fname="orders.py", lines=OD[:13] + ["    …"])
e2 = PYED(1120, 196, 704, M4, 1, len(M4), 21)
o += [e1.html(), e2.html()]
o.append(e1.tint(1, 0, 6, OR, 0.18))
o.append(e2.tint(2, e2.find("import products"), 2, OR, 0.2))
o.append(e2.tint(2, e2.find("include_router"), 2, OR, 0.2))
ts = log_term("orders", 96, e1.top + e1.h + 26, 1000, 3, 20)
o.append(ts.html())
o.append(tag(1120, e2.top + e2.h + 36, f"{len(S137)}줄에서 {len(M4)}줄로 줄었어요", GR, 4, 28, lead=False))
W("orders", o, f"주문도 같은 방법이에요. orders.py를 만들어 import와 router를 적고, 주문 함수 두 개를 잘라 붙여요. 주문을 받을 때 상품이 있는지, 품절인지 보느라 PRODUCT_COLS도 db에서 불러와요. main.py에는 import orders와 include_router(orders.router)를 더하고, 이제 안 쓰는 Depends, HTTPException, db와 models의 import를 지워요. main.py는 {len(S137)}줄에서 {len(M4)}줄이 됐어요. 남은 일은 앱 만들기, CORS, 라우터 붙이기, 그리고 home이에요. curl 세 줄을 보내면 이번에도 200, 404, 400이에요." + REALN)


def shot(name, crop):
    return img_uri(os.path.join(HERE, "out", name), crop)


o = [sec("docs")] + head(P4, "/docs를 열면 tags에 적은 이름으로 묶여 보여요")
DH = 750
DW = int(DH * 900 / 830)
for x, name, t_, c, od in ((96, "docs137.png", "나누기 전", GRAY, None), (976, "docs189.png", "나눈 뒤", GR, 1)):
    o.append(p(f"position:absolute;left:{x}px;top:184px;font-size:28px;font-weight:700;color:{c}", t_, fade(od) if od else ""))
    o.append(f'<div{fade(od) if od else ""} style="position:absolute;left:{x}px;top:236px;width:848px;height:{DH}px;border-radius:14px;overflow:hidden;background:#FFFFFF;border:3px solid {LINE};box-sizing:border-box"><img src="{shot(name, (30, 90, 1770, 90 + int(1740 * (DH - 6) / 842)))}" style="width:842px"></div>')
W("docs", o, "브라우저에서 localhost:8000/docs를 열어 봐요. 나누기 전에는 모든 경로가 default 한 묶음에 있었어요. 지금은 tags에 적은 상품과 주문으로 묶이고, tags가 없는 home만 default에 남아요. 경로의 수와 주소는 그대로예요. 화면은 두 서버의 /docs를 실제 Chromium으로 찍은 거예요. 프론트엔드를 맡은 팀원이 볼 문서라서, 이름은 팀이 알아볼 말로 적어요. 설명과 예시, 오류 응답을 적는 법은 34쪽부터 봐요." + REALN)
