# Slides of deck 109, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8 = "5. Next.js에서 store 만들기", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"


def overlay(x, y, w, shot, crop, attrs=""):
    return shot_img(x, y, w, shot, crop, attrs)


# =====================================================================================================================
# Part 5: a store per request
# =====================================================================================================================
o = [sec("server")] + head(P5, "브라우저는 손님 한 명의 탭이지만, 서버는 모두의 요청을 받아요")
for k, (who, y) in enumerate([("하늘의 브라우저", 230), ("바다의 브라우저", 600)]):
    o.append(nbox(96, y, 480, 250, "", BRW, None, k + 1 if k else None, fs=10))
    o.append(p(f"position:absolute;left:126px;top:{y + 24}px;font-size:30px;font-weight:900;color:{BRW}", who, fade(k + 1) if k else ""))
    o.append(chip(126, y + 90, "store 하나", STO, fade(k + 1) if k else "", 24))
    o.append(chip(126, y + 160, 'localStorage "cart"', LSC, fade(k + 1) if k else "", 24))
o.append(nbox(1100, 300, 724, 480, "", SRV, None, 2, fs=10, fill="#F1F3F6"))
o.append(p(f"position:absolute;left:1140px;top:330px;font-size:32px;font-weight:900;color:{SRV}", "next-cafe 서버", fade(2)))
o.append(p(f"position:absolute;left:1140px;top:384px;font-family:{MONO};font-size:24px;color:{SUB}", "npm start · 프로세스 하나", fade(2)))
o.append(outline(3, 1180, 470, 560, 200, STO, 4, 14, dash=True))
o.append(p(f"position:absolute;left:1210px;top:500px;width:500px;font-size:28px;font-weight:900;color:{STO}", "create로 만든 모듈 store", fade(3)))
o.append(p(f"position:absolute;left:1210px;top:556px;width:500px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "파일이 처음 불릴 때 한 번 만들어져서 모든 요청이 같이 봐요", fade(3)))
o.append(arrow(590, 355, 1090, 470, SRV, 2, 5, 18))
o.append(label(840, 390, "GET /menu", SRV, 2, 22))
o.append(arrow(590, 725, 1090, 640, SRV, 2, 5, 18))
o.append(label(840, 720, "GET /menu", SRV, 2, 22))
o.append(note(1100, 810, 724, "서버에는 localStorage도 없어요", SRV, 27, fade(4)))
o.append(caption(900, "서버에서 store를 읽거나 쓰면, 한 사람의 장바구니가 다른 사람에게 섞일 수 있어요", 4, INK, 30))
W("server", o, "지금까지의 store는 create로 파일 맨 위에서 만들었어요. 브라우저에서는 문제가 없어요. 브라우저 탭은 손님 한 명 것이고, 탭마다 store도 하나, localStorage도 그 브라우저 것이에요. 그런데 Next.js는 'use client' 컴포넌트도 서버에서 먼저 그려 HTML을 보내요. 서버는 npm start로 띄운 프로세스 하나가 하늘의 요청도, 바다의 요청도 받아요. 파일 맨 위에서 만든 store는 그 파일이 처음 불릴 때 한 번만 만들어지니, 서버에서는 모든 요청이 같은 store 하나를 보게 돼요. 정말 그런지 다음 쪽에서 실험해요.")

o = [sec("leak")] + head(P5, "실험: 하늘이 서버 store에 담은 모카가 바다의 요청에 남아요")
FL = CAP["F-start.log"].rstrip("\n").split("\n")
f0 = next(i for i, l in enumerate(FL) if l.startswith("menus.json"))
LR = [("cmd", "npm run build && npm start"), ("dim", "…"), ("out", FL[f0])] + [("warn" if l.startswith("[zustand") else ("ok" if l.startswith("cart store") else "out"), l) for l in FL[f0 + 1:]]
tl, tlh, tll = term(96, 196, 1240, trunc(LR, 1240, 25), 25, "next-cafe · ServerPeek 실험")
o.append(tl)
idx = [i for i, (k, l) in enumerate(LR) if l.startswith("서버 store")]
for k, (i, who, c_) in enumerate(zip(idx, ["바다 /menu", "하늘 /menu?add=1", "바다 /menu"], [SRV, BRW, ERRC])):
    o.append(tag(1370, tll(i), who, c_, k + 1, 25))
iw = next(i for i, (k, l) in enumerate(LR) if l.startswith("[zustand"))
o.append(tag(1370, tll(iw), "서버엔 localStorage가 없어요", GRAY, 2, 23))
o.append(box(3, 96 + 18, tll(idx[2]) - 18, 1210, 36, ERRC, 4, 8))
o.append(tag(1370, tll(next(i for i, (k, l) in enumerate(LR) if l.startswith("cart store"))), "store는 한 번만 만들어졌어요", STO, 4, 24))
PEEK = """if (typeof window === "undefined") {
  if (add) useCartStore.getState().add(모카);
  console.log(`서버 store에 든 잔: ${count}`);
}"""
pk, pkh, _ = tsx_card(96, 196 + tlh + 30, 1240, PEEK, 21, rise(5), title="ServerPeek.tsx (실험용)", path="메뉴 page에 잠깐 둬요")
o.append(pk)
o.append(note(1370, 196 + tlh + 40, 454, "세 HTML의 메뉴 줄은 모두 0잔이었어요. 실험이 끝나면 ServerPeek는 지워요", SUB, 24, fade(5)))
W("leak", o, "store 파일 맨 위에 console.log로 cart store를 만들어요를 찍게 하고, 서버에서 store를 읽고 쓰는 실험용 ServerPeek 컴포넌트를 메뉴 page에 잠깐 뒀어요. 주소에 ?add=1이 있으면 서버 store에 모카 한 잔을 담아요. npm run build와 npm start로 띄운 뒤 바다, 하늘(?add=1), 바다 순서로 /menu를 열었어요. store는 한 번만 만들어졌고, 하늘이 담은 모카 한 잔이 다음 손님 바다의 요청에도 남아 있어요. 가운데 경고는 서버에 localStorage가 없어서 저장을 못 했다는 뜻이에요. 다행히 Zustand 5.1.0의 hook은 서버에서 처음 값으로 그려서 세 HTML 모두 0잔이었어요. 그래도 서버에서 store를 읽거나 쓰는 코드가 하나라도 생기면 이렇게 섞여요. 그래서 요청마다 store를 따로 만들어요." + TERM + " 실험 코드는 핵심 줄만 보여 줘요(모카는 { id: 3, name: \"모카\", price: 5500 }, count는 items의 잔 합계예요). 개발 서버는 store 모듈을 두 벌 만들어 숫자가 어지러워서 build와 start로 찍었어요.")

CA = [tok("i1", S("ctl", "import") + " { " + S("fn", "create") + " } " + S("ctl", "from") + " " + S("str", '"zustand"') + ";"),
      tok("i2", S("ctl", "import") + " { " + S("fn", "persist") + " } " + S("ctl", "from") + " " + S("str", '"zustand/middleware"') + ";"), "",
      tok("h1", S("ctl", "export") + " " + S("kw", "const") + " " + S("fn", "useCartStore") + " = " + S("fn", "create") + "&lt;" + S("cls", "CartStore") + "&gt;()("),
      tok("p1", "  " + S("fn", "persist") + "("), tok("p2", "    (" + S("var", "set") + ") => ({ " + S("var", "items") + ": [], " + S("com", "/* add, remove, clear */") + " }),"),
      tok("p3", "    { " + S("var", "name") + ": " + S("str", '"cart"') + " },"), tok("p4", "  ),"), tok("e1", ");")]
CB = [tok("i1", S("ctl", "import") + " { " + f'<span{MARK(2)} style="background:rgba(15,124,134,.45);border-radius:6px">' + S("fn", "createStore") + "</span> } " + S("ctl", "from") + " " + S("str", '"zustand/vanilla"') + ";"),
      tok("i2", S("ctl", "import") + " { " + S("fn", "persist") + " } " + S("ctl", "from") + " " + S("str", '"zustand/middleware"') + ";"), "",
      tok("h1", S("ctl", "export") + " " + S("kw", "const") + " " + f'<span{MARK(2)} style="background:rgba(15,124,134,.45);border-radius:6px">' + S("fn", "createCartStore") + " = () =&gt; {</span>"),
      tok("h2", "  " + S("ctl", "return") + " " + S("fn", "createStore") + "&lt;" + S("cls", "CartStore") + "&gt;()("),
      tok("p1", "    " + S("fn", "persist") + "("), tok("p2", "      (" + S("var", "set") + ") => ({ " + S("var", "items") + ": [], " + S("com", "/* add, remove, clear */") + " }),"),
      tok("p3", "      { " + S("var", "name") + ": " + S("str", '"cart"') + ", " + f'<span{MARK(3)} style="background:rgba(36,89,201,.45);border-radius:6px">' + S("var", "skipHydration") + ": " + S("kw", "true") + "</span> },"),
      tok("p4", "    ),"), tok("e1", "  );"), "};"]
o = [sec("createstore")] + head(P5, "store를 바로 만들지 않고, 만드는 함수를 둬요")
m1, m1h, m1l = code_card(96, 196, 1240, CA, 26, ' id="cs1"' + MORPH_FROM(), title="cart-store.ts", lang="TS", path="next-cafe › stores › cart-store.ts")
m2, m2h, m2l = code_card(96, 196, 1240, CB, 26, MORPH(1, "cs1"), title="cart-store.ts", lang="TS", path="next-cafe › stores › cart-store.ts")
o.append(m1)
o.append(m2)
o.append(tag(1370, m2l(0), "hook 없이 store만 만들어요", STO, 2, 26))
o.append(tag(1370, m2l(3), "부를 때마다 새 store", STO, 2, 26))
o.append(tag(1370, m2l(7), "26쪽에서 봐요", LSC, 3, 26))
o.append(why("함수 안에서 만들면, 이 함수를 부른 곳마다 store가 따로 생겨요", 4))
W("createstore", o, "stores/cart-store.ts를 store를 만드는 함수로 바꿔요. create 대신 zustand/vanilla의 createStore를 써요. createStore는 hook 없이 store만 만들어요. 그리고 바로 만들지 않고 createCartStore라는 함수 안에서 만들어 돌려줘요. 이제 createCartStore()를 부를 때마다 새 store가 하나씩 생겨요. persist와 name은 그대로이고, 옵션에 skipHydration: true를 더해요. 이건 26쪽에서 설명해요. add, remove, clear의 몸통도 그대로예요." + " 코드는 add, remove, clear를 주석으로 줄였어요." + PRET)

o = [sec("provider")] + head(P5, "CartStoreProvider가 그릴 때 store를 하나 만들어 내려 줘요")
ep = ed("final", "components/CartStoreProvider.tsx", left=96, top=196, w=1240, fs=21, a=10, b=31)
o.append(ep.html())
o.append(ep.lsp(1, 1))
o.append(tag(1370, ep.cy(1), "처음 그릴 때 한 번만 만들어요", STO, 1, 25))
o.append(ep.lsp(2, 3, 3))
o.append(tag(1370, ep.cy(4), "그린 뒤 저장한 값을 불러와요", LSC, 2, 25))
o.append(ep.lsp(3, 8, 1))
o.append(tag(1370, ep.cy(8), "Context에는 store 자체를 넣어요", CTX, 3, 25))
o.append(ep.lsp(4, 14, 7))
o.append(tag(1370, ep.cy(19), "useStore(store, selector)로 골라요", STO, 4, 25))
o.append(lspot_off(5))
o.append(card(1370, 600, 454, 240, p(f"font-size:24px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "store는 바뀌지 않으니 Context 때문에 다시 그리지 않아요") + p(f"margin-top:10px;font-size:22px;line-height:1.5;color:{SUB};word-break:keep-all", "CartCount와 QtyButton은 import 줄만 ./CartStoreProvider로 바꿔요"), 5, CTX))
W("provider", o, "components/CartStoreProvider.tsx를 만들어요. 'use client' 파일이고, 맨 위에서 createContext로 store를 담을 Context를 만들어 둬요. Provider는 useState(() => createCartStore())로 처음 그릴 때 한 번만 store를 만들어요. React 12강에서 본 처음 값 함수라서 다시 그려도 새로 만들지 않아요. 서버에서는 요청마다, 브라우저에서는 탭마다 하나씩 생겨요. useEffect의 rehydrate는 26쪽에서 봐요. Context에는 items가 아니라 store 자체를 넣어요. store는 바뀌지 않으니 Context 때문에 다시 그리는 일은 없고, 다시 그리기는 useStore(store, selector)가 고른 값으로 정해요. 그래서 3파트의 selector 효과가 그대로예요. 컴포넌트는 import 줄만 바꾸면 되고, layout은 메뉴 줄과 children을 CartStoreProvider로 감싸요." + " 맨 위 import 줄과 Context를 만드는 줄은 빼고 보여 줘요." + PRET)

o = [sec("perreq")] + head(P5, "이제 요청마다 store를 새로 만들어요")
GL_ = CAP["G-start.log"].rstrip("\n").split("\n")
g0 = next(i for i, l in enumerate(GL_) if l.startswith("menus.json"))
GR_ = [("cmd", "npm run build && npm start"), ("dim", "…")] + [("ok" if l.startswith("cart store") else "out", l) for l in GL_[g0:]]
tg, tgh, tgl = term(96, 196, 1000, GR_, 26, "next-cafe · createCartStore 안에 console.log")
o.append(tg)
gi = [i for i, (k, l) in enumerate(GR_) if l.startswith("cart store")]
for k, (i, who) in enumerate(zip(gi, ["바다", "하늘", "바다"])):
    o.append(tag(1130, tgl(i), who + "의 요청", [SRV, BRW, SRV][k], 1 + k, 28))
for k, who in enumerate(["바다", "하늘", "바다"]):
    y = 196 + k * 190
    o.append(nbox(1460, y, 364, 150, "store " + str(k + 1), STO, who + " · 0잔", 1 + k, fs=32))
o.append(tag(96, 196 + tgh + 46, "서버 store는 그 요청을 그리고 나면 버려져요. 손님끼리 섞이지 않아요", STO, 4, 28, lead=False))
o.append(note(96, 196 + tgh + 100, 1728, "build 때도 미리 만드는 페이지마다 store를 하나씩 만들어요", SUB, 26, fade(5)))
W("perreq", o, "실험용 console.log를 createCartStore 함수 안으로 옮기고, 같은 순서로 바다, 하늘, 바다가 /menu를 열었어요. 이번에는 요청마다 cart store를 만들어요가 한 줄씩 찍혀요. Provider가 그려질 때마다 useState의 처음 값 함수가 새 store를 만들기 때문이에요. 서버의 store는 그 요청의 HTML을 그리는 동안만 쓰이고 버려져요. 그래서 한 손님의 장바구니가 다른 손님에게 섞일 일이 없어요. npm run build 때도 미리 만드는 페이지마다 store를 하나씩 만들어요." + TERM + " build 출력과 ▲ 줄은 …로 줄였어요.")

o = [sec("serverhtml")] + head(P5, "서버에는 localStorage가 없어서, HTML은 늘 0잔으로 와요")
SH = [("cmd", "curl -s http://localhost:3000/menu | grep -o '장바구니 <!-- -->[0-9]*<!-- -->잔'")] + [("ok", l) for l in RES["serverHtml"]]
ts_, tsh_, tsl_ = term(96, 196, 1240, trunc(SH, 1240, 22), 22, "브라우저에는 3잔을 저장해 둔 채로")
o.append(ts_)
o.append(box(1, 96 + 24 + 4 * 20.5 + tw(" <!-- -->", 22) - 5, tsl_(1) - 17, tw("0", 22) + 10, 34, ERRC, 4, 6))
o.append(tag(1370, tsl_(1), "서버가 보낸 HTML은 0잔", SRV, 1, 28))
Y2 = 196 + tsh_ + 50
o.append(p(f"position:absolute;left:96px;top:{Y2}px;font-size:28px;font-weight:900;color:{CTX}", "React 12강처럼 그리는 중에 localStorage를 읽으면? (Context 버전)", fade(2)))
L91 = """const [items, setItems] = useState<CartItem[]>(() => {
  const saved = localStorage.getItem("cart");
  return saved ? JSON.parse(saved) : [];
});"""
lc_, lch_, _ = tsx_card(96, Y2 + 56, 860, L91, 22, rise(2), title="CartContext.tsx", path="")
o.append(lc_)
KN = CAP["K-ctx-ls-noguard-dev.txt"].split("\n")
kt = next(l for l in KN if l.startswith("⨯ TypeError"))
kat = next(l for l in KN if "at CartProvider" in l)
kw_ = next(l for l in KN if "ExperimentalWarning" in l)
KR = [("err", kt), ("dim", kat), ("dim", kw_)]
tk, tkh, tkl = term(1000, Y2 + 56, 824, trunc(KR, 824, 18), 18, "npm run dev", rise(3))
o.append(tk)
o.append(tag(1000, Y2 + 56 + tkh + 34, "서버에서 그릴 때 먼저 멈춰요", ERRC, 3, 26, lead=False))
W("serverhtml", o, "이제 저장한 장바구니를 어떻게 불러오는지 봐요. 브라우저의 localStorage에 3잔이 있어도, curl로 받은 서버 HTML의 메뉴 줄은 0잔이에요. 서버에는 손님의 localStorage가 없으니 늘 처음 값으로 그려요. <!-- --> 표시는 React가 글자 조각 사이에 넣는 표시예요. 그럼 React 12강처럼 그리는 중에 localStorage를 읽으면 어떨까요? Context 버전의 useState 처음 값에서 localStorage.getItem을 부르면 서버에서 먼저 멈춰요. 서버에서는 localStorage가 undefined라서 getItem을 읽을 수 없다는 TypeError예요. 아래 줄은 Node.js가 서버에는 localStorage가 없다고 알려 주는 경고예요." + " 위 출력은 이 덱을 만들며 개발 서버에 실제로 curl을 보내 받은 줄이에요(3109번 포트로 띄워 3000으로 적었어요)." + TERM + " TypeError 출력은 첫 줄, CartProvider 줄, 경고 줄만 옮겼어요.")

o = [sec("hydration")] + head(P5, "서버 HTML은 0, 브라우저는 3이라 hydration 오류가 나요")
G91 = """const [items, setItems] = useState<CartItem[]>(() => {
  if (typeof window === "undefined") {
    return [];
  }
  const saved = localStorage.getItem("cart");
  return saved ? JSON.parse(saved) : [];
});"""
gc_, gch_, gcl_ = tsx_card(96, 196, 960, G91, 22, title="CartContext.tsx", path="서버에서는 빈 장바구니")
o.append(gc_)
o.append(tint(1, 112, gcl_(1) - 17, 928, 3 * 34.1, CTX, 0.30))
oh, ohh = overlay(1110, 196, 714, "ctxls_f5-overlay", (130, 320, 1150, 540), rise(2))
o.append(oh)
od, odh = overlay(1110, 196 + ohh + 24, 714, "ctxls_f5-overlay", (148, 1160, 1120, 1472), rise(3))
o.append(od)
sc = 714 / (1120 - 148)
o.append(box(3, 1110 + 4, 196 + ohh + 24 + (1370 - 1160) * sc - 6, 706, (1450 - 1370) * sc + 12, ERRC, 4, 8))
o.append(tag(96, 196 + gch_ + 50, "서버 HTML은 0잔, 브라우저가 처음 그린 건 3잔", ERRC, 3, 28, lead=False))
o.append(tag(96, 196 + gch_ + 104, "React가 둘을 맞춰 보다 다르다고 알려요", SUB, 3, 26, lead=False))
o.append(note(96, 196 + gch_ + 170, 960, "그리는 중에는 localStorage를 읽지 않는 게 답이에요. 다음 쪽의 Zustand 방법이에요", INK, 28, fade(4)))
W("hydration", o, "typeof window로 서버를 건너뛰면 서버 오류는 사라져요. 서버는 빈 장바구니로 0잔을 그리고, 브라우저는 처음 그릴 때 localStorage에서 3잔을 읽어 3잔을 그려요. 그런데 브라우저는 처음 그릴 때 서버가 보낸 HTML과 자기가 그린 결과를 맞춰 보는데(hydration), 메뉴 줄의 글자가 0과 3으로 달라요. 그래서 Next.js 개발 서버가 Hydration failed 오류 창을 띄워요. 아래 diff에서 + 3이 브라우저, - 0이 서버예요. 오류 창의 첫 항목에도 typeof window 분기가 원인으로 적혀 있어요. 답은 그리는 중에는 localStorage를 읽지 않는 거예요." + OVL)

o = [sec("skiphyd")] + head(P5, "skipHydration으로 처음엔 0잔을 그리고, 그린 뒤에 불러와요")
ST = [("서버 HTML", "0잔", SRV), ("브라우저 첫 그림", "0잔", BRW), ("useEffect", "rehydrate()", LSC), ("다시 그림", "3잔", BRW)]
for k, (t, v, c_) in enumerate(ST):
    x = 96 + k * 440
    o.append(nbox(x, 210, 380, 150, t, c_, v, k + 1, fs=30))
    if k < 3:
        o.append(arrow(x + 386, 285, x + 432, 285, GRAY, k + 2, 4, 14))
o.append(tag(96 + 440, 395, "서버와 같아서 오류 없음", BRW, 2, 24, lead=False))
SK = """// cart-store.ts
{ name: "cart", skipHydration: true }

// CartStoreProvider.tsx
useEffect(() => {
  store.persist.rehydrate();
}, [store]);"""
sk, skh, skl = tsx_card(96, 450, 1040, SK, 22, rise(3), title="두 파일", path="")
o.append(sk)
FF = [t for t in clog("final_f5") if t.startswith("CartCount")]
cf, cfh, cfl = cons(1200, 470, 624, [("info", t) for t in FF], 26, rise(4))
o.append(cf)
o.append(tint(5, 1200, cfl(2) - 27, 624, 108, LSC, 0.18, 0))
o.append(tag(1200, 470 + cfh + 40, "F5, localStorage에 3잔", SUB, 4, 24, lead=False))
o.append(why("store를 만들 때 저장소를 읽지 않고, 그린 뒤 useEffect에서 불러와요", 6))
W("skiphyd", o, "Zustand 버전은 persist 옵션에 skipHydration: true를 넣었어요. 이러면 store를 만들 때 localStorage를 읽지 않아요. 그래서 브라우저도 처음에는 서버처럼 0잔으로 그리고, HTML과 같으니 오류가 없어요. 그린 뒤 Provider의 useEffect에서 store.persist.rehydrate()를 불러 저장한 3잔을 불러와요. React 9강에서 배운 대로 useEffect는 그린 뒤에 실행되고 서버에서는 실행되지 않아요. CartCount에 잔 수를 찍는 console.log를 넣고 3잔을 저장한 채 F5를 누르면 0잔, 0잔, 3잔, 3잔이 찍혀요. 이 Zustand 5.1.0에서는 skipHydration을 빼도 오류가 나지 않았어요. useStore가 hydration 때 처음 값을 읽기 때문이에요. 그래도 그리는 중에 만드는 store가 저장소를 읽지 않도록 켜 둬요." + CONS)

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "props, Context, Zustand를 같은 장바구니로 비교해요")
CM = [("", "props (React 10강)", "Context", "Zustand + Provider"),
      ("값이 사는 곳", "가장 가까운 부모 state", "Provider의 state", "store (요청마다 하나)"),
      ("layout과 page 사이", "못 넘겨요", "돼요", "돼요"),
      ("바꾸는 함수", "props로 넘겨요", "Provider 값에 넣어요", "store 안에 있어요"),
      ("한 잔 담으면 다시 그리기", "부모 아래 모두", "useCart()를 부른 곳 모두", "고른 값이 바뀐 곳만"),
      ("새로고침 뒤", "직접 저장 (React 12강)", "직접 저장 (React 12강)", "persist")]
rows_ = []
for k, r_ in enumerate(CM):
    hd = k == 0
    cells = p(f"width:420px;padding-left:24px;font-size:27px;color:{SUB}", e(r_[0]))
    for j, (v, c_) in enumerate(zip(r_[1:], (PROPS, CTX, STO))):
        cells += p(f"width:{430 if j < 2 else 440}px;font-size:{28 if not hd else 30}px;font-weight:{900 if hd else 700};color:{c_};word-break:keep-all", e(v))
    rows_.append(f'<div style="height:{110 if not hd else 84}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFECE4;" if hd else ""}">' + cells + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(outline(2, 96 + 420 + 860 - 14, 196, 462, 84 + 5 * 110 + 8, STO, 4, 12))
o.append(caption(880, "작은 화면 하나면 props, 여러 곳이 같이 보는 값이면 store예요", 3, INK, 30))
W("cmp1", o, "같은 장바구니를 세 가지로 만들어 봤어요. React 10강의 props는 가장 가까운 부모의 state를 아래로 넘겨요. 부모 하나 안에서 끝나는 작은 화면에는 이게 가장 간단해요. 다만 layout과 page 사이에서는 못 써요. Context는 Provider로 감싸 어디서든 꺼내지만, 값이 바뀌면 꺼낸 곳이 모두 다시 그려요. 테마나 로그인한 사람처럼 자주 안 바뀌는 값에 잘 맞아요. Zustand는 store를 밖에 두고 필요한 값만 골라 읽어서 고른 값이 바뀐 곳만 다시 그리고, 저장도 persist로 해요. Next.js에서는 Provider로 요청마다 하나씩 만들어요.")

o = [sec("cmp2")] + head(P6, "React 12강의 localStorage 코드와 persist를 나란히 봐요")
C91 = """// 저장: 바뀔 때마다
useEffect(() => {
  localStorage.setItem("cart", JSON.stringify(cart));
}, [cart]);

// 불러오기: 처음 값 함수로
const [cart, setCart] = useState<CartItem[]>(() => {
  try {
    const saved = localStorage.getItem("cart");
    return saved ? JSON.parse(saved) : [];
  } catch (error) {
    return [];
  }
});"""
a91, a91h, _ = tsx_card(96, 236, 900, C91, 20, title="App.tsx (React 12강)", path="")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{PROPS}", "React 12강 · 직접 썼어요"))
o.append(a91)
CPZ = """persist(
  (set) => ({ … }),
  { name: "cart", skipHydration: true },
)
// + Provider의 useEffect에서
store.persist.rehydrate();"""
o.append(p(f"position:absolute;left:1060px;top:190px;font-size:26px;font-weight:900;color:{STO}", "16강 · persist", fade(1)))
bz, bzh, _ = tsx_card(1060, 236, 764, CPZ, 22, rise(1), title="cart-store.ts", lang="TS", path="")
o.append(bz)
CT = [("JSON 글자로 바꾸기", "직접", "persist가"), ("깨진 값 막기", "try catch", "persist가"), ("서버에서 그릴 때", "생각해야 해요", "skipHydration")]
for k, (a_, b_, c_) in enumerate(CT):
    y = 236 + bzh + 40 + k * 76
    o.append(f'<div{rise(2)} style="position:absolute;left:1060px;top:{y}px;width:764px;height:64px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:300px;font-size:24px;color:{SUB}", e(a_)) + p(f"width:230px;font-size:24px;font-weight:700;color:{PROPS}", e(b_)) + p(f"flex:1;font-size:24px;font-weight:700;color:{STO}", e(c_)) + '</div>')
o.append(caption(236 + a91h + 40, "하는 일은 같아요. 저장하는 이름 cart도 같아요", 3, INK, 28, w=900))
W("cmp2", o, "React 12강에서 직접 쓴 코드와 비교해요. React 12강은 cart가 바뀔 때마다 JSON.stringify로 저장하는 effect와, 처음 값 함수에서 꺼내 JSON.parse하는 코드를 직접 썼고, 깨진 값은 try catch로 막았어요. persist는 이 일을 대신해요. 글자로 바꾸고 되돌리는 일, 읽다 실패하면 처음 값으로 두는 일까지 해요. 저장하는 이름 cart도 같아요. Next.js에서는 서버에서도 그린다는 점만 더 생각해서 skipHydration과 rehydrate()를 짝으로 써요." + " React 12강 코드는 그 강의 README의 실습 2와 4를 한 칸에 모았어요.")

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
o = [sec("er1")] + head(P7, "메뉴 줄을 Provider 밖에 두면 useCartStore가 store를 못 찾아요")
LO = """<nav className="…">
  …
  <CartCount />
</nav>
<CartStoreProvider>{children}</CartStoreProvider>"""
lo, loh, lol = tsx_card(96, 196, 900, LO, 24, title="layout.tsx", path="next-cafe › app › layout.tsx")
o.append(lo)
o.append(tint(1, 112, lol(2) - 19, 868, 38, ERRC, 0.30))
o.append(tag(96, 196 + loh + 44, "CartCount가 Provider 밖이에요", ERRC, 1, 28, lead=False))
oo, ooh = overlay(1040, 196, 784, "outside", (100, 196, 1180, 910), rise(2))
o.append(oo)
so = 784 / 1080
o.append(box(3, 1040 + (136 - 100) * so, 196 + (384 - 196) * so, (960 - 136) * so, 64 * so, ERRC, 4, 8))
o.append(note(96, 196 + loh + 110, 900, "우리가 넣어 둔 throw 문장이 그대로 떠요. 고치기: 메뉴 줄까지 &lt;CartStoreProvider&gt;로 감싸요", INK, 28, fade(4)))
W("er1", o, "layout에서 {children}만 CartStoreProvider로 감싸고 메뉴 줄은 밖에 두면, CartCount가 useCartStore를 부를 때 Context에 store가 없어요. 22쪽의 useCartStore가 그때 던지도록 적어 둔 문장, useCartStore는 CartStoreProvider 안에서만 쓸 수 있어요가 개발 서버 오류 창에 그대로 떠요. 이 문장을 직접 적어 둔 덕분에 원인을 바로 알 수 있어요. 메뉴 줄까지 CartStoreProvider로 감싸면 돼요. 비슷하게, 서버 컴포넌트인 page에서 useCartStore를 직접 부르면 Attempted to call useCartStore() from the server 오류가 나요. hook은 'use client' 컴포넌트에서 불러요." + OVL)

OBS = """const { qty, add, remove } = useCartStore((s) => ({
  qty: s.items.find((i) => i.menuId === id)?.qty ?? 0,
  add: s.add,
  remove: s.remove,
}));"""
o = [sec("er2")] + head(P7, "selector가 부를 때마다 새 객체를 돌려주면 끝없이 다시 그려요")
ob, obh, obl = tsx_card(96, 196, 1040, OBS, 23, title="QtyButton.tsx", path="세 값을 객체 하나로 고르면")
o.append(ob)
o.append(box(1, 96 + 36 + tw("const { qty, add, remove } = useCartStore((s) => ", 23) - 7, obl(0) - 19, tw("({", 23) + 14, 38, ERRC, 4, 6))
OE = [t for t in clog("objsel") if t.startswith(("The result", "Maximum"))][:2]
OE = [OE[0], OE[1][:OE[1].index(" This can happen")]]
ce, ceh, cel = cons(96, 196 + obh + 30, 1040, [("error", t) for t in OE], 21, rise(2))
o.append(ce)
oc, och = overlay(1200, 196, 624, "objsel", (0, 0, 1280, 420), rise(3))
o.append(oc)
o.append(tag(1200, 196 + och + 40, "메뉴 page는 error.tsx 화면이 돼요", ERRC, 3, 26, lead=False))
FIX = """useCartStore(
  useShallow((s) => ({ qty: …, add: s.add, remove: s.remove })),
)"""
fx, fxh, _ = tsx_card(96, 196 + obh + 30 + ceh + 30, 1040, FIX, 22, rise(4), title="고치기", path="zustand/react/shallow")
o.append(fx)
o.append(note(1200, 196 + och + 100, 624, "값마다 따로 고르거나(13쪽), 객체로 고르고 싶으면 useShallow로 감싸요", INK, 26, fade(4)))
W("er2", o, "세 값을 한 번에 고르려고 selector가 { qty, add, remove } 객체를 돌려주게 하면 어떨까요? 객체 리터럴은 부를 때마다 새 객체라서, 값이 같아도 ===로 비교하면 늘 달라요. React는 고른 값이 또 바뀌었다고 보고 다시 그리고, 다시 그리면 또 새 객체가 나와요. Console에 The result of getServerSnapshot should be cached to avoid an infinite loop와 Maximum update depth exceeded가 찍히고, 메뉴 page는 4강의 error.tsx 화면이 돼요. 13쪽처럼 값마다 따로 고르거나, zustand/react/shallow의 useShallow로 감싸면 객체 안의 칸을 하나씩 비교해서 멈춰요. useShallow로 고친 버전은 +를 누르면 1잔이 돼요." + CONS + " 두 번째 메시지는 첫 문장만 옮겼어요." + SHOT)

o = [sec("er3")] + head(P7, "rehydrate()를 빼먹으면 F5 뒤 0잔이고, 담으면 저장한 3잔이 덮여요")
NR = """const [store] = useState(() => createCartStore());

// useEffect(() => { store.persist.rehydrate(); }, [store]);  빠졌어요"""
nr, nrh, nrl = tsx_card(96, 196, 1728, NR, 24, title="CartStoreProvider.tsx", path="")
o.append(nr)
o.append(tint(1, 112, nrl(2) - 19, 1696, 38, ERRC, 0.25))
YY = 196 + nrh + 40
cc1 = menu_cut(96, YY, 600, "norehy_f5")
cc2 = menu_cut(1000, YY, 600, "norehy_plus1", attrs=rise(3))
o.append(cc1.html())
o.append(box(2, *cc1.rect(cartlink("norehy_f5"), 6), ERRC, 4, 8))
o.append(arrow(712, YY + 200, 984, YY + 200, GRAY, 3, 5, 18))
o.append(label(848, YY + 160, "+ 한 번", GRAY, 3, 24))
o.append(cc2.html())
LS1 = json.loads(SP["norehy_f5"]["ls"])["state"]["items"][0]["qty"]
LS2 = json.loads(SP["norehy_plus1"]["ls"])["state"]["items"][0]["qty"]
o.append(p(f"position:absolute;left:96px;top:{YY + cc1.h + 24}px;font-family:{MONO};font-size:24px;color:{LSC}", f'cart의 qty: {LS1}', fade(2)))
o.append(p(f"position:absolute;left:1000px;top:{YY + cc2.h + 24}px;font-family:{MONO};font-size:24px;color:{ERRC}", f'cart의 qty: {LS2}', fade(4)))
o.append(tag(1630, YY + 200, "저장한 3잔이 1잔으로 덮여요", ERRC, 4, 24, lead=False, w=200))
W("er3", o, "skipHydration만 켜고 Provider의 useEffect를 빼먹으면 어떻게 될까요? store는 만들 때 저장소를 읽지 않고, 그린 뒤에도 불러오는 코드가 없어요. 그래서 localStorage에 3잔이 그대로 있는데 F5 뒤 메뉴 줄은 0잔이에요. 오류도 안 나서 더 헷갈려요. 이 상태에서 +를 한 번 누르면 persist는 지금 값 1잔을 저장해서 3잔이 1잔으로 덮여요. skipHydration과 rehydrate()는 짝으로 써요." + " cart의 qty는 그때 Chromium의 localStorage에서 읽은 값이에요." + SHOT + CUT)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
CLS = """const items = useCartStore((s) => s.items);
const clear = useCartStore((s) => s.clear);
const total = items.reduce((sum, i) => sum + i.price * i.qty, 0);

if (items.length === 0) {
  return <p>장바구니가 비어 있어요</p>;
}
…
<span>{i.name} {i.qty}잔</span>
<span>{i.price * i.qty}원</span>
…
<p>합계 {total}원</p>
<button onClick={() => clear()}>비우기</button>"""
o = [sec("cart")] + head(P8, "같은 store로 /cart 페이지의 목록, 합계, 비우기를 만들어요")
cl, clh, cll = tsx_card(96, 196, 800, CLS, 18, title="CartList.tsx", path="'use client'")
o.append(cl)
o.append(tsx_card(96, 196 + clh + 24, 800, "export default function CartPage() {\n  return <main> … <CartList /> </main>;\n}", 18, rise(1), title="page.tsx", path="app › cart · 서버 컴포넌트")[0])
b1 = Browser(960, 196, 600, "cart_full", url="localhost:3000/cart", h_css=380)
o.append(b1.html())
tot = next(x["rect"] for x in dom("cart_full")["p"] if x["text"].startswith("합계"))
o.append(box(2, *b1.rect(tot, 6), BRW, 4, 8))
o.append(tag(1590, b1.pt(0, 292)[1], "합계 19000원", BRW, 2, 24))
bt = dom("cart_full")["button"][0]["rect"]
o.append(cursor(3, *b1.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)))
b2 = Browser(960, 196 + b1.h + 60, 600, "cart_cleared", url="localhost:3000/cart", h_css=200, attrs=rise(4))
o.append(cursor_off(4))
o.append(b2.html())
o.append(p(f"position:absolute;left:960px;top:{196 + b1.h + 14}px;font-size:24px;font-weight:700;color:{SUB}", "비우기를 누르면", fade(4)))
o.append(p(f"position:absolute;left:960px;top:{196 + b1.h + 60 + b2.h + 18}px;font-family:{MONO};font-size:22px;color:{LSC}", "cart: " + e(SP["cart_cleared"]["ls"]), fade(5)))
W("cart", o, "장바구니 페이지를 만들어요. components/CartList.tsx는 'use client' 파일이에요. items와 clear를 골라서 목록, 합계, 비우기 버튼을 그려요. 합계는 자바스크립트 6강에서 배운 reduce로 가격 곱하기 잔 수를 더해요. app/cart/page.tsx는 서버 컴포넌트 그대로 CartList만 둬요. 아메리카노 3잔, 모카 1잔을 담고 /cart를 열면 두 줄 아래에 합계 19000원이 보여요. 메뉴 줄은 장바구니 4잔이에요. 비우기를 누르면 메뉴 줄은 0잔, 목록 자리는 장바구니가 비어 있어요가 되고, localStorage의 cart도 빈 items로 바뀌어요." + " CartList 코드는 className을 빼고 줄여 보여 줘요." + SHOT)

o = [sec("navcart")] + head(P8, "메뉴 줄을 눌러 /cart로 가도 장바구니는 그대로예요")
cm = menu_cut(96, 196, 640, "nav_menu2")
o.append(cm.html())
rl = cartlink("nav_menu2")
o.append(cursor(1, *cm.pt(rl[0] + rl[2] / 2, rl[1] + rl[3] / 2)))
bn = Browser(860, 196, 640, "nav_cart", url="localhost:3000/cart", h_css=330, attrs=rise(2))
o.append(cursor_off(2))
o.append(bn.html())
o.append(arrow(744, 260, 850, 260, BRW, 2, 5, 18))
o.append(box(3, *bn.rect(cartlink("nav_cart"), 6), BRW, 4, 8))
o.append(tag(1530, 196 + 56 + 20, "새로고침 없이 이동", BRW, 2, 24, lead=False))
o.append(tag(1530, 196 + 56 + 60, "layout과 Provider는 그대로라 store도 그대로예요", SUB, 3, 22, lead=False, w=294))
FB = CAP["final-build.log"].rstrip("\n").split("\n")
RT = [("cmd", "npm run build"), ("dim", "…")] + [("out", l) for l in FB if l.startswith(("Route (app)", "├ ○ /cart"))] + [("dim", next(l for l in FB if l.startswith("○  (Static)")))]
tr_, trh, trl = term(96, 640, 900, RT, 22, "next-cafe", rise(4))
o.append(tr_)
o.append(tint(4, 112, trl(3) - 17, 868, 34, "#7EE787", 0.18))
CH = json.loads(CAP["final-cart-html.txt"].split("\n")[0].replace("'", '"'))
CH2 = json.loads(CAP["final-cart-html.txt"].split("\n")[1].replace("'", '"'))
o.append(card(1040, 640, 784, 230, p(f"font-size:25px;font-weight:700;color:{SRV}", "build가 만든 cart.html 안의 글자") + p(f"margin-top:12px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK}", e(CH[4] + " " + "".join(CH[5:])) + "<br>" + e(" ".join(CH2[1:])))
              + p(f"margin-top:8px;font-size:22px;color:{SUB}", "담은 잔은 브라우저가 그린 뒤 채워요"), 5, SRV))
W("navcart", o, "메뉴에서 아메리카노를 2잔 담고 메뉴 줄의 장바구니 2잔을 눌러요. 새로고침 없이 /cart로 가고 아메리카노 2잔 9000원이 보여요. 3강에서 본 Link 이동이라 layout과 그 안의 CartStoreProvider는 그대로 있고, store도 그대로예요. npm run build의 Route 표에서 /cart는 동그라미, Static이에요. build 때 미리 만든 cart.html에는 장바구니 0잔과 장바구니가 비어 있어요가 들어 있어요. 손님마다 다른 장바구니는 브라우저가 그린 뒤 localStorage에서 불러와 채워요." + SHOT + TERM + " Route 표는 /cart 줄만 남겼어요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("importing a module that depends on `useState`", "서버 컴포넌트 layout에 state", "Provider나 store로 옮겨요"),
      ("useCartStore는 CartStoreProvider 안에서만…", "CartCount가 Provider 밖", "메뉴 줄까지 감싸요"),
      ("Attempted to call useCartStore() from the server", "서버 컴포넌트에서 hook", "'use client' 컴포넌트에서"),
      ("Maximum update depth exceeded.", "selector가 새 객체를 돌려줘요", "따로 고르거나 useShallow"),
      ("Hydration failed …", "그리는 중에 localStorage", "skipHydration + rehydrate()"),
      ("reading 'getItem'", "서버에서 localStorage", "persist에 맡겨요"),
      ("F5 뒤 0잔, 담으면 덮여요", "rehydrate()를 빼먹었어요", "Provider의 useEffect에"),
      ("한 잔에 모든 카드가 다시", "Context나 통째로 받기", "selector로 하나만")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{MONO};font-size:22px;font-weight:700;color:{ERRC};white-space:nowrap;overflow:hidden", e(a_))
                 + p(f"width:500px;font-size:25px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:25px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 첫 줄은 1파트, 둘째부터 넷째 줄은 7파트, 다섯째와 여섯째 줄은 5파트, 아래 두 줄은 7파트와 3파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("여러 곳이 같은 값을 봐요", "store 하나", "create · createStore", STO),
       ("필요한 값만 읽어요", "selector", "useCartStore((s) => s.값)", STO),
       ("지금 값으로 새 값을 만들어요", "set", "set((state) => ({ … }))", STO),
       ("새로고침해도 남겨요", "persist", '{ name: "cart" }', LSC),
       ("서버에서 손님끼리 섞이지 않게", "요청마다 store", "CartStoreProvider", SRV),
       ("저장한 값은 그린 뒤에", "skipHydration", "useEffect에서 rehydrate()", LSC)]
rows_ = []
for k, (when, what, code_, c_) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:460px;font-size:30px;font-weight:700;color:{c_}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 여러 컴포넌트가 같은 값을 보면 store 하나를 두고, 컴포넌트는 selector로 필요한 값만 읽어요. 값을 바꿀 때는 set에 지금 값을 받는 함수를 넘겨요. 새로고침해도 남기려면 persist로 감싸요. Next.js에서는 서버가 여러 손님을 같이 받으니 CartStoreProvider로 요청마다 store를 만들고, 저장한 값은 skipHydration을 켜고 그린 뒤 rehydrate()로 불러와요. 다음 챕터에서는 서버에서 받아 오는 데이터를 TanStack Query로 다뤄요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "store를 만들고 읽는 줄")
CA_ = [("설치", "npm install zustand"),
       ("store", "createStore<CartStore>()(\n  persist((set) => ({ … }),\n    { name: \"cart\", skipHydration: true }))"),
       ("바꾸기", "set((state) => ({ items: … }))")]
CB_ = [("Provider", "useState(() => createCartStore())\nuseEffect(() => {\n  store.persist.rehydrate();\n}, [store])"),
       ("읽기", "useStore(store, (s) => s.값)"),
       ("하지 않기", "selector 없이 통째로 받기\n객체를 돌려주는 selector\n그리는 중에 localStorage 읽기")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 76 + 44 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:170px;flex:none;font-size:28px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{SANS if a_ == '하지 않기' else MONO};font-size:{26 if a_ == '하지 않기' else 23}px;line-height:44px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "stores/cart-store.ts", STO, CA_, 860)
o += sheet(1010, "components/CartStoreProvider.tsx", SRV, CB_, 814)
W("cheatsheet", o, "store를 만들고 읽는 줄을 한 장에 모았어요. 왼쪽은 stores/cart-store.ts예요. createStore를 persist로 감싸고 이름과 skipHydration을 적어요. 값은 set에 함수를 넘겨 바꿔요. 오른쪽은 CartStoreProvider예요. useState로 store를 한 번 만들고, useEffect에서 rehydrate()를 불러요. 읽을 때는 useStore에 selector를 넘겨요. 아래 빨간 세 줄은 하지 않을 것이에요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", STO, "가장 작은 예제", "install", "screen"), ("Search", STO, "하나씩 보기", "set", "whole"),
         ("Save", LSC, "persist로 저장하기", "persist", "f5"), ("Server", SRV, "Next.js에서 store 만들기", "server", "skiphyd"), ("Activity", OR, "비교하기", "cmp1", "cmp2"),
         ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "cart", "navcart")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c_, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "recap89", "layout", "ctxcode", "ctxlimit", "big", "install", "create", "screen", "set", "selector", "rerender", "whole",
        "persist", "lsvalue", "f5", "server", "leak", "createstore", "provider", "perreq", "serverhtml", "hydration", "skiphyd", "cmp1", "cmp2",
        "er1", "er2", "er3", "cart", "navcart", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c_, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c_}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c_}"></x-icon>'
             f'<p style="flex:1;font-size:36px;font-weight:700;color:{INK};white-space:nowrap">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 메뉴 줄이 카드의 잔 수를 모르는 장면, React 10강의 방법이 Next.js에서 막히는 까닭, Context로 풀고 한계를 보는 장면, 큰 그림이에요. 2파트는 Zustand를 설치하고 store를 만들어요. 3파트는 set, selector, 다시 그리기 로그 둘이에요. 4파트는 persist로 저장해요. 5파트는 서버가 여러 사람을 받는 Next.js에 맞게 요청마다 store를 만들고, 저장한 값을 그린 뒤에 불러와요. 6파트는 비교, 7파트는 자주 나는 오류 셋, 8파트는 /cart 페이지예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T09:00:00Z"}, "lists": "js", "title": "전역 상태 관리 (Context, Zustand)", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
