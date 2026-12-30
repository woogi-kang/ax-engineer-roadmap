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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">기다리는 일은 겹치고<br>계산하는 일은 나눠요</p>']
for t_, yy in (("차례로 묻기", 330), ("한꺼번에 묻기", 640)):
    cov.append(p(f"position:absolute;left:960px;top:{yy - 62}px;font-size:28px;font-weight:700;color:#C9D2E3", t_, fade(2 if yy < 500 else 3)))
    for k, (nm, c_) in enumerate((("빠른배송", "#3E6FD8"), ("동네배송", "#2F9E5B"), ("새벽배송", "#D08A2E"))):
        x_, y_ = (960 + k * 250, yy) if yy < 500 else (960, yy + k * 74)
        cov.append(f'<div{WIPE(2 if yy < 500 else 3)}{DELAY(k * 350 if yy < 500 else 0)} style="position:absolute;left:{x_}px;top:{y_}px;width:240px;height:60px;border-radius:12px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:26px;font-weight:700;color:#FFFFFF", nm) + '</div>')
cov.append(p("position:absolute;left:1726px;top:332px;font-size:42px;font-weight:900;color:#FFFFFF;white-space:nowrap", "3초", fade(2)))
cov.append(p("position:absolute;left:1226px;top:714px;font-size:42px;font-weight:900;color:#7EE787;white-space:nowrap", "1초", fade(3)))
W("cover", cov, "오늘은 쇼핑몰 API가 여러 일을 함께 하게 만들어요. 배송 회사 세 곳에 배송비를 물으면 한 곳에 1초씩 걸려요. 차례로 물으면 3초, 한꺼번에 물으면 1초예요. 이렇게 기다리는 시간을 겹치는 것이 동시 처리예요. 계산이 오래 걸리는 일은 기다림이 아니라서 다른 방법이 필요해요. 그쪽은 병렬 처리예요. 두 가지를 직접 재면서 구분해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the third customer waits three seconds
# =====================================================================================================================
P1 = "1. 셋째 고객은 3초를 기다려요"
SA = F["d/sleep_async"]
o = [sec("three")] + head(P1, "1초 걸리는 배송비를 셋이 함께 물으면 셋째는 3초예요")
ed = PYED(96, 196, 1060, SA, 1, len(SA), 28)
o.append(ed.html())
i_ = ed.find("time.sleep")
o.append(ed.boxw(1, i_, "time.sleep(1)", OR))
o.append(tag(ed.end(i_) + 34, ed.cy(i_), "1초 쉬어요", lt(OR), 1, 26))
t1 = T(96, ed.top + ed.h + 28, 1728, ask_rows("sleep_async", 1), 27, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
i_ = t1.find("3번째 답")
o.append(t1.box(3, i_, "3.0초", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "같이 물었는데 앞의 두 명을 기다렸어요", lt(RED), 3, 26))
o.append(note_box(1200, 210, 624, b("배송비를 알려 주는 새 주소") + "<br>" + m("GET /delivery-fees", REQ) + "예요. 배송 회사에 물어보는 시간을 우선 1초 쉬기로 흉내 내요", REQ, 1, 28))
o.append(note_box(1200, 420, 624, m("ask.py", CLI) + "<br>받아서 쓰는 파일이에요. 고객 여러 명이 동시에 요청하고 답이 온 시간을 적어요", CLI, 2, 28))
W("three", o, "배송비를 알려 주는 주소를 만들었더니, 셋이 함께 물었을 때 셋째 고객이 3초를 기다려요. 실제로는 배송 회사에 물어보느라 걸리는 시간인데, 먼저 time.sleep(1)로 1초 쉬게 해서 흉내 냈어요. 함수 앞의 async는 뒤에서 배워요. 공식 문서의 예제에도 자주 보여서 그대로 따라 붙이기 쉬운 단어예요. ask.py는 나눠 드리는 파일이에요. 숫자 3은 고객 수, 그 뒤는 주소예요. Windows Git Bash에서는 새 창마다 export MSYS_NO_PATHCONV=1을 먼저 쳐요. 안 그러면 주소 앞에 C:/Program Files/Git이 붙어요. 세 요청을 거의 같은 순간에 보내고 답이 온 시간을 찍어요. 혼자 물으면 1초, 셋이 물으면 1초, 2초, 3초예요." + REALN + TIMEN)

s3 = secs("sleep_async", 2)
o = [sec("queue")] + head(P1, "서버가 쉬는 동안 다음 고객은 줄을 서요")
L = Line(96, 220, 1660, 3.5, 4, labw=330, rowh=112)
o.append(L.grid())
for k in range(3):
    o.append(L.name(k, f"고객 {k + 1}", INK, sub="/delivery-fees"))
    if k:
        o.append(L.bar(k, 0, s3[k - 1], None, "줄 서기" if k > 1 else "줄 서기", 2, ghost=True))
    o.append(L.bar(k, s3[k - 1] if k else 0, s3[k], WAITC, "내 차례 1초", 1 if k == 0 else 2, delay=300 if k else 0))
    o.append(L.end(k, s3[k], f"{s3[k]:.1f}초", RED if k == 2 else INK, 1 if k == 0 else 2))
o.append(L.name(3, "고객 4", OR, fade(3), sub="/products"))
o.append(L.bar(3, 0.1, 0.1 + s3[3], None, "상품 목록만 보려 했는데 줄 서기", 3, ghost=True))
o.append(L.end(3, 0.1 + s3[3], f"{s3[3]:.1f}초", RED, 3))
o.append(note_box(96, 770, 1728, b("배송비와 상관없는 상품 목록도 멈춰요. ", RED) + "0.1초 뒤에 상품 목록을 연 고객도 앞의 셋이 끝날 때까지 기다렸어요.", RED, 3, 31))
o.append(caption(890, "컴퓨터가 바빠서가 아니에요. 셋 다 " + b("쉬는 시간", WAITC) + "인데 겹치지 못했어요", 4, size=34))
W("queue", o, "첫 고객의 1초가 끝나야 둘째 고객의 1초가 시작돼요. 파란 막대가 내 차례, 회색 막대가 줄 서는 시간이에요. 네 번째 줄이 더 문제예요. 0.1초 뒤에 상품 목록을 연 고객은 배송비를 묻지도 않았는데 3초 가까이 기다렸어요. 이 3초 동안 서버는 계산을 하지 않았어요. 그냥 쉬고 있었어요. 막대의 길이는 uv run ask.py 3 /delivery-fees /products가 찍은 시간으로 그렸어요. 고객 번호는 답이 온 순서예요." + TIMEN)

o = [sec("remove")] + head(P1, "async 한 단어를 지우면 셋 다 1초 만에 받아요")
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
o.append(big(1160, 372, 320, f"{s3[2]:.0f}", "초", "셋째 고객, 지우기 전", RED, 2))
o.append(big(1500, 372, 324, f"{sd[2]:.0f}", "초", "셋째 고객, 지운 뒤", SRV, 2))
o.append(note_box(1160, 560, 664, "상품 목록은 " + b("0.02초", SRV) + ". 이제 줄을 서지 않아요", SRV, 3, 29))
o.append(note_box(96, 700, 1728, b("지금까지 만든 쇼핑몰 API는 모두 def였어요. ") + "그래서 여러 고객이 한꺼번에 와도 데이터베이스를 기다리는 동안 서로 막지 않았어요. " + m("async", RED) + "는 빨라지는 단어가 아니에요.", RC, 4, 32))
o.append(caption(850, "같은 코드인데 왜 다를까요? 두 함수가 도는 자리가 달라서예요", 5, size=36))
W("remove", o, "함수 앞의 async 하나만 지웠는데 셋 다 1초 만에 답을 받았어요. 저장하면 fastapi dev가 서버를 다시 켜 줘요. 상품 목록도 0.02초예요. time.sleep(1)은 그대로예요. 걸리는 일이 줄어든 게 아니라 세 번의 기다림이 겹쳤어요. 3강부터 13강까지 만든 함수는 모두 def였고, 그래서 지금까지 이런 문제를 만나지 않았어요. async를 붙이면 빨라진다고 생각하기 쉬운데 붙이는 것만으로는 오히려 느려질 수 있어요. 이유는 다음 파트에서 그림으로 봐요." + REALN + TIMEN)

# =====================================================================================================================
# Part 2: waiting and computing
# =====================================================================================================================
P2 = "2. 기다리기와 계산하기"
o = [sec("two")] + head(P2, "기다리는 일은 겹치고, 계산하는 일은 사람을 늘려요")
for k, (t_, q, c, ex, en) in enumerate((("동시 처리", "한 사람이 기다리는 동안 다른 일을 시작해요", WAITC, "다른 회사의 답, 데이터베이스, 파일", "concurrency"), ("병렬 처리", "여러 사람이 같은 순간에 손을 움직여요", CALC, "매출 더하기, 사진 줄이기, 압축", "parallelism"))):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:196px;width:844px;height:640px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px"></div>')
    o.append(p(f"position:absolute;left:{x + 40}px;top:222px;font-size:46px;font-weight:900;color:{c};white-space:nowrap", f'{t_} <span style="font-size:26px;font-weight:700;color:{SUB}">{en}</span>', fade(k + 1)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:292px;width:770px;font-size:29px;color:{INK}", q, fade(k + 1)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:772px;width:770px;font-size:27px;color:{SUB}", "예: " + ex, fade(k + 1)))
def person(x, y, c, attrs=""):
    return (f'<svg{attrs} viewBox="0 0 80 110" style="position:absolute;left:{x}px;top:{y}px;width:80px;height:110px"><circle cx="40" cy="26" r="22" fill="{c}"/><path d="M4,108 C4,66 20,56 40,56 C60,56 76,66 76,108 Z" fill="{c}"/></svg>')
def pot(x, y, c, t_, attrs=""):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:220px;height:100px;box-sizing:border-box;border:4px solid {c};border-radius:14px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
            + p(f"font-size:26px;font-weight:700;color:{c}", t_) + p(f"font-size:21px;color:{SUB}", "문구가 내려오는 중") + '</div>')
o.append(person(150, 510, INK, fade(1)))
o.append(p(f"position:absolute;left:120px;top:632px;width:140px;text-align:center;font-size:24px;font-weight:700;color:{INK}", "직원 1명", fade(1)))
for k, t_ in enumerate(("기계 1", "기계 2", "기계 3")):
    yy = 380 + k * 128
    o.append(arrow(260, 565, 470, yy + 50, WAITC, 1, 5, 18, dash=True))
    o.append(pot(490, yy, WAITC, t_, fade(1)))
o.append(p(f"position:absolute;left:730px;top:520px;width:200px;font-size:25px;line-height:1.45;color:{SUB};word-break:keep-all", "버튼만 누르고 다음 기계로", fade(1)))
for k in range(3):
    x_ = 1040 + k * 262
    o.append(person(x_ + 60, 420, INK, fade(2)))
    o.append(f'<div{fade(2)} style="position:absolute;left:{x_}px;top:556px;width:200px;height:84px;border-radius:14px;background:{CALC};display:flex;align-items:center;justify-content:center">' + p("font-size:27px;font-weight:700;color:#FFFFFF", "반죽하기") + '</div>')
    o.append(p(f"position:absolute;left:{x_}px;top:654px;width:200px;text-align:center;font-size:24px;font-weight:700;color:{INK}", f"직원 {k + 1}", fade(2)))
o.append(caption(876, "물어볼 말은 하나예요. " + b("이 시간에 컴퓨터가 쉬나요, 일하나요?", RC), 3, size=36))
W("two", o, "문구 기계와 반죽으로 나누면 쉬워요. 문구 기계는 버튼을 누르면 알아서 내려와요. 직원 한 명이 기계 세 대를 켜 두고 기다릴 수 있어요. 이것이 동시 처리예요. 반죽은 손을 계속 움직여야 해서 한 명이 세 덩이를 함께 못 해요. 사람을 늘려야 하고, 이것이 병렬 처리예요. 서버에서 다른 회사의 답이나 데이터베이스를 기다리는 시간은 문구 기계, 매출을 더하는 계산은 반죽이에요. 앞의 배송비는 기다리는 일인데 겹치지 못해서 느렸어요. FastAPI 공식 문서도 햄버거 쇼핑몰로 같은 구분을 설명해요. 설명용 그림이에요.")

o = [sec("where")] + head(P2, "async def는 한 줄에서, def는 일꾼 40명이 나눠 돌아요")
o.append(nbox(96, 440, 250, 150, "요청", REQ, "고객 여러 명", None, fs=36))
o.append(f'<div style="position:absolute;left:470px;top:196px;width:1354px;height:640px;box-sizing:border-box;border:4px solid {SRV};border-radius:20px;background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:500px;top:212px;font-size:27px;font-weight:700;color:{SRV}", "FastAPI 서버 (프로세스 하나)"))
o.append(arrow(350, 480, 520, 370, OR, 1, 6, 20))
o.append(arrow(350, 550, 520, 640, SRV, 2, 6, 20))
o.append(f'<div{fade(1)} style="position:absolute;left:530px;top:276px;width:1260px;height:200px;box-sizing:border-box;border-radius:14px;background:#FBF3E6;border:3px solid {OR}"></div>')
o.append(p(f"position:absolute;left:560px;top:294px;font-size:32px;font-weight:700;color:{OR};white-space:nowrap", m("async def", OR) + '&#160; 이벤트 루프, 한 줄', fade(1)))
for k in range(3):
    o.append(f'<div{fade(1)} style="position:absolute;left:{560 + k * 200}px;top:366px;width:184px;height:76px;border-radius:12px;background:{OR if k == 0 else "#E9D5B4"};display:flex;align-items:center;justify-content:center">' + p(f"font-size:25px;font-weight:700;color:{'#FFFFFF' if k == 0 else INK}", ("도는 중", "다음", "그다음")[k]) + '</div>')
o.append(p(f"position:absolute;left:1190px;top:356px;width:580px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", "하나가 비켜 줘야 다음이 돌아요. " + m("time.sleep", RED) + "은 비켜 주지 않아요", fade(1)))
o.append(f'<div{fade(2)} style="position:absolute;left:530px;top:506px;width:1260px;height:300px;box-sizing:border-box;border-radius:14px;background:#EAF5EE;border:3px solid {SRV}"></div>')
o.append(p(f"position:absolute;left:560px;top:524px;font-size:32px;font-weight:700;color:{SRV};white-space:nowrap", m("def", SRV) + '&#160; 스레드 40개', fade(2)))
o.append(f'<div{fade(2)} style="position:absolute;left:560px;top:592px;width:600px;display:flex;flex-direction:row;flex-wrap:wrap;gap:12px">' + "".join(f'<div style="width:46px;height:36px;border-radius:8px;background:{SRV if k < 3 else "#B9DCC6"}"></div>' for k in range(40)) + '</div>')
o.append(p(f"position:absolute;left:1190px;top:592px;width:580px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", "요청마다 일꾼(스레드) 한 명이 맡아요. 한 명이 쉬어도 나머지가 다른 고객을 받아요", fade(2)))
o.append(caption(872, "앞의 1초는 " + m("async def", OR) + " 안에서 " + m("time.sleep", RED) + "으로 쉬어서 하나뿐인 줄을 막았어요", 3, size=32))
W("where", o, "두 함수는 도는 자리가 달라요. async def는 이벤트 루프라는 한 줄에서 돌아요. 여러 요청이 이 줄을 나눠 쓰고, 지금 도는 함수가 비켜 줘야 다음 함수가 돌아요. time.sleep은 비켜 주지 않고 줄을 붙든 채 쉬어요. def는 FastAPI가 따로 둔 스레드에 맡겨요. 스레드는 한 프로그램 안에서 일을 나눠 맡는 일꾼이라고 생각하면 돼요. 40개가 있어서 셋이 와도 일꾼 셋이 하나씩 맡아요. 상품 목록도 def라서 앞에서는 줄을 막은 async def 때문에 일꾼에게 넘어가지도 못했어요. 근거는 FastAPI 공식 문서의 Concurrency and async / await이고 2026년 12월 28일에 확인했어요. 40은 FastAPI가 쓰는 AnyIO의 기본값이에요.")

o = [sec("forty")] + head(P2, "def도 한 번에 40명까지예요. 41번째부터 기다려요")
f4, f5 = secs("sleep_def", 2), secs("sleep_def", 3)
t1 = T(96, 196, 800, ask_rows("sleep_def", 2) + ask_rows("sleep_def", 3), 26, "다른 터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(2, 5, f"{f5[1]:.1f}초", RED))
o.append(p(f"position:absolute;left:960px;top:200px;font-size:30px;font-weight:700;color:{INK}", "고객 50명이 한꺼번에 왔을 때"))
o.append(f'<div{STAGGER(1, 18)} style="position:absolute;left:960px;top:256px;width:864px;display:flex;flex-direction:row;flex-wrap:wrap;gap:14px">'
         + "".join(f'<div style="width:73px;height:60px;border-radius:12px;box-sizing:border-box;background:{SRV if k < 40 else "#FFFFFF"};border:4px solid {SRV if k < 40 else RED};display:flex;align-items:center;justify-content:center">' + p(f"font-size:24px;font-weight:700;color:{'#FFFFFF' if k < 40 else RED}", str(k + 1)) + '</div>' for k in range(50)) + '</div>')
o.append(p(f"position:absolute;left:960px;top:634px;width:864px;font-size:29px;line-height:1.5;color:{INK}", b("40명", SRV) + "은 일꾼을 하나씩 만나 1초, " + b("10명", RED) + "은 자리가 날 때까지 기다려 2초", fade(2)))
o.append(note_box(96, t1.top + t1.h + 50, 800, b("1초가 아니라 3초 걸리는 일이라면") + "<br>기다리는 고객도 3초씩 늘어요. 배송 회사가 느려지는 날 상품 목록까지 같이 느려져요.", OR, 3, 29))
o.append(caption(790, "기다리는 일이 길고 고객이 많다면 일꾼을 늘리기보다, 한 줄에서 비켜 주며 기다려요", 4, size=33))
o.append(why("일꾼 한 명을 붙들고 기다리면 아까워요. 이때 쓰는 단어가 async와 await예요.", 5))
W("forty", o, "def로 두면 40명까지는 함께 받고 41번째부터 기다려요. 40명을 보내면 모두 1초, 50명을 보내면 늦은 고객은 2초예요. 앞의 40명이 끝나야 남은 10명이 일꾼을 만나니까요. 쇼핑몰 하나라면 넉넉한 숫자예요. 그런데 한 요청이 3초씩 걸리고 고객이 많아지면 일꾼 40명이 모두 기다리기만 하는 순간이 와요. 그러면 상품 목록처럼 금방 끝날 요청도 일꾼을 못 만나요. 일꾼 수는 바꿀 수 있지만, 기다리는 일이라면 더 가벼운 방법이 있어요. 다음 파트에서 진짜로 다른 서버에 물어보면서 배워요." + REALN + TIMEN)

# =====================================================================================================================
# Part 3: asking another company
# =====================================================================================================================
P3 = "3. 다른 회사에 배송비 물어보기"
o = [sec("fee")] + head(P3, "배송 회사 세 곳을 흉내 내는 서버를 9000번에 켜요")
t1 = T(96, 196, 1728, [("cmd", SC["fee_on"][0]["cmd"]), ("out", clean(SC["fee_on"][0]["out"]))], 28, "세 번째 터미널 · 배송비 서버")
o.append(t1.html())
o.append(t1.under(1, 1, "9000", OR))
rows = []
for r in SC["fee_curl"]:
    rows += [("cmd", r["cmd"]), ("out", clean(r["out"]))]
t2 = T(96, t1.top + t1.h + 26, 1060, rows, 26, "다른 터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(note_box(1210, t2.top + 10, 614, b("받아서 켜기만 해요") + "<br>" + m("fee_server.py", OR) + "는 나눠 드리는 파일이에요. 회사마다 1초 뒤에 답해요", OR, 1, 28))
o.append(note_box(1210, t2.top + 180, 614, b("주소만 다른 진짜 요청이에요") + "<br>실제 배송 회사의 API도 이렇게 주소로 묻고 JSON을 받아요", REQ, 1, 28))
yy = 810
for x_, nm, c_, sb in ((96, "고객", CLI, "ask.py"), (760, "쇼핑몰 API", SRV, "8000번"), (1424, "배송 회사", OR, "9000번")):
    o.append(nbox(x_, yy, 400, 120, nm, c_, sb, 2, fs=32))
o.append(arrow(506, yy + 60, 750, yy + 60, CLI, 2, 6, 20))
o.append(arrow(1170, yy + 60, 1414, yy + 60, SRV, 3, 6, 20))
o.append(p(f"position:absolute;left:1170px;top:{yy + 84}px;width:244px;text-align:center;font-size:25px;font-weight:700;color:{SRV}", "여기를 만들어요", fade(3)))
W("fee", o, "이제 1초 쉬기 대신 진짜로 다른 서버에 물어봐요. 배송 회사와 계약할 수는 없으니, 세 회사를 흉내 내는 서버를 나눠 드려요. 터미널을 하나 더 열어 켜 두면 돼요. 코드는 읽지 않아도 괜찮아요. 9000번에서 빠른배송, 동네배송, 새벽배송이 각각 1초 뒤에 답해요. 우리 문구 API는 고객에게는 서버이고, 배송 회사에게는 요청을 보내는 고객이 돼요. curl로 하던 일을 파이썬 코드가 하는 거예요. localhost 대신 127.0.0.1로 적었어요. 같은 내 컴퓨터이고, 이름을 주소로 바꾸는 과정이 없어 시간을 잴 때 흔들림이 적어요." + REALN)

SD = F["d/seq_def"]
o = [sec("seqdef")] + head(P3, "httpx2로 세 회사에 차례로 물으면 3초가 걸려요")
u_ = SC["uv_add"][0]
t0 = T(96, 190, 700, [("cmd", u_["cmd"])], 27, "터미널 · shop-api")
o.append(t0.html())
o.append(note_box(840, 196, 984, m("httpx2", MAG) + "는 파이썬에서 다른 서버에 요청을 보내는 패키지예요. 오래 쓰인 requests와 쓰는 법이 비슷하고, httpx를 이어받아 await도 돼요", MAG, None, 27))
a_, z_ = rng(SD, "@router.get")
ed = PYED(96, t0.top + t0.h + 24, 1100, SD, a_, z_, 28)
o.append(ed.html())
i_ = ed.find("httpx2.get")
o.append(ed.lsp(1, i_, 1, MAG))
o.append(ed.lsp(2, i_ + 1, 1, RESP))
o.append(lspot_off(3))
o.append(note_box(1240, ed.top + 60, 584, m("httpx2.get(주소)", MAG) + "<br>요청을 보내고 답이 올 때까지 기다려요", MAG, 1, 28))
o.append(note_box(1240, ed.top + 210, 584, m("res.json()", RESP) + "<br>답의 JSON을 파이썬 값으로 바꿔요. 12강의 테스트에서 쓴 모양이에요", RESP, 2, 28))
t1 = T(96, ed.top + ed.h + 24, 1100, ask_rows("seq_def", 0), 28, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, f"{secs('seq_def', 0)[0]:.1f}초", RED))
o.append(note_box(1240, t1.top + 16, 584, "고객 혼자인데 " + b("1초 + 1초 + 1초", RED) + "예요", RED, 3, 30))
W("seqdef", o, "가장 짧게 쓰면 이래요. 세 회사의 주소를 하나씩 돌면서 httpx2.get으로 묻고, 답을 목록에 모아요. httpx2는 fastapi[standard]와 함께 이미 들어와 있지만, 우리 코드가 직접 쓰니 uv add로 pyproject.toml에 적어 둬요. 인터넷 예제에는 requests나 httpx가 많아요. requests는 await가 안 되고, httpx2는 httpx를 Pydantic 팀이 이어 만드는 패키지라 쓰는 법이 거의 같아요. FastAPI 공식 문서의 예제도 httpx2를 써요. 12강의 TestClient가 돌려준 res도 이 패키지의 응답이라 json()과 status_code를 이미 써 봤어요. 결과는 3초예요. 이번에는 고객이 한 명인데도 느려요." + REALN + TIMEN)

AS = F["d/seq_async"]
o = [sec("await")] + head(P3, "await는 답을 기다리는 동안 자리를 비켜 줘요")
a_, z_ = rng(AS, "@router.get")
ed = PYED(96, 196, 1728, AS, a_, z_, 30)
o.append(ed.html())
i1, i2, i3 = ed.find("async def"), ed.find("async with"), ed.find("await")
o.append(ed.boxw(1, i1, "async", OR))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "이 함수 안에서 await를 써요", lt(OR), 1, 27))
o.append(ed.under(2, i2, "httpx2.AsyncClient", MAG))
o.append(ed.boxw(3, i3, "await", CLI))
o.append(tag(ed.end(i3) + 40, ed.cy(i3), "답이 올 때까지 비켜 줘요", lt(CLI), 3, 27))
yy = ed.top + ed.h + 34
NT = [("async def", "비켜 줄 수 있는 함수예요. 자바스크립트 12강의 async function과 같은 뜻이에요", OR, 1),
      ("AsyncClient", "await로 쓰는 요청 도구예요. with처럼 다 쓰면 닫아 주고, 앞에 async가 붙어요", MAG, 2),
      ("await", "답이 올 때까지 이 함수만 멈춰요. 그동안 서버는 다른 고객을 받아요", CLI, 3)]
o.append(f'<div style="position:absolute;left:96px;top:{yy}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise(od)} style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:300px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", t) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for t, d, c, od in NT) + '</div>')
o.append(why("기다리는 고객마다 일꾼 한 명을 붙들지 않아도 돼서, 한 줄로도 여러 명을 받아요.", 4))
W("await", o, "await는 여기서 기다릴 테니 그동안 다른 일을 하라는 표시예요. time.sleep은 줄을 붙든 채 쉬었고, await는 비켜 주고 쉬어요. await는 async def 안에서만 써요. AsyncClient는 httpx2에서 await와 함께 쓰는 도구예요. async with는 8강에서 본 with와 같아서 다 쓰면 알아서 닫아요. base_url에 앞부분을 적어 두면 get에는 뒤의 경로만 적어요. 자바스크립트 12강에서 본 async와 await를 떠올리면 돼요. 모양도 뜻도 비슷해요. 달라지는 점은 파이썬에서는 async def로 만든 함수에 await를 빼면 아예 시작하지 않는다는 거예요. 6파트에서 직접 봐요.")

sa1, sa3 = secs("seq_async", 0), secs("seq_async", 1)
o = [sec("still")] + head(P3, "고객끼리는 안 막히지만, 한 고객은 아직 3초예요")
t1 = T(96, 196, 1000, ask_rows("seq_async", 1), 27, "다른 터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(1, t1.find("/products  200"), clean(SC["seq_async"][1]["out"]).split("\n")[-1].split()[-1], SRV))
o.append(t1.box(2, t1.find("1번째 답"), f"{sa3[0]:.1f}초", RED))
o.append(note_box(1160, 206, 664, b("상품 목록은 0.02초", SRV) + "<br>배송비를 기다리는 동안 비켜 줬어요", SRV, 1, 30))
o.append(note_box(1160, 340, 664, b("배송비는 3초 그대로", RED) + "<br>빠른배송의 답을 받은 다음에야 동네배송에 물어요", RED, 2, 30))
sq = FACTS["lines"]["seq"]["asks"]
base_ = sq[0][1]
NM = {"/quick": ("빠른배송", CLI), "/town": ("동네배송", SRV), "/dawn": ("새벽배송", OR)}
L = Line(96, 560, 1660, 3.5, 3, labw=330, rowh=88)
o.append(L.grid())
for k, (pt_, a, z) in enumerate(sq):
    o.append(L.name(k, NM[pt_][0], NM[pt_][1]))
    o.append(L.bar(k, a - base_, z - base_, NM[pt_][1], "답 기다리기", 3, delay=k * 350))
o.append(L.end(2, sq[2][2] - base_, "3초", RED, 3))
o.append(caption(940, "await를 세 번 차례로 쓰면 기다림도 차례로예요. 겹치려면 한꺼번에 시작해야 해요", 4, size=32))
W("still", o, "async와 await로 바꿔도 한 고객이 기다리는 시간은 3초 그대로예요. 달라진 것은 다른 고객이에요. 세 명이 배송비를 묻는 동안 상품 목록이 0.02초에 열렸고, 배송비를 물은 셋도 서로 줄 서지 않았어요. 그런데 한 요청 안에서는 for문이 한 회사의 답을 받은 다음 줄로 넘어가요. 세 막대가 계단처럼 이어져요. 세 회사는 서로 상관이 없으니 한꺼번에 물어도 돼요. 막대는 배송비 서버가 요청을 받은 시각과 답한 시각을 적어 그렸어요." + REALN + TIMEN)

# =====================================================================================================================
# Part 4: all at once
# =====================================================================================================================
P4 = "4. 세 회사에 한꺼번에 묻기"
GA = F["d/gather"]
g1 = secs("gather", 0)
o = [sec("gather")] + head(P4, "asyncio.gather로 묶으면 3초가 1초가 돼요")
a_, z_ = rng(GA, "async def ask")
ed = PYED(96, 190, 1120, GA, a_, z_, 27)
o.append(ed.html())
i_ = ed.find("async def ask")
o.append(ed.lsp(1, i_, 3, OR))
i_ = ed.find("asyncio.gather(")
o.append(ed.lsp(2, i_, 5, CLI))
o.append(lspot_off(3))
o.append(note_box(1260, ed.ly(0), 564, b("한 회사에 묻는 함수", OR) + "<br>묻고 기다리는 일을 " + m("ask", OR) + " 하나로 떼어 냈어요", OR, 1, 29))
o.append(note_box(1260, ed.ly(i_) - 40, 564, m("asyncio.gather", CLI) + "<br>안에 적은 일을 모두 시작하고, 다 끝나면 답을 목록으로 줘요. " + m("asyncio", CLI) + "는 파이썬에 들어 있어요", CLI, 2, 29))
t1 = T(96, ed.top + ed.h + 26, 1120, ask_rows("gather", 0), 28, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, f"{g1[0]:.1f}초", SRV))
o.append(big(1260, t1.top + 10, 260, f"{sa1[0]:.0f}", "초", "차례로 물을 때", RED, 3, size=80))
o.append(big(1540, t1.top + 10, 284, f"{g1[0]:.0f}", "초", "한꺼번에 물을 때", SRV, 3, size=80))
W("gather", o, "세 회사에 한꺼번에 물으면 3초가 1초로 줄어요. 먼저 한 회사에 묻고 답을 돌려주는 일을 ask라는 함수로 떼어 냈어요. gather는 모은다는 뜻이에요. 괄호 안에 적은 일들을 모두 시작해 놓고, 다 끝나면 답을 목록 하나로 모아 줘요. 자바스크립트 12강의 Promise.all을 봤다면 같은 역할이에요. ask 앞에는 await를 붙이지 않아요. 붙이면 그 자리에서 답을 기다리게 돼서 다시 차례로가 돼요. gather 전체를 한 번 await해요. 코드 맨 위에는 import asyncio 한 줄이 더 들어가요." + REALN + TIMEN)

ga = FACTS["lines"]["gather"]["asks"]
o = [sec("overlap")] + head(P4, "걸리는 시간은 세 회사의 합이 아니라 가장 느린 한 곳이에요")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:31px;font-weight:700;color:{RED}", "차례로 · for와 await"))
L1 = Line(96, 244, 1660, 3.5, 3, labw=330, rowh=78)
o.append(L1.grid())
for k, (pt_, a, z) in enumerate(sq):
    o.append(L1.name(k, NM[pt_][0], NM[pt_][1]))
    o.append(L1.bar(k, a - base_, z - base_, NM[pt_][1], "1초", 1, delay=k * 400))
o.append(L1.end(2, sq[2][2] - base_, "3초", RED, 1, size=40))
o.append(p(f"position:absolute;left:96px;top:574px;font-size:31px;font-weight:700;color:{SRV}", "한꺼번에 · asyncio.gather", fade(2)))
L2 = Line(96, 636, 1660, 3.5, 3, labw=330, rowh=78)
o.append(L2.grid())
gb = min(a for _, a, _ in ga)
for k, pt_ in enumerate(("/quick", "/town", "/dawn")):
    a, z = next((a, z) for q, a, z in ga if q == pt_)
    o.append(L2.name(k, NM[pt_][0], NM[pt_][1]))
    o.append(L2.bar(k, a - gb, z - gb, NM[pt_][1], "1초", 2))
o.append(L2.end(1, 1.02, "1초", SRV, 2, size=40))
o.append(box(3, L2.x(0) - 12, L2.y(0) - 8, L2.x(1) - L2.x(0) + 24, 3 * 78 + 4, SRV, 5, 14))
o.append(p(f"position:absolute;left:{L2.x(1.55):.0f}px;top:{L2.y(1) - 14:.0f}px;width:680px;padding:6px 16px;background:#F6F5F1;font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", "세 번의 기다림이 같은 1초 안에 겹쳤어요.<br>열 곳에 물어도 가장 느린 곳만큼 걸려요", rise(3)))
W("overlap", o, "차례로 물으면 걸린 시간을 더하고, 한꺼번에 물으면 가장 느린 곳만큼 걸려요. 위아래 막대는 길이가 같아요. 회사가 답하는 데는 여전히 1초씩 걸려요. 겹쳐 놓았을 뿐이에요. 그래서 회사가 하나 늘어도 1초 안팎이에요. 대신 가장 느린 회사가 전체 시간을 정해요. 한 곳만 느려도 모두 기다린다는 뜻이라 다음 문제가 돼요. 상대 서버에 요청을 한꺼번에 수백 개 보내면 막힐 수 있으니, 실제로는 상대 회사가 정한 횟수를 지켜요. 막대는 배송비 서버가 적은 시각이고, 첫 요청이 닿은 순간을 0초로 놓았어요.")

o = [sec("order")] + head(P4, "답이 온 순서가 달라도 결과는 적은 순서대로예요")
r_ = SC["gather"][2]
t1 = T(96, 200, 1728, [("cmd", r_["cmd"]), ("out", clean(r_["out"]))], 26, "다른 터미널 · shop-api")
o.append(t1.html())
for k, (t_, c_) in enumerate((("빠른배송", CLI), ("동네배송", SRV), ("새벽배송", OR))):
    o.append(t1.under(1, 1, t_, c_))
fin = [q for q, _, _ in ga]
yy = 440
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:30px;font-weight:700;color:{INK}", "배송비 서버가 답한 순서", fade(2)))
o.append(p(f"position:absolute;left:96px;top:{yy + 210}px;font-size:30px;font-weight:700;color:{INK}", "gather가 돌려준 순서", fade(3)))
for k, q in enumerate(fin):
    o.append(f'<div{fade(2)} style="position:absolute;left:{560 + k * 420}px;top:{yy - 20}px;width:360px;height:90px;border-radius:14px;background:#FFFFFF;border:4px solid {NM[q][1]};box-sizing:border-box;display:flex;align-items:center;justify-content:center">' + p(f"font-size:32px;font-weight:700;color:{NM[q][1]}", NM[q][0]) + '</div>')
for k, q in enumerate(("/quick", "/town", "/dawn")):
    j = fin.index(q)
    o.append(arrow(560 + j * 420 + 180, yy + 76, 560 + k * 420 + 180, yy + 180, NM[q][1], 3, 5, 18))
    o.append(f'<div{fade(3)} style="position:absolute;left:{560 + k * 420}px;top:{yy + 190}px;width:360px;height:90px;border-radius:14px;background:{NM[q][1]};display:flex;align-items:center;justify-content:center">' + p("font-size:32px;font-weight:700;color:#FFFFFF", NM[q][0]) + '</div>')
o.append(note_box(96, 790, 1728, "그래서 " + m("quick, town, dawn = await asyncio.gather(…)", CLI) + "처럼 받아도 섞이지 않아요. 먼저 끝난 답부터 처리하고 싶을 때는 다른 도구가 필요해요.", CLI, 4, 31))
W("order", o, f"gather가 주는 목록은 답이 온 순서가 아니라 괄호 안에 적은 순서예요. 이번에 잰 기록에서는 {NM[fin[0]][0]}이 아주 조금 먼저 답했어요. 100분의 1초도 안 되는 차이라 잴 때마다 바뀌어요. 그래도 결과는 빠른배송, 동네배송, 새벽배송 순서예요. 순서가 바뀔까 걱정해서 회사 이름으로 다시 정렬하지 않아도 돼요. 파이썬 공식 문서의 asyncio.gather 설명에도 결과는 넣은 순서라고 적혀 있어요. 2026년 12월 28일에 확인했어요. 새 문서에는 TaskGroup이라는 다른 방법도 나와요. 하나가 실패하면 나머지를 멈추는 도구라, 되는 것만 모으는 이번 일에는 gather가 맞아요." + REALN)

o = [sec("slow")] + head(P4, "한 곳이 10초 걸리면 5초 뒤에 모두 500이 돼요")
sl = SC["slow"][1]
log = [l for l in sl["server"]]
t1 = T(96, 196, 1728, [("cmd", "uv run fee_server.py 10")], 27, "세 번째 터미널 · 새벽배송만 10초 뒤에 답해요")
o.append(t1.html())
o.append(t1.box(1, 0, "10", OR))
t2 = T(96, t1.top + t1.h + 24, 820, ask_rows("slow", 0), 30, "다른 터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(t2.box(2, 1, f"500  {secs('slow', 0)[0]:.1f}초", RED))
t3 = S_(960, t2.top, 864, [log[0], log[1], f"(중간 {len(log) - 3}줄은 줄였어요)", log[-1]], 25, "서버 터미널", fade(2))
o.append(t3.html())
o.append(t3.box(2, len(t3.lines) - 1, "ReadTimeout", RED))
yy = max(t2.top + t2.h, t3.top + t3.h) + 46
o.append(note_box(96, yy, 830, b("왜 5초예요?") + "<br>httpx2가 정해 둔 제한이에요. 5초 동안 답이 없으면 " + m("ReadTimeout", RED) + " 오류를 내요.", OR, 3, 30))
o.append(note_box(990, yy, 834, b("왜 셋 다 없어졌나요?") + "<br>gather는 하나가 오류를 내면 그 오류를 그대로 던져요. 1초 만에 온 두 답도 버려졌어요.", RED, 3, 30))
o.append(caption(yy + 220, "고객은 5초를 기다리고 아무것도 못 봤어요. 두 곳은 이미 답했는데요", 4, size=36))
W("slow", o, "새벽배송만 10초가 걸리게 켜 봤더니 고객은 5초를 기다린 끝에 500을 받아요. 실제로 다른 회사의 서버는 느려지거나 꺼지는 날이 있어요. 우리 잘못이 아니어도 우리 화면이 깨져요. 5초는 httpx2의 기본 제한 시간이에요. 제한이 없었다면 10초를 다 기다렸을 거예요. 서버 터미널에는 긴 오류가 찍히고 맨 아래 줄이 httpx2.ReadTimeout이에요. gather는 하나라도 오류가 나면 그 오류를 바로 던지고, 다른 답은 돌려주지 않아요. 빠른배송과 동네배송은 1초 만에 답했는데 고객에게 전해지지 않았어요." + REALN + TIMEN)

o = [sec("limit")] + head(P4, "2초만 기다리고, 답한 회사만 보여 줘요")
a_, z_ = rng(DLV, "async def get_client")
ed = PYED(96, 180, 1130, DLV, a_, z_, 25)
o.append(ed.html())
i1, i2, i3, i4 = ed.find("timeout=2"), ed.find("try:"), ed.find("if answer is not None"), ed.find("Depends(get_client)")
o.append(ed.boxw(1, i1, "timeout=2", OR))
o.append(ed.tint(2, i2, 5, RED, 0.20))
o.append(ed.under(3, i3, "if answer is not None", SRV))
o.append(ed.boxw(4, i4, "Depends(get_client)", PUR))
x_ = 1270
o.append(note_box(x_, 190, 554, m("timeout=2", OR) + "<br>2초 동안 답이 없으면 포기해요", OR, 1, 28))
o.append(note_box(x_, 320, 554, m("httpx2.HTTPError", RED) + "<br>늦은 답, 꺼진 서버, 500 답을 한꺼번에 잡아요. 그 회사는 " + m("None", RED) + "이에요", RED, 2, 28))
o.append(note_box(x_, 526, 554, m("raise_for_status()", RED) + "<br>답이 왔어도 404나 500이면 오류로 바꿔요", RED, 2, 28))
o.append(note_box(x_, 670, 554, b("답한 곳만", SRV) + "<br>None을 빼고 남은 것만 목록에 담아요", SRV, 3, 28))
o.append(note_box(x_, 800, 554, m("Depends(get_client)", PUR) + "<br>요청 도구를 의존성으로 빼요. 테스트에서 가짜로 바꾸려고요", PUR, 4, 28))
W("limit", o, "느린 회사를 끝까지 기다리지 않고 2초에서 끊어요. timeout=2를 AsyncClient에 적으면 이 도구로 보내는 요청마다 적용돼요. 정확히는 연결할 때 2초, 답을 기다리다 아무것도 안 오는 시간이 2초예요. ask 안에서는 오류를 잡아 None을 돌려줘요. gather까지 오류가 올라가지 않으니 다른 회사의 답은 살아남아요. raise_for_status는 상태 코드가 400번대나 500번대면 오류를 내는 함수예요. 이것을 빼면 고장 난 회사의 안내문이 배송비 자리에 들어가요. 마지막 줄에서 None을 빼요. 반환 모양은 list[Fee]로 적었어요. Fee는 company와 fee 두 칸짜리 모델이에요. 이 화면이 delivery.py의 끝 코드예요.")

sw, lm = FACTS["lines"]["slow"], FACTS["lines"]["limit"]
o = [sec("two_fees")] + head(P4, "새벽배송을 포기했더니 2초 만에 두 곳을 보여 줘요")
L = Line(96, 210, 1660, 5.5, 3, labw=330, rowh=74)
o.append(p(f"position:absolute;left:1400px;top:150px;font-size:26px;font-weight:700;color:{SUB};text-align:right;width:424px", "새벽배송은 10초 뒤에 답해요"))
o.append(L.grid())
for k, q in enumerate(("/quick", "/town", "/dawn")):
    o.append(L.name(k, NM[q][0], NM[q][1]))
lb, sb_ = min(a for _, a, _ in lm["asks"]), min(a for _, a, _ in sw["asks"])   # the first question reaches the fee server
for k, q in enumerate(("/quick", "/town")):
    a, z = next((a, z) for r, a, z in lm["asks"] if r == q)
    o.append(L.bar(k, a - lb, z - lb, NM[q][1], "답 1초", 1))
o.append(L.bar(2, 0, lm["end"] - lb, OR, "2초까지만 기다리기", 1))
o.append(L.bar(2, lm["end"] - lb + 0.02, sw["end"] - sb_, None, "제한을 안 적었을 때 더 기다린 3초", 2, ghost=True))
xx = L.x(2)
o.append(f'<div{fade(1)} style="position:absolute;left:{xx - 2:.0f}px;top:{L.top - 14}px;width:5px;height:{3 * 74 + 20}px;background:{RED}"></div>')
lr = SC["limit"]
t1 = T(96, 530, 1728, ask_rows("limit", 0) + [("cmd", lr[1]["cmd"]), ("out", clean(lr[1]["out"]))], 28, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, f"200  {secs('limit', 0)[0]:.1f}초", SRV))
o.append(table(96, t1.top + t1.h + 26, 1728, [("새벽배송이 느린 날", 560), ("기다린 시간", 420), ("고객이 본 것", 748)], [["timeout과 except를 안 적었을 때", "5초", "Internal Server Error"], ["timeout=2와 except", "2초", "빠른배송 3,500원, 동네배송 3,000원"]], 28, 66, attrs=fade(4), colors={(0, 2): RED, (1, 2): SRV, (0, 1): RED, (1, 1): SRV}))
W("two_fees", o, "제한 시간을 정했더니 고객은 2초 만에 두 곳의 배송비를 봐요. 새벽배송은 아직 답하지 않았지만 우리는 떠났어요. 2초는 우리가 고른 숫자예요. 평소에 1초 걸리는 일이라 조금 여유를 뒀어요. 너무 짧으면 멀쩡한 답도 버리고, 너무 길면 고객이 떠나요. 배송비처럼 없어도 다른 답을 보여 줄 수 있는 값에는 이렇게 빼는 방법이 맞아요. 결제처럼 빠지면 안 되는 요청은 몰래 빼지 말고 실패했다고 알려야 해요. 막대는 배송비 서버와 ask.py가 잰 시간으로 그렸어요." + REALN + TIMEN)

nb = SC["nobody"][0]
o = [sec("nobody")] + head(P4, "세 곳이 모두 꺼져도 서버는 빈 목록으로 답해요")
ol = [l for l in clean(nb["out"]).split("\n")]
t1 = T(96, 200, 1728, [("cmd", nb["cmd"]), ("ok", ol[0]), ("out", ol[-1])], 32, "다른 터미널 · 배송비 서버를 Ctrl+C로 끈 뒤")
o.append(t1.html())
o.append(t1.mark(1, 2, "[]", OR))
o.append(tag(t1.xs(2, "[]") + 40, t1.y(2), "답한 회사가 없어요", lt(OR), 1, 30))
for k, (t_, q, a, c) in enumerate((("화면이 할 일", "빈 목록이면 무엇을 보여 줄까요?", "지금은 배송비를 불러오지 못했다는 안내와 다시 묻기 버튼", CLI), ("서버가 할 일", "어느 회사가 빠졌는지 누가 아나요?", "지금은 아무도 몰라요. 19강에서 기록을 남겨요", SRV))):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 2)} style="position:absolute;left:{x}px;top:490px;width:844px;height:290px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px;padding:34px 40px;display:flex;flex-direction:column;gap:18px">'
             + p(f"font-size:29px;font-weight:700;color:{c}", t_) + p(f"font-size:38px;font-weight:900;color:{INK};word-break:keep-all", q) + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", a) + '</div>')
o.append(caption(850, "오류를 잡아 None으로 바꾸면 조용해져요. 조용해진 만큼 알릴 곳을 정해 둬요", 4, size=34))
W("nobody", o, "배송비 서버를 꺼도 우리 서버는 200과 빈 목록으로 답해요. 연결이 안 되는 오류도 httpx2.HTTPError에 들어 있어서 세 회사가 모두 None이 됐어요. 서버가 깨지지 않은 것은 좋은데, 빈 목록을 받은 화면이 아무 말도 안 하면 고객은 배송이 안 되는 쇼핑몰로 알아요. 화면에서 빈 목록일 때 보여 줄 말을 정해 둬요. 또 하나, 지금 코드는 어느 회사가 빠졌는지 어디에도 적지 않아요. 며칠째 새벽배송이 빠져 있어도 모를 수 있어요. 기록을 남기는 방법은 19강에서 배워요. 헤더는 줄였어요." + REALN)
