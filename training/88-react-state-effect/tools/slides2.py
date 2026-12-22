# Slides of the state and effect deck (88), part 4 to the end, then the toc and deck.json.

# =====================================================================================================================
# Part 4: useEffect
# =====================================================================================================================
P4 = "4. useEffect"
o = [sec("fxwhy")] + head(P4, "화면을 그린 다음에 할 일은 useEffect에 맡겨요")
TL = [("1", "컴포넌트 함수 실행", "JSX를 돌려줘요 (그리기)", RC), ("2", "React가 화면에 반영", "화면의 HTML을 고쳐요", RC), ("3", "useEffect 안의 일", "그린 다음에 실행해요", FX)]
for k, (n_, t_, s_, c_) in enumerate(TL):
    x = 96 + k * 590
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:240px;width:530px;height:200px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:{4 if k == 2 else 2}px solid {c_ if k == 2 else LINE};padding:30px 34px">'
             + p(f"font-size:56px;font-weight:900;color:{c_};line-height:1", n_)
             + p(f"margin-top:14px;font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(t_))
             + p(f"margin-top:8px;font-size:24px;color:{SUB}", e(s_)) + '</div>')
    if k:
        o.append(arrow(x - 52, 340, x - 10, 340, GRAY, 1 + k, 4, 14))
EX = [("탭 제목 바꾸기", "document.title = …", "21쪽"), ("타이머 켜고 끄기", "setInterval / clearInterval", "24~25쪽"), ("서버에서 메뉴 받아 오기", "fetch, React 13강에서", "이름만")]
for k, (a_, b_, c_) in enumerate(EX):
    y = 520 + k * 120
    o.append(f'<div{rise(4)}{DELAY(k * 90)} style="position:absolute;left:{96 + 2 * 590}px;top:{y}px;width:530px;height:100px;box-sizing:border-box;border-radius:14px;background:#EEF7F1;border:2px solid #B7DDC4;padding:14px 26px">'
             + p(f"font-size:27px;font-weight:700;color:{INK}", e(a_))
             + p(f"margin-top:4px;font-family:{MONO};font-size:21px;color:{SUB};white-space:nowrap", e(b_) + f'<span style="font-family:{SANS};color:{GRAY}">  · {c_}</span>') + '</div>')
    o.append(f'<svg{fade(4)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{96 + 2 * 590 - 18},{y + 50} L{96 + 2 * 590 - 60},{y + 50} L{96 + 2 * 590 - 60},445" fill="none" stroke="{FX}" stroke-width="2"/></svg>')
o.append(note(96, 540, 1040, "컴포넌트 함수는 화면 모양을 돌려주는 곳이에요.<br>탭 제목, 타이머처럼 화면 밖을 건드리는 일은 그린 다음으로 미뤄요.", INK, 30, rise(5)))
o.append(tag(96, 960, "React 화면 밖의 일을 그리기와 떼어 두는 칸이 useEffect예요", INK, 6, 30, lead=False))
W("fxwhy", o, "useEffect는 화면을 다 그린 다음에 실행할 일을 맡아요. React가 화면을 그리는 순서를 다시 봐요. 먼저 컴포넌트 함수를 불러 JSX를 받고, 그걸 브라우저 화면에 반영해요. useEffect에 넣은 함수는 그다음에 실행돼요. 어떤 일을 여기에 넣냐면, React가 그리는 화면 밖을 건드리는 일이에요. 브라우저 탭의 제목을 바꾸거나, 1초마다 숫자를 올리는 타이머를 켜거나, 서버에서 메뉴를 받아 오는 일이에요. 서버에서 받아 오는 fetch는 React 13강에서 다뤄요. 오늘은 탭 제목과 타이머로 연습해요.", ("p4", "useEffect"))

# shape + title example
o = [sec("shape")] + head(P4, "useEffect(할 일, [언제]) 두 칸을 넘겨요")
sk = (col("useEffect", SY["fn"], False) + "(" + f'<span style="color:#7EE0A1;font-weight:700">() =&gt; {{ 할 일 }}</span>' + ", "
      + f'<span style="color:#F28DC0;font-weight:700">[keyword]</span>' + ");")
o.append(code_chip(96, 200, sk, 44, rise(1)))
fx0, fx1, dp1 = 386, 764, 1055
o.append(underline(1, fx0, fx1, 290, FX, 6))
o.append(tag(fx0, 320, "그린 다음에 실행할 함수", FX, 1, 26, lead=False))
o.append(underline(2, 817, dp1, 290, DEP, 6))
o.append(tag(817, 320, "이 값이 바뀐 다음에만 다시", DEP, 2, 26, lead=False))
et_ = edf("title", "components/MenuList.tsx", fs=21, w=1100, top=440, a=next(k for k, l in enumerate(L("title", "components/MenuList.tsx")) if l.startswith("function")),
          b=next(k for k, l in enumerate(L("title", "components/MenuList.tsx")) if "}, [keyword]);" in l) + 1, folds=None)
o.append(et_.html())
i_doc = et_.find("document.title")
i_dep = et_.find("}, [keyword]);")
o.append(et_.tint(3, i_doc, 1, FX, 0.22))
o.append(et_.under(3, i_dep, "[keyword]", DEP, 5))
bt0 = Tab(BX, 440, BW, "title0", h_css=230, tab=dom("title", "title0")["title"])
bt1 = Tab(BX, 440, BW, "title1", h_css=230, tab=dom("title", "title1")["title"])
o.append(f'<div{rise(3)}>' + bt0.html() + '</div>')
o.append(f'<div{rise(4)}>' + bt1.html() + '</div>')
o.append(box(4, BX + 14, 440 + 4, 420, 46, GR, 4, 10))
o.append(tag(BX, 440 + bt1.h + 50, "모카를 치니 탭 제목이 바뀌어요", GR, 4, 26, lead=False))
o.append(why("탭 제목은 React가 그리는 JSX 밖에 있어서 그린 다음에 따로 바꿔요", 5))
W("shape", o, "useEffect에는 두 가지를 넘겨요. 첫째는 그린 다음에 실행할 함수예요. 둘째는 의존성 배열이라고 부르는 대괄호예요. 여기에 적은 값이 바뀐 다음에만 함수를 다시 실행해요. 아래는 검색창에 친 글자를 브라우저 탭 제목에 보여 주는 코드예요. 탭 제목은 document.title로 바꿔요. 자바스크립트 8강에서 본 document예요. keyword가 바뀔 때만 실행하면 되니 대괄호에 keyword를 적어요. 처음 열면 우리 카페, 모카를 치면 모카 찾는 중 - 우리 카페로 바뀌어요." + SHOT + PRET + " 탭 모양은 브라우저를 따라 그린 그림이고, 탭 글자는 그때 document.title을 읽은 실제 값이에요.")

# dependency forms
o = [sec("deps")] + head(P4, "대괄호를 어떻게 적느냐에 따라 실행되는 때가 달라요")
ef = edf("effects", "components/Effects.tsx", fs=19, w=880, top=190, a=next(k for k, l in enumerate(L("effects", "components/Effects.tsx")) if "useState(0)" in l),
         b=next(k for k, l in enumerate(L("effects", "components/Effects.tsx")) if "}, [qty]);" in l) + 1, folds=None)
o.append(ef.html())
iA, iB, iC = ef.find('"A: '), ef.find('"B: '), ef.find('"C: ')
o.append(ef.under(1, iA + 1, "});", DEP, 5))
o.append(ef.under(1, iB + 1, "[]", DEP, 5))
o.append(ef.under(1, iC + 1, "[qty]", DEP, 5))
# table from real logs
cols = [("fx0", "처음 열 때"), ("fx1", "+ 누름 (qty 바뀜)"), ("fx2", "얼음 누름 (ice만 바뀜)")]
rowsd = [("A", "대괄호 없음", "그릴 때마다"), ("B", "[ ]", "처음 한 번"), ("C", "[qty]", "qty가 바뀔 때")]
TX0, TY0 = 1020, 200
o.append(f'<div{rise(2)} style="position:absolute;left:{TX0}px;top:{TY0}px;width:804px;height:640px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}"></div>')
for j, (sh, lab) in enumerate(cols):
    o.append(p(f"position:absolute;left:{TX0 + 250 + j * 184}px;top:{TY0 + 24}px;width:170px;font-size:21px;font-weight:700;line-height:1.35;color:{SUB};text-align:center;word-break:keep-all", e(lab), rise(2)))
for i_, (k_, a_, b_) in enumerate(rowsd):
    y = TY0 + 130 + i_ * 165
    o.append(f'<div{rise(3 + i_)} style="position:absolute;left:{TX0}px;top:{y}px;width:804px;height:150px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:{TX0 + 26}px;top:{y + 30}px;font-family:{MONO};font-size:30px;font-weight:700;color:{FX}", k_, rise(3 + i_)))
    o.append(p(f"position:absolute;left:{TX0 + 76}px;top:{y + 28}px;font-family:{MONO if a_[0] == '[' else SANS};font-size:24px;font-weight:700;color:{DEP};white-space:nowrap", e(a_), rise(3 + i_)))
    o.append(p(f"position:absolute;left:{TX0 + 76}px;top:{y + 72}px;font-size:22px;color:{SUB};white-space:nowrap", e(b_), rise(3 + i_)))
    for j, (sh, lab) in enumerate(cols):
        hit = [t for _, t, _ in logs("effects", sh) if t.startswith(k_ + ":")]
        mark = ("✓" if hit else "—")
        o.append(p(f"position:absolute;left:{TX0 + 250 + j * 184}px;top:{y + 36}px;width:170px;font-size:{40 if hit else 34}px;font-weight:900;color:{GR if hit else '#B9BDC6'};text-align:center", mark, rise(3 + i_)))
        if hit and len(hit) > 1:
            o.append(p(f"position:absolute;left:{TX0 + 250 + j * 184}px;top:{y + 98}px;width:170px;font-size:19px;color:{GRAY};text-align:center", f"{len(hit)}번 찍혀요", rise(3 + i_)))
o.append(tag(TX0, TY0 + 640 + 40, "✓는 그때 Console에 찍힌 줄이에요", GRAY, 6, 24, lead=False))
o.append(tag(96, 960, "대괄호에는 함수 안에서 쓰는 state를 적어요. 그 값이 바뀔 때만 다시 실행해요", INK, 6, 28, lead=False))
W("deps", o, "의존성 배열을 적는 모양 세 가지를 Console로 비교해요. A는 대괄호를 아예 안 적었어요. 그릴 때마다 실행돼요. B는 빈 대괄호예요. 처음 그린 뒤 한 번만 실행돼요. C는 대괄호에 qty를 적었어요. 처음 한 번, 그리고 qty가 바뀐 뒤에만 실행돼요. +를 누르면 qty가 바뀌니 A와 C가 찍히고, 얼음을 누르면 ice만 바뀌니 A만 찍혀요. 처음 열 때 두 번씩 찍히는 까닭은 다음 장에서 봐요. 보통은 B나 C를 써요. 함수 안에서 쓰는 state가 있으면 대괄호에 적어요." + PRET + CONS)

# StrictMode
o = [sec("strict")] + head(P4, "개발 중에는 처음에 한 번 더 실행해 봐요")
MAIN_TSX = open(os.path.join(HERE, "out", "main.tsx")).read().rstrip("\n").split("\n")   # as Vite made it (demo.js does not touch it)
em_ = Ed(96, 190, 1000, MAIN_TSX, fname="main.tsx", fs=24, path="my-cafe › src › main.tsx")
o.append(em_.html())
i_sm = em_.find("<StrictMode>")
o.append(em_.tint(1, i_sm, 3, RC, 0.22))
o.append(tag(em_.end(i_sm) + 30, em_.cy(i_sm), "2강에서 Vite가 넣어 둔 줄", RC, 1, 24))
c0 = logs("effects", "fx0")
o.append(console(1150, 190, 674, c0, 21, rise(2)))
yy = 190 + 48 + 52 * 3
o.append(box(3, 1144, 190 + 48 - 2, 686, 52 * 3 + 4, GRAY, 3, 8))
o.append(tag(1150, 190 + 48 + 52 * 6 + 40, "그리고, 정리하고, 다시 그려 봐요", RC, 3, 26, lead=False))
o.append(note(96, em_.top + em_.h + 60, 1000, "StrictMode는 npm run dev로 개발할 때만 이렇게 해요.<br>정리 함수를 빠뜨린 곳이 있으면 이때 드러나요(다음 장).", INK, 28, rise(4)))
o.append(tag(96, 960, "지우지 말고 두세요. 두 번 찍혀도 잘못된 게 아니에요", INK, 5, 28, lead=False))
W("strict", o, "처음 열 때 Console에 A, B, C가 두 번씩 찍힌 까닭은 main.tsx의 StrictMode 때문이에요. 2강에서 Vite가 프로젝트를 만들 때 App을 StrictMode로 감싸 뒀어요. StrictMode는 개발 중에만 두 가지를 더 해요. 컴포넌트가 처음 화면에 나올 때 useEffect를 실행하고, 정리하고, 한 번 더 실행해요. 컴포넌트 함수는 그릴 때마다 두 번씩 불러요. 2파트에서 그려요 줄이 두 번씩 찍힌 것은 함수를 두 번 부르기 때문이에요. 왜 이런 일을 하냐면, 뒷정리를 빠뜨린 코드가 있으면 이때 문제가 바로 보이거든요. 다음 장의 타이머가 그 예예요. 수강생이 배포하는 화면에서는 한 번만 실행돼요. StrictMode 줄은 지우지 않아요." + CONS + " main.tsx는 Vite가 만든 그대로라 작은따옴표와 세미콜론 없는 모양이에요.")

# timer without cleanup
o = [sec("timerbad")] + head(P4, "타이머를 정리하지 않으면 1초에 2씩 올라가요")
eb = edf("timerbad", "components/WaitTimer.tsx", fs=22, w=1100, top=190, a=next(k for k, l in enumerate(L("timerbad", "components/WaitTimer.tsx")) if l.startswith("function")),
         b=next(k for k, l in enumerate(L("timerbad", "components/WaitTimer.tsx")) if "}, []);" in l) + 1, folds=None)
o.append(eb.html())
i_si = eb.find("setInterval")
o.append(eb.tint(1, i_si, 3, FX, 0.22))
o.append(tag(eb.end(i_si) + 30, eb.cy(i_si), "1초마다 1 올려요", FX, 1, 26))
bb = Browser(BX, 190, BW, "timerbad", h_css=260)
o.append(bb.html())
sec_p = [x for x in dom("timerbad", "timerbad")["p"] if x["text"].endswith("초")][0]["rect"]
o.append(box(2, *bb.rect(sec_p, 4), RED, 4, 8))
o.append(tag(BX, 190 + bb.h + 50, "열고 4초쯤 지났는데 " + dom("timerbad", "timerbad")["p"][-1]["text"], RED, 2, 28, lead=False))
# two timers
TY = 720
o.append(p(f"position:absolute;left:96px;top:{TY - 50}px;font-size:26px;font-weight:700;color:{SUB}", "StrictMode가 두 번 실행해서 타이머가 두 개 켜졌어요", rise(3)))
for k in range(2):
    y = TY + k * 80
    o.append(p(f"position:absolute;left:96px;top:{y + 8}px;font-size:26px;font-weight:700;color:{FX}", f"타이머 {k + 1}", rise(3)))
    o.append(f'<div{WIPE(3)}{DELAY(k * 200)} style="position:absolute;left:260px;top:{y + 22}px;width:1000px;height:6px;background:{FX};border-radius:3px"></div>')
    for t in range(4):
        o.append(p(f"position:absolute;left:{300 + t * 250}px;top:{y}px;padding:4px 14px;border-radius:999px;background:#FFFFFF;border:2px solid {FX};font-size:22px;font-weight:700;color:{FX}", "+1", rise(3) + DELAY(200 + t * 100 + k * 50)))
W("timerbad", o, "주문하고 몇 초 지났는지 보여 주는 WaitTimer를 만들어요. 처음 한 번만 타이머를 켜면 되니 useEffect의 대괄호는 비워요. 자바스크립트 4강에서 본 setTimeout처럼, setInterval은 함수를 1초마다 되풀이해서 불러요. 그 함수가 setSec로 1씩 올려요. 그런데 열고 4초쯤 지나 보니 숫자가 그 두 배예요. StrictMode가 처음에 useEffect를 두 번 실행해서 타이머가 두 개 켜졌기 때문이에요. 타이머 두 개가 1초마다 1씩 올리니 1초에 2씩 올라가요. StrictMode가 없더라도 이 카드가 화면에서 사라질 때 타이머는 계속 돌아요. 켠 것은 끄는 코드도 같이 적어야 해요." + SHOT + PRET)

# cleanup
o = [sec("cleanup")] + head(P4, "useEffect에서 함수를 돌려주면 뒷정리를 맡아요")
eg = edf("cleanlog", "components/WaitTimer.tsx", fs=21, w=1100, top=190, a=next(k for k, l in enumerate(L("cleanlog", "components/WaitTimer.tsx")) if l.startswith("function")),
         b=next(k for k, l in enumerate(L("cleanlog", "components/WaitTimer.tsx")) if "}, []);" in l) + 1, folds=None)
o.append(eg.html())
i_id = eg.find("const id = setInterval")
i_rt = eg.find("return () =>")
o.append(eg.under(1, i_id, "const id", FX, 5))
o.append(tag(eg.end(i_id) + 30, eg.cy(i_id), "타이머 번호를 받아 둬요", FX, 1, 24))
o.append(eg.tint(2, i_rt, 4, CLEAN, 0.22))
o.append(tag(eg.end(i_rt + 2) + 30, eg.cy(i_rt + 2), "정리 함수: 그 번호의 타이머를 꺼요", CLEAN, 2, 24))
bg_ = Browser(BX, 190, BW, "timergood", h_css=260)
o.append(bg_.html())
o.append(box(3, *bg_.rect([x for x in dom("timergood", "timergood")["p"] if x["text"].endswith("초")][0]["rect"], 4), GR, 4, 8))
cl = logs("cleanlog", "cleanlog")
o.append(console(BX, 190 + bg_.h + 30, BW, cl, 21, rise(4)))
o.append(sat_label(BX, 190 + bg_.h + 30 + 48 + len(cl) * 52 + 14, "열자마자 찍힌 줄", GRAY, rise(4)))
o.append(why("켠 것을 끄는 코드를 켠 코드 바로 옆에 두면 빠뜨리지 않아요", 5))
W("cleanup", o, "useEffect의 함수가 함수를 하나 돌려주면, React는 그걸 정리 함수로 기억해요. 정리 함수는 컴포넌트가 화면에서 사라질 때, 그리고 대괄호의 값이 바뀌어 useEffect를 다시 실행하기 직전에 불려요. setInterval은 타이머 번호를 돌려주니 id에 받아 두고, 정리 함수에서 clearInterval(id)로 그 타이머를 꺼요. Console을 보면 StrictMode가 타이머를 켜고, 정리하고, 다시 켰어요. 그래서 타이머는 하나만 남아서 1초에 1씩 올라가요. 오른쪽은 열고 4초쯤 지난 화면이에요. Console 칸은 타이머 시작과 정리 줄을 찍은 같은 코드로 따로 받았어요." + SHOT + PRET + CONS)

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
P5 = "5. 오류와 함정"
o = [sec("eminus")] + head(P5, "빼기를 막지 않으면 -2잔이 돼요")
bm1 = Browser(96, 200, 520, "minus", h_css=300)
o.append(bm1.html())
o.append(box(1, *bm1.rect(qty_span("minus", "minus"), 4), RED, 4, 8))
o.append(tag(96, 200 + bm1.h + 50, "−를 두 번 누르니 -2잔", RED, 1, 28, lead=False))
eg2 = edf("guard", fs=21, w=1150, top=200, left=674, a=next(k for k, l in enumerate(L("guard")) if "useState(0)" in l),
          b=next(k for k, l in enumerate(L("guard")) if l.strip() == "return (") - 1, folds=None)
o.append(eg2.html())
i_if = eg2.find("if (qty > 0)")
o.append(eg2.tint(2, i_if, 3, GR, 0.22))
o.append(tag(eg2.left, eg2.top + eg2.h + 40, "0보다 클 때만 빼요. 버튼은 onClick={() => minus()}", GR, 2, 26, lead=False))
bm2 = Browser(674, 620, 520, "guard", h_css=300)
o.append(f'<div{rise(3)}>' + bm2.html() + '</div>')
o.append(box(3, *bm2.rect(qty_span("guard", "guard"), 4), GR, 4, 8))
o.append(tag(674 + 560, 700, "+ 한 번, − 세 번을 눌러도 0잔에서 멈춰요", GR, 3, 26, lead=False, w=560))
W("eminus", o, "− 버튼을 달고 setQty(qty - 1)만 적으면 오류 없이 -2잔까지 내려가요. state는 어떤 값이든 받아 주니 말이 안 되는 값은 직접 막아야 해요. minus 함수를 만들어 qty가 0보다 클 때만 setQty를 불러요. 자바스크립트 2강의 if예요. 버튼에서는 onClick={() => minus()}로 이 함수를 불러요. +를 한 번 누르고 −를 세 번 눌러도 0잔에서 멈춰요." + SHOT + PRET)

o = [sec("eloop1")] + head(P5, "함수 몸통에서 setQty를 부르면 화면이 하얘져요")
el1 = edf("loopbody", fs=22, w=1100, top=190, b=next(k for k, l in enumerate(L("loopbody")) if l.strip() == "return (") + 1)
o.append(el1.html())
i_bad = el1.find("setQty(qty + 1);")
o.append(el1.tint(1, i_bad, 1, RED, 0.26))
o.append(tag(el1.end(i_bad) + 30, el1.cy(i_bad), "그릴 때마다 바꿔 달래요", RED, 1, 26))
c1 = logs("loopbody", "loopbody")
o.append(console(96, el1.top + el1.h + 40, 1100, c1, 22, rise(2)))
bl1 = Browser(BX, 190, BW, "loopbody", h_css=300)
o.append(bl1.html())
o.append(sat_label(BX, 190 + bl1.h + 14, "아무것도 안 보여요", GRAY))
LP = ["그려요", "setQty", "다시 그려요", "setQty", "…"]
for k, t_ in enumerate(LP):
    a_ = k * 2 * 3.14159 / 5
o.append(note(BX, 650, BW, "그리기, setQty, 다시 그리기가 끝없이 돌아서 React가 멈춰요.<br>값은 버튼을 누를 때(onClick) 바꿔요.", INK, 26, rise(3)))
W("eloop1", o, "setQty를 함수 몸통에 바로 적으면 화면이 하얗게 비어요. F12 Console에는 Too many re-renders, 다시 그리기가 너무 많다는 오류가 있어요. 그릴 때마다 setQty를 부르고, setQty는 다시 그리게 하고, 다시 그리면 또 setQty를 부르니 끝이 없어요. React가 이걸 알아채고 멈춘 거예요. state는 버튼을 누를 때처럼 무슨 일이 생겼을 때 바꿔요. onClick={setQty(qty + 1)}처럼 괄호까지 적어도 그릴 때 바로 불려서 같은 오류가 나요. 그 차이는 10강에서 자세히 봐요." + SHOT + PRET + CONS)

o = [sec("eloop2")] + head(P5, "대괄호 없는 useEffect에서 setQty를 부르면 끝없이 돌아요")
el2 = edf("loopfx", fs=22, w=1100, top=190, b=next(k for k, l in enumerate(L("loopfx")) if l.strip() == "return (") + 1)
o.append(el2.html())
i_fx = el2.find("useEffect")
o.append(el2.tint(1, i_fx, 3, RED, 0.22))
o.append(tag(el2.end(i_fx + 2) + 30, el2.cy(i_fx + 2), "대괄호가 없어요", RED, 1, 26))
nerr = len([c for c in step("loopfx", "loopfx")["console"] if c["type"] == "error"])
c2 = logs("loopfx", "loopfx")[:2]
o.append(console(96, el2.top + el2.h + 40, 1100, c2, 20, rise(2)))
o.append(p(f"position:absolute;left:96px;top:{el2.top + el2.h + 40 + 48 + 2 * 112}px;font-size:24px;color:{GRAY}", f"1.5초 동안 같은 오류가 {nerr}번 찍혔어요", rise(2)))
o.append(f'<div{rise(3)} style="position:absolute;left:{BX}px;top:190px;width:{BW}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};padding:26px 30px">'
         + p(f"font-size:26px;font-weight:700;color:{GR}", "고치는 법")
         + p(f"margin-top:12px;font-size:24px;line-height:1.5;color:{INK};word-break:keep-all", "1. useEffect 안에서 그 state를 바꾸지 않아요. 누를 때 바꿀 값이면 onClick으로 옮겨요.")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{INK};word-break:keep-all", "2. 대괄호에 [qty]를 적어도 멈추지 않아요. setQty가 qty를 또 바꾸니까요.") + '</div>')
cf = logs("loopfixed", "loopfixed")
o.append(sat_label(BX, 560, "대괄호 [qty]를 적고 setQty를 뺀 코드에서 + 한 번", GRAY, rise(4), 20))
o.append(console(BX, 596, BW, cf[-1:], 21, rise(4)))
W("eloop2", o, "useEffect 안에서 setQty를 부르고 대괄호를 안 적으면 끝없이 돌아요. 대괄호가 없으면 그릴 때마다 실행되고, 실행되면 setQty로 다시 그리게 하니까요. React는 Maximum update depth exceeded, 고치는 횟수가 너무 많다는 오류를 계속 찍어요. 메시지에도 useEffect에 의존성 배열이 없을 때 생긴다고 적혀 있어요. 1.5초 동안 125번이 찍혔어요. 대괄호에 qty를 적어도 멈추지 않아요. setQty가 qty를 바꾸고, qty가 바뀌었으니 또 실행돼요. useEffect 안에서는 그 useEffect를 다시 돌게 하는 state를 바꾸지 않아요. 누를 때 바꿀 값이면 onClick으로 옮겨요. 오른쪽 아래는 대괄호에 qty를 적고 Console에 찍기만 한 코드로, +를 누른 뒤 한 줄만 찍혀요." + PRET + CONS)

o = [sec("enovalue")] + head(P5, "value만 있고 onChange가 없으면 글자가 안 쳐져요")
ev2 = edf("novalue", "components/MenuList.tsx", fs=21, w=1100, top=190, a=next(k for k, l in enumerate(L("novalue", "components/MenuList.tsx")) if "<input" in l),
          b=next(k for k, l in enumerate(L("novalue", "components/MenuList.tsx")) if "/>" in l) + 1, folds=None)
o.append(ev2.html())
i_v2 = ev2.find("value={keyword}")
o.append(ev2.tint(1, i_v2, 1, RED, 0.24))
o.append(tag(ev2.end(i_v2) + 30, ev2.cy(i_v2), "onChange가 빠졌어요", RED, 1, 26))
bn = Browser(BX, 190, BW, "novalue", h_css=250)
o.append(bn.html())
o.append(box(2, *bn.rect(dom("novalue", "novalue")["input"][0]["rect"], 4), RED, 4, 8))
o.append(tag(BX, 190 + bn.h + 46, "라를 쳤는데 칸이 비어 있어요", RED, 2, 26, lead=False))
cn = logs("novalue", "novalue")
o.append(console(96, 640, 1728, cn, 21, rise(3)))
o.append(tag(96, 960, "value를 쓰면 onChange로 setKeyword를 꼭 같이 적어요", GR, 4, 28, lead=False))
W("enovalue", o, "input에 value={keyword}만 적고 onChange를 빠뜨리면 아무리 쳐도 칸이 비어 있어요. 칸에는 늘 keyword가 보이는데 keyword를 바꾸는 코드가 없으니까요. Console에는 onChange 없이 value를 주면 읽기만 하는 칸이 된다는 오류가 찍혀요. VS Code도 setKeyword를 한 번도 안 쓴다고 흐린 글씨로 알려 줘요. value를 쓰면 onChange에서 setKeyword를 같이 불러요." + SHOT + PRET + CONS)

o = [sec("enoimport")] + head(P5, "useState를 가져오지 않으면 useState is not defined")
msg2, code2, *_ = tsc_msg("noimport")
eni = edf("noimport", fs=22, w=1100, top=190, a=0, b=next(k for k, l in enumerate(L("noimport")) if "useState(0)" in l) + 1, folds=None)
i_us = eni.find("useState(0)")
eni.squig = {i_us: "useState"}
o.append(eni.html())
o.append(hover(eni.left + 260, eni.ly(i_us) + eni.fs * 1.7, 640, msg2, code2, 1))
ci = logs("noimport", "noimport")
o.append(console(96, 740, 1100, ci, 22, rise(2)))
o.append(sat_label(96, 740 + 48 + 60, "화면은 하얗게 비고 F12 Console에 이 줄이 있어요", GRAY, rise(2)))
o.append(code_chip(BX - 60, 300, col("import ", SY["ctl"], False) + "{ " + col("useState", SY["fn"], False) + " } " + col("from ", SY["ctl"], False) + col('"react"', SY["str"], False) + ";", 24, rise(3), w=BW + 60))
o.append(tag(BX - 60, 420, "파일 맨 위에 이 줄을 더해요", GR, 3, 26, lead=False))
W("enoimport", o, "useState를 쓰면서 맨 위의 import 줄을 빠뜨리면 VS Code가 useState에 빨간 밑줄을 긋고, 브라우저는 하얗게 비어요. Console에는 useState is not defined, useState가 뭔지 모른다는 오류가 있어요. 파일 맨 위에 import { useState } from \"react\";를 더하면 돼요. useEffect를 쓸 때도 같은 줄에 쉼표로 더해요. VS Code에서 useState를 칠 때 나오는 추천을 고르면 import 줄을 알아서 넣어 주기도 해요." + TSC + PRET + CONS)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"
o = [sec("xmenu")] + head(P6, "메뉴판: 수량, 품절, 검색, 탭 제목을 한 화면에")
bf1 = Tab(96, 190, 520, "final1", h_css=720, tab=dom("final", "final1")["title"])
o.append(bf1.html())
bf2 = Tab(680, 190, 560, "final2", h_css=420, tab=dom("final", "final2")["title"])
o.append(f'<div{rise(4)}>' + bf2.html() + '</div>')
d1 = dom("final", "final1")
LBX = 1330
labels = [(1, "useState로 카드마다 수량", [s for s in d1["span"] if s["text"].endswith("잔")][0]["rect"], VAL, bf1),
          (2, "품절이면 버튼 대신 안내 (8강의 삼항)", [x for x in d1["p"] if "품절이에요" in x["text"]][0]["rect"], GRAY, bf1),
          (3, "if로 0 밑으로 안 내려가요", btn("final", "final1", "−"), GR, bf1)]
for od, t_, r_, c_, b_ in labels:
    x_, y_, w_, h_ = b_.rect(r_, 6)
    o.append(box(od, x_, y_, w_, h_, c_, 4, 8))
d2 = dom("final", "final2")
o.append(box(4, *bf2.rect(d2["input"][0]["rect"], 6), SET, 4, 10))
o.append(box(4, 680 + 14, 190 + 4, 470, 46, FX, 4, 10))
LST = [("useState", "카드마다 qty, MenuList에 keyword", VAL), ("if", "0잔 밑으로 안 내려가게", GR), ("삼항", "품절 카드는 버튼 대신 안내", GRAY),
       ("value + onChange", "검색 칸의 글자", SET), ("filter + map", "찾는 메뉴만 그리기", GR), ("useEffect", "[keyword]가 바뀌면 탭 제목", FX)]
for k, (a_, b_, c_) in enumerate(LST):
    y = 210 + k * 112
    o.append(f'<div{rise(5)}{DELAY(k * 70)} style="position:absolute;left:{LBX}px;top:{y}px;width:494px;height:96px;border-top:2px solid {LINE}">'
             + p(f"margin-top:12px;font-family:{MONO};font-size:24px;font-weight:700;color:{c_}", e(a_))
             + p(f"margin-top:4px;font-size:22px;color:{SUB}", e(b_)) + '</div>')
o.append(tag(680, 190 + bf2.h + 44, "모를 붙여 넣으니 모카만 남고 1잔도 그대로예요", INK, 4, 24, lead=False, w=560))
W("xmenu", o, "오늘 배운 것을 모두 모아 메뉴판을 완성해요. 카드마다 qty state가 있어서 아메리카노는 2잔, 모카는 1잔이에요. 라떼는 품절이라 8강의 삼항으로 버튼 대신 오늘은 품절이에요를 보여 줘요. − 버튼은 if로 0잔 밑으로 안 내려가요. MenuList에는 검색어 keyword state가 있고, filter와 map으로 찾는 메뉴만 그려요. useEffect는 keyword가 바뀔 때 탭 제목을 바꿔요. 모를 붙여 넣으니 모카만 남았어요. 모카 카드는 계속 화면에 있어서 1잔도 남아 있어요. 자판으로 모를 치면 결과가 달라요. ㅁ이 먼저 들어가서 카드 네 장이 모두 화면에서 빠지고, 다시 나타난 모카는 0잔이에요. 화면에서 빠진 카드의 state는 버려지기 때문이에요. 오른쪽 목록은 화면의 어느 부분에 무엇을 썼는지예요. 코드 전문은 챕터 README의 실습에 있어요." + SHOT + " 탭 모양은 브라우저를 따라 그린 그림이고, 탭 글자는 그때 document.title을 읽은 실제 값이에요.", ("p6", "실제 상황"))

o = [sec("xbanner")] + head(P6, "오늘의 추천: 3초마다 바뀌는 띠")
ex = edf("banner", "components/TodayPick.tsx", fs=19, w=1060, top=190, a=0, folds=None)
o.append(ex.html())
i_pk = ex.find("const picks")
i_iv = ex.find("setIndex((prev)")
i_cl = ex.find("return () =>")
i_dp = ex.find("}, []);")
o.append(ex.tint(1, i_iv, 1, SET, 0.24))
o.append(tag(ex.end(i_iv) + 20, ex.cy(i_iv), "0, 1, 2, 0 …", SET, 1, 22))
o.append(ex.tint(2, i_cl, 3, CLEAN, 0.22))
o.append(ex.under(2, i_dp, "[]", DEP, 5))
SH = [("banner0", "열었을 때"), ("banner1", "3초 뒤"), ("banner2", "6초 뒤")]
for k, (sh, lab) in enumerate(SH):
    y = 190 + k * 250
    bb_ = Browser(1200, y, 624, sh, h_css=92, y0=96)
    o.append(f'<div{rise(3 + k)}>' + bb_.html() + '</div>')
    o.append(sat_label(1200, y + bb_.h + 8, lab, GRAY, rise(3 + k), 22))
W("xbanner", o, "메뉴판 맨 위에 오늘의 추천 띠를 달아요. 추천 메뉴 세 개를 배열에 두고, 몇 번째를 보여 줄지 index state에 담아요. 처음 그린 뒤 한 번만 타이머를 켜면 되니 대괄호는 비워요. 3초마다 setIndex((prev) => (prev + 1) % picks.length)로 다음 번호로 넘어가요. 자바스크립트 2강의 나머지 %라서 2 다음은 0으로 돌아가요. 지금 값으로 다음 값을 계산하니 prev 모양을 써요. 정리 함수에서 clearInterval로 타이머를 끄니 StrictMode에서도 3초에 한 칸씩만 넘어가요. 오른쪽은 열고 0초, 3초, 6초에 찍은 화면이에요." + SHOT + PRET)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이럴 때는 이걸 봐요")
TR = [("값은 바뀌는데 화면이 그대로", "그냥 변수이거나, 같은 배열·객체를 고쳐서 넘겼어요", "useState로, [...배열] { ...객체 }로 새로"),
      ("두 번 불렀는데 1만 올라요", "이번 그리기의 qty는 그대로예요", "setQty((prev) => prev + 1)"),
      ("Too many re-renders", "그릴 때마다 setQty를 불러요", "onClick 안으로 옮겨요"),
      ("Maximum update depth exceeded", "useEffect가 자기를 다시 돌게 하는 state를 바꿔요", "누를 때 바꿀 값이면 onClick으로 옮겨요"),
      ("without an `onChange` handler", "value만 있고 onChange가 없어요", "onChange에서 setKeyword"),
      ("useState is not defined", "import가 빠졌어요", 'import { useState } from "react";'),
      ("Console이 두 번씩 찍혀요", "개발 중 StrictMode예요", "그대로 둬요. 타이머는 정리 함수로")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    mono_a = a_.isascii()
    rows_.append(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:640px;box-sizing:border-box;padding-right:24px;font-family:{MONO if mono_a else SANS};font-size:{23 if mono_a else 26}px;font-weight:700;line-height:1.35;color:{RED}", e(a_))
                 + p(f"width:560px;box-sizing:border-box;padding-right:24px;font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", e(b_))
                 + p(f"flex:1;font-family:{MONO if c_.startswith(('set', 'import')) else SANS};font-size:{22 if c_.startswith(('set', 'import')) else 24}px;line-height:1.4;font-weight:700;color:{GR};word-break:keep-all", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막혔을 때 보는 표예요. 값은 바뀌는데 화면이 그대로면 그냥 변수를 썼는지, 배열이나 객체를 직접 고쳐서 넘겼는지 봐요. 두 번 불렀는데 하나만 오르면 prev 모양으로 바꿔요. 화면이 하얗게 비면 F12 Console을 열어 빨간 줄을 읽어요. Too many re-renders는 함수 몸통에서 부른 setQty나, 화살표 없이 onClick={setQty(qty + 1)}로 적은 줄을 봐요. Maximum update depth exceeded는 useEffect 안의 setQty부터 봐요. 대괄호가 없거나 그 state를 대괄호에 적었으면 끝없이 돌아요. Console이 두 번씩 찍히는 건 오류가 아니에요.", ("wrap", "정리"))

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("누르거나 쳐서 바뀌는 값을 화면에 보여 줘요", "useState", "const [qty, setQty] = useState(0);", VAL),
       ("지금 값에 이어서 바꿔요", "prev", "setQty((prev) => prev + 1);", SET),
       ("배열·객체 state를 바꿔요", "새로 만들기", 'setOrders([...orders, "라떼"]);', SET),
       ("입력창 글자를 다뤄요", "value + onChange", "value={keyword} onChange={(e) => setKeyword(e.target.value)}", SET),
       ("그린 다음에 화면 밖 일을 해요", "useEffect", "useEffect(() => { … }, [keyword]);", FX),
       ("켠 것을 꺼야 해요", "정리 함수", "return () => { clearInterval(id); };", CLEAN)]
rows_ = []
for k, (when, what, code, c) in enumerate(RCP):
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:600px;font-size:26px;color:{INK}", e(when))
                 + p(f"width:280px;font-family:{MONO if what.isascii() else SANS};font-size:26px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:21px;color:{SUB};white-space:pre", light(code)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:160px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 챕터")
         + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "카드마다 qty를 따로 세서 부모 컴포넌트는 모두 몇 잔인지 몰라요. 10강에서 state를 부모로 옮기고, 자식은 함수를 불러 알리기만 해요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 누르거나 쳐서 바뀌는 값을 화면에 보여 주려면 useState에 담아요. 지금 값에 이어서 바꿀 때는 prev를 받아요. 배열과 객체는 펼치기로 새로 만들어 넘겨요. 입력창은 value와 onChange 짝으로 다뤄요. 그린 다음에 화면 밖의 일을 할 때는 useEffect를 쓰고, 대괄호로 언제 다시 실행할지 정해요. 타이머처럼 켠 것은 정리 함수로 꺼요. 남은 불편이 하나 있어요. qty가 카드 안에 있으니 부모 컴포넌트는 장바구니에 모두 몇 잔인지 몰라요. 10강에서는 state를 부모인 App으로 옮기고, 카드는 부모가 넘겨준 함수를 불러서 알리기만 해요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "useState와 useEffect를 쓸 때 적는 줄")
CA = [("가져오기", 'import { useEffect, useState } from "react";'), ("만들기", "const [qty, setQty] = useState(0);"), ("빈 배열", "useState<string[]>([])"),
      ("바꾸기", "setQty(qty + 1)"), ("이어서 바꾸기", "setQty((prev) => prev + 1)"), ("배열·객체", "[...orders, x]  { ...option, size: \"L\" }"), ("입력창", "value={keyword}\nonChange={(e) => setKeyword(e.target.value)}")]
CB = [("그릴 때마다", "useEffect(() => { … });"), ("처음 한 번", "useEffect(() => { … }, []);"), ("값이 바뀔 때", "useEffect(() => { … }, [keyword]);"),
      ("정리 함수", "return () => { clearInterval(id); };"), ("hook 자리", "컴포넌트 맨 위, if·for 밖"), ("두 번 찍힘", "개발 중 StrictMode, 지우지 않아요")]


def sheet(x, title, color, rows):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 84 + 32 * b_.count("\n")
        code = b_[0].isascii()
        body = light(b_) if code else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:190px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO if code else SANS};font-size:{21 if code else 24}px;line-height:32px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "useState", VAL, CA)
o += sheet(984, "useEffect", FX, CB)
W("cheatsheet", o, "useState와 useEffect를 쓸 때 적는 줄을 한 장에 모았어요. 왼쪽은 state를 만들고 바꾸는 모양, 오른쪽은 useEffect의 대괄호 세 가지와 정리 함수, hook을 적는 자리예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RC, "왜 state가 필요할까요", "why", "hook"), ("Code", VAL, "useState 하나씩", "read", "vs75"),
         ("Search", SET, "입력창과 state", "input", "search"), ("Clock", FX, "useEffect", "fxwhy", "cleanup"),
         ("Warning", RED, "오류와 함정", "eminus", "enoimport"), ("Star", MAG, "실제 상황", "xmenu", "xbanner")]
SECTIONS["p2"] = {"description": "useState 하나씩", "start": "read"}
SECTIONS["p3"] = {"description": "입력창과 state", "start": "input"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "eminus"}
want = ["cover", "toc", "why", "big", "smallest", "hook", "read", "render", "each", "stale", "twice", "prev", "push", "spread", "angle", "object", "vs75",
        "input", "search", "fxwhy", "shape", "deps", "strict", "timerbad", "cleanup", "eminus", "eloop1", "eloop2", "enovalue", "enoimport",
        "xmenu", "xbanner", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("오늘은 여섯 파트예요. 1파트는 변수로는 화면이 안 바뀌는 장면에서 시작해 useState와 hook을 만나요. 2파트는 useState를 한 줄씩 읽고, 두 번 불러도 1만 오르는 함정과 배열, 객체 state를 봐요. 3파트는 입력창과 검색, 4파트는 useEffect와 정리 함수예요. 5파트는 자주 나는 오류, 6파트는 메뉴판 완성과 오늘의 추천 띠예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-08T05:00:00Z"}, "lists": "js", "title": "useState와 useEffect", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
