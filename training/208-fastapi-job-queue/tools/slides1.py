# Slides of FastAPI 18강, cover to part 4. Run through gen.py, which defines the helpers.

def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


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

def secs(scene, i):
    """The seconds a timed line printed, in order."""
    return [float(x) for x in re.findall(r"([\d.]+)초", clean(SC[scene][i]["out"]))]


def person(x, y, c, attrs="", s=80):
    return (f'<svg{attrs} viewBox="0 0 80 110" style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s * 1.375:.0f}px"><circle cx="40" cy="26" r="22" fill="{c}"/><path d="M4,108 C4,66 20,56 40,56 C60,56 76,66 76,108 Z" fill="{c}"/></svg>')


SHOP, MAILT, ASKT, WORKT = "1번 터미널 · 쇼핑몰 서버", "2번 터미널 · 메일 서버", "3번 터미널 · 요청 보내는 곳", "4번 터미널 · 작업자"


def mk(l):
    return "ok" if l.startswith("메일을 보냈어요") or "작업 끝" in l else "err" if l.startswith("연결이 끊겨서") or "작업 실패" in l else "warn" if l.startswith(("이미", "하다 만")) else "out"


def logs(scene, key, *idx):
    """Rows for the lines a server printed beside the given steps of a scene."""
    return [(mk(l), l) for i in idx for l in SC[scene][i].get(key, [])]


def cmdrows(scene, i):
    """The command and its output, headers of uvicorn left out."""
    r = SC[scene][i]
    return no_headers([("cmd", r["cmd"])] + kinds(clean(r["out"]).rstrip("\n")), keep=("location",))


def oid(scene, i=0):
    """The order number in an answer."""
    return int(re.search(r'"id":(\d+)', SC[scene][i]["out"]).group(1))


def part(code, a, z, **k):
    """An editor over lines a..z (from 1) of a file."""
    return PYED(k.pop("x", 96), k.pop("y", 196), k.pop("w", 1728), code, a, z, k.pop("fs", 27), **k)


def slot(x, y, w, h, text, color, attrs="", fs=26, filled=True):
    st = f"background:{color};color:#FFFFFF" if filled else f"background:#FFFFFF;border:3px dashed {color};color:{color}"
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:12px;{st};display:flex;align-items:center;justify-content:center">' + p(f"font-size:{fs}px;font-weight:700;color:inherit;white-space:nowrap", text) + '</div>'


def panel(x, y, w, h, title, color, order=None, sub=None):
    at = fade(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:4px solid {color};border-radius:18px;background:#FFFFFF"></div>'
            + p(f"position:absolute;left:{x + 26}px;top:{y + 18}px;font-size:28px;font-weight:700;color:{color};white-space:nowrap", title + (f' <span style="font-size:23px;font-weight:400;color:{SUB}">{sub}</span>' if sub else ""), at))


CURLN = " curl의 응답에서 date, server 같은 헤더는 화면에서 뺐어요."

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 18강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.16;color:#F6F5F1">오래 걸리는<br>일 맡기기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">고객에게는 바로 답하고<br>일은 작업자가 이어서 해요</p>']
cov.append(p("position:absolute;left:1010px;top:300px;font-size:28px;font-weight:700;color:#C9D2E3", "할 일을 적어 둔 줄", fade(2)))
for k, (t_, c_) in enumerate((("영수증 3", "#5B6B86"), ("영수증 2", "#5B6B86"), ("영수증 1", "#D08A2E"))):
    cov.append(f'<div{WIPE(2)}{DELAY(k * 200)} style="position:absolute;left:{1010 + k * 236}px;top:356px;width:220px;height:92px;border-radius:14px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:30px;font-weight:700;color:#FFFFFF", t_) + '</div>')
cov.append(arrow(1592, 470, 1592, 580, "#F2B66D", 3, 7, 24))
cov.append(f'<div{fade(3)} style="position:absolute;left:1364px;top:600px;width:438px;height:130px;box-sizing:border-box;border:4px solid #F29AC6;border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">' + p("font-size:36px;font-weight:900;color:#F29AC6", "작업자") + p("font-size:25px;color:#C9D2E3", "하나씩 꺼내서 메일 보내기") + '</div>')
W("cover", cov, "오늘은 오래 걸리는 일을 서버 밖으로 내보내요. 주문이 들어오면 영수증 메일을 보내는데, 메일 회사가 3초나 걸려요. 고객을 그동안 세워 둘 수는 없어요. 할 일을 줄에 적어 두고 바로 답한 다음, 작업자라는 다른 프로그램이 하나씩 꺼내서 해요. 서버나 작업자가 갑자기 꺼져도 적어 둔 일이 남아 있는지, 직접 꺼 보면서 확인해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the customer waits for the receipt
# =====================================================================================================================
P1 = "1. 고객이 영수증을 기다려요"
OW = F["o/wait"]
tw_ = secs("wait", 0)[0]
i_ = next(k for k, l in enumerate(OW) if l.startswith("    saved ="))
o = [sec("wait")] + head(P1, "영수증 메일까지 보내고 답하면 주문이 3초 걸려요")
ed = part(OW, i_ + 1, i_ + 4, w=1728, fs=29)
o.append(ed.html())
k_ = ed.find("send_receipt")
o.append(ed.lsp(1, k_, 1, OR))
o.append(tag(ed.end(k_) + 40, ed.cy(k_), "메일을 보낼 때까지 다음 줄로 못 가요", lt(OR), 1, 27))
o.append(lspot_off(2))
t1 = T(96, ed.top + ed.h + 28, 1728, cmdrows("wait", 0), 27, ASKT, fade(2))
o.append(t1.html())
o.append(t1.box(3, len(t1.lines) - 1, t1.lines[-1][1], RED))
t2 = T(96, t1.top + t1.h + 24, 1060, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"]))] + logs("wait", "mail", 1)[1:2], 26, MAILT, fade(2))
o.append(t2.html())
o.append(big(1220, t2.top + 6, 604, f"{tw_:.1f}", "초", "문구 두 개를 주문한 고객이 기다린 시간", RED, 3))
W("wait", o, "주문 하나에 3초가 걸려요. 저장은 금방 끝났는데, 영수증 메일을 보내는 줄이 끝나야 고객에게 답이 가기 때문이에요. 메일을 진짜로 보낼 수는 없으니 메일 회사를 흉내 내는 mail_server.py를 나눠 드려요. 2초 동안 메일을 만들어 보내고 1초 뒤에 답해요. 터미널은 세 개를 켰어요. 1번은 쇼핑몰 서버, 2번은 메일 서버, 3번은 요청을 보내는 곳이에요. AUTH에는 boss로 로그인해서 받은 토큰이, ORDER에는 스프링노트 두 개 주문이 들어 있어요. curl의 -w는 답을 받은 뒤 걸린 시간을 찍어 주는 옵션이에요." + REALN + TIMEN)

R1 = F["receipt1"]
o = [sec("receipt")] + head(P1, "receipt.py는 저장된 주문을 다시 읽어 메일로 보내요")
a_ = next(k for k, l in enumerate(R1) if l.startswith("SQL"))
ed = part(R1, a_ + 1, len(R1), y=190, w=1180, fs=23, fname="receipt.py")
o.append(ed.html())
i1, i2, i3 = ed.find("SELECT products"), ed.find("with connect"), ed.find("httpx2.post")
o.append(ed.lsp(1, i1, 3, DB)); o.append(ed.lsp(2, i2, 2, SRV)); o.append(ed.lsp(3, i3, 5, OR)); o.append(lspot_off(4))
o.append(note_box(1320, ed.ly(i1), 504, b("주문 번호만 받아요", DB) + "<br>상품 이름과 합계는 " + m("JOIN", DB) + "으로 다시 읽어요", DB, 1, 28))
o.append(note_box(1320, ed.ly(i2) - 40, 504, m("connect()", SRV) + "<br>요청이 쓰던 연결이 아니라 새 연결을 열어요", SRV, 2, 28))
o.append(note_box(1320, ed.ly(i3) + 20, 504, m("httpx2.post", OR) + "<br>메일 회사에 보내고, 답을 기다려요. 10초가 넘으면 포기해요", OR, 3, 28))
o.append(note_box(96, ed.top + ed.h + 26, 1728, "새 연결은 " + b("저장이 끝난 주문만", RED) + " 볼 수 있어요. 앞 장에서 메일보다 먼저 " + m("conn.commit()", RED) + "을 한 이유예요.", RED, 4, 30))
W("receipt", o, "send_receipt는 주문 번호 하나만 받고, 나머지는 데이터베이스에서 다시 읽어요. 이렇게 해 두면 나중에 다른 프로그램에서도 번호만 알려 주면 같은 일을 할 수 있어요. connect는 db.py에 있던 함수예요. 새로 연 연결에서는 다른 연결이 아직 저장하지 않은 주문이 안 보여요. 그래서 앞 장의 orders.py에서는 commit으로 저장을 먼저 끝냈어요. httpx2는 15강에서 배송비를 물을 때 쓴 패키지예요. 이번에는 답을 기다리는 동안 비켜 줄 필요가 없는 def라서 httpx2.post를 그대로 써요. 메일 서버 주소는 settings.py의 mail_url에 적어요.")

o = [sec("line")] + head(P1, "주문은 진작 저장됐는데, 고객은 메일까지 기다려요")
L = Line(96, 230, 1660, 3.5, 3, labw=330, rowh=118)
o.append(L.grid())
s_ = secs("bg", 0)[0]
o.append(L.name(0, "주문 저장", SRV, sub="데이터베이스"))
o.append(L.bar(0, 0, 0.06, SRV, "", 1))
o.append(L.end(0, 0.06, f"{s_:.2f}초면 끝나요", SRV, 1))
o.append(L.name(1, "영수증 메일", OR, sub="메일 회사"))
o.append(L.bar(1, 0.06, tw_, OR, "메일을 만들어 보내고 답하기", 2))
o.append(L.end(1, tw_, f"{tw_ - s_:.0f}초", OR, 2))
o.append(L.name(2, "고객", CLI, sub="답을 기다려요"))
o.append(L.bar(2, 0, tw_, None, "기다리기", 3, ghost=True))
o.append(L.end(2, tw_, f"{tw_:.1f}초", RED, 3))
o.append(note_box(96, 690, 840, b("고객에게 지금 필요한 것", CLI) + "<br>주문이 됐다는 답과 주문 번호예요. 저장이 끝난 순간 줄 수 있어요", CLI, 4, 31))
o.append(note_box(984, 690, 840, b("나중에 해도 되는 것", OR) + "<br>메일은 몇 초 늦게 도착해도 아무도 불편하지 않아요", OR, 4, 31))
o.append(caption(880, "답을 먼저 보내고, 나머지는 뒤에서 하면 돼요", 5, size=38))
W("line", o, "세 줄 가운데 고객에게 꼭 필요한 것은 첫 줄뿐이에요. 저장은 100분의 몇 초면 끝나요. 남은 3초는 메일 회사를 기다리는 시간이에요. 메일이 몇 초 늦게 가도 고객은 모르지만, 답이 3초 늦으면 앱이 멈춘 줄 알고 주문 단추를 또 눌러요. 15강에서는 기다리는 동안 다른 고객을 받는 방법을 배웠어요. 이번에는 주문한 고객도 기다리지 않게 해요. 막대는 앞 장에서 잰 시간으로 그렸어요. 저장 시간은 다음 장에서 메일을 빼고 잰 값이에요." + TIMEN)

# =====================================================================================================================
# Part 2: BackgroundTasks
# =====================================================================================================================
P2 = "2. 답부터 하고 나중에 보내기"
OB = F["o/bg"]
tb_ = secs("bg", 0)[0]
o = [sec("bg")] + head(P2, "BackgroundTasks에 맡기면 답이 먼저 나가요")
a_ = next(k for k, l in enumerate(OB) if l.startswith("def create_order"))
e1 = part(OB, a_ + 1, a_ + 6, w=1000, fs=26)
z_ = next(k for k, l in enumerate(OB) if l.startswith("    saved ="))
e2 = part(OB, z_ + 1, z_ + 3, y=e1.top + e1.h + 16, w=1728, fs=26)
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, e1.find("tasks:"), "tasks: BackgroundTasks", PUR))
o.append(tag(e1.end(e1.find("tasks:")) + 36, e1.cy(e1.find("tasks:")), "적어 두면 FastAPI가 넣어 줘요", lt(PUR), 1, 26))
o.append(e2.boxw(2, 1, "tasks.add_task", PUR))
o.append(tag(e2.end(1) + 36, e2.cy(1), "답을 보낸 뒤에 할 일", lt(PUR), 2, 26))
o.append(note_box(1140, 206, 684, m('add_task(함수, 값)', PUR) + "<br>지금 부르지 않고 적어만 둬요. 그래서 " + m("send_receipt", INK) + " 뒤에 괄호가 없어요", PUR, 2, 28))
t1 = T(96, e2.top + e2.h + 24, 1728, cmdrows("bg", 0), 27, ASKT, fade(3))
o.append(t1.html())
o.append(t1.box(4, len(t1.lines) - 1, t1.lines[-1][1], SRV))
o.append(big(1140, 372, 320, f"{tw_:.1f}", "초", "메일까지 기다릴 때", RED, 4, size=72))
o.append(big(1480, 372, 344, f"{tb_:.2f}", "초", "나중에 하기로 적을 때", SRV, 4, size=72))
W("bg", o, "세 군데만 고치면 3초가 0.1초 아래로 줄어요. import에 BackgroundTasks를 더하고, 함수에 tasks를 받고, send_receipt를 바로 부르는 대신 add_task로 적어 둬요. FastAPI는 답을 보낸 다음에 적어 둔 일을 해요. 메일은 2초쯤 지나 메일 서버 화면에 찍혀요. add_task에는 함수 이름과 넣을 값을 따로 적어요. 괄호를 붙여 send_receipt(saved[\"id\"])라고 쓰면 그 자리에서 메일을 보내 버려서 다시 3초가 돼요. conn.commit()은 지웠어요. 함수가 끝나고 답이 나가기 전에 get_conn이 저장을 마치거든요. 왜 그런지는 두 장 뒤에서 봐요." + REALN + TIMEN)

o = [sec("lost")] + head(P2, "그런데 메일을 보내는 중에 서버가 꺼지면 사라져요")
r3 = SC["lost3"]
rows = [("cmd", r3[0]["cmd"])] + [("out", l) for l in clean(r3[0]["out"]).split("\n")] + [("cmd", r3[1]["cmd"]), ("err", clean(r3[1]["out"]))]
t1 = T(96, 196, 1728, rows, 25, ASKT)
o.append(t1.html())
k_ = t1.find("crash.py")
o.append(t1.mark(1, k_, "crash.py", RED))
o.append(tag(t1.xs(k_, t1.lines[k_][1]) + 40, t1.y(k_), "정전처럼 갑자기 꺼요", lt(RED), 1, 26))
t2 = T(96, t1.top + t1.h + 22, 1040, logs("lost3", "mail", 1, 2), 25, MAILT, fade(2))
o.append(t2.html())
t3 = T(1160, t2.top, 664, [("cmd", "… SELECT id, product_id, qty …")] + [("out", l) for l in clean(r3[3]["out"]).split("\n")], 24, ASKT, fade(2))
o.append(t3.html())
yy = max(t2.top + t2.h, t3.top + t3.h) + 26
o.append(big(96, yy, 420, "3", "건", "저장된 주문", SRV, 3, size=80))
o.append(big(540, yy, 420, "0", "통", "보낸 메일", RED, 3, size=80))
o.append(note_box(1000, yy + 10, 824, "고객은 " + b("주문됐어요", SRV) + "라는 답을 받았는데 영수증은 오지 않아요. 서버를 다시 켜도 아무도 이어서 보내지 않아요", RED, 4, 30))
W("lost", o, "주문 세 건은 저장됐는데 메일은 한 통도 안 갔어요. 주문을 세 번 보내고 곧바로 서버를 갑자기 껐어요. crash.py는 나눠 드리는 파일이고, 정전이 난 것처럼 프로그램에 정리할 틈을 주지 않아요. Mac에서 kill -9를 치는 것과 같아요. 메일 서버는 만들던 메일 세 통의 연결이 끊긴 것을 보고 그만뒀어요. Ctrl+C로 끄면 달라요. 서버가 하던 일을 마치고 꺼져서 메일이 나가요. 직접 해 봤어요. 하지만 정전, 메모리 부족, 오류로 꺼질 때는 마칠 틈이 없어요. for문은 주문을 세 번 보내는 bash 문법이고, SELECT 명령의 앞뒤는 화면에서 줄였어요." + REALN)

o = [sec("memory")] + head(P2, "할 일이 서버의 메모리에만 적혀 있었어요")
o.append(panel(96, 200, 860, 460, "쇼핑몰 서버", SRV, None, "프로그램 하나"))
o.append(p(f"position:absolute;left:130px;top:282px;font-size:27px;color:{SUB}", "메모리에 적어 둔 할 일"))
for k in range(3):
    o.append(slot(130 + k * 266, 334, 246, 96, f"영수증 {k + 1}", RED, fade(1), filled=False))
o.append(p(f"position:absolute;left:130px;top:462px;width:790px;font-size:40px;font-weight:900;color:{RED}", "꺼지면 함께 사라져요", fade(1)))
o.append(p(f"position:absolute;left:130px;top:536px;width:790px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", m("add_task", PUR) + "로 맡긴 일은 프로그램이 켜져 있는 동안만 남아요", fade(1)))
o.append(cyl(1260, 210, 440, 270, "PostgreSQL", DB, "주문 3건", ""))
o.append(arrow(976, 345, 1240, 345, DB, None, 6, 20))
o.append(p(f"position:absolute;left:1130px;top:500px;width:700px;text-align:center;font-size:40px;font-weight:900;color:{SRV}", "그대로 남아요", fade(2)))
o.append(p(f"position:absolute;left:1130px;top:572px;width:700px;text-align:center;font-size:28px;color:{INK}", "서버 밖의 디스크에 적었어요", fade(2)))
o.append(note_box(96, 712, 1728, b("고칠 방향이 보여요. ") + "할 일도 주문처럼 서버 밖에 적어 두면 돼요. 그러면 서버가 꺼져도 남고, 다른 프로그램이 이어서 할 수 있어요.", RC, 3, 32))
o.append(why("일을 하는 프로그램과 할 일을 적은 곳이 다르면, 하나가 꺼져도 이어서 할 수 있어요.", 4))
W("memory", o, "사라진 이유는 할 일을 적은 곳이 서버의 메모리였기 때문이에요. 프로그램이 꺼지면 그 프로그램이 쓰던 메모리도 비워져요. 주문은 PostgreSQL이 디스크에 적었으니 서버와 상관없이 남았어요. 그래서 할 일도 서버 밖에 적어 두려고 해요. 어디에 적을지는 다음 파트에서 정해요. 그 전에 BackgroundTasks를 쓸 때 자주 만나는 함정을 하나 보고, 이 도구로 충분한 때가 언제인지도 정리해요.")

OE = F["o/early"]
er = SC["early"][0]
o = [sec("early")] + head(P2, 'scope="function"을 빼면 저장되기 전에 메일부터 보내요')
a_ = next(k for k, l in enumerate(OE) if l.startswith("def create_order"))
e1 = part(OE, a_ + 1, a_ + 6, w=860, fs=26)
o.append(e1.html())
k_ = e1.find("conn=")
o.append(e1.under(1, k_, "Depends(get_conn)", RED))
o.append(tag(e1.end(k_) + 30, e1.cy(k_), "scope를 뺐어요", lt(RED), 1, 26))
rs = [r for r in cmdrows("early", 0)]
t1 = T(980, 196, 844, [("cmd", 'curl -i localhost:8000/orders …')] + [r for r in rs[1:] if r[1].strip()], 26, ASKT, fade(1))
o.append(t1.html())
el = [l for l in er["api"] if l.startswith("TypeError") or "order['name']" in l]
t2 = S_(96, max(e1.top + e1.h, t1.top + t1.h) + 22, 1728, [f"(위쪽 {len(er['api']) - 3}줄은 줄였어요)"] + er["api"][-3:], 25, SHOP, fade(2))
o.append(t2.html())
o.append(note_box(980, t1.top + t1.h + 28, 844, "고객은 201을 받았는데 메일은 " + b("주문을 못 찾아서", RED) + " 실패했어요", RED, 2, 27))
yy = t2.top + t2.h + 26
for k, (nm, seq, c_) in enumerate((("기본값", ["함수 끝", "답 보내기", "메일 보내기", "저장 마치기"], RED), ('scope="function"', ["함수 끝", "저장 마치기", "답 보내기", "메일 보내기"], SRV))):
    y_ = yy + k * 92
    o.append(p(f"position:absolute;left:96px;top:{y_ + 16}px;width:360px;font-family:{MONO};font-size:27px;font-weight:700;color:{c_}", nm, fade(3 + k)))
    for j, t_ in enumerate(seq):
        x_ = 470 + j * 344
        col = DB if "저장" in t_ else OR if "메일" in t_ else "#8A92A3"
        o.append(slot(x_, y_, 290, 72, t_, col, fade(3 + k), 27))
        if j < 3:
            o.append(arrow(x_ + 298, y_ + 36, x_ + 336, y_ + 36, SUB, 3 + k, 5, 14))
W("early", o, "의존성의 scope를 기본값으로 두면, 메일을 보내는 함수가 방금 만든 주문을 못 찾아요. 기본값에서는 답을 보내고 맡긴 일까지 끝난 다음에야 get_conn의 뒷부분이 돌아서 저장을 마쳐요. 맡긴 일은 새 연결로 읽으니 저장 전의 주문이 안 보여요. fetchone이 None을 돌려주고, None에서 이름을 꺼내려다 TypeError가 나요. 고객은 이미 201을 받은 뒤라 화면만 보면 알 수 없어요. 16강에서 모든 get_conn에 scope=\"function\"을 붙여 둔 덕분에 우리 코드에는 이 문제가 없어요. 여기서는 일부러 빼고 돌려 봤어요. 인터넷 예제를 옮겨 쓸 때 조심하세요. 근거는 FastAPI 공식 문서의 Dependencies with yield이고 2026년 12월 28일에 확인했어요." + CURLN + REALN)

rb_, rq_ = FACTS["rush_bg"][1], FACTS["rush_queue"][1]
o = [sec("enough")] + head(P2, "사라져도 괜찮은 짧은 일이면 BackgroundTasks로 충분해요")
RW = [["방문 기록을 한 줄 남기기", "하나쯤 빠져도 괜찮아요", "BackgroundTasks"], ["다 쓴 임시 파일 지우기", "못 지워도 다음에 지우면 돼요", "BackgroundTasks"],
      ["영수증, 결제 결과 알리기", "고객과 한 약속이라 꼭 가야 해요", "작업 큐"], ["몇 초 넘게 걸리는 계산", "서버의 일꾼과 CPU를 오래 붙들어요", "작업 큐"]]
o.append(table(96, 192, 1728, [("맡길 일", 600), ("사라지거나 길어지면", 700), ("이렇게", 428)], [[e(c) for c in r] for r in RW], 29, 84, attrs=STAGGER(1, 110), colors={(0, 2): PUR, (1, 2): PUR, (2, 2): WK, (3, 2): WK}))
o.append(p(f"position:absolute;left:96px;top:640px;width:1728px;font-size:31px;font-weight:700;color:{INK}", "고객 60명이 한꺼번에 주문하면 BackgroundTasks도 줄을 서요", fade(2)))
o.append(big(96, 700, 520, f"{rb_[-1]:.1f}", "초", "BackgroundTasks로 메일을 보낼 때 가장 늦은 답", RED, 2, size=76))
o.append(big(660, 700, 520, f"{rq_[-1]:.1f}", "초", "할 일을 줄에 적기만 할 때 가장 늦은 답", SRV, 2, size=76))
o.append(note_box(1240, 710, 584, b("일꾼 40명을 같이 써요", RED) + "<br>메일 보내기도 같은 일꾼이 맡아요. 메일에 붙들린 일꾼이 많으면 다음 고객이 자리를 기다려요", RED, 3, 27))
W("enough", o, "맡긴 일이 사라졌을 때 누가 곤란한지 물어보면 고르기 쉬워요. 방문 기록처럼 하나쯤 빠져도 되는 짧은 일은 BackgroundTasks가 가장 간단해요. FastAPI 공식 문서도 작은 일에는 이 도구를, 무거운 계산에는 큐를 쓰는 도구를 권해요. 영수증처럼 꼭 가야 하는 일과 오래 걸리는 일은 큐에 맡겨요. 숫자는 60명이 같은 순간에 주문했을 때 가장 늦게 답을 받은 고객의 시간이에요. 15강에서 본 것처럼 def 함수는 스레드 40개가 나눠 맡아요. add_task로 맡긴 def 함수도 같은 40개를 써요. 40명이 메일을 보내느라 3초씩 붙들려 있으면 다음 고객은 자리가 날 때까지 기다려요. 오른쪽 숫자는 오늘 만들 끝 코드로 잰 값이에요." + TIMEN)

# =====================================================================================================================
# Part 3: the line in Redis
# =====================================================================================================================
P3 = "3. 할 일을 Redis에 적어 두기"
o = [sec("idea")] + head(P3, "할 일을 적어 두는 줄과, 꺼내서 하는 사람을 나눠요")
o.append(nbox(96, 330, 330, 170, "쇼핑몰 서버", SRV, "적고 바로 답하기", None, fs=34))
o.append(panel(560, 200, 720, 430, "Redis", RDS, 1, "서버 밖에 있는 저장소"))
o.append(p(f"position:absolute;left:590px;top:268px;font-size:27px;font-weight:700;color:{INK}", "기다리는 줄 " + m("jobs:waiting", RDS), fade(1)))
for k in range(3):
    o.append(slot(590 + k * 222, 312, 206, 84, f"영수증 {3 - k}", RDS if k == 2 else "#C9A583", fade(1)))
o.append(p(f"position:absolute;left:590px;top:446px;font-size:27px;font-weight:700;color:{INK}", "하는 중인 줄 " + m("jobs:working", WK), fade(3)))
o.append(slot(1034, 492, 206, 84, "영수증 1", WK, fade(3)))
o.append(arrow(436, 400, 550, 370, SRV, 1, 6, 20))
o.append(arrow(1137, 402, 1137, 486, WK, 3, 6, 18))
o.append(nbox(1420, 330, 404, 170, "작업자", WK, "worker.py, 따로 켠 프로그램", 2, fs=34))
o.append(arrow(1410, 400, 1290, 370, WK, 2, 6, 20))
o.append(label(494, 330, "넣기", SRV, 1, 25, mono=False)); o.append(label(1352, 330, "꺼내기", WK, 2, 25, mono=False))
STP = [("작업", "할 일 하나예요. 번호, 종류, 상태를 적어 둬요", RDS), ("큐(queue)", "먼저 들어온 것부터 나가는 줄이에요. 음료 주문표를 꽂아 두는 줄과 같아요", RDS), ("작업자(worker)", "줄에서 하나씩 꺼내 처리하는 프로그램이에요. 서버와 따로 켜요", WK)]
o.append(f'<div style="position:absolute;left:96px;top:676px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise(4)} style="height:86px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:330px;flex:none;font-size:31px;font-weight:700;color:{c}", t) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for t, d, c in STP) + '</div>')
W("idea", o, "쇼핑몰의 주문표를 떠올리면 쉬워요. 계산대 직원은 주문표를 꽂고 바로 다음 고객을 받아요. 안쪽 직원은 먼저 꽂힌 주문표부터 하나씩 가져가서 만들어요. 계산대가 쇼핑몰 서버, 주문표 줄이 Redis, 안쪽 직원이 작업자예요. 줄을 두 개 두는 점이 중요해요. 꺼낸 작업을 그냥 지우지 않고 하는 중인 줄로 옮겨 둬요. 그래야 작업자가 하다가 꺼져도 무엇을 하던 중이었는지 남아요. 이 줄은 6파트에서 쓰여요. Redis는 17강에서 캐시로 썼던 그 컨테이너를 그대로 써요. 17강에서는 사라져도 되는 것만 두라고 했어요. 작업은 사라지면 안 되니, 진짜 서비스에서는 Redis가 1초마다 디스크에 적게 하는 설정도 켜요. 7파트의 남은 일에서 봐요.")

hd = {i: SC["hand"][i] for i in range(len(SC["hand"]))}
o = [sec("hand")] + head(P3, "Redis의 목록에 왼쪽으로 넣고 오른쪽에서 꺼내요")
rows = []
for i in (0, 1, 2, 3, 4, 5):
    rows.append(("cmd", hd[i]["cmd"]))
    rows += [("out", l) for l in clean(hd[i]["out"]).split("\n")]
t1 = T(96, 192, 1080, rows, 25, ASKT)
o.append(t1.html())
k1, k2 = t1.find("LPUSH todo A"), t1.find("BLMOVE")
o.append(t1.mark(1, k1, "LPUSH", SRV)); o.append(t1.mark(3, k2, "BLMOVE", WK))
o.append(note_box(1230, 196, 594, m("LPUSH 줄 값", SRV) + "<br>줄의 왼쪽 끝에 넣고 길이를 알려 줘요", SRV, 1, 28))
o.append(note_box(1230, 330, 594, m("LRANGE 줄 0 -1", DB) + "<br>처음부터 끝까지 보기만 해요. 나중에 넣은 B가 왼쪽이에요", DB, 2, 28))
o.append(note_box(1230, 500, 594, m("BLMOVE 줄1 줄2 RIGHT LEFT 1", WK) + "<br>줄1의 오른쪽 끝을 줄2의 왼쪽으로 옮기고 그 값을 알려 줘요. 줄이 비었으면 1초까지 기다려요", WK, 3, 28))
yy = t1.top + t1.h + 30
o.append(p(f"position:absolute;left:96px;top:{yy + 20}px;font-size:28px;font-weight:700;color:{DB}", m("todo", DB), fade(3)))
o.append(slot(220, yy, 130, 76, "B", DB, fade(3), 32)); o.append(slot(366, yy, 130, 76, "A", DB, fade(3), 32, filled=False))
o.append(arrow(510, yy + 38, 690, yy + 38, WK, 3, 6, 20))
o.append(p(f"position:absolute;left:720px;top:{yy + 20}px;font-size:28px;font-weight:700;color:{WK}", m("doing", WK), fade(3)))
o.append(slot(860, yy, 130, 76, "A", WK, fade(3), 32))
o.append(note_box(1040, yy, 784, "꺼내기와 옮기기가 " + b("한 번에", WK) + " 일어나서, 그 사이에 꺼져도 작업이 없어지지 않아요", WK, 4, 28))
W("hand", o, "목록은 값을 순서대로 담는 Redis의 자료형이에요. 왼쪽으로 넣고 오른쪽에서 꺼내면 먼저 넣은 A가 먼저 나와요. LPUSH의 L은 왼쪽이에요. BLMOVE는 한 목록의 끝에서 꺼내 다른 목록에 넣는 일을 한 번에 해요. RIGHT LEFT는 오른쪽에서 꺼내 왼쪽에 넣으라는 뜻이고, 맨 뒤의 1은 줄이 비었을 때 기다릴 초예요. 앞의 B는 blocking, 곧 기다린다는 뜻이에요. 다 끝난 작업은 LREM doing 1 A로 지워요. Redis 공식 문서의 LMOVE 쪽도 이 방법을 믿을 만한 큐라고 소개해요. 2026년 12월 28일에 확인했어요. docker exec에 -t를 붙이면 숫자 앞에 (integer)가, 글자에 따옴표가 붙어 보여요." + REALN)

o = [sec("jobs")] + head(P3, "jobs.py는 작업을 적고 번호를 줄에 세워요")
ed = part(JOBS, 1, len(JOBS), y=190, w=1060, fs=24, fname="jobs.py")
o.append(ed.html())
K = [ed.find(x) for x in ("store.incr", "job = {", "store.hset", "store.lpush", "store.hgetall")]
o.append(ed.lsp(1, K[0], 1, DB)); o.append(ed.lsp(2, K[1], 3, DB)); o.append(ed.lsp(3, K[3], 1, SRV)); o.append(ed.lsp(4, ed.find("def find_job"), 2, TEAL)); o.append(lspot_off(5))
RT = [(1, m("incr", DB), "작업 번호를 1씩 올려요. 17강에서 로그인 횟수를 센 명령이에요", DB), (2, m("hset", DB), "<b>job:7</b> 같은 이름 아래에 번호, 종류, 대상, 상태를 적어요. 파이썬의 사전 모양이에요", DB),
      (3, m("lpush", SRV), "기다리는 줄에는 번호만 넣어요. 자세한 내용은 번호로 찾아요", SRV), (4, m("hgetall", TEAL), "번호로 적어 둔 것을 모두 읽어요. 없으면 빈 사전이에요", TEAL)]
yy = 200
for od, t_, d_, c_ in RT:
    o.append(note_box(1210, yy, 614, t_ + "<br>" + d_, c_, od, 27)); yy += 168 if od != 2 else 208
W("jobs", o, "작업 하나를 적는 일은 세 단계예요. 번호를 받고, 내용을 적고, 번호를 줄에 세워요. hset은 해시라는 자료형에 써요. 이름 하나 아래에 칸을 여러 개 두는 모양이라, 상태 칸 하나만 바꾸기 쉬워요. 내용을 먼저 적고 줄에는 마지막에 세워요. 순서가 반대면 작업자가 번호를 꺼냈는데 내용이 아직 없을 수 있어요. kind는 일의 종류예요. 영수증은 receipt이고 target에 주문 번호가 들어가요. 5파트의 매출 보고서는 report이고 target이 비어 있어요. incr은 17강에서 썼고, 해시와 목록은 오늘 처음이에요.")

tq = secs("q_order", 0)[0]
o = [sec("add")] + head(P3, "orders.py는 메일을 보내지 않고 할 일만 적어요")
z_ = next(k for k, l in enumerate(ORD) if l.startswith("    saved ="))
wid = 1728
def codeline(tid, y, words, attrs=""):
    return (f'<div id="{tid}"{attrs} style="position:absolute;left:96px;top:{y}px;width:1728px;height:110px;border-radius:16px;background:{ED_BG};display:flex;align-items:center;padding-left:40px;box-sizing:border-box">'
            + p(f"font-family:{MONO};font-size:36px;font-weight:700;white-space:pre", "".join(tok(k, e(t).replace(" ", "&#160;"), f"color:{c}") for k, t, c in words)) + '</div>')
C1 = [("a", "tasks.", SY["var"]), ("b", "add_task", SY["fn"]), ("c", "(", SY["punc"]), ("x", "send_receipt", LT[OR]), ("f", ", saved[", SY["punc"]), ("g", '"id"', SY["str"]), ("h", "])", SY["punc"])]
C2 = [("a", "tasks.", SY["var"]), ("b", "add_task", SY["fn"]), ("c", "(", SY["punc"]), ("y", "add_job", LT[GR]), ("d", ", ", SY["punc"]), ("k", '"receipt"', SY["str"]), ("f", ", saved[", SY["punc"]), ("g", '"id"', SY["str"]), ("h", "])", SY["punc"])]
o.append(codeline("ln1", 196, C1, MORPH_FROM())); o.append(codeline("ln2", 196, C2, MORPH(1, "ln1")))
o.append(tag(1240, 251, "send_receipt를 add_job으로 바꿨어요", lt(GR), 1, 27))
q0 = SC["queue"][0]
t1 = T(96, 336, 1728, cmdrows("queue", 0), 27, ASKT, fade(2))
o.append(t1.html())
o.append(t1.box(3, len(t1.lines) - 1, t1.lines[-1][1], SRV))
t2 = T(96, t1.top + t1.h + 22, 800, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"]))], 25, MAILT, fade(3))
o.append(t2.html())
o.append(tag(t2.xs(1, t2.lines[1][1]) + 20, t2.y(1), "조용해요", lt(OR), 3, 25))
o.append(note_box(960, t2.top + 6, 864, b("아직 아무도 메일을 보내지 않았어요. ", OR) + "할 일이 적혀 있을 뿐이에요. 작업자는 다음 파트에서 만들어요", OR, 3, 29))
yy = t2.top + t2.h + 30
o.append(note_box(96, yy, 1728, m("add_job", GR) + "도 " + m("add_task", PUR) + "에 맡겨서 " + b("주문 저장이 끝난 뒤", DB) + "에 줄을 세워요. 먼저 세우면 작업자가 저장 전에 꺼내 주문을 못 찾을 수 있어요.", DB, 4, 30))
o.append(why("서버는 줄에 적기만 하고, 3초짜리 일은 맡지 않아요.", 5))
W("add", o, "BackgroundTasks에 맡기는 일이 메일 보내기에서 줄에 적기로 바뀌었어요. import도 receipt의 send_receipt에서 jobs의 add_job으로 바꿔요. 주문은 그대로 0.1초도 안 걸리고, 이제 서버는 메일과 상관이 없어요. add_job을 바로 부르지 않고 add_task로 맡긴 까닭이 있어요. 함수 안에서 바로 부르면 주문을 저장하기 전에 번호가 줄에 서요. 작업자가 그 틈에 꺼내면 주문을 못 찾아요. 열 번 돌려 봤을 때는 한 번도 어긋나지 않았지만, 순서가 정해져 있지 않으니 바쁜 날 어긋날 수 있어요. 대신 저장한 직후에 서버가 꺼지면 줄에 못 적는 틈이 남아요. 7파트에서 직접 봐요." + REALN + TIMEN)

o = [sec("peek")] + head(P3, "줄을 들여다보면 주문마다 할 일이 하나씩 서 있어요")
q2, q3 = SC["queue"][2], SC["queue"][3]
t1 = T(96, 196, 860, [("cmd", q2["cmd"])] + [("out", l) for l in clean(q2["out"]).split("\n")], 27, ASKT)
o.append(t1.html())
o.append(tag(t1.xs(2, "1") + 40, t1.y(2), "맨 아래가 오른쪽 끝, 먼저 온 1번이에요", lt(DB), 1, 26))
t2 = T(96, t1.top + t1.h + 26, 860, [("cmd", q3["cmd"])] + [("out", l) for l in clean(q3["out"]).split("\n")], 25, ASKT, fade(2))
o.append(t2.html())
hv = clean(q3["out"]).split("\n")
KV = dict(zip(hv[::2], hv[1::2]))
o.append(p(f"position:absolute;left:1030px;top:196px;font-size:31px;font-weight:700;color:{DB}", m("job:1", DB) + "에 적힌 것", fade(2)))
MEAN = {"id": "작업 번호", "kind": "무슨 일인지", "target": "몇 번 주문의 영수증인지", "status": "지금 어디까지 됐는지"}
o.append(table(1030, 250, 794, [("칸", 180), ("값", 240), ("뜻", 374)], [[k, v, MEAN[k]] for k, v in KV.items()], 28, 84, attrs=STAGGER(3, 120), colors={(k, 0): DB for k in range(4)} | {(3, 1): OR}, mono_cols=(0,)))
o.append(note_box(1030, 690, 794, "서버를 꺼도 이 줄은 남아요. " + b("할 일이 서버 밖에 있으니까요", SRV), SRV, 4, 30))
W("peek", o, "주문 두 건을 넣었더니 줄에 2와 1이 서 있어요. 왼쪽으로 넣었으니 먼저 들어온 1이 오른쪽 끝이고, 작업자는 오른쪽부터 꺼내요. HGETALL은 칸 이름과 값을 한 줄씩 번갈아 보여 줘요. 오른쪽 표는 같은 내용을 짝지어 놓은 거예요. target은 방금 만든 주문의 번호예요. 여러분 화면의 번호는 다를 수 있어요. 지금 쇼핑몰 서버를 껐다 켜고 다시 봐도 줄은 그대로예요. 2파트에서 사라졌던 할 일이 이번에는 남아 있어요." + REALN)

# =====================================================================================================================
# Part 4: the worker
# =====================================================================================================================
P4 = "4. 작업자가 하나씩 처리하기"
W1 = F["w/first"]
o = [sec("worker")] + head(P4, "worker.py는 꺼내고, 하고, 결과를 적는 일을 되풀이해요")
a_ = next(k for k, l in enumerate(W1) if l.startswith("def run"))
b_ = next(k for k, l in enumerate(W1) if l.startswith("def work_once"))
c0 = next(k for k, l in enumerate(W1) if l.startswith("if __name__"))
e0 = part(W1, a_ + 1, a_ + 4, y=184, w=1100, fs=22, fname="worker.py")
ed = part(W1, b_ + 1, c0 - 2, y=e0.top + e0.h + 14, w=1100, fs=22, fname="worker.py", lh=1.45)
e3 = part(W1, c0 + 1, len(W1), x=1230, y=652, w=594, fs=20, fname="worker.py", lh=1.4)
o.append(e0.html()); o.append(ed.html()); o.append(e3.html())
o.append(ed.lsp(1, ed.find("blmove"), 1, WK)); o.append(ed.lsp(2, ed.find('"하는 중"'), 1, DB)); o.append(ed.lsp(3, ed.find("try:"), 4, SRV)); o.append(ed.lsp(4, ed.find("mapping=done"), 3, WK)); o.append(lspot_off(5))
o.append(e3.lsp(5, e3.find("while True"), 2, OR)); o.append(lspot_off(6))
ST = [("꺼내요", "하는 중인 줄로 옮겨요. 1초까지 기다려요", WK), ("표시해요", "상태를 하는 중으로 바꿔요", DB), ("일해요", m("run", SRV) + "이 종류를 보고 맡아요. 실패하면 이유를 적어요", SRV),
      ("마쳐요", "결과를 적고 하루 뒤 지워지게 해요. 하는 중인 줄에서도 지워요", WK), ("되풀이해요", "끄기 전까지 다음 작업을 기다려요", OR)]
yy = 190
for k, (t_, d_, c_) in enumerate(ST):
    o.append(badge(1230, yy + 4, k + 1, c_, k + 1, 44))
    o.append(p(f"position:absolute;left:1292px;top:{yy}px;width:540px;font-size:25px;line-height:1.4;color:{INK};word-break:keep-all", b(t_, c_) + " " + d_, fade(k + 1)))
    yy += 90
W("worker", o, "작업자는 다섯 단계를 끝없이 되풀이하는 짧은 프로그램이에요. FastAPI도, 주소도 없어요. blmove는 앞에서 redis-cli로 해 본 BLMOVE예요. 파이썬에서는 기다릴 초가 줄 이름 바로 뒤에 와요. run은 kind를 보고 할 일을 고르는 함수예요. 영수증이면 1파트에서 만든 send_receipt를 그대로 불러요. 주문 번호만 받게 만들어 둔 덕분이에요. except Exception은 어떤 오류든 잡아서 상태에 실패라고 적어요. 여기서 안 잡으면 작업 하나가 틀렸을 때 작업자가 꺼지고 뒤의 작업이 모두 멈춰요. if __name__ 아래에 while을 둔 것은 테스트에서 이 파일을 import할 때 되풀이가 시작되지 않게 하려는 거예요. ONE_DAY는 끝난 작업의 결과를 하루만 두려고 정한 초예요. 수명은 끝난 다음에 붙여요. 줄에 세울 때 붙이면, 작업자가 하루 넘게 꺼져 있을 때 하지도 않은 일의 내용이 먼저 지워져요. 화면에는 맨 위의 import 세 줄과 ONE_DAY 줄을 뺐어요. 파일 하나를 세 창에 나눠 보여 줬고, 줄 번호가 이어져요.")

o = [sec("four")] + head(P4, "터미널은 네 개예요. 하는 일이 하나씩이에요")
BX = [(96, 196, "1", "쇼핑몰 서버", "uv run fastapi dev", "주문을 받고 할 일을 적어요. 파일을 저장하면 스스로 다시 켜져요", SRV), (976, 196, "2", "메일 서버", "uv run mail_server.py", "메일 회사 흉내예요. 보낸 메일이 여기에 찍혀요", OR),
      (96, 486, "3", "요청 보내는 곳", "curl …", "주문을 넣고, 상태를 묻고, 프로그램을 끄는 곳이에요", CLI), (976, 486, "4", "작업자", "uv run worker.py", "오늘 새로 켜요. 저장해도 다시 켜지지 않으니 고쳤으면 껐다 켜요", WK)]
for k, (x, y, n, t_, c_, d_, col) in enumerate(BX):
    o.append(f'<div{rise(1 if k < 3 else 2)} style="position:absolute;left:{x}px;top:{y}px;width:848px;height:260px;box-sizing:border-box;border-radius:0 0 16px 16px;background:#FFFFFF;border-top:8px solid {col}"></div>')
    o.append(badge(x + 40, y + 28, n, col, 1 if k < 3 else 2, 60))
    o.append(p(f"position:absolute;left:{x + 122}px;top:{y + 32}px;font-size:36px;font-weight:900;color:{col}", t_, fade(1 if k < 3 else 2)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:{y + 108}px;width:780px;box-sizing:border-box;padding:8px 18px;border-radius:10px;background:{TERM_BG};font-family:{MONO};font-size:27px;color:#FFFFFF", c_, fade(1 if k < 3 else 2)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:{y + 172}px;width:780px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", d_, fade(1 if k < 3 else 2)))
o.append(note_box(96, 790, 1728, "모두 " + m("~/shop-api", INK) + "에서 켜요. 화면을 넷으로 나누고 이 자리대로 두면, 어느 창에 무엇이 찍히는지 한눈에 보여요.", RC, 3, 31))
o.append(caption(890, "이 교안의 터미널 그림에도 같은 번호를 적었어요", 3, color=SUB, size=29))
W("four", o, "터미널 네 개의 자리를 정해 두면 헷갈리지 않아요. 1번 쇼핑몰 서버와 2번 메일 서버는 켜 두고, 3번에서만 명령을 쳐요. 4번 작업자는 이번 파트에서 새로 켜요. VS Code라면 터미널 창의 나누기 단추로 옆에 나란히 둘 수 있어요. 자주 놓치는 것이 하나 있어요. fastapi dev는 파일을 저장하면 다시 켜지지만, worker.py는 그렇지 않아요. receipt.py를 고쳤는데 결과가 그대로라면 작업자를 Ctrl+C로 끄고 다시 켜요. Windows는 Git Bash 창 네 개를 써도 돼요.")

o = [sec("work")] + head(P4, "작업자를 켜면 쌓여 있던 두 건을 차례로 보내요")
wk = SC["work"]
t1 = T(96, 196, 844, [("cmd", "uv run worker.py")] + logs("work", "work", 0), 25, WORKT)
t2 = T(980, 196, 844, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"]))] + logs("work", "mail", 0), 25, MAILT, fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.under(1, 2, "1번 작업 끝", WK))
t3 = T(96, t1.top + t1.h + 24, 844, [("cmd", wk[2]["cmd"])] + [("out", l) for l in clean(wk[2]["out"]).split("\n")], 24, ASKT, fade(2))
o.append(t3.html())
k_ = t3.find("끝")
o.append(t3.box(2, k_, "끝", SRV))
o.append(tag(t3.xs(k_, "끝") + 40, t3.y(k_), "상태가 바뀌고 결과가 생겼어요", lt(SRV), 2, 25))
o.append(note_box(980, t3.top + 10, 844, b("한 번에 하나씩이에요", WK) + "<br>작업자가 하나라서 두 건이면 6초쯤 걸려요. 고객은 이미 답을 받았으니 기다리지 않아요", WK, 3, 29))
o.append(note_box(980, t3.top + 180, 844, b("늦게 켜도 돼요", DB) + "<br>작업자가 없던 동안의 일도 줄에 남아 있어요", DB, 3, 29))
o.append(note_box(980, t3.top + 310, 844, b("새 주문은", CLI) + " 켜져 있는 작업자가 바로 꺼내요. 주문은 " + f"{tq:.2f}초예요", CLI, 4, 29))
W("work", o, "작업자를 켜자마자 기다리던 두 건을 순서대로 처리했어요. 작업자 화면에는 끝난 작업이, 메일 서버 화면에는 보낸 메일이 찍혀요. job:1을 다시 보면 상태가 끝으로 바뀌고 result 칸이 생겼어요. 작업자가 하나라서 메일도 한 통씩 가요. 두 통이면 6초쯤이에요. 주문이 많아져서 줄이 길어지면 작업자를 더 켜는 방법이 있는데, 지금 코드로는 조심할 점이 있어요. 7파트에서 봐요. 작업자가 켜져 있을 때 새 주문을 넣으면 곧바로 꺼내서 처리해요. 그때도 주문의 답은 빨라요." + REALN + TIMEN)

zr = clean(SC["zero"][0]["out"]).split("\n")
o = [sec("zero")] + head(P4, "기다릴 시간을 0으로 적으면 5초 뒤에 꺼져요")
W0 = F["w/zero"]
k_ = next(k for k, l in enumerate(W0) if "blmove" in l)
ed = part(W0, k_ + 1, k_ + 1, w=1728, fs=30, fname="worker.py")
o.append(ed.html())
o.append(ed.boxw(1, 0, " 0,", RED))
zl = zr[1:] if zr[0].startswith("작업을") else zr
tail_ = zr[-4:]
t1 = T(96, ed.top + ed.h + 26, 1728, [("cmd", "uv run worker.py"), ("out", zr[0]), ("dim", f"(중간 {len(zr) - 1 - len(tail_)}줄은 줄였어요)")] + [("file" if l.lstrip().startswith("File") else "err" if l.startswith("redis.") else "code", l) for l in tail_], 25, WORKT, fade(1))
o.append(t1.html())
o.append(t1.under(1, t1.find("redis.exceptions"), "TimeoutError", RED))
yy = t1.top + t1.h + 34
o.append(note_box(96, yy, 840, b("Redis에게 0은 끝없이 기다리라는 뜻이에요", DB) + "<br>줄이 비어 있으면 몇 시간이고 답하지 않아요", DB, 2, 29))
o.append(note_box(984, yy, 840, b("redis-py는 5초까지만 기다려요", RED) + "<br>답이 없으면 연결이 끊긴 줄 알고 오류를 내요. 8판부터 이 시간이 기본으로 들어 있어요", RED, 2, 29))
o.append(caption(yy + 170, "1초씩 기다리고 없으면 다시 묻는 지금 코드가 안전해요", 3, color=SRV, size=34))
o.append(why("redis-py가 포기하는 5초보다 먼저 돌아와서, 주문이 없는 시간에도 꺼지지 않아요.", 4))
W("zero", o, "인터넷 예제에는 기다릴 시간을 0으로 적은 코드가 많은데, 지금의 redis-py에서는 한가할 때마다 작업자가 꺼져요. Redis의 규칙으로 0은 끝없이 기다리라는 뜻이에요. 그런데 파이썬 쪽의 redis-py 8은 답을 5초까지만 기다려요. 새벽처럼 주문이 없는 시간에 5초가 지나면 TimeoutError가 나면서 작업자가 끝나 버려요. 바쁜 낮에 시험하면 못 찾는 문제예요. 그래서 1초만 기다리고, 없으면 None을 받아 return하고, while이 다시 부르게 했어요. 5초보다 짧으면 되고 꼭 1초일 필요는 없어요." + REALN)

o = [sec("failed")] + head(P4, "실패한 작업에는 이유가 남아요")
fl = SC["failed"]
t0 = T(96, 196, 844, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"])), ("dim", "^C")], 26, MAILT)
o.append(t0.html())
o.append(note_box(980, 206, 844, b("메일 서버를 끄고 주문했어요", OR) + "<br>메일 회사가 점검 중인 날이라고 생각해요. 주문은 평소처럼 201이에요", OR, None, 29))
t1 = T(96, t0.top + t0.h + 24, 1728, [("cmd", "uv run worker.py"), ("out", "작업을 기다려요")] + logs("failed", "work", 0), 26, WORKT, fade(1))
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 24, 844, [("cmd", fl[1]["cmd"])] + [("out", l) for l in clean(fl[1]["out"]).split("\n")][-4:], 26, ASKT, fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find("실패"), "실패", RED))
o.append(note_box(980, t2.top + 6, 844, b("작업자는 꺼지지 않아요", WK) + "<br>except가 오류를 잡아 적고 다음 작업을 기다려요", WK, 3, 29))
o.append(note_box(980, t2.top + 146, 844, b("저절로 다시 하지는 않아요", RED) + "<br>실패한 번호를 보고 사람이 판단해요. 10강에서 배운 다시 시도를 여기에 붙일 수도 있어요", RED, 3, 29))
W("failed", o, "메일 회사가 꺼져 있으면 작업은 실패로 끝나고 이유가 result에 남아요. Connection refused는 그 주소에서 듣는 프로그램이 없다는 뜻이에요. Mac에서는 앞의 숫자가 61로 보여요. BackgroundTasks였다면 서버 화면에 오류만 지나가고 어떤 주문이 실패했는지 찾기 어려워요. 지금은 job:번호를 보면 돼요. 다시 하기까지는 넣지 않았어요. 넣으려면 몇 번까지 할지, 얼마나 쉬었다 할지를 정해야 해요. 10강의 다시 시도하기를 떠올려 보세요. HGETALL의 결과는 아래쪽 네 줄만 보였어요. 메일 서버를 다시 켜 두고 다음으로 가요." + REALN)
