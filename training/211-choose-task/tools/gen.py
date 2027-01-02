"""Generates every slide of "맡길 일과 맡기지 않을 일 고르기" (AI 에이전트 실무 2강) and slides/deck.json.

Story: the admin asked for a chatbot that does everything. Part 1 shows what one wrong step costs when all five steps sit
in one chatbot, and the six things a step can become (remove, a notice, a rule, one model call, an agent, a person).
Part 2 picks one for each step: the notebook photo goes away, a notice line goes up today, no step needs an agent.
Part 3 builds the hard step (read and sort) three ways and scores them on the same 24 labelled messages. Part 4 opens 12
unseen messages once, looks at what the rules missed, weighs the two kinds of mistake and picks one way. Part 5 keeps a
person's check before anything is sent and shows where a changed limit is edited.

Real output: tools/gen_outputs.py on 2027-01-02, Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, saved as
tools/out/211-01.txt (24 practice messages), 211-02.txt (12 new messages) and 211-03.txt (fields of wrongly accepted ones). Every score, count and missed message on
the slides is read from those files; code is read from src/ by line; messages come from src/messages.py. The order log
numbers on remove and notice (105, 46, 17) are lesson 1's baseline.py output. The 40-item chat on slide 3 and the review
screen on slide 21 are drawings, and their notes say so.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the chat, the staircase, the code, the terminal or one unit chart
2. labels sit on the thing (leader tags, tints, pen marks), not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. the heaviest mark goes on what the story is about: wrong accepts are the only solid red on the score slides
5. a comparison changes one thing: the same messages and the same square for every way, on slides 12, 16, 17 and 20
Colors (the same on all four lessons): customer text orange OR, model work teal TEAL, decided by code blue BL, a person
purple PUR, right green GR, wrong or wrongly accepted red RED, settings magenta MAG. Verdicts: 접수 GR, 되묻기 OR, 사람 PUR.
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403
from messages import NEW, PRACTICE  # noqa: E402

d = Deck(sys.argv[1], "맡길 일과 맡기지 않을 일 고르기", subject="AI 에이전트 실무", n=2, created="2026-12-28T06:00:00Z")
MSG, MODEL_, CODE_, HUMAN, OK, BAD, SET = OR, TEAL, BL, PUR, GR, RED, MAG
VC = {"접수": OK, "되묻기": MSG, "사람": HUMAN}
MISS = "#C9CED8"  # a wrong answer that was not an accept


def src(name, a, b):
    """Lines a..b (1-based, inclusive) of src/name, exactly as in the file."""
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return "\n".join(f.read().split("\n")[a - 1:b])


def scores(case):
    """The three blocks of a compare.py output: name, right, n, wrong accepts, seconds, missed rows, raw lines."""
    out = []
    for block in read_out(HERE, case).split("\n\n"):
        lines = block.strip().split("\n")
        m = re.match(r"맞음 (\d+)/(\d+), 잘못 접수 (\d+)건, 한 건에 ([\d.]+)초", lines[-1])
        miss = [re.match(r"X 정답 (\S+) · 나온 답 (\S+) · (.+)", l).groups() for l in lines[1:-1]]
        r = dict(name=lines[0].strip("= "), right=int(m[1]), n=int(m[2]), wrong=int(m[3]), sec=m[4], miss=miss, lines=lines)
        assert r["n"] - r["right"] == len(miss) and r["wrong"] == sum(g == "접수" for _, g, _ in miss)
        out.append(r)
    return out


S1, S2 = scores("211-01"), scores("211-02")
assert S1[1]["wrong"] == 7 and S1[2]["wrong"] == 1  # the title of compare_out
assert all(any("송진" in t_ and g == "접수" for _, g, t_ in r["miss"]) for r in S2)  # the title of missed
AGAIN = [sum(a == "접수" and g == "되묻기" for S in (S1, S2) for a, g, _ in S[k]["miss"]) for k in range(3)]
assert (S1[0]["right"] + S2[0]["right"], S1[1]["wrong"] + S2[1]["wrong"], AGAIN) == (27, 13, [5, 0, 0])  # the notes of choose
CELL = {l.split(" {")[0]: json.loads("{" + l.split(" {", 1)[1]) for l in read_out(HERE, "211-03").strip().split("\n")}
assert all(c_["way"] == "방문 수령" for t_, c_ in CELL.items() if t_[:3] in ("16일", "3월 "))  # the notes of choose
assert [c_["allergy"] for t_, c_ in CELL.items() if "송진" in t_] == [False]  # the notes of missed
NAME_C = [CODE_, MODEL_, CODE_]


def rgba(c, a):
    c = c.lstrip("#")
    return f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"


def hl(text, color, order=None, alpha=0.24):
    """A tinted span in light text."""
    return f'<span{MARK(order) if order else ""} style="background:{rgba(color, alpha)};border-radius:6px">{e(text)}</span>'


def T(x, y, text, size=30, color=INK, order=None, weight=700, w=None, mono=False, align="left", lh=1.45, attrs=""):
    """Text whose top is y. text is HTML."""
    ws = f"width:{w}px;text-align:{align};word-break:keep-all" if w else "white-space:nowrap"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:{weight};line-height:{lh};color:{color}",
             text, (fade(order) if order else "") + attrs)


def div(x, y, w, h, style="", inner="", attrs=""):
    return f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;{style}">{inner}</div>'


def cells(x, y, right, n, wrong, w, h, gap, order):
    """One square a message: right green, wrong but not accepted gray, wrongly accepted red (last)."""
    cs = [OK] * right + [MISS] * (n - right - wrong) + [BAD] * wrong
    inner = "".join(f'<div style="flex:none;width:{w}px;height:{h}px;border-radius:8px;background:{c}"></div>' for c in cs)
    return div(x, y, n * (w + gap) - gap, h, f"display:flex;flex-direction:row;gap:{gap}px", inner, WIPE(order))


def legend(y, order=None):
    items = "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:12px"><div style="flex:none;width:26px;height:26px;border-radius:6px;background:{c}"></div>'
                    + p(f"font-size:26px;font-weight:700;color:{INK};white-space:nowrap", t) + "</div>"
                    for c, t in ((OK, "맞음"), (MISS, "틀렸지만 접수는 아님"), (BAD, "잘못 접수")))
    return div(96, y, 1000, 40, "display:flex;flex-direction:row;align-items:center;gap:44px", items, rise(order) if order else "")


def curve(d_, color, order, head=None, dash=False, width=5):
    """A drawn curve with an optional arrow head (x, y, angle in degrees)."""
    hd = ""
    if head:
        x, y, a = head
        r = math.radians(a)
        pts = [(x - 18 * math.cos(r + s * 0.45), y - 18 * math.sin(r + s * 0.45)) for s in (-1, 1)]
        hd = f'<path d="M{pts[0][0]:.0f},{pts[0][1]:.0f} L{x},{y} L{pts[1][0]:.0f},{pts[1][1]:.0f}"/>'
    da = ' stroke-dasharray="12 10"' if dash else ""
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path{da} d="{d_}"/>{hd}</g></svg>')


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
art = []
COV = [("글 받기", "그대로", "#BFC6D4"), ("읽고 나누기", "모델 한 번", lt(MODEL_)), ("다시 묻기", "안내문", lt(SLATE)), ("승인", "사람", lt(HUMAN)), ("수첩 사진", "없애기", "#FFFFFF")]
for k, (s, c, col) in enumerate(COV):
    y = 262 + k * 116
    strike = ";text-decoration:line-through" if k == 4 else ""
    art.append(p(f"position:absolute;left:1120px;top:{y}px;font-size:34px;font-weight:700;line-height:1.45;color:#F6F5F1;white-space:nowrap{strike}", s, rise(1) + DELAY(k * 90)))
    art.append(arrow(1360, y + 25, 1476, y + 25, "#6A7180", 2, 4, 14))
    art.append(chip(1500, y - 6, c, col, rise(2) + DELAY(k * 90), fs=32, mono=False, bg=DK))
d.cover(["맡길 일과", "맡기지 않을 일"], ["업무를 단계로 나누고,", "단계마다 누가 할지 골라요"], art,
        "1강에서는 담당자에게 묻고 기록을 세어 업무 카드 한 장을 썼어요. 오늘은 카드에 적은 일을 받기, 읽기, 다시 묻기, 승인, 전달 다섯 단계로 나누고 단계마다 누가 할지 골라요. 관리자는 전부 챗봇에 맡기고 싶어 하지만, 화면 오른쪽처럼 단계마다 알맞은 방법이 달라요. 가장 어려운 읽고 나누기는 세 가지 방법으로 만들어 같은 글로 재 보고 골라요. 1강 카드와 단계 이름이 조금 달라요. 읽고 다시 묻기는 둘로 나눴고, 수첩에 적기와 사진 보내기는 전달로 묶었어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("whole", "1. 들어가기", "챗봇이 40개 주문을 묻지 않고 접수했을 때")
o.append(T(96, 196, "챗봇 하나에 다섯 단계를 전부", 28, MODEL_, 1))
seg = "".join(f'<div style="flex:1;height:100%;display:flex;align-items:center;justify-content:center;{"" if k == 4 else "border-right:3px solid #FFFFFF;"}background:{rgba(BAD, 1) if k == 3 else MODEL_};box-sizing:border-box">'
              + p("font-size:34px;font-weight:700;color:#FFFFFF;white-space:nowrap", s) + "</div>" for k, s in enumerate(["받기", "읽기", "다시 묻기", "승인", "전달"]))
o.append(div(96, 248, 1728, 100, "border-radius:16px;overflow:hidden;display:flex;flex-direction:row", seg, rise(1)))
b1, h1 = bubble(96, 426, 900, "13일 오전 11시에 스프링노트 20권,\n볼펜 20개 찾으러 갈게요.", who="고객 · 3월 10일", color=MSG, order=2, fs=40, lines=2)
b2, h2 = bubble(196, 426 + h1 + 28, 800, "주문 확인했어요. 13일 오전 11시에 뵐게요.", who="챗봇 · 바로 답장", color=MODEL_, order=2, fs=40, lines=1)
o += [b1, b2]
o.append(arrow(1305, 356, 1305, 432, BAD, 3, 5, 18))
TL = [("3월 10일", "관리자께 여쭤보지 않고 접수했어요", INK), ("3월 12일", "관리자는 아직 몰라요", INK), ("3월 13일", "재고와 일손이 모자라요", BAD)]
o.append(div(1124, 476, 4, 260, f"background:{BAD}", attrs=fade(3)))
for k, (day, what, c) in enumerate(TL):
    y = 448 + k * 130
    o.append(div(1114, y + 16, 24, 24, f"border-radius:50%;background:{BAD}", attrs=fade(3) + DELAY(k * 120)))
    o.append(T(1166, y, day, 26, GRAY, 3))
    o.append(T(1166, y + 38, what, 36, c, 3))
o.append(caption(880, "틀린 단계는 승인 하나예요. 다섯 단계를 한꺼번에 맡기면 그 단계만 고치기도 어려워요.", 4))
d.save("whole", o, "다섯 단계를 챗봇 하나에 모두 맡긴 상황이에요. 고객이 스프링노트 20권과 볼펜 20개, 합쳐서 40개를 주문했어요. 담당자라면 관리자께 먼저 여쭤봤을 텐데, 챗봇은 승인을 건너뛰고 바로 접수했어요. 관리자는 고객이 찾으러 오는 13일에야 재고와 일손이 모자란 것을 알게 돼요. 이 대화는 설명하려고 지은 예예요. 하지만 뒤에서 작은 모델이 형광펜 60개 주문을 실제로 접수한 결과를 볼 거예요. 전부 맡길지 말지 정하기 전에 단계부터 나눠 봐요.", part=("p1", "들어가기"))

o = d.page("six_ways", "1. 들어가기", "단계마다 고를 수 있는 여섯 가지 방법")
SIX = [("없애기", INK, "하지 않아도 결과가 같거나 나아져요", "수첩 사진 보내기"),
       ("안내문이나 양식", SLATE, "처음부터 빠진 것 없이 받을 수 있어요", "채널 첫인사 한 줄"),
       ("규칙 (코드)", CODE_, "조건을 정확한 말로 적을 수 있어요", "개수를 기준과 비교"),
       ("모델 한 번", MODEL_, "사람마다 다르게 쓴 글을 읽어야 해요", "주문 항목 뽑기"),
       ("에이전트", "#0A5F67", "무엇을 몇 번 찾아볼지 미리 몰라요", "이 업무에는 없어요"),
       ("사람", HUMAN, "틀리면 되돌리기 어려워요", "알레르기, 불만")]
for k, (nm, c, when, ex) in enumerate(SIX):
    x, y = 96 + k * 84, 210 + k * 110
    inner = (p(f"flex:none;width:330px;height:100%;background:{c};color:#FFFFFF;font-size:34px;font-weight:700;line-height:94px;text-align:center;white-space:nowrap", nm)
             + p(f"flex:none;width:590px;padding-left:30px;box-sizing:border-box;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", when)
             + p(f"flex:1;font-size:26px;color:{SUB};white-space:nowrap", "예: " + ex if k != 4 else ex))
    o.append(div(x, y, 1308, 94, f"background:#FFFFFF;border-radius:12px;overflow:hidden;display:flex;flex-direction:row;align-items:center", inner, rise(1) + DELAY(k * 110)))
o.append(arrow(97, 337, 478, 836, INK, 2, 5, 20))
o.append(T(96, 838, "위에서부터<br>차례로 검토", 30, INK, 2))
o.append(caption(890, "에이전트까지는 아래로 갈수록 만들 코드와 고장 날 곳이 늘어요.", 3, x=750, w=1074))
d.save("six_ways", o, "단계마다 쓸 수 있는 방법은 여섯 가지예요. 하지 않아도 결과가 같으면 그 일을 없애요. 적을 것을 미리 알려 줘서 빠진 것 없이 받을 수 있으면 안내문이나 양식을 써요. 조건을 정확한 말로 적을 수 있으면 규칙을 코드로 만들고, 사람마다 다르게 쓴 글을 읽어야 하면 모델을 한 번 호출해요. 에이전트는 무엇을 몇 번 찾아볼지 미리 알 수 없는 일에 써요. 위에서부터 차례로 검토하고, 쓸 수 있는 방법이 나오면 멈춰요. 맨 아래의 사람은 예외예요. 틀리면 되돌리기 어렵거나 책임질 사람이 필요한 일은 규칙이나 모델로 할 수 있어도 사람이 해요.")

o = d.page("big", "1. 들어가기", "네 단계는 바로 고르고, 한 단계는 만들어서 재요")
STEP = ["글 받기", "읽고 나누기", "다시 묻기", "승인", "전달"]
o.append(T(96, 196, "2파트 · 다섯 단계에 하나씩 골라요", 28, GRAY, 1))
for k, s in enumerate(STEP):
    x = 96 + k * 352
    hot = k == 1
    o.append(nbox(x, 246, 320, 110, s, INK if hot else GRAY, order=1, fs=34, mono=False, attrs=DELAY(k * 80), fill="#FFFFFF"))
    if k < 4:
        o.append(arrow(x + 324, 301, x + 348, 301, GRAY, 1, 4, 12))
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M450,360 L98,448 L1822,448 L766,360 Z" fill="{rgba(INK, 0.07)}"/></svg>')
o.append(div(96, 446, 1728, 236, f"background:#FFFFFF;border-radius:16px;border:3px solid {INK}", attrs=fade(2)))
o.append(T(128, 462, "3파트 · 읽고 나누기를 세 가지로 만들어요", 28, INK, 2))
WAYS = [("낱말 규칙", CODE_, "모델 없이 낱말과 숫자만"), ("모델이 판정까지", MODEL_, "규칙을 프롬프트에 적어요"), ("모델은 뽑고 코드가 판정", CODE_, "모델은 항목만, 판정은 if")]
for k, (nm, c, s) in enumerate(WAYS):
    o.append(nbox(128 + k * 562, 526, 540, 126, nm, c, s, order=3, fs=36, mono=False, attrs=DELAY(k * 120)))
o.append(arrow(960, 690, 960, 740, INK, 4, 5, 16))
o.append(T(96, 716, "3~4파트 · 같은 글로 재고 골라요", 28, GRAY, 4))
GO = [("연습 글 24개", MSG, 96), ("처음 보는 글 12개", MSG, 690), ("틀린 방식으로 고르기", BAD, 1284)]
for k, (nm, c, x) in enumerate(GO):
    o.append(nbox(x, 766, 540, 110, nm, c, order=4, fs=36, mono=False, attrs=DELAY(k * 120)))
    if k < 2:
        o.append(arrow(x + 546, 821, x + 586, 821, GRAY, 4, 4, 14))
o.append(caption(898, "접수하면 안 되는 글을 접수한 횟수를 맞힌 개수와 따로 세어 봐요.", 5))
d.save("big", o, "먼저 다섯 단계를 보며 단계마다 방법을 하나씩 골라요. 네 단계는 업무 카드만 보고도 정할 수 있어요. 읽고 나누기는 규칙이 나을지 모델이 나을지 재 봐야 알아요. 그래서 낱말만 보는 규칙, 모델이 판정까지 하는 방법, 모델은 항목만 뽑고 코드가 판정하는 방법을 모두 만들어요. 연습 글 24개로 점수를 재고, 다 고친 다음 처음 보는 글 12개로 한 번 더 재요. 맞힌 개수뿐 아니라 접수하면 안 되는 글을 접수한 횟수도 세어서 비교해요.")

# =====================================================================================================================
# part 2: 단계마다 고르기
# =====================================================================================================================
o = d.page("remove", "2. 단계마다 고르기", "수첩 사진은 자동화하지 않고 없애요")
o.append(T(96, 200, "지금", 32, INK, 1))
B = [(96, "종이 수첩에 적기", HUMAN, "담당자"), (740, "사진 찍어 보내기", GRAY, "저녁마다"), (1384, "받아서 읽기", HUMAN, "제작 담당 민호 님")]
for k, (x, nm, c, s) in enumerate(B):
    o.append(nbox(x, 262, 440, 150, nm, c, s, order=1, fs=38, mono=False, attrs=DELAY(k * 100)))
    if k < 2:
        o.append(arrow(x + 450, 337, x + 634, 337, GRAY, 1, 5, 18))
o.append(curve("M1604,424 C1604,540 316,540 316,428", BAD, 2, head=(316, 428, -90), dash=True))
o.append(label(960, 511, "민호 님이 다시 물어요 · 4주 105건 중 17건", BAD, 2, size=32, mono=False))
o.append(div(796, 317, 328, 6, f"background:{BAD};border-radius:3px", attrs=WIPE(3)))
o.append(p(f"position:absolute;left:870px;top:194px;width:180px;height:56px;border-radius:12px;background:{INK};font-size:32px;font-weight:700;line-height:56px;text-align:center;color:#FFFFFF", "없애기", fade(3)))
o.append(T(96, 616, "없앤 뒤", 32, INK, 4))
o.append(nbox(96, 678, 440, 150, "확정한 주문 글", MSG, "이미 글로 있어요", order=4, fs=38, mono=False))
o.append(arrow(546, 753, 1374, 753, OK, 4, 7, 24))
o.append(label(960, 753, "글 그대로 보내요", OK, 4, size=36, mono=False))
o.append(nbox(1384, 678, 440, 150, "받아서 읽기", HUMAN, "제작 담당 민호 님", order=4, fs=38, mono=False))
o.append(caption(880, "손글씨 사진을 읽는 프로그램도 만들지 않아도 돼요. 다시 묻는 일이 얼마나 줄었는지는 바꾼 뒤에 세어 봐요.", 5))
d.save("remove", o, "자동화하기 전에 없앨 수 있는 일인지 먼저 확인해요. 담당자는 주문을 수첩에 적고, 저녁마다 사진을 찍어 제작 담당 민호 님에게 보내요. 1강의 기록에서는 4주 105건 가운데 17건을 민호 님이 다시 물었어요. 이 단계를 자동화하려고 하면 손글씨 사진을 읽는 프로그램부터 떠올리기 쉬워요. 그런데 고객의 주문은 처음부터 글로 왔어요. 확정한 글을 그대로 보내면 사진도, 사진을 읽는 프로그램도 필요 없어요. 다시 묻는 일이 17건에서 몇 건으로 줄지는 바꾼 뒤에 세어 봐야 알아요.", part=("p2", "단계마다 고르기"))

o = d.page("notice", "2. 단계마다 고르기", "안내문 한 줄은 오늘 바로 적용해요")
o.append(div(96, 206, 1728, 390, f"background:#FFFFFF;border-radius:20px;border:3px solid {SLATE};overflow:hidden",
             f'<div style="height:72px;background:{SLATE};display:flex;align-items:center;padding:0 40px">' + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", "우리 문구 채널 · 첫인사") + "</div>"
             + p(f"padding:46px 48px 0 48px;font-size:58px;font-weight:700;line-height:1.75;color:{INK};white-space:nowrap",
                 f'단체 주문은 {hl("날짜", MSG, 1)}, {hl("시각", MSG, 1)}, {hl("상품과 개수", MSG, 1)},<br>{hl("받는 방법", MSG, 1)}(방문 수령이나 퀵)을 함께 적어 주세요.'), ' id="greet"'))
o.append(T(96, 646, "지난 4주 단체 주문 105건 (1강의 기록)", 28, GRAY, 2))
w46 = round(1728 * 46 / 105)
o.append(div(96, 696, 1728, 110, "border-radius:14px;overflow:hidden;display:flex;flex-direction:row",
             f'<div style="width:{w46}px;height:100%;background:{MSG};display:flex;align-items:center;justify-content:center">' + p("font-size:36px;font-weight:700;color:#FFFFFF;white-space:nowrap", "다시 물은 주문 46건") + "</div>"
             + f'<div style="flex:1;height:100%;background:#D9DCE3;display:flex;align-items:center;justify-content:center">' + p(f"font-size:36px;font-weight:700;color:{SUB};white-space:nowrap", "한 번에 다 적힌 주문 59건") + "</div>", WIPE(2)))
o.append(T(96, 818, "이 46건이 줄어드는지 확인해요", 30, MSG, 3))
o.append(caption(886, "몇 건이 줄지는 적용한 뒤에 세어 봐야 알아요.", 3))
d.save("notice", o, "다시 묻는 답장을 자동화하기 전에, 다시 물을 일부터 줄여요. 채널 첫인사에 날짜, 시각, 상품과 개수, 받는 방법을 함께 적어 달라는 한 줄을 넣어요. 코드도 모델도 필요 없어요. 1강의 기록에서는 105건 가운데 46건에 빠진 것이 있어 다시 물었어요. 첫인사를 읽지 않는 고객도 있으니 얼마나 줄지는 적용한 뒤에 세어 봐요. 그래도 빠진 글이 오면 다시 묻는 초안을 만들어요. 4강의 제안서에는 이 안내문을 프로그램을 만들지 않는 안으로 적어요.")

o = d.page("pick_table", "2. 단계마다 고르기", "모델을 쓸지 재 볼 단계는 하나뿐이에요")
PICK = [["글 받기", "그대로", "고객이 쓰던 채널을 바꾸지 않아요"],
        ["읽고 나누기", "규칙 또는 모델 한 번", "점수를 재 보고 골라요"],
        ["빠진 것 다시 묻기", "안내문, 그다음 초안", "빠지지 않게 하는 일이 먼저예요"],
        ["30개 넘는 주문 승인", "사람", "재고와 일정은 관리자가 알아요"],
        ["수첩에 적고 사진 보내기", "없애기", "글로 보내면 글씨를 못 읽는 일이 없어요"]]
o.append(table(96, 196, 1728, [("단계", 560), ("고른 방법", 500), ("이유", 668)], PICK, fs=36, rowh=112,
               colors={(0, 1): GRAY, (1, 1): MODEL_, (2, 1): SLATE, (3, 1): HUMAN, (4, 1): INK}, attrs=STAGGER(1, 110)))
o.append(outline(2, 72, 196 + 100 + 112 + 1, 1776, 112, MODEL_, 5, 14))
o.append(caption(880, "읽고 나누기는 말로 정하기 어려워서, 다음 파트에서 만들어 재요.", 2, color=MODEL_))
d.save("pick_table", o, "업무 카드의 다섯 단계에 방법을 하나씩 적은 표예요. 글 받기는 그대로 둬요. 채널을 바꾸면 고객이 새로 익혀야 해요. 다시 묻기는 안내문을 먼저 적용하고, 그래도 빠지면 초안을 만들어요. 30개가 넘는 주문은 재고와 일정을 아는 관리자가 승인해요. 사진 보내기는 없애기로 했어요. 남은 단계는 읽고 나누기 하나예요. 먼저 직접 고른 다음 이 표와 비교해 보세요. 다르게 골랐다면 이유도 적어 보세요.")

o = d.page("no_agent", "2. 단계마다 고르기", "확인할 것이 정해진 일에는 에이전트가 필요 없어요")
F = [(96, 250, "주문 글", MSG, None), (402, 310, "읽기", MODEL_, "모델 한 번"), (768, 716, "빠진 것과 기준 확인", CODE_, "코드"), (1540, 284, "적기", OK, "접수")]
for k, (x, w, nm, c, s) in enumerate(F):
    o.append(nbox(x, 300, w, 160, nm, c, s, order=1, fs=38, mono=False, attrs=DELAY(k * 100)))
    if k < 3:
        o.append(arrow(x + w + 6, 380, F[k + 1][0] - 6, 380, GRAY, 1, 5, 16))
o.append(T(768, 236, "확인은 코드로 해요", 32, CODE_, 2, w=716, align="center"))
for x, nm, c in ((768, "다시 묻기", MSG), (1154, "관리자께 여쭤보기", HUMAN)):
    w = 340
    cx = 938 if x == 768 else 1324
    o.append(arrow(cx, 468, cx, 560, c, 3, 5, 18))
    o.append(nbox(cx - 170, 568, w, 120, nm, c, order=3, fs=34, mono=False))
o.append(T(938 + 20, 492, "빠졌으면", 26, MSG, 3))
o.append(T(1324 + 20, 492, "넘으면", 26, HUMAN, 3))
o.append(T(402, 480, "주문 글 하나에", 28, MODEL_, 2, w=310, align="center"))
o.append(T(402, 530, "모델은 한 번만", 40, MODEL_, 2, w=310, align="center"))
o.append(div(96, 752, 1728, 3, f"background:{LINE}"))
o.append(T(96, 778, "에이전트가 맞는 일", 30, GRAY, 4))
o.append(T(410, 774, "무엇을 몇 번 찾아볼지 미리 알 수 없는 일", 36, INK, 4))
o.append(caption(880, "확인을 코드로 하면 어느 단계에서 틀렸는지 바로 찾고, 모델을 호출하는 횟수도 정해져요.", 4))
d.save("no_agent", o, "단체 주문은 확인할 것이 늘 같아서 에이전트를 쓰지 않아요. 글을 읽고, 빠진 것이 있는지와 기준을 넘는지 확인한 다음 적으면 돼요. 다음에 할 일을 모델이 고를 필요가 없고, 모델은 글을 읽을 때 한 번만 호출해요. AI 에이전트와 하네스 1강에서 배운 워크플로와 같은 구조예요. 에이전트는 서버가 느려진 이유를 찾는 일처럼, 무엇을 몇 번 찾아볼지 미리 알 수 없는 일에 맞아요. Anthropic의 안내 문서도 가장 단순한 방법부터 쓰고 필요할 때만 복잡하게 만들라고 권해요.")

# =====================================================================================================================
# part 3: 주문 글 나누기
# =====================================================================================================================
o = d.page("answers", "3. 주문 글 나누기", "주문 글 24개에 정답부터 붙이기")
assert all(sum(a == v for _, a in PRACTICE) == 8 for v in VC)
PICKS = [(0, "네 가지가 모두 적혀 있어요", []), (10, "시각이 없어요", []), (17, "합치면 45개라 관리자께 여쭤봐요", ["스프링노트 20권", "형광펜 25개"])]
for k, (i, why_, marks) in enumerate(PICKS):
    text, v = PRACTICE[i]
    y = 206 + k * 222
    body = e(text)
    for m in marks:
        body = body.replace(m, hl(m, HUMAN, 3))
    o.append(div(96, y, 1728, 200, "background:#FFFFFF;border-radius:16px;overflow:hidden;display:flex;flex-direction:row;align-items:center",
                 f'<div style="flex:none;width:260px;height:100%;background:{VC[v]};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">'
                 + p("font-size:46px;font-weight:900;color:#FFFFFF;line-height:1.3;white-space:nowrap", v) + p("font-size:26px;color:#FFFFFF;line-height:1.3;white-space:nowrap", "24개 중 8개") + "</div>"
                 + f'<div style="flex:1;padding:0 48px;display:flex;flex-direction:column;gap:14px">' + p(f"font-size:42px;font-weight:700;line-height:1.35;color:{INK};white-space:nowrap", body)
                 + p(f"font-size:30px;font-weight:700;line-height:1.35;color:{VC[v]};white-space:nowrap", why_) + "</div>", rise(1 + k)))
o.append(caption(890, "접수는 바로 적을 글, 되묻기는 빠진 것이 있는 글, 사람은 담당자나 관리자가 직접 답할 글이에요.", 4))
d.save("answers", o, "점수를 재려면 정답이 있어야 해요. 연습 글 24개마다 담당자라면 어떻게 답할지를 먼저 적었어요. 접수는 바로 적을 수 있는 주문, 되묻기는 빠진 것이 있는 주문, 사람은 담당자나 관리자가 직접 답할 글이고, 여덟 개씩 있어요. 세 번째 글은 날짜와 시각이 모두 있어서 접수처럼 보여요. 하지만 개수를 더하면 45개라 사람에게 넘겨야 해요. 내일이나 금요일의 뜻이 바뀌지 않도록 오늘은 3월 10일 화요일로 정했어요. 글은 모두 실습용으로 지어서 실제 고객의 글보다 쉬울 수 있어요.", part=("p3", "주문 글 나누기"))

o = d.page("rule_code", "3. 주문 글 나누기", "모델을 쓰기 전에 낱말 규칙의 점수부터 재요")
c = Code(96, 196, 1728, src("rules.py", 4, 18), title="rules.py", lang="py", fs=28, sid="rule_code")
o.append(c.html())
i = c.find("알레르기")
o.append(c.mark(1, i, '"알레르기|못 만지|취소|환불|바꿔|변경|망가졌|책임자"', HUMAN))
o.append(c.tag(1, i + 1, "이 낱말이 있으면 사람에게", HUMAN))
i = c.find("counts = ")
o.append(c.under(2, i, r"(\d+) ?(?:개|권)", lt(CODE_)))
o.append(c.tag(2, i, "숫자 + 개, 권", CODE_))
i = c.find("has_day =")
o.append(c.band(3, i, i + 2, CODE_, 0.24))
o.append(c.tag(3, i + 1, "날짜, 시각, 받는 방법 확인", CODE_))
i = c.find('return "접수"')
o.append(c.tag(4, i, "넷이 모두 있어야 접수", OK))
o.append(why("모델이 이 점수보다 나아야 모델을 쓸 이유가 생겨요", 5))
d.save("rule_code", o, "rules.py는 모델 없이 낱말과 숫자만 확인해요. 알레르기, 취소, 환불 같은 낱말이 있으면 사람에게 넘겨요. 개나 권 앞의 숫자를 모두 더해 30을 넘어도 사람에게 넘기고, 스탬프 주문에 오늘이나 내일이 있어도 사람이에요. 그다음 세 줄에서 날짜, 시각, 받는 방법이 있는지 확인해요. 개수까지 모두 있으면 접수, 하나라도 없으면 되묻기예요. re.search는 글에서 패턴에 맞는 곳을 찾고, 없으면 None을 반환해요. 정규식은 LLM 운영 4강에서 배웠어요. 이 점수를 기준으로 삼아, 모델이 이보다 나은지 비교해요.")

R = S1[0]
o = d.page("rule_out", "3. 주문 글 나누기", "낱말 규칙은 한글로 쓴 개수를 읽지 못했어요")
rows = [("cmd", "uv run compare.py")] + [("out", l) for l in R["lines"]]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 36), title="터미널", sid="rule_out")
o.append(t.html())
o.append(t.mark(1, t.find("동아리 이름"), "한 개", MSG, alpha=0.6))
o.append(t.mark(1, t.find("스프링노트"), "여덟 권", MSG, alpha=0.6))
o.append(t.mark(2, t.find("맞음"), f"맞음 {R['right']}/{R['n']}", OK, alpha=0.6))
gy = 200 + t.h + 60
o.append(cells(96, gy, R["right"], R["n"], R["wrong"], 62, 130, 10.43, 3))
o.append(T(96, gy + 146, f"맞음 {R['right']}개", 34, OK, 3))
o.append(T(1524, gy + 146, "되물은 글 2개", 28, SUB, 3, weight=700, w=300, align="right", lh=1.3))
o.append(T(420, gy + 146, f"잘못 접수 {R['wrong']}건", 34, BAD, 3))
o.append(caption(886, "개수를 못 읽은 글은 고객에게 되물어요. 고객이 한 번 더 답하면 바로잡히는 실수예요.", 4))
d.save("rule_out", o, "낱말 규칙만으로 24개 중 22개를 맞혔고, 잘못 접수는 없었어요. 틀린 글은 스탬프 한 개와 스프링노트 여덟 권이에요. 규칙은 개나 권 앞의 숫자만 찾기 때문에 한글로 쓴 한과 여덟을 개수로 읽지 못했고, 개수가 빠졌다고 보고 되물었어요. 잘못 접수는 되묻거나 사람에게 넘겨야 할 글을 접수한 횟수예요. 앞으로 나오는 점수에서는 맞힌 개수와 잘못 접수를 늘 함께 봐요. 아래 네모는 하나가 글 하나예요. 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 실행한 결과예요.")

jc = src("judge.py", 7, 22)
o = d.page("judge_code", "3. 주문 글 나누기", "두 번째 방법: 모델이 규칙을 읽고 판정까지")
fs_ = 25
while max(tw(l, fs_) for l in jc.split("\n")) > 1728 - 64:
    fs_ -= 1
c = Code(96, 200, 1728, jc, title="judge.py", lang="py", fs=fs_, sid="judge_code", lh=1.62)
o.append(c.html())
i = c.find("- 사람:")
o.append(c.band(1, i, i + 2, MODEL_, 0.26))
i = c.find('"verdict": "접수"')
o.append(c.under(2, i, '"verdict": "접수"', lt(OK)))
o.append(c.under(2, c.find('"verdict": "되묻기"'), '"verdict": "되묻기"', lt(MSG)))
o.append(c.under(2, c.find('"verdict": "사람"'), '"verdict": "사람"', lt(HUMAN)))
o.append(c.tag(2, c.find('"verdict": "되묻기"'), "판정마다 예시 하나", MODEL_))
o.append(c.tag(3, c.find("class Verdict"), "답의 항목은 두 개", SET))
o.append(why("이유를 먼저 쓰면 모델이 그 이유를 이어받아 판정을 써요", 4))
d.save("judge_code", o, "judge.py에서는 모델이 글을 읽고 판정까지 해요. 프롬프트 위쪽에는 담당자에게 들은 규칙을, 아래쪽에는 판정마다 예시를 하나씩 적었어요. 답은 reason과 verdict 두 항목이고, 이유를 먼저 쓰게 했어요. 개수를 더하고 날짜를 비교하는 일도 모두 모델이 해요. 다음에 볼 방법과 공평하게 비교하려고 예시로 쓴 세 글은 거의 똑같이 맞췄어요. 테이프 개수만 달라요.")

ex_t, ex_j = src("extract.py", 28, 28)[3:], json.loads(src("extract.py", 29, 29)[3:])
o = d.page("extract_code", "3. 주문 글 나누기", "세 번째 방법: 모델은 주문 항목만 뽑기")
PAIR = [("가위 8개", MSG), ("4월 2일", MODEL_), ("오전 11시", SET), ("가지러 갈게요", CODE_)]
body = e(ex_t)
for w_, c_ in PAIR:
    body = body.replace(w_, hl(w_, c_, 1, 0.26))
o.append(div(96, 204, 1728, 130, f"background:#FFFFFF;border:3px solid {MSG};border-radius:16px;padding:0 36px;display:flex;flex-direction:column;justify-content:center;gap:4px",
             p(f"font-size:24px;font-weight:700;color:{MSG};line-height:1.4", "프롬프트에 넣은 예시 글") + p(f"font-size:42px;font-weight:700;color:{INK};line-height:1.35;white-space:nowrap", body)))
c = Code(96, 372, 844, src("extract.py", 14, 20), title="extract.py", lang="py", fs=25, sid="extract_code", lh=1.75)
js = "{\n" + ",\n".join(f'  "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in ex_j.items()) + "\n}"
j = Code(980, 372, 844, js, title="예시 답", lang="json", fs=25, sid="extract_code", lh=1.75)
c.h = j.h = max(c.h, j.h)
o += [c.html(), j.html()]
o.append(c.band(1, c.find("items"), c.find("way:"), MODEL_, 0.22))
for key, val, c_ in (("items", '{"product": "가위", "qty": 8}', MSG), ("day", '"4월 2일"', MODEL_), ("time", '"오전 11시"', SET), ("way", '"방문 수령"', CODE_)):
    o.append(j.mark(2, j.find(f'"{key}"'), val, c_, alpha=0.6))
yb = 372 + c.h
o.append(caption(yb + 28, "접수, 되묻기, 사람 같은 판정은 묻지 않아요. 30개나 이틀 같은 기준도 프롬프트에 없어요.", 3))
o.append(why("글 읽기와 기준 비교를 나누면 어느 쪽에서 틀렸는지 알 수 있어요", 4))
d.save("extract_code", o, "extract.py에서는 같은 모델이 주문 항목만 뽑아요. 왼쪽의 Order에는 항목이 여섯 개 있어요. 바꾸거나 취소하는 글인지, 피해야 하는 소재 이야기가 있는지, 상품과 개수, 날짜, 시각, 받는 방법이에요. 위의 글은 프롬프트에 넣은 예시이고, 오른쪽은 그 글의 예시 답이에요. 같은 색끼리 짝이에요. 가지러 갈게요라는 말은 받는 방법에 방문 수령으로 들어가요. 글에 없는 항목에는 없음, 개수가 없으면 0을 적게 했어요. 접수해도 되는지는 모델에게 묻지 않아요.")

o = d.page("decide_code", "3. 주문 글 나누기", "판정은 decide.py의 if로 해요")
c = Code(96, 196, 1728, src("decide.py", 49, 64), title="decide.py", lang="py", fs=26, sid="decide_code")
o.append(c.html())
i = c.find("order.change")
o.append(c.band(1, i, i + 3, HUMAN, 0.26))
o.append(c.tag(1, i + 1, "모델이 뽑은 두 항목 확인", HUMAN))
i = c.find("lost = ")
o.append(c.band(2, i, i + 2, MSG, 0.26))
o.append(c.tag(2, i, "없음이나 0인 항목 모으기", MSG))
i = c.find("total = ")
o.append(c.mark(3, i, "sum(item.qty for item in order.items)", CODE_, alpha=0.6))
o.append(c.tag(3, i, "개수 더하기", CODE_))
i = c.find("(day - today).days")
o.append(c.mark(4, i, "(day - today).days", CODE_, alpha=0.6))
o.append(c.tag(4, i + 1, "날짜 빼기", CODE_))
o.append(c.tag(4, c.find('return "접수"'), "모두 통과한 글만 접수", OK))
o.append(why("항목이 같으면 판정도 늘 같고, 판정한 이유도 함께 나와요", 5))
d.save("decide_code", o, "decide.py는 모델이 뽑은 항목을 받아 판정하고, 모델은 호출하지 않아요. 바꾸거나 취소하는 글과 소재 알레르기 이야기는 바로 사람에게 넘겨요. missing 함수는 없음이나 0으로 온 항목의 이름을 모아요. 이 이름이 되묻기의 이유로 함께 나오기 때문에 무엇을 다시 물을지 알 수 있어요. 개수를 더하고 날짜를 빼는 계산은 파이썬이 해요. LIMIT과 STAMP_DAYS는 파일 맨 위에 적어 둔 기준이에요. 여기까지 모두 통과한 글만 접수하고, 같은 항목을 넣으면 언제나 같은 판정이 나와요.")


def score_rows(o, S, w, h, gap, x_num, ys):
    for k, r in enumerate(S):
        y = ys[k]
        o.append(T(96, y, r["name"], 34, NAME_C[k] if k != 1 else MODEL_, 1 + k))
        o.append(cells(96, y + 60, r["right"], r["n"], r["wrong"], w, h, gap, 1 + k))
        o.append(T(x_num, y + 20, f'{r["right"]}<span style="font-size:34px;color:{GRAY}">/{r["n"]}</span>', 64, OK, 1 + k, weight=900, mono=True, lh=1.2))
        o.append(T(x_num, y + 104, f'잘못 접수 {r["wrong"]}건', 34, BAD, 1 + k, weight=900))


o = d.page("compare_out", "3. 주문 글 나누기", "판정을 코드로 옮기자 잘못 접수가 7건에서 1건으로")
score_rows(o, S1, 50, 96, 9, 1550, (196, 440, 648))
o.append(outline(4, 72, 406, 1776, 430, INK, 4, 16))
o.append(label(1000, 406, "모델과 글은 같고, 판정하는 방법만 달라요", INK, 4, size=28, mono=False))
o.append(legend(884, 5))
d.save("compare_out", o, f"낱말 규칙은 {S1[0]['right']}개를 맞혔고 잘못 접수가 없었어요. 모델이 판정까지 하면 {S1[1]['right']}개를 맞히고 {S1[1]['wrong']}건을 잘못 접수했어요. 60개 주문과 내일 찾을 스탬프도 접수했어요. 같은 모델이 항목만 뽑고 코드가 판정하니 {S1[2]['right']}개를 맞혔고, 잘못 접수는 {S1[2]['wrong']}건으로 줄었어요. 남은 한 건은 16일 오전 10시 형광펜 12개요라는 글이에요. 받는 방법이 없는데 모델이 방문 수령으로 채웠고, 코드는 그 값을 그대로 받았어요. CPU만 쓰는 서버에서 글 하나에 규칙은 거의 0초, 모델을 쓰는 두 방법은 {S1[1]['sec']}초와 {S1[2]['sec']}초 걸렸어요. 시간은 컴퓨터마다 달라요.")

# =====================================================================================================================
# part 4: 처음 보는 글
# =====================================================================================================================
o = d.page("new_out", "4. 처음 보는 글", "처음 보는 글 12개로 다시 잰 점수")
score_rows(o, S2, 100, 96, 17, 1550, (206, 420, 634))
for k, r in enumerate(S1):
    o.append(T(96 + 720, 206 + k * 214 + 6, f'연습 글에서는 {r["right"]}/{r["n"]}, 잘못 접수 {r["wrong"]}건', 28, GRAY, 1 + k, w=667, align="right"))
o.append(caption(858, "다 고친 뒤 한 번만 쟀어요. 12개뿐이라 5개와 9개의 차이도 우연일 수 있어요.", 4))
o.append(legend(916, 4))
d.save("new_out", o, f"규칙과 프롬프트는 연습 글을 보며 고쳤어요. 그래서 다 고친 다음 처음 보는 글 12개로 한 번만 다시 쟀어요. 낱말 규칙은 {S2[0]['right']}개를 맞혔고 {S2[0]['wrong']}건을 잘못 접수했어요. 연습 글에서는 거의 다 맞혔는데 여기서는 절반도 맞히지 못했어요. 모델이 판정까지 하면 {S2[1]['right']}개에 잘못 접수 {S2[1]['wrong']}건, 모델은 뽑고 코드가 판정하면 {S2[2]['right']}개에 잘못 접수 {S2[2]['wrong']}건이에요. 글이 12개뿐이라 한 개가 8%예요. 5개와 9개의 차이도 우연일 수 있으니 실제로 쓸 방법을 정할 때는 글을 더 모아요. 이 결과를 보고 규칙을 고치면 이 12개도 연습 글이 돼요.", part=("p4", "처음 보는 글"))

R2 = S2[0]
o = d.page("missed", "4. 처음 보는 글", "“송진 들어간 거 빼고”는 세 방법이 모두 접수했어요")
rows = [("cmd", "uv run compare.py new")] + [("out", l) for l in R2["lines"]]
t = Term(96, 196, 1728, rows, fs=fit_fs(rows, 1728, 32), title="터미널", sid="missed")
o.append(t.html())
for needle, w_ in (("두 시쯤", "두 시쯤"), ("마흔 개", "마흔 개"), ("줄여도", "줄여도"), ("덜 왔어요", "덜 왔어요")):
    o.append(t.under(1, t.find(needle), w_, lt(MSG)))
i = t.find("송진")
o.append(t.rows_band(2, i, i, BAD, 0.42))
o.append(t.box(3, i, "송진 들어간 거 빼고", lt(BAD), pad=5))
yy = 196 + t.h + 34
o.append(T(96, yy, "규칙에 있는 말", 28, CODE_, 4))
o.append(T(400, yy - 4, "알레르기, 못 만지, 취소, 환불, 바꿔, 변경, 망가졌, 책임자", 34, CODE_, 4))
o.append(T(96, yy + 54, "고객이 쓴 말", 28, MSG, 4))
o.append(T(400, yy + 50, "송진 들어간 거 빼고, 줄여도, 덜 왔어요", 34, MSG, 4))
o.append(caption(894, "모델을 쓴 두 방법도 이 글을 접수했어요. 소재 이야기는 사람이 한 번 더 확인해야 해요.", 5))
d.save("missed", o, "화면은 낱말 규칙의 결과예요. 빨간 줄의 고객은 송진이 들어간 것을 빼 달라고 했어요. 알레르기 때문일 수도 있어서 담당자가 직접 확인해야 하는 글이에요. 규칙에는 알레르기와 못 만지라는 낱말만 있어서 접수했고, 모델을 쓴 두 방법도 접수했어요. 항목만 뽑을 때 모델이 쓴 답을 보면 소재 이야기가 있는지를 적는 allergy가 false예요. 밑줄 친 두 시쯤, 마흔 개, 줄여도, 덜 왔어요는 규칙에 없는 말이에요. 모델은 뽑고 코드가 판정하는 방법은 이 네 글을 모두 맞혔어요. 낱말을 추가하면 이번 글은 맞힐 수 있지만, 다음 고객은 또 다른 말을 쓸 거예요.")

o = d.page("cost", "4. 처음 보는 글", "틀린 방식마다 뒤에 생기는 일이 달라요")
COST = [["접수할 것을 되물음", "고객이 한 번 더 답하고 확정이 늦어져요", "쉬워요"],
        ["접수할 것을 사람에게 넘김", "담당자가 지금처럼 직접 읽어요", "쉬워요"],
        ["되물을 것을 접수", "시각이나 받는 방법을 모르고 준비해요", "수령일엔 늦어요"],
        ["사람이 볼 것을 접수", "재고가 모자라거나 알레르기를 놓쳐요", "어려워요"]]
o.append(table(120, 200, 1680, [("틀린 방식", 560), ("생기는 일", 760), ("바로잡기", 360)], COST, fs=36, rowh=140,
               colors={(0, 2): OK, (1, 2): OK, (2, 0): BAD, (3, 0): BAD, (2, 2): BAD, (3, 2): BAD}, attrs=STAGGER(1, 160)))
o.append(div(96, 606, 1728, 280, f"border:5px solid {BAD};border-radius:16px;background:{rgba(BAD, 0.06)}", attrs=fade(2)))
o.append(p(f"position:absolute;left:1290px;top:582px;width:200px;height:54px;border-radius:12px;background:{BAD};font-size:32px;font-weight:700;line-height:54px;text-align:center;color:#FFFFFF", "잘못 접수", fade(2)))
o.append(caption(908, "맞힌 개수가 같으면 잘못 접수가 적은 방법을 골라요.", 3))
d.save("cost", o, "맞힌 개수만 보면 어떻게 틀렸는지 알 수 없어요. 접수할 주문을 되물으면 고객이 한 번 더 답하고 확정이 늦어져요. 사람에게 넘기면 담당자가 지금처럼 직접 읽으면 돼요. 하지만 빠진 것을 묻지 않고 접수하면 시각이나 받는 방법을 모르는 채로 준비하고, 사람이 볼 글을 접수하면 재고가 모자라거나 알레르기를 놓쳐요. 아래 두 줄이 되돌리기 어려운 잘못 접수예요. 내 업무에서도 틀린 방식마다 어떤 일이 생기는지 적고, 무엇을 따로 셀지 정해 보세요.")

o = d.page("choose", "4. 처음 보는 글", "모델은 뽑고 코드가 판정하는 방법을 골랐어요")
P_ = [(96, 340, "주문 글", MSG, None), (556, 400, "항목 뽑기", MODEL_, "모델 한 번"), (1076, 340, "판정", CODE_, "decide.py")]
for k, (x, w, nm, c_, s) in enumerate(P_):
    o.append(nbox(x, 246, w, 150, nm, c_, s, order=1, fs=42, mono=False, attrs=DELAY(k * 110)))
    if k < 2:
        o.append(arrow(x + w + 10, 321, P_[k + 1][0] - 10, 321, GRAY, 1, 5, 18))
for k, (v, c_) in enumerate(VC.items()):
    y = 205 + k * 84
    o.append(arrow(1424, 321, 1558, y + 32, c_, 2, 4, 16))
    o.append(p(f"position:absolute;left:1570px;top:{y}px;width:254px;height:64px;border-radius:12px;background:{c_};font-size:34px;font-weight:700;line-height:64px;text-align:center;color:#FFFFFF", v, fade(2)))
r1, r2 = S1[2], S2[2]
gy = 540
o.append(T(96, gy - 50, f"연습 글 {r1['n']}개", 28, SUB, 3))
o.append(cells(96, gy, r1["right"], r1["n"], r1["wrong"], 39, 80, 8, 3))
x2 = 1824 - 12 * 47 + 8
o.append(T(x2, gy - 50, f"처음 보는 글 {r2['n']}개", 28, SUB, 3))
o.append(cells(x2, gy, r2["right"], r2["n"], r2["wrong"], 39, 80, 8, 3))
tot, right, wrong = r1["n"] + r2["n"], r1["right"] + r2["right"], r1["wrong"] + r2["wrong"]
o.append(T(96, gy + 100, f'{tot}개 가운데 <span style="color:{OK}">맞음 {right}개</span>, <span style="color:{BAD}">잘못 접수 {wrong}건</span>', 48, INK, 3, weight=900))
WHY = {"16일": "받는 방법이 없어요", "모레": "시각이 '오전'뿐이에요", "3월 17일": "받는 방법이 없어요", "송진": "소재 이야기를 놓쳤어요"}
BADS = [m for m in r1["miss"] + r2["miss"] if m[1] == "접수"]
assert len(BADS) == wrong == len(WHY) and all(m[2].startswith(w_) for m, w_ in zip(BADS, WHY))
for k, (m, y_) in enumerate(zip(BADS, WHY.values())):
    y = gy + 180 + k * 42
    o.append(div(96, y + 9, 24, 24, f"border-radius:6px;background:{BAD}", attrs=fade(4)))
    o.append(T(140, y, e(m[2]), 28, INK, 4))
    o.append(T(860, y + 1, y_, 27, BAD, 4))
o.append(caption(896, "낱말 규칙은 잘못 접수가 1건뿐이지만, 바로 접수할 글 12개 중 5개를 되물었어요.", 5))
d.save("choose", o, f"두 번 잰 글 {tot}개를 더하면 이 방법은 {right}개를 맞히고 {wrong}건을 잘못 접수했어요. 낱말 규칙은 27개를 맞혔고 잘못 접수가 1건으로 가장 적어요. 하지만 바로 접수할 글 12개 가운데 5개를 되물었어요. 1강에서 확정이 늦어진 이유가 다시 묻는 일이었으니 규칙만 쓰면 그 문제가 더 커져요. 모델이 판정까지 한 방법은 13건을 잘못 접수해서 뺐어요. 고른 방법은 네 건을 잘못 접수했어요. 두 건은 글에 받는 방법이 없는데 모델이 방문 수령으로 채웠고, 한 건은 시각에 오전이라고만 적었고, 한 건은 송진을 빼 달라는 말을 놓쳤어요. 그래서 담당자가 모든 초안을 확인하는 조건으로 골랐어요. 확인할 사람이 없다면 이 방법도 쓰지 않아요. 세 방법의 점수가 비슷했다면 만들 것이 적고 이유를 바로 찾는 낱말 규칙을 골랐을 거예요.")

# =====================================================================================================================
# part 5: 실제 상황
# =====================================================================================================================
o = d.page("confirm", "5. 실제 상황", "접수로 나온 글도 담당자가 확인하고 보내요")
WX, WY, WW, WH = 96, 204, 1130, 644
CC = CELL[S1[2]["miss"][0][2]]  # what the model wrote for the wrongly accepted practice order
o.append(div(WX, WY, WW, WH, "background:#FFFFFF;border-radius:20px;border:3px solid #C9CED8;overflow:hidden",
             f'<div style="height:72px;background:{OK};display:flex;align-items:center;justify-content:space-between;padding:0 36px">' + p("font-size:30px;font-weight:700;color:#FFFFFF;white-space:nowrap", "판정: 접수") + p("font-size:24px;color:#FFFFFF;white-space:nowrap", "아직 보내지 않은 초안") + "</div>"
             + f'<div style="padding:28px 36px 0 36px;display:flex;flex-direction:column">' + p(f"font-size:24px;font-weight:700;color:{MSG};line-height:1.45", "고객 글") + p(f"font-size:40px;font-weight:700;color:{INK};line-height:1.45;white-space:nowrap", e(S1[2]["miss"][0][2])) + "</div>"
             + f'<div style="margin:24px 36px 0 36px;border-top:2px solid {LINE};padding-top:20px;display:flex;flex-direction:column">' + p(f"font-size:24px;font-weight:700;color:{MODEL_};line-height:1.45", "모델이 뽑은 항목")
             + "".join(f'<div style="height:58px;display:flex;flex-direction:row;align-items:center">' + p(f"flex:none;width:260px;font-size:30px;color:{SUB}", a_) + p(f"font-size:34px;font-weight:700;color:{INK};white-space:nowrap", b_) + "</div>"
                       for a_, b_ in (("상품과 개수", "{} {}".format(*CC["items"][0].values())), ("날짜", CC["day"]), ("시각", CC["time"]), ("받는 방법", CC["way"]))) + "</div>"
             + f'<div style="margin:22px 36px 0 36px;display:flex;flex-direction:row;gap:24px">'
             + p(f"padding:0 34px;height:70px;box-sizing:border-box;border-radius:12px;background:{HUMAN};font-size:30px;font-weight:700;line-height:70px;color:#FFFFFF;white-space:nowrap", "고쳐서 보내기")
             + p(f"padding:0 34px;height:70px;box-sizing:border-box;border-radius:12px;border:3px solid {GRAY};font-size:30px;font-weight:700;line-height:64px;color:{SUB};white-space:nowrap", "그대로 보내기") + "</div>", rise(1)))
wy = WY + 72 + 28 + 35 + 58 + 24 + 22 + 35 + 3 * 58
o.append(outline(2, WX + 20, wy + 2, 560, 58, BAD, 5, 12))
o.append(tag(WX + 600, wy + 31, "고객의 글에는 없는 말이에요", BAD, 2, size=30))
o.append(nbox(1390, 286, 434, 170, "담당자", HUMAN, "글과 항목을 비교해요", order=3, fs=44, mono=False))
o.append(arrow(1236, 371, 1378, 371, HUMAN, 3, 6, 20))
o.append(arrow(1607, 466, 1607, 640, HUMAN, 4, 6, 20))
o.append(label(1607, 548, "보내기는 사람이 눌러요", HUMAN, 4, size=28, mono=False))
o.append(nbox(1390, 652, 434, 150, "고객", MSG, order=4, fs=44, mono=False))
o.append(caption(890, f"{tot}개 중 {wrong}건을 잘못 접수했어요. 담당자가 확인하면 고객에게 보내기 전에 고칠 수 있어요.", 5))
d.save("confirm", o, "접수로 나온 글도 바로 답장하지 않아요. 프로그램은 초안까지만 만들고, 담당자가 확인한 다음 보내요. 화면의 글은 연습 글에서 실제로 잘못 접수한 글이에요. 고객은 받는 방법을 적지 않았는데 모델이 방문 수령이라고 채웠어요. 글과 뽑은 항목을 나란히 보여 주면 담당자가 차이를 찾을 수 있어요. 화면 모양은 그림이고, 항목의 값은 실제 결과예요. 회사에서는 담당자가 초안을 고친 기록도 남겨요. 잘못 접수가 미리 정한 기준보다 적은 주문 종류만 확인을 줄여요. 3강에서 이 결정을 실행 계약에 적고, 4강에서 시연으로 만들어 담당자에게 보여 줘요.", part=("p5", "실제 상황"))

two = src("decide.py", 6, 7)
new2 = two.replace("LIMIT = 30", "LIMIT = 40")
o = d.page("change", "5. 실제 상황", "기준이 바뀌면 코드의 숫자 한 줄만 고쳐요")
b1, h1 = bubble(96, 200, 1728, "재고를 넉넉히 두기로 했어요. 담당자가 혼자 정하는 기준을 30에서 40으로 올려요.", who="관리자", color=HUMAN, order=0, fs=40, lines=1)
o.append(b1)
y0 = 200 + h1 + 44
ca = Code(96, y0, 820, two, title="decide.py 지금", lang="py", fs=25, sid="change", lh=1.8)
cb = Code(1004, y0, 820, new2, title="decide.py 고친 뒤", lang="py", fs=25, sid="change", lh=1.8)
o += [ca.html(), cb.html(), arrow(926, y0 + ca.h / 2 + 24, 994, y0 + ca.h / 2 + 24, INK, 1, 6, 20)]
o.append(ca.mark(1, 0, "30", BAD, alpha=0.7))
o.append(cb.mark(1, 0, "40", OK, alpha=0.7))
y1 = y0 + ca.h + 48
o.append(T(96, y1 - 6, "고객의 글은 그대로예요: 스프링노트 35권, 나머지 항목도 모두 있음", 32, MSG, 2))
for x, v, c_ in ((96, "사람", HUMAN), (1004, "접수", OK)):
    o.append(p(f"position:absolute;left:{x}px;top:{y1 + 62}px;width:820px;height:116px;border-radius:16px;background:{c_};font-size:52px;font-weight:900;line-height:116px;text-align:center;color:#FFFFFF", v, fade(3)))
o.append(arrow(926, y1 + 120, 994, y1 + 120, INK, 3, 6, 20))
o.append(caption(y1 + 206, "스탬프 기준은 STAMP_DAYS예요. 고친 다음에는 compare.py를 다시 실행해요.", 4))
o.append(why("기준을 프롬프트에 적으면 고칠 때마다 모델이 지키는지 다시 재야 해요", 5))
d.save("change", o, "관리자가 담당자 혼자 정하는 기준을 30에서 40으로 올렸다고 해 볼게요. decide.py 맨 위의 LIMIT을 40으로 바꾸면 스프링노트 35권 주문이 사람에서 접수로 바뀌어요. 모델은 전과 똑같이 항목만 뽑으니 프롬프트는 고치지 않아요. 기준을 프롬프트에 적었다면 문장을 고친 다음 모델이 새 기준을 지키는지 다시 재야 해요. 그 방법은 30개 기준을 적어 줬을 때도 60개 주문을 접수했어요. 스탬프를 며칠 전까지 받는지는 STAMP_DAYS에 적혀 있어요. 숫자를 고친 다음에는 compare.py를 실행해 다른 글의 판정도 확인해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["한 건에 10초가 넘게 걸려요", "그래픽 카드 없이 CPU로 실행 중이에요", "compare.py의 else PRACTICE를 else PRACTICE[::4]로 바꿔요"],
           ["검사 실패", "답이 최대 길이에서 잘려 JSON이 끝나지 않았어요", "틀린 것으로 세고, 실제로는 사람에게 넘겨요"],
           ["거의 모든 글이 사람이에요", "judge.py에서 예시와 reason을 지웠어요", "지운 부분을 되돌려요"],
           ["거의 모든 항목이 없음이에요", "extract.py의 예시를 지웠어요", "채운 예시와 빈 예시를 함께 넣어요"],
           ["No module named 'extract'", "파일이 한 폴더에 모여 있지 않아요", "src의 파일을 모두 ~/bulk-orders에 복사해요"],
           ["점수가 강의와 몇 개 달라요", "Ollama 버전이나 컴퓨터가 달라요", "어떤 글을 잘못 접수했는지 비교해요"]],
          "가장 흔한 문제는 시간이에요. 그래픽 카드가 없는 CPU 4개짜리 서버에서는 24개를 세 방법으로 재는 데 6분쯤 걸렸어요. 오래 걸리면 PRACTICE[::4]로 네 개마다 하나씩, 판정마다 두 개씩 모두 여섯 개만 골라서 재요. 답이 거의 한쪽으로만 나오면 프롬프트의 예시를 지우지 않았는지 확인해요. 점수가 강의와 몇 개 다른 것은 괜찮아요. 어떤 글을 잘못 접수했는지 비교해 보세요.",
          cols=(("메시지·증상", 540), ("원인", 594), ("해결", 594)), fs=27, rowh=114)
d.cheatsheet("단계마다 방법을 고르고 점수를 재는 법",
             ("위에서부터 고르기", SLATE, [("없애기", "하지 않아도 결과가 같거나 나아져요"), ("안내문", "처음부터 빠진 것 없이 받아요"), ("규칙", "조건을 정확한 말로 적을 수 있어요"),
                                    ("모델 한 번", "사람마다 다르게 쓴 글을 읽어요"), ("에이전트", "무엇을 몇 번 찾아볼지 몰라요"), ("사람", "되돌리기 어렵거나 책임이 필요해요"),
                                    ("잘못 접수", "접수하면 안 되는 글을 접수한 횟수")]),
             ("코드", CODE_, [("uv run compare.py", "연습 글 24개로 세 방법 재기"), ("uv run compare.py new", "처음 보는 글 12개로 재기"), ("by_rule(text)", "낱말과 숫자만 보고 나누기"),
                            ("by_model(text)", "모델이 판정까지 하기"), ("read_order(text)", "모델이 항목만 뽑기"), ("decide(order, TODAY)", "판정과 이유 받기"),
                            ("LIMIT, STAMP_DAYS", "기준이 바뀌면 고칠 숫자")]),
             "왼쪽은 단계마다 방법을 고르는 순서이고, 오른쪽은 오늘 쓴 코드예요. 방법을 비교할 때는 맞힌 개수와 잘못 접수를 함께 적어요. 과제로 messages.py의 NEW에 직접 지은 글 다섯 개와 정답을 추가해 보세요. 정답을 정하기 어려운 글은 지우지 말고 따로 적어 둬요. 다음 강의에서 담당자에게 물을 질문으로 써요. 3강에서는 실수 없이 해 달라는 관리자의 말을 확인할 수 있는 통과 조건으로 바꿔요.", kw=(230, 330))

PARTS = [("Lightbulb", MSG, "들어가기", "whole", "big"), ("Settings", SLATE, "단계마다 고르기", "remove", "no_agent"), ("Code", CODE_, "주문 글 나누기", "answers", "compare_out"),
         ("Search", MODEL_, "처음 보는 글", "new_out", "choose"), ("Star", HUMAN, "실제 상황", "confirm", "change")]
WANT = ["cover", "toc", "whole", "six_ways", "big", "remove", "notice", "pick_table", "no_agent", "answers", "rule_code", "rule_out", "judge_code", "extract_code",
        "decide_code", "compare_out", "new_out", "missed", "cost", "choose", "confirm", "change", "trouble", "cheatsheet"]
d.finish(WANT, PARTS, "오늘은 다섯 파트로 진행해요. 1파트에서는 챗봇이 한 단계를 틀렸을 때 생기는 일과 고를 수 있는 여섯 가지 방법을 봐요. 2파트에서는 업무 카드의 다섯 단계마다 방법을 골라요. 3파트에서는 읽고 나누기를 세 가지로 만들어 주문 글 24개로 재요. 4파트에서는 처음 보는 글로 다시 재고, 틀린 방식마다 생기는 일을 비교해 하나를 골라요. 5파트에서는 사람이 확인할 곳과 기준이 바뀔 때 고칠 곳을 정해요.",
         wrap_label="막힐 때 보는 표와 한 장 요약이에요.")
