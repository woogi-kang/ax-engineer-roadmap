"""Generates every slide of "평가를 자동으로" (LLM 운영 3강) and slides/deck.json.

Story: a teammate shortens the review prompt of the shop "우리 문구" to one line (v3). It looks fine on two or three
reviews, but it gets every mixed review wrong. Part 1 shows v3 and the whole flow (PR, Actions, run_eval.py, exit
code). Part 2 builds the check: the eval set, config.py, run_eval.py, the passing run and the exit code. v2 scores
higher than v1 but newly misses one review that v1 got right. Part 3 runs v3 (blocked by the floor) and reads the wrong
items. Part 4 reads the GitHub Actions file and draws what a PR would get. Part 5 compares the LLM judge with human
verdicts (7 of 8) and reads the one miss, a bad reply that the judge passed.

Real output: tools/gen_responses.py (172-01..03), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on a 4-CPU Linux
server (GitHub Actions) on 2027-01-02. The workflow file of the lesson was only checked for syntax and never ran on GitHub, so the deck shows the
file and a drawn flow, never a run screen.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the prompt or YAML file, or one diagram
2. labels sit on the thing (leader tags on YAML keys, pen marks on scores and exit codes)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on every slide of LLM 운영 1~5: review text and request orange (OR), model answer and judge teal
   (TEAL), tokens blue (BL), time purple (PUR), pass and exit 0 green (GR), fail and exit 1 red (RED), prompt versions
   and settings magenta (MAG); human verdicts are slate
5. a comparison changes one thing (v1, v2, v3 on the same ten reviews; the judge and a person on the same eight replies)
Usage: python3 tools/gen.py slides
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "평가를 자동으로", subject="LLM 운영", n=3)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, A, TOK, TIME, OK, ERR, SET, HUM = OR, TEAL, BL, PUR, GR, RED, MAG, SLATE
assert (O("172-01").split("\n")[2].split()[-1], O("172-01").split("\n")[4].split()[-1], O("172-02").split("\n")[7].split()[-1], O("172-03").split("\n")[-1]) == ("8/10", "9/10", "6/10", "일치 7/8")
PJ = os.path.join(HERE, "..", "project")


def src(name, a=1, b=None):
    with open(os.path.join(PJ, name), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    return "\n".join(lines[a - 1:b])


REVIEWS = json.load(open(os.path.join(PJ, "data", "reviews.json"), encoding="utf-8"))
REPLIES = json.load(open(os.path.join(PJ, "data", "replies.json"), encoding="utf-8"))
V3_WRONG = {l.split("틀림: ")[1].split("  기대")[0]: l.split("받음 ")[1] for l in O("172-02").split("\n")[3:7]}


def reviewcard(x, y, w, h, text, label_, color, order, sub=None):
    s = (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;'
         f'border:3px solid {color};padding:10px 18px;display:flex;flex-direction:column;justify-content:center;gap:4px">'
         + p(f"font-size:28px;line-height:1.3;color:{INK};word-break:keep-all", e(text))
         + p(f"font-size:26px;line-height:1.3;font-weight:700;color:{color};white-space:nowrap", e(label_)))
    return s + '</div>'

# =====================================================================================================================
# cover
# =====================================================================================================================
art = [chip(1120, 290, "v1  8/10", "#F29AC6", rise(1), fs=34, bg="#252C3A"),
       chip(1120, 380, "v2  9/10", "#7EE787", rise(1) + DELAY(100), fs=34, bg="#252C3A"),
       chip(1120, 470, "v3  6/10", "#FF8A80", rise(2), fs=34, bg="#252C3A"),
       p(f"position:absolute;left:1440px;top:478px;font-family:{MONO};font-size:34px;font-weight:700;color:#FF8A80", "exit 1", fade(3)),
       p(f"position:absolute;left:1120px;top:590px;font-size:28px;color:#BFC6D4", "80%보다 낮으면 실패로 끝나요", fade(3))]
d.cover(["평가를", "자동으로"], ["프롬프트를 고칠 때마다 점수를 재고,", "떨어지면 병합을 막아요"], art,
        "프롬프트를 고치면 보통 몇 번 써 보고 넘어가는데, 오늘은 그 확인을 프로그램으로 만들어요. 오른쪽 숫자는 리뷰 열 개를 프롬프트 세 버전으로 분류한 점수예요. 한 줄짜리 v1은 8개, 분류 기준을 적은 v2는 9개, 짧게 줄인 v3는 6개를 맞혔어요. 점수가 기준보다 낮으면 프로그램이 종료 코드 1로 끝나고, GitHub Actions가 그 번호를 보고 PR에 실패를 표시해요. 마지막 파트에서는 답글을 채점하는 심판 모델이 사람과 얼마나 똑같이 판정하는지도 재 봐요.")

# =====================================================================================================================
# part 1
# =====================================================================================================================
o = d.page("regress", "1. 섞임이 빠진 프롬프트", "프롬프트를 짧게 줄인 PR이 올라왔어요")
c2 = Code(96, 200, 1728, src("prompts/classify_v2.txt"), title="classify_v2.txt · 쓰고 있는 버전", lang="txt", fs=36, sid="regress")
c3 = Code(96, 200 + c2.h + 90, 1728, src("prompts/classify_v3.txt"), title="classify_v3.txt · 새로 올린 버전", lang="txt", fs=36, sid="regress")
o.append(c2.html())
o.append(f'<div{rise(1)}>' + c3.html() + '</div>')
o.append(arrow(400, 200 + c2.h + 12, 400, 200 + c2.h + 80, SET, 1, 4, 14))
o.append(c3.mark(2, 0, "좋음 또는 나쁨으로만", ERR))
o.append(c2.band(2, 3, 3, OK, 0.25))
o.append(caption(200 + c2.h + 90 + c3.h + 50, "리뷰 두세 개를 넣어 보면 답이 잘 나와서, 섞임이 빠진 것을 놓치기 쉬워요.", 3))
d.save("regress", o, "문구 쇼핑몰 우리 문구가 고객 리뷰를 분류하는 프롬프트예요. 위의 v2가 지금 쓰는 버전이고, 좋음과 나쁨과 섞임이 각각 어떤 리뷰인지 적혀 있어요. 팀원이 답을 더 짧게 받으려고 아래 v3로 줄인 PR을 올렸는데, 줄이는 과정에서 섞임이 빠졌어요. 코드는 그대로고 글만 짧아졌으니 PR을 검토한 사람도 지적할 것이 없었고, 리뷰 두세 개를 넣어 봐도 좋음과 나쁨이 잘 나왔어요. 전에 되던 기능이 고친 뒤에 안 되는 것을 회귀라고 해요. 새로 고친 부분만 확인하면 회귀는 찾기 어렵고, 전에 맞히던 문제를 모두 다시 풀어 봐야 해요. 이 강의에 나오는 점수와 답은 Ollama 0.40.25의 qwen3 4b 모델로 실제로 받은 결과예요.", part=("p1", "섞임이 빠진 프롬프트"))

o = d.page("by_hand", "1. 섞임이 빠진 프롬프트", "열 개를 모두 분류해 보니 네 개가 틀렸어요")
for k, item in enumerate(REVIEWS):
    col_, row_ = k % 2, k // 2
    x, y = 96 + col_ * 874, 210 + row_ * 136
    wrong = item["review"] in V3_WRONG
    lab = f"정답 {item['label']} · v3 {V3_WRONG[item['review']]}" if wrong else f"정답 {item['label']} · v3 {item['label']}"
    o.append(reviewcard(x, y, 854, 118, item["review"], lab, ERR if wrong else OK, 1 if not wrong else 2))
o.append(caption(900, "칭찬이나 불만만 있는 리뷰로 시험하면 모두 맞은 것처럼 보여요.", 3))
d.save("by_hand", o, "정답을 붙여 둔 리뷰 열 개에 v3가 낸 답이에요. 좋음과 나쁨 여섯 개는 모두 맞혔어요. 손으로 시험할 때 떠오르는 리뷰는 상담원이 친절해요, 가격이 좀 비싸네요처럼 내용이 분명해서, 초록 카드만 보고 잘 된다고 생각하기 쉬워요. 빨간 카드 넷은 칭찬과 불만이 함께 있는 리뷰예요. v3에는 섞임이라는 답이 없어서 모두 좋음이나 나쁨으로 나뉘었어요. 이대로 배포하면 설명서가 없어서 불편했다는 불만이 좋음에 들어가 관리자가 보지 못해요. 프롬프트를 고칠 때마다 사람이 열 개를 모두 확인하면 언젠가 빠뜨리게 되니, 이 일을 프로그램으로 만들 거예요.")

o = d.page("big", "1. 섞임이 빠진 프롬프트", "PR을 올린 뒤 통과와 실패가 정해지는 순서")
FL = [("프롬프트 고침", "새 파일 + config.py", SET, 96), ("PR", "브랜치에서 올리기", Q, 540), ("GitHub Actions", "llm-eval.yml", TIME, 984), ("run_eval.py", "리뷰 10개 채점", A, 1428)]
for k, (h, s_, col, x) in enumerate(FL):
    o.append(nbox(x, 260, 396, 180, h, col, s_, order=1 + k, fs=36, mono=k >= 2))
    if k < 3:
        o.append(arrow(x + 404, 350, x + 436, 350, col, 2 + k, 4, 12))
o.append(arrow(1560, 450, 1200, 570, OK, 5, 4, 14))
o.append(arrow(1626, 450, 1626, 570, ERR, 5, 4, 14))
o.append(nbox(984, 580, 396, 170, "exit 0", OK, "초록 체크, 병합 가능", order=5, fs=40))
o.append(nbox(1428, 580, 396, 170, "exit 1", ERR, "빨간 X", order=5, fs=40))
o.append(label(1626, 234, "2파트", GRAY, 5, size=24, mono=False))
o.append(label(1182, 234, "4파트", GRAY, 5, size=24, mono=False))
o.append(caption(820, "GitHub Actions는 출력한 글을 읽지 않고, 프로그램이 끝날 때 남긴 번호만 확인해요.", 6))
d.save("big", o, "오늘 만들 전체 흐름이에요. 프롬프트를 고칠 때는 새 파일을 만들고 config.py의 두 줄을 바꿔서 PR을 올려요. PR이 올라오면 GitHub Actions가 GitHub의 리눅스 컴퓨터에서 run_eval.py를 실행해요. run_eval.py는 정답이 있는 리뷰 열 개로 점수를 내고, 기준을 넘으면 0으로, 넘지 못하면 1로 끝나요. GitHub Actions는 그 번호를 보고 PR에 초록 체크나 빨간 X를 붙여요. 이 검사를 통과해야 병합되도록 저장소를 설정하면, 점수가 떨어진 프롬프트는 병합할 수 없어요. run_eval.py는 2파트에서, Actions 파일은 4파트에서 읽어요.")

# =====================================================================================================================
# part 2
# =====================================================================================================================
o = d.page("dataset", "2. 점수로 통과와 실패 정하기", "리뷰마다 사람이 정한 정답을 붙여 둬요")
c = Code(96, 200, 1728, src("data/reviews.json"), title="data/reviews.json", lang="json", fs=30, sid="dataset")
o.append(c.html())
for i, item in enumerate(REVIEWS):
    if item["label"] == "섞임":
        o.append(c.mark(1, i + 1, '"label": "섞임"', SET))
o.append(c.tag(1, 3, "섞임 4개", SET))
o.append(c.under(2, 1, '"review": "상담원이 친절해요!"', lt(Q)))
o.append(c.tag(2, 1, "모델에 보낼 글", Q))
o.append(why("정답이 파일에 있으면 프로그램이 모델의 답을 채점할 수 있어요", 3))
d.save("dataset", o, "문제와 정답을 모아 둔 파일을 평가셋이라고 해요. 여기에는 리뷰 열 개와 사람이 붙인 정답이 있어요. 좋음 셋, 나쁨 셋, 섞임 넷이에요. LLM API와 프롬프팅 6강에서 맞힌 개수를 셀 때 쓴 자료와 같은 모양이에요. 열 개는 수업용이라 적은 편이고, 실제로는 수십 개에서 수백 개를 모아요. 2강에서 확인 필요로 기록한 요청이나 고객이 틀렸다고 알려 준 답을 계속 더해요. 그때는 리뷰에 적힌 이름이나 전화번호를 먼저 지워요.", part=("p2", "점수로 통과와 실패 정하기"))

o = d.page("config", "2. 점수로 통과와 실패 정하기", "새 버전, 쓰던 버전, 최저 점수를 한 파일에 적어요")
c = Code(96, 200, 1728, src("config.py"), title="config.py", lang="py", fs=34, sid="config")
o.append(c.html())
o.append(c.mark(1, 1, '"prompts/classify_v2.txt"', SET))
o.append(c.mark(2, 2, '"prompts/classify_v1.txt"', SET))
o.append(c.mark(3, 3, "0.8", OK))
c1 = Code(96, 200 + c.h + 50, 1728, src("prompts/classify_v1.txt"), title="classify_v1.txt · v2 전에 쓰던 버전", lang="txt", fs=34, sid="config")
o.append(f'<div{rise(2)}>' + c1.html() + '</div>')
o.append(caption(200 + c.h + 50 + c1.h + 50, "점수가 80%보다 낮거나 쓰던 버전보다 낮으면 실패해요.", 3))
d.save("config", o, "config.py에는 평가할 프롬프트 파일 두 개와 기준 점수를 적어요. 프롬프트를 고칠 때는 파일을 덮어쓰지 않고 v2, v3처럼 새로 만들어요. 그리고 두 줄을 함께 바꿔요. 새 파일은 CURRENT_PROMPT에, 지금까지 고객이 쓰던 버전은 BASELINE_PROMPT에 적어요. CURRENT_PROMPT만 바꾸면 두 버전 전과 비교하게 돼요. 지금 쓰는 v2가 90%인데 새 버전이 80%로 떨어져도, v1도 80%라서 통과해요. MIN_SCORE 0.8은 어떤 버전이든 받아야 하는 최저 점수예요. 최저 점수만 정하면 98%이던 프롬프트가 81%로 떨어져도 통과하니까, 쓰던 버전과 비교하는 기준을 함께 둬요.")

o = d.page("run_code", "2. 점수로 통과와 실패 정하기", "점수가 기준보다 낮으면 sys.exit(1)로 끝내요")
c = Code(96, 200, 1728, src("run_eval.py", 23, 45), title="run_eval.py", lang="py", fs=18, sid="run_code")
o.append(c.html())
o.append(c.lsp(1, c.find("def score"), 11))
o.append(c.tag(1, c.find('print(f"  틀림'), "틀린 리뷰를 출력해요", ERR))
o.append(c.lsp(2, c.find("if current < MIN_SCORE"), 3))
o.append(c.lsp(3, c.find("if current < baseline"), 3))
o.append(lspot_off(4))
for i in (c.find("sys.exit(1)"), c.find("sys.exit(1)", 1)):
    o.append(c.mark(4, i, "sys.exit(1)", ERR))
o.append(c.mark(4, c.find("통과"), 'print(f"통과: {baseline:.0%} → {current:.0%}")', OK))
o.append(why("사람이 출력을 읽지 않아도 종료 코드로 통과와 실패를 구분해요", 5))
d.save("run_code", o, "run_eval.py의 아래쪽이에요. score 함수는 프롬프트 파일 하나로 리뷰 열 개를 모두 분류하고 맞힌 비율을 반환해요. 틀린 리뷰는 정답과 모델의 답을 함께 출력해요. 그 아래에서 쓰던 버전과 새 버전을 같은 리뷰로 채점하고 두 기준을 차례로 확인해요. 새 버전의 점수가 최저 점수보다 낮으면 실패라고 출력하고 sys.exit(1)로 프로그램을 끝내요. 쓰던 버전보다 낮을 때도 똑같이 끝내요. 둘 다 통과하면 마지막 줄까지 실행되고 종료 코드 0이 남아요. 화면에 없는 classify 함수는 temperature를 0으로, seed를 7로 정해서 모델을 호출해요. 실행할 때마다 답이 달라지면 프롬프트 때문에 점수가 바뀐 것인지 알 수 없어서예요.")

L1 = O("172-01").split("\n")
o = d.page("pass_out", "2. 점수로 통과와 실패 정하기", "점수는 올랐지만 새로 틀린 리뷰도 생겼어요")
rows = [("cmd", "uv run run_eval.py")] + out_rows("\n".join(L1[:6])) + [("cmd", "echo $?"), ("ok", L1[7])]
t = Term(96, 200, 1728, rows, fs=34, lh=1.7, title="터미널", sid="pass_out")
o.append(t.html())
o.append(t.rows_band(1, 1, 2, ERR, 0.2))
o.append(t.tag(1, 1, "v1이 틀린 둘", ERR))
o.append(t.mark(1, 3, "8/10", SET))
o.append(t.rows_band(2, 4, 4, ERR, 0.2))
o.append(t.tag(2, 4, "v1은 맞혔던 리뷰", ERR))
o.append(t.mark(2, 5, "9/10", OK))
o.append(t.mark(3, 6, "통과: 80% → 90%", OK))
o.append(t.box(4, 8, "0", lt(OK), pad=6))
o.append(caption(200 + t.h + 50, "점수만 비교하면 새로 틀린 리뷰를 놓쳐요. 틀린 목록도 함께 읽어요.", 4))
d.save("pass_out", o, "config.py를 그대로 두고 실행했어요. 먼저 v1을 채점해요. 칭찬과 불만이 함께 있는 리뷰 둘을 나쁨으로 분류해서 8개를 맞혔어요. 분류 기준을 적은 v2는 그 둘을 모두 맞혀서 9개가 됐어요. 그런데 v1이 나쁨으로 맞혔던 주문하고 일주일을 기다렸어요를 v2는 섞임으로 분류했어요. 점수가 올랐어도 전에 맞히던 리뷰를 새로 틀릴 수 있어요. 80%와 90%만 비교하면 이 변화를 놓치기 쉬워서 틀린 리뷰를 함께 출력해요. 두 기준을 모두 통과했으니 종료 코드는 0이에요. echo $?는 바로 앞 명령의 종료 코드를 보여 줘요. 리뷰가 열 개뿐이라 하나만 달라져도 점수가 10퍼센트포인트 움직여요. 작은 차이를 비교하려면 리뷰를 더 모아야 해요.")

L2 = O("172-02").split("\n")
o = d.page("exit_code", "2. 점수로 통과와 실패 정하기", "통과하면 0, 실패하면 1이 남아요")
for k, (title_, code_, col, line_) in enumerate((("v2를 평가했을 때", "0", OK, L1[5]), ("v3를 평가했을 때", "1", ERR, L2[-3]))):
    x = 96 + k * 884
    o.append(p(f"position:absolute;left:{x}px;top:220px;font-size:30px;font-weight:700;color:{INK}", title_, fade(1 + k)))
    t = Term(x, 280, 844, [("out", line_), ("cmd", "echo $?"), ("ok" if k == 0 else "err", code_)], fs=30, title="터미널", sid="exit_code")
    o.append(f'<div{rise(1 + k)}>' + t.html() + '</div>')
    o.append(p(f"position:absolute;left:{x}px;top:{280 + t.h + 40}px;width:844px;text-align:center;font-family:{MONO};font-size:120px;font-weight:900;color:{col}", code_, rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:{280 + t.h + 220}px;width:844px;text-align:center;font-size:32px;font-weight:700;color:{col}",
               "성공, 초록 체크" if k == 0 else "실패, 빨간 X", fade(1 + k)))
o.append(caption(880, "pytest와 코드 검사 도구도 같은 번호로 결과를 알려요.", 3))
d.save("exit_code", o, "프로그램은 끝날 때 번호를 하나 남겨요. 이 번호를 종료 코드라고 하고, 0이면 성공, 0이 아니면 실패를 뜻해요. 왼쪽은 v2를 평가한 마지막 줄이고, 오른쪽은 다음 파트에서 볼 v3의 마지막 줄이에요. 자동 검사 도구는 화면에 출력한 글을 읽지 않고 이 번호만 확인해요. 실패라고 출력해도 종료 코드가 0이면 통과로 표시돼요. 테스트할 때 쓴 pytest도 테스트가 하나라도 실패하면 1을 남겨요. 종료 코드의 뜻이 같아서, GitHub Actions에서는 테스트든 평가든 똑같이 통과와 실패로 표시돼요.")

# =====================================================================================================================
# part 3
# =====================================================================================================================
o = d.page("v3_out", "3. 틀린 리뷰 읽기", "v3는 60%라서 최저 점수를 넘지 못했어요")
rows = [("cmd", "uv run run_eval.py")] + out_rows("\n".join(L2[:-2])) + [("cmd", "echo $?"), ("err", L2[-1])]
rows = [(("out" if (k == "err" and "틀림" in s_) else k), s_) for k, s_ in rows]
t = Term(96, 200, 1728, rows, fs=28, lh=1.6, title="터미널 · CURRENT_PROMPT를 v3로 바꾼 뒤", sid="v3_out", tid="v3term")
o.append(t.html())
o.append(t.rows_band(1, 4, 7, ERR, 0.2))
o.append(t.tag(1, 5, "v3가 틀린 넷", ERR))
o.append(t.mark(2, 8, "6/10", ERR))
o.append(t.box(3, 9, "실패: 지금 프롬프트 점수 60%가 기준 80%보다 낮아요.", lt(ERR), pad=6))
o.append(shake(3, "v3term"))
o.append(t.box(4, 11, "1", lt(ERR), pad=6))
o.append(caption(200 + t.h + 50, "확인이 끝나면 CURRENT_PROMPT를 v2로 되돌려요.", 4))
d.save("v3_out", o, "최저 점수보다 낮을 때의 결과만 보려고 config.py의 CURRENT_PROMPT 한 줄만 v3로 바꿨어요. 위의 세 줄은 v1을 채점한 결과라서 앞에서 본 것과 같아요. 그 아래가 v3예요. 정답이 섞임인 리뷰 넷을 모두 틀려서 10개 가운데 6개, 60%를 맞혔어요. 80%보다 낮으니 첫 번째 기준에서 실패하고 종료 코드 1로 끝났어요. 쓰던 버전과 비교하는 코드까지는 실행되지 않았어요. 이 결과가 PR에 붙으면 빨간 X로 표시돼요. 확인이 끝나면 CURRENT_PROMPT를 v2로 되돌려 주세요.", part=("p3", "틀린 리뷰 읽기"))

o = d.page("wrong_items", "3. 틀린 리뷰 읽기", "틀린 리뷰 네 개의 공통점")
WR = [[r, "섞임", got] for r, got in V3_WRONG.items()]
o.append(table(96, 220, 1728, [("리뷰", 1100), ("정답", 300), ("v3의 답", 328)], WR, fs=32, rowh=110,
               colors={(i, 1): SET for i in range(4)} | {(i, 2): ERR for i in range(4)}, attrs=STAGGER(1, 90)))
ty = 220 + table_h(WR, 110) + 40
o.append(p(f"position:absolute;left:96px;top:{ty}px;width:1728px;font-size:30px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all",
           f'네 리뷰 모두 <span style="color:{Q}">~는데</span>, <span style="color:{Q}">~지만</span>으로 칭찬과 불만을 함께 적은 리뷰예요.', rise(2)))
o.append(caption(ty + 90, "60%라는 점수만 남기면 무엇을 고쳐야 할지 알 수 없어요.", 3))
d.save("wrong_items", o, "v3가 틀린 리뷰 넷을 표로 옮겼어요. 정답은 모두 섞임인데 v3는 나쁨 둘, 좋음 둘로 답했어요. 네 리뷰 모두 ~는데나 ~지만으로 칭찬과 불만을 이어 적었어요. 이렇게 한 종류만 틀렸으면 프롬프트에서 그 종류를 어떻게 설명했는지 확인해요. v3 파일을 열어 보면 섞임이라는 말이 없어요. 점수만 출력했다면 60%라는 것만 알고 어느 리뷰가 틀렸는지 다시 찾아야 했을 거예요. 그래서 run_eval.py는 점수보다 먼저 틀린 리뷰를 출력해요.")

# =====================================================================================================================
# part 4
# =====================================================================================================================
o = d.page("yaml_on", "4. PR마다 평가하기", "평가와 관련된 파일이 바뀌었는지 먼저 확인해요")
c = Code(96, 200, 1728, src(".github/workflows/llm-eval.yml", 3, 21), title="llm-eval.yml", path="project/.github/workflows/", lang="yml", fs=22, sid="yaml_on")
o.append(c.html())
o.append(c.lsp(1, 0, 1))
o.append(c.tag(1, 0, "PR을 올리거나 커밋을 더할 때 실행", TIME))
o.append(c.lsp(2, 8, 3))
o.append(c.tag(2, 10, "병합한 커밋과 병합 전 커밋까지 받기", TIME))
o.append(c.lsp(3, 14, 5))
o.append(c.tag(3, 14, "병합 전(HEAD~1)과 비교", Q))
o.append(c.tag(3, 17, "바뀌었으면 yes", Q))
o.append(c.lsp(4, 5, 2))
o.append(c.tag(4, 6, "다음 장의 eval이 읽는 값", Q))
o.append(lspot_off(5))
o.append(why("화면 글자만 고친 PR에서도 모델을 내려받으면 시간이 낭비돼요", 5))
d.save("yaml_on", o, "GitHub Actions는 저장소의 .github/workflows 폴더에 있는 YAML 파일을 읽어서 실행해요. 이런 파일 하나를 워크플로라고 해요. on: pull_request라고 적으면 PR을 열거나 그 PR에 커밋을 더할 때마다 실행돼요. 워크플로 안에서 따로 실행되는 작업을 job이라고 하고, 이 파일에는 changes와 eval 두 개가 있어요. 이 장은 먼저 실행되는 changes예요. fetch-depth를 2로 정하면 PR을 병합한 커밋과 병합하기 전의 커밋까지 받아요. git diff로 둘을 비교해서 프롬프트, 설정, 평가셋, run_eval.py가 그대로면 no, 하나라도 바뀌었으면 yes를 남겨요. 평가는 모델을 내려받고 그래픽 카드 없이 실행해야 해서 오래 걸려요. 그래서 필요한 PR에서만 다음 장의 eval을 실행해요.", part=("p4", "PR마다 평가하기"))

o = d.page("yaml_steps", "4. PR마다 평가하기", "모델을 받고 평가를 실행하는 eval job")
c = Code(96, 200, 1728, src(".github/workflows/llm-eval.yml", 23, 40), title="llm-eval.yml", path="project/.github/workflows/", lang="yml", fs=22, sid="yaml_steps")
o.append(c.html())
o.append(c.band(1, 1, 2, Q, 0.2))
o.append(c.tag(1, 2, "changes가 yes일 때만 실행", Q))
o.append(c.band(2, 4, 8, A, 0.2))
o.append(c.tag(2, 6, "Ollama 컨테이너를 함께 실행", A))
o.append(c.mark(3, 10, "actions/checkout@v7", TIME))
o.append(c.tag(3, 10, "저장소 파일 받기", TIME))
o.append(c.mark(3, 11, "astral-sh/setup-uv@v10.4.2", TIME))
o.append(c.tag(3, 11, "uv 설치", TIME))
o.append(c.band(4, 12, 15, A, 0.2))
o.append(c.tag(4, 12, "Ollama가 응답하면 모델 받기", A))
o.append(c.band(5, 16, 17, OK, 0.2))
o.append(c.mark(5, 17, "run_eval.py", OK))
o.append(c.tag(5, 16, "1로 끝나면 PR에 빨간 X", ERR))
o.append(caption(200 + c.h + 40, "uses는 남이 만든 단계를 가져다 쓰고, run은 터미널 명령을 실행해요.", 6))
d.save("yaml_steps", o, "두 번째 job인 eval이에요. needs에 changes를 적어서 changes가 끝난 뒤에 시작하고, if 조건 때문에 yes일 때만 실행돼요. services에는 함께 실행할 컨테이너를 적어요. Docker 과목에서 쓴 컨테이너와 같은 방식이고, 여기서는 Ollama가 배포하는 이미지를 켜요. steps는 위에서부터 차례로 실행되고, 하나라도 실패하면 거기서 멈춰요. uses는 남이 만들어 둔 단계를 가져다 쓰는 줄이에요. actions/checkout은 저장소 파일을 받고, astral-sh/setup-uv는 uv를 설치해요. 골뱅이 뒤는 버전인데, setup-uv에는 v10처럼 앞자리만 적는 태그가 없어서 v10.4.2까지 적어요. 모델 받기 단계의 첫 줄은 2초 간격으로 Ollama에 요청을 보내면서 응답을 기다려요. 컨테이너가 켜져도 그 안의 Ollama는 몇 초 뒤에야 요청을 받기 때문이에요. 마지막 단계에서 run_eval.py가 1로 끝나면 eval 전체가 실패해요. 이 파일은 문법과 단계별 명령만 확인했고, GitHub에서 실행해 보지는 않았어요.")

o = d.page("ci_flow", "4. PR마다 평가하기", "검사를 통과해야 병합되게 저장소를 설정해요")
STEPS_ = [("PR 열기", "config.py를 v3로 변경", SET), ("changes", "config.py가 바뀜 → yes", Q), ("Ollama 켜기", "services", TIME),
          ("모델 받기", "curl /api/pull", A), ("run_eval.py", "60% < 80%", ERR)]
for k, (h, s_, col) in enumerate(STEPS_):
    y = 220 + k * 120
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:96px;top:{y}px;width:880px;height:96px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:24px;padding:0 24px">'
             + p(f"width:340px;flex:none;font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(h))
             + p(f"font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(s_)) + '</div>')
o.append(arrow(986, 748, 1100, 748, ERR, 2, 4, 16))
o.append(nbox(1110, 460, 714, 336, "exit 1 → 빨간 X", ERR, "changes와 eval을 병합 조건으로 정하면 병합할 수 없어요", order=2, fs=40))
o.append(caption(860, "실행 순서를 그린 그림이고, 실제 실행 화면은 아니에요.", 3))
d.save("ci_flow", o, "v3로 바꾼 PR을 올렸다고 생각하고 순서를 따라가 볼게요. config.py가 바뀌었으니 changes가 yes를 남기고 eval이 시작돼요. GitHub의 리눅스 컴퓨터에서 Ollama를 켜고 모델을 받은 다음 run_eval.py를 실행해요. 60%라서 1로 끝나고 PR에 빨간 X가 붙어요. 그런데 빨간 X만으로는 병합을 막지 못해요. 저장소의 브랜치 보호 설정에서 changes와 eval을 반드시 통과해야 하는 검사로 정해야 해요. 프롬프트를 바꾸지 않은 PR에서는 eval을 건너뛰고, GitHub는 if로 건너뛴 job을 성공으로 처리해서 병합을 막지 않아요. on 아래에 paths를 적어 정한 파일이 바뀔 때만 실행하는 방법도 있는데, 병합 조건으로 정한 검사에는 쓰면 안 돼요. 실행되지 않은 검사가 대기 상태로 남아서, 프롬프트와 상관없는 PR까지 병합하지 못해요. 클라우드 모델로 평가하는 회사라면 API 키는 저장소의 Secrets에 저장하고, 평가할 때마다 나오는 요금도 확인해요.")

# =====================================================================================================================
# part 5
# =====================================================================================================================
o = d.page("replies", "5. 심판 모델 확인하기", "답글 여덟 개를 사람이 먼저 판정해요")
JUDGE = src("judge_vs_human.py", 10, 12)
c = Code(96, 200, 1728, JUDGE, title="judge_vs_human.py · 심판에게 주는 기준", lang="py", fs=22, sid="replies")
o.append(c.html())
ry = 200 + c.h + 30
for k, item in enumerate(REPLIES):
    y = ry + k * 62
    o.append(f'<div{rise(1)}{DELAY(k * 60)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:58px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:24px">'
             + p(f"width:120px;flex:none;font-size:24px;font-weight:900;color:{HUM};white-space:nowrap", "사람 " + ("O" if item["human"] else "X"))
             + p(f"font-size:24px;color:{INK};white-space:nowrap", e(item["reply"])) + '</div>')
d.save("replies", o, "리뷰 분류는 정답이 한 단어라서 글자가 같은지만 비교하면 돼요. 관리자가 리뷰에 다는 답글은 잘 쓴 글이 하나로 정해지지 않아서 그렇게 채점하지 못해요. RAG 7강처럼 다른 모델에게 기준을 주고 채점을 맡기는데, 이 모델을 심판이라고 불러요. 심판의 점수로 PR을 막기 전에 심판이 제대로 판정하는지부터 확인해야 해요. 그래서 답글 여덟 개를 사람이 먼저 판정했어요. 기준은 심판에게 주는 것과 같아요. 사과하는 말과 무엇을 고칠지가 모두 있으면 O예요. 앞으로 더 노력할게요처럼 무엇을 할지 적지 않은 답글은 X예요. 사람 판정은 강의를 만들 때 붙인 값이라 수업에서 함께 다시 판정해 봐도 좋아요.", part=("p5", "심판 모델 확인하기"))

o = d.page("judge_code", "5. 심판 모델 확인하기", "심판과 사람의 판정을 비교하는 코드")
c = Code(96, 200, 1728, src("judge_vs_human.py", 15, 36), title="judge_vs_human.py", lang="py", fs=20, sid="judge_code")
o.append(c.html())
o.append(c.mark(1, 1, "reason: str", A))
o.append(c.mark(1, 2, "good: bool", A))
o.append(c.tag(1, 2, "이유를 먼저 쓰고 판정해요", A))
o.append(c.mark(2, c.find("format="), "format=Verdict.model_json_schema()", SET))
o.append(c.mark(3, c.find("same ="), 'verdict.good == item["human"]', HUM))
o.append(c.mark(3, c.find("agree += same"), "agree += same", HUM))
o.append(c.tag(3, c.find("agree += same"), "참은 1, 거짓은 0으로 더해요", HUM))
d.save("judge_code", o, "judge_vs_human.py는 답글을 하나씩 심판에게 보내 판정을 받고 사람의 판정과 비교해요. LLM API와 프롬프팅 5강에서 배운 것처럼 format에 Pydantic 모델의 스키마를 넘겨서 정해진 형식으로 답을 받아요. Verdict에는 reason이 good보다 앞에 있어요. 모델은 글을 앞에서부터 만들기 때문에, 이 순서로 두면 이유를 먼저 적고 그 내용에 이어서 판정해요. same은 두 판정이 같으면 True예요. 파이썬은 True를 1, False를 0으로 계산하니 agree += same으로 같은 개수를 셀 수 있어요. 판정이 다르면 심판이 적은 이유도 출력해요.")

L3 = O("172-03").split("\n")
o = d.page("judge_out", "5. 심판 모델 확인하기", "여덟 개 가운데 일곱 개가 같았어요")
short = [l for l in L3 if not l.startswith("      심판의 이유")]
rows = [("cmd", "uv run judge_vs_human.py")] + [(("err" if l.startswith("다름") else "out"), l) for l in short]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 34), title="터미널 · 심판이 적은 이유는 다음 장에", sid="judge_out")
o.append(t.html())
for i, (k, s_) in enumerate(t.rows):
    if s_.startswith("같음"):
        o.append(t.mark(1, i, "같음", OK))
o.append(t.mark(2, 5, "사람 X 심판 O", ERR))
o.append(t.box(3, len(t.rows) - 1, "일치 7/8", lt(HUM), pad=6))
o.append(caption(200 + t.h + 50, "여덟 개뿐이라 하나만 달라도 일치율이 12.5%p 움직여요.", 3))
d.save("judge_out", o, "심판과 사람의 판정이 여덟 개 가운데 일곱 개에서 같았어요. 이 비율을 일치율이라고 하고, 여기서는 약 88%예요. 더 노력할게요처럼 무엇을 할지 적지 않은 답글은 둘 다 X로, 출고 횟수나 설명서처럼 무엇을 고칠지 적은 답글은 둘 다 O로 판정했어요. 다른 것은 포장 테이프 답글 하나예요. 사람은 X, 심판은 O를 줬어요. 88%라고 하면 높아 보이지만 답글이 여덟 개뿐이라 하나만 달라져도 크게 바뀌어요. 판정이 다른 답글도 직접 읽어 봐야 해요. 심판이 적은 이유는 길어서 이 화면에서 뺐고 다음 장에서 읽어요.")

o = d.page("disagree", "5. 심판 모델 확인하기", "심판이 사과 없는 답글을 통과시켰어요")
BAD = next(i for i, l in enumerate(L3) if l.startswith("다름"))
assert sum(l.startswith("다름") for l in L3) == 1 and "사람 X 심판 O" in L3[BAD]
reply = L3[BAD].split("  ", 2)[2]
why_ = L3[BAD + 1].split("심판의 이유: ")[1]
o.append(stack(96, 200, 1728, [para(e(reply), 1, size=36, color=Q),
                               bubble_flow(why_, who="심판 O · 사람 X · 심판이 적은 이유", color=A, order=2, fs=33)], 22))
JT = [["O 4개 (좋은 답글)", "4개", "0개"], ["X 4개 (부족한 답글)", "1개", "3개"]]
o.append(table(96, 620, 1728, [("사람의 판정", 720), ("심판이 O를 준 답글", 504), ("심판이 X를 준 답글", 504)], JT, fs=32, rowh=84,
               colors={(0, 1): OK, (1, 1): ERR, (1, 2): OK}, attrs=rise(3)))
o.append(caption(890, "일치율은 88%인데, 부족한 답글 넷 가운데 하나가 통과했어요.", 4))
d.save("disagree", o, "판정이 달랐던 답글과 심판이 적은 이유를 그대로 옮겼어요. 답글에는 마음에 와닿아요라고만 적혀 있고 사과하는 말은 없어요. 그런데 심판은 이 말을 사과로 읽고 O를 줬어요. 아래 표는 여덟 개를 사람의 판정에 따라 나눈 거예요. 좋은 답글 넷은 심판도 모두 O를 줬어요. 부족한 답글 넷 가운데 하나는 심판이 O를 줬어요. PR을 막는 데 쓰려면 부족한 답글을 잡아내는 것이 중요한데, 넷 가운데 하나를 놓쳤어요. 그래서 일치율과 함께, 좋은 답글을 막았는지 부족한 답글을 통과시켰는지도 세요. 고칠 곳도 여기서 찾아요. 심판에게 주는 기준에 마음에 와닿아요는 사과가 아니라는 예를 더하고 다시 재 볼 수 있어요.")

o = d.page("use_judge", "5. 심판 모델 확인하기", "심판 점수를 통과 기준으로 쓰기까지의 순서")
UJ = [("아직 확인 중일 때", "사람이 먼저 읽을 답글을 고르는 데 써요", "심판이 X를 준 답글부터 읽고, O를 준 것도 몇 개 골라 읽어요", A),
      ("기준을 고친 뒤", "사람의 판정과 다시 비교해요", "고칠 때 보지 않은 답글도 함께 넣어요", SET),
      ("팀이 정한 비율을 넘으면", "PR의 통과 기준에 넣어요", "최저 점수를 정하고 쓰던 버전과 비교해요", OK)]
for k, (when, what, how, col) in enumerate(UJ):
    y = 230 + k * 190
    o.append(f'<div{rise(1 + k)}{DIM("uj")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:160px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:36px">'
             + p(f"width:460px;flex:none;font-size:34px;font-weight:900;color:{col};white-space:nowrap", e(when))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(what))
             + p(f"font-size:26px;color:{SUB};word-break:keep-all", e(how)) + '</div></div>')
o.append(caption(840, "심판의 모델이나 프롬프트를 바꾸면 사람의 판정과 다시 비교해요.", 4))
d.save("use_judge", o, "심판을 바로 PR의 통과 기준으로 쓰면 부족한 답글을 쓰는 프롬프트가 통과하거나 멀쩡한 프롬프트가 막힐 수 있어요. 그래서 처음에는 사람이 먼저 읽을 답글을 고르는 데 써요. 심판이 X를 준 답글부터 읽되, 오늘처럼 부족한 답글에 O를 줄 수도 있으니 O를 받은 답글도 몇 개 골라 읽어요. 심판에게 주는 기준을 고쳤으면 사람이 판정한 답글로 다시 비교해요. 고칠 때 본 답글로만 재면 실제보다 좋게 나오니까 처음 보는 답글을 함께 넣어요. 몇 퍼센트부터 통과 기준으로 쓸지는 정해진 값이 없어요. 틀린 판정이 나왔을 때 생기는 피해를 생각해서 팀이 정해요. 심판의 모델이나 프롬프트를 바꿨을 때도 이 비교를 다시 해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["실행할 때마다 점수가 달라요", "temperature가 0이 아니거나 seed가 없어요", "둘 다 고정하고 모델과 Ollama 버전도 적어요"],
           ["맞는 답인데 틀렸다고 나와요", "모델이 \"섞임.\"처럼 마침표나 빈칸을 붙였어요", ".strip().strip(\".\")으로 지우고 비교해요"],
           ["검사가 Pending에서 끝나지 않아요", "병합 조건으로 정한 워크플로에 paths를 적었어요", "paths를 빼고 changes처럼 job 안에서 확인해요"],
           ["curl: (7) Failed to connect to localhost port 11434", "Ollama가 아직 응답하지 않아요", "버전이 이어서 나오면 정상이에요. 계속 나오지 않으면 이미지와 포트를 확인해요"],
           ["심판 결과에서 ValidationError", "format=을 빠뜨려서 답이 JSON이 아니에요", "format=Verdict.model_json_schema()"]],
          "실습하다가 만날 수 있는 증상이에요. 실행할 때마다 점수가 달라지면 프롬프트 때문에 바뀐 것인지 알 수 없으니 첫 번째 줄부터 확인해요. 두 값을 고정해도 모델이나 Ollama 버전이 바뀌면 답이 달라질 수 있어요. 세 번째와 네 번째는 GitHub Actions에서만 생기는 문제라, 내 저장소에 올려서 실행할 때 찾아보면 돼요.", cols=(("메시지·증상", 500), ("원인", 620), ("해결", 608)), fs=27, rowh=118)
d.recap([("정답이 하나인 일을 채점할 때", "평가셋", 'data/reviews.json의 review와 label', SET),
         ("프롬프트를 바꿀 때", "config.py", "BASELINE에 쓰던 버전, CURRENT에 새 버전", SET),
         ("점수가 기준보다 낮을 때", "sys.exit(1)", "if current < MIN_SCORE: sys.exit(1)", ERR),
         ("종료 코드를 확인할 때", "echo $?", "0이면 통과, 1이면 실패", OK),
         ("PR마다 평가할 때", "pull_request", "on: pull_request, 필요 없으면 if로 건너뛰기", TIME),
         ("심판 모델을 쓰기 전에", "일치율", "agree += same  →  7/8", HUM)],
        "다음 강의에서는 개인정보를 가리고, 다른 고객의 주문을 보지 못하게 서버에서 권한을 확인해요.",
        "오늘 배운 것을 쓰는 상황별로 정리했어요. 정답이 하나인 일은 평가셋으로 점수를 내요. 프롬프트를 바꿀 때는 새 파일을 만들고 config.py의 두 줄을 함께 고쳐요. 점수가 최저 점수나 쓰던 버전보다 낮으면 sys.exit(1)로 끝내고, GitHub Actions가 그 번호로 PR의 통과와 실패를 표시해요. 정답이 여러 가지인 글은 심판 모델로 채점하되 사람의 판정과 먼저 비교해요. 회사에서는 실제 리뷰 가운데 틀린 것을 평가셋에 계속 더하고, 새로 틀린 리뷰를 PR에서 함께 확인해요.")
d.cheatsheet("평가를 자동으로 실행하는 코드와 용어",
             ("코드와 명령", OK, [("sys.exit(1)", "실패로 끝내기 (끝까지 실행되면 0)"), ("echo $?", "바로 앞 명령의 종료 코드 보기"), ("f\"{0.8:.0%}\"", "80%로 출력하기"),
                              ("on: pull_request", "PR을 올릴 때 실행하기"), ("needs: + if:", "앞 job의 결과로 실행할지 정하기"), ("services:", "검사할 때 컨테이너 함께 켜기")]),
             ("용어", SET, [("회귀", "전에 되던 기능이 고친 뒤 안 되는 것"), ("평가셋", "문제와 정답을 모아 둔 파일"), ("최저 점수", "어떤 버전이든 받아야 하는 점수"),
                           ("종료 코드", "0이면 성공, 0이 아니면 실패"), ("CI", "코드를 올릴 때마다 자동으로 검사하기"), ("일치율", "심판과 사람의 판정이 같은 비율")]),
             "왼쪽은 오늘 쓴 코드와 명령이고 오른쪽은 처음 나온 용어예요. CI는 지속적 통합의 줄임말로, 코드를 올릴 때마다 정해 둔 검사를 자동으로 실행하는 것을 말해요. 클라우드 모델로 평가할 때 API 키는 코드에 적지 않고 저장소의 Secrets에 저장해요.", kw=(360, 300))

PARTS = [("Lightbulb", Q, "섞임이 빠진 프롬프트", "regress", "big"), ("Code", OK, "점수로 통과와 실패 정하기", "dataset", "exit_code"), ("Warning", ERR, "틀린 리뷰 읽기", "v3_out", "wrong_items"),
         ("Settings", TIME, "PR마다 평가하기", "yaml_on", "ci_flow"), ("Chat", A, "심판 모델 확인하기", "replies", "use_judge")]
WANT = ["cover", "toc", "regress", "by_hand", "big", "dataset", "config", "run_code", "pass_out", "exit_code", "v3_out", "wrong_items",
        "yaml_on", "yaml_steps", "ci_flow", "replies", "judge_code", "judge_out", "disagree", "use_judge", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 프롬프트를 한 줄로 줄였을 때 어떤 리뷰를 틀리는지 봐요. 2파트에서는 정답이 있는 리뷰로 점수를 내고 통과와 실패를 종료 코드로 알리는 프로그램을 만들어요. 3파트에서는 점수가 떨어진 프롬프트를 평가하고 틀린 리뷰에서 원인을 찾아요. 4파트에서는 GitHub Actions 파일을 읽으며 PR마다 평가를 실행하는 방법을 배워요. 5파트에서는 글을 채점하는 심판 모델의 판정을 사람의 판정과 비교해요.")
