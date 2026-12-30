# Slides of FastAPI 19강, cover to part 4. Run through gen.py, which defines the helpers.

def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


def secs(scene, i):
    """The seconds a timed line printed, in order."""
    return [float(x) for x in re.findall(r"([\d.]+)초", clean(SC[scene][i]["out"]))]


def ask_rows(scene, i):
    r = SC[scene][i]
    return [("cmd", r["cmd"])] + [("err" if "  500  " in l else "ok", l) for l in clean(r["out"]).split("\n") if l.strip()]


def rng(code, start, end=None):
    """(first, last) line numbers from the line that starts with start to the one that starts with end (or the last line)."""
    a = next(k for k, l in enumerate(code) if l.startswith(start))
    z = len(code) - 1 if end is None else next(k for k, l in enumerate(code) if k >= a and l.startswith(end))
    return a + 1, z + 1


class Line:
    """A time chart: rows of bars over a scale in seconds. x(t) is where second t is drawn."""
    def __init__(self, left, top, w, tmax, n, labw=330, rowh=92, tick=1):
        self.left, self.top, self.w, self.tmax, self.n, self.labw, self.rowh, self.tick = left, top, w, tmax, n, labw, rowh, tick
        self.h = n * rowh + 56

    def x(self, t):
        return self.left + self.labw + (self.w - self.labw) * t / self.tmax

    def y(self, i):
        return self.top + i * self.rowh

    def grid(self):
        out, t = "", 0
        while t <= self.tmax + 0.001:
            out += f'<div style="position:absolute;left:{self.x(t) - 1:.0f}px;top:{self.top - 6}px;width:2px;height:{self.n * self.rowh + 12}px;background:{LINE}"></div>'
            out += p(f"position:absolute;left:{self.x(t):.0f}px;top:{self.top + self.n * self.rowh + 14}px;transform:translateX(-50%);font-size:24px;font-weight:700;color:{SUB};white-space:nowrap", f"{t}초")
            t += self.tick
        return out

    def name(self, i, text, color=INK, attrs="", sub=None):
        s = p(f"font-size:29px;font-weight:700;color:{color};white-space:nowrap", text) + (p(f"font-size:23px;color:{SUB};white-space:nowrap", sub) if sub else "")
        return f'<div{attrs} style="position:absolute;left:{self.left}px;top:{self.y(i)}px;width:{self.labw - 20}px;height:{self.rowh - 14}px;display:flex;flex-direction:column;justify-content:center;gap:2px">{s}</div>'

    def bar(self, i, a, z, color, text="", order=None, ghost=False, delay=0, attrs="", fg="#FFFFFF", size=25):
        at = (WIPE(order) if order else "") + (DELAY(delay) if delay else "") + attrs
        look = f"background:#E2E5EB;border:2px dashed {QUEUE};color:{SUB}" if ghost else f"background:{color};color:{fg}"
        w = self.x(z) - self.x(a)
        return (f'<div{at} style="position:absolute;left:{self.x(a):.0f}px;top:{self.y(i) + 6}px;width:{w:.0f}px;height:{self.rowh - 26}px;box-sizing:border-box;border-radius:10px;{look};display:flex;align-items:center;justify-content:center">'
                + (p(f"font-size:{size}px;font-weight:700;color:inherit;white-space:nowrap", text) if text else "") + '</div>')

    def end(self, i, t, text, color, order=None, size=30):
        return p(f"position:absolute;left:{self.x(t) + 16:.0f}px;top:{self.y(i) + self.rowh / 2 - 10 - size * 0.72:.0f}px;font-size:{size}px;font-weight:900;line-height:1.45;color:{color};white-space:nowrap", text, fade(order) if order else "")


def big(x, y, w, num, unit, text, color, order=None, size=88, count=False):
    """One measured number, large, with a line under it."""
    n = p(f"font-size:{size}px;font-weight:900;line-height:1.1;color:{color};white-space:nowrap", f'{num}<span style="font-size:{size * 0.45:.0f}px">{unit}</span>', COUNT(order) if count and order else "")
    at = rise(order) if order and not count else ""
    return f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;display:flex;flex-direction:column;gap:6px">{n}' + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", text) + '</div>'


def tlines(scene):
    """pytest's screen without colors, one line each."""
    return [l.rstrip() for l in clean(SC[scene][0]["out"]).split("\n")]


def trows(ls):
    """Colors for pytest lines."""
    out = []
    for l in ls:
        k = "dim" if l.startswith("(") else "err" if l.startswith(("E ", "FAILED")) or "failed" in l else "ok" if "passed" in l or "PASSED" in l else "out"
        out.append((k, l))
    return out


def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


def load_rows(scene, i, cmd=True):
    """The rows load.py printed; the line with the answers is red when any of them is not a 200."""
    r = SC[scene][i]
    ls = clean(r["out"]).split("\n")
    return ([("cmd", r["cmd"])] if cmd else []) + [("err" if set(answers(scene, i)) - {"200"} else "ok", ls[0])] + [("out", l) for l in ls[1:]]


def answers(scene, i):
    """{"200": 1022, "500": 239, …} as load.py counted them."""
    return {a: int(n) for a, n in re.findall(r"(\w+) (\d+)번", clean(SC[scene][i]["out"]).split("\n")[0])}


def took(scene, i):
    return re.search(r"걸린 시간\s+([\d.]+)초, 1초에 (\d+)번", clean(SC[scene][i]["out"])).groups()


def srow(l):
    """A server line without the date (the notes say so): it leaves room for the rest."""
    return re.sub(r"^\d{4}-\d\d-\d\d (\d\d:\d\d:\d\d,\d{3})", r"\1", l)


def customers(x, y, w, n, color, order=None, size=26, gap=8, label=None, cols=None):
    """n small circles, wrapping at w."""
    at = STAGGER(order, 12) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:row;flex-wrap:wrap;gap:{gap}px">'
            + "".join(f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{color(k) if callable(color) else color}"></div>' for k in range(n)) + '</div>')


def card(x, y, w, h, color, title, text, order=None, fs=28, tfs=34):
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-top:8px solid {color};background:#FFFFFF;border-radius:0 0 16px 16px;padding:26px 32px;display:flex;flex-direction:column;gap:14px">'
            + p(f"font-size:{tfs}px;font-weight:900;color:{color};word-break:keep-all;line-height:1.3", title) + p(f"font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')



# =====================================================================================================================
# cover
# =====================================================================================================================
an = answers("before", 2)
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 19강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.16;color:#F6F5F1">배포 준비</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">고객 150명이 한꺼번에 와도<br>답하는 서버로 고쳐요</p>']
bad_ = round(150 * (an["500"] + an["ReadError"]) / 1500)
for t_, yy, c_ in (("고치기 전", 250, lambda k: "#E0645C" if (k * 67 + 11) % 150 < bad_ else "#4E7FE0"), ("고친 뒤", 610, "#4E7FE0")):
    cov.append(p(f"position:absolute;left:1040px;top:{yy - 58}px;font-size:28px;font-weight:700;color:#C9D2E3", t_, fade(2 if yy < 500 else 3)))
    cov.append(customers(1040, yy, 760, 150, c_, 2 if yy < 500 else 3, size=27, gap=10))
cov.append(p("position:absolute;left:1200px;top:192px;font-size:28px;font-weight:700;color:#FF8A80;white-space:nowrap", "빨간 고객은 상품을 못 봤어요", fade(2)))
W("cover", cov, f"혼자 쓸 때는 멀쩡하던 쇼핑몰 API를 인터넷에 올릴 준비를 해요. 고객 150명이 한꺼번에 상품을 열면 세 번에 한 번은 답을 못 받아요. 그림의 빨간 동그라미가 그 비율이에요. 오늘은 이 서버를 고치고, 무슨 일이 있었는지 기록을 남기고, 살아 있는지 알려 주고, 하던 일을 마치고 꺼지게 만들어요. 실제로 클라우드에 올리는 일은 클라우드 과목에서 해요. 오늘 끝나는 코드가 그 과목의 출발점이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: 150 customers
# =====================================================================================================================
P1 = "1. 고객 150명이 오자 500이 나가요"
o = [sec("crowd")] + head(P1, "50명까지는 괜찮은데, 150명이면 셋 중 하나가 실패해요")
t1 = T(96, 190, 1100, load_rows("before", 1), 27, "다른 터미널 · shop-api")
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 24, 1100, load_rows("before", 2), 27, "다른 터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(t2.box(2, 1, f"500 {an['500']}번, ReadError {an['ReadError']}번", RED))
o.append(note_box(1240, 200, 584, m("load.py", CLI) + "<br>받아서 쓰는 파일이에요. 앞의 숫자는 고객 수, 뒤는 모두 합친 요청 수예요. 답을 받으면 쉬지 않고 또 보내요", CLI, None, 28))
o.append(note_box(1240, t2.top + 4, 584, b("답을 못 받은 요청", RED) + f"<br>{an['500'] + an['ReadError']:,}번, 셋 중 하나예요. " + m("ReadError", RED) + "는 500을 보낸 뒤 서버가 끊은 연결로 또 보낸 요청이에요", RED, 2, 28))
o.append(note_box(96, t2.top + t2.h + 40, 1728, "고객이 많은 척 요청을 쏟아 보는 일을 " + b("부하 시험", OR) + "이라고 해요. " + b("내 컴퓨터에서 켠 서버에만", RED) + " 해요. 남의 서버에 하면 공격이에요.", OR, 3, 31))
W("crowd", o, f"고객 150명이 한꺼번에 오면 1,500번 가운데 {an['500'] + an['ReadError']}번이 실패해요. 50명일 때는 모두 200이라, 혼자 써 볼 때는 절대 못 보는 문제예요. Mac은 터미널마다 ulimit -n 1024를 먼저 쳐서 한꺼번에 여는 연결 수를 늘려요. load.py는 나눠 드리는 파일이에요. 첫 숫자는 고객 수, 둘째는 모두 합친 요청 수, 셋째는 주소예요. 상품 목록인 /products는 17강에서 Redis에 저장해 두고 쓰게 바꿨으니, 데이터베이스까지 가는 /products/1로 재요. ReadError는 500과 개수가 거의 같아요. 서버가 오류로 답한 뒤 그 연결을 끊어서, 같은 연결로 보낸 다음 요청이 끊긴 거예요. 부하 시험은 꼭 내 서버에만 해요. 다른 사람의 서버에 쏟아부으면 서비스를 막는 공격이 돼요." + REALN + TIMEN)

o = [sec("rundev")] + head(P1, "여러 사람이 쓸 서버는 fastapi run으로 켜요")
def pick(scene, keys):
    ls = clean(SC[scene][0]["out"]).split("\n")
    return [next(l for l in ls if k in l).rstrip() for k in keys]
d_ = pick("dev_on", ["development mode", "Server started", "Will watch", "reloader"])
r_ = pick("run_on", ["production mode", "Server started", "Started server"])
emo = lambda l: re.sub(r"^\s*(⚡️|🌐)\s*", "", l).strip()
t1 = S_(96, 200, 850, [emo(l) for l in d_], 23, "uv run fastapi dev", min_fs=18)
t2 = S_(974, 200, 850, [emo(l) for l in r_], 23, "uv run fastapi run")
o.append(t1.html()); o.append(t2.html())
o.append(t1.under(1, t1.find("127.0.0.1"), "127.0.0.1", CLI))
o.append(t2.under(1, t2.find("0.0.0.0"), "0.0.0.0", OR))
RW = [["누가 쓰나요", "코드를 고치는 나", "고객"], ["받는 주소", m("127.0.0.1", CLI) + ", 내 컴퓨터에서만", m("0.0.0.0", OR) + ", 같은 와이파이의 다른 기기도"], ["파일을 저장하면", "서버가 다시 켜져요", "그대로 돌아요. 고치면 껐다 켜요"], ["서버를 여러 개로", "안 돼요", m("--workers", SRV) + "로 돼요"]]
o.append(table(96, 500, 1728, [("", 400), ("fastapi dev", 600), ("fastapi run", 728)], RW, 29, 92, attrs=STAGGER(2, 110)))
o.append(why("지금까지 쓴 dev는 파일이 바뀌는지 계속 살펴요. 고객이 쓰는 서버에는 필요 없는 일이에요.", 3))
W("rundev", o, "앞의 부하 시험은 fastapi run으로 켠 서버에 했어요. 3강부터 쓴 fastapi dev는 만드는 사람을 위한 명령이에요. 파일을 저장하면 다시 켜지고, 내 컴퓨터에서만 열려요. fastapi run은 고객을 위한 명령이에요. 저장해도 다시 켜지지 않으니 오늘은 코드를 고칠 때마다 Ctrl+C로 끄고 다시 켜요. 주소가 0.0.0.0이면 같은 와이파이의 다른 기기에서도 들어올 수 있어요. 쇼핑몰 같은 공용 와이파이에서는 uv run fastapi run --host 127.0.0.1로 켜면 내 컴퓨터에서만 열려요. Windows나 Mac이 네트워크 허용을 물으면 거절해도 내 컴퓨터에서는 잘 돼요. 화면의 그림 문자와 일부 줄은 뺐어요." + REALN)

o = [sec("clients")] + head(P1, "데이터베이스는 한꺼번에 100명까지만 받아요")
ml = next(l for l in FACTS["many_log"] if "too many clients" in l)
t1 = S_(96, 196, 1728, [ml], 25)
o.append(t1.html())
i_ = t1.find("too many")
o.append(t1.box(1, i_, "sorry, too many clients already", RED))
rr = SC["max"][0]
t2 = T(96, t1.top + t1.h + 26, 1060, [("cmd", rr["cmd"])] + kinds(clean(rr["out"])), 26, "다른 터미널", fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find("100"), "100", OR))
o.append(note_box(1200, t2.top + 14, 624, m("max_connections", OR) + "<br>PostgreSQL이 함께 받아 주는 연결 수예요. 처음 값이 100이에요", OR, 2, 29))
o.append(note_box(1200, t2.top + 190, 624, "고객 150명의 요청이 저마다 연결을 하나씩 열어서 " + b("101번째부터 거절", RED) + "당했어요", RED, 3, 29))
yy = t2.top + t2.h + 50
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:29px;font-weight:700;color:{INK}", "고객 150명이 여는 연결", rise(3)))
o.append(customers(420, yy + 4, 1404, 150, lambda k: CONN if k < 100 else RED, 3, size=28, gap=9))
o.append(p(f"position:absolute;left:96px;top:{yy + 54}px;width:300px;font-size:26px;line-height:1.5;color:{SUB}", b("100개", CONN) + "는 받고<br>" + b("50개", RED) + "는 거절해요", fade(3)))
o.append(caption(yy + 215, "숫자를 150으로 올리면 될까요? 고객이 200명이면 또 같은 일이 생겨요", 4, size=36))
W("clients", o, "서버 터미널에 답이 있어요. 미안하지만 이미 고객이 너무 많다는 말이에요. 여기서 고객은 우리 문구 고객이 아니라 데이터베이스에 연결한 프로그램이에요. PostgreSQL이 한꺼번에 받는 연결은 처음 설정으로 100개이고, 그중 3개는 관리자 몫으로 남겨 둬요. 우리 서버는 요청마다 새로 연결하니 150명이 함께 오면 넘쳐요. 숫자를 올리는 방법도 있지만 연결 하나하나가 데이터베이스의 메모리를 써요. 고객이 늘 때마다 올릴 수는 없어서, 연결 수를 고객 수와 떼어 놓을 거예요." + REALN)

cm, qm, pm = FACTS["connect_ms"], FACTS["query_ms"], FACTS["pool_ms"]
o = [sec("each")] + head(P1, "게다가 요청마다 연결을 새로 여느라 시간을 다 써요")
D8 = F["s208/db.py"]
a_ = next(k for k, l in enumerate(D8) if l.startswith("def connect")) + 1
ed = PYED(96, 200, 860, D8, a_, len(D8), 27)
o.append(ed.html())
o.append(ed.boxw(1, ed.find("psycopg.connect"), "psycopg.connect(", RED))
o.append(note_box(1010, 214, 814, b("요청이 올 때마다", RED) + "<br>전화를 걸고, 이름과 비밀번호를 대고, 상품 한 줄을 묻고, 전화를 끊어요", RED, 1, 30))
o.append(note_box(1010, 384, 814, "8강부터 쓴 방법이에요. 짧고 읽기 쉬워서 배울 때는 좋아요", SUB, 1, 28))
x0, sc_ = 420, 1290 / (cm + 1)
for k, (nm, v, c_) in enumerate((("연결 열고 닫기", cm, RED), ("상품 한 줄 읽기", qm, SRV))):
    yy = 600 + k * 116
    o.append(p(f"position:absolute;left:96px;top:{yy + 14}px;width:310px;font-size:31px;font-weight:700;color:{c_};white-space:nowrap", nm))
    o.append(f'<div{WIPE(2)} style="position:absolute;left:{x0}px;top:{yy}px;width:{max(10, v * sc_):.0f}px;height:78px;border-radius:12px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{x0 + max(10, v * sc_) + 18:.0f}px;top:{yy + 10}px;font-size:40px;font-weight:900;color:{c_};white-space:nowrap", f"{v}ms", fade(2)))
o.append(caption(870, f"일은 {qm}ms인데 준비가 {cm:.0f}ms예요. 연결을 닫지 말고 돌려 쓰면 두 문제가 함께 풀려요", 3, size=36))
W("each", o, f"연결을 여는 일은 생각보다 비싸요. 이 컴퓨터에서 재 보니 여닫는 데 {cm}ms, 상품 한 줄을 읽는 데 {qm}ms였어요. ms는 1000분의 1초예요. 여는 동안 서로 인사하고 비밀번호를 확인하고, PostgreSQL은 연결마다 새 프로세스를 하나 켜요. 데이터베이스가 다른 컴퓨터에 있으면 오가는 시간이 더해져서 차이가 더 벌어져요. 그래서 연결을 몇 개 열어 두고 돌려 쓰면 100개를 넘지도 않고, 여는 시간도 없어져요. 50번 재서 가운데 값을 적었어요. 컴퓨터마다 달라요." + REALN)

# =====================================================================================================================
# Part 2: a pool and a turn
# =====================================================================================================================
P2 = "2. 연결을 미리 열어 돌려 쓰기"
PO = F["d/pool_only"]
o = [sec("pool")] + head(P2, "연결 열 개를 풀에 넣고, 다 쓰면 되돌려 놓아요")
u_ = SC["uv_add"][0]
t0 = T(96, 186, 900, [("cmd", u_["cmd"])], 26, "터미널 · shop-api")
o.append(t0.html())
o.append(note_box(1040, 196, 784, b("풀(pool)", CONN) + "은 미리 열어 둔 연결을 모아 둔 통이에요. 요청은 하나 꺼내 쓰고 되돌려요", CONN, None, 28))
a_, z_ = rng(PO, "SIZE", ")")
e1 = PYED(96, t0.top + t0.h + 22, 1060, PO, a_, z_, 26)
o.append(e1.html())
a2 = next(k for k, l in enumerate(PO) if l.startswith("def connect")) + 1
e2 = PYED(96, e1.top + e1.h + 18, 1060, PO, a2, a2 + 1, 26)
o.append(e2.html())
o.append(e1.lsp(1, e1.find("max_size"), 1, CONN))
o.append(e1.lsp(2, e1.find("timeout"), 1, OR))
o.append(e1.lsp(3, e1.find("check="), 1, TEAL))
o.append(e1.lsp(4, e1.find("open=False"), 1, PUR))
o.append(lspot_off(5))
o.append(e2.boxw(5, 1, "pool.connection()", CONN))
yn = e1.top + 4
for k, (t_, d_, c_) in enumerate(((m("max_size=SIZE", CONN), "많아도 열 개예요. 고객이 몇 명이든 넘지 않아요", CONN), (m("timeout=5", OR), "빈 연결을 5초 기다려도 없으면 오류를 내요", OR),
                                  (m("check=…", TEAL), "건네주기 전에 살아 있는 연결인지 확인해요", TEAL), (m("open=False", PUR), "만들기만 하고 아직 열지 않아요", PUR))):
    o.append(note_box(1200, yn + k * 118, 624, t_ + "<br>" + d_, c_, k + 1, 27))
o.append(note_box(1200, e2.top + 24, 624, "빌려주고 돌려받아요. " + m("with", SRV) + "를 쓰는 다른 코드는 그대로예요", SRV, 5, 27))
W("pool", o, "연결 풀은 미리 열어 둔 연결을 모아 둔 통이에요. 요청이 오면 하나를 꺼내 쓰고, 끝나면 닫지 않고 되돌려요. 수영장의 pool과 같은 단어이고 함께 쓰는 자원을 모아 둔 것을 가리켜요. psycopg에 pool을 붙여 다시 설치하면 psycopg_pool이 함께 와요. max_size가 최대 개수예요. kwargs의 dict_row는 전에 connect에 적던 설정을 풀에 옮긴 거예요. check는 데이터베이스가 꺼졌다 켜졌을 때 필요해요. 5파트에서 있을 때와 없을 때를 재 봐요. open=False는 만들 때 바로 열지 말라는 뜻이에요. 언제 여는지는 다음 장에서 정해요. connect 함수의 안쪽만 바꿔서, with connect() as conn을 쓰던 상품, 영수증, 출고 코드는 고칠 것이 없어요. 되돌릴 때 저장(commit)하거나 오류면 되돌리는(rollback) 약속도 전과 같아요." + REALN)

MP = F["d/main_pool"]
o = [sec("once")] + head(P2, "풀은 서버가 켜질 때 한 번 열고, 꺼질 때 닫아요")
a_ = next(k for k, l in enumerate(PO) if l.startswith("def open_pool")) + 1
e1 = PYED(96, 200, 700, PO, a_, a_ + 2, 30)
o.append(e1.html())
i_ = next(k for k, l in enumerate(MP) if l.startswith("app = FastAPI"))
e2 = PYED(840, 200, 984, MP, i_ + 1, i_ + 1, 30, fname="main.py", min_fs=20)
o.append(e2.html())
o.append(e2.boxw(1, 0, 'scope="lifespan"', PUR))
o.append(note_box(840, e2.top + e2.h + 20, 984, m("lifespan", PUR) + "은 서버가 켜져서 꺼질 때까지예요. " + m("yield", SRV) + " 앞은 켜질 때, 뒤는 꺼질 때 돌아요", PUR, 1, 28))
yy = 500
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:30px;font-weight:700;color:{INK}", "지금까지의 Depends"))
o.append(p(f"position:absolute;left:96px;top:{yy + 200}px;font-size:30px;font-weight:700;color:{PUR}", 'scope="lifespan"', fade(2)))
def lane(y, od, color, once):
    out = "" if once else f'<div style="position:absolute;left:470px;top:{y + 50}px;width:1354px;height:4px;background:{LINE}"></div>'
    for k in range(4):
        x = 620 + k * 270
        if not once:
            out += f'<div{fade(od) if od > 1 else ""} style="position:absolute;left:{x}px;top:{y}px;width:200px;height:104px;border-radius:14px;background:#FFFFFF;border:4px solid {color};box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center">' + p(f"font-size:25px;font-weight:700;color:{color}", f"요청 {k + 1}") + p(f"font-size:22px;color:{SUB}", "열기 · 닫기") + '</div>'
        else:
            out += f'<div{fade(od + 1)} style="position:absolute;left:{x}px;top:{y + 34}px;width:200px;height:60px;border-radius:12px;background:{SRV};display:flex;align-items:center;justify-content:center">' + p("font-size:25px;font-weight:700;color:#FFFFFF", f"요청 {k + 1}") + '</div>'
    return out
o.append(lane(yy - 30, 1, RED, False))
o.append(f'<div{WIPE(2)} style="position:absolute;left:470px;top:{yy + 160}px;width:1354px;height:134px;border-radius:18px;box-sizing:border-box;background:#F0ECFA;border:4px solid {PUR}"></div>')
o.append(p(f"position:absolute;left:488px;top:{yy + 198}px;font-size:24px;font-weight:700;color:{PUR};line-height:1.35", "켜질 때<br>풀 열기", fade(2)))
o.append(p(f"position:absolute;left:1704px;top:{yy + 198}px;font-size:24px;font-weight:700;color:{PUR};line-height:1.35", "꺼질 때<br>닫기", fade(2)))
o.append(lane(yy + 164, 2, SRV, True))
o.append(caption(850, "한 번 닫은 풀은 다시 열 수 없어요. 그래서 요청마다가 아니라 서버와 함께 열고 닫아요", 4, size=34))
o.append(why("의존성으로 두면 테스트에서 진짜 풀을 여는 일을 빼고 돌릴 수 있어요.", 5))
W("once", o, "풀을 요청마다 열고 닫으면 소용이 없으니, 서버가 켜질 때 한 번만 열어요. with pool은 풀을 열고 끝나면 닫아 줘요. 그 가운데의 yield에서 멈춰 있는 동안 서버가 고객을 받아요. 8강에서 본 yield 의존성과 모양이 같고, 다른 점은 scope예요. 전에는 요청 하나가 끝날 때 yield 뒤가 돌았어요. scope를 lifespan으로 적으면 서버가 켜질 때 앞부분이, 꺼질 때 뒷부분이 한 번씩 돌아요. FastAPI(dependencies=[…])에 적으면 앱 전체에 걸려요. 인터넷 예제에는 lifespan 함수를 따로 만들어 FastAPI(lifespan=…)로 넘기는 방법도 많아요. 하는 일은 같아요. psycopg의 풀은 한 번 닫으면 다시 열지 못해요. 7파트에서 그 오류를 직접 봐요.")

st = answers("pool_only", 2)
o = [sec("stuck")] + head(P2, "그런데 풀만 넣고 60명을 보내면 서버가 5초 멈춰요")
t1 = T(96, 196, 850, load_rows("pool_only", 1), 26, "다른 터미널 · 40명이 한 번씩")
t2 = T(974, 196, 850, load_rows("pool_only", 2), 26, "다른 터미널 · 60명이 한 번씩", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(2, 1, f"500 {st['500']}번", RED))
o.append(t2.box(2, 2, f"{took('pool_only', 2)[0]}초", RED))
sl_ = next(l for l in FACTS["stuck_log"] if "PoolTimeout" in l)
t3 = S_(96, t1.top + t1.h + 28, 1728, [sl_], 28, attrs=fade(3))
o.append(t3.html())
o.append(t3.under(3, 0, "after 5.00 sec", OR))
o.append(note_box(96, t3.top + t3.h + 44, 830, b("전보다 나빠졌어요", RED) + "<br>전에는 50명도 괜찮았는데, 이제 60명에서 셋 중 둘이 실패해요.", RED, 3, 31))
o.append(note_box(990, t3.top + t3.h + 44, 834, b("이상한 점", OR) + "<br>상품 한 줄은 1ms도 안 걸려요. 연결 열 개면 60명쯤은 순식간이어야 해요.", OR, 4, 31))
o.append(caption(t3.top + t3.h + 240, "느린 게 아니라 멈췄어요. 누가 누구를 기다리는지 그려 봐요", 5, size=36))
W("stuck", o, f"풀만 넣고 재 보면 뜻밖의 일이 생겨요. 40명까지는 모두 성공해요. 60명이 되면 {took('pool_only', 2)[0]}초 동안 아무 답이 없다가 {st['500']}번이 500이에요. 서버에는 5초를 기다려도 연결을 못 얻었다는 PoolTimeout이 찍혀요. 5초는 우리가 적은 timeout이에요. 이상해요. 상품 한 줄은 1000분의 1초도 안 걸리는 일이라 연결 열 개가 돌면 60명은 금방 끝나야 해요. 느린 게 아니라 멈춘 거예요. 인터넷에서 풀 코드만 베껴 넣으면 이 상태로 배포하기 쉬워요. 왜 멈추는지 다음 장에서 그림으로 봐요." + REALN + TIMEN)

o = [sec("lock")] + head(P2, "연결을 가진 고객은 일꾼이 없고, 일꾼은 연결이 없어요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:31px;font-weight:700;color:{OR}", "일꾼(스레드) 40명"))
o.append(f'<div{STAGGER(1, 14)} style="position:absolute;left:96px;top:250px;width:720px;display:flex;flex-direction:row;flex-wrap:wrap;gap:12px">'
         + "".join(f'<div style="width:61px;height:61px;border-radius:12px;background:{OR};display:flex;align-items:center;justify-content:center">' + p("font-size:21px;font-weight:700;color:#FFFFFF", "기다림") + '</div>' for _ in range(40)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:550px;width:720px;font-size:29px;line-height:1.5;color:{INK}", "모두 " + b("빈 연결", CONN) + "이 나오기를 기다리며 서 있어요", fade(1)))
o.append(p(f"position:absolute;left:1104px;top:196px;font-size:31px;font-weight:700;color:{CONN}", "연결을 받은 고객 10명", fade(2)))
o.append(f'<div{STAGGER(2, 40)} style="position:absolute;left:1104px;top:250px;width:720px;display:flex;flex-direction:row;flex-wrap:wrap;gap:16px">'
         + "".join(f'<div style="width:130px;height:92px;border-radius:14px;box-sizing:border-box;border:4px solid {CONN};background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center">' + p(f"font-size:23px;font-weight:700;color:{CONN}", f"연결 {k + 1}") + p(f"font-size:21px;color:{SUB}", "일꾼 없음") + '</div>' for k in range(10)) + '</div>')
o.append(p(f"position:absolute;left:1104px;top:470px;width:720px;font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "상품을 읽으려면 " + b("일꾼", OR) + "이 한 번 더 필요한데, 남은 일꾼이 없어요. 그래서 연결을 못 돌려줘요", fade(2)))
o.append(arrow(836, 330, 1084, 330, OR, 3, 7, 24))
o.append(p(f"position:absolute;left:826px;top:268px;width:268px;text-align:center;font-size:27px;font-weight:700;color:{OR}", "연결 주세요", fade(3)))
o.append(arrow(1084, 420, 836, 420, CONN, 3, 7, 24))
o.append(p(f"position:absolute;left:826px;top:436px;width:268px;text-align:center;font-size:27px;font-weight:700;color:{CONN}", "일꾼 주세요", fade(3)))
o.append(note_box(96, 760, 1728, "서로 가진 것을 기다리며 멈춘 상태를 " + b("교착 상태(deadlock)", RED) + "라고 해요. 5초가 지나 일꾼들이 포기해야 풀려요.", RED, 4, 32))
o.append(caption(870, "문은 40명에게 열어 두고 의자는 열 개뿐이라 생긴 일이에요. 들어올 때부터 열 명씩 받으면 돼요", 5, size=34))
W("lock", o, "일꾼과 연결이 서로를 기다리느라 멈췄어요. 15강에서 def 함수는 일꾼 스레드 40명이 나눠 맡는다고 했어요. FastAPI는 요청 하나에 일꾼을 한 번만 쓰지 않아요. 연결을 얻는 get_conn에서 한 번, 상품을 읽는 함수에서 또 한 번 일꾼을 불러요. 먼저 온 열 명이 연결을 받고 다음 일꾼을 기다리는 사이, 뒤에 온 고객들이 일꾼 40명을 모두 차지하고 연결을 기다려요. 연결은 열 명이 쥐고 있고, 그 열 명은 일꾼이 없어 돌려줄 수 없어요. 40명까지 괜찮았던 까닭은 남는 일꾼이 있어서예요. 그림은 뒤에 온 고객이 40명을 넘었을 때예요. 풀을 40으로 늘리면 이 숫자에서는 풀리지만, 연결 수를 일꾼 수에 묶어 두게 돼요.")

o = [sec("turn")] + head(P2, "연결을 얻기 전에 차례를 기다리는 줄을 세워요")
a_ = next(k for k, l in enumerate(DB_) if l.startswith("turns")) + 1
b_ = next(k for k, l in enumerate(DB_) if l.startswith("async def wait_turn")) + 1
g_ = next(k for k, l in enumerate(DB_) if l.startswith("def get_conn")) + 1
e1 = PYED(96, 190, 1080, DB_, a_, a_, 28)
e2 = PYED(96, e1.top + e1.h + 14, 1080, DB_, b_, b_ + 2, 28)
e3 = PYED(96, e2.top + e2.h + 14, 1080, DB_, g_, g_ + 2, 28)
i_ = next(k for k, l in enumerate(F["s209/products.py"]) if l.startswith('@router.get("", dep')) + 1
e4 = PYED(96, e3.top + e3.h + 14, 1080, F["s209/products.py"], i_, i_ + 1, 28, fname="products.py", min_fs=22)
for e_ in (e1, e2, e3, e4):
    o.append(e_.html())
o.append(e1.boxw(1, 0, "asyncio.Semaphore(SIZE)", OR))
o.append(e2.under(2, 1, "async with turns", CLI))
o.append(e3.boxw(3, 0, 'Depends(wait_turn, scope="function")', SRV))
o.append(e4.under(4, 0, "wait_turn", SRV))
o.append(note_box(1220, 200, 604, m("Semaphore", OR) + "<br>번호표 열 장이에요. 다 나가면 한 장이 돌아올 때까지 기다려요", OR, 1, 28))
o.append(note_box(1220, 370, 604, b("async def로 기다려요", CLI) + "<br>15강에서 본 것처럼 자리를 비켜 줘서 일꾼을 붙들지 않아요", CLI, 2, 28))
o.append(note_box(1220, 540, 604, b("번호표가 먼저예요", SRV) + "<br>" + m("get_conn", SRV) + "보다 먼저 돌아서, 열 명만 일꾼과 연결을 찾아요", SRV, 3, 28))
o.append(note_box(1220, 710, 604, b("목록은 직접 붙여요", SRV) + "<br>17강의 상품 목록은 " + m("get_conn", SRV) + " 없이 연결하니 한 줄을 더해요", SRV, 4, 28))
o.append(why("일꾼 없이 기다리면 고객 천 명이 기다려도 일꾼 40명은 남아 있어요.", 5))
W("turn", o, "연결이 열 개니까 처음부터 열 명씩만 들여보내요. asyncio.Semaphore는 번호표 통이에요. async with turns로 한 장을 받고, 블록이 끝나면 돌려줘요. 번호표가 없으면 기다리는데, async def 안에서 기다려서 일꾼을 붙들지 않아요. 이 점이 풀의 대기와 달라요. get_conn이 wait_turn에 기대게 했으니 번호표를 받은 고객만 일꾼과 연결을 찾아요. scope=function은 함수가 끝나면 답을 보내기 전에 바로 돌려준다는 뜻이에요. get_conn을 function으로 쓰는 곳이 있어서 번호표도 맞춰야 해요. 17강의 상품 목록은 저장해 둔 값이 있으면 데이터베이스에 안 가려고 connect를 직접 불러요. 그래서 데코레이터에 따로 붙여요. 이렇게 하면 저장해 둔 값이 있어도 번호표를 먼저 받아요. 평소에는 티가 안 나지만, 데이터베이스가 꺼져 줄이 길면 목록도 함께 늦어요. 번호표를 기다리는 시간에는 끝이 없어요. 풀의 5초는 번호표를 받은 뒤부터 세요. psycopg에는 풀까지 모두 await로 쓰는 AsyncConnectionPool도 있어요. 그 길로 가려면 함수를 모두 async로 바꿔야 해서 여기서는 쓰지 않아요.")

bf, af = took("before", 2), took("turn", 2)
o = [sec("fixed")] + head(P2, "150명이 와도 1,500번 모두 답하고, 연결은 열 개예요")
t1 = T(96, 196, 850, load_rows("before", 2), 24, "고치기 전")
t2 = T(974, 196, 850, load_rows("turn", 2), 24, "풀과 번호표를 넣은 뒤", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(1, 1, "200 1500번", SRV))
yy = t1.top + t1.h + 40
o.append(table(96, yy, 1728, [("고객 150명, 1,500번", 520), ("고치기 전", 604), ("고친 뒤", 604)],
               [["답을 못 받은 요청", f"{an['500'] + an['ReadError']}번", "0번"], ["1초에 답한 요청", f"{bf[1]}번", f"{af[1]}번"], ["데이터베이스 연결", "100개를 넘으려다 거절", f"{FACTS['used_one']}개"]], 30, 88, attrs=STAGGER(2, 120), colors={(0, 1): RED, (2, 1): RED, (0, 2): SRV, (1, 2): SRV, (2, 2): SRV}))
o.append(note_box(96, yy + 380, 1728, "고객은 기다리는 자리가 앞으로 옮겨졌을 뿐이에요. 모두가 데이터베이스 문을 두드리는 대신 " + b("번호표를 들고 차례로", SRV) + " 들어가요.", SRV, 3, 31))
W("fixed", o, f"같은 시험을 다시 하니 1,500번이 모두 200이에요. 1초에 답한 요청도 {bf[1]}번에서 {af[1]}번으로 늘었어요. 연결을 새로 여는 시간이 없어졌으니까요. 그동안 데이터베이스에 열린 연결은 {FACTS['used_one']}개였어요. 앞에서 멈췄던 60명 시험도 0.2초에 모두 성공해요. 실패한 요청이 있는 쪽의 1초에 몇 번은 실패한 것까지 센 숫자라, 실제 차이는 더 커요. 연결이 적으면 느릴 것 같지만, 상품을 읽는 일은 아주 짧아서 열 개로도 충분해요." + REALN + TIMEN)

# =====================================================================================================================
# Part 3: made once, shared
# =====================================================================================================================
P3 = "3. 켜질 때 한 번 만들어 같이 쓰기"
ce, cd, co = ([secs(n, i)[1] for i in (0, 1)] for n in ("client_each", "client_default", "client_one"))
DD = F["d/delivery_default"]
o = [sec("shared")] + head(P3, f"배송비 요청 도구도 같이 썼더니 {ce[1]:.1f}초가 {cd[1]:.1f}초로 늘었어요")
i_ = next(k for k, l in enumerate(DD) if l.startswith("async def read_fees"))
ed = PYED(96, 196, 1728, DD, i_, i_ + 1, 30, fname="delivery.py")
o.append(ed.html())
o.append(ed.boxw(1, 1, 'scope="lifespan"', PUR))
t1 = T(96, ed.top + ed.h + 28, 850, ask_rows("client_each", 1), 28, "15강 · 고객마다 새로 만들기", fade(1))
t2 = T(974, ed.top + ed.h + 28, 850, ask_rows("client_default", 1), 28, "서버가 하나를 만들어 같이 쓰기", fade(2))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(2, 2, f"{cd[1]:.1f}초", RED))
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, b("15강에서 미뤄 둔 일", PUR) + "<br>고객마다 " + m("AsyncClient", PUR) + "를 새로 만드느라 조금씩 늦어졌어요. 풀처럼 하나를 같이 써요.", PUR, 1, 30))
o.append(note_box(974, yy, 850, b("왜 더 느려졌을까요?", RED) + "<br>세 회사에 묻는 데는 1초면 돼요. 누군가 또 줄을 서고 있어요.", RED, 3, 30))
o.append(caption(yy + 210, "같이 쓰는 도구에는 늘 정해진 개수가 있어요. 그 숫자를 찾아봐요", 4, size=36))
W("shared", o, f"풀에서 배운 방법을 배송비에도 써 봤는데 오히려 느려졌어요. 15강에서는 고객마다 요청 도구를 새로 만들었어요. 하나 만드는 데 드는 시간이 쌓여서 100명이면 {ce[1]:.1f}초였어요. 그래서 15강 끝에 하나를 같이 쓰는 방법을 19강에서 배운다고 적어 두었어요. Depends에 scope를 lifespan으로 적으면 서버가 켜질 때 하나만 만들어요. 그런데 결과는 {cd[1]:.1f}초예요. 50명일 때도 {ce[0]:.1f}초에서 {cd[0]:.1f}초로 늘었어요. 재 보지 않았다면 빨라졌다고 믿었을 거예요. 배송비 서버는 15강의 fee_server.py이고 회사마다 1초 뒤에 답해요." + REALN + TIMEN)

o = [sec("limits")] + head(P3, "요청 도구에도 정해진 개수가 있어요. 처음 값은 100이에요")
i_ = next(k for k, l in enumerate(DLV) if l.startswith("async def get_client")) + 1
ed = PYED(96, 190, 1000, DLV, i_, i_ + 5, 27, fname="delivery.py")
o.append(ed.html())
o.append(ed.boxw(3, ed.find("Limits"), "max_connections=300", SRV))
o.append(note_box(1140, 204, 684, b("고객 100명 × 세 회사 = 300번") + "<br>한꺼번에 묻는데 자리가 100개면 세 번에 나눠 가요. 1초씩 세 번이라 3초예요", RED, 1, 29))
o.append(note_box(1140, 376, 684, m("limits=limits", SRV) + "<br>한꺼번에 여는 연결 수를 우리 고객 수에 맞춰요", SRV, 3, 29))
L = Line(96, ed.top + ed.h + 60, 1660, 3.5, 2, labw=330, rowh=130)
o.append(L.grid())
o.append(L.name(0, "자리 100개", RED, sub="처음 값"))
for k in range(3):
    o.append(L.bar(0, k * 1.0, k + 0.98, ("#C97070", "#B85050", RED)[k], f"{k * 100 + 1}~{(k + 1) * 100}번째", 2, delay=k * 400))
o.append(L.end(0, 3, f"{cd[1]:.1f}초", RED, 2, size=36))
o.append(L.name(1, "자리 300개", SRV, sub="우리가 정한 값"))
o.append(L.bar(1, 0, 1, SRV, "300번 모두", 3))
o.append(L.end(1, 1.05, f"{co[1]:.1f}초", SRV, 3, size=36))
o.append(why("숫자를 코드에 적어 두면, 고객이 늘었을 때 무엇을 바꿔야 할지 보여요.", 4))
W("limits", o, "httpx2의 요청 도구도 속에 연결 풀을 갖고 있어요. 한꺼번에 여는 연결은 처음 값이 100개예요. 고객마다 새로 만들 때는 저마다 100개씩이라 모자랄 일이 없었어요. 하나를 같이 쓰니 고객 100명의 300번이 자리 100개를 나눠 써야 해요. 1초짜리 일이 세 번에 나뉘어 3초예요. 고객이 200명이면 자리를 2초 기다리다 포기하는 요청이 생겨서, 따로 재 보니 절반이 빈 목록을 받았어요. 100명일 때도 셋째 묶음은 2초쯤 기다려서 아슬아슬해요. 답은 200인데 빈 목록을 받은 고객이 섞일 때도 있었어요. Limits에 max_connections를 300으로 적으니 한 번에 끝나요. 300은 우리 고객 100명을 기준으로 고른 숫자예요. 실제로는 배송 회사가 허락한 횟수를 먼저 확인해요. 회사가 한꺼번에 50개까지만 받아 준다면 50으로 적는 편이 맞아요. 그러면 고객은 조금 기다리지만 회사에서 막히지는 않아요. 막대는 자리 수로 계산해 그린 설명 그림이고, 오른쪽 초는 잰 값이에요." + TIMEN)

o = [sec("three_ways")] + head(P3, "자리까지 맞추니 100명이 물어도 1초대예요")
o.append(table(96, 200, 1728, [("요청 도구를 만드는 방법", 760), ("고객 50명", 484), ("고객 100명", 484)],
               [["고객마다 새로 만들기 (15강)", f"{ce[0]:.1f}초", f"{ce[1]:.1f}초"], ["하나를 같이 쓰기, 자리 100개", f"{cd[0]:.1f}초", f"{cd[1]:.1f}초"], ["하나를 같이 쓰기, 자리 300개", f"{co[0]:.1f}초", f"{co[1]:.1f}초"]], 34, 104, attrs=STAGGER(1, 150), colors={(1, 1): RED, (1, 2): RED, (2, 1): SRV, (2, 2): SRV}))
o.append(p(f"position:absolute;left:96px;top:620px;font-size:27px;color:{SUB}", "가장 늦은 고객이 답을 받은 시간"))
o.append(card(96, 690, 844, 190, CONN, "오늘 같이 쓰게 된 것 두 가지", "데이터베이스 연결 열 개, 배송 회사에 묻는 요청 도구 하나", 2))
o.append(card(980, 690, 844, 190, OR, "같이 쓰면 꼭 볼 것 두 가지", "몇 개까지인가요? 모자라면 누가, 얼마나 기다리나요?", 3))
W("three_ways", o, f"세 방법을 나란히 놓았어요. 하나를 같이 쓰고 자리를 맞춘 마지막 줄이 가장 빨라요. 100명이 물어도 {co[1]:.1f}초예요. 가운데 줄처럼 같이 쓰기만 하면 고객이 늘수록 느려져요. 데이터베이스 풀과 똑같은 이야기예요. 무언가를 같이 쓰게 만들면 두 가지를 물어요. 몇 개까지인가요? 모자라면 누가 얼마나 기다리나요? 데이터베이스 쪽은 열 개이고 번호표로 기다려요. 이 기다림에는 끝이 없어요. 데이터베이스가 꺼지면 열 명씩 5초를 쓰니, 60번째 고객은 30초 뒤에 500을 받아요. 실제 서비스에서는 이 줄에도 시간 제한을 둬요. 배송비 쪽은 300개이고, 넘으면 요청 도구 안에서 2초까지 기다리다 포기해요. timeout=2가 자리를 기다리는 시간에도 적용되거든요." + TIMEN)

o = [sec("oldtests")] + head(P3, "그대로 테스트하면 46개 중 2개만 통과해요")
t1 = T(96, 196, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)")] + [("err", tlines("t_old")[-1].strip("= "))], 28, "다른 터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(1, 2, "2 passed, 44 errors", RED))
pc = re.sub(r"^E\s+", "", next(l for l in tlines("t_old") if "PoolClosed" in l and l.startswith("E ")))
t2 = S_(96, t1.top + t1.h + 28, 1728, [pc], 26, "오류의 마지막 줄", fade(2), min_fs=24)
o.append(t2.html())
o.append(t2.under(2, 0, "cannot be reused", RED))
o.append(note_box(96, t2.top + t2.h + 40, 1728, b("테스트마다 서버를 켜고 꺼요", RED) + "<br>16강부터 " + m("with TestClient(app)", RED) + "으로 열었어요. 테스트가 끝날 때마다 서버가 꺼지고 풀도 닫혀요.", RED, 3, 31))
o.append(note_box(96, t2.top + t2.h + 200, 1728, b("풀은 한 번 닫히면 다시 열 수 없어요", SRV) + "<br>첫 테스트가 풀을 닫아서 둘째 테스트부터 빌릴 연결이 없어요.", SRV, 4, 31))
W("oldtests", o, "코드를 고쳤으니 테스트도 돌려 봐요. 46개 가운데 둘만 통과해요. 놀랄 만한 숫자지만 이유는 하나예요. 16강에서 conftest.py의 TestClient를 with로 열게 바꿨어요. with로 열면 서버가 켜지고, 블록이 끝나면 꺼져요. 지금까지는 켜질 때 할 일이 없어서 표가 안 났어요. 이제는 켜질 때 풀을 열고 꺼질 때 닫아요. 풀은 한 번 닫히면 다시 열 수 없는 물건이라, 첫 테스트가 끝나면 나머지는 빈손이에요. 통과한 둘 가운데 하나는 처음 돈 테스트이고, 하나는 서버를 안 쓰는 계산 테스트예요." + TESTN)

o = [sec("newtests")] + head(P3, "테스트에서는 진짜 풀을 열지 않고, 가짜는 켜기 전에 끼워요")
a_ = next(k for k, l in enumerate(CONF) if "dependency_overrides[get_conn]" in l) + 1
c1 = PYED(96, 190, 1080, CONF, a_, a_ + 1, 27, fname="conftest.py")
TD = F["s209/test_delivery.py"]
z_ = next(k for k, l in enumerate(TD) if "app.dependency_overrides = {" in l) + 1
c2 = PYED(96, c1.top + c1.h + 16, 1080, TD, z_, z_ + 2, 27, fname="test_delivery.py")
o.append(c1.html()); o.append(c2.html())
o.append(c1.boxw(1, 1, "app.dependency_overrides[open_pool] = lambda: None", PUR))
o.append(c2.boxw(2, 1, "with", SRV))
o.append(note_box(1220, 200, 604, b("풀을 여는 일만 빼요", PUR) + "<br>테스트는 12강부터 쓴 " + m("shop_test", DB) + " 연결 하나를 빌려 써요", PUR, 1, 28))
o.append(note_box(1220, 380, 604, b("가짜 요청 도구는 with보다 먼저", SRV) + "<br>켜질 때 만드는 것이라, 켠 다음에 바꾸면 늦어요", SRV, 2, 28))
lt_ = tlines("t_late")
fl = next(l for l in lt_ if l.startswith("FAILED"))
t1 = T(96, c2.top + c2.h + 24, 1728, [("cmd", SC["t_late"][0]["cmd"]), ("err", fl), ("err", lt_[-1])], 26, "conftest.py만 고치고 배송비 테스트를 돌리면", fade(3))
o.append(t1.html())
o.append(t1.under(3, 1, "assert [] == [3500, 3000, 2500]", RED))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]), 26, "둘 다 고친 뒤", fade(4))
o.append(t2.html())
W("newtests", o, "고칠 곳은 둘이에요. 첫째는 conftest.py에서 open_pool을 아무 일도 안 하는 함수로 바꾸는 거예요. 테스트는 진짜 풀이 필요 없어요. 12강부터 shop_test에 연결 하나를 열고, 끝나면 되돌리는 방법을 써 왔으니까요. 둘째는 배송비 테스트예요. 요청 도구도 이제 켜질 때 한 번 만들어요. 서버를 켠 다음에 가짜로 바꾸면 이미 만든 진짜 도구를 계속 써요. 그래서 배송비 서버가 꺼진 컴퓨터에서는 빈 목록이 와요. 가짜를 먼저 끼우고 with로 켜야 해서, conftest의 client를 쓰지 않고 테스트 안에서 직접 열어요. 고친 conftest.py와 테스트 파일은 나눠 드려요. 48개에는 4파트와 5파트에서 만들 기록과 상태 확인의 테스트 두 개가 들어 있어요." + TESTN)

# =====================================================================================================================
# Part 4: logs
# =====================================================================================================================
P4 = "4. 서버에 기록 남기기"
lg = SC["log"]
o = [sec("line")] + head(P4, "고객이 느렸다고 할 때, 지금 기록으로는 알 수 없어요")
s0 = lg[0]["server"]
acc = re.sub(r"^\s*▕\s*", "INFO  ", s0[1])
t1 = S_(96, 200, 1728, [acc], 30, "서버 터미널 · 지금까지 보던 한 줄")
o.append(t1.html())
t2 = S_(96, t1.top + t1.h + 130, 1728, [s0[0]], 30, "서버 터미널 · 우리가 더할 한 줄", fade(1))
o.append(t2.html())
o.append(caption(t1.top + t1.h + 40, "언제였는지, 얼마나 걸렸는지, 어느 요청이었는지가 없어요", None, SUB, 30))
ln = s0[0]
num = re.search(r"INFO (\w{8})", ln).group(1)
ms = re.search(r"(\d+ms)$", ln).group(1)
PTS = [(ln[:23], "언제", CLI, "느렸다는 시각 근처를 찾아요"), (num, "번호", PUR, "요청 하나에 하나. 고객에게도 알려 줘요"), ("127.0.0.1", "누가", TEAL, "요청을 보낸 주소"), ("GET /products/1 200", "무엇을", SRV, "방법, 주소, 결과"), (ms, "얼마나", OR, "답을 시작할 때까지 걸린 시간")]
for k, (w_, nm, c_, d_) in enumerate(PTS):
    o.append(t2.under(2, 0, w_, c_))
    x_ = 96 + k * 349
    o.append(f'<div{rise(2)} style="position:absolute;left:{x_}px;top:{t2.top + t2.h + 60}px;width:332px;height:230px;box-sizing:border-box;border-top:8px solid {c_};background:#FFFFFF;border-radius:0 0 14px 14px;padding:24px 24px;display:flex;flex-direction:column;gap:12px">' + p(f"font-size:36px;font-weight:900;color:{c_}", nm) + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", d_) + '</div>')
W("line", o, "어제 저녁에 상품이 안 떴다는 고객이 있어요. 지금 서버가 남기는 줄에는 주소와 상태 코드만 있어요. 언제였는지, 얼마나 걸렸는지 알 수 없고, 같은 줄이 수백 개라 어느 것이 그 고객인지도 몰라요. 그래서 요청마다 한 줄을 더 남겨요. 시각, 번호, 고객 주소, 무엇을 했는지, 걸린 시간이에요. 번호는 요청마다 새로 만드는 여덟 글자예요. 원래 줄은 uvicorn이 쓰는 기록이고 끄지 않고 그대로 둬요. 켜 둬도 해롭지 않고, 우리 줄이 빠졌을 때 견줘 볼 수 있어요. 한 요청에 두 줄이 보이는 까닭이에요. 윗줄은 왼쪽 표시를 조금 줄여 옮겼어요." + REALN)

o = [sec("logs")] + head(P4, "요청이 지나가는 문에서 시간을 재고 한 줄을 적어요")
ed = PYED(96, 180, 1130, LOGS, 1, len(LOGS), 21, fname="logs.py", min_fs=17, lh=1.36)
o.append(ed.html())
o.append(ed.lsp(1, ed.find("logging.basicConfig"), 3, CLI))
o.append(ed.lsp(2, ed.find("number = "), 2, PUR))
o.append(ed.lsp(3, ed.find("response = await call_next"), 1, SRV))
o.append(ed.lsp(4, ed.find("except Exception"), 4, RED))
o.append(ed.lsp(5, ed.find("ms = "), 7, OR))
o.append(lspot_off(6))
NT = [(m("logging", CLI), "파이썬에 들어 있는 기록 도구예요. 시각과 등급을 앞에 붙여요", CLI), (b("httpx2는 조용히", CLI), "요청마다 남기는 줄이 많아서 경고부터만 받아요", CLI), (b("번호와 시작 시각", PUR), "요청 하나에 하나씩 만들어요", PUR), (m("call_next(request)", SRV), "여기서 우리 함수가 돌고 답이 나와요", SRV),
      (b("잡지 못한 오류", RED), "자세한 내용은 서버에, 번호는 고객에게", RED), (b("한 줄 적기", OR), "답에도 " + m("X-Request-ID", OR) + "로 번호를 붙여요", OR)]
for k, (t_, d_, c_) in enumerate(NT):
    o.append(note_box(1262, 184 + k * 130, 562, t_ + "<br>" + d_, c_, [1, 1, 2, 3, 4, 5][k], 25))
o.append(why("print와 달리 시각과 등급이 붙고, 등급별로 줄이거나 늘릴 수 있어요.", 6))
W("logs", o, "logs.py는 요청이 들어오고 나가는 문에 서 있는 함수예요. 9강에서 미들웨어를 모든 요청이 지나가는 문이라고 했어요. 이번에는 우리가 하나 만들어요. logging은 파이썬에 들어 있는 기록 도구예요. info는 평소 일, warning은 살펴볼 일, exception은 오류와 그 과정까지 적어요. call_next를 부르면 우리 함수가 돌고 답이 돌아와요. 앞뒤로 시계를 봐서 걸린 시간을 재요. 출고 화면처럼 이어지는 답은 시작할 때까지만 재요. 대화방은 보통 요청이 아니라 WebSocket이라 이 문을 지나지 않아요. 우리가 미리 잡지 못한 오류는 여기까지 올라와요. 과정은 서버에만 적고, 고객에게는 번호를 줘요. HTTPException으로 보낸 404 같은 답은 오류가 아니라서 그대로 지나가요. httpx2는 요청을 보낼 때마다 한 줄씩 적는데, 배송비 한 번에 세 줄이라 줄였어요. 비밀번호나 토큰, 요청의 본문은 적지 않아요. 기록은 여러 사람이 보고 오래 남아요.")

o = [sec("order")] + head(P4, "문을 다는 순서도 있어요. 나중에 단 문이 바깥이에요")
i_ = next(k for k, l in enumerate(MAIN) if l.startswith('app.middleware')) + 1
ed = PYED(96, 190, 800, MAIN, i_, i_ + 7, 25, fname="main.py")
o.append(ed.html())
o.append(ed.boxw(1, 0, 'app.middleware("http")(write_log)', PUR))
o.append(ed.under(1, 2, "add_middleware", CLI))
bx = [(980, 200, 844, 330, CLI, "CORSMiddleware", "다른 출처의 화면이 읽게 허락"), (1050, 290, 704, 210, PUR, "write_log", "기록, 500 답 만들기"), (1130, 380, 544, 90, SRV, "우리 함수", None)]
for x_, y_, w_, h_, c_, n_, d_ in bx:
    o.append(f'<div{fade(1)} style="position:absolute;left:{x_}px;top:{y_}px;width:{w_}px;height:{h_}px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_ + 26}px;top:{y_ + 22}px;font-size:26px;font-weight:700;color:{c_};white-space:nowrap", n_ + (f'<span style="font-weight:400;color:{SUB}"> · {d_}</span>' if d_ else ""), fade(1)))
eo, ei = SC["e_outside"][0], SC["e500"][0]
def hd(r):
    ls = [l for l in clean(r["out"]).split("\n")]
    return [("err", ls[0])] + [("hdr", l) for l in ls if l.lower().startswith("access-control")] + [("out", ls[-1])]
t1 = T(96, ed.top + ed.h + 28, 850, hd(ei), 25, "기록이 안쪽 · 화면이 번호를 읽어요", fade(2))
t2 = T(974, ed.top + ed.h + 28, 850, hd(eo), 25, "기록이 바깥쪽 · 허락 표시가 없어요", fade(3))
o.append(t1.html()); o.append(t2.html())
o.append(t1.mark(2, 1, "access-control-allow-origin", SRV))
o.append(note_box(96, t1.top + t1.h + 40, 1728, "기록을 " + m("add_middleware", CLI) + "보다 아래에 달면 500 답이 허락 문을 거치지 않아요. 브라우저가 답을 막아서 고객은 " + b("문의 번호를 못 봐요", RED) + ".", RED, 3, 30))
W("order", o, "main.py에 문을 다는 순서가 중요해요. 나중에 단 것이 바깥이에요. 기록을 먼저 달고 CORS를 나중에 달아서, 요청은 CORS, 기록, 우리 함수 순서로 들어가고 답은 거꾸로 나와요. 500 답은 기록 문에서 만들어요. 이 답이 CORS 문을 지나 나가야 허락 표시가 붙어요. 오른쪽은 순서를 바꿔 본 결과예요. 답의 내용은 같지만 access-control-allow-origin이 없어요. 9강에서 본 것처럼 브라우저는 이 표시가 없으면 화면에 답을 넘겨주지 않아요. 그러면 문의 번호를 만들어도 고객은 CORS 오류만 만나요. 두 요청 모두 데이터베이스를 끄고, 화면 주소를 Origin 헤더로 붙여 보냈어요. 다른 헤더는 줄였어요." + REALN)

o = [sec("warn")] + head(P4, "빈 배송비 뒤에 무슨 일이 있었는지 이제 남아요")
fe = lg[2]
t1 = T(96, 196, 1728, [("cmd", fe["cmd"]), ("out", clean(fe["out"]))], 28, "다른 터미널 · 배송비 서버를 끈 채로")
o.append(t1.html())
i_ = next(k for k, l in enumerate(DLV) if l.strip().startswith("except httpx2")) + 1
ed = PYED(96, t1.top + t1.h + 24, 1728, DLV, i_, i_ + 2, 27, fname="delivery.py", attrs=fade(1))
o.append(ed.html())
o.append(ed.boxw(1, 1, "log.warning", OR))
t2 = S_(96, ed.top + ed.h + 24, 1728, [srow(l) for l in fe["server"][:4]], 27, "서버 터미널", fade(2))
o.append(t2.html())
for k in range(3):
    o.append(t2.under(2, k, ("/quick", "/town", "/dawn")[k], RED))
o.append(note_box(96, t2.top + t2.h + 40, 1728, "고객에게는 여전히 200과 빈 목록이에요. 서버에는 " + b("어느 회사가, 왜", OR) + " 빠졌는지 남아요. 15강에서 미뤄 둔 일을 끝냈어요.", OR, 3, 31))
W("warn", o, "15강에서 배송 회사가 꺼지면 빈 목록으로 답하게 했어요. 서버가 깨지지 않는 것은 좋은데, 어느 회사가 며칠째 빠져 있어도 아무도 몰랐어요. except에서 조용히 None을 돌려주기 전에 한 줄을 남겨요. 17강에서 Redis가 꺼져도 조용히 넘어쇼핑몰 한 cache.py의 네 곳에도 똑같이 한 줄씩 적어요. warning은 서비스는 돌지만 살펴볼 일이라는 등급이에요. 등급이 있으니 나중에 warning만 골라 볼 수 있어요. ConnectError는 상대 서버가 꺼졌다는 뜻이고, 늦으면 ReadTimeout이 찍혀요. 문장 뒤에 값을 쉼표로 넘기는 것은 logging의 방식이에요. %s 자리에 차례로 들어가고, %r은 오류의 이름까지 보여 줘요. 시각에서 날짜는 줄였어요." + REALN)

e5 = SC["e500"][0]
n5 = re.search(r"문의 번호 (\w{8})", clean(e5["out"])).group(1)
o = [sec("inquiry")] + head(P4, "고객은 번호를 보고, 자세한 오류는 서버에만 남겨요")
t1 = T(96, 196, 1728, [("cmd", "curl localhost:8000/products/1"), ("err", clean(e5["out"]).split("\n")[-1])], 28, "다른 터미널 · 데이터베이스를 잠깐 끈 채로")
o.append(t1.html())
o.append(t1.box(1, 1, n5, PUR))
sl = [srow(l) for l in e5["server"]]
ie = next(k for k, l in enumerate(sl) if " ERROR " in l and n5 in l)
ip = max(k for k, l in enumerate(sl) if l.startswith("psycopg_pool.PoolTimeout"))
il = next(k for k, l in enumerate(sl) if n5 in l and " INFO " in l)
t2 = S_(96, t1.top + t1.h + 26, 1728, [sl[ie], sl[ie + 1], f"(중간 {ip - ie - 2}줄은 줄였어요)", sl[ip], sl[il]], 27, "서버 터미널", fade(2))
o.append(t2.html())
o.append(t2.box(2, 0, n5, PUR)); o.append(t2.box(2, 4, n5, PUR))
o.append(t2.under(3, 3, "PoolTimeout", RED))
yy = t2.top + t2.h + 44
o.append(note_box(96, yy, 830, b("고객이 알려 주는 것", PUR) + f"<br>\"상품이 안 떠요. {n5}래요.\" 이 번호로 서버 기록을 찾으면 바로 그 줄이에요.", PUR, 3, 30))
o.append(note_box(990, yy, 834, b("고객에게 안 보이는 것", RED) + "<br>파일 이름, SQL, 데이터베이스 주소. 나쁜 뜻을 가진 사람에게는 길 안내예요.", RED, 4, 30))
o.append(caption(yy + 190, "기록은 화면에 찍어 두면 돼요. 클라우드가 모아서 검색하게 해 줘요", 5, SUB, 30))
W("inquiry", o, "우리가 예상하지 못한 오류가 나면 고객은 번호를 받고, 서버에는 같은 번호로 과정이 남아요. 데이터베이스를 잠깐 끄고 상품을 열어 봤어요. 전에는 Internal Server Error라는 글자뿐이었어요. 이제는 문의 번호가 보이고, 그 번호로 서버 기록을 찾으면 PoolTimeout이라고 적혀 있어요. 연결을 5초 동안 못 얻었다는 뜻이에요. 과정 전체를 고객에게 보여 주면 편할 것 같지만, 파일 이름이나 데이터베이스 주소가 드러나요. 서버를 노리는 사람에게 도움이 돼요. 기록을 파일로 따로 저장하는 코드는 넣지 않았어요. Docker와 클라우드는 프로그램이 화면에 찍은 줄을 모아 두거든요. 데이터베이스가 꺼진 동안에는 풀이 다시 연결해 보며 남기는 경고도 많이 찍혀요. 그 줄과 시각의 날짜는 뺐어요." + REALN)
