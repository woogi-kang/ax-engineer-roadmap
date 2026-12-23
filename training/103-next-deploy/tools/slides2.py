# Slides of deck 103, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8 = "5. push하면 다시 배포", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"

# =====================================================================================================================
# Part 5: push deploys again
# =====================================================================================================================
o = [sec("auto")] + head(P5, "이제 git push origin main만 하면 Vercel이 다시 배포해요")
HL2 = RES["homeEdited"].rstrip("\n").split("\n")
hi2 = next(i for i, l in enumerate(HL2) if "8시부터" in l)
eh = ed("app/page.tsx", left=96, top=196, w=860, fs=22, lines=HL2[hi2 - 7:hi2 + 2], a=hi2 - 7)
o.append(eh.html())
o.append(eh.boxw(1, eh.find("8시부터"), "8시부터 22시까지", OR))
ta, tah, tal = term(96, 196 + eh.h + 30, 860, [("cmd", "git add app/page.tsx"), ("cmd", 'git commit -m "feat: 영업시간을 8시부터 22시까지로"'), ("cmd", "git push origin main")], 22, "next-cafe", rise(2))
o.append(ta)
DX, DY, DW = 1010, 196, 814
rowsd = ""
for k, (msg, stt, col, rid) in enumerate([("feat: 영업시간을 8시부터 22시까지로", "● Ready", "#0A7D32", "d1"), ("feat: 메뉴 페이지와 서버 데이터", "● Ready", "#0A7D32", None), ("feat: 메뉴 페이지와 서버 데이터", "● Error", "#E5484D", None)]):
    st_ = (f'<p id="{rid}" data-start="● Building" style="width:150px;font-family:{SANS};font-size:22px;font-weight:700;color:{col}">{stt}</p>' if rid
           else p(f"width:150px;font-family:{SANS};font-size:22px;font-weight:700;color:{col}", stt))
    rowsd += (f'<div{(" " + rise(3).strip()) if k == 0 else ""} style="height:88px;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 26px;border-bottom:1px solid #EAEAEA">'
              + p(f"width:130px;font-family:{SANS};font-size:20px;color:#666666", "Production") + st_
              + p(f"flex:1;font-family:{SANS};font-size:20px;color:{VBLK};white-space:nowrap;overflow:hidden", e(msg)) + p(f"font-family:{MONO};font-size:18px;color:#888888", "main") + '</div>')
inner = vtop("next-cafe") + f'<div style="padding:26px 0 0 0">' + p(f"padding-left:26px;font-family:{SANS};font-size:30px;font-weight:900;color:{VBLK};margin-bottom:16px", "Deployments") + rowsd + '</div>'
o.append(vwin(DX, DY, DW, 500, "vercel.com/haneul/next-cafe/deployments", inner))
o.append(svgpath("auto-p", f"M{96 + 860},{tal(2)} C{980},{tal(2)} {980},{DY + BAR + 64 + 26 + 60 + 44} {DX + 20},{DY + BAR + 64 + 26 + 60 + 44}"))
o.append(dot(96 + 860, tal(2), "push", GHC, PATH(3, "auto-p", 1400), 22))
o.append(text(4, "d1", "● Ready"))
bh = Browser(DX, DY + 540, 520, "start_home_rebuilt", url=VURL_HOST, h_css=200, attrs=rise(5))
o.append(bh.html())
o.append(box(6, *bh.rect(domp("start_home_rebuilt", "매일 8시부터 22시까지 열어요"), 6), BRW, 5, 10))
o.append(tag(DX + 540, DY + 540 + bh.h / 2, "1분쯤 뒤 주소에 반영", BRW, 6, 24))
W("auto", o, "한 번 연결해 두면 그다음은 간단해요. 3파트에서처럼 영업시간을 8시부터 22시까지로 고치고 git add, git commit, git push origin main을 쳐요. GitHub에 새 커밋이 올라가면 Vercel이 알아채고 Deployments 목록에 새 배포를 만들어요. 상태가 Building에서 Ready로 바뀌면 같은 주소에서 바뀐 영업시간이 보여요. 공식 문서대로 main 브랜치에 push하면 손님이 보는 Production 배포가 돼요. 맨 아래 Error 줄은 4파트에서 변수 없이 실패했던 첫 배포예요." + VDRAW + VURL + PRET + " 브라우저 화면은 고친 코드를 build하고 npm start로 띄워 찍었어요.")

o = [sec("preview")] + head(P5, "main이 아닌 브랜치를 push하면 미리보기 주소가 따로 생겨요")
tb_, tbh_, _ = term(96, 196, 860, [("cmd", "git switch -c new-menu"), ("dim", "(메뉴판을 고쳐요)"), ("cmd", "git add app/menu/page.tsx"), ("cmd", 'git commit -m "feat: 새 메뉴판"'), ("cmd", "git push origin new-menu")], 24, "next-cafe")
o.append(tb_)
o.append(nbox(96, 196 + tbh_ + 60, 400, 130, "main", GHC, "git push origin main", 1, fs=34))
o.append(nbox(96, 196 + tbh_ + 230, 400, 130, "new-menu", GHC, "git push origin new-menu", 2, fs=34))
o.append(arrow(510, 196 + tbh_ + 125, 760, 196 + tbh_ + 125, VER, 1, 5, 18))
o.append(arrow(510, 196 + tbh_ + 295, 760, 196 + tbh_ + 295, OR, 2, 5, 18))
o.append(card(780, 196 + tbh_ + 50, 1044, 150, p(f"font-size:28px;font-weight:900;color:{VER}", "Production · 손님이 보는 주소") + p(f"margin-top:8px;font-family:{MONO};font-size:24px;color:{INK}", VURL_HOST), 1, VER))
o.append(card(780, 196 + tbh_ + 220, 1044, 150, p(f"font-size:28px;font-weight:900;color:{OR}", "Preview · 로그인한 나와 허락한 사람만") + p(f"margin-top:8px;font-family:{MONO};font-size:24px;color:{INK}", "next-cafe-git-new-menu-haneul.vercel.app"), 2, OR))
o.append(card(780, 196 + tbh_ + 390, 1044, 130, p(f"font-size:26px;font-weight:900;color:{INK}", "친구에게는 공유 링크를 만들어 보내요") + p(f"margin-top:8px;font-size:22px;color:{SUB}", "Deployments에서 배포 고르기 → Share → Anyone with the link (Hobby는 계정에 하나)"), 4, OR))
o.append(card(1010, 196, 814, 240, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "Pull Request를 열면 Vercel이 미리보기 주소를 댓글로 달아 줘요")
              + p(f"margin-top:12px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "허락한 팀원이 눌러 보고, merge하면 main이 바뀌어 Production이 다시 배포돼요"), 3, GHC))
W("preview", o, "main이 아닌 브랜치도 배포돼요. 터미널과 Git 3강에서 배운 대로 git switch -c로 new-menu 브랜치를 만들어 메뉴판을 고치고 git push origin new-menu로 올려요. Vercel은 이 브랜치를 Preview 배포로 만들고 브랜치 이름이 들어간 주소를 따로 줘요. 손님이 보는 Production 주소는 그대로예요. Preview 주소는 아무에게나 열리지 않아요. 새 프로젝트에는 Vercel Authentication이 켜져 있어서 Vercel에 로그인한 나와 허락한 사람만 볼 수 있고, 친구가 열면 로그인 화면이 나와요. 친구에게 보여 주려면 Deployments에서 그 배포를 고르고 Share에서 Anyone with the link를 골라 공유 링크를 보내요. Hobby에서는 계정에 하나만 만들 수 있어요. 터미널과 Git 12강에서 배운 Pull Request를 열면 Vercel이 미리보기 주소를 댓글로 달아 줘서 허락한 팀원이 눌러 보고 의견을 줄 수 있어요. merge하면 main이 바뀌고 Production이 다시 배포돼요. 보호 설정과 공유 링크는 Vercel 공식 문서에서 확인했어요(확인일 2026-12-22)." + VDRAW + " 미리보기 주소는 Vercel이 정하는 모양을 따른 예시예요.")

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "Vite의 dist는 파일 묶음이고, Next의 .next는 서버가 실행해요")
for k, (x, title, c, cmd, outd, what, host) in enumerate([(96, "React 3~14강 my-cafe (Vite)", OR, "npm run build", "dist/", "index.html, assets/*.js, *.css", "파일만 놓으면 돼요 (GitHub Pages 같은 정적 호스팅)"),
                                                          (984, "next-cafe (Next.js)", BLD, "npm run build", ".next/", "server/, static/, 미리 만든 HTML", "Next 서버가 실행해야 해요 (npm start, Vercel)")]):
    at = rise(1) if k else ""
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:32px;font-weight:900;color:{c}", e(title), at))
    o.append(nbox(x, 260, 840, 110, cmd, c, None, None, fs=34, attrs=at))
    o.append(arrow(x + 420, 380, x + 420, 440, c, 1 if k else None, 5, 18))
    o.append(nbox(x, 450, 840, 150, outd, c, what, None, fs=40, attrs=at))
    o.append(arrow(x + 420, 610, x + 420, 670, c, 1 if k else None, 5, 18))
    o.append(card(x, 680, 840, 150, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", e(host)), 1 if k else None, c))
o.append(caption(870, "Next는 손님이 열 때 서버에서 할 일(◐, 1h 다시 만들기, route.ts)이 있어서 서버가 같이 가요", 2, SUB, 28))
W("cmp1", o, "React 3강에서 Vite 프로젝트를 npm run build하면 dist 폴더가 생겼어요. 안에는 index.html과 JS, CSS 파일뿐이라 어디든 파일만 올리면 돼요. Next의 build는 .next를 만들어요. 미리 만든 HTML도 있지만, /menu/[id]처럼 손님이 열 때 채우는 페이지, 1시간마다 다시 만드는 페이지, route.ts처럼 부를 때 실행하는 코드가 있어서 Next 서버가 실행해야 해요. 그래서 npm start나 Vercel처럼 Next 서버를 돌려 주는 곳에 올려요. 정적 내보내기 설정도 있지만 서버 기능을 못 써서 이 과정에서는 다루지 않아요.")

o = [sec("cmp2")] + head(P6, "같은 next-cafe를 세 곳에서 띄워요")
CM = [("", "npm run dev", "npm run build + start", "Vercel"),
      ("어디서", "내 컴퓨터", "내 컴퓨터", "Vercel 서버"),
      ("누가 열어요", "나", "나 (확인용)", "누구나"),
      ("주소", "localhost:3000", "localhost:3000", "https://….vercel.app"),
      ("코드를 고치면", "저장하면 바로", "다시 build", "push하면 다시 배포"),
      ("환경 변수", ".env.local", ".env.local", "Settings의 Environment Variables"),
      ("언제 써요", "만들면서", "올리기 전 확인", "손님에게")]
rows_ = []
for k, r_ in enumerate(CM):
    hd = k == 0
    cells = p(f"width:330px;padding-left:24px;font-size:27px;color:{SUB}", e(r_[0]))
    for j, (v, c) in enumerate(zip(r_[1:], (MYC, BLD, VER))):
        cells += p(f"width:{460 if j < 2 else 480}px;font-size:{28 if not hd else 30}px;font-weight:{900 if hd else 700};color:{c};{('font-family:' + MONO) if (hd or k == 3) and j < 2 else ''};word-break:keep-all", e(v))
    rows_.append(f'<div style="height:{90 if not hd else 80}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFECE4;" if hd else ""}">' + cells + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(outline(2, 96 + 330 + 460 - 16, 196, 466, 80 + 6 * 90 + 8, BLD, 4, 12))
o.append(caption(860, "가운데 칸에서 되면 Vercel에서도 거의 같게 돼요. 다른 점은 환경 변수 자리예요", 2, INK, 30))
W("cmp2", o, "같은 next-cafe를 세 곳에서 띄웠어요. dev는 만들면서 쓰고, build와 start는 올리기 전에 내 컴퓨터에서 확인할 때 써요. Vercel은 손님에게 여는 곳이에요. 가운데 build와 start에서 잘 되면 Vercel에서도 거의 같게 돼요. Vercel도 같은 npm run build를 치기 때문이에요. 다른 점 하나가 환경 변수 자리예요. 내 컴퓨터는 .env.local, Vercel은 Settings의 Environment Variables에 따로 넣어요.")

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
o = [sec("er1")] + head(P7, "dev에서는 화면이 떴는데, build는 타입 오류에서 멈춰요")
TF = RES["typeErrFiles"]["app/menu/[id]/page.tsx"].rstrip("\n").split("\n")
ie = next(i for i, l in enumerate(TF) if "m.id === id" in l)
et = ed("app/menu/[id]/page.tsx", left=96, top=196, w=1000, fs=23, lines=TF[ie - 3:ie + 4], a=ie - 3, squig={3: "m.id === id"})
o.append(et.html())
TE = tlines(RES["buildTypeErr"]["out"], "Running TypeScript", None)
TE = [l for l in TE if l.strip()]
tt, tth, ttl = term(96, 196 + et.h + 30, 1728, trunc(rows_of(TE, None), 1728, 21), 21, "npm run build", rise(1))
o.append(tt)
o.append(box(2, 96 + 24 + tw("app/menu/[id]/page.tsx(12,34): ", 21) - 4, ttl(1) - 17, tw("error TS2367", 21) + 10, 34, ERRC, 4, 6))
o.append(tag(1140, 196 + 100, "3강의 함정: 주소의 id는 글자예요", ERRC, 1, 28, lead=False))
o.append(tag(1140, 196 + 160, "고치기: m.id === Number(id)", BRW, 3, 28, lead=False))
o.append(card(1140, 196 + 206, 684, 140, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "Vercel도 같은 build라서 같은 줄에서 멈추고 Error가 돼요. 손님 주소는 앞 배포 그대로예요"), 4, ERRC))
W("er1", o, "3강에서 본 함정이에요. 상세 page에서 Number를 빼고 m.id === id로 비교하면 npm run dev에서는 오류 창 없이 없는 메뉴 화면이 떠요. 그런데 npm run build는 TypeScript 검사에서 TS2367을 내고 Failed to type check로 멈춰요. Vercel도 같은 build를 치니 배포가 Error가 돼요. 다행히 실패한 배포는 손님 주소에 나가지 않고 앞의 배포가 그대로 남아요. Number(id)로 고치고 다시 push하면 돼요. 그래서 push하기 전에 내 컴퓨터에서 build를 한 번 쳐 보는 게 좋아요." + TERM + TSC.replace("빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은", "빨간 물결선 자리는 build가 알려 준 줄과 칸이고, 편집기 모양은"))

o = [sec("er2")] + head(P7, "build 없이 npm start를 치면 결과물이 없다고 해요")
SN = tlines(RES["startNoBuild"]["out"], "▲", "Could not find")
last = SN[-1]
cut = [last[:last.index("Try building")].rstrip(), "  " + last[last.index("Try building"):last.index("https://")].rstrip(), "  " + last[last.index("https://"):]]
rows = rows_of(SN[:-1], "npm start") + [("err", cut[0]), ("err", cut[1]), ("dim", cut[2])]
tn, tnh, tnl = term(96, 196, 1728, rows, 23, "next-cafe")
o.append(tn)
o.append(tint(1, 112, tnl(len(rows) - 3) - 18, 1696, 3 * 34.5 + 2, "#FF7B72", 0.16))
o.append(tag(96, 196 + tnh + 50, "Ready가 찍혀도 바로 꺼져요. npm run build를 먼저 쳐요", ERRC, 2, 30, lead=False))
o.append(tag(96, 196 + tnh + 110, ".next를 지웠거나, git clone으로 막 받은 프로젝트에서 자주 만나요", SUB, 3, 28, lead=False))
W("er2", o, "npm start는 .next를 실행하는 명령이라, build를 안 했거나 .next를 지웠으면 Could not find a production build in the .next directory라고 하고 꺼져요. Ready 줄이 먼저 찍혀서 켜진 줄 알기 쉬워요. git clone으로 막 받은 프로젝트도 .next가 없어요. .gitignore에 들어 있으니까요. npm install, npm run build, npm start 순서로 쳐요." + TERM + " 긴 오류 한 줄은 세 줄로 나눠 보여 줘요. 아래 at 줄은 줄였어요.")

o = [sec("er3")] + head(P7, "환경 변수를 고쳤는데 그대로예요. 새 배포부터 적용돼요")
TLX = [(96, "배포 1", "변수 없음", "Error", ERRC), (560, "변수 저장", "Settings · Save", "배포 1은 그대로", GRAY), (1024, "Redeploy", "배포 2 시작", "Building", OR), (1488, "배포 2", "변수 있음", "Ready", BRW)]
for k, (x, t, s_, st_, c) in enumerate(TLX):
    o.append(nbox(x, 230, 336, 170, t, c, s_, k + 1, fs=34))
    o.append(p(f"position:absolute;left:{x}px;top:420px;width:336px;text-align:center;font-size:26px;font-weight:700;color:{c}", e(st_), fade(k + 1)))
    if k < 3:
        o.append(arrow(x + 344, 315, TLX[k + 1][0] - 8, 315, GRAY, k + 2, 4, 16))
o.append(p(f"position:absolute;left:96px;top:520px;font-size:30px;font-weight:900;color:{VER}", "브라우저 코드가 읽는 NEXT_PUBLIC_ 변수는 build 때 JS 안에 적혀요(9강)", rise(5)))
o.append(note(96, 580, 1728, "그래서 값을 바꾸면 이것도 다시 배포해야 해요. 서버에서만 읽는 MENU_API_URL도 build 때 메뉴를 받는 데 써서 마찬가지예요.", SUB, 28, fade(5)))
o.append(code_card(96, 690, 1100, [S("var", "process") + "." + S("var", "env") + "." + S("var", "NEXT_PUBLIC_SHOP_PHONE") + "   " + S("com", "// build 때 값이 적혀요")], 26, rise(6), title="CallButton.tsx", path="next-cafe › components")[0])
W("er3", o, "Settings에서 환경 변수를 저장해도 이미 만든 배포는 바뀌지 않아요. 공식 문서도 환경 변수 변경은 새 배포부터 적용된다고 해요. 그래서 저장한 뒤에는 Redeploy를 누르거나 새로 push해요. 9강에서 본 NEXT_PUBLIC_으로 시작하는 변수는 build 때 브라우저 JS 안에 값이 적혀 들어가요. 값을 바꾸면 다시 build해야 바뀌어요. MENU_API_URL은 서버에서만 읽지만 build 때 메뉴를 받는 데 쓰니 마찬가지로 다시 배포해요." + VDRAW)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P8, "push하기 전에 내 컴퓨터에서 한 번 해 봐요")
CK = [("npm run build", "타입 오류, 빠진 변수를 여기서 먼저 찾아요", "✓ Compiled successfully", BLD),
      ("npm start", "localhost:3000에서 페이지를 눌러 봐요", "✓ Ready", BLD),
      ("git status", ".env.local, .next가 목록에 없는지 봐요", " M app/page.tsx", GHC),
      ("git push origin main", "Vercel Deployments에서 Ready를 확인해요", "● Ready", VER)]
for k, (cmd, what, out, c) in enumerate(CK):
    y = 210 + k * 180
    o.append(badge(96, y + 20, k + 1, c, k + 1))
    o.append(chip(176, y + 18, cmd, c, fade(k + 1), 30))
    o.append(p(f"position:absolute;left:176px;top:{y + 92}px;font-size:27px;color:{INK}", e(what), fade(k + 1)))
    o.append(p(f"position:absolute;left:1180px;top:{y + 26}px;width:644px;padding:14px 22px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:24px;color:{'#7EE787' if out.startswith(('✓', '●')) else '#C9D1D9'};white-space:pre", e(out), fade(k + 1)))
W("rt1", o, "Vercel에서 실패를 기다리는 것보다 내 컴퓨터에서 먼저 보는 게 빨라요. 첫째, npm run build로 타입 오류나 빠진 변수를 찾아요. 둘째, npm start로 띄워 페이지를 눌러 봐요. 셋째, git status로 .env.local과 .next가 올라갈 목록에 없는지 봐요. 넷째, git push origin main 뒤 Vercel의 Deployments에서 Ready를 확인해요. 1분이면 끝나는 확인이에요.")

o = [sec("rt2")] + head(P8, "가격을 바꿨는데 그대로예요. 7강의 revalidate 주소를 불러요")
CW = 724
PY0 = domp("start_price_old", "아메리카노")[1] - 20
before = Browser(0, 0, CW, "start_price_old", url=VURL_HOST + "/menu", h_css=90, y0=PY0).html()
after = Browser(0, 0, CW, "start_price_new", url=VURL_HOST + "/menu", h_css=90, y0=PY0).html()
CHh = Browser(0, 0, CW, "start_price_old", h_css=90, y0=PY0).h
o.append(compare("cmp-price", 1100, 196, CW, CHh, before, after, 50))
o.append(p(f"position:absolute;left:1100px;top:{196 + CHh + 14}px;width:{CW}px;font-size:21px;color:{SUB};text-align:center", "막대를 끌어 4500원과 4300원을 비교해요"))
ST2 = [("1", "cafe-server의 menus.json에서 4500 → 4300, push", GHC), ("2", "/menu를 새로고침: 4500원 그대로 (○ 1h)", ERRC),
       ("3", f"https://{VURL_HOST}/api/revalidate/menus", VER), ("4", "새로고침: 4300원", BRW)]
for k, (n, t, c) in enumerate(ST2):
    y = 220 + k * 150
    o.append(badge(96, y, n, c, k + 1))
    o.append(p(f"position:absolute;left:176px;top:{y + 6}px;width:1080px;font-size:28px;font-weight:700;line-height:1.4;color:{INK};{('font-family:' + MONO + ';font-size:23px;') if k == 2 else ''}word-break:break-all", e(t), fade(k + 1)))
o.append(p(f"position:absolute;left:176px;top:{220 + 2 * 150 + 56}px;font-family:{MONO};font-size:22px;color:{SUB}", e(RES["revalidateBody"]), fade(3)))
o.append(card(96, 820, 1160, 120, p(f"font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "GitHub의 raw 주소도 5분(max-age=300)까지 옛 파일을 줄 수 있어요. 바로 안 바뀌면 조금 기다렸다 다시 불러요"), 5, GRAY))
W("rt2", o, "배포한 뒤 아메리카노를 4300원으로 내린다고 해 봐요. cafe-server 레포의 menus.json을 고쳐 push해요. next-cafe는 다시 배포할 필요가 없어요. 그런데 /menu를 새로고침하면 4500원 그대로예요. 3파트의 ○ 1h 기억나죠? build 때 받아 둔 메뉴를 1시간 동안 써요. 바로 바꾸려면 7강에서 만든 /api/revalidate/menus 주소를 열어요. revalidated true가 오고, 다시 열면 4300원이 나와요. 한 가지 더, GitHub의 raw 주소도 응답에 max-age=300을 달아서 5분까지 옛 파일을 줄 수 있어요. 바로 안 바뀌면 조금 기다렸다가 다시 불러요. revalidate 주소는 누구나 부를 수 있어요. 연습 사이트는 그대로 둬도 되지만, 손님을 받는 사이트라면 배포 전에 지우거나 비밀 값을 확인한 요청만 받아요." + " 화면과 응답은 npm start 상태에서 menus.json을 고치고 revalidate 주소를 불러 찍은 실제 값이에요." + VURL + SHOT)

o = [sec("rt3")] + head(P8, "8강에서 비워 둔 사이트 주소를 진짜 주소로 바꿔요")
A1 = [tok("e1", S("ctl", "export") + " " + S("kw", "const") + " " + S("var", "siteUrl") + " = " + S("str", '"http://localhost:3000"') + ";")]
A2 = [tok("e1", S("ctl", "export") + " " + S("kw", "const") + " " + S("var", "siteUrl") + " = " + f'<span{MARK(2)} style="background:rgba(31,138,76,.35);border-radius:6px">' + S("str", f'"https://{VURL_HOST}"') + "</span>;")]
c1, h1_, _ = code_card(96, 196, 1100, A1, 28, ' id="site1"' + MORPH_FROM(), title="site.ts", lang="TS", path="next-cafe › data › site.ts")
c2, h2_, _ = code_card(96, 196, 1100, A2, 28, MORPH(1, "site1"), title="site.ts", lang="TS", path="next-cafe › data › site.ts")
o.append(c1)
o.append(c2)
o.append(tag(1240, 196 + h1_ // 2, "이 한 줄만 고쳐요", BRW, 2, 28))
TY = 196 + h1_ + 70
RB = [("cmd", "curl http://localhost:3000/robots.txt")] + [("out", l) for l in RES["public_robots.txt"].strip().split("\n") if l.strip()]
tr_, trh, trl = term(96, TY, 820, trunc(RB, 820, 20), 20, "app/robots.ts → /robots.txt", rise(3))
o.append(tr_)
o.append(tint(4, 112, trl(len(RB) - 1) - 15, 788, 30, "#7EE787", 0.18))
LOCS = [l for l in RES["public_sitemap.xml"].split("\n") if "<loc>" in l]
SM = [("cmd", "curl http://localhost:3000/sitemap.xml")] + [("out", l) for l in LOCS[:4]] + [("dim", f"… <loc> {len(LOCS)}개")]
ts_, tsh_, tsl_ = term(1004, TY, 820, trunc(SM, 820, 20), 20, "app/sitemap.ts → /sitemap.xml", rise(4))
o.append(ts_)
o.append(tint(5, 1020, tsl_(1) - 15, 788, 4 * 30, "#7EE787", 0.18))
OG = [l for l in RES["public_head"] if 'og:image"' in l][0]
OY = TY + max(trh, tsh_) + 30
to_, toh, tol = term(96, OY, 1728, trunc([("out", OG)], 1728, 20), 20, "app/layout.tsx의 metadataBase → /about의 링크 미리보기 그림", rise(5))
o.append(to_)
o.append(why("주소를 한 곳에 모아 두면 배포 주소가 바뀌어도 한 줄만 고쳐요", 6))
W("rt3", o, "8강에서 링크 미리보기와 sitemap, robots를 만들 때 사이트 주소를 data/site.ts 한 곳에 모아 두고 localhost:3000을 적어 뒀어요. 이제 진짜 주소가 생겼으니 그 한 줄을 vercel.app 주소로 바꿔요. robots.txt의 Sitemap 줄, sitemap.xml의 주소들, 링크 미리보기 그림(og:image) 주소가 모두 이 값을 읽어서 같이 바뀌어요. push하기 전에 npm run build와 npm start로 띄워 curl로 확인해 보면 주소가 바뀐 게 보여요. 고치고 push하면 자동으로 다시 배포돼요. 나중에 가게 이름으로 도메인을 사서 연결해도 이 한 줄만 고치면 돼요." + " 세 칸의 내용은 siteUrl을 이 주소로 바꿔 build하고 npm start로 띄운 뒤 /robots.txt, /sitemap.xml, /about에서 받은 실제 값이에요. 주소의 haneul은 예시 계정 이름이에요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("localhost에서 연결을 거부했습니다", "다른 기기에서 localhost를 열었어요", "배포한 https 주소를 보내요"),
      ("Failed to parse URL from undefined/…", "Vercel에 환경 변수가 없어요", "Settings에 넣고 Redeploy"),
      ("ECONNREFUSED 127.0.0.1:8000", "build 때 localhost에 물었어요", "누구나 닿는 https 주소로"),
      ("error TS2367 · Failed to type check", "dev에서 지나친 타입 오류", "고치고 build 먼저 쳐 보기"),
      ("Could not find a production build", "build 없이 npm start", "npm run build부터"),
      ("고쳤는데 화면이 그대로 (start)", "start는 .next를 실행해요", "다시 build, 또는 push"),
      ("가격이 그대로 (○ 1h)", "build 때 받아 둔 메뉴예요", "/api/revalidate/menus")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:720px;font-family:{MONO};font-size:23px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:520px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "배포하다 막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 셋은 1파트와 4파트에서, 아래 넷은 3파트, 7파트, 8파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("손님용 결과물을 만들어요", "npm run build", ".next/ 와 Route 표 (○ ◐ ƒ)", BLD),
       ("결과물을 내 컴퓨터에서 확인해요", "npm start", "localhost:3000, N 표시 없음", BLD),
       ("코드를 Vercel에 넘겨요", "GitHub 레포 → Import", ".env.local, .next는 안 올라가요", GHC),
       ("비밀 값과 주소를 넣어요", "Environment Variables", "저장한 뒤 Redeploy", VER),
       ("고친 코드를 내보내요", "git push origin main", "Production 다시 배포", VER),
       ("손님 전에 미리 봐요", "브랜치 push", "Preview 주소", OR)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:560px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 손님용 결과물은 npm run build로 만들고, Route 표로 페이지마다 언제 만드는지 봐요. npm start로 내 컴퓨터에서 확인해요. 코드는 GitHub 레포로 Vercel에 넘기고, .env.local은 올라가지 않으니 Environment Variables에 따로 넣은 뒤 다시 배포해요. 그다음부터는 git push origin main이 곧 배포예요. 손님 전에 보고 싶으면 브랜치를 push해서 Preview 주소로 봐요. 도메인 연결, 서버 기능을 지키는 방법, 배포 기록으로 되돌리기는 다음에 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "올리기 전과 올릴 때 쓰는 줄")
CA = [("확인", "npm run build\nnpm start            → localhost:3000"),
      ("올리기", "git add app components data public\ngit commit -m \"feat: …\"\ngit push origin main"),
      ("처음 한 번", "gh repo create next-cafe --public --source=. --remote=origin\nVercel: Add New… → Project → Import → Deploy")]
CB = [("Vercel", "Settings → Environment Variables\nDeployments → ⋯ → Redeploy\n브랜치 push → Preview 주소"),
      ("하지 않기", ".env.local을 git add\nVercel에 localhost 주소\nbuild 없이 npm start")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 60 + 34 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:20px;line-height:34px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "내 컴퓨터", BLD, CA, 1020)
o += sheet(1170, "Vercel과 함정", VER, CB, 654)
W("cheatsheet", o, "올리기 전과 올릴 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 내 컴퓨터에서 치는 명령이에요. build와 start로 확인하고, add, commit, push로 올려요. 처음 한 번은 gh repo create와 Vercel의 Import가 필요해요. 오른쪽은 Vercel에서 누르는 곳과 하지 말아야 할 세 가지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", BLD, "가장 작은 예제", "min1", "min2"), ("Search", BLD, "하나씩 보기", "route", "devstart"),
         ("Cloud", VER, "Vercel에 올리기", "push", "ok"), ("PaperPlane", VER, "push하면 다시 배포", "auto", "preview"), ("Activity", OR, "비교하기", "cmp1", "cmp2"),
         ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "route", "shell", "stale", "devstart", "push", "import", "configure", "fail", "local", "envvar", "vlog", "ok",
        "auto", "preview", "cmp1", "cmp2", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 localhost 주소가 친구에게 안 열리는 장면과 큰 그림이에요. 2파트는 npm run build와 npm start를 처음 쳐 봐요. 3파트는 Route 표, 미리 만든 HTML, 다시 build해야 하는 까닭, dev와 start 비교예요. 4파트는 GitHub와 Vercel로 처음 배포하고 환경 변수를 넣어요. 5파트는 push만으로 다시 배포되는 장면과 미리보기 주소예요. 6파트는 Vite와 비교, 7파트는 자주 나는 오류 셋, 8파트는 올리기 전 점검, 가격 바꾸기, 사이트 주소 바꾸기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T14:00:00Z"}, "lists": "js", "title": "빌드와 배포", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
