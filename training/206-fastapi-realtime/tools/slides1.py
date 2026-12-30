# Slides of FastAPI 16강, cover to part 3. Run through gen.py, which defines the helpers.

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


def line_no(code, text):
    """0-based index of the line that is exactly text."""
    return code.index(text)


def srows(lines, times=None):
    """curl -N's lines as terminal rows: data in the stream's color."""
    return [("ok" if l.startswith("data:") else "out", l) for l in lines]


def drawn(x, y, w, h, url, title, state, rows, order=None, button=None, fs=26, empty=None, attrs=""):
    """A browser page DRAWN here (not a screenshot): title, the state line and a list. Slides that use it say it is drawn."""
    at = (rise(order) if order else "") + attrs
    li = "".join(f'<div style="height:{fs * 2.1:.0f}px;display:flex;flex-direction:row;align-items:center;justify-content:space-between;border-bottom:1px solid #DDDDDD">'
                 + p(f"font-size:{fs}px;color:{INK};white-space:nowrap", r if r.startswith("<") else e(r))
                 + (f'<div style="height:{fs * 1.55:.0f}px;padding:0 14px;border:2px solid #9AA3B2;border-radius:6px;background:#F2F2F2;display:flex;align-items:center">' + p(f"font-size:{fs - 3}px;color:{INK};white-space:nowrap", e(button)) + '</div>' if button else "") + '</div>' for r in rows)
    if not rows and empty:
        li = p(f"font-size:{fs}px;color:#8B949E", e(empty))
    BOXES.append((CUR[0], "drawn page " + title, x, y, w, h, 0))
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;overflow:hidden;background:#FFFFFF;border:2px solid #C9CDD4;display:flex;flex-direction:column">'
            f'<div style="height:48px;flex:none;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 16px">'
            + "".join(f'<div style="width:13px;height:13px;flex:none;border-radius:50%;background:#B4B9C2"></div>' for _ in range(3))
            + p(f"margin-left:10px;flex:1;height:32px;border-radius:16px;background:#FFFFFF;font-size:19px;line-height:32px;padding-left:16px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url)) + '</div>'
            f'<div style="padding:16px 24px;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:{fs + 8}px;font-weight:700;color:{INK}", e(title))
            + (p(f"font-size:{fs - 2}px;color:{SUB};white-space:nowrap", e(state)) if state else "") + li + '</div></div>')


DRAWN = "그린 화면이에요. 글자는 받은 파일을 실행해서 읽은 그대로예요"
SC_ = FACTS["screens"]


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 16강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.16;color:#F6F5F1">실시간으로<br>주고받기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">새 주문은 출고 화면에 바로 뜨고<br>고객은 상담원과 대화해요</p>']
for yy, t_, od in ((268, "1초마다 다시 요청하기", 2), (640, "서버가 보내기", 3)):
    cov.append(p(f"position:absolute;left:960px;top:{yy}px;font-size:28px;font-weight:700;color:#C9D2E3", t_, fade(od)))
cov.append(f'<div{STAGGER(2, 90)} style="position:absolute;left:960px;top:326px;width:820px;display:flex;flex-direction:row;flex-wrap:wrap;gap:16px">'
           + "".join(f'<div style="width:148px;height:64px;border-radius:12px;box-sizing:border-box;{"background:#2F9E5B" if k == 9 else "border:3px solid #56657A"};display:flex;align-items:center;justify-content:center">' + p(f"font-size:26px;font-weight:700;color:{'#FFFFFF' if k == 9 else '#9FB0C8'}", "1번 주문" if k == 9 else "없어요") + '</div>' for k in range(10)) + '</div>')
cov.append(p("position:absolute;left:960px;top:498px;font-size:26px;color:#9FB0C8", "열 번 요청해서 한 번 받았어요", fade(2)))
cov.append(f'<div{WIPE(3)} style="position:absolute;left:960px;top:732px;width:650px;height:6px;border-radius:3px;background:#5FD3D9"></div>')
cov.append(f'<div{fade(3)}{DELAY(700)} style="position:absolute;left:1632px;top:703px;width:148px;height:64px;border-radius:12px;background:#2F9E5B;display:flex;align-items:center;justify-content:center">' + p("font-size:26px;font-weight:700;color:#FFFFFF", "1번 주문") + '</div>')
cov.append(p("position:absolute;left:960px;top:786px;font-size:26px;color:#9FB0C8", "한 번 연결하고 한 번 받았어요", fade(3)))
W("cover", cov, "새 주문이 들어와도 출고 화면은 새로고침하기 전까지 그대로예요. 지금까지 만든 API는 화면이 요청해야만 응답하기 때문이에요. 1초마다 다시 요청하면 주문은 보이지만, 새 주문이 없을 때도 요청이 계속 쌓여요. 오늘은 연결을 유지하면서 새 주문이 생겼을 때만 서버가 보내게 해요. 뒤에서는 고객과 고객센터 상담원이 함께 쓰는 문의 대화방을 만들어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the packing screen does not change
# =====================================================================================================================
P1 = "1. 새로고침해야 보이는 주문"
o = [sec("still")] + head(P1, "1번 주문이 들어왔지만 출고 화면은 아직 “주문 없음”이에요")
for k, (cap, rows_, c, od) in enumerate((("화면을 열었을 때", [], SUB, None), ("하늘이 주문한 뒤", [], RED, 1), ("새로고침한 뒤", ["1번 주문 · 상품 1번 2개"], SRV, 2))):
    x_ = 96 + k * 588
    o.append(p(f"position:absolute;left:{x_}px;top:190px;font-size:30px;font-weight:700;color:{c}", cap, fade(od) if od else ""))
    o.append(drawn(x_, 236, 552, 210, "출고 태블릿", "들어온 주문", None, rows_, od, empty="주문 없음"))
st_ = SC["still"]
o.append(p(f"position:absolute;left:96px;top:456px;font-size:22px;color:{GRAY}", "위의 세 화면은 설명용 그림이고, 아래 터미널은 실제로 실행한 결과예요"))
t1 = T(96, 506, 1728, [("cmd", st_[0]["cmd"]), ("out", st_[0]["out"]), ("cmd", st_[1]["cmd"]), ("ok", st_[1]["out"]), ("cmd", st_[2]["cmd"]), ("out", st_[2]["out"])], 25, "요청을 보내는 터미널 · shop-api", soft=True, min_fs=25)
o.append(t1.html())
o.append(t1.box(1, t1.find('{"id"'), st_[1]["out"], OR))
o.append(t1.box(2, t1.find('[{"id"'), st_[2]["out"], SRV))
o.append(caption(t1.top + t1.h + 26, "화면에는 " + b("마지막으로 요청한 순간의 주문", RC) + "만 보여요. 그 뒤에 들어온 주문은 다시 요청해야 나와요", 3, size=33))
W("still", o, "고객 하늘이 주문해서 서버에는 1번 주문이 생겼지만 출고 화면은 그대로예요. 화면이 요청을 보내야 서버가 응답하는데, 화면은 처음 열릴 때 한 번만 요청했어요. 출고 담당자가 새로고침을 잊으면 그동안 들어온 주문을 놓쳐요. 위의 세 그림은 설명용이고, 아래 터미널이 실제로 보낸 요청이에요. BOSS와 TOKEN은 13강처럼 로그인해서 받은 관리자와 고객의 토큰이에요." + REALN)

pl = SC["poll"][0]
plog = [l for l in pl["server"] if "GET /orders" in l]
assert len(plog) == 10, plog
o = [sec("poll")] + head(P1, "1초마다 다시 요청하면 새 주문이 없어도 요청이 쌓여요")
t1 = T(96, 190, 1728, [("cmd", pl["cmd"])], 26, "요청을 보내는 터미널 · 1초 간격으로 열 번", min_fs=23)
o.append(t1.html())
t2 = S_(96, t1.top + t1.h + 24, 960, plog, 24, attrs=fade(1))
o.append(t2.html())
o.append(big(1130, t2.top + 4, 330, "10", "번", "보낸 요청", RED, 1))
o.append(big(1490, t2.top + 4, 334, "0", "건", "받은 새 주문", SUB, 1))
o.append(note_box(1130, t2.top + 210, 694, b("요청마다 서버가 하는 일") + "<br>토큰을 확인하고, 데이터베이스에 연결해서 주문을 모두 읽어요", OR, 2, 29))
o.append(note_box(1130, t2.top + 380, 694, "화면 하나를 10시간 열어 두면 " + b("36,000번", RED) + "이에요. 화면이 다섯 개면 18만 번이에요", RED, 3, 29))
o.append(caption(t2.top + t2.h + 60, "간격을 늘리면 요청은 줄지만, 새 주문도 그만큼 늦게 떠요", 4, size=30))
W("poll", o, "화면이 정해진 간격으로 다시 요청하는 방식을 폴링이라고 해요. 1초마다 열 번을 요청하는 동안 새 주문은 없었고, 서버 터미널에는 같은 줄이 열 번 남았어요. 서버는 매번 토큰을 확인하고 데이터베이스에 연결해서 주문을 모두 읽었어요. 36,000번은 1초에 한 번씩 10시간 동안 요청한다고 보고 계산한 값이에요. 30초쯤 늦어도 되는 화면이라면 가장 단순한 폴링으로 충분해요. 출고 화면처럼 바로 떠야 하면 간격을 줄여야 해서 새 주문이 없는 요청이 많아져요.")

o = [sec("flow")] + head(P1, "보통 요청, SSE, WebSocket의 차이")
LANE = [("보통 요청", SUB, "요청 한 번에 응답 한 번", [(0, "d"), (1, "u")], "상품 조회, 주문", None),
        ("SSE", SSE, "요청 한 번에 서버가 계속 보내요", [(0, "d"), (1, "u"), (2, "u"), (4, "u")], "출고 화면에 새 주문 보내기", 1),
        ("WebSocket", WS, "양쪽이 아무 때나 보내요", [(0, "d"), (1, "u"), (2, "d"), (3, "d"), (4, "u")], "고객과 상담원의 대화방", 2)]
for k, (nm, c, sb, ar, us, od) in enumerate(LANE):
    yy = 200 + k * 236
    at = fade(od) if od else ""
    o.append(f'<div{at} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:212px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c}"></div>')
    o.append(p(f"position:absolute;left:136px;top:{yy + 48}px;font-size:42px;font-weight:900;color:{c}", nm, at))
    o.append(p(f"position:absolute;left:136px;top:{yy + 112}px;width:430px;font-size:27px;line-height:1.4;color:{INK};word-break:keep-all", sb, at))
    end_ = 1 if k == 0 else 4.6
    for j, t_ in enumerate(("화면", "서버")):
        o.append(p(f"position:absolute;left:590px;top:{yy + 22 + j * 130}px;font-size:26px;font-weight:700;color:{SUB}", t_, at))
        o.append(f'<div{at} style="position:absolute;left:660px;top:{yy + 40 + j * 130}px;width:{70 + end_ * 118:.0f}px;height:5px;border-radius:3px;background:{LINE if k == 0 else c};opacity:{1 if k == 0 else .45}"></div>')
    for i_, d in ar:
        x_ = 700 + i_ * 118
        o.append(arrow(x_, yy + (52 if d == "d" else 160), x_, yy + (160 if d == "d" else 52), OR if d == "d" else c if k else TEAL, od, 6, 18))
    o.append(p(f"position:absolute;left:1370px;top:{yy + 60}px;font-size:24px;font-weight:700;color:{SUB}", "오늘 만드는 것" if k else "지금까지 쓴 곳", at))
    o.append(p(f"position:absolute;left:1370px;top:{yy + 98}px;width:430px;font-size:29px;line-height:1.4;font-weight:700;color:{INK};word-break:keep-all", us, at))
o.append(caption(926, "출고 화면은 받기만 하니 " + b("SSE", SSE) + ", 대화방은 양쪽이 보내니 " + b("WebSocket", WS) + "으로 만들어요", 3, size=35))
W("flow", o, "서버가 먼저 보내려면 연결을 끊지 않고 유지해야 해요. 맨 위는 지금까지 쓴 보통 요청이고, 응답이 오면 끝나요. 가운데의 SSE는 Server-Sent Events의 줄임말로, 서버가 보내는 이벤트라는 뜻이에요. 요청은 한 번만 보내고, 서버는 응답을 끝내지 않은 채 데이터를 조금씩 계속 보내요. 아래의 WebSocket은 연결한 뒤 양쪽이 아무 때나 보내요. 출고 화면은 새 주문을 받기만 하니 더 단순한 SSE로, 고객과 상담원의 대화방은 WebSocket으로 만들어요. ChatGPT 같은 화면에서 답변이 조금씩 나오는 것도 응답을 나눠 보내는 방식이에요. 이 장은 설명용 그림이에요.")

# =====================================================================================================================
# Part 2: the server keeps sending
# =====================================================================================================================
P2 = "2. SSE로 새 주문 보내기"
TK = F["tick.py"]
tk = FACTS["tick"]
o = [sec("tiny")] + head(P2, "yield를 실행할 때마다 값이 바로 전송돼요")
ed = PYED(96, 196, 960, TK, 1, len(TK), 25, fname="tick.py")
o.append(ed.html())
i1, i2 = ed.find("response_class"), ed.find("yield")
o.append(ed.boxw(1, i1, "response_class=EventSourceResponse", SSE))
o.append(ed.boxw(2, i2, 'yield {"number": number}', OR))
t1 = T(1100, 196, 724, [("cmd", SC["tick"][0]["cmd"])] + srows([l for _, l in tk]), 25, "요청을 보내는 터미널 · shop-api", fade(2))
o.append(t1.html())
for k, (s_, l) in enumerate(tk):
    if l.startswith("data:"):
        o.append(tag(t1.xs(k + 1, l) + 34, t1.y(k + 1), f"{s_:.1f}초", lt(OR), 3, 26))
o.append(note_box(1100, t1.top + t1.h + 24, 724, m("EventSourceResponse", SSE) + "<br>응답을 끝내지 않고 값을 나눠 보내는 클래스예요. FastAPI에 들어 있어요", SSE, 1, 28))
o.append(note_box(1100, t1.top + t1.h + 172, 724, m("yield", OR) + "<br>8강의 get_conn에서도 썼어요. 여기서는 값을 하나 보내고 다음 줄을 이어서 실행해요", OR, 2, 28))
o.append(note_box(1100, t1.top + t1.h + 320, 724, m("curl -N", CLI) + "<br>받은 내용을 모아 두지 않고 바로 출력해요", CLI, 3, 28))
o.append(why("return은 값을 한 번 반환하고 함수를 끝내서, 여러 번 보내려면 yield를 써야 해요.", 4))
W("tiny", o, "가장 작은 예제예요. 1을 보내고 1초 쉬고, 2를 보내고 1초 쉬어요. 오른쪽 숫자는 각 줄이 도착한 시각이에요. 세 줄이 3초 뒤에 한꺼번에 오지 않고 1초 간격으로 왔어요. response_class에는 이 주소가 어떤 응답을 보내는지 적어요. 쉬는 동안 다른 요청을 처리하도록 15강의 await asyncio.sleep을 썼어요. curl은 받은 글자를 모았다가 출력할 때가 있어서 -N을 붙여요. 이 파일은 쇼핑몰 앱과 상관없는 연습용이에요. uv run fastapi dev tick.py로 실행하고, 확인한 뒤 서버를 종료하고 지워요.")

w_ = SC["tick"][1]
wr = kinds(clean(w_["out"]))
o = [sec("wire")] + head(P2, "SSE는 data: 줄과 빈 줄로 이루어진 글자예요")
t1 = T(96, 196, 900, [("cmd", w_["cmd"])] + wr, 27, "요청을 보내는 터미널 · shop-api")
o.append(t1.html())
i_ = t1.find("content-type")
o.append(t1.box(1, i_, "text/event-stream", SSE))
i_ = t1.find("data:")
o.append(t1.mark(2, i_, "data:", SSE))
o.append(note_box(1050, 206, 774, m("content-type: text/event-stream", SSE) + "<br>이벤트를 여러 번 나눠 보내는 응답이라는 표시예요", SSE, 1, 28))
RW = [[m("data:", SSE), "보낼 값이에요. JSON으로 바꿔서 적어요"], ["빈 줄", "이벤트 하나가 끝났다는 표시예요"],
      [m("id:", PUR), "이벤트 번호예요. 이어서 받을 때 써요"], [m(": ping", GRAY), "15초 동안 보낼 값이 없으면 FastAPI가 보내요"]]
o.append(table(1050, 400, 774, [("줄", 190), ("뜻", 584)], RW, 27, 96, attrs=STAGGER(2, 120)))
o.append(caption(930, "보통 HTTP 응답을 끝내지 않고 이어서 보내니, 따로 설치할 프로그램이 없어요", 3, size=33))
W("wire", o, "SSE 응답은 글자예요. data: 뒤에 값을 적고 빈 줄로 이벤트 하나를 끝내요. 헤더의 content-type이 application/json 대신 text/event-stream이에요. transfer-encoding: chunked는 전체 길이를 미리 알 수 없어서 조각으로 나눠 보낸다는 뜻이에요. id는 다음 장에서 추가해요. 콜론으로 시작하는 줄은 받는 쪽이 무시해요. FastAPI는 15초 동안 보낼 값이 없으면 이 줄을 보내서, 중간의 네트워크 장비가 연결을 끊지 않게 해요. 15초는 FastAPI 0.168.3의 fastapi/sse.py에서 확인했어요. SSE의 형식은 WHATWG HTML 표준의 Server-sent events에 정해져 있어요.")

KF = F["k/forever"]
a_ = line_no(KF, "@router.get(") + 1
o = [sec("kitchen_code")] + head(P2, "1초마다 찾아서 새 주문만 보내는 packing.py")
ed = PYED(96, 190, 1728, KF, a_, len(KF), 25)
o.append(ed.html())
i1, i2, i3, i4 = ed.find("dependencies"), ed.find("while True"), ed.find("to_thread"), ed.find("yield")
o.append(ed.boxw(1, i1, "Depends(get_admin)", PUR))
o.append(ed.boxw(2, i2, "while True:", OR))
o.append(tag(ed.end(i2) + 40, ed.cy(i2), "화면이 열려 있는 동안 반복해요", lt(OR), 2, 26))
o.append(ed.boxw(3, i4, "ServerSentEvent(data=order, id=str(last_id))", SSE))
yy = ed.top + ed.h + 28
NT = [(m("Depends(get_admin)", PUR), "출고 화면은 관리자만 볼 수 있어서, 13강에서 만든 의존성으로 확인해요", PUR, 1),
      (m("last_id", OR), "마지막으로 보낸 주문 번호예요. 이보다 큰 번호만 찾으니 같은 주문을 두 번 보내지 않아요", OR, 2),
      (m("ServerSentEvent", SSE), f"값과 함께 " + m("id:", SSE) + " 줄도 보낼 때 써요. 값만 보낼 때는 그냥 yield하면 돼요", SSE, 3)]
o.append(f'<div style="position:absolute;left:96px;top:{yy}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise(od)} style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:360px;flex:none;font-size:29px", t) + p(f"flex:1;font-size:28px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for t, d, c, od in NT) + '</div>')
o.append(why("서버도 데이터베이스를 1초마다 조회해요. 화면에는 새 주문이 있을 때만 보내요.", 4))
W("kitchen_code", o, "출고 화면에 새 주문을 보내는 packing.py예요. 마지막으로 보낸 번호보다 큰 주문을 1초마다 찾아서 하나씩 보내고, 없으면 아무것도 보내지 않아요. 괄호 안의 last_event_id는 이어서 받을 때 쓰는 값이라 3파트에서 설명해요. 지금은 0이라고 보면 돼요. asyncio.to_thread는 두 장 뒤에 나와요. 데이터베이스를 1초마다 조회하는 것은 폴링과 같지만, 토큰은 처음 한 번만 확인하고 새 번호만 찾아요. 화면으로 가는 데이터도 새 주문이 있을 때만 생겨요. 주문이 저장되는 순간 알려 주는 방법도 있는데, 그때 쓰는 Redis는 17강에서 배워요. while True는 4파트에서 바꿔요.")

kf = FACTS["packing"]
kl = kf["lines"]
o = [sec("kitchen_run")] + head(P2, "주문을 넣으면 연결해 둔 터미널에 바로 나와요")
r_ = SC["packing"][0]
t1 = T(96, 196, 1728, [("cmd", r_["cmd"])] + srows([l for _, l in kl if l]), 30, "관리자 터미널 · 연결을 유지하는 중")
o.append(t1.html())
ko = SC["packing_order"][0]
t2 = T(96, t1.top + t1.h + 28, 1728, [("cmd", ko["cmd"]), ("ok", ko["out"])], 25, "고객 터미널", fade(1), min_fs=25)
o.append(t2.html())
i_ = t1.find("data:")
dt_ = next(s for s, l in kl if l.startswith("data:")) - kf["sent"]
o.append(t1.box(2, i_, kl[[l for _, l in kl].index(next(l for _, l in kl if l.startswith("data:")))][1], SSE))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), f"주문하고 {dt_:.1f}초 뒤", lt(OR), 2, 27))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 830, b("길어도 1초쯤 걸려요") + "<br>1초마다 찾기 때문에 주문이 들어온 시점에 따라 0초에서 1초 사이로 달라져요", OR, 2, 29))
o.append(note_box(990, yy, 834, m(r"\uc811\uc218", MAG) + "는 " + b("접수") + "예요<br>JSON에서는 한글을 이렇게 적기도 해요. 화면에서 JSON으로 읽으면 다시 한글이 돼요", MAG, 3, 29))
o.append(caption(yy + 200, "연결을 끊을 때는 " + m("Ctrl+C", CLI) + "를 눌러요. 누르지 않으면 계속 기다려요", 4, SUB, 30))
W("kitchen_run", o, f"한 터미널은 연결해 둔 채로 두고 다른 터미널에서 주문을 넣었어요. 이번에는 주문하고 {dt_:.1f}초 뒤에 새 주문이 나왔어요. 1초마다 찾으니 찾기 직전에 주문하면 바로, 찾은 직후에 주문하면 1초쯤 뒤에 나와요. 터미널에는 접수가 역슬래시와 u로 시작하는 글자로 보여요. JSON에서 한글을 적는 방법 가운데 하나라서, 화면에서 JSON.parse로 읽으면 한글로 돌아와요. 아래의 id: 줄은 주문 번호예요.")

DBP = F["s206/db.py"]
o = [sec("connect")] + head(P2, "데이터베이스에는 새 주문을 찾을 때만 연결해요")
a1, z1 = rng(DBP, "def connect", "        yield conn")
e1 = PYED(96, 190, 940, DBP, a1, z1, 25, fname="db.py")
a2, z2 = fn_range(KF, "def find_new_orders")
e2 = PYED(96, e1.top + e1.h + 22, 1728, KF, a2, z2, 25)
o.append(e1.html()); o.append(e2.html())
o.append(e1.boxw(1, 0, "def connect():", CONN))
o.append(e2.boxw(2, e2.find("with connect()"), "with connect() as conn:", CONN))
o.append(tag(e2.end(e2.find("with connect()")) + 40, e2.cy(e2.find("with connect()")), "찾고 나면 연결을 닫아요", lt(CONN), 2, 26))
o.append(note_box(1080, 200, 744, m("connect", CONN) + "를 " + m("get_conn", CONN) + "에서 분리했어요<br>잠깐만 연결하는 곳에서도 호출하려고요", CONN, 1, 28))
yy = e2.top + e2.h + 26
e3 = PYED(96, yy, 1728, None, 1, 1, 25, lines=[l.strip() for l in KF if "to_thread" in l], attrs=fade(3))
e3.start = next(k for k, l in enumerate(KF) if "to_thread" in l) + 1
o.append(e3.html())
o.append(e3.boxw(3, 0, "asyncio.to_thread(find_new_orders, last_id)", OR))
o.append(note_box(1080, 350, 744, "psycopg는 " + b("await를 지원하지 않아요", RED) + ". " + m("async def", OR) + " 안에서 바로 호출하면 다른 요청까지 멈추니, 15강의 스레드에서 실행하고 " + m("await", OR) + "로 기다려요", OR, 3, 28))
o.append(why("화면은 몇 시간씩 열려 있지만, 데이터베이스를 쓰는 시간은 1초에 몇 밀리초예요.", 4))
W("connect", o, "출고 화면은 오래 열려 있으니 데이터베이스 연결은 주문을 찾을 때만 열고 바로 닫아요. 그래서 연결을 여는 줄을 db.py의 connect 함수로 분리했어요. get_conn은 connect를 호출하게 바뀌었을 뿐 하는 일은 같아요. to_thread는 보통 함수를 스레드에서 실행하고, 끝날 때까지 이벤트 루프가 다른 요청을 처리하게 해요. psycopg는 15강에서 async def 안에 바로 쓰면 안 된다고 한 라이브러리예요. 함수 전체를 def로 바꾸면 어떻게 되는지는 4파트에서 재 봐요. to_thread에는 함수 이름과 인자를 쉼표로 나눠 적어요. find_new_orders(last_id)처럼 괄호를 붙이면 스레드로 넘기기 전에 실행돼요.")

# =====================================================================================================================
# Part 3: the page
# =====================================================================================================================
P3 = "3. 출고 화면 연결하기"
nt = SC["no_token"][0]
i_ = next(k for k, l in enumerate(KH) if 'await fetch("/packing/orders"' in l)
FW = [l[8:] for l in KH[i_:i_ + 3]]
o = [sec("eventsource")] + head(P3, "EventSource로는 토큰을 보낼 수 없어요")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:30px;font-weight:700;color:{RED}", "인터넷 예제에 많이 나오는 방법"))
e1 = PYED(96, 240, 740, None, 1, 1, 26, lines=['const source = new EventSource("/packing/orders");'], fname="packing.html", lang="JS")
o.append(e1.html())
t1 = T(96, e1.top + e1.h + 24, 740, [("cmd", nt["cmd"])] + no_headers(kinds(clean(nt["out"]))), 27, "요청을 보내는 터미널 · 토큰 없이", fade(1))
o.append(t1.html())
o.append(t1.box(1, 1, "401", RED))
o.append(p(f"position:absolute;left:848px;top:190px;font-size:30px;font-weight:700;color:{SRV}", "나눠 드린 packing.html", fade(2)))
e2 = PYED(848, 240, 976, None, i_ + 1, i_ + 3, 20, lines=FW, fname="packing.html", lang="JS", attrs=fade(2), min_fs=16)
o.append(e2.html())
o.append(e2.under(2, 1, "Authorization", PUR))
yy = max(t1.top + t1.h, e2.top + e2.h) + 40
o.append(note_box(848, e2.top + e2.h + 40, 976, m("fetch", CLI) + "는 헤더를 직접 적을 수 있고, 조금씩 오는 응답도 읽을 수 있어요", CLI, 2, 28))
o.append(table(96, yy, 1728, [("", 380), ("EventSource", 640), ("fetch", 708)],
               [["토큰 헤더", "적을 곳이 없어요", "headers에 적어요"], ["끊겼을 때", "브라우저가 다시 연결해요", "while로 다시 연결하는 코드를 써요"], ["알맞은 곳", "로그인이 필요 없는 알림, 쿠키로 로그인하는 사이트", "토큰으로 로그인하는 우리 문구"]], 27, 78, attrs=STAGGER(3, 110), colors={(0, 1): RED, (0, 2): SRV}))
W("eventsource", o, "SSE를 검색하면 브라우저에 들어 있는 EventSource가 먼저 나와요. 한 줄이면 연결되지만 헤더를 적을 곳이 없어서 토큰을 보낼 수 없고, 우리 서버는 401로 응답해요. 토큰을 주소 뒤에 물음표로 붙이는 예제도 있는데, 주소는 서버 로그와 방문 기록에 남으니 권하지 않아요. fetch는 헤더를 적을 수 있고 조금씩 오는 응답도 읽어요. 대신 끊겼을 때 다시 연결하는 코드를 직접 써야 해서 packing.html에 넣어 뒀어요. 쿠키로 로그인하는 사이트라면 브라우저가 쿠키를 함께 보내니 EventSource가 편해요.")

a_ = next(k for k, l in enumerate(KH) if "async function read(res)" in l)
z_ = next(k for k in range(a_, len(KH)) if KH[k] == "  }")
RD = [l[2:] for l in KH[a_:z_ + 1]]
o = [sec("reader")] + head(P3, "받은 글자를 빈 줄에서 나눠 주문 꺼내기")
ed = PYED(96, 190, 1080, None, a_ + 1, z_ + 1, 25, lines=RD, fname="packing.html", lang="JS")
o.append(ed.html())
o.append(ed.lsp(1, ed.find("getReader"), 1, CLI))
o.append(ed.lsp(2, ed.find("await reader.read"), 2, OR))
o.append(ed.lsp(3, ed.find("split("), 2, SSE))
o.append(ed.lsp(4, ed.find('startsWith("id: ")'), 2, SRV))
o.append(lspot_off(5))
for k, (t_, d, c) in enumerate(((m("getReader()", CLI), "응답이 끝나기 전에도 받은 만큼 읽어요", CLI), (m("reader.read()", OR), "다음 조각이 올 때까지 기다려요. 응답이 끝나면 done이 true예요", OR),
                                (m('split("\\n\\n")', SSE), "빈 줄에서 나눠 이벤트를 하나씩 꺼내요. 덜 온 마지막 조각은 rest에 남겨요", SSE), (m("id:, data:", SRV), "번호는 lastId에 저장하고, 값은 JSON으로 읽어 화면에 추가해요", SRV))):
    o.append(note_box(1220, 200 + k * 168, 604, t_ + "<br>" + d, c, k + 1, 27))
o.append(caption(ed.top + ed.h + 34, "직접 작성하지 않아도 돼요. 나눠 드린 파일을 쓰고, 읽는 순서만 확인해요", 5, size=32))
W("reader", o, "packing.html에서 응답을 읽는 부분이에요. 파일을 나눠 드리니 직접 입력하지 않아도 돼요. React 13강에서는 응답이 모두 온 뒤 res.json()으로 한 번에 읽었어요. 이번 응답은 바로 끝나지 않아서 온 만큼씩 읽어야 해요. getReader로 읽는 객체를 만들고, read를 호출할 때마다 그동안 온 글자를 받아요. TextDecoderStream은 바이트를 글자로 바꿔요. 이벤트 하나가 중간에서 잘려 올 수도 있어요. 그래서 빈 줄에서 나눈 뒤 마지막 조각은 rest에 남겨 두고, 다음에 온 글자와 합쳐서 읽어요.")

o = [sec("screen")] + head(P3, "새 주문이 추가되고, 완료를 누르면 사라져요")
for k, (cap, rows_, od) in enumerate((("로그인한 직후", [], None), ("고객이 두 번 주문한 뒤", SC_["two"], 1), ("위쪽 주문의 완료를 누른 뒤", SC_["done"], 2))):
    x_ = 96 + k * 588
    o.append(badge(x_, 206, k + 1, SSE, od))
    o.append(p(f"position:absolute;left:{x_ + 66}px;top:210px;font-size:29px;font-weight:700;color:{INK}", cap, fade(od) if od else ""))
    o.append(drawn(x_, 280, 552, 340, "localhost:8000/packing", "출고 화면", SC_["state"], rows_, od, "완료", 27))
o.append(p(f"position:absolute;left:96px;top:634px;font-size:23px;color:{GRAY}", DRAWN))
e1 = PYED(96, 690, 900, KF, next(k for k, l in enumerate(KF) if l == '@router.get("")') + 1, next(k for k, l in enumerate(KF) if "FileResponse(" in l) + 1, 27, attrs=fade(3))
o.append(e1.html())
o.append(note_box(1050, 706, 774, m("FileResponse", OR) + "<br>파일을 그대로 보내요. 화면과 API의 출처가 같아서 9강의 CORS 설정이 필요 없어요", OR, 3, 29))
o.append(caption(916, "새로고침하지 않아도 주문 목록이 바뀌어요", 4, size=36))
W("screen", o, "브라우저에서 localhost:8000/packing을 열고 boss로 로그인한 화면이에요. 고객이 주문하면 새로고침하지 않아도 줄이 하나씩 늘고, 완료를 누르면 그 줄이 사라져요. 강의를 만든 컴퓨터에는 브라우저가 없어서 packing.html을 jsdom으로 서버에 연결해 실행하고, 화면의 글자를 읽어서 그렸어요. 글씨체와 간격은 실제 화면과 조금 달라요. 화면 파일은 FileResponse로 보내요. React로 만든 쇼핑몰 화면이 있다면 읽는 코드를 그쪽으로 옮겨도 돼요. 그때는 출처가 달라지니 CORS 설정이 필요해요.")

MD = F["s206/models.py"]
OP = F["o/patch"]
i_ = next(k for k, l in enumerate(MD) if l.startswith("class OrderPatch"))
o = [sec("patch")] + head(P3, "완료 버튼은 PATCH로 주문 상태만 바꿔요")
e1 = PYED(96, 190, 860, MD, i_ + 1, i_ + 2, 28, fname="models.py")
o.append(e1.html())
o.append(e1.boxw(1, 1, 'Literal["접수", "완료"]', OR))
a_, z_ = fn_range(OP, "def change_status")
e2 = PYED(96, e1.top + e1.h + 20, 1140, OP, a_, z_, 20, fname="orders.py", lh=1.65)
o.append(e2.html())
o.append(e2.under(2, e2.find("@router.patch"), "Depends(get_admin)", PUR))
o.append(note_box(1000, 200, 824, m("Literal", OR) + "<br>적어 둔 문자열만 받아요. 다른 값에는 FastAPI가 422로 응답해요", OR, 1, 28))
o.append(note_box(1280, e2.top + 10, 544, m("PATCH", PUR) + "<br>일부만 바꿀 때 쓰는 메서드예요. 여기서는 상태만 바꿔요", PUR, 2, 28))
pr = SC["patch"]
def short(r):
    who = "관리자" if "$BOSS" in r["cmd"] else "고객"
    return who, re.search(r"-d '(.*)'", r["cmd"]).group(1)
msg = json.loads(clean(pr[1]["out"]))["detail"][0]["msg"]
RW = [[*short(pr[0]), m("200", SRV), clean(pr[0]["out"])], [*short(pr[1]), m("422", RED), msg], [*short(pr[2]), m("403", RED), json.loads(clean(pr[2]["out"]))["detail"]]]
o.append(table(96, e2.top + e2.h + 18, 1728, [("보낸 사람", 180), ("보낸 값", 440), ("상태 코드", 130), ("응답", 978)], [[c if c.startswith("<") else e(c) for c in r] for r in RW], 26, 66, attrs=STAGGER(3, 120), mono_cols=(1, 3)))
W("patch", o, "완료 버튼을 누르면 화면이 PATCH /orders/번호를 보내요. PATCH는 2강에서 본 메서드예요. PUT은 전체를 바꾸고 PATCH는 일부만 바꿔요. Literal에는 받을 수 있는 값을 적어요. str로 두면 ‘다 됨’처럼 아무 문자열이나 저장돼서 출고 화면이 그 주문을 찾지 못해요. 고객이 보내면 get_admin이 403으로 막아요. 출고 화면에는 접수 상태인 주문만 보내니, 완료로 바꾼 주문은 화면을 다시 열어도 나오지 않아요. 표의 422는 응답에서 msg만, 403은 detail만 옮겼어요.")

ra, rl = SC["resume_all"][0], SC["resume_last"][0]
ids = [json.loads(clean(r["out"]))["id"] for r in SC["resume_orders"]]
o = [sec("resume")] + head(P3, "마지막 번호를 보내면 끊긴 뒤의 주문부터 받아요")
def srv_rows(r):
    return [("cmd", r["cmd"])] + srows([l for l in clean(r["out"]).split("\n") if l])
t1 = T(96, 184, 1728, srv_rows(ra), 20, "번호 없이 연결하면 접수된 주문을 모두 받아요")
t2 = T(96, t1.top + t1.h + 18, 1728, srv_rows(rl), 20, f"{ids[0]}번까지 받았다고 보내면", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t2.box(1, t2.find("Last-Event-ID"), f"Last-Event-ID: {ids[0]}", PUR))
o.append(tag(t1.xs(1, t1.lines[1][1]) + 60, t1.y(3), f"{len(ids)}건", lt(OR), None, 28))
o.append(tag(t2.xs(t2.find("data:"), t2.lines[t2.find("data:")][1]) + 60, t2.y(t2.find("data:") + 1), f"{len(ids) - 1}건, {ids[0]}번 제외", lt(SRV), 1, 28))
yy = t2.top + t2.h + 20
e1 = PYED(96, yy, 1000, KF, next(k for k, l in enumerate(KF) if "last_event_id: int" in l) + 1, next(k for k, l in enumerate(KF) if "last_id = last_event_id" in l) + 1, 25, attrs=fade(2))
o.append(e1.html())
o.append(note_box(1140, yy + 4, 684, m("Header(default=0)", PUR) + "는 요청 헤더에서 값을 꺼내요. " + m("last_event_id", PUR) + "로 적으면 " + m("Last-Event-ID", PUR) + " 헤더를 읽어요", PUR, 2, 27))
o.append(why("packing.html은 마지막으로 받은 id를 저장해 두고, 다시 연결할 때 헤더로 보내요.", 3))
W("resume", o, f"연결이 끊긴 사이에 들어온 주문도 받아야 해요. 마지막으로 받은 번호를 Last-Event-ID 헤더로 보내면 서버가 그다음 번호부터 보내요. 위는 번호 없이 연결해서 세 건을 모두 받았고, 아래는 {ids[0]}번까지 받았다고 보내서 두 건만 받았어요. Last-Event-ID는 SSE 표준에 있는 이름이에요. EventSource는 이 헤더를 자동으로 보내고, 우리 화면은 fetch를 쓰니 직접 적었어요. 파이썬 이름에는 하이픈을 쓸 수 없어서 밑줄로 적으면 FastAPI가 바꿔서 찾아요. 헤더가 없으면 0이에요. 터미널에서 이벤트 사이의 빈 줄은 생략했어요. 이 방법에는 한계가 있어요. 주문이 한꺼번에 몰리면 앞 번호가 뒤 번호보다 늦게 저장될 때가 있는데, 뒤 번호를 먼저 보냈다면 앞 번호를 건너뛰어요. 스무 명이 쉬지 않고 주문하게 해 보니 1,200건 가운데 많게는 6건이 빠졌고, 빠진 수는 실행할 때마다 달랐어요. 화면을 새로고침하면 다시 보여요. 한 건도 빠지면 안 되는 서비스라면 접수된 주문 전체를 주기적으로 다시 받아요.")
