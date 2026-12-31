# Slides of 풀스택 코드 구조 3강, part 6 and the wrap-up. Run through gen.py after slides2.py.

P6 = "6. 고친 것은 사람이 검토해요"


def diff_rows(scene, i):
    """The changed lines of a git diff: the hunk's + and - lines, without the file header."""
    r = SC[scene][i]
    return [("cmd", r["cmd"])] + [("ok" if l.startswith("+") else "err", l) for l in clean(r["out"]).split("\n") if re.match(r"[+-](?![+-])", l)]


o = [sec("webonly")] + head(P6, "시험을 모두 통과했는데, 전화로는 모카 5잔이 들어와요")
t1 = T(96, 186, 1728, diff_rows("web_only", 1), 26, "터미널 · 에이전트가 이렇게 고쳤다면", None or "")
o.append(t1.html())
ls = clean(SC["web_only"][2]["out"]).split("\n")
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", SC["web_only"][2]["cmd"]), ("ok", ls[-1])], 26, "터미널 · cafe-layers", fade(1))
o.append(t2.html())
t3 = T(96, t2.top + t2.h + 24, 1728, [("cmd", SC["web_only"][3]["cmd"]), ("out", clean(SC["web_only"][3]["out"]))], 26, "터미널 · 전화로 모카 5잔", fade(2))
o.append(t3.html())
o.append(t3.box(2, 1, clean(SC["web_only"][3]["out"]).split(" ", 1)[1], lt(RED)))
o.append(note_box(96, t3.top + t3.h + 40, 1728, b("방향 시험은 import만 봐요. ", RED) + "규칙이 " + m("orders.py", DOOR) + "에 들어가면 방향은 그대로라서 통과해요. 규칙의 자리가 틀린 것은 사람이 봐야 알아요.", RED, 3, 32))
W("webonly", o, "시험과 훅이 다 잡아 주지는 않아요. 이번에는 에이전트가 규칙을 웹 입구인 orders.py에 넣었다고 해 봐요. 제가 직접 그렇게 고쳐서 돌린 결과예요. 방향 시험도, 주문 시험도 모두 통과해요. orders.py가 fastapi를 부르는 것은 원래 괜찮으니까요. 그런데 전화 주문은 orders.py를 거치지 않아요. 모카 5잔이 그대로 들어가요. 1강 첫 장면으로 돌아간 셈이에요. 주문 번호는 컴퓨터마다 달라요." + REALN)

o = [sec("stat")] + head(P6, "먼저 어느 칸의 파일이 바뀌었는지 봐요")
for k, (sc_, t_, c_, v_) in enumerate((("web_only", "규칙을 더해 달라고 했는데 입구가 바뀌었어요", RED, "까닭을 물어봐요"), ("in_rules", "규칙 파일 하나만 바뀌었어요", RULE, "내용을 읽어요"))):
    xx = 96 + k * 884
    st = clean(SC[sc_][0]["out"]).split("\n")
    tt = T(xx, 196, 844, [("cmd", SC[sc_][0]["cmd"])] + [("out", l.strip()) for l in st], 28, "터미널", fade(k + 1) if k else "")
    o.append(tt.html())
    o.append(tt.under(k + 1, 1, st[0].strip().split(" ")[0], lt(c_)))
    o.append(note_box(xx, tt.top + tt.h + 36, 844, b(t_, c_) + "<br>" + v_, c_, k + 1, 31))
last = SC["in_rules"][3]
t4 = T(96, 600, 1728, [("cmd", last["cmd"]), ("ok", clean(last["out"]))], 28, "터미널 · 규칙 파일에 넣었을 때 전화로 모카 5잔", fade(3))
o.append(t4.html())
o.append(caption(t4.top + t4.h + 44, "부탁한 일의 칸과 바뀐 파일의 칸이 같은지 보는 데 몇 초면 돼요", 4, size=36))
W("stat", o, "검토는 바뀐 파일의 목록부터 봐요. git diff --stat은 파일마다 몇 줄이 바뀌었는지만 보여 줘요. 규칙을 더해 달라고 했으면 order_rules.py가 바뀌어야 해요. 입구나 저장이 바뀌었으면 왜 그런지 물어봐요. 규칙 파일에 넣었더니 전화 주문도 막혔어요. 새로 만든 파일은 git diff에 안 나와요. git status도 함께 쳐서 못 보던 파일이 생겼는지 봐요. 나누지 않은 코드에서는 이 검사를 할 수 없어요. 무엇을 부탁해도 orders.py가 바뀌니까요." + REALN)

o = [sec("checklist")] + head(P6, "에이전트가 고친 뒤에는 이 순서로 봐요")
CK = [("git status", "못 보던 파일이 생겼나요?", "같은 일을 하는 파일이 이미 있는지 찾아요", OR), ("git diff --stat", "부탁한 칸의 파일만 바뀌었나요?", "다른 칸이 바뀌었으면 까닭을 물어요", RULE),
      ("git diff", "짐작해서 적은 값이 있나요?", "메뉴 번호, 가격, 문구를 우리 자료와 맞춰 봐요", RED), ("테스트 파일의 diff", "시험을 느슨하게 고치지 않았나요?", "실패하던 시험을 지우거나 숫자를 바꿨는지 봐요", FLOW), ("uv run pytest -q", "모두 통과하나요?", "새 규칙의 시험이 하나는 늘었는지도 봐요", DOOR)]
for k, (c1, q_, d_, c_) in enumerate(CK):
    yy = 190 + k * 146
    o.append(f'<div{rise(k + 1)}{DIM("ck")} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:130px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c_};display:flex;flex-direction:row;align-items:center;padding:0 34px;gap:26px">'
             + p(f"width:44px;flex:none;font-size:44px;font-weight:900;color:{c_}", str(k + 1)) + p(f"width:420px;flex:none;font-family:{MONO};font-size:27px;font-weight:700;color:{c_}", c1)
             + '<div style="flex:1;display:flex;flex-direction:column;gap:4px">' + p(f"font-size:32px;font-weight:700;color:{INK}", q_) + p(f"font-size:26px;color:{SUB}", d_) + '</div></div>')
W("checklist", o, "큰 것부터 작은 것으로 내려가며 봐요. 새 파일이 생겼는지, 부탁한 칸만 바뀌었는지, 그다음에 줄을 읽어요. 셋째가 오늘 2파트에서 본 실수예요. 모델은 모르는 값을 물어보지 않고 짐작해서 적어요. 모카의 메뉴 번호가 그랬어요. 넷째도 자주 있는 일이에요. 시험이 실패하면 코드 대신 시험을 고쳐서 통과시키기도 해요. 마지막으로 전체 테스트를 돌려요. 에이전트가 통과했다고 말해도 내 터미널에서 한 번 더 돌려요.")

o = [sec("research")] + head(P6, "남들이 잰 결과도 “나누면 늘 낫다”고 말하지 않아요")
RS = [["층별과 기능별 폴더 비교, 50번", "50번 모두 맞음. 비용은 기능별이 10% 적어요", "2,000줄짜리 앱, 모델 하나"], ["같은 비교, 200줄과 10만 줄", "뚜렷한 차이가 없어요", "자동으로 만든 코드"],
      ["빈 폴더에서 서버 만들기", "클린 아키텍처 조건을 더하면 통과율이 8.8%p 내려가요", "있는 코드를 고칠 때가 아니에요"], ["코드 건강도와 토큰, PR 465개", "점수가 1점 높으면 토큰이 3.5~6.1% 적어요", "파일 크기를 함께 넣으면 사라져요"]]
o.append(table(96, 190, 1728, [("무엇을 쟀나", 500), ("결과", 704), ("조심할 점", 524)], [[e(c) for c in r] for r in RS], 28, 110, attrs=STAGGER(1, 120), colors={(k, 2): COST for k in range(4)}))
o.append(note_box(96, 794, 1728, b("층이 많으면 ", COST) + "에이전트가 파일을 더 많이 열기도 했어요. " + b("크게 뭉친 파일은 ", COST) + "읽을 때마다 비싸요. 그래서 세 칸까지만 나눠요.", COST, 2, 33))
o.append(caption(900, "숫자는 앱과 모델이 바뀌면 달라져요. 우리 코드에서 직접 재는 방법이 오늘 쓴 lab/ask.py예요", 3, size=33))
W("research", o, "공개된 측정은 서로 엇갈려요. 2026년 12월 30일에 읽은 결과를 네 가지 모았어요. 첫째는 같은 앱을 층별과 기능별로 만들고 다섯 가지 일을 다섯 번씩 시킨 실험이에요. 읽은 파일은 층별이 144개, 기능별이 81개였어요. 까닭은 따로 재지 않았어요. 둘째는 코드가 커져도 차이가 뚜렷하지 않았어요. 셋째는 빈 폴더에서 처음부터 만들게 한 실험이에요. 지킬 것을 더할수록 통과율이 내려갔어요. 넷째는 건강한 코드가 토큰을 덜 쓴다는 관찰인데, 파일 크기를 함께 따지면 관계가 사라져요. 주소는 README에 있어요.")

o = [sec("when")] + head(P6, "에이전트와 일할 때 나누면 좋은 곳과 그대로 둘 곳")
for k, (t_, c_, rows_) in enumerate((("나누면 좋아요", RULE, ("규칙이 자주 바뀌고 입구가 둘 이상이에요", "여러 사람이나 여러 에이전트가 함께 고쳐요", "작은 모델에게 파일 하나만 주고 싶어요")), ("그대로 둬요", GRAY, ("넣고 빼기만 하는 메뉴 같은 곳이에요", "한 번 만들고 거의 안 고쳐요", "처음 만드는 중이라 규칙이 아직 없어요")))):
    xx = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{xx}px;top:200px;width:844px;height:560px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border-top:12px solid {c_};padding:40px 44px;display:flex;flex-direction:column;gap:34px">'
             + p(f"font-size:44px;font-weight:900;color:{c_}", t_) + "".join(p(f"font-size:33px;line-height:1.45;color:{INK};word-break:keep-all;border-top:2px solid {LINE};padding-top:26px", r_) for r_ in rows_) + '</div>')
o.append(caption(820, "나눈 다음에는 자주 바뀔 것이 한 파일에서 끝나는지 꼭 확인해요. 두 파일을 함께 고쳐야 하면 다시 나눠요", 3, size=35))
W("when", o, "나누기는 필요한 곳에만 해요. 규칙이 자주 바뀌고 들어오는 길이 여럿이면 나눠서 얻는 것이 커요. 1강의 주문이 그랬어요. 메뉴처럼 넣고 빼기만 하는 곳은 나누면 넘겨주기만 하는 함수가 늘어요. 에이전트도 그 함수들을 읽어야 해요. 오늘 하나를 더 배웠어요. 나누는 자리가 틀리면 작은 모델은 더 자주 틀려요. 자주 바뀔 일을 하나 떠올리고, 그 일이 한 파일에서 끝나는지 세어 봐요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("httpx2.ConnectError", "Ollama가 꺼져 있어요", "Ollama 앱을 켜고 ollama list 확인하기"), ("404 Not Found … /api/chat", "모델을 받지 않았어요", "ollama pull qwen3:4b-instruct-2507-q4_K_M"),
       ("database \"layers_test\" does not exist", "1강의 준비를 건너뛰었어요", "README의 실습 1"), ("틀림  E   SyntaxError", "모델의 코드가 문법에 안 맞아요", "lab/answer-….md를 열어 읽기"),
       ("훅이 안 돌아요", "settings.json의 자리나 matcher가 달라요", ".claude/settings.json, Edit|Write"), ("KeyError: 'file_path'", "시험용 JSON에 file_path가 없어요", "echo로 넣은 글자 다시 보기")]
o.append(table(96, 196, 1728, [("보이는 것", 600), ("원인", 466), ("해결", 662)], [[e(c) for c in r] for r in TRB], 25, 108, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만날 수 있는 오류를 모았어요. 위의 두 줄은 Ollama 문제예요. 모델 이름은 한 글자만 달라도 못 찾아요. 셋째는 1강을 건너뛰고 시작 파일만 받은 경우예요. README의 실습 1에 있는 명령으로 데이터베이스를 만들어요. 넷째는 모델이 적은 코드가 실행조차 안 되는 경우예요. 고장이 아니라 틀린 답이에요. 훅이 안 돌면 echo로 훅만 먼저 시험해요. 거기서 되는데 Claude Code에서 안 되면 settings.json의 자리를 봐요. String to replace not found만 되풀이되면 고친 파일이 없어서 훅이 안 돈 거예요.")

o = [sec("recap")] + head(PW_, "구조는 자리를 정하고, 시험은 방향을 지키고, 사람은 자리를 확인해요")
RCP = [("규칙의 자리", "나눈 파일, AGENTS.md 세 줄", "에이전트가 새 이름을 지어내요"), ("방향", "test_layers.py를 건 훅", "규칙 파일이 FastAPI를 알게 돼요"), ("한 파일에서 끝나기", "규칙 함수가 값을 다 받아요", "작은 모델이 한쪽을 빼먹어요"), ("맞는 칸에 넣기", "사람이 git diff --stat으로", "전화 주문만 규칙을 비켜 가요")]
o.append(table(96, 200, 1728, [("지킬 것", 440), ("지키는 방법", 640), ("없으면", 648)], [[e(c) for c in r] for r in RCP], 31, 108, attrs=STAGGER(1, 110), colors={**{(r, 1): RULE for r in range(4)}, **{(r, 2): RED for r in range(4)}}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:180px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "lab/tasks.py에 규칙 하나를 더하고 wide로 세 번 시켜 보세요. 맞는 주문 하나와 막히는 주문 하나를 함께 적어야 채점이 돼요.") + '</div>')
W("recap", o, "오늘은 에이전트에게 맡긴 일을 세 겹으로 지켰어요. 자리는 파일 이름과 AGENTS.md가 알려 주고, 방향이 어긋나면 시험을 건 훅이 알려 주고, 맞는 칸에 들어갔는지는 사람이 봐요. 해 보기는 tasks.py에 우리 가게 규칙을 하나 더하는 거예요. 시켜 보고 틀린 답을 읽으면 부탁을 어떻게 적어야 하는지도 보여요. 다음 4강에서는 FastAPI와 Next.js를 만든 사람들이 공식으로 내놓은 스킬을 써 봐요. 남이 만든 약속과 우리 약속이 부딪힐 때 어떻게 정하는지도 봐요.")

# ---------- order and toc ----------
PARTS = [("Search", RED, "같은 부탁, 다른 자리", "three", "changed"), ("Book", COST, "규칙 하나를 고칠 때 읽을 양", "window", "wide"),
         ("Warning", RED, "잘못 나누면 더 자주 틀려요", "narrow", "fair"), ("Home", RULE, "규칙의 자리를 적어 두기", "agents", "request_gate"),
         ("Lock", FLOW, "방향 시험을 훅에 걸기", "layers", LASTHOOK), ("Users", DOOR, "고친 것은 사람이 검토해요", "webonly", "when")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 180
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:150px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:60px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:46px;height:46px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:35px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{page[a_]}–{page[b_]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:830px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("같은 부탁을 했는데 결과가 갈리는 장면에서 시작해요. 1파트에서 구조가 도와준 것과 못 도와준 것을 나눠요. 2파트에서는 규칙 하나를 고칠 때 모델이 읽어야 할 양을 세고, 로컬 모델에게 직접 시켜 봐요. 3파트는 나누는 자리가 틀렸을 때예요. 4파트에서 규칙의 자리를 AGENTS.md에 적고, 5파트에서 1강의 방향 시험을 훅에 걸어요. 6파트에서는 시험이 못 잡는 것을 사람이 어떻게 보는지 정해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-30T03:00:00Z"}, "lists": "js", "title": "에이전트와 함께 고치기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
