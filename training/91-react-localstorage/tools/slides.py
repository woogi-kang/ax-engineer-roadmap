# Slides of deck 91, cover to part 3. Run through gen.py, which defines the helpers.
ADDED = SH["save_added"]["lsSteps"]          # the drawer after each 담기 click (real values)
FULL = ADDED[-1]["cart"]

# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 12강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.14;color:#F6F5F1">localStorage에<br>데이터 저장하기</h1>',
       '<p style="font-size:36px;line-height:1.5;color:#BFC6D4">브라우저 서랍 localStorage에 넣어 두고<br>페이지가 열릴 때 꺼내 와요</p>']
cb = Browser(1130, 170, 560, "lazy_reload", h_css=220, tid="cov-br")
cov.append(cb.html())
cov.append(box(2, *cb.rect(bar("lazy_reload"), 6), "#7FA6F2", 5, 14))
DY = 170 + cb.h + 150
cov.append(drawer(1130, DY, 560, [("cart", short(FULL, 22))], 2, 26, dark=True, tid="cov-dr"))
cov.append(SVG.format(a="", d=f'<path id="cov-path" d="M1410,{170 + cb.h + 8} L1410,{DY - 8}" stroke="none" fill="none"/>'))
cov.append(SVG.format(a=fade(2), d=f'<path d="M1410,{170 + cb.h + 18} L1410,{DY - 18}" stroke="#E79A2C" stroke-width="4" stroke-dasharray="10 10" fill="none"/>'))
cov.append(keycap(1730, 170 + cb.h // 2 - 30, "F5", 3, 34))
cov.append(p(f"position:absolute;left:1130px;top:{DY + 150}px;width:560px;text-align:center;font-size:26px;color:#8D97AA", "F5를 눌러도 3잔 그대로", fade(3)))
W("cover", cov, "오늘은 새로고침해도 장바구니가 남도록 만들어요. 10강에서 만든 카페 앱은 장바구니를 App의 state에 두었어요. state는 메모리에 있어서 새로고침하면 사라져요. 브라우저에는 localStorage라는 서랍이 있어요. 값을 글자로 넣어 두면 새로고침해도, 탭을 닫았다 열어도 남아요. Console에서 서랍 쓰는 법을 먼저 보고, 9강에서 배운 useEffect로 장바구니를 저장하고 불러와요.")
ORDER.append("toc")

P1 = "1. 왜 필요한가"

# ---------- why: F5 empties the cart ----------
o = [sec("why")] + head(P1, "세 잔을 담고 F5를 눌렀더니 장바구니가 비었어요")
bw = Browser(96, 196, 820, "base89_added", h_css=440, tid="why-br")
o.append(bw.html())
o.append(f'<img{fade(2)} src="{img_uri(os.path.join(SHOTS, "base89_reload.png"), (0, 0, 1120, 880))}" style="position:absolute;left:96px;top:{196 + BAR}px;width:820px;height:{bw.h - BAR}px;border-radius:0 0 14px 14px">')
o.append(box(1, *bw.rect(bar("base89_added"), 6), MEM, 5, 14))
o.append(box(3, *bw.rect(bar("base89_reload"), 6), RED, 6, 14))
o.append(shake(3, "why-br"))
STX = 1010
steps = [("1", "아메리카노 2잔, 모카 1잔을 담았어요", "머리말이 장바구니 3잔이 돼요", MEM),
         ("2", "F5를 눌러 새로고침해요", "실수로 탭을 닫았다 열어도 같아요", INK),
         ("3", "장바구니 0잔", "담아 둔 세 잔이 모두 사라졌어요", RED)]
for k, (n, t1, t2, c) in enumerate(steps):
    y = 230 + k * 190
    o.append(f'<div{rise(k + 1)}{DIM("why")} style="position:absolute;left:{STX}px;top:{y}px;width:810px;display:flex;flex-direction:row;gap:28px;align-items:flex-start">'
             f'<p style="flex:none;width:64px;height:64px;border-radius:50%;background:{c};color:#FFFFFF;font-size:34px;font-weight:900;line-height:64px;text-align:center">{n}</p>'
             f'<div style="display:flex;flex-direction:column;gap:10px">' + p(f"font-size:38px;font-weight:700;line-height:1.3;color:{c if k == 2 else INK}", e(t1)) + p(f"font-size:28px;color:{SUB}", e(t2)) + '</div></div>')
o.append(keycap(STX + 92, 230 + 190 + 110, "F5", 2, 30))
o.append(p(f"position:absolute;left:96px;top:{196 + bw.h + 36}px;width:820px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "10강까지 배운 것만으로는 새로고침을 견디지 못해요.", fade(4)))
W("why", o, "10강에서 만든 카페 앱이에요. 아메리카노 2잔과 모카 1잔을 담았더니 머리말에 장바구니 3잔이라고 떠요. 여기서 F5를 눌러 새로고침해 볼게요. 장바구니가 0잔으로 돌아가요. 손님이 실수로 새로고침하거나 탭을 닫았다 열어도 담은 메뉴가 남아 있으면 좋겠어요. 지금까지 배운 useState로는 안 돼요. 왜 그런지 다음 장에서 Console로 확인해요." + SHOT)

# ---------- why2: App runs again from the top ----------
o = [sec("why2")] + head(P1, "F5를 누르면 App이 처음부터 다시 실행돼요")
a_, b_ = rng("why_log", "App.tsx", "function App", "function App")
ew = ed("why_log", "App.tsx", a=a_, b=a_ + 2, top=200, w=900, fs=28)
i_cl = [i for i, l in enumerate(L("why_log")) if "console.log" in l][0]
ew2 = ed("why_log", "App.tsx", a=i_cl - 1, b=i_cl + 1, top=200 + ew.h + 16, w=900, fs=28)
o.append(ew.html())
o.append(ew2.html())
o.append(ew.boxw(1, 1, "useState<CartItem[]>([])", MEM))
o.append(tag(96, 200 + ew.h + ew2.h + 70, "처음 값 [] 로 시작해요", MEM, 1, 30, lead=False))
o.append(ew2.tint(2, 1, 1, EFF, 0.26))
o.append(tag(96, 200 + ew.h + ew2.h + 124, "그릴 때마다 장바구니 잔 수를 찍어요", EFF, 2, 30, lead=False))
LG = [c for c in SH["why_log"]["console"] if c["type"] in ("log", "reload")]
k_r = [i for i, c in enumerate(LG) if c["type"] == "reload"][0]
before = [("info", c["text"], f"App.tsx:{i_cl + 1}") for c in LG[:k_r]]
after = [("info", c["text"], f"App.tsx:{i_cl + 1}") for c in LG[k_r + 1:]]
CX = 1080
o.append(sat_label(CX, 196, "담는 동안", MEM, fade(3), 26))
o.append(console(CX, 236, 744, before, 22, rise(3)))
YB = 236 + 48 + len(before) * 53 + 36
o.append(keycap(CX, YB, "F5", 4, 28))
o.append(sat_label(CX + 110, YB + 14, "새로고침하면 Console도 비고 다시 찍혀요", RED, fade(4), 24))
o.append(console(CX, YB + 76, 744, after, 22, rise(4)))
o.append(ring(5, CX + 18, YB + 76 + 48 + 4, 420, 38, RED, 5))
FY2 = 200 + ew.h + ew2.h + 230
fl = [("F5", INK), ("App() 다시", INK), ("useState([])", MEM), ("0잔", RED)]
fx = 96
for k, (t_, c_) in enumerate(fl):
    o.append(chip(fx, FY2, e(t_), c_, rise(3 + (1 if k else 0)), 28))
    w_ = tw(t_, 28) + 44
    if k < len(fl) - 1:
        o.append(arrow(fx + w_ + 10, FY2 + 30, fx + w_ + 60, FY2 + 30, GRAY, 4, 4, 14))
    fx += w_ + 76
o.append(why("state는 페이지가 살아 있는 동안만 기억해요. 페이지 밖 어딘가에 넣어 둬야 다시 열 때 꺼낼 수 있어요.", 6))
W("why2", o, "App 안에 console.log를 하나 넣고 그릴 때마다 장바구니 잔 수를 찍어 봤어요. 담을 때마다 0, 1, 2, 3잔으로 늘어요. 한 번에 두 줄씩 찍히는 건 개발 서버가 확인하려고 한 번 더 그리기 때문이에요(7강, 9강). 그런데 F5를 누르면 페이지가 처음부터 다시 실행돼요. Console도 비고, App도 처음부터 다시 불려서 useState의 처음 값인 빈 배열로 시작해요. 그래서 0잔이에요. state는 페이지가 살아 있는 동안의 메모리예요. 다시 열어도 남기려면 페이지 밖에 넣어 둘 곳이 필요해요." + PRET + CONS)

# ---------- big picture ----------
o = [sec("big")] + head(P1, "페이지 밖, 브라우저 안에 서랍이 있어요")
BRX, BRY, BRW, BRH = 96, 200, 1300, 700
o.append(f'<div style="position:absolute;left:{BRX}px;top:{BRY}px;width:{BRW}px;height:{BRH}px;box-sizing:border-box;border-radius:20px;background:#ECEAE4;border:3px solid #CFCAC0"></div>')
o.append(f'<div style="position:absolute;left:{BRX}px;top:{BRY}px;width:{BRW}px;height:64px;border-radius:20px 20px 0 0;background:#DEE1E6;display:flex;align-items:center;gap:12px;padding:0 24px;box-sizing:border-box">'
         + "".join(f'<div style="width:18px;height:18px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
         + p(f"margin-left:16px;font-size:24px;font-weight:700;color:{SUB}", "브라우저 (Chrome)") + '</div>')
TBX, TBY, TBW, TBH = BRX + 40, BRY + 100, 500, 560
o.append(f'<div id="big-tab"{rise(1)} style="position:absolute;left:{TBX}px;top:{TBY}px;width:{TBW}px;height:{TBH}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px dashed {MEM}"></div>')
o.append(p(f"position:absolute;left:{TBX + 32}px;top:{TBY + 26}px;font-size:32px;font-weight:900;color:{MEM}", "탭 (페이지의 메모리)", fade(1)))
o.append(p(f"position:absolute;left:{TBX + 32}px;top:{TBY + 80}px;font-size:24px;color:{SUB}", "F5를 누르면 처음부터 다시 시작해요", fade(1)))
o.append(nbox(TBX + 60, TBY + 170, TBW - 120, 140, "cart (state)", MEM, None, 1, fs=32, tid="big-state"))
o.append(p(f'position:absolute;left:{TBX + 60}px;top:{TBY + 170 + 140 + 18}px;width:{TBW - 120}px;text-align:center;font-family:{MONO};font-size:34px;font-weight:900;color:{MEM}', "3잔", ' id="big-sv" data-start="3잔"' + fade(1)))
DRX, DRY, DRW = BRX + 790, BRY + 190, 480
o.append(drawer(DRX, DRY, DRW, [("cart", '"[{…}, {…}]"')], 2, 28, tid="big-drawer"))
o.append(p(f"position:absolute;left:{DRX}px;top:{DRY + 190}px;width:{DRW}px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "탭을 닫아도, F5를 눌러도 남아요. 이 주소(localhost:5173)만 열 수 있어요.", fade(2)))
# save and load paths
SAVE_D = f"M{TBX + TBW - 60},{TBY + 210} C{TBX + TBW + 80},{TBY + 150} {DRX - 160},{DRY + 40} {DRX - 56},{DRY + 70}"
LOAD_D = f"M{DRX - 56},{DRY + 124} C{DRX - 160},{DRY + 300} {TBX + TBW + 80},{TBY + 360} {TBX + TBW - 10},{TBY + 290}"
o.append(SVG.format(a="", d=f'<path id="big-save" d="{SAVE_D}" fill="none" stroke="none"/><path id="big-load" d="{LOAD_D}" fill="none" stroke="none"/>'))
o.append(SVG.format(a=WIPE(3), d=f'<path d="{SAVE_D}" fill="none" stroke="{DRAWER}" stroke-width="5" stroke-dasharray="14 10"/>'))
o.append(label(TBX + TBW + 70, TBY + 110, "저장", DRAWER, 3, 28, mono=False, bg="#ECEAE4"))
o.append(p(f"position:absolute;left:{DRX - 56 - 50}px;top:{DRY + 70 - 22}px;width:100px;padding:4px 0;border-radius:999px;background:{DRAWER};text-align:center;font-family:{MONO};font-size:22px;font-weight:700;color:#FFFFFF", "cart", PATH(3, "big-save", 1300)))
o.append(text(4, "big-sv", "0잔"))
o.append(keycap(TBX + 40, TBY + TBH - 110, "F5", 4, 28))
o.append(tag(TBX + 140, TBY + TBH - 78, "메모리는 비고 서랍은 그대로", RED, 4, 26, lead=False))
o.append(SVG.format(a=WIPE(5), d=f'<path d="{LOAD_D}" fill="none" stroke="{EFF}" stroke-width="5" stroke-dasharray="14 10"/>'))
o.append(label(TBX + TBW + 90, TBY + 400, "불러오기", EFF, 5, 28, mono=False, bg="#ECEAE4"))
o.append(p(f"position:absolute;left:{TBX + TBW - 10 - 50}px;top:{TBY + 290 - 22}px;width:100px;padding:4px 0;border-radius:999px;background:{EFF};text-align:center;font-family:{MONO};font-size:22px;font-weight:700;color:#FFFFFF", "cart", PATH(5, "big-load", 1300)))
o.append(text(5, "big-sv", "3잔"))
# server, next chapter
o.append(f'<div{fade(6)} style="position:absolute;left:1460px;top:{BRY + 200}px;width:364px;height:260px;box-sizing:border-box;border-radius:20px;border:3px dashed #B9BEC8;background:#F1F1EE;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px">'
         f'<x-icon name="Server" style="width:60px;height:60px;color:{GRAY}"></x-icon>' + p(f"font-size:32px;font-weight:900;color:{GRAY}", "서버") + p(f"font-size:24px;color:{GRAY}", "다른 기기와 나누려면 (13강)") + '</div>')
o.append(why("서버 없이 브라우저 혼자 기억하는 가장 작은 저장 방법이라서, 장바구니 같은 내 화면의 값에 딱 맞아요.", 7))
W("big", o, "오늘의 큰 그림이에요. 바깥 큰 상자는 브라우저예요. 그 안의 점선 상자가 지금 열린 탭, 페이지의 메모리예요. useState로 만든 cart가 여기 있어요. 브라우저에는 탭 바깥에 서랍이 하나 있어요. localStorage예요. cart를 글자로 바꿔 서랍에 저장해 두고 F5를 누르면, 메모리의 cart는 0잔으로 돌아가지만 서랍은 그대로예요. 페이지가 다시 열릴 때 서랍에서 꺼내 와 cart에 넣으면 3잔이 돌아와요. 오늘 할 일은 이 저장과 불러오기 두 가지예요. 서랍은 이 브라우저, 이 주소에만 있어요. 다른 기기와 나누려면 서버가 필요하고, 그건 13강에서 배워요.")

# ---------- smallest: two lines, F5, still there ----------
P2 = "2. 서랍 쓰는 법 (Console)"
A = SH["api"]["evals"]
A2 = SH["api2"]["evals"]
PE = SH["persist"]["evals"]


def rows_of(ev, idx):
    return [(ev[i]["code"], ev[i]["result"]) for i in idx]


o = [sec("smallest")] + head(P2, "두 줄로 넣고 꺼내요. F5를 눌러도 남아 있어요")
r1 = rows_of(PE, [0, 1])
o.append(repl(96, 210, 1160, r1, 32, rise(1)))
y1 = 210 + repl_h(r1, 32, 1160)
o.append(tag(1290, 210 + repl_row_y(r1, 0, 32, 1160) - 46, "setItem(이름, 값)", DRAWER, 1, 32, lead=False, mono=True))
o.append(tag(1290, 210 + repl_row_y(r1, 0, 32, 1160), "서랍에 넣어요", SUB, 1, 26, lead=False))
o.append(tag(1290, 210 + repl_row_y(r1, 1, 32, 1160) - 46, "getItem(이름)", EFF, 2, 32, lead=False, mono=True))
o.append(tag(1290, 210 + repl_row_y(r1, 1, 32, 1160), "넣어 둔 글자를 꺼내요", SUB, 2, 26, lead=False))
o.append(keycap(96, y1 + 40, "F5", 3, 30))
o.append(sat_label(206, y1 + 58, "새로고침해서 페이지를 처음부터 다시 열어요", GRAY, fade(3), 26))
r2 = rows_of(PE, [2])
y2 = y1 + 130
o.append(repl(96, y2, 1160, r2, 32, rise(4)))
o.append(ring(5, 96 + 40, y2 + repl_row_y(r2, 0, 32, 1160) - 22, 150, 44, EFF, 5))
o.append(tag(1290, y2 + repl_row_y(r2, 0, 32, 1160) - 24, "그대로 남아 있어요", EFF, 5, 34, lead=False))
o.append(why("화면을 다시 열어도 남아야 하는 값을, 서버를 만들지 않고 브라우저에 맡길 수 있어요.", 6))
W("smallest", o, "가장 짧은 예를 Console에서 쳐 볼게요. npm run dev로 카페 앱을 띄운 브라우저에서 F12를 누르고 Console 탭을 열어요. localStorage.setItem에 이름 cart와 값 latte를 주면 서랍에 넣어요. 넣는 동작은 돌려주는 값이 없어서 undefined가 나와요. localStorage.getItem에 같은 이름을 주면 넣어 둔 글자가 와요. 이제 F5를 눌러요. 새로고침하면 Console도 비어요. 다시 getItem을 쳐 보면 latte가 그대로 나와요. state였다면 사라졌을 값이 남았어요. 오늘 배울 것은 이 두 줄이 전부예요." + CONS)

# ---------- missing / remove ----------
o = [sec("missing")] + head(P2, "없는 이름은 null이 나오고, removeItem으로 빼요")
rm = rows_of(A, [2, 7, 8])
o.append(repl(96, 210, 1100, rm, 30))
ys = [210 + repl_row_y(rm, k, 30, 1100) for k in range(3)]
o.append(ring(1, 96 + 40, ys[0] - 22, 110, 44, RED, 5))
o.append(tag(1220, ys[0] - 30, "없는 이름: 오류 대신 null", RED, 1, 30, lead=False))
o.append(tag(1220, ys[1] - 30, "removeItem(이름): 빼요", DRAWER, 2, 30, lead=False))
o.append(tag(1220, ys[2] - 30, "뺀 뒤에는 다시 null", RED, 3, 30, lead=False))
LS6 = SH["api"]["lsSteps"][6]
DY2 = 210 + repl_h(rm, 30, 1100) + 60
o.append(drawer(96, DY2, 1100, list(LS6.items()), 2, 28, tid="ms-dr"))
o.append(f'<div{fade(2)} style="position:absolute;left:120px;top:{DY2 + 64 + 34}px;width:1052px;height:4px;background:{RED}"></div>')
o.append(tag(1220, DY2 + 64 + 36, "cart 짝이 빠졌어요", RED, 2, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:{DY2 + drawer_h(list(LS6.items()), 28, 1100) + 40}px;width:1700px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "처음 온 손님은 서랍이 비어 있어요. 꺼낸 값이 null일 수 있다고 늘 생각해 둬요.", fade(4)))
W("missing", o, "서랍에 없는 이름을 getItem하면 오류가 나지 않고 null이 와요. 자바스크립트 1강에서 배운 null이에요. 앱을 처음 여는 손님은 서랍이 비어 있으니, 꺼낸 값이 null일 수 있다는 걸 늘 생각해야 해요. removeItem에 이름을 주면 그 짝을 서랍에서 빼요. 아래 서랍 그림에서 cart 줄이 빠졌어요. 뺀 뒤에 다시 getItem하면 null이에요." + CONS)

# ---------- strings only ----------
o = [sec("stronly")] + head(P2, "숫자 3을 넣어도 글자 '3'으로 나와요")
rs = rows_of(A, [3, 4, 5, 6])
o.append(repl(96, 210, 1100, rs, 30))
ys = [210 + repl_row_y(rs, k, 30, 1100) for k in range(4)]
o.append(tag(1220, ys[0] - 30, "숫자 3을 넣었는데", INK, 1, 30, lead=False))
o.append(tag(1220, ys[1] - 30, "작은따옴표가 붙은 '3'", RED, 2, 30, lead=False))
o.append(tag(1220, ys[2] - 30, "typeof가 string이에요", RED, 2, 30, lead=False))
o.append(ring(3, 96 + 40, ys[3] - 22, 100, 44, RED, 5))
o.append(tag(1220, ys[3] - 30, "1을 더했더니 '31'", RED, 3, 30, lead=False))
CY = 210 + repl_h(rs, 30, 1100) + 70
o.append(chip(96, CY, "3", MEM, rise(4), 40))
o.append(arrow(186, CY + 32, 330, CY + 32, DRAWER, 4, 5, 20))
o.append(chip(350, CY, "localStorage", DRAWER, rise(4), 32))
o.append(arrow(640, CY + 32, 780, CY + 32, DRAWER, 4, 5, 20))
o.append(chip(800, CY, "'3'", RED, rise(4), 40))
o.append(p(f"position:absolute;left:96px;top:{CY + 110}px;width:1700px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "서랍은 글자만 받아요. 넣을 때 글자로 바뀌고, 꺼내면 글자예요(자바스크립트 2강의 <b>'3' + 1</b>).", fade(5)))
W("stronly", o, "숫자 3을 setItem으로 넣어 봤어요. getItem으로 꺼내면 숫자가 아니라 작은따옴표가 붙은 글자 3이에요. typeof를 찍어 보면 string이에요. 꺼낸 값에 1을 더하면 자바스크립트 2강에서 본 것처럼 4가 아니라 31이 돼요. 서랍은 글자만 받아요. 넣을 때 글자로 바뀌고, 꺼내면 늘 글자예요. 그럼 배열은 어떻게 될까요? 다음 장에서 봐요." + CONS)

# ---------- objects become [object Object] ----------
o = [sec("objstr")] + head(P2, "배열을 그대로 넣으면 [object Object]가 돼요")
ro = rows_of(A2, [0, 1])
o.append(repl(96, 210, 1300, ro, 30))
ys = [210 + repl_row_y(ro, k, 30, 1300) for k in range(2)]
o.append(tag(1430, ys[0] - 30, "배열을 그대로", INK, 1, 30, lead=False))
o.append(ring(2, 96 + 40, ys[1] - 22, 330, 44, RED, 5))
o.append(tag(1430, ys[1] - 30, "내용이 사라졌어요", RED, 2, 30, lead=False))
OY = 210 + repl_h(ro, 30, 1300) + 80
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{OY}px;width:560px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {MEM};padding:26px 30px">'
         + p(f"font-family:{MONO};font-size:30px;line-height:1.6;color:{INK}", "[{<br>&#160;&#160;name: '라떼',<br>&#160;&#160;qty: 2<br>}]") + '</div>')
o.append(sat_label(96, OY - 40, "넣은 값 (배열)", MEM, fade(3), 26))
o.append(arrow(690, OY + 120, 880, OY + 120, RED, 3, 6, 22))
o.append(drawer(910, OY + 30, 760, [("cart", "[object Object]")], 3, 30, tid="os-dr"))
o.append(sat_label(910, OY - 40, "서랍에 들어간 값 (글자)", DRAWER, fade(3), 26))
o.append(p(f"position:absolute;left:910px;top:{OY + 200}px;width:900px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "자바스크립트 7강에서 객체를 글자에 붙였을 때 본 그 글자예요.<br>라떼도 2도 남지 않았어요.", fade(4)))
W("objstr", o, "배열을 setItem에 그대로 넣으면 어떻게 될까요? 서랍이 글자만 받으니 자바스크립트가 알아서 글자로 바꾸는데, 그 결과가 object Object예요. 자바스크립트 7강에서 객체를 글자에 붙였을 때 본 그 글자예요. 안에 있던 라떼와 2는 이미 사라졌어요. 다시 꺼내도 되돌릴 방법이 없어요. 그래서 넣기 전에 제대로 된 글자로 바꿔야 해요. 자바스크립트 7강에서 배운 JSON이 여기서 다시 나와요." + CONS)

# ---------- JSON round trip ----------
o = [sec("json")] + head(P2, "JSON 글자로 바꿔 넣고, 꺼내서 parse로 되돌려요")
FY = 230
o.append(f'<div id="js-obj"{rise(1)} style="position:absolute;left:96px;top:{FY}px;width:300px;height:150px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {MEM};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">'
         + p(f"font-size:30px;font-weight:900;color:{MEM}", "배열") + p(f"font-family:{MONO};font-size:24px;color:{SUB}", "[{ name, qty }]") + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:560px;top:{FY + 35}px;width:420px;height:80px;box-sizing:border-box;border-radius:10px;background:#FFF1DC;border:3px solid {DRAWER};display:flex;align-items:center;justify-content:center">'
         + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{DRAWER};white-space:nowrap", e('\'[{"name":"라떼","qty":2}]\'')) + '</div>')
o.append(arrow(404, FY + 75, 552, FY + 75, DRAWER, 2, 5, 18))
o.append(label(478, FY + 30, "stringify", DRAWER, 2, 24))
o.append(drawer(1150, FY + 10, 320, [("cart", "글자")], 3, 24, sub=""))
o.append(arrow(988, FY + 75, 1142, FY + 75, DRAWER, 3, 5, 18))
o.append(label(1065, FY + 30, "setItem", DRAWER, 3, 24))
o.append(f'<div{rise(4)} style="position:absolute;left:1524px;top:{FY}px;width:300px;height:150px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {MEM};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">'
         + p(f"font-size:30px;font-weight:900;color:{MEM}", "다시 배열") + p(f"font-family:{MONO};font-size:24px;color:{SUB}", "typeof → object") + '</div>')
o.append(arrow(1478, FY + 75, 1516, FY + 75, EFF, 4, 5, 18))
o.append(label(1497, FY + 190, "getItem → parse", EFF, 4, 24))
rj = rows_of(A2, [4, 5, 6, 7])
JY = FY + 260
o.append(repl(96, JY, 1728, rj, 24, rise(5)))
o.append(why("서랍이 글자만 받으니, 글자로 바꿔 넣고 되돌려 꺼내는 한 쌍이 필요해요. 자바스크립트 7강에서 파일에 저장할 때와 같아요.", 6))
W("json", o, "자바스크립트 7강에서 배운 JSON을 그대로 써요. 배열을 JSON.stringify로 JSON 글자로 바꿔요. 주황 띠가 글자예요. 그 글자를 setItem으로 서랍에 넣어요. 꺼낼 때는 getItem으로 글자를 가져와서 JSON.parse로 다시 배열로 되돌려요. 아래 Console이 실제로 친 네 줄이에요. 되돌린 값의 typeof는 object예요. 넣을 때 stringify, 꺼낼 때 parse. 자바스크립트 7강에서 파일에 쓰고 읽을 때와 같은 한 쌍이에요." + CONS)

# ---------- Application tab ----------
o = [sec("apptab")] + head(P2, "F12 Application 탭에서 서랍 안을 볼 수 있어요")
lsx = SH["api2"]["ls"]
dt, g = devtools(96, 200, 1728, 500, lsx, 28, hl="cart", ids={"cart": "at-row"})
o.append(dt)
o.append(cursor(1, *g["tab_Application"]))
o.append(cursor(2, *g["tree_origin"]))
o.append(spot(3, target="at-row", pad=8, r=8, dim=0.45))
o.append(spot_off(4))
o.append(cursor_off(4))
o.append(keys(4, 96, 750, "Delete", 28))
o.append(p(f"position:absolute;left:300px;top:762px;width:1480px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "줄을 골라 Delete로 지우고, Value를 두 번 눌러 고칠 수 있어요. 뒤에서 일부러 값을 망가뜨릴 때 써요.", fade(4)))
o.append(why("코드가 저장을 제대로 했는지 눈으로 바로 확인할 수 있어요. 저장 코드를 짤 때 이 탭을 같이 열어 둬요.", 5))
W("apptab", o, "서랍 안을 눈으로 보고 싶으면 F12를 누르고 Application 탭을 열어요. 왼쪽 Storage 아래 Local storage를 펼치고 http://localhost:5173을 고르면 오른쪽에 키와 값 표가 나와요. 표의 cart 줄이 방금 Console에서 JSON 글자로 넣은 값이에요. 줄을 골라 Delete를 누르면 지워지고, 값을 두 번 누르면 고칠 수 있어요. 코드가 저장을 제대로 했는지 확인할 때 가장 빠른 방법이에요. 실습하는 동안 이 탭을 열어 둬요." + APPT)

# =====================================================================================================================
# Part 3: useEffect review
# =====================================================================================================================
P3 = "3. useEffect 다시 보기"
o = [sec("deps")] + head(P3, "대괄호에 따라 effect가 언제 실행되는지 달라요")
ee = edr("eff", "App.tsx", "useEffect(() => {", "[cart]);", top=200, w=1000, fs=28)
o.append(ee.html())
ln = [i for i, l in enumerate(ee.lines) if l.strip().startswith("useEffect")]
CL = [c["text"] for c in SH["eff_click"]["console"] if c["type"] == "log"]
lrows = [("info", t, "App.tsx") for t in CL]
CX2 = 1140
o.append(sat_label(CX2, 196, "열고 나서 담기를 한 번 눌렀을 때", INK, fade(1), 24))
o.append(console(CX2, 236, 684, lrows, 24, rise(1)))
RH = 55.8
o.append(outline(5, CX2 - 8, 236 + 48 + 6 * RH - 4, 700, 2 * RH + 8, RED, 4, 10))
o.append(tag(CX2, 236 + 48 + 8 * RH + 44, "담기를 누른 뒤: A와 C만 다시", RED, 5, 26, lead=False))
o.append(sat_label(CX2, 236 + 48 + 8 * RH + 96, "그 위 여섯 줄: 열 때 두 번씩 찍혀요", GRAY, fade(5), 24))
cols = [MAG, EFF, MEM]
labs = ["대괄호 없음: 그릴 때마다", "[]: 처음 한 번만", "[cart]: cart가 바뀔 때"]
for k in range(3):
    o.append(ee.lsp(2 + k, ln[k], 3, cols[k]))
    o.append(dtag(ee, ln[k] + 2, labs[k], cols[k], 2 + k, 26))
o.append(ee.lsp(5, 0, 0) if False else lspot_off(5))
o.append(p(f"position:absolute;left:96px;top:{ee.top + ee.h + 40}px;width:1000px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "B는 처음에만 찍혀요. 두 번씩 찍힌 이유는 다음 장에서 봐요.", fade(5)))
W("deps", o, "9강에서 배운 useEffect의 세 가지 모양을 다시 봐요. 대괄호를 아예 안 쓰면 그릴 때마다 실행돼요. 빈 대괄호는 처음 한 번만이에요. cart가 들어 있으면 cart가 바뀔 때 실행돼요. 오른쪽 Console은 페이지를 열고 담기를 한 번 눌렀을 때 실제로 찍힌 줄이에요. 처음에는 A, B, C가 찍혀요. 담기를 누르면 cart가 바뀌니까 A와 C만 다시 찍혀요. 열 때 A, B, C가 두 번씩 찍힌 까닭은 다음 장에서 봐요." + PRET + CONS)

o = [sec("strict")] + head(P3, "개발 서버는 처음에 effect를 한 번 더 실행해 봐요")
MT = open("/tmp/main.tsx").read().rstrip("\n").split("\n") if os.path.exists("/tmp/main.tsx") else []
em = Ed(96, 200, 820, MT, fname="main.tsx", fs=26, path="my-cafe › src › main.tsx")
o.append(em.html())
i_sm = em.find("<StrictMode>")
o.append(em.tint(1, i_sm, 3, MAG, 0.28))
o.append(dtag(em, i_sm, "3강에서 본 그 줄", MAG, 1, 24))
LD = [c["text"] for c in SH["eff_load"]["console"] if c["type"] == "log"]
TX = 1000
lane = [("1", "처음 그리고 effect 실행", LD[:3], MEM), ("2", "개발 서버만: 정리하고 한 번 더", LD[3:6], MAG)]
for k, (n, t, rows, c) in enumerate(lane):
    y = 200 + k * 330
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{TX}px;top:{y}px;width:824px;height:300px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {c};padding:22px 30px">'
             + p(f"font-size:30px;font-weight:900;color:{c}", f"{n}. {e(t)}")
             + "".join(p(f"margin-top:14px;font-family:{MONO};font-size:28px;color:{INK}", e(r)) for r in rows) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{200 + em.h + 40}px;width:820px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "effect가 두 번 실행돼도 결과가 같은지 미리 시험하는 장치예요. 배포한 화면에서는 한 번만 실행돼요.", fade(4)))
o.append(p(f"position:absolute;left:96px;top:{200 + em.h + 180}px;width:820px;font-size:30px;line-height:1.5;font-weight:700;color:{RED};word-break:keep-all", "이 한 번 더가 4파트의 함정을 드러내요.", fade(5)))
W("strict", o, "개발 서버는 처음에 effect를 한 번 더 실행해 봐요. 앞 장에서 A, B, C가 두 번씩 찍힌 까닭이에요. 3강에서 본 main.tsx의 StrictMode가 개발 서버에서만 effect를 한 번 정리했다가 다시 실행해 봐요. effect가 두 번 실행돼도 결과가 같은지 개발하는 동안 미리 시험하려는 장치예요. 배포한 화면에서는 한 번만 실행돼요. 이 한 번 더 실행하는 동작이 4파트의 함정을 드러내요." + PRET + CONS)
