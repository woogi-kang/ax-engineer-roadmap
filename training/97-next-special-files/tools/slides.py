# Slides of deck 97, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. page와 layout", "3. loading", "4. error", "5. not-found", "6. 함정과 실제 상황"


def bshot(x, y, w, shot, url, h_css=330, y0=0, tid=None, attrs=""):
    return Browser(x, y, w, shot, url=url, h_css=h_css, y0=y0, tid=tid, attrs=attrs)


def ovshot(x, y, w, shot, url, tid=None, attrs=""):
    y0, h = crop_overlay(shot)
    return Browser(x, y, w, shot, url=url, h_css=h, y0=y0, tid=tid, attrs=attrs)


def tree(x, y, w, items, fs=26, title="NEXT-CAFE", attrs="", tid=None):
    return explorer(x, y, w, items, fs=fs, title=title, attrs=attrs, tid=tid)


def tl(x0, x1, y, order_bar, segs, ticks=("0초", "1초", "2초"), lab_y=None):
    """A time axis: segs = [(from 0..1, to 0..1, color, text)], each wiped in on its own order."""
    out = [f'<div{fade(order_bar)} style="position:absolute;left:{x0}px;top:{y}px;width:{x1 - x0}px;height:20px;border-radius:10px;background:#E7E3DA"></div>']
    for k, t in enumerate(ticks):
        x = x0 + k * (x1 - x0) / (len(ticks) - 1)
        out.append(p(f"position:absolute;left:{x - 40:.0f}px;top:{y + 32}px;width:80px;text-align:center;font-family:{MONO};font-size:22px;color:{SUB}", t, fade(order_bar)))
    for a_, b_, c, txt, od in segs:
        xa, xb = x0 + a_ * (x1 - x0), x0 + b_ * (x1 - x0)
        out.append(f'<div{WIPE(od)} style="position:absolute;left:{xa:.0f}px;top:{y}px;width:{xb - xa:.0f}px;height:20px;border-radius:10px;background:{c}"></div>')
        out.append(p(f"position:absolute;left:{xa:.0f}px;top:{(lab_y or y - 44)}px;width:{max(xb - xa, 200):.0f}px;font-size:24px;font-weight:700;color:{c};white-space:nowrap", txt, fade(od)))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D1;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 4강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">App Router<br>특수 파일</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">App Router 특수 파일 다섯 개<br>page, layout, loading, error, not-found</p>']
CX, CY = 1180, 210
cov.append(p(f"position:absolute;left:{CX}px;top:{CY - 70}px;font-family:{MONO};font-size:30px;color:#8D97AA", "app/menu/", fade(2)))
for k, (f, sub) in enumerate([("layout.tsx", "늘 있는 틀"), ("page.tsx", "주소의 화면"), ("loading.tsx", "기다리는 동안"), ("error.tsx", "실패했을 때"), ("not-found.tsx", "없을 때")]):
    c = FC[f.split(".")[0]]
    y = CY + k * 132
    cov.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:{CX}px;top:{y}px;width:600px;height:104px;box-sizing:border-box;border-radius:16px;background:#252C3A;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 30px">'
               + p(f"font-family:{MONO};font-size:36px;font-weight:700;color:#F6F5F1", f) + p(f"font-size:26px;color:#C9D2E3", sub) + '</div>')
W("cover", cov, "오늘은 Next.js App Router의 특수 파일 다섯 개를 배워요. page, layout, loading, error, not-found예요. 3강에서 폴더가 곧 주소가 된다는 것을 봤어요. 오늘은 그 폴더 안에 어떤 이름의 파일을 두면 어떤 순간의 화면이 되는지 봐요. 파일마다 그 파일이 없을 때 어디서 막히는지부터 보고, React 14강에서 손으로 만든 loading과 error state와도 비교해요." + VER)
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "메뉴를 서버에서 받아 오면, 손님이 이런 화면을 만나요")
hb = bshot(96, 196, 820, "err_none_page", "localhost:3000/menu", h_css=300, y0=310)
o.append(hb.html())
o.append(p(f"position:absolute;left:96px;top:{196 + hb.h + 26}px;width:820px;font-size:30px;font-weight:700;line-height:1.4;color:{ER}", "③ 서버가 꺼지면 메뉴 줄까지 통째로 사라져요", rise(3)))
s2 = bshot(1000, 196, 824, "base_id", "localhost:3000/menu/1", h_css=110, y0=790, attrs=rise(1))
o.append(s2.html())
o.append(ring(1, *s2.rect((19, 856, 146, 26), 8), LD, 5))
o.append(p(f"position:absolute;left:1000px;top:{196 + s2.h + 14}px;width:824px;font-size:26px;font-weight:700;color:{LD}", "① 3강 상세 페이지의 1 Issue가 그대로예요", rise(1)))
s1 = bshot(1000, 196 + s2.h + 74, 824, "slow_nav", "localhost:3000/", h_css=200, attrs=rise(2))
o.append(s1.html())
o.append(cursor(2, *s1.pt(*[pr("slow_nav", "메뉴", "a")[i] + pr("slow_nav", "메뉴", "a")[i + 2] / 2 for i in (0, 1)])))
o.append(p(f"position:absolute;left:1000px;top:{s1.top + s1.h + 14}px;width:824px;font-size:26px;font-weight:700;color:{LD}", "② 메뉴를 눌렀는데 2초 동안 그대로예요", rise(2)))
o.append(cursor_off(3))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{196 + hb.h + 100}px;width:820px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:30px;font-weight:700;line-height:1.45;color:{INK}", "지금까지 배운 것으로는 페이지마다<br>손으로 막아야 해요") + '</div>')
W("why", o, "3강에서 만든 카페 앱을 다시 열어 봐요. 첫째, 3강 상세 페이지 왼쪽 아래의 1 Issue가 아직 떠 있어요. 기다리는 동안 보여 줄 화면이 없다는 알림이었어요. 둘째, 메뉴를 서버에서 받아 오게 바꿨더니 메뉴를 누르고 2초 동안 화면이 그대로예요. 손님은 눌렸는지 모르고 또 눌러요. 셋째, 서버가 꺼지면 위의 메뉴 줄까지 사라지고 영어 안내만 남아요. 이 장면들은 지금까지 배운 것만으로는 페이지마다 따로 막아야 해요. 오늘 배우는 파일 다섯 개가 이 장면들을 하나씩 풀어요." + SHOT)

# 93's MenuList: a third of the lines were loading and error
M93 = open(os.path.join(HERE, "ref", "MenuList93.tsx")).read().rstrip("\n").split("\n")
o = [sec("why2")] + head(P1, "React 14강에서는 기다림과 실패를 컴포넌트 안에 직접 적었어요")
e93 = Ed(96, 196, 960, M93[9:33], fname="MenuList.tsx", fs=18, start=10, folder="my-cafe", path="my-cafe › src › components", clip=True)
e93b = Ed(1100, 196, 724, M93[47:57], fname="MenuList.tsx", fs=18, start=48, folder="my-cafe", path="return 안쪽", clip=True)
o.append(e93.html())
o.append(e93b.html())
LDL, ERL = 0, 0
for ed_ in (e93, e93b):
    for k, l in enumerate(ed_.lines):
        if re.search(r"loading|Loading", l):
            o.append(ed_.tint(1, k, 1, LD, 0.30)); LDL += 1
        elif re.search(r"error|Error|catch|throw|res\.ok|console\.error", l):
            o.append(ed_.tint(2, k, 1, ER, 0.30)); ERL += 1
YT = e93b.top + e93b.h + 40
o.append(p(f"position:absolute;left:1100px;top:{YT}px;width:724px;font-size:32px;font-weight:900;color:{LD}", f"기다림 {LDL}줄 <span style=\"font-size:24px;font-weight:400;color:{INK}\">loading state, finally에서 끄기, 안내 글</span>", rise(1)))
o.append(p(f"position:absolute;left:1100px;top:{YT + 70}px;width:724px;font-size:32px;font-weight:900;color:{ER}", f"실패 {ERL}줄 <span style=\"font-size:24px;font-weight:400;color:{INK}\">try와 catch, res.ok, error state, 안내 글</span>", rise(2)))
o.append(f'<div{rise(3)} style="position:absolute;left:1100px;top:{YT + 170}px;width:724px;box-sizing:border-box;padding:24px 28px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK}", "페이지가 늘면 이 줄도 같이 늘어나요.<br>Next.js는 이 일을 <span style=\"color:" + LD + "\">파일 이름</span>으로 나눠 맡아요") + '</div>')
W("why2", o, "React 14강에서 완성한 MenuList예요. 주황 줄이 기다리는 동안을 위한 줄이고, 빨간 줄이 실패했을 때를 위한 줄이에요. loading state를 만들고 finally에서 끄고, 화면에 안내 글을 그렸어요. 실패는 try와 catch로 받아 error state에 담고 안내 글을 그렸어요. 메뉴 목록 하나에 이만큼 들었어요. 페이지가 열 개면 이 줄을 열 번 적어야 해요. Next.js는 기다리는 동안의 화면, 실패했을 때의 화면을 파일 이름으로 정해 두고 알아서 끼워 줘요. 왼쪽은 10~33번 줄, 오른쪽은 return 안쪽 48~57번 줄이에요." + PRET)

# big picture: five moments of one visit
o = [sec("big")] + head(P1, "주소 하나를 여는 동안 다섯 순간이 있고, 순간마다 파일이 하나예요")
STEPS = [("page", "page.tsx", "이 주소의 화면", "없으면 404"), ("layout", "layout.tsx", "늘 같이 보이는 틀", "메뉴 줄, 메뉴 줄"),
         ("loading", "loading.tsx", "기다리는 동안", "불러오는 중이에요…"), ("error", "error.tsx", "실패했을 때", "다시 시도 버튼"),
         ("not-found", "not-found.tsx", "찾는 것이 없을 때", "없는 메뉴 번호")]
o.append(p(f"position:absolute;left:96px;top:214px;font-family:{MONO};font-size:34px;font-weight:700;color:{INK}", "손님이 localhost:3000/menu/3 을 열어요", fade(1)))
for k, (kind, f, what, ex) in enumerate(STEPS):
    x = 96 + k * 350
    c = FC[kind]
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x}px;top:320px;width:318px;height:300px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border-top:12px solid {c};padding:30px 26px;display:flex;flex-direction:column;gap:18px">'
             + p(f"font-size:30px;font-weight:900;color:{c}", e(what))
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{INK}", f)
             + p(f"margin-top:auto;font-size:24px;line-height:1.4;color:{SUB}", e(ex)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:680px;width:1728px;font-size:30px;line-height:1.5;color:{INK}", "이름만 맞춰 폴더에 두면 Next.js가 알맞은 순간에 꺼내 써요. 직접 부르는 코드는 없어요", rise(7)))
o.append(why("파일 이름으로 정해 두면 페이지가 몇 개든 같은 규칙으로 찾고, 폴더만 열어 봐도 무엇이 있는지 보여요", 7))
W("big", o, "손님이 메뉴 3번 주소를 연다고 해 봐요. Next.js는 먼저 그 주소의 화면인 page.tsx를 찾아요. 없으면 404예요. 화면은 늘 같이 보이는 틀인 layout.tsx 안에 그려요. 데이터를 기다리는 동안은 loading.tsx를, 실패하면 error.tsx를, 찾는 메뉴가 없으면 not-found.tsx를 보여 줘요. 이 파일들은 우리가 import해서 부르지 않아요. 이름을 정확히 맞춰 폴더에 두기만 하면 Next.js가 알맞은 순간에 꺼내 써요. 공식 문서는 이런 파일을 특수 파일, 파일 규칙이라고 불러요.")

# nesting
o = [sec("big2")] + head(P1, "Next.js는 다섯 파일을 상자 안의 상자로 끼워요")
NEST = [("layout", "layout.tsx", 96, 196, 1080, 760), ("error", "error.tsx", 156, 286, 960, 640), ("loading", "loading.tsx", 216, 376, 840, 520),
        ("not-found", "not-found.tsx", 276, 466, 720, 400), ("page", "page.tsx", 336, 556, 600, 280)]
for k, (kind, f, x, y, w, h) in enumerate(NEST):
    c = FC[kind]
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:20px;border:5px solid {c};background:rgba(255,255,255,0.6)"></div>')
    o.append(p(f"position:absolute;left:{x + 24}px;top:{y + 16}px;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", f, rise(1 + k)))
o.append(p(f"position:absolute;left:400px;top:690px;width:480px;font-size:28px;color:{SUB}", "가장 안쪽이 이 주소의 화면", rise(5)))
TX = 1260
for k, (kind, txt) in enumerate([("layout", "틀은 늘 바깥에 있어요"), ("error", "안쪽에서 난 오류를 받아요"), ("loading", "안쪽을 기다리는 동안 대신 보여요"),
                                 ("not-found", "notFound()를 부르면 대신 보여요"), ("page", "다 되면 이 화면이 보여요")]):
    o.append(p(f"position:absolute;left:{TX}px;top:{236 + k * 140}px;width:564px;font-size:30px;font-weight:700;line-height:1.4;color:{FC[kind]}", e(txt), fade(1 + k)))
o.append(p(f"position:absolute;left:{TX}px;top:{236 + 5 * 140}px;width:564px;font-size:24px;line-height:1.4;color:{GRAY}", "공식 문서 project-structure의 Component hierarchy 순서예요", fade(6)))
W("big2", o, "Next.js는 한 폴더의 특수 파일을 이 순서로 겹쳐요. 맨 바깥이 layout, 그 안에 error, 그 안에 loading, 그 안에 not-found, 가장 안쪽이 page예요. 파이썬 프로그래밍 17강에서 들여쓰기를 상자 안의 상자로 읽었던 것과 같아요. 바깥 상자는 안쪽에서 생긴 일을 받아요. 그래서 page가 데이터를 기다리면 loading이 그 자리를 채우고, page에서 오류가 나면 error가 받아요. layout은 error보다 바깥이라 실패해도 메뉴 줄은 남아요. 이 순서는 Next.js 16.5.1에 들어 있는 공식 문서 project-structure의 Component hierarchy를 그대로 옮긴 거예요.")

# =====================================================================================================================
# Part 2: page and layout
# =====================================================================================================================
o = [sec("pg2")] + head(P2, "page.tsx는 export default 함수 하나, 함수 이름은 상관없어요")
eo = ed("order_page", "app/order/page.tsx", left=96, top=196, w=1728, fs=24)
o.append(eo.html())
o.append(eo.boxw(1, 0, "export default", PG))
o.append(tag(eo.left + 40, eo.top + eo.h + 40, "↑ export default로 함수 하나를 내보내요", PG, 1, 28, lead=False))
o.append(eo.boxw(2, 0, "Order", GRAY))
o.append(tag(eo.left + 40, eo.top + eo.h + 92, "↑ 함수 이름은 아무거나 돼요. 파일 이름이 page.tsx면 돼요", GRAY, 2, 28, lead=False))
bo = bshot(1120, 196 + eo.h + 30, 704, "order_ok", "localhost:3000/order", h_css=200, attrs=rise(3))
o.append(bo.html())
o.append(spot(4, *bo.rect(pr("order_ok", "주문은"), 8)))
o.append(spot_off(5))
o.append(why("이름으로 정해 두면 같은 폴더에 MenuCard.tsx 같은 파일을 둬도 주소가 생기지 않아요", 5))
W("pg2", o, "3강에서 폴더만 있으면 404이고 page.tsx를 두어야 주소가 열린다고 했어요. 이번에는 page.tsx 안을 봐요. 주문 페이지를 만들려고 order 폴더에 page.tsx를 만들고 export default로 함수 하나를 내보내요. React 6강에서 컴포넌트를 내보낼 때와 같은 모양이에요. localhost:3000/order를 열면 주문 안내가 보여요. 함수 이름은 Order든 Page든 상관없어요. Next.js가 보는 것은 파일 이름이 page.tsx인지예요. 그래서 같은 폴더에 다른 이름의 컴포넌트 파일을 둬도 주소가 생기지 않아요." + PRET + SHOT)

o = [sec("pg3")] + head(P2, "page.tsx가 있는 폴더만 주소가 돼요")
ROWS = [("app/page.tsx", "/", True), ("app/about/page.tsx", "/about", True), ("app/menu/page.tsx", "/menu", True),
        ("app/menu/[id]/page.tsx", "/menu/1, /menu/2 …", True), ("app/order/", "404", False), ("app/menu/MenuCard.tsx", "주소 없음", False)]
for k, (f, url, ok) in enumerate(ROWS):
    y = 216 + k * 118
    c = PG if ok else GRAY
    o.append(f'<div{rise(1 + k // 2)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:96px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + p(f"width:760px;font-family:{MONO};font-size:32px;font-weight:700;color:{INK}", e(f).replace("page.tsx", f'<span style="color:{PG}">page.tsx</span>'))
             + p(f"width:120px;font-size:36px;color:{c}", "→")
             + p(f"flex:1;font-family:{MONO};font-size:32px;font-weight:700;color:{c if ok else RED if url == '404' else GRAY}", e(url)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{216 + 6 * 118 + 30}px;width:1728px;font-size:28px;color:{SUB}", "page는 주소의 맨 끝 잎이에요. 폴더 안 다른 파일은 그 페이지가 가져다 쓰는 부품이에요", rise(4)))
W("pg3", o, "3강에서 본 주소 지도를 page.tsx 기준으로 다시 봐요. app 바로 아래 page.tsx는 첫 화면, about 폴더의 page.tsx는 /about이에요. [id] 폴더의 page.tsx는 번호마다 같은 화면을 써요. 아래 두 줄은 주소가 되지 않아요. page.tsx가 없는 order 폴더는 404고, menu 폴더의 MenuCard.tsx는 이름이 page가 아니라서 주소가 없어요. 공식 문서도 page 파일이 있어야 그 구간을 밖에서 열 수 있다고 적어요.")

o = [sec("ly2")] + head(P2, "layout.tsx는 틀이고, {children} 자리에 page가 들어와요")
LYA = [k for k, l in enumerate(L("base", "app/layout.tsx")) if "RootLayout" in l][0]
el = ed("base", "app/layout.tsx", left=96, top=196, w=1020, fs=21, a=LYA)
o.append(el.html())
ic = el.find("{children}")
o.append(el.lsp(1, el.find("<nav"), el.find("</nav>") - el.find("<nav") + 1, LY))
o.append(el.lsp(2, ic, 1, PG))
o.append(lspot_off(3))
o.append(el.boxw(3, ic, "{children}", PG))
FX, FY, FW, FH = 1200, 230, 624, 640
o.append(f'<div style="position:absolute;left:{FX}px;top:{FY}px;width:{FW}px;height:{FH}px;box-sizing:border-box;border-radius:20px;border:5px solid {LY};background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:{FX + 28}px;top:{FY + 20}px;font-family:{MONO};font-size:28px;font-weight:700;color:{LY}", "layout.tsx"))
o.append(p(f"position:absolute;left:{FX + 28}px;top:{FY + 80}px;width:{FW - 56}px;padding:18px 0;border-bottom:3px solid {LINE};font-size:30px;font-weight:700;color:{INK}", "홈 · 메뉴 · 소개 (메뉴 줄)", fade(1)))
SLX, SLY = FX + 40, FY + 220
o.append(f'<div id="slot" style="position:absolute;left:{SLX}px;top:{SLY}px;width:{FW - 80}px;height:360px;box-sizing:border-box;border-radius:16px;border:4px dashed {PG}"></div>')
o.append(p(f"position:absolute;left:{SLX + 24}px;top:{SLY + 18}px;font-family:{MONO};font-size:26px;font-weight:700;color:{PG}", "{children}"))
for k, (t, od) in enumerate([("app/page.tsx", 4), ("app/menu/page.tsx", 5), ("app/about/page.tsx", 6)]):
    o.append(f'<div{rise(od)} style="position:absolute;left:{SLX + 24}px;top:{SLY + 80 + k * 88}px;width:{FW - 128}px;height:70px;box-sizing:border-box;border-radius:12px;background:#EEF3FC;border:3px solid {PG};display:flex;align-items:center;padding-left:22px">'
             + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{PG}", t) + '</div>')
o.append(p(f"position:absolute;left:{FX}px;top:{FY + FH + 24}px;width:{FW}px;font-size:24px;color:{SUB}", "주소에 따라 이 셋 중 하나가 자리에 들어와요", fade(6)))
o.append(why("틀을 한 파일에 두면 메뉴 줄을 한 번만 고치고, 모든 페이지가 같은 틀을 써요", 6))
W("ly2", o, "3강에서 메뉴 줄을 넣은 app/layout.tsx를 다시 봐요. 보라 줄이 메뉴 줄이고, 파란 {children}이 페이지가 들어올 자리예요. React 7강에서 MenuSection이 태그 사이의 카드를 children으로 받았던 것과 같아요. 손님이 홈을 열면 app/page.tsx가, 메뉴를 열면 app/menu/page.tsx가 그 자리에 들어와요. layout은 Next.js가 주소에 맞는 page를 children으로 넘겨 주며 부르는 컴포넌트예요. 우리가 import해서 부르는 곳은 없어요. 맨 위 layout은 html과 body까지 그리는 파일이라 루트 레이아웃이라고 불러요. 함수 이름 옆 LayoutProps는 create-next-app이 넣어 준 타입이에요. 위쪽 글꼴 줄은 create-next-app이 만든 그대로라 접어 두고, RootLayout 함수부터 보여 줘요." + PRET + CLIP)

o = [sec("ly3")] + head(P2, "페이지를 옮겨도 layout은 다시 그리지 않고 그대로 둬요")
b1 = bshot(96, 216, 820, "search_typed", "localhost:3000/", h_css=275)
o.append(b1.html())
ri = pr("search_typed", "", "input")
o.append(box(1, *b1.rect(ri, 4), LY, 5, 10))
o.append(tag(96, 216 + b1.h + 40, "① 메뉴 줄 검색 칸에 '라떼'를 쳐요", LY, 1, 28, lead=False))
o.append(cursor(2, *b1.pt(pr("search_typed", "메뉴", "a")[0] + 16, pr("search_typed", "메뉴", "a")[1] + 12)))
o.append(tag(96, 216 + b1.h + 92, "② 메뉴를 눌러 페이지를 옮겨요", INK, 2, 28, lead=False))
o.append(cursor_off(3))
b2 = bshot(1004, 216, 820, "search_moved", "localhost:3000/menu", h_css=275, attrs=SLIDE(3, 60, 0))
o.append(b2.html())
o.append(box(4, *b2.rect(pr("search_moved", "", "input"), 4), LY, 5, 10))
o.append(tag(1004, 216 + b2.h + 40, "③ 목록이 바뀌어도 '라떼'가 그대로예요", LY, 4, 28, lead=False))
o.append(arrow(940, 216 + b1.h / 2, 990, 216 + b1.h / 2, GRAY, 3))
W("ly3", o, "layout이 틀이라는 것을 눈으로 확인해 봐요. 메뉴 줄에 검색 칸을 하나 넣고 라떼를 쳐요. 그다음 메뉴 링크를 눌러 목록으로 옮겨요. 아래 목록은 바뀌었는데 검색 칸의 라떼는 그대로 남아 있어요. Next.js는 페이지를 옮길 때 바뀐 page만 새로 그리고 layout은 건드리지 않아요. 그래서 메뉴 줄이 깜빡이지 않고, 친 글자도 지워지지 않아요. 공식 문서는 이것을 이동할 때 layout이 상태를 지키고 다시 그려지지 않는다고 적어요." + SHOT)

o = [sec("ly4")] + head(P2, "폴더마다 layout을 두면 그 폴더의 페이지에만 틀이 하나 더 생겨요")
em = ed("nested", "app/menu/layout.tsx", left=96, top=196, w=1000, fs=22)
o.append(em.html())
o.append(em.lsp(1, em.find("<h2"), 3, LY))
o.append(em.lsp(2, em.find("{children}"), 1, PG))
o.append(lspot_off(3))
bn = bshot(1170, 196, 654, "nested_id", "localhost:3000/menu/3", h_css=335, attrs=rise(1))
o.append(bn.html())
hr = pr("nested_id", "메뉴판", "h2")
o.append(box(1, *bn.rect(hr, 2), LY, 5, 10))
bab = bshot(1170, 196 + bn.h + 50, 654, "nested_about", "localhost:3000/about", h_css=196, attrs=rise(3))
o.append(bab.html())
o.append(tag(1170, 196 + bn.h + 50 + bab.h + 34, "소개 페이지는 menu 폴더 밖이라 메뉴판 띠가 없어요", GRAY, 3, 24, lead=False))
o.append(p(f"position:absolute;left:96px;top:{em.top + em.h + 40}px;width:1000px;font-size:28px;line-height:1.5;color:{INK}", f'<b style="color:{LY}">app/layout.tsx</b> 안에 <b style="color:{LY}">app/menu/layout.tsx</b>, 그 안에 <b style="color:{PG}">page.tsx</b>가 들어가요', fade(3)))
W("ly4", o, "layout은 app 바로 아래에만 두는 것이 아니에요. menu 폴더에 layout.tsx를 하나 더 만들면 /menu와 /menu/3처럼 menu 폴더 아래의 페이지에만 메뉴판 제목과 안내가 붙어요. 그 아래 {children} 자리에 각 page가 들어와요. 소개 페이지는 menu 폴더 밖이라 메뉴판 제목이 없어요. 바깥 app/layout.tsx의 메뉴 줄은 그대로 있어요. 틀 안에 틀이 하나 더 들어간 모양이에요. 이 덱의 나머지 장은 메뉴판 틀이 없는 3강 모양으로 이어 가요." + PRET + SHOT)

# =====================================================================================================================
# Part 3: loading
# =====================================================================================================================
o = [sec("lo0")] + head(P3, "메뉴를 서버에서 받는다고 치고, 2초 기다리게 바꿔요")
eg = ed("slow", "data/menus.ts", left=96, top=196, w=1000, fs=22, a=14)
o.append(eg.html())
o.append(eg.lsp(1, eg.find("setTimeout"), 1, LD))
o.append(tag(eg.left + 40, eg.top + eg.h + 40, "① 자바스크립트 12강의 Promise와 setTimeout으로 2초 기다려요", LD, 1, 28, lead=False))
o.append(eg.lsp(2, eg.find("if (!serverOn)"), 3, ER))
o.append(tag(eg.left + 40, eg.top + eg.h + 92, "② serverOn을 false로 바꾸면 오류를 던져요 (4파트)", ER, 2, 28, lead=False))
o.append(lspot_off(3))
ep = ed("slow", "app/menu/page.tsx", left=1150, top=196, w=674, fs=19, a=0, b=6)
o.append(ep.html().replace(f"left:{ep.left}px", f"left:{ep.left}px", 1))
o.append(ep.boxw(3, ep.find("async"), "async", PG))
o.append(ep.boxw(3, ep.find("await"), "await getMenus()", PG))
o.append(note(1150, ep.top + ep.h + 30, 674, "page 함수에 async를 붙이면 await로 기다렸다가 그려요. 3강의 await params와 같은 모양이고, 서버에서 받는 이야기는 6강에서 자세히 해요", INK, 26, fade(3)))
W("lo0", o, "loading과 error를 보려면 데이터가 늦게 오거나 실패해야 해요. 그래서 data/menus.ts에 getMenus 함수를 더해요. 자바스크립트 12강에서 배운 Promise와 setTimeout으로 2초를 기다린 뒤 메뉴를 돌려줘요. 맨 위 serverOn을 false로 바꾸면 오류를 던져요. 이건 4파트에서 써요. 메뉴 page는 async 함수로 바꾸고 await getMenus()로 기다려요. 3강에서 await params를 쓸 때도 async를 붙였어요. 진짜 서버에서 받아 오는 모양은 6강에서 이 함수를 fetch로 바꾸며 배워요." + PRET)

o = [sec("lo1")] + head(P3, "메뉴를 누르고 2초 동안 아무 일도 없어요")
bs = bshot(96, 196, 880, "slow_nav", "localhost:3000/", h_css=300)
o.append(bs.html())
ra = pr("slow_nav", "메뉴", "a")
o.append(cursor(1, *bs.pt(ra[0] + ra[2] / 2, ra[1] + ra[3] / 2)))
o += tl(96, 976, 196 + bs.h + 90, 1, [(0, 1, LD, "아직 홈 화면 그대로예요", 2)])
o.append(cursor_off(3))
bi = bshot(1064, 196, 760, "slow_issue", "localhost:3000/menu", h_css=440, y0=98, attrs=rise(3))
o.append(bi.html())
o.append(p(f"position:absolute;left:1064px;top:{196 + bi.h + 24}px;width:760px;font-size:26px;font-weight:700;line-height:1.45;color:{INK}", "개발 서버는 '1 Issue'로 알려요. Suspense로 감싸라고 해요", fade(3)))
W("lo1", o, "메뉴 page가 2초를 기다리게 됐어요. 홈에서 메뉴를 눌러 봐요. 2초 동안 화면이 홈 그대로예요. 손님은 눌렸는지 몰라서 또 누르거나 떠나요. 개발 서버는 왼쪽 아래에 1 Issue를 띄워요. 눌러 보면 Next.js encountered uncached data during prerendering이라고 하고, 고치는 법으로 Suspense로 감싸라고 해요. 3강의 상세 페이지에 떠 있던 배지도 같은 까닭이에요. create-next-app 16.5.1의 추천 설정은 Cache Components가 켜져 있어서, 기다리는 page를 그냥 두면 이렇게 알려 줘요. 지금 열어 보면 오류 창의 버전 옆에 (stale)이 붙어 있을 수 있어요. 더 새 버전의 Next.js가 나왔다는 표시라서 수업은 그대로 해도 돼요." + SHOT + OVL)

o = [sec("lo2")] + head(P3, "loading.tsx를 두면 누르자마자 안내가 떠요")
elo = ed("loading", "app/menu/loading.tsx", left=96, top=196, w=900, fs=24)
o.append(elo.html())
o.append(tag(elo.left + 40, elo.top + elo.h + 40, "↑ app/menu 폴더에, 이름은 꼭 loading.tsx", LD, 1, 28, lead=False))
bl = bshot(1040, 196, 784, "load_nav", "localhost:3000/menu", h_css=300, attrs=rise(2))
o.append(bl.html())
o.append(spot(3, *bl.rect(pr("load_nav", "메뉴를"), 8)))
o.append(spot_off(4))
o += tl(96, 996, 640, 2, [(0, 0.06, LD, "", 3), (0.06, 0.97, LD, "불러오는 중이에요…", 3), (0.97, 1, GR, "", 4)], lab_y=596)
o.append(p(f"position:absolute;left:770px;top:700px;width:226px;text-align:right;font-size:24px;font-weight:700;color:{GR}", "2초: 목록", fade(4)))
o.append(p(f"position:absolute;left:96px;top:780px;width:900px;font-size:28px;line-height:1.5;color:{INK}", "메뉴 줄은 그대로 두고 아래만 안내로 바뀌어요. 1 Issue 배지도 사라져요", fade(4)))
o.append(why("기다리는 화면을 파일 하나로 두면 그 폴더의 page는 데이터만 받으면 되고, state를 따로 만들지 않아요", 4))
W("lo2", o, "app/menu 폴더에 loading.tsx를 만들어요. 안내 글 한 줄을 돌려주는 컴포넌트예요. 이제 메뉴를 누르면 곧바로 메뉴를 불러오는 중이에요가 뜨고, 2초 뒤 목록으로 바뀌어요. 메뉴 줄은 그대로 있어요. 1 Issue 배지도 사라져요. 상세 페이지는 app/menu 폴더 안에 있어서 이 파일이 함께 맡아요. 3강에서 남은 상세 페이지의 배지도 같이 사라져요. 안내 글을 다르게 하고 싶을 때만 [id] 폴더에 loading.tsx를 따로 둬요. page 쪽 코드는 한 줄도 고치지 않았어요." + PRET + SHOT)

o = [sec("lo3")] + head(P3, "Next.js가 page를 기다리는 동안 그 자리에 loading을 끼워요")
for k, (t, title, inner, c) in enumerate([("0초", "기다리는 동안", "loading.tsx", LD), ("2초", "다 받으면", "page.tsx", PG)]):
    x = 96 + k * 900
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:34px;font-weight:900;color:{c}", f"{t} · {title}", rise(1 + 2 * k)))
    o.append(f'<div{rise(1 + 2 * k)} style="position:absolute;left:{x}px;top:270px;width:828px;height:540px;box-sizing:border-box;border-radius:20px;border:5px solid {LY};background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x + 28}px;top:288px;font-family:{MONO};font-size:28px;font-weight:700;color:{LY}", "layout.tsx · 메뉴 줄", rise(1 + 2 * k)))
    o.append(f'<div{rise(2 + 2 * k)} style="position:absolute;left:{x + 50}px;top:380px;width:728px;height:380px;box-sizing:border-box;border-radius:16px;border:5px solid {c};background:{"#FFF6E8" if k == 0 else "#EEF3FC"};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:44px;font-weight:700;color:{c}", inner) + '</div>')
o.append(p(f"position:absolute;left:96px;top:850px;width:1728px;font-size:28px;line-height:1.5;color:{INK}", f'loading은 page를 <b>Suspense</b>로 감싸요. <b style="color:{LY}">layout</b>은 감싸지 않아서 늘 보여요', fade(5)))
W("lo3", o, "Next.js가 안에서 하는 일을 그림으로 봐요. page가 await로 기다리는 동안 Next.js는 page 자리에 loading.tsx를 먼저 그려서 보내요. 2초 뒤 page가 다 그려지면 그 자리를 page로 바꿔요. 공식 문서는 loading.js가 같은 폴더의 page를 React의 Suspense로 감싼다고 적어요. 1 Issue가 Suspense로 감싸라고 했던 바로 그 일이에요. layout은 Suspense 바깥이라 기다리는 동안에도 메뉴 줄이 보여요. Suspense를 직접 쓰는 법은 이 덱에서 다루지 않아요.")

o = [sec("lo4")] + head(P3, "React 14강에서 직접 켜고 끄던 loading을 Next.js가 맡아요")
e7 = ed("loading", "app/menu/loading.tsx", left=96, top=196, w=1728, fs=28, path="4강 · 파일 하나")
o.append(e7.html())
o.append(p(f"position:absolute;left:236px;top:{e7.top + e7.h + 50}px;font-size:26px;font-weight:700;color:{GRAY}", "React 14강 · 손으로", fade(1)))
o.append(p(f"position:absolute;left:1040px;top:{e7.top + e7.h + 50}px;font-size:26px;font-weight:700;color:{LD}", "4강 · loading.tsx", fade(1)))
CMP = [("켜기", "useState(true)", "Next.js가 page를 기다릴 때"), ("끄기", "finally { setLoading(false) }", "Next.js가 page를 다 그렸을 때"),
       ("그리기", "{loading && <p>…</p>}", "loading.tsx가 돌려준 화면")]
for k, (a_, b_, c_) in enumerate(CMP):
    y = e7.top + e7.h + 100 + k * 100
    o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:140px;font-size:28px;font-weight:700;color:{SUB}", a_)
             + p(f"width:804px;font-family:{MONO};font-size:24px;color:{INK}", e(b_))
             + p(f"flex:1;font-size:28px;font-weight:700;color:{LD}", e(c_)) + '</div>')
W("lo4", o, "React 14강의 MenuList와 나란히 봐요. React 14강에서는 loading state를 true로 만들고, finally에서 false로 끄고, loading이 true일 때만 안내 글을 그렸어요. 켜고 끄고 그리는 일을 모두 우리가 했어요. Next.js에서는 loading.tsx가 돌려준 화면을 Next.js가 알아서 켜고 꺼요. page를 기다리기 시작하면 보이고, page가 다 그려지면 사라져요. 표의 가운데 칸은 React 14강 MenuList에서 loading에 관한 줄이에요." + PRET)
