"""Generates every slide of "고르기만 하는 decision 모델" (로컬 모델 골라 쓰기 2강) and slides/deck.json.

Story: format= gives one label, and a shaky answer looks exactly like a sure one. A decision model returns a probability
for every choice. Part 1 sets that up. Part 2 asks on the terminal (--ask, --choice, --level). Part 3 does it in Python
with ollama.systemone. Part 4 turns the probability into a rule: sure ones go through, the rest go to a person. Part 5
asks about pictures. Part 6 compares with the generating model (a tie, 33/40) and collects the traps.

Every terminal line is real: tools/gen_responses.py ran d3:2b on Ollama 0.40.25 with ollama (Python) 0.6.5. src/answers.json
is the record of the 40-question trial in scope/180-187-local-llm-trial (result-d3-ko.json).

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
RUNN = " 출력은 Ollama 0.40.25와 d3:2b로 실제로 받은 결과예요."
TRIAL = " 문의 40개와 정답은 한 사람이 만든 작은 시험지예요."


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
d.cover(["고르기만 하는", "decision 모델"], ["답 대신 선택지마다 확률을 받아", "자신 없는 문의는 사람에게 넘겨요"], art,
        "지금까지 쓴 모델은 글을 만들었어요. 오늘 쓰는 decision 모델은 글을 만들지 않아요. 상황과 질문과 선택지를 주면, 선택지마다 확률을 매겨서 돌려줘요. 오른쪽은 카드가 두 번 결제됐다는 문의를 넣고 실제로 받은 확률이에요. 확률이 있으면 자신 있는 답은 자동으로 처리하고, 애매한 답은 사람에게 넘기는 규칙을 만들 수 있어요. 가게 문의 분류기를 만들면서 배워요." + RUNN)

# ===== part 1
o = d.page("only", "1. 들어가기", "format=으로 받은 답은 맞은 것도 틀린 것도 똑같이 생겼어요")
rows = [("you", "주문한 원두가 아직도 안 왔어요. 언제 와요?"), ("json", '{"label": "배송"}'), ("out", ""), ("you", "무료 배송이라더니 배송비 3천 원이 청구됐네요."), ("json", '{"label": "배송"}')]
t = term("only", rows, fs=38, lh=1.75, title="qwen3:4b · format=으로 분류하기")
o += [t.html(), t.tag(1, 1, "맞았어요", YES), t.tag(2, 4, "틀렸어요. 정답은 결제", ERR)]
o.append(caption(200 + t.h + 60, "두 번째 답이 애매했다는 표시가 어디에도 없어요. 그래서 틀린 답도 그대로 지나가요.", 3, size=34))
d.save("only", o, "LLM API와 프롬프팅 5강에서 format과 Literal로 답의 모양을 막았어요. 문의를 분류시키면 라벨 하나가 깔끔하게 와요. 그런데 두 답을 보세요. 첫 문의는 배송이 맞아요. 둘째 문의는 돈을 잘못 받았다는 말이라 결제 담당이 봐야 하는데, 똑같이 배송이라고 왔어요. 모양이 같으니 프로그램은 어느 쪽이 애매했는지 알 수 없어요. 이 답은 qwen3 4b로 문의 40개를 분류한 기록에서 가져왔어요.", part=("p1", "들어가기"))

o = d.page("probs", "1. 들어가기", "decision 모델은 선택지마다 확률을 돌려줘요")
for j, k in enumerate((0, 3)):
    q_, lab, v, pr = probs[k]
    x = 96 + j * 884
    c = YES if j == 0 else LOW
    o.append(p(f"position:absolute;left:{x}px;top:220px;width:844px;font-size:34px;font-weight:700;line-height:1.4;color:{Q};word-break:keep-all", e(q_)))
    o += pbars(x, 350, 844, pr, j + 1, lab, c, 32, 92)
    o.append(p(f"position:absolute;left:{x}px;top:750px;width:844px;font-size:36px;font-weight:700;color:{c}", "한쪽으로 몰렸어요" if j == 0 else "배송과 기타 사이에서 갈렸어요", fade(j + 1)))
o.append(caption(850, "갈린 문의만 골라서 직원에게 보낼 수 있어요.", 3))
d.save("probs", o, "같은 일을 decision 모델에게 시켜 봤어요. 왼쪽은 결제가 0.995예요. 거의 한쪽으로 몰렸어요. 오른쪽은 배송 0.553, 기타 0.411로 갈렸어요. 사람이 보기에도 배송비를 잘못 청구했다는 말이라 결제 쪽이 봐야 하는 문의예요. 모델이 고른 배송은 틀렸지만, 이번에는 확률이 낮아서 애매하다는 것이 숫자로 보여요. 이 숫자를 쓰는 법이 오늘의 주제예요." + RUNN)

o = d.page("big", "1. 들어가기", "상황과 질문을 넣고, 확률을 보고, 갈 곳을 정해요")
o.append(nbox(96, 230, 470, 150, "상황", Q, "손님 문의, 그림", order=1, fs=38, mono=False))
o.append(nbox(96, 410, 470, 150, "질문", MOD, "어느 분류에 맞나요?", order=1, fs=38, mono=False))
o.append(nbox(96, 590, 470, 150, "선택지", OPT, "배송, 교환, 결제, 기타", order=1, fs=38, mono=False))
for y in (305, 485, 665):
    o.append(arrow(580, y, 700, 485 + (y - 485) * 0.25, GRAY, 1, 5, 16))
o.append(nbox(720, 385, 400, 200, "decision 모델", MOD, "글을 만들지 않아요", order=2, fs=38, mono=False))
o.append(arrow(1134, 440, 1330, 330, YES, 3, 6, 18))
o.append(arrow(1134, 530, 1330, 650, LOW, 3, 6, 18))
o.append(nbox(1344, 240, 480, 180, "담당에게 바로", YES, "확률이 기준 이상", order=3, fs=38, mono=False))
o.append(nbox(1344, 560, 480, 180, "직원이 확인", LOW, "확률이 기준 미만", order=3, fs=38, mono=False))
o.append(caption(840, "기준을 얼마로 둘지는 모델이 아니라 우리가 정해요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 왼쪽 세 가지를 넣어요. 상황은 손님 문의 글이나 그림이고, 질문은 무엇을 정할지, 선택지는 고를 수 있는 답이에요. 가운데 decision 모델은 선택지마다 확률을 매겨요. 그 확률이 우리가 정한 기준보다 높으면 담당에게 바로 보내고, 낮으면 직원이 확인해요. 머신러닝 기초 7강에서 predict_proba에 기준을 댄 것과 같은 방법이에요. 그때는 모델을 직접 학습했고, 오늘은 이미 학습된 모델에 선택지를 글로 적어 줘요.")

# ===== part 2
o = d.page("pull", "2. 터미널에서 묻기", "d3:2b를 받고 decision이 되는지 확인해요")
t1 = term("pull", [("cmd", "ollama pull d3:2b")] + [("ok" if l == "success" else "out", l) for l in O("185-16").split("\n")], fs=32, lh=1.7)
show = O("185-01").split("\n")
i0 = show.index("  Capabilities")
rows = [("cmd", "ollama show d3:2b"), ("dim", "… (앞뒤는 줄였어요)")] + [("out", l) for l in show[i0:i0 + 3]]
t2 = term("pull", rows, y=200 + t1.h + 30, fs=32, lh=1.7)
o += [t1.html(), f'<div{rise(2)}>' + t2.html() + '</div>', t2.mark(3, t2.find("decision"), "decision", MOD), t2.tag(3, t2.find("decision"), "확률로 고르기", MOD), t2.tag(3, t2.find("vision"), "그림도 받아요", OPT)]
o.append(why("모델마다 할 수 있는 일이 달라서, 부르기 전에 Capabilities부터 봐요", 4))
d.save("pull", o, "오늘 쓸 모델은 d3 2b예요. 파일이 약 3.1GB라 미리 받아 두면 좋아요. Ollama 0.40.9보다 낮은 버전에서는 돌지 않으니 ollama --version을 먼저 확인해요. 받은 뒤 ollama show를 치면 Capabilities 칸에 decision과 vision이 있어요. decision은 선택지를 고르는 일, vision은 그림을 받는 일이에요. 앞에서 쓰던 qwen3 4b에는 completion이 있었죠. d3에는 completion이 없어요. 글을 만들지 않는 모델이라는 뜻이에요. 화면은 이미 받은 컴퓨터에서 다시 친 결과이고, 아래 화면은 앞뒤 줄을 줄였어요." + RUNN, part=("p2", "터미널에서 묻기"))

o = d.page("ask", "2. 터미널에서 묻기", "--ask만 붙이면 예일 확률이 나와요")
rows = [("cmd", "ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \\"), ("cmd2", "    --ask '환불이나 취소를 바라나요?'"), ("ok", O("185-02"))]
t = term("ask", rows, fs=38, lh=1.9)
o += [t.html(), t.under(1, 0, "'카드가 두 번 결제됐어요. 하나 취소해 주세요.'", Q), t.tag(1, 1, "질문", MOD), t.ring(2, 2, "91%", YES)]
o.append(caption(200 + t.h + 60, "예인지 아닌지만 묻는 질문을 noul이라고 불러요. 숫자는 '예'일 확률이에요.", 3, size=34))
o.append(caption(200 + t.h + 130, "역슬래시(\\)는 명령을 다음 줄에 이어 쓴다는 표시예요.", 3, color=GRAY, size=26))
y = 200 + t.h + 220
o.append(p(f"position:absolute;left:96px;top:{y + 8}px;width:120px;font-size:36px;font-weight:700;color:{YES}", "예"))
o.append(p(f"position:absolute;left:96px;top:{y + 108}px;width:140px;font-size:36px;font-weight:700;color:{GRAY}", "아니요"))
for k, (v, c_) in enumerate(((91, YES), (9, GRAY))):
    o.append(f'<div{WIPE(4)} style="position:absolute;left:256px;top:{y + k * 100}px;width:{v * 14}px;height:64px;border-radius:10px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{256 + v * 14 + 24}px;top:{y + k * 100 + 4}px;font-size:40px;font-weight:900;color:{c_};white-space:nowrap", f"{v}%", fade(4)))
d.save("ask", o, "ollama run 다음에 모델 이름, 그리고 상황을 따옴표로 묶어 적어요. 여기까지는 앞에서 하던 것과 같아요. 그 뒤에 --ask로 질문을 붙여요. 선택지를 안 적으면 예, 아니요를 묻는 질문이 돼요. 답은 yes 91%예요. 환불이나 취소를 바란다고 볼 확률이 91퍼센트라는 말이에요. Ollama 문서에서는 이 종류를 noul이라고 불러요. 파이썬에서도 이 이름을 쓰니 눈에 익혀 둬요." + RUNN)

o = d.page("choice", "2. 터미널에서 묻기", "--choice로 선택지를 적으면 그 안에서 골라요")
rows = [("cmd", "ollama run d3:2b '카드가 두 번 결제됐어요. 하나 취소해 주세요.' \\"), ("cmd2", "    --ask '어느 담당에게 보낼까요?' \\"), ("cmd2", "    --choice 배송='배송 상태, 도착 예정일' \\"), ("cmd2", "    --choice 교환='다른 물건으로 바꾸기' \\"), ("cmd2", "    --choice 결제='결제 오류, 환불'"), ("ok", O("185-03"))]
t = term("choice", rows, fs=36, lh=1.85)
o += [t.html(), t.rows_band(1, 2, 4, OPT, 0.3), t.mark(2, 4, "결제", OPT), t.tag(2, 4, "이름='설명'", OPT), t.ring(3, 5, "결제  100%", YES)]
o.append(caption(200 + t.h + 50, "이름은 답으로 돌아오는 글자, 설명은 모델이 읽고 견주는 글이에요. 선택지는 26개까지예요.", 4))
d.save("choice", o, "이번에는 선택지를 직접 적어요. --choice 뒤에 이름, 등호, 설명을 써요. 이름은 답으로 그대로 돌아와요. 설명은 모델이 문의와 견주는 글이에요. 그래서 이름만 적지 말고 어떤 문의가 여기에 들어가는지 풀어 적어요. 결과는 결제 100%예요. 반올림한 숫자라 정확히 1은 아니에요. 다음 파트에서 소수점까지 봐요. 선택지는 두 개부터 26개까지 적을 수 있다고 Ollama 문서에 나와요." + RUNN)

o = d.page("level", "2. 터미널에서 묻기", "--level은 낮은 단계부터 차례로 적어요")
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
d.save("level", o, "급한 정도처럼 순서가 있는 것은 --level로 물어요. 낮은 단계부터 적으면 0, 1, 2 번호가 붙어요. 답에는 두 가지가 있어요. 63%는 가장 높은 단계인 지금 바로의 확률이에요. 1.5 나누기 2는 단계 번호를 확률로 평균 낸 점수예요. 오늘 안과 지금 바로 사이쯤이라는 뜻이죠. 문의가 많을 때 이 점수로 줄을 세우면 급한 것부터 볼 수 있어요. 이런 종류를 score라고 불러요." + RUNN)

# ===== part 3
o = d.page("labels", "3. 파이썬으로 분류하기", "선택지는 이름과 설명을 짝지은 딕셔너리예요")
c = Code(96, 200, 1728, cut(CLS, "import ollama", "\n\n\ndef classify"), title="classify.py", fs=32, sid="labels", path="~/llm-cafe")
o += [c.html(), c.mark(1, c.find('"배송"'), '"배송"', OPT), c.under(2, c.find('"배송"'), '"배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실"', Q), c.mark(3, c.find('"기타"'), '"기타"', LOW), c.tag(3, c.find('"기타"'), "맞는 것이 없을 때 갈 자리", LOW)]
o.append(caption(200 + c.h + 50, "설명을 자세히 적을수록 모델이 견줄 거리가 늘어요.", 4))
o.append(why("선택지를 딕셔너리로 한곳에 두면, 분류를 늘릴 때 한 줄만 더해요", 4))
d.save("labels", o, "이제 파이썬으로 옮겨요. LLM API 과목에서 쓰던 llm-cafe 폴더에 classify.py를 만들어요. LABELS는 딕셔너리예요. 키가 선택지 이름이고, 값이 설명이에요. 터미널에서 --choice로 적던 것과 같은 짝이에요. 맨 아래 기타를 꼭 넣어요. 셋 중 어디에도 안 맞는 문의가 갈 자리예요. 이 줄이 없으면 어떻게 되는지는 6파트에서 봐요.", part=("p3", "파이썬으로 분류하기"))

o = d.page("call", "3. 파이썬으로 분류하기", "ollama.systemone()에 상황과 질문을 넘겨요")
c = Code(96, 200, 1728, cut(CLS, "def classify", "\n\n\nif __name__"), title="classify.py", fs=28, sid="call", path="~/llm-cafe", lh=1.5)
o += [c.html(), c.tag(1, c.find("state=text"), "상황. 손님 문의", Q), c.mark(2, c.find('"label": {'), '"label"', MOD), c.tag(2, c.find('"label": {'), "내가 붙인 질문 이름", MOD),
      c.under(3, c.find('"type"'), '"choice"', OPT), c.tag(3, c.find('"criteria"'), "선택지 딕셔너리", OPT), c.mark(4, c.find("answer = "), 'response.answers["label"]', MOD), c.tag(4, c.find("answer = "), "같은 이름으로 꺼내요", MOD)]
o.append(why("질문에 이름을 붙이면 한 번에 여러 가지를 묻고 이름으로 꺼낼 수 있어요", 5))
d.save("call", o, "ollama.chat 대신 ollama.systemone을 불러요. messages 자리에 state가 있어요. 모델이 볼 상황이에요. questions는 딕셔너리예요. label은 내가 붙인 질문 이름이고, 그 안에 질문 종류, 질문 글, 선택지를 적어요. 돌려받은 answers에서 같은 이름으로 답을 꺼내요. answer.choice는 고른 이름, answer.probabilities는 선택지마다 확률이 든 딕셔너리예요. 함수는 고른 이름, 그 확률, 전체 확률 세 가지를 돌려줘요. format이나 JSON 검사는 필요 없어요. 선택지에 없는 글자는 나올 수 없어요.")

o = d.page("four", "3. 파이썬으로 분류하기", "문의마다 고른 답의 확률이 0.995부터 0.553까지 벌어져요")
rows = [("cmd", "uv run classify.py")]
for k in range(4):
    rows += [("you", L5[2 * k]), ("out", L5[2 * k + 1])]
t = term("four", rows, fs=33, lh=1.75)
o.append(t.html())
for k, c_ in enumerate((YES, LOW, ERR, LOW)):
    o.append(t.mark(k + 1, 2 + 2 * k, f"{probs[k][1]} {probs[k][2]:.3f}", c_))
o.append(t.tag(3, 6, "높은데 틀렸어요", ERR))
o.append(t.tag(4, 8, "틀렸어요", LOW))
o.append(caption(200 + t.h + 50, "아래 둘은 돈 문제라 결제가 맞아요. 확률이 높아도 틀릴 수 있어요.", 5))
d.save("four", o, "문의 네 개를 돌렸어요. 줄마다 고른 분류와 확률이 먼저 나오고, 뒤에 네 선택지의 확률이 이어져요. 첫 문의는 결제 0.995로 확실해요. 둘째는 교환이 맞는데 0.714예요. 넷째는 배송 0.553으로 틀렸고, 확률이 낮아서 의심할 수 있어요. 셋째를 잘 보세요. 취소하고 환불받겠다는 문의인데 배송 0.949예요. 틀렸는데 확률이 높아요. 확률은 모델이 얼마나 한쪽으로 기울었는지를 말해 줄 뿐, 맞았다는 보증이 아니에요." + RUNN)

o = d.page("three", "3. 파이썬으로 분류하기", "한 번에 세 가지를 물을 수 있어요")
c = Code(96, 200, 1080, cut(src("three.py"), "    questions={", "\n)\nprint"), title="three.py", fs=22, sid="three", path="~/llm-cafe", lh=1.45)
o.append(c.html())
r = O("185-14").split("\n")
for k, (a_, b_, c_, nd) in enumerate((("choice", "결제 0.995", OPT, '"choice"'), ("noul", "예일 확률 0.577", MOD, '"noul"'), ("score", "1.597 / 2", Q, '"score"'))):
    y = 200 + k * 236
    o.append(c.mark(k + 1, c.find(nd), nd, c_))
    o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:1224px;top:{y}px;font-family:{MONO};font-size:34px;font-weight:700;color:{c_}", a_)
             + p(f"position:absolute;left:1224px;top:{y + 52}px;font-size:50px;font-weight:900;color:{INK};white-space:nowrap", b_)
             + p(f"position:absolute;left:1224px;top:{y + 126}px;width:600px;font-size:28px;line-height:1.45;color:{SUB}", ("선택지에서 하나. answers[…].choice", "예, 아니요. answers[…].noul", "단계 점수. answers[…].score")[k]) + '</div>')
o.append(caption(900, "답은 질문 이름으로 따로따로 와요.", 4))
d.save("three", o, "questions는 딕셔너리라서 질문을 여러 개 넣을 수 있어요. three.py는 카드 이중 결제 문의 하나에 세 가지를 물어요. 어느 분류인지, 돈을 돌려받고 싶어 하는지, 얼마나 빨리 답해야 하는지예요. type에 choice, noul, score를 적어 종류를 정해요. noul은 criteria 없이도 물을 수 있고, score의 criteria는 낮은 단계부터 적은 리스트예요. 꺼낼 때는 종류와 같은 이름의 칸을 읽어요. 화면의 숫자는 소수점 셋째 자리에서 반올림했어요." + RUNN)

o = d.page("wording", "3. 파이썬으로 분류하기", "질문을 조금 바꾸면 확률이 91%에서 58%로 달라져요")
for k, (q_, v, c_) in enumerate((("환불이나 취소를 바라나요?", 0.91, YES), ("손님이 돈을 돌려받고 싶어 하나요?", 0.577, LOW))):
    y = 330 + k * 220
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:40px;font-weight:700;color:{INK};white-space:nowrap", q_, rise(k + 1)))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:96px;top:{y + 72}px;width:{int(v * 1400)}px;height:64px;border-radius:10px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{96 + int(v * 1400) + 24}px;top:{y + 72}px;font-size:46px;font-weight:900;color:{c_};white-space:nowrap", f"{v:.0%}", fade(k + 1)))
o.append(p(f"position:absolute;left:96px;top:220px;font-size:32px;font-weight:700;color:{Q};white-space:nowrap", "문의: 카드가 두 번 결제됐어요. 하나 취소해 주세요."))
o.append(caption(800, "질문 글을 고치면 그 질문으로 정해 둔 기준도 다시 재요.", 3, size=36))
d.save("wording", o, "같은 문의인데 질문 글만 달라요. 환불이나 취소를 바라나요라고 물으면 91퍼센트, 손님이 돈을 돌려받고 싶어 하나요라고 물으면 58퍼센트예요. 문의에는 취소해 달라는 말이 있고 돈을 돌려달라는 말은 없어서 이렇게 갈린 것으로 보여요. 까닭은 짐작이고, 확실한 것은 질문이 바뀌면 숫자도 바뀐다는 점이에요. 그래서 다음 파트에서 기준을 정한 뒤에는 질문과 선택지 설명을 함부로 고치지 않아요. 고쳤다면 평가셋으로 다시 재요." + RUNN)

# ===== part 4
T6 = O("185-06").split("\n")
o = d.page("cuts", "4. 확률로 넘기기", "기준을 올리면 맡기는 문의가 줄고, 틀린 답도 줄어요")
rows = [("cmd", "uv run threshold.py"), ("hdr", T6[0])] + [("out", l) for l in T6[1:6]]
t = term("cuts", rows, fs=42, lh=1.7, title="터미널 · 문의 40개")
o += [t.html(), t.rows_band(1, 2, 2, ERR, 0.25), t.tag(1, 2, "다 맡기면 7개 틀려요", ERR), t.rows_band(2, 4, 4, YES, 0.3), t.tag(2, 4, "3개 틀리고 9개는 직원이", YES), t.tag(3, 6, "직원이 23개를 봐요", LOW)]
o.append(caption(200 + t.h + 56, "answers.json에 받아 둔 확률로 셈했어요. 모델을 다시 부르지 않아도 기준을 바꿔 볼 수 있어요.", 4))
d.save("cuts", o, "문의 40개를 미리 분류해서 고른 답과 확률을 answers.json에 받아 뒀어요. threshold.py는 기준을 바꿔 가며 세기만 해요. 기준이 0이면 40개를 모두 맡겨서 33개를 맞히고 7개를 틀려요. 0.8로 올리면 31개를 맡겨 28개를 맞혀요. 틀린 답이 3개로 줄고, 대신 9개는 직원이 봐요. 0.95까지 올리면 틀린 답은 하나인데 직원이 23개를 봐야 해요. 기준을 올린다고 틀린 답이 0이 되지는 않아요." + TRIAL, part=("p4", "확률로 넘기기"))

o = d.page("trade", "4. 확률로 넘기기", "기준은 직원이 볼 수 있는 양과 틀렸을 때 손해로 정해요")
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
for x, t_, c_ in ((250, "맞힘", YES), (420, "틀림", ERR), (590, "직원이 봄", SUB)):
    o.append(p(f"position:absolute;left:{x}px;top:206px;font-size:28px;font-weight:700;color:{c_};white-space:nowrap", "■ " + t_))
o.append(outline(2, 236, 270 + 2 * 108 - 10, 40 * UNIT + 24, 92, YES, 5, 12))
o.append(caption(850, "맡긴 문의의 90% 이상을 맞히는 가장 낮은 기준은 0.80이에요.", 2, size=34))
d.save("trade", o, "앞 장의 표를 막대로 그렸어요. 초록이 맞힌 것, 빨강이 틀린 것, 회색이 직원이 볼 것이에요. 아래로 갈수록 빨강이 줄고 회색이 늘어요. 어디서 멈출지는 두 가지로 정해요. 직원이 하루에 몇 개를 볼 수 있는지, 그리고 잘못 보냈을 때 손해가 얼마인지예요. 잘못 보낸 문의를 담당이 다시 넘기면 되는 정도면 기준을 낮춰도 돼요. 여기서는 맡긴 문의의 90퍼센트 이상을 맞히자고 정했어요. 0.6은 37개 중 33개라 89퍼센트로 아슬하게 모자라고, 0.8은 31개 중 28개라 90퍼센트예요." + TRIAL)

o = d.page("route", "4. 확률로 넘기기", "기준보다 낮으면 직원 확인으로 보내요")
c = Code(96, 200, 1728, cut(src("route.py"), "from classify", "\n\n\nif __name__"), title="route.py", fs=32, sid="route", path="~/llm-cafe")
o += [c.html(), c.mark(1, c.find("CUT = 0.8"), "CUT = 0.8", YES), c.lsp(2, c.find("if p < CUT"), 2), lspot_off(3), c.tag(3, c.find('return "직원 확인"'), "분류와 확률도 같이", LOW)]
o.append(caption(200 + c.h + 50, "직원에게 넘길 때도 모델이 고른 분류를 함께 보여 주면 확인이 빨라요.", 4))
o.append(why("기준을 맨 위 변수로 빼 두면, 다시 쟀을 때 한 곳만 고쳐요", 4))
d.save("route", o, "앞에서 고른 기준을 코드로 옮겨요. classify로 분류와 확률을 받고, 확률이 CUT보다 낮으면 직원 확인 칸으로 보내요. 그렇지 않으면 분류 이름이 곧 갈 곳이에요. 직원에게 넘길 때도 모델이 고른 분류와 확률을 함께 돌려줘요. 직원은 처음부터 읽고 분류하는 대신, 맞는지 확인하고 틀렸으면 고쳐요. CUT은 맨 위에 한 번만 적어요. 문의가 달라지면 이 숫자를 다시 정해야 하니까요.")

o = d.page("route_run", "4. 확률로 넘기기", "틀릴 뻔한 두 문의가 직원에게 갔어요")
R7 = O("185-07").split("\n")
rows = [("cmd", "uv run route.py")] + [("out", l) for l in R7]
t = term("route_run", rows, fs=36, lh=2.0)
o += [t.html(), t.mark(1, 1, "[배송]", YES), t.mark(1, 4, "[기타]", YES), t.mark(2, 2, "[직원 확인]", LOW), t.mark(2, 3, "[직원 확인]", LOW)]
y = 200 + t.h + 50
o.append(table(96, y, 1728, [("직원이 볼 문의", 1000), ("모델", 300), ("맞는 분류", 428)], [["바꾸지 말고 돈으로 돌려주세요", "기타", "결제"], ["결제는 어제 했는데 아직 출발도 안 했네요", "결제", "배송"]], fs=32, rowh=86, colors={(0, 1): ERR, (1, 1): ERR, (0, 2): YES, (1, 2): YES}, attrs=STAGGER(3)))
d.save("route_run", o, "문의 네 개를 돌렸어요. 원두가 안 왔다는 문의와 영업시간 문의는 확률이 높아서 바로 갔어요. 가운데 둘은 0.8보다 낮아서 직원 확인으로 갔어요. 모델은 돈으로 돌려 달라는 문의를 기타로, 출발도 안 했다는 문의를 결제로 골랐어요. 둘 다 틀린 답이에요. 결제라는 낱말이 들어 있다고 결제 문의는 아니거든요. 이런 문의가 기준에 걸려서 사람 눈으로 가는 것이 이 구조의 쓸모예요." + RUNN)

o = d.page("holdout", "4. 확률로 넘기기", "기준을 고른 문의로 다시 채점하면 점수가 후하게 나와요")
R18 = O("185-18").split("\n")
t = term("holdout", [("cmd", "uv run holdout.py")] + [("out", l) for l in R18], fs=36, lh=1.9)
o += [t.html(), t.mark(1, 1, "0.8 (31, 28)", YES), t.mark(2, 2, "5.9%p", ERR)]
y = 200 + t.h + 60
o.append(nbox(96, y, 560, 190, "기준 고르기", OPT, "문의 20개", order=3, fs=38, mono=False))
o.append(arrow(670, y + 95, 860, y + 95, GRAY, 3, 6, 18))
o.append(nbox(880, y, 560, 190, "점수 재기", YES, "안 본 문의 20개", order=3, fs=38, mono=False))
o.append(caption(y + 240, "우리 가게에 쓸 때는 새 문의를 더 모아서, 기준을 고를 때 안 본 것으로 재요.", 4))
d.save("holdout", o, "머신러닝 기초 7강에서 기준은 고르기용으로 고르고 채점용은 마지막에 한 번만 열었어요. 여기도 같아요. 우리는 40개로 기준을 고르고 같은 40개로 90퍼센트라고 말했어요. 점수가 후할 수밖에 없어요. 얼마나 후한지 보려고 40개를 섞어 20개로 기준을 고르고, 남은 20개로 쟀어요. 섞는 순서를 200번 바꿨고 그중 기준을 찾은 164번을 셌더니, 고른 쪽이 평균 5.9퍼센트포인트 높았어요. 문의가 적을수록 이 차이가 커질 수 있어요. 그래서 실제로 쓰기 전에 진짜 문의를 더 모아서 재요." + TRIAL)

# ===== part 5
S8 = [l.split(" ", 1)[0] for l in O("185-08").split("\n")]
o = d.page("photo_code", "5. 그림에 묻기", "images에 그림을 넣고 예, 아니요를 물어요")
c = Code(96, 200, 1728, cut(src("photo.py"), "def yes", "\n\n\nif __name__"), title="photo.py", fs=30, sid="photo_code", path="~/llm-cafe")
o += [c.html(), c.under(1, c.find("base64.b64encode"), "base64.b64encode(f.read()).decode()", GRAY), c.tag(1, c.find("base64.b64encode"), "그림을 글자로", GRAY), c.mark(2, c.find("images="), "images=[image]", Q), c.mark(3, c.find('"noul"'), '"noul"', MOD), c.tag(4, c.find("return response"), "예일 확률 하나", MOD)]
o.append(why("그림 파일은 그대로 JSON에 못 넣어서, base64로 바꿔 글자로 보내요", 5))
d.save("photo_code", o, "d3는 그림도 받아요. photo.py의 yes 함수는 그림 경로와 질문을 받아 예일 확률을 돌려줘요. 그림 파일은 읽어서 base64로 바꿔요. 그림의 바이트를 글자로 옮겨 적는 방식이에요. 1강에서 ollama.chat에는 파일 경로를 바로 넘겼지만, systemone에는 이 글자를 images 리스트에 넣어요. 질문 종류는 noul이에요. 상자가 찢어졌는지처럼 예, 아니요로 답할 수 있게 물어요.", part=("p5", "그림에 묻기"))

o = d.page("photo_run", "5. 그림에 묻기", "찢어진 상자는 0.952, 멀쩡한 상자는 0.001이에요")
for k, (f, qn, w) in enumerate((("box_ok.png", "상자가 찢어지거나 구멍이 났나요?", 400), ("box_torn.png", "상자가 찢어지거나 구멍이 났나요?", 400), ("receipt_cafe.png", "환불이 끝났다는 표시가 있나요?", 258), ("receipt_refund.png", "환불이 끝났다는 표시가 있나요?", 258))):
    x = 96 + k * 440
    v = float(S8[k])
    c_ = ERR if k == 1 else YES if k == 3 else GRAY
    o.append(img(f, x + (408 - w) // 2, 270, w, None, c_ if v > 0.5 else LINE))
    o.append(p(f"position:absolute;left:{x}px;top:660px;width:408px;text-align:center;font-family:{MONO};font-size:56px;font-weight:900;color:{c_}", S8[k], rise(1 + k // 2)))
    if k % 2 == 0:
        o.append(p(f"position:absolute;left:{x}px;top:205px;width:848px;text-align:center;font-size:32px;font-weight:700;color:{MOD}", qn))
o.append(caption(790, "수업용으로 그린 그림이에요. 실제 사진은 빛, 각도, 테이프 때문에 더 어려워요.", 3))
o.append(caption(856, "손님 사진으로 쓰기 전에 우리 가게 사진으로 정확도부터 재요.", 3, color=MOD))
d.save("photo_run", o, "그림 네 장에 물었어요. 멀쩡한 상자는 0.001, 구멍 난 상자는 0.952예요. 영수증은 환불 완료라고 찍힌 오른쪽만 0.992예요. 잘 가려냈지만 여기 그림은 수업용으로 그린 것이라 배경이 깨끗하고 구멍이 뚜렷해요. 찢어진 상자를 찍은 실제 사진으로는 아직 재 보지 않았어요. 손님 사진은 어둡고 흐리고 손가락이 가리기도 해요. 쓰기 전에 우리 가게에 온 사진을 모아서 재고, 보상처럼 돈이 걸린 결정은 직원이 확인해요." + RUNN)

# ===== part 6
o = d.page("vs", "6. 비교와 함정", "맞힌 수는 33개로 같고, 돌려주는 것이 달라요")
R = [["맞힌 문의 (40개 중)", "33개", "33개"], ["돌려주는 것", "선택지마다 확률", "라벨 글자 하나"], ["선택지 순서를 뒤집으면", "달라진 답 0개", "달라진 답 3개"], ["까닭을 글로 받기", "못 해요", "할 수 있어요"], ["요약, 답장 쓰기", "못 해요", "할 수 있어요"]]
o.append(table(96, 210, 1728, [("", 560), ("d3:2b (decision)", 584), ("qwen3:4b (format=)", 584)], R, fs=34, rowh=106, colors={(1, 1): YES, (2, 1): YES, (3, 2): YES, (4, 2): YES}, attrs=STAGGER(1, 90)))
o.append(caption(900, "더 정확해서가 아니라, 애매한 문의를 골라낼 확률이 필요할 때 써요.", 2))
d.save("vs", o, "같은 문의 40개를 두 모델에 시켰어요. 맞힌 수는 33개로 같아요. decision 모델이 더 정확하다고 말할 수 없어요. 차이는 돌려주는 것이에요. d3는 확률을 주고, qwen은 라벨을 줘요. 선택지 순서를 거꾸로 적어 보니 d3는 달라진 답이 없었고, qwen은 3개가 달라졌어요. 그때 qwen은 35개를 맞혔으니, 순서에 따라 한두 개는 오르내린다고 봐야 해요. 반대로 까닭을 쓰거나 답장을 만드는 일은 d3가 못 해요. 문제가 40개뿐이라 이 숫자로 모델의 순위를 매기지는 않아요." + TRIAL, part=("p6", "비교와 함정"))

o = d.page("nochoice", "6. 비교와 함정", "맞는 선택지가 없으면 엉뚱한 답을 85%로 골라요")
base = [("cmd", "ollama run d3:2b '바닐라 라떼 원두는 몇 그램 넣어요?' --ask '어느 담당에게 보낼까요?' \\")]
r1 = base + [("cmd2", "    --choice 배송='…' --choice 교환='…' --choice 결제='…'"), ("err", O("185-11"))]
r2 = base + [("cmd2", "    --choice 배송='…' --choice 교환='…' --choice 결제='…' \\"), ("cmd2", "    --choice 기타='위 셋에 해당하지 않음'"), ("ok", O("185-12"))]
t1 = term("nochoice", r1, fs=30, lh=1.75, title="기타가 없을 때")
t2 = term("nochoice", r2, y=200 + t1.h + 36, fs=30, lh=1.75, title="기타를 더했을 때")
o += [t1.html(), t1.ring(1, 2, "교환  85%", ERR), f'<div{rise(2)}>' + t2.html() + '</div>', t2.mark(3, 2, "기타='위 셋에 해당하지 않음'", OPT), t2.ring(3, 3, "기타  97%", YES)]
o.append(caption(200 + t1.h + t2.h + 80, "확률은 적어 준 선택지끼리 나눠 가져요. 답이 없으면 덜 틀린 쪽으로 몰려요.", 4))
d.save("nochoice", o, "라떼에 원두를 몇 그램 넣는지 묻는 문의예요. 배송도 교환도 결제도 아니에요. 그런데 선택지가 셋뿐이면 모델은 교환을 85퍼센트로 골라요. 기준을 0.8로 뒀다면 교환 담당에게 바로 갔을 거예요. 기타를 하나 더하니 기타 97퍼센트예요. 확률은 우리가 적어 준 선택지 안에서 합이 1이 되게 나눠요. 밖에 있는 답은 셀 수 없어요. 구조화 출력에서 녹차 라떼가 라떼로 바뀐 것과 같은 함정이에요. 화면에서는 앞의 세 선택지 설명을 줄여 적었어요. 설명은 2파트와 같아요." + RUNN)

o = d.page("fix", "6. 비교와 함정", "선택지 설명을 고치면 하나는 맞고 하나는 그대로 틀려요")
c = Code(96, 200, 1728, cut(src("classify2.py"), 'LABELS["배송"]', "\n\nfor"), title="classify2.py", fs=26, sid="fix", path="~/llm-cafe")
o += [c.html()]
R17 = O("185-17").split("\n")
t = term("fix", [("cmd", "uv run classify2.py")] + [("out", l) for l in R17], y=200 + c.h + 30, fs=34, lh=1.8)
o += [f'<div{rise(1)}>' + t.html() + '</div>', t.mark(2, 1, "배송 0.918", ERR), t.mark(3, 2, "결제 0.974", YES), t.mark(3, 3, "배송 0.908", YES)]
o.append(caption(200 + c.h + 30 + t.h + 44, "틀린 문의를 보면서 고쳤으니, 이 세 개로 나아졌다고 말하지 않아요. 새 문의로 다시 재요.", 4))
d.save("fix", o, "틀린 문의를 줄이려고 선택지 설명을 고쳤어요. 배송비 청구를 결제 설명에 넣었더니 배송비 문의가 결제 0.974로 바뀌었어요. 배송 설명에는 환불받으려는 문의는 결제라고 적었는데, 늦어서 환불받겠다는 문의는 여전히 배송 0.918이에요. 설명을 적는다고 모델이 규칙처럼 지키지는 않아요. 그리고 이 문의들은 틀린 것을 보고 고른 것이에요. 여기서 맞았다고 전체가 나아졌다고 할 수 없어요. 40개를 다시 돌리고, 고칠 때 안 본 문의로도 재요." + RUNN)

o = d.page("sum", "6. 비교와 함정", "합계를 물으면 틀린 답을 95%로 골라요")
rows = [("cmd", "ollama run d3:2b '커피 4,500원 두 잔과 쿠키 3,000원 한 개를 샀어요.' \\"), ("cmd2", "    --ask '모두 얼마인가요?' \\"), ("cmd2", "    --choice a='10,500원' --choice b='12,000원' \\"), ("cmd2", "    --choice c='13,500원' --choice d='15,000원'"), ("err", O("185-13"))]
t = term("sum", rows, fs=36, lh=1.8)
o += [t.html(), t.ring(1, 4, "a  95%", ERR), t.mark(2, 2, "b='12,000원'", YES), t.tag(2, 2, "맞는 답", YES)]
y = 200 + t.h + 50
c = Code(96, y, 1728, "print(4500 * 2 + 3000)  # 12000", title="파이썬", fs=36, sid="sum")
o += [f'<div{rise(3)}>' + c.html() + '</div>']
o.append(caption(y + c.h + 44, "계산이 필요한 답은 확률이 높아도 믿지 않아요. 코드로 셈해요.", 4))
d.save("sum", o, "커피 두 잔과 쿠키 하나, 합계는 12,000원이에요. 네 금액 중에서 고르라고 했더니 10,500원을 95퍼센트로 골랐어요. 확률만 보면 아주 자신 있는 답이에요. 이 모델은 셈을 한 뒤 고르는 것이 아니라 글을 한 번 읽고 확률을 매겨요. 수학, 코드, 논리 문제에 decision 모델이 약하다는 연구도 나왔어요. 파이썬 한 줄이면 끝나는 계산은 파이썬에 맡겨요. 의료, 법률, 금융처럼 틀리면 사람이 다치거나 크게 손해 보는 판단도 맡기지 않아요." + RUNN)

o = d.page("jobs", "6. 비교와 함정", "고르기, 쓰기, 셈하기는 맡길 곳이 달라요")
R = [["문의를 어느 담당에게 보낼까", "decision 모델", "확률이 낮으면 직원에게"], ["상자 사진이 찢어져 보이나", "decision 모델", "보상은 직원이 정해요"], ["손님에게 보낼 답장 쓰기", "글을 만드는 모델", "사람이 읽고 보내요"], ["주문 합계, 할인 금액", "파이썬 코드", "모델에게 묻지 않아요"], ["약을 먹어도 되는지, 계약이 유효한지", "전문가", "자동으로 정하지 않아요"]]
o.append(table(96, 210, 1728, [("할 일", 760), ("맡길 곳", 420), ("덧붙일 것", 548)], R, fs=34, rowh=118, colors={(0, 1): MOD, (1, 1): MOD, (2, 1): OPT, (3, 1): INK, (4, 1): ERR}, attrs=STAGGER(1, 90)))
d.save("jobs", o, "가게에서 생기는 일을 맡길 곳으로 나눠 봤어요. 정해 둔 답에서 고르는 일은 decision 모델이 할 수 있어요. 다만 확률이 낮은 것은 직원에게 보내고, 사진 판정도 보상 결정까지 맡기지는 않아요. 새 글을 써야 하면 글을 만드는 모델이에요. 금액은 파이썬으로 셈해요. 맨 아래 줄처럼 전문가가 판단할 일은 확률이 아무리 높게 나와도 자동으로 정하지 않아요. 한 프로그램 안에서 셋을 같이 쓸 수도 있어요. 과목 마지막 미니 프로젝트에서는 문의 나누기와 상자 사진 판정을 직접 만들어요.")

d.trouble([["is not a decision model", "글을 만드는 모델에 --ask로 물었어요", "Capabilities에 decision이 있는 모델을 써요"],
           ["d3:2b answers questions about text", "--ask 없이 말을 걸었어요", "--ask로 질문을 붙여요"],
           ["is not a llama.cpp decision model", "systemone에 qwen3 이름을 넘겼어요", 'model="d3:2b"로 고쳐요'],
           ["엉뚱한 담당에게 자신 있게 보내요", "맞는 선택지가 없어요", "기타를 넣고 설명을 적어요"],
           ["기준을 정했는데 자꾸 틀려요", "질문이나 설명을 고쳤어요", "평가셋으로 기준을 다시 재요"],
           ["ollama pull에서 막혀요", "Ollama가 0.40.9보다 낮아요", "Ollama를 새 버전으로 올려요"]],
          "오늘 만난 오류를 찾는 표예요. 위 세 줄은 실제로 받은 메시지예요. decision 모델과 글을 만드는 모델은 부르는 방법이 서로 달라서, 이름을 바꿔 부르면 이렇게 거절해요. 아래 세 줄은 메시지가 없거나 다르게 나올 수 있는 증상이에요. 특히 넷째 줄은 오류 없이 지나가니 기타 선택지가 있는지 먼저 봐요.", fs=26, rowh=104)
d.recap([("예인지 아닌지 물을 때", "noul", "answers[이름].noul", MOD), ("정해 둔 이름에서 고를 때", "choice", "answers[이름].choice, .probabilities", OPT), ("순서가 있는 정도를 물을 때", "score", "answers[이름].score", Q),
         ("자동과 직원을 나눌 때", "CUT", "if p < CUT: 직원 확인", LOW), ("기준을 정할 때", "threshold.py", "평가셋에서 기준마다 맡긴 수와 맞힌 수", YES), ("그림을 보여 줄 때", "images=", "base64로 바꾼 글자 리스트", GRAY)],
        "같은 문의 40개로 모델 셋의 정확도, 속도, 메모리를 재고 고른 이유를 카드 한 장에 남겨요.",
        "오늘 배운 것을 쓸 때로 모았어요. 질문 종류는 셋이에요. 예, 아니요는 noul, 이름 고르기는 choice, 순서가 있으면 score예요. 확률은 기준과 견줘서 자동으로 보낼지 직원에게 넘길지 나누는 데 써요. 다음 강의에서는 모델 여러 개를 같은 문의로 재서 하나를 골라요.")
d.cheatsheet("고르기만 하는 decision 모델", ("부르는 법", MOD, [("ollama pull d3:2b", "약 3.1GB, Ollama 0.40.9 이상"), ("--ask '질문'", "예일 확률"), ("--choice 이름='설명'", "선택지에서 고르기"), ("--level '단계'", "낮은 단계부터 적기"), ("ollama.systemone()", "model, state, questions"), ('"criteria"', "choice는 딕셔너리, score는 리스트"), ("answers[이름]", "질문 이름으로 답 꺼내기"), ("images=[글자]", "base64로 바꾼 그림")]),
             ("지킬 것", ERR, [("기타 넣기", "없으면 엉뚱한 답을 높은 확률로 골라요"), ("기준 재기", "평가셋으로 정하고, 안 본 문의로 채점해요"), ("낮은 확률", "직원에게 넘기고 고른 분류도 보여 줘요"), ("높은 확률", "맞았다는 보증이 아니에요"), ("질문 고치기", "기준도 다시 재요"), ("계산", "파이썬으로 셈해요"), ("큰 판단", "의료, 법률, 금융은 사람이 정해요")]),
             "한 장 요약이에요. 왼쪽은 부르는 법, 오른쪽은 쓸 때 지킬 것이에요. 오른쪽 맨 위의 기타 넣기와 기준 재기를 먼저 확인해요.", kw=(350, 200))

ORDER = ["cover", "toc", "only", "probs", "big", "pull", "ask", "choice", "level", "labels", "call", "four", "three", "wording", "cuts", "trade", "route", "route_run", "holdout", "photo_code", "photo_run", "vs", "nochoice", "fix", "sum", "jobs", "trouble", "recap", "cheatsheet"]
pg = d.finish(ORDER, [("Lightbulb", MOD, "들어가기", "only", "big"), ("Code", BL, "터미널에서 묻기", "pull", "level"), ("Link", PUR, "파이썬으로 분류하기", "labels", "wording"), ("Activity", GR, "확률로 넘기기", "cuts", "holdout"), ("Search", OR, "그림에 묻기", "photo_code", "photo_run"), ("Warning", RED, "비교와 함정", "vs", "jobs")],
              "오늘은 여섯 파트예요. 라벨만 받으면 무엇이 아쉬운지 보고, decision 모델을 터미널에서 먼저 써요. 파이썬으로 옮긴 다음, 확률로 자동 처리와 직원 확인을 나눠요. 그림에도 물어보고, 마지막에는 글을 만드는 모델과 견주면서 함정을 모아 봐요.")
print(pg)
