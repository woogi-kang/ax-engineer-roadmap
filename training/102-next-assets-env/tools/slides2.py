# Slides of deck 102, part 4 to the end. Run through gen.py after slides.py.

def envlines(state, f=".env.local"):
    return ST[state]["files"][f].rstrip("\n").split("\n")


def devrows(txt, keep=None, n=None):
    rows = []
    for l in txt.rstrip("\n").split("\n"):
        if not l.strip() or l.startswith("Read more"):
            continue
        if keep and not any(k in l for k in keep):
            continue
        kind = "err" if l.lstrip().startswith("⨯") else "ok" if l.lstrip().startswith("✓") else "warn" if "Reload env" in l or "Environments" in l else "out"
        rows.append((kind, l.rstrip()))
    return rows[:n] if n else rows


# =====================================================================================================================
# Part 4: environment variables
# =====================================================================================================================
o = [sec("env1")] + head(P4, "주소는 .env.local에 적고, 코드는 process.env로 읽어요")
ev = ed("e_min", ".env.local", left=96, top=196, w=860, fs=26, path="next-cafe › .env.local")
o.append(ev.html())
o.append(ev.tint(1, 0, 1, ENVC, 0.22))
o.append(tag(ev.left + 30, ev.top + ev.h + 34, "이름=값 한 줄. 따옴표도 띄어쓰기도 없어요", ENVC, 1, 24, lead=False))
em = ed("e_min", "data/menus.ts", left=96, top=196 + ev.h + 90, w=1060, fs=21, a=9, b=19)
o.append(em.html())
i_pe = em.find("process.env")
o.append(em.lsp(2, i_pe, bar=ENVC))
o.append(em.under(3, i_pe, "process.env.MENU_API_URL", ENVC))
EB = devrows(R_BANNER := RES["devBannerEnv"], n=None)
tb, tbh, tbf = term(1220, 196, 604, [("cmd", "npm run dev")] + [r for r in EB if "next dev" not in r[1] and "next-cafe@" not in r[1]][:5], 19, "next-cafe · npm run dev", rise(4))
o.append(tb)
o.append(box(5, 1240, tbf(4) - 18, 564, 36, ENVC, 4, 8))
o.append(tag(1220, 196 + tbh + 34, "개발 서버가 켜질 때 .env.local을 읽어요", ENVC, 5, 23, lead=False, w=604))
o.append(why("컴퓨터마다 다른 값을 코드 밖 파일 하나에 모아, 코드는 그대로 두고 값만 바꿔요", 6))
W("env1", o, "프로젝트 맨 위 폴더에 .env.local 파일을 만들고 MENU_API_URL=http://localhost:8000 한 줄을 적어요. 이름, 등호, 값이고 따옴표나 띄어쓰기는 넣지 않아요. 이런 값을 환경 변수라고 불러요. 코드에서는 process.env.MENU_API_URL로 읽어요. data/menus.ts의 fetch 주소를 템플릿 문자열로 바꿔서 앞부분을 process.env.MENU_API_URL로 채웠어요. components/Notice.tsx도 같은 방법으로 바꿨어요. npm run dev를 다시 켜면 Environments: .env.local 줄이 찍혀요. 개발 서버가 이 파일을 읽었다는 뜻이에요. 메뉴판은 앞과 똑같이 나와요." + PRET + TERM)

o = [sec("env2")] + head(P4, "친구 컴퓨터에서는 .env.local의 값만 바꿔요. 코드는 그대로예요")
ep = ed("e_port", ".env.local", left=96, top=196, w=860, fs=26, path="next-cafe › .env.local")
o.append(ep.html())
o.append(ep.boxw(1, 0, "8001", ENVC))
o.append(tag(ep.end(0) + 30, ep.cy(0), "8000 → 8001", ENVC, 1, 26))
dv = [("out", "- Environments: .env.local"), ("ok", "✓ Ready in 161ms"), ("out", "파이썬 서버에 메뉴를 물어요"), ("out", "파이썬 서버에 공지를 물어요"), ("out", " GET /menu 200 in 192ms")]
td, tdh, tdf = term(96, 196 + ep.h + 50, 860, dv, 21, "npm run dev · 껐다가 다시 켬", rise(2))
o.append(td)
o.append(box(2, 116, tdf(0) - 18, 820, 36, ENVC, 4, 8))
pyl = [("cmd", "uv run python -m http.server 8001")] + [("out", l.replace("127.0.0.1 - - ", "127.0.0.1 ")) for l in SH["e_port"]["py"].strip().split("\n")][:2]
tp, tph, _ = term(96, 196 + ep.h + 50 + tdh + 30, 860, pyl, 19, "~/cafe-server · 파이썬 서버", rise(3))
o.append(tp)
bp_, hp_ = bshot(1100, 196, 724, "e_port", url="localhost:3000/menu", h_css=500, attrs=rise(4))
o.append(hp_)
o.append(tag(1100, 196 + bp_.h + 36, "data/menus.ts와 Notice.tsx는 한 글자도 안 고쳤어요", BRW, 4, 24, lead=False, w=724))
W("env2", o, "친구 컴퓨터처럼 파이썬 서버를 8001번에서 켰다고 해 봐요. 파이썬 서버는 uv run python -m http.server 8001로 켜요. next-cafe에서는 .env.local의 8000을 8001로만 바꿔요. 저장하면 개발 서버가 Reload env: .env.local이라고 찍고 값을 다시 읽지만, 새로고침만 하면 7강의 use cache가 저장해 둔 메뉴가 나와서 8001번에 요청이 가지 않아요. 그래서 npm run dev를 껐다가 다시 켜고 메뉴판을 열어요. 파이썬 서버 터미널에 8001번으로 들어온 요청 두 줄이 찍히고, 메뉴와 공지가 그대로 나와요. 코드 두 파일은 한 글자도 고치지 않았어요. 사람마다, 컴퓨터마다 다른 값은 이렇게 .env.local에만 적어요. 연습 화면은 python3 -m http.server로 켠 서버로 찍었고, 수업처럼 uv run으로 켜도 같아요." + PRET + TERM + SHOT)

o = [sec("env3")] + head(P4, "'use client' 컴포넌트에서는 이 값이 undefined예요")
ecl = ed("e_client", "components/CallButton.tsx", left=96, top=196, w=1000, fs=17, a=0, b=25)
o.append(ecl.html())
i = ecl.find("process.env.SHOP_PHONE", 0)
o.append(ecl.tint(1, i, 1, ERRC, 0.20))
i = ecl.find("process.env.SHOP_PHONE", 1)
o.append(ecl.boxw(1, i, "process.env.SHOP_PHONE", ERRC))
o.append(ecl.tint(1, 0, 1, OR, 0.18))
ee = ed("e_client", ".env.local", left=1160, top=196 + 2 * 0, w=664, fs=18, path="next-cafe › .env.local")
o.append(ee.html())
EY = 196 + ee.h + 30
cc, cch = crop_css(1160, EY, 664, "e_client_click", 618, 730, rise(2))
o.append(cc)
o.append(box(2, 1160 + 10, EY + (680 - 618) * 664 / 560 - 6, 400, 40 * 664 / 560 + 12, ERRC, 4, 8))
cch += EY - 196
o.append(nconsole(1160, 196 + cch + 30, 664, [("info", "브라우저에서 읽은 값: undefined", "CallButton.tsx:13")], 20, rise(3)))
ts_, tsh_, _ = term(1160, 196 + cch + 160, 664, [("out", "서버에서 읽은 값: 02-123-4567"), ("out", " GET / 200 in 36ms")], 20, "npm run dev · page.tsx의 console.log", rise(4))
o.append(ts_)
o.append(tag(1160, 196 + cch + 160 + tsh_ + 34, "같은 값을 서버(page.tsx)에서는 읽어요", NXS, 4, 23, lead=False, w=664))
W("env3", o, "가게 전화번호도 .env.local에 SHOP_PHONE으로 적고, 전화번호 보기 버튼으로 보여 주려고 했어요. 버튼은 누르는 일이라 5강에서 배운 'use client' 컴포넌트예요. 버튼을 누르면 전화: 뒤가 비어 있고, 브라우저 Console에는 undefined가 찍혀요. 같은 값을 page.tsx에서 console.log로 찍으면 npm run dev 터미널에 02-123-4567이 나와요. 서버에서는 읽히고 브라우저에서는 안 읽히는 거예요. NEXT_PUBLIC_이 없는 값은 브라우저가 받는 JS 파일에 들어가지 않아요. 그렇다고 비밀 키가 저절로 지켜지지는 않아요. 서버가 읽은 값을 화면에 그리거나 'use client' 컴포넌트에 props로 넘기면 손님이 받는 HTML에 그대로 들어가요. 비밀 키는 서버에서 fetch할 때만 쓰고 결과만 넘겨요." + PRET + SHOT + CONS + TERM)

o = [sec("env4")] + head(P4, "브라우저에서도 쓸 값은 이름 앞에 NEXT_PUBLIC_을 붙여요")
eq = ed("e_public", ".env.local", left=96, top=196, w=1000, fs=22, path="next-cafe › .env.local")
o.append(eq.html())
o.append(eq.under(1, 1, "NEXT_PUBLIC_", ENVC))
eb = ed("e_public", "components/CallButton.tsx", left=96, top=196 + eq.h + 24, w=1000, fs=21, a=14, b=19)
o.append(eb.html())
o.append(eb.boxw(2, eb.find("NEXT_PUBLIC_SHOP_PHONE"), "process.env.NEXT_PUBLIC_SHOP_PHONE", ENVC))
cq, cqh = crop_css(1160, 196, 664, "e_public_click", 618, 730, rise(3))
o.append(cq)
o.append(tag(1160, 196 + cqh + 30, "이제 버튼을 누르면 번호가 나와요", BRW, 3, 23, lead=False, w=664))
GR_ = SH["e_public"]["grep"][0]
gl = [l.rstrip() for l in GR_["around"].split("\n") if l.strip()][1:5]
gl = [l.strip() for l in gl]
gv, gvh = srcview(1160, 196 + cqh + 90, 664, gl, "…/chunks/components_CallButton_tsx….js", fs=18, hl=(len(gl) - 2 if '"02-123-4567"' in gl[-2] else len(gl) - 1, '"02-123-4567"', ENVC), order=4)
o.append(gv.replace('<div style="position:absolute', '<div' + rise(4) + ' style="position:absolute', 1))
o.append(tag(1160, 196 + cqh + 90 + gvh + 30, "브라우저가 받은 JS에 값이 그대로 박혀요", ERRC, 5, 23, lead=False, w=664))
o.append(why("NEXT_PUBLIC_은 '누구나 봐도 되는 값'이라는 표시예요. 비밀 키에는 절대 붙이지 않아요", 6))
W("env4", o, "브라우저에서도 써야 하는 값은 이름 앞에 NEXT_PUBLIC_을 붙여요. .env.local에 NEXT_PUBLIC_SHOP_PHONE을 적고, CallButton에서 process.env.NEXT_PUBLIC_SHOP_PHONE으로 읽어요. 이제 버튼을 누르면 전화번호가 나와요. 어떻게 된 걸까요? 브라우저가 받은 CallButton의 JS 파일을 열어 보면 process.env 자리에 02-123-4567이 글자 그대로 들어가 있어요. Next가 코드를 만들 때 값을 바꿔 넣는 거예요. 그래서 손님 누구나 F12로 이 값을 볼 수 있어요. 전화번호처럼 공개된 값에만 NEXT_PUBLIC_을 붙이고, 비밀번호나 API 키에는 절대 붙이지 않아요. 값을 바꾸면 개발 서버를 다시 켜거나 다시 빌드해야 새 값이 들어가요." + PRET + SHOT)

o = [sec("env5")] + head(P4, ".env.local은 GitHub에 올라가지 않아요")
GI = L("e_min", ".gitignore")
gi_a = next(i for i, l in enumerate(GI) if l.startswith("# env files"))
eg = ed("e_min", ".gitignore", left=96, top=196, w=860, fs=24, a=gi_a - 1, b=gi_a + 3, path="next-cafe › .gitignore")
o.append(eg.html())
o.append(eg.boxw(1, eg.find(".env*"), ".env*", ENVC))
o.append(tag(eg.end(eg.find(".env*")) + 30, eg.cy(eg.find(".env*")), ".env로 시작하는 파일 모두", ENVC, 1, 24))
gc = SH["r_example"]["git"][0]
tg, tgh, _ = term(96, 196 + eg.h + 40, 860, [("cmd", gc["cmd"]), ("out", gc["out"].strip().replace("\t", "   "))], 22, "~/next-cafe", rise(2))
o.append(tg)
o.append(tag(96, 196 + eg.h + 40 + tgh + 34, "34번째 줄 .env* 때문에 git이 무시해요", ENVC, 2, 23, lead=False))
o.append(note(96, 196 + eg.h + 40 + tgh + 90, 860, "create-next-app이 .gitignore에 처음부터 넣어 둔 줄이에요.", SUB, 24, fade(2)))
TBL = [("", "MENU_API_URL", "NEXT_PUBLIC_SHOP_PHONE"), ("서버 (page, getMenus)", "읽어요", "읽어요"), ("'use client' 컴포넌트", "undefined", "읽어요"),
       ("브라우저 JS 파일", "안 들어가요", "글자 그대로 들어가요"), ("화면에 그리거나 props로 넘기면", "HTML에 들어가요", "HTML에도 들어가요"),
       ("이렇게 써요", "서버에서 fetch할 때만", "공개해도 되는 값만")]
rows_ = []
for k, r in enumerate(TBL):
    cols = []
    for j, c in enumerate(r):
        col = (ENVC if j else INK) if k == 0 else (ERRC if c in ("undefined", "글자 그대로 들어가요", "HTML에 들어가요") else INK if j else SUB)
        cols.append(p(f"width:{260 if j == 0 else 280}px;flex:none;font-family:{MONO if k == 0 and j else SANS};font-size:{20 if k == 0 and j == 2 else 24}px;font-weight:{900 if k == 0 or j else 500};color:{col};word-break:keep-all", e(c)))
    rows_.append(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;gap:12px;border-top:2px solid {LINE}">' + "".join(cols) + '</div>')
o.append(f'<div{STAGGER(3, 70)} style="position:absolute;left:1020px;top:196px;width:840px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("env5", o, ".env.local은 내 컴퓨터에만 두는 파일이에요. create-next-app이 만든 .gitignore에 .env*라는 줄이 처음부터 들어 있어서, .env로 시작하는 파일은 git이 무시해요. git check-ignore -v로 물어보면 .gitignore 34번째 줄 때문에 무시한다고 알려 줘요. 그래서 git add .를 쳐도 .env.local은 올라가지 않아요. 오른쪽 표는 두 이름을 비교한 거예요. NEXT_PUBLIC_이 없는 값은 브라우저 JS에 들어가지 않아요. 그래도 화면에 그리거나 'use client' 컴포넌트에 props로 넘기면 손님이 받는 HTML에 들어가요. 가짜 키 demo-secret-123으로 build해서 소스 보기로 확인했어요. 비밀 키는 서버에서 fetch할 때만 쓰고 결과만 넘겨요. NEXT_PUBLIC_이 붙은 값은 브라우저 JS에 글자로 박히니 공개해도 되는 값만 넣어요. 친구가 어떤 값을 적어야 하는지는 7파트에서 .env.example로 알려 줘요." + TERM)

# =====================================================================================================================
# Part 5: compare
# =====================================================================================================================
o = [sec("cmp")] + head(P5, "앞에서 배운 방법과 오늘 방법을 나란히 놓아요")
CM = [("사진", "HTML과 CSS 3강 · <img src width>", "<Image src width height>", "자리를 미리 잡고, 줄인 WebP를 화면 크기별로"),
      ("다른 사이트 사진", "HTML과 CSS 3강 · 주소 그대로", "next.config의 remotePatterns", "허락한 곳만 서버가 받아 줄여요"),
      ("글꼴", "HTML과 CSS 7강 · link + font-family", "next/font/google + className", "구글에 묻지 않고 우리 서버에서"),
      ("사이트 전체 글꼴", "HTML과 CSS 7강 · body { font-family }", "layout.tsx의 body className", "모든 page에 한 번에"),
      ("서버 주소", "React 13강, Next.js 6강 · 코드에 직접", ".env.local + process.env", "값만 바꾸고 코드는 그대로"),
      ("브라우저에서 쓸 값", "코드에 직접", "NEXT_PUBLIC_ 이름", "공개해도 되는 값만")]
hdr = f'<div style="height:70px;display:flex;flex-direction:row;align-items:center">' + "".join(p(f"width:{w_}px;flex:none;font-size:24px;font-weight:700;color:{c}", t_) for w_, t_, c in ((300, "", SUB), (420, "앞에서", GRAY), (520, "오늘", NXS), (488, "달라진 점", SUB))) + '</div>'
rows_ = [hdr]
for k, (a_, b_, c_, d_) in enumerate(CM):
    col = IMGC if k < 2 else FONTC if k < 4 else ENVC
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:300px;flex:none;font-size:29px;font-weight:900;color:{col}", e(a_))
                 + p(f"width:420px;flex:none;font-family:{MONO};font-size:22px;color:{GRAY}", e(b_))
                 + p(f"width:520px;flex:none;font-family:{MONO};font-size:22px;font-weight:700;color:{INK}", e(c_))
                 + p(f"flex:1;font-size:24px;color:{SUB};word-break:keep-all", e(d_)) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("cmp", o, "앞 챕터에서 배운 방법과 오늘 방법을 한 표로 모았어요. HTML과 CSS 3강의 img는 Image로 바꾸고 height를 더해요. 다른 사이트 사진은 next.config에 허락한 곳만 써요. HTML과 CSS 7강의 link와 font-family는 next/font와 className으로 바꿔요. 사이트 전체 글꼴은 layout.tsx의 body에 한 번 입혀요. React 13강과 Next.js 6강에서 코드에 적었던 서버 주소는 .env.local로 옮기고 process.env로 읽어요. 브라우저에서도 써야 하는 공개 값은 NEXT_PUBLIC_을 붙여요. HTML과 CSS 3강과 7강의 방법도 Next에서 돌아가지만, 오늘 방법을 쓰면 Next가 크기와 요청과 값을 대신 챙겨 줘요.")

# =====================================================================================================================
# Part 6: errors
# =====================================================================================================================
o = [sec("er1")] + head(P6, "Image에 width와 height를 빼면 페이지가 안 열려요")
en = ed("t_nowh", "app/page.tsx", left=96, top=196, w=860, fs=22, a=9, b=14)
o.append(en.html())
o.append(en.tint(1, 0, 5, ERRC, 0.12))
o.append(tag(en.left + 30, en.top + en.h + 34, "width, height가 없어요", ERRC, 1, 24, lead=False))
oh, ohh, osc = ovl(1000, 196, 824, "t_nowh-overlay-2", rise(2), maxh=520)
o.append(oh)
o.append(box(3, 1012, 330, 800, 86, ERRC, 4, 10))
o.append(card(96, 196 + en.h + 120, 860, 160, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", "고치기: width={480} height={360}<br>" + f'<span style="font-weight:500;color:{SUB}">사진 칸 크기를 모르면 자리를 미리 잡을 수 없어서 막아요</span>'), 4, IMGC))
W("er1", o, "Image에서 width와 height를 지우면 오류 창에 Image with src /images/mocha.jpg is missing required width property가 떠요. Image는 사진이 오기 전에 자리를 잡아 두는 부품이라, 칸 크기를 모르면 그릴 수 없어서 아예 막아요. width와 height를 다시 적으면 고쳐져요. 사진 크기를 모를 때 부모 상자를 꽉 채우는 fill이라는 방법도 있는데, 오늘은 다루지 않아요." + PRET + OVL)

o = [sec("er2")] + head(P6, "글꼴에 weight를 빼면 Build Error가 나요")
ew_ = ed("t_noweight", "app/page.tsx", left=96, top=196, w=860, fs=22, a=0, b=7)
o.append(ew_.html())
o.append(ew_.tint(1, 3, 3, ERRC, 0.14))
o.append(tag(ew_.left + 30, ew_.top + ew_.h + 34, "weight가 없어요", ERRC, 1, 24, lead=False))
o.append(hover(96, 196 + ew_.h + 100, 860, "Property 'weight' is missing in type '{ subsets: \"latin\"[]; }' but required in type …", "ts(2345)", 2, 20))
oh, ohh, osc = ovl(1000, 196, 824, "t_noweight-overlay", rise(3), maxh=560)
o.append(oh)
o.append(tag(1000, 196 + ohh + 40, "Missing weight for Jua. Available weights: 400", ERRC, 4, 24, lead=False, mono=True))
W("er2", o, "Jua를 부를 때 weight를 빼면 화면에 Build Error가 떠요. 첫 줄은 Module not found라서 헷갈리는데, 아래쪽에 Missing weight for Jua. Available weights: 400이 진짜 원인이에요. Jua는 굵기가 400 하나뿐인 고정 글꼴이라 weight를 꼭 적어야 해요. VS Code도 저장하기 전에 weight가 빠졌다고 빨간 밑줄을 그어요. 굵기를 마음대로 고르는 가변 글꼴인 Noto Sans KR은 weight를 빼도 돼요. 오류 창의 긴 Debug info 줄은 잘라서 보여 줘요." + PRET + TSC + OVL)

o = [sec("er3")] + head(P6, "내 컴퓨터(localhost) 사진은 Image가 받지 않아요")
el_ = ed("t_localip", "app/page.tsx", left=96, top=196, w=1060, fs=22, a=9, b=16)
o.append(el_.html())
o.append(el_.boxw(1, el_.find("localhost:8000"), "http://localhost:8000", ERRC))
cl_, clh_ = crop_css(1224, 196, 600, "t_localip", 40, 280, rise(2))
o.append(cl_)
o.append(box(2, 1224 + 30 * 600 / 560, 196 + (190 - 40) * 600 / 560, 90 * 600 / 560, 64 * 600 / 560, ERRC, 4, 10))
LIP = next(l for l in SH["t_localip"]["dev"].split("\n") if "private IP" in l)
tl_, tlh_, _ = term(96, 196 + el_.h + 60, 1728, [("err", LIP[:LIP.index("If this")].rstrip()), ("dim", LIP[LIP.index("If this"):])], 19, "npm run dev", rise(3))
o.append(tl_)
o.append(note(96, 196 + el_.h + 60 + tlh_ + 30, 1728, "고치기: 사진은 public/images에 두고 /images/mocha.jpg로 불러요. dangerouslyAllowLocalIP는 위험을 알고 켜는 설정이라 쓰지 않아요.", INK, 26, fade(4)))
W("er3", o, "파이썬 서버에도 사진을 두고 http://localhost:8000/images/mocha.jpg로 불러 보면, remotePatterns에 적어도 사진이 깨져요. 터미널에는 upstream image hostname resolved to private IP라는 줄이 찍혀요. Image는 Next 서버가 사진을 대신 받아 오기 때문에, 서버 안쪽 주소를 마음대로 받게 하면 바깥 사람이 그 창구로 서버 안쪽을 들여다볼 수 있어요. 그래서 localhost 같은 내 컴퓨터 주소는 기본으로 막아요. 메시지에 나온 dangerouslyAllowLocalIP는 이름 그대로 위험을 알고 켜는 설정이라 수업에서는 쓰지 않아요. 우리 사진은 public/images에 두고 /images/로 시작하는 주소로 불러요." + PRET + SHOT + TERM)

o = [sec("er4")] + head(P6, ".env.local이 없으면 주소가 undefined가 돼요")
oh, ohh, osc = ovl(96, 196, 980, "t_noenv-overlay", maxh=520)
o.append(oh)
o.append(box(1, 110, 352, 740, 56, ERRC, 4, 10))
cn_, cnh_ = crop_css(1180, 196, 644, "t_noenv", 0, 200, rise(2))
o.append(cn_)
o.append(tag(1180, 196 + cnh_ + 34, "error.tsx가 대신 떠요 (4강)", ERRC, 2, 23, lead=False))
o.append(card(1180, 196 + cnh_ + 110, 644, 200, p(f"font-size:26px;font-weight:700;line-height:1.55;color:{INK}", "1. .env.local이 맨 위 폴더에 있나요?<br>2. 이름 철자가 코드와 같나요?<br>3. 파일을 만든 뒤 npm run dev를 다시 켰나요?"), 3, ENVC))
o.append(note(96, 196 + ohh + 40, 980, "undefined/api/menus.json: process.env.MENU_API_URL이 비어 있어서 앞에 undefined가 붙었어요.", SUB, 25, fade(4)))
W("er4", o, "git clone으로 받은 친구 컴퓨터에는 .env.local이 없어요. GitHub에 올라가지 않았으니까요. 그대로 npm run dev를 켜고 메뉴를 열면 Failed to parse URL from undefined/api/menus.json 오류가 나고, 화면에는 4강에서 만든 error.tsx가 떠요. process.env.MENU_API_URL에 값이 없어서 undefined라는 글자가 주소 앞에 붙은 거예요. .env.local이 맨 위 폴더에 있는지, 이름 철자가 코드와 같은지 확인해요. 새로 만든 파일은 개발 서버를 다시 켜야 확실히 읽혀요. 친구가 무엇을 적어야 하는지 알려 주는 방법은 7파트에서 봐요." + OVL + SHOT)

o = [sec("er5")] + head(P6, "서버 전용 값을 'use client'로 그리면 화면이 어긋나요")
eh_ = ed("t_hydra", "components/CallButton.tsx", left=96, top=196, w=880, fs=21, a=8, b=20)
o.append(eh_.html())
o.append(eh_.boxw(1, eh_.find("process.env.SHOP_PHONE"), "process.env.SHOP_PHONE", ERRC))
oh, ohh, osc = ovl(1040, 196, 784, "t_hydra-overlay", rise(2), maxh=420)
o.append(oh)
DF = ['<CallButton>', '  <p className="mt-2 text-...">', '-   02-123-4567']
o.append(card(1040, 196 + ohh + 30, 784, 170, "".join(p(f"font-family:{MONO};font-size:22px;line-height:1.6;white-space:pre;color:{ERRC if l.lstrip().startswith('-') else INK}", e(l)) for l in DF), 3, ERRC))
o.append(tag(1040, 196 + ohh + 236, "React가 찍은 차이: - 줄은 서버 HTML에만 있어요", ERRC, 3, 23, lead=False, w=784))
o.append(card(96, 196 + eh_.h + 40, 880, 200, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK}", "서버가 그린 HTML: 전화: 02-123-4567<br>브라우저가 다시 그린 화면: 전화:<br>" + f'<span style="color:{ENVC}">고치기: NEXT_PUBLIC_SHOP_PHONE</span>'), 4, ERRC))
W("er5", o, "env3에서 버튼을 눌러야 보이던 전화번호를 처음부터 보이게 바꾸면 다른 오류가 나요. 'use client' 컴포넌트도 5강에서 본 것처럼 첫 HTML은 서버가 그려요. 서버에서는 SHOP_PHONE이 읽혀서 HTML에 번호가 들어가요. 그런데 브라우저에서 다시 그릴 때는 값이 비어 있어요. 두 결과가 달라서 Hydration failed 오류가 나요. 오류 창 아래의 diff에 서버 쪽에만 02-123-4567이 있다고 보여 줘요. 브라우저에서도 보여야 하는 값이면 NEXT_PUBLIC_을 붙여요. 비밀 키라면 붙이지 말고 화면에 그리는 코드를 지워요. 첫 HTML에는 이미 값이 들어 있어요." + PRET + OVL)

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P7, "메뉴마다 사진을 붙여요: 데이터에 image, 카드에 Image")
MJL = ['[', '  { "id": 1, "name": "아메리카노", …, "image": "/images/americano.jpg" },', '  { "id": 2, "name": "라떼", …, "image": "/images/latte.jpg" },', '  …', ']']
mj = card(96, 196, 1000, 250, f'<p style="font-size:22px;font-weight:700;color:{PYC};margin-bottom:10px">~/cafe-server/api/menus.json</p>' + "".join(p(f"font-family:{MONO};font-size:21px;line-height:1.55;white-space:pre;color:{INK}", e(l)) for l in MJL), None, PYC)
o.append(mj)
o.append(tag(96, 490, "사진 파일은 next-cafe/public/images에 두고 주소만 데이터에", PYC, 1, 23, lead=False))
ec_ = ed("final", "components/MenuCard.tsx", left=96, top=550, w=1000, fs=20, a=19, b=27)
o.append(ec_.html())
o.append(ec_.tint(2, 1, 6, IMGC, 0.16))
o.append(ec_.under(3, ec_.find("src={image}"), "src={image}", IMGC))
br1, hr1 = bshot(1160, 196, 664, "r_photo_menu", url="localhost:3000/menu", h_css=600, attrs=rise(4))
o.append(hr1)
o.append(tag(1160, 196 + br1.h + 34, "카드 사진은 스크롤해야 받아요 (lazy)", IMGC, 4, 23, lead=False, w=664))
W("rt1", o, "메뉴 카드마다 사진을 붙여 봐요. 파이썬 서버의 menus.json에 image 칸을 더하고, 사진 파일은 next-cafe의 public/images에 둬요. data/menus.ts의 Menu 타입에도 image: string을 더해요. MenuCard는 props로 image를 받아 Image의 src에 넣어요. 카드 폭에 맞춰 448×336을 적었어요. 메뉴판에 사진이 나오고, 화면 아래쪽 카드 사진은 스크롤해서 가까이 와야 받아요. 메뉴가 늘어도 데이터 한 줄과 사진 파일 하나만 더하면 돼요." + PRET + SHOT + PIC)

o = [sec("rt2")] + head(P7, "상세 page 맨 위 큰 사진은 preload로 먼저 받아요")
ed_ = ed("final", "app/menu/[id]/page.tsx", left=96, top=196, w=880, fs=21, a=21, b=29)
o.append(ed_.html())
o.append(ed_.boxw(1, ed_.find("preload"), "preload", IMGC))
o.append(tag(ed_.end(ed_.find("preload")) + 30, ed_.cy(ed_.find("preload")), "lazy 대신 먼저 받아요", IMGC, 1, 24))
pre = re.findall(r'<link[^>]*as="image"[^>]*>', SH["r_photo_3"]["source"])[0].replace("&amp;", "&")
sv2, sv2h = srcview(96, 196 + ed_.h + 40, 880, ['<head>', '  <link rel="preload" as="image"', '    imageSrcSet="/_next/image?url=…mocha.jpg&w=640…"/>', '</head>'], "소스 보기 · localhost:3000/menu/3", fs=20, hl=(1, 'rel="preload" as="image"', IMGC), order=2)
o.append(sv2)
b3, h3 = bshot(1040, 196, 784, "r_photo_3", url="localhost:3000/menu/3", h_css=300, attrs=rise(3))
o.append(h3)
NW = next(c["text"] for c in SH["r_photo_nopre_3"]["console"] if "Largest" in c["text"]).split("\n")[0]
o.append(nconsole(1040, 196 + b3.h + 30, 784, [("warn", "preload 없을 때: " + NW[:92] + "…", "")], 18, rise(4)))
o.append(tag(1040, 196 + b3.h + 180, "preload를 붙이면 이 안내가 사라져요", IMGC, 5, 23, lead=False, w=784))
W("rt2", o, "메뉴 상세 page는 맨 위에 큰 사진이 있어요. 2파트에서 본 노란 안내처럼, 화면에 바로 보이는 큰 사진이 lazy면 늦게 받을 수 있어요. Image에 preload를 붙이면 lazy가 빠지고, head에 이 사진을 먼저 받으라는 link 줄이 들어가요. 소스 보기로 확인했어요. Console의 LCP 안내도 사라져요. preload는 page마다 맨 위 사진 하나에만 붙여요. 여러 장에 붙이면 먼저 받을 것이 많아져서 오히려 느려져요. 메뉴 목록의 카드 사진은 그대로 lazy로 둬요. Next.js 16에서 이전의 priority 속성이 preload로 바뀌었어요." + PRET + SHOT + CONS)

o = [sec("rt3")] + head(P7, "친구에게는 .env.example로 '적어야 할 값'을 알려 줘요")
ex_ = ed("r_example", ".env.example", left=96, top=196, w=900, fs=23, path="next-cafe › .env.example")
o.append(ex_.html())
o.append(tag(96, 196 + ex_.h + 30, "값은 예시만. 진짜 비밀 키는 적지 않아요", ENVC, 1, 23, lead=False))
g2 = ed("final", ".gitignore", left=96, top=196 + ex_.h + 90, w=900, fs=23, a=gi_a, b=gi_a + 3, path="next-cafe › .gitignore")
o.append(g2.html())
o.append(g2.boxw(2, g2.find("!.env.example"), "!.env.example", ENVC))
o.append(tag(g2.end(g2.find("!.env.example")) + 30, g2.cy(g2.find("!.env.example")), "이 파일만 빼고", ENVC, 2, 23))
GA = SH["r_example"]["git"][2]
GB = SH["final"]["git"][1]
t1, t1h, _ = term(1060, 196, 764, [("cmd", "git status --short --ignored .env*")] + [("dim", l) for l in GA["out"].strip().split("\n")], 21, "!.env.example 넣기 전", rise(3))
o.append(t1)
t2, t2h, _ = term(1060, 196 + t1h + 30, 764, [("cmd", "git status --short .env*")] + [("ok", l) for l in GB["out"].strip().split("\n")], 21, "넣은 뒤", rise(4))
o.append(t2)
o.append(tag(1060, 196 + t1h + t2h + 80, "?? = 올릴 수 있는 새 파일, !! = 무시하는 파일", SUB, 4, 22, lead=False, w=764))
t3, t3h, _ = term(1060, 196 + t1h + t2h + 140, 764, [("dim", "# 친구 컴퓨터에서"), ("cmd", "cp .env.example .env.local")], 21, "~/next-cafe", rise(5))
o.append(t3)
W("rt3", o, "친구가 git clone으로 받으면 .env.local이 없어서 er4의 오류가 나요. 그래서 적어야 할 이름과 예시 값을 .env.example 파일로 올려 둬요. 진짜 비밀 키는 적지 않고 설명과 예시만 적어요. 그런데 .gitignore의 .env* 줄은 .env.example도 무시해요. git status --ignored로 보면 두 파일 모두 !! 표시, 무시하는 파일이에요. .env* 아래에 !.env.example 한 줄을 더하면 이 파일만 빼고 무시해요. 이제 .env.example은 ?? 표시, 올릴 수 있는 새 파일이 돼요. 친구는 받은 뒤 cp .env.example .env.local로 복사해서 자기 값을 적어요. 10강에서 배포할 때도 이 이름들을 배포 서버에 적어 줘요." + TERM)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("is missing required \"width\" property", "Image에 칸 크기가 없어요", "width와 height를 적어요"),
      ("hostname … is not configured under images", "다른 사이트 사진을 허락 안 했어요", "remotePatterns에 적어요"),
      ("resolved to private IP", "localhost 주소 사진", "public/images에 두고 /images/로"),
      ("Missing weight for Jua", "고정 굵기 글꼴에 weight가 없어요", "weight: \"400\""),
      ("Failed to parse URL from undefined/…", ".env.local이 없거나 이름이 달라요", "파일, 철자 확인 뒤 다시 켜기"),
      ("값이 undefined (브라우저)", "'use client'에서 서버 전용 값", "NEXT_PUBLIC_ 붙이기 (공개 값만)"),
      ("Hydration failed … didn't match", "서버와 브라우저가 다르게 그렸어요", "NEXT_PUBLIC_ 붙이기 (공개 값만)")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:700px;flex:none;font-family:{MONO};font-size:23px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:540px;flex:none;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 셋은 사진, 가운데 하나는 글꼴, 아래 셋은 환경 변수에서 나는 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("사진을 넣어요", "next/image의 Image", '<Image src="/images/a.jpg" width={480} height={360} />', IMGC),
       ("다른 사이트 사진을 넣어요", "next.config의 remotePatterns", "images: { remotePatterns: [ … ] }", IMGC),
       ("맨 위 큰 사진을 먼저 받아요", "preload", "<Image … preload />", IMGC),
       ("글꼴을 입혀요", "next/font/google", 'const jua = Jua({ weight: "400", subsets: ["latin"] });', FONTC),
       ("컴퓨터마다 다른 값을 둬요", ".env.local + process.env", "process.env.MENU_API_URL", ENVC),
       ("브라우저에서도 써요 (공개 값만)", "NEXT_PUBLIC_ 이름", "process.env.NEXT_PUBLIC_SHOP_PHONE", ENVC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:520px;flex:none;font-size:29px;color:{INK}", e(when))
                 + p(f"width:460px;flex:none;font-size:27px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:21px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 사진은 Image로 넣고 width와 height를 적어요. 다른 사이트 사진은 next.config에 허락한 곳만 써요. page 맨 위 큰 사진에는 preload를 붙여요. 글꼴은 next/font/google에서 불러 className으로 입혀요. 컴퓨터마다 다른 값은 .env.local에 두고 process.env로 읽어요. 브라우저에서도 써야 하는 공개 값만 NEXT_PUBLIC_을 붙여요. 다음 10강에서는 오늘 정리한 프로젝트를 빌드해서 인터넷에 올려요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "사진, 글꼴, 환경 변수를 쓸 때 적는 줄")
CA = [("page.tsx", 'import Image from "next/image";\nimport { Jua } from "next/font/google";\n\nconst jua = Jua({ weight: "400", subsets: ["latin"] });\n\n<h1 className={jua.className}>우리 카페</h1>\n<Image src="/images/mocha.jpg" alt="모카"\n  width={480} height={360} />'),
      ("next.config", 'images: {\n  remotePatterns: [\n    new URL("https://example.com/photos/**"),\n  ],\n},')]
CB = [(".env.local", "MENU_API_URL=http://localhost:8000\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567"),
      ("코드", "process.env.MENU_API_URL\nprocess.env.NEXT_PUBLIC_SHOP_PHONE"),
      ("하지 않기", "비밀 키에 NEXT_PUBLIC_\n비밀 키를 화면이나 props로 넘기기\n.env.local을 git에 올리기\nImage에 width, height 빼기")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 60 + 31 * (b_.count("\n") + 1)
        plain = a_ in ("하지 않기", ".env.local", "코드")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:160px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_) if plain else light(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "사진과 글꼴", IMGC, CA, 1000)
o += sheet(1150, "환경 변수와 함정", ENVC, CB, 674)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 page.tsx에서 사진과 글꼴을 쓰는 모양과 next.config의 remotePatterns예요. remotePatterns는 수업처럼 protocol, hostname, pathname으로 나눠 적어도 되고, 여기처럼 new URL 한 줄로 적어도 돼요. 오른쪽은 .env.local과 코드에서 읽는 모양, 하지 말아야 할 네 가지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Globe", IMGC, "이미지", "img1", "img6"), ("Code", FONTC, "글꼴", "font1", "font4"),
         ("Key", ENVC, "환경 변수", "env1", "env5"), ("Search", NXS, "HTML과 CSS 3강, 7강, Next.js 6강과 비교", "cmp", "cmp"), ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
for k_, (d_, s_) in {"intro": ("들어가기", "cover"), "p1": ("왜 필요한가", "why"), "p2": ("이미지", "img1"), "p3": ("글꼴", "font1"), "p4": ("환경 변수", "env1"),
                     "p5": ("HTML과 CSS 3강, 7강, Next.js 6강과 비교", "cmp"), "p6": ("오류와 함정", "er1"), "p7": ("실제 상황", "rt1"), "wrap": ("정리", "trouble")}.items():
    SECTIONS[k_] = {"description": d_, "start": s_}
want = ["cover", "toc", "why", "why2", "why3", "big", "img1", "img2", "img3", "img4", "img5", "img6", "font1", "font2", "font3", "font4",
        "env1", "env2", "env3", "env4", "env5", "cmp", "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 220 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽" if a_ != b_ else f"{page.get(a_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:{96 + 884}px;top:{220 + 3 * 160 + 50}px;font-size:28px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 지금 아는 방법으로 사진, 글꼴, 서버 주소를 다룰 때 생기는 문제와 큰 그림이에요. 2파트는 next/image, 3파트는 next/font, 4파트는 .env.local과 NEXT_PUBLIC_이에요. 5파트는 HTML과 CSS 3강, 7강, React 13강, Next.js 6강과 비교하고, 6파트는 자주 나는 오류 다섯 가지예요. 7파트는 메뉴 사진, 상세 page의 preload, .env.example이에요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T09:00:00Z"}, "lists": "js", "title": "이미지, 폰트, 환경 변수", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
