# Slides of deck 116. Run through gen.py, which defines the helpers and loads tools/out/res.json as RES.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
U = RES["upload"]
R = RES["receipts"]
NX = RES["next"]
A_ID = R["user_a"]


def err_rows(err):
    return [("err", f'message: "{err["message"]}"'), ("dim", f'statusCode: "{err["statusCode"]}"')]


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#C9B8F5;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 116</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">Supabase 4:<br>Storage</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">사진 파일은 버킷에 두고<br>표에는 경로 한 줄만 적어요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "사진 고르기"), ("Next 서버", "#7FA6F2", "upload(path, file)"), ("Storage 버킷", "#B9A6F2", "menu-images/1-….png")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 Supabase Storage로 파일을 다뤄요. 114에서 메뉴를 표에 넣었고, 115에서 로그인과 내 주문을 만들었어요. 이번에는 메뉴마다 사진을 붙이고, 주문마다 영수증 파일을 올려요. 사진 파일은 Storage의 버킷이라는 창고에 두고, menus 표에는 그 파일의 경로만 적어요. 누구나 보는 메뉴 사진과 나만 보는 영수증을 어떻게 다르게 지키는지도 같이 봐요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "사진을 public 폴더에 넣으면 바꿀 때마다 다시 배포해요")
steps = [("사장님", "라떼 사진을 바꾸고 싶어요", AUTH), ("개발자", "public/latte.png 교체", NXS), ("git push", "커밋하고 올리기", GRAY), ("빌드", "npm run build", GRAY), ("배포", "몇 분 뒤 화면에 보여요", BRW)]
o.append(f'<div{STAGGER(1)} style="position:absolute;left:96px;top:300px;width:1728px;height:200px">')
for k, (t, s, c) in enumerate(steps):
    o.append(nbox(k * 356, 0, 300, 180, t, c, None, fs=34, attrs=""))
    o.append(p(f"position:absolute;left:{k * 356}px;top:200px;width:300px;text-align:center;font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", e(s)))
o.append('</div>')
for k in range(4):
    o.append(arrow(96 + k * 356 + 306, 390, 96 + (k + 1) * 356 - 8, 390, GRAY, 1, 4, 16))
o.append(caption(640, "메뉴 사진은 사장님이 자주 바꿔요. 코드와 같이 배포하면 사진 한 장에 개발자가 필요해요.", 2, SUB, 30))
o.append(caption(760, "화면에서 파일을 골라 올리면 바로 보이게 만들 거예요.", 3, INK, 36))
W("why", o, "Next에서 사진을 가장 쉽게 쓰는 방법은 public 폴더에 넣는 거예요. 그런데 public 폴더는 코드와 같이 배포돼요. 사장님이 라떼 사진을 바꾸고 싶으면 개발자가 파일을 바꾸고, 커밋하고, 빌드하고, 배포해야 해요. 메뉴 사진처럼 운영하면서 자주 바뀌는 파일은 코드 밖에 둬야 해요. 오늘 목표는 화면에서 파일을 골라 올리면 바로 보이게 만드는 거예요.", ("p1", "왜 필요한가"))

o = [sec("why2")] + head(P1, "사진을 표 칸에 넣으면 메뉴 네 줄이 8MB 가까이 돼요")
b64 = [l for l in RES["psql"]["b64"].split("\n") if l.strip()]
rows = [("out", l) for l in b64]
th, hh, tc = term(96, 196, 1100, rows, fs=21, title="psql · 사진을 base64 글자로 바꿔 photo 칸에 넣어 봤어요")
o.append(th)
i_after = next(k for k, l in enumerate(b64) if "7896" in l)
i_cell = next(k for k, l in enumerate(b64) if "1890" in l)
o.append(ring(1, 96 + 24, tc(i_after) - 20, 160, 40, ERRC))
o.append(ring(2, 96 + 24, tc(i_cell) - 20, 160, 40, ERRC))
o.append(f'<p{COUNT(1)} style="position:absolute;left:1300px;top:300px;font-size:120px;font-weight:900;color:{ERRC}">7896</p>')
o.append(p(f"position:absolute;left:1300px;top:450px;font-size:32px;font-weight:700;color:{INK}", "kB, 사진 넣은 뒤 표 크기"))
o.append(p(f"position:absolute;left:1300px;top:520px;width:520px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "넣기 전에는 16 kB였어요. 메뉴를 읽을 때마다 사진 글자까지 같이 실려 와요."))
o.append(note(1300, 700, 520, "1.4MB 사진(Pillow로 만든 1600×1200 JPEG)이 base64로 바뀌면서 칸 하나가 1890 kB가 됐어요.", GRAY, 22))
W("why2", o, "다른 쉬운 방법은 사진을 글자로 바꿔 표 칸에 넣는 거예요. 실제로 해 봤어요. 휴대폰 사진 크기인 1.4MB짜리 JPEG를 base64 글자로 바꿔 메뉴 네 줄에 넣었더니, 16 kB이던 표가 7896 kB가 됐어요. 칸 하나가 1890 kB예요. 메뉴 목록을 읽을 때마다 이 글자를 모두 실어 와야 해요. 데이터베이스는 이름, 가격 같은 작은 값을 빠르게 찾는 곳이에요. 큰 파일은 따로 둬요. 사진은 테스트용으로 Pillow로 만든 이미지예요." + LOCAL)

o = [sec("big")] + head(P1, "파일은 버킷에 두고, 표에는 경로만 적어요")
o.append(nbox(96, 330, 360, 170, "브라우저", BRW, "파일 고르기", 1, "b-br", 36))
o.append(nbox(720, 330, 400, 170, "Next 서버", NXS, "Server Action", 1, "b-nx", 36))
o.append(nbox(1400, 250, 424, 170, "Storage 버킷", SUPA, "menu-images", 2, "b-st", 36))
o.append(nbox(1400, 560, 424, 170, "menus 표", DATA, "image_path", 3, "b-db", 36))
o.append(svgpath("pth1", "M456,415 L720,415"))
o.append(svgpath("pth2", "M1120,380 L1400,335"))
o.append(arrow(460, 415, 712, 415, BRW, 2, 5, 18, wipe=True))
o.append(dot(588, 415, "사진 파일", BRW, PATH(2, "pth1")))
o.append(arrow(1124, 380, 1392, 336, SUPA, 2, 5, 18, wipe=True))
o.append(dot(1260, 357, "1-1797….png", SUPA, PATH(2, "pth2")))
o.append(arrow(1124, 460, 1392, 620, DATA, 3, 5, 18, wipe=True))
o.append(label(1250, 560, "경로 한 줄", DATA, 3, 24, False))
o.append(arrow(1612, 250, 280, 320, BRW, 4, 4, 18, dash=True))
o.append(tag(760, 210, "화면은 공개 주소로 버킷에서 바로 사진을 받아요", BRW, 4, 26, lead=False))
o.append(caption(820, "Storage는 파일 창고, 버킷은 그 안의 칸, 표는 어느 칸의 어느 파일인지만 기억해요.", 5, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 브라우저에서 파일을 고르면 Next 서버의 Server Action이 받아요. 서버는 Supabase Storage의 버킷에 파일을 올리고, 올린 파일의 경로 한 줄을 menus 표의 image_path 칸에 적어요. 화면에 사진을 그릴 때는 그 경로로 공개 주소를 만들고, 브라우저가 버킷에서 사진을 바로 받아요. 버킷은 파일을 넣는 칸이에요. 공개 버킷과 비공개 버킷을 따로 만들 수 있어요. 색은 브라우저 초록, Next 서버 파랑, Supabase 보라, 데이터 주황이에요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "대시보드에서 menu-images 버킷을 Public으로 만들어요")
o.append(pending(96, 196, 1080, 700, "dash_bucket.png", "supabase.com/dashboard/project/…/storage/buckets", "Storage › New bucket 창. 이름 menu-images, Public bucket 켜기", cloud=True))
sh, shh, sc = sql_box(1240, 196, 584, ["-- 로컬 스택에서는 이 줄로 대신 만들었어요", "insert into storage.buckets", "  (id, name, public)", "values ('menu-images',", "  'menu-images', true);"], 21, "로컬 대역")
o.append(sh)
th, hh, tc = term(1240, 196 + shh + 30, 584, [("out", "INSERT 0 1")], 22, "psql")
o.append(th)
o.append(tag(1240, 196 + shh + 30 + hh + 50, "public = true: 주소만 알면 누구나 봐요", SUPA, 1, 24, lead=False))
o.append(why("버킷마다 공개를 정해요. 메뉴 사진은 손님 누구나 봐야 하니 공개예요."))
W("min1", o, "Supabase 대시보드의 Storage 메뉴에서 New bucket을 눌러 menu-images라는 버킷을 만들어요. Public bucket을 켜면 주소만 알면 누구나 파일을 볼 수 있어요. 메뉴 사진은 가게 앞 메뉴판처럼 손님 누구나 봐야 하니 공개로 만들어요. 오른쪽은 이 덱의 출력을 만든 로컬 스택에서 같은 버킷을 SQL로 만든 줄이에요. 수업에서는 대시보드에서 만들어요." + PEND)

o = [sec("min2")] + head(P2, "버킷만 있고 정책이 없으면 올리기가 막혀요")
ea = ed("final", "app/admin/menus/actions.ts", left=96, top=196, w=1040, fs=24, a=17, b=23)
o.append(ea.html())
o.append(ea.lsp(1, 1, 3, SUPA))
th, hh, tc = term(96, 196 + ea.h + 40, 1040, [("cmd", "upload(path, file)")] + err_rows(RES["upload"]["no_policy"]), 24, "결과의 error", tid="m2-t", attrs=rise(2))
o.append(th)
o.append(shake(2, "m2-t"))
o.append(tag(1200, 260, "storage.objects 표에도 RLS가 켜져 있어요", ERRC, 3, 26, lead=False))
o.append(note(1200, 320, 624, "115에서 orders에 정책이 없으면 못 넣었던 것과 같아요. 파일 한 개는 storage.objects 표의 한 줄이에요.", SUB, 24, fade(3)))
o.append(why("upload(경로, 파일): 버킷 안 어느 이름으로 둘지 우리가 정해서 넘겨요."))
W("min2", o, "업로드 코드는 supabase.storage.from(버킷 이름).upload(경로, 파일) 한 줄이에요. 로그인한 상태에서 이 줄을 실행했더니 new row violates row-level security policy가 돌아왔어요. 115에서 orders 표에 정책이 없을 때 본 문장과 같아요. Storage의 파일 하나하나는 storage.objects라는 표의 한 줄이고, 이 표에도 RLS가 켜져 있어요. 그래서 누가 올릴 수 있는지 정책을 만들어야 해요. 출력은 같은 호출을 supabase-js로 실행해 받은 error 값이에요." + LOCAL)

o = [sec("min3")] + head(P2, "insert 정책 하나를 더하면 올라가요")
pol = ['create policy "로그인하면 메뉴 사진을 올려요"', "on storage.objects for insert to authenticated", "with check (bucket_id = 'menu-images');"]
sh, shh, sc = sql_box(96, 196, 1100, pol, 26)
o.append(sh)
o.append(underline(1, 96 + 28 + tw("on ", 26), 96 + 28 + tw("on storage.objects", 26), sc(1) + 20, SUPA, 5))
o.append(underline(2, 96 + 28 + tw("with check (", 26), 96 + 28 + tw("with check (bucket_id = 'menu-images'", 26), sc(2) + 20, DATA, 5))
ok = U["ok"]
rows = [("cmd", "upload(path, file)"), ("ok", "data: {"), ("ok", f'  path: "{ok["path"]}",'), ("ok", f'  id: "{ok["id"][:8]}…",'), ("ok", f'  fullPath: "{ok["fullPath"]}"'), ("ok", "}"), ("dim", "error: null")]
th, hh, tc = term(96, 196 + shh + 40, 1100, rows, 23, "다시 올린 결과", attrs=rise(3))
o.append(th)
o.append(tag(1240, tc(4), "버킷 이름 / 경로", DATA, 3, 26))
o.append(note(1240, 330, 584, "표는 storage.objects, 행동은 insert, 대상은 로그인한 사람(authenticated)이에요.", SUB, 26))
o.append(why("bucket_id = 'menu-images': 이 버킷에 넣는 줄만 허락해요."))
W("min3", o, "SQL Editor에서 정책 하나를 만들어요. storage.objects 표에 insert를, 로그인한 사람에게, menu-images 버킷일 때만 허락해요. 115에서 만든 orders 정책과 모양이 같아요. 다시 올리면 error가 null이고 data에 path, id, fullPath가 와요. fullPath는 버킷 이름과 경로를 붙인 값이에요. 지금은 연습으로 1.png라는 이름을 썼고, 3파트에서 이름 정하는 법을 고쳐요." + LOCAL)

o = [sec("min4")] + head(P2, "getPublicUrl이 만든 주소는 누구나 열 수 있어요")
code = ['supabase.storage', '  .from("menu-images")', '  .getPublicUrl("1.png").data.publicUrl']
ch, chh, cc = code_card(96, 196, 1100, tsx_lines(code), 28, title="getPublicUrl", lang="TS", path="")
o.append(ch)
url = U["public_url"]
o.append(p(f"position:absolute;left:96px;top:{196 + chh + 50}px;font-size:26px;font-weight:700;color:{SUB}", "돌려준 주소"))
o.append(p(f"position:absolute;left:96px;top:{196 + chh + 100}px;width:1728px;font-family:{MONO};font-size:30px;line-height:1.5;color:{SUPA};word-break:break-all", e(url), STAGGER(1)))
th, hh, tc = term(96, 650, 1100, [("cmd", 'curl -o /dev/null -w "%{http_code} %{content_type} %{size_download}" <공개 주소>'), ("ok", RES["curl_public"])], 20, "터미널 · 로그인 없이 열기", attrs=rise(2))
o.append(th)
o.append(tag(1240, tc(1), "로그인 없이도 200", BRW, 2, 30))
o.append(caption(880, "공개 버킷이라 정책 없이도 읽혀요. 사진을 고른 사람만 올리고, 보는 건 누구나예요.", 3, SUB, 28))
W("min4", o, "올린 사진을 화면에 쓰려면 주소가 필요해요. getPublicUrl에 경로를 주면 공개 주소를 돌려줘요. 그 주소를 로그인 없이 curl로 열었더니 200과 image/png, 5395바이트가 왔어요. 공개 버킷은 주소만 알면 누구나 읽을 수 있어요. 올리기는 정책으로 막고, 읽기는 열어 둔 거예요." + LOCAL)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3path")] + head(P3, "파일 이름은 코드가 정해요")
th, hh, tc = term(96, 196, 820, [("cmd", 'upload("메뉴.png", file)')] + err_rows(U["korean_name"]), 24, "한글 이름으로 올린 결과")
o.append(th)
o.append(ring(1, 96 + 24 + tw('message: "', 24) - 6, tc(1) - 22, tw("Invalid key", 24) + 12, 44, ERRC))
ea = ed("final", "app/admin/menus/actions.ts", left=96, top=196 + hh + 60, w=1100, fs=25, a=13, b=16)
o.append(ea.html())
o.append(ea.lsp(2, 2, bar=DATA))
o.append(tag(1240, ea.cy(2), "1-1797307743420.png", DATA, 2, 28, mono=True))
o.append(note(1240, 220, 584, "Storage 경로에는 한글 이름을 못 써요. 사용자가 준 이름 대신 메뉴 번호와 올린 시각으로 이름을 지어요.", SUB, 26, fade(2)))
o.append(why("Date.now(): 지금 시각을 밀리초 숫자로 줘요. 올릴 때마다 이름이 달라져요."))
W("p3path", o, "파일 이름을 사용자가 고른 이름 그대로 쓰면 안 돼요. 메뉴.png처럼 한글 이름으로 올렸더니 Invalid key: 메뉴.png가 돌아왔어요. 이름이 겹칠 수도 있어요. 그래서 경로는 코드가 정해요. 메뉴 번호, 올린 시각, 확장자를 이어 붙여 1-1797307743420.png 같은 이름을 만들어요. Date.now()는 지금 시각을 밀리초 숫자로 돌려줘서 올릴 때마다 이름이 달라져요. 확장자는 원래 파일 이름의 마지막 점 뒤에서 가져와요." + PRET + LOCAL)

o = [sec("p3col")] + head(P3, "menus에 image_path 칸과 update 정책을 더해요")
sql = ["alter table menus add column image_path text;", "", 'create policy "로그인하면 메뉴 사진 경로를 바꿔요"', "on menus for update to authenticated", "using (true) with check (true);"]
sh, shh, sc = sql_box(96, 196, 1100, sql, 24)
o.append(sh)
o.append(box(1, 96 + 22, sc(0) - 20, tw("alter table menus add column image_path text;", 24) + 12, 40, DATA, 4, 8))
o.append(box(3, 96 + 22, sc(2) - 20, tw("on menus for update to authenticated", 24) + 12, 40 + 37 * 2, SUPA, 4, 8))
nu = RES["menus_update_no_policy"]
th, hh, tc = term(1240, 196, 584, [("cmd", "update 정책이 없을 때"), ("out", f"data: {json.dumps(nu['data'])}"), ("out", f"error: {json.dumps(nu['error'])}"), ("err", "image_path: 그대로")], 22, "update(...).select() 결과", attrs=rise(2))
o.append(th)
o.append(note(1240, 196 + hh + 30, 584, "오류 없이 0줄이 바뀌어요. 114에는 읽기 정책만 있었어요.", ERRC, 26, fade(2)))
fin = [l for l in RES["psql"]["final"].split("\n") if l.strip()]
k0 = next(k for k, l in enumerate(fin) if l.strip().startswith("id |"))
tb = fin[k0:k0 + 6]
th2, hh2, tc2 = term(96, 196 + shh + 40, 1100, [("out", l) for l in tb], 22, "psql · 사진을 다 올린 뒤", attrs=rise(4))
o.append(th2)
o.append(why("using (true) with check (true): 연습이라 로그인한 누구나 바꿔요. 6파트에서 다시 봐요."))
W("p3col", o, "올린 파일의 경로를 적을 칸이 필요해요. menus 표에 image_path라는 text 칸을 더해요. 또 하나 필요한 게 있어요. 114에서는 메뉴 읽기 정책만 만들었어요. update 정책 없이 image_path를 바꿨더니 오류는 없는데 data가 빈 배열이고 값이 그대로였어요. RLS는 허락하지 않은 줄을 조용히 건너뛰어요. 그래서 로그인한 사람이 메뉴를 바꾸는 update 정책을 더해요. 지금은 연습이라 로그인한 누구나 바꿀 수 있어요. 실제 가게라면 사장님 계정만 허락해야 해요. 아래 표는 화면에서 사진 넷을 올린 뒤 psql로 본 menus예요." + LOCAL)

o = [sec("p3url")] + head(P3, "getPublicUrl은 주소만 만들어요")
em = ed("final", "data/menus.ts", left=96, top=196, w=1100, fs=24, a=13, b=24)
o.append(em.html())
o.append(em.lsp(1, em.find("getPublicUrl"), 2, SUPA))
o.append(tag(em.left + 40, em.top + em.h + 40, "await가 없어요. 서버에 묻지 않고 글자를 이어 붙여요.", SUPA, 1, 26, lead=False))
parts = [("http://127.0.0.1:58321", "프로젝트 주소", GRAY), ("/storage/v1/object/public/", "공개 파일 길", SUPA), ("menu-images/", "버킷", SUPA), ("1-1797307743420.png", "경로(image_path)", DATA)]
y = 270
for k, (t, lab, c) in enumerate(parts):
    o.append(p(f"position:absolute;left:1260px;top:{y}px;font-family:{MONO};font-size:24px;font-weight:700;color:{c};white-space:nowrap", e(t), rise(2) + DELAY(k * 120)))
    o.append(p(f"position:absolute;left:1260px;top:{y + 40}px;font-size:22px;color:{SUB}", e(lab), rise(2) + DELAY(k * 120)))
    y += 120
o.append(note(1260, y + 10, 564, "그래서 비공개 버킷에도 주소는 만들어져요. 열리지 않을 뿐이에요.", ERRC, 24, fade(3)))
o.append(why("? : 경로가 있으면 주소, 없으면 null. 사진 없는 메뉴는 그림 칸을 비워요."))
W("p3url", o, "data/menus.ts에서 메뉴를 읽은 뒤 사진 주소를 붙여요. getPublicUrl 앞에는 await가 없어요. 이 함수는 Supabase 서버에 묻지 않고 프로젝트 주소, 공개 파일 길, 버킷 이름, 경로를 이어 붙인 글자를 돌려줘요. 그래서 파일이 없거나 비공개 버킷이어도 주소는 만들어져요. 열어 봐야 열리는지 알 수 있어요. 경로가 없는 메뉴는 null로 두고 MenuCard가 그림 칸을 비워요." + PRET + LOCAL)

o = [sec("p3img")] + head(P3, "next/image에는 Supabase 주소를 허락해 둬요")
en = ed("final", "next.config.ts", left=96, top=196, w=1100, fs=24, a=6, b=13)
o.append(en.html())
o.append(en.lsp(1, en.find("images"), 7, NXS))
ec = ed("final", "components/MenuCard.tsx", left=96, top=196 + en.h + 30, w=1100, fs=22, a=21, b=29)
o.append(ec.html())
o.append(ec.lsp(2, ec.find("<Image"), 6, BRW))
o.append(note(1250, 230, 574, "next/image는 사진을 화면 크기에 맞춰 줄여 보내요. 허락한 주소의 사진만 받아요.", SUB, 26))
o.append(tag(1250, 420, "/storage/v1/object/public/** 아래만", NXS, 1, 24, lead=False))
o.append(note(1250, 470, 574, "환경 변수의 주소를 그대로 써서 클라우드와 로컬이 같은 코드예요.", GRAY, 22, fade(1)))
o.append(why("remotePatterns: 바깥 사진 주소 중 next/image가 받아도 되는 곳의 목록이에요."))
W("p3img", o, "MenuCard는 next/image의 Image로 사진을 그려요. Image는 사진을 화면 크기에 맞춰 줄이고 브라우저가 처리하기 좋은 형식으로 바꿔 보내요. 그런데 아무 주소의 사진이나 받지는 않아요. next.config.ts의 images.remotePatterns에 허락한 주소만 받아요. NEXT_PUBLIC_SUPABASE_URL 뒤에 공개 파일 길을 붙여서, 우리 프로젝트의 공개 파일만 허락해요. 허락하지 않으면 어떻게 되는지는 5파트에서 봐요. 그냥 img 태그를 써도 사진은 나오지만, 줄이기 없이 원본이 그대로 내려가요." + PRET)

o = [sec("p3admin")] + head(P3, "관리자 화면은 파일 칸 하나와 Server Action이에요")
ef = ed("final", "app/admin/menus/PhotoForm.tsx", left=96, top=196, w=1000, fs=21, a=5, b=21)
o.append(ef.html())
o.append(ef.lsp(1, ef.find('type="file"'), bar=BRW))
o.append(ef.lsp(2, ef.find("<form"), bar=NXS))
o.append(pending(1150, 196, 674, 700, "admin_done.png", "localhost:3000/admin/menus", "a@example.com으로 로그인한 /admin/menus. 메뉴 넷마다 작은 사진, 파일 칸, 올리기 버튼"))
o.append(why('type="file": 파일 고르기 칸. 고른 파일은 formData.get("photo")로 꺼내요.'))
W("p3admin", o, "사장님이 쓰는 화면은 /admin/menus예요. 로그인하지 않았으면 115의 /orders처럼 /login으로 보내요. 메뉴마다 PhotoForm이 하나씩 있고, 폼 안에는 메뉴 번호를 담은 hidden 칸, 파일 고르기 칸, 올리기 버튼이 있어요. 115의 로그인 폼처럼 useActionState로 Server Action을 연결해요. 서버에서는 formData.get(\"photo\")로 파일을 꺼내 앞에서 본 upload에 넘겨요. 실패하면 error.message를 돌려줘서 빨간 글씨로 보여요. 화면에서 사진 넷을 올리는 것은 JS 없이 보내는 폼으로 실제로 확인했어요." + PRET + PEND)

o = [sec("p3private")] + head(P3, "비공개 버킷의 공개 주소는 400이에요")
o.append(note(96, 200, 1728, f'receipts 버킷은 Public을 끄고 만들었어요. getPublicUrl은 주소를 만들어 주지만 열면 이렇게 와요.', SUB, 28))
cr = RES["curl_receipts"].split("\n")
th, hh, tc = term(96, 290, 1728, [("cmd", "curl " + R["public_url_on_private"].replace(A_ID, A_ID[:8] + "…")), ("err", cr[1]), ("err", cr[2])], 23, "터미널")
o.append(th)
o.append(underline(1, 96 + 24 + tw('{"statusCode":"404","error":', 23), 96 + 24 + tw('{"statusCode":"404","error":"Bucket not found"', 23), tc(1) + 18, ERRC, 5))
o.append(tag(96, 290 + hh + 60, "공개 길(/object/public/)로는 비공개 버킷이 없는 것처럼 보여요", ERRC, 2, 28, lead=False))
o.append(note(96, 290 + hh + 120, 1728, "영수증은 내 것만 봐야 해요. 공개 주소 대신 잠깐만 열리는 서명 주소를 만들어요.", INK, 30, fade(3)))
W("p3private", o, "영수증은 주문한 사람만 봐야 하니 Public을 끈 비공개 버킷 receipts에 둬요. 여기에 getPublicUrl을 쓰면 주소는 만들어져요. 앞 장에서 본 것처럼 글자만 이어 붙이니까요. 그 주소를 열면 400과 Bucket not found가 와요. 공개 길로는 비공개 버킷이 아예 없는 것처럼 보여요. 비공개 파일은 서명 주소로 열어요." + LOCAL)

o = [sec("p3signed")] + head(P3, "서명 주소는 60초 동안만 열려요")
code = ['const { data } = await supabase.storage', '  .from("receipts")', '  .createSignedUrl(`${userId}/${f.name}`, 60);']
ch, chh, cc = code_card(96, 196, 1100, tsx_lines(code), 26, title="createSignedUrl", lang="TS", path="")
o.append(ch)
o.append(underline(1, 96 + 36 + tw("  .createSignedUrl(`${userId}/${f.name}`, ", 26), 96 + 36 + tw("  .createSignedUrl(`${userId}/${f.name}`, 60", 26), cc(2) + 22, AUTH, 5))
o.append(p(f"position:absolute;left:1240px;top:220px;width:584px;font-family:{MONO};font-size:22px;line-height:1.5;color:{SUPA};word-break:break-all", e(R["signed_url_short"].replace(A_ID, A_ID[:8] + "…"))))
o.append(tag(1240, 380, "/object/sign/ + token", SUPA, 1, 24, lead=False))
# a time axis: now 200, 64 s later 400
ax_y = 640
o.append(f'<div{WIPE(2)} style="position:absolute;left:96px;top:{ax_y}px;width:1728px;height:6px;border-radius:3px;background:{GRAY}"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:96px;top:{ax_y - 8}px;width:1000px;height:22px;border-radius:11px;background:rgba(15,124,134,.25)"></div>')
o.append(label(96 + 1000, ax_y + 50, "60초", AUTH, 2, 24))
o.append(label(140, ax_y - 40, "0초", GRAY, 2, 24))
th, hh, tc = term(96, ax_y + 100, 820, [("cmd", "curl 서명 주소   # 바로"), ("ok", cr[4])], 22, "바로 열기", attrs=rise(3))
o.append(th)
jw = json.loads(cr[9])
th2, hh2, tc2 = term(1000, ax_y + 100, 824, [("cmd", "curl 서명 주소   # 64초 뒤"), ("err", cr[10]), ("err", f'"error":"{jw["error"]}"'), ("err", f'"message":"{jw["message"]}"')], 22, "64초 뒤", attrs=rise(4))
o.append(th2)
o.append(why("createSignedUrl(경로, 초): 그 시간 동안만 열리는 주소를 만들어요."))
W("p3signed", o, "createSignedUrl에 경로와 초를 주면 서명 주소를 만들어요. 주소 끝에 token이 붙어 있고, 이 token에 끝나는 시각이 들어 있어요. 60을 줬더니 바로 열 때는 200과 image/png, 12495바이트가 왔어요. 64초 뒤에 같은 주소를 열었더니 400과 InvalidJWT, exp claim timestamp check failed가 왔어요. exp는 끝나는 시각이라는 뜻이에요. 주소가 새어 나가도 1분 뒤에는 쓸모가 없어요. 대신 이 함수는 await가 필요해요. Supabase가 이 사람이 이 파일을 볼 수 있는지 정책으로 확인하고 서명해 주거든요." + PRET + LOCAL)

o = [sec("p3folder")] + head(P3, "첫 폴더가 내 아이디일 때만 허락해요")
pol = ['create policy "내 폴더에만 영수증을 올려요"', "on storage.objects for insert to authenticated", "with check (", "  bucket_id = 'receipts'", "  and (storage.foldername(name))[1]", "      = (select auth.uid())::text", ");"]
sh, shh, sc = sql_box(96, 196, 1000, pol, 24)
o.append(sh)
o.append(box(1, 96 + 22, sc(4) - 20, tw("  and (storage.foldername(name))[1]", 24) + 12, 40 + 37, AUTH, 4, 8))
o.append(note(96, 196 + shh + 24, 1000, '같은 조건으로 "내 폴더 영수증만 봐요" select 정책도 만들어요.', SUB, 24))
rows = [[M("a/receipt-1.png"), "a", '<span style="color:#1F8A4C;font-weight:700">올라가요</span>'],
        [M("b/receipt-1.png"), "a", f'<span style="color:{RED};font-weight:700">RLS 오류 403</span>'],
        [M("receipt-2.png"), "a", f'<span style="color:{RED};font-weight:700">RLS 오류 403</span>'],
        [M("list(\"a\")"), "b", f'<span style="color:{GRAY};font-weight:700">[] 빈 목록</span>'],
        [M("createSignedUrl(a/…)"), "b", f'<span style="color:{RED};font-weight:700">Object not found</span>']]
o.append(grid(1150, 196, ["경로", "누가", "결과"], rows, [330, 90, 254], 23, 70, attrs=STAGGER(2)))
o.append(note(1150, 640, 674, "a, b는 a@example.com, b@example.com의 아이디(uuid)예요.", GRAY, 22))
o.append(why("storage.foldername(name)[1]: 경로를 /로 나눈 폴더 목록의 첫 칸이에요."))
W("p3folder", o, "영수증은 receipts 버킷 안에 사람마다 폴더를 나눠 둬요. 경로를 내 아이디/파일 이름으로 만들고, 정책은 storage.foldername(name)의 첫 칸이 auth.uid()와 같을 때만 허락해요. foldername은 경로를 슬래시로 나눈 폴더 목록이고, Postgres 배열은 1부터 세요. 테스트 계정 두 개로 확인했어요. a가 자기 폴더에 올리면 올라가고, b의 폴더나 폴더 없는 경로에 올리면 RLS 오류예요. b가 a의 폴더를 list하면 빈 목록이고, a의 영수증 서명 주소를 만들려 하면 Object not found예요. 정책이 줄을 아예 안 보여 주니 없는 파일처럼 보여요." + LOCAL)

o = [sec("p3orders")] + head(P3, "/orders는 내 폴더를 list하고 서명 주소를 붙여요")
er = ed("final", "app/orders/Receipts.tsx", left=96, top=196, w=1050, fs=21, a=2, b=15)
o.append(er.html())
o.append(er.lsp(1, er.find(".list("), bar=SUPA))
o.append(er.lsp(2, er.find("createSignedUrl"), 2, AUTH))
o.append(pending(1200, 196, 624, 700, "orders_receipts.png", "localhost:3000/orders", "내 주문 목록 아래 영수증 올리기 칸과 영수증 링크 둘, 링크 옆 '60초 동안 열려요'"))
o.append(why("list(폴더): 그 폴더의 파일 목록을 줘요. 정책이 허락한 줄만 보여요."))
W("p3orders", o, "/orders 아래에 영수증 칸을 붙였어요. ReceiptForm은 관리자 화면처럼 파일 칸과 Server Action이에요. 경로는 로그인한 사람의 아이디 폴더 아래에 올린 시각으로 지어요. Receipts는 서버 컴포넌트예요. 내 폴더를 list해서 파일 목록을 받고, 파일마다 60초짜리 서명 주소를 만들어 링크로 보여 줘요. 페이지를 열 때마다 새 주소를 만드니, 1분이 지나면 새로고침하면 돼요. 화면에서 영수증을 올리고 링크 둘을 받아 200으로 열리는 것까지, b 계정에서는 목록이 비어 있는 것까지 JS 없이 보내는 폼으로 실제로 확인했어요." + PRET + PEND)

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "공개 버킷은 주소가 열쇠, 비공개 버킷은 정책이 열쇠예요")
rows = [["주소", M("/object/public/…"), M("/object/sign/…?token=…")],
        ["누가 읽어요", "주소를 아는 누구나", "정책이 허락한 사람, 서명 주소를 받은 사람"],
        ["주소 수명", "계속 열려요", "정한 초가 지나면 400"],
        ["만드는 함수", M("getPublicUrl (await 없음)"), M("createSignedUrl (await)")],
        ["오늘 쓴 곳", "menu-images, 메뉴 사진", "receipts, 영수증"]]
o.append(grid(96, 210, ["", "공개 버킷", "비공개 버킷"], rows, [300, 714, 714], 27, 96, attrs=STAGGER(1)))
o.append(caption(860, "올리기는 둘 다 insert 정책이 막아요. 다른 건 읽는 길뿐이에요.", 2, SUB, 30))
W("cmp1", o, "두 버킷을 나란히 놓았어요. 공개 버킷은 /object/public/ 주소를 아는 누구나 읽고, 주소는 계속 열려요. 비공개 버킷은 select 정책이 허락한 사람만 읽고, 다른 사람에게 보여 줄 때는 몇 초짜리 서명 주소를 만들어요. 공개 주소는 글자만 이어 붙이니 await가 없고, 서명 주소는 Supabase가 확인하니 await가 있어요. 올리기는 둘 다 insert 정책이 막아요.")

o = [sec("cmp2")] + head(P4, "같은 이름에 덮어쓰기보다 새 이름으로 올려요")
eu = ed("upsert", "app/admin/menus/actions.ts", left=96, top=196, w=860, fs=21, a=14, b=20, path="upsert로 덮어쓰기")
o.append(eu.html())
o.append(eu.lsp(1, eu.find("upsert"), bar=OR))
rows = [("cmd", "같은 이름 다시"), ("err", f'"{U["duplicate"]["message"]}" {U["duplicate"]["statusCode"]}'),
        ("cmd", "upsert: true, insert 정책만"), ("err", f'"{U["upsert_insert_only"]["message"]}"'),
        ("cmd", "update, select 정책까지 더하면"), ("ok", "올라가요"),
        ("cmd", "그런데 /menu의 사진은"), ("err", "X-Nextjs-Cache: HIT, 예전 사진 그대로")]
th, hh, tc = term(96, 196 + eu.h + 24, 860, rows, 20, "덮어쓰기에서 본 것", attrs=rise(2))
o.append(th)
ef2 = ed("final", "app/admin/menus/actions.ts", left=1000, top=196, w=824, fs=21, a=14, b=20, path="새 이름으로 올리기")
o.append(ef2.html())
o.append(ef2.lsp(3, ef2.find("Date.now"), bar=BRW))
o.append(note(1000, 196 + ef2.h + 30, 824, "이름이 매번 달라서 겹칠 일이 없고 정책도 insert 하나예요. 대신 지난 사진은 버킷에 남아요.", INK, 26, fade(3)))
fin = RES["psql"]["final"].split("\n")
k1 = next(k for k, l in enumerate(fin) if "bucket_id" in l)
th2, hh2, tc2 = term(1000, 196 + ef2.h + 150, 824, [("out", l) for l in fin[k1 + 2:k1 + 9]], 18, "psql · storage.objects (menu-images)", attrs=rise(4))
o.append(th2)
W("cmp2", o, "처음에는 메뉴 번호만으로 1.png 같은 이름을 쓰고 덮어쓰려 했어요. 같은 이름으로 다시 올리면 The resource already exists, 409가 와요. upsert: true를 주면 덮어쓰는데, insert 정책만으로는 RLS 오류였어요. update와 select 정책까지 더하니 올라갔어요. 그런데 Storage에는 새 사진이 들어갔는데 Next의 이미지 최적화가 예전 사진을 캐시에서 그대로 줬어요(X-Nextjs-Cache: HIT, 바이트가 같았어요). 공개 주소에도 max-age=3600이 붙어 있어요. 그래서 올릴 때마다 시각을 붙여 새 이름으로 올려요. 정책은 insert 하나면 되고 주소가 바뀌니 캐시 걱정이 없어요. 대신 지난 사진은 버킷에 남아요. 오른쪽 아래가 그 목록이에요. 지우려면 remove와 delete 정책이 필요한데, 오늘은 다루지 않아요." + PRET + LOCAL)

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "new row violates row-level security policy는 정책 문제예요")
th, hh, tc = term(96, 196, 1728, [("cmd", "로그아웃 상태에서 upload")] + err_rows(U["anon"]) + [("cmd", "로그인했지만 정책 없이 upload")] + err_rows(U["no_policy"]) + [("cmd", "남의 폴더에 영수증 upload")] + err_rows(R["other_folder"]), 24, "같은 문장, 세 가지 경우")
o.append(th)
for k, i in enumerate((1, 4, 7)):
    o.append(underline(k + 1, 96 + 24 + tw('message: "', 24), 96 + 24 + tw('message: "new row violates row-level security policy', 24), tc(i) + 20, ERRC, 5))
o.append(caption(196 + hh + 50, "확인 순서: 로그인했나요 → 그 버킷의 insert 정책이 있나요 → 경로가 정책 조건에 맞나요", 4, INK, 30))
W("er1", o, "Storage에서 가장 자주 보는 오류예요. 로그아웃 상태에서 올려도, 로그인했지만 정책이 없어도, 정책은 있지만 남의 폴더에 올려도 같은 문장이 와요. new row violates row-level security policy는 storage.objects에 줄을 넣는 것을 정책이 막았다는 뜻이에요. 위에서부터 확인해요. 헤더에 이메일이 보이는지, 대시보드 Storage의 Policies에 그 버킷의 insert 정책이 있는지, 올리는 경로가 정책의 조건, 예를 들어 첫 폴더가 내 아이디인지 봐요." + LOCAL)

o = [sec("er2")] + head(P5, "next/image에 허락하지 않은 주소를 주면 페이지가 깨져요")
msg = NX["unconfigured_host"].split("\n")
th, hh, tc = term(96, 196, 1728, [("cmd", "npm run dev   # images 설정 없이 /menu 열기"), ("err", msg[0][:95]), ("err", "  " + msg[0][95:]), ("dim", msg[1])], 22, "npm run dev 터미널")
o.append(th)
o.append(ring(1, 96 + 24 + tw("  on `next/image`, ", 22) - 4, tc(2) - 22, tw('hostname "127.0.0.1" is not configured', 22) + 8, 44, ERRC))
eh = ed("final", "next.config.ts", left=96, top=196 + hh + 50, w=1100, fs=24, a=6, b=13, path="고친 next.config.ts")
o.append(eh.html())
o.append(eh.tint(2, 0, 7, BRW))
o.append(note(1250, 196 + hh + 60, 574, "클라우드에서는 hostname 자리에 프로젝트 주소(…supabase.co)가 나와요.", SUB, 26))
o.append(note(1250, 196 + hh + 220, 574, "브라우저에는 Next의 빨간 오류 창이 떠요.", GRAY, 24))
o.append(pending(1250, 196 + hh + 300, 574, 300, "e_host-overlay.png", "localhost:3000/menu", "Invalid src prop 오류 창"))
W("er2", o, "images.remotePatterns 없이 사진 주소를 Image에 넣으면 페이지를 그리다 멈춰요. 터미널에 Invalid src prop, hostname is not configured under images in your next.config.js가 찍혀요. 사진이 안 나오는 게 아니라 페이지가 깨지니 놀라지 말고 next.config.ts를 열어요. remotePatterns에 Supabase 공개 파일 주소를 더하고 저장하면 개발 서버가 스스로 다시 켜져요." + LOCAL + PEND)

o = [sec("er3")] + head(P5, "1MB가 넘는 사진은 Server Action이 받기 전에 막아요")
bl = NX["body_limit"].split("\n")
th, hh, tc = term(96, 196, 1728, [("cmd", "2MB 사진을 /admin/menus에서 올리기")] + [("err", bl[0]), ("dim", bl[1][:100]), ("dim", "  " + bl[1][100:]), ("err", "  statusCode: 413")], 22, "npm run dev 터미널")
o.append(th)
o.append(ring(1, 96 + 24 - 6, tc(1) - 22, tw("⨯ Error: Body exceeded 1 MB limit.", 22) + 12, 44, ERRC))
o.append(caption(196 + hh + 50, "Server Action은 기본으로 1MB까지만 받아요. Storage까지 가지도 않아요.", 2, INK, 32))
o.append(note(96, 196 + hh + 140, 1728, "고치는 길은 둘이에요. 사진을 줄여서 올리거나, next.config.ts의 experimental.serverActions.bodySizeLimit을 늘려요. 클라우드 무료 플랜은 파일 하나에 50MB까지예요.", SUB, 28, fade(3)))
W("er3", o, "휴대폰으로 찍은 사진은 2, 3MB가 흔해요. 2MB 파일을 관리자 화면에서 올렸더니 터미널에 Body exceeded 1 MB limit, statusCode 413이 찍히고 요청이 500으로 끝났어요. Server Action은 기본으로 요청 크기를 1MB까지만 받아요. 파일이 Storage에 가기도 전에 Next가 막은 거예요. 사진을 줄여서 올리거나 next.config.ts에서 bodySizeLimit을 늘려요. Storage 쪽에도 한도가 있어요. 클라우드 무료 플랜은 파일 하나에 50MB까지예요. 버킷마다 크기와 파일 종류를 더 좁게 정할 수도 있어요." + LOCAL)

# =====================================================================================================================
# Part 6: real use
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "사장님은 사진을 올리고, 손님은 메뉴에서 바로 봐요")
o.append(pending(96, 196, 840, 700, "admin_done.png", "localhost:3000/admin/menus", "사진 넷을 올린 뒤의 관리자 화면"))
o.append(pending(984, 196, 840, 700, "menu_photos.png", "localhost:3000/menu", "로그아웃 상태의 /menu. 카드마다 사진이 보여요"))
o.append(arrow(940, 546, 980, 546, DATA, 1, 5, 16))
o.append(caption(930, "올리기 → image_path 저장 → revalidatePath(\"/menu\") → 다음 방문에 새 사진", 2, SUB, 28))
W("rt1", o, "실제 흐름을 이어서 봐요. 사장님이 관리자 화면에서 사진을 고르고 올리기를 누르면, Server Action이 버킷에 올리고 menus의 image_path를 바꾼 뒤 revalidatePath로 /admin/menus와 /menu를 새로 그리게 해요. 손님은 로그인하지 않아도 /menu에서 사진을 봐요. 메뉴 읽기 정책과 공개 버킷 덕분이에요. 화면 넷에 사진을 올리고 /menu HTML에 사진 주소가 들어간 것까지는 브라우저 없이 확인했어요." + PEND)

o = [sec("rt2")] + head(P6, "손님은 자기 영수증만 보고, 링크는 1분 뒤 닫혀요")
o.append(pending(96, 196, 840, 620, "orders_receipts.png", "localhost:3000/orders", "a@example.com의 내 주문과 영수증 링크"))
o.append(pending(984, 196, 840, 620, "receipt_expired.png", "localhost:3000/… (서명 주소)", "61초 뒤 같은 링크를 연 화면. InvalidJWT 글자"))
rows = [("cmd", "python3 app_flow.py   # b@example.com으로 /orders"), ("out", "b sees: []")]
th, hh, tc = term(96, 850, 1728, rows, 22, "같은 화면, 다른 사람", attrs=rise(1))
W("rt2", o + [th], "손님 쪽 흐름이에요. 주문한 사람은 /orders에서 영수증을 올리고, 링크를 누르면 영수증이 열려요. 같은 화면을 b 계정으로 열면 영수증 목록이 비어 있어요. 폴더 정책이 a의 파일을 b에게 아예 보여 주지 않아요. 링크를 복사해 두었다가 1분 뒤에 열면 InvalidJWT가 와요. 다시 보려면 /orders를 새로고침해서 새 링크를 받아요." + PEND)

o = [sec("rt3")] + head(P6, "어떤 파일을 공개 버킷에 둘까요?")
items = [("메뉴 사진", "공개", "손님 누구나 봐야 해요", BRW), ("프로필 사진", "공개", "다른 사람에게 보여 주려고 올려요", BRW), ("영수증", "비공개", "주문한 사람만 봐요", AUTH), ("계약서", "비공개", "당사자만, 서명 주소로 잠깐", AUTH)]
for k, (t, ans, why_, c) in enumerate(items):
    x = 96 + k * 440
    o.append(nbox(x, 260, 400, 160, t, INK, None, None, fs=38))
    o.append(p(f"position:absolute;left:{x}px;top:470px;width:400px;text-align:center;font-size:44px;font-weight:900;color:{c}", ans, rise(k + 1)))
    o.append(p(f"position:absolute;left:{x}px;top:550px;width:400px;text-align:center;font-size:26px;line-height:1.45;color:{SUB};word-break:keep-all", e(why_), rise(k + 1)))
o.append(caption(760, "주소가 새어 나가도 괜찮은가? 괜찮으면 공개, 아니면 비공개예요.", 5, INK, 34))
W("rt3", o, "파일을 올릴 때마다 공개로 둘지 비공개로 둘지 정해요. 기준은 하나예요. 주소가 남에게 새어 나가도 괜찮은가. 메뉴 사진은 어차피 손님 모두가 보니 공개예요. 프로필 사진도 보통 남에게 보여 주려고 올리니 공개로 많이 둬요. 영수증에는 주문 내용과 금액이 있으니 비공개예요. 계약서는 당연히 비공개이고, 보여 줄 때도 짧은 서명 주소로 줘요. 한 번 학생들에게 먼저 물어본 뒤 하나씩 열어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
o = [sec("trouble", bg="#FFFFFF")] + head("막힐 때", "막힐 때 보는 표")
rows = [[M("new row violates row-level security policy"), "로그아웃, insert 정책 없음, 경로가 조건과 다름"],
        [M("The resource already exists"), "같은 이름에 다시 올림. 이름에 Date.now()를 붙여요"],
        [M("Invalid key: 메뉴.png"), "경로에 한글. 코드가 지은 이름을 써요"],
        [M("update가 [] 를 돌려줌"), "menus에 update 정책이 없어요"],
        [M('hostname "…" is not configured'), "next.config.ts의 images.remotePatterns"],
        [M("hostname resolved to private IP"), "로컬 스택(127.0.0.1)에서만. 아래 노트"],
        [M("Body exceeded 1 MB limit."), "사진을 줄이거나 bodySizeLimit"],
        [M('"exp" claim timestamp check failed'), "서명 주소 시간이 지났어요. 새로고침"]]
o.append(grid(96, 196, ["보이는 것", "확인할 곳"], rows, [960, 768], 23, 78))
W("trouble", o, "막힐 때 보는 표예요. 대부분 정책 문제예요. RLS 문장이 보이면 로그인, insert 정책, 경로 순서로 봐요. update가 빈 배열을 돌려주면 menus의 update 정책이 없는 거예요. 로컬 Supabase 스택으로 연습하는 사람만 hostname resolved to private IP를 볼 수 있어요. Next 16은 127.0.0.1 같은 내부 주소의 사진을 최적화하지 않아요. 연습용 컴퓨터에서만 next.config.ts의 images에 dangerouslyAllowLocalIP: true를 더해요. 클라우드 프로젝트는 해당이 없어요.")

o = [sec("recap")] + head("정리", "오늘 만든 것")
items = [("버킷 둘", "menu-images 공개, receipts 비공개", SUPA), ("정책 셋", "메뉴 사진 insert, 영수증 insert·select(내 폴더)", AUTH), ("menus.image_path", "경로 한 줄과 update 정책", DATA),
         ("/admin/menus", "파일 칸, uploadPhoto, 새 이름", NXS), ("MenuCard", "getPublicUrl과 next/image", BRW), ("/orders", "list와 createSignedUrl(path, 60)", AUTH)]
o.append(f'<div{STAGGER(1)} style="position:absolute;left:96px;top:220px;width:1728px;height:640px">')
for k, (t, s, c) in enumerate(items):
    x, y = (k % 2) * 884, (k // 2) * 210
    o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:180px;border-bottom:2px solid {LINE};display:flex;flex-direction:column;justify-content:center;gap:10px">'
             + p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{c}", e(t)) + p(f"font-size:28px;color:{SUB}", e(s)) + '</div>')
o.append('</div>')
o.append(caption(900, "다음 챕터에서는 지금까지 만든 카페를 배포해요.", 2, INK, 30))
W("recap", o, "오늘 만든 것을 모았어요. 버킷 둘을 만들고 정책 셋을 걸었어요. menus에 image_path 칸과 update 정책을 더했고, 관리자 화면에서 사진을 올리면 MenuCard가 공개 주소로 그려요. 영수증은 내 폴더에만 올라가고, /orders가 60초짜리 서명 주소로 보여 줘요. 파일은 버킷, 경로는 표, 누가 무엇을 하는지는 정책이 정해요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Storage를 쓸 때 쓰는 줄")
CA = [("올리기", 'await supabase.storage\n  .from("menu-images")\n  .upload(`${id}-${Date.now()}.${ext}`, file);'),
      ("공개 주소", 'supabase.storage.from("menu-images")\n  .getPublicUrl(path).data.publicUrl'),
      ("서명 주소", 'await supabase.storage.from("receipts")\n  .createSignedUrl(path, 60);'),
      ("목록", 'await supabase.storage.from("receipts").list(userId);')]
CB = [("정책", "on storage.objects for insert to authenticated\nwith check (bucket_id = 'menu-images')"),
      ("내 폴더", "(storage.foldername(name))[1]\n  = (select auth.uid())::text"),
      ("next.config", "images: { remotePatterns: [\n  new URL(`${URL}/storage/v1/object/public/**`) ] }")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for a_, b_ in rows:
        hh = 50 + 31 * (b_.count("\n") + 1)
        body = light(b_) if a_ not in ("정책", "내 폴더") else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:31px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "supabase-js", SUPA, CA, 900)
o += sheet(1050, "정책과 설정", AUTH, CB, 774)
W("cheatsheet", o, "Storage를 쓸 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 supabase-js의 네 함수예요. upload, getPublicUrl, createSignedUrl, list. 오른쪽은 SQL 정책의 모양, 내 폴더 조건, next.config.ts의 images 설정이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", DATA, "가장 작은 예제", "min1", "min4"), ("Search", NXS, "하나씩 보기", "p3path", "p3orders"),
         ("Clock", AUTH, "비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3path"}
SECTIONS["p4"] = {"description": "비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "p3path", "p3col", "p3url", "p3img", "p3admin", "p3private", "p3signed",
        "p3folder", "p3orders", "cmp1", "cmp2", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 사진을 public 폴더나 표 칸에 넣으면 생기는 일과 큰 그림이에요. 2파트는 공개 버킷을 만들고 정책 없이 막힌 뒤 정책 하나로 올리고 공개 주소로 열어요. 3파트는 파일 이름, image_path와 update 정책, getPublicUrl, next/image 설정, 관리자 화면, 비공개 버킷과 서명 주소, 내 폴더 정책, /orders의 영수증을 하나씩 봐요. 4파트는 공개와 비공개, 덮어쓰기와 새 이름을 비교하고, 5파트는 자주 나는 오류 셋이에요. 6파트는 사장님과 손님의 실제 흐름, 무엇을 공개로 둘지 골라 봐요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "Supabase 4: Storage", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
