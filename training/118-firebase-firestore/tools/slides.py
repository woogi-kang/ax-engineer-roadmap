import re
# Slides of deck 118. Run through gen.py, which defines the helpers and loads tools/out/res.json.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
T = RES["t"]
LOG = RES["logs"]
HOST = "localhost:3000"
UIH = "127.0.0.1:4000/firestore/default/data/menus/"
DEP = "The `credentials` option is deprecated."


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
    """a small filled label (잘못된 예, 117 and the like)"""
    at = fade(order) if order else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;padding:4px 16px;border-radius:8px;background:{color};color:#FFFFFF;font-size:{size}px;font-weight:900;white-space:nowrap", e(text), at)


def clean(lines):
    """dev log lines without the firebase-admin deprecation line, which 5파트 shows on its own"""
    return [l for l in lines if DEP not in l and "LCP" not in l and not l.startswith("Read more")]


def cut(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Firebase 2강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">Firestore<br>데이터베이스</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">서버는 Admin SDK로 읽고 쓰고 지워요<br>브라우저의 웹 SDK는 메뉴를 읽기만 해요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("브라우저", "#5BC48A", "웹 SDK · 보안 규칙"), ("Next 서버", "#7FA6F2", "Admin SDK · 서비스 계정"), ("Firestore", "#F0B45C", "menus 컬렉션")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3", submono=False))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#5FC6CF", 3 + k, 5, 20))
W("cover", cov, "1강에서는 Firebase 웹 SDK로 손님 한마디를 브라우저에서 바로 Firestore에 썼어요. 메뉴는 아직 data/menus.json 파일에 있어요. 오늘은 메뉴를 Firestore의 menus 컬렉션으로 옮겨요. 메뉴를 읽고, 더하고, 품절을 바꾸고, 지우는 일은 모두 Next 서버가 Admin SDK로 해요. 서버는 서비스 계정 키로 들어가고 이 키는 서버에만 둬요. Supabase 2강에서 Supabase의 pg로 메뉴를 옮긴 흐름과 같아요. 이 덱은 수업 내용을 복습하도록 정리했어요. 화면과 출력은 모두 Firebase 에뮬레이터에 붙여 실제로 돌린 결과예요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "관리 화면이 바꾸는 건 내 컴퓨터의 파일이에요")
wa = win(96, 196, 860, "why-admin", HOST + "/admin", 60, 570)
o.append(wa.html())
o.append(outline(1, *wa.rect(38, 252, 210, 26), NXS))
o.append(outline(2, *wa.rect(30, 512, 900, 42), ERRC))
rows = [("cmd", "git status --short -- data"), ("err", tl("why-gitstatus.txt")[0]), ("cmd", "tail -8 data/menus.json")] + [("out", l) for l in tl("why-menus-tail.txt")]
th, thh, cy = term(1010, 196, 814, rows, 22, "터미널 · 메뉴를 하나 더한 뒤")
o.append(up(th, 2))
o.append(caption(800, "배포하면 서버마다 파일이 따로예요. 한 서버에서 더한 메뉴를 다른 서버의 손님은 못 봐요", 3, INK, 30))
o.append(caption(880, "오늘의 목표: 메뉴를 Firestore의 menus 컬렉션으로 옮겨요", 4, FSC, 30))
W("why", o, "1강까지의 관리 화면을 다시 열어 봐요. /admin에서 바닐라라떼 6000원을 더하면 화면에 메뉴를 추가했어요가 뜨고 목록 맨 아래에 바닐라라떼가 생겨요. 그런데 이 메뉴가 들어간 곳은 프로젝트 폴더의 data/menus.json이에요. 오른쪽 git status에 이 파일이 바뀐 파일로 떠요. 메뉴가 소스 코드와 같은 폴더에 쌓이는 거예요. 내 노트북에서는 돌아가지만 Next.js 10강처럼 Vercel에 배포하면 서버가 여러 대로 나뉘고, 서버마다 파일을 따로 가져요. 사장님이 더한 메뉴를 다른 서버의 손님은 못 봐요. 그래서 오늘은 메뉴를 1강에서 만난 Firestore로 옮겨요." + SHOT + TERM)

o = [sec("why2")] + head(P1, "웹 SDK로 메뉴를 쓰면 안 되는 까닭")
fr = ed("f117", "firestore.rules", 96, 196, 900, 20)
o.append(fr.html())
o.append(fr.tint(1, li(fr, 5), 6, BRW, 0.2))
o.append(tag(96, fr.top + fr.h + 40, "1강의 규칙: 손님 한마디는 누구나 써요", BRW, 1, 26, False))
fv = ed("f117", "components/Reviews.tsx", 1040, 196, 784, 20, 35, 39, path="components › Reviews.tsx (1강)")
o.append(up(fv.html(), 2))
o.append(tag(1040, fv.top + fv.h + 36, "브라우저가 바로 Firestore에 써요", BRW, 2, 26, False))
o.append(nbox(1040, 520, 784, 130, "손님 한마디 (reviews)", BRW, "누가 써도 괜찮아요. 100자까지만 막아요", 3, fs=30, submono=False))
o.append(nbox(1040, 680, 784, 130, "메뉴 (menus)", NXS, "가격과 품절은 가게만 바꿔야 해요", 4, fs=30, submono=False))
o.append(caption(860, "브라우저 코드는 손님이 열어 고칠 수 있어요. 메뉴를 바꾸는 일은 서버가 해요", 5, INK, 30))
W("why2", o, "1강에서는 브라우저가 웹 SDK로 Firestore에 바로 썼어요. 왼쪽이 그때의 보안 규칙이에요. reviews는 누구나 읽고, 글자가 1자 이상 100자 이하면 누구나 만들 수 있어요. 손님 한마디는 그래도 괜찮아요. 메뉴는 달라요. 가격이나 품절을 아무나 바꾸면 안 되죠. 브라우저에서 돌아가는 코드는 손님이 개발자 도구로 얼마든지 고칠 수 있어요. 그래서 메뉴를 바꾸는 일은 Next 서버에 맡기고, 브라우저에는 읽기만 열어 둬요. 오늘 규칙에는 menus를 읽기만 허락하는 줄이 생겨요." + PRET)

o = [sec("big")] + head(P1, "브라우저는 웹 SDK, 서버는 Admin SDK")
o.append(panel(96, 200, 560, 250, "브라우저", BRW, None, "firebase (웹 SDK)"))
o.append(pill(126, 300, 500, "손님 한마디 쓰기 · 메뉴 읽기", BRW, None, 24, False))
o.append(pill(126, 372, 500, "/admin 폼 보내기", BRW, None, 24, False))
o.append(panel(780, 230, 420, 190, "보안 규칙", RUL, 1, "firestore.rules"))
o.append(pill(810, 330, 360, "menus: 읽기만", RUL, 1, 24, False))
o.append(arrow(666, 325, 770, 325, BRW, 1, 5, 18))
o.append(arrow(1210, 325, 1424, 325, RUL, 1, 5, 18))
o.append(panel(1434, 200, 390, 660, "Firestore", FSC, None, "demo-next-cafe"))
o.append(pill(1464, 330, 330, "menus", FSC, None, 26))
o.append(pill(1464, 410, 330, "reviews", FSC, None, 26))
o.append(panel(96, 560, 1104, 300, "Next 서버", NXS, 2))
o.append(pill(126, 650, 500, "data/menus.ts", NXS, 2, 24))
o.append(pill(126, 740, 500, "lib/firebase/admin.ts", NXS, 2, 24))
o.append(pill(670, 650, 500, "서비스 계정 키", KEYC, 3, 24, False))
o.append(pill(670, 740, 500, ".env.local · server-only", KEYC, 3, 24, False))
o.append(arrow(376, 460, 376, 550, BRW, 2, 5, 18))
o.append(arrow(1210, 710, 1424, 710, NXS, 3, 5, 18, wipe=True))
o.append(label(1317, 664, "Admin SDK", NXS, 3, 22))
o.append(label(1317, 758, "규칙을 건너뛰어요", NXS, 3, 21, False))
o.append(caption(900, "Supabase 2강, 3강과 같은 나눔이에요. pg는 RLS를 건너뛰고, 브라우저용 Data API는 RLS를 지나요", 4, INK, 28))
W("big", o, "오늘 만들 그림이에요. 위쪽 길은 1강에서 본 길이에요. 브라우저가 웹 SDK로 Firestore에 가면 보안 규칙을 반드시 지나요. 오늘 규칙에 menus는 읽기만 허락하는 줄을 넣어요. 아래쪽 길이 오늘 새로 생겨요. /admin 폼을 보내면 Next 서버가 받아요. 서버의 data/menus.ts는 lib/firebase/admin.ts가 만든 Admin SDK로 Firestore에 가요. Admin SDK는 서비스 계정 키로 들어가고, 이 키를 가진 쪽은 보안 규칙을 건너뛰어요. 그래서 키는 .env.local에 두고 server-only로 서버 밖에 못 나가게 막아요. Supabase 2강, 3강에서 본 Supabase와 같은 나눔이에요. 서버의 pg는 postgres 계정이라 RLS를 건너뛰고, 브라우저용 Data API는 RLS를 지나요. 색은 끝까지 같아요. 브라우저 초록, Next 서버 파랑, Firestore 주황, 보안 규칙 보라, 키 청록, 오류 빨강이에요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "firebase-admin과 server-only를 설치해요", BL)
npm = tl("npm-install.txt")
i_add = next(i for i, l in enumerate(npm) if l.startswith("added"))
rows = [("cmd", "npm install firebase-admin server-only")] + [("warn", l) for l in npm[:2]] + [("dim", "… (eslint 플러그인끼리의 버전 경고가 이어져요)")] + \
       [("out", npm[i_add]), ("out", npm[i_add + 2]), ("warn", next(l for l in npm if "vulnerabilities" in l))]
th, thh, cy = term(96, 196, 1100, rows, 22, "터미널 · ~/next-cafe")
o.append(th)
o.append(tint(1, 112, cy(4) - 17, 1068, 33, GR, 0.25))
fp = ed("f118", "package.json", 1250, 196, 574, 22, 10, 23)
o.append(fp.html())
o.append(fp.tint(2, li(fp, 15), 1, NXS))
o.append(fp.tint(2, li(fp, 19), 1, NXS))
o.append(tag(1250, fp.top + fp.h + 40, "dependencies에 두 줄이 생겨요", NXS, 2, 26, False, w=574))
o.append(say(96, 196 + thh + 40, 1100, "firebase-admin은 서버에서 Firestore를 부르는 도구, server-only는 서버 파일이 브라우저 쪽에 섞이면 빌드를 멈추는 표시예요", INK, 28, 3))
o.append(say(96, 196 + thh + 170, 1100, "7 moderate는 1강에서 설치한 firebase-tools(개발용) 쪽 경고예요", SUB, 24, 4, 400))
o.append(why("서버용과 브라우저용 SDK는 다른 패키지예요. 1강의 firebase는 브라우저용이에요", 5))
W("min1", o, "먼저 패키지 두 개를 설치해요. firebase-admin은 서버에서 Firestore를 다루는 공식 도구, Admin SDK예요. 1강에서 설치한 firebase 패키지는 브라우저용 웹 SDK라서 이름도 하는 일도 달라요. server-only는 Supabase 2강에서 lib/db.ts에 붙였던 그 표시예요. 이 파일을 브라우저 쪽 코드가 불러오면 빌드를 멈춰 줘요. 설치하면 eslint 플러그인끼리 버전이 맞지 않는다는 경고가 길게 나오는데 오늘 일과는 상관없어요. 마지막 줄의 7 moderate severity vulnerabilities는 npm audit으로 따라가 보면 1강에서 개발용으로 설치한 firebase-tools가 쓰는 패키지들이에요. 배포하는 앱 코드에 들어가는 것은 아니에요. 버전은 찍은 날 기준이에요." + TERM)

o = [sec("min2")] + head(P2, "서비스 계정 키 파일을 받아요", BL)
o.append(steps_card(96, 196, 960, 620, "콘솔에서 누르는 순서", [
    (f"{ui('Settings')}(설정) > {ui('Service accounts')}(서비스 계정) 탭을 열어요", None),
    (f"{ui('Generate New Private Key')}(새 비공개 키 생성)를 눌러요", None),
    (f"확인 창에서 {ui('Generate Key')}(키 생성)를 눌러요", None),
    ("내려받은 JSON 파일을 열어 오른쪽 세 칸을 찾아요", None)],
    ("메뉴가 안 보이면 공식 문서의 링크 주소로 바로 열어요", "console.firebase.google.com/project/_/settings/serviceaccounts/adminsdk"), FSC, 30))
kj = ["{", '  "project_id": "demo-next-cafe",', '  "private_key": "-----BEGIN PRIVATE KEY-----\\nMIIE…",', '  "client_email": "firebase-adminsdk@demo-next-cafe.iam.gserviceaccount.com",', "  …", "}"]
fk = ted(1096, 196, 728, kj, "demo-next-cafe-….json", 18, path="받은 키 파일 (연습용 값)", clip=True)
o.append(up(fk.html(), 1))
o.append(fk.tint(2, 1, 3, KEYC, 0.28))
o.append(tag(1096, fk.top + fk.h + 40, "오늘 쓰는 칸은 이 셋이에요. 다른 칸은 줄였어요", KEYC, 2, 26, False, w=728))
o.append(say(1096, 590, 728, "이 파일 하나로 프로젝트의 모든 데이터를 읽고 써요", ERRC, 28, 3))
o.append(say(1096, 680, 728, "저장소에 올리지 않아요. 세 값을 .env.local로 옮기고 파일은 안전한 곳에 둬요", INK, 26, 4, 400))
o.append(why("키 파일은 비밀번호와 같아요. 코드 폴더 밖에 두면 git에 실수로 올라가지 않아요", 5))
W("min2", o, "Admin SDK는 서비스 계정이라는 서버용 계정으로 Firebase에 들어가요. 키는 Firebase 콘솔에서 받아요. 설정의 서비스 계정 탭에서 새 비공개 키 생성을 누르고, 확인 창에서 키 생성을 누르면 JSON 파일이 하나 내려와요. 왼쪽 칸에는 영문 콘솔의 이름과 한국어 문서의 이름을 나란히 적었어요. 메뉴가 안 보이면 칸 아래의 주소로 열어요. 오른쪽은 파일 모양이에요. 오늘 쓰는 칸은 project_id, private_key, client_email 셋이에요. 값은 에뮬레이터 연습용으로 만든 가짜이고 키는 가렸어요. Firebase 문서는 이 파일을 안전하게 보관하라고 하고, 새어 나가면 남이 이 프로젝트의 사용자인 척할 수도 있다고 적어 둬요. 그래서 저장소에 올리지 않고, 세 값만 .env.local로 옮겨요. 누르는 순서와 문서 내용은 firebase.google.com/docs/admin/setup을 2026-12-23에 본 기준이에요.")

o = [sec("min3")] + head(P2, "세 값을 .env.local에 옮겨요", BL)
ex = ed("f118", ".env.example", 96, 196, 1100, 22, 14, 20)
o.append(ex.html())
envl = RES["env_local"].rstrip("\n").split("\n")
envl = envl[envl.index(next(l for l in envl if l.startswith("# 서버 전용"))):]
envl = [l for l in envl if not l.startswith("FIREBASE_AUTH_EMULATOR")]
fe = ted(96, 196 + ex.h + 30, 1100, envl, ".env.local", 21, path="에뮬레이터 연습용 값, 키는 가렸어요", clip=True)
o.append(up(fe.html(), 1))
o.append(fe.tint(2, 1, 3, KEYC, 0.25))
o.append(fe.tint(3, 4, 1, FSC, 0.25))
cols = [("키 파일의 칸", 264), ("env 이름", 330)]
rws = [("project_id", "FIREBASE_PROJECT_ID"), ("client_email", "FIREBASE_CLIENT_EMAIL"), ("private_key", "FIREBASE_PRIVATE_KEY")]
o.append(rows_table(1230, 196, 594, cols, rws, 21, 70, 21, {(k, 1): KEYC for k in range(3)}, attrs=rise(2), mono_cols=(0, 1)))
o.append(say(1230, 520, 594, "키는 큰따옴표로 감싸 한 줄로 붙여 넣어요. 줄바꿈은 \\n 글자로 들어가요", INK, 25, 2))
o.append(say(1230, 650, 594, "FIRESTORE_EMULATOR_HOST가 있으면 Admin SDK가 에뮬레이터로 가요. 배포에는 넣지 않아요", FSC, 25, 3))
o.append(caption(790, "연습용 키는 node scripts/make-demo-key.mjs가 만들어 .env.local에 네 줄로 넣어요", 3, KEYC, 26, 96, 1400))
o.append(why("NEXT_PUBLIC_을 붙이지 않아요. 이 값은 브라우저로 보내면 안 돼요", 4))
W("min3", o, "Next.js 9강에서 배운 대로 값은 .env.local에 둬요. 위는 저장소에 올리는 .env.example이에요. 이름만 적고 값은 비워요. 아래가 강사의 .env.local이에요. 키 파일의 project_id, client_email, private_key를 오른쪽 표처럼 세 이름으로 옮겨요. private_key는 여러 줄짜리 글이라서 큰따옴표로 감싸 한 줄로 붙여 넣어요. 키 파일에는 줄바꿈이 \\n 두 글자로 적혀 있어요. 마지막 줄 FIRESTORE_EMULATOR_HOST는 연습할 때만 넣어요. Firebase 문서에 따르면 이 값이 있으면 Admin SDK가 알아서 에뮬레이터로 가요. 그래서 오늘 실습의 키는 진짜가 아니어도 돼요. 교안 실습 3의 make-demo-key.mjs가 연습용 키를 만들어 이 네 줄을 넣어 줘요. 슬라이드의 키는 가운데를 줄인 것이라 옮겨 적으면 읽지 못해요. 셋 다 NEXT_PUBLIC_을 붙이지 않아요. 붙이면 어떻게 되는지는 5파트에서 봐요.")

o = [sec("min4")] + head(P2, "lib/firebase/admin.ts: 서버에서 쓰는 Firestore", BL)
fa = ed("f118", "lib/firebase/admin.ts", 96, 184, 1100, 22, 0, 17)
o.append(fa.html())
o.append(fa.lsp(1, li(fa, 1), 1, NXS))
o.append(tag(1240, fa.cy(li(fa, 1)), "서버 밖으로 못 나가게 막아요", NXS, 1, 26))
o.append(fa.lsp(2, li(fa, 6), 3, GRAY))
o.append(tag(1240, fa.cy(li(fa, 7)), "파일을 다시 읽어도 앱은 하나만", GRAY, 2, 26))
o.append(fa.lsp(3, li(fa, 9), 6, KEYC))
o.append(tag(1240, fa.cy(li(fa, 11)), "서비스 계정 키의 세 값", KEYC, 3, 26))
o.append(fa.lsp(4, li(fa, 13), 1, OR))
o.append(tag(1240, fa.cy(li(fa, 13)), "\\n 글자를 진짜 줄바꿈으로", OR, 4, 26))
o.append(fa.lsp(5, li(fa, 17), 1, FSC))
o.append(lspot_off(6))
o.append(tag(1240, fa.cy(li(fa, 17)), "adminDb를 data/ 파일들이 써요", FSC, 5, 26, w=584))
o.append(why("서버 전용 파일을 하나로 모으면 키를 읽는 곳도 한 곳이에요", 6))
W("min4", o, "서버에서 쓸 Firestore를 만드는 파일이에요. Supabase 2강의 lib/db.ts와 같은 자리예요. 첫 줄 import server-only는 이 파일이 브라우저 쪽에 섞이면 빌드를 멈추게 해요. 6~8번째 줄은 이미 만든 앱이 있으면 그것을 쓰고 없을 때만 initializeApp을 불러요. next dev는 파일을 고칠 때마다 다시 읽는데, 그때마다 앱을 또 만들면 이미 있다는 오류가 나요. 9~14번째 줄의 cert에 서비스 계정 키의 세 값을 넣어요. 13번째 줄 replace는 .env에 \\n 두 글자로 적힌 줄바꿈을 진짜 줄바꿈으로 바꿔요. 이 줄이 왜 필요한지는 5파트에서 실제 오류로 봐요. 마지막 줄의 adminDb를 data/menus.ts가 가져다 써요. 주석은 수업 코드 그대로예요." + PRET)

o = [sec("min5")] + head(P2, "menus.json의 메뉴 네 개를 Firestore로 옮겨요", BL)
fs_ = ed("f118", "scripts/seed-menus.mjs", 96, 184, 1080, 18, 0, 22)
o.append(fs_.html())
o.append(fs_.tint(1, li(fs_, 2), 1, GRAY, 0.3))
o.append(fs_.tint(2, li(fs_, 16), 6, FSC, 0.22))
o.append(fs_.boxw(3, li(fs_, 19), "String(menu.id)", OR))
rows = [("cmd", "node --env-file=.env.local \\"), ("cont", "  scripts/seed-menus.mjs"), ("warn", cut(tl("seed.txt")[0], 44)), ("ok", tl("seed.txt")[1])]
th, thh, cy = term(1210, 184, 614, rows, 19, "터미널 · ~/next-cafe")
o.append(up(th, 1))
o.append(tag(1210, 184 + thh + 40, "경고 한 줄은 5파트에서 봐요", GRAY, 1, 24, False))
o.append(say(1210, 500, 614, "batch에 네 개를 모아 commit으로 한 번에 써요", FSC, 26, 2))
o.append(say(1210, 620, 614, "문서 ID는 메뉴 번호를 글자로 바꾼 값이에요 (\"1\", \"2\")", OR, 26, 3))
o.append(why("batch로 묶으면 네 개가 다 들어가거나 하나도 안 들어가요", 4))
W("min5", o, "메뉴 네 개를 Firestore로 옮기는 스크립트예요. 한 번만 돌리면 돼요. 2번째 줄 주석처럼 node --env-file=.env.local로 실행해서 .env.local의 값을 읽어요. 위쪽은 admin.ts와 같은 cert예요. 이 스크립트는 Next 밖에서 도니까 server-only는 쓰지 않아요. 아래쪽에서 menus.json을 읽고, batch에 메뉴마다 set을 쌓은 뒤 commit으로 한꺼번에 보내요. batch는 모두 성공하거나 모두 실패해요. 문서 ID는 String(menu.id)라서 1번 메뉴의 문서 ID는 글자 1이에요. 실행하면 경고 한 줄 뒤에 메뉴 4개를 옮겼어요가 찍혀요. 경고는 5파트에서 봐요." + PRET + TERM)

o = [sec("min6")] + head(P2, "에뮬레이터 화면에서 menus를 확인해요", BL)
we = win(96, 184, 1100, "emu-menus", UIH + "2", 280, 680)
o.append(we.html())
o.append(outline(1, *we.rect(52, 420, 290, 40), FSC))
o.append(outline(2, *we.rect(348, 420, 290, 180), FSC))
o.append(outline(3, *we.rect(644, 462, 580, 196), FSC))
cols = [("Firestore", 290), ("Supabase 2강의 Postgres", 300)]
rws = [("컬렉션 menus", "표 menus"), ("문서 \"2\"", "id가 2인 줄"), ("필드 soldOut", "칸 sold_out")]
o.append(rows_table(1240, 196, 590, cols, [(e(a_), b_) for a_, b_ in rws], 24, 76, 22, {(k, 0): FSC for k in range(3)}, attrs=rise(4)))
o.append(say(1240, 560, 584, "문서 안의 id도 숫자로 따로 넣었어요. 정렬과 다음 번호에 써요", INK, 26, 5))
o.append(caption(we.y + we.h + 40, "라떼 문서의 soldOut은 true예요. menus.json과 같은 값이 그대로 들어왔어요", 5, INK, 28, w=1100))
th, thh, _ = term(96, we.y + we.h + 140, 1100, [("cmd", "npx firebase emulators:start --project demo-next-cafe"), ("ok", next(l for l in LOG["emulators"] if "All emulators ready" in l).strip("│ ").strip()), ("out", next(l for l in LOG["emulators"] if "View Emulator UI" in l).strip("│ ").strip())], 22, "터미널 · 1강에서 켜던 그대로")
o.append(up(th, 6))
W("min6", o, "에뮬레이터 UI의 Firestore 탭을 열어 봐요. 왼쪽 칸에 menus 컬렉션이 생겼고, 가운데에 문서 1부터 4까지 있어요. 문서 2를 누르면 오른쪽에 필드가 보여요. id 2, image, name 라떼, price 5000, soldOut true예요. Supabase 2강의 Postgres와 짝지으면 컬렉션은 표, 문서는 줄, 필드는 칸이에요. 다른 점은 표를 미리 만들지 않았다는 거예요. 처음 쓸 때 컬렉션이 생겨요. 문서 ID는 글자 2이고, 그 안의 id 필드는 숫자 2예요. 숫자 id는 3파트에서 정렬과 다음 번호를 정할 때 써요. 클라우드 프로젝트에서는 Firebase 콘솔의 Firestore Database 메뉴에서 같은 모양을 봐요." + EMU)

o = [sec("min7")] + head(P2, "getMenus: 이름은 그대로, 읽는 곳만 바꿔요", BL)
f7 = ed("f117", "data/menus.ts", 96, 240, 852, 20, 12, 26, path="1강")
f8 = ed("f118", "data/menus.ts", 972, 240, 852, 20, 12, 23, path="2강")
o.append(flag(96, 184, "1강 · menus.json", GRAY))
o.append(flag(972, 184, "2강 · Firestore", FSC))
o += [f7.html(), f8.html()]
o.append(f7.tint(1, li(f7, 13), 1, GRAY, 0.3))
o.append(f8.tint(1, li(f8, 14), 1, FSC, 0.3))
o.append(f7.tint(2, li(f7, 21), 3, GR, 0.18))
o.append(f8.tint(2, li(f8, 17), 3, GR, 0.18))
o.append(f7.tint(3, li(f7, 24), 2, GRAY, 0.3))
o.append(f8.tint(3, li(f8, 20), 3, FSC, 0.3))
y = max(f7.top + f7.h, f8.top + f8.h) + 36
o.append(caption(y, "\"use cache\"와 cacheTag(\"menus\")는 그대로예요. 함수 이름과 돌려주는 모양이 같아서 페이지는 고치지 않아요", 4, INK, 28))
o.append(why("orderBy(\"id\")로 읽으면 메뉴판이 늘 번호 순서예요", 5))
W("min7", o, "data/menus.ts의 getMenus를 1강과 나란히 놓았어요. 왼쪽은 menus.json 파일을 읽었고, 오른쪽은 adminDb의 menus 컬렉션을 읽어요. 위쪽의 menusRef는 컬렉션을 가리키는 값이에요. 가운데의 use cache, cacheLife, cacheTag는 그대로예요. 메뉴는 자주 바뀌지 않으니 Next.js 7강에서 배운 대로 캐시해 두고, 바뀔 때 updateTag로 지워요. 아래쪽이 달라요. menusRef.orderBy id로 번호 순서로 읽고, get으로 문서 묶음을 받아요. snap.docs의 문서마다 data를 꺼내면 Menu 모양이 나와요. 함수 이름과 돌려주는 값이 같으니 /menu, /admin, /api/menus 페이지는 한 줄도 바꾸지 않아요. 맨 위 import도 바뀌었어요. fs 대신 server-only와 adminDb를 가져와요." + PRET)

o = [sec("min8")] + head(P2, "/menu가 Firestore의 문서로 그려져요", BL)
wm = win(96, 184, 720, "menu", HOST + "/menu", 820, 1310)
o.append(wm.html())
o.append(outline(1, *wm.rect(108, 1188, 52, 30), ERRC))
o.append(outline(1, *wm.rect(55, 1266, 130, 28), ERRC))
dv = clean(LOG["dev-f118"])
i1 = next(i for i, l in enumerate(dv) if l.startswith("Firestore에서"))
g1 = next(i for i, l in enumerate(dv) if l.startswith(" GET /menu"))
g2 = next(i for i, l in enumerate(dv) if l.startswith(" GET /menu") and i > g1)
rows = [("ok", dv[i1]), ("dim", dv[i1 + 1]), ("out", dv[g1]), ("dim", dv[g1 + 1]), ("dim", "…"), ("out", dv[g2])]
th, thh, cy = term(860, 184, 964, rows, 19, "next dev 터미널 · /menu를 두 번 열었을 때 (경고 줄은 뺐어요)")
o.append(up(th, 2))
o.append(tint(2, 876, cy(0) - 14, 932, 29, GR, 0.25))
o.append(tag(860, 184 + thh + 40, "처음 한 번만 Firestore에서 읽어요", GR, 2, 26, False))
o.append(tag(860, 184 + thh + 100, "Cache로 시작하는 줄은 캐시가 다시 보여 준 기록이에요", GRAY, 3, 24, False, w=964))
o.append(caption(wm.y + wm.h + 40, "seed에서 soldOut이 true였던 라떼가 품절로 나와요", 4, INK, 28, w=720))
W("min8", o, "next dev를 켜고 /menu를 열어요. 라떼 카드에 품절 표시와 오늘은 품절이에요가 나와요. 방금 Firestore에 넣은 라떼 문서의 soldOut true가 그대로 화면까지 온 거예요. 오른쪽 next dev 터미널을 봐요. 처음 /menu를 열 때 Firestore에서 메뉴를 읽어요가 한 번 찍혀요. getMenus 안의 console.log예요. 바로 아래 Cache로 시작하는 줄은 Next가 캐시해 둔 결과를 쓰면서 그때의 기록을 다시 보여 준 거예요. 두 번째로 열면 Cache 줄만 나오고 진짜 줄은 없어요. Firestore에 다시 가지 않았다는 뜻이에요. 공지를 읽는 줄과 경고 줄은 빼고 옮겼어요." + SHOT + TERM)

# =====================================================================================================================
# Part 3: one at a time
# =====================================================================================================================
o = [sec("p3add")] + head(P3, "addMenu: 다음 번호는 트랜잭션 안에서 정해요", NXS)
fd = ed("f118", "data/menus.ts", 96, 184, 1100, 20, 24, 34)
o.append(fd.html())
o.append(fd.tint(1, li(fd, 27), 1, NXS))
o.append(tag(1240, fd.cy(li(fd, 27)), "읽기와 쓰기를 한 묶음으로", NXS, 1, 26))
o.append(fd.tint(2, li(fd, 28), 2, FSC))
o.append(tag(1240, fd.cy(li(fd, 28)) + 15, "가장 큰 id 하나를 읽고 +1", FSC, 2, 26))
o.append(fd.tint(3, li(fd, 31), 1, OR))
o.append(tag(1240, fd.cy(li(fd, 31)), "문서 \"5\"를 새로 만들어요", OR, 3, 26))
wa = win(96, 630, 560, "admin-add", HOST + "/admin", 190, 560)
o.append(up(wa.html(), 4))
o.append(outline(4, *wa.rect(30, 512, 900, 42), GR))
wb = win(700, 630, 760, "emu-add", UIH + "5", 290, 680)
o.append(up(wb.html(), 4))
o.append(outline(4, *wb.rect(644, 462, 580, 196), FSC))
o.append(say(1500, 650, 324, "/admin에서 바닐라라떼 6000원을 더하면 문서 5가 생겨요", INK, 25, 4))
o.append(why("번호를 읽고 쓰는 사이에 다른 요청이 끼어들지 못하게 트랜잭션으로 묶어요", 5))
W("p3add", o, "메뉴 추가예요. 1강에서는 파일 전체를 읽어 가장 큰 번호에 1을 더하고 파일을 다시 썼어요. 2강에서는 runTransaction 안에서 같은 일을 해요. 먼저 tx.get으로 id가 가장 큰 문서 하나만 읽어요. orderBy id desc에 limit 1이에요. 문서가 하나도 없으면 0으로 시작해요. 그 번호에 1을 더해서 tx.create로 문서를 만들어요. create는 같은 ID의 문서가 이미 있으면 실패해요. 트랜잭션 안에서는 읽기를 모두 먼저 하고 쓰기를 나중에 해야 해요. Firebase 문서에 적힌 규칙이에요. 아래는 /admin에서 바닐라라떼 6000원을 더한 실제 화면과, 에뮬레이터에 생긴 문서 5예요. 문서 내용은 firebase.google.com/docs/firestore/manage-data/transactions를 2026년 12월에 본 기준이에요." + PRET + SHOT + EMU)

o = [sec("p3race")] + head(P3, "관리자 둘이 같은 순간에 메뉴를 더하면", NXS)
fr1 = ed("tools", "race.mjs", 96, 184, 1000, 18, 15, 21, path="scripts › race.mjs · 트랜잭션 없이")
fr2 = ed("tools", "race.mjs", 96, 184 + fr1.h + 20, 1000, 18, 33, 35, path="두 메뉴를 동시에 더해요")
o += [fr1.html(), fr2.html()]
o.append(fr1.tint(1, li(fr1, 17), 3, ERRC, 0.18))
o.append(fr2.tint(1, li(fr2, 34), 1, NXS, 0.25))
rr = tl("race.txt")[1:]
rows = [("cmd", "node --env-file=.env.local scripts/race.mjs"), ("out", rr[0]), ("err", cut(rr[1], 50)), ("ok", rr[2]), ("out", rr[3]), ("ok", rr[4]), ("ok", rr[5])]
th, thh, cy = term(1130, 184, 694, rows, 20, "터미널 · 경고 줄은 뺐어요")
o.append(up(th, 2))
o.append(tag(1130, 184 + thh + 40, "트랜잭션 없이: 둘 다 5번을 골라 하나가 실패", ERRC, 2, 24, False, w=694))
o.append(tag(1130, 184 + thh + 100, "트랜잭션으로: 늦은 쪽이 다시 읽고 6번으로 들어가요", GR, 3, 24, False, w=694))
o.append(caption(fr2.top + fr2.h + 40, "트랜잭션은 읽은 문서가 그사이 바뀌면 함수를 처음부터 다시 돌려요", 4, NXS, 28, w=1000))
W("p3race", o, "트랜잭션이 정말 필요한지 실험했어요. 이 스크립트는 5번과 6번을 만들었다가 지우니, 메뉴가 네 개일 때만 돌려요. 앞 장에서 더한 바닐라라떼가 있으면 에뮬레이터 UI의 menus에서 그 문서를 먼저 지우거나, 17쪽의 삭제 버튼을 만든 뒤에 돌려요. scripts 폴더에 저장한 race.mjs는 관리자 두 명이 같은 순간에 바닐라라떼와 콜드브루를 더하는 상황이에요. Promise.allSettled로 두 함수를 동시에 불러요. 먼저 트랜잭션 없이 마지막 번호를 읽고 따로 create하는 addPlain이에요. 둘 다 마지막 번호 4를 읽고 5번을 만들려고 해서, 늦은 쪽이 ALREADY_EXISTS로 실패했어요. create가 아니라 덮어쓰는 set을 썼다면 오류 없이 앞 메뉴가 사라졌을 거예요. 다음은 addMenu와 같은 트랜잭션이에요. 둘 다 성공했고 콜드브루는 5번, 바닐라라떼는 6번이에요. 늦은 쪽의 트랜잭션은 읽은 값이 바뀐 것을 알고 함수를 다시 돌렸어요. 그래서 트랜잭션 안의 함수는 여러 번 돌 수 있다고 문서에 적혀 있어요. 실패 메시지는 에뮬레이터의 문구라서 클라우드와 다를 수 있어요." + TERM)

o = [sec("p3toggle")] + head(P3, "toggleMenuSoldOut: 문서 하나의 필드만 바꿔요", NXS)
ft = ed("f118", "data/menus.ts", 96, 184, 960, 20, 35, 48)
o.append(ft.html())
o.append(ft.tint(1, li(ft, 37), 1, FSC))
o.append(ft.tint(2, li(ft, 39), 4, ERRC, 0.16))
o.append(ft.tint(3, li(ft, 44), 2, OR))
o.append(tag(96, ft.top + ft.h + 40, "없는 번호면 1강과 같은 오류를 던져요", ERRC, 2, 24, False))
o.append(tag(96, ft.top + ft.h + 90, "update는 soldOut 필드만 바꾸고 나머지는 그대로 둬요", OR, 3, 24, False))
wt = win(1100, 184, 724, "admin-toggle", HOST + "/admin", 312, 560)
o.append(up(wt.html(), 4))
o.append(outline(4, *wt.rect(288, 379, 54, 24), ERRC))
we = win(1100, wt.y + wt.h + 30, 724, "emu-toggle", UIH + "3", 420, 670)
o.append(up(we.html(), 5))
o.append(chip(1120, we.y + we.h + 24, "soldOut: true (boolean)", FSC, fade(5), 22))
o.append(why("읽고 뒤집어 쓰는 사이에 값이 바뀌면 트랜잭션이 다시 읽어요", 6))
W("p3toggle", o, "품절 버튼이 부르는 toggleMenuSoldOut이에요. menusRef.doc String id로 문서 하나를 가리켜요. 트랜잭션 안에서 그 문서를 읽고, 없으면 1강과 같은 없는 메뉴예요 오류를 던져요. 있으면 soldOut을 뒤집어 tx.update로 그 필드만 써요. 1강은 배열 전체를 파일에 다시 썼지만, 여기서는 문서 하나의 필드 하나만 바뀌어요. 오른쪽은 /admin에서 모카의 판매 중을 누른 화면이에요. 모카가 품절로 바뀌었어요. 아래는 에뮬레이터의 문서 3이에요. soldOut이 true예요. 직원 둘이 같은 버튼을 거의 동시에 눌러도 트랜잭션이 읽은 값이 바뀐 것을 알고 다시 읽어서 뒤집어요." + PRET + SHOT + EMU)

o = [sec("p3del")] + head(P3, "deleteMenu: 문서를 지우고 삭제 버튼을 달아요", NXS)
d1 = ed("f118", "data/menus.ts", 96, 184, 900, 21, 49, 52)
d2 = ed("f118", "app/admin/actions.ts", 96, 184 + d1.h + 24, 900, 21, 54, 58)
d3 = ed("f118", "app/admin/page.tsx", 96, d2.top + d2.h + 24, 900, 21, 35, 38)
o += [d1.html(), up(d2.html(), 1), up(d3.html(), 2)]
o.append(d1.tint(None, li(d1, 51), 1, FSC, 0.25))
o.append(d2.tint(1, li(d2, 57), 1, NXS, 0.25))
o.append(d3.tint(2, li(d3, 36), 1, NXS, 0.25))
wd = win(1040, 184, 784, "admin-del", HOST + "/admin", 190, 520)
o.append(up(wd.html(), 3))
dl = tl("delete.txt")[1:]
rows = [("cmd", "node --env-file=.env.local scripts/try-delete.mjs"), ("out", dl[0]), ("ok", dl[1])]
th, thh, cy = term(1040, wd.y + wd.h + 30, 784, rows, 20, "터미널 · 없는 99번을 지워 봐요 (경고 줄은 뺐어요)")
o.append(up(th, 4))
o.append(tag(1040, wd.y + wd.h + 30 + thh + 36, "Supabase 2강의 rowCount처럼 지운 개수를 알려 주지 않아요", ERRC, 4, 24, False, w=784))
o.append(why("없는 문서를 지워도 성공해요. 꼭 있어야 하면 먼저 get으로 확인해요", 5))
W("p3del", o, "1강에는 메뉴 지우기가 없었어요. Supabase 2강에서처럼 오늘 더해요. data/menus.ts의 deleteMenu는 문서를 가리켜 delete를 부르는 한 줄이에요. actions.ts의 removeMenu는 deleteMenu를 부르고 updateTag menus로 메뉴 캐시를 지워요. /admin 페이지는 줄마다 form을 하나 두고 action에 removeMenu.bind null, m.id를 달아요. 버튼을 누르면 그 줄의 번호로 서버 액션이 돌아요. 오른쪽은 바닐라라떼의 삭제를 누른 뒤 화면이에요. 목록이 네 개로 돌아왔어요. 아래는 없는 99번 문서를 지워 본 실험이에요. scripts 폴더에 저장한 try-delete.mjs로 먼저 있는지 물어보면 false인데, 지워도 오류 없이 끝나요. Supabase 2강의 pg는 rowCount로 지운 줄 수를 알려 줬지만 Firestore의 delete는 알려 주지 않아요. 꼭 있어야 하는 경우라면 toggleMenuSoldOut처럼 먼저 읽어서 확인해요." + PRET + SHOT + TERM)

o = [sec("p3cache")] + head(P3, "updateTag가 캐시를 지우면 한 번만 다시 읽어요", NXS)
dv = clean(LOG["dev-f118"])
a0 = next(i for i, l in enumerate(dv) if l.startswith(" GET /admin"))
seg = [l for l in dv[a0 - 1:] if "공지" not in l]
seg = seg[:seg.index(next(l for l in seg if "toggleSoldOut" in l)) + 3]
rows = []
for l in seg:
    kind = "ok" if l.startswith("Firestore에서") else ("dim" if l.startswith(" Cache") else ("warn" if "ƒ" in l else "out"))
    rows.append((kind, l))
th, thh, cy = term(96, 184, 1100, rows, 19, "next dev 터미널 · /admin에서 추가, 품절 순서로 (경고 줄은 뺐어요)")
o.append(th)
for i, (k_, _) in enumerate(rows):
    if k_ == "ok":
        o.append(tint(1, 112, cy(i) - 14, 1068, 29, GR, 0.25))
fc = ed("f118", "app/admin/actions.ts", 1240, 184, 584, 19, 44, 53)
o.append(up(fc.html(), 2))
o.append(fc.tint(2, li(fc, 46), 1, NXS))
o.append(fc.tint(2, li(fc, 52), 1, NXS))
o.append(say(1240, fc.top + fc.h + 40, 584, "Server Action이 끝나면 화면을 다시 그리면서 getMenus가 한 번 진짜로 돌아요", INK, 26, 3))
o.append(say(1240, fc.top + fc.h + 200, 584, "그 사이의 GET /admin은 모두 Cache예요", SUB, 25, 4, 400))
W("p3cache", o, "캐시가 언제 Firestore에 가는지 dev 터미널로 봐요. 초록 줄이 진짜로 읽은 줄이에요. /admin을 열 때는 Cache 줄만 나와요. 메뉴 추가 버튼을 누르면 createMenu가 돌고, 그 안의 updateTag menus가 메뉴 캐시를 지워요. 그래서 바로 이어서 화면을 다시 그릴 때 Firestore에서 메뉴를 읽어요가 한 번 찍혀요. 그다음 GET /admin은 다시 Cache예요. 품절 버튼도 똑같아요. toggleSoldOut 3 뒤에 한 번만 진짜로 읽어요. 앞에서 배운 updateTag가 Firestore에서도 그대로 일해요. 6파트에서 보겠지만 Firestore는 읽은 문서 수만큼 돈을 세니까 이 차이가 중요해요." + PRET + TERM)

o = [sec("p3rules")] + head(P3, "규칙에 menus를 더해요: 읽기만 열어요", NXS)
frl = ed("f118", "firestore.rules", 96, 184, 1000, 21)
o.append(frl.html())
o.append(frl.tint(1, li(frl, 12), 4, RUL, 0.3))
o.append(tag(96, frl.top + frl.h + 40, "write: false라서 브라우저는 menus에 쓸 수 없어요", RUL, 1, 26, False))
fw = ed("e_browser_write", "components/TryWrite.tsx", 1130, 184, 694, 19, 10, 14, path="실험용 /try-write 페이지")
o.append(up(fw.html(), 2))
wr = win(1130, fw.top + fw.h + 24, 694, "tryw-read", HOST + "/try-write", 70, 240)
o.append(up(wr.html(), 2))
o.append(outline(2, *wr.rect(332, 205, 120, 20), GR))
o.append(say(1130, wr.y + wr.h + 30, 694, "웹 SDK로 읽기는 돼요. 4개가 와요", BRW, 26, 2))
o.append(say(96, 892, 1728, "그런데 seed와 /admin의 추가는 됐어요. Admin SDK는 이 규칙을 건너뛰어요", NXS, 28, 3))
o.append(why("규칙은 브라우저를 막는 문이에요. 서버의 Admin SDK는 IAM 권한으로 들어가요", 4))
W("p3rules", o, "firestore.rules에 menus 줄을 더해요. 11~15번째 줄이에요. 누구나 읽을 수 있고, 쓰기는 if false라서 아무도 못 해요. 1강의 손님 한마디 줄은 그대로예요. 오른쪽은 규칙을 확인하려고 만든 실험 페이지예요. 브라우저에서 웹 SDK로 menus를 읽으면 읽기 성공 문서 4개가 나와요. 그런데 이상하죠. 쓰기를 막았는데 seed 스크립트와 /admin의 메뉴 추가는 잘 됐어요. Firebase 문서에 서버용 라이브러리는 보안 규칙을 모두 건너뛴다고 적혀 있어요. 서버는 규칙 대신 Google Cloud의 IAM 권한으로 들어가요. 그래서 서비스 계정 키를 가진 쪽은 무엇이든 할 수 있어요. 문서 내용은 firebase.google.com/docs/firestore/security/get-started를 2026년 12월에 본 기준이에요. 에뮬레이터는 이 파일을 저장하면 다시 읽고 터미널에 Rules updated.를 띄워요." + PRET + SHOT)

o = [sec("p3diff")] + head(P3, "1강에서 바뀐 파일", NXS)
ds = tl("diff-stat.txt")
rows = [("cmd", "git diff --stat f117 f118")] + [("out", l) for l in ds]
th, thh, cy = term(96, 184, 1100, rows, 21, "터미널 · 이 강의를 만든 저장소")
o.append(th)
names = [l.split("|")[0].strip() for l in ds[:-1]]
for k, n in enumerate(names):
    if n in ("lib/firebase/admin.ts", "data/menus.ts", "scripts/seed-menus.mjs"):
        o.append(tint(1, 112, cy(k + 1) - 15, 1068, 31, FSC, 0.22))
    elif n in ("app/admin/actions.ts", "app/admin/page.tsx"):
        o.append(tint(2, 112, cy(k + 1) - 15, 1068, 31, NXS, 0.22))
o.append(say(1240, 200, 584, "새로 쓴 곳", FSC, 28, 1))
o.append(say(1240, 250, 584, "admin.ts, menus.ts, seed 스크립트", INK, 26, 1, 400))
o.append(say(1240, 360, 584, "삭제 때문에 고친 곳", NXS, 28, 2))
o.append(say(1240, 410, 584, "actions.ts의 removeMenu, page.tsx의 삭제 버튼", INK, 26, 2, 400))
o.append(say(1240, 540, 584, "한 줄도 안 바꾼 곳", GR, 28, 3))
o.append(say(1240, 590, 584, "/menu, /api/menus, 키오스크, 장바구니", INK, 26, 3, 400))
o.append(caption(184 + thh + 40, "f117과 f118은 강의를 만든 저장소에만 있어요. 내 폴더에서는 git status --short로 봐요", 4, SUB, 26, w=1100))
W("p3diff", o, "1강과 2강 사이에 바뀐 파일을 git diff --stat으로 모았어요. f117과 f118은 이 강의를 만든 저장소에 붙여 둔 태그라서 내 폴더에는 없어요. 1강을 커밋해 두었다면 git status --short로 같은 목록을 볼 수 있어요. 실습에서 만든 make-demo-key.mjs가 한 줄 더 나와요. 주황 줄이 오늘 새로 쓰거나 크게 바꾼 곳이에요. lib/firebase/admin.ts, data/menus.ts, scripts/seed-menus.mjs예요. 파란 줄은 메뉴 삭제를 더하느라 고친 actions.ts와 admin 페이지예요. firestore.rules에는 menus 다섯 줄, .env.example에는 서버용 값 자리가 생겼어요. package-lock.json이 가장 많이 바뀐 건 npm install이 적은 거라 직접 고치지 않아요. 목록에 없는 /menu, /api/menus, 키오스크, 장바구니는 한 줄도 안 바꿨어요. data/menus.ts의 함수 이름과 돌려주는 모양을 지켰기 때문이에요. Supabase 2강에서 pg로 옮길 때와 같은 방법이에요." + TERM)

# =====================================================================================================================
# Part 4: comparison
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "1강의 파일과 2강의 Firestore", RC)
cols = [("", 300), ("1강 · data/menus.json", 660), ("2강 · Firestore menus", 768)]
rws = [("저장하는 곳", "서버 폴더 안의 파일", "Firestore의 문서 (메뉴 하나에 하나)"),
       ("서버가 여러 대면", "서버마다 파일이 따로", "모두 같은 문서를 읽어요"),
       ("다음 번호", "파일을 읽고 Math.max + 1", "트랜잭션 안에서 가장 큰 id + 1"),
       ("품절 바꾸기", "배열 전체를 파일에 다시 써요", "문서 하나의 soldOut만 update"),
       ("지우기", "없었어요", "doc(id).delete(), 없는 문서도 성공"),
       ("읽는 비용", "없어요", "문서 하나를 읽을 때마다 1번")]
o.append(rows_table(96, 200, 1728, cols, rws, 26, 92, 22, {(k, 2): FSC for k in range(6)} | {(k, 1): GRAY for k in range(6)}, attrs=STAGGER(1)))
o.append(caption(890, "함수 이름은 그대로라서 페이지는 같고, 함수 속만 바뀌었어요", 2, INK, 30))
W("cmp1", o, "1강과 2강을 나란히 놓았어요. 1강은 서버 폴더의 파일 하나에 메뉴 배열을 통째로 담았어요. 2강은 메뉴 하나가 문서 하나예요. 서버가 여러 대여도 모두 같은 Firestore를 보니 같은 메뉴가 나와요. 다음 번호는 1강에서 Math.max로 셌는데, 2강은 트랜잭션 안에서 가장 큰 id 하나만 읽어요. 품절은 1강에서 배열 전체를 다시 썼고, 2강은 문서 하나의 필드 하나만 바꿔요. 지우기는 오늘 처음 생겼어요. 대신 새로 생긴 것이 있어요. Firestore는 읽은 문서 수만큼 쓰임새를 세요. 6파트에서 숫자로 봐요.")

o = [sec("cmp2")] + head(P4, "Firebase의 두 SDK와 Supabase의 두 길", RC)
cols = [("", 260), ("Admin SDK (2강)", 370), ("웹 SDK (1강)", 370), ("pg (Supabase 2강)", 340), ("supabase-js (Supabase 3강)", 388)]
rws = [("도는 곳", "Next 서버", "브라우저", "Next 서버", "브라우저와 서버"),
       ("들고 가는 값", "서비스 계정 키", "웹 앱 설정 (공개)", "DATABASE_URL", "publishable 키"),
       ("규칙", "보안 규칙을 건너뛰어요", "보안 규칙을 지나요", "RLS를 건너뛰어요", "RLS를 지나요"),
       ("값이 새면", "모든 데이터를 읽고 써요", "규칙이 허락한 것만", "모든 표를 읽고 써요", "RLS가 허락한 것만"),
       ("우리가 쓴 곳", "메뉴 읽기, 쓰기, 지우기", "손님 한마디", "메뉴와 주문", "가입과 로그인")]
cl = {}
for k in range(5):
    cl[(k, 1)] = NXS
    cl[(k, 3)] = NXS
    cl[(k, 2)] = BRW
    cl[(k, 4)] = BRW
o.append(rows_table(96, 200, 1728, cols, rws, 25, 100, 22, cl, attrs=rise(1)))
o.append(caption(790, "열쇠가 비밀인 쪽은 규칙을 건너뛰어요. 그래서 그 열쇠는 서버에만 둬요", 2, INK, 30))
o.append(caption(860, "공개된 값으로 들어오는 쪽은 규칙이나 RLS가 지켜요", 3, SUB, 28))
W("cmp2", o, "지금까지 만난 네 가지 길을 한 표에 모았어요. 파란 칸이 서버 쪽, 초록 칸이 브라우저 쪽이에요. 서버 쪽 두 길은 비밀 값을 들고 가요. Firebase는 서비스 계정 키, Supabase는 비밀번호가 든 DATABASE_URL이에요. 이 값으로 들어오면 보안 규칙이나 RLS를 건너뛰어요. 브라우저 쪽 두 길은 누구에게 보여도 되는 값으로 들어오고, 대신 규칙이나 RLS가 막아 줘요. Supabase 3강의 supabase-js는 우리 수업에서 서버에서 로그인을 맡았지만 원래 브라우저에서도 쓰는 도구라 브라우저 쪽에 두었어요. 기준은 하나예요. 비밀 열쇠는 서버에만 두고, 누가 무엇을 바꿀 수 있는지는 서버 코드가 정해요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "브라우저에서 menus에 쓰면 PERMISSION_DENIED", ERRC)
fw = ed("e_browser_write", "components/TryWrite.tsx", 96, 184, 960, 21, 15, 23, path="잘못된 예 · components › TryWrite.tsx")
o.append(fw.html())
o.append(fw.tint(1, li(fw, 18), 1, ERRC, 0.25))
ww = win(1100, 184, 724, "tryw-write", HOST + "/try-write", 70, 250)
o.append(up(ww.html(), 2))
o.append(outline(3, *ww.rect(180, 206, 600, 20), ERRC))
frl = ed("f118", "firestore.rules", 96, fw.top + fw.h + 40, 960, 21, 11, 15)
o.append(up(frl.html(), 4))
o.append(frl.boxw(4, li(frl, 14), "allow write: if false;", ERRC))
o.append(say(1100, ww.y + ww.h + 40, 724, "@ L14는 firestore.rules의 14번째 줄이에요", ERRC, 28, 4))
o.append(say(1100, ww.y + ww.h + 150, 724, "메뉴를 바꾸려면 Server Action으로 서버에 부탁해요", INK, 26, 5))
W("er1", o, "규칙이 정말 막는지 일부러 잘못 만든 페이지로 실험했어요. 브라우저 컴포넌트에서 웹 SDK의 setDoc으로 menus의 문서 1, 아메리카노의 가격을 100원으로 바꿔 봐요. 버튼을 누르면 화면에 FirebaseError, permission-denied, PERMISSION_DENIED false for update @ L14가 나와요. L14는 firestore.rules의 14번째 줄, allow write if false예요. 이 줄 때문에 막혔다는 뜻이에요. 아메리카노 값은 그대로예요. 메뉴를 바꾸고 싶으면 /admin처럼 Server Action을 거쳐 서버의 Admin SDK가 쓰게 해요. 이 메시지는 에뮬레이터에서 본 문구예요." + SHOT)

o = [sec("er2")] + head(P5, "클라이언트 컴포넌트에서 admin.ts를 부르면 빌드가 멈춰요", ERRC)
fk = ed("e_client_admin", "components/KioskBoard.tsx", 96, 184, 1000, 18, 0, 13, path="잘못된 예 · components › KioskBoard.tsx")
o.append(fk.html())
o.append(fk.tint(1, li(fk, 1), 1, GRAY, 0.3))
o.append(fk.tint(1, li(fk, 5), 1, ERRC, 0.3))
o.append(fk.tint(1, li(fk, 12), 1, ERRC, 0.18))
bs = LOG["build-serveronly"]
j = next(i for i, l in enumerate(bs) if l.startswith("Error: Turbopack"))
msg = bs[j + 2]
m1, m2 = msg[:msg.index(" This API")], msg[msg.index("This API"):]
rows = [("cmd", "npm run build"), ("err", bs[j - 1]), ("err", bs[j]), ("err", m1.replace("Error: ", "")), ("dim", cut(m2, 104)),
        ("out", bs[j + 4]), ("dim", "Import traces:  Client Component Browser"), ("out", "  ./lib/firebase/admin.ts"), ("out", "  ./components/KioskBoard.tsx"), ("out", "  ./app/kiosk/page.tsx")]
th, thh, cy = term(96, fk.top + fk.h + 24, 1728, rows, 17, "터미널 · next build")
o.append(up(th, 2))
o.append(tint(3, 112, cy(3) - 13, 1696, 26, ERRC, 0.25))
o.append(say(1130, 200, 694, "import \"server-only\"가 일을 한 거예요", ERRC, 28, 3))
o.append(say(1130, 300, 694, "키가 든 파일이 브라우저로 가기 전에 빌드가 멈춰요", INK, 26, 3, 400))
o.append(say(1130, 420, 694, "고치기: 서버 컴포넌트나 /api/menus에서 읽어 넘겨요", GR, 26, 4))
W("er2", o, "키오스크 화면을 고치다가 클라이언트 컴포넌트에서 adminDb를 바로 불러 봤어요. use client 파일 5번째 줄에서 lib/firebase/admin을 가져오고, useEffect 안에서 menus를 읽어요. npm run build를 하면 바로 멈춰요. server-only에 기대는 모듈을 React 클라이언트 컴포넌트로 가져오고 있다는 오류예요. 아래 Import traces는 admin.ts에서 KioskBoard.tsx를 거쳐 app/kiosk/page.tsx까지 이어진 길을 보여 줘요. 41개 오류 중 나머지는 Admin SDK가 쓰는 child_process 같은 Node 전용 모듈을 브라우저에서 찾을 수 없다는 줄이에요. admin.ts 첫 줄의 import server-only 덕분에 키가 든 코드가 브라우저로 가기 전에 멈췄어요. 고치려면 서버 컴포넌트에서 getMenus를 부르거나, 원래 키오스크처럼 /api/menus를 fetch해요." + PRET + TERM)

o = [sec("er3")] + head(P5, "키에 NEXT_PUBLIC_을 붙이면 브라우저 파일에 들어가요", ERRC)
lk = ["FIREBASE_PRIVATE_KEY=\"-----BEGIN PRIVATE KEY-----\\nMIIE…\"", "NEXT_PUBLIC_FIREBASE_PRIVATE_KEY=\"-----BEGIN PRIVATE KEY-----\\nMIIE…\""]
fl = ted(96, 184, 1100, lk, ".env.local", 21, path="잘못된 예 · 키는 가렸어요", clip=True)
o.append(fl.html())
o.append(fl.tint(1, 1, 1, ERRC, 0.3))
fl2 = ed("e_leak", "components/KioskBoard.tsx", 96, fl.top + fl.h + 24, 1100, 21, 8, 11, path="잘못된 예 · components › KioskBoard.tsx")
o.append(up(fl2.html(), 1))
o.append(fl2.tint(1, li(fl2, 10), 1, ERRC, 0.25))
bl = LOG["build-leak"]
rows = [("cmd", "npm run build"), ("ok", next(l for l in bl if "Compiled successfully" in l)), ("cmd", "grep -rl \"BEGIN PRIVATE KEY\" .next/static"), ("err", tl("leak-files.txt")[0]),
        ("cmd", "grep -rho \"BEGIN PRIVATE KEY-----.\\{0,20\\}\" .next/static"), ("err", tl("leak-grep.txt")[0])]
th, thh, cy = term(96, fl2.top + fl2.h + 30, 1728, rows, 20, "터미널 · 빌드는 성공해요 (키는 가렸어요)")
o.append(up(th, 2))
o.append(say(1240, 190, 584, "빌드는 오류 없이 끝나요", INK, 28, 2))
o.append(say(1240, 280, 584, "그런데 손님에게 보내는 .next/static 파일에 키가 글자 그대로 들어가요", ERRC, 28, 3))
o.append(say(96, fl2.top + fl2.h + 30 + thh + 36, 1728, "이미 배포했다면 콘솔에서 그 키를 지우고 새로 만들어요", INK, 28, 4))
W("er3", o, "키 이름에 NEXT_PUBLIC_을 붙이면 어떻게 될까요. .env.local에 NEXT_PUBLIC_FIREBASE_PRIVATE_KEY를 더하고, 클라이언트 컴포넌트에서 console.log로 찍어 봤어요. npm run build는 오류 없이 성공해요. server-only도 이 경우는 못 막아요. 값만 쓰고 admin.ts는 부르지 않았으니까요. 그런데 .next/static 폴더를 grep으로 찾아보면 chunks 파일 하나에 BEGIN PRIVATE KEY로 시작하는 키가 그대로 있어요. 이 폴더는 손님 브라우저로 보내는 파일이에요. Next.js 9강에서 배운 대로 NEXT_PUBLIC_이 붙은 값은 빌드할 때 브라우저 코드에 글자로 박혀요. 이 키로는 보안 규칙을 건너뛸 수 있으니 이미 배포했다면 Firebase 콘솔의 서비스 계정 화면에서 그 키를 지우고 새로 만들어야 해요. 키는 가렸어요." + PRET + TERM)

o = [sec("er4")] + head(P5, "키의 \\n을 바꾸지 않으면 Failed to parse private key.", ERRC)
fu = ted(96, 184, 1000, [tl("env-unquoted.txt")[0]], ".env.local", 21, path="큰따옴표 없이 붙여 넣은 줄 (키는 가렸어요)", clip=True)
o.append(fu.html())
fn = ed("e_no_replace", "lib/firebase/admin.ts", 96, fu.top + fu.h + 24, 1000, 21, 11, 12, path="replace를 뺀 admin.ts")
fg = ed("f118", "lib/firebase/admin.ts", 96, fn.top + fn.h + 16, 1000, 21, 12, 13, path="2강의 admin.ts")
o += [up(fn.html(), 1), up(fg.html(), 3)]
o.append(fn.tint(1, 0, 1, ERRC, 0.25))
o.append(fg.tint(3, 0, 1, GR, 0.25))
wn = win(1130, 184, 694, "err-noreplace", HOST + "/menu", 60, 560)
o.append(up(wn.html(), 2))
o.append(outline(2, *wn.rect(143, 175, 196, 18), ERRC))
rows = [("cmd", f"curl -s -o /dev/null -w \"%{{http_code}}\\n\" http://{HOST}/menu"), ("err", tl("curl-noreplace.txt")[0] + "   ← replace를 뺐을 때"), ("ok", tl("curl-unquoted-replace.txt")[0] + "   ← 2강의 admin.ts")]
th, thh, cy = term(96, fg.top + fg.h + 30, 1000, rows, 20, "터미널")
o.append(up(th, 3))
o.append(say(1130, wn.y + wn.h + 30, 694, "키 파일에는 줄바꿈이 \\n 두 글자로 적혀 있어요", INK, 26, 4))
W("er4", o, "private_key를 큰따옴표 없이 붙여 넣으면 \\n이 두 글자 그대로 남아요. 이때 admin.ts의 replace를 빼면 cert가 키를 읽지 못해요. /menu를 열면 500이 나고 Next 오류 화면에 Failed to parse private key.가 떠요. 자리는 admin.ts의 cert 줄이에요. 원인 칸에는 OpenSSL의 DECODER routines unsupported가 적혀요. 2강의 admin.ts는 13번째 줄에서 \\n 두 글자를 진짜 줄바꿈으로 바꾸니 같은 .env.local로도 200이 와요. 큰따옴표로 감싸면 Next가 \\n을 미리 바꿔 주지만, Vercel 같은 곳에 값을 넣을 때는 어떻게 들어갈지 모르니 replace를 남겨 둬요. 키는 가렸어요." + SHOT + TERM)

o = [sec("er5")] + head(P5, "credentials 경고는 그냥 둬도 돼요", ERRC)
dep = tl("seed.txt")[0]
d1, d2 = dep[:dep.index(" For more")], dep[dep.index("For more"):]
rows = [("cmd", "node --env-file=.env.local scripts/seed-menus.mjs"), ("warn", d1), ("warn", d2), ("ok", tl("seed.txt")[1])]
th, thh, cy = term(96, 196, 1728, rows, 20, "터미널 · seed")
o.append(th)
bo = LOG["build-ok"]
k0 = next(i for i, l in enumerate(bo) if l.startswith("Firestore에서"))
rows2 = [("dim", bo[k0 - 1]), ("ok", bo[k0]), ("warn", cut(bo[k0 + 1], 118)), ("ok", bo[k0 + 2])]
th2, thh2, cy2 = term(96, 196 + thh + 30, 1728, rows2, 20, "터미널 · next build")
o.append(up(th2, 1))
y = 196 + thh + 30 + thh2 + 40
o.append(say(96, y, 1728, "우리 코드에는 credentials라는 말이 없어요. cert()로 넘긴 키를 firebase-admin 안쪽에서 다룰 때 찍혀요", INK, 28, 2))
o.append(say(96, y + 110, 1728, "메뉴는 잘 옮겨지고 빌드도 성공해요. 고칠 곳은 우리 코드가 아니라 패키지 쪽이에요", SUB, 26, 3, 400))
W("er5", o, "seed를 돌리면 메뉴 4개를 옮겼어요 앞에 노란 경고 한 줄이 나와요. credentials 옵션은 곧 없어질 예정이니 auth 객체를 쓰라는 내용이에요. 처음 보면 우리 코드가 틀린 것 같아요. 그런데 우리 코드에는 credentials라는 단어가 없어요. cert로 넘긴 서비스 계정 키를 firebase-admin이 안쪽에서 Google 인증 도구로 넘길 때 찍히는 줄이에요. 아래처럼 next build에서도 한 번 나오고, 그래도 빌드는 성공해요. dev 터미널에도 처음 읽을 때 한 번 찍혀요. 패키지가 새 버전에서 고칠 일이라 우리는 그냥 둬요. 이 줄 때문에 다른 방법을 찾다가 키를 이상한 곳에 넣지 않게 조심해요." + TERM)

o = [sec("er6")] + head(P5, "--env-file을 빼면 Cannot read properties of undefined", ERRC)
sn = tl("seed-noenv.txt")
rows = [("cmd", "node scripts/seed-menus.mjs")] + [("err" if "TypeError" in l else ("out" if l.strip() and not l.startswith("    at node:") and not l.startswith("    at async") and not l.startswith("    at Module") else "dim"), l) for l in sn if l.strip()]
th, thh, cy = term(96, 196, 1728, rows, 20, "터미널 · .env.local을 읽지 않고 실행")
o.append(th)
o.append(tint(1, 112, cy(1) - 15, 1696, 30, ERRC, 0.2))
o.append(tint(1, 112, cy(2) - 15, 1696, 30, ERRC, 0.2))
y = 196 + thh + 40
o.append(say(96, y, 1728, "process.env.FIREBASE_PRIVATE_KEY가 undefined라서 .replace를 부를 수 없어요", INK, 28, 2))
o.append(say(96, y + 80, 1728, "고치기: node --env-file=.env.local scripts/seed-menus.mjs", GR, 28, 3))
o.append(say(96, y + 160, 1728, "Next는 .env.local을 알아서 읽지만, node로 직접 돌리는 스크립트는 알려 줘야 해요", SUB, 26, 4, 400))
W("er6", o, "seed 스크립트를 그냥 node scripts/seed-menus.mjs로 돌리면 이 오류가 나요. 11번째 줄에서 undefined의 replace를 읽을 수 없다는 TypeError예요. process.env.FIREBASE_PRIVATE_KEY가 비어 있다는 뜻이에요. next dev와 next build는 .env.local을 알아서 읽지만 node는 그렇지 않아요. --env-file=.env.local을 붙여야 그 파일 값을 process.env에 넣어요. Supabase 2강에서 try.mjs를 돌릴 때와 같아요. 파일 경로는 집 폴더를 줄여 적었어요." + TERM)

# =====================================================================================================================
# Part 6: real world
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "Vercel에도 세 값을 넣어요", GR)
o.append(steps_card(96, 184, 1000, 586, "Vercel에서 넣는 순서", [
    ("Vercel 대시보드에서 next-cafe 프로젝트를 골라요", None),
    (f"사이드바에서 {ui('Environment Variables')}를 눌러요", None),
    (f"종류는 {ui('Secret')}으로 둬요", "저장한 뒤에는 값을 다시 볼 수 없어요. 고칠 때는 새 값을 넣어요"),
    ("이름과 값에 오른쪽 위의 세 가지를 하나씩 적어요", None),
    (f"쓸 환경을 골라요. 손님이 보는 주소는 {ui('Production')}이에요", None),
    (f"{ui('Save')}를 눌러요", None)],
    ("넣은 값은 다음 배포부터 들어가요", None), FSC))
KS = f'<span style="font-family:{SANS};font-size:24px">'
for k, (t_, c) in enumerate([("FIREBASE_PROJECT_ID", KEYC), ("FIREBASE_CLIENT_EMAIL", KEYC), ("FIREBASE_PRIVATE_KEY", KEYC),
                             (f"FIRESTORE_EMULATOR_HOST {KS}넣지 않아요</span>", ERRC), (f"NEXT_PUBLIC_FIREBASE_EMULATOR {KS}넣지 않아요</span>", ERRC)]):
    o.append(chip(1140, 200 + k * 92, t_, c, fade(k + 1), 24))
o.append(say(1140, 680, 684, "에뮬레이터 값이 남아 있으면 배포한 서버도 127.0.0.1을 찾아가요", INK, 26, 6))
o.append(caption(790, "배포는 4강에서 관리자 확인을 넣은 뒤에 해요. 지금은 누구나 /admin에서 메뉴를 바꿀 수 있어요", 7, INK, 28))
W("rt1", o, "배포한 앱도 같은 값이 필요해요. 다만 배포는 4강에서 관리자 확인을 넣은 뒤에 해요. 지금 올리면 주소를 아는 사람 누구나 /admin에서 메뉴를 더하고 지울 수 있어요. 오늘은 무엇을 넣을지만 봐요. Next.js 10강에서 한 것처럼 Vercel 프로젝트의 Environment Variables에 FIREBASE_PROJECT_ID, FIREBASE_CLIENT_EMAIL, FIREBASE_PRIVATE_KEY를 더해요. 종류는 Config와 Secret 둘이에요. Secret으로 저장하면 값을 다시 볼 수 없어서 비공개 키에 맞아요. 저장한 값은 다음 배포부터 들어가요. 값은 실제 Firebase 프로젝트에서 받은 키 파일에서 옮겨요. 오늘 쓴 가짜 키는 에뮬레이터에서만 통해요. FIRESTORE_EMULATOR_HOST와 1강의 NEXT_PUBLIC_FIREBASE_EMULATOR는 넣지 않아요. 남아 있으면 배포한 서버가 있지도 않은 에뮬레이터를 찾아가요. private_key는 여러 줄이라 붙여 넣는 방법에 따라 줄바꿈이 다르게 들어갈 수 있는데, admin.ts의 replace가 \\n 글자도 받아 주니 걱정을 덜어요. 누르는 순서는 vercel.com/docs/environment-variables/managing-environment-variables를 2026-12-23에 보고 적었어요.")

o = [sec("rt2")] + head(P6, "next build도 Firestore를 읽어요", GR)
rows = [("cmd", "npm run build")] + [("dim", bo[k0 - 1]), ("ok", bo[k0]), ("ok", bo[k0 + 2]), ("dim", "…")] + \
       [("out", l) for l in bo if l.startswith(("Route (app)", "├ ○ /admin ", "├ ○ /api/menus"))]
th, thh, cy = term(96, 184, 852, rows, 19, "값이 있을 때")
o.append(th)
bn = LOG["build-noenv"]
n0 = next(i for i, l in enumerate(bn) if l.startswith("Error: Failed to collect configuration"))
rows2 = [("cmd", "npm run build"), ("dim", bn[n0 - 1]), ("err", bn[n0]), ("err", cut(bn[n0 + 2].strip(), 74)[:61].rstrip()), ("err", cut(bn[n0 + 2].strip(), 74)[61:]), ("dim", "…"),
         ("err", next(l for l in bn if l.startswith("> Build error"))), ("err", next(l for l in bn if l.startswith("Error: Failed to collect page data")))]
th2, thh2, cy2 = term(972, 184, 852, rows2, 19, "세 값을 빼먹었을 때")
o.append(up(th2, 1))
y = max(184 + thh, 184 + thh2) + 40
o.append(say(96, y, 852, "/admin과 /api/menus는 빌드할 때 미리 그려 둬요. 이때 getMenus가 Firestore에 가요", INK, 26, 2))
o.append(say(972, y, 852, "admin.ts를 불러오는 순간 cert가 값을 찾다가 빌드가 멈춰요", ERRC, 26, 3))
o.append(caption(y + 150, "Vercel은 빌드도 그 환경에서 해요. 세 값을 넣고 나서 Redeploy해요", 4, INK, 28))
W("rt2", o, "next build의 Generating static pages 단계에서도 Firestore에서 메뉴를 읽어요가 찍혀요. /admin과 /api/menus는 캐시 컴포넌트라서 빌드할 때 한 번 그려 두고, 1시간 뒤 다시 확인해요. 표의 Revalidate 1h가 그 뜻이에요. 그래서 빌드하는 곳에도 서비스 계정 값이 있어야 해요. 오른쪽은 세 값을 지우고 빌드한 결과예요. 페이지 정보를 모으는 단계에서 admin.ts의 cert가 project_id가 없다고 멈추고, Build error occurred로 끝나요. Vercel은 빌드도 Vercel에서 하니 값을 넣은 뒤 Redeploy해요. 빌드는 에뮬레이터에 붙여서 했어요." + TERM)

o = [sec("rt3")] + head(P6, "Firestore는 읽은 문서 수를 세요", GR)
for k, (num, lab, c) in enumerate([("50,000", "Spark 요금제의 하루 무료 읽기", FSC), ("4", "/menu를 한 번 그릴 때 읽는 문서", NXS), ("12,500", "캐시가 없다면 하루에 버티는 /menu 방문", ERRC)]):
    x = 96 + k * 584
    o.append(p(f"position:absolute;left:{x}px;top:200px;width:540px;font-size:96px;font-weight:900;color:{c}", num, rise(k + 1) + (COUNT(k + 1) if k != 1 else "")))
    o.append(say(x, 350, 540, lab, INK, 28, k + 1))
o.append(say(96, 470, 1728, "Next.js 7강의 \"use cache\"와 cacheLife(\"hours\") 덕분에 /menu를 여러 번 열어도 실제로 읽는 건 캐시가 비었을 때뿐이에요", INK, 28, 4))
o.append(say(96, 570, 1728, "updateTag(\"menus\")는 메뉴를 바꿨을 때만 캐시를 지워요. 3파트의 dev 로그 그대로예요", SUB, 26, 5, 400))
cols = [("Firebase 문서에 적힌 것", 1728)]
rws = [("문서를 읽고, 쓰고, 지운 수만큼 세요. 결과가 없는 쿼리도 읽기 1번이에요"), ("무료 할당량은 하루 단위이고 태평양 시간 자정 무렵에 다시 채워져요"), ("Spark의 하루 무료: 읽기 50,000 · 쓰기 20,000 · 지우기 20,000")]
o.append(rows_table(96, 660, 1728, cols, [(r,) for r in rws], 24, 62, 22, attrs=rise(6)))
W("rt3", o, "Firestore는 데이터 크기보다 읽은 문서 수를 세요. 무료인 Spark 요금제는 하루에 읽기 50,000번이에요. 우리 메뉴판은 문서가 4개라서 getMenus 한 번이 읽기 4번이에요. 캐시가 없다면 /menu를 12,500번 열면 하루치가 끝나요. Next.js 7강에서 배운 use cache와 cacheLife hours 덕분에 실제로 읽는 건 캐시가 비었을 때뿐이에요. 2파트의 dev 로그에서 /menu를 세 번 열어도 진짜로 읽은 건 한 번이었죠. 메뉴를 바꾸면 updateTag가 캐시를 지워서 그때 한 번 더 읽어요. 1강의 손님 한마디처럼 브라우저가 직접 읽는 곳은 손님마다 읽기가 생기니 limit을 걸어 둬요. 숫자는 firebase.google.com/docs/firestore/pricing과 firebase.google.com/pricing을 2026년 12월에 본 기준이고 바뀔 수 있어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("정리", "막힐 때 보는 표", RC)
cols = [("이렇게 보이면", 820), ("까닭", 440), ("이렇게 해요", 468)]
rws = [("PERMISSION_DENIED: false for 'update' @ L14", "브라우저가 menus에 씀", "Server Action으로 서버에서"),
       ("You're importing a module that depends on \"server-only\"…", "클라이언트 컴포넌트가 admin.ts를 부름", "서버 컴포넌트나 /api/menus"),
       ("Failed to parse private key.", "키의 \\n이 글자 그대로", "replace를 두고, 키를 큰따옴표로"),
       ("Service account object must contain a string \"project_id\"…", "세 값이 없음 (빌드 포함)", ".env.local, Vercel에 넣기"),
       ("Cannot read properties of undefined (reading 'replace')", "node에 --env-file을 안 줌", "--env-file=.env.local"),
       ("The `credentials` option is deprecated.", "firebase-admin 안쪽의 경고", "그냥 둬요"),
       ("ALREADY_EXISTS (메뉴 추가)", "번호를 트랜잭션 밖에서 정함", "runTransaction 안에서"),
       ("규칙을 고쳤는데 그대로", "저장을 안 했거나 바뀐 파일을 놓침", "Rules updated. 확인, 없으면 다시 켜기")]
o.append(rows_table(96, 184, 1728, cols, [(e(a_), b_, c_) for a_, b_, c_ in rws], 21, 82, 21, {(k, 0): ERRC for k in range(8)}, mono_cols=(0,)))
W("trouble", o, "막힐 때 보는 표예요. 왼쪽 글자는 모두 오늘 에뮬레이터에 붙여 실제로 본 메시지예요. 길어서 뒤를 줄인 줄도 있어요. 메시지를 그대로 검색하면 대부분 이 표의 한 줄로 이어져요. 마지막 줄은 오류가 아니라 실수 하나예요. 에뮬레이터는 firestore.rules를 저장하면 다시 읽고 터미널에 Rules updated.를 띄워요. 이 줄이 안 보이면 에뮬레이터를 다시 켜요. 실제 Firebase 프로젝트에서는 규칙을 firebase deploy로 올리거나 콘솔의 규칙 탭에서 게시해요.")

o = [sec("recap")] + head("정리", "오늘 배운 것", RC)
items = [("Key", KEYC, "서비스 계정 키의 세 값을 NEXT_PUBLIC_ 없이 .env.local에 넣었어요. 키 파일은 저장소 밖에 둬요"),
         ("Code", NXS, "lib/firebase/admin.ts는 server-only와 cert로 adminDb를 하나만 만들어요"),
         ("Database", FSC, "getMenus는 orderBy(\"id\"), 추가와 품절은 트랜잭션, 삭제는 doc(id).delete()예요"),
         ("Lock", RUL, "규칙은 menus를 읽기만 열어요. Admin SDK는 규칙을 건너뛰니 쓰기는 서버만 해요"),
         ("Clock", GR, "\"use cache\"와 updateTag로 Firestore 읽기를 줄여요. 읽은 문서 수가 곧 쓰임새예요")]
for k, (ic, c, t_) in enumerate(items):
    y = 200 + k * 150
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;display:flex;flex-direction:row;align-items:center;gap:34px;border-bottom:2px solid {LINE}">'
             f'<x-icon name="{ic}" style="width:56px;height:56px;flex:none;color:{c}"></x-icon>'
             + p(f"flex:1;font-size:32px;line-height:1.4;color:{INK};word-break:keep-all", e(t_)) + '</div>')
W("recap", o, "오늘 배운 것을 다섯 줄로 모았어요. 서비스 계정 키를 받아 세 값만 .env.local에 옮겼어요. admin.ts에서 server-only와 cert로 서버 전용 Firestore를 만들었어요. data/menus.ts는 이름을 그대로 두고 속만 Firestore로 바꿨어요. 다음 번호와 품절은 트랜잭션으로 지켰어요. 규칙은 브라우저에 읽기만 열고, 쓰기는 규칙을 건너뛰는 서버의 Admin SDK만 해요. 캐시 덕분에 읽기 수도 아꼈어요. 다음 3강에서는 Firebase Authentication으로 로그인을 붙여요.")

o = [sec("cheatsheet")] + head("정리", "한 장 요약", RC)
CA = [("설치", "npm install firebase-admin server-only"),
      (".env.local", "FIREBASE_PROJECT_ID=…\nFIREBASE_CLIENT_EMAIL=…\nFIREBASE_PRIVATE_KEY=\"-----BEGIN…\\n…\""),
      ("admin.ts", "import \"server-only\";\ncert({ projectId, clientEmail, privateKey })\nexport const adminDb = getFirestore(app);"),
      ("seed", "node --env-file=.env.local scripts/seed-menus.mjs")]
CB = [("읽기", "menusRef.orderBy(\"id\").get()"),
      ("쓰기", "adminDb.runTransaction(async (tx) => {\n  tx.get(…) 먼저, tx.create / tx.update 나중\n})"),
      ("지우기", "menusRef.doc(String(id)).delete()"),
      ("규칙", "match /menus/{id} {\n  allow read: if true;\n  allow write: if false;\n}"),
      ("하지 않기", "키에 NEXT_PUBLIC_ 붙이기\n클라이언트 컴포넌트에서 admin.ts\n배포에 FIRESTORE_EMULATOR_HOST")]


def kmix(t_):
    return re.sub(r"([가-힣][가-힣 ]*[가-힣]|[가-힣])", lambda m: f'<span style="font-family:{SANS};font-size:19px">{m.group(1)}</span>', e(t_))


def sheet(x, title, col, rows_, w):
    out = [p(f"position:absolute;left:{x}px;top:184px;font-size:28px;font-weight:900;color:{col}", e(title))]
    y = 236
    for a_, b_ in rows_:
        n = b_.count("\n") + 1
        hh = 28 + n * 31
        plain = a_ in ("하지 않기", ".env.local", "설치", "규칙", "seed")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:140px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", kmix(b_) if plain else light(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "서버에서 Firestore", KEYC, CA, 820)
o += sheet(976, "메뉴 다루기", FSC, CB, 848)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 설치, .env.local의 세 값, admin.ts의 핵심 세 줄, seed 실행 명령이에요. 오른쪽은 메뉴를 다루는 줄이에요. 읽기는 orderBy id, 쓰기는 트랜잭션 안에서 읽기를 먼저 하고 쓰기를 나중에, 지우기는 문서를 가리켜 delete예요. 규칙의 menus 네 줄과 하지 말아야 할 세 가지도 적었어요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", BL, "가장 작은 예제", "min1", "min8"), ("Search", NXS, "하나씩 보기", "p3add", "p3diff"),
         ("Clock", RC, "비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er6"), ("Star", GR, "실제 상황", "rt1", "rt3")]
for key, d_, st in [("intro", "들어가기", "cover"), ("p1", "왜 필요한가", "why"), ("p2", "가장 작은 예제", "min1"), ("p3", "하나씩 보기", "p3add"), ("p4", "비교", "cmp1"),
                    ("p5", "오류와 함정", "er1"), ("p6", "실제 상황", "rt1"), ("wrap", "정리", "trouble")]:
    SECTIONS[key] = {"description": d_, "start": st}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "min5", "min6", "min7", "min8",
        "p3add", "p3race", "p3toggle", "p3del", "p3cache", "p3rules", "p3diff", "cmp1", "cmp2",
        "er1", "er2", "er3", "er4", "er5", "er6", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 파일에 쌓이던 1강의 메뉴에서 출발해 오늘의 큰 그림을 봐요. 2파트는 설치, 서비스 계정 키, .env.local, admin.ts, seed, 에뮬레이터 화면, getMenus까지 가장 작은 예제를 만들어요. 3파트는 메뉴 추가와 트랜잭션 실험, 품절, 삭제, 캐시, 보안 규칙, 바뀐 파일을 하나씩 봐요. 4파트는 1강과 비교하고 Supabase의 두 길과 짝지어요. 5파트는 실제로 본 오류와 함정 여섯 가지예요. 6파트는 Vercel 배포, 빌드, 읽기 비용이에요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T06:00:00Z"}, "lists": "js", "title": "Firestore 데이터베이스", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
