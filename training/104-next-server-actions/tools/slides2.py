# Slides of deck 104, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8, P9 = "5. JavaScript를 꺼도 되는 폼", "6. 누구나 부를 수 있는 주소", "7. 비교하기", "8. 오류와 함정", "9. 실제 상황"
PUB = json.load(open(os.path.join(HERE, "out", "public.json")))["steps"]
WRAPN = " 창보다 긴 줄은 낱말 사이에서 다음 줄로 넘겨 보여 줘요."


def wrap_rows(rows, w, fs, indent="  "):
    """Terminal rows wrapped at spaces where a line is wider than the window, the way the terminal would wrap it."""
    room = w - 110
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        first = True
        while tw(l, fs) + (pre if first else 0) > room:
            cut = len(l)
            while cut > 0 and tw(l[:cut], fs) + (pre if first else 0) > room:
                cut = l.rfind(" ", 0, cut)
            if cut <= 0:
                break
            out.append((k if first else ("out" if k == "cmd" else k), l[:cut]))
            l = indent + l[cut + 1:]
            first = False
        out.append((k if first else ("out" if k == "cmd" else k), l))
    return out


def cmd_lines(cmd, parts):
    """A long command shown on several lines with ' \\' at each break (the shell reads it as one line)."""
    rows = []
    for i, part in enumerate(parts):
        last = i == len(parts) - 1
        rows.append(("cmd" if i == 0 else "out", ("" if i == 0 else "  ") + part + ("" if last else " \\")))
    assert " ".join(parts) == cmd, (cmd, parts)
    return rows


def curl_post_rows(c):
    """Breaks a curl POST line of tools/public.js before -H and before the second --form-string."""
    c = loc(c)
    a = c.index(" -H ")
    b = c.index(' --form-string "name=')
    return cmd_lines(c, [c[:a], c[a + 1:b], c[b + 1:]])


# =====================================================================================================================
# Part 5: the form without JavaScript
# =====================================================================================================================
o = [sec("nojs")] + head(P5, "JavaScript를 꺼도 폼이 보내지고 목록에 붙어요")
o.append(keys(1, 96, 196, "F12", 26))
o.append(keys(1, 236, 196, "Ctrl+Shift+P", 26))
cmdm = (f'<div style="height:58px;display:flex;flex-direction:row;align-items:center;padding:0 18px;border-bottom:1px solid #DADCE0">'
        + p(f"font-family:{MONO};font-size:22px;color:#1F1F1F", "&gt;Disable JavaScript") + '</div>'
        + f'<div style="height:56px;display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 18px;background:#E8F0FE">'
        + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:#1F1F1F", "Disable JavaScript") + p(f"font-family:{SANS};font-size:19px;color:#5F6368", "Debugger") + '</div>'
        )
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:290px;width:520px;border-radius:12px;overflow:hidden;background:#FFFFFF;border:2px solid #DADCE0;box-shadow:0 12px 30px rgba(29,35,48,.12)">{cmdm}</div>')
o.append(note(96, 486, 520, "DevTools의 명령 메뉴(그림)예요. 고른 뒤 새로고침해요", SUB, 22))
o.append(card(96, 600, 520, 130, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "다 보면 같은 메뉴에서 Enable JavaScript로 되돌려요"), 4, LINE))
bn1 = Browser(680, 196, 540, "admin_nojs_filled", url="localhost:3000/admin", h_css=560, attrs=rise(2))
bn2 = Browser(1284, 196, 540, "admin_nojs", url="localhost:3000/admin", h_css=560, attrs=rise(3))
o.append(bn1.html())
o.append(bn2.html())
o.append(arrow(1226, 330, 1278, 330, BRW, 3, 5, 16))
o.append(box(3, *bn2.rect(li_rect("admin_nojs", "흑임자라떼"), 4), BRW, 5, 8))
NJ = logof("admin_nojs")
tj, tjh, tjl = term2(96, 790, 1728, rows_of(NJ), 23, "next-cafe · npm run dev", attrs=rise(4))
o.append(tj)
pj = next(i for i, l in enumerate(NJ) if "POST /admin" in l)
o.append(tag(96 + 24 + tw(NJ[pj], 23) + 30, tjl(pj), "아래에 createMenu 줄이 없어요. 브라우저가 폼을 그대로 보냈어요", SRV, 4, 24))
W("nojs", o, "JavaScript를 끄면 폼이 안 될까요? 돼요. F12로 DevTools를 열고 Ctrl+Shift+P(Mac은 Cmd+Shift+P)로 명령 메뉴를 열어 Disable JavaScript를 고르고 새로고침해요. 흑임자라떼, 6000을 넣고 누르면 페이지가 한 번 새로 열리면서 목록 맨 아래에 흑임자라떼 6000원이 붙어요. 9쪽에서 본 것처럼 HTML 자체가 method=\"POST\" 폼이고 숨은 칸에 함수 번호가 있으니, JavaScript 없이도 브라우저가 HTML과 CSS 5강의 폼처럼 그냥 보내요. 터미널에는 POST /admin 200만 있고 └─ ƒ createMenu 줄이 없어요. 다 보면 같은 메뉴에서 Enable JavaScript로 되돌려요." + " 브라우저 화면은 JavaScript를 끈 Chromium(Playwright의 javaScriptEnabled false)에서 실제로 누르고 찍은 캡처이고, DevTools 명령 메뉴는 그림이에요(글꼴은 리눅스의 나눔고딕이에요)." + TERM)

# curl with the hidden field
o = [sec("curl")] + head(P5, "curl로 숨은 칸을 그대로 보내도 저장돼요")
S1 = CAP("curl-step1.txt").rstrip("\n").split("\n")
S2 = CAP("curl-step2.txt").rstrip("\n").split("\n")
S3 = CAP("curl-step3.txt").rstrip("\n").split("\n")
c2 = S2[0][2:]
i1, i2, i3 = c2.index(" -H "), c2.index(" --form-string '"), c2.index(' --form-string "name=')
i4 = c2.index(' --form-string "price=')
CR = ([("cmd", S1[0][2:]), ("out", S1[1])]
      + cmd_lines(c2, [c2[:i1], c2[i1 + 1:i2], c2[i2 + 1:i3], c2[i3 + 1:i4], c2[i4 + 1:]]) + [("ok", S2[1])]
      + [("cmd", S3[0][2:])] + [("out", l) for l in S3[1:]])
tc, tch, tcl = term2(96, 196, 1180, CR, 21, "다른 터미널 · ~/next-cafe")
o.append(tc)
aid = S1[1]
o.append(underline(1, 96 + 24, 96 + 24 + tw(aid, 21), tcl(1) + 15, SRV, 5))
o.append(box(2, 96 + 24 + tw("  --form-string '", 21) - 4, tcl(4) - 16, tw(aid + "=", 21) + 8, 32, SRV, 4, 6))
o.append(box(3, 96 + 24 - 6, tcl(7) - 17, tw("200", 21) + 12, 34, BRW, 4, 6))
o.append(tint(4, 112, tcl(9) - 15, 1148, 31.5 * 5 - 2, FILEC, 0.25))
RX = 1330
o.append(tag(RX, tcl(1), "1. 소스에서 숨은 칸 이름을 찾아요", SRV, 1, 26, lead=False))
o.append(tag(RX, tcl(4), "2. 그 이름=빈 값으로 같이 보내요", SRV, 2, 26, lead=False))
o.append(tag(RX, tcl(7), "3. 200, 화면 없이 저장됐어요", BRW, 3, 26, lead=False))
o.append(tag(RX, tcl(11), "4. 파일에 5번이 들어갔어요", FILEC, 4, 26, lead=False))
o.append(note(RX, tcl(13) - 10, 494, "$로 시작하는 이름은 작은따옴표로 감싸요. 큰따옴표 안에서는 셸이 변수로 읽어 지워요", SUB, 23, fade(4)))
o.append(why("--form-string은 값을 글자 그대로 폼 칸으로 보내요(-F는 @로 시작하면 파일로 읽어요)", 5))
W("curl", o, "JavaScript를 끈 폼이 하는 일을 curl로 똑같이 해 봐요. 첫 줄은 /admin의 HTML에서 grep -o로 숨은 칸 이름만 뽑아요. 둘째 명령은 그 이름을 칸 이름으로, 값은 비워서 name, price와 같이 보내요. -H \"Origin: ...\"은 브라우저가 늘 붙이는 어느 사이트에서 보냈는지 머리말이에요. 200이 오고 data/menus.json에 5번 바닐라라떼가 들어가요. 숫자는 내 화면에 나온 값으로 바꿔요. 이름이 $로 시작해서 작은따옴표로 감싸요. --form-string은 값을 글자 그대로 보내서, -F처럼 @로 시작하는 값을 파일로 읽지 않아요." + TERM + " 둘째 명령은 실제로 한 줄로 쳤고, 읽기 쉽게 줄 끝 \\로 나눠 보여 줘요.")

# JS on and off
o = [sec("jsonoff")] + head(P5, "JavaScript를 켜면 바뀐 조각을, 끄면 페이지 전체를 받아요")
PJ, PN = SP["admin_js"]["posts"][0], SP["admin_nojs"]["posts"][0]
for x, t, col, order in [(96, "JavaScript 켬", BRW, 1), (984, "JavaScript 끔", GRAY, 2)]:
    o.append(card(x, 200, 840, 250, "", order, col).replace("border:2px", "border:4px"))
    o.append(p(f"position:absolute;left:{x}px;top:222px;width:840px;text-align:center;font-size:32px;font-weight:900;color:{col}", t, fade(order)))
for k, (x, post, col, order) in enumerate([(96, PJ, BRW, 1), (984, PN, GRAY, 2)]):
    o.append(p(f"position:absolute;left:{x}px;top:300px;width:840px;text-align:center;font-family:{MONO};font-size:60px;font-weight:900;color:{col}", f"{post['bytes']:,}바이트", COUNT(order)))
    o.append(p(f"position:absolute;left:{x}px;top:392px;width:840px;text-align:center;font-family:{MONO};font-size:24px;color:{SUB}", e(post["contentType"].split(";")[0]), fade(order)))
TJ = [["보내는 방법", f"브라우저 코드가 {C('fetch')}로 POST", "브라우저가 폼 그대로 POST"],
      ["요청 머리말", f"{C('Next-Action: ' + PJ['nextAction'][:8] + '…')}", "없어요"],
      ["받는 것", "바뀐 부분 조각", "페이지 전체 HTML"],
      ["화면", "깜빡이지 않고 그 자리에서 바뀌어요", "한 번 깜빡이고 새 페이지"],
      ["개발 서버 로그", f"{C('POST /admin 200')} 아래 {C('└─ ƒ createMenu')}", f"{C('POST /admin 200')}만"]]
o.append(table(96, 490, 1728, ["", "켬", "끔"], TJ, [330, 760, 638], rh=78, hh=56, fs=26, colors=[SUB, BRW, GRAY], attrs=STAGGER(3, 80)))
W("jsonoff", o, "같은 폼을 JavaScript를 켜고 껐을 때 브라우저가 실제로 주고받은 것을 비교했어요. 켜 두면 React가 fetch로 POST를 보내고 요청 머리말에 Next-Action으로 함수 번호를 실어요. 답은 바뀐 부분만 담은 조각(text/x-component)이라 10,270바이트였고, 화면은 깜빡이지 않고 그 자리에서 바뀌어요. 끄면 브라우저가 폼을 그대로 보내고 페이지 전체 HTML(text/html) 18,428바이트를 받아 새 페이지로 열어요. 개발 서버의 └─ ƒ createMenu 줄은 켰을 때만 찍혔어요. 어느 쪽이든 같은 createMenu가 돌고 같은 파일에 써요." + " 숫자와 머리말은 Chromium으로 /admin 폼을 누를 때 브라우저가 받은 POST 응답에서 잰 값이에요(tools/demo.js).")

# =====================================================================================================================
# Part 6: an address anyone can call
# =====================================================================================================================
o = [sec("origin")] + head(P6, "다른 사이트에서 보낸 요청은 Next가 실행하지 않아요")
OR1 = [("cmd", loc(PUB[0]["cmd"])), ("out", PUB[0]["out"].strip())] + curl_post_rows(PUB[1]["cmd"]) + [("err", PUB[1]["out"].strip())]
to, toh, tol = term2(96, 196, 1728, OR1, 22, "다른 터미널 · ~/next-cafe")
o.append(to)
oi = next(i for i, (k, l) in enumerate(OR1) if "other-site" in l)
o.append(box(1, 96 + 24 + tw(OR1[oi][1][:OR1[oi][1].index('"Origin')], 22) - 4, tol(oi) - 17, tw('"Origin: http://other-site.example"', 22) + 8, 34, ERRC, 4, 6))
o.append(tag(96 + 24 + tw(OR1[oi][1], 22) + 40, tol(oi), "다른 사이트에서 보낸 것처럼 적었어요", ERRC, 1, 25))
o.append(box(2, 96 + 24 - 6, tol(len(OR1) - 1) - 17, tw(OR1[-1][1].split(" Internal")[0], 22) + 12, 34, ERRC, 4, 6))
DLG = [l for l in log_lines(PUB[1]["log"]) if l.strip()]
DLG = [l for k, l in enumerate(DLG) if not (l.startswith("⨯ Error: Invalid") and k > 2) and "ignore-listed" not in l and l.strip() not in ("page: '/admin'", "}")]
DR = wrap_rows(rows_of(DLG), 1728, 22)
td, tdh, tdl = term2(96, 196 + toh + 40, 1728, DR, 22, "next-cafe · npm run dev", attrs=rise(3))
o.append(td)
for i, (k, l) in enumerate(DR):
    if "does not match" in l:
        o.append(underline(3, 96 + 24 + tw(l[:l.index("does not match")], 22), 96 + 24 + tw(l[:l.index("does not match")] + "does not match `origin`", 22), tdl(i) + 15, ERRC, 4))
    if "Aborting the action." in l:
        o.append(underline(4, 96 + 24 + tw(l[:l.index("Aborting")], 22), 96 + 24 + tw(l[:l.index("Aborting")] + "Aborting the action.", 22), tdl(i) + 15, ERRC, 4))
o.append(caption(196 + toh + 40 + tdh + 36, "브라우저는 보낸 사이트를 Origin에 적어요. 주소창의 사이트와 다르면 Next가 함수를 부르지 않아요", 4, INK, 28))
W("origin", o, "숨은 칸 이름은 소스 보기로 누구나 볼 수 있으니, 다른 사이트에 폼을 만들어 우리 /admin으로 보내게 할 수도 있을 것 같아요. 그런 요청은 Origin 머리말에 다른 사이트 주소가 적혀 와요. curl로 Origin: http://other-site.example을 적어 보냈더니 500이 와요. 개발 서버에는 주소의 localhost:3000과 origin의 other-site.example이 맞지 않아 Aborting the action, 실행을 그만둔다고 찍히고 Error: Invalid Server Actions request.가 이어져요. 브라우저가 붙이는 Origin은 페이지가 바꿀 수 없어서 Next가 이것으로 다른 사이트의 요청을 막아 줘요." + TERM + WRAPN + " ignore-listed frames와 같은 오류의 둘째 줄들은 줄였어요.")

# forged origin
o = [sec("forged")] + head(P6, "curl은 Origin을 마음대로 적어서 -4500원과 빈 이름도 들어가요")
FG = curl_post_rows(PUB[2]["cmd"]) + [("ok", PUB[2]["out"].strip())] + curl_post_rows(PUB[3]["cmd"]) + [("ok", PUB[3]["out"].strip())]
tf, tfh, tfl = term2(96, 196, 1110, FG, 20, "다른 터미널 · ~/next-cafe")
o.append(tf)
for i, (k, l) in enumerate(FG):
    if "localhost:3000\"" in l and "Origin" in l:
        s_ = l.index('"Origin')
        o.append(box(1, 96 + 24 + tw(l[:s_], 20) - 4, tfl(i) - 15, tw('"Origin: http://localhost:3000"', 20) + 8, 30, ERRC, 4, 6))
TAIL = PUB[4]["out"].rstrip("\n").split("\n")
ej = Ed(96, 196 + tfh + 30, 1110, TAIL[1:-1], fname="menus.json", fs=16, min_fs=14, start=44 - 15 + 2, path="next-cafe › data", attrs=rise(2))
o.append(ej.html())
o.append(ej.boxw(2, ej.find("-4500"), "-4500", ERRC))
o.append(ej.boxw(3, ej.find('"name": ""'), '""', ERRC))
o.append(ej.boxw(3, ej.find('"price": null'), "null", ERRC))
bp = Browser(1264, 196, 560, "public_admin", url="localhost:3000/admin", h_css=560, attrs=rise(2))
o.append(bp.html())
PA = json.load(open(os.path.join(HERE, "out", "public.json")))["admin"]
o.append(box(2, *bp.rect(next(x["rect"] for x in PA if x["text"].startswith("공짜커피")), 4), ERRC, 5, 8))
o.append(box(3, *bp.rect(next(x["rect"] for x in PA if x["text"] == "원"), 4), ERRC, 5, 8))
o.append(tag(1264, 196 + bp.h + 40, "Number(\"abc\")는 NaN, JSON에는 null", ERRC, 3, 24, lead=False))
o.append(tag(1264, 196 + bp.h + 84, "required는 화면에서 누를 때만 막아요", SUB, 4, 24, lead=False))
o.append(tag(1264, 196 + bp.h + 128, "값은 서버에서 다시 검사해요 (12강)", SRV, 4, 24, lead=False))
W("forged", o, "그런데 Origin은 브라우저가 붙일 때만 믿을 수 있어요. curl은 아무 값이나 적을 수 있어요. 우리 주소 localhost:3000을 적고 name=공짜커피, price=-4500을 보내면 200이고 그대로 저장돼요. name을 비우고 price=abc를 보내도 200이에요. Number(\"abc\")는 NaN인데 JSON에는 NaN이 없어서 null로 적혔어요. /admin을 열면 공짜커피 -4500원과 이름 없는 원 줄이 보여요. 브라우저의 required와 type=\"number\"는 화면에서 누를 때만 막아요. 그래서 Server Action은 공개 POST 주소라고 생각하고, 들어온 값은 서버에서 다시 검사해요. 그 검사는 12강에서 Zod로 해요. 누가 보냈는지(로그인) 확인하는 것은 뒤의 강의에서 해요." + " 명령과 결과는 tools/public.js가 같은 개발 서버에 차례로 보내고 받은 실제 값이고, 오른쪽은 그 뒤 Chromium으로 연 /admin 캡처예요." + TERM + " 명령은 한 줄로 쳤고 읽기 쉽게 줄 끝 \\로 나눠 보여 줘요.")

# =====================================================================================================================
# Part 7: compare
# =====================================================================================================================
o = [sec("cmp3")] + head(P7, "같은 앱의 폼에서 데이터를 바꿀 때는 Server Action을 써요")
T3 = [["만드는 곳", "HTML 파일", f"{C('app/api/…/route.ts')}의 {C('GET()')}", f"{C(chr(34) + 'use server' + chr(34))} 파일의 {C('async')} 함수"],
      ["부르는 법", f"{C('action')}에 적은 주소로 보내기", f"정한 주소를 {C('fetch')}, 다른 프로그램도", f"{C('<form action={함수}>')}가 지금 페이지로 POST"],
      ["돌려주는 것", "다음 페이지", f"{C('Response.json(…)')} 데이터", "다시 그린 화면"],
      ["캐시 버리기", "없어요", f"{C('revalidateTag')}, {C('revalidatePath')}", f"{C('updateTag')}, {C('revalidatePath')}, {C('refresh()')}"]]
o.append(table(96, 210, 1728, ["", "HTML과 CSS 5강의 HTML 폼", "Route Handler (6강, 7강)", "Server Action (11강)"], T3, [250, 400, 520, 558], rh=130, hh=70, fs=26,
               colors=[SUB, GRAY, PYC, SRV], attrs=STAGGER(1, 90)))
o.append(outline(2, 96 + 250 + 400 + 520, 210, 558, 70 + 130 * 4, SRV, 4, 12))
o.append(caption(850, "다른 프로그램이 부를 쓰기 주소가 필요하면 14강에서 Route Handler로 만들어요", 3, SUB, 28))
W("cmp3", o, "폼을 보내는 세 가지를 나란히 놓았어요. HTML과 CSS 5강의 HTML 폼은 action에 적은 주소로 보내고 다음 페이지를 받아요. 6강과 7강의 Route Handler는 app/api 아래 route.ts에 GET 같은 함수를 만들고, 내가 정한 주소를 fetch로 불러 데이터를 받아요. 다른 프로그램도 부를 수 있어요. Server Action은 주소를 따로 만들지 않고 <form action={함수}>가 지금 페이지로 POST를 보내 다시 그린 화면을 받아요. 같은 앱의 폼에서 데이터를 바꿀 때는 Server Action을 써요. 휴대폰 앱처럼 다른 프로그램이 부를 쓰기 주소가 필요하면 14강에서 Route Handler로 만들어요.")

o = [sec("choose")] + head(P7, "저장한 뒤 부를 함수는 무엇을 버릴지로 골라요")
CH = [('updateTag("menus")', "태그를 단 메모를 모두 버리고, 지금 화면도 같은 응답에서 새로", "Server Action에서만", SRV),
      ('revalidateTag("menus", "max")', "옛 값 표시만 하고, 다음 손님부터 새로", "Route Handler 등 (7강)", CACHE),
      ('revalidatePath("/admin")', "그 주소 하나의 메모만 버려요", "둘 다", GRAY),
      ("refresh()", "메모는 두고 지금 화면만 다시 그려요", "Server Action에서만", GRAY)]
rows_ = []
for k, (fn, what, where, c) in enumerate(CH):
    rows_.append(f'<div style="height:150px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(fn))
                 + p(f"width:780px;flex:none;font-size:28px;line-height:1.4;color:{INK};word-break:keep-all", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB};word-break:keep-all", e(where)) + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:210px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(outline(2, 86, 204, 1748, 156, SRV, 4, 12))
o.append(caption(850, "여러 페이지가 같이 쓰는 메뉴를 폼에서 바꿨으니 이 챕터는 updateTag(\"menus\")예요", 3, INK, 28))
W("choose", o, "메뉴를 저장한 뒤 부를 함수를 고르는 표예요. 이 챕터처럼 Server Action에서 여러 페이지가 같이 쓰는 데이터를 바꾸고 방금 넣은 사람이 바로 봐야 하면 updateTag예요. 바깥 프로그램이 주소로 알려 주는 경우, 7강의 /api/revalidate/menus처럼 Route Handler에서는 updateTag를 못 쓰니 revalidateTag를 써요. revalidatePath는 그 주소 하나만 버려서 데이터를 한 페이지만 쓸 때 맞아요. refresh()는 메모를 버리지 않고 지금 화면만 다시 그려서, 캐시를 쓰지 않는 값이 바뀌었을 때 써요. updateTag와 refresh()는 Server Action 안에서만 부를 수 있다고 공식 문서에 적혀 있어요.")

# =====================================================================================================================
# Part 8: errors
# =====================================================================================================================
o = [sec("er1")] + head(P8, "\"use server\"를 빠뜨리면 /admin이 500이에요")
e1 = ed("app/admin/actions.ts", left=96, top=196, w=900, fs=22, state="nouse")
o.append(e1.html())
o.append(outline(1, 96 + e1.gut - 8, e1.ly(0) + 2, tw(F("app/admin/actions.ts", "nouse")[0], 22) + 16, e1.fs * e1.lh - 4, ERRC, 3, 6, dash=True))
o.append(tag(96, 196 + e1.h + 30, "이 줄 위에 있던 \"use server\"; 를 지웠어요", ERRC, 1, 25, lead=False))
bu = Browser(1080, 196, 744, "nouse", url="localhost:3000/admin", h_css=230, y0=320, attrs=rise(2))
o.append(bu.html())
NL = log_lines(SP["nouse"]["log"])
i0 = next(i for i, l in enumerate(NL) if l.startswith("⨯ Error"))
NU = [NL[i0], NL[i0 + 1], NL[i0 + 2]] + [l for l in NL if "GET /admin 500" in l]
NR = wrap_rows(rows_of(NU), 1728, 21)
ER1Y = 196 + max(e1.h, bu.h) + 90
tn, tnh, tnl = term2(96, ER1Y, 1728, NR, 21, "next-cafe · npm run dev", attrs=rise(3))
o.append(tn)
for i, (k, l) in enumerate(NR):
    if "action={function createMenu}" in l:
        s_ = l.index("action=")
        o.append(box(4, 96 + 24 + tw(l[:s_], 21) - 4, tnl(i) - 16, tw("action={function createMenu}", 21) + 8, 32, ERRC, 4, 6))
o.append(caption(ER1Y + tnh + 30, "보통 함수는 브라우저로 넘길 수 없어요. \"use server\"가 있어야 번호로 바꿔 넘겨요", 4, INK, 28))
W("er1", o, "actions.ts 맨 위의 \"use server\";를 빠뜨리면 createMenu는 보통 함수가 돼요. /admin을 열면 This page couldn't load와 500이고, 터미널에 Error: Functions cannot be passed directly to Client Components unless you explicitly expose it by marking it with \"use server\".가 찍혀요. 그 아래 <form action={function createMenu} ...>가 문제의 자리예요. form의 action은 브라우저로 넘어가는데 보통 함수는 넘길 수 없어요. \"use server\"가 있어야 Next가 함수를 번호로 바꿔 넘겨요. 파일 맨 첫 줄에 \"use server\";를 다시 적어요." + SHOT + TERM + WRAPN)

o = [sec("er2")] + head(P8, "async를 빼면 Server Actions must be async functions.가 나와요")
e2 = ed("app/admin/actions.ts", left=96, top=196, w=900, fs=22, state="noasync", squig={5: "createMenu"})
o.append(e2.html())
o.append(e2.boxw(1, 5, "export function", ERRC))
o.append(tag(96, 196 + e2.h + 40, "export async function 이어야 해요", ERRC, 1, 27, lead=False))
o.append(tag(96, 196 + e2.h + 90, "네트워크 너머에서 부르는 함수라 늘 기다려야 해요", SUB, 3, 25, lead=False))
ov, ovh = shot_img(1064, 196, 760, "noasync-overlay", (100, 196, 1180, 1220), rise(2))
o.append(ov)
o.append(ring(3, 1064 + (148 - 100) * 760 / 1080, 196 + (396 - 196) * 760 / 1080, 600 * 760 / 1080, 56 * 760 / 1080, ERRC, 5))
W("er2", o, "export function createMenu처럼 async를 빼면 개발 서버가 화면에 Build Error를 띄워요. 메시지는 Server Actions must be async functions.이고 ./app/admin/actions.ts (6:17), 6번째 줄 17번째 칸 createMenu 밑에 ^ 표시가 있어요. Server Action은 브라우저가 네트워크 너머에서 부르는 함수라 늘 기다려야 해서 async여야 해요. async를 적으면 바로 사라져요. 안의 addMenu도 await로 기다려야 파일에 다 쓴 뒤 updateTag가 돌아요." + " 오른쪽은 이 상태로 /admin을 연 Chromium에서 오류 창을 연 실제 캡처예요." + EDIT)

o = [sec("er3")] + head(P8, "가격 칸에 name을 빠뜨리면 오류 없이 0원이 들어가요")
pn = F("app/admin/page.tsx", "noname")
a3 = next(i for i, l in enumerate(pn) if "<form" in l)
b3 = next(i for i, l in enumerate(pn) if "</form>" in l) + 1
e3 = ed("app/admin/page.tsx", left=96, top=196, w=980, fs=21, a=a3, b=b3, state="noname")
o.append(e3.html())
ix = e3.find('type="number"')
o.append(e3.tint(1, ix - 1, 6, ERRC, 0.22))
o.append(tag(96, 196 + e3.h + 40, "name=\"price\" 줄이 없어요. name이 없는 칸은 보내지 않아요", ERRC, 1, 26, lead=False))
b3w = Browser(1140, 196, 684, "noname", url="localhost:3000/admin", h_css=520, attrs=rise(2))
o.append(b3w.html())
o.append(box(2, *b3w.rect(li_rect("noname", "바닐라라떼"), 4), ERRC, 5, 8))
o.append(tag(1140, 196 + b3w.h + 40, "formData.get(\"price\")는 null, Number(null)은 0", ERRC, 3, 25, lead=False))
o.append(why("get(\"이름\")과 input의 name=\"이름\"은 꼭 같은 글자로 적어요", 4))
W("er3", o, "가격 input에서 name=\"price\" 줄을 빠뜨리고 바닐라라떼, 5800을 넣어 봤어요. 오류는 하나도 없는데 목록에 바닐라라떼 0원이 생겨요. 브라우저는 name이 없는 칸을 보내지 않아요(HTML과 CSS 5강). 그래서 formData.get(\"price\")가 null을 받았고 Number(null)은 0이에요. 화면에 5800을 적었는데 0원이 됐으니, 이상한 값이 들어가면 input의 name과 get의 이름이 같은지 먼저 봐요." + SHOT + EDIT + CLIP)

o = [sec("er4")] + head(P8, "redirect 아래의 updateTag는 돌지 않아요")
e4 = ed("app/admin/actions.ts", left=96, top=196, w=960, fs=22, state="redirorder")
o.append(e4.html())
r4 = e4.find("redirect(`")
u4 = e4.find("updateTag(\"menus\")")
o.append(e4.boxw(1, r4, "redirect(`/menu/${menu.id}`);", SRV))
o.append(e4.tint(2, u4, 1, ERRC, 0.30))
o.append(tag(e4.end(u4) + 40, e4.cy(u4), "여기까지 오지 않아요", ERRC, 2, 25))
b4 = Browser2(1120, 196, 704, "redirorder", url="localhost:3000/menu/5", h_css=200, tab=SP["redirorder"]["title"], attrs=rise(3))
o.append(b4.html())
o.append(box(3, *b4.rect(next(x["rect"] for x in dom("redirorder")["p"] if x["text"].startswith("찾는")), 6), ERRC, 5, 8))
RL = log_lines(SP["redirorder"]["log"])
t4, t4h, t4l = term2(96, 196 + max(e4.h, b4.h) + 40, 1728, rows_of(RL), 22, "next-cafe · npm run dev", attrs=rise(4))
o.append(t4)
for i, l in enumerate(RL):
    if "GET /menu/5" in l:
        o.append(tint(4, 112, t4l(i - 1) - 17, 1696, 68, "#E3B341", 0.22))
o.append(tag(96, 196 + max(e4.h, b4.h) + 40 + t4h + 36, "상세 페이지가 메뉴 네 개짜리 옛 메모(Cache)를 읽었어요", CACHE, 4, 26, lead=False))
W("er4", o, "redirect를 먼저 적고 그 아래에 updateTag를 적으면 어떻게 될까요? 누르면 /menu/5로 가긴 하는데 찾는 메뉴가 없어요.가 나오고 탭 제목도 없는 메뉴 | 우리 카페예요. redirect는 4강의 notFound()처럼 그 자리에서 함수를 끝내서 아래 updateTag가 돌지 않았어요. 그래서 상세 페이지가 메뉴 네 개짜리 옛 메모를 읽었어요. 터미널의 GET /menu/5 위 줄에 Cache가 붙어 있어요. updateTag를 redirect 위로 올리면 18쪽처럼 바닐라라떼 상세 페이지가 떠요." + SHOT + TERM + EDIT)

o = [sec("er5")] + head(P8, "Route Handler에서 updateTag를 부르면 오류예요")
e5 = ed("app/api/revalidate/menus/route.ts", left=96, top=196, w=900, fs=24, state="routeupd")
o.append(e5.html())
o.append(e5.boxw(1, e5.find("updateTag(\"menus\")"), 'updateTag("menus")', ERRC))
fix = Ed(1000, 196, 824, ['import { revalidateTag } from "next/cache";', "", "export async function GET() {", '  revalidateTag("menus", "max");', "  return Response.json({ revalidated: true });", "}"],
         fname="route.ts", fs=22, path="7강의 모양 그대로", attrs=rise(4))
o.append(fix.html())
o.append(fix.boxw(4, 3, 'revalidateTag("menus", "max")', CACHE))
RU = [l for l in log_lines(SP["routeupd"]["log"]) if l.strip()]
RU = RU[:2] + [l for l in RU[2:] if "GET /api" in l]
RR = wrap_rows(rows_of(RU), 1728, 21)
t5, t5h, t5l = term2(96, 196 + max(e5.h, fix.h) + 40, 1728, RR, 21, "next-cafe · npm run dev", attrs=rise(2))
o.append(t5)
o.append(underline(3, 96 + 24 + tw("⨯ Error: ", 21), 96 + 24 + tw("⨯ Error: updateTag can only be called from within a Server Action.", 21), t5l(0) + 15, ERRC, 4))
W("er5", o, "7강에서 만든 /api/revalidate/menus의 revalidateTag를 updateTag로 바꿔 보면 주소를 열 때 500이고 Error: updateTag can only be called from within a Server Action.이 찍혀요. 메시지 뒤쪽이 답을 알려 줘요. Route Handler나 다른 곳에서는 revalidateTag를 쓰라고요. updateTag는 방금 저장한 사람에게 새 화면을 같은 응답으로 돌려주는 함수라 Server Action 안에서만 돼요. 주소로 부르는 곳에서는 7강의 모양 그대로 revalidateTag(\"menus\", \"max\")를 써요." + TERM + WRAPN + EDIT)

# =====================================================================================================================
# Part 9: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P9, "메뉴 하나를 넣으면 menus 태그를 쓰는 화면이 한 번에 바뀌어요")
r5 = next(x["rect"] for x in dom("menu_after")["h2"] if x["text"].startswith("바닐라라떼"))
CARDS = [("admin_reload", "localhost:3000/admin", 0, None, "/admin 목록"),
         ("menu_after", "localhost:3000/menu", r5[1] - 420, None, "/menu 다섯째 카드 (new.jpg)"),
         ("menu5", "localhost:3000/menu/5", 0, SP["menu5"]["title"], "/menu/5 탭 제목"),
         ("kiosk", "localhost:3000/kiosk", 0, None, "/kiosk (/api/menus)")]
for k, (st, url, y0, tab, lab) in enumerate(CARDS):
    x = 96 + k * 442
    B = (Browser2 if tab else Browser)(x, 230, 400, st, url=url, h_css=600, y0=y0, attrs=rise(k + 1), **({"tab": tab} if tab else {}))
    o.append(B.html())
    if st == "admin_reload":
        o.append(box(k + 1, *B.rect(li_rect(st, "바닐라라떼"), 3), BRW, 4, 6))
    elif st == "menu_after":
        o.append(box(k + 1, *B.rect(r5, 4), BRW, 4, 6))
    elif st == "menu5":
        o.append(box(k + 1, *B.rect(dom(st)["h1"][0]["rect"], 4), BRW, 4, 6))
    else:
        o.append(box(k + 1, *B.rect(next(x_["rect"] for x_ in dom(st)["li"] if x_["text"].startswith("바닐라라떼")), 3), BRW, 4, 6))
    o.append(p(f"position:absolute;left:{x}px;top:{230 + B.h + 24}px;width:400px;font-size:24px;font-weight:700;color:{INK};text-align:center", e(lab), fade(k + 1)))
o.append(caption(900, "네 화면 모두 getMenus()를 써서 updateTag(\"menus\") 한 번으로 같이 바뀌어요. 공지는 그대로 파이썬 서버에서 받아요", 5, SUB, 26))
W("rt1", o, "완성한 가게 관리 페이지로 바닐라라떼를 넣은 뒤 네 화면을 열어 봤어요. /admin 목록 맨 아래에 바닐라라떼 5800원이 있고, /menu에는 new.jpg 사진이 붙은 다섯째 카드가 생겼어요. /menu/5의 탭 제목은 바닐라라떼 | 우리 카페예요. /kiosk는 브라우저에서 /api/menus를 받아 그리는데 거기에도 바닐라라떼가 있어요(품절인 라떼는 키오스크에 안 보여요). 네 화면 모두 같은 getMenus()와 menus 태그를 써서 updateTag(\"menus\") 한 번으로 같이 바뀌었어요. 공지는 그대로 파이썬 서버에서 받아요." + SHOT)

o = [sec("rt2")] + head(P9, "build의 Route 표에 /admin이 ○ 1h로 생겨요")
BL_ = CAP("build-104.clean.txt").rstrip("\n").split("\n")
ri = next(i for i, l in enumerate(BL_) if l.startswith("Route (app)"))
ROUTE = [l for l in BL_[ri:] if l.strip()]
RB = [("cmd", "npm run build"), ("dim", "…")] + rows_of(ROUTE)
tb, tbh, tbl = term2(96, 196, 1180, RB, 20, "~/next-cafe")
o.append(tb)
ai = next(i for i, (k, l) in enumerate(RB) if "/admin" in l)
o.append(tint(1, 112, tbl(ai) - 15, 1148, 30, "#7EE787", 0.22))
for i, (k, l) in enumerate(RB):
    if any(s in l for s in ("/api/menus ", "○ /menu ")) and "revalidate" not in l:
        o.append(tint(3, 112, tbl(i) - 15, 1148, 30, "#E3B341", 0.20))
o.append(tag(1330, tbl(ai), "build 때 목록을 만들어 두고 한 시간 동안 써요", BRW, 1, 26, lead=False, w=494))
o.append(tag(1330, tbl(ai) + 140, "메뉴를 넣으면 updateTag(\"menus\")가 메모를 버려서 바로 바뀌어요", SRV, 2, 26, lead=False, w=494))
o.append(tag(1330, tbl(ai) + 300, "/menu, /api/menus도 같은 menus 메모라 같이 바뀌어요", CACHE, 3, 26, lead=False, w=494))
W("rt2", o, "npm run build를 치면 Route 표에 /admin이 10강에서 본 ○와 1h 1d로 생겨요. ○는 build 때 미리 만든 페이지예요. /admin도 getMenus()를 쓰니 cacheLife(\"hours\")를 따라 만든 목록을 한 시간 동안 써요. 그런데 폼은 그 한 시간을 기다리지 않아요. 메뉴를 넣으면 updateTag(\"menus\")가 메모를 버려서 /admin, /menu, /api/menus가 바로 새 목록으로 바뀌어요. 17쪽의 표가 npm run build와 npm start로 잰 바로 그 모양이에요." + " 터미널 줄은 실제 build 출력에서 Route 표 부분만 옮겼어요(앞쪽 줄은 …로 줄였어요). Google Fonts를 받을 수 없는 환경이라 next/font에 가짜 글꼴을 주고 build했어요.")

o = [sec("rt3")] + head(P9, "Vercel에서는 data/menus.json에 쓸 수 없어요")
o.append(nbox(96, 220, 820, 200, "내 컴퓨터", BRW, "npm run dev · npm start\ndata/menus.json 쓰기 됨", 1, fs=34, subfs=24))
o.append(nbox(1004, 220, 820, 200, "Vercel 함수", ERRC, "프로젝트 파일은 읽기 전용\n/tmp만 잠깐 (최대 500MB)", 2, fs=34, subfs=24))
qt = (p(f"font-family:{MONO};font-size:24px;line-height:1.5;color:{INK};word-break:break-word", "Vercel functions have a read-only filesystem with writable /tmp scratch space up to 500 MB.")
      + p(f"margin-top:6px;font-family:{MONO};font-size:24px;line-height:1.5;color:{INK};word-break:break-word", "Files in /tmp belong to a single function instance … don't persist after the instance stops.")
      + p(f"margin-top:12px;font-size:22px;color:{SUB}", "Vercel 문서 Runtimes (2026년 8월 12일 갱신)"))
o.append(card(1004, 460, 820, 300, qt, 3, ERRC))
o.append(p(f"position:absolute;left:96px;top:470px;width:820px;font-size:28px;line-height:1.6;color:{INK};word-break:keep-all", "Vercel의 함수는 요청이 올 때 잠깐 켜지는 서버예요. 쓴 파일은 그 서버가 꺼지면 사라지고, 다른 서버에서는 보이지도 않아요.", fade(3)))
o.append(nbox(96, 810, 1728, 130, "뒤의 Supabase 강의: getMenus와 addMenu의 속만 데이터베이스로", FILEC, None, 4, fs=30))
o.append(caption(950, "폼과 createMenu, updateTag는 그대로 써요", 4, SUB, 26))
W("rt3", o, "내 컴퓨터의 npm run dev와 npm start에서는 data/menus.json에 잘 써져요. 그런데 10강에서 올린 Vercel에서는 안 돼요. Vercel 문서는 함수의 파일 시스템이 읽기 전용이고 /tmp만 최대 500MB까지 잠깐 쓸 수 있다고 적어요. /tmp의 파일도 그 함수가 꺼지면 사라지고 다른 인스턴스에서는 보이지 않아요. 손님이 많으면 서버가 여러 개 켜지니 파일로는 메뉴를 나눠 쓸 수 없어요. 그래서 실제 가게는 메뉴를 데이터베이스에 둬요. 뒤의 Supabase 강의에서 getMenus와 addMenu의 속만 데이터베이스로 바꾸고, 이 챕터의 폼과 createMenu는 그대로 써요." + " 두 상자는 그림이고, 인용은 Vercel 문서의 Runtimes 쪽(vercel.com/docs/functions/runtimes)에서 옮겼어요. 이번에 Vercel에 배포해 쓰기를 시험하지는 않았어요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("501 Unsupported method ('POST')", "파이썬 http.server는 파일만 내줘요", "쓰기는 Server Action에서"),
      ("Functions cannot be passed directly to Client Components", '"use server"가 빠졌어요', '파일 첫 줄에 "use server";'),
      ("Server Actions must be async functions.", "async가 없어요", "export async function"),
      ("파일에는 있는데 목록에 없어요 (Cache 줄만)", "저장 뒤 메모를 안 버렸어요", 'updateTag("menus")'),
      ("메뉴가 0원이나 null 이름으로 들어가요", "input에 name이 없어요", 'name="price"처럼 같은 이름'),
      ("redirect 뒤 찾는 메뉴가 없어요.", "updateTag가 redirect 아래예요", "updateTag를 위로"),
      ("updateTag can only be called from within a Server Action.", "Route Handler에서 불렀어요", 'revalidateTag("menus", "max")'),
      ("Invalid Server Actions request.", "다른 사이트의 Origin이에요", "같은 사이트의 폼에서 보내요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    mono = not a_[0] in "파메r"
    rows_.append(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:800px;flex:none;padding-right:20px;box-sizing:border-box;font-family:{MONO if mono else SANS};font-size:{20 if mono else 24}px;font-weight:700;line-height:1.3;color:{ERRC};word-break:keep-all", e(a_))
                 + p(f"width:470px;flex:none;font-size:24px;color:{SUB};word-break:keep-all", e(b_))
                 + p(f"flex:1;font-family:{MONO};font-size:22px;font-weight:700;color:{INK};word-break:keep-all", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "폼과 Server Action을 만들다 막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 첫 줄은 1파트, 넷째 줄은 4파트, 마지막 줄은 6파트, 나머지는 8파트에서 본 장면이에요. curl로 보낼 때 Missing origin header 경고가 나오면 -H \"Origin: http://localhost:3000\"을 붙여요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("화면의 폼으로 데이터를 바꿔요", '"use server" + <form action={fn}>', "actions.ts의 async 함수", SRV),
       ("폼 값을 꺼내요", 'formData.get("name")', "글자나 null, 숫자는 Number()", BRW),
       ("저장한 뒤 여러 페이지를 새로", 'updateTag("menus")', "Server Action에서만", SRV),
       ("한 주소만, 또는 화면만 다시", "revalidatePath · refresh()", "메모를 버리는 범위가 달라요", GRAY),
       ("끝나고 다른 페이지로", "redirect(`/menu/${id}`)", "updateTag 다음 줄에", SRV),
       ("누구나 부를 수 있어요", "서버에서 값 검사", "12강에서 Zod로", ERRC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:600px;flex:none;font-size:30px;color:{INK}", e(when))
                 + p(f"width:660px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 화면의 폼으로 데이터를 바꿀 때는 \"use server\" 파일의 async 함수를 form의 action에 넣어요. 값은 formData.get으로 꺼내는데 늘 글자나 null이라 숫자는 Number()로 바꿔요. 저장한 뒤에는 updateTag(\"menus\")로 메뉴를 쓰는 모든 페이지를 새로 고쳐요. 한 주소만이면 revalidatePath, 메모는 두고 화면만이면 refresh()예요. 다른 페이지로 보낼 때는 updateTag 다음에 redirect를 적어요. Server Action은 누구나 부를 수 있는 주소라 값 검사가 필요해요. 그건 다음 12강에서 useActionState, Zod와 같이 해요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "폼 하나와 Server Action 하나")
CODE_A = '"use server";\n\nimport { updateTag } from "next/cache";\nimport { redirect } from "next/navigation";\n\nexport async function createMenu(formData: FormData) {\n  const name = String(formData.get("name"));\n  const price = Number(formData.get("price"));\n  const menu = await addMenu(name, price);\n  updateTag("menus");\n  redirect(`/menu/${menu.id}`); // 쓸 때만, 맨 끝에\n}'
CODE_B = '<form action={createMenu}>\n  <input name="name" required />\n  <input name="price" type="number" required />\n  <button>메뉴 추가</button>\n</form>'
o.append(p(f"position:absolute;left:96px;top:192px;font-size:30px;font-weight:900;color:{SRV}", "app/admin/actions.ts"))
o.append(p(f"position:absolute;left:96px;top:244px;width:1000px;font-family:{MONO};font-size:22px;line-height:1.6;white-space:pre", light(CODE_A)))
o.append(p(f"position:absolute;left:1160px;top:192px;font-size:30px;font-weight:900;color:{BRW}", "app/admin/page.tsx"))
o.append(p(f"position:absolute;left:1160px;top:244px;width:664px;font-family:{MONO};font-size:22px;line-height:1.6;white-space:pre", light(CODE_B)))
CHK = [("숨은 칸 찾기", "curl -s 주소 | grep -o '\\$ACTION_ID_[0-9a-f]*'"), ("JS 없이 보내기", "curl 주소 -H \"Origin: http://localhost:3000\" \\\n  --form-string '$ACTION_ID_…=' --form-string \"name=…\""),
       ("하지 않기", "Route Handler에서 updateTag\nredirect 아래에 updateTag\n값 검사 없이 저장")]
y = 500
for k, (a_, b_) in enumerate(CHK):
    hh = 50 + 32 * (b_.count("\n") + 1)
    o.append(f'<div style="position:absolute;left:1160px;top:{y}px;width:664px;height:{hh}px;display:flex;flex-direction:column;justify-content:center;border-top:2px solid {LINE}">'
             + p(f"font-size:22px;font-weight:700;color:{SUB}", e(a_))
             + p(f"font-family:{MONO};font-size:19px;line-height:32px;color:{ERRC if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
    y += hh + 10
W("cheatsheet", o, "오늘 만든 두 파일을 한 장에 모았어요. 왼쪽 actions.ts는 맨 위 \"use server\", async 함수, formData.get과 Number, addMenu로 저장, updateTag로 메모 버리기 순서예요. 다른 페이지로 보내고 싶을 때만 맨 끝에 redirect를 적어요. 오른쪽 page.tsx의 폼은 action에 함수를 넣고, input의 name을 get의 이름과 맞춰요. 아래는 확인할 때 쓰는 줄과 하지 말아야 할 세 가지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", BRW, "가장 작은 예제", "move", "press"), ("Search", SRV, "하나씩 보기", "formhtml", "twosrc"),
         ("Database", CACHE, "저장 뒤 화면 새로 고치기", "noupd", "redir"), ("Code", BRW, "JavaScript를 꺼도 되는 폼", "nojs", "jsonoff"),
         ("Lock", ERRC, "누구나 부를 수 있는 주소", "origin", "forged"), ("Activity", SRV, "비교하기", "cmp3", "choose"),
         ("Warning", ERRC, "오류와 함정", "er1", "er5"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "post501", "big", "move", "action", "press", "formhtml", "usesrv", "formget", "entries", "twosrc",
        "noupd", "updtag", "cmp100", "refresh", "redir", "nojs", "curl", "jsonoff", "origin", "forged", "cmp3", "choose",
        "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i % 3) * 584, 210 + (i // 3) * 210
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 50)} style="position:absolute;left:{x}px;top:{y}px;width:560px;height:180px;box-sizing:border-box;padding:0 6px;display:flex;flex-direction:column;justify-content:center;gap:12px;border-bottom:2px solid {LINE}">'
             f'<div style="display:flex;flex-direction:row;align-items:center;gap:20px"><p style="font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="margin-left:auto;font-size:26px;color:{GRAY}">{rng}</p></div>'
             f'<p style="font-size:34px;font-weight:700;color:{INK};white-space:nowrap">{e(h)}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 파이썬 서버가 POST를 받지 못하는 장면과 큰 그림이에요. 2파트는 메뉴 파일을 옮기고 폼과 Server Action을 처음 눌러 봐요. 3파트는 브라우저가 받은 폼, \"use server\"의 자리, formData.get을 하나씩 봐요. 4파트는 저장한 뒤 화면을 새로 고치는 updateTag와 비슷한 함수들이에요. 5파트는 JavaScript를 끄고 보내 보고, 6파트는 Server Action이 누구나 부를 수 있는 주소라는 것을 curl로 확인해요. 7파트는 비교, 8파트는 자주 하는 실수 다섯 가지, 9파트는 완성한 화면과 build, 그리고 Vercel 이야기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T09:00:00Z"}, "lists": "js", "title": "폼과 Server Action", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
