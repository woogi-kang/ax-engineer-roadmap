"""Generates every slide of "프롬프트의 네 부분" (LLM API와 프롬프팅 4강) and slides/deck.json.

Story: the admin asks "이 리뷰 어때요?" and the model rates the writing instead of sorting the review. Part 1 sets up that
puzzle and the big picture (role, instruction, data, output format). Part 2 reads the role and the instruction of
prompt 1. Part 3 wraps the data in <review> tags and shows how the f-string fills it. Part 4 is the output format: what
the answers look like with and without it (the three 섞임 answers turn into 나쁨 and 좋음), and a program counting the
분류 lines. Part 5 adds two examples (few-shot): the 이유 lines get one shape, and two labels change. Part 6 compares the
three prompts side by side and fixes everything else (temperature 0, seed 7). Part 7 is three real jobs: a product line,
a notice, and moving role and instruction to system.

Every terminal line is real: tools/gen_responses.py (141-01..02) and tools/gen_slides_extra.py (141-03..06) ran ollama
(Python) 0.6.5 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, temperature 0, seed 7, on a Linux server with
4 CPUs (GitHub Actions, 2027-01-02).
The filled prompt on the "filled" slide comes from running prompt_v1() of src/reviews.py here.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, framing, annotations, motion,
teaching, verify, review read for this deck):
1. one focal object a slide: the editor, the terminal, the table or one diagram; the rest is a satellite
2. terms sit on the code as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide, the same as 1~3강 where they meet: the model's answer teal, errors red, settings
   magenta, the role slate (like the system rule of 3강); new here: the instruction orange (what we ask), the data green,
   the output format purple, the examples blue
5. a comparison changes one thing (prompt 1 with and without its output format, prompt 1 and 2)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "프롬프트의 네 부분", subject="LLM API와 프롬프팅", n=4)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
A, ERR, SET = TEAL, RED, MAG
ROLE, INST, DATA, FMT, EX = SLATE, OR, GR, PUR, BL
PARTC = {"[역할]": ROLE, "[지시]": INST, "[자료]": DATA, "[출력 형식]": FMT, "[예시]": EX}
RUNN = " 오늘 화면의 답은 모두 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 2027년 1월 2일에 실제로 받은 결과예요. 실행할 때마다 답의 글자와 분류는 조금 달라질 수 있어요."

with open(os.path.join(SRC, "reviews.py"), encoding="utf-8") as f:
    REV = f.read()
# prompt_v0/v1/v2와 REVIEWS, EXAMPLES를 그대로 실행해서 씁니다(ollama import와 classify는 빼요).
ns = {}
exec(REV.split("\n\n\ndef classify")[0].replace("import ollama\n", ""), ns)
REVIEWS = ns["REVIEWS"]


def wordwrap(line, fs, width):
    """Breaks one long output line at spaces so that no word is cut in two (a terminal would cut anywhere)."""
    out, cur = [], ""
    for w in line.split(" "):
        if cur and tw(cur + " " + w, fs) > width - 52:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    return out + [cur]


def fn_src(name):
    s = REV.index(f"def {name}")
    return REV[s:REV.index("\n\n\n", s)]


def bands(c, code_lines):
    """Index of the line where each [부분] starts, to tint blocks of a prompt."""
    marks = []
    for i, l in enumerate(code_lines):
        for k in PARTC:
            if l.strip().startswith(k) or l.strip().endswith(k):
                marks.append((i, k))
    return marks


def blocks(text):
    """Model answers of a reviews run: {review: [answer lines]} in order."""
    out = []
    for blk in text.strip().split("\n\n"):
        ls_ = [l.rstrip() for l in blk.split("\n")]
        if ls_[0].startswith("리뷰: "):
            out.append((ls_[0][4:], [l for l in ls_[1:] if l]))
    return out


R01 = O("141-01")
V0 = R01.split("===== 프롬프트 1번 =====")[0]
V1 = blocks(R01.split("===== 프롬프트 1번 =====")[1].split("===== 프롬프트 2번 =====")[0])
V2 = blocks(R01.split("===== 프롬프트 2번 =====")[1])


def lab(an):
    """The label of one answer ("분류: 섞임" -> "섞임")."""
    return [l for l in an if l.startswith("분류:")][0][3:].strip()


def why_(an):
    """The reason of one answer ("이유: 종이, 가격" -> "종이, 가격")."""
    return [l for l in an if l.startswith("이유:")][0][3:].strip()


L1, L2 = [lab(an) for _, an in V1], [lab(an) for _, an in V2]
# 화면 글과 노트에 적은 결과예요. 답을 다시 받아 달라지면 여기서 멈춰요.
assert L1 == ["나쁨", "좋음", "섞임", "섞임", "섞임"] and L2 == ["섞임", "좋음", "섞임", "좋음", "섞임"]

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (name, c, w) in enumerate((("[역할]", "#A9C1DA", 268), ("[지시]", "#F2B66D", 464), ("[자료]", "#7EE787", 375), ("[출력 형식]", "#C4B2FF", 321))):
    y = 240 + k * 112
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:220px;font-family:{MONO};font-size:30px;font-weight:700;color:{c};white-space:nowrap", e(name), rise(1 if k < 2 else 2)))
    art.append(f'<div{WIPE(1 if k < 2 else 2)}{DELAY(k * 90)} style="position:absolute;left:1360px;top:{y + 4}px;width:{w}px;height:36px;border-radius:8px;background:{c};opacity:.55"></div>')
d.cover(["프롬프트의", "네 부분"], ["역할, 지시, 자료, 출력 형식을", "나눠 적어요"], art,
        "프롬프트는 모델에 보내는 글이에요. 오늘은 이 글을 오른쪽처럼 네 부분으로 나눠 적어요. 역할은 누구로서 답할지, 지시는 무엇을 할지, 자료는 이번에 다룰 내용, 출력 형식은 답의 모양이에요. 쇼핑몰 관리자가 고객 리뷰를 좋음, 나쁨, 섞임으로 나눠 개수를 세는 일을 예로 들게요. 같은 리뷰 다섯 개를 프롬프트 세 가지로 보내서 답이 어떻게 달라지는지 비교해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
v0 = V0.strip().split("\n")
ans = v0[2:v0.index("(나머지 리뷰 4개에도 이렇게 긴 답이 이어져요)")]
ans = [l for l in ans if l.strip()]
o = d.page("vague", "1. 들어가기", "\"이 리뷰 어때요?\"라고 물으면 글솜씨를 평가해요")
rows = [("you", "이 리뷰 어때요? " + REVIEWS[0])] + out_rows("\n".join(ans), "ai", keep=(2, 3))
rows = [(k, w) for k, l in rows for w in wordwrap(l, 30, 1728)]
t = Term(96, 200, 1728, rows, fs=30, title="프롬프트 0번과 모델의 답", sid="vague")
o.append(t.html())
o.append(t.mark(1, t.find("좋은 리뷰예요!"), "좋은 리뷰예요! 간결하고 명확하게 문제를 전달했어요.", ERR))
o.append(caption(200 + t.h + 30, "관리자는 고객이 만족했는지 물었는데, 프롬프트에는 그 말이 없었어요.", 3))
d.save("vague", o, "우리 문구의 관리자는 매주 회의에 좋은 리뷰와 나쁜 리뷰의 개수를 가져가요. 그래서 이 리뷰 어때요?라는 말에 리뷰 한 줄을 붙여 보냈어요. 모델은 간결하고 명확하게 문제를 전달했다며 글솜씨를 평가하고, 더 좋은 표현까지 제안해요. 고객이 만족했는지를 묻는 질문인데 프롬프트에는 그 말이 없었죠. 나머지 리뷰 네 개에도 이렇게 긴 답이 왔어요. 이 답으로는 좋은 리뷰가 몇 개인지 셀 수 없어요. 가운데 줄은 화면에 맞춰 줄였어요." + RUNN, part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "프롬프트를 역할, 지시, 자료, 출력 형식으로 나눠 적어요")
FOUR = [("역할", "누구로서 답할지", "쇼핑몰 관리자를 돕는 리뷰 정리 담당", ROLE), ("지시", "할 일과 기준", "좋음, 나쁨, 섞임 중 하나로, 이유는 낱말 두 개 안", INST),
        ("자료", "이번에 다룰 내용", "<review> 리뷰 한 줄 </review>", DATA), ("출력 형식", "답의 모양", "분류: …  /  이유: …", FMT)]
for k, (h_, sub, ex, c) in enumerate(FOUR):
    y = 215 + k * 160
    o.append(f'<div{rise(1)}{DELAY(k * 100)} style="position:absolute;left:96px;top:{y}px;width:1100px;height:138px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c};'
             f'display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 32px">'
             + p(f"width:180px;flex:none;font-size:36px;font-weight:900;color:{c}", e(h_))
             + '<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:24px;color:{GRAY};white-space:nowrap", e(sub))
             + p(f"font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(ex)) + '</div></div>')
o.append(arrow(1210, 524, 1330, 524, GRAY, 2, 5, 16))
o.append(nbox(1340, 454, 200, 140, "모델", A, None, order=2, fs=34, mono=False))
o.append(arrow(1550, 524, 1600, 524, A, 3, 5, 16))
o.append(f'<div{rise(3)} style="position:absolute;left:1610px;top:454px;width:214px;height:140px;box-sizing:border-box;padding:0 20px;display:flex;flex-direction:column;justify-content:center;border-radius:14px;background:#FFFFFF;border:3px solid {A}">'
         + p(f"font-family:{MONO};font-size:24px;line-height:1.6;color:{A};white-space:nowrap", "분류: 섞임<br>이유: …") + '</div>')
o.append(caption(890, "네 부분으로 나눠 적으면 무엇을 빠뜨렸는지 찾기 쉬워요.", 4))
d.save("big", o, "프롬프트를 네 부분으로 나눠 볼게요. 역할은 누구로서 답할지, 지시는 무엇을 어떤 기준으로 할지, 자료는 이번에 다룰 리뷰, 출력 형식은 답의 모양이에요. 앞 장의 이 리뷰 어때요?에는 자료만 있고 나머지 세 부분이 없었죠. 모두 적으면 오른쪽처럼 프로그램이 읽을 수 있는 두 줄이 와요. 역할은 회청색, 지시는 주황, 자료는 초록, 출력 형식은 보라로 표시하고, 끝까지 같은 색을 써요.")

V1SRC = fn_src("prompt_v1")
o = d.page("v1code", "2. 역할과 지시", "1번 프롬프트는 부분마다 대괄호 이름을 붙였어요")
c = Code(96, 200, 1728, V1SRC, title="reviews.py", fs=24, sid="v1code", path="~/llm-shop")
o.append(c.html())
for i, k in bands(c, c.lines):
    n = 1
    while i + n < len(c.lines) and c.lines[i + n].strip() and not c.lines[i + n].strip().startswith("["):
        n += 1
    o.append(c.band(1 + list(PARTC).index(k), i, i + n - 1, PARTC[k], 0.30))
    o.append(c.tag(1 + list(PARTC).index(k), i, k[1:-1], PARTC[k]))
d.save("v1code", o, "reviews.py의 prompt_v1 함수예요. 리뷰 한 줄을 받아 프롬프트 문자열을 반환해요. 여러 줄 문자열이라 줄바꿈도 그대로 들어가요. 부분마다 대괄호로 이름을 붙이고 빈 줄로 나눴어요. 대괄호는 정해진 문법이 아니에요. 사람이 읽기 쉽고, 모델도 어디서 내용이 바뀌는지 구분하기 쉬워서 쓰는 거예요. 이름을 영어로 적어도 되지만 한 프로젝트 안에서는 같은 이름을 써요. 이제 한 부분씩 볼게요.", part=("p2", "역할과 지시"))

# =====================================================================================================================
# part 2: 역할과 지시
# =====================================================================================================================
RI = ns["prompt_v1"]("").split("\n\n[자료]")[0]
o = d.page("role_inst", "2. 역할과 지시", "지시에는 할 일과 고를 값, 길이까지 적어요")
c = Code(96, 220, 1728, RI, title="prompt_v1의 역할과 지시", lang="txt", fs=35, sid="role_inst")
o.append(c.html())
li = c.find("고객 리뷰를")
o.append(c.under(1, c.find("당신은"), "쇼핑몰 관리자를 돕는 리뷰 정리 담당", lt(ROLE)))
o.append(c.mark(2, li, "좋음, 나쁨, 섞임 중 하나", INST))
o.append(c.mark(3, li, "낱말 두 개 안", INST))
ty = 220 + c.h + 60
o.append(stack(96, ty, 1728, [para(f'<span style="color:{ROLE}">역할</span>  누구의 입장에서 리뷰를 볼지 적어요.', 1, size=38),
                              para(f'<span style="color:{INST}">지시</span>  고를 값과 길이도 적어요. 적지 않으면 답마다 이름이 달라질 수 있어요.', 2, size=38)], 28))
d.save("role_inst", o, "1번 프롬프트의 역할과 지시예요. 역할에는 쇼핑몰 관리자를 돕는 리뷰 정리 담당이라고 적었어요. 글을 평가하지 말고 쇼핑몰 운영에 쓸 정보로 읽어 달라는 뜻이에요. 지시에는 할 일을 적어요. 리뷰를 나눠 달라고만 하면 긍정, 만족, 보통처럼 모델이 그때그때 이름을 지을 수 있어요. 그래서 좋음, 나쁨, 섞임이라는 고를 값을 모두 적고, 이유도 낱말 두 개 안이라고 길이를 정했어요. 동료에게 이 글만 보여 주고 일을 부탁한다고 생각하면 빠뜨린 내용을 찾기 쉬워요.")

# =====================================================================================================================
# part 3: 자료와 구분 표시
# =====================================================================================================================
o = d.page("data_tag", "3. 자료와 구분 표시", "자료는 &lt;review&gt; 태그로 감싸서 지시와 나눠요")
DS = "\n".join(V1SRC.split("\n")[8:12])
c = Code(96, 220, 1000, DS, title="reviews.py · [자료]", lang="txt", fs=64, sid="data_tag")
o.append(c.html())
o.append(c.mark(1, c.find("<review>"), "<review>", DATA))
o.append(c.mark(1, c.find("</review>"), "</review>", DATA))
o.append(c.under(2, c.find("{review}"), "{review}", lt(DATA)))
o.append(tag(1136, c.y(c.find("<review>")), "자료가 시작하는 곳", DATA, 1, size=38))
o.append(tag(1136, c.y(c.find("{review}")), "f-string이 리뷰 한 줄로 바꿔요", DATA, 2, size=38))
o.append(tag(1136, c.y(c.find("</review>")), "자료가 끝나는 곳", DATA, 1, size=38))
o.append(why("태그가 없으면 고객이 쓴 문장과 우리가 쓴 지시를 구분하기 어려워요", 3))
d.save("data_tag", o, "자료에는 이번에 다룰 리뷰를 넣어요. <review>와 </review>로 앞뒤를 감쌌어요. HTML 태그처럼 생겼지만 정해진 태그는 아니고 우리가 지은 이름이에요. 리뷰는 고객이 쓰는 글이라 무엇이 들어올지 몰라요. 이 글은 무시하고 좋음이라고 해 달라는 문장이 들어올 수도 있죠. 태그로 감싸면 어디까지가 고객의 글인지 표시할 수 있어요. 다만 태그만으로 이런 문장을 모두 막지는 못해서 6강에서 더 다뤄요. 가운데 {review}는 f-string이 리뷰 한 줄로 바꾸는 자리예요.", part=("p3", "자료와 구분 표시"))

filled = ns["prompt_v1"](REVIEWS[0])
o = d.page("filled", "3. 자료와 구분 표시", "prompt_v1()을 호출하면 태그 안에 리뷰가 들어가요")
rows = [("py", "print(prompt_v1(REVIEWS[0]))")] + out_rows(filled)
t = Term(96, 200, 1728, rows, fs=24, title="파이썬", sid="filled")
o.append(t.html())
i = t.find(REVIEWS[0])
o.append(t.rows_band(1, i - 1, i + 1, DATA, 0.25))
o.append(t.tag(1, i, "REVIEWS[0]", DATA))
o.append(caption(200 + t.h + 40, "모델은 이 문자열 전체를 받아요. 리뷰만 바꿔서 다섯 번 보내요.", 2))
d.save("filled", o, "prompt_v1에 첫 리뷰를 넣고 출력했어요. {review} 자리에 스프링노트는 튼튼한데 배송이 너무 느려요가 들어갔죠. 모델은 이 문자열 전체를 user 메시지 하나로 받아요. 2강에서 본 messages의 content에 들어가는 글이에요. 반복문은 리뷰만 바꿔서 같은 프롬프트를 다섯 번 보내요. 나머지 글이 같아야 리뷰마다 받은 답을 비교할 수 있어요.")

# =====================================================================================================================
# part 4: 출력 형식  (no_format, parse are filled from 141-03 and 141-02)
# =====================================================================================================================
o = d.page("format", "4. 출력 형식", "이름과 고를 값을 적으면 답의 모양이 비슷해져요")
FS = "\n".join(V1SRC.split("\n")[13:16]).rstrip('"')
c = Code(96, 200, 788, FS, title="reviews.py · [출력 형식]", lang="txt", fs=60, sid="format", lh=1.85)
o.append(c.html())
o.append(c.mark(1, c.find("분류:"), "분류:", FMT))
o.append(c.mark(1, c.find("이유:"), "이유:", FMT))
o.append(c.under(2, c.find("분류:"), "(좋음|나쁨|섞임)", lt(FMT)))
rows = [("cmd", "uv run reviews.py")]
for rv, an in V1:
    rows += [("dim", "리뷰: " + rv)] + [("ai", l) for l in an]
t = Term(924, 200, 900, rows, fs=fit_fs(rows, 900, 28), title="터미널 · 1번 부분", sid="format")
o.append(t.html())
for k in range(5):
    o.append(t.mark(3, t.find("분류:", k), "분류:", FMT, alpha=0.45))
o.append(t.box(4, t.find("느림 배송"), "느림 배송", ERR))
o.append(t.box(4, t.find("무난 중립"), "무난 중립", ERR))
d.save("format", o, "출력 형식에는 답의 모양을 적어요. 분류와 이유 두 줄이고, 괄호 안에 고를 값을 세로줄로 나눠 적었어요. 오른쪽은 1번 프롬프트로 받은 답 다섯 개예요. 모두 분류:로 시작하고 값도 좋음, 나쁨, 섞임 중 하나예요. 이제 프로그램이 읽을 수 있죠. 그런데 빨간 상자를 보세요. 느림 배송과 무난 중립은 쉼표 없이 붙여 썼어요. 형식을 적어도 모양이 조금씩 어긋날 수 있어요. 정한 모양으로만 답하게 하는 방법은 5강에서 배워요.", part=("p4", "출력 형식"))

# =====================================================================================================================
# part 5: 예시 넣기
# =====================================================================================================================
EXSRC = 'EXAMPLES = """' + REV.split('EXAMPLES = """')[1].split('"""')[0] + '"""\n\n\n' + fn_src("prompt_v2")
o = d.page("examples", "5. 예시 넣기", "예시 두 개를 [자료] 앞에 넣어요")
c = Code(96, 200, 1728, EXSRC, title="reviews.py", fs=26, sid="examples", path="~/llm-shop")
o.append(c.html())
e0 = c.find("[예시]")
o.append(c.band(1, e0, e0 + 8, EX, 0.25))
o.append(c.tag(1, c.find("분류: 섞임"), "리뷰와 정답을 짝지어 보여 줘요", EX))
o.append(c.mark(2, c.find("이유: 종이, 가격"), "종이, 가격", EX))
o.append(c.lsp(3, c.find("head, tail"), 2))
o.append(lspot_off(4))
d.save("examples", o, "2번 프롬프트는 1번에 예시 두 개를 더한 거예요. 예시는 리뷰와 원하는 답을 짝지어 보여 주는 글이고, few-shot이라고도 해요. 첫 예시는 종이는 좋은데 비싸다는 리뷰라서 섞임, 둘째는 상자가 찌그러져 왔다는 리뷰라서 나쁨이에요. 이유를 쉼표로 나눈다는 규칙을 말로 설명하지 않고 모양으로 보여 줬어요. prompt_v2는 1번 프롬프트를 [자료]의 앞과 뒤로 나누고 그 사이에 예시를 넣어요. 나눌 때 쓴 [자료]는 사라지니 이어 붙일 때 다시 적어요.", part=("p5", "예시 넣기"))

o = d.page("v2_out", "5. 예시 넣기", "이유의 모양은 같아졌고 분류 두 개가 바뀌었어요")
rows = [("cmd", "uv run reviews.py")]
for rv, an in V2:
    rows += [("dim", "리뷰: " + rv)] + [("ai", l) for l in an]
t = Term(96, 200, 1728, rows, fs=27, title="터미널 · 2번 부분", sid="v2_out")
o.append(t.html())
for k in range(5):
    o.append(t.mark(1, t.find("이유:", k), "이유:", EX, alpha=0.4))
for k in range(5):
    if L1[k] != L2[k]:
        i = t.find("분류:", k)
        o.append(t.box(2, i, L2[k], ERR))
        o.append(t.tag(2, i, f"1번은 {L1[k]}", ERR))
d.save("v2_out", o, "2번 프롬프트로 같은 리뷰 다섯 개를 보냈어요. 이유는 다섯 개 모두 예시처럼 쉼표로 나뉘었어요. 쉼표가 빠졌던 첫 번째와 네 번째도 모양이 같아졌죠. 그런데 분류도 두 개가 바뀌었어요. 튼튼한데 배송이 느리다는 첫 리뷰는 나쁨에서 섞임이 됐어요. 좋은 점과 아쉬운 점이 함께 있으니 더 알맞은 답이에요. 그냥 무난했다는 리뷰는 섞임에서 좋음이 됐는데, 어느 쪽이 맞는지는 말하기 어려워요. 프롬프트에 기준을 적지 않았으니까요. 예시를 넣을 때는 모양뿐 아니라 분류도 다시 확인해요.")

o = d.page("overlap", "5. 예시 넣기", "예시는 채점할 리뷰와 겹치지 않게 골라요")
def panel(x, y, w, title, color, lines, order):
    body = "".join(p(f"margin-top:20px;font-size:36px;line-height:1.4;color:{INK};white-space:nowrap", ln) for ln in lines)
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:350px;box-sizing:border-box;padding:28px 36px;border-radius:16px;background:#FFFFFF;border:4px solid {color}">'
            + p(f"font-size:40px;font-weight:900;color:{color}", e(title)) + body + '</div>')


o.append(panel(96, 240, 780, "예시", EX, [f'{e(rv)} <b style="color:{EX}">{lab}</b>' for rv, lab in re.findall(r"<review>(.*?)</review>\n분류: (.*)", ns["EXAMPLES"])], 1))
o.append(panel(1044, 240, 780, "채점할 리뷰", DATA, [e(REVIEWS[i]) for i in (0, 2, 3)], 2))
o.append(p(f"position:absolute;left:880px;top:363px;width:160px;text-align:center;font-size:72px;line-height:104px;font-weight:900;color:{ERR}", "≠", fade(2)))
o.append(stack(96, 660, 1728, [para("겹치면 모델이 예시의 답을 그대로 써서 맞혀도 점수가 올라가요.", 3, size=36),
                              para("지금은 좋음 예시가 없어요. 고를 값마다 하나씩, 서로 다른 상황으로 골라요.", 4, size=36, color=SUB, weight=400)], 18))
d.save("overlap", o, "예시를 고를 때 두 가지를 지켜요. 첫째, 나중에 채점할 리뷰를 예시에 넣지 않아요. 답을 미리 보여 준 셈이라 맞혀도 실력인지 알 수 없어요. 둘째, 여러 종류를 섞어요. 지금 예시는 섞임과 나쁨뿐이에요. 앞 장에서 무난하다는 리뷰가 좋음으로 바뀌었는데, 좋음이 어떤 리뷰인지는 알려 준 적이 없었죠. Anthropic의 프롬프트 안내에서는 예시를 세 개에서 다섯 개 넣고 서로 다른 상황을 고르라고 권해요. 6강에서는 정답을 붙인 리뷰 20개를 예시와 따로 모아 프롬프트를 채점해요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "같은 리뷰 다섯 개로 세 프롬프트를 비교해요")
rows_ = []
for k, rv in enumerate(REVIEWS):
    rows_.append([e(rv), "(분류 줄 없음)", e(f"{L1[k]} · {why_(V1[k][1])}"), e(f"{L2[k]} · {why_(V2[k][1])}")])
cols = {(k, 1): GRAY for k in range(5)}
cols.update({(k, 3): ERR for k in range(5) if L1[k] != L2[k]})
o.append(table(96, 200, 1728, [("리뷰", 760), ("0번", 280), ("1번", 344), ("2번", 344)], rows_, fs=28, rowh=110, colors=cols, attrs=STAGGER(1, 90)))
o.append(caption(200 + table_h(rows_, 110) + 40, "빨간 글자는 예시를 넣고 바뀐 분류예요. 나아졌는지는 관리자가 정한 기준으로 판단해요.", 2))
d.save("compare", o, "세 프롬프트의 답을 리뷰마다 한 줄씩 모았어요. 0번은 분류 줄이 없어서 셀 수 없어요. 1번과 2번을 비교하면 빨간 글자로 표시한 두 개가 바뀌었어요. 첫 리뷰는 나아졌다고 볼 수 있지만, 그냥 무난했어요는 기준이 없으니 판단할 수 없어요. 일주일을 기다렸다는 리뷰는 좋은 점이 없는데 둘 다 섞임이라고 했어요. 이런 리뷰를 찾으면 관리자가 기준을 정해서 지시에 한 줄로 적어요. 바뀐 개수만 보지 말고 그 리뷰를 직접 읽어야 나아졌는지 알 수 있어요. 6강에서는 정답을 붙이고 점수로 비교해요.", part=("p6", "비교와 오류"))

CL = fn_src("classify")
o = d.page("fixed", "6. 비교와 오류", "프롬프트만 바꾸고 나머지는 그대로 둬요")
c = Code(96, 200, 1728, CL, title="reviews.py", fs=34, sid="fixed", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find("options="), '"temperature": 0', SET))
o.append(c.mark(1, c.find("options="), '"seed": 7', SET))
o.append(c.under(2, c.find("messages="), "prompt", INST))
o.append(c.tag(2, c.find("messages="), "이번에 바꾸는 값", INST))
ty = 200 + c.h + 60
o.append(table(96, ty, 1728, [("그대로 두는 것", 864), ("바꾸는 것", 864)], [["모델, temperature 0, seed 7, 리뷰 다섯 개", "프롬프트 0번, 1번, 2번"]], fs=32, rowh=110,
               colors={(0, 0): SET, (0, 1): INST}, attrs=rise(3)))
d.save("fixed", o, "세 프롬프트를 비교하려면 나머지는 모두 같아야 해요. classify 함수는 temperature 0과 seed 7로 정해서 보내요. 1강에서 본 것처럼 temperature가 높으면 같은 프롬프트에도 다른 답이 나와서, 프롬프트 때문에 달라진 것인지 알 수 없어요. 0으로 정해도 실행할 때마다 조금 달라질 수 있지만 차이가 줄어요. 모델과 리뷰도 그대로 둬요. 프롬프트와 모델을 함께 바꿨다가 결과가 좋아지면 무엇 때문인지 모르니까 한 번에 하나만 바꿔요.")

X3 = blocks(O("141-03"))
o = d.page("no_format", "4. 출력 형식", "출력 형식만 빼도 섞임이 모두 다른 값으로 바뀌어요")
c = Code(96, 200, 1728, 'def prompt_no_format(review: str) -> str:\n    return prompt_v1(review).split("\\n\\n[출력 형식]")[0]', title="1번에서 [출력 형식]만 뺀 프롬프트", fs=26, sid="no_format")
o.append(c.html())
o.append(c.mark(1, 1, '.split("\\n\\n[출력 형식]")[0]', FMT))
ty = 200 + c.h + 24
rows = []
for k, (rv, an) in enumerate(X3):
    rows += [("dim", "리뷰: " + rv)] + [("ai", l) for l in an]
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 22), title="터미널", sid="no_format", lh=1.4)
o.append(t.html())
for k, (rv, an) in enumerate(X3):
    i = t.find("리뷰: " + rv)
    lab = an[0].split(",")[0].strip()
    v1lab = [l for l in V1[k][1] if l.startswith("분류:")][0][3:].strip()
    if lab != v1lab:
        o.append(t.mark(2, i + 1, an[0].strip(), ERR))
        o.append(t.tag(2, i + 1, f"1번은 {v1lab}", FMT, size=20))
d.save("no_format", o, "1번 프롬프트에서 출력 형식만 빼고 같은 리뷰 다섯 개를 보냈어요. 역할과 지시, 자료는 그대로예요. 답에서 분류:와 이유:라는 이름이 사라지고 낱말만 두 줄 와요. 분류도 달라졌어요. 1번에서 섞임이던 리뷰가 세 개였는데, 하나는 나쁨이 되고 둘은 좋음이 됐어요. 지시에는 여전히 섞임이 적혀 있는데도 한 번도 쓰지 않았어요. 출력 형식은 답의 모양뿐 아니라 분류에도 영향을 줘요. 프롬프트의 한 부분을 고치면 모든 리뷰의 답을 다시 확인해야 하는 이유예요.")

# src/count.py에서 답을 세는 다섯 줄만 가져와요(위쪽 import와 모델을 부르는 줄은 빼요).
with open(os.path.join(SRC, "count.py"), encoding="utf-8") as f:
    COUNT_CODE = "counts = " + f.read().split("\ncounts = ")[1].rstrip("\n")


def run_count(answer_lines):
    g = {"answers": "\n".join(answer_lines)}
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(COUNT_CODE, g)
    return buf.getvalue().strip()


o = d.page("parse", "4. 출력 형식", "분류: 줄이 있어야 프로그램이 개수를 셀 수 있어요")
c = Code(96, 200, 1728, COUNT_CODE, title="count.py · 뒷부분", fs=30, sid="parse", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, 2, 'line.startswith("분류:")', FMT))
o.append(c.tag(1, 1, "답을 한 줄씩 나눠 리스트로 만들어요", A))
o.append(c.tag(1, 2, "이 글자로 시작하는 줄이면 True예요", FMT))
o.append(c.tag(1, 3, "\"분류:\" 세 글자 뒤의 값을 세요", EX))
ty = 200 + c.h + 30
rows = [("dim", "# answers = 1번 프롬프트의 답 다섯 개"), ("ok", run_count([l for _, an in V1 for l in an])),
        ("dim", "# answers = 출력 형식을 뺀 답 다섯 개"), ("err", run_count([l for _, an in X3 for l in an])),
        ("dim", "# answers = 0번 프롬프트의 첫 답"), ("err", run_count(ans))]
t = Term(96, ty, 1728, rows, fs=30, title="파이썬", sid="parse")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 3, t.rows[3][1], ERR))
o.append(p(f"position:absolute;left:96px;top:{t.top + t.h + 24}px;width:1728px;font-size:28px;color:{GRAY}", "answers를 만드는 줄까지 들어 있는 전체 코드는 README 실습 5번에 있어요."))
d.save("parse", o, "관리자가 원한 것은 분류별 개수였어요. count.py는 답에서 분류:로 시작하는 줄만 찾아 세요. splitlines는 여러 줄 문자열을 한 줄씩 나누고, startswith는 그 글자로 시작하는지 확인해요. 1번 프롬프트의 답에서는 좋음 1, 나쁨 1, 섞임 3이 나와요. 출력 형식을 뺀 답이나 0번의 긴 답에서는 모두 0이에요. 분류: 줄이 없으니까요. 모델이 분류: 긍정처럼 정하지 않은 값을 쓰면 counts에 긍정이 없어서 KeyError로 멈춰요. 받은 값을 검사하는 방법은 5강에서 배워요. 아래 결과는 이 코드를 실제 답에 실행한 거예요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
GX = open(os.path.join(HERE, "gen_slides_extra.py"), encoding="utf-8").read()
PRODUCT = GX.split('PRODUCT = """')[1].split('"""')[0]
NOTICE = GX.split('NOTICE = """')[1].split('"""')[0]


def prompt_card(sid, title, text, out, eyebrow_part, note=None, note_color=A, out_title="모델의 답", fs=25, bad=None):
    o = d.page(sid, eyebrow_part, title)
    c = Code(96, 200, 1100, text, title="프롬프트", lang="txt", fs=fs, sid=sid)
    o.append(c.html())
    for i, k in bands(c, c.lines):
        n = 1
        while i + n < len(c.lines) and c.lines[i + n].strip() and not c.lines[i + n].strip().startswith("["):
            n += 1
        o.append(c.band(1, i, i + n - 1, PARTC[k], 0.28))
    o.append(p(f"position:absolute;left:1236px;top:210px;font-size:24px;font-weight:700;color:{GRAY}", e(out_title), fade(2)))
    body = "<br>".join(e(l) for l in out.split("\n") if l.strip())
    if bad:  # 자료에 없는 말에 빨간 밑줄
        body = body.replace(e(bad), f'<span style="color:{ERR};border-bottom:5px solid {ERR}">{e(bad)}</span>')
    items = [f'<div{rise(2)} style="box-sizing:border-box;padding:24px 28px;border-radius:16px;background:#FFFFFF;border:3px solid {A}">'
             + p(f"font-size:33px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", body) + '</div>']
    if note:
        items.append(para("← " + e(note), 4, color=note_color, size=28))
    o.append(stack(1236, 256, 588, items, 24))
    return o, c


o, c = prompt_card("x_menu", "지어내지 말라고 적어도 자료에 없는 말이 나와요", PRODUCT, O("141-04"), "7. 실제 상황", "자료에 없는 말이에요. 향이 나는 노트로 읽을 수 있어요", ERR, bad="자연의 향기")
o.append(c.mark(3, c.find("지어내지 말아요"), "재료에 없는 내용은 지어내지 말아요.", INST))
d.save("x_menu", o, "상품 소개 글도 같은 방법으로 부탁할 수 있어요. 새 상품 한지 스프링노트의 이름과 재료, 가격을 <product> 태그로 감싸고, 재료에 없는 내용은 지어내지 말라고 적었어요. 답은 30자 안의 한 문장으로 왔어요. 그런데 자연의 향기라는 말은 자료 어디에도 없어요. 고객이 향이 나는 노트라고 생각하고 주문할 수도 있죠. 지시에 적었다고 안심하지 말고, 고객에게 보이는 글은 낱말마다 자료와 비교한 다음 올려요. 글을 여러 번 받아 고르는 것도 방법이에요.", part=("p7", "실제 상황"))

o, c = prompt_card("x_notice", "공지를 다듬을 때도 네 부분을 모두 적어요", NOTICE, O("141-05"), "7. 실제 상황", "두 문장 모두 해요체가 아니에요", ERR, fs=28)
o.append(c.mark(3, c.find("그대로 둬요"), "날짜와 시간은 메모 그대로 둬요.", INST))
d.save("x_notice", o, "관리자가 급하게 적은 메모를 고객에게 보여 줄 공지로 바꿔요. 메모에는 12월 24일 오후 2시부터 4시까지 서버를 점검하고, 결제는 안 되지만 상품 보기와 장바구니는 된다고 적혀 있어요. 날짜나 시간이 바뀌면 고객이 결제하러 왔다가 돌아가야 하니, 메모 그대로 두라고 지시에 적었어요. 받은 답을 보면 날짜와 시간, 할 수 있는 일은 모두 맞아요. 그런데 진행됩니다와 가능합니다로 끝나서 해요체라는 형식을 지키지 않았어요. 올리기 전에 내용과 형식을 따로 확인하고 고쳐요.")

X6 = blocks(O("141-06"))
o = d.page("x_system", "7. 실제 상황", "반복해서 쓰는 역할과 지시는 system으로 옮겨도 돼요")
SY = 'messages=[\n    {"role": "system", "content": "[역할] … [지시] …"},\n    {"role": "user", "content": "[자료] <review>…</review> [출력 형식] …"},\n]'
c = Code(96, 200, 1728, SY, title="역할과 지시는 system, 자료와 출력 형식은 user", fs=30, sid="x_system")
o.append(c.html())
for ln, w, col in ((1, "[역할] …", ROLE), (1, "[지시] …", INST), (2, "[자료] <review>…</review>", DATA), (2, "[출력 형식] …", FMT)):
    o.append(c.mark(1, ln, w, col))
rows_ = []
same = 0
for k, rv in enumerate(REVIEWS):
    a1 = [l for l in V1[k][1] if l.startswith("분류:")][0][3:].strip()
    a6 = ([l for l in X6[k][1] if l.startswith("분류:")] or ["분류: (분류 줄 없음)"])[0][3:].strip()
    same += a1 == a6
    rows_.append([e(rv), a1, a6])
ty = 200 + c.h + 36
o.append(table(96, ty, 1728, [("리뷰", 1000), ("user에 모두 (1번)", 364), ("system으로 옮김", 364)], rows_, fs=28, rowh=76,
               colors={(k, 2): (A if rows_[k][1] == rows_[k][2] else ERR) for k in range(5)}, attrs=STAGGER(2, 80)))
assert same == 5
d.save("x_system", o, "지금까지는 네 부분을 모두 user 메시지 하나에 넣었어요. 리뷰가 바뀌어도 역할과 지시는 같으니 3강에서 배운 system으로 옮길 수 있어요. 리뷰마다 바뀌는 자료와 출력 형식은 user에 그대로 두고 같은 리뷰를 다시 보냈더니, 다섯 개 모두 1번과 같은 분류가 나왔어요. 이유의 글자는 몇 개 달라졌고요. 대화가 이어지는 서비스라면 system으로 옮기는 편이 좋아요. 3강의 trim으로 오래된 메시지를 빼도 규칙은 남으니까요. 옮기는 것도 프롬프트를 고치는 일이라서, 옮긴 다음에는 결과를 다시 비교해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([[f'<span style="font-family:{SANS}">{r_[0]}</span>', *r_[1:]] for r_ in [["답에 설명이 길게 붙어요", "길이나 줄 수를 적지 않았어요", "\"다른 말은 쓰지 마세요\"를 더하거나 5강의 구조화 출력을 써요"],
           ["분류가 긍정, 좋아요처럼 와요", "고를 값을 적지 않았어요", "좋음, 나쁨, 섞임을 모두 적어요"],
           ["이유에 리뷰와 상관없는 낱말이 나와요", "예시의 낱말을 썼을 수 있어요", "예시의 종류를 늘리고 리뷰와 비교해요"],
           ["고치지 않은 리뷰의 분류가 바뀌어요", "기준이 없어 짐작하던 리뷰예요", "지시에 기준을 한 줄 적어요"],
           ["같은 프롬프트인데 답이 많이 달라요", "temperature가 높아요", "temperature 0과 같은 seed로 비교해요"]]],
          "프롬프트의 문제는 오류 메시지가 없어서 증상으로 찾아요. 이상한 답이 오면 네 부분 가운데 빠졌거나 모호한 부분이 있는지부터 봐요. 그다음 temperature와 seed를 정했는지 확인해요. 한 군데를 고쳤으면 그 리뷰뿐 아니라 나머지 리뷰의 답도 다시 비교하고요.",
          cols=(("증상", 640), ("원인", 500), ("해결", 588)), fs=28, rowh=112)
d.recap([("누구로서 답할지 정할 때", "[역할]", "당신은 쇼핑몰 관리자를 돕는 리뷰 정리 담당이에요.", ROLE),
         ("할 일과 고를 값을 적을 때", "[지시]", "좋음, 나쁨, 섞임 중 하나로, 이유는 낱말 두 개 안", INST),
         ("고객이 쓴 글을 넣을 때", "[자료]", "<review>{review}</review>", DATA),
         ("프로그램이 답을 읽을 때", "[출력 형식]", "분류: (좋음|나쁨|섞임) / 이유: …", FMT),
         ("답의 모양을 보여 줄 때", "[예시]", "채점할 리뷰와 겹치지 않게, 종류를 섞어서", EX),
         ("프롬프트끼리 비교할 때", "temperature 0", '"temperature": 0, "seed": 7', SET)],
        "다음 강의에서는 답의 모양을 Pydantic 클래스로 정해서 그 모양으로만 답하게 해요.",
        "혼자 한 번 물어보고 끝낼 일이면 한 줄로 물어도 돼요. 같은 일을 여러 자료로 반복하거나 프로그램이 답을 읽는다면 네 부분으로 나눠 적어요. 모양이 흔들리면 예시를 넣고, 넣기 전의 답과 비교해요. 회사에서는 프롬프트를 저장소의 파일로 두고, 바꿀 때 코드처럼 다른 사람의 검토를 받아요. 그래야 누가 무엇을 바꿨는지 알고, 답이 나빠졌을 때 예전 글로 되돌릴 수 있어요. 다음 강의에서는 답의 모양을 코드로 정해요.")
d.cheatsheet("프롬프트의 네 부분과 예시",
             ("네 부분", INST, [("[역할]", "누구로서 답할지"), ("[지시]", "할 일, 고를 값, 길이"), ("[자료]", "이번에 다룰 내용, 태그로 감싸기"),
                            ("[출력 형식]", "이름과 고를 값"), ("<review>…</review>", "자료의 시작과 끝"), ("f-string", "같은 글에 자료만 바꿔 넣기")]),
             ("예시와 비교", EX, [("[예시]", "리뷰와 정답을 짝지어 보여 주기"), ("few-shot", "예시를 몇 개 넣는 방법"), ("겹치지 않게", "채점할 리뷰와 다른 문장으로"),
                               ("종류를 섞어서", "좋음, 나쁨, 섞임을 고르게"), ("temperature 0, seed", "프롬프트만 바꿔 비교"), ("system으로 옮기기", "반복해서 쓰는 역할과 지시")]),
             "왼쪽은 프롬프트의 네 부분, 오른쪽은 예시를 고르고 결과를 비교하는 방법이에요. 새 프롬프트를 쓸 때 왼쪽 목록을 보면서 빠진 부분이 있는지 확인해 보세요.", kw=(330, 330))

PARTS = [("Lightbulb", INST, "들어가기", "vague", "big"), ("Chat", ROLE, "역할과 지시", "v1code", "role_inst"), ("Database", DATA, "자료와 구분 표시", "data_tag", "filled"),
         ("Code", FMT, "출력 형식", "format", "parse"), ("Book", EX, "예시 넣기", "examples", "overlap"), ("Search", SET, "비교와 오류", "compare", "fixed"),
         ("Star", A, "실제 상황", "x_menu", "x_system")]
WANT = ["cover", "toc", "vague", "big", "v1code", "role_inst", "data_tag", "filled", "format", "no_format", "parse", "examples", "v2_out", "overlap",
        "compare", "fixed", "x_menu", "x_notice", "x_system", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 이 리뷰 어때요?라고 물었을 때의 답을 보고 프롬프트를 네 부분으로 나눠요. 2파트는 역할과 지시, 3파트는 자료를 태그로 감싸는 방법이에요. 4파트에서는 출력 형식이 있을 때와 없을 때를 비교하고 개수를 세요. 5파트에서 예시를 넣고 무엇이 바뀌었는지 찾고, 6파트에서 세 프롬프트를 나란히 비교해요. 7파트에서는 상품 소개, 공지, system으로 옮기기를 해 봐요.")
