# Slides of the deck "왜 React인가", cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 명령형과 선언형", "3. 화면을 바꾸는 방법의 역사", "4. React를 이루는 세 생각", "5. 한눈에 비교", "6. 대신 치르는 비용"


def fold(rel, picks, left=96, top=196, w=1000, fs=24, **kw):
    """An editor with folded code: picks are needles (first line holding it, after the previous pick) or None for a fold."""
    src = F(rel)
    lines, nums, at = [], [], 0
    for k in picks:
        if k is None:
            lines.append("…")
            nums.append("")
            continue
        i = next(j for j in range(at, len(src)) if k in src[j])
        lines.append(src[i])
        nums.append(i + 1)
        at = i + 1
    name = rel.split("/")[-1]
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=max(n for n in nums if n != ""), path=kw.pop("path", "react-cart › src"), nums=nums,
              lang="TSX", **kw)


def mock(x, y, w, cups, items, total, color=UIC, attrs="", tid=None, fs=24):
    """A small drawn screen of the cart (badge, list, total). Not a screenshot: a picture of what the description says."""
    idt = f' id="{tid}"' if tid else ""
    rows = "".join(p(f"font-size:{fs}px;line-height:1.7;color:{INK};white-space:nowrap", "· " + e(t)) for t in items) or p(f"font-size:{fs}px;line-height:1.7;color:{GRAY}", "비어 있어요")
    h = 70 + max(1, len(items)) * int(fs * 1.7) + 70
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {color};overflow:hidden">'
            f'<div style="height:54px;background:#6B4423;display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 18px">'
            + p(f"font-size:{fs - 2}px;font-weight:700;color:#FFFFFF", "우리 카페")
            + p(f"padding:0 12px;border-radius:999px;background:#FFFFFF;font-size:{fs - 4}px;font-weight:700;color:#6B4423", e(cups)) + '</div>'
            + f'<div style="padding:10px 22px">{rows}</div>'
            + p(f"position:absolute;left:22px;bottom:14px;font-size:{fs}px;font-weight:700;color:{INK}", e(total)) + '</div>'), h


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 번외</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.12;color:#F6F5F1">왜 React인가</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">명령형에서 선언형으로:<br>화면을 고치던 방법이 바뀐 이유</p>']
CX = 1160
STEPS = ["배지 글자를 고쳐요", "li를 만들어 붙여요", "합계 글자를 고쳐요", "빼기에서도 또 고쳐요"]
cov.append(p(f"position:absolute;left:{CX}px;top:150px;font-size:26px;font-weight:700;color:#E7A84A", "직접 고치기"))
for k, t in enumerate(STEPS):
    cov.append(p(f"position:absolute;left:{CX}px;top:{200 + k * 70}px;width:620px;height:56px;box-sizing:border-box;padding:0 20px;border-radius:12px;background:#252C3A;border:2px solid #5A4A2E;font-size:26px;line-height:52px;color:#E9D6B4;white-space:nowrap",
                 f"{k + 1}  {e(t)}", rise(2) + DELAY(k * 90)))
cov.append(arrow(CX + 310, 500, CX + 310, 590, "#7FA6F0", 3, 5))
cov.append(p(f"position:absolute;left:{CX}px;top:610px;width:620px;height:150px;box-sizing:border-box;border-radius:16px;background:#1F2A44;border:3px solid #7FA6F0;display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:52px;font-weight:700;color:#F6F5F1;white-space:nowrap",
             '<span style="color:#7FD6A0">화면</span>&#160;=&#160;<span style="color:#7FA6F0">f</span>(<span style="color:#5CC6CF">state</span>)', rise(3)))
cov.append(p(f"position:absolute;left:{CX}px;top:780px;width:620px;font-size:26px;color:#BFC6D4;text-align:center", "데이터만 바꾸면 화면은 따라와요", rise(3)))
W("cover", cov, "이번 번외는 React가 왜 생겼는지를 원리부터 봐요. 자바스크립트 8강과 9강에서 배운 방법은 버튼을 누를 때마다 화면의 어느 곳을 어떻게 고칠지 하나하나 적는 방법이에요. 이것을 명령형이라고 불러요. React는 데이터가 이렇다면 화면은 이 모양이라고 설명만 적고, 고치는 일은 React가 맡아요. 이것이 선언형이에요. 오른쪽 위의 네 줄이 직접 고치기이고, 아래의 식이 React가 화면을 보는 방법이에요. 실습보다 그림과 표로 개념을 쌓는 번외예요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
REL = "cart/main.js"
o = [sec("why")] + head(P1, "담기 버튼 하나에 화면을 고칠 곳이 세 군데예요")
a0 = line_of(REL, "function add")
e1 = fed(REL, a0, a0 + 8, top=210, w=930, fs=30)
o.append(e1.html())
b1 = Browser(1110, 210, 714, "cart-3", url="127.0.0.1:3000/cart/index.html", h_css=300)
o.append(b1.html())
NUM = [(e1.find("badge.textContent"), 1, "badge", "①"), (e1.find("createElement"), 3, "li", "②"), (e1.find("total.textContent"), 1, "total", "③")]
for k, (i, n, kind, mk) in enumerate(NUM):
    od = k + 1
    o.append(e1.tint(od, i, n, IMP, 0.26))
    o.append(p(f"position:absolute;left:{e1.left + e1.w + 14:.0f}px;top:{e1.cy(i + (n - 1) / 2) - 22:.0f}px;width:44px;height:44px;border-radius:50%;background:{IMP};color:#FFFFFF;font-size:26px;font-weight:900;line-height:44px;text-align:center", mk, fade(od)))
    if kind == "li":
        r = r_of("cart-3", "li", "모카")
        x, y, w, h = b1.rect([r[0], r[1], 150, r[3]], 4)
    else:
        x, y, w, h = b1.rect(r_of("cart-3", kind), 5)
    o.append(box(od, x, y, w, h, IMP, 4, 8))
    o.append(p(f"position:absolute;left:{x + w + 12 if kind != 'badge' else x - 56:.0f}px;top:{y + h / 2 - 22:.0f}px;width:44px;height:44px;border-radius:50%;background:{IMP};color:#FFFFFF;font-size:26px;font-weight:900;line-height:44px;text-align:center", mk, fade(od)))
YB1 = max(e1.top + e1.h, b1.top + b1.h)
o.append(p(f"position:absolute;left:96px;top:{YB1 + 70:.0f}px;width:1728px;font-size:40px;font-weight:700;line-height:1.4;color:{INK}",
           f'데이터(<span style="color:{STC}">cart</span>)를 바꾼 다음, 화면의 세 곳을 <span style="color:{IMP}">사람이 기억해서</span> 고쳐요', rise(4)))
o.append(p(f"position:absolute;left:96px;top:{YB1 + 144:.0f}px;width:1728px;font-size:28px;color:{SUB}", "자바스크립트 8강의 querySelector, textContent, createElement, append와 9강의 addEventListener로 만든 장바구니예요", rise(4)))
W("why", o, "자바스크립트 8강과 9강에서 배운 방법으로 만든 장바구니예요. 담기 버튼을 누르면 add 함수가 cart 배열에 메뉴를 넣어요. 그런데 데이터만 바꾸면 화면은 그대로라서, 화면의 세 곳을 직접 고쳐야 해요. ① 위쪽 배지의 잔 수, ② 장바구니 목록에 붙일 li, ③ 아래 합계예요. 버튼 하나에 고칠 곳 셋을 사람이 기억해서 적는 거예요. 자바스크립트 9강 27쪽에서는 이 줄들을 render 함수 하나에 모았는데, 여기서는 버튼마다 따로 적었어요. 한곳에 모으는 방법은 14쪽에서 봐요. 지금은 잘 돌아가요. 문제는 기능을 하나 더 만들 때 생겨요." + PRET + SHOT)

o = [sec("why2")] + head(P1, "빼기를 만들다 한 곳을 빠뜨리면 화면끼리 말이 달라져요")
a1 = line_of(REL, "function removeLast")
e2 = fed(REL, a1, a1 + 6, top=210, w=930, fs=30)
o.append(e2.html())
b2 = Browser(1110, 210, 714, "cart-bug", url="127.0.0.1:3000/cart/index.html", h_css=280)
o.append(b2.html())
ic = e2.find("// 합계")
CHIP = "position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:44px;height:44px;border-radius:50%;background:{c};color:#FFFFFF;font-size:26px;font-weight:900;line-height:44px;text-align:center"
o.append(e2.lsp(1, e2.find("badge.textContent"), 2, bar=GR))
for k, mk in enumerate(["①", "②"]):
    o.append(p(CHIP.format(x=e2.left + e2.w + 14, y=e2.cy(e2.find("badge.textContent") + k) - 22, c=GR), mk, fade(1)))
o.append(e2.lsp(2, ic, bar=BAD))
o.append(p(CHIP.format(x=e2.left + e2.w + 14, y=e2.cy(ic) - 22, c=BAD), "③", fade(2)))
o.append(tag(e2.end(ic) + 24, e2.cy(ic), "합계를 빠뜨렸어요", BAD, 2, 26))
o.append(lspot_off(3))
xb, yb, wb, hb_ = b2.rect(r_of("cart-bug", "badge"), 5)
o.append(box(3, xb, yb, wb, hb_, GR, 4, 8))
r = r_of("cart-bug", "li", "아메리카노")
xl, yl, wl, hl = b2.rect([r[0], r[1], 150, r[3] * 2], 4)
o.append(box(3, xl, yl, wl, hl, GR, 4, 8))
o.append(tag(xl + wl + 16, yl + hl / 2, "2잔이에요", GR, 3, 26))
xt, yt, wt, ht = b2.rect(r_of("cart-bug", "total"), 5)
o.append(box(4, xt, yt, wt, ht, BAD, 5, 10))
o.append(tag(xt + wt + 20, yt + ht / 2, "합계는 3잔 그대로", BAD, 4, 26))
YB2 = max(e2.top + e2.h, b2.top + b2.h)
o.append(p(f"position:absolute;left:96px;top:{YB2 + 70:.0f}px;width:1728px;font-size:40px;font-weight:700;line-height:1.4;color:{INK}",
           f'오류는 하나도 없어요. 화면이 <span style="color:{BAD}">2잔에 15000원</span>이라고 말할 뿐이에요', rise(5)))
o.append(p(f"position:absolute;left:96px;top:{YB2 + 144:.0f}px;width:1728px;font-size:28px;color:{SUB}", "세 잔을 담고 마지막 잔 빼기를 한 번 누른 화면이에요. 맞는 합계는 9500원이에요", rise(5)))
W("why2", o, "마지막 잔을 빼는 기능을 나중에 더했어요. cart에서 pop으로 빼고, 배지와 목록은 고쳤는데 합계 고치기를 빠뜨렸어요. 세 잔을 담고 빼기를 한 번 누르면 배지와 목록은 2잔인데 합계는 15000원 그대로예요. 맞는 합계는 9500원이에요. 이 버그는 오류 메시지가 하나도 없어서 화면을 눈으로 보다가 겨우 찾아요. 같은 데이터를 보여 주는 화면 조각이 셋인데, 조각마다 따로 고치니까 하나만 빠져도 서로 다른 말을 해요. lastElementChild.remove()는 목록의 마지막 li를 떼어 내는 DOM 기능이에요." + PRET + SHOT)

o = [sec("why3")] + head(P1, "기능이 늘면 고칠 곳은 곱해져요")
EV = ["담기", "빼기", "비우기", "수량 바꾸기", "쿠폰 쓰기"]
UI = ["잔 수 배지", "목록", "합계", "주문 버튼"]
GX, GY, CW, RH = 440, 250, 280, 104
for j, u in enumerate(UI):
    o.append(hb(GX + j * CW + CW / 2 - 70, GY - 6, e(u), UIC, ' style-x=""', 24).replace("padding:6px 16px", "padding:6px 16px;width:140px;box-sizing:border-box;text-align:center"))
for i, ev in enumerate(EV):
    y = GY + 70 + i * RH
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:300px;height:72px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {IMP};font-size:28px;font-weight:700;line-height:66px;text-align:center;color:{IMP}", e(ev) + " 함수"))
    o.append(f'<div{STAGGER(1 + (i > 1), 60)} style="position:absolute;left:{GX}px;top:{y}px;width:{CW * 4}px;height:72px;display:flex;flex-direction:row">'
             + "".join(f'<div style="width:{CW}px;height:72px;display:flex;align-items:center;justify-content:center"><div style="width:120px;height:44px;border-radius:10px;background:rgba(178,106,0,0.16);border:2px dashed {IMP};font-size:22px;font-weight:700;color:{IMP};line-height:40px;text-align:center">고치기</div></div>' for _ in UI) + '</div>')
o.append(f'<div style="position:absolute;left:{GX - 20}px;top:{GY + 56}px;width:{CW * 4 + 40}px;height:{len(EV) * RH + 4}px;border-left:2px solid {LINE};border-right:2px solid {LINE}"></div>')
# the cell forgotten in why2
o.append(ring(3, GX + 2 * CW + CW / 2 - 60, GY + 70 + RH + 14, 120, 44, BAD, 5))
o.append(p(f"position:absolute;left:1600px;top:{GY + 70 + RH - 10}px;width:224px;font-size:24px;font-weight:700;line-height:1.35;color:{BAD}", "앞 장에서 빠뜨린 칸", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{GY + 70 + len(EV) * RH + 40}px;width:1728px;font-size:40px;font-weight:700;color:{INK}",
           f'함수 5개 × 화면 조각 4개 = <span style="color:{IMP}">20곳</span>을 사람이 기억해야 해요', rise(4)))
W("why3", o, "실제 장바구니는 기능이 더 많아요. 담기, 빼기, 비우기, 수량 바꾸기, 쿠폰 쓰기를 만든다고 해 봐요. 화면에서 장바구니를 보여 주는 조각은 잔 수 배지, 목록, 합계, 그리고 비었을 때 막는 주문 버튼이에요. 직접 고치는 방법에서는 함수마다 화면 조각마다 고치는 줄이 하나씩 필요해요. 5 곱하기 4, 20곳이에요. 앞 장의 버그는 이 표에서 빼기와 합계가 만나는 칸 하나를 빠뜨린 거예요. 화면 조각이 하나 늘면 모든 함수를 다시 열어 봐야 해요. 이 문제를 사람의 기억에 맡기지 않으려고 나온 생각이 다음 파트의 선언형이에요.")

# =====================================================================================================================
# Part 2: imperative and declarative
# =====================================================================================================================
o = [sec("two")] + head(P2, "어떻게 할지 시키기, 무엇이 되어야 하는지 말하기")
o.append(card(96, 210, 840, 520, p(f"font-size:30px;font-weight:700;color:{IMP}", "명령형 · 어떻게 할지 순서대로 시켜요")
              + "".join(p(f"margin-top:{26 if k == 0 else 16}px;font-size:30px;line-height:1.4;color:{INK};white-space:nowrap", f'<span style="display:inline-block;width:52px;font-weight:900;color:{IMP}">{k + 1}</span>{e(t)}')
                        for k, t in enumerate(["300m 직진해 주세요", "사거리에서 오른쪽으로 가 주세요", "두 번째 골목에서 왼쪽이요", "편의점 앞에 세워 주세요"]))
              + p(f"margin-top:40px;font-size:26px;color:{SUB}", "길을 하나 틀리면 엉뚱한 곳에 내려요"), IMP, rise(1)))
o.append(card(984, 210, 840, 520, p(f"font-size:30px;font-weight:700;color:{DEC}", "선언형 · 무엇이 되어야 하는지 말해요")
              + p(f"margin-top:90px;font-size:48px;font-weight:900;line-height:1.3;color:{INK};text-align:center", "“시청역 2번 출구로<br>가 주세요”")
              + p(f"margin-top:72px;font-size:26px;color:{SUB};text-align:center", "길은 기사님이 찾아요"), DEC, rise(2)))
o.append(p(f"position:absolute;left:96px;top:770px;width:840px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", f'<b style="color:{IMP}">DOM 직접 고치기</b><br>배지를 고치고, li를 붙이고, 합계를 고치라고 차례로 시켜요', rise(3)))
o.append(p(f"position:absolute;left:984px;top:770px;width:840px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", f'<b style="color:{DEC}">React</b><br>“cart에 두 잔이 있으면 배지 2잔, 목록 두 줄, 합계 9500원”처럼 결과 화면만 적어요', rise(3)))
o.append(svgp("M960,780 L960,880", LINE, 3, 3))
W("two", o, "택시를 탈 때 말하는 방법이 두 가지 있어요. 왼쪽처럼 직진, 우회전, 좌회전을 하나하나 시키는 방법이 명령형이에요. 오른쪽처럼 어디로 가야 하는지만 말하고 길은 기사님께 맡기는 방법이 선언형이에요. 화면도 같아요. 자바스크립트 8강과 9강의 코드는 배지를 고치고 li를 붙이고 합계를 고치라고 순서를 시켜요. React에서는 cart에 두 잔이 있으면 배지는 2잔, 목록은 두 줄, 합계는 두 값을 더한 것이라고 결과 모양만 적어요. 어떻게 고칠지는 React가 정해요. 어느 쪽이 더 똑똑한 게 아니라, 누가 길을 찾느냐가 달라요.")

o = [sec("ufs")] + head(P2, "화면은 state를 넣으면 나오는 결과예요")
o.append(p(f"position:absolute;left:96px;top:196px;width:1728px;text-align:center;font-family:{MONO};font-size:68px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span id="u-ui" style="color:{UIC}">화면</span> = <span style="color:{DEC}">f</span>(<span style="color:{STC}">state</span>)'))
for row, (st, cups, items, tot, od) in enumerate([("[아메리카노, 라떼]", "2잔", ["아메리카노 4500원", "라떼 5000원"], "합계 9500원", 1), ("[아메리카노]", "1잔", ["아메리카노 4500원"], "합계 4500원", 3)]):
    y = 360 + row * 330
    o.append(nbox(96, y + 40, 520, 140, "cart", STC, st, od, mono=True, fs=34))
    o.append(arrow(626, y + 110, 736, y + 110, DEC, od, 5))
    o.append(nbox(746, y + 40, 400, 140, "컴포넌트 함수", DEC, "그릴 때마다 불려요", od, fs=32))
    o.append(arrow(1156, y + 110, 1266, y + 110, DEC, od, 5))
    m, mh = mock(1276, y, 548, cups, items, tot, attrs=rise(od + 1 if row == 0 else od))
    o.append(m)
o.append(p(f"position:absolute;left:96px;top:600px;width:1100px;font-size:28px;font-weight:700;color:{STC}", "cart에서 한 잔을 빼면", rise(3)))
o.append(p(f"position:absolute;left:96px;top:952px;width:1728px;font-size:28px;color:{SUB}", "같은 state를 넣으면 언제나 같은 화면이 나와요. 화면을 고치는 줄은 어디에도 없어요", rise(4)))
W("ufs", o, "React를 설명할 때 자주 쓰는 식이에요. 화면은 state를 넣으면 나오는 결과, 화면 = f(state)예요. f는 우리가 만든 컴포넌트 함수예요. 장바구니에 아메리카노와 라떼가 있으면 함수는 2잔, 목록 두 줄, 합계 9500원인 화면을 돌려줘요. 한 잔을 빼서 state가 바뀌면 같은 함수를 다시 불러서 1잔짜리 화면을 받아요. 우리는 화면을 고치는 줄을 적지 않아요. 데이터가 이렇다면 화면은 이 모양이라는 규칙 하나만 적어요. React 9강에서 state가 바뀌면 컴포넌트 함수가 다시 불린다고 한 것이 바로 이 식이에요.")

o = [sec("job")] + head(P2, "그럼 DOM은 누가 고치나요? React가 바뀐 곳만 고쳐요")
TREE_OLD = [("배지", "3잔", False), ("li", "아메리카노 4500원", False), ("li", "라떼 5000원", False), ("li", "모카 5500원", False), ("합계", "합계 15000원", False)]
TREE_NEW = [("배지", "2잔", True), ("li", "아메리카노 4500원", False), ("li", "라떼 5000원", False), ("li", "(없어요)", True), ("합계", "합계 9500원", True)]
for col, (ttl, tree, x, od) in enumerate([("지난번 설명", TREE_OLD, 96, 1), ("새 설명", TREE_NEW, 744, 1)]):
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:28px;font-weight:700;color:{DEC}", ttl))
    for k, (kind, t, ch) in enumerate(tree):
        y = 256 + k * 82
        c = IMP if (ch and col == 1) else DEC
        o.append(p(f"position:absolute;left:{x}px;top:{y}px;width:540px;height:66px;box-sizing:border-box;padding:0 22px;border-radius:12px;background:#FFFFFF;border:3px {'dashed' if t == '(없어요)' else 'solid'} {c};display:flex;align-items:center;gap:18px;font-size:26px;color:{INK};white-space:nowrap",
                   f'<span style="width:64px;font-family:{MONO};font-size:22px;font-weight:700;color:{c}">{e(kind)}</span>{e(t)}', rise(od + (1 if col else 0))))
o.append(label(690, 420, "비교", DEC, 2, 28))
o.append(arrow(1300, 420, 1420, 420, IMP, 3, 5))
o.append(p(f"position:absolute;left:1440px;top:200px;font-size:28px;font-weight:700;color:{IMP}", "실제 DOM에 하는 일"))
for k, t in enumerate(["배지 글자 3잔을 2잔으로", "마지막 li 하나 떼기", "합계 글자를 9500원으로"]):
    o.append(p(f"position:absolute;left:1440px;top:{256 + k * 120}px;width:384px;height:96px;box-sizing:border-box;padding:0 22px;border-radius:12px;background:rgba(178,106,0,0.12);border:3px solid {IMP};display:flex;align-items:center;font-size:26px;font-weight:700;line-height:1.35;color:{IMP}", e(t), rise(3) + DELAY(k * 120)))
o.append(card(96, 740, 1728, 170, p(f"font-size:30px;line-height:1.6;color:{INK}", f'우리는 <b style="color:{DEC}">설명</b>만 새로 적고, <b style="color:{IMP}">고치기</b>는 React가 해요. 1파트의 20곳을 React가 대신 기억하는 셈이에요')
              + p(f"margin-top:12px;font-size:24px;color:{SUB}", "두 설명을 어떻게 비교하는지(재조정)는 번외 「React는 내부에서 무엇을 하는가」에서 봐요"), DEC, rise(4), left_bar=True))
W("job", o, "선언형으로 적으면 DOM은 누가 고칠까요? React가 고쳐요. state가 바뀌면 컴포넌트 함수가 새 설명을 돌려줘요. React는 지난번 설명과 새 설명을 나란히 놓고 달라진 곳을 찾아요. 여기서는 배지 글자, 사라진 li 하나, 합계 글자예요. 그 세 곳만 실제 DOM에 반영해요. 1파트에서 우리가 손으로 하던 일을 React가 비교로 대신하는 거예요. 그래서 함수가 20개로 늘어도 우리가 기억할 곳은 늘지 않아요. 두 설명을 비교하는 방법을 재조정이라고 부르는데, 자세한 원리는 번외 「React는 내부에서 무엇을 하는가」에서 다뤄요.")

o = [sec("decl")] + head(P2, "같은 장바구니를 React로 적으면")
RC_ = "react-cart/src/main.tsx"
e3 = fold(RC_, ["function App()", "const [cart, setCart]", "const total =", None, '<span id="badge">', None, "onClick={() => setCart([...cart, m])}", None,
                "{cart.map((m, i) => (", "<li key={i}>", "{m.name} {m.price}원", None, '<span id="total">', '<button id="remove"', None], top=196, w=1240, fs=26)
o.append(e3.html())
SIDE = e3.left + e3.w + 28
o.append(e3.tint(1, e3.find("const [cart"), 1, STC, 0.28))
o.append(tag(SIDE, e3.cy(e3.find("const [cart")), "데이터는 cart 하나", STC, 1, 26, w=520))
for i in (e3.find('id="badge"'), e3.find("{m.name} {m.price}"), e3.find('id="total"')):
    o.append(e3.tint(2, i, 1, UIC, 0.26))
o.append(tag(SIDE, e3.cy(e3.find("{m.name} {m.price}")), "화면 조각은 cart로 한 번씩만 적어요", UIC, 2, 26, w=520))
for i in (e3.find("setCart([...cart"), e3.find("setCart(cart.slice")):
    o.append(e3.boxw(3, i, "setCart([...cart, m])" if "...cart" in e3.lines[i] else "setCart(cart.slice(0, -1))", DEC))
o.append(tag(SIDE, e3.cy(e3.find("setCart([...cart")), "담기는 cart만 바꿔요", DEC, 3, 26, w=520))
o.append(tag(SIDE, e3.cy(e3.find("setCart(cart.slice")), "빼기도 cart만 바꿔요", DEC, 3, 26, w=520))
o.append(p(f"position:absolute;left:96px;top:{e3.top + e3.h + 40:.0f}px;width:1728px;font-size:34px;font-weight:700;color:{INK}",
           f'합계를 고치는 줄이 없으니 <span style="color:{DEC}">빠뜨릴 줄도 없어요</span>', rise(4)))
W("decl", o, "같은 장바구니를 React 9강과 10강에서 배운 방법으로 적었어요. 데이터는 useState로 만든 cart 하나예요. 화면 조각인 배지, 목록, 합계는 cart를 보고 한 번씩만 적어요. 배지는 cart.length, 목록은 cart.map, 합계는 cart를 reduce로 더한 total이에요. 담기 버튼은 펼치기로 새 배열을 만들어 setCart에 넘기고, 빼기 버튼은 자바스크립트 6강의 slice로 마지막 칸을 뺀 배열을 넘겨요. 두 버튼 모두 화면은 건드리지 않고 cart만 바꿔요. 화면은 cart로부터 다시 그려지니까 합계를 고치는 줄이 따로 없고, 빠뜨릴 줄도 없어요." + PRET)

o = [sec("same")] + head(P2, "똑같이 눌러 봤어요: 담기 세 번, 빼기 한 번")
for k, (st, u, ttl, c) in enumerate([("cart-bug", "127.0.0.1:3000/cart/index.html", "직접 고친 장바구니 (자바스크립트 8·9강 방식)", IMP), ("rcart-fix", "127.0.0.1:3000/rcart/index.html", "React 장바구니", DEC)]):
    x = 96 + k * 892
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:30px;font-weight:700;color:{c}", e(ttl)))
    bk = Browser(x, 256, 836, st, url=u, h_css=280)
    o.append(bk.html())
    xt_, yt_, wt_, ht_ = bk.rect(r_of(st, "total"), 6)
    if k == 0:
        o.append(box(2, xt_, yt_, wt_, ht_, BAD, 5, 10))
        o.append(tag(x, bk.top + bk.h + 50, "배지와 목록은 2잔, 합계는 15000원", BAD, 2, 28, lead=False))
    else:
        o.append(box(3, xt_, yt_, wt_, ht_, DEC, 5, 10))
        o.append(tag(x, bk.top + bk.h + 50, "배지, 목록, 합계가 모두 맞아요 (2잔, 9500원)", DEC, 3, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:880px;width:1728px;font-size:30px;line-height:1.5;color:{INK}", f'React 쪽에는 합계를 고치는 줄이 없어요. <b style="color:{DEC}">cart가 바뀔 때마다 화면 전체를 다시 설명</b>하니까 맞는 거예요', rise(4)))
W("same", o, "두 장바구니를 같은 순서로 눌렀어요. 아메리카노, 라떼, 모카를 담고 마지막 잔 빼기를 한 번 눌렀어요. 배지와 목록은 둘 다 2잔이에요. 합계만 달라요. 직접 고친 쪽은 15000원, React 쪽은 9500원이에요. React 쪽 코드에 합계를 고치는 줄이 있어서가 아니에요. 고치는 줄이 없고, cart가 바뀔 때마다 화면 전체를 다시 설명하니까 맞는 거예요." + SHOT + REACTN)

# =====================================================================================================================
# Part 3: history
# =====================================================================================================================
o = [sec("timeline")] + head(P3, "웹 화면을 바꾸는 방법은 30여 년 동안 이렇게 바뀌었어요")
TL = [(1991, "첫 웹 페이지", "글과 링크만 있는 문서", GRAY, 1), (1995, "JavaScript", "페이지 안에서 코드가 돌아요", IMP, 2), (2005, "Ajax", "새로고침 없이 데이터 받기", IMP, 2),
      (2006, "jQuery", "고르고 고치기를 짧게", IMP, 2), (2010, "AngularJS · Backbone", "데이터와 화면을 잇기", SLATE, 3), (2013, "React 공개", "화면을 설명하기", DEC, 4),
      (2014, "Vue", "같은 생각, 다른 도구", DEC, 4), (2019, "Hooks", "함수 컴포넌트에 state", DEC, 4), (2024, "React 19", "수업에서 쓰는 버전", DEC, 4)]
LY, X0, X1 = 540, 150, 1770
o.append(svgp(f"M{X0 - 40},{LY} L{X1 + 40},{LY}", LINE, 6, 1, wipe=True))
step = (X1 - X0) / (len(TL) - 1)
for k, (yr, t, s, c, od) in enumerate(TL):
    x = X0 + k * step
    up = k % 2 == 0
    o.append(f'<div{rise(od)} style="position:absolute;left:{x - 13:.0f}px;top:{LY - 13}px;width:26px;height:26px;border-radius:50%;background:{c};border:4px solid #F6F5F1"></div>')
    o.append(svgp(f"M{x:.0f},{LY - 16 if up else LY + 16} L{x:.0f},{LY - 70 if up else LY + 70}", c, 3, od))
    ty = LY - 250 if up else LY + 84
    o.append(f'<div{rise(od)} style="position:absolute;left:{x - 110:.0f}px;top:{ty}px;width:220px;height:166px;display:flex;flex-direction:column;justify-content:{"flex-end" if up else "flex-start"};align-items:center;text-align:center;gap:6px">'
             + p(f"font-size:30px;font-weight:900;color:{c}", str(yr)) + p(f"font-size:25px;font-weight:700;line-height:1.25;color:{INK};word-break:keep-all", e(t))
             + p(f"font-size:20px;line-height:1.3;color:{SUB};word-break:keep-all", e(s)) + '</div>')
ERA = [(X0 - 30, X0 + 0.5 * step, "문서", GRAY, 1), (X0 + 0.5 * step, X0 + 3.5 * step, "직접 고치기", IMP, 2), (X0 + 3.5 * step, X0 + 4.5 * step, "잇기", SLATE, 3), (X0 + 4.5 * step, X1 + 30, "설명하기", DEC, 4)]
for a_, b_, t, c, od in ERA:
    o.append(f'<div{fade(od)} style="position:absolute;left:{a_ + 6:.0f}px;top:850px;width:{b_ - a_ - 12:.0f}px;height:8px;border-radius:4px;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{a_:.0f}px;top:872px;width:{b_ - a_:.0f}px;text-align:center;font-size:26px;font-weight:700;color:{c};white-space:nowrap", t, fade(od)))
W("timeline", o, "웹 화면을 바꾸는 방법이 어떻게 바뀌어 왔는지 봐요. 1991년 첫 웹 페이지는 글과 링크만 있는 문서였어요. 1995년 JavaScript가 나오면서 페이지 안에서 코드가 돌기 시작했고, 2005년 무렵 Ajax라는 이름으로 새로고침 없이 서버에서 데이터를 받아 화면 일부를 바꾸는 방법이 퍼졌어요. 2006년 jQuery는 고르고 고치는 코드를 짧게 만들었어요. 여기까지가 직접 고치는 시대예요. 2010년 AngularJS와 Backbone은 데이터와 화면을 이어 주는 방법을 들고 나왔어요. 2013년 Facebook이 React를 공개하면서 화면을 설명하는 방법이 퍼졌고, 2014년 Vue도 같은 생각을 다른 모양으로 담았어요. 2019년 Hooks로 함수 컴포넌트가 state를 갖게 됐고, 2024년 나온 React 19가 수업에서 쓰는 버전이에요. 연도는 처음 공개된 해예요.")

o = [sec("jquery")] + head(P3, "jQuery: 고르고 고치기를 짧게 만들었어요")
c1, h1 = codecard(96, 210, 840, 'document.querySelector("#badge").textContent = "2잔";\ndocument.querySelector("#total").textContent = "합계 9500원";', 21, "자바스크립트 8강에서 쓴 방법", IMP)
c2, h2 = codecard(984, 210, 840, '$("#badge").text("2잔");\n$("#total").text("합계 9500원");', 21, "jQuery (2006, 참고, 읽기만)", IMP)
o += [c1, c2]
o.append(arrow(944, 210 + h1 / 2, 976, 210 + h1 / 2, IMP, None, 4))
YQ = 210 + max(h1, h2) + 60
o.append(card(96, YQ, 840, 330, p(f"font-size:30px;font-weight:700;color:{GR}", "풀어 준 것")
              + "".join(p(f"margin-top:20px;font-size:28px;line-height:1.45;color:{INK}", "· " + t) for t in ["브라우저마다 달랐던 DOM 코드를 한 가지로", "긴 이름을 짧게, 여러 요소를 한 번에"]), GR, rise(1), left_bar=True))
o.append(card(984, YQ, 840, 330, p(f"font-size:30px;font-weight:700;color:{BAD}", "그대로 남은 것")
              + "".join(p(f"margin-top:20px;font-size:28px;line-height:1.45;color:{INK}", "· " + t) for t in ["어디를 고칠지는 여전히 사람이 기억해요", "1파트의 20곳은 짧아졌을 뿐 그대로예요"]), BAD, rise(2), left_bar=True))
o.append(underline(3, 1030, 1560, YQ + 140, BAD, 5))
W("jquery", o, "2006년에 나온 jQuery는 오랫동안 웹 개발의 기본 도구였어요. 왼쪽은 자바스크립트 8강에서 배운 querySelector와 textContent, 오른쪽은 같은 일을 jQuery로 적은 코드예요. 달러 기호로 요소를 고르고 text로 글자를 바꿔요. 이 코드는 읽기만 하고 따라 치지 않아요. jQuery가 풀어 준 것은 두 가지예요. 그때는 브라우저마다 DOM 코드가 달라서 같은 일을 여러 번 적어야 했는데, jQuery가 한 가지로 맞춰 줬어요. 그리고 긴 이름을 짧게 만들었어요. 하지만 어디를 고칠지 기억하는 일은 그대로였어요. 코드는 짧아졌지만 1파트의 20곳은 그대로 남았어요.")

o = [sec("bind")] + head(P3, "2010년 무렵: 데이터와 화면을 서로 잇자")
MD = [("메시지 목록", 260), ("안 읽은 수", 450), ("대화방 정보", 640)]
VW = [("위쪽 알림 숫자", 260), ("채팅 창", 450), ("메시지 화면", 640)]
for t, y in MD:
    o.append(nbox(96, y, 300, 110, t, STC, None, None, fs=28))
for t, y in VW:
    o.append(nbox(800, y, 300, 110, t, UIC, None, None, fs=28))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:26px;font-weight:700;color:{STC}", "데이터"))
o.append(p(f"position:absolute;left:800px;top:200px;font-size:26px;font-weight:700;color:{UIC}", "화면"))
PAIRS = [(0, 0), (0, 2), (1, 0), (1, 1), (2, 1), (1, 2), (2, 0)]
for k, (a_, b_) in enumerate(PAIRS):
    ya, yb = MD[a_][1] + 55, VW[b_][1] + 55
    o.append(svgp(f"M404,{ya} C600,{ya} 600,{yb} 792,{yb}", SLATE, 3, 1 + (k > 2), extra=' marker-start="url(#ah)" marker-end="url(#ah)"').replace("<path", '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#3F5873"/></marker></defs><path', 1))
o.append(p(f"position:absolute;left:96px;top:800px;width:1004px;font-size:28px;line-height:1.5;color:{INK}", f'한쪽을 바꾸면 이어진 쪽이 저절로 바뀌고, 그 변화가 또 다른 곳을 바꿔요. 앱이 커지면 <b style="color:{BAD}">누가 이 값을 바꿨는지</b> 따라가기 어려워요', rise(3)))
o.append(card(1180, 240, 644, 600, p(f"font-size:24px;font-weight:700;color:{SLATE}", "실제로 있었던 일")
              + p(f"margin-top:22px;font-size:30px;font-weight:700;line-height:1.45;color:{INK}", "Facebook 채팅의<br>안 읽은 메시지 숫자")
              + p(f"margin-top:22px;font-size:26px;line-height:1.6;color:{INK};word-break:keep-all", "다 읽었는데도 숫자가 다시 떠요. 고쳐도 이 버그가 또 돌아왔어요.")
              + p(f"margin-top:16px;font-size:26px;line-height:1.6;color:{INK}", f'2014년 Facebook은 이 일을 예로 들며 <b style="color:{DEC}">데이터가 한 방향으로만 흐르는 구조</b>를 발표했어요.')
              + p(f"margin-top:22px;font-size:22px;color:{GRAY}", "Facebook F8 2014 발표 · Flux"), SLATE, rise(4), left_bar=True))
W("bind", o, "2010년 무렵 AngularJS 같은 도구는 다른 길을 냈어요. 데이터와 화면을 이어 두면, 데이터가 바뀌면 화면이, 화면이 바뀌면 데이터가 저절로 바뀌게 했어요. 이것을 양방향 연결이라고 불러요. 작은 앱에서는 아주 편했어요. 그런데 앱이 커지면 이 줄이 얽혀요. 하나를 바꾸면 이어진 곳이 바뀌고, 그 변화가 또 다른 곳을 바꿔요. 오른쪽은 실제로 있었던 일이에요. Facebook 채팅에서 메시지를 다 읽었는데도 안 읽은 숫자가 다시 뜨는 버그가 고쳐도 계속 돌아왔다고 해요. 2014년 Facebook은 이 일을 예로 들면서 데이터가 한 방향으로만 흐르는 구조인 Flux를 발표했어요. React의 단방향 흐름이 같은 생각이에요. 4파트에서 다시 봐요.")

o = [sec("redraw")] + head(P3, "그럼 바뀔 때마다 통째로 다시 그리면 어떨까요?")
SR = "search/main.js"
a2 = line_of(SR, "function render")
e4 = fed(SR, a2, a2 + 11, top=200, w=1020, fs=24)
o.append(e4.html())
o.append(e4.lsp(1, e4.find("app.innerHTML"), 4, bar=DEC))
o.append(tag(e4.left + 40, e4.top + e4.h + 34, "keyword가 바뀔 때마다 화면 전체를 글자로 다시 적어요", DEC, 1, 26, lead=False))
o.append(lspot_off(2))
b4 = Browser(1196, 200, 628, "search-2", url="127.0.0.1:3000/search/index.html", h_css=172)
o.append(b4.html())
xi, yi, wi, hi = b4.rect(r_of("search-2", "input"), 0)
o.append(box(2, xi, yi, wi, hi, BAD, 4, 10))
o.append(tag(1196, b4.top + b4.h + 46, "모카를 쳤는데 모만 남았어요", BAD, 2, 26, lead=False))
o.append(console(1196, b4.top + b4.h + 100, 628, [("info", "> document.activeElement", ""), ("info", f"<{SH['search-2']['active']}>", "")], 22, attrs=rise(3)))
o.append(tag(1196, b4.top + b4.h + 300, "커서가 입력칸을 떠났어요", BAD, 3, 26, lead=False))
o.append(why("innerHTML은 화면을 글자 한 번으로 통째로 다시 적어서, 고칠 곳을 기억하지 않아도 돼요", 1))
W("redraw", o, "고칠 곳을 기억하기 싫으면 이렇게 생각할 수도 있어요. 데이터가 바뀔 때마다 화면 전체를 처음부터 다시 그리면 되잖아요. 실제로 그렇게 만든 메뉴 찾기예요. render 함수가 innerHTML로 입력칸과 목록을 글자 한 번에 다시 적어요. innerHTML은 자바스크립트 8강에서 이름만 본 기능으로, 요소 안을 HTML 글자로 통째로 바꿔요. 고칠 곳을 기억할 필요가 없으니 화면 = f(state)와 닮았어요. 자바스크립트 9강 27쪽의 render도 같은 생각인데, 거기서는 글자 두 줄만 고쳐서 문제가 없었어요. 여기서는 입력칸까지 다시 만들어요. 그래서 입력칸에 모카를 쳐 보면 모만 남아요. 모를 치는 순간 render가 입력칸까지 새로 만들어서, 쓰던 입력칸이 사라지고 커서도 함께 사라져요. Console에서 document.activeElement를 보면 입력칸이 아니라 body예요. 카는 어디에도 들어가지 않았어요. 이 화면은 모를 한 번에 넣어 찍었어요. 키보드로 한글을 직접 치면 첫 자음 ㅁ에서 이미 입력칸이 바뀌어 ㅁ만 남고 목록은 비어요. 화면 전체를 매번 새로 만들면 느리기도 해요." + PRET + SHOT)

o = [sec("answer")] + head(P3, "React의 답: 설명은 통째로, 고치기는 조금만")
o.append(card(96, 210, 700, 250, p(f"font-size:28px;font-weight:700;color:{DEC}", "통째로 다시 그리기에서 가져온 것")
              + p(f"margin-top:20px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", "매번 화면 전체를 설명해요")
              + p(f"margin-top:12px;font-size:24px;color:{SUB}", "고칠 곳을 기억하지 않아요"), DEC, rise(1), left_bar=True))
o.append(card(96, 500, 700, 250, p(f"font-size:28px;font-weight:700;color:{IMP}", "직접 고치기에서 가져온 것")
              + p(f"margin-top:20px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", "실제 DOM은 바뀐 곳만 고쳐요")
              + p(f"margin-top:12px;font-size:24px;color:{SUB}", "입력칸과 커서가 그대로 남아요"), IMP, rise(2), left_bar=True))
o.append(svgp("M806,335 C880,335 880,480 940,480", DEC, 5, 3, wipe=True))
o.append(svgp("M806,625 C880,625 880,480 940,480", IMP, 5, 3, wipe=True))
o.append(nbox(950, 410, 260, 140, "React", RC, None, 3, fs=44))
b5 = Browser(1260, 300, 564, "react-2", url="127.0.0.1:3000/react/index.html", h_css=172)
o.append(b5.html().replace("<div", f"<div{rise(4)}", 1))
xr, yr, wr, hr = b5.rect(r_of("react-2", "input"), 0)
o.append(box(5, xr, yr, wr, hr, DEC, 4, 10))
o.append(tag(1260, b5.top + b5.h + 46, "모카가 다 들어가고 커서도 그대로예요", DEC, 5, 26, lead=False))
o.append(console(1260, b5.top + b5.h + 100, 564, [("info", "> document.activeElement", ""), ("info", f"<{SH['react-2']['active']} placeholder=\"메뉴 이름\">", "")], 22, attrs=rise(5)))
o.append(p(f"position:absolute;left:96px;top:820px;width:1728px;font-size:30px;line-height:1.5;color:{INK}", f'쓰기는 <b style="color:{DEC}">통째로 다시 그리기</b>처럼 쉽고, 결과는 <b style="color:{IMP}">직접 고치기</b>처럼 가벼워요', rise(6)))
W("answer", o, "React는 두 방법의 좋은 점만 모았어요. 통째로 다시 그리기에서는 매번 화면 전체를 설명하는 방법을 가져왔어요. 그래서 우리는 고칠 곳을 기억하지 않아요. 직접 고치기에서는 실제 DOM은 바뀐 곳만 고친다는 점을 가져왔어요. 2파트에서 본 비교가 이 일을 해요. 같은 메뉴 찾기를 React로 만들고 모카를 쳐 봤어요. 입력칸이 새로 만들어지지 않으니 모카가 다 들어가고, document.activeElement도 입력칸 그대로예요. 쓰기는 통째로 다시 그리기처럼 쉽고, 결과는 직접 고치기처럼 가벼워요. 2013년에 React가 처음 공개됐을 때 사람들을 놀라게 한 생각이 이거예요." + SHOT + REACTN)
