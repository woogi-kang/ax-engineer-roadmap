# Slides of the component deck (85), part 4 to the end, then the toc and deck.json.

# =====================================================================================================================
# Part 4: how much to split
# =====================================================================================================================
P4 = "4. 얼마나 나눌까요"
o = [sec("under")] + head(P4, "하나도 안 나누면 App.tsx 한 파일이 계속 길어져요")
eu = ed("under", top=190, w=1180, fs=15, lh=1.3)
o.append(eu.html())
for k in range(3):
    o.append(eu.tint(1, eu.find("<button", k), 3, BTN, 0.30))
fi = eu.find("<footer")
o.append(eu.tint(2, fi, 3, FTR, 0.30))
PROB = [("1", "같은 버튼 코드가 세 군데", "고칠 때 하나를 빠뜨려요 (4쪽)", BTN, 1),
        ("2", "꼬리말을 고치려면 끝까지 내려가요", "메뉴가 늘수록 더 멀어져요", FTR, 2),
        ("3", "두 사람이 같은 파일을 고쳐요", "터미널과 Git 7강에서 본 충돌이 자주 나요", RED, 3)]
for k, (n_, a_, b_, c, od) in enumerate(PROB):
    y = 230 + k * 220
    o.append(f'<div{rise(od)} data-dimgroup="under" style="position:absolute;left:1340px;top:{y}px;width:484px;display:flex;flex-direction:row;gap:22px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:30px;font-weight:900;line-height:56px;text-align:center", n_)
             + '<div>' + p(f"font-size:30px;font-weight:700;line-height:1.35;color:{INK};word-break:keep-all", e(a_)) + p(f"margin-top:8px;font-size:25px;line-height:1.4;color:{SUB};word-break:keep-all", e(b_)) + '</div></div>')
W("under", o, f"먼저 하나도 안 나눈 경우예요. 머리말, 카드 세 장, 꼬리말이 App.tsx 한 파일에 다 들어 있어요. 지금은 {len(eu.lines)}줄이지만 메뉴가 열 개, 스무 개가 되면 몇백 줄이 돼요. 첫째, 같은 버튼 코드가 여러 군데라서 고칠 때 하나를 빠뜨리기 쉬워요. 둘째, 꼬리말 한 줄을 고치려 해도 파일 끝까지 내려가서 찾아야 해요. 셋째, 팀에서 두 사람이 같은 App.tsx를 고치면 터미널과 Git 7강의 팀 레포에서 본 충돌이 자주 나요. 화면을 나눠 파일로 두면 각자 자기 파일을 고치니 부딪힐 일이 줄어요." + PRET)

o = [sec("over")] + head(P4, "너무 잘게 나누면 담기 두 글자를 보려고 파일 다섯 개를 열어요")
OVER = sorted(f.split("/")[1] for f in ST["over"]["files"] if f.startswith("components/"))
chain = ["MenuList.tsx", "AmericanoCard.tsx", "OrderButton.tsx", "ButtonText.tsx"]
items = [(0, "src", "open", None), (1, "components", "open", None)] + [(2, f, "tsx", (RED if f == "ButtonText.tsx" else BTN) if f in chain else None) for f in OVER] + [(1, "App.tsx", "tsx", BTN)]
xo, yso, xoh = explorer(96, 190, 520, items, fs=22, rowh=38)
o.append(xo)
o.append(sat_label(96, 190 + xoh + 14, f"components 안에 파일 {len(OVER)}개", GRAY))
# chain of files
CX = 700
steps = ["App.tsx"] + chain
for k, f in enumerate(steps):
    y = 200 + k * 92
    c = RED if f == "ButtonText.tsx" else (APP if f == "App.tsx" else BTN)
    o.append(chip(CX, y, e(f), c, rise(1) + DELAY(k * 120), fs=26))
    if k:
        o.append(arrow(CX + 40, y - 34, CX + 40, y - 6, c, 1, 3, 12))
eb = ed("over", "components/ButtonText.tsx", left=1130, top=200, w=694, fs=26)
eb.attrs = rise(2)
o.append(eb.html())
o.append(eb.boxw(2, 1, "<>담기</>", RED))
o.append(tag(1130, eb.top + eb.h + 40, "담기 두 글자만 든 파일", RED, 2, 28, lead=False))
bo = Browser(1130, eb.top + eb.h + 110, 300, "over", h_css=300)
bo.attrs = rise(3)
o.append(bo.html())
o.append(note(1460, eb.top + eb.h + 120, 364, "화면은 나누기 전과 똑같아요. 잘게 나눈다고 화면이 좋아지지는 않아요.", SUB, 24, rise(3)))
W("over", o, f"반대로 너무 잘게 나눈 경우예요. 제목은 Title, 영업시간은 Hours, 주소와 전화번호도 각자 파일, 카드도 메뉴마다 파일, 버튼 안의 담기 두 글자까지 ButtonText라는 파일로 뺐어요. components 안에 파일이 {len(OVER)}개예요. 화면은 똑같이 나와요. 그런데 버튼 글자를 바꾸려면 App.tsx에서 MenuList, AmericanoCard, OrderButton을 거쳐 ButtonText까지 파일을 다섯 개 열어야 해요. 한 번만 쓰고 따로 부를 이름도 마땅치 않은 조각까지 나누면 오히려 찾기 어려워져요." + SHOT + PRET)

o = [sec("right")] + head(P4, "두 번 이상 쓰거나, 이름 붙일 만한 덩어리면 나눠요")
COLS = [("안 나눔", ["App.tsx"], GRAY, "파일 1개"),
        ("알맞게", ["Header.tsx", "MenuList.tsx", "OrderButton.tsx", "Footer.tsx", "App.tsx"], GR, "파일 5개"),
        ("너무 잘게", [f for f in OVER] + ["App.tsx"], RED, f"파일 {len(OVER) + 1}개")]
for k, (t_, fs_, c, cnt) in enumerate(COLS):
    x = 96 + k * 590
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:{x}px;top:200px;width:550px;height:640px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:{4 if k == 1 else 2}px solid {c if k == 1 else LINE};padding:26px 30px">'
             + p(f"font-size:34px;font-weight:900;color:{c}", e(t_)) + p(f"margin-top:4px;font-size:24px;color:{SUB}", e(cnt))
             + '<div style="margin-top:18px;display:flex;flex-direction:column;gap:2px">'
             + "".join(p(f"font-family:{MONO};font-size:{22 if len(fs_) > 8 else 26}px;line-height:1.5;color:{COMP_COL.get(f[:-4], INK) if k == 1 else INK}", e(f)) for f in fs_) + '</div></div>')
o.append(p(f"position:absolute;left:96px;top:870px;width:1728px;font-size:30px;line-height:1.5;color:{INK}",
           f'셋 다 같은 화면이에요. <span style="color:{BTN};font-weight:700">OrderButton</span>은 세 번 쓰고, <span style="color:{HDR};font-weight:700">Header</span> <span style="color:{MNU};font-weight:700">MenuList</span> <span style="color:{FTR};font-weight:700">Footer</span>는 이름만 봐도 무엇인지 알아요', rise(2)))
W("right", o, "세 프로젝트를 나란히 놓았어요. 셋 다 같은 화면을 만들어요. 다른 건 파일을 나눈 방법뿐이에요. 기준은 두 가지예요. 두 번 이상 쓰는 조각이면 나눠요. OrderButton이 그래요. 한 번만 써도 이름 붙일 만한 덩어리면 나눠요. Header, MenuList, Footer는 이름만 봐도 화면 어디인지 알 수 있어요. 담기 두 글자나 주소 한 줄처럼 한 번만 쓰고 따로 부를 이름도 애매한 조각은 그대로 둬요. 처음부터 완벽하게 나눌 필요는 없어요. 같은 코드를 두 번째로 복사하려는 순간이 나눌 때예요.")

o = [sec("rule")] + head(P4, "나눌지 말지 두 가지만 물어봐요")
Q = [("두 번 이상 쓰나요?", 260, BTN), ("이름만 봐도 무엇인지 알 만한 덩어리인가요?", 520, BL)]
for k, (q, y, c) in enumerate(Q):
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:760px;height:130px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c};font-size:32px;font-weight:700;line-height:1.35;color:{INK};padding:0 30px;display:flex;align-items:center;word-break:keep-all", e(q), rise(1 + k)))
    o.append(arrow(856, y + 65, 1080, y + 65, GR, 1 + k, 5))
    o.append(p(f"position:absolute;left:900px;top:{y + 12}px;font-size:26px;font-weight:700;color:{GR}", "예", fade(1 + k)))
o.append(arrow(476, 390, 476, 520, GRAY, 2, 5))
o.append(p(f"position:absolute;left:500px;top:430px;font-size:26px;font-weight:700;color:{GRAY}", "아니요", fade(2)))
o.append(arrow(476, 650, 476, 790, GRAY, 3, 5))
o.append(p(f"position:absolute;left:500px;top:690px;font-size:26px;font-weight:700;color:{GRAY}", "아니요", fade(3)))
o.append(p(f"position:absolute;left:1100px;top:260px;width:724px;height:390px;box-sizing:border-box;border-radius:16px;background:#EDF7F0;border:3px solid {GR};padding:26px 32px;font-size:34px;font-weight:900;color:{GR}", "나눠요", rise(1)))
for k, (nm, od, x, y) in enumerate([("OrderButton", 1, 1132, 350), ("Header", 2, 1132, 556), ("MenuList", 2, 1346, 556), ("Footer", 2, 1592, 556)]):
    o.append(chip(x, y, f"&lt;{nm} /&gt;", COMP_COL[nm], rise(od) + DELAY(k * 80), fs=26))
o.append(p(f"position:absolute;left:96px;top:790px;width:760px;height:130px;box-sizing:border-box;border-radius:16px;background:#F1F0EC;border:3px solid {GRAY};padding:0 30px;display:flex;align-items:center;font-size:34px;font-weight:900;color:{GRAY}", "그대로 둬요", rise(3)))
for k, nm in enumerate(["담기 두 글자", "주소 한 줄", "제목 한 줄"]):
    o.append(chip(900 + k * 300, 820, e(nm), GRAY, rise(3) + DELAY(k * 80), fs=26, mono=False))
W("rule", o, "나눌지 말지 망설여질 때 두 가지를 차례로 물어봐요. 먼저 두 번 이상 쓰나요? 그렇다면 나눠요. 담기 버튼이 그래요. 한 번만 쓴다면 다음 질문이에요. 이름만 봐도 무엇인지 알 만한 덩어리인가요? 머리말, 메뉴 목록, 꼬리말처럼 화면의 한 구역이면 나눠요. 둘 다 아니면 그대로 둬요. 담기 두 글자, 주소 한 줄, 제목 한 줄은 지금 있는 컴포넌트 안에 두는 게 읽기 편해요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
P5 = "5. 오류와 함정"


def fixline(x, y, w, code, order, color=GR, label="고친 줄", fs=26):
    return (p(f"position:absolute;left:{x}px;top:{y}px;font-size:24px;font-weight:700;color:{color}", e(label), rise(order))
            + p(f"position:absolute;left:{x}px;top:{y + 38}px;width:{w}px;box-sizing:border-box;padding:14px 22px;border-radius:12px;background:#FFFFFF;border:3px solid {color};font-family:{MONO};font-size:{fs}px;white-space:pre", light(code), rise(order)))


o = [sec("epath")] + head(P5, "파일 이름을 틀리면 Vite가 빨간 화면을 띄워요")
msg, code, *_ = tsc_msg("e_path")
ea = ed("e_path", a=0, b=3, top=196, w=900, fs=24, squig={0: '"./components/Heder"'})
o.append(ea.html())
o.append(hover(96 + 200, ea.top + ea.h - 8, 900 - 200, msg, code, 2, 20))
vh, vimg = vite_overlay(1050, 196, 774, "e_path", rise(1))
o.append(vimg)
o.append(sat_label(1050, 196 + vh + 14, "브라우저 화면 (localhost:5173)", GRAY, rise(1)))
o.append(fixline(96, 700, 900, 'import Header from "./components/Header";', 3))
o.append(tag(1050, 760, "Header.tsx를 Heder로 잘못 적었어요", RED, 3, 28, lead=False))
o.append(tag(1050, 806, "파일 이름은 대소문자까지 똑같이", INK, 3, 28, lead=False))
W("epath", o, "App.tsx에서 Header를 Heder로 잘못 적었어요. 저장하면 브라우저에 Vite가 빨간 화면을 띄워요. Failed to resolve import는 import한 파일을 찾지 못했다는 뜻이에요. 뒤에 Does the file exist?라고 파일이 있는지 물어봐요. VS Code에서도 그 경로 아래에 빨간 물결 밑줄이 생기고, 마우스를 올리면 Cannot find module이라고 알려 줘요. 경로를 고치고 저장하면 빨간 화면은 저절로 사라져요. 파일 이름은 대소문자까지 똑같이 적어요. Mac과 Windows는 header.tsx라고 적어도 찾는 경우가 있지만, 리눅스 서버에 올리면 못 찾아요." + VITE + TSC)

o = [sec("epath2")] + head(P5, "경로는 import를 적은 파일의 폴더에서 출발해요")
ea2 = ed("e_path2", "components/MenuList.tsx", a=0, b=3, top=196, w=1000, fs=24, squig={0: '"./components/OrderButton"'})
o.append(ea2.html())
vh2, vimg2 = vite_overlay(96, ea2.top + ea2.h + 30, 1000, "e_path2", rise(1))
o.append(vimg2)
xe, yse, xeh = explorer(1160, 196, 664, [(0, "src", "open", None), (1, "components", "open", MNU), (2, "MenuList.tsx", "tsx", MNU), (2, "OrderButton.tsx", "tsx", BTN), (2, "components/OrderButton (없는 길)", "file", RED), (1, "App.tsx", "tsx", None)], fs=24)
o.append(f'<div{rise(2)}>' + xe + '</div>')
o.append(tag(1160, 196 + xeh + 40, "components 안에서 또 components를 찾았어요", RED, 2, 26, lead=False))
o.append(fixline(1160, 196 + xeh + 100, 664, 'import OrderButton from "./OrderButton";', 3, fs=22))
W("epath2", o, "이번에는 MenuList.tsx에서 OrderButton을 가져올 때 App.tsx에서 쓰던 경로를 그대로 복사했어요. 같은 빨간 화면이 떠요. 점 슬래시는 MenuList.tsx가 있는 components 폴더에서 출발해요. 그래서 components 폴더 안에서 또 components 폴더를 찾다가 없다고 하는 거예요. MenuList.tsx와 OrderButton.tsx는 같은 폴더에 있으니 \"./OrderButton\"으로 고쳐요. 경로를 복사해 올 때는 어느 파일에서 부르는지 먼저 봐요." + VITE)

o = [sec("enoexport")] + head(P5, "export default를 빠뜨리면 저장해도 화면이 그대로예요")
en_ = ed("e_noexport", "components/OrderButton.tsx", top=196, w=900, fs=24)
o.append(en_.html())
o.append(tag(96, en_.top + en_.h + 34, "맨 아래 export default OrderButton; 줄이 없어요", RED, 1, 28, lead=False))
msg, code, *_ = tsc_msg("e_noexport", "src/components/MenuList")
o.append(note(96, en_.top + en_.h + 90, 900, "MenuList.tsx의 import 줄에 빨간 밑줄:", SUB, 24, rise(3)))
o.append(hover(96, en_.top + en_.h + 136, 900, msg, code, 3, 20))
# 저장만 했을 때의 Console 줄은 Vite 8.4.5에서 npm run dev를 켜 둔 채 저장해서 얻은 메시지예요.
RELOAD = "[vite] Failed to reload /src/components/OrderButton.tsx. This could be due to syntax errors or importing non-existent modules. (see errors above)"
o.append(tag(1050, 214, "1. 저장하면: 고치기 전 화면이 그대로 있어요", RED, 1, 28, lead=False))
bs = Browser(1050, 246, 774, "split", h_css=112, attrs=rise(1))
o.append(bs.html())
o.append(console(1050, 246 + bs.h + 12, 774, [("error", RELOAD, "")], 18, rise(1)))
o.append(tag(1050, 654, "2. 새로고침하면: 하얗게 비어요", RED, 2, 28, lead=False))
bn = Browser(1050, 686, 774, "e_noexport", h_css=56, attrs=rise(2))
o.append(bn.html())
errs = [("error", con_text(c), "") for c in ST["e_noexport"]["console"] if c["type"] == "pageerror"]
o.append(console(1050, 686 + bn.h + 12, 774, errs, 18, rise(2)))
W("enoexport", o, "OrderButton.tsx 맨 아래의 export default 줄을 빠뜨렸어요. 저장해도 Vite 빨간 화면은 안 나오고, 브라우저에는 고치기 전 화면이 그대로 남아 있어요. 그래서 문제가 없는 줄 알기 쉬워요. F12를 눌러 Console을 열면 Failed to reload가 보여요. 고친 파일을 다시 읽지 못했다는 뜻이에요. 그 위에 다른 빨간 줄이 하나 더 보이기도 해요. 이때 새로고침하면 화면이 하얗게 비고 does not provide an export named 'default'가 나와요. 이 파일에 대표로 내보낸 것이 없다는 뜻이에요. 페이지 전체를 읽다가 멈춰서 머리말도 꼬리말도 안 나와요. VS Code에서는 가져오는 쪽인 MenuList.tsx의 import 줄에 빨간 밑줄이 생겨요. has no default export라고 알려 줘요. 맨 아래에 export default OrderButton;을 적으면 돌아와요." + SHOT + CONS + TSC)

o = [sec("ebraces")] + head(P5, "중괄호는 내보낸 방식과 짝을 맞춰요")
CASES = [("e_named", "Footer.tsx는 export function Footer (이름 붙여 내보내기)", 'import Footer from "./components/Footer";', 'import { Footer } from "./components/Footer";', 2),
         ("e_named2", "Header.tsx는 export default function Header", 'import { Header } from "./components/Header";', 'import Header from "./components/Header";', 0)]
for k, (stt, t_, bad, good, line_i) in enumerate(CASES):
    y = 196 + k * 380
    od = 1 + k * 2
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:28px;font-weight:700;color:{FTR if k == 0 else HDR}", e(t_), rise(od)))
    o.append(p(f"position:absolute;left:96px;top:{y + 52}px;width:1000px;box-sizing:border-box;padding:12px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {RED};font-family:{MONO};font-size:25px;white-space:pre", light(bad), rise(od)))
    msg, code, *_ = tsc_msg(stt)
    o.append(hover(96, y + 130, 1000, msg, code, od, 19))
    errs = [("error", con_text(c), "") for c in ST[stt]["console"] if c["type"] == "pageerror"]
    o.append(console(1150, y + 52, 674, errs, 19, rise(od)))
    o.append(p(f"position:absolute;left:1150px;top:{y + 262}px;width:674px;box-sizing:border-box;padding:12px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {GR};font-family:{MONO};font-size:20px;white-space:pre", light(good), rise(od + 1)))
    o.append(p(f"position:absolute;left:1150px;top:{y + 224}px;font-size:22px;font-weight:700;color:{GR}", "고친 줄", rise(od + 1)))
W("ebraces", o, "중괄호를 내보낸 방식과 다르게 적은 두 경우예요. 위는 Footer를 이름 붙여 내보냈는데 중괄호 없이 가져왔어요. 아래는 Header를 export default로 내보냈는데 중괄호를 붙여 가져왔어요. 둘 다 저장만 하면 화면은 그대로고 Console에 Failed to reload가 떠요. 새로고침하면 화면이 하얗게 비고, Console에 does not provide an export named라는 오류가 나요. VS Code 빨간 밑줄 메시지는 친절해요. Did you mean to use 다음에 고친 줄을 그대로 알려 줘요. 기억할 짝은 하나예요. export default는 중괄호 없이, 이름 붙여 내보내기는 중괄호 안에." + CONS + TSC)

o = [sec("elower")] + head(P5, "이름을 소문자로 시작하면 버튼이 사라져요")
el = ed("e_lower", "components/MenuList.tsx", a=0, b=10, top=196, w=1000, fs=22, squig={8: "orderButton"}, min_fs=18, clip=True)
o.append(el.html())
o.append(el.boxw(1, 8, "<orderButton />", RED))
msg, code, *_ = tsc_msg("e_lower", "src/components/MenuList.tsx(9")
o.append(hover(96 + 120, el.top + el.h - 6, 880, msg, code, 2, 20))
bl_ = Browser(1150, 196, 674, "e_lower", h_css=330)
o.append(bl_.html())
o.append(tag(1150, 196 + bl_.h + 30, "카드에 버튼이 없어요", RED, 1, 28, lead=False))
seen, errs = set(), []
for c in ST["e_lower"]["console"]:
    if c["type"] == "error" and con_text(c) not in seen:
        seen.add(con_text(c)); errs.append(("error", con_text(c), ""))
o.append(console(1150, 196 + bl_.h + 70, 674, errs, 17, rise(3)))
o.append(fixline(96, 840, 1000, "function OrderButton() …   <OrderButton />", 4, fs=24, label="고친 모양: 만들 때도 부를 때도 대문자"))
W("elower", o, "OrderButton을 orderButton처럼 소문자로 시작하게 만들고 불렀어요. 빨간 화면은 안 뜨는데 카드에서 버튼이 사라졌어요. React는 소문자로 시작하는 태그를 div, button 같은 HTML 태그로 알아들어요. 브라우저에는 orderButton이라는 HTML 태그가 없으니 아무것도 그리지 않아요. Console에는 대문자로 시작하라는 오류가 두 가지 나요. VS Code도 그 줄에 빨간 밑줄을 긋고 JSX.IntrinsicElements, 곧 HTML 태그 목록에 orderButton이 없다고 알려 줘요. import 줄에는 빨간 밑줄이 없어요. export default로 내보낸 것은 가져오는 쪽에서 이름을 마음대로 정할 수 있어서예요. 문제는 그 이름을 태그로 쓸 때 생겨요. 함수 이름과 부르는 태그를 모두 대문자로 시작하게 고쳐요. 카드 div의 긴 className 줄은 끝을 …로 줄여 보여 줘요." + SHOT + CONS + TSC)

o = [sec("eroots")] + head(P5, "return 안에는 바깥 태그가 하나만 있어야 해요")
raw = ST["e_roots"]["files"]["components/Header.tsx"].rstrip("\n").split("\n")
er = Ed(96, 196, 900, raw, fname="Header.tsx", fs=21, path="my-cafe › src › components › Header.tsx", squig={2: "<h1"})
o.append(er.html())
o.append(er.tint(1, 2, 2, RED, 0.20))
o.append(tag(er.left, er.top + er.h + 30, "h1과 p가 나란히, 감싸는 태그가 없어요", RED, 1, 26, lead=False))
vh3, vimg3 = vite_overlay(1040, 196, 784, "e_roots", rise(2))
o.append(vimg3)
efx = ed("e_roots_fix", "components/Header.tsx", top=er.top + er.h + 120, w=900, fs=18)
efx.attrs = rise(3)
o.append(sat_label(96, efx.top - 36, "고친 모양: 빈 태그 <> </>로 감싸기", GR, rise(3)))
o.append(efx.html())
o.append(efx.boxw(3, 2, "<>", GR))
o.append(efx.boxw(3, len(efx.lines) - 3, "</>", GR))
o.append(note(1040, 196 + vh3 + 30, 784, "&lt;header&gt; &lt;/header&gt;로 감싸도 돼요. 화면에 태그를 더 만들기 싫으면 빈 태그 &lt;&gt; &lt;/&gt;를 써요.", SUB, 24, rise(3)))
W("eroots", o, "Header에서 header 태그를 지우고 h1과 p를 나란히 돌려주게 했어요. 저장하면 Prettier가 정리를 못 하고, 브라우저에는 빨간 화면이 떠요. Adjacent JSX elements must be wrapped in an enclosing tag는 나란히 있는 JSX를 감싸는 태그 하나로 묶으라는 뜻이에요. return은 값을 하나만 돌려줄 수 있어서, 화면 조각도 바깥 태그가 하나여야 해요. header나 div로 감싸도 되고, 화면에 태그를 더 만들고 싶지 않으면 아래처럼 빈 태그 <> </>로 감싸요. 빈 태그를 Fragment라고 불러요. 빨간 화면 아래의 Help에도 같은 방법이 적혀 있어요." + VITE + PRET)

o = [sec("enoreturn")] + head(P5, "return을 빼면 오류 화면 없이 머리말만 안 보여요")
enr = ed("e_noreturn", "components/Header.tsx", top=196, w=1000, fs=24)
o.append(enr.html())
o.append(enr.tint(1, 1, 1, RED, 0.24))
o.append(tag(enr.end(1) + 40, enr.cy(1), "return이 없어요", RED, 1, 26))
msg, code, *_ = tsc_msg("e_noreturn")
o.append(note(96, enr.top + enr.h + 30, 1000, "App.tsx의 &lt;Header /&gt;에 빨간 밑줄:", SUB, 24, rise(3)))
o.append(hover(96, enr.top + enr.h + 74, 1000, msg, code, 3, 19))
bnr = Browser(1150, 196, 674, "e_noreturn", h_css=420)
o.append(bnr.html())
h1r = dom("split")["header"][0]["rect"]
o.append(box(2, *bnr.rect([h1r[0], h1r[1], h1r[2], 22], 2), RED, 4, 10))
o.append(tag(1150, 196 + bnr.h + 34, "머리말 자리가 비었어요. Console도 조용해요", RED, 2, 26, lead=False))
o.append(fixline(1150, 196 + bnr.h + 90, 674, "return (\n  <header> … </header>\n);", 4, fs=22))
W("enoreturn", o, "Header 함수에서 return을 빠뜨렸어요. 함수는 돌아가지만 아무것도 돌려주지 않아요. 그래서 머리말 자리만 비고, 빨간 화면도 Console 오류도 없어요. 이런 실수는 VS Code 빨간 밑줄로 찾아요. App.tsx의 <Header /> 아래에 밑줄이 생기고, 돌려주는 값이 void, 곧 없음이라서 컴포넌트로 쓸 수 없다고 알려 줘요. 자바스크립트 4강에서 return이 없는 함수는 undefined를 돌려준다고 배웠어요. 컴포넌트도 똑같아요. return 뒤 괄호 안에 화면 조각을 적어요." + SHOT + TSC)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"
o = [sec("xbanner")] + head(P6, "오늘의 추천 띠를 머리말 아래에 끼워 넣어요")
etb = ed("x_banner", "components/TodayBanner.tsx", top=196, w=1180, fs=17, lh=1.35)
o.append(etb.html())
eta = ed("x_banner", top=etb.top + etb.h + 24, w=1180, fs=17, lh=1.35)
eta.attrs = rise(1)
o.append(eta.html())
o.append(eta.tint(1, 1, 1, BAN, 0.30))
o.append(eta.tint(1, eta.find("<TodayBanner />"), 1, BAN, 0.30))
o.append(tag(eta.end(1) + 30, eta.cy(1), "가져오고", BAN, 1, 24))
o.append(tag(eta.end(eta.find("<TodayBanner />")) + 30, eta.cy(eta.find("<TodayBanner />")), "끼우고 싶은 자리에 한 줄", BAN, 1, 24))
bxb = Browser(1330, 196, 494, "x_banner", h_css=430)
o.append(bxb.html())
pb = [q for q in dom("x_banner")["p"] if "추천" in q["text"]][0]
o.append(box(2, *bxb.rect(pb["rect"], 5), BAN, 4, 12))
o.append(tag(1330, 196 + bxb.h + 34, "새 파일 하나와 App.tsx 두 줄", BAN, 2, 28, lead=False))
W("xbanner", o, "가게에서 오늘의 추천을 머리말 바로 아래에 띄워 달라고 해요. components에 TodayBanner.tsx를 새로 만들고 띠 하나를 돌려주는 함수를 export default로 내보내요. App.tsx에서는 맨 위에 import 한 줄, return 안에서 <Header />와 <MenuList /> 사이에 <TodayBanner /> 한 줄을 넣어요. App.tsx의 return이 화면 순서 그대로라서 어디에 끼울지 바로 보여요. 띠를 메뉴 아래로 옮기고 싶으면 그 한 줄만 옮기면 돼요." + SHOT + PRET)

o = [sec("xdessert")] + head(P6, "디저트 목록도 같은 담기 버튼을 가져다 써요")
ed_ = ed("x_dessert", "components/DessertList.tsx", a=0, b=13, top=196, w=1060, fs=20, min_fs=18, clip=True)
o.append(ed_.html())
o.append(ed_.boxw(1, 0, 'import OrderButton from "./OrderButton";', BTN))
o.append(ed_.boxw(1, ed_.find("<OrderButton />"), "<OrderButton />", BTN))
xd, ysd, xdh = explorer(96, ed_.top + ed_.h + 30, 620, [(0, "components", "open", None), (1, "DessertList.tsx", "tsx", DES), (1, "MenuList.tsx", "tsx", MNU), (1, "OrderButton.tsx", "tsx", BTN)], fs=22, rowh=40)
o.append(f'<div{rise(2)}>' + xd + '</div>')
o.append(note(760, ed_.top + ed_.h + 60, 400, "OrderButton.tsx 하나를 두 목록이 같이 써요. 전체 코드는 README의 더 해 보기에 있어요", BTN, 26, rise(2)))
bxd = Browser(1210, 196, 614, "x_dessert", h_css=640, y0=700)
o.append(bxd.html())
for b in dom("x_dessert")["button"]:
    x_, y_ = b["rect"][0], b["rect"][1]
    if 700 <= y_ <= 1340:
        o.append(box(3, *bxd.rect(b["rect"], 5), BTN, 4, 999))
o.append(sat_label(1210, 196 + bxd.h + 14, "화면 아래쪽 (메뉴 목록 끝과 디저트)", GRAY))
W("xdessert", o, "메뉴판에 디저트 목록을 더해요. DessertList.tsx를 만들고 치즈케이크와 쿠키 카드를 넣어요. 카드마다 담기 버튼이 필요하니 OrderButton을 가져와요. MenuList와 같은 폴더라서 경로는 \"./OrderButton\"이에요. 버튼 코드는 한 줄도 새로 적지 않았어요. App.tsx에는 DessertList를 import하고 <MenuList /> 아래에 <DessertList />를 넣었어요. 이제 담기 버튼은 메뉴 세 개와 디저트 두 개, 모두 다섯 곳에서 쓰여요. 화면에는 앞부분만 보이니, 따라 만들 때는 README의 더 해 보기에 있는 전체 코드를 봐요. 오른쪽은 화면을 아래로 내린 모습이에요. 카드 div의 긴 className 줄은 끝을 …로 줄여 보여 줘요." + SHOT + PRET)

o = [sec("xrestyle")] + head(P6, "버튼을 바꿔 달라는 요청이 와도 파일 하나만 고쳐요")
er_ = ed("x_restyle", "components/OrderButton.tsx", top=196, w=1060, fs=22)
o.append(er_.html())
for w_ in ["w-full", "bg-amber-900", "py-3"]:
    o.append(er_.under(1, 2, w_, GR, 5))
o.append(er_.under(1, 3, "담기 +", GR, 5))
o.append(note(96, er_.top + er_.h + 30, 1060, "고친 곳: 폭을 카드에 꽉 차게(w-full), 짙은 갈색(bg-amber-900), 조금 더 높게(py-3), 글자 담기 +", SUB, 26, rise(1)))
xr, ysr, xrh = explorer(96, er_.top + er_.h + 100, 1060, [(0, "components", "open", None), (1, "OrderButton.tsx", "tsx", BTN, ""), (1, "MenuList.tsx  (그대로)", "tsx", None), (1, "DessertList.tsx  (그대로)", "tsx", None)], fs=22, rowh=40)
o.append(f'<div{rise(2)}>' + xr + '</div>')
CWr = 560
bA = Browser(0, 0, CWr, "x_dessert", h_css=680, y0=120)
bB = Browser(0, 0, CWr, "x_restyle", h_css=680, y0=120)
o.append(compare("cmp-restyle", 1264, 196, CWr, bA.h, bA.html(), bB.html(), 40))
o.append(sat_label(1264, 196 + bA.h + 14, "← 고치기 전 | 고친 뒤 →", GRAY, rise(2)))
o.append(tag(96, 950, "OrderButton.tsx 한 파일을 고치니 버튼 다섯 개가 모두 바뀌었어요", GR, 3, 30, lead=False))
W("xrestyle", o, "이번에는 버튼을 카드 폭에 꽉 차는 짙은 갈색 버튼으로 바꾸고, 글자를 담기 플러스로 바꿔 달래요. 4쪽에서는 같은 요청에 세 군데를 고치다 하나를 빠뜨렸어요. 이제는 OrderButton.tsx 한 파일의 두 줄만 고쳐요. MenuList.tsx와 DessertList.tsx는 그대로예요. 오른쪽 막대를 끌어 고치기 전과 비교해 봐요. 메뉴와 디저트의 버튼 다섯 개가 모두 바뀌었어요. 컴포넌트로 나누는 가장 큰 이유가 이거예요." + SHOT + PRET)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면")
TR = [("Failed to resolve import … Does the file exist?", "경로나 파일 이름이 틀렸어요", "import를 적은 파일 자리에서 경로를 다시 세요"),
      ("does not provide an export named 'default'", "export default가 없어요", "파일 맨 아래 export default 이름;"),
      ("does not provide an export named 'Footer'", "중괄호 짝이 안 맞아요", "내보낸 방식에 맞춰 중괄호를 넣거나 빼요"),
      ("Use PascalCase for React components", "이름이 소문자로 시작해요", "함수 이름과 태그를 대문자로"),
      ("Adjacent JSX elements must be wrapped", "바깥 태그가 둘 이상이에요", "<> </>나 태그 하나로 감싸요"),
      ("OrderButton is not defined", "import 줄이 없어요", '맨 위에 import OrderButton from "./OrderButton";'),
      ("오류 없이 한 조각만 안 보여요", "return이 빠졌을 수 있어요", "VS Code 빨간 밑줄을 찾아요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    mono_a = a_[0].isascii()
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;box-sizing:border-box;padding-right:24px;font-family:{MONO if mono_a else SANS};font-size:{23 if mono_a else 27}px;font-weight:700;line-height:1.35;color:{RED}", e(a_))
                 + p(f"width:420px;box-sizing:border-box;padding-right:24px;font-size:26px;line-height:1.4;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;line-height:1.4;font-weight:700;color:{GR}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막혔을 때 보는 표예요. 빨간 화면에 Failed to resolve import가 보이면 경로를 다시 봐요. 경로는 import를 적은 파일이 있는 폴더에서 출발해요. 저장했는데 화면이 안 바뀌거나 새로고침한 화면이 하얗게 비면 F12 Console을 열어요. export named 'default'가 없다고 하면 export default를 빠뜨린 것이고, 다른 이름이 없다고 하면 중괄호 짝이 안 맞는 것이에요. OrderButton is not defined는 태그만 적고 import 줄을 빠뜨렸을 때 나와요. PascalCase는 대문자로 시작하는 이름을 말해요. 오류 없이 한 조각만 안 보이면 return을 빠뜨렸는지 VS Code 빨간 밑줄을 찾아봐요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("같은 화면 조각을 두 번 이상 써요", "컴포넌트로 만들어요", "function OrderButton() { return <button>…</button>; }", BTN),
       ("화면의 한 구역에 이름을 붙일 수 있어요", "파일로 나눠요", "src/components/Header.tsx", HDR),
       ("다른 파일이 쓰게 하고 싶어요", "export default", "export default Header;", RC),
       ("다른 파일의 컴포넌트를 쓰고 싶어요", "import", 'import Header from "./components/Header";', RC),
       ("화면에 놓고 싶어요", "태그처럼", "<Header />", APP)]
rows_ = []
for k, (when, what, code, c) in enumerate(RCP):
    rows_.append(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:28px;color:{INK}", e(when))
                 + p(f"width:320px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", light(code) if not code.startswith("src/") else e(code)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음에 배울 것")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "props: 카드 세 장은 모양이 같고 이름과 가격만 달라요. 컴포넌트에 값을 넘기면 카드 하나를 세 번 쓸 수 있어요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 같은 화면 조각을 두 번 이상 쓰면 컴포넌트로 만들어요. 화면의 한 구역에 이름을 붙일 수 있으면 파일로 나눠요. 나눈 파일은 export default로 내보내고, 쓰는 쪽에서 import로 가져와서 태그처럼 놓아요. 아직 남은 불편이 하나 있어요. 메뉴 카드 세 장은 모양이 똑같고 이름과 가격만 달라요. 그런데 오늘 배운 컴포넌트는 어디에 놓아도 같은 것만 보여 줘요. 컴포넌트에 이름과 가격을 넘기는 방법을 props라고 해요. props를 배우면 MenuCard 하나를 만들어 세 번 쓸 수 있어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "컴포넌트를 만들고 나눌 때 쓰는 줄")
CA = [("만들고 돌려주기", "function Footer() {\n  return <footer>…</footer>;\n}"), ("내보내기", "export default Footer;"),
      ("한 줄로", "export default function Header() { … }"), ("가져오기", 'import Footer from "./components/Footer";'), ("놓기", "<Footer />")]
CB = [("이름 붙여 내보내기", "export function Footer() { … }"), ("중괄호로 가져오기", 'import { Footer } from "./components/Footer";'), ("같은 폴더에서", 'import OrderButton from "./OrderButton";'),
      ("바깥 태그 하나", "return ( <> … </> );"), ("파일 자리", "src/components/이름.tsx"), ("이름", "대문자로 시작 (Header, OrderButton)"), ("나눌 때", "두 번 이상 쓰거나 이름 붙일 만한 덩어리")]


def sheet(x, title, color, rows):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 84 + 32 * b_.count("\n")
        code = b_[0].isascii() and not b_.startswith("src/") and not b_[0].isupper() or b_.startswith(("<", "}", "  ", "return"))
        body = light(b_) if code else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:230px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO if code or b_.startswith('src/') else SANS};font-size:22px;line-height:32px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "만들고 쓰기", RC, CA)
o += sheet(984, "알아 둘 것", BTN, CB)
W("cheatsheet", o, "컴포넌트를 만들고 나눌 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 만들고 내보내고 가져와서 놓는 순서, 오른쪽은 이름 붙여 내보내기와 경로, 이름 규칙, 나누는 기준이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Help", RC, "왜 나누나요", "why", "oneplace"), ("Folder", BTN, "파일로 떼어 내기", "folder", "nested"),
         ("Upload", FTR, "두 가지 내보내기", "named", "vs"), ("Scale", GR, "얼마나 나눌까요", "under", "rule"),
         ("Warning", RED, "오류와 함정", "epath", "enoreturn"), ("Star", BAN, "실제 상황", "xbanner", "xrestyle")]
SECTIONS["p2"] = {"description": "파일로 떼어 내기", "start": "folder"}
SECTIONS["p3"] = {"description": "두 가지 내보내기", "start": "named"}
SECTIONS["p4"] = {"description": "얼마나 나눌까요", "start": "under"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "epath"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "xbanner"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "miss", "big", "smallest", "oneplace", "folder", "export", "import", "split", "exportfn", "nested",
        "named", "twoways", "vs", "under", "over", "right", "rule", "epath", "epath2", "enoexport", "ebraces", "elower", "eroots", "enoreturn",
        "xbanner", "xdessert", "xrestyle", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 같은 코드를 세 번 붙였다가 한 곳을 빠뜨리는 장면에서 시작해서 가장 작은 컴포넌트를 만들어요. 2파트는 컴포넌트를 자기 파일로 옮기고 export default와 import로 이어요. 3파트는 이름 붙여 내보내기와 중괄호, 앞 챕터와의 비교예요. 4파트는 얼마나 나눌지를 안 나눈 경우, 너무 잘게 나눈 경우와 비교해 기준을 세워요. 5파트는 자주 나는 오류, 6파트는 추천 띠, 디저트 목록, 버튼 바꾸기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-07T15:00:00Z"}, "lists": "js", "title": "컴포넌트 만들기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
