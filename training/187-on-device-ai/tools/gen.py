"""Generates every slide of "온디바이스 AI" (로컬 모델 골라 쓰기 4강) and slides/deck.json.

Story: the same question gets its answer from two places, and the page says which. Part 1 shows the two screens and the
flow (check, use, or fall back). Part 2 asks the browser whether a built-in model is there. Part 3 opens server.py as the
fallback and prints who answered. Part 4 reads the phone side (Apple, ML Kit) and the bring-your-own runtimes. Part 5 is
the traps (Korean, first download, OS updates, two errors). Part 6 is three jobs with three different fallbacks.

Every terminal line and screen is real: tools/gen_responses.py ran FastAPI with Ollama 0.40.25 and drove Chromium 160 and
Firefox 162. Screens tagged 가짜 모델 used src/fake-model.js in place of a real built-in model.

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
P = ["기기 안에서 답하는 모델", "내장 모델 확인하기", "서버로 넘기기", "기기마다 쓰는 도구", "오류와 주의할 점", "대비책 정하기"]
PARTS = [f"{k + 1}. {t}" for k, t in enumerate(P)]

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
d.cover(["온디바이스 AI"], ["기기에 쓸 수 있는 모델이 있는지 확인하고", "없으면 우리 서버가 대신 답해요"], art,
        "지금까지는 내 컴퓨터에 Ollama를 설치하고 모델을 받아서 썼어요. 고객에게 똑같이 해 달라고 할 수는 없어요. 온디바이스 AI는 고객의 휴대폰이나 브라우저 안에서 모델을 실행하는 방식이에요. 그런데 모델이 들어 있는 기기도 있고 없는 기기도 있어요. 오늘은 쓸 수 있는 모델이 있는지 먼저 확인하고, 없으면 우리 서버가 대신 답하는 페이지를 실행해 봐요. 어디서 답했는지도 화면에 적어요.")

# ===== part 1
o = d.page("two", PARTS[0], "같은 문의에 서버와 기기가 따로 답했어요")
for k, (nm, c, t_) in enumerate((("none", SRV, "Firefox에서 열었을 때"), ("available", DEV, "내장 모델이 준비됐을 때 (가짜 모델)"))):
    x = 96 + k * 884
    img, h, pt = shot(nm, x, 260, 844, attrs=rise(k + 1))
    o += [head(x, 200, 844, t_, c, k + 1), img, ring(3, pt, 50, 414 + 2 * (k == 0), 236, 448 + 2 * (k == 0), c)]
o.append(caption(260 + h + 50, "페이지는 하나이고, 기기에 쓸 수 있는 모델이 있는지에 따라 답하는 곳만 달라져요.", 3))
d.save("two", o, "왼쪽과 오른쪽은 같은 페이지예요. 쇼핑몰 고객이 주문한 원두가 아직 안 왔다고 적었고, 둘 다 배송으로 나눴어요. 맨 아래 줄을 비교해 보세요. 왼쪽 Firefox에는 내장 모델 기능이 없어서 우리 서버가 답했어요. 오른쪽은 브라우저 안의 모델이 답해서 문의가 서버로 가지 않았어요. 오른쪽은 화면이 바뀌는 모습을 보려고 진짜 모델 대신 src/fake-model.js의 가짜 모델을 넣었어요. 고객이 어떤 브라우저로 들어올지 모르니 두 경우를 모두 준비해요. 오늘 나오는 출력과 화면은 2026년 12월 23일에 Mac에서 실제로 실행해 받은 결과예요.", part=("p1", P[0]))

o = d.page("kinds", PARTS[0], "기기에 이미 있는 모델과 앱에 넣는 모델")
for k, (h_, c, who, ex, good, bad) in enumerate((("내장 모델", DEV, "운영체제나 브라우저가 관리해요", "Apple Foundation Models, Gemini Nano", "앱에 모델 파일을 넣지 않아도 돼요", "없는 기기가 많고, 모델을 직접 고르지 못해요"),
                                                  ("앱에 넣는 모델", BL, "직접 고른 파일을 앱과 함께 배포해요", "LiteRT-LM, WebLLM, Transformers.js", "기기가 달라도 같은 모델을 써요", "파일이 커서 받는 데 오래 걸려요"))):
    x = 96 + k * 884
    o.append(nbox(x, 220, 844, 170, h_, c, who, order=k + 1, fs=42, mono=False))
    for j, (a_, b_) in enumerate((("예", ex), ("장점", good), ("단점", bad))):
        y = 440 + j * 136
        o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:{x}px;top:{y}px;width:180px;font-size:28px;font-weight:700;color:{c}", a_)
                 + p(f"position:absolute;left:{x + 180}px;top:{y}px;width:650px;font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", b_) + '</div>')
o.append(caption(880, "오늘 실습에서는 브라우저의 내장 모델을 확인해요.", 3))
d.save("kinds", o, "기기 안에서 쓰는 모델은 두 가지예요. 왼쪽은 운영체제나 브라우저에 이미 들어 있는 내장 모델이에요. 아이폰의 Apple Foundation Models, 안드로이드와 Chrome의 Gemini Nano가 여기에 들어가요. 앱에 큰 파일을 넣지 않아도 되지만 지원하지 않는 기기에는 없고, 어떤 모델을 쓸지도 우리가 정하지 못해요. 오른쪽은 직접 고른 모델 파일을 앱에 넣거나, 앱을 처음 실행할 때 내려받게 하는 방법이에요. 지난 강의처럼 비교해서 고른 모델을 그대로 쓸 수 있어요. 대신 파일이 커요.")

o = d.page("flow", PARTS[0], "문의 분류 페이지가 답할 곳을 고르는 순서")
o.append(nbox(96, 440, 400, 170, "1 확인", VAL, "쓸 수 있는 모델이 있는지", order=1, fs=40, mono=False))
o.append(nbox(760, 260, 460, 170, "2 내 기기", DEV, "문의를 보내지 않고 답해요", order=2, fs=40, mono=False))
o.append(nbox(760, 620, 460, 170, "2 우리 서버", SRV, "문의를 서버로 보내요", order=3, fs=40, mono=False))
o.append(nbox(1464, 440, 360, 170, "3 화면", INK, "답과 답한 곳을 적어요", order=4, fs=40, mono=False))
o += [arrow(506, 490, 750, 350, DEV, 2, 6, 22), arrow(506, 560, 750, 700, SRV, 3, 6, 22), arrow(1230, 350, 1454, 490, DEV, 4, 6, 22), arrow(1230, 700, 1454, 560, SRV, 4, 6, 22)]
o += [label(610, 370, "준비됨", DEV, 2, 28, mono=False), label(610, 676, "나머지", SRV, 3, 28, mono=False)]
o.append(caption(870, "모델을 쓸 수 없을 때 대신 하는 일을 대비책(fallback)이라고 해요.", 4))
d.save("flow", o, "페이지는 쓸 수 있는 모델이 있는지부터 확인해요. 준비돼 있으면 기기 안에서 답하고, 다른 경우에는 모두 우리 서버로 문의를 보내요. 마지막에는 어디서 답했는지 화면에 적어요. 모델을 쓸 수 없을 때 대신 하는 일을 대비책이라고 해요. 오늘 페이지의 대비책은 서버지만 항상 서버일 필요는 없어요. 서버로 보내면 안 되는 글이라면 기능을 숨기는 것이 대비책이에요. 이 경우는 6파트에서 다뤄요.")

# ===== part 2
o = d.page("has", PARTS[1], "LanguageModel이 있는 브라우저인지 확인해요")
c = Code(96, 200, 1728, 'console.log("LanguageModel" in window);', title="개발자 도구 콘솔", lang="js", fs=44, sid="has")
o += [c.html(), c.mark(1, 0, '"LanguageModel" in window', VAL)]
y = 200 + c.h + 56
o.append(table(96, y, 1728, [("브라우저", 620), ("결과", 360), ("뜻", 748)], [["Firefox 162", "false", "내장 모델 기능이 없어요"], ["Safari 엔진 (WebKit 27.2)", "false", "내장 모델 기능이 없어요"], ["Chromium 160", "true", "기능은 있지만 모델이 준비됐는지는 몰라요"]],
               fs=32, rowh=96, attrs=STAGGER(2), colors={(0, 1): ERR, (1, 1): ERR, (2, 1): VAL}, mono_cols=(1,)))
o.append(why("기능이 없는 브라우저에서 바로 사용하면 ReferenceError가 나고 분류가 멈춰요", 3))
d.save("has", o, "Chrome의 내장 모델은 LanguageModel이라는 이름으로 사용해요. 브라우저가 제공하는 이름은 window라는 객체에 들어 있어요. in은 왼쪽 이름이 오른쪽 객체에 있는지 확인해서 true나 false를 반환해요. 세 브라우저에서 확인했더니 Firefox와 Safari 엔진에는 없었어요. Chromium에서는 true가 나왔지만, 모델 상태를 물어볼 수 있다는 뜻이고 모델이 준비됐다는 뜻은 아니에요. 준비됐는지는 다음 장의 availability로 확인해요.", part=("p2", P[1]))

o = d.page("avail", PARTS[1], "availability()가 반환하는 네 가지 값")
o.append(table(96, 200, 1728, [("반환값", 440), ("뜻", 760), ("페이지가 할 일", 528)],
               [["available", "지금 바로 쓸 수 있어요", "기기 안의 모델로 답해요"], ["downloadable", "모델을 먼저 내려받아야 해요", "받기 버튼을 보이고 서버가 답해요"], ["downloading", "모델을 내려받고 있어요", "끝날 때까지 서버가 답해요"], ["unavailable", "기기나 요청한 조건을 지원하지 않아요", "서버가 답해요"]],
               fs=34, rowh=118, attrs=STAGGER(1, 90), colors={(0, 0): DEV, (1, 0): VAL, (2, 0): VAL, (3, 0): ERR, (0, 2): DEV, (1, 2): SRV, (2, 2): SRV, (3, 2): SRV}, mono_cols=(0,)))
o.append(caption(880, "available일 때만 기기에서 답하고, 나머지 세 값은 서버가 답해요.", 2, size=34))
d.save("avail", o, "LanguageModel.availability()를 호출하면 네 값 중 하나가 나와요. available만 지금 바로 쓸 수 있다는 뜻이에요. downloadable은 쓸 수 있는 기기지만 모델 파일을 먼저 내려받아야 하는 상태이고, downloading은 내려받는 중이에요. unavailable은 기기 사양이 모자라거나, 요청한 언어 같은 조건을 지원하지 않을 때 나와요. 페이지는 available이면 기기로, 나머지는 서버로 보내요. 값의 뜻은 2026년 12월 23일에 Chrome 공식 문서에서 확인했어요.")

o = d.page("opts", PARTS[1], "확인할 때 사용할 언어도 함께 넘겨요")
c1 = Code(96, 200, 1728, src("static/app.js", "const OPTIONS", "};"), title="app.js", lang="js", fs=32, path="static", sid="opts")
c2 = Code(96, 200 + c1.h + 40, 1728, src("static/app.js", "async function checkModel", "}"), title="app.js", lang="js", fs=32, path="static", sid="opts")
o += [c1.html(), c2.html(), c1.mark(1, 1, '"ko"', VAL), c1.mark(1, 2, '"ko"', VAL), c2.mark(2, 2, "OPTIONS", VAL), c2.under(3, 1, '"none"', ERR)]
o.append(caption(200 + c1.h + 40 + c2.h + 44, "문의와 답이 모두 한국어라서 입력과 출력에 ko를 적었어요.", 3))
d.save("opts", o, "확인할 때는 사용할 조건도 함께 넘겨요. expectedInputs에는 모델에 넣을 글의 언어, expectedOutputs에는 받을 답의 언어를 적어요. 문의와 답이 모두 한국어라서 둘 다 ko예요. 아래 checkModel 함수는 LanguageModel이 없으면 none을 반환하고, 있으면 이 조건으로 상태를 물어요. none은 우리가 정한 값이에요. Chrome 문서는 확인할 때와 모델을 쓸 때 같은 옵션을 넘기라고 해요. 그래서 OPTIONS 하나를 만들어 두 곳에서 함께 써요. 언어를 빠뜨리면 어떻게 되는지는 5파트에서 결과를 비교해요.")

o = d.page("create", PARTS[1], "create()로 세션을 열고 prompt()로 물어요")
c = Code(96, 200, 1728, src("static/app.js", "async function askDevice", "}"), title="app.js", lang="js", fs=34, path="static", sid="create")
o += [c.html(), c.mark(1, c.find("initialPrompts"), '{ role: "system", content: RULES }', DEV), c.mark(2, c.find("prompt(text"), "responseConstraint: SHAPE", VAL), c.under(3, c.find("destroy"), "session.destroy()", GRAY)]
o.append(table(96, 200 + c.h + 40, 1728, [("브라우저 안의 모델", 864), ("파이썬의 ollama.chat()", 864)], [["initialPrompts의 system", "messages의 system"], ["responseConstraint", "format"]], fs=30, rowh=76, attrs=STAGGER(4), mono_cols=(0, 1)))
d.save("create", o, "available일 때만 실행하는 함수예요. create()로 모델과 대화할 세션을 열고, 분류 규칙을 system 메시지로 넣어요. prompt()에 문의를 넣으면 답을 문자열로 받아요. responseConstraint에 JSON 스키마를 넘기면 답이 정해진 형식으로만 나와요. LLM API와 프롬프팅 5강에서 쓴 format과 같은 역할이에요. 받은 문자열은 JSON.parse로 바꾼 뒤 label을 꺼내요. 다 쓴 세션은 destroy로 닫아서 메모리를 비워요. 이 함수는 가짜 모델로만 실행해 봤고, 진짜 Gemini Nano의 답은 받아 보지 못했어요.")

# ===== part 3
o = d.page("server", PARTS[2], "ollama.chat()을 /classify 주소에 연결한 서버")
c = Code(96, 196, 1728, src("server.py", "@app.post", "return Answer"), title="server.py", lang="py", fs=28, sid="server")
o += [c.html(), c.mark(1, 0, '"/classify"', SRV), c.mark(2, c.find("format="), "format=Answer.model_json_schema()", VAL), c.mark(3, c.find("503"), "status_code=503", ERR)]
o.append(caption(196 + c.h + 40, "ollama.chat()은 앞 강의와 같아요. 표시한 세 곳만 읽어요.", 3))
d.save("server", o, "대비책으로 쓸 서버 코드예요. FastAPI 과목에서 만들던 서버와 같은 구조라서, 오늘은 파일을 내려받아 실행하고 표시한 곳만 읽어요. 첫 줄은 classify 주소로 POST 요청이 오면 아래 함수를 실행한다는 뜻이에요. 가운데에서는 format에 Pydantic 스키마를 넘겨서 네 분류 중 하나로만 답하게 해요. 문의가 짧으니 num_ctx를 4096으로 정해 메모리를 적게 써요. Ollama에 연결하지 못하면 503으로 응답해요. 503은 서버가 지금 요청을 처리할 수 없다는 상태 코드예요.", part=("p3", P[2]))

o = d.page("run", PARTS[2], "서버를 실행하고 curl로 먼저 확인해요")
t1 = Term(96, 200, 1728, [("cmd", 'uv add "fastapi[standard]" ollama'), ("cmd", "uv run fastapi dev server.py")] + [("out", l) for l in O("187-01").split("\n") if "Uvicorn running" in l or "startup complete" in l], fs=32, lh=1.8, title="터미널 1 · 서버", sid="run")
o += [t1.html(), t1.mark(1, t1.find("Uvicorn running"), "http://127.0.0.1:8000", SRV), t1.under(2, t1.find("CTRL+C"), "CTRL+C", GRAY)]
y2 = 200 + t1.h + 40
t2 = Term(96, y2, 1728, [("cmd", "curl -s http://127.0.0.1:8000/classify \\"), ("cmd2", '  -H "Content-Type: application/json" \\'), ("cmd2", """  -d '{"text": "같은 금액이 두 번 빠져나갔어요"}'"""), ("ok", O("187-03"))], fs=30, lh=1.7, title="터미널 2", sid="run")
o += [f'<div{rise(3)}>' + t2.html() + '</div>', t2.mark(4, 3, "결제", OK)]
o.append(why("고객 컴퓨터에 Ollama가 없어도 우리 서버의 모델이 답할 수 있어요", 4))
d.save("run", o, "패키지를 설치하고 fastapi dev로 서버를 실행해요. fastapi[standard]에는 대괄호가 있어서 큰따옴표로 감싸요. 서버를 실행한 터미널은 그대로 두고, 새 터미널을 열어 curl로 문의를 보내요. 같은 금액이 두 번 빠져나갔다는 문의에 결제라고 답했어요. 브라우저에서 127.0.0.1의 8000번을 열면 문의 분류 페이지가 나와요. 서버를 끌 때는 첫 번째 터미널에서 Ctrl+C를 눌러요. 서버가 출력한 글 가운데 필요한 두 줄만 옮겼어요.")

o = d.page("pick", PARTS[2], "쓸 수 있는 값 하나만 적고 나머지는 서버로")
c = Code(96, 200, 1728, src("static/app.js", "function pickPlace", "}"), title="app.js", lang="js", fs=42, path="static", sid="pick")
o += [c.html(), c.mark(1, 1, '=== "available"', DEV), c.under(2, 1, '"server"', SRV)]
y = 200 + c.h + 60
for k, (s_, c_, pl) in enumerate((("available", DEV, "device"), ("downloadable", SRV, "server"), ("downloading", SRV, "server"), ("unavailable", SRV, "server"), ("none", SRV, "server"))):
    x = 96 + k * 352
    o.append(nbox(x, y, 320, 110, s_, INK, order=3, fs=30, attrs=DELAY(k * 80)))
    o.append(arrow(x + 160, y + 120, x + 160, y + 190, c_, 3, 5, 18))
    o.append(nbox(x, y + 200, 320, 110, pl, c_, order=3, fs=34, attrs=DELAY(k * 80)))
o.append(caption(y + 350, "나중에 새로운 상태가 생겨도 서버가 답해요.", 4))
d.save("pick", o, "어디서 답할지 정하는 함수예요. 상태가 available이면 device, 나머지는 모두 server를 반환해요. 반대로 unavailable이 아니면 기기라고 쓰면 downloadable에서 문제가 생겨요. 아직 모델을 내려받지 않았는데 기기로 보내기 때문이에요. 쓸 수 있는 값 하나만 적고 나머지를 모두 서버로 보내면, Chrome에 새로운 상태가 추가돼도 고객은 답을 받아요.")

o = d.page("fetch", PARTS[2], "fetch() 다음에는 response.ok를 확인해요")
c = Code(96, 200, 1728, src("static/app.js", "async function askServer", "}"), title="app.js", lang="js", fs=32, path="static", sid="fetch")
o += [c.html(), c.mark(1, 1, '"/classify"', SRV), c.mark(2, c.find("JSON.stringify"), "JSON.stringify({ text })", VAL), c.mark(3, c.find("!response.ok"), "!response.ok", ERR)]
o.append(caption(200 + c.h + 50, "서버가 503으로 응답해도 fetch()는 오류를 내지 않아요.", 3, size=34))
d.save("fetch", o, "서버에 문의를 보내는 함수예요. 문의를 JSON 문자열로 바꿔 POST로 보내고, 응답에서 label을 꺼내요. 자바스크립트 12강에서 쓴 fetch예요. fetch는 서버에서 응답이 오기만 하면 성공으로 처리해서, 상태 코드가 503이어도 다음 줄로 넘어가요. 그래서 response.ok를 확인하고 false면 직접 오류를 던져요. 이 줄을 빠뜨리면 화면에 undefined가 나와요. 페이지와 서버의 주소가 같아서 주소는 classify만 적었어요.")

o = d.page("tell", PARTS[2], "문의가 갈 곳과 답한 곳을 모두 알려요")
img, h, pt = shot("unavailable", 96, 200, 1000)
o += [img, ring(1, pt, 56, 106, 704, 158, VAL), ring(2, pt, 50, 414, 236, 448, SRV)]
o += [side(1160, 250, 664, "누르기 전", "문의가 어디로 갈지 먼저 알려서, 고객이 보낼지 정하게 해요.", VAL, 1),
      side(1160, 560, 664, "답한 뒤", "실제로 답한 곳을 적어서, 답이 이상할 때 확인할 모델을 찾아요.", SRV, 2)]
o.append(caption(200 + h + 44, "Chromium 160의 실제 화면이에요. 한국어를 지원하지 않아 서버가 답했어요.", 3, size=28, color=GRAY))
d.save("tell", o, "위쪽 상자는 버튼을 누르기 전에 문의가 어디로 갈지 알려 줘요. 보내기 전에 알아야 고객이 전화번호를 지우거나 보내지 않기로 정할 수 있어요. 아래 줄은 답을 받은 뒤에 실제로 답한 곳이에요. 기기의 모델과 서버의 모델은 서로 달라서 같은 문의에도 다르게 답할 수 있어요. 고객이 분류가 이상하다고 알려 왔을 때, 답한 곳이 적혀 있어야 어느 모델을 확인할지 알 수 있어요. 가짜 모델을 넣지 않은 실제 Chromium 화면이에요.")

# ===== part 4
o = d.page("ways", PARTS[3], "기기 안에서 모델을 실행하는 도구 여섯 개")
o.append(table(96, 196, 1728, [("도구", 460), ("실행되는 곳", 560), ("모델", 300), ("알아 둘 점", 408)],
               [["Apple Foundation Models", "iOS, macOS 26 이상", "내장", "Apple Intelligence를 켜야 해요"], ["ML Kit GenAI", "Gemini Nano 지원 Android", "내장", "Decisions API는 알파"], ["Chrome Prompt API", "데스크톱 Chrome 148 이상", "내장", "한국어를 지원하지 않아요"],
                ["LiteRT-LM", "Android, iOS, 웹, 데스크톱", "직접 고름", "앱과 함께 배포해요"], ["WebLLM", "WebGPU가 되는 브라우저", "직접 고름", "첫 방문에 내려받아요"], ["Transformers.js", "브라우저", "직접 고름", "첫 방문에 내려받아요"]],
               fs=28, rowh=100, attrs=STAGGER(1, 70), colors={**{(k, 2): DEV for k in range(3)}, **{(k, 2): BL for k in range(3, 6)}}))
o.append(caption(920, "2026-12-23에 공식 문서에서 확인했어요. 지원 범위가 자주 바뀌니 도입하기 전에 다시 확인해요.", 2, color=GRAY, size=28))
d.save("ways", o, "여섯 개를 모두 외울 필요는 없어요. 고객이 아이폰 앱을 쓰는지, 안드로이드 앱을 쓰는지, 웹으로 들어오는지 정하면 후보가 한두 개로 줄어요. 위의 셋은 내장 모델을 쓰고, 아래 셋은 직접 고른 모델을 넣어요. Chrome의 내장 모델은 데스크톱에서만 쓸 수 있고 휴대폰 Chrome은 아직 지원하지 않아요. 다음 두 장에서는 휴대폰 앱 코드를 읽기만 해요. 앱을 만드는 방법은 이 과정에서 다루지 않아요.", part=("p4", P[3]))

o = d.page("apple", PARTS[3], "아이폰 앱도 쓸 수 있는지 먼저 확인해요")
c = Code(96, 196, 1728, src("apple.swift"), title="apple.swift", lang="swift", fs=25, sid="apple", lh=1.42)
o += [c.html(), c.mark(1, c.find("switch"), "model.availability", VAL), c.mark(2, c.find("respond("), "session.respond(to:", DEV), c.under(3, c.find("reason)", 1), "reason", ERR)]
t = Term(96, 196 + c.h + 28, 1728, [("out", O("187-06"))], fs=26, lh=1.6, title="macOS 26.6에서 실행한 결과", sid="apple")
o += [f'<div{rise(3)}>' + t.html() + '</div>', t.mark(4, 0, "appleIntelligenceNotEnabled", ERR)]
d.save("apple", o, "아이폰과 Mac 앱을 만드는 Swift 코드예요. 우리 페이지처럼 availability를 먼저 확인하고, available이면 세션을 열어 물어요. 쓸 수 없을 때는 이유도 알려 줘요. 지원하지 않는 기기인지, 모델을 아직 내려받는 중인지, 설정이 꺼져 있는지를 구분해요. 이 코드를 Mac에서 실행했더니 Apple Intelligence가 꺼져 있다는 이유가 나왔어요. 그래서 모델의 답은 받아 보지 못했어요. 실제 앱이라면 여기서 설정을 켜 달라고 안내하거나 서버로 보내요.")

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
o = d.page("mlkit", PARTS[3], "ML Kit Decisions API는 고른 보기와 확률을 반환해요")
c = Code(96, 196, 1728, KT, title="Kotlin (공식 문서 예제를 줄임)", lang="kt", fs=28, sid="mlkit")
o += [c.html(), c.mark(1, c.find("ChoiceQuestion("), "ChoiceQuestion", DEV), c.mark(2, c.find('"none"'), '"none"', VAL), c.mark(3, c.find("probabilities"), "topic.probabilities", DEV)]
o.append(caption(196 + c.h + 40, "2강의 decision 모델처럼, 확률이 낮은 문의는 상담원에게 넘겨요.", 3))
d.save("mlkit", o, "안드로이드 앱의 Kotlin 코드예요. ML Kit의 Decisions API에 질문과 보기를 넘기면, 고른 보기와 보기마다의 확률을 반환해요. 2강에서 쓴 decision 모델과 비슷해요. 마지막 보기 none은 어느 분류에도 맞지 않는 글을 따로 모으려고 넣었어요. 이 보기가 없으면 맞지 않는 글도 다른 분류 가운데 하나로 들어가요. 이 기능은 알파 버전이라 사용법이 바뀔 수 있고, Gemini Nano v4가 있는 기기에서만 돼요. 공식 문서의 예제를 줄인 코드이고 실행해 보지는 않았어요. 쓸 수 있는지는 checkStatus로 먼저 확인해요.")

o = d.page("own", PARTS[3], "모델을 직접 고르면 관리할 일이 늘어요")
o.append(table(96, 200, 1728, [("", 380), ("내장 모델", 674), ("앱에 넣은 모델", 674)],
               [["모델 고르기", "Apple이나 Google이 정해요", "우리 팀이 평가셋으로 골라요"], ["처음 쓸 때", "기기에 없으면 내려받아요", "앱과 함께, 또는 첫 실행 때 받아요"], ["모델이 바뀌는 때", "Apple이나 Google이 새 모델을 낼 때", "우리가 새 파일을 배포할 때"], ["라이선스", "각 회사의 사용 조건을 따라요", "모델 카드에서 직접 확인해요"], ["쓸 수 없는 기기", "지원 목록에 없는 기기", "메모리나 GPU가 모자란 기기"]],
               fs=32, rowh=120, attrs=STAGGER(1, 80), colors={(0, 2): BL, (2, 1): ERR, (2, 2): BL}))
d.save("own", o, "내장 모델은 내려받고 관리할 일이 적어요. 대신 Apple이나 Google이 모델을 바꾸면 우리 앱의 답도 달라져요. 앱에 넣은 모델은 지난 강의처럼 평가셋으로 고르고, 우리가 바꾸기 전까지 그대로예요. 대신 라이선스와 파일 크기를 확인하고, 메모리가 모자란 기기에서 어떻게 할지도 우리가 정해야 해요. 새 모델이 더 많이 틀릴 때를 대비해 파일에 버전을 붙이고 이전 파일도 남겨 둬요. WebLLM과 Transformers.js는 페이지를 처음 열 때 모델을 내려받으니, 첫 방문에는 오래 걸린다고 미리 알려 줘요.")

# ===== part 5
L = json.load(open(os.path.join(HERE, "out", "187-languages.json"), encoding="utf-8"))
o = d.page("t_ko", PARTS[4], "언어를 적지 않으면 다른 값이 나와요")
o.append(table(96, 200, 1728, [("넘긴 옵션", 864), ("Chromium 160의 반환값", 864)], [["옵션 없이", L["옵션 없이"]], ['languages: ["en"]', L["en"]], ['languages: ["ko"]', L["ko"]]],
               fs=40, rowh=130, attrs=STAGGER(1, 100), colors={(0, 1): VAL, (1, 1): VAL, (2, 1): ERR}, mono_cols=(0, 1)))
o.append(caption(790, "옵션 없이 확인하면 한국어로도 쓸 수 있을 것처럼 보여요.", 2, size=36))
o.append(caption(864, "Chrome 문서의 지원 언어는 영어, 일본어, 스페인어, 독일어, 프랑스어예요.", 3, size=30, color=GRAY))
d.save("t_ko", o, "Chromium 160에서 세 가지로 확인한 결과예요. 옵션 없이 물으면 downloadable이 나와서, 내려받으면 쓸 수 있을 것처럼 보여요. 한국어를 적으면 unavailable이에요. 그래서 언어를 빠뜨리면 한국어 문의에는 쓸 수 없는 큰 모델을 고객이 내려받게 돼요. Chrome 문서에는 지원하는 언어가 다섯 개이고 나머지는 개발 중이라고 적혀 있어요. 지금은 Chrome에서도 서버가 답하지만, 나중에 한국어를 지원하면 코드를 고치지 않아도 기기에서 답해요. 자동 시험에 쓰는 브라우저라서, 여러분의 Chrome에서는 영어도 다른 값이 나올 수 있어요.", part=("p5", P[4]))

o = d.page("t_down", PARTS[4], "첫 다운로드는 고객이 버튼을 눌러야 시작해요")
for k, (nm, t_) in enumerate((("downloadable-1", "내려받기 전 (가짜 모델)"), ("downloadable-2", "내려받는 중 (가짜 모델)"))):
    x = 96 + k * 884
    img, h, pt = shot(nm, x, 256, 844, crop=(40, 24, 720, 344), attrs=rise(k + 1))
    o += [head(x, 200, 844, t_, INK, k + 1), img, ring(k + 1, pt, 166, 276, 358, 332, VAL) if k == 0 else ring(k + 1, pt, 56, 106, 704, 158, VAL)]
y = 256 + h + 44
o.append(table(96, y, 1728, [("Chrome이 요구하는 것", 560), ("문서에 적힌 값", 1168)], [["빈 저장 공간", "22GB 이상. 10GB보다 적게 남으면 모델이 지워져요"], ["인터넷", "첫 다운로드에만 필요해요. 데이터 용량 제한이 없는 연결이어야 해요"]], fs=28, rowh=68, attrs=STAGGER(3)))
d.save("t_down", o, "온디바이스 모델도 처음에는 인터넷이 필요해요. 기기에 모델이 없으면 먼저 내려받아야 하기 때문이에요. Chrome에서는 고객이 페이지를 누르거나 글자를 입력한 뒤에만 다운로드를 시작할 수 있어요. 그래서 받기 버튼을 따로 두고, 내려받는 동안 진행률을 보여 줘요. 이때 들어온 문의는 서버가 답해요. Chrome 문서는 저장 공간이 22GB 이상 비어 있어야 한다고 해요. 모델 크기가 22GB라는 뜻은 아니고, 모델은 이보다 훨씬 작다고 적혀 있어요. 두 화면은 진행률이 바뀌는 모습을 보려고 가짜 모델로 받았어요.")

o = d.page("t_os", PARTS[4], "운영체제를 업데이트하면 내장 모델도 바뀌어요")
V = [("26.0 ~ 26.3", "첫 번째 모델", SLATE), ("26.4", "두 번째 모델", BL), ("27.0", "세 번째 모델", DEV)]
for k, (v, m_, c_) in enumerate(V):
    x = 96 + k * 616
    o.append(nbox(x, 260, 496, 200, v, c_, m_, order=k + 1, fs=50))
    if k:
        o.append(arrow(x - 110, 360, x - 12, 360, GRAY, k + 1, 6, 22))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{GRAY}", "iOS, iPadOS, macOS, visionOS 버전"))
for k, (h_, s_) in enumerate((("평가셋을 보관해요", "같은 문의와 정답으로 다시 재요"), ("버전과 답을 함께 기록해요", "어느 버전에서 달라졌는지 찾아요"), ("맞힌 수가 줄면", "프롬프트를 고치거나 서버로 보내요"))):
    o.append(side(96 + k * 616, 560, 520, h_, s_, INK, 4))
o.append(caption(800, "우리 코드를 고치지 않아도 답이 달라질 수 있어요.", 4, size=36, color=ERR))
d.save("t_os", o, "Apple 문서를 보면 운영체제에 들어 있는 모델은 지금까지 세 가지예요. 26.0부터 26.3까지, 26.4, 그리고 27.0에 하나씩 들어 있어요. 고객이 운영체제를 업데이트하면 우리 앱은 그대로인데 모델이 바뀌어요. 그래서 새 버전이 나오면 LLM API와 프롬프팅 6강에서 만든 평가셋을 다시 실행해서 맞힌 수를 비교해요. Apple도 이전 모델의 답을 기록해 두고 새 모델의 답과 비교하라고 안내해요. 한 번에 넣을 수 있는 글의 길이도 버전마다 다를 수 있으니, 숫자를 코드에 적지 말고 contextSize로 읽어요. Chrome은 시작할 때 새 모델이 나왔는지 확인해서 바꾸는데, 자바스크립트로는 모델 버전을 알 수 없어요. 그래서 답한 날짜와 브라우저 버전을 대신 기록해요.")

o = d.page("t_503", PARTS[4], "503: FastAPI는 켜져 있고 Ollama가 꺼져 있어요")
img, h, pt = shot("error", 96, 200, 1000)
o += [img, ring(1, pt, 50, 348, 376, 390, ERR)]
t = Term(1150, 260, 674, [("cmd", "brew services start ollama")], fs=30, lh=1.9, title="macOS", sid="t_503")
o += [f'<div{rise(2)}>' + t.html() + '</div>', side(1150, 260 + t.h + 50, 674, "Windows", "시작 메뉴에서 Ollama 앱을 열어요.", INK, 2), side(1150, 260 + t.h + 230, 674, "그다음", "페이지에서 분류하기를 다시 눌러요.", OK, 3)]
o.append(caption(200 + h + 44, "실제 고객에게는 잠시 뒤 다시 눌러 달라고 안내하고, 원인은 서버 기록에 남겨요.", 3, size=30))
d.save("t_503", o, "FastAPI 서버는 문의를 받았지만 Ollama가 꺼져 있는 경우예요. 일부러 Ollama에 연결하지 못하게 해서 낸 오류예요. server.py가 ConnectionError를 잡아서 503과 이유를 보내고, 페이지는 그 글을 그대로 보여 줘요. Ollama를 켜고 버튼을 다시 누르면 답이 나와요. 지금은 개발하는 우리가 보려고 원인을 그대로 적었어요. 실제 고객에게는 내부 도구 이름 대신 잠시 뒤 다시 눌러 달라고 적고, 자세한 원인은 서버 기록에 남겨요.")

o = d.page("t_file", PARTS[4], "index.html을 더블클릭해서 열면 Failed to fetch가 나와요")
img, h, pt = shot("file", 96, 200, 1000)
o += [img, ring(1, pt, 50, 348, 184, 390, ERR)]
o += [side(1160, 250, 664, "주소창이 file://로 시작해요", "서버 없이 파일만 열어서 /classify로 요청을 보낼 수 없어요.", ERR, 1), side(1160, 540, 664, "http://127.0.0.1:8000을 열어요", "서버를 실행한 뒤 이 주소로 들어가요.", OK, 2)]
o.append(caption(200 + h + 44, "서버가 꺼져 있을 때도 같은 메시지가 나와요. 주소창과 서버 터미널을 확인해요.", 3, size=30))
d.save("t_file", o, "index.html을 더블클릭해도 페이지는 보여요. 그런데 분류하기를 누르면 Failed to fetch가 나와요. 주소창이 file로 시작하면 파일을 바로 연 거예요. app.js는 페이지와 같은 주소의 classify로 요청을 보내는데, 파일로 연 페이지에는 서버 주소가 없어요. 서버를 실행하고 127.0.0.1의 8000번으로 들어가면 돼요. 서버를 껐을 때도 같은 메시지가 나오니, 주소창을 먼저 보고 그다음 서버 터미널을 확인해요.")


# ===== part 6
def job(sid, title, facts, pick, color, whyline, note, part=None):
    o = d.page(sid, PARTS[5], title)
    o.append(table(96, 200, 1060, [("물어볼 것", 400), ("이 일에서는", 660)], facts, fs=32, rowh=122, attrs=STAGGER(1, 90)))
    o.append(f'<div{rise(2)}>' + nbox(1240, 260, 584, 220, pick, color, fs=42, mono=False) + '</div>')
    o.append(p(f"position:absolute;left:1240px;top:520px;width:584px;font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", e(whyline), rise(3)))
    d.save(sid, o, note, part=part)


job("j_cs", "문의 분류: 서버가 대신 답해도 돼요", [["쓰는 기기", "고객의 브라우저라 정할 수 없어요"], ["서버로 보내도 되나요", "돼요. 원래 상담원이 읽는 글이에요"], ["답이 틀리면", "상담원이 분류를 고쳐요"], ["모델이 없으면", "우리 서버가 대신 답해요"]], "서버로 보내기", SRV, "보내기 전에 화면에 알리고, 답한 곳을 기록해요.",
    "오늘 실행한 페이지예요. 고객이 어떤 브라우저를 쓸지 우리가 정할 수 없으니 모델이 없는 경우가 꼭 생겨요. 문의는 원래 상담원에게 보내는 글이라 서버로 보내도 괜찮아요. 대신 서버로 간다는 것을 먼저 알리고, 어디서 답했는지 함께 기록해요. 분류가 틀려도 상담원이 고칠 수 있어서 작은 모델로 시작하기 좋아요. 이 파트에 나오는 세 가지 일은 연습하려고 만든 예예요.", part=("p6", P[5]))
job("j_diary", "일기 요약: 모델이 없으면 버튼을 숨겨요", [["쓰는 기기", "고객의 휴대폰"], ["서버로 보내도 되나요", "안 돼요. 밖으로 보내지 않기로 약속했어요"], ["답이 틀리면", "원래 일기를 다시 읽으면 돼요"], ["모델이 없으면", "요약 버튼을 보여 주지 않아요"]], "기능 숨기기", VAL, "요약이 없어도 일기는 쓸 수 있어요.",
    "일기 앱에 요약 버튼을 넣는 일이에요. 이 앱은 일기를 밖으로 보내지 않겠다고 약속했어요. 그러니 모델이 없는 기기에서도 서버로 보내면 안 되고, 요약 버튼을 숨겨요. 요약이 없어도 일기를 쓰고 읽는 데는 문제가 없어요. 기기의 모델이 답하다가 실패했을 때도 오류를 알려 주고 멈춰요. 알리지 않고 서버로 다시 보내면 약속을 어기게 돼요.")
job("j_tablet", "창고 태블릿: 고른 모델을 앱에 넣어요", [["쓰는 기기", "회사가 산 같은 태블릿 열 대"], ["서버로 보내도 되나요", "창고에서 인터넷이 자주 끊겨요"], ["답이 틀리면", "직원이 바로 다시 골라요"], ["모델이 없으면", "앱을 설치할 때 미리 넣어 둬요"]], "앱에 모델 넣기", BL, "태블릿이 모두 같은 제품이라 한 대에서 먼저 시험해요.",
    "창고 직원이 태블릿으로 재고 메모를 분류하는 일이에요. 인터넷이 자주 끊겨서 서버로 보내는 대비책은 쓰기 어려워요. 대신 태블릿은 회사가 샀고 열 대가 모두 같은 제품이에요. 그래서 평가셋으로 고른 모델을 LiteRT-LM 같은 도구로 앱에 넣고, 한 대에서 메모리와 속도를 확인한 다음 나머지에 설치해요. 앱을 나눠 주기 전에 모델의 라이선스가 배포를 허용하는지도 확인해요.")

d.trouble([["ReferenceError: LanguageModel is not defined", "기능이 없는 브라우저에서 바로 사용했어요", '"LanguageModel" in window로 먼저 확인해요'],
           ["항상 unavailable이 나와요", "기기 사양이 모자라거나 한국어를 지원하지 않아요", "서버가 대신 답하게 해요"],
           ["내려받았는데 한국어로 쓸 수 없어요", "언어를 적지 않고 확인했어요", "OPTIONS에 ko를 적어요"],
           ["서버 오류 503", "Ollama가 꺼져 있어요", "brew services start ollama, Windows는 앱"],
           ["Failed to fetch", "파일로 열었거나 서버가 꺼져 있어요", "서버를 실행하고 http://127.0.0.1:8000"],
           ["업데이트한 뒤 답이 달라졌어요", "기기에 들어 있는 모델이 바뀌었어요", "평가셋을 다시 실행해요"]],
          "오늘 만난 문제를 증상으로 찾는 표예요. 위의 세 줄은 내장 모델을 확인할 때, 그다음 두 줄은 서버로 보낼 때 생기는 문제예요. 마지막 줄은 오류 메시지가 나오지 않아서 늦게 알게 돼요. 운영체제나 브라우저의 새 버전이 나오면 평가셋을 한 번 실행해 보세요.", fs=26, rowh=104, cols=(("메시지·증상", 700), ("원인", 500), ("해결", 528)))
d.recap([("기능이 있는지 확인할 때", "in", '"LanguageModel" in window', DEV), ("쓸 수 있는지 물을 때", "availability()", "LanguageModel.availability(OPTIONS)", DEV), ("기기의 모델에 물을 때", "create(), prompt()", "session.prompt(text, { responseConstraint })", DEV),
         ("대비책 서버를 실행할 때", "fastapi dev", "uv run fastapi dev server.py", SRV), ("서버 응답을 확인할 때", "response.ok", "if (!response.ok) throw new Error(…)", SRV), ("모델이 업데이트됐을 때", "평가셋", "같은 문의로 다시 재고 맞힌 수 비교하기", VAL)],
        "미니 프로젝트에서 인터넷 없이 문의를 나눠 보고, RAG 1강에서 회사 문서를 찾아 답하게 해요.",
        "오늘 쓴 것을 언제 쓰는지로 정리했어요. 위의 세 줄은 기기의 모델, 다음 두 줄은 서버, 마지막 줄은 모델이 바뀌었을 때 확인하는 방법이에요. 로컬 모델 골라 쓰기 과목은 여기까지예요. 미니 프로젝트에서는 모델을 고르고 문의를 나누는 일을 혼자 해 봐요. 다음 과목 RAG에서는 모델이 모르는 회사 문서를 찾아서 질문과 함께 넣어 줘요.", head="다음에 할 것")
d.cheatsheet("온디바이스 AI", ("확인한 값과 할 일", DEV, [("none", "기능이 없어요. 서버로 보내요"), ("unavailable", "기기나 조건을 지원하지 않아요. 서버로 보내요"), ("downloadable", "받기 버튼을 보여 주고, 서버가 답해요"), ("downloading", "진행률을 보여 주고, 서버가 답해요"), ("available", "기기에서 답해요. 문의를 서버로 보내지 않아요")]),
             ("정하고 확인할 것", VAL, [("같은 옵션", "확인할 때와 쓸 때 언어를 똑같이 넘겨요"), ("대비책", "보내도 되면 서버, 안 되면 기능 숨기기"), ("화면 안내", "누르기 전에 갈 곳, 답한 뒤에 답한 곳"), ("첫 다운로드", "고객이 누른 뒤에 시작하고 진행률을 보여요"), ("업데이트", "운영체제나 모델이 바뀌면 다시 평가해요"), ("앱에 넣기", "크기, 라이선스, 되돌릴 이전 파일을 확인해요")]),
             "한 장 요약이에요. 왼쪽은 확인한 값마다 페이지가 할 일이고, 오른쪽은 온디바이스 기능을 넣기 전에 정하고 확인할 것이에요. 만들고 싶은 기능이 있으면 오른쪽 목록부터 하나씩 답해 보세요.", kw=(260, 210))

ORDER = ["cover", "toc", "two", "kinds", "flow", "has", "avail", "opts", "create", "server", "run", "pick", "fetch", "tell", "ways", "apple", "mlkit", "own", "t_ko", "t_down", "t_os", "t_503", "t_file", "j_cs", "j_diary", "j_tablet", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", DEV, P[0], "two", "flow"), ("Search", BL, P[1], "has", "create"), ("Cloud", PUR, P[2], "server", "tell"), ("Tool", OR, P[3], "ways", "own"), ("Warning", RED, P[4], "t_ko", "t_file"), ("Settings", GR, P[5], "j_cs", "j_tablet")],
         "오늘은 여섯 파트예요. 먼저 같은 문의에 서버와 기기가 각각 답한 화면을 비교해요. 그다음 브라우저에 쓸 수 있는 모델이 있는지 확인하고, 없으면 우리 서버로 보내는 페이지를 실행해요. 휴대폰 앱 코드는 읽기만 해요. 뒤에서는 한국어 지원, 첫 다운로드, 업데이트에서 생기는 문제를 확인하고, 세 가지 일의 대비책을 정해 봐요.")
