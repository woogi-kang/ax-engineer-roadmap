# Slides of 풀스택 코드 구조 4강, part 4 to the end, the toc and deck.json. Run through gen.py.

LOOP = F["next-dev-loop/SKILL.md"]
FLT, QTY = F["components/MenuFilter.tsx"], F["components/QtyButton.tsx"]
LOCK = json.loads("\n".join(F["skills-lock.json"]))["skills"]["next-dev-loop"]

# =====================================================================================================================
# Part 4: the Next.js skill
# =====================================================================================================================
P4 = "4. Next.js 스킬은 일하는 순서예요"
o = [sec("seven")] + head(P4, "일곱 개 가운데 오늘은 고친 뒤 확인하는 하나만 써요")
S7 = [["next-dev-loop", "고친 뒤 실행 중인 앱에서 정말 되는지 확인해요", "오늘 써요"], ["next-performance", "느린 까닭이 서버인지 브라우저인지 먼저 가려요", "느릴 때"], ["next-bundle-optimizer", "처음 받는 자바스크립트를 줄일 곳을 찾아요", "느릴 때"],
      ["next-cache-components-adoption", "Cache Components를 켜고 막히는 화면을 고쳐요", "이미 켰어요"], ["next-cache-components-optimizer", "첫 화면에 바로 보이는 부분을 늘려요", "나중에"],
      ["next-partial-prefetching-adoption", "Partial Prefetching을 켜고 보이던 화면을 지켜요", "이미 켰어요"], ["next-partial-prefetching-optimizer", "누르기 전에 무엇을 미리 받을지 골라요", "나중에"]]
o.append(table(96, 196, 1728, [("스킬", 680), ("하는 일", 798), ("우리 앱에서는", 250)], S7, 28, 84, attrs=STAGGER(1, 80), mono_cols=(0,), colors={(0, 0): PUR, (0, 2): PUR}))
o.append(caption(906, "깔기 전에 GitHub의 skills/next-dev-loop/SKILL.md를 열어 무엇을 실행하라고 하는지 읽어요", 2, size=34))
W("seven", o, "Next.js 레포의 skills 폴더에 일곱 개가 있어요. 모두 일의 순서를 적은 스킬이에요. 카페 앱은 Cache Components와 Partial Prefetching을 이미 켜 두어서 켜는 스킬 두 개는 쓸 일이 없어요. 오늘 쓰는 것은 next-dev-loop예요. 코드를 고치면 개발 서버와 브라우저에서 정말 되는지 확인하라는 순서가 적혀 있어요. FastAPI 스킬처럼 이것도 깔기 전에 읽어요. npx skills add vercel/next.js --list를 치면 깔지 않고 이름과 설명만 볼 수 있고, 본문은 GitHub의 skills/next-dev-loop/SKILL.md에서 읽어요. 이름만 봐도 언제 쓸지 보이는 것은 우리 스킬 이름을 지을 때도 따라 할 점이에요. next-performance는 본문이 276낱말로 가장 짧고, Cache Components를 켜는 스킬은 5천 낱말 가까이 돼요.")

o = [sec("add")] + head(P4, "--skill로 이름을 적어야 하나만 깔려요")
al = [l for l in out("add", 0) if re.search(r"Found|Selected|copied|→|Done", l)]
t1 = T(96, 196, 1180, [("cmd", cmd("add", 0).replace(" -a claude-code -y", " \\")), ("out", "    -a claude-code -y"), ("dim", "(가운데 줄은 줄였어요)")] + [("ok" if "copied" in l else "warn" if "Done" in l else "out", re.sub(r"^[|•o*—]\s*", "", l).strip()) for l in al], 25, "터미널 · next-layers", min_fs=20)
o.append(t1.html())
o.append(t1.box(1, 0, "--skill next-dev-loop", PUR))
o.append(note_box(1320, 206, 504, m("--skill", PUR) + f"을 빼면<br>{len(FACTS['listed'])}개가 한꺼번에 깔려요. 하나는 Next.js를 만드는 사람들의 것이에요", RED, 1, 28))
o.append(note_box(1320, 400, 504, m("-a claude-code", OR) + "<br>Claude Code가 보는 " + m(".claude/skills", OR) + "에 복사해요", OR, 2, 28))
yy = t1.top + t1.h + 40
ed = editor(96, yy, 1180, ['"next-dev-loop": {', f'  "commit": "{LOCK["commit"][:16]}…",', "  …", f'  "source": "{LOCK["source"]}",', "  …", "}"], "skills-lock.json", 24, 3, lang="TS", folder="next-layers", min_fs=20, attrs=rise(3), nums=[3, 4, None, 7, None, 9])
o.append(ed.html())
o.append(note_box(1320, yy + 10, 504, b("복사본이라 멈춰 있어요", PUR) + "<br>언제 것을 깔았는지 여기 적혀요. 새것으로 바꾸려면 " + m("npx skills update", PUR), PUR, 3, 28))
W("add", o, "앞 장에서 읽은 스킬을 이제 깔아요. 이번에는 바로 가기가 아니라 복사본이에요. 스킬이 GitHub에만 있어서 레포를 받아 와 폴더를 복사해요. 그래서 Next.js를 올려도 스킬은 그대로예요. 대신 어느 커밋을 받았는지 skills-lock.json에 적어 둬요. uv.lock과 같은 일이에요. 깔린 파일이 GitHub에서 읽은 것과 같은지는 README 실습 6의 diff로 확인해요. 화면에 31개를 찾았다고 나오는데, 이름을 적으면 숨겨 둔 내부용까지 세기 때문이에요. 이름을 빼고 깔아 보니 8개가 깔렸고, 그중 storm-concurrency는 Next.js를 시험하는 사람들이 쓰는 스킬이었어요. 숫자는 레포가 바뀌면 달라져요." + LINUX)

o = [sec("inside")] + head(P4, "이 스킬은 앱을 두 군데에서 봐요")
o.append(box3(96, 300, 420, 200, "코드를 고쳐요", "사람이나 에이전트", INK, None, 36, 27))
o.append(box3(760, 200, 560, 190, "개발 서버의 눈", m("/_next/mcp", PUR), PUR, 1, 36, 30))
o.append(box3(760, 430, 560, 190, "브라우저의 눈", m("agent-browser", OR), OR, 2, 36, 30))
o.append(arrow(536, 370, 740, 300, PUR, 1, 6, 22)); o.append(arrow(536, 430, 740, 520, OR, 2, 6, 22))
o.append(note_box(1360, 214, 464, "빌드가 되나요? 어떤 화면이 있나요? 기록은 어디에 있나요?", PUR, 1, 28))
o.append(note_box(1360, 444, 464, "화면에 정말 보이나요? 콘솔에 오류가 있나요?", OR, 2, 28))
rq = [l for l in LOOP if l.startswith("just that it compiles") or "just that it compiles" in l]
o.append(note_box(96, 690, 820, b("필요한 것", INK) + "<br>Next.js 16.3 이상, 켜 둔 " + m("next dev", INK) + ", 그리고 브라우저를 움직이는 " + m("agent-browser", INK) + " 프로그램이에요", SUB, 3, 30))
o.append(note_box(1004, 690, 820, b("오늘은 위쪽 눈만 써요", PUR) + "<br>에이전트가 묻는 주소에 우리가 직접 물어봐요. " + m("agent-browser", INK) + "는 돌려 보지 않았어요", PUR, 3, 30))
o.append(why("주소 하나로 물으면 에이전트가 터미널 글자를 짐작하지 않고 파일과 줄 번호를 받아요.", 4))
W("inside", o, "next-dev-loop의 바탕 생각은 눈이 두 개라는 거예요. 하나는 개발 서버예요. next dev를 켜면 /_next/mcp라는 주소가 함께 열리고, 에이전트가 여기에 물으면 앱이 빌드되는지, 어떤 화면이 있는지 답해 줘요. MCP는 도구 호출과 MCP 과목에서 배운 약속이에요. 다른 하나는 진짜 브라우저를 움직이는 agent-browser 프로그램이에요. 컴퓨터 전체에 까는 프로그램이라 수업에서는 안 깔아요. 이 강의를 만들 때도 돌려 보지 못했어요. 첫째 눈은 에이전트 없이 우리도 쓸 수 있어요.")

o = [sec("quiet")] + head(P4, "\"use client\" 한 줄을 지웠는데 타입 검사와 린트가 조용해요")
d1 = ['- "use client";', "-"] + [("  " + l) if l else "" for l in FLT[2:9]]
ed = editor(96, 200, 1040, ["(지운 줄) \"use client\";", ""] + FLT[2:9], "MenuFilter.tsx", 25, 1, lang="TSX", folder="next-layers › components")
o.append(ed.html())
o.append(ed.tint(None, 0, 1, RED, 0.34))
o.append(ed.under(1, 2, "useEffect, useRef", OR))
o.append(note_box(1180, 214, 644, b("일부러 고장 내요", RED) + "<br>메뉴를 거르는 이 컴포넌트는 브라우저에서만 도는 " + m("useEffect", OR) + "를 써요", RED, 1, 30))
o.append(note_box(1180, 404, 644, "첫 줄이 없으면 Next.js는 서버 컴포넌트로 봐요. 그러면 이 함수들을 못 써요", OR, 1, 30))
yy = ed.top + ed.h + 40
for k, (x, i) in enumerate(((96, 0), (978, 1))):
    t_ = T(x, yy, 846, [("cmd", cmd("filter", i)), ("dim", "(아무 말이 없어요)")], 27, "다른 터미널", rise(2))
    o.append(t_.html())
o.append(caption(t_.top + t_.h + 40, "둘은 Next.js가 컴포넌트를 어디에서 돌리는지 모르거든요", 3, size=36))
W("quiet", o, "타입 검사와 린트는 통과하는데 앱은 고장 난 상태예요. components/MenuFilter.tsx의 첫 줄 \"use client\"를 지워 보세요. 화면의 '(지운 줄)'은 설명하려고 적은 표시예요. tsc는 타입이 맞는지, eslint는 적어 둔 규칙을 지켰는지만 봐요. 어떤 컴포넌트가 서버에서 돌고 어떤 컴포넌트가 브라우저에서 도는지는 Next.js만 알아요. 에이전트가 'tsc가 통과했으니 끝났어요'라고 말하면 안 되는 까닭이에요." + LINUX)

o = [sec("askdev")] + head(P4, "개발 서버에 물으면 틀린 파일과 줄을 바로 알려 줘요")
A_ = F["ask-dev.mjs"]
i0 = next(k for k, l in enumerate(A_) if "await fetch" in l)
ed = editor(96, 196, 1000, A_[i0:i0 + 13], "ask-dev.mjs", 22, i0 + 1, lang="TS", folder="next-layers", min_fs=20, lh=1.4)
o.append(ed.html())
o.append(ed.boxw(1, 0, "/_next/mcp", PUR)); o.append(ed.boxw(2, ed.find("tools/call"), '"tools/call"', PUR)); 
o.append(note_box(1140, 210, 684, m("/_next/mcp", PUR) + "<br>next dev가 함께 여는 주소예요", PUR, 1, 29))
o.append(note_box(1140, 350, 684, "MCP 과목에서 본 요청 모양이에요. 도구 이름만 바꿔 물어요", PUR, 2, 29))
o.append(note_box(1140, 500, 684, "시작 파일에 들어 있어요. 아무것도 안 적으면 " + m("get_compilation_issues", PUR) + "를 물어요", SUB, 2, 27))
fl = out("filter", 2)
rows = [("cmd", cmd("filter", 2)), ("err", fl[0])] + [("err", l.replace("[project]/", "").split(" into a")[0] + " …") for l in fl[1:4]] + [("dim", "(두 줄은 줄였어요)")]
t1 = T(96, ed.top + ed.h + 24, 1728, rows, 25, "다른 터미널 · next-layers", rise(3), min_fs=20)
o.append(t1.html())
o.append(t1.box(4, 2, "components/MenuFilter.tsx:2", RED))
W("askdev", o, "방금 조용했던 고장을 개발 서버는 다섯 줄로 짚어 줘요. 파일 이름, 줄 번호, 까닭이 함께 와요. 첫 줄을 지워서 줄 번호가 하나씩 당겨졌어요. 원래 글에는 파일 이름 앞에 [project]/가 붙고 'use client를 적어 고쳐요'라는 해결책도 있는데 화면에서는 줄였어요. 이 짧은 스크립트가 하는 일은 에이전트가 하는 일과 같아요. 개발 서버에 JSON을 보내고, 돌아온 글에서 답을 꺼내 보기 좋게 찍어요. 첫 줄을 되돌리고 다시 물으면 '문제 0개'가 나와요." + LINUX)

lg = FACTS["log_qty"][0]["message"].split("\n")[0].replace("⨯ ", "")
o = [sec("blind")] + head(P4, "그런데 이번에는 개발 서버도 문제 0개라고 해요")
ed = editor(96, 196, 860, ["(지운 줄) \"use client\";", ""] + QTY[2:3], "QtyButton.tsx", 25, 1, lang="TSX", folder="components", min_fs=20)
o.append(ed.html()); o.append(ed.tint(None, 0, 1, RED, 0.34))
t1 = T(996, 196, 828, [("cmd", cmd("qty", 2)), ("ok", out("qty", 2)[0]), ("cmd", "curl … localhost:3000/menu"), ("ok", out("qty", 3)[0])], 26, "다른 터미널", rise(1))
o.append(t1.html())
yy = max(ed.top + ed.h, t1.top + t1.h) + 34
t2 = T(96, yy, 1728, [("err", lg[:lg.index("It's not")].strip())], 27, "npm run dev를 켠 터미널", rise(2), min_fs=22)
o.append(t2.html()); o.append(t2.under(2, 0, "Attempted to call useCartStore() from the server", RED))
yy = t2.top + t2.h + 44
o.append(note_box(96, yy, 820, b("왜 못 찾았나요?", OR) + "<br>우리가 만든 " + m("useCartStore", OR) + "라서 파일만 봐서는 몰라요. 화면을 그릴 때 비로소 터져요", OR, 3, 30))
o.append(note_box(1004, yy, 820, b("200인데 고장이에요", RED) + "<br>앞부분을 200으로 먼저 보낸 뒤에 오류가 나요. 그래서 숫자만 봐서는 몰라요", RED, 3, 30))
o.append(caption(yy + 212, "스킬이 눈을 두 개 두라고 한 까닭이에요. 마지막에는 화면이나 서버 기록을 봐요", 4, size=35))
W("blind", o, "이번에는 QtyButton.tsx의 첫 줄을 지웠어요. 개발 서버에 빌드 문제를 물으면 0개이고, 메뉴 화면은 200이에요. 그런데 개발 서버를 켠 터미널에는 서버에서 부를 수 없는 함수를 불렀다는 오류가 찍혀요. MenuFilter는 리액트의 useEffect를 직접 불러서 파일만 봐도 알 수 있었어요. QtyButton은 우리가 만든 함수를 거쳐서, 실제로 그려 봐야 알 수 있어요. 그래서 next-dev-loop는 빌드 확인 다음에 꼭 브라우저로 한 번 더 보라고 적어요. 같은 주소에는 get_logs와 get_errors도 있어요. get_logs는 이 오류가 적힌 기록 파일의 자리를 알려 줬고, get_errors는 브라우저로 앱을 열어 둬야 답한다고 했어요. 브라우저를 열고 물어보지는 못했어요. curl 명령은 길어서 가운데를 줄였어요." + LINUX)

o = [sec("fournet")] + head(P4, "검사마다 볼 수 있는 고장이 달라요")
OK_, NO_ = f'<b style="color:{GR}">찾아요</b>', f'<span style="color:{GRAY}">조용해요</span>'
def hit(s):
    return [OK_ if SC[s][0]["code"] else NO_, OK_ if "문제 0개" not in out(s, 2)[0] else NO_, f'<b style="color:{RED if out(s, 3)[0] != "200" else GRAY}">{out(s, 3)[0]}</b>', OK_ if FACTS["log_" + s] else NO_]
o.append(table(96, 200, 1728, [("일부러 낸 고장", 640), ("tsc", 230), ("get_compilation_issues", 380), ("/menu 상태", 230), ("서버 기록", 248)],
               [["없는 파일 이름으로 불러오기"] + hit("typo"), [m("MenuFilter", INK) + "의 " + m('"use client"', INK) + " 지우기"] + hit("filter"), [m("QtyButton", INK) + "의 " + m('"use client"', INK) + " 지우기"] + hit("qty")], 30, 124, attrs=STAGGER(1, 160)))
o.append(note_box(96, 730, 1728, b("싼 검사부터 차례로 해요.", PUR) + " 타입 검사, 개발 서버에 묻기, 마지막에 화면과 기록 보기예요. 앞에서 걸리면 뒤까지 안 가도 돼요.", PUR, 2, 33))
o.append(note_box(96, 850, 1728, "에이전트에게 맡길 때도 이 순서를 적어 줘요. 공식 스킬이 한 일이 바로 이 순서를 적어 둔 거예요.", SUB, 3, 31))
W("fournet", o, "세 가지 고장을 네 가지 방법으로 봤어요. 없는 파일을 불러오면 tsc도 잡아요. MenuFilter 고장은 개발 서버에 물어야 보여요. QtyButton 고장은 화면을 그린 뒤 서버 기록에만 남아요. eslint는 세 번 모두 조용해서 표에서 뺐어요. 1강과 2강에서 만든 규칙 시험, 방향 시험도 같은 줄에 놓을 수 있어요. 빠르고 싼 검사를 앞에, 느리지만 진짜에 가까운 검사를 뒤에 둬요.")

# =====================================================================================================================
# Part 5: the official voice and ours
# =====================================================================================================================
P5 = "5. 공식 모양과 우리 모양이 부딪히면"
o = [sec("clash")] + head(P5, "공식 스킬과 카페 API가 어긋나는 곳은 네 군데예요")
CL = [["의존성 적는 법", "Annotated와 이름", "기본값 자리에 Depends(...)", "정해야 해요"], ["SQL", "SQLModel", "psycopg로 직접. FastAPI 14강은 SQLAlchemy", "그대로 둬요"], ["앱 위치", "pyproject.toml에 적기", "안 적었어요. main.py를 찾아 줘요", "그대로 둬요"], ["요청 크기 제한", "max_body_size", "없어요", "배포할 때 봐요"]]
o.append(table(96, 200, 1728, [("", 330), ("공식 스킬", 480), ("카페 API", 600), ("우리는", 318)], [[e(c) for c in r] for r in CL], 30, 112, attrs=STAGGER(1, 130), colors={**{(r, 1): OFF for r in range(4)}, **{(r, 2): OURS for r in range(4)}, (0, 3): OR}))
o.append(note_box(96, 810, 1728, "스킬은 우리 프로젝트를 모르고 쓴 글이에요. 둘 다 맞는 코드라서, " + b("하나로 정해 두지 않으면 파일마다 달라져요", OR) + ".", OR, 2, 33))
W("clash", o, "스킬 본문과 카페 코드를 나란히 놓고 다른 곳을 찾았어요. SQL은 우리가 배운 방법이 있으니 바꾸지 않아요. 앱 위치는 main.py에 app이 있으면 FastAPI가 알아서 찾으니 급하지 않아요. 요청 크기 제한은 배포할 때 켜 두면 좋은 새 기능이에요. 첫 줄의 의존성 적는 법은 새 파일을 만들 때마다 만나니 지금 정해야 해요. 다음 두 장에서 두 가지 길을 다 가 봐요.")

o = [sec("keep")] + head(P5, "길 하나: 우리 모양을 지키기로 하고 한 줄 적어요")
AG = ["# 카페 API", "", "- 주문 규칙은 `order_rules.py`의 `check_order`에만 더해요. …", "- …", "- 새 코드도 지금 있는 모양을 따라요. 의존성은", "  `conn=Depends(get_conn, scope=\"function\")`처럼 적어요.", "  FastAPI 스킬의 `Annotated` 모양은 쓰지 않아요."]
ed = editor(96, 200, 1160, AG, "AGENTS.md", 28, 1, lang="MD", min_fs=22, nums=[1, 2, 3, None, 6, 7, 8])
o.append(ed.html())
for k in range(3):
    o.append(ed.tint(1, 4 + k, 1, GR, 0.30))
o.append(note_box(1300, 214, 524, b("좋은 점", GR) + "<br>고칠 코드가 없어요. 오늘부터 지켜요", GR, 2, 30))
o.append(note_box(1300, 374, 524, b("치르는 값", OR) + "<br>공식 문서와 새 글의 예제를 볼 때마다 우리 모양으로 옮겨 읽어요", OR, 2, 30))
yy = ed.top + ed.h + 44
o.append(note_box(96, yy, 1728, b("어떻게 적나요?", PUR) + "<br>따를 것, 예 하나, 안 쓸 것까지 적어요. \"일관되게 써요\"처럼 적으면 무엇과 맞출지 몰라요.", PUR, 3, 31))
o.append(caption(yy + 170, "이런 때 골라요: 코드가 이미 많고, 여럿이 이 모양에 익숙할 때", 4, size=35, color=OURS))
W("keep", o, "첫째 길은 지금 모양을 지키는 거예요. AGENTS.md는 매번 대화에 들어가니 스킬보다 먼저, 늘 읽혀요. 그래서 스킬과 다른 약속은 여기에 적어요. 무엇을 따르고 무엇을 쓰지 않는지 예를 들어 적어야 해요. 다만 규칙 파일도 부탁이라 어길 수 있어요. 큰 모델에 이 줄을 넣고 쿠폰을 다시 맡겨 보지는 않았어요. 새 파일이 들어오면 Annotated가 있는지 사람이 한 번 봐요. 점 세 개는 3강에서 적은 줄을 줄인 자리예요.")

o = [sec("change")] + head(P5, "길 둘: 공식 모양으로 바꾸기로 하고 한 번에 다 바꿔요")
nb, lb = span(F["orders.py"], "def read_orders", 1)
na, la = span(F["style/orders.py"], "def read_orders", 1)
e1 = editor(96, 196, 1728, lb, "orders.py · 전", 27, nb); o.append(e1.html())
e2 = editor(96, e1.top + e1.h + 18, 1728, la, "orders.py · 뒤", 27, na, attrs=rise(1)); o.append(e2.html())
o.append(e2.boxw(2, 0, "user: UserDep, conn: ConnDep", OFF))
nc, lc = span(F["style/db.py"], "ConnDep", 1)
e3 = editor(96, e2.top + e2.h + 18, 1728, lc, "db.py", 27, nc, attrs=rise(2)); o.append(e3.html())
yy = e3.top + e3.h + 34
st = out("style", 0)
t1 = T(96, yy, 846, [("cmd", cmd("style", 0)), ("ok", st[-1])], 28, "터미널 · cafe-layers", rise(3)); o.append(t1.html())
o.append(note_box(990, yy + 6, 834, b("좋은 점", GR) + "은 줄이 짧아지고 공식 예제를 그대로 쓴다는 거예요", GR, 3, 30))
o.append(note_box(990, yy + 116, 834, b("치르는 값", OR) + "은 다섯 파일을 한 번에 고치는 일이에요. 반만 바꾸면 다시 두 말투예요", OR, 3, 30))
o.append(caption(t1.top + t1.h + 64, "이런 때 골라요: 코드가 아직 적고 테스트가 있을 때", 4, size=35, color=OFF))
W("change", o, "둘째 길은 우리 코드를 공식 모양으로 옮기는 거예요. db.py에 ConnDep, auth.py에 UserDep이라는 이름을 만들어 두고 쓰는 곳을 모두 바꿨어요. auth, db, delivery, menus, orders 다섯 파일을 고쳤고 56개 테스트가 그대로 통과했어요. 반복되던 긴 글자가 이름 하나로 줄어서 읽기도 편해요. 1강에서 옮길 때마다 테스트를 돌렸던 것처럼, 모양만 바꾸는 일은 테스트가 있어야 마음 놓고 해요. 다 바꿨으면 AGENTS.md에도 이제 Annotated 모양으로 쓴다고 적어요. 바꾼 파일은 이 강의 폴더의 tools/style에 있어요." + LINUX)

o = [sec("half")] + head(P5, "conn만 먼저 바꾸면 서버가 켜지지도 않아요")
tr = out("trap", 0)
t1 = T(96, 200, 1728, [("cmd", cmd("trap", 0)), ("file", tr[0].strip()), ("code", tr[1]), ("err", tr[2]), ("err", tr[3])], 27, "터미널 · cafe-layers")
o.append(t1.html())
o.append(t1.box(1, 4, "parameter without a default", RED))
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 820, b("왜 그런가요?", RED) + "<br>파이썬은 기본값이 있는 매개변수 뒤에 기본값 없는 것을 못 둬요. " + m("user=…", OURS) + " 뒤의 " + m("conn: ConnDep", OFF) + "이 걸렸어요", RED, 2, 30))
o.append(note_box(1004, yy, 820, b("고치기", GR) + "<br>같은 함수의 의존성을 함께 바꿔요. " + m("Annotated", OFF) + "로 적으면 기본값 자리가 비어서 순서를 마음대로 놓아요", GR, 3, 30))
o.append(caption(yy + 250, "말투가 섞이면 보기만 나쁜 게 아니라 이렇게 부딪히기도 해요", 4, size=36))
W("half", o, "바꾸다가 실제로 만난 오류예요. orders.py에서 conn만 새 모양으로 바꾸고 user는 그대로 뒀더니 파일을 읽지도 못해요. 파이썬 함수는 기본값이 있는 매개변수를 앞에, 없는 것을 뒤에 둘 수 없어요. 옛 모양은 Depends를 기본값 자리에 적으니 기본값이 있는 셈이에요. 새 모양은 타입 자리에 적어서 기본값이 비어 있어요. 함수 하나 안에서는 한꺼번에 바꿔요. 화면은 그 파일을 파이썬으로 직접 읽혀서 받은 오류이고, 서버를 켤 때도 같은 줄에서 멈춰요." + LINUX)

o = [sec("inner")] + head(P5, "말투를 다 바꿨는데 안쪽 세 파일은 그대로예요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{ENTRY}", "바뀐 파일"))
for k, (f_, s_) in enumerate((("orders.py", "주문 입구"), ("menus.py", "메뉴 입구"), ("auth.py", "로그인"), ("db.py", "연결을 빌려주는 곳"), ("delivery.py", "배달 요금"))):
    o.append(f'<div{rise(1)}{DELAY(k * 80)} style="position:absolute;left:96px;top:{256 + k * 102}px;width:620px;height:88px;box-sizing:border-box;border-radius:0 16px 16px 0;background:#E8EEFB;border-left:10px solid {ENTRY};display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 32px">'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{ENTRY}", f_) + p(f"font-size:27px;color:{SUB}", s_) + '</div>')
o.append(p(f"position:absolute;left:1104px;top:200px;font-size:30px;font-weight:700;color:{INK}", "안 바뀐 파일", fade(2)))
for k, (f_, s_, c_) in enumerate((("order_service.py", "순서", FLOW), ("order_rules.py", "규칙", RULE), ("order_store.py", "저장", STORE))):
    o.append(f'<div{rise(2)}{DELAY(k * 80)} style="position:absolute;left:1104px;top:{256 + k * 170}px;width:720px;height:146px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c_};display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 34px">'
             + p(f"font-family:{MONO};font-size:33px;font-weight:700;color:{c_}", f_) + p(f"font-size:30px;font-weight:700;color:{c_}", s_) + '</div>')
o.append(arrow(740, 500, 1080, 500, INK, 2, 6, 24))
o.append(p(f"position:absolute;left:740px;top:430px;width:340px;text-align:center;font-size:28px;font-weight:700;color:{INK}", "불러 쓰기만 해요", fade(2)))
o.append(caption(820, "안쪽은 FastAPI를 몰라서, FastAPI를 적는 방법이 바뀌어도 상관이 없어요", 3, size=38))
W("inner", o, "1강에서 나눈 보람이 여기서도 나와요. Annotated로 바꾸는 일은 FastAPI를 쓰는 방법을 바꾸는 일이에요. 규칙과 순서와 저장 파일은 FastAPI를 부르지 않으니 한 글자도 바뀌지 않았어요. FastAPI가 다음에 또 다른 모양을 권해도 마찬가지예요. 공식 스킬의 말은 바깥쪽 칸에 대한 말이고, 우리 주문 규칙은 우리가 정해요. 그래서 마지막으로 그 안쪽 약속을 우리 스킬로 적어요.")

# =====================================================================================================================
# Part 6: our own skill
# =====================================================================================================================
P6 = "6. 우리 스킬 하나 쓰기"
OWN = F["cafe-order-rule/SKILL.md"]
o = [sec("own")] + head(P6, "3강의 '규칙은 여기'를 일하는 순서로 옮겨 적어요")
def fold(ls, n):
    r = []
    for l in ls:
        while tw(l, 25) > n:
            k = l.rfind(" ", 0, next(i for i in range(len(l)) if tw(l[:i + 1], 25) > n))
            r.append(l[:k]); l = "   " + l[k + 1:]
        r.append(l)
    return r
OL = fold(OWN, 1010)
ON = [i + 1 if k == 0 else None for i, l in enumerate(OWN) for k in range(len(fold([l], 1010)))]
ed = editor(96, 190, 1160, OL, "SKILL.md", 25, 1, lang="MD", folder=".claude › skills › cafe-order-rule", min_fs=22, nums=ON)
o.append(ed.html())
f1 = lambda s: next(k for k, l in enumerate(OL) if s in l)
o.append(ed.lsp(1, f1("description"), 2, OR))
o.append(ed.lsp(2, f1("1. "), f1("2. ") - f1("1. "), RULE)); o.append(ed.lsp(3, f1("3. "), f1("4. ") - f1("3. "), PUR)); o.append(lspot_off(4))
o.append(note_box(1300, 204, 524, b("언제 쓰나요?", OR) + "<br>일의 이름과 예를 적어요. 이 두 줄만 늘 읽혀요", OR, 1, 29))
o.append(note_box(1300, 384, 524, b("어디를 고치나요?", RULE) + "<br>자리는 하나, 거절하는 방법도 하나예요", RULE, 2, 29))
o.append(note_box(1300, 554, 524, b("언제 끝났나요?", PUR) + "<br>규칙 시험과 1강의 방향 시험이 통과하면 끝이에요", PUR, 3, 29))
o.append(note_box(1300, 734, 524, b("언제 멈추나요?", RED) + "<br>다른 파일을 고쳐야 할 것 같으면 물어요", RED, 4, 29))
o.append(why("끝났다고 볼 조건을 명령으로 적으면 \"다 했어요\"라는 말을 확인할 수 있어요.", 5))
W("own", o, "공식 스킬에서 배운 모양 그대로 우리 스킬을 써요. next-dev-loop처럼 일의 순서를 적고, 끝에 확인하는 명령을 둬요. AGENTS.md의 한 줄은 어디에 적을지만 알려 줬어요. 스킬에는 시험을 한 줄 더하고, 돌려 보고, 언제 멈출지까지 적어요. 이 순서는 규칙을 고칠 때만 필요하니 매번 읽히는 AGENTS.md보다 스킬이 맞아요. 긴 줄은 화면에 맞춰 나눠 적었어요. 이름은 할 일이 보이게 지어요.")

RUNS = {r["name"]: r for r in SC.get("rule", [])}
exec(open(os.path.join(HERE, "slides_rule.py")).read())

o = [sec("where")] + head(P6, "약속마다 자리가 달라요. 꼭 지켜야 할 것은 시험과 훅에 둬요")
WH = [["AGENTS.md", "매번 지킬 짧은 약속", "규칙은 order_rules.py에, 새 코드도 우리 모양으로", "부탁"], ["우리 스킬", "가끔 하는 일의 순서", "주문 규칙 고치기", "부탁"], ["공식 스킬", "프레임워크를 쓰는 방법", "FastAPI 매개변수, 고친 뒤 확인하기", "부탁"], ["방향 시험", "어기면 안 되는 구조", "test_layers.py", "강제"], ["훅", "고칠 때마다 저절로 할 일", "방향 시험 돌리기", "강제"]]
o.append(table(96, 200, 1728, [("자리", 300), ("이런 것을 둬요", 460), ("우리 프로젝트에서는", 768), ("성격", 200)], WH, 30, 106, attrs=STAGGER(1, 120), colors={**{(r, 3): OR for r in range(3)}, (3, 3): GR, (4, 3): GR, **{(r, 0): INK for r in range(5)}}))
o.append(note_box(96, 860, 1728, "서로 다른 말을 하면 어느 쪽을 따를지 " + m("AGENTS.md", PUR) + "에 적어요. 매번 읽히는 자리니까요.", PUR, 2, 32))
W("where", o, "하네스 과목에서 배운 자리를 우리 코드에 맞춰 채웠어요. 위의 세 줄은 부탁이에요. 읽고도 안 지킬 수 있어요. 아래 두 줄은 강제예요. 모델이 무슨 생각을 하든 시험은 돌고, 어기면 실패하고 훅이 까닭을 알려 줘요. 고친 것이 저절로 되돌아가지는 않아요. 작은 모델일수록 아래쪽에 기대야 해요. 공식 스킬은 프레임워크를 만드는 사람들이 고쳐 주니 우리가 베껴 적지 않아요. 우리만 아는 것만 우리 글로 써요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("/fastapi가 목록에 없어요", ".agents/skills에만 깔았어요", "--claude를 붙여 다시 치기"), ("스킬이 8개나 깔렸어요", "--skill을 안 적었어요", "npx skills remove, 이름 적고 다시"), ("깔았는데 안 써요", "설명만 보고 고르지 못했어요", "/이름으로 부르기, AGENTS.md에 적기"),
       ("fetch failed, ECONNREFUSED", "개발 서버가 꺼졌어요", "npm run dev 켜기"), ("문제 0개인데 화면이 이상해요", "그릴 때 나는 오류예요", "npm run dev 터미널의 ⨯ 줄 보기"), ("parameter without a default …", "두 모양을 한 함수에 섞었어요", "그 함수의 의존성을 함께 바꾸기"), ("스킬에 있는 기능이 없대요", "스킬과 패키지 버전이 달라요", "uvx library-skills, npx skills update")]
o.append(table(96, 196, 1728, [("보이는 것", 560), ("원인", 560), ("해결", 608)], [[e(c) for c in r] for r in TRB], 27, 94, colors={(r, 0): RED for r in range(len(TRB))}))
W("trouble", o, "가장 자주 만나는 것은 첫 줄이에요. 깔았다고 나왔는데 에이전트가 모른다고 하면 .claude/skills 폴더에 있는지부터 봐요. 넷째 줄은 개발 서버를 안 켰을 때 나와요. 다른 프로그램이 3000번을 쓰고 있어서 개발 서버가 3001번으로 켜졌다면 다른 오류가 나와요. 그때는 node 앞에 PORT=3001을 붙여요. 마지막 줄은 복사해 둔 Next.js 스킬에서 생기기 쉬워요. FastAPI 스킬은 바로 가기라서 패키지를 따라 바뀌어요.")

o = [sec("course")] + head(PW_, "네 강의에서 한 일은 하나예요. 규칙이 있을 자리를 정했어요")
CO = [("1강", "FastAPI", "규칙을 웹에서<br>떼었어요", "터미널 주문도<br>같은 규칙을 지켜요", ENTRY), ("2강", "Next.js", "화면, 규칙, 저장을<br>나눴어요", "두 길에서 온 99잔을<br>함께 막아요", STORE), ("3강", "에이전트", "자리를 적고<br>시험으로 지켰어요", "다시 시켜도<br>같은 파일을 고쳐요", FLOW), ("4강", "공식 스킬", "남의 말과 우리<br>약속을 맞췄어요", "모양이 바뀌어도<br>규칙은 그대로예요", OFF)]
for k, (n_, t_, a_, r_, c_) in enumerate(CO):
    x = 96 + k * 440
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:210px;width:408px;height:410px;box-sizing:border-box;border-radius:0 0 20px 20px;background:#FFFFFF;border-top:12px solid {c_};padding:34px 34px;display:flex;flex-direction:column;gap:16px">'
             + p(f"font-size:30px;font-weight:700;color:{SUB}", n_) + p(f"font-size:42px;font-weight:900;line-height:1.2;color:{c_}", t_) + p(f"font-size:31px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", a_) + p(f"position:absolute;left:34px;bottom:34px;width:340px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", r_) + '</div>')
o.append(caption(710, "안쪽은 바깥쪽을 몰라요", 5, size=56, color=RULE))
o.append(p(f"position:absolute;left:96px;top:806px;width:1728px;font-size:32px;line-height:1.5;color:{INK}", "프레임워크도, 에이전트도, 스킬도 바깥쪽이에요. 자주 바뀌는 것이 바뀌어도 우리 규칙은 남아요.", rise(5)))
W("course", o, "네 강의를 한 장에 모았어요. 1강에서는 품절과 잔 수 규칙을 웹에서 떼어 냈더니 전화 주문도 같은 규칙을 지켰어요. 2강에서는 장바구니와 API 두 길이 같은 파일을 보게 했어요. 3강에서는 그 자리를 에이전트에게 알려 주고 시험으로 지켰어요. 오늘은 남이 쓴 스킬을 들여오면서 우리 약속과 맞췄어요. 폴더 이름이나 칸의 수를 외울 필요는 없어요. 안쪽이 바깥쪽을 부르고 있는지, 그 방향 하나만 보면 돼요.")

o = [sec("when")] + head(PW_, "늘 나누지는 않아요. 이럴 때 나눠요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:36px;font-weight:900;color:{GR}", "나눠요"))
o.append(p(f"position:absolute;left:1004px;top:200px;font-size:36px;font-weight:900;color:{OR}", "그대로 둬요"))
YES = ["입구가 둘 이상이에요 (웹, 터미널, 다른 앱)", "\"이럴 때는 안 돼요\"가 자꾸 늘어요", "규칙만 빨리 시험하고 싶어요", "에이전트가 고칠 때마다 자리가 달라져요"]
NOT = ["넣고 빼기뿐이라 규칙이 없어요 (메뉴)", "나누면 넘겨주기만 하는 함수가 생겨요", "곧 버릴 시험용 코드예요", "한 화면에서만 쓰는 짧은 조회예요"]
for x, ls_, c_, od in ((96, YES, GR, 1), (1004, NOT, OR, 2)):
    o.append(f'<div{STAGGER(od, 110)} style="position:absolute;left:{x}px;top:266px;width:820px;display:flex;flex-direction:column;gap:20px">' + "".join(
        f'<div style="height:104px;box-sizing:border-box;border-left:10px solid {c_};background:#FFFFFF;border-radius:0 14px 14px 0;padding:0 30px;display:flex;align-items:center">' + p(f"font-size:31px;line-height:1.35;color:{INK};word-break:keep-all", e(l)) + '</div>' for l in ls_) + '</div>')
o.append(note_box(96, 810, 1728, "나누면 파일이 늘고, 하나를 이해하려고 여러 파일을 열어요. " + b("그 값보다 얻는 것이 클 때만", GR) + " 세 칸까지 나눠요.", GR, 3, 34))
W("when", o, "이 과목의 결론은 '늘 나눠요'가 아니에요. 주문은 입구가 둘이고 규칙이 늘고 있어서 나눴어요. 메뉴는 넣고 빼기뿐이라 1강에서 그대로 뒀어요. 에이전트를 쓴다고 해서 잘게 나눌수록 좋은 것도 아니에요. 큰 모델의 토큰은 줄지 않았고, 잘못 나눈 모양에서는 작은 모델이 더 자주 틀렸어요. 내 프로젝트의 파일 하나를 열고 왼쪽 네 줄 가운데 몇 개가 맞는지 세어 보세요. 하나도 없으면 그대로 두는 게 맞아요.")

o = [sec("recap")] + head(PW_, "오늘 친 명령과 다음에 할 일")
RC_ = [["찾아보기", "uvx library-skills --check", "설치한 패키지 속 스킬 보기"], ["잇기", "uvx library-skills --skill fastapi --yes --claude", "Claude Code가 보는 자리까지 잇기"], ["먼저 보기", "npx skills add vercel/next.js --list", "이름을 보고 SKILL.md 읽기"], ["복사하기", "npx skills add vercel/next.js --skill next-dev-loop -a claude-code", "하나만 골라 받기"], ["부르기", "/fastapi, /cafe-order-rule", "이름으로 불러 본문을 읽히기"], ["물어보기", "node ask-dev.mjs", "개발 서버에 틀린 파일과 줄 묻기"]]
o.append(table(96, 196, 1728, [("", 160), ("명령", 1140), ("하는 일", 428)], [[e(c) for c in r] for r in RC_], 27, 80, attrs=STAGGER(1, 100), mono_cols=(1,), colors={(r, 1): INK for r in range(6)}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:790px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px;padding:0 36px">'
         + p(f"font-size:30px;font-weight:900;color:{GR};white-space:nowrap", "해 보기") + p(f"font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "next-layers에도 우리 스킬을 하나 써 보세요. 규칙은 rules/order.ts에만 더하고, npm test와 npx eslint .로 끝을 확인하는 스킬이에요.") + '</div>')
W("recap", o, "명령은 이 여섯 줄이면 돼요. 스킬을 까는 일은 1분이고, 읽고 고르고 우리 약속과 맞추는 일이 진짜 일이에요. 해 보기는 오늘 쓴 우리 스킬을 Next.js 쪽에도 만들어 보는 거예요. 2강에서 만든 rules/order.ts, 규칙 시험, 방향을 지키는 ESLint 규칙이 이미 있으니 순서만 적으면 돼요. 이 과목은 여기서 끝나요. 다음에 새 프로젝트를 시작하면 규칙이 처음 두 군데에 적히는 순간을 눈여겨보세요. 그때가 나눌 때예요.")

# ---------- order and toc ----------
PARTS = [("Warning", OR, "스킬을 읽혔더니 말투가 둘이에요", "voices", "shapes"), ("Link", OFF, "FastAPI 스킬 열어 보고 깔기", "already", "link"), ("Search", BL, "불러 쓰면 무엇이 달라지나", "call", "vercel"),
         ("Star", PUR, "Next.js 스킬은 일하는 순서예요", "seven", "fournet"), ("Cloud", STORE, "공식 모양과 우리 모양이 부딪히면", "clash", "inner"), ("Lightbulb", GR, "우리 스킬 하나 쓰기", "own", "where")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h_, a_, b_) in enumerate(PARTS):
    y = 200 + i * 116
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:100px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:60px;font-size:54px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h_)}</p><p style="font-size:28px;color:{GRAY}">{page[a_]}–{page[b_]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:920px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 네 강의 정리예요.</p>')
open(os.path.join(OUT, "toc.html"), "w").write("\n".join(t) + "\n<aside>" + e("공식 스킬을 읽힌 에이전트가 우리와 다른 말투로 코드를 쓴 장면에서 시작해요. 2파트와 3파트에서 FastAPI 스킬을 열어 보고, 깔고, 부르면 무엇이 달라지는지 봐요. 4파트는 Next.js 스킬이에요. 에이전트 없이 우리가 직접 개발 서버에 물어봐요. 5파트에서 공식 모양과 우리 모양 가운데 하나로 정하고, 6파트에서 우리 스킬을 써요. 깔기와 확인은 모두가 직접 하고, 큰 모델이 필요한 장면은 받아 둔 기록을 보여 드려요. Claude Code나 Codex를 구독하고 있으면 같은 순서로 직접 해 볼 수 있어요.") + "</aside>\n</section>\n")
