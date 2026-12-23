# Slides of deck 108, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8 = "5. 요청마다 만드는 페이지", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"
E = RES["errors"]


def wrap_rows(line, w, fs, kind="err", indent="  "):
    """One long output line split at spaces into rows that fit the window (the terminal would wrap it)."""
    room = w - 48
    rows, cur = [], ""
    for word in line.split(" "):
        cand = (cur + " " + word) if cur else word
        if tw(cand, fs) > room and cur:
            rows.append((kind, cur))
            cur = indent + word
        else:
            cur = cand
    rows.append((kind, cur))
    return rows


def table(x, y, w, cols, rows, widths, rh=96, fs=26, order=1, head_c=None, colors=None, mono_cols=()):
    out = []
    hd = f'<div style="height:70px;display:flex;flex-direction:row;align-items:center;background:#EFECE4">' + "".join(
        p(f"width:{widths[k]}px;padding-left:22px;box-sizing:border-box;font-size:26px;font-weight:900;color:{(head_c or [SUB] * len(cols))[k]}", e(c)) for k, c in enumerate(cols)) + '</div>'
    body = ""
    for r in rows:
        body += f'<div style="height:{rh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + "".join(
            p(f"width:{widths[k]}px;padding:0 12px 0 22px;box-sizing:border-box;font-size:{fs}px;line-height:1.35;{('font-family:' + MONO + ';') if k in mono_cols else ''}font-weight:{700 if k == 0 else 400};color:{(colors or [INK] * len(cols))[k]};word-break:keep-all", c) for k, c in enumerate(r)) + '</div>'
    return f'<div{STAGGER(order, 70)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + hd + body + '</div>'


# =====================================================================================================================
# Part 5: a page made per request
# =====================================================================================================================
o = [sec("table")] + head(P5, "searchParams를 읽으면 build 표의 /menu가 ○에서 ◐로 바뀌어요")


def route(out):
    ls = tlines(out, "Route (app)", "sitemap.xml")
    return [l for l in ls if l.strip()]


for k, (b, title, sym, col) in enumerate([(RES["build107"]["out"], "14강 · npm run build", "○", GRAY), (RES["build108"]["out"], "15강 · npm run build", "◐", OR)]):
    rr = rows_of(route(b))
    x = 96 + k * 884
    t_, th_, tl_ = term(x, 196, 844, rr, 19, title, rise(1 + k) if k else "")
    o.append(t_)
    im = next(i for i, (_, l) in enumerate(rr) if re.search(r"[○◐] /menu\b(?!/)", l))
    o.append(tint(1 + k, x + 16, tl_(im) - 14, 812, 28, col if k else "#8B949E", 0.35))
    o.append(tag(x, 196 + th_ + 40, ("○ /menu  1h 1d · build 때 메뉴까지 다 만들어 둬요" if k == 0 else "◐ /menu · 틀만 build 때, 메뉴는 요청 때"), col if k else SUB, 1 + k, 25, lead=False))
LEG = [l for l in RES["build108"]["out"].split("\n") if l.startswith("◐  ")][0]
o.append(p(f"position:absolute;left:96px;top:880px;width:1728px;font-family:{MONO};font-size:22px;color:{OR}", e(LEG), fade(3)))
o.append(why("손님마다 주소 뒤쪽이 달라서 메뉴 목록을 미리 하나로 만들 수 없어요", 4))
W("table", o, "npm run build로 비교해 봐요. 14강에서는 /menu 앞이 동그라미였고 오른쪽에 1h, 1d가 붙어 있었어요. 메뉴까지 다 든 HTML을 build 때 만들어 두고 한 시간마다 새로 만들었죠. 15강에서 page가 searchParams를 읽으니 반쯤 찬 동그라미가 됐어요. Partial Prerender예요. 주소 뒤쪽은 손님마다 달라서 메뉴 목록을 미리 하나로 만들 수 없어요. 그래서 바뀌지 않는 틀만 build 때 만들고, 메뉴 목록은 요청이 올 때 만들어 이어 보내요. 10강에서 /menu/[id]가 이 모양이었어요." + TERM + " 표의 빈 줄과 아래 설명 줄은 줄였어요.")

o = [sec("stream")] + head(P5, "틀과 loading.tsx 문구가 먼저 가고, 메뉴는 뒤따라 와요")
LD = outl(RES["start"]["loading"])[:3]
tl1, tlh, tll = term(96, 196, 1100, [("cmd", "npm start  # build 뒤")] + [("cmd", "curl -s -G http://localhost:3000/menu --data-urlencode \"q=라\" | grep -o -E '…'")] + [("out", l) for l in LD], 20, "받은 HTML에서 차례대로 고른 세 조각")
o.append(tl1)
o.append(tint(1, 112, tll(2) - 15, 1068, 30, "#B9A6F2", 0.2))
o.append(tag(1230, tll(2), "1  loading.tsx 문구 (build 때 만든 틀)", OR, 1, 26))
o.append(tint(2, 112, tll(3) - 15, 1068, 60, "#7EE787", 0.16))
o.append(tag(1230, tll(3) + 15, "2  숨긴 칸 S:0 안에 요청 때 만든 메뉴", SRV, 2, 26))
FL = 196 + tlh + 70
o.append(p(f"position:absolute;left:96px;top:{FL}px;font-size:26px;font-weight:900;color:{INK}", "한 응답 안에서 일어나는 순서", fade(3)))
o.append(nbox(96, FL + 50, 600, 130, "nav · 메뉴 · loading 문구", OR, "build 때 만들어 둔 틀", 3, fs=30))
o.append(arrow(704, FL + 115, 790, FL + 115, GRAY, 4, 5, 18))
o.append(nbox(800, FL + 50, 600, 130, "await searchParams → 메뉴", SRV, "요청 때 만들어 이어 보내요", 4, fs=30))
o.append(arrow(1408, FL + 115, 1494, FL + 115, GRAY, 5, 5, 18))
o.append(nbox(1504, FL + 50, 320, 130, "문구 자리에", GR, "메뉴로 바꿔 끼워요", 5, fs=30))
HD = [l for l in outl(RES["start"]["headers"]) if "Cache-Control" in l or "postponed" in l]
o.append(p(f"position:absolute;left:96px;top:{FL + 210}px;width:1728px;font-family:{MONO};font-size:21px;line-height:1.6;color:{SUB}", "<br>".join(e(l) for l in HD), fade(6)))
W("stream", o, "npm run build 뒤 npm start로 띄우고 /menu?q=라를 받았어요. HTML을 위에서부터 보면 먼저 4강에서 만든 loading.tsx의 문구 메뉴를 불러오는 중이에요…가 있어요. build 때 만들어 둔 틀이에요. 그 뒤에 숨긴 칸 <div hidden id=\"S:0\">이 오고, 그 안에 서버가 요청 때 만든 메뉴 라떼가 들어 있어요. 브라우저는 틀을 먼저 그리고, 메뉴가 도착하면 문구 자리에 바꿔 끼워요. 응답 머리글에도 x-nextjs-postponed: 1과 저장하지 말라는 Cache-Control이 붙어요. 미리 만든 홈(/)은 x-nextjs-cache: HIT예요." + TERM + " grep 패턴은 길어서 …로 줄였어요. 실제 패턴은 문구, S:0, 메뉴 링크 세 가지를 찾아요.")

o = [sec("cache")] + head(P5, "page는 요청마다 다시 실행되지만 getMenus()는 캐시에서 꺼내요")
DL = D["log"].split("\n")
i_ = next(i for i, l in enumerate(DL) if l.startswith("menus.json"))
CL = [l for l in DL[i_:i_ + 12] if l.strip()][:9]
tc, tch, tcl = term(96, 196, 1100, [("dim", "(npm run dev, /menu를 처음 열고 이어서 몇 번 열었어요)")] + [("out", disp(re.sub(r" \(next\.js.*\)$", "", l))) for l in CL], 22, "next-cafe · npm run dev")
o.append(tc)
o.append(tint(1, 112, tcl(1) - 16, 1068, 33, "#FF7B72", 0.16))
o.append(tag(1230, tcl(1), "처음 한 번만 파일을 읽어요", ERRC, 1, 26))
for i, (_, l) in enumerate([("", "")] + [("out", x) for x in CL]):
    if l.startswith(" Cache"):
        o.append(tint(2, 112, tcl(i) - 16, 1068, 33, "#5FD4DE", 0.16))
o.append(tag(1230, tcl(6), "Cache: 7강의 use cache에서 꺼냈어요", CCH, 2, 26))
o.append(code_card(96, 196 + tch + 36, 1100, [S("var", "\"use cache\"") + ";", S("fn", "cacheLife") + "(" + S("str", "\"hours\"") + ");"], 26, rise(3), "menus.ts", "TS", "next-cafe › data › menus.ts · getMenus 안")[0])
o.append(tag(1230, 196 + tch + 100, "searchParams는 page에서만 읽고, getMenus는 주소를 몰라요", SRV, 3, 26, w=594))
W("cache", o, "page가 요청마다 다시 실행되면 메뉴 파일도 매번 읽을까요? dev 터미널을 보면 처음 한 번만 menus.json에서 메뉴를 읽어요가 그냥 찍히고, 그다음부터는 앞에 Cache가 붙어요. 7강에서 getMenus에 use cache와 cacheLife hours를 붙였죠. getMenus는 주소를 모르고 늘 같은 메뉴 넷을 돌려주니 캐시에 둘 수 있어요. 주소에 따라 거르고 정렬하는 일만 page가 요청마다 해요. 그래서 searchParams는 page에서 읽고, 캐시할 함수에는 넘기지 않아요." + TERM + " 줄 끝의 (next.js: …) 부분은 줄였어요.")

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "검색어와 정렬처럼 보내고 싶은 상태는 주소에 둬요")
C1 = [("새로 고치면", "사라져요", "남아요", "남아요"),
      ("새 탭에서 열면", "없어요", "같은 브라우저면 남아요", "남아요"),
      ("친구에게 보내면", "없어요", "없어요", "같은 결과"),
      ("뒤로 가기", "몰라요", "몰라요", "push면 한 칸씩"),
      ("어디에 어울려요", "잠깐 여는 창, 입력 중인 글", "장바구니", "검색어, 정렬, 고른 분류")]
o.append(table(96, 200, 1728, ["", "useState (React 11강)", "localStorage (React 12강)", "주소 (15강)"], C1, [360, 440, 460, 468], 116, 28, 1,
               [SUB, MEM, GRAY, URLC], [SUB, MEM, GRAY, URLC]))
o.append(caption(900, "남들에게 보여도 되는 것만 주소에 둬요. 비밀번호나 개인 정보는 넣지 않아요", 2, ERRC, 28))
W("cmp1", o, "상태를 둘 곳을 셋 비교해요. useState는 이 탭의 메모리라 새로 고치면 사라져요. React 12강의 localStorage는 같은 브라우저에서는 남지만 친구에게 보낼 수는 없어요. 주소는 새로 고침, 새 탭, 친구에게 보내기에서 모두 같은 결과를 내고 뒤로 가기와도 이어져요. 그래서 검색어, 정렬, 고른 분류처럼 다른 사람에게 그대로 보여 주고 싶은 상태가 주소에 어울려요. 거꾸로 주소는 다 보이고 기록에도 남으니 비밀번호나 개인 정보는 넣지 않아요.")

o = [sec("cmp2")] + head(P6, "서버에서는 searchParams, 브라우저에서는 useSearchParams예요")
C2 = [("어디서", "app/menu/page.tsx (서버)", "MenuFilter (\"use client\")"),
      ("주소 읽기", "await searchParams", "useSearchParams().get(\"q\")"),
      ("값 모양", "{ q: \"라\" } · 글자, 배열, undefined", "URLSearchParams · 읽기만, 없으면 null"),
      ("주소 바꾸기", "Link, 새 주소로 다시 요청", "router.replace (기록 안 쌓음) · push (쌓음)"),
      ("하는 일", "거르고 정렬해서 HTML로", "입력을 받아 주소만 바꿔요")]
o.append(table(96, 200, 1728, ["", "searchParams", "useSearchParams"], C2, [300, 700, 728], 116, 26, 1, [SUB, SRV, CLI], [SUB, SRV, CLI], (1, 2)))
o.append(caption(900, "두 쪽이 같은 주소 한 줄을 보고 있어요", 2, URLC, 30))
W("cmp2", o, "주소를 읽는 방법이 둘이라 헷갈리기 쉬워요. 서버의 page는 매개변수로 받은 searchParams를 await해서 객체로 꺼내요. 값은 글자, 배열, undefined 중 하나예요. 브라우저 컴포넌트는 useSearchParams로 읽고 get으로 꺼내요. 값이 없으면 null이에요. 주소를 바꾸는 일은 브라우저 쪽의 router.replace나 push, 또는 Link가 해요. 메뉴를 거르고 정렬하는 일은 서버 page 한 곳에서만 해요. 두 쪽은 같은 주소 한 줄을 보고 있어요.")

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P7, "await를 빼면 dev는 조용히 넷을 다 보여 주고, build는 TS2339에서 멈춰요")
NA = F(E["noawait"]["files"], "app/menu/page.tsx")
ina = next(i for i, l in enumerate(NA) if "= searchParams;" in l)
ea = ed(NA[ina - 1:ina + 2], "app/menu/page.tsx", left=96, top=196, w=1728, fs=26, start=ina, squig={1: "q, sort"})
o.append(ea.html())
NL = V["noawait"]["log"].split("\n")
errl = next(l for l in NL if l.startswith("Error: Route"))
DV = [("cmd", "curl … --data-urlencode \"q=라\" | grep …")] + [("out", l) for l in outl(V["noawait"]["curl"]["ra"]["out"])] + [("dim", "(dev 터미널)")] + wrap_rows(errl, 900, 19)[:4]
t1, t1h, _ = term(96, 196 + ea.h + 30, 900, DV, 19, "npm run dev", rise(1))
o.append(t1)
BE = [l for l in E["noawait"]["build"]["out"].split("\n") if "error TS" in l or l.startswith("Failed")]
BR = [("cmd", "npm run build"), ("dim", "…")]
for l in BE:
    BR += wrap_rows(l, 800, 19) if "error" in l else [("err", l)]
t2, t2h, _ = term(1024, 196 + ea.h + 30, 800, BR, 19, "npm run build", rise(2))
o.append(t2)
o.append(why("dev 화면만 보고 넘어가지 말고 터미널의 Error 줄과 build를 봐요", 3))
W("er1", o, "const { q, sort } = searchParams처럼 await를 빼면 어떻게 될까요? npm run dev에서는 화면이 멀쩡히 떠요. 그런데 q가 undefined라 검색이 안 되고, /menu?q=라에도 넷이 다 나와요. dev 터미널에는 searchParams가 Promise라서 await나 React.use()로 꺼내야 한다는 Error 줄이 찍혀요. npm run build는 TypeScript 검사에서 Promise에는 q와 sort가 없다는 TS2339로 멈춰요. await를 붙이면 둘 다 사라져요." + TERM + TSC + " 긴 오류 줄은 창 폭에 맞춰 나눠 보여 주고, 뒤쪽의 코드 조각 줄은 줄였어요.")

o = [sec("er2")] + head(P7, "q ?? \"\"만 하면 배열이 남아서 TS2345가 나요")
AR = F(E["arr"]["files"], "app/menu/page.tsx")
ik = next(i for i, l in enumerate(AR) if 'q ?? ""' in l)
il = next(i for i, l in enumerate(AR) if "includes(keyword)" in l)
er_ = ed(AR[ik - 1:il + 1], "app/menu/page.tsx", left=96, top=196, w=1728, fs=28, start=ik, squig={il - ik + 1: "keyword"})
o.append(er_.html())
o.append(er_.boxw(1, 1, 'q ?? ""', OR))
o.append(tag(96, 196 + er_.h + 40, "?? 는 undefined만 바꿔요. [\"라\", \"모\"] 배열은 그대로 지나가요", OR, 1, 26, lead=False))
BE = [l for l in E["arr"]["build"]["out"].split("\n") if "error TS" in l or l.startswith("  Type") or l.startswith("Failed")]
BR = [("cmd", "npm run build"), ("dim", "…")]
for l in BE:
    BR += wrap_rows(l, 1728, 21) if "error" in l else [("err" if l.startswith("Failed") else "out", l)]
t3, t3h, _ = term(96, 196 + er_.h + 90, 1728, BR, 21, "npm run build", rise(2))
o.append(t3)
o.append(why("typeof q === \"string\" ? q : \"\"는 글자일 때만 남겨서 includes에 넣을 수 있어요", 3))
W("er2", o, "검색어가 없을 때를 생각해서 자바스크립트 11강의 ??로 q ?? \"\"라고 쓰기 쉬워요. 그런데 ??는 null과 undefined만 바꿔요. ?q=라&q=모처럼 배열이 오면 그대로 지나가서 keyword의 타입이 string | string[]이 돼요. includes는 글자를 받으니 npm run build가 TS2345로 멈춰요. 3파트처럼 typeof q === \"string\"으로 글자일 때만 남기면 타입도 string 하나가 돼요." + TERM + TSC)

o = [sec("er3")] + head(P7, "\"use client\"가 빠지면 hook을 서버 컴포넌트에서 부른다고 멈춰요")
NU = F(E["nouseclient"]["files"], "components/MenuFilter.tsx")
eu2 = ed(NU[:6], "components/MenuFilter.tsx", left=96, top=196, w=1000, fs=26, squig={0: "usePathname"})
o.append(eu2.html())
o.append(tag(1130, eu2.cy(0), "맨 위 \"use client\"; 줄이 없어요", ERRC, 1, 26))
BO = E["nouseclient"]["build"]["out"].split("\n")
j0 = next(i for i, l in enumerate(BO) if l.startswith("Error: Turbopack"))
j1 = next(i for i, l in enumerate(BO) if l.startswith("Error: You're importing"))
BR = [("cmd", "npm run build"), ("dim", "…")] + [("err", BO[j0]), ("out", BO[j0 + 1])] + wrap_rows(BO[j1], 1728, 20) + [("dim", "… (useRouter, useSearchParams도 같은 오류)")]
t4, t4h, _ = term(96, 196 + eu2.h + 36, 1728, BR, 20, "npm run build", rise(2))
o.append(t4)
o.append(why("hook을 쓰는 컴포넌트는 첫 줄에 \"use client\";를 적어요 (5강)", 3))
W("er3", o, "MenuFilter.tsx 맨 위의 \"use client\";를 지우면 이 파일은 서버 컴포넌트가 돼요. npm run build를 치면 usePathname, useRouter, useSearchParams 셋 다 서버 컴포넌트에서는 못 쓴다는 오류가 나요. 메시지 끝에 해결 방법도 적혀 있어요. 파일 맨 위에 \"use client\" 지시어를 붙이라고요. 5강에서 useState를 쓸 때와 같은 규칙이에요." + TERM + TSC + " 같은 모양의 오류 셋 중 첫 번째만 보여 주고 코드 조각 줄은 줄였어요.")

o = [sec("er4")] + head(P7, "loading.tsx를 지우면 build가 /menu에서 멈춰요")
BO = E["noloading"]["build"]["out"].split("\n")
j = next(i for i, l in enumerate(BO) if l.startswith("Error: Route"))
k2 = next(i for i, l in enumerate(BO) if l.startswith("Export encountered"))
pick = [BO[j], "", BO[j + 2], "", BO[j + 4], BO[j + 5], BO[j + 6], BO[j + 7], "", BO[k2]]
BR = [("cmd", "rm app/menu/loading.tsx"), ("cmd", "npm run build"), ("dim", "…")]
for l in pick:
    BR += wrap_rows(l, 1728, 20, "err" if l.startswith(("Error", "Export")) else "out", "    ") if l else [("out", "")]
t5, t5h, t5l = term(96, 196, 1728, BR, 20, "npm run build")
o.append(t5)
o.append(tint(1, 112, t5l(next(i for i, (_, l) in enumerate(BR) if "[stream]" in l)) - 15, 1696, 30, "#7EE787", 0.18))
o.append(why("loading.tsx는 page를 <Suspense>로 감싸요. 그 안에서 기다릴 곳이 생겨요", 2))
W("er4", o, "5파트에서 본 틀과 메뉴의 나눔은 loading.tsx가 있어서 가능했어요. app/menu/loading.tsx를 지우고 build하면 /menu에서 멈춰요. searchParams 같은 요청 때 값을 <Suspense> 밖에서 읽어서 페이지를 미리 만들 수 없다는 뜻이에요. 고치는 방법 첫째가 [stream], 즉 <Suspense fallback>을 두라는 거예요. 4강의 loading.tsx가 바로 page를 <Suspense>로 감싸 주는 파일이에요. 다시 만들어 두면 build가 지나가요." + TERM + " 긴 줄은 창 폭에 맞춰 나눠 보여 주고, at 줄과 디버그 안내 줄은 줄였어요.")

o = [sec("er5")] + head(P7, "글자마다 주소가 바뀌어요. 300ms 기다렸다 한 번만 바꿔요")
IM = [("out", disp(re.sub(r" \(next\.js.*\)$", "", l.strip()))) for l in D["ime"]["log"]]
DB = [("out", disp(re.sub(r" \(next\.js.*\)$", "", l.strip()))) for l in V["debounce"]["log"]]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:26px;color:{SUB}", "입력칸이 ㅇ → 아 → 암 → 아메로 바뀌었어요 (100ms 간격, 한글을 칠 때 onChange가 받는 값)"))
ti1, ti1h, _ = term(96, 250, 844, IM, 20, "바로 바꾸기 · dev 터미널", rise(1))
ti2, ti2h, _ = term(980, 250, 844, DB, 20, "300ms 기다리기 · dev 터미널", rise(3))
o += [ti1, ti2]
o.append(tag(96, 250 + ti1h + 40, f"GET {len(IM)}번", ERRC, 1, 30, lead=False))
o.append(tag(980, 250 + ti1h + 40, f"GET {len(DB)}번", CLI, 3, 30, lead=False))
eb = ed(["let timer = 0; // import 아래, 함수 밖", "", "onChange={(e) => { // 입력칸", "  const value = e.target.value;", "  window.clearTimeout(timer);", '  timer = window.setTimeout(() => update("q", value), 300);', "}}"],
        "components/MenuFilter.tsx", left=96, top=250 + ti1h + 90, w=844, fs=21, path="바뀐 곳만")
eb2 = ed(["useEffect(() => {", "  return () => window.clearTimeout(timer);", "}, []);", "", "function update(key: string, value: string) {", "  const params = new URLSearchParams(window.location.search);", "  …"],
         "components/MenuFilter.tsx", left=980, top=250 + ti1h + 90, w=844, fs=21, path="바뀐 곳만")
o.append(f'<div{rise(2)}>' + eb.html() + '</div>')
o.append(eb.under(4, 4, "window.clearTimeout(timer);", CLI))
o.append(f'<div{rise(5)}>' + eb2.html() + '</div>')
o.append(eb2.under(6, 1, "window.clearTimeout(timer);", CLI))
o.append(eb2.under(6, 5, "window.location.search", CLI))
yb = 250 + ti1h + 90 + max(eb.h, eb2.h) + 24
o.append(p(f"position:absolute;left:96px;top:{yb}px;width:844px;font-size:26px;font-weight:700;color:{INK}", "다음 글자가 오면 앞의 예약을 지워요", fade(4)))
o.append(p(f"position:absolute;left:980px;top:{yb}px;width:844px;font-size:26px;font-weight:700;color:{INK}", "떠나면 예약을 지우고, 실행될 때의 주소를 읽어요", fade(6)))
W("er5", o, "한글은 글자를 조합하는 동안에도 onChange가 불려요. 아메를 치면 ㅇ, 아, 암, 아메가 차례로 들어와요. 바로 바꾸면 그때마다 주소가 바뀌고 서버에 한 번씩 물어서 dev 터미널에 GET이 네 줄 찍혀요. React 9강에서 clearInterval로 멈춘 것처럼, setTimeout으로 300ms 뒤에 바꾸도록 예약하고 다음 글자가 오면 clearTimeout으로 앞의 예약을 지워요. 그러면 마지막 아메 한 번만 주소를 바꿔요. 기다리는 0.3초 사이에 손님이 정렬을 고르거나 다른 페이지로 갈 수 있어요. 그래서 update는 글자를 친 순간의 searchParams 대신 window.location.search로 지금 주소를 다시 읽고, 페이지를 떠날 때는 useEffect의 정리 함수가 예약을 지워요. 정렬 상자는 한 번 고르면 끝나니 바로 바꿔도 돼요." + TERM + TYPED + " 왼쪽과 오른쪽은 같은 값을 100ms 간격으로 넣고 각각 dev 터미널에서 받은 줄이에요. 줄 끝의 (next.js: …)는 줄였어요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P8, "주소를 복사해 새 탭에 붙이면 같은 화면이 나와요")
u2 = U(D["typed"][2])
ba = Browser(96, 236, 820, "d_type_asc", url=LH + u2, h_css=230)
bb2 = Browser(1004, 236, 820, "d_newtab_moka", url=LH + u2, h_css=230, attrs=rise(1))
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{CLI}", "내 탭에서 모카를 치고 낮은 가격순을 골랐어요"))
o.append(p(f"position:absolute;left:1004px;top:190px;font-size:26px;font-weight:900;color:{URLC}", "주소만 복사해 새 탭에서 열었어요", fade(1)))
o += [ba.html(), bb2.html()]
o.append(arrow(924, 236 + 28, 996, 236 + 28, URLC, 1, 5, 16))
CU = D["curl"]
R3 = []
for k in ("ra", "desc", "bingsu"):
    cmd, ls = cout(CU[k])
    if k == "desc":
        cmd = disp(cmd)
    R3 += [("cmd", cmd)] + [("out", l) for l in ls]
t6, t6h, _ = term(96, 236 + ba.h + 30, 1728, trunc(R3, 1728, 18), 18, "같은 길을 curl로 · 새 탭처럼 아무것도 모르는 요청", rise(2))
o.append(t6)
W("rt1", o, "실제로 자주 하는 일이에요. 내 탭에서 모카를 치고 낮은 가격순을 골랐더니 주소가 /menu?q=모카&sort=price-asc가 됐어요. 이 주소만 복사해 새 탭에서 열면 입력칸, 정렬 상자, 메뉴가 모두 같아요. 새 탭은 아무것도 기억하지 않아요. 주소만 들고 서버에 묻고, 서버가 그 주소대로 그려요. curl도 브라우저 기억이 없는 요청이라 같은 결과를 받아요. 검색어, 정렬, 없는 검색어 세 가지 모두 주소만으로 정해져요." + SHOT + TYPED + TERM)

o = [sec("rt2")] + head(P8, "curl 주소에 한글을 그대로 넣으면 400이 와요")
RW = [("cmd", disp(CU["raw"]["cmd"]))] + rows_of(outl(CU["raw"]["out"]))
RW += [("out", "")] + [("cmd", disp(CU["enc"]["cmd"]))] + [("ok", l) for l in outl(CU["enc"]["out"])]
RW += [("out", "")] + [("cmd", disp(CU["ra"]["cmd"]))] + [("ok", l) for l in outl(CU["ra"]["out"])]
t7, t7h, t7l = term(96, 196, 1728, trunc(RW, 1728, 24), 24, "next-cafe · curl")
o.append(t7)
o.append(box(1, 108, t7l(1) - 19, 24 + tw("HTTP/1.1 400 Bad Request", 24) + 12, 38, ERRC, 3, 8))
o.append(tag(96 + 24 + tw("HTTP/1.1 400 Bad Request", 24) + 80, t7l(1), "주소 줄에는 영어, 숫자, 기호만 들어가요", ERRC, 1, 26))
o.append(tag(96 + 24 + tw("HTTP/1.1 200 OK", 24) + 80, t7l(5), "%EB%9D%BC로 바꾸면 돼요", GR, 2, 26))
o.append(tag(96, 196 + t7h + 50, "-G와 --data-urlencode가 이 바꾸기를 해 줘요. 브라우저 주소창과 Link는 알아서 바꿔요", INK, 3, 28, lead=False))
o.append(why("--data-urlencode는 값을 %로 바꾸고, -G는 그 값을 주소 뒤 ?에 붙여 GET으로 보내요", 4))
W("rt2", o, "curl로 확인할 때 주소에 한글을 그대로 넣으면 서버가 400 Bad Request로 돌려보내요. 요청의 주소 줄에는 영어, 숫자, 기호만 들어가야 해서예요. 브라우저는 주소창에 라를 쳐도 보내기 전에 %EB%9D%BC로 바꿔 줘서 우리가 몰랐어요. 직접 %EB%9D%BC로 적으면 200이 와요. 매번 바꾸기 번거로우니 -G와 --data-urlencode \"q=라\"를 써요. --data-urlencode가 값을 %로 바꾸고 -G가 주소 뒤 ?에 붙여 GET으로 보내요." + TERM)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("새로 고치면 검색어가 사라져요", "useState에만 있어요", "주소에 두고 searchParams로"),
      ("/menu?q=라인데 넷이 다 나와요", "page가 주소를 안 읽어요", "await searchParams로 filter"),
      ("searchParams is a Promise and must be unwrapped…", "await 없이 꺼냈어요", "await searchParams"),
      ("error TS2339: Property 'q' does not exist…", "같은 실수를 build가 잡았어요", "await를 붙여요"),
      ("error TS2345: 'string | string[]'…", "q ?? \"\"만 했어요", "typeof q === \"string\""),
      ("You're importing … into a React Server Component", "\"use client\"가 빠졌어요", "첫 줄에 \"use client\";"),
      ("uncached or runtime data during prerendering", "loading.tsx가 없어요", "loading.tsx나 <Suspense>"),
      ("HTTP/1.1 400 Bad Request", "curl 주소에 한글 그대로", "-G --data-urlencode"),
      ("글자마다 GET /menu?q=…", "onChange마다 replace", "setTimeout 300ms"),
      ("뒤로 가기에 글자가 하나씩 지워져요", "router.push를 썼어요", "router.replace")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:76px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:800px;font-family:{MONO};font-size:21px;font-weight:700;color:{ERRC};white-space:nowrap", e(a_))
                 + p(f"width:500px;font-size:24px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-family:{MONO};font-size:22px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 50)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 둘은 1파트, 가운데 다섯은 7파트, 400은 8파트, 아래 둘은 4파트와 7파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("보내고 싶은 상태를 둬요", "주소 ?q=라&sort=price-asc", "useState, localStorage와 비교", URLC),
       ("서버에서 주소를 읽어요", "await searchParams", "typeof q === \"string\"로 거르기", SRV),
       ("입력이 주소를 바꾸게 해요", "router.replace", "\"use client\", URLSearchParams", CLI),
       ("주소 값을 칸에 채워요", "defaultValue, useEffect", "주소의 q가 바뀌면 칸에 다시 넣기", CLI),
       ("다른 페이지에서 보내요", "Link href={{ pathname, query }}", "한글을 알아서 %로", URLC),
       ("타자마다 묻지 않게 해요", "setTimeout 300ms", "clearTimeout으로 앞 예약 지우기", OR)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:600px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:620px;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 다른 사람에게 그대로 보여 주고 싶은 상태는 주소에 둬요. 서버 page는 await searchParams로 읽고 글자인지 확인해서 거르고 정렬해요. 브라우저의 MenuFilter는 'use client'와 세 hook, URLSearchParams로 주소를 고쳐 router.replace로 바꿔요. 주소 값은 defaultValue로 칸에 채우고 주소가 바뀌면 useEffect로 다시 넣어요. 다른 페이지에서는 Link로 보내요. 타자마다 서버에 묻지 않게 300ms 기다렸다 바꿔요. 다음 강의에서는 주소에 둘 수 없는 상태, 여러 컴포넌트가 같이 쓰는 상태를 다뤄요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "주소에 상태를 둘 때 쓰는 줄")
CA = [("page.tsx", 'export default async function MenuPage(\n  { searchParams }: PageProps<"/menu">) {\n  const { q, sort } = await searchParams;\n  const keyword = typeof q === "string" ? q : "";'),
      ("loading.tsx", "app/menu/loading.tsx를 남겨 둬요 (◐)"),
      ("curl", 'curl -s -G http://localhost:3000/menu \\\n  --data-urlencode "q=라"')]
CB = [("맨 위", '"use client";'),
      ("hook", "useSearchParams() usePathname() useRouter()"),
      ("고치기", "const params = new URLSearchParams(searchParams);\nparams.set(key, value)  /  params.delete(key)"),
      ("바꾸기", "const query = params.toString();\nrouter.replace(query ? `${pathname}?${query}` : pathname);"),
      ("채우기", '<input ref={input} defaultValue={q} />\n<select value={searchParams.get("sort") ?? ""}>'),
      ("따라가기", "useEffect(() => { … input.current.value = q; }, [q]);")]


def sheet(x, title, color, rows, w=840, fs=20):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 52 + 34 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:34px;color:{INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "서버 · app/menu/page.tsx", SRV, CA, 790, 21)
o += sheet(916, "브라우저 · components/MenuFilter.tsx", CLI, CB, 908, 21)
W("cheatsheet", o, "주소에 상태를 둘 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 서버 page예요. searchParams를 await로 꺼내고 글자인지 확인해요. loading.tsx는 지우지 않아요. 확인은 curl -G --data-urlencode로 해요. 오른쪽은 브라우저의 MenuFilter예요. 'use client', 세 hook, URLSearchParams로 고치고, 값이 다 비면 ? 없이 pathname만 넘겨요. 입력칸의 처음 값은 defaultValue로 채우고, 주소의 q가 바뀌면 useEffect로 다시 넣어요. 정렬 상자는 value로 주소에 묶어요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SRV, "가장 작은 예제", "min1", "min3"), ("Search", SRV, "하나씩 보기", "shape", "html"),
         ("Link", CLI, "입력칸이 주소를 바꾸게", "filter", "link"), ("Clock", OR, "요청마다 만드는 페이지", "table", "cache"), ("Activity", URLC, "비교하기", "cmp1", "cmp2"),
         ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", GR, "실제 상황", "rt1", "rt2")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "send", "big", "min1", "min2", "min3", "shape", "promise", "sort", "both", "html", "filter", "params", "replace", "back", "default", "link",
        "table", "stream", "cache", "cmp1", "cmp2", "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 useState 검색어가 사라지는 장면, 14강이 주소 뒤쪽을 모른 척하는 장면, 큰 그림이에요. 2파트는 page에서 searchParams로 거르는 가장 작은 예제예요. 3파트는 값의 세 가지 모양, Promise, 정렬, 두 값 같이 쓰기, 받은 HTML이에요. 4파트는 MenuFilter로 입력칸이 주소를 바꾸게 해요. 5파트는 build 표의 ◐와 loading.tsx, 캐시예요. 6파트는 비교, 7파트는 자주 나는 오류 다섯, 8파트는 새 탭과 curl의 한글이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T09:00:00Z"}, "lists": "js", "title": "URL로 검색 상태 관리하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
