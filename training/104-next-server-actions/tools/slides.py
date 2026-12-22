# Slides of deck 104, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 저장 뒤 화면 새로 고치기"


def logof(step, keep=None):
    ls = log_lines(SP[step].get("log", ""))
    return [l for l in ls if (keep is None or any(k in l for k in keep))]


def get_line(step):
    """The last 'GET ...' line a shot left in the dev log."""
    return [l for l in log_lines(SP[step]["log"]) if " GET " in l][-1]


def json_tail(text, n):
    return text.rstrip("\n").split("\n")[-n:]


def form_lines(text):
    """The captured form HTML with long class values cut to …"""
    return [re.sub(r'class="([^"]{14})[^"]+"', r'class="\1…"', l) for l in text.rstrip("\n").split("\n")]


def li_rect(st, name):
    """(x, y, w, h) in css px of the admin list row whose first cell is name."""
    for x in dom(st)["li"]:
        if x["text"].startswith(name):
            return x["rect"]
    raise KeyError(name)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 11강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">폼과 Server Action</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">가게 관리 페이지에서 메뉴를 넣으면<br>서버의 함수가 파일에 써요</p>']
CX = 1180
for k, (t, c, sub) in enumerate([("<form action={createMenu}>", "#7FD6A0", "/admin · 이름과 가격"), ('"use server"', "#7FA6F2", "createMenu(formData)"), ("data/menus.json", "#6FD0D8", "다섯째 메뉴")]):
    cov.append(nbox(CX, 170 + k * 260, 600, 140, e(t), c, sub, 2 + k, fs=32, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 300, 170 + k * 260 + 150, CX + 300, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 next-cafe에 가게 관리 페이지(/admin)를 만들어요. 지금까지 next-cafe는 메뉴를 읽기만 했어요. HTML과 CSS 5강에서 배운 HTML 폼의 action에 주소 대신 서버에서 도는 함수를 넣고, 그 함수가 data/menus.json에 새 메뉴를 써요. 저장한 뒤에는 7강에서 붙인 menus 태그로 화면을 새로 고쳐요. JavaScript를 꺼도 폼이 되는 것과, 이 함수가 누구나 부를 수 있는 주소라는 것도 직접 확인해요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "새 메뉴를 넣으려면 파이썬 서버의 파일을 손으로 고쳐야 해요")
MB = CAP("menus-before.json").rstrip("\n").split("\n")
NEWL = '  { "id": 5, "name": "바닐라라떼", "price": 5800, "soldOut": false , "image": "/images/new.jpg"}'
hand = MB[:4] + [MB[4] + ","] + [NEWL] + [MB[5]]
ew = Ed(96, 236, 1040, hand, fname="menus.json", fs=19, min_fs=14, unsaved=True, path="cafe-server › api › menus.json")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{PYC}", "~/cafe-server/api/menus.json (10강까지 메뉴를 받던 파일)"))
o.append(ew.html())
o.append(ew.tint(1, 5, 1, CACHE, 0.30))
o.append(ew.boxw(2, 4, "},", ERRC, 2))
o.append(tag(96, 236 + ew.h + 40, "새 줄을 손으로 적고, 앞 줄 끝에 쉼표도 붙여야 해요", CACHE, 1, 26, lead=False))
o.append(tag(96, 236 + ew.h + 86, "쉼표 하나만 틀려도 JSON을 읽지 못해요", ERRC, 2, 26, lead=False))
bm = Browser(1220, 236, 604, "menu_before", url="localhost:3000/menu", h_css=600)
o.append(bm.html())
o.append(card(96, 650, 1040, 170, p(f"font-size:30px;font-weight:900;line-height:1.45;color:{BRW};word-break:keep-all", "사장님이 원하는 것")
              + p(f"margin-top:10px;font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "화면에서 이름과 가격을 적고 버튼을 누르면 메뉴판에 바로 생기기"), 3, BRW))
W("why", o, "10강까지 next-cafe는 메뉴를 읽기만 했어요. 메뉴는 React 13강에서 만든 파이썬 서버의 api/menus.json에 있어요. 새 메뉴를 넣으려면 이 파일을 편집기로 열어 줄을 하나 더 적어야 해요. 앞 줄 끝에 쉼표를 붙이는 것도 잊으면 안 되고, 쉼표 하나만 틀려도 JSON.parse가 실패해 메뉴판이 깨져요(자바스크립트 7강). 사장님이 매번 편집기로 JSON을 고칠 수는 없어요. 화면의 칸에 이름과 가격을 적고 버튼을 누르면 메뉴가 생기게 만들고 싶어요." + EDIT + " 오른쪽 /menu 화면은 이 챕터 앱을 npm run dev로 띄우고 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이에요).")

# 501
o = [sec("post501")] + head(P1, "파이썬 서버에 POST로 보내면 501이 와요")
R501 = CAP("01-python-post-501.txt").rstrip("\n").split("\n")
rows = [("cmd", "curl -i -X POST http://localhost:8000/api/menus.json -H \"Content-Type: application/json\" -d '{\"name\":\"바닐라라떼\",\"price\":5800}'")]
rows += [("err" if k == 0 else "out", l) for k, l in enumerate(R501[:6])] + [("out", "")] + [("dim", l.strip()) for l in R501 if "<p>" in l]
t5, t5h, t5l = term2(96, 196, 1728, rows, 22, "다른 터미널")
o.append(t5)
o.append(box(1, 96 + 24 + tw("HTTP/1.0 ", 22) - 6, t5l(1) - 18, tw("501 Unsupported method ('POST')", 22) + 12, 36, ERRC, 4, 6))
GY = 196 + t5h + 50
o.append(chip(96, GY, "GET  /api/menus.json", PYC, rise(2), 26))
o.append(p(f"position:absolute;left:520px;top:{GY + 8}px;font-size:28px;color:{INK}", "200  있는 파일을 내줘요 (6강부터 이렇게 받았어요)", fade(2)))
o.append(chip(96, GY + 90, "POST /api/menus.json", ERRC, rise(3), 26))
o.append(p(f"position:absolute;left:520px;top:{GY + 98}px;font-size:28px;color:{INK}", "501  받아서 파일에 쓰는 일은 할 줄 몰라요", fade(3)))
o.append(why("31의 웹 서버처럼 http.server는 파일을 내주기만 해요. 쓰기는 다른 서버가 맡아야 해요", 4))
W("post501", o, "그럼 화면에서 메뉴를 보내면 파이썬 서버가 받아서 파일에 적어 줄까요? 다른 터미널에서 curl로 POST를 보내 봤어요. -X POST는 보내는 방법을 POST로, -d는 보낼 내용이에요. 첫 줄이 HTTP/1.0 501 Unsupported method ('POST')예요. 501은 그 방법은 할 줄 모른다는 뜻이에요. 파이썬 http.server는 Docker와 데이터베이스 3강에서 본 웹 서버처럼 폴더의 파일을 GET으로 내주기만 해요. 그래서 쓰기는 다른 서버가 맡아야 하는데, 마침 우리에게는 Next 서버가 있어요." + TERM.replace("Next.js 16.5.1", "Python 3.13.18 http.server"))

# big picture
o = [sec("big")] + head(P1, "폼을 누르면 Next 서버의 함수가 돌고, 그 함수가 파일에 써요")
# browser form
o.append(p(f"position:absolute;left:96px;top:236px;font-size:28px;font-weight:900;color:{BRW}", "브라우저 /admin"))
frm = (p(f"font-family:{MONO};font-size:22px;color:{BRW}", "&lt;form action={createMenu}&gt;")
       + '<div style="margin-top:18px;display:flex;flex-direction:row;gap:10px">'
       + p(f"width:150px;height:48px;box-sizing:border-box;border:2px solid #E2C48A;border-radius:8px;padding-left:12px;font-size:21px;line-height:44px;color:{INK}", "바닐라라떼")
       + p(f"width:86px;height:48px;box-sizing:border-box;border:2px solid #E2C48A;border-radius:8px;padding-left:10px;font-size:21px;line-height:44px;color:{INK}", "5800")
       + p("height:48px;padding:0 14px;border-radius:8px;background:#B45309;color:#FFFFFF;font-size:20px;font-weight:700;line-height:48px;white-space:nowrap", "메뉴 추가") + '</div>')
o.append(card(96, 290, 470, 200, frm, None, BRW).replace("border:2px", "border:4px"))
# next server
o.append(p(f"position:absolute;left:760px;top:236px;font-size:28px;font-weight:900;color:{SRV}", "Next 서버"))
srv = (p(f"font-family:{MONO};font-size:24px;line-height:1.7;color:{INK}", '<span style="color:#8B949E">"use server"</span><br>'
         + f'<b style="color:{SRV}">createMenu</b>(formData)<br>&#160;&#160;addMenu(name, price)<br>&#160;&#160;updateTag("menus")'))
o.append(card(760, 290, 560, 240, srv, 2, SRV).replace("border:2px", "border:4px"))
# file
o.append(nbox(1500, 290, 324, 200, "data/menus.json", FILEC, "[ … 5번 ]", 3, fs=28))
o.append(arrow(580, 350, 748, 350, BRW, 1, 5, 18))
o.append(label(664, 318, "POST", BRW, 1, 24))
o.append(arrow(748, 460, 580, 460, SRV, 4, 5, 18))
o.append(label(664, 498, "새 화면", SRV, 4, 24, mono=False))
o.append(arrow(1332, 390, 1488, 390, FILEC, 3, 5, 18))
o.append(label(1410, 358, "쓰기", FILEC, 3, 24, mono=False))
o.append(svgpath("big-p", "M580,350 L664,350"))
o.append(dot(664, 350, "name · price", BRW, PATH(2, "big-p", 900), 20))
# python server
o.append(nbox(760, 680, 560, 150, "파이썬 서버 :8000", PYC, "/api/notice.json", 5, fs=30))
o.append(arrow(1040, 540, 1040, 668, PYC, 5, 4, 16, dash=True))
o.append(tag(1350, 760, "공지는 그대로 여기서 받아요", PYC, 5, 26))
o.append(caption(900, "브라우저는 함수 몸통 대신 번호만 받아요. 누르면 그 번호로 POST를 보내고, Next가 함수를 불러 줘요", 6, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 브라우저의 /admin에 이름과 가격을 적는 폼이 있어요. 폼의 action에는 주소 대신 createMenu라는 함수를 넣어요. 이 함수는 파일 맨 위에 \"use server\"를 적은 파일에 있어서 Next 서버에서만 돌아요. 버튼을 누르면 브라우저가 POST를 보내고, Next 서버가 createMenu를 불러 줘요. 함수는 addMenu로 data/menus.json에 다섯째 메뉴를 쓰고, updateTag로 7강에서 단 menus 태그의 메모를 버려요. 그러면 같은 응답에 새 메뉴가 든 화면이 돌아와요. 공지는 바꾸지 않으니 파이썬 서버에서 그대로 받아요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("move")] + head(P2, "메뉴 파일을 옮기고 readFile로 읽고 writeFile로 써요")
em = ed("data/menus.ts", left=96, top=196, w=1150, fs=19, a=12, min_fs=15)
o.append(em.html())
RX = 1290
tc, tch, _ = term2(RX, 196, 534, [("cmd", "cd ~/next-cafe"), ("cmd", "cp ~/cafe-server/api/menus.json data/menus.json")], 16, "터미널")
o.append(tc)
for k, (needle, n, t, c) in enumerate([("async function readMenus", 4, "readFile로 읽어 JSON.parse해요. 안 보이는 1~12번 줄은 README 실습 3에 있어요", FILEC),
                                        ("export async function getMenus", 7, "이름도 태그(menus)도 10강과 같아요. 메뉴를 쓰는 페이지는 안 고쳐요", CACHE),
                                        ("export async function addMenu", 7, "새 번호를 정하고 writeFile로 파일 전체를 다시 써요", FILEC)]):
    i = em.find(needle)
    o.append(em.lsp(k + 1, i, n, c))
    o.append(tag(RX, em.cy(i + n // 2) - 20, t, c, k + 1, 25, lead=True, w=534))
o.append(lspot_off(4))
o.append(why("읽기와 쓰기를 data/menus.ts 한 곳에 두면 페이지는 getMenus()만 부르면 돼요", 4))
W("move", o, "먼저 메뉴 파일을 Next 쪽으로 옮겨요. cp로 파이썬 서버의 menus.json을 next-cafe의 data 폴더에 복사해요. 9강에서 image 칸을 더한 그 파일 그대로예요. data/menus.ts는 fetch 대신 readFile로 이 파일을 읽어요. 5강에서 쓴 fs의 readFileSync와 달리 node:fs/promises에서 가져오고 await로 기다려요. getMenus는 이름도, \"use cache\"도, cacheTag(\"menus\")도 10강과 같아서 /menu, /menu/[id], /api/menus는 한 줄도 안 고쳐요. 쓰는 함수 addMenu가 하나 늘었어요. 지금 메뉴를 읽어서 가장 큰 번호에 1을 더해 새 번호를 정하고, 메뉴를 하나 붙인 배열을 writeFile로 다시 써요. 사진은 모두 public/images/new.jpg를 써요." + EDIT + " 위쪽 12줄(import 세 줄과 Menu 타입)은 안 보여요. 파일 전체는 이 챕터 README의 실습 3에 있어요.")

# actions.ts and the form
o = [sec("action")] + head(P2, "actions.ts의 createMenu를 폼의 action에 넣어요")
ea = ed("app/admin/actions.ts", left=96, top=196, w=800, fs=23)
o.append(ea.html())
pg = F("app/admin/page.tsx")
a_ = next(i for i, l in enumerate(pg) if "export default" in l)
b_ = next(i for i, l in enumerate(pg) if "</form>" in l) + 1
ep = ed("app/admin/page.tsx", left=950, top=196, w=874, fs=19, a=a_, b=b_, min_fs=15)
o.append(ep.html())
o.append(ea.boxw(1, 0, '"use server";', SRV))
o.append(ea.boxw(1, ea.find("export async"), "async", SRV))
o.append(tag(96, 196 + ea.h + 44, '"use server" 파일 + async 함수 = Server Action', SRV, 1, 27, lead=False))
o.append(ea.boxw(2, ea.find("export async"), "createMenu", BRW))
o.append(ep.boxw(2, ep.find("action="), "createMenu", BRW))
o.append(tag(96, 196 + ea.h + 94, "함수 이름을 action={} 안에 그대로 넣어요", BRW, 2, 27, lead=False))
o.append(ep.boxw(3, ep.find('name="name"'), 'name="name"', CACHE))
o.append(ep.boxw(3, ep.find('name="price"'), 'name="price"', CACHE))
o.append(ea.under(3, ea.find('get("name")'), 'get("name")', CACHE))
o.append(ea.under(3, ea.find('get("price")'), 'get("price")', CACHE))
o.append(tag(96, 196 + ea.h + 144, "input의 name이 formData.get의 이름이에요 (HTML과 CSS 5강)", CACHE, 3, 27, lead=False))
o.append(why("함수를 action에 바로 넣으면 보낼 주소와 fetch 코드를 따로 만들지 않아도 돼요", 4))
W("action", o, "app/admin/actions.ts를 만들어요. 맨 위에 \"use server\";를 적고 async 함수 createMenu를 내보내요. 이 두 가지가 Server Action의 조건이에요. 함수는 FormData 하나를 받아서 name과 price를 꺼내고 addMenu로 저장한 뒤 updateTag(\"menus\")를 불러요. page.tsx는 HTML과 CSS 5강에서 배운 form 그대로인데 action에 주소 대신 createMenu 함수를 넣었어요. input의 name이 formData.get으로 꺼내는 이름이에요. page.tsx에는 metadata로 title 가게 관리와 8강의 robots index false도 적어서 검색에서 빼요. app/layout.tsx의 메뉴 줄에는 관리 링크를 더해요." + EDIT + " page.tsx는 import와 metadata를 빼고 함수 부분만 보여 줘요." + CLIP)

# press
o = [sec("press")] + head(P2, "누르면 POST /admin 200이 찍히고 다섯째 메뉴가 생겨요")
b1 = Browser(96, 196, 560, "admin_js_filled", url="localhost:3000/admin", h_css=330)
b2 = Browser(760, 196, 560, "admin_js", url="localhost:3000/admin", h_css=440, attrs=rise(1))
o.append(b1.html())
o.append(b2.html())
o.append(arrow(668, 360, 748, 360, BRW, 1, 5, 18))
o.append(box(2, *b2.rect(li_rect("admin_js", "바닐라라떼"), 4), BRW, 5, 8))
MJ = json_tail(SP["admin_js"]["menus"], 8)
ef = Ed(1404, 196, 420, MJ, fname="menus.json", fs=17, min_fs=13, start=len(SP["admin_js"]["menus"].rstrip("\n").split("\n")) - 7, path="data", attrs=rise(3))
o.append(ef.html())
o.append(ef.tint(3, ef.find('"id": 5'), 5, FILEC, 0.35))
LG = [get_line("admin_before")] + logof("admin_js")
tl, tlh, tll = term2(96, 600, 1728, rows_of(LG), 23, "next-cafe · npm run dev")
o.append(tl)
pi = next(i for i, l in enumerate(LG) if "POST /admin" in l)
o.append(tint(2, 112, tll(pi) - 17, 1696, 35, "#7EE787", 0.18))
o.append(tag(96 + 24 + tw(LG[pi], 23) + 30, tll(pi), "주소를 만들지 않았는데 지금 주소로 POST가 갔어요", SRV, 2, 24))
o.append(tag(96, 600 + tlh + 40, "파일 끝에 \"id\": 5 칸이 붙었어요. 다시 쓴 파일은 칸마다 줄이 바뀌지만 내용은 같아요", FILEC, 3, 26, lead=False))
W("press", o, "npm run dev를 켜고 /admin에서 바닐라라떼, 5800을 적고 메뉴 추가를 눌렀어요. 목록 맨 아래에 바닐라라떼 5800원이 생겨요. 터미널을 보면 따로 주소를 만들지 않았는데 지금 페이지 주소인 /admin으로 POST가 갔어요. 그 아래 └─ ƒ createMenu 줄은 어떤 Server Action이 얼마나 걸렸는지 알려 줘요. data/menus.json 끝에는 \"id\": 5 칸이 붙었어요. JSON.stringify에 null, 2를 넣어 다시 써서 한 줄이던 메뉴가 칸마다 줄이 바뀌지만 내용은 같아요." + SHOT + TERM)

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("formhtml")] + head(P3, "브라우저가 받은 폼에는 method=\"POST\"와 숨은 칸이 붙어요")
FH = form_lines(CAP("admin-form-html.txt"))[:4]
aid = re.search(r"\$ACTION_ID_[0-9a-f]+", FH[1]).group(0)
sv, svh = srcview(96, 196, 1728, FH, "view-source:localhost:3000/admin", fs=22,
                  marks=[(0, 'action=""', BRW, 1), (0, 'method="POST"', BRW, 1), (1, aid, SRV, 2)])
o.append(sv)
o.append(tag(96, 196 + svh + 34, "숨은 칸의 이름이 어느 함수를 부를지 적은 번호예요. 함수 몸통은 어디에도 없어요", SRV, 2, 26, lead=False))
TB = [["action", f"{C('thanks.html')} 같은 주소", f"{C('{createMenu}')} 함수, HTML에는 {C(chr(34) * 2)}(지금 주소)"],
      ["method", f"안 적으면 get, 값이 주소에 실려요", f"늘 {C('POST')}, 값은 요청 안쪽에"],
      ["값을 받는 쪽", "다음 페이지", f"Next 서버의 {C('createMenu(formData)')}"],
      ["숨은 칸", "없어요", f"{C('$ACTION_ID_…')} 함수 번호"]]
o.append(table(96, 196 + svh + 90, 1728, ["", "HTML과 CSS 5강의 HTML 폼", "11강의 Server Action 폼"], TB, [300, 600, 828], rh=78, hh=62, fs=26,
               colors=[SUB, GRAY, BRW], attrs=STAGGER(3, 80)))
W("formhtml", o, "Ctrl+U로 /admin의 소스를 보면 Next가 폼을 조금 바꿔 보냈어요. action은 빈 글자라서 지금 주소로 보내고, method는 POST예요. HTML과 CSS 5강의 폼은 method를 안 적으면 get이라 값이 주소에 붙었지만, Server Action 폼은 늘 POST라 값이 요청 안쪽에 실려요. 첫 칸은 화면에 안 보이는 숨은 칸이에요. 이름 $ACTION_ID_ 뒤 숫자가 어느 함수를 부를지 적은 번호예요. 함수 몸통은 HTML 어디에도 없어요. 이 번호는 개발 서버를 다시 켜거나 build하면 바뀔 수 있어요. 소스 보기 화면은 받은 HTML을 옮겨 그린 그림이고, 긴 class 값은 …로 줄였어요.")

# two places for "use server"
o = [sec("usesrv")] + head(P3, "\"use server\"는 파일 맨 위나 함수 몸통 맨 위에 적어요")
e1 = ed("app/admin/actions.ts", left=96, top=236, w=840, fs=22)
o.append(p(f"position:absolute;left:96px;top:190px;font-size:28px;font-weight:900;color:{SRV}", "파일 맨 위 (이 챕터)"))
o.append(e1.html())
o.append(e1.tint(1, 0, 1, SRV, 0.35))
o.append(tag(96, 236 + e1.h + 40, "이 파일이 내보내는 async 함수가 모두 Server Action", SRV, 1, 26, lead=False))
INL = ["export default async function AdminPage() {", "  async function createMenu(formData: FormData) {", '    "use server";', "    // … addMenu, updateTag", "  }", "", "  return <form action={createMenu}>…</form>;", "}"]
e2 = Ed(984, 236, 840, INL, fname="page.tsx", fs=22, path="next-cafe › app › admin › page.tsx", attrs=rise(2))
o.append(p(f"position:absolute;left:984px;top:190px;font-size:28px;font-weight:900;color:{GRAY}", "함수 몸통 맨 위", fade(2)))
o.append(e2.html())
o.append(e2.tint(3, 2, 1, SRV, 0.35))
o.append(tag(984, 236 + e2.h + 40, "서버 컴포넌트 안의 그 함수 하나만", GRAY, 3, 26, lead=False))
o.append(card(96, 770, 1728, 170, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "12강에서는 'use client' 폼이 같은 createMenu를 import해요")
              + p(f"margin-top:8px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "클라이언트 컴포넌트는 맨 위에 \"use server\"가 적힌 파일에서만 Server Action을 가져올 수 있어서, 처음부터 actions.ts로 나눠요"), 4, SRV))
o.append(why("파일 맨 위에 적어 두면 여러 페이지와 12강의 클라이언트 폼이 같은 함수를 import해요", 4))
W("usesrv", o, "\"use server\"를 적는 자리는 둘이에요. 파일 맨 위에 적으면 그 파일이 내보내는 async 함수가 모두 Server Action이에요. 서버 컴포넌트 안에서 async 함수를 만들고 그 몸통 맨 위에 적으면 그 함수 하나만 Server Action이에요. 둘 다 폼에서 똑같이 동작하고, 오른쪽 모양도 이 앱에서 실제로 돌려 숨은 칸이 생기는 것을 확인했어요. 이 챕터는 파일 맨 위(actions.ts)를 써요. 12강에서 'use client' 폼이 같은 createMenu를 import하는데, 클라이언트 컴포넌트는 맨 위에 \"use server\"가 적힌 파일에서만 Server Action을 가져올 수 있기 때문이에요." + EDIT + " 오른쪽 코드는 몸통 자리만 보이게 줄였어요.")

# formData.get
o = [sec("formget")] + head(P3, "formData.get은 늘 글자나 null을 돌려줘요")
el = ed("app/admin/actions.ts", left=96, top=196, w=1040, fs=21, a=5, b=13, state="formlog")
o.append(el.html())
FL = logof("formlog")
FL = FL[:FL.index("}") + 1] if "}" in FL else FL
tf, tfh, tfl = term2(1200, 196, 624, rows_of(FL[:2]), 26, "npm run dev")
o.append(tf)
i1 = el.find('typeof')
i2 = el.find('"size"')
o.append(el.lsp(1, i1, 1, SRV))
o.append(link(1, el.left + el.w - 10, el.cy(i1), 1210, tfl(0), SRV))
o.append(box(1, 1200 + 24 + tw("흑임자라떼 ", 26) - 8, tfl(0) - 20, tw("string", 26) + 16, 40, SRV, 4, 6))
o.append(el.lsp(2, i2, 1, ERRC))
o.append(link(2, el.left + el.w - 10, el.cy(i2), 1210, tfl(1), ERRC))
o.append(lspot_off(3))
o.append(tag(1200, 196 + tfh + 40, "type=\"number\" 칸도 값은 글자예요", SRV, 1, 26, lead=False))
o.append(tag(1200, 196 + tfh + 86, "없는 이름을 물으면 null", ERRC, 2, 26, lead=False))
TBF = [[C('Number(formData.get("price"))'), C("6000", BRW), "글자를 숫자로 바꿔서 저장해요"],
       [C("String(null)"), C('"null"', ERRC), "이름이 null이라는 메뉴가 생겨요"],
       [C("Number(null)"), C("0", ERRC), "0원짜리 메뉴가 생겨요 (8파트)"]]
o.append(table(96, 196 + el.h + 70, 1728, ["바꾸기", "결과", "그래서"], TBF, [700, 260, 768], rh=76, hh=60, fs=26, attrs=STAGGER(3, 80)))
o.append(why("폼 값은 늘 글자로 와서, 숫자 칸은 서버에서 Number()로 바꿔야 계산하고 비교해요", 4))
W("formget", o, "createMenu가 받는 FormData는 HTML과 CSS 5강에서 본 이름=값 짝을 담은 상자예요. 잠깐 console.log 줄을 넣고 흑임자라떼, 6000을 보내 봤어요. 서버에서 도는 함수라 결과는 브라우저 Console이 아니라 npm run dev 터미널에 찍혀요. formData.get(\"name\")은 흑임자라떼, price의 typeof는 string이에요. type=\"number\" 칸에서 와도 값은 글자라서 Number()로 바꿔요. 폼에 없는 이름 size를 물으면 null이에요. String(null)은 \"null\", Number(null)은 0이라 이름을 잘못 적으면 오류 없이 이상한 메뉴가 들어가요." + SHOT.replace("브라우저 화면은", "보낸 값은") + TERM + EDIT)

# Object.fromEntries
o = [sec("entries")] + head(P3, "Object.fromEntries로 한 번에 바꾸면 숨은 칸도 따라와요")
bf = Browser(96, 236, 760, "formlog_filled", url="localhost:3000/admin", h_css=220)
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{BRW}", "보낸 폼"))
o.append(bf.html())
ins = [x["rect"] for x in dom("formlog_filled")["input"]]
vis = [r for r in ins if r[2] > 0]
for k, (r, t) in enumerate(zip(vis, ["name", "price"])):
    x, y = bf.pt(r[0] + r[2] / 2, r[1] + r[3])
    o.append(label(x, y + 34, t, BRW, 1, 24))
o.append(label(96 + 380, 236 + bf.h + 96, "$ACTION_ID_… (화면에 안 보이는 숨은 칸)", SRV, 2, 24, mono=False))
OBJ = FL[2:]
tg, tgh, tgl = term2(960, 236, 864, rows_of(OBJ), 20, "npm run dev")
o.append(tg)
ai = next(i for i, l in enumerate(OBJ) if "$ACTION_ID" in l)
o.append(box(2, 960 + 24 + tw("  ", 20) - 6, tgl(ai) - 17, tw(OBJ[ai].strip(), 20) + 12, 34, SRV, 4, 6))
o.append(tint(1, 976, tgl(ai + 1) - 15, 832, 60, "#7EE787", 0.16))
ec = Ed(960, 236 + tgh + 40, 864, ["const data = Object.fromEntries(formData);", "const name = String(data.name);", "const price = Number(data.price);"], fname="actions.ts", fs=22, path="쓸 칸만 골라 써요", attrs=rise(3))
o.append(ec.html())
o.append(card(96, 236 + bf.h + 150, 760, 190, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "칸이 많으면 객체 하나로 바꾸면 편해요")
              + p(f"margin-top:10px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "공식 문서 말대로 $ACTION_ 칸이 섞여 있어요. 객체를 통째로 저장하지 말고 쓸 칸만 꺼내요"), 3, SRV))
W("entries", o, "칸이 많으면 하나씩 get하지 않고 Object.fromEntries(formData)로 한 번에 객체로 바꿀 수 있어요. 같은 폼을 브라우저에서 보내고 찍어 봤더니 name과 price 말고 $ACTION_ID_로 시작하는 칸이 하나 더 들어 있어요. 화면에 안 보이는 숨은 칸이 같이 실려 온 거예요. 공식 문서(Forms 가이드)도 $ACTION_로 시작하는 칸이 섞일 수 있다고 적어 두었어요. 그래서 객체를 통째로 파일에 넣지 말고 쓸 칸만 골라서 써요." + SHOT + TERM + " 숫자는 실행할 때마다 달라요.")

# menus from file, notice from python
o = [sec("twosrc")] + head(P3, "메뉴는 data/menus.json에서, 공지는 파이썬 서버에서 받아요")
bn = Browser(96, 196, 600, "menu_before", url="localhost:3000/menu", h_css=780)
o.append(bn.html())
ntc = next(x["rect"] for x in dom("menu_before")["p"] if x["text"].startswith("이번 주는"))
o.append(box(1, *bn.rect(ntc, 6), PYC, 5, 10))
h2 = next(x["rect"] for x in dom("menu_before")["h2"] if x["text"].startswith("아메리카노"))
o.append(box(2, *bn.rect(h2, 6), FILEC, 5, 10))
ML = log_lines(SP["menu_before"]["log"])[:5]
tm, tmh, tml = term2(780, 196, 1044, rows_of(ML), 24, "next-cafe · npm run dev")
o.append(tm)
for k, l in enumerate(ML):
    if "menus.json" in l:
        o.append(tint(2, 796, tml(k) - 18, 1012, 36, FILEC, 0.30))
    elif "공지" in l:
        o.append(tint(1, 796, tml(k) - 18, 1012, 36, "#8AA1C0", 0.30))
o.append(tag(780, 196 + tmh + 44, "공지: Notice가 파이썬 서버(MENU_API_URL)에 물어요", PYC, 1, 27, lead=False))
o.append(tag(780, 196 + tmh + 94, "메뉴: getMenus()가 data/menus.json을 읽어요", FILEC, 2, 27, lead=False))
o.append(card(780, 196 + tmh + 150, 1044, 190, p(f"font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "바꿀 데이터만 Next 서버로 옮겼어요. 공지는 바꿀 일이 없어서 파이썬 서버에 그대로 둬요")
              + p(f"margin-top:8px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "Cache가 붙은 줄은 7강의 메모에서 꺼낸 것이에요"), 3, LINE))
W("twosrc", o, "메뉴 파일을 옮겼지만 파이썬 서버는 계속 켜 둬요. /menu를 열 때 터미널을 보면 메뉴는 menus.json에서 읽고, 공지는 여전히 파이썬 서버에 물어요. 공지(components/Notice.tsx)는 바꿀 일이 없어서 그대로 두었어요. 회색 Cache가 붙은 줄은 7강에서 붙인 \"use cache\" 메모에서 꺼낸 거예요. 이 덱에서는 바꿀 데이터만 Next 서버로 옮겼어요. 데이터베이스로 옮기는 것은 뒤의 Supabase 강의에서 해요." + SHOT + TERM)

# =====================================================================================================================
# Part 4: refresh the screen after saving
# =====================================================================================================================
o = [sec("noupd")] + head(P4, "updateTag를 빼면 파일에는 있는데 목록에는 없어요")
en = ed("app/admin/actions.ts", left=96, top=196, w=700, fs=21, state="noupdate")
o.append(en.html())
o.append(tag(96, 196 + en.h + 36, "updateTag 줄과 import를 지웠어요", CACHE, None, 25, lead=False))
bu = Browser(860, 196, 480, "noupdate_reload", url="localhost:3000/admin", h_css=440, attrs=rise(1))
o.append(bu.html())
o.append(box(2, *bu.rect(li_rect("noupdate_reload", "녹차"), 4), ERRC, 5, 8))
NM = json_tail(SP["noupdate"]["menus"], 8)
eu = Ed(1404, 196, 420, NM, fname="menus.json", fs=17, min_fs=13, start=len(SP["noupdate"]["menus"].rstrip("\n").split("\n")) - 7, path="data", attrs=rise(1))
o.append(eu.html())
o.append(eu.tint(2, eu.find('"id": 5'), 5, FILEC, 0.35))
o.append(tag(860, 196 + bu.h + 36, "새로고침해도 녹차에서 끝나요", ERRC, 2, 25, lead=False))
o.append(tag(1404, 196 + eu.h + 36, "파일에는 들어갔어요", FILEC, 2, 25, lead=False))
NL = logof("noupdate") + log_lines(SP["noupdate_reload"]["log"])
TNY = 196 + bu.h + 90
tn, tnh, tnl = term2(96, TNY, 1728, rows_of(NL), 23, "next-cafe · npm run dev", attrs=rise(3))
o.append(tn)
for i, l in enumerate(NL):
    if l.startswith(" Cache"):
        o.append(tint(3, 112, tnl(i) - 17, 1696, 35, "#E3B341", 0.25))
o.append(tag(96, TNY + tnh + 36, "메뉴를 읽은 줄은 Cache가 붙은 것뿐이에요. 파일을 다시 읽지 않았어요", CACHE, 3, 26, lead=False))
W("noupd", o, "actions.ts에서 updateTag 줄을 지우고 같은 메뉴를 넣어 봤어요. data/menus.json에는 5번 바닐라라떼가 들어가요. 그런데 /admin 목록은 녹차에서 끝나고, 새로고침해도 그대로예요. 터미널에서 메뉴를 읽은 줄은 Cache가 붙은 것뿐이에요. 7강에서 getMenus()에 \"use cache\"와 cacheLife(\"hours\")를 달았으니 Next 서버는 처음 읽은 메뉴 네 개를 한 시간 동안 메모에서 꺼내 써요. 파일이 바뀐 것은 몰라요." + SHOT + TERM)

# updateTag
o = [sec("updtag")] + head(P4, "updateTag(\"menus\")가 메모를 버리면 파일을 다시 읽어요")
UA = logof("admin_js")
tu, tuh, tul = term2(96, 236, 1080, rows_of(UA), 23, "updateTag(\"menus\")를 넣었을 때")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{SRV}", "메뉴를 넣은 뒤 같은 응답 안에서"))
o.append(tu)
o.append(underline(1, 96 + 24, 96 + 24 + tw(UA[0], 23), tul(0) + 18, FILEC, 5))
o.append(tag(96 + 24 + tw(UA[0], 23) + 30, tul(0), "Cache가 없는 줄: 파일을 진짜로 다시 읽었어요", FILEC, 1, 24))
# memo diagram
DX, DY = 96, 560
o.append(nbox(DX, DY, 520, 150, 'getMenus()', CACHE, 'cacheTag("menus")\n메모: 메뉴 네 개', 2, fs=32, subfs=22))
for k, pth in enumerate(["/admin", "/menu", "/menu/[id]", "/api/menus"]):
    y = DY - 20 + k * 62
    o.append(chip(820, y, pth, BRW, fade(3), 24))
    o.append(arrow(626, DY + 75, 808, y + 26, CACHE, 3, 3, 14))
o.append(chip(DX, DY + 250, 'updateTag("menus")', SRV, rise(4), 28))
o.append(arrow(DX + 170, DY + 240, DX + 170, DY + 162, SRV, 4, 6, 20, dash=True))
o.append(tag(DX + 420, DY + 236, "태그 menus를 단 메모를 모두 버려요", SRV, 4, 26, lead=False))
o.append(tag(DX + 420, DY + 282, "그래서 네 주소가 같이 새 메뉴를 보여요", BRW, 4, 26, lead=False))
o.append(why("메뉴를 쓰는 페이지마다 따로 지우지 않고, 태그 하나로 한 번에 버려요", 5))
W("updtag", o, "updateTag(\"menus\")를 다시 넣고 보내면 POST 바로 위에 Cache가 없는 menus.json에서 메뉴를 읽어요 줄이 찍혀요. 메모를 버렸으니 파일을 진짜로 다시 읽은 거예요. 7강에서 getMenus()에 cacheTag(\"menus\")를 달아 두었어요. /admin, /menu, /menu/[id], /api/menus가 모두 이 getMenus()를 써요. updateTag는 이 태그를 단 메모를 모두 버려서 네 주소가 같이 새 메뉴를 보여요. 그리고 지금 화면도 같은 응답에서 새로 그려 보내요." + TERM)

# compare with 100's revalidateTag
o = [sec("cmp100")] + head(P4, "revalidateTag는 다음 손님부터, updateTag는 지금 화면부터 바뀌어요")


def lane(y, title, color, where, steps):
    out = [p(f"position:absolute;left:96px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{color}", e(title)),
           p(f"position:absolute;left:96px;top:{y + 48}px;font-size:24px;color:{SUB}", e(where))]
    x = 96
    for k, (t, c, order) in enumerate(steps):
        wd = 390
        out.append(nbox(x, y + 110, wd, 120, t, c, None, order, fs=26))
        if k:
            out.append(arrow(x - 46, y + 170, x - 8, y + 170, GRAY, order, 4, 14))
        x += wd + 56
    return out


o += lane(200, 'revalidateTag("menus", "max")', CACHE, "7강 · Route Handler(/api/revalidate/menus)에서 불러요",
          [("메모에 옛 값 표시", CACHE, 1), ("다음 손님: 옛 메뉴 먼저", CACHE, 2), ("뒤에서 새로 받기", GRAY, 2), ("그다음 손님: 새 메뉴", BRW, 2)])
o += lane(500, 'updateTag("menus")', SRV, "11강 · Server Action 안에서만 불러요",
          [("메모를 바로 버리기", SRV, 3), ("새로 읽을 때까지 기다리기", SRV, 4), ("같은 응답에 새 화면", BRW, 4)])
o.append(caption(830, "메뉴를 넣은 사람이 바로 봐야 하는 Server Action에서는 updateTag를 써요", 5, INK, 30))
W("cmp100", o, "7강에서는 파이썬 서버의 메뉴를 바꾼 뒤 /api/revalidate/menus를 열어 revalidateTag로 메모를 버렸어요. 두 번째 칸이 \"max\"면 메모에 옛 값 표시만 해요. 다음 손님은 옛 메뉴를 먼저 받고, 그사이 뒤에서 새로 받아 둬요. updateTag는 메모를 바로 버리고, 다음에 읽을 때 새 값을 받을 때까지 기다려요. 그리고 Server Action의 응답에 지금 화면을 새로 그려 실어요. 그래서 방금 메뉴를 넣은 사람이 바로 자기 메뉴를 봐요. 공식 문서는 이것을 read-your-own-writes라고 불러요. updateTag는 Server Action 안에서만 부를 수 있어요(8파트에서 Route Handler에서 불러 봐요).")

# refresh / revalidatePath / updateTag measured
o = [sec("refresh")] + head(P4, "refresh(), revalidatePath, updateTag는 버리는 범위가 달라요")
CMP = {}
cur = None
for l in CAP("compare-sh.txt").rstrip("\n").split("\n"):
    if l.startswith("== "):
        cur = l[3:]
        CMP[cur] = {}
    else:
        k, v = l.rsplit(" ", 1)
        CMP[cur][k.strip()] = v


def cell(v):
    return f'<b style="color:{BRW}">보여요</b>' if v == "1" else f'<span style="color:{ERRC}">안 보여요</span>'


ROWN = [("none", "아무것도 안 부름"), ("refresh", "refresh()"), ("revalidatePath", 'revalidatePath("/admin")'), ("updateTag", 'updateTag("menus")')]
TR = [[C(lab) if k else lab] + [cell(CMP[key][c]) for c in ("/admin", "/menu", "/api/menus", "menus.json")] for k, (key, lab) in enumerate(ROWN)]
o.append(table(96, 200, 1728, ["createMenu 끝 줄", "/admin", "/menu", "/api/menus", "menus.json"], TR, [640, 272, 272, 272, 272], rh=104, hh=70, fs=28,
               attrs=STAGGER(1, 120)))
o.append(outline(2, 96, 200 + 70 + 104 * 3, 1728, 104, SRV, 4, 10))
o.append(note(96, 760, 1728, "npm run build와 npm start로 띄우고 바닐라라떼를 넣은 뒤 각 주소를 다시 열어 셌어요(tools/compare.sh). npm run dev는 메모를 한 벌만 써서 revalidatePath(\"/admin\") 뒤에 /menu도 바뀌어 보일 수 있어요.", SUB, 25, fade(3)))
o.append(card(96, 860, 1728, 100, p(f"font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", f"{C('refresh()')}는 메모는 두고 화면만, {C('revalidatePath')}는 그 주소만, {C('updateTag')}는 태그를 단 메모 모두를 버려요"), 3, LINE).replace("padding:24px 30px", "padding:22px 30px"))
W("refresh", o, "createMenu의 끝 줄만 바꿔 가며 npm run build, npm start로 띄우고 메뉴를 하나 넣은 뒤 세 주소를 다시 열어 바닐라라떼가 보이는지 셌어요. 파일에는 넷 다 들어가요. refresh()는 메모는 그대로 두고 지금 화면만 다시 그려서 옛 메뉴예요. 매번 받는 대기 번호처럼 캐시를 쓰지 않는 값이 바뀌었을 때 써요. revalidatePath(\"/admin\")은 그 주소 하나의 메모만 버려서 /admin만 바뀌고, 같은 메뉴를 쓰는 /menu와 /api/menus는 옛 목록이에요. updateTag(\"menus\")는 태그를 단 메모를 모두 버려서 셋 다 바뀌어요. 여러 페이지가 같이 쓰는 메뉴에는 태그가 맞아요. npm run dev에서는 메모를 한 벌만 써서 차이가 잘 안 보이니 build와 start에서 비교해요. 표의 값은 tools/compare.sh가 실제로 센 결과예요.")

# redirect
o = [sec("redir")] + head(P4, "redirect로 넣은 메뉴의 상세 페이지로 보내요")
er = ed("app/admin/actions.ts", left=96, top=196, w=900, fs=20, state="redirect")
o.append(er.html())
ri = er.find("redirect(`")
o.append(er.boxw(1, ri, "redirect(`/menu/${menu.id}`);", SRV))
o.append(er.tint(2, er.find('updateTag('), 1, CACHE, 0.30))
o.append(tag(96, 196 + er.h + 36, "redirect는 그 자리에서 함수를 끝내요 (4강의 notFound처럼)", SRV, 1, 24, lead=False))
o.append(tag(96, 196 + er.h + 76, "그래서 updateTag는 꼭 redirect 위에 적어요", CACHE, 2, 24, lead=False))
RH = CAP("redirect-headers.txt").rstrip("\n").split("\n")
th, thh, thl = term2(96, 196 + er.h + 112, 900, [("out", l) for l in RH], 22, "JavaScript 없이 보냈을 때 받은 머리말", attrs=rise(3))
o.append(th)
o.append(box(3, 96 + 24 + tw("HTTP/1.1 ", 22) - 6, thl(0) - 17, tw("303 See Other", 22) + 12, 34, SRV, 4, 6))
brd = Browser2(1080, 196, 744, "redirect", url="localhost:3000/menu/5", h_css=560, tab=SP["redirect"]["title"], attrs=rise(4))
o.append(brd.html())
o.append(tag(1080, 196 + brd.h + 36, "JavaScript를 켜면 깜빡임 없이 바로 /menu/5예요", BRW, 4, 24, lead=False))
o.append(why("next/navigation의 redirect를 쓰면 저장한 뒤 보여 줄 페이지를 서버에서 정해요", 5))
W("redir", o, "넣은 뒤 목록이 아니라 그 메뉴의 상세 페이지를 보여 주고 싶으면 next/navigation의 redirect를 맨 끝에 불러요. addMenu가 돌려준 menu의 id로 /menu/5를 만들어요. JavaScript 없이 폼을 보내면 응답이 HTTP/1.1 303 See Other와 Location: /menu/5예요. 303은 결과는 저 주소에서 보라는 뜻이라 브라우저가 /menu/5를 열어요. JavaScript를 켜 둔 브라우저에서는 303 대신 Server Action의 응답에 /menu/5로 가라는 내용이 실려 와서, 깜빡임 없이 바로 /menu/5로 바뀌어요. redirect는 4강의 notFound()처럼 그 자리에서 함수를 끝내요. 그래서 updateTag는 꼭 그 위에 적어요." + SHOT + TERM)
