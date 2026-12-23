"""Generates every slide of "왜 RAG인가" (RAG 1강) and slides/deck.json.

Story: the model made up the cafe's opening hours in LLM API와 프롬프팅 1강, and asked again through ask() it makes up
another time and a birthday discount. Part 1 sets up the hook and the one thing we change today (what goes into the
prompt). Part 2 asks with no manual (common.py's ask(), the birthday and stroller answers). Part 3 pastes all six manual
files: right answers, but 38 tokens become 828, and ten copies of the manual hit the 4096 context error. Part 4 finds a
file by counting shared words: "생일인" and "생일이", "애기" and "유모차" miss, yet one found file pasted alone answers
right with 178 tokens. Part 5 is the RAG picture and the map of RAG 2~8강. Part 6 compares with fine-tuning and shows
the keyword.py ImportError. Part 7 is where the same problem shows up at work.

Every terminal line is real: tools/gen_responses.py (README answers, 145-01..02) and tools/gen_slides_extra.py
(145-03..06) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M (temperature 0, seed 7) and Python 3.13.
keyword_search.py output is the README's, run again on 2026-12-21 with the same result. The hours answer of
LLM API와 프롬프팅 1강 is read from ../138-llm-how-it-works/tools/out/138-08.txt. Word hits on the keyword slides are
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
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 temperature 0, seed 7을 주고 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 답 글자는 조금 달라요."
PYRUN = " 출력은 Python 3.13에서 실제로 실행한 결과예요. 모델을 부르지 않아서 누가 돌려도 같아요."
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
             "케이크 한 조각 20% 할인이에요", rise(3)))
d.cover(["모델은 우리", "카페를 몰라요"], ["필요한 문서만 찾아 붙이는", "RAG가 왜 필요한지 봐요"], art,
        "오늘부터 RAG 과목이에요. 오른쪽 위는 우리 카페 매뉴얼 파일 여섯 개예요. 모델은 이 파일들을 본 적이 없어서 우리 카페 일을 물으면 지어내요. 그렇다고 여섯 개를 다 붙이면 길어져요. 그래서 질문에 맞는 파일 하나만 골라 질문과 같이 보내면, 아래처럼 매뉴얼대로 짧게 답해요. 오늘은 이 방법이 왜 필요한지를 직접 돌려 보면서 확인해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("hook", "1. 들어가기", "모델은 우리 카페 영업시간을 지어냈어요")
t1 = Term(96, 200, 1060, [("you", "질문: 합정동 우리 카페 영업시간이 몇 시부터 몇 시까지예요?"), ("ai", H138)], fs=30, lh=1.6, title="LLM API와 프롬프팅 1강 · ollama run", sid="hook")
h0 = B03[0].split("\n")
t2 = Term(96, 200 + t1.h + 28, 1060, block_rows(B03[0]), fs=30, lh=1.6, title="오늘 · ask()로 그냥 묻기", sid="hook")
o += [t1.html(), t2.html()]
o.append(t1.ring(1, t1.find("11:00"), "평일 11:00~21:00", ERR))
o.append(t2.ring(2, t2.find("오전 9시"), "오전 9시부터 오후 9시", ERR))
hp = para_of("hours.md", "평일")
card, ch = doc_card(1210, 200, 614, "hours.md", hl(hp, "평일은 오전 8시부터 오후 9시까지", DOC), order=3, fs=32)
o.append(card)
o.append(caption(200 + t1.h + 28 + t2.h + 44, "물을 때마다 다른 시간을 지어내요. 맞는 시간은 매뉴얼에만 있어요.", 4))
d.save("hook", o, "LLM API와 프롬프팅 1강에서 우리 카페 영업시간을 물었더니 평일 11시부터 21시까지라고 답했어요. 오늘 같은 걸 질문 말투만 바꿔서 다시 물었더니 이번엔 오전 9시부터 오후 9시래요. 둘 다 지어낸 거예요. 오른쪽 우리 카페 매뉴얼에는 오전 8시부터 오후 9시까지라고 적혀 있어요. 모델은 이 매뉴얼을 학습한 적이 없으니 확률표에서 그럴듯한 시간을 골라 이어 쓴 거예요. 오늘은 이 매뉴얼을 모델에게 어떻게 보여 줄지를 세 가지 방법으로 해 봐요." + RUNN, part=("p1", "들어가기"))

o = d.page("birthday", "1. 들어가기", "생일 할인도 그럴듯하게 지어내요")
rows = block_rows(B01[0])
t = Term(96, 200, 1728, rows, fs=24, title="ask()로 그냥 묻기", sid="birthday")
o.append(t.html())
o.append(t.ring(1, t.find("생일 기념 20%"), "생일 기념 20% 할인", ERR))
o.append(t.ring(1, t.find("무료 커피"), "무료 커피 1잔 증정", ERR))
o.append(t.mark(2, t.find("[읽은 토큰"), "[읽은 토큰 38]", TOK))
bp = para_of("points.md", "생일")
o.append(stack(96, 200 + t.h + 40, 1728, [doc_flow("points.md", hl(bp, "케이크 한 조각을 20% 할인", DOC), order=3, fs=34),
                                            para("20%라는 숫자는 우연히 맞았지만, 무엇을 어떤 조건으로 깎아 주는지는 틀렸어요.", 4)], 32))
d.save("birthday", o, "생일인 달에 할인이 있느냐고 물었어요. 모델은 물론이라며 생일 기념 20퍼센트 할인이나 무료 커피 한 잔을 준다고 해요. 매뉴얼에는 케이크 한 조각 20퍼센트 할인이고, 회원 앱에 생일을 등록해야 한다고 적혀 있어요. 20퍼센트라는 숫자는 우연히 맞았지만 무엇을 깎아 주는지, 조건이 무엇인지는 틀렸어요. 손님이 이 말을 믿고 오면 계산대에서 다툼이 생겨요. 아래 읽은 토큰 38은 모델이 읽은 글이 질문 한 줄뿐이라는 뜻이에요. 지어낸 답은 이렇게 말투가 친절하고 자신 있어서 더 위험해요." + RUNN)

o = d.page("map", "1. 들어가기", "오늘은 프롬프트에 넣는 것만 바꿔서 세 번 물어요")
ROWS = [("그냥 묻기", [("질문", Q, True)], "2파트"),
        ("통째로 붙이기", [(f, DOC, False) for f in files] + [("질문", Q, True)], "3파트"),
        ("찾아서 붙이기", [("points.md", DOC, False), ("질문", Q, True)], "4파트")]
for k, (name, chips, part) in enumerate(ROWS):
    y = 230 + k * 200
    o.append(f'<div{rise(1 + k)}{DIM("map")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;'
             f'background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 32px">'
             + p(f"width:300px;flex:none;font-size:36px;font-weight:700;color:{INK};white-space:nowrap", e(name))
             + '<div style="flex:1;display:flex;flex-direction:row;flex-wrap:wrap;gap:10px">'
             + "".join(p(f"padding:6px 14px;border-radius:10px;border:3px solid {c};background:{c if fill else '#FFFFFF'};font-family:{MONO if not fill else SANS};"
                         f"font-size:{22 if len(chips) > 3 else 28}px;font-weight:700;color:{'#FFFFFF' if fill else c};white-space:nowrap", e(t_)) for t_, c, fill in chips)
             + '</div>' + p(f"flex:none;font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", part) + '</div>')
o.append(caption(850, "질문도, 모델도, 설정도 그대로 두고 앞에 붙이는 자료만 바꿔요. 그래야 무엇 때문에 답이 달라졌는지 알 수 있어요.", 4))
d.save("map", o, "오늘의 실험 계획이에요. 세 번 모두 같은 질문, 같은 모델, 같은 설정으로 보내요. 바꾸는 것은 질문 앞에 무엇을 붙이느냐 하나예요. 2파트는 아무것도 안 붙이고 그냥 물어요. 3파트는 매뉴얼 여섯 파일을 다 붙여요. 4파트는 질문과 낱말이 겹치는 파일 하나를 찾아서 그것만 붙여요. 이 마지막 방법을 제대로 만드는 게 RAG이고, 이 과목 2강부터 8강까지가 그 일이에요. 각 줄에서 답이 맞는지, 모델이 몇 토큰을 읽는지를 같이 봐요.")

# =====================================================================================================================
# part 2: 그냥 묻기
# =====================================================================================================================
COMMON = open(os.path.join(HERE, "..", "src", "common.py"), encoding="utf-8").read()
ASKF = COMMON[COMMON.index("def ask"):].rstrip()
NORAG = open(os.path.join(HERE, "..", "src", "no_rag.py"), encoding="utf-8").read().rstrip()
o = d.page("ask_code", "2. 그냥 묻기", "ask()는 답과 읽은 토큰 수를 같이 돌려줘요")
c1 = Code(96, 200, 1728, ASKF, title="common.py", fs=18, sid="ask_code")
c2 = Code(96, 200 + c1.h + 16, 1728, NORAG, title="no_rag.py", fs=18, sid="ask_code")
o += [c1.html(), c2.html()]
o.append(c1.mark(1, c1.find("temperature"), '"temperature": 0, "seed": 7', A))
o.append(c1.tag(1, c1.find("temperature"), "같은 질문에 늘 같은 답", A))
o.append(c1.mark(2, c1.find("prompt_eval_count"), "response.prompt_eval_count", TOK))
o.append(c1.tag(2, c1.find("prompt_eval_count"), "모델이 읽은 토큰 수", TOK))
o.append(c2.lsp(3, c2.find("ask(f")))
o.append(c2.tag(3, c2.find("ask(f"), "자료 없이 질문만 보내요", Q))
o.append(lspot_off(4))
o.append(why("세 방법이 같은 설정으로 모델을 불러야 결과를 나란히 비교할 수 있어요", 4))
d.save("ask_code", o, "common.py에는 함수 두 개가 있어요. load_manual은 common.py가 있는 자리에서 두 칸 올라가 data/manual의 매뉴얼 파일을 읽고, ask는 프롬프트를 보내요. load_manual의 코드는 교안에 한 줄씩 풀어 뒀어요. ask는 temperature 0과 seed 7을 줘서 같은 질문에 늘 같은 답이 나오게 했어요. LLM API와 프롬프팅 2강에서 본 prompt_eval_count, 모델이 읽은 토큰 수도 같이 돌려줘요. 오늘은 이 숫자를 계속 볼 거예요. no_rag.py는 질문 두 개를 아무 자료 없이 ask에 넘겨요. 세 방법이 모두 이 ask를 쓰니까 답이 달라지면 그건 붙인 자료 때문이에요.", part=("p2", "그냥 묻기"))

o = d.page("stroller", "2. 그냥 묻기", "유모차 규칙도 매뉴얼과 다르게 만들어 내요")
rows = block_rows(B01[1])
t = Term(96, 200, 1728, rows, fs=23, lh=1.45, title="ask()로 그냥 묻기", sid="stroller")
o.append(t.html())
o.append(t.ring(1, t.find("앞쪽이나 외부"), "앞쪽이나 외부 공간에서 놓아주시면", ERR))
o.append(t.box(2, t.find("이 답변은"), "이 답변은 친근하면서도 실용적인 정보를 제공하며", ERR))
sp = para_of("seats.md", "유모차")
card, ch = doc_card(96, 200 + t.h + 28, 1728, "seats.md", hl(sp, "유모차는 1층 어디든 들어올 수 있어요.", DOC), order=3, fs=30)
o.append(card)
d.save("stroller", o, "두 번째 질문은 아기랑 갈 때 유모차를 끌고 들어가도 되느냐예요. 모델은 들어와도 된다면서, 앞쪽이나 외부 공간에 놓아 달라는 규칙을 덧붙였어요. 매뉴얼에는 유모차는 1층 어디든 들어올 수 있다고만 적혀 있어요. 없는 규칙을 하나 만든 거예요. 네모 친 마지막 줄을 보면 모델이 손님에게 답하지 않고 답변 예시를 써 줬다는 설명까지 붙였어요. 질문만 받은 모델은 우리 카페 직원인지, 글 쓰는 도우미인지도 헷갈려요. 이 두 답을 손님에게 그대로 보낼 수는 없어요." + RUNN)

# =====================================================================================================================
# part 3: 통째로 붙이기
# =====================================================================================================================
nchars = sum(len(t_) for t_ in MANUAL.values())
o = d.page("manual", "3. 통째로 붙이기", f"매뉴얼은 파일 여섯 개, 빈 줄로 나눈 문단 {sum(len(paras(f)) for f in files)}개예요")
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
o.append(caption(890, f"모두 합쳐 {nchars:,}자예요. 파란 줄이 앞 장의 생일 할인 문단이에요.", 2))
d.save("manual", o, f"이 과목 내내 쓰는 우리 카페 매뉴얼이에요. data/manual 폴더에 마크다운 파일 여섯 개가 있어요. 영업시간, 환불, 알레르기, 적립, 자리, 단체 주문이에요. 파일마다 제목 아래에 빈 줄로 나눈 문단이 세 개씩 있어요. 카드마다 문단의 앞부분을 한 줄씩 보여 줬어요. 여섯 파일을 다 합쳐도 {nchars:,}자, 책 한 쪽이 조금 넘는 양이에요. 앞 장의 생일 할인은 points.md의 세 번째 문단, 파란 줄이에요. 3강에서는 이 문단들을 조각으로 잘라 써요.", part=("p3", "통째로 붙이기"))

STUFF = open(os.path.join(HERE, "..", "src", "stuff_all.py"), encoding="utf-8").read().rstrip()
o = d.page("stuff_code", "3. 통째로 붙이기", "여섯 파일을 이어서 <manual> 태그 안에 넣어요".replace("<", "&lt;").replace(">", "&gt;"))
c = Code(96, 200, 1728, STUFF, title="stuff_all.py", fs=22, sid="stuff_code")
o.append(c.html())
o.append(c.under(1, c.find(".join("), '"\\n\\n".join(manual.values())', DOC))
o.append(c.tag(1, c.find(".join("), "여섯 파일을 빈 줄로 이어요", DOC))
o.append(c.box(2, c.find("<manual>"), "<manual>", DOC))
o.append(c.box(2, c.find("</manual>"), "</manual>", DOC))
o.append(c.tag(2, c.find("<manual>"), "어디까지가 매뉴얼인지 표시", DOC))
o.append(c.mark(3, c.find("매뉴얼에 없으면"), "매뉴얼에 없으면 모른다고 답해요.", Q))
d.save("stuff_code", o, "가장 단순한 방법부터 해요. load_manual로 읽은 여섯 파일 내용을 빈 줄 두 개로 이어서 문자열 하나로 만들어요. 그 문자열을 프롬프트의 manual 태그 안에 넣어요. LLM API와 프롬프팅 4강에서 배운 구분 태그예요. 태그가 있으면 모델이 어디까지가 자료이고 어디부터가 질문인지 헷갈리지 않아요. 지시에는 매뉴얼만 보고 답하고, 없으면 모른다고 하라는 한 줄을 넣었어요. 질문과 ask 호출은 2파트와 똑같아요.")

o = d.page("stuff_out", "3. 통째로 붙이기", "통째로 붙이면 세 질문 다 매뉴얼대로 답해요")
rows = [("cmd", "uv run src/stuff_all.py")] + block_rows(B02[0]) + [("out", "")] + block_rows(B02[1])
t1 = Term(96, 200, 1728, rows, fs=24, title="터미널", sid="stuff_out")
t2 = Term(96, 200 + t1.h + 28, 1728, block_rows(B03[1]), fs=24, title="영업시간도 같은 방법으로", sid="stuff_out")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find("케이크 한 조각"), "케이크 한 조각을 20% 할인해 드려요", A))
o.append(t1.mark(1, t1.find("1층 어디든"), "유모차는 1층 어디든 들어올 수 있어요", A))
o.append(t2.mark(2, t2.find("오전 8시"), "오전 8시부터 오후 9시까지", A))
o.append(t1.box(3, t1.find("[읽은 토큰 828]"), "[읽은 토큰 828]", lt(TOK)))
o.append(t1.box(3, t1.find("[읽은 토큰 836]"), "[읽은 토큰 836]", lt(TOK)))
o.append(t2.box(3, t2.find("[읽은 토큰"), f"[읽은 토큰 {TOKN['all_h']}]", lt(TOK)))
o.append(caption(200 + t1.h + 28 + t2.h + 40, "답은 맞았어요. 대신 네모 친 토큰 수를 보세요.", 4))
d.save("stuff_out", o, f"이번에는 매뉴얼에 적힌 그대로 답해요. 생일 할인은 케이크 한 조각 20퍼센트이고, 회원 앱에 생일을 등록해야 한대요. 유모차는 1층 어디든 들어올 수 있대요. 처음에 지어냈던 영업시간도 같은 방법으로 물었더니 오전 8시부터 오후 9시라고 맞게 답해요. 모델은 그대로인데 프롬프트에 사실을 넣어 주니 그 사실로 답한 거예요. 그런데 네모 친 읽은 토큰을 보세요. 828, 836, {TOKN['all_h']}이에요. 다음 장에서 이 숫자를 비교해요." + RUNN)

o = d.page("tokens", "3. 통째로 붙이기", f"대신 모델이 읽는 토큰이 {TOKN['none']}에서 {TOKN['all']}로 늘어요")
SC = 1.5
for k, (lab, n, col) in enumerate((("그냥 묻기", TOKN["none"], ERR), ("통째로 붙이기", TOKN["all"], A))):
    y = 300 + k * 200
    o.append(bar(400, y, n * SC, 80, TOK, 1 + k, label_=lab, value=f"{n}토큰", fs=34))
    o.append(p(f"position:absolute;left:400px;top:{y + 96}px;font-size:26px;font-weight:700;color:{col};white-space:nowrap", "지어낸 답" if k == 0 else "맞는 답", fade(1 + k)))
o.append(p(f"position:absolute;left:400px;top:{300 + 2 * 200 + 20}px;font-size:96px;font-weight:900;color:{TOK};line-height:1", f"{TOKN['all'] // TOKN['none']}", COUNT(3)))
o.append(p(f"position:absolute;left:560px;top:{300 + 2 * 200 + 44}px;font-size:40px;font-weight:700;color:{TOK};white-space:nowrap", "배 넘게 읽어요", fade(3)))
o.append(caption(880, "질문 하나에 생일과 상관없는 영업시간, 환불, 알레르기 문단까지 다 읽어요.", 4))
d.save("tokens", o, f"같은 생일 질문의 읽은 토큰을 막대로 옮겼어요. 그냥 물었을 때는 {TOKN['none']}토큰, 통째로 붙였을 때는 {TOKN['all']}토큰이에요. 스무 배 넘게 늘었어요. 필요한 문단은 points.md의 한 문단뿐인데, 영업시간과 환불과 알레르기 문단까지 매번 읽어요. LLM API와 프롬프팅 1강에서 본 것처럼 읽는 토큰이 늘면 그만큼 느려지고, 클라우드 모델은 토큰 수만큼 돈을 받아요. 손님 질문이 하루 천 개면 천 번 다 이만큼을 읽어요. 우리 매뉴얼은 여섯 파일이라 이 정도로 끝나지만, 다음 장에서 매뉴얼이 많아지면 어떻게 되는지 봐요." + RUNN)

E5 = O("145-05").split("\n")
o = d.page("overflow", "3. 통째로 붙이기", "매뉴얼이 열 배가 되면 컨텍스트 창 4096을 넘어요")
rows = [("cmd", "# " + E5[0].lstrip("# "))] + out_rows("\n".join(E5[1:]))
t = Term(96, 200, 1728, rows, fs=24, title="ask()로 보낸 결과", sid="overflow")
o.append(t.html())
ei = t.find("7740")
o.append(t.box(1, ei, "(7740 tokens)", ERR))
o.append(t.box(1, t.find("4096 tokens"), "(4096 tokens)", ERR))
by = 200 + t.h + 90
S2 = 0.19
o.append(outline(2, 86, by - 24, 4096 * S2 + 10, 3 * 96 + 28, TOK, 4, 12, dash=True))
o.append(label(96 + 4096 * S2 / 2, by - 24, "컨텍스트 창 4096", TOK, 2, size=26, mono=False))
for k, (lab, n, col) in enumerate((("질문만", TOKN["none"], Q), ("여섯 파일", TOKN["all"], DOC), ("열 벌", 7740, ERR))):
    y = by + 12 + k * 96
    o.append(f'<div{WIPE(3 + (k == 2))} style="position:absolute;left:96px;top:{y}px;width:{max(n * S2, 6):.0f}px;height:60px;border-radius:8px;background:{col};opacity:{0.85}"></div>')
    o.append(p(f"position:absolute;left:{96 + n * S2 + 18:.0f}px;top:{y + 8}px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", e(f"{lab} {n}"), fade(3 + (k == 2))))
o.append(caption(by + 3 * 96 + 60, "창을 넘는 요청은 모델이 읽기도 전에 Ollama가 오류로 돌려보내요.", 5))
d.save("overflow", o, f"매뉴얼이 많아지면 어떻게 될지 여섯 파일을 열 번, 1만 자 남짓 이어 붙여 보냈더니 답 대신 오류가 왔어요. 요청이 7740토큰인데 쓸 수 있는 컨텍스트 크기는 4096토큰이라는 뜻이에요. LLM API와 프롬프팅 1강의 ollama ps에서 본 CONTEXT 4096이 바로 이 한계예요. 이 숫자는 컴퓨터마다 달라요. Ollama는 그래픽 메모리가 24기비바이트보다 작으면 4096, 그보다 크면 더 큰 창을 기본으로 써요. 그런 컴퓨터에서는 열 벌을 붙여도 오류가 안 날 수 있으니 ollama ps로 내 창 크기를 먼저 봐요. 아래 막대에서 점선 상자가 창의 크기예요. 여섯 파일은 창 안에 들어가지만 열 벌은 창을 넘어요. 창을 키우는 옵션도 있지만 메모리를 더 쓰고, 매뉴얼이 600개면 어떤 창에도 안 들어가요. 막대 길이는 토큰 수에 맞춰 그린 그림이에요." + RUNN)

# =====================================================================================================================
# part 4: 낱말로 찾기
# =====================================================================================================================
KW = open(os.path.join(HERE, "..", "src", "keyword_search.py"), encoding="utf-8").read().rstrip()
KWQ = ["생일인 달에 할인이 있나요?", "아기랑 가려는데 유모차 끌고 들어가도 돼요?", "애기 데리고 가도 되나요?"]
o = d.page("kw_code", "4. 낱말로 찾기", "질문 낱말이 몇 개 들었는지 세어서 파일을 골라요")
c = Code(96, 200, 1728, KW, title="keyword_search.py", fs=22, sid="kw_code")
o.append(c.html())
i_split, i_hit, i_best = c.find(".split()"), c.find("hit = ["), c.find("best = max")
o.append(c.lsp(1, i_split))
o.append(c.tag(1, i_split, "띄어쓰기로 잘라 낱말 목록", Q))
o.append(c.lsp(2, i_hit))
o.append(c.tag(2, i_hit, "파일 글에 그대로 든 낱말만", DOC))
o.append(c.lsp(3, i_best))
o.append(c.tag(3, i_best, "겹친 개수가 제일 큰 튜플", DOC))
o.append(lspot_off(4))
o.append(why("모델을 부르지 않아서 바로 끝나고, 누가 돌려도 같은 파일을 골라요", 4))
d.save("kw_code", o, "이번에는 모델에게 묻기 전에 맞는 파일을 먼저 찾아요. 가장 쉬운 찾기는 낱말 세기예요. 질문에서 물음표를 빼고 띄어쓰기로 잘라 낱말 목록을 만들어요. 파일마다 그 낱말 중 몇 개가 글에 들어 있는지 리스트 컴프리헨션으로 골라요. 개수, 파일 이름, 겹친 낱말을 튜플로 모으고, max로 개수가 가장 큰 튜플을 골라요. 튜플은 첫 칸부터 비교하니까 개수가 큰 쪽이 이겨요. 검색 엔진이 오래 써 온 방식을 아주 작게 만든 거예요.", part=("p4", "낱말로 찾기"))

o = d.page("kw_out", "4. 낱말로 찾기", "생일과 유모차는 찾고, 애기는 못 찾아요")
KWOUT = """질문: 생일인 달에 할인이 있나요?
가장 많이 겹친 파일: points.md (겹친 낱말 1개: ['달에'])

질문: 아기랑 가려는데 유모차 끌고 들어가도 돼요?
가장 많이 겹친 파일: seats.md (겹친 낱말 1개: ['유모차'])

질문: 애기 데리고 가도 되나요?
겹친 낱말이 있는 파일이 없어요."""
rows = [("cmd", "uv run src/keyword_search.py")] + [("you" if l.startswith("질문") else "out", l) for l in KWOUT.split("\n")]
t = Term(96, 200, 1728, rows, fs=36, lh=1.7, title="터미널", sid="kw_out")
o.append(t.html())
o.append(t.mark(1, 2, "points.md", DOC))
o.append(t.mark(1, 5, "seats.md", DOC))
o.append(t.ring(2, 2, "['달에']", ERR))
o.append(t.box(3, 8, "겹친 낱말이 있는 파일이 없어요.", ERR))
o.append(caption(200 + t.h + 50, "첫 질문은 \"달에\" 한 낱말로 겨우 맞혔어요. 생일이라는 말로 찾은 게 아니에요.", 4))
d.save("kw_out", o, "돌려 보면 첫 질문은 points.md를 찾았어요. 그런데 괄호 안의 겹친 낱말을 보면 달에 하나뿐이에요. 생일이라는 말로 찾은 게 아니라 운 좋게 달에라는 글자가 겹친 거예요. 두 번째 질문은 유모차가 겹쳐서 seats.md를 찾았어요. 세 번째 질문은 두 번째와 뜻이 거의 같은데 아무 파일도 못 찾았어요. 다음 두 장에서 왜 그런지 글자 단위로 봐요." + PYRUN)


def josa(w, a_="과", b_="와"):
    """과 after a final consonant, 와 after a vowel."""
    ch = w[-1]
    return a_ if 0xAC00 <= ord(ch) <= 0xD7A3 and (ord(ch) - 0xAC00) % 28 else b_


def kw_slide(sid, title, q, fname, para_needle):
    """The whole manual file on top, the question words as chips under it. A word found in the file gets a blue arrow
    up to it (the matched paragraph is the file's last line, so arrows cross only the card's bottom edge)."""
    o = d.page(sid, "4. 낱말로 찾기", title)
    words = q.replace("?", "").split()
    text = MANUAL[fname]
    c = Code(96, 200, 1728, text, title=fname, lang="md", fs=28, sid=sid)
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


o, c, li, cy, xs = kw_slide("kw_birthday", "\"생일인\"과 \"생일이\"는 글자가 달라서 안 겹쳐요", KWQ[0], "points.md", "생일")
for w_file in ("생일이", "할인해"):
    o.append(c.under(4, li, w_file, ERR))
o.append(tag(xs + 20, cy + 35, "생일인, 할인이는 매뉴얼에 생일이, 할인해로 적혀 있어요", ERR, 4, lead=False, w=1824 - xs - 20))
o.append(caption(cy + 170, "네 낱말 중 \"달에\" 하나만 \"달에는\"의 앞부분과 겹쳐서 points.md를 골랐어요.", 5))
d.save("kw_birthday", o, "첫 질문의 낱말 네 개를 points.md와 하나씩 맞춰 봤어요. 질문의 생일인은 매뉴얼에서 생일이로 적혀 있어요. 사람 눈에는 같은 말이지만 파이썬의 in은 글자가 똑같아야 찾아요. 할인이도 매뉴얼에는 할인해로 적혀 있어서 못 찾았어요. 한국어는 낱말 뒤에 조사와 어미가 붙어서 같은 뜻이 이렇게 여러 글자로 나와요. 남은 달에가 달에는의 앞부분과 겹쳐서 겨우 찾은 거예요. 손님이 매뉴얼과 똑같은 글자로 물어 준다는 보장은 없어요." + PYRUN)

o, c, li, cy, xs = kw_slide("kw_baby", "\"애기\"는 매뉴얼에 없는 글자라 아무 파일도 못 찾아요", KWQ[2], "seats.md", "유모차")
o.append(c.mark(3, li, "유모차", DIST))
o.append(c.tag(3, li, "애기와 뜻은 가까워요", DIST))
o.append(tag(xs + 20, cy + 35, "여섯 파일 어디에도 이 낱말들이 없어요", ERR, 4, lead=False))
o.append(caption(cy + 170, "글자 대신 뜻이 가까운지 재는 방법이 필요해요. RAG 2강의 임베딩이 그 일을 해요.", 5))
d.save("kw_baby", o, "세 번째 질문은 애기 데리고 가도 되나요예요. 애기는 아기를 편하게 부르는 말인데, 매뉴얼 여섯 파일 어디에도 애기라는 글자가 없어요. 데리고, 가도, 되나요도 마찬가지예요. 그래서 겹친 낱말이 0개이고 아무 파일도 못 골랐어요. 사람이라면 애기를 데려간다는 말에서 seats.md의 유모차 문단을 떠올려요. 뜻은 가깝지만 글자는 하나도 같지 않아요. 보라색으로 칠한 것처럼 뜻이 가까운 것을 이어 주려면 글자가 아니라 뜻을 숫자로 바꿔 비교해야 해요. 그게 다음 강의의 임베딩이에요." + PYRUN)

o = d.page("kw_paste", "4. 낱말로 찾기", f"찾은 파일 하나만 붙이면 {TOKN['one']}토큰으로 맞게 답해요")
t = Term(96, 200, 1728, [("cmd", "# points.md 하나만 <manual>에 넣어 묻기")] + block_rows(B04[0]), fs=32, lh=1.6, title="ask()로 보낸 결과", sid="kw_paste")
o.append(t.html())
o.append(t.mark(1, t.find("케이크 한 조각"), "케이크 한 조각을 20% 할인해 드려요", A))
o.append(t.box(1, t.find("[읽은 토큰"), f"[읽은 토큰 {TOKN['one']}]", lt(TOK)))
by = 200 + t.h + 70
SC = 1.4
for k, (lab, n, col) in enumerate((("그냥 묻기", TOKN["none"], ERR), ("통째로", TOKN["all"], A), ("찾아서 하나", TOKN["one"], A))):
    y = by + k * 112
    o.append(f'<div{DIM("bars") if k < 2 else ""}{WIPE(2 + (k == 2))} style="position:absolute;left:420px;top:{y}px;width:{n * SC:.0f}px;height:68px;border-radius:8px;background:{TOK if k == 2 else "#B8C3CF"}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 11}px;width:300px;font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(lab), fade(2 + (k == 2))))
    o.append(p(f"position:absolute;left:{420 + n * SC + 18:.0f}px;top:{y + 11}px;font-size:32px;font-weight:700;color:{col};white-space:nowrap",
               e(f"{n}토큰 · {'지어냄' if k == 0 else '맞음'}"), fade(2 + (k == 2))))
d.save("kw_paste", o, f"낱말 검색이 1등으로 고른 points.md 하나만 manual 태그에 넣어서 다시 물었어요. 답은 통째로 붙였을 때와 똑같이 맞아요. 읽은 토큰은 {TOKN['one']}이에요. 통째로 붙인 {TOKN['all']}의 오분의 일쯤이에요. 매뉴얼이 600개로 늘어도 질문에 맞는 파일 하나만 찾으면 이만큼만 읽으면 돼요. 문제는 찾기예요. 이번엔 달에라는 글자 덕분에 맞는 파일을 찾았지만, 애기 질문처럼 못 찾으면 붙일 게 없어요. 찾기를 글자 대신 뜻으로 하는 게 RAG예요." + RUNN)

# =====================================================================================================================
# part 5: RAG 큰 그림
# =====================================================================================================================
o = d.page("rag_big", "5. RAG 큰 그림", "RAG는 질문에 맞는 조각을 찾아 붙여서 답하게 해요")
o.append(p(f"position:absolute;left:96px;top:205px;font-size:28px;font-weight:700;color:{SUB}", "미리 한 번 해 두기", fade(1)))
TOPN = [("매뉴얼", DOC, "파일 여섯 개"), ("조각", DOC, "문단 18개"), ("숫자로", VEC, "임베딩"), ("벡터 저장소", DB, "pgvector")]
for k, (h, col, s) in enumerate(TOPN):
    x = 96 + k * 440
    o.append(nbox(x, 260, 360, 140, h, col, s, order=1, fs=32, mono=False, attrs=DELAY(k * 90)))
    if k < 3:
        o.append(arrow(x + 368, 330, x + 432, 330, col, 1, 5, 16))
o.append(p(f"position:absolute;left:96px;top:465px;font-size:28px;font-weight:700;color:{SUB}", "질문이 올 때마다", fade(2)))
BOT = [("질문", Q, "애기 데리고…"), ("숫자로", VEC, "같은 임베딩"), ("가까운 조각 찾기", DIST, "거리가 짧은 3개")]
for k, (h, col, s) in enumerate(BOT):
    x = 96 + k * 440
    o.append(nbox(x, 520, 360, 140, h, col, s, order=2, fs=30, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 368, 590, x + 432, 590, col, 2, 5, 16))
o.append(arrow(1452, 408, 1100, 512, DB, 2, 4, 16, dash=True))
BOT2 = [("붙이기", DOC, "<context> 안에"), ("모델", A, "ask()"), ("출처 달린 답", A, "seats.md")]
for k, (h, col, s) in enumerate(BOT2):
    x = 96 + k * 440
    o.append(nbox(x, 760, 360, 140, h, col, s, order=3, fs=30, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 368, 830, x + 432, 830, col, 3, 5, 16))
o.append(arrow(1012, 668, 380, 752, DIST, 3, 4, 16))
o.append(tag(1372, 590, "R · Retrieval, 찾기", DIST, 4))
o.append(p(f"position:absolute;left:96px;top:916px;width:360px;text-align:center;font-size:26px;font-weight:700;color:{DOC}", "A · Augmented, 붙이기", fade(4)))
o.append(p(f"position:absolute;left:536px;top:916px;width:800px;text-align:center;font-size:26px;font-weight:700;color:{A}", "G · Generation, 답하기", fade(4)))
d.save("rag_big", o, "RAG의 큰 그림이에요. 위 줄은 미리 한 번 해 두는 일이에요. 매뉴얼을 조각으로 나누고, 조각마다 뜻을 숫자 목록으로 바꿔서 벡터 저장소에 넣어 둬요. 아래 두 줄은 질문이 올 때마다 하는 일이에요. 질문도 같은 방법으로 숫자로 바꾸고, 저장소에서 질문과 거리가 가장 가까운 조각 몇 개를 찾아요. 찾은 조각을 프롬프트에 붙여 모델에게 보내면, 어느 조각을 보고 답했는지 출처까지 달아서 답해요. RAG는 Retrieval-Augmented Generation의 줄임말이고, 찾기, 붙이기, 답하기 세 단계를 뜻해요. 오늘 4파트의 낱말 검색이 찾기 칸을 아주 거칠게 해 본 거예요.", part=("p5", "RAG 큰 그림"))

o = d.page("rag_map", "5. RAG 큰 그림", "RAG 2강부터 8강까지 그림의 칸을 하나씩 만들어요")
rows_ = [["2강", "숫자로", "ollama.embed(), 코사인 유사도"], ["3강", "조각", "글자 수로 자르기, 문단으로 자르기, 꼬리표"], ["4강", "벡터 저장소, 찾기", "pgvector, <=>, ORDER BY와 LIMIT"],
         ["5강", "붙이기, 답하기", "<doc id>로 감싸기, 출처, 정해 둔 '없음' 답"], ["6강", "더 잘 찾기", "WHERE 거르기, 글자 검색과 섞기, 다시 순위 매기기"],
         ["7강", "재 보기", "평가셋으로 찾기와 답하기 점수 내기"], ["8강", "그래프 RAG", "Neo4j에 메뉴와 재료 관계 넣기"]]
rows_ = [[a, b, e(c_)] for a, b, c_ in rows_]
o.append(table(96, 200, 1728, [("강", 160), ("그림의 칸", 520), ("쓰는 것", 1048)], rows_, fs=28, rowh=88, colors={(0, 1): VEC, (1, 1): DOC, (2, 1): DB, (3, 1): A, (4, 1): DIST}, attrs=STAGGER(1, 80)))
o.append(caption(200 + table_h(rows_, 88) + 36, "끝나면 애기 질문에도 seats.md를 찾아 출처를 달고 답해요.", 2))
d.save("rag_map", o, "앞 장 그림의 칸을 이 과목에서 어떤 순서로 만드는지 정리했어요. 2강에서 글을 숫자로 바꾸는 임베딩을 하고, 숫자끼리 얼마나 가까운지 직접 계산해요. 3강에서 매뉴얼을 조각으로 나눠요. 4강에서 조각과 숫자를 Postgres의 pgvector에 넣고 SQL로 가까운 조각을 찾아요. 5강에서 찾은 조각을 붙여 출처를 단 답을 받아요. 6강과 7강은 더 잘 찾는 방법과 얼마나 잘 찾는지 재는 방법이에요. 8강은 메뉴와 재료처럼 관계가 있는 자료를 그래프로 다뤄요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "모델을 다시 학습시키는 방법과 무엇이 다른가요")
rows_ = [["새 사실을 넣는 곳", "모델 안의 숫자", "프롬프트에 전부", "프롬프트에 찾은 것만"],
         ["매뉴얼이 바뀌면", "다시 학습시켜요", "파일만 고쳐요", "바뀐 조각만 다시 저장해요"],
         ["어디서 봤는지", "알 수 없어요", "여러 파일이 섞여요", "조각 이름으로 출처를 달아요"],
         ["문서가 많으면", "학습 비용이 커요", "컨텍스트 창을 넘어요", "찾는 개수만큼만 읽어요"]]
o.append(table(96, 210, 1728, [("", 380), ("파인튜닝 (다시 학습)", 440), ("통째로 붙이기", 420), ("RAG", 488)], rows_, fs=28, rowh=118,
               colors={(0, 3): DOC, (1, 3): A, (2, 3): A, (3, 3): A, (3, 2): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 118) + 40, "말투나 형식을 바꾸는 일은 파인튜닝이, 자주 바뀌는 사실을 넣는 일은 RAG가 맞아요.", 2))
d.save("compare", o, "모델에게 우리 카페를 가르치는 방법은 RAG 말고도 있어요. 파인튜닝은 우리 매뉴얼로 모델을 더 학습시켜서 모델 안의 숫자를 바꾸는 방법이에요. 매뉴얼이 바뀔 때마다 다시 학습시켜야 하고, 답이 어느 문서에서 왔는지 알 수 없어요. 통째로 붙이기는 오늘 3파트에서 본 것처럼 문서가 적을 때만 돼요. RAG는 매뉴얼이 바뀌면 바뀐 조각만 다시 저장하면 되고, 붙인 조각의 이름으로 출처를 달 수 있어요. 대신 찾기가 틀리면 답도 틀려요. 그래서 이 과목의 절반은 잘 찾는 방법이에요. 이 과목에서 파인튜닝은 다루지 않아요.", part=("p6", "비교와 오류"))

E6 = O("145-06").split("\n")
o = d.page("e_import", "6. 비교와 오류", "파일 이름이 파이썬 모듈과 같으면 ImportError가 나요")
t = Term(96, 200, 1728, [("cmd", "uv run src/keyword.py")] + out_rows("\n".join(E6)), fs=19, title="터미널 · 파일 이름을 keyword.py로 지었을 때", sid="e_import")
o.append(t.html())
o.append(t.mark(1, t.find("from keyword import"), "from keyword import iskeyword", ERR))
o.append(t.tag(1, t.find("from keyword import"), "표준 keyword 대신 내 파일을 불러요", ERR, size=19))
o.append(t.box(2, t.find("consider renaming"), "consider renaming", ERR))
fx = Code(96, 200 + t.h + 28, 1728, "mv src/keyword.py src/keyword_search.py\nrm -rf src/__pycache__", title="고치기", lang="sh", fs=22, sid="e_import")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("e_import", o, "낱말 검색 파일을 처음에 keyword.py라고 지으면 이런 오류가 나요. common.py가 pathlib을 불러오고, pathlib이 collections를 거쳐 파이썬 표준 모듈 keyword를 찾아요. 그런데 파이썬은 실행한 파일이 있는 폴더, 곧 src를 먼저 보니까 표준 모듈 대신 내 keyword.py를 불러와요. 내 파일은 다시 common을 부르는데 common은 아직 다 읽히지 않았으니 load_manual이 없다고 해요. 메시지 끝의 consider renaming이 바로 이름을 바꾸라는 힌트예요. keyword_search.py처럼 겹치지 않는 이름으로 바꾸고 src 안의 __pycache__ 폴더를 지워요. 경로는 수업 준비 컴퓨터의 임시 폴더예요." + PYRUN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_cases", "7. 실제 상황", "회사에서도 같은 문제가 자주 나와요")
rows_ = [["사내 규정", "연차는 며칠 전에 내야 해요?", "규정 문서 수백 쪽, 해마다 바뀌어요"],
         ["제품 설명서", "E3 오류가 뜨면 어떻게 해요?", "모델마다 설명서가 따로 있어요"],
         ["고객 문의 기록", "지난달 비슷한 환불 문의에 뭐라고 답했어요?", "기록이 날마다 쌓여요"]]
o.append(table(96, 210, 1728, [("문서", 340), ("직원이나 손님의 질문", 760), ("통째로 못 붙이는 까닭", 628)], rows_, fs=30, rowh=150,
               colors={(0, 1): Q, (1, 1): Q, (2, 1): Q}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 150) + 50, "모두 모델이 학습한 적 없는 우리 회사 문서이고, 통째로 붙이기에는 많고 자주 바뀌어요.", 2))
d.save("x_cases", o, "우리 카페 매뉴얼과 같은 일이 회사에서 자주 생겨요. 사내 규정을 묻는 직원용 도우미는 규정 문서가 수백 쪽이고 해마다 바뀌어요. 제품 설명서 도우미는 제품 모델마다 설명서가 따로 있어서 질문한 제품의 설명서만 찾아야 해요. 상담원을 돕는 도구는 지난 문의 기록에서 비슷한 사례를 찾아 보여 줘요. 셋 다 모델이 학습한 적 없는 문서라 그냥 물으면 지어내고, 문서가 많아서 통째로 붙일 수도 없어요. 이 과목에서 만드는 방법이 셋 다에 그대로 쓰여요.", part=("p7", "실제 상황"))

o = d.page("x_choose", "7. 실제 상황", "문서 양과 바뀌는 횟수를 보고 방법을 골라요")
lt_ = [("문서가 몇 쪽이고 거의 안 바뀌어요", "통째로 붙이기", DOC), ("문서가 많거나 자주 바뀌어요", "RAG로 찾아 붙이기", A),
       ("정해진 낱말로만 찾아요 (주문 번호, 상품 코드)", "낱말 검색, SQL", DB), ("답의 말투나 형식을 바꾸고 싶어요", "프롬프트 고치기", Q)]
for k, (job, how, col) in enumerate(lt_):
    y = 220 + k * 150
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:1020px;flex:none;font-size:34px;font-weight:700;color:{INK};word-break:keep-all", e(job))
             + p(f"flex:1;font-size:34px;font-weight:700;color:{col}", e("→ " + how)) + '</div>')
o.append(caption(860, "우리 카페 매뉴얼 여섯 파일은 통째로도 되지만, 커질 것을 생각해서 RAG로 만들어요.", 2))
d.save("x_choose", o, "오늘 본 방법을 언제 쓰는지로 정리해요. 문서가 몇 쪽뿐이고 거의 바뀌지 않으면 통째로 붙이는 게 가장 간단하고 정확해요. 문서가 많거나 자주 바뀌면 RAG로 찾아서 붙여요. 주문 번호나 상품 코드처럼 글자가 똑같이 들어오는 값은 오늘의 낱말 검색이나 데이터베이스의 SQL이 더 잘 찾아요. 6강에서 낱말 검색과 뜻 검색을 섞는 방법도 배워요. 답의 말투나 형식이 문제라면 자료가 아니라 프롬프트를 고쳐요. 우리 매뉴얼은 지금은 작지만 메뉴와 규칙이 늘어날 것을 생각해서 RAG로 만들어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ImportError: cannot import name 'load_manual' from 'common' (consider renaming …)", "내 파일 이름이 표준 모듈(keyword 등)과 같아요", "keyword_search.py처럼 이름을 바꾸고 __pycache__ 지우기"],
           ["request (7740 tokens) exceeds the available context size (4096 tokens)", "붙인 글이 컨텍스트 창보다 길어요", "통째로 말고 필요한 문서만 찾아 붙이기"],
           ["ValueError: max() iterable argument is empty", "data 폴더가 src 옆에 없어서 매뉴얼을 0개 읽었어요", "src와 data를 llm-cafe 안에 나란히 두기"],
           ["그럴듯하지만 매뉴얼과 다른 답", "매뉴얼을 붙이지 않았어요", "프롬프트에 매뉴얼 넣기"],
           ["겹친 낱말이 있는 파일이 없어요", "질문과 매뉴얼의 글자가 달라요 (애기, 생일인)", "RAG 2강의 임베딩으로 뜻으로 찾기"]],
          "오늘 만난 오류와 이상한 결과를 모았어요. 위 세 줄은 실제 오류 메시지라 그대로 찾으면 돼요. 컨텍스트 오류는 Ollama 옵션으로 창을 키워서 넘길 수도 있지만, 메모리를 더 쓰고 느려져요. 셋째 줄은 낱말 검색에서 나요. 통째로 붙이기는 매뉴얼을 못 찾아도 오류 없이 빈 매뉴얼을 보내니 폴더 자리를 먼저 확인해요. 아래 두 줄은 오류는 아니지만 처음에 자주 만나는 결과예요.", fs=23, rowh=126, cols=(("메시지·증상", 660), ("원인", 500), ("해결", 568)))
d.recap([("우리 문서를 모델이 몰라요", "그냥 묻기", "ask(f\"…질문: {q}\")", ERR),
         ("문서가 몇 쪽뿐이에요", "통째로 붙이기", "\"\\n\\n\".join(manual.values())", DOC),
         ("읽는 토큰이 궁금해요", "prompt_eval_count", "response.prompt_eval_count", TOK),
         ("글자가 같은 파일 찾기", "낱말 세기", "[w for w in words if w in text]", Q),
         ("문서가 많고 자주 바뀌어요", "RAG", "찾기 → 붙이기 → 답하기", A)],
        "RAG 2강에서는 ollama.embed()로 글을 숫자 목록으로 바꾸고, 애기와 유모차가 얼마나 가까운지 직접 계산해요.",
        "오늘 한 것을 언제 쓰는지로 정리해요. 모델이 모르는 우리 문서는 그냥 물으면 지어내요. 문서가 몇 쪽뿐이면 통째로 붙여도 되고, 그때는 prompt_eval_count로 읽는 토큰을 꼭 확인해요. 글자가 똑같이 들어오는 값은 낱말 세기로도 찾아요. 문서가 많고 자주 바뀌면 RAG로 찾아서 붙여요. 다음 강의에서는 애기와 유모차처럼 글자가 달라도 뜻이 가까운 것을 숫자로 재 봐요.")
d.cheatsheet("왜 RAG인가",
             ("오늘 쓴 코드", DOC, [("load_manual()", "매뉴얼을 {파일 이름: 내용}으로"), ("ask(prompt)", "(답, 읽은 토큰 수)"), ("\"\\n\\n\".join(...)", "모든 파일을 한 글로"),
                                 ("<manual>…</manual>", "붙인 자료를 태그로 감싸기"), ("w in text", "글자가 똑같아야 찾아요"), ("max(scores)", "튜플의 첫 칸이 큰 것")]),
             ("낱말", A, [("지어낸 답", "모르는 사실을 그럴듯하게 (환각)"), ("통째로 붙이기", "모든 문서를 프롬프트에"), ("컨텍스트 창", "한 번에 읽는 토큰 수 (ollama ps로 확인)"),
                         ("낱말 검색", "질문과 같은 글자가 든 문서 찾기"), ("RAG", "찾기, 붙이기, 답하기"), ("파인튜닝", "모델을 다시 학습시키기")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 배운 낱말이에요. RAG 2강부터는 오른쪽의 찾기 칸을 낱말 대신 뜻으로 바꿔 가요.", kw=(330, 290))

PARTS = [("Lightbulb", Q, "들어가기", "hook", "map"), ("Chat", ERR, "그냥 묻기", "ask_code", "stroller"), ("Book", DOC, "통째로 붙이기", "manual", "overflow"),
         ("Search", Q, "낱말로 찾기", "kw_code", "kw_paste"), ("Link", A, "RAG 큰 그림", "rag_big", "rag_map"), ("Warning", ERR, "비교와 오류", "compare", "e_import"),
         ("Star", A, "실제 상황", "x_cases", "x_choose")]
WANT = ["cover", "toc", "hook", "birthday", "map", "ask_code", "stroller", "manual", "stuff_code", "stuff_out", "tokens", "overflow",
        "kw_code", "kw_out", "kw_birthday", "kw_baby", "kw_paste", "rag_big", "rag_map", "compare", "e_import", "x_cases", "x_choose", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 모델이 지어낸 영업시간과 생일 할인에서 시작해요. 2파트는 매뉴얼 없이 묻고, 3파트는 매뉴얼을 통째로 붙여요. 4파트는 낱말로 파일을 찾아 하나만 붙여요. 5파트에서 RAG의 큰 그림과 이 과목의 지도를 보고, 6파트는 파인튜닝과의 비교와 오류, 7파트는 회사에서 같은 문제가 나오는 곳이에요.")
