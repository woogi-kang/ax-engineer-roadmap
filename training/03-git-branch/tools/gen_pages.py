# Generates the hand-drawn pages of the branch deck (cover, toc, concept, reset, error pages).
# The conflict and Pull Request pages moved to 180-git-conflicts/tools/gen_pages.py.
# Usage: python3 tools/gen_pages.py slides
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import spot, spot_off, ring, box, SLAM, STAGGER, WIPE, DELAY  # noqa: E402
OUT = sys.argv[1]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
# The player shows the first sentence of a note in bold, so each note starts with the slide's point.
LEAD = {'toc': '오늘은 브랜치를 만들고, 합치고, 되돌리는 순서로 가요.', 'pr-github': 'Pull Request 화면에서는 제목, 합칠 방향, 설명, 바뀐 줄을 차례로 확인하고 합쳐요.', 'sc-adjacent': '바로 붙은 두 줄을 각자 고치면 다른 줄이어도 충돌이 나요.', 'sc-delete': '한쪽이 지운 파일을 다른 쪽이 고치면 modify/delete 충돌이 나요.', 'rs-delete': 'deleted by them이면 git rm으로 지우거나 git add로 남긴 뒤 커밋해요.', 'sc-addadd': '두 브랜치가 같은 이름의 새 파일을 따로 만들면 add/add 충돌이 나요.', 'sc-pull': 'pull 설정이 없으면 갈라진 상태에서 pull이 fatal로 멈춰요.', 'pull-config': 'git config --global pull.rebase false를 한 번 쳐 두면 pull이 merge로 합쳐요.', 'rs-pull': '설정한 뒤 다시 pull하면 시나리오 1과 같은 충돌 표시가 나와요.', 'sc-pr': 'PR을 올린 사이 main이 같은 줄을 바꾸면 PR 화면에 충돌이 떠요.', 'cheatsheet': '오늘 배운 명령을 브랜치, 합치기, 되돌리기 세 묶음으로 모았어요.'}
def W(name, s):
    if name in LEAD:
        s = s.replace("<aside>", "<aside>" + LEAD[name] + " ", 1)
    open(os.path.join(OUT, name + ".html"), "w").write(s.strip() + "\n")
def sec(i, bg="#F6F5F1", extra=""):
    return f'<section id="{i}" data-transition="fade" style="background:{bg};color:#1D2330;font-family:{SANS};padding:96px;display:flex;flex-direction:column{extra}">'
def head(eyebrow, title, color="#2459C9", top=72):
    return (f'<p style="position:absolute;left:96px;top:{top}px;width:1728px;font-size:26px;font-weight:700;color:{color}">{eyebrow}</p>\n'
            f'<h2 style="position:absolute;left:96px;top:{top+50}px;width:1728px;font-size:60px;font-weight:700;line-height:1.15;color:#1D2330">{title}</h2>')
def node(x, y, color, r=20, kind="n", attrs=""):
    st = f"background:#FFFFFF;border:7px solid {color}" if kind == "merge" else f"background:{color};border:4px solid {color}"
    return f'<div{attrs} style="position:absolute;left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%;{st}"></div>'
def hline(x1, x2, y, color, attrs=""):
    return f'<div{attrs} style="position:absolute;left:{x1}px;top:{y-3}px;width:{x2-x1}px;height:6px;background:{color}"></div>'
def conn(x1, y1, x2, y2, color, attrs=""):
    return f'<x-connector{attrs} x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="color:{color};border-width:6px"></x-connector>'
def pill(x, y, text, kind="main", attrs=""):
    w = round(len(text) * 14.5 + 28)
    st = {"main": "background:#2459C9;color:#FFFFFF", "green": "background:#1F8A4C;color:#FFFFFF", "orange": "background:#B26A00;color:#FFFFFF",
          "head": "background:#1D2330;color:#F6F5F1", "origin": "background:#E7DEFC;color:#4A2FA8;border:2px solid #8E6FEA"}[kind]
    return f'<p{attrs} style="position:absolute;left:{x - w//2}px;top:{y}px;width:{w}px;font-family:{MONO};font-size:24px;font-weight:700;line-height:1.5;text-align:center;border-radius:8px;{st}">{text}</p>'
def code(text, bg="#EEEFF2", color="#1D2330", size=24):
    return f'<p style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};padding:10px 16px;border-radius:10px">{text}</p>'
BL, BLL, GR, GRL, OR, ORL = "#2459C9", "#9DB8F2", "#1F8A4C", "#9ED3B4", "#B26A00", "#E4C08A"
HAIR = "#D9D6CD"   # 2px hairline that separates groups instead of a bordered card (Stageshow: compose, don't box)
def vrule(x, top, h, attrs=""):
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{top}px;width:2px;height:{h}px;background:{HAIR}"></div>'

# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:#1D2330;color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
 '<p style="font-size:28px;font-weight:700;color:#8FB3FF;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 보충 학습 자료</p>',
 f'<h1{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.1;color:#F6F5F1">브랜치 만들고<br>합치기</h1>',
 '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">따로 작업하고, 합치고,<br>되돌리는 법</p>']
# decorative graph on the right
y0, y1 = 560, 400
cov += [hline(1100, 1760, y0, "#5B7BC0"), conn(1260, y0, 1380, y1, "#4E9E70"), hline(1380, 1540, y1, "#4E9E70"), conn(1540, y1, 1660, y0, "#4E9E70")]
for x in (1100, 1260, 1660, 1760):
    cov.append(node(x, y0, "#8FB3FF", 24, "merge" if x == 1660 else "n"))
for x in (1380, 1540):
    cov.append(node(x, y1, "#7FD18B", 24))
cov += [pill(1540, y1 - 72, "feature/login", "green"), pill(1760, y0 + 44, "main", "main")]
cov += ['<aside>브랜치를 점(커밋)과 이름표(브랜치) 그림으로 배워요. 2강(Git 시작하기)에서 쓰던 hello-git 저장소로 이어서 실습해요. 명령마다 이름표와 HEAD가 어디로 움직이는지 봐요.</aside>', '</section>']
W("cover", "\n".join(cov))

# ---------- toc ----------
parts = [("Lightbulb", "#3A4150", "브랜치란?", "점, 이름표, HEAD", "3–6쪽"),
         ("Link", "#1A7340", "만들고 옮기기", "branch · checkout · switch", "7–14쪽"),
         ("Activity", "#2459C9", "합치기", "merge · 이름 규칙", "15–19쪽"),
         ("Activity", "#8A5200", "갈라진 길", "merge 커밋", "20–25쪽"),
         ("Wrench", "#8A5200", "되돌리기", "git reset 옵션 세 가지", "26–37쪽"),
         ("Wrench", "#1E3F8F", "막힐 때와 요약", "자주 나는 에러, 한 장 요약", "38–40쪽")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:#1D2330;font-family:{SANS};padding:96px 128px;display:flex;flex-direction:column;gap:40px">',
     '<h2 style="font-size:64px;font-weight:700;line-height:1.15;color:#1D2330">오늘의 순서</h2>',
     f'<div{STAGGER(1, 90)} style="display:grid;grid-template-columns:repeat(3,1fr);column-gap:64px;flex:1">']
for i, (ic, c, h, sub, pg) in enumerate(parts, 1):
    t.append(f'<div style="display:flex;flex-direction:row;gap:28px;align-items:flex-start;border-top:2px solid {HAIR};padding:36px 0 0 0">'
             f'<p style="width:64px;flex:none;font-size:72px;font-weight:900;line-height:1.2;margin-top:-14px;color:{c}">{i}</p>'
             f'<div style="display:flex;flex-direction:column;gap:14px"><h3 style="font-size:44px;font-weight:700;line-height:1.2;color:#1D2330">{h}</h3>'
             f'<p style="font-size:30px;line-height:1.4;color:#4A5262">{sub}</p><p style="font-size:26px;color:#9AA0AB">{pg}</p></div></div>')
t += ['</div>', '<p style="font-size:26px;color:#4A5262">마지막 40쪽은 한 장 요약이에요.</p>',
      '<aside>2강과 같은 hello-git 저장소로 이어서 실습해요. 2~5부는 커밋 그래프 하나가 계속 자라는 이야기예요. 같은 줄을 양쪽에서 고쳤을 때 나는 충돌과 Pull Request는 다음 강의에서 같은 저장소로 이어서 해요.</aside>', '</section>']
W("toc", "\n".join(t))

# ---------- why ----------
w = [sec("why"), head("브랜치란?", "왜 브랜치를 쓸까요?")]
w.append('<div id="why-a" style="position:absolute;left:96px;top:250px;width:840px;height:620px;border-radius:24px"></div>')
w.append('<div id="why-b" style="position:absolute;left:984px;top:250px;width:840px;height:620px;border-radius:24px"></div>')
w.append(vrule(959, 280, 560))
w += [spot(1, target="why-a", pad=6, r=26), spot(2, target="why-b", pad=6, r=26), spot_off(3)]
w.append(f'<div style="position:absolute;left:136px;top:296px;width:760px;display:flex;flex-direction:row;gap:14px;align-items:center"><x-icon name="Warning" style="width:44px;height:44px;color:#A33131"></x-icon><h3 style="font-size:34px;font-weight:700;color:#A33131">모두 main에 바로 커밋</h3></div>')
w.append(f'<div style="position:absolute;left:1024px;top:296px;width:760px;display:flex;flex-direction:row;gap:14px;align-items:center"><x-icon name="CheckCircle" style="width:44px;height:44px;color:#1A7340"></x-icon><h3 style="font-size:34px;font-weight:700;color:#1A7340">각자 브랜치에서 작업</h3></div>')
cols = [BL, GR, OR, GR, BL, OR, GR]
y = 560
w.append(hline(176, 856, y, "#D5D9E0"))
for i, c in enumerate(cols):
    w.append(node(176 + i * 113, y, c, 22))
w.append(pill(856, y + 40, "main", "main"))
w.append('<div style="position:absolute;left:136px;top:720px;width:760px;display:flex;flex-direction:column;gap:14px">'
         '<p style="font-size:32px;line-height:1.4;color:#1D2330">반쯤 만든 기능이 main에 섞여요</p>'
         '<p style="font-size:32px;line-height:1.4;color:#1D2330">누구 작업이 문제인지 찾기 어려워요</p></div>')
ym, yg, yo = 600, 450, 450
w += [hline(1064, 1744, ym, BLL), conn(1150, ym, 1250, yg, GRL), hline(1250, 1370, yg, GRL), conn(1370, yg, 1470, ym, GRL),
      conn(1470, ym, 1570, yo, ORL), hline(1570, 1640, yo, ORL), conn(1640, yo, 1744, ym, ORL)]
for x in (1064, 1150, 1470, 1744):
    w.append(node(x, ym, BL, 22, "merge" if x in (1470, 1744) else "n"))
for x in (1250, 1370):
    w.append(node(x, yg, GR, 22))
for x in (1570, 1640):
    w.append(node(x, yo, OR, 22))
w += [pill(1310, yg - 66, "feature/login", "green"), pill(1605, yo - 66, "fix/typo", "orange"), pill(1744, ym + 40, "main", "main")]
w.append('<div style="position:absolute;left:1024px;top:720px;width:760px;display:flex;flex-direction:column;gap:14px">'
         '<p style="font-size:32px;line-height:1.4;color:#1D2330">다 만든 다음에 main으로 합쳐요</p>'
         '<p style="font-size:32px;line-height:1.4;color:#1D2330">main은 늘 잘 돌아가는 상태로 남아요</p></div>')
w.append('<p data-build-in="rise order 3" style="position:absolute;left:96px;top:916px;width:1728px;font-size:34px;font-weight:700;color:#1D2330">브랜치는 본 줄기(main)를 그대로 두고 옆으로 갈래를 내서 작업하는 방법이에요.</p>')
w.append('<aside>왼쪽은 세 사람이 main 하나에 번갈아 커밋한 모습이에요. 색이 섞여 있죠. 오른쪽은 각자 갈래(브랜치)에서 작업하고 끝나면 합친 모습이에요. 흰 점은 두 줄기를 합친 커밋이에요. 혼자 일할 때도 실험은 브랜치에서 하면 main을 망가뜨릴 걱정이 없어요.</aside></section>')
W("why", "\n".join(w))

# ---------- naming ----------
n = [sec("naming"), head("합치기 · 브랜치 이름", "브랜치 이름은 타입/하는 일")]
n.append(f'<div style="position:absolute;left:96px;top:250px;width:1728px;height:150px;background:#1D2330;border-radius:24px;display:flex;flex-direction:row;align-items:center;gap:8px;padding:0 48px">'
         f'<p style="font-family:{MONO};font-size:56px;font-weight:700;color:#7FD18B">feature</p>'
         f'<p style="font-family:{MONO};font-size:56px;font-weight:700;color:#BFC6D4">/</p>'
         f'<p style="font-family:{MONO};font-size:56px;font-weight:700;color:#F2C46D">login-button</p><div style="flex:1"></div>'
         f'<p style="font-size:26px;color:#BFC6D4">타입 · 슬래시 · 하는 일(소문자, 하이픈)</p></div>')
types = [("feature/", "새 기능", "feature/login-button", "#1A7340"), ("fix/", "버그 수정", "fix/login-error", "#A33131"),
         ("docs/", "문서", "docs/login-guide", "#1E3F8F"), ("refactor/", "구조 개선", "refactor/user-api", "#8A5200"),
         ("chore/", "설정, 패키지", "chore/eslint-setup", "#4A5262")]
n.append('<div style="position:absolute;left:96px;top:440px;width:1728px;display:flex;flex-direction:column">')
for k, (a, b, c, col) in enumerate(types):
    n.append(f'<div{" id=\"nm-feature\"" if k == 0 else ""} style="display:flex;flex-direction:row;align-items:center;height:84px;padding:0 24px;border-bottom:2px solid {HAIR}">'
             f'<p style="width:360px;flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{col}">{a}</p>'
             f'<p style="width:420px;flex:none;font-size:34px;font-weight:700;color:#1D2330">{b}</p>'
             f'<p style="font-family:{MONO};font-size:30px;color:#4A5262">{c}</p></div>')
n.append('</div>')
n.append(spot(1, target="nm-feature", pad=8, r=22))
n.append(spot_off(2))
n.append('<p data-build-in="rise order 2" style="position:absolute;left:96px;top:916px;width:1728px;font-size:34px;font-weight:700;color:#1D2330">새 기능은 feature/예요. 커밋 메시지 타입 feat:와 헷갈리지 않게 봐요.</p>')
n.append('<aside>브랜치 이름 앞부분만 봐도 무슨 작업인지 알 수 있어요. 새 기능 브랜치는 feature/로 시작하고, 그 브랜치에서 하는 커밋 메시지는 feat:로 써요. fix, docs, refactor, chore는 커밋 메시지와 같은 말이에요. 팀에 정해진 규칙이 있으면 그걸 따라요.</aside></section>')
W("naming", "\n".join(n))
n = [sec("naming-ok"), head("합치기 · 브랜치 이름", "이렇게 짓고, 이건 피해요")]
n.append('<div style="position:absolute;left:96px;top:250px;width:1728px;height:620px;display:flex;flex-direction:row;gap:24px">')
n.append(f'<div style="flex:1;display:flex;flex-direction:column;gap:28px;padding:40px 44px 40px 0">'
         f'<div style="display:flex;flex-direction:row;gap:12px;align-items:center"><x-icon name="CheckCircle" style="width:44px;height:44px;color:#1A7340"></x-icon><p style="font-size:34px;font-weight:700;color:#1A7340">이렇게</p></div>'
         f'<p style="font-family:{MONO};font-size:40px;line-height:1.5;color:#1D2330">feature/login-button</p>'
         f'<p style="font-family:{MONO};font-size:40px;line-height:1.5;color:#1D2330">fix/12-login-error<br><span style="font-family:{SANS};font-size:30px;color:#6A7180">이슈 12번</span></p></div>')
n.append(vrule(863, 30, 560))
n.append(f'<div style="flex:1;display:flex;flex-direction:column;gap:28px;padding:40px 0 40px 44px">'
         f'<div style="display:flex;flex-direction:row;gap:12px;align-items:center"><x-icon name="Warning" style="width:44px;height:44px;color:#A33131"></x-icon><p style="font-size:34px;font-weight:700;color:#A33131">이건 피해요</p></div>'
         f'<p style="font-family:{MONO};font-size:40px;line-height:1.5;color:#A33131;text-decoration:line-through">login, 내작업, final2</p><p style="font-family:{SANS};font-size:30px;line-height:1.2;color:#6A7180;margin-top:-20px">무슨 일인지 모름</p>'
         f'<p style="font-family:{MONO};font-size:40px;line-height:1.5;color:#A33131;text-decoration:line-through">Feature/Login Button</p><p style="font-family:{SANS};font-size:30px;line-height:1.2;color:#6A7180;margin-top:-20px">대문자, 띄어쓰기</p></div>')
n.append('</div>')
n.append('<p style="position:absolute;left:96px;top:916px;width:1728px;font-size:34px;font-weight:700;color:#1D2330">소문자와 하이픈(-)만 쓰고, 무슨 일인지 이름에 적어요.</p>')
n.append('<aside>띄어쓰기는 명령어에서 이름이 끊기니 하이픈(-)으로 이어요. 대문자는 운영체제에 따라 헷갈릴 수 있어 소문자로 통일해요. 이슈 번호를 쓰는 팀이면 fix/12-login-error처럼 앞에 붙여요. 팀에 정해진 규칙이 있으면 그걸 따라요.</aside></section>')
W("naming-ok", "\n".join(n))

# ---------- merge-kinds ----------
m = [sec("merge-kinds", "#ECEAE3"), head("개념 정리", "merge는 두 가지 모습으로 끝나요")]
for i, (title, sub, col) in enumerate([("Fast-forward", "main에 새 커밋이 없을 때<br>이름표만 앞으로 당겨요", BL), ("merge 커밋", "양쪽에 새 커밋이 있을 때<br>둘을 잇는 커밋을 새로 만들어요", OR)]):
    L = 96 + i * 888
    m.append(f'<h3 style="position:absolute;left:{L+40}px;top:296px;width:760px;font-size:36px;font-weight:700;color:{col}">{title}</h3>')
    m.append(f'<p style="position:absolute;left:{L+40}px;top:720px;width:760px;font-size:28px;line-height:1.45;color:#1D2330">{sub}</p>')
m.append(vrule(959, 280, 560))
# FF
ym, yu = 560, 430
m += [hline(176, 400, ym, BLL), conn(400, ym, 520, yu, GRL), hline(520, 660, yu, GRL)]
for x in (176, 288, 400): m.append(node(x, ym, BL, 22))
for x in (520, 660): m.append(node(x, yu, GR, 22))
m += [pill(400, ym + 40, "main", "main", ' id="mk-main0"'), pill(660, yu - 66, "feature", "green")]
# main flies to the feature tip; the old spot stays as a dashed ghost so the end state (PDF) shows where it came from
m.append(f'<div data-build-in="fade order 1" style="position:absolute;left:351px;top:{ym + 36}px;width:98px;height:44px;box-sizing:border-box;background:rgba(236,234,227,.8);border:3px dashed #9AA0AB;border-radius:10px"></div>')
m.append(pill(660, yu - 110, "main", "main", ' data-build-in="fly order 1" data-from="mk-main0"'))
m.append(f'<p data-build-in="fade order 1"{DELAY(500)} style="position:absolute;left:716px;top:{yu - 110}px;width:200px;font-size:24px;font-weight:700;line-height:1.5;color:#1E3F8F">여기로 이동</p>')
# merge commit
o0 = 984
m += [hline(o0 + 80, o0 + 760, ym, BLL), conn(o0 + 304, ym, o0 + 424, yu, ORL), hline(o0 + 424, o0 + 544, yu, ORL)]
m.append(conn(o0 + 544, yu, o0 + 664, ym, ORL, WIPE(2)))
for x in (80, 192, 304, 474): m.append(node(o0 + x, ym, BL, 22))
for x in (424, 544): m.append(node(o0 + x, yu, OR, 22))
m.append(node(o0 + 664, ym, BL, 22, "merge", ' data-build-in="pop order 2"'))
m.append(pill(o0 + 544, yu - 66, "docs", "orange"))
m.append(pill(o0 + 664, ym + 40, "main", "main", ' data-build-in="rise order 2"'))
m.append('<p style="position:absolute;left:96px;top:900px;width:1728px;font-size:28px;font-weight:700;color:#1D2330">명령은 똑같이 git merge 브랜치이름. 어느 쪽이 될지는 Git이 정해요.</p>')
m.append('<aside>왼쪽은 feature/login, 오른쪽은 docs/login-guide를 합친 모습이에요. merge 커밋(흰 점)은 부모가 둘이라 두 줄기의 기록을 모두 품고 있어요. 팀 작업에서는 다음 강의에서 배울 Pull Request로 합칠 때 대부분 오른쪽처럼 merge 커밋이 생겨요.</aside></section>')
W("merge-kinds", "\n".join(m))

# ---------- errors ----------
# (x, y, w, h) of each error block for the pen box, measured in the built HTML. Change the error text, measure again.
ERR_BOX = {("err-name", 0): (154, 363, 764, 241), ("err-name", 1): (1002, 363, 764, 165),
           ("err-dirty", 0): (154, 363, 1612, 214)}


def errpage(i, eyebrow, title, panels, aside):
    o = [f'<section id="{i}" data-transition="fade" style="background:#ECEAE3;color:#1D2330;font-family:{SANS};padding:112px 128px;display:flex;flex-direction:column;gap:40px">',
         f'<div style="display:flex;flex-direction:column;gap:12px"><p style="font-size:26px;font-weight:700;color:#A33131">{eyebrow}</p>'
         f'<h2 style="font-size:60px;font-weight:700;line-height:1.15;color:#1D2330">{title}</h2></div>',
         '<div style="display:flex;flex-direction:row;gap:32px;flex:1">']
    for k, (ic, h, err, why, fixes) in enumerate(panels):
        o.append(f'<div style="flex:1;display:flex;flex-direction:column;gap:20px;padding:32px">'
                 f'<div style="display:flex;flex-direction:row;gap:16px;align-items:center"><x-icon name="{ic}" style="width:48px;height:48px;color:#A33131"></x-icon><h3 style="font-size:34px;font-weight:700;color:#1D2330">{h}</h3></div>'
                 f'<p id="{i}-e{k}" style="font-family:{MONO};font-size:{26 if len(panels) > 1 else 28}px;line-height:1.45;color:#F28B82;background:#1B2029;padding:20px 24px;border-radius:12px">{err}</p>'
                 f'<p style="font-size:30px;line-height:1.45;color:#4A5262">{why}</p>'
                 f'<div data-build-in="rise order {len(panels) + 1}" style="display:flex;flex-direction:column;gap:12px;margin-top:28px;border-top:2px solid #C9C5BA;padding-top:32px">' + "".join(code(x, size=28) for x in fixes) + '</div></div>')
        if (i, k) in ERR_BOX:
            o.append(box(k + 1, *ERR_BOX[(i, k)], "#A33131"))
    o += ['</div>', f'<aside>{aside}</aside>', '</section>']
    W(i, "\n".join(o))

errpage("err-name", "에러 1 · 브랜치 이름", "옮기려는데, 만들려는데 안 돼요",
        [("Search", "없는 브랜치로 옮김", "$ git checkout feature/nope<br>error: pathspec 'feature/nope' did not match any file(s) known to git<br>$ git switch feature/nope<br>fatal: invalid reference: feature/nope",
          "이름 오타이거나 아직 안 만든 브랜치예요", ["git branch", "git checkout -b feature/nope"]),
         ("Link", "이미 있는 이름으로 만듦", "$ git checkout -b feature/login<br>fatal: a branch named 'feature/login' already exists",
          "같은 이름이 벌써 있어요. -b 없이 옮겨 가요", ["git checkout feature/login"])],
        "pathspec 에러는 Git이 브랜치도 파일도 못 찾았다는 뜻이에요. switch로 치면 같은 상황에서 invalid reference가 나와요. git branch로 목록을 보고 철자를 확인해요. 새로 만들 생각이었다면 -b를 붙여요. already exists는 반대로 이미 있는 이름에 -b를 붙였을 때 나요.")
errpage("err-dirty", "에러 2 · 커밋 안 한 변경", "브랜치를 옮기려는데 막혀요",
        [("Warning", "고친 파일이 그대로 있음", "error: Your local changes to the following files would be overwritten by checkout:<br>&#160;&#160;&#160;&#160;&#160;&#160;&#160;&#160;login.md<br>Please commit your changes or stash them before you switch branches.<br>Aborting",
          "옮겨 가면 고친 내용이 덮어써져서 Git이 멈췄어요. 먼저 커밋하고 옮겨요", ["git add login.md", 'git commit -m "feat: ..."', "git checkout feature/login"])],
        "옮겨 갈 브랜치에서 같은 파일 내용이 다를 때만 나요. 고친 내용을 잃지 않게 지켜 주는 에러예요. 작업이 덜 끝났어도 지금 브랜치에 커밋해 두고 옮기면 돼요. 메시지에 나오는 stash(잠깐 치워 두기)는 7강에서 배워요.")

# ---------- cheatsheet ----------
ch = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:#1D2330;font-family:{SANS};padding:112px 128px;display:flex;flex-direction:column;gap:40px">',
      '<h2 style="font-size:64px;font-weight:700;line-height:1.15;color:#1D2330">한 장 요약</h2>', '<div style="display:flex;flex-direction:row;gap:24px;flex:1">']
cards = [("브랜치", "#1A7340", "#FFFFFF", "#1D2330", "git branch<br>git branch 이름<br>git checkout 이름<br>git checkout -b 이름<br>git branch -d 이름<br><br>switch로 써도 돼요<br>git switch 이름<br>git switch -c 이름"),
         ("합치기", "#2459C9", "#FFFFFF", "#1D2330", "git checkout main<br>git merge 이름<br>git branch -d 이름<br><br>main에 새 커밋이 없으면<br>Fast-forward<br><br>양쪽에 있으면<br>merge 커밋"),
         ("push 전에 되돌리기", "#8A5200", "#FFFFFF", "#1D2330", "git reset --soft HEAD~1<br>변경은 대기실에<br><br>git reset HEAD~1<br>변경은 작업 폴더에<br><br>git reset --hard HEAD~1<br>변경까지 지워요")]
for k, (h, hc, bg, tc, body) in enumerate(cards):
    hc, tc = ("#5A3BB8", "#1D2330") if bg == "#1D2330" else (hc, tc)
    bd = "" if k == 0 else f"border-left:2px solid {HAIR};"
    ch.append(f'<div style="flex:1;display:flex;flex-direction:column;gap:16px;{bd}padding:8px 28px">'
              f'<h3 style="font-size:36px;font-weight:700;color:{hc}">{h}</h3>'
              f'<p style="font-family:{MONO};font-size:28px;line-height:1.8;color:{tc}">{body}</p></div>')
ch += ['</div>', f'<p style="font-size:28px;font-weight:700;color:#1D2330">브랜치 이름: <span style="color:#1A7340">feature/login-button</span> · 다음 강의에서는 충돌을 풀고 Pull Request로 합쳐요</p>',
       '<aside>수업 끝에 이 장을 띄워 두고, 칠판에 그래프를 그리며 명령마다 이름표와 HEAD가 어디로 가는지 학생이 직접 말해 보게 해요. hello-git은 지우지 말고 그대로 둬요. 다음 강의가 이 모습에서 시작해요.</aside>', '</section>']
W("cheatsheet", "\n".join(ch))

# ---------- merge-how ----------
h = [sec("merge-how"), head("합치기", "merge는 받는 쪽에서 해요")]
ym, yu = 500, 360
h += [hline(240, 600, ym, BLL), conn(600, ym, 760, yu, GRL), hline(760, 940, yu, GRL)]
for x, hs in ((240, "9e6cce4"), (420, "5ec913c"), (600, "d6b044a")):
    h.append(node(x, ym, BL, 22))
    h.append(f'<p style="position:absolute;left:{x-80}px;top:{ym+30}px;width:160px;font-family:{MONO};font-size:24px;font-weight:700;text-align:center;color:#1D2330">{hs}</p>')
for x, hs in ((760, "eb05b65"), (940, "4e60a09")):
    h.append(node(x, yu, GR, 22))
    h.append(f'<p style="position:absolute;left:{x-80}px;top:{yu+30}px;width:160px;font-family:{MONO};font-size:24px;font-weight:700;text-align:center;color:#1D2330">{hs}</p>')
h.append(pill(940, yu - 66, "feature/login", "green"))
h.append(pill(560, ym + 72, "main", "main"))
h.append(pill(668, ym + 72, "HEAD", "head", ' data-build-in="fade order 1"'))
h.append(conn(905, yu + 22, 640, ym - 14, GR, ' data-build-in="fade order 2" head="end"').replace('border-width:6px', 'border-width:5px;border-style:dashed'))
h.append(f'<p data-build-in="fade order 2" style="position:absolute;left:790px;top:450px;width:200px;font-size:26px;font-weight:700;color:#1A7340">가져와요</p>')
leg = [("main", "main", "받는 쪽", "먼저 checkout으로 가 있는 브랜치"), ("feature/login", "green", "가져올 쪽", "git merge 뒤에 적는 이름")]
for i, (t, k, a, b) in enumerate(leg):
    y = 300 + i * 150
    h.append(f'<div data-build-in="fade order {i+1}" style="position:absolute;left:1140px;top:{y}px;width:640px;display:flex;flex-direction:column;gap:8px">'
             f'<p style="font-size:30px;font-weight:700;color:{BL if i == 0 else "#1A7340"}">{a}</p>'
             f'<p style="font-size:26px;color:#4A5262">{b}</p></div>')
h.append('<div style="position:absolute;left:1100px;top:290px;width:4px;height:300px;background:#E1DED6"></div>')
steps = [("1", "받을 브랜치로 이동", "git checkout main", BL), ("2", "가져올 브랜치 이름을 적어요", "git merge feature/login", GR)]
h.append(f'<div style="position:absolute;left:96px;top:690px;width:1728px;display:flex;flex-direction:row;gap:24px;border-top:2px solid {HAIR};padding-top:36px">')
for n_, t, cmd, col in steps:
    h.append(f'<div data-build-in="rise order {n_}" style="flex:1;display:flex;flex-direction:row;gap:24px;align-items:center">'
             f'<p style="width:64px;height:64px;flex:none;font-size:34px;font-weight:900;line-height:64px;text-align:center;color:#FFFFFF;background:{col};border-radius:32px">{n_}</p>'
             f'<div style="display:flex;flex-direction:column;gap:12px"><p style="font-size:28px;font-weight:700;color:#1D2330">{t}</p>'
             f'<p style="font-family:{MONO};font-size:30px;font-weight:700;color:#1D2330">{cmd}</p></div></div>')
h.append('</div>')
h.append('<p style="position:absolute;left:96px;top:900px;width:1728px;font-size:28px;font-weight:700;color:#1D2330">2강에서 본 git pull origin main도 받아 온 커밋을 이 방식으로 merge해요.</p>')
h.append('<aside>git merge 이름은 그 이름의 커밋을 지금 내가 있는 브랜치로 가져와요. 그래서 순서가 중요해요. 먼저 받을 쪽(main)으로 checkout하고, 그다음 가져올 브랜치 이름을 적어요. 반대로 feature/login에 있는 채로 git merge main을 치면 main의 커밋이 feature/login으로 들어가요. 2강에서 git pull origin main을 배울 때 merge는 3강에서 본다고 했죠. pull은 GitHub의 main을 받아 온 뒤 지금 브랜치로 merge해요.</aside></section>')
W("merge-how", "\n".join(h))

# ---------- shared pieces ----------
RED = "#A33131"
LINE_ST = {"o": "color:#1D2330", "g": "color:#1A7340;background:#DDF2E5", "b": "color:#1E3F8F;background:#DCE7FB",
           "x": "color:#9AA0AB;text-decoration:line-through"}
TERM_ST = {"$": "#F2C46D", "o": "#D8DEE9", "r": "#F28B82", "g": "#7FD18B", "h": "#9AA3B5"}


def filecard(L, top, w, h, branch, kind, fname, lines, attrs="", big=False):
    """big: 44px lines with 18px gaps and 40px top padding, for a card that fills most of the slide."""
    fs, gap, pad = (44, 18, 40) if big else (34, 12, 28)
    o = [f'<div{attrs} style="position:absolute;left:{L}px;top:{top}px;width:{w}px;height:{h}px;background:#FFFFFF;border:2px solid #E1DED6;border-radius:22px;padding:{pad}px 36px;display:flex;flex-direction:column;gap:{gap}px">']
    o.append(f'<div style="display:flex;flex-direction:row;gap:16px;align-items:center">{pill_inline(branch, kind)}'
             f'<p style="font-size:26px;font-weight:700;color:#4A5262">{fname}</p></div>')
    for text, k in lines:
        o.append(f'<p style="font-family:{MONO};font-size:{fs}px;line-height:1.4;padding:0 10px;border-radius:6px;{LINE_ST[k]}">{text}</p>')
    o.append('</div>')
    return "".join(o)


def pill_inline(text, kind):
    st = {"main": "background:#2459C9;color:#FFFFFF", "green": "background:#1F8A4C;color:#FFFFFF", "orange": "background:#B26A00;color:#FFFFFF",
          "origin": "background:#E7DEFC;color:#4A2FA8;border:2px solid #8E6FEA", "gray": "background:#E1DED6;color:#1D2330"}[kind]
    return f'<p style="font-family:{MONO};font-size:26px;font-weight:700;line-height:1.5;padding:0 14px;border-radius:8px;{st}">{text}</p>'


def tw(t, size):
    """Rough ink width of a monospace line: Latin 0.6 em, Hangul about 1 em."""
    t = t.replace("&lt;", "<").replace("&gt;", ">").replace("&#160;", " ").replace("&quot;", '"')
    return sum(size if ord(ch) > 0x2E80 else size * 0.6 for ch in t)


def term(L, top, w, lines, attrs="", size=28, build=None, ids=None):
    """build: click order the whole terminal comes in on (1 = on screen from the start). No typing, so a slide
    takes as few clicks as possible. term.last is the last order used, term.boxes[i] the (x, y, w, h) of line i for box()."""
    if build is not None and build > 1:
        attrs += f' data-build-in="fade order {build}"'
    o = [f'<div{attrs} style="position:absolute;left:{L}px;top:{top}px;width:{w}px;background:#1B2029;border-radius:20px;padding:24px 32px;display:flex;flex-direction:column;gap:6px;font-family:{MONO}">']
    cur, prev, y = (build or 1) - 1, None, top + 24
    term.boxes = []
    for k, text in lines:
        t = ("$ " + text) if k == "$" else text
        wgt = "700" if k == "$" else "400"
        at = f' id="{ids[len(term.boxes)]}"' if ids and len(term.boxes) in ids else ""
        if build is not None and build > 1:     # comes in after what is above it: the whole box on one click
            cur = build
        prev = k
        term.boxes.append((L + 32, y, tw(t, size), size * 1.35))
        y += size * 1.35 + 6
        o.append(f'<p{at} style="font-size:{size}px;font-weight:{wgt};line-height:1.35;white-space:nowrap;color:{TERM_ST[k]}">{t}</p>')
    o.append('</div>')
    term.last = cur
    return "".join(o)


def arrow(L, top):
    return f'<x-shape kind="arrow-right" style="position:absolute;left:{L}px;top:{top}px;width:72px;height:64px;background:#C3C8D2"></x-shape>'


def takeaway(text, top=900, color="#1D2330", order=None):
    o = f" order {order}" if order else ""
    return f'<p data-build-in="rise{o}" style="position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{color}">{text}</p>'


def page(i, eyebrow, title, body, aside, color=RED, bg="#F6F5F1"):
    W(i, "\n".join([sec(i, bg), head(eyebrow, title, color)] + body + [f'<aside>{aside}</aside></section>']))


# ---------- folder-switch ----------
fs = [filecard(96, 250, 780, 600, "feature/login", "green", "작업 폴더", [("hello.md", "o"), ("README.md", "o"), ("login.md", "g")], big=True),
      arrow(924, 500),
      filecard(1044, 250, 780, 600, "main", "main", "작업 폴더", [("hello.md", "o"), ("README.md", "o"), ("login.md", "x")], ' data-build-in="fade order 1"', big=True),
      '<p style="position:absolute;left:890px;top:580px;width:140px;font-family:' + MONO + ';font-size:24px;font-weight:700;text-align:center;color:#6A7180">checkout<br>main</p>',
      ring(2, 1090, 250 + 40 + 44 + 18 + 2 * 78, 230, 62, OR),
      takeaway("login.md는 사라진 게 아니에요. feature/login으로 가면 다시 보여요.", 916, order=3)]
page("folder-switch", "만들고 옮기기", "브랜치를 옮기면 폴더 파일도 바뀌어요", fs,
     "checkout은 HEAD를 옮기면서 작업 폴더 파일도 그 브랜치의 마지막 커밋 모습으로 바꿔요. main에서 ls를 쳐 보면 README.md와 hello.md만 보여요. login.md가 안 보여 당황하는 학생이 많아요. 커밋하지 않은 변경이 있으면 checkout이 막힐 수 있어요(막힐 때 파트).",
     color="#2459C9")

# ---------- switch ----------
sw = ['<div style="position:absolute;left:96px;top:250px;width:1728px;display:grid;grid-template-columns:420px 1fr 1fr;gap:12px">', '<div></div>']
for t, fg, bg in [("git checkout", "#1D2330", "#E1DED6"), ("git switch", "#FFFFFF", "#2459C9")]:
    sw.append(f'<p style="font-family:{MONO};font-size:30px;font-weight:700;text-align:center;color:{fg};background:{bg};padding:16px;border-radius:14px">{t}</p>')
for k, (what, a, b) in enumerate([("브랜치로 옮겨 가기", "git checkout 이름", "git switch 이름"), ("만들고 바로 옮겨 가기", "git checkout -b 이름", "git switch -c 이름")]):
    sw.append(f'<p data-build-in="fade order {k+1}" style="font-size:30px;font-weight:700;color:#1D2330;border-bottom:2px solid {HAIR};padding:22px 8px">{what}</p>')
    for c in (a, b):
        sw.append(f'<p data-build-in="fade order {k+1}" style="font-family:{MONO};font-size:30px;font-weight:700;text-align:center;color:#1D2330;border-bottom:2px solid {HAIR};padding:22px 16px">{c}</p>')
sw.append('</div>')
sw.append(term(96, 560, 1728, [("$", "git switch -c feature/signup-form"), ("o", "Switched to a new branch 'feature/signup-form'"),
                              ("$", "git switch main"), ("o", "Switched to branch 'main'"),
                              ("$", "git branch -d feature/signup-form"), ("o", "Deleted branch feature/signup-form (was d6b044a).")], ' data-build-in="fade order 3"'))
sw.append(takeaway("하는 일과 출력은 같아요. 이 덱은 checkout으로 보여 주고, switch로 쳐도 돼요.", 900))
page("switch", "만들고 옮기기", "브랜치만 옮기는 명령, git switch", sw,
     "git switch는 Git 2.23(2019년)에 생긴 명령이에요. checkout은 브랜치를 옮기는 일 말고 파일을 예전 모습으로 되돌리는 일도 해서 헷갈리기 쉬워요. 그래서 브랜치를 옮기는 일만 따로 떼어 switch를 만들었어요. -c는 create(만들기)의 첫 글자예요. feature/signup-form은 switch를 써 보려고 만든 연습용 이름이라 main으로 돌아와 바로 지워요. 지우는 명령 git branch -d는 17쪽에서 배워요. 내 Git이 오래돼서 switch가 없다고 나오면 git --version으로 버전을 확인해요. 팀 자료나 인터넷 글에는 두 명령이 섞여 나오니 둘 다 읽을 수 있으면 돼요.",
     color="#2459C9")

# ---------- 되돌리기 ----------
UC = "#8A5200"
rz = []
for i, (title, sub) in enumerate([("케이스 1 · 일반 커밋", "실수한 커밋 하나를 빼요"), ("케이스 2 · merge 커밋", "합친 것을 없던 일로 해요")]):
    L = 96 + i * 888
    rz.append(f'<p data-build-in="fade order {i+1}" style="position:absolute;left:{L+40}px;top:280px;width:760px;font-size:34px;font-weight:700;color:{UC}">{title}</p>')
    rz.append(f'<p data-build-in="fade order {i+1}" style="position:absolute;left:{L+40}px;top:336px;width:760px;font-size:28px;color:#4A5262">{sub}</p>')
ym, yu, o0 = 560, 450, 96
rz.append(vrule(959, 270, 430))
rz += [hline(o0 + 100, o0 + 560, ym, BLL)]
for x in (100, 300, 500):
    rz.append(node(o0 + x, ym, BL, 22))
rz.append(f'<div style="position:absolute;left:{o0+560}px;top:{ym-3}px;width:140px;height:6px;border-top:6px dashed #C3C8D2"></div>')
rz.append(f'<div style="position:absolute;left:{o0+678}px;top:{ym-22}px;width:44px;height:44px;border-radius:50%;background:#FDFCF9;border:5px dashed #C3C8D2"></div>')
rz.append(f'<p style="position:absolute;left:{o0+640}px;top:{ym+30}px;width:120px;font-family:{MONO};font-size:24px;font-weight:700;text-align:center;color:#6A7180">실수</p>')
rz.append(pill(o0 + 500, ym + 36, "main", "main"))
o1 = 984
rz += [hline(o1 + 100, o1 + 500, ym, BLL), conn(o1 + 300, ym, o1 + 400, yu, ORL), conn(o1 + 400, yu, o1 + 700, ym, ORL)]
rz.append(f'<div style="position:absolute;left:{o1+522}px;top:{ym-3}px;width:156px;height:6px;border-top:6px dashed #C3C8D2"></div>')
for x in (100, 300, 500):
    rz.append(node(o1 + x, ym, BL, 22))
rz.append(node(o1 + 400, yu, OR, 22))
rz.append(f'<div style="position:absolute;left:{o1+678}px;top:{ym-22}px;width:44px;height:44px;border-radius:50%;background:#FDFCF9;border:5px dashed #C3C8D2"></div>')
rz.append(f'<p style="position:absolute;left:{o1+640}px;top:{ym+30}px;width:120px;font-family:{MONO};font-size:24px;font-weight:700;text-align:center;color:#6A7180">merge</p>')
rz.append(pill(o1 + 500, ym + 36, "main", "main"))
rz.append(pill(o1 + 400, yu - 64, "docs/login-guide", "orange"))
rz.append(f'<div style="position:absolute;left:96px;top:760px;width:1728px;background:#1D2330;border-radius:20px;padding:24px 40px;display:flex;flex-direction:row;gap:32px;align-items:center">'
          f'<p style="font-family:{MONO};font-size:34px;font-weight:700;color:#F2C46D">git reset 옵션 HEAD~1</p>'
          f'<p style="font-size:28px;color:#D8DEE9">지금 브랜치 이름표를 한 칸 아래 커밋으로 옮겨요</p></div>')
page("r0-what", "되돌리기", "reset은 이름표를 뒤로 옮겨요", rz,
     "reset은 지금 브랜치 이름표를 예전 커밋으로 옮겨서 그 위 커밋을 기록에서 빼요. merge와 상관없이 쓰는 명령이에요. HEAD~1은 지금보다 한 칸 아래 커밋이에요. merge 커밋도 커밋 하나라서 똑같이 한 칸 뒤로 가요. 두 경우 모두 push 전에만 써요. 옵션 --soft, --mixed, --hard는 빠진 커밋의 변경을 어느 칸에 남길지 정해요.",
     color=UC)
cell = "font-size:26px;text-align:center;padding:24px 16px;border-radius:14px"
gone, keep, empty, same = ("color:#A33131;font-weight:700;background:#FBE4E2", "color:#1A7340;font-weight:700;background:#DDF2E5",
                           "color:#A33131;font-weight:700;background:#FBE4E2", "color:#4A5262;background:#FDFCF9")
rows = [("--soft", "#1D2330", [("커밋 취소", gone), ("변경이 여기 남음", keep), ("그대로", same), ("그대로", same)]),
        ("--mixed<br><span style=\"color:#6A7180\">(기본)</span>", "#1D2330", [("커밋 취소", gone), ("비움", empty), ("변경이 여기 남음", keep), ("그대로", same)]),
        ("--hard", RED, [("커밋 취소", gone), ("비움", empty), ("변경이 사라짐", "color:#FFFFFF;font-weight:700;background:#A33131"), ("그대로", same)])]
rc = ['<div style="position:absolute;left:96px;top:250px;width:1728px;display:grid;grid-template-columns:260px 1fr 1fr 1fr 1fr;gap:12px">', '<div></div>']
for t, fg, bg in [("③ 내 저장소", "#1E3F8F", "#F0F5FE"), ("② 대기실", "#1A7340", "#F1FAF4"), ("① 작업 폴더", "#3A4150", "#FDFCF9"), ("merge한 브랜치", "#8A5200", "#FBF1E1")]:
    ff = ""
    rc.append(f'<p style="{ff}font-size:28px;font-weight:700;text-align:center;color:{fg};background:{bg};padding:16px;border-radius:14px">{t}</p>')
for k, (opt, col, cells) in enumerate(rows):
    rc.append(f'<p data-build-in="fade order {k+1}" style="font-family:{MONO};font-size:30px;font-weight:700;color:{col};padding:24px 8px">{opt}</p>')
    for text, st in cells:
        rc.append(f'<p data-build-in="fade order {k+1}" style="{cell};{st}">{text}</p>')
rc.append('</div>')
rc.append(takeaway("--hard로 지운 커밋은 reflog로 찾고, 지운 merge는 브랜치로 다시 합쳐요.", 820))
page("reset-compare", EBU := "되돌리기 · 정리", "세 옵션, 무엇이 어디에 남을까?", rc,
     "2강 되돌리기 파트의 reset 옵션 표와 같은 그림에 브랜치 칸을 하나 더했어요. 마지막 칸은 merge를 되돌릴 때만 해당해요. 어떤 옵션이든 docs/login-guide 이름표는 움직이지 않아서 브랜치에서 한 작업은 잃지 않아요. 일반 커밋은 그런 브랜치가 없어서 2강에서 본 git reflog로 해시를 찾아야 해요. 커밋하지 않은 변경은 reflog에도 없으니 되찾을 수 없어요.",
     color=UC, bg="#ECEAE3")

print("pages ok")
