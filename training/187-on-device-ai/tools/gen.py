"""Generates every slide of "온디바이스 AI" (로컬 모델 골라 쓰기 4강) and slides/deck.json.

Story: the same question gets its answer from two places, and the page says which. Part 1 shows the two screens and the
flow (check, use, or fall back). Part 2 asks the browser whether a built-in model is there. Part 3 opens server.py as the
fallback and prints who answered. Part 4 reads the phone side (Apple, ML Kit) and the bring-your-own runtimes. Part 5 is
the traps (Korean, first download, OS updates, two errors). Part 6 is three jobs with three different fallbacks.

Every terminal line and screen is real: tools/gen_responses.py ran FastAPI with Ollama 0.40.25 and drove Chromium 160 and
Firefox 162. Screens tagged 흉내 used src/fake-model.js in place of a real built-in model.

Layout rules: one focal object a slide, one caption line, notes explain. Colors: device teal, server purple, errors red,
a value to check orange, done green.
Usage: python3 tools/gen.py slides
"""

import base64
import io
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import llmdeck  # noqa: E402
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "온디바이스 AI", subject="로컬 모델 골라 쓰기", n=4, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
DEV, SRV, ERR, VAL, OK = TEAL, PUR, RED, OR, GR
FAKE = " 이 화면의 내장 모델은 진짜가 아니라 src/fake-model.js로 넣은 흉내예요. 화면 흐름만 보려고 썼어요."

# ===== code coloring for the three languages llmdeck does not know
CTL = {"if", "else", "return", "await", "async", "try", "catch", "throw", "switch", "case", "import", "for", "of", "in"}
KW = {"const", "let", "function", "new", "true", "false", "val", "var"}
TOK = re.compile(r"//.*$|\"(?:[^\"\\]|\\.)*\"|'[^']*'|`[^`]*`|\d[\d.]*|[A-Za-z_$][\w$]*|\s+|.")


def c_line(line):
    toks, out = TOK.findall(line), []
    for i, t in enumerate(toks):
        nxt = next((u for u in toks[i + 1:] if u.strip()), "")
        kind = ("com" if t.startswith("//") else "str" if t[0] in "\"'`" and len(t) > 1 else "num" if t[0].isdigit() else "ctl" if t in CTL else "kw" if t in KW
                else "fn" if nxt == "(" and t[0].isalpha() and t[0].islower() else "cls" if t[0].isalpha() and t[0].isupper() and not t.isupper() else "var" if re.match(r"[A-Za-z_$]", t) else "punc")
        out.append(llmdeck._sp(kind, t))
    return "".join(out) or "&#160;"


llmdeck.LANG.update({"js": ("JS", "#CBCB41", c_line), "swift": ("SWIFT", "#F05138", c_line), "kt": ("KT", "#A97BFF", c_line)})


def src(name, first=None, last=None):
    """Real lines of a src/ file, from the line holding `first` through the line holding `last`."""
    with open(os.path.join(HERE, "..", "src", name), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    a = next(i for i, l in enumerate(lines) if first in l) if first else 0
    b = next(i for i, l in enumerate(lines) if i >= a and (l == last if last in ("}", "};") else last in l)) if last else len(lines) - 1
    return "\n".join(lines[a:b + 1])


# ===== screenshots (tools/out/187-*.png are 760x520 pages at 2x)
CROP = (40, 24, 720, 464)


def shot(name, x, y, w, crop=CROP, attrs=""):
    """Returns (html, height, point) where point(px, py) turns page coordinates into slide coordinates."""
    im = Image.open(os.path.join(HERE, "out", f"187-{name}.png")).convert("RGB").crop(tuple(v * 2 for v in crop))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    k = w / (crop[2] - crop[0])
    h = int((crop[3] - crop[1]) * k)
    uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return (f'<img{attrs} src="{uri}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">',
            h, lambda px, py: (x + (px - crop[0]) * k, y + (py - crop[1]) * k))


def ring(order, pt, x0, y0, x1, y1, color):
    (a, b), (c, d_) = pt(x0, y0), pt(x1, y1)
    return outline(order, round(a), round(b), round(c - a), round(d_ - b), color, 5, 12)


def head(x, y, w, text, color, order=None):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:32px;font-weight:700;color:{color};white-space:nowrap", e(text), rise(order) if order else "")


def side(x, y, w, h_, s_, color, order=None):
    """A short heading with one explaining sentence, stacked in a column."""
    return (f'<div{rise(order) if order else ""}>' + p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:34px;font-weight:700;line-height:1.35;color:{color};word-break:keep-all", e(h_))
            + p(f"position:absolute;left:{x}px;top:{y + 54}px;width:{w}px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", e(s_)) + '</div>')


# ===== cover
art = [p("position:absolute;left:1210px;top:210px;width:400px;height:560px;box-sizing:border-box;border-radius:48px;background:#252C3A;border:6px solid #5FD3D9", "", rise(1)),
       p("position:absolute;left:1210px;top:300px;width:400px;text-align:center;font-size:30px;font-weight:700;color:#DCE6FF", "문의 분류", rise(1)),
       p("position:absolute;left:1260px;top:400px;width:300px;height:130px;box-sizing:border-box;border-radius:18px;background:#0B7285;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:700;color:#FFFFFF", "기기 안의 모델", rise(2)),
       p("position:absolute;left:1210px;top:600px;width:400px;text-align:center;font-size:32px;font-weight:700;color:#7EE787", "내 기기에서 답했어요", rise(3))]
d.cover(["온디바이스 AI"], ["기기 안에 모델이 있는지 확인하고", "없으면 우리 서버가 대신 답해요"], art,
        "지금까지는 내 PC에 Ollama를 깔고 모델을 받아 썼어요. 손님에게 그렇게 해 달라고 할 수는 없어요. 온디바이스는 손님의 휴대폰이나 브라우저 안에서 모델이 도는 방식이에요. 문제는 기기마다 모델이 있기도 하고 없기도 하다는 거예요. 오늘은 먼저 확인하고, 안 되면 우리 서버로 넘기고, 어디서 답했는지 화면에 알려 주는 웹 페이지를 켜 봐요.")

# ===== part 1
o = d.page("two", "1. 들어가기", "같은 문의인데 답한 곳이 달라요")
for k, (nm, c, t_) in enumerate((("none", SRV, "Firefox에서 열었을 때"), ("available", DEV, "내장 모델이 준비됐을 때 (흉내)"))):
    x = 96 + k * 884
    img, h, pt = shot(nm, x, 260, 844, attrs=rise(k + 1))
    o += [head(x, 200, 844, t_, c, k + 1), img, ring(3, pt, 50, 414 + 2 * (k == 0), 236, 448 + 2 * (k == 0), c)]
o.append(caption(260 + h + 50, "페이지는 하나예요. 기기에 쓸 모델이 있는지에 따라 답하는 곳이 바뀌어요.", 3))
d.save("two", o, "왼쪽과 오른쪽은 같은 페이지예요. 주문한 원두가 아직 안 왔다는 문의를 똑같이 넣었고 답도 배송으로 같아요. 다른 것은 맨 아래 줄이에요. 왼쪽 Firefox에는 내장 모델 기능이 없어서 우리 서버가 답했어요. 오른쪽은 브라우저 안의 모델이 준비된 경우라 문의가 기기를 떠나지 않았어요. 손님은 어떤 브라우저로 들어올지 모르니 두 경우를 모두 준비해요." + FAKE.replace("이 화면", "오른쪽 화면"), part=("p1", "들어가기"))

o = d.page("kinds", "1. 들어가기", "기기 안의 모델은 이미 있거나, 앱이 들고 와요")
for k, (h_, c, who, ex, good, bad) in enumerate((("이미 들어 있는 모델", DEV, "운영체제나 브라우저가 관리해요", "Apple Foundation Models, Gemini Nano", "앱이 가벼워요", "없는 기기가 많아요. 모델은 내가 못 골라요"),
                                                  ("앱이 들고 오는 모델", BL, "내가 고른 파일을 앱에 넣어요", "LiteRT-LM, WebLLM, Transformers.js", "모든 기기에서 같은 모델을 써요", "파일이 커서 받는 데 오래 걸려요"))):
    x = 96 + k * 884
    o.append(nbox(x, 220, 844, 170, h_, c, who, order=k + 1, fs=42, mono=False))
    for j, (a_, b_) in enumerate((("예", ex), ("좋은 점", good), ("아쉬운 점", bad))):
        y = 440 + j * 136
        o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:{x}px;top:{y}px;width:180px;font-size:28px;font-weight:700;color:{c}", a_)
                 + p(f"position:absolute;left:{x + 180}px;top:{y}px;width:650px;font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", b_) + '</div>')
o.append(caption(880, "오늘 실습은 왼쪽이에요. 브라우저에 든 모델을 먼저 찾아요.", 3))
d.save("kinds", o, "온디바이스 모델은 들어오는 길이 두 가지예요. 왼쪽은 운영체제나 브라우저에 이미 들어 있는 모델이에요. 아이폰의 Apple Foundation Models, 안드로이드와 Chrome의 Gemini Nano가 여기예요. 내 앱은 불러 쓰기만 하니 가벼워요. 대신 지원하지 않는 기기에는 없고, 어떤 모델을 쓸지 내가 못 정해요. 오른쪽은 내가 고른 모델 파일을 앱에 넣거나 첫 실행 때 받게 하는 방법이에요. 지난 강의처럼 직접 골라 견준 모델을 그대로 쓸 수 있어요. 대신 파일이 커요.")

o = d.page("flow", "1. 들어가기", "확인하고, 답하고, 어디서 답했는지 알려요")
o.append(nbox(96, 440, 400, 170, "1 확인", VAL, "쓸 수 있는 모델이 있나요?", order=1, fs=40, mono=False))
o.append(nbox(760, 260, 460, 170, "2 내 기기", DEV, "문의가 밖으로 안 나가요", order=2, fs=40, mono=False))
o.append(nbox(760, 620, 460, 170, "2 우리 서버", SRV, "문의를 서버로 보내요", order=3, fs=40, mono=False))
o.append(nbox(1464, 440, 360, 170, "3 화면", INK, "답한 곳을 적어요", order=4, fs=40, mono=False))
o += [arrow(506, 490, 750, 350, DEV, 2, 6, 22), arrow(506, 560, 750, 700, SRV, 3, 6, 22), arrow(1230, 350, 1454, 490, DEV, 4, 6, 22), arrow(1230, 700, 1454, 560, SRV, 4, 6, 22)]
o += [label(610, 370, "준비됨", DEV, 2, 28, mono=False), label(610, 676, "나머지", SRV, 3, 28, mono=False)]
o.append(caption(870, "서버로 넘기는 길을 대비책이라고 불러요. 모델이 없는 기기에서도 화면이 멈추지 않아요.", 4))
d.save("flow", o, "오늘 만드는 페이지의 흐름이에요. 먼저 쓸 수 있는 모델이 있는지 물어요. 준비돼 있으면 기기 안에서 답하고, 나머지 경우는 모두 우리 서버로 보내요. 마지막에는 어디서 답했는지 화면에 적어요. 서버로 넘기는 길을 대비책이라고 해요. 대비책이 꼭 서버일 필요는 없어요. 서버로 보내면 안 되는 자료라면 기능을 숨기는 것이 대비책이에요. 6파트에서 봐요.")

# ===== part 2
o = d.page("has", "2. 내장 모델 확인하기", "먼저 LanguageModel이라는 이름이 있는지 봐요")
c = Code(96, 200, 1728, 'console.log("LanguageModel" in window);', title="개발자 도구 콘솔", lang="js", fs=44, sid="has")
o += [c.html(), c.mark(1, 0, '"LanguageModel" in window', VAL)]
y = 200 + c.h + 56
o.append(table(96, y, 1728, [("연 브라우저", 620), ("나온 값", 360), ("뜻", 748)], [["Firefox 162", "false", "기능 자체가 없어요"], ["Safari 엔진 (WebKit 27.2)", "false", "기능 자체가 없어요"], ["Chromium 160", "true", "물어볼 수는 있어요. 모델이 있다는 뜻은 아니에요"]],
               fs=32, rowh=96, attrs=STAGGER(2), colors={(0, 1): ERR, (1, 1): ERR, (2, 1): VAL}, mono_cols=(1,)))
o.append(why("이름이 없는 브라우저에서 바로 부르면 ReferenceError로 화면이 멈춰요", 3))
d.save("has", o, "Chrome은 내장 모델을 LanguageModel이라는 이름으로 내줘요. 브라우저에서는 이런 이름이 window라는 객체에 들어 있어요. in은 왼쪽 이름이 오른쪽 객체에 있는지 물어서 true나 false를 줘요. 실제로 세 브라우저에서 물었더니 Firefox와 Safari 엔진에는 없었어요. Chromium은 true지만 아직 안심하면 안 돼요. 물어볼 창구가 있다는 뜻이지, 모델이 준비됐다는 뜻은 아니에요. 그건 다음 장의 availability로 물어요.", part=("p2", "내장 모델 확인하기"))

o = d.page("avail", "2. 내장 모델 확인하기", "availability()는 네 가지 중 하나로 답해요")
o.append(table(96, 200, 1728, [("돌아온 값", 440), ("뜻", 760), ("우리 페이지가 할 일", 528)],
               [["available", "지금 바로 쓸 수 있어요", "내 기기에서 답해요"], ["downloadable", "모델을 먼저 받아야 해요", "받기 단추를 보이고, 서버로"], ["downloading", "지금 받고 있어요", "다 받을 때까지 서버로"], ["unavailable", "기기나 넘긴 조건을 지원하지 않아요", "서버로"]],
               fs=34, rowh=118, attrs=STAGGER(1, 90), colors={(0, 0): DEV, (1, 0): VAL, (2, 0): VAL, (3, 0): ERR, (0, 2): DEV, (1, 2): SRV, (2, 2): SRV, (3, 2): SRV}, mono_cols=(0,)))
o.append(caption(880, "기기에서 답하는 경우는 하나뿐이에요. 나머지 셋은 서버가 맡아요.", 2, size=34))
d.save("avail", o, "LanguageModel.availability()를 부르면 네 글자 값 중 하나가 와요. available만 바로 쓸 수 있다는 뜻이에요. downloadable은 쓸 수는 있는데 모델 파일을 먼저 받아야 하는 상태예요. downloading은 받는 중이에요. unavailable은 기기 사양이 모자라거나, 내가 넘긴 언어 같은 조건을 지원하지 않는 상태예요. 오른쪽 칸을 보면 할 일은 간단해요. available이면 기기, 나머지는 서버예요. 값의 뜻은 Chrome 공식 문서에서 2026년 12월 23일에 확인했어요.")

o = d.page("opts", "2. 내장 모델 확인하기", "확인할 때 쓸 언어를 함께 넘겨요")
c1 = Code(96, 200, 1728, src("static/app.js", "const OPTIONS", "};"), title="app.js", lang="js", fs=32, path="static", sid="opts")
c2 = Code(96, 200 + c1.h + 40, 1728, src("static/app.js", "async function checkModel", "}"), title="app.js", lang="js", fs=32, path="static", sid="opts")
o += [c1.html(), c2.html(), c1.mark(1, 1, '"ko"', VAL), c1.mark(1, 2, '"ko"', VAL), c2.mark(2, 2, "OPTIONS", VAL), c2.under(3, 1, '"none"', ERR)]
o.append(caption(200 + c1.h + 40 + c2.h + 44, "문의도 답도 한국어라서 넣는 쪽과 받는 쪽에 모두 ko를 적었어요.", 3))
d.save("opts", o, "확인할 때는 조건도 함께 넘겨요. expectedInputs는 모델에게 넣을 것, expectedOutputs는 받을 것이에요. 문의도 답도 한국어라 둘 다 ko예요. 아래 checkModel 함수는 이름이 없으면 none을 돌려주고, 있으면 이 조건으로 물어요. none은 우리가 정한 값이에요. Chrome 문서는 확인할 때와 모델을 부를 때 같은 조건을 넘기라고 해요. 그래서 조건을 OPTIONS라는 이름 하나로 만들어 두 곳에서 같이 써요. 조건을 빼면 어떻게 되는지는 5파트에서 봐요.")

o = d.page("create", "2. 내장 모델 확인하기", "준비됐으면 create()로 열고 prompt()로 물어요")
c = Code(96, 200, 1728, src("static/app.js", "async function askDevice", "}"), title="app.js", lang="js", fs=34, path="static", sid="create")
o += [c.html(), c.mark(1, c.find("initialPrompts"), '{ role: "system", content: RULES }', DEV), c.mark(2, c.find("prompt(text"), "responseConstraint: SHAPE", VAL), c.under(3, c.find("destroy"), "session.destroy()", GRAY)]
o.append(table(96, 200 + c.h + 40, 1728, [("브라우저 안의 모델", 864), ("파이썬에서 쓰던 것", 864)], [["initialPrompts의 system", "messages의 system"], ["responseConstraint", "format"]], fs=30, rowh=76, attrs=STAGGER(4), mono_cols=(0, 1)))
d.save("create", o, "available일 때만 부르는 함수예요. create()로 모델과 대화할 세션을 열고, 규칙을 system 말로 넣어요. prompt()에 문의를 넣으면 답 글자가 와요. responseConstraint에 JSON 스키마를 주면 그 모양으로만 답해요. LLM API와 프롬프팅 5강에서 쓴 format과 같은 일이에요. 답은 글자로 오니까 JSON.parse로 바꾼 뒤 label을 꺼내요. 다 쓴 세션은 destroy로 닫아서 메모리를 돌려줘요. 이 함수는 흉내 모델로만 돌려 봤고, 진짜 Gemini Nano의 답은 받아 보지 못했어요.")

# ===== part 3
o = d.page("server", "3. 서버로 넘기기", "대비책은 ollama.chat()을 주소 하나에 붙인 서버예요")
c = Code(96, 196, 1728, src("server.py", "@app.post", "return Answer"), title="server.py", lang="py", fs=28, sid="server")
o += [c.html(), c.mark(1, 0, '"/classify"', SRV), c.mark(2, c.find("format="), "format=Answer.model_json_schema()", VAL), c.mark(3, c.find("503"), "status_code=503", ERR)]
o.append(caption(196 + c.h + 40, "가운데 ollama.chat()은 지난 강의들에서 쓰던 그대로예요. 위아래 줄만 새로 봐요.", 3))
d.save("server", o, "서버 코드예요. FastAPI 과목에서 만들던 것과 같은 모양이에요. 오늘은 받아서 켜고, 새로운 줄만 읽어요. 맨 윗줄은 classify라는 주소로 POST 요청이 오면 아래 함수를 부르라는 뜻이에요. 가운데는 익숙한 ollama.chat이에요. format에 Pydantic 스키마를 넣어서 네 분류 중 하나로만 답하게 했어요. 문의는 짧아서 num_ctx를 4096으로 정해 메모리를 아껴요. Ollama가 꺼져 있으면 503이라는 상태 코드로 답해요. 503은 지금은 일을 할 수 없다는 뜻이에요.", part=("p3", "서버로 넘기기"))

o = d.page("run", "3. 서버로 넘기기", "uv run fastapi dev로 켜고 브라우저로 열어요")
t1 = Term(96, 200, 1728, [("cmd", 'uv add "fastapi[standard]" ollama'), ("cmd", "uv run fastapi dev server.py")] + [("out", l) for l in O("187-01").split("\n") if "Uvicorn running" in l or "startup complete" in l], fs=32, lh=1.8, title="터미널 · 서버를 켠 창", sid="run")
o += [t1.html(), t1.mark(1, t1.find("Uvicorn running"), "http://127.0.0.1:8000", SRV), t1.under(2, t1.find("CTRL+C"), "CTRL+C", GRAY)]
y2 = 200 + t1.h + 40
t2 = Term(96, y2, 1728, [("cmd", "curl -s http://127.0.0.1:8000/classify \\"), ("cmd2", '  -H "Content-Type: application/json" \\'), ("cmd2", """  -d '{"text": "같은 금액이 두 번 빠져나갔어요"}'"""), ("ok", O("187-03"))], fs=30, lh=1.7, title="터미널 · 새 창", sid="run")
o += [f'<div{rise(3)}>' + t2.html() + '</div>', t2.mark(4, 3, "결제", OK)]
o.append(why("손님 컴퓨터에 Ollama가 없어도 우리 서버의 모델이 답할 수 있어요", 4))
d.save("run", o, "FastAPI를 넣고 fastapi dev로 서버를 켜요. 큰따옴표는 대괄호 때문에 필요해요. 아래에 나온 주소를 브라우저로 열면 문의 분류 페이지가 나와요. 서버를 켠 창은 그대로 두고 새 창을 열어 curl로 먼저 물어봐요. 같은 금액이 두 번 빠져나갔다는 문의에 결제라고 답했어요. 끌 때는 서버 창에서 Ctrl+C를 눌러요. 서버 기록은 필요한 줄만 옮겼어요.")

o = d.page("pick", "3. 서버로 넘기기", "available일 때만 기기를 골라요")
c = Code(96, 200, 1728, src("static/app.js", "function pickPlace", "}"), title="app.js", lang="js", fs=42, path="static", sid="pick")
o += [c.html(), c.mark(1, 1, '=== "available"', DEV), c.under(2, 1, '"server"', SRV)]
y = 200 + c.h + 60
for k, (s_, c_, pl) in enumerate((("available", DEV, "device"), ("downloadable", SRV, "server"), ("downloading", SRV, "server"), ("unavailable", SRV, "server"), ("none", SRV, "server"))):
    x = 96 + k * 352
    o.append(nbox(x, y, 320, 110, s_, INK, order=3, fs=30, attrs=DELAY(k * 80)))
    o.append(arrow(x + 160, y + 120, x + 160, y + 190, c_, 3, 5, 18))
    o.append(nbox(x, y + 200, 320, 110, pl, c_, order=3, fs=34, attrs=DELAY(k * 80)))
o.append(caption(y + 350, "처음 보는 값이 와도 서버로 가요. 되는 경우 하나만 적었기 때문이에요.", 4))
d.save("pick", o, "어디서 답할지 정하는 함수예요. 한 줄이에요. 상태가 available이면 device, 나머지는 모두 server예요. unavailable이 아니면 기기에서 답한다고 거꾸로 쓰면 downloadable에서 문제가 생겨요. 아직 모델이 없는데 기기로 보내니까요. 되는 경우 하나를 적고 나머지를 대비책으로 보내면, 나중에 새로운 값이 생겨도 화면이 멈추지 않아요.")

o = d.page("fetch", "3. 서버로 넘기기", "서버에 물을 때는 상태 코드도 확인해요")
c = Code(96, 200, 1728, src("static/app.js", "async function askServer", "}"), title="app.js", lang="js", fs=32, path="static", sid="fetch")
o += [c.html(), c.mark(1, 1, '"/classify"', SRV), c.mark(2, c.find("JSON.stringify"), "JSON.stringify({ text })", VAL), c.mark(3, c.find("!response.ok"), "!response.ok", ERR)]
o.append(caption(200 + c.h + 50, "서버가 503으로 답해도 fetch()는 오류를 내지 않아요. ok를 직접 봐야 해요.", 3, size=34))
d.save("fetch", o, "서버에 묻는 함수예요. 문의를 JSON 글자로 바꿔 POST로 보내고, 답에서 label을 꺼내요. 자바스크립트 동기와 비동기에서 본 fetch예요. 빼먹기 쉬운 것이 response.ok예요. fetch는 서버에 닿기만 하면 성공으로 봐요. 서버가 503으로 답해도 그냥 지나가요. ok가 false면 직접 오류를 던져서 화면에 알려요. 주소에 http부터 적지 않은 것은 페이지와 서버가 같은 주소에 있기 때문이에요.")

o = d.page("tell", "3. 서버로 넘기기", "누르기 전과 답한 뒤, 두 번 알려요")
img, h, pt = shot("unavailable", 96, 200, 1000)
o += [img, ring(1, pt, 56, 106, 704, 158, VAL), ring(2, pt, 50, 414, 236, 448, SRV)]
o += [side(1160, 250, 664, "누르기 전", "문의가 어디로 갈지 먼저 알려요. 손님이 보내지 않기로 정할 수 있어요.", VAL, 1),
      side(1160, 560, 664, "답한 뒤", "실제로 답한 곳을 적어요. 답이 이상할 때 어느 모델인지 바로 알아요.", SRV, 2)]
o.append(caption(200 + h + 44, "Chromium 160에서 실제로 받은 화면이에요. 한국어를 지원하지 않아 서버가 답했어요.", 3, size=28, color=GRAY))
d.save("tell", o, "화면에는 두 번 알려요. 위쪽 상자는 단추를 누르기 전에 문의가 어디로 갈지 알려 줘요. 서버로 보내기 전에 알려야 손님이 전화번호를 지우거나 안 보내기로 할 수 있어요. 아래 줄은 답이 온 뒤 실제로 답한 곳이에요. 기기 모델과 서버 모델은 서로 달라서 답도 다를 수 있어요. 어디서 답했는지 남아 있어야 이상한 답의 원인을 찾아요. 흉내가 아니라 실제 Chromium에서 받은 화면이에요.")

# ===== part 4
o = d.page("ways", "4. 기기마다 쓰는 도구", "쓸 기기를 정하면 도구 후보가 줄어요")
o.append(table(96, 196, 1728, [("도구", 460), ("도는 곳", 560), ("모델", 300), ("알아 둘 것", 408)],
               [["Apple Foundation Models", "iOS, macOS 26 이상", "이미 있음", "Apple Intelligence를 켜야 해요"], ["ML Kit GenAI", "Gemini Nano 지원 Android", "이미 있음", "결정 기능은 알파"], ["Chrome Prompt API", "데스크톱 Chrome 148 이상", "이미 있음", "한국어는 지원 목록에 없어요"],
                ["LiteRT-LM", "Android, iOS, 웹, 데스크톱", "내가 고름", "앱에 파일을 넣어요"], ["WebLLM", "WebGPU가 되는 브라우저", "내가 고름", "첫 방문에 받아요"], ["Transformers.js", "브라우저", "내가 고름", "첫 방문에 받아요"]],
               fs=28, rowh=100, attrs=STAGGER(1, 70), colors={**{(k, 2): DEV for k in range(3)}, **{(k, 2): BL for k in range(3, 6)}}))
o.append(caption(920, "2026-12-23에 공식 문서에서 확인했어요. 지원 범위는 자주 바뀌니 쓰기 전에 다시 봐요.", 2, color=GRAY, size=28))
d.save("ways", o, "기기 안에서 모델을 돌리는 도구 여섯 개예요. 다 외울 필요는 없어요. 손님이 아이폰 앱을 쓰는지, 안드로이드 앱인지, 웹으로 들어오는지 정하면 후보가 한두 개로 줄어요. 위 셋은 모델이 이미 들어 있는 도구이고, 아래 셋은 내가 고른 모델을 넣는 도구예요. Chrome의 내장 모델은 데스크톱에서만 되고 휴대폰 Chrome은 아직 안 돼요. 다음 두 장은 휴대폰 앱 코드를 읽기만 해요. 앱 만드는 법은 이 과정에서 다루지 않아요.", part=("p4", "기기마다 쓰는 도구"))

o = d.page("apple", "4. 기기마다 쓰는 도구", "아이폰 앱도 먼저 확인하고 나서 물어요")
c = Code(96, 196, 1728, src("apple.swift"), title="apple.swift", lang="swift", fs=25, sid="apple", lh=1.42)
o += [c.html(), c.mark(1, c.find("switch"), "model.availability", VAL), c.mark(2, c.find("respond("), "session.respond(to:", DEV), c.under(3, c.find("reason)", 1), "reason", ERR)]
t = Term(96, 196 + c.h + 28, 1728, [("out", O("187-06"))], fs=26, lh=1.6, title="macOS 26.6에서 돌린 결과", sid="apple")
o += [f'<div{rise(3)}>' + t.html() + '</div>', t.mark(4, 0, "appleIntelligenceNotEnabled", ERR)]
d.save("apple", o, "아이폰과 Mac 앱을 만드는 Swift 코드예요. 읽기만 해요. 모양이 우리 페이지와 같아요. availability를 먼저 보고, available이면 세션을 열어 물어요. 안 되는 까닭은 따로 알려 줘요. 지원하지 않는 기기인지, 모델을 아직 받는 중인지, 설정이 꺼져 있는지예요. 이 코드를 Mac에서 돌려 보니 Apple Intelligence가 꺼져 있다는 이유가 나왔어요. 그래서 실제 답은 받아 보지 못했어요. 실제 앱이라면 이 자리에서 설정을 켜 달라고 안내하거나 서버로 넘겨요.")

KT = '''val decisionMaker = DecisionMaking.getClient()

val topic = decisionMaker.decide(
    state = message.text,
    question = ChoiceQuestion(
        id = "topic",
        question = "What is the message about?",
        options = listOf(
            ChoiceQuestion.Option("payment", "Money owed, bills, or refunds"),
            ChoiceQuestion.Option("none", "None of the above"),
        ),
    ),
)
Log.d(TAG, "${topic.selectedLabel} ${topic.probabilities}")'''
o = d.page("mlkit", "4. 기기마다 쓰는 도구", "ML Kit의 결정 기능은 고른 답과 확률을 줘요")
c = Code(96, 196, 1728, KT, title="Kotlin (공식 문서 예제를 줄임)", lang="kt", fs=28, sid="mlkit")
o += [c.html(), c.mark(1, c.find("ChoiceQuestion("), "ChoiceQuestion", DEV), c.mark(2, c.find('"none"'), '"none"', VAL), c.mark(3, c.find("probabilities"), "topic.probabilities", DEV)]
o.append(caption(196 + c.h + 40, "2강에서 본 decision 모델과 같은 방식이에요. 확률이 낮으면 사람이 봐요.", 3))
d.save("mlkit", o, "안드로이드 앱의 Kotlin 코드예요. 이것도 읽기만 해요. ML Kit의 Decisions API는 질문과 고를 보기를 주면, 고른 보기와 보기마다의 확률을 돌려줘요. 2강에서 쓴 decision 모델과 같은 방식이에요. 마지막에 none을 둔 것도 눈여겨봐요. 어디에도 안 맞는 문의가 갈 자리예요. 이 기능은 알파라 모양이 바뀔 수 있고, Gemini Nano v4가 도는 기기에서만 돼요. 공식 문서의 예제를 줄여 옮겼고 실행해 보지는 않았어요. 쓰기 전에 checkStatus로 확인하는 것도 똑같아요.")

o = d.page("own", "4. 기기마다 쓰는 도구", "모델을 앱에 넣으면 고를 수 있는 대신 챙길 것이 늘어요")
o.append(table(96, 200, 1728, [("", 380), ("이미 있는 모델", 674), ("앱에 넣은 모델", 674)],
               [["누가 고르나요", "Apple이나 Google", "우리가 평가셋으로 골라요"], ["첫 사용", "기기에 없으면 받아야 해요", "앱과 함께, 또는 첫 실행 때 받아요"], ["바뀌는 때", "운영체제나 브라우저가 새로워질 때", "우리가 앱을 새로 낼 때"], ["라이선스", "각 회사의 사용 조건", "모델 카드에서 우리가 확인해요"], ["안 되는 기기", "지원 목록에 없는 기기", "메모리나 GPU가 모자란 기기"]],
               fs=32, rowh=120, attrs=STAGGER(1, 80), colors={(0, 2): BL, (2, 1): ERR, (2, 2): BL}))
d.save("own", o, "두 갈래를 다시 견줘요. 이미 있는 모델은 받을 것도 관리할 것도 적어요. 대신 Apple이나 Google이 모델을 바꾸면 내 앱의 답도 바뀌어요. 앱에 넣은 모델은 지난 강의처럼 평가셋으로 골라 넣고, 우리가 바꾸기 전까지 그대로예요. 대신 라이선스 확인, 파일 크기, 메모리가 모자란 기기까지 모두 우리 일이에요. WebLLM과 Transformers.js는 웹 페이지를 처음 열 때 모델을 받아서, 첫 방문이 느릴 수 있다고 미리 알려야 해요.")

# ===== part 5
L = json.load(open(os.path.join(HERE, "out", "187-languages.json"), encoding="utf-8"))
o = d.page("t_ko", "5. 오류와 함정", "언어를 빼고 확인하면 한국어가 안 되는 걸 놓쳐요")
o.append(table(96, 200, 1728, [("넘긴 조건", 864), ("Chromium 160의 대답", 864)], [["옵션 없이", L["옵션 없이"]], ['languages: ["en"]', L["en"]], ['languages: ["ko"]', L["ko"]]],
               fs=40, rowh=130, attrs=STAGGER(1, 100), colors={(0, 1): VAL, (1, 1): VAL, (2, 1): ERR}, mono_cols=(0, 1)))
o.append(caption(790, "같은 브라우저에 같은 때 물었어요. 한국어를 적어야 진짜 상태가 나와요.", 2, size=36))
o.append(caption(864, "Chrome 문서의 지원 언어는 영어, 일본어, 스페인어, 독일어, 프랑스어예요.", 3, size=30, color=GRAY))
d.save("t_ko", o, "실제 Chromium 160에 세 가지로 물은 결과예요. 옵션 없이 물으면 downloadable, 받으면 쓸 수 있다고 나와요. 한국어를 적으면 unavailable이에요. 옵션을 빼먹으면 손님에게 큰 모델을 받게 해 놓고 정작 한국어 문의에는 못 쓰게 돼요. Chrome 문서는 지원 언어를 다섯 개로 적고 나머지는 개발 중이라고 해요. 그래서 지금 우리 페이지는 Chrome에서도 서버가 답해요. 나중에 한국어가 지원되면 코드를 고치지 않아도 기기로 넘어가요. 시험용 브라우저라 여러분 Chrome에서는 영어도 다르게 나올 수 있어요.", part=("p5", "오류와 함정"))

o = d.page("t_down", "5. 오류와 함정", "첫 다운로드는 손님이 단추를 눌러야 시작해요")
for k, (nm, t_) in enumerate((("downloadable-1", "받기 전 (흉내)"), ("downloadable-2", "받는 중 (흉내)"))):
    x = 96 + k * 884
    img, h, pt = shot(nm, x, 256, 844, crop=(40, 24, 720, 344), attrs=rise(k + 1))
    o += [head(x, 200, 844, t_, INK, k + 1), img, ring(k + 1, pt, 166, 276, 358, 332, VAL) if k == 0 else ring(k + 1, pt, 56, 106, 704, 158, VAL)]
y = 256 + h + 44
o.append(table(96, y, 1728, [("Chrome이 요구하는 것", 560), ("문서에 적힌 값", 1168)], [["빈 저장 공간", "22GB 이상. 10GB 아래로 떨어지면 모델이 지워져요"], ["인터넷", "첫 다운로드에만 필요해요. 용량 제한이 없는 연결이어야 해요"]], fs=28, rowh=68, attrs=STAGGER(3)))
d.save("t_down", o, "온디바이스라고 처음부터 인터넷 없이 되는 것은 아니에요. 모델이 아직 없으면 먼저 받아야 해요. Chrome은 손님이 페이지를 누르거나 글자를 친 뒤에만 다운로드를 시작하게 해 줘요. 그래서 받기 단추를 따로 두고, 받는 동안 몇 퍼센트인지 보여 줘요. 받는 중에 들어온 문의는 서버가 답해요. Chrome 문서는 빈 공간 22기가바이트를 요구해요. 모델 크기가 그만큼이라는 뜻은 아니고, 모델은 훨씬 작다고 적혀 있어요." + FAKE.replace("이 화면", "두 화면"))

o = d.page("t_os", "5. 오류와 함정", "운영체제가 바뀌면 모델도 바뀌어요")
V = [("26.0 ~ 26.3", "첫 번째 모델", SLATE), ("26.4", "두 번째 모델", BL), ("27.0", "세 번째 모델", DEV)]
for k, (v, m_, c_) in enumerate(V):
    x = 96 + k * 616
    o.append(nbox(x, 260, 496, 200, v, c_, m_, order=k + 1, fs=50))
    if k:
        o.append(arrow(x - 110, 360, x - 12, 360, GRAY, k + 1, 6, 22))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{GRAY}", "iOS, iPadOS, macOS, visionOS 버전"))
for k, (h_, s_) in enumerate((("평가셋을 남겨 둬요", "평가셋 강의의 문의와 정답으로 다시 물어요"), ("버전과 답을 함께 적어요", "어느 버전에서 달라졌는지 찾아요"), ("맞힌 수가 줄면", "프롬프트를 고치거나 서버로 돌려요"))):
    o.append(side(96 + k * 616, 560, 520, h_, s_, INK, 4))
o.append(caption(800, "우리 코드는 그대로인데 답이 달라질 수 있어요.", 4, size=36, color=ERR))
d.save("t_os", o, "Apple 문서는 운영체제에 든 모델이 지금까지 세 가지라고 적어요. 26.0부터 26.3까지, 26.4, 그리고 27.0이에요. 손님이 업데이트를 누르면 우리 앱은 그대로인데 모델이 바뀌어요. 그래서 새 버전이 나오면 같은 문의를 다시 물어 보고 맞힌 수를 견줘요. LLM API와 프롬프팅 6강의 평가셋이 여기서 다시 쓰여요. 한 번에 넣을 수 있는 글의 길이도 버전에 따라 달라질 수 있어요. 숫자를 외워 코드에 적지 말고 contextSize로 읽어요. Chrome의 모델도 브라우저가 새로 받으면서 바뀌어요.")

o = d.page("t_503", "5. 오류와 함정", "503은 서버는 켜졌는데 Ollama가 꺼졌다는 말이에요")
img, h, pt = shot("error", 96, 200, 1000)
o += [img, ring(1, pt, 50, 348, 376, 390, ERR)]
t = Term(1150, 260, 674, [("cmd", "brew services start ollama")], fs=30, lh=1.9, title="macOS", sid="t_503")
o += [f'<div{rise(2)}>' + t.html() + '</div>', side(1150, 260 + t.h + 50, 674, "Windows", "시작 메뉴에서 Ollama 앱을 켜요.", INK, 2), side(1150, 260 + t.h + 230, 674, "그다음", "페이지는 그대로 두고 분류하기를 다시 눌러요.", OK, 3)]
o.append(caption(200 + h + 44, "대비책도 멈출 수 있어요. 까닭을 화면에 적어 두면 바로 고쳐요.", 3, size=30))
d.save("t_503", o, "서버로 넘겼는데 서버의 모델이 꺼져 있는 경우예요. Ollama가 없는 주소를 보게 해서 실제로 낸 오류예요. server.py가 ConnectionError를 잡아서 503과 이유를 보내고, 페이지가 그 글을 그대로 보여 줘요. Ollama를 켜고 다시 누르면 돼요. 실제 손님에게는 Ollama라는 이름 대신 잠시 뒤에 다시 눌러 달라고 적고, 자세한 이유는 서버 기록에 남겨요.")

o = d.page("t_file", "5. 오류와 함정", "파일을 더블클릭해서 열면 Failed to fetch가 나요")
img, h, pt = shot("file", 96, 200, 1000)
o += [img, ring(1, pt, 50, 348, 184, 390, ERR)]
o += [side(1160, 250, 664, "주소창이 file://로 시작해요", "페이지가 서버에서 온 것이 아니라서 /classify를 찾을 곳이 없어요.", ERR, 1), side(1160, 540, 664, "http://127.0.0.1:8000을 열어요", "서버를 켠 뒤 이 주소로 들어가요. 페이지와 서버의 주소가 같아져요.", OK, 2)]
o.append(caption(200 + h + 44, "서버를 껐을 때도 같은 글이 나와요. 주소창과 서버 창을 차례로 봐요.", 3, size=30))
d.save("t_file", o, "index.html을 더블클릭하면 페이지는 보여요. 그런데 분류하기를 누르면 Failed to fetch가 나요. 주소창을 보면 file로 시작해요. 우리 코드는 같은 주소의 classify를 부르는데, 파일로 연 페이지에는 서버가 없어요. 서버를 켜고 127.0.0.1의 8000번으로 들어가면 돼요. 서버를 켰다가 끈 뒤에도 같은 메시지가 나와요. 먼저 주소창을 보고, 그다음 서버 창이 켜져 있는지 봐요.")


# ===== part 6
def job(sid, title, facts, pick, color, whyline, note, part=None):
    o = d.page(sid, "6. 실제 상황", title)
    o.append(table(96, 200, 1060, [("물어볼 것", 400), ("이 일에서는", 660)], facts, fs=32, rowh=122, attrs=STAGGER(1, 90)))
    o.append(f'<div{rise(2)}>' + nbox(1240, 260, 584, 220, pick, color, fs=42, mono=False) + '</div>')
    o.append(p(f"position:absolute;left:1240px;top:520px;width:584px;font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", e(whyline), rise(3)))
    d.save(sid, o, note, part=part)


job("j_cs", "문의 분류는 서버로 넘겨도 되는 일이에요", [["쓰는 기기", "손님 브라우저. 고를 수 없어요"], ["서버로 보내도 되나요", "돼요. 어차피 상담원이 읽어요"], ["틀리면", "상담원이 분류를 고쳐요"], ["모델이 없을 때", "우리 서버가 대신 답해요"]], "서버 대비책", SRV, "보내기 전에 화면에 알리고, 답한 곳을 기록에 남겨요.",
    "오늘 만든 페이지예요. 손님이 어떤 브라우저를 쓸지 우리가 정할 수 없어요. 문의는 어차피 상담원에게 보내는 글이라 서버로 넘겨도 괜찮아요. 그래서 대비책이 서버예요. 다만 서버로 간다는 것을 먼저 알리고, 어디서 답했는지 함께 기록해요. 분류가 틀리면 상담원이 고치니 작은 모델로도 해 볼 만해요. 이 파트의 세 가지 일은 연습하려고 지은 예예요.", part=("p6", "실제 상황"))
job("j_diary", "일기 요약은 서버로 넘기지 않고 기능을 숨겨요", [["쓰는 기기", "손님 휴대폰"], ["서버로 보내도 되나요", "안 돼요. 밖에 안 보낸다고 약속했어요"], ["틀리면", "원래 일기가 남아 있어요"], ["모델이 없을 때", "요약 단추를 안 보여 줘요"]], "기능 숨기기", VAL, "요약이 없어도 일기는 쓸 수 있어요. 몰래 서버로 보내지 않아요.",
    "일기 앱에 요약 단추를 넣는 일이에요. 이 앱은 일기를 밖으로 보내지 않겠다고 약속했어요. 그러면 모델이 없는 기기에서 서버로 넘기면 안 돼요. 대비책은 단추를 숨기는 거예요. 요약이 없어도 일기를 쓰고 읽는 데는 문제가 없어요. 기기 모델이 도중에 실패했을 때도 마찬가지예요. 오류를 알려 주고 멈춰요. 말없이 서버로 다시 보내면 약속을 어기게 돼요.")
job("j_tablet", "매장 태블릿은 고른 모델을 앱에 넣어요", [["쓰는 기기", "우리가 산 같은 태블릿 열 대"], ["서버로 보내도 되나요", "창고라 인터넷이 자주 끊겨요"], ["틀리면", "직원이 바로 다시 골라요"], ["모델이 없을 때", "없는 일이 없게 미리 넣어 둬요"]], "앱에 모델 넣기", BL, "기기가 정해져 있어서 한 대로 시험하면 나머지도 같아요.",
    "창고 직원이 태블릿으로 재고 메모를 분류하는 일이에요. 인터넷이 자주 끊겨서 서버 대비책은 믿을 수 없어요. 대신 기기를 우리가 샀고 모두 같은 제품이에요. 이럴 때는 평가셋으로 고른 모델을 LiteRT-LM 같은 도구로 앱에 넣어요. 한 대에서 메모리와 빠르기를 시험하면 나머지 아홉 대도 같아요. 앱을 나눠 주기 전에 모델의 라이선스가 배포를 허락하는지도 확인해요.")

d.trouble([["ReferenceError: LanguageModel is not defined", "기능이 없는 브라우저에서 바로 불렀어요", '"LanguageModel" in window로 먼저 봐요'],
           ["값이 늘 unavailable", "기기 사양이나 한국어를 지원하지 않아요", "서버 대비책으로 답해요"],
           ["받아 놓고도 한국어로 못 써요", "언어 조건을 빼고 확인했어요", "OPTIONS에 ko를 적어요"],
           ["서버 오류 503", "Ollama가 꺼져 있어요", "brew services start ollama, Windows는 앱"],
           ["Failed to fetch", "파일로 열었거나 서버가 꺼졌어요", "서버를 켜고 http://127.0.0.1:8000"],
           ["업데이트 뒤 답이 달라졌어요", "기기에 든 모델이 바뀌었어요", "평가셋을 다시 돌려요"]],
          "오늘 만난 문제를 증상으로 찾는 표예요. 위의 세 줄은 브라우저 쪽, 그다음 두 줄은 서버 쪽이에요. 어느 쪽인지는 화면의 맨 아래 줄을 보면 알아요. 마지막 줄은 오류가 안 나서 더 늦게 알아차려요. 운영체제나 브라우저가 새 버전이 되면 평가셋을 한 번 돌려요.", fs=26, rowh=104, cols=(("메시지·증상", 700), ("원인", 500), ("해결", 528)))
d.recap([("기능이 있는지 볼 때", "in", '"LanguageModel" in window', DEV), ("쓸 수 있는지 물을 때", "availability()", "LanguageModel.availability(OPTIONS)", DEV), ("기기 모델에 물을 때", "create(), prompt()", "session.prompt(text, { responseConstraint })", DEV),
         ("대비책 서버를 켤 때", "fastapi dev", "uv run fastapi dev server.py", SRV), ("서버 답을 확인할 때", "response.ok", "if (!response.ok) throw new Error(…)", SRV), ("새 버전이 나왔을 때", "평가셋", "같은 문의를 다시 묻고 맞힌 수를 견줘요", VAL)],
        "미니 프로젝트에서 인터넷 없이 도는 문의함를 만들고, RAG 1강에서 우리 문서를 읽고 답하게 해요.",
        "오늘 쓴 것을 언제 쓰는지로 모았어요. 위 세 줄은 기기, 다음 두 줄은 서버, 마지막은 바뀐 모델을 알아차리는 방법이에요. 로컬 모델 골라 쓰기는 여기까지예요. 미니 프로젝트에서 모델 고르기부터 분류까지 혼자 해 봐요. 다음 과목 RAG에서는 모델이 모르는 우리 가게 문서를 찾아서 함께 넣어 줘요.", head="다음에 할 것")
d.cheatsheet("온디바이스 AI", ("확인 결과와 할 일", DEV, [("none", "기능이 없어요. 서버로 보내요"), ("unavailable", "기기나 조건을 지원 안 해요. 서버로 보내요"), ("downloadable", "받기 단추를 보여 주고, 그동안 서버가 답해요"), ("downloading", "진행률을 보여 주고, 그동안 서버가 답해요"), ("available", "기기에서 답해요. 문의가 밖으로 안 나가요")]),
             ("정하고 챙길 것", VAL, [("같은 조건", "확인할 때와 부를 때 언어를 똑같이 넘겨요"), ("대비책", "보내도 되면 서버, 안 되면 기능 숨기기"), ("화면 안내", "누르기 전에 갈 곳, 답한 뒤에 답한 곳"), ("첫 다운로드", "손님이 누른 뒤에 시작하고 진행률을 보여요"), ("모델 바꿈", "운영체제나 브라우저가 새로워지면 다시 시험"), ("앱에 넣기", "모델을 고를 수 있어요. 크기와 라이선스 확인")]),
             "한 장 요약이에요. 왼쪽은 확인 결과마다 페이지가 할 일, 오른쪽은 온디바이스 기능을 넣기 전에 정할 것들이에요. 수업이 끝나고 다시 볼 때 이 장부터 열어요.", kw=(260, 210))

ORDER = ["cover", "toc", "two", "kinds", "flow", "has", "avail", "opts", "create", "server", "run", "pick", "fetch", "tell", "ways", "apple", "mlkit", "own", "t_ko", "t_down", "t_os", "t_503", "t_file", "j_cs", "j_diary", "j_tablet", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", DEV, "들어가기", "two", "flow"), ("Search", BL, "내장 모델 확인하기", "has", "create"), ("Cloud", PUR, "서버로 넘기기", "server", "tell"), ("Tool", OR, "기기마다 쓰는 도구", "ways", "own"), ("Warning", RED, "오류와 함정", "t_ko", "t_file"), ("Settings", GR, "실제 상황", "j_cs", "j_tablet")],
         "오늘은 여섯 파트예요. 같은 문의에 답한 곳이 다른 두 화면으로 시작해요. 브라우저에 모델이 있는지 확인하고, 없으면 우리 서버로 넘기는 페이지를 켜 봐요. 휴대폰 앱 코드는 읽기만 해요. 마지막에는 한국어, 첫 다운로드, 업데이트에서 걸리는 함정과 실제 일 세 가지를 봐요.")
