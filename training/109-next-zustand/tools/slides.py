# Slides of deck 109, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. persist로 저장하기"
NAVSEG = (0, 60)
CARDSEG = (652, 806)      # 아메리카노's name, price and the − n잔 + row (below its picture)


def menu_cut(left, top, w, st, attrs="", tid=None, url="localhost:3000/menu"):
    return Cut(left, top, w, st, [NAVSEG, CARDSEG], url=url, attrs=attrs, tid=tid)


def tsx_card(x, y, w, src, fs=26, attrs="", title="QtyButton.tsx", lang="TSX", path=None):
    return code_card(x, y, w, tsx_lines(src.split("\n")), fs, attrs, title, lang, path)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 16강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">전역 상태 관리<br>(Context, Zustand)</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">메뉴 줄과 메뉴 카드가<br>장바구니 하나를 같이 봐요</p>']
CX = 1180
cov.append(nbox(CX + 110, 200, 380, 150, "cart store", "#5CC3CC", "items · add · remove", 2, fs=40, fill="#1F3A40", subc="#C9E6E9"))
cov.append(nbox(CX, 560, 300, 130, "장바구니 3잔", "#9BD3A8", "메뉴 줄", 3, fs=34, fill="#22352A", subc="#C9E3CF"))
cov.append(nbox(CX + 340, 560, 300, 130, "아메리카노 3잔", "#9BD3A8", "카드", 3, fs=32, fill="#22352A", subc="#C9E3CF"))
cov.append(arrow(CX + 230, 360, CX + 150, 550, "#5CC3CC", 3, 5, 20))
cov.append(arrow(CX + 370, 360, CX + 490, 550, "#5CC3CC", 3, 5, 20))
cov.append(p(f"position:absolute;left:{CX}px;top:740px;width:640px;font-family:{MONO};font-size:26px;color:#BFC6D4;text-align:center", "useCartStore((s) =&gt; …)", fade(4)))
W("cover", cov, "오늘은 15강까지 만든 next-cafe의 메뉴 카드에서 담은 잔 수를 위쪽 메뉴 줄에도 보이게 해요. React 10강에서 배운 부모로 올리기가 Next.js에서는 막히는 장면부터 봐요. Context로 먼저 풀어 보고 그 한계를 Console 로그로 확인한 뒤, Zustand라는 작은 라이브러리로 store 하나를 만들어 메뉴 줄과 카드가 같이 쓰게 해요. 새로고침해도 남게 저장하고, 서버가 여러 사람을 같이 받는 Next.js에 맞게 store를 만드는 법도 봐요. 끝은 /cart 장바구니 페이지예요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Zustand 5.1.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "카드는 2잔인데, 메뉴 줄에는 장바구니가 없어요")
c = menu_cut(96, 210, 820, "s108_click2")
o.append(c.html())
o.append(tag(96, 210 + c.h + 44, "15강 끝 모양에서 아메리카노의 +를 두 번 눌렀어요", SUB, None, 26, lead=False))
o.append(box(1, *c.rect(qtyspan("s108_click2"), 8), BRW, 5, 10))
nx, ny = c.pt(300, 8)
o.append(ring(2, nx, ny - 6, 470, c.pt(0, 52)[1] - ny + 12, ERRC, 6))
o.append(tag(1000, ny + 30, "몇 잔 담았는지 여기는 몰라요", ERRC, 2, 28))
TX = 1000
o.append(p(f"position:absolute;left:{TX}px;top:470px;font-size:26px;font-weight:900;color:{SRV}", "파일로 보면", fade(3)))
o.append(tree(TX, 520, [(0, "app/layout.tsx", SRV, "메뉴 줄", SRV), (1, "nav", SRV, "홈 메뉴 소개 관리", SUB), (1, "{children}", SRV, "app/menu/page.tsx", SUB),
                        (2, "MenuCard × 4", SRV), (3, "QtyButton", BRW, "useState: 2", BRW)], 26, 60, rise(3)))
o.append(caption(900, "잔 수는 카드 안의 useState에만 있어요. 메뉴 줄과 카드가 같이 볼 자리가 없어요", 4, INK, 30))
W("why", o, "15강의 끝 모양에서 /menu를 열고 아메리카노의 +를 두 번 눌렀어요. 카드는 2잔, 9000원이 됐어요. 그런데 위쪽 메뉴 줄에는 홈, 메뉴, 소개, 관리뿐이에요. 장바구니에 몇 잔 담았는지 보여 주고 싶은데 메뉴 줄은 그 숫자를 몰라요. 파일로 보면 메뉴 줄은 app/layout.tsx에 있고, 잔 수는 app/menu/page.tsx가 그린 카드 안의 QtyButton이 useState로 들고 있어요. 5강부터 쓴 그 useState는 그 카드 안에서만 보여요. 오늘은 이 두 곳이 같은 장바구니를 보게 만들어요." + SHOT + CUT)

o = [sec("recap89")] + head(P1, "React 10강에서는 둘을 다 그리는 부모로 state를 올렸어요")
o.append(nbox(560, 210, 560, 130, "App", PROPS, "count · handleAdd", None, fs=40))
o.append(nbox(196, 470, 440, 120, "Header", PROPS, "count", 1, fs=34))
o.append(nbox(1040, 470, 440, 120, "MenuList", PROPS, "onAdd", 2, fs=34))
o.append(nbox(1040, 720, 440, 120, "MenuCard × 4", PROPS, "onAdd", 3, fs=32))
o.append(arrow(700, 346, 440, 462, PROPS, 1, 5, 18))
o.append(label(520, 400, "↓ count={count}", PROPS, 1, 24))
o.append(arrow(980, 346, 1220, 462, PROPS, 2, 5, 18))
o.append(label(1250, 400, "↓ onAdd={handleAdd}", PROPS, 2, 24))
o.append(arrow(1230, 596, 1230, 712, PROPS, 3, 5, 18))
o.append(arrow(1330, 712, 1330, 596, BRW, 4, 5, 18, dash=True))
o.append(tag(1360, 654, "onAdd(id)로 위에 알려요", BRW, 4, 26))
o.append(card(196, 690, 700, 190, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "값은 아래로, 부탁은 위로")
              + p(f"margin-top:10px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "Header와 MenuList를 둘 다 그리는 가장 가까운 부모가 App이라서 가능했어요"), 5, PROPS))
W("recap89", o, "React 10강에서 같은 문제를 풀었어요. 카드마다 세던 잔 수를 Header에도 보여 주려고, 둘을 다 그리는 가장 가까운 부모 App으로 state를 올렸어요. App이 count와 handleAdd를 만들고, Header에는 count를, MenuList에는 onAdd를 props로 내려 줬어요. 카드는 누를 때 onAdd를 불러 위에 알렸죠. 값은 아래로, 부탁은 위로 갔어요. 이게 가능했던 건 App이라는 클라이언트 컴포넌트 부모가 있었기 때문이에요. Next.js에서도 같은 방법이 될까요?")

o = [sec("layout")] + head(P1, "Next.js에서 둘의 부모는 layout이라, React 10강의 방법이 막혀요")
o.append(tree(96, 210, [(0, "app/layout.tsx", SRV, "서버 컴포넌트", SRV), (1, "nav", SRV, "메뉴 줄", SUB), (1, "{children}", SRV),
                        (2, "app/menu/page.tsx", SRV, "서버", SUB), (3, "MenuCard × 4", SRV), (4, "QtyButton", BRW, "'use client'", BRW)], 25, 58))
UE = [l for l in CAP["B-layout-usestate-dev.txt"].split("\n")]
i0 = next(i for i, l in enumerate(UE) if l.startswith("⨯ ./app/layout.tsx"))
msg = UE[i0 + 1]
cut_at = msg.index(" This API")
UR = [("cmd", "npm run dev"), ("err", UE[i0]), ("err", msg[:msg.index(" into a React")]), ("err", "  " + msg[msg.index("into a React"):cut_at]),
      ("dim", msg[cut_at + 1:msg.index(" To fix")]), ("dim", UE[i0 + 4]), ("dim", UE[i0 + 5])]
tu, tuh, tul = term(820, 196, 1004, trunc(UR, 1004, 19), 19, "1. layout에 useState를 넣으면", rise(1))
o.append(tu)
TSE = CAP["B-layout-count-tsc.txt"].split("\n")[0]
LL = ["export default function RootLayout({ children, count }: LayoutProps<\"/\">) {"]
el = Ed(820, 196 + tuh + 40, 1004, LL, fname="layout.tsx", fs=21, start=int(re.search(r"\((\d+),", TSE).group(1)), squig={0: "count"}, path="next-cafe › app › layout.tsx", attrs=rise(3))
o.append(el.html())
o.append(p(f"position:absolute;left:820px;top:{196 + tuh + 2}px;font-size:22px;font-weight:700;color:{SUB}", "2. page에서 count를 올려 받으려 하면", fade(3)))
hm = TSE[TSE.index("Property"):]
o.append(hover(820 + 380, 196 + tuh + 40 + el.h + 6, 620, hm, "ts(2339)", 3))
o.append(caption(880, "layout은 서버 컴포넌트라 state가 없고, props도 children과 params만 받아요", 4, INK, 30))
W("layout", o, "Next.js에서 메뉴 줄과 카드를 둘 다 그리는 가장 가까운 부모는 app/layout.tsx예요. React 10강처럼 여기에 useState를 넣어 보면 개발 서버가 멈춰요. layout은 5강에서 배운 서버 컴포넌트라서 useState 같은 hook을 쓸 수 없다는 메시지예요. 그럼 page에서 잔 수를 받아 올리면 될까요? RootLayout의 props에 count를 적으면 VS Code와 npx tsc --noEmit이 TS2339로 막아요. layout은 children과 params만 받고, page가 layout에 값을 올려 보내는 길은 없어요. 그래서 React 10강의 방법이 여기서는 막혀요." + TERM + " 긴 오류 한 줄은 두 줄로 나눠 보여 줘요. 글꼴 경고와 Learn more 줄은 줄였어요." + TSC)

CTXSRC = """const CartContext = createContext<CartContextValue | undefined>(undefined);

export function CartProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<CartItem[]>([]);
  // add, remove: React 10강의 handleAdd처럼 setItems로 바꿔요
  return (
    <CartContext.Provider value={{ items, add, remove }}>
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const cart = useContext(CartContext);
  // 없으면 throw new Error(...)
  return cart;
}"""
o = [sec("ctxcode")] + head(P1, "Context로 먼저 풀어 봐요. Provider 안이면 어디서든 꺼내요")
cc, cch, ccl = tsx_card(96, 196, 1140, CTXSRC, 23, title="CartContext.tsx", path="next-cafe › components › 'use client'")
o.append(cc)
o.append(tint(1, 112, ccl(3) - 18, 1108, 36, CTX, 0.30))
o.append(tag(1270, ccl(3), "장바구니 state는 Provider가 들어요", CTX, 1, 26))
o.append(tint(2, 112, ccl(6) - 18, 1108, 36, CTX, 0.30))
o.append(tag(1270, ccl(6), "value로 내려 줘요", CTX, 2, 26))
o.append(tint(3, 112, ccl(13) - 18, 1108, 36, CTX, 0.30))
o.append(tag(1270, ccl(13), "useCart()로 꺼내요", CTX, 3, 26))
LAY = """<CartProvider>
  <nav> … <CartCount /> </nav>
  {children}
</CartProvider>"""
lc, lch, _ = tsx_card(1270, 196 + cch - 230, 554, LAY, 22, rise(4), title="layout.tsx", path="")
o.append(lc)
o.append(why("Provider로 감싼 안쪽은 props 없이 같은 값을 꺼내요. layout에 state가 없어도 돼요", 5))
W("ctxcode", o, "React에는 props를 건너뛰고 값을 내려 주는 Context가 있어요. 'use client' 파일인 components/CartContext.tsx에서 createContext로 CartContext를 만들어요. CartProvider가 useState로 items를 들고, React 10강의 handleAdd처럼 setItems로 바꾸는 add와 remove를 만들어 value로 내려 줘요. 꺼내는 쪽은 useCart() 한 줄이에요. layout은 서버 컴포넌트 그대로 두고, 메뉴 줄과 {children}을 CartProvider로 감싸요. 클라이언트 컴포넌트가 서버 컴포넌트인 page를 children으로 받는 건 5강에서 본 모양이에요. 메뉴 줄 끝에는 잔 수를 보여 줄 CartCount를 둬요." + " add와 remove의 몸통, 오류를 던지는 줄은 주석으로 줄였어요." + PRET)

o = [sec("ctxlimit")] + head(P1, "한 잔 담았는데 모카와 녹차 카드도 다시 그려요")
c = menu_cut(96, 210, 700, "ctx_click1")
o.append(c.html())
plus_r = next(b_["rect"] for b_ in dom("ctx_click1")["button"] if b_["text"] == "+")
px_, py_ = c.pt(plus_r[0] + plus_r[2] / 2, plus_r[1] + plus_r[3] / 2)
o.append(cursor(1, px_, py_))
o.append(box(2, *c.rect(cartlink("ctx_click1"), 6), BRW, 5, 10))
CL = clog("ctx_click1")
rows = [("hot" if ("모카" in t or "녹차" in t) else "info", t) for t in CL]
cn, cnh, cnl = cons(900, 196, 924, rows, 24, rise(2))
o.append(cursor_off(2))
o.append(cn)
o.append(box(3, 900 + 6, cnl(4) - 30, 912, cnl(7) - cnl(4) + 60, HOT, 5, 10))
o.append(tag(900, 196 + cnh + 44, "잔 수가 그대로인 카드도 다시 그렸어요", HOT, 3, 28, lead=False))
o.append(note(96, 210 + c.h + 40, 700, "CartCount와 QtyButton 맨 위에 console.log를 한 줄씩 넣고 +를 한 번 눌렀어요", SUB, 25, fade(1)))
o.append(caption(890, "Provider 값이 바뀌면 useCart()를 부른 컴포넌트가 모두 다시 그려요", 4, INK, 30))
W("ctxlimit", o, "Context 버전으로 아메리카노의 +를 한 번 눌러요. 메뉴 줄이 장바구니 1잔이 되니 문제는 풀렸어요. 그런데 CartCount와 QtyButton에 console.log를 넣어 보면, 잔 수가 그대로인 모카와 녹차 카드도 다시 그렸어요. setItems로 items가 바뀌면 Provider의 value가 새 객체가 되고, useCart()를 부른 컴포넌트는 모두 다시 그려지기 때문이에요. 카드 세 장이면 괜찮지만 메뉴가 늘고 장바구니를 쓰는 곳이 많아지면 한 번 누를 때마다 다 같이 다시 그려요. 줄이 두 번씩 찍히는 건 React 12강에서 본 개발 서버의 StrictMode 때문이에요." + CONS + SHOT + CUT)

o = [sec("big")] + head(P1, "store 하나를 밖에 두고, 컴포넌트는 필요한 값만 골라 읽어요")
o.append(nbox(660, 196, 600, 170, "cart store", STO, "items · add · remove · clear", 1, fs=42, tid="bstore"))
o.append(p(f"position:absolute;left:1290px;top:262px;width:540px;font-size:24px;color:{STO};font-weight:700", "컴포넌트 밖에 있는 값과 함수 한 묶음", fade(1)))
o.append(nbox(96, 560, 460, 130, "CartCount", BRW, "메뉴 줄", 2, fs=34))
for k, (nm, v) in enumerate([("QtyButton", "아메리카노"), ("QtyButton", "모카"), ("QtyButton", "녹차")]):
    o.append(nbox(760 + k * 360, 560, 320, 130, nm, BRW, v, 3, fs=30))
o.append(arrow(760, 372, 330, 552, STO, 2, 5, 18))
o.append(label(470, 470, "(s) => 잔 합계", STO, 2, 24))
for k in range(3):
    o.append(arrow(1000 + k * 80, 372, 920 + k * 360, 552, STO, 3, 4, 16))
o.append(label(1500, 470, "(s) => 이 메뉴의 잔 수", STO, 3, 24))
o.append(tint(4, 760, 556, 320, 138, HOT, 0.22, 16))
o.append(tint(4, 96, 556, 460, 138, HOT, 0.22, 16))
o.append(tag(96, 760, "아메리카노를 담으면 고른 값이 바뀐 두 곳만 다시 그려요", HOT, 4, 30, lead=False))
o.append(tag(96, 830, "add, remove도 store 안에 있어서 props로 넘기지 않아요", STO, 5, 30, lead=False))
o.append(p(f"position:absolute;left:96px;top:900px;font-size:26px;color:{SUB}", "이 store를 만드는 라이브러리가 Zustand예요. 2파트에서 설치해요", fade(5)))
W("big", o, "오늘의 큰 그림이에요. 장바구니 값과 바꾸는 함수를 컴포넌트 밖의 store 하나에 둬요. 메뉴 줄의 CartCount는 store에서 잔 합계만 골라 읽고, 카드의 QtyButton은 자기 메뉴의 잔 수만 골라 읽어요. 이 고르는 함수를 selector라고 불러요. 아메리카노를 담으면 합계와 아메리카노 잔 수만 바뀌니 그 두 컴포넌트만 다시 그려요. add, remove, clear도 store 안에 있어서 누구에게도 props로 넘기지 않아요. 이 store를 만들어 주는 작은 라이브러리가 Zustand예요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("install")] + head(P2, "npm install zustand로 설치해요")
NI = CAP["npm-install-zustand.txt"].rstrip("\n").split("\n")
k0 = next(i for i, l in enumerate(NI) if l.startswith("added"))
IR = [("cmd", "cd ~/next-cafe"), ("cmd", "npm install zustand"), ("dim", "npm warn … (eslint 쪽 경고 여러 줄)")] + [("ok" if l.startswith("found") else "out", l) for l in NI[k0:]]
ti, tih, til = term(96, 196, 1100, IR, 26, "next-cafe")
o.append(ti)
o.append(tint(1, 112, til(len(IR) - 1) - 20, 1068, 40, "#7EE787", 0.2))
o.append(tag(1230, til(len(IR) - 1), "이 줄이 보이면 끝났어요", BRW, 1, 28))
o.append(tag(1230, til(3), "1개만 더해졌어요", STO, 2, 28))
PJ = ['"dependencies": {', '  "next": "16.5.1",', '  "react": "19.3.1",', f'  "zustand": "^{RES["zustand"]}"', "}"]
pj, pjh, pjl = code_card(96, 196 + tih + 40, 700, [e(l) for l in PJ], 24, rise(3), title="package.json", lang="{}", path="")
o.append(pj)
o.append(tint(3, 112, pjl(3) - 19, 668, 38, STO, 0.35))
o.append(why("서버 없이 브라우저 안에서 store를 만드는 작은 라이브러리라, 패키지 하나로 끝나요", 4))
W("install", o, "개발 서버를 끄고 ~/next-cafe에서 npm install zustand를 쳐요. 앞에 eslint 쪽 npm warn 줄이 여러 개 나올 수 있는데, 이 예제 프로젝트의 eslint 판 때문에 나는 경고라 신경 쓰지 않아도 돼요. 마지막 줄이 found 0 vulnerabilities면 설치가 끝난 거예요. added 1 package, 패키지 하나만 더해졌어요. package.json의 dependencies에 zustand가 들어가요. 이 덱은 Zustand 5.1.0을 썼어요." + TERM + " npm warn 줄은 한 줄로 줄였어요. package.json은 관련 줄만 보여 줘요.")

STOREA = """import { create } from "zustand";

export const useCartStore = create<CartStore>()((set) => ({
  items: [],
  add: (menu) => set((state) => { … }),
  remove: (menuId) => set((state) => ({ … })),
  clear: () => set({ items: [] }),
}));"""
o = [sec("create")] + head(P2, "create로 장바구니 store를 만들어요")
sc, sch, scl = tsx_card(96, 210, 1180, STOREA, 28, title="cart-store.ts", lang="TS", path="next-cafe › stores › cart-store.ts")
o.append(sc)
o.append(underline(1, 96 + 36 + tw("export const ", 28), 96 + 36 + tw("export const useCartStore", 28), scl(2) + 22, STO, 5))
o.append(tag(1310, scl(2), "만든 결과는 hook이에요", STO, 1, 28))
o.append(tint(2, 112, scl(3) - 21, 1148, 42, STO, 0.25))
o.append(tag(1310, scl(3), "처음 값", STO, 2, 28))
o.append(tint(3, 112, scl(4) - 21, 1148, 3 * 43.4, BRW, 0.18))
o.append(tag(1310, scl(5), "바꾸는 함수도 store 안에", BRW, 3, 28))
o.append(p(f"position:absolute;left:96px;top:{210 + sch + 30}px;width:1180px;font-size:25px;line-height:1.5;color:{SUB}", "맨 위에는 CartItem(menuId, name, price, qty)과 CartStore(items, add, remove, clear) 타입을 적어요. 함수 몸통은 12쪽에서 읽어요", fade(4)))
o.append(why("create 한 번이면 store와 그 store를 읽는 hook이 같이 생겨요", 5))
W("create", o, "stores 폴더를 만들고 cart-store.ts를 써요. zustand에서 create를 가져와요. create 안의 함수는 set을 받아 store에 넣을 것을 객체로 돌려줘요. items: []가 처음 값이고, add, remove, clear는 값을 바꾸는 함수예요. 바꾸는 함수까지 store 안에 같이 넣는 게 Context와 다른 점이에요. create<CartStore>()처럼 타입을 넣고 괄호를 한 번 더 여는 건 TypeScript에서 Zustand가 권하는 모양이에요. 만든 결과 useCartStore는 컴포넌트에서 부르는 hook이에요. 파일 맨 위에는 CartItem과 CartStore 타입을 적어 두고, add와 remove의 몸통은 3파트에서 한 줄씩 읽어요." + " 코드는 add와 remove의 몸통을 …로 줄여 보여 줘요. 실제 파일은 README의 실습 3과 같아요.")

o = [sec("screen")] + head(P2, "메뉴 줄과 카드가 같은 store의 값을 보여 줘요")
c = menu_cut(1080, 196, 744, "global_click1")
o.append(c.html())
SEL = """// CartCount.tsx
const count = useCartStore((s) => s.items.reduce((sum, i) => sum + i.qty, 0));

// QtyButton.tsx
const qty = useCartStore(
  (s) => s.items.find((i) => i.menuId === id)?.qty ?? 0,
);
const add = useCartStore((s) => s.add);
const remove = useCartStore((s) => s.remove);"""
sl, slh, sll = tsx_card(96, 196, 950, SEL, 18, title="CartCount.tsx · QtyButton.tsx", path="components")
o.append(sl)
r1 = c.rect(cartlink("global_click1"), 6)
r2 = c.rect(qtyspan("global_click1"), 8)
o.append(box(1, *r1, BRW, 5, 10))
o.append(arrow(96 + 950, sll(1), r1[0] - 8, r1[1] + r1[3] / 2, STO, 1, 4, 16))
o.append(box(2, *r2, BRW, 5, 10))
o.append(arrow(96 + 950, sll(5), r2[0] - 8, r2[1] + r2[3] / 2, STO, 2, 4, 16))
o.append(note(96, 196 + slh + 40, 950, "MenuCard는 &lt;QtyButton id={id} name={name} price={price} /&gt;로 넘겨요. 메뉴 이름과 가격은 담을 때 store에 같이 넣어요", SUB, 25, fade(3)))
o.append(note(1080, 196 + c.h + 30, 744, "아메리카노의 +를 한 번 눌렀어요. layout은 서버 컴포넌트 그대로예요", SUB, 25, fade(3)))
W("screen", o, "CartCount는 store에서 잔 합계만 골라요. items를 reduce로 더한 숫자 하나예요. QtyButton은 자기 메뉴의 잔 수와 add, remove 함수를 골라요. MenuCard는 id, name, price를 넘겨서 담을 때 이름과 가격도 store에 들어가게 해요. 이제 아메리카노의 +를 누르면 메뉴 줄은 장바구니 1잔, 카드는 1잔이에요. layout은 그대로 서버 컴포넌트이고 Provider도 없어요. store가 컴포넌트 밖에 있으니 감쌀 필요가 없어요. Provider는 5파트에서 다른 이유로 다시 나와요." + SHOT + CUT + PRET)

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("set")] + head(P3, "set((state) => 새 값)은 React 9강의 setQty((prev) => ...)와 같아요")
es = ed("global", "stores/cart-store.ts", left=96, top=196, w=1180, fs=22, a=18, b=35)
o.append(es.html())
o.append(es.lsp(1, 1))
o.append(tag(1310, es.cy(1) - 10, "지금 값 state를 받아요", STO, 1, 26))
o.append(es.lsp(2, 2))
o.append(tag(1310, es.cy(2) + 14, "담은 메뉴인지 찾아요 (자바스크립트 6강의 find)", STO, 2, 26))
o.append(es.lsp(3, 3, 6))
o.append(tag(1310, es.cy(5), "있으면 그 메뉴만 qty + 1", STO, 3, 26))
o.append(es.lsp(4, 10, 6))
o.append(tag(1310, es.cy(12), "없으면 1잔으로 끝에 더해요", STO, 4, 26))
o.append(lspot_off(5))
o.append(p(f"position:absolute;left:1310px;top:{es.top + es.h - 100}px;width:514px;padding:16px 22px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:20px;line-height:1.5;color:#C9D1D9;white-space:pre", e("setQty((prev) => prev + 1)  // React 9강\nset((state) => ({ items }))"), fade(5)))
o.append(why("지금 값을 받아 새 값을 돌려주면, 연달아 눌러도 앞의 결과 위에서 계산해요", 5))
W("set", o, "add의 몸통을 한 줄씩 읽어요. set에 함수를 넘기면 Zustand가 지금 값 state를 넣어 불러 줘요. React 9강의 setQty((prev) => prev + 1)과 같은 모양이에요. 먼저 find로 이미 담은 메뉴인지 찾아요. 있으면 map으로 그 메뉴만 qty를 1 올린 새 배열을 만들고, 없으면 펼치기로 기존 items 끝에 1잔짜리를 더해요. 돌려주는 객체에는 바꿀 칸 items만 적어요. set은 이 객체를 지금 store에 합쳐서 add와 remove 같은 다른 칸은 그대로 남겨요. remove도 같은 모양으로 qty를 1 빼고 0잔이 된 메뉴는 filter로 빼요." + PRET)

o = [sec("selector")] + head(P3, "selector는 store 전체에서 필요한 값 하나를 골라요")
o.append(nbox(96, 230, 600, 300, "", STO, None, None, fs=10, tid="sstate"))
o.append(p(f"position:absolute;left:126px;top:250px;font-size:26px;font-weight:900;color:{STO}", "store의 지금 값 s"))
o.append(p(f"position:absolute;left:126px;top:300px;width:560px;font-family:{MONO};font-size:22px;line-height:1.6;color:{INK};white-space:pre", e('items: [\n  { menuId: 1, name: "아메리카노",\n    price: 4500, qty: 1 },\n]\nadd · remove · clear')))
SL2 = [("(s) => s.items.reduce((sum, i) => sum + i.qty, 0)", "1", "CartCount", 300), ("(s) => s.items.find((i) => i.menuId === 3)?.qty ?? 0", "0", "QtyButton 모카", 470), ("(s) => s.add", "add 함수", "QtyButton", 640)]
for k, (fn, v, who, y) in enumerate(SL2):
    o.append(arrow(704, 380, 760, y + 30, STO, k + 1, 4, 14))
    o.append(p(f"position:absolute;left:770px;top:{y}px;width:760px;padding:10px 18px;border-radius:10px;background:{ED_BG};font-family:{MONO};font-size:21px;color:#D4D4D4;white-space:nowrap", "".join(tsx_lines([fn])), fade(k + 1)))
    o.append(arrow(1540, y + 30, 1590, y + 30, STO, k + 1, 4, 14))
    o.append(p(f"position:absolute;left:1600px;top:{y - 6}px;font-family:{MONO};font-size:34px;font-weight:900;color:{BRW}", e(v), fade(k + 1)))
    o.append(p(f"position:absolute;left:1600px;top:{y + 40}px;font-size:21px;color:{SUB}", e(who), fade(k + 1)))
o.append(card(96, 790, 1728, 96, p(f"font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "Zustand는 값이 바뀔 때마다 selector를 다시 불러서, 돌려준 값이 전과 같으면(<span style=\"font-family:" + MONO + "\">===</span>) 그 컴포넌트를 다시 그리지 않아요"), 4, STO))
o.append(why("useCartStore에 함수를 넘기면 그 결과만 컴포넌트에 들어와요", 5))
W("selector", o, "useCartStore에 넘기는 함수 (s) => ...를 selector라고 해요. s는 store의 지금 값 전체예요. CartCount의 selector는 reduce로 잔 합계 1을, 모카 카드의 selector는 모카의 잔 수 0을, s.add는 add 함수를 돌려줘요. 컴포넌트에는 이 결과만 들어와요. 그리고 Zustand는 store가 바뀔 때마다 selector를 다시 불러서 결과가 전과 같은지 === 로 비교해요. 같으면 그 컴포넌트는 다시 그리지 않아요. 숫자나 같은 함수는 ===로 같다고 나와요. 다음 쪽에서 로그로 확인해요.")

o = [sec("rerender")] + head(P3, "selector로 고르면, 고른 값이 바뀐 컴포넌트만 다시 그려요")
c = menu_cut(96, 210, 700, "global_click1")
o.append(c.html())
GL = clog("global_click1")
cg, cgh, cgl = cons(900, 196, 924, [("info", t) for t in GL], 26, rise(1))
o.append(cg)
o.append(tag(900, 196 + cgh + 50, "4줄이에요. 모카와 녹차 줄이 없어요", BRW, 2, 30, lead=False))
o.append(p(f"position:absolute;left:900px;top:{196 + cgh + 110}px;padding:12px 22px;border-radius:12px;background:#FFF1DC;font-size:26px;color:{HOT};font-weight:700", f'Context(7쪽): <span{COUNT(3)}>{len(clog("ctx_click1"))}</span>줄 → selector: <span{COUNT(3)}>{len(GL)}</span>줄', fade(3)))
o.append(note(96, 210 + c.h + 40, 700, "같은 console.log, 같은 + 한 번이에요. Provider는 없어요", SUB, 25))
W("rerender", o, "7쪽과 같은 console.log를 둔 채 store 버전에서 아메리카노의 +를 한 번 눌렀어요. 이번에는 CartCount와 아메리카노의 QtyButton만 찍혀요. 개발 서버라 두 번씩, 모두 4줄이에요. 모카와 녹차 카드의 selector는 여전히 0을 돌려줘서 다시 그리지 않았어요. Context에서는 같은 클릭에 8줄이었어요. 메뉴가 20개면 차이는 더 커져요." + CONS + SHOT + CUT)

WHA = [tok("w1", S("kw", "const") + " " + S("var", "qty") + " = " + S("fn", "useCartStore") + "("), tok("w2", "  (" + S("var", "s") + ") => " + S("var", "s") + "." + S("var", "items") + "." + S("fn", "find") + "((" + S("var", "i") + ") => " + S("var", "i") + "." + S("var", "menuId") + " === " + S("var", "id") + ")?." + S("var", "qty") + " ?? " + S("num", "0") + ","), tok("w3", ");"),
       tok("w4", S("kw", "const") + " " + S("var", "add") + " = " + S("fn", "useCartStore") + "((" + S("var", "s") + ") => " + S("var", "s") + "." + S("var", "add") + ");"),
       tok("w5", S("kw", "const") + " " + S("var", "remove") + " = " + S("fn", "useCartStore") + "((" + S("var", "s") + ") => " + S("var", "s") + "." + S("var", "remove") + ");")]
WHB = [f'<span{MARK(1)} style="background:rgba(178,106,0,.35);border-radius:6px">' + tok("w1", S("kw", "const") + " { " + S("var", "items") + ", " + S("var", "add") + ", " + S("var", "remove") + " } = " + S("fn", "useCartStore") + "();") + "</span>",
       tok("w2", S("kw", "const") + " " + S("var", "qty") + " = " + S("var", "items") + "." + S("fn", "find") + "((" + S("var", "i") + ") => " + S("var", "i") + "." + S("var", "menuId") + " === " + S("var", "id") + ")?." + S("var", "qty") + " ?? " + S("num", "0") + ";"), "", "", ""]
o = [sec("whole")] + head(P3, "store를 통째로 받으면 다시 모든 카드를 그려요")
w1, w1h, _ = code_card(96, 196, 1100, WHA, 21, ' id="wh1"' + MORPH_FROM(), title="QtyButton.tsx", path="selector로 고르기")
w2, _, w2l = code_card(96, 196, 1100, WHB, 21, MORPH(1, "wh1"), title="QtyButton.tsx", path="통째로 받기")
o.append(w1)
o.append(w2)
WL = clog("whole_click1")
cw, cwh, cwl = cons(96, 196 + w1h + 30, 1100, [("hot" if ("모카" in t or "녹차" in t) else "info", t) for t in WL], 21, rise(2))
o.append(cw)
o.append(tag(1230, 196 + w1h + 30 + cwh / 2, f"다시 {len(WL)}줄", HOT, 2, 34, lead=False))
o.append(card(1230, 196, 594, 300, p(f"font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "selector 없이 부르면 store 전체가 고른 값이에요") + p(f"margin-top:12px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "items가 바뀌면 고른 값이 바뀐 것이라 모든 QtyButton이 다시 그려요"), 3, HOT))
W("whole", o, "편해 보여서 QtyButton에서 const { items, add, remove } = useCartStore();처럼 selector 없이 통째로 받으면 어떻게 될까요? 아메리카노의 +를 한 번 누르면 다시 세 카드가 모두 찍혀요. 8줄로 Context 때와 같아요. selector를 안 주면 store 전체가 고른 값이 되고, items가 바뀌면 store 전체가 새 값이라서 그 store를 쓰는 컴포넌트가 다 다시 그려져요. 그래서 Zustand를 쓸 때는 필요한 값만 selector로 골라요." + CONS)

# =====================================================================================================================
# Part 4: persist
# =====================================================================================================================
PERA = """import { create } from "zustand";
import { persist } from "zustand/middleware";

export const useCartStore = create<CartStore>()(
  persist(
    (set) => ({
      items: [],
      // add, remove, clear는 그대로
    }),
    { name: "cart" },
  ),
);"""
o = [sec("persist")] + head(P4, "React 12강에서 직접 쓴 저장과 불러오기를 persist 한 겹이 해요")
pc, pch, pcl = tsx_card(96, 196, 1120, PERA, 26, title="cart-store.ts", lang="TS", path="next-cafe › stores › cart-store.ts")
o.append(pc)
o.append(tint(1, 112, pcl(4) - 20, 1088, 40, LSC, 0.30))
o.append(tint(1, 112, pcl(10) - 20, 1088, 40, LSC, 0.30))
o.append(tag(1250, pcl(4), "store를 한 겹 감싸요", LSC, 1, 28))
o.append(tint(2, 112, pcl(9) - 20, 1088, 40, LSC, 0.45))
o.append(tag(1250, pcl(9), "localStorage에 쓸 이름", LSC, 2, 28))
o.append(card(1250, 700, 574, 280, p(f"font-size:25px;font-weight:700;color:{SUB}", "React 12강에서는 직접 썼어요") + p(f"margin-top:10px;font-family:{MONO};font-size:20px;line-height:1.6;color:{INK};white-space:pre", e("useEffect(() => {\n  localStorage.setItem(…)\n}, [cart]);\nuseState(() => {\n  localStorage.getItem(…)\n})")), 3, LINE))
o.append(why("값이 바뀌면 저장하고, 처음에 불러오는 일을 persist가 맡아요", 4))
W("persist", o, "React 12강에서는 장바구니가 바뀔 때마다 저장하는 useEffect와, 처음 값 자리에서 localStorage를 읽는 useState(() => ...)를 직접 썼어요. Zustand는 이 일을 persist라는 미들웨어로 해 줘요. zustand/middleware에서 persist를 가져와 store를 만드는 함수를 한 번 감싸고, 두 번째 칸에 localStorage에 쓸 이름 cart를 적어요. add, remove, clear는 하나도 안 바뀌어요. 이제 값이 바뀔 때마다 저장되고, store를 만들 때 저장된 값을 불러와요." + " add, remove, clear는 주석으로 줄였어요." + PRET)

o = [sec("lsvalue")] + head(P4, "localStorage의 cart에는 store 값이 글자로 들어가요")
LSV = SP["persist_click3"]["ls"]
LSVC = LSV
while tw(LSVC + "…", 16) > 640:
    LSVC = LSVC[:-1]
LSVC += "…"
c = menu_cut(96, 196, 560, "persist_click3")
o.append(c.html())
o.append(box(1, *c.rect(qtyspan("persist_click3"), 6), BRW, 4, 8))
AX, AY, AW = 720, 196, 1104
apanel = (f'<div{rise(1)} style="position:absolute;left:{AX}px;top:{AY}px;width:{AW}px;height:250px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
          f'<div style="height:48px;box-sizing:border-box;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">'
          + "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Application' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Application' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Application")) + '</div>'
          + f'<div style="position:absolute;left:0;top:48px;width:300px;bottom:0;border-right:1px solid #DADCE0;padding:18px 20px;box-sizing:border-box">'
          + p(f"font-family:{SANS};font-size:19px;color:#5F6368", "⌄ Local storage") + p(f"margin-top:8px;padding:4px 10px;border-radius:6px;background:#E8F0FE;font-family:{SANS};font-size:19px;color:#1F1F1F;white-space:nowrap", "http://localhost:3000") + '</div>'
          + f'<div style="position:absolute;left:300px;top:48px;right:0;display:flex;flex-direction:row;height:44px;border-bottom:1px solid #DADCE0;background:#F8F9FA">'
          + p(f"width:120px;padding-left:16px;font-family:{SANS};font-size:19px;line-height:44px;font-weight:700;color:#3C4043", "Key") + p(f"flex:1;font-family:{SANS};font-size:19px;line-height:44px;font-weight:700;color:#3C4043", "Value") + '</div>'
          + f'<div style="position:absolute;left:300px;top:92px;right:0;display:flex;flex-direction:row;height:44px;background:#E8F0FE">'
          + p(f"width:120px;padding-left:16px;font-family:{MONO};font-size:19px;line-height:44px;color:#1F1F1F", "cart") + p(f"flex:1;font-family:{MONO};font-size:16px;line-height:44px;color:#1F1F1F;white-space:nowrap;overflow:hidden", e(LSVC)) + '</div></div>')
o.append(apanel)
JS = json.loads(LSV)
PRETTY = ['{', '  "state": {', '    "items": [', '      { "menuId": 1, "name": "아메리카노",', f'        "price": 4500, "qty": {JS["state"]["items"][0]["qty"]} }}', '    ]', '  },', f'  "version": {JS["version"]}', '}']
jc, jch, jcl = code_card(AX, AY + 280, AW, [e(l) for l in PRETTY], 24, rise(2), title="cart 값을 줄 맞춰 본 모양", lang="{}", path="")
o.append(jc)
o.append(tint(3, AX + 16, jcl(1) - 19, 640, 6 * 37.2, STO, 0.22))
o.append(tag(AX + 680, jcl(3), "store의 값(items)", STO, 3, 26))
o.append(tint(4, AX + 16, jcl(7) - 19, 640, 38, GRAY, 0.25))
o.append(tag(AX + 680, jcl(7), "저장 모양 번호", GRAY, 4, 26))
o.append(note(96, 196 + c.h + 36, 560, "add, remove, clear 같은 함수는 저장하지 않아요. 글자로 바꿀 수 없으니까요", SUB, 25, fade(5)))
W("lsvalue", o, "아메리카노의 +를 세 번 누르고 F12의 Application 탭에서 Local storage를 열어요. cart라는 이름에 글자 한 줄이 들어 있어요. 줄을 맞춰 보면 state 안에 store의 값 items가 있고, version에 저장 모양 번호 0이 있어요. React 12강에서 JSON.stringify로 넣던 것과 같은 JSON 글자예요. add, remove, clear 같은 함수는 저장하지 않아요. 나중에 저장 모양을 바꾸면 version으로 옛 값을 알아볼 수 있어요." + " 값은 그때 Chromium의 localStorage에서 읽은 실제 글자이고, Application 탭은 그 값을 옮겨 그린 그림이에요." + SHOT + CUT)

o = [sec("f5")] + head(P4, "F5를 눌러도 메뉴 줄은 3잔, 카드도 3잔이에요")
c1 = menu_cut(96, 236, 760, "persist_click3")
c2 = menu_cut(1064, 236, 760, "persist_f5", attrs=rise(2))
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{BRW}", "+를 세 번"))
o.append(c1.html())
o.append(p(f"position:absolute;left:1064px;top:190px;font-size:26px;font-weight:900;color:{BRW}", "F5 뒤", fade(2)))
o.append(keys(1, 900, 330, "F5", 40))
o.append(arrow(880, 420, 1040, 420, GRAY, 1, 5, 18))
o.append(c2.html())
o.append(box(3, *c2.rect(cartlink("persist_f5"), 6), BRW, 5, 10))
o.append(box(3, *c2.rect(qtyspan("persist_f5"), 8), BRW, 5, 10))
o.append(caption(236 + c1.h + 60, "React 12강에서 effect 두 개로 하던 일을 persist가 해요. 개발 서버에서 오류도 없어요", 4, INK, 30))
o.append(note(96, 236 + c1.h + 130, 1728, "브라우저만 쓰던 React 3~14강의 Vite 앱이라면 여기서 끝이에요. Next.js는 서버도 그리니 5파트에서 한 번 더 손봐요", SUB, 27, fade(5)))
W("f5", o, "+를 세 번 누른 뒤 F5로 새로고침해요. 메뉴 줄은 장바구니 3잔, 아메리카노 카드는 3잔 그대로예요. persist가 store를 만들 때 localStorage의 cart를 읽어 왔어요. React 12강에서 effect 두 개와 처음 값 함수로 하던 일이 persist 한 겹으로 끝났어요. 브라우저만 쓰는 Vite 앱이었다면 여기까지면 돼요. Next.js는 같은 컴포넌트를 서버에서도 그리고, 서버 한 대가 여러 손님을 받아요. 그래서 5파트에서 store를 만드는 자리를 한 번 더 손봐요." + SHOT + CUT)
