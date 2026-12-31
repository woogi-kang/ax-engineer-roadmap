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


SHOP, MAILT, ASKT, WORKT = "1번 터미널 · 쇼핑몰 서버", "2번 터미널 · 메일 서버", "3번 터미널 · 요청 보내기", "4번 터미널 · 작업자"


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


CURLN = " curl 응답에서 date, server 같은 헤더는 화면에서 뺐어요."

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 18강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.16;color:#F6F5F1">오래 걸리는<br>일 맡기기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">고객에게 먼저 응답하고<br>메일은 작업자가 보내요</p>']
cov.append(p("position:absolute;left:1010px;top:300px;font-size:28px;font-weight:700;color:#C9D2E3", "Redis에 저장한 작업", fade(2)))
for k, (t_, c_) in enumerate((("영수증 3", "#5B6B86"), ("영수증 2", "#5B6B86"), ("영수증 1", "#D08A2E"))):
    cov.append(f'<div{WIPE(2)}{DELAY(k * 200)} style="position:absolute;left:{1010 + k * 236}px;top:356px;width:220px;height:92px;border-radius:14px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:30px;font-weight:700;color:#FFFFFF", t_) + '</div>')
cov.append(arrow(1592, 470, 1592, 580, "#F2B66D", 3, 7, 24))
cov.append(f'<div{fade(3)} style="position:absolute;left:1364px;top:600px;width:438px;height:130px;box-sizing:border-box;border:4px solid #F29AC6;border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">' + p("font-size:36px;font-weight:900;color:#F29AC6", "작업자") + p("font-size:25px;color:#C9D2E3", "하나씩 꺼내서 메일 보내기") + '</div>')
W("cover", cov, "주문한 고객에게 먼저 응답하고, 오래 걸리는 메일은 나중에 보내게 고쳐요. 지금은 주문이 들어올 때마다 영수증 메일까지 보내고 응답해서 3초가 걸려요. 할 일을 Redis에 저장하고 바로 응답하면, 따로 실행한 작업자 프로그램이 하나씩 꺼내 메일을 보내요. 서버와 작업자를 일부러 강제 종료해 보면서 저장한 작업이 남아 있는지도 확인해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the customer waits for the receipt
# =====================================================================================================================
P1 = "1. 응답이 3초 걸리는 주문"
OW = F["o/wait"]
tw_ = secs("wait", 0)[0]
i_ = next(k for k, l in enumerate(OW) if l.startswith("    saved ="))
o = [sec("wait")] + head(P1, '메일을 보낸 뒤에 응답하면 주문 하나에 3초가 걸려요')
ed = part(OW, i_ + 1, i_ + 4, w=1728, fs=29)
o.append(ed.html())
k_ = ed.find("send_receipt")
o.append(ed.lsp(1, k_, 1, OR))
o.append(tag(ed.end(k_) + 40, ed.cy(k_), "메일을 다 보낼 때까지 기다려요", lt(OR), 1, 27))
o.append(lspot_off(2))
t1 = T(96, ed.top + ed.h + 28, 1728, cmdrows("wait", 0), 27, ASKT, fade(2))
o.append(t1.html())
o.append(t1.box(3, len(t1.lines) - 1, t1.lines[-1][1], RED))
t2 = T(96, t1.top + t1.h + 24, 1060, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"]))] + logs("wait", "mail", 1)[1:2], 26, MAILT, fade(2))
o.append(t2.html())
o.append(big(1220, t2.top + 6, 604, f"{tw_:.1f}", "초", "스프링노트 두 개를 주문하고 응답을 받기까지 걸린 시간", RED, 3))
W("wait", o, "주문을 저장한 뒤 메일까지 보내고 응답하기 때문에 주문 하나에 3초가 걸려요. 수업에서는 메일을 실제로 보내지 않고, 메일 회사 역할을 하는 mail_server.py를 나눠 드려요. 2초 동안 메일을 만들어 보내고 1초 뒤에 응답하는 서버예요. 터미널은 세 개를 열었어요. 1번에서 쇼핑몰 서버를, 2번에서 메일 서버를 실행하고, 3번에서 요청을 보내요. AUTH에는 boss로 로그인해서 받은 토큰이, ORDER에는 스프링노트 두 개를 주문하는 JSON이 들어 있어요. curl의 -w는 응답을 받은 뒤 걸린 시간을 출력하는 옵션이에요." + REALN + TIMEN)

R1 = F["receipt1"]
o = [sec("receipt")] + head(P1, 'receipt.py: 저장된 주문을 조회해서 메일 보내기')
a_ = next(k for k, l in enumerate(R1) if l.startswith("SQL"))
ed = part(R1, a_ + 1, len(R1), y=190, w=1180, fs=23, fname="receipt.py")
o.append(ed.html())
i1, i2, i3 = ed.find("SELECT products"), ed.find("with connect"), ed.find("httpx2.post")
o.append(ed.lsp(1, i1, 3, DB)); o.append(ed.lsp(2, i2, 2, SRV)); o.append(ed.lsp(3, i3, 5, OR)); o.append(lspot_off(4))
o.append(note_box(1320, ed.ly(i1), 504, b("주문 번호만 받아요", DB) + "<br>금액은 주문할 때 저장한 " + m("unit_price", DB) + "로 계산해요", DB, 1, 28))
o.append(note_box(1320, ed.ly(i2) - 40, 504, m("connect()", SRV) + "<br>요청에서 쓰던 연결과 별개로 새 연결을 열어요", SRV, 2, 28))
o.append(note_box(1320, ed.ly(i3) + 20, 504, m("httpx2.post", OR) + "<br>메일 회사에 요청하고 응답을 기다려요. 10초가 넘으면 오류를 내요", OR, 3, 28))
o.append(note_box(96, ed.top + ed.h + 26, 1728, "새 연결에서는 " + b("저장이 끝난 주문만", RED) + " 조회돼요. 그래서 앞 장에서 메일보다 먼저 " + m("conn.commit()", RED) + "을 실행했어요.", RED, 4, 30))
W("receipt", o, "send_receipt는 주문 번호만 받고 나머지 내용은 데이터베이스에서 조회해요. 번호만 넘기면 되니 4파트에서 만들 작업자에서도 이 함수를 그대로 호출해요. 금액은 orders의 unit_price로 계산해요. products의 price는 지금 판매하는 가격이라서, 주문한 뒤에 가격을 올리면 지난 주문의 영수증 금액까지 바뀌어요. 그래서 주문을 저장할 때 그때의 가격을 unit_price에 함께 넣어요. 열을 추가하는 SQL은 교안의 실습 1에 있어요. connect는 db.py에 있던 함수예요. 새로 연 연결에서는 다른 연결이 아직 commit하지 않은 주문이 조회되지 않아요. 그래서 앞 장의 orders.py에서는 commit으로 저장부터 끝냈어요. httpx2는 15강에서 배송비를 조회할 때 쓴 패키지예요. 이 함수는 def이고 스레드에서 실행되니 await 없이 httpx2.post로 요청해요. 메일 서버 주소는 settings.py의 mail_url에 적어요.")

o = [sec("line")] + head(P1, '저장은 금방 끝나고, 남은 시간은 메일 회사를 기다려요')
L = Line(96, 230, 1660, 3.5, 3, labw=330, rowh=118)
o.append(L.grid())
s_ = secs("bg", 0)[0]
o.append(L.name(0, "주문 저장", SRV, sub="데이터베이스"))
o.append(L.bar(0, 0, 0.06, SRV, "", 1))
o.append(L.end(0, 0.06, f"{s_:.2f}초", SRV, 1))
o.append(L.name(1, "영수증 메일", OR, sub="메일 회사"))
o.append(L.bar(1, 0.06, tw_, OR, "메일을 만들어 보내고 응답하기", 2))
o.append(L.end(1, tw_, f"{tw_ - s_:.0f}초", OR, 2))
o.append(L.name(2, "고객", CLI, sub="응답을 기다려요"))
o.append(L.bar(2, 0, tw_, None, "기다리기", 3, ghost=True))
o.append(L.end(2, tw_, f"{tw_:.1f}초", RED, 3))
o.append(note_box(96, 690, 840, b("응답하기 전에 끝낼 일", CLI) + "<br>주문을 저장하고 번호를 받는 일이에요. 응답에 주문 번호를 넣어야 해요", CLI, 4, 31))
o.append(note_box(984, 690, 840, b("응답한 뒤에 해도 되는 일", OR) + "<br>영수증 메일은 몇 초 늦게 도착해도 괜찮아요", OR, 4, 31))
o.append(caption(880, "저장이 끝나면 먼저 응답하고, 메일은 그다음에 보내요", 5, size=38))
W("line", o, "주문한 고객에게 바로 필요한 것은 주문이 저장됐다는 응답뿐이에요. 저장은 0.1초도 안 걸리고, 남은 3초는 메일 회사의 응답을 기다리는 시간이에요. 메일은 몇 초 늦게 도착해도 괜찮지만, 응답이 3초 늦으면 화면이 멈춘 줄 알고 주문 버튼을 다시 누르는 고객이 생겨요. 15강에서는 한 요청이 기다리는 동안 다른 요청을 처리하는 방법을 배웠어요. 오늘은 주문한 고객도 기다리지 않게 고쳐요. 막대는 3쪽에서 잰 시간으로 그렸고, 저장 시간은 다음 장에서 메일을 빼고 잰 값이에요.")

# =====================================================================================================================
# Part 2: BackgroundTasks
# =====================================================================================================================
P2 = "2. 응답한 뒤에 메일 보내기"
OB = F["o/bg"]
tb_ = secs("bg", 0)[0]
o = [sec("bg")] + head(P2, 'BackgroundTasks에 등록하면 응답이 먼저 나가요')
a_ = next(k for k, l in enumerate(OB) if l.startswith("def create_order"))
e1 = part(OB, a_ + 1, a_ + 6, w=1000, fs=25)
z_ = next(k for k, l in enumerate(OB) if l.startswith("    saved ="))
e2 = part(OB, z_ + 1, z_ + 3, y=e1.top + e1.h + 16, w=1728, fs=25)
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, e1.find("tasks:"), "tasks: BackgroundTasks", PUR))
o.append(tag(e1.end(e1.find("tasks:")) + 36, e1.cy(e1.find("tasks:")), "FastAPI가 값을 넣어 줘요", lt(PUR), 1, 26))
o.append(e2.boxw(2, 1, "tasks.add_task", PUR))
o.append(tag(e2.end(1) + 36, e2.cy(1), "응답을 보낸 뒤에 실행해요", lt(PUR), 2, 26))
o.append(note_box(1140, 206, 684, m('add_task(함수, 값)', PUR) + "<br>함수를 등록만 하고 실행은 나중에 해요. " + m("send_receipt", INK) + " 뒤에 괄호를 붙이지 마세요", PUR, 2, 28))
t1 = T(96, e2.top + e2.h + 24, 1728, cmdrows("bg", 0), 27, ASKT, fade(3))
o.append(t1.html())
o.append(t1.box(4, len(t1.lines) - 1, t1.lines[-1][1], SRV))
o.append(big(1140, 372, 320, f"{tw_:.1f}", "초", "메일을 보낸 뒤 응답", RED, 4, size=72))
o.append(big(1480, 372, 344, f"{tb_:.2f}", "초", "응답한 뒤 메일 보내기", SRV, 4, size=72))
W("bg", o, "세 군데만 고치면 3초 걸리던 응답이 0.1초 안에 와요. BackgroundTasks를 import하고, 함수에 tasks 매개변수를 추가하고, send_receipt를 바로 호출하는 대신 add_task로 등록해요. FastAPI는 응답을 보낸 다음에 등록된 함수를 실행해요. 메일은 2초쯤 지나서 메일 서버 화면에 나와요. add_task에는 함수 이름과 넘길 값을 따로 적어요. 괄호를 붙여 send_receipt(saved[\"id\"])라고 쓰면 그 자리에서 메일을 보내서 다시 3초가 걸려요. conn.commit()은 지웠어요. 함수가 끝나고 응답이 나가기 전에 get_conn이 저장을 마치기 때문이에요. 이 순서는 세 장 뒤에서 자세히 봐요.")

o = [sec("lost")] + head(P2, '메일을 보내는 중에 서버가 꺼지면 메일이 사라져요')
r3 = SC["lost3"]
rows = [("cmd", r3[0]["cmd"])] + [("out", l) for l in clean(r3[0]["out"]).split("\n")] + [("cmd", r3[1]["cmd"]), ("err", clean(r3[1]["out"]))]
t1 = T(96, 196, 1728, rows, 25, ASKT)
o.append(t1.html())
k_ = t1.find("crash.py")
o.append(t1.mark(1, k_, "crash.py", RED))
o.append(tag(t1.xs(k_, t1.lines[k_][1]) + 40, t1.y(k_), "서버를 강제 종료해요", lt(RED), 1, 26))
t2 = T(96, t1.top + t1.h + 22, 1040, logs("lost3", "mail", 1, 2), 25, MAILT, fade(2))
o.append(t2.html())
t3 = T(1160, t2.top, 664, [("cmd", "… SELECT id, product_id, qty …")] + [("out", l) for l in clean(r3[3]["out"]).split("\n")], 24, ASKT, fade(2))
o.append(t3.html())
yy = max(t2.top + t2.h, t3.top + t3.h) + 26
o.append(big(96, yy, 420, "3", "건", "저장된 주문", SRV, 3, size=80))
o.append(big(540, yy, 420, "0", "통", "보낸 메일", RED, 3, size=80))
o.append(note_box(1000, yy + 10, 824, "고객은 " + b("201 응답", SRV) + "을 받았지만 영수증은 받지 못해요. 서버를 다시 실행해도 메일은 나가지 않아요", RED, 4, 30))
W("lost", o, "주문 세 건은 저장됐는데 메일은 한 통도 나가지 않았어요. 주문을 세 번 보내고 바로 서버를 강제 종료한 결과예요. crash.py는 나눠 드리는 파일이고, Mac에서 kill -9를 실행한 것처럼 프로그램에 정리할 시간을 주지 않고 종료해요. 메일 서버는 메일을 만들던 중에 연결이 끊긴 것을 확인하고 세 통 모두 보내지 않았어요. Ctrl+C로 종료하면 결과가 달라요. 직접 해 보니 서버가 하던 작업을 마치고 꺼져서 메일이 나갔어요. 하지만 정전이나 메모리 부족으로 꺼질 때는 작업을 마칠 시간이 없어요. for문은 주문을 세 번 보내는 bash 문법이고, SELECT 명령의 앞뒤는 화면에서 줄였어요.")

o = [sec("memory")] + head(P2, '등록한 작업은 서버의 메모리에만 있어요')
o.append(panel(96, 200, 860, 460, "쇼핑몰 서버", SRV, None, "프로세스 하나"))
o.append(p(f"position:absolute;left:130px;top:282px;font-size:27px;color:{SUB}", "메모리에 등록한 작업"))
for k in range(3):
    o.append(slot(130 + k * 266, 334, 246, 96, f"영수증 {k + 1}", RED, fade(1), filled=False))
o.append(p(f"position:absolute;left:130px;top:462px;width:790px;font-size:40px;font-weight:900;color:{RED}", "서버가 꺼지면 사라져요", fade(1)))
o.append(p(f"position:absolute;left:130px;top:536px;width:790px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", m("add_task", PUR) + "로 등록한 작업은 서버가 실행되는 동안만 있어요", fade(1)))
o.append(cyl(1260, 210, 440, 270, "PostgreSQL", DB, "주문 3건", ""))
o.append(arrow(976, 345, 1240, 345, DB, None, 6, 20))
o.append(p(f"position:absolute;left:1130px;top:500px;width:700px;text-align:center;font-size:40px;font-weight:900;color:{SRV}", "그대로 남아요", fade(2)))
o.append(p(f"position:absolute;left:1130px;top:572px;width:700px;text-align:center;font-size:28px;color:{INK}", "서버와 별개로 디스크에 저장했어요", fade(2)))
o.append(note_box(96, 712, 1728, b("해결 방법: ") + "보낼 메일도 주문처럼 서버 밖에 저장해요. 서버가 꺼져도 작업이 남고, 다른 프로그램이 이어서 처리할 수 있어요.", RC, 3, 32))
o.append(why("작업을 저장한 곳과 처리하는 프로그램을 나누면, 하나가 꺼져도 이어서 처리해요.", 4))
W("memory", o, "보낼 메일이 서버의 메모리에만 있어서 서버와 함께 사라졌어요. 프로세스가 끝나면 운영체제가 그 프로세스의 메모리를 비워요. 주문은 PostgreSQL이 디스크에 저장했으니 서버가 꺼져도 남았어요. 메일을 보내는 작업도 서버 밖에 저장하면 이 문제를 막을 수 있어요. 저장하는 방법을 다루기 전에 BackgroundTasks를 쓸 때 자주 나는 오류 하나와, BackgroundTasks만으로 충분한 경우를 확인해요.")

OE = F["o/early"]
er = SC["early"][0]
o = [sec("early")] + head(P2, 'scope="function"이 없으면 저장하기 전에 메일을 보내요')
a_ = next(k for k, l in enumerate(OE) if l.startswith("def create_order"))
e1 = part(OE, a_ + 1, a_ + 6, w=860, fs=25)
o.append(e1.html())
k_ = e1.find("conn=")
o.append(e1.under(1, k_, "Depends(get_conn)", RED))
o.append(tag(e1.end(k_) + 30, e1.cy(k_), "scope를 지웠어요", lt(RED), 1, 26))
rs = [r for r in cmdrows("early", 0)]
t1 = T(980, 196, 844, [("cmd", 'curl -i localhost:8000/orders …')] + [r for r in rs[1:] if r[1].strip()], 26, ASKT, fade(1))
o.append(t1.html())
el = [l for l in er["api"] if l.startswith("TypeError") or "order['name']" in l]
t2 = S_(96, max(e1.top + e1.h, t1.top + t1.h) + 22, 1728, [f"(위쪽 {len(er['api']) - 3}줄은 줄였어요)"] + er["api"][-3:], 25, SHOP, fade(2))
o.append(t2.html())
o.append(note_box(980, t1.top + t1.h + 28, 844, "고객은 201을 받았지만 메일 함수는 " + b("주문을 찾지 못해", RED) + " 실패했어요", RED, 2, 27))
yy = t2.top + t2.h + 26
for k, (nm, seq, c_) in enumerate((("기본값", ["함수 끝", "응답 보내기", "메일 보내기", "주문 저장"], RED), ('scope="function"', ["함수 끝", "주문 저장", "응답 보내기", "메일 보내기"], SRV))):
    y_ = yy + k * 92
    o.append(p(f"position:absolute;left:96px;top:{y_ + 16}px;width:360px;font-family:{MONO};font-size:27px;font-weight:700;color:{c_}", nm, fade(3 + k)))
    for j, t_ in enumerate(seq):
        x_ = 470 + j * 344
        col = DB if "저장" in t_ else OR if "메일" in t_ else "#8A92A3"
        o.append(slot(x_, y_, 290, 72, t_, col, fade(3 + k), 27))
        if j < 3:
            o.append(arrow(x_ + 298, y_ + 36, x_ + 336, y_ + 36, SUB, 3 + k, 5, 14))
W("early", o, "의존성의 scope를 기본값으로 두면 메일 함수가 방금 만든 주문을 찾지 못해요. get_conn의 yield 뒷부분이 응답을 보내고 백그라운드 작업까지 끝난 다음에 실행돼서, 주문이 그때 저장되기 때문이에요. 메일 함수는 새 연결로 조회하니 저장되기 전의 주문이 나오지 않아요. fetchone이 None을 반환하고, None에서 이름을 꺼내려다 TypeError가 나요. 고객은 이미 201을 받았기 때문에 화면만 봐서는 실패한 것을 알 수 없어요. 16강에서 모든 get_conn에 scope=\"function\"을 붙여 둬서 우리 코드에는 이 문제가 없어요. 여기서는 일부러 지우고 실행했어요. 인터넷 예제를 옮겨 쓸 때는 scope가 있는지 확인하세요. FastAPI 공식 문서의 Dependencies with yield에서 2026년 12월 28일에 확인한 내용이에요." + CURLN)

rb_, rq_ = FACTS["rush_bg"][1], FACTS["rush_queue"][1]
o = [sec("enough")] + head(P2, 'BackgroundTasks로 충분한 일과 작업 큐가 필요한 일')
RW = [["방문 기록 한 줄 저장하기", "하나쯤 빠져도 괜찮아요", "BackgroundTasks"], ["다 쓴 임시 파일 지우기", "못 지워도 다음에 지우면 돼요", "BackgroundTasks"],
      ["영수증이나 결제 결과 보내기", "빠지면 고객이 곤란해요", "작업 큐"], ["몇 초 넘게 걸리는 계산", "서버의 스레드와 CPU를 오래 써요", "작업 큐"]]
o.append(table(96, 192, 1728, [("할 일", 600), ("사라지거나 오래 걸리면", 700), ("쓸 방법", 428)], [[e(c) for c in r] for r in RW], 29, 84, attrs=STAGGER(1, 110), colors={(0, 2): PUR, (1, 2): PUR, (2, 2): WK, (3, 2): WK}))
o.append(p(f"position:absolute;left:96px;top:640px;width:1728px;font-size:31px;font-weight:700;color:{INK}", "고객 60명이 동시에 주문했을 때 가장 늦은 응답", fade(2)))
o.append(big(96, 700, 520, f"{rb_[-1]:.1f}", "초", "BackgroundTasks로 메일을 보낼 때", RED, 2, size=76))
o.append(big(660, 700, 520, f"{rq_[-1]:.1f}", "초", "작업 큐에 저장하기만 할 때", SRV, 2, size=76))
o.append(note_box(1240, 710, 584, b("스레드 40개를 함께 써요", RED) + "<br>메일을 보내는 함수도 같은 스레드에서 실행돼요. 40개를 모두 쓰면 다음 요청이 기다려요", RED, 3, 27))
W("enough", o, "작업이 사라졌을 때 누가 곤란해지는지 생각하면 방법을 고르기 쉬워요. 방문 기록처럼 하나쯤 빠져도 되고 금방 끝나는 일에는 BackgroundTasks가 가장 간단해요. FastAPI 공식 문서도 작은 작업에는 BackgroundTasks를, 무거운 계산에는 큐를 쓰는 도구를 권해요. 영수증 메일처럼 꼭 처리해야 하는 일과 오래 걸리는 일은 작업 큐에 넣어요. 아래 숫자는 60명이 동시에 주문했을 때 가장 늦게 응답을 받은 고객의 시간이에요. 15강에서 본 것처럼 def 함수는 스레드 40개에서 나눠 실행되고, add_task로 등록한 def 함수도 같은 40개를 써요. 스레드 40개가 모두 메일을 보내느라 3초씩 기다리면 다음 요청은 빈 스레드가 생길 때까지 기다려요. 오른쪽 숫자는 오늘 완성할 코드로 쟀어요.")

# =====================================================================================================================
# Part 3: the line in Redis
# =====================================================================================================================
P3 = "3. Redis에 작업 저장하기"
o = [sec("idea")] + head(P3, '작업을 저장하는 서버와 처리하는 작업자 나누기')
o.append(nbox(96, 330, 330, 170, "쇼핑몰 서버", SRV, "저장하고 바로 응답", None, fs=34))
o.append(panel(560, 200, 720, 430, "Redis", RDS, 1, "서버와 별개인 저장소"))
o.append(p(f"position:absolute;left:590px;top:268px;font-size:27px;font-weight:700;color:{INK}", "대기 큐 " + m("jobs:waiting", RDS), fade(1)))
for k in range(3):
    o.append(slot(590 + k * 222, 312, 206, 84, f"영수증 {3 - k}", RDS if k == 2 else "#C9A583", fade(1)))
o.append(p(f"position:absolute;left:590px;top:446px;font-size:27px;font-weight:700;color:{INK}", "처리 중 목록 " + m("jobs:working", WK), fade(3)))
o.append(slot(1034, 492, 206, 84, "영수증 1", WK, fade(3)))
o.append(arrow(436, 400, 550, 370, SRV, 1, 6, 20))
o.append(arrow(1137, 402, 1137, 486, WK, 3, 6, 18))
o.append(nbox(1420, 330, 404, 170, "작업자", WK, "worker.py, 따로 실행", 2, fs=34))
o.append(arrow(1410, 400, 1290, 370, WK, 2, 6, 20))
o.append(label(494, 330, "넣기", SRV, 1, 25, mono=False)); o.append(label(1352, 330, "꺼내기", WK, 2, 25, mono=False))
STP = [("작업(job)", "처리할 일 하나예요. 번호, 종류, 상태를 함께 저장해요", RDS), ("큐(queue)", "먼저 넣은 것을 먼저 꺼내는 자료 구조예요", RDS), ("작업자(worker)", "큐에서 작업을 하나씩 꺼내 처리하는 프로그램이에요. 서버와 따로 실행해요", WK)]
o.append(f'<div style="position:absolute;left:96px;top:676px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise(4)} style="height:86px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:330px;flex:none;font-size:31px;font-weight:700;color:{c}", t) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for t, d, c in STP) + '</div>')
W("idea", o, "서버는 할 일을 저장하기만 하고, 처리는 따로 실행한 작업자가 맡아요. 서버가 영수증 작업을 대기 큐에 넣고 바로 응답하면, 작업자가 먼저 들어온 작업부터 하나씩 꺼내 메일을 보내요. Redis에는 대기 큐와 처리 중 목록을 따로 둬요. 작업자는 꺼낸 작업을 지우지 않고 처리 중 목록으로 옮겨요. 그래야 작업자가 도중에 꺼져도 어떤 작업을 처리하고 있었는지 남아요. 이 목록은 6파트에서 써요. 컨테이너는 17강에서 캐시로 쓴 my-redis를 그대로 써요. 17강에서는 사라져도 되는 데이터만 넣었지만 작업은 사라지면 안 돼요. 그래서 실제 서비스에서는 Redis가 1초마다 디스크에 저장하는 설정도 켜요. 7파트의 남은 과제에서 다뤄요.")

hd = {i: SC["hand"][i] for i in range(len(SC["hand"]))}
o = [sec("hand")] + head(P3, '리스트의 왼쪽에 넣고 오른쪽에서 꺼내기')
rows = []
for i in (0, 1, 2, 3, 4, 5):
    rows.append(("cmd", hd[i]["cmd"]))
    rows += [("out", l) for l in clean(hd[i]["out"]).split("\n")]
t1 = T(96, 192, 1080, rows, 25, ASKT)
o.append(t1.html())
k1, k2 = t1.find("LPUSH todo A"), t1.find("BLMOVE")
o.append(t1.mark(1, k1, "LPUSH", SRV)); o.append(t1.mark(3, k2, "BLMOVE", WK))
o.append(note_box(1230, 196, 594, m("LPUSH 큐 값", SRV) + "<br>왼쪽 끝에 값을 넣고 길이를 반환해요", SRV, 1, 28))
o.append(note_box(1230, 330, 594, m("LRANGE 큐 0 -1", DB) + "<br>처음부터 끝까지 조회해요. 나중에 넣은 B가 왼쪽에 있어요", DB, 2, 28))
o.append(note_box(1230, 500, 594, m("BLMOVE 큐1 큐2 RIGHT LEFT 1", WK) + "<br>오른쪽 끝 값을 큐2의 왼쪽으로 옮기고 반환해요. 큐1이 비었으면 1초까지 기다려요", WK, 3, 28))
yy = t1.top + t1.h + 30
o.append(p(f"position:absolute;left:96px;top:{yy + 20}px;font-size:28px;font-weight:700;color:{DB}", m("todo", DB), fade(3)))
o.append(slot(220, yy, 130, 76, "B", DB, fade(3), 32)); o.append(slot(366, yy, 130, 76, "A", DB, fade(3), 32, filled=False))
o.append(arrow(510, yy + 38, 690, yy + 38, WK, 3, 6, 20))
o.append(p(f"position:absolute;left:720px;top:{yy + 20}px;font-size:28px;font-weight:700;color:{WK}", m("doing", WK), fade(3)))
o.append(slot(860, yy, 130, 76, "A", WK, fade(3), 32))
o.append(note_box(1040, yy, 784, "꺼내기와 옮기기를 " + b("명령 하나로", WK) + " 처리해서, 그 사이에 꺼져도 작업이 사라지지 않아요", WK, 4, 28))
W("hand", o, "왼쪽으로 넣고 오른쪽에서 꺼내면 먼저 넣은 A가 먼저 나와요. 리스트는 값을 순서대로 저장하는 Redis의 자료형이에요. LPUSH의 L은 왼쪽(left)을 뜻해요. BLMOVE는 한 리스트의 끝에서 값을 꺼내 다른 리스트에 넣는 일을 한 번에 해요. RIGHT LEFT는 오른쪽에서 꺼내 왼쪽에 넣으라는 뜻이고, 맨 뒤의 1은 리스트가 비었을 때 기다릴 시간(초)이에요. 앞의 B는 blocking의 첫 글자로, 값이 들어올 때까지 기다린다는 뜻이에요. 처리가 끝난 작업은 LREM doing 1 A로 지워요. Redis 공식 문서의 LMOVE 페이지도 이 방법을 신뢰할 수 있는 큐(reliable queue)로 소개해요. 2026년 12월 28일에 확인했어요. docker exec에 -t를 붙이면 숫자 앞에 (integer)가, 문자열에 따옴표가 붙어 나와요.")

o = [sec("jobs")] + head(P3, 'jobs.py: 작업 내용을 저장하고 번호를 큐에 넣기')
ed = part(JOBS, 1, len(JOBS), y=190, w=1060, fs=24, fname="jobs.py")
o.append(ed.html())
K = [ed.find(x) for x in ("store.incr", "job = {", "store.hset", "store.lpush", "store.hgetall")]
o.append(ed.lsp(1, K[0], 1, DB)); o.append(ed.lsp(2, K[1], 3, DB)); o.append(ed.lsp(3, K[3], 1, SRV)); o.append(ed.lsp(4, ed.find("def find_job"), 2, TEAL)); o.append(lspot_off(5))
RT = [(1, m("incr", DB), "작업 번호를 1씩 올려요. 17강에서 로그인 횟수를 셀 때 썼어요", DB), (2, m("hset", DB), "<b>job:7</b> 같은 이름으로 번호, 종류, 대상, 상태를 저장해요. 파이썬의 딕셔너리와 비슷해요", DB),
      (3, m("lpush", SRV), "대기 큐에는 번호만 넣어요. 자세한 내용은 번호로 조회해요", SRV), (4, m("hgetall", TEAL), "번호로 저장한 내용을 모두 가져와요. 없으면 빈 딕셔너리예요", TEAL)]
yy = 200
for od, t_, d_, c_ in RT:
    o.append(note_box(1210, yy, 614, t_ + "<br>" + d_, c_, od, 27)); yy += 168 if od != 2 else 208
W("jobs", o, "작업 하나를 저장할 때는 번호를 만들고, 내용을 저장하고, 번호를 큐에 넣어요. hset은 해시라는 자료형에 써요. 해시는 이름 하나 아래에 필드를 여러 개 저장하는 자료형이라 상태 필드 하나만 바꾸기 쉬워요. 큐에는 내용을 저장한 다음 마지막에 넣어요. 순서가 반대면 작업자가 번호를 꺼냈을 때 내용이 아직 없을 수 있어요. kind는 작업의 종류예요. 영수증은 receipt이고 target에 주문 번호가 들어가요. 5파트의 매출 보고서는 report이고 target이 비어 있어요. incr은 17강에서 썼고, 해시와 리스트는 오늘 처음 써요.")

tq = secs("q_order", 0)[0]
o = [sec("add")] + head(P3, 'orders.py: 메일을 보내는 대신 작업을 큐에 넣기')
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
t2 = T(96, t1.top + t1.h + 22, 860, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"]))], 25, MAILT, fade(3))
o.append(t2.html())
o.append(tag(t2.xs(1, t2.lines[1][1]) + 20, t2.y(1), "보낸 메일이 없어요", lt(OR), 3, 25))
o.append(note_box(990, t2.top + 6, 834, b("메일은 아직 나가지 않았어요. ", OR) + "큐에 작업만 들어 있어요. 작업자는 다음 파트에서 만들어요", OR, 3, 29))
yy = t2.top + t2.h + 30
o.append(note_box(96, yy, 1728, m("add_job", GR) + "도 " + m("add_task", PUR) + "로 등록해서 " + b("주문 저장이 끝난 뒤", DB) + " 큐에 넣어요. 먼저 넣으면 작업자가 저장되기 전의 주문을 찾다가 실패할 수 있어요.", DB, 4, 30))
o.append(why("서버의 스레드가 3초 동안 메일을 기다리지 않아도 돼요.", 5))
W("add", o, "BackgroundTasks에 등록하는 함수를 send_receipt에서 add_job으로 바꿔요. import도 receipt의 send_receipt에서 jobs의 add_job으로 바꿔요. 주문은 그대로 0.1초 안에 응답하고, 메일 회사가 느려도 서버에는 영향이 없어요. add_job도 바로 호출하지 않고 add_task로 등록해요. 경로 함수 안에서 바로 호출하면 주문을 저장하기 전에 번호가 큐에 들어가요. 그 사이에 작업자가 번호를 꺼내면 주문을 찾지 못해요. 열 번 실행했을 때는 한 번도 실패하지 않았지만, 순서가 보장되지 않으니 요청이 몰리면 실패할 수 있어요. 반대로 주문을 저장한 직후에 서버가 꺼지면 큐에 넣지 못하는 문제가 남아요. 7파트에서 확인해요.")

o = [sec("peek")] + head(P3, '큐에 주문마다 작업이 하나씩 들어 있어요')
q2, q3 = SC["queue"][2], SC["queue"][3]
t1 = T(96, 196, 860, [("cmd", q2["cmd"])] + [("out", l) for l in clean(q2["out"]).split("\n")], 27, ASKT)
o.append(t1.html())
o.append(tag(t1.xs(2, "1") + 40, t1.y(2), "오른쪽 끝, 먼저 넣은 1번", lt(DB), 1, 26))
t2 = T(96, t1.top + t1.h + 26, 860, [("cmd", q3["cmd"])] + [("out", l) for l in clean(q3["out"]).split("\n")], 25, ASKT, fade(2))
o.append(t2.html())
hv = clean(q3["out"]).split("\n")
KV = dict(zip(hv[::2], hv[1::2]))
o.append(p(f"position:absolute;left:1030px;top:196px;font-size:31px;font-weight:700;color:{DB}", m("job:1", DB) + "에 저장된 내용", fade(2)))
MEAN = {"id": "작업 번호", "kind": "작업의 종류", "target": "영수증을 보낼 주문 번호", "status": "진행 상태"}
o.append(table(1030, 250, 794, [("필드", 180), ("값", 240), ("뜻", 374)], [[k, v, MEAN[k]] for k, v in KV.items()], 28, 84, attrs=STAGGER(3, 120), colors={(k, 0): DB for k in range(4)} | {(3, 1): OR}, mono_cols=(0,)))
o.append(note_box(1030, 690, 794, "서버를 종료해도 " + b("큐에 넣은 작업은 남아요", SRV), SRV, 4, 30))
W("peek", o, "주문 두 건을 넣었더니 큐에 2와 1이 들어 있어요. 왼쪽으로 넣었으니 먼저 들어온 1이 오른쪽 끝이고, 작업자는 오른쪽부터 꺼내요. HGETALL은 필드 이름과 값을 한 줄씩 번갈아 출력해요. 오른쪽 표는 같은 내용을 필드별로 정리한 거예요. target은 방금 만든 주문의 번호이고, 여러분 화면의 번호는 다를 수 있어요. 쇼핑몰 서버를 종료했다가 다시 실행하고 조회해도 큐의 내용은 그대로예요. 2파트에서는 서버와 함께 사라졌던 작업이 이번에는 남아 있어요.")

# =====================================================================================================================
# Part 4: the worker
# =====================================================================================================================
P4 = "4. 작업자로 하나씩 처리하기"
W1 = F["w/first"]
o = [sec("worker")] + head(P4, 'worker.py: 작업을 꺼내 처리하고 결과 저장하기')
a_ = next(k for k, l in enumerate(W1) if l.startswith("def run"))
b_ = next(k for k, l in enumerate(W1) if l.startswith("def work_once"))
c0 = next(k for k, l in enumerate(W1) if l.startswith("if __name__"))
e0 = part(W1, a_ + 1, a_ + 4, y=184, w=1100, fs=22, fname="worker.py")
ed = part(W1, b_ + 1, c0 - 2, y=e0.top + e0.h + 14, w=1100, fs=22, fname="worker.py", lh=1.45)
e3 = part(W1, c0 + 1, len(W1), x=1230, y=652, w=594, fs=20, fname="worker.py", lh=1.4)
o.append(e0.html()); o.append(ed.html()); o.append(e3.html())
o.append(ed.lsp(1, ed.find("blmove"), 1, WK)); o.append(ed.lsp(2, ed.find('"하는 중"'), 1, DB)); o.append(ed.lsp(3, ed.find("try:"), 4, SRV)); o.append(ed.lsp(4, ed.find("mapping=done"), 3, WK)); o.append(lspot_off(5))
o.append(e3.lsp(5, e3.find("while True"), 2, OR)); o.append(lspot_off(6))
ST = [("꺼내기", "처리 중 목록으로 옮겨요. 큐가 비었으면 1초까지 기다려요", WK), ("상태 바꾸기", "하는 중으로 저장해요", DB), ("처리하기", m("run", SRV) + "이 종류에 맞는 함수를 호출해요. 실패하면 이유를 남겨요", SRV),
      ("마무리", "결과를 하루 동안 저장하고, 처리 중 목록에서 번호를 지워요", WK), ("반복하기", "종료할 때까지 다음 작업을 기다려요", OR)]
yy = 190
for k, (t_, d_, c_) in enumerate(ST):
    o.append(badge(1230, yy + 4, k + 1, c_, k + 1, 44))
    o.append(p(f"position:absolute;left:1292px;top:{yy}px;width:540px;font-size:25px;line-height:1.4;color:{INK};word-break:keep-all", b(t_, c_) + " " + d_, fade(k + 1)))
    yy += 90
W("worker", o, "작업자는 큐에서 작업을 꺼내 처리하는 일을 계속 반복하는 프로그램이에요. FastAPI를 쓰지 않고 주소도 없어요. blmove는 앞에서 redis-cli로 실행한 BLMOVE예요. 파이썬에서는 기다릴 시간이 큐 이름 바로 뒤에 와요. run은 kind를 보고 실행할 함수를 골라요. 영수증이면 1파트에서 만든 send_receipt를 그대로 호출해요. except Exception은 어떤 오류든 잡아서 상태를 실패로 저장해요. 여기서 잡지 않으면 작업 하나가 실패했을 때 작업자가 종료되고 뒤의 작업도 모두 멈춰요. while을 if __name__ 아래에 둔 이유는 테스트에서 이 파일을 import할 때 반복이 시작되지 않게 하기 위해서예요. ONE_DAY는 끝난 작업의 결과를 저장해 둘 시간을 초로 적은 값이에요. 만료 시간은 처리가 끝난 다음에 정해요. 큐에 넣을 때 정하면 작업자가 하루 넘게 꺼져 있는 동안 처리하지 않은 작업의 내용이 지워져요. 맨 위의 import 세 줄과 ONE_DAY 줄은 화면에서 뺐어요. 편집기 세 개는 모두 worker.py이고 줄 번호가 이어져요.")

o = [sec("four")] + head(P4, '터미널 네 개에서 실행할 프로그램')
BX = [(96, 196, "1", "쇼핑몰 서버", "uv run fastapi dev", "주문을 받고 작업을 큐에 넣어요. 파일을 저장하면 자동으로 다시 시작해요", SRV), (976, 196, "2", "메일 서버", "uv run mail_server.py", "메일 회사 역할을 해요. 보낸 메일이 여기에 나와요", OR),
      (96, 486, "3", "요청 보내기", "curl …", "주문하고, 상태를 조회하고, crash.py를 실행해요", CLI), (976, 486, "4", "작업자", "uv run worker.py", "큐의 작업을 처리해요. 저장해도 다시 시작하지 않으니 직접 다시 실행해요", WK)]
for k, (x, y, n, t_, c_, d_, col) in enumerate(BX):
    o.append(f'<div{rise(1 if k < 3 else 2)} style="position:absolute;left:{x}px;top:{y}px;width:848px;height:260px;box-sizing:border-box;border-radius:0 0 16px 16px;background:#FFFFFF;border-top:8px solid {col}"></div>')
    o.append(badge(x + 40, y + 28, n, col, 1 if k < 3 else 2, 60))
    o.append(p(f"position:absolute;left:{x + 122}px;top:{y + 32}px;font-size:36px;font-weight:900;color:{col}", t_, fade(1 if k < 3 else 2)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:{y + 108}px;width:780px;box-sizing:border-box;padding:8px 18px;border-radius:10px;background:{TERM_BG};font-family:{MONO};font-size:27px;color:#FFFFFF", c_, fade(1 if k < 3 else 2)))
    o.append(p(f"position:absolute;left:{x + 40}px;top:{y + 172}px;width:780px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", d_, fade(1 if k < 3 else 2)))
o.append(note_box(96, 790, 1728, "모두 " + m("~/shop-api", INK) + "에서 실행해요. 창을 네 개로 나눠 이 자리대로 두면 어느 프로그램의 출력인지 구분하기 쉬워요.", RC, 3, 31))
o.append(caption(890, "슬라이드의 터미널에도 같은 번호를 적었어요", 3, color=SUB, size=29))
W("four", o, "터미널 네 개의 자리를 정해 두고 창마다 한 가지 프로그램만 실행해요. 1번 쇼핑몰 서버와 2번 메일 서버는 계속 실행해 두고, 명령은 3번에서만 입력해요. 4번에서는 이번 파트에서 만든 작업자를 실행해요. VS Code에서는 터미널의 나누기 버튼으로 창을 나란히 놓을 수 있어요. fastapi dev는 파일을 저장하면 자동으로 다시 시작하지만 worker.py는 그렇지 않아요. receipt.py를 고쳤는데 결과가 그대로면 작업자를 Ctrl+C로 종료하고 다시 실행하세요. Windows에서는 Git Bash 창 네 개를 써도 돼요.")

o = [sec("work")] + head(P4, '작업자를 실행하면 큐에 있던 두 건을 차례로 처리해요')
wk = SC["work"]
t1 = T(96, 196, 844, [("cmd", "uv run worker.py")] + logs("work", "work", 0), 25, WORKT)
t2 = T(980, 196, 844, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"]))] + logs("work", "mail", 0), 25, MAILT, fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.under(1, 2, "1번 작업 끝", WK))
t3 = T(96, t1.top + t1.h + 24, 844, [("cmd", wk[2]["cmd"])] + [("out", l) for l in clean(wk[2]["out"]).split("\n")], 24, ASKT, fade(2))
o.append(t3.html())
k_ = t3.find("끝")
o.append(t3.box(2, k_, "끝", SRV))
o.append(tag(t3.xs(k_, "끝") + 40, t3.y(k_), "상태가 바뀌고 result가 생겼어요", lt(SRV), 2, 25))
o.append(note_box(980, t3.top + 10, 844, b("한 번에 하나씩 처리해요", WK) + "<br>작업자가 하나라서 두 건이면 6초쯤 걸려요. 고객은 이미 응답을 받아서 기다리지 않아요", WK, 3, 29))
o.append(note_box(980, t3.top + 180, 844, b("나중에 실행해도 돼요", DB) + "<br>작업자가 없는 동안 들어온 작업도 큐에 남아 있어요", DB, 3, 29))
o.append(note_box(980, t3.top + 310, 844, b("새 주문이 들어오면", CLI) + " 작업자가 바로 꺼내요. 주문 응답은 " + f"{tq:.2f}초예요", CLI, 4, 29))
W("work", o, "작업자를 실행하자 큐에 있던 두 건을 순서대로 처리했어요. 작업자 화면에는 끝난 작업이, 메일 서버 화면에는 보낸 메일이 나와요. job:1을 다시 조회하니 상태가 끝으로 바뀌었고 result 필드도 생겼어요. 작업자가 하나라서 메일도 한 통씩 나가고, 두 통에 6초쯤 걸려요. 주문이 늘어 작업이 쌓이면 작업자를 더 실행하면 되지만, 지금 코드로 두 개를 실행하면 문제가 생겨요. 7파트에서 확인해요. 작업자가 실행 중일 때 새 주문을 넣으면 바로 꺼내서 처리하고, 주문 응답 시간은 여전히 짧아요.")

zr = clean(SC["zero"][0]["out"]).split("\n")
o = [sec("zero")] + head(P4, '대기 시간을 0으로 적으면 5초 뒤에 오류가 나요')
W0 = F["w/zero"]
k_ = next(k for k, l in enumerate(W0) if "blmove" in l)
ed = part(W0, k_ + 1, k_ + 1, w=1728, fs=30, fname="worker.py")
o.append(ed.html())
o.append(ed.boxw(1, 0, "0", RED))
zl = zr[1:] if zr[0].startswith("작업을") else zr
tail_ = zr[-4:]
t1 = T(96, ed.top + ed.h + 26, 1728, [("cmd", "uv run worker.py"), ("out", zr[0]), ("dim", f"(중간 {len(zr) - 1 - len(tail_)}줄은 줄였어요)")] + [("file" if l.lstrip().startswith("File") else "err" if l.startswith("redis.") else "code", l) for l in tail_], 25, WORKT, fade(1))
o.append(t1.html())
o.append(t1.under(1, t1.find("redis.exceptions"), "TimeoutError", RED))
yy = t1.top + t1.h + 34
o.append(note_box(96, yy, 840, b("Redis에서 0은 제한 없이 기다리라는 뜻이에요", DB) + "<br>큐가 비어 있으면 작업이 들어올 때까지 응답하지 않아요", DB, 2, 29))
o.append(note_box(984, yy, 840, b("redis-py는 5초까지만 기다려요", RED) + "<br>응답이 없으면 TimeoutError를 내요. redis-py 8부터 5초가 기본값이에요", RED, 2, 29))
o.append(caption(yy + 170, "1초씩 기다리고, 작업이 없으면 다시 요청하세요", 3, color=SRV, size=34))
o.append(why("redis-py의 제한 시간 5초보다 먼저 응답을 받아서, 큐가 비어 있어도 종료되지 않아요.", 4))
W("zero", o, "인터넷 예제에는 대기 시간을 0으로 적은 코드가 많은데, redis-py 8에서는 큐가 5초만 비어 있어도 작업자가 종료돼요. Redis에서 0은 작업이 들어올 때까지 제한 없이 기다리라는 뜻이에요. 하지만 파이썬의 redis-py 8은 응답을 5초까지만 기다려요. 새벽처럼 주문이 없는 시간에는 5초 뒤에 TimeoutError가 나고 작업자가 끝나요. 주문이 계속 들어오는 낮에 테스트하면 찾기 어려운 문제예요. 그래서 1초만 기다리고, 작업이 없으면 None을 받아 return한 뒤 while에서 다시 호출하게 했어요. 5초보다 짧기만 하면 1초가 아니어도 돼요.")

o = [sec("failed")] + head(P4, '실패한 작업에는 이유를 저장해요')
fl = SC["failed"]
t0 = T(96, 196, 844, [("cmd", "uv run mail_server.py"), ("out", clean(SC["mail_on"][0]["out"])), ("dim", "^C")], 26, MAILT)
o.append(t0.html())
o.append(note_box(980, 206, 844, b("메일 서버를 종료하고 주문했어요", OR) + "<br>메일 회사에 장애가 난 상황이에요. 주문에는 평소처럼 201로 응답해요", OR, None, 29))
t1 = T(96, t0.top + t0.h + 24, 1728, [("cmd", "uv run worker.py"), ("out", "작업을 기다려요")] + logs("failed", "work", 0), 26, WORKT, fade(1))
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 24, 844, [("cmd", fl[1]["cmd"])] + [("out", l) for l in clean(fl[1]["out"]).split("\n")][-4:], 26, ASKT, fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find("실패"), "실패", RED))
o.append(note_box(980, t2.top + 6, 844, b("작업자는 종료되지 않아요", WK) + "<br>except에서 오류를 저장하고 다음 작업을 기다려요", WK, 3, 29))
o.append(note_box(980, t2.top + 146, 844, b("자동으로 재시도하지 않아요", RED) + "<br>실패한 작업은 사람이 확인해야 해요. 10강에서 배운 재시도를 추가할 수도 있어요", RED, 3, 29))
W("failed", o, "메일 회사에 연결하지 못하면 작업은 실패로 끝나고 이유가 result에 남아요. Connection refused는 그 주소에서 요청을 받는 프로그램이 없다는 뜻이에요. Mac에서는 앞의 숫자가 61로 나와요. BackgroundTasks였다면 서버 로그에 오류만 남아서 어떤 주문이 실패했는지 찾기 어려워요. 지금은 job:번호를 조회하면 돼요. 자동 재시도는 넣지 않았어요. 추가하려면 최대 몇 번까지, 얼마나 기다렸다가 다시 할지 정해야 해요. 10강의 재시도를 참고하세요. HGETALL의 결과는 아래쪽 네 줄만 남겼어요. 메일 서버를 다시 실행한 다음 진행해요.")
