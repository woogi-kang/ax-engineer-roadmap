# Slides of deck 94, part 4 to the end, the table of contents and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
P4 = "4. 비교하기"
NR_ = sorted(range(3), key=lambda k: RES["prod"]["runs"][k]["next"]["perf"]["seen"])[1]

o = [sec("race")] + head(P4, f"같은 느린 휴대폰에서 메뉴가 {sec_(V_SEEN)}와 {sec_(N_SEEN)}에 나와요", BL)
X0, X1, TMAX = 330, 1780, 3400
tx = lambda ms: X0 + (X1 - X0) * ms / TMAX
TW_, TH_ = 210, 260
ROWS = [("my-cafe", "Vite", VC, "vite", VR, [(500, "흰 화면"), (int(V_FCP) + 10, "불러오는 중"), (int(V_SEEN) + 30, "메뉴")], V_SEEN),
        ("next-cafe", "Next.js", NC, "next", NR_, [(500, "흰 화면"), (int(N_SEEN) + 30, "메뉴"), (int(N_LOAD) + 20, "JS까지 다 받음")], N_SEEN)]
for r, (nm, sub, c, kind, run, th, seen) in enumerate(ROWS):
    y = 200 + r * 360
    o.append(p(f"position:absolute;left:96px;top:{y + 80}px;width:220px;font-size:32px;font-weight:900;color:{c}", e(nm), fade(1 + r)))
    o.append(p(f"position:absolute;left:96px;top:{y + 126}px;width:220px;font-size:24px;color:{SUB}", e(sub), fade(1 + r)))
    for k, (ms, lab) in enumerate(th):
        fn = film_frame(run, kind, ms)
        x_ = tx(ms) - TW_ / 2
        if k:
            x_ = max(x_, prev_x + TW_ + 40)
        prev_x = x_
        hl_ = (r == 0 and k == 2) or (r == 1 and k == 1)
        o.append(f'<div{rise(1 + r)}{DELAY(k * 120)} style="position:absolute;left:{x_:.0f}px;top:{y}px;width:{TW_}px;height:{TH_}px;border-radius:10px;overflow:hidden;border:3px solid {c if hl_ else LINE};background:#FFFFFF"><img src="{img_uri(os.path.join(SHOTS, fn), (0, 0, 560, 693))}" style="display:block;width:100%;height:100%;object-fit:cover;object-position:top"></div>')
        o.append(p(f"position:absolute;left:{x_ - 20:.0f}px;top:{y + TH_ + 8}px;width:{TW_ + 40}px;text-align:center;font-size:22px;font-weight:700;color:{c if hl_ else GRAY}", f"{ms / 1000:.1f}초 {lab}", fade(1 + r)))
AY = 200 + 2 * 360 + 10
o.append(f'<div style="position:absolute;left:{X0}px;top:{AY}px;width:{X1 - X0}px;height:2px;background:{GRAY}"></div>')
for s_ in range(0, 4):
    o.append(p(f"position:absolute;left:{tx(s_ * 1000) - 30:.0f}px;top:{AY + 10}px;width:60px;text-align:center;font-family:{MONO};font-size:22px;color:{GRAY}", f"{s_}초"))
o.append(caption(980, "Next.js는 메뉴를 먼저 보여 주고, 버튼에 쓸 JS는 그 뒤에 받아요", 3, size=28))
W("race", o, f"같은 느린 휴대폰 조건에서 두 앱을 열었더니, my-cafe는 {sec_(V_SEEN)}, next-cafe는 {sec_(N_SEEN)}에 메뉴가 나왔어요. 위 줄의 my-cafe는 흰 화면, 불러오는 중, 메뉴 순서로 바뀌어요. 아래 줄의 next-cafe는 흰 화면 다음에 바로 메뉴가 나와요. HTML 안에 메뉴가 들어 있으니까요. 다만 next-cafe도 JS를 다 받는 건 {sec_(N_LOAD)}쯤이에요. 그 전에는 화면은 보여도 버튼 같은 동작은 아직 붙지 않아요. 큰 그림에서 본 하이드레이션이 이 사이에 일어나요. 그래서 서버에서 그리기는 먼저 보여 주는 데 강하고, 모든 앱이 무조건 빨라진다는 뜻은 아니에요. 오른쪽 아래 사진은 화면이 바뀌지 않아서 메뉴 그대로예요. 글꼴 파일이 늦게 와서 글자 모양이 살짝 바뀌는 순간도 있어요." + PERFN + " 사진은 가운데 값이 나온 회차를 크롬이 녹화한 화면이에요.")

# cmp_table
o = [sec("cmp_table")] + head(P4, "Vite 앱과 Next.js 앱을 한 표로 놓아 봐요", BL)
CMP = [("시작하는 곳", "index.html과 main.tsx", "page.tsx (Next.js가 불러요)", "2강"),
       ("주소 나누기", "라우터 라이브러리를 골라 설치", "폴더가 곧 주소", "3강"),
       ("서버가 보내는 HTML", '빈 <div id="root">', "메뉴가 찬 HTML", "오늘"),
       ("데이터 받기", "useEffect, fetch, loading (React 13강, 14강)", "서버에서 받아 HTML에 넣기", "6강"),
       ("서버 코드", "파이썬 서버 따로, proxy로 잇기 (React 13강)", "같은 프로젝트의 app/api", "6강"),
       ("개발 서버", "npm run dev, 5173번", "npm run dev, 3000번", "2강"),
       ("빌드 결과", "dist 폴더 (파일만)", ".next 폴더, npm start로 켜기", "오늘")]
hdr = (f'<div style="height:70px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
       + p(f"width:400px;font-size:26px;font-weight:700;color:{GRAY}", "") + p(f"width:560px;font-size:30px;font-weight:900;color:{VC}", "Vite + React (my-cafe)")
       + p(f"width:620px;font-size:30px;font-weight:900;color:{NC}", "Next.js (next-cafe)") + p(f"flex:1;font-size:24px;font-weight:700;color:{GRAY}", "챕터") + '</div>')
rows = []
for a_, b_, c_, d_ in CMP:
    rows.append(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                + p(f"width:400px;font-size:28px;font-weight:700;color:{INK}", e(a_))
                + p(f"width:560px;padding-right:30px;box-sizing:border-box;font-size:26px;line-height:1.35;color:{SUB};word-break:keep-all", e(b_))
                + p(f"width:620px;padding-right:30px;box-sizing:border-box;font-size:26px;line-height:1.35;font-weight:700;color:{INK};word-break:keep-all", e(c_))
                + p(f"flex:1;font-size:24px;color:{GRAY}", e(d_)) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px">' + hdr + f'<div{STAGGER(1, 90)}>' + "".join(rows) + '</div></div>')
W("cmp_table", o, "지금까지 만든 Vite 앱과 Next.js 앱을 한 표에 놓았어요. 시작하는 곳은 index.html과 main.tsx 대신 page.tsx이고, Next.js가 불러요. 주소를 나눌 때 라이브러리를 고를 필요 없이 폴더를 만들면 돼요. 서버가 보내는 HTML에는 메뉴가 들어 있어요. React 13강, 14강에서 useEffect와 fetch, loading state로 하던 데이터 받기는 서버에서 미리 받아 HTML에 넣는 방법으로 바뀌어요. 파이썬 서버를 따로 켜고 proxy로 잇던 일은 같은 프로젝트의 app/api 폴더에서 할 수 있어요. 개발 서버 명령은 같은 npm run dev지만 주소가 3000번이에요. 빌드 결과는 오늘 오류와 함정에서 봐요. 오른쪽 칸이 그 내용을 배우는 챕터예요.")

# when: which to pick
o = [sec("when")] + head(P4, "세 가지를 물어보고, 하나라도 '네'면 Next.js가 편해요", BL)
QS = [("주소가 여러 개인가요?", "메뉴, 가게 정보, 주문 내역처럼"), ("검색되거나 링크로 공유되나요?", "손님이 찾아 들어오고, 메신저로 퍼지는 페이지"), ("서버에서 할 일이 있나요?", "데이터 받기, 비밀 키 쓰기, 주문 저장")]
for k, (q, ex) in enumerate(QS):
    y = 220 + k * 170
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:96px;top:{y}px;width:1040px;height:140px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 34px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{INK};text-align:center;line-height:56px;font-size:28px;font-weight:900;color:#FFFFFF", str(k + 1))
             + f'<div style="display:flex;flex-direction:column;gap:6px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(q)) + p(f"font-size:24px;color:{SUB}", e(ex)) + '</div></div>')
    o.append(arrow(1144, y + 70, 1290, 380, NC, 2, 4, 16))
o.append(nbox(1300, 270, 524, 220, "Next.js", NC, "하나라도 네", 2, fs=44))
o.append(nbox(1300, 600, 524, 220, "Vite + React", VC, "모두 아니요", 3, fs=40))
o.append(p(f"position:absolute;left:1300px;top:836px;width:524px;font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", "예: 로그인한 직원만 쓰는 화면 하나", fade(3)))
o.append(caption(760, "react.dev의 기준도 같아요. 라우팅이 필요하면 프레임워크예요", 4, x=96, w=1040, size=28))
W("when", o, "어느 쪽을 고를지는 세 가지를 물어보면 돼요. 주소가 여러 개인가요? 메뉴, 가게 정보, 주문 내역처럼 페이지가 나뉘면 네예요. 검색되거나 링크로 공유되나요? 손님이 검색해서 들어오거나 메신저로 퍼지는 페이지면 네예요. 서버에서 할 일이 있나요? 데이터를 받거나, 손님에게 보이면 안 되는 비밀 키를 쓰거나, 주문을 저장하면 네예요. 하나라도 네면 Next.js가 편해요. 셋 다 아니요라면, 예를 들어 로그인한 직원만 쓰는 화면 하나라면 Vite와 React로도 충분해요. 앞에서 본 react.dev의 기준, 라우팅이 필요하면 프레임워크가 낫다는 말과 같은 이야기예요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
P5 = "5. 오류와 함정"

# e_node18
o = [sec("e_node18")] + head(P5, "Node.js 18에서 켜면 바로 멈춰요", BL)
n18 = RES["errors"]["node18"]
lines_ = [("cmd", "node -v"), ("out", n18["node"]), ("cmd", "npm run dev"), ("out", "")] + [("err" if "Node.js" in l else "dim", l) for l in n18["out"].strip("\n").split("\n")]
th_, thh, tly = term(96, 220, 1728, lines_, fs=26, title="next-cafe")
o.append(th_)
ei = next(k for k, (kd, l) in enumerate(lines_) if "required" in l)
o.append(box(1, 96 + 20, tly(ei) - 22, 1700, 44, RED, 4, 8))
o.append(p(f"position:absolute;left:96px;top:{220 + thh + 50}px;font-size:30px;font-weight:700;color:{INK}", "Next.js 16은 Node.js 20.9 이상이 필요해요. React 1강에서 배운 nvm으로 수업 버전 26을 써요", rise(2)))
o.append(chip(96, 220 + thh + 120, "nvm use 26", SV, rise(2), fs=30))
o.append(p(f"position:absolute;left:340px;top:{220 + thh + 128}px;font-size:26px;color:{SUB}", "새 터미널에서도 26이 되게 하려면 nvm alias default 26", rise(2)))
W("e_node18", o, "Node.js 18에서 Next.js를 켜면 한 줄만 찍고 멈춰요. Next.js 16은 Node.js 20.9 이상에서 돌아요. 메시지도 그대로 말해 줘요. 지금 18.20.8을 쓰고 있는데, 20.9.0 이상이 필요하다고요. React 1강에서 nvm으로 Node 버전을 바꾸는 법을 배웠어요. nvm use 26으로 수업 버전으로 바꾸고 다시 npm run dev를 치면 돼요. 새 터미널에서도 26이 되게 하려면 nvm alias default 26을 쳐 둬요. Windows의 nvm-windows는 React 1강에서 본 것처럼 default 없이 nvm use 26 하나로 바뀌어요." + f" 출력은 Node.js {n18['node'][1:]}에서 실제로 npm run dev를 친 결과예요.")

# e_usestate
o = [sec("e_usestate")] + head(P5, "React 9강의 useState를 page.tsx에 그대로 쓰면 빨간 화면이 떠요", BL)
lines_u = RES["errors"]["e_usestate"]["file"].rstrip("\n").split("\n")
eu = Ed(96, 210, 760, lines_u, fname="page.tsx", fs=22, path="next-cafe › app › page.tsx", squig={0: "useState"}, clip=True)
o.append(eu.html())
pth, crop_ = overlay_card("e_usestate.png")
hh_, im_ = shot_img("e_usestate.png", 900, 210, 924, crop_, rise(1))
o.append(im_)
s_ = 924 / (crop_[2] - crop_[0])
o.append(box(2, 900 + (165 - crop_[0]) * s_, 210 + (344 - crop_[1]) * s_, 1640 * s_, 128 * s_, RED, 4, 8))
o.append(p(f"position:absolute;left:96px;top:{eu.top + eu.h + 40}px;width:760px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "Next.js의 컴포넌트는 처음에 서버에서 돌아요. 누르면 바뀌는 부분은 따로 떼어 브라우저용으로 표시해요", rise(3)))
o.append(p(f"position:absolute;left:96px;top:{eu.top + eu.h + 170}px;width:760px;font-size:26px;color:{NC};font-weight:700", "'use client'로 나누는 법은 5강에서 배워요", rise(3)))
W("e_usestate", o, "React 9강에서 배운 useState를 page.tsx에 그대로 쓰면 Next.js가 빨간 화면을 띄워요. 메시지를 읽어 보면, useState를 쓰는 모듈을 React 서버 컴포넌트에 불러왔다고 해요. 이 기능은 클라이언트 컴포넌트에서만 쓸 수 있고, 고치려면 파일에 use client라고 표시하라고 알려 줘요. Next.js의 app 폴더에 있는 컴포넌트는 기본으로 서버에서 돌아요. 서버에는 손님의 클릭이 없으니 누를 때마다 바뀌는 state를 둘 수 없어요. 그래서 버튼처럼 브라우저에서 바뀌어야 하는 부분만 떼어 브라우저용이라고 표시해요. 어디를 떼어 내는지, 서버와 브라우저의 경계를 어디에 긋는지는 5강에서 자세히 배워요. 오늘은 오류가 나는 까닭만 알아 두면 돼요. 지금 열어 보면 오류 창의 버전 옆에 (stale)이 붙어 있을 수 있어요. 더 새 버전의 Next.js가 나왔다는 표시라서 수업은 그대로 해도 돼요. 빨간 화면은 next dev가 실제로 띄운 화면을 찍은 그림이에요.")

# e_storage
o = [sec("e_storage")] + head(P5, "React 12강의 localStorage도 page.tsx에서는 읽을 수 없어요", BL)
lines_s = RES["errors"]["e_storage"]["file"].rstrip("\n").split("\n")
es_ = Ed(96, 210, 760, lines_s, fname="page.tsx", fs=22, path="next-cafe › app › page.tsx", clip=True)
o.append(es_.html())
o.append(es_.tint(1, 1, 1, RED, 0.28))
pth, crop2 = overlay_card("e_storage.png")
crop2 = (crop2[0], crop2[1], crop2[2], min(crop2[3], crop2[1] + 640))
hh2, im2 = shot_img("e_storage.png", 900, 210, 924, crop2, rise(1))
o.append(im2)
DY2 = es_.top + es_.h + 60
o.append(nbox(96, DY2, 330, 150, "서버 (Node.js)", SV, "page.tsx를 먼저 실행", 2, fs=28))
o.append(nbox(526, DY2, 330, 150, "브라우저", NC, "localStorage 서랍", 2, fs=28))
o.append(p(f"position:absolute;left:96px;top:{DY2 + 172}px;width:760px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "서랍은 브라우저에만 있어요. 서버에서 먼저 도는 page.tsx는 서랍을 열 수 없어요", rise(3)))
tl = RES["errors"]["e_storage"]["terminal"]
warn = next((l for l in tl.split("\n") if "ExperimentalWarning" in l), "")
o.append(p(f"position:absolute;left:900px;top:{210 + hh2 + 30}px;width:924px;font-family:{MONO};font-size:19px;line-height:1.5;color:{GRAY};word-break:break-all", e(re.sub(r"^\(node:\d+\) ", "(node) ", warn)), fade(4)))
o.append(p(f"position:absolute;left:900px;top:{210 + hh2 + 100}px;width:924px;font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", "터미널에 함께 찍힌 경고예요. Node.js 26에서는 이름은 있지만 비어 있어서 getItem을 못 읽어요", fade(4)))
W("e_storage", o, "React 12강에서 장바구니를 담아 둔 localStorage도 page.tsx에서는 읽을 수 없어요. page.tsx는 서버에서 먼저 실행되는데, localStorage는 브라우저에 있는 서랍이라 서버에는 없어요. 오류 메시지는 Cannot read properties of undefined, getItem을 읽을 수 없다는 뜻이에요. Node.js 26에서는 localStorage라는 이름은 있지만 파일을 정해 주지 않으면 비어 있어서 이런 메시지가 나와요. 터미널에도 localStorage를 쓸 수 없다는 경고가 같이 찍혀요. Node.js 22 이하에서는 localStorage is not defined라고 나와요. 어느 쪽이든 까닭은 같아요. localStorage를 쓰는 부분도 브라우저용 컴포넌트로 떼어 내야 하고, 이것도 5강에서 배워요." + RUN + " 빨간 화면은 next dev가 띄운 화면을 찍은 그림이에요.")

# e_build
o = [sec("e_build")] + head(P5, "npm run build를 해도 dist 폴더가 없어요", BL)
vb = [l for l in RES["prod"]["viteBuild"].strip("\n").split("\n") if l.strip()]
vb = [l for l in vb if l.startswith("dist/") or l.startswith("✓ built") or l.startswith("> tsc") ]
nb = RES["prod"]["nextBuild"]
rt = nb[nb.find("Route (app)"):].strip("\n").split("\n")
rt = [l for l in rt if l.strip()]
tv, tvh, tvy = term(96, 230, 840, [("cmd", "npm run build")] + [("ok" if l.startswith("✓") else "out", l) for l in vb], fs=21, title="my-cafe")
o.append(sat_label(96, 186, "my-cafe", VC, "", 26))
o.append(tv)
tn, tnh, tny = term(984, 230, 840, [("cmd", "npm run build"), ("dim", "…")] + [("out", l) for l in rt], fs=21, title="next-cafe", attrs=fade(2))
o.append(sat_label(984, 186, "next-cafe", NC, fade(2), 26))
o.append(tn)
yb = 230 + max(tvh, tnh) + 40
o.append(p(f"position:absolute;left:96px;top:{yb}px;width:840px;font-size:28px;font-weight:700;color:{VC}", "dist 폴더의 파일을 아무 웹 서버에 올려요", fade(1)))
o.append(p(f"position:absolute;left:984px;top:{yb}px;width:840px;font-size:28px;font-weight:700;color:{NC}", ".next 폴더가 생기고, npm start로 Next.js 서버를 켜요", fade(3)))
o.append(chip(984, yb + 64, "npm start", NC, fade(3), fs=28))
o.append(p(f"position:absolute;left:1210px;top:{yb + 72}px;font-size:24px;color:{SUB}", "주소는 개발 때처럼 localhost:3000", fade(3)))
o.append(caption(780, "Next.js 앱은 Node.js가 도는 곳에 올려요. 파일만 내보내는 방법도 따로 있어요", 4, size=28))
W("e_build", o, "Vite처럼 npm run build를 하고 dist 폴더를 찾으면 Next.js에는 없어요. 왼쪽 my-cafe는 빌드하면 dist 폴더에 index.html, CSS, JS 파일 세 개가 생겨요. 이 파일들은 아무 웹 서버에나 올리면 돼요. 오른쪽 next-cafe는 빌드 결과가 .next 폴더에 들어가고, 터미널 끝에 주소별 표가 나와요. 동그라미는 미리 HTML로 만들어 둔 페이지라는 뜻이에요. 이 앱을 켜려면 npm start로 Next.js 서버를 띄워요. 그래서 Next.js 앱은 보통 Node.js가 도는 곳에 올려요. 서버 없이 파일만 내보내는 방법도 있지만, 그때는 서버에서 할 수 있는 일이 줄어요. 이름만 알아 두면 돼요. Next.js 빌드 출력의 앞부분은 줄였어요." + RUN)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"

# x_share
o = [sec("x_share")] + head(P6, "가게 정보 페이지를 메신저로 공유하면, 미리보기가 달라요", BL)
ea = ed_next("app/about/page.tsx", 96, 210, 900, fs=23, a=0, b=7)
o.append(ea.html())
o.append(ea.tint(1, 2, 4, NC, 0.22))
o.append(tag(96, ea.top + ea.h + 34, "이 페이지의 제목과 설명", NC, 1, 27, lead=False))


def title_of(h):
    m = re.search(r"<title>(.*?)</title>", h)
    return m.group(1) if m else ""


def desc_of(h):
    m = re.search(r'<meta name="description" content="(.*?)"', h)
    return m.group(1) if m else ""


def preview(x, y, w, url, ttl, desc, color, attrs=""):
    body = (p(f"font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(ttl))
            + (p(f"margin-top:8px;font-size:23px;line-height:1.4;color:{SUB};word-break:keep-all", e(desc)) if desc else p(f"margin-top:8px;font-size:23px;color:#B0B4BC", "설명 없음"))
            + p(f"margin-top:12px;font-size:21px;color:{GRAY}", e(url)))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:26px 30px;border-radius:18px;background:#FFFFFF;border-left:8px solid {color};box-shadow:0 2px 0 #D9D6CE, 0 12px 30px rgba(29,35,48,0.08)">' + body + '</div>')


va, na = RES["dev"]["viteAbout"], RES["dev"]["nextAbout"]
o.append(sat_label(1060, 196, "my-cafe의 /about을 붙이면", VC, fade(2), 25))
o.append(preview(1060, 236, 764, "localhost:5173/about", title_of(va), desc_of(va), VC, fade(2)))
o.append(sat_label(1060, 500, "next-cafe의 /about을 붙이면", NC, fade(3), 25))
o.append(preview(1060, 540, 764, "localhost:3000/about", title_of(na), desc_of(na), NC, fade(3)))
o.append(caption(860, "미리보기는 HTML의 title과 description을 읽어요. Vite 앱은 어느 주소든 같은 index.html이에요", 4, x=96, w=1728, size=28))
o.append(why("페이지마다 metadata를 적으면, 서버가 그 제목을 HTML에 넣어서 보내요.", 5))
W("x_share", o, "가게 정보 페이지 링크를 메신저에 붙였다고 해 봐요. 메신저는 JS를 실행하지 않고 HTML의 title과 description만 읽어서 미리보기를 만들어요. my-cafe는 어느 주소로 들어와도 서버가 같은 index.html을 보내요. 그래서 /about도 제목이 우리 카페이고 설명이 없어요. next-cafe는 about 폴더의 page.tsx에 metadata를 적어 두면, 서버가 그 제목과 설명을 HTML에 넣어서 보내요. 그래서 미리보기에 가게 정보와 영업시간이 나와요. 미리보기 카드는 실제 서버가 보낸 HTML의 title과 description 글자를 옮겨 그린 그림이에요. 메신저 화면은 아니에요. metadata는 8강에서 더 자세히 다뤄요." + RUN)

# x_pick
o = [sec("x_pick")] + head(P6, "우리 카페에서 만들 세 가지, 무엇으로 만들까요", BL)
PICK = [("사장님 재고 화면", "직원만 로그인해서 쓰는 화면 하나", ["주소 하나", "검색 안 됨", "서버 일은 기존 API"], "Vite + React", VC),
        ("카페 홈페이지", "메뉴, 가게 정보, 오시는 길", ["주소 여러 개", "검색되고 공유돼요", "메뉴를 서버에서"], "Next.js", NC),
        ("주문 앱", "메뉴판, 장바구니, 주문 내역", ["주소 여러 개", "주문 저장은 서버", "장바구니는 브라우저"], "Next.js", NC)]
for k, (t1, t2, qs, ans, c) in enumerate(PICK):
    x = 96 + k * 584
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:{x}px;top:210px;width:552px;height:620px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:3px solid {LINE};padding:36px 34px;display:flex;flex-direction:column;gap:10px">'
             + p(f"font-size:36px;font-weight:900;color:{INK}", e(t1)) + p(f"font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all;margin-bottom:20px", e(t2))
             + "".join(p(f"font-size:27px;line-height:2;color:{INK};border-top:2px solid {LINE}", e(q)) for q in qs) + '</div>')
    o.append(p(f"position:absolute;left:{x + 34}px;top:720px;width:484px;padding:16px 0;border-radius:14px;background:{c};text-align:center;font-size:32px;font-weight:900;color:#FFFFFF", e(ans), rise(2 + k)))
o.append(caption(880, "세 가지 질문에 하나라도 '네'가 있으면 Next.js를 골라요", 5, size=28))
W("x_pick", o, "앞에서 본 세 가지 질문을 우리 카페가 만들 세 가지에 대어 봐요. 사장님 재고 화면은 직원만 로그인해서 쓰는 화면 하나예요. 주소가 하나이고 검색될 일도 없어요. 데이터는 이미 있는 서버 API에서 받는다면 Vite와 React로 충분해요. 카페 홈페이지는 메뉴, 가게 정보, 오시는 길처럼 주소가 여러 개이고, 손님이 검색하고 링크를 공유해요. Next.js가 맞아요. 주문 앱도 주소가 여러 개이고 주문은 서버에 저장해야 해서 Next.js가 편해요. 장바구니처럼 브라우저에서 바뀌는 부분은 5강에서 배울 브라우저용 컴포넌트로 만들어요. 정답이 하나로 정해진 문제는 아니에요. 팀이 잘 아는 도구, 이미 있는 서버도 함께 따져서 골라요.")

# x_move
o = [sec("x_move")] + head(P6, "my-cafe를 Next.js로 옮기면, 조각마다 갈 곳이 정해져 있어요", BL)
MOVE = [("index.html의 title, lang", "app/layout.tsx", "2강"),
        ("main.tsx의 createRoot", "없어요, Next.js가 해요", "2강"),
        ("App.tsx", "app/page.tsx", "2강, 3강"),
        ("components/MenuCard.tsx", "components/MenuCard.tsx 그대로", "오늘"),
        ("담기 버튼의 useState", "'use client' 컴포넌트", "5강"),
        ("useEffect, fetch, loading", "서버에서 받기와 loading.tsx", "4강, 6강"),
        ("파이썬 서버와 proxy", "app/api의 route.ts", "6강")]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{VC}", "my-cafe (Vite)"))
o.append(p(f"position:absolute;left:1000px;top:196px;font-size:28px;font-weight:900;color:{NC}", "next-cafe (Next.js)", fade(1)))
for k, (a_, b_, ch) in enumerate(MOVE):
    y = 250 + k * 96
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:700px;height:72px;box-sizing:border-box;padding:0 24px;border-radius:12px;background:#FFFFFF;border:2px solid {hexa(VC, 0.5)};font-family:{MONO};font-size:24px;line-height:68px;color:{INK};white-space:nowrap", e(a_)))
    o.append(arrow(808, y + 36, 988, y + 36, NC, 1 + (k >= 4), 4, 14, wipe=True))
    o.append(p(f"position:absolute;left:1000px;top:{y}px;width:640px;height:72px;box-sizing:border-box;padding:0 24px;border-radius:12px;background:{hexa(NC, 0.08)};border:2px solid {hexa(NC, 0.5)};font-family:{MONO};font-size:24px;line-height:68px;font-weight:700;color:{INK};white-space:nowrap", e(b_), fade(1 + (k >= 4))))
    o.append(p(f"position:absolute;left:1664px;top:{y + 16}px;width:160px;font-size:24px;font-weight:700;color:{GRAY};white-space:nowrap", e(ch), fade(1 + (k >= 4))))
o.append(caption(950, "컴포넌트는 거의 그대로 가고, 바뀌는 건 '어디서 도는가'예요", 3, size=28))
W("x_move", o, "지금까지 만든 my-cafe를 Next.js로 옮긴다면 조각마다 갈 곳이 정해져 있어요. index.html에 적던 탭 제목과 lang은 app/layout.tsx로 가요. main.tsx에서 하던 createRoot는 Next.js가 대신해서 없어져요. App.tsx는 app/page.tsx가 되고, MenuCard 같은 컴포넌트는 그대로 옮겨요. 아래 세 줄이 앞으로 배울 내용이에요. 담기 버튼처럼 useState를 쓰는 부분은 5강의 use client 컴포넌트가 되고, useEffect와 fetch, loading으로 하던 일은 6강의 서버에서 받기와 4강의 loading.tsx로 바뀌어요. React 13강의 파이썬 서버와 proxy가 하던 일은 6강에서 맛보는 app/api 폴더로 옮길 수 있어요. 오른쪽 숫자가 그 챕터예요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("recap")] + head("정리", "왜 Next.js인지, 언제 무엇을 쓰는지", BL)
RCP = [("손님과 로봇이 바로 메뉴를 읽게 하고 싶어요", "서버에서 그리기 (SSR)", "HTML에 내용이 들어가요", NC),
       ("버튼을 눌러 화면을 바꾸고 싶어요", "하이드레이션", "JS가 뒤따라와서 붙여요", NC),
       ("페이지가 여러 개예요", "프레임워크 Next.js", "폴더가 주소 (3강)", NC),
       ("화면 부품을 만들고 싶어요", "라이브러리 React", "React 1~14강에서 배운 그대로", RC),
       ("직원만 쓰는 화면 하나예요", "Vite + React", "지금 방식으로 충분해요", VC)]
rows_ = []
for k, (when, what, note_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-size:29px;color:{INK}", e(when)) + p(f"width:500px;font-size:29px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:26px;color:{SUB}", e(note_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{NC};white-space:nowrap", "다음 챕터 2강")
         + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "create-next-app으로 next-cafe를 직접 만들고, 만들어진 폴더를 Vite의 my-cafe와 나란히 읽어요.") + '</div>')
W("recap", o, "오늘 본 것을 언제 쓰는지로 정리해요. 손님과 검색 로봇, 링크 미리보기가 바로 메뉴를 읽게 하려면 서버에서 그려서 HTML에 내용을 넣어요. 버튼 같은 동작은 JS가 뒤따라와서 붙이고, 이 일을 하이드레이션이라고 불러요. 페이지가 여러 개인 서비스라면 프레임워크인 Next.js가 주소와 서버와 빌드를 정해 줘요. 화면 부품은 여전히 React로 만들어요. 직원만 쓰는 화면 하나라면 지금의 Vite 방식으로 충분해요. 다음 챕터에서는 create-next-app으로 next-cafe를 직접 만들고, 만들어진 폴더를 my-cafe와 나란히 읽어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "오늘 나온 말과 명령", BL)
TERMS = [("CSR", "브라우저에서 그리기. 빈 HTML과 JS를 받아 브라우저가 화면을 만들어요"), ("SSR", "서버에서 그리기. 서버가 React를 실행해 내용이 찬 HTML을 보내요"),
         ("하이드레이션", "이미 그려진 HTML에 JS가 버튼 동작을 붙이는 일"), ("라이브러리", "내가 필요할 때 불러 쓰는 도구. React"),
         ("프레임워크", "정해진 자리의 내 코드를 불러 주는 틀. Next.js"), ("App Router", "app 폴더로 주소를 만드는 Next.js 방식")]
CMDS = [("node -v", "20.9 이상인지 확인 (수업은 26)"), ("npm run dev", "개발 서버, localhost:3000"), ("npm run build", "빌드, 결과는 .next 폴더"), ("npm start", "빌드한 앱을 서버로 켜기"), ("Ctrl+U", "소스 보기로 HTML 확인 (React 3강)")]


def sheet(x, w, title, color, rows, key_w, mono_key):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for a_, b_ in rows:
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:{key_w}px;flex:none;font-family:{MONO if mono_key else SANS};font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(a_))
                   + p(f"flex:1;font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", e(b_)) + '</div>')
        y += 104
    return out


o += sheet(96, 1000, "말", NC, TERMS, 230, False)
o += sheet(1180, 644, "명령", SV, CMDS, 250, True)
W("cheatsheet", o, "오늘 나온 말과 명령을 한 장에 모았어요. 왼쪽은 CSR과 SSR, 하이드레이션, 라이브러리와 프레임워크, App Router예요. 오른쪽은 Node 버전 확인, 개발 서버, 빌드, 빌드한 앱 켜기, 그리고 소스 보기예요. 설치와 폴더는 2강부터 하나씩 해요.")

# ---------- order and toc ----------
PARTS = [("Warning", VC, "Vite 앱에서 막히는 곳", "why_blank", "why_parts"), ("Globe", NC, "큰 그림", "big", "react_docs"),
         ("Code", RC, "같은 메뉴판을 Next.js로", "min_code", "min_nojs"), ("Clock", SLATE, "비교하기", "race", "when"),
         ("Wrench", RED, "오류와 함정", "e_node18", "e_build"), ("Star", TEAL, "실제 상황", "x_share", "x_move")]
SECTIONS["p1"] = {"description": PARTS[0][2], "start": "why_blank"}
SECTIONS["p2"] = {"description": PARTS[1][2], "start": "big"}
SECTIONS["p3"] = {"description": PARTS[2][2], "start": "min_code"}
SECTIONS["p4"] = {"description": PARTS[3][2], "start": "race"}
SECTIONS["p5"] = {"description": PARTS[4][2], "start": "e_node18"}
SECTIONS["p6"] = {"description": PARTS[5][2], "start": "x_share"}
SECTIONS["wrap"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why_blank", "why_nojs", "why_slow", "why_parts", "big", "what_next", "lib_fw", "lib_fw2", "react_docs",
        "min_code", "min_src", "min_nojs", "race", "cmp_table", "when", "e_node18", "e_usestate", "e_storage", "e_build",
        "x_share", "x_pick", "x_move", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("recap", 0)}–{page.get("cheatsheet", 0)}쪽은 정리와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 React 14강까지 만든 Vite 앱 my-cafe를 소스 보기, JavaScript 끄기, 느린 휴대폰으로 열어 보며 어디서 막히는지 봐요. 2파트는 HTML을 브라우저에서 만드는 방식과 서버에서 만드는 방식을 그림으로 보고, 라이브러리와 프레임워크의 차이를 봐요. 3파트는 같은 메뉴판을 Next.js로 만들어 소스 보기로 비교해요. 4파트는 두 앱을 같은 조건에서 재 보고 표로 정리해요. 5파트는 처음 Next.js를 켤 때 자주 만나는 오류 네 가지예요. 6파트는 링크 공유, 도구 고르기, my-cafe 옮기기 지도로 마무리해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T03:00:00Z"}, "lists": "js", "title": "Next.js 소개", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
