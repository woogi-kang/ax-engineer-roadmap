"""Generates every slide of "평가를 자동으로" (LLM 운영 3강) and slides/deck.json.

Story: someone shortens the review-sorting prompt to one line (v3) and it still looks fine when tried by hand, but it
gets every mixed review wrong. Part 1 shows that v3, the ten reviews as a person sees them and as the test sees them, and
the big picture (PR, Actions, run_eval.py, exit code). Part 2 builds the gate: the eval set, config.py, run_eval.py,
the passing run and what the exit code means. Part 3 runs the bad prompt (v3 blocked by the floor) and reads the
wrong items. Part 4 reads the GitHub Actions file
and draws what a PR would get. Part 5 measures the LLM judge against human verdicts (6 of 8) and reads the two misses.

Real output: tools/gen_responses.py (README answers, 172-01..03), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on 2026-12-21. The workflow file was only
checked for YAML syntax and never ran on GitHub, so the deck shows the file and a drawn flow, never a run screen.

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
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. temperature 0, seed 7이라 같은 판이면 다시 돌려도 같게 나와요."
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
       chip(1120, 380, "v2 10/10", "#7EE787", rise(1) + DELAY(100), fs=34, bg="#252C3A"),
       chip(1120, 470, "v3  6/10", "#FF8A80", rise(2), fs=34, bg="#252C3A"),
       p(f"position:absolute;left:1440px;top:478px;font-family:{MONO};font-size:34px;font-weight:700;color:#FF8A80", "exit 1", fade(3)),
       p(f"position:absolute;left:1120px;top:590px;font-size:28px;color:#BFC6D4", "기준 80%보다 낮으면 막아요", fade(3))]
d.cover(["평가를", "자동으로"], ["프롬프트를 고칠 때마다 점수를 재고,", "떨어지면 실패로 막아요"], art,
        "오늘은 프롬프트를 고칠 때마다 사람이 손으로 확인하던 일을 파일 하나에 맡겨요. 오른쪽 숫자는 리뷰 열 개를 세 판의 프롬프트로 나눠 본 실제 점수예요. 한 줄짜리 v1은 8개, 뜻을 풀어 쓴 v2는 10개, 짧게 줄인 v3는 6개를 맞혔어요. 점수가 기준보다 낮으면 프로그램이 1로 끝나고, 그 번호를 GitHub Actions가 보고 PR을 막아요. 끝에서는 답글을 채점하는 LLM 심판이 사람과 얼마나 같은지도 재요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("regress", "1. 들어가기", "\"답을 더 짧게\" 하려고 프롬프트를 한 줄로 줄였어요")
c2 = Code(96, 200, 1728, src("prompts/classify_v2.txt"), title="classify_v2.txt · 지금 쓰는 판", lang="txt", fs=36, sid="regress")
c3 = Code(96, 200 + c2.h + 90, 1728, src("prompts/classify_v3.txt"), title="classify_v3.txt · 새로 만든 판", lang="txt", fs=36, sid="regress")
o.append(c2.html())
o.append(f'<div{rise(1)}>' + c3.html() + '</div>')
o.append(arrow(400, 200 + c2.h + 12, 400, 200 + c2.h + 80, SET, 1, 4, 14))
o.append(c3.mark(2, 0, "좋음 또는 나쁨으로만", ERR))
o.append(c2.band(2, 3, 3, OK, 0.25))
o.append(caption(200 + c2.h + 90 + c3.h + 50, "몇 번 써 보면 좋음, 나쁨이 잘 나와요. 섞임이 통째로 빠진 걸 알아챌까요?", 3))
d.save("regress", o, "LLM API와 프롬프팅 4강에서 만든 리뷰 나누기 프롬프트예요. 지금 서비스는 위의 v2를 써요. 좋음, 나쁨, 섞임의 뜻과 ~지만, ~는데 힌트를 적었어요. 누군가 답을 더 짧게 받으려고 아래 v3로 바꿨어요. 한 줄로 줄이다가 섞임을 빼먹었어요. 리뷰 두세 개로 써 보면 좋음과 나쁨은 잘 나와서 그냥 넘어가기 쉬워요. 이렇게 전에 되던 것이 고친 뒤 안 되는 것을 회귀라고 해요. 새로 고친 것만 확인해서는 못 잡고, 옛 문제를 매번 다시 풀어 봐야 잡혀요.", part=("p1", "들어가기"))

o = d.page("by_hand", "1. 들어가기", "열 개를 다 돌리면 v3는 섞임 넷을 모두 틀려요")
for k, item in enumerate(REVIEWS):
    col_, row_ = k % 2, k // 2
    x, y = 96 + col_ * 874, 210 + row_ * 136
    wrong = item["review"] in V3_WRONG
    lab = f"정답 {item['label']} · v3 {V3_WRONG[item['review']]}" if wrong else f"정답 {item['label']} · v3 {item['label']}"
    o.append(reviewcard(x, y, 854, 118, item["review"], lab, ERR if wrong else OK, 1 if not wrong else 2))
o.append(caption(900, "손으로 두세 개 써 볼 때는 초록 카드만 고르기 쉬워요. 빨간 넷은 열 개를 다 돌려야 보여요.", 3))
d.save("by_hand", o, "평가셋 리뷰 열 개에 v3가 실제로 낸 답이에요. 좋음과 나쁨 여섯 개는 모두 맞혔어요. 손으로 써 볼 때 떠오르는 리뷰는 직원이 친절해요, 20분 기다렸어요 같은 분명한 것이라, 이 초록 카드들만 보고 잘 된다고 넘기기 쉬워요. 빨간 카드 넷은 칭찬과 불만이 섞인 리뷰예요. v3에는 섞임이라는 답이 없으니 모두 좋음이나 나쁨으로 몰았어요. 사람이 매번 열 개를 다 돌려 보면 되지만, 프롬프트를 고칠 때마다 그렇게 하다 보면 언젠가 빠뜨려요. 그래서 이 일을 파일 하나에 맡겨요." + RUNN)

o = d.page("big", "1. 들어가기", "PR을 올리면 평가가 돌고, 0이면 통과 1이면 막혀요")
FL = [("프롬프트 고침", "새 파일 + config.py", SET, 96), ("PR", "브랜치에서 올리기", Q, 540), ("GitHub Actions", "llm-eval.yml", TIME, 984), ("run_eval.py", "평가셋 10개", A, 1428)]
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
o.append(caption(820, "GitHub Actions는 출력 글을 읽지 않아요. 프로그램이 끝날 때 남긴 번호 하나만 봐요.", 6))
d.save("big", o, "오늘의 큰 그림이에요. 프롬프트를 고칠 때는 새 파일을 만들고 config.py의 두 줄을 바꿔서 PR을 올려요. PR이 올라오면 GitHub Actions가 GitHub의 컴퓨터를 빌려 run_eval.py를 돌려요. run_eval.py는 평가셋 열 개로 점수를 내고, 기준을 넘으면 0으로, 못 넘으면 1로 끝나요. GitHub Actions는 그 번호만 보고 PR에 초록 체크나 빨간 X를 붙여요. 저장소 설정에서 이 검사를 통과해야 병합할 수 있게 하면, 점수를 떨어뜨린 프롬프트는 들어오지 못해요. 2파트에서 run_eval.py를, 4파트에서 Actions 파일을 봐요.")

# =====================================================================================================================
# part 2: 점수로 막기
# =====================================================================================================================
o = d.page("dataset", "2. 점수로 막기", "평가셋은 리뷰와 정답을 짝지은 목록이에요")
c = Code(96, 200, 1728, src("data/reviews.json"), title="data/reviews.json", lang="json", fs=30, sid="dataset")
o.append(c.html())
for i, item in enumerate(REVIEWS):
    if item["label"] == "섞임":
        o.append(c.mark(1, i + 1, '"label": "섞임"', SET))
o.append(c.tag(1, 3, "섞임 4개", SET))
o.append(c.under(2, 1, '"review": "직원분이 친절해요!"', lt(Q)))
o.append(c.tag(2, 1, "질문", Q))
o.append(why("정답을 미리 적어 두면 사람 없이도 맞았는지 셀 수 있어요", 3))
d.save("dataset", o, "평가셋은 질문과 정답의 묶음이에요. 여기서는 리뷰 열 개마다 사람이 붙인 정답이 있어요. 좋음 셋, 나쁨 셋, 섞임 넷이에요. LLM API와 프롬프팅 6강에서 맞힌 개수를 세던 바로 그 모양이에요. 정답이 파일에 있으니 프로그램이 모델 답과 비교해서 혼자 채점할 수 있어요. 열 개는 수업용이에요. 실제로는 2강에서 확인 필요로 모은 요청, 손님이 신고한 답처럼 운영에서 틀린 사례를 계속 옮겨 담아서 수십, 수백 개로 키워요.", part=("p2", "점수로 막기"))

o = d.page("config", "2. 점수로 막기", "지금 판, 지난 판, 바닥 점수를 한 파일에 적어요")
c = Code(96, 200, 1728, src("config.py"), title="config.py", lang="py", fs=36, sid="config")
o.append(c.html())
o.append(c.mark(1, 1, '"prompts/classify_v2.txt"', SET))
o.append(c.mark(2, 2, '"prompts/classify_v1.txt"', SET))
o.append(c.mark(3, 3, "0.8", OK))
c1 = Code(96, 200 + c.h + 50, 1728, src("prompts/classify_v1.txt"), title="classify_v1.txt · 지난 판", lang="txt", fs=36, sid="config")
o.append(f'<div{rise(2)}>' + c1.html() + '</div>')
o.append(caption(200 + c.h + 50 + c1.h + 50, "숫자 두 개로 막아요. 바닥 MIN_SCORE보다 낮으면 실패, 지난 판보다 낮아도 실패예요.", 3))
d.save("config", o, "config.py는 서비스가 지금 쓰는 프롬프트 파일을 정해요. 프롬프트를 고칠 때는 파일을 덮어쓰지 않고 v3처럼 새 파일을 만들어요. 그리고 두 줄을 함께 바꿔요. 지금까지 쓰던 판을 BASELINE_PROMPT로 옮기고, 새 파일을 CURRENT_PROMPT에 적어요. CURRENT_PROMPT만 바꾸면 두 판 전과 비교하게 돼요. 지금 쓰는 v2가 100%인데 새 판이 90%로 떨어져도, 80%인 v1보다 높다고 통과해요. 아래 v1은 v2 전에 쓰던 한 줄짜리예요. MIN_SCORE 0.8은 이보다 낮으면 안 되는 바닥이에요. 기준을 바닥 하나만 두면 100점이던 것이 81점으로 떨어져도 통과해요. 그래서 지난 판보다 내려가도 막는 두 번째 기준을 같이 둬요. 3파트에서는 v3가 첫 번째 기준에 걸리는 것을 봐요.")

o = d.page("run_code", "2. 점수로 막기", "기준을 못 넘으면 sys.exit(1)로 그 자리에서 끝내요")
c = Code(96, 200, 1728, src("run_eval.py", 23, 45), title="run_eval.py", lang="py", fs=18, sid="run_code")
o.append(c.html())
o.append(c.lsp(1, c.find("def score"), 11))
o.append(c.tag(1, c.find('print(f"  틀림'), "틀린 항목을 찍어요", ERR))
o.append(c.lsp(2, c.find("if current < MIN_SCORE"), 3))
o.append(c.lsp(3, c.find("if current < baseline"), 3))
o.append(lspot_off(4))
for i in (c.find("sys.exit(1)"), c.find("sys.exit(1)", 1)):
    o.append(c.mark(4, i, "sys.exit(1)", ERR))
o.append(c.mark(4, c.find("통과"), 'print(f"통과: {baseline:.0%} → {current:.0%}")', OK))
o.append(why("사람이 출력을 읽지 않아도 끝난 번호 0과 1로 통과와 실패가 갈려요", 5))
d.save("run_code", o, "run_eval.py의 아래쪽이에요. score는 프롬프트 파일 하나로 평가셋을 다 돌려 맞힌 비율을 돌려줘요. 틀린 항목은 리뷰, 기대한 답, 받은 답을 찍어요. 위에서 지난 판과 지금 판을 같은 평가셋으로 재고, 두 기준을 차례로 봐요. 지금 점수가 바닥보다 낮으면 실패 문장을 찍고 sys.exit(1)로 프로그램을 끝내요. 지난 판보다 낮아도 똑같이 끝내요. 둘 다 넘으면 통과를 찍고 끝까지 가요. 끝까지 간 프로그램은 0을 남겨요. 같은 답이 나오도록 classify는 temperature 0과 seed 7로 불러요. 그래야 점수가 오르내린 까닭이 프롬프트라고 말할 수 있어요.")

L1 = O("172-01").split("\n")
o = d.page("pass_out", "2. 점수로 막기", "v2는 10개를 다 맞혀서 0으로 끝났어요")
rows = [("cmd", "uv run run_eval.py")] + out_rows("\n".join(L1[:5])) + [("cmd", "echo $?"), ("ok", L1[6])]
t = Term(96, 200, 1728, rows, fs=36, lh=1.7, title="터미널", sid="pass_out")
o.append(t.html())
o.append(t.rows_band(1, 1, 2, ERR, 0.2))
o.append(t.tag(1, 2, "v1이 틀린 둘, 둘 다 섞임", ERR))
o.append(t.mark(2, 3, "8/10", SET))
o.append(t.mark(2, 4, "10/10", OK))
o.append(t.mark(3, 5, "통과: 80% → 100%", OK))
o.append(t.box(4, 7, "0", lt(OK), pad=6))
o.append(caption(200 + t.h + 50, "점수가 올랐고 바닥도 넘었어요. echo $?는 바로 앞 명령이 남긴 번호를 찍어요.", 4))
d.save("pass_out", o, "지금 설정 그대로 돌렸어요. 먼저 지난 판 v1을 재요. 뷰는 예쁜데 커피가 너무 써요를 나쁨으로, 주차는 불편했지만 디저트가 다 맛있었어요를 좋음으로 나눠서 8개를 맞혔어요. 지금 판 v2는 섞임의 뜻과 힌트 덕분에 10개를 다 맞혔어요. 점수는 컴퓨터마다 조금 달라요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 v1이 7개, v2가 9개라 70%에서 90%로 통과했어요. 바닥 80%도 넘고 지난 판보다 올라서 통과를 찍고 끝까지 갔어요. echo $?는 바로 앞 명령의 종료 코드를 찍는 터미널 명령이에요. 0이 나왔어요. 리뷰가 열 개뿐이라 한 개 차이가 10퍼센트포인트예요. 우연히 오르내리기 쉬우니 실제로는 더 많이 모아요." + RUNN)

L2 = O("172-02").split("\n")
o = d.page("exit_code", "2. 점수로 막기", "끝까지 가면 0, sys.exit(1)이면 1이 남아요")
for k, (title_, code_, col, line_) in enumerate((("v2로 돌렸을 때", "0", OK, L1[4]), ("v3로 돌렸을 때", "1", ERR, L2[-3]))):
    x = 96 + k * 884
    o.append(p(f"position:absolute;left:{x}px;top:220px;font-size:30px;font-weight:700;color:{INK}", title_, fade(1 + k)))
    t = Term(x, 280, 844, [("out", line_), ("cmd", "echo $?"), ("ok" if k == 0 else "err", code_)], fs=30, title="터미널", sid="exit_code")
    o.append(f'<div{rise(1 + k)}>' + t.html() + '</div>')
    o.append(p(f"position:absolute;left:{x}px;top:{280 + t.h + 40}px;width:844px;text-align:center;font-family:{MONO};font-size:120px;font-weight:900;color:{col}", code_, rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:{280 + t.h + 220}px;width:844px;text-align:center;font-size:32px;font-weight:700;color:{col}",
               "잘 끝남, 초록 체크" if k == 0 else "실패, 빨간 X", fade(1 + k)))
o.append(caption(880, "pytest, 린터, 빌드도 모두 이 번호로 통과와 실패를 알려요.", 3))
d.save("exit_code", o, "프로그램은 끝날 때 번호 하나를 남겨요. 종료 코드라고 해요. 0이면 잘 끝남, 0이 아니면 실패라는 약속이에요. run_eval.py가 끝까지 가면 0, sys.exit(1)을 만나면 1이 남아요. 자동 검사 도구는 프로그램이 찍은 글을 읽지 않고 이 번호만 봐요. 그래서 실패 문장을 아무리 잘 써도 번호가 0이면 통과로 보여요. 테스트 도구 pytest, 코드 검사기, 빌드도 모두 같은 약속을 써서, GitHub Actions는 어떤 검사든 같은 방법으로 다뤄요. 오른쪽은 다음 파트에서 볼 v3의 실제 마지막 줄이에요." + RUNN)

# =====================================================================================================================
# part 3: 나빠진 프롬프트
# =====================================================================================================================
o = d.page("v3_out", "3. 나빠진 프롬프트", "v3는 60%라 바닥 80%에 걸려 1로 끝나요")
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
d.save("v3_out", o, "바닥에 걸리는지 보려고 config.py의 CURRENT_PROMPT만 v3로 바꾸고 다시 돌렸어요. 위 두 줄은 지난 판 v1의 결과로 앞과 같아요. 그 아래가 v3예요. 섞임 정답 네 개를 모두 좋음이나 나쁨으로 받아서 10개 중 6개, 60%예요. 바닥 80%보다 낮아서 첫 번째 기준에 걸렸고, 실패 문장을 찍고 1로 끝났어요. 지난 판과 비교하는 줄까지는 가지도 않았어요. PR이었다면 빨간 X가 붙고 병합이 막혔을 거예요. 사람이 v3를 몇 번 써 봤다면 그냥 넘어갔을 수도 있는 변경이에요. 확인이 끝나면 CURRENT_PROMPT를 v2로 되돌려요." + RUNN, part=("p3", "나빠진 프롬프트"))

o = d.page("wrong_items", "3. 나빠진 프롬프트", "틀린 항목을 읽으면 섞임이 빠졌다는 게 보여요")
WR = [[r, "섞임", got] for r, got in V3_WRONG.items()]
o.append(table(96, 220, 1728, [("리뷰", 1100), ("기대", 300), ("v3가 낸 답", 328)], WR, fs=32, rowh=110,
               colors={(i, 1): SET for i in range(4)} | {(i, 2): ERR for i in range(4)}, attrs=STAGGER(1, 90)))
ty = 220 + table_h(WR, 110) + 40
o.append(p(f"position:absolute;left:96px;top:{ty}px;width:1728px;font-size:30px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all",
           f'넷 다 <span style="color:{Q}">~는데</span>, <span style="color:{Q}">~지만</span>으로 이어진 리뷰예요.', rise(2)))
o.append(caption(ty + 90, "점수만 남기면 60%라는 것만 알아요. 틀린 항목을 꼭 같이 찍어요.", 3))
d.save("wrong_items", o, "v3가 틀린 네 줄을 표로 옮겼어요. 기대한 답은 넷 다 섞임이고, v3는 좋음 셋, 나쁨 하나로 답했어요. 리뷰를 보면 넷 다 ~는데나 ~지만으로 칭찬과 불만을 이어 붙였어요. v2에 적어 둔 바로 그 힌트예요. 표를 보는 순간 v3에서 섞임이라는 답 자체가 빠졌다는 걸 알 수 있어요. 점수만 남겼다면 60%라는 것만 알고 어디서 틀렸는지 다시 찾아야 했을 거예요. 그래서 run_eval.py는 틀린 항목을 점수보다 먼저 찍어요. 표의 값은 앞 장 출력의 틀림 줄이에요." + RUNN)

# =====================================================================================================================
# part 4: PR마다 돌리기
# =====================================================================================================================
o = d.page("yaml_on", "4. PR마다 돌리기", "changes가 먼저 보고, 평가할 파일이 바뀐 PR에서만 eval을 돌려요")
c = Code(96, 200, 1728, src(".github/workflows/llm-eval.yml", 3, 21), title="llm-eval.yml", path="project/.github/workflows/", lang="yml", fs=22, sid="yaml_on")
o.append(c.html())
o.append(c.lsp(1, 0, 1))
o.append(c.tag(1, 0, "PR이 올라올 때마다 돌아요", TIME))
o.append(c.lsp(2, 8, 3))
o.append(c.tag(2, 10, "PR을 합친 결과와 합치기 전, 커밋 두 개를 받아요", TIME))
o.append(c.lsp(3, 14, 5))
o.append(c.tag(3, 14, "합치기 전(HEAD~1)과 비교해요", Q))
o.append(c.tag(3, 17, "바뀌었으면 yes를 남겨요", Q))
o.append(c.lsp(4, 5, 2))
o.append(c.tag(4, 6, "다음 장의 eval이 읽을 값", Q))
o.append(lspot_off(5))
o.append(why("화면 글자만 고친 PR에서도 모델을 받고 평가하면 시간만 쓰여요", 5))
d.save("yaml_on", o, "GitHub Actions는 저장소의 .github/workflows 폴더에 있는 YAML 파일을 읽어요. 이 파일은 강의 폴더 안의 예시라서 이 저장소에서는 돌지 않아요. on: pull_request는 PR이 올라올 때 돌라는 뜻이에요. 일을 job이라고 부르고, 이 파일에는 job이 두 개 있어요. 이 장은 첫 번째 changes예요. fetch-depth 2로 PR을 합친 결과와 합치기 전 커밋을 받고, git diff로 둘을 비교해요. 프롬프트, 설정, 평가셋, run_eval.py가 그대로면 no, 바뀌었으면 yes를 남겨요. runs-on은 GitHub가 빌려주는 리눅스 컴퓨터에서 돌라는 뜻이에요. 빌린 컴퓨터에는 그래픽 카드가 없어서 평가가 오래 걸려요. 그래서 꼭 필요한 PR에서만 다음 장의 eval을 돌려요.", part=("p4", "PR마다 돌리기"))

o = d.page("yaml_steps", "4. PR마다 돌리기", "steps가 차례로 돌고, 하나라도 1로 끝나면 실패예요")
c = Code(96, 200, 1728, src(".github/workflows/llm-eval.yml", 23, 40), title="llm-eval.yml", path="project/.github/workflows/", lang="yml", fs=22, sid="yaml_steps")
o.append(c.html())
o.append(c.band(1, 1, 2, Q, 0.2))
o.append(c.tag(1, 2, "changes가 yes를 남겼을 때만 돌아요", Q))
o.append(c.band(2, 4, 8, A, 0.2))
o.append(c.tag(2, 6, "빌린 컴퓨터 옆에 Ollama 컨테이너를 같이 띄워요", A))
o.append(c.mark(3, 10, "actions/checkout@v7", TIME))
o.append(c.tag(3, 10, "저장소 파일 받기", TIME))
o.append(c.mark(3, 11, "astral-sh/setup-uv@v10.4.2", TIME))
o.append(c.tag(3, 11, "uv 설치", TIME))
o.append(c.band(4, 12, 15, A, 0.2))
o.append(c.tag(4, 12, "Ollama가 답할 때까지 기다렸다가 모델 받기", A))
o.append(c.band(5, 16, 17, OK, 0.2))
o.append(c.mark(5, 17, "run_eval.py", OK))
o.append(c.tag(5, 16, "여기서 1이 나오면 PR에 빨간 X", ERR))
o.append(caption(200 + c.h + 40, "uses는 남이 만든 단계를 가져다 쓰는 것, run은 터미널 명령이에요.", 6))
d.save("yaml_steps", o, "두 번째 job인 eval이에요. needs는 changes가 끝난 뒤에 돌라는 뜻이고, if는 changes가 yes를 남겼을 때만 돌라는 조건이에요. services는 빌린 컴퓨터 옆에 컨테이너를 같이 띄워요. Docker와 데이터베이스 과목에서 띄운 것과 같은 Ollama 공식 이미지에, 오늘 쓴 0.40.25 판을 붙였어요. steps는 위에서부터 차례로 돌아요. uses는 남이 만들어 둔 단계를 가져다 쓰는 줄이에요. actions/checkout이 저장소 파일을 받고, astral-sh/setup-uv가 uv를 설치해요. 골뱅이 뒤는 판이에요. setup-uv에는 v10처럼 앞자리만 적은 판이 없어서 v10.4.2까지 다 적어요. run은 그 아래 줄을 터미널 명령으로 돌려요. 모델 받기 단계의 첫 줄은 Ollama가 답할 때까지 2초 간격으로 다시 물어봐요. 컨테이너가 떠도 그 안의 Ollama는 몇 초 늦게 답하거든요. 둘째 줄이 모델을 받으라고 보내요. 평가 돌리기 단계가 run_eval.py를 돌리고, 이 단계가 1로 끝나면 이 일 전체가 실패예요. 판 번호는 2026-12-22에 확인했어요. 이 파일은 아직 GitHub에서 돌려 보지 않았어요. 수업 전에 강사 저장소에서 한 번 돌려 걸린 시간을 확인해요.")

o = d.page("ci_flow", "4. PR마다 돌리기", "실패 검사를 병합 조건으로 걸면 점수를 떨어뜨린 PR은 못 들어와요")
STEPS_ = [("PR 열기", "v3로 바꾼 config.py", SET), ("changes", "config.py가 바뀜 → yes", Q), ("컴퓨터 + Ollama", "services", TIME),
          ("모델 받기", "curl /api/pull", A), ("run_eval.py", "60% < 80%", ERR)]
for k, (h, s_, col) in enumerate(STEPS_):
    y = 220 + k * 120
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:96px;top:{y}px;width:880px;height:96px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:24px;padding:0 24px">'
             + p(f"width:340px;flex:none;font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(h))
             + p(f"font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(s_)) + '</div>')
o.append(arrow(986, 748, 1100, 748, ERR, 2, 4, 16))
o.append(nbox(1110, 460, 714, 336, "exit 1 → 빨간 X", ERR, "changes와 eval을 병합 조건으로 걸면 병합 버튼이 막혀요", order=2, fs=40))
o.append(caption(860, "이 흐름은 그린 그림이에요. 실제 화면은 강사 저장소에서 돌린 뒤 보여 줘요.", 3))
d.save("ci_flow", o, "앞의 v3 장면을 PR로 올렸다고 하고 흐름을 그렸어요. config.py를 바꿨으니 changes가 yes를 남기고 eval이 돌아요. GitHub가 컴퓨터를 빌려주고 옆에 Ollama를 띄워요. 모델을 받고 run_eval.py를 돌리면 60%가 나와서 1로 끝나요. PR 화면에 빨간 X가 붙어요. 저장소 설정의 브랜치 보호에서 changes와 eval을 통과해야 병합할 수 있게 하면, 병합 버튼이 막혀요. 프롬프트를 안 건드린 PR이면 eval을 건너뛰어요. GitHub는 if로 건너뛴 job을 성공으로 쳐서 병합을 막지 않아요. on 아래에 paths를 적어 거르는 방법도 있는데, 병합 조건으로 건 검사에는 쓰지 않아요. 상관없는 PR까지 검사가 대기에 머물러 병합이 막혀요. 회사에서는 Ollama 대신 클라우드 모델 API를 부르는 경우가 많아요. 그때 키는 파일에 쓰지 않고 저장소의 Secrets에 넣어 꺼내요. 평가 한 번마다 비용이 드니 1강처럼 토큰 수도 함께 남겨요. 이 장은 실제 실행 화면이 아니라 그린 그림이에요. 이 워크플로는 GitHub에서 아직 돌려 보지 않았어요.")

# =====================================================================================================================
# part 5: 심판 맞춰 보기
# =====================================================================================================================
o = d.page("replies", "5. 심판 맞춰 보기", "답글처럼 정답이 하나가 아닌 글은 사람 판정부터 붙여요")
JUDGE = src("judge_vs_human.py", 10, 12)
c = Code(96, 200, 1728, JUDGE, title="judge_vs_human.py · 심판 기준", lang="py", fs=22, sid="replies")
o.append(c.html())
ry = 200 + c.h + 30
for k, item in enumerate(REPLIES):
    y = ry + k * 62
    o.append(f'<div{rise(1)}{DELAY(k * 60)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:58px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:24px">'
             + p(f"width:120px;flex:none;font-size:24px;font-weight:900;color:{HUM};white-space:nowrap", "사람 " + ("O" if item["human"] else "X"))
             + p(f"font-size:24px;color:{INK};white-space:nowrap", e(item["reply"])) + '</div>')
d.save("replies", o, "리뷰 나누기는 정답이 낱말 하나라서 같은지만 보면 돼요. 사장님 답글은 정답이 하나가 아니라서 RAG 7강처럼 LLM 심판에게 채점을 맡겨요. 그런데 심판 점수를 통과 기준에 쓰기 전에 심판부터 재야 해요. 그래서 답글 8개에 사람이 먼저 O와 X를 붙였어요. 기준은 위의 심판 프롬프트와 같아요. 사과하는 말과 구체적으로 무엇을 고칠지가 모두 있으면 좋음이에요. 더 노력할게요처럼 무엇을 할지 없는 약속은 구체적이지 않아요. 이 사람 판정은 교안을 만들며 붙인 값이라, 강사가 다시 판정해서 바꿔도 돼요.", part=("p5", "심판 맞춰 보기"))

o = d.page("judge_code", "5. 심판 맞춰 보기", "심판 판정과 사람 판정이 같은 개수를 세요")
c = Code(96, 200, 1728, src("judge_vs_human.py", 15, 36), title="judge_vs_human.py", lang="py", fs=20, sid="judge_code")
o.append(c.html())
o.append(c.mark(1, 1, "reason: str", A))
o.append(c.mark(1, 2, "good: bool", A))
o.append(c.tag(1, 2, "까닭을 먼저 쓰고 판정은 그다음", A))
o.append(c.mark(2, c.find("format="), "format=Verdict.model_json_schema()", SET))
o.append(c.mark(3, c.find("same ="), 'verdict.good == item["human"]', HUM))
o.append(c.mark(3, c.find("agree += same"), "agree += same", HUM))
o.append(c.tag(3, c.find("agree += same"), "참은 1, 거짓은 0으로 더해져요", HUM))
d.save("judge_code", o, "judge_vs_human.py는 답글마다 심판을 불러 판정을 받고 사람 판정과 비교해요. LLM API와 프롬프팅 5강처럼 format에 Pydantic 모양을 줘서 판정을 정해진 모양으로 받아요. Verdict에서 reason을 good보다 앞에 두면, 모델이 까닭을 먼저 쓰고 그 뒤에 판정을 내려요. 모델은 앞에서부터 글을 쓰니 순서가 생각하는 순서가 돼요. same은 심판과 사람이 같으면 참이에요. agree += same은 참을 1, 거짓을 0으로 더해서 같은 개수를 세요. if same일 때 1을 더하는 것과 같아요. 다르면 심판의 까닭까지 찍어서 왜 달랐는지 읽을 수 있게 해요.")

L3 = O("172-03").split("\n")
o = d.page("judge_out", "5. 심판 맞춰 보기", "8개 중 6개가 같아요. 일치율 75%예요")
short = [l for l in L3 if not l.startswith("      심판의 까닭")]
rows = [("cmd", "uv run judge_vs_human.py")] + [(("err" if l.startswith("다름") else "out"), l) for l in short]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 34), title="터미널 · 까닭 줄은 다음 장에", sid="judge_out")
o.append(t.html())
for i, (k, s_) in enumerate(t.rows):
    if s_.startswith("같음"):
        o.append(t.mark(1, i, "같음", OK))
o.append(t.mark(2, 1, "사람 O 심판 X", ERR))
o.append(t.mark(2, 5, "사람 X 심판 O", ERR))
o.append(t.box(3, len(t.rows) - 1, "일치 6/8", lt(HUM), pad=6))
o.append(caption(200 + t.h + 50, "이 심판으로 점수를 내면 넷 중 하나꼴로 틀린 판정이 섞여요.", 3))
d.save("judge_out", o, "심판과 사람 판정을 맞춰 보니 8개 중 6개가 같았어요. 일치율 75%예요. 더 노력할게요, 더 좋은 카페가 될게요처럼 무엇을 할지 없는 답글은 사람도 심판도 X를 줬어요. 2층 좌석 간격, 빨대 채우기처럼 무엇을 고칠지 분명한 답글은 둘 다 O를 줬어요. 다른 건 두 개예요. 진동벨 답글은 사람이 O, 심판이 X를 줬고, 음악 답글은 사람이 X, 심판이 O를 줬어요. 이 심판으로 답글 점수를 내면 넷 중 하나꼴로 틀린 판정이 섞여요. 까닭 줄이 길어서 이 화면에서는 뺐고, 다음 장에서 읽어요." + RUNN)

o = d.page("disagree", "5. 심판 맞춰 보기", "한 번은 너무 깐깐했고, 한 번은 낱말을 대충 넘겼어요")
items = []
for k, i in enumerate((0, 5)):
    reply = L3[i].split("  ", 2)[2]
    why_ = L3[i + 1].split("심판의 까닭: ")[1]
    items.append(para(e(reply), 1 + k * 2, size=36, color=Q))
    items.append(bubble_flow(why_, who=f"심판 {'X' if k == 0 else 'O'} · 사람 {'O' if k == 0 else 'X'} · 심판의 까닭", color=A, order=2 + k * 2, fs=33))
o.append(stack(96, 200, 1728, items, 22))
d.save("disagree", o, "다른 두 건의 심판 까닭을 그대로 옮겼어요. 위는 진동벨 답글이에요. 사과도 있고 고칠 것, 진동벨로 바로 알려 드릴게요도 있어요. 그런데 심판은 언제, 어떻게가 없다며 구체적이지 않다고 했어요. 사람보다 기준을 깐깐하게 읽었어요. 아래는 음악 답글이에요. 마음에 와닿아요는 사과가 아닌데, 심판은 이 말이 불편을 인정하는 사과라고 봤어요. 심판의 답이 ~습니다체인 건 모델이 그렇게 쓴 그대로예요. 이렇게 다른 건을 읽으면 심판 프롬프트의 어느 기준을 고칠지가 보여요." + RUNN)

o = d.page("use_judge", "5. 심판 맞춰 보기", "일치율이 오르기 전까지 심판 점수로는 막지 않아요")
UJ = [("일치율이 낮을 때", "사람이 볼 목록을 고르는 데만 써요", "심판이 X를 준 답글부터 사람이 읽어요", A),
      ("기준을 고친 뒤", "같은 8개로 일치율을 다시 재요", "다른 두 건의 까닭에서 고칠 곳을 찾아요", SET),
      ("일치율이 충분할 때", "통과 기준에 넣어요", "리뷰 나누기처럼 바닥과 지난 판 비교", OK)]
for k, (when, what, how, col) in enumerate(UJ):
    y = 230 + k * 190
    o.append(f'<div{rise(1 + k)}{DIM("uj")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:160px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:36px">'
             + p(f"width:420px;flex:none;font-size:34px;font-weight:900;color:{col};white-space:nowrap", e(when))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(what))
             + p(f"font-size:26px;color:{SUB};word-break:keep-all", e(how)) + '</div></div>')
o.append(caption(840, "심판도 프롬프트예요. 심판을 고칠 때도 사람 판정과 맞춰 보는 평가를 다시 돌려요.", 4))
d.save("use_judge", o, "75%짜리 심판 점수를 PR을 막는 기준으로 쓰면, 멀쩡한 프롬프트가 막히거나 나쁜 프롬프트가 통과할 수 있어요. 그래서 일치율이 낮은 동안에는 심판을 사람이 읽을 목록을 고르는 데만 써요. 심판이 X를 준 답글부터 사람이 읽는 식이에요. 다른 두 건의 까닭을 보고 심판 프롬프트의 기준을 고치고, 같은 8개로 일치율을 다시 재요. 충분히 올라오면 그때 리뷰 나누기처럼 바닥과 지난 판 비교에 넣어요. 몇 퍼센트면 충분한지는 일에 따라 달라서, 틀린 판정이 생겼을 때 얼마나 아픈지로 팀이 정해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["돌릴 때마다 점수가 달라요", "temperature가 0이 아니거나 seed가 없어요", "둘 다 고정하고, 모델과 Ollama 판도 적어 둬요"],
           ["맞는 답인데 틀렸다고 나와요", "모델이 \"섞임.\"처럼 마침표나 빈칸을 붙였어요", ".strip().strip(\".\")으로 다듬고 비교해요"],
           ["검사가 Pending에서 안 끝나고 병합이 막혀요", "병합 조건으로 건 워크플로에 paths를 적었어요", "paths를 빼고 changes처럼 job 안에서 가려요"],
           ["curl: (7) Failed to connect to localhost port 11434", "Ollama가 아직 답하지 않아요", "버전이 이어서 찍히면 정상, 끝까지 안 나오면 이미지 이름을 확인"],
           ["심판 결과에서 ValidationError", "format=을 빠뜨려 JSON이 아니에요", "format=Verdict.model_json_schema()"]],
          "오늘 만날 수 있는 증상이에요. 점수가 흔들리면 평가가 아무것도 막지 못해서, 첫 줄을 먼저 확인해요. 세 번째와 네 번째 줄은 Actions에서 생기는 일이라, 강사 저장소에서 처음 돌릴 때 같이 봐요.", cols=(("메시지·증상", 500), ("원인", 620), ("해결", 608)), fs=27, rowh=118)
d.recap([("정답이 있는 일을 재요", "평가셋", 'data/reviews.json의 review와 label', SET),
         ("판을 바꿀 때", "config.py", "BASELINE에 쓰던 판, CURRENT에 새 판", SET),
         ("기준을 못 넘으면", "sys.exit(1)", "if current < MIN_SCORE: sys.exit(1)", ERR),
         ("끝난 번호를 볼 때", "echo $?", "echo $?", OK),
         ("PR마다 돌릴 때", "pull_request", "on: pull_request, 바뀐 게 없으면 if로 건너뛰기", TIME),
         ("심판을 믿기 전에", "일치율", "agree += same  →  6/8", HUM)],
        "다음 강의에서는 손님 글과 도구 호출을 모델 바깥에서 검사하는 가드레일을 만들어요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 정답이 있는 일은 평가셋으로 점수를 내고, 판을 바꿀 때는 새 파일을 만들어 config.py의 두 줄을 함께 고쳐요. 바닥이나 지난 판보다 낮으면 sys.exit(1)로 끝내고, 그 번호를 GitHub Actions가 PR마다 봐요. 정답이 하나가 아닌 글은 심판을 쓰되, 사람 판정과 일치율부터 재요. 다음 강의에서는 손님 글에 섞여 오는 전화번호와 모델을 속이려는 문장을 모델 바깥에서 막아요.")
d.cheatsheet("평가를 자동으로 돌리는 코드와 낱말",
             ("코드와 명령", OK, [("sys.exit(1)", "실패로 끝내기 (끝까지 가면 0)"), ("echo $?", "앞 명령의 종료 코드"), ("f\"{0.8:.0%}\"", "80%로 찍기"),
                              ("on: pull_request", "PR이 올라올 때 돌기"), ("needs: + if:", "앞 job을 보고 돌릴지 정하기"), ("services:", "검사 컴퓨터 옆에 컨테이너")]),
             ("낱말", SET, [("회귀", "전에 되던 것이 고친 뒤 안 됨"), ("평가셋", "질문과 정답 묶음, 계속 자라요"), ("바닥과 지난 판", "통과 기준 숫자 두 개"),
                           ("종료 코드", "0이면 잘 끝남, 아니면 실패"), ("CI", "올릴 때마다 저절로 도는 검사"), ("일치율", "심판과 사람 판정이 같은 비율")]),
             "왼쪽은 오늘 쓴 코드와 명령, 오른쪽은 오늘 배운 낱말이에요. 클라우드 모델로 평가할 때 키는 저장소 Secrets에 넣어요.", kw=(360, 300))

PARTS = [("Lightbulb", Q, "들어가기", "regress", "big"), ("Code", OK, "점수로 막기", "dataset", "exit_code"), ("Warning", ERR, "나빠진 프롬프트", "v3_out", "wrong_items"),
         ("Settings", TIME, "PR마다 돌리기", "yaml_on", "ci_flow"), ("Chat", A, "심판 맞춰 보기", "replies", "use_judge")]
WANT = ["cover", "toc", "regress", "by_hand", "big", "dataset", "config", "run_code", "pass_out", "exit_code", "v3_out", "wrong_items",
        "yaml_on", "yaml_steps", "ci_flow", "replies", "judge_code", "judge_out", "disagree", "use_judge", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 프롬프트를 한 줄로 줄였다가 옛 문제를 틀리는 장면과 큰 그림이에요. 2파트는 평가셋과 기준 점수로 통과와 실패를 0과 1로 알리는 파일을 만들어요. 3파트는 나빠진 프롬프트가 바닥 점수에 걸리는 것과 틀린 항목을 봐요. 4파트는 GitHub Actions 파일을 읽고, 5파트는 LLM 심판을 사람 판정과 맞춰 봐요.")
