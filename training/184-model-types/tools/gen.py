"""Generates every slide of "모델 종류와 멀티모달" (로컬 모델 골라 쓰기 1강) and slides/deck.json.

Story: the model used so far cannot read a photo. Part 1 shows that and the idea: kinds differ by what goes in and what
comes out. Part 2 names the kinds and reads Capabilities. Part 3 asks about a receipt on the terminal. Part 4 reads the
receipt into a Pydantic shape and adds the items up in code, which finds a misprinted total but not a wrong quantity.
Part 5 is what goes wrong (a wrong path, an example in the prompt that broke another receipt, real photos). Part 6 picks
a kind for three jobs.

Every terminal line is real: tools/gen_responses.py ran qwen3.5:2b on Ollama 0.40.25 with ollama (Python) 0.6.5 on a
4-CPU Linux server, 2027-01-02. The receipts are drawings (tools/draw.js), not photographs.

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
RUNN = " 오늘 화면의 터미널 출력은 2027년 1월 2일에 리눅스 서버의 Ollama 0.40.25로 실제로 받은 결과예요."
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
art = [img("receipt_shop.png", 1140, 210, 320, 1, "#5FD3D9"),
       p("position:absolute;left:1510px;top:330px;font-size:34px;font-weight:700;color:#F2B66D;white-space:nowrap", "사진을 넣으면", fade(1)),
       p(f"position:absolute;left:1510px;top:400px;font-family:{MONO};font-size:46px;font-weight:700;color:#7EE787;white-space:nowrap", "14,000원", fade(2))]
d.cover(["모델 종류와", "멀티모달"], ["사진을 읽는 모델을 고르고", "읽은 금액을 코드로 확인해요"], art,
        "지금까지 쓴 모델은 글만 입력받았어요. 오늘은 사진도 입력받는 모델로 영수증을 읽어요. 영수증 사진을 넣고 날짜, 품목, 합계를 우리가 정한 형식으로 받은 다음, 품목 금액을 코드로 더해서 합계와 같은지 확인해요. 그전에 모델에는 어떤 종류가 있고, 내가 받은 모델이 사진을 읽을 수 있는지는 어디에서 확인하는지부터 볼게요.")

# ===== part 1
o = d.page("blind", "1. 들어가기", "지금까지 쓰던 모델은 영수증 사진을 읽지 못했어요")
R1 = O("184-01").split(". 따라서")[0] + "."
CUTP = "내용을 "
o.append(img("receipt_shop.png", 96, 200, 420, None))
t = term("blind", [("cmd", f"ollama run {Q4B} \\"), ("cmd2", "    './img/receipt_shop.png 합계가 얼마예요?'"), ("out", R1.split(CUTP)[0] + CUTP.strip()), ("out", R1.split(CUTP)[1]), ("dim", "… (뒤에 이어진 설명은 줄였어요)")], x=560, w=1264, fs=34)
o += [t.html(), t.under(1, 1, "./img/receipt_shop.png", IN), t.mark(2, 3, "직접 확인하거나 분석할 수 없습니다.", ERR)]
o.append(caption(200 + t.h + 50, "글만 입력받는 모델이라 사진 경로를 글자로만 읽었어요.", 3, x=560, w=1264))
d.save("blind", o, '문구 쇼핑몰의 회계 담당자는 월말마다 영수증을 보면서 날짜와 품목, 합계를 표에 옮겨 적어요. 이 일을 모델에 맡기려고 지금까지 쓰던 qwen3 4b에 사진 경로와 질문을 넣었어요. 모델은 파일이나 이미지의 내용을 확인할 수 없다고 답했어요. 글만 입력받는 모델이라 사진 경로도 글자로만 읽은 거예요. 여기서는 못 읽는다고 답했지만, 모델이나 질문에 따라서는 사진을 본 것처럼 답을 지어낼 수도 있어요. 화면의 영수증은 수업에 쓰려고 그린 그림이에요.' + RUNN, part=("p1", "들어가기"))

o = d.page("sees", "1. 들어가기", "사진을 입력받는 모델은 합계를 맞게 답했어요")
o.append(img("receipt_shop.png", 96, 200, 420, None))
t = term("sees", [("cmd", "ollama run qwen3.5:2b --think=false \\"), ("cmd2", "    './img/receipt_shop.png 합계가 얼마예요?"), ("cmd2", "     한 문장으로 답해 주세요.'"), ("ok", O("184-03").split("\n")[0])], x=560, w=1264, fs=34)
o += [t.html(), t.mark(1, 0, "qwen3.5:2b", SEE), t.ring(2, 3, "14,000원", OK)]
o.append(outline(2, 150, 416, 312, 58, OK, 5, 8))
o.append(caption(200 + t.h + 50, "모델만 바꿨어요. 입력할 정보를 지원하는 종류인지 먼저 확인해요.", 3, x=560, w=1264))
d.save("sees", o, '사진은 그대로 두고 모델을 qwen3.5 2b로 바꿨더니 합계가 14,000원이라고 맞게 답했어요. 한 문장으로 답해 달라는 말도 질문에 추가했어요. 2b는 앞에서 쓴 4b보다 파라미터가 적은데도 사진을 입력받는 모델이라 합계를 맞게 답했어요. 그래서 모델의 크기를 비교하기 전에, 내가 넣을 정보를 지원하는 종류인지 먼저 확인해야 해요. 명령을 적는 방법은 3파트에서 배워요.')

o = d.page("big", "1. 들어가기", "입력과 결과에 따라 모델의 종류를 나눠요")
for k, (n, s_) in enumerate((("글", "질문, 문서"), ("사진", "영수증, 상자"), ("소리", "통화, 회의"))):
    o.append(nbox(96, 230 + k * 190, 400, 150, n, IN, s_, order=1, fs=40, mono=False))
    o.append(arrow(512, 305 + k * 190, 704, 495 + (k - 1) * 40, GRAY, 2, 5, 16))
o.append(nbox(720, 395, 440, 200, "모델", SEE, "모델마다 지원하는 입력이 달라요", order=2, fs=42, mono=False))
for k, (n, s_, c_) in enumerate((("글", "답, 요약, JSON", INK), ("숫자", "비슷한 글 찾기", EMB), ("확률", "선택지에서 고르기", DEC))):
    o.append(arrow(1176, 495 + (k - 1) * 40, 1368, 305 + k * 190, GRAY, 3, 5, 16))
    o.append(nbox(1384, 230 + k * 190, 440, 150, n, c_, s_, order=3, fs=40, mono=False))
o.append(caption(850, "입력이 두 가지 이상인 모델을 멀티모달 모델이라고 해요. 오늘은 글과 사진을 넣어요.", 4))
d.save("big", o, '왼쪽은 입력, 오른쪽은 결과예요. 글만 입력받는 모델도 있고, 사진이나 소리까지 입력받는 모델도 있어요. 글, 사진, 소리처럼 형태가 다른 정보를 두 가지 이상 입력받는 모델을 멀티모달 모델이라고 해요. 결과도 모델마다 달라요. 대부분은 글로 답하지만, 임베딩 모델은 숫자를 출력하고, 다음 강의에서 배울 decision 모델은 선택지마다 확률을 매겨요. 그래서 모델을 고를 때는 무엇을 입력하고 어떤 결과를 받아야 하는지부터 적어요.')

# ===== part 2
o = d.page("kinds", "2. 모델 종류", "모델 여섯 종류의 입력과 하는 일")
R = [["글 생성", "글", "답, 요약, 고쳐 쓰기", "granite4.2:3b", "2.2GB"], ["글과 사진", "글, 사진", "사진을 보고 답하기", "qwen3.5:2b", "2.7~3.1GB"], ["글, 사진, 소리", "글, 사진, 소리", "녹음한 내용에도 답하기", "gemma4:e2b", "4.3~7.5GB"],
     ["문서 읽기(OCR)", "사진", "사진 속 글자 옮기기", "glm-ocr", "1.8~2.7GB"], ["임베딩", "글", "비슷한 글 찾기", "embeddinggemma-2", "0.3~1.5GB"], ["decision", "글, 사진", "선택지마다 확률 매기기", "d3:2b", "3.1~3.2GB"]]
o.append(table(96, 196, 1728, [("종류", 340), ("입력", 300), ("하는 일", 440), ("예", 380), ("파일 크기", 268)], R, fs=30, rowh=96, colors={(1, 0): SEE, (4, 0): EMB, (5, 0): DEC}, mono_cols=(3,), attrs=STAGGER(1, 90)))
o.append(caption(880, "새 모델이 자주 나오니, 종류를 먼저 정하고 모델은 쓸 때 다시 찾아요.", 2))
o.append(caption(930, "2026-12-23에 Ollama 라이브러리에서 확인했어요. 크기는 컴퓨터와 압축 방식에 따라 달라요.", 2, color=GRAY, size=24))
d.save("kinds", o, '모델을 여섯 종류로 나눴어요. 글 생성 모델은 지금까지 써 온 종류이고, 오늘은 둘째 줄의 글과 사진을 입력받는 모델을 써요. 소리까지 입력받는 모델도 있고, 사진 속 글자를 글로 옮기는 문서 읽기 모델도 있어요. 임베딩 모델은 글의 뜻을 숫자로 바꿔서 비슷한 글을 찾을 때 쓰고, RAG 2강에서 배워요. decision 모델은 다음 강의에서 써요. 모델 이름과 크기는 2026년 12월 23일에 확인한 값이에요. 이 가운데 수업에서 직접 실행한 것은 qwen3.5 2b와 d3이고, 임베딩은 표와 다른 모델로 실행했어요.', part=("p2", "모델 종류"))

o = d.page("caps", "2. 모델 종류", "ollama show의 Capabilities에서 종류 확인하기")
CAPS = [("completion", "글로 답하기"), ("vision", "사진 입력"), ("embedding", "숫자로 바꾸기"), ("decision", "확률 매기기")]
show = lambda k: [l.strip() for l in O(k).split("\n")]  # noqa: E731
MODELS = [("qwen3:4b", show("184-09")), ("qwen3.5:2b", show("184-02")), ("qwen3-embedding", show("184-06")), ("d3:2b", show("184-15"))]
rows, col = [], {}
for r_, (n, have) in enumerate(MODELS):
    line = [n]
    for c_, (cap, _) in enumerate(CAPS):
        yes = cap in have
        line.append("있음" if yes else "없음")
        col[(r_, c_ + 1)] = [INK, SEE, EMB, DEC][c_] if yes else "#B8BEC9"
    rows.append(line)
o.append(table(96, 200, 1728, [("모델", 520)] + [(c_, 302) for c_, _ in CAPS], rows, fs=36, rowh=112, colors=col, mono_cols=(0,), attrs=STAGGER(1, 110)))
for k, (_, ko) in enumerate(CAPS):
    o.append(put(616 + k * 302, 770, 290, ko, 28, [INK, SEE, EMB, DEC][k], order=2))
o.append(caption(850, "아직 받지 않은 모델은 라이브러리 페이지에서 vision 표시를 찾아요.", 3))
o.append(why("지원하지 않는 입력을 넣어도 오류 없이 답할 때가 있어서 먼저 확인해요", 3))
d.save("caps", o, '모델 이름만 봐서는 사진을 입력할 수 있는지 알기 어려워요. 받아 둔 모델이라면 ollama show를 실행해서 Capabilities를 봐요. 표는 네 모델에서 실제로 확인한 값이에요. qwen3 4b에는 vision이 없어서 첫 장면에서 사진을 읽지 못했어요. qwen3.5 2b에는 vision이 있어요. 임베딩 모델에는 completion이 없어서 글로 답하지 않아요. d3에는 decision과 vision이 있어요. 실행하면 tools와 thinking도 나오는데, 오늘 모델을 고를 때는 보지 않아서 표에서 뺐어요.')

o = d.page("embed", "2. 모델 종류", "임베딩 모델은 답 대신 숫자를 출력해요")
t = term("embed", [("cmd", "ollama run qwen3-embedding:0.6b '스프링노트'"), ("out", ",".join(O("184-07").split(",")[:6]) + ", …")], fs=32, lh=1.8)
o += [t.html()]
y = 200 + t.h + 60
o.append(nbox(96, y, 380, 150, "스프링노트", IN, "글 하나", order=1, fs=40, mono=False))
o.append(arrow(492, y + 75, 664, y + 75, GRAY, 1, 6, 18))
o.append(nbox(680, y, 520, 150, "숫자 1,024개", EMB, "글의 뜻을 나타내요", order=2, fs=40, mono=False))
o.append(arrow(1216, y + 75, 1388, y + 75, GRAY, 2, 6, 18))
o.append(nbox(1404, y, 420, 150, "비슷한 글 찾기", OK, "숫자를 비교해요", order=3, fs=36, mono=False))
o.append(caption(y + 200, "질문에는 답하지 못해요. 비슷한 글을 찾는 방법은 RAG 2강에서 배워요.", 3))
d.save("embed", o, '임베딩 모델에 스프링노트를 넣으면 답 대신 숫자가 길게 나와요. 1,024개 가운데 앞의 여섯 개만 화면에 옮겼어요. 뜻이 비슷한 글은 숫자도 비슷하게 나와서, 이 숫자를 비교하면 비슷한 글을 찾을 수 있어요. 내려받은 횟수가 많다고 임베딩 모델을 받아서 질문하면 이렇게 숫자만 나와요. 고장 난 것은 아니고, 원래 글로 답하지 않는 모델이에요. 이 출력은 qwen3-embedding 0.6b로 받았고, 쓰는 방법은 RAG 과목에서 배워요.')
assert "1024" in O("184-06")

# ===== part 3
o = d.page("pull", "3. 터미널에서 사진으로 질문하기", "모델을 받고 vision 확인하기")
S2 = O("184-02").split("\n")
i0 = S2.index("  Capabilities")
t = term("pull", [("cmd", "ollama pull qwen3.5:2b"), ("cmd", "ollama show qwen3.5:2b"), ("dim", "… (앞뒤는 줄였어요)")] + [("out", l) for l in S2[i0:i0 + 7]], fs=34)
o += [t.html(), t.mark(1, t.find("vision"), "vision", SEE), t.tag(1, t.find("vision"), "사진을 입력받아요", SEE), t.box(2, t.find("default"), "true", IN), t.tag(2, t.find("default"), "추론 과정이 기본으로 켜져 있어요", IN)]
o.append(caption(200 + t.h + 50, "파일은 2.7~3.1GB예요. 답만 필요할 때는 --think=false로 추론 과정을 꺼요.", 3))
d.save("pull", o, '오늘 쓸 모델은 qwen3.5 2b예요. 파일 크기는 컴퓨터에 따라 2.7GB에서 3.1GB 사이예요. 받은 다음 ollama show를 실행하면 Capabilities에 vision이 있어요. 아래 thinking의 default는 true예요. 답하기 전에 추론 과정을 길게 쓰는 것이 기본이라는 뜻이에요. 영수증에서 값을 옮기는 일에는 필요하지 않아서 오늘은 모두 끄고 써요.', part=("p3", "터미널에서 사진으로 질문하기"))

o = d.page("path", "3. 터미널에서 사진으로 질문하기", "사진 경로는 질문과 같은 따옴표 안에 적어요")
t = term("path", [("cmd", "ollama run qwen3.5:2b --think=false \\"), ("cmd2", "    './img/receipt_shop.png 합계가 얼마예요? 한 문장으로 답해 주세요.'")] + [("out", "Added image './img/receipt_shop.png'"), ("ok", O("184-03").split("\n")[0])], fs=36, lh=1.9)
o += [t.html(), t.mark(1, 1, "./img/receipt_shop.png", IN), t.tag(3, 2, "사진이 들어갔다는 표시", SEE), t.mark(4, 3, "14,000원", OK)]
y = 200 + t.h + 50
o.append(table(96, y, 1728, [("경로를 적는 법", 760), ("예", 968)], [["현재 폴더에서 시작하는 경로에는 ./를 붙여요", "./img/receipt_shop.png"], ["사진 형식은 png, jpg, webp를 써요", "./img/receipt.jpg"]], fs=30, rowh=80, mono_cols=(1,), attrs=STAGGER(5)))
o.append(why("Added image가 안 나오면 사진이 들어가지 않은 거예요. 경로를 확인해요", 6))
d.save("path", o, '터미널에서는 질문 안에 사진의 경로를 적어요. Ollama가 경로를 찾아 파일을 사진으로 넣어 줘요. 현재 폴더에서 시작하는 경로에는 점과 슬래시를 붙여요. 사진이 들어가면 답보다 먼저 Added image가 나와요. 이 줄이 없으면 모델이 사진 없이 답한 거예요. 파일을 터미널 창으로 끌어다 놓아도 경로가 입력돼요.')

# ===== part 4
o = d.page("shape", "4. 파이썬으로 영수증 읽기", "받을 값을 Pydantic 클래스로 적어요")
o.append(img("receipt_wrong.png", 1330, 200, 494, None))
c = Code(96, 200, 1180, cut("class Item", "\n\n\ndef read_receipt"), title="receipt.py", fs=34, sid="shape", path="~/llm-shop")
o += [c.html(), c.mark(1, c.find("store: str"), "store: str", IN), c.mark(1, c.find("date: str"), "date: str", IN), c.mark(2, c.find("items: list"), "items: list[Item]", SEE), c.mark(3, c.find("total: int"), "total: int", OK)]
o += [outline(1, 1500, 256, 160, 90, IN, 4, 8), outline(2, 1402, 362, 354, 100, SEE, 4, 8), outline(3, 1402, 482, 354, 56, OK, 4, 8)]
o.append(caption(200 + c.h + 50, "금액은 int로 받아요. 9,000원 같은 글자로 받으면 바로 더하지 못해요.", 4, w=1180))
d.save("shape", o, '터미널에서는 합계를 문장으로 받았는데, 여러 장을 표로 모으려면 값이 항상 같은 형식이어야 해요. LLM API와 프롬프팅 5강에서 한 것처럼 받을 값을 Pydantic 클래스로 적어요. Item은 품목 한 줄이고 Receipt는 영수증 한 장이에요. 품목은 여러 개라서 리스트로 받고, 금액은 바로 더할 수 있게 int로 적었어요. 오른쪽은 이 파트의 끝에서 읽을 영수증이에요. 클래스에 적은 이름과 영수증에서 그 값이 있는 자리를 같은 색으로 표시했어요.', part=("p4", "파이썬으로 영수증 읽기"))

o = d.page("call", "4. 파이썬으로 영수증 읽기", "messages에 images를 추가해서 사진을 넣어요")
c = Code(96, 200, 1728, cut("def read_receipt", "\n\n\ndef check"), title="receipt.py", fs=32, sid="call", path="~/llm-shop", lh=1.5)
o += [c.html(), c.mark(1, c.find('"images"'), '"images": [path]', IN), c.tag(1, c.find('"images"'), "사진 경로 리스트", IN), c.mark(2, c.find("format="), "format=Receipt.model_json_schema()", SEE), c.tag(3, c.find("think=False"), "추론 과정 끄기", GRAY), c.under(4, c.find("num_ctx"), '"num_ctx": 4096', GRAY)]
o.append(why("format으로 형식을 정하면 설명이 섞이지 않아서 값을 바로 계산에 써요", 5))
d.save("call", o, '앞 과목에서 쓴 ollama.chat에 images를 추가했어요. 값은 사진 경로를 담은 리스트이고, 패키지가 파일을 읽어서 보내요. format에는 방금 만든 Receipt의 JSON 스키마를 넣어요. qwen3.5는 추론 과정이 기본으로 켜져 있어서 think를 False로 정했어요. temperature는 0으로 낮췄어요. Ollama 문서도 형식이 정해진 결과를 더 일정하게 받으려면 낮추라고 안내해요. num_ctx 4096은 이 영수증 한 장을 읽기에 충분했어요. 마지막 줄에서는 받은 글을 검사해서 Receipt로 바꿔요. PROMPT는 파일 위쪽에 적어 둔 프롬프트예요.')

o = d.page("run", "4. 파이썬으로 영수증 읽기", "금액은 맞게 읽었지만 수량을 틀렸어요")
o.append(img("receipt_shop.png", 96, 200, 420, None))
L4 = O("184-04").split("\n")[:5]  # the rest is uv installing Python
t = term("run", [("cmd", "uv run receipt.py img/receipt_shop.png")] + [("out", l) for l in L4[:-1]] + [("ok", L4[-1])], x=560, w=1264, fs=36, lh=1.85)
o += [t.html(), t.mark(1, 1, "우리 문구", IN), t.mark(2, 2, "9,000원", SEE), t.mark(2, 3, "5,000원", SEE), t.mark(3, 4, "14,000원", OK), t.box(4, 2, "1개", ERR)]
o.append(caption(200 + t.h + 50, "스프링노트 2개를 1개로 읽었어요. 금액의 합은 맞아서 검산은 통과했어요.", 4, x=560, w=1264))
d.save("run", o, 'receipt.py로 첫 영수증을 읽었어요. 쇼핑몰 이름과 금액, 합계는 사진과 같아요. 영수증에 날짜가 없어서 모델이 날짜를 빈 글자로 답했고, 코드가 날짜 없음이라고 출력했어요. 그런데 수량이 틀렸어요. 사진에는 스프링노트 2라고 적혀 있는데, 모델은 숫자 2까지 상품 이름에 넣고 수량을 1개로 답했어요. 그래도 금액을 더한 값은 합계와 같아서 마지막 줄에는 맞아요라고 나왔어요. 수량을 고치는 방법은 5파트에서 다뤄요.')
assert "날짜 없음" in L4[0] and L4[-1] == "맞아요" and "스프링노트 2 1개" in L4[1], L4

o = d.page("check", "4. 파이썬으로 영수증 읽기", "합계는 코드로 다시 더해서 확인해요")
c = Code(96, 200, 1728, cut("def check", "\n\n\nif __name__"), title="receipt.py", fs=34, sid="check", path="~/llm-shop")
o += [c.html(), c.mark(1, c.find("added = "), "sum(item.amount for item in receipt.items)", SEE), c.mark(2, c.find("return added"), "added == receipt.total", OK)]
y = 200 + c.h + 70
o.append(nbox(96, y, 620, 170, "9,000 + 5,000", SEE, "코드로 더한 값", order=1, fs=40))
o.append(put(740, y + 48, 120, "=", 60, OK, 900, 2, "center"))
o.append(nbox(884, y, 460, 170, "14,000", OK, "사진에 적힌 합계", order=2, fs=40))
o.append(caption(y + 220, "두 값이 같으면 저장하고, 다르면 사람이 사진을 확인해요.", 3))
d.save("check", o, '영수증에는 품목 금액과 합계가 모두 적혀 있어서, 금액을 더해 보면 맞게 읽었는지 확인할 수 있어요. 이 계산을 check 함수에 적었어요. 덧셈은 모델에게 묻지 않고 파이썬으로 해요. 두 값이 다르면 모델이 숫자를 잘못 읽었거나 영수증이 잘못 찍힌 거예요. 어느 쪽인지는 코드로 알 수 없으니 사람이 사진을 확인해요. 할인이나 배송비를 따로 적은 영수증이라면 그 금액도 계산에 넣어야 해요.')

o = d.page("catch", "4. 파이썬으로 영수증 읽기", "검산으로 합계가 틀린 영수증을 찾았어요")
o.append(img("receipt_wrong.png", 96, 200, 420, None))
L10 = O("184-10").split("\n")
t = term("catch", [("cmd", "uv run receipt.py img/receipt_wrong.png")] + [("out", l) for l in L10[:-1]] + [("err", L10[-1])], x=560, w=1264, fs=36, lh=1.85)
o += [outline(1, 160, 438, 294, 48, ERR, 5, 8), t.html(), t.mark(1, 4, "16,500원", ERR), t.mark(2, 4, "15,500원", OK), t.ring(3, 5, "사람이 다시 봐요", ERR), t.box(4, 3, "스탯프", IN)]
o.append(caption(200 + t.h + 50, "스탬프를 스탯프로 잘못 읽은 것은 금액 검산으로 찾지 못해요.", 4, x=560, w=1264))
d.save("catch", o, '일부러 합계를 틀리게 그린 영수증이에요. 9,000원과 6,500원을 더하면 15,500원인데 16,500원이 찍혀 있어요. 모델은 적힌 대로 16,500원이라고 읽었고, 코드가 품목 금액을 더해서 1,000원이 다르다는 것을 찾았어요. 그래서 사람이 확인하라는 결과가 나왔어요. 검산으로 찾지 못한 실수도 있어요. 사진에는 스탬프라고 적혀 있는데 모델은 스탯프라고 읽었어요. 금액만 비교하는 검산으로는 이름이 틀린 것을 알 수 없으니, 회사에서는 읽은 이름이 상품 테이블에 있는지도 확인해야 해요.')
assert "16,500" in L10[3] and "15,500" in L10[3] and "스탯프" in L10[2]

# ===== part 5
o = d.page("typo", "5. 오류와 틀린 값", "터미널에서는 파일 이름이 틀려도 오류가 나오지 않아요")
t1 = term("typo", [("cmd", "ollama run qwen3.5:2b --think=false \\"), ("cmd2", "    './img/receipt_shope.png 합계가 얼마예요? 한 문장으로 답해 주세요.'"), ("err", O("184-08"))], fs=31, lh=1.8)
o += [t1.html(), t1.box(1, 1, "receipt_shope", ERR)]
t2 = term("typo", [("cmd", "uv run receipt.py img/receipt_shope.png"), ("dim", "… (앞은 줄였어요)"), ("err", O("184-14").split(": ", 2)[2])], y=200 + t1.h + 40, fs=31, lh=1.8, title="파이썬에서 파일 이름을 틀렸을 때")
o += [f"<div{rise(3)}>" + t2.html() + "</div>"]
o.append(caption(200 + t1.h + 40 + t2.h + 50, "터미널에서는 Added image가 나왔는지 확인해요. 파이썬에서는 오류가 나요.", 4))
d.save("typo", o, '파일 이름에 e를 하나 더 적었어요. 터미널에는 이미지 파일이 없다는 문장이 나왔지만, Ollama의 오류 메시지가 아니라 모델이 쓴 답이에요. 경로가 글자로 전달돼서 모델이 사진 없이 답했어요. 실행할 때마다 답이 달라질 수 있으니, 사진이 들어갔는지는 Added image로 확인해요. 파이썬 패키지는 파일이 없으면 모델에 요청하기 전에 오류를 내고 멈춰요. 그래서 여러 장을 처리할 때는 파이썬으로 하는 편이 실수를 찾기 쉬워요.', part=("p5", "오류와 틀린 값"))

o = d.page("name", "5. 오류와 틀린 값", "예시를 넣었더니 점토 1개가 200개로 바뀌었어요")
N = [l.strip().split(" / ") for l in O("184-16").split("\n")]
B, A = N[1:4], N[5:8]
t = term("name", [("cmd", "uv run names.py")], fs=30)
o.append(t.html())
y = 200 + t.h + 36
o.append(table(96, y, 1728, [("영수증에 적힌 줄", 480), ("고치기 전 이름", 400), ("수량", 160), ("예시를 넣은 뒤 이름", 448), ("수량", 240)],
               [[w, B[k][0], B[k][1], A[k][0], A[k][1]] for k, w in enumerate(["스프링노트 2", "볼펜 1", "점토 200g 1"])], fs=34, rowh=96,
               colors={(0, 2): ERR, (0, 4): ERR, (2, 2): OK, (2, 4): ERR}, attrs=STAGGER(1, 110)))
y += 96 * 4 + 44
with open(os.path.join(SRC, "names.py"), encoding="utf-8") as f:
    HINT = [l for l in f.read().split("\n") if l.startswith("HINT")][0]
c = Code(96, y, 1728, HINT, title="names.py", fs=fit_fs([("out", HINT)], 1700, 32), sid="name")
o += [f"<div{rise(2)}>" + c.html() + "</div>"]
o.append(caption(y + c.h + 36, "금액은 그대로라 합계 검산을 통과해요. 프롬프트를 고치면 모든 사진을 다시 시험해요.", 3))
d.save("name", o, 'format으로는 값의 형식만 맞출 수 있어요. 스프링노트 2개를 1개로 잘못 읽어도 정수라서 그대로 통과해요. 그래서 수량을 이름에서 빼라는 말과 예시를 프롬프트에 넣고 다시 실행했는데, 스프링노트와 볼펜의 결과는 바뀌지 않았어요. 오히려 맞게 읽던 점토 200g 한 개를 200개로 읽었어요. 금액은 15,000원 그대로라서 합계 검산도 통과해요. 프롬프트를 고친 뒤에는 틀렸던 사진만 보지 말고, 가지고 있는 사진을 모두 다시 넣어서 비교해요. 이 영수증처럼 수량이 항상 이름 끝에 있으면, 마지막 숫자를 코드로 나누는 편이 결과가 일정해요. 코드는 해설 교안의 실습 7번에 있어요.')
assert B[0] == ["스프링노트 2", "1개"] and A[0] == B[0] and A[1] == B[1] and B[2][1] == "1개" and A[2][1] == "200개", N

o = d.page("photo", "5. 오류와 틀린 값", "업무에 쓰기 전에 실제 영수증으로 시험해요")
R = [["수업에서 읽은 사진", "반듯하게 그린 영수증 그림 세 장", "금액은 맞고 수량은 틀렸어요"], ["시험하지 않은 사진", "구김, 그림자, 흐린 잉크, 손글씨", "우리 영수증으로 시험해요"], ["함께 찍히는 개인정보", "카드 번호 일부, 전화번호, 이름", "보관 기간을 정하고 지워요"]]
o.append(table(96, 210, 1728, [("구분", 420), ("내용", 720), ("결과와 할 일", 588)], R, fs=34, rowh=130, colors={(0, 2): INK, (1, 2): IN, (2, 2): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(760, "실제 영수증 20장쯤에 사람이 정답을 적고, 모델이 읽은 값과 비교해요.", 2))
d.save("photo", o, '오늘 쓴 영수증 세 장은 글자가 또렷하고 줄이 반듯한 그림이에요. 이 그림에서도 수량과 이름을 틀렸어요. 실제 사진은 구겨지고 그림자가 지고 잉크가 흐려서 더 어려울 수 있는데, 수업에서는 시험하지 않았어요. 업무에 쓰기 전에 실제 영수증을 20장쯤 골라 사람이 정답을 적고, LLM API와 프롬프팅 6강에서 평가셋으로 채점한 것처럼 모델의 결과와 비교해요. 영수증에는 카드 번호 일부나 전화번호가 찍혀 있기도 해요. 개인정보 보호법에 따르면 개인정보는 필요한 만큼만 수집하고, 필요 없어지면 지체 없이 지워야 해요. 표에 필요 없는 값은 받지 않고, 사진의 보관 기간은 회사의 회계, 개인정보 담당자에게 확인해서 정해요.')

# ===== part 6
def job(sid, title, rows, pick, color, line, notes, **kw):
    o = d.page(sid, "6. 업무에 적용하기", title)
    o.append(table(96, 210, 1100, [("정할 것", 340), ("내용", 760)], rows, fs=34, rowh=122))
    o.append(nbox(1264, 260, 560, 220, pick, color, None, order=1, fs=44, mono=False))
    o.append(put(1264, 520, 560, line, 32, INK, 700, 2))
    d.save(sid, o, notes, **kw)


job("j_receipt", "영수증 정리에는 사진을 읽는 모델과 검산을 함께 써요", [["입력", "휴대폰으로 찍은 영수증 사진"], ["받을 값", "날짜, 품목, 합계, 환불 여부"], ["틀렸을 때", "장부의 금액이나 수량이 달라요"], ["확인", "금액 검산, 상품 이름 비교"]], "글과 사진", SEE, "검사를 통과하면 저장하고, 아니면 담당자가 사진을 확인해요.",
    "오늘 만든 영수증 정리예요. 사진을 넣고 정해진 형식의 값을 받아야 하니 글과 사진을 입력받는 모델을 골라요. 사진 속 글자를 옮기기만 하면 되는 일이라면 문서 읽기 모델도 후보예요. 같은 사진으로 두 종류를 비교해 보고 정해요. 금액은 코드로 검산하고, 상품 이름은 상품 테이블에 있는지 비교해요. 환불했는지도 값으로 받아야 해요. 우리 영수증 한 장에는 환불 완료라고 찍혀 있는데, 이 표시를 빼고 저장하면 고객에게 돌려준 15,000원이 매출에 더해져요.", part=("p6", "업무에 적용하기"))
job("j_search", "비슷한 문의 찾기에는 임베딩 모델을 써요", [["입력", "새로 온 문의"], ["받을 값", "예전 문의 가운데 비슷한 글"], ["틀렸을 때", "관계없는 답장을 참고해요"], ["확인", "찾은 글을 상담원이 읽어요"]], "임베딩", EMB, "새 글을 쓰지 않고 저장된 글을 찾는 일이에요. RAG 과목에서 만들어요.",
    "두 번째는 비슷한 문의에 예전에 어떻게 답했는지 찾는 일이에요. 새 글을 쓰지 않고 저장된 글을 찾으니 임베딩 모델을 써요. 답장까지 쓰려면 찾은 글을 글 생성 모델에 넘겨요. 글을 먼저 찾고 그 글을 넣어 답을 쓰게 하는 방식을 RAG라고 해요. 이 과목이 끝난 다음 RAG 과목에서 만들어요.")
job("j_call", "통화 녹음에는 소리를 입력받는 모델을 찾아요", [["입력", "고객센터 통화 녹음"], ["받을 값", "문의 내용 요약"], ["틀렸을 때", "다른 주문을 처리할 수 있어요"], ["확인", "고객에게 주문 내용을 다시 물어요"]], "소리까지 입력받는 모델", IN, "수업에서는 실행하지 않았어요. 한국어 녹음으로 먼저 시험해요.",
    "세 번째는 고객센터의 통화 녹음을 요약하는 일이에요. 입력이 소리라서 소리를 입력받는 모델을 찾아야 해요. Capabilities에 vision이 있어도 소리까지 입력받는다는 뜻은 아니에요. Gemma 4의 작은 모델처럼 소리까지 입력받는 모델을 쓰거나, 소리를 글로 바꾸는 도구를 먼저 써요. 수업에서는 소리 모델을 실행해 보지 않아서, 한국어 통화를 잘 알아듣는지는 직접 시험해야 해요. 통화를 녹음할 때는 고객에게 알려요.")

d.trouble([["이미지를 확인할 수 없다고 답해요", "글만 입력받거나 경로가 틀렸어요", "vision과 Added image를 확인해요"],
           ["File … does not exist", "파이썬에 넘긴 경로에 파일이 없어요", "ls img로 파일 이름을 확인해요"],
           ["답 대신 숫자가 길게 나와요", "임베딩 모델에 질문했어요", "completion이 있는 모델을 써요"],
           ["답이 나오기까지 오래 걸려요", "추론 과정이 켜져 있어요", "think=False를 넣어요"],
           ["사람이 다시 봐요", "잘못 읽었거나 합계가 틀리게 찍혔어요", "사진과 품목 금액을 비교해요"],
           ["model 'qwen3.5:2b' not found", "모델을 받지 않았어요", "ollama pull qwen3.5:2b"]],
          "오늘 나온 오류와 증상을 모았어요. 첫 번째 증상은 원인이 두 가지예요. 모델이 사진을 지원하지 않거나, 경로가 틀려서 사진이 들어가지 않았어요. ollama show에서 vision을 확인하고, 터미널에 Added image가 나왔는지 봐요. 수량이나 상품 이름을 잘못 읽으면 아무 메시지도 나오지 않아서 이 표에 없어요. 검사하는 코드를 만들고, 사진 몇 장은 사람이 직접 비교해서 찾아요.", fs=26, rowh=104)
d.recap([("입력할 수 있는 종류를 볼 때", "ollama show", "Capabilities의 vision, embedding", SEE), ("터미널에서 사진을 넣을 때", "'./경로 질문'", "ollama run qwen3.5:2b './img/a.png 질문'", IN), ("파이썬에서 사진을 넣을 때", "images=", '"images": ["img/receipt_shop.png"]', IN),
         ("정해진 형식으로 값을 받을 때", "format=", "Receipt.model_json_schema()", SEE), ("추론 과정을 끌 때", "think=False", "터미널에서는 --think=false", GRAY), ("읽은 금액을 검산할 때", "sum()", "품목 금액의 합과 적힌 합계 비교하기", OK)],
        "글을 쓰지 않고 선택지마다 확률을 매기는 decision 모델로 고객 문의를 분류해요.",
        "오늘 배운 것을 상황별로 모았어요. 모델의 종류는 Capabilities로 확인해요. 사진은 터미널에서는 경로로, 파이썬에서는 images로 넣어요. 읽은 금액은 코드로 검산하고, 수량과 이름은 검사하는 코드를 따로 만들어요. 다음 강의에서는 글을 쓰지 않고 선택지마다 확률을 매기는 decision 모델로 고객 문의를 분류해요. 확률이 낮은 문의를 사람에게 넘기는 기준도 정해요.")
d.cheatsheet("모델 종류와 사진 읽기", ("모델 종류", SEE, [("글 생성", "답하기, 요약하기, 고쳐 쓰기"), ("글과 사진", "사진을 보고 답하기. vision으로 확인"), ("소리까지", "녹음한 내용에도 답하기"), ("OCR", "사진 속 글자를 글로 옮기기"), ("임베딩", "글을 숫자로 바꿔 비슷한 글 찾기"), ("decision", "선택지마다 확률 매기기")]),
             ("사진 읽기", IN, [("ollama show", "vision이 있는지 확인하기"), ("'./경로 질문'", "터미널에서 사진 넣기. Added image 확인"), ('"images"', "파이썬에서 사진 넣기. 경로 리스트"), ("format=", "JSON 스키마로 결과의 형식 정하기"), ("think=False", "추론 과정 끄기"), ("검산", "품목 금액의 합과 합계 비교. 수량은 확인 못 해요"), ("실제 사진", "20장쯤 정답을 적고 비교하기")]),
             "한 장 요약이에요. 왼쪽은 모델의 종류이고, 오른쪽은 사진을 읽을 때 쓰는 명령과 코드예요. 모델을 고를 때는 입력할 정보와 받을 결과를 먼저 적고, 왼쪽에서 알맞은 종류를 찾아요.", kw=(240, 260))

ORDER = ["cover", "toc", "blind", "sees", "big", "kinds", "caps", "embed", "pull", "path", "shape", "call", "run", "check", "catch", "typo", "name", "photo", "j_receipt", "j_search", "j_call", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", IN, "들어가기", "blind", "big"), ("Search", SEE, "모델 종류", "kinds", "embed"), ("Code", BL, "터미널에서 사진으로 질문하기", "pull", "path"), ("Tool", OK, "파이썬으로 영수증 읽기", "shape", "catch"), ("Warning", ERR, "오류와 틀린 값", "typo", "photo"), ("Settings", PUR, "업무에 적용하기", "j_receipt", "j_call")],
         "여섯 파트로 진행해요. 지금까지 쓰던 모델이 사진을 읽지 못하는 장면부터 보고, 모델의 종류를 나눠요. 터미널에서 사진을 넣어 질문한 다음, 파이썬으로 영수증을 읽고 합계를 검산해요. 이어서 오류와 틀린 값을 찾고, 마지막에 업무 세 가지에 맞는 모델의 종류를 골라요.")
