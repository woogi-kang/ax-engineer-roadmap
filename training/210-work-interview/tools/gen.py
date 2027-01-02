"""Generates every slide of "담당자에게 묻고 일 적기" (AI 에이전트 실무 1강) and slides/deck.json.

Story: the admin asks for a chatbot because "replies are slow". Part 1 splits that sentence into a problem and a solution.
Part 2 asks the person in charge (담당자), who does the work every day: a wide question gets one tidy line, one order followed from start to
end gets rules and exceptions, and "I don't know" becomes a list of things to measure. Part 3 counts four weeks of orders:
"now and then" is 44%, the first reply takes 10 minutes, and the confirmation of an order that had to be asked again takes
185. Part 4 writes one work card (confirmed, guess, unknown) and rewrites the request without a chatbot in it. Part 5 takes
the same questions to a real person.

Where the words and numbers come from: every talk line is read from tools/out/210-03.txt (interview.md, Ollama 0.40.25
with qwen3:4b-instruct-2507-q4_K_M, 2027-01-03), the terminal from tools/out/210-02.txt (baseline.py), code from src/, the
work card from example/work_card.md and src/work_card.md, table rows and the two dot charts from data/orders.csv. The shop,
the person in charge and the records are made up for practice, and the notes say so. The wrong questions on 'real' are README's.

Stageshow principles used (SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: a sentence, a talk, a chart, a swimlane or the card itself
2. labels sit on the thing: arrows go down from the speaker's own words, counts sit on the arrow they belong to
3. say it once: the notes explain, the slide keeps one caption line at most
4. one color a role in all four lessons of this subject: customer words and my questions orange (OR), what a person says
   or does purple (PUR), what code counts blue (BL), settings magenta (MAG), confirmed green (GR), wrong red (RED).
   In this lesson "purple word against blue number" is the thread from the cover to the last chart
5. a comparison keeps one scale (the three bars, one square an order)
Usage: python3 tools/gen.py slides
"""

import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "담당자에게 묻고 일 적기", subject="AI 에이전트 실무", n=1, created="2026-12-28T06:00:00Z")
ASK, MAN, REC, SET, OK, BAD = OR, PUR, BL, MAG, GR, RED
L = os.path.join(HERE, "..")
RUNN = " 대화는 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 출력이라, 내 화면에서는 문장이 조금 다를 수 있어요."
MADE = " 쇼핑몰과 담당자, 주문 기록은 실습용으로 지었어요."


def read(name):
    with open(os.path.join(L, name), encoding="utf-8") as f:
        return f.read()


def src(name, a, b):
    """Lines a..b (1-based, inclusive) of a file of this lesson, exactly as in the file."""
    return "\n".join(read(name).split("\n")[a - 1:b])


TALK = [tuple(line.split(": ", 1)[1] for line in block.split("\n")) for block in read_out(HERE, "210-03").strip().split("\n\n")]
OUT = read_out(HERE, "210-02")
ORDERS = list(csv.DictReader(read("data/orders.csv").splitlines()))


def talk(word):
    """The one question and answer whose question holds word."""
    hit = [qa for qa in TALK if word in qa[0]]
    if len(hit) != 1:
        raise ValueError(f"{word}: {len(hit)} questions")
    return hit[0]


def need(text, where):
    """A figure drawn by hand must be printed by the program too."""
    if text not in where:
        raise ValueError(f"'{text}' is not in the source")
    return text


def T(x, y, w, body, size=30, color=INK, weight=700, order=None, align="left", attrs="", mono=False, lh=1.45, wrap=True):
    """One absolutely placed text. body may hold HTML."""
    ws = "word-break:keep-all" if wrap else "white-space:nowrap"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;text-align:{align};font-family:{MONO if mono else SANS};font-size:{size}px;"
             f"font-weight:{weight};line-height:{lh};color:{color};{ws}", body, (rise(order) if order else "") + attrs)


def rgba(color, a):
    c = color.lstrip("#")
    return f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"


def hl(text, color, order, alpha=0.24):
    return f'<span{MARK(order)} style="background:{rgba(color, alpha)};border-radius:6px">{e(text)}</span>'


def hls(text, marks, order, alpha=0.24):
    """text with every (word, color) of marks painted on that step."""
    out = e(text)
    for w, c in marks:
        if w not in out:
            raise ValueError(f"'{w}' not in '{text}'")
        out = out.replace(w, hl(w, c, order, alpha), 1)
    return out


def rect(x, y, w, h, bg="#FFFFFF", border=None, r=16, bw=3, dash=False, attrs=""):
    b = f"border:{bw}px {'dashed' if dash else 'solid'} {border};" if border else ""
    return f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:{r}px;background:{bg};{b}"></div>'


def face(x, y, name, color, size=112, order=None):
    """A round name badge of a person, the way a chat shows who speaks."""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;"
             f"font-size:26px;font-weight:700;line-height:{size}px;text-align:center;white-space:nowrap", e(name), rise(order) if order else "")


def says(x, y, w, h, body, color, size, order=None):
    """A speech bubble with a fixed height, so what hangs under it keeps its place."""
    return (f'<div{rise(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:0 44px;border-radius:24px;'
            f'background:#FFFFFF;border:3px solid {color};display:flex;flex-direction:column;justify-content:center">'
            + p(f"font-size:{size}px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", body) + '</div>')


def curve(d_, color, order, dash=False, width=5, head=None):
    """A curved arrow. head = (x, y, angle in degrees) of its tip."""
    da = ' stroke-dasharray="12 10"' if dash else ""
    h = ""
    if head:
        x, y, a = head
        a = math.radians(a)
        pts = [(x - 18 * math.cos(a + s), y - 18 * math.sin(a + s)) for s in (0.45, -0.45)]
        h = f'<path d="M{pts[0][0]:.0f},{pts[0][1]:.0f} L{x},{y} L{pts[1][0]:.0f},{pts[1][1]:.0f}"/>'
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path{da} d="{d_}"/>{h}</g></svg>')


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [p("position:absolute;left:1120px;top:290px;font-size:28px;font-weight:700;color:#C4B2FF", "담당자의 말", fade(1)),
       p("position:absolute;left:1120px;top:336px;font-size:64px;font-weight:700;color:#F6F5F1;white-space:nowrap", "“" + need("가끔 있어요", talk("얼마나 자주 있어요")[1]) + "”", rise(1)),
       arrow(1150, 470, 1150, 560, "#8FB3FF", 2, 4, 16),
       p("position:absolute;left:1120px;top:590px;font-size:28px;font-weight:700;color:#8FB3FF", "4주 기록", fade(2)),
       p(f"position:absolute;left:1120px;top:630px;font-family:{MONO};font-size:130px;font-weight:700;line-height:1.2;color:#F6F5F1", need("44%", OUT), rise(2))]
d.cover(["담당자에게", "묻고 일 적기"], ["관리자의 부탁에서 문제를 찾고,", "기록과 비교해 업무 카드를 써요"], art,
        "챗봇을 만들어 달라는 부탁을 받았을 때, 코드를 쓰기 전에 그 일을 매일 하는 사람에게 묻는 방법을 배워요. 화면 오른쪽은 오늘 확인할 결과예요. 담당자는 고객이 날짜를 빼먹는 일이 가끔 있다고 말했는데, 4주 기록에서 세어 보니 44%였어요. 거짓말을 한 것은 아니에요. 왜 이런 차이가 나는지, 말과 기록이 다르면 무엇을 해야 하는지 차례로 볼게요. AI 에이전트와 하네스 과목에서는 에이전트가 움직이는 구조를 배웠어요. 이 과목에서는 네 강에 걸쳐 남이 맡긴 일을 파악하고, 맡길 단계를 고르고, 확인하고, 넘기는 일을 해요." + MADE)

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
REQ1, REQ2 = "답장이 늦어요.", "단체 주문 챗봇을 만들어 주세요."
o = d.page("request", "1. 들어가기", "관리자가 단체 주문 챗봇을 만들어 달라고 해요")
o.append(face(96, 230, "관리자", MAN, 132))
o.append(says(268, 214, 1556, 330, f"{e(REQ1)}<br>{e(REQ2)}", MAN, 88))
o.append(rect(268, 630, 1556, 260, "transparent", ASK, 24, 4, True, rise(1)))
o.append(T(312, 660, 900, "만들기 전에 알아야 할 것", 32, ASK, order=1))
for k, q in enumerate(("누가 기다려요?", "무엇이 늦어요?", "얼마나 늦어요?")):
    o.append(T(312 + k * 500, 744, 480, q, 58, INK, order=2 + k, lh=1.4, wrap=False))
d.save("request", o, "쇼핑몰 관리자가 답장이 늦으니 단체 주문 챗봇을 만들어 달라고 했어요. 지금까지 배운 것만으로도 챗봇은 만들 수 있어요. 그런데 누가 기다리는지, 무엇이 늦는지, 얼마나 늦는지가 이 말에는 없어요. 답장이 한 시간 늦는 쇼핑몰과 하루 늦는 쇼핑몰에는 서로 다른 방법이 필요해요. 이 말만 듣고 만든다면 여러분은 무엇부터 만들까요?", part=("p1", "들어가기"))

o = d.page("split", "1. 들어가기", "부탁 안에 문제와 해결책이 섞여 있어요")
x2 = 700
o.append(T(96, 226, 560, e(REQ1), 64, wrap=False))
o.append(T(x2, 226, 1100, e(REQ2), 64, wrap=False))
o.append(underline(1, 96, 96 + int(sw(REQ1, 64, True)), 330, ASK, 7))
o.append(underline(2, x2, x2 + int(sw(REQ2, 64, True)), 330, REC, 7))
o.append(T(96, 356, 540, "문제", 44, ASK, order=1))
o.append(T(96, 426, 540, "아직 확인하지 않았어요.<br>무엇이 늦는지부터 재야 해요.", 32, SUB, 400, order=1))
o.append(T(x2, 356, 1100, "해결책", 44, REC, order=2))
o.append(T(x2, 426, 1100, "관리자가 떠올린 방법 하나예요.<br>어떤 방법을 쓸지는 2강에서 골라요.", 32, SUB, 400, order=2))
c = Code(96, 590, 1728, src("example/work_card.md", 1, 4), title="work_card.md", lang="md", fs=36, sid="split")
o.append(c.html())
o.append(c.mark(3, 2, "단체 주문 답장이 늦어요.", ASK))
o.append(c.mark(3, 3, "챗봇", REC))
o.append(c.tag(3, 2, "들은 문제", ASK, size=30))
o.append(c.tag(3, 3, "받은 해결책", REC, size=30))
d.save("split", o, "관리자의 말을 문제와 해결책으로 나눠 볼게요. 답장이 늦다는 것은 문제이고, 챗봇은 관리자가 떠올린 해결책이에요. 챗봇이 나쁜 방법이라는 뜻은 아니에요. 아직 무엇이 늦는지 모르니 해결책을 고르기에는 일러요. 아래 파일은 오늘 채울 업무 카드의 맨 윗부분이에요. 문제와 해결책을 다른 줄에 적어 두면, 나중에 해결책을 바꿔도 문제는 그대로 남아요.")

o = d.page("big", "1. 들어가기", "부탁에서 업무 카드까지 네 단계")
STEPS = [("부탁", "관리자의 한마디", MAN, "“챗봇을 만들어 주세요”"), ("질문", "일하는 담당자에게", ASK, "“얼마나 자주 있어요?”"),
         ("기록", "4주 주문 105건", REC, "다시 물은 주문 44%"), ("업무 카드", "한 장에 나눠 적기", OK, "확인한 것, 추측, 모르는 것")]
need("4주, 105건", OUT)
for k, (h, s, col, ex) in enumerate(STEPS):
    x = 96 + k * 446
    o.append(nbox(x, 240, 390, 170, h, col, s, order=1 + k, fs=42, mono=False))
    o.append(T(x - 20, 430, 430, e(ex), 30, col, order=1 + k, align="center"))
    if k < 3:
        o.append(arrow(x + 396, 325, x + 440, 325, GRAY, 2 + k, 5, 14))
# back from the record to the question
o.append(curve("M1183,500 C1183,620 737,620 737,508", ASK, 5, True, 5, (737, 504, -90)))
o.append(label(960, 590, "말과 기록이 다르면 다시 물어요", ASK, 5, size=30, mono=False))
o.append(arrow(1629, 490, 1629, 700, OK, 5, 5, 16))
o.append(rect(96, 712, 1728, 190, "#FFFFFF", LINE, 16, 2, attrs=rise(5)))
o.append(T(136, 734, 1600, "이 카드를 4강까지 이어서 써요", 28, OK, order=5))
for k, (n_, t_) in enumerate((("2강", "맡길 일 고르기"), ("3강", "통과 조건 쓰기"), ("4강", "시연하고 넘기기"))):
    o.append(T(136 + k * 560, 796, 540, f'<span style="color:{GRAY}">{n_}</span>&#160;&#160;{t_}', 42, order=5, wrap=False))
d.save("big", o, "관리자의 부탁을 듣고, 담당자에게 묻고, 4주 기록에서 숫자를 세고, 업무 카드 한 장을 써요. 가운데 점선은 담당자의 말과 기록이 다를 때 다시 묻는다는 표시예요. 담당자 역할은 내 컴퓨터의 로컬 모델이 맡아요. 둘이 함께 공부하면 한 사람이 역할 카드를 들고 담당자를 맡아도 돼요. 오늘 쓴 카드로 2강에서는 단계마다 누구에게 맡길지 고르고, 3강에서는 통과 조건을 쓰고, 4강에서는 시연을 만들어 담당자에게 보여 줘요.")

# =====================================================================================================================
# part 2: 묻기
# =====================================================================================================================
q, a = talk("전부 설명해")
o = d.page("ask_wide", "2. 묻기", "넓게 물으면 짧게 정리한 답만 나와요")
o.append(says(1108, 210, 716, 136, e(q), ASK, 46))
o.append(face(960, 222, "나", ASK, 112))
o.append(face(96, 446, "담당자", MAN, 120))
o.append(rect(248, 420, 1576, 230, "#FFFFFF", MAN, 24, 3, attrs=rise(1)))
first, rest = a.split(". ", 1)
words = [w + "," for w in first.split(", ")[:-1]] + [first.split(", ")[-1] + "."]
XS = [300, 850, 1290]
for x, w in zip(XS, words):
    o.append(T(x, 436, sw(w, 76, True) + 8, e(w), 76, INK, order=1, wrap=False))
o.append(T(300, 570, 900, e(rest), 34, SUB, 400, order=1))
HID = [("몇 건이나 와요?<br>다시 묻는 일은 없어요?", 2), ("무엇을 어디에<br>적어요?", 3), ("누가 받아요?<br>그분은 다시 안 물어요?", 4)]
for x, w, (h, k) in zip(XS, words, HID):
    cx = x + sw(w, 76, True) / 2
    o.append(arrow(cx, 664, cx, 742, ASK, k))
    o.append(T(cx - 215, 756, 430, h, 38, ASK, order=k, align="center"))
o.append(caption(900, "담당자가 말한 세 가지 일마다 더 물을 것이 있어요.", 4))
d.save("ask_wide", o, "업무를 전부 설명해 달라고 하니 담당자는 주문 받고, 적고, 전달한다고만 답했어요. 매일 하는 일은 당연하게 느껴져서 본인도 무엇을 빼놓고 말했는지 모를 때가 많아요. 화살표 아래에는 낱말마다 더 물을 것을 적었어요. 주문을 받을 때는 다시 묻는 일이 없는지, 적을 때는 무엇을 어디에 적는지, 전달한 뒤에는 받은 분이 다시 묻지 않는지 궁금해져요. 이 모델은 역할 카드에 적힌 대로 짧게 답했어요. 실제 담당자도 넓은 질문에는 이렇게 짧게 답할 때가 많아요." + RUNN, part=("p2", "묻기"))

o = d.page("one_case", "2. 묻기", "어제 한 건부터 물으면 빠진 단계가 나와요")
o.append(T(96, 206, 1700, "넓게 물었을 때", 28, GRAY))
o.append(T(266, 426, 800, "“" + e(talk("어제 처리한")[0].rstrip(".")) + "”", 34, ASK, order=1))
CASE = [("글이 와요", "단체 주문 한 건", 0), ("다시 물어요", "빠진 날짜나 시각", 1), ("여쭤봐요", "30개가 넘으면", 1), ("적어요", "종이 수첩", 0), ("보내요", "사진으로 민호 님에게", 0),
        ("또 물어봐요", "글씨를 못 읽어서", 1)]
WIDE = {0: "주문 받고", 3: "적고", 4: "전달해요"}
for k, (h, s, new) in enumerate(CASE):
    x = 96 + k * 293
    if k in WIDE:
        o.append(nbox(x, 256, 262, 104, WIDE[k], GRAY, fs=34, mono=False))
        o.append(arrow(x + 131, 368, x + 131, 512, "#B8BEC9", 1, 4, 14, dash=True))
    o.append(nbox(x, 526, 262, 190, h, MAN if new else GRAY, s, order=2 if new else 1, fs=38, mono=False, fill="#F1EDFB" if new else "#FFFFFF"))
for k in range(1, 6):
    o.append(label(96 + k * 293 - 15, 776, "그다음에는요?", ASK, 1, size=26, mono=False))
o.append(arrow(96, 822, 1820, 822, ASK, 1, 5, 18, wipe=True))
o.append(T(96, 866, 1728, "보라색 세 단계는 넓은 답에 없었어요. 30개와 글씨 이야기는 다음 장의 질문으로 들었어요.", 34, MAN, order=2))
d.save("one_case", o, "평소에 하는 일 대신 어제 처리한 주문 한 건을 처음부터 이야기해 달라고 했어요. 위의 세 마디는 넓게 물었을 때 나온 답이고, 아래 여섯 단계는 대화 전체에서 나온 답을 순서대로 놓은 거예요. 보라색 세 단계는 넓은 답에 없었어요. 어제 한 건에서는 시각이 빠져 다시 물었다는 말이 나왔고, 그다음에는요, 하고 이어서 묻자 저녁에 민호 님에게 사진을 보낸다고 답했어요. 이 주문은 24개라서 관리자께 여쭤보는 일은 없었어요. 30개가 넘을 때 여쭤보는 일과 민호 님이 글씨를 못 읽어 또 묻는 일은 다음 장의 여섯 가지를 물어서 알게 됐어요.")

SIX = [["시작 신호", "단체 주문은 어디로 들어와요?"], ["담당자", "답장은 누가 써요? 쉬는 날에는요?"], ["입력", "주문을 받으면 무엇을 어디에 적어요?"],
       ["판단", "혼자 정하지 못하고 여쭤보는 때가 있어요?"], ["예외", "최근에 거절한 주문이 있어요? 프로그램이 답하면 안 되는 질문은요?"], ["인계", "적은 내용은 누가 받아요? 받은 분이 다시 묻기도 해요?"]]
RD = read("README.md")
for a_, b_ in SIX:
    need(f"| {a_} | {b_} |", RD)
o = d.page("six", "2. 묻기", "한 건을 따라가며 물을 여섯 가지")
ry, rh = 200, 118
for k, (a_, b_) in enumerate(SIX):
    y = ry + k * rh
    hot = k >= 3
    o.append(f'<div{rise(1 if not hot else 2)}{DELAY((k % 3) * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:{rh}px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:90px;flex:none;font-size:46px;font-weight:900;color:{ASK if hot else GRAY}", str(k + 1))
             + p(f"width:260px;flex:none;font-size:40px;font-weight:700;color:{ASK if hot else INK};white-space:nowrap", a_)
             + p(f"flex:1;font-size:38px;color:{INK};white-space:nowrap", b_) + '</div>')
o.append(why("목록 없이 물으면 판단, 예외, 인계를 빠뜨리기 쉬워요", 3))
d.save("six", o, "한 건을 따라가다 빠뜨리지 않도록 이 여섯 가지를 옆에 두고 물어요. 어디로 들어와서 누가 무엇을 적는지는 대개 쉽게 답이 나와요. 혼자 정하지 못하는 일, 거절한 주문, 넘겨받은 사람이 다시 묻는 일은 묻지 않으면 먼저 말해 주지 않을 때가 많아요. 꼭 이 순서로 묻지 않아도 돼요. 실습에서는 여섯 가지를 섞어 열다섯 번 안팎으로 물어요. 다른 업무를 물을 때는 오른쪽 문장의 낱말만 바꿔요.")

o = d.page("card_code", "2. 묻기", "역할 카드를 system에 넣어 담당자로 답하게 하기")
c = Code(96, 200, 1728, src("src/manager.py", 5, 19), title="manager.py", lang="py", fs=27, sid="card_code")
o.append(c.html())
i = c.find("CARD =")
o.append(c.mark(1, i, '"manager_card.md"', SET))
o.append(c.mark(2, c.find('"system"'), '{"role": "system", "content": CARD}', SET))
o.append(c.mark(3, c.find('"role": "user"'), "question", ASK))
o.append(c.tag(3, c.find('"role": "user"'), "내 질문을 뒤에 추가", ASK, size=28))
o.append(c.tag(2, c.find('"system"'), "맨 앞에 역할 카드", MAG, size=28))
o.append(c.mark(4, c.find('"role": "assistant"'), "answer", TEAL))
o.append(c.tag(4, c.find('"role": "assistant"'), "모델의 답도 추가", TEAL, size=28))
o.append(why("역할 카드를 파일로 나눠 두면 코드를 고치지 않고 역할만 바꿔요", 5))
d.save("card_code", o, "manager.py는 LLM API와 프롬프팅 3강의 대화 코드에 역할 카드를 추가한 프로그램이에요. manager_card.md를 읽어 messages의 맨 앞에 system으로 넣고, 그 뒤에 내 질문과 모델의 답을 차례로 쌓아요. 역할 카드에는 담당자가 아는 것과 말하는 규칙이 적혀 있어요. 답을 먼저 보면 질문하는 연습이 되지 않으니, 다 물을 때까지 이 파일을 열지 마세요. 첫 답은 모델을 메모리에 올리느라 늦게 나와요. CPU만 있는 컴퓨터에서는 첫 답이 1분쯤, 그다음부터는 2~6초 걸렸어요.")

ONE = [talk("다시 물어보는 일"), talk("빼먹는 일은"), talk("혼자 정하지"), talk("그런 주문은")]
rows = [("cmd", "uv run manager.py")]
for k, (q, a) in enumerate(ONE):
    rows += [("you", "나: " + q), ("ai", "담당자: " + a)] + ([("out", "")] if k < 3 else [])
o = d.page("talk1", "2. 묻기", "30개라는 규칙과 “가끔”이라는 답")
t = Term(96, 200, 1728, rows, fs=34, title="터미널", sid="talk1")
o.append(t.html())
ig, i30, im = t.find("가끔 있어요"), t.find("30개가 넘으면"), t.find("한 달에 한두 번")
o.append(t.mark(1, i30, "30개가 넘으면", MAN, alpha=0.55))
o.append(t.box(2, ig, "가끔", OR, pad=6, width=4))
o.append(t.tag(2, ig, "몇 건 중 몇 건일까요?", OR, size=32))
o.append(t.box(3, im, "한 달에 한두 번", OR, pad=6, width=4))
o.append(t.tag(3, im, "4주면 몇 건일까요?", OR, size=32))
o.append(caption(200 + t.h + 18, "횟수를 말한 답은 표시해 두고 3파트에서 기록과 비교해요.", 3))
d.save("talk1", o, "하나씩 물으니 규칙과 횟수가 나왔어요. 합쳐서 30개가 넘으면 관리자께 여쭤본다는 규칙은 카드에 적을 수 있어요. 하지만 가끔이나 한 달에 한두 번은 사람마다 다르게 쓰는 말이라 직접 세어 봐야 해요. 주황 상자로 표시한 두 답은 3파트에서 기록과 비교해요. 답을 듣고 얼마나 자주 있는지 이어서 물어본 것도 눈여겨보세요. 화면에는 문답 네 개만 골라 빈 줄로 나눠 적었어요.")

TWO = [(talk("거절한 주문"), "바로 다음 날", "받지 않는 날짜가 있어요"), (talk("프로그램이 답하면"), "알레르기나 피해야 하는 소재", "꼭 사람이 답할 일이에요"),
       (talk("누가 받아요"), "제작 담당 민호 씨", "넘겨받는 사람을 찾았어요"), (talk("받은 분이"), "글씨를 못 읽어서", "받는 사람의 불편이에요")]
o = d.page("talk2", "2. 묻기", "넘겨받는 사람의 일까지 물었을 때 나온 답")
for k, ((q, a), w, n_) in enumerate(TWO):
    y = 208 + k * 190
    o.append(T(96, y, 1160, "나: " + e(q), 30, ASK, order=k + 1))
    o.append(T(96, y + 50, 1190, f'<span style="color:{MAN};font-size:30px">담당자:</span> ' + hls(a, [(w, MAN)], k + 1), 34, INK, order=k + 1))
    o.append(arrow(1270, y + 82, 1340, y + 82, MAN, k + 1, 5, 16))
    o.append(T(1366, y + 56, 458, n_, 36, MAN, order=k + 1, wrap=False))
    if k < 3:
        o.append(rect(96, y + 156, 1728, 2, LINE, r=0))
d.save("talk2", o, "예외와 인계를 물어서 얻은 답이에요. 최근에 거절한 주문을 물으니 스탬프에는 받지 않는 날짜가 있었어요. 언제까지 받는지 이어서 물으니, 이름을 새기는 데 이틀이 걸려서 이틀 전까지만 받는다고 했어요. 이 문답은 화면에서 뺐어요. 알레르기나 피해야 하는 소재 이야기는 담당자가 직접 전화해요. 받은 분도 다시 묻는지 물었을 때는 민호 님이 수첩 글씨를 못 읽는다는 이야기가 나왔어요. 담당자가 겪는 불편이 아니라서 묻기 전에는 말하지 않았어요. 오른쪽 보라 글씨는 들으면서 적은 메모예요.")

q, a = talk("평균 몇 분")
o = d.page("unknown", "2. 묻기", "“잘 모르겠어요”라는 답은 직접 잴 목록에 적어요")
o.append(says(1084, 206, 740, 124, e(q), ASK, 42))
o.append(face(944, 212, "나", ASK, 112))
o.append(face(96, 350, "담당자", MAN, 120))
o.append(says(248, 340, 620, 140, e(a), MAN, 56, 1))
UNK = [["“가끔 있어요”", "날짜나 시각이 빠진 주문은 몇 건인가요?", "기록에서 세어 봐요"], ["“한 달에 한두 번”", "30개가 넘는 주문은 몇 건인가요?", "기록에서 세어 봐요"],
       ["“그건 잘 모르겠어요”", "답장 하나에 몇 분이 드나요?", "하루만 재 봐요"]]
need("하루만 재 보기", read("example/work_card.md"))
o.append(table(96, 526, 1728, [("들은 말", 560), ("알고 싶은 것", 768), ("어떻게 알아내나요", 400)], UNK, fs=36, rowh=108,
               colors={(0, 0): MAN, (1, 0): MAN, (2, 0): MAN, (0, 2): REC, (1, 2): REC, (2, 2): ASK}, attrs=STAGGER(2, 120)))
d.save("unknown", o, "모른다는 답을 들으면 직접 알아볼 목록에 적어요. 답장 하나에 몇 분이 드는지는 매일 답장을 쓰는 담당자도 몰랐어요. 대충이라도 말해 달라고 하면 짐작으로 답한 숫자를 사실로 적게 되니 다음 질문으로 넘어가요. 앞에서 표시한 가끔과 한 달에 한두 번도 이 목록에 넣어요. 위의 두 줄은 주문 기록이 있어서 바로 셀 수 있어요. 답장을 쓰는 시간은 기록에 없으니 하루 동안 직접 재야 해요.")

# =====================================================================================================================
# part 3: 기록과 비교하기
# =====================================================================================================================
o = d.page("columns", "3. 기록과 비교하기", "첫 답장 시간과 확정 시간이 따로 있는 기록")
COLS = [("no", "번호", 110), ("received", "주문 글이 온 시각", 330), ("product", "상품", 220), ("qty", "개수", 120), ("first_reply_min", "첫 답장까지 분", 280),
        ("asked_again", "다시 물은 횟수", 240), ("confirm_min", "확정까지 분", 220), ("maker_asked", "제작 담당이<br>다시 물었나", 208)]
if list(ORDERS[0]) != [k for k, _, _ in COLS]:
    raise ValueError("orders.csv columns changed")
KEYC = {"first_reply_min": REC, "asked_again": ASK, "confirm_min": REC}
hx = [96 + sum(w for _, _, w in COLS[:k]) for k in range(len(COLS) + 1)]
for k, (key, mean, w) in enumerate(COLS):
    o.append(T(hx[k], 206, w - 10, key, 24 if len(key) < 15 else 24, KEYC.get(key, INK), mono=True, wrap=False))
    o.append(T(hx[k], 246, w - 24, mean, 24, SUB, 400, lh=1.35))
RY, RH = 332, 84
for r in range(6):
    y = RY + r * RH
    hot = r == 3
    cells = "".join(p(f"width:{w}px;flex:none;font-family:{MONO};font-size:32px;color:{KEYC.get(key, INK)};font-weight:{700 if key in KEYC else 400};white-space:nowrap",
                      e(ORDERS[r][key][5:] if key == "received" else ORDERS[r][key])) for key, _, w in COLS)
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:{RH}px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">{cells}</div>')
row = ORDERS[3]
o.append(outline(1, 80, RY + 3 * RH - 2, 1760, RH + 6, ASK, 5))
o.append(T(96, RY + 6 * RH + 22, 1728, f"4번 {row['product']} 주문: 첫 답장은 {row['first_reply_min']}분 만에 나갔지만, { {'2': '두'}[row['asked_again']] } 번 다시 묻고 확정까지 {row['confirm_min']}분 걸렸어요.", 34, ASK, order=2))
d.save("columns", o, "orders.csv의 한 줄이 단체 주문 한 건이에요. 2월 9일부터 3월 8일까지 4주 동안 105건이 있고, 화면에는 처음 여섯 줄만 보여요. 자리를 줄이려고 시각에서 연도는 뺐어요. first_reply_min은 첫 답장까지, confirm_min은 주문을 확정할 때까지 걸린 시간이에요. 두 열이 따로 있어서 무엇이 늦는지 나눠 볼 수 있어요. 4번 주문은 첫 답장이 6분 만에 나갔지만 두 번 다시 물었고, 확정까지 318분이 걸렸어요. maker_asked는 제작 담당이 다시 물었으면 1이에요. 한 줄만으로는 판단할 수 없으니 다음 두 장에서 105건을 모두 세어 봐요.", part=("p3", "기록과 비교하기"))

o = d.page("base_code", "3. 기록과 비교하기", "조건으로 주문을 골라 몇 건인지 세어 봐요")
c = Code(96, 200, 1728, src("src/baseline.py", 8, 11), title="baseline.py", lang="py", fs=32, path="8~11줄", sid="base_code")
o.append(c.html())
o.append(c.mark(1, 0, '"asked_again"] >= 1', ASK))
o.append(c.tag(1, 0, "한 번이라도 다시 물은 주문", ASK, size=28))
o.append(c.tag(1, 1, "한 번에 다 적힌 주문", OK, size=28))
o.append(c.mark(2, 2, '"qty"] > 30', MAN, alpha=0.6))
o.append(c.tag(2, 2, "관리자께 여쭤보는 주문", MAN, size=28))
c2 = Code(96, 200 + c.h + 32, 1728, src("src/baseline.py", 16, 20), title="baseline.py", lang="py", fs=32, path="16~20줄", sid="base_code")
o.append(c2.html())
o.append(c2.box(3, 0, "len(missing) / total:.0%", BL, pad=5, width=4))
o.append(c2.box(4, 4, "missing['confirm_min'].median()", BL, pad=5, width=4))
o.append(c2.tag(4, 4, "가운데 값", BL, size=30))
o.append(why("담당자가 말한 조건 그대로 세어야 말과 기록을 비교할 수 있어요", 5))
d.save("base_code", o, "baseline.py에는 대화에서 들은 조건을 코드로 옮겨 적었어요. 데이터 분석 1강에서 배운 조건으로 행 고르기를 써요. asked_again이 1 이상이면 다시 물은 주문이고, 0이면 한 번에 다 적힌 주문이에요. qty가 30보다 크면 담당자가 관리자께 여쭤보는 주문이에요. 아래 코드에서는 len으로 건수를 세고, 전체 건수로 나눈 값을 .0%로 적어 백분율로 보여 줘요. median은 가운데 값을 구해요. 결과를 보기 전에, 105건 가운데 다시 물은 주문이 몇 건일지 먼저 예상해 보세요.")

o = d.page("base_out", "3. 기록과 비교하기", "105건 중 46건은 고객에게 다시 물었어요")
rows = [("cmd", "uv run baseline.py")] + out_rows(OUT)
t = Term(96, 200, 1728, rows, fs=35, title="터미널", sid="base_out")
o.append(t.html())
i1, i2, i3, i4 = t.find("첫 답장까지"), t.find("다시 물은 주문 46건"), t.find("다시 물은 주문 185분"), t.find("30개가 넘는")
o.append(t.mark(1, i2, "46건 / 105건 (44%)", BL, alpha=0.7))
o.append(t.tag(1, i2, "“가끔”이라던 일이에요", PUR, size=32))
o.append(t.mark(2, i1, "10분", BL, alpha=0.7))
o.append(t.mark(2, i3, "185분", BL, alpha=0.7))
o.append(t.tag(2, i3, "첫 답장은 10분인데 확정은 세 시간 남짓", BL, size=32))
o.append(t.mark(3, i4, "10건", BL, alpha=0.7))
o.append(t.tag(3, i4, "“한 달에 한두 번”이라던 주문이에요", PUR, size=32))
o.append(caption(200 + t.h + 22, "가운데 값은 작은 것부터 늘어놓았을 때 한가운데 있는 값이에요. 아주 오래 걸린 주문이 있어도 크게 바뀌지 않아요.", 3, size=30))
d.save("base_out", o, "다시 물은 주문은 105건 가운데 46건, 44%예요. 담당자가 가끔이라고 한 일이에요. 한 달에 한두 번이라던 30개 넘는 주문은 4주에 10건이었어요. 첫 답장은 가운데 값으로 10분, 다시 물은 주문의 확정은 185분이에요. 500분 넘게 걸린 주문이 두 건 있어서 평균은 215분으로 올라가요. 이런 주문 몇 건에 크게 바뀌지 않도록 평균 대신 가운데 값을 썼어요. 맨 아랫줄은 제작 담당이 다시 물은 주문이고 17건, 16%예요. 다음 두 장에서 담당자의 말과 하나씩 비교해요.")

o = d.page("claim", "3. 기록과 비교하기", "담당자의 “가끔”은 기록에서 44%였어요")
again = [int(r["asked_again"]) >= 1 for r in ORDERS]
need(f"{sum(again)}건 / {len(ORDERS)}건 (44%)", OUT)
o.append(T(96, 200, 780, "“" + e(talk("빼먹는 일은")[1].rstrip(".")) + "”", 40, MAN))
o.append(T(96, 262, 780, f'{len(ORDERS)}건 중 {sum(again)}건, <span style="font-size:72px">44%</span>', 44, REC, order=1, lh=1.3))
g = "".join(rect(96 + (k % 15) * 52, 392 + (k // 15) * 52, 44, 44, REC if hit else "#DAD7CE", r=8) for k, hit in enumerate(again))
o.append(f'<div{WIPE(1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">{g}</div>')
o.append(T(96, 764, 780, "네모 하나가 주문 한 건, 파란색이 다시 물은 주문", 26, SUB, 400, order=1))
RX = 1010
bigs = {}
for r in ORDERS:
    if int(r["qty"]) > 30:
        bigs[r["received"][:10]] = bigs.get(r["received"][:10], 0) + 1
need(f"30개가 넘는 주문 {sum(bigs.values())}건", OUT)
o.append(T(RX, 200, 814, "“" + need("한 달에 한두 번", talk("그런 주문은")[1]) + "”", 40, MAN))
o.append(T(RX, 262, 814, f'4주에 <span style="font-size:72px">{sum(bigs.values())}건</span>', 44, REC, order=2, lh=1.3))
import datetime  # noqa: E402
day0 = datetime.date(2026, 2, 9)
CW, CH = 116, 80
cells = ""
for k in range(28):
    day = day0 + datetime.timedelta(days=k)
    n_ = bigs.get(day.isoformat(), 0)
    x, y = RX + (k % 7) * CW, 424 + (k // 7) * (CH + 4)
    cells += rect(x, y, CW - 8, CH - 4, REC if n_ else "#E7E4DB", r=8)
    if n_:
        cells += T(x, y + 10, CW - 8, str(n_), 38, "#FFFFFF", align="center", mono=True)
for k, w in enumerate("월화수목금토일"):
    cells += T(RX + k * CW, 384, CW - 8, w, 24, SUB, align="center")
o.append(f'<div{fade(2)} style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">{cells}</div>')
o.append(T(RX, 764, 814, "2월 9일부터 4주, 30개가 넘는 주문이 온 날과 건수", 26, SUB, 400, order=2))
o.append(rect(96, 830, 1728, 2, LINE, r=0))
o.append(T(96, 852, 1728, f'<span style="color:{MAN}">“{e(talk("몇 건쯤")[1].rstrip("."))}”</span>는 평균 {need("3.8건", OUT)}으로 맞았어요. 가장 많은 날은 {need("8건", OUT)}이에요.', 34, INK, order=3))
d.save("claim", o, "왼쪽 네모 하나가 주문 한 건이고, 주문이 온 순서대로 놓았어요. 담당자가 가끔이라고 한 일이 105건 가운데 46건이에요. 오른쪽은 30개가 넘는 주문이 온 날이에요. 한 달에 한두 번이라고 했지만 4주에 10건이었고, 2월 27일 금요일에는 하루에 네 건이 왔어요. 매일 하는 일은 하나하나 기억하지 않아서 실제보다 적게 말하기 쉬워요. 하루에 서너 건처럼 맞은 답도 있어요. 기록이 틀렸을 수도 있으니, 차이가 나는 주문을 보여 주며 담당자에게 다시 물어요.")

o = d.page("wait", "3. 기록과 비교하기", "첫 답장은 10분, 다시 물은 주문의 확정은 185분")
need("첫 답장까지 가운데 값 10분", OUT), need("한 번에 다 적힌 주문 10분", OUT), need("다시 물은 주문 185분", OUT)
BX, SC = 420, 1180 / 185
o.append(T(96, 212, 900, "첫 답장까지", 32, SUB))
o.append(T(96, 408, 900, "확정까지", 32, SUB))
for y, lab, v, col, k in ((266, "모든 주문", 10, REC, 1), (462, "다 적힌 주문", 10, REC, 2), (606, "다시 물은 주문", 185, BAD, 3)):
    o.append(T(96, y + 26, BX - 96 - 28, lab, 34, INK, align="right", wrap=False))
    o.append(f'<div{WIPE(k)} style="position:absolute;left:{BX}px;top:{y}px;width:{v * SC:.0f}px;height:100px;border-radius:8px;background:{col}"></div>')
    o.append(T(BX + v * SC + 22, y + 14, 180, f"{v}분", 48, col, order=k, wrap=False))
o.append(T(BX + 40, 606 + 26, 1100, "다시 묻고, 고객의 답을 기다리는 시간", 34, "#FFFFFF", order=3))
o.append(rect(96, 392, 1728, 2, LINE, r=0))
o.append(T(96, 792, 1728, "첫 답장만 빠르게 하는 챗봇은 맨 위의 10분을 줄여요. 185분은 거의 그대로예요.", 38, INK, order=4))
o.append(T(96, 866, 1728, "세 막대는 모두 가운데 값이고, 같은 눈금으로 그렸어요.", 26, SUB, 400))
d.save("wait", o, "관리자는 답장이 늦다고 했지만 기록에서 늦은 것은 확정이에요. 첫 답장은 가운데 값으로 10분이면 나가고, 한 번에 다 적힌 주문은 확정도 10분이면 끝나요. 다시 물은 주문만 185분, 세 시간 남짓 걸려요. 다시 묻고 고객의 답을 기다리는 시간이 더해지기 때문이에요. 첫 답장을 바로 보내는 챗봇은 맨 위의 짧은 막대만 줄여요. 빠진 것을 한 번에 묻거나 처음부터 빠지지 않게 하면 긴 막대를 줄일 수 있어요. 어떤 방법을 쓸지는 2강에서 골라요.")

# =====================================================================================================================
# part 4: 업무 카드
# =====================================================================================================================
CARD = read("example/work_card.md")
SEC = {}
cur = "top"
for line in CARD.split("\n"):
    if line.startswith("## "):
        cur = line[3:]
    elif line.strip() and not line.startswith("# "):
        SEC.setdefault(cur, []).append(line)


def item(sec, word):
    hit = [x for x in SEC[sec] if word in x]
    if len(hit) != 1:
        raise ValueError(f"{word}: {len(hit)} lines")
    body, tail = re.match(r"(?:- |\d\. )?(.*?)(?: (\([^()]*\)))?$", hit[0]).groups()
    return body, tail


o = d.page("three", "4. 업무 카드", "확인한 것에는 출처를, 추측에는 확인할 방법을")
LANE = [("확인한 것", OK, item("확인한 것", "105건 중 46건"), "출처를 적어요"), ("추측", ASK, item("추측", "한 번에 물으면"), "확인할 방법을 적어요"),
        ("모르는 것", SLATE, item("모르는 것", "드는 시간"), "물을 사람이나<br>잴 것을 적어요")]
for k, (h, col, (body, tail), rule) in enumerate(LANE):
    y = 212 + k * 246
    o.append(rect(96, y, 12, 200, col, r=6, attrs=fade(k + 1)))
    o.append(T(140, y + 26, 320, h, 46, col, order=k + 1, wrap=False))
    o.append(T(140, y + 102, 330, rule, 28, SUB, 400, order=k + 1))
    o.append(T(500, y + 28, 1324, e(body), 42, INK, order=k + 1, lh=1.4))
    o.append(T(500, y + 104, 1324, hl(tail, col, k + 1, 0.22), 40, col, order=k + 1, lh=1.4))
    if k < 2:
        o.append(rect(96, y + 222, 1728, 2, LINE, r=0))
if any(sw(x_[2][0], 42, True) > 1324 for x_ in LANE):
    warn("three", "a card line wraps")
d.save("three", o, "업무 카드에서는 확인한 것, 추측, 모르는 것을 나눠 적어요. 확인한 것에는 담당자 말인지 기록인지 출처를 붙여요. 한 번에 물으면 확정이 빨라질 거라는 말은 그럴듯하지만 아직 해 보지 않은 추측이에요. 확인한 것과 섞어 적으면 카드를 읽는 사람이 사실로 받아들여요. 그래서 추측 옆에는 무엇을 보면 알 수 있는지 적어요. 담당자도 몰랐던 답장 시간은 모르는 것에 적고, 잴 방법을 붙여요. 세 줄 모두 예시 답안에서 옮겼어요.", part=("p4", "업무 카드"))

o = d.page("flow", "4. 업무 카드", "주문 한 건에서 다시 묻는 일이 생기는 두 곳")
LY = [204, 390, 576, 762]
for k, (who, col) in enumerate((("고객", ASK), ("담당자", MAN), ("관리자", MAN), ("제작 담당", MAN))):
    o.append(rect(96, LY[k], 1728, 174, "#FFFFFF" if k % 2 == 0 else "#EFEDE6", r=12))
    o.append(T(124, LY[k] + 60, 180, who, 36, col, wrap=False))
BW, BH = 340, 118
STEP = [(330, 0, "1 글 보내기", "카카오톡 채널", ASK), (330, 1, "2 읽고 다시 묻기", "빠진 것이 있으면", MAN), (850, 2, "3 정하기", "30개가 넘으면", MAN),
        (1130, 1, "4 수첩에 적기", "종이 수첩에 다섯 가지", MAN), (1130, 3, "5 사진 받기", "저녁에 수첩 사진", MAN)]
for w in ("카카오톡 채널", "다시 물어요", "30개가 넘으면", "종이 수첩", "수첩 사진"):
    need(w, "\n".join(SEC["일의 순서"]))
for k, (x, ln, h, s, col) in enumerate(STEP):
    o.append(nbox(x, LY[ln] + 28, BW, BH, h, col, s, order=[1, 1, 2, 2, 3][k], fs=34, mono=False))
mid = LY[1] + 28 + BH / 2
o.append(arrow(420, LY[0] + 150, 420, LY[1] + 22, GRAY, 1))
o.append(curve(f"M560,{LY[1] + 26} L560,{LY[0] + 156}", BAD, 4, False, 6, (560, LY[0] + 152, -90)))
o.append(T(700, LY[0] + 62, 760, "105건 중 46건은 고객에게 다시 물어요", 34, BAD, order=4, wrap=False))
o.append(arrow(676, mid, 1122, mid, GRAY, 2))
o.append(T(676, mid - 48, 446, "30개까지는 바로", 26, GRAY, order=2, align="center"))
o.append(curve(f"M500,{LY[1] + 150} L500,{LY[2] + 87} L842,{LY[2] + 87}", GRAY, 2, False, 5, (842, LY[2] + 87, 0)))
o.append(T(520, LY[2] + 96, 320, "4주에 10건", 28, REC, order=2, wrap=False))
o.append(curve(f"M1194,{LY[2] + 87} L1300,{LY[2] + 87} L1300,{LY[1] + 154}", GRAY, 2, False, 5, (1300, LY[1] + 152, -90)))
o.append(arrow(1390, LY[1] + 150, 1390, LY[3] + 22, GRAY, 3))
o.append(curve(f"M1478,{LY[3] + 87} C1600,{LY[3] + 87} 1600,{LY[1] + 87} 1480,{LY[1] + 87}", BAD, 4, False, 6, (1478, LY[1] + 87, 180)))
o.append(T(1590, LY[2] + 38, 230, "17건은<br>다시 물어요", 34, BAD, order=4, lh=1.35))
need("17건 / 105건", OUT)
d.save("flow", o, "예시 답안에 적은 다섯 단계를 사람별로 놓았어요. 고객이 글을 보내면 담당자가 읽고, 빠진 것이 있으면 고객에게 다시 물어요. 30개까지는 담당자가 바로 수첩에 적고, 넘으면 관리자께 여쭤본 뒤에 적어요. 저녁에는 수첩 사진을 제작 담당에게 보내요. 빨간 화살표 두 개는 일이 앞으로 가지 못하고 다시 묻는 곳이에요. 105건 가운데 46건은 고객에게 다시 물었고, 17건은 제작 담당이 담당자에게 다시 물었어요. 다른 사람에게 물을 때마다 답을 기다리는 시간이 생겨요. 2강에서는 다섯 단계를 하나씩 보며 누가 할지 골라요.")


def src_color(line):
    """A card line with its source or check in the last parentheses colored."""
    m = re.match(r"(- |\d\. |> )?(.*?)( \([^()]*\))?$", line)
    pre, body, tail = m.groups()
    col = {"기록": REC, "담당자 말": MAN}.get((tail or "").strip(" ()").split(",")[0], SUB)
    dot_ = "" if not pre or pre == "> " else (pre if pre[0].isdigit() else "· ")
    return e(dot_) + e(body) + (f' <span style="color:{col};font-weight:700">{e(tail.strip())}</span>' if tail else "")


def sheet_col(x, y, w, secs, fs):
    out = ""
    for h, col, lines in secs:
        out += p(f"margin-top:{0 if not out else 20}px;font-size:{fs + 5}px;font-weight:900;line-height:1.5;color:{col}", h) if h else ""
        out += "".join(p(f"font-size:{fs}px;line-height:1.52;color:{INK};word-break:keep-all;white-space:normal{'' if x_.startswith('> ') else ';padding-left:20px;text-indent:-20px'}", src_color(x_)) for x_ in lines)
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">{out}</div>'


o = d.page("card", "4. 업무 카드", "출처를 붙여 채운 업무 카드 한 장")
o.append(rect(96, 186, 1728, 756, "#FFFFFF", LINE, 16, 2))
o.append(T(132, 206, 600, e(CARD.split("\n")[0][2:]), 30, INK))
o.append(sheet_col(132, 264, 600, [("", INK, SEC["top"]), ("일의 순서", INK, SEC["일의 순서"]), ("다시 쓴 문제", OK, SEC["다시 쓴 문제"])], 24))
o.append(rect(764, 212, 2, 704, LINE, r=0))
o.append(sheet_col(800, 206, 996, [("확인한 것", OK, SEC["확인한 것"]), ("추측", ASK, SEC["추측"]), ("모르는 것", SLATE, SEC["모르는 것"])], 24))
o.append(why("출처가 있으면 틀렸을 때 누구에게 묻고 무엇을 다시 셀지 알아요", 2))
d.save("card", o, "예시 답안으로 채운 업무 카드예요. 왼쪽에는 들은 문제와 받은 해결책, 일의 순서, 다시 쓴 문제가 있고, 오른쪽에는 확인한 것, 추측, 모르는 것이 있어요. 파란 글씨는 기록에서 센 것이고 보라 글씨는 담당자에게 들은 것이에요. 슬라이드에서 뺀 문답은 교안에 모두 있어요. 내 카드에 없는 줄이 있으면 어떤 질문을 했을 때 들을 수 있었을지 적어 보세요. 거절한 주문의 수는 기록에 남기지 않아서 모르는 것에 적었어요.")

o = d.page("restate", "4. 업무 카드", "다시 쓴 문제 문장에는 챗봇이 없어요")
o.append(T(96, 204, 1728, "처음 부탁", 28, GRAY))
o.append(T(96, 246, 1728, e(REQ1 + " " + REQ2), 44, GRAY, 400))
new = SEC["다시 쓴 문제"][0][2:]
CUT = [("어떤 때", "단체 주문의 44%는", ASK), ("무엇 때문에", "날짜나 시각 같은 것이 빠져 있어서,", BAD), ("누가", "담당자가 다시 묻고 확정하기까지", MAN), ("얼마나", "가운데 값으로 185분이 걸려요.", REC)]
if " ".join(x[1] for x in CUT) != new:
    raise ValueError("the rewritten problem changed: " + new)
o.append(rect(96, 350, 1728, 2, LINE, r=0))
for k, (lab, body, col) in enumerate(CUT):
    y = 392 + k * 118
    o.append(T(96, y + 20, 280, lab, 36, col, order=k + 1, wrap=False))
    o.append(T(400, y, 1424, e(body), 66, INK, order=k + 1, wrap=False, lh=1.35))
o.append(caption(886, "해결책은 아직 적지 않았어요. 2강에서 이 문장을 보고 방법을 골라요.", 5, size=34))
d.save("restate", o, "처음 부탁을 어떤 때, 무엇 때문에, 누가, 얼마나 불편한지가 담긴 한 문장으로 다시 써요. 위의 회색 글씨는 관리자의 말이고, 아래 네 줄을 이으면 카드 맨 끝의 문제 문장이 돼요. 챗봇이라는 해결책이 빠졌기 때문에 주문 양식을 고치는 방법과 빠진 것을 한 번에 묻는 방법을 함께 비교할 수 있어요. 숫자가 있으니 고친 뒤에 나아졌는지도 잴 수 있어요. 실제 업무에서는 이 문장을 담당자에게 읽어 주고 틀린 곳을 물어요. 작은 모델은 긴 글을 읽어 주면 틀린 곳이 있어도 맞다고 답하기 쉬우니, 실습에서는 가장 자신 없는 사실 하나만 골라 물어요.")

# =====================================================================================================================
# part 5: 실제 상황
# =====================================================================================================================
o = d.page("real", "5. 실제 상황", "앞으로 할 일보다 지난주에 한 일을 물어요")
PAIR = [("있으면 쓰실 거예요?", "지난주에 그 일을 몇 번 하셨어요?", "예의로 “네”라고 답하기 쉬워요", "횟수가 나와요"), ("좋을 것 같아요?", "지난주에 가장 오래 걸린 한 건은요?", "지금 일하는 방식을 알 수 없어요", "오래 걸린 이유가 나와요"),
        ("업무를 설명해 주세요.", "어제 처리한 한 건을 처음부터 이야기해 주세요.", "짧게 정리한 답만 나와요", "빠졌던 단계가 나와요")]
o.append(T(96, 208, 700, "묻지 않는 말", 32, BAD))
o.append(T(860, 208, 900, "이렇게 물어요", 32, OK))
for k, (bad, good, res, got) in enumerate(PAIR):
    y = 276 + k * 200
    o.append(rect(96, y, 1728, 2, LINE, r=0))
    o.append(T(96, y + 34, 700, f'<span{MARK(k + 1)} style="text-decoration:line-through;text-decoration-color:{BAD};text-decoration-thickness:4px">{e(bad)}</span>', 42, SUB))
    o.append(T(96, y + 104, 700, res, 30, BAD, 400, order=k + 1))
    o.append(arrow(740, y + 64, 822, y + 64, OK, k + 1, 5, 16))
    o.append(T(860, y + 32, 964, e(good), 46, INK, order=k + 1))
    o.append(T(860, y + 104, 964, got, 30, OK, 400, order=k + 1))
o.append(caption(890, "들은 말이 기록과 다르면 그 주문을 보여 주며 어떤 일이 있었는지 물어요.", 4, size=34))
d.save("real", o, "실제 담당자에게는 지난주에 한 일을 물어요. 만들면 쓰실 거냐고 물으면 예의로 좋다고 답하기 쉽고, 그 답만 믿고 만들면 아무도 쓰지 않을 수 있어요. 지난주에 몇 번 했는지, 무엇이 가장 오래 걸렸는지는 기억이나 기록을 보고 답할 수 있어요. 들은 말이 기록과 다르더라도 틀렸다고 말하지 마세요. 이 주문은 기록에 이렇게 적혀 있는데 어떤 일이 있었는지 물으면, 몰랐던 규칙을 들을 때가 많아요. 묻기 전에는 왜 묻는지, 누가 보는지, 언제까지 보관하는지 알리고 동의를 받아요. 자세한 내용은 교안의 실무에서 쓰는 방식에 있어요.", part=("p5", "실제 상황"))

BLANK = [l[3:] for l in read("src/work_card.md").split("\n") if l.startswith("## ")]
o = d.page("mine", "5. 실제 상황", "내 주변의 일로 빈 카드 채우기")
o.append(rect(96, 200, 800, 744, "#FFFFFF", LINE, 16, 2))
o.append(T(136, 220, 720, "업무 카드: 내가 고른 일", 34, INK))
HC = {"확인한 것": OK, "추측": ASK, "모르는 것": SLATE}
yy = 288
for t_ in ("들은 문제", "받은 해결책"):
    need(f"- {t_}:", read("src/work_card.md"))
    o.append(T(136, yy, 240, t_, 28, SUB, wrap=False))
    o.append(rect(330, yy + 38, 526, 2, "#C9C5BA", r=0))
    yy += 56
yy += 10
for h in BLANK:
    o.append(T(136, yy, 700, h, 28, HC.get(h, INK), wrap=False))
    o.append(rect(136, yy + 84, 720, 2, "#C9C5BA", r=0))
    yy += 104
DO = [("묻기", ASK, "그 일을 매일 하는 분께 10분만 부탁해요.<br>어제 한 건부터 따라가며 물어요."), ("세기", REC, "기록에서 횟수와 시간을 세어 봐요.<br>기록이 없으면 이번 주에 온 열 건만 적어요."),
      ("적기", OK, "세 가지로 나눠 적고, 문제 문장을 다시 써요.<br>그 문장을 담당자에게 읽어 줘요.")]
for k, (h, col, s) in enumerate(DO):
    y = 212 + k * 206
    o.append(badge(960, y, k + 1, col, k + 1, 68))
    o.append(T(1056, y + 2, 768, h, 44, col, order=k + 1, lh=1.4))
    o.append(T(1056, y + 72, 768, s, 34, INK, 400, order=k + 1))
o.append(rect(960, 838, 864, 2, LINE, r=0))
o.append(T(960, 856, 864, "고를 만한 일: 학원 상담 전화, 동아리 물품 대여, 부모님 가게의 예약", 30, SUB, order=4))
d.save("mine", o, "내 주변의 일 하나를 골라 같은 카드를 채워 보세요. 왼쪽은 실습 폴더의 빈 카드와 항목이 같아요. 먼저 그 일을 매일 하는 분께 10분만 부탁해 어제 한 건을 따라가며 물어요. 그다음 기록에서 횟수와 시간을 세어 봐요. 기록이 없으면 이번 주에 온 열 건의 시작과 끝 시각만 적어도 돼요. 마지막으로 문제 문장을 다시 쓰고 담당자에게 읽어 줘요. 이름과 전화번호처럼 누구인지 알 수 있는 정보나 건강처럼 민감한 내용은 카드에 적지 않아요.")

# =====================================================================================================================
# closing
# =====================================================================================================================
d.trouble([["ConnectionError", "Ollama가 꺼져 있어요", "Ollama 앱을 켜고 다시 실행해요"],
           ["model '…' not found", "모델을 받지 않았어요", '<span style="font-family:' + MONO.replace("'", "&#39;") + ';font-size:21px">ollama pull qwen3:4b-instruct-2507-q4_K_M</span>'],
           ["Failed to spawn: baseline.py", "파일이 없는 폴더예요", "<span style=\"font-family:" + MONO.replace('"', "&quot;") + "\">cd ~/bulk-orders</span>로 이동해 실행해요"],
           ["\"그건 잘 모르겠어요\"만 나와요", "역할 카드에 없는 것을 물었어요", "모르는 것에 적고 다음 질문으로 가요"],
           ["\"어떤 게 궁금하세요?\"만 나와요", "질문이 넓어요", "여섯 가지 가운데 하나만 골라 물어요"],
           ["앞에서 한 답과 다른 말을 해요", "작은 모델이라 답이 바뀌어요", "한 번 더 묻고 기록과 비교해요"]],
          "오류 메시지가 나오면 위의 세 줄을, 답이 이상하면 아래 세 줄을 확인해요. ConnectionError는 Ollama가 꺼져 있을 때 나와요. 모델이 없다는 메시지가 나오면 pull 명령으로 모델을 받아요. Failed to spawn은 지금 폴더에 그 파일이 없다는 뜻이니 bulk-orders 폴더인지 확인해요. 잘 모르겠다는 답은 오류가 아니라, 역할 카드에 없는 것을 물었을 때 나와요. 작은 모델은 앞에서 한 말과 다르게 답할 때도 있으니, 한 번 더 묻고 기록과 비교해요.",
          cols=(("메시지·증상", 620), ("원인", 480), ("해결", 628)), fs=28, rowh=112)
d.cheatsheet("담당자에게 묻고 업무 카드를 쓰는 법",
             ("묻기", ASK, [("시작 신호", "어디로 들어와요?"), ("담당자", "누가 해요? 쉬는 날에는요?"), ("입력", "무엇을 어디에 적어요?"), ("판단", "혼자 정하지 못하는 때는요?"),
                          ("예외", "최근에 거절한 것은요? 프로그램이 답하면 안 되는 것은요?"), ("인계", "누가 받아요? 받은 분이 다시 묻기도 해요?"), ("그다음에는요?", "어제 한 건을 끝까지 따라가기")]),
             ("세고 적기", REC, [("uv run manager.py", "담당자와 대화하고 interview.md에 저장하기"), ("uv run baseline.py", "4주 기록에서 기준 숫자 세기"), ('df[df["열"] >= 1]', "조건에 맞는 주문만 고르기"),
                             (".median()", "가운데 값"), ('f"{0.438:.0%}"', "비율을 44%로 적기"), ("(담당자 말), (기록)", "확인한 것에 붙이는 출처"), ("문제 문장", "어떤 때, 무엇 때문에, 누가, 얼마나")]),
             "왼쪽은 물을 때, 오른쪽은 세고 적을 때 보는 표예요. 여섯 가지 질문은 낱말만 바꾸면 다른 업무에도 쓸 수 있어요. 들은 말과 센 숫자는 출처를 붙여 따로 적어요. 기준 숫자에는 언제부터 언제까지 어떻게 셌는지도 함께 적어 두세요. 나중에 같은 방법으로 다시 재야 나아졌는지 알 수 있어요. 다음 강의에는 오늘 쓴 업무 카드를 가져와요. 다섯 단계를 하나씩 보며 없앨지, 규칙으로 할지, 모델이나 사람에게 맡길지 골라요.",
             kw=(240, 330))

PARTS = [("Lightbulb", MAN, "들어가기", "request", "big"), ("Chat", ASK, "묻기", "ask_wide", "unknown"), ("Database", REC, "기록과 비교하기", "columns", "wait"),
         ("Search", OK, "업무 카드", "three", "restate"), ("Star", SLATE, "실제 상황", "real", "mine")]
WANT = ["cover", "toc", "request", "split", "big", "ask_wide", "one_case", "six", "card_code", "talk1", "talk2", "unknown", "columns", "base_code", "base_out",
        "claim", "wait", "three", "flow", "card", "restate", "real", "mine", "trouble", "cheatsheet"]
d.finish(WANT, PARTS, "오늘은 다섯 파트로 진행해요. 1파트에서는 관리자의 부탁을 문제와 해결책으로 나눠요. 2파트에서는 담당자에게 묻고, 넓은 질문과 어제 처리한 한 건부터 묻는 질문의 답이 어떻게 다른지 확인해요. 3파트에서는 들은 말을 4주 주문 기록과 비교해요. 4파트에서는 업무 카드 한 장을 채우고 문제 문장을 다시 써요. 5파트에서는 실제 담당자에게 물을 때 쓸 말을 정리해요.",
         wrap_label="막힐 때 보는 표와 한 장 요약이에요.")
