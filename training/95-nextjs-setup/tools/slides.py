# Slides of deck 95, parts 1 to 3. Run through gen.py, which defines the helpers.

FILES = R["files"]
P1, P2, P3 = "1 · 왜 만들기 도구를 쓰나요", "2 · 만들기 명령과 질문", "3 · 만들어진 폴더 읽기"
GOOD = "#EAF5EE"


def cmdline(folder, c):
    return cmd(folder, c)


def tree_row(x, y, name, color, depth=0, size=27, attrs=""):
    return p(f"position:absolute;left:{x + depth * 40}px;top:{y}px;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:50px;color:{color};white-space:nowrap", e(name), attrs)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:#111111;color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2C94C;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 2강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">설치와<br>프로젝트 구조</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">명령 한 줄로 만든 폴더를<br>Vite 프로젝트와 나란히 읽어요</p>']
CX = 1210
cov.append(f'<div{rise(2)} style="position:absolute;left:{CX}px;top:236px;width:520px;height:600px;box-sizing:border-box;border-radius:18px;background:#1E1E1E;border:2px solid #333333;padding:34px 40px">'
           + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:#9AA3B5;line-height:60px", "next-cafe/")
           + "".join(p(f"font-family:{MONO};font-size:30px;font-weight:700;line-height:60px;padding-left:{d * 40}px;color:{c}", e(n), (rise(3) + DELAY(k * 110)))
                     for k, (n, c, d) in enumerate([("app/", "#E6E6E6", 1), ("layout.tsx", "#B9A6F2", 2), ("page.tsx", "#5BC8D0", 2), ("globals.css", "#9DB3CC", 2),
                                                    ("public/", "#6FCF97", 1), ("next.config.ts", "#B6BCC8", 1), ("package.json", "#B6BCC8", 1), ("…", "#6E7681", 1)]))
           + '</div>')
W("cover", cov, "오늘은 Next.js 프로젝트를 직접 만들고, 만들어진 폴더를 하나씩 읽어요. 1강에서 Next.js가 왜 필요한지 봤어요. 오늘은 create-next-app이라는 만들기 명령으로 next-cafe 프로젝트를 만들고, 명령이 묻는 질문을 하나씩 읽어요. 그다음 만들어진 파일이 무슨 일을 하는지 React 2강과 3강에서 만든 Vite 프로젝트와 나란히 놓고 비교해요. 오른쪽이 오늘 읽을 폴더예요. app 폴더의 layout.tsx와 page.tsx가 주인공이에요. 이 덱은 수업 내용을 복습하도록 정리했어요. 기준 버전은 Next.js 16.5.1(2026년 12월 14일 npm 최신)과 Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1
# =====================================================================================================================
# ---- why: by hand ----
o = [sec("why")] + head(P1, "Next.js를 손으로 깔았더니 켜지지 않아요")
items = ([cmdline("by-hand", "npm install next react react-dom")] + lines(LN("bh_install")[:1]) + [("gap",)]
         + [cmdline("by-hand", "npx next dev")] + lines([l for l in LN("bh_dev0") if not ltext(l).strip().startswith("at ")]))
t = TT(96, 200, 1100, items, 28, prompt="by-hand", tid="why-t")
o.append(t.html())
ie = t.find("Couldn't find")
o.append(t.boxw(1, ie, "Error:", RED, n=1, chars=len(ltext(t.items[ie][1]).strip()) + 1))
o.append(shake(1, "why-t"))
FX = 1260
o.append(sat_label(FX, 214, "by-hand 폴더", GRAY, rise(2), 24))
for k, (n_, c_) in enumerate([("node_modules/", INK), ("package.json", INK), ("package-lock.json", INK)]):
    o.append(tree_row(FX, 262 + k * 54, n_, c_, 0, 28, rise(2) + DELAY(k * 70)))
o.append(p(f"position:absolute;left:{FX}px;top:440px;width:560px;font-size:28px;font-weight:700;line-height:1.45;color:{RED};word-break:keep-all", "화면을 만들 app 폴더가 없어요", rise(2)))
o.append(caption("부품은 받았는데, Next.js가 찾는 폴더와 파일을 내가 하나씩 알아내야 해요", 860, 3, w=1600))
W("why", o, "Vite 없이 React를 써 보려다 막혔던 React 2강처럼, 이번에는 Next.js를 도구 없이 세워 봐요. React 1강에서 배운 대로 빈 폴더에서 npm init -y를 치고 npm install next react react-dom으로 부품 세 개를 받았어요. 그리고 npx next dev로 서버를 켰어요. 서버는 잠깐 켜지는 듯하다가 Error, Couldn't find any pages or app directory로 멈춰요. pages나 app 폴더를 찾을 수 없다는 뜻이에요. 부품은 다 받았는데 Next.js가 찾는 폴더가 없어요. 무엇을 어디에 만들어야 하는지 내가 하나씩 알아내야 해요." + REAL, ("p1", "왜 만들기 도구를 쓰나요"))

# ---- why2: one more file, two more errors ----
o = [sec("why2")] + head(P1, "app/page.tsx 하나를 만들었더니 오류가 둘 더 나와요")
pg_hand = 'export default function Home() {\n  return <h1>우리 카페</h1>;\n}\n'
eh = ed("app/page.tsx", pg_hand, 96, 196, 860, fs=26, folder="by-hand")
o.append(eh.html())
bh = [l for l in LN("bh_dev1", after="We detected") if not ltext(l).startswith("[browser]")]
cut = next(i for i, l in enumerate(bh) if "GET / 500" in ltext(l))
bh = bh[:cut + 1]
keep = []
for l in bh:
    s_ = ltext(l)
    if s_.startswith(("The CommonJs", "The module was", "t/export", "cified", "In some cases", "e source code", "y using", "ript Modules")):
        continue
    keep.append(l)
t2 = TT(96, eh.top + eh.h + 24, 860, lines(keep), 20, prompt=False, minfs=17, tid="why2-t")
o.append(t2.html())
i1 = t2.find("We detected")
i2 = t2.find("root layout")
i3 = t2.find("module format")
o.append(t2.boxw(1, i2, "Error:", RED, n=1, chars=43))
o.append(t2.boxw(2, i3, "Error:", RED, n=1, chars=41))
b = Browser(1010, 196, 814, "byhand.png", "localhost:3000", h_css=170, y0=74, x0=110, w_css=720, tid="why2-b")
o.append(b.html())
LX, LY = 1010, b.top + b.h + 56
o.append(p(f"position:absolute;left:{LX}px;top:{LY - 6}px;font-size:28px;font-weight:900;color:{INK}", "아직 내가 해야 할 일", rise(3)))
todo = ["화면 틀 파일 app/layout.tsx 만들기", "package.json의 \"type\" 맞추기", "dev, build, start 명령 적기", "Tailwind CSS 연결하기", "ESLint 설정 파일 만들기"]
o.append(f'<div{STAGGER(3)} style="position:absolute;left:{LX}px;top:{LY + 50}px;width:814px;display:flex;flex-direction:column;gap:14px">'
         + "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:16px"><div style="width:30px;height:30px;flex:none;box-sizing:border-box;border:3px solid {GRAY};border-radius:6px"></div>' + p(f"font-size:27px;line-height:1.35;color:{INK};white-space:nowrap", e(x)) + '</div>' for x in todo)
         + '</div>')
W("why2", o, "Next.js가 app 폴더를 찾으니, app 폴더에 page.tsx를 하나 만들고 다시 켰어요. 이번에는 Next.js가 tsconfig.json을 알아서 만들어 줬다고 알려 줘요. 그런데 주소를 열자 빨간 창이 떠요. 첫 오류는 page.tsx doesn't have a root layout, 페이지를 감쌀 틀 파일이 없다는 뜻이에요. 터미널에는 두 번째 오류도 있어요. package.json의 모듈 형식이 CommonJs라서 import와 export를 쓴 파일과 안 맞는다는 뜻이에요. React 1강의 npm init이 type을 commonjs로 적었기 때문이에요. 이걸 고쳐도 명령 이름, Tailwind, 코드 검사기까지 할 일이 남아요. 다음 장의 create-next-app은 이 파일과 설정을 한 번에 만들어 줘요." + REAL + " 터미널의 두 번째 오류는 설명 문단 네 줄을 빼고 보여 줘요." + SHOT)

# ---- big picture ----
o = [sec("big")] + head(P1, "명령 한 줄이 질문, 틀 복사, 설치를 차례로 해요")
NODES = [("명령", "npx create-next-app@latest next-cafe", CMD_NPX, "터미널"),
         ("질문", "추천 기본값 Yes", CMD_CNA, "2파트"),
         ("틀 복사", "app/, public/, 설정 파일", LAYC, "3파트"),
         ("설치", "next, react 등 349개", CMD_AT, "npm install"),
         ("개발 서버", "npm run dev", PAGEC, "4파트")]
NX, NY, NW, NH, GAP = 96, 300, 300, 200, 57
for k, (t_, sub, c_, ref) in enumerate(NODES):
    x = NX + k * (NW + GAP)
    o.append(f'<div id="bn{k}"{rise(1 + k)} style="position:absolute;left:{x}px;top:{NY}px;width:{NW}px;height:{NH}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {c_};padding:26px 24px;display:flex;flex-direction:column;gap:12px">'
             + p(f"font-size:34px;font-weight:900;color:{c_}", e(t_)) + p(f"font-family:{MONO};font-size:21px;line-height:1.45;color:{INK};word-break:break-all", e(sub)) + '</div>')
    o.append(p(f"position:absolute;left:{x}px;top:{NY + NH + 18}px;width:{NW}px;text-align:center;font-size:23px;font-weight:700;color:{GRAY}", e(ref), rise(1 + k)))
    if k < 4:
        o.append(arrow(x + NW + 8, NY + NH / 2, x + NW + GAP - 8, NY + NH / 2, GRAY, 2 + k, 5, 16, wipe=True))
BX = NX + 4 * (NW + GAP)
o.append(arrow(BX + NW / 2, NY + NH + 66, BX + NW / 2, 640, PAGEC, 6, 5, 16, wipe=True))
bb = Browser(1100, 650, 724, "home.png", "localhost:3000", h_css=262, y0=100, x0=220, w_css=640, attrs=rise(6))
o.append(bb.html())
o.append(p(f"position:absolute;left:96px;top:660px;width:940px;font-size:30px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "React 2강의 Vite도 같은 순서였어요.", rise(7)))
o.append(p(f"position:absolute;left:96px;top:720px;width:940px;font-family:{MONO};font-size:24px;line-height:1.7;color:{SUB}", "npm create vite@latest my-cafe<br>→ 질문 → 틀 복사 → npm install<br>→ npm run dev → localhost:5173", rise(7)))
o.append(p(f"position:absolute;left:96px;top:880px;width:940px;font-size:26px;line-height:1.45;color:{SUB};word-break:keep-all", "다른 점은 설치까지 한 번에 하고, 서버 주소가 3000번이라는 것이에요.", rise(7)))
W("big", o, "create-next-app 명령 한 줄이 하는 일을 순서대로 그렸어요. 터미널에 명령을 치면 npm이 create-next-app을 받아서 실행해요. create-next-app이 질문을 몇 개 하고, 답에 맞는 틀 파일을 next-cafe 폴더에 복사해요. 그다음 next, react, react-dom 같은 부품을 npm install로 받아요. 마지막으로 우리가 npm run dev를 치면 개발 서버가 켜지고, 브라우저로 localhost 3000번을 열면 첫 화면이 나와요. React 2강의 Vite도 만들기 명령, 질문, 틀 복사, npm install, npm run dev 순서였어요. Vite에서는 설치를 우리가 따로 쳤고, Next.js는 질문이 끝나면 설치까지 한 번에 해요. 서버 주소는 5173 대신 3000이에요." + SHOT)

# ---- smallest ----
o = [sec("smallest")] + head(P1, "명령 세 줄이면 첫 화면이 떠요")
done = LN("c_done", after="Success!")
devl = LN("dev")[3:7]
items = ([cmdline("~", "npx create-next-app@latest next-cafe"), ("line", [["  (질문에 Enter, 설치까지 20초쯤)", "default", False, True]])] + lines(done[:1]) + [("gap",)]
         + [cmdline("~", "cd next-cafe"), ("gap",), cmdline("next-cafe", "npm run dev")] + lines(devl))
t = TT(170, 200, 830, items, 27, prompt=False, tid="sm-t")
o.append(t.html())
for k, key in enumerate(["npx create-next-app", "cd next-cafe", "npm run dev"]):
    i = t.find(key)
    o.append(p(f"position:absolute;left:{t.left - 70}px;top:{t.y(i) - 4}px;width:48px;height:48px;border-radius:50%;background:{NXC};color:#FFFFFF;font-size:26px;font-weight:900;line-height:48px;text-align:center", str(k + 1), rise(1 + k)))
bs = Browser(1040, 200, 784, "home.png", "localhost:3000", h_css=560, y0=0, tid="sm-b", attrs=rise(4))
o.append(bs.html())
o.append(cursor(4, bs.left + 330, bs.top + 28))
o.append(cursor_off(5))
o.append(caption("1은 프로젝트 만들기, 2는 폴더로 들어가기, 3은 서버 켜기예요", 960, 5))
W("smallest", o, "가장 짧게 해 보면 명령 세 줄이에요. 첫째 줄 npx create-next-app@latest next-cafe로 프로젝트를 만들어요. 질문이 나오면 Enter만 누르면 되고, 설치까지 20초쯤 걸려요. Success가 나오면 둘째 줄 cd next-cafe로 만든 폴더에 들어가요. 셋째 줄 npm run dev로 개발 서버를 켜요. Local 줄의 주소 localhost 3000번을 브라우저로 열면 오른쪽 첫 화면이 나와요. 다음 파트에서 첫째 줄의 명령과 질문을 하나씩 읽어요." + REAL + NET + SHOT)

# =====================================================================================================================
# Part 2
# =====================================================================================================================
# ---- the command ----
o = [sec("cmd")] + head(P2, "명령은 네 조각이에요")
PIECES = [("npx", CMD_NPX, "패키지를 받아서 바로 실행해요"), ("create-next-app", CMD_CNA, "Next.js 만들기 도구"), ("@latest", CMD_AT, "가장 최신 판"), ("next-cafe", CMD_DIR, "만들 폴더 이름")]
FS = 64
x = 160
pos = []
for k, (t_, c_, d_) in enumerate(PIECES):
    wpx = tw(t_, FS) + 40
    o.append(p(f"position:absolute;left:{x}px;top:240px;height:110px;padding:0 20px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:4px solid {c_};font-family:{MONO};font-size:{FS}px;font-weight:700;line-height:100px;color:{c_};white-space:nowrap", e(t_), rise(1) + DELAY(k * 120)))
    pos.append((x, wpx))
    x += wpx + (14 if k == 1 else 28)
for k, (t_, c_, d_) in enumerate(PIECES):
    x0, wpx = pos[k]
    cx_ = x0 + wpx / 2
    o.append(f'<svg{WIPE(2)}{DELAY(k * 120)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{cx_:.0f},362 L{cx_:.0f},{400 + (k % 2) * 70}" stroke="{c_}" stroke-width="4" fill="none"/></svg>')
    o.append(p(f"position:absolute;left:{cx_ - 180:.0f}px;top:{410 + (k % 2) * 70}px;width:360px;text-align:center;font-size:27px;font-weight:700;line-height:1.35;color:{c_};word-break:keep-all", e(d_), rise(2) + DELAY(k * 120)))
tok_ = TT(96, 600, 980, lines(LN("c_ok")), 30, prompt=False, attrs=rise(3), tid="ok-t")
o.append(tok_.html())
iok = tok_.find("Ok to proceed")
o.append(tag(tok_.left + tok_.w + 30, tok_.cy(iok), "처음 한 번만 물어요", OR, 3, 28))
o.append(keys(3, tok_.left + tok_.w + 30, tok_.cy(iok) + 40, "y"))
o.append(keys(3, tok_.left + tok_.w + 130, tok_.cy(iok) + 40, "Enter"))
o.append(p(f"position:absolute;left:1180px;top:640px;width:640px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", f'React 2강의 <span style="font-family:{MONO};color:{INK}">npm create vite@latest</span>도 안에서 npx를 불렀어요.', rise(4)))
o.append(why("npx로 실행하면 만들기 도구를 컴퓨터에 따로 깔지 않고, 칠 때마다 최신 판으로 만들어요", 4))
W("cmd", o, "만들기 명령을 네 조각으로 나눠 읽어요. npx는 npm에 들어 있는 명령이에요. 패키지를 받아서 바로 한 번 실행해 줘요. create-next-app은 Next.js 팀이 만든 프로젝트 만들기 도구예요. @latest는 가장 최신 판을 쓰라는 뜻이고, 오늘은 16.5.1이 받아졌어요. 마지막 next-cafe는 만들 폴더 이름이에요. 처음 칠 때는 create-next-app을 받아도 되는지 Ok to proceed라고 물어요. y를 치고 Enter를 누르면 돼요. React 2강에서 친 npm create vite@latest도 터미널에 npx 줄이 찍혔던 것처럼, 안에서는 같은 npx를 불러요. 이번에는 npx를 직접 친다는 것만 달라요." + REAL)

# ---- the defaults question ----
o = [sec("defaults")] + head(P2, "추천 기본값 Yes를 고르면 질문이 한 번에 끝나요")
dl = LN("c_defaults", after="? Would")
t = TT(96, 210, 1300, lines(dl), 30, prompt=False, tid="def-t")
o.append(t.html())
iy = t.find("Yes, use")
ig = t.find("TypeScript, ESLint")
inn = t.find("No, customize")
o.append(t.boxw(1, iy, "❯", PAGEC, pad=4, chars=len("❯   Yes, use recommended defaults")))
o.append(tag(t.left + t.w + 28, t.cy(iy), "지금 고른 보기", PAGEC, 1, 28))
gx = min(t.col(ig, "TypeScript"), t.col(ig + 1, "AGENTS")) - 16
o.append(box(2, gx, t.y(ig) + 4, t.left + t.w - 20 - gx, t.lh * 2, GRAY, 4, 8))
o.append(tag(t.left + t.w + 28, t.cy(ig) + t.lh / 2, "Yes를 고르면 정해지는 것", GRAY, 2, 28, w=380))
o.append(tag(t.left + t.w + 28, t.cy(inn), "하나씩 직접 고르기", GRAY, 3, 28))
o.append(keys(4, 96, 640, "Enter"))
o.append(p(f"position:absolute;left:260px;top:650px;width:1300px;font-size:30px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", "수업은 첫 보기 Yes 그대로 Enter를 눌러요.", rise(4)))
o.append(p(f"position:absolute;left:260px;top:710px;width:1400px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "↓ 키로 옮기고 Enter로 정하는 방법은 React 2강의 질문 화면과 같아요. ❯ 표시가 있는 줄이 지금 고른 보기예요.", rise(4)))
W("defaults", o, "Ok to proceed 다음에 나오는 질문은 하나예요. 추천하는 Next.js 기본값을 쓸지 물어요. 맨 앞 화살표 표시가 붙은 줄이 지금 골라진 보기예요. 그 아래 회색 줄은 Yes를 골랐을 때 정해지는 것들이에요. TypeScript, ESLint, Tailwind CSS처럼 우리가 React 4강, 2강, 5강에서 배운 이름이 보여요. 셋째 보기 No, customize settings를 고르면 이것들을 하나씩 따로 물어요. 수업은 첫 보기 Yes 그대로 Enter를 눌러요. 질문이 이것 하나로 끝나요. 다음 장에서 회색 줄을 한 항목씩 풀어요." + REAL)

# ---- decode the gray line ----
o = [sec("decode")] + head(P2, "회색 줄 여덟 칸이 정하는 것")
ROWS = [("TypeScript", "타입을 적는 TypeScript로 만들어요", "React 4강", PAGEC),
        ("ESLint", "코드를 검사하는 린터를 넣어요", "React 2강", PAGEC),
        ("No React Compiler", "다시 그리는 일을 자동으로 줄이는 도구는 꺼 둬요", "켜지 않음", GRAY),
        ("Tailwind CSS", "class 이름으로 꾸미는 Tailwind를 연결해요", "React 5강", PAGEC),
        ("No src/ directory", "app 폴더를 프로젝트 맨 위에 둬요", "3파트", GRAY),
        ("Cache Components", "서버에서 만든 결과를 저장해 두고 다시 써요", "6강", PAGEC),
        ("AGENTS.md", "AI 코딩 도구가 읽을 안내 파일을 만들어요", "3파트", PAGEC),
        ("Agent feedback", "AI 도구가 Next.js 팀에 보낼 익명 의견을 모아 둬요", "몰라도 돼요", PAGEC)]
TY0, RH = 210, 88
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:{TY0}px;width:1728px">'
         + "".join(f'<div style="height:{RH}px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                   + p(f"width:520px;flex:none;font-family:{MONO};font-size:31px;font-weight:700;color:{c_}", e(a))
                   + p(f"flex:1;font-size:30px;line-height:1.35;color:{INK};word-break:keep-all", e(b_))
                   + p(f"width:200px;flex:none;text-align:right;font-size:26px;font-weight:700;color:{JSC if r_.endswith("강") else GRAY}", e(r_)) + '</div>'
                   for a, b_, r_, c_ in ROWS) + '</div>')
o.append(caption("앞에 No가 붙은 두 칸은 끄고 시작한다는 뜻이에요. 나머지 여섯 칸은 켜져요.", 960, 2))
W("decode", o, "회색 줄의 여덟 칸을 하나씩 풀었어요. TypeScript는 React 4강에서 배운 타입을 적는 언어로 만든다는 뜻이에요. ESLint는 React 2강에서 비교했던 코드 검사기예요. No React Compiler는 컴포넌트를 다시 그리는 일을 자동으로 줄여 주는 도구를 켜지 않는다는 뜻이에요. Tailwind CSS는 React 5강에서 배운 class 이름으로 꾸미기를 미리 연결해 둬요. No src/ directory는 app 폴더를 src 안에 넣지 않고 맨 위에 둔다는 뜻이에요. Cache Components는 서버에서 만든 결과를 저장해 두고 다시 쓰는 기능인데 6강에서 다뤄요. AGENTS.md는 AI 코딩 도구가 읽는 안내 파일이고, Agent feedback은 AI 도구가 Next.js 팀에 보낼 익명 의견을 모아 두는 기능이에요. 지금은 몰라도 돼요. 오른쪽 숫자는 그 내용을 배운 챕터예요." + REAL)


# ---- customize: question by question ----
def qcol(x, y, w, rows, order0=1):
    out = []
    yy = y
    for k, (q_, ko, pick, c_) in enumerate(rows):
        out.append(f'<div{rise(order0 + k)} style="position:absolute;left:{x}px;top:{yy}px;width:{w}px;display:flex;flex-direction:column;gap:6px">'
                   + f'<div style="display:flex;flex-direction:row;align-items:center;gap:16px">' + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{c_}", e(q_))
                   + p(f"margin-left:auto;flex:none;height:44px;padding:0 16px;border-radius:10px;border:3px solid {GR};background:{GOOD};font-family:{MONO};font-size:22px;font-weight:700;line-height:38px;color:{GR}", e(pick)) + '</div>'
                   + p(f"font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", ko) + '</div>')
        yy += 128
    return out


bq = R["b_q"]
o = [sec("custom1")] + head(P2, "No, customize를 고르면 하나씩 물어요 (1)")
t = TT(96, 200, 1010, lines(LN(bq[4], after="✔ Would you like to use the recommended")), 23, prompt=False, minfs=17, tid="c1-t")
o.append(t.html())
iq = t.find("? Would")
o.append(t.boxw(1, iq, "?", OR, pad=6, chars=1))
o.append(tag(t.left + 20, t.y(iq) + t.lh + 70, "? 는 지금 묻는 질문, ✔ 는 답한 질문이에요", OR, 1, 26, lead=False))
o.append(tag(t.left + 20, t.y(iq) + t.lh + 120, "No / Yes 중 파란 글자가 지금 고른 답이에요", OR, 1, 26, lead=False))
o += qcol(1160, 200, 664, [("TypeScript?", "TS로 만들지 묻는 질문", "Yes", PAGEC),
                           ("Which linter?", "ESLint, Biome, None 중 하나", "ESLint", PAGEC),
                           ("React Compiler?", "자동으로 덜 그리는 도구", "No", GRAY),
                           ("Tailwind CSS?", "Tailwind를 연결할지", "Yes", PAGEC),
                           ("src/ directory?", "app 폴더를 src 안에 넣을지", "No", GRAY)], 2)
W("custom1", o, "추천 기본값 질문에서 아래 화살표 키로 No, customize settings를 고르면, 회색 줄의 항목을 하나씩 물어요. 이름을 빼고 명령을 친 경우라 맨 위에 이름 질문도 있어요. 왼쪽 터미널에서 물음표가 붙은 줄이 지금 묻는 질문이고, 초록 체크가 붙은 줄은 이미 답한 질문이에요. No와 Yes 중 파란 글자가 지금 골라진 답이에요. 오른쪽은 다섯 질문의 뜻과 기본값이에요. TypeScript는 Yes, 린터는 ESLint, React Compiler는 No, Tailwind는 Yes, src 폴더는 No가 기본으로 골라져 있어요. Enter만 누르면 그대로 정해져요. 추천 기본값 Yes와 같은 답이에요." + REAL)

o = [sec("custom2")] + head(P2, "No, customize를 고르면 하나씩 물어요 (2)")
c2 = []
for l in LN(bq[-1], after="✔ Would you like your code inside"):
    if c2 and ltext(l).startswith("/ Yes") and ltext(c2[-1]).endswith("No"):
        c2[-1] = c2[-1] + [[" ", "default", False, False]] + l
    else:
        c2.append(l)
t = TT(96, 200, 1010, lines(c2), 22, prompt=False, minfs=17, tid="c2-t")
o.append(t.html())
o += qcol(1160, 200, 664, [("Cache Components?", "서버 결과를 저장해 두는 기능 (6강)", "Yes", PAGEC),
                           ("import alias?", "@/ 로 시작하는 짧은 경로를 바꿀지", "No", GRAY),
                           ("AGENTS.md?", "AI 도구용 안내 파일", "Yes", PAGEC),
                           ("anonymized feedback?", "AI 도구가 익명 의견을 모으게 할지", "Yes", PAGEC)], 1)
tn = TT(96, 620, 1010, lines(LN("b_name")), 26, prompt=False, attrs=rise(5), tid="nm-t")
o.append(tn.html())
o.append(tag(tn.left + 20, tn.top + tn.h + 40, "명령에 이름을 빼면 맨 처음 이름을 물어요. my-app이 기본값이에요.", OR, 5, 26, lead=False))
o.append(caption("모두 Enter로 넘어가면 추천 기본값 Yes와 같은 프로젝트가 만들어져요", 960, 6))
W("custom2", o, "나머지 네 질문이에요. Cache Components는 Yes, import alias를 바꿀지는 No, AGENTS.md는 Yes, AI 도구의 익명 의견은 Yes가 기본이에요. import alias는 at 빗금으로 시작하는 짧은 경로예요. 3파트에서 어디 적혀 있는지 보고 6파트에서 직접 써요. 바꾸지 않고 그대로 쓰니 No예요. 아래 칸은 명령에 폴더 이름을 빼고 쳤을 때 맨 처음 나오는 질문이에요. 기본값 my-app이 회색으로 보이고, 이름을 치면 바뀌어요. 이 질문을 모두 Enter로 넘어가서 만든 프로젝트를 추천 기본값 Yes로 만든 next-cafe와 비교해 봤더니 파일 목록이 같았어요." + REAL)

# ---- install log ----
o = [sec("install")] + head(P2, "질문이 끝나면 틀을 복사하고 부품을 받아요")
L = LN("c_done", after="Creating a new")
L0 = [l for l in L if not ltext(l).startswith(("npm warn ERESOLVE", "137 packages", "  run `npm fund`", "found 0 vuln"))]
L = []
for l in L0:
    if not ltext(l).strip() and L and not ltext(L[-1]).strip():
        continue
    L.append(l)
cutS = next(i for i, l in enumerate(L) if ltext(l).startswith("Inside that directory"))
L = L[:cutS]
IT = [("gap",) if (it[0] == "line" and not "".join(r[0] for r in it[1]).strip()) else it for it in lines(L)]
t = TT(96, 196, 1060, IT, 21, prompt=False, minfs=18, tid="in-t")
o.append(t.html())
i_dep = t.find("Installing dependencies:")
i_dev = t.find("Installing devDependencies:")
i_add = t.find("added 349")
i_ok = t.find("Success!")
o.append(t.boxw(1, i_dep, "Installing", CMD_AT, n=4, chars=26))
o.append(tag(1200, t.cy(i_dep + 2), "dependencies: 앱이 쓰는 부품 셋", CMD_AT, 1, 28))
o.append(t.boxw(2, i_dev, "Installing", GRAY, n=9, chars=30))
o.append(tag(1200, t.cy(i_dev + 4), "devDependencies: 만들 때만 쓰는 도구", GRAY, 2, 28))
o.append(t.boxw(3, i_add, "added", GR, chars=len("added 349 packages, and audited 350 packages in 18s")))
o.append(tag(1200, t.cy(i_add), "node_modules에 349개", GR, 3, 28))
o.append(t.boxw(4, i_ok, "Success!", GR, chars=len(ltext(t.items[i_ok][1]))))
o.append(tag(1200, t.cy(i_ok), "다 됐어요", GR, 4, 28))
o.append(p(f"position:absolute;left:1200px;top:{t.top + 40}px;width:620px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "npm warn ERESOLVE 줄 세 개는 경고라서 빼고 보여 줘요. 만들기는 그대로 끝나요.", rise(5)))
W("install", o, "질문이 끝나면 Creating a new Next.js app 줄과 함께 홈 폴더 아래 next-cafe에 틀 파일을 복사해요. app-tw는 App Router와 Tailwind를 쓰는 틀이라는 뜻이에요. 이어서 부품을 받아요. dependencies는 앱이 돌아갈 때 쓰는 부품으로 next, react, react-dom 세 개예요. devDependencies는 만들 때만 쓰는 도구로 TypeScript, ESLint, Tailwind 같은 것들이에요. React 1강에서 본 package.json의 두 칸과 같아요. added 349 packages는 node_modules에 349개를 받았다는 뜻이에요. Generating route types는 페이지 주소의 타입을 미리 만들어 둔 것이고, Success가 나오면 끝이에요. 실제 화면에는 npm warn ERESOLVE overriding peer dependency 경고가 세 줄 찍혀요. 부품끼리 원하는 버전이 조금 달라서 npm이 맞춰 줬다는 경고라 그대로 두면 돼요." + REAL + " 경고 세 줄, 후원(funding) 안내 두 줄, 맨 아래 안내 문단은 빼고 보여 줘요.")

# =====================================================================================================================
# Part 3
# =====================================================================================================================
o = [sec("map")] + head(P3, "next-cafe 폴더 지도")
TREE = [("next-cafe/", INK, 0, None, None),
        ("app/", LAYC, 1, "화면을 만드는 폴더", "이 파트"),
        ("layout.tsx", LAYC, 2, "모든 페이지를 감싸는 틀", None),
        ("page.tsx", PAGEC, 2, "주소 / 에 나오는 화면", None),
        ("globals.css", CSSC, 2, "모든 페이지에 쓰는 CSS", None),
        ("favicon.ico", INK, 2, "탭 아이콘", None),
        ("public/", PUB, 1, "그림 파일, 이름 그대로 주소가 돼요", None),
        (".next/", GEN, 1, "Next.js가 만드는 결과물, 손대지 않아요", None),
        ("node_modules/", INK, 1, "받은 부품 349개", None),
        ("next.config.ts", CFG, 1, "Next.js 설정", None),
        ("package.json", CFG, 1, "부품 목록과 명령", None),
        ("tsconfig.json, eslint.config.mjs 외", CFG, 1, "TypeScript, 린터 설정", None),
        ("AGENTS.md", CFG, 1, "AI 코딩 도구용 안내", None)]
MX, TY, RH2 = 120, 192, 58
for k, (n_, c_, d, lab, ref) in enumerate(TREE):
    y = TY + k * RH2
    o.append(tree_row(MX, y, n_, c_, d, 28, rise(1) + DELAY(k * 45)))
    if lab:
        o.append(p(f"position:absolute;left:820px;top:{y}px;width:1000px;font-size:27px;line-height:50px;color:{SUB};white-space:nowrap", e(lab), rise(1) + DELAY(k * 45)))
o.append(tint(2, MX - 20, TY + RH2 - 4, 1720, RH2 * 3 + 2, PAGEC, 0.10))
o.append(caption("오늘 고칠 파일은 app 폴더의 layout.tsx와 page.tsx 두 개예요", 960, 2))
W("map", o, "만들어진 폴더를 지도로 그렸어요. 맨 위 app 폴더가 화면을 만드는 곳이에요. 안에 layout.tsx, page.tsx, globals.css가 있어요. layout.tsx는 모든 페이지를 감싸는 틀이고, page.tsx는 주소 빗금에 나오는 화면이에요. public은 React 3강과 같이 그림 파일을 두는 곳이에요. 점 next 폴더는 Next.js가 만드는 결과물이라 손대지 않아요. 아래는 부품 목록과 설정 파일이에요. React 3강의 Vite 프로젝트와 달리 index.html도 src 폴더도 없어요. 오늘 고칠 파일은 layout.tsx와 page.tsx 두 개예요. 다음 장부터 package.json, layout.tsx, page.tsx 순서로 읽어요." + " 폴더 목록은 ls -a로 본 실제 목록이고, 설정 파일 몇 개는 한 줄로 묶었어요.")

# ---- package.json ----
o = [sec("package")] + head(P3, "package.json: next dev, next build, next start")
pk = FILES["package.json"]
pl0 = flines(pk)
pl = pl0[:16] + ["__FOLD__ 8줄: tailwindcss, typescript, eslint 등"] + pl0[-2:]
ep = ed_lines("package.json", pl, 96, 196, 980, fs=24, total=len(pl0))
o.append(ep.html())
isc = next(i for i, l in enumerate(pl) if '"scripts"' in l)
idp = next(i for i, l in enumerate(pl) if '"dependencies"' in l)
o.append(ep.lsp(1, isc + 1, 4, PAGEC))
o.append(ep.lsp(2, idp + 1, 3, CMD_AT))
o.append(lspot_off(3))
SX2 = 1140
for k, (c_, d_) in enumerate([("npm run dev", "개발 서버 켜기 (4파트)"), ("npm run build", "올릴 파일 만들기 (4파트)"), ("npm start", "만든 파일로 서버 켜기"), ("npm run lint", "ESLint로 검사하기")]):
    o.append(p(f"position:absolute;left:{SX2}px;top:{ep.ly(isc + 1 + k) - 4}px;font-family:{MONO};font-size:26px;font-weight:700;line-height:{ep.fs * ep.lh + 8:.0f}px;color:{PAGEC};white-space:nowrap", e(c_), rise(1) + DELAY(k * 80)))
    o.append(p(f"position:absolute;left:{SX2 + 260}px;top:{ep.ly(isc + 1 + k) - 4}px;font-size:24px;line-height:{ep.fs * ep.lh + 8:.0f}px;color:{SUB};white-space:nowrap", e(d_), rise(1) + DELAY(k * 80)))
o.append(p(f"position:absolute;left:{SX2}px;top:{ep.ly(idp + 1) - 4}px;width:680px;font-size:26px;line-height:1.5;color:{CMD_AT};font-weight:700;word-break:keep-all", "next, react, react-dom 버전이 숫자 그대로 적혀 있어요", rise(2)))
o.append(p(f"position:absolute;left:{SX2}px;top:{ep.top + ep.h - 120}px;width:680px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "React 2강의 Vite 프로젝트는 vite, vite build, vite preview였어요.", rise(3)))
W("package", o, "package.json부터 열어요. React 1강에서 배운 부품 목록과 명령 파일이에요. scripts 칸에 명령 네 개가 있어요. npm run dev는 next dev로 개발 서버를 켜고, npm run build는 next build로 올릴 파일을 만들어요. npm start는 만든 파일로 서버를 켜고, npm run lint는 ESLint로 코드를 검사해요. start는 npm이 이름을 알아서 npm run 없이 쳐도 돼요. dependencies에는 next, react, react-dom이 있고, Vite가 적던 꺾쇠 기호 없이 버전 숫자가 그대로 적혀 있어요. React 2강의 Vite 프로젝트는 같은 자리에 vite, vite build, vite preview가 있었어요. devDependencies의 8줄은 접어 두었어요." + TPL)

# ---- layout.tsx ----
lay = FILES["app/layout.tsx"]
o = [sec("layout")] + head(P3, "app/layout.tsx: 모든 페이지를 감싸는 틀")
ll0 = flines(lay)
ll = ll0[:4] + ["__FOLD__ 글꼴(Geist) 불러오기 9줄"] + ll0[13:]
el = ed_lines("app/layout.tsx", ll, 96, 192, 1050, fs=20, total=len(ll0))
o.append(el.html())
i_css = next(i for i, l in enumerate(ll) if 'globals.css' in l)
i_meta = next(i for i, l in enumerate(ll) if 'export const metadata' in l)
i_fn = next(i for i, l in enumerate(ll) if 'export default function RootLayout' in l)
i_html = next(i for i, l in enumerate(ll) if l.strip() == "<html")
i_body = next(i for i, l in enumerate(ll) if '<body' in l)
o.append(el.lsp(1, i_meta, 4, LAYC))
blay = Browser(1200, 192, 624, "home.png", "localhost:3000", h_css=430, y0=0, tab="Create Next App", tid="lay-b")
o.append(blay.html())
o.append(box(1, blay.left + 106, blay.top + 4, 308, 40, LAYC, 4, 10))
o.append(tag(blay.left, blay.top + blay.h + 40, "metadata의 title이 탭 이름이 돼요", LAYC, 1, 26, lead=False))
o.append(el.lsp(2, i_body, 1, LAYC))
o.append(p(f"position:absolute;left:1200px;top:{blay.top + blay.h + 100}px;width:624px;font-size:26px;font-weight:700;line-height:1.5;color:{PAGEC};word-break:keep-all", "{children} 자리에 page.tsx의 화면이 들어가요", rise(2)))
o.append(el.lsp(3, i_css, 1, CSSC))
o.append(p(f"position:absolute;left:1200px;top:{blay.top + blay.h + 190}px;width:624px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "globals.css는 여기서 한 번 불러서 모든 페이지에 써요. 글꼴 줄(next/font)은 이름만 알아 둬요.", rise(3)))
o.append(lspot_off(4))
o.append(why("틀을 한 파일에 두면 페이지가 늘어나도 html, head, 탭 이름을 페이지마다 다시 적지 않아요", 4))
W("layout", o, "app 폴더의 layout.tsx예요. 모든 페이지를 감싸는 틀이라서 이름이 레이아웃이에요. 먼저 metadata를 봐요. title에 적힌 Create Next App이 브라우저 탭 이름으로 나와요. HTML과 CSS 1강에서 head의 title 태그로 적던 것을 여기서는 이렇게 적어요. 아래 RootLayout 함수가 돌려주는 JSX에 html과 body 태그가 있어요. React 3강의 index.html이 하던 일을 이 파일이 해요. body 안의 중괄호 children 자리에 page.tsx가 만든 화면이 들어가요. 맨 위에서 globals.css를 불러서 모든 페이지에 같은 CSS를 써요. Geist 글꼴을 불러오는 next/font 줄은 이름만 알아 두면 돼요. LayoutProps라는 타입도 Next.js가 만들어 준 것이라 그대로 둬요. 글꼴을 불러오는 9줄은 접어 두었어요." + TPL + SHOT)

# ---- page.tsx ----
pgt = FILES["app/page.tsx"]
o = [sec("page")] + head(P3, "app/page.tsx: 주소 / 에 나오는 화면")
pl_ = flines(pgt)
i_h1 = next(i for i, l in enumerate(pl_) if "<h1" in l)
keep_head = i_h1 + 2
shown = pl_[:keep_head] + [f"__FOLD__ 아래 {len(pl_) - keep_head - 3}줄은 code 태그, 링크, 버튼"] + pl_[-3:]
epg = ed_lines("app/page.tsx", shown, 96, 192, 1050, fs=20, total=len(pl_))
o.append(epg.html())
i_img = next(i for i, l in enumerate(shown) if 'src="/next.svg"' in l)
i_def = next(i for i, l in enumerate(shown) if "export default function Home" in l)
bpg = Browser(1200, 192, 624, "home.png", "localhost:3000", h_css=560, y0=0, tid="pg-b")
o.append(bpg.html())
o.append(epg.lsp(1, i_def, 1, PAGEC))
o.append(tag(1200, bpg.top + bpg.h + 40, "export default 한 함수가 이 화면이에요", PAGEC, 1, 26, lead=False))
o.append(epg.lsp(2, i_h1, 4, PAGEC))
h1r = rect_of("home", "h1")
o.append(box(2, *bpg.rect(h1r, 8), PAGEC, 4, 8))
o.append(epg.lsp(3, i_img, 1, PUB))
imr = rect_of("home", "img", "Next.js logo")
o.append(box(3, *bpg.rect(imr, 8), PUB, 4, 8))
o.append(tag(1200, bpg.top + bpg.h + 90, "/next.svg는 public 폴더의 next.svg예요", PUB, 3, 26, lead=False))
o.append(lspot_off(4))
o.append(why("파일 이름이 page로 정해져 있어서, 어느 파일이 화면인지 찾지 않아도 바로 알아요", 4))
W("page", o, "page.tsx는 주소 빗금, 그러니까 localhost 3000번 첫 화면에 나오는 내용이에요. React 3강의 App.tsx처럼 함수 하나가 JSX를 돌려줘요. 다른 점은 함수 앞에 export default가 붙어 있다는 것이에요. Next.js는 이 default로 내보낸 함수를 화면으로 써요. 가운데 h1 태그의 To get started 글자가 화면의 큰 제목이에요. 위의 Image 태그는 Next.js가 주는 그림 태그이고, src가 빗금 next.svg예요. public 폴더의 next.svg를 가리켜요. 아래 링크와 버튼 줄은 접어 두었어요. 화면을 바꾸려면 이 파일을 고쳐요. 주소마다 page.tsx를 하나씩 두는 방법은 3강에서 배워요." + TPL + SHOT)

# ---- layout + page = one page ----
o = [sec("frame")] + head(P3, "layout이 틀, page가 내용이에요")
FX0, FY0, FW, FH = 140, 210, 880, 640
o.append(f'<div id="fr-lay" style="position:absolute;left:{FX0}px;top:{FY0}px;width:{FW}px;height:{FH}px;box-sizing:border-box;border-radius:18px;border:4px solid {LAYC};background:#F3F0FB"></div>')
o.append(p(f"position:absolute;left:{FX0 + 30}px;top:{FY0 + 24}px;font-family:{MONO};font-size:30px;font-weight:700;color:{LAYC}", "layout.tsx"))
o.append(p(f"position:absolute;left:{FX0 + 30}px;top:{FY0 + 76}px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK}", "&lt;html lang=\"en\"&gt;<br>&#160;&#160;&lt;body&gt;"))
o.append(p(f"position:absolute;left:{FX0 + 30}px;top:{FY0 + FH - 100}px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK}", "&#160;&#160;&lt;/body&gt;<br>&lt;/html&gt;"))
o.append(f'<div id="fr-slot" style="position:absolute;left:{FX0 + 90}px;top:{FY0 + 170}px;width:{FW - 180}px;height:{FH - 300}px;box-sizing:border-box;border-radius:14px;border:3px dashed {PAGEC}"></div>')
o.append(p(f"position:absolute;left:{FX0 + 90}px;top:{FY0 + 170 + (FH - 300) / 2 - 22:.0f}px;width:{FW - 180}px;text-align:center;font-family:{MONO};font-size:30px;font-weight:700;color:{PAGEC}", "{children}"))
o.append(f'<div id="fr-page"{fly(1, "fr-src")} style="position:absolute;left:{FX0 + 90}px;top:{FY0 + 170}px;width:{FW - 180}px;height:{FH - 300}px;box-sizing:border-box;border-radius:14px;border:3px solid {PAGEC};background:#E6F4F5;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:10px">'
         + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{PAGEC}", "page.tsx") + p(f"font-size:26px;color:{INK}", "To get started, edit the page.tsx file.") + '</div>')
o.append(f'<div id="fr-src" style="position:absolute;left:1180px;top:{FY0 + 170}px;width:600px;height:{FH - 300}px;box-sizing:border-box;border-radius:14px;border:3px solid {PAGEC};background:#FFFFFF;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:10px">'
         + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{PAGEC}", "page.tsx") + p(f"font-size:24px;color:{SUB}", "주소 / 의 내용") + '</div>')
o.append(p(f"position:absolute;left:1180px;top:{FY0 + 30}px;width:600px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "주소를 열면 Next.js가 layout 안에 page를 끼워 한 페이지를 만들어요.", rise(2)))
o.append(p(f"position:absolute;left:1180px;top:{FY0 + FH - 60}px;width:600px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "React 3강에서는 main.tsx가 App을 #root에 그렸어요. Next.js는 그 일을 파일 이름만 보고 알아서 해요.", rise(3)))
W("frame", o, "두 파일이 어떻게 한 페이지가 되는지 그림으로 봐요. 보라색 layout.tsx가 바깥 틀이에요. html과 body를 가지고 있고, 가운데 children 자리가 비어 있어요. 주소 빗금을 열면 Next.js가 그 주소의 page.tsx를 가져와 children 자리에 끼워요. 그래서 화면에는 layout의 틀과 page의 내용이 합쳐진 한 페이지가 나와요. React 3강에서는 main.tsx가 App 컴포넌트를 root 칸에 그리는 코드를 직접 적었어요. Next.js에서는 그런 코드 없이 파일 이름만 보고 알아서 끼워 줘요. page가 여러 개가 되는 것은 3강에서, layout 말고 다른 특별한 파일 이름은 4강에서 봐요.")

# ---- globals.css and public ----
o = [sec("css")] + head(P3, "globals.css와 public은 React 3강에서 본 그대로예요")
gc = FILES["app/globals.css"]
gl0 = flines(gc)
ec = ed_lines("app/globals.css", gl0[:14] + [f"__FOLD__ 다크 모드와 body 글꼴 {len(gl0) - 14}줄"], 96, 192, 820, fs=22, total=len(gl0))
o.append(ec.html())
o.append(ec.lsp(1, 0, 1, CSSC))
o.append(tag(ec.left + 470, ec.cy(0), "React 5강의 Tailwind 한 줄", CSSC, 1, 26))
o.append(lspot_off(2))
pubs = sorted(k for k in FILES if k.startswith("public/"))
PX0 = 1000
o.append(sat_label(PX0, 200, "public/", PUB, rise(2), 30))
for k, f in enumerate(pubs):
    o.append(tree_row(PX0, 250 + k * 54, f.split("/")[1], PUB if f.endswith("next.svg") else INK, 1, 27, rise(2) + DELAY(k * 60)))
o.append(arrow(PX0 + 300, 250 + pubs.index("public/next.svg") * 54 + 25, PX0 + 420, 250 + pubs.index("public/next.svg") * 54 + 25, PUB, 3, 4, 14))
o.append(p(f"position:absolute;left:{PX0 + 440}px;top:{250 + pubs.index('public/next.svg') * 54}px;font-family:{MONO};font-size:27px;font-weight:700;line-height:50px;color:{PUB};white-space:nowrap", "/next.svg", rise(3)))
o.append(p(f"position:absolute;left:{PX0}px;top:560px;width:820px;font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "public의 파일은 폴더 이름 없이 / 뒤에 파일 이름만 적으면 열려요.", rise(3)))
o.append(p(f"position:absolute;left:{PX0}px;top:650px;width:820px;font-family:{MONO};font-size:26px;line-height:1.5;color:{SUB}", "localhost:3000/next.svg", rise(3)))
o.append(caption("CSS는 layout.tsx가 한 번 불러서 모든 페이지에 쓰고, 그림은 public에 둬요", 960, 4))
W("css", o, "app 폴더의 globals.css예요. 맨 위 at import tailwindcss 한 줄은 React 5강에서 Vite 프로젝트에 직접 적었던 그 줄이에요. 여기서는 처음부터 적혀 있어요. 아래 줄은 밝은 화면과 어두운 화면의 바탕색, 글자색을 정한 변수예요. 이 파일은 앞에서 본 layout.tsx가 한 번 불러서 모든 페이지에 써요. 오른쪽 public 폴더도 React 3강과 같아요. 안에 있는 그림 파일은 폴더 이름 없이 빗금 뒤에 파일 이름만 적으면 열려요. page.tsx의 빗금 next.svg가 이 파일이에요. 브라우저로 localhost 3000번 빗금 next.svg를 열어도 그림이 나와요." + TPL)

# ---- the settings files ----
o = [sec("config")] + head(P3, "설정 파일은 대부분 그대로 둬요")
CF = [("next.config.ts", "Next.js 설정. Tailwind 연결과 Cache Components가 적혀 있어요", "6강에서 다시"),
      ("tsconfig.json", "TypeScript 설정. 짧은 경로 @/* 가 여기 있어요", "6파트에서 써요"),
      ("eslint.config.mjs", "ESLint 규칙. npm run lint가 읽어요", "그대로"),
      ("next-env.d.ts", "Next.js가 만든 타입 파일. git에 안 올려요", "손대지 않아요"),
      ("AGENTS.md", "AI 코딩 도구에게 최신 Next.js 문서를 읽으라고 알려요", "그대로"),
      (".gitignore", "git에 안 올릴 것: node_modules, .next 등", "React 1강과 같아요"),
      (".next/", "개발 서버와 build가 만드는 결과물. 지워도 다시 생겨요", "손대지 않아요")]
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:196px;width:1728px">'
         + "".join(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                   + p(f"width:400px;flex:none;font-family:{MONO};font-size:29px;font-weight:700;color:{GEN if n_ == '.next/' else CFG}", e(n_))
                   + p(f"flex:1;font-size:28px;line-height:1.35;color:{INK};word-break:keep-all", e(d_))
                   + p(f"width:240px;flex:none;text-align:right;font-size:25px;font-weight:700;color:{GRAY}", e(r_)) + '</div>'
                   for n_, d_, r_ in CF) + '</div>')
nc_ = FILES["next.config.ts"]
o.append(p(f"position:absolute;left:96px;top:870px;width:1728px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", f'AGENTS.md가 가리키는 문서는 <span style="font-family:{MONO};color:{INK}">node_modules/next/dist/docs/</span>에 들어 있어요. 설치한 버전의 공식 문서예요.', rise(2)))
W("config", o, "나머지는 설정 파일이에요. 대부분 처음 모양 그대로 둬요. next.config.ts는 Next.js 설정이에요. Tailwind를 연결하는 줄과 Cache Components를 켜는 줄이 들어 있는데, Cache Components는 6강에서 다시 봐요. tsconfig.json은 React 4강에서 본 TypeScript 설정이고, 6파트에서 쓸 짧은 경로 at 빗금 별표가 여기 적혀 있어요. eslint.config.mjs는 npm run lint가 읽는 규칙이에요. next-env.d.ts는 Next.js가 만든 타입 파일이라 손대지 않아요. AGENTS.md는 Claude Code 같은 AI 코딩 도구에게 학습한 옛날 Next.js 말고 설치한 버전의 문서를 읽으라고 알려 주는 파일이에요. 그 문서는 node_modules의 next 폴더 안에 들어 있어요. 마지막 점 next 폴더는 개발 서버와 build가 만드는 결과물이에요. gitignore에 적혀 있어서 GitHub에 올라가지 않고, 지워도 다시 생겨요." + TPL)
