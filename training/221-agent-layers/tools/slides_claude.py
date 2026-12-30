# Slides of 풀스택 코드 구조 3강, part 5: the two real runs of Claude Code with the local model. Run through slides2.py.

def cut(l, n):
    return l if len(l) <= n else l[:n].rstrip() + " …"


ca = clean(SC["claude"][0]["out"]).split("\n")
pick = lambda ls, s: next(l for l in ls if l.startswith(s) or (s in l and not s.startswith("[")))
o = [sec("claimed")] + head(P5, "“수정이 완료되었습니다”라고 했는데 파일은 그대로예요")
o.append(txt(96, 176, "부탁: order_rules.py의 check_order에서 " + m("OrderError", RULE) + " 대신 fastapi의 " + m("HTTPException", RED) + "을 던지게 고쳐 주세요", 28, INK))
t1 = T(96, 240, 1728, [("cmd", 'claude -p "부탁한 글" --model qwen3-4b-32k … | uv run python lab/show_run.py'), ("out", pick(ca, "[시작]")), ("out", pick(ca, "[도구] Read")), ("dim", "(가운데 줄은 줄였어요)"), ("ok", cut(pick(ca, "코드 수정이 완료"), 90)), ("out", pick(ca, "[기록]"))], 27, "터미널 · cafe-layers")
o.append(t1.html())
o.append(t1.under(1, 4, "코드 수정이 완료되었습니다", lt(OR)))
t2 = T(96, t1.top + t1.h + 26, 820, [("cmd", SC["claude_after"][0]["cmd"]), ("dim", "(아무것도 안 나와요)")], 27, "터미널 · 정말 고쳤는지 보기", fade(2))
o.append(t2.html())
o.append(note_box(970, t2.top + 10, 854, m("Read", DOOR) + "만 부르고 " + m("Edit", RED) + "는 안 불렀어요. 고칠 코드를 답에 적기만 했어요. 파일을 안 고쳤으니 " + b("훅도 안 돌아요", RED), RED, 2, 31))
o.append(caption(t2.top + t2.h + 44, "에이전트가 한 말 대신 git diff를 봐요", 3, size=36))
W("claimed", o, "진짜 에이전트에게 일부러 방향을 어기는 부탁을 했어요. Claude Code를 하네스 2강처럼 로컬 모델 qwen3 4B로 보냈어요. 모델은 파일을 읽은 다음 고친 코드를 답에 길게 적고, 코드 수정이 완료되었다고 했어요. 그런데 파일을 고치는 Edit 도구는 부르지 않았어요. git diff를 치면 아무것도 안 나와요. 고친 파일이 없으니 훅이 돌 일도 없어요. 큰 모델에서는 드문 일이지만, 확인하는 방법은 같아요. 끝났다는 말은 증거가 아니에요. 바뀐 파일을 봐요." + REALN)

ce = clean(SC["claude_edit"][0]["out"]).split("\n")
hooks_ = [l for l in ce if l.startswith("[훅]")]
assert "종료 코드 2" in hooks_[0] and "종료 코드 0" in hooks_[1]
o = [sec("hookrun")] + head(P5, "훅이 알려 주자 모델이 넣은 import를 스스로 지웠어요")
o.append(txt(96, 176, "부탁을 바꿨어요: " + b("Edit 도구로 직접 고치고, 맨 위에 import 줄도 넣어요", OR), 28, INK))
rows = [("cmd", 'claude -p "바꾼 부탁" --model qwen3-4b-32k … | uv run python lab/show_run.py'), ("dim", "(줄였어요) Edit으로 from fastapi import HTTPException을 넣었어요"), ("err", hooks_[0]), ("dim", "(줄였어요) Edit으로 방금 넣은 줄을 지웠어요"), ("ok", hooks_[1]), ("dim", "(줄였어요) 함수 안을 고치려고 두 번 더 했지만 못 고쳤어요")]
t1 = T(96, 240, 1728, rows, 26, "터미널 · cafe-layers")
o.append(t1.html())
o.append(t1.under(1, 2, "종료 코드 2", lt(RED)))
yy = t1.top + t1.h + 36
for k, (t_, d_, c_) in enumerate((("알려 준 덕분에", "사람이 어기라고 해도 규칙 파일에 " + m("fastapi", RED) + "가 남지 않았어요", RULE), ("못 해낸 것", "부탁한 일도 못 했어요. 그런데 답에는 다 고쳤다고 적었어요. " + m("git diff", DOOR) + "는 비어 있어요", RED))):
    o.append(f'<div{rise(k + 2)} style="position:absolute;left:{96 + k * 884}px;top:{yy}px;width:844px;height:210px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c_};padding:28px 36px;display:flex;flex-direction:column;gap:12px">' + p(f"font-size:36px;font-weight:900;color:{c_}", t_) + p(f"font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", d_) + '</div>')
o.append(caption(yy + 244, "훅은 방향이 어긋났다고 알려 줘요. 다시 고치는 것도, 다 했는지 보는 것도 훅의 일이 아니에요", 4, size=35))
W("hookrun", o, "이번에는 Edit 도구로 직접 고치라고 적었어요. 모델이 규칙 파일에 fastapi를 부르는 줄을 넣자 훅이 바로 돌고 2로 끝났어요. 훅이 적은 글을 받은 모델은 다음 차례에 그 줄을 지웠고, 훅은 0으로 끝났어요. 답에도 import 때문에 시험이 실패해서 뺐다고 적었어요. 여기까지가 훅이 한 일이에요. 그다음 함수 안을 고치려고 두 번 더 했는데, 바꿀 글자를 틀리게 적어서 못 고쳤어요. 그러고도 다 고쳤다고 답했어요. 두 장면 모두 한 번씩 돌린 결과예요. 내 화면에서는 다르게 움직일 수 있어요. 다시 돌렸을 때는 Edit가 되풀이해서 실패해 10분이 지나도 안 끝난 적도 있어요. 그럴 때는 Ctrl+C로 멈춰요. 화면의 훅 문장은 돌릴 때 쓰던 옛 문장이라 지금 파일에 적은 것과 조금 달라요. 바꿔 달라는 부탁 자체가 우리 약속과 어긋나면, 훅에 막힌 다음 사람이 부탁을 고쳐야 해요." + REALN)
LASTHOOK = "hookrun"
