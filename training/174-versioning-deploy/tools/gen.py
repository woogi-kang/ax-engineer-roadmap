"""Generates every slide of "버전과 배포" (LLM 운영 5강) and slides/deck.json.

Story: the answers were fine yesterday and are off today; the first question is what changed. Part 1 opens with a new
server whose model has the same name and a different ID, lists the four things that change results, and draws the big
picture. Part 2 pins the versions in config.py, reads the ID from ollama list and checks it before the deploy
(check_pins.py, exit 0 and 1). Part 3 falls back: a missing model, a timeout, a fixed sentence, and LangChain's
with_fallbacks(). Part 4 sends the new prompt to some customers (crc32 numbers 0~99), compares the versions in the log
and rolls back with one number. Part 5 puts the five lessons of LLM 운영 on one picture and one checklist.

Real output: tools/gen_responses.py (README answers, 174-01..06) and tools/gen_slides_extra.py (174-07 ollama list,
174-08 the crc32 number of each customer; no model call), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain
1.7.0 and langchain-ollama 1.2.0 on 2027-01-02. 174-02 (the IDs match) was saved on 2026-12-21 on the machine whose model
file is 7d17a4cf14ec; the model of 2027-01-02 came from the Ollama library and is 0edcdef34593, so 174-01 stops.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, config.py, or one diagram (the fallback chain, the 100 numbers)
2. labels sit on the thing (pen marks on the ID, the crc32 numbers, the false rows)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on every slide of LLM 운영 1~5: request and question orange (OR), model answer teal (TEAL), tokens
   blue (BL), time purple (PUR), pass and exit 0 green (GR), failures and exit 1 red (RED), versions, IDs and settings
   magenta (MAG); the stable prompt v1 is slate and the new prompt v2 magenta
5. a comparison changes one thing (the same check with another ID, the same customers at 50% and at 0%)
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
RUNN = " 강의에 나오는 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 모델 ID와 걸린 시간은 컴퓨터마다 달라요."
CONF, INST = (re.search(rf"{w}: \S+ (\w+)", O("174-01")).group(1) for w in ("설정", "설치"))  # the two IDs of the run that stops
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
d.cover(["버전과", "배포"], ["모델과 프롬프트의 버전을 적어 두고,", "일부 고객에게 먼저 배포해요"], art,
        "3강에서 평가를 통과한 새 프롬프트도 실제 고객의 리뷰에서는 틀릴 수 있어요. 오늘은 모델과 프롬프트의 버전을 파일 하나에 적고, 평가한 모델 파일이 맞는지 배포 전에 확인해요. 모델이 답하지 못할 때 대신 답할 방법도 만들어요. 새 프롬프트는 일부 고객에게 먼저 써요. 오른쪽 사각형 백 개는 고객을 나눈 번호이고, 분홍색 번호를 받은 고객만 새 프롬프트를 써요. 문제가 생기면 50을 0으로 바꿔 서버를 켜 둔 채 되돌려요. LLM 운영 과목의 마지막 강의라서, 끝에는 다섯 강의에서 만든 것을 함께 정리해요.")

# =====================================================================================================================
# part 1: 바뀐 것 찾기
# =====================================================================================================================
o = d.page("same_name", "1. 바뀐 것 찾기", "이름은 같은데 모델 파일이 달라요")
rows = [("cmd", "uv run check_pins.py")] + term_rows(O("174-01"))
t = Term(96, 200, 1728, rows, fs=40, title="터미널 · 새로 늘린 서버", sid="same_name", tid="pinterm")
o.append(t.html())
o.append(t.mark(1, 1, M, SET, alpha=0.2))
o.append(t.mark(1, 2, M, SET, alpha=0.2))
o.append(t.box(2, 1, CONF, ERR))
o.append(t.box(2, 2, INST, ERR))
o.append(t.box(3, 3, t.rows[3][1], ERR))
o.append(shake(3, "pinterm"))
cy_ = 200 + t.h + 60
for k, n in enumerate(("모델 파일?", "프롬프트?", "설정 값?", "라이브러리?")):
    o.append(chip(96 + k * 330, cy_, n, GRAY, rise(4) + DELAY(k * 80), fs=32, mono=False))
o.append(caption(cy_ + 110, "코드는 그대로인데 답이 달라졌다면 이 네 가지 가운데 무엇이 바뀌었는지 확인해요.", 4))
d.save("same_name", o, "리뷰를 분류하는 서버를 한 대 늘렸는데, 새 서버에서만 답이 조금 다르다고 해 볼게요. 코드와 프롬프트는 같아요. 배포 전에 모델을 확인하는 프로그램을 실행했더니 이런 결과가 나왔어요. 설정에 적힌 이름과 설치된 이름은 똑같은데 오른쪽의 ID가 달라요. ID는 모델 파일의 내용으로 만든 값이라서, 다르면 다른 파일이에요. 평가는 설정에 적힌 파일로 했으니, 새 서버는 평가하지 않은 모델로 답하고 있었던 거예요. 프로그램은 여기에서 멈추고 종료 코드 1로 끝났어요. 이 두 ID는 모두 실제 컴퓨터에서 나온 값이에요. 이름이 같아도 받은 곳에 따라 파일이 달라요." + RUNN, part=("p1", "바뀐 것 찾기"))

o = d.page("four", "1. 바뀐 것 찾기", "답을 바꾸는 네 가지와 버전을 적는 곳")
FT = [["모델", "config.py의 이름과 ID", "model"], ["프롬프트", "prompts/의 파일 이름", "prompt"], ["설정 값", "코드의 options", "temperature"], ["라이브러리", "uv.lock", "배포한 커밋"]]
o.append(table(96, 220, 1728, [("바뀌는 것", 420), ("버전을 적는 곳", 760), ("기록에 남기는 값", 548)], FT, fs=34, rowh=120, mono_cols=(2,),
               colors={(r, 2): SET for r in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(220 + table_h(FT, 120) + 50, "하나라도 바꾸면 3강의 평가를 다시 실행해요. RAG는 문서와 임베딩 모델의 버전도 적어요.", 2))
d.save("four", o, "같은 리뷰를 보냈는데 답이 달라졌다면 네 가지를 확인해요. 모델 파일, 프롬프트, temperature 같은 설정 값, 그리고 라이브러리예요. 각각 버전을 적는 곳을 정해 두면 무엇이 바뀌었는지 Git 기록에서 찾을 수 있어요. 오른쪽 열은 요청마다 로그에 남길 값이에요. 2강에서 만든 기록에 model과 prompt를 함께 적으면, 이상한 답이 어느 버전에서 나왔는지 바로 나눠 볼 수 있어요. 네 가지를 한꺼번에 바꾸면 원인을 찾기 어려우니 하나씩 바꾸고 평가해요. RAG를 쓴다면 문서와 임베딩 모델도 답을 바꿔요.")

o = d.page("big", "1. 바뀐 것 찾기", "버전을 확인하고, 일부에게 먼저 쓰고, 실패에 대비해요")
NODES = [("config.py", "모델 ID, 프롬프트 버전", SET, 96), ("check_pins.py", "배포 전에 확인", OK, 536), ("서비스", "요청마다", A, 976), ("기록", "prompt, model", TIME, 1416)]
for k, (h, s_, col, x) in enumerate(NODES):
    o.append(nbox(x, 240, 400, 170, h, col, s_, order=1 + k, fs=32, mono=k < 2))
    if k < 3:
        o.append(arrow(x + 406, 325, x + 434, 325, col, 2 + k, 4, 12))
SUBS = [("pick_version", "고객마다 버전 정하기", V2, 676, "4파트"), ("ask_with_fallback", "실패하면 다음 모델로", ERR, 1216, "3파트")]
for k, (h, s_, col, x, part_) in enumerate(SUBS):
    o.append(nbox(x, 570, 460, 160, h, col, s_, order=5, fs=30, attrs=DELAY(k * 100)))
    o.append(p(f"position:absolute;left:{x}px;top:742px;width:460px;text-align:center;font-size:26px;font-weight:700;color:{GRAY}", part_, fade(5)))
o.append(arrow(1176, 418, 906, 560, A, 5, 4, 14))
o.append(arrow(1176, 418, 1446, 560, A, 5, 4, 14))
o.append(label(296, 442, "2파트", GRAY, 1, size=26, mono=False))
o.append(label(736, 442, "2파트", GRAY, 2, size=26, mono=False))
o.append(caption(860, "canary.json의 숫자를 0으로 바꾸면 서버를 켜 둔 채 되돌아가요.", 6))
d.save("big", o, "오늘 만들 것을 요청이 지나가는 순서로 놓았어요. 배포하기 전에 check_pins.py가 config.py에 적힌 모델과 설치된 모델을 비교해요. 요청이 오면 pick_version이 고객마다 쓸 프롬프트 버전을 정해요. ask_with_fallback은 모델이 답하지 못할 때 다음 모델로 넘기고, 모두 실패하면 미리 정해 둔 문장으로 답해요. 마지막에는 어느 버전과 모델이 답했는지 기록해요. 새 버전을 쓰는 고객의 비율은 canary.json에 적고 요청마다 다시 읽어요. 그래서 문제가 생겼을 때 배포를 다시 하지 않아도 되돌릴 수 있어요.")

# =====================================================================================================================
# part 2: 버전 고정하기
# =====================================================================================================================
o = d.page("config", "2. 버전 고정하기", "서비스가 쓰는 버전을 config.py에 모아요")
c = Code(96, 200, 1728, src("config.py"), title="config.py", lang="py", fs=35, sid="config")
o.append(c.html())
o.append(c.lsp(1, 1, 3))
o.append(c.tag(1, 2, "ollama list에서 확인", SET))
o.append(c.lsp(2, 5, 2))
o.append(c.tag(2, 6, "3강 평가를 통과한 버전", V2))
o.append(lspot_off(3))
c2 = Code(96, 200 + c.h + 30, 1728, src("canary.json"), title="canary.json", lang="json", fs=35, sid="config")
o.append(f'<div{rise(3)}>' + c2.html() + '</div>')
o.append(c2.mark(4, 0, "50", V2))
o.append(c2.tag(4, 0, "새 버전을 쓸 고객의 비율", V2))
o.append(why("버전이 여러 파일에 흩어져 있으면 무엇이 바뀌었는지 찾기 어려워요", 4))
d.save("config", o, "위의 config.py에는 평가를 마친 버전을 적어요. MODEL은 모델 이름이고 MODEL_ID는 평가할 때 쓴 파일의 ID예요. BACKUP_MODEL은 큰 모델이 답하지 못할 때 쓸 모델이에요. 실습 컴퓨터에는 모델이 하나뿐이라 같은 이름을 적었어요. STABLE_PROMPT는 지금 모든 고객에게 쓰는 v1, CANARY_PROMPT는 일부에게 먼저 써 볼 v2예요. 버전을 바꿀 때는 이 파일을 고친 PR을 올리고, 3강의 평가를 통과한 다음 병합해요. 비율은 아래의 canary.json에 따로 적었어요. config.py의 값은 프로그램을 켤 때 한 번만 읽기 때문에, 급하게 바꿀 숫자를 두기에는 알맞지 않아요. 고객이 열 명뿐이라 50을 적었고, 실제로는 5나 10에서 시작해요.", part=("p2", "버전 고정하기"))

L7 = [l for l in O("174-07").split("\n") if l.startswith("NAME") or l.startswith(M)]
o = d.page("ollama_list", "2. 버전 고정하기", "ollama list의 ID로 모델 파일을 구분해요")
rows = [("cmd", "ollama list")] + out_rows("\n".join(L7))
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 39), title="터미널", sid="ollama_list")
o.append(t.html())
o.append(t.mark(1, 2, M, A, alpha=0.25))
o.append(tag(t.xs(1, "NAME") + 28, t.y(1), "받을 때 적은 이름", lt(A), 1, 30))
o.append(t.box(2, 2, INST, lt(SET)))
by = 200 + t.h + 70
o.append(p(f"position:absolute;left:96px;top:{by}px;width:1728px;font-size:36px;line-height:1.5;color:{INK};word-break:keep-all",
           f'파일 내용이 조금만 달라도 <span style="color:{SET};font-weight:700">ID</span>가 달라져요. 이름은 다른 파일에도 똑같이 붙일 수 있어요.', rise(3)))
o.append(caption(by + 120, "클라우드 모델은 항상 최신 버전으로 연결되는 별명 대신, 버전이 정해진 이름을 적어요.", 4))
d.save("ollama_list", o, "ollama list를 실행하면 내려받은 모델의 이름과 ID가 나와요. ID는 파일의 내용으로 만든 값이에요. 그래서 버전을 고정할 때는 이름과 ID를 함께 적어요. Ollama 라이브러리에서 이 모델을 받았다면 화면의 ID와 같을 가능성이 높아요. 나중에 라이브러리의 파일이 바뀌면 이름은 그대로여도 ID가 달라져요. 클라우드 모델은 파일을 볼 수 없으니 모델 이름으로 버전을 정해요. 회사마다 규칙이 다르고, 별명을 쓰면 어느 날 다른 버전으로 연결될 수 있으니 문서에서 확인하세요. README에 Anthropic의 규칙을 적어 두었어요." + RUNN)

o = d.page("check_code", "2. 버전 고정하기", "설치된 모델의 ID가 다르면 종료 코드 1로 끝내요")
c = Code(96, 200, 1728, src("check_pins.py"), title="check_pins.py", lang="py", fs=23, sid="check_code")
o.append(c.html())
o.append(c.lsp(1, 6, 3))
o.append(c.mark(1, 8, "model.digest[:12]", SET))
o.append(c.tag(1, 8, "ollama list에 나오는 ID", SET))
o.append(c.lsp(2, 11, 3))
o.append(c.tag(2, 12, "모델이 없을 때", ERR))
o.append(c.lsp(3, 16, 3))
o.append(c.tag(3, 17, "이름은 같은데 파일이 다를 때", ERR))
o.append(lspot_off(4))
o.append(c.mark(4, 19, "확인: 평가했던 그 모델 파일이에요.", OK))
d.save("check_code", o, "check_pins.py는 배포하기 전에 실행해요. ollama.list가 설치된 모델 목록을 반환하고, digest의 앞 12글자가 ollama list에 나오는 ID예요. 설정한 이름의 모델이 없거나, 이름은 있는데 ID가 다르면 sys.exit(1)로 끝내요. 3강에서 평가가 실패했을 때와 같은 방법이에요. GitHub Actions나 배포 스크립트는 종료 코드가 0이 아니면 다음 단계로 넘어가지 않아요. 그래서 이 프로그램을 서비스를 켜는 명령보다 앞에 두면, 평가하지 않은 모델로 서비스가 시작되지 않아요.")

o = d.page("check_out", "2. 버전 고정하기", "ID가 같으면 0, 다르면 1로 끝나요")
for k, (cid, title_) in enumerate((("174-02", "설치된 모델의 ID가 같을 때"), ("174-01", "설치된 모델의 ID가 다를 때"))):
    rows = [("cmd", "uv run check_pins.py")] + term_rows(O(cid))
    y = 200 + k * 360
    t = Term(96, y, 1728, rows, fs=fit_fs(rows, 1728, 26), title="터미널 · " + title_, sid="check_out")
    o.append(f'<div{rise(1 + k)}>' + t.html() + '</div>')
    o.append(t.box(1 + k, len(t.rows) - 1, O(cid).split("\n")[-1], OK if k == 0 else ERR, pad=8, width=4))
    if k == 0:
        o.append(t.mark(1, 3, "확인: 평가했던 그 모델 파일이에요.", OK))
    else:
        o.append(t.mark(2, 3, t.rows[3][1], ERR))
o.append(caption(920, "새로 받은 모델로 3강의 평가를 통과한 다음에 MODEL_ID를 바꿔요.", 3))
d.save("check_out", o, "위는 평가한 컴퓨터에서 실행한 결과예요. 설정한 ID와 설치된 ID가 같아서 0으로 끝났어요. 아래는 Ollama 라이브러리에서 모델을 새로 받은 서버예요. 이름은 같은데 ID가 달라서 1로 끝났어요. 여러분의 컴퓨터에서도 처음에는 아래처럼 멈출 거예요. 이때 MODEL_ID부터 바꾸면 안 돼요. 3강의 평가를 내 모델로 실행해서 점수가 기준을 넘는지 확인하고, 통과하면 그 ID를 적어요. MODEL_ID는 이 파일로 평가했다는 기록이기 때문이에요. 위의 결과는 2026년 12월 21일, 아래는 2027년 1월 2일에 받았어요.")

# =====================================================================================================================
# part 3: 대비책
# =====================================================================================================================
o = d.page("fallback_code", "3. 대비책 만들기", "모델과 기다릴 시간을 적은 순서대로 시도해요")
c = Code(96, 200, 1728, src("fallback.py", 12, 23), title="fallback.py", lang="py", fs=26, sid="fallback_code")
o.append(c.html())
o.append(c.mark(1, 4, "ollama.Client(timeout=timeout)", TIME))
o.append(c.tag(1, 4, "정한 시간까지만 기다려요", TIME))
o.append(c.mark(2, 7, "return", OK))
o.append(c.tag(2, 7, "답을 받으면 바로 끝내요", OK))
o.append(c.mark(3, 8, "(ollama.ResponseError, httpx.TransportError, ConnectionError)", ERR))
o.append(c.tag(4, 11, "모두 실패하면 정해 둔 문장", Q))
o.append(why("모델이 답하지 못해도 고객에게 오류 화면을 보여 주지 않아요", 4))
d.save("fallback_code", o, "ask_with_fallback은 모델 이름과 기다릴 시간을 짝지은 목록을 받아서 차례로 시도해요. 답을 받으면 return으로 바로 끝내요. 반복문이 끝까지 실행됐다면 모든 모델이 실패한 것이니, 마지막 줄에서 미리 정해 둔 문장을 반환해요. except에는 오류 세 가지를 적었어요. ResponseError는 없는 모델처럼 서버가 오류로 답했을 때, TransportError는 시간을 넘겼거나 연결이 끊겼을 때, ConnectionError는 서버가 꺼져 있을 때 나요. Exception을 적어서 모든 오류를 처리하면 코드의 실수까지 모델 장애처럼 넘어가요. 그래서 예상한 오류만 적어요. 기다렸다가 같은 모델로 다시 보내는 방법은 LLM API와 프롬프팅 7강에서 다뤘어요.", part=("p3", "대비책 만들기"))

S3 = re.search(r"\], |, ([\d.]+초)\]", O("174-03")).group(1)  # how long the small model took
o = d.page("fallback_out", "3. 대비책 만들기", "없는 모델은 다음 모델로, 늦은 답은 안내 문장으로")
rows = [("cmd", "uv run fallback.py")] + term_rows(O("174-03"))
rows = flow(rows, 1728, 38, [f"[{M}, {S3}]", "[정해 둔 문장, 0.5초]"])
t = Term(96, 200, 1728, rows, fs=38, title="터미널", sid="fallback_out")
o.append(t.html())
o.append(t.mark(1, 2, "qwen3:14b 실패: ResponseError", ERR))
o.append(t.mark(2, 3, f"[{M}, {S3}]", A))
o.append(t.mark(3, None, "실패: ReadTimeout", ERR))
o.append(t.mark(4, None, "[정해 둔 문장, 0.5초]", Q))
o.append(caption(200 + t.h + 50, "다음 모델로 넘어간 횟수도 기록해요. 갑자기 늘면 첫 번째 모델에 문제가 생긴 거예요.", 4))
d.save("fallback_out", o, "위의 실행에서는 내려받지 않은 qwen3:14b를 첫 번째로 적었어요. 모델이 없어서 바로 실패했고, 다음에 적은 작은 모델이 8초 만에 답했어요. 실제 서비스라면 첫 번째가 클라우드의 큰 모델이고, 장애가 났을 때 다른 회사의 모델이나 로컬 모델로 넘기는 상황이에요. 아래에서는 기다릴 시간을 0.5초로 줄였어요. 답 전체가 완성되어야 받을 수 있어서 시간 안에 끝나지 않았고, 정해 둔 문장이 나왔어요. 고객은 오류 대신 잠시 뒤 다시 물어봐 달라는 안내를 봐요. 작은 모델은 한 문장만 써 달라고 했는데 인사말이라는 설명까지 붙였어요. 모델이 바뀌면 답의 품질도 달라지니 어느 모델이 답했는지 함께 기록해요." + RUNN)

o = d.page("chain", "3. 대비책 만들기", "마지막에는 모델 없이도 답할 문장을 둬요")
CH_ = [("큰 모델", "qwen3:14b · 60초", "없는 모델, 404", ERR), ("작은 모델", f"{M} · 60초", f"{S3} 만에 답", A), ("정해 둔 문장", "LAST_REPLY", "바로 답해요", Q)]
for k, (h, s_, res, col) in enumerate(CH_):
    x = 96 + k * 600
    o.append(nbox(x, 270, 520, 210, h, col, s_, order=1 + k, fs=36, mono=False))
    o.append(p(f"position:absolute;left:{x}px;top:504px;width:520px;text-align:center;font-size:34px;font-weight:700;color:{col}", e(res), fade(1 + k)))
    if k < 2:
        o.append(arrow(x + 528, 375, x + 592, 375, ERR, 2 + k, 5, 16))
        o.append(label(x + 560, 335, "실패", ERR, 2 + k, size=24, mono=False))
o.append(p(f"position:absolute;left:96px;top:660px;width:1728px;font-size:36px;line-height:1.5;color:{INK};word-break:keep-all",
           "예: 클라우드의 큰 모델 → 다른 회사 모델이나 로컬 모델 → 안내 문장", rise(4)))
o.append(caption(790, "기다리는 시간은 더해져요. 고객이 기다릴 수 있는 시간 안에서 모델마다 나눠요.", 4))
d.save("chain", o, "모델을 여러 개 적어도 같은 서버에 있으면 함께 멈춰요. 실습에서도 Ollama가 꺼진 것처럼 실행하면 두 모델이 모두 실패해요. 그래서 마지막에는 모델이 필요 없는 문장을 둬요. 기다리는 시간도 계산해요. 첫 번째 모델을 60초, 두 번째 모델을 60초 기다리면 고객은 최대 2분을 기다려요. 고객이 화면 앞에 있다면 전체 시간을 먼저 정하고 모델마다 나눠요. 대신 답할 모델도 3강의 평가를 거쳐야 해요. 장애가 난 날 처음 써 보는 모델이라면 무엇을 틀리는지 알 수 없어요. 첫 요청만 시간을 넘긴다면 모델을 메모리에 올리는 시간 때문이니, 서비스를 시작할 때 한 번 미리 호출해요.")

o = d.page("lc_fallback", "3. 대비책 만들기", "LangChain에서는 with_fallbacks()로 다음 모델을 정해요")
c = Code(96, 200, 1728, src("fallback_lc.py"), title="fallback_lc.py", lang="py", fs=24, sid="lc_fallback")
o.append(c.html())
o.append(c.mark(1, c.find("with_fallbacks"), "main.with_fallbacks([backup])", SET))
o.append(c.mark(2, c.find("response_metadata"), 'response.response_metadata["model"]', SET))
rows = flow([("cmd", "uv run fallback_lc.py")] + out_rows(O("174-04"), "ai"), 1728, 26, [M])
ty = 200 + c.h + 40
t = Term(96, ty, 1728, rows, fs=26, title="터미널", sid="lc_fallback")
o.append(t.html())
o.append(t.mark(3, 1, M, SET))
o.append(caption(ty + t.h + 40, "큰 모델이 실패했다는 기록은 나오지 않아요. 모두 실패하면 예외가 나니 안내 문장은 직접 반환해요.", 4))
d.save("lc_fallback", o, "LangChain과 LangGraph 과목에서 쓴 init_chat_model로 모델 두 개를 만들고, 큰 모델에 with_fallbacks로 작은 모델을 연결했어요. 큰 모델이 실패하면 작은 모델이 답해요. 출력에는 실패했다는 말이 없고, 답한 모델의 이름이 response_metadata에 남아요. 이 이름을 기록하지 않으면 며칠 동안 작은 모델이 답하고 있어도 모르고 지나가요. 앞에서 직접 만든 코드와 다른 점이 두 가지 있어요. 따로 정하지 않으면 어떤 오류가 나더라도 다음 모델로 넘어가고, 모든 모델이 실패하면 예외가 그대로 나요. 그래서 invoke를 try로 감싸고 except에서 안내 문장을 반환해요.")

# =====================================================================================================================
# part 4: 일부에게 먼저 배포하기
# =====================================================================================================================
o = d.page("canary", "4. 일부에게 먼저 배포하기", "새 버전은 고객의 일부가 먼저 써요")
for k in range(100):
    r_, c_ = k // 20, k % 20
    o.append(f'<div{fade(1 if k >= 10 else 2)}{DELAY(k * 5)} style="position:absolute;left:{96 + c_ * 87}px;top:{230 + r_ * 87}px;width:75px;height:75px;border-radius:10px;'
             f'background:{V2 if k < 10 else "#C9CED8"};display:flex;align-items:center;justify-content:center"><p style="font-family:{MONO};font-size:26px;font-weight:700;color:{"#FFFFFF" if k < 10 else SUB}">{k}</p></div>')
o.append(tag(96, 712, "0~9번, 고객 10%는 v2", V2, 2, size=30, lead=False))
o.append(tag(966, 712, "10~99번, 나머지는 v1", GRAY, 2, size=30, lead=False))
o.append(caption(810, "문제가 없으면 비율을 늘리고, 있으면 0으로 바꿔요. 이 방법을 카나리 배포라고 해요.", 3))
d.save("canary", o, "v2는 3강 평가에서 리뷰 열 개 가운데 아홉 개를 맞혀 통과했어요. 하지만 v1이 맞히던 주문하고 일주일을 기다렸어요라는 리뷰를 틀렸어요. 평가셋에 없는 리뷰에서는 무엇을 더 틀릴지 몰라요. 그래서 고객에게 0번부터 99번까지 번호를 정해 주고, 앞 번호의 고객만 새 버전을 써요. 비율이 10이면 0번부터 9번까지예요. 문제가 있어도 나머지 고객은 겪지 않고, 같은 시간에 v1을 쓴 고객과 비교할 수도 있어요. 광산에서 위험한 공기를 먼저 알아채려고 카나리라는 새를 데려간 데서 이름이 나왔어요. 그림의 10%는 설명하려고 정한 값이에요.", part=("p4", "일부에게 먼저 배포하기"))

o = d.page("pick", "4. 일부에게 먼저 배포하기", "같은 고객은 항상 같은 번호를 받아요")
c = Code(96, 200, 1728, src("canary.py", 22, 27), title="canary.py", lang="py", fs=24, sid="pick")
o.append(c.html())
o.append(c.mark(1, 2, "zlib.crc32(customer_id.encode()) % 100", SET))
o.append(c.tag(1, 1, "hash()는 실행할 때마다 달라져요", ERR))
o.append(c.mark(1, 3, "load_percent()", V2))
o.append(c.tag(1, 3, "canary.json을 다시 읽기", V2))
L8 = O("174-08").split("\n")
ty = 200 + c.h + 40
for k, l in enumerate(L8):
    cid, _, b, v = l.split()[0], l.split()[1], int(l.split()[2]), l.split()[3]
    x, y = 96 + (k // 5) * 884, ty + (k % 5) * 64
    col = V2 if v == "v2" else V1
    o.append(f'<div{rise(2)}{DELAY(k * 50)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:60px;display:flex;flex-direction:row;align-items:center;gap:28px;border-top:2px solid {LINE}">'
             + p(f"width:160px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", e(cid))
             + p(f"width:160px;flex:none;font-family:{MONO};font-size:28px;color:{SUB}", e(f"번호 {b}"))
             + f'<div style="width:{b * 3}px;height:22px;border-radius:6px;background:{col}"></div>'
             + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{col}", e(v)) + '</div>')
o.append(caption(ty + 5 * 64 + 30, "비율이 50이면 번호가 50보다 작은 C-006~C-009가 v2를 써요.", 3))
d.save("pick", o, "pick_version은 고객 ID를 0부터 99까지의 번호로 바꿔요. zlib.crc32는 같은 글자에 항상 같은 숫자를 반환하고, 그 숫자를 100으로 나눈 나머지를 번호로 써요. 번호가 비율보다 작으면 새 버전이에요. 요청마다 무작위로 정하면 같은 고객의 리뷰가 어떤 때는 v1, 어떤 때는 v2로 분류돼요. 파이썬의 hash도 프로그램을 다시 켜면 값이 달라져서 쓰지 않아요. 아래는 고객 열 명의 실제 번호예요. 네 명이 50보다 작아요. 비율을 50에서 70으로 늘려도 이 네 명은 계속 새 버전을 쓰고, 새로 들어오는 고객만 늘어나요. 고객 수가 적으면 네 명처럼 비율과 정확히 맞지 않을 수 있어요.")

L5 = O("174-05").split("\n")
o = d.page("canary_out", "4. 일부에게 먼저 배포하기", "기록의 prompt 값으로 버전마다 맞힌 수를 세요")
rows = [("cmd", "uv run canary.py")] + out_rows("\n".join(L5), "json")
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널 · canary.json의 percent가 50", sid="canary_out")
o.append(t.html())
for i, (k, s_) in enumerate(t.rows):
    if '"prompt": "v2"' in s_:
        o.append(t.mark(1, i, '"prompt": "v2"', V2))
    if '"correct": false' in s_:
        o.append(t.mark(1, i, '"correct": false', ERR))
o.append(t.mark(2, len(t.rows) - 2, L5[-2], V1))
o.append(t.mark(2, len(t.rows) - 1, L5[-1], V2))
o.append(caption(200 + t.h + 40, "v1은 여섯 개 가운데 다섯 개, v2는 네 개를 모두 맞혔어요. 열 명만으로는 차이를 정하기 일러요.", 3))
d.save("canary_out", o, "고객 열 명이 리뷰를 하나씩 보낸 상황이에요. 줄마다 고객, 프롬프트 버전, 모델, 맞혔는지를 JSON으로 남겼어요. 2강에서 만든 로그에 prompt가 추가된 모양이에요. 아래의 두 줄은 이 기록을 버전으로 나눠 센 결과예요. v1을 쓴 고객 여섯 명 가운데 C-003의 리뷰가 틀렸어요. 스프링노트는 튼튼한데 배송이 너무 느려요라는, 칭찬과 불만이 섞인 리뷰예요. v2는 네 개를 모두 맞혔지만 서로 다른 리뷰를 받았고 수도 적어요. 이 결과만 보고 v2가 낫다고 정하지는 않아요. 실제로는 며칠 동안 수백 건을 모아 비교해요." + RUNN)

L6 = O("174-06").split("\n")
o = d.page("rollback", "4. 일부에게 먼저 배포하기", "비율을 0으로 바꾸면 모두 v1로 돌아가요")
rows = [("cmd", "uv run canary.py")] + out_rows("\n".join(L6), "json")
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 28), title="터미널 · canary.json의 percent가 0", sid="rollback")
o.append(t.html())
for i, (k, s_) in enumerate(t.rows):
    if '"correct": false' in s_:
        o.append(t.mark(1, i, '"correct": false', ERR))
        o.append(t.mark(1, i, s_[s_.index('"customer"'):s_.index('"customer"') + 19], ERR, alpha=0.2))
o.append(t.mark(2, len(t.rows) - 2, L6[-2], V1))
o.append(t.mark(2, len(t.rows) - 1, L6[-1], V2))
o.append(caption(200 + t.h + 40, "되돌리니 v2가 맞혔던 C-008의 리뷰를 틀렸어요. v2가 고친 것도 함께 사라져요.", 3))
d.save("rollback", o, "새 버전에 문제가 생겼다고 가정하고 canary.json의 50을 0으로 바꿨어요. 번호가 0보다 작은 고객은 없으니 열 명 모두 v1을 써요. 코드를 고치거나 다시 배포하지 않았어요. 이번에는 C-008의 리뷰도 틀렸어요. 색은 예쁜데 잉크가 너무 번져요라는 리뷰인데, v2를 썼을 때는 맞혔어요. 되돌리면 문제와 함께 좋아진 점도 사라져요. 그래서 되돌린 다음에는 문제가 된 리뷰를 평가셋에 넣고 프롬프트를 고쳐 다시 시도해요. 서버가 여러 대라면 파일이 서버마다 따로 있으니, 이 숫자는 모든 서버가 함께 읽는 데이터베이스에 둬요. 켜 둔 서버에서 바뀌는 모습은 실습의 watch_canary.py로 확인해요." + RUNN)

o = d.page("compare", "4. 일부에게 먼저 배포하기", "정답이 없을 때 버전마다 비교할 숫자")
CP = [["오류율", "기록의 status가 error인 비율", "2강"], ["검사 문제 수", "기록의 problems에 남은 문제", "2강"], ["고객 신고", "답이 틀렸다는 문의 수", "고객센터"],
      ["사람이 고친 횟수", "상담원이 분류를 바꾼 수", "관리자 화면"], ["비용과 시간", "토큰 수, 응답 시간의 중앙값", "1강, 2강"]]
o.append(table(96, 220, 1728, [("숫자", 460), ("세는 방법", 860), ("찾는 곳", 408)], CP, fs=32, rowh=110,
               colors={(r, 0): V2 for r in range(5)}, attrs=STAGGER(1, 80)))
o.append(caption(220 + table_h(CP, 110) + 40, "비율을 늘릴 기준과 되돌릴 기준은 배포하기 전에 정해요.", 2))
d.save("compare", o, "실습에서는 정답이 있는 리뷰를 써서 맞힌 수를 셌어요. 실제 고객의 리뷰에는 정답이 없어요. 그래서 기록에 남은 다른 숫자를 버전마다 비교해요. 오류율과 검사에서 나온 문제는 2강의 로그에서 세고, 틀렸다는 고객의 신고와 상담원이 분류를 고친 횟수도 모아요. 새 프롬프트가 길어지면 토큰과 시간이 늘 수 있으니 함께 봐요. 전체를 합친 숫자만 보면 문제를 놓쳐요. 고객 5%에게 쓴 새 버전이 다섯 번 가운데 한 번 실패해도 전체 오류율은 1%쯤 늘 뿐이에요. 비율을 늘릴 기준과 되돌릴 기준은 결과를 보기 전에 정해요. 결과를 본 다음에 정하면 괜찮다고 넘어가기 쉬워요.")

# =====================================================================================================================
# part 5: 6과목 정리
# =====================================================================================================================
o = d.page("subject", "5. LLM 운영 정리", "요청 하나로 이어 보는 LLM 운영 다섯 강의")
o.append(nbox(96, 240, 300, 170, "고객 요청", Q, order=1, fs=32, mono=False))
STOPS = [("4강 가드레일", "가리기, 권한 확인", OK, 444, 240), ("5강 버전과 배포", "버전 고르기, 대비책", SET, 920, 240), ("1강 비용과 토큰", "토큰 기록, 한도", TOK, 1396, 240),
         ("2강 추적과 로그", "단계별 시간, 로그", TIME, 920, 610), ("3강 평가를 자동으로", "PR마다 점수 확인", ERR, 1396, 610)]
for k, (h, s_, col, x, y) in enumerate(STOPS):
    o.append(nbox(x, y, 428, 170, h, col, s_, order=2 + (k >= 3), fs=32, mono=False, attrs=DELAY(k * 90)))
o.append(arrow(404, 325, 436, 325, Q, 2, 4, 12))
o.append(arrow(880, 325, 912, 325, OK, 2, 4, 12))
o.append(arrow(1356, 325, 1388, 325, SET, 2, 4, 12))
o.append(arrow(1134, 418, 1134, 602, TIME, 3, 4, 12))
o.append(label(1134, 508, "요청마다 남기고", TIME, 3, size=26, mono=False))
o.append(arrow(1356, 695, 1388, 695, TIME, 3, 4, 12))
o.append(caption(860, "로그에서 찾은 틀린 답을 평가셋에 넣고, 평가를 통과한 버전을 일부 고객에게 먼저 써요.", 4))
d.save("subject", o, "이 과목에서 만든 것을 요청이 지나가는 순서로 놓았어요. 고객의 글이 들어오면 4강의 가드레일이 개인정보를 가리고, 도구를 쓸 때 권한을 확인해요. 5강의 코드가 고객에게 맞는 버전을 고르고, 모델이 실패하면 다음 모델로 넘겨요. 모델을 호출할 때마다 1강처럼 토큰을 기록하고 한도를 확인해요. 요청이 끝나면 2강의 로그가 남아요. 로그에서 틀린 답을 찾으면 3강의 평가셋에 넣고 프롬프트를 고쳐요. 평가를 통과하면 다시 5강의 방법으로 일부 고객에게 먼저 써요. 운영은 이 과정을 계속 되풀이하는 일이에요.", part=("p5", "LLM 운영 정리"))

o = d.page("checklist", "5. LLM 운영 정리", "서비스를 공개하기 전에 확인할 일곱 가지")
CL = [["호출마다 토큰 수와 걸린 시간을 기록해요", "1강"], ["한 달 비용을 계산하고 사용 한도를 정했어요", "1강"], ["요청마다 로그 한 줄과 추적 번호가 남아요", "2강"],
      ["로그에 고객의 글과 API 키가 없어요", "2강, 4강"], ["프롬프트를 바꾼 PR마다 평가가 실행돼요", "3강"], ["고객 번호와 권한은 서버가 정해요", "4강"], ["버전을 적어 두었고, 배포 없이 되돌릴 수 있어요", "5강"]]
o.append(table(96, 210, 1728, [("확인할 것", 1400), ("강의", 328)], CL, fs=32, rowh=92, colors={(r, 1): SET for r in range(7)}, attrs=STAGGER(1, 70)))
d.save("checklist", o, "앞 과목에서 만든 RAG나 에이전트 하나를 골라 이 일곱 가지를 확인해 보세요. 이 과목의 과제예요. 이미 된 것에는 어느 파일에 있는지 적고, 비어 있으면 오른쪽에 적힌 강의로 돌아가 추가해요. 모두 한 번에 갖추기 어렵다면 되돌리기 힘든 피해부터 막아요. 다른 고객의 주문이 보이거나 취소되는 일을 막는 권한 확인이 먼저예요. 비용 한도와 되돌리는 방법이 그다음이에요. 토큰 기록과 로그는 문제가 생긴 다음에 추가하면 지난 일을 볼 수 없으니 공개하기 전에 넣어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["멈춤: 이름은 같은데 모델 파일이 달라요.", "MODEL_ID와 설치된 모델의 ID가 달라요", "3강의 평가를 통과한 다음 ollama list의 ID를 적어요"],
           ["대비책이 있는데 프로그램이 멈춰요", "except에 적지 않은 오류가 났어요", "오류 이름을 확인해서 추가해요"],
           ["첫 요청만 시간을 넘겨요", "모델을 메모리에 올리는 시간이에요", "서비스를 시작할 때 한 번 미리 호출해요"],
           ["같은 고객의 버전이 요청마다 바뀌어요", "random이나 hash()로 골랐어요", "zlib.crc32()처럼 항상 같은 값을 주는 함수를 써요"],
           ["되돌렸는데 일부 고객이 아직 새 버전이에요", "서버마다 비율을 따로 읽어요", "한곳에 두고, 로그의 prompt로 확인해요"]],
          "실습하다 막히면 왼쪽에서 증상을 찾아보세요. 첫 줄은 check_pins.py가 출력하는 문장이에요. 처음 실행하면 대부분 이렇게 멈추니 고장이 아니에요. 둘째 줄에서 except Exception으로 바꾸면 코드의 실수까지 숨으니, 어떤 오류인지 읽고 필요한 것만 추가해요. 마지막 줄은 서버가 여러 대일 때 생겨요. 비율을 바꾼 다음에는 모든 서버의 로그에서 v2가 더 나오지 않는지 확인해요.",
          cols=(("메시지·증상", 560), ("원인", 540), ("해결", 628)), fs=26, rowh=126)
d.recap([("서비스가 쓰는 버전을 적을 때", "config.py", f'MODEL_ID = "{CONF}"', SET),
         ("배포하기 전에 모델을 확인할 때", "check_pins.py", "installed[MODEL] != MODEL_ID → exit 1", OK),
         ("답이 늦을 때", "timeout", "ollama.Client(timeout=0.5)", TIME),
         ("모델이 실패할 때", "fallback", "except (ResponseError, TransportError, ConnectionError)", ERR),
         ("LangChain을 쓸 때", "with_fallbacks", "main.with_fallbacks([backup])", A),
         ("일부 고객에게 먼저 쓸 때", "crc32", "zlib.crc32(id.encode()) % 100 < 비율", V2)],
        "앞 과목에서 만든 RAG나 에이전트 하나를 골라, 20쪽의 일곱 가지를 확인해 보세요.",
        "오늘 만든 코드를 상황별로 정리했어요. 버전은 config.py에 적고, 배포하기 전에 모델 파일의 ID를 확인해요. 모델이 늦거나 실패하면 다음 모델로 넘기고, 마지막에는 정해 둔 문장으로 답해요. 새 프롬프트는 일부 고객이 먼저 써 보고, 문제가 있으면 비율을 0으로 바꿔요. 이것으로 LLM 운영 과목을 마쳐요. 과제는 앞에서 만든 서비스 하나를 골라 20쪽의 일곱 가지를 확인하는 거예요. 다음 과목에서는 담당자의 일을 인터뷰하고 에이전트에게 맡길 일을 골라요.", head="과제")
d.cheatsheet("버전과 배포에서 쓰는 코드와 용어",
             ("코드", SET, [("ollama list", "설치된 모델과 ID 보기"), ("model.digest[:12]", "파이썬에서 ID 읽기"), ("Client(timeout=초)", "기다릴 시간 정하기"),
                          ("with_fallbacks([…])", "실패하면 쓸 모델 연결하기"), ("response_metadata", "실제로 답한 모델 확인하기"), ("zlib.crc32()", "고객마다 같은 숫자 만들기")]),
             ("용어", V2, [("이름과 ID", "이름이 같아도 파일이 다르면 ID가 달라요"), ("버전 고정", "평가한 버전을 적고 그것만 쓰기"), ("대비책 (fallback)", "실패하면 쓸 다음 모델이나 문장"),
                         ("카나리 배포", "새 버전을 일부 고객에게 먼저 쓰기"), ("비율 (percent)", "새 버전을 쓸 고객의 비율"), ("되돌리기 (rollback)", "비율을 0으로 바꾸기")]),
             "왼쪽은 오늘 쓴 명령과 코드이고, 오른쪽은 회사에서 자주 듣는 용어예요. 카나리 배포와 되돌리기는 모델뿐 아니라 일반 서버를 배포할 때도 똑같이 써요. 새 서버와 옛 서버를 모두 켜 두고 한 번에 바꾸는 블루그린 배포, 두 버전의 차이가 우연인지 따지는 통계는 이 강의에서 다루지 않았어요.", kw=(380, 300))

PARTS = [("Lightbulb", Q, "바뀐 것 찾기", "same_name", "big"), ("Lock", SET, "버전 고정하기", "config", "check_out"), ("Link", ERR, "대비책 만들기", "fallback_code", "lc_fallback"),
         ("Activity", V2, "일부에게 먼저 배포하기", "canary", "compare"), ("Star", OK, "LLM 운영 정리", "subject", "checklist")]
WANT = ["cover", "toc", "same_name", "four", "big", "config", "ollama_list", "check_code", "check_out", "fallback_code", "fallback_out", "chain", "lc_fallback",
        "canary", "pick", "canary_out", "rollback", "compare", "subject", "checklist", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 이름은 같은데 파일이 다른 모델을 보고, 답을 바꾸는 네 가지를 정리해요. 2파트에서 버전을 파일에 적고 배포 전에 확인하는 프로그램을 만들어요. 3파트는 모델이 답하지 못할 때의 대비책이에요. 4파트에서는 새 프롬프트를 일부 고객에게 먼저 쓰고, 숫자 하나로 되돌려요. 5파트에서는 LLM 운영 다섯 강의를 함께 정리하고, 공개하기 전에 확인할 것을 점검해요.")
