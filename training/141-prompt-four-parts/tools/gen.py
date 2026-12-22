"""Generates every slide of "프롬프트 네 칸" (LLM API와 프롬프팅 4강) and slides/deck.json.

Story: the owner asks "이 리뷰 어때요?" and the model praises the writing instead of sorting the review. Part 1 sets up
that puzzle and the big picture (role, instruction, data, output format). Part 2 reads the role and the instruction of
prompt 1. Part 3 wraps the data in <review> tags and shows how the f-string fills it. Part 4 is the output format: what
the answers look like with and without it, and a program counting the 분류 lines. Part 5 adds two examples (few-shot)
and catches the model copying '가격' from them. Part 6 compares the three prompts side by side and fixes everything else
(temperature 0, seed 7). Part 7 is three real jobs: a menu line, a notice, and moving role and instruction to system.

Every terminal line is real: tools/gen_responses.py (README answers, 141-01..02) and tools/gen_slides_extra.py
(141-03..06) ran ollama (Python) 0.6.5 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, temperature 0, seed 7.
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

d = Deck(sys.argv[1], "프롬프트 네 칸", subject="LLM API와 프롬프팅", n=4)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
A, ERR, SET = TEAL, RED, MAG
ROLE, INST, DATA, FMT, EX = SLATE, OR, GR, PUR, BL
PARTC = {"[역할]": ROLE, "[지시]": INST, "[자료]": DATA, "[출력 형식]": FMT, "[예시]": EX}
RUNN = " 출력은 ollama 파이썬 패키지 0.6.5와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요."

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
    """Index of the line where each [칸] starts, to tint blocks of a prompt."""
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

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (name, c, w) in enumerate((("[역할]", "#A9C1DA", 268), ("[지시]", "#F2B66D", 464), ("[자료]", "#7EE787", 375), ("[출력 형식]", "#C4B2FF", 321))):
    y = 240 + k * 112
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:220px;font-family:{MONO};font-size:30px;font-weight:700;color:{c};white-space:nowrap", e(name), rise(1 if k < 2 else 2)))
    art.append(f'<div{WIPE(1 if k < 2 else 2)}{DELAY(k * 90)} style="position:absolute;left:1360px;top:{y + 4}px;width:{w}px;height:36px;border-radius:8px;background:{c};opacity:.55"></div>')
d.cover(["프롬프트", "네 칸"], ["역할, 지시, 자료, 출력 형식을", "나눠 적어요"], art,
        "오늘은 프롬프트, 그러니까 모델에게 보내는 글을 잘 쓰는 방법이에요. 오른쪽처럼 네 칸으로 나눠 적어요. 누구로서 답할지인 역할, 무엇을 할지인 지시, 이번에 다룰 자료, 답의 모양인 출력 형식이에요. 카페 사장님이 손님 리뷰를 좋음, 나쁨, 섞임으로 나누고 싶어 하는 일을 예제로 써요. 같은 리뷰 다섯 개를 프롬프트 세 벌로 돌려 결과를 비교해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
v0 = V0.strip().split("\n")
ans = v0[2:v0.index("(나머지 리뷰 4개에도 이렇게 긴 답이 이어져요)")]
ans = [l for l in ans if l.strip()]
o = d.page("vague", "1. 들어가기", "\"이 리뷰 어때요?\"라고 물으면 글솜씨를 칭찬해요")
rows = [("you", "이 리뷰 어때요? " + REVIEWS[0])] + out_rows("\n".join(ans), "ai", keep=(6, 2))
rows = [(k, w) for k, l in rows for w in wordwrap(l, 30, 1728)]
t = Term(96, 200, 1728, rows, fs=30, title="프롬프트 0번과 모델의 답", sid="vague")
o.append(t.html())
o.append(t.mark(1, t.find("간단하고 직설적"), "간단하고 직설적이지만, 효과적으로 정보를 전달하고 있어요!", ERR))
o.append(t.mark(2, t.find("결론"), "매우 좋습니다!", ERR))
o.append(caption(200 + t.h + 40, "사장님이 알고 싶었던 것은 좋은 리뷰인지 나쁜 리뷰인지였어요. 프롬프트에는 그 말이 없었어요.", 3))
d.save("vague", o, "카페 사장님이 리뷰를 정리하려고 이 리뷰 어때요?라고 리뷰 한 줄을 붙여 보냈어요. 모델은 리뷰가 간단하고 직설적이라며 글솜씨를 평가하고, 더 좋은 표현까지 제안해요. 마지막엔 매우 좋습니다라고 해요. 틀린 답은 아니에요. 무엇을 해 달라는지 말하지 않았으니 모델이 짐작한 거예요. 가운데 줄은 줄였어요. 실제 답은 스무 줄이 넘고, 나머지 리뷰 네 개에도 이렇게 긴 답이 나왔어요. 이 답으로는 좋은 리뷰가 몇 개인지 셀 수가 없어요." + RUNN, part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "프롬프트를 역할, 지시, 자료, 출력 형식 네 칸으로 나눠요")
FOUR = [("역할", "누구로서 답할지", "카페 사장님을 돕는 리뷰 정리 담당", ROLE), ("지시", "할 일과 기준", "좋음, 나쁨, 섞임 중 하나로, 까닭은 낱말 두 개 안", INST),
        ("자료", "이번에 다룰 내용", "<review> 리뷰 한 줄 </review>", DATA), ("출력 형식", "답의 모양", "분류: …  /  까닭: …", FMT)]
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
         + p(f"font-family:{MONO};font-size:24px;line-height:1.6;color:{A};white-space:nowrap", "분류: 섞임<br>까닭: …") + '</div>')
o.append(caption(890, "모델은 프롬프트에 적힌 것만 알아요. 칸을 나누면 빠뜨린 것이 눈에 보여요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 프롬프트를 네 칸으로 나눠 적어요. 역할은 누구로서 답할지, 지시는 무엇을 어떤 기준으로 할지, 자료는 이번에 다룰 리뷰, 출력 형식은 답의 모양이에요. 앞 장의 이 리뷰 어때요?에는 자료만 있고 나머지 세 칸이 비어 있었어요. 네 칸을 다 채우면 모델이 오른쪽처럼 프로그램이 읽을 수 있는 두 줄로 답해요. 칸마다 색을 정했어요. 역할 회청색, 지시 주황, 자료 초록, 출력 형식 보라는 오늘 모든 장에서 같아요.")

V1SRC = fn_src("prompt_v1")
o = d.page("v1code", "2. 역할과 지시", "1번 프롬프트는 칸마다 대괄호 이름을 붙였어요")
c = Code(96, 200, 1728, V1SRC, title="reviews.py", fs=24, sid="v1code", path="~/llm-cafe")
o.append(c.html())
for i, k in bands(c, c.lines):
    n = 1
    while i + n < len(c.lines) and c.lines[i + n].strip() and not c.lines[i + n].strip().startswith("["):
        n += 1
    o.append(c.band(1 + list(PARTC).index(k), i, i + n - 1, PARTC[k], 0.30))
    o.append(c.tag(1 + list(PARTC).index(k), i, k[1:-1], PARTC[k]))
d.save("v1code", o, "src/reviews.py의 prompt_v1 함수예요. 리뷰 한 줄을 받아 프롬프트 글자를 돌려줘요. 여러 줄 문자열이라 줄바꿈이 그대로 들어가요. 칸마다 대괄호로 이름을 붙이고 빈 줄로 나눴어요. 모델이 대괄호 이름을 특별하게 아는 건 아니에요. 사람이 읽기 좋고, 모델도 칸이 바뀌는 곳을 알아보기 쉬워요. 칸 이름은 [Role]처럼 영어로 써도 되고, 한 프로젝트 안에서 같은 이름을 계속 쓰면 돼요. 이 파트부터 칸 하나씩 봐요.", part=("p2", "역할과 지시"))

# =====================================================================================================================
# part 2: 역할과 지시
# =====================================================================================================================
RI = ns["prompt_v1"]("").split("\n\n[자료]")[0]
o = d.page("role_inst", "2. 역할과 지시", "지시에는 할 일, 고를 값, 길이까지 적어요")
c = Code(96, 220, 1728, RI, title="prompt_v1의 앞 두 칸", lang="txt", fs=35, sid="role_inst")
o.append(c.html())
li = c.find("손님 리뷰를")
o.append(c.under(1, c.find("당신은"), "카페 사장님을 돕는 리뷰 정리 담당", lt(ROLE)))
o.append(c.mark(2, li, "좋음, 나쁨, 섞임 중 하나", INST))
o.append(c.mark(3, li, "낱말 두 개 안", INST))
ty = 220 + c.h + 60
o.append(stack(96, ty, 1728, [para(f'<span style="color:{ROLE}">역할</span>  누구의 눈으로 볼지 정해요. 사장님에게 쓸모 있는 것을 보게 돼요.', 1, size=38),
                              para(f'<span style="color:{INST}">지시</span>  할 일만이 아니라 고를 값과 길이를 적어요. 적지 않은 것은 모델이 짐작해요.', 2, size=38)], 28))
d.save("role_inst", o, "1번 프롬프트의 앞 두 칸이에요. 역할은 카페 사장님을 돕는 리뷰 정리 담당이에요. 리뷰를 글로 평가하지 말고 가게 운영에 쓸 정보로 보라는 뜻이 담겨요. 지시는 할 일을 적는 칸이에요. 나누라는 말만 쓰면 긍정, 부정, 중립처럼 모델이 고른 낱말이 와요. 그래서 좋음, 나쁨, 섞임이라는 고를 값을 적었어요. 까닭도 낱말 두 개 안이라고 길이를 정했어요. 0번 프롬프트가 칭찬을 늘어놓은 까닭은 이 두 칸이 없어서였어요.")

# =====================================================================================================================
# part 3: 자료와 구분 표시
# =====================================================================================================================
o = d.page("data_tag", "3. 자료와 구분 표시", "자료는 &lt;review&gt; 태그로 감싸서 지시와 나눠요")
DS = "\n".join(V1SRC.split("\n")[8:12])
c = Code(96, 220, 1000, DS, title="reviews.py · [자료] 칸", lang="txt", fs=64, sid="data_tag")
o.append(c.html())
o.append(c.mark(1, c.find("<review>"), "<review>", DATA))
o.append(c.mark(1, c.find("</review>"), "</review>", DATA))
o.append(c.under(2, c.find("{review}"), "{review}", lt(DATA)))
o.append(tag(1136, c.y(c.find("<review>")), "자료가 시작하는 곳", DATA, 1, size=38))
o.append(tag(1136, c.y(c.find("{review}")), "f-string이 리뷰 한 줄로 바꿔요", DATA, 2, size=38))
o.append(tag(1136, c.y(c.find("</review>")), "자료가 끝나는 곳", DATA, 1, size=38))
o.append(why("태그가 없으면 리뷰 안의 문장과 우리가 쓴 지시의 경계가 흐려져요", 3))
d.save("data_tag", o, "자료 칸은 이번에 다룰 리뷰를 넣는 곳이에요. <review>와 </review>로 앞뒤를 감쌌어요. HTML 태그처럼 생겼지만 모델이 아는 정해진 태그는 아니고, 우리가 지은 이름이에요. 리뷰가 여러 줄이거나 리뷰 안에 지시처럼 보이는 문장이 있어도, 태그 안은 손님이 쓴 자료라는 것을 모델에게 알려 줘요. 6강에서 리뷰 안에 숨은 지시를 다룰 때 이 태그가 첫 장치가 돼요. 가운데 {review}는 파이썬 프로그래밍 2강의 f-string 자리예요.", part=("p3", "자료와 구분 표시"))

filled = ns["prompt_v1"](REVIEWS[0])
o = d.page("filled", "3. 자료와 구분 표시", "prompt_v1()을 부르면 리뷰가 태그 안에 들어간 글자가 돼요")
rows = [("py", "print(prompt_v1(REVIEWS[0]))")] + out_rows(filled)
t = Term(96, 200, 1728, rows, fs=24, title="파이썬", sid="filled")
o.append(t.html())
i = t.find(REVIEWS[0])
o.append(t.rows_band(1, i - 1, i + 1, DATA, 0.25))
o.append(t.tag(1, i, "REVIEWS[0]", DATA))
o.append(caption(200 + t.h + 40, "모델이 받는 것은 이 글자 전체예요. 리뷰만 바꿔 같은 틀로 다섯 번 보내요.", 2))
d.save("filled", o, "prompt_v1에 첫 리뷰를 넣어 찍어 봤어요. 함수 안의 {review} 자리에 라떼는 고소한데 자리가 너무 좁아요가 들어갔어요. 모델은 이 글자 전체를 user 말 하나로 받아요. 2강의 messages에서 content에 이 글자가 들어가는 거예요. 반복문은 리뷰만 바꿔서 같은 틀로 다섯 번 보내요. 틀이 같아야 리뷰마다 답을 비교할 수 있어요. 이 화면은 src/reviews.py의 prompt_v1을 실제로 실행해 찍은 글자예요.")

# =====================================================================================================================
# part 4: 출력 형식  (no_format, parse are filled from 141-03 and 141-02)
# =====================================================================================================================
o = d.page("format", "4. 출력 형식", "출력 형식에 칸 이름과 고를 값을 적으면 답 모양이 같아져요")
FS = "\n".join(V1SRC.split("\n")[13:16]).rstrip('"')
c = Code(96, 200, 788, FS, title="reviews.py · [출력 형식] 칸", lang="txt", fs=60, sid="format", lh=1.85)
o.append(c.html())
o.append(c.mark(1, c.find("분류:"), "분류:", FMT))
o.append(c.mark(1, c.find("까닭:"), "까닭:", FMT))
o.append(c.under(2, c.find("분류:"), "(좋음|나쁨|섞임)", lt(FMT)))
rows = [("cmd", "uv run reviews.py")]
for rv, an in V1:
    rows += [("dim", "리뷰: " + rv)] + [("ai", l) for l in an]
t = Term(924, 200, 900, rows, fs=fit_fs(rows, 900, 28), title="터미널 · 1번 부분", sid="format")
o.append(t.html())
for k in range(5):
    o.append(t.mark(3, t.find("분류:", k), "분류:", FMT, alpha=0.45))
o.append(t.box(4, t.find("무난 중립"), "무난 중립", ERR))
d.save("format", o, "출력 형식 칸에는 답의 모양을 적어요. 분류:와 까닭: 두 줄이고, 괄호 안에 고를 값을 세로줄로 나눠 적었어요. 오른쪽이 1번 프롬프트로 리뷰 다섯 개를 돌린 결과예요. 다섯 개 모두 분류: 줄로 시작하고 값도 좋음, 나쁨, 섞임 중 하나예요. 다만 네 번째 리뷰의 까닭은 쉼표 없이 무난 중립이라고 붙여 썼어요. 형식을 적어도 모델이 가끔 흔들린다는 뜻이에요. 반드시 지키게 하는 방법은 5강에서 배워요. 터미널에는 1번 부분만 옮겼어요." + RUNN, part=("p4", "출력 형식"))

# =====================================================================================================================
# part 5: 예시 넣기
# =====================================================================================================================
EXSRC = 'EXAMPLES = """' + REV.split('EXAMPLES = """')[1].split('"""')[0] + '"""\n\n\n' + fn_src("prompt_v2")
o = d.page("examples", "5. 예시 넣기", "예시 두 개를 [자료] 칸 앞에 끼워 넣어요")
c = Code(96, 200, 1728, EXSRC, title="reviews.py", fs=26, sid="examples", path="~/llm-cafe")
o.append(c.html())
e0 = c.find("[예시]")
o.append(c.band(1, e0, e0 + 8, EX, 0.25))
o.append(c.tag(1, c.find("분류: 섞임"), "답의 모양을 그대로 보여 줘요", EX))
o.append(c.mark(2, c.find("까닭: 맛, 가격"), "맛, 가격", EX))
o.append(c.lsp(3, c.find("head, tail"), 2))
o.append(lspot_off(4))
d.save("examples", o, "2번 프롬프트는 1번에 예시 두 개를 더했어요. 예시는 리뷰와 그 리뷰의 정답을 같이 보여 주는 거예요. few-shot이라고도 불러요. 첫 예시는 맛있는데 비싼 커피라 섞임, 까닭은 맛, 가격이에요. 둘째는 의자가 불편한 리뷰라 나쁨이에요. 까닭을 쉼표로 나누는 모양을 말로 설명하지 않고 보여 줘요. 섞임의 기준을 알려 주려고 예시를 넣기도 하는데, 기준까지 맞춰지는지는 결과를 봐야 알아요. prompt_v2는 1번 프롬프트 글자를 [자료]에서 둘로 나누고 그 사이에 예시를 끼워 넣어요. 파이썬 프로그래밍 2강의 split과 꺼내 담기예요.", part=("p5", "예시 넣기"))

o = d.page("v2_out", "5. 예시 넣기", "까닭 모양은 고르게 됐지만 리뷰에 없는 '가격'을 베꼈어요")
rows = [("cmd", "uv run reviews.py")]
for rv, an in V2:
    rows += [("dim", "리뷰: " + rv)] + [("ai", l) for l in an]
t = Term(96, 200, 1728, rows, fs=27, title="터미널 · 2번 부분", sid="v2_out")
o.append(t.html())
for k in range(5):
    o.append(t.mark(1, t.find("까닭:", k), "까닭:", EX, alpha=0.4))
o.append(t.box(2, t.find("빵이 맛있어서"), "빵이 맛있어서", lt(DATA)))
o.append(t.box(3, t.find("까닭: 맛, 가격"), "가격", ERR))
o.append(t.tag(3, t.find("까닭: 맛, 가격"), "리뷰에는 가격 이야기가 없어요", ERR))
d.save("v2_out", o, "2번 프롬프트로 같은 리뷰 다섯 개를 돌렸어요. 분류는 1번과 같고, 까닭은 예시처럼 쉼표로 나눈 낱말로 고르게 나왔어요. 1번에서 흔들렸던 무난 중립도 무난, 맛이 됐어요. 그런데 마지막 리뷰를 보세요. 아메리카노가 쓰지만 빵이 맛있어서 괜찮았어요인데 까닭이 맛, 가격이에요. 가격은 리뷰 어디에도 없어요. 첫 예시의 까닭 맛, 가격을 그대로 따라 쓴 거예요. 예시는 답 모양을 맞춰 주지만 내용까지 베낄 수 있어요." + RUNN)

o = d.page("overlap", "5. 예시 넣기", "예시와 채점할 문장은 따로 두고, 종류를 섞어요")
def panel(x, y, w, title, color, lines, order):
    body = "".join(p(f"margin-top:20px;font-size:36px;line-height:1.4;color:{INK};white-space:nowrap", ln) for ln in lines)
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:350px;box-sizing:border-box;padding:28px 36px;border-radius:16px;background:#FFFFFF;border:4px solid {color}">'
            + p(f"font-size:40px;font-weight:900;color:{color}", e(title)) + body + '</div>')


o.append(panel(96, 240, 780, "예시", EX, [f'{e(rv)} <b style="color:{EX}">{lab}</b>' for rv, lab in (("커피는 맛있는데 너무 비싸요.", "섞임"), ("의자가 불편해서 금방 나왔어요.", "나쁨"))], 1))
o.append(panel(1044, 240, 780, "채점할 리뷰", DATA, [e(REVIEWS[i]) for i in (0, 2, 3)], 2))
o.append(p(f"position:absolute;left:880px;top:363px;width:160px;text-align:center;font-size:72px;line-height:104px;font-weight:900;color:{ERR}", "≠", fade(2)))
o.append(stack(96, 660, 1728, [para("겹치면 모델이 베껴서 맞혀요. 맞힌 개수가 실력보다 높게 나와요.", 3, size=36),
                              para("좋음 예시가 없으면 좋음의 기준은 모델이 짐작해요. 6강에서는 예시 없이 평가셋을 따로 만들어요.", 4, size=36, color=SUB, weight=400)], 18))
d.save("overlap", o, "예시를 고를 때 지킬 두 가지예요. 첫째, 예시 문장은 나중에 채점할 문장과 겹치지 않게 골라요. 예시에 있던 리뷰가 그대로 채점에 나오면 모델은 이해한 게 아니라 베껴서 맞혀요. 앞 장에서 까닭까지 베낀 걸 보면 그럴 만하죠. 둘째, 종류를 섞어요. 지금 예시는 섞임과 나쁨뿐이라 좋음은 모델이 짐작해요. 6강에서는 정답을 붙인 리뷰 20개를 예시와 따로 모아 프롬프트를 채점해요. 왼쪽 예시는 reviews.py의 실제 예시, 오른쪽은 이번 리뷰 다섯 개 중 세 개예요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "세 벌을 같은 리뷰 다섯 개로 돌려 나란히 놓아요")
rows_ = []
for k, rv in enumerate(REVIEWS):
    c1 = [l for l in V1[k][1] if l.startswith("분류:")][0][3:].strip() + " · " + [l for l in V1[k][1] if l.startswith("까닭:")][0][3:].strip()
    c2 = [l for l in V2[k][1] if l.startswith("분류:")][0][3:].strip() + " · " + [l for l in V2[k][1] if l.startswith("까닭:")][0][3:].strip()
    rows_.append([e(rv), "(분류 줄 없음)", e(c1), e(c2)])
cols = {(k, 1): GRAY for k in range(5)}
cols[(3, 2)] = ERR
cols[(4, 3)] = ERR
o.append(table(96, 200, 1728, [("리뷰", 760), ("0번", 280), ("1번", 344), ("2번", 344)], rows_, fs=28, rowh=110, colors=cols, attrs=STAGGER(1, 90)))
o.append(caption(200 + table_h(rows_, 110) + 40, "분류는 1번과 2번이 같아요. 달라진 것은 까닭의 모양과, 2번이 예시에서 베낀 낱말이에요.", 2))
d.save("compare", o, "세 벌의 결과를 리뷰마다 한 줄씩 모았어요. 0번은 다섯 개 모두 분류 줄이 없어서 프로그램이 셀 수 없어요. 1번과 2번은 분류가 다섯 개 모두 같아요. 이 리뷰들로는 예시를 넣어도 분류가 달라지지 않았다는 뜻이에요. 그냥 무난했어요가 섞임인지 좋음인지도 프롬프트에 기준이 없어서 모델이 짐작했어요. 이런 리뷰는 사장님이 기준을 정해 지시 칸에 적어요. 달라진 건 까닭이에요. 1번의 무난 중립은 모양이 흔들렸고, 2번의 맛, 가격은 예시를 베꼈어요. 빨간 칸이 그 둘이에요. 이렇게 같은 입력으로 나란히 놓아야 무엇이 나아지고 무엇이 나빠졌는지 보여요. 6강에서는 이걸 숫자로 세요." + RUNN, part=("p6", "비교와 오류"))

CL = fn_src("classify")
o = d.page("fixed", "6. 비교와 오류", "프롬프트만 바꿔 비교하려고 temperature와 seed를 고정해요")
c = Code(96, 200, 1728, CL, title="reviews.py", fs=34, sid="fixed", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find("options="), '"temperature": 0', SET))
o.append(c.mark(1, c.find("options="), '"seed": 7', SET))
o.append(c.under(2, c.find("messages="), "prompt", INST))
o.append(c.tag(2, c.find("messages="), "바꾸는 것은 이것 하나", INST))
ty = 200 + c.h + 60
o.append(table(96, ty, 1728, [("그대로 두는 것", 864), ("바꾸는 것", 864)], [["모델, temperature 0, seed 7, 리뷰 다섯 개", "프롬프트 0번, 1번, 2번"]], fs=32, rowh=110,
               colors={(0, 0): SET, (0, 1): INST}, attrs=rise(3)))
d.save("fixed", o, "세 벌을 공정하게 비교하려면 프롬프트 말고는 모두 같아야 해요. classify 함수는 temperature 0과 seed 7로 고정해서 보내요. 1강에서 본 것처럼 temperature가 0보다 크면 같은 프롬프트도 매번 답이 달라지니까, 결과가 달라진 게 프롬프트 때문인지 운 때문인지 알 수 없어요. 모델과 리뷰 다섯 개도 그대로 둬요. 프롬프트와 모델을 같이 바꾸면 무엇 때문에 좋아졌는지 모르니까, 한 번에 하나만 바꿔요. 6강의 평가도 이 규칙 위에서 해요.")

X3 = blocks(O("141-03"))
o = d.page("no_format", "4. 출력 형식", "출력 형식 칸만 빼면 분류: 줄이 사라지고 값도 흔들려요")
c = Code(96, 200, 1728, 'def prompt_no_format(review: str) -> str:\n    return prompt_v1(review).split("\\n\\n[출력 형식]")[0]', title="1번에서 [출력 형식] 칸만 뺀 프롬프트", fs=26, sid="no_format")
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
d.save("no_format", o, "1번 프롬프트에서 출력 형식 칸만 잘라 내고 같은 리뷰 다섯 개를 보냈어요. 역할, 지시, 자료는 그대로예요. 답에서 분류:와 까닭: 이름이 사라지고 낱말만 두 줄 와요. 더 놀라운 건 값이에요. 1번이 섞임으로 고른 리뷰 세 개를 이번에는 모두 좋음이라고 했어요. 첫 리뷰는 좋음, 공간처럼 분류와 까닭이 한 줄에 섞였어요. 출력 형식 칸이 답의 모양만이 아니라 섞임이라는 값을 고를 자리도 보여 주고 있었던 거예요." + RUNN)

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
c = Code(96, 200, 1728, COUNT_CODE, title="count.py · 뒷부분", fs=30, sid="parse", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, 2, 'line.startswith("분류:")', FMT))
o.append(c.tag(1, 1, "답을 한 줄씩 나눈 리스트로 만들어요", A))
o.append(c.tag(1, 2, "이 글자로 시작하는 줄이면 참이에요", FMT))
o.append(c.tag(1, 3, "\"분류:\" 세 글자 뒤를 꺼내 그 칸을 1 올려요", EX))
ty = 200 + c.h + 30
rows = [("dim", "# answers = 1번 프롬프트의 답 다섯 개"), ("ok", run_count([l for _, an in V1 for l in an])),
        ("dim", "# answers = 출력 형식을 뺀 답 다섯 개"), ("err", run_count([l for _, an in X3 for l in an])),
        ("dim", "# answers = 0번 프롬프트의 첫 답"), ("err", run_count(ans))]
t = Term(96, ty, 1728, rows, fs=30, title="파이썬", sid="parse")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 3, t.rows[3][1], ERR))
o.append(p(f"position:absolute;left:96px;top:{t.top + t.h + 24}px;width:1728px;font-size:28px;color:{GRAY}", "answers를 만드는 앞의 두 줄까지 담은 전체 코드는 README 실습 5에 있어요."))
d.save("parse", o, "사장님이 원한 건 좋은 리뷰가 몇 개인지였어요. count.py의 이 다섯 줄은 답에서 분류:로 시작하는 줄을 찾아 개수를 세요. splitlines는 여러 줄 글자를 한 줄씩 나눈 리스트로 만들고, startswith는 줄이 그 글자로 시작하면 True를 돌려줘요. 1번 프롬프트의 답을 넣으면 좋음 1, 나쁨 1, 섞임 3이 나와요. 출력 형식을 뺀 답이나 0번의 긴 답을 넣으면 분류: 줄이 없어서 모두 0이에요. 모델의 답은 사람이 아니라 프로그램이 읽을 때가 많아요. 그래서 출력 형식 칸은 프로그램이 읽을 모양을 정하는 칸이에요. 모델이 분류: 긍정처럼 정하지 않은 값을 쓰면 counts에 긍정 칸이 없어서 KeyError로 멈춰요. 값까지 검사하는 방법은 5강에서 배워요. 아래 결과는 이 코드를 실제 답에 돌려 찍은 거예요." + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
GX = open(os.path.join(HERE, "gen_slides_extra.py"), encoding="utf-8").read()
MENU = GX.split('MENU = """')[1].split('"""')[0]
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


o, c = prompt_card("x_menu", "메뉴 소개 문구를 네 칸으로 써도 자료에 없는 말이 나와요", MENU, O("141-04"), "7. 실제 상황", "자료에 없는 말이에요. 차가운 메뉴라면 틀린 문구예요", ERR, bad="따뜻한")
o.append(c.mark(3, c.find("지어내지 말아요"), "재료에 없는 맛은 지어내지 말아요.", INST))
d.save("x_menu", o, "네 칸은 분류 말고도 써요. 새 메뉴 흑임자 라떼의 메뉴판 문구를 부탁했어요. 역할은 메뉴판 문구 담당, 지시에는 처음 보는 손님에게 소개하고 재료에 없는 맛은 지어내지 말라고 적었어요. 자료 칸에는 이름, 재료, 가격을 <menu> 태그로 감쌌어요. 출력 형식은 해요체 한 문장, 30자 안이에요. 답은 한 문장으로 왔고 흑임자와 라떼는 자료에 있는 말이에요. 그런데 따뜻한은 자료 어디에도 없어요. 지시에는 맛을 지어내지 말라고만 적었고, 온도는 자료에도 지시에도 없었어요. 차갑게 파는 메뉴라면 틀린 문구가 돼요. 모델이 쓴 글은 손님에게 보이기 전에 낱말마다 자료와 견줘 봐요. 복합된이라는 말도 어색하니 사람이 다듬어요. 1강에서 본 것처럼 정답이 없는 문구는 여러 벌 받아 고르는 것도 좋아요." + RUNN, part=("p7", "실제 상황"))

o, c = prompt_card("x_notice", "사장님 메모를 손님 공지로 다듬을 때도 같은 네 칸이에요", NOTICE, O("141-05"), "7. 실제 상황", "\"제공됩니다\"는 해요체가 아니에요", ERR, fs=29)
o.append(c.mark(3, c.find("그대로 둬요"), "날짜와 시간은 메모 그대로 둬요.", INST))
d.save("x_notice", o, "사장님이 휴대폰에 급하게 적은 메모를 손님에게 붙일 공지로 바꿔요. 자료 칸의 메모는 쉼표도 없이 12/24 기계 점검, 오후 2~4시, 커피 안 됨, 에이드와 차는 됨이에요. 지시에 날짜와 시간은 메모 그대로 두라고 적었어요. 모델이 날짜를 바꾸거나 시간을 지어내면 손님이 헛걸음하니까요. 오른쪽이 실제로 받은 공지예요. 날짜와 시간은 메모대로 12월 24일 오후 2시부터 4시까지예요. 그런데 두 번째 문장은 제공됩니다로 끝나서 해요체 두 문장이라는 형식을 반만 지켰어요. 붙이기 전에 사람이 꼭 읽고 고쳐요." + RUNN)

X6 = blocks(O("141-06"))
o = d.page("x_system", "7. 실제 상황", "늘 같은 역할과 지시는 3강의 system 규칙으로 옮겨도 돼요")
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
o.append(table(96, ty, 1728, [("리뷰", 1000), ("user 하나에 다 (1번)", 364), ("system으로 옮김", 364)], rows_, fs=28, rowh=76,
               colors={(k, 2): (A if rows_[k][1] == rows_[k][2] else ERR) for k in range(5)}, attrs=STAGGER(2, 80)))
d.save("x_system", o, f"4강에서는 네 칸을 모두 user 말 하나에 넣었어요. 리뷰가 바뀌어도 역할과 지시는 늘 같으니, 3강의 system 규칙으로 옮길 수도 있어요. 역할과 지시는 system에 한 번, 리뷰마다 바뀌는 자료와 출력 형식은 user에 넣어 같은 리뷰 다섯 개를 다시 돌렸어요. 분류가 1번과 같은 리뷰는 다섯 개 중 {same}개이고, 빨간 칸처럼 마지막 리뷰는 섞임에서 좋음으로 바뀌었어요. 이렇게 나누면 대화가 이어져도 규칙은 맨 앞에 한 번만 있어요. 3강에서 본 trim으로 잘라도 규칙은 남아요. 결과가 조금이라도 달라질 수 있으니 옮긴 뒤에는 6강처럼 다시 재요." + RUNN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([[f'<span style="font-family:{SANS}">{r_[0]}</span>', *r_[1:]] for r_ in [["답에 설명이 길게 붙어요", "출력 형식에 \"이 두 줄만\" 같은 말이 없어요", "형식 칸에 \"다른 말은 쓰지 마세요\", 또는 5강의 구조화 출력"],
           ["분류 값이 긍정, 좋아요처럼 바뀌어요", "고를 값을 정해 주지 않았어요", "(좋음|나쁨|섞임)처럼 고를 값을 적어요"],
           ["리뷰에 없는 까닭이 나와요", "예시의 내용까지 베꼈어요", "예시를 여러 종류로, 자료와 겹치지 않게"],
           ["예시와 비슷한 리뷰만 잘 맞혀요", "예시가 한쪽으로 쏠렸어요", "좋음, 나쁨, 섞임을 고르게 섞어요"],
           ["프롬프트를 바꿨는데 엉뚱한 데서 달라져요", "temperature가 높아 매번 흔들려요", "temperature 0과 같은 seed로 비교"]]],
          "오늘 만난 증상을 모았어요. 프롬프트 문제는 오류 메시지가 없어서 증상으로 찾아요. 이상한 답이 나오면 네 칸 중 어느 칸이 비었거나 모호한지부터 봐요. 그다음 temperature와 seed가 고정돼 있는지 확인해요.",
          cols=(("증상", 640), ("원인", 520), ("해결", 568)), fs=28, rowh=112)
d.recap([("누구로서 답할지", "[역할]", "당신은 카페 사장님을 돕는 리뷰 정리 담당이에요.", ROLE),
         ("할 일과 기준", "[지시]", "좋음, 나쁨, 섞임 중 하나로, 까닭은 낱말 두 개 안", INST),
         ("이번에 다룰 내용", "[자료]", "<review>{review}</review>", DATA),
         ("답의 모양", "[출력 형식]", "분류: (좋음|나쁨|섞임) / 까닭: …", FMT),
         ("답 모양을 보여 줄 때", "[예시]", "자료와 겹치지 않게, 종류를 섞어서", EX),
         ("비교할 때", "temperature 0", '"temperature": 0, "seed": 7', SET)],
        "다음 강의에서는 출력 형식을 부탁하지 않고 Pydantic 클래스로 정해서, 그 모양으로만 답하게 해요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 역할은 누구로서 답할지, 지시는 할 일과 고를 값과 길이예요. 자료는 태그로 감싸서 지시와 나눠요. 출력 형식에는 프로그램이 읽을 칸 이름과 고를 값을 적어요. 답의 모양은 예시로 보여 주되 자료와 겹치지 않게 골라요. 프롬프트끼리 비교할 때는 temperature 0과 같은 seed로 나머지를 고정해요. 다음 강의에서는 출력 형식을 코드로 정해서 모델이 그 모양으로만 답하게 해요.")
d.cheatsheet("프롬프트 네 칸과 예시",
             ("네 칸", INST, [("[역할]", "누구로서 답할지"), ("[지시]", "할 일, 고를 값, 길이"), ("[자료]", "이번에 다룰 내용, 태그로 감싸기"),
                            ("[출력 형식]", "칸 이름과 고를 값"), ("<review>…</review>", "자료의 시작과 끝"), ("f-string", "같은 틀에 자료만 바꿔 끼우기")]),
             ("예시와 비교", EX, [("[예시]", "답 모양을 보여 줘요"), ("few-shot", "예시를 두세 개 넣는 방법"), ("겹치지 않게", "채점할 문장과 다른 문장으로"),
                               ("종류를 섞어", "좋음, 나쁨, 섞임을 고르게"), ("temperature 0, seed", "프롬프트만 바꿔 비교"), ("system으로 옮기기", "늘 같은 역할과 지시")]),
             "왼쪽은 네 칸과 자료를 감싸는 법, 오른쪽은 예시를 고르고 결과를 비교하는 법이에요. 5강에서는 출력 형식 칸을 코드로 바꿔요.", kw=(330, 330))

PARTS = [("Lightbulb", INST, "들어가기", "vague", "big"), ("Chat", ROLE, "역할과 지시", "v1code", "role_inst"), ("Database", DATA, "자료와 구분 표시", "data_tag", "filled"),
         ("Code", FMT, "출력 형식", "format", "parse"), ("Book", EX, "예시 넣기", "examples", "overlap"), ("Search", SET, "비교와 오류", "compare", "fixed"),
         ("Star", A, "실제 상황", "x_menu", "x_system")]
WANT = ["cover", "toc", "vague", "big", "v1code", "role_inst", "data_tag", "filled", "format", "no_format", "parse", "examples", "v2_out", "overlap",
        "compare", "fixed", "x_menu", "x_notice", "x_system", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 이 리뷰 어때요?에 돌아온 칭찬과 네 칸의 큰 그림이에요. 2파트는 1번 프롬프트 전체와 역할, 지시 칸, 3파트는 자료를 태그로 감싸고 리뷰를 끼워 넣는 법이에요. 4파트는 출력 형식이 있을 때와 없을 때, 그리고 프로그램이 개수를 세는 코드예요. 5파트는 예시를 넣고 베끼는 장면을 봐요. 6파트는 세 벌을 나란히 비교하고, 7파트는 메뉴 문구, 공지, system으로 옮기기예요.")
