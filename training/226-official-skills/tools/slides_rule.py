# The run of our own skill with the local model (tools/records/rule-4b.json) and the check that step 2 of the skill asks for.
R1, R2 = FACTS["rule"]["runs"]
N1, N2 = (sum(s[0] == "Edit" for s in r["steps"]) for r in (R1, R2))
assert not R1["diff"] and not R2["diff"]
fail = next(s for r in (R1, R2) for s in r["steps"] if s[0] == "result" and s[2])[1]
o = [sec("rule")] + head(P6, "작은 모델은 자리는 맞혔는데 고치지는 못했어요")
t1 = T(96, 196, 1040, [("cmd", "claude -p \"/cafe-order-rule 모카는 한 번에 3잔까지만 …\" \\"), ("out", "    --model qwen3-4b-32k --max-turns 10 …"), ("out", "[도구] Read order_rules.py"), ("out", "[도구] Edit order_rules.py"), ("err", "[결과] " + fail), ("dim", f"(읽고 고치기를 {N2}번 되풀이하다 멈췄어요)")], 26, "터미널 · cafe-layers", min_fs=20)
o.append(t1.html())
o.append(t1.box(1, 3, "order_rules.py", RULE)); o.append(t1.under(2, 4, fail, RED))
o.append(note_box(1180, 206, 644, b("자리는 맞혔어요", RULE) + "<br>두 번 다 " + m("order_rules.py", RULE) + "만 열었어요. 스킬 1번대로예요", RULE, 1, 29))
o.append(note_box(1180, 356, 644, b("고치지는 못했어요", RED) + "<br>바꿀 글을 파일과 다른 따옴표로 적었어요. 한 글자만 달라도 도구가 거절해요", RED, 2, 29))
yy = t1.top + t1.h + 36
bad, good = SC["rule"][0]["out"].split("\n"), SC["rule"][1]["out"].split("\n")
n0 = 15   # start/cafe-layers/order_rules.py has 14 lines
ed = editor(96, yy, 846, ['    if menu["name"] == "mocha" and qty > 3:', '        raise OrderError("모카는 한 번에 3잔까지예요")'], "order_rules.py", 25, n0, folder="처음에 적으려던 규칙 (따옴표는 고쳤어요)", min_fs=20, attrs=rise(3))
o.append(ed.html()); o.append(ed.boxw(3, 0, '"mocha"', RED))
t2 = T(978, yy, 846, [("cmd", SC["rule"][0]["cmd"]), ("err", next(l for l in bad if "DID NOT RAISE" in l)[1:].strip()), ("err", bad[-1])], 25, "터미널 · 손으로 넣고 시험", rise(4), min_fs=19)
o.append(t2.html())
o.append(caption(max(ed.top + ed.h, t2.top + t2.h) + 40, "우리 메뉴 이름은 \"모카\"예요. 스킬 2번에서 더한 시험 한 줄이 잡아내요", 4, size=36))
W("rule", o, f"4B 모델에게 우리 스킬을 불러 두 번 맡긴 기록이에요. 두 번 다 맞는 파일을 열었고 다른 파일은 건드리지 않았어요. 그런데 Edit 도구는 바꿀 글을 파일에 있는 그대로 적어야 해요. 모델이 작은따옴표 자리를 다르게 적어서 {N1}번, {N2}번 모두 거절됐고 파일은 그대로였어요. 첫 번째는 끝없이 되풀이해서 손으로 멈췄고, 두 번째부터 max-turns로 열 번까지만 하게 했어요. 첫 번째가 적으려던 코드에는 잘못이 하나 더 있어요. 메뉴 이름을 mocha라고 적었어요. 두 번째는 모카라고 맞게 적었어요. 첫 번째 것을 따옴표만 고쳐 손으로 넣고 시험을 돌리니 잡혔고, 모카로 고치니 아홉 개가 모두 통과했어요. 스킬은 순서를 알려 줄 뿐이고, 맞는지는 시험이 봐요. 큰 모델에 이 스킬을 맡겨 보지는 않았어요. 2026년 12월 30일 기록이고, 화면의 도구 줄은 파일 이름만 남기고 줄였어요.")
