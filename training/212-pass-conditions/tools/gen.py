"""Generates every slide of "요구사항을 통과 조건으로 바꾸기" (AI 에이전트 실무 3강) and slides/deck.json.

Story: the admin wants "실수 없이 친절하게", and nobody can check that sentence. Part 1 shows why (no input, no expected
output) and three people reading one sentence three ways. Part 2 finds the boundary (30 and 31), fills the four parts of one
condition, asks the order staff again when nobody has decided, and ends with five conditions. Part 3 moves them into pytest:
the code that got 23 of 24 in lesson 2 fails two of eight, because none of the 36 messages had those two cases. Two edits
make it green, and one edit on purpose shows that the test really watches the boundary. Part 4 writes the rest of the
contract: a goal with a denominator, what we do not do, when to stop. Part 5 is a hole the conditions did not name (a past
day) and how to hand the contract and the tests to a coding agent.

Real output: tools/gen_outputs.py on 2027-01-02, Python 3.13.18 and pytest 9.2.0 (tools/out/212-01..03), and the manager's
answers from Ollama 0.40.25 (212-04). Code is read from src/ and start/ by line number, the filled contract from
example/contract.md, and the 36 messages from start/messages.py. The count of each message (QTY) was read by a person.
Two results are not in tools/out and were run by hand with the lesson's files on 2027-01-03: decide(make(day="5일"), TODAY)
gives ("접수", ""), and the tests without the 30 case all pass (7 passed) with >= put back.
Made-up examples (the three readers, the 20 squares, the prompt to the agent) say so in the notes.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: a number line, one form, one terminal, one dot chart, one sheet of paper
2. labels sit on the thing they explain, on the same x as the number they talk about
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on lessons 1~4: customer text orange, model teal, what code decides blue, people purple, pass green,
   wrong red, conditions magenta. The three verdicts: 접수 green, 되묻기 orange, 사람 purple
5. a comparison changes one thing (up to 30 / from 30, before / after two edits, with / without the 30 case)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "요구사항을 통과 조건으로 바꾸기", subject="AI 에이전트 실무", n=3, created="2026-12-28T06:00:00Z")
CUST, MODEL, CODE, HUMAN, OK, ERR, COND = OR, TEAL, BL, PUR, GR, RED, MAG
VERDICT = {"접수": OK, "되묻기": CUST, "사람": HUMAN}


def lines(path, a=None, b=None):
    """Lines a..b (1-based, inclusive) of a file of this lesson, exactly as in the file."""
    with open(os.path.join(HERE, "..", path), encoding="utf-8") as f:
        ls = f.read().rstrip("\n").split("\n")
    return ls[(a or 1) - 1:b]


def src(path, a, b):
    return "\n".join(lines(path, a, b))


OUT = {k: read_out(HERE, "212-0" + k).split("\n") for k in "1234"}


def T(x, y, text, size=30, color=INK, w=None, align="left", weight=700, mono=False, attrs="", lh=1.4):
    """One text. w=None keeps it on one line. text may hold HTML."""
    ws = f"width:{w}px;word-break:keep-all;text-align:{align};" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:{weight};"
             f"line-height:{lh};color:{color}", text, attrs)


def rgba(c, a):
    c = c.lstrip("#")
    return f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"


def plate(x, y, w, h, bg, border=None, r=12, attrs="", inner="", bw=3, dash=False):
    """A filled box; inner is centered."""
    bd = f"border:{bw}px {'dashed' if dash else 'solid'} {border};" if border else ""
    return (f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:{r}px;'
            f'background:{bg};{bd}display:flex;flex-direction:column;align-items:center;justify-content:center">{inner}</div>')


def cell(text, size, color, mono=False):
    return p(f"font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.3;color:{color};white-space:nowrap;text-align:center", text)


def verdict(x, y, name, w=150, h=64, fs=32, attrs="", solid=True, color=None):
    """접수, 되묻기, 사람 always look the same."""
    c = color or VERDICT[name]
    return plate(x, y, w, h, c if solid else "#FFFFFF", c, 12, attrs, cell(name, fs, "#FFFFFF" if solid else c))


def span(text, color):
    return f'<span style="color:{color};font-weight:700">{text}</span>'


def words(text):
    """Color the verdict names inside a sentence of the contract."""
    return re.sub("접수|되묻기|사람", lambda m: span(m[0], VERDICT[m[0]]), e(text))


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [T(1130, 236, f'<span{MARK(1)} style="color:#8A93A6;text-decoration:line-through">실수 없이 친절하게</span>', 44, "#8A93A6"),
       arrow(1290, 330, 1290, 404, "#8A93A6", 2, 5, 18)]
for k, (q, v, c) in enumerate((("30개", "접수", OK), ("31개", "사람", HUMAN))):
    y = 440 + k * 200
    art.append(T(1130, y, q, 84, "#F6F5F1", attrs=rise(2 + k), lh=1.2))
    art.append(arrow(1370, y + 52, 1470, y + 52, "#BFC6D4", 2 + k, 5, 18))
    art.append(plate(1500, y - 2, 220, 108, c, None, 16, rise(2 + k), cell(v, 52, "#FFFFFF")))
art.append(f'<div{fade(3)} style="position:absolute;left:1130px;top:586px;width:590px;height:0;border-top:4px dashed {lt(COND)}"></div>')
d.cover(["요구사항을", "통과 조건으로"], ["넣을 주문과 나와야 할 판정을 적고,", "테스트로 옮겨 확인해요"], art,
        "관리자는 단체 주문을 실수 없이 친절하게 접수해 달라고 해요. 이 말만으로는 다 만들었는지 확인할 수 없어요. 오른쪽처럼 30개는 접수, 31개는 사람이라고 적으면 주문을 넣어 보고 바로 알 수 있어요. 이런 조건 다섯 개를 pytest로 옮기면, 2강에서 연습 글 24개 가운데 23개를 맞힌 코드에서 잘못 두 개가 나와요. 마지막에는 할 일, 하지 않을 일, 멈출 때를 실행 계약 한 장에 적어요. 오늘 쓰는 테스트는 모델을 호출하지 않아서 1초 안에 끝나요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
E1 = "1. 들어가기"
o = d.page("vague", E1, "\"실수 없이 친절하게\"만으로는 끝났는지 확인할 수 없어요")
CX = [(96, 560), (700, 520), (1264, 560)]
for (x, w), h in zip(CX, ("들은 말", "넣어 볼 주문", "나와야 할 판정")):
    o.append(T(x, 206, h, 28, SUB))
ROWS = [("실수 없이", None, None), ("친절하게", None, None), ("30개까지는 접수", "스프링노트 30개", "접수")]
for k, (say, put, get) in enumerate(ROWS):
    y = 264 + k * 200 + (40 if k == 2 else 0)
    c = GRAY if put is None else COND
    o.append(T(96, y + 46, say, 60, HUMAN if put is None else COND, attrs=rise(1 if put is None else 3), lh=1.2))
    for (x, w), v in zip(CX[1:], (put, get)):
        if v is None:
            o.append(plate(x, y, w, 160, "#FFFFFF", "#C9CED8", 16, fade(2), cell("?", 72, "#A3A9B5"), 4, True))
        else:
            o.append(plate(x, y, w, 160, "#FFFFFF" if v != "접수" else OK, CUST if v != "접수" else OK, 16, rise(3) + DELAY(120),
                           cell(v, 56, CUST if v != "접수" else "#FFFFFF"), 4))
o.append(f'<div{fade(3)} style="position:absolute;left:96px;top:660px;width:1728px;height:0;border-top:2px solid {LINE}"></div>')
o.append(caption(888, "물음표 자리를 모두 채울 수 있어야 만든 사람과 맡긴 사람이 같은 결과를 확인해요.", 3))
d.save("vague", o, "관리자는 단체 주문을 실수 없이 친절하게 접수해 달라고 했어요. 무엇을 바라는지는 알겠는데, 다 만들었는지 확인할 방법이 없어요. 어떤 주문을 넣어 보고 무엇이 나와야 하는지 정해져 있지 않아서, 만든 사람은 끝났다고 하고 맡긴 사람은 아직이라고 할 수 있어요. 맨 아래 줄은 1강에서 담당자에게 들은 말이에요. 스프링노트 30개를 넣어서 접수가 나오면 맞으니 누가 확인해도 결과가 같아요. 오늘은 위의 두 줄 같은 말을 맨 아래 줄처럼 바꿔요. 이 강의의 테스트 화면은 파이썬 3.13과 pytest 9.2.0으로 실제로 실행한 결과예요.", part=("p1", "들어가기"))

o = d.page("three_ways", E1, "\"많은 주문은 여쭤봐 주세요\"를 세 사람이 다르게 이해해요")
X0, SC = 520, 16.0


def qx(n):
    return X0 + n * SC


o.append(T(96, 206, "주문 개수", 26, SUB))
for n in range(0, 61, 10):
    o.append(T(qx(n) - 50, 204, str(n), 28, SUB, 100, "center", mono=True))
READ = [("담당자", "30개가 넘으면", 30, "여쭤봐요", HUMAN), ("새로 온 직원", "20개만 넘어도", 20, "여쭤봐요", HUMAN), ("개발자", "50개쯤부터", 50, "혼자 접수", ERR)]
for k, (who, how, n, res, rc) in enumerate(READ):
    y = 276 + k * 178
    o.append(T(96, y + 4, who, 38, INK, attrs=fade(1)))
    o.append(T(96, y + 62, how, 30, SUB, attrs=fade(1), weight=400))
    o.append(plate(qx(0), y, n * SC, 120, rgba(OK, 0.16), None, 0, WIPE(1)))
    o.append(plate(qx(n), y, (60 - n) * SC, 120, rgba(HUMAN, 0.20), None, 0, WIPE(1)))
    o.append(T(qx(0) + 24, y + 40, "혼자 정해요", 28, OK, attrs=fade(1)))
    o.append(T(qx(60) - 224, y + 40, "여쭤봐요", 28, HUMAN, 200, "right", attrs=fade(1)))
    o.append(T(1560, y + 30, res, 44, rc, attrs=fade(3 if k == 2 else 2)))
o.append(f'<div{fade(2)} style="position:absolute;left:{qx(40) - 3:.0f}px;top:262px;width:6px;height:520px;background:{CUST}"></div>')
o.append(plate(qx(40) - 130, 782, 260, 66, CUST, None, 12, fade(2), cell("40개 주문", 34, "#FFFFFF")))
o.append(T(1560, 204, "40개가 오면", 28, CUST, attrs=fade(2)))
o.append(caption(888, "같은 말을 들었는데, 개발자가 만든 프로그램만 관리자께 묻지 않고 접수해요.", 3))
d.save("three_ways", o, "많은 주문은 여쭤봐 주세요라는 말을 세 사람이 들었어요. 담당자는 30개가 넘는 주문으로 이해했어요. 새로 온 직원은 20개만 넘어도 물어봐요. 개발자는 50개쯤은 돼야 많다고 생각했어요. 40개 주문이 오면 앞의 두 사람은 관리자께 여쭤보는데, 개발자가 만든 프로그램은 묻지 않고 접수해요. 몇 개부터 많은지 아무도 말하지 않아서 생긴 차이예요. 담당자의 30개는 1강에서 들은 값이고, 직원의 20개와 개발자의 50개는 그림을 그리려고 지은 예예요.")

o = d.page("big", E1, "들은 말을 조건, 테스트, 실행 계약으로 옮겨요")
STEP = [("말", HUMAN, "\"많은 주문은 여쭤봐 주세요\"", False, "", ""),
        ("조건", COND, "30개까지는 접수, 31개부터는 사람", False, "2파트", "담당자에게 묻고 고쳐요"),
        ("테스트", CODE, '(29, "접수"), (30, "접수"), (31, "사람")', True, "3파트", "pytest로 옮겨요"),
        ("계약", INK, "조건에 목표, 하지 않을 일, 멈출 때를 더한 한 장", False, "4파트", "한 장에 모아 적어요")]
for k, (h, c, body, mono, part_, how) in enumerate(STEP):
    y = 206 + k * 200
    if k:
        o.append(arrow(196, y - 70, 196, y - 12, c, 1 + k, 6, 20))
        o.append(T(236, y - 64, how, 28, c, attrs=fade(1 + k)))
    o.append(plate(96, y, 200, 116, c, None, 16, rise(1 + k), cell(h, 46, "#FFFFFF")))
    o.append(T(344, y + 26, e(body), 42 if not mono else 40, INK, attrs=rise(1 + k), mono=mono, lh=1.5))
    if part_:
        o.append(T(1700, y + 36, part_, 28, GRAY, attrs=fade(1 + k)))
d.save("big", o, "오늘 할 일의 순서예요. 맨 위는 들은 말 그대로예요. 담당자에게 물어서 30개까지는 접수, 31개부터는 사람이라는 조건으로 고쳐요. 그 조건을 경계 양쪽 값과 함께 pytest로 옮기면, 코드를 고칠 때마다 명령 하나로 다시 확인할 수 있어요. 마지막으로 조건에 목표, 하지 않을 일, 멈출 때를 더해 실행 계약 한 장을 채우고, 맡긴 사람과 같이 봐요. 실행 계약은 무엇을 만들고 무엇을 만들지 않을지 두 사람이 합의한 문서예요.")

# =====================================================================================================================
# part 2: 조건 쓰기
# =====================================================================================================================
E2 = "2. 조건 쓰기"
o = d.page("boundary", E2, "30개까지와 31개부터, 판정이 바뀌는 숫자를 적어요")


def nx(n):
    return 302 + (n - 27) * 188


MID = 960
o.append(plate(96, 210, MID - 96, 270, rgba(OK, 0.14), None, 0, WIPE(1)))
o.append(plate(MID, 210, 1824 - MID, 270, rgba(HUMAN, 0.14), None, 0, WIPE(1)))
o.append(T(128, 226, "접수 · 담당자가 정해요", 36, OK, attrs=fade(1)))
o.append(T(MID, 226, "사람 · 관리자께 여쭤봐요", 36, HUMAN, 1824 - MID - 32, "right", attrs=fade(1)))
o.append(f'<div style="position:absolute;left:96px;top:402px;width:1728px;height:6px;background:#9AA1AE"></div>')
for n in range(27, 35):
    big_ = n in (30, 31)
    r = 48 if big_ else 12
    c = (OK if n <= 30 else HUMAN) if big_ else "#9AA1AE"
    o.append(plate(nx(n) - r, 405 - r, 2 * r, 2 * r, c, None, r, "", cell(str(n), 44, "#FFFFFF", True) if big_ else ""))
    if not big_:
        o.append(T(nx(n) - 60, 428, str(n), 30, SUB, 120, "center", mono=True))
o.append(f'<div{fade(2)} style="position:absolute;left:{MID - 4}px;top:196px;width:8px;height:316px;background:{COND}"></div>')
o.append(T(MID - 300, 518, "여기서 판정이 바뀌어요", 32, COND, 600, "center", attrs=fade(2)))
SAY = [("30개가 넘으면 여쭤봐요", ("접수", "접수", "사람"), "담당자가 1강에서 한 말", GRAY), ("30개부터 여쭤봐요", ("접수", "사람", "사람"), "딱 30개가 관리자께 가요", ERR)]
for n in (29, 30, 31):
    o.append(T(nx(n) - 60, 612, f"{n}개", 28, SUB, 120, "center", attrs=fade(3)))
for k, (say, vs, tail, tc) in enumerate(SAY):
    y = 662 + k * 124
    o.append(T(96, y + 12, say, 38, INK, attrs=fade(3 + k)))
    for n, v in zip((29, 30, 31), vs):
        o.append(verdict(nx(n) - 76, y, v, 152, 76, 34, rise(3 + k)))
    o.append(T(1180, y + 14, "← " + tail, 32, tc, attrs=fade(3 + k)))
o.append(outline(5, nx(30) - 90, 662 + 124 - 14, 180, 104, ERR, 6, 20))
o.append(why("말로 들으면 비슷해서, 경계 양쪽 숫자를 모두 적어요", 5))
d.save("boundary", o, "조건을 쓸 때는 판정이 바뀌는 숫자부터 찾아요. 1강에서 담당자는 합쳐서 30개가 넘으면 관리자께 여쭤본다고 했어요. 그러니 딱 30개는 담당자가 정하는 접수이고, 31개부터 관리자께 여쭤봐요. 아래 두 문장은 비슷하게 들려도 딱 30개에서 답이 갈려요. 30개가 넘으면이라고 하면 30개는 접수인데, 30개부터라고 하면 30개도 관리자께 가요. 말로 주고받으면 이 차이를 지나치기 쉬워서, 조건에는 30과 31처럼 경계 양쪽 숫자를 함께 적어요.", part=("p2", "조건 쓰기"))

o = d.page("four", E2, "조건 한 줄에 네 가지를 적어요")
FOUR = [("이런 글이 오면", "무엇을 넣나요?", "스프링노트 30개, 날짜와 시각과 받는 방법이 모두 있음", CUST),
        ("이렇게 나와야 해요", "무엇이 나오면 맞나요?", "접수", OK),
        ("경계", "어떤 값에서 판정이 바뀌나요?", "31개면 " + span("사람", HUMAN), COND),
        ("정한 사람", "누구에게 확인했나요?", "담당자", HUMAN)]
o.append(plate(96, 200, 1728, 592, "#FFFFFF", LINE, 20, "", ""))
for k, (h, q, v, c) in enumerate(FOUR):
    y = 208 + k * 144
    if k:
        o.append(f'<div style="position:absolute;left:136px;top:{y}px;width:1648px;height:0;border-top:2px solid {LINE}"></div>')
    o.append(T(136, y + 28, h, 36, INK))
    o.append(T(136, y + 80, q, 26, SUB, weight=400))
    o.append(T(660, y + 40, v, 44, c if k != 2 else INK, attrs=rise(1 + k)))
o.append(T(96, 838, "친절하게", 44, GRAY, attrs=fade(5)))
o.append(arrow(296, 870, 396, 870, COND, 5, 5, 18))
o.append(T(424, 838, "되물을 때 빠진 것을 한 번에 모두 적기", 44, COND, attrs=fade(5)))
o.append(T(1270, 848, "← 담당자에게 물어서 바꾼 말", 30, HUMAN, attrs=fade(5)))
d.save("four", o, "조건은 읽은 사람이 바로 주문을 넣어 확인할 수 있게 적어요. 한 줄에 네 가지가 들어가요. 어떤 주문을 넣는지, 무엇이 나와야 맞는지, 어떤 값에서 판정이 바뀌는지, 누구에게 확인했는지예요. 스프링노트 30개이고 빠진 것이 없으면 접수, 한 개만 늘어 31개면 사람이에요. 정한 사람을 적어 두면 나중에 조건이 바뀔 때 누구에게 물을지 바로 알 수 있어요. 친절하게라는 말로는 이 네 가지를 채울 수 없어요. 담당자에게 어떤 답장이 친절한지 물었더니, 빠진 것을 한 번에 다 알려 주는 답장이라고 했어요. 이 말은 날짜와 시각이 빠진 주문을 넣어 확인할 수 있으니 조건으로 적어요.")

QA = [l.split(": ", 1) for l in OUT["4"] if ": " in l][2:]  # the first pair (친절한 답장) is on page 7
assert len(QA) == 4 and "모르겠어요" in QA[3][1]
o = d.page("ask_back", E2, "정해지지 않은 것은 담당자에게 다시 물어요")
y = 200
for k in (0, 2):
    b1, h1 = bubble(96, y, 1000, QA[k][1], "나", SLATE, 1 + k, 32)
    b2, h2 = bubble(176, y + h1 + 22, 1000, QA[k + 1][1], "담당자", HUMAN, 1 + k, 32)
    o += [b1, b2]
    cy = y + h1 + 22 + h2 / 2
    c = COND if k == 0 else HUMAN
    o.append(arrow(1190, cy, 1262, cy, c, 2 + k, 6, 20))
    if k == 0:
        o.append(T(1290, cy - 78, "조건 2가 돼요", 44, c, attrs=rise(2)))
        o.append(T(1290, cy - 8, "30개가 넘으면 빠진 것이 있어도 사람", 30, INK, 534, attrs=rise(2)))
    else:
        o.append(T(1290, cy - 78, "아직 조건이 아니에요", 44, c, attrs=rise(4)))
        o.append(T(1290, cy - 8, "업무 카드의 '모르는 것'에 적고<br>관리자께 물어요", 30, INK, 534, attrs=rise(4)))
    y += h1 + h2 + 22 + 48
o.append(caption(888, "두 질문 모두 그럴듯한 답이 둘이라서, 만드는 사람이 혼자 정하지 않아요.", 4))
d.save("ask_back", o, "40개 주문인데 시각이 빠져 있으면 되묻기가 맞을 것 같기도 하고, 사람이 맞을 것 같기도 해요. 그래서 1강에서 만든 manager.py로 담당자에게 다시 물었더니, 관리자께 먼저 여쭤본다고 답했어요. 관리자가 안 된다고 하면 고객에게 시각을 물을 필요가 없으니까요. 이 답이 조건 2가 돼요. 날짜가 이미 지난 주문은 담당자도 모르겠다고 했어요. 모르는 것을 지어내서 조건으로 적지 않고, 업무 카드의 모르는 것에 적어 관리자께 물어요. 담당자의 답은 역할 카드를 받은 모델이 쓴 글이에요. 지난 날짜는 21쪽에서 다시 나와요.")

COND_ROWS = [[c.strip() for c in l.strip("|").split("|")] for l in lines("example/contract.md") if re.match(r"\| \d", l)]
assert len(COND_ROWS) == 5
EDGE = {0: ("30개", "31개"), 2: ("이틀 뒤", "내일")}


def edge(k, text):
    """The words on both sides of a boundary get a tint on step 2."""
    out = e(text)
    for w_ in EDGE.get(k, ()):
        out = out.replace(w_, f'<span{MARK(2)} style="background:{rgba(COND, 0.24)};border-radius:6px">{w_}</span>')
    return out


o = d.page("conditions", E2, "담당자에게 확인한 통과 조건 다섯 개")
o.append(table(96, 200, 1728, [("", 90), ("이런 글이 오면", 760), ("이렇게 나와야 해요", 658), ("정한 사람", 220)],
               [[r_[0], edge(k, r_[1]), words(r_[2]), r_[3]] for k, r_ in enumerate(COND_ROWS)], fs=34, rowh=112, mono_cols=(0,),
               colors={(r, 0): COND for r in range(5)} | {(r, 3): HUMAN for r in range(5)}, attrs=STAGGER(1, 90)))
o.append(caption(888, "색을 칠한 부분이 경계예요. 1번과 3번은 경계 양쪽을 한 줄에 함께 적었어요.", 2))
d.save("conditions", o, "담당자에게 들은 말을 모두 옮기니 다섯 줄이 됐어요. 1번은 30개와 31개, 3번은 이틀 뒤와 내일이 경계예요. 2번은 앞 장에서 다시 물어서 얻은 조건이에요. 4번은 1강에서 담당자가 직접 답한다고 한 글이에요. 5번은 친절하게라는 말을 바꿔 적은 조건이에요. 날짜와 시각이 모두 빠졌으면 둘 다 적어서 한 번에 되물어요. 정한 사람이 모두 채워졌으니, 이제 이 표를 그대로 테스트로 옮겨요.")

# =====================================================================================================================
# part 3: 테스트로 옮기기
# =====================================================================================================================
E3 = "3. 테스트로 옮기기"
o = d.page("make_code", E3, "make()로 기본 주문을 만들고 시험할 값만 바꿔요")
c = Code(96, 200, 1728, src("src/test_decide.py", 11, 13), title="test_decide.py", fs=23, sid="make_code")
o.append(c.html())
FIELDS = [("product", '"스프링노트"', 200), ("qty", "10", 140), ("day", '"14일"', 200), ("time", '"오후 2시"', 240), ("way", '"방문 수령"', 272)]
CALLS = [("make()", {}), ("make(qty=31)", {"qty": "31"}), ('make(day="없음")', {"day": '"없음"'}), ('make(qty=40, time="없음")', {"qty": "40", "time": '"없음"'})]
ty = 200 + c.h + 50
x = 784
for name, _, w in FIELDS:
    o.append(T(x, ty, name, 30, SUB, w - 12, "center", mono=True))
    x += w
o.append(T(96, ty, "이렇게 호출하면", 28, SUB))
for r, (call, ch) in enumerate(CALLS):
    y = ty + 58 + r * 104
    o.append(T(96, y + 20, e(call), 36, CODE, attrs=rise(1 + r), mono=True))
    x = 784
    for name, dv, w in FIELDS:
        hit = name in ch
        o.append(plate(x, y, w - 12, 88, COND if hit else "#FFFFFF", COND if hit else LINE, 10, rise(1 + r),
                       cell(e(ch.get(name, dv)), 30, "#FFFFFF" if hit else SUB, True)))
        x += w
o.append(why("테스트마다 모든 값을 적으면 무엇을 시험하는지 찾기 어려워요", 4))
d.save("make_code", o, "테스트를 쓰기 전에 도우미 함수 하나를 만들어요. make는 스프링노트 10개에 날짜, 시각, 받는 방법이 다 있는 주문을 반환해요. 그대로 호출하면 접수가 나와야 하는 평범한 주문이에요. 시험할 값만 이름을 적어 넘기면 그 값만 바뀌어요. make(qty=31)은 개수만 31인 주문이고, 마지막 줄은 40개인데 시각이 빠진 주문이에요. 색을 칠한 값만 보면 무엇을 시험하는지 알 수 있어요. change와 allergy도 있는데 모두 False라서 표에서는 뺐어요. 모델에게 글을 읽게 하지 않고 Order를 바로 만들기 때문에, 몇 번을 실행해도 같은 주문이 나와요.", part=("p3", "테스트로 옮기기"))

TILES = [("29", 1), ("30", 1), ("31", 1), ("40, 시각 없음", 2), ("스탬프 11일", 3), ("스탬프 12일", 3), ("알레르기, 변경", 4), ("빠진 것 둘", 5)]
o = d.page("test_code", E3, "조건 하나를 테스트 함수 하나로 옮겨요")
c = Code(96, 200, 1728, src("src/test_decide.py", 16, 24), title="test_decide.py", fs=29, sid="test_code")
o.append(c.html())
i1, i2 = c.find("# 조건 1"), c.find("# 조건 2")
o.append(c.mark(1, i1, "합쳐서 30개까지는 접수, 31개부터 사람", COND))
o.append(c.mark(2, i1 + 1, '(29, "접수"), (30, "접수"), (31, "사람")', COND))
o.append(c.tag(2, i1 + 3, "세 번 실행해요", COND, size=30))
o.append(c.mark(3, i2, "30개가 넘으면 빠진 것이 있어도 사람", COND))
o.append(c.mark(3, i2 + 2, 'qty=40, time="없음"', COND))
ty = 200 + c.h + 34
o.append(T(96, ty, "함수 다섯 개로 여덟 번 확인해요", 32, INK, attrs=fade(4)))
x = 96
TW = [110, 110, 110, 250, 220, 220, 210, 210]
GAP_ = (1728 - sum(TW) - 3 * 10) / 4
prev, pos = 1, {}
for (t_, n), w in zip(TILES, TW):
    if n != prev:
        x += GAP_ - 10
        prev = n
    o.append(plate(x, ty + 62, w, 88, COND if n < 3 else "#FFFFFF", COND, 10, rise(4), cell(t_, 28, "#FFFFFF" if n < 3 else COND)))
    pos.setdefault(n, [x, x + w])[1] = x + w
    x += w + 10
for n, (a_, b_) in pos.items():
    o.append(T(a_, ty + 160, f"조건 {n}", 26, COND, max(b_ - a_, 120), "center" if b_ - a_ >= 120 else "left", attrs=fade(4)))
o.append(why("조건을 주석으로 남기면 실패했을 때 어떤 조건을 어겼는지 바로 알아요", 5))
d.save("test_code", o, "앞에서 쓴 조건 표를 pytest로 옮겨요. 주석에 조건 문장을 적고, 바로 아래에 테스트를 써요. 조건 1은 parametrize로 29, 30, 31을 차례로 넣어요. 파이썬 프로그래밍 19강에서 쓴 방법이에요. want는 담당자가 정한 답이에요. decide는 판정과 이유를 함께 반환하니, 첫 번째 값인 판정을 want와 비교해요. 조건 2는 40개인데 시각이 빠진 주문 하나를 넣어요. 나머지 조건 셋도 같은 모양으로 파일에 있어요. 세 번 실행하는 함수와 두 번 실행하는 함수가 있어서, 함수는 다섯 개이고 확인은 여덟 번이에요. 화면의 코드는 파일의 앞 두 조건이에요.")


def pick(ls, *want):
    """Chosen lines of a real output in order. want = line numbers (0-based), or None for one dim row that says how many were cut."""
    rows, last = [], -1
    for k, w in enumerate(want):
        if w is None:
            nxt = want[k + 1] if k + 1 < len(want) else len(ls)
            rows.append(("dim", f"… ({nxt - last - 1}줄 줄였어요)"))
        else:
            l = ls[w]
            kind = "err" if l.startswith(("E ", "FAILED")) or " failed" in l else "ok" if " passed" in l else "out"
            rows.append((kind, l.rstrip()))
            last = w
    return rows


L1 = OUT["1"]


def at(ls, needle, nth=0):
    return [i for i, l in enumerate(ls) if needle in l][nth]


rows = [("cmd", "uv run pytest")] + pick(L1, None, at(L1, "collected"), None, at(L1, "test_decide.py ."), None,
                                         at(L1, "test_limit[30"), None, at(L1, "assert '사람' =="), None,
                                         at(L1, "test_big_order_goes_first"), None, at(L1, "assert '되묻기' =="), None, len(L1) - 1)
rows = [r for r in rows if r[0] != "dim" or r[1] != "… (1줄 줄였어요)"]
o = d.page("run_fail", E3, "2강에서 23개를 맞힌 코드가 여덟 번 가운데 두 번 실패해요")
t = Term(96, 200, 1728, rows, fs=27, title="터미널 · 2강의 decide.py로 실행", sid="run_fail", lh=1.55)
o.append(t.html())
o.append(t.ring(1, t.find(".F.F...."), ".F.F....", ERR))
i = t.find("assert '사람' ==")
o.append(t.mark(2, i, "'사람'", ERR))
o.append(t.mark(2, i, "'접수'", OK))
o.append(t.tag(2, i, "딱 30개를 관리자께 넘겨요", CUST, size=30))
i = t.find("assert '되묻기' ==")
o.append(t.mark(3, i, "'되묻기'", ERR))
o.append(t.mark(3, i, "'사람'", OK))
o.append(t.tag(3, i, "40개인데 시각부터 되물어요", CUST, size=30))
o.append(t.box(4, t.find("2 failed"), "2 failed, 6 passed", ERR, 6))
o.append(caption(200 + t.h + 34, f"== 앞이 {span('코드가 낸 답', ERR)}, 뒤가 {span('조건에 적은 답', OK)}이에요.", 4, size=32))
d.save("run_fail", o, "2강이 끝난 decide.py를 그대로 두고 테스트를 실행했어요. 점은 통과, F는 실패라서 두 번째와 네 번째가 실패예요. 첫 번째 실패는 딱 30개짜리 주문이에요. 조건은 접수인데 코드는 사람이라고 해서, 담당자가 정할 수 있는 주문까지 관리자를 기다리게 돼요. 두 번째 실패는 40개인데 시각이 없는 주문이에요. 코드가 시각부터 되물어서, 고객은 시각을 알려 준 뒤에야 관리자께 여쭤보겠다는 답을 받아요. 테스트 이름에 보이는 \\uc811\\uc218은 pytest가 접수라는 한글을 적는 방식이라 그대로 둬도 돼요. 회색 글은 화면에 맞추려고 줄인 줄 수예요.")

# the 36 messages, by how many items the customer ordered (counted by a person from start/messages.py). None: no count, or a change, cancel or complaint
QTY = [20, 12, 25, 1, 15, 25, 8, 24, 20, None, 15, None, 1, 20, 12, 25, 60, 45, 15, 1, None, None, 10, None,
       12, 25, 24, 18, 1, 20, None, 20, 40, 20, None, None]
MSG = [l for l in lines("start/messages.py") if re.match(r'    \("', l)]
assert len(MSG) == len(QTY) == 36
o = d.page("blind", E3, "주문 글 36개에는 이 두 경우가 한 건도 없었어요")
cols = [1, 8, 10, 12, 15, 18, 20, 24, 25, 30, 40, 45, 60]
CW, BASE, R = 1728 / 13, 730, 58
for k, n in enumerate(cols):
    cx = 96 + CW * (k + 0.5)
    cnt = QTY.count(n)
    o.append(T(cx - 60, BASE + 16, f"{n}", 36, COND if n == 30 else INK, 120, "center", mono=True))
    for j in range(cnt):
        o.append(plate(cx - R / 2, BASE - (j + 1) * (R + 10), R, R, CUST, None, R / 2, rise(1) + DELAY(k * 40)))
o.append(f'<div style="position:absolute;left:96px;top:{BASE}px;width:1728px;height:4px;background:#9AA1AE"></div>')
cx30 = 96 + CW * 9.5
o.append(plate(cx30 - 58, BASE - 330, 116, 318, rgba(COND, 0.08), COND, 14, fade(2), cell("0", 72, COND, True), 4, True))
o.append(T(cx30 - 250, BASE - 440, "딱 30개", 40, COND, 500, "center", attrs=fade(2)))
o.append(T(cx30 - 250, BASE - 388, "한 건도 없어요", 30, COND, 500, "center", attrs=fade(2)))
x1 = 96 + CW * 10
o.append(outline(3, x1 + 4, BASE - R - 28, CW * 3 - 8, R + 100, HUMAN, 4, 16))
o.append(T(x1 + 4, BASE - R - 156, "30개가 넘은 세 건은", 30, HUMAN, CW * 3 - 8, "center", attrs=fade(3)))
o.append(T(x1 + 4, BASE - R - 112, "모두 시각이 있어요", 36, HUMAN, CW * 3 - 8, "center", attrs=fade(3)))
o.append(T(96, 206, "동그라미 하나가 고객 글 하나", 30, CUST))
o.append(T(96, 252, "개수가 없는 글과 변경, 취소, 불만 8개는 뺐어요", 26, SUB, weight=400))
o.append(T(96, BASE + 68, "주문 개수를 합친 값", 26, SUB, weight=400))
o.append(caption(876, "점수는 준비한 글에서만 재요. 통과 조건은 규칙에서 시작해 경계를 일부러 넣어 봐요.", 4, size=34))
d.save("blind", o, "2강에서 이 방법은 연습 글 24개 가운데 23개, 새 글 12개 가운데 9개를 맞혔어요. 틀린 네 개에도 오늘 찾은 두 잘못은 없었어요. 이유를 알아보려고 글 36개를 주문 개수로 나눠 봤어요. 딱 30개짜리 글은 하나도 없어요. 30개가 넘는 글은 40개, 45개, 60개 세 건인데, 셋 다 시각이 적혀 있었어요. 점수는 준비한 글에서 얼마나 맞는지를 재니, 준비하지 않은 경우는 알려 주지 않아요. 통과 조건은 담당자의 규칙에서 시작해 판정이 바뀌는 값을 일부러 넣어 봐요. 개수는 messages.py의 글을 사람이 읽고 더한 값이에요.")

SA, SB = lines("start/decide.py"), lines("src/decide.py")
ia, ib = at(SA, "if order.allergy:") + 1, at(SB, "if order.allergy:") + 1
o = d.page("fix_code", E3, "개수를 세는 세 줄을 위로 옮기고 >=를 >로 바꿔요")
ca = Code(96, 200, 844, src("start/decide.py", ia, ia + 7), title="고치기 전 · start/decide.py", fs=25, sid="fix_code", lh=1.75)
cb = Code(980, 200, 844, src("src/decide.py", ib, ib + 7), title="고친 뒤 · src/decide.py", fs=25, sid="fix_code", lh=1.75, attrs=fade(2))
o += [ca.html(), cb.html()]
a0, b0 = ca.find("total = sum"), cb.find("total = sum")
o.append(ca.band(1, a0, a0 + 2, CODE, 0.32))
o.append(cb.band(2, b0, b0 + 2, CODE, 0.32))
xa, ya, xb, yb = 944, ca.y(a0 + 1), 974, cb.y(b0 + 1)
o.append(arrow(xa - 14, ya, xb + 12, yb + 6, "#8FB3FF", 2, 7, 22))
o.append(ca.ring(3, ca.find(">="), ">=", ERR))
o.append(cb.ring(3, cb.find("total >"), ">", OK))
FIX = [("순서", "개수를 먼저 보고, 그다음에 빠진 것", "40개에 시각이 없어도 관리자께 먼저", CODE, 4), ("부호", "LIMIT보다 클 때만 사람", "딱 30개는 접수", OK, 5)]
fy = 200 + ca.h + 50
for k, (h, how, res, c_, od) in enumerate(FIX):
    y = fy + k * 128
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:0;border-top:2px solid {LINE}"></div>')
    o.append(T(96, y + 34, h, 42, c_, attrs=fade(od)))
    o.append(T(250, y + 38, how, 36, INK, attrs=fade(od), weight=400))
    o.append(T(1040, y + 36, "→ " + res, 38, c_, attrs=fade(od)))
d.save("fix_code", o, "고칠 곳은 두 군데예요. 왼쪽이 2강에서 가져온 코드, 오른쪽이 고친 코드예요. 먼저 순서를 바꿔요. 개수를 세는 세 줄이 빠진 것을 찾는 줄보다 아래에 있어서, 40개 주문도 시각이 없으면 되묻기로 먼저 끝났어요. 세 줄을 위로 옮기면 개수부터 확인해요. 다음은 부호예요. LIMIT는 30이고, 30 이상이면 사람이던 것을 30보다 클 때만 사람으로 바꿔요. 부호만 바꾸고 순서를 그대로 두면 test_big_order_goes_first가 계속 실패해요. 실패한 테스트의 이름을 보면 아직 고치지 않은 곳이 어디인지 알 수 있어요.")

rows = [("cmd", "uv run pytest")] + [("ok" if " passed" in l else "out", l.rstrip()) for l in OUT["2"]]
o = d.page("run_ok", E3, "두 곳을 고치니 8 passed가 나와요")
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 34), title="터미널 · 고친 decide.py로 실행", sid="run_ok")
o.append(t.html())
i = t.find("........")
o.append(t.mark(1, i, "........", OK))
o.append(t.box(2, t.find("8 passed"), "8 passed", OK, 8))
y = 200 + t.h + 40
o.append(T(96, y, "통과시키는 방법은 두 가지지만 하나만 맞아요", 30, SUB, attrs=fade(3)))
o.append(T(96, y + 56, "decide.py를 조건에 맞춰 고치기", 38, OK, attrs=fade(3)))
o.append(T(900, y + 56, f'<span{MARK(4)} style="color:{ERR};text-decoration:line-through">테스트의 want를 코드에 맞춰 고치기</span>', 38, INK, attrs=fade(3)))
d.save("run_ok", o, "decide.py를 저장하고 다시 실행하니 점이 여덟 개이고 8 passed가 나와요. 통과시키는 방법은 하나 더 있어요. 테스트의 want를 사람으로 바꿔도 통과해요. 하지만 want는 담당자가 정한 답이라서, 그 값을 바꾸면 담당자의 규칙을 내 코드에 맞춰 고치게 돼요. want는 조건이 정말 바뀌었을 때만 담당자에게 확인하고 고쳐요. 이 테스트는 모델을 호출하지 않아서 1초 안에 끝나니, 저장할 때마다 실행해도 부담이 없어요.")

L3 = OUT["3"]
rows = [("cmd", "uv run pytest -q")] + pick(L3, 0, None, at(L3, "test_limit[30"), None, at(L3, "assert '사람' =="), None, len(L3) - 1)
o = d.page("break_it", E3, "일부러 >=로 되돌리면 30을 넣은 테스트가 실패해요")
t = Term(96, 200, 1728, rows, fs=27, title="터미널 · >를 >=로 되돌린 decide.py", sid="break_it", lh=1.5)
o.append(t.html())
o.append(t.box(1, len(t.rows) - 1, "1 failed, 7 passed", ERR, 6))
y0 = 200 + t.h + 44
o.append(T(96, y0, "똑같이 틀린 코드에", 28, SUB, attrs=fade(2)))
for n, x in ((29, 700), (30, 900), (31, 1100)):
    o.append(T(x - 80, y0, f"{n}개", 28, SUB, 160, "center", attrs=fade(2)))
CMP = [("29, 30, 31을 넣으면", ("통과", "실패", "통과"), "실패해서 잘못을 알아요", OK, 2), ("30을 빼면", ("통과", None, "통과"), "모두 통과해서 잘못을 몰라요", ERR, 3)]
for k, (h, rs, res, c_, od) in enumerate(CMP):
    y = y0 + 52 + k * 116
    o.append(T(96, y + 18, h, 38, INK, attrs=fade(od)))
    for x, r_ in zip((700, 900, 1100), rs):
        if r_:
            cc = OK if r_ == "통과" else ERR
            o.append(plate(x - 84, y, 168, 92, cc, None, 12, rise(od), cell(r_, 34, "#FFFFFF")))
        else:
            o.append(plate(x - 84, y, 168, 92, "#FFFFFF", "#C9CED8", 12, fade(od), cell("없음", 30, "#8A93A6"), 4, True))
    o.append(T(1250, y + 20, "← " + res, 36, c_, attrs=fade(od)))
o.append(why("일부러 틀리게 고쳐도 통과하면, 그 조건을 확인하는 테스트가 없는 거예요", 4))
d.save("break_it", o, "테스트가 잘못을 정말 찾는지 확인하려고 코드를 일부러 틀리게 고쳐 봐요. 부호를 >=로 되돌리니 1 failed, 7 passed가 나와요. 실패한 것은 30을 넣은 확인 하나예요. 30을 빼고 29와 31만 적어 뒀다면 결과가 달라요. 29는 접수, 31은 사람이 맞으니 틀린 코드도 모두 통과해요. 30을 뺀 테스트도 따로 실행해서 모두 통과하는 것을 확인했어요. 코드를 조금씩 틀리게 바꿔 테스트를 확인하는 방법을 변이 테스트라고 해요. 확인이 끝나면 부호를 >로 되돌리고 8 passed를 다시 확인해요.")

# =====================================================================================================================
# part 4: 실행 계약
# =====================================================================================================================
E4 = "4. 실행 계약"
CT = lines("example/contract.md")


def field(name):
    """The text after '- name:' in the filled contract."""
    l = next(l for l in CT if l.startswith("- " + name))
    return l.split(": ", 1)[1]


o = d.page("goal", E4, "목표 숫자에는 무엇으로 나눴는지 함께 적어요")
SQ, SG, SY_ = 72, (1728 - 20 * 72) / 19, 356
for k in range(20):
    x = 96 + k * (SQ + SG)
    c_ = OK if k < 8 else rgba(OK, 0.18) if k < 10 else "#E3E1DA"
    o.append(plate(x, SY_, SQ, 104, c_, OK if k < 10 else "#C9CED8", 8, rise(1) + DELAY(k * 25), cell("✓", 40, "#FFFFFF") if k < 8 else ""))


def brace(x1, x2, y, up, color, order):
    """A flat bracket over (up) or under a row."""
    s = 18 if up else -18
    return _svg_(order, f'<path d="M{x1:.0f},{y + s} L{x1:.0f},{y} L{x2:.0f},{y} L{x2:.0f},{y + s}"/>', color)


def _svg_(order, inner, color):
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{inner}</g></svg>')


end10, end20 = 96 + 10 * (SQ + SG) - SG, 96 + 20 * (SQ + SG) - SG
o.append(brace(96, end10, SY_ - 40, True, OK, 2))
o.append(T(96, SY_ - 136, f"초안 10개로 나누면 8 ÷ 10 = {span('80%', OK)}", 48, INK, attrs=fade(2)))
o.append(brace(96, end20, SY_ + 144, False, CUST, 3))
o.append(T(96, SY_ + 166, f"들어온 글 20개로 나누면 8 ÷ 20 = {span('40%', CUST)}", 48, INK, attrs=fade(3)))
for k, (t_, bg, bd) in enumerate((("그대로 쓴 초안 8개", OK, OK), ("고쳐 쓴 초안 2개", rgba(OK, 0.18), OK), ("사람에게 넘겨 초안이 없는 글 10개", "#E3E1DA", "#C9CED8"))):
    o.append(plate(1100, SY_ - 152 + k * 46, 30, 30, bg, bd, 6, fade(1)))
    o.append(T(1148, SY_ - 158 + k * 46, t_, 28, SUB, attrs=fade(1)))
gy = 660
o.append(plate(96, gy, 1728, 226, "#FFFFFF", COND, 18, rise(4), "", 4))
o.append(T(136, gy + 26, "계약에는 이렇게 적어요", 26, COND, attrs=fade(4)))
o.append(T(136, gy + 72, "그대로 쓴 초안 ÷ 초안 전체", 46, INK, attrs=fade(4)))
o.append(T(136, gy + 148, field("그대로 쓴 초안 ÷ 초안 전체"), 30, SUB, attrs=fade(4), weight=400))
o.append(why("\"80%를 쓴다\"만 적으면 나중에 서로 다른 80%를 이야기하게 돼요", 5))
d.save("goal", o, "목표에 80%라고만 적으면 무엇의 80%인지 알 수 없어요. 들어온 글 20개 가운데 10개에 초안이 나왔고, 담당자가 그중 8개를 그대로 썼다고 해 볼게요. 초안으로 나누면 80%인데, 들어온 글로 나누면 40%예요. 한 일은 같은데 숫자는 두 배 차이가 나요. 그래서 계약에는 무엇으로 나눌지도 함께 적어요. 우리는 그대로 쓴 초안을 초안 전체로 나눠요. 아직 한 번도 잰 적이 없으니 80 같은 목표 숫자를 지어내지 않아요. 첫 주에는 재기만 하고, 나온 숫자를 보고 담당자와 정해요. 글 20개는 분모의 차이를 보이려고 지은 예예요.", part=("p4", "실행 계약"))

ND = [s.strip().rstrip(".") for s in field("하지 않을 일").split(". ")]
assert len(ND) == 3
o = d.page("not_do", E4, "하지 않을 일을 적어 만들 범위를 정해요")
o.append(plate(96, 200, 640, 662, rgba(CODE, 0.07), None, 20))
o.append(T(136, 224, "도우미가 하는 일", 34, CODE))
DO = [("주문 글에서 항목 뽑기", MODEL, "모델"), ("접수, 되묻기, 사람으로 나누기", CODE, "코드"), ("답장 초안 쓰기", CODE, "코드")]
for k, (t_, c_, who) in enumerate(DO):
    y = 300 + k * 196
    o.append(plate(136, y, 560, 130, "#FFFFFF", c_, 16, rise(1), cell(t_, 34, INK) + cell(who, 24, c_), 4))
    if k < 2:
        o.append(arrow(416, y + 138, 416, y + 186, "#9AA1AE", 1, 5, 18))
o.append(f'<div{fade(2)} style="position:absolute;left:776px;top:200px;width:10px;height:662px;background:{COND}"></div>')
o.append(T(836, 224, "여기서 멈춰요. 하지 않을 일", 34, COND, attrs=fade(2)))
WHY_ND = [("보낸 답장은 되돌릴 수 없어요", "담당자가 읽고 보내요"), ("가격은 모르고, 알레르기는 틀리면 사람이 다쳐요", "담당자가 직접 답해요"), ("이미 확정한 주문이 달라져요", "담당자가 직접 답해요")]
for k, (t_, (w_, who)) in enumerate(zip(ND, WHY_ND)):
    y = 300 + k * 196
    o.append(T(836, y, e(t_), 42, INK, attrs=rise(2 + k)))
    o.append(T(836, y + 68, e(w_), 30, SUB, attrs=rise(2 + k), weight=400))
    o.append(T(1500, y + 66, "→ " + who, 32, HUMAN, attrs=rise(2 + k)))
    if k < 2:
        o.append(f'<div style="position:absolute;left:836px;top:{y + 148}px;width:988px;height:0;border-top:2px solid {LINE}"></div>')
o.append(why("적지 않으면 만드는 사람은 기능을 더 넣고, 쓰는 사람은 그 기능도 된다고 생각해요", 5))
d.save("not_do", o, "왼쪽이 이번에 만들 것이에요. 글에서 항목을 뽑고, 셋으로 나누고, 답장 초안을 써요. 답장은 보내지 않아요. 보낸 답장은 되돌릴 수 없어서 담당자가 읽고 보내요. 가격과 소재 알레르기 질문에도 답하지 않아요. 가격은 도우미에게 알려 준 적이 없고, 알레르기는 답이 틀리면 사람이 다칠 수 있어요. 앞서 받은 주문을 바꾸거나 취소하지도 않아요. 도우미는 가격을 묻는 글을 따로 가려내지 못해요. 빠진 것이 있으면 되묻기, 다 적혀 있으면 접수로 나와요. 담당자가 초안을 보내기 전에 글을 읽으니 가격은 그때 답해요. 나중에 자동 보내기를 넣고 싶어지면 이 줄을 고쳐야 하니, 맡긴 사람과 다시 이야기하게 돼요.")

SIG = field("이런 일이 생기면 바로 꺼요").split(", ")
AFT = field("끄고 나서 하는 일").split(". ")
assert len(SIG) == 2 and len(AFT) == 2
o = d.page("stop", E4, "언제 끄고, 끈 다음에 누가 일할지 미리 정해요")
for k, s_ in enumerate(SIG):
    y = 230 + k * 210
    o.append(plate(96, y, 640, 150, "#FFFFFF", ERR, 18, rise(1), "", 4))
    o.append(T(132, y + 26, "이런 일이 한 번이라도 생기면" if k == 0 else "또는", 26, ERR, attrs=rise(1)))
    o.append(T(132, y + 66, e(s_.replace("한 번이라도 ", "")), 36, INK, 570, attrs=rise(1)))
    o.append(arrow(748, y + 75, 876, 410 + (k * 2 - 1) * 34, ERR, 2, 6, 20))
o.append(plate(890, 310, 270, 200, ERR, None, 24, rise(2) + ' id="off"', cell("바로 꺼요", 48, "#FFFFFF")))
o.append(arrow(1172, 410, 1268, 410, HUMAN, 3, 6, 20))
o.append(plate(1282, 296, 542, 228, "#FFFFFF", HUMAN, 18, rise(3), "", 4))
o.append(T(1318, 324, "끄고 나서", 26, HUMAN, attrs=rise(3)))
o.append(T(1318, 368, e(AFT[0]) + ".", 42, INK, 480, attrs=rise(3)))
LY = 720
o.append(f'<div{WIPE(4)} style="position:absolute;left:96px;top:{LY}px;width:1728px;height:14px;border-radius:7px;background:{CUST}"></div>')
for k in range(12):
    o.append(plate(140 + k * 148 - 15, LY - 8, 30, 30, "#FFFFFF", CUST, 15, fade(4), "", 6))
o.append(T(96, LY + 40, "고객은 쓰던 채널에 그대로 글을 보내요. 도우미가 꺼진 것을 몰라요.", 38, CUST, attrs=fade(4)))
o.append(caption(888, "끈 뒤에도 일이 이어지게 해 두면 망설이지 않고 끌 수 있어요.", 5))
d.save("stop", o, "계약의 마지막 항목은 멈출 때예요. 담당자가 보지 않은 답장이 한 번이라도 나갔거나, 알레르기 글을 접수로 나눴으면 바로 꺼요. 미리 적어 두면 몇 번 더 지켜보자고 미루지 않아요. 2강의 새 글에서는 송진이 들어간 것을 빼 달라는 글이 접수로 나온 적이 있어요. 이대로 켜면 첫날 꺼야 할 수도 있으니, 켜기 전에 이런 글을 막을 방법부터 담당자와 정해요. 끈 다음에는 담당자가 전처럼 직접 읽고 답해요. 아래 주황 선이 고객 쪽이에요. 2강에서 고객이 쓰던 채널을 바꾸지 않기로 해서, 도우미를 꺼도 고객은 달라진 것을 몰라요. 선 위의 동그라미는 이어지는 주문 글을 나타내요.")

o = d.page("contract", E4, "실행 계약 한 장을 맡긴 사람과 함께 확인해요")
o.append(plate(96, 190, 1728, 786, "#FFFFFF", LINE, 12, "", "", 2))
o.append(T(136, 208, e(CT[0].lstrip("# ")), 34, INK))
o.append(f'<div style="position:absolute;left:136px;top:266px;width:1648px;height:0;border-top:3px solid {INK}"></div>')


def sec(x, y, w, head, body, color, order, size=25, gap=6):
    """A heading and its lines in the contract sheet."""
    inner = p(f"font-size:26px;font-weight:700;line-height:1.4;color:{color}", e(head))
    inner += "".join(p(f"margin-top:{gap}px;font-size:{size}px;line-height:1.42;color:{INK};word-break:keep-all", b) for b in body)
    return f'<div{fade(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px">{inner}</div>'


LX, LW, RX, RW = 136, 900, 1096, 688
o.append(sec(LX, 284, LW, "맡긴 사람 / 확인할 사람", [e(field("맡긴 사람 / 확인할 사람"))], HUMAN, 1))
o.append(sec(LX, 374, LW, "이번에 할 일", [e(field("이번에 할 일"))], CODE, 1))
o.append(sec(LX, 464, LW, "하지 않을 일 (18쪽)", [e(field("하지 않을 일"))], COND, 2))
o.append(T(LX, 590, "통과 조건 (9쪽)", 26, COND, attrs=fade(1)))
o.append(table(LX, 636, LW, [("", 50), ("이런 글이 오면", 420), ("이렇게 나와야 해요", 430)],
               [[r_[0], e(r_[1]), words(r_[2])] for r_ in COND_ROWS], fs=23, rowh=50, mono_cols=(0,), colors={(r, 0): COND for r in range(5)}, attrs=fade(1)))
o.append(f'<div style="position:absolute;left:1064px;top:290px;width:0;height:640px;border-left:2px solid {LINE}"></div>')
o.append(sec(RX, 284, RW, "목표 (17쪽)", ["담당자가 보기 전에 나간 답장: " + e(field("담당자가 보기 전에 나간 답장")), "잘못 접수: " + e(field("잘못 접수")), "그대로 쓴 초안 ÷ 초안 전체: " + e(field("그대로 쓴 초안 ÷ 초안 전체"))], OK, 2))
o.append(sec(RX, 584, RW, "자료", ["볼 수 있는 것: " + e(field("볼 수 있는 것")), "밖으로 보내지 않는 것: " + e(field("밖으로 보내지 않는 것"))], CUST, 3))
o.append(sec(RX, 752, RW, "멈출 때 (19쪽)", ["바로 꺼요: " + e(field("이런 일이 생기면 바로 꺼요")), "끄고 나서: " + e(field("끄고 나서 하는 일"))], ERR, 2))
d.save("contract", o, "지금까지 정한 것을 한 장에 모았어요. example/contract.md의 예시 답안과 같아요. 조건 다섯 줄은 모두 담당자가 정해서 화면에서는 정한 사람을 뺐어요. 자료 항목이 새로 나왔어요. 도우미가 볼 수 있는 글과 밖으로 보내면 안 되는 것을 적어요. 2강에서 고른 방법은 36개 가운데 4건을 잘못 접수했어요. 모델이 글을 잘못 읽는 일은 또 생길 수 있으니, 담당자가 초안을 읽고 보내서 틀린 답장이 고객에게 가지 않게 해요. 이 한 장을 관리자와 담당자에게 보여 주고 다르게 생각한 곳이 있는지 물어보세요.")

# =====================================================================================================================
# part 5: 실제 상황
# =====================================================================================================================
E5 = "5. 실제 상황"
o = d.page("hole", E5, "조건에 없던 지난 날짜도 그대로 접수해요")
o.append(T(96, 194, "2026년 3월", 30, SUB))
DW, DH = 142, 150
for k, wd in enumerate("일월화수목금토"):
    o.append(T(96 + k * DW, 252, wd, 26, SUB, DW - 12, "center"))
for n in range(1, 15):
    r, k = divmod(n - 1, 7)
    x, y = 96 + k * DW, 298 + r * (DH + 12)
    if n == 10:
        o.append(plate(x, y, DW - 12, DH, INK, None, 14, "", cell("10", 46, "#FFFFFF", True) + cell("오늘", 26, "#FFFFFF")))
    elif n == 5:
        o.append(plate(x, y, DW - 12, DH, "#FFFFFF", ERR, 14, rise(1), cell("5", 46, ERR, True) + cell("찾는 날", 26, ERR), 5))
    else:
        o.append(plate(x, y, DW - 12, DH, "#FFFFFF" if n > 10 else "#ECEAE3", LINE, 14, "", cell(str(n), 40, INK if n > 10 else "#9AA1AE", True), 2))
o.append(T(1150, 316, 'decide(make(day="5일"), TODAY)', 36, CODE, mono=True, attrs=fade(1)))
o.append(arrow(1190, 384, 1190, 456, ERR, 2, 6, 20))
o.append(plate(1150, 478, 674, 130, "#FFFFFF", ERR, 16, rise(2), cell(f"('{span('접수', ERR)}', '')", 50, INK, True), 5))
FL = [("테스트 여덟 개", "모두 통과해요. 적어 두지 않은 경우는 확인하지 않아요.", OK, 3),
      ("담당자", "\"그건 잘 모르겠어요.\" 8쪽에서 들은 답이에요.", HUMAN, 4),
      ("할 일", "관리자께 묻고, 답을 듣기 전에는 '정한 사람'을 비워 둬요.", COND, 5)]
for k, (h, b, c_, od) in enumerate(FL):
    y = 668 + k * 92
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:0;border-top:2px solid {LINE}"></div>')
    o.append(T(96, y + 20, h, 36, c_, attrs=fade(od)))
    o.append(T(400, y + 20, b, 36, INK, attrs=fade(od), weight=400))
d.save("hole", o, "오늘이 3월 10일인데 고객이 3월 5일이라고 적었어요. 고친 decide.py에 그대로 넣어 봤더니 접수가 나왔어요. 지난 날짜는 조건에 없던 일이라, 테스트 여덟 개를 모두 통과해도 알 수 없었어요. 되묻기로 고치는 코드는 두 줄이면 되지만, 되묻기가 맞는지는 아직 아무도 정하지 않았어요. 담당자도 모른다고 했으니 관리자께 여쭤봐요. 답을 들으면 조건에 한 줄, 테스트에 하나를 더해요. 실습에서는 되묻기로 정했다고 가정하고 테스트를 먼저 쓴 다음 코드를 고쳐요. 실제 업무에서도 몰랐던 경우가 나올 때마다 조건과 테스트를 하나씩 늘려요.", part=("p5", "실제 상황"))

PROMPT = """contract.md의 통과 조건에 맞게
decide.py를 고쳐 주세요.

- test_decide.py는 고치지 마세요.
- uv run pytest가 8 passed면 끝이에요.
- 조건에 없는 일을 만나면
  고치지 말고 물어봐 주세요."""
o = d.page("agent", E5, "코딩 에이전트에게는 계약과 테스트를 먼저 줘요")
c = Code(96, 200, 830, PROMPT, title="코딩 에이전트에게 보낸 말", lang="txt", fs=32, sid="agent", lh=1.65)
o.append(c.html())
o.append(c.mark(1, 0, "contract.md의 통과 조건", COND))
o.append(c.mark(1, c.find("8 passed"), "8 passed", OK))
o.append(c.mark(2, c.find("고치지 마세요"), "test_decide.py는 고치지 마세요.", ERR))
RXX = 990
o.append(T(RXX, 206, "다 됐다고 하면 바뀐 파일부터 확인해요", 36, INK, attrs=fade(3)))
o.append(T(RXX, 262, "git diff --stat", 32, CODE, mono=True, attrs=fade(3)))
FILES = [("decide.py", "바뀌었어요", "내가 직접 테스트를 다시 실행해요", OK), ("test_decide.py", "바뀌었어요", "되돌리고 왜 바꿨는지 물어요", ERR)]
for k, (f_, st_, do_, c_) in enumerate(FILES):
    y = 348 + k * 166
    o.append(plate(RXX, y, 834, 146, "#FFFFFF", c_, 16, rise(3 + k), "", 4))
    o.append(T(RXX + 32, y + 22, f_, 38, c_, mono=True, attrs=rise(3 + k)))
    o.append(T(RXX + 32, y + 82, st_ + " → " + do_, 32, INK, attrs=rise(3 + k)))
by = 200 + c.h + 50
o.append(T(96, by, "테스트를 이렇게 고쳐도 8 passed가 나와요", 34, ERR, attrs=fade(5)))
o.append(plate(96, by + 60, 1728, 120, ED_BG, None, 16, fade(5)))
o.append(T(136, by + 94, f'<span style="color:#9AA1AE;text-decoration:line-through">(30, "접수")</span> → <span style="color:{lt(ERR)}">(30, "사람")</span>', 36, "#D4D4D4", mono=True, attrs=fade(5)))
o.append(T(860, by + 94, f'<span style="color:#9AA1AE;text-decoration:line-through">== "사람"</span> → <span style="color:{lt(ERR)}">== "되묻기"</span>', 36, "#D4D4D4", mono=True, attrs=fade(5)))
o.append(T(1420, by + 94, "← 담당자의 답을 바꿨어요", 32, lt(CUST), attrs=fade(5)))
o.append(why("통과했다는 말만 들으면 코드를 고쳤는지 정답을 바꿨는지 알 수 없어요", 5))
d.save("agent", o, "코딩 에이전트에게 맡길 때는 계약과 테스트를 먼저 줘요. 무엇이 맞는 답인지 정해져 있어야 에이전트도 끝났는지 스스로 확인해요. 왼쪽은 보낼 말의 예로 지은 글이에요. 다 됐다고 하면 8 passed라는 말만 믿지 않고 바뀐 파일부터 확인해요. 폴더를 Git에 커밋해 뒀다면 git diff --stat에 바뀐 파일 이름이 나와요. test_decide.py가 있으면 되돌리고 이유를 물어요. 아래처럼 정답 두 군데를 코드에 맞춰 바꾸면 2강의 코드가 그대로 8 passed를 받아요. 직접 바꿔서 실행해 확인한 결과예요. 회사에서는 PR마다 테스트를 자동으로 실행하고, 정답을 적은 테스트 파일이 바뀌면 정해 둔 사람의 승인을 받게 해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["No module named 'extract'", "2강의 파일이 없어요", "start 폴더의 파일을 복사해요"],
           ["처음부터 8 passed", "고친 src/decide.py를 이미 복사했어요", "start/decide.py를 다시 복사해요"],
           ["Failed to spawn: pytest", "다른 폴더에서 실행했어요", "cd ~/bulk-orders 뒤에 다시 실행해요"],
           ["test_big_order_goes_first만 실패", "부호만 바꾸고 순서를 그대로 뒀어요", "개수를 세는 세 줄을 lost 위로 옮겨요"],
           ["ValidationError: … way", "way에 정해 둔 세 값이 아닌 글을 넣었어요", "방문 수령, 퀵, 없음 가운데 하나를 써요"]],
          "실습하다 막히면 이 표에서 증상을 찾으세요. 첫 줄은 2강 파일을 복사하지 않았을 때 나오는 메시지이고, 전체는 ModuleNotFoundError로 시작해요. 둘째 줄은 오류가 아니라서 지나치기 쉬워요. 처음부터 모두 통과하면 이미 고친 코드를 쓰고 있는 거예요. start의 파일로 되돌려 실패부터 확인해요. 넷째 줄은 고칠 곳 두 군데 가운데 순서를 빠뜨린 경우예요. 마지막 줄은 make의 값을 바꿔 볼 때 way에 택배처럼 정해 두지 않은 말을 넣으면 나와요.",
          cols=(("메시지·증상", 620), ("원인", 540), ("해결", 568)), fs=28, rowh=128)
d.cheatsheet("들은 말을 확인할 수 있는 조건으로 바꾸는 법",
             ("명령과 코드", CODE, [("uv add --dev pytest", "개발할 때만 쓰는 도구로 설치"), ("uv run pytest", "통과 조건 모두 확인하기"), ("uv run pytest -q", "결과를 짧게 보기"),
                                ("make(qty=31)", "개수만 바꾼 주문 만들기"), ("decide(order, TODAY)", "판정과 이유 받기"), ("== (\"되묻기\", …)", "판정과 이유를 함께 확인하기"),
                                ("> 를 >= 로", "일부러 틀리게 고쳐 테스트 확인")]),
             ("조건과 계약에 적을 것", COND, [("이런 글이 오면", "넣어 볼 주문"), ("나와야 할 판정", "접수, 되묻기, 사람 가운데 하나"), ("경계", "판정이 바뀌는 양쪽 값"),
                                      ("정한 사람", "비어 있으면 아직 조건이 아니에요"), ("목표", "무엇 ÷ 무엇 전체"), ("하지 않을 일", "되돌릴 수 없는 일부터"),
                                      ("멈출 때", "끄는 기준과 끈 뒤에 일할 사람")]),
             "왼쪽은 오늘 쓴 명령과 코드, 오른쪽은 조건과 계약에 적을 항목이에요. 새 요구를 들으면 오른쪽 위의 네 가지부터 적어 보세요. 정한 사람을 적을 수 없으면 아직 조건이 아니니 물어볼 질문으로 남겨요. 다음 강의에서는 이 코드로 답장 초안만 보여 주는 작은 시연을 만들어 담당자에게 써 보게 해요.", kw=(330, 250))

PARTS = [("Lightbulb", HUMAN, "들어가기", "vague", "big"), ("Search", COND, "조건 쓰기", "boundary", "conditions"), ("Code", CODE, "테스트로 옮기기", "make_code", "break_it"),
         ("Key", HUMAN, "실행 계약", "goal", "contract"), ("Star", CUST, "실제 상황", "hole", "agent")]
WANT = ["cover", "toc", "vague", "three_ways", "big", "boundary", "four", "ask_back", "conditions", "make_code", "test_code", "run_fail", "blind",
        "fix_code", "run_ok", "break_it", "goal", "not_do", "stop", "contract", "hole", "agent", "trouble", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 들은 말만으로는 왜 끝났는지 알 수 없는지 보고, 판정이 바뀌는 숫자를 찾아 조건 다섯 개를 써요. 3파트에서는 조건을 pytest로 옮겨 2강 코드의 잘못 두 개를 찾아 고쳐요. 4파트에서는 목표, 하지 않을 일, 멈출 때를 더해 실행 계약 한 장을 채워요. 마지막으로 조건에 없던 주문이 왔을 때 할 일과, 코딩 에이전트에게 이 일을 맡기는 방법을 다뤄요.",
         wrap_label="막힐 때 보는 표와 한 장 요약이에요.")
