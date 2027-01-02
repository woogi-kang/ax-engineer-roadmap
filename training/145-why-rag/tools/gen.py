"""Generates every slide of "왜 RAG인가" (RAG 1강) and slides/deck.json.

Story: asked about the shop's opening hours, the model answers 9 to 6 twice (LLM API와 프롬프팅 1강 and today), and the
manual says 8 to 9. Part 1 sets up the hook and the one thing we change today (what goes into the prompt). Part 2 asks
with no manual (common.py's ask(), a birthday event and a shipping discount nobody decided). Part 3 pastes all six
manual files: right answers, but 35 tokens become 920, and ten copies of the manual hit the 4096 context error. Part 4
finds a file by counting shared words: "생일인" and "생일이" differ, "울릉도" is not in any file, yet one found file pasted
alone answers right with 178 tokens. Part 5 is the RAG picture and the map of RAG 2~9강. Part 6 compares with fine-tuning
and shows the keyword.py ImportError. Part 7 is where the same problem shows up at work.

Every terminal line is real: tools/gen_responses.py (README answers, 145-01..02) and tools/gen_slides_extra.py
(145-03..06) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M (temperature 0, seed 7) on 2027-01-02.
Long answers are cut in the middle with a "… (n줄 줄였어요)" row. The hours answer of LLM API와 프롬프팅 1강 is read from
../138-llm-how-it-works/tools/out/138-08.txt. keyword_search.py's output and the word hits on the keyword slides are
computed here from data/manual with the same `w in text` test as src/keyword_search.py.

Colors, one a role in all four RAG decks (145~148): the question orange, the manual and a found chunk blue, the model's
answer teal, distance and similarity purple, made-up answers and errors red, token counts slate, vectors magenta,
the database green.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code or one diagram; a manual paragraph is the satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above)
5. a comparison changes one thing: the same question with nothing, everything, one found file pasted
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "왜 RAG인가", subject="RAG", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, DOC, A, DIST, ERR, TOK, VEC, DB = OR, BL, TEAL, PUR, RED, SLATE, MAG, GR
RUNN = " 화면의 답은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 거예요. 같은 모델이라도 실행할 때마다 문장은 조금 달라질 수 있어요."
MANUAL_DIR = os.path.join(HERE, "..", "data", "manual")
MANUAL = {f: open(os.path.join(MANUAL_DIR, f), encoding="utf-8").read() for f in sorted(os.listdir(MANUAL_DIR)) if f.endswith(".md")}
H138 = open(os.path.join(HERE, "..", "..", "138-llm-how-it-works", "tools", "out", "138-08.txt"), encoding="utf-8").read().strip()


def paras(name):
    """Paragraphs of one manual file (blank-line split, the heading left out)."""
    return [x.strip() for x in MANUAL[name].split("\n\n") if x.strip() and not x.startswith("#")]


def fit_text(s, fs, width, bold=False):
    """One line that fits width: cut at a character and close with … (boxcheck counts text hidden by a CSS ellipsis)."""
    if sw(s, fs, bold) <= width:
        return s
    while s and sw(s, fs, bold) + fs > width:  # the … falls back to Noto Sans KR, up to 1 em
        s = s[:-1]
    return s.rstrip(" ,.") + "…"


def para_of(name, needle):
    return next(x for x in paras(name) if needle in x)


def doc_card(x, y, w, name, html_text, order=None, fs=32, color=DOC, attrs=""):
    """A manual paragraph on a white card, the file name on top. The browser wraps the text; returns (html, estimated h)."""
    lines = max(1, -(-int(sw(html_text.replace("<", "").replace(">", ""), fs, True)) // (w - 72)))
    h = int(28 + 30 + 10 + lines * fs * 1.45 + 30)
    return (f'<div{rise(order) if order else ""}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:24px 36px 28px 36px;'
            f'border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{color}", e(name))
            + p(f"margin-top:10px;font-size:{fs}px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", html_text) + '</div>'), h


def doc_flow(name, html_text, order=None, fs=32, color=DOC):
    """doc_card for stack(): the browser places it."""
    return (f'<div{rise(order) if order else ""} style="box-sizing:border-box;padding:24px 36px 28px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{color}", e(name))
            + p(f"margin-top:10px;font-size:{fs}px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", html_text) + '</div>')


def hl(text, word, color, alpha=0.30):
    """Escapes text and paints one word on it (for doc_card)."""
    c = color.lstrip("#")
    rgb = f"{int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)}"
    i = text.index(word)
    return e(text[:i]) + f'<span style="background:rgba({rgb},{alpha});border-radius:6px;padding:0 4px">{e(word)}</span>' + e(text[i + len(word):])


def block_rows(text, kind="out"):
    """Rows of a '질문:/답:/[읽은 토큰]' block: the answer lines teal, the token line dim."""
    rows = []
    for l in text.split("\n"):
        if l.startswith("질문:"):
            rows.append(("you", l))
        elif l.startswith("[읽은 토큰"):
            rows.append(("dim", l))
        elif l.startswith("#"):
            continue
        else:
            rows.append(("ai", l.rstrip()))
    return rows


def blocks(case):
    """Splits an out file into its '질문:' blocks."""
    out, cur = [], []
    for l in O(case).split("\n"):
        if l.startswith("질문:") and cur:
            out.append("\n".join(cur).strip())
            cur = []
        if not l.startswith("# "):
            cur.append(l)
    out.append("\n".join(cur).strip())
    return [b for b in out if b]


B01, B02, B03, B04 = blocks("145-01"), blocks("145-02"), blocks("145-03"), blocks("145-04")


def cut(rows, first, last=1):
    """Keeps the first and last rows of a long answer and writes how many lines are left out."""
    n = len(rows) - first - last
    return rows[:first] + [("dim", f"… ({n}줄 줄였어요)")] + rows[-last:]


TOKN = {k: int(b.split("[읽은 토큰 ")[1].rstrip("]")) for k, b in (("none", B01[0]), ("all", B02[0]), ("one", B04[0]), ("none_h", B03[0]), ("all_h", B03[1]))}

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
files = list(MANUAL)
for i, f in enumerate(files):
    x, y = 1120 + (i % 2) * 300, 250 + (i // 2) * 84
    pick = f == "points.md"
    art.append(p(f"position:absolute;left:{x}px;top:{y}px;width:270px;box-sizing:border-box;padding:10px 18px;border-radius:12px;background:#252C3A;"
                 f"border:3px solid {'#8FB3FF' if pick else '#4A5468'};font-family:{MONO};font-size:28px;font-weight:700;color:{'#DCE6FF' if pick else '#8E97A8'};white-space:pre",
                 e(f), rise(1) + DELAY(i * 70)))
art.append(arrow(1420, 520, 1420, 610, "#8FB3FF", 2, 5, 18))
art.append(p(f"position:absolute;left:1120px;top:640px;width:570px;box-sizing:border-box;padding:16px 22px;border-radius:14px;background:#252C3A;border:3px solid #F2B66D;"
             f"font-size:28px;font-weight:700;line-height:1.45;color:#F6F5F1;word-break:keep-all",
             f'<span style="font-family:{MONO};color:#8FB3FF">points.md</span> 한 파일 + <span style="color:#F2B66D">질문</span>', rise(2)))
art.append(p(f"position:absolute;left:1120px;top:760px;width:570px;font-size:28px;font-weight:700;line-height:1.45;color:#5FD3D9;word-break:keep-all",
             "2,000원 할인 쿠폰을 드려요", rise(3)))
d.cover(["모델은 우리", "쇼핑몰을 몰라요"], ["질문에 필요한 문서만 찾아서", "프롬프트에 넣는 RAG"], art,
        "RAG 과목의 첫 강의예요. 오른쪽 위에 있는 것은 온라인 문구 쇼핑몰 우리 문구의 매뉴얼 파일 여섯 개예요. 모델은 이 파일을 학습한 적이 없어서 배송비나 쿠폰을 물으면 없는 규정을 지어내요. 여섯 파일을 모두 넣으면 맞게 답하지만, 문서가 많아질수록 모델이 읽을 양도 늘어요. 그래서 질문에 맞는 파일 하나만 골라 함께 보내는 방법을 써요. 오늘은 세 방법을 차례로 실행해서 답과 토큰 수를 비교해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("hook", "1. 들어가기", "운영 시간을 두 번 물었더니 두 번 모두 틀렸어요")
assert "9시부터 18시" in H138 and "**오전 9시부터 오후 6시**" in B03[0]
t1 = Term(96, 200, 1060, [("you", "질문: 합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 한 문장으로 답해 주세요."), ("ai", H138)], fs=28, lh=1.55, title="LLM API와 프롬프팅 1강 · ollama run", sid="hook")
t2 = Term(96, 200 + t1.h + 28, 1060, block_rows(B03[0]), fs=28, lh=1.5, title="오늘 · ask()로 질문만 보내기", sid="hook")
o += [t1.html(), t2.html()]
o.append(t1.ring(1, t1.find("9시부터 18시"), "9시부터 18시", ERR))
o.append(t2.ring(2, t2.find("오전 9시"), "오전 9시부터 오후 6시", ERR))
hp = para_of("hours.md", "평일")
card, ch = doc_card(1210, 200, 614, "hours.md", hl(hp, "평일 오전 8시부터 오후 9시까지", DOC), order=3, fs=32)
o.append(card)
o.append(caption(200 + t1.h + 28 + t2.h + 30, "같은 답이 두 번 나와도 매뉴얼에 적힌 시간과는 달라요.", 4))
d.save("hook", o, "LLM API와 프롬프팅 1강에서 우리 문구 수령 창구의 운영 시간을 물었더니 평일 9시부터 18시까지라고 답했어요. 오늘은 말을 조금 바꿔서 다시 물었는데 이번에도 오전 9시부터 오후 6시래요. 두 번 똑같이 답하니 맞는 것처럼 보이죠. 그런데 오른쪽 매뉴얼에는 오전 8시부터 오후 9시까지라고 적혀 있어요. 모델은 이 매뉴얼을 본 적이 없어서, 흔히 보는 영업시간을 지어낸 거예요. 오늘은 매뉴얼을 모델에게 넘기는 방법을 비교해요." + RUNN, part=("p1", "들어가기"))

o = d.page("birthday", "1. 들어가기", "생일 쿠폰을 물으면 없는 이벤트를 안내해요")
rows = cut(block_rows(B01[0]), 7)
t = Term(96, 200, 1728, rows, fs=25, title="ask()로 질문만 보내기", sid="birthday")
o.append(t.html())
o.append(t.ring(1, t.find("특별한 할인 이벤트"), "특별한 할인 이벤트를 진행할 수 있도록 하겠습니다!", ERR))
o.append(t.ring(1, t.find("해당 달의 구체적인"), "해당 달의 구체적인 이벤트 일정", ERR))
o.append(t.mark(2, t.find("[읽은 토큰"), f"[읽은 토큰 {TOKN['none']}]", TOK))
bp = para_of("points.md", "생일")
o.append(stack(96, 200 + t.h + 40, 1728, [doc_flow("points.md", hl(bp, "2,000원 할인 쿠폰", DOC), order=3, fs=34),
                                            para("할인 금액도, 받는 방법도 답에 없어요. 할인 이벤트는 모델이 지어낸 거예요.", 4)], 32))
d.save("birthday", o, f"생일인 달에 할인이 있느냐고 물었어요. 매뉴얼대로 안내하려면 2,000원 할인 쿠폰을 드리고, 마이페이지에 생일을 등록해 달라고 말해야 해요. 그런데 모델은 특별한 할인 이벤트를 하겠다고 약속하고, 할인을 받을 수 있는지는 이벤트 일정에 따라 달라진다고 설명해요. 우리 문구에는 그런 이벤트가 없어요. 고객이 이 답을 받으면 있지도 않은 이벤트를 기다리게 돼요. 가운데 여덟 줄은 화면에서 줄였고, 전체 답은 교안에 있어요. 모델이 읽은 토큰은 {TOKN['none']}개예요. 지시 한 줄과 질문 한 줄만 읽었어요.")

o = d.page("map", "1. 들어가기", "프롬프트에 넣는 자료만 바꿔서 세 번 물어요")
ROWS = [("질문만 보내기", [("질문", Q, True)], "2파트"),
        ("모두 넣기", [(f, DOC, False) for f in files] + [("질문", Q, True)], "3파트"),
        ("찾아서 넣기", [("points.md", DOC, False), ("질문", Q, True)], "4파트")]
for k, (name, chips, part) in enumerate(ROWS):
    y = 230 + k * 200
    o.append(f'<div{rise(1 + k)}{DIM("map")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;'
             f'background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 32px">'
             + p(f"width:300px;flex:none;font-size:36px;font-weight:700;color:{INK};white-space:nowrap", e(name))
             + '<div style="flex:1;display:flex;flex-direction:row;flex-wrap:wrap;gap:10px">'
             + "".join(p(f"padding:6px 14px;border-radius:10px;border:3px solid {c};background:{c if fill else '#FFFFFF'};font-family:{MONO if not fill else SANS};"
                         f"font-size:{22 if len(chips) > 3 else 28}px;font-weight:700;color:{'#FFFFFF' if fill else c};white-space:nowrap", e(t_)) for t_, c, fill in chips)
             + '</div>' + p(f"flex:none;font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", part) + '</div>')
o.append(caption(850, "질문, 모델, 설정을 그대로 둬서, 답이 달라지면 넣은 자료 때문이라고 볼 수 있어요.", 4))
d.save("map", o, "오늘 할 실험이에요. 세 번 모두 같은 질문을 같은 모델에 같은 설정으로 보내고, 질문 앞에 넣는 자료만 바꿔요. 2파트에서는 자료 없이 질문만 보내요. 3파트에서는 매뉴얼 여섯 파일을 모두 넣어요. 4파트에서는 질문과 낱말이 겹치는 파일 하나를 찾아서 그 파일만 넣어요. 이 세 번째 방법이 RAG의 기본 구조예요. 2강부터는 자료를 더 잘 찾는 방법을 하나씩 배워요. 오늘은 방법마다 답이 맞는지, 모델이 토큰을 얼마나 읽었는지 함께 확인해요.")

# =====================================================================================================================
# part 2: 질문만 보내기
# =====================================================================================================================
COMMON = open(os.path.join(HERE, "..", "src", "common.py"), encoding="utf-8").read()
ASKF = COMMON[COMMON.index("def ask"):].rstrip()
NORAG = open(os.path.join(HERE, "..", "src", "no_rag.py"), encoding="utf-8").read().rstrip()
o = d.page("ask_code", "2. 질문만 보내기", "ask()는 답과 읽은 토큰 수를 함께 반환해요")
c1 = Code(96, 200, 1728, ASKF, title="common.py", fs=18, sid="ask_code")
c2 = Code(96, 200 + c1.h + 16, 1728, NORAG, title="no_rag.py", fs=18, sid="ask_code")
o += [c1.html(), c2.html()]
o.append(c1.mark(1, c1.find("temperature"), '"temperature": 0, "seed": 7', A))
o.append(c1.tag(1, c1.find("temperature"), "답이 덜 바뀌게", A))
o.append(c1.mark(2, c1.find("prompt_eval_count"), "response.prompt_eval_count", TOK))
o.append(c1.tag(2, c1.find("prompt_eval_count"), "모델이 읽은 토큰 수", TOK))
o.append(c2.lsp(3, c2.find("ask(f")))
o.append(c2.tag(3, c2.find("ask(f"), "자료 없이 질문만", Q))
o.append(lspot_off(4))
o.append(why("세 방법의 설정이 같아야 답을 나란히 놓고 비교할 수 있어요", 4))
d.save("ask_code", o, "common.py에는 함수가 두 개 있어요. load_manual은 매뉴얼 파일을 읽고, ask는 프롬프트를 모델에 보내요. load_manual의 코드는 교안에서 한 줄씩 설명해요. ask에서는 temperature를 0, seed를 7로 정해서 답이 덜 바뀌게 했어요. 그래도 같은 프롬프트를 두 번 보냈더니 문장이 조금 달라진 적이 있어요. 여러분 화면의 답이 슬라이드와 조금 달라도 괜찮아요. ask를 호출하면 답과 함께 LLM API와 프롬프팅 2강에서 본 prompt_eval_count, 그러니까 모델이 읽은 토큰 수도 받아요. 아래 no_rag.py에서는 매뉴얼 없이 질문 두 개만 ask에 넘겨요.", part=("p2", "질문만 보내기"))

o = d.page("stroller", "2. 질문만 보내기", "우리 문구에 없는 배송비 할인도 안내했어요")
rows = cut(block_rows(B01[1]), 8)
t = Term(96, 200, 1728, rows, fs=24, lh=1.45, title="ask()로 질문만 보내기", sid="stroller")
o.append(t.html())
o.append(t.ring(1, t.find("기본 배송비를 적용하지"), "기본 배송비를 적용하지 않고", ERR))
o.append(t.ring(1, t.find("배송비를 할인해"), "배송비를 할인해 드리는 경우", ERR))
sp = para_of("shipping.md", "섬 지역")
card, ch = doc_card(96, 200 + t.h + 28, 1728, "shipping.md", hl(sp, "배송비 3,000원이 더 붙어요.", DOC), order=2, fs=30)
o.append(card)
d.save("stroller", o, "두 번째 질문은 섬 지역에 배송비가 더 붙느냐예요. 배송비가 추가될 수 있다는 첫 문장은 맞아요. 그런데 얼마가 붙는지는 말하지 못하고, 일부 섬에는 기본 배송비를 받지 않거나 할인해 준다고 덧붙였어요. 매뉴얼에는 이틀이 더 걸리고 배송비 3,000원이 더 붙는다고만 적혀 있어요. 고객이 할인을 기대하고 주문했다가 3,000원이 더 나오면 상담원이 사과하고 설명해야 해요. 말투가 친절하고 이유까지 자세해서, 매뉴얼을 모르는 사람은 틀린 답인 줄 알기 어려워요. 뒤의 다섯 줄은 화면에서 줄였어요.")

# =====================================================================================================================
# part 3: 모두 넣기
# =====================================================================================================================
nchars = sum(len(t_) for t_ in MANUAL.values())
o = d.page("manual", "3. 모두 넣기", f"매뉴얼은 파일 여섯 개, 빈 줄로 나눈 문단 {sum(len(paras(f)) for f in files)}개예요")
for i, f in enumerate(files):
    x, y = 96 + (i % 3) * 584, 210 + (i // 3) * 330
    head = MANUAL[f].split("\n")[0].lstrip("# ")
    ps = paras(f)
    inner = (p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{DOC}", e(f))
             + p(f"margin-top:6px;font-size:30px;font-weight:700;color:{INK}", e(head))
             + '<div style="margin-top:16px;display:flex;flex-direction:column;gap:8px">'
             + "".join(p(f"font-size:23px;line-height:1.4;white-space:nowrap;"
                         f"color:{DOC if (f == 'points.md' and '생일' in x_) else SUB};font-weight:{700 if (f == 'points.md' and '생일' in x_) else 400}",
                         e(fit_text(x_, 23, 484, f == "points.md" and "생일" in x_))) for x_ in ps)
             + '</div>' + p(f"margin-top:14px;font-size:22px;color:{GRAY}", f"문단 {len(ps)}개 · {len(MANUAL[f])}자"))
    o.append(f'<div{rise(1)}{DELAY(i * 80)} style="position:absolute;left:{x}px;top:{y}px;width:560px;height:310px;box-sizing:border-box;padding:26px 32px;'
             f'border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">' + inner + '</div>')
o.append(caption(890, f"모두 합쳐 {nchars:,}자예요. 생일 쿠폰은 파란 문단에 적혀 있어요.", 2))
d.save("manual", o, f"1강부터 8강까지 계속 쓸 우리 문구의 매뉴얼이에요. data/manual 폴더에 마크다운 파일이 여섯 개 있고, 소재와 알레르기, 대량 주문, 수령 창구 운영 시간, 적립금과 쿠폰, 환불과 교환, 배송을 안내해요. 파일마다 제목 아래에 문단이 세 개씩 있고, 화면에는 문단의 앞부분만 적었어요. 모두 합쳐 {nchars:,}자예요. 생일 쿠폰은 points.md의 세 번째 문단에 있어요. 3강에서는 이 문단을 조각으로 나눠 써요.", part=("p3", "모두 넣기"))

STUFF = open(os.path.join(HERE, "..", "src", "stuff_all.py"), encoding="utf-8").read().rstrip()
o = d.page("stuff_code", "3. 모두 넣기", "여섯 파일을 이어서 <manual> 태그 안에 넣어요".replace("<", "&lt;").replace(">", "&gt;"))
c = Code(96, 200, 1728, STUFF, title="stuff_all.py", fs=22, sid="stuff_code")
o.append(c.html())
o.append(c.under(1, c.find(".join("), '"\\n\\n".join(manual.values())', DOC))
o.append(c.tag(1, c.find(".join("), "파일 사이에 빈 줄 하나", DOC))
o.append(c.box(2, c.find("<manual>"), "<manual>", DOC))
o.append(c.box(2, c.find("</manual>"), "</manual>", DOC))
o.append(c.tag(2, c.find("<manual>"), "매뉴얼의 시작과 끝", DOC))
o.append(c.mark(3, c.find("매뉴얼에 없으면"), "매뉴얼에 없으면 모른다고 답해요.", Q))
d.save("stuff_code", o, "가장 간단한 방법부터 해요. load_manual로 읽은 여섯 파일을 빈 줄 하나씩 두고 이어서 문자열 하나로 만들어요. 그 문자열을 프롬프트의 manual 태그 사이에 넣어요. LLM API와 프롬프팅 4강에서 배운 구분 태그예요. 태그가 있으면 어디까지가 자료이고 어디부터가 질문인지 분명해져요. 지시에는 매뉴얼만 보고 답하고, 매뉴얼에 없으면 모른다고 답하라고 적었어요. 질문을 보내는 ask는 2파트와 똑같아요.")

o = d.page("stuff_out", "3. 모두 넣기", "매뉴얼을 모두 넣었더니 세 질문에 맞게 답했어요")
rows = [("cmd", "uv run src/stuff_all.py")] + block_rows(B02[0]) + [("out", "")] + block_rows(B02[1])
t1 = Term(96, 200, 1728, rows, fs=28, title="터미널", sid="stuff_out")
t2 = Term(96, 200 + t1.h + 28, 1728, block_rows(B03[1]), fs=28, title="운영 시간도 같은 방법으로", sid="stuff_out")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find("2,000원"), "2,000원 할인 쿠폰", A))
o.append(t1.mark(1, t1.find("3,000원"), "배송비가 3,000원 더 붙어요", A))
o.append(t2.mark(2, t2.find("오전 8시"), "오전 8시부터 오후 9시까지", A))
N2 = int(B02[1].split("[읽은 토큰 ")[1].rstrip("]"))
o.append(t1.box(3, t1.find(f"[읽은 토큰 {TOKN['all']}]"), f"[읽은 토큰 {TOKN['all']}]", lt(TOK)))
o.append(t1.box(3, t1.find(f"[읽은 토큰 {N2}]"), f"[읽은 토큰 {N2}]", lt(TOK)))
o.append(t2.box(3, t2.find("[읽은 토큰"), f"[읽은 토큰 {TOKN['all_h']}]", lt(TOK)))
o.append(caption(200 + t1.h + 28 + t2.h + 36, "대신 읽은 토큰이 질문마다 900개를 넘어요.", 4))
d.save("stuff_out", o, f"쿠폰은 2,000원, 섬 지역 추가 배송비는 3,000원이라고 매뉴얼대로 답해요. 앞에서 틀렸던 운영 시간도 오전 8시부터 오후 9시까지라고 맞게 답해요. 같은 모델인데 프롬프트에 매뉴얼을 넣은 것만으로 답이 달라졌어요. 다만 생일 답에는 마이페이지에 생일을 등록해야 한다는 조건이 빠졌어요. 같은 프롬프트를 한 번 더 실행했을 때는 이 조건까지 답했어요. 자료를 넣어도 답에 빠진 내용이 없는지는 확인해야 해요. 네모로 표시한 토큰 수는 {TOKN['all']}, {N2}, {TOKN['all_h']}예요. 다음 장에서 질문만 보냈을 때와 비교해요.")

o = d.page("tokens", "3. 모두 넣기", f"읽는 토큰은 {TOKN['none']}개에서 {TOKN['all']}개로 늘어요")
SC = 1.25
for k, (lab, n, col) in enumerate((("질문만", TOKN["none"], ERR), ("모두 넣기", TOKN["all"], A))):
    y = 300 + k * 200
    o.append(bar(400, y, n * SC, 80, TOK, 1 + k, label_=lab, value=f"{n}토큰", fs=34))
    o.append(p(f"position:absolute;left:400px;top:{y + 96}px;font-size:26px;font-weight:700;color:{col};white-space:nowrap", "지어낸 답" if k == 0 else "매뉴얼대로 답함", fade(1 + k)))
o.append(p(f"position:absolute;left:400px;top:{300 + 2 * 200 + 20}px;font-size:96px;font-weight:900;color:{TOK};line-height:1", f"{TOKN['all'] // TOKN['none']}", COUNT(3)))
o.append(p(f"position:absolute;left:560px;top:{300 + 2 * 200 + 44}px;font-size:40px;font-weight:700;color:{TOK};white-space:nowrap", "배를 읽어요", fade(3)))
o.append(caption(880, "생일 쿠폰을 물어도 환불, 배송, 알레르기 문단까지 모두 읽어요.", 4))
d.save("tokens", o, f"같은 생일 질문에서 모델이 읽은 토큰이에요. 질문만 보냈을 때는 {TOKN['none']}개, 매뉴얼을 모두 넣었을 때는 {TOKN['all']}개로 {TOKN['all'] // TOKN['none']}배예요. 답에 필요한 것은 points.md의 한 문단인데 나머지 열일곱 문단도 질문마다 읽어요. 읽을 토큰이 늘면 답이 늦게 시작되고, 클라우드 API는 입력 토큰 수에 따라 요금을 받아요. 질문이 하루에 천 개면 {TOKN['all']}토큰을 천 번 보내는 거예요. 파일이 여섯 개뿐인데도 이 정도예요. 다음 장에서는 매뉴얼을 열 배로 늘려 봐요.")

E5 = O("145-05").split("\n")
NTEN = int(E5[1].split("request (")[1].split(" tokens")[0])
o = d.page("overflow", "3. 모두 넣기", "매뉴얼이 열 배가 되면 컨텍스트 창 4096을 넘어요")
rows = [("cmd", "# " + E5[0].lstrip("# "))] + out_rows("\n".join(E5[1:]))
t = Term(96, 200, 1728, rows, fs=24, title="ask()와 같은 프롬프트로 보낸 결과", sid="overflow")
o.append(t.html())
o.append(t.box(1, t.find(str(NTEN)), f"({NTEN} tokens)", ERR))
o.append(t.box(1, t.find("4096 tokens"), "(4096 tokens)", ERR))
by = 200 + t.h + 90
S2 = 0.165
o.append(outline(2, 86, by - 24, 4096 * S2 + 10, 3 * 96 + 28, TOK, 4, 12, dash=True))
o.append(label(96 + 4096 * S2 / 2, by - 24, "컨텍스트 창 4096", TOK, 2, size=26, mono=False))
for k, (lab, n, col) in enumerate((("질문만", TOKN["none"], Q), ("여섯 파일", TOKN["all"], DOC), ("열 벌", NTEN, ERR))):
    y = by + 12 + k * 96
    o.append(f'<div{WIPE(3 + (k == 2))} style="position:absolute;left:96px;top:{y}px;width:{max(n * S2, 6):.0f}px;height:60px;border-radius:8px;background:{col};opacity:{0.85}"></div>')
    o.append(p(f"position:absolute;left:{96 + n * S2 + 18:.0f}px;top:{y + 8}px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", e(f"{lab} {n}"), fade(3 + (k == 2))))
o.append(caption(by + 3 * 96 + 60, "창보다 긴 요청에는 답 대신 400 오류가 와요.", 5))
d.save("overflow", o, f"매뉴얼이 많아진 상황을 만들려고 여섯 파일을 열 번 이어 붙여서 보냈어요. 답 대신 오류가 왔어요. {NTEN}토큰을 보냈는데 모델은 한 번에 4096토큰까지만 읽을 수 있다는 뜻이에요. LLM API와 프롬프팅 1강에서 ollama ps로 본 CONTEXT가 이 크기예요. Ollama는 그래픽 메모리가 24기비바이트보다 작으면 4096을 기본으로 쓰고, 메모리가 더 크면 창도 크게 잡아요. 그래서 여러분 컴퓨터에서는 열 벌을 보내도 오류가 안 날 수 있어요. 점선 상자가 창이고, 막대 길이는 토큰 수에 맞춰 그렸어요. 창을 늘리는 설정도 있지만 메모리를 더 쓰고, 질문마다 읽는 양은 줄지 않아요.")

# =====================================================================================================================
# part 4: 낱말로 찾기
# =====================================================================================================================
KW = open(os.path.join(HERE, "..", "src", "keyword_search.py"), encoding="utf-8").read().rstrip()
KWQ = ["생일인 달에 할인이 있나요?", "섬 지역인데 배송비가 더 붙어요?", "울릉도까지 배달되나요?"]
assert all(q in KW for q in KWQ)
o = d.page("kw_code", "4. 낱말로 찾기", "질문과 낱말이 가장 많이 겹치는 파일을 골라요")
c = Code(96, 200, 1728, KW, title="keyword_search.py", fs=22, sid="kw_code")
o.append(c.html())
i_split, i_hit, i_best = c.find(".split()"), c.find("hit = ["), c.find("best = max")
o.append(c.lsp(1, i_split))
o.append(c.tag(1, i_split, "띄어쓰기로 나눈 낱말", Q))
o.append(c.lsp(2, i_hit))
o.append(c.tag(2, i_hit, "파일에 그대로 있는 낱말만", DOC))
o.append(c.lsp(3, i_best))
o.append(c.tag(3, i_best, "겹친 낱말이 가장 많은 파일", DOC))
o.append(lspot_off(4))
o.append(why("모델을 쓰지 않아서 빠르고, 몇 번을 실행해도 같은 파일이 나와요", 4))
d.save("kw_code", o, "이번에는 모델에게 묻기 전에 질문에 맞는 파일을 먼저 찾아요. 질문에서 물음표를 빼고 띄어쓰기로 나누면 낱말 리스트가 돼요. 파일마다 그 낱말 가운데 글에 들어 있는 것만 리스트 컴프리헨션으로 골라요. 겹친 개수, 파일 이름, 겹친 낱말을 튜플로 모은 다음 max로 가장 큰 것을 골라요. 튜플은 첫 번째 값부터 비교하니 겹친 개수가 많은 파일이 뽑혀요. 개수가 같으면 두 번째 값인 파일 이름을 비교해서, 이름 순서로 뒤에 있는 파일을 골라요. 이때는 질문과 상관없는 파일이 뽑힐 수도 있어요.", part=("p4", "낱말로 찾기"))


def kw_run(q):
    """What src/keyword_search.py prints for one question."""
    words = q.replace("?", "").split()
    best = max((len(h), f, h) for f in files for h in [[w for w in words if w in MANUAL[f]]])
    return ["질문: " + q, "겹친 낱말이 있는 파일이 없어요." if best[0] == 0 else f"가장 많이 겹친 파일: {best[1]} (겹친 낱말 {best[0]}개: {best[2]})"]


o = d.page("kw_out", "4. 낱말로 찾기", "울릉도 질문에서는 파일을 하나도 못 찾았어요")
KWOUT = "\n\n".join("\n".join(kw_run(q)) for q in KWQ)
rows = [("cmd", "uv run src/keyword_search.py")] + [("you" if l.startswith("질문") else "out", l) for l in KWOUT.split("\n")]
t = Term(96, 200, 1728, rows, fs=33, lh=1.75, title="터미널", sid="kw_out")
o.append(t.html())
o.append(t.mark(1, t.find("points.md"), "points.md", DOC))
o.append(t.mark(1, t.find("shipping.md"), "shipping.md", DOC))
o.append(t.ring(2, t.find("['달에']"), "['달에']", ERR))
o.append(t.box(3, t.find("없어요."), "겹친 낱말이 있는 파일이 없어요.", ERR))
o.append(caption(200 + t.h + 50, "생일 질문은 \"생일\"이 아니라 \"달에\" 하나가 겹쳐서 찾았어요.", 4))
d.save("kw_out", o, "섬 지역 질문은 섬, 배송비가, 더, 붙어요, 이렇게 낱말 네 개가 겹쳐서 shipping.md를 찾았어요. 생일 질문도 points.md를 찾기는 했어요. 그런데 겹친 낱말을 보면 달에 하나뿐이고, 생일이라는 말로 찾은 게 아니에요. 울릉도까지 배달되나요는 섬 지역 배송을 묻는 질문인데 아무 파일도 찾지 못했어요. 다음 두 장에서 낱말을 하나씩 맞춰 보면서 이유를 확인해요. 이 결과는 모델을 쓰지 않아서 어느 컴퓨터에서 실행해도 같아요.")


def kw_slide(sid, title, q, fname, para_needle, fs=28):
    """The whole manual file on top, the question words as chips under it. A word found in the file gets a blue arrow
    up to it (the matched paragraph is the file's last line, so arrows cross only the card's bottom edge)."""
    o = d.page(sid, "4. 낱말로 찾기", title)
    words = q.replace("?", "").split()
    text = MANUAL[fname]
    c = Code(96, 200, 1728, text, title=fname, lang="md", fs=fs, sid=sid)
    o.append(c.html())
    li = c.find(para_needle)
    assert li == len(c.lines) - 1, "the matched paragraph must be the last line"
    o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 56}px;font-size:26px;font-weight:700;color:{SUB}", "질문 낱말"))
    cy = c.top + c.h + 110
    xs, chips = 96, []
    for k, w in enumerate(words):
        hit = w in text
        cw = sw(w, 34, True) + 46
        o.append(p(f"position:absolute;left:{xs:.0f}px;top:{cy}px;padding:8px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {Q};"
                   f"font-size:34px;font-weight:700;color:{Q};white-space:nowrap", e(w), rise(1) + DELAY(k * 70)))
        o.append(p(f"position:absolute;left:{xs:.0f}px;top:{cy + 80}px;width:{cw:.0f}px;text-align:center;font-size:24px;font-weight:700;color:{DOC if hit else ERR}",
                   "있음" if hit else "없음", fade(2)))
        chips.append((w, xs, cw, hit))
        xs += cw + 28
    for w, x0, cw, hit in chips:
        if hit:
            o.append(c.mark(3, li, w, DOC))
            x_, y_, ww, hh = c.word(li, w)
            o.append(arrow(x0 + cw / 2, cy - 8, x_ + ww / 2, c.top + c.h + 6, DOC, 3, 4, 16))
    return o, c, li, cy, xs


o, c, li, cy, xs = kw_slide("kw_birthday", "조사와 어미가 다르면 같은 말도 겹치지 않아요", KWQ[0], "points.md", "생일")
for w_file in ("생일이", "할인 쿠폰을"):
    o.append(c.under(4, li, w_file, ERR))
o.append(tag(xs + 20, cy + 35, "매뉴얼에는 \"생일이\", \"할인 쿠폰을\"로 적혀 있어요", ERR, 4, lead=False, w=1824 - xs - 20))
o.append(caption(cy + 170, "네 낱말 가운데 \"달에\"만 \"달에는\"의 앞부분과 겹쳤어요.", 5))
d.save("kw_birthday", o, "생일 질문의 낱말 네 개를 points.md와 맞춰 봤어요. 질문에는 생일인이라고 썼고 매뉴얼에는 생일이라고 적혀 있어요. 파이썬의 in은 글자가 똑같이 이어져야 찾으니 마지막 글자가 다르면 못 찾아요. 할인이도 매뉴얼에는 할인 쿠폰을로 적혀 있어서 겹치지 않아요. 한국어는 낱말 뒤에 조사와 어미가 붙어서 같은 말도 여러 모양이 돼요. 이번에는 달에가 달에는의 앞부분과 겹쳐서 맞는 파일을 찾았지만, 다르게 물으면 놓칠 수 있어요.")

o, c, li, cy, xs = kw_slide("kw_baby", "\"울릉도\"라는 글자는 여섯 파일 어디에도 없어요", KWQ[2], "shipping.md", "섬 지역", fs=24)
assert not any(w in t_ for w in KWQ[2].replace("?", "").split() for t_ in MANUAL.values())
o.append(c.mark(3, li, "제주와 섬 지역은", DIST))
x_, y_, ww, hh = c.word(li, "제주와 섬 지역은")
o.append(p(f"position:absolute;left:{x_:.0f}px;top:{c.top + c.h + 14}px;font-size:28px;font-weight:700;color:{DIST};white-space:nowrap", "↑ 고객에게 필요한 문단", fade(3)))
o.append(tag(xs + 20, cy + 35, "두 낱말 모두 매뉴얼에 없는 글자예요", ERR, 4, lead=False))
o.append(caption(cy + 170, "글자가 달라도 뜻이 가까운 문단은 2강에서 배울 임베딩으로 찾아요.", 5))
d.save("kw_baby", o, "울릉도까지 배달되나요라는 질문이에요. 매뉴얼에는 제주와 섬 지역이라고만 적혀 있고 울릉도라는 글자는 없어요. 배달이라는 말도 없고 배송이라고 적혀 있어요. 겹친 낱말이 0개라서 아무 파일도 고르지 못했어요. 사람은 울릉도가 섬이라는 것을 아니까 보라색으로 표시한 문단을 바로 찾아요. 프로그램으로 이 문단을 찾으려면 글의 뜻을 숫자로 바꿔서 비교해야 해요. 그 방법이 2강에서 배울 임베딩이에요.")

o = d.page("kw_paste", "4. 낱말로 찾기", f"찾은 파일 하나만 넣으면 {TOKN['one']}토큰으로 답해요")
t = Term(96, 200, 1728, [("cmd", "# points.md 하나만 <manual>에 넣어 묻기")] + block_rows(B04[0]), fs=28, lh=1.6, title="ask()로 보낸 결과", sid="kw_paste")
o.append(t.html())
o.append(t.mark(1, t.find("2,000원 할인"), "2,000원 할인 쿠폰", A))
o.append(t.box(1, t.find("[읽은 토큰"), f"[읽은 토큰 {TOKN['one']}]", lt(TOK)))
by = 200 + t.h + 70
SC = 1.3
for k, (lab, n, col) in enumerate((("질문만", TOKN["none"], ERR), ("모두 넣기", TOKN["all"], A), ("찾아서 하나", TOKN["one"], A))):
    y = by + k * 112
    o.append(f'<div{DIM("bars") if k < 2 else ""}{WIPE(2 + (k == 2))} style="position:absolute;left:420px;top:{y}px;width:{n * SC:.0f}px;height:68px;border-radius:8px;background:{TOK if k == 2 else "#B8C3CF"}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 11}px;width:300px;font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(lab), fade(2 + (k == 2))))
    o.append(p(f"position:absolute;left:{420 + n * SC + 18:.0f}px;top:{y + 11}px;font-size:32px;font-weight:700;color:{col};white-space:nowrap",
               e(f"{n}토큰"), fade(2 + (k == 2))))
d.save("kw_paste", o, f"낱말 검색이 고른 points.md 하나만 manual 태그에 넣고 같은 질문을 했어요. 쿠폰이 2,000원이라는 것과 마이페이지에 생일을 등록해야 한다는 조건을 모두 답했어요. 읽은 토큰은 {TOKN['one']}개예요. 매뉴얼을 모두 넣었을 때의 {TOKN['all']}개와 비교하면 5분의 1쯤이에요. 매뉴얼이 늘어도 맞는 파일 하나만 찾아 넣으면 읽는 양은 크게 늘지 않아요. 대신 맞는 파일을 찾아야 해요. 울릉도 질문처럼 파일을 못 찾으면 모델에게 넘길 자료가 없어요.")

# =====================================================================================================================
# part 5: RAG의 구조
# =====================================================================================================================
o = d.page("rag_big", "5. RAG의 구조", "질문에 맞는 조각을 찾아 프롬프트에 넣고 답을 받아요")
o.append(p(f"position:absolute;left:96px;top:205px;font-size:28px;font-weight:700;color:{SUB}", "미리 저장해 두기", fade(1)))
TOPN = [("매뉴얼", DOC, "파일 여섯 개"), ("조각", DOC, "문단 18개"), ("임베딩", VEC, "글을 숫자로"), ("벡터 저장소", DB, "pgvector")]
for k, (h, col, s) in enumerate(TOPN):
    x = 96 + k * 440
    o.append(nbox(x, 260, 360, 140, h, col, s, order=1, fs=32, mono=False, attrs=DELAY(k * 90)))
    if k < 3:
        o.append(arrow(x + 368, 330, x + 432, 330, col, 1, 5, 16))
o.append(p(f"position:absolute;left:96px;top:465px;font-size:28px;font-weight:700;color:{SUB}", "질문이 올 때마다", fade(2)))
BOT = [("질문", Q, "울릉도까지…"), ("임베딩", VEC, "같은 모델로"), ("가까운 조각 찾기", DIST, "3개")]
for k, (h, col, s) in enumerate(BOT):
    x = 96 + k * 440
    o.append(nbox(x, 520, 360, 140, h, col, s, order=2, fs=30, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 368, 590, x + 432, 590, col, 2, 5, 16))
o.append(arrow(1452, 408, 1100, 512, DB, 2, 4, 16, dash=True))
BOT2 = [("프롬프트에 넣기", DOC, "조각 3개와 질문"), ("모델", A, "ask()"), ("출처가 있는 답", A, "shipping.md")]
for k, (h, col, s) in enumerate(BOT2):
    x = 96 + k * 440
    o.append(nbox(x, 760, 360, 140, h, col, s, order=3, fs=30, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 368, 830, x + 432, 830, col, 3, 5, 16))
o.append(arrow(1012, 668, 380, 752, DIST, 3, 4, 16))
o.append(tag(1372, 590, "R · Retrieval, 찾기", DIST, 4))
o.append(p(f"position:absolute;left:96px;top:916px;width:360px;text-align:center;font-size:26px;font-weight:700;color:{DOC}", "A · Augmented, 넣기", fade(4)))
o.append(p(f"position:absolute;left:536px;top:916px;width:800px;text-align:center;font-size:26px;font-weight:700;color:{A}", "G · Generation, 답하기", fade(4)))
d.save("rag_big", o, "이 과목에서 만들 RAG의 전체 구조예요. 맨 윗줄은 질문을 받기 전에 해 두는 일이에요. 매뉴얼을 조각으로 나누고, 조각마다 임베딩이라는 숫자 목록을 만들어 데이터베이스에 저장해요. 아래 두 줄은 질문이 올 때마다 하는 일이에요. 질문도 같은 모델로 숫자로 바꾸고, 저장해 둔 것 가운데 가장 가까운 조각 세 개를 찾아요. 찾은 조각을 질문과 함께 프롬프트에 넣으면 모델이 출처를 적어 답해요. 찾기, 넣기, 답하기를 영어로 적고 첫 글자를 모은 이름이 RAG예요. 4파트에서 해 본 낱말 검색이 찾기에 해당해요.", part=("p5", "RAG의 구조"))

o = d.page("rag_map", "5. RAG의 구조", "2강부터 8강까지 한 단계씩 만들고 개선해요")
rows_ = [["2강", "임베딩", "ollama.embed(), 코사인 유사도"], ["3강", "조각", "글자 수로 나누기, 문단으로 나누기, 파일 이름과 제목 붙이기"], ["4강", "저장소와 찾기", "pgvector, <=>, ORDER BY와 LIMIT"],
         ["5강", "넣기와 답하기", "<doc id>로 감싸기, 출처, 자료에 없을 때의 답"], ["6강", "더 정확하게 찾기", "WHERE로 거르기, 글자 검색과 섞기, 순위 다시 정하기"],
         ["7강", "평가하기", "질문 20개로 찾기와 답하기를 따로 채점하기"], ["8강", "그래프 RAG", "Neo4j에 상품과 소재의 관계 저장하기"]]
rows_ = [[a, b, e(c_)] for a, b, c_ in rows_]
o.append(table(96, 200, 1728, [("강의", 160), ("만드는 단계", 460), ("쓰는 것", 1108)], rows_, fs=28, rowh=88, colors={(0, 1): VEC, (1, 1): DOC, (2, 1): DB, (3, 1): A, (4, 1): DIST}, attrs=STAGGER(1, 80)))
o.append(caption(200 + table_h(rows_, 88) + 36, "9강에서는 매뉴얼이 바뀌었을 때 저장해 둔 조각도 함께 고쳐요.", 2))
d.save("rag_map", o, "앞 장의 구조를 어떤 순서로 만드는지 정리했어요. 2강에서 글을 숫자로 바꾸고 두 글이 얼마나 가까운지 직접 계산해요. 3강에서 매뉴얼을 조각으로 나누고, 4강에서 조각과 숫자를 PostgreSQL에 저장해 SQL로 찾아요. 5강에서 찾은 조각으로 출처가 있는 답을 받으면 RAG 하나가 완성돼요. 6강은 더 정확하게 찾는 방법, 7강은 얼마나 맞는지 재는 방법이에요. 8강에서는 상품과 소재의 관계를 그래프로 저장해요. 9강은 문서가 바뀐 뒤에도 옛 규정으로 답하지 않게 하는 방법이에요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "파인튜닝, 모두 넣기, RAG의 차이")
rows_ = [["사실을 넣는 곳", "모델 안의 숫자", "프롬프트에 전부", "프롬프트에 찾은 것만"],
         ["매뉴얼이 바뀌면", "다시 학습시켜요", "파일만 고쳐요", "바뀐 조각만 다시 저장해요"],
         ["답의 근거", "어느 문서인지 몰라요", "문서 전체가 근거예요", "넣은 조각을 출처로 적어요"],
         ["문서가 많아지면", "학습할 양이 늘어요", "컨텍스트 창을 넘어요", "찾은 조각만 읽어요"],
         ["답이 틀리는 이유", "배운 내용이 섞여요", "답에서 조건을 빠뜨리기도 해요", "찾기가 틀리면 답도 틀려요"]]
o.append(table(96, 200, 1728, [("", 330), ("파인튜닝 (추가 학습)", 440), ("모두 넣기", 440), ("RAG", 518)], rows_, fs=28, rowh=108,
               colors={(0, 3): DOC, (1, 3): A, (2, 3): A, (3, 3): A, (4, 3): ERR, (3, 2): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(200 + table_h(rows_, 108) + 36, "답의 말투나 형식을 가르칠 때는 파인튜닝을, 자주 바뀌는 사실을 넣을 때는 RAG를 검토해요.", 2))
d.save("compare", o, "우리 문구의 규정대로 답하게 하는 세 가지 방법을 비교했어요. 파인튜닝은 우리 자료로 모델을 더 학습시켜서 모델 안의 숫자를 바꾸는 방법이에요. 규정이 바뀌면 다시 학습시켜야 하고, 답이 어느 문서에서 나왔는지 확인하기 어려워요. 모두 넣기는 가장 간단하지만 문서가 많아지면 컨텍스트 창을 넘어요. RAG는 바뀐 조각만 다시 저장하면 되고, 프롬프트에 넣은 조각의 이름을 출처로 적게 할 수 있어요. 대신 잘못 찾으면 모델이 엉뚱한 자료를 읽고 답해요. 그래서 이 과목에서는 자료를 찾는 방법을 여러 강의에 걸쳐 다뤄요. 파인튜닝은 이 과목에서 다루지 않아요.", part=("p6", "비교와 오류"))

E6 = O("145-06").split("\n")
o = d.page("e_import", "6. 비교와 오류", "내 파일 이름이 파이썬 모듈과 같아서 난 ImportError")
t = Term(96, 200, 1728, [("cmd", "uv run src/keyword.py")] + out_rows("\n".join(E6)), fs=19, title="터미널 · 파일 이름을 keyword.py로 지었을 때", sid="e_import")
o.append(t.html())
o.append(t.mark(1, t.find("from keyword import"), "from keyword import iskeyword", ERR))
o.append(t.tag(1, t.find("from keyword import"), "표준 모듈 대신 내 파일을 가져와요", ERR, size=19))
o.append(t.box(2, t.find("consider renaming"), "consider renaming", ERR))
fx = Code(96, 200 + t.h + 28, 1728, "mv src/keyword.py src/keyword_search.py\nrm -rf src/__pycache__", title="고치기", lang="sh", fs=22, sid="e_import")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("e_import", o, "낱말 검색 파일의 이름을 keyword.py로 지으면 이 오류가 나요. common.py가 pathlib을 가져오고, pathlib은 collections를 거쳐 파이썬 표준 모듈인 keyword를 가져와요. 그런데 모듈은 실행한 파일이 있는 폴더에서 먼저 찾아요. 그래서 표준 모듈 대신 src에 있는 내 keyword.py를 가져와요. 내 파일은 다시 common에서 load_manual을 가져오려고 하는데, common은 아직 첫 줄을 실행하는 중이라 그 함수가 없어요. 메시지 끝의 consider renaming은 이름을 바꿔 보라는 뜻이에요. 화면에는 common.py가 적혀 있지만 실제로 바꿀 것은 keyword.py예요. 이름을 바꾸고 src 안의 __pycache__ 폴더를 지워요.")

# =====================================================================================================================
# part 7: 회사에서 쓰기
# =====================================================================================================================
o = d.page("x_cases", "7. 회사에서 쓰기", "규정, 설명서, 상담 기록을 묻는 봇에 RAG를 써요")
rows_ = [["사내 규정", "연차는 며칠 전에 내야 해요?", "문서가 수백 쪽이고 해마다 바뀌어요"],
         ["제품 설명서", "E3 오류가 뜨면 어떻게 해요?", "제품마다 설명서가 따로 있어요"],
         ["고객 상담 기록", "지난달 비슷한 환불 문의에 뭐라고 답했어요?", "기록이 날마다 늘어나요"]]
o.append(table(96, 210, 1728, [("문서", 320), ("직원이나 고객의 질문", 780), ("모두 넣기 어려운 이유", 628)], rows_, fs=30, rowh=150,
               colors={(0, 1): Q, (1, 1): Q, (2, 1): Q}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 150) + 50, "자료를 찾지 못한 질문은 모델에게 보내지 않고 담당자에게 넘겨요.", 2))
d.save("x_cases", o, "회사에서는 이런 문서를 묻는 봇에 RAG를 써요. 사내 규정은 수백 쪽이고 해마다 바뀌어요. 제품 설명서는 제품마다 따로 있어서, 고객이 쓰는 제품의 설명서를 찾아야 해요. 상담 기록은 날마다 늘어나는데 그중 비슷한 사례만 필요해요. 세 경우 모두 모델이 학습하지 않은 문서라서 질문만 보내면 지어낸 답이 나올 수 있어요. 찾은 자료가 없을 때 어떻게 할지도 정해 둬요. 울릉도 질문처럼 아무것도 못 찾았는데 모델에게 그냥 물으면, 2파트의 배송비 할인처럼 지어낸 답이 나올 수 있어요. 이런 질문은 그때까지의 대화와 함께 상담원에게 넘겨요.", part=("p7", "회사에서 쓰기"))

o = d.page("x_choose", "7. 회사에서 쓰기", "문서의 양과 바뀌는 주기로 방법을 골라요")
lt_ = [("문서가 몇 쪽이고 거의 바뀌지 않아요", "모두 넣기", DOC), ("문서가 많거나 자주 바뀌어요", "RAG", A),
       ("주문 번호, 상품 코드처럼 정확한 값을 찾아요", "SQL, 낱말 검색", DB), ("답의 말투나 형식을 바꾸고 싶어요", "프롬프트 고치기", Q)]
for k, (job, how, col) in enumerate(lt_):
    y = 220 + k * 150
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:1020px;flex:none;font-size:34px;font-weight:700;color:{INK};word-break:keep-all", e(job))
             + p(f"flex:1;font-size:34px;font-weight:700;color:{col}", e("→ " + how)) + '</div>')
o.append(caption(860, "우리 문구의 매뉴얼은 모두 넣어도 되는 크기지만, 과목에서는 작은 자료로 RAG를 연습해요.", 2))
d.save("x_choose", o, "어떤 방법을 고를지 정리해요. 문서가 몇 쪽뿐이고 거의 바뀌지 않으면 모두 넣는 방법이 가장 간단해요. 찾는 단계가 없으니 잘못 찾을 일도 없어요. 문서가 많거나 자주 바뀌면 RAG를 써요. 주문 번호나 상품 코드처럼 글자가 정확히 같아야 하는 값은 SQL이나 낱말 검색으로 찾아요. 6강에서는 낱말 검색과 뜻으로 찾는 검색을 함께 써요. 말투나 형식이 문제라면 자료를 늘리지 말고 프롬프트부터 고쳐요. 우리 문구의 매뉴얼은 여섯 파일뿐이라 모두 넣어도 충분해요. 그래도 결과를 눈으로 확인하기 쉬운 크기라서 RAG를 연습하는 자료로 써요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ImportError: cannot import name 'load_manual' from 'common' (consider renaming …)", "내 파일 이름이 keyword 같은 표준 모듈과 같아요", "keyword_search.py로 바꾸고 __pycache__ 지우기"],
           [f"request ({NTEN} tokens) exceeds the available context size (4096 tokens)", "프롬프트가 컨텍스트 창보다 길어요", "필요한 문서만 찾아서 넣기"],
           ["ValueError: max() iterable argument is empty", "data 폴더가 src 옆에 없어서 매뉴얼을 0개 읽었어요", "src와 data를 llm-shop 안에 나란히 두기"],
           ["그럴듯하지만 매뉴얼과 다른 답", "프롬프트에 매뉴얼을 넣지 않았어요", "매뉴얼을 넣고, 없으면 모른다고 답하게 하기"],
           ["겹친 낱말이 있는 파일이 없어요", "질문과 매뉴얼의 글자가 달라요 (울릉도, 섬 지역)", "RAG 2강의 임베딩으로 찾기"]],
          "실습하다가 막히면 이 표를 보세요. 위의 세 줄은 오류 메시지예요. 컨텍스트 오류는 Ollama의 창을 키워서 해결할 수도 있지만 메모리를 더 쓰고 읽는 양도 그대로예요. max 오류는 낱말 검색에서 나요. stuff_all.py는 매뉴얼을 하나도 못 읽어도 오류 없이 빈 매뉴얼을 보내니, 답이 이상하면 폴더 위치부터 확인해요. 아래 두 줄은 오류가 나지 않아서 답을 보고 알아내야 하는 경우예요.", fs=23, rowh=126, cols=(("메시지·증상", 660), ("원인", 500), ("해결", 568)))
d.recap([("자료 없이 물었을 때의 답을 확인하기", "질문만 보내기", "ask(f\"…질문: {q}\")", ERR),
         ("문서가 몇 쪽뿐일 때", "모두 넣기", "\"\\n\\n\".join(manual.values())", DOC),
         ("읽은 양을 비교할 때", "토큰 수", "response.prompt_eval_count", TOK),
         ("글자가 같은 파일을 찾을 때", "낱말 검색", "[w for w in words if w in text]", Q),
         ("문서가 많고 자주 바뀔 때", "RAG", "찾기 → 넣기 → 답하기", A)],
        "RAG 2강에서는 글을 숫자 목록으로 바꿔서, 글자가 다른 \"울릉도\"와 \"섬 지역\"이 얼마나 가까운지 계산해요.",
        "오늘 쓴 방법을 상황별로 정리했어요. 우리 규정을 질문만 보내서 물으면 모델이 지어낼 수 있어요. 문서가 몇 쪽뿐이면 모두 넣고, prompt_eval_count로 읽은 양을 확인해요. 글자가 똑같이 적힌 값은 낱말 검색으로 찾아요. 문서가 많고 자주 바뀌면 RAG를 써요. 다음 강의에서는 울릉도와 섬 지역처럼 글자는 달라도 뜻이 이어지는 말을 숫자로 비교해요.")
d.cheatsheet("왜 RAG인가",
             ("오늘 쓴 코드", DOC, [("load_manual()", "매뉴얼을 {파일 이름: 내용}으로 읽기"), ("ask(prompt)", "(답, 읽은 토큰 수) 반환하기"), ("\"\\n\\n\".join(...)", "모든 파일을 글 하나로 잇기"),
                                 ("<manual>…</manual>", "넣은 자료의 시작과 끝 표시하기"), ("w in text", "글자가 똑같이 들어 있는지 확인하기"), ("max(scores)", "첫 번째 값이 가장 큰 튜플 고르기")]),
             ("용어", A, [("환각", "모르는 사실을 지어낸 답"), ("컨텍스트 창", "한 번에 읽을 수 있는 토큰 수 (ollama ps)"), ("낱말 검색", "질문과 같은 글자가 있는 문서 찾기"),
                         ("RAG", "자료를 찾아 프롬프트에 넣고 답하게 하기"), ("조각", "문서를 나눈 글 한 덩어리 (청크)"), ("파인튜닝", "모델을 우리 자료로 더 학습시키기")]),
             "왼쪽은 오늘 쓴 코드이고 오른쪽은 오늘 나온 용어예요. 조각은 영어로 청크라고 하고, 3강에서 직접 나눠 봐요.", kw=(330, 290))

PARTS = [("Lightbulb", Q, "들어가기", "hook", "map"), ("Chat", ERR, "질문만 보내기", "ask_code", "stroller"), ("Book", DOC, "모두 넣기", "manual", "overflow"),
         ("Search", Q, "낱말로 찾기", "kw_code", "kw_paste"), ("Link", A, "RAG의 구조", "rag_big", "rag_map"), ("Warning", ERR, "비교와 오류", "compare", "e_import"),
         ("Star", A, "회사에서 쓰기", "x_cases", "x_choose")]
WANT = ["cover", "toc", "hook", "birthday", "map", "ask_code", "stroller", "manual", "stuff_code", "stuff_out", "tokens", "overflow",
        "kw_code", "kw_out", "kw_birthday", "kw_baby", "kw_paste", "rag_big", "rag_map", "compare", "e_import", "x_cases", "x_choose", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 모델이 지어낸 운영 시간과 생일 이벤트를 매뉴얼과 비교해요. 2파트는 질문만 보내고, 3파트는 매뉴얼을 모두 넣고, 4파트는 낱말로 찾은 파일 하나만 넣어요. 5파트에서 RAG의 구조와 과목에서 만들 순서를 보고, 6파트에서 파인튜닝과 비교해요. 7파트는 회사에서 쓰는 예와 방법을 고르는 기준이에요.")
