import re
# Slides of deck 119. Run through gen.py, which defines the helpers and loads tools/out/res.json.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
T = RES["t"]
LOG = RES["logs"]
TX = RES["texts"]
CL = RES["claims"]
HOST = "localhost:3000"
UID_A = CL["user_id"]


def tl(name):
    """lines of a captured text file, without empty lines at the end"""
    return T[name].rstrip("\n").split("\n")


def li(f, n):
    """index in an editor box of file line n"""
    return n - f.start


def up(html_, order):
    """give the outer div of a box a rise build"""
    return html_.replace('<div style="position:absolute', f'<div{rise(order)} style="position:absolute', 1)


def panel(x, y, w, h, title, color, order=None, sub=None):
    at = rise(order) if order else ""
    s = (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {color}">'
         + p(f"position:absolute;left:26px;top:16px;font-size:30px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"position:absolute;left:26px;top:60px;font-size:22px;color:{SUB};white-space:nowrap", sub)
    return s + '</div>'


def pill(x, y, w, text, color, order=None, fs=24, mono=True, h=56):
    at = rise(order) if order else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:12px;border:3px solid {color};background:#FFFFFF;"
             f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};line-height:{h - 6}px;text-align:center;white-space:nowrap", text, at)


def flag(x, y, text, color, order=None, size=24):
    """a small filled label (잘못된 예, 118 and the like)"""
    at = fade(order) if order else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;padding:4px 16px;border-radius:8px;background:{color};color:#FFFFFF;font-size:{size}px;font-weight:900;white-space:nowrap", e(text), at)


def short(uid):
    return uid[:6] + "…"


def http(lines):
    """curl -i output: the status line and the body, as terminal rows"""
    out = []
    for l in lines:
        if l.startswith("HTTP/"):
            out.append(("ok" if " 20" in l else ("warn" if " 30" in l else "err"), l))
        elif l.startswith("{"):
            out.append(("out", l))
    return out


def section(txt, name):
    """the part of a curl-*.txt file under '## name'"""
    parts = re.split(r"## (.+)\n", txt)
    d = {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    return d[name].strip("\n").split("\n")


def jcut(s, n):
    return s if len(s) <= n else s[:n - 1] + "…"


def seq_arrow(x1, x2, y, color, text, order, dash=False, above=True, size=24, mono=True):
    """a message arrow between two lifelines with its label above it"""
    out = [arrow(x1, y, x2, y, color, order, 5, 18, dash=dash)]
    out.append(label((x1 + x2) / 2, y - 30 if above else y + 30, text, color, order, size, mono))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Firebase 3강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">로그인 (Auth)</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">Firebase Auth로 가입하고 로그인해요<br>보안 규칙이 내 주문만 읽게 해요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "웹 SDK · 로그인"), ("Next 서버", "#7FA6F2", "__session 쿠키 · Admin SDK"), ("Firebase", "#5FC6CF", "Auth · orders 규칙")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3", submono=False))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#5FC6CF", 3 + k, 5, 20))
W("cover", cov, "오늘은 카페 앱에 Firebase Authentication으로 로그인을 붙이고, 로그인한 손님이 자기 주문만 보게 만들어요. 2강에서 메뉴를 Firestore로 옮겼고, 서버는 Admin SDK로, 브라우저는 웹 SDK로 Firestore를 불렀어요. 오늘도 그 나눔을 그대로 써요. 로그인은 브라우저의 웹 SDK가 하고, 서버는 세션 쿠키로 누가 왔는지 확인해요. 주문은 orders 컬렉션에 서버가 쓰고, 내 주문은 브라우저가 읽는데 보안 규칙이 내 것만 허락해요. Supabase 3강에서 Supabase로 만든 내 주문과 같은 기능이라 끝에서 둘을 비교해요. 이 덱은 수업 내용을 복습하도록 정리했어요. 화면과 출력은 모두 Firebase 에뮬레이터에 붙여 실제로 돌린 결과예요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "주문한 사람이 둘 다 민수예요")
wc = win(96, 196, 860, "why-cart-before", HOST + "/cart", 60, 420)
o.append(wc.html())
o.append(outline(1, *wc.rect(40, 335, 383, 41), ERRC))
wo = win(1000, 196, 824, "why-orders", HOST + "/orders", 60, 360)
o.append(up(wo.html(), 2))
o.append(outline(3, *wo.rect(20, 200, 920, 140), ERRC))
o.append(caption(760, "이름은 누구나 아무렇게나 적어요. 주문 현황은 누구나 모든 주문을 봐요", 4, INK, 30))
o.append(caption(850, "오늘의 목표: 로그인한 손님이 자기 주문만 보게 해요", 5, AUTH, 30))
W("why", o, "2강까지의 장바구니를 다시 열어 봐요. 주문할 때 받는 건 이름 칸 하나예요. 두 브라우저에서 각자 주문하면서 둘 다 이름에 민수를 적었어요. 오른쪽 주문 현황을 보면 1번도 민수, 2번도 민수예요. 실제로는 다른 두 사람인데 화면만으로는 가릴 수 없어요. 게다가 이 주문 현황은 아무나 열 수 있어서 남의 주문도 다 보여요. 그래서 오늘은 Firebase Authentication으로 로그인을 붙이고, 로그인한 손님이 자기 주문만 보게 만들어요." + SHOT)

o = [sec("big")] + head(P1, "로그인은 브라우저가, 확인은 서버가 해요")
XS = [330, 960, 1590]
for k, (t, c, sub) in enumerate([("브라우저", BRW, "웹 SDK (firebase/auth)"), ("Next 서버", NXS, "Admin SDK (firebase-admin)"), ("Firebase Auth", AUTH, "에뮬레이터 :9099")]):
    o.append(nbox(XS[k] - 230, 190, 460, 110, t, c, sub, None, fs=32, submono=False))
    o.append(f'<div style="position:absolute;left:{XS[k] - 2}px;top:300px;width:4px;height:600px;background:repeating-linear-gradient({c} 0 14px, transparent 14px 26px);opacity:.55"></div>')
o += seq_arrow(XS[0], XS[2], 380, BRW, "① 이메일, 비밀번호 · signInWithEmailAndPassword", 1, size=22)
o += seq_arrow(XS[2], XS[0], 460, AUTH, "② ID 토큰", 1, size=22)
o += seq_arrow(XS[0], XS[1], 560, BRW, "③ POST /api/session { idToken }", 2, size=22)
o += seq_arrow(XS[1], XS[2], 640, NXS, "④ createSessionCookie", 3, size=22)
o += seq_arrow(XS[1], XS[0], 720, NXS, "⑤ Set-Cookie: __session (httpOnly, 5일)", 3, size=22)
o += seq_arrow(XS[0], XS[1], 820, BRW, "⑥ 다음 요청부터 쿠키가 따라가요", 4, size=22)
o += seq_arrow(XS[1], XS[2], 880, NXS, "verifySessionCookie(…, true) → uid", 4, dash=True, size=22)
o.append(why("서버는 쿠키만 보고 누구인지 알아요. 비밀번호는 서버를 지나가지 않아요", 5))
W("big", o, "오늘 만들 흐름이에요. 세로선 셋은 브라우저, Next 서버, Firebase Auth예요. 첫째, 로그인 화면에서 웹 SDK의 signInWithEmailAndPassword가 이메일과 비밀번호를 Firebase Auth에 보내요. 둘째, 맞으면 Auth가 ID 토큰을 돌려줘요. 오래 쓰지 않는 짧은 토큰이에요. 셋째, 브라우저는 이 ID 토큰을 우리 서버의 /api/session에 POST로 보내요. 넷째, 서버는 Admin SDK의 createSessionCookie로 ID 토큰을 세션 쿠키로 바꿔요. 다섯째, 그 값을 __session이라는 httpOnly 쿠키로 5일짜리로 내려 줘요. 그다음부터는 브라우저가 요청할 때마다 쿠키가 따라가고, 서버는 verifySessionCookie로 쿠키를 확인해서 uid를 꺼내요. 비밀번호는 브라우저와 Auth 사이에서만 오가고 우리 서버는 보지 않아요. 색은 끝까지 같아요. 브라우저 초록, Next 서버 파랑, Firestore 주황, 보안 규칙 보라, 로그인과 Auth 청록, 오류 빨강이에요. 세션 쿠키 흐름은 firebase.google.com/docs/auth/admin/manage-cookies를 2026년 12월에 본 기준이에요.")

o = [sec("big2")] + head(P1, "로그인 상태가 두 곳에 있어요")
idb = TX["idb"][0]
o.append(panel(96, 196, 840, 560, "웹 SDK의 로그인", BRW, None, "브라우저 IndexedDB · firebaseLocalStorageDb"))
o.append(p(f"position:absolute;left:126px;top:300px;width:780px;font-family:{MONO};font-size:24px;font-weight:700;color:{BRW};white-space:nowrap", e(idb["key"])))
rws = [("uid", e(short(idb["uid"]))), ("email", e(idb["email"])), ("stsTokenManager", "accessToken · refreshToken")]
o.append(rows_table(126, 360, 780, [("", 300), ("", 480)], rws, 24, 70, 20, {(k, 0): BRW for k in range(3)}, mono_cols=(0, 1)))
o.append(say(126, 600, 780, "웹 SDK가 Firestore에 갈 때 이 토큰을 실어요. 보안 규칙의 request.auth가 이것이에요", INK, 26))
ck = TX["cookies_a"][0]
o.append(panel(984, 196, 840, 560, "세션 쿠키", NXS, 2, "브라우저 쿠키 · 서버가 만들어 줌"))
rws = [("이름", e(ck["name"])), ("httpOnly", "true"), ("유효 기간", "5일")]
o.append(f'<div{rise(2)}>' + rows_table(1014, 360, 780, [("", 300), ("", 480)], rws, 24, 70, 20, {(k, 1): NXS for k in range(3)}, mono_cols=(1,)) + '</div>')
o.append(say(1014, 600, 780, "Next 서버의 getUser가 이 쿠키로 누구인지 확인해요. 주문을 넣고 /my-orders를 지켜요", INK, 26, 2))
o.append(caption(800, "로그아웃은 둘 다 지워요: 웹 SDK의 signOut과 서버의 DELETE /api/session", 3, INK, 30))
o.append(why("Firestore 규칙은 웹 SDK의 토큰을, 우리 서버는 쿠키를 봐요. 그래서 둘 다 있어요", 4))
W("big2", o, "로그인하고 나면 로그인 상태가 두 곳에 생겨요. 왼쪽은 웹 SDK가 브라우저의 IndexedDB에 저장한 로그인이에요. 실제로 a로 가입한 뒤 열어 보면 firebase:authUser로 시작하는 키에 uid, email, 그리고 stsTokenManager 안에 accessToken과 refreshToken이 있어요. 웹 SDK는 Firestore에 갈 때 이 토큰을 실어 보내고, 보안 규칙은 그것을 request.auth로 읽어요. 오른쪽은 우리 서버가 내려 준 __session 쿠키예요. httpOnly라 자바스크립트는 못 읽고, 5일 동안 써요. 서버 쪽 코드는 이 쿠키만 봐요. 둘이 하는 일이 달라서 둘 다 있어요. 그래서 로그아웃할 때도 둘 다 지워야 해요. 둘이 어긋나면 무슨 일이 생기는지는 6파트에서 봐요. 토큰 값은 싣지 않았어요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "로그인 방법을 켜요", BL)
o.append(steps_card(96, 196, 900, 640, "클라우드 프로젝트는 콘솔에서 두 가지를 켜요", [
    (f"왼쪽 메뉴에서 {ui('Security')} > {ui('Authentication')}을 열어요", None),
    (f"{ui('Sign-in method')}(로그인 방법) 탭을 눌러요", None),
    (f"{ui('Email/password')}(이메일/비밀번호)를 켜고 {ui('Save')}를 눌러요", None),
    (f"{ui('Google')}도 켜고 {ui('Save')}(저장)를 눌러요", None)],
    ("왼쪽 메뉴가 한국어로 보이면 공식 문서의 링크 주소로 바로 열어요", "console.firebase.google.com/project/_/authentication/providers"), FSC, 29))
fj = ed("f119", "firebase.json", 1040, 196, 784, 22)
o.append(up(fj.html(), 1))
o.append(fj.tint(2, li(fj, 6), 1, AUTH, 0.3))
em = LOG["emu-f119"]
i0 = next(i for i, l in enumerate(em) if l.startswith("│ Emulator"))
tab = [l for l in em[i0:i0 + 6] if not l.startswith(("┌", "├", "└"))]
rows = [("cmd", "npx firebase emulators:start --project demo-next-cafe")] + [("out", l) for l in tab]
th, thh, cy = term(1040, 196 + fj.h + 30, 784, rows, 17, "터미널 · ~/next-cafe")
o.append(up(th, 2))
o.append(tint(3, 1056, cy(1 + next(i for i, l in enumerate(tab) if "Authentication" in l)) - 13, 752, 27, AUTH, 0.35))
o.append(why("에뮬레이터는 콘솔 설정 없이 이메일 가입을 받아요. 연습은 에뮬레이터로 해요", 4))
W("min1", o, "Firebase에서 로그인을 쓰려면 먼저 어떤 방법으로 로그인할지 켜야 해요. 클라우드 프로젝트라면 Firebase 콘솔의 Security 아래 Authentication 메뉴, Sign-in method 탭에서 Email/password와 Google을 각각 켜고 저장해요. 메뉴 이름은 영문 콘솔 기준이에요. 왼쪽 메뉴가 한국어로 보이면 칸 아래의 주소로 Sign-in method 탭을 바로 열어요. 문서가 쓰는 링크 주소예요. 괄호 안의 한국어 이름은 한국어 문서에서 가져왔어요. 그 문서는 AI가 번역한 글이라 콘솔의 글자와 다를 수 있어요. 오늘 실습은 1강부터 쓴 에뮬레이터로 해요. firebase.json의 emulators에 auth 9099번이 있어서, emulators:start를 하면 Firestore와 함께 Authentication 에뮬레이터가 떠요. 에뮬레이터는 콘솔 설정 없이 바로 이메일 가입을 받아요. 실제로 그렇게 가입했어요. 명령 뒤의 --project demo-next-cafe는 앱의 프로젝트 ID와 맞추는 옵션이에요. 빼면 다른 이름으로 켜져요. 콘솔에서 누르는 순서는 firebase.google.com/docs/auth/web/password-auth를 2026-12-23에 본 기준이에요." + TERM)

o = [sec("min2")] + head(P2, "브라우저와 서버에 Auth를 하나씩 만들어요", BL)
fc = ed("f119", "lib/firebase/client.ts", 96, 184, 1100, 18, 13, 24)
o.append(fc.html())
o.append(fc.lsp(1, li(fc, 16), 1, BRW))
o.append(tag(1230, fc.cy(li(fc, 16)), "브라우저의 Auth", BRW, 1, 26))
o.append(fc.lsp(2, li(fc, 22), 1, AUTH))
o.append(tag(1230, fc.cy(li(fc, 22)), "연습할 때는 9099번 에뮬레이터로", AUTH, 2, 26))
fa = ed("f119", "lib/firebase/admin.ts", 96, 184 + fc.h + 24, 1100, 18, 17, 19)
o.append(up(fa.html(), 3))
o.append(fa.tint(3, li(fa, 19), 1, NXS, 0.3))
o.append(tag(1230, fa.cy(li(fa, 19)), "서버의 Auth (Admin SDK)", NXS, 3, 26))
fe = ed("f119", ".env.example", 96, fa.top + fa.h + 24, 1100, 18, 20, 22)
o.append(up(fe.html(), 4))
o.append(fe.tint(4, li(fe, 22), 1, AUTH, 0.3))
o.append(tag(1230, fe.cy(li(fe, 22)), "서버의 Admin SDK도 에뮬레이터로", AUTH, 4, 26, w=590))
o.append(lspot_off(3))
o.append(why("두 SDK가 같은 프로젝트의 같은 사용자를 봐요. 하는 일만 달라요", 5))
W("min2", o, "1강과 2강에서 만든 두 파일에 Auth를 하나씩 더해요. 위는 브라우저용 lib/firebase/client.ts예요. getAuth로 브라우저의 Auth를 만들고, 에뮬레이터로 연습할 때는 connectAuthEmulator로 9099번에 붙여요. 주소는 http까지 써야 해요. disableWarnings는 에뮬레이터를 쓰는 중이라는 띠를 화면에 띄우지 않는 옵션이에요. 가운데는 서버용 lib/firebase/admin.ts의 마지막 두 줄이에요. 같은 서비스 계정 앱으로 adminAuth를 하나 더 만들어요. 아래는 .env.example에 새로 생긴 두 줄이에요. FIREBASE_AUTH_EMULATOR_HOST가 있으면 Admin SDK가 알아서 Auth 에뮬레이터로 가요. 연습할 때는 127.0.0.1:9099를 넣고, 배포에는 넣지 않아요. Firebase 문서는 에뮬레이터가 서명 없는 토큰을 만들기 때문에 이 값을 배포 환경에 두지 말라고 적어 둬요. firebase.google.com/docs/emulator-suite/connect_auth를 2026년 12월에 본 기준이에요." + PRET)

o = [sec("min3")] + head(P2, "LoginForm: 버튼마다 다른 로그인 함수를 불러요", BL)
fl = ed("f119", "components/LoginForm.tsx", 96, 184, 1180, 20, 69, 89, min_fs=20)
o.append(fl.html())
o.append(fl.boxw(1, li(fl, 72), "signInWithEmailAndPassword", BRW))
o.append(fl.boxw(2, li(fl, 78), "createUserWithEmailAndPassword", BRW))
o.append(fl.boxw(3, li(fl, 85), "signInWithPopup", BRW))
wl = win(1310, 184, 514, "login-page", HOST + "/login", 60, 360, x1=420)
o.append(wl.html())
o.append(say(1310, 184 + wl.h + 40, 514, "함수 셋 다 firebase/auth에서 와요. 셋 다 run()으로 감싸서 끝나면 같은 일을 해요", INK, 26, 4))
o.append(why("가입하기도 성공하면 바로 로그인된 상태가 돼요. 그래서 끝 처리가 같아요", 5))
W("min3", o, "로그인 화면의 클라이언트 컴포넌트예요. 이메일 칸과 비밀번호 칸 아래에 버튼이 셋 있어요. 로그인 버튼은 signInWithEmailAndPassword, 가입하기 버튼은 createUserWithEmailAndPassword, 구글로 로그인은 signInWithPopup에 GoogleAuthProvider를 넣어 불러요. 셋 다 firebase/auth에서 가져온 웹 SDK 함수예요. Firebase 문서에 따르면 가입에 성공하면 그 사람으로 바로 로그인돼요. 그래서 세 버튼 모두 run이라는 같은 함수로 감싸고, 로그인이 끝나면 같은 마무리를 해요. 그 마무리가 다음 장이에요. 구글 로그인은 6파트에서 따로 봐요. 오른쪽이 실제 /login 화면이에요." + PRET + SHOT)

o = [sec("min4")] + head(P2, "ID 토큰을 세션 쿠키로 바꿔요", BL)
ff = ed("f119", "components/LoginForm.tsx", 96, 184, 760, 20, 28, 41)
o.append(ff.html())
fr = ed("f119", "app/api/session/route.ts", 890, 184, 934, 20, 12, 24)
o.append(fr.html())
o.append(ff.tint(1, li(ff, 30), 1, BRW, 0.3))
o.append(ff.tint(2, li(ff, 31), 5, BRW, 0.2))
o.append(link(2, ff.left + ff.w - 20, ff.cy(li(ff, 34)), fr.left + 20, fr.cy(li(fr, 14)), BRW))
o.append(fr.lsp(3, li(fr, 14), 3, NXS))
o.append(fr.lsp(4, li(fr, 17), 7, NXS))
o.append(lspot_off(5))
o.append(say(96, ff.top + ff.h + 40, 760, "브라우저: getIdToken으로 ID 토큰을 꺼내 /api/session에 보내요", BRW, 26, 2))
o.append(say(890, fr.top + fr.h + 30, 934, "서버: createSessionCookie로 5일짜리 세션을 만들고 httpOnly 쿠키로 내려 줘요", NXS, 26, 5))
o.append(why("ID 토큰은 금방 끝나요. 오래 쓸 로그인은 서버가 만든 쿠키로 들고 다녀요", 5))
W("min4", o, "왼쪽은 LoginForm의 finish 함수예요. 로그인이 끝나면 user.getIdToken으로 ID 토큰을 꺼내고, fetch로 /api/session에 POST해요. 본문은 idToken 하나예요. 오른쪽이 그 요청을 받는 Route Handler예요. Next.js 14강에서 만든 route.ts 모양과 같아요. idToken이 없으면 400을 돌려줘요. 있으면 adminAuth.createSessionCookie에 넣고 expiresIn으로 5일을 줘요. 이 값은 밀리초라서 1000을 곱해요. Firebase 문서에 따르면 세션 쿠키 기간은 5분부터 2주까지 정할 수 있어요. 만들어진 값을 cookies().set으로 __session 쿠키에 담아요. maxAge는 초 단위 5일, httpOnly, secure, sameSite lax, path는 사이트 전체예요. ID 토큰이 이상하면 createSessionCookie가 실패해서 401을 돌려줘요. 쿠키 이름 __session은 Firebase Hosting이 지우지 않고 넘겨 주는 이름이라 많이 써요. 쿠키 옵션은 firebase.google.com/docs/auth/admin/manage-cookies 예제의 maxAge, httpOnly, secure에 sameSite와 path를 더했어요. 같은 예제에 있는 CSRF 토큰 확인과 5분 안에 로그인했는지 보는 auth_time 확인은 수업을 짧게 하려고 뺐어요. 실제 서비스에는 둘 다 넣는 편이 좋아요." + PRET)

o = [sec("min5")] + head(P2, "lib/auth.ts: 쿠키로 누구인지 확인해요", BL)
fu = ed("f119", "lib/auth.ts", 96, 184, 1100, 22)
o.append(fu.html())
o.append(fu.lsp(1, li(fu, 11), 1, NXS))
o.append(tag(1230, fu.cy(li(fu, 11)), "__session 쿠키를 읽어요", NXS, 1, 26))
o.append(fu.lsp(2, li(fu, 16), 1, AUTH))
o.append(tag(1230, fu.cy(li(fu, 15)), "true: 로그아웃시킨 세션도 걸러요", AUTH, 2, 26, w=590))
o.append(fu.lsp(3, li(fu, 17), 1, NXS))
o.append(tag(1230, fu.cy(li(fu, 17)) + 8, "uid와 이름만 돌려줘요", NXS, 3, 26))
o.append(fu.lsp(4, li(fu, 18), 3, ERRC))
o.append(tag(1230, fu.cy(li(fu, 20)), "가짜나 만료면 null", ERRC, 4, 26))
o.append(lspot_off(5))
o.append(why("서버 코드에서 사람은 getUser() 하나로만 확인해요. 고칠 곳이 한 곳이에요", 5))
W("min5", o, "서버 코드가 누가 왔는지 물을 때 부르는 함수예요. Supabase 3강의 getClaims와 같은 자리예요. 첫 줄 server-only로 서버에서만 쓰게 막아요. cookies에서 __session 값을 꺼내고, 없으면 null이에요. 있으면 adminAuth.verifySessionCookie로 확인해요. 두 번째 인자 true는 로그아웃시킨 세션인지도 확인하라는 뜻이에요. Firebase 문서에 따르면 이때 요청이 한 번 더 들어가지만, 비밀번호를 바꾸거나 계정을 막은 사람의 쿠키를 바로 거를 수 있어요. 6파트에서 실제로 해 봐요. 확인되면 uid와 이름을 돌려줘요. 이름이 없으면 이메일을, 그것도 없으면 손님을 써요. 쿠키가 가짜거나 기간이 지났으면 verifySessionCookie가 오류를 던지고, 그때도 null이에요." + PRET)

o = [sec("min6")] + head(P2, "proxy.ts: 쿠키가 없으면 로그인 화면으로", BL)
fp = ed("f119", "proxy.ts", 96, 184, 1100, 24)
o.append(fp.html())
o.append(fp.lsp(1, li(fp, 5), 3, NXS))
o.append(fp.lsp(2, li(fp, 10), 3, GRAY))
o.append(lspot_off(3))
rows = [("cmd", "curl -sI localhost:3000/my-orders"), ("warn", tl("curl-myorders.txt")[0]), ("out", tl("curl-myorders.txt")[1])]
th, thh, cy = term(96, 184 + fp.h + 40, 1100, rows, 24, "터미널 · 로그인하지 않고")
o.append(up(th, 3))
o.append(say(1240, 200, 584, "쿠키가 있는지만 봐요. 진짜인지는 확인하지 않아요", INK, 28, 4))
o.append(say(1240, 360, 584, "진짜인지는 getUser가 확인해요. 페이지와 주문 코드가 getUser를 다시 불러요", NXS, 26, 4, 400))
o.append(why("proxy는 모든 요청 앞에서 돌아요. 무거운 확인은 서버 코드에 둬요", 5))
W("min6", o, "proxy.ts는 Supabase 3강에서 본 것처럼 프로젝트 맨 위, package.json 옆에 둬요. 페이지보다 먼저 돌아요. 오늘 proxy가 하는 일은 하나예요. 요청에 __session 쿠키가 없으면 /login으로 보내요. matcher는 /my-orders 하나예요. 로그인하지 않고 curl로 /my-orders를 부르면 307과 location: /login이 와요. 이 proxy는 쿠키가 있는지만 봐요. 쿠키가 진짜인지, 기간이 남았는지는 보지 않아요. 진짜인지는 앞 장의 getUser가 확인해요. 그래서 주문을 넣는 코드는 proxy를 믿지 않고 getUser를 다시 불러요. Supabase 3강의 proxy는 요청마다 Supabase에 물어 세션을 새로 고쳤는데, 오늘 proxy는 그 일을 하지 않아요. 수업은 3000번 포트 기준으로 적었어요." + PRET + TERM)

o = [sec("min7")] + head(P2, "a@example.com으로 가입해요", BL)
ws = win(96, 184, 760, "signup-a", HOST + "/my-orders", 0, 200)
o.append(ws.html())
o.append(outline(1, *ws.rect(330, 15, 80, 30), AUTH))
calls = TX["signup_calls"]
rows = [("dim", "가입하기를 누른 뒤 브라우저가 보낸 요청")] + [("ok", jcut(c.replace("http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/", ":9099 … /v1/"), 60)) for c in calls]
th, thh, cy = term(900, 184, 924, rows, 21, "브라우저 네트워크 기록")
o.append(up(th, 2))
o.append(tint(3, 916, cy(3) - 15, 892, 31, NXS, 0.3))
wa = win(96, 184 + max(ws.h, thh) + 40, 1728, "emu-auth", "127.0.0.1:4000/auth", 230, 390)
o.append(up(wa.html(), 4))
o.append(outline(5, *wa.rect(745, 340, 290, 32), AUTH))
o.append(tag(96, wa.y + wa.h + 46, "a의 User UID: 이 값이 주문의 userId에 들어가요", AUTH, 5, 26, False))
o.append(why("가입에 성공하면 바로 로그인되니, 쿠키도 그때 생겨요", 5))
W("min7", o, "이제 /login에서 a@example.com과 6자 이상 비밀번호를 넣고 가입하기를 눌러요. 비밀번호는 화면에 적지 않았어요. 가입하자마자 로그인돼서 /my-orders로 넘어가고, 아직 주문이 없어요가 보여요. 이 화면은 다 만든 뒤에 찍었어요. 내 주문 페이지는 실습 9에서 만드니 지금은 404 화면이 나와요. 주소가 /my-orders로 바뀌면 로그인된 거예요. 위쪽 메뉴의 로그아웃은 14쪽에서 만들어요. 오른쪽 위는 그때 브라우저가 보낸 요청이에요. 처음 두 줄은 웹 SDK가 Auth 에뮬레이터에 보낸 요청이에요. accounts:signUp으로 가입하고 accounts:lookup으로 사용자 정보를 받아요. 세 번째 줄이 우리 서버의 /api/session이고 200이에요. 앞 장의 쿠키가 이때 생겨요. 아래는 에뮬레이터 UI의 Authentication 탭이에요. a와 b 두 계정이 보이고, 오른쪽 User UID가 이 사람의 번호예요. 곧 주문의 userId에 들어갈 값이에요. b는 3파트에서 가입해요. 클라우드에서는 콘솔의 Authentication 메뉴, 사용자 탭에서 같은 목록을 봐요." + SHOT + EMU)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("p3cookie")] + head(P3, "__session 쿠키를 열어 봐요", NXS)
exp_days = (CL["exp"] - CL["iat"]) / 86400
rws = [("name", e(ck["name"])), ("httpOnly", str(ck["httpOnly"]).lower()), ("secure", str(ck["secure"]).lower()), ("sameSite", e(ck["sameSite"])), ("path", e(ck["path"])), ("길이", f'{ck["len"]}자')]
o.append(say(96, 184, 800, "브라우저가 가진 쿠키 (Playwright로 읽은 값)", NXS, 26))
o.append(rows_table(96, 236, 800, [("", 260), ("", 540)], rws, 24, 62, 20, {(1, 1): NXS, (2, 1): NXS}, mono_cols=(0, 1)))
o.append(say(980, 184, 844, "쿠키 안의 claims (값을 풀어 본 것)", AUTH, 26, 1))
rws = [("user_id", e(short(CL["user_id"]))), ("email", e(CL["email"])), ("sign_in_provider", e(CL["firebase"]["sign_in_provider"])),
       ("exp − iat", f"{int(CL['exp'] - CL['iat'])}초 = {exp_days:g}일"), ("iss", e(CL["iss"].replace("https://", "").split("/")[0])), ("alg", e(RES["jwt_alg"]))]
o.append(f'<div{rise(1)}>' + rows_table(980, 236, 844, [("", 260), ("", 584)], rws, 24, 62, 20, {(0, 1): AUTH, (3, 1): AUTH, (5, 1): ERRC}, mono_cols=(0, 1)) + '</div>')
o.append(outline(2, 974, 236 + 52 * 0 + 62 * 3 - 4, 856, 70, AUTH))
o.append(outline(3, 974, 236 + 62 * 5 - 4, 856, 70, ERRC))
o.append(say(980, 680, 844, "에뮬레이터는 서명하지 않은 쿠키를 만들어요. 클라우드 프로젝트의 쿠키는 서명이 붙어요", ERRC, 26, 3))
o.append(caption(820, "user_id가 이 손님의 uid예요. 서버는 이 값으로 주문 주인을 정해요", 4, INK, 30))
o.append(why("httpOnly라 페이지의 자바스크립트는 이 쿠키를 읽지 못해요", 5))
W("p3cookie", o, "a로 가입한 뒤 브라우저의 쿠키를 꺼내 봤어요. 이름은 __session, httpOnly와 secure가 true, sameSite는 Lax, path는 사이트 전체예요. 값은 503자짜리 글이라 싣지 않았어요. 이 값은 JWT 모양이라 가운데를 풀면 claims가 나와요. 오른쪽이에요. user_id가 앞 장 에뮬레이터 UI의 User UID와 같은 값이고, email과 로그인 방법 password도 들어 있어요. exp에서 iat를 빼면 432000초, 정확히 5일이에요. route.ts에서 준 expiresIn이 그대로 들어갔어요. iss는 세션 쿠키를 만든 곳이 session.firebase.google.com이라는 뜻이에요. 마지막 alg가 none이에요. 에뮬레이터는 서명하지 않은 토큰을 만들기 때문이에요. 클라우드 프로젝트의 쿠키는 서명이 붙고, verifySessionCookie가 그 서명을 확인해요. 그래서 FIREBASE_AUTH_EMULATOR_HOST는 배포 환경에 절대 두지 않아요.")

o = [sec("p3nav")] + head(P3, "AuthNav: 위쪽 메뉴의 로그인 자리", NXS)
fn_ = ed("f119", "components/AuthNav.tsx", 96, 184, 1040, 20, 8, 30)
o.append(fn_.html())
o.append(fn_.lsp(1, li(fn_, 13), 1, BRW))
o.append(fn_.lsp(2, li(fn_, 16), 2, NXS))
o.append(lspot_off(3))
rows = [("dim", "로그아웃을 누른 뒤")] + [("ok", c) for c in TX["logout_calls"]] + [("out", "남은 쿠키: " + json.dumps(TX["logout_cookies"]))]
th, thh, cy = term(1180, 184, 644, rows, 22, "브라우저 기록")
o.append(up(th, 3))
wl2 = win(1180, 184 + thh + 30, 644, "after-logout", HOST + "/", 0, 200, x1=640)
o.append(up(wl2.html(), 4))
o.append(why("화면의 메뉴는 웹 SDK가 그려요. 서버를 기다리지 않아요", 5))
W("p3nav", o, "위쪽 메뉴 오른쪽의 로그인 자리예요. 클라이언트 컴포넌트예요. useEffect 안에서 onAuthStateChanged로 웹 SDK의 로그인 상태가 바뀔 때마다 user를 새로 넣어요. 그래서 가입하자마자 로그인 글자가 로그아웃으로 바뀌어요. 로그아웃 버튼은 두 가지를 해요. 웹 SDK의 signOut으로 브라우저의 로그인을 지우고, /api/session에 DELETE를 보내 서버의 쿠키를 지워요. 앞에서 본 두 곳을 모두 지우는 거예요. 오른쪽은 실제로 로그아웃을 누른 뒤의 기록이에요. DELETE /api/session이 204로 끝나고 남은 쿠키는 없어요. 홈으로 가면 메뉴가 다시 로그인이에요." + PRET + SHOT)

o = [sec("p3form")] + head(P3, "주문 폼에서 이름 칸을 지웠어요", NXS)
fo = ed("f118", "components/OrderForm.tsx", 96, 184, 900, 20, 43, 52, path="components › OrderForm.tsx (2강)")
o.append(fo.html())
o.append(fo.tint(1, 0, 9, ERRC, 0.22))
o.append(tag(96, fo.top + fo.h + 36, "3강에서 지운 줄이에요. actions.ts의 customer 검사도 지웠어요", ERRC, 1, 26, False, w=900))
wb = win(1040, 184, 784, "why-cart-before", HOST + "/cart (2강)", 250, 400, x1=560)
o.append(up(wb.html(), 2))
wn = win(1040, 184 + wb.h + 40, 784, "cart-anon", HOST + "/cart (3강)", 250, 460, x1=560)
o.append(up(wn.html(), 3))
o.append(outline(4, *wn.rect(40, 390, 180, 55), ERRC))
o.append(why("누가 주문하는지는 손님이 적는 값이 아니라 로그인에서 와요", 5))
W("p3form", o, "주문 폼부터 바꿔요. 왼쪽은 2강의 OrderForm에서 지운 줄들이에요. 주문하는 분 이름을 받던 customer 칸과 그 오류 표시예요. Server Action의 zod 검사에서도 customer를 뺐어요. 오른쪽 위가 2강, 아래가 3강의 장바구니예요. 이름 칸이 사라지고 주문하기 버튼만 남았어요. 로그인하지 않고 주문하기를 누르면 로그인하고 주문해 주세요와 로그인하러 가기 링크가 나와요. 이 메시지를 누가 보내는지 다음 장에서 봐요. 주문 현황 페이지 /orders와 OrderBoard 컴포넌트도 지웠어요. 남의 주문을 모두 보여 주던 화면이라서요." + PRET + SHOT)

o = [sec("p3action")] + head(P3, "placeOrder는 getUser부터 불러요", NXS)
fx = ed("f119", "app/cart/actions.ts", 96, 184, 1100, 20, 35, 55)
o.append(fx.html())
o.append(fx.lsp(1, li(fx, 40), 4, NXS))
o.append(fx.lsp(2, li(fx, 45), 1, GRAY))
o.append(fx.lsp(3, li(fx, 54), 1, AUTH))
o.append(lspot_off(4))
wca = win(1240, 184, 584, "cart-a", HOST + "/cart", 60, 300, x1=480)
o.append(up(wca.html(), 4))
o.append(say(1240, 184 + wca.h + 40, 584, "a로 로그인하고 아메리카노 2잔을 주문했어요", INK, 26, 4))
o.append(why("폼에는 메뉴와 수량만 있어요. user는 서버가 쿠키로 확인한 값이에요", 5))
W("p3action", o, "장바구니의 Server Action placeOrder예요. Next.js 19강에서 만든 모양에 맨 앞 네 줄이 생겼어요. 먼저 getUser로 쿠키를 확인하고, 사람이 없으면 로그인하고 주문해 주세요와 needLogin을 돌려줘요. 앞 장의 메시지와 링크가 여기서 나와요. 사람이 있으면 zod로 장바구니 내용을 검사해요. 이제 검사할 것은 items뿐이에요. 그리고 addOrder에 첫 인자로 user를 넘겨요. 예전에는 폼의 customer를 넘기던 자리예요. user의 uid와 이름은 쿠키를 서버가 확인해서 얻은 값이라 손님이 바꿀 수 없어요. 오른쪽은 a로 로그인해서 아메리카노 2잔을 주문한 실제 화면이에요. Next.js 14강의 POST /api/orders에도 같은 getUser 확인을 넣었어요." + PRET + SHOT)

o = [sec("p3data")] + head(P3, "주문은 orders 컬렉션에 uid와 함께 들어가요", NXS)
fd = ed("f119", "data/orders.ts", 96, 184, 1100, 19, 49, 64)
o.append(fd.html())
o.append(fd.tint(1, li(fd, 55), 2, AUTH, 0.3))
o.append(fd.tint(2, li(fd, 62), 1, FSC, 0.3))
doc = json.loads(T["orders-rest.json"])["documents"][0]
fld = doc["fields"]
rws = [("문서", "orders/" + doc["name"].split("/")[-1]), ("userId", e(short(fld["userId"]["stringValue"]))), ("customer", e(fld["customer"]["stringValue"])),
       ("total", fld["total"]["integerValue"]), ("status", e(fld["status"]["stringValue"]))]
o.append(say(1240, 184, 584, "에뮬레이터에 저장된 1번 주문", FSC, 26, 3))
o.append(f'<div{rise(3)}>' + rows_table(1240, 236, 584, [("", 200), ("", 384)], rws, 23, 62, 20, {(1, 1): AUTH, (2, 1): AUTH}, mono_cols=(0, 1)) + '</div>')
o.append(say(1240, 600, 584, "userId가 a의 uid예요. customer에는 a의 이메일이 들어가요", INK, 26, 4))
o.append(say(1240, 710, 584, "getOrders는 userId와 customer를 빼고 돌려줘요. 로그인하지 않고 GET /api/orders를 불러도 이메일이 나오지 않아요", "#2459C9", 26, 5))
o.append(why("문서 ID는 2강의 메뉴처럼 주문 번호예요. 다음 번호는 트랜잭션으로 정해요", 5))
W("p3data", o, "data/orders.ts는 Next.js 19강에서 JSON 파일을 읽고 쓰던 곳이에요. 오늘 2강의 메뉴처럼 Firestore의 orders 컬렉션으로 옮겼어요. 서버에서 쓰니 Admin SDK예요. addOrder는 트랜잭션 안에서 가장 큰 주문 번호를 읽고 1을 더해 새 번호를 정해요. 54번째 줄 주석이 오늘의 규칙이에요. userId에는 user.uid를, customer에는 user.name을 넣어요. 둘 다 쿠키에서 확인한 값이에요. 이름이 없는 이메일 가입이라 customer에는 이메일이 들어가요. tx.create는 같은 ID의 문서가 이미 있으면 실패해요. 오른쪽은 주문 뒤 에뮬레이터에서 읽은 실제 1번 문서예요. userId가 a의 uid예요. 이 값이 다음 장의 보안 규칙이 비교하는 값이에요. 주문에 이메일이 들어갔으니 밖으로 나가는 길도 고쳤어요. GET /api/orders와 /admin/orders는 로그인하지 않아도 열리는데, 둘 다 getOrders를 써요. 그래서 getOrders가 userId와 customer를 뺀 모양만 돌려주게 했어요. 에뮬레이터의 REST 주소로 읽었고 uid는 앞 여섯 자만 적었어요." + PRET)

o = [sec("p3rules")] + head(P3, "보안 규칙: 내 주문만 읽게 해요", RUL)
fz = ed("f119", "firestore.rules", 96, 184, 1200, 25, 10, 23, min_fs=25)
o.append(fz.html())
o.append(fz.tint(1, li(fz, 17), 5, RUL, 0.22))
o.append(fz.boxw(2, li(fz, 18), "request.auth != null", AUTH))
o.append(fz.boxw(3, li(fz, 19), "request.auth.uid", AUTH))
o.append(fz.boxw(3, li(fz, 19), "resource.data.userId", FSC))
o.append(fz.boxw(4, li(fz, 20), "allow write: if false;", GRAY))
o.append(say(1340, 220, 484, "request.auth", AUTH, 28, 2))
o.append(say(1340, 270, 484, "웹 SDK가 실어 보낸 로그인. 로그인 안 했으면 null", INK, 24, 2, 400))
o.append(say(1340, 420, 484, "resource.data.userId", FSC, 28, 3))
o.append(say(1340, 470, 484, "읽으려는 주문 문서의 userId 칸", INK, 24, 3, 400))
o.append(say(1340, 620, 484, "write: if false", GRAY, 28, 4))
o.append(say(1340, 670, 484, "브라우저는 주문을 못 써요. 쓰기는 Admin SDK로 서버만", INK, 24, 4, 400))
o.append(why("주문 넣기는 서버, 내 주문 읽기는 브라우저예요. 규칙은 브라우저 쪽 문이에요", 5))
W("p3rules", o, "firestore.rules에 orders 블록을 더했어요. 위의 menus 블록은 2강에서 만든 것이에요. 읽기는 두 조건을 모두 만족할 때만 허락해요. 첫째, request.auth가 null이 아니어야 해요. 웹 SDK가 로그인 정보를 실어 보냈다는 뜻이에요. 둘째, 그 사람의 uid가 읽으려는 문서의 userId 칸과 같아야 해요. resource.data는 읽으려는 문서의 내용이에요. 이렇게 해서 a는 userId가 a인 문서만 읽어요. 쓰기는 if false로 막았어요. 주문은 앞 장처럼 서버가 Admin SDK로 넣는데, Admin SDK는 규칙을 건너뛰니 이 줄에 막히지 않아요. 브라우저에서 주문을 고치거나 지우는 길만 닫는 거예요.")

o = [sec("p3my")] + head(P3, "MyOrders: 쿼리에도 같은 조건을 넣어요", NXS)
fm = ed("f119", "components/MyOrders.tsx", 96, 184, 1060, 19, 18, 35)
o.append(fm.html())
o.append(fm.lsp(1, li(fm, 20), 5, BRW))
o.append(fm.lsp(2, li(fm, 26), 2, RUL))
o.append(fm.lsp(3, li(fm, 28), 3, BRW))
o.append(lspot_off(4))
wm = win(1200, 184, 624, "my-a", HOST + "/my-orders", 60, 260, x1=560)
o.append(up(wm.html(), 4))
o.append(say(1200, 184 + wm.h + 40, 624, "a로 로그인한 /my-orders. 방금 주문한 1번만 보여요", INK, 26, 4))
o.append(why("규칙이 허락하는 문서만 묻는 쿼리여야 해요. 이유는 5파트에서 봐요", 5))
W("p3my", o, "/my-orders 페이지 안의 클라이언트 컴포넌트예요. 내 주문은 서버가 아니라 브라우저가 웹 SDK로 바로 읽어요. onAuthStateChanged로 로그인한 user를 받고, 없으면 빈 목록이에요. 있으면 orders 컬렉션에서 userId가 user.uid와 같은 문서만 달라고 쿼리를 만들어요. 26번째 줄 주석처럼 규칙과 같은 조건이에요. getDocs로 문서를 받아 번호가 큰 것부터 정렬해요. 오른쪽은 a로 로그인한 실제 화면이에요. 1번 아메리카노 2잔만 보여요. 페이지 자체는 서버 컴포넌트이고, 그 앞의 proxy가 쿠키 없는 사람을 /login으로 보내요." + PRET + SHOT)

o = [sec("p3ab")] + head(P3, "a와 b는 서로의 주문을 못 봐요", NXS)
w1 = win(96, 230, 840, "my-a", HOST + "/my-orders", 60, 300)
w2 = win(984, 230, 840, "my-b", HOST + "/my-orders", 60, 300)
o.append(flag(96, 178, "a@example.com", AUTH))
o.append(flag(984, 178, "b@example.com", AUTH, 1))
o += [w1.html(), up(w2.html(), 1)]
o.append(outline(2, *w1.rect(20, 165, 920, 60), AUTH))
o.append(outline(2, *w2.rect(20, 165, 920, 60), AUTH))
o.append(caption(620, "코드는 하나인데, 로그인한 사람마다 규칙이 허락하는 문서가 달라요", 3, INK, 30))
o.append(caption(700, "orders 컬렉션에는 1번과 2번이 다 있어요. 각자 userId가 같은 문서만 읽어요", 4, SUB, 28))
o.append(why("화면에서 숨기는 게 아니라 Firestore가 남의 문서를 내주지 않아요", 5))
W("p3ab", o, "두 계정으로 확인해요. a로 아메리카노 2잔을 주문하고 로그아웃한 뒤, b@example.com으로 가입해 모카 1잔을 주문했어요. a의 내 주문에는 1번만, b의 내 주문에는 2번만 보여요. 컬렉션에는 두 문서가 다 있어요. 같은 MyOrders 코드가 돌지만 웹 SDK가 실어 보내는 로그인이 다르니, 규칙이 허락하는 문서도 달라요. Supabase 3강에서는 서버가 where user_id로 골라 줬다면, 오늘은 Firestore가 규칙으로 남의 문서를 내주지 않아요. 서버의 Admin SDK는 규칙을 건너뛰니, GET /api/orders처럼 서버가 내보내는 주문에서는 서버 코드가 이메일과 uid를 빼요. 1파트의 민수 두 명 문제가 여기서 풀려요." + SHOT)

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "Supabase 3강과 Firebase 3강", RC)
cols = [("", 360), ("Supabase 3강", 684), ("Firebase 3강", 684)]
rws = [("로그인 도구", "supabase-js · @supabase/ssr", "웹 SDK firebase/auth"),
       ("서버가 아는 법", "sb-…-auth-token 쿠키 · getClaims", "__session 쿠키 · verifySessionCookie"),
       ("사용자 번호", "claims의 sub", "uid"),
       ("주문 저장", "orders 표 · 서버의 pg", "orders 컬렉션 · 서버의 Admin SDK"),
       ("내 주문 읽기", "서버가 pg로 where user_id = $1", "브라우저가 웹 SDK로 where userId == uid"),
       ("남의 것 막기", "서버 코드 (RLS는 켜고 정책 없음)", "보안 규칙 request.auth.uid"),
       ("proxy.ts", "요청마다 세션을 새로 고침", "쿠키가 있는지만 봄")]
o.append(rows_table(96, 184, 1728, cols, rws, 24, 84, 24, {**{(k, 1): PUR for k in range(7)}, **{(k, 2): AUTH for k in range(7)}}))
o.append(tint(1, 96, 184 + 52 + 84 * 4, 1728, 168, RUL, 0.14))
o.append(why("누가 왔는지는 둘 다 서버가 쿠키로 확인해요. 읽는 쪽이 달라요", 2))
W("cmp1", o, "Supabase 3강과 한 표로 비교해요. 로그인 도구는 supabase-js와 웹 SDK예요. 둘 다 로그인 정보를 쿠키에 담고 서버가 확인해요. Supabase는 getClaims로 claims의 sub를, Firebase는 verifySessionCookie로 uid를 꺼내요. 주문 저장도 비슷해요. 서버가 관리자 권한으로 넣어요. Supabase 3강의 pg는 postgres 계정, 오늘의 Admin SDK는 서비스 계정이라 둘 다 RLS나 규칙을 건너뛰어요. 크게 다른 건 칠한 두 줄이에요. Supabase 3강에서는 내 주문을 서버가 pg로 읽고, where user_id로 고르는 일도 서버 코드가 했어요. 오늘은 브라우저가 웹 SDK로 바로 읽고, 남의 문서를 막는 일은 보안 규칙이 해요. proxy도 달라요. Supabase 3강은 요청마다 세션을 새로 고쳤고, 오늘은 쿠키가 있는지만 봐요.")

o = [sec("cmp2")] + head(P4, "Firestore 규칙과 Postgres RLS 정책", RC)
fz2 = ed("f119", "firestore.rules", 96, 236, 900, 20, 16, 21, min_fs=20)
o.append(flag(96, 184, "3강 · firestore.rules", RUL))
o.append(fz2.html())
pol = ["create policy \"내 주문만 읽기\"", "on orders for select", "to authenticated", "using ( (select auth.uid()) = user_id );"]
fs2 = HlEd(1020, 236, 804, pol, fname="orders 정책", fs=20, path="비교용 · 실행하지 않음", hl=sql_lines, lang="SQL", clip=True, min_fs=20)
o.append(flag(1020, 184, "비교용 · Supabase RLS 정책", PUR, 1))
o.append(up(fs2.html(), 1))
o.append(fz2.boxw(2, li(fz2, 19), "request.auth.uid", AUTH))
o.append(fs2.boxw(2, 3, "auth.uid()", AUTH))
o.append(fz2.boxw(3, li(fz2, 19), "resource.data.userId", FSC))
o.append(fs2.boxw(3, 3, "user_id", FSC))
y2 = max(fz2.top + fz2.h, fs2.top + fs2.h) + 50
o.append(say(96, y2, 1728, "생각은 같아요. 로그인한 사람의 번호와 줄(문서)의 주인 칸이 같을 때만 읽기를 허락해요", INK, 30, 4))
o.append(say(96, y2 + 110, 1728, "다른 점: 정책이 없으면 RLS는 빈 결과를 주고, Firestore는 쿼리 전체를 거절해요", ERRC, 28, 5))
o.append(why("규칙도 정책도 데이터 쪽에서 막아요. 서버 코드를 거치지 않는 요청도 막혀요"))
W("cmp2", o, "보안 규칙을 Supabase 3강의 RLS와 나란히 놓아 봐요. 왼쪽이 오늘의 orders 규칙이에요. 오른쪽은 같은 일을 Supabase의 RLS 정책으로 쓰면 이런 모양이라는 비교용이에요. Supabase 3강에서는 정책 없이 서버 코드로 막았기 때문에 실행하지 않은 코드이고, Supabase 문서의 정책 예제 모양을 따랐어요. 생각은 같아요. 로그인한 사람의 번호인 request.auth.uid나 auth.uid()가, 그 문서나 줄의 주인 칸인 userId나 user_id와 같을 때만 읽기를 허락해요. 다른 점도 있어요. Supabase 3강에서 본 것처럼 RLS는 허락하지 않은 줄을 빼고 빈 결과를 줘요. Firestore 규칙은 거름망이 아니어서, 허락하지 않은 문서가 섞일 수 있는 쿼리는 통째로 거절해요. 다음 파트 첫 장에서 실제로 봐요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "where를 빼면 아무것도 못 읽어요", ERRC)
fw = ed("e_no_where", "components/MyOrders.tsx", 96, 184, 1060, 20, 24, 29, path="잘못된 예 · MyOrders.tsx", min_fs=20)
o.append(fw.html())
o.append(fw.boxw(1, li(fw, 27), 'collection(db, "orders")', ERRC))
wnw = win(96, fw.top + fw.h + 40, 1060, "nowhere", HOST + "/my-orders", 60, 220)
o.append(up(wnw.html(), 2))
o.append(underline(3, *[wnw.pt(41, 0)[0], wnw.pt(442, 0)[0]], wnw.pt(0, 190)[1], ERRC, 5))
nc = TX["nowhere_console"][0].split("\n")
rows = [("err", nc[0].strip()), ("err", jcut(nc[1], 52))]
th, thh, cy = term(1200, 184, 624, rows, 19, "브라우저 콘솔 · e.code와 메시지")
o.append(up(th, 4))
o.append(say(1200, 184 + thh + 40, 624, "규칙은 거름망이 아니에요. 남의 문서가 섞일 수 있는 쿼리는 통째로 거절해요", ERRC, 26, 5))
o.append(say(1200, 184 + thh + 200, 624, "where(\"userId\", \"==\", uid)를 넣어 규칙과 같은 조건으로 물어요", INK, 24, 5, 400))
o.append(why("Firestore는 문서를 하나씩 걸러 주지 않아요. 쿼리 모양을 보고 허락할지 정해요", 5))
W("er1", o, "보안 규칙이 내 주문만 허락하니까, 쿼리에서 where를 빼도 내 것만 골라 줄 거라고 생각하기 쉬워요. 일부러 where를 뺀 코드로 실험했어요. a로 로그인하고 /my-orders를 열면 주문 목록 대신 빨간 오류가 나와요. 브라우저 콘솔에 찍은 오류 코드는 permission-denied예요. 메시지는 에뮬레이터가 준 것으로, userId 칸을 확인할 수 없는 문서가 있어 list가 거절됐다는 뜻이에요. 클라우드에서는 메시지가 다를 수 있어서 코드로 기억해요. Firebase 문서는 이것을 규칙은 거름망이 아니라고 적어요. 쿼리가 읽을 수 없는 문서를 돌려줄 수 있으면 요청 전체가 실패해요. 그래서 쿼리에 규칙과 같은 조건 where userId == uid를 넣어요. 그러면 Firestore가 이 쿼리는 내 문서만 돌려준다는 것을 알고 허락해요. firebase.google.com/docs/firestore/security/rules-query를 2026년 12월에 본 기준이에요." + SHOT)

o = [sec("er2")] + head(P5, "uid를 폼으로 받으면 남의 이름으로 주문돼요", ERRC)
fv1 = ed("e_form_uid", "components/OrderForm.tsx", 96, 184, 1160, 20, 48, 49, path="잘못된 예 · OrderForm.tsx", min_fs=20)
o.append(fv1.html())
fv2 = ed("e_form_uid", "app/cart/actions.ts", 96, fv1.top + fv1.h + 24, 1160, 20, 53, 56, path="잘못된 예 · actions.ts", min_fs=20)
o.append(fv2.html())
o.append(fv1.tint(1, 0, 1, ERRC, 0.3))
o.append(fv2.tint(1, li(fv2, 55), 2, ERRC, 0.3))
rows = [("dim", "a로 로그인한 채 숨은 칸의 값을 바꿔요"), ("out", "전: value=\"" + short(re.search(r'value="([^"]+)"', TX["formuid_before"]).group(1)) + "\"  (a의 uid)"),
        ("err", "후: value=\"" + short(re.search(r'value="([^"]+)"', TX["formuid_hidden"]).group(1)) + "\"  (b의 uid)")]
th, thh, cy = term(96, fv2.top + fv2.h + 30, 1160, rows, 20, "DevTools에서 바꾼 값")
o.append(up(th, 2))
wf1 = win(1324, 184, 500, "formuid-a", HOST + "/cart (a)", 95, 280, x1=300)
o.append(up(wf1.html(), 3))
wf2 = win(1324, 184 + wf1.h + 24, 500, "formuid-b", HOST + "/my-orders (b)", 95, 305, x1=340)
o.append(up(wf2.html(), 4))
o.append(outline(4, *wf2.rect(40, 164, 290, 62), ERRC))
o.append(why("폼의 값은 손님이 바꿀 수 있어요. uid는 언제나 getUser()에서 꺼내요", 5))
W("er2", o, "누구의 주문인지를 폼으로 받으면 어떻게 될까요. 일부러 잘못 만든 코드로 실험했어요. 주문 폼에 로그인한 사람의 uid를 숨은 칸으로 넣고, placeOrder는 formData에서 userId를 꺼내 그대로 addOrder에 넘겨요. a로 로그인한 채 DevTools에서 숨은 칸의 값을 b의 uid로 바꾸고 녹차 3잔을 주문했어요. a의 화면에는 5번 주문을 받았어요가 떠요. 그런데 b로 로그인해 내 주문을 열면 b가 하지 않은 5번 녹차 3잔이 있어요. 숨은 칸도 결국 브라우저가 보내는 값이라 손님이 얼마든지 바꿀 수 있어요. 3번과 4번은 다음 실험에서 curl로 넣은 주문이라 화면에 없어요. 그래서 3강의 placeOrder는 getUser가 확인한 user만 써요. uid는 앞 여섯 자만 적었어요." + SHOT)

o = [sec("er3")] + head(P5, "API도 쿠키 없이는 주문을 받지 않아요", ERRC)
ca = T["curl-api.txt"]
rows = [("cmd", "curl -i -X POST localhost:3000/api/orders -d '{…녹차 1잔}'")] + http(section(ca, "no cookie")) + \
       [("cmd", "curl … -H 'Cookie: __session=abc'")] + http(section(ca, "fake cookie")) + \
       [("cmd", "curl … -H 'Cookie: __session=<a의 쿠키>'")] + [(k, jcut(v, 120)) for k, v in http(section(ca, "a's cookie"))]
th, thh, cy = term(96, 184, 1728, rows, 22, "터미널 · 쿠키에 따라 달라지는 POST /api/orders")
o.append(th)
o.append(tint(1, 112, cy(1) - 16, 1696, 33, ERRC, 0.25))
o.append(tint(2, 112, cy(4) - 16, 1696, 33, ERRC, 0.25))
o.append(tint(3, 112, cy(7) - 16, 1696, 33, GR, 0.25))
fo2 = ed("f119", "app/api/orders/route.ts", 96, 184 + thh + 30, 1100, 20, 22, 28)
o.append(up(fo2.html(), 4))
o.append(say(1240, 184 + thh + 50, 584, "가짜 쿠키도 verifySessionCookie에서 걸려 401이에요", INK, 26, 4))
o.append(say(1240, 184 + thh + 160, 584, "목록을 받는 GET은 로그인하지 않아도 열려요. 이메일과 uid는 빼고 내보내요. 4강에서 지워요", INK, 26, 5))
o.append(why("화면 말고 다른 길로 들어와도 같은 getUser()를 지나요", 5))
W("er3", o, "주문은 화면의 폼 말고도 Next.js 14강에서 만든 POST /api/orders로도 들어올 수 있어요. 그래서 이 route에도 getUser 확인을 넣었어요. curl로 확인해요. 쿠키 없이 보내면 401과 로그인이 필요해요가 와요. __session에 아무 글자나 넣어 보내도 401이에요. verifySessionCookie가 가짜 쿠키를 받아 주지 않으니 getUser가 null을 돌려준 거예요. a로 로그인해서 받은 진짜 쿠키를 넣으면 201과 함께 주문이 만들어져요. 본문의 userId가 a의 uid이고 customer는 a의 이메일이에요. 본문에 누구인지 적는 칸은 없어요. 쿠키 값은 화면에 싣지 않았어요. 주문을 넣는 POST만 로그인을 확인해요. 목록을 받는 GET, 상태를 바꾸는 PATCH, 지우는 DELETE는 아직 확인하지 않아요. GET에서는 이메일과 uid를 뺐고, 나머지는 4강에서 관리자만 쓰게 막아요." + TERM + PRET)

o = [sec("er4")] + head(P5, "httpOnly 쿠키는 자바스크립트가 못 읽어요", ERRC)
rows = [("dim", "> document.cookie"), ("err", json.dumps(TX["doc_cookie"]))]
th, thh, cy = term(96, 196, 840, rows, 26, "a로 로그인한 /my-orders의 DevTools 콘솔")
o.append(th)
o.append(say(96, 196 + thh + 40, 840, "쿠키가 있는데도 빈 글자예요", ERRC, 30, 1))
cols = [("쿠키", 300), ("httpOnly", 220), ("누가 읽나", 320)]
rws = [("__session", "true", "서버만")]
o.append(f'<div{rise(2)}>' + rows_table(984, 196, 840, cols, rws, 26, 80, 22, {(0, 1): NXS}, mono_cols=(0, 1)) + '</div>')
o.append(say(984, 400, 840, "페이지에 남이 심은 스크립트가 돌아도 이 쿠키를 꺼내 갈 수 없어요", INK, 28, 3))
o.append(say(984, 540, 840, "반대로 우리 클라이언트 코드도 이 쿠키로 사람을 알 수 없어요. 화면은 웹 SDK의 onAuthStateChanged로 그려요", SUB, 26, 4, 400))
o.append(why("세션은 httpOnly, secure로 내려요. Firebase 문서의 예제도 같아요", 5))
W("er4", o, "세션 쿠키에 httpOnly를 붙였어요. 정말 못 읽는지 확인해요. a로 로그인한 /my-orders에서 브라우저 콘솔에 document.cookie를 쳐 봤어요. 빈 글자가 나와요. 쿠키는 분명히 있지만 페이지의 자바스크립트에는 보이지 않아요. 브라우저가 요청할 때만 실어 보내요. 이렇게 하면 누군가 페이지에 나쁜 스크립트를 심어도 로그인 쿠키를 훔쳐 갈 수 없어요. 대신 우리 클라이언트 코드도 이 쿠키로는 누가 로그인했는지 몰라요. 그래서 위쪽 메뉴나 내 주문처럼 브라우저에서 그리는 화면은 웹 SDK의 로그인 상태를 써요. Firebase의 세션 쿠키 문서 예제도 httpOnly와 secure를 붙여요. 값은 Playwright로 같은 페이지에서 실행해 읽었어요.")

o = [sec("er5")] + head(P5, "에뮬레이터와 클라우드는 오류 코드가 달라요", ERRC)
we1 = win(96, 184, 560, "err-wrongpw", HOST + "/login", 100, 420)
o.append(we1.html())
o.append(ring(1, *we1.rect(36, 380, 300, 28, 6), ERRC))
o.append(flag(96, 184 + we1.h + 16, "비밀번호를 틀렸을 때", GRAY))
we2 = win(690, 184, 560, "err-exists", HOST + "/login", 100, 420)
o.append(we2.html())
o.append(flag(690, 184 + we2.h + 16, "이미 가입한 이메일일 때", GRAY))
fq = ed("f119", "components/LoginForm.tsx", 1290, 184, 534, 17, 14, 20, min_fs=15, path="LoginForm.tsx")
o.append(up(fq.html(), 2))
o.append(fq.tint(2, li(fq, 16), 1, AUTH, 0.3))
cols = [("상황", 400), ("에뮬레이터가 준 코드", 664), ("클라우드 프로젝트 (2023-09-15 이후)", 664)]
rws = [("비밀번호 틀림", "auth/wrong-password", "auth/invalid-credential"), ("가입하지 않은 메일", "auth/user-not-found", "auth/invalid-credential"),
       ("이미 가입한 메일", "auth/email-already-in-use", "auth/email-already-in-use")]
o.append(f'<div{rise(3)}>' + rows_table(96, 520, 1728, cols, rws, 24, 70, 22, {(0, 1): ERRC, (1, 1): ERRC, (0, 2): AUTH, (1, 2): AUTH}, mono_cols=(1, 2)) + '</div>')
o.append(say(96, 820, 1728, "MESSAGES 표에는 invalid-credential만 있어서, 에뮬레이터에서는 Firebase 글자가 그대로 나와요", ERRC, 28, 4))
o.append(why("한국어 표는 코드로 찾아요. 에뮬레이터의 두 코드도 표에 넣어 두면 좋아요", 5))
W("er5", o, "로그인 화면의 오류 메시지는 LoginForm의 MESSAGES 표가 Firebase 오류 코드를 한국어로 바꿔 줘요. 이미 가입한 이메일로 가입하면 표에 있는 auth/email-already-in-use라 이미 가입한 이메일이에요가 나와요. 그런데 에뮬레이터에서 비밀번호를 틀리면 Firebase: Error auth/wrong-password가 그대로 나와요. 가입하지 않은 메일로 로그인해도 auth/user-not-found가 그대로 나와요. 표에는 auth/invalid-credential만 있어서예요. 2023년 9월 15일 이후에 만든 클라우드 프로젝트는 이메일 열거 보호가 기본으로 켜져 있어서, 두 경우 모두 invalid-credential 하나로 와요. 남의 가입 여부를 캐지 못하게 하려는 거예요. 에뮬레이터는 예전 코드를 줘서 수업 화면과 클라우드 화면이 달라요. 연습할 때 헷갈리지 않게 두 코드도 표에 넣어 두면 좋아요. 클라우드 쪽 코드는 Google Cloud의 Identity Platform 문서 email-enumeration-protection을 2026년 12월에 본 기준이고, 웹 SDK가 INVALID_LOGIN_CREDENTIALS를 auth/invalid-credential로 바꾸는 것은 설치된 firebase 패키지 코드에서 확인했어요." + SHOT + PRET)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "구글로 로그인: 코드는 한 줄, 준비는 콘솔에서", GR)
fg = ed("f119", "components/LoginForm.tsx", 96, 184, 1100, 20, 83, 89, min_fs=20)
o.append(fg.html())
o.append(fg.boxw(1, li(fg, 85), "signInWithPopup(auth, new GoogleAuthProvider())", BRW))
o.append(say(96, fg.top + fg.h + 40, 1000, "끝나면 이메일 로그인과 같은 finish()로 세션 쿠키를 받아요", INK, 28, 2))
o.append(say(96, fg.top + fg.h + 150, 1000, "2025-04-28 뒤에 만든 프로젝트는 localhost도 Authorized domains에 직접 더해요", AUTH, 26, 3))
o.append(say(96, fg.top + fg.h + 260, 1000, "배포는 4강까지 마친 뒤에 해요. 지금은 /admin과 주문 상태 바꾸기를 누구나 쓸 수 있어요", "#A33131", 26, 4))
o.append(steps_card(1240, 184, 584, 700, "팝업을 띄우기까지의 순서", [
    (f"콘솔의 {ui('Sign-in method')} 탭에서 {ui('Google')}을 켜요 (6쪽)", None),
    (f"같은 메뉴의 {ui('Settings')}(설정) 탭을 열어요", None),
    (f"{ui('Authorized domains')}에서<br>{ui('Add domain')}을 눌러 도메인을 적어요", "배포한 앱 주소의 도메인이에요"),
    ("배포한 /login에서 구글로 로그인을 누르고 팝업에서 계정을 골라요", None)],
    ("이 수업 환경에서는 팝업을 실행하지 못했어요. 코드와 순서만 실었어요", None), FSC, 26))
o.append(why("공급자를 바꿔도 세션 쿠키 흐름은 같아요. ID 토큰만 있으면 돼요", 5))
W("rt1", o, "구글로 로그인 버튼은 signInWithPopup에 GoogleAuthProvider를 넣는 한 줄이에요. 팝업에서 Google 계정을 고르면 이메일 로그인처럼 user가 오고, 같은 finish로 ID 토큰을 세션 쿠키로 바꿔요. 서버 코드는 한 줄도 다르지 않아요. 준비는 콘솔에서 해요. 2파트에서 본 Sign-in method 탭에서 Google을 켜고 저장해요. 그리고 Vercel처럼 배포한 주소가 있으면 Authentication의 Settings 탭, Authorized domains에서 Add domain을 누르고 그 도메인을 적어요. 한국어 문서에서는 승인된 도메인이라고 불러요. 2025년 4월 28일 뒤에 만든 프로젝트는 localhost도 처음에 빠져 있어요. 클라우드 프로젝트를 내 컴퓨터에서 써 보려면 localhost도 직접 더해요. 이 말은 firebase.google.com/docs/auth/web/email-link-auth에 있어요. 다만 3강까지 만든 앱은 아직 배포하지 않아요. /admin과 주문 상태 바꾸기를 누구나 쓸 수 있어서, 4강에서 관리자 확인을 넣은 뒤에 배포해요. 문서에 따르면 승인된 도메인에 없는 주소에서는 이 로그인이 동작하지 않아요. 오른쪽은 팝업을 띄우기까지 하는 일을 순서대로 적은 거예요. 이 수업 자료를 만든 환경에서는 Google 서버에 닿을 수 없어서 팝업을 실행하지 못했어요. 에뮬레이터는 팝업 대신 자기만의 가짜 로그인 화면을 띄운다고 문서에 적혀 있어요. firebase.google.com/docs/auth/web/google-signin과 email-link-auth를 2026-12-23에 본 기준이에요.")

o = [sec("rt2")] + head(P6, "비밀번호가 새었다면: 세션을 모두 끊어요", GR)
cr = T["curl-revoke.txt"]
rows = [("cmd", "curl … POST /api/orders  (a의 쿠키)")] + [(k, jcut(v, 70)) for k, v in http(section(cr, "before"))] + \
       [("cmd", "node --env-file=.env.local scripts/revoke.cjs a@example.com")] + [("ok", l) for l in section(cr, "revoke")] + \
       [("cmd", "curl … POST /api/orders  (같은 쿠키)")] + http(section(cr, "after"))
th, thh, cy = term(96, 184, 1100, rows, 20, "터미널 · 같은 쿠키, revokeRefreshTokens 전과 후")
o.append(th)
o.append(tint(1, 112, cy(1) - 15, 1068, 30, GR, 0.25))
o.append(tint(2, 112, cy(4) - 15, 1068, 30, AUTH, 0.25))
o.append(tint(3, 112, cy(6) - 15, 1068, 30, ERRC, 0.25))
wr = win(1240, 184, 584, "revoked", HOST + "/cart", 60, 460, x1=560)
o.append(up(wr.html(), 4))
o.append(outline(4, *wr.rect(40, 390, 180, 55), ERRC))
o.append(say(96, 184 + thh + 40, 1100, "verifySessionCookie의 두 번째 인자 true가 끊긴 세션을 알아봐요", NXS, 28, 5))
o.append(why("쿠키는 이미 손님 브라우저에 있어요. 그래서 서버가 끊긴 세션인지 물어봐요", 5))
W("rt2", o, "손님 비밀번호가 새었다면 가게 쪽에서 그 사람의 로그인을 모두 끊어야 해요. Admin SDK의 revokeRefreshTokens가 그 일을 해요. 위 터미널이 실험이에요. a의 쿠키로 주문하면 201이에요. 이어서 scripts/revoke.cjs로 a의 토큰을 끊었어요. 이 스크립트는 getUserByEmail로 uid를 찾아 revokeRefreshTokens를 부르는 열 줄짜리예요. 그다음 같은 쿠키로 다시 주문하면 401이에요. 오른쪽은 같은 쿠키를 가진 브라우저의 장바구니예요. 주문하기를 누르면 로그인하고 주문해 주세요가 나와요. lib/auth.ts에서 verifySessionCookie에 true를 넘겼기 때문이에요. Firebase 문서에 따르면 이 확인은 요청이 한 번 더 들어가지만, 끊긴 세션과 지우거나 막은 계정을 바로 알아봐요. true를 빼면 쿠키 기간 5일이 끝날 때까지 그대로 통과해요. 다만 에뮬레이터에서는 true를 빼도 401이에요. Admin SDK가 에뮬레이터에 붙으면 true가 없어도 늘 확인하기 때문이에요. 그래서 이 차이는 클라우드 프로젝트에서만 보이고, 여기에는 문서로 적었어요." + TERM + SHOT)

o = [sec("rt3")] + head(P6, "쿠키만 사라지면 로그아웃처럼 보이지 않아요", GR)
wd = win(96, 184, 900, "desync", HOST + "/login", 0, 330, x1=640)
o.append(wd.html())
o.append(outline(1, *wd.rect(330, 15, 80, 30), BRW))
o.append(outline(2, *wd.rect(22, 100, 150, 42), NXS))
cols = [("", 224), ("웹 SDK 로그인", 280), ("__session 쿠키", 280)]
rws = [("이 화면", "있음 → 로그아웃 글자", "없음 → /login으로"), ("기간", "스스로 새로 고침", "5일 뒤 끝")]
o.append(f'<div{rise(3)}>' + rows_table(1040, 184, 784, cols, rws, 22, 90, 20, {(0, 1): BRW, (0, 2): NXS}) + '</div>')
o.append(say(1040, 480, 784, "쿠키만 지운 뒤 /my-orders를 열었더니 proxy가 /login으로 보냈어요. 위쪽 메뉴는 아직 로그아웃이에요", INK, 26, 4))
o.append(say(96, 184 + wd.h + 40, 900, "/login에서 다시 로그인하면 새 쿠키를 받아 맞춰져요", AUTH, 28, 5))
o.append(why("로그인 상태가 두 곳이라 지울 때도 다시 맞출 때도 둘 다 챙겨요", 5))
W("rt3", o, "로그인 상태가 두 곳에 있다고 했죠. 둘이 어긋나면 이렇게 보여요. a로 로그인한 브라우저에서 __session 쿠키만 지우고 /my-orders를 열었어요. proxy가 쿠키가 없다고 /login으로 보냈어요. 그런데 위쪽 메뉴는 여전히 로그아웃이에요. 웹 SDK의 로그인은 IndexedDB에 남아 있으니까요. 실제로는 쿠키 기간 5일이 지났을 때 이렇게 돼요. 웹 SDK는 스스로 토큰을 새로 고치며 로그인을 이어 가지만, 세션 쿠키는 5일이 지나면 끝나요. 손님이 로그인 화면에서 다시 로그인하면 finish가 새 쿠키를 받아 둘이 맞춰져요. 더 매끄럽게 하려면 로그인 화면에서 웹 SDK 로그인이 남아 있을 때 쿠키만 다시 받는 방법이 있지만, 오늘 코드는 거기까지 하지 않아요. 쿠키는 Playwright로 지웠어요." + SHOT)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("정리", "막힐 때 보는 표", RC)
cols = [("이렇게 보이면", 760), ("까닭", 500), ("이렇게 해요", 468)]
rws = [("/my-orders가 /login으로 돌아가요", "__session 쿠키가 없거나 지워짐", "/login에서 다시 로그인"),
       ("로그인하고 주문해 주세요", "쿠키가 가짜, 만료, 끊긴 세션", "다시 로그인"),
       ("permission-denied (내 주문에서)", "쿼리에 where가 없음", "where(\"userId\", \"==\", uid)"),
       ("Firebase: Error (auth/wrong-password).", "에뮬레이터의 예전 코드", "MESSAGES에 코드 더하기"),
       ("Firebase: Error (auth/user-not-found).", "가입하지 않은 메일 (에뮬레이터)", "가입부터"),
       ("이미 가입한 이메일이에요", "auth/email-already-in-use", "로그인 버튼"),
       ("비밀번호는 6자 이상이어야 해요", "auth/weak-password", "6자 이상"),
       ("{\"error\":\"로그인이 필요해요\"} 401", "API 요청에 쿠키가 없음", "로그인한 브라우저로")]
o.append(rows_table(96, 184, 1728, cols, rws, 21, 82, 21, {(k, 0): ERRC for k in range(8)}, mono_cols=(0,)))
W("trouble", o, "막힐 때 보는 표예요. 왼쪽 글자는 모두 오늘 실제로 본 메시지예요. 거의 다 쿠키가 없거나, 쿼리와 규칙이 어긋났거나, 오류 코드가 표에 없을 때 생겨요. 남의 주문이 보이거나 남의 이름으로 주문이 들어간다면 서버 코드에서 uid를 폼이나 주소에서 받고 있지 않은지 먼저 봐요.")

o = [sec("recap")] + head("정리", "오늘 배운 것", RC)
items = [("Key", AUTH, "콘솔 Sign-in method에서 이메일과 Google을 켜고, 연습은 Auth 에뮬레이터 9099번으로 해요"),
         ("Code", BRW, "로그인은 브라우저의 웹 SDK가 하고, ID 토큰을 /api/session에 보내 세션 쿠키로 바꿔요"),
         ("Lock", NXS, "__session은 httpOnly 5일 쿠키예요. 서버는 getUser의 verifySessionCookie(…, true)로 확인해요"),
         ("Database", FSC, "주문은 서버가 Admin SDK로 넣어요. userId는 폼이 아니라 세션에서 꺼내요"),
         ("Verified", RUL, "규칙은 request.auth.uid == resource.data.userId일 때만 읽기를 허락하고, 쿼리에도 같은 where를 넣어요")]
for k, (ic, c, t_) in enumerate(items):
    y = 200 + k * 150
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;display:flex;flex-direction:row;align-items:center;gap:34px;border-bottom:2px solid {LINE}">'
             f'<x-icon name="{ic}" style="width:56px;height:56px;flex:none;color:{c}"></x-icon>'
             + p(f"flex:1;font-size:32px;line-height:1.4;color:{INK};word-break:keep-all", e(t_)) + '</div>')
W("recap", o, "오늘 배운 것을 다섯 줄로 모았어요. 로그인 방법은 콘솔에서 켜고, 연습은 에뮬레이터로 했어요. 로그인은 브라우저의 웹 SDK가 하고, 서버는 ID 토큰을 받아 세션 쿠키로 바꿨어요. 서버 코드는 getUser 하나로 사람을 확인해요. 주문은 서버가 넣고 주인은 세션의 uid예요. 내 주문은 브라우저가 읽고, 보안 규칙이 남의 문서를 막아요. 쿼리에도 같은 조건을 넣어야 해요. 다음 4강에서는 주문 현황을 실시간으로 보여 줘요.")

o = [sec("cheatsheet")] + head("정리", "한 장 요약", RC)
CA = [("브라우저", "getAuth(app)\nawait signInWithEmailAndPassword(auth, email, pw);\nawait signInWithPopup(auth, new GoogleAuthProvider());"),
      ("토큰 보내기", "const idToken = await user.getIdToken();\nfetch(\"/api/session\", { method: \"POST\", body: … });"),
      ("세션 만들기", "await adminAuth.createSessionCookie(idToken, { expiresIn });\n// __session · httpOnly · secure · sameSite lax"),
      ("확인", "await adminAuth.verifySessionCookie(value, true);")]
CB = [("규칙", "allow read: if request.auth != null\n  && request.auth.uid == resource.data.userId;\nallow write: if false;"),
      ("내 주문", "query(collection(db, \"orders\"),\n  where(\"userId\", \"==\", user.uid))"),
      ("연습 env", "FIREBASE_AUTH_EMULATOR_HOST=127.0.0.1:9099\nconnectAuthEmulator(auth, \"http://127.0.0.1:9099\")"),
      ("하지 않기", "uid를 폼에서 받기\nwhere 없이 orders 읽기\n에뮬레이터 env를 배포에 넣기")]


def kmix(t_):
    return re.sub(r"([가-힣][가-힣 ]*[가-힣]|[가-힣])", lambda m: f'<span style="font-family:{SANS};font-size:19px">{m.group(1)}</span>', e(t_))


def sheet(x, title, col, rows_, w):
    out = [p(f"position:absolute;left:{x}px;top:184px;font-size:28px;font-weight:900;color:{col}", e(title))]
    y = 236
    for a_, b_ in rows_:
        n = b_.count("\n") + 1
        hh = 28 + n * 31
        plain = a_ in ("하지 않기", "규칙", "연습 env")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", kmix(b_) if plain else light(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "로그인과 세션", AUTH, CA, 940)
o += sheet(1080, "내 주문과 규칙", RUL, CB, 744)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 로그인과 세션이에요. 브라우저에서 로그인하고, ID 토큰을 서버에 보내고, 서버가 세션 쿠키를 만들고, 요청마다 확인해요. 오른쪽은 내 주문 쪽이에요. 보안 규칙, 같은 조건의 쿼리, 연습용 env, 그리고 하지 말아야 할 세 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big2"), ("Play", BL, "가장 작은 예제", "min1", "min7"), ("Search", NXS, "하나씩 보기", "p3cookie", "p3ab"),
         ("Clock", RC, "Supabase 3강과 비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", GR, "실제 상황", "rt1", "rt3")]
for key, d_, st in [("intro", "들어가기", "cover"), ("p1", "왜 필요한가", "why"), ("p2", "가장 작은 예제", "min1"), ("p3", "하나씩 보기", "p3cookie"), ("p4", "Supabase 3강과 비교", "cmp1"),
                    ("p5", "오류와 함정", "er1"), ("p6", "실제 상황", "rt1"), ("wrap", "정리", "trouble")]:
    SECTIONS[key] = {"description": d_, "start": st}
want = ["cover", "toc", "why", "big", "big2", "min1", "min2", "min3", "min4", "min5", "min6", "min7",
        "p3cookie", "p3nav", "p3form", "p3action", "p3data", "p3rules", "p3my", "p3ab", "cmp1", "cmp2",
        "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때 보는 표, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 아무 이름으로 주문하고 누구나 모든 주문을 보던 2강에서 출발해 오늘의 흐름을 봐요. 2파트는 로그인 방법 켜기, Auth 만들기, 로그인 화면, 세션 쿠키, getUser, proxy까지 가장 작은 로그인을 만들어요. 3파트는 쿠키 속 값, 위쪽 메뉴, 주문 폼과 Server Action, orders 컬렉션, 보안 규칙, 내 주문을 하나씩 봐요. 4파트는 Supabase 3강과 비교하고, 5파트는 실제로 만난 함정 다섯이에요. 6파트는 구글 로그인, 세션 끊기, 두 로그인이 어긋날 때예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T06:00:00Z"}, "lists": "js", "title": "로그인 (Auth)", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
