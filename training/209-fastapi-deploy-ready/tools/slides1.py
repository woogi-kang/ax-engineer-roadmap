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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">고객 150명이 동시에 요청해도<br>모두 응답하는 서버 만들기</p>']
bad_ = round(150 * (an["500"] + an["ReadError"]) / 1500)
for t_, yy, c_ in (("고치기 전", 250, lambda k: "#E0645C" if (k * 67 + 11) % 150 < bad_ else "#4E7FE0"), ("고친 뒤", 610, "#4E7FE0")):
    cov.append(p(f"position:absolute;left:1040px;top:{yy - 58}px;font-size:28px;font-weight:700;color:#C9D2E3", t_, fade(2 if yy < 500 else 3)))
    cov.append(customers(1040, yy, 760, 150, c_, 2 if yy < 500 else 3, size=27, gap=10))
cov.append(p("position:absolute;left:1200px;top:192px;font-size:28px;font-weight:700;color:#FF8A80;white-space:nowrap", "빨간색은 응답을 받지 못한 고객", fade(2)))
W("cover", cov, f"혼자 쓸 때는 문제가 없던 쇼핑몰 API를 인터넷에 올릴 수 있게 준비해요. 고객 150명이 동시에 상품을 조회하면 요청 세 번 중 한 번이 실패해요. 그림의 빨간 동그라미가 그 비율이에요. 이 문제부터 고치고, 요청마다 로그를 남기고, 서버의 상태를 알려 주는 주소를 만들고, 처리 중인 요청을 마친 뒤 종료되는지 확인해요. 실제로 클라우드에 올리는 일은 클라우드 과목에서 해요. 그 과목에서 배우는 방법은 오늘 완성한 코드에도 쓸 수 있어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: 150 customers
# =====================================================================================================================
P1 = "1. 150명이 동시에 요청하면 나는 오류"
o = [sec("crowd")] + head(P1, "50명은 모두 성공하지만, 150명이면 셋 중 하나가 실패해요")
t1 = T(96, 190, 1100, load_rows("before", 1), 27, "2번 터미널 · shop-api")
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 24, 1100, load_rows("before", 2), 27, "2번 터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(t2.box(2, 1, f"500 {an['500']}번, ReadError {an['ReadError']}번", RED))
o.append(note_box(1240, 200, 584, m("load.py", CLI) + "<br>내려받아 쓰는 파일이에요. 첫 숫자는 고객 수, 다음은 전체 요청 수예요. 응답을 받으면 바로 다음 요청을 보내요", CLI, None, 28))
o.append(note_box(1240, t2.top + 4, 584, b("실패한 요청", RED) + f"<br>{an['500'] + an['ReadError']:,}번, 셋 중 하나예요. " + m("ReadError", RED) + "는 500 뒤에 끊긴 연결로 다시 요청하면 나요", RED, 2, 28))
o.append(note_box(96, t2.top + t2.h + 40, 1728, "요청을 한꺼번에 많이 보내 보는 일을 " + b("부하 테스트", OR) + "라고 해요. " + b("내 컴퓨터에서 실행한 서버에만", RED) + " 하세요. 다른 사람의 서버에 하면 공격이에요.", OR, 3, 31))
W("crowd", o, f"고객 150명이 동시에 요청하면 1,500번 가운데 {an['500'] + an['ReadError']}번이 실패해요. 50명일 때는 모두 200이라서 혼자 테스트할 때는 발견하지 못해요. 1번 터미널에서 서버를 실행하고 2번에서 요청을 보내요. Mac은 터미널마다 ulimit -n 1024를 먼저 실행해서 동시에 열 수 있는 연결 수를 늘려요. load.py는 나눠 드리는 파일이고, 뒤에 고객 수, 전체 요청 수, 주소를 차례로 적어요. 상품 목록인 /products는 17강에서 Redis에 저장하게 바꿨기 때문에, 매번 데이터베이스를 조회하는 /products/1로 재요. ReadError의 횟수는 500과 비슷해요. 서버가 500으로 응답한 뒤 연결을 끊는데, 같은 연결로 다음 요청을 보내서 실패한 거예요. 다른 사람의 서버에 부하 테스트를 하면 서비스를 방해하는 공격이 되니, 내 컴퓨터에서 실행한 서버에만 하세요." + REALN + TIMEN)

o = [sec("rundev")] + head(P1, "배포할 서버는 fastapi run으로 실행해요")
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
RW = [["쓰는 때", "코드를 고치며 개발할 때", "고객이 쓸 서버를 배포할 때"], ["요청을 받는 곳", m("127.0.0.1", CLI) + ", 내 컴퓨터에서만", m("0.0.0.0", OR) + ", 같은 와이파이의 다른 기기도"], ["파일을 저장하면", "서버가 다시 시작해요", "그대로 실행돼요"], ["서버 여러 개 실행", "할 수 없어요", m("--workers", SRV) + "로 실행해요"]]
o.append(table(96, 500, 1728, [("", 400), ("fastapi dev", 600), ("fastapi run", 728)], RW, 29, 92, attrs=STAGGER(2, 110)))
o.append(why("dev는 파일이 바뀌는지 계속 확인해요. 배포한 서버에서는 필요 없는 일이에요.", 3))
W("rundev", o, "앞의 부하 테스트는 fastapi run으로 실행한 서버에서 했어요. 3강부터 쓴 fastapi dev는 개발용 명령이라서 파일을 저장하면 서버가 다시 시작하고, 내 컴퓨터에서 보낸 요청만 받아요. fastapi run은 배포용 명령이에요. 저장해도 다시 시작하지 않으니 오늘은 코드를 고칠 때마다 Ctrl+C로 종료하고 다시 실행해요. 0.0.0.0은 다른 기기에서 온 요청도 받는다는 뜻이라, 같은 와이파이에 있는 사람이 접속할 수 있어요. 도서관 같은 공용 와이파이를 쓰고 있다면 uv run fastapi run --host 127.0.0.1로 실행해서 내 컴퓨터에서만 접속하게 하세요. Windows나 Mac이 네트워크 허용을 물었을 때 거절해도 내 컴퓨터에서는 접속돼요. 화면에서 이모지와 일부 줄은 뺐어요.")

o = [sec("clients")] + head(P1, "PostgreSQL은 동시에 연결을 100개까지만 받아요")
ml = next(l for l in FACTS["many_log"] if "too many clients" in l)
t1 = S_(96, 196, 1728, [ml], 25)
o.append(t1.html())
i_ = t1.find("too many")
o.append(t1.box(1, i_, "sorry, too many clients already", RED))
rr = SC["max"][0]
t2 = T(96, t1.top + t1.h + 26, 1060, [("cmd", rr["cmd"])] + kinds(clean(rr["out"])), 26, "2번 터미널", fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find("100"), "100", OR))
o.append(note_box(1200, t2.top + 14, 624, m("max_connections", OR) + "<br>PostgreSQL이 동시에 받는 연결 수예요. 기본값은 100이에요", OR, 2, 29))
o.append(note_box(1200, t2.top + 190, 624, "고객 150명의 요청이 연결을 하나씩 열어서 " + b("101번째부터 거절", RED) + "됐어요", RED, 3, 29))
yy = t2.top + t2.h + 50
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:29px;font-weight:700;color:{INK}", "요청 150개의 연결", rise(3)))
o.append(customers(420, yy + 4, 1404, 150, lambda k: CONN if k < 100 else RED, 3, size=28, gap=9))
o.append(p(f"position:absolute;left:96px;top:{yy + 54}px;width:300px;font-size:26px;line-height:1.5;color:{SUB}", b("100개", CONN) + "는 연결됐고<br>" + b("50개", RED) + "는 거절됐어요", fade(3)))
o.append(caption(yy + 215, "최대 연결 수를 150으로 올려도 고객이 200명이면 같은 오류가 나요", 4, size=36))
W("clients", o, "서버 터미널에 too many clients already라는 오류가 있어요. 여기서 client는 우리 고객이 아니라 데이터베이스에 연결한 프로그램을 뜻해요. PostgreSQL은 기본 설정에서 연결을 동시에 100개까지 받고, 그중 3개는 관리자용으로 남겨 둬요. 우리 서버는 요청마다 새로 연결하기 때문에 150명이 동시에 요청하면 이 수를 넘어요. 최대 연결 수를 늘릴 수도 있지만, 연결 하나마다 데이터베이스가 메모리를 써요. 고객이 늘 때마다 계속 올릴 수는 없으니, 고객이 몇 명이든 연결 수가 늘지 않게 코드를 고쳐요.")

cm, qm, pm = FACTS["connect_ms"], FACTS["query_ms"], FACTS["pool_ms"]
o = [sec("each")] + head(P1, "요청마다 연결을 여는 데 시간을 가장 많이 써요")
D8 = F["s208/db.py"]
a_ = next(k for k, l in enumerate(D8) if l.startswith("def connect")) + 1
ed = PYED(96, 200, 860, D8, a_, len(D8), 27)
o.append(ed.html())
o.append(ed.boxw(1, ed.find("psycopg.connect"), "psycopg.connect(", RED))
o.append(note_box(1010, 214, 814, b("요청이 올 때마다", RED) + "<br>접속해서 비밀번호를 확인받고, 상품 한 건을 조회한 뒤 연결을 닫아요", RED, 1, 30))
o.append(note_box(1010, 384, 814, "8강부터 쓴 방법이에요. 요청이 적을 때는 문제가 없어요", SUB, 1, 28))
x0, sc_ = 420, 1290 / (cm + 1)
for k, (nm, v, c_) in enumerate((("연결 열고 닫기", cm, RED), ("상품 한 건 조회", qm, SRV))):
    yy = 600 + k * 116
    o.append(p(f"position:absolute;left:96px;top:{yy + 14}px;width:310px;font-size:31px;font-weight:700;color:{c_};white-space:nowrap", nm))
    o.append(f'<div{WIPE(2)} style="position:absolute;left:{x0}px;top:{yy}px;width:{max(10, v * sc_):.0f}px;height:78px;border-radius:12px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{x0 + max(10, v * sc_) + 18:.0f}px;top:{yy + 10}px;font-size:40px;font-weight:900;color:{c_};white-space:nowrap", f"{v}ms", fade(2)))
o.append(caption(870, f"조회는 {qm}ms인데 연결에 {cm:.0f}ms가 걸려요. 연결을 재사용하면 이 시간도, 100개를 넘는 오류도 없어져요", 3, size=36))
W("each", o, f"연결을 열고 닫는 데 {cm}ms, 상품 한 건을 조회하는 데 {qm}ms가 걸렸어요. ms는 1000분의 1초예요. 연결할 때는 비밀번호를 확인하고, PostgreSQL이 그 연결을 맡을 프로세스를 새로 만들어요. 데이터베이스가 다른 컴퓨터에 있으면 네트워크로 오가는 시간까지 더해져서 차이가 더 커져요. 연결을 몇 개만 열어 두고 재사용하면 100개를 넘지 않고, 매번 연결하는 시간도 없어져요. 여기 적은 값은 50번 재서 고른 가운데 값이고 컴퓨터마다 달라요.")

# =====================================================================================================================
# Part 2: a pool and a turn
# =====================================================================================================================
P2 = "2. 연결 풀과 세마포어 넣기"
PO = F["d/pool_only"]
o = [sec("pool")] + head(P2, "연결 10개를 풀에 두고, 요청이 빌려 쓴 뒤 반납해요")
u_ = SC["uv_add"][0]
t0 = T(96, 186, 900, [("cmd", u_["cmd"])], 26, "터미널 · shop-api")
o.append(t0.html())
o.append(note_box(1040, 196, 784, b("연결 풀(pool)", CONN) + "은 열어 둔 연결을 여러 요청이 번갈아 쓰게 관리해요", CONN, None, 28))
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
for k, (t_, d_, c_) in enumerate(((m("max_size=SIZE", CONN), "고객이 늘어도 연결을 10개까지만 열어요", CONN), (m("timeout=5", OR), "남는 연결이 5초 동안 없으면 오류를 내요", OR),
                                  (m("check=…", TEAL), "빌려주기 전에 끊긴 연결인지 확인해요", TEAL), (m("open=False", PUR), "풀을 만들기만 하고 열지는 않아요", PUR))):
    o.append(note_box(1200, yn + k * 118, 624, t_ + "<br>" + d_, c_, k + 1, 27))
o.append(note_box(1200, e2.top + 24, 624, "블록이 끝나면 반납돼요. " + m("with", SRV) + "를 쓰던 다른 코드는 그대로 둬요", SRV, 5, 27))
W("pool", o, "연결 풀은 연결을 열어 두고 요청이 올 때마다 하나씩 빌려줘요. 요청이 끝나면 연결을 닫지 않고 돌려받아 다음 요청에 써요. 설치 명령에서 psycopg 뒤의 대괄호에 pool을 추가하면 psycopg_pool 패키지가 함께 설치돼요. max_size는 열 수 있는 최대 개수이고, kwargs의 dict_row는 전에 connect에 적던 설정을 옮긴 거예요. check는 데이터베이스가 꺼졌다 켜졌을 때 필요해요. 5파트에서 check가 있을 때와 없을 때를 비교해요. open=False는 만들자마자 열지 말라는 뜻이고, 언제 여는지는 다음 장에서 봐요. connect 함수의 안쪽만 바꿨기 때문에 with connect() as conn을 쓰던 상품, 영수증, 출고 코드는 고치지 않아요. 블록이 끝나면 저장(commit)하고 오류가 나면 되돌리는(rollback) 것도 전과 같아요.")

MP = F["d/main_pool"]
o = [sec("once")] + head(P2, "풀은 서버가 시작할 때 한 번 열고, 종료할 때 닫아요")
a_ = next(k for k, l in enumerate(PO) if l.startswith("def open_pool")) + 1
e1 = PYED(96, 200, 700, PO, a_, a_ + 2, 30)
o.append(e1.html())
i_ = next(k for k, l in enumerate(MP) if l.startswith("app = FastAPI"))
e2 = PYED(840, 200, 984, MP, i_ + 1, i_ + 1, 30, fname="main.py", min_fs=20)
o.append(e2.html())
o.append(e2.boxw(1, 0, 'scope="lifespan"', PUR))
o.append(note_box(840, e2.top + e2.h + 20, 984, m("lifespan", PUR) + "은 서버가 실행되는 동안을 뜻해요. " + m("yield", SRV) + " 앞은 시작할 때, 뒤는 종료할 때 실행돼요", PUR, 1, 28))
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
o.append(p(f"position:absolute;left:488px;top:{yy + 198}px;font-size:24px;font-weight:700;color:{PUR};line-height:1.35", "시작<br>풀 열기", fade(2)))
o.append(p(f"position:absolute;left:1704px;top:{yy + 198}px;font-size:24px;font-weight:700;color:{PUR};line-height:1.35", "종료<br>풀 닫기", fade(2)))
o.append(lane(yy + 164, 2, SRV, True))
o.append(caption(850, "한 번 닫은 풀은 다시 열 수 없어서, 서버가 실행되는 동안 계속 열어 둬요", 4, size=34))
o.append(why("의존성으로 만들면 테스트에서 실제 풀을 열지 않게 바꿀 수 있어요.", 5))
W("once", o, "요청마다 풀을 열고 닫으면 연결을 재사용할 수 없으니 서버가 시작할 때 한 번만 열어요. with pool은 블록에 들어갈 때 풀을 열고 나올 때 닫아요. open_pool은 그 안의 yield에서 멈춰 있고, 그동안 서버가 요청을 처리해요. 8강에서 배운 yield 의존성과 같은 문법이고 scope만 달라요. 지금까지는 요청 하나가 끝나면 yield 뒤가 실행됐지만, scope를 lifespan으로 적으면 서버가 시작할 때 앞부분이, 종료할 때 뒷부분이 한 번씩 실행돼요. FastAPI(dependencies=[…])에 적은 의존성은 앱 전체에 적용돼요. 인터넷 예제에는 lifespan 함수를 만들어 FastAPI(lifespan=…)로 넘기는 방법도 많이 나와요. 두 방법은 하는 일이 같아요. psycopg의 풀을 닫았다가 다시 열려고 하면 오류가 나요. 7파트에서 그 오류를 확인해요.")

st = answers("pool_only", 2)
o = [sec("stuck")] + head(P2, "풀만 넣으면 60명이 요청했을 때 서버가 5초 멈춰요")
t1 = T(96, 196, 850, load_rows("pool_only", 1), 26, "2번 터미널 · 40명이 한 번씩")
t2 = T(974, 196, 850, load_rows("pool_only", 2), 26, "2번 터미널 · 60명이 한 번씩", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(2, 1, f"500 {st['500']}번", RED))
o.append(t2.box(2, 2, f"{took('pool_only', 2)[0]}초", RED))
sl_ = next(l for l in FACTS["stuck_log"] if "PoolTimeout" in l)
t3 = S_(96, t1.top + t1.h + 28, 1728, [sl_], 28, attrs=fade(3))
o.append(t3.html())
o.append(t3.under(3, 0, "after 5.00 sec", OR))
o.append(note_box(96, t3.top + t3.h + 44, 830, b("60번 중 40번 실패", RED) + "<br>50명까지 문제가 없던 서버인데, 이제 60명이 한 번씩만 요청해도 셋 중 둘이 실패해요.", RED, 3, 31))
o.append(note_box(990, t3.top + t3.h + 44, 834, b("조회가 느린 것은 아니에요", OR) + "<br>상품 한 건은 1ms도 안 걸려요. 연결 10개면 60명도 금방 처리해야 해요.", OR, 4, 31))
o.append(caption(t3.top + t3.h + 240, "5초 동안 요청 60개가 무엇을 기다렸는지 다음 장에서 확인해요", 5, size=36))
W("stuck", o, f"풀만 넣고 다시 재면 40명까지는 모두 성공해요. 60명이 되면 {took('pool_only', 2)[0]}초 동안 응답이 없다가 {st['500']}번이 500으로 실패해요. 서버에는 5초를 기다려도 연결을 얻지 못했다는 PoolTimeout이 남아요. 5초는 db.py의 timeout에 적은 값이에요. 상품 한 건을 조회하는 데는 1000분의 1초도 걸리지 않으니, 연결 10개를 번갈아 쓰면 60명은 금방 끝나야 해요. 조회가 느려서가 아니라 요청이 서로를 기다리느라 멈춘 거예요. 인터넷에서 풀 코드만 가져와 붙이면 이 문제를 모르고 배포하기 쉬워요. 멈추는 이유는 다음 장의 그림으로 봐요.")

o = [sec("lock")] + head(P2, "요청은 스레드를, 스레드는 연결을 기다리느라 멈췄어요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:31px;font-weight:700;color:{OR}", "스레드 40개"))
o.append(f'<div{STAGGER(1, 14)} style="position:absolute;left:96px;top:250px;width:720px;display:flex;flex-direction:row;flex-wrap:wrap;gap:12px">'
         + "".join(f'<div style="width:61px;height:61px;border-radius:12px;background:{OR};display:flex;align-items:center;justify-content:center">' + p("font-size:21px;font-weight:700;color:#FFFFFF", "대기") + '</div>' for _ in range(40)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:550px;width:720px;font-size:29px;line-height:1.5;color:{INK}", "모두 " + b("남는 연결", CONN) + "이 생기기를 기다리고 있어요", fade(1)))
o.append(p(f"position:absolute;left:1104px;top:196px;font-size:31px;font-weight:700;color:{CONN}", "연결을 받은 요청 10개", fade(2)))
o.append(f'<div{STAGGER(2, 40)} style="position:absolute;left:1104px;top:250px;width:720px;display:flex;flex-direction:row;flex-wrap:wrap;gap:16px">'
         + "".join(f'<div style="width:130px;height:92px;border-radius:14px;box-sizing:border-box;border:4px solid {CONN};background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center">' + p(f"font-size:23px;font-weight:700;color:{CONN}", f"연결 {k + 1}") + p(f"font-size:21px;color:{SUB}", "스레드 없음") + '</div>' for k in range(10)) + '</div>')
o.append(p(f"position:absolute;left:1104px;top:470px;width:720px;font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "상품을 조회하려면 " + b("스레드", OR) + "가 한 번 더 필요한데 남은 스레드가 없어서, 연결을 반납하지 못해요", fade(2)))
o.append(arrow(836, 330, 1084, 330, OR, 3, 7, 24))
o.append(p(f"position:absolute;left:826px;top:268px;width:268px;text-align:center;font-size:27px;font-weight:700;color:{OR}", "연결 대기", fade(3)))
o.append(arrow(1084, 420, 836, 420, CONN, 3, 7, 24))
o.append(p(f"position:absolute;left:826px;top:436px;width:268px;text-align:center;font-size:27px;font-weight:700;color:{CONN}", "스레드 대기", fade(3)))
o.append(note_box(96, 760, 1728, "서로 상대가 가진 것을 기다리느라 멈춘 상태를 " + b("교착 상태(deadlock)", RED) + "라고 해요. 5초가 지나 PoolTimeout이 나야 풀려요.", RED, 4, 32))
o.append(caption(870, "연결이 10개이니, 스레드를 쓰기 전에 요청을 10개씩만 통과시키면 멈추지 않아요", 5, size=34))
W("lock", o, "연결을 가진 요청은 스레드를, 스레드를 차지한 요청은 연결을 기다리느라 멈췄어요. 15강에서 def 함수는 스레드 40개로 나눠 실행된다고 배웠어요. 그런데 요청 하나가 스레드를 두 번 써요. get_conn에서 연결을 얻을 때 한 번, 상품을 조회하는 함수에서 또 한 번이에요. 먼저 온 요청 10개가 연결을 받고 다음 스레드를 기다리는 동안, 뒤에 온 요청들이 스레드 40개를 모두 차지하고 연결을 기다려요. 연결을 가진 10개는 스레드가 없어서 조회를 끝내지 못하고, 연결도 반납하지 못해요. 40명까지 성공한 것은 남는 스레드가 있었기 때문이에요. 그림은 연결을 기다리는 요청이 40개 이상일 때의 상태예요. 풀을 40으로 늘리면 60명은 통과하지만, 연결 수를 스레드 수에 맞춰 계속 늘려야 하는 문제가 남아요.")

o = [sec("turn")] + head(P2, "세마포어로 요청을 10개씩만 통과시켜요")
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
o.append(note_box(1220, 200, 604, m("Semaphore", OR) + "<br>동시에 10개까지 통과시켜요. 11번째부터는 앞 요청이 끝나길 기다려요", OR, 1, 28))
o.append(note_box(1220, 370, 604, b("async def에서 기다려요", CLI) + "<br>이벤트 루프에서 기다리니 스레드를 차지하지 않아요", CLI, 2, 28))
o.append(note_box(1220, 540, 604, b("세마포어를 먼저 거쳐요", SRV) + "<br>통과한 요청만 " + m("get_conn", SRV) + "을 실행해서 스레드와 연결을 써요", SRV, 3, 28))
o.append(note_box(1220, 710, 604, b("상품 목록에는 따로 추가해요", SRV) + "<br>17강의 목록은 " + m("get_conn", SRV) + "을 쓰지 않고 연결해요", SRV, 4, 28))
o.append(why("기다리는 요청이 스레드를 쓰지 않아서, 연결을 받은 요청이 조회를 마칠 수 있어요.", 5))
W("turn", o, "세마포어(semaphore)는 동시에 통과할 수 있는 수를 정해 두는 도구예요. 통과한 요청은 async with turns 블록에 들어가고, 블록이 끝나면 기다리던 요청이 하나 들어와요. 이미 10개가 들어가 있으면 기다리는데, async def 안에서 기다리기 때문에 스레드를 차지하지 않아요. 풀에서 연결을 기다릴 때와 다른 점이에요. get_conn이 wait_turn에 의존하니 세마포어를 통과한 요청만 스레드와 연결을 써요. scope=function은 경로 함수가 끝나면 응답을 보내기 전에 블록을 바로 끝낸다는 뜻이에요. get_conn을 function으로 쓰는 곳이 있어서 wait_turn도 맞춰야 해요. 17강의 상품 목록은 Redis에 값이 있으면 데이터베이스를 조회하지 않으려고 connect를 직접 호출해요. 그래서 데코레이터에 wait_turn을 따로 추가했어요. 이제 목록은 Redis에 값이 있어도 세마포어를 먼저 거쳐요. 평소에는 차이가 없지만, 데이터베이스가 꺼져서 기다리는 요청이 많으면 목록도 함께 늦어져요. 세마포어에서 기다리는 시간에는 제한이 없고, 풀의 5초는 통과한 뒤부터 세요. psycopg에는 await로 쓰는 AsyncConnectionPool도 있어요. 데이터베이스를 쓰는 함수를 모두 async로 바꿔야 해서 여기서는 쓰지 않아요.")

bf, af = took("before", 2), took("turn", 2)
o = [sec("fixed")] + head(P2, "150명이 보낸 요청 1,500번이 모두 성공했어요")
t1 = T(96, 196, 850, load_rows("before", 2), 24, "고치기 전")
t2 = T(974, 196, 850, load_rows("turn", 2), 24, "풀과 세마포어를 넣은 뒤", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(1, 1, "200 1500번", SRV))
yy = t1.top + t1.h + 40
o.append(table(96, yy, 1728, [("고객 150명, 1,500번", 520), ("고치기 전", 604), ("고친 뒤", 604)],
               [["실패한 요청", f"{an['500'] + an['ReadError']}번", "0번"], ["1초에 처리한 요청", f"{bf[1]}번", f"{af[1]}번"], ["데이터베이스 연결", "100개를 넘어서 거절", f"{FACTS['used_one']}개"]], 30, 88, attrs=STAGGER(2, 120), colors={(0, 1): RED, (2, 1): RED, (0, 2): SRV, (1, 2): SRV, (2, 2): SRV}))
o.append(note_box(96, yy + 380, 1728, "요청 150개가 한꺼번에 연결하는 대신, " + b("세마포어를 통과한 10개씩", SRV) + " 연결을 빌려 써요. 나머지는 세마포어에서 기다려요.", SRV, 3, 31))
W("fixed", o, f"같은 부하 테스트를 다시 했더니 1,500번이 모두 200이에요. 연결을 새로 여는 시간이 없어져서 1초에 처리한 요청도 {bf[1]}번에서 {af[1]}번으로 늘었어요. 그동안 데이터베이스에 열린 연결은 {FACTS['used_one']}개였어요. 앞에서 5초 동안 멈췄던 60명 테스트도 0.2초 만에 모두 성공했어요. 고치기 전의 {bf[1]}번에는 실패한 요청도 들어 있어서 실제 차이는 표보다 더 커요. 연결이 10개뿐이라 느릴 것 같지만, 상품 한 건을 조회하는 시간이 아주 짧아서 10개로도 충분해요.")

# =====================================================================================================================
# Part 3: made once, shared
# =====================================================================================================================
P3 = "3. 서버가 시작할 때 한 번만 만들기"
ce, cd, co = ([secs(n, i)[1] for i in (0, 1)] for n in ("client_each", "client_default", "client_one"))
DD = F["d/delivery_default"]
o = [sec("shared")] + head(P3, f"AsyncClient를 함께 썼더니 {ce[1]:.1f}초가 {cd[1]:.1f}초로 늘었어요")
i_ = next(k for k, l in enumerate(DD) if l.startswith("async def read_fees"))
ed = PYED(96, 196, 1728, DD, i_, i_ + 1, 30, fname="delivery.py")
o.append(ed.html())
o.append(ed.boxw(1, 1, 'scope="lifespan"', PUR))
t1 = T(96, ed.top + ed.h + 28, 850, ask_rows("client_each", 1), 28, "15강 · 요청마다 새로 만들기", fade(1))
t2 = T(974, ed.top + ed.h + 28, 850, ask_rows("client_default", 1), 28, "서버가 만든 하나를 함께 쓰기", fade(2))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(2, 2, f"{cd[1]:.1f}초", RED))
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, b("15강에서 미뤄 둔 문제", PUR) + "<br>요청마다 " + m("AsyncClient", PUR) + "를 새로 만들어서 조금씩 늦어졌어요. 이제 하나를 함께 써요.", PUR, 1, 30))
o.append(note_box(974, yy, 850, b("하지만 더 느려졌어요", RED) + "<br>택배사는 1초 만에 응답해요. 나머지 2초는 요청을 보내지 못하고 기다린 시간이에요.", RED, 3, 30))
o.append(caption(yy + 210, "AsyncClient가 동시에 여는 연결 수에도 제한이 있어요", 4, size=36))
W("shared", o, f"풀에서 배운 방법을 AsyncClient에도 적용했는데 오히려 느려졌어요. 15강에서는 요청마다 AsyncClient를 새로 만들었고, 만드는 시간이 쌓여서 100명일 때 가장 늦은 응답이 {ce[1]:.1f}초였어요. 그때 하나를 함께 쓰는 방법은 19강에서 배운다고 했어요. Depends의 scope를 lifespan으로 적으면 서버가 시작할 때 하나만 만들어요. 그런데 결과는 {cd[1]:.1f}초예요. 50명일 때도 {ce[0]:.1f}초에서 {cd[0]:.1f}초로 늘었어요. 시간을 재지 않았다면 빨라졌다고 생각하고 넘어갔을 거예요. 배송비 서버는 15강의 fee_server.py이고, 택배사 세 곳이 각각 1초 뒤에 응답해요. 3번 터미널에서 실행해요.")

o = [sec("limits")] + head(P3, "httpx2는 기본값으로 연결을 100개까지만 열어요")
i_ = next(k for k, l in enumerate(DLV) if l.startswith("async def get_client")) + 1
ed = PYED(96, 190, 1000, DLV, i_, i_ + 5, 27, fname="delivery.py")
o.append(ed.html())
o.append(ed.boxw(3, ed.find("Limits"), "max_connections=300", SRV))
o.append(note_box(1140, 204, 684, b("고객 100명 × 택배사 세 곳 = 300번") + "<br>연결이 100개라서 세 번에 나눠 보내요. 1초씩 세 번이라 3초가 걸려요", RED, 1, 29))
o.append(note_box(1140, 376, 684, m("limits=limits", SRV) + "<br>동시에 보낼 요청 수에 맞춰 최대 연결 수를 늘려요", SRV, 3, 29))
L = Line(96, ed.top + ed.h + 60, 1660, 3.5, 2, labw=330, rowh=130)
o.append(L.grid())
o.append(L.name(0, "연결 100개", RED, sub="기본값"))
for k in range(3):
    o.append(L.bar(0, k * 1.0, k + 0.98, ("#C97070", "#B85050", RED)[k], f"{k * 100 + 1}~{(k + 1) * 100}번째", 2, delay=k * 400))
o.append(L.end(0, 3, f"{cd[1]:.1f}초", RED, 2, size=36))
o.append(L.name(1, "연결 300개", SRV, sub="직접 정한 값"))
o.append(L.bar(1, 0, 1, SRV, "300번 모두", 3))
o.append(L.end(1, 1.05, f"{co[1]:.1f}초", SRV, 3, size=36))
o.append(why("최대 연결 수를 코드에 적어 두면, 요청이 늘었을 때 어디를 고칠지 알 수 있어요.", 4))
W("limits", o, "httpx2의 AsyncClient도 안에 연결 풀이 있고, 기본값으로 연결을 동시에 100개까지 열어요. 요청마다 새로 만들 때는 AsyncClient마다 100개씩 쓸 수 있어서 모자라지 않았어요. 하나를 함께 쓰면 고객 100명의 요청 300번이 연결 100개를 나눠 써야 해요. 1초 걸리는 요청을 세 번에 나눠 보내니 3초예요. 고객을 200명으로 늘려 따로 재 보니, 연결을 2초 동안 얻지 못해 실패하는 요청이 생겨서 절반이 빈 목록을 받았어요. 100명일 때도 마지막 100번은 2초 가까이 기다리기 때문에, 200으로 응답하면서 빈 목록을 보낸 경우가 가끔 있었어요. Limits에 max_connections를 300으로 적으면 300번을 한꺼번에 보내요. 300은 고객 100명을 기준으로 정한 숫자예요. 실제 서비스에서는 택배사가 허용하는 요청 수를 먼저 확인하세요. 동시에 50개까지만 받는 회사라면 50으로 적어야 해요. 고객은 조금 더 기다리지만 택배사에서 요청을 거절당하지는 않아요. 막대는 최대 연결 수로 계산해 그린 그림이고, 오른쪽 초는 잰 값이에요.")

o = [sec("three_ways")] + head(P3, "최대 연결 수까지 맞추면 고객 100명도 1초대에 응답을 받아요")
o.append(table(96, 200, 1728, [("AsyncClient를 만드는 방법", 760), ("고객 50명", 484), ("고객 100명", 484)],
               [["요청마다 새로 만들기 (15강)", f"{ce[0]:.1f}초", f"{ce[1]:.1f}초"], ["하나를 함께 쓰기, 연결 100개", f"{cd[0]:.1f}초", f"{cd[1]:.1f}초"], ["하나를 함께 쓰기, 연결 300개", f"{co[0]:.1f}초", f"{co[1]:.1f}초"]], 34, 104, attrs=STAGGER(1, 150), colors={(1, 1): RED, (1, 2): RED, (2, 1): SRV, (2, 2): SRV}))
o.append(p(f"position:absolute;left:96px;top:620px;font-size:27px;color:{SUB}", "가장 늦은 응답이 오기까지 걸린 시간"))
o.append(card(96, 690, 844, 190, CONN, "여러 요청이 함께 쓰는 것", "데이터베이스 연결 10개, 택배사에 요청하는 AsyncClient 하나", 2))
o.append(card(980, 690, 844, 190, OR, "함께 쓸 때 확인할 것", "최대 개수, 그리고 모자랄 때 요청이 기다리는 시간", 3))
W("three_ways", o, f"하나를 함께 쓰면서 최대 연결 수를 맞춘 마지막 줄이 가장 빨라요. 100명이 동시에 요청해도 {co[1]:.1f}초예요. 가운데 줄처럼 함께 쓰기만 하면 고객이 늘수록 느려져요. 데이터베이스 풀에서 본 문제와 같아요. 여러 요청이 무언가를 함께 쓰게 만들었다면, 최대 몇 개까지 쓸 수 있는지와 모자랄 때 얼마나 기다리는지를 확인하세요. 데이터베이스 연결은 10개이고 모자라면 세마포어에서 기다려요. 이 시간에는 제한이 없어요. 데이터베이스가 꺼지면 10개씩 5초를 기다리다 실패하니, 60번째 요청은 30초 뒤에 500을 받아요. 실제 서비스에서는 여기에도 제한 시간을 둬요. 택배사 연결은 300개이고, 모자라면 AsyncClient 안에서 2초까지 기다려요. timeout=2가 연결을 기다리는 시간에도 적용돼요.")

o = [sec("oldtests")] + head(P3, "테스트를 그대로 실행하면 46개 중 2개만 통과해요")
t1 = T(96, 196, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)")] + [("err", tlines("t_old")[-1].strip("= "))], 28, "2번 터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(1, 2, "2 passed, 44 errors", RED))
pc = re.sub(r"^E\s+", "", next(l for l in tlines("t_old") if "PoolClosed" in l and l.startswith("E ")))
t2 = S_(96, t1.top + t1.h + 28, 1728, [pc], 26, "오류의 마지막 줄", fade(2), min_fs=24)
o.append(t2.html())
o.append(t2.under(2, 0, "cannot be reused", RED))
o.append(note_box(96, t2.top + t2.h + 40, 1728, b("테스트마다 서버를 시작하고 종료해요", RED) + "<br>16강부터 " + m("with TestClient(app)", RED) + "을 써서, 테스트가 끝날 때마다 서버가 종료되고 풀도 닫혀요.", RED, 3, 31))
o.append(note_box(96, t2.top + t2.h + 200, 1728, b("풀은 한 번 닫히면 다시 열 수 없어요", SRV) + "<br>첫 번째 테스트가 풀을 닫아서 두 번째 테스트부터 오류가 나요.", SRV, 4, 31))
W("oldtests", o, "코드를 고친 뒤 테스트를 실행하니 46개 가운데 2개만 통과했어요. 나머지 44개는 모두 같은 이유로 실패했어요. 16강에서 conftest.py의 TestClient를 with로 쓰게 바꿨는데, with 블록에 들어갈 때 서버가 시작하고 나올 때 종료돼요. 지금까지는 서버가 시작할 때 하는 일이 없어서 문제가 드러나지 않았어요. 이제는 시작할 때 풀을 열고 종료할 때 닫아요. 한 번 닫은 풀은 다시 열 수 없으니 첫 번째 테스트가 끝난 뒤로는 모두 PoolClosed 오류가 나요. 통과한 2개는 가장 먼저 실행된 테스트와, 서버를 쓰지 않는 계산 테스트예요." + TESTN)

o = [sec("newtests")] + head(P3, "테스트에서는 실제 풀을 열지 않게 바꿔요")
a_ = next(k for k, l in enumerate(CONF) if "dependency_overrides[get_conn]" in l) + 1
c1 = PYED(96, 190, 1080, CONF, a_, a_ + 1, 27, fname="conftest.py")
TD = F["s209/test_delivery.py"]
z_ = next(k for k, l in enumerate(TD) if "app.dependency_overrides = {" in l) + 1
c2 = PYED(96, c1.top + c1.h + 16, 1080, TD, z_, z_ + 2, 27, fname="test_delivery.py")
o.append(c1.html()); o.append(c2.html())
o.append(c1.boxw(1, 1, "app.dependency_overrides[open_pool] = lambda: None", PUR))
o.append(c2.boxw(2, 1, "with", SRV))
o.append(note_box(1220, 200, 604, b("풀을 여는 함수를 바꿔요", PUR) + "<br>테스트는 12강부터 " + m("shop_test", DB) + "에 연결 하나를 열어 써요", PUR, 1, 28))
o.append(note_box(1220, 380, 604, b("가짜 AsyncClient는 with보다 먼저", SRV) + "<br>서버가 시작한 뒤에 바꾸면 적용되지 않아요", SRV, 2, 28))
lt_ = tlines("t_late")
fl = next(l for l in lt_ if l.startswith("FAILED"))
t1 = T(96, c2.top + c2.h + 24, 1728, [("cmd", SC["t_late"][0]["cmd"]), ("err", fl), ("err", lt_[-1])], 26, "conftest.py만 고치고 배송비 테스트를 실행했을 때", fade(3))
o.append(t1.html())
o.append(t1.under(3, 1, "assert [] == [3500, 3000, 2500]", RED))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]), 26, "둘 다 고친 뒤", fade(4))
o.append(t2.html())
W("newtests", o, "고칠 곳은 두 군데예요. 먼저 conftest.py에서 open_pool을 아무 일도 하지 않는 함수로 바꿔요. 12강부터 테스트는 shop_test에 연결 하나를 열고 끝나면 되돌리는 방법을 써서, 실제 풀이 필요하지 않아요. 배송비 테스트도 고쳐야 해요. AsyncClient는 이제 서버가 시작할 때 한 번 만들어지기 때문에, 서버가 시작한 뒤에 가짜로 바꾸면 이미 만든 실제 AsyncClient를 계속 써요. 배송비 서버를 실행하지 않은 컴퓨터에서는 빈 목록이 나와요. 가짜로 먼저 바꾼 다음 with로 서버를 시작해야 해서, conftest.py의 client를 쓰지 않고 테스트 함수 안에서 직접 만들어요. 고친 conftest.py와 테스트 파일은 나눠 드려요. 48개에는 4파트의 로그와 5파트의 /health를 확인하는 테스트 두 개가 들어 있어요.")

# =====================================================================================================================
# Part 4: logs
# =====================================================================================================================
P4 = "4. 요청마다 로그 남기기"
lg = SC["log"]
o = [sec("line")] + head(P4, "지금 로그로는 어느 고객이 얼마나 기다렸는지 알 수 없어요")
s0 = lg[0]["server"]
acc = re.sub(r"^\s*▕\s*", "INFO  ", s0[1])
t1 = S_(96, 200, 1728, [acc], 30, "서버 터미널 · uvicorn이 남기는 로그")
o.append(t1.html())
t2 = S_(96, t1.top + t1.h + 130, 1728, [s0[0]], 30, "서버 터미널 · 새로 추가할 로그", fade(1))
o.append(t2.html())
o.append(caption(t1.top + t1.h + 40, "요청한 시각, 걸린 시간, 요청을 구분할 번호가 없어요", None, SUB, 30))
ln = s0[0]
num = re.search(r"INFO (\w{8})", ln).group(1)
ms = re.search(r"(\d+ms)$", ln).group(1)
PTS = [(ln[:23], "시각", CLI, "고객이 말한 시각의 로그를 찾아요"), (num, "요청 번호", PUR, "요청마다 새로 만들고 고객에게도 알려 줘요"), ("127.0.0.1", "IP 주소", TEAL, "요청을 보낸 컴퓨터의 주소"), ("GET /products/1 200", "요청과 결과", SRV, "메서드, 주소, 상태 코드"), (ms, "걸린 시간", OR, "응답을 보내기 시작할 때까지의 시간")]
for k, (w_, nm, c_, d_) in enumerate(PTS):
    o.append(t2.under(2, 0, w_, c_))
    x_ = 96 + k * 349
    o.append(f'<div{rise(2)} style="position:absolute;left:{x_}px;top:{t2.top + t2.h + 60}px;width:332px;height:230px;box-sizing:border-box;border-top:8px solid {c_};background:#FFFFFF;border-radius:0 0 14px 14px;padding:24px 24px;display:flex;flex-direction:column;gap:12px">' + p(f"font-size:36px;font-weight:900;color:{c_}", nm) + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", d_) + '</div>')
W("line", o, "어제 저녁에 상품 화면이 늦게 열렸다는 문의가 왔다고 해도, 지금 로그로는 원인을 찾을 수 없어요. uvicorn이 남기는 로그에는 주소와 상태 코드가 있지만 시각과 걸린 시간이 없고, 같은 줄이 수백 개라 어느 것이 그 고객의 요청인지도 알 수 없어요. 그래서 요청마다 시각, 요청 번호, 고객의 IP 주소, 요청과 결과, 걸린 시간을 한 줄로 남겨요. 번호는 요청마다 새로 만드는 여덟 글자예요. uvicorn의 로그도 끄지 않고 그대로 둬서 한 요청에 두 줄이 보여요. 우리가 만든 로그에 빠진 요청이 있으면 uvicorn의 로그와 비교해서 찾아요. 윗줄은 왼쪽의 등급 표시를 INFO로 바꿔 적었어요.")

o = [sec("logs")] + head(P4, "logs.py: 요청마다 걸린 시간을 재서 로그 남기기")
ed = PYED(96, 180, 1130, LOGS, 1, len(LOGS), 21, fname="logs.py", min_fs=17, lh=1.36)
o.append(ed.html())
o.append(ed.lsp(1, ed.find("logging.basicConfig"), 3, CLI))
o.append(ed.lsp(2, ed.find("number = "), 2, PUR))
o.append(ed.lsp(3, ed.find("response = await call_next"), 1, SRV))
o.append(ed.lsp(4, ed.find("except Exception"), 4, RED))
o.append(ed.lsp(5, ed.find("ms = "), 7, OR))
o.append(lspot_off(6))
NT = [(m("logging", CLI), "파이썬에 들어 있는 로그 도구예요. 시각과 등급을 함께 적어요", CLI), (b("httpx2의 로그 줄이기", CLI), "요청마다 한 줄씩 남겨서, 경고부터만 남기게 해요", CLI), (b("번호와 시작 시각", PUR), "요청마다 번호를 만들고 시각을 저장해요", PUR), (m("call_next(request)", SRV), "경로 함수를 실행하고 응답을 받아요", SRV),
      (b("예상하지 못한 오류", RED), "자세한 내용은 로그에, 번호는 고객에게", RED), (b("로그 남기기", OR), "응답 헤더 " + m("X-Request-ID", OR) + "에도 번호를 넣어요", OR)]
for k, (t_, d_, c_) in enumerate(NT):
    o.append(note_box(1262, 184 + k * 130, 562, t_ + "<br>" + d_, c_, [1, 1, 2, 3, 4, 5][k], 25))
o.append(why("print와 달리 시각과 등급이 남고, 정한 등급보다 낮은 로그는 빼요.", 6))
W("logs", o, "write_log는 모든 요청에서 실행되는 미들웨어예요. 9강에서는 이미 만들어진 CORSMiddleware를 썼고, 이번에는 직접 만들어요. logging은 파이썬에 들어 있는 로그 도구예요. info는 평소에 남기는 정보, warning은 확인이 필요한 일, exception은 오류의 Traceback까지 함께 남길 때 써요. call_next를 호출하면 경로 함수가 실행되고 응답이 돌아와요. 호출하기 전과 후의 시각을 빼서 걸린 시간을 구해요. 출고 화면처럼 계속 이어지는 응답은 보내기 시작할 때까지의 시간만 재요. 대화방은 WebSocket을 쓰기 때문에 이 함수를 거치지 않아요. 코드에서 따로 처리하지 않은 오류는 여기의 except에서 잡아요. Traceback은 로그에만 남기고 고객에게는 번호를 보내요. HTTPException으로 보낸 404 같은 응답은 예상한 결과라서 그대로 지나가요. httpx2는 요청마다 로그를 한 줄씩 남겨서 배송비 조회 한 번에 세 줄이 나와요. 그래서 경고부터만 남기게 했어요. 로그는 여러 사람이 보고 오래 보관하니 비밀번호, 토큰, 요청 본문은 적지 마세요.")

o = [sec("order")] + head(P4, "나중에 추가한 미들웨어가 바깥쪽에서 실행돼요")
i_ = next(k for k, l in enumerate(MAIN) if l.startswith('app.middleware')) + 1
ed = PYED(96, 190, 800, MAIN, i_, i_ + 7, 25, fname="main.py")
o.append(ed.html())
o.append(ed.boxw(1, 0, 'app.middleware("http")(write_log)', PUR))
o.append(ed.under(1, 2, "add_middleware", CLI))
bx = [(980, 200, 844, 330, CLI, "CORSMiddleware", "응답에 CORS 헤더 추가"), (1050, 290, 704, 210, PUR, "write_log", "로그, 500 응답 만들기"), (1130, 380, 544, 90, SRV, "경로 함수", None)]
for x_, y_, w_, h_, c_, n_, d_ in bx:
    o.append(f'<div{fade(1)} style="position:absolute;left:{x_}px;top:{y_}px;width:{w_}px;height:{h_}px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_ + 26}px;top:{y_ + 22}px;font-size:26px;font-weight:700;color:{c_};white-space:nowrap", n_ + (f'<span style="font-weight:400;color:{SUB}"> · {d_}</span>' if d_ else ""), fade(1)))
eo, ei = SC["e_outside"][0], SC["e500"][0]
def hd(r):
    ls = [l for l in clean(r["out"]).split("\n")]
    return [("err", ls[0])] + [("hdr", l) for l in ls if l.lower().startswith("access-control")] + [("out", ls[-1])]
t1 = T(96, ed.top + ed.h + 28, 850, hd(ei), 25, "write_log가 안쪽 · CORS 헤더가 있어요", fade(2))
t2 = T(974, ed.top + ed.h + 28, 850, hd(eo), 25, "write_log가 바깥쪽 · CORS 헤더가 없어요", fade(3))
o.append(t1.html()); o.append(t2.html())
o.append(t1.mark(2, 1, "access-control-allow-origin", SRV))
o.append(note_box(96, t1.top + t1.h + 40, 1728, m("write_log", PUR) + "를 " + m("add_middleware", CLI) + "보다 아래에 추가하면 500 응답에 CORS 헤더가 없어요. 브라우저가 응답을 막아서 " + b("문의 번호를 볼 수 없어요", RED) + ".", RED, 3, 30))
W("order", o, "미들웨어는 나중에 추가한 것이 바깥쪽이에요. main.py에서는 write_log를 먼저, CORSMiddleware를 나중에 추가했어요. 요청은 CORSMiddleware, write_log, 경로 함수 순서로 들어가고 응답은 반대 순서로 나와요. 500 응답은 write_log에서 만드니, 바깥쪽의 CORSMiddleware를 지나가야 access-control-allow-origin 헤더가 붙어요. 오른쪽은 순서를 바꿔 실행한 결과예요. 응답 내용은 같지만 이 헤더가 없어요. 9강에서 본 것처럼 브라우저는 이 헤더가 없으면 화면의 코드가 응답을 읽지 못하게 막아요. 그러면 화면에는 문의 번호 대신 CORS 오류만 남아요. 두 요청 모두 데이터베이스를 종료한 상태에서 Origin 헤더에 화면 주소를 적어 보냈어요. 다른 헤더는 화면에서 뺐어요.")

o = [sec("warn")] + head(P4, "배송비가 비어 있는 이유를 로그에 남겨요")
fe = lg[2]
t1 = T(96, 196, 1728, [("cmd", fe["cmd"]), ("out", clean(fe["out"]))], 28, "2번 터미널 · 배송비 서버를 종료한 상태")
o.append(t1.html())
i_ = next(k for k, l in enumerate(DLV) if l.strip().startswith("except httpx2")) + 1
ed = PYED(96, t1.top + t1.h + 24, 1728, DLV, i_, i_ + 2, 27, fname="delivery.py", attrs=fade(1))
o.append(ed.html())
o.append(ed.boxw(1, 1, "log.warning", OR))
t2 = S_(96, ed.top + ed.h + 24, 1728, [srow(l) for l in fe["server"][:4]], 27, "서버 터미널", fade(2))
o.append(t2.html())
for k in range(3):
    o.append(t2.under(2, k, ("/quick", "/town", "/dawn")[k], RED))
o.append(note_box(96, t2.top + t2.h + 40, 1728, "고객에게는 전처럼 200과 빈 목록을 보내요. 로그에는 " + b("어느 택배사가 왜", OR) + " 빠졌는지 남아서 나중에 찾아볼 수 있어요.", OR, 3, 31))
W("warn", o, "15강에서는 택배사 서버가 꺼져 있으면 그곳을 빼고 응답하게 만들었어요. 우리 서버에 오류가 나지는 않지만, 한 곳이 며칠째 빠져 있어도 알 방법이 없었어요. 이제 except에서 None을 반환하기 전에 경고를 남겨요. 17강에서 Redis가 꺼져도 계속 응답하게 한 cache.py의 네 군데에도 같은 방법으로 추가해요. warning은 서비스는 계속되지만 확인이 필요하다는 등급이에요. 나중에 warning만 골라 볼 수 있어요. ConnectError는 상대 서버에 연결하지 못했다는 뜻이고, 응답이 늦으면 ReadTimeout이 남아요. logging에서는 문장 뒤에 값을 쉼표로 이어 적어요. 값은 %s 자리에 차례로 들어가고, %r을 쓰면 오류의 이름까지 나와요. 시각에서 날짜는 뺐어요.")

e5 = SC["e500"][0]
n5 = re.search(r"문의 번호 (\w{8})", clean(e5["out"])).group(1)
o = [sec("inquiry")] + head(P4, "고객에게는 문의 번호만, 자세한 오류는 로그에 남겨요")
t1 = T(96, 196, 1728, [("cmd", "curl localhost:8000/products/1"), ("err", clean(e5["out"]).split("\n")[-1])], 28, "2번 터미널 · 데이터베이스를 종료한 상태")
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
o.append(note_box(96, yy, 830, b("고객이 알려 주는 번호", PUR) + f"<br>문의에 적힌 {n5}로 로그를 검색하면 그 요청에서 난 오류를 바로 찾아요.", PUR, 3, 30))
o.append(note_box(990, yy, 834, b("응답에 넣지 않는 내용", RED) + "<br>파일 이름, SQL, 데이터베이스 주소는 서버를 공격하는 데 쓰일 수 있어요.", RED, 4, 30))
o.append(caption(yy + 190, "로그는 터미널에 출력하기만 해요. 배포한 뒤에는 클라우드에 모인 로그를 검색해요", 5, SUB, 30))
W("inquiry", o, "예상하지 못한 오류가 나면 고객은 문의 번호를 받고, 서버 로그에는 같은 번호로 Traceback이 남아요. 데이터베이스를 종료하고 상품을 조회한 결과예요. 전에는 Internal Server Error라는 글자만 나왔어요. 이제는 고객이 알려 준 번호로 로그를 검색하면 PoolTimeout을 찾을 수 있어요. 5초 동안 연결을 얻지 못했다는 뜻이에요. Traceback을 응답에 그대로 넣으면 파일 이름과 데이터베이스 주소가 드러나서 서버를 공격하는 데 쓰일 수 있어요. 로그를 파일로 저장하는 코드는 넣지 않았어요. Docker와 클라우드가 프로그램이 출력한 줄을 모아 보관하기 때문이에요. 데이터베이스가 꺼져 있는 동안에는 풀이 다시 연결을 시도하면서 남기는 경고도 많이 나와요. 화면에서는 그 경고와 시각의 날짜를 뺐어요.")
