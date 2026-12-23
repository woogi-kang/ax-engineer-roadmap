"""Generates every slide of "버전과 배포" (LLM 운영 5강) and slides/deck.json.

Story: the service worked yesterday and acts up today; the first question is what changed. Part 1 opens with a model
file that has the same name and a different ID, lists the four things that change results, and draws the big picture.
Part 2 pins the versions in config.py, reads the ID from ollama list and checks it before starting (check_pins.py, exit
0 and 1). Part 3 falls back: a missing model, a timeout, a fixed sentence, and LangChain's with_fallbacks(). Part 4
sends the new prompt to some customers (crc32 buckets), compares the versions in the log and rolls back with one number.
Part 5 puts the five lessons of LLM 운영 on one picture and one checklist.

Real output: tools/gen_responses.py (README answers, 174-01..06) and tools/gen_slides_extra.py (174-07 ollama list,
174-08 the crc32 bucket of each customer; no model call), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain
1.7.0 and langchain-ollama 1.2.0 on 2026-12-21. The model ID a80c4f17acd5 in 174-02 is a made-up value (README).

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, config.py, or one diagram (the fallback chain, the 100 buckets)
2. labels sit on the thing (pen marks on the ID, the bucket numbers, the false rows)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on every slide of LLM 운영 1~5: request and question orange (OR), model answer teal (TEAL), tokens
   blue (BL), time purple (PUR), pass and exit 0 green (GR), failures and exit 1 red (RED), versions, IDs and settings
   magenta (MAG); the stable prompt v1 is slate and the new prompt v2 magenta
5. a comparison changes one thing (the same check with one ID changed, the same customers at 50% and at 0%)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "버전과 배포", subject="LLM 운영", n=5)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, A, TOK, TIME, OK, ERR, SET, V1, V2 = OR, TEAL, BL, PUR, GR, RED, MAG, SLATE, MAG
M = "qwen3:4b-instruct-2507-q4_K_M"
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 모델 ID와 시간은 컴퓨터마다 달라요."
SRC = os.path.join(HERE, "..", "src")


def src(name, a=1, b=None):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return "\n".join(f.read().rstrip("\n").split("\n")[a - 1:b])


def term_rows(text):
    """Rows of an output saved with '$ echo $?': the '$ ' lines become commands."""
    rows = []
    for l in text.split("\n"):
        if l.startswith("$ "):
            rows.append(("cmd", l[2:]))
        elif l.startswith("멈춤") or "실패" in l:
            rows.append(("err", l))
        else:
            rows.append(("out", l))
    return rows


def flow(rows, w, fs, keep=()):
    """Breaks the rows of a terminal at spaces, never inside a phrase of keep (the text itself stays)."""
    out = []
    for kind, text in rows:
        text, pre = text.rstrip(), "$ " if kind == "cmd" else ""
        cur = ""
        for tok in re.findall("|".join([re.escape(k) for k in keep] + [r"\s+", r"\S+"]), text):
            if cur.strip() and tw(pre + (cur + tok).rstrip(), fs) > w - 52:
                out.append((kind, cur.rstrip()))
                cur, pre, kind = "", "", "cmd2" if kind == "cmd" else kind
                tok = tok.lstrip()
            cur += tok
        out.append((kind, cur.rstrip()))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k in range(10):
    for j in range(10):
        n = k * 10 + j
        art.append(f'<div{fade(1 if n >= 50 else 2)}{DELAY(n * 6)} style="position:absolute;left:{1120 + j * 52}px;top:{250 + k * 52}px;width:42px;height:42px;border-radius:8px;'
                   f'background:{"#F29AC6" if n < 50 else "#5A5F70"}"></div>')
art.append(p(f"position:absolute;left:1120px;top:790px;font-family:{MONO};font-size:30px;font-weight:700;color:#F29AC6", '{"percent": 50}', fade(3)))
d.cover(["버전과", "배포"], ["무엇이 바뀌었는지 판을 적어 두고,", "일부에게만 먼저 내보내요"], art,
        "어제 잘 되던 서비스가 오늘 이상하다면 먼저 물어야 할 것은 무엇이 바뀌었나예요. 오늘은 모델과 프롬프트의 판을 한 파일에 적어 고정하고, 설치된 모델이 평가했던 그 파일인지 확인해요. 모델이 없거나 느릴 때 다른 길로 넘기는 대비책을 만들고, 새 프롬프트를 손님 일부에게만 먼저 내보내요. 오른쪽 칸 백 개가 손님을 나눈 칸이에요. 분홍 칸의 손님만 새 판을 받아요. 문제가 생기면 서버를 켜 둔 채 숫자 하나를 0으로 바꿔 되돌려요. 이 과목의 마지막 강의라 끝에서 다섯 강의를 한 그림으로 모아요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("same_name", "1. 들어가기", "모델 이름은 같아도 받은 파일이 다를 수 있어요")
rows = [("cmd", "uv run check_pins.py")] + term_rows(O("174-02"))
t = Term(96, 200, 1728, rows, fs=40, title="터미널 · 다른 컴퓨터에서 받은 모델", sid="same_name", tid="pinterm")
o.append(t.html())
o.append(t.mark(1, 1, M, SET, alpha=0.2))
o.append(t.mark(1, 2, M, SET, alpha=0.2))
o.append(t.box(2, 1, "a80c4f17acd5", ERR))
o.append(t.box(2, 2, "7d17a4cf14ec", ERR))
o.append(t.box(3, 3, t.rows[3][1], ERR))
o.append(shake(3, "pinterm"))
cy_ = 200 + t.h + 60
for k, n in enumerate(("모델 파일?", "프롬프트?", "설정 값?", "라이브러리?")):
    o.append(chip(96 + k * 330, cy_, n, GRAY, rise(4) + DELAY(k * 80), fs=32, mono=False))
o.append(caption(cy_ + 110, "코드는 그대로인데 결과가 바뀐다면, 이 네 가지 중 무엇이 바뀌었는지부터 봐요.", 4))
d.save("same_name", o, "서비스를 띄우기 전에 설치된 모델을 확인하는 파일을 돌렸어요. 설정에 적힌 이름과 설치된 이름은 똑같이 qwen3:4b-instruct-2507-q4_K_M이에요. 그런데 오른쪽 ID가 달라요. 같은 이름표에 다른 파일이 붙어 있다는 뜻이에요. 모델을 다시 받았거나, 다른 곳에서 받은 파일이에요. 3강에서 평가한 건 설정에 적힌 ID의 파일인데, 지금 설치된 건 평가하지 않은 파일이에요. 그래서 이 파일은 멈추고 1로 끝났어요. 이 장면에서 설정의 ID는 다른 컴퓨터를 가정하고 지어 넣은 값이에요. 응답을 받은 컴퓨터의 실제 ID는 7d17a4cf14ec예요." + RUNN, part=("p1", "들어가기"))

o = d.page("four", "1. 들어가기", "결과를 바꾸는 것마다 판을 적어 두는 곳이 있어요")
FT = [["모델", "config.py의 이름과 ID", "model"], ["프롬프트", "prompts/ 파일과 판 이름", "prompt"], ["설정 값", "코드의 options", "필요하면 temperature"], ["라이브러리", "uv.lock", "배포 기록"]]
o.append(table(96, 220, 1728, [("바뀌는 것", 420), ("고정하는 곳", 760), ("기록에 남기는 값", 548)], FT, fs=34, rowh=120, mono_cols=(2,),
               colors={(r, 2): SET for r in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(220 + table_h(FT, 120) + 50, "하나라도 바뀌면 3강의 평가를 다시 돌려요. RAG라면 자료와 임베딩 모델도 판이에요.", 2))
d.save("four", o, "결과를 바꿀 수 있는 것을 네 가지로 나눴어요. 모델은 이름과 파일, 프롬프트는 파일 내용, 설정 값은 temperature 같은 옵션, 라이브러리는 ollama나 langchain 패키지의 판이에요. 각각 고정하는 곳이 있어요. 모델과 프롬프트 판은 오늘 만드는 config.py에, 설정 값은 코드에, 라이브러리는 uv가 만드는 uv.lock에 적혀요. 그리고 요청마다 남기는 2강의 기록에 model과 prompt 값을 넣어 두면, 이상한 답이 어느 판에서 나왔는지 찾을 수 있어요. 이 중 하나라도 바뀌면 3강의 평가를 다시 돌려요. RAG라면 매뉴얼 자료와 임베딩 모델도 판이에요.")

o = d.page("big", "1. 들어가기", "판을 고정하고, 막히면 넘기고, 일부에게 먼저 내보내요")
NODES = [("config.py", "이름, ID, 프롬프트 판", SET, 96), ("check_pins.py", "띄우기 전 확인", OK, 536), ("서비스", "요청마다", A, 976), ("기록", "prompt, model", TIME, 1416)]
for k, (h, s_, col, x) in enumerate(NODES):
    o.append(nbox(x, 240, 400, 170, h, col, s_, order=1 + k, fs=32, mono=k < 2))
    if k < 3:
        o.append(arrow(x + 406, 325, x + 434, 325, col, 2 + k, 4, 12))
SUBS = [("pick_version", "손님을 판에 묶어요", V2, 676, "4파트"), ("ask_with_fallback", "막히면 다음 길", ERR, 1216, "3파트")]
for k, (h, s_, col, x, part_) in enumerate(SUBS):
    o.append(nbox(x, 570, 460, 160, h, col, s_, order=5, fs=30, attrs=DELAY(k * 100)))
    o.append(p(f"position:absolute;left:{x}px;top:742px;width:460px;text-align:center;font-size:26px;font-weight:700;color:{GRAY}", part_, fade(5)))
o.append(arrow(1176, 418, 906, 560, A, 5, 4, 14))
o.append(arrow(1176, 418, 1446, 560, A, 5, 4, 14))
o.append(label(296, 442, "2파트", GRAY, 1, size=26, mono=False))
o.append(label(736, 442, "2파트", GRAY, 2, size=26, mono=False))
o.append(caption(860, "되돌리기는 canary.json의 숫자 하나예요. 서버를 켜 둔 채 바꿔요.", 6))
d.save("big", o, "오늘의 큰 그림이에요. 서비스가 쓰는 판은 config.py 한 파일에 모아요. 서비스를 띄우기 전에 check_pins.py가 설치된 모델이 그 판인지 확인해요. 요청이 오면 pick_version이 손님 번호로 프롬프트 판을 고르고, ask_with_fallback이 모델을 불러요. 첫 모델이 막히면 다음 모델로, 그것도 안 되면 정해 둔 문장으로 넘겨요. 요청마다 어느 판과 어느 모델이 답했는지 기록에 남겨요. 새 판을 받는 비율은 canary.json에 따로 두고 요청마다 다시 읽어요. 새 판에 문제가 있으면 이 숫자를 0으로 바꿔, 서버를 켜 둔 채 모두 옛 판으로 돌려요. 2파트가 판 고정, 3파트가 대비책, 4파트가 나눠 내보내기예요.")

# =====================================================================================================================
# part 2: 판 고정
# =====================================================================================================================
o = d.page("config", "2. 판 고정", "서비스가 쓰는 판을 config.py 한곳에 모아요")
c = Code(96, 200, 1728, src("config.py"), title="config.py", lang="py", fs=35, sid="config")
o.append(c.html())
o.append(c.lsp(1, 1, 3))
o.append(c.tag(1, 2, "ollama list의 ID", SET))
o.append(c.lsp(2, 5, 2))
o.append(c.tag(2, 6, "3강에서 통과한 판", V2))
o.append(lspot_off(3))
c2 = Code(96, 200 + c.h + 30, 1728, src("canary.json"), title="canary.json", lang="json", fs=35, sid="config")
o.append(f'<div{rise(3)}>' + c2.html() + '</div>')
o.append(c2.mark(4, 0, "50", V2))
o.append(c2.tag(4, 0, "새 판을 받는 비율, 요청마다 다시 읽어요", V2))
o.append(why("판이 여러 파일에 흩어져 있으면 무엇이 바뀌었는지 찾을 수 없어요", 4))
d.save("config", o, "config.py에 서비스가 쓰는 판을 모아요. MODEL은 이름, MODEL_ID는 그 이름에 붙은 파일의 ID예요. BACKUP_MODEL은 큰 모델이 안 될 때 쓸 모델인데, 수업 컴퓨터에는 다른 모델이 없어서 같은 모델을 적었어요. STABLE_PROMPT는 지금 모두가 쓰는 판 v1, CANARY_PROMPT는 일부 손님에게 먼저 내보내는 새 판 v2예요. 3강에서 평가를 통과한 그 v2예요. 판을 바꿀 때는 이 파일만 고쳐 PR을 올려요. 그러면 3강의 평가가 같이 돌아요. 아래 canary.json의 percent는 새 판을 받는 손님 비율이에요. 손님이 열 명뿐이라 수업에서는 50으로 두고, 실제로는 5에서 10으로 시작해요. config.py는 프로그램이 켜질 때 한 번만 읽혀서, 급할 때 바꿀 비율은 요청마다 다시 읽는 파일에 따로 뒀어요.", part=("p2", "판 고정"))

L7 = [l for l in O("174-07").split("\n") if l.startswith("NAME") or l.startswith(M)]
o = d.page("ollama_list", "2. 판 고정", "ollama list의 ID는 모델 파일 내용으로 만든 값이에요")
rows = [("cmd", "ollama list")] + out_rows("\n".join(L7))
t = Term(96, 200, 1728, rows, fs=39, title="터미널", sid="ollama_list")
o.append(t.html())
o.append(t.mark(1, 2, M, A, alpha=0.25))
o.append(tag(t.xs(1, "NAME") + 28, t.y(1), "이름표", lt(A), 1, 30))
o.append(t.box(2, 2, "7d17a4cf14ec", lt(SET)))
by = 200 + t.h + 70
o.append(p(f"position:absolute;left:96px;top:{by}px;width:1728px;font-size:36px;line-height:1.5;color:{INK};word-break:keep-all",
           f'파일이 한 글자만 달라도 <span style="color:{SET};font-weight:700">ID</span>가 달라져요. 이름표는 누가 어디서 받든 같을 수 있어요.', rise(3)))
o.append(caption(by + 120, "클라우드 API도 판이 붙은 정확한 모델 이름을 쓰고, 늘 최신을 가리키는 별명은 운영에서 피해요.", 4))
d.save("ollama_list", o, "ollama list를 치면 받아 둔 모델의 이름과 ID가 나와요. 이름 qwen3:4b-instruct-2507-q4_K_M은 이름표예요. ID는 파일 내용으로 만든 값이에요. 파일이 다르면 ID도 달라요. 그래서 판을 고정할 때는 이름과 함께 ID를 적어요. 응답을 받은 컴퓨터의 모델은 Ollama 라이브러리가 아닌 곳에서 받은 파일이라, 여러분이 라이브러리에서 받으면 ID가 다를 거예요. 클라우드 모델도 비슷해요. 날짜나 판이 붙은 정확한 모델 이름을 쓰고, 늘 최신을 가리키는 별명은 운영에서 피해요. 강사 컴퓨터에 받아 둔 다른 모델 줄은 빼고 보여 줬어요." + RUNN)

o = d.page("check_code", "2. 판 고정", "설치된 모델의 ID가 설정과 다르면 1로 끝내요")
c = Code(96, 200, 1728, src("check_pins.py"), title="check_pins.py", lang="py", fs=23, sid="check_code")
o.append(c.html())
o.append(c.lsp(1, 6, 3))
o.append(c.mark(1, 8, "model.digest[:12]", SET))
o.append(c.tag(1, 8, "ollama list의 ID와 같아요", SET))
o.append(c.lsp(2, 11, 3))
o.append(c.tag(2, 12, "이름이 아예 없을 때", ERR))
o.append(c.lsp(3, 16, 3))
o.append(c.tag(3, 17, "이름은 같은데 파일이 다를 때", ERR))
o.append(lspot_off(4))
o.append(c.mark(4, 19, "확인: 평가했던 그 모델 파일이에요.", OK))
d.save("check_code", o, "check_pins.py는 서비스를 띄우기 전에 돌려요. ollama.list가 설치된 모델 목록을 주고, 모델마다 digest의 앞 12글자가 ollama list의 ID예요. 이름을 열쇠로, ID를 값으로 사전에 담아요. 설정의 이름이 아예 없으면 멈추고 1로 끝내요. 이름은 있는데 ID가 설정과 다르면, 평가하지 않은 파일이니 멈추고 1로 끝내요. 둘 다 통과하면 확인을 찍고 0으로 끝나요. 3강의 run_eval.py와 같은 약속이라, GitHub Actions나 배포 스크립트에서 서비스 켜기 앞에 이 파일을 두면 1이 나왔을 때 서비스가 뜨지 않아요.")

o = d.page("check_out", "2. 판 고정", "ID가 같으면 0, 다르면 멈추고 1로 끝나요")
for k, (cid, title_) in enumerate((("174-01", "설정 그대로"), ("174-02", "MODEL_ID를 다른 값으로"))):
    rows = [("cmd", "uv run check_pins.py")] + term_rows(O(cid))
    y = 200 + k * 360
    t = Term(96, y, 1728, rows, fs=fit_fs(rows, 1728, 26), title="터미널 · " + title_, sid="check_out")
    o.append(f'<div{rise(1 + k)}>' + t.html() + '</div>')
    o.append(t.box(1 + k, len(t.rows) - 1, O(cid).split("\n")[-1], OK if k == 0 else ERR, pad=8, width=4))
    if k == 0:
        o.append(t.mark(1, 3, "확인: 평가했던 그 모델 파일이에요.", OK))
    else:
        o.append(t.mark(2, 3, t.rows[3][1], ERR))
o.append(caption(920, "모델을 새로 받았다면 3강의 평가를 통과한 뒤에 MODEL_ID를 바꿔요.", 3))
d.save("check_out", o, "위는 설정 그대로 돌린 결과예요. 설정과 설치의 ID가 7d17a4cf14ec로 같아서 확인을 찍고 0으로 끝났어요. 아래는 MODEL_ID를 다른 값으로 바꿔 돌린 결과예요. 다른 컴퓨터에서 같은 이름으로 받은 파일이 다르다고 가정했어요. 멈춤을 찍고 1로 끝났어요. 수강생 컴퓨터에서 처음 돌리면 아래처럼 멈출 수 있어요. 그대로 수업 장면이에요. 그때는 3강의 평가를 내 컴퓨터의 모델로 돌려 보고, 통과하면 내 ID로 MODEL_ID를 바꿔요. ID를 먼저 바꾸고 평가를 나중에 하면 이 확인을 둔 뜻이 없어져요." + RUNN)

# =====================================================================================================================
# part 3: 대비책
# =====================================================================================================================
o = d.page("fallback_code", "3. 대비책", "(모델, 기다릴 초) 목록을 차례로 시도해요")
c = Code(96, 200, 1728, src("fallback.py", 12, 23), title="fallback.py", lang="py", fs=26, sid="fallback_code")
o.append(c.html())
o.append(c.mark(1, 4, "ollama.Client(timeout=timeout)", TIME))
o.append(c.tag(1, 4, "이 초까지만 기다려요", TIME))
o.append(c.mark(2, 7, "return", OK))
o.append(c.tag(2, 7, "성공하면 바로 끝", OK))
o.append(c.mark(3, 8, "(ollama.ResponseError, httpx.TransportError, ConnectionError)", ERR))
o.append(c.tag(4, 11, "모든 길이 막히면 정해 둔 문장", Q))
o.append(why("손님은 오류 화면 대신 늦거나 짧아도 답을 받아요", 4))
d.save("fallback_code", o, "fallback.py의 ask_with_fallback은 모델 이름과 기다릴 초를 짝지은 목록을 받아요. 차례로 ollama.Client를 timeout과 함께 만들어 불러요. 그 초 안에 답이 없으면 시간 초과 오류가 나요. 성공하면 return으로 바로 함수를 끝내요. 반복이 끝까지 돌았다는 건 모든 길이 실패했다는 뜻이라, 마지막 줄에서 정해 둔 문장을 돌려줘요. except에 괄호로 세 오류를 함께 적었어요. ResponseError는 없는 모델처럼 서버가 오류로 답했을 때, TransportError는 시간 초과이거나 도중에 연결이 끊겼을 때, ConnectionError는 서버가 꺼져 있을 때 나요. 다른 오류, 예를 들면 코드 실수는 받지 않아서 그대로 드러나요. except Exception으로 다 받으면 실수도 대비책 뒤로 숨어요.", part=("p3", "대비책"))

L3 = O("174-03").split("\n")
o = d.page("fallback_out", "3. 대비책", "큰 모델이 없으면 작은 모델이, 늦으면 정해 둔 문장이 답해요")
rows = [("cmd", "uv run fallback.py")] + term_rows(O("174-03"))
rows = flow(rows, 1728, 38, [f"[{M}, 4.0초]", "[정해 둔 문장, 0.5초]"])
t = Term(96, 200, 1728, rows, fs=38, title="터미널", sid="fallback_out")
o.append(t.html())
o.append(t.mark(1, 2, "qwen3:14b 실패: ResponseError", ERR))
o.append(t.mark(2, 3, f"[{M}, 4.0초]", A))
o.append(t.mark(3, None, "실패: ReadTimeout", ERR))
o.append(t.mark(4, None, "[정해 둔 문장, 0.5초]", Q))
o.append(caption(200 + t.h + 50, "대비책으로 넘어간 횟수도 2강처럼 기록해요. 잦아지면 첫 길에 문제가 있다는 신호예요.", 4))
d.save("fallback_out", o, "위는 첫 길에 받지 않은 큰 모델 qwen3:14b를 둔 경우예요. 404 ResponseError로 바로 실패하고, 다음 길인 작은 모델이 4초 만에 답했어요. 답 끝의 이모지는 모델이 붙인 그대로예요. 실제로는 첫 길이 클라우드 모델이고, 키 문제나 서비스 장애로 실패하면 작은 모델이나 다른 회사 모델로 넘기는 모양이에요. 아래는 기다릴 시간을 0.5초로 준 경우예요. 스트리밍 없이 부르면 답 전체가 끝나야 돌아와서, 0.5초 안에 한 문장을 다 못 쓰고 ReadTimeout이 났어요. 손님은 오류 대신 지금 답이 늦어지고 있다는 안내를 받았어요. 이어서 OLLAMA_HOST에 빈 주소를 주고 한 번 더 돌려요. 서버가 꺼진 것과 같아서 ConnectionError가 찍히고, 이때도 정해 둔 문장이 나와요." + RUNN)

o = d.page("chain", "3. 대비책", "마지막 길은 모델이 아닌 정해 둔 문장으로 둬요")
CH_ = [("큰 모델", "qwen3:14b · 60초", "없는 모델, 404", ERR), ("작은 모델", f"{M} · 60초", "4.0초에 답", A), ("정해 둔 문장", "LAST_REPLY", "늘 바로 돌려줘요", Q)]
for k, (h, s_, res, col) in enumerate(CH_):
    x = 96 + k * 600
    o.append(nbox(x, 270, 520, 210, h, col, s_, order=1 + k, fs=36, mono=False))
    o.append(p(f"position:absolute;left:{x}px;top:504px;width:520px;text-align:center;font-size:34px;font-weight:700;color:{col}", e(res), fade(1 + k)))
    if k < 2:
        o.append(arrow(x + 528, 375, x + 592, 375, ERR, 2 + k, 5, 16))
        o.append(label(x + 560, 335, "실패", ERR, 2 + k, size=24, mono=False))
o.append(p(f"position:absolute;left:96px;top:660px;width:1728px;font-size:36px;line-height:1.5;color:{INK};word-break:keep-all",
           "실무 예: 클라우드 큰 모델 → 다른 회사 모델이나 로컬 모델 → 정해 둔 안내 문장", rise(4)))
o.append(caption(790, "첫 요청만 늘 시간 초과라면 모델을 메모리에 올리는 시간이에요. 띄울 때 한 번 미리 불러 둬요.", 4))
d.save("chain", o, "앞 장의 길을 그림으로 옮겼어요. 대비책은 첫 길이 막히면 정해 둔 다음 길로 가는 거예요. 마지막 길을 모델로 두면 모델이 모두 막혔을 때 결국 오류가 나요. 그래서 마지막은 모델이 아닌 정해 둔 문장으로 둬서 손님이 오류 화면을 보지 않게 해요. 실무에서는 첫 길이 클라우드의 큰 모델, 다음이 다른 회사 모델이나 로컬 모델이에요. 모델마다 답의 질이 다르니, 어느 길이 답했는지 꼭 기록해요. 첫 요청만 시간 초과가 잦다면 모델을 메모리에 올리는 시간 때문이에요. 서비스를 띄울 때 한 번 미리 불러 두거나, 첫 요청만 시간을 넉넉히 줘요.")

o = d.page("lc_fallback", "3. 대비책", "LangChain은 with_fallbacks() 한 줄로 다음 모델에 넘겨요")
c = Code(96, 200, 1728, src("fallback_lc.py"), title="fallback_lc.py", lang="py", fs=24, sid="lc_fallback")
o.append(c.html())
o.append(c.mark(1, c.find("with_fallbacks"), "main.with_fallbacks([backup])", SET))
o.append(c.mark(2, c.find("response_metadata"), 'response.response_metadata["model"]', SET))
rows = [("cmd", "uv run fallback_lc.py")] + out_rows(O("174-04"), "ai")
ty = 200 + c.h + 40
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 26), title="터미널", sid="lc_fallback")
o.append(t.html())
o.append(t.mark(3, 1, M, SET))
o.append(caption(ty + t.h + 40, "큰 모델이 실패했다는 말은 따로 안 찍혀요. 모든 모델이 실패하면 정해 둔 문장 대신 오류가 나요.", 4))
d.save("lc_fallback", o, "LangChain에서는 모델에 with_fallbacks를 붙여요. LangChain과 LangGraph 1강의 init_chat_model로 큰 모델과 작은 모델을 만들고, 큰 모델에 작은 모델 목록을 붙였어요. 큰 모델이 실패하면 저절로 작은 모델로 넘어가요. 출력에는 큰 모델이 실패했다는 말이 없고, 답한 모델의 이름만 response_metadata에 남았어요. 그래서 이 값을 꼭 기록해야 나중에 어느 쪽 답이 문제였는지 찾을 수 있어요. 앞의 fallback.py와 다른 점이 둘 있어요. 따로 정하지 않으면 오류 종류를 가리지 않고 넘어가고, 모든 모델이 실패하면 정해 둔 문장 대신 오류가 나요. 그래서 손님에게 내보낼 때는 try로 감싸 정해 둔 문장을 돌려줘요. with_fallbacks를 붙인 모델은 create_agent나 체인에 그대로 넣어 써요. 시간 초과는 모델을 만들 때 timeout 옵션으로 정해요." + RUNN.replace("Ollama", "langchain 1.7.0, langchain-ollama 1.2.0, Ollama", 1))

# =====================================================================================================================
# part 4: 나눠 내보내기
# =====================================================================================================================
o = d.page("canary", "4. 나눠 내보내기", "새 판은 손님 일부에게만 먼저 줘요")
for k in range(100):
    r_, c_ = k // 20, k % 20
    o.append(f'<div{fade(1 if k >= 10 else 2)}{DELAY(k * 5)} style="position:absolute;left:{96 + c_ * 87}px;top:{230 + r_ * 87}px;width:75px;height:75px;border-radius:10px;'
             f'background:{V2 if k < 10 else "#C9CED8"};display:flex;align-items:center;justify-content:center"><p style="font-family:{MONO};font-size:26px;font-weight:700;color:{"#FFFFFF" if k < 10 else SUB}">{k}</p></div>')
o.append(tag(96, 712, "0~9칸 손님 10%가 v2", V2, 2, size=30, lead=False))
o.append(tag(966, 712, "나머지 90%는 v1 그대로", GRAY, 2, size=30, lead=False))
o.append(caption(810, "문제가 없으면 비율을 늘리고, 문제가 있으면 0으로 내려요. 광산의 카나리 새에서 온 이름이에요.", 3))
d.save("canary", o, "3강에서 v2가 평가를 통과했어요. 그래도 평가셋 열 개가 손님의 모든 리뷰를 대신하지는 못해요. 그래서 새 판을 모두에게 한 번에 주지 않고, 일부에게만 먼저 줘요. 손님을 0번부터 99번까지 백 칸에 나눠 넣고, 비율이 10이면 0번부터 9번 칸 손님만 새 판을 받아요. 문제가 없으면 비율을 25, 50, 100으로 늘리고, 문제가 있으면 0으로 내려요. 문제가 생겨도 손님 10%만 겪어요. 옛날 광부들이 위험한 공기를 먼저 알아채는 카나리 새를 데려갔던 데서 카나리 배포라는 이름이 왔어요. 이 그림의 10%는 설명하려고 정한 값이에요.", part=("p4", "나눠 내보내기"))

o = d.page("pick", "4. 나눠 내보내기", "zlib.crc32로 같은 손님은 늘 같은 칸에 넣어요")
c = Code(96, 200, 1728, src("canary.py", 22, 27), title="canary.py", lang="py", fs=24, sid="pick")
o.append(c.html())
o.append(c.mark(1, 2, "zlib.crc32(customer_id.encode()) % 100", SET))
o.append(c.tag(1, 1, "hash()는 실행마다 달라요", ERR))
o.append(c.mark(1, 3, "load_percent()", V2))
o.append(c.tag(1, 3, "canary.json을 다시 읽어요", V2))
L8 = O("174-08").split("\n")
ty = 200 + c.h + 40
for k, l in enumerate(L8):
    cid, _, b, v = l.split()[0], l.split()[1], int(l.split()[2]), l.split()[3]
    x, y = 96 + (k // 5) * 884, ty + (k % 5) * 64
    col = V2 if v == "v2" else V1
    o.append(f'<div{rise(2)}{DELAY(k * 50)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:60px;display:flex;flex-direction:row;align-items:center;gap:28px;border-top:2px solid {LINE}">'
             + p(f"width:160px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", e(cid))
             + p(f"width:160px;flex:none;font-family:{MONO};font-size:28px;color:{SUB}", e(f"칸 {b}"))
             + f'<div style="width:{b * 3}px;height:22px;border-radius:6px;background:{col}"></div>'
             + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{col}", e(v)) + '</div>')
o.append(caption(ty + 5 * 64 + 30, "50%일 때 칸이 50보다 작은 C-006~C-009가 v2를 받아요.", 3))
d.save("pick", o, "pick_version은 손님 번호를 숫자로 바꿔 0부터 99 중 한 칸에 넣어요. zlib.crc32는 같은 글자에 늘 같은 숫자를 줘요. 100으로 나눈 나머지가 칸 번호예요. load_percent는 canary.json에 적힌 비율을 요청마다 다시 읽어요. 칸 번호가 비율보다 작으면 새 판, 아니면 지금 판을 줘요. 파일이 없거나 깨지면 비율을 0으로 쳐서 모두 지금 판을 받아요. 파이썬의 hash는 실행할 때마다 값이 달라서 서버를 다시 켜면 손님이 다른 칸으로 가요. random으로 고르면 같은 손님이 요청마다 다른 판을 받아 답이 오락가락해요. 아래는 손님 열 명의 실제 칸 번호예요. 50%일 때 칸이 50보다 작은 C-006부터 C-009까지 넷이 v2를 받아요. 이 칸 번호는 tools/gen_slides_extra.py에서 같은 셈으로 찍은 값이에요.")

L5 = O("174-05").split("\n")
o = d.page("canary_out", "4. 나눠 내보내기", "기록 한 줄마다 prompt와 model을 남겨 판별로 셈해요")
rows = [("cmd", "uv run canary.py")] + out_rows("\n".join(L5), "json")
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널 · canary.json의 percent가 50", sid="canary_out")
o.append(t.html())
for i, (k, s_) in enumerate(t.rows):
    if '"prompt": "v2"' in s_:
        o.append(t.mark(1, i, '"prompt": "v2"', V2))
o.append(t.mark(2, len(t.rows) - 2, "v1: 손님 6명, 맞힘 6", V1))
o.append(t.mark(2, len(t.rows) - 1, "v2: 손님 4명, 맞힘 4", V2))
o.append(caption(200 + t.h + 40, "6명이 v1, 4명이 v2를 받았고 모두 맞혔어요.", 3))
d.save("canary_out", o, "canary.py는 손님 열 명이 리뷰를 하나씩 보낸다고 치고, 손님마다 판을 골라 분류해요. 줄마다 손님, 프롬프트 판, 모델, 맞았는지를 JSON 한 줄로 찍어요. 2강의 기록 한 줄에 prompt와 model 칸이 생긴 거예요. 마지막 두 줄은 판별로 모아 셈한 결과예요. v1을 받은 6명, v2를 받은 4명 모두 맞혔어요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 v1을 받은 C-003도 틀려서 v1이 6명 중 5명이었어요. 이 리뷰도 칭찬과 불만이 섞여 있어요. 이 수업은 평가셋 리뷰를 써서 정답이 있으니 correct를 셀 수 있어요. 실제 손님 요청에는 정답이 없어서 오류율, 2강의 검사 문제 수, 손님 신고, 사람이 고친 횟수를 판별로 비교해요." + RUNN)

L6 = O("174-06").split("\n")
o = d.page("rollback", "4. 나눠 내보내기", "비율을 0으로 바꾸면 모두 v1으로 돌아와요")
rows = [("cmd", "uv run canary.py")] + out_rows("\n".join(L6), "json")
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널 · canary.json의 percent가 0", sid="rollback")
o.append(t.html())
for i, (k, s_) in enumerate(t.rows):
    if '"correct": false' in s_:
        o.append(t.mark(1, i, '"correct": false', ERR))
        o.append(t.mark(1, i, s_[s_.index('"customer"'):s_.index('"customer"') + 19], ERR, alpha=0.2))
o.append(t.mark(2, len(t.rows) - 2, "v1: 손님 10명, 맞힘 8", V1))
o.append(t.mark(2, len(t.rows) - 1, "v2: 손님 0명, 맞힘 0", V2))
o.append(caption(200 + t.h + 40, "C-008, C-009는 v2일 때 맞고 v1일 때 틀렸어요. 3강 평가에서 본 섞인 리뷰예요.", 3))
d.save("rollback", o, "문제가 생겼다고 가정하고 canary.json의 percent를 0으로 바꿨어요. 칸 번호가 0보다 작은 손님은 없으니 모두 v1을 받아요. 숫자 하나로 열 명 모두 옛 판으로 돌아왔어요. 요청마다 다시 읽는 값이라, 서버를 켜 둔 채 바꿔도 다음 요청부터 옛 판이 나가요. README의 watch_canary.py로 그 장면을 봐요. 서버가 여러 대면 이 값을 모든 서버가 함께 읽는 DB나 설정 서비스에 둬요. 재미있는 건 C-008과 C-009예요. v2일 때는 맞혔는데 v1으로 돌아오니 틀렸어요. 둘 다 칭찬과 불만이 섞인 리뷰예요. 3강 평가에서 본 v1과 v2의 차이가 실제 손님 요청에서도 나온 거예요. 이번 되돌리기는 연습이고, 실제로는 v2가 더 나았으니 비율을 늘렸을 거예요." + RUNN)

o = d.page("compare", "4. 나눠 내보내기", "정답이 없는 실제 요청은 이런 숫자를 판별로 비교해요")
CP = [["오류율", "status가 error인 비율", "2강"], ["검사 문제 수", "check()가 낸 problems", "2강"], ["손님 신고", "엉뚱한 답이라는 문의 수", "운영"],
      ["사람이 고친 횟수", "직원이 답을 고쳐 보낸 수", "운영"], ["비용과 시간", "토큰 수, 가운데 응답 시간", "1강, 2강"]]
o.append(table(96, 220, 1728, [("숫자", 460), ("어디서 셈해요", 860), ("배운 곳", 408)], CP, fs=32, rowh=110,
               colors={(r, 0): V2 for r in range(5)}, attrs=STAGGER(1, 80)))
o.append(caption(220 + table_h(CP, 110) + 40, "v2 쪽 숫자가 나빠지면 비율을 0으로, 같거나 좋으면 비율을 늘려요.", 2))
d.save("compare", o, "수업에서는 정답이 있는 리뷰라서 맞힌 수를 셀 수 있었어요. 실제 손님 요청에는 정답이 없어요. 그래서 기록에 남은 다른 숫자를 판별로 나눠 비교해요. 오류율과 검사에서 나온 문제 수는 2강 기록에 있어요. 엉뚱한 답이라는 손님 문의와 직원이 답을 고쳐 보낸 횟수도 판별로 세요. 1강의 토큰 수와 2강의 응답 시간도 판마다 비교해요. 새 판이 더 길게 답해서 비용이 늘 수도 있으니까요. v2 쪽 숫자가 나빠지면 비율을 0으로 내리고, 같거나 좋으면 비율을 늘려요. 표본이 적을 때 차이를 믿어도 되는지 따지는 통계는 이 강의에서 다루지 않아요.")

# =====================================================================================================================
# part 5: 6과목 정리
# =====================================================================================================================
o = d.page("subject", "5. LLM 운영 정리", "다섯 강의가 요청 하나의 길 위에 다 있어요")
o.append(nbox(96, 240, 300, 170, "손님 요청", Q, order=1, fs=32, mono=False))
STOPS = [("4강 가드레일", "가리기, 권한 확인", OK, 444, 240), ("5강 버전과 배포", "판 고르기, 대비책", SET, 920, 240), ("1강 비용과 토큰", "토큰, 캐시, 모델 고르기", TOK, 1396, 240),
         ("2강 추적과 로그", "구간, 기록 한 줄", TIME, 920, 610), ("3강 평가를 자동으로", "PR마다 점수", ERR, 1396, 610)]
for k, (h, s_, col, x, y) in enumerate(STOPS):
    o.append(nbox(x, y, 428, 170, h, col, s_, order=2 + (k >= 3), fs=32, mono=False, attrs=DELAY(k * 90)))
o.append(arrow(404, 325, 436, 325, Q, 2, 4, 12))
o.append(arrow(880, 325, 912, 325, OK, 2, 4, 12))
o.append(arrow(1356, 325, 1388, 325, SET, 2, 4, 12))
o.append(arrow(1134, 418, 1134, 602, TIME, 3, 4, 12))
o.append(label(1134, 508, "요청마다 남기고", TIME, 3, size=26, mono=False))
o.append(arrow(1356, 695, 1388, 695, TIME, 3, 4, 12))
o.append(caption(860, "기록에서 찾은 문제는 평가셋으로, 평가를 통과한 판만 일부 손님부터 내보내요.", 4))
d.save("subject", o, "LLM 운영 과목 다섯 강의를 요청 하나의 길 위에 놓았어요. 손님 요청이 들어오면 4강의 가드레일이 개인정보를 가리고, 도구를 부를 때 서버가 권한을 확인해요. 5강에서 만든 대로 손님에게 맞는 판을 고르고, 막히면 대비책으로 넘겨요. 모델을 부를 때마다 1강처럼 토큰과 비용이 들고, 캐시와 모델 고르기로 줄여요. 요청 하나하나는 2강처럼 구간과 기록 한 줄로 남아요. 기록에서 찾은 이상한 요청은 3강의 평가셋으로 옮기고, 프롬프트를 고칠 때마다 PR에서 점수를 재요. 평가를 통과한 판만 5강처럼 일부 손님부터 내보내요. 이렇게 한 바퀴가 돌아요.", part=("p5", "LLM 운영 정리"))

o = d.page("checklist", "5. LLM 운영 정리", "서비스를 내보내기 전에 이 일곱 가지를 확인해요")
CL = [["호출마다 토큰과 시간을 남기나요", "1강"], ["한 달 예산과 사용 한도를 걸었나요", "1강"], ["요청마다 기록 한 줄과 추적 번호가 있나요", "2강"],
      ["기록에 손님 글과 키가 없나요", "2강, 4강"], ["프롬프트를 바꾸면 평가가 저절로 도나요", "3강"], ["중요한 값은 서버가 정하나요", "4강"], ["판이 고정돼 있고 되돌릴 숫자가 있나요", "5강"]]
o.append(table(96, 210, 1728, [("확인할 것", 1400), ("강의", 328)], CL, fs=32, rowh=92, colors={(r, 1): SET for r in range(7)}, attrs=STAGGER(1, 70)))
d.save("checklist", o, "서비스를 손님에게 내보내기 전에 확인할 일곱 가지예요. 호출마다 토큰과 시간을 남기고, 한 달 예산을 어림해 콘솔과 코드에 한도를 걸어요. 요청마다 기록 한 줄과 추적 번호를 남기되, 손님 글과 키는 남기지 않아요. 프롬프트를 바꾸는 PR에서는 평가가 저절로 돌아요. 손님 번호와 권한처럼 중요한 값은 모델이 아니라 서버가 정해요. 모델과 프롬프트의 판이 고정돼 있고, 문제가 생기면 되돌릴 숫자가 있어요. 오른쪽 칸은 각각을 배운 강의예요. 앞 과목에서 만든 RAG나 에이전트 하나를 골라, 이 일곱 줄을 하나씩 채워 보는 것이 이 과목의 과제예요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["멈춤: 이름은 같은데 모델 파일이 달라요.", "MODEL_ID가 내 컴퓨터 값이 아니에요", "ollama list의 ID, 새로 받았으면 3강 평가부터"],
           ["대비책이 아니라 프로그램이 멈춰요", "except에 그 오류 종류가 없어요", "오류 이름을 넣어요. Exception으로 다 받지 않아요"],
           ["첫 요청만 늘 시간 초과예요", "모델을 메모리에 올리는 시간이에요", "띄울 때 미리 불러 두거나 첫 요청만 넉넉히"],
           ["같은 손님이 요청마다 다른 판이에요", "random이나 hash()로 골랐어요", "zlib.crc32()처럼 늘 같은 값을 주는 함수"],
           ["되돌렸는데 일부 손님이 아직 새 판이에요", "비율을 한 번만 읽거나 서버마다 따로 둬요", "한곳에 두고 요청마다 읽어요. 기록의 prompt로 확인"]],
          "오늘 만날 수 있는 증상이에요. 첫 줄은 check_pins.py가 찍는 실제 문장이에요. 수강생 컴퓨터에서 처음 돌리면 이 문장이 나올 수 있다고 미리 말해 둬요. 마지막 줄은 서버가 여러 대일 때 생기는 일이라, 기록의 prompt 값을 판별로 세어 확인해요.",
          cols=(("메시지·증상", 560), ("원인", 540), ("해결", 628)), fs=26, rowh=126)
d.recap([("판을 한곳에 모아요", "config.py", 'MODEL_ID = "7d17a4cf14ec"', SET),
         ("띄우기 전에 확인해요", "check_pins.py", "model.digest[:12] != MODEL_ID → exit 1", OK),
         ("느리면 넘겨요", "timeout", "ollama.Client(timeout=0.5)", TIME),
         ("막히면 다음 길로", "fallback", "except (ResponseError, TransportError, ConnectionError)", ERR),
         ("LangChain에서", "with_fallbacks", "main.with_fallbacks([backup])", A),
         ("일부에게 먼저", "crc32", "zlib.crc32(id.encode()) % 100 < 비율", V2)],
        "앞 과목에서 만든 RAG나 에이전트 하나를 골라, 내보내기 전에 확인할 일곱 줄을 채워 봐요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 서비스가 쓰는 판은 config.py에 모으고, 띄우기 전에 check_pins.py로 모델 파일을 확인해요. 모델이 느리거나 없으면 timeout과 except로 다음 길로 넘기고, 마지막은 정해 둔 문장이에요. LangChain에서는 with_fallbacks 한 줄이에요. 새 판은 crc32로 손님을 칸에 묶어 일부에게 먼저 내보내고, 문제가 있으면 비율을 0으로 내려요. 이것으로 LLM 운영 과목이 끝나요. 앞 과목에서 만든 서비스 하나를 골라 20쪽의 일곱 줄을 채워 봐요. 비어 있는 줄이 있으면 오른쪽에 적힌 강의로 돌아가요.", head="과제")
d.cheatsheet("버전과 배포 코드와 낱말",
             ("코드", SET, [("ollama list", "설치된 모델과 ID"), ("model.digest[:12]", "파이썬에서 ID 읽기"), ("Client(timeout=초)", "그 시간까지만 기다려요"),
                          ("with_fallbacks([…])", "LangChain 대비책"), ("response_metadata", "실제로 답한 모델"), ("zlib.crc32()", "늘 같은 숫자, 손님 칸")]),
             ("낱말", V2, [("판 (version)", "결과를 바꾸는 것마다 있어요"), ("이름과 ID", "이름표와 파일 내용 값"), ("대비책 (fallback)", "막히면 정해 둔 다음 길"),
                         ("정해 둔 문장", "마지막 길, 오류 화면 대신"), ("카나리 배포", "새 판을 일부에게 먼저"), ("되돌리기", "비율을 0으로")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 배운 낱말이에요. 블루그린 배포, 기능 플래그 서비스, A/B 실험 통계는 이 강의에서 다루지 않았어요.", kw=(380, 300))

PARTS = [("Lightbulb", Q, "들어가기", "same_name", "big"), ("Lock", SET, "판 고정", "config", "check_out"), ("Link", ERR, "대비책", "fallback_code", "lc_fallback"),
         ("Activity", V2, "나눠 내보내기", "canary", "compare"), ("Star", OK, "LLM 운영 정리", "subject", "checklist")]
WANT = ["cover", "toc", "same_name", "four", "big", "config", "ollama_list", "check_code", "check_out", "fallback_code", "fallback_out", "chain", "lc_fallback",
        "canary", "pick", "canary_out", "rollback", "compare", "subject", "checklist", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 이름은 같은데 파일이 다른 모델에서 시작해, 바뀔 수 있는 네 가지와 큰 그림을 봐요. 2파트는 config.py에 판을 모으고 띄우기 전에 확인해요. 3파트는 없는 모델과 시간 초과에 대비하고, 4파트는 새 판을 일부에게 먼저 내보내고 되돌려요. 5파트는 LLM 운영 다섯 강의를 한 그림과 확인 목록으로 모아요.")
