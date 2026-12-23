"""Generates every slide of "모델 종류와 멀티모달" (로컬 모델 골라 쓰기 1강) and slides/deck.json.

Story: the model used so far cannot see a photo. Part 1 shows that and the idea: kinds differ by what goes in and what
comes out. Part 2 names the kinds and reads Capabilities. Part 3 asks about a receipt on the terminal. Part 4 reads the
receipt into a Pydantic shape and adds the items up in code, which catches a misprinted total. Part 5 collects the traps.
Part 6 picks a kind for three jobs.

Every terminal line is real: tools/gen_responses.py ran qwen3.5:2b on Ollama 0.40.25 with ollama (Python) 0.6.5.
The receipts are drawings (scope/180-187-local-llm-trial/draw.py and tools/draw.js), not photographs.

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide, words sit on the object, one caption
line. One color a role: what goes in orange, the model that sees teal, embeddings purple, decision magenta, right green,
wrong red. Highlights come from tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "모델 종류와 멀티모달", subject="로컬 모델 골라 쓰기", n=1, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
IN, SEE, EMB, DEC, OK, ERR = OR, TEAL, PUR, MAG, GR, RED
RUNN = " 출력은 Ollama 0.40.25와 qwen3.5 2b로 실제로 받은 결과예요."
Q4B = "qwen3:4b-instruct-2507-q4_K_M"

with open(os.path.join(SRC, "receipt.py"), encoding="utf-8") as f:
    CODE = f.read().rstrip("\n")


def cut(start, end=None):
    s = CODE.index(start)
    return CODE[s:CODE.index(end, s) if end else len(CODE)].rstrip("\n")


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.7, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def img(name, x, y, w, order=None, color=LINE):
    with open(os.path.join(SRC, "img", name), "rb") as f:
        b = base64.b64encode(f.read()).decode()
    return f'<img{rise(order)} src="data:image/png;base64,{b}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;border:4px solid {color};border-radius:14px">'


def put(x, y, w, text, size=32, color=INK, weight=700, order=None, align="left"):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;font-weight:{weight};line-height:1.45;color:{color};text-align:{align};word-break:keep-all", text, rise(order))


# ===== cover
art = [img("receipt_cafe.png", 1140, 210, 320, 1, "#5FD3D9"),
       p("position:absolute;left:1510px;top:330px;font-size:34px;font-weight:700;color:#F2B66D;white-space:nowrap", "사진을 넣으면", fade(1)),
       p(f"position:absolute;left:1510px;top:400px;font-family:{MONO};font-size:46px;font-weight:700;color:#7EE787;white-space:nowrap", "14,000원", fade(2))]
d.cover(["모델 종류와", "멀티모달"], ["사진을 읽는 모델을 골라", "영수증의 합계까지 확인해요"], art,
        "지금까지 쓴 모델은 글만 받았어요. 오늘은 사진을 받는 모델을 써요. 영수증 사진을 넣으면 가게 이름과 품목과 합계를 우리가 정한 모양으로 돌려줘요. 그리고 모델이 읽은 합계를 그대로 믿지 않고, 품목을 코드로 더해서 맞는지 확인해요. 그 전에 모델에는 어떤 종류가 있는지, 이름만 보고 어떻게 알아내는지부터 봐요." + RUNN)

# ===== part 1
o = d.page("blind", "1. 들어가기", "쓰던 모델에 영수증 사진을 주면 못 본다고 해요")
R1 = O("184-01").split("\n")
o.append(img("receipt_cafe.png", 96, 200, 420, None))
t = term("blind", [("cmd", f"ollama run {Q4B} \\"), ("cmd2", "    './img/receipt_cafe.png 합계가 얼마예요?'"), ("out", R1[0].split(". ")[0].split(" 직접 ")[0]), ("out", "직접 " + R1[0].split(". ")[0].split(" 직접 ")[1] + "."), ("dim", "… (글로 알려 달라는 말이 이어졌어요)")], x=560, w=1264, fs=34)
o += [t.html(), t.under(1, 1, "./img/receipt_cafe.png", IN), t.mark(2, 3, "확인하거나 접근할 수 없습니다", ERR)]
o.append(caption(200 + t.h + 50, "경로만 글자로 읽었어요. 사진 속 14,000원은 보지 못했어요.", 3, x=560, w=1264))
d.save("blind", o, "가게에 쌓인 영수증을 표로 옮기고 싶어요. 지금까지 쓰던 qwen3 4b에 사진 경로와 질문을 넣어 봤어요. 파일 내용을 확인할 수 없다고 답해요. 이 모델은 글만 받는 모델이라 경로를 그냥 글자로 읽었어요. 못 본다고 솔직하게 말해 준 것은 다행이에요. 다른 모델이나 다른 질문에서는 본 것처럼 지어낼 수도 있어요. 이 영수증은 수업용으로 그린 그림이에요. 출력은 Ollama 0.40.25와 qwen3 4b로 실제로 받은 결과예요.", part=("p1", "들어가기"))

o = d.page("sees", "1. 들어가기", "사진을 받는 모델은 14,000원이라고 답해요")
o.append(img("receipt_cafe.png", 96, 200, 420, None))
t = term("sees", [("cmd", "ollama run qwen3.5:2b --think=false \\"), ("cmd2", "    './img/receipt_cafe.png 합계가 얼마예요?"), ("cmd2", "     한 문장으로 답해 주세요.'"), ("ok", O("184-03").split("\n")[0])], x=560, w=1264, fs=34)
o += [t.html(), t.mark(1, 0, "qwen3.5:2b", SEE), t.ring(2, 3, "14,000원", OK)]
o.append(outline(2, 150, 416, 312, 58, OK, 5, 8))
o.append(caption(200 + t.h + 50, "바꾼 것은 모델이에요. 할 일에 맞는 종류를 먼저 골라야 해요.", 3, x=560, w=1264))
d.save("sees", o, "같은 사진, 거의 같은 질문이에요. 모델만 qwen3.5 2b로 바꿨어요. 합계가 14,000원이라고 맞게 읽었어요. 2b라서 앞의 4b보다 숫자 개수는 적어요. 그런데도 이 일은 할 수 있어요. 큰 모델이 늘 답은 아니라는 뜻이에요. 사진을 받게 만든 모델인지가 먼저예요. 명령을 치는 법은 3파트에서 차근차근 봐요." + RUNN)

o = d.page("big", "1. 들어가기", "종류는 무엇을 넣고 무엇을 받는지로 갈려요")
for k, (n, s_) in enumerate((("글", "질문, 문서"), ("사진", "영수증, 상자"), ("소리", "통화, 회의"))):
    o.append(nbox(96, 230 + k * 190, 400, 150, n, IN, s_, order=1, fs=40, mono=False))
    o.append(arrow(512, 305 + k * 190, 704, 495 + (k - 1) * 40, GRAY, 2, 5, 16))
o.append(nbox(720, 395, 440, 200, "모델", SEE, "받을 수 있는 것이 정해져 있어요", order=2, fs=42, mono=False))
for k, (n, s_, c_) in enumerate((("글", "답, 요약, JSON", INK), ("숫자 묶음", "비슷한 글 찾기", EMB), ("확률", "선택지에서 고르기", DEC))):
    o.append(arrow(1176, 495 + (k - 1) * 40, 1368, 305 + k * 190, GRAY, 3, 5, 16))
    o.append(nbox(1384, 230 + k * 190, 440, 150, n, c_, s_, order=3, fs=40, mono=False))
o.append(caption(850, "둘 이상을 함께 받는 모델을 멀티모달 모델이라고 해요. 오늘은 글과 사진을 같이 넣어요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 왼쪽은 넣는 것, 오른쪽은 받는 것이에요. 글만 받는 모델도 있고, 사진이나 소리까지 받는 모델도 있어요. 두 가지 넘게 함께 받는 모델을 멀티모달이라고 불러요. 모달은 정보의 형태라는 뜻이에요. 나오는 것도 달라요. 대부분은 글이 나와요. 임베딩 모델은 숫자 묶음을, 다음 강의에서 볼 decision 모델은 확률을 돌려줘요. 모델을 고를 때는 할 일을 적고, 넣을 것과 받을 것을 먼저 정해요.")

# ===== part 2
o = d.page("kinds", "2. 모델 종류", "여섯 종류를 넣는 것과 하는 일로 나눠요")
R = [["글 생성", "글", "답, 요약, 고쳐 쓰기", "granite4.2:3b", "2.2GB"], ["글과 사진", "글, 사진", "사진을 보고 답하기", "qwen3.5:2b", "2.7~3.1GB"], ["글, 사진, 소리", "글, 사진, 소리", "녹음까지 듣고 답하기", "gemma4:e2b", "4.3~7.5GB"],
     ["문서 읽기(OCR)", "사진", "사진 속 글자 옮기기", "glm-ocr", "1.8~2.7GB"], ["임베딩", "글", "비슷한 글 찾기", "embeddinggemma-2", "0.3~1.5GB"], ["decision", "글, 사진", "정해 둔 답에서 고르기", "d3:2b", "3.1~3.2GB"]]
o.append(table(96, 196, 1728, [("종류", 340), ("넣는 것", 300), ("하는 일", 440), ("예", 380), ("받는 크기", 268)], R, fs=30, rowh=96, colors={(1, 0): SEE, (4, 0): EMB, (5, 0): DEC}, mono_cols=(3,), attrs=STAGGER(1, 90)))
o.append(caption(880, "이름은 자주 바뀌어요. 종류를 기억하고, 이름은 쓸 때 다시 찾아요.", 2))
o.append(caption(930, "2026-12-23에 Ollama 라이브러리에서 읽었어요. 크기는 컴퓨터와 압축에 따라 달라요.", 2, color=GRAY, size=24))
d.save("kinds", o, "모델을 여섯 종류로 나눴어요. 글 생성은 지금까지 쓰던 종류예요. 둘째 줄이 오늘 쓸 종류예요. 소리까지 받는 모델도 있고, 사진 속 글자만 옮기는 문서 읽기 전용 모델도 있어요. 임베딩 모델은 글을 숫자로 바꿔 비슷한 글을 찾을 때 써요. RAG 과목 2강에서 배워요. decision 모델은 다음 강의에서 써요. 예로 적은 이름과 크기는 2026년 12월 23일에 읽었어요. 석 달만 지나도 새 이름이 나오니 이름을 외우지 않아요. 수업에서 실제로 돌려 본 것은 qwen3 4b, qwen3.5 2b, 임베딩 모델, d3예요.", part=("p2", "모델 종류"))

o = d.page("caps", "2. 모델 종류", "ollama show의 Capabilities가 종류를 알려 줘요")
CAPS = [("completion", "글 쓰기"), ("vision", "사진 받기"), ("embedding", "숫자 묶음"), ("decision", "확률로 고르기")]
show = lambda k: [l.strip() for l in O(k).split("\n")]  # noqa: E731
MODELS = [("qwen3:4b", show("184-09")), ("qwen3.5:2b", show("184-02")), ("qwen3-embedding", show("184-06")), ("d3:2b", show("184-15"))]
rows, col = [], {}
for r_, (n, have) in enumerate(MODELS):
    line = [n]
    for c_, (cap, _) in enumerate(CAPS):
        yes = cap in have
        line.append("있음" if yes else "·")
        col[(r_, c_ + 1)] = [INK, SEE, EMB, DEC][c_] if yes else "#B8BEC9"
    rows.append(line)
o.append(table(96, 200, 1728, [("모델", 520)] + [(c_, 302) for c_, _ in CAPS], rows, fs=36, rowh=112, colors=col, mono_cols=(0,), attrs=STAGGER(1, 110)))
for k, (_, ko) in enumerate(CAPS):
    o.append(put(616 + k * 302, 770, 290, ko, 28, [INK, SEE, EMB, DEC][k], order=2))
o.append(caption(850, "사진을 넣을 거라면 받기 전에 라이브러리 페이지에서 vision 표시부터 찾아요.", 3))
o.append(why("모델이 받을 수 없는 것을 넣어도 오류가 안 날 수 있어서, 부르기 전에 확인해요", 3))
d.save("caps", o, "이름만 봐서는 사진을 받는지 알기 어려워요. 받아 둔 모델이면 ollama show를 쳐서 Capabilities 칸을 봐요. 네 모델에서 실제로 읽은 값이에요. qwen3 4b에는 vision이 없어요. 그래서 첫 장에서 사진을 못 봤어요. qwen3.5 2b에는 vision이 있어요. 임베딩 모델에는 completion이 없어서 글로 답하지 않아요. d3에는 decision과 vision이 있어요. tools와 thinking도 나오지만 오늘 고를 때 볼 것이 아니라 뺐어요. 아직 안 받은 모델은 Ollama 라이브러리 페이지에 같은 말이 표시돼 있어요.")

o = d.page("embed", "2. 모델 종류", "임베딩 모델은 답 대신 숫자 묶음을 줘요")
t = term("embed", [("cmd", "ollama run qwen3-embedding:0.6b '라떼'"), ("out", ",".join(O("184-07").split(",")[:6]) + ", …")], fs=32, lh=1.8)
o += [t.html()]
y = 200 + t.h + 60
o.append(nbox(96, y, 380, 150, "라떼", IN, "글 하나", order=1, fs=40, mono=False))
o.append(arrow(492, y + 75, 664, y + 75, GRAY, 1, 6, 18))
o.append(nbox(680, y, 520, 150, "숫자 1,024개", EMB, "글의 뜻을 나타내요", order=2, fs=40, mono=False))
o.append(arrow(1216, y + 75, 1388, y + 75, GRAY, 2, 6, 18))
o.append(nbox(1404, y, 420, 150, "비슷한 글 찾기", OK, "숫자끼리 견줘요", order=3, fs=36, mono=False))
o.append(caption(y + 200, "질문에 답하는 모델이 아니에요. 문서를 찾는 일은 RAG 2강에서 해요.", 3))
d.save("embed", o, "종류가 다르면 돌려주는 것도 달라요. 임베딩 모델에 라떼라고 넣으면 답이 아니라 숫자가 줄줄이 나와요. 1,024개 가운데 앞의 여섯 개만 옮겼어요. 뜻이 비슷한 글은 숫자도 비슷하게 나와서, 비슷한 문서를 찾을 때 써요. 목록에서 다운로드 수가 많다고 임베딩 모델을 받아서 말을 걸면 이런 화면을 만나요. 자세한 것은 RAG 과목에서 배워요. 지금은 답하는 모델과 다르다는 것만 알면 돼요. 이 출력은 qwen3-embedding 0.6b로 받았어요.")
assert "1024" in O("184-06")

# ===== part 3
o = d.page("pull", "3. 터미널에서 사진 묻기", "qwen3.5:2b를 받고 vision이 있는지 봐요")
S2 = O("184-02").split("\n")
i0 = S2.index("  Capabilities")
t = term("pull", [("cmd", "ollama pull qwen3.5:2b"), ("cmd", "ollama show qwen3.5:2b"), ("dim", "… (앞뒤는 줄였어요)")] + [("out", l) for l in S2[i0:i0 + 6]], fs=34)
o += [t.html(), t.mark(1, t.find("vision"), "vision", SEE), t.tag(1, t.find("vision"), "사진을 받아요", SEE), t.box(2, t.find("default"), "true", IN), t.tag(2, t.find("default"), "생각 글이 기본으로 켜져 있어요", IN)]
o.append(caption(200 + t.h + 50, "받는 크기는 약 3.1GB예요. 답만 필요하면 --think=false로 생각 글을 꺼요.", 3))
d.save("pull", o, "오늘 쓸 모델은 qwen3.5 2b예요. Mac에서 받은 파일은 3.1GB였고, 컴퓨터에 따라 2.7GB 파일을 받기도 해요. 받은 뒤 ollama show로 vision이 있는지 확인해요. 아래 thinking의 default가 true예요. 답하기 전에 생각 글을 길게 쓰는 것이 기본이라는 뜻이에요. 영수증에서 값을 옮기는 일에는 생각 글이 필요 없어서 끄고 써요." + RUNN, part=("p3", "터미널에서 사진 묻기"))

o = d.page("path", "3. 터미널에서 사진 묻기", "사진 경로를 질문과 같은 따옴표 안에 적어요")
t = term("path", [("cmd", "ollama run qwen3.5:2b --think=false \\"), ("cmd2", "    './img/receipt_cafe.png 합계가 얼마예요? 한 문장으로 답해 주세요.'")] + [("out", "Added image './img/receipt_cafe.png'"), ("ok", O("184-03").split("\n")[0])], fs=36, lh=1.9)
o += [t.html(), t.mark(1, 1, "./img/receipt_cafe.png", IN), t.tag(3, 2, "사진이 들어갔다는 표시", SEE), t.mark(4, 3, "14,000원", OK)]
y = 200 + t.h + 50
o.append(table(96, y, 1728, [("경로를 적는 법", 760), ("예", 968)], [["지금 폴더에서 시작하면 ./를 붙여요", "./img/receipt_cafe.png"], ["사진 형식은 png, jpg, webp를 써요", "./img/receipt.jpg"]], fs=30, rowh=80, mono_cols=(1,), attrs=STAGGER(5)))
o.append(why("Added image가 보여야 사진이 들어간 거예요. 안 보이면 경로부터 봐요", 6))
d.save("path", o, "사진은 따로 넣는 칸이 없어요. 질문 글 안에 파일 경로를 적으면 Ollama가 그 파일을 찾아서 사진으로 넣어요. 경로는 점과 빗금으로 시작하게 적어요. 사진이 들어가면 Added image라는 줄이 나와요. 이 줄이 보여야 모델이 사진을 본 거예요. 파일을 터미널 창으로 끌어다 놓아도 경로가 적혀요." + RUNN)

# ===== part 4
o = d.page("shape", "4. 파이썬으로 영수증 읽기", "받고 싶은 값을 클래스로 먼저 적어요")
o.append(img("receipt_wrong.png", 1330, 200, 494, None))
c = Code(96, 200, 1180, cut("class Item", "\n\n\ndef read_receipt"), title="receipt.py", fs=34, sid="shape", path="~/llm-cafe")
o += [c.html(), c.mark(1, c.find("store: str"), "store: str", IN), c.mark(1, c.find("date: str"), "date: str", IN), c.mark(2, c.find("items: list"), "items: list[Item]", SEE), c.mark(3, c.find("total: int"), "total: int", OK)]
o += [outline(1, 1500, 256, 160, 90, IN, 4, 8), outline(2, 1402, 362, 354, 100, SEE, 4, 8), outline(3, 1402, 482, 354, 56, OK, 4, 8)]
o.append(caption(200 + c.h + 50, "금액은 int예요. 9,000원처럼 쉼표와 글자가 섞이면 더할 수 없어요.", 4, w=1180))
d.save("shape", o, "터미널에서는 합계 한 문장을 받았어요. 표로 옮기려면 값이 정해진 모양으로 와야 해요. LLM API와 프롬프팅 5강에서 한 것처럼 Pydantic 클래스를 적어요. Item은 품목 한 줄이고, Receipt는 영수증 한 장이에요. 품목은 여러 줄이라 list로 받아요. 금액을 int로 적어서 뒤에서 바로 더할 수 있게 했어요. 오른쪽은 이번 파트 끝에서 쓸 영수증이에요. 색이 같은 자리끼리 짝이에요.", part=("p4", "파이썬으로 영수증 읽기"))

o = d.page("call", "4. 파이썬으로 영수증 읽기", "messages에 images 한 줄만 더하면 돼요")
c = Code(96, 200, 1728, cut("def read_receipt", "\n\n\ndef check"), title="receipt.py", fs=32, sid="call", path="~/llm-cafe", lh=1.5)
o += [c.html(), c.mark(1, c.find('"images"'), '"images": [path]', IN), c.tag(1, c.find('"images"'), "사진 경로 리스트", IN), c.mark(2, c.find("format="), "format=Receipt.model_json_schema()", SEE), c.tag(3, c.find("think=False"), "생각 글 끄기", GRAY), c.under(4, c.find("num_ctx"), '"num_ctx": 4096', GRAY)]
o.append(why("format으로 모양을 막아 두면 설명 글이 섞이지 않아 바로 셈할 수 있어요", 5))
d.save("call", o, "ollama.chat을 부르는 모양은 그대로예요. 메시지 안에 images가 한 줄 늘었어요. 값은 파일 경로를 담은 리스트예요. 패키지가 파일을 읽어서 보내 줘요. format에는 방금 만든 Receipt의 스키마를 넣어요. think는 False로 둬요. qwen3.5는 생각 글이 기본으로 켜져 있어서 끄지 않으면 오래 걸려요. num_ctx는 로컬 LLM 시작하기 3강에서 본 칸 수예요. 4096이면 이 사진 한 장에는 충분했어요. 마지막 줄은 받은 글을 검사해서 Receipt로 바꿔요. PROMPT는 파일 위쪽에 적은 부탁 글이에요.")

o = d.page("run", "4. 파이썬으로 영수증 읽기", "사진 한 장이 바로 셈할 수 있는 값이 됐어요")
o.append(img("receipt_cafe.png", 96, 200, 420, None))
L4 = O("184-04").split("\n")
t = term("run", [("cmd", "uv run receipt.py img/receipt_cafe.png")] + [("out", l) for l in L4[:-1]] + [("ok", L4[-1])], x=560, w=1264, fs=36, lh=1.85)
o += [t.html(), t.mark(1, 1, "우리 카페", IN), t.mark(2, 2, "9,000원", SEE), t.mark(2, 3, "5,000원", SEE), t.mark(3, 4, "14,000원", OK)]
o.append(caption(200 + t.h + 50, "영수증에 날짜가 없어요. 모델이 빈칸으로 뒀고, 코드가 날짜 없음이라고 찍었어요.", 4, x=560, w=1264))
d.save("run", o, "receipt.py를 돌렸어요. 가게 이름, 품목 두 줄, 합계가 사진과 같아요. 이 영수증에는 날짜가 없어요. 모델이 날짜를 지어내지 않고 빈 글자로 돌려줬고, 우리 코드가 빈 글자일 때 날짜 없음이라고 찍어요. 이번에는 비워 줬지만 늘 그렇다고 믿지는 않아요. 없는 값이 채워져 오는지도 확인할 거리예요. 품목 이름을 보면 아메리카노 2처럼 수량이 이름에 붙었어요. 5파트에서 고쳐 봐요." + RUNN)
assert "날짜 없음" in L4[0], L4[0]

o = d.page("check", "4. 파이썬으로 영수증 읽기", "합계는 모델에게 묻지 않고 코드로 다시 더해요")
c = Code(96, 200, 1728, cut("def check", "\n\n\nif __name__"), title="receipt.py", fs=34, sid="check", path="~/llm-cafe")
o += [c.html(), c.mark(1, c.find("added = "), "sum(item.amount for item in receipt.items)", SEE), c.mark(2, c.find("return added"), "added == receipt.total", OK)]
y = 200 + c.h + 70
o.append(nbox(96, y, 620, 170, "9,000 + 5,000", SEE, "코드로 더한 합계", order=1, fs=40))
o.append(put(740, y + 48, 120, "=", 60, OK, 900, 2, "center"))
o.append(nbox(884, y, 460, 170, "14,000", OK, "사진에 적힌 합계", order=2, fs=40))
o.append(caption(y + 220, "두 값이 같으면 통과, 다르면 사람이 봐요.", 3))
d.save("check", o, "모델이 읽은 숫자가 맞는지 어떻게 알까요. 영수증에는 스스로 검산할 거리가 있어요. 품목 금액을 더하면 합계가 돼야 해요. check 함수가 그 일을 해요. 더하기는 모델이 아니라 파이썬이 해요. 두 값이 다르면 둘 중 하나예요. 모델이 숫자를 잘못 읽었거나, 영수증이 틀렸거나예요. 어느 쪽인지 코드는 몰라요. 그래서 사람이 다시 보게 넘겨요. 할인이나 부가세가 따로 적힌 영수증이라면 그 줄도 셈에 넣어야 해요.")

o = d.page("catch", "4. 파이썬으로 영수증 읽기", "합계가 틀리게 찍힌 영수증을 검산이 잡았어요")
o.append(img("receipt_wrong.png", 96, 200, 420, None))
L10 = O("184-10").split("\n")
t = term("catch", [("cmd", "uv run receipt.py img/receipt_wrong.png")] + [("out", l) for l in L10[:-1]] + [("err", L10[-1])], x=560, w=1264, fs=36, lh=1.85)
o += [outline(1, 160, 438, 294, 48, ERR, 5, 8), t.html(), t.mark(1, 4, "16,500원", ERR), t.mark(2, 4, "15,500원", OK), t.ring(3, 5, "사람이 다시 봐요", ERR)]
o.append(caption(200 + t.h + 50, "모델은 적힌 글자를 그대로 옮겼어요. 틀린 것은 영수증이에요.", 4, x=560, w=1264))
d.save("catch", o, "일부러 합계를 틀리게 그린 영수증이에요. 9,000원과 6,500원을 더하면 15,500원인데 16,500원이라고 찍혀 있어요. 모델은 적힌 대로 16,500원을 읽었어요. 읽기는 잘한 거예요. 코드가 품목을 더해 보고 1,000원이 다르다는 것을 알아냈어요. 모델에게 합계가 맞느냐고 물을 필요가 없어요. 읽기는 모델이, 셈은 코드가, 판단은 사람이 맡아요." + RUNN)
assert "16,500" in L10[3] and "15,500" in L10[3]

# ===== part 5
o = d.page("typo", "5. 오류와 함정", "파일 이름을 틀려도 터미널에서는 오류가 안 나요")
t1 = term("typo", [("cmd", "ollama run qwen3.5:2b --think=false \\"), ("cmd2", "    './img/receipt_cafee.png 합계가 얼마예요? 한 문장으로 답해 주세요.'"), ("err", O("184-08"))], fs=31, lh=1.8)
o += [t1.html(), t1.box(1, 1, "receipt_cafee", ERR)]
t2 = term("typo", [("cmd", "uv run receipt.py img/receipt_cafee.png"), ("dim", "… (앞은 줄였어요)"), ("err", O("184-14").split(": ", 2)[2])], y=200 + t1.h + 40, fs=31, lh=1.8, title="같은 실수를 파이썬에서 하면")
o += [f"<div{rise(3)}>" + t2.html() + "</div>"]
o.append(caption(200 + t1.h + 40 + t2.h + 50, "터미널에서는 Added image 줄이 나왔는지 봐요. 파이썬은 멈추면서 알려 줘요.", 4))
d.save("typo", o, "파일 이름에 e를 하나 더 쳤어요. 터미널에서는 그런 파일이 없다는 오류가 나오지 않아요. 경로가 그냥 글자로 넘어가고, 모델은 이미지를 확인할 수 없다고 답해요. 모델이 사진을 못 읽는다고 오해하기 쉬워요. Added image 줄이 있는지 먼저 봐요. 파이썬 패키지는 파일이 없으면 부르기 전에 멈추고 이름을 알려 줘요. 그래서 여러 장을 돌릴 때는 파이썬 쪽이 안전해요." + RUNN, part=("p5", "오류와 함정"))

o = d.page("name", "5. 오류와 함정", "이름을 고쳤더니 이번에는 수량이 틀렸어요")
N = [l.strip().split(" / ") for l in O("184-16").split("\n")]
B, A = N[1:4], N[5:8]
t = term("name", [("cmd", "uv run names.py")], fs=30)
o.append(t.html())
y = 200 + t.h + 36
o.append(table(96, y, 1728, [("영수증에 적힌 줄", 480), ("고치기 전 이름", 400), ("수량", 160), ("예시를 넣은 뒤 이름", 448), ("수량", 240)],
               [[w, B[k][0], B[k][1], A[k][0], A[k][1]] for k, w in enumerate(["아메리카노 2", "라떼 1", "원두 200g 1"])], fs=34, rowh=96,
               colors={(0, 1): ERR, (1, 1): ERR, (2, 1): ERR, (0, 3): OK, (1, 3): OK, (2, 4): ERR}, attrs=STAGGER(1, 110)))
y += 96 * 4 + 44
c = Code(96, y, 1728, 'PROMPT += \' 예: "카푸치노 3"은 name이 카푸치노, qty가 3이에요.\'', title="names.py", fs=32, sid="name")
o += [f"<div{rise(2)}>" + c.html() + "</div>"]
o.append(caption(y + c.h + 36, "금액은 그대로라 합계 검산은 통과해요. 고칠 때마다 사진 전부로 다시 봐요.", 3))
d.save("name", o, "format은 모양을 지켜 줘요. 칸 이름과 자료형은 맞아요. 그런데 내용을 보면 아메리카노 2처럼 이름에 수량이 붙었어요. 품목별로 묶어 셀 때 다른 메뉴가 돼요. 그래서 부탁 글에 예시를 하나 넣었어요. 아메리카노와 라떼는 고쳐졌어요. 그런데 원두 200g 1은 200개로 읽혔어요. 금액은 그대로라서 합계를 더해 보는 검산으로는 잡히지 않아요. 고친 뒤에는 고치려던 사진만 보지 말고 가진 사진 전부로 다시 확인해요. 같은 일을 열일곱 번 시켰더니 열여섯 번은 200개였고 한 번은 이름이 원두 200g1, 수량이 1개로 나왔어요. temperature가 0이어도 답이 늘 같지는 않아요. Pydantic의 Field에 설명만 적어 봤을 때는 결과가 바뀌지 않았어요." + RUNN)
assert A[2][1] == "200개" and B[0][0] == "아메리카노 2", N

o = d.page("photo", "5. 오류와 함정", "그린 영수증이 되면 진짜 사진도 될까요")
R = [["수업에서 읽은 것", "반듯하게 그린 그림 세 장", "금액은 모두 맞았어요"], ["아직 안 재 본 것", "구김, 그림자, 흐린 잉크, 손글씨", "우리 사진으로 재요"], ["사진에 같이 찍힌 것", "카드 번호 일부, 전화번호, 이름", "필요 없으면 가리거나 지워요"]]
o.append(table(96, 210, 1728, [("", 420), ("내용", 720), ("할 일", 588)], R, fs=34, rowh=130, colors={(0, 2): OK, (1, 2): IN, (2, 2): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(760, "쓰기 전에 실제 영수증 20장쯤을 사람이 옮겨 적고, 모델이 읽은 값과 견줘요.", 2))
d.save("photo", o, "오늘 쓴 영수증 세 장은 수업용으로 그린 그림이에요. 글자가 또렷하고 줄도 반듯해요. 실제 사진은 구겨지고 그림자가 지고 잉크가 흐려요. 거기서도 잘 읽는지는 재 보지 않았어요. LLM API와 프롬프팅 6강의 평가셋처럼, 실제 영수증 스무 장쯤을 사람이 먼저 옮겨 적고 견줘 봐요. 하나 더 있어요. 영수증에는 카드 번호 일부나 전화번호가 찍혀 있어요. 내 컴퓨터에서 읽으니 밖으로 나가지는 않지만, 결과 파일에 남길 필요가 없는 값은 받지 않아요.")

# ===== part 6
def job(sid, title, rows, pick, color, line, notes, **kw):
    o = d.page(sid, "6. 실제 상황", title)
    o.append(table(96, 210, 1100, [("따져 볼 것", 340), ("이 일에서는", 760)], rows, fs=34, rowh=122))
    o.append(nbox(1264, 260, 560, 220, pick, color, None, order=1, fs=44, mono=False))
    o.append(put(1264, 520, 560, line, 32, INK, 700, 2))
    d.save(sid, o, notes, **kw)


job("j_receipt", "쌓인 영수증 정리는 사진 모델과 검산이 맡아요", [["넣는 것", "휴대폰으로 찍은 영수증"], ["받을 것", "가게, 날짜, 품목, 합계"], ["틀리면", "장부 금액이 어긋나요"], ["확인", "품목을 더해 합계와 견줘요"]], "글과 사진", SEE, "맞으면 저장하고, 다르면 직원이 사진을 다시 봐요.",
    "첫 번째는 오늘 만든 일이에요. 사진을 넣고 정해진 값을 받으니 글과 사진을 받는 모델이에요. 글자만 그대로 옮기면 된다면 문서 읽기 전용 모델도 후보예요. 두 종류를 같은 사진으로 견줘 보고 골라요. 틀리면 장부가 어긋나니 검산을 붙여요.", part=("p6", "실제 상황"))
job("j_search", "비슷한 문의 찾기는 임베딩 모델이 맡아요", [["넣는 것", "새로 온 문의 글"], ["받을 것", "예전 문의 가운데 비슷한 것"], ["틀리면", "엉뚱한 답장을 참고해요"], ["확인", "직원이 찾은 글을 읽어요"]], "임베딩", EMB, "글을 새로 쓰는 일이 아니라 찾는 일이에요. RAG 과목에서 만들어요.",
    "두 번째는 예전에 비슷한 문의에 어떻게 답했는지 찾는 일이에요. 글을 쓰게 하는 것이 아니라 찾는 거예요. 그래서 임베딩 모델이에요. 답장까지 쓰게 하려면 찾은 글을 글 생성 모델에 넘겨요. 두 종류를 이어 쓰는 방식이 RAG예요. 다음 과목에서 만들어요.")
job("j_call", "통화 녹음은 소리를 받는 모델부터 찾아요", [["넣는 것", "전화 주문 녹음"], ["받을 것", "주문 내용 요약"], ["틀리면", "주문이 잘못 들어가요"], ["확인", "손님에게 주문을 다시 읽어 줘요"]], "소리까지 받는 모델", IN, "수업에서는 돌려 보지 않았어요. 한국어 녹음으로 먼저 시험해요.",
    "세 번째는 전화 주문이에요. 넣는 것이 소리예요. vision이 있어도 소리를 받는다는 뜻은 아니에요. Gemma 4의 작은 모델처럼 소리까지 받는 모델을 찾거나, 소리를 글로 바꾸는 도구를 앞에 둬요. 수업에서는 소리 모델을 돌려 보지 않았어요. 한국어 통화에서 잘 듣는지는 직접 녹음으로 시험해야 알아요. 녹음은 손님에게 알리고 해요.")

d.trouble([["이미지를 확인할 수 없다고 답해요", "글만 받는 모델이거나 경로가 틀렸어요", "vision과 Added image 줄을 봐요"],
           ["File … does not exist", "파이썬에 넘긴 경로에 파일이 없어요", "ls img로 이름을 봐요"],
           ["숫자가 줄줄이 나와요", "임베딩 모델에 말을 걸었어요", "completion이 있는 모델을 써요"],
           ["답이 한참 뒤에 나와요", "생각 글이 켜져 있어요", "think=False로 꺼요"],
           ["사람이 다시 봐요", "읽은 값이나 영수증이 틀렸어요", "사진과 품목을 견줘요"],
           ["model 'qwen3.5:2b' not found", "모델을 받지 않았어요", "ollama pull qwen3.5:2b"]],
          "오늘 만난 문제를 찾는 표예요. 첫 줄이 가장 헷갈려요. 같은 답이 두 가지 까닭으로 나와요. 모델에 vision이 없거나, 경로가 틀려서 사진이 안 들어갔거나예요. ollama show와 Added image 줄로 나눠서 봐요.", fs=26, rowh=104)
d.recap([("종류를 확인할 때", "ollama show", "Capabilities의 vision, embedding", SEE), ("터미널에서 사진을 물을 때", "'./경로 질문'", "ollama run qwen3.5:2b './img/a.png 질문'", IN), ("파이썬에서 사진을 넣을 때", "images=", '"images": ["img/receipt_cafe.png"]', IN),
         ("값을 정해진 모양으로 받을 때", "format=", "Receipt.model_json_schema()", SEE), ("생각 글을 끌 때", "think=False", "터미널에서는 --think=false", GRAY), ("읽은 값을 확인할 때", "sum()", "품목을 더해 합계와 견주기", OK)],
        "글을 쓰지 않고 정해 둔 답에서 고르기만 하는 decision 모델로 문의를 나눠요.",
        "오늘 배운 것을 쓸 때로 모았어요. 종류는 Capabilities로 확인하고, 사진은 터미널에서는 경로로, 파이썬에서는 images로 넣어요. 읽은 값은 코드로 검산해요. 다음 강의에서는 글을 만들지 않는 모델을 써요. 정해 둔 선택지마다 확률을 돌려줘서, 애매한 문의를 사람에게 넘길 수 있어요.")
d.cheatsheet("모델 종류와 사진 읽기", ("종류", SEE, [("글 생성", "답, 요약, 고쳐 쓰기"), ("글과 사진", "vision. 사진을 보고 답하기"), ("소리까지", "녹음을 듣고 답하기"), ("OCR", "사진 속 글자 옮기기"), ("임베딩", "숫자로 바꿔 비슷한 글 찾기"), ("decision", "정해 둔 답에서 고르기")]),
             ("사진 읽기", IN, [("ollama show", "vision이 있는지 확인"), ("'./경로 질문'", "터미널. Added image를 확인"), ('"images"', "파이썬. 경로 리스트"), ("format=", "Pydantic 스키마로 모양 고정"), ("think=False", "생각 글 끄기"), ("검산", "품목 합과 적힌 합계 견주기. 수량은 못 잡아요"), ("실제 사진", "20장쯤 옮겨 적고 견주기")]),
             "한 장 요약이에요. 왼쪽은 모델 종류, 오른쪽은 사진을 읽을 때 쓰는 것이에요. 할 일을 적고, 넣을 것과 받을 것을 정하고, 왼쪽에서 종류를 골라요.", kw=(240, 260))

ORDER = ["cover", "toc", "blind", "sees", "big", "kinds", "caps", "embed", "pull", "path", "shape", "call", "run", "check", "catch", "typo", "name", "photo", "j_receipt", "j_search", "j_call", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", IN, "들어가기", "blind", "big"), ("Search", SEE, "모델 종류", "kinds", "embed"), ("Code", BL, "터미널에서 사진 묻기", "pull", "path"), ("Tool", OK, "파이썬으로 영수증 읽기", "shape", "catch"), ("Warning", ERR, "오류와 함정", "typo", "photo"), ("Settings", PUR, "실제 상황", "j_receipt", "j_call")],
         "순서예요. 쓰던 모델이 사진을 못 보는 장면에서 시작해요. 모델 종류를 나누고, 터미널에서 사진을 물어본 다음, 파이썬으로 영수증을 읽어요. 합계는 코드로 검산해요. 마지막으로 자주 만나는 함정과 실제 상황을 봐요.")
