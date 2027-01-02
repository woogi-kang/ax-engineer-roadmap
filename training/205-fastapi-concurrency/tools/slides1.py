# Slides of FastAPI 15강, cover to part 4. Run through gen.py, which defines the helpers.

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


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 15강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.16;color:#F6F5F1">동시 처리와<br>병렬 처리</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">응답을 기다리는 시간은 겹치고<br>계산은 프로세스로 나눠요</p>']
for t_, yy in (("차례로 요청", 330), ("동시에 요청", 640)):
    cov.append(p(f"position:absolute;left:960px;top:{yy - 62}px;font-size:28px;font-weight:700;color:#C9D2E3", t_, fade(2 if yy < 500 else 3)))
    for k, (nm, c_) in enumerate((("빠른배송", "#3E6FD8"), ("동네배송", "#2F9E5B"), ("새벽배송", "#D08A2E"))):
        x_, y_ = (960 + k * 250, yy) if yy < 500 else (960, yy + k * 74)
        cov.append(f'<div{WIPE(2 if yy < 500 else 3)}{DELAY(k * 350 if yy < 500 else 0)} style="position:absolute;left:{x_}px;top:{y_}px;width:240px;height:60px;border-radius:12px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:26px;font-weight:700;color:#FFFFFF", nm) + '</div>')
cov.append(p("position:absolute;left:1726px;top:332px;font-size:42px;font-weight:900;color:#FFFFFF;white-space:nowrap", "3초", fade(2)))
cov.append(p("position:absolute;left:1226px;top:714px;font-size:42px;font-weight:900;color:#7EE787;white-space:nowrap", "1초", fade(3)))
W("cover", cov, "택배사 세 곳에 배송비를 요청하고 응답을 받는 데 한 곳에 1초씩 걸려요. 차례로 요청하면 3초, 동시에 요청하면 1초예요. 이렇게 응답을 기다리는 시간을 겹치는 방법이 동시 처리예요. 오래 걸리는 계산은 기다리는 시간이 없어서 이 방법으로는 빨라지지 않아요. 여러 프로세스가 나눠서 계산하는 병렬 처리를 써야 해요. 오늘은 두 방법을 쇼핑몰 API에 적용하고 시간을 재면서 차이를 확인해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the third customer waits three seconds
# =====================================================================================================================
P1 = "1. 응답 시간을 재서 원인 찾기"
SA = F["d/sleep_async"]
o = [sec("three")] + head(P1, "배송비를 세 명이 동시에 조회하면 세 번째 응답은 3초 뒤에 와요")
ed = PYED(96, 196, 1060, SA, 1, len(SA), 28)
o.append(ed.html())
i_ = ed.find("time.sleep")
o.append(ed.boxw(1, i_, "time.sleep(1)", OR))
o.append(tag(ed.end(i_) + 34, ed.cy(i_), "1초 기다려요", lt(OR), 1, 26))
t1 = T(96, ed.top + ed.h + 28, 1728, ask_rows("sleep_async", 1), 27, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
i_ = t1.find("3번째 응답")
o.append(t1.box(3, i_, "3.0초", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "앞의 두 요청이 끝날 때까지 기다렸어요", lt(RED), 3, 26))
o.append(note_box(1200, 210, 624, b("배송비를 조회하는 새 주소") + "<br>" + m("GET /delivery-fees", REQ) + "예요. 택배사에 요청하는 시간은 우선 1초 대기로 대신해요", REQ, 1, 28))
o.append(note_box(1200, 420, 624, m("ask.py", CLI) + "<br>내려받아 쓰는 파일이에요. 요청 여러 개를 동시에 보내고 응답이 오기까지 걸린 시간을 출력해요", CLI, 2, 28))
W("three", o, "배송비를 조회하는 주소를 만들었어요. 요청을 하나만 보내면 1초인데, 세 개를 동시에 보내면 응답이 1초, 2초, 3초에 와요. 이 1초는 원래 택배사 서버에 요청하고 응답을 받는 데 걸리는 시간이에요. 아직 그 서버가 없어서 time.sleep(1)로 1초를 기다리게 했어요. 함수 앞의 async는 3파트에서 배워요. 공식 문서의 예제에 자주 나와서 뜻을 모른 채 따라 적기 쉬운 단어예요. ask.py는 나눠 드리는 파일이고, 숫자 3은 동시에 보낼 요청 수, 그 뒤는 주소예요. Windows의 Git Bash에서는 새 창을 열 때마다 export MSYS_NO_PATHCONV=1을 먼저 실행해요. 실행하지 않으면 주소 앞에 C:/Program Files/Git이 붙어요." + REALN + TIMEN)

s3 = secs("sleep_async", 2)
o = [sec("queue")] + head(P1, "앞 요청이 끝나야 다음 요청을 처리해요")
L = Line(96, 220, 1660, 3.5, 4, labw=330, rowh=112)
o.append(L.grid())
for k in range(3):
    o.append(L.name(k, f"요청 {k + 1}", INK, sub="/delivery-fees"))
    if k:
        o.append(L.bar(k, 0, s3[k - 1], None, "앞 요청 대기" if k > 1 else "앞 요청 대기", 2, ghost=True))
    o.append(L.bar(k, s3[k - 1] if k else 0, s3[k], WAITC, "처리 1초", 1 if k == 0 else 2, delay=300 if k else 0))
    o.append(L.end(k, s3[k], f"{s3[k]:.1f}초", RED if k == 2 else INK, 1 if k == 0 else 2))
o.append(L.name(3, "요청 4", OR, fade(3), sub="/products"))
o.append(L.bar(3, 0.1, 0.1 + s3[3], None, "상품 목록 요청도 대기", 3, ghost=True))
o.append(L.end(3, 0.1 + s3[3], f"{s3[3]:.1f}초", RED, 3))
o.append(note_box(96, 770, 1728, b("배송비와 상관없는 상품 목록도 느려졌어요. ", RED) + "0.1초 늦게 보낸 /products 요청도 앞의 세 요청이 끝날 때까지 기다렸어요.", RED, 3, 31))
o.append(caption(890, "서버는 3초 동안 기다리기만 했어요. 세 요청의 " + b("기다리는 시간", WAITC) + "이 하나도 겹치지 않았어요", 4, size=34))
W("queue", o, "첫 요청의 1초가 끝나야 두 번째 요청의 1초가 시작돼요. 파란 막대는 요청을 처리한 시간이고, 회색 막대는 앞 요청이 끝나기를 기다린 시간이에요. 네 번째 요청은 배송비와 상관없는 상품 목록이에요. 0.1초 늦게 보냈는데 3초 가까이 기다렸어요. 배송비 기능 하나 때문에 다른 화면까지 느려진 거예요. 이 3초 동안 서버는 계산을 하지 않고 기다리기만 했어요. 막대 길이는 uv run ask.py 3 /delivery-fees /products가 출력한 시간으로 그렸고, 요청 번호는 응답이 온 순서예요.")

o = [sec("remove")] + head(P1, "async 한 단어를 지우면 세 요청 모두 1초 만에 끝나요")
i_ = next(k for k, l in enumerate(SA) if "async def" in l)
def tokline(tid, words, attrs=""):
    return (f'<div id="{tid}"{attrs} style="position:absolute;left:96px;top:200px;width:1728px;height:130px;border-radius:16px;background:{ED_BG};display:flex;align-items:center;padding-left:48px;box-sizing:border-box">'
            + p(f"font-family:{MONO};font-size:46px;font-weight:700;white-space:pre", "".join(tok(k, e(t).replace(" ", "&#160;"), f"color:{c}") for k, t, c in words)) + '</div>')
WD = [("a", "async ", LT[RED]), ("d", "def ", SY["kw"]), ("n", "read_fees", SY["fn"]), ("p", "():", SY["punc"])]
o.append(tokline("mo1", WD, MORPH_FROM()))
o.append(tokline("mo2", WD[1:], MORPH(1, "mo1")))
o.append(tag(700, 266, "맨 앞의 async를 지웠어요", lt(SRV), 1, 32))
t1 = T(96, 366, 1000, ask_rows("sleep_def", 1), 27, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(t1.box(3, t1.find("/products  200"), clean(SC["sleep_def"][1]["out"]).split("\n")[-1].split()[-1], SRV))
sd = secs("sleep_def", 1)
o.append(big(1160, 372, 320, f"{s3[2]:.0f}", "초", "세 번째 응답, 지우기 전", RED, 2))
o.append(big(1500, 372, 324, f"{sd[2]:.0f}", "초", "세 번째 응답, 지운 뒤", SRV, 2))
o.append(note_box(1160, 560, 664, "상품 목록은 " + b("0.02초", SRV) + ". 배송비 요청을 기다리지 않아요", SRV, 3, 29))
o.append(note_box(96, 700, 1728, b("지금까지 만든 쇼핑몰 API의 함수는 모두 def였어요. ") + "그래서 요청이 동시에 와도 데이터베이스의 응답을 기다리는 동안 서로 막지 않았어요. " + m("async", RED) + "를 붙인다고 빨라지지는 않아요.", RC, 4, 32))
o.append(caption(850, "나머지 코드가 같은데 결과가 다른 이유는 두 함수가 실행되는 곳이 달라서예요", 5, size=36))
W("remove", o, "함수 앞의 async 하나만 지웠는데 세 요청이 모두 1초 만에 끝났어요. 파일을 저장하면 fastapi dev가 서버를 다시 시작하니 바로 재 볼 수 있어요. 상품 목록은 0.02초예요. time.sleep(1)은 그대로 있으니 한 요청이 걸리는 시간은 여전히 1초이고, 세 번의 1초가 같은 시간에 겹친 결과예요. 3강부터 13강까지 만든 함수는 모두 def라서 지금까지는 이런 문제가 생기지 않았어요. async를 붙이면 빨라진다고 생각하기 쉽지만, 붙이기만 하면 이번처럼 느려지기도 해요. 이유는 2파트에서 그림으로 설명해요.")

# =====================================================================================================================
# Part 2: waiting and computing
# =====================================================================================================================
P2 = "2. 동시 처리와 병렬 처리의 차이"
o = [sec("two")] + head(P2, "기다리는 시간을 겹치는 동시 처리, 계산을 나누는 병렬 처리")
for k, (t_, q, c, ex, en) in enumerate((("동시 처리", "한 작업이 응답을 기다리는 동안 다른 작업을 시작해요", WAITC, "다른 서버에 요청, 데이터베이스 조회, 파일 읽기", "concurrency"), ("병렬 처리", "코어 여러 개가 같은 순간에 각자 계산해요", CALC, "매출 합계 계산, 사진 크기 줄이기, 압축", "parallelism"))):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:196px;width:844px;height:640px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px"></div>')
    o.append(p(f"position:absolute;left:{x + 40}px;top:222px;font-size:46px;font-weight:900;color:{c};white-space:nowrap", f'{t_} <span style="font-size:26px;font-weight:700;color:{SUB}">{en}</span>', fade(k + 1)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:292px;width:770px;font-size:29px;color:{INK}", q, fade(k + 1)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:772px;width:770px;font-size:27px;color:{SUB}", "예: " + ex, fade(k + 1)))
def job(x, y, w, h, c, t_, sub, attrs="", fill="#FFFFFF", fg=None):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:4px solid {c};border-radius:14px;background:{fill};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
            + p(f"font-size:26px;font-weight:700;color:{fg or c};white-space:nowrap", t_) + (p(f"font-size:21px;color:{fg or SUB};white-space:nowrap", sub) if sub else "") + '</div>')
o.append(job(130, 508, 170, 112, INK, "스레드 1개", "요청 보내기", fade(1)))
for k, t_ in enumerate(("빠른배송", "동네배송", "새벽배송")):
    yy = 380 + k * 128
    o.append(arrow(306, 564, 476, yy + 50, WAITC, 1, 5, 18, dash=True))
    o.append(job(490, yy, 220, 100, WAITC, t_, "응답 대기 중", fade(1)))
o.append(p(f"position:absolute;left:730px;top:500px;width:200px;font-size:25px;line-height:1.45;color:{SUB};word-break:keep-all", "응답을 기다리는 동안 다음 요청을 보내요", fade(1)))
for k in range(3):
    x_ = 1040 + k * 262
    o.append(job(x_, 430, 200, 100, INK, f"코어 {k + 1}", None, fade(2)))
    o.append(job(x_, 556, 200, 84, CALC, "계산 중", None, fade(2), CALC, "#FFFFFF"))
    o.append(p(f"position:absolute;left:{x_}px;top:654px;width:200px;text-align:center;font-size:24px;font-weight:700;color:{INK}", f"작업 {k + 1}", fade(2)))
o.append(caption(876, "먼저 " + b("응답을 기다리는 시간인지, 계산하는 시간인지", RC) + "부터 구분해요", 3, size=36))
W("two", o, "왼쪽이 동시 처리예요. 스레드 하나가 빠른배송에 요청을 보내고, 응답을 기다리는 동안 동네배송과 새벽배송에도 요청을 보내요. 기다리는 시간이 겹쳐서 전체 시간이 줄어요. 오른쪽은 병렬 처리예요. 계산하는 동안에는 CPU가 계속 일해서 겹칠 시간이 없어요. 빨라지려면 코어 여러 개가 나눠서 계산해야 해요. 코어는 CPU 안에서 실제로 계산을 하는 부품이에요. 앞에서 느렸던 배송비 조회는 응답을 기다리는 작업인데 그 시간을 겹치지 못한 경우예요. 매출 합계처럼 CPU가 계속 일하는 작업은 5파트에서 다뤄요. 이 장은 설명용 그림이에요.")

o = [sec("where")] + head(P2, "async def는 이벤트 루프 하나, def는 스레드 40개")
o.append(nbox(96, 440, 250, 150, "요청", REQ, "동시에 여러 개", None, fs=36))
o.append(f'<div style="position:absolute;left:470px;top:196px;width:1354px;height:640px;box-sizing:border-box;border:4px solid {SRV};border-radius:20px;background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:500px;top:212px;font-size:27px;font-weight:700;color:{SRV}", "FastAPI 서버 (프로세스 하나)"))
o.append(arrow(350, 480, 520, 370, OR, 1, 6, 20))
o.append(arrow(350, 550, 520, 640, SRV, 2, 6, 20))
o.append(f'<div{fade(1)} style="position:absolute;left:530px;top:276px;width:1260px;height:200px;box-sizing:border-box;border-radius:14px;background:#FBF3E6;border:3px solid {OR}"></div>')
o.append(p(f"position:absolute;left:560px;top:294px;font-size:32px;font-weight:700;color:{OR};white-space:nowrap", m("async def", OR) + '&#160; 이벤트 루프 하나', fade(1)))
for k in range(3):
    o.append(f'<div{fade(1)} style="position:absolute;left:{560 + k * 200}px;top:366px;width:184px;height:76px;border-radius:12px;background:{OR if k == 0 else "#E9D5B4"};display:flex;align-items:center;justify-content:center">' + p(f"font-size:25px;font-weight:700;color:{'#FFFFFF' if k == 0 else INK}", ("실행 중", "다음", "그다음")[k]) + '</div>')
o.append(p(f"position:absolute;left:1190px;top:356px;width:580px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", "함수가 await로 기다리는 동안 다음 함수를 실행해요. " + m("time.sleep", RED) + "은 이벤트 루프를 막아요", fade(1)))
o.append(f'<div{fade(2)} style="position:absolute;left:530px;top:506px;width:1260px;height:300px;box-sizing:border-box;border-radius:14px;background:#EAF5EE;border:3px solid {SRV}"></div>')
o.append(p(f"position:absolute;left:560px;top:524px;font-size:32px;font-weight:700;color:{SRV};white-space:nowrap", m("def", SRV) + '&#160; 스레드 40개', fade(2)))
o.append(f'<div{fade(2)} style="position:absolute;left:560px;top:592px;width:600px;display:flex;flex-direction:row;flex-wrap:wrap;gap:12px">' + "".join(f'<div style="width:46px;height:36px;border-radius:8px;background:{SRV if k < 3 else "#B9DCC6"}"></div>' for k in range(40)) + '</div>')
o.append(p(f"position:absolute;left:1190px;top:592px;width:580px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", "요청 하나를 스레드 하나가 맡아요. 하나가 기다려도 나머지 스레드가 다른 요청을 처리해요", fade(2)))
o.append(caption(872, "앞에서는 " + m("async def", OR) + " 안에서 " + m("time.sleep", RED) + "으로 기다려서 하나뿐인 이벤트 루프를 막았어요", 3, size=32))
W("where", o, "def와 async def는 실행되는 곳이 달라요. async def 함수는 모두 이벤트 루프 하나에서 실행돼요. 이벤트 루프는 함수를 한 번에 하나씩 실행하다가, 함수가 await로 응답을 기다리기 시작하면 다음 함수를 실행해요. time.sleep은 await 없이 기다려서, 끝날 때까지 이벤트 루프가 다른 함수를 실행하지 못해요. 이렇게 다른 실행을 막는 것을 블로킹이라고 해요. def 함수는 FastAPI가 스레드에 맡겨요. 스레드는 한 프로세스 안에서 코드를 실행하는 단위예요. 40개까지 쓰기 때문에 요청 세 개가 와도 스레드 세 개가 하나씩 처리해요. 상품 목록도 def인데 앞에서 함께 느려진 이유는, 이벤트 루프가 막혀 있어서 요청을 스레드에 넘기지 못했기 때문이에요. FastAPI 공식 문서의 Concurrency and async / await를 2026년 12월 28일에 확인했고, 40은 FastAPI가 쓰는 AnyIO의 기본값이에요.")

o = [sec("forty")] + head(P2, "def가 동시에 처리하는 요청은 40개까지")
f4, f5 = secs("sleep_def", 2), secs("sleep_def", 3)
t1 = T(96, 196, 800, ask_rows("sleep_def", 2) + ask_rows("sleep_def", 3), 26, "다른 터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(2, 5, f"{f5[1]:.1f}초", RED))
o.append(p(f"position:absolute;left:960px;top:200px;font-size:30px;font-weight:700;color:{INK}", "요청 50개를 동시에 보냈을 때"))
o.append(f'<div{STAGGER(1, 18)} style="position:absolute;left:960px;top:256px;width:864px;display:flex;flex-direction:row;flex-wrap:wrap;gap:14px">'
         + "".join(f'<div style="width:73px;height:60px;border-radius:12px;box-sizing:border-box;background:{SRV if k < 40 else "#FFFFFF"};border:4px solid {SRV if k < 40 else RED};display:flex;align-items:center;justify-content:center">' + p(f"font-size:24px;font-weight:700;color:{'#FFFFFF' if k < 40 else RED}", str(k + 1)) + '</div>' for k in range(50)) + '</div>')
o.append(p(f"position:absolute;left:960px;top:634px;width:864px;font-size:29px;line-height:1.5;color:{INK}", b("40개", SRV) + "는 스레드를 바로 받아 1초, " + b("10개", RED) + "는 빈 스레드를 기다려 2초", fade(2)))
o.append(note_box(96, t1.top + t1.h + 50, 800, b("한 요청이 3초씩 걸린다면") + "<br>41번째 요청부터는 3초를 더 기다려요. 스레드를 모두 쓰고 있으면 상품 목록도 함께 느려져요.", OR, 3, 29))
o.append(caption(790, "응답을 기다리는 요청이 많으면 스레드를 늘리기보다 이벤트 루프에서 await로 기다려요", 4, size=33))
o.append(why("스레드가 응답을 기다리느라 묶여 있지 않게 하려고 async와 await를 써요.", 5))
W("forty", o, "def 함수는 요청을 40개까지 동시에 처리하고, 41번째부터는 빈 스레드가 생길 때까지 기다려요. 40개를 보내면 모두 1초, 50개를 보내면 가장 늦은 응답은 2초쯤이에요. 앞의 40개가 끝나야 남은 10개가 스레드를 받아요. 작은 쇼핑몰이라면 40개로도 충분해요. 하지만 한 요청이 3초씩 걸리고 요청이 몰리면 스레드 40개가 모두 응답을 기다리기만 하는 순간이 생겨요. 이때는 상품 목록처럼 금방 끝나는 요청도 스레드를 받지 못해요. 스레드 수를 늘리는 방법도 있지만, 응답을 기다리는 작업이라면 스레드를 차지하지 않는 await가 더 알맞아요. 3파트에서 다른 서버에 실제로 요청을 보내면서 써 봐요.")

# =====================================================================================================================
# Part 3: asking another company
# =====================================================================================================================
P3 = "3. 택배사 서버에 배송비 요청하기"
o = [sec("fee")] + head(P3, "택배사 세 곳을 대신하는 9000번 포트의 배송비 서버")
t1 = T(96, 196, 1728, [("cmd", SC["fee_on"][0]["cmd"]), ("out", clean(SC["fee_on"][0]["out"]))], 28, "세 번째 터미널 · 배송비 서버")
o.append(t1.html())
o.append(t1.under(1, 1, "9000", OR))
rows = []
for r in SC["fee_curl"]:
    rows += [("cmd", r["cmd"]), ("out", clean(r["out"]))]
t2 = T(96, t1.top + t1.h + 26, 1060, rows, 26, "다른 터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(note_box(1210, t2.top + 10, 614, b("내려받아 실행만 해요") + "<br>" + m("fee_server.py", OR) + "는 나눠 드리는 파일이에요. 택배사마다 1초 뒤에 응답해요", OR, 1, 28))
o.append(note_box(1210, t2.top + 180, 614, b("실제 API와 요청 방법이 같아요") + "<br>실제 택배사의 API도 주소로 요청을 받고 JSON으로 응답해요", REQ, 1, 28))
yy = 810
for x_, nm, c_, sb in ((96, "터미널", CLI, "ask.py"), (760, "쇼핑몰 API", SRV, "8000번"), (1424, "택배사 서버", OR, "9000번")):
    o.append(nbox(x_, yy, 400, 120, nm, c_, sb, 2, fs=32))
o.append(arrow(506, yy + 60, 750, yy + 60, CLI, 2, 6, 20))
o.append(arrow(1170, yy + 60, 1414, yy + 60, SRV, 3, 6, 20))
o.append(p(f"position:absolute;left:1170px;top:{yy + 84}px;width:244px;text-align:center;font-size:25px;font-weight:700;color:{SRV}", "여기를 만들어요", fade(3)))
W("fee", o, "1초 대기로 대신했던 부분을 실제 요청으로 바꿔요. 실제 택배사의 API를 쓰려면 계약이 필요해서, 세 곳을 대신할 서버를 파일로 나눠 드려요. 터미널을 하나 더 열어 실행해 두면 되고, 코드는 읽지 않아도 괜찮아요. 9000번 포트에서 빠른배송, 동네배송, 새벽배송이 각각 1초 뒤에 응답해요. 쇼핑몰 API는 고객의 요청을 받을 때는 서버이고, 택배사에 요청할 때는 클라이언트예요. 지금까지 curl로 보내던 요청을 파이썬 코드에서 보내는 거예요. 주소는 localhost 대신 127.0.0.1로 적었어요. 둘 다 내 컴퓨터를 가리키지만, 127.0.0.1은 이름을 주소로 바꾸는 과정이 없어서 시간을 더 고르게 잴 수 있어요.")

SD = F["d/seq_def"]
o = [sec("seqdef")] + head(P3, "httpx2로 세 곳에 차례로 요청하면 3초가 걸려요")
u_ = SC["uv_add"][0]
t0 = T(96, 190, 700, [("cmd", u_["cmd"])], 27, "터미널 · shop-api")
o.append(t0.html())
o.append(note_box(840, 196, 984, m("httpx2", MAG) + "는 파이썬에서 다른 서버에 요청을 보내는 패키지예요. requests와 사용법이 비슷하고, httpx를 이어받아 await도 지원해요", MAG, None, 27))
a_, z_ = rng(SD, "@router.get")
ed = PYED(96, t0.top + t0.h + 24, 1100, SD, a_, z_, 28)
o.append(ed.html())
i_ = ed.find("httpx2.get")
o.append(ed.lsp(1, i_, 1, MAG))
o.append(ed.lsp(2, i_ + 1, 1, RESP))
o.append(lspot_off(3))
o.append(note_box(1240, ed.top + 60, 584, m("httpx2.get(주소)", MAG) + "<br>요청을 보내고 응답이 올 때까지 기다려요", MAG, 1, 28))
o.append(note_box(1240, ed.top + 210, 584, m("res.json()", RESP) + "<br>응답의 JSON을 파이썬 값으로 바꿔요. 12강의 테스트에서도 썼어요", RESP, 2, 28))
t1 = T(96, ed.top + ed.h + 24, 1100, ask_rows("seq_def", 0), 28, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, f"{secs('seq_def', 0)[0]:.1f}초", RED))
o.append(note_box(1240, t1.top + 16, 584, "요청 하나인데 " + b("1초 + 1초 + 1초", RED) + "가 걸려요", RED, 3, 30))
W("seqdef", o, "먼저 가장 짧은 코드로 써 봐요. for문으로 세 주소를 하나씩 httpx2.get에 넘기고, 응답을 리스트에 추가해요. httpx2는 fastapi[standard]와 함께 이미 설치돼 있지만, 우리 코드에서 직접 쓰는 패키지라 uv add로 pyproject.toml에 적어 둬요. 인터넷 예제에는 requests나 httpx가 많아요. requests는 await를 지원하지 않아요. httpx2는 httpx를 Pydantic 팀이 이어서 만드는 패키지라 사용법이 거의 같고, FastAPI 공식 문서의 예제도 httpx2를 써요. 12강에서 TestClient가 반환한 res도 이 패키지의 응답이라 json()과 status_code를 이미 써 봤어요. 결과는 3초예요. 요청을 하나만 보냈는데도 택배사 세 곳의 응답을 차례로 기다리느라 3초가 걸렸어요.")

AS = F["d/seq_async"]
o = [sec("await")] + head(P3, "await로 응답을 기다리는 동안 다른 요청을 처리해요")
a_, z_ = rng(AS, "@router.get")
ed = PYED(96, 196, 1728, AS, a_, z_, 30)
o.append(ed.html())
i1, i2, i3 = ed.find("async def"), ed.find("async with"), ed.find("await")
o.append(ed.boxw(1, i1, "async", OR))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "이 함수 안에서 await를 써요", lt(OR), 1, 27))
o.append(ed.under(2, i2, "httpx2.AsyncClient", MAG))
o.append(ed.boxw(3, i3, "await", CLI))
o.append(tag(ed.end(i3) + 40, ed.cy(i3), "기다리는 동안 다른 요청을 처리해요", lt(CLI), 3, 27))
yy = ed.top + ed.h + 34
NT = [("async def", "안에서 await를 쓸 수 있는 함수예요. 자바스크립트 12강의 async function과 같은 뜻이에요", OR, 1),
      ("AsyncClient", "await로 요청을 보내는 객체예요. 블록이 끝나면 연결을 닫고, with 앞에 async를 붙여요", MAG, 2),
      ("await", "응답이 올 때까지 이 함수만 멈춰요. 그동안 서버는 다른 요청을 처리해요", CLI, 3)]
o.append(f'<div style="position:absolute;left:96px;top:{yy}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise(od)} style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:300px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", t) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for t, d, c, od in NT) + '</div>')
o.append(why("응답을 기다리는 동안 스레드를 차지하지 않아서, 이벤트 루프 하나로 여러 요청을 처리해요.", 4))
W("await", o, "await는 응답이 올 때까지 이 함수를 멈추고, 그동안 이벤트 루프가 다른 함수를 실행하게 해요. time.sleep은 기다리는 동안 이벤트 루프를 막았지만 await는 막지 않아요. await는 async def 안에서만 써요. AsyncClient는 httpx2에서 await와 함께 요청을 보낼 때 쓰는 클래스예요. async with는 8강에서 배운 with처럼 블록이 끝나면 연결을 닫아요. base_url에 주소의 앞부분을 적어 두면 get에는 뒤의 경로만 적어요. 자바스크립트 12강의 async, await와 모양도 뜻도 비슷한데 한 가지가 달라요. 파이썬에서는 async def로 만든 함수를 await 없이 호출하면 아예 실행되지 않아요. 6파트에서 이 오류를 직접 봐요.")

sa1, sa3 = secs("seq_async", 0), secs("seq_async", 1)
o = [sec("still")] + head(P3, "상품 목록은 막지 않지만, 배송비 응답은 아직 3초예요")
t1 = T(96, 196, 1000, ask_rows("seq_async", 1), 27, "다른 터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(1, t1.find("/products  200"), clean(SC["seq_async"][1]["out"]).split("\n")[-1].split()[-1], SRV))
o.append(t1.box(2, t1.find("1번째 응답"), f"{sa3[0]:.1f}초", RED))
o.append(note_box(1160, 206, 664, b("상품 목록은 0.02초", SRV) + "<br>배송비를 기다리는 동안 먼저 처리했어요", SRV, 1, 30))
o.append(note_box(1160, 340, 664, b("배송비는 3초 그대로", RED) + "<br>빠른배송의 응답을 받은 다음에야 동네배송에 요청해요", RED, 2, 30))
sq = FACTS["lines"]["seq"]["asks"]
base_ = sq[0][1]
NM = {"/quick": ("빠른배송", CLI), "/town": ("동네배송", SRV), "/dawn": ("새벽배송", OR)}
L = Line(96, 560, 1660, 3.5, 3, labw=330, rowh=88)
o.append(L.grid())
for k, (pt_, a, z) in enumerate(sq):
    o.append(L.name(k, NM[pt_][0], NM[pt_][1]))
    o.append(L.bar(k, a - base_, z - base_, NM[pt_][1], "응답 대기", 3, delay=k * 350))
o.append(L.end(2, sq[2][2] - base_, "3초", RED, 3))
o.append(caption(940, "await를 세 번 이어 쓰면 하나씩 기다려요. 시간을 겹치려면 요청 세 개를 함께 시작해야 해요", 4, size=32))
W("still", o, "async와 await로 바꿔도 배송비 응답은 3초 그대로예요. 달라진 것은 다른 요청의 응답 시간이에요. 배송비 요청 세 개를 처리하는 동안 상품 목록이 0.02초에 열렸고, 배송비 요청끼리도 서로 기다리지 않아서 셋 다 3초예요. 한 요청 안에서는 for문이 한 택배사의 응답을 받은 다음에야 다음 요청을 보내요. 그래서 막대 세 개가 계단처럼 이어져요. 택배사 세 곳의 배송비는 서로 상관이 없으니 요청을 함께 보내도 돼요. 막대는 배송비 서버가 요청을 받은 시각과 응답한 시각으로 그렸어요.")

# =====================================================================================================================
# Part 4: all at once
# =====================================================================================================================
P4 = "4. 세 곳에 동시에 요청하기"
GA = F["d/gather"]
g1 = secs("gather", 0)
o = [sec("gather")] + head(P4, "asyncio.gather로 묶으면 3초가 1초로 줄어요")
a_, z_ = rng(GA, "async def ask")
ed = PYED(96, 190, 1120, GA, a_, z_, 27)
o.append(ed.html())
i_ = ed.find("async def ask")
o.append(ed.lsp(1, i_, 3, OR))
i_ = ed.find("asyncio.gather(")
o.append(ed.lsp(2, i_, 5, CLI))
o.append(lspot_off(3))
o.append(note_box(1260, ed.ly(0), 564, b("한 곳에 요청하는 함수", OR) + "<br>요청하고 응답을 받는 코드를 " + m("ask", OR) + " 함수로 옮겼어요", OR, 1, 29))
o.append(note_box(1260, ed.ly(i_) - 40, 564, m("asyncio.gather", CLI) + "<br>괄호 안의 작업을 모두 시작하고, 다 끝나면 결과를 리스트로 반환해요. " + m("asyncio", CLI) + "는 파이썬 표준 라이브러리예요", CLI, 2, 29))
t1 = T(96, ed.top + ed.h + 26, 1120, ask_rows("gather", 0), 28, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, f"{g1[0]:.1f}초", SRV))
o.append(big(1260, t1.top + 10, 260, f"{sa1[0]:.0f}", "초", "차례로 요청", RED, 3, size=80))
o.append(big(1540, t1.top + 10, 284, f"{g1[0]:.0f}", "초", "동시에 요청", SRV, 3, size=80))
W("gather", o, "택배사 세 곳에 동시에 요청하면 3초가 1초로 줄어요. 먼저 한 곳에 요청하고 응답을 반환하는 코드를 ask 함수로 옮겼어요. gather는 괄호 안의 작업을 모두 시작하고, 다 끝나면 결과를 리스트 하나로 반환해요. 자바스크립트 12강의 Promise.all과 같은 역할이에요. 괄호 안의 ask 앞에는 await를 붙이지 않아요. 붙이면 그 자리에서 응답을 기다려서 다시 차례로 요청하게 돼요. await는 gather 앞에 한 번만 써요. 코드 맨 위에는 import asyncio 한 줄을 추가해요.")

ga = FACTS["lines"]["gather"]["asks"]
o = [sec("overlap")] + head(P4, "전체 시간은 가장 늦게 응답한 곳에 맞춰져요")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:31px;font-weight:700;color:{RED}", "차례로 · for와 await"))
L1 = Line(96, 244, 1660, 3.5, 3, labw=330, rowh=78)
o.append(L1.grid())
for k, (pt_, a, z) in enumerate(sq):
    o.append(L1.name(k, NM[pt_][0], NM[pt_][1]))
    o.append(L1.bar(k, a - base_, z - base_, NM[pt_][1], "1초", 1, delay=k * 400))
o.append(L1.end(2, sq[2][2] - base_, "3초", RED, 1, size=40))
o.append(p(f"position:absolute;left:96px;top:574px;font-size:31px;font-weight:700;color:{SRV}", "동시에 · asyncio.gather", fade(2)))
L2 = Line(96, 636, 1660, 3.5, 3, labw=330, rowh=78)
o.append(L2.grid())
gb = min(a for _, a, _ in ga)
for k, pt_ in enumerate(("/quick", "/town", "/dawn")):
    a, z = next((a, z) for q, a, z in ga if q == pt_)
    o.append(L2.name(k, NM[pt_][0], NM[pt_][1]))
    o.append(L2.bar(k, a - gb, z - gb, NM[pt_][1], "1초", 2))
o.append(L2.end(1, 1.02, "1초", SRV, 2, size=40))
o.append(box(3, L2.x(0) - 12, L2.y(0) - 8, L2.x(1) - L2.x(0) + 24, 3 * 78 + 4, SRV, 5, 14))
o.append(p(f"position:absolute;left:{L2.x(1.55):.0f}px;top:{L2.y(1) - 14:.0f}px;width:680px;padding:6px 16px;background:#F6F5F1;font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", "기다리는 시간 세 번이 같은 1초에 겹쳤어요.<br>열 곳에 요청해도 가장 느린 곳만큼 걸려요", rise(3)))
W("overlap", o, "차례로 요청하면 걸린 시간을 모두 더하고, 동시에 요청하면 가장 느린 곳만큼 걸려요. 위아래 막대는 길이가 같아요. 택배사 한 곳이 응답하는 데는 똑같이 1초가 걸리고, 그 시간을 겹쳤을 뿐이에요. 그래서 택배사가 하나 늘어도 1초 안팎이에요. 대신 한 곳만 느려져도 전체가 그만큼 늦어져요. 이 문제는 두 장 뒤에서 다뤄요. 실제 서비스에서는 상대 서버에 요청을 한꺼번에 수백 개 보내면 막힐 수 있으니, 택배사가 정한 요청 횟수를 지켜요. 막대는 배송비 서버가 기록한 시각으로 그렸고, 첫 요청이 도착한 순간이 0초예요.")

o = [sec("order")] + head(P4, "응답이 온 순서와 상관없이 적은 순서대로 받아요")
r_ = SC["gather"][2]
t1 = T(96, 200, 1728, [("cmd", r_["cmd"]), ("out", clean(r_["out"]))], 26, "다른 터미널 · shop-api")
o.append(t1.html())
for k, (t_, c_) in enumerate((("빠른배송", CLI), ("동네배송", SRV), ("새벽배송", OR))):
    o.append(t1.under(1, 1, t_, c_))
fin = [q for q, _, _ in ga]
yy = 440
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:30px;font-weight:700;color:{INK}", "배송비 서버가 응답한 순서", fade(2)))
o.append(p(f"position:absolute;left:96px;top:{yy + 210}px;font-size:30px;font-weight:700;color:{INK}", "gather의 결과 순서", fade(3)))
for k, q in enumerate(fin):
    o.append(f'<div{fade(2)} style="position:absolute;left:{560 + k * 420}px;top:{yy - 20}px;width:360px;height:90px;border-radius:14px;background:#FFFFFF;border:4px solid {NM[q][1]};box-sizing:border-box;display:flex;align-items:center;justify-content:center">' + p(f"font-size:32px;font-weight:700;color:{NM[q][1]}", NM[q][0]) + '</div>')
for k, q in enumerate(("/quick", "/town", "/dawn")):
    j = fin.index(q)
    o.append(arrow(560 + j * 420 + 180, yy + 76, 560 + k * 420 + 180, yy + 180, NM[q][1], 3, 5, 18))
    o.append(f'<div{fade(3)} style="position:absolute;left:{560 + k * 420}px;top:{yy + 190}px;width:360px;height:90px;border-radius:14px;background:{NM[q][1]};display:flex;align-items:center;justify-content:center">' + p("font-size:32px;font-weight:700;color:#FFFFFF", NM[q][0]) + '</div>')
o.append(note_box(96, 790, 1728, "그래서 " + m("quick, town, dawn = await asyncio.gather(…)", CLI) + "처럼 변수 세 개로 받아도 섞이지 않아요. 먼저 끝난 응답부터 처리하려면 다른 함수를 써야 해요.", CLI, 4, 31))
W("order", o, f"gather는 응답이 온 순서와 상관없이 괄호 안에 적은 순서대로 결과를 반환해요. 이번 기록에서는 {NM[fin[0]][0]}이 가장 먼저 응답했어요. 차이가 100분의 1초도 안 돼서 잴 때마다 순서가 바뀌지만, 결과는 늘 빠른배송, 동네배송, 새벽배송 순서예요. 택배사 이름으로 다시 정렬할 필요가 없어요. 파이썬 공식 문서의 asyncio.gather 설명에도 결과는 넣은 순서라고 적혀 있어요. 2026년 12월 28일에 확인했어요. 같은 문서에 나오는 TaskGroup은 작업 하나가 실패하면 나머지를 취소해서, 응답한 곳의 결과만 모으려는 이번 코드에는 gather가 맞아요.")

o = [sec("slow")] + head(P4, "한 곳이 10초 걸리면 5초 뒤에 요청 전체가 500으로 끝나요")
sl = SC["slow"][1]
log = [l for l in sl["server"]]
t1 = T(96, 196, 1728, [("cmd", "uv run fee_server.py 10")], 27, "세 번째 터미널 · 새벽배송만 10초 뒤에 응답")
o.append(t1.html())
o.append(t1.box(1, 0, "10", OR))
t2 = T(96, t1.top + t1.h + 24, 820, ask_rows("slow", 0), 30, "다른 터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(t2.box(2, 1, f"500  {secs('slow', 0)[0]:.1f}초", RED))
t3 = S_(960, t2.top, 864, [log[0], log[1], f"(중간 {len(log) - 3}줄은 줄였어요)", log[-1]], 25, "서버 터미널", fade(2))
o.append(t3.html())
o.append(t3.box(2, len(t3.lines) - 1, "ReadTimeout", RED))
yy = max(t2.top + t2.h, t3.top + t3.h) + 46
o.append(note_box(96, yy, 830, b("5초가 걸린 이유") + "<br>httpx2의 기본 제한 시간이에요. 5초 동안 응답이 없으면 " + m("ReadTimeout", RED) + " 오류를 내요.", OR, 3, 30))
o.append(note_box(990, yy, 834, b("결과가 하나도 없는 이유") + "<br>작업 하나에서 오류가 나면 gather도 같은 오류를 내요. 1초 만에 온 두 응답도 받지 못해요.", RED, 3, 30))
o.append(caption(yy + 220, "두 곳은 1초 만에 응답했는데, 고객은 5초를 기다리고도 배송비를 하나도 못 봤어요", 4, size=36))
W("slow", o, "새벽배송만 10초가 걸리게 실행했더니, 배송비 요청이 5초 뒤에 500으로 끝났어요. 실제로도 다른 회사의 서버는 느려지거나 꺼지는 날이 있고, 그날은 우리 화면도 함께 고장 나요. 5초는 httpx2의 기본 제한 시간이에요. 제한이 없었다면 10초를 다 기다렸을 거예요. 서버 터미널에는 긴 오류가 나오고, 맨 아래 줄이 httpx2.ReadTimeout이에요. gather는 작업 하나에서 오류가 나면 그 오류를 바로 내고 다른 결과는 반환하지 않아요. 빠른배송과 동네배송은 1초 만에 응답했는데도 고객에게 전달되지 않았어요.")

o = [sec("limit")] + head(P4, "제한 시간은 2초, 화면에는 응답한 곳의 배송비만")
a_, z_ = rng(DLV, "async def get_client")
ed = PYED(96, 180, 1130, DLV, a_, z_, 20, lh=1.55)
o.append(ed.html())
i1, i2, i3, i4 = ed.find("timeout=2"), ed.find("try:"), ed.find("if answer is not None"), ed.find("Depends(get_client)")
o.append(ed.boxw(1, i1, "timeout=2", OR))
o.append(ed.tint(2, i2, 5, RED, 0.20))
o.append(ed.under(3, i3, "if answer is not None", SRV))
o.append(ed.boxw(4, i4, "Depends(get_client)", PUR))
x_ = 1270
o.append(note_box(x_, 190, 554, m("timeout=2", OR) + "<br>2초 동안 응답이 없으면 그만 기다려요", OR, 1, 28))
o.append(note_box(x_, 320, 554, m("httpx2.HTTPError", RED) + "<br>늦은 응답, 꺼진 서버, 500 응답을 한 번에 처리해요. 그 택배사의 결과는 " + m("None", RED) + "이에요", RED, 2, 28))
o.append(note_box(x_, 526, 554, m("raise_for_status()", RED) + "<br>응답이 왔어도 404나 500이면 오류로 바꿔요", RED, 2, 28))
o.append(note_box(x_, 670, 554, b("응답한 곳만", SRV) + "<br>None을 빼고 남은 결과만 반환해요", SRV, 3, 28))
o.append(note_box(x_, 800, 554, m("Depends(get_client)", PUR) + "<br>AsyncClient를 의존성으로 옮겨서 테스트에서 가짜로 바꿔요", PUR, 4, 28))
W("limit", o, "느린 택배사를 끝까지 기다리지 않고 2초로 제한해요. AsyncClient에 timeout=2를 적으면 여기서 보내는 요청마다 적용돼요. 정확히는 서버에 연결할 때 2초까지, 연결한 뒤에는 데이터가 오지 않는 상태로 2초까지 기다려요. ask 안에서는 오류를 잡아 None을 반환해요. 오류가 gather까지 올라가지 않으니 다른 택배사의 결과를 그대로 받아요. raise_for_status는 상태 코드가 400번대나 500번대면 오류를 내는 함수예요. 이 줄을 빼면 고장 난 택배사의 오류 안내가 배송비 자리에 들어가요. 마지막 줄에서는 None을 뺀 결과만 반환해요. 응답 모델은 list[Fee]이고, Fee에는 company와 fee 두 필드가 있어요. 화면의 코드가 delivery.py의 완성 코드예요.")

sw, lm = FACTS["lines"]["slow"], FACTS["lines"]["limit"]
o = [sec("two_fees")] + head(P4, "제한 시간을 정하면 2초 만에 두 곳의 배송비를 보여 줘요")
L = Line(96, 210, 1660, 5.5, 3, labw=330, rowh=74)
o.append(p(f"position:absolute;left:1400px;top:150px;font-size:26px;font-weight:700;color:{SUB};text-align:right;width:424px", "새벽배송은 10초 뒤에 응답해요"))
o.append(L.grid())
for k, q in enumerate(("/quick", "/town", "/dawn")):
    o.append(L.name(k, NM[q][0], NM[q][1]))
lb, sb_ = min(a for _, a, _ in lm["asks"]), min(a for _, a, _ in sw["asks"])   # the first question reaches the fee server
for k, q in enumerate(("/quick", "/town")):
    a, z = next((a, z) for r, a, z in lm["asks"] if r == q)
    o.append(L.bar(k, a - lb, z - lb, NM[q][1], "응답 1초", 1))
o.append(L.bar(2, 0, lm["end"] - lb, OR, "2초까지만 대기", 1))
o.append(L.bar(2, lm["end"] - lb + 0.02, sw["end"] - sb_, None, "제한 시간을 안 정했을 때 더 기다린 3초", 2, ghost=True))
xx = L.x(2)
o.append(f'<div{fade(1)} style="position:absolute;left:{xx - 2:.0f}px;top:{L.top - 14}px;width:5px;height:{3 * 74 + 20}px;background:{RED}"></div>')
lr = SC["limit"]
t1 = T(96, 530, 1728, ask_rows("limit", 0) + [("cmd", lr[1]["cmd"]), ("out", clean(lr[1]["out"]))], 28, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, f"200  {secs('limit', 0)[0]:.1f}초", SRV))
o.append(table(96, t1.top + t1.h + 26, 1728, [("새벽배송이 느린 날", 560), ("기다린 시간", 420), ("고객이 본 내용", 748)], [["timeout과 except가 없을 때", "5초", "Internal Server Error"], ["timeout=2와 except가 있을 때", "2초", "빠른배송 3,500원, 동네배송 3,000원"]], 28, 66, attrs=fade(4), colors={(0, 2): RED, (1, 2): SRV, (0, 1): RED, (1, 1): SRV}))
W("two_fees", o, "제한 시간을 정했더니 2초 만에 두 곳의 배송비가 나와요. 새벽배송은 아직 응답하지 않았지만 우리 서버는 더 기다리지 않고 응답을 보냈어요. 2초는 우리가 고른 값이에요. 평소에 1초 걸리는 요청이라 여유를 조금 뒀어요. 너무 짧게 정하면 정상 응답도 놓치고, 너무 길게 정하면 고객이 기다리다 화면을 닫아요. 배송비는 한 곳이 빠져도 나머지를 보여 주면 되니 이렇게 처리해요. 결제처럼 빠지면 안 되는 요청은 실패했다고 고객에게 알려야 해요. 막대는 배송비 서버와 ask.py가 잰 시간으로 그렸어요.")

nb = SC["nobody"][0]
o = [sec("nobody")] + head(P4, "세 곳이 모두 꺼져 있으면 빈 목록으로 응답해요")
ol = [l for l in clean(nb["out"]).split("\n")]
t1 = T(96, 200, 1728, [("cmd", nb["cmd"]), ("ok", ol[0]), ("out", ol[-1])], 32, "다른 터미널 · 배송비 서버를 Ctrl+C로 끈 뒤")
o.append(t1.html())
o.append(t1.mark(1, 2, "[]", OR))
o.append(tag(t1.xs(2, "[]") + 40, t1.y(2), "응답한 곳이 없어요", lt(OR), 1, 30))
for k, (t_, q, a, c) in enumerate((("화면에서 할 일", "빈 목록일 때 보여 줄 안내 정하기", "배송비를 불러오지 못했다는 문구와 다시 조회하는 버튼을 보여 줘요", CLI), ("서버에서 할 일", "응답하지 않은 곳 기록하기", "지금 코드는 어디가 빠졌는지 남기지 않아요. 19강에서 기록을 추가해요", SRV))):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 2)} style="position:absolute;left:{x}px;top:490px;width:844px;height:290px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px;padding:34px 40px;display:flex;flex-direction:column;gap:18px">'
             + p(f"font-size:29px;font-weight:700;color:{c}", t_) + p(f"font-size:38px;font-weight:900;color:{INK};word-break:keep-all", q) + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", a) + '</div>')
o.append(caption(850, "오류를 None으로 바꾸면 서버 터미널에도 오류가 나오지 않아요. 문제를 알릴 방법을 따로 정해 둬요", 4, size=34))
W("nobody", o, "배송비 서버를 꺼도 쇼핑몰 서버는 200과 빈 목록으로 응답해요. 연결하지 못한 오류도 httpx2.HTTPError에 들어 있어서 세 곳의 결과가 모두 None이 됐어요. 서버에서 오류가 나지 않은 것은 좋지만, 빈 목록을 받은 화면에 아무 안내가 없으면 고객은 배송이 안 되는 쇼핑몰이라고 생각할 수 있어요. 화면에서 빈 목록일 때 보여 줄 문구를 정해 둬요. 지금 코드는 어느 택배사가 빠졌는지도 기록하지 않아요. 새벽배송이 며칠째 응답하지 않아도 모르고 지나갈 수 있어요. 기록을 남기는 방법은 19강에서 배워요. 응답 헤더는 화면에서 뺐어요.")
