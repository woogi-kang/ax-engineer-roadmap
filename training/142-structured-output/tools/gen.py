"""Generates every slide of "구조화 출력" (LLM API와 프롬프팅 5강) and slides/deck.json.

Story: asked politely for JSON, the model wraps it in ```json and json.loads() stops at the first character. Part 1 sets
up that puzzle (and the keys the model named itself) and the big picture. Part 2 writes the shape as Pydantic classes
and shows what Literal and Field block. Part 3 turns the classes into a JSON schema and hands it over with format=.
Part 4 checks the answer with model_validate_json() and reads a real ValidationError. Part 5 asks again with the error
and hands over to a person. Part 6 compares with the text format of 4강 and falls into the trap (녹차 라떼 becomes 라떼).
Part 7 is two real jobs: the total from PRICES and pulling a contact out of a message.

Every terminal line is real: tools/gen_responses.py (README answers, 142-01..05) and tools/gen_slides_extra.py
(142-06..10) ran ollama (Python) 0.6.5 and pydantic 2.14.4 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M,
temperature 0, seed 7.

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
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "구조화 출력", subject="LLM API와 프롬프팅", n=5)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, FMT, ERR, SET, OBJ = OR, TEAL, PUR, RED, MAG, GR
RUNN = " 출력은 ollama 파이썬 패키지 0.6.5, pydantic 2.14.4와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요."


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
             f"font-family:{MONO};font-size:26px;line-height:1.5;color:#DCE6FF;white-space:pre", e('{"items": [{"menu": "라떼",\n            "qty": 2}]}'), rise(1)))
art.append(arrow(1420, 380, 1420, 460, "#C4B2FF", 2, 5, 18))
art.append(p(f"position:absolute;left:1440px;top:395px;font-family:{MONO};font-size:24px;font-weight:700;color:#C4B2FF;white-space:nowrap", "검사", fade(2)))
art.append(p(f"position:absolute;left:1120px;top:490px;padding:14px 24px;border-radius:14px;background:#252C3A;border:3px solid #7EE787;"
             f"font-family:{MONO};font-size:28px;font-weight:700;color:#7EE787;white-space:pre", e("order.items[0].qty  # 2"), rise(3)))
d.cover(["구조화", "출력"], ["답의 모양을 클래스로 정하고", "받은 글자를 검사해요"], art,
        "4강에서는 출력 형식 칸에 답의 모양을 글로 부탁했어요. 부탁이라서 모델이 가끔 어겼죠. 오늘은 답의 모양을 파이썬 클래스로 정해서 Ollama에 넘기고, 받은 글자가 그 모양인지 검사해요. 오른쪽 위가 모델이 쓴 JSON 글자, 아래가 검사를 통과해 파이썬 객체가 된 모습이에요. 객체가 되면 order.items[0].qty처럼 점으로 값을 꺼내 바로 계산에 써요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("plain", "1. 들어가기", "\"JSON으로\"라고만 부탁하면 json.loads()가 첫 글자에서 멈춰요")
TAILP = PLAIN[PLAIN.index("raw = response"):]
c = Code(96, 200, 1728, TAILP, title="plain.py · 뒷부분", fs=26, sid="plain", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find("json.loads"), "json.loads(raw)", ERR))
lines = O("142-01").split("\n")
sep = lines.index("---")
js = lines[:sep]
shown = js[:4] + [f"… (JSON {len(js) - 6}줄 줄였어요)"] + js[-2:] + ["---", "Traceback (most recent call last):"] + lines[sep + 2:sep + 4] + [f"… (json 모듈 안의 {len(lines) - sep - 5}줄 줄였어요)"] + lines[-1:]
rows = out_rows("\n".join(shown), "ai")
rows = [(("dim" if t_.startswith("… (") else k_), t_) for k_, t_ in rows]
t = Term(96, 200 + c.h + 24, 1728, rows, fs=fit_fs(rows, 1728, 20), title="터미널 · uv run plain.py", sid="plain", lh=1.4)
o.append(t.html())
bx, by, bw, bh = t.word(0, "```json")
o.append(box(2, bx - 6, by - 5, bw + 12, bh + 5, lt(ERR), 3, 8))  # the backticks sit at the top of the row: keep the line above them
o.append(t.box(3, len(t.rows) - 1, "Expecting value: line 1 column 1 (char 0)", ERR))
d.save("plain", o, "4강처럼 말로 JSON을 부탁했어요. plain.py는 라떼 두 잔이랑 레몬 에이드 하나 주문을 JSON으로 정리해 달라고 묻고, 받은 글자를 json.loads로 읽어요. 모델은 JSON을 잘 만들었는데 앞뒤에 백틱 세 개와 json이라는 표시를 붙였어요. 마크다운에서 코드 칸을 여는 표시예요. json.loads는 첫 글자부터 JSON이길 바라서 1번째 줄 1번째 칸에서 바로 멈춰요. JSON 가운데 줄과 json 모듈 안의 호출 경로는 줄였어요. JSON 전체는 다음 장에 있어요." + RUNN, part=("p1", "들어가기"))

o = d.page("keys", "1. 들어가기", "칸 이름도 모델이 마음대로 지어요")
mj = "\n".join(lines[1:sep - 1])
c1 = Code(96, 230, 820, mj, title="모델이 지은 모양", lang="json", fs=26, sid="keys")
WANT_ = '{\n  "items": [\n    {"menu": "라떼", "qty": 2, "option": ""},\n    {"menu": "레몬 에이드", "qty": 1, "option": ""}\n  ]\n}'
c2 = Code(1004, 230, 820, WANT_, title="우리 코드가 읽으려는 모양", lang="json", fs=26, sid="keys")
o += [c1.html(), f'<div{rise(1)}>' + c2.html() + '</div>']
for k, (a_, b_) in enumerate((('"order"', '"items"'), ('"item"', '"menu"'), ('"quantity"', '"qty"'))):
    o.append(c1.mark(2 + k, c1.find(a_), a_, ERR))
    o.append(c2.mark(2 + k, c2.find(b_), b_, OBJ))
o.append(caption(230 + max(c1.h, c2.h) + 50, "질문 글이 조금만 달라져도 menu, count가 올 수 있어요. 칸 이름이 바뀌면 order[\"items\"]에서 KeyError가 나요.", 5))
d.save("keys", o, "백틱을 떼어 내도 문제가 하나 더 있어요. 왼쪽은 모델이 지은 칸 이름이에요. 맨 바깥은 order, 메뉴는 item, 개수는 quantity예요. 오른쪽은 우리 계산 코드가 읽으려는 이름이에요. items, menu, qty예요. 말로 부탁하면 이름을 정해 줘도 모델이 다르게 쓸 수 있고, 질문 글이나 모델이 바뀌면 count처럼 또 다른 이름이 올 수 있어요. 그래서 모양을 글이 아니라 코드로 정해 Ollama에 넘겨요. 오른쪽은 오늘 만들 Order의 모양을 보여 주려고 적은 예예요." + RUNN)

o = d.page("big", "1. 들어가기", "모양을 정하고, 넘기고, 검사하고, 틀리면 다시 물어요")
NODES = [("모양 정하기", "class Order(BaseModel)", OBJ, 96), ("넘기기", "format=스키마", FMT, 536), ("검사하기", "model_validate_json()", OBJ, 976), ("쓰기", "order.items → 합계", OBJ, 1416)]
for k, (h_, s_, c_, x) in enumerate(NODES):
    o.append(nbox(x, 280, 408, 160, h_, c_, s_, order=1, fs=34, mono=False, attrs=DELAY(k * 150)))
    if k < 3:
        o.append(arrow(x + 412, 360, x + 436, 360, GRAY, 1, 4, 12))
o.append(arrow(1180, 448, 1180, 560, ERR, 2, 5, 16))
o.append(nbox(976, 570, 408, 140, "ValidationError", ERR, "오류를 붙여 한 번 더", order=2, fs=30))
o.append(arrow(976, 640, 760, 640, ERR, 3, 5, 16))
o.append(nbox(340, 570, 408, 140, "그래도 틀리면", GRAY, "None, 직원에게 넘겨요", order=3, fs=30, mono=False))
o.append(caption(800, "모델이 쓴 글자는 믿지 않고 검사해요. 검사를 통과한 뒤부터 파이썬 객체로 다뤄요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 먼저 Pydantic 클래스로 주문의 칸과 타입을 정해요. 그 클래스를 JSON 스키마로 바꿔 format에 넘기면 모델이 그 모양으로만 답해요. 받은 글자는 model_validate_json으로 검사해요. 통과하면 파이썬 객체가 돼서 합계를 계산해요. 검사에서 틀리면 오류 내용을 붙여 한 번 더 묻고, 그래도 틀리면 None을 돌려줘서 직원이 손님께 다시 여쭤요. 파트 순서도 이 화살표 순서예요.")

# =====================================================================================================================
# part 2: 모양 정하기
# =====================================================================================================================
CLS = cut(ORDER, "from typing", "\n\n\ndef read_order").replace('\nMODEL = "qwen3:4b-instruct-2507-q4_K_M"\nPRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}\n', "")
o = d.page("model_cls", "2. 모양 정하기", "BaseModel을 물려받아 칸 이름과 타입을 적어요")
c = Code(96, 200, 1728, CLS, title="order.py", fs=28, sid="model_cls", path="~/llm-cafe")
o.append(c.html())
o.append(c.under(1, c.find("class Item"), "BaseModel", OBJ))
o.append(c.mark(2, c.find("menu: Literal"), 'Literal["아메리카노", "라떼", "레몬 에이드"]', FMT))
o.append(c.tag(2, c.find("menu: Literal"), "이 셋 중 하나만", FMT))
o.append(c.mark(3, c.find("qty:"), "Field(ge=1, le=20)", FMT))
o.append(c.tag(3, c.find("qty:"), "1 이상 20 이하", FMT))
o.append(c.tag(4, c.find("option:"), "안 오면 빈 글자", GRAY))
o.append(c.tag(4, c.find("items:"), "Item의 리스트", OBJ))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 20}px;width:1728px;font-size:28px;color:{GRAY}", "전체 코드는 이 강의 폴더의 src/order.py예요. llm-cafe 폴더에 받아 두고, 화면에서는 볼 부분만 봐요."))
o.append(why("모양을 한곳에 적어 두면 Ollama에 넘길 때와 검사할 때 같은 틀을 써요", 5))
d.save("model_cls", o, "uv add pydantic으로 넣은 Pydantic의 BaseModel을 물려받아 클래스를 만들어요. 파이썬 프로그래밍 15강의 상속이에요. 칸마다 이름과 타입 힌트를 적어요. menu는 Literal로 아메리카노, 라떼, 레몬 에이드 셋 중 하나만 받아요. qty는 정수이고 Field로 1부터 20까지만 받아요. option은 기본값이 빈 글자라 안 와도 돼요. Order는 Item의 리스트 하나를 items라는 칸에 담아요. 이 클래스 두 개가 오늘 모든 일의 기준이에요.", part=("p2", "모양 정하기"))

o = d.page("verr_hand", "2. 모양 정하기", "막아 둔 값을 넣으면 어느 칸이 왜 틀렸는지 알려 줘요")
code = "Order.model_validate_json('{\"items\": [{\"menu\": \"녹차 라떼\", \"qty\": 0}]}')"
c = Code(96, 200, 1728, code, title="파이썬", fs=30, sid="verr_hand")
o.append(c.html())
o.append(c.mark(1, 0, "녹차 라떼", ERR))
o.append(c.mark(1, 0, '"qty": 0', ERR))
rows = out_rows(X8[0], "out", err_words=("validation error",)) + [("out", X8[1])]
t = Term(96, 200 + c.h + 30, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널", sid="verr_hand", lh=1.9)
o.append(t.html())
o.append(t.mark(2, t.find("items.0.menu"), "items.0.menu", ERR))
o.append(t.mark(3, t.find("items.0.qty"), "items.0.qty", ERR))
o.append(t.mark(4, len(t.rows) - 1, X8[1], SET))
d.save("verr_hand", o, "모델 없이 손으로 틀린 JSON을 넣어 봤어요. 메뉴는 녹차 라떼, 개수는 0이에요. 두 칸 다 막아 둔 값이라 ValidationError가 나요. 첫 줄의 2 validation errors는 틀린 곳이 두 군데라는 뜻이에요. items.0.menu는 items 리스트의 0번째 Item의 menu 칸이에요. 그 아래 줄에 고를 수 있는 세 값을 보여 줘요. items.0.qty는 1 이상이어야 한다고 해요. error_count로 틀린 곳의 수만 숫자로 받을 수도 있어요. 4파트에서 이 오류를 모델의 답에 써요." + RUNN.replace("ollama 파이썬 패키지 0.6.5, pydantic 2.14.4와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요.", "pydantic 2.14.4로 실제로 실행한 결과예요."))

# =====================================================================================================================
# part 3: Ollama에 넘기기
# =====================================================================================================================
sch = O("142-02").split("\n")
s0, s1 = sch.index('    "Item": {'), sch.index('    }')
o = d.page("schema", "3. Ollama에 넘기기", "model_json_schema()가 클래스를 JSON 스키마로 바꿔요")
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
o.append(c2.tag(4, c2.find('"required"'), "기본값이 없는 칸", FMT))
d.save("schema", o, "Order.model_json_schema()를 찍으면 이런 JSON이 나와요. JSON 스키마라는 정해진 형식으로 데이터의 모양을 적은 거예요. 화면에는 Item 부분만 두 칸으로 나눠 옮겼어요. 칠한 줄 옆의 글씨가 파이썬 쪽 원래 코드예요. Literal의 세 값은 enum이 되고, Field의 ge와 le는 minimum과 maximum이 돼요. 기본값이 없는 menu와 qty는 required, 반드시 있어야 하는 칸이 돼요. 우리가 파이썬으로 적은 규칙이 Ollama에 넘길 수 있는 글자로 바뀐 거예요." + RUNN.replace("ollama 파이썬 패키지 0.6.5, pydantic 2.14.4와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요.", "pydantic 2.14.4로 실제로 찍은 결과예요."), part=("p3", "Ollama에 넘기기"))

CALL = cut(ORDER, "        response = ollama.chat(", "        raw = response")
o = d.page("format", "3. Ollama에 넘기기", "format=에 스키마를 넘기면 모델이 그 모양으로만 써요")
c = Code(96, 200, 860, CALL, title="order.py · read_order() 안", fs=26, sid="format", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find("format="), "format=Order.model_json_schema()", FMT))
rows = [("you", "라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.")] + out_rows(X6[0], "ai")
t = Term(996, 200, 828, rows, fs=fit_fs(rows, 828, 27), title="손님 말과 모델이 쓴 글자 그대로", sid="format")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
for k_ in ('"items"', '"menu"', '"qty"'):
    o.append(t.mark(3, t.find(k_), k_, FMT))
o.append(caption(200 + c.h + 50, "백틱도 설명도 없이 JSON만 왔어요.<br>칸 이름도 우리가 정한 items, menu, qty예요.", 4, w=860))
o.append(caption(200 + c.h + 177, "모델이 스키마를 읽는 건 아니에요.<br>칸의 뜻과 규칙은 프롬프트에 적어요.", 5, color=FMT, w=860))
d.save("format", o, "read_order 안의 ollama.chat에 format이라는 칸이 하나 더 있어요. 여기에 앞 장의 스키마를 넘기면 Ollama는 모델이 다음 토큰을 고를 때 스키마에 맞는 토큰만 고르게 막아요. 1강의 확률표에서 맞지 않는 후보를 미리 지우는 셈이에요. 그래서 오른쪽처럼 백틱도 설명도 없이 JSON만 오고, 칸 이름도 items, menu, qty예요. 들어가기에서 모델이 마음대로 지은 이름과 비교해 보세요. 모델이 스키마를 읽고 따른 건 아니에요. 스키마는 Ollama가 후보를 지우는 데만 쓰고, 모델이 읽는 글에는 넣지 않아요. 그래서 클래스에 칸 설명을 적어 둬도 모델에게는 전해지지 않아요. 칸의 뜻과 규칙은 system 규칙처럼 프롬프트에 적어요. 오른쪽은 같은 설정으로 따로 받아 모델이 쓴 글자를 그대로 찍은 거예요." + RUNN)

o = d.page("format_mask", "3. Ollama에 넘기기", "스키마에 안 맞는 후보는 고르기 전에 지워요")
rows = [("you", "손님: 녹차 라떼 세 잔이요"), ("ai", '{"items": [{"menu": "')]
t = Term(96, 200, 1728, rows, fs=34, lh=1.7, title="손님 말과 모델이 지금까지 쓴 글자", sid="format_mask")
o.append(t.html())
cy = 200 + t.h + 34
o.append(p(f"position:absolute;left:96px;top:{cy}px;font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", "바로 뒤에 올 글자 조각 후보"))
CAND = [("녹", "녹차…", ERR), ("라", "라떼", OBJ), ("아", "아메리카노", OBJ), ("레", "레몬 에이드", OBJ)]
by = cy + 50
for k, (c_, w_, col) in enumerate(CAND):
    o.append(nbox(96 + k * 440, by, 408, 150, c_, GRAY, w_, fs=44, mono=False))
o.append(p(f"position:absolute;left:96px;top:{by}px;width:408px;height:150px;box-sizing:border-box;border-radius:16px;border:5px solid {ERR};background:rgba(246,245,241,0.72)", "", fade(1)))
o.append(p(f"position:absolute;left:130px;top:{by + 72}px;width:340px;height:6px;background:{ERR}", "", fade(1)))
o.append(p(f"position:absolute;left:96px;top:{by + 166}px;width:408px;font-size:28px;line-height:1.4;font-weight:700;color:{ERR};text-align:center;word-break:keep-all", "세 메뉴에 없어서 지워요", fade(1)))
o.append(p(f"position:absolute;left:536px;top:{by + 166}px;width:1288px;font-size:28px;line-height:1.4;font-weight:700;color:{OBJ};text-align:center;word-break:keep-all", "세 메뉴로 이어지니 남겨요", fade(2)))
o.append(p(f"position:absolute;left:536px;top:{by}px;width:408px;height:150px;box-sizing:border-box;border-radius:16px;border:6px solid {OBJ}", "", fade(3)))
o.append(caption(by + 240, "모델은 남은 후보에서 골라요. 녹차를 쓸 수 없으니 라떼가 가장 가까워요.", 3))
o.append(caption(by + 310, "후보는 흐름을 보여 주려고 지은 예시예요. 실제 후보와 확률을 보는 법은 1강 실습 3에 있어요.", color=GRAY, size=26))
d.save("format_mask", o, "앞 장에서 Ollama가 후보를 지운다고 했어요. 한 자리만 들여다볼게요. 손님이 녹차 라떼 세 잔을 주문했고, 모델은 menu 칸의 여는 따옴표까지 썼어요. 손님 말만 보면 다음 조각으로 녹이 와야 자연스러워요. 그런데 스키마의 enum에는 아메리카노, 라떼, 레몬 에이드뿐이에요. 녹으로 시작하는 메뉴가 없으니 Ollama가 이 후보를 지워요. 라, 아, 레는 세 메뉴로 이어지니 남아요. 모델은 남은 후보 가운데서 골라요. 토큰을 하나 쓸 때마다 이 일을 되풀이해요. 모양은 이렇게 지켜지지만, 녹차 라떼라는 뜻은 이 자리에서 사라져요. 6파트에서 그 결과를 봐요. 화면의 후보는 흐름을 보여 주려고 지은 예시라 확률을 적지 않았어요.")

o = d.page("format_off", "3. Ollama에 넘기기", "format을 빼면 같은 질문에도 모양이 달라져요")
r7 = X7[0].split("\n")
rows = [("you", "손님: 라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.")] + [("ai", l) for l in r7]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 36), lh=1.7, title="손님 말과 format 없이 모델이 쓴 글자", sid="format_off", max_h=760)
o.append(t.html())
o.append(t.rows_band(1, 1, len(t.rows) - 1, ERR, 0.16))
o.append(caption(200 + t.h + 40, "system 규칙과 손님 말은 같고 format 한 칸만 뺐어요. 다음 파트에서 이 글자를 검사해요.", 2))
d.save("format_off", o, "같은 system 규칙과 같은 손님 말에 format 칸만 빼고 보냈어요. 스키마가 없으니 모델은 주문을 사람이 읽기 좋은 글로 정리해요. 사람에게는 친절한 답이지만 프로그램은 이 글자에서 메뉴와 개수를 꺼낼 수 없어요. format 하나로 답의 모양이 이렇게 달라져요. 이 답을 그대로 검사에 넣으면 어떻게 되는지 4파트에서 봐요." + RUNN)

# =====================================================================================================================
# part 4: 검사하기
# =====================================================================================================================
o = d.page("validate", "4. 검사하기", "model_validate_json()을 통과하면 점으로 값을 꺼내요")
VC = 'raw = response.message.content\norder = Order.model_validate_json(raw)\nprint(repr(order))\nprint(order.items[0].menu, order.items[0].qty)'
c = Code(96, 200, 1728, VC, title="검사하고 꺼내기", fs=32, sid="validate")
o.append(c.html())
o.append(c.mark(1, 1, "Order.model_validate_json(raw)", OBJ))
o.append(c.under(3, 3, "order.items[0].menu", OBJ))
ty = 200 + c.h + 30
rows = [("ok", X6[1]), ("out", X6[2])]
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널", sid="validate", lh=1.8)
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(2, 0, "Item(menu='라떼', qty=2, option='얼음 적게')" if "Item(menu='라떼', qty=2, option='얼음 적게')" in X6[1] else X6[1][:20], OBJ, alpha=0.3))
o.append(t.mark(3, 1, X6[2], OBJ))
o.append(caption(ty + t.h + 40, "글자였던 답이 Order 객체가 됐어요. 여기부터는 파이썬 값이라 계산에 바로 써요.", 4))
d.save("validate", o, "앞 장에서 모델이 쓴 JSON 글자를 Order.model_validate_json에 넣었어요. 이 함수는 글자를 JSON으로 읽고, 칸과 타입과 범위를 클래스와 하나하나 맞춰 본 뒤 Order 객체를 돌려줘요. 찍어 보면 Order 안에 Item 두 개가 들어 있어요. 이제 order.items[0].menu처럼 점으로 값을 꺼내요. qty는 글자가 아니라 정수 2라서 가격과 바로 곱할 수 있어요. 검사를 통과하기 전의 글자는 믿지 않고, 통과한 뒤의 객체만 써요." + RUNN, part=("p4", "검사하기"))

err7 = X7[1].split("\n")
o = d.page("verr_model", "4. 검사하기", "format 없이 받은 답도, 중간에 잘린 답도 검사에서 막혀요")
rows = [("py", "Order.model_validate_json(raw)   # 앞 파트에서 format 없이 받은 글자")] + out_rows(X7[1], "out", err_words=("validation error",)) + [("out", X7[2])]
t = Term(96, 200, 1728, rows, fs=26, lh=1.7, title="파이썬 · format 없이 받은 답", sid="verr_model")
o.append(t.html())
o.append(t.mark(1, t.find("Invalid JSON"), "Invalid JSON: expected value at line 1 column 1", ERR))
o.append(t.mark(2, len(t.rows) - 1, X7[2], SET))
X12 = O("142-12").split("\n---\n")
ty = 200 + t.h + 24
rows = [("py", f"raw = '{X12[0]}'"), ("py", "Order.model_validate_json(raw)")] + out_rows("\n".join(X12[1].split("\n")[:2]), "out", err_words=("validation error",))
t2 = Term(96, ty, 1728, rows, fs=26, lh=1.7, title="파이썬 · 손으로 자른 JSON", sid="verr_model")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, t2.find("Invalid JSON"), "Invalid JSON: EOF while parsing a string", ERR))
o.append(caption(ty + t2.h + 34, "format=을 써도 답이 길이 제한에서 잘리면 JSON이 닫히지 않아요. 그래서 검사는 늘 해요.", 4))
d.save("verr_model", o, "3파트에서 format 없이 받은 글을 그대로 검사에 넣었어요. JSON이 아니라서 ValidationError가 나요. 2파트에서 손으로 넣은 오류와 같은 모양이에요. 첫 줄이 몇 군데 틀렸는지, 그 아래가 어디가 왜 틀렸는지예요. error_count는 틀린 곳의 수예요. except ValidationError로 잡으면 프로그램이 멈추지 않고, 다음 파트처럼 오류 문장을 모델에게 돌려줄 수 있어요. 아래는 멀쩡한 JSON을 중간에서 잘라 넣어 본 거예요. EOF는 글자가 끝났다는 뜻이에요. 읽던 중에 글자가 끝나 버렸다고 해요. 2강에서 num_predict에 걸리면 답이 중간에 끊긴다는 걸 봤어요. format을 써도 그렇게 끊기면 JSON이 닫히지 않은 채 와요. format은 다음 토큰을 거를 뿐, 답을 끝까지 쓰게 해 주지는 않아요." + RUNN)

# =====================================================================================================================
# part 5: 다시 묻기
# =====================================================================================================================
RO = cut(ORDER, "def read_order", "\n\n\nif __name__")
o = d.page("retry_code", "5. 다시 묻기", "검사에 실패하면 오류를 붙여 한 번 더 묻고, 그래도 안 되면 None이에요")
c = Code(96, 196, 1728, RO, title="order.py", fs=19, sid="retry_code", path="~/llm-cafe")
o.append(c.html())
o.append(c.lsp(1, c.find("for attempt"), 1))
o.append(c.lsp(2, c.find("try:"), 2))
o.append(c.lsp(3, c.find("except ValidationError"), 4))
o.append(c.lsp(4, c.find("return None"), 1))
o.append(lspot_off(5))
o.append(c.tag(5, c.find('messages.append({"role": "user"'), "오류 문장을 붙여 다시", ERR))
o.append(c.tag(5, c.find("return None"), "직원에게 넘겨요", GRAY))
o.append(why("검사에 실패해도 프로그램이 멈추지 않고, 고칠 기회를 한 번 더 줘요", 5))
d.save("retry_code", o, "read_order를 한 줄씩 볼게요. tries는 몇 번까지 물을지예요. 기본 2번이에요. 반복마다 format을 붙여 묻고, 받은 글자를 검사해요. 통과하면 바로 Order를 돌려줘요. 실패하면 몇 곳이 틀렸는지 찍고, 모델이 쓴 글자를 assistant로, 오류 문장을 user로 3강처럼 messages에 쌓아요. 그러면 다음 요청에서 모델은 자기가 틀린 답과 그 까닭을 같이 읽어요. 두 번 다 실패하면 None을 돌려줘요. 부르는 쪽은 None이면 직원이 손님께 다시 여쭤요.", part=("p5", "다시 묻기"))

SHAPE = ('EXAMPLE = \'{"items": [{"menu": "메뉴 이름", "qty": 1, "option": ""}]}\'\n'
         'messages.append({"role": "user", "content": f"형식이 틀렸어요: {error}\\n이 모양의 JSON만 써 주세요: {EXAMPLE}"})')
o = d.page("retry_run", "5. 다시 묻기", "format 없이 돌리면 두 번 다 틀려서 직원에게 넘겨요")
r4 = O("142-04").split("\n\n")[0].split("\n")
rows = [("cmd", "uv run order.py")] + [("you", r4[0])] + [("err", l) for l in r4[1:3]] + [("ai", r4[3])]
t = Term(96, 200, 1728, rows, fs=36, lh=1.6, title="터미널 · format= 줄을 지우고 돌린 첫 손님", sid="retry_run")
o.append(t.html())
o.append(t.mark(1, 2, "1곳", ERR))
o.append(t.mark(2, 3, "1곳", ERR))
o.append(t.box(3, 4, r4[3], GRAY))
cy = 200 + t.h + 36
o.append(caption(cy, "세 손님 모두 같아요. 바라는 모양을 알려 주지 않고 틀렸다고만 했으니 맞히기 어려워요.", 4))
c = Code(96, cy + 76, 1728, SHAPE, title="다시 묻는 말에 바라는 모양을 함께 적어요", fs=24, sid="retry_run", path="order.py")
o.append(f'<div{rise(5)}>' + c.html() + '</div>')
o.append(c.mark(6, c.find("EXAMPLE ="), '{"items": [{"menu": "메뉴 이름", "qty": 1, "option": ""}]}', OBJ))
o.append(c.mark(6, c.find("messages.append"), "{EXAMPLE}", OBJ))
o.append(caption(cy + 76 + c.h + 34, "모양은 format=으로 먼저 막고, 다시 묻기는 안전장치로 둬요.", 7))
d.save("retry_run", o, "다시 묻기가 일하는 모습을 보려고 order.py에서 format 줄을 지우고 돌렸어요. 첫 답은 검사에서 1곳이 틀렸어요. 오류를 붙여 한 번 더 물었지만 두 번째도 1곳이 틀렸어요. 그래서 None이 돌아오고 직원이 다시 여쭙는다는 안내가 찍혀요. 나머지 두 손님도 똑같았어요. 두 번째도 틀린 까닭은 모델이 읽은 글에 있어요. system 규칙에는 JSON으로 쓰라는 말도, items, menu, qty라는 칸 이름도 없어요. 돌려준 오류 문장도 JSON이 아니라고만 해요. 바라는 모양을 알려 주지 않고 틀렸다고만 하면 맞히기 어려워요. format 없이 다시 물어야 한다면 아래 코드처럼 바라는 JSON 모양을 한 줄 예로 적어요. 메뉴 자리에는 진짜 메뉴 대신 메뉴 이름이라고 적었어요. 4강에서 본 것처럼 모델이 예시의 값을 베낄 수 있어서예요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 세 손님 모두 두 번째 답이 통과했어요. 실습 4에서 직접 돌려 봐요. 그래도 모양은 처음부터 format으로 막고, 검사와 다시 묻기는 그래도 틀렸을 때를 위한 장치로 둬요. 마지막에는 꼭 사람에게 넘기는 길을 남겨요." + RUNN)

# =====================================================================================================================
# part 6: 비교와 함정
# =====================================================================================================================
o = d.page("vs141", "6. 비교와 함정", "4강의 출력 형식 칸은 부탁이고, format=은 막는 장치예요")
rows_ = [["모양을 정하는 곳", "프롬프트의 [출력 형식] 칸", "Pydantic 클래스"], ["넘기는 것", "글로 쓴 부탁. 모델이 읽어요", "JSON 스키마. Ollama가 토큰을 거르는 데 써요"], ["어기면", "무난 중립처럼 모양이 흔들려요", "모양은 벗어나지 못해요. 답이 중간에 잘리면 검사에서 걸려요"],
         ["받은 뒤", "분류: 줄을 글자로 찾아요", "model_validate_json()으로 검사, 객체로"], ["내용이 맞는지", "보장 못 해요", "보장 못 해요"]]
o.append(table(96, 210, 1728, [("", 360), ("4강 글자 형식", 640), ("5강 구조화 출력", 728)], rows_, fs=28, rowh=110, colors={(2, 2): OBJ, (3, 2): OBJ, (4, 1): ERR, (4, 2): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "마지막 줄이 이 파트의 함정이에요. 모양이 맞아도 내용은 틀릴 수 있어요.", 2))
d.save("vs141", o, "4강의 출력 형식 칸과 오늘 방법을 비교해요. 4강에서는 프롬프트에 분류:와 까닭: 두 줄로 써 달라고 글로 부탁했어요. 그래서 무난 중립처럼 모양이 가끔 흔들렸어요. 오늘은 클래스로 모양을 정해 스키마로 넘기니, 모델이 그 모양을 벗어나는 토큰을 아예 고를 수 없어요. 다만 답이 길이 제한에서 잘리면 JSON이 닫히지 않아 검사에서 걸려요. 모델이 스키마를 읽고 따르는 게 아니라 Ollama가 스키마로 토큰을 걸러요. 받은 뒤에도 글자를 찾는 대신 검사해서 객체로 바꿔요. 그런데 마지막 줄을 보세요. 둘 다 내용이 맞는지는 보장하지 못해요. 다음 장이 그 장면이에요.", part=("p6", "비교와 함정"))

r3 = O("142-03").split("\n\n")
g = r3[2].split("\n")
o = d.page("trap", "6. 비교와 함정", "녹차 라떼 세 잔이 라떼 세 잔으로 바뀌었어요")
rows = [("cmd", "uv run order.py")] + [("you", g[0])] + [("ai", l) for l in g[1:]]
t = Term(96, 200, 1728, rows, fs=40, lh=1.9, title="터미널 · 세 번째 손님", sid="trap")
o.append(t.html())
o.append(t.ring(1, 1, "녹차 라떼", Q))
o.append(t.box(2, 2, "라떼 3잔", ERR))
o.append(t.mark(3, 3, "13,500원", ERR))
gy = 200 + t.h + 60
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{gy}px;width:1728px;box-sizing:border-box;padding:24px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {FMT}">'
         + p(f"font-size:30px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
             f'menu는 <span style="font-family:{MONO};color:{FMT}">Literal["아메리카노", "라떼", "레몬 에이드"]</span>예요. 셋 중 하나는 꼭 골라야 하니 제일 가까운 라떼를 골랐어요.') + '</div>')
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:{gy + 124}px;width:1728px;box-sizing:border-box;padding:24px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {FMT}">'
         + p(f"font-size:30px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
             f'개수도 같아요. <span style="font-family:{MONO};color:{FMT}">Field(ge=1, le=20)</span>이라 30을 쓸 수 없어서, "라떼 서른 잔"이 다른 수로 올 수 있어요.') + '</div>')
d.save("trap", o, "세 번째 손님은 메뉴에 없는 녹차 라떼 세 잔을 주문했어요. 결과는 라떼 3잔, 13,500원이에요. 검사는 통과했어요. menu가 세 값 중 하나이고 qty가 1부터 20 사이니까요. 그런데 손님이 원한 주문이 아니에요. format으로 모양을 막으면 모델은 셋 중 하나를 꼭 골라야 해서, 녹차 라떼와 가장 비슷한 라떼를 억지로 골랐어요. 검사기는 모양만 보고 뜻은 몰라요. 이대로 결제까지 가면 손님은 원하지 않은 라떼 세 잔을 받아요. 개수에도 같은 함정이 있어요. ge와 le도 스키마의 minimum과 maximum으로 넘어가서 모델은 1부터 20 사이의 수만 쓸 수 있어요. 손님이 라떼 서른 잔을 주문하면 오류가 나는 대신 다른 수가 적힐 수 있어요. 몇으로 바뀌는지는 여기에서 받아 보지 않았으니, 손님 말을 바꿔 직접 돌려 봐요." + RUNN)

o = d.page("trap_fix", "6. 비교와 함정", "\"없음\" 자리만 더하면 모델은 그래도 라떼를 골라요")
FIX = 'menu: Literal["아메리카노", "라떼", "레몬 에이드", "없음"]'
c = Code(96, 200, 1728, FIX, title="order.py · Item의 menu 칸만 바꿈", fs=36, sid="trap_fix")
o.append(c.html())
o.append(c.mark(1, 0, '"없음"', OBJ))
ty = 200 + c.h + 30
rows = [("you", "손님: 녹차 라떼 세 잔이요"), ("ai", X9[0]), ("ok", X9[1])]
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 40), lh=1.7, title="손님 말, 모델이 쓴 글자, 검사한 객체", sid="trap_fix")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 1, '"menu": "라떼"', ERR))
o.append(caption(ty + t.h + 50, "고를 자리는 생겼지만, 모델은 스키마를 읽지 않아서 그 자리가 생긴 줄도 몰라요.", 4))
d.save("trap_fix", o, "메뉴에 없다는 뜻의 값 없음을 Literal에 하나 더 두고 같은 손님 말을 보냈어요. 이제 녹차 라떼를 담을 자리가 생겼는데도 모델은 또 라떼 세 잔을 골랐어요. 없음은 스키마의 enum에만 있어요. 모델은 스키마를 읽지 않으니 없음이라는 값이 생긴 것도, 언제 골라야 하는지도 몰라요. 4강에서 배운 것처럼 모델은 프롬프트에 적힌 것만 알아요. 다음 장에서 그 한 줄을 system 규칙에 더해 봐요." + RUNN)

X11 = O("142-11").split("\n---\n")
TRAP_CAP = "규칙까지 적어도 이 모델은 라떼를 골랐어요. 이런 실수는 손님에게 주문을 다시 보여 주고 확인받아요."
TRAP_NOTE = ("이번에는 스키마의 없음에 더해 system 규칙 끝에 메뉴에 없는 것을 주문하면 menu를 없음으로 적으라고 한 줄 적었어요. 이제 없음이라는 말이 모델이 읽는 글에도 들어가요. 그래도 결과는 라떼 세 잔이에요. "
             "녹차 라떼라는 말에 라떼가 들어 있어서, 작은 모델에게는 라떼를 고르는 쪽이 훨씬 그럴듯한 다음 토큰이었던 거예요. 모양을 막는 장치도, 규칙 한 줄도 뜻까지 맞게 해 주지는 못해요. "
             "그래서 돈이 오가는 주문은 마지막에 사람이 확인해요. 키오스크가 라떼 3잔, 13,500원 맞으세요?라고 다시 보여 주는 것처럼요. 6강에서는 이런 실수가 몇 번 나는지 숫자로 재요.")
o = d.page("trap_rule", "6. 비교와 함정", "규칙에 \"없음\"을 고를 때를 적어도 라떼를 골랐어요")
c = Code(96, 200, 1728, 'SYSTEM = "' + X11[0] + '"', title="read_order()의 system 규칙", fs=fit_fs([("out", 'SYSTEM = "' + X11[0] + '"')], 1728, 24), sid="trap_rule")
o.append(c.html())
o.append(c.mark(1, 0, "메뉴에 없는 것을 주문하면 menu를 없음으로 적어요.", OBJ))
ty = 200 + c.h + 30
rows = [("you", "손님: 녹차 라떼 세 잔이요"), ("ai", X11[1]), ("ok", X11[2])]
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 40), lh=1.7, title="손님 말, 모델이 쓴 글자, 검사한 객체", sid="trap_rule")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 1, '"menu": "라떼"', ERR))
o.append(caption(ty + t.h + 50, TRAP_CAP, 4))
d.save("trap_rule", o, TRAP_NOTE + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
MAINB = cut(ORDER, '        order = read_order(text)')
o = d.page("x_total", "7. 실제 상황", "합계는 모델이 아니라 PRICES 딕셔너리로 계산해요")
c = Code(96, 200, 1728, 'PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}\n\n' + "\n".join(l[4:] for l in MAINB.split("\n")), title="order.py", fs=22, sid="x_total", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find("total += PRICES"), "PRICES[item.menu] * item.qty", OBJ))
o.append(c.mark(2, c.find("if order is None"), "if order is None:", GRAY))
ty = 200 + c.h + 24
f1 = r3[0].split("\n")
t = Term(96, ty, 1728, [("you", f1[0])] + [("ai", l.rstrip()) for l in f1[1:]], fs=24, title="터미널 · 첫 손님", sid="x_total")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(3, len(t.rows) - 1, "14,000원", OBJ))
d.save("x_total", o, "검사를 통과한 주문으로 합계를 계산해요. 2강과 3강에서 본 것처럼 모델은 셈을 자주 틀려요. 그래서 모델에게는 메뉴와 개수만 뽑게 하고, 돈은 코드가 PRICES 딕셔너리로 계산해요. item.qty가 정수라서 가격과 바로 곱해요. 첫 손님은 라떼 두 잔 9,000원과 레몬 에이드 5,000원으로 14,000원이에요. read_order가 None을 돌려주면 계산하지 않고 직원에게 넘겨요. 모델은 글에서 값을 뽑는 일, 코드는 계산하는 일로 나눠 맡겨요." + RUNN, part=("p7", "실제 상황"))

o = d.page("x_contact", "7. 실제 상황", "손님 메시지에서 이름, 번호, 찾으러 오는 때를 뽑아요")
CT = cut(src("contact.py"), "class Contact").replace("\n\n\ntext", "\n\ntext")
c = Code(96, 200, 1080, CT, title="contact.py", fs=20, sid="x_contact", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(2, c.find("format="), "format=Contact.model_json_schema()", FMT))
o.append(c.mark(3, c.find("contact ="), "Contact.model_validate_json(response.message.content)", OBJ))
o.append(c.mark(4, c.find("if contact.phone"), "contact.phone and contact.phone in text", OBJ))
o.append(p(f"position:absolute;left:1216px;top:210px;width:608px;font-size:22px;font-weight:700;color:{GRAY}", "손님 메시지", fade(1)))
o.append(p(f"position:absolute;left:1216px;top:250px;width:608px;font-size:32px;line-height:1.5;color:{Q};word-break:keep-all", e(X10[0]), fade(1)))
t = Term(1216, 400, 608, [("ok", X10[1]), ("out", "번호가 원문에 있어요")], fs=24, lh=1.7, title="터미널 · uv run contact.py", sid="x_contact")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(4, t.find("번호가 원문에"), "번호가 원문에 있어요", OBJ))
o.append(caption(200 + c.h + 40, "주문서, 예약, 문의처럼 글에서 값을 뽑아 저장하는 일은 모두 같은 틀로 해요.", 5))
o.append(p(f"position:absolute;left:96px;top:{200 + c.h + 100}px;width:1728px;font-size:28px;color:{GRAY}", "전체 코드는 이 강의 폴더의 src/contact.py예요. 화면은 볼 부분만 옮겼어요."))
d.save("x_contact", o, "구조화 출력은 주문 말고도 많이 써요. 케이크를 찾으러 온다는 손님 메시지에서 이름, 전화번호, 찾으러 오는 때를 뽑아 Contact 클래스로 받았어요. 순서는 order.py와 같아요. 클래스로 모양을 정하고, format으로 넘기고, 검사해요. 이렇게 뽑은 값은 객체라서 바로 데이터베이스에 저장하거나 예약표에 넣을 수 있어요. 다만 전화번호처럼 틀리면 곤란한 값은 원문과 한 번 더 맞춰 봐요. contact.phone이 손님 글에 그대로 들어 있는지 in으로 보면 모델이 숫자를 바꿔 쓴 경우를 잡아요. 하이픈을 빼고 적어도 다르다고 나와요. 앞에 contact.phone을 한 번 더 둔 건 빈 글자 때문이에요. 빈 글자는 어떤 글에도 들어 있다고 나와서, 번호가 비었을 때도 걸러야 해요. 다르다고 나오면 저장하지 않고 손님에게 다시 여쭤요. 2강의 클라우드 API 비교에서 본 것처럼 손님 개인정보를 밖의 서버로 보낼 때는 더 조심해요." + RUNN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)", "답 앞뒤에 ```json 표시나 설명이 붙었어요", "format=으로 스키마를 넘겨요"],
           ["ValidationError … Input should be '아메리카노', '라떼' or '레몬 에이드'", "메뉴에 없는 값이 왔어요", "손님에게 주문을 다시 보여 주고 확인받아요"],
           ["ValidationError … Input should be greater than or equal to 1", "개수가 0이나 음수예요. format=을 쓰면 오류 없이 1~20 안의 다른 수로 와요", "손님께 개수를 다시 여쭤요"],
           ["ValidationError … Invalid JSON: EOF while parsing …", "답이 길이 제한에서 잘렸어요", "num_predict를 늘리고 다시 물어요"],
           ["ModuleNotFoundError: No module named 'pydantic'", "패키지를 안 넣었어요", "uv add pydantic"],
           ["검사는 통과했는데 주문이 달라요", "모양만 막고 뜻은 확인하지 않았어요", "\"없음\"을 더해도 안 고쳐졌어요. 손님에게 확인받아요"]],
          "오늘 만난 오류를 모았어요. 위 다섯 줄은 실제 메시지라 터미널의 마지막 줄로 찾아요. 마지막 줄은 오류가 나지 않는 함정이라 더 조심해요. 검사를 통과했다는 건 모양이 맞다는 뜻일 뿐이에요. Literal에 없음을 더하는 것은 고를 자리를 만들 뿐이라, 6파트에서 본 것처럼 그것만으로는 막지 못했어요.",
          cols=(("메시지·증상", 780), ("원인", 470), ("해결", 478)), fs=24, rowh=108)
d.recap([("답의 모양을 정해요", "BaseModel", "class Order(BaseModel): items: list[Item]", OBJ),
         ("고를 값과 범위를 막아요", "Literal, Field", 'Literal["라떼", ...], Field(ge=1, le=20)', FMT),
         ("Ollama에 모양을 넘겨요", "format=", "format=Order.model_json_schema()", FMT),
         ("받은 글자를 검사해요", "model_validate_json", "Order.model_validate_json(raw)", OBJ),
         ("틀리면 다시, 안 되면 사람", "ValidationError", "except ValidationError as error:", ERR)],
        "다음 강의에서는 정답을 붙인 리뷰 20개로 프롬프트를 채점하고, 리뷰 안에 숨은 지시를 막아요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 답의 모양은 BaseModel 클래스로 정하고, 고를 값과 범위는 Literal과 Field로 막아요. 그 클래스를 model_json_schema로 바꿔 format에 넘기면 모델이 그 모양으로만 써요. 받은 글자는 model_validate_json으로 검사하고, 틀리면 ValidationError를 잡아 한 번 더 묻거나 사람에게 넘겨요. 그리고 모양이 맞아도 뜻은 틀릴 수 있으니, 돈이 오가는 값은 마지막에 사람이 확인해요. 다음 강의에서 프롬프트를 숫자로 채점해요.")
d.cheatsheet("구조화 출력 코드",
             ("모양 정하기", OBJ, [("class X(BaseModel)", "칸 이름과 타입"), ("Literal[...]", "이 값들 중 하나만"), ("Field(ge=, le=)", "숫자 범위"),
                                ('= ""', "기본값, 안 와도 돼요"), ("list[Item]", "Item 여러 개"), ("주문 확인", "뜻은 검사가 못 잡아요")]),
             ("넘기고 검사하기", FMT, [("model_json_schema()", "클래스를 JSON 스키마로"), ("format=스키마", "그 모양으로만 답하게"), ("model_validate_json()", "검사하고 객체로"),
                                    ("ValidationError", "어디가 왜 틀렸는지"), ("error_count()", "틀린 곳의 수"), ("None을 돌려주기", "직원에게 넘겨요")]),
             "왼쪽은 클래스로 모양을 정하는 문법, 오른쪽은 Ollama에 넘기고 검사하는 함수예요. 다음 강의의 평가 코드도 이 Verdict 같은 클래스로 답을 받아요.", kw=(330, 360))

PARTS = [("Lightbulb", Q, "들어가기", "plain", "big"), ("Code", OBJ, "모양 정하기", "model_cls", "verr_hand"), ("Link", FMT, "Ollama에 넘기기", "schema", "format_off"),
         ("Search", OBJ, "검사하기", "validate", "verr_model"), ("Activity", ERR, "다시 묻기", "retry_code", "retry_run"), ("Warning", ERR, "비교와 함정", "vs141", "trap_rule"),
         ("Star", A, "실제 상황", "x_total", "x_contact")]
WANT = ["cover", "toc", "plain", "keys", "big", "model_cls", "verr_hand", "schema", "format", "format_mask", "format_off", "validate", "verr_model", "retry_code", "retry_run",
        "vs141", "trap", "trap_fix", "trap_rule", "x_total", "x_contact", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 json.loads가 멈추는 장면과 모델이 지은 칸 이름, 큰 그림이에요. 2파트는 Pydantic 클래스로 모양을 정하고 막아 둔 값을 넣어 봐요. 3파트는 스키마를 format으로 넘기고, 후보가 지워지는 자리를 들여다보고, 뺐을 때와 비교해요. 4파트는 검사해서 객체로 바꾸고, 잘린 답의 오류까지 읽어요. 5파트는 다시 묻고 사람에게 넘기는 코드예요. 6파트는 4강과 비교하고 녹차 라떼 함정을 봐요. 7파트는 합계 계산과 연락처 뽑기예요.")
