# Slides of deck 93, part 4 to the end. Run through gen.py, which defines the helpers.

# =====================================================================================================================
# Part 4: the class issue
# =====================================================================================================================
o = [sec("ob1")] + head(P4, "try로 감쌌는데 catch가 한 번도 안 불려요")
eo = ed("e_outside", a=25, b=37, top=196, w=1110, fs=26)
o.append(eo.html())
i_c = eo.find("loadMenus();")
o.append(eo.boxw(1, i_c, "loadMenus();", BADC))
o.append(tag(eo.end(i_c) + 26, eo.cy(i_c), "부르기만 해요", BADC, 1, 24))
bo1 = Browser(BX, 196, BW, "eo_down", h_css=326)
o.append(bo1.html())
o.append(spot(2, *bo1.rect(pr("eo_down", "찾는"), 14), pad=8))
o.append(spot_off(3))
rows = con_rows("eo_down", "e_outside", skip_net=True)[-1:]
o.append(console(BX, 196 + bo1.h + 24, BW, rows, 21, rise(3)))
o.append(eo.boxw(4, eo.find("} catch"), "} catch (err) {", BADC))
o.append(tag(96, eo.top + eo.h + 50, "서버는 꺼졌는데 안내도 없고, catch의 setError도 실행되지 않았어요", INK, 4, 30, lead=False))
o.append(sat_label(BX, 196 + bo1.h + 24 + 140, "loadMenus 함수 안에서 throw해도 같아요", GRAY, fade(3), 22))
W("ob1", o, "수업에서 겪은 문제예요. try와 catch로 감쌌는데 서버를 끄니 catch가 한 번도 실행되지 않았어요. 화면에는 메뉴를 불러오지 못했어요 대신 찾는 메뉴가 없어요가 떠요. error에 글이 담기지 않았다는 뜻이에요. Console에는 Uncaught in promise라는 빨간 줄이 남아요. 붙잡히지 않은 오류가 나중에 터졌다는 뜻이에요. 이 코드에서 try는 loadMenus 함수를 부르기만 해요. 그 함수 안의 await는 try 바깥에 있어요. 이게 왜 안 되는지 시간 순서로 따라가 봐요." + SHOT + CONS + PRET)

o = [sec("ob2")] + head(P4, "Console 번호가 말해 줘요: 3번이 4번보다 먼저예요")
eT = ed("e_outside", a=25, b=37, top=196, w=980, fs=24)
o.append(eT.html())
eF = ed("e_outside", a=16, b=19, top=eT.top + eT.h + 22, w=980, fs=24)
o.append(eF.html())
CT = 520
rows = con_rows("eo_down", "e_outside", skip_net=True)
o.append(console(1200, CT, 624, rows[:4], 21, rise(1)))
RH = 52
LC = [(eT, eT.find('"1. '), 0, OKC, 1), (eT, eT.find('"2. '), 1, OKC, 1), (eT, eT.find('"3. '), 2, FINC, 1), (eF, eF.find('"4. '), 3, BADC, 2)]
for (ed_, i, r, c, od) in LC:
    o.append(link(od, ed_.end(i) + 10, ed_.cy(i), 1192, CT + 48 + r * RH + RH / 2, c, 4))
o.append(tag(1200, 210, "1, 2, 3이 먼저 끝났어요", OKC, 1, 28, lead=False))
o.append(tag(1200, 266, "4번은 서버가 답한 뒤에야 찍혀요", BADC, 2, 28, lead=False))
o.append(tag(1200, 340, "finally는 이미 끝났어요. 서버 답은 아직인데 loading이 꺼졌어요", INK, 3, 26, lead=False, w=620))
W("ob2", o, "순서를 눈으로 보려고 console.log에 번호를 붙였어요. 1번은 try 안에서 loadMenus를 부르기 직전, 2번은 loadMenus 부르기가 끝난 직후, 3번은 finally 안이에요. 4번은 loadMenus 안에서 서버의 답이 온 뒤에 찍어요. Console에는 1, 2, 3이 먼저 찍히고 4가 그다음에 찍혀요. 서버가 답하기도 전에 try와 finally가 모두 끝났다는 뜻이에요. 그래서 finally 안의 setLoading(false)도 너무 일찍 실행돼서, 아직 메뉴가 안 왔는데 loading이 꺼졌어요. 개발 중에는 effect가 두 번 실행돼서 줄이 두 번씩 찍히지만, 슬라이드에는 한 번씩만 옮겼어요." + CONS + PRET)

# time line: the same picture twice, outside then inside (magic move between them)
X0, XE = 380, 1800
LY = {"try": 280, "wait": 420, "con": 566, "load": 712}
AXY2 = 840
BH = 54


def lane_labels(names):
    out = []
    for key, (nm, c) in names.items():
        out.append(p(f"position:absolute;left:96px;top:{LY[key] + 10}px;width:260px;font-family:{SANS if key == "con" else MONO};font-size:26px;font-weight:700;color:{c}", e(nm), f' id="ob-l-{key}"'))
    return out


def bar2(tid, x1, x2, key, color, attrs=""):
    return f'<div id="{tid}"{attrs} style="position:absolute;left:{x1}px;top:{LY[key]}px;width:{x2 - x1}px;height:{BH}px;border-radius:12px;background:{color}"></div>'


def bar_txt(x1, x2, key, txt, color, attrs="", fs=24):
    return p(f"position:absolute;left:{x1}px;top:{LY[key]}px;width:{x2 - x1}px;height:{BH}px;font-size:{fs}px;font-weight:700;line-height:{BH}px;text-align:center;white-space:nowrap;color:{color}", txt, attrs)


def axis2(order=None):
    at = fade(order) if order else ""
    return [arrow(X0 - 20, AXY2, XE + 10, AXY2, GRAY, order, 4, 16).replace("<svg", '<svg id="ob-axis"', 1),
            p(f"position:absolute;left:{XE - 60}px;top:{AXY2 + 14}px;font-size:24px;color:{GRAY}", "시간 →", ' id="ob-axl"' + at)]


def net(x1, x2, color, label, attrs=""):
    return [f'<div id="ob-net"{attrs} style="position:absolute;left:{x1}px;top:{LY["try"] - 46}px;width:{x2 - x1}px;height:{LY["wait"] + BH + 18 - LY["try"] + 46}px;box-sizing:border-box;border:4px dashed {color};border-radius:16px;background:rgba(36,89,201,0.07)"></div>',
            p(f"position:absolute;left:{x1 + 14}px;top:{LY['try'] - 40}px;font-size:22px;font-weight:700;color:{color};white-space:nowrap", label, attrs)]


XX = 1480    # where the server's answer arrives and throw runs
NAMES = {"try": ("try 블록", TRYC), "wait": ("loadMenus 안", WAIT), "con": ("오류가 간 곳", RED), "load": ("loading", FINC)}
# ---- before: try around the call
TE = 640
o = [sec("ob3")] + head(P4, "try가 먼저 끝나고, 오류는 한참 뒤에 터져요")
o += lane_labels(NAMES)
o += axis2()
o += net(X0 - 10, TE + 10, TRYC, "catch가 받아 주는 구간", rise(1))
o.append(bar2("ob-try", X0, TE, "try", TRYC, rise(1)))
o.append(bar_txt(X0, TE, "try", "1 · 부르기 · 2 · 3", "#FFFFFF", rise(1)))
o.append(bar2("ob-lt", X0, TE, "load", WAIT, rise(1)))
o.append(bar_txt(X0, TE, "load", "true", "#FFFFFF", rise(1)))
o.append(bar2("ob-lf", TE, XE, "load", "#9AA1AE", rise(1)))
o.append(bar_txt(TE, XE, "load", "false: 메뉴가 오기 전에 꺼졌어요", "#FFFFFF", rise(1)))
o.append(bar2("ob-wait", X0 + 20, XX, "wait", "#F3E2BF", WIPE(2)))
o.append(bar_txt(X0 + 20, XX, "wait", "await fetch: 서버를 기다려요 …", WAIT, WIPE(2)))
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible"><path id="ob3-p" d="M{X0},0 L{XX},0" fill="none" stroke="none"/></svg>')
o.append(f'<div{PATH(2, "ob3-p", 2400)} style="position:absolute;left:{XX - 3}px;top:{LY["try"] - 40}px;width:6px;height:{LY["wait"] + BH + 20 - LY["try"] + 40}px;border-radius:3px;background:{RED};opacity:.55"></div>')
o.append(p(f"position:absolute;left:{XX - 33}px;top:{LY['wait'] - 6}px;width:66px;height:66px;border-radius:50%;background:{BADC};color:#FFFFFF;font-size:38px;font-weight:900;line-height:66px;text-align:center", "✕", ' id="ob-x"' + rise(3)))
o.append(arrow(XX, LY["wait"] + 64, XX, LY["con"] - 6, BADC, 3, 5, 16))
o.append(p(f"position:absolute;left:{XE - 640}px;top:{LY['con']}px;width:640px;height:{BH}px;box-sizing:border-box;border-radius:12px;background:#FCEBEB;border:2px solid #F5C6C6;font-family:{MONO};font-size:22px;line-height:{BH - 4}px;text-align:center;color:#C5221F;white-space:nowrap", "Uncaught (in promise) Error: … 502", ' id="ob-con"' + rise(3)))
o.append(shake(3, "ob-net"))
o.append(tag(96, 960, "오류가 터질 때 try는 이미 끝났어요. 받아 줄 catch가 없어요", INK, 4, 32, lead=False))
W("ob3", o, "앞 장의 Console 순서를 시간 위에 그렸어요. 맨 위가 try 블록이에요. loadMenus를 부르고 1, 2, 3을 찍기까지 순식간에 끝나요. 파란 점선 상자가 catch가 오류를 받아 줄 수 있는 구간이에요. 그 짧은 구간이 끝나면 finally가 loading을 false로 꺼요. 메뉴는 아직 안 왔는데 말이에요. 그동안 loadMenus 안에서는 await fetch가 서버를 기다려요. 서버가 502를 돌려주고 throw가 실행되는 건 한참 뒤예요. 빨간 표시가 오류가 터지는 순간인데, 점선 상자 밖이라서 받아 줄 catch가 없어요. 그래서 Console에 Uncaught in promise가 남아요.")

# ---- after: try inside, around the await
TI = 1600
o = [sec("ob3b", transition="magic")] + head(P4, "try를 await 둘레로 옮기면, 오류가 구간 안에서 터져요")
NAMES2 = dict(NAMES)
NAMES2["try"] = ("try (함수 안)", TRYC)
o += lane_labels(NAMES2)
o += axis2()
o += net(X0 - 10, TI + 10, TRYC, "catch가 받아 주는 구간: 서버가 답할 때까지")
o.append(bar2("ob-try", X0, TI, "try", TRYC))
o.append(bar_txt(X0, XX - 40, "try", "try { await fetch … }", "#FFFFFF"))
o.append(bar2("ob-wait", X0 + 20, XX, "wait", "#F3E2BF"))
o.append(bar_txt(X0 + 20, XX, "wait", "await fetch: 서버를 기다려요 …", WAIT))
o.append(p(f"position:absolute;left:{XX - 33}px;top:{LY['wait'] - 6}px;width:66px;height:66px;border-radius:50%;background:{BADC};color:#FFFFFF;font-size:38px;font-weight:900;line-height:66px;text-align:center", "✕", ' id="ob-x"'))
o.append(bar2("ob-lt", X0, TI, "load", WAIT))
o.append(bar_txt(X0, TI, "load", "true: 기다리는 동안 '불러오는 중이에요…'", "#FFFFFF"))
o.append(bar2("ob-lf", TI, XE, "load", "#9AA1AE"))
o.append(bar_txt(TI, XE, "load", "false", "#FFFFFF"))
o.append(arrow(XX, LY["wait"] + 64, XX, LY["con"] - 6, OKC, 1, 5, 16))
o.append(p(f"position:absolute;left:{XE - 840}px;top:{LY['con']}px;width:840px;height:{BH}px;box-sizing:border-box;border-radius:12px;background:#E6F4EC;border:2px solid #B5DEC5;font-size:24px;font-weight:700;line-height:{BH - 4}px;text-align:center;color:{OKC};white-space:nowrap", "catch가 받아요: setError(\"메뉴를 불러오지 못했어요\")", ' id="ob-con"' + rise(1)))
o.append(p(f"position:absolute;left:{TI - 150}px;top:{LY['load'] + BH + 14}px;width:300px;text-align:center;font-size:24px;font-weight:700;color:{FINC}", "finally가 여기서 꺼요", rise(2)))
o.append(tag(96, 960, "바뀐 것은 try의 자리 하나예요. 이제 오류도 loading도 제때 처리돼요", INK, 3, 32, lead=False))
W("ob3b", o, "같은 시간표에서 try의 자리만 바꿨어요. try와 catch를 loadMenus 함수 안, await fetch 둘레로 옮긴 모양이에요. await가 있는 줄에서 함수가 멈춰 서버를 기다리는 동안 try도 계속 열려 있어요. 그래서 파란 점선 상자가 서버가 답할 때까지 늘어나요. 502가 와서 throw가 실행되는 순간이 상자 안이라서 catch가 받아요. catch는 setError로 안내 글을 담아요. finally도 그다음에 실행되니까 loading은 기다리는 내내 true였다가 답이 온 뒤에 꺼져요. 바뀐 것은 try의 자리 하나예요.")

# await ties the error to the try
o = [sec("ob4")] + head(P4, "await가 있어야 try가 열린 채로 기다려요")
EA = Ed(96, 230, 760, ["try {", "  loadMenus();", "} catch (err) {", '  setError("…");', "}"], fname="바깥", fs=36, folder="함수 밖에서 부르면", path="함수 밖에서 부르면", lh=1.55)
EB = Ed(984, 230, 840, ["try {", '  const res = await fetch("/api/menus.json");', "  const data = await res.json();", "  setMenus(data);", "} catch (err) {", '  setError("…");', "}"], fname="안쪽", fs=28, folder="함수 안에서 await하면", path="함수 안에서 await하면", lh=1.55)
o.append(EA.html() + EB.html())
o.append(EA.tint(1, 0, 3, BADC, 0.22))
o.append(EB.tint(2, 0, 5, OKC, 0.22))
o.append(p(f"position:absolute;left:96px;top:{EA.top + EA.h + 28}px;width:760px;font-size:30px;font-weight:900;line-height:1.4;color:{BADC}", "try가 열려 있는 시간: 순식간", fade(1)))
o.append(p(f"position:absolute;left:96px;top:{EA.top + EA.h + 84}px;width:760px;font-size:26px;line-height:1.45;color:{SUB}", "loadMenus()는 Promise만 돌려주고 바로 다음 줄로 가요. 자바스크립트 12강의 Promise { &lt;pending&gt; }가 바로 이거예요", fade(1)))
o.append(p(f"position:absolute;left:984px;top:{EB.top + EB.h + 28}px;width:840px;font-size:30px;font-weight:900;line-height:1.4;color:{OKC}", "try가 열려 있는 시간: 서버가 답할 때까지", fade(2)))
o.append(p(f"position:absolute;left:984px;top:{EB.top + EB.h + 84}px;width:840px;font-size:26px;line-height:1.45;color:{SUB}", "await 줄에서 함수가 멈춰 기다려요. 그 사이 오류가 나면 try가 받아요", fade(2)))
o.append(why("오류가 터지는 줄이 try 안에 있어야 해서, try를 부르는 곳이 아니라 await가 있는 곳에 둬요.", 3))
W("ob4", o, "왼쪽은 함수를 부르는 곳에 try를 둔 모양이에요. loadMenus 함수를 부르면 함수는 서버를 기다리지 않고 약속, 즉 Promise만 돌려줘요. 자바스크립트 12강에서 본 Promise 대기 중이 바로 이거예요. try는 그 Promise를 받자마자 다음 줄로 가서 끝나 버려요. 오른쪽은 함수 안에서 await를 쓴 모양이에요. await가 있는 줄에서 함수가 멈춰서 서버의 답을 기다리고, 그동안 try는 열려 있어요. 오류가 나면 그 자리에서 바로 catch로 가요. 오류가 터지는 줄이 try 안에 있느냐가 기준이에요." + PRET)

# the fix
o = [sec("ob5")] + head(P4, "try와 catch를 async 함수 안, await 둘레로 옮겨요")
eBe = ed("e_outside", a=25, b=37, left=96, top=230, w=820, fs=22)
eAf = ed("full", a=16, b=33, left=984, top=230, w=840, fs=22)
o.append(eBe.html() + eAf.html())
o.append(p(f"position:absolute;left:96px;top:176px;font-size:30px;font-weight:900;color:{BADC}", "고치기 전: 부르는 곳에 try", fade(1)))
o.append(p(f"position:absolute;left:984px;top:176px;font-size:30px;font-weight:900;color:{OKC}", "고친 뒤: 함수 안에 try", fade(1)))
o.append(eBe.tint(1, eBe.find("try {"), 1, BADC, 0.34))
o.append(eAf.tint(2, eAf.find("try {"), 1, OKC, 0.34))
o.append(eAf.tint(2, eAf.find("} catch"), 1, OKC, 0.34))
o.append(eAf.tint(2, eAf.find("} finally"), 1, OKC, 0.34))
o.append(tag(984, 230 + eAf.h + 36, "부르는 줄은 그냥 loadMenus(); 한 줄이면 돼요", OKC, 3, 28, lead=False))
o.append(tag(96, 230 + eBe.h + 36, "오류 처리는 이쪽에 없어요", BADC, 3, 28, lead=False))
W("ob5", o, "고치는 방법은 try, catch, finally를 loadMenus 함수 안으로 옮기는 거예요. await fetch와 await res.json이 있는 줄을 try가 감싸요. 그러면 서버가 답할 때까지 try가 열려 있어서 오류가 나면 catch가 받아요. finally도 그 함수 안에 있어서 답이 온 뒤에 실행돼요. 서버가 늦게 답하면 loading도 그만큼 true로 남아 있어요. useEffect 안에서는 loadMenus를 부르기만 하면 돼요. 앞 화면 왼쪽의 세 줄 log는 확인용이라 함께 지웠어요." + PRET)

# three shapes
o = [sec("ob6")] + head(P4, "useEffect에 async를 붙이는 것도 방법이 아니에요")
SH_ = [("try { loadMenus(); } catch …", "catch가 안 불려요. Console에 Uncaught (in promise)", BADC, "✕", 1),
       ("useEffect(async () => { … })", "VS Code 빨간 줄, 화면이 하얗게 비어요", BADC, "✕", 2),
       ("async function loadMenus() {\n  try { await … } catch … finally …\n}\nloadMenus();", "세 화면이 모두 나와요", OKC, "✓", 4)]
for k, (code_, res_, c, mk, od) in enumerate(SH_):
    y = 210 + k * 230
    nl = code_.count("\n") + 1
    o.append(f'<div{rise(od)} style="position:absolute;left:96px;top:{y}px;width:1020px;height:200px;box-sizing:border-box;border-left:6px solid {c};padding-left:28px;display:flex;flex-direction:row;align-items:center;gap:28px">'
             + p(f"width:60px;flex:none;font-size:56px;font-weight:900;color:{c}", mk)
             + f'<div style="flex:1;display:flex;flex-direction:column;gap:12px">' + p(f"font-family:{MONO};font-size:26px;line-height:1.45;color:{INK};white-space:pre", light(code_)) + p(f"font-size:26px;font-weight:700;color:{c}", e(res_)) + '</div></div>')
msg, code_, _, _, _ = tsc_msg("e_asyncfx")
o.append(hover(1180, 210, 644, msg.split("\n")[0], code_, 2, 21))
bea = Browser(1180, 420, 420, "ea", h_css=200)
o.append(bea.html(extra=""))
ea_rows = [("error", "useEffect must not return anything besides a function, which is used for clean-up.", ""), ("error", "Uncaught TypeError: destroy is not a function", "")]
o.append(console(1180, 420 + bea.h + 24, 644, ea_rows, 20, rise(3)))
o.append(sat_label(1180, 420 + bea.h + 24 + 200, "useEffect 안의 함수는 정리 함수만 돌려줄 수 있어요", GRAY, fade(3), 22))
W("ob6", o, "수업에서 이런 시도도 나올 수 있어요. 안에서 await를 쓰고 싶으니 useEffect에 넘기는 함수에 async를 붙이는 거예요. 하지만 async 함수는 늘 Promise를 돌려줘요. useEffect는 그 자리에 정리할 때 실행할 함수만 돌려받기로 약속돼 있어요. VS Code가 EffectCallback에 맞지 않는다는 빨간 줄을 긋고, 실행하면 React가 정리 함수 자리에 Promise가 왔다는 메시지를 남기며 화면이 하얗게 비어요. React 메시지가 고치는 방법도 알려 줘요. 안쪽에 async 함수를 따로 만들고 바로 부르는 모양이에요. 지금까지 쓴 그 모양이에요." + TSC + CONS + SHOT + PRET)

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "catch에서 setError를 빼면 '없어요'로 보여요")
e7 = ed("e_swallow", a=11, b=30, top=196, w=1110, fs=22, squig={1: "setError"})
o.append(e7.html())
msg, code_, _, _, _ = tsc_msg("e_swallow")
i_se = e7.find("const [error")
o.append(hover(e7.left + 560, e7.ly(i_se) + 70, 520, msg, code_, 1, 18))
i_cat = e7.find("console.error")
o.append(e7.tint(2, i_cat, 1, BADC, 0.28))
o.append(tag(e7.end(i_cat) + 26, e7.cy(i_cat), "여기에 setError가 없어요", BADC, 2, 24))
bsw = Browser(BX, 196, BW, "sw_down", h_css=326)
o.append(bsw.html())
o.append(spot(3, *bsw.rect(pr("sw_down", "찾는"), 14), pad=8))
o.append(spot_off(4))
o.append(tag(BX, 196 + bsw.h + 30, "실패했는데 '메뉴가 없어요'라고 말해요", BADC, 3, 26, lead=False))
W("er1", o, "console.error만 적고 setError를 빼먹으면 어떻게 될까요. 서버를 끄면 catch는 실행돼서 Console에는 오류가 찍히지만 error는 계속 null이에요. 화면은 loading이 꺼졌고 error도 없고 menus는 비어 있으니 찾는 메뉴가 없어요가 떠요. 서버가 고장 난 건데 메뉴가 없다고 거짓말하는 셈이에요. 화면에는 오류가 안 보여서 Console을 열어야 까닭을 알 수 있어요. 다행히 VS Code가 setError를 만들었는데 한 번도 읽지 않았다고 알려 줘요. 이런 회색, 빨간 줄은 그냥 넘기지 말고 읽어 봐요." + TSC + SHOT + PRET)

o = [sec("er2")] + head(P5, "다시 시도할 때 error를 비우지 않으면 옛 오류가 남아요")
e8 = ed("e_noreset", a=16, b=22, top=196, w=1110, fs=30)
o.append(e8.html())
i_sl = e8.find("setLoading(true)")
o.append(e8.tint(1, i_sl, 1, WAIT, 0.28))
o.append(tag(e8.end(i_sl) + 26, e8.cy(i_sl), "기다리는 중으로 되돌려요", WAIT, 1, 24))
o.append(tag(96, e8.top + e8.h + 40, "빠진 줄: setError(null);", BADC, 2, 32, lead=False))
bnr = Browser(BX, 196, BW, "nr", h_css=560, y0=206)
o.append(bnr.html())
o.append(box(3, *bnr.rect(pr("nr", "메뉴를 불러오지"), 10), BADC, 4, 14))
o.append(tag(BX, 196 + bnr.h + 30, "다시 시도했더니 메뉴와 오류 글이 같이 나와요", BADC, 3, 26, lead=False, w=574))
o.append(tag(96, e8.top + e8.h + 110, "성공해도 error에 옛 글이 남아 있으면 조건이 계속 참이에요", INK, 4, 30, lead=False))
W("er2", o, "다시 시도 버튼을 만들면 함정이 하나 더 있어요. 다시 시도를 누르면 loading을 true로 되돌려요. 그런데 error를 비우는 setError(null)을 빼먹었어요. 서버를 켜고 다시 시도하면 메뉴는 잘 오는데 아까의 불러오지 못했어요 안내가 그대로 위에 남아요. error 값이 그대로라서 error && 조건이 아직 참이기 때문이에요. 새로 시작할 때는 loading은 true로, error는 null로 되돌려요. 이 오류도 Console에는 아무것도 안 찍혀요." + SHOT + PRET)

TR = [("Uncaught (in promise) Error: 서버 응답 오류: 502", "async 함수 밖의 try가 못 잡았어요", "try와 catch를 함수 안 await 둘레로 옮겨요"),
      ("SyntaxError: Unexpected token '<', \"<!DOCTYPE \"... is not valid JSON", "404 HTML을 JSON으로 읽었어요", "if (!res.ok) { throw … }를 res.json() 앞에"),
      ("Failed to execute 'json' on 'Response': Unexpected end of JSON input", "서버가 꺼져 빈 답이 왔어요", "res.ok로 먼저 거르고, 서버를 켜요"),
      ("TS2345 … 'EffectCallback' / destroy is not a function", "useEffect에 async를 붙였어요", "안쪽에 async function을 만들어 불러요"),
      ("'setError' is declared but its value is never read", "catch에서 안내 글을 안 남겼어요", "catch 안에 setError(…)를 적어요"),
      ("화면: 계속 불러오는 중이에요…", "setLoading(false)에 못 닿아요", "finally 안으로 옮겨요"),
      ("화면: 오류 글과 메뉴가 같이 보여요", "다시 시도 때 error를 안 비웠어요", "시작할 때 setError(null)")]
o = [sec("trouble")] + head("정리", "막혔을 때 보는 표")
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    mono_a = not a_.startswith("화면")
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;box-sizing:border-box;padding-right:24px;font-family:{MONO if mono_a else SANS};font-size:{22 if mono_a else 26}px;font-weight:700;line-height:1.35;color:{RED}", e(a_))
                 + p(f"width:440px;box-sizing:border-box;padding-right:24px;font-size:26px;line-height:1.4;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;line-height:1.4;font-weight:700;color:{OKC}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막혔을 때 보는 표예요. 앞의 다섯은 Console이나 VS Code에 나오는 메시지이고, 뒤의 둘은 메시지 없이 화면만 이상한 경우예요. Uncaught in promise가 보이면 try가 함수 밖에 있는지 봐요. Unexpected token 아래 괄호 문자가 보이면 404 페이지를 JSON으로 읽은 거예요. res.ok 확인을 res.json 앞에 넣어요. 서버를 껐을 때 나는 Unexpected end of JSON input도 같은 방법으로 먼저 걸러요. 화면이 계속 불러오는 중이면 setLoading(false)가 finally에 있는지, 오류 글과 메뉴가 같이 보이면 시작할 때 setError(null)이 있는지 확인해요.")

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "다시 시도 버튼은 숫자 하나를 올려서 effect를 다시 불러요")
e9 = ed("retry", a=16, b=37, top=196, w=1100, fs=20)
o.append(e9.html())
i_d = e9.find("[tryCount]")
o.append(e9.boxw(1, i_d, "[tryCount]", TRYC))
o.append(tag(e9.end(i_d) + 26, e9.cy(i_d), "이 숫자가 바뀌면 다시 실행", TRYC, 1, 22))
i_r1 = e9.find("setLoading(true)")
o.append(e9.tint(2, i_r1, 2, WAIT, 0.26))
o.append(tag(e9.end(i_r1) + 26, e9.cy(i_r1), "처음 상태로 되돌려요", WAIT, 2, 22))
e9s = ed("retry", a=12, b=14, left=1260, top=196, w=564, fs=20, path="")
o.append(e9s.html())
o.append(e9s.tint(1, e9s.find("tryCount"), 1, TRYC, 0.30))
e9b = ed("retry", a=54, b=66, left=1260, top=e9s.top + e9s.h + 24, w=564, fs=19, path="")
o.append(e9b.html())
o.append(e9b.tint(3, e9b.find("setTryCount"), 1, TRYC, 0.30))
o.append(tag(1260, e9b.top + e9b.h + 30, "누르면 숫자가 1 올라요", TRYC, 3, 26, lead=False))
o.append(why("버튼에서 loadMenus를 직접 부르려면 함수를 effect 밖으로 꺼내야 해서, 숫자를 바꿔 effect가 다시 돌게 해요.", 4))
W("rt1", o, "실패했을 때 손님이 직접 다시 시도할 수 있게 버튼을 달아요. 가장 간단한 방법은 숫자 state 하나예요. tryCount를 0에서 시작하고, useEffect의 의존성 배열에 넣어요. 9강에서 배운 대로 배열 안의 값이 바뀌면 effect가 다시 실행돼요. 버튼을 누르면 setTryCount로 숫자를 1 올려요. 그러면 effect가 다시 돌고 loadMenus가 같은 요청을 다시 보내요. 다시 시작할 때는 loading을 true로, error를 null로 되돌려요. 다시 시도 버튼은 error가 있을 때의 안내 상자 안에 넣었어요." + PRET + CLIP)

o = [sec("rt2")] + head(P6, "서버를 끄고 켜면서 세 화면을 확인해요")
BW2 = 560
b1 = Browser(96, 210, BW2, "retry_down", h_css=380, tid="rt2-b1")
b3 = Browser(1264, 210, BW2, "retry_ok", h_css=380)
o.append(b1.html())
o.append(b3.html())
o.append(p(f"position:absolute;left:96px;top:{210 + b1.h + 18}px;font-size:26px;font-weight:700;color:{BADC}", "1. 서버가 꺼진 채로 열었어요", fade(1)))
o.append(p(f"position:absolute;left:1264px;top:{210 + b3.h + 18}px;font-size:26px;font-weight:700;color:{OKC}", "3. 서버를 켜고 다시 시도를 눌렀어요", fade(3)))
TY = 330
o.append(f'<div{rise(2)} style="position:absolute;left:700px;top:{TY}px;width:500px;box-sizing:border-box;padding:22px 18px;border-radius:14px;background:#14181F;box-shadow:0 18px 40px rgba(29,35,48,0.18)">'
         + p(f"font-family:{MONO};font-size:22px;line-height:1.6;color:#8D97AA", "파이썬 서버 터미널")
         + p(f"font-family:{MONO};font-size:22px;line-height:1.6;color:#F6F5F1", "$ uv run python -m http.server 8000")
         + p(f"font-family:{MONO};font-size:22px;line-height:1.6;color:#8D97AA", "Serving HTTP on :: port 8000") + '</div>')
o.append(p(f"position:absolute;left:700px;top:{TY + 170}px;width:500px;text-align:center;font-size:26px;font-weight:700;color:{INK}", "2. 터미널에서 서버를 켜요", fade(2)))
bt = next(x["rect"] for x in dom("retry_down")["button"] if x["text"] == "다시 시도")
o.append(cursor(4, *b1.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)))
o.append(cursor_off(5))
o.append(arrow(1210, 410, 1250, 410, GRAY, 3, 5, 16))
o.append(arrow(660, 410, 696, 410, GRAY, 2, 5, 16))
o.append(tag(96, 210 + b1.h + 90, "서버를 안 켠 채 눌러도 오류 화면으로 돌아와요. 켠 뒤에 누르면 메뉴가 나와요", INK, 5, 28, lead=False))
W("rt2", o, "직접 확인하는 순서예요. 먼저 서버를 끈 채로 페이지를 열면 메뉴를 불러오지 못했어요와 다시 시도 버튼이 나와요. 메뉴 카드가 그대로 나오면 fetch에 no-cache가 빠진 거예요. 브라우저가 전에 받아 둔 메뉴를 다시 쓴 거라서 서버를 꺼도 달라지지 않아요. 이제 터미널에서 파이썬 서버를 다시 켜요. 그다음 다시 시도를 누르면 불러오는 중이에요가 잠깐 보이고 메뉴가 나와요. 서버를 켜지 않고 다시 시도를 눌러도 같은 오류 화면으로 돌아와요. 새로고침하지 않고 버튼만으로 세 화면을 오갈 수 있어요. 수업에서 직접 서버를 껐다 켜면서 해 봐요." + SHOT)

o = [sec("rt3")] + head(P6, "state 값에 따라 어느 화면이 나오는지 읽어요")
e10 = ed("retry", a=49, b=71, top=196, w=1050, fs=20)
o.append(e10.html())
for k, (nd, n, c) in enumerate([("{loading && (", 4, WAIT), ("{error && (", 11, BADC), ("{!loading && !error", 3, GRAY), ("{shown.map", 2, OKC)]):
    i = e10.find(nd)
    o.append(e10.tint(1 + k, i, n, c, 0.24))
TB = [("true", "—", "불러오는 중이에요…", WAIT, 1), ("false", "글이 있어요", "불러오지 못했어요 + 버튼", BADC, 2), ("false", "null", "'없어요' (거른 메뉴 0개)", GRAY, 3), ("false", "null", "메뉴 카드 (1개 이상)", OKC, 4)]
o.append(p(f"position:absolute;left:1190px;top:196px;width:100px;font-size:24px;font-weight:700;color:{GRAY}", "loading", fade(1)))
o.append(p(f"position:absolute;left:1290px;top:196px;width:150px;font-size:24px;font-weight:700;color:{GRAY}", "error", fade(1)))
o.append(p(f"position:absolute;left:1440px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "화면", fade(1)))
for k, (a_, b_, c_, c, od) in enumerate(TB):
    y = 250 + k * 150
    o.append(f'<div{rise(od)} style="position:absolute;left:1190px;top:{y}px;width:634px;height:130px;box-sizing:border-box;border-left:6px solid {c};padding-left:18px;display:flex;flex-direction:row;align-items:center">'
             + p(f"width:100px;flex:none;font-family:{MONO};font-size:24px;font-weight:700;color:{INK}", a_)
             + p(f"width:150px;flex:none;font-family:{MONO if b_ in ('null', '—') else SANS};font-size:24px;color:{INK}", e(b_))
             + p(f"flex:1;font-size:26px;line-height:1.35;font-weight:700;color:{c}", e(c_)) + '</div>')
o.append(tag(1190, 250 + 4 * 150 + 20, "한 번에 한 화면만 나와요", INK, 5, 28, lead=False))
W("rt3", o, "완성한 MenuList에서 화면을 그리는 JSX예요. 네 덩어리가 각자 자기 조건이 참일 때만 나와요. loading이 true면 불러오는 중이에요, error에 글이 있으면 안내와 다시 시도 버튼이 나와요. 둘 다 아니고 검색 결과가 0개면 찾는 메뉴가 없어요가 나오고, 아니면 메뉴 카드가 나와요. 오른쪽 표처럼 loading, error, 메뉴 값 조합이 화면을 정해요. finally가 loading을 반드시 끄고, catch가 error에 글을 담고, 성공하면 menus가 채워지기 때문에 세 값이 서로 어긋나지 않아요." + PRET + CLIP)

o = [sec("rt4")] + head(P6, "세 화면은 직접 만들어 봐야 믿을 수 있어요")
WAYS = [("서버를 꺼요", "파이썬 서버 터미널에서 Ctrl+C", "full_down", "502가 와요. 안내 글이 나와요", BADC, None),
        ("주소를 틀려요", 'fetch("/api/menu.json")', "e404", "404가 와요. res.ok가 막아 줘요", WAIT, None),
        ("서버가 늦게 답해요", "fetch 위에 3초 기다리는 줄을 넣어요", "full_slow", "불러오는 중이에요가 떠요", TRYC, None)]
CW_ = 548
for k, (t, how, shot, res_, c, _) in enumerate(WAYS):
    x = 96 + k * (CW_ + 42)
    od = k + 1
    o.append(p(f"position:absolute;left:{x}px;top:196px;width:{CW_}px;font-size:36px;font-weight:900;color:{c}", e(t), rise(od)))
    o.append(p(f"position:absolute;left:{x}px;top:250px;width:{CW_}px;font-family:{MONO if k == 1 else SANS};font-size:26px;color:{INK};white-space:nowrap", e(how), rise(od)))
    if shot == "e404":
        rr = con_rows("e404", "e_404")
        o.append(console(x, 310, CW_, [rr[0], rr[1]], 21, rise(od)))
    else:
        bb = Browser(x, 310, CW_, shot, h_css=168, y0=206)
        o.append(bb.html().replace(f"<div style=\"position:absolute;left:{x}px", "<div" + rise(od) + f" style=\"position:absolute;left:{x}px", 1))
    o.append(p(f"position:absolute;left:{x}px;top:580px;width:{CW_}px;font-size:28px;font-weight:700;line-height:1.4;color:{c}", e(res_), rise(od)))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:652px;width:1728px;box-sizing:border-box;padding:26px 36px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:36px">'
         + p(f"flex:none;font-size:30px;font-weight:900;color:{RC}", "확인 순서")
         + '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px 30px;flex:1">'
         + "".join(p(f"font-size:26px;line-height:1.4;color:{INK}", f'<b style="color:{RC}">{i}</b>&nbsp; ' + e(t)) for i, t in enumerate(["3초 기다리는 줄을 넣고 새로고침해요", "불러오는 중을 보고 그 줄을 지워요", "서버를 끄고 새로고침해요", "안내 글과 다시 시도를 봐요", "서버를 켜고 다시 시도해요", "메뉴가 나오는지 봐요", "주소를 틀려 404를 봐요", "주소를 원래대로 고쳐요"], 1))
         + '</div></div>')
o.append(p("position:absolute;left:96px;top:880px;width:1728px;font-size:28px;line-height:1.45;font-weight:700;color:" + INK + ";word-break:keep-all", '서버를 껐는데도 메뉴 카드가 그대로면 fetch에 { cache: "no-cache" }를 붙였는지 봐요. 브라우저가 받아 둔 메뉴를 다시 쓴 거예요', rise(4)))
W("rt4", o, "직접 만든 로딩과 오류 화면은 한 번씩 눈으로 봐야 해요. 서버를 끄는 건 파이썬 서버를 켠 터미널에서 Ctrl+C만 치면 돼요. 그러면 502가 오고 안내 글이 나와요. 주소를 한 글자 틀리면 404가 와요. res.ok 확인 덕분에 Console에 서버 응답 오류 404가 그대로 찍혀요. 서버가 늦게 답하면 그동안 불러오는 중이에요가 떠요. 내 컴퓨터의 서버는 금방 답해서 그냥 열면 이 글이 눈에 안 보여요. fetch 바로 위에 await new Promise((resolve) => setTimeout(resolve, 3000)); 한 줄을 잠깐 넣고 새로고침해요. 자바스크립트 12강에서 쓴 모양이에요. 다 봤으면 이 줄을 지워요. 아래 순서대로 한 번씩 해 보고, 마지막에는 주소를 원래대로 고쳐 둬요. 느린 서버 화면은 이 덱을 만들 때 요청을 3초 늦게 답하게 해서 찍었어요." + SHOT + CONS)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("서버를 기다리는 동안 안내하고 싶어요", "loading state", "const [loading, setLoading] = useState(true);", WAIT),
       ("실패했을 때 안내하고 싶어요", "error state", "const [error, setError] = useState<string | null>(null);", BADC),
       ("실패할 수 있는 await를 감싸요", "함수 안에서 try", "try { await fetch(…) } catch (err) { … }", TRYC),
       ("404나 500도 실패로 다루고 싶어요", "res.ok 확인 뒤 throw", "if (!res.ok) { throw new Error(…); }", BADC),
       ("성공해도 실패해도 loading을 꺼요", "finally에 한 번", "} finally { setLoading(false); }", FINC),
       ("다시 시도 버튼이 필요해요", "숫자를 의존성 배열에", "useEffect(…, [tryCount]) · setTryCount(tryCount + 1)", TRYC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:120px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:560px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:340px;font-size:30px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 서버를 기다리는 동안 안내하려면 loading state를 만들어요. 실패했을 때 안내하려면 error state를 만들어요. 실패할 수 있는 await는 async 함수 안에서 try로 감싸요. 404나 500도 실패로 다루려면 res.ok를 확인하고 throw해요. 성공해도 실패해도 loading은 finally에서 한 번에 꺼요. 다시 시도 버튼은 숫자 state를 의존성 배열에 넣어서 만들어요. 9강의 useState와 useEffect, 13강의 fetch와 async await에 이어서 붙이는 내용이에요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "서버 데이터 loading과 error를 다룰 때 쓰는 줄")
CA = [("state 셋", 'const [menus, setMenus] = useState<Menu[]>([]);\nconst [loading, setLoading] = useState(true);\nconst [error, setError] = useState<string | null>(null);'),
      ("effect 안", "useEffect(() => {\n  async function loadMenus() { … }\n  loadMenus();\n}, []);"),
      ("하지 않기", "try { loadMenus(); } catch …\nuseEffect(async () => { … })")]
CB = [("함수 안", "try {\n  const res = await fetch(url);\n  if (!res.ok) {\n    throw new Error(`서버 응답 오류: ${res.status}`);\n  }\n  setMenus(await res.json());\n} catch (err) {\n  console.error(err);\n  setError(\"…를 불러오지 못했어요\");\n} finally {\n  setLoading(false);\n}"),
      ("안내 글 셋", "{loading && <p>불러오는 중…</p>}\n{error && <p>{error}</p>}\n{!loading && !error && shown.length === 0 &&\n  <p>찾는 메뉴가 없어요</p>}")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 76 + 31 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", light(b_) if a_ != "하지 않기" else e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "state와 effect", APPC if False else BL, CA)
o += sheet(984, "함수 안과 화면", OKC, CB)
W("cheatsheet", o, "서버 데이터의 loading과 error를 다룰 때 쓰는 줄을 한 장에 모았어요. 왼쪽 위는 state 셋이고, 그 아래는 effect 안에서 async 함수를 만들어 부르는 모양이에요. 맨 아래는 하지 말아야 할 두 모양이에요. 오른쪽 위는 함수 안의 try, catch, finally와 res.ok 확인이에요. 오른쪽 아래는 불러오는 중, 오류, 결과 없음 안내 글 세 갈래예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", WAIT, "왜 필요한가", "why", "big"), ("Clock", OKC, "loading state", "lo1", "lo3"), ("Lock", TRYC, "try / catch / finally", "tc1", "tc6"),
         ("Warning", BADC, "수업에서 막혔던 곳", "ob1", "ob6"), ("Search", FINC, "오류와 함정", "er1", "er2"), ("Star", TEAL, "실제 상황", "rt1", "rt4")]
SECTIONS["p2"] = {"description": "loading state", "start": "lo1"}
SECTIONS["p3"] = {"description": "try / catch / finally", "start": "tc1"}
SECTIONS["p4"] = {"description": "수업에서 막혔던 곳", "start": "ob1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "lo1", "lo2", "lo3", "tc1", "tc2", "tc3", "tc4", "tc5", "tc6", "ob1", "ob2", "ob3", "ob3b", "ob4", "ob5", "ob6",
        "er1", "er2", "rt1", "rt2", "rt3", "rt4", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 서버가 느리거나 꺼졌을 때 화면이 어떻게 보이는지, 그리고 요청의 세 상태를 봐요. 2파트는 loading state를 만들고 실패하면 계속 로딩인 것을 확인해요. 3파트는 try, catch, finally와 res.ok, error 화면을 붙여요. 4파트는 수업에서 try와 catch를 async 함수 밖에 두었을 때 오류가 잡히지 않은 일을 시간 순서로 풀어요. 5파트는 자주 나는 실수 둘이고, 6파트는 다시 시도 버튼과 직접 확인하는 방법이에요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T05:00:00Z"}, "lists": "js", "title": "로딩과 오류 상태 처리", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
