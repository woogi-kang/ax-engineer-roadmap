"""Generates every slide of "구조화 출력" (LLM API와 프롬프팅 5강) and slides/deck.json.

Story: asked politely for JSON, the model adds a greeting and a ```json fence and json.loads() stops at the first character.
Part 1 sets up that failure (and the keys the model named itself) and the big picture. Part 2 writes the shape as Pydantic classes
and shows what Literal and Field block. Part 3 turns the classes into a JSON schema and hands it over with format=.
Part 4 checks the answer with model_validate_json() and reads a real ValidationError. Part 5 asks again with the error
and hands over to a person. Part 6 compares with the text format of 4강 and looks at answers that pass the check but are wrong
(하이라이터 becomes an empty order, 미니 스프링노트 becomes 스프링노트). Part 7 is two real jobs: the total from PRICES and pulling
a contact out of a message.

Every terminal line is real: tools/gen_responses.py (README answers, 142-01..05) and tools/gen_slides_extra.py
(142-06..13) ran ollama (Python) and pydantic 2.14.4 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M,
temperature 0, seed 7, on a 4-CPU Linux server (GitHub Actions, 2027-01-02).

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, framing, annotations, motion,
teaching, verify, review read for this deck):
1. one focal object a slide: the editor, the terminal or one diagram; the rest is a satellite
2. terms sit on the code as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide, the same as 1~4강: the customer's words orange, the model's raw answer teal, the
   output format and schema purple (4강), errors red, settings magenta; new here: a checked Python object green
5. a comparison changes one thing (format= on and off, Literal with and without "없음")
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "구조화 출력", subject="LLM API와 프롬프팅", n=5)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, FMT, ERR, SET, OBJ = OR, TEAL, PUR, RED, MAG, GR
P = ["JSON을 읽지 못한 코드", "주문 형식 정하기", "Ollama에 형식 넘기기", "받은 답 검사하기", "실패하면 다시 묻기", "검사를 통과한 틀린 답", "업무에 적용하기"]
E = [f"{i + 1}. {p_}" for i, p_ in enumerate(P)]


def wordwrap(rows, fs, width):
    """Breaks long rows at spaces. JSON and repr() rows break after a comma or a bracket, so a value is never cut in two."""
    out = []
    for kind, line in rows:
        cur = ""
        data = line.startswith("{") or "='" in line
        for w in re.split(r"(?<=[,{}\[\]]) " if data else " ", line):
            if cur and tw(cur + " " + w, fs) > width - 52:
                out.append((kind, cur))
                cur = w
            else:
                cur = (cur + " " + w) if cur else w
        out.append((kind, cur))
    return out


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def cut(code, start, end=None):
    s = code.index(start)
    return code[s:code.index(end, s) if end else len(code)].rstrip("\n")


PLAIN, ORDER = src("plain.py"), src("order.py")
X6, X7, X8, X9, X10 = (O(k).split("\n---\n") for k in ("142-06", "142-07", "142-08", "142-09", "142-10"))

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
art.append(p(f"position:absolute;left:1120px;top:240px;width:600px;box-sizing:border-box;padding:18px 26px;border-radius:14px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-family:{MONO};font-size:26px;line-height:1.5;color:#DCE6FF;white-space:pre", e('{"items": [{"product": "스프링노트",\n            "qty": 2}]}'), rise(1)))
art.append(arrow(1420, 380, 1420, 460, "#C4B2FF", 2, 5, 18))
art.append(p(f"position:absolute;left:1440px;top:395px;font-family:{MONO};font-size:24px;font-weight:700;color:#C4B2FF;white-space:nowrap", "검사", fade(2)))
art.append(p(f"position:absolute;left:1120px;top:490px;padding:14px 24px;border-radius:14px;background:#252C3A;border:3px solid #7EE787;"
             f"font-family:{MONO};font-size:28px;font-weight:700;color:#7EE787;white-space:pre", e("order.items[0].qty  # 2"), rise(3)))
d.cover(["구조화", "출력"], ["답의 형식을 클래스로 정하고", "받은 답을 검사해요"], art,
        "오늘은 모델의 답을 프로그램에서 바로 계산에 쓸 수 있는 데이터로 받아요. 4강에서는 프롬프트에 출력 형식을 글로 적었는데, 모델이 가끔 다르게 답했어요. 이번에는 답의 형식을 파이썬 클래스로 정해서 Ollama에 넘기고, 받은 답이 그 형식에 맞는지 검사해요. 화면 위쪽은 모델이 쓴 JSON이고, 아래쪽은 검사를 통과해 파이썬 객체가 된 주문이에요. 객체가 되면 order.items[0].qty처럼 점을 찍어 수량을 꺼내요.")

# =====================================================================================================================
# part 1
# =====================================================================================================================
o = d.page("plain", E[0], "JSON으로 달라고 했는데 json.loads()가 멈췄어요")
TAILP = PLAIN[PLAIN.index("raw = response"):]
c = Code(96, 200, 1728, TAILP, title="plain.py · 뒷부분", fs=26, sid="plain", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find("json.loads"), "json.loads(raw)", ERR))
lines = O("142-01").split("\n")
sep = lines.index("---")
f0, f1_ = lines.index("```json"), lines.index("```")
shown = [lines[0], lines[f0], lines[f0 + 1], f"… (JSON {f1_ - f0 - 3}줄은 다음 쪽에 있어요)", lines[f1_ - 1], lines[f1_], lines[sep - 1], "---", "Traceback (most recent call last):"]
shown += lines[sep + 2:sep + 4] + [f"… (json 모듈 안의 {len(lines) - sep - 5}줄은 줄였어요)"] + lines[-1:]
rows = out_rows("\n".join(shown), "ai")
rows = [(("dim" if t_.startswith("… (") else k_), t_) for k_, t_ in rows]
t = Term(96, 200 + c.h + 24, 1728, rows, fs=fit_fs(rows, 1728, 20), title="터미널 · uv run plain.py", sid="plain", lh=1.4)
o.append(t.html())
o.append(t.mark(2, 0, "물론입니다!", ERR))
o.append(t.mark(2, 1, "```json", ERR))
o.append(t.box(3, len(t.rows) - 1, "Expecting value: line 1 column 1 (char 0)", ERR))
d.save("plain", o, "모델이 JSON 앞에 인사말을 붙여서 프로그램이 첫 글자에서 멈췄어요. plain.py는 스프링노트 두 개랑 볼펜 하나 주문을 JSON으로 정리해 달라고 묻고, 받은 답을 json.loads로 읽어요. 답 가운데에 있는 JSON은 올바른데, 앞에는 물론입니다로 시작하는 문장이 있고 뒤에는 설명이 붙었어요. 백틱 세 개와 json은 마크다운에서 코드 블록을 여는 표시예요. json.loads는 전달받은 글이 처음부터 끝까지 JSON이어야 해서, 첫째 줄 첫 글자인 '물'에서 JSONDecodeError가 났어요. 오늘 보는 출력은 리눅스 서버에서 실제로 받은 결과예요. 컴퓨터가 다르거나 다시 실행하면 글자가 조금 달라질 수 있어요.", part=("p1", P[0]))

o = d.page("keys", E[0], "JSON만 잘라 내도 항목 이름이 코드와 달라요")
mj = "\n".join(lines[f0 + 1:f1_])
c1 = Code(96, 230, 820, mj, title="모델이 정한 이름", lang="json", fs=23, sid="keys")
WANT_ = '{\n  "items": [\n    {"product": "스프링노트", "qty": 2, "option": ""},\n    {"product": "볼펜", "qty": 1, "option": ""}\n  ]\n}'
c2 = Code(1004, 230, 820, WANT_, title="우리 코드가 읽는 이름", lang="json", fs=24, sid="keys")
o += [c1.html(), f'<div{rise(1)}>' + c2.html() + '</div>']
for k, (a_, b_) in enumerate((('"name"', '"product"'), ('"quantity"', '"qty"'))):
    o.append(c1.mark(2 + k, c1.find(a_), a_, ERR))
    o.append(c2.mark(2 + k, c2.find(b_), b_, OBJ))
o.append(c1.tag(4, c1.find('"total_items"'), "요청하지 않은 항목", ERR))
o.append(caption(230 + max(c1.h, c2.h) + 40, "item[\"product\"]로 읽으면 KeyError가 나요. 이름을 정해 주지 않으면 답마다 다를 수 있어요.", 5))
d.save("keys", o, "앞뒤 글을 잘라 내도 항목 이름이 달라서 쓸 수 없어요. 왼쪽이 모델이 쓴 JSON인데, 상품은 name, 수량은 quantity라고 적었고 요청하지 않은 unit과 total_items도 넣었어요. 우리 코드는 오른쪽처럼 product와 qty를 읽어요. 질문에 항목 이름을 적지 않았으니 모델이 그때그때 이름을 정해요. 질문을 조금 고치거나 모델을 바꾸면 count처럼 또 다른 이름이 올 수도 있어요. 그래서 이름과 타입을 코드로 정하고 Ollama에 함께 넘겨요. 오른쪽 JSON은 오늘 만들 형식을 보여 주려고 직접 적은 예시예요.")

o = d.page("big", E[0], "형식을 정해 넘기고, 받은 답을 검사한 뒤에 써요")
NODES = [("형식 정하기", "class Order(BaseModel)", OBJ, 96), ("넘기기", "format=스키마", FMT, 536), ("검사하기", "model_validate_json()", OBJ, 976), ("계산하기", "order.items → 합계", OBJ, 1416)]
for k, (h_, s_, c_, x) in enumerate(NODES):
    o.append(nbox(x, 280, 408, 160, h_, c_, s_, order=1, fs=34, mono=False, attrs=DELAY(k * 150)))
    if k < 3:
        o.append(arrow(x + 412, 360, x + 436, 360, GRAY, 1, 4, 12))
o.append(arrow(1180, 448, 1180, 560, ERR, 2, 5, 16))
o.append(nbox(976, 570, 408, 140, "ValidationError", ERR, "오류를 붙여 한 번 더", order=2, fs=30))
o.append(arrow(976, 640, 760, 640, ERR, 3, 5, 16))
o.append(nbox(340, 570, 408, 140, "또 실패하면", GRAY, "None, 상담원에게 넘기기", order=3, fs=30, mono=False))
o.append(caption(800, "검사를 통과한 주문만 합계 계산에 써요.", 4))
d.save("big", o, "주문 한 건을 형식 정하기, 넘기기, 검사하기, 계산하기 순서로 처리해요. 먼저 Pydantic 클래스로 주문의 필드와 타입을 정해요. 이 클래스를 JSON 스키마로 바꿔 format에 넘기면 모델이 그 형식에 맞는 글자만 써요. 받은 답은 model_validate_json으로 검사하고, 통과하면 파이썬 객체가 돼서 합계를 계산해요. 검사에 실패하면 오류 내용을 붙여 한 번 더 묻고, 또 실패하면 None을 반환해서 상담원이 고객에게 다시 물어봐요.")

# =====================================================================================================================
# part 2
# =====================================================================================================================
CLS = cut(ORDER, "from typing", "\n\n\ndef read_order").replace('\nMODEL = "qwen3:4b-instruct-2507-q4_K_M"\nPRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}\n', "")
o = d.page("model_cls", E[1], "주문의 필드와 타입을 정하는 클래스")
c = Code(96, 200, 1728, CLS, title="order.py", fs=28, sid="model_cls", path="~/llm-shop")
o.append(c.html())
o.append(c.under(1, c.find("class Item"), "BaseModel", OBJ))
o.append(c.mark(2, c.find("product: Literal"), 'Literal["형광펜", "스프링노트", "볼펜"]', FMT))
o.append(c.tag(2, c.find("product: Literal"), "세 상품 중 하나만", FMT))
o.append(c.mark(3, c.find("qty:"), "Field(ge=1, le=20)", FMT))
o.append(c.tag(3, c.find("qty:"), "1 이상 20 이하", FMT))
o.append(c.tag(4, c.find("option:"), "없으면 빈 문자열", GRAY))
o.append(c.tag(4, c.find("items:"), "Item이 담긴 리스트", OBJ))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 20}px;width:1728px;font-size:28px;color:{GRAY}", "전체 코드는 src/order.py에 있어요. llm-shop 폴더에 받아 두세요."))
o.append(why("Ollama에 넘길 때도, 받은 답을 검사할 때도 같은 클래스를 써요", 5))
d.save("model_cls", o, "주문의 형식을 Pydantic 클래스 두 개로 정해요. FastAPI 5강에서 주문 본문을 받을 때 쓴 BaseModel과 Field를 그대로 써요. product는 Literal에 적은 형광펜, 스프링노트, 볼펜 가운데 하나만 받아요. qty는 정수이고 Field로 1부터 20까지만 받아요. option은 기본값이 빈 문자열이라 답에 없어도 괜찮아요. Order에는 items 필드 하나가 있고, 여기에 Item을 여러 개 담은 리스트가 들어가요.", part=("p2", P[1]))

o = d.page("verr_hand", E[1], "정한 형식과 다른 값을 넣었을 때의 오류")
code = "Order.model_validate_json('{\"items\": [{\"product\": \"미니 스프링노트\", \"qty\": 0}]}')"
c = Code(96, 200, 1728, code, title="파이썬", fs=30, sid="verr_hand")
o.append(c.html())
o.append(c.mark(1, 0, "미니 스프링노트", ERR))
o.append(c.mark(1, 0, '"qty": 0', ERR))
rows = out_rows(X8[0], "out", err_words=("validation error",)) + [("out", X8[1])]
t = Term(96, 200 + c.h + 30, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널", sid="verr_hand", lh=1.9)
o.append(t.html())
o.append(t.mark(2, t.find("items.0.product"), "items.0.product", ERR))
o.append(t.mark(3, t.find("items.0.qty"), "items.0.qty", ERR))
o.append(t.mark(4, len(t.rows) - 1, X8[1], SET))
d.save("verr_hand", o, "정한 형식과 다른 값을 일부러 넣고 오류를 읽어 봐요. 모델은 호출하지 않았어요. 상품은 목록에 없는 미니 스프링노트이고 수량은 0이라 두 필드가 모두 틀렸어요. 첫 줄의 2 validation errors가 틀린 곳의 수예요. items.0.product는 items 리스트의 0번째 품목에 있는 product 필드를 가리켜요. 바로 아래에 받을 수 있는 세 값이 나와요. items.0.qty에는 1 이상이어야 한다고 적혀 있어요. 틀린 곳의 수만 필요하면 error_count를 호출해요.")

# =====================================================================================================================
# part 3
# =====================================================================================================================
sch = O("142-02").split("\n")
s0, s1 = sch.index('    "Item": {'), sch.index('    }')
o = d.page("schema", E[2], "클래스를 JSON 스키마로 바꾼 결과")
part_ = sch[s0:s1 + 1]
mid = [i for i, l in enumerate(part_) if '"qty"' in l][0]
c1 = Code(96, 200, 840, "\n".join(l[4:] for l in part_[:mid]), title="Order.model_json_schema() · Item 앞", lang="json", fs=23, sid="schema")
c2 = Code(984, 200, 840, "\n".join(l[4:] for l in part_[mid:]), title="Item 뒤", lang="json", fs=23, sid="schema")
o += [c1.html(), c2.html()]
o.append(c1.band(1, c1.find('"enum"'), c1.find('"enum"') + 4, FMT, 0.30))
o.append(c1.tag(1, c1.find('"enum"'), "Literal의 세 값", FMT))
o.append(c2.mark(2, c2.find('"maximum"'), '"maximum": 20', FMT))
o.append(c2.mark(2, c2.find('"minimum"'), '"minimum": 1', FMT))
o.append(c2.tag(2, c2.find('"maximum"'), "Field(ge=1, le=20)", FMT))
o.append(c2.tag(3, c2.find('"default"'), 'option: str = ""', FMT))
o.append(c2.band(4, c2.find('"required"'), c2.find('"required"') + 3, FMT, 0.30))
o.append(c2.tag(4, c2.find('"required"'), "꼭 있어야 하는 필드", FMT))
d.save("schema", o, "Order.model_json_schema()를 호출하면 클래스에 적은 규칙이 JSON 스키마로 바뀌어요. JSON 스키마는 JSON에 어떤 항목이 있어야 하는지 적는 표준 형식이에요. 화면에는 Item 부분만 둘로 나눠 옮겼고, 보라색 글씨가 파이썬 클래스에 적은 코드예요. Literal의 세 값은 enum으로, Field의 ge와 le는 minimum과 maximum으로 바뀌었어요. 기본값이 없는 product와 qty는 required에 들어가요. option은 기본값이 있어서 여기에 없어요.", part=("p3", P[2]))

CALL = cut(ORDER, "        response = ollama.chat(", "        raw = response")
o = d.page("format", E[2], "format=에 스키마를 넘기면 JSON만 와요")
c = Code(96, 200, 860, CALL, title="order.py · read_order() 안", fs=26, sid="format", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find("format="), "format=Order.model_json_schema()", FMT))
rows = [("you", O("142-03").split("\n")[0].removeprefix("고객: "))] + out_rows(X6[0], "ai")
t = Term(996, 200, 828, wordwrap(rows, 27, 828), fs=27, title="고객의 말과 모델이 쓴 답", sid="format")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
for k_ in ('"items"', '"product"', '"qty"'):
    o.append(t.mark(3, t.find(k_), k_, FMT))
o.append(caption(200 + c.h + 50, "항목 이름도 클래스에 적은<br>items, product, qty로 왔어요.", 4, w=860))
o.append(caption(200 + c.h + 177, "모델은 스키마를 읽지 못해요.<br>필드의 뜻은 프롬프트에도 적어요.", 5, color=FMT, w=860))
d.save("format", o, "ollama.chat에 format 인자를 추가하고 앞에서 본 스키마를 넘겼어요. Ollama는 모델이 다음 토큰을 고를 때마다 스키마에 맞지 않는 후보를 지워요. 그래서 인사말과 백틱 없이 JSON만 왔고, 항목 이름도 클래스와 같아요. 그렇다고 모델이 스키마를 읽고 따른 것은 아니에요. Ollama는 스키마를 후보를 지우는 데만 쓰고 모델이 읽는 글에는 넣지 않아요. 클래스에 필드 설명을 자세히 적어도 모델은 볼 수 없으니, 필드의 뜻과 규칙은 system 메시지 같은 프롬프트에도 적어요.")

o = d.page("format_mask", E[2], "스키마에 맞지 않는 후보는 고르기 전에 지워요")
rows = [("you", "고객: 미니 스프링노트 세 개요"), ("ai", '{"items": [{"product": "')]
t = Term(96, 200, 1728, rows, fs=34, lh=1.7, title="고객의 말과 모델이 지금까지 쓴 글", sid="format_mask")
o.append(t.html())
cy = 200 + t.h + 34
o.append(p(f"position:absolute;left:96px;top:{cy}px;font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", "바로 뒤에 올 글자 후보"))
CAND = [("미", "미니 …", ERR), ("스", "스프링노트", OBJ), ("형", "형광펜", OBJ), ("볼", "볼펜", OBJ)]
by = cy + 50
for k, (c_, w_, col) in enumerate(CAND):
    o.append(nbox(96 + k * 440, by, 408, 150, c_, GRAY, w_, fs=44, mono=False))
o.append(p(f"position:absolute;left:96px;top:{by}px;width:408px;height:150px;box-sizing:border-box;border-radius:16px;border:5px solid {ERR};background:rgba(246,245,241,0.72)", "", fade(1)))
o.append(p(f"position:absolute;left:130px;top:{by + 72}px;width:340px;height:6px;background:{ERR}", "", fade(1)))
o.append(p(f"position:absolute;left:96px;top:{by + 166}px;width:408px;font-size:28px;line-height:1.4;font-weight:700;color:{ERR};text-align:center;word-break:keep-all", "이 글자로 시작하는 상품이 없어요", fade(1)))
o.append(p(f"position:absolute;left:536px;top:{by + 166}px;width:1288px;font-size:28px;line-height:1.4;font-weight:700;color:{OBJ};text-align:center;word-break:keep-all", "상품 이름이 될 수 있어서 남겨요", fade(2)))
o.append(p(f"position:absolute;left:536px;top:{by}px;width:408px;height:150px;box-sizing:border-box;border-radius:16px;border:6px solid {OBJ}", "", fade(3)))
o.append(caption(by + 240, "모델은 남은 후보에서만 골라요. \"미니\"라고 쓸 방법이 없어요.", 3))
o.append(caption(by + 310, "후보는 과정을 보여 주려고 만든 예시예요. 실제 후보와 확률은 1강 실습 3에서 확인했어요.", color=GRAY, size=26))
d.save("format_mask", o, "상품 이름을 쓰기 직전에 후보가 지워지는 과정이에요. 고객은 미니 스프링노트 세 개를 주문했고, 모델은 product의 여는 따옴표까지 썼어요. 고객의 말대로라면 다음 글자는 미가 자연스러워요. 하지만 스키마의 enum에는 형광펜, 스프링노트, 볼펜만 있어서 Ollama가 미를 지워요. 나머지 세 글자는 상품 이름의 첫 글자라 남아요. 모델이 토큰을 하나 쓸 때마다 이 과정을 반복해요. 이렇게 하면 형식은 맞지만, 고객이 주문한 것이 미니였다는 사실은 product에 남지 않아요. 화면의 후보는 설명하려고 만든 예시라서 확률은 적지 않았어요.")

o = d.page("format_off", E[2], "같은 질문에서 format만 빼면 사람이 읽는 글이 와요")
r7 = X7[0].split("\n")
rows = [("you", O("142-03").split("\n")[0])] + [("ai", l.rstrip()) for l in r7]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 36), lh=1.7, title="고객의 말과 format 없이 받은 답", sid="format_off", max_h=760)
o.append(t.html())
o.append(t.rows_band(1, 1, len(t.rows) - 1, ERR, 0.16))
o.append(caption(200 + t.h + 40, "system 메시지와 고객의 말은 그대로예요. 이 답을 다음 파트에서 검사해요.", 2))
d.save("format_off", o, "format 인자만 빼고 같은 질문을 보냈더니 목록으로 정리한 글이 왔어요. 사람이 읽기에는 편하지만, 프로그램에서 상품과 수량을 꺼내려면 줄마다 글자를 찾아 잘라야 해요. 다음 답이 같은 모양으로 온다는 보장도 없고요. 이 글을 그대로 검사하면 어떤 오류가 나는지 4파트에서 확인해요.")

# =====================================================================================================================
# part 4
# =====================================================================================================================
o = d.page("validate", E[3], "검사를 통과하면 파이썬 객체로 써요")
VC = 'raw = response.message.content\norder = Order.model_validate_json(raw)\nprint(repr(order))\nprint(order.items[0].product, order.items[0].qty)'
c = Code(96, 200, 1728, VC, title="검사하고 값 꺼내기", fs=32, sid="validate")
o.append(c.html())
o.append(c.mark(1, 1, "Order.model_validate_json(raw)", OBJ))
o.append(c.under(3, 3, "order.items[0].product", OBJ))
ty = 200 + c.h + 30
rows = [("ok", X6[1]), ("out", X6[2])]
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널", sid="validate", lh=1.8)
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(2, 0, "Item(product='스프링노트', qty=2, option='줄 없음')", OBJ, alpha=0.3))
o.append(t.mark(3, 1, X6[2], OBJ))
o.append(caption(ty + t.h + 40, "qty가 정수 2로 들어 있어서 가격과 바로 곱해요.", 4))
d.save("validate", o, "model_validate_json은 JSON을 읽고 클래스의 규칙과 맞는지 검사한 뒤 Order 객체를 반환해요. 출력한 객체를 보면 Order 안에 Item 두 개가 들어 있어요. 이제 order.items[0].product처럼 점을 찍어 값을 꺼내요. 모델이 option을 쓰지 않은 볼펜에는 기본값인 빈 문자열이 들어갔어요. 검사하기 전의 글자는 계산에 쓰지 않고, 통과한 객체만 써요.", part=("p4", P[3]))

o = d.page("verr_model", E[3], "검사에서 걸러 낸 두 답: JSON이 아닌 글, 잘린 JSON")
rows = [("py", "Order.model_validate_json(raw)   # format 없이 받은 답")] + out_rows(X7[1], "out", err_words=("validation error",)) + [("out", X7[2])]
t = Term(96, 200, 1728, rows, fs=26, lh=1.7, title="파이썬 · format 없이 받은 답", sid="verr_model")
o.append(t.html())
o.append(t.mark(1, t.find("Invalid JSON"), "Invalid JSON: expected value at line 1 column 1", ERR))
o.append(t.mark(2, len(t.rows) - 1, X7[2], SET))
X12 = O("142-12").split("\n---\n")
ty = 200 + t.h + 24
rows = [("py", f"raw = '{X12[0]}'"), ("py", "Order.model_validate_json(raw)")] + out_rows("\n".join(X12[1].split("\n")[:2]), "out", err_words=("validation error",))
t2 = Term(96, ty, 1728, rows, fs=26, lh=1.7, title="파이썬 · 일부러 자른 JSON", sid="verr_model")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, t2.find("Invalid JSON"), "Invalid JSON: EOF while parsing a string", ERR))
o.append(caption(ty + t2.h + 34, "format=을 써도 답이 길이 제한에 걸리면 JSON이 끝나기 전에 잘려요.", 4))
d.save("verr_model", o, "format을 쓰더라도 검사는 필요해요. 위쪽은 format 없이 받은 글을 검사한 결과예요. 주문 상품이라는 말로 시작하는 글이라서, 첫 글자부터 JSON이 아니라는 오류가 나요. 아래쪽은 올바른 JSON을 중간에서 잘라 넣은 결과예요. EOF는 end of file의 약자로, 읽는 도중에 글이 끝났다는 뜻이에요. 2강에서 num_predict에 걸린 답이 중간에 끊긴 것을 봤어요. format을 넘겨도 답이 길이 제한에 걸리는 것은 막지 못해서, 주문이 길면 이 오류가 날 수 있어요. except ValidationError로 처리하면 프로그램이 멈추지 않아요.")

# =====================================================================================================================
# part 5
# =====================================================================================================================
RO = cut(ORDER, "def read_order", "\n\n\nif __name__")
o = d.page("retry_code", E[4], "오류를 붙여 한 번 더 묻고, 또 틀리면 None을 반환해요")
c = Code(96, 196, 1728, RO, title="order.py", fs=19, sid="retry_code", path="~/llm-shop")
o.append(c.html())
o.append(c.lsp(1, c.find("for attempt"), 1))
o.append(c.lsp(2, c.find("try:"), 2))
o.append(c.lsp(3, c.find("except ValidationError"), 4))
o.append(c.lsp(4, c.find("return None"), 1))
o.append(lspot_off(5))
o.append(c.tag(5, c.find('messages.append({"role": "user"'), "오류를 붙여 다시 묻기", ERR))
o.append(c.tag(5, c.find("return None"), "상담원에게 넘겨요", GRAY))
o.append(why("답 하나가 틀려도 프로그램이 멈추지 않아요", 5))
d.save("retry_code", o, "read_order는 형식이 맞는 답을 받을 때까지 최대 두 번 물어요. tries가 모두 몇 번 물을지 정하는 값이에요. 답을 받으면 검사하고, 통과하면 바로 Order를 반환해요. 실패하면 틀린 곳의 수를 출력하고, 모델의 답은 assistant로, 오류 내용은 user로 messages에 추가해요. 3강에서 대화를 이어 간 방법과 같아요. 다음 요청에서 모델은 자기가 쓴 답과 오류를 함께 읽어요. 두 번 모두 실패하면 None을 반환하고, 호출한 코드가 상담원에게 넘기는 안내를 출력해요.", part=("p5", P[4]))

SHAPE = ('EXAMPLE = \'{"items": [{"product": "상품 이름", "qty": 1, "option": ""}]}\'\n'
         'messages.append({"role": "user", "content": f"형식이 틀렸어요: {error}\\n이 모양의 JSON만 써 주세요: {EXAMPLE}"})')
o = d.page("retry_run", E[4], "원하는 형식을 알려 주지 않으면 다시 물어도 틀려요")
r4 = O("142-04").split("\n\n")[0].split("\n")
rows = [("cmd", "uv run order.py")] + [("you", r4[0])] + [("err", l) for l in r4[1:3]] + [("ai", r4[3])]
t = Term(96, 200, 1728, rows, fs=36, lh=1.6, title="터미널 · format= 줄을 지우고 실행한 첫 번째 고객", sid="retry_run")
o.append(t.html())
o.append(t.mark(1, 2, "1곳", ERR))
o.append(t.mark(2, 3, "1곳", ERR))
o.append(t.box(3, 4, r4[3], GRAY))
cy = 200 + t.h + 36
o.append(caption(cy, "세 고객 모두 두 번 다 실패했어요. 프롬프트에 JSON도 필드 이름도 적혀 있지 않아요.", 4))
c = Code(96, cy + 76, 1728, SHAPE, title="다시 물을 때 원하는 JSON을 예로 적어요", fs=24, sid="retry_run", path="order.py")
o.append(f'<div{rise(5)}>' + c.html() + '</div>')
o.append(c.mark(6, c.find("EXAMPLE ="), '{"items": [{"product": "상품 이름", "qty": 1, "option": ""}]}', OBJ))
o.append(c.mark(6, c.find("messages.append"), "{EXAMPLE}", OBJ))
o.append(caption(cy + 76 + c.h + 34, "먼저 format=으로 형식을 제한하고, 다시 묻기는 실패했을 때만 써요.", 7))
d.save("retry_run", o, "틀렸다는 말만으로는 모델이 형식을 고치지 못했어요. 다시 묻는 과정을 보려고 order.py에서 format 줄을 지우고 실행했더니, 두 답이 모두 검사에 실패해서 상담원에게 넘긴다는 안내가 나왔어요. 나머지 두 고객도 같았어요. 모델이 읽은 글을 보면 이유를 알 수 있어요. system 메시지에는 JSON으로 답하라는 말도, items와 product와 qty라는 이름도 없어요. 오류 내용도 JSON이 아니라고만 알려 줘요. format을 쓸 수 없는 모델이라면 아래 코드처럼 원하는 JSON을 예로 보여 줘요. 실제 상품을 적으면 모델이 그 상품을 그대로 옮겨 쓸 수 있어서, 예시에는 상품 이름이라고 적었어요. 이 코드로 다시 실행하자 첫 번째와 세 번째 고객은 두 번째 답이 검사를 통과했어요. 하이라이터를 주문한 고객은 모델이 JSON 앞뒤에 또 설명을 붙여서 두 번 모두 실패했고요. 그래서 예시만 믿지 않고 format을 먼저 써요.")

# =====================================================================================================================
# part 6
# =====================================================================================================================
o = d.page("vs141", E[5], "4강은 글로 부탁했고, 5강은 쓸 수 있는 글자를 제한해요")
rows_ = [["형식을 적는 곳", "프롬프트의 [출력 형식]", "Pydantic 클래스"], ["전달하는 방법", "모델이 읽는 글로 보내요", "JSON 스키마로 보내고 Ollama가 후보를 지워요"], ["형식이 틀리는 경우", "이유에 쉼표가 빠진 답이 있었어요", "길이 제한에 걸려 답이 잘릴 때예요"],
         ["받은 답을 읽는 방법", "\"분류:\"로 시작하는 줄을 찾아요", "model_validate_json()으로 객체를 만들어요"], ["내용이 맞는지", "알 수 없어요", "알 수 없어요"]]
o.append(table(96, 210, 1728, [("", 360), ("4강 프롬프트에 적기", 640), ("5강 구조화 출력", 728)], rows_, fs=28, rowh=110, colors={(2, 2): OBJ, (3, 2): OBJ, (4, 1): ERR, (4, 2): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "어느 방법을 써도 내용이 맞는지는 따로 확인해야 해요.", 2))
d.save("vs141", o, "두 방법은 형식을 지키게 하는 방식이 달라요. 4강에서는 프롬프트에 분류와 이유를 두 줄로 써 달라고 적었어요. 모델이 읽고 따르는 부탁이라서, 이유가 쉼표로 나뉘어 올 때도 있고 무난 중립처럼 쉼표 없이 올 때도 있었어요. 오늘은 스키마에 맞지 않는 토큰을 Ollama가 지우니까 형식을 벗어난 글자를 쓸 수 없어요. 답이 길이 제한에 걸려 잘렸을 때만 형식이 틀려요. 마지막 줄은 두 방법이 같아요. 형식이 맞아도 내용은 틀릴 수 있고, 다음 쪽에서 실제로 틀린 주문 두 건을 봐요.", part=("p6", P[5]))

r3 = O("142-03").split("\n\n")
g2, g = r3[1].split("\n"), r3[2].split("\n")
assert g2 == ["고객: 하이라이터 하나 주세요", "합계 0원"] and g[1].startswith("- 스프링노트 3개")
o = d.page("trap", E[5], "틀린 주문 두 건이 검사를 통과했어요")
rows = [("cmd", "uv run order.py")] + [("you", g2[0]), ("ai", g2[1])] + [("you", g[0])] + [("ai", l) for l in g[1:]]
t = Term(96, 200, 1728, rows, fs=36, lh=1.75, title="터미널 · 두 번째와 세 번째 고객", sid="trap")
o.append(t.html())
o.append(t.ring(1, 1, "하이라이터", Q))
o.append(t.mark(1, 2, "합계 0원", ERR))
o.append(t.ring(2, 3, "미니 스프링노트", Q))
o.append(t.box(3, 4, "스프링노트 3개", ERR))
gy = 200 + t.h + 50
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{gy}px;width:1728px;box-sizing:border-box;padding:24px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {FMT}">'
         + p(f"font-size:30px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
             f'<span style="font-family:{MONO};color:{FMT}">items: list[Item]</span>에는 최소 개수를 적지 않아서, 빈 리스트도 통과해요.') + '</div>')
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:{gy + 114}px;width:1728px;box-sizing:border-box;padding:24px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {FMT}">'
         + p(f"font-size:30px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
             'product에는 세 상품만 쓸 수 있어서, 목록에 없는 상품도 셋 중 하나로 바뀌어요.') + '</div>')
d.save("trap", o, "오류는 없었지만 두 번째와 세 번째 고객의 주문은 틀렸어요. 두 번째 고객은 형광펜을 하이라이터라고 불렀어요. 모델은 둘이 같은 상품이라고 보지 못하고 품목이 없는 주문을 답했어요. 빈 리스트도 리스트라서 검사를 통과했고 합계는 0원이 됐어요. 세 번째 고객은 목록에 없는 미니 스프링노트를 주문했는데 일반 스프링노트 3개로 바뀌었고 합계도 13,500원으로 계산됐어요. 옵션에 미니라고 남기는 했지만 상품은 틀렸어요. 수량도 마찬가지예요. 1부터 20까지만 쓸 수 있어서, 스프링노트 서른 개를 주문했더니 3개로 적혔고 이 답도 검사를 통과했어요. 검사는 형식만 확인하기 때문에 이런 주문은 코드나 사람이 한 번 더 확인해야 해요.")

o = d.page("trap_fix", E[5], "\"없음\"을 추가해도 모델은 스프링노트를 골랐어요")
FIX = 'product: Literal["형광펜", "스프링노트", "볼펜", "없음"]'
c = Code(96, 200, 1728, FIX, title="order.py · Item의 product 필드", fs=36, sid="trap_fix")
o.append(c.html())
o.append(c.mark(1, 0, '"없음"', OBJ))
ty = 200 + c.h + 30
rows = [("you", g[0]), ("ai", X9[0]), ("ok", X9[1])]
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 40), lh=1.7, title="고객의 말, 모델의 답, 검사한 객체", sid="trap_fix")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 1, '"product": "스프링노트"', ERR))
o.append(caption(ty + t.h + 50, "모델은 스키마를 읽지 못해서 \"없음\"이라는 값이 생긴 것을 몰라요.", 4))
d.save("trap_fix", o, "목록에 없는 상품을 표시하려고 Literal에 없음을 추가했지만, 모델은 이번에도 스프링노트 3개라고 답했어요. 없음은 스키마에만 있고 모델이 읽는 system 메시지에는 나오지 않으니, 모델은 없음을 쓸 수 있다는 것도, 언제 써야 하는지도 알 수 없어요. 다음 쪽에서 system 메시지에 규칙을 한 문장 추가해요.")

X11 = O("142-11").split("\n---\n")
RULE11 = X11[0].split("뿐이에요. ")[1]
o = d.page("trap_rule", E[5], "규칙을 적어도 이 모델은 스프링노트라고 답했어요")
c = Code(96, 200, 1728, 'SYSTEM = "' + X11[0] + '"', title="read_order()의 system 메시지", fs=fit_fs([("out", 'SYSTEM = "' + X11[0] + '"')], 1728, 24), sid="trap_rule")
o.append(c.html())
o.append(c.mark(1, 0, RULE11, OBJ))
ty = 200 + c.h + 30
rows = [("you", g[0])] + [("ai", l) for l in X11[1].split("\n")] + [("ok", X11[2])]
t = Term(96, ty, 1728, rows, fs=27, lh=1.5, title="고객의 말, 모델의 답, 검사한 객체", sid="trap_rule")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, t.find('"product"'), '"product": "스프링노트"', ERR))
o.append(caption(ty + t.h + 40, "결제하기 전에 주문 내용을 고객에게 보여 주고 확인받아요.", 4))
d.save("trap_rule", o, "언제 없음을 써야 하는지 알려 줘도 이 모델은 틀렸어요. system 메시지 끝에 상품 목록에 없는 것을 주문하면 product를 없음으로 적으라는 문장을 추가했어요. 이제 모델도 읽을 수 있는 규칙이에요. 그런데도 스프링노트 3개라고 답했고, 앞에서는 옵션에 남았던 미니라는 말도 사라졌어요. 더 큰 모델은 규칙을 따를 수도 있지만, 결과를 재 보기 전에는 알 수 없어요. 앞의 하이라이터 주문은 달랐어요. 하이라이터는 형광펜이라고 system 메시지에 적어 주자 형광펜 1개로 읽었어요. 프롬프트로 고칠 수 있는 주문과 고치지 못하는 주문이 있으니, 돈을 받기 전에 스프링노트 3개, 13,500원이 맞는지 고객에게 보여 주고 확인받아요. 6강에서는 모델이 몇 번 틀리는지 숫자로 재요.")

# =====================================================================================================================
# part 7
# =====================================================================================================================
MAINB = cut(ORDER, '        order = read_order(text)')
o = d.page("x_total", E[6], "합계는 모델에게 묻지 않고 코드로 계산해요")
c = Code(96, 200, 1728, 'PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}\n\n' + "\n".join(l[4:] for l in MAINB.split("\n")), title="order.py", fs=22, sid="x_total", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find("total += PRICES"), "PRICES[item.product] * item.qty", OBJ))
o.append(c.mark(2, c.find("if order is None"), "if order is None:", GRAY))
o.append(c.tag(2, c.find("if order is None"), "빈 주문은 아직 못 막아요 (실습 6)", ERR))
ty = 200 + c.h + 24
f1 = r3[0].split("\n")
t = Term(96, ty, 1728, [("you", f1[0])] + [("ai", l.rstrip()) for l in f1[1:]], fs=24, title="터미널 · 첫 번째 고객", sid="x_total")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(3, len(t.rows) - 1, "14,000원", OBJ))
d.save("x_total", o, "모델에게는 상품과 수량을 찾는 일만 맡기고, 금액은 코드가 PRICES로 계산해요. 모델은 셈을 틀릴 수 있고, 프롬프트에 적지 않은 가격은 지어낼 수도 있어요. qty는 검사를 통과한 정수라서 가격과 바로 곱해요. 첫 번째 고객의 합계는 스프링노트 두 개 9,000원에 볼펜 5,000원을 더한 14,000원이에요. read_order가 None을 반환하면 계산하지 않고 상담원에게 넘겨요. 이 조건은 품목이 없는 주문을 걸러 내지 못해서 앞에서 합계 0원이 나왔어요. 실습 6에서 조건을 하나 추가해 고쳐요.", part=("p7", P[6]))

o = d.page("x_contact", E[6], "메시지에서 이름과 전화번호를 뽑고 원문과 비교해요")
CT = cut(src("contact.py"), "class Contact").replace("\n\n\ntext", "\n\ntext")
c = Code(96, 200, 1080, CT, title="contact.py", fs=20, sid="x_contact", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(2, c.find("format="), "format=Contact.model_json_schema()", FMT))
o.append(c.mark(3, c.find("contact ="), "Contact.model_validate_json(response.message.content)", OBJ))
o.append(c.mark(4, c.find("if contact.phone"), "contact.phone and contact.phone in text", OBJ))
o.append(p(f"position:absolute;left:1216px;top:210px;width:608px;font-size:22px;font-weight:700;color:{GRAY}", "고객 메시지", fade(1)))
o.append(p(f"position:absolute;left:1216px;top:250px;width:608px;font-size:32px;line-height:1.5;color:{Q};word-break:keep-all", e(X10[0]), fade(1)))
t = Term(1216, 400, 608, wordwrap([("ok", X10[1]), ("out", "번호가 원문에 있어요")], 24, 608), fs=24, lh=1.7, title="터미널 · uv run contact.py", sid="x_contact")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(4, t.find("번호가 원문에"), "번호가 원문에 있어요", OBJ))
o.append(caption(200 + c.h + 40, "전화번호처럼 그대로 옮겨야 하는 값은 원문에 있는지 코드로 확인해요.", 5))
o.append(p(f"position:absolute;left:96px;top:{200 + c.h + 100}px;width:1728px;font-size:28px;color:{GRAY}", "전체 코드는 src/contact.py에 있어요."))
d.save("x_contact", o, "주문이 아닌 글도 같은 방법으로 처리해요. 상품을 찾으러 오겠다는 메시지에서 이름, 전화번호, 찾으러 오는 때를 뽑아 Contact 객체로 만들었어요. 전화번호가 틀리면 연락할 수 없으니, 뽑은 번호가 고객의 메시지에 그대로 있는지 in으로 확인해요. 모델이 숫자를 바꿨거나 하이픈을 뺐으면 다르다고 나와요. 앞에 contact.phone을 한 번 더 쓴 이유는 빈 문자열 때문이에요. 번호가 없는 메시지를 보냈더니 phone에 빈 문자열이 왔는데, 파이썬에서는 빈 문자열이 어떤 글에나 들어 있다고 나와요. 그래서 번호가 비었는지 먼저 확인해요. 고객의 이름과 전화번호는 개인정보이니, 클라우드 모델에 보내기 전에 회사의 규정을 확인해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)", "JSON 앞에 인사말이나 ```json이 붙었어요", "format=으로 스키마를 넘겨요"],
           ["ValidationError … Input should be '형광펜', '스프링노트' or '볼펜'", "목록에 없는 상품이 왔어요", "고객에게 주문 내용을 확인받아요"],
           ["ValidationError … Invalid JSON: EOF while parsing …", "답이 길이 제한에 걸려 잘렸어요", "num_predict를 늘리고 다시 물어요"],
           ["ModuleNotFoundError: No module named 'pydantic'", "패키지를 설치하지 않았어요", "uv add pydantic"],
           ["오류는 없는데 합계가 0원이에요", "품목이 없는 주문도 검사를 통과해요", "order.items가 비었는지 확인해요"],
           ["오류는 없는데 상품이 달라요", "목록에 없는 상품이 셋 중 하나로 바뀌었어요", "결제 전에 고객에게 확인받아요"]],
          "위쪽 네 줄은 오류 메시지의 마지막 줄로 찾고, 아래쪽 두 줄은 결과를 보고 찾아요. 합계가 0원이거나 상품이 바뀐 주문은 아무 메시지도 나오지 않으니, 코드에 조건을 추가하고 결제 전에 고객에게 확인받아요.",
          cols=(("메시지나 증상", 760), ("원인", 520), ("해결", 448)), fs=24, rowh=108)
d.recap([("답의 형식을 정할 때", "BaseModel", "class Order(BaseModel): items: list[Item]", OBJ),
         ("받을 값을 제한할 때", "Literal, Field", 'Literal["스프링노트", ...], Field(ge=1, le=20)', FMT),
         ("Ollama에 형식을 넘길 때", "format=", "format=Order.model_json_schema()", FMT),
         ("받은 답을 검사할 때", "model_validate_json", "Order.model_validate_json(raw)", OBJ),
         ("검사에 실패했을 때", "ValidationError", "except ValidationError as error:", ERR)],
        "다음 강의에서는 정답을 붙인 리뷰 20개로 프롬프트를 채점하고, 리뷰 안에 숨긴 지시도 시험해요.",
        "오늘 쓴 코드를 쓰는 상황별로 정리했어요. 답의 형식은 BaseModel 클래스로 정하고, 받을 값은 Literal과 Field로 제한해요. 클래스를 스키마로 바꿔 format에 넘기고, 받은 답은 model_validate_json으로 검사해요. 실패하면 ValidationError를 처리해서 한 번 더 묻거나 상담원에게 넘겨요. 회사에서는 실패한 답을 기록하고, 빈 주문과 재고처럼 스키마에 없는 규칙을 코드로 따로 검사해요.")
d.cheatsheet("구조화 출력 코드",
             ("형식 정하기", OBJ, [("class X(BaseModel)", "필드 이름과 타입"), ("Literal[...]", "적어 둔 값 중 하나만"), ("Field(ge=, le=)", "숫자의 범위"),
                                ('= ""', "답에 없을 때 쓸 기본값"), ("list[Item]", "Item 여러 개. 비어 있어도 통과해요"), ("if not order.items", "빈 주문은 코드로 확인하기")]),
             ("넘기고 검사하기", FMT, [("model_json_schema()", "클래스를 JSON 스키마로"), ("format=스키마", "스키마에 맞는 글자만 쓰게 하기"), ("model_validate_json()", "검사하고 객체로 바꾸기"),
                                    ("ValidationError", "틀린 위치와 이유"), ("error_count()", "틀린 곳의 수"), ("return None", "상담원에게 넘기기")]),
             "왼쪽은 형식을 정하는 문법이고, 오른쪽은 Ollama에 넘기고 검사하는 코드예요. 왼쪽 마지막 줄은 실습 6에서 추가하는 조건이에요. 6강에서도 리뷰의 분류와 이유를 이런 클래스로 받아요.", kw=(330, 360))

PARTS = [("Lightbulb", Q, P[0], "plain", "big"), ("Code", OBJ, P[1], "model_cls", "verr_hand"), ("Link", FMT, P[2], "schema", "format_off"),
         ("Search", OBJ, P[3], "validate", "verr_model"), ("Activity", ERR, P[4], "retry_code", "retry_run"), ("Warning", ERR, P[5], "vs141", "trap_rule"),
         ("Star", A, P[6], "x_total", "x_contact")]
WANT = ["cover", "toc", "plain", "keys", "big", "model_cls", "verr_hand", "schema", "format", "format_mask", "format_off", "validate", "verr_model", "retry_code", "retry_run",
        "vs141", "trap", "trap_fix", "trap_rule", "x_total", "x_contact", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "모델의 답을 읽지 못하고 멈춘 코드를 고쳐서 주문의 합계를 계산해요. 1파트에서 멈춘 이유를 찾고, 2파트에서 주문의 형식을 클래스로 정해요. 3파트에서는 그 형식을 Ollama에 넘기고, 뺐을 때와 비교해요. 4파트에서 받은 답을 검사하고, 5파트에서 실패한 답을 다시 물어요. 6파트에서는 검사를 통과했는데 내용이 틀린 주문을 보고, 7파트에서 합계 계산과 연락처 뽑기에 적용해요.")
