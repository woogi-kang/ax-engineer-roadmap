"""Generates every slide of "작은 시연으로 확인받고 넘기기" (AI 에이전트 실무 4강) and slides/deck.json.

Story: the code of lesson 3 passes all its tests, but the order staff has never seen it. Part 1 draws the edge of the
smallest demo (read, sort, draft; nothing is sent). Part 2 builds it: the reply text is code, demo.py asks "1 as is,
2 edited, 3 own words". One draft forgets to ask how the order is received (the model filled it in), and the list for
the maker shows a hole no test asked about (no address for the courier). Part 3 hands
the demo to another person without explaining and reads demo_log.csv. Part 4 changes the rule ("no courier from March
16"): two questions first, five places to change, the new tests fail alone, three lines of code, a new draft. Part 5
hands it over: an estimate against the old records, the plan that builds nothing, a one-page proposal, three minutes.

Real output: tools/gen_outputs.py (213-01..06), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on 2027-01-02, and
the last lines of lesson 3's run (../212-pass-conditions/tools/out). The numbers typed into the demo are practice input
sent through a pipe, not the order staff's choices, and the notes say so. demo_log.csv is not saved in tools/out: its rows are
rebuilt from 213-01 with the format of src/demo.py (seconds are 0 because the input came through a pipe). The bars of
"effect" are counted from data/orders.csv. Made up for the drawing, and said so in the notes: the tester's question on
"silent". No result of a real person is shown anywhere.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code, the date line, the sheet or the three-minute strip
2. labels sit on the thing they explain (leader tags, pen marks, arrows that land on the word), not in cards
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all four lessons of AI 에이전트 실무: customer text orange (OR), what the model did teal (TEAL), what
   code decides blue (BL), what a person does purple (PUR), pass green (GR), fail red (RED), conditions magenta (MAG);
   the three verdicts are 접수 green, 되묻기 orange, 사람 purple
5. a comparison changes one thing (the same message before and after the rule, the same four weeks asked at once)
Usage: python3 tools/gen.py slides
"""

import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "작은 시연으로 확인받고 넘기기", subject="AI 에이전트 실무", n=4, created="2026-12-28T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
ASK, AI, CODE, HUM, OK, BAD, RULE = OR, TEAL, BL, PUR, GR, RED, MAG
VERDICT = {"접수": OK, "되묻기": ASK, "사람": HUM}
LESSON = os.path.join(HERE, "..")


def read(*path):
    with open(os.path.join(LESSON, *path), encoding="utf-8") as f:
        return f.read()


def src(name, a, b, folder="src"):
    """Lines a..b (1-based, inclusive) of folder/name, exactly as in the file."""
    return "\n".join(read(folder, name).split("\n")[a - 1:b])


def blocks(case):
    """The eight messages of a demo run: {number: [lines]}."""
    out, k = {}, None
    for line in O(case).split("\n"):
        m = re.match(r"\[(\d)/8\]", line)
        if m:
            k = int(m[1])
            out[k] = []
        if line.startswith("초안 "):
            break
        if k:
            out[k].append(line)
    return out


def demo_rows(lines):
    """Terminal rows of the demo: the customer's text is orange."""
    return [("you" if re.match(r"\[\d/8\]", x) else "out", x) for x in lines]


def verdict_mark(t, order, i):
    """Colors the verdict word on a '판정:' row."""
    w = re.match(r"\s*판정: (\S+)", t.rows[i][1])[1]
    return t.mark(order, i, w, VERDICT[w], alpha=0.5)


def ctag(cx, y, text, color, order=None, size=28, w=1400):
    """A label without an arrow, centered on cx."""
    return p(f"position:absolute;left:{cx - w / 2:.0f}px;top:{y - size * 0.72:.0f}px;width:{w}px;text-align:center;font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap",
             text, fade(order) if order else "")


def line(x, y, text, color=INK, order=None, size=30, weight=700, mono=False, attrs=""):
    """One line of text whose top is y."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:{weight};line-height:1.45;color:{color};white-space:nowrap",
             text, (fade(order) if order else "") + attrs)


def rgba(color, a):
    c = color.lstrip("#")
    return f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"


def hl(text, color, order, alpha=0.24):
    return f'<span{MARK(order)} style="background:{rgba(color, alpha)};border-radius:6px">{e(text)}</span>'


def fbubble(x, y, w, who, body_html, color, order=None, fs=30):
    """A speech bubble with HTML in the body (for marked words), one line high."""
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:16px 32px 24px 32px;border-radius:20px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-size:24px;font-weight:700;color:{color};line-height:1.4", e(who))
            + p(f"margin-top:6px;font-size:{fs}px;font-weight:500;line-height:1.45;color:{INK};word-break:keep-all", body_html) + '</div>')


def cross(cx, cy, r, color, order):
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g stroke="{color}" stroke-width="7" stroke-linecap="round"><path d="M{cx - r},{cy - r} L{cx + r},{cy + r}"/><path d="M{cx + r},{cy - r} L{cx - r},{cy + r}"/></g></svg>')


def rect(x, y, w, h, bg, order=None, r=0, border="", attrs=""):
    return (f'<div{fade(order) if order else ""}{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;'
            f'border-radius:{r}px;background:{bg};{border}"></div>')


B1, B6 = blocks("213-01"), blocks("213-06")
INBOX = read("data", "inbox.txt").rstrip("\n").split("\n")

# =====================================================================================================================
# cover
# =====================================================================================================================
DK, SOFT = "#252C3A", "#BFC6D4"
art = [chip(1180, 220, "고객 글 8개", lt(ASK), rise(1), fs=42, bg=DK, mono=False),
       arrow(1250, 318, 1250, 386, SOFT, 1, 4, 16),
       chip(1180, 400, "답장 초안", lt(CODE), rise(1) + DELAY(120), fs=42, bg=DK, mono=False),
       arrow(1250, 498, 1250, 566, SOFT, 2, 4, 16),
       chip(1180, 580, "담당자가 읽어요", lt(HUM), rise(2), fs=42, bg=DK, mono=False),
       arrow(1250, 678, 1250, 756, "#8D95A5", 3, 4, 16, dash=True),
       p("position:absolute;left:1180px;top:776px;font-size:42px;font-weight:700;color:#8D95A5;white-space:nowrap", "보내기는 없어요", fade(3))]
d.cover(["작은 시연으로", "확인받고 넘기기"], ["아무 데도 보내지 않는 시연을 만들어", "담당자가 직접 써 보게 해요"], art,
        "3강까지 만든 코드는 테스트를 모두 통과했지만, 담당자에게는 아직 보여 준 적이 없어요. 오늘은 답장 초안만 보여 주는 작은 시연을 만들고, 써 볼 사람 옆에서 설명하지 않고 지켜봐요. 오른쪽 그림처럼 고객 글이 들어오면 초안이 나오고, 담당자가 읽는 데서 끝나요. 보내기 버튼은 만들지 않아요. 그사이 관리자가 조건을 하나 바꾸면 테스트부터 고쳐요. 마지막에는 제안서 한 장을 3분 동안 설명해요. 시연 화면은 Ollama 0.40.25와 Qwen3 4B 모델로 실제로 받은 결과예요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
P1, P2, P3, P4, P5 = "1. 들어가기", "2. 시연 만들기", "3. 써 보게 하기", "4. 조건이 바뀌면", "5. 넘기기"
with open(os.path.join(HERE, "..", "..", "212-pass-conditions", "tools", "out", "212-02.txt"), encoding="utf-8") as f:
    PASS8 = f.read().rstrip("\n").split("\n")
dots8 = next(x for x in PASS8 if x.startswith("test_decide.py"))
dots8 = re.sub(r" {2,}", "    ", dots8)
last8 = next(x for x in PASS8 if "8 passed" in x).strip("= ")
o = d.page("unseen", P1, "테스트는 통과했는데 담당자는 본 적이 없어요")
t = Term(96, 200, 1728, [("cmd", "uv run pytest"), ("out", dots8), ("ok", last8)], fs=46, title="터미널 · 3강의 마지막 화면", sid="unseen")
o.append(t.html())
o.append(t.box(1, 2, "8 passed", OK, pad=8, width=4))
for k, (h_, s_, v_, col) in enumerate((("테스트가 답한 것", "담당자가 정한 조건 다섯 개를 지키나요?", "여덟 번 확인", OK),
                                       ("아직 모르는 것", "담당자가 이 답장을 그대로 쓸 수 있나요?", "본 적 없어요", HUM))):
    y = 540 + k * 150
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:150px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:400px;flex:none;font-size:36px;font-weight:900;color:{col}", h_) + p(f"flex:1;font-size:44px;font-weight:700;color:{INK};white-space:nowrap", s_)
             + p(f"width:300px;flex:none;text-align:right;font-size:44px;font-weight:900;color:{col};white-space:nowrap", v_) + '</div>')
o.append(caption(876, "둘째 줄은 테스트로 확인할 수 없어서, 써 볼 사람에게 보여 줘야 해요.", 4))
d.save("unseen", o, "3강 끝에서 테스트 여덟 개가 모두 통과했어요. 담당자가 정한 조건 다섯 개를 코드가 지킨다는 뜻이에요. 그런데 담당자가 궁금한 것은 따로 있어요. 바쁜 오후에 이 답장을 그대로 보내도 될까요? 우리는 담당자에게 규칙은 물었지만 화면을 보여 준 적은 한 번도 없어요. 테스트를 더 써도 이 질문에는 답할 수 없으니, 오늘은 가장 작은 시연을 만들어 담당자에게 직접 들어 봐요. 터미널은 3강에서 받은 출력에서 두 줄만 남기고 빈칸을 좁힌 거예요.", part=("p1", "들어가기"))

o = d.page("smallest", P1, "확인할 것 하나만 남을 때까지 시연을 줄여요")
o.append(ctag(960, 240, "알고 싶은 것 하나: 담당자가 이 초안을 그대로 쓸 수 있나요?", HUM, 1, size=36))
o.append(outline(1, 452, 340, 1016, 380, INK, 5, 24))
o.append(p(f"position:absolute;left:492px;top:318px;padding:0 16px;background:{GROUND};font-size:30px;font-weight:900;color:{INK};white-space:nowrap", "작은 시연", fade(1)))
for k, (h_, c, s_) in enumerate((("읽기", AI, "모델이 항목을 뽑아요"), ("나누기", CODE, "decide()"), ("답장 초안", CODE, "draft()"))):
    x = 490 + k * 324
    o.append(nbox(x, 410, 292, 240, h_, c, s_, order=1, fs=46, mono=False, attrs=DELAY(k * 100)))
    if k < 2:
        o.append(arrow(x + 296, 530, x + 320, 530, INK, 1, 5, 12))
for x, h_, s_, ax1, ax2 in ((96, "채널 연결", "대신 글 여덟 개를 파일로", 366, 446), (1554, "보내기", "대신 담당자가 복사해서", 1476, 1548)):
    o.append(f'<div{fade(2)} style="position:absolute;left:{x}px;top:410px;width:270px;height:240px;box-sizing:border-box;border:4px dashed {GRAY};border-radius:16px;display:flex;align-items:center;justify-content:center">'
             + p(f"font-size:42px;font-weight:700;color:{GRAY};white-space:nowrap", h_) + '</div>')
    o.append(cross((ax1 + ax2) // 2, 530, 20, BAD, 2))
    o.append(p(f"position:absolute;left:{x - 24}px;top:666px;width:318px;text-align:center;font-size:26px;font-weight:700;line-height:1.45;color:{SUB};white-space:nowrap", s_, fade(2)))
o.append(ctag(960, 776, "로그인, 예쁜 화면도 뺐어요", GRAY, 3, size=36))
o.append(p(f"position:absolute;left:96px;top:856px;width:1728px;text-align:center;font-size:46px;font-weight:700;line-height:1.5;color:{INK}",
           f'보낸 답장은 <span style="color:{BAD}">되돌릴 수 없고</span>, 초안은 틀려도 <span style="color:{OK}">지우면 끝나요</span>.', rise(4)))
d.save("smallest", o, "시연은 확인하고 싶은 것 하나만 남을 때까지 줄여요. 지금 궁금한 것은 담당자가 이 초안을 그대로 쓸 수 있는지예요. 그래서 읽기, 나누기, 초안 세 단계만 남겼어요. 채널에는 연결하지 않고 고객 글 여덟 개를 파일에 넣어 뒀어요. 로그인과 예쁜 화면도 이 질문에 답하는 데는 필요 없어요. 보내기를 뺀 이유는 달라요. 보낸 답장은 되돌릴 수 없지만, 초안은 틀려도 담당자가 지우면 끝나요. 3강 실행 계약의 하지 않을 일에도 답장을 보내지 않는다고 적었어요.")

o = d.page("big", P1, "만들고, 맡기고, 바뀐 조건에 맞추고, 한 장으로 넘겨요")
STEP = [("시연 만들기", "초안만 보여 줘요", CODE, "demo.py", "2파트"), ("써 보게 하기", "말하지 않고 적어요", HUM, "observe.md", "3파트"),
        ("조건이 바뀌면", "정답부터 고쳐요", RULE, "test_decide.py", "4파트"), ("넘기기", "3분 동안 설명해요", HUM, "proposal.md", "5파트")]
for k, (h_, s_, c, f_, pt) in enumerate(STEP):
    x = 96 + k * 448
    order = (1, 2, 4, 5)[k]
    o.append(nbox(x, 440, 384, 170, h_, c, s_, order=order, fs=42, mono=False))
    o.append(p(f"position:absolute;left:{x}px;top:626px;width:384px;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{c}", f_, fade(order)))
    o.append(p(f"position:absolute;left:{x}px;top:390px;width:384px;font-size:26px;font-weight:700;color:{GRAY}", pt, fade(order)))
    if k:
        o.append(arrow(x - 56, 525, x - 8, 525, INK, order, 5, 16))
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{HUM}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
         '<path stroke-dasharray="12 10" d="M736,684 C736,800 288,800 288,690"/><path d="M280,708 L288,688 L298,707"/></g></svg>')
o.append(label(512, 772, "많이 멈춘 곳부터 세 개만", HUM, 3, size=28, mono=False))
o.append(fbubble(916, 196, 536, "관리자", "3월 16일부터 퀵은 안 보내요", HUM, 4, 34))
o.append(arrow(1184, 344, 1184, 428, HUM, 4, 5, 16))
o.append(caption(880, "써 보게 하면 고칠 곳이 나오고, 그사이에 조건도 바뀌어요.", 5, size=36))
d.save("big", o, "오늘 할 일은 네 가지예요. 먼저 초안만 보여 주는 demo.py를 만들어요. 그다음 다른 사람에게 맡기고, 옆에서 말하지 않은 채 observe.md에 적어요. 많이 멈춘 곳부터 세 개만 골라 시연을 고쳐요. 그사이 시연을 본 관리자가 퀵을 그만 보낸다고 말해요. 이때는 정답표와 테스트부터 고치고 그다음에 코드를 고쳐요. 마지막에는 제안서 한 장을 쓰고 개발자가 아닌 사람에게 3분 동안 설명해요. 화면 아래에 단계마다 쓰는 파일을 적어 뒀어요.")

# =====================================================================================================================
# part 2: 시연 만들기
# =====================================================================================================================
o = d.page("reply_code", P2, "답장 문구는 코드로 정하고, 모델은 읽는 데만 써요")
c = Code(96, 200, 1728, src("replies.py", 14, 20, "start"), title="replies.py", lang="py", fs=28, lh=1.6, sid="reply_code")
o.append(c.html())
i1, i2, i3 = c.find('"접수"'), c.find('"되묻기"'), c.find("return NOTICE")
o.append(c.band(1, i1, i1 + 1, OK))
o.append(c.band(2, i2, i2 + 1, ASK))
o.append(c.band(3, i3, i3, HUM))
y0 = 200 + c.h + 46
o.append(line(96, y0, "1번 글로 만든 초안", GRAY, 4, 30))
D1 = B1[1][2].split("초안: ", 1)[1]
FILL = ["14일 오후 3시", "형광펜 18개", "방문 수령"]
body = e(D1)
for w in FILL:
    assert w in body
    body = body.replace(w, f'<span style="color:{AI};border-bottom:5px solid {AI}">{w}</span>')
o.append(line(96, y0 + 52, body, CODE, 4, 48))
o.append(line(96, y0 + 150, f'<span style="color:{AI}">밑줄은 모델이 글에서 뽑은 값</span>이고, <span style="color:{CODE}">나머지는 코드에 적힌 문장</span>이에요.', INK, 4, 34))
o.append(why("코드로 문장을 정해 두면 늘 같은 말이 나오고, 없는 약속이 들어가지 않아요", 5))
d.save("reply_code", o, "답장도 모델에게 쓰게 하면 될 것 같지만, 이 답장에 들어갈 말은 이미 정해져 있어요. 접수면 확인할 주문 내용, 되묻기면 빠진 것의 이름, 사람이면 할 일이에요. 그래서 draft 함수가 문장을 채워요. 담당자가 직접 답할 글에는 답장을 쓰지 않고 NOTICE에서 할 일을 가져와요. 아래 초안에서 밑줄 친 말만 모델이 고객 글에서 뽑았고, 나머지는 코드에 적힌 문장이에요. 고객에게 '방문 수령 맞으실까요'라고 묻는 말이 딱딱하다고 느꼈으면 지금 고치지 말고 적어 두세요. 써 보는 사람도 같은 곳에서 멈추는지 3파트에서 확인해요.", part=("p2", "시연 만들기"))

o = d.page("demo_code", P2, "초안을 보여 주고, 사람이 고른 번호만 기록해요")
c = Code(96, 200, 1728, src("demo.py", 26, 39).replace("\n        ", "\n").removeprefix("        "), title="demo.py", lang="py", fs=30, sid="demo_code", path="for 안쪽 (앞 빈칸 여덟 개는 뺐어요)")
o.append(c.html())
i = c.find("할 일")
o.append(c.mark(1, i, "'할 일' if kind == '사람' else '초안'", HUM))
o.append(c.tag(1, i, "사람이 답할 글이면 '할 일'", HUM))
i = c.find("while choice")
o.append(c.band(2, i, i + 1, ASK))
o.append(c.tag(2, i, "1, 2, 3이 아니면 다시 물어요", ASK))
i = c.find("log.append")
o.append(c.mark(3, i, "[number, kind, CHOICES[choice], round(seconds)]", CODE))
i = c.find('if kind == "접수"')
o.append(c.mark(4, i, 'kind == "접수" and choice == "1"', OK))
o.append(c.tag(4, i, "그대로 쓴 접수만 제작 목록으로", OK))
o.append(why("고른 번호를 남기지 않으면 초안이 쓸 만했는지 기억에 기대어 말하게 돼요", 5))
d.save("demo_code", o, "demo.py에서 글 하나를 처리하는 부분이에요. 글과 판정을 보여 주고, 사람이 답할 글이면 초안 자리에 할 일을 적어요. 그 밖의 글은 그대로 쓸지, 고쳐 쓸지, 직접 쓸지 번호로 물어요. while이 있어서 다른 글자를 입력하면 다시 물어요. 고른 번호와 걸린 시간은 log에 모았다가 끝날 때 demo_log.csv로 저장해요. 판정이 접수이고 그대로 쓴 글만 제작 담당에게 줄 목록에 들어가요. 답장을 보내는 코드는 어디에도 없어요. 화면에 넣으려고 앞쪽 들여쓰기 여덟 칸을 빼고 보여 줘요.")

o = d.page("demo_out1", P2, "초안 세 개 가운데 2번은 빠진 것을 하나만 물어요")
rows = [("cmd", "uv run demo.py"), ("dim", O("213-01").split("\n")[0])]
at = {}
for n in (1, 2, 3):
    at[n] = len(rows)
    rows += demo_rows(B1[n])
t = Term(96, 200, 1728, rows, fs=29, title="터미널", sid="demo_out1")
o.append(t.html())
for n in (1, 2, 3):
    o.append(verdict_mark(t, 1, at[n] + 1))
assert "되묻기 시각" in B1[2][1] and "받는 방법" not in B1[2][1]
o.append(t.mark(2, at[2] + 1, "시각", ASK))
o.append(t.mark(2, at[2] + 2, "시각도 알려 주세요.", ASK))
o.append(t.tag(2, at[2] + 2, "받는 방법도 빠졌는데 묻지 않아요", BAD, size=28))
o.append(t.box(3, 1, "아무 데도 보내지 않아요.", RULE, pad=6))
o.append(caption(200 + t.h + 26, "모델이 글에 없는 받는 방법을 채워서, 코드는 시각만 빠졌다고 판단했어요.", 4))
d.save("demo_out1", o, "시연을 켜면 맨 위에 아무 데도 보내지 않는다는 안내부터 나와요. 처음 보는 사람이 실수로 답장을 보낼까 봐 걱정하지 않게 하려는 거예요. 1번과 3번은 접수, 2번은 되묻기로 나왔어요. 2번 글을 다시 읽어 보면 시각도, 받는 방법도 없어요. 그런데 초안은 시각만 물어요. 모델이 글에 없는 받는 방법을 채웠기 때문에, 코드는 빠진 것이 시각뿐이라고 판단했어요. 2강의 형광펜 12개 글에서 본 것과 같은 잘못이에요. 이대로 보내면 고객에게 두 번 묻게 돼요. 조건 5의 테스트는 빠진 항목에 없음이라고 직접 적은 주문만 확인하니, 모델이 잘못 채운 경우는 찾지 못했어요. 고른 번호는 실습용으로 미리 넣은 값이에요. 실제로 쓸 때는 2번을 고쳐서 보내야 해요.")

o = d.page("demo_out2", P2, "사람이 답할 글에는 답장을 지어내지 않아요")
rows, at = [], {}
for n in (4, 5, 6, 7):
    at[n] = len(rows)
    rows += demo_rows(B1[n])
t = Term(96, 194, 1728, rows, fs=28, title="터미널 · 이어서", sid="demo_out2")
o.append(t.html())
REASON = {4: "30개가 넘으면 관리자가 정해요", 5: "거절은 사람이 말해요", 6: "틀리면 고객이 위험해요", 7: "앞 주문을 찾아야 해요"}
RX = max(1290, max(t.end(at[n] + 2) for n in REASON) + 36)
for n in (4, 5, 6, 7):
    o.append(verdict_mark(t, 1, at[n] + 1))
    o.append(tag(RX, t.y(at[n] + 2), REASON[n], lt(HUM), 2 if n != 6 else 3, 30))
o.append(t.mark(3, at[6] + 2, "들어간 소재를 확인하기 전에 답하지 않아요.", HUM))
d.save("demo_out2", o, "이어지는 네 글은 모두 사람에게 넘겼고, 초안 자리에 할 일이 나와요. 엽서 40개는 30개가 넘어서 관리자께 여쭤봐요. 내일 찾겠다는 스탬프는 이틀 전이 지나서 담당자가 직접 거절해요. 천연고무 글은 들어간 소재를 확인하기 전에 답하면 고객이 위험해서 전화하라고 적었어요. 7번은 앞 주문을 찾아야 답할 수 있어요. 답하지 않을 글을 골라내는 것도 이 시연이 하는 일이에요. 화면에 없는 8번은 되묻기예요.")

o = d.page("bakery", P2, "제작 담당에게 줄 목록에 퀵 받을 곳이 없어요")
g = INBOX[2]
cut = g.index("새봄초등학교로")
o.append(fbubble(96, 200, 1728, "3번 고객 글", e(g[:cut]) + hl("새봄초등학교로", ASK, 2, 0.32) + e(g[cut + 7:]), ASK, 1, 46))
BK = O("213-02").split("\n")
t = Term(96, 440, 1728, [("cmd", "cat maker.txt")] + [("out", x) for x in BK], fs=52, title="터미널", sid="bakery")
o.append(t.html())
sx, sy, sh = t.end(2) + 40, t.ly(2) + 4, 70
o.append(outline(3, sx, sy, 330, sh, lt(BAD), 4, 10, dash=True))
o.append(p(f"position:absolute;left:{sx:.0f}px;top:{sy:.0f}px;width:330px;height:{sh}px;line-height:{sh}px;text-align:center;font-size:36px;font-weight:700;color:{lt(BAD)};white-space:nowrap", "퀵 받을 곳?", fade(3)))
wx = 96 + 35 + sw(g[:cut], 46) + sw("새봄초등학교로", 46) / 2
o.append(arrow(wx, 362, sx + 165, sy - 10, "#D9605A", 3, 6, 22))
o.append(p(f"position:absolute;left:96px;top:{440 + t.h + 34}px;width:1728px;font-size:42px;font-weight:700;line-height:1.5;color:{INK}", "모델이 뽑는 항목에 받을 곳이 없어서, 고객이 적은 학교 이름이 빠졌어요.", rise(4)))
o.append(p(f"position:absolute;left:96px;top:{440 + t.h + 104}px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{SUB}", "테스트 여덟 개는 모두 통과했어요. 받을 곳을 확인하는 테스트가 없었어요.", fade(4)))
d.save("bakery", o, "maker.txt는 수첩 사진 대신 제작 담당 민호 님에게 줄 목록이에요. 둘째 줄을 위의 고객 글과 비교해 보세요. 고객은 새봄초등학교로 보내 달라고 적었는데, 목록에는 퀵이라는 말만 있고 어디로 보낼지가 없어요. 모델에게 뽑게 한 항목이 상품과 개수, 날짜, 시각, 받는 방법뿐이라서 학교 이름을 담을 곳이 없었어요. 테스트 여덟 개는 모두 통과했어요. 테스트는 우리가 떠올려서 적은 것만 확인하기 때문이에요. 지금은 고치지 말고 observe.md에 적어 둬요.")

# =====================================================================================================================
# part 3: 써 보게 하기
# =====================================================================================================================
o = d.page("silent", P3, "물어봐도 설명하지 않고 되물어요")
o.append(fbubble(96, 206, 1040, "써 보는 사람", "이거 1번 누르면 고객한테 바로 가요?", HUM, 1, 46))
o.append(fbubble(784, 386, 1040, "나", "혼자라면 어떻게 하시겠어요?", INK, 2, 60))
SAY = [("켜 줄 때 한 번", "\"고객 글 여덟 개를 보고 답장할 준비를 해 주세요. 저는 옆에서 적기만 할게요.\"", INK),
       ("물어볼 때마다", "되묻고, 물은 말을 그대로 적어요", HUM),
       ("끝내지 못할 때만", "돕고, 도왔다고 적어요", RULE)]
o.append(f'<div{STAGGER(3, 90)} style="position:absolute;left:96px;top:610px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:340px;flex:none;font-size:34px;font-weight:900;color:{c_}", a_) + p(f"flex:1;font-size:34px;font-weight:500;color:{INK};white-space:nowrap", e(b_)) + '</div>' for a_, b_, c_ in SAY) + '</div>')
o.append(why("설명을 들으면 화면만 보고도 쓸 수 있는지 확인할 수 없어요", 4))
d.save("silent", o, "이제 짝이나 가족에게 시연을 맡겨요. 쇼핑몰의 단체 주문 담당자라고 생각해 달라고 하고, 화면 아래 첫 줄만 말해요. 물어보면 설명하고 싶어지는데, 그 질문이 고칠 곳을 알려 줘요. 담당자가 내일 혼자 쓸 때는 옆에서 설명해 줄 사람이 없으니까요. 그래서 혼자라면 어떻게 하시겠어요라고 되물어요. 정말 막혀서 끝내지 못할 때만 돕고, 도왔다고 적어요. 영국 정부의 서비스 설계 지침도 조용히 보고 듣다가, 참가자가 완전히 막혔을 때 끼어들라고 안내해요. 말풍선의 질문은 설명하려고 지은 예예요. 혼자 공부한다면 하루 뒤에 직접 담당자가 되어 써 봐요.", part=("p3", "써 보게 하기"))

OBS = read("src", "observe.md").split("\n")
HEAD = [x.strip() for x in next(x for x in OBS if x.startswith("| 글 번호")).strip("|").split("|")]
QS = [x[2:] for x in OBS if x.startswith("- ") and x.endswith("?")]
assert len(HEAD) == 4 and len(QS) == 3
o = d.page("observe", P3, "observe.md에는 짐작 대신 본 것과 들은 말을 적어요")
CW = [240, 560, 560, 368]
cells = "".join(f'<div style="width:{w}px;flex:none;height:100%;box-sizing:border-box;padding:0 24px;display:flex;align-items:center;{"" if k == 3 else f"border-right:2px solid {LINE};"}">'
                + p(f"font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(h_)) + '</div>' for k, (h_, w) in enumerate(zip(HEAD, CW)))
empty = "".join(f'<div style="width:{w}px;flex:none;height:100%;box-sizing:border-box;{"" if k == 3 else f"border-right:2px solid {LINE};"}"></div>' for k, w in enumerate(CW))
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:256px;width:1728px;height:276px;box-sizing:border-box;background:#FFFFFF;border:3px solid {INK};border-radius:14px;overflow:hidden;display:flex;flex-direction:column">'
         f'<div style="height:86px;flex:none;display:flex;flex-direction:row;background:#EFEDE6">{cells}</div>'
         f'<div style="height:92px;flex:none;display:flex;flex-direction:row;border-top:2px solid {LINE}">{empty}</div><div style="height:92px;flex:none;display:flex;flex-direction:row;border-top:2px solid {LINE}">{empty}</div></div>')
o.append(line(96, 188, "멈춘 곳", HUM, 1, 34, 900))
HINT = [("화면의 번호", "1~8"), ("손이 멈춘 일", "이유는 짐작하지 않아요"), ("들은 말 그대로", "내 말로 고치지 않아요"), ("도왔으면 표시", "막혔을 때만 도와요")]
x = 96
for k, ((a_, b_), w) in enumerate(zip(HINT, CW)):
    o.append(arrow(x + 60, 604, x + 60, 546, HUM, 2, 4, 16))
    o.append(line(x + 24, 608, a_, HUM, 2, 32, attrs=DELAY(k * 80)))
    o.append(line(x + 24, 654, b_, SUB, 2, 27, 500, attrs=DELAY(k * 80)))
    x += w
o.append(line(96, 736, "다 쓴 뒤에 묻는 세 가지", HUM, 3, 34, 900))
for k, q in enumerate(QS):
    o.append(line(96, 794 + k * 52, f'<span style="color:{HUM}">{k + 1}</span>&#160;&#160;{e(q)}', INK, 3, 34, 500, attrs=DELAY(k * 80)))
o.append(line(984, 736, "고칠 것", HUM, 3, 34, 900))
o.append(line(984, 794, "많이 멈춘 것부터 세 개만", INK, 3, 34, 500))
o.append(why("짐작을 섞어 적으면 나중에 무엇을 직접 봤는지 구분할 수 없어요", 4))
d.save("observe", o, "observe.md의 빈 표예요. 몇 번 글에서, 무엇을 하다 멈췄는지, 그때 한 말 그대로, 내가 도왔는지를 적어요. 헷갈려 보였다는 말은 내 짐작이니 적지 않고, 어느 글에서 손이 멈췄는지를 적어요. 시연이 끝나면 아래 세 가지를 물어요. 다 모으면 많이 멈춘 것부터 세 개만 골라 고쳐요. 보내기 버튼이 없어 당황한 일은 고치지 않을 수도 있어요. 실행 계약에 보내지 않는다고 적었기 때문이에요. 표를 지어낸 결과로 채우지 않고, 수업에서 나온 것을 함께 적어요. 써 본 사람은 이름 대신 하는 일로 적어요.")

# rows of demo_log.csv, in the format src/demo.py writes: number, kind, choice, seconds
assert '["number", "kind", "choice", "seconds"]' in read("src", "demo.py")
CH = dict(re.findall(r'"(\d)": "([^"]+)"', re.search(r"CHOICES = \{(.*)\}", read("src", "demo.py"))[1]))
LOG = []
for n in range(1, 9):
    kind = re.match(r"\s*판정: (\S+)", B1[n][1])[1]
    LOG.append((n, kind, CH["3"] if kind == "사람" else CH[B1[n][3][-1]], 0))
drafts = [r_ for r_ in LOG if r_[1] != "사람"]
used = [r_ for r_ in drafts if r_[2] == CH["1"]]
assert f"초안 {len(drafts)}개 가운데 그대로 쓴 것 {len(used)}개" in O("213-01")
o = d.page("read_log", P3, "초안이 나온 줄만 골라 그대로 쓴 비율을 계산해요")
c = Code(96, 200, 830, "number,kind,choice,seconds\n" + "\n".join(",".join(map(str, r_)) for r_ in LOG), title="demo_log.csv", lang="txt", fs=36, lh=1.5, sid="read_log")
o.append(c.html())
for k, (w, a_, col) in enumerate((("number", "글 번호", GRAY), ("kind", "코드가 정한 판정", CODE), ("choice", "사람이 고른 것", HUM), ("seconds", "고를 때까지 걸린 초", RULE))):
    y = 214 + k * 72
    o.append(c.mark(1, 0, w, col))
    o.append(line(1000, y, w, col, 1, 36, mono=True))
    o.append(line(1200, y, a_, INK, 1, 36, 500))
for i in (1, 2, 3, 8):
    o.append(c.band(2, i, i, OK if LOG[i - 1][2] == CH["1"] else ASK, 0.3))
o.append(line(1000, 530, "그대로 쓴 초안 ÷ 초안 전체", INK, 2, 36))
o.append(line(1000, 584, f'<span style="color:{OK}">{len(used)}</span> ÷ {len(drafts)}', INK, 2, 88, 900, mono=True))
o.append(line(1000, 724, "'사람' 네 줄은 초안이 없어서 빼고 세요.", SUB, 2, 30, 500))
o.append(caption(200 + c.h + 34, "실습용 번호를 미리 넣어서 시간이 모두 0이에요. 사람이 쓰면 고를 때까지 걸린 시간이 남아요.", 3, size=32))
o.append(line(96, 200 + c.h + 92, "2번은 빠진 것을 놓친 초안인데도 '그대로'예요. observe.md와 함께 읽어요.", HUM, 4, 32))
d.save("read_log", o, "demo_log.csv에는 글마다 번호, 판정, 고른 것, 걸린 시간이 한 줄씩 남아요. 여기서 볼 숫자는 그대로 쓴 초안을 초안 전체로 나눈 값이에요. 3강 실행 계약에 적어 둔 목표와 같아요. 사람 네 줄은 초안이 없었으니 빼고 세면 네 개 가운데 세 개예요. 번호는 미리 정해 넣은 실습용 값이라 담당자의 평가가 아니고, 걸린 시간도 모두 0이에요. 2번은 받는 방법을 묻지 않은 초안인데도 그대로라고 적혀 있어요. 기록만 보면 이런 것을 놓치니 observe.md와 함께 읽어요. 이 표는 시연의 출력에 나온 판정과 번호를 demo.py가 저장하는 형식으로 옮긴 거예요.")

# =====================================================================================================================
# part 4: 조건이 바뀌면
# =====================================================================================================================
o = d.page("new_rule", P4, "코드를 열기 전에 두 가지를 먼저 정해요")
o.append(fbubble(96, 196, 1728, "관리자", "아, " + hl("3월 16일부터", RULE, 1, 0.24) + " 퀵은 안 보내요. 찾으러 오시는 것만 받아요.", HUM, 1, 48))
TY, TW = 476, 192
for k, day in enumerate(range(12, 21)):
    x = 96 + k * TW
    after = day >= 16
    col = ASK if after else OK
    o.append(f'<div{fade(2)}{DELAY(k * 50)} style="position:absolute;left:{x}px;top:{TY}px;width:{TW}px;height:150px;box-sizing:border-box;background:{rgba(col, 0.16)};border:3px solid {GROUND};border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-size:40px;font-weight:900;color:{col}", f"{day}일") + p(f"font-size:26px;font-weight:700;color:{col}", "되묻기" if after else "접수") + '</div>')
bx = 96 + 4 * TW
o.append(rect(bx - 4, TY - 30, 8, 210, RULE, 2, 4))
o.append(ctag(bx, TY - 56, "3월 16일", RULE, 2, 34, w=300))
o.append(line(96, TY - 78, "퀵을 적은 글의 판정", GRAY, 2, 30))
o.append(arrow(bx - TW / 2, 724, bx - TW / 2, 642, INK, 3, 5, 18))
o.append(p(f"position:absolute;left:96px;top:736px;width:{bx - 96 - 40}px;text-align:right;font-size:40px;font-weight:700;line-height:1.5;color:{INK}", "15일 퀵은 되나요?", rise(3)))
o.append(p(f"position:absolute;left:96px;top:802px;width:{bx - 96 - 40}px;text-align:right;font-size:56px;font-weight:900;line-height:1.45;color:{OK}", "15일까지는 돼요", rise(3)))
o.append(arrow(bx + TW / 2, 724, bx + TW / 2, 642, INK, 4, 5, 18))
o.append(p(f"position:absolute;left:{bx + 40}px;top:736px;font-size:40px;font-weight:700;line-height:1.5;color:{INK};white-space:nowrap", "16일부터 퀵을 적은 고객에게는?", fade(4)))
o.append(line(bx + 40, 802, "찾으러 올 수 있는지 되물어요", ASK, 4, 56, 900))
o.append(why("묻지 않고 코드부터 열면 만드는 사람이 관리자 대신 정하게 돼요", 5))
d.save("new_rule", o, "시연을 보던 관리자가 3번 글의 초안을 읽고 한마디 해요. 3월 16일부터 퀵은 안 보낸다는 말이에요. 바로 코드를 열고 싶지만, 아직 정하지 않은 것이 두 가지 있어요. 첫째는 하루 전인 15일에 퀵을 보내는지예요. 3강에서 30개와 31개를 나눠 본 것처럼 경계의 양쪽을 물어요. 둘째는 16일부터 퀵을 적은 고객에게 뭐라고 답할지예요. 관리자께 여쭤봤더니 15일까지는 보내고, 그 뒤로는 찾으러 올 수 있는지 물어봐 달라고 했다고 가정해요. 이 조건 6은 관리자가 정했어요.", part=("p4", "조건이 바뀌면"))


def pairs(folder):
    return re.findall(r'^    \("(.*)", "(접수|되묻기|사람)"\),$', read(folder, "messages.py"), re.M)


CHANGED = sum(a_ != b_ for a_, b_ in zip(pairs("start"), pairs("src")))
assert CHANGED == 5
o = d.page("five", P4, "말 한마디에 다섯 곳을 고치고, 코드는 네 번째로 고쳐요")
FIVE = [("업무 카드", "work_card.md", "퀵은 3월 15일까지", RULE), ("정답표", "messages.py", "16일부터의 퀵 다섯 개를 접수에서 되묻기로", RULE),
        ("테스트", "test_decide.py", "15일은 접수, 16일은 되묻기", RULE), ("코드", "decide.py", "그만 보내는 날짜와 if 하나", CODE), ("답장 문구", "replies.py", "\"찾으러 오실 수 있을까요?\"", CODE)]
for k, (a_, f_, w, col) in enumerate(FIVE):
    y = 204 + k * 134
    order = 1 if k < 3 else 2
    o.append(f'<div{rise(order)}{DELAY((k if k < 3 else k - 3) * 90)} style="position:absolute;left:96px;top:{y}px;width:1400px;height:134px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:72px;height:72px;flex:none;margin-right:32px;border-radius:50%;background:{col};color:#FFFFFF;font-size:38px;font-weight:900;line-height:72px;text-align:center", str(k + 1))
             + f'<div style="width:380px;flex:none;display:flex;flex-direction:column">' + p(f"font-size:36px;font-weight:900;line-height:1.4;color:{INK}", a_) + p(f"font-family:{MONO};font-size:25px;line-height:1.4;color:{col}", f_) + '</div>'
             + p(f"flex:1;font-size:40px;font-weight:500;color:{INK};white-space:nowrap", e(w)) + '</div>')
for y1, y2, a_, b_, col, order in ((222, 588, "정답 먼저", "무엇이 맞는지 정해요", RULE, 1), (622, 858, "코드는 그다음", "정한 답에 맞춰요", CODE, 2)):
    o.append(f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M1506,{y1} h22 V{y2} h-22" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    o.append(line(1552, (y1 + y2) / 2 - 48, a_, col, order, 36, 900))
    o.append(line(1552, (y1 + y2) / 2 + 4, b_, SUB, order, 26, 500))
o.append(caption(896, "코드부터 고치면 무엇이 맞는지 정하지 않은 채로 고치게 돼요.", 3, size=34))
d.save("five", o, "관리자의 한마디에 고칠 곳은 다섯 군데예요. 업무 카드에 한 줄을 적고, 정답표 messages.py에서 16일부터의 퀵 다섯 개를 되묻기로 바꾸고, 테스트를 추가해요. 여기까지가 무엇이 맞는 답인지 정하는 일이에요. 그다음에 코드와 답장 문구를 고쳐요. 코드부터 고치면 무엇이 맞는지 정하지 않은 채로 고치게 되고, 다 고쳤는지도 확인할 수 없어요. 정답표를 그대로 두면 맞게 고친 코드가 틀렸다고 나와요. 실행 계약에도 같은 조건을 추가해 둬요.")

L4 = O("213-04").split("\n")
E1 = next(x for x in L4 if "assert '접수' == '되묻기'" in x)
E2 = next(x for x in L4 if x.startswith("E ") and "'찾으러' in" in x)
o = d.page("test_first", P4, "새로 적은 조건만 실패하고 앞의 조건은 그대로 통과해요")
c = Code(96, 196, 1728, src("test_decide.py", 46, 54), title="test_decide.py", lang="py", fs=26, lh=1.45, sid="test_first", path="맨 아래에 더한 테스트")
o.append(c.html())
o.append(c.mark(1, 0, '("15일", "접수")', OK))
o.append(c.mark(1, 0, '("16일", "되묻기")', ASK))
o.append(c.mark(2, c.find("assert \"찾으러\""), '"찾으러" in reply and "퀵" in reply', ASK))
rows = [("cmd", "uv run pytest -q"), ("out", L4[0]), ("err", E1), ("err", E2), ("out", L4[-1])]
fs_ = fit_fs(rows, 1728, 27)
t = Term(96, 196 + c.h + 22, 1728, rows, fs=fs_, lh=1.5, title="터미널 · 실패한 이유만 남기고 줄였어요", sid="test_first")
o.append(t.html())
o.append(t.box(3, 1, "FF", BAD, pad=6))
o.append(t.tag(3, 2, "16일 퀵을 접수했어요", BAD, size=28))
o.append(t.box(4, 4, "2 failed", BAD, pad=6))
o.append(t.box(4, 4, "9 passed", OK, pad=6))
o.append(why("먼저 실패하는지 봐야 이 테스트가 바뀐 조건을 확인하는지 알아요", 5))
d.save("test_first", o, "조건 6을 테스트로 적었어요. 경계 양쪽인 15일과 16일을 넣고, 답장 문구에 찾으러와 퀵이 들어 있는지도 확인해요. 별표는 decide가 반환한 판정과 이유를 kind와 why 자리에 하나씩 넣는 문법이에요. 아직 코드를 고치지 않아서 두 개가 실패해요. 첫 번째는 16일 퀵을 접수했다는 뜻이고, 두 번째는 답장이 여전히 퀵 맞으실까요라고 묻는다는 뜻이에요. 15일은 예전 조건에서도 접수라서, 새로 추가한 셋 가운데 둘만 실패해요. 앞의 여덟 개와 15일을 더한 아홉 개는 통과하니, 바뀌지 않은 조건은 그대로 지켜졌어요. 실제 출력은 더 길고, 여기서는 실패한 이유가 적힌 줄만 남겼어요.")

o = d.page("fix_code", P4, "빠진 것을 묻기 전에 퀵을 보내는 날인지 확인해요")
c0 = Code(96, 196, 1728, src("decide.py", 8, 9), title="decide.py 맨 위", lang="py", fs=28, sid="fix_code", hl={0: CODE, 1: CODE})
o.append(c0.html())
o.append(c0.tag(1, 0, "날짜를 상수로 둬요", RULE))
yb = 196 + c0.h + 24
cL = Code(96, yb, 700, src("decide.py", 55, 61, "start"), title="고치기 전", lang="py", fs=21, lh=1.6, sid="fix_code", path="decide()")
LHR = (cL.h + 24 + int(52 + 16 + 2 * 28 * 1.5 + 18) - 92) / (9 * 26) + 0.002  # ends level with the terminal on the left
cR = Code(820, yb, 1004, src("decide.py", 57, 65), title="고친 뒤", lang="py", fs=26, lh=LHR, sid="fix_code", path="decide()", hl={3: CODE, 4: CODE, 5: CODE})
o += [cL.html(), cR.html()]
o.append(cL.mark(2, 6, "day = to_date(order.day, today)", GRAY))
o.append(link(2, 96 + 36 + tw(cL.lines[6], 21) + 14, cL.y(6), 820 + 36 + 40, cR.y(3), CODE))
o.append(cR.mark(3, 4, "DELIVERY_ENDS", RULE))
o.append(cR.mark(3, 5, "NO_DELIVERY", RULE))
P5T = O("213-07").split("\n")[-1]
assert "1 failed, 10 passed" in P5T
t = Term(96, yb + cL.h + 24, 700, [("cmd", "uv run pytest -q"), ("err", P5T)], fs=28, title="터미널 · 답장 문구는 아직 고치지 않았어요", sid="fix_code", attrs=fade(4))
o.append(t.html())
o.append(why("시각부터 물으면 고객은 시각을 알려 준 뒤에야 퀵이 안 된다는 말을 들어요", 5))
d.save("fix_code", o, "이제 코드를 고쳐요. 맨 위에 퀵을 그만 보내는 날짜와 이유를 상수로 둬요. decide 안에서는 아래쪽에 있던 to_date 줄을 위로 옮기고, 퀵이면서 16일부터면 바로 되묻기를 반환해요. 빠진 것을 묻는 줄보다 위에 있어야 해요. 순서가 반대면 고객이 시각을 알려 준 뒤에야 퀵을 보내지 않는다는 말을 듣게 돼요. 날짜를 모르면 day가 None이라서, 비교하기 전에 day가 있는지도 확인해요. 여기까지 고치면 열한 개 가운데 하나가 아직 실패해요. 판정은 맞는데 답장 문구를 고치지 않았기 때문이에요. 다음 장에서 두 줄을 추가해요.")

o = d.page("demo_after", P4, "3번 글의 초안이 찾으러 올 수 있는지 묻게 바뀌어요")
t1 = Term(96, 196, 1728, demo_rows(B1[3][:3]), fs=34, title="고치기 전", sid="demo_after")
o.append(t1.html())
o.append(verdict_mark(t1, 1, 1))
o.append(t1.mark(1, 2, "퀵 맞으실까요?", BAD))
c = Code(96, 196 + t1.h + 22, 1728, src("replies.py", 19, 20), title="replies.py", lang="py", fs=30, sid="demo_after", path="draft()에 더한 두 줄", hl={0: CODE, 1: CODE}, attrs=rise(2))
o.append(c.html())
t2 = Term(96, 196 + t1.h + 22 + c.h + 22, 1728, demo_rows(B6[3][:3]), fs=34, title="고친 뒤", sid="demo_after", attrs=rise(3))
o.append(t2.html())
o.append(verdict_mark(t2, 3, 1))
o.append(t2.mark(4, 2, "수령 창구로 찾으러 오실 수 있을까요?", ASK))
o.append(caption(196 + t1.h + c.h + t2.h + 44 + 20, "이제 11 passed예요. 나머지 일곱 글의 판정과 초안은 그대로예요.", 4, size=32))
same = all(B1[n] == B6[n] for n in range(1, 9) if n != 3)
assert same
d.save("demo_after", o, "시연을 다시 켜면 세 번째 글의 초안이 달라져요. 전에는 퀵 맞으실까요라고 물었는데, 이제는 퀵을 보내지 않으니 찾으러 올 수 있는지 물어요. 가운데 두 줄이 replies.py에 추가한 문구예요. 이 두 줄까지 넣으면 테스트 열한 개가 모두 통과해요. 나머지 일곱 글은 판정도 초안도 바뀌지 않았으니, 2번이 받는 방법을 묻지 않는 것도 그대로예요. 2파트에서 찾은 퀵 받을 곳은 15일까지만 필요해요. 며칠 동안 쓸 항목을 추가할지, 그때까지 담당자가 손으로 적을지 이야기해 보세요.")

# =====================================================================================================================
# part 5: 넘기기
# =====================================================================================================================
with open(os.path.join(LESSON, "data", "orders.csv"), encoding="utf-8") as f:
    AGAIN = [int(r_["asked_again"]) for r_ in csv.DictReader(f)]
once, many = sum(v == 1 for v in AGAIN), sum(v >= 2 for v in AGAIN)
many_asks = sum(v for v in AGAIN if v >= 2)
assert (once + many_asks, once + many) == (68, 46)
o = d.page("effect", P5, "빠진 것을 한 번에 물었다면 68번 대신 46번이에요")
rows = [("cmd", "uv run effect.py")] + [("out", x) for x in O("213-03").split("\n")]
t = Term(96, 196, 1728, rows, fs=30, title="터미널", sid="effect")
o.append(t.html())
o.append(t.box(3, 1, "어림한 숫자예요. 고객에게 써 본 결과가 아니에요.", RULE, pad=6))
o.append(t.mark(1, 2, "68번", ASK))
o.append(t.mark(2, 2, "46번", OK))
bx, S, by = 420, 17.6, 196 + t.h + 60
for k, (lab, second, total, col) in enumerate((("지난 4주에 물은 횟수", many_asks, once + many_asks, ASK), ("한 번에 물었다면", many, once + many, OK))):
    y = by + k * 144
    o.append(p(f"position:absolute;left:96px;top:{y + 32}px;width:{bx - 24 - 96}px;text-align:right;font-size:32px;font-weight:700;line-height:1.45;color:{INK};white-space:nowrap", lab, fade(1 + k)))
    o.append(f'<div{WIPE(1 + k)} style="position:absolute;left:{bx}px;top:{y}px;width:{once * S:.0f}px;height:112px;border-radius:10px 0 0 10px;background:{GRAY};display:flex;align-items:center;justify-content:center">'
             + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", f"한 번 물은 {once}건: {once}번") + '</div>')
    o.append(f'<div{WIPE(1 + k)} style="position:absolute;left:{bx + once * S + 4:.0f}px;top:{y}px;width:{second * S:.0f}px;height:112px;border-radius:0 10px 10px 0;background:{col};display:flex;align-items:center;justify-content:center">'
             + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", f"여러 번 물은 {many}건: {second}번" if k == 0 else f"{many}건: {second}번") + '</div>')
    o.append(line(bx + (once + second) * S + 24, y + 18, f"{total}번", col, 1 + k, 52, 900))
o.append(caption(by + 306, "17건을 모두 한 번에 묻고 답도 받았다고 가정했어요. 2주 써 본 뒤 다시 세서 바꿔 적어요.", 4, size=32))
d.save("effect", o, "제안서에 넣을 숫자가 필요해요. 아직 고객에게 써 보지 않았으니 지난 4주 기록으로 어림해요. 다시 물은 횟수는 모두 68번이에요. 한 번만 물은 주문이 29건이고, 두 번 이상 나눠 물은 17건에 39번을 물었어요. 그 17건을 한 번씩만 물었다면 46번이에요. 이 계산은 빠진 것을 모두 찾아서 묻고 고객도 한 번에 다 답했다고 가정한 값이에요. 시연에서는 2번 글처럼 빠진 것을 놓친 초안도 나왔으니, 실제로는 이보다 덜 줄 수 있어요. 그래서 제안서에도 어림이라고 적어요. 막대는 data/orders.csv의 asked_again 열을 센 값이에요.", part=("p5", "넘기기"))

PROP = read("example", "proposal.md")
ROWS = [[x.strip() for x in r_.strip("|").split("|")] for r_ in PROP.split("\n") if re.match(r"\| [12]안\.", r_)]
assert len(ROWS) == 2
o = d.page("not_build", P5, "만들지 않는 안을 함께 적고 비용이 적은 것부터 해 봐요")
o.append(table(96, 192, 1728, [("안", 392), ("좋아지는 것", 498), ("드는 것", 370), ("남는 위험", 468)], [[e(x) for x in r_] for r_ in ROWS], fs=31, rowh=148,
               colors={(0, 0): HUM, (1, 0): CODE}, attrs=STAGGER(1, 120)))
FY = 668
o.append(nbox(96, FY, 420, 170, "1안부터 2주", HUM, "안내문을 내일 적어요", order=2, fs=38, mono=False))
o.append(arrow(526, FY + 85, 606, FY + 85, INK, 2, 5, 18))
o.append(nbox(616, FY, 420, 170, "다시 세기", INK, "다시 물은 주문 수와 횟수", order=2, fs=38, mono=False))
o.append(arrow(1046, FY + 70, 1136, FY + 30, OK, 3, 5, 18))
o.append(arrow(1046, FY + 100, 1136, FY + 140, CODE, 3, 5, 18))
o.append(line(1156, FY + 2, f'<span style="color:{OK}">크게 줄었으면</span> 도우미를 만들지 않아요', INK, 3, 36))
o.append(line(1156, FY + 114, f'<span style="color:{CODE}">여전히 많으면</span> 2안을 해요', INK, 3, 36))
o.append(caption(884, "앞의 4주와 같은 방법으로 세어야 줄었는지 비교할 수 있어요.", 4, size=36))
d.save("not_build", o, "제안서에는 안을 두 개 이상 적고, 하나는 만들지 않는 안으로 해요. 1안은 채널 첫인사에 안내문 한 줄을 적는 거예요. 돈이 들지 않고 내일 할 수 있지만, 안내문을 읽지 않는 고객에게는 효과가 없어요. 2안은 우리가 만든 초안 도우미예요. 글을 잘못 읽을 수 있어서 담당자가 늘 확인해야 해요. 비용이 적은 것부터 해 보고 2주 뒤에 같은 숫자를 다시 세요. 크게 줄었으면 도우미는 만들지 않아도 돼요. 표의 글은 example/proposal.md에서 가져왔어요.")

SEC = {}
key = None
for ln in PROP.split("\n"):
    if ln.startswith("## "):
        key = ln[3:]
        SEC[key] = []
    elif key and ln.strip():
        SEC[key].append(ln)
ASKLINE = next(x for x in PROP.split("\n") if x.startswith("- 정해 주실 것")).split(": ", 1)[1]
o = d.page("proposal", P5, "제안서에는 상대가 정할 것부터 적어요")
FS = 26


def ph(t_, col=INK):
    return p(f"margin-top:16px;font-size:29px;font-weight:900;line-height:1.4;color:{col}", e(t_))


def pt(t_, bullet=False):
    t_ = e(t_)
    for w, col in (("(주문 기록)", OK), ("글은 저희가 지은 거라 실제 고객 글에서는 다를 수 있어요.", RULE)):
        t_ = t_.replace(e(w), f'<span{MARK(2)} style="background:{rgba(col, 0.2)};border-radius:5px">{e(w)}</span>')
    if bullet:
        return f'<div style="display:flex;flex-direction:row;gap:10px">' + p(f"flex:none;font-size:{FS}px;line-height:1.45;color:{SUB}", "·") + p(f"font-size:{FS}px;line-height:1.45;color:{INK};word-break:keep-all", t_) + '</div>'
    return p(f"font-size:{FS}px;line-height:1.45;color:{INK};word-break:keep-all", t_)


def sec(name, col=INK, attrs=""):
    out = ph(name, col)
    for ln_ in SEC[name]:
        if ln_.startswith("|"):
            continue
        out += pt(ln_.removeprefix("- "), ln_.startswith("- "))
    return f'<div{attrs}>{out}</div>'


o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:190px;width:1728px;height:738px;box-sizing:border-box;background:#FFFFFF;border:2px solid {LINE};border-radius:12px;box-shadow:0 10px 30px rgba(29,35,48,.10)"></div>')
o.append(p(f"position:absolute;left:136px;top:208px;font-size:34px;font-weight:900;color:{INK};white-space:nowrap", "제안서: 우리 문구 단체 주문", fade(1)))
o.append(p(f"position:absolute;left:136px;top:262px;width:1648px;font-size:30px;font-weight:700;line-height:1.45;color:{HUM};white-space:nowrap", "정해 주실 것&#160;&#160;" + e(ASKLINE), fade(1)))
o.append(f'<div{fade(1)} style="position:absolute;left:136px;top:308px;width:800px;display:flex;flex-direction:column">' + sec("지금") + sec("써 본 것과 결과")
         + ph("고르실 수 있는 안") + pt("앞 장의 표. 1안 만들지 않고 안내문만, 2안 초안 도우미") + '</div>')
o.append(f'<div{fade(1)} style="position:absolute;left:984px;top:308px;width:800px;display:flex;flex-direction:column">' + sec("추천과 이유") + sec("아직 모르는 것", HUM) + sec("다음 2주") + '</div>')
o.append(line(96, 950, f'<span style="color:{OK}">초록색</span>은 숫자의 출처, <span style="color:{RULE}">자주색</span>은 실제와 다를 수 있다는 말이에요.', INK, 2, 32))
d.save("proposal", o, "example/proposal.md에 있는 예시예요. 맨 위에 관리자가 정해 주실 것을 한 문장으로 적어서, 무엇을 골라야 하는지 알고 나머지를 읽게 해요. 숫자 옆에는 주문 기록이라고 출처를 적고, 시연에 쓴 글은 우리가 지은 거라 실제와 다를 수 있다고 밝혔어요. 새 글 12개 가운데 3개를 잘못 접수했다는 결과도 그대로 적었어요. 아직 모르는 것도 따로 적어요. 담당자가 써 본 결과는 observe.md에서 옮겨 적을 자리라 비어 있어요. 안을 고르는 표는 앞 장에 있어서 이름만 적었어요. 파일에는 화면에서 뺀 항목이 하나 더 있어요. 넘겨준 뒤 규칙이 바뀌면 누구에게 말하고, 문제가 생기면 누가 어떻게 끄는지예요. 먼저 내 제안서를 쓰고 나서 예시와 비교해요.")

o = d.page("three_min", P5, "3분 가운데 80초는 시연으로 글 두 개를 보여 줘요")
PARTS3 = [(20, "정해 주실 것", "한 문장", HUM), (30, "지금 불편한 것", "숫자 하나로", ASK), (80, "시연으로 글 두 개", "초안이 나온 글 하나, 사람에게 넘긴 글 하나", CODE), (30, "두 안과 추천", "1안부터 해 봐요", HUM), (20, "모르는 것", "숨기지 않아요", RULE)]
assert sum(q[0] for q in PARTS3) == 180
x, S = 96, 1728 / 180
for k, (sec_, a_, b_, col) in enumerate(PARTS3):
    w = sec_ * S
    big_ = sec_ == 80
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:{x:.0f}px;top:250px;width:{w - (6 if k < 4 else 0):.0f}px;height:250px;box-sizing:border-box;background:{col};border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-size:{96 if big_ else 52}px;font-weight:900;line-height:1.2;color:#FFFFFF;white-space:nowrap", f"{sec_}초") + '</div>')
    o.append(p(f"position:absolute;left:{x:.0f}px;top:516px;width:{w - 6:.0f}px;text-align:center;font-size:{36 if big_ else 29}px;font-weight:900;line-height:1.4;color:{col};word-break:keep-all;white-space:nowrap", a_, fade(1)))
    o.append(p(f"position:absolute;left:{x:.0f}px;top:570px;width:{w - 6:.0f}px;text-align:center;font-size:{30 if big_ else 26}px;font-weight:500;line-height:1.4;color:{SUB};white-space:nowrap", b_, fade(1)))
    x += w
o.append(line(96, 200, "0:00", GRAY, 1, 28, mono=True))
o.append(line(1824 - tw("3:00", 28), 200, "3:00", GRAY, 1, 28, mono=True))
for k, (a_, b_, col) in enumerate((("먼저 말하지 않는 것", "모델 이름, 스키마, 테스트 개수. 물으면 답해요.", GRAY), ("\"잘못 나누면요?\"", "\"접수로 나온 글도 담당자가 보고 보내요.\"", HUM))):
    y = 670 + k * 120
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:440px;flex:none;font-size:38px;font-weight:900;color:{col}", e(a_)) + p(f"flex:1;font-size:40px;font-weight:500;color:{INK};white-space:nowrap", e(b_)) + '</div>')
o.append(why("듣는 사람은 만든 방법보다 자기 일이 어떻게 달라지는지 궁금해해요", 4))
d.save("three_min", o, "3분을 다섯 부분으로 나눴어요. 정해 주실 것 한 문장을 20초에 말하고, 불편한 것을 숫자 하나로 30초 동안 설명해요. 여기서는 105건 가운데 46건을 다시 물었다는 숫자가 알맞아요. 가장 긴 80초는 시연이에요. 초안이 나온 글 하나와 사람에게 넘긴 글 하나를 보여 줘요. 두 안과 추천이 30초, 아직 모르는 것이 20초예요. 잘못 나누면 어떻게 하느냐고 물으면 접수로 나온 글도 담당자가 보고 보낸다고 답해요. 휴대폰 타이머를 켜고 소리 내어 연습해 보세요.")

CHECK = [x[6:] for x in read("README.md").split("\n") if x.startswith("- [ ] ")]
assert len(CHECK) == 6
o = d.page("mine", P5, "다른 사람이 매일 하는 일 하나로 네 강의를 다시 해요")
o.append(line(96, 196, "동아리 신청 받기, 가족 장보기, 학원 질문 모으기 같은 일에서 하나를 골라요.", ASK, 1, 36))
for k, (w, n_) in enumerate(zip(CHECK, ("1강", "1강", "2강", "3강", "4강", "4강"))):
    y = 276 + k * 96
    fs_ = 34 if sw(w, 34) < 1440 else 31
    o.append(f'<div{rise(2)}{DELAY(k * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:96px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             f'<div style="width:42px;height:42px;flex:none;margin-right:32px;box-sizing:border-box;border:4px solid {HUM};border-radius:8px"></div>'
             + p(f"flex:1;font-size:{fs_}px;font-weight:500;color:{INK};white-space:nowrap", e(w)) + p(f"width:90px;flex:none;text-align:right;font-size:30px;font-weight:700;color:{GRAY}", n_) + '</div>')
o.append(caption(880, "이름, 전화번호, 건강 이야기가 든 글은 쓰지 않고 지어낸 글로 바꿔요.", 3, BAD, size=34))
d.save("mine", o, "쇼핑몰 대신 내 주변의 일로 한 번 더 해 봐요. 동아리 신청 받기나 가족 장보기처럼 다른 사람이 매일 하는 일이면 돼요. 내가 하는 일을 고르면 물어볼 사람이 없어서 1강의 인터뷰를 할 수 없어요. 여섯 항목을 위에서부터 채우고, 막히면 오른쪽에 적힌 강의로 돌아가요. 단계마다 고르는 여섯 가지는 2강에서 배운 없애기, 안내문, 규칙, 모델 한 번, 에이전트, 사람이에요. 안내문만으로 해결되면 코드를 쓰지 않고 끝내도 돼요. 실제 이름이나 전화번호, 건강 이야기가 든 글은 실습에 쓰지 않고 지어낸 글로 바꿔요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["FileNotFoundError: … 'data/inbox.txt'", "data 폴더에 복사하지 않았어요", "강의 폴더에서 README의 cp data/* 줄을 다시 실행해요"],
           ["NameError: name 'draft' is not defined", "테스트 맨 위에 import가 없어요", "from replies import draft를 추가해요"],
           ["ImportError: cannot import name 'NO_DELIVERY'", "decide.py에 상수를 추가하지 않았어요", "17쪽 맨 위의 두 줄을 먼저 추가해요"],
           ["테스트는 통과, compare.py 점수는 하락", "정답표가 예전 조건이에요", "messages.py를 고치고 마지막 방법의 점수만 봐요"],
           ["시연에서 '못 읽음'", "모델 답이 검사를 통과하지 못했어요", "정상이에요. 그 글은 사람이 답해요"]],
          "실습에서 만날 수 있는 다섯 가지예요. 위의 세 개는 오류 메시지의 마지막 줄로 찾아요. 파일을 못 찾으면 data 폴더를 복사했는지, 이름을 못 찾으면 import 줄이 있는지 확인해요. 네 번째는 오류가 나지 않아서 놓치기 쉬워요. 코드는 새 조건으로 고쳤는데 정답표를 그대로 두면, 맞게 고친 코드가 틀렸다고 나와요. 낱말 규칙과 모델 판정에는 새 조건을 넣지 않아서 점수가 낮아지니 마지막 방법만 확인해요. 못 읽음은 모델의 답이 정해 둔 형식에 맞지 않았다는 뜻이고, 그 글은 담당자가 직접 답해요.",
          cols=(("메시지·증상", 760), ("원인", 460), ("해결", 508)), fs=27, rowh=130)
d.cheatsheet("시연부터 제안서까지 쓰는 명령과 순서",
             ("명령과 파일", CODE, [("uv run demo.py", "초안을 보고 고르는 시연 켜기"), ("cat maker.txt", "제작 담당에게 줄 목록"), ("cat demo_log.csv", "고른 것과 걸린 시간"),
                               ("uv run pytest -q", "바뀐 조건과 예전 조건 함께 확인"), ("uv run effect.py", "4주 기록으로 어림하기"), ("observe.md", "멈춘 곳과 한 말 그대로"), ("proposal.md", "정해 주실 것부터 한 장")]),
             ("일하는 순서", HUM, [("줄이기", "확인할 것 하나만 남기고 보내기는 빼요"), ("맡기기", "혼자라면 어떻게 하시겠어요?"), ("고르기", "많이 멈춘 것부터 세 개만"),
                             ("바꾸기", "카드, 정답표, 테스트, 코드, 문구"), ("어림", "어림이라고 밝히고 2주 뒤 다시 세요"), ("두 안", "하나는 만들지 않는 안"), ("3분", "20초, 30초, 80초, 30초, 20초")]),
             "왼쪽은 오늘 쓴 명령과 파일, 오른쪽은 일하는 순서예요. 이 순서는 쇼핑몰이 아닌 일에도 쓸 수 있어요. 보내기를 뺀 작은 시연과 만들지 않는 안은 다음에 무엇을 만들든 먼저 적어 보세요. 실제로 쓰기 시작하면 규칙이 바뀌었을 때 누가 고치는지, 이전 코드로 어떻게 되돌리는지도 정해 둬야 해요. 내 주변의 일로 다시 할 때 이 장을 옆에 두고 23쪽의 점검표를 채워요.", kw=(310, 170))

PARTS = [("Lightbulb", INK, "들어가기", "unseen", "big"), ("Code", CODE, "시연 만들기", "reply_code", "bakery"), ("Search", HUM, "써 보게 하기", "silent", "read_log"),
         ("Settings", RULE, "조건이 바뀌면", "new_rule", "demo_after"), ("Chat", OK, "넘기기", "effect", "mine")]
WANT = ["cover", "toc", "unseen", "smallest", "big", "reply_code", "demo_code", "demo_out1", "demo_out2", "bakery", "silent", "observe", "read_log",
        "new_rule", "five", "test_first", "fix_code", "demo_after", "effect", "not_build", "proposal", "three_min", "mine", "trouble", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 테스트로 알 수 없는 질문이 무엇인지 보고, 시연에 넣을 것과 뺄 것을 정해요. 그다음 초안만 보여 주는 시연을 만들어 테스트가 찾지 못한 빈틈을 찾아요. 3파트에서는 다른 사람이 써 보는 모습을 설명 없이 지켜보고 기록을 읽어요. 4파트에서는 퀵을 그만 보낸다는 말을 듣고 정답표와 테스트부터 고쳐요. 마지막으로 만들지 않는 안이 들어간 제안서 한 장을 3분 동안 설명해요.",
         wrap_label="막힐 때 보는 표와 한 장 요약이에요.")
