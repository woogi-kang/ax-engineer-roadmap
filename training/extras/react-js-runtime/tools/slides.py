# Slides of the extra deck, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3 = "1. 왜 필요한가", "2. 콜 스택", "3. 이벤트 루프와 태스크 큐"


def nums(name):
    """The numbers a run printed, in order (plain ints)."""
    return [int(x) for x in re.findall(r"\x1b\[33m(\d+)\x1b\[39m", NODE["runs"][name]["out"])]


# ---------- Chrome DevTools Console (light) ----------
def devtools_console(x, y, w, rows, fs=22, h=None, attrs="", tid=None):
    """rows: (kind 'error'|'info', [lines], source). Lines after the first are indented stack lines."""
    out = []
    for kind, lines, src in rows:
        bg, col, bd = {"error": ("#FCEBEB", "#C5221F", "#F5C6C6"), "info": ("#FFFFFF", "#1F1F1F", "#E8EAED")}[kind]
        icon = ('<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:15px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none;margin-top:4px">✕</span>'
                if kind == "error" else '<span style="display:inline-block;width:34px;flex:none"></span>')
        body = "".join(p(f"{'padding-left:32px;' if k else ''}font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{col};white-space:pre", e(t)) for k, t in enumerate(lines))
        out.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;padding:10px 18px;background:{bg};border-bottom:1px solid {bd}">{icon}'
                   f'<div style="flex:1;min-width:0">{body}</div>'
                   + (p(f"flex:none;margin-left:16px;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368;text-decoration:underline", e(src)) if src else "") + '</div>')
    hh = h or int(49 + sum(20 + len(r[1]) * fs * 1.45 + 1 for r in rows) + 8)
    idt = f' id="{tid}"' if tid else ""
    tabs = "".join(p(f"font-family:{SANS};font-size:19px;line-height:46px;white-space:nowrap;color:{'#1A73E8' if t == 'Console' else '#5F6368'};border-bottom:3px solid {'#1A73E8' if t == 'Console' else 'transparent'}", t)
                   for t in ("Elements", "Console", "Sources", "Network"))
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:24px;padding:0 22px">{tabs}</div>'
            + "".join(out) + '</div>'), hh


def letter(x, y, t, color, attrs="", size=64, fill="#FFFFFF"):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{size + 24}px;height:{size + 24}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;align-items:center;justify-content:center">'
            + p(f"font-family:{MONO};font-size:{size * 0.75:.0f}px;font-weight:700;color:{color}", t) + '</div>')


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 번외</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:80px;font-weight:900;line-height:1.18;color:#F6F5F1">JavaScript 런타임과<br>비동기의 원리</h1>',
       '<p style="font-size:36px;line-height:1.45;color:#BFC6D4">콜 스택, 이벤트 루프, 두 줄의 대기열로<br>실행 순서를 설명해요</p>']
# a small runtime picture on the right
CV = {"stk": "#7FA8F5", "mq": "#B7A1F0", "tq": "#E7A64C", "loop": "#5CC8D0"}
cov.append(f'<div{fade(2)} style="position:absolute;left:1180px;top:200px;width:250px;height:560px;box-sizing:border-box;border-radius:18px;border:3px solid {CV["stk"]};background:rgba(127,168,245,0.08)"></div>')
cov.append(p(f"position:absolute;left:1180px;top:780px;width:250px;text-align:center;font-size:26px;font-weight:700;color:{CV['stk']}", "콜 스택", fade(2)))
for k, t in enumerate(["main.js", "order", "makeCoffee"]):
    cov.append(chipbox(1205, 680 - k * 74, 200, 58, t, CV["stk"], "#252C3A", 22, fade(2) + DELAY(k * 90)))
cov.append(f'<div{fade(3)} style="position:absolute;left:1520px;top:330px;width:320px;height:150px;box-sizing:border-box;border-radius:18px;border:3px solid {CV["mq"]};background:rgba(183,161,240,0.08)"></div>')
cov.append(p(f"position:absolute;left:1520px;top:290px;font-size:24px;font-weight:700;color:{CV['mq']};white-space:nowrap", "마이크로태스크 큐", fade(3)))
cov.append(chipbox(1545, 375, 130, 58, "then", CV["mq"], "#252C3A", 22, fade(3)))
cov.append(f'<div{fade(3)} style="position:absolute;left:1520px;top:570px;width:320px;height:150px;box-sizing:border-box;border-radius:18px;border:3px solid {CV["tq"]};background:rgba(231,166,76,0.08)"></div>')
cov.append(p(f"position:absolute;left:1520px;top:530px;font-size:24px;font-weight:700;color:{CV['tq']};white-space:nowrap", "태스크 큐", fade(3)))
cov.append(chipbox(1545, 615, 130, 58, "click", CV["tq"], "#252C3A", 22, fade(3)))
cov.append(chipbox(1690, 615, 130, 58, "timer", CV["tq"], "#252C3A", 22, fade(3)))
cov.append(loop_icon(1475, 486, 34, CV["loop"], fade(4), 7))
W("cover", cov, "이 번외는 자바스크립트 코드가 어떤 순서로 실행되는지를 원리부터 설명해요. 자바스크립트 12강에서 setTimeout은 0초를 적어도 아래 줄보다 늦게 실행된다는 것, async와 await로 순서를 맞추는 법을 배웠어요. React 14강에서는 try 안에서 async 함수를 await 없이 부르면 catch가 불리지 않는 일을 만났어요. 그때는 규칙으로 외웠는데, 오늘은 그 규칙이 왜 생겼는지 봐요. 오른쪽 그림의 콜 스택, 두 줄의 대기열, 이벤트 루프가 오늘의 주인공이에요. 예제 코드는 원리를 보여 줄 만큼만 짧게 쓰고, 그림과 시간표로 따라가요. 이 내용은 React만의 것이 아니라 브라우저와 Node.js 모두에 해당해요. React 앱도 이 위에서 돌아가요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "0ms라고 적었는데 B가 맨 끝에 찍혀요")
ed = jsed("puzzle", 96, 196, 1000, 28)
o.append(ed.html())
tm = Term(1160, 196, 664, out_lines("puzzle"), 30, attrs=rise(1))
o.append(tm.html())
yy = 196 + ed.h + 80
o.append(p(f"position:absolute;left:96px;top:{yy + 34}px;width:200px;font-size:32px;font-weight:700;color:{GRAY}", "위에서부터", fade(2)))
for k, t in enumerate("ABCD"):
    o.append(letter(300 + k * 140, yy, t, GRAY, fade(2), 88))
o.append(p(f"position:absolute;left:96px;top:{yy + 204}px;width:200px;font-size:32px;font-weight:700;color:{INK}", "실제", fade(3)))
for k, t in enumerate("ADCB"):
    o.append(letter(300 + k * 140, yy + 170, t, RED if t in "CB" else INK, fade(3), 88))
o.append(ring(4, 300 + 2 * 140, yy + 170, 2 * 140 - 28, 112, RED, 6))
o.append(rule(1000, yy + 60, 824, "B는 0ms인데 왜 D보다 늦을까요?<br>C는 왜 B를 앞지를까요?", RED, rise(5), 36))
o.append(why("Promise.resolve()는 이미 성공한 Promise라서 then이 언제 불리는지만 따로 볼 수 있어요", 5))
W("why", o, "네 줄을 위에서부터 실행하면 A, B, C, D가 찍힐 것 같지만 실제로는 A, D, C, B가 찍혀요. 자바스크립트 12강에서 setTimeout은 0을 적어도 아래 줄이 다 끝난 뒤에 실행된다고 배웠어요. 그래서 B가 D보다 늦은 것까지는 규칙으로 맞힐 수 있어요. 그런데 C는 then으로 맡긴 함수인데 B보다 먼저 찍혀요. 둘 다 나중에 실행되는 함수인데 왜 순서가 이렇게 정해질까요? Promise.resolve()는 이미 성공한 Promise를 바로 만드는 함수예요. 자바스크립트 12강의 new Promise와 같은 상자인데, resolve를 부르는 코드를 따로 적지 않아도 돼서 then이 언제 불리는지만 볼 수 있어요. 이 순서는 4파트에서 한 칸씩 따라가며 풀어요." + RUN)

# why2: a button that answers late
blk = BRW["block"]
clicks = [int(re.search(r"누른 때 (\d+)", r["text"]).group(1)) for r in blk if r["text"].startswith("누른")]
done_at = [int(re.search(r"처리한 때 (\d+)", r["text"]).group(1)) for r in blk if r["text"].startswith("누른")]
calc_end = int(re.search(r"(\d+)", next(r["text"] for r in blk if r["text"].startswith("계산"))).group(1))
calc_start = calc_end - 2000
o = [sec("why2")] + head(P1, "버튼을 세 번 눌렀는데 2초 동안 대답이 없어요")
b0 = Browser(96, 196, 520, "block-0", url="127.0.0.1:3000", h_css=170)
o.append(b0.html())
o.append(sat_label(96, 196 + b0.h + 12, "누르는 동안", GRAY, size=24))
b1 = Browser(660, 196, 520, "block-1", url="127.0.0.1:3000", h_css=170, attrs=fade(4))
o.append(b1.html())
o.append(sat_label(660, 196 + b1.h + 12, f"{done_at[-1] / 1000:.1f}초에 한꺼번에", PAINT, fade(4), 24))
o.append(cursor(2, *b0.pt(68, 136)))
cl, chh = devtools_console(1240, 196, 584, [("info", [r["text"]], "main.js") for r in blk], fs=20, attrs=fade(4))
o.append(cl)
# time bar
X0, X1, T1 = 236, 1790, 3200
sx = lambda t: X0 + (X1 - X0) * t / T1
ty = 640
o.append(f'<div style="position:absolute;left:{X0}px;top:{ty + 170}px;width:{X1 - X0}px;height:0;border-top:3px solid {GRAY}"></div>')
for t in range(0, T1 + 1, 500):
    o.append(f'<div style="position:absolute;left:{sx(t):.0f}px;top:{ty + 164}px;width:0;height:12px;border-left:3px solid {GRAY}"></div>')
    o.append(p(f"position:absolute;left:{sx(t) - 60:.0f}px;top:{ty + 182}px;width:120px;text-align:center;font-family:{MONO};font-size:20px;color:{GRAY}", f"{t}ms"))
o.append(p(f"position:absolute;left:96px;top:{ty + 18}px;width:130px;font-size:24px;font-weight:900;line-height:1.3;color:{STK}", "자바<br>스크립트"))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{sx(calc_start):.0f}px;top:{ty + 14}px;width:{sx(calc_end) - sx(calc_start):.0f}px;height:64px;border-radius:10px;background:{soft(STK, 0.85)};display:flex;align-items:center;justify-content:center">'
         + p("font-size:26px;font-weight:700;color:#FFFFFF;white-space:nowrap", "무거운 계산 2초 (while 반복)") + '</div>')
o.append(p(f"position:absolute;left:96px;top:{ty - 70}px;width:130px;font-size:24px;font-weight:900;color:{OR}", "누른 때"))
for k, t in enumerate(clicks):
    o.append(f'<div{fade(2)}{DELAY(k * 120)} style="position:absolute;left:{sx(t) - 9:.0f}px;top:{ty - 64}px;width:18px;height:18px;border-radius:50%;background:{OR}"></div>')
    o.append(p(f"position:absolute;left:{sx(t) - 50:.0f}px;top:{ty - 104}px;width:100px;text-align:center;font-family:{MONO};font-size:20px;font-weight:700;color:{OR}", str(t), fade(2) + DELAY(k * 120)))
    o.append(arrow(sx(t), ty - 40, sx(done_at[k]) - 6 + k * 4, ty + 6, OR, 3, 3, 14, dash=True))
o.append(f'<div{fade(3)} style="position:absolute;left:{sx(done_at[0]) + 2:.0f}px;top:{ty + 14}px;width:34px;height:64px;border-radius:8px;background:{OR}"></div>')
o.append(p(f"position:absolute;left:{sx(done_at[0]) - 330:.0f}px;top:{ty + 90}px;width:400px;text-align:right;font-size:24px;font-weight:700;color:{OR};white-space:nowrap", f"{done_at[0]}ms에 셋 다 처리", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{ty + 260}px;width:1728px;font-size:30px;font-weight:700;color:{INK}", "누른 순간이 아니라, 계산이 끝난 뒤에야 클릭을 처리했어요", fade(4)))
W("why2", o, "버튼을 누른 순간이 아니라 무거운 계산이 끝난 뒤에야 클릭이 처리됐어요. 자바스크립트 9강의 이벤트로 만든 담기 버튼 옆에, 2초 동안 while 반복을 도는 무거운 계산 버튼을 두었어요. 무거운 계산을 누르고 바로 +1잔을 세 번 눌렀어요. Console에는 누른 때와 처리한 때가 찍혀요. 누른 때는 1초대인데 처리한 때는 셋 다 2.8초대예요. 그동안 화면은 0에 멈춰 있다가 계산이 끝나자 한꺼번에 3이 됐어요. 자바스크립트가 바쁜 동안에는 클릭도, 화면 바꾸기도 기다렸다는 뜻이에요. 왜 기다리는지는 2파트와 3파트에서 봐요. 시간은 페이지를 연 때부터 잰 밀리초예요." + BROWSER + " 화면은 그 실행에서 찍은 캡처예요.")

# why3: a catch that is never called
rj = BRW["reject"]
unc = next(r for r in rj if r["type"] == "uncaught")
o = [sec("why3")] + head(P1, "try로 감쌌는데 catch가 불리지 않아요")
ed = jsed("try-outside", 96, 196, 1000, 26)
o.append(ed.html())
i_c = ed.find("} catch")
o.append(ed.tint(2, i_c, 3, GRAY, 0.30))
o.append(tag(ed.end(i_c + 1) + 30, ed.cy(i_c + 1), "한 번도 안 불려요", GRAY, 2, 26))
desc = unc["desc"].split("\n")
cl, chh = devtools_console(1140, 196, 684, [("info", [rj[0]["text"]], "main.js:10"), ("info", [rj[1]["text"]], "main.js:14"),
                                            ("error", [unc["text"] + " " + desc[0], desc[1].strip().replace("http://127.0.0.1:3000/", "")], "main.js:5")], fs=21, attrs=rise(1))
o.append(cl)
o.append(box(3, 1140 + 18 + 34 - 6, 196 + 49 + 2 * (20 + 21 * 1.45 + 1) + 8, len(unc["text"]) * 21 * 0.6 + 12, 21 * 1.45 + 4, RED, 4, 8))
o.append(rule(1140, 196 + chh + 50, 684, "React 14강에서 막혔던 그 장면이에요", RED, rise(4), 30,
              "오류는 났는데 catch 대신 Console에 Uncaught로 남았어요"))
o.append(panel(96, 790, 820, 150, "자바스크립트 10강에서 배운 규칙", GR, None, rise(5)))
o.append(p(f"position:absolute;left:126px;top:858px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", "try 안에서 난 오류는 catch가 받아요", rise(5)))
o.append(p(f"position:absolute;left:916px;top:830px;width:88px;text-align:center;font-size:44px;font-weight:900;color:{SUB}", "?", rise(6)))
o.append(panel(1004, 790, 820, 150, "여기서 본 것", RED, None, rise(6)))
o.append(p(f"position:absolute;left:1034px;top:858px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", "catch는 조용하고 Uncaught가 남아요", rise(6)))
W("why3", o, "try로 감쌌는데 catch가 한 번도 불리지 않고 Console에 Uncaught (in promise)가 남았어요. React 14강에서 막혔던 장면을 가장 짧게 줄였어요. loadMenus는 0.5초를 기다린 뒤 오류를 던지는 async 함수예요. 부르는 쪽은 try 안에서 loadMenus를 부르고, catch에서 잡았어요를 찍게 했어요. 그런데 Console에는 1. try 끝과 2. 다음 줄이 먼저 찍히고, 0.5초 뒤 빨간 Uncaught 줄이 찍혀요. 자바스크립트 10강에서는 try 안에서 난 오류는 catch가 받는다고 배웠어요. 그 규칙이 여기서는 왜 통하지 않을까요? 답은 5파트에서 봐요." + BROWSER)

# big picture
o = [sec("big")] + head(P1, "세 수수께끼의 답은 이 그림 한 장에 있어요")
o.append(panel(96, 196, 520, 660, "콜 스택", STK, "엔진이 지금 실행하는 함수", rise(1), "big-stk"))
for k, t in enumerate(["main.js", "order", "makeCoffee"]):
    o.append(chipbox(136, 760 - k * 84, 440, 66, t, STK, soft(STK, 0.14), 26, rise(1)))
o.append(panel(760, 196, 1064, 290, "브라우저 · Node가 맡는 일", HOST, "엔진 밖에서 기다려 줘요", rise(2), "big-host"))
for k, (t, s_) in enumerate([("타이머", "setTimeout"), ("네트워크", "fetch"), ("화면 이벤트", "click")]):
    x = 790 + k * 340
    o.append(f'<div{rise(2)} style="position:absolute;left:{x}px;top:322px;width:310px;height:132px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {HOST};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
             + p(f"font-size:28px;font-weight:700;color:{HOST}", t) + p(f"font-family:{MONO};font-size:22px;color:{SUB}", s_) + '</div>')
o.append(panel(760, 560, 1064, 130, "", MQ, None, rise(3), "big-mq"))
o.append(p(f"position:absolute;left:790px;top:604px;font-size:28px;font-weight:900;color:{MQ};white-space:nowrap", "마이크로태스크 큐", rise(3)))
o.append(chipbox(1100, 590, 200, 70, "then", MQ, "#FFFFFF", 24, rise(3)))
o.append(chipbox(1320, 590, 260, 70, "await 다음", MQ, "#FFFFFF", 24, rise(3)))
o.append(panel(760, 726, 1064, 130, "", TQ, None, rise(3), "big-tq"))
o.append(p(f"position:absolute;left:790px;top:770px;font-size:28px;font-weight:900;color:{TQ};white-space:nowrap", "태스크 큐", rise(3)))
o.append(chipbox(1100, 756, 200, 70, "타이머", TQ, "#FFFFFF", 24, rise(3), mono=False))
o.append(chipbox(1320, 756, 200, 70, "클릭", TQ, "#FFFFFF", 24, rise(3), mono=False))
o.append(arrow(616, 300, 752, 300, HOST, 2, 5, 18))
o.append(p(f"position:absolute;left:622px;top:252px;font-size:22px;font-weight:700;color:{HOST}", "맡기기", fade(2)))
o.append(arrow(1700, 486, 1700, 552, HOST, 3, 5, 18))
o.append(p(f"position:absolute;left:1540px;top:500px;font-size:22px;font-weight:700;color:{HOST};white-space:nowrap", "다 되면 줄 서기", fade(3)))
o.append(loop_icon(688, 468, 38, LOOP, fade(4)))
o.append(p(f"position:absolute;left:628px;top:522px;width:120px;text-align:center;font-size:22px;font-weight:900;line-height:1.3;color:{LOOP}", "이벤트<br>루프", fade(4)))
o.append(arrow(752, 625, 626, 625, LOOP, 4, 5, 18))
o.append(arrow(752, 791, 626, 791, LOOP, 4, 5, 18))
o.append(p(f"position:absolute;left:96px;top:900px;width:1728px;font-size:30px;font-weight:700;color:{INK}", "엔진은 한 번에 하나, 기다림은 밖에서, 돌아올 땐 줄을 서서 하나씩", fade(5)))
W("big", o, "자바스크립트가 돌아가는 곳은 이렇게 네 부분으로 나눠 그릴 수 있어요. 왼쪽 콜 스택은 엔진이 지금 실행하는 함수를 쌓아 두는 곳이에요. 엔진은 맨 위 한 칸만 실행해요. 타이머, 네트워크, 화면 이벤트처럼 기다려야 하는 일은 엔진이 하지 않고 브라우저나 Node가 맡아요. 다 기다린 함수는 바로 스택으로 오지 않고 대기열에 줄을 서요. 대기열은 두 줄이에요. then과 await 다음 줄이 서는 마이크로태스크 큐, 타이머와 클릭이 서는 태스크 큐예요. 이벤트 루프는 스택이 빌 때마다 대기열에서 함수를 꺼내 스택에 올려요. 2파트는 콜 스택, 3파트는 태스크 큐와 이벤트 루프, 4파트는 마이크로태스크 큐예요. 5파트에서 async와 await가 이 그림에서 무슨 일을 하는지 보면 React 14강의 catch 문제가 풀려요.")

# =====================================================================================================================
# Part 2: call stack
# =====================================================================================================================
o = [sec("s1")] + head(P2, "함수를 부르면 콜 스택에 한 칸씩 쌓여요")
ed = jsed("stack-ok", 96, 196, 600, 28)
o.append(ed.html())
tl = TL(740, 196, 160, 6, [("stk", "콜 스택", STK, 380, "stack"), ("out", "출력", INK, 70, "out")], labw=124, fs=22)
o.append(tl.frame())
STEPS = [(["main.js"], None, ed.find("order();")), (["main.js", "order"], None, ed.find("  makeCoffee();")),
         (["main.js", "order", "makeCoffee"], "커피 완성", 1), (["main.js", "order"], "주문 끝", ed.find("주문 끝")),
         (["main.js"], "다음 손님", ed.find("다음 손님")), ([], None, None)]
for c, (fr, out, line) in enumerate(STEPS):
    if fr:
        o.append(tl.put(c, "stk", fr))
    else:
        o.append(p(f"position:absolute;left:{tl.cx(c)}px;top:{tl.ly['stk'][0] + 170}px;width:{tl.colw - 10}px;text-align:center;font-size:24px;font-weight:700;color:{GRAY}", "비었어요", fade(c + 1)))
    if out:
        o.append(tl.put(c, "out", [out]))
    if line is not None:
        o.append(ed.lsp(c + 1, line, bar=STK))
    else:
        o.append(lspot_off(c + 1))
o.append(rule(740, 760, 1084, "부르면 맨 위에 쌓고, 끝나면 맨 위부터 빠져요", STK, rise(7), 32, "엔진은 언제나 맨 위 한 칸만 실행해요. 아래 칸은 위 칸이 끝나기를 기다려요"))
W("s1", o, "함수를 부르면 콜 스택 맨 위에 칸이 하나 쌓이고, 함수가 끝나면 그 칸이 빠져요. 파일을 실행하면 main.js 전체가 첫 칸이 돼요. 8번째 줄에서 order를 부르면 order 칸이 위에 쌓여요. order 안에서 makeCoffee를 부르면 또 한 칸이 쌓이고, 엔진은 맨 위 makeCoffee만 실행해서 커피 완성을 찍어요. makeCoffee가 끝나면 그 칸이 빠지고 order가 멈췄던 자리, 주문 끝으로 돌아가요. 자바스크립트 4강에서 함수를 부르면 안으로 들어갔다 돌아온다고 배웠는데, 돌아올 자리를 기억해 두는 곳이 이 콜 스택이에요. 접시를 쌓듯 맨 위에서만 넣고 빼서 스택이라고 불러요. 마지막에 스택이 비면 이 파일의 동기 코드는 다 끝난 거예요." + RUN)

o = [sec("s2")] + head(P2, "오류의 at 줄은 오류가 난 순간의 콜 스택이에요")
ed = jsed("stack", 96, 196, 600, 26)
o.append(ed.html())
SL = out_lines("stack")[:-1] if out_lines("stack")[-1] == "" else out_lines("stack")
tm = Term(760, 196, 1064, SL, 22, attrs=rise(1))
o.append(tm.html())
# the stack picture under the code
sy = 196 + ed.h + 40
PAIR = [("makeCoffee", STK, 5), ("order", STK, 6), ("main.js", STK, 7)]
for k, (t, c, li) in enumerate(PAIR):
    yb = sy + k * 84
    o.append(chipbox(170, yb, 420, 68, t, c, soft(c, 0.14 + 0.04 * (2 - k)), 26, fade(2 + k)))
    o.append(p(f"position:absolute;left:96px;top:{yb + 12}px;width:60px;font-size:32px;font-weight:900;color:{OR};text-align:center", str(k + 1), fade(2 + k)))
    lx = 760 + 22 + tw("    at ", 22)
    o.append(p(f"position:absolute;left:{760 + 1064 - 70}px;top:{tm.ly(li + 1) - 2:.0f}px;width:50px;font-size:28px;font-weight:900;color:{OR};text-align:center", str(k + 1), fade(2 + k)))
o.append(p(f"position:absolute;left:170px;top:{sy - 36}px;font-size:22px;font-weight:700;color:{STK}", "그 순간의 콜 스택 (맨 위가 1)", fade(2)))
o.append(tag(170, sy + 3 * 84 + 26, e("main.js 전체는 Object.<anonymous>로 적혀요"), GRAY, 4, 22, lead=False))
o.append(rule(760, 196 + tm.h + 40, 1064, "위에서부터 읽으면 '어디서 났고, 누가 불렀는지'예요", OR, rise(5), 30, "회색 at 줄은 Node가 main.js를 부른 안쪽이라 건너뛰어요"))
W("s2", o, "오류 아래의 at 줄은 오류가 난 순간 콜 스택에 쌓여 있던 칸을 맨 위부터 적은 목록이에요. makeCoffee에서 throw를 했으니 첫 at 줄은 makeCoffee예요. 그 아래 order가 makeCoffee를 불렀고, 맨 아래 Object.<anonymous>는 main.js 전체, 곧 7번째 줄의 order()예요. 줄 끝의 main.js:2:9는 파일, 줄, 칸이에요. 자바스크립트 1강에서 오류는 맨 위 줄 번호부터 읽고 회색 at 줄은 건너뛴다고 배웠어요. 회색 줄은 Node가 main.js를 부른 안쪽 칸이라서 건너뛰어도 돼요. 이렇게 at 줄은 '어디서 났고, 누가 불렀는지'를 거꾸로 따라가는 길이에요. 5파트에서 이 목록이 짧아지는 장면을 다시 봐요." + RUN + " 회색 Node 안쪽 at 줄은 첫 줄만 남기고 줄였어요.")

o = [sec("s3")] + head(P2, "throw는 콜 스택을 따라 내려가며 catch를 찾아요")
ed = jsed("unwind", 96, 196, 680, 25)
o.append(ed.html())
FX, FW = 880, 560
FR = [("makeCoffee", 280, 110), ("order", 410, 110), ("main.js", 540, 300)]
for t, y, h in FR:
    o.append(f'<div style="position:absolute;left:{FX}px;top:{y}px;width:{FW}px;height:{h}px;box-sizing:border-box;border-radius:12px;background:{soft(STK, 0.14)};border:3px solid {STK}"></div>')
    o.append(p(f"position:absolute;left:{FX + 24}px;top:{y + 22}px;font-family:{MONO};font-size:28px;font-weight:700;color:{STK}", t))
o.append(f'<div style="position:absolute;left:{FX + 24}px;top:640px;width:{FW - 48}px;height:170px;box-sizing:border-box;border-radius:10px;border:3px dashed {GR};background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:{FX + 48}px;top:700px;font-family:{MONO};font-size:28px;font-weight:700;color:{GR}", "try { order() } catch"))
o.append(p(f"position:absolute;left:{FX}px;top:228px;font-size:22px;font-weight:700;color:{STK}", "throw한 순간의 콜 스택", fade(1)))
EX = FX + FW + 40
o.append(chipbox(EX, 302, 340, 66, "Error 원두가 없어요", ERR, "#FCEBEB", 22, rise(1), mono=False))
o.append(ed.boxw(1, 1, "throw", ERR))
o.append(arrow(EX + 170, 374, EX + 170, 426, ERR, 2, 4, 14))
o.append(chipbox(EX, 432, 340, 66, "여기엔 catch 없음", ERR, "#FFFFFF", 22, rise(2), mono=False))
o.append(tint(2, FX, 280, FW, 110, "#F6F5F1", 0.75, 12))
o.append(ed.tint(2, ed.find("주문 완료"), 1, GRAY, 0.35))
o.append(tag(ed.end(ed.find("주문 완료")) + 24, ed.cy(ed.find("주문 완료")), "건너뜀", GRAY, 2, 24))
o.append(arrow(EX + 170, 504, EX + 170, 684, ERR, 3, 4, 14))
o.append(chipbox(EX, 692, 340, 66, "catch가 받아요", GR, "#FFFFFF", 22, rise(3), mono=False))
o.append(tint(3, FX, 410, FW, 110, "#F6F5F1", 0.75, 12))
o.append(ed.tint(3, ed.find("} catch"), 3, GR, 0.25))
tm = Term(96, 196 + ed.h + 36, 680, out_lines("unwind"), 26, attrs=rise(4))
o.append(tm.html())
W("s3", o, "throw를 하면 엔진은 지금 칸부터 콜 스택을 한 칸씩 내려가며 try를 찾아요. makeCoffee에서 오류를 던졌는데 makeCoffee 안에는 try가 없어요. 그러면 makeCoffee 칸을 빼고 아래 order로 내려가요. order에도 try가 없어서 order 칸도 빠지고, 그 바람에 주문 완료는 실행되지 않아요. 맨 아래 main.js 칸은 order()를 try 안에서 불렀어요. 그래서 여기서 catch가 오류를 받고, 다음 손님까지 이어서 실행돼요. 자바스크립트 10강에서 함수 안에서 던진 오류를 부른 곳의 catch가 받는다고 배웠어요. 그 '부른 곳'이 바로 콜 스택의 아래 칸이에요. 여기까지는 보통 함수 이야기예요. async 함수는 안에서 난 오류를 아래 칸으로 던지지 않아요. 그 차이는 5파트에서 봐요." + RUN)

nb = nums("block")
o = [sec("s4")] + head(P2, "스택이 비지 않으면 다른 일은 모두 기다려요")
ed = jsed("block", 96, 196, 980, 28)
o.append(ed.html())
tm = Term(1140, 196, 684, out_lines("block"), 28, attrs=rise(3))
o.append(tm.html())
X0, X1, T1 = 260, 1790, 3300
sx = lambda t: X0 + (X1 - X0) * t / T1
ty = 600
o.append(f'<div style="position:absolute;left:{X0}px;top:{ty + 200}px;width:{X1 - X0}px;height:0;border-top:3px solid {GRAY}"></div>')
for t in range(0, T1 + 1, 500):
    o.append(f'<div style="position:absolute;left:{sx(t):.0f}px;top:{ty + 194}px;width:0;height:12px;border-left:3px solid {GRAY}"></div>')
    o.append(p(f"position:absolute;left:{sx(t) - 60:.0f}px;top:{ty + 212}px;width:120px;text-align:center;font-family:{MONO};font-size:20px;color:{GRAY}", f"{t}ms"))
o.append(p(f"position:absolute;left:96px;top:{ty + 18}px;width:150px;font-size:24px;font-weight:900;color:{STK}", "콜 스택"))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{sx(0):.0f}px;top:{ty}px;width:{sx(nb[0]) - sx(0):.0f}px;height:68px;border-radius:10px;background:{soft(STK, 0.85)};display:flex;align-items:center;justify-content:center">'
         + p("font-size:26px;font-weight:700;color:#FFFFFF;white-space:nowrap", "main.js: while 반복 3초") + '</div>')
o.append(ed.lsp(1, ed.find("while"), bar=STK))
o.append(p(f"position:absolute;left:96px;top:{ty + 112}px;width:150px;font-size:24px;font-weight:900;color:{HOST}", "타이머"))
o.append(f'<div{fade(2)} style="position:absolute;left:{sx(100) - 10:.0f}px;top:{ty + 112}px;width:20px;height:20px;border-radius:50%;background:{HOST}"></div>')
o.append(p(f"position:absolute;left:{sx(100) + 20:.0f}px;top:{ty + 140}px;font-size:22px;font-weight:700;color:{HOST};white-space:nowrap", "100ms 다 됐어요", fade(2)))
o.append(f'<div{WIPE(2)} style="position:absolute;left:{sx(100):.0f}px;top:{ty + 116}px;width:{sx(nb[1]) - sx(100):.0f}px;height:12px;border-radius:6px;background:repeating-linear-gradient(90deg,{TQ} 0 18px,transparent 18px 30px)"></div>')
o.append(p(f"position:absolute;left:{sx(1100):.0f}px;top:{ty + 140}px;font-size:22px;font-weight:700;color:{TQ};white-space:nowrap", "스택이 빌 때까지 기다리는 중", fade(2)))
o.append(chipbox(sx(nb[1]) - 6, ty, 54, 68, "", TQ, TQ, 10, fade(3)))
o.append(tag(sx(nb[1]) - 290, ty - 34, f"{nb[1]}ms에 실행", TQ, 3, 24, lead=False))
o.append(lspot_off(3))
o.append(p(f"position:absolute;left:96px;top:{ty + 280}px;width:1728px;font-size:30px;font-weight:700;color:{INK}", "엔진은 하나뿐이라, 한 함수가 오래 붙잡으면 타이머도 클릭도 화면도 기다려요", fade(4)))
W("s4", o, "콜 스택에 함수가 남아 있는 동안에는 다른 함수가 끼어들 수 없어요. 100ms 뒤에 실행할 타이머를 맡기고, 바로 아래에서 while로 3초 동안 시간을 확인하며 돌았어요. 타이머는 100ms에 다 됐지만, 그때 스택에는 main.js가 반복을 돌고 있어요. 그래서 타이머 함수는 반복이 끝난 3000ms가 넘어서야 실행됐어요. 자바스크립트 엔진은 콜 스택이 하나뿐이고 한 번에 한 가지만 실행해요. 이걸 싱글 스레드라고 불러요. 1파트의 버튼이 2초 동안 대답하지 않은 것도 같은 이유예요. 클릭을 처리할 함수가 스택이 비기를 기다렸어요." + RUN)

# =====================================================================================================================
# Part 3: event loop and task queue
# =====================================================================================================================
nt = nums("timer0")
o = [sec("l1")] + head(P3, "기다리는 일은 엔진이 아니라 브라우저와 Node가 맡아요")
ed = jsed("timer0", 96, 196, 1120, 24)
o.append(ed.html())
o.append(panel(1300, 196, 524, 560, "맡아 주는 곳", HOST, "브라우저 · Node", rise(1)))
HR = [("타이머", "setTimeout", "JS 4, 12강"), ("네트워크", "fetch", "React 13강"), ("화면 이벤트", "addEventListener", "JS 9강"), ("파일", "fs (Node)", "JS 7강")]
for k, (t, api, ch) in enumerate(HR):
    y = 300 + k * 110
    o.append(f'<div{rise(1)}{DELAY(k * 80)} style="position:absolute;left:1326px;top:{y}px;width:472px;height:94px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {soft(HOST, 0.5)};display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 20px">'
             + p(f"width:138px;flex:none;font-size:26px;font-weight:700;color:{HOST};white-space:nowrap", t)
             + p(f"flex:1;font-family:{MONO};font-size:21px;color:{INK};white-space:nowrap", api)
             + p(f"font-size:19px;color:{GRAY};white-space:nowrap", ch) + '</div>')
for k in (1, 2):
    o.append(arrow(ed.end(k) + 12 if ed.end(k) < 1200 else 1210, ed.cy(k), 1318, 345, HOST, 2, 4, 16))
tm = Term(96, 196 + ed.h + 40, 1120, out_lines("timer0"), 28, attrs=rise(3))
o.append(tm.html())
o.append(box(3, 96 + 22 - 4, tm.ly(1), tw(plain(out_lines("timer0")[0]), 28) + 8, 28 * 1.5, OR, 4, 8))
o.append(rule(96, 196 + ed.h + 40 + tm.h + 40, 1120, "엔진은 맡기고 바로 다음 줄로 가요", HOST, rise(4), 32, "기다리는 동안 엔진은 다른 코드를 실행해요. 다 되면 맡긴 함수가 돌아와요"))
W("l1", o, "setTimeout을 부르면 엔진은 타이머를 직접 재지 않고 브라우저나 Node에 맡긴 뒤 바로 다음 줄로 가요. 그래서 맡기고 바로는 0ms에 찍혔어요. 시간을 재는 일은 엔진 밖에서 해요. 네트워크 요청을 보내고 답을 기다리는 fetch, 버튼이 눌리기를 기다리는 addEventListener, Node에서 파일을 읽는 일도 마찬가지예요. 이런 기능은 자바스크립트 언어가 아니라 자바스크립트를 실행하는 곳, 브라우저와 Node가 제공해요. 그래서 이런 실행 환경을 런타임이라고 불러요. 엔진이 하나뿐이어도 여러 일을 동시에 기다릴 수 있는 이유가 이거예요. 기다리는 건 밖에서 하고, 엔진은 그동안 다른 코드를 실행해요. 다 된 함수는 어떻게 돌아올까요? 다음 장에서 봐요." + RUN)

o = [sec("l2")] + head(P3, "다 된 함수는 태스크 큐에 줄을 서고, 이벤트 루프가 하나씩 올려요")
o.append(panel(96, 196, 1160, 230, "맡아 주는 곳", HOST, None, ""))
o.append(chipbox(400, 300, 240, 76, "0ms 타이머", HOST, "#FFFFFF", 24, tid="l2-h0", mono=False))
o.append(chipbox(660, 300, 240, 76, "클릭 기다림", HOST, "#FFFFFF", 24, tid="l2-hc", mono=False))
o.append(chipbox(920, 300, 260, 76, "500ms 타이머", HOST, "#FFFFFF", 24, tid="l2-h5", mono=False))
o.append(arrow(676, 434, 676, 528, HOST, 1, 5, 18))
o.append(p(f"position:absolute;left:696px;top:462px;font-size:24px;font-weight:700;color:{HOST};white-space:nowrap", "다 되면 줄 서기", fade(1)))
o.append(panel(96, 540, 1160, 200, "태스크 큐", TQ, None, ""))
QX = [400, 660, 920]
o.append(chipbox(QX[0], 610, 240, 86, "0ms 콜백", TQ, "#FFFFFF", 26, fly(1, "l2-h0"), tid="l2-q0", mono=False))
o.append(chipbox(QX[1], 610, 240, 86, "클릭 콜백", TQ, "#FFFFFF", 26, fly(2, "l2-hc"), tid="l2-q1", mono=False))
o.append(chipbox(QX[2], 610, 260, 86, "500ms 콜백", TQ, "#FFFFFF", 26, fly(5, "l2-h5"), mono=False))
o.append(p(f"position:absolute;left:130px;top:636px;font-size:24px;color:{SUB};white-space:nowrap", "맨 앞부터 →"))
o.append(panel(1440, 196, 384, 544, "콜 스택", STK, None, ""))
o.append(chipbox(1470, 640, 324, 80, "main.js", STK, "#D6DEF0", 26, tid="l2-main"))
o.append(tint(3, 1458, 626, 348, 108, "#E7E9ED", 1.0, 12))
o.append(p(f"position:absolute;left:1470px;top:662px;width:324px;text-align:center;font-size:24px;font-weight:700;color:{GRAY}", "비었어요", fade(3)))
o.append(loop_icon(1348, 653, 42, LOOP, fade(3)))
o.append(p(f"position:absolute;left:1288px;top:540px;width:120px;text-align:center;font-size:22px;font-weight:900;line-height:1.3;color:{LOOP}", "이벤트<br>루프", fade(3)))
o.append(chipbox(1470, 640, 324, 80, "0ms 콜백", STK, "#D6DEF0", 26, fly(4, "l2-q0"), mono=False))
o.append(tint(4, QX[0] - 6, 604, 252, 98, "#F1EADF", 1.0, 12))
o.append(tint(1, 394, 294, 252, 88, "#E9E9E7", 1.0, 12))
o.append(rule(96, 800, 1728, "이벤트 루프: 콜 스택이 비면, 태스크 큐 맨 앞의 하나를 스택에 올려요", LOOP, rise(3), 32, "올린 함수가 끝나 스택이 다시 비면, 다음 하나를 올려요. 이걸 끝없이 되풀이해요"))
W("l2", o, "맡긴 일이 끝나면 함수는 곧바로 실행되지 않고 태스크 큐라는 대기열에 줄을 서요. 0ms 타이머가 다 되면 그 콜백이 줄을 서고, 그사이 버튼을 누르면 클릭 콜백이 뒤에 서요. 이때 스택에는 아직 main.js가 실행 중이라 아무도 들어가지 못해요. main.js가 끝나 스택이 비면 이벤트 루프가 움직여요. 이벤트 루프는 스택이 비었는지 보고, 비었으면 태스크 큐 맨 앞의 함수 하나를 꺼내 스택에 올려요. 그 함수가 끝나면 다시 스택이 비었는지 보고 다음 하나를 꺼내요. 줄에 늦게 선 500ms 콜백은 시간이 되어야 줄에 서고, 앞의 함수들이 끝난 뒤에 실행돼요. 1파트의 클릭 세 번도 이 줄에서 무거운 계산이 끝나기를 기다렸어요. 큐는 먼저 선 것이 먼저 나가는 줄이라는 뜻이에요. 실제 브라우저는 클릭 줄, 타이머 줄처럼 여러 줄을 두고 골라 꺼내요. 여기서는 한 줄로 그려요.")

o = [sec("l3")] + head(P3, "0ms 타이머도 지금 코드가 다 끝나야 불려요")
ed = jsed("timer0", 96, 196, 1728, 24)
o.append(ed.html())
TY = 196 + ed.h + 30
tl = TL(96, TY, 262, 6, [("stk", "콜 스택", STK, 120, "stack"), ("host", "타이머", HOST, 76, "queue"), ("tq", "태스크 큐", TQ, 76, "queue"), ("out", "출력", INK, 60, "out")],
        labw=150, fs=21, heads=["0ms", "0ms", "0ms", f"{nt[1]}ms", "500ms", f"{nt[2]}ms"])
o.append(tl.frame())
o.append(tl.put(0, "stk", ["main.js"])); o.append(tl.put(0, "host", ["0ms · 500ms"])); o.append(ed.lsp(1, 1, 2, STK))
o.append(tl.put(1, "stk", ["main.js"])); o.append(tl.put(1, "tq", ["0ms 콜백"])); o.append(tl.put(1, "out", [f"맡기고 바로 {nt[0]}"])); o.append(ed.lsp(2, 3, bar=STK))
o.append(p(f"position:absolute;left:{tl.cx(2)}px;top:{tl.ly['stk'][0] + 44}px;width:{tl.colw - 10}px;text-align:center;font-size:23px;font-weight:700;color:{GRAY}", "비었어요", fade(3)))
o.append(tl.put(2, "tq", ["0ms 콜백"])); o.append(lspot_off(3))
o.append(tl.put(3, "stk", ["0ms 콜백"])); o.append(tl.put(3, "out", [f"0ms 타이머 {nt[1]}"])); o.append(ed.lsp(4, 1, bar=TQ))
o.append(tl.put(4, "tq", ["500ms 콜백"])); o.append(lspot_off(5))
o.append(tl.put(5, "stk", ["500ms 콜백"])); o.append(tl.put(5, "out", [f"500ms 타이머 {nt[2]}"])); o.append(ed.lsp(6, 2, bar=TQ))
o.append(p(f"position:absolute;left:96px;top:{TY + tl.h + 34}px;width:1728px;font-size:30px;font-weight:700;color:{INK}", "적은 시간은 '정확히 그때'가 아니라 '그보다 빨리는 안 부른다'는 뜻이에요", fade(7)))
W("l3", o, "0ms 타이머도 줄을 서서 스택이 빌 때까지 기다려요. 한 칸씩 따라가 볼게요. 처음에는 main.js가 스택에 있고, 타이머 두 개를 맡겨요. 0ms 타이머는 곧 다 돼서 콜백이 태스크 큐에 서지만, main.js가 아직 세 번째 줄을 실행하고 있어서 기다려요. 맡기고 바로가 찍히고 main.js가 끝나야 스택이 비어요. 그제야 이벤트 루프가 0ms 콜백을 올려서 몇 ms 뒤에 찍혀요. 500ms 타이머는 500ms가 지나야 줄에 서고, 스택이 비어 있으니 거의 바로 실행돼요. 그래서 setTimeout에 적은 시간은 최소 시간이에요. 앞에 실행 중인 코드가 길면 2파트의 while처럼 얼마든지 늦어져요. 자바스크립트 12강에서 외운 규칙, setTimeout 0도 아래 줄보다 늦다는 규칙이 여기서 나와요." + RUN + FLOW)

o = [sec("l4")] + head(P3, "화면을 다시 그리는 일도 스택이 빌 때를 기다려요")
b1 = Browser(1404, 250, 420, "block-1", url="127.0.0.1:3000", h_css=170, attrs=fade(8))
o.append(b1.html())
tl = TL(96, 196, 182, 6, [("stk", "콜 스택", STK, 120, "stack"), ("tq", "태스크 큐", TQ, 200, "queue"), ("paint", "화면 그리기", PAINT, 70, "out")],
        labw=170, fs=20, heads=[f"{calc_start}ms", f"{clicks[0]}ms", f"{clicks[1]}ms", f"{clicks[2]}ms", f"{calc_end}ms", f"{done_at[-1]}ms"])
o.append(tl.frame())
o.append(tl.put(0, "stk", ["무거운 계산"]))
for c in (1, 2, 3):
    o.append(tl.put(c, "stk", ["무거운 계산"]))
    o.append(tl.put(c, "tq", [f"클릭 {k + 1}" for k in range(c)]))
for c in (0, 1, 2, 3):
    o.append(tl.put(c, "paint", ["못 그림"], tcolor=GRAY))
o.append(tl.put(4, "stk", ["클릭 1"])); o.append(tl.put(4, "tq", ["클릭 2", "클릭 3"]))
o.append(tl.put(5, "stk", ["클릭 3"])); o.append(tl.put(5, "paint", ["3을 그림"], tcolor=PAINT))
o.append(rule(96, 196 + tl.h + 50, 1728, "브라우저는 태스크와 태스크 사이, 스택이 빈 틈에 화면을 그려요", PAINT, rise(7), 32,
              "한 함수가 2초를 붙잡으면 클릭도 화면도 2초 멈춰요. 그래서 무거운 계산은 잘게 나누거나 서버로 보내요"))
W("l4", o, "브라우저는 화면을 다시 그리는 일도 콜 스택이 빈 틈에만 해요. 1파트의 버튼 장면을 시간표로 옮겼어요. 무거운 계산을 누르면 그 클릭 함수가 스택에 올라가 2초 동안 반복을 돌아요. 그동안 +1잔을 세 번 눌렀고, 클릭 함수 셋은 태스크 큐에 줄을 서요. 화면을 그릴 틈이 없어서 화면은 0에 멈춰 있어요. 계산이 끝나 스택이 비자 클릭 함수 셋이 차례로 실행되고, 그다음에야 화면이 3으로 그려졌어요. 화면이 멈추는 건 컴퓨터가 느려서가 아니라 스택이 비지 않아서예요. React에서도 컴포넌트 함수, 이벤트 함수가 오래 걸리면 똑같이 화면이 멈춰요. 시간은 1파트의 실제 Console 값이에요. 세 클릭이 1ms 사이에 처리돼서 1잔, 2잔은 거의 보이지 않아요." + BROWSER + FLOW)
