# Slides of 풀스택 코드 구조 3강, parts 4 to 6 and the wrap-up. Run through gen.py after slides1.py.

# =====================================================================================================================
# Part 4: write the place down
# =====================================================================================================================
P4 = "4. 규칙의 자리를 적어 두기"
AG = F["AGENTS.md"]
o = [sec("agents")] + head(P4, "코드만 봐서는 모르는 약속을 세 줄로 적어요")
ed = Ed(96, 196, 1728, AG, "AGENTS.md", 29, 1, None, "", folder="cafe-layers", lang="MD", min_fs=20)
o.append(ed.html())
for k, (i_, n_, t_, c_) in enumerate(((2, "check_order", "규칙의 자리와, 그 파일이 몰라야 하는 것", RULE), (3, "order_store.py", "주문 SQL의 자리와, 새 주문이 지나갈 길", STORE), (4, "uv run pytest -q", "고친 뒤 스스로 확인하는 명령", COST))):
    o.append(ed.under(k + 1, i_, n_, lt(c_)))
    o.append(note_box(96, ed.top + ed.h + 56 + k * 92, 1728, b(("첫째", "둘째", "셋째")[k] + " 약속 ", c_) + t_, c_, k + 1, 33))
o.append(why("에이전트는 지난번 일을 기억하지 못해요. 이 파일은 시작할 때마다 읽으니 같은 말을 다시 안 해도 돼요."))
W("agents", o, "규칙의 자리를 AGENTS.md에 세 줄로 적어요. 하네스 2강에서 배운 규칙 파일이에요. Claude Code는 CLAUDE.md를 먼저 찾고, 없으면 AGENTS.md를 읽어요. Codex 같은 다른 도구도 AGENTS.md를 읽어서 이 이름을 썼어요. 첫째 약속은 규칙의 자리예요. 파일 이름과 함수 이름을 함께 적어서 찾을 필요가 없게 했어요. 둘째는 주문 SQL의 자리와, 웹이든 전화든 새 주문은 place_order를 지나간다는 약속이에요. 메뉴의 SQL은 1강에서 그대로 두기로 해서 menus.py에 있어요. 셋째는 고친 뒤 확인하는 명령이에요. 이 세 줄은 동료가 새로 왔을 때 해 줄 말과 같아요.")

o = [sec("whatwrite")] + head(P4, "규칙 파일은 비용이 늘고, 도움은 작았어요")
WR = [["규칙은 order_rules.py에만 더해요", "적어요", "코드만 읽어서는 약속인지 알 수 없어요"], ["고친 뒤 uv run pytest -q", "적어요", "명령은 프로젝트마다 달라요"],
      ["파일 스무 개의 목록과 설명", "안 적어요", "파일을 열면 보여요. 바뀌면 틀린 글이 돼요"], ["깔끔한 코드를 써요", "안 적어요", "무엇을 하라는지 알 수 없어요"]]
o.append(table(96, 190, 1728, [("이런 말", 620), ("", 220), ("까닭", 888)], [[e(c) for c in r] for r in WR], 31, 98, attrs=STAGGER(1, 110), colors={(0, 1): RULE, (1, 1): RULE, (2, 1): RED, (3, 1): RED}))
o.append(txt(96, 716, "규칙 파일이 있을 때와 없을 때를 잰 연구", 27, SUB, weight=700, order=2))
for k, (t_, v_, d_, c_) in enumerate((("사람이 쓴 파일", "+4%", "성공률, 평균 (Claude Code는 그대로)", RULE), ("모델이 만든 파일", "조금 내려가요", "성공률, 평균", RED), ("둘 다", "비용이 늘어요", "많게는 20% 안팎", COST))):
    xx = 96 + k * 584
    o.append(f'<div{rise(2)}{DELAY(k * 120)} style="position:absolute;left:{xx}px;top:768px;width:560px;height:180px;box-sizing:border-box;border-top:6px solid {c_};background:#FFFFFF;padding:22px 28px">' + p(f"font-size:27px;color:{SUB}", t_) + p(f"font-size:44px;font-weight:900;line-height:1.35;color:{c_}", v_) + p(f"font-size:24px;color:{SUB}", d_) + '</div>')
W("whatwrite", o, "규칙 파일에는 꼭 필요한 것만 적어요. 한 줄 한 줄이 매번 대화 창에 들어가니까요. 적을 것은 코드만 봐서는 알 수 없는 약속과 명령이에요. 파일 목록은 에이전트가 직접 볼 수 있고, 파일이 하나만 바뀌어도 틀린 글이 돼요. 아래 숫자는 2026년 2월에 나온 연구 Evaluating AGENTS.md의 결과예요. 사람이 쓴 규칙 파일은 성공률을 평균 4%쯤 올렸어요. 도구마다 달라서 Claude Code에서는 오르지 않았어요. 모델에게 만들게 한 파일은 성공률이 조금 내려갔어요. 비용은 사람이 쓴 쪽이 많게는 19%, 모델이 만든 쪽이 20에서 23% 늘었어요. 파이썬 레포로만 잰 결과이고, 파일이 있을 때와 없을 때를 견준 것이지 길이를 바꿔 가며 잰 것은 아니에요.")

o = [sec("request_gate")] + head(P4, "AGENTS.md는 부탁이에요. 지켰는지는 따로 확인해야 해요")
for k, (yy, t_, f_, steps_, c_, end_) in enumerate(((210, "부탁", "AGENTS.md", ("모델이 읽어요", "모델이 정해요"), COST, "따를 때도, 놓칠 때도 있어요"), (560, "강제", "test_layers.py + 훅", ("파일을 고쳐요", "프로그램이 검사해요"), RULE, "Edit와 Write로 고치면 검사해요"))):
    d_ = k + 1
    o.append(f'<div{rise(d_)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:310px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border-left:12px solid {c_}"></div>')
    o.append(txt(146, yy + 34, t_, 48, c_, weight=900, order=d_)); o.append(txt(276, yy + 48, f_, 29, INK, weight=700, order=d_, attrs=""))
    for j, s_ in enumerate(steps_):
        xx = 146 + j * 480
        o.append(f'<div{fade(d_)} style="position:absolute;left:{xx}px;top:{yy + 140}px;width:390px;height:116px;border-radius:14px;box-sizing:border-box;border:3px solid {LINE};display:flex;align-items:center;justify-content:center">' + p(f"font-size:31px;font-weight:700;color:{INK}", s_) + '</div>')
        o.append(arrow(xx + 402, yy + 198, xx + 468, yy + 198, GRAY, d_, 5, 18))
    o.append(txt(1124, yy + 174, end_, 34, c_, weight=900, order=d_))
W("request_gate", o, "글로 적은 약속은 부탁이에요. 하네스 3강에서 나눈 부탁과 강제를 다시 꺼내요. AGENTS.md는 모델이 읽고 따를지 정해요. 큰 모델은 대개 따르지만 늘 그렇지는 않고, 작은 모델은 더 자주 놓쳐요. 강제는 프로그램이 해요. 1강에서 만든 test_layers.py는 규칙 파일이 바깥을 부르는지 검사해요. 이 시험을 훅에 걸면 에이전트가 Edit나 Write 도구로 파일을 고칠 때마다 저절로 돌아요. 터미널 명령으로 고치면 이 훅은 안 돌아요. 다음 파트에서 걸어 봐요.")

# =====================================================================================================================
# Part 5: the test in a hook
# =====================================================================================================================
P5 = "5. 방향 시험을 훅에 걸기"
o = [sec("layers")] + head(P5, "규칙 파일이 FastAPI를 부르면 방향 시험이 실패해요")
e1 = Ed(96, 190, 1000, ["from fastapi import HTTPException", "", "MAX_QTY = 10"], "order_rules.py", 29, 1, None, "", folder="cafe-layers", lang="PY")
o.append(e1.html())
o.append(e1.boxw(1, 0, "fastapi", RED))
o.append(note_box(1140, 206, 684, "규칙 파일 맨 위에 " + m("fastapi", RED) + "를 부르는 줄을 일부러 넣었어요. 안쪽은 바깥쪽을 몰라야 하는데 알게 됐어요", RED, 1, 29))
ls = clean(SC["layers_bad"][0]["out"]).split("\n")
keep = [next(l for l in ls if l.startswith("E       AssertionError")), next(l for l in ls if l.startswith("FAILED")), ls[-1]]
keep[1] = keep[1].split(" - ")[0]
t1 = T(96, e1.top + e1.h + 30, 1728, [("cmd", SC["layers_bad"][0]["cmd"]), ("dim", "(가운데 줄은 줄였어요)"), ("err", keep[0]), ("err", keep[1]), ("err", keep[2])], 32, "터미널 · cafe-layers", fade(2))
o.append(t1.html())
o.append(t1.under(2, 2, "{'fastapi'}", lt(OR)))
o.append(caption(t1.top + t1.h + 40, "시험은 사람이 돌려야 알 수 있어요. 에이전트가 고칠 때마다 저절로 돌게 해요", 3, size=35))
W("layers", o, "1강에서 만든 방향 시험을 다시 써요. test_layers.py는 파일을 실행하지 않고 import 줄만 읽어요. 규칙 파일에 fastapi를 넣으면 바로 실패하고, 무엇이 문제인지 {'fastapi'}라고 알려 줘요. 0.1초도 안 걸려서 자주 돌려도 부담이 없어요. 다만 누군가 pytest를 쳐야 돌아요. 에이전트가 잊으면 그냥 지나가요. 다 봤으면 넣은 두 줄을 지워요." + REALN)

CL = F["check_layers.py"]
o = [sec("hookcode")] + head(P5, "훅은 고친 파일을 받아 시험을 돌리고, 틀리면 2로 끝내요")
ed = Ed(96, 186, 1140, CL, "check_layers.py", 25, 1, None, "", folder="cafe-layers › .claude › hooks", lang="PY", min_fs=18)
o.append(ed.html())
o.append(ed.lsp(1, ed.find("json.load"), 1, DOOR)); o.append(ed.lsp(2, ed.find("if not event"), 2, GRAY)); o.append(ed.lsp(3, ed.find("run = ["), 2, RULE)); o.append(ed.lsp(4, ed.find("if test.returncode"), 4, RED)); o.append(lspot_off(5))
for k, (t_, c_, y_) in enumerate(((m("sys.stdin", DOOR) + "<br>Claude Code가 방금 쓴 도구와 파일을 JSON으로 넘겨줘요", DOOR, 210), ("파이썬 파일이 아니면 볼 것이 없으니 " + m("0", GRAY) + "으로 끝내요", GRAY, 384), (m("--noconftest", RULE) + "<br>데이터베이스를 준비하는 conftest.py를 건너뛰어요", RULE, 520), (m("2", RED) + "로 끝내면 " + m("stderr", RED) + "에 쓴 글이 모델에게 돌아가요", RED, 694))):
    o.append(note_box(1280, y_, 544, t_, c_, k + 1, 27))
o.append(why("실패한 까닭과 볼 곳을 함께 적어야, 글을 받은 모델이 다시 고칠 수 있어요.", 5))
W("hookcode", o, "훅은 정한 때마다 도는 작은 프로그램이에요. 하네스 3강의 block_rm.py와 모양이 같아요. 표준 입력으로 받은 JSON에서 고친 파일의 이름을 꺼내요. md나 json 파일을 고쳤을 때는 돌릴 필요가 없어서 바로 끝내요. 그다음 1강의 방향 시험만 돌려요. --noconftest는 conftest.py를 읽지 말라는 pytest 옵션이에요. import만 보는 시험이라 데이터베이스가 필요 없어요. --tb=line은 실패를 한 줄로 줄여요. 이 글이 모델의 대화 창에 들어가니 짧을수록 좋아요. 종료 코드 2가 약속이에요. 2로 끝나면 표준 오류에 쓴 글을 모델이 읽어요.")

o = [sec("settings")] + head(P5, "파일을 고친 직후에 이 훅을 돌리라고 적어요")
ed = Ed(96, 184, 1728, F["settings.json"], "settings.json", 22, 1, None, "", folder="cafe-layers › .claude", lang="JSON", min_fs=16)
o.append(ed.html())
o.append(ed.boxw(1, ed.find("PostToolUse"), '"PostToolUse"', lt(COST)))
o.append(ed.boxw(2, ed.find("Edit|Write"), '"Edit|Write"', lt(DOOR)))
o.append(ed.under(3, ed.find('"command": "cd'), "check_layers.py", lt(RULE)))
o.append(note_box(96, ed.top + ed.h + 30, 552, m("PostToolUse", COST) + "<br>도구가 일을 마친 바로 뒤예요. 하네스 3강의 " + m("PreToolUse", GRAY) + "는 하기 전이었어요", COST, 1, 27))
o.append(note_box(690, ed.top + ed.h + 30, 540, m("Edit|Write", DOOR) + "<br>파일을 고치거나 새로 쓰는 도구일 때만 돌아요", DOOR, 2, 27))
o.append(note_box(1280, ed.top + ed.h + 30, 544, "프로젝트 폴더로 옮겨 간 다음 훅을 돌려요. Windows에서는 Git Bash가 돌려요", RULE, 3, 27))
o.append(caption(ed.top + ed.h + 186, "고친 내용이 있어야 import를 읽을 수 있으니, 이 시험은 고친 뒤에 돌려야 해요", 4, size=34))
W("settings", o, "settings.json에 언제, 어떤 도구 뒤에, 무엇을 돌릴지 적어요. PostToolUse는 도구를 쓴 다음이라는 뜻이에요. rm을 막을 때는 실행하기 전에 막아야 해서 PreToolUse를 썼어요. 이번에는 고친 파일을 읽어야 하니 고친 다음이에요. matcher는 도구 이름이고, 세로줄은 또는이라는 뜻이에요. CLAUDE_PROJECT_DIR은 Claude Code가 넣어 주는 프로젝트 폴더의 경로예요. 에이전트가 다른 폴더로 옮겨 가 있어도 훅은 프로젝트 폴더에서 돌아요. Windows에 Git Bash가 있으면 Claude Code가 그 안에서 이 줄을 실행해요. Windows와 Mac에서는 직접 돌려 보지 못했어요.")

hb = clean(SC["hook_bad"][0]["out"]).split("\n")
hb_keep = [("cmd", SC["hook_bad"][0]["cmd"])] + [("err", l.replace("/Users/haneul/practice/cafe-layers/", "~/practice/cafe-layers/")) for l in hb if "AssertionError: assert" in l and not l.startswith("FAILED")][:1] + [("err", l) for l in hb if l.startswith("방향 시험이")] + [("out", hb[-1])]
o = [sec("hooktry")] + head(P5, "에이전트 없이 훅만 먼저 시험해요")
t1 = T(96, 190, 1728, [("cmd", SC["hook_ok"][0]["cmd"]), ("ok", clean(SC["hook_ok"][0]["out"]))], 25, "터미널 · 그대로일 때")
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 28, 1728, hb_keep[:1] + [("dim", "(가운데 줄은 줄였어요)")] + hb_keep[1:], 25, "터미널 · order_rules.py에 fastapi를 넣었을 때", fade(1))
o.append(t2.html())
o.append(t2.under(2, t2.find("방향 시험이"), "위의 까닭과 AGENTS.md를 보고 다시 고쳐요", lt(OR)))
yy = t2.top + t2.h + 40
for k, (n_, d_, c_) in enumerate((("0", "그냥 지나가요", RULE), ("2", "적은 글이 모델에게 가요. 고친 내용은 그대로 남아요", RED), ("그 밖", "훅이 고장 났어요. 일은 그대로 진행돼요", COST))):
    o.append(f'<div{fade(3)} style="position:absolute;left:{96 + k * 584}px;top:{yy}px;width:560px;height:220px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-top:8px solid {c_};padding:28px 34px;display:flex;flex-direction:column;gap:10px">' + p(f"font-size:46px;font-weight:900;color:{c_}", n_) + p(f"font-size:30px;line-height:1.4;color:{INK};word-break:keep-all", d_) + '</div>')
W("hooktry", o, "훅은 평범한 프로그램이라 에이전트 없이 돌려 볼 수 있어요. echo로 Claude Code가 넘겨줄 JSON을 흉내 내요. echo $?는 바로 앞 프로그램의 종료 코드를 보여 줘요. 그대로일 때는 0이고 아무 말이 없어요. 규칙 파일에 fastapi를 넣고 다시 돌리면 까닭을 적고 2로 끝나요. 이 훅은 고친 다음에 도니까 2로 끝나도 고친 내용이 되돌아가지는 않아요. 글을 읽은 모델이 다시 고쳐야 해요. 경로 앞부분은 짧게 줄여 옮겼어요. 0과 2가 아닌 숫자는 훅이 고장 난 거예요. 그때는 에이전트가 하던 일을 그대로 이어 가니, 훅을 고칠 때마다 이렇게 먼저 확인해요. 시험을 마쳤으면 넣은 두 줄을 지워요." + REALN)


# the run with the local model: tools/demo.py claude
LASTHOOK = "hooktry"
if "claude" in SC:
    exec(open(os.path.join(HERE, "slides_claude.py")).read())
