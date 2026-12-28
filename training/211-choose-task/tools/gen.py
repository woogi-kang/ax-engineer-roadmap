"""Generates every slide of "맡길 일과 맡기지 않을 일 고르기" (AI 에이전트 실무 2강) and slides/deck.json.

Story: the owner asked for a chatbot that does everything. Part 1 shows what one wrong step costs when all five steps sit
in one chatbot, and the six things a step can become (remove, a notice, a rule, one model call, an agent, a person).
Part 2 picks one for each step: the notebook photo goes away, a notice line goes up today, no step needs an agent.
Part 3 builds the hard step (read and sort) three ways and scores them on the same 24 labelled messages. Part 4 opens 12
unseen messages once, looks at what the rules missed, weighs the two kinds of mistake and picks one way. Part 5 keeps the
manager's check before anything is sent and shows where a changed limit is edited.

Real output: tools/gen_outputs.py on 2026-12-28, Ollama 0.40.26 with qwen3:4b-instruct-2507-q4_K_M, saved as
tools/out/211-01.txt (24 practice messages) and 211-02.txt (12 new messages). Every score, count and missed message on
the slides is read from those files; code is read from src/ by line; messages come from src/messages.py. The order log
numbers on remove and notice (105, 46, 17) are lesson 1's baseline.py output. The 40-cup chat on slide 3 and the review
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
RUNN = " 출력은 2026-12-28에 Ollama 0.40.26과 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요."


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
        "오늘은 업무 카드의 단계마다 누가 할지 골라요. 1강에서 매니저에게 묻고 기록을 세어서 업무 카드 한 장을 썼어요. 카드에 적은 일을 받기, 읽기, 다시 묻기, 승인, 전달 다섯 단계로 정리해요. 1강 카드의 '읽고 다시 묻기'는 읽기와 다시 묻기로 나누고, 수첩에 적기와 사진 보내기는 전달 하나로 묶었어요. 사장님은 이걸 전부 챗봇에게 맡기고 싶어 해요. 오른쪽처럼 단계마다 답이 다를 수 있어요. 가장 어려운 읽고 나누기는 세 가지로 만들어 같은 글로 재 보고 골라요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("whole", "1. 들어가기", "통째로 맡긴 챗봇이 40잔을 접수하면 그날 재료가 모자라요")
o.append(T(96, 196, "챗봇 하나에 다섯 단계를 전부", 28, MODEL_, 1))
seg = "".join(f'<div style="flex:1;height:100%;display:flex;align-items:center;justify-content:center;{"" if k == 4 else "border-right:3px solid #FFFFFF;"}background:{rgba(BAD, 1) if k == 3 else MODEL_};box-sizing:border-box">'
              + p("font-size:34px;font-weight:700;color:#FFFFFF;white-space:nowrap", s) + "</div>" for k, s in enumerate(["받기", "읽기", "다시 묻기", "승인", "전달"]))
o.append(div(96, 248, 1728, 100, "border-radius:16px;overflow:hidden;display:flex;flex-direction:row", seg, rise(1)))
b1, h1 = bubble(96, 426, 900, "13일 오전 11시에 라떼 20잔,\n아이스티 20잔 찾으러 갈게요.", who="손님 · 3월 10일", color=MSG, order=2, fs=40, lines=2)
b2, h2 = bubble(196, 426 + h1 + 28, 800, "주문 확인했어요. 13일 오전 11시에 뵐게요.", who="챗봇 · 바로 답장", color=MODEL_, order=2, fs=40, lines=1)
o += [b1, b2]
o.append(arrow(1305, 356, 1305, 432, BAD, 3, 5, 18))
TL = [("3월 10일", "사장님께 여쭤보지 않고 접수했어요", INK), ("3월 12일", "사장님은 아직 몰라요", INK), ("3월 13일", "재료와 일손이 모자라요", BAD)]
o.append(div(1124, 476, 4, 260, f"background:{BAD}", attrs=fade(3)))
for k, (day, what, c) in enumerate(TL):
    y = 448 + k * 130
    o.append(div(1114, y + 16, 24, 24, f"border-radius:50%;background:{BAD}", attrs=fade(3) + DELAY(k * 120)))
    o.append(T(1166, y, day, 26, GRAY, 3))
    o.append(T(1166, y + 38, what, 36, c, 3))
o.append(caption(880, "틀린 단계는 승인 하나예요. 한 덩어리로 맡기면 그 단계만 떼어 고치기도 어려워요.", 4))
d.save("whole", o, "다섯 단계를 통째로 맡기면 한 단계의 실수가 끝까지 가요. 손님이 라떼 20잔과 아이스티 20잔, 합쳐서 40잔을 부탁했어요. 매니저라면 사장님께 먼저 여쭤봐요. 챗봇은 승인 단계를 건너뛰고 바로 접수했어요. 사장님은 그 사실을 모르고, 13일 아침에야 재료와 일손이 모자란 걸 알아요. 이 대화는 장면을 보여 주려고 지은 예예요. 그런데 오늘 뒤에서 작은 모델이 60잔 주문을 정말로 접수하는 결과를 봐요. 그래서 전부 맡길지 말지를 묻기 전에 단계부터 나눠요.", part=("p1", "들어가기"))

o = d.page("six_ways", "1. 들어가기", "단계마다 고를 수 있는 것은 여섯 가지예요")
SIX = [("없애기", INK, "하지 않아도 결과가 같거나 나아요", "수첩 사진 보내기"),
       ("안내문이나 양식", SLATE, "받을 때부터 빠지지 않게 할 수 있어요", "채널 첫인사 한 줄"),
       ("규칙 (코드)", CODE_, "조건을 말로 정확히 적을 수 있어요", "개수 세어 견주기"),
       ("모델 한 번", MODEL_, "표현이 제각각인 글을 읽어야 해요", "주문 글에서 칸 뽑기"),
       ("에이전트", "#0A5F67", "무엇을 몇 번 찾아볼지 미리 몰라요", "이 업무에는 없어요"),
       ("사람", HUMAN, "틀리면 되돌리기 어려워요", "알레르기, 불만")]
for k, (nm, c, when, ex) in enumerate(SIX):
    x, y = 96 + k * 84, 210 + k * 110
    inner = (p(f"flex:none;width:330px;height:100%;background:{c};color:#FFFFFF;font-size:34px;font-weight:700;line-height:94px;text-align:center;white-space:nowrap", nm)
             + p(f"flex:none;width:590px;padding-left:30px;box-sizing:border-box;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", when)
             + p(f"flex:1;font-size:26px;color:{SUB};white-space:nowrap", "예: " + ex if k != 4 else ex))
    o.append(div(x, y, 1308, 94, f"background:#FFFFFF;border-radius:12px;overflow:hidden;display:flex;flex-direction:row;align-items:center", inner, rise(1) + DELAY(k * 110)))
o.append(arrow(97, 337, 478, 836, INK, 2, 5, 20))
o.append(T(96, 838, "위에서부터<br>차례로 봐요", 30, INK, 2))
o.append(caption(890, "위에서 멈출수록 만들 것과 고장 날 것이 적어요.", 3, x=750, w=1074))
d.save("six_ways", o, "단계 하나를 맡기는 길은 여섯 가지예요. 맨 위는 없애기예요. 하지 않아도 결과가 같으면 만들 것이 없어요. 그다음은 안내문이나 양식이에요. 받을 때부터 빠지지 않게 하면 뒤 단계가 쉬워져요. 조건을 말로 정확히 적을 수 있으면 규칙을 코드로 짜요. 표현이 제각각인 글을 읽어야 할 때 모델을 한 번 불러요. 에이전트는 무엇을 몇 번 찾아봐야 할지 미리 모를 때 써요. 틀리면 되돌리기 어렵거나 책임질 사람이 필요한 일은 사람이 해요. 오른쪽 끝은 카페의 예예요. 늘 위에서부터 보고, 되는 곳에서 멈춰요.")

o = d.page("big", "1. 들어가기", "단계마다 하나씩 고르고, 어려운 한 단계만 세 가지로 재요")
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
WAYS = [("낱말 규칙", CODE_, "모델 없이 낱말과 숫자만"), ("모델이 판정까지", MODEL_, "규칙을 프롬프트에 적어요"), ("모델은 뽑고 코드가 판정", CODE_, "모델은 칸만, 판정은 if")]
for k, (nm, c, s) in enumerate(WAYS):
    o.append(nbox(128 + k * 562, 526, 540, 126, nm, c, s, order=3, fs=36, mono=False, attrs=DELAY(k * 120)))
o.append(arrow(960, 690, 960, 740, INK, 4, 5, 16))
o.append(T(96, 716, "3~4파트 · 같은 글로 재고 골라요", 28, GRAY, 4))
GO = [("연습 글 24개", MSG, 96), ("처음 보는 글 12개", MSG, 690), ("잘못 접수로 고르기", BAD, 1284)]
for k, (nm, c, x) in enumerate(GO):
    o.append(nbox(x, 766, 540, 110, nm, c, order=4, fs=36, mono=False, attrs=DELAY(k * 120)))
    if k < 2:
        o.append(arrow(x + 546, 821, x + 586, 821, GRAY, 4, 4, 14))
o.append(caption(898, "맞은 개수 옆에, 접수하면 안 되는 글을 접수한 개수를 따로 세요.", 5))
d.save("big", o, "오늘의 큰 그림이에요. 먼저 다섯 단계를 보고 단계마다 하나씩 골라요. 네 단계는 이야기만으로 정할 수 있어요. 읽고 나누기만 규칙이 나을지 모델이 나을지 말로는 알 수 없어요. 그래서 세 가지로 만들어요. 낱말만 보는 규칙, 모델이 판정까지 하는 방법, 모델은 칸만 뽑고 코드가 판정하는 방법이에요. 셋 다 같은 연습 글 24개로 재고, 고치는 일을 다 끝낸 뒤 처음 보는 글 12개로 한 번 더 재요. 맞은 개수만 보지 않고, 접수하면 안 되는 글을 접수한 개수를 따로 세서 골라요.")

# =====================================================================================================================
# part 2: 단계마다 고르기
# =====================================================================================================================
o = d.page("remove", "2. 단계마다 고르기", "수첩 사진은 자동화하지 않고 없애요")
o.append(T(96, 200, "지금", 32, INK, 1))
B = [(96, "종이 수첩에 적기", HUMAN, "매니저"), (740, "사진 찍어 보내기", GRAY, "저녁마다"), (1384, "받아서 읽기", HUMAN, "제빵 담당 민호 씨")]
for k, (x, nm, c, s) in enumerate(B):
    o.append(nbox(x, 262, 440, 150, nm, c, s, order=1, fs=38, mono=False, attrs=DELAY(k * 100)))
    if k < 2:
        o.append(arrow(x + 450, 337, x + 634, 337, GRAY, 1, 5, 18))
o.append(curve("M1604,424 C1604,540 316,540 316,428", BAD, 2, head=(316, 428, -90), dash=True))
o.append(label(960, 511, "민호 씨가 다시 물어요 · 4주 105건 중 17건", BAD, 2, size=32, mono=False))
o.append(div(796, 317, 328, 6, f"background:{BAD};border-radius:3px", attrs=WIPE(3)))
o.append(p(f"position:absolute;left:870px;top:194px;width:180px;height:56px;border-radius:12px;background:{INK};font-size:32px;font-weight:700;line-height:56px;text-align:center;color:#FFFFFF", "없애기", fade(3)))
o.append(T(96, 616, "없앤 뒤", 32, INK, 4))
o.append(nbox(96, 678, 440, 150, "확정한 주문 글", MSG, "이미 글로 있어요", order=4, fs=38, mono=False))
o.append(arrow(546, 753, 1374, 753, OK, 4, 7, 24))
o.append(label(960, 753, "글 그대로 보내요", OK, 4, size=36, mono=False))
o.append(nbox(1384, 678, 440, 150, "받아서 읽기", HUMAN, "제빵 담당 민호 씨", order=4, fs=38, mono=False))
o.append(caption(880, "손글씨 사진을 읽는 프로그램을 만들 일도 함께 사라져요. 다시 묻는 일이 얼마나 주는지는 바꾼 뒤에 세요.", 5))
d.save("remove", o, "없앨 수 있는 일은 자동화하기 전에 없애요. 매니저는 주문을 수첩에 적고, 저녁마다 사진을 찍어 민호 씨에게 보내요. 1강에서 센 기록을 보면 4주 105건 가운데 17건은 민호 씨가 다시 물었어요. 이 단계를 자동화한다면 손글씨 사진을 읽는 프로그램을 떠올리기 쉬워요. 그런데 손님 주문은 처음부터 글이었어요. 확정한 주문을 글 그대로 보내면 사진도, 사진을 읽는 프로그램도 필요 없어요. 17건이 0건이 된다고 말하지는 않아요. 바꾼 뒤에 다시 세어야 알 수 있어요.", part=("p2", "단계마다 고르기"))

o = d.page("notice", "2. 단계마다 고르기", "안내문 한 줄은 오늘 바로 걸 수 있어요")
o.append(div(96, 206, 1728, 390, f"background:#FFFFFF;border-radius:20px;border:3px solid {SLATE};overflow:hidden",
             f'<div style="height:72px;background:{SLATE};display:flex;align-items:center;padding:0 40px">' + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", "우리 카페 채널 · 첫인사") + "</div>"
             + p(f"padding:46px 48px 0 48px;font-size:58px;font-weight:700;line-height:1.75;color:{INK};white-space:nowrap",
                 f'단체 주문은 {hl("날짜", MSG, 1)}, {hl("시각", MSG, 1)}, {hl("메뉴와 개수", MSG, 1)},<br>{hl("받는 방법", MSG, 1)}(찾으러 오기나 배달)을 함께 적어 주세요.'), ' id="greet"'))
o.append(T(96, 646, "지난 4주 단체 주문 105건 (1강의 기록)", 28, GRAY, 2))
w46 = round(1728 * 46 / 105)
o.append(div(96, 696, 1728, 110, "border-radius:14px;overflow:hidden;display:flex;flex-direction:row",
             f'<div style="width:{w46}px;height:100%;background:{MSG};display:flex;align-items:center;justify-content:center">' + p("font-size:36px;font-weight:700;color:#FFFFFF;white-space:nowrap", "다시 물은 주문 46건") + "</div>"
             + f'<div style="flex:1;height:100%;background:#D9DCE3;display:flex;align-items:center;justify-content:center">' + p(f"font-size:36px;font-weight:700;color:{SUB};white-space:nowrap", "한 번에 다 적힌 주문 59건") + "</div>", WIPE(2)))
o.append(T(96, 818, "이 칸이 줄어들지 봐요", 30, MSG, 3))
o.append(caption(886, "몇 건이 줄지는 아직 몰라요. 4강에서 '만들지 않는 안'으로 다시 꺼내요.", 3))
d.save("notice", o, "다시 묻는 일은 묻기 전에 줄이는 쪽이 먼저예요. 채널 첫인사에 한 줄을 적어요. 날짜, 시각, 메뉴와 개수, 받는 방법을 함께 적어 달라는 말이에요. 코드도 모델도 필요 없어서 오늘 바로 걸 수 있어요. 1강의 기록에서는 105건 중 46건이 빠진 것이 있어서 다시 물었어요. 안내문을 건 뒤 이 46건이 얼마나 줄지는 아직 몰라요. 첫인사를 읽지 않는 손님도 있어요. 그래서 안내문을 걸고, 그래도 빠진 글에는 다시 묻는 초안을 만들어요. 4강에서 제안서를 쓸 때 이 안을 만들지 않는 안으로 다시 꺼내요.")

o = d.page("pick_table", "2. 단계마다 고르기", "다섯 단계 가운데 모델 이야기는 한 줄뿐이에요")
PICK = [["글 받기", "그대로", "손님이 쓰던 채널을 바꾸지 않아요"],
        ["읽고 나누기", "규칙 또는 모델 한 번", "재 보고 골라요"],
        ["빠진 것 다시 묻기", "안내문, 그다음 초안", "빠지지 않게 하는 것이 먼저예요"],
        ["30개 넘는 주문 승인", "사람", "재료와 일손은 사장님이 알아요"],
        ["수첩에 적고 사진 보내기", "없애기", "글로 보내면 읽지 못할 일이 없어요"]]
o.append(table(96, 196, 1728, [("단계", 560), ("고르기", 500), ("까닭", 668)], PICK, fs=36, rowh=112,
               colors={(0, 1): GRAY, (1, 1): MODEL_, (2, 1): SLATE, (3, 1): HUMAN, (4, 1): INK}, attrs=STAGGER(1, 110)))
o.append(outline(2, 72, 196 + 100 + 112 + 1, 1776, 112, MODEL_, 5, 14))
o.append(caption(880, "읽고 나누기만 말로 정하지 못해서, 다음 파트에서 만들어 재요.", 2, color=MODEL_))
d.save("pick_table", o, "업무 카드의 다섯 단계를 표로 채웠어요. 글 받기는 그대로 둬요. 손님이 쓰던 채널을 바꾸면 손님이 새로 배워야 해요. 다시 묻기는 안내문을 먼저 걸고, 그래도 빠지면 다시 묻는 초안을 만들어요. 30개 넘는 주문의 승인은 사장님이 해요. 그날 재료와 일손을 아는 사람이 사장님이니까요. 사진 보내기는 앞에서 본 대로 없애요. 남은 읽고 나누기 한 줄만 규칙이 나을지 모델이 나을지 아직 몰라요. 표를 보기 전에 각자 먼저 채워 보고 견줘요. 다르게 골랐다면 까닭을 말해 봐요.")

o = d.page("no_agent", "2. 단계마다 고르기", "볼 것이 정해진 일이라 에이전트가 필요 없어요")
F = [(96, 250, "주문 글", MSG, None), (402, 310, "읽기", MODEL_, "모델 한 번"), (768, 716, "빠진 것이 있나? 기준을 넘나?", CODE_, "코드"), (1540, 284, "적기", OK, "접수")]
for k, (x, w, nm, c, s) in enumerate(F):
    o.append(nbox(x, 300, w, 160, nm, c, s, order=1, fs=38, mono=False, attrs=DELAY(k * 100)))
    if k < 3:
        o.append(arrow(x + w + 6, 380, F[k + 1][0] - 6, 380, GRAY, 1, 5, 16))
o.append(T(768, 236, "확인은 늘 코드가 해요", 32, CODE_, 2, w=716, align="center"))
for x, nm, c in ((768, "다시 묻기", MSG), (1154, "사장님께 여쭤보기", HUMAN)):
    w = 340
    cx = 938 if x == 768 else 1324
    o.append(arrow(cx, 468, cx, 560, c, 3, 5, 18))
    o.append(nbox(cx - 170, 568, w, 120, nm, c, order=3, fs=34, mono=False))
o.append(T(938 + 20, 492, "있어요", 26, MSG, 3))
o.append(T(1324 + 20, 492, "넘어요", 26, HUMAN, 3))
o.append(T(402, 480, "주문 글 하나에", 28, MODEL_, 2, w=310, align="center"))
o.append(T(402, 530, "모델은 한 번만", 40, MODEL_, 2, w=310, align="center"))
o.append(div(96, 752, 1728, 3, f"background:{LINE}"))
o.append(T(96, 778, "에이전트가 맞는 일", 30, GRAY, 4))
o.append(T(410, 774, "무엇을 몇 번 찾아봐야 할지 미리 모르는 일", 36, INK, 4))
o.append(caption(880, "확인을 코드가 하면 어느 칸에서 틀렸는지 바로 보이고, 모델을 부르는 횟수도 정해져요.", 4))
d.save("no_agent", o, "단체 주문은 볼 것이 늘 같아서 에이전트를 쓰지 않아요. 글을 읽고, 빠진 것이 있는지와 기준을 넘는지 보고, 둘 다 아니면 적어요. 다음에 할 일을 모델이 고를 까닭이 없어요. 모델은 글을 읽는 첫 칸에서 한 번만 불러요. 에이전트와 하네스 1강에서 본 워크플로와 같은 모양이에요. 에이전트가 맞는 일은 따로 있어요. 무엇을 몇 번 찾아봐야 할지 미리 모르는 일이에요. 과목 이름은 AI 에이전트 실무지만, 에이전트가 필요 없다고 말하는 것도 이 일의 결과예요.")

# =====================================================================================================================
# part 3: 주문 글 나누기
# =====================================================================================================================
o = d.page("answers", "3. 주문 글 나누기", "주문 글 24개에 정답을 먼저 붙여요")
assert all(sum(a == v for _, a in PRACTICE) == 8 for v in VC)
PICKS = [(0, "네 가지가 모두 적혀 있어요", []), (10, "시각이 없어요", []), (17, "합치면 45개라 사장님께 여쭤봐요", ["라떼 20잔", "아메리카노 25잔"])]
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
o.append(caption(890, "접수는 바로 적을 글, 되묻기는 빠진 것이 있는 글, 사람은 매니저나 사장님이 직접 답할 글이에요.", 4))
d.save("answers", o, "재려면 정답이 먼저 있어야 해요. 연습 글 24개에 매니저라면 무엇이라고 답할지를 하나씩 붙였어요. 답은 셋 중 하나예요. 접수는 바로 적을 수 있는 주문, 되묻기는 빠진 것이 있는 주문, 사람은 직접 답할 글이에요. 여덟 개씩 있어요. 셋째 글은 날짜와 시각이 모두 있어서 접수처럼 보이지만, 더하면 45개라 사람이에요. 오늘은 3월 10일 화요일로 정해 뒀어요. 그래야 내일이나 금요일의 뜻이 바뀌지 않아요. 글은 모두 실습용으로 지은 거라 실제 손님 글보다 쉬울 수 있어요.", part=("p3", "주문 글 나누기"))

o = d.page("rule_code", "3. 주문 글 나누기", "모델을 부르기 전에 낱말 규칙의 점수부터 재요")
c = Code(96, 196, 1728, src("rules.py", 4, 18), title="rules.py", lang="py", fs=28, sid="rule_code")
o.append(c.html())
i = c.find("알레르기")
o.append(c.mark(1, i, '"알레르기|못 먹|취소|환불|바꿔|변경|상했|책임자"', HUMAN))
o.append(c.tag(1, i + 1, "이 낱말이 있으면 사람에게", HUMAN))
i = c.find("counts = ")
o.append(c.under(2, i, r"(\d+) ?(?:잔|개)", lt(CODE_)))
o.append(c.tag(2, i, "숫자 + 잔, 개", CODE_))
i = c.find("has_day =")
o.append(c.band(3, i, i + 2, CODE_, 0.24))
o.append(c.tag(3, i + 1, "날짜, 시각, 받는 방법이 있나", CODE_))
i = c.find('return "접수"')
o.append(c.tag(4, i, "넷이 다 있어야 접수", OK))
o.append(why("모델이 이 점수보다 낫지 않으면 모델을 쓸 까닭이 없어요", 5))
d.save("rule_code", o, "rules.py는 모델 없이 낱말과 숫자만 봐요. 맨 위에서 알레르기, 취소, 환불 같은 낱말이 있으면 사람에게 넘겨요. 그다음 잔이나 개 앞의 숫자를 모두 더해 너무 많으면 사람에게 넘겨요. 케이크인데 오늘이나 내일이라는 말이 있어도 사람이에요. 가운데 세 줄은 날짜, 시각, 받는 방법이 있는지 봐요. 개수까지 넷이 다 있으면 접수, 하나라도 없으면 되묻기예요. re.search는 LLM 운영 4강에서 썼어요. 이 규칙의 점수가 기준이에요. 빠르고 공짜라서, 모델은 이보다 나아야 쓸 까닭이 생겨요.")

R = S1[0]
o = d.page("rule_out", "3. 주문 글 나누기", "규칙은 22개를 맞혔고, 한글로 적은 숫자 두 개를 못 읽었어요")
rows = [("cmd", "uv run compare.py")] + [("out", l) for l in R["lines"]]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 36), title="터미널", sid="rule_out")
o.append(t.html())
o.append(t.mark(1, t.find("딸기"), "한 개", MSG, alpha=0.6))
o.append(t.mark(1, t.find("카페라떼"), "여덟 잔", MSG, alpha=0.6))
o.append(t.mark(2, t.find("맞음"), f"맞음 {R['right']}/{R['n']}", OK, alpha=0.6))
gy = 200 + t.h + 60
o.append(cells(96, gy, R["right"], R["n"], R["wrong"], 62, 130, 10.43, 3))
o.append(T(96, gy + 146, f"맞음 {R['right']}개", 34, OK, 3))
o.append(T(96 + R["right"] * 72.43, gy + 146, "되묻기로 간 두 글", 28, SUB, 3, weight=700, w=160, align="left", lh=1.3))
o.append(T(420, gy + 146, f"잘못 접수 {R['wrong']}건", 34, BAD, 3))
o.append(caption(886, "못 읽은 글은 되묻기로 갔어요. 손님이 한 번 더 답하면 되는 실수예요.", 4))
d.save("rule_out", o, "낱말 규칙만으로 24개 중 22개를 맞혔고, 잘못 접수는 0건이에요. 생각보다 높아요. 틀린 두 글을 보면 케이크 한 개, 카페라떼 여덟 잔이에요. 규칙은 숫자 글자 뒤의 잔과 개만 찾아서, 한글로 적은 한과 여덟을 개수로 보지 못했어요. 개수가 없다고 보고 되묻기로 보냈어요. 접수라고 잘못 나온 글은 없었어요. 잘못 접수는 되묻거나 사람에게 넘겨야 할 글을 접수라고 한 개수예요. 이 덱에서는 맞은 개수 옆에 늘 이 숫자를 같이 봐요. 아래 네모는 글 하나가 한 칸이에요." + RUNN)

jc = src("judge.py", 7, 22)
o = d.page("judge_code", "3. 주문 글 나누기", "두 번째 방법은 매니저의 규칙을 프롬프트에 적고 판정까지 맡겨요")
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
o.append(c.tag(3, c.find("class Verdict"), "답 모양은 두 칸", SET))
o.append(why("까닭을 먼저 쓰게 하면, 모델이 그 까닭을 보고 판정을 이어 써요", 4))
d.save("judge_code", o, "judge.py는 규칙을 읽는 일부터 판정까지 모델에게 맡겨요. 프롬프트 위쪽에 매니저의 규칙 세 줄을 적었어요. 그 아래에는 판정마다 예시를 하나씩 넣었어요. 답은 reason과 verdict 두 칸이고, 까닭을 먼저 쓰게 했어요. 처음 시험에서는 예시와 까닭이 없어서 모두 사람이라고 답했고, 24개 중 8개만 맞고 잘못 접수는 0건이었어요. 그 점수로 견주면 모델에게 불리해서, 다음 방법과 같은 세 가지 손님 글로 예시를 맞춘 뒤 다시 쟀어요. 이 방법에서는 숫자를 더하고 날짜를 세는 일까지 모델이 해요.")

ex_t, ex_j = src("extract.py", 28, 28)[3:], json.loads(src("extract.py", 29, 29)[3:])
o = d.page("extract_code", "3. 주문 글 나누기", "세 번째 방법은 모델에게 칸만 채우게 해요")
PAIR = [("녹차 8잔", MSG), ("4월 2일", MODEL_), ("오전 11시", SET), ("가지러 갈게요", CODE_)]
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
for key, val, c_ in (("items", '{"menu": "녹차", "qty": 8}', MSG), ("day", '"4월 2일"', MODEL_), ("time", '"오전 11시"', SET), ("way", '"찾으러 감"', CODE_)):
    o.append(j.mark(2, j.find(f'"{key}"'), val, c_, alpha=0.6))
yb = 372 + c.h
o.append(caption(yb + 28, "접수, 되묻기, 사람이라는 말이 어디에도 없어요. 30개나 이틀 같은 기준도 적지 않았어요.", 3))
o.append(why("글을 읽는 일과 기준을 지키는 일을 나누면, 틀렸을 때 어느 쪽인지 알 수 있어요", 4))
d.save("extract_code", o, "extract.py는 같은 모델에게 칸만 채우게 해요. 왼쪽 Order에 칸이 여섯 개 있어요. 바꾸거나 취소하는 글인지, 못 먹는 음식 이야기가 있는지, 메뉴와 개수, 날짜, 시각, 받는 방법이에요. 위의 글은 프롬프트에 넣은 예시예요. 오른쪽은 그 글의 예시 답이고, 같은 색이 같은 말이에요. 가지러 갈게요는 받는 방법 칸에 찾으러 감으로 들어가요. 글에 없으면 없음이라고 쓰게 했고, 개수가 없으면 0이에요. 접수인지 아닌지는 묻지 않아요.")

o = d.page("decide_code", "3. 주문 글 나누기", "판정은 decide.py의 if가 해요")
c = Code(96, 196, 1728, src("decide.py", 49, 64), title="decide.py", lang="py", fs=26, sid="decide_code")
o.append(c.html())
i = c.find("order.change")
o.append(c.band(1, i, i + 3, HUMAN, 0.26))
o.append(c.tag(1, i + 1, "모델이 채운 두 칸만 봐요", HUMAN))
i = c.find("lost = ")
o.append(c.band(2, i, i + 2, MSG, 0.26))
o.append(c.tag(2, i, "없음이나 0으로 온 칸을 모아요", MSG))
i = c.find("total = ")
o.append(c.mark(3, i, "sum(item.qty for item in order.items)", CODE_, alpha=0.6))
o.append(c.tag(3, i, "더하기는 코드가 해요", CODE_))
i = c.find("(day - today).days")
o.append(c.mark(4, i, "(day - today).days", CODE_, alpha=0.6))
o.append(c.tag(4, i + 1, "날짜 빼기도 코드가 해요", CODE_))
o.append(c.tag(4, c.find('return "접수"'), "여기까지 온 글만 접수", OK))
o.append(why("같은 칸이 들어오면 늘 같은 판정이 나오고, 까닭도 함께 남아요", 5))
d.save("decide_code", o, "decide.py는 모델이 채운 칸을 받아 판정해요. 모델은 부르지 않아요. 바꾸거나 취소하는 글, 못 먹는 음식 이야기는 바로 사람에게 넘겨요. missing 함수는 없음이나 0으로 온 칸의 이름을 모아요. 그 이름이 되묻기의 까닭으로 같이 나와서, 무엇을 다시 물을지 바로 알아요. 개수를 더하고 날짜를 빼는 일은 파이썬이 해요. LIMIT과 CAKE_DAYS는 파일 맨 위에 이름을 붙여 둔 숫자예요. 끝까지 내려온 글만 접수가 돼요. 같은 칸을 넣으면 늘 같은 판정이 나와요.")


def score_rows(o, S, w, h, gap, x_num, ys):
    for k, r in enumerate(S):
        y = ys[k]
        o.append(T(96, y, r["name"], 34, NAME_C[k] if k != 1 else MODEL_, 1 + k))
        o.append(cells(96, y + 60, r["right"], r["n"], r["wrong"], w, h, gap, 1 + k))
        o.append(T(x_num, y + 20, f'{r["right"]}<span style="font-size:34px;color:{GRAY}">/{r["n"]}</span>', 64, OK, 1 + k, weight=900, mono=True, lh=1.2))
        o.append(T(x_num, y + 104, f'잘못 접수 {r["wrong"]}건', 34, BAD, 1 + k, weight=900))


o = d.page("compare_out", "3. 주문 글 나누기", "같은 모델에게 칸만 맡기니 잘못 접수가 6건에서 1건이 됐어요")
score_rows(o, S1, 50, 96, 9, 1550, (196, 440, 648))
o.append(outline(4, 72, 406, 1776, 430, INK, 4, 16))
o.append(label(1000, 406, "모델과 글은 같고, 판정하는 쪽만 달라요", INK, 4, size=28, mono=False))
o.append(legend(884, 5))
d.save("compare_out", o, f"맞은 개수와 잘못 접수를 같이 봐요. 낱말 규칙은 22개를 맞혔고 잘못 접수가 0건이에요. 모델이 판정까지 하면 17개로 내려가고, 잘못 접수가 6건이에요. 60잔 주문도, 내일 찾을 케이크도 접수했어요. 글은 읽었는데 규칙을 놓친 거예요. 같은 모델에게 칸만 맡기고 코드가 판정하니 23개를 맞혔고 잘못 접수는 1건이에요. 한 건에 걸린 시간은 규칙이 0초에 가깝고, 모델을 쓰는 두 방법은 {S1[1]['sec']}초와 {S1[2]['sec']}초였어요. 마지막 1건은 16일 오전 10시 아메리카노 12잔이요라는 글이에요. 받는 방법이 없는데 모델이 찾으러 감으로 채웠어요. 코드는 채워진 칸이 지어낸 것인지 몰라요." + RUNN)

# =====================================================================================================================
# part 4: 처음 보는 글
# =====================================================================================================================
o = d.page("new_out", "4. 처음 보는 글", "처음 보는 글 12개에서는 규칙이 절반도 못 맞혔어요")
score_rows(o, S2, 100, 96, 17, 1550, (206, 420, 634))
for k, r in enumerate(S1):
    o.append(T(96 + 720, 206 + k * 214 + 6, f'연습 글에서는 {r["right"]}/{r["n"]}, 잘못 접수 {r["wrong"]}건', 28, GRAY, 1 + k, w=667, align="right"))
o.append(caption(858, "규칙과 프롬프트를 다 고친 뒤 한 번만 쟀어요. 12개뿐이라 11개와 10개의 차이는 말하지 못해요.", 4))
o.append(legend(916, 4))
d.save("new_out", o, "지금까지의 점수는 규칙과 예시를 만들며 보던 글로 쟀어요. 그래서 손을 다 뗀 뒤 처음 보는 글 12개로 한 번만 다시 쟀어요. 낱말 규칙은 5개를 맞혔고 잘못 접수가 1건이에요. 연습에서는 1개 차이로 뒤졌는데 여기서는 절반도 못 맞혔어요. 모델이 판정까지 하면 6개에 잘못 접수가 6건이에요. 모델은 뽑고 코드가 판정하면 11개에 잘못 접수가 1건이에요. 새 글은 12개뿐이라 한 개가 8%예요. 11개와 10개의 차이는 말하기 어렵고, 5개와 11개의 차이는 말할 수 있어요. 이 결과를 보고 규칙을 고치면 그때부터 이 12개도 연습 글이 돼요." + RUNN, part=("p4", "처음 보는 글"))

R2 = S2[0]
o = d.page("missed", "4. 처음 보는 글", "규칙은 \"견과류 들어간 거 빼고\"를 그대로 접수했어요")
rows = [("cmd", "uv run compare.py new")] + [("out", l) for l in R2["lines"]]
t = Term(96, 196, 1728, rows, fs=fit_fs(rows, 1728, 32), title="터미널", sid="missed")
o.append(t.html())
for needle, w_ in (("두 시쯤", "두 시쯤"), ("마흔 잔", "마흔 잔"), ("줄여도", "줄여도"), ("덜 왔어요", "덜 왔어요")):
    o.append(t.under(1, t.find(needle), w_, lt(MSG)))
i = t.find("견과류")
o.append(t.rows_band(2, i, i, BAD, 0.42))
o.append(t.box(3, i, "견과류 들어간 거 빼고", lt(BAD), pad=5))
yy = 196 + t.h + 34
o.append(T(96, yy, "규칙이 아는 말", 28, CODE_, 4))
o.append(T(400, yy - 4, "알레르기, 못 먹, 취소, 환불, 바꿔, 변경, 상했, 책임자", 34, CODE_, 4))
o.append(T(96, yy + 54, "손님이 쓴 말", 28, MSG, 4))
o.append(T(400, yy + 50, "견과류 들어간 거 빼고, 줄여도, 덜 왔어요", 34, MSG, 4))
o.append(caption(894, "틀린 일곱 개 가운데 하나가 접수예요. 규칙도 틀리면 잘못 접수가 생겨요.", 5))
d.save("missed", o, "가장 위험한 실수는 견과류 들어간 거 빼고를 접수한 거예요. 견과류를 못 먹는 사람이 있을지도 모르는 글이라 매니저가 직접 답해야 해요. 규칙에는 알레르기와 못 먹이라는 낱말만 있어서 이 말을 몰랐어요. 밑줄 친 말도 마찬가지예요. 두 시쯤, 마흔 잔, 줄여도, 덜 왔어요는 적어 두지 않은 말이에요. 낱말을 더 적으면 이 글들은 맞힐 수 있어요. 그래도 다음 손님은 또 다른 말을 써요. 표현이 제각각인 글을 읽는 일은 모델이 더 잘해요. 맞은 것은 12개 중 5개이고, 잘못 접수는 1건이에요." + RUNN)

o = d.page("cost", "4. 처음 보는 글", "같은 한 개를 틀려도 손해는 달라요")
COST = [["접수할 것을 되물음", "손님이 한 번 더 답해요", "쉬워요"],
        ["접수할 것을 사람에게 넘김", "매니저가 직접 읽어요. 지금과 같아요", "쉬워요"],
        ["되물을 것을 접수", "시각이나 받는 방법을 모른 채 준비해요", "그날 알면 늦어요"],
        ["사람이 볼 것을 접수", "재료가 모자라거나, 알레르기를 놓쳐요", "어려워요"]]
o.append(table(120, 200, 1680, [("틀린 방식", 560), ("생기는 일", 760), ("되돌리기", 360)], COST, fs=36, rowh=140,
               colors={(0, 2): OK, (1, 2): OK, (2, 0): BAD, (3, 0): BAD, (2, 2): BAD, (3, 2): BAD}, attrs=STAGGER(1, 160)))
o.append(div(96, 606, 1728, 280, f"border:5px solid {BAD};border-radius:16px;background:{rgba(BAD, 0.06)}", attrs=fade(2)))
o.append(p(f"position:absolute;left:1290px;top:582px;width:200px;height:54px;border-radius:12px;background:{BAD};font-size:32px;font-weight:700;line-height:54px;text-align:center;color:#FFFFFF", "잘못 접수", fade(2)))
o.append(caption(908, "맞은 개수가 같으면 잘못 접수가 적은 쪽을 골라요.", 3))
d.save("cost", o, "맞은 개수만 보면 틀린 방식이 보이지 않아요. 접수할 주문을 되물으면 손님이 한 번 더 답하면 돼요. 접수할 주문을 사람에게 넘기면 매니저가 직접 읽어요. 지금 하는 일과 같아서 더 나빠지지 않아요. 아래 두 줄은 달라요. 빠진 것을 묻지 않고 접수하면 시각이나 받는 방법을 모른 채 준비해요. 사람이 볼 글을 접수하면 재료가 모자라거나 알레르기를 놓쳐요. 되돌리기 어려운 이 두 줄이 잘못 접수예요. 내 업무에서도 틀린 방식마다 생기는 일을 적고, 어느 쪽을 따로 셀지 정해요.")

o = d.page("choose", "4. 처음 보는 글", "모델은 칸을 뽑고 코드가 판정하는 방법을 골라요")
P_ = [(96, 340, "주문 글", MSG, None), (556, 400, "칸 뽑기", MODEL_, "모델 한 번"), (1076, 340, "판정", CODE_, "decide.py")]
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
for k, (m, y_) in enumerate(((r1["miss"][0], "받는 방법이 없어요"), (r2["miss"][0], "시각이 '오전'뿐이에요"))):
    y = gy + 200 + k * 62
    o.append(div(96, y + 12, 26, 26, f"border-radius:6px;background:{BAD}", attrs=fade(4)))
    o.append(T(140, y, e(m[2]), 34, INK, 4))
    o.append(T(860, y + 3, y_, 30, BAD, 4))
o.append(caption(890, "세 방법의 점수가 비슷했다면 규칙을 골라요. 빠르고, 공짜이고, 까닭이 바로 보여요.", 5))
d.save("choose", o, "여기서는 모델은 뽑고 코드가 판정하는 방법을 골라요. 두 번 잰 글을 더하면 36개 가운데 34개를 맞혔고, 잘못 접수는 2건이에요. 낱말 규칙은 새 글에서 5개만 맞고 1건을 잘못 접수했어요. 모델이 판정까지 하면 연습 글에서 17개, 새 글에서 6개를 맞혔고, 잘못 접수는 두 번 모두 6건이었어요. 남은 2건을 보면 하나는 받는 방법이 없는 글이고, 하나는 시각이 오전뿐인 글이에요. 두 글 모두 모델이 칸을 채워서 코드가 빠진 것이 없다고 봤어요. 2건은 0건이 아니에요. 그래서 다음 장에서 사람을 한 번 더 세워요. 세 방법의 점수가 비슷했다면 규칙을 골라요. 만들 것이 적고 왜 그렇게 나왔는지 바로 보이니까요." + RUNN)

# =====================================================================================================================
# part 5: 실제 상황
# =====================================================================================================================
o = d.page("confirm", "5. 실제 상황", "접수로 나온 글도 매니저가 보고 보내요")
WX, WY, WW, WH = 96, 204, 1130, 644
o.append(div(WX, WY, WW, WH, "background:#FFFFFF;border-radius:20px;border:3px solid #C9CED8;overflow:hidden",
             f'<div style="height:72px;background:{OK};display:flex;align-items:center;justify-content:space-between;padding:0 36px">' + p("font-size:30px;font-weight:700;color:#FFFFFF;white-space:nowrap", "판정: 접수") + p("font-size:24px;color:#FFFFFF;white-space:nowrap", "아직 보내지 않은 초안") + "</div>"
             + f'<div style="padding:28px 36px 0 36px;display:flex;flex-direction:column">' + p(f"font-size:24px;font-weight:700;color:{MSG};line-height:1.45", "손님 글") + p(f"font-size:40px;font-weight:700;color:{INK};line-height:1.45;white-space:nowrap", e(S1[2]["miss"][0][2])) + "</div>"
             + f'<div style="margin:24px 36px 0 36px;border-top:2px solid {LINE};padding-top:20px;display:flex;flex-direction:column">' + p(f"font-size:24px;font-weight:700;color:{MODEL_};line-height:1.45", "모델이 채운 칸")
             + "".join(f'<div style="height:58px;display:flex;flex-direction:row;align-items:center">' + p(f"flex:none;width:260px;font-size:30px;color:{SUB}", a_) + p(f"font-size:34px;font-weight:700;color:{INK};white-space:nowrap", b_) + "</div>"
                       for a_, b_ in (("메뉴와 개수", "아메리카노 12"), ("날짜", "16일"), ("시각", "오전 10시"), ("받는 방법", "찾으러 감"))) + "</div>"
             + f'<div style="margin:22px 36px 0 36px;display:flex;flex-direction:row;gap:24px">'
             + p(f"padding:0 34px;height:70px;box-sizing:border-box;border-radius:12px;background:{HUMAN};font-size:30px;font-weight:700;line-height:70px;color:#FFFFFF;white-space:nowrap", "고쳐서 보내기")
             + p(f"padding:0 34px;height:70px;box-sizing:border-box;border-radius:12px;border:3px solid {GRAY};font-size:30px;font-weight:700;line-height:64px;color:{SUB};white-space:nowrap", "그대로 보내기") + "</div>", rise(1)))
wy = WY + 72 + 28 + 35 + 58 + 24 + 22 + 35 + 3 * 58
o.append(outline(2, WX + 20, wy + 2, 560, 58, BAD, 5, 12))
o.append(tag(WX + 600, wy + 31, "글에는 없는 말이에요", BAD, 2, size=30))
o.append(nbox(1390, 286, 434, 170, "매니저", HUMAN, "글과 칸을 견줘요", order=3, fs=44, mono=False))
o.append(arrow(1236, 371, 1378, 371, HUMAN, 3, 6, 20))
o.append(arrow(1607, 466, 1607, 640, HUMAN, 4, 6, 20))
o.append(label(1607, 548, "보내기는 사람이 눌러요", HUMAN, 4, size=28, mono=False))
o.append(nbox(1390, 652, 434, 150, "손님", MSG, order=4, fs=44, mono=False))
o.append(caption(890, "36개 중 맞음 34개, 잘못 접수 2건이었어요. 매니저가 보면 손님에게 가기 전에 멈출 수 있어요.", 5))
d.save("confirm", o, "접수라고 나온 글도 바로 답장하지 않아요. 프로그램은 초안까지만 만들고, 매니저가 보고 보내요. 화면의 글은 연습 글에서 잘못 접수된 그 글이에요. 손님은 받는 방법을 적지 않았는데 모델이 찾으러 감이라고 채웠어요. 글과 칸을 나란히 보여 주면 매니저가 알아챌 수 있어요. 화면은 모양을 보여 주려고 그린 그림이고, 받는 방법 칸의 값은 실제 결과예요. 이 결정은 3강에서 실행 계약에 적고, 4강에서 아무것도 보내지 않는 시연으로 만들어 매니저에게 맡겨 봐요.", part=("p5", "실제 상황"))

two = src("decide.py", 6, 7)
new2 = two.replace("LIMIT = 30", "LIMIT = 40")
o = d.page("change", "5. 실제 상황", "기준이 바뀌면 프롬프트 대신 숫자 한 줄을 고쳐요")
b1, h1 = bubble(96, 200, 1728, "재료를 넉넉히 두기로 했어요. 매니저가 혼자 정하는 기준을 30에서 40으로 올려요.", who="사장님", color=HUMAN, order=0, fs=40, lines=1)
o.append(b1)
y0 = 200 + h1 + 44
ca = Code(96, y0, 820, two, title="decide.py 지금", lang="py", fs=30, sid="change", lh=1.8)
cb = Code(1004, y0, 820, new2, title="decide.py 고친 뒤", lang="py", fs=30, sid="change", lh=1.8)
o += [ca.html(), cb.html(), arrow(926, y0 + ca.h / 2 + 24, 994, y0 + ca.h / 2 + 24, INK, 1, 6, 20)]
o.append(ca.mark(1, 0, "30", BAD, alpha=0.7))
o.append(cb.mark(1, 0, "40", OK, alpha=0.7))
y1 = y0 + ca.h + 48
o.append(T(96, y1 - 6, "손님 글은 그대로: 라떼 35잔, 다른 칸은 모두 적혀 있어요", 32, MSG, 2))
for x, v, c_ in ((96, "사람", HUMAN), (1004, "접수", OK)):
    o.append(p(f"position:absolute;left:{x}px;top:{y1 + 62}px;width:820px;height:116px;border-radius:16px;background:{c_};font-size:52px;font-weight:900;line-height:116px;text-align:center;color:#FFFFFF", v, fade(3)))
o.append(arrow(926, y1 + 120, 994, y1 + 120, INK, 3, 6, 20))
o.append(caption(y1 + 206, "케이크 날짜는 CAKE_DAYS 한 줄이에요. 고친 뒤에는 compare.py를 다시 돌려요.", 4))
o.append(why("프롬프트의 문장을 고치면, 모델이 새 기준을 지키는지부터 다시 재야 해요", 5))
d.save("change", o, "기준이 바뀌면 숫자 한 줄만 고쳐요. 사장님이 기준을 30에서 40으로 올린다고 해 봐요. 이 말은 지은 예예요. decide.py 맨 위의 LIMIT을 40으로 바꾸면 라떼 35잔 주문이 사람에서 접수로 바뀌어요. 모델이 하는 일은 칸 뽑기 그대로라 프롬프트는 건드리지 않아요. 기준을 프롬프트에 적어 뒀다면 문장을 고치고, 모델이 새 기준을 지키는지 처음부터 다시 재야 해요. 그 방법은 30을 적어 줬을 때도 60잔을 접수했어요. 케이크를 며칠 전까지 받는지는 CAKE_DAYS 한 줄이에요. 고친 뒤에는 compare.py를 다시 돌려 다른 글의 판정이 바뀌지 않았는지 봐요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["한 건에 10초가 넘게 걸려요", "그래픽 칩 없이 돌고 있어요", "compare.py의 else PRACTICE를 else PRACTICE[::4]로 바꿔요"],
           ["검사 실패", "답이 상한에서 잘려 JSON이 끝나지 않았어요", "틀린 것으로 세요. 실제로는 사람에게 넘겨요"],
           ["거의 모든 글이 사람이에요", "judge.py에서 예시와 reason을 뺐어요", "되돌려요. 둘 다 빼면 맞음 8개, 잘못 접수 0건"],
           ["거의 모든 칸이 없음이에요", "extract.py의 예시를 지웠어요", "채운 예시와 빈 예시를 함께 둬요"],
           ["No module named 'extract'", "파일이 한 폴더에 없어요", "src의 파일을 모두 ~/cafe-orders에 복사해요"],
           ["점수가 한두 개 달라요", "Ollama 버전과 컴퓨터가 달라요", "잘못 접수가 어디서 나왔는지를 견줘요"]],
          "오늘 만날 수 있는 문제를 한 표에 모았어요. 가장 흔한 것은 시간이에요. 이 강의의 컴퓨터는 그래픽 칩이 없어서 24개를 세 방법으로 재는 데 5분쯤 걸렸어요. PRACTICE[::4]는 네 개마다 하나씩 골라서 판정마다 두 개씩 들어가요. 거의 모든 답이 한쪽으로 쏠리면 프롬프트의 예시부터 봐요. 예시와 reason을 둘 다 뺀 시험에서는 모두 사람이라고 답해서 24개 중 8개만 맞고 잘못 접수는 0건이었어요. 점수가 교안과 한두 개 다른 것은 괜찮아요. 어떤 글이 잘못 접수됐는지를 견줘요.",
          cols=(("메시지·증상", 540), ("원인", 594), ("해결", 594)), fs=27, rowh=114)
d.cheatsheet("단계마다 고르고, 잘못 접수로 견줘요",
             ("위에서부터 고르기", SLATE, [("없애기", "하지 않아도 결과가 같거나 나아요"), ("안내문", "받을 때부터 빠지지 않게 해요"), ("규칙", "조건을 말로 정확히 적을 수 있어요"),
                                    ("모델 한 번", "제각각인 글을 읽어야 해요"), ("에이전트", "무엇을 몇 번 찾아볼지 몰라요"), ("사람", "되돌리기 어렵거나 책임이 필요해요"),
                                    ("잘못 접수", "접수하면 안 되는 글을 접수한 개수")]),
             ("코드", CODE_, [("uv run compare.py", "연습 글 24개로 세 방법 재기"), ("uv run compare.py new", "처음 보는 글 12개로 재기"), ("by_rule(text)", "낱말과 숫자만 보고 나누기"),
                            ("by_model(text)", "모델이 판정까지 하기"), ("read_order(text)", "모델이 칸만 뽑기"), ("decide(order, TODAY)", "판정과 까닭 받기"),
                            ("LIMIT, CAKE_DAYS", "기준이 바뀌면 고칠 숫자")]),
             "왼쪽은 단계마다 고르는 순서, 오른쪽은 오늘 쓴 코드예요. 위에서부터 보고 되는 곳에서 멈춰요. 방법을 견줄 때는 맞은 개수 옆에 잘못 접수를 같이 적어요. 숙제로 messages.py의 NEW 아래에 직접 지은 글 다섯 개와 정답을 더해 봐요. 정답을 못 정하겠는 글은 지우지 말고 따로 적어 둬요. 다음 강의에서 매니저에게 물을 질문이 돼요. 3강에서는 사장님의 실수 없이라는 말을 확인할 수 있는 통과 조건으로 바꿔요.", kw=(230, 330))

PARTS = [("Lightbulb", MSG, "들어가기", "whole", "big"), ("Settings", SLATE, "단계마다 고르기", "remove", "no_agent"), ("Code", CODE_, "주문 글 나누기", "answers", "compare_out"),
         ("Search", MODEL_, "처음 보는 글", "new_out", "choose"), ("Star", HUMAN, "실제 상황", "confirm", "change")]
WANT = ["cover", "toc", "whole", "six_ways", "big", "remove", "notice", "pick_table", "no_agent", "answers", "rule_code", "rule_out", "judge_code", "extract_code",
        "decide_code", "compare_out", "new_out", "missed", "cost", "choose", "confirm", "change", "trouble", "cheatsheet"]
d.finish(WANT, PARTS, "오늘은 다섯 파트예요. 1파트는 전부 맡긴 챗봇이 한 단계를 틀렸을 때 생기는 일과, 고를 수 있는 여섯 가지를 봐요. 2파트는 업무 카드의 다섯 단계에 하나씩 골라요. 3파트는 읽고 나누기를 세 가지로 만들어 주문 글 24개로 재요. 4파트는 처음 보는 글로 다시 재고, 틀린 방식의 손해를 견줘 하나를 골라요. 5파트는 고른 뒤에 사람이 볼 곳과 기준이 바뀔 때 고칠 곳이에요.",
         wrap_label="막힐 때 보는 표와 한 장 요약이에요.")
