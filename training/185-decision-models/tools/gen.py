"""Generates every slide of "고르기만 하는 decision 모델" (로컬 모델 골라 쓰기 2강) and slides/deck.json.

Story: format= gives one label, and a shaky answer looks exactly like a sure one. A decision model returns a probability
for every choice. Part 1 sets that up. Part 2 asks on the terminal (--ask, --choice, --level). Part 3 does it in Python
with ollama.systemone. Part 4 turns the probability into a rule: sure ones go through, the rest go to a person. Part 5
asks about photos. Part 6 compares with the generating model (a tie, 33/40) and shows answers that are wrong with a high
probability.

Every terminal line is real: tools/gen_responses.py ran d3:2b on Ollama 0.40.25 with ollama (Python) 0.6.5, on an M1 Max
on 2026-12-23. Only 185-08 (photos) was taken again on a 4-CPU Linux server on 2027-01-02, with the new receipt drawing.
src/answers.json is the record of the 40-question trial in scope/180-187-local-llm-trial (result-d3-ko.json).

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide, words sit on the object, one caption
line. One color a role: the customer's words orange, a sure answer green, a shaky one magenta, wrong red, choices purple,
the decision model teal. Highlights come from tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "고르기만 하는 decision 모델", subject="로컬 모델 골라 쓰기", n=2, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
MOD, YES, LOW, ERR, OPT, Q = TEAL, GR, MAG, RED, PUR, OR
RUNN = " 오늘 화면의 d3 출력은 Mac의 Ollama 0.40.25에서 실제로 받은 결과예요. 사진을 읽는 장면만 리눅스 서버에서 받았어요."
TRIAL = " 문의 40개와 정답은 한 사람이 만든 작은 평가셋이에요."


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def cut(code, start, end=None):
    s = code.index(start)
    return code[s:code.index(end, s) if end else len(code)].rstrip("\n")


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.6, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def img(name, x, y, w, order=None, color=LINE):
    with open(os.path.join(SRC, "img", name), "rb") as f:
        b = base64.b64encode(f.read()).decode()
    return f'<img{rise(order)} src="data:image/png;base64,{b}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;border:4px solid {color};border-radius:14px">'


def pbars(x, y, w, probs, order, best, color, fs=30, rowh=62):
    """Four probability bars, label on the left, number at the end."""
    out = []
    for k, (n, v) in enumerate(probs):
        out.append(bar(x + 100, y + k * rowh, max(v * (w - 260), 4), rowh - 22, color if n == best else "#8A92A3", order, None, n, f"{v:.3f}", fs))
    return out


CLS = src("classify.py")
answers = json.loads(src("answers.json"))
L5 = O("185-05").split("\n")
probs = []
for k in range(0, 8, 2):
    w = L5[k + 1].split()
    probs.append((L5[k], w[0], float(w[1]), [(w[i], float(w[i + 1])) for i in range(2, 10, 2)]))

# ===== cover
art = []
for k, (n, v, c) in enumerate((("결제", 0.995, "#7EE787"), ("기타", 0.005, "#8B93A5"), ("교환", 0.0, "#8B93A5"), ("배송", 0.0, "#8B93A5"))):
    y = 330 + k * 92
    art.append(p(f"position:absolute;left:1090px;top:{y}px;font-size:34px;font-weight:700;color:#DCE6FF;white-space:nowrap", n, rise(2)))
    art.append(f'<div{WIPE(2)} style="position:absolute;left:1190px;top:{y + 4}px;width:{max(6, int(v * 440))}px;height:44px;border-radius:8px;background:{c}"></div>')
    art.append(p(f"position:absolute;left:{1190 + max(6, int(v * 440)) + 18}px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{c};white-space:nowrap", f"{v:.3f}", fade(2)))
art.append(p("position:absolute;left:1090px;top:230px;font-size:30px;font-weight:700;color:#F2B66D;white-space:nowrap", "“카드가 두 번 결제됐어요”", rise(1)))
d.cover(["고르기만 하는", "decision 모델"], ["선택지마다 확률을 받아서", "애매한 문의는 직원에게 넘겨요"], art,
        "지금까지 쓴 모델은 질문을 받으면 글을 만들었어요. 오늘 쓰는 decision 모델은 글을 만들지 않고, 우리가 적어 준 선택지마다 확률을 매겨요. 오른쪽은 카드가 두 번 결제됐다는 문의를 넣고 실제로 받은 확률이에요. 확률을 알면 높은 문의는 담당자에게 바로 보내고, 애매한 문의는 직원에게 넘길 수 있어요. 생활용품 쇼핑몰의 문의를 나누는 프로그램을 만들면서 배워요.")

# ===== part 1
o = d.page("only", "1. 들어가기", "답만 봐서는 틀린 문의를 찾을 수 없어요")
rows = [("you", "주문한 원두가 아직도 안 왔어요. 언제 와요?"), ("json", '{"label": "배송"}'), ("out", ""), ("you", "무료 배송이라더니 배송비 3천 원이 청구됐네요."), ("json", '{"label": "배송"}')]
t = term("only", rows, fs=38, lh=1.75, title="qwen3:4b · format=으로 분류하기")
o += [t.html(), t.tag(1, 1, "맞았어요", YES), t.tag(2, 4, "틀렸어요. 정답은 결제예요", ERR)]
o.append(caption(200 + t.h + 60, "두 답의 형식이 똑같아요. 배송비 문의도 그대로 배송 담당자에게 가요.", 3, size=34))
d.save("only", o, "원두, 컵, 옷을 함께 파는 생활용품 쇼핑몰에서 고객 문의를 배송, 교환, 결제, 기타로 나눠 담당자에게 보내려고 해요. LLM API와 프롬프팅 5강에서 배운 format으로 qwen3 4b에 맡겼더니 분류 이름 하나를 정해진 형식으로 답했어요. 첫 문의는 배송이 맞아요. 두 번째는 배송비가 잘못 청구됐다는 문의라서 결제 담당자가 봐야 하는데, 똑같이 배송이라고 답했어요. 두 답의 형식이 같아서, 답만 봐서는 어느 문의를 사람이 다시 봐야 하는지 알 수 없어요. 화면의 두 답은 문의 40개를 분류한 기록에서 골랐어요.", part=("p1", "들어가기"))

o = d.page("probs", "1. 들어가기", "decision 모델은 선택지마다 확률을 매겨요")
for j, k in enumerate((0, 3)):
    q_, lab, v, pr = probs[k]
    x = 96 + j * 884
    c = YES if j == 0 else LOW
    o.append(p(f"position:absolute;left:{x}px;top:220px;width:844px;font-size:34px;font-weight:700;line-height:1.4;color:{Q};word-break:keep-all", e(q_)))
    o += pbars(x, 350, 844, pr, j + 1, lab, c, 32, 92)
    o.append(p(f"position:absolute;left:{x}px;top:750px;width:844px;font-size:36px;font-weight:700;color:{c}", "결제에 몰렸어요" if j == 0 else "배송과 기타로 나뉘었어요", fade(j + 1)))
o.append(caption(850, "확률이 나뉜 문의만 골라서 직원에게 보낼 수 있어요.", 3))
d.save("probs", o, "decision 모델에는 문의와 선택지를 넣어요. 왼쪽 문의는 결제가 0.995라서 거의 한쪽에 몰렸어요. 오른쪽은 앞 장에서 본 배송비 문의예요. 배송이 0.553, 기타가 0.411로 나뉘었어요. 정답은 결제라서 이 모델도 틀렸어요. 그래도 확률이 낮게 나와서 애매한 문의라는 것은 알 수 있어요. 오늘은 확률이 낮은 문의를 골라 직원에게 넘기는 방법을 배워요." + RUNN)

o = d.page("big", "1. 들어가기", "확률을 기준과 비교해서 보낼 곳을 정해요")
o.append(nbox(96, 230, 470, 150, "상황", Q, "고객 문의, 사진", order=1, fs=38, mono=False))
o.append(nbox(96, 410, 470, 150, "질문", MOD, "어느 분류에 맞나요?", order=1, fs=38, mono=False))
o.append(nbox(96, 590, 470, 150, "선택지", OPT, "배송, 교환, 결제, 기타", order=1, fs=38, mono=False))
for y in (305, 485, 665):
    o.append(arrow(580, y, 700, 485 + (y - 485) * 0.25, GRAY, 1, 5, 16))
o.append(nbox(720, 385, 400, 200, "decision 모델", MOD, "글을 만들지 않아요", order=2, fs=38, mono=False))
o.append(arrow(1134, 440, 1330, 330, YES, 3, 6, 18))
o.append(arrow(1134, 530, 1330, 650, LOW, 3, 6, 18))
o.append(nbox(1344, 240, 480, 180, "담당자에게 바로", YES, "확률이 기준 이상", order=3, fs=38, mono=False))
o.append(nbox(1344, 560, 480, 180, "직원이 확인", LOW, "확률이 기준 미만", order=3, fs=38, mono=False))
o.append(caption(840, "기준은 정답을 아는 문의로 시험해 보고 우리가 정해요.", 4))
d.save("big", o, "왼쪽의 세 가지를 모델에 넣어요. 상황에는 고객이 보낸 글이나 사진, 질문에는 정하고 싶은 것, 선택지에는 고를 수 있는 답을 적어요. decision 모델은 선택지마다 확률을 매겨요. 가장 높은 확률이 우리가 정한 기준 이상이면 담당자에게 바로 보내고, 기준보다 낮으면 직원이 확인해요. 머신러닝 기초 7강에서 predict_proba로 받은 확률에 기준을 정한 것과 같은 방법이에요. 그때는 모델을 직접 학습시켰고, 오늘은 이미 학습된 모델에 선택지를 글로 적어 줘요.")

# ===== part 2
o = d.page("pull", "2. 터미널에서 질문하기", "d3:2b를 받고 decision 확인하기")
t1 = term("pull", [("cmd", "ollama pull d3:2b")] + [("ok" if l == "success" else "out", l) for l in O("185-16").split("\n")], fs=32, lh=1.7)
show = O("185-01").split("\n")
i0 = show.index("  Capabilities")
rows = [("cmd", "ollama show d3:2b"), ("dim", "… (앞뒤는 줄였어요)")] + [("out", l) for l in show[i0:i0 + 3]]
t2 = term("pull", rows, y=200 + t1.h + 30, fs=32, lh=1.7)
o += [t1.html(), f'<div{rise(2)}>' + t2.html() + '</div>', t2.mark(3, t2.find("decision"), "decision", MOD), t2.tag(3, t2.find("decision"), "선택지마다 확률 매기기", MOD), t2.tag(3, t2.find("vision"), "사진도 입력받아요", OPT)]
o.append(why("모델마다 지원하는 기능이 달라서, 실행하기 전에 Capabilities를 확인해요", 4))
d.save("pull", o, "오늘 쓸 모델은 d3 2b예요. 파일이 3.1GB쯤 되니 미리 받아 두면 좋아요. Ollama가 0.40.9보다 낮으면 실행되지 않으니 ollama --version을 먼저 확인해요. 받은 다음 ollama show를 실행하면 Capabilities에 decision과 vision이 있어요. decision은 선택지마다 확률을 매기는 기능이고, vision은 사진을 입력받는 기능이에요. 지금까지 쓰던 qwen3 4b와 달리 completion은 없어요. 글로 답하지 않는 모델이라는 뜻이에요. 위쪽 화면은 이미 받은 컴퓨터에서 다시 실행한 결과이고, 아래쪽은 앞뒤 줄을 줄였어요.", part=("p2", "터미널에서 질문하기"))

o = d.page("ask", "2. 터미널에서 질문하기", "--ask로 '예'일 확률 물어보기")
rows = [("cmd", "ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \\"), ("cmd2", "    --ask '환불이나 취소를 바라나요?'"), ("ok", O("185-02"))]
t = term("ask", rows, fs=38, lh=1.9)
o += [t.html(), t.under(1, 0, "'카드가 두 번 결제됐어요. 하나 취소해 주세요.'", Q), t.tag(1, 1, "질문", MOD), t.ring(2, 2, "91%", YES)]
o.append(caption(200 + t.h + 60, "예, 아니요로 답하는 질문은 noul이라고 해요. 숫자는 '예'일 확률이에요.", 3, size=34))
o.append(caption(200 + t.h + 130, "줄 끝의 역슬래시(\\)는 명령이 다음 줄로 이어진다는 표시예요.", 3, color=GRAY, size=26))
y = 200 + t.h + 220
o.append(p(f"position:absolute;left:96px;top:{y + 8}px;width:120px;font-size:36px;font-weight:700;color:{YES}", "예"))
o.append(p(f"position:absolute;left:96px;top:{y + 108}px;width:140px;font-size:36px;font-weight:700;color:{GRAY}", "아니요"))
for k, (v, c_) in enumerate(((91, YES), (9, GRAY))):
    o.append(f'<div{WIPE(4)} style="position:absolute;left:256px;top:{y + k * 100}px;width:{v * 14}px;height:64px;border-radius:10px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{256 + v * 14 + 24}px;top:{y + k * 100 + 4}px;font-size:40px;font-weight:900;color:{c_};white-space:nowrap", f"{v}%", fade(4)))
d.save("ask", o, "ollama run과 모델 이름 뒤에 고객 문의를 따옴표로 묶어 적고, --ask 뒤에 질문을 적어요. 선택지를 적지 않으면 예, 아니요로 답하는 질문이 돼요. 답은 yes 91%예요. 고객이 환불이나 취소를 바란다고 볼 확률이 91퍼센트라는 뜻이에요. Ollama에서는 예, 아니요로 답하는 질문을 noul이라고 해요. 파이썬 코드에서도 같은 이름을 써요.")

o = d.page("choice", "2. 터미널에서 질문하기", "--choice로 적은 선택지 중에서 하나를 골라요")
rows = [("cmd", "ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \\"), ("cmd2", "    --ask '어느 담당에게 보낼까요?' \\"), ("cmd2", "    --choice 배송='배송 상태, 도착 예정일' \\"), ("cmd2", "    --choice 교환='다른 물건으로 바꾸기' \\"), ("cmd2", "    --choice 결제='결제 오류, 환불'"), ("ok", O("185-03"))]
t = term("choice", rows, fs=36, lh=1.85)
o += [t.html(), t.rows_band(1, 2, 4, OPT, 0.3), t.mark(2, 4, "결제", OPT), t.tag(2, 4, "이름='설명'", OPT), t.ring(3, 5, "결제  100%", YES)]
o.append(caption(200 + t.h + 50, "이름은 답으로 나오는 글자, 설명은 모델이 문의와 비교하는 글이에요. 26개까지 적어요.", 4))
d.save("choice", o, "이번에는 선택지를 직접 적어요. --choice 뒤에 이름, 등호, 설명을 차례로 적어요. 이름은 답에 그대로 나오고, 설명은 모델이 문의와 비교할 때 읽어요. 그래서 이름만 적지 말고 어떤 문의가 들어가는지도 설명해요. 답은 결제 100%예요. 반올림한 값이라서 정확히 1은 아니고, 소수점 아래는 다음 파트에서 확인해요. 선택지는 두 개부터 26개까지 적을 수 있어요.")

o = d.page("level", "2. 터미널에서 질문하기", "--level에는 낮은 단계부터 적어요")
rows = [("cmd", "ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \\"), ("cmd2", "    --ask '얼마나 급한가요?' \\"), ("cmd2", "    --level '내일 답해도 돼요' \\"), ("cmd2", "    --level '오늘 안에 답해요' \\"), ("cmd2", "    --level '지금 바로 답해요'"), ("ok", O("185-04"))]
t = term("level", rows, fs=36, lh=1.8)
o += [t.html(), t.tag(1, 2, "0", OPT), t.tag(1, 3, "1", OPT), t.tag(1, 4, "2", OPT), t.mark(2, 5, "63%", YES), t.box(3, 5, "1.5 / 2", Q)]
y = 200 + t.h + 110
o.append(f'<div style="position:absolute;left:296px;top:{y}px;width:1328px;height:10px;border-radius:5px;background:#CBD0DA"></div>')
for k, n in enumerate(("내일", "오늘 안", "지금 바로")):
    x = 296 + k * 664
    o.append(f'<div style="position:absolute;left:{x - 13}px;top:{y - 8}px;width:26px;height:26px;border-radius:50%;background:{OPT}"></div>')
    o.append(p(f"position:absolute;left:{x - 150}px;top:{y + 32}px;width:300px;text-align:center;font-size:28px;font-weight:700;color:{OPT}", n))
x = 296 + int(1.5 * 664)
o.append(f'<div{rise(4)} style="position:absolute;left:{x - 19}px;top:{y - 14}px;width:38px;height:38px;border-radius:50%;background:{Q}"></div>')
o.append(p(f"position:absolute;left:{x - 100}px;top:{y - 74}px;width:200px;text-align:center;font-size:32px;font-weight:900;color:{Q}", "1.5", fade(4)))
d.save("level", o, "급한 정도처럼 순서가 있으면 --level로 물어요. 낮은 단계부터 적으면 차례로 0, 1, 2 번호가 붙어요. 답에는 값이 두 개 나와요. 63%는 확률이 가장 높은 단계인 지금 바로의 확률이에요. 1.5는 단계의 번호에 확률을 곱해서 모두 더한 점수예요. 뒤의 2는 가장 높은 번호이고요. 1.5면 오늘 안과 지금 바로의 중간쯤이에요. 문의가 많을 때 이 점수로 정렬하면 급한 문의부터 볼 수 있어요. Ollama에서는 단계를 묻는 질문을 score라고 해요.")

# ===== part 3
o = d.page("labels", "3. 파이썬으로 분류하기", "선택지의 이름과 설명을 딕셔너리로 적어요")
c = Code(96, 200, 1728, cut(CLS, "import ollama", "\n\n\ndef classify"), title="classify.py", fs=32, sid="labels", path="~/llm-shop")
o += [c.html(), c.mark(1, c.find('"배송"'), '"배송"', OPT), c.under(2, c.find('"배송"'), '"배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실"', Q), c.mark(3, c.find('"기타"'), '"기타"', LOW), c.tag(3, c.find('"기타"'), "셋에 맞지 않는 문의", LOW)]
o.append(caption(200 + c.h + 50, "어떤 문의가 들어가는지 설명에 구체적으로 적어요.", 4))
o.append(why("선택지를 딕셔너리 하나에 모으면, 분류가 늘어도 한 줄만 추가하면 돼요", 4))
d.save("labels", o, "터미널에서 한 일을 파이썬으로 옮겨요. LLM API와 프롬프팅 과목에서 쓰던 llm-shop 폴더에 classify.py를 만들어요. LABELS는 딕셔너리이고, 키가 선택지의 이름, 값이 설명이에요. 터미널에서 --choice 뒤에 적던 이름과 설명을 여기에 옮긴 거예요. 맨 아래에는 앞의 세 분류에 맞지 않는 문의를 위해 기타를 넣었어요. 기타를 빼면 어떤 답이 나오는지는 6파트에서 확인해요.", part=("p3", "파이썬으로 분류하기"))

o = d.page("call", "3. 파이썬으로 분류하기", "ollama.systemone()에 문의와 질문을 넘겨요")
c = Code(96, 200, 1728, cut(CLS, "def classify", "\n\n\nif __name__"), title="classify.py", fs=28, sid="call", path="~/llm-shop", lh=1.5)
o += [c.html(), c.tag(1, c.find("state=text"), "상황. 고객 문의", Q), c.mark(2, c.find('"label": {'), '"label"', MOD), c.tag(2, c.find('"label": {'), "내가 붙인 질문 이름", MOD),
      c.under(3, c.find('"type"'), '"choice"', OPT), c.tag(3, c.find('"criteria"'), "선택지 딕셔너리", OPT), c.mark(4, c.find("answer = "), 'response.answers["label"]', MOD), c.tag(4, c.find("answer = "), "같은 이름으로 답을 꺼내요", MOD)]
o.append(why("질문마다 이름이 있어서, 한 번에 여러 개를 묻고 이름으로 답을 꺼내요", 5))
d.save("call", o, "ollama.chat 대신 ollama.systemone을 호출해요. 고객 문의는 messages가 아니라 state에 넣어요. questions는 딕셔너리이고, label은 우리가 정한 질문의 이름이에요. 그 안에 질문의 종류, 질문 문구, 선택지를 적어요. 받은 answers에서 같은 이름으로 답을 꺼내요. answer.choice는 고른 이름이고, answer.probabilities는 선택지별 확률이 든 딕셔너리예요. classify 함수는 고른 이름과 그 확률, 선택지 전체의 확률을 반환해요. 적어 준 선택지 중에서만 고르니 JSON 형식을 검사하는 코드는 필요 없어요.")

o = d.page("four", "3. 파이썬으로 분류하기", "고른 답의 확률이 0.995부터 0.553까지 나왔어요")
rows = [("cmd", "uv run classify.py")]
for k in range(4):
    rows += [("you", L5[2 * k]), ("out", L5[2 * k + 1])]
t = term("four", rows, fs=33, lh=1.75)
o.append(t.html())
for k, c_ in enumerate((YES, LOW, ERR, LOW)):
    o.append(t.mark(k + 1, 2 + 2 * k, f"{probs[k][1]} {probs[k][2]:.3f}", c_))
o.append(t.tag(3, 6, "확률이 높은데 틀렸어요", ERR))
o.append(t.tag(4, 8, "틀렸어요", LOW))
o.append(caption(200 + t.h + 50, "아래 두 문의의 정답은 결제예요. 확률이 높아도 틀릴 수 있어요.", 5))
d.save("four", o, "문의 네 개를 분류했어요. 줄마다 고른 분류와 확률이 먼저 나오고, 뒤에 선택지 네 개의 확률이 나와요. 첫 문의는 결제 0.995로 맞았어요. 둘째도 교환으로 맞았지만 확률은 0.714예요. 넷째는 배송 0.553으로 틀렸는데, 확률이 낮아서 다시 확인할 문의로 골라낼 수 있어요. 셋째는 취소하고 환불받겠다는 문의인데 배송이 0.949예요. 확률이 높은데도 틀렸어요. 확률은 모델이 그 선택지를 얼마나 강하게 골랐는지만 나타내서, 높아도 틀릴 수 있어요.")

o = d.page("three", "3. 파이썬으로 분류하기", "문의 하나에 질문 세 개를 한 번에 해요")
c = Code(96, 200, 1080, cut(src("three.py"), "    questions={", "\n)\nprint"), title="three.py", fs=22, sid="three", path="~/llm-shop", lh=1.45)
o.append(c.html())
r = O("185-14").split("\n")
for k, (a_, b_, c_, nd) in enumerate((("choice", "결제 0.995", OPT, '"choice"'), ("noul", "'예'일 확률 0.577", MOD, '"noul"'), ("score", "1.597 / 2", Q, '"score"'))):
    y = 200 + k * 236
    o.append(c.mark(k + 1, c.find(nd), nd, c_))
    o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:1224px;top:{y}px;font-family:{MONO};font-size:34px;font-weight:700;color:{c_}", a_)
             + p(f"position:absolute;left:1224px;top:{y + 52}px;font-size:50px;font-weight:900;color:{INK};white-space:nowrap", b_)
             + p(f"position:absolute;left:1224px;top:{y + 126}px;width:600px;font-size:28px;line-height:1.45;color:{SUB}", ("선택지에서 하나. answers[…].choice", "예, 아니요. answers[…].noul", "단계 점수. answers[…].score")[k]) + '</div>')
o.append(caption(900, "답은 질문의 종류와 같은 이름의 속성에서 꺼내요.", 4))
d.save("three", o, "questions는 딕셔너리라서 질문을 여러 개 넣을 수 있어요. three.py는 카드가 두 번 결제됐다는 문의 하나에 세 가지를 물어요. 어느 분류인지, 돈을 돌려받고 싶어 하는지, 얼마나 빨리 답해야 하는지예요. type에 choice, noul, score 가운데 하나를 적어요. noul에는 criteria를 적지 않아도 되고, score의 criteria는 낮은 단계부터 적은 리스트예요. 답을 꺼낼 때는 choice, noul, score 가운데 질문의 종류와 같은 속성을 읽어요. 화면의 숫자는 소수 셋째 자리까지 반올림했어요.")

o = d.page("wording", "3. 파이썬으로 분류하기", "질문 문구를 바꾸니 확률이 91%에서 58%가 됐어요")
for k, (q_, v, c_) in enumerate((("환불이나 취소를 바라나요?", 0.91, YES), ("손님이 돈을 돌려받고 싶어 하나요?", 0.577, LOW))):
    y = 330 + k * 220
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:40px;font-weight:700;color:{INK};white-space:nowrap", q_, rise(k + 1)))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:96px;top:{y + 72}px;width:{int(v * 1400)}px;height:64px;border-radius:10px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{96 + int(v * 1400) + 24}px;top:{y + 72}px;font-size:46px;font-weight:900;color:{c_};white-space:nowrap", f"{v:.0%}", fade(k + 1)))
o.append(p(f"position:absolute;left:96px;top:220px;font-size:32px;font-weight:700;color:{Q};white-space:nowrap", "문의: 카드가 두 번 결제됐어요. 하나 취소해 주세요."))
o.append(caption(800, "질문 문구를 고치면 그 질문에 맞춰 정한 기준도 다시 정해요.", 3, size=36))
d.save("wording", o, "같은 문의에 질문 문구만 바꿨어요. 환불이나 취소를 바라는지 물으면 91퍼센트이고, 돈을 돌려받고 싶어 하는지 물으면 58퍼센트예요. 문의에는 취소해 달라는 말만 있고 돈을 돌려달라는 말은 없어서 달라진 것 같지만, 정확한 이유는 확인하지 못했어요. 다음 파트에서 기준을 정하고 나면, 질문이나 선택지 설명을 고칠 때마다 평가셋으로 기준을 다시 정해야 해요.")

# ===== part 4
T6 = O("185-06").split("\n")
o = d.page("cuts", "4. 애매한 문의 넘기기", "기준을 올리면 맡기는 문의와 틀린 답이 함께 줄어요")
rows = [("cmd", "uv run threshold.py"), ("hdr", T6[0])] + [("out", l) for l in T6[1:6]]
t = term("cuts", rows, fs=42, lh=1.7, title="터미널 · 문의 40개")
o += [t.html(), t.rows_band(1, 2, 2, ERR, 0.25), t.tag(1, 2, "모두 맡기면 7개가 틀려요", ERR), t.rows_band(2, 4, 4, YES, 0.3), t.tag(2, 4, "3개가 틀리고 9개는 직원이 봐요", YES), t.tag(3, 6, "직원이 23개를 봐요", LOW)]
o.append(caption(200 + t.h + 56, "answers.json에 저장한 확률을 써서, 모델을 다시 실행하지 않고 기준만 바꿔 봐요.", 4))
d.save("cuts", o, "문의 40개를 미리 분류해서 고른 답과 확률을 answers.json에 저장해 뒀어요. threshold.py에서는 기준을 바꿔 가며 개수만 계산해요. 기준이 0이면 40개를 모두 모델에 맡겨서 33개를 맞히고 7개를 틀려요. 0.8로 올리면 31개를 맡겨서 28개를 맞혀요. 틀린 답은 3개로 줄고, 9개는 직원이 봐야 해요. 0.95까지 올리면 틀린 답은 하나로 줄지만 직원이 볼 문의가 23개로 늘어요. 기준을 높여도 틀린 답이 모두 없어지지는 않아요." + TRIAL, part=("p4", "애매한 문의 넘기기"))

o = d.page("trade", "4. 애매한 문의 넘기기", "직원이 볼 수 있는 양과 틀렸을 때의 손해로 정해요")
DATA = [(0.0, 33, 7, 0), (0.6, 33, 4, 3), (0.8, 28, 3, 9), (0.9, 24, 2, 14), (0.95, 16, 1, 23)]
for (cu, r_, w_, h_), line in zip(DATA, T6[1:6]):
    n = [int(x) for x in line.replace("개", "").split()[1:]]
    assert n == [r_ + w_, r_, h_], (n, r_, w_, h_)
UNIT = 34
for k, (cu, r_, w_, h_) in enumerate(DATA):
    y = 270 + k * 108
    o.append(p(f"position:absolute;left:96px;top:{y + 12}px;width:140px;font-family:{MONO};font-size:34px;font-weight:700;color:{INK}", f"{cu:.2f}"))
    x = 250
    for v, c_ in ((r_, YES), (w_, ERR), (h_, "#C9CED8")):
        if v:
            o.append(f'<div{WIPE(1)} style="position:absolute;left:{x}px;top:{y}px;width:{v * UNIT - 4}px;height:72px;border-radius:8px;background:{c_}"></div>')
            o.append(p(f"position:absolute;left:{x}px;top:{y + 14}px;width:{v * UNIT - 4}px;text-align:center;font-size:30px;font-weight:700;color:{'#FFFFFF' if c_ != '#C9CED8' else INK}", str(v), fade(1)))
            x += v * UNIT
for x, t_, c_, b_ in ((250, "맞힘", YES, YES), (420, "틀림", ERR, ERR), (590, "직원이 확인", SUB, "#C9CED8")):
    o.append(p(f"position:absolute;left:{x}px;top:206px;font-size:28px;font-weight:700;color:{c_};white-space:nowrap", f'<span style="color:{b_}">■</span> {t_}'))
o.append(outline(2, 236, 270 + 2 * 108 - 10, 40 * UNIT + 24, 92, YES, 5, 12))
o.append(caption(850, "맡긴 문의의 90% 이상을 맞히는 가장 낮은 기준은 0.80이에요.", 2, size=34))
d.save("trade", o, "앞의 표를 막대로 그렸어요. 초록은 맞힌 문의, 빨강은 틀린 문의, 회색은 직원이 볼 문의예요. 아래로 갈수록 빨강이 줄고 회색이 늘어요. 기준은 직원이 하루에 몇 개를 확인할 수 있는지, 그리고 잘못 보냈을 때 손해가 얼마나 큰지를 보고 정해요. 담당자가 다른 담당자에게 다시 넘기면 끝나는 일이라면 기준을 낮춰도 돼요. 여기서는 맡긴 문의의 90퍼센트 이상을 맞히는 것을 목표로 정했어요. 0.6에서는 37개 중 33개를 맞혀 89퍼센트라서 모자라고, 0.8에서는 31개 중 28개를 맞혀 90퍼센트예요. 직원에게 넘긴 9개 가운데 4개는 모델이 실제로 틀린 문의예요.")

o = d.page("route", "4. 애매한 문의 넘기기", "확률이 기준보다 낮으면 직원에게 보내요")
c = Code(96, 200, 1728, cut(src("route.py"), "from classify", "\n\n\nif __name__"), title="route.py", fs=32, sid="route", path="~/llm-shop")
o += [c.html(), c.mark(1, c.find("CUT = 0.8"), "CUT = 0.8", YES), c.lsp(2, c.find("if p < CUT"), 2), lspot_off(3), c.tag(3, c.find('return "직원 확인"'), "고른 분류와 확률도 반환", LOW)]
o.append(caption(200 + c.h + 50, "직원에게는 모델이 고른 분류와 확률도 함께 보여 줘요.", 4))
o.append(why("기준을 변수 하나에 두면, 기준이 바뀌었을 때 한 곳만 고쳐요", 4))
d.save("route", o, "앞에서 고른 기준을 코드로 옮겨요. classify로 분류와 확률을 받고, 확률이 CUT보다 낮으면 직원 확인을 반환해요. 그렇지 않으면 분류 이름을 그대로 반환해요. 모델이 고른 분류와 확률도 함께 반환해서 직원 화면에 보여 줘요. 직원은 모델의 답이 맞는지 보고, 틀렸을 때만 고치면 돼요. 기준은 맨 위의 CUT 한 곳에만 적었어요. 회사에서는 이 값을 설정 파일에 두고, 기준을 정할 때 쓴 모델과 질문 문구, 점수도 함께 기록해요.")

o = d.page("route_run", "4. 애매한 문의 넘기기", "틀린 답 두 개를 직원이 확인하게 됐어요")
R7 = O("185-07").split("\n")
rows = [("cmd", "uv run route.py")] + [("out", l) for l in R7]
t = term("route_run", rows, fs=36, lh=2.0)
o += [t.html(), t.mark(1, 1, "[배송]", YES), t.mark(1, 4, "[기타]", YES), t.mark(2, 2, "[직원 확인]", LOW), t.mark(2, 3, "[직원 확인]", LOW)]
y = 200 + t.h + 50
o.append(table(96, y, 1728, [("직원이 볼 문의", 1000), ("모델의 답", 300), ("정답", 428)], [["바꾸지 말고 돈으로 돌려주세요", "기타", "결제"], ["결제는 어제 했는데 아직 출발도 안 했네요", "결제", "배송"]], fs=32, rowh=86, colors={(0, 1): ERR, (1, 1): ERR, (0, 2): YES, (1, 2): YES}, attrs=STAGGER(3)))
d.save("route_run", o, "문의 네 개를 넣었어요. 원두가 안 왔다는 문의와 영업시간 문의는 확률이 높아서 분류대로 갔어요. 가운데 두 문의는 확률이 0.8보다 낮아서 직원에게 갔어요. 모델은 돈으로 돌려달라는 문의를 기타로, 아직 출발하지 않았다는 문의를 결제로 골랐어요. 둘 다 틀렸어요. 기준이 없었다면 그대로 기타와 결제 담당자에게 갔을 거예요. 다만 앞에서 본 배송 0.949처럼 확률이 높은데 틀린 문의는 이 방법으로 찾지 못해요.")

o = d.page("holdout", "4. 애매한 문의 넘기기", "기준을 고른 문의로 채점하면 점수가 높게 나와요")
R18 = O("185-18").split("\n")
t = term("holdout", [("cmd", "uv run holdout.py")] + [("out", l) for l in R18], fs=36, lh=1.9)
o += [t.html(), t.mark(1, 1, "0.8 (31, 28)", YES), t.mark(2, 2, "5.9%p", ERR)]
y = 200 + t.h + 60
o.append(nbox(96, y, 560, 190, "기준 고르기", OPT, "문의 20개", order=3, fs=38, mono=False))
o.append(arrow(670, y + 95, 860, y + 95, GRAY, 3, 6, 18))
o.append(nbox(880, y, 560, 190, "점수 재기", YES, "남겨 둔 문의 20개", order=3, fs=38, mono=False))
o.append(caption(y + 240, "업무에 쓸 때는 실제 문의를 더 모으고, 기준을 고를 때 쓰지 않은 문의로 채점해요.", 4))
d.save("holdout", o, "머신러닝 기초 7강에서 기준을 고르는 데이터와 마지막에 채점하는 데이터를 나눴어요. 지금까지는 40개로 기준을 고르고 같은 40개로 90퍼센트라고 계산했으니, 처음 보는 문의를 채점할 때보다 높게 나오기 쉬워요. 얼마나 차이가 나는지 확인하려고 40개를 섞어서 20개로 기준을 고르고 남은 20개로 채점했어요. 섞는 순서를 200번 바꿨고, 목표에 맞는 기준을 찾은 164번의 평균을 냈어요. 기준을 고른 쪽의 점수가 5.9퍼센트포인트 높았어요. 업무에 쓰기 전에 실제 문의를 더 모아서 다시 채점해야 해요.")

# ===== part 5
S8 = [l.split(" ", 1)[0] for l in O("185-08").split("\n")]
assert S8 == ["0.002", "0.939", "0.007", "0.995"]  # the title and the notes say these numbers
o = d.page("photo_code", "5. 사진으로 질문하기", "사진을 넣고 예, 아니요로 물어보기")
c = Code(96, 200, 1728, cut(src("photo.py"), "def yes", "\n\n\nif __name__"), title="photo.py", fs=30, sid="photo_code", path="~/llm-shop")
o += [c.html(), c.under(1, c.find("base64.b64encode"), "base64.b64encode(f.read()).decode()", GRAY), c.tag(1, c.find("base64.b64encode"), "사진을 글자로 바꾸기", GRAY), c.mark(2, c.find("images="), "images=[image]", Q), c.mark(3, c.find('"noul"'), '"noul"', MOD), c.tag(4, c.find("return response"), "'예'일 확률", MOD)]
o.append(why("JSON에는 사진 파일을 그대로 넣을 수 없어서, base64 글자로 바꿔 보내요", 5))
d.save("photo_code", o, "d3는 사진도 입력받아요. photo.py의 yes 함수에 사진의 경로와 질문을 넣으면 답이 예일 확률이 나와요. 함수 안에서는 사진 파일을 읽어 base64로 바꿔요. base64는 파일의 내용을 글자로 옮겨 적는 방식이에요. 1강의 ollama.chat에는 사진 경로를 바로 넣었지만, systemone에는 base64로 바꾼 글자를 images 리스트에 넣어요. 질문의 종류가 noul이니, 상자가 찢어졌는지처럼 예, 아니요로 답할 수 있게 물어요.", part=("p5", "사진으로 질문하기"))

o = d.page("photo_run", "5. 사진으로 질문하기", "찢어진 상자는 0.939, 멀쩡한 상자는 0.002예요")
for k, (f, qn, w) in enumerate((("box_ok.png", "상자가 찢어지거나 구멍이 났나요?", 400), ("box_torn.png", "상자가 찢어지거나 구멍이 났나요?", 400), ("receipt_shop.png", "환불이 끝났다는 표시가 있나요?", 258), ("receipt_refund.png", "환불이 끝났다는 표시가 있나요?", 258))):
    x = 96 + k * 440
    v = float(S8[k])
    c_ = ERR if k == 1 else YES if k == 3 else GRAY
    o.append(img(f, x + (408 - w) // 2, 270, w, None, c_ if v > 0.5 else LINE))
    o.append(p(f"position:absolute;left:{x}px;top:660px;width:408px;text-align:center;font-family:{MONO};font-size:56px;font-weight:900;color:{c_}", S8[k], rise(1 + k // 2)))
    if k % 2 == 0:
        o.append(p(f"position:absolute;left:{x}px;top:205px;width:848px;text-align:center;font-size:32px;font-weight:700;color:{MOD}", qn))
o.append(caption(790, "수업에 쓰려고 그린 그림이에요. 실제 사진은 어둡거나 흐려서 더 어려울 수 있어요.", 3))
o.append(caption(856, "업무에 쓰기 전에 고객이 보낸 사진을 모아서 정확도를 재요.", 3, color=MOD))
d.save("photo_run", o, "그림 네 장에 물었어요. 멀쩡한 상자는 0.002, 구멍이 난 상자는 0.939예요. 영수증은 환불 완료라고 찍힌 오른쪽이 0.995이고, 표시가 없는 왼쪽은 0.007이에요. 네 장을 모두 맞게 구분했지만, 수업에 쓰려고 그린 그림이라 배경이 깨끗하고 구멍도 뚜렷해요. 고객이 찍은 사진은 어둡거나 흐리고 손가락이 가릴 수도 있는데, 그런 사진으로는 시험하지 않았어요. 업무에 쓰기 전에 실제로 받은 사진을 모아서 정확도를 재요. 보상처럼 돈이 걸린 결정은 직원이 사진을 보고 정해요.")

# ===== part 6
o = d.page("vs", "6. 비교와 틀린 답", "맞힌 수는 33개로 같고, 받는 결과가 달라요")
R = [["맞힌 문의 (40개 중)", "33개", "33개"], ["받는 결과", "선택지별 확률", "분류 이름 하나"], ["선택지 순서를 뒤집었을 때", "달라진 답 0개", "달라진 답 3개"], ["고른 이유를 글로 받기", "안 돼요", "돼요"], ["요약, 답장 쓰기", "안 돼요", "돼요"]]
o.append(table(96, 210, 1728, [("", 560), ("d3:2b (decision)", 584), ("qwen3:4b (format=)", 584)], R, fs=34, rowh=106, colors={(1, 1): YES, (2, 1): YES, (3, 2): YES, (4, 2): YES}, attrs=STAGGER(1, 90)))
o.append(caption(900, "애매한 문의를 골라낼 확률이 필요할 때 decision 모델을 써요.", 2))
d.save("vs", o, "같은 문의 40개를 두 모델로 분류했어요. 맞힌 수가 33개로 같으니 decision 모델이 더 정확하다고 말할 수는 없어요. 다른 점은 받는 결과예요. d3를 쓰면 선택지별 확률이 나오고, qwen을 쓰면 분류 이름 하나만 나와요. 선택지를 거꾸로 적었을 때 d3는 달라진 답이 없었고, qwen은 3개가 달라져서 35개를 맞혔어요. 순서만 바꿔도 점수가 달라지니 한두 개 차이로 모델의 순위를 정하지 않아요. 고른 이유를 설명하거나 답장을 쓰는 일은 d3로 할 수 없어요.", part=("p6", "비교와 틀린 답"))

o = d.page("nochoice", "6. 비교와 틀린 답", "맞는 선택지가 없어도 하나를 85%로 골라요")
base = [("cmd", "ollama run d3:2b '바닐라 라떼 원두는 몇 그램 넣어요?' --ask '어느 담당에게 보낼까요?' \\")]
r1 = base + [("cmd2", "    --choice 배송='…' --choice 교환='…' --choice 결제='…'"), ("err", O("185-11"))]
r2 = base + [("cmd2", "    --choice 배송='…' --choice 교환='…' --choice 결제='…' \\"), ("cmd2", "    --choice 기타='위 셋에 해당하지 않음'"), ("ok", O("185-12"))]
t1 = term("nochoice", r1, fs=30, lh=1.75, title="기타가 없을 때")
t2 = term("nochoice", r2, y=200 + t1.h + 36, fs=30, lh=1.75, title="기타를 추가했을 때")
o += [t1.html(), t1.ring(1, 2, "교환  85%", ERR), f'<div{rise(2)}>' + t2.html() + '</div>', t2.mark(3, 2, "기타='위 셋에 해당하지 않음'", OPT), t2.ring(3, 3, "기타  97%", YES)]
o.append(caption(200 + t1.h + t2.h + 80, "확률은 적어 준 선택지에만 매겨져요. 기타가 없으면 셋 중 하나가 높게 나와요.", 4))
d.save("nochoice", o, "라떼에 원두를 몇 그램 넣는지 묻는 문의예요. 배송, 교환, 결제 가운데 맞는 분류가 없어요. 그런데 선택지가 셋뿐이면 모델은 교환을 85퍼센트로 골라요. 기준 0.8을 넘으니 교환 담당자에게 바로 갔을 거예요. 기타를 추가하자 기타가 97퍼센트로 나왔어요. 확률은 우리가 적은 선택지에만 매겨지고, 모두 더하면 1이 돼요. 그래서 맞는 답이 없어도 그중 하나가 높게 나와요. 구조화 출력 강의에서 목록에 없는 미니 스프링노트가 스프링노트로 적힌 것과 비슷한 문제예요. 앞의 세 선택지 설명은 화면에서 줄였고, 내용은 2파트와 같아요.")

o = d.page("fix", "6. 비교와 틀린 답", "선택지 설명을 고쳐도 하나는 그대로 틀려요")
c = Code(96, 200, 1728, cut(src("classify2.py"), 'LABELS["배송"]', "\n\nfor"), title="classify2.py", fs=26, sid="fix", path="~/llm-shop")
o += [c.html()]
R17 = O("185-17").split("\n")
t = term("fix", [("cmd", "uv run classify2.py")] + [("out", l) for l in R17], y=200 + c.h + 30, fs=34, lh=1.8)
o += [f'<div{rise(1)}>' + t.html() + '</div>', t.mark(2, 1, "배송 0.918", ERR), t.mark(3, 2, "결제 0.974", YES), t.mark(3, 3, "배송 0.908", YES)]
o.append(caption(200 + c.h + 30 + t.h + 44, "틀린 문의를 보고 고쳤으니, 나아졌는지는 고칠 때 보지 않은 문의로 확인해요.", 4))
d.save("fix", o, "틀린 문의를 줄이려고 선택지 설명을 고쳤어요. 결제 설명에 배송비 청구를 넣었더니 배송비 문의가 결제 0.974로 바뀌어서 맞았어요. 배송 설명에는 환불받으려는 문의는 결제라고 적었지만, 늦어서 환불받겠다는 문의는 여전히 배송 0.918이에요. 설명에 규칙을 적어도 모델이 항상 따르지는 않아요. 틀린 문의를 보고 설명을 고쳤으니, 그 문의가 맞았다고 해서 다른 문의까지 더 잘 맞힌다고 말할 수는 없어요. 40개를 모두 다시 분류하고, 설명을 고칠 때 보지 않은 문의로도 채점해요.")

o = d.page("sum", "6. 비교와 틀린 답", "합계를 물으니 틀린 금액을 95%로 골랐어요")
rows = [("cmd", "ollama run d3:2b '커피 4,500원 두 잔과 쿠키 3,000원 한 개를 샀어요.' \\"), ("cmd2", "    --ask '모두 얼마인가요?' \\"), ("cmd2", "    --choice a='10,500원' --choice b='12,000원' \\"), ("cmd2", "    --choice c='13,500원' --choice d='15,000원'"), ("err", O("185-13"))]
t = term("sum", rows, fs=36, lh=1.8)
o += [t.html(), t.ring(1, 4, "a  95%", ERR), t.mark(2, 2, "b='12,000원'", YES), t.tag(2, 2, "맞는 답", YES)]
y = 200 + t.h + 50
c = Code(96, y, 1728, "print(4500 * 2 + 3000)  # 12000", title="파이썬", fs=36, sid="sum")
o += [f'<div{rise(3)}>' + c.html() + '</div>']
o.append(caption(y + c.h + 44, "계산이 필요한 답은 확률이 높아도 쓰지 않고 코드로 계산해요.", 4))
d.save("sum", o, "커피 두 잔과 쿠키 하나의 합계는 12,000원이에요. 금액 네 개 중에서 고르게 했더니 10,500원을 95퍼센트로 골랐어요. 확률은 아주 높지만 틀린 답이에요. 수학, 코드, 논리처럼 풀어야 답이 나오는 문제에는 decision 모델이 약하다는 연구도 있어요. 이런 합계는 파이썬 한 줄로 계산해요. 의료, 법률, 금융처럼 틀리면 사람이 다치거나 크게 손해 보는 판단도 모델에 맡기지 마세요.")

o = d.page("jobs", "6. 비교와 틀린 답", "업무마다 맡길 곳이 달라요")
R = [["문의를 보낼 담당자 고르기", "decision 모델", "확률이 낮으면 직원이 확인해요"], ["상자가 찢어졌는지 사진으로 보기", "decision 모델", "보상은 직원이 정해요"], ["고객에게 보낼 답장 쓰기", "글을 만드는 모델", "직원이 읽고 보내요"], ["주문 합계, 할인 금액", "파이썬 코드", "모델에 묻지 않아요"], ["약을 먹어도 되는지, 계약이 유효한지", "전문가", "자동으로 정하지 않아요"]]
o.append(table(96, 210, 1728, [("할 일", 760), ("맡길 곳", 420), ("함께 정할 것", 548)], R, fs=34, rowh=118, colors={(0, 1): MOD, (1, 1): MOD, (2, 1): OPT, (3, 1): INK, (4, 1): ERR}, attrs=STAGGER(1, 90)))
d.save("jobs", o, "쇼핑몰에서 생기는 일을 어디에 맡길지 나눴어요. 정해 둔 답 중에서 고르는 일은 decision 모델에 맡겨요. 확률이 낮은 문의는 직원에게 보내고, 사진을 보고 보상할지는 직원이 정해요. 새 글을 써야 하면 글을 만드는 모델을 쓰고, 금액은 파이썬으로 계산해요. 맨 아래처럼 전문가가 판단해야 하는 일은 확률이 높게 나와도 자동으로 정하지 않아요. 한 프로그램 안에서 여러 방법을 함께 써도 돼요. 과목 끝의 미니 프로젝트에서는 문의를 나누고 상자 사진을 판정하는 프로그램을 직접 만들어요.")

d.trouble([["is not a decision model", "글을 만드는 모델에 --ask로 질문했어요", "Capabilities에 decision이 있는 모델을 써요"],
           ["d3:2b answers questions about text", "--ask 없이 글만 넣었어요", "--ask 뒤에 질문을 적어요"],
           ["is not a llama.cpp decision model", "systemone에 qwen3를 적었어요", 'model="d3:2b"로 고쳐요'],
           ["엉뚱한 담당자를 높은 확률로 골라요", "맞는 선택지가 없어요", "기타를 넣고 설명을 적어요"],
           ["기준을 정한 뒤로 자주 틀려요", "질문이나 설명을 고쳤어요", "평가셋으로 기준을 다시 정해요"],
           ["ollama pull에서 오류가 나요", "Ollama가 0.40.9보다 낮아요", "Ollama를 새 버전으로 올려요"]],
          "오늘 나온 오류와 증상을 모았어요. 위의 세 줄은 실제로 받은 메시지예요. decision 모델과 글을 만드는 모델은 호출하는 방법이 달라서, 모델 이름을 바꿔 적으면 오류가 나요. 아래 세 줄은 메시지가 없거나 컴퓨터마다 다르게 나올 수 있는 증상이에요. 넷째 줄의 증상이 있으면 선택지에 기타가 있는지 먼저 확인해요.", fs=26, rowh=104)
d.recap([("예, 아니요를 물을 때", "noul", "answers[이름].noul", MOD), ("정해 둔 이름 중에서 고를 때", "choice", "answers[이름].choice, .probabilities", OPT), ("순서가 있는 정도를 물을 때", "score", "answers[이름].score", Q),
         ("애매한 문의를 직원에게 넘길 때", "CUT", "if p < CUT: 직원 확인", LOW), ("기준을 정할 때", "threshold.py", "기준마다 맡긴 문의와 맞힌 문의 세기", YES), ("사진을 넣을 때", "images=", "base64로 바꾼 글자의 리스트", GRAY)],
        "같은 문의 40개로 모델 셋의 정확도, 속도, 메모리를 재고, 고른 이유를 기록해요.",
        "오늘 배운 것을 상황별로 모았어요. 예, 아니요를 물을 때는 noul, 정해 둔 이름 중에서 고를 때는 choice, 순서가 있을 때는 score를 써요. 확률을 기준과 비교해서 담당자에게 바로 보낼지 직원에게 넘길지 정해요. 회사에서 쓸 때는 바로 보낸 문의도 매주 몇 개씩 골라 직원이 확인해요. 확률이 높은데 틀린 문의는 기준으로 찾을 수 없기 때문이에요. 다음 강의에서는 모델 여러 개를 같은 문의로 비교해서 하나를 골라요.")
d.cheatsheet("고르기만 하는 decision 모델", ("명령과 코드", MOD, [("ollama pull d3:2b", "약 3.1GB, Ollama 0.40.9 이상"), ("--ask '질문'", "답이 '예'일 확률"), ("--choice 이름='설명'", "선택지 중에서 고르기"), ("--level '단계'", "낮은 단계부터 적기"), ("ollama.systemone()", "model, state, questions"), ('"criteria"', "choice는 딕셔너리, score는 리스트"), ("answers[이름]", "질문의 이름으로 답 꺼내기"), ("images=[글자]", "base64로 바꾼 사진")]),
             ("확인할 것", ERR, [("기타 선택지", "없으면 맞지 않는 답이 높은 확률로 나와요"), ("기준", "평가셋으로 정하고, 남겨 둔 문의로 채점해요"), ("낮은 확률", "직원에게 넘기고 고른 분류도 보여 줘요"), ("높은 확률", "틀릴 수 있어서 몇 개씩 골라 확인해요"), ("질문 문구", "고치면 기준도 다시 정해요"), ("계산", "파이썬으로 계산해요"), ("중요한 판단", "의료, 법률, 금융은 사람이 정해요")]),
             "한 장 요약이에요. 왼쪽은 명령과 코드이고, 오른쪽은 업무에 쓰기 전에 확인할 것이에요. 오른쪽에서는 기타 선택지와 기준을 먼저 확인해요.", kw=(350, 200))

ORDER = ["cover", "toc", "only", "probs", "big", "pull", "ask", "choice", "level", "labels", "call", "four", "three", "wording", "cuts", "trade", "route", "route_run", "holdout", "photo_code", "photo_run", "vs", "nochoice", "fix", "sum", "jobs", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", MOD, "들어가기", "only", "big"), ("Code", BL, "터미널에서 질문하기", "pull", "level"), ("Link", PUR, "파이썬으로 분류하기", "labels", "wording"), ("Activity", GR, "애매한 문의 넘기기", "cuts", "holdout"), ("Search", OR, "사진으로 질문하기", "photo_code", "photo_run"), ("Warning", RED, "비교와 틀린 답", "vs", "jobs")],
         "여섯 파트로 진행해요. 답만 받으면 틀린 문의를 찾기 어려운 장면부터 보고, decision 모델에 터미널에서 질문해요. 같은 일을 파이썬으로 옮긴 다음, 확률을 기준과 비교해서 애매한 문의를 직원에게 넘겨요. 사진으로도 질문해 보고, 마지막에는 글을 만드는 모델과 비교하면서 확률이 높은데 틀린 답을 확인해요.")
