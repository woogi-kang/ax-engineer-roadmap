# Slides of the extra deck, part 4 to the recap. Run through gen.py after slides.py; the toc and deck.json follow.
P4, P5, P6 = "4. 마이크로태스크와 Promise", "5. async와 await가 하는 일", "6. 함정과 실제 상황"


def tsx_ed(lines, left, top, w, fname="MenuList.tsx", fs=24, **kw):
    kw.setdefault("min_fs", 16)
    return Ed(left, top, w, lines, fname=fname, fs=fs, path="my-cafe › src › components › " + fname, **kw)


def verdict(x, y, w, text, ok, attrs=""):
    c = GR if ok else ERR
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:64px;box-sizing:border-box;border-radius:12px;background:{soft(c, 0.12)};border:3px solid {c};display:flex;align-items:center;justify-content:center">'
            + p(f"font-size:28px;font-weight:900;color:{c};white-space:nowrap", ("✓ " if ok else "✕ ") + text) + '</div>')


# =====================================================================================================================
# Part 4: microtasks and Promise
# =====================================================================================================================
o = [sec("m1")] + head(P4, "Promise의 then은 따로 선 줄, 마이크로태스크 큐에 서요")
o.append(panel(96, 196, 820, 250, "마이크로태스크 큐", MQ, "Promise가 다 되면 줄 서요", rise(1)))
for k, t in enumerate(["then 콜백", "catch 콜백", "await 다음 줄"]):
    o.append(chipbox(126 + k * 262, 330, 240, 80, t, MQ, "#FFFFFF", 23, rise(1), mono=False))
o.append(panel(96, 500, 820, 250, "태스크 큐", TQ, "맡긴 일이 다 되면 줄 서요", rise(2)))
for k, t in enumerate(["타이머 콜백", "클릭", "응답 도착"]):
    o.append(chipbox(126 + k * 262, 634, 240, 80, t, TQ, "#FFFFFF", 23, rise(2), mono=False))
# the loop's one turn
CX, CY, RR = 1390, 480, 220
NODES = [("① 태스크 하나", TQ, CX, CY - RR), ("② 마이크로태스크 전부", MQ, CX + RR * 0.87, CY + RR * 0.5), ("③ 화면 그리기", PAINT, CX - RR * 0.87, CY + RR * 0.5)]
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><circle cx="{CX}" cy="{CY}" r="{RR}" fill="none" stroke="{LOOP}" stroke-width="5" stroke-dasharray="14 12"/></svg>')
import math as _m
_tri = ""
for _a in (-30, 90, 210):
    _r = _m.radians(_a)
    _px, _py = CX + RR * _m.cos(_r), CY + RR * _m.sin(_r)
    _dx, _dy = -_m.sin(_r), _m.cos(_r)
    _nx, _ny = -_dy, _dx
    _pts = [(_px + _dx * 16, _py + _dy * 16), (_px - _dx * 10 + _nx * 13, _py - _dy * 10 + _ny * 13), (_px - _dx * 10 - _nx * 13, _py - _dy * 10 - _ny * 13)]
    _tri += '<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in _pts) + f'" fill="{LOOP}"/>'
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">{_tri}</svg>')
for k, (t, c, x, y) in enumerate(NODES):
    o.append(chipbox(x - 170, y - 42, 340, 84, t, c, "#FFFFFF", 26, fade(3 + k), mono=False))
o.append(p(f"position:absolute;left:{CX - 160}px;top:{CY - 34}px;width:320px;text-align:center;font-size:28px;font-weight:900;line-height:1.3;color:{LOOP}", "이벤트 루프<br>한 바퀴", fade(3)))
o.append(p(f"position:absolute;left:{CX + 90}px;top:{CY + RR + 40}px;width:440px;font-size:22px;color:{SUB}", "③은 브라우저만, 필요할 때만 해요", fade(5)))
o.append(rule(96, 830, 1728, "스택이 비면 마이크로태스크 큐를 먼저, 빌 때까지 모두 실행해요. 그다음에 태스크 하나예요", MQ, rise(6), 30))
W("m1", o, "Promise와 관련된 함수는 태스크 큐가 아니라 마이크로태스크 큐라는 다른 줄에 서요. then, catch, finally에 넘긴 함수와, 5파트에서 볼 await 다음 줄이 여기에 서요. 타이머, 클릭, 네트워크 응답 도착은 3파트의 태스크 큐에 서요. 이벤트 루프는 한 바퀴에 이렇게 움직여요. 먼저 태스크 큐에서 하나를 꺼내 실행해요. 처음 실행하는 main.js 전체도 태스크 하나예요. 그 태스크가 끝나 스택이 비면 마이크로태스크 큐를 빌 때까지 전부 실행해요. 그다음 브라우저라면 필요할 때 화면을 그리고, 다시 태스크 하나로 돌아가요. 마이크로태스크는 '지금 하던 일 바로 뒤', 태스크는 '다음 차례'라고 생각하면 돼요. 이 순서는 HTML 표준의 이벤트 루프 처리 모델을 줄인 그림이에요.")

o = [sec("m2")] + head(P4, "A D C B를 한 칸씩 따라가요")
ed = jsed("puzzle", 96, 196, 1100, 28)
o.append(ed.html())
tm = Term(1260, 196, 564, out_lines("puzzle"), 24, attrs=fade(7))
o.append(tm.html())
TY = 196 + ed.h + 36
tl = TL(96, TY, 263, 6, [("stk", "콜 스택", STK, 80, "stack"), ("mq", "마이크로\n태스크 큐", MQ, 80, "queue"), ("tq", "태스크 큐", TQ, 80, "queue"), ("out", "출력", INK, 56, "out")],
        labw=150, fs=22, heads=["1", "2", "3", "4", "5", "6"])
o.append(tl.frame())
o.append(tl.put(0, "stk", ["main.js"])); o.append(tl.put(0, "out", ["A"])); o.append(ed.lsp(1, 0, bar=STK))
o.append(tl.put(1, "stk", ["main.js"])); o.append(tl.put(1, "tq", ["B 콜백"])); o.append(ed.lsp(2, 1, bar=STK))
o.append(tl.put(2, "stk", ["main.js"])); o.append(tl.put(2, "mq", ["C 콜백"])); o.append(tl.put(2, "tq", ["B 콜백"])); o.append(ed.lsp(3, 2, bar=STK))
o.append(tl.put(3, "stk", ["main.js"])); o.append(tl.put(3, "mq", ["C 콜백"])); o.append(tl.put(3, "tq", ["B 콜백"])); o.append(tl.put(3, "out", ["D"])); o.append(ed.lsp(4, 3, bar=STK))
o.append(tl.put(4, "stk", ["C 콜백"], MQ)); o.append(tl.put(4, "tq", ["B 콜백"])); o.append(tl.put(4, "out", ["C"])); o.append(ed.lsp(5, 2, bar=MQ))
o.append(tl.put(5, "stk", ["B 콜백"], TQ)); o.append(tl.put(5, "out", ["B"])); o.append(ed.lsp(6, 1, bar=TQ))
o.append(lspot_off(7))
o.append(p(f"position:absolute;left:96px;top:{TY + tl.h + 30}px;width:1728px;font-size:30px;font-weight:700;color:{INK}", "둘 다 '나중'이지만, 마이크로태스크 C가 태스크 B보다 먼저예요", fade(7)))
W("m2", o, "1파트의 A D C B를 한 칸씩 따라가면 순서가 맞아떨어져요. main.js가 태스크 하나로 실행돼요. 첫 줄에서 A를 찍어요. 둘째 줄의 setTimeout은 타이머를 맡기고, 0ms라 곧 B 콜백이 태스크 큐에 서요. 셋째 줄은 이미 성공한 Promise에 then을 붙였으니 C 콜백이 마이크로태스크 큐에 서요. 넷째 줄에서 D를 찍고 main.js가 끝나요. 스택이 비었으니 이벤트 루프는 마이크로태스크 큐부터 비워서 C를 찍어요. 마이크로태스크 큐가 비면 태스크 큐에서 하나를 꺼내 B를 찍어요. 그래서 A D C B예요. B와 C는 둘 다 나중에 실행되지만 서는 줄이 달라서 순서가 정해져요." + RUN + FLOW)

o = [sec("m3")] + head(P4, "then 안에서 생긴 then도 태스크보다 먼저예요")
ed = jsed("chain", 96, 196, 900, 28)
o.append(ed.html())
tm = Term(1060, 196, 764, out_lines("chain"), 26, attrs=fade(6))
o.append(tm.html())
TY = 196 + max(ed.h, tm.h) + 36
tl = TL(96, TY, 315, 5, [("stk", "콜 스택", STK, 80, "stack"), ("mq", "마이크로\n태스크 큐", MQ, 80, "queue"), ("tq", "태스크 큐", TQ, 80, "queue")],
        labw=150, fs=22, heads=["main.js 끝", "then 1", "then 2", "then 3", "타이머"])
o.append(tl.frame())
o.append(tl.put(0, "stk", ["main.js"])); o.append(tl.put(0, "mq", ["then 1"])); o.append(tl.put(0, "tq", ["타이머"]))
for k in (1, 2, 3):
    o.append(tl.put(k, "stk", [f"then {k}"], MQ)); o.append(tl.put(k, "tq", ["타이머"]))
    if k < 3:
        o.append(tl.put(k, "mq", [f"then {k + 1}"]))
o.append(tl.put(4, "stk", ["타이머"], TQ))
o.append(p(f"position:absolute;left:96px;top:{TY + tl.h + 30}px;width:1728px;font-size:30px;font-weight:700;color:{INK}", "마이크로태스크 큐는 빌 때까지 비워요. 그사이 새로 선 것까지요", fade(6)))
W("m3", o, "마이크로태스크 큐는 비울 때 새로 선 것까지 다 실행한 뒤에야 태스크로 넘어가요. then 1이 끝나면 그 결과로 then 2가 마이크로태스크 큐에 서고, then 2가 끝나면 then 3이 서요. 이벤트 루프는 마이크로태스크 큐가 빌 때까지 계속 꺼내서 then 1, then 2, then 3을 차례로 실행해요. 태스크 큐의 타이머는 0ms인데도 셋이 다 끝난 뒤에 실행돼요. 자바스크립트 12강에서 then을 이어 쓰면 순서가 맞춰진다고 배웠는데, 이 줄 서기 덕분이에요. 반대로 then 안에서 끝없이 then을 만들면 태스크도 화면 그리기도 영영 차례가 오지 않아요." + RUN + FLOW)

o = [sec("m4")] + head(P4, "Promise는 결과 칸과 '다 되면 부를 함수' 목록을 가진 상자예요")
ed = jsed("promise", 96, 196, 900, 26)
o.append(ed.html())
tm = Term(96, 196 + ed.h + 30, 900, out_lines("promise"), 26, attrs=fade(5))
o.append(tm.html())
BX, BY, BW = 1060, 196, 764
o.append(f'<div{rise(1)} style="position:absolute;left:{BX}px;top:{BY}px;width:{BW}px;height:470px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:4px solid {MQ}"></div>')
o.append(p(f"position:absolute;left:{BX + 30}px;top:{BY + 22}px;font-family:{MONO};font-size:30px;font-weight:700;color:{MQ}", "p (Promise)", rise(1)))
ROWS = [("상태", 110), ("결과 값", 230), ("then 목록", 350)]
for t, dy in ROWS:
    o.append(p(f"position:absolute;left:{BX + 30}px;top:{BY + dy + 16}px;width:180px;font-size:28px;font-weight:700;color:{SUB}", t, rise(1)))
    o.append(f'<div{rise(1)} style="position:absolute;left:{BX + 220}px;top:{BY + dy}px;width:{BW - 250}px;height:80px;box-sizing:border-box;border-radius:12px;border:2px dashed #CFCAD9"></div>')
o.append(chipbox(BX + 236, BY + 120, 240, 60, "pending", GRAY, "#F1F0F4", 24, rise(1)))
o.append(chipbox(BX + 236, BY + 360, 300, 60, "(value) => …", MQ, soft(MQ, 0.12), 22, fade(2), tid="m4-cb"))
o.append(ed.lsp(2, ed.find("p.then"), bar=MQ))
o.append(chipbox(BX + 236, BY + 120, 240, 60, "fulfilled", GR, "#EAF5EE", 24, fade(3)))
o.append(chipbox(BX + 236, BY + 240, 260, 60, "'라떼 완성'", GR, "#FFFFFF", 24, fade(3)))
o.append(ed.lsp(3, ed.find("resolve(") , bar=GR))
o.append(p(f"position:absolute;left:{BX}px;top:{BY + 500}px;font-size:26px;font-weight:900;color:{MQ}", "마이크로태스크 큐", fade(4)))
o.append(f'<div{fade(4)} style="position:absolute;left:{BX}px;top:{BY + 546}px;width:{BW}px;height:110px;box-sizing:border-box;border-radius:16px;background:{soft(MQ, 0.07)};border:3px solid {MQ}"></div>')
o.append(chipbox(BX + 30, BY + 571, 300, 60, "(value) => …", MQ, "#FFFFFF", 22, fly(4, "m4-cb")))
o.append(lspot_off(4))
o.append(p(f"position:absolute;left:{BX}px;top:{BY + 690}px;width:{BW}px;font-size:26px;line-height:1.5;color:{SUB}", "resolve가 불리면 목록의 함수가 마이크로태스크 큐로 가요", fade(4)))
W("m4", o, "Promise는 지금 상태, 결과 값, 그리고 다 되면 부를 함수 목록을 가진 상자예요. 자바스크립트 12강에서 Promise를 진동벨에 빗댔는데, 그 벨 안을 열어 본 그림이에요. 처음 만들면 상태는 pending이고 결과 칸은 비어 있어요. console.log(p)가 Promise { <pending> }을 찍는 게 이 상태예요. p.then으로 함수를 넘기면 그 함수는 바로 실행되지 않고 목록에 적혀요. 1초 뒤 타이머가 resolve를 부르면 상태가 fulfilled로 바뀌고 결과 칸에 '라떼 완성'이 들어가요. 그 순간 목록의 함수가 마이크로태스크 큐에 서고, 스택이 비면 실행돼서 then: 라떼 완성이 찍혀요. 1.5초 뒤의 console.log(p)는 결과가 담긴 상자를 보여 줘요. then은 '나중에 이 함수를 불러 줘'라고 적어 두는 일이에요. reject가 불리면 상태가 rejected가 되고 catch에 넘긴 함수가 같은 식으로 줄을 서요." + RUN)

o = [sec("m5")] + head(P4, "두 줄을 나란히 놓고 비교해요")
cols = [("", 300), ("태스크 큐", 714), ("마이크로태스크 큐", 714)]
rows = [["무엇이 서나요", f"{mc('setTimeout')} 콜백, 클릭 같은 이벤트, 네트워크 응답 도착", f"{mc('then')} {mc('catch')} {mc('finally')}에 넘긴 함수, {mc('await')} 다음 줄"],
        ["한 번에 몇 개", "하나 꺼내 실행하고 다시 확인해요", "빌 때까지 전부, 새로 선 것까지 실행해요"],
        ["화면 그리기와", "태스크와 태스크 사이에 그릴 수 있어요", "다 비울 때까지 그리지 못해요"],
        ["자바스크립트<br>12강에서 본 것", f"{mc('setTimeout(..., 0)')}이 아래 줄보다 늦은 것", f"{mc('then')}을 이어 순서를 맞춘 것, {mc('await')}"]]
o.append(table(96, 196, cols, rows, 26, attrs=rise(1), colors={1: TQ, 2: MQ}, rowh=110))
o.append(p(f"position:absolute;left:96px;top:{196 + 70 + 4 * 112 + 50}px;font-size:30px;font-weight:900;color:{INK}", "실행 순서를 맞히는 세 질문", rise(2)))
QS = [("1", "지금 스택에서 도는 동기 코드는 어디까지인가요?", STK), ("2", "그다음 마이크로태스크 큐에 선 것은요? (빌 때까지)", MQ), ("3", "그다음 태스크 큐 맨 앞은요? (하나만, 그리고 다시 2로)", TQ)]
for k, (n, t, c) in enumerate(QS):
    y = 196 + 70 + 4 * 112 + 110 + k * 66
    o.append(f'<div{rise(3 + k)}{DIM("q")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:56px;display:flex;flex-direction:row;align-items:center;gap:22px">'
             + p(f"width:44px;height:44px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:26px;font-weight:900;line-height:44px;text-align:center", n)
             + p(f"font-size:28px;color:{INK};white-space:nowrap", t) + '</div>')
W("m5", o, "두 대기열의 차이를 표로 모았어요. 태스크 큐에는 setTimeout 콜백, 클릭 같은 이벤트, 네트워크 응답 도착이 서고, 이벤트 루프는 한 번에 하나만 꺼내요. 마이크로태스크 큐에는 then, catch, finally에 넘긴 함수와 await 다음 줄이 서고, 빌 때까지 전부 실행해요. 그래서 화면은 태스크 사이에는 그릴 수 있지만 마이크로태스크를 비우는 동안에는 못 그려요. 실행 순서를 맞힐 때는 세 질문을 차례로 던지면 돼요. 지금 스택의 동기 코드가 어디까지인지, 그다음 마이크로태스크 큐에 무엇이 섰는지, 그다음 태스크 큐 맨 앞이 무엇인지예요. 태스크 하나가 끝나면 다시 두 번째 질문으로 돌아가요. 6파트의 연습 문제에서 이 세 질문을 써 봐요.")

# =====================================================================================================================
# Part 5: async and await
# =====================================================================================================================
o = [sec("a1")] + head(P5, "await는 함수를 둘로 나눠요: 앞부분은 지금, 뒷부분은 나중에")
eA = jsed("await", 96, 196, 850, 24)
eT = jsed("then", 974, 196, 850, 24)
o.append(eA.html()); o.append(eT.html())
o.append(sat_label(96, 196 + eA.h + 12, "async와 await", STK, size=24))
o.append(sat_label(974, 196 + eT.h + 12, "같은 일을 then으로", GRAY, size=24))
o.append(eA.tint(1, eA.find("2. load"), 1, BL, 0.30)); o.append(eT.tint(1, eT.find("2. load"), 1, BL, 0.30))
o.append(eA.tint(2, eA.find("4. await"), 1, MQ, 0.40)); o.append(eT.tint(2, eT.find("4. await"), 1, MQ, 0.40))
o.append(eA.boxw(2, eA.find("await wait"), "await", MQ)); o.append(eT.boxw(2, eT.find(".then"), "then", MQ))
tm = Term(96, 196 + max(eA.h, eT.h) + 64, 1728, out_lines("await"), 26, attrs=rise(3))
o.append(tm.html())
o.append(tag(96 + 22 + tw("4. await 다음", 26) + 30, tm.cy(4), "두 코드의 출력이 같아요", GR, 3, 26))
W("a1", o, "await는 함수를 await 앞부분과 뒷부분으로 나눠요. 앞부분은 지금 실행하고, 뒷부분은 기다리던 Promise가 다 되면 실행해요. 왼쪽은 자바스크립트 12강에서 배운 async와 await, 오른쪽은 같은 일을 then으로 적은 코드예요. 파란 줄이 앞부분, 보라 줄이 뒷부분이에요. 오른쪽에서 뒷부분은 then에 넘긴 함수 안에 들어가 있어요. 그래서 await 다음 줄은 then에 넘긴 함수처럼 마이크로태스크 큐에 서요. 실제로 둘 다 1, 2, 3, 4 순서로 같은 출력이 나와요. 엔진 안에서 똑같이 바뀌어 실행된다는 뜻은 아니지만, 순서를 생각할 때는 이렇게 바꿔 읽으면 맞아요. load 밖이 await 다음보다 먼저 찍히는 이유를 다음 장에서 스택으로 봐요." + RUN)

o = [sec("a2")] + head(P5, "await에서 함수는 스택을 떠났다가, 나중에 혼자 돌아와요")
ed = jsed("await", 96, 196, 900, 23, lines=code("await")[2:], start=3)
o.append(ed.html())
tm = Term(1040, 196, 784, out_lines("await"), 24, attrs=fade(7))
o.append(tm.html())
TY = 196 + max(ed.h, tm.h) + 30
tl = TL(96, TY, 225, 7, [("stk", "콜 스택", STK, 130, "stack"), ("tq", "태스크 큐", TQ, 62, "queue"), ("mq", "마이크로\n태스크 큐", MQ, 62, "queue"), ("out", "출력", INK, 50, "out")],
        labw=150, fs=21, heads=["0ms", "0ms", "0ms", "0ms", "1000ms", "1000ms", "1000ms"])
o.append(tl.frame())
o.append(tl.put(0, "stk", ["main.js"])); o.append(tl.put(0, "out", ["1. 시작"])); o.append(ed.lsp(1, ed.find("1. 시작"), bar=STK))
o.append(tl.put(1, "stk", ["main.js", "load"])); o.append(tl.put(1, "out", ["2. load 시작"])); o.append(ed.lsp(2, ed.find("2. load"), bar=STK))
o.append(tl.put(2, "stk", ["main.js", "load"])); o.append(ed.lsp(3, ed.find("await wait"), bar=MQ))
o.append(tl.put(3, "stk", ["main.js"])); o.append(tl.put(3, "out", ["3. load 밖"]))
o.append(p(f"position:absolute;left:{tl.cx(3)}px;top:{tl.ly['stk'][0] + 22}px;width:{tl.colw - 10}px;text-align:center;font-size:20px;font-weight:700;color:{MQ}", "load는 빠짐", fade(4))); o.append(ed.lsp(4, ed.find("3. load"), bar=STK))
o.append(p(f"position:absolute;left:{tl.cx(4)}px;top:{tl.ly['stk'][0] + 50}px;width:{tl.colw - 10}px;text-align:center;font-size:23px;font-weight:700;color:{GRAY}", "비었어요", fade(5)))
o.append(tl.put(4, "tq", ["타이머 콜백"])); o.append(lspot_off(5))
o.append(tl.put(5, "stk", ["타이머 콜백"], TQ)); o.append(tl.put(5, "mq", ["load 뒷부분"]))
o.append(tl.put(6, "stk", ["load 뒷부분"], MQ)); o.append(tl.put(6, "out", ["4. await 다음"])); o.append(ed.lsp(7, ed.find("4. await"), bar=MQ))
o.append(ring(8, tl.cx(6) + 24, tl.ly["stk"][0] + 130 - 8 - 21 * 1.75 - 6, tl.colw - 54, 21 * 1.75, STK, 5))
W("a2", o, "await를 만난 함수는 콜 스택에서 빠져나가고, 기다리던 일이 끝나면 혼자 다시 올라와요. main.js가 1. 시작을 찍고 load를 부르면 load 칸이 쌓여 2. load 시작을 찍어요. await wait(1000)에서 타이머를 맡기고, load는 뒷부분을 남겨 둔 채 스택에서 빠져요. 그래서 main.js로 돌아와 3. load 밖을 찍어요. 1초 뒤 타이머 콜백이 resolve를 부르면 load 뒷부분이 마이크로태스크 큐에 서고, 이어서 스택에 올라 4. await 다음을 찍어요. 마지막 칸을 보세요. load 뒷부분 아래에는 main.js가 없어요. 처음 load를 부른 곳은 이미 끝났어요. 그러면 뒷부분에서 난 오류는 어디로 갈까요? 다음 두 장에서 봐요." + RUN + FLOW + " 코드는 3번째 줄부터 보여 줘요. 1번째 줄은 앞 장의 wait 함수예요.")

so = out_lines("stack")
to = out_lines("try-outside")
o = [sec("a3")] + head(P5, "돌아온 함수 밑에는 처음 부른 곳이 없어요")
LT = [l for l in so if plain(l).strip().startswith(("Error", "at ")) and "node:internal" not in l]
RT = [l for l in to if plain(l).strip().startswith(("Error", "at "))]
tl_ = Term(96, 196, 860, LT, 21, cmd="node main.js   # 2파트의 오류", attrs=rise(1))
tr_ = Term(1000, 196, 824, RT, 21, cmd="node main.js   # 1파트의 try 밖", attrs=rise(2))
o.append(tl_.html()); o.append(tr_.html())
SY_ = 196 + max(tl_.h, tr_.h) + 40
for k, t in enumerate(["makeCoffee", "order", "main.js"]):
    o.append(chipbox(140, SY_ + k * 84, 520, 68, t, STK, soft(STK, 0.14), 26, rise(1)))
o.append(chipbox(1044, SY_, 520, 68, "loadMenus 뒷부분", MQ, soft(MQ, 0.12), 26, rise(2), mono=False))
o.append(f'<div{fade(3)} style="position:absolute;left:1044px;top:{SY_ + 84}px;width:520px;height:152px;box-sizing:border-box;border-radius:12px;border:3px dashed #C9C4BA;display:flex;align-items:center;justify-content:center">'
         + p(f"font-size:26px;font-weight:700;color:{GRAY};text-align:center;line-height:1.4", "main.js와 try는<br>이미 끝났어요") + '</div>')
o.append(rule(96, SY_ + 270, 1728, "await 다음 줄은 마이크로태스크로 새로 시작해서, 처음 부른 곳이 콜 스택에 남아 있지 않아요", MQ, rise(4), 30))
W("a3", o, "실제 오류의 at 줄을 나란히 놓으면 돌아온 함수 밑에 아무도 없다는 게 보여요. 왼쪽은 2파트의 오류예요. makeCoffee 아래 order, 그 아래 main.js(Object.<anonymous>)까지 세 칸이 적혀 있어요. 오른쪽은 1파트의 try 밖 코드를 Node로 실행한 오류예요. at 줄이 loadMenus 하나뿐이에요. throw가 일어난 때는 await 다음 줄을 실행할 때라서, 콜 스택에는 마이크로태스크로 올라온 loadMenus 뒷부분만 있었어요. 다른 async 함수가 await로 loadMenus를 불렀다면 at async로 시작하는 줄이 하나 더 붙어요. 그 줄은 스택에 있던 칸이 아니라 await로 기다리던 함수예요. loadMenus를 부른 main.js와 그 try 블록은 0.5초 전에 이미 끝났어요. 보통 함수라면 아래 칸으로 내려가며 catch를 찾지만, async 함수에서 난 오류는 앞서 돌려준 Promise로 가요. 다음 장에서 봐요." + RUN + " 두 출력에서 Error 줄과 at 줄만 옮겼고, 회색 Node 안쪽 줄은 뺐어요.")

o = [sec("a4")] + head(P5, "await 없이 부르면 밖의 try는 catch를 못 해요")
ed = jsed("try-outside", 96, 196, 680, 20, lines=code("try-outside")[2:], start=3)
o.append(ed.html())
tl = TL(816, 196, 146, 6, [("stk", "콜 스택", STK, 150, "stack"), ("mq", "마이크로\n태스크 큐", MQ, 62, "queue"), ("out", "출력", INK, 90, "out")],
        labw=128, fs=17, heads=["0ms", "0ms", "0ms", "0ms", "500ms", "500ms"])
o.append(tl.frame())


def try_ring(c, order):
    yy, h = tl.ly["stk"][0], tl.ly["stk"][1]
    return outline(order, tl.cx(c) - 2, yy + h - 8 - 17 * 1.75 - 12, tl.colw - 6, 17 * 1.75 + 8, GR, 3, 12, dash=True)


o.append(tl.put(0, "stk", ["main.js", "loadMenus"])); o.append(try_ring(0, 1)); o.append(ed.lsp(1, ed.find("loadMenus();"), bar=STK))
o.append(tl.put(1, "stk", ["main.js"])); o.append(try_ring(1, 2)); o.append(tl.put(1, "out", ["1. try 끝"])); o.append(ed.lsp(2, ed.find("1. try"), bar=STK))
o.append(tl.put(2, "stk", ["main.js"])); o.append(tl.put(2, "out", ["2. 다음 줄"])); o.append(ed.lsp(3, ed.find("2. 다음"), bar=STK))
o.append(p(f"position:absolute;left:{tl.cx(3)}px;top:{tl.ly['stk'][0] + 60}px;width:{tl.colw - 10}px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", "비었어요", fade(4)))
o.append(tl.put(3, "mq", ["뒷부분"])); o.append(lspot_off(4))
o.append(tl.put(4, "stk", ["뒷부분"], MQ)); o.append(ed.lsp(5, ed.find("throw"), bar=ERR))
o.append(tl.put(5, "out", ["Uncaught", "(in promise)"], tcolor=ERR)); o.append(lspot_off(6))
o.append(chipbox(tl.cx(5) + 4, tl.ly["stk"][0] + 150 - 8 - 17 * 1.75 - 6, tl.colw - 14, 17 * 1.75, "거부된 Promise", ERR, "#FCEBEB", 16, fade(6), mono=False))
o.append(p(f"position:absolute;left:816px;top:{196 + tl.h + 16}px;font-size:22px;color:{GR};white-space:nowrap", "초록 점선 = try 블록 안을 실행 중", fade(1)))
o.append(rule(816, 196 + tl.h + 70, 1008, "async 함수는 오류를 던지지 않고, 거부된 Promise로 돌려줘요", ERR, rise(7), 30,
              "await가 없으면 try는 그 Promise를 기다리지 않고 끝나요"))
# the same call with the await line gone: the try is still running, and the catch is still not called
tf = out_lines("throw-first")
o.append(sat_label(96, 700, "await 줄을 지우고 바로 throw해도 못 잡아요", ERR, fade(8), 24))
e2 = jsed("throw-first", 96, 744, 680, 20, lines=code("throw-first")[:3], attrs=rise(8))
o.append(e2.html())
t2 = Term(816, 800, 1008, tf[:2] + [l for l in tf if plain(l).strip().startswith(("Error", "at loadMenus", "at Object.<anonymous>"))], 18, attrs=rise(8), lh=1.45)
o.append(t2.html())
o.append(tag(816 + 22 + tw(plain(t2.lines[-1][0]), 18) + 14, t2.cy(5), "main.js가 아직 스택에 있어요", "#E7A64C", 8, 19))
W("a4", o, "await 없이 부르면 밖의 try는 async 함수의 오류를 잡지 못해요. 한 칸씩 볼게요. try 안에서 loadMenus를 부르면 초록 점선, 곧 try 블록 안에서 main.js가 실행 중이에요. loadMenus는 await에서 타이머를 맡기고 스택을 떠나요. 이때 try가 돌려받은 것은 Promise예요. 오류는 아직 없으니 1. try 끝까지 찍고 try 블록이 끝나요. 2. 다음 줄을 찍으면 main.js도 끝나요. 0.5초 뒤 loadMenus 뒷부분이 마이크로태스크로 올라와 throw를 해요. async 함수는 안에서 난 오류를 부른 곳으로 던지지 않아요. 앞서 돌려준 Promise를 rejected로 만들어요. 그 Promise에 catch를 붙인 곳이 없으니 브라우저는 Uncaught (in promise)를 찍고, Node는 프로그램을 멈춰요. try가 먼저 끝나서 못 잡는 걸까요? 왼쪽 아래처럼 await 줄을 지우고 바로 throw해 보면 알 수 있어요. at 줄에 main.js를 뜻하는 Object.<anonymous>가 있으니, try가 아직 실행 중일 때 난 오류예요. 그래도 1. try 끝이 찍히고 catch는 불리지 않아요. 언제 났든 오류는 Promise에 담겨요. React 14강에서 막혔던 장면도 이렇게 일어났어요." + BROWSER + FLOW + " 코드는 3번째 줄부터 보여 줘요. 아래쪽 출력은 Node.js v26.14.0에서 실행했고, Error 줄과 at 줄 두 개만 옮겼어요.")

ti = out_lines("try-inside")
dc = out_lines("dot-catch")
o = [sec("a5")] + head(P5, "고치는 세 가지: 안에서 잡거나, await로 부르거나, .catch를 붙여요")
CW = 560
cols_ = [("함수 안에 try", code("try-inside")[2:13], 3, ti, True, "잡아요"),
         ("부르는 쪽에서 await", code("await-caller")[7:], 8, out_lines("await-caller"), True, "잡아요"),
         (".catch 붙이기", code("dot-catch")[2:11], 3, dc, True, "잡아요")]
for k, (ttl, ls, st, outl, ok, vd) in enumerate(cols_):
    x = 96 + k * (CW + 24)
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:28px;font-weight:900;color:{GR if ok else ERR}", e(ttl), rise(k + 1)))
    eK = Ed(x, 246, CW, ls, fname="main.js", fs=19, start=st, path="js-basics", h=412, min_fs=19, attrs=rise(k + 1))
    o.append(eK.html())
    if k == 0:
        o.append(eK.tint(k + 1, eK.find("try {"), 6, GR, 0.18))
    if k == 1:
        o.append(eK.boxw(k + 1, eK.find("await loadMenus"), "await", GR))
    if k == 2:
        o.append(eK.boxw(k + 1, eK.find(".catch"), ".catch", GR))
    tK = Term(x, 678, CW, outl, 20, attrs=rise(k + 1))
    o.append(tK.html())
    o.append(verdict(x, 896, CW, vd, ok, rise(k + 1)))
W("a5", o, "고치는 법은 세 가지예요. 왼쪽은 try와 catch를 async 함수 안, await 둘레로 옮겨요. await가 함수를 try 블록 한가운데서 나누기 때문에, 뒷부분도 try 안으로 돌아와요. 그때 난 오류를 그 try의 catch가 받아요. 가운데는 try를 밖에 그대로 두고 부르는 쪽에서 await를 붙여요. await는 기다리던 Promise가 rejected가 되면 그 자리에서 오류를 던져요. 그래서 start의 try가 받아요. await를 쓰려면 부르는 쪽도 async 함수여야 해서 start를 만들었어요. 1번째부터 7번째 줄은 앞 장과 같아요. 오른쪽은 함수가 돌려준 Promise에 catch를 붙여요. Promise가 rejected가 되면 넘긴 함수를 마이크로태스크로 불러요. React 14강의 MenuList는 왼쪽 모양이에요. loadMenus 안에서 await fetch를 try로 감싸고, catch에서 setError를, finally에서 setLoading(false)를 불렀어요." + RUN + " 가운데 코드는 Node.js v26.14.0에서 실행했어요.")

o = [sec("a6")] + head(P5, "useEffect에 async 함수를 바로 넣지 않는 이유")
BAD = ["useEffect(async () => {", '  const res = await fetch("/api/menus.json");', "  setMenus(await res.json());", "}, []);"]
GOOD = ["useEffect(() => {", "  async function loadMenus() {", "    try {", '      const res = await fetch("/api/menus.json");', "      setMenus(await res.json());",
        "    } catch (err) {", '      setError("메뉴를 불러오지 못했어요");', "    }", "  }", "  loadMenus();", "}, []);"]
eB = tsx_ed(BAD, 96, 196, 850, fs=24)
eG = tsx_ed(GOOD, 974, 196, 850, fs=24, attrs=rise(4))
o.append(eB.html()); o.append(eG.html())
o.append(eB.boxw(1, 0, "async", ERR))
yB = 196 + eB.h + 30
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:{yB}px;width:850px;box-sizing:border-box;padding:22px 28px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "useEffect는 할 일이 돌려준 값을 <b style='color:" + STK + "'>정리 함수</b>로 받아 두었다가 나중에 불러요. React 9강의 clearInterval 자리예요")
         + p(f"margin-top:12px;font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "async 함수는 늘 <b style='color:" + MQ + "'>Promise</b>를 돌려줘요. 정리 함수 자리에 Promise가 들어가요") + '</div>')
o.append(hover(96, yB + 260, 850, "Argument of type '() => Promise<void>' is not assignable\nto parameter of type 'EffectCallback'.", "ts(2345) · React 14강에서 본 메시지", 3, 20))
o.append(sat_label(974, 196 + eG.h + 12, "React 14강의 모양: 안에서 만들고 바로 불러요", GR, fade(4), 24))
W("a6", o, "React의 useEffect에 async 함수를 바로 넘기지 않는 이유도 같은 그림에서 나와요. React 9강에서 useEffect의 할 일이 함수를 돌려주면, React는 그 함수를 정리 함수로 받아 두었다가 다음 실행 전이나 화면에서 빠질 때 부른다고 배웠어요. 그런데 async 함수는 무엇을 return하든 늘 Promise를 돌려줘요. 그러면 정리 함수 자리에 Promise가 들어가요. 그래서 TypeScript가 React 14강에서 본 EffectCallback 오류를 내요. 오른쪽처럼 할 일은 보통 함수로 두고, 그 안에서 async 함수를 만들어 바로 불러요. 이때 5파트에서 본 대로 try와 catch는 loadMenus 안, await 둘레에 둬요. 오른쪽 코드는 React 14강의 MenuList를 줄여서 옮겼어요.")

# =====================================================================================================================
# Part 6: traps and real situations
# =====================================================================================================================
nh = nums("heavy")
o = [sec("x1")] + head(P6, "async를 붙여도 무거운 계산은 그대로 막아요")
ed = jsed("heavy", 96, 196, 1100, 26)
o.append(ed.html())
tm = Term(1250, 196, 574, out_lines("heavy"), 26, attrs=rise(2))
o.append(tm.html())
o.append(ed.lsp(1, ed.find("while"), bar=ERR))
o.append(box(2, 1250 + 22 - 4, tm.ly(1), tw(plain(out_lines("heavy")[0]), 26) + 8, 39, ERR, 4, 8))
yy = 196 + ed.h + 50
o.append(lspot_off(3))
cols = [("오해", 760), ("실제", 968)]
rows = [[f"{mc('async')}를 붙이면 따로 실행돼요", f"첫 {mc('await')}을 만날 때까지는 지금 스택에서 그대로 실행해요"],
        [f"{mc('await')}이 계산을 빠르게 해요", f"{mc('await')}은 기다리는 동안 스택을 비켜 줄 뿐, 계산은 같은 엔진이 해요"],
        ["Promise로 감싸면 화면이 안 멈춰요", "엔진이 하나라 계산하는 동안은 화면도 클릭도 멈춰요"]]
o.append(table(96, yy, cols, rows, 25, attrs=rise(3), colors={0: ERR, 1: GR}))
W("x1", o, "async를 붙여도 계산이 다른 곳에서 따로 돌지는 않아요. heavy는 async 함수지만 안에 await이 없어서, 부르면 2초 동안 지금 스택에서 반복을 돌아요. 그래서 heavy 밖은 2000ms에야 찍혀요. 100ms 타이머도 계산이 끝난 뒤에 실행돼요. 계산 끝이 타이머보다 먼저인 건 then이 마이크로태스크라서예요. async와 await는 기다리는 일, 곧 타이머나 네트워크를 기다리는 동안 스택을 비켜 주는 문법이에요. 오래 걸리는 계산 자체를 빠르게 하거나 뒤로 보내 주지는 않아요. 계산이 정말 무거우면 잘게 나누거나 서버에서 하고, 브라우저에는 Web Worker라는 별도 실행기도 있어요. Web Worker는 이 번외에서 이름만 소개해요." + RUN)

pr = out_lines("practice")
o = [sec("r1")] + head(P6, "연습: 세 질문으로 출력 순서를 맞혀 봐요")
ed = jsed("practice", 96, 196, 820, 26)
o.append(ed.html())
ANS = [("B1", "1", "brew를 부르면 첫 await 전까지는 지금 실행", STK, ed.find("B1")),
       ("S", "1", "main.js의 마지막 동기 줄", STK, ed.find('"S"')),
       ("B2", "2", "await 다음 줄이 먼저 줄을 섰어요", MQ, ed.find("B2")),
       ("P", "2", "then은 brew를 부른 뒤에 줄을 섰어요", MQ, ed.find('"P"')),
       ("T", "3", "타이머는 태스크라 맨 끝", TQ, ed.find('"T"'))]
for k, (t, q, why_, c, li) in enumerate(ANS):
    y = 196 + k * 118
    o.append(f'<div{rise(k + 1)}{DIM("ans")} style="position:absolute;left:980px;top:{y}px;width:844px;height:100px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:22px;padding:0 24px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"width:80px;flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{c}", t)
             + p(f"width:40px;height:40px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:24px;font-weight:900;line-height:40px;text-align:center", q)
             + p(f"flex:1;font-size:25px;line-height:1.35;color:{INK}", why_) + '</div>')
    o.append(ed.lsp(k + 1, li, bar=c))
o.append(lspot_off(6))
tm = Term(96, 196 + ed.h + 30, 820, pr, 24, attrs=rise(6))
o.append(tm.html())
o.append(p(f"position:absolute;left:980px;top:{196 + 5 * 118 + 16}px;width:844px;font-size:22px;color:{SUB}", "동그라미 숫자는 4파트 끝의 세 질문 (1 동기, 2 마이크로태스크, 3 태스크)", fade(1)))
W("r1", o, "4파트의 세 질문으로 처음 보는 코드의 순서를 맞혀 봐요. 첫 질문, 지금 스택의 동기 코드예요. setTimeout은 맡기기만 하고, brew를 부르면 첫 await 전까지 실행해서 B1이 찍혀요. 이어서 then을 줄 세우고 마지막 줄에서 S를 찍어요. 두 번째 질문, 마이크로태스크 큐예요. brew의 await 다음 줄이 then보다 먼저 줄을 섰으니 B2, 그다음 P예요. 세 번째 질문, 태스크 큐예요. 타이머 콜백 T가 마지막이에요. 실제 출력도 B1, S, B2, P, T예요. 순서가 헷갈리는 코드를 만나면 이렇게 줄 선 차례를 적어 보면 돼요. 다만 실제 앱에서는 이런 순서에 기대는 코드를 짜지 않는 게 좋아요. 순서가 중요하면 await로 분명하게 이어요." + RUN)

o = [sec("r2")] + head(P6, "카페 앱의 다시 시도 버튼 한 번이 지나가는 길")
tl = TL(96, 196, 262, 6, [("stk", "콜 스택", STK, 120, "stack"), ("host", "맡아 주는 곳", HOST, 66, "queue"), ("q", "줄 서는 곳", TQ, 66, "queue"), ("paint", "화면", PAINT, 66, "out")],
        labw=150, fs=20, heads=["클릭", "다시 그리기", "effect", "기다림", "응답 도착", "다시 그리기"])
o.append(tl.frame())
o.append(tl.put(0, "q", ["클릭 (태스크)"], TQ)); o.append(tl.put(0, "stk", ["onClick"]))
o.append(tl.put(1, "stk", ["MenuList"]))
o.append(tl.put(2, "stk", ["effect", "loadMenus"])); o.append(tl.put(2, "host", ["fetch 요청"]))
o.append(p(f"position:absolute;left:{tl.cx(3)}px;top:{tl.ly['stk'][0] + 44}px;width:{tl.colw - 10}px;text-align:center;font-size:22px;font-weight:700;line-height:1.4;color:{GRAY}", "비었어요<br>다른 클릭도 받아요", fade(4)))
o.append(tl.put(3, "host", ["답 기다림"])); o.append(tl.put(3, "paint", ["불러오는 중"], tcolor=PAINT))
o.append(tl.put(4, "q", ["loadMenus 뒷부분"], MQ)); o.append(tl.put(4, "stk", ["loadMenus 뒷부분"], MQ))
o.append(tl.put(5, "stk", ["MenuList"])); o.append(tl.put(5, "paint", ["메뉴판"], tcolor=PAINT))
o.append(rule(96, 196 + tl.h + 40, 1728, "React 앱도 이벤트 루프 위에서 돌아요. 기다리는 동안 스택이 비어 있어서 화면이 멈추지 않아요", LOOP, rise(7), 30,
              "setTryCount, setMenus처럼 state를 바꾸면 React가 컴포넌트 함수를 다시 불러 그려요(React 9강)"))
W("r2", o, "React 14강의 카페 앱에서 다시 시도 버튼을 한 번 누르면 이 길을 지나가요. 클릭은 태스크로 줄을 서고, 스택에 올라 onClick이 tryCount를 하나 올려요. state가 바뀌었으니 React가 MenuList 함수를 다시 불러요. React는 화면의 HTML을 고친 다음에 useEffect의 할 일을 실행해요. 거기서 부른 loadMenus가 setLoading(true)를 불러 불러오는 중이 보이게 하고, fetch를 맡긴 뒤 await에서 스택을 떠나요. 답을 기다리는 동안 스택은 비어 있어서 다른 클릭도 받고 화면도 그릴 수 있어요. 응답이 도착하면 loadMenus 뒷부분이 마이크로태스크로 돌아와 setMenus와 setLoading(false)를 불러요. React가 다시 그리면 메뉴판이 나와요. 이 그림은 흐름을 보여 주려고 줄였어요. React가 다시 그리는 정확한 때와 res.json()의 기다림은 생략했어요.")

o = [sec("recap")] + head("정리", "이런 질문이 생기면 이 그림을 떠올려요", INK)
cols = [("이런 질문", 700), ("떠올릴 그림", 1028)]
rows = [["setTimeout 0이 왜 아래 줄보다 늦나요?", f"<b style='color:{TQ}'>태스크 큐</b>: 지금 코드가 다 끝나 스택이 비어야 하나씩 올라와요"],
        ["then이 왜 setTimeout보다 먼저인가요?", f"<b style='color:{MQ}'>마이크로태스크 큐</b>: 스택이 비면 먼저, 빌 때까지 전부 실행해요"],
        ["화면과 버튼이 왜 멈췄나요?", f"<b style='color:{STK}'>콜 스택</b>: 한 함수가 오래 붙잡으면 다른 일과 화면 그리기가 기다려요"],
        ["오류의 at 줄은 무엇인가요?", f"<b style='color:{STK}'>콜 스택</b>: 오류가 난 순간 쌓여 있던 칸, 위에서부터 읽어요"],
        ["try가 왜 catch를 못 했나요?", f"<b style='color:{MQ}'>Promise</b>: async 함수의 오류는 던져지지 않고 여기 담겨요. await로 기다려야 try가 받아요"],
        ["useEffect에 async를 왜 안 넣나요?", f"<b style='color:{MQ}'>Promise</b>: async는 늘 Promise를 돌려주는데, 그 자리는 정리 함수 자리예요"]]
o.append(table(96, 196, cols, rows, 25, attrs=rise(1), rowh=96))
W("recap", o, "오늘 본 내용을 질문과 그림으로 모았어요. setTimeout 0이 늦는 건 태스크 큐 때문이고, then이 먼저인 건 마이크로태스크 큐가 먼저 비워지기 때문이에요. 화면과 버튼이 멈추는 건 콜 스택이 하나뿐이라서예요. 오류의 at 줄은 그 순간의 콜 스택이에요. 밖의 try가 catch를 못 한 건 async 함수가 오류를 던지지 않고 거부된 Promise로 돌려줬기 때문이에요. await로 기다리면 그 자리에서 오류가 던져져 try가 받아요. useEffect에 async를 바로 넣지 않는 건 async 함수가 늘 Promise를 돌려주기 때문이에요. 백엔드 수업에서 Node.js 서버를 만들 때도 같은 이벤트 루프 위에서 요청을 받아요. 더 깊이 보고 싶으면 MDN의 이벤트 루프 문서와 Node.js 공식 문서의 이벤트 루프 설명을 찾아보세요.")
# =====================================================================================================================
# order and toc
# =====================================================================================================================
PARTS = [("Lightbulb", INK, "왜 필요한가", "why", "big"), ("Archive", STK, "콜 스택", "s1", "s4"), ("Clock", LOOP, "이벤트 루프와 태스크 큐", "l1", "l4"),
         ("Activity", MQ, "마이크로태스크와 Promise", "m1", "m5"), ("Play", OR, "async와 await가 하는 일", "a1", "a6"), ("Warning", RED, "함정과 실제 상황", "x1", "r2")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (_, _, h, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why", "why2", "why3", "big", "s1", "s2", "s3", "s4", "l1", "l2", "l3", "l4", "m1", "m2", "m3", "m4", "m5",
        "a1", "a2", "a3", "a4", "a5", "a6", "x1", "r1", "r2", "recap"]
want = [w for w in want if w in ORDER]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
SECTIONS = {k: v for k, v in SECTIONS.items() if v["start"] in ORDER}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:36px;font-weight:700;color:{INK};white-space:nowrap">{e(h)}</p><p style="font-size:28px;color:{GRAY};white-space:nowrap">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("recap", 0)}쪽은 질문마다 떠올릴 그림을 모은 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 세 가지 수수께끼와 런타임 그림 한 장이에요. 2파트는 함수가 쌓이는 콜 스택과, 오류와 catch가 스택을 따라 움직이는 모습이에요. 3파트는 기다리는 일을 맡아 주는 브라우저와 Node, 다 된 함수가 줄을 서는 태스크 큐, 하나씩 올려 주는 이벤트 루프예요. 4파트는 Promise의 then이 서는 마이크로태스크 큐예요. 5파트는 async와 await가 함수를 어떻게 나누는지, 그래서 React 14강의 try가 왜 catch를 못 했는지 봐요. 6파트는 자주 하는 오해와 연습 문제, 카페 앱의 버튼 한 번이 지나가는 길이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T12:00:00Z"}, "lists": "js", "title": "JavaScript 런타임과 비동기의 원리", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
