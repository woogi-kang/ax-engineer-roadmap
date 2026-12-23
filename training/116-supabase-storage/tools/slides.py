# Slides of deck 116. Run through gen.py, which defines the helpers and loads tools/out/res.json as RES.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
R = RES
A_ID = R["signup"].split("\n")[0].split()[1]
B_ID = R["signup"].split("\n")[1].split()[1]
PUB_URL = [l for l in R["s116-menus"].split("\n") if "storage" in l][0].split("|")[3].strip()
PHOTO = PUB_URL.rsplit("/", 1)[1]                      # 1797311946943.jpg
REC = R["receipts-objects"].split("\n")[2].split("|")[1].strip()   # <a id>/<time>.png
REC_FILE = REC.split("/")[1]
TP = R["token-payload"]
ST = R["signed-times"]
ADMIN = "localhost:3116/admin"
SIGNED_BAR = "127.0.0.1:58321/storage/v1/object/sign/receipts/c9c2b1e7-…/" + REC_FILE + "?token=eyJhbGciOi…"
SIGNED_SHORT = "…/sign/receipts/…?token=…"
SIGNED_MID = "…/sign/receipts/c9c2b1e7-…/" + REC_FILE + "?token=…"


def form_shot(left, top, w, shot, tid=None, attrs="", y0=180, h=110, url=ADMIN):
    """The /admin form row and its message line (css y 180..290 of the page)."""
    return Shot(left, top, w, shot, url, (20, y0, 960, h), tid=tid, attrs=attrs)


def msg_ring(sh, order, w_css=470, color=ERRC):
    x, y, w, h = sh.rect((38, 254, w_css, 25), 6)
    return box(order, x, y, w, h, color, 4, 8)


def tlines(text):
    """Terminal rows from a saved transcript: '$ ' lines are commands, '(' lines are notes."""
    out = []
    for l in text.split("\n"):
        if l.startswith("$ "):
            out.append(("cmd", l[2:]))
        elif l.startswith("("):
            out.append(("dim", l))
        elif l.startswith("4") or "error" in l.lower():
            out.append(("err", l))
        elif l.startswith("2"):
            out.append(("ok", l))
        else:
            out.append(("out", l))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#C9B8F5;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Supabase 4강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">파일 저장소<br>(Storage)</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">메뉴 사진과 영수증 파일을<br>Storage 버킷에 올려요</p>']
CX = 1180
cov.append(nbox(CX + 150, 150, 340, 130, "브라우저", "#5BC48A", "사진 고르기", 2, fs=34, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(CX + 150, 400, 340, 130, "Next 서버", "#7FA6F2", "createMenu", 3, fs=34, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(CX, 680, 300, 150, "Storage 버킷", "#B9A6F2", "파일 · supabase-js", 4, fs=30, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(CX + 340, 680, 300, 150, "menus 표", "#E79A2C", "주소 · pg", 4, fs=30, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(CX + 320, 290, CX + 320, 390, "#8B95A8", 3, 4, 18))
cov.append(arrow(CX + 280, 540, CX + 160, 670, "#B9A6F2", 4, 4, 18))
cov.append(arrow(CX + 360, 540, CX + 480, 670, "#E79A2C", 4, 4, 18))
W("cover", cov, "오늘은 Supabase Storage로 파일을 다뤄요. Next.js 19강에서 만든 메뉴 추가 폼은 사진을 고를 수 없어서 새 메뉴의 사진이 늘 같은 그림이었어요. 이번에는 폼에서 고른 사진을 Storage의 버킷에 올리고, 그 사진의 주소를 menus 표에 적어요. 손님이 올리는 영수증은 나만 보는 비공개 버킷에 둬요. 표에 쓰는 일은 지금까지처럼 서버에서 pg로 하고, 파일은 supabase-js의 Storage로 올린다는 역할 나누기가 오늘의 중심이에요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "Next.js 19강에서 추가한 메뉴는 사진이 늘 new.jpg예요")
sh = Shot(96, 196, 820, "s115-menu-new-card", "localhost:3116/menu", (0, 0, 1000, 520), tid="w-card")
o.append(sh.html())
x, y, w_, h_ = sh.rect((57, 21, 448, 336), 4)
o.append(box(2, x, y, w_, h_, ERRC, 5, 10))
rows = R["s115-menus"].split("\n")
th, hh, tc = psql(980, 196, 844, "\n".join(rows[:-1]), 22, "psql · menus 표")
o.append(th)
k5 = next(i for i, l in enumerate(rows) if "new.jpg" in l)
o.append(box(1, 980 + 24 + tw2(rows[k5].split("/images")[0], 22) - 6, tc(k5) - 19, tw("/images/new.jpg", 22) + 12, 38, ERRC, 4, 8))
o.append(tag(980, 196 + hh + 60, "바닐라 라떼를 추가했더니 image 칸이 기본값이에요", ERRC, 1, 26, lead=False, w=844))
o.append(caption(760, "폼에는 이름과 가격 칸만 있어요. 사장님이 사진을 고를 곳이 없어요.", 3, INK, 32))
W("why", o, "3강이 끝난 카페에서 /admin의 메뉴 추가 폼으로 바닐라 라떼를 추가해 봤어요. 메뉴는 잘 들어갔는데 /menu의 카드에는 Next.js 19강에서 정한 기본 사진 new.jpg가 나와요. psql로 menus 표를 보면 5번 줄의 image 칸이 /images/new.jpg예요. 폼에는 이름과 가격 칸만 있어서 사진을 고를 방법이 없어요. 새 메뉴마다 진짜 사진을 붙이는 게 오늘의 첫 목표예요." + LOCAL, ("p1", "왜 필요한가"))

o = [sec("why2")] + head(P1, "public 폴더에 사진을 넣어도 켜 둔 서버는 몰라요")
pl = tlines(R["public-after-start"])
th, hh, tc = term(96, 196, 1340, pl, 23, "터미널 · npm run build 뒤 npm run start로 켠 서버", tid="w2-t")
o.append(th)
k404 = next(i for i, (k, t) in enumerate(pl) if t == "404")
o.append(box(1, 96 + 24 - 6, tc(k404) - 19, 60, 38, ERRC, 4, 8))
o.append(tag(200, tc(k404), "켠 뒤에 넣은 파일은 404", ERRC, 1, 26))
k200 = [i for i, (k, t) in enumerate(pl) if t == "200"]
o.append(box(2, 96 + 24 - 6, tc(k200[1]) - 19, 60, 38, BRW, 4, 8))
o.append(tag(200, tc(k200[1]), "서버를 다시 켜야 보여요", BRW, 2, 26))
o.append(note(1480, 220, 344, "public 폴더의 파일 목록은 서버가 켜질 때 정해져요.", SUB, 26, fade(3)))
o.append(note(1480, 420, 344, "배포한 사이트라면 사진 한 장마다 다시 배포해야 해요.", INK, 28, fade(3)))
o.append(caption(196 + hh + 50, "사진은 코드 밖, 언제든 올릴 수 있는 곳에 둬야 해요.", 4, INK, 32))
W("why2", o, "사진을 public/images에 넣으면 되지 않을까요? npm run build 뒤 npm run start로 켠 서버에서 실제로 해 봤어요. 원래 있던 new.jpg는 200이에요. 서버를 켜 둔 채 vanilla.jpg를 public/images에 복사하고 열었더니 404가 나왔어요. 서버를 껐다 다시 켜니 200이 됐어요. public 폴더의 파일 목록은 서버가 켜질 때 정해지기 때문이에요. Next.js 10강에서 Vercel에 배포한 사이트라면 사진 한 장을 바꿀 때마다 커밋하고 다시 배포해야 해요. 사장님이 화면에서 사진을 고르면 바로 쓸 수 있는 곳이 필요해요. 이 실험은 npm run dev가 아니라 배포와 같은 npm run start로 했어요.")

o = [sec("big")] + head(P1, "표는 pg로 쓰고, 파일은 supabase-js로 Storage에 올려요")
o.append(f'<div{fade(2)} style="position:absolute;left:1180px;top:236px;width:644px;height:624px;border:3px dashed #CBBDF0;border-radius:22px"></div>')
o.append(sat_label(1206, 250, "Supabase 프로젝트", SUPA, fade(2), 24))
o.append(nbox(96, 430, 330, 170, "브라우저", BRW, "/admin 폼", 1, "b-br", 36))
o.append(nbox(620, 430, 380, 170, "Next 서버", NXS, "createMenu", 1, "b-nx", 36))
o.append(nbox(1240, 300, 524, 170, "menus 표", DATA, "image 칸", 3, "b-db", 36))
o.append(nbox(1240, 640, 524, 170, "Storage 버킷", SUPA, "menu-images", 2, "b-st", 36))
o.append(svgpath("pth1", "M426,515 L620,515"))
o.append(arrow(430, 515, 612, 515, BRW, 1, 5, 18, wipe=True))
o.append(dot(523, 515, "사진 파일", BRW, PATH(1, "pth1")))
o.append(svgpath("pth2", "M1000,560 L1240,700"))
o.append(arrow(1004, 562, 1232, 696, SUPA, 2, 5, 18, wipe=True))
o.append(dot(1120, 630, PHOTO, SUPA, PATH(2, "pth2"), 20))
o.append(label(1010, 740, "supabase-js · upload", SUPA, 2, 24))
o.append(arrow(1004, 468, 1232, 400, DATA, 3, 5, 18, wipe=True))
o.append(label(1090, 390, "pg · insert", DATA, 3, 24))
o.append(f'<svg{WIPE(4)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M1500,812 L1500,930 L260,930 L260,640" fill="none" stroke="{BRW}" stroke-width="4" stroke-dasharray="12 10"/></svg>')
o.append(arrow(260, 660, 260, 606, BRW, 4, 4, 18))
o.append(label(880, 930, "/menu의 사진은 Next 서버가 버킷에서 받아 줄여서 줘요", BRW, 4, 26, False))
o.append(caption(236, "파일은 버킷에, 그 파일의 주소는 표에 적어요.", 5, SUB, 30, w=1040))
W("big", o, "오늘의 큰 그림이에요. 브라우저의 폼에서 사진을 고르면 Next 서버의 createMenu가 받아요. 서버는 두 가지 일을 해요. 사진 파일은 supabase-js로 Supabase Storage의 menu-images 버킷에 올리고, 올린 사진의 주소는 지금까지처럼 pg로 menus 표의 image 칸에 적어요. 버킷은 Storage 안에 파일을 넣는 칸이에요. 표 읽고 쓰기는 pg, 파일은 supabase-js라는 역할이 이 덱 끝까지 같아요. 손님이 /menu를 열면 Next 서버가 표에 적힌 공개 주소로 버킷에서 사진을 받아, 크기를 줄여서 브라우저에 줘요. 색은 브라우저 초록, Next 서버 파랑, Supabase 보라, 데이터 주황이에요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("bucket1")] + head(P2, "Storage에서 menu-images 버킷을 Public으로 만들어요")
sh = Shot(96, 196, 860, "studio-new-bucket-menu-images", "127.0.0.1:58323/project/default/storage/files", (400, 118, 600, 440), tid="b1-s")
o.append(sh.html())
x, y, w_, h_ = sh.rect((426, 280, 388, 46), 6)
o.append(box(1, x, y, w_, h_, SUPA, 5, 10))
cs = Shot(1010, 196, 814, "dash-new-bucket", "supabase.com/dashboard/project/…/storage/files", (122, 108, 578, 214), tid="b1-c", dpr=1)
o.append(cs.html())
x, y, w_, h_ = cs.rect((142, 200, 538, 36), 5)
o.append(box(1, x, y, w_, h_, SUPA, 4, 10))
o.append(dot(x + w_ - 130, y + h_ / 2, "menu-images", SUPA, fade(1)))
x, y, w_, h_ = cs.rect((140, 264, 50, 30), 5)
o.append(box(2, x, y, w_, h_, SUPA, 4, 10))
o.append(dot(1760, y + h_ / 2, "켜요", SUPA, fade(2)))
o.append(tag(1010, 610, "Public bucket: 주소만 알면 누구나 읽어요", SUPA, 2, 28, lead=False, w=814))
o.append(note(1010, 680, 814, "왼쪽은 로컬 Studio, 오른쪽은 클라우드 대시보드의 같은 창이에요. 클라우드 창은 비어 있는 채로 찍어서 이름과 Public은 직접 채워요.", GRAY, 23))
o.append(tag(1010, 790, "Restrict file size: 4MB", ERRC, 3, 28, lead=False, w=814))
o.append(tag(1010, 850, "Restrict MIME types: image/jpeg, image/png, image/webp", ERRC, 3, 28, lead=False, w=814))
o.append(why("버킷마다 공개를 정해요. 메뉴 사진은 손님 누구나 봐야 해서 공개예요."))
W("bucket1", o, "대시보드 왼쪽의 Storage 메뉴에서 New bucket을 눌러 버킷을 만들어요. 이름은 menu-images예요. 이름은 만든 뒤에 바꿀 수 없어요. Public bucket을 켜면 주소만 알면 누구나 파일을 읽을 수 있어요. 메뉴 사진은 가게 앞 메뉴판처럼 손님 누구나 봐야 하니 공개로 만들어요. 왼쪽 화면은 이 덱의 출력을 만든 로컬 Supabase 스택의 Studio에서 같은 창을 연 거예요. 오른쪽은 클라우드 대시보드의 Create file bucket 창이에요. Bucket name에 menu-images를 넣고 Public bucket 스위치를 켜요. 그 아래 Restrict file size는 4MB로, Restrict MIME types는 image/jpeg, image/png, image/webp로 정하고 Create를 눌러요. 여기에 맞지 않는 파일은 Storage가 거절해요. 공개 버킷에는 사진만 들어오게 해 두는 거예요.")

o = [sec("bucket2")] + head(P2, "receipts는 Public을 끄고 만들어요")
sh = Shot(96, 196, 1300, "studio-buckets", "127.0.0.1:58323/project/default/storage/files", (330, 236, 1000, 224), tid="b2-s")
o.append(sh.html())
x, y, w_, h_ = sh.rect((488, 416, 58, 22), 6)
o.append(box(1, x, y, w_, h_, SUPA, 4, 8))
x2, y2, w2, h2 = sh.rect((660, 298, 84, 150), 4)
o.append(box(2, x2, y2, w2, h2, ERRC, 4, 8))
th, hh, tc = psql(96, 196 + sh.h + 40, 1300, R["buckets"].split("\n(")[0], 22, "psql · storage.buckets")
o.append(th)
o.append(tag(1420, 500, "PUBLIC은 menu-images에만", SUPA, 1, 26))
o.append(tag(1420, 420, "정책은 아직 0개", ERRC, 2, 26))
o.append(note(1440, 580, 384, "영수증은 올린 손님만 봐야 해서 비공개예요. 비공개 버킷은 서명한 주소로 열어요(3파트).", SUB, 24, fade(3)))
W("bucket2", o, "같은 방법으로 receipts 버킷을 만들고, 이번에는 Public bucket을 끈 채로 둬요. 목록을 보면 menu-images에만 PUBLIC 표시가 붙어요. psql로 storage.buckets 표를 보면 public 칸이 t와 f로 나뉘어요. 두 버킷 모두 정책 칸이 0이에요. 정책이 없으면 무슨 일이 생기는지는 곧 봐요. 영수증은 올린 손님만 봐야 해서 비공개로 만들었고, 비공개 버킷의 파일은 3파트에서 시간이 정해진 주소로 열어요. 화면은 로컬 Studio예요." + LOCAL)

o = [sec("form")] + head(P2, "/admin 폼에 사진을 고르는 칸을 더해요")
ea = ed("s116", "components/MenuForm.tsx", left=96, top=196, w=1100, fs=27, a=36, b=43)
o.append(ea.html())
o.append(ea.lsp(1, 1, 4, BRW))
o.append(tag(1240, ea.cy(1), 'name="photo": 서버가 이 이름으로 꺼내요', BRW, 1, 26, w=584))
o.append(tag(1240, ea.cy(3), "accept: 고르는 창에서만 걸러요", GRAY, 2, 24))
sh = form_shot(96, 196 + ea.h + 40, 1728, "s116-admin-form", y0=180, h=80, tid="f-s")
o.append(sh.html())
o.append(spot(3, *sh.rect((442, 203, 210, 30), 10)))
o.append(spot_off(4))
o.append(why('type="file": 브라우저가 파일 고르는 버튼을 그려요.'))
W("form", o, "components/MenuForm.tsx의 가격 칸 다음에 input 하나를 더해요. type이 file이면 브라우저가 파일을 고르는 버튼을 그려요. 화면의 Choose File이 그 버튼이에요. 한국어 브라우저에서는 파일 선택으로 보여요. name은 photo예요. 서버의 Server Action이 formData.get(\"photo\")로 이 이름의 파일을 꺼내요. accept=\"image/*\"는 고르는 창에서 사진 파일만 보여 주는 설정이에요. 서버가 하는 검사가 아니라서, 다른 파일을 보내는 것까지 막지는 못해요. 그 일은 버킷에 정한 종류와 크기가 맡아요. Next.js 12강에서 만든 useActionState 폼 그대로라서, 버튼을 누르면 고른 파일이 이름, 가격과 함께 createMenu로 가요." + PRET + LOCAL)

o = [sec("upload")] + head(P2, "createMenu가 고른 사진을 menu-images에 올려요")
ea = ed("s116", "app/admin/actions.ts", left=96, top=196, w=1180, fs=23, a=45, b=62)
o.append(ea.html())
steps = [(2, 2, "사진을 골랐을 때만 올려요", BRW), (4, 1, "로그인 쿠키를 실은 supabase-js", AUTH), (6, 2, "이름: 올린 시각.확장자", DATA),
         (8, 3, "menu-images 버킷에 올려요", SUPA), (11, 3, "막히면 폼에 이유를 보여요", ERRC)]
for k, (i, n, t, c) in enumerate(steps):
    o.append(ea.lsp(k + 1, i, n, c))
    o.append(tag(1310, ea.cy(i) + (n - 1) * ea.fs * ea.lh / 2, t, c, k + 1, 26))
o.append(ea.lsp(6, 14, 2, GRAY))
o.append(tag(1310, ea.cy(14) + ea.fs * ea.lh / 2, "주소 만들기는 3파트에서", GRAY, 6, 24))
o.append(lspot_off(7))
o.append(why('.from("menu-images").upload(path, photo): 어느 버킷에 어떤 이름으로 둘지 정해요.'))
W("upload", o, "app/admin/actions.ts의 createMenu에 사진을 올리는 부분을 더해요. 먼저 formData에서 photo를 꺼내 정말 고른 파일인지 봐요. 사진을 안 골랐으면 이 부분을 건너뛰고 Next.js 19강처럼 기본 사진을 써요. createClient는 3강에서 만든 서버용 supabase-js예요. 로그인 쿠키를 실어서 요청해요. 파일 이름은 올린 시각과 원래 확장자로 코드가 정해요. supabase.storage.from(\"menu-images\").upload(path, photo)가 버킷에 파일을 올리는 줄이에요. 함수 맨 앞의 사장님 확인 줄은 3강에서 넣은 그대로 둬요. 올리기에 실패하면 error가 오고, 폼에 사진을 못 올렸어요와 이유를 보여 줘요. 마지막 두 줄은 올린 사진의 주소를 만드는 줄이라 3파트에서 봐요." + PRET)

o = [sec("nopol")] + head(P2, "정책이 없으면 로그인해도 올리기가 막혀요")
sh = form_shot(96, 196, 1728, "s116-nopolicy-login", tid="np-s")
o.append(sh.html())
o.append(msg_ring(sh, 1, 480))
o.append(shake(1, "np-s"))
wsh = Shot(96, 196 + sh.h + 60, 1060, "studio-new-bucket-menu-images", "", (424, 338, 552, 116), bar=False, tid="np-w", attrs=rise(2))
o.append(wsh.html())
o.append(tag(1200, 196 + sh.h + 60 + 40, "버킷을 만들 때 Studio가 보여 준 안내예요", GRAY, 2, 24, lead=False, w=624))
o.append(note(1200, 196 + sh.h + 120, 624, "공개 버킷도 올리기와 지우기에는 RLS 정책이 있어야 해요.", INK, 28, fade(2)))
o.append(caption(820, "Storage의 파일 하나는 storage.objects 표의 한 줄이고, 이 표에 RLS가 켜져 있어요.", 3, INK, 30))
W("nopol", o, "버킷만 만든 상태에서 a@example.com으로 로그인하고 바닐라 라떼와 사진을 골라 메뉴 추가를 눌렀어요. 사진을 못 올렸어요: new row violates row-level security policy가 나왔어요. 3강에서 본 RLS 문장이에요. Storage에 올린 파일 하나하나는 storage.objects라는 표의 한 줄이고, 이 표에 RLS가 켜져 있어요. 정책이 하나도 없으니 넣는 줄을 모두 막아요. 버킷을 만들 때 Studio도 공개 버킷은 읽기만 열려 있고, 올리기와 지우기에는 RLS 정책이 필요하다고 알려 줬어요. 사진에서 막혀서 메뉴 줄도 넣지 않고 돌아왔어요." + LOCAL)

o = [sec("policy")] + head(P2, "db/storage.sql의 첫 정책으로 로그인한 사람에게 올리기를 열어요")
pol = F("s116", "db/storage.sql")[2:6]
sh_, shh, sc = sql_box(96, 196, 1300, pol, 30, "SQL Editor · db/storage.sql")
o.append(sh_)
X0 = 96 + 28
o.append(underline(1, X0 + tw("on ", 30), X0 + tw("on storage.objects", 30), sc(2) + 22, SUPA, 5))
o.append(underline(2, X0 + tw("on storage.objects for ", 30), X0 + tw("on storage.objects for insert", 30), sc(2) + 22, BRW, 5))
o.append(underline(3, X0 + tw("on storage.objects for insert to ", 30), X0 + tw("on storage.objects for insert to authenticated", 30), sc(2) + 22, AUTH, 5))
o.append(underline(4, X0 + tw("with check (", 30), X0 + tw("with check (bucket_id = 'menu-images'", 30), sc(3) + 22, DATA, 5))
o.append(tag(1440, 300, "storage.objects 표에", SUPA, 1, 28, lead=False))
o.append(tag(1440, 360, "넣기(insert)를", BRW, 2, 28, lead=False))
o.append(tag(1440, 420, "로그인한 사람에게(손님도)", AUTH, 3, 28, lead=False))
o.append(tag(1440, 480, "menu-images일 때만", DATA, 4, 28, lead=False))
th, hh, tc = term(96, 196 + shh + 50, 1300, [("out", l) for l in R["storage-sql"].split("\n")], 24, "psql로 storage.sql 전체를 실행한 결과", attrs=rise(5))
o.append(th)
o.append(tag(1440, tc(1), "나머지 둘은 영수증 정책(3파트)", GRAY, 5, 24))
o.append(why("with check (…): 새로 넣는 줄이 이 조건에 맞을 때만 들어가요."))
W("policy", o, "db/storage.sql을 대시보드의 SQL Editor에 붙여 넣고 Run을 눌러요. 첫 정책은 storage.objects 표에 insert를, 로그인한 사람(authenticated)에게, bucket_id가 menu-images일 때만 허락해요. 로그인한 사람에는 손님도 들어가요. 그래서 3파트에서 사장님만 올리게 좁혀요. with check 괄호 안은 새로 들어가는 줄이 맞아야 하는 조건이에요. SQL Editor에는 Success. No rows returned가 나와요. 아래 터미널은 같은 파일을 psql로 실행한 결과예요. 파일에 정책이 셋 있어서 CREATE POLICY가 세 번 나와요. 나머지 둘은 영수증 버킷의 정책이라 3파트에서 봐요. menus나 orders 표에는 정책을 만들지 않았어요. 표는 서버가 pg로 쓰니까요. Storage는 supabase-js가 로그인 세션으로 요청하니 이 정책이 실제로 열고 막아요." + PRET)

o = [sec("ok")] + head(P2, "다시 올리면 메뉴가 추가되고 파일이 한 줄 생겨요")
sh = form_shot(96, 196, 1728, "s116-policy-login", tid="ok-s")
o.append(sh.html())
o.append(msg_ring(sh, 1, 230, BRW))
th, hh, tc = psql(96, 196 + sh.h + 60, 1260, R["s116-objects"].split("\n(")[0], 26, "psql · storage.objects", attrs=rise(2))
o.append(th)
xo = 96 + 24 + tw(" menu-images | " + PHOTO + " | ", 26)
o.append(underline(3, xo, xo + tw(A_ID, 26), tc(2) + 22, AUTH, 5))
o.append(arrow(1370, tc(2), 1420, tc(2), AUTH, 3, 4, 16))
o.append(chip(1436, tc(2) - 26, "a@example.com", AUTH, fade(3), 26))
o.append(tag(1436, tc(2) + 70, "올린 사람의 아이디(owner_id)", AUTH, 3, 24, lead=False))
o.append(caption(196 + sh.h + 60 + hh + 70, "파일 하나가 storage.objects 표의 한 줄이에요.", 2, SUPA, 32))
W("ok", o, "정책을 만든 뒤 같은 폼으로 다시 올렸어요. 이번에는 바닐라 라떼 메뉴를 추가했어요가 나왔어요. psql로 storage.objects 표를 보면 menu-images 버킷에 " + PHOTO + "이라는 줄이 하나 생겼어요. owner_id는 올린 사람 a@example.com의 아이디예요. supabase-js가 로그인 세션으로 요청해서 Storage가 누가 올렸는지 알아요. 이 이름이 어디서 왔고 메뉴 표에는 무엇이 들어갔는지 3파트에서 하나씩 봐요." + LOCAL)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("logout")] + head(P3, "손님이 Storage로 바로 사진을 보내면 어떻게 될까요?")
TRY = "node --env-file=.env.local try-upload.mjs vanilla.jpg"
DENY = "막혔어요: new row violates row-level security policy"
th, hh, tc = term(96, 190, 1240, [("cmd", TRY), ("err", DENY), ("cmd", TRY + " b@example.com ••••••"), ("ok", "올라갔어요: try-1797946315369.jpg")], 22, "터미널 · 정책은 to authenticated", attrs=rise(1))
o.append(th)
o.append(tag(1380, tc(1), "로그인하지 않으면 anon이라 막혀요", ERRC, 1, 24, lead=False, w=444))
o.append(tag(1380, tc(3), "손님 b는 authenticated라 올라가요", ERRC, 2, 26, lead=False, w=444))
NARROW = ['drop policy "로그인하면 메뉴 사진을 올려요" on storage.objects;', 'create policy "사장님만 메뉴 사진을 올려요"', "on storage.objects for insert to authenticated", "with check (", "  bucket_id = 'menu-images'", "  and (select auth.uid()) = '사장님 UID'", ");"]
y2 = 190 + hh + 32
sq, sqh, sqc = sql_box(96, y2, 1240, NARROW, 24, "SQL Editor · 첫 정책을 지우고 다시 만들어요", attrs=rise(3))
o.append(sq)
o.append(underline(3, 124 + tw("  and ", 24), 124 + tw("  and (select auth.uid()) = '사장님 UID'", 24), sqc(5) + 19, AUTH, 5))
o.append(tag(1380, sqc(5), "사장님 번호와 같을 때만 받아요", AUTH, 3, 26, lead=False, w=444))
th2, hh2, tc2 = term(96, y2 + sqh + 32, 1240, [("cmd", TRY + " b@example.com ••••••"), ("err", DENY)], 22, "터미널 · 정책을 좁힌 뒤", attrs=rise(4))
o.append(th2)
o.append(tag(1380, tc2(1), "이제 손님 b도 막혀요", BRW, 4, 26, lead=False, w=444))
W("logout", o, "화면을 막아도 Storage는 따로 막아야 해요. 3강에서 /admin은 사장님만 열게 했어요. 그런데 Storage는 주소가 따로 있어요. 요청에 쓰는 publishable 키도 브라우저에 실어도 되게 만든 키라서 비밀이 아니에요. 그래서 주소와 키를 아는 사람은 화면을 거치지 않고 바로 요청할 수 있어요. 짧은 스크립트로 해 보면 어떻게 될까요? 먼저 예측해 봐요. 로그인하지 않으면 anon 역할이라 막혀요. 그런데 손님 b로 로그인하면 올라가요. 정책의 to authenticated는 로그인한 사람 모두를 뜻해서, 방금 가입한 손님도 들어가요. 그래서 첫 정책을 지우고 조건을 하나 더해 다시 만들어요. auth.uid()는 지금 요청한 사람의 번호예요. 이 번호가 3강에서 ADMIN_USER_ID에 넣은 사장님 번호와 같을 때만 받아요. 다시 해 보면 손님 b도 막히고 사장님 a만 올려요. 스크립트와 SQL은 README 실습 4에 있어요. 출력은 같은 정책을 넣은 PostgreSQL과 Storage 응답을 흉내 낸 연습 서버에서 받았어요.")

o = [sec("path")] + head(P3, "파일 이름은 코드가 정해요: 올린 시각과 확장자")
ea = ed("s116", "app/admin/actions.ts", left=96, top=196, w=1180, fs=30, a=50, b=53)
o.append(ea.html())
o.append(ea.under(1, 1, "photo.name.split(\".\").pop()", DATA, 5))
o.append(ea.under(2, 2, "Date.now()", NXS, 5))
o.append(tag(1310, ea.cy(1), '"vanilla.jpg"에서 "jpg"', DATA, 1, 28))
o.append(tag(1310, ea.cy(2) + 10, "올릴 때마다 다른 숫자", NXS, 2, 28))
PY = 196 + ea.h + 70
th, hh, tc = psql(96, PY, 1196, R["s116-objects"].split("\n(")[0], 26, "psql · storage.objects", attrs=rise(3))
o.append(th)
nx = 96 + 24 + tw(" menu-images | ", 26)
o.append(box(3, nx - 8, tc(2) - 22, tw(PHOTO, 26) + 22, 44, NXS, 4, 8))
o.append(note(1310, PY + 20, 514, "1797311946943은 2026-12-15 05:19:06 UTC를 밀리초로 센 값이에요.", SUB, 26, fade(3)))
o.append(note(1310, PY + 200, 514, "사람이 고른 이름을 쓰지 않으니 한글 이름이나 같은 이름 문제가 없어요(5파트).", INK, 26, fade(4)))
o.append(why("Date.now(): 1970년 1월 1일부터 지금까지의 밀리초예요. 올릴 때마다 달라져요."))
W("path", o, "버킷 안에서 파일을 부르는 이름을 경로라고 해요. 이 코드는 고른 파일의 이름을 그대로 쓰지 않고 새로 지어요. photo.name을 점으로 나눠 마지막 조각, 확장자를 꺼내고, 앞에는 Date.now()를 붙여요. Date.now()는 1970년부터 지금까지 흐른 시간을 밀리초로 센 숫자라 올릴 때마다 달라요. 그래서 storage.objects에 1797311946943.jpg라는 이름이 생겼어요. 2026년 12월 15일 05시 19분 6초(UTC)예요. 사람이 고른 이름을 쓰면 생기는 문제는 5파트에서 실제로 봐요." + PRET + LOCAL)

o = [sec("puburl")] + head(P3, "getPublicUrl은 주소 글자만 만들어요")
ea = ed("s116", "app/admin/actions.ts", left=96, top=196, w=1180, fs=28, a=59, b=61)
o.append(ea.html())
o.append(ea.tint(1, 0, 2, SUPA))
o.append(p(f"position:absolute;left:96px;top:{196 + ea.h + 40}px;font-size:26px;font-weight:700;color:{SUB}", "image에 담긴 값"))
o.append(p(f"position:absolute;left:96px;top:{196 + ea.h + 84}px;width:1728px;font-family:{MONO};font-size:29px;line-height:1.5;color:{SUPA};word-break:break-all", e(PUB_URL), fade(1)))
cp = R["curl-public"].split("\n")
nf = R["getpublicurl-nofile"].split("\n")
rows = [("cmd", "curl … " + PHOTO), ("ok", cp[1]), ("dim", 'getPublicUrl("no-such-file.jpg")를 열면'), ("err", nf[1])]
th, hh, tc = term(96, 520, 1728, rows, 24, "터미널 · 로그인 없이 열기", attrs=rise(2))
o.append(th)
o.append(tag(96 + 24 + tw(cp[1], 24) + 30, tc(1), "공개 버킷이라 로그인 없이 200", BRW, 2, 26))
nx0 = 96 + 24 + tw(nf[1].split('"message"')[0], 24)
o.append(underline(3, nx0, nx0 + tw('"message":"Object not found"', 24), tc(3) + 18, ERRC))
o.append(caption(520 + hh + 60, "없는 파일 이름을 줘도 주소는 나와요. 요청을 보내지 않고 글자만 이어 붙여서예요.", 3, SUB, 28))
o.append(why("getPublicUrl(path).data.publicUrl: await가 없어요. 주소 글자만 돌려줘요."))
W("puburl", o, "올린 사진을 화면에 쓰려면 주소가 필요해요. getPublicUrl에 경로를 주면 공개 주소를 돌려줘요. 이 함수에는 await가 없어요. 서버에 묻지 않고 프로젝트 주소, storage/v1/object/public, 버킷 이름, 경로를 이어 붙인 글자예요. 그 주소를 로그인 없이 curl로 열면 200과 image/jpeg, 29594바이트가 와요. 공개 버킷이라 읽기는 정책 없이 열려 있어요. 일부러 없는 파일 이름 no-such-file.jpg로 주소를 만들어 열어 보면 주소는 나오지만 열 때 Object not found가 와요. 주소가 나왔다고 파일이 있는 건 아니에요." + PRET + LOCAL)

o = [sec("addmenu")] + head(P3, "사진 주소는 pg로 menus.image에 적어요")
ea = ed("s116", "data/menus.ts", left=96, top=196, w=1300, fs=24, a=42, b=53)
o.append(ea.html())
o.append(ea.lsp(1, 3, 1, DATA))
o.append(tag(1430, ea.cy(3), "안 넘기면 Next.js 19강의 기본 사진", GRAY, 1, 24))
o.append(ea.lsp(2, 6, 2, DATA))
o.append(tag(1430, ea.cy(6) + ea.fs * ea.lh / 2, "세 번째 칸에 주소", DATA, 2, 26))
o.append(lspot_off(3))
rows = R["s116-menus"].split("\n")
last = [l for l in rows if "storage" in l][0]
short = rows[:2] + [last]
th, hh, tc = psql(96, 196 + ea.h + 40, 1728, "\n".join(short), 20, "psql · menus 표 (6번 줄)", attrs=rise(3))
o.append(th)
o.append(tag(96, 196 + ea.h + 40 + hh + 44, "createMenu는 addMenu(이름, 가격, image)로 넘겨요. 표 쓰기는 늘 pg예요.", DATA, 3, 26, lead=False))
o.append(why("image = \"/images/new.jpg\": 값을 안 넘기면 이 기본값을 써요."))
W("addmenu", o, "주소를 표에 적는 건 supabase-js가 아니라 지금까지 쓰던 pg예요. data/menus.ts의 addMenu에 세 번째 매개변수 image를 더했어요. 기본값이 /images/new.jpg라서 사진을 안 고르면 Next.js 19강과 똑같이 동작해요. insert 문에도 image 칸과 $3을 더했어요. createMenu는 addMenu(result.data.name, result.data.price, image)로 넘겨요. psql로 보면 6번 줄의 image 칸에 Storage의 공개 주소가 들어 있어요. 5번은 3쪽에서 기본 사진으로 넣어 본 줄을 지워서 비었어요. 함수 이름과 Menu 타입은 그대로예요." + PRET + LOCAL)

o = [sec("remote")] + head(P3, "next/image는 next.config에 적은 주소의 사진만 그려요")
ea = ed("s116", "next.config.ts", left=96, top=196, w=1100, fs=24, a=14, b=27)
o.append(ea.html())
o.append(ea.lsp(1, 7, 4, SUPA))
o.append(tag(1230, ea.cy(8), "Storage 공개 버킷 주소 아래 모두", SUPA, 1, 26))
o.append(lspot_off(2))
sh = Shot(1230, 700, 594, "s116-err-host", "localhost:3116/menu", (0, 0, 1000, 300), tid="rm-s", attrs=rise(2))
o.append(sh.html())
o.append(tag(1230, 660, "이 줄을 빼면 /menu가 오류 화면이에요", ERRC, 2, 24, lead=False))
msg = R["s116-err-host"]
hv = hover(96, 196 + ea.h + 30, 1100, msg.replace(" on `next/image`", "\non `next/image`"), "next/image · 개발 서버 오류 메시지", 3, 20)
o.append(hv)
o.append(why("remotePatterns: 다른 서버의 사진은 허락한 주소만 최적화해 줘요."))
W("remote", o, "MenuCard는 next/image의 Image로 사진을 그려요. 다른 서버의 사진은 next.config.ts의 images.remotePatterns에 적은 주소만 받아요. 아무 주소나 받으면 남의 서버 사진을 대신 크기 줄이는 데 쓰일 수 있어서예요. 그래서 Supabase 프로젝트 주소 뒤의 storage/v1/object/public 아래를 모두 허락하는 줄을 더했어요. Next.js 9강에서 배운 NEXT_PUBLIC_SUPABASE_URL을 그대로 써요. 이 줄을 빼고 /menu를 열면 메뉴를 불러오지 못했어요 화면이 나오고, 개발 서버의 오류에 hostname is not configured under images in your next.config.js가 적혀 있어요. next.config.ts를 고치면 개발 서버가 스스로 다시 켜져요." + PRET + LOCAL)

o = [sec("menu")] + head(P3, "/menu에 새 메뉴의 사진이 나와요")
sh = Shot(96, 196, 1100, "s116-menu-new-card", "localhost:3116/menu", (0, 0, 1000, 520), tid="mn-s")
o.append(sh.html())
x, y, w_, h_ = sh.rect((57, 21, 448, 336), 4)
o.append(box(1, x - 8, y - 8, w_ + 16, h_ + 16, BRW, 5, 10))
cmp = Shot(1260, 196, 564, "s115-menu-new-card", "3강 · 같은 폼", (0, 0, 1000, 520), tid="mn-old", attrs=fade(2))
o.append(cmp.html())
o.append(tag(1260, 196 + cmp.h + 40, "사진을 고르기 전에는 new.jpg", GRAY, 2, 24, lead=False))
o.append(note(1260, 196 + cmp.h + 100, 564, "Next 서버가 menus.image에 적힌 Storage 주소에서 사진을 받아 크기를 줄여 줘요.", SUB, 26, fade(3)))
W("menu", o, "이제 /menu를 열면 바닐라 라떼 카드에 고른 사진이 나와요. 오른쪽 작은 화면은 3강에서 같은 폼으로 추가했을 때의 new.jpg예요. getMenus는 그대로 pg로 menus 표를 읽고, MenuCard는 image 칸의 주소를 next/image에 넘겨요. 사진 파일은 Next 서버가 Storage에서 받아 크기를 줄인 뒤 브라우저에 줘요. 그래서 어느 주소에서 받아도 되는지를 서버 설정인 next.config.ts에 적었어요. 새 사진만 깨져 보이면 로컬 Supabase를 쓰고 있는지 봐요. 로컬은 주소가 127.0.0.1이라서 Next 16이 사설 주소라며 거절해요. 클라우드 프로젝트의 주소는 공개 주소라 그런 일이 없어요. 이 화면은 로컬에서 찍어서, 찍는 동안만 next.config.ts에 images.dangerouslyAllowLocalIP: true를 더했다가 되돌렸어요." + LOCAL)

o = [sec("rpol")] + head(P3, "receipts는 첫 폴더가 내 아이디일 때만 허락해요")
pol = F("s116", "db/storage.sql")[7:20]
sh_, shh, sc = sql_box(96, 196, 1180, pol, 23, "SQL Editor · db/storage.sql")
o.append(sh_)
X0 = 96 + 28
for k, i in enumerate((5, 11)):
    o.append(tint(k + 1, X0 - 6, sc(i) - 18, tw(pol[i], 23) + 12, 36, AUTH, 0.18))
o.append(tag(1310, sc(2), "insert: 올리기", BRW, 1, 26))
o.append(tag(1310, sc(8), "select: 목록 보기와 주소 만들기", NXS, 2, 26, w=500))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{196 + shh + 40}px;width:1728px;height:120px">')
parts = [("receipts", SUPA, "버킷"), (A_ID, AUTH, "foldername(name)[1]"), (REC_FILE, DATA, "파일")]
xx = 0
for t, c, lab in parts:
    wd = tw(t, 26) + 56
    o.append(chip(xx, 20, e(t), c, "", 26))
    o.append(p(f"position:absolute;left:{xx}px;top:84px;font-size:22px;font-weight:700;color:{c};white-space:nowrap", e(lab)))
    xx += wd + 50
    if t != REC_FILE:
        o.append(p(f"position:absolute;left:{xx - 42}px;top:22px;font-family:{MONO};font-size:34px;color:{GRAY}", "/"))
o.append('</div>')
o.append(why("(select auth.uid())::text: 요청한 사람의 아이디를 글자로 바꿔 폴더 이름과 비교해요."))
W("rpol", o, "db/storage.sql의 나머지 두 정책이에요. receipts 버킷에 올리기(insert)와 보기(select)를 로그인한 사람에게 열되, 경로의 첫 폴더 이름이 내 아이디일 때만이에요. storage.foldername(name)은 경로를 폴더 이름의 배열로 나눠요. [1]은 그 첫 칸이에요. PostgreSQL 배열은 1부터 세요. auth.uid()는 요청한 사람의 아이디예요. 그래서 a@example.com은 c9c2b1e7로 시작하는 폴더에만 올리고 볼 수 있어요. 목록을 읽거나 서명한 주소를 만들 때도 select 정책을 거쳐요." + PRET + LOCAL)

o = [sec("rup")] + head(P3, "uploadReceipt는 로그인한 아이디로 폴더 이름을 만들어요")
ea = ed("s116", "app/my-orders/actions.ts", left=96, top=196, w=1240, fs=21, a=5, b=27)
o.append(ea.html())
o.append(ea.lsp(1, 2, 4, AUTH))
o.append(tag(1370, ea.cy(3), "아이디는 폼이 아니라 getClaims에서", AUTH, 1, 26, w=454))
o.append(ea.lsp(2, 14, 1, DATA))
o.append(tag(1370, ea.cy(14), "내 아이디/올린 시각.확장자", DATA, 2, 26))
o.append(ea.lsp(3, 16, 1, SUPA))
o.append(tag(1370, ea.cy(16), "receipts 버킷에", SUPA, 3, 26))
o.append(ea.lsp(4, 20, 1, NXS))
o.append(tag(1370, ea.cy(20), "/my-orders를 다시 그려요", NXS, 4, 26))
o.append(lspot_off(5))
W("rup", o, "영수증을 올리는 Server Action은 app/my-orders/actions.ts의 uploadReceipt예요. 3강처럼 getClaims로 로그인한 사람의 아이디 sub를 꺼내요. 폼에서 아이디를 받지 않는 게 중요해요. 폼 값은 누구나 바꿔 보낼 수 있으니까요. 경로는 아이디 폴더 아래에 올린 시각과 확장자로 지어요. supabase.storage.from(\"receipts\").upload(path, file)로 올리고, 성공하면 revalidatePath로 /my-orders를 다시 그려요. Next.js 12강의 useActionState를 쓰는 ReceiptForm이 이 함수를 불러요." + PRET)

o = [sec("rshot")] + head(P3, "/my-orders에서 영수증을 올리면 내 폴더에 들어가요")
sh = Shot(96, 196, 1240, "s116-receipt-a", "localhost:3116/my-orders", (0, 0, 1000, 400), tid="rs-s")
o.append(sh.html())
x, y, w_, h_ = sh.rect((360, 280, 180, 42), 6)
o.append(spot(1, x, y, w_, h_))
o.append(spot_off(2))
x, y, w_, h_ = sh.rect((32, 346, 280, 30), 2)
o.append(box(2, x, y, w_, h_, BRW, 4, 8))
LY = y + h_ / 2
th, hh, tc = psql(96, 196 + sh.h + 40, 1240, R["receipts-objects"].split("\n(")[0], 22, "psql · storage.objects", attrs=rise(3))
o.append(th)
o.append(underline(4, 96 + 24 + tw(" receipts  | ", 22), 96 + 24 + tw(" receipts  | " + A_ID, 22), tc(2) + 18, AUTH, 5))
o.append(tag(1380, 260, "올린 사람: a@example.com", AUTH, 1, 26, lead=False, w=444))
o.append(tag(1380, LY, "링크 글자는 파일 이름, 옆에 60초 안내", BRW, 2, 24, lead=False, w=444))
o.append(tag(1380, tc(2), "첫 폴더가 a의 아이디", AUTH, 4, 26, lead=False))
W("rshot", o, "a@example.com으로 로그인해서 /my-orders를 열면 영수증 칸이 생겼어요. 영수증 사진을 골라 영수증 올리기를 누르면 아래에 링크가 하나 생겨요. 링크 글자는 파일 이름이고, 옆에 60초 동안 열려요라고 적혀 있어요. psql로 보면 receipts 버킷에 a의 아이디 폴더 아래 파일이 생겼어요. 영수증 사진은 테스트용으로 브라우저에서 그린 그림이에요. 주문은 비어 있지만 영수증 칸은 주문과 따로 동작해요." + LOCAL)

o = [sec("signed")] + head(P3, "createSignedUrl(경로, 60)은 60초짜리 주소를 만들어요")
ea = ed("s116", "app/my-orders/Receipts.tsx", left=96, top=196, w=1180, fs=22, a=3, b=14)
o.append(ea.html())
o.append(ea.lsp(1, 1, 1, SUPA))
o.append(tag(1310, ea.cy(1), "내 폴더의 파일 목록", SUPA, 1, 26))
o.append(ea.lsp(2, 6, 3, AUTH))
o.append(tag(1310, ea.cy(8), "60초 동안 열리는 주소", AUTH, 2, 26))
o.append(lspot_off(3))
pl = [("out", R["signed-url"].replace("http://", "")[:70] + "…"), ("dim", "token 안의 내용"),
      ("out", f'url: "{TP["url"][:36]}…", scope: "{TP["scope"]}"'), ("ok", f'iat: {TP["iat"]}'), ("ok", f'exp: {TP["exp"]}')]
th, hh, tc = term(96, 196 + ea.h + 30, 1180, pl, 22, "signedUrl과 token 안의 내용", attrs=rise(3))
o.append(th)
o.append(link(4, 96 + 24 + tw(pl[4][1], 22) + 20, tc(4), 1300, tc(4), AUTH))
o.append(p(f"position:absolute;left:1310px;top:{tc(4) - 22:.0f}px;font-size:28px;font-weight:700;color:{AUTH};white-space:nowrap", "exp - iat = " + str(TP["exp"] - TP["iat"]) + "초", fade(4)))
o.append(why("token: 서명한 허가증이에요. 이 경로를 언제까지 내려받을 수 있는지 적혀 있어요."))
W("signed", o, "Receipts 컴포넌트는 서버 컴포넌트예요. list(userId)로 내 폴더의 파일 목록을 읽고, 파일마다 createSignedUrl(경로, 60)으로 주소를 만들어요. 비공개 버킷이라 getPublicUrl 주소로는 열리지 않아요. 서명한 주소는 끝에 token이 붙어요. token 가운데 부분을 풀어 보면 url, scope, iat, exp가 들어 있어요. iat는 만든 시각, exp는 끝나는 시각이고 차이가 60초예요. 만들 때 정책을 거치니, 주소를 받은 뒤에는 로그인 없이도 60초 동안 열려요. 덱에서는 token을 앞 글자만 남기고 가렸어요." + PRET + LOCAL)

o = [sec("expire")] + head(P3, "60초 안에는 열리고, 지나면 같은 주소가 닫혀요")
AX0, AX1, AY = 160, 1760, 520
T1 = 100
def tx(t):
    return AX0 + (AX1 - AX0) * t / T1
o.append(arrow(AX0, AY, AX1 + 40, AY, GRAY, None, 4, 18))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{AX0}px;top:{AY - 14}px;width:{tx(60) - AX0:.0f}px;height:28px;border-radius:8px;background:rgba(15,124,134,.22)"></div>')
for t, lab in ((0, "만든 시각 iat"), (60, "exp")):
    o.append(f'<div style="position:absolute;left:{tx(t) - 3:.0f}px;top:{AY - 40}px;width:6px;height:80px;background:{AUTH}"></div>')
    o.append(label(tx(t), AY + 70, lab, AUTH, None, 24, False))
o.append(label(tx(30), AY - 50, "60초 동안 열려요", AUTH, 1, 26, False))
t200, t400, trl = ST["signed-200"], ST["signed-expired"], ST["signed-reload"]
ok_sh = Shot(int(tx(t200)) - 60, 196, 420, "s116-signed-open", "…/sign/receipts/…", (230, 0, 500, 200), tid="ex-ok", attrs=rise(2))
o.append(ok_sh.html())
o.append(arrow(tx(t200), 196 + ok_sh.h + 6, tx(t200), AY - 18, BRW, 2, 4, 16))
o.append(label(tx(t200), AY + 120, f"+{t200}초 · " + R["signed-200"], BRW, 2, 24))
bad = Shot(int(tx(t400)) - 560, 640, 760, "s116-signed-expired", SIGNED_MID, (0, 0, 1000, 60), tid="ex-bad", attrs=rise(3))
o.append(bad.html())
o.append(arrow(tx(t400), AY + 18, tx(t400), 634, ERRC, 3, 4, 16))
o.append(label(tx(t400), 640 + bad.h + 40, f"+{t400}초 · HTTP 400", ERRC, 3, 24))
o.append(shake(3, "ex-bad"))
o.append(label(tx(trl) - 30, AY - 50, f"+{trl}초 · 새로고침", NXS, 4, 22, False))
o.append(caption(900, "/my-orders를 새로고침하면 새 주소를 만들어서 다시 열려요(" + R["signed-reload"] + ").", 4, SUB, 28))
W("expire", o, "실제로 시간을 재 봤어요. 주소를 만든 뒤 8초에 열었더니 200, image/png, 22897바이트가 와서 영수증이 보였어요. 85초에 같은 주소를 다시 열었더니 HTTP 400과 InvalidJWT, exp claim timestamp check failed가 왔어요. token의 exp가 지나서 Storage가 허가증을 받지 않은 거예요. /my-orders를 새로고침하면 Receipts가 서버에서 다시 실행되면서 새 주소를 만들고, 그 주소는 다시 200으로 열려요. 링크를 복사해 다른 사람에게 보내도 60초 뒤에는 쓸 수 없어요. 시각은 token의 iat부터 센 초예요." + LOCAL)

o = [sec("other")] + head(P3, "b 계정은 a의 영수증을 못 열어요")
sh = Shot(96, 196, 900, "s116-receipt-b", "localhost:3116/my-orders", (0, 0, 1000, 380), tid="ot-s")
o.append(sh.html())
x, y, w_, h_ = sh.rect((708, 12, 270, 40), 4)
o.append(box(1, x, y, w_, h_, AUTH, 4, 8))
o.append(tag(96, 196 + sh.h + 40, "b로 로그인하면 영수증 목록이 비어 있어요", AUTH, 1, 26, lead=False))
bl = R["b-try"].split("\n")
rows = [("dim", "b로 로그인해서 a의 경로 " + A_ID[:8] + "…/" + REC_FILE + "에")]
for l in bl:
    rows.append(("err" if ("error" in l or "400" in l) else "out", l.replace('{"statusCode":"404","error":"Bucket not found","message":"Bucket not found","code":"NoSuchBucket"}', "Bucket not found")))
th, hh, tc = term(1040, 196, 784, rows, 21, "node · 확인용 스크립트", attrs=rise(2))
o.append(th)
o.append(tag(1040, 196 + hh + 50, "select 정책: 서명 주소도 목록도 안 돼요", ERRC, 3, 24, lead=False, w=784))
o.append(tag(1040, 196 + hh + 110, "insert 정책: a의 폴더에 올리기도 막혀요", ERRC, 4, 24, lead=False, w=784))
o.append(tag(1040, 196 + hh + 170, "비공개 버킷: 공개 주소로는 열리지 않아요", ERRC, 5, 24, lead=False, w=784))
W("other", o, "b@example.com으로 로그인해서 /my-orders를 열면 영수증 목록이 비어 있어요. Receipts가 b의 아이디 폴더를 읽으니까요. 그럼 b가 a의 경로를 알아내서 직접 요청하면 어떨까요? 확인용 스크립트로 b로 로그인해서 a의 경로에 네 가지를 해 봤어요. createSignedUrl은 Object not found, list는 빈 배열, a의 폴더에 올리기는 RLS 문장으로 막혔어요. 비공개 버킷이라 getPublicUrl 주소를 열면 400이에요. 정책의 첫 폴더 조건이 b의 아이디와 맞지 않아서예요. 이 스크립트는 앱 코드가 아니라 정책을 확인하려고 만든 것이에요." + LOCAL)

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "공개 버킷과 비공개 버킷은 읽는 방법이 달라요")
rows = [["누가 읽어요", "주소를 아는 누구나", "정책이 허락한 사람"],
        ["주소 만들기", M("getPublicUrl(path)"), M("createSignedUrl(path, 60)")],
        ["주소 모양", M("…/object/public/…"), M("…/object/sign/…?token=…")],
        ["주소의 수명", "늘 같아요(표에 적어 둬요)", "60초 뒤 닫혀요(그때마다 만들어요)"],
        ["올리기", "insert 정책 (사장님만)", "insert 정책 (내 폴더만)"],
        ["이 앱에서", "menu-images · 메뉴 사진", "receipts · 영수증"]]
o.append(grid(96, 200, ["", "공개 (Public)", "비공개"], rows, [330, 699, 699], 26, 92, attrs=STAGGER(1)))
o.append(caption(890, "손님 누구나 볼 파일은 공개, 올린 사람만 볼 파일은 비공개예요.", 2, INK, 30))
W("cmp1", o, "두 버킷을 나란히 놓았어요. 공개 버킷은 주소만 알면 누구나 읽어요. 주소는 getPublicUrl로 만들고 늘 같으니 menus 표에 적어 둬요. 비공개 버킷은 select 정책이 허락한 사람만 읽고, createSignedUrl로 만든 주소는 60초 뒤 닫혀요. 그래서 표에 적지 않고 화면을 그릴 때마다 만들어요. 올리기는 둘 다 insert 정책이 필요해요. 무엇을 공개로 둘지는 그 파일이 남에게 보여도 되는지로 정해요.")

o = [sec("cmp2")] + head(P4, "표는 서버 코드가 지키고, 파일은 Storage 정책이 지켜요")
L, Rx, CW = 96, 980, 844
o.append(nbox(L, 200, CW, 110, "표 · pg", DATA, "lib/db.ts · DATABASE_URL", 1, fs=36))
o.append(nbox(Rx, 200, CW, 110, "파일 · supabase-js", SUPA, "storage.from(…)", 1, fs=36))
lrows = ["postgres 역할로 접속해서 RLS를 건너뛰어요", "그래서 서버 코드가 확인해요: where user_id = $1", "$1은 폼이 아니라 getClaims의 sub", "표에는 RLS만 켜고 정책은 없어요"]
rrows = ["로그인 세션을 실어 요청해요", "storage.objects 정책이 실제로 열고 막아요", "손님의 메뉴 사진, 남의 영수증 폴더는 막혀요", "db/storage.sql에 정책 셋"]
for k, (a_, b_) in enumerate(zip(lrows, rrows)):
    yy = 350 + k * 84
    o.append(p(f"position:absolute;left:{L}px;top:{yy}px;width:{CW}px;font-size:28px;line-height:1.4;color:{INK};border-bottom:2px solid {LINE};padding-bottom:16px;word-break:keep-all", e(a_), rise(2 + k)))
    o.append(p(f"position:absolute;left:{Rx}px;top:{yy}px;width:{CW}px;font-size:28px;line-height:1.4;color:{INK};border-bottom:2px solid {LINE};padding-bottom:16px;word-break:keep-all", e(b_), rise(2 + k)))
cl = R["dataapi-menus"].split("\n")
th, hh, tc = term(L, 710, CW, [("cmd", 'curl "…/rest/v1/menus" -H "apikey: …"'), ("out", cl[1])], 22, "publishable 키로 menus 표 읽기", attrs=rise(6))
o.append(th)
o.append(tag(L + 24 + 60, tc(1), "정책이 없어서 빈 배열", DATA, 6, 24))
th2, hh2, tc2 = term(Rx, 710, CW, [("dim", "로그아웃 상태로 menu-images에 upload"), ("err", "new row violates row-level security policy")], 22, "같은 키로 Storage에 올리기", attrs=rise(6))
o.append(th2)
W("cmp2", o, "두 길을 나란히 봐요. 표는 lib/db.ts의 pg가 DATABASE_URL로 postgres 역할로 접속해요. 이 역할은 RLS를 건너뛰니, 내 주문만 읽는 것 같은 권한은 서버 코드가 where user_id = $1로 확인해요. $1은 폼 값이 아니라 getClaims의 sub예요. 표에는 RLS만 켜고 정책을 만들지 않아서, 공개해도 되는 publishable 키로 Data API를 불러도 빈 배열만 와요. 파일은 supabase-js가 로그인 세션을 실어 Storage에 요청해요. 이때는 storage.objects의 정책이 실제로 열고 막아요. 표 쓰기는 pg, 파일은 supabase-js. 3강과 4강에서 supabase-js를 쓰는 곳은 Auth와 Storage뿐이에요." + LOCAL)

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "고른 파일 이름을 그대로 쓰면 한글 이름이 막혀요")
ea = ed("detour", "app/admin/actions.ts", left=96, top=196, w=1000, fs=26, a=50, b=52, path="next-cafe › app › admin › actions.ts (잠깐 바꿔 본 코드)")
o.append(ea.html())
o.append(ea.tint(1, 0, 2, ERRC))
sh = form_shot(96, 500, 1728, "s116-err-invalidkey", tid="e1-s")
o.append(sh.html())
o.append(msg_ring(sh, 2, 330))
kt = R["key-test"].split("\n")
rows = [("dim", "로그인한 a로 이름만 바꿔 올려 봤어요")] + [("err" if "error" in l else "ok", l) for l in kt]
th, hh, tc = term(1140, 196, 684, rows, 20, "node · 이름 실험", attrs=rise(3))
o.append(th)
o.append(tag(1140, 196 + hh + 34, "빈칸만 있는 이름은 괜찮고, 한글이 막혀요", ERRC, 3, 24, lead=False, w=684))
o.append(note(96, 500 + sh.h + 40, 1728, "고치기: 이름은 코드가 지어요. Date.now()와 확장자(2파트 코드)", INK, 28, fade(4)))
o.append(why("photo.name: 손님 컴퓨터에 있던 파일 이름 그대로예요. 한글이 섞일 수 있어요."))
W("er1", o, "고른 파일 이름을 경로로 그대로 쓰면 어떨까요? createMenu의 이름 짓는 두 줄을 const path = photo.name으로 잠깐 바꿔서 라떼 사진.jpg를 올렸더니 Invalid key: 라떼 사진.jpg가 나왔어요. 원인이 빈칸인지 한글인지 확인용 스크립트로 나눠 봤어요. my photo.jpg는 올라가고, 라떼.jpg는 Invalid key예요. 빈칸이 아니라 한글이 문제예요. 사장님이 휴대폰에서 고른 사진 이름은 대부분 한글이나 알 수 없는 글자예요. 그래서 2파트 코드처럼 이름은 코드가 지어요. 실험한 코드는 되돌렸어요." + LOCAL)

o = [sec("er2")] + head(P5, "같은 이름으로 다시 올리면 already exists예요")
a = form_shot(96, 196, 1728, "s116-name-first", tid="e2-a")
o.append(a.html())
o.append(msg_ring(a, 1, 290, BRW))
o.append(tag(96, 196 + a.h + 36, "vanilla.jpg로 처음 올리면 성공", BRW, 1, 26, lead=False))
b = form_shot(96, 196 + a.h + 90, 1728, "s116-err-exists", tid="e2-b", attrs=rise(2))
o.append(b.html())
o.append(msg_ring(b, 2, 380))
o.append(shake(2, "e2-b"))
o.append(tag(96, 196 + a.h + 90 + b.h + 36, "다른 메뉴에 같은 사진 파일을 고르면 막혀요", ERRC, 2, 26, lead=False))
o.append(note(1180, 196 + a.h + 90 + b.h + 16, 644, "upload는 기본으로 덮어쓰지 않아요. 이름을 늘 새로 지으면 생기지 않아요.", INK, 26, fade(3)))
W("er2", o, "고른 이름을 그대로 쓰는 코드에서 하나 더 봤어요. vanilla.jpg로 바닐라 라떼 큰 잔을 추가하면 성공해요. 다른 메뉴를 추가하면서 같은 vanilla.jpg를 고르면 The resource already exists가 나와요. upload는 같은 경로에 파일이 있으면 기본으로 덮어쓰지 않아요. 덮어쓰면 앞 메뉴의 사진까지 바뀌니 다행이에요. 이름을 올린 시각으로 지으면 같은 사진을 두 번 골라도 다른 이름이 돼서 이 오류가 나지 않아요." + LOCAL)

o = [sec("er3")] + head(P5, "확장자가 없는 한글 이름은 지금 코드에서도 막혀요")
sh = form_shot(96, 196, 1728, "s116-noext", tid="e3-s")
o.append(sh.html())
o.append(msg_ring(sh, 1, 420))
ea = ed("s116", "app/admin/actions.ts", left=96, top=196 + sh.h + 50, w=1180, fs=28, a=51, b=53)
o.append(ea.html())
o.append(ea.boxw(2, 0, 'photo.name.split(".").pop()', ERRC))
o.append(tag(1310, ea.cy(0), '"바닐라"에는 점이 없어서 이름 전체', ERRC, 2, 24, w=514))
o.append(tag(1310, ea.cy(1) + 40, "경로: 1797312109079.바닐라", ERRC, 3, 24, lead=False, mono=True))
o.append(caption(890, "사진 파일에는 보통 확장자가 있어요. 이런 이름을 보면 파일 이름에 .jpg를 붙여 다시 골라요.", 4, SUB, 26))
W("er3", o, "2파트의 코드로도 막히는 이름이 있어요. 확장자 없이 바닐라라는 이름의 사진 파일을 골랐더니 Invalid key: 1797312109079.바닐라가 나왔어요. split(\".\").pop()은 점으로 나눈 마지막 조각을 꺼내는데, 점이 없으면 이름 전체가 확장자 자리에 들어가요. 그 이름이 한글이라 막혀요. 휴대폰과 컴퓨터의 사진은 보통 .jpg나 .png가 붙어 있어서 흔하지 않아요. 만나면 파일 이름에 확장자를 붙여 다시 골라요. 강의 코드는 바꾸지 않았어요." + PRET + LOCAL)

o = [sec("er4")] + head(P5, "1MB보다 큰 사진은 Server Action이 받지 않아요")
ov = Shot(96, 196, 1000, "s116-err-1mb", ADMIN, (0, 40, 1000, 520), tid="e4-s")
o.append(ov.html())
x, y, w_, h_ = ov.rect((40, 171, 196, 24), 6)
o.append(box(1, x, y, w_, h_, ERRC, 4, 6))
dl = R["dev-1mb"].split("\n")
rows = [("err", dl[0]), ("out", dl[1][:50] + "…"), ("out", "  statusCode: 413,"), ("err", R["dev-1mb-post"].split(" in ")[0])]
th, hh, tc = term(1140, 196, 684, rows, 19, "터미널 · npm run dev", attrs=rise(2))
o.append(th)
os_ = R["objects-size"].split("\n")
o.append(note(1140, 196 + hh + 40, 684, "고른 사진: phone-photo.jpg, 1869264바이트(약 1.8MB)", INK, 26, fade(3)))
o.append(note(1140, 196 + hh + 130, 684, "Server Action으로 보내는 폼은 기본 1MB까지 받아요. 사진은 Storage에 닿지도 못했어요.", SUB, 24, fade(3)))
W("er4", o, "휴대폰 사진 크기인 4032×3024, 1.8MB 사진을 골라 메뉴 추가를 눌렀어요. 개발 화면에 Runtime Error, Body exceeded 1 MB limit가 떴고, 터미널에는 statusCode 413과 POST /admin 500이 남았어요. Server Action으로 보내는 폼 데이터는 기본으로 1MB까지만 받아요. 파일이 서버에 도착하기 전에 막혔으니 Storage에는 아무것도 올라가지 않았어요. 메시지 아래 주소가 고치는 법인 bodySizeLimit 설명이에요. 이 화면만 Next 개발 표시를 가리지 않고 찍었어요." + LOCAL)

o = [sec("er5")] + head(P5, "bodySizeLimit을 늘리면 큰 사진도 올라가요")
ea = ed("detour", "next.config.ts", left=96, top=196, w=900, fs=24, a=3, b=11)
o.append(ea.html())
o.append(ea.lsp(1, 2, 5, NXS))
o.append(lspot_off(2))
rl = R["dev-config-restart"].split("\n")
k = next(i for i, l in enumerate(rl) if l.startswith("⚠"))
rows = [("warn", rl[k][:58] + "…")] + [("out", l) for l in rl[k + 1:k + 2]] + [("ok", l) for l in rl if l.startswith("✓ Ready")] + [("out", l) for l in rl[-2:]]
th, hh, tc = term(1040, 196, 784, rows, 20, "터미널 · 저장하면 다시 켜져요", attrs=rise(2))
o.append(th)
sh = form_shot(96, 196 + max(ea.h, hh) + 40, 1400, "s116-1mb-fixed", tid="e5-s", attrs=rise(3))
o.append(sh.html())
o.append(msg_ring(sh, 3, 230, BRW))
o.append(tag(96, 196 + max(ea.h, hh) + 40 + sh.h + 30, "같은 1.8MB 사진으로 딸기 라떼를 추가했어요 · storage.objects size 1869264", BRW, 4, 24, lead=False))
o.append(why('bodySizeLimit: "4mb": Server Action이 받는 폼 크기의 한도를 4MB로 올려요. Vercel 함수는 기본 4.5MB까지만 받아요.'))
W("er5", o, "next.config.ts에 experimental.serverActions.bodySizeLimit을 \"4mb\"로 더했어요. 저장하면 개발 서버가 설정이 바뀐 걸 알고 스스로 다시 켜지고, Experiments에 serverActions가 보여요. 같은 1.8MB 사진으로 딸기 라떼를 추가하니 성공했고, storage.objects에 1869264바이트 파일이 생겼어요. 4mb보다 크게 잡지는 않아요. Vercel 함수는 요청 하나를 기본 4.5MB까지만 받아서, 내 컴퓨터에서는 되던 큰 사진이 배포한 곳에서 막혀요. 한도를 올리기 전에 사진부터 줄여요. 이 설정은 강의 코드에 넣지 않고 실험만 했어요. 실험할 때의 next.config.ts에는 로컬 캡처용 dangerouslyAllowLocalIP도 들어 있었어요." + PRET + LOCAL)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "사장님: 새 메뉴를 사진과 함께 올려요")
shots = [("s116-admin-filled", "1. 이름, 가격, 사진 고르기", NXS), ("s116-policy-login", "2. 메뉴 추가", BRW)]
for k, (s_, t, c) in enumerate(shots):
    sh = form_shot(96, 220 + k * 250, 1000, s_, tid=f"r1-{k}", attrs=rise(k + 1), h=80 if k == 0 else 110)
    o.append(sh.html())
    o.append(p(f"position:absolute;left:96px;top:{220 + k * 250 - 2 - 36}px;font-size:26px;font-weight:700;color:{c}", e(t), fade(k + 1)))
card = Shot(1160, 220, 664, "s116-menu-new-card", "localhost:3116/menu", (0, 0, 1000, 520), tid="r1-c", attrs=rise(3))
o.append(card.html())
o.append(p(f"position:absolute;left:1160px;top:182px;font-size:26px;font-weight:700;color:{BRW}", "3. /menu에 바로 보여요", fade(3)))
o.append(note(96, 720, 1728, "배포도 개발자도 없이 사진이 바뀌어요. 13쪽에서 정책을 좁혀서 Storage는 사장님 계정의 사진만 받아요.", INK, 28, fade(4)))
W("rt1", o, "1파트의 문제를 다시 풀어요. 사장님이 로그인하고 /admin에서 이름, 가격을 적고 사진을 골라 메뉴 추가를 눌러요. 서버는 사진을 menu-images에 올리고, 공개 주소를 pg로 menus 표에 적어요. 손님이 /menu를 열면 그 사진이 바로 보여요. public 폴더처럼 서버를 다시 켜거나 배포할 필요가 없어요. 손님 계정은 /admin을 열 수 없고, Storage로 바로 보내도 사장님 번호가 아니라서 정책이 받지 않아요. 로그인했는지만 보는 정책이면 손님 사진도 올라가니 13쪽의 조건을 빠뜨리지 않아요." + LOCAL)

o = [sec("rt2")] + head(P6, "손님: 영수증을 올리고 1분 안에 열어요")
s1 = Shot(96, 220, 860, "s116-receipt-a", "localhost:3116/my-orders", (0, 220, 1000, 160), tid="r2-a", attrs=rise(1))
o.append(s1.html())
o.append(p(f"position:absolute;left:96px;top:180px;font-size:26px;font-weight:700;color:{AUTH}", "1. 영수증 올리기, 링크가 생겨요", fade(1)))
s2 = Shot(1000, 220, 380, "s116-signed-open", "…/sign/receipts/…", (230, 0, 500, 520), tid="r2-b", attrs=rise(2))
o.append(s2.html())
o.append(p(f"position:absolute;left:1000px;top:180px;font-size:26px;font-weight:700;color:{BRW}", f"2. {ST['signed-200']}초 뒤 열기", fade(2)))
s3 = Shot(1420, 220, 404, "s116-signed-expired", "…/sign/receipts/…", (0, 0, 560, 80), tid="r2-c", attrs=rise(3))
o.append(s3.html())
o.append(p(f"position:absolute;left:1420px;top:180px;font-size:26px;font-weight:700;color:{ERRC}", f"3. {ST['signed-expired']}초 뒤 같은 주소", fade(3)))
s4 = Shot(96, 220 + s1.h + 110, 860, "s116-receipt-a-reload", "localhost:3116/my-orders", (0, 220, 1000, 160), tid="r2-d", attrs=rise(4))
o.append(s4.html())
o.append(p(f"position:absolute;left:96px;top:{220 + s1.h + 70}px;font-size:26px;font-weight:700;color:{NXS}", "4. 새로고침하면 새 주소, 다시 열려요", fade(4)))
o.append(note(1420, 400, 404, "닫힌 주소는 다시 열 수 없어요. 페이지에서 링크를 새로 받아요.", SUB, 24, fade(3)))
W("rt2", o, "손님 쪽 흐름이에요. /my-orders에서 영수증을 올리면 링크가 생겨요. 링크를 누르면 60초 안에는 영수증이 열려요. 페이지를 띄워 둔 채 1분이 지나 같은 링크를 누르면 InvalidJWT로 닫혀 있어요. 그럴 때는 /my-orders를 새로고침해요. 서버가 새 서명 주소를 만들어서 다시 열려요. 다른 손님은 이 파일의 목록도 주소도 받을 수 없어요." + LOCAL)

o = [sec("rt3")] + head(P6, "클라우드 프로젝트에서 달라지는 것")
rows = [["주소", M("127.0.0.1:58321"), M("<프로젝트>.supabase.co")],
        ["버킷 만들기", "로컬 Studio", "대시보드 Storage › New bucket"],
        ["정책 실행", "psql로 db/storage.sql", "SQL Editor에 붙여 넣고 Run"],
        ["next/image", "캡처 때만 dangerouslyAllowLocalIP", "설정 없이 remotePatterns만"],
        ["배포", "-", "Vercel에 NEXT_PUBLIC_SUPABASE_URL, 없으면 빌드가 멈춰요"]]
o.append(grid(96, 200, ["", "이 덱의 출력(로컬)", "수업(클라우드)"], rows, [300, 640, 788], 25, 76, attrs=STAGGER(1)))
o.append(Shot(1040, 720, 784, "dash-buckets", "supabase.com/dashboard/project/…/storage/files", (445, 293, 610, 104), tid="r3-c", dpr=1).html())
o.append(note(1040, 935, 784, "강사 계정의 연습 버킷 test예요. 수업에서는 menu-images와 receipts가 보여요.", GRAY, 22))
o.append(note(96, 740, 900, "next.config.ts가 NEXT_PUBLIC_SUPABASE_URL을 읽어요. 3강에서 Vercel에 넣은 값이 없으면 빌드가 Invalid URL로 멈춰요.", INK, 26, fade(2)))
W("rt3", o, "이 덱의 출력은 로컬 Supabase 스택에서 받았어요. 수업의 클라우드 프로젝트에서는 몇 가지가 달라요. 주소는 프로젝트 주소예요. 버킷은 대시보드의 Storage에서 만들고, db/storage.sql은 SQL Editor에서 실행해요. 클라우드의 사진 주소는 공개 주소라 dangerouslyAllowLocalIP는 필요 없어요. next.config.ts가 NEXT_PUBLIC_SUPABASE_URL로 허락할 주소를 만드니, 3강에서 Vercel 환경 변수에 넣은 값이 그대로 있어야 해요. 값이 없으면 사진만 깨지는 것이 아니라 빌드가 TypeError: Invalid URL로 멈춰서 배포가 끝나지 않아요. 오른쪽 아래는 클라우드 대시보드의 버킷 목록이에요. 강사 계정에서 연습으로 만든 test 버킷이 PUBLIC으로 보여요. 수업에서는 menu-images가 PUBLIC으로, receipts는 표시 없이 보여요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 문장이 보이면 여기를 봐요")
rows = [[M("new row violates row-level security policy"), "db/storage.sql을 실행했나요? 정책의 번호가 사장님 번호인가요? 영수증은 첫 폴더가 내 아이디인가요?"],
        [M("Invalid key: …"), "경로에 한글이 있어요. 이름은 코드가 짓고, 확장자가 있는 파일을 골라요"],
        [M("The resource already exists"), "같은 경로가 있어요. 올릴 때마다 새 이름(Date.now())"],
        [M("Body exceeded 1 MB limit."), "사진을 줄이거나 bodySizeLimit을 4mb까지"],
        [M('hostname "…" is not configured under images'), "개발 서버예요. next.config.ts의 remotePatterns에 Storage 주소를 더해요"],
        [M("TypeError: Invalid URL · input: 'undefined/storage/…'"), "NEXT_PUBLIC_SUPABASE_URL이 없어요. .env.local이나 Vercel에 넣어요"],
        [M('hostname resolved to private IP ["127.0.0.1"]'), "로컬 Supabase예요. 클라우드 프로젝트로 하거나, 개발할 때만 dangerouslyAllowLocalIP를 켜요"],
        [M('"exp" claim timestamp check failed'), "서명 주소 60초가 지났어요. 새로고침"],
        [M("Object not found"), "경로가 틀렸거나, 남의 폴더라 정책이 막았어요"]]
o.append(grid(96, 190, ["보이는 것", "확인할 곳"], rows, [880, 848], 22, 80))
W("trouble", o, "막힐 때 보는 표예요. RLS 문장이 가장 흔해요. storage.sql을 실행했는지, 정책에 적은 번호가 로그인한 사장님 번호와 같은지, 영수증이라면 경로의 첫 폴더가 내 아이디인지 순서대로 봐요. Invalid key는 한글 이름, already exists는 같은 이름, Body exceeded는 1MB 한도예요. next/image 주소 문장은 개발 서버에서 나오고 next.config.ts를 봐요. Invalid URL과 undefined가 보이면 Supabase 주소가 환경 변수에 없는 거예요. exp 문장은 시간이 지난 서명 주소예요. Object not found는 경로가 틀렸거나 남의 폴더일 때 나와요. hostname resolved to private IP는 로컬 Supabase로 연습할 때만 나와요. 클라우드 프로젝트로 하면 나오지 않아요. 로컬로 계속한다면 개발할 때만 dangerouslyAllowLocalIP를 켜고 배포하기 전에 지워요.")

o = [sec("recap")] + head("정리", "오늘 만든 것과 언제 쓰는지")
rows = [["누구나 보는 파일 (메뉴 사진)", "공개 버킷, " + M("upload") + "와 " + M("getPublicUrl") + ", 주소는 표에"],
        ["올린 사람만 보는 파일 (영수증)", "비공개 버킷, 내 폴더 정책, " + M("createSignedUrl(path, 60)")],
        ["표의 줄 (메뉴, 주문)", "지금처럼 서버에서 pg, 권한은 서버 코드가 확인"],
        ["누가 올리고 보는지", M("db/storage.sql") + "의 정책 셋"]]
o.append(grid(96, 196, ["이럴 때", "이렇게"], rows, [700, 1028], 26, 100, attrs=STAGGER(1)))
o.append(caption(760, "Supabase 네 강의를 마쳤어요. 메뉴는 표에서, 로그인은 Auth로, 사진과 영수증은 Storage로 다뤄요.", 2, INK, 30))
W("recap", o, "오늘 만든 것을 언제 쓰는지로 정리했어요. 누구나 봐도 되는 파일은 공개 버킷에 올리고 공개 주소를 표에 적어요. 올린 사람만 봐야 하는 파일은 비공개 버킷의 내 폴더에 올리고, 볼 때마다 서명 주소를 만들어요. 표의 줄은 지금처럼 서버에서 pg로 읽고 쓰고, 권한은 서버 코드가 확인해요. 파일을 누가 올리고 보는지는 storage.sql의 정책이 정해요. 이것으로 Supabase 네 강의가 끝나요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Storage를 쓸 때 쓰는 줄")
CA = [("올리기", 'await supabase.storage\n  .from("menu-images")\n  .upload(`${Date.now()}.${ext}`, photo);'),
      ("공개 주소", 'supabase.storage.from("menu-images")\n  .getPublicUrl(path).data.publicUrl'),
      ("서명 주소", 'await supabase.storage.from("receipts")\n  .createSignedUrl(path, 60);'),
      ("목록", 'await supabase.storage.from("receipts").list(userId);'),
      ("표에 적기", "await addMenu(name, price, image); // pg")]
CB = [("정책", "on storage.objects for insert to authenticated\nwith check (bucket_id = 'menu-images'\n  and (select auth.uid()) = '사장님 UID')"),
      ("내 폴더", "(storage.foldername(name))[1]\n  = (select auth.uid())::text"),
      ("next.config", "images: { remotePatterns: [ new URL(\n  `${URL}/storage/v1/object/public/**`) ] }"),
      ("1MB 넘게", 'experimental: { serverActions:\n  { bodySizeLimit: "4mb" } }')]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for a_, b_ in rows:
        hh = 44 + 30 * (b_.count("\n") + 1)
        body = light(b_) if a_ not in ("정책", "내 폴더") else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:30px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "supabase-js와 pg", SUPA, CA, 900)
o += sheet(1050, "정책과 설정", AUTH, CB, 774)
W("cheatsheet", o, "Storage를 쓸 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 supabase-js의 네 함수와, 주소를 표에 적는 pg 함수예요. 오른쪽은 storage.objects 정책의 모양, 내 폴더 조건, next.config.ts의 images 설정, 1MB 한도를 늘리는 설정이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", DATA, "가장 작은 예제", "bucket1", "ok"), ("Search", NXS, "하나씩 보기", "logout", "other"),
         ("Clock", AUTH, "비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "bucket1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "logout"}
SECTIONS["p4"] = {"description": "비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "bucket1", "bucket2", "form", "upload", "nopol", "policy", "ok",
        "logout", "path", "puburl", "addmenu", "remote", "menu", "rpol", "rup", "rshot", "signed", "expire", "other",
        "cmp1", "cmp2", "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 Next.js 19강의 메뉴 추가가 늘 new.jpg라는 것과 public 폴더의 한계, 표는 pg 파일은 supabase-js라는 큰 그림이에요. 2파트는 버킷 둘을 만들고, 폼에 사진 칸과 업로드를 더하고, 정책 없이 막힌 뒤 정책 하나로 올려요. 3파트는 손님이 Storage로 바로 보내는 경우와 사장님만 올리게 좁힌 정책, 파일 이름, getPublicUrl, addMenu의 세 번째 칸, next/image 설정, 영수증의 내 폴더 정책과 60초 서명 주소를 하나씩 봐요. 4파트는 공개와 비공개, pg와 supabase-js를 비교하고, 5파트는 실제로 만난 오류 다섯 가지예요. 6파트는 사장님과 손님의 흐름, 클라우드에서 달라지는 것이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "파일 저장소 (Storage)", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
