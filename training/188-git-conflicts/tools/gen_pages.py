# Generates the hand-drawn pages of the conflict and Pull Request deck (cover, toc, conflict, PR, error pages).
# Usage: python3 tools/gen_pages.py slides
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import spot, spot_off, box, underline, zoom, zoom_off, shake, SLAM, STAGGER, DIM  # noqa: E402
OUT = sys.argv[1]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
# The player shows the first sentence of a note in bold, so each note starts with the slide's point.
LEAD = {'toc': '오늘은 충돌을 하나 풀어 보고, Pull Request로 합친 다음, 다른 모양의 충돌을 봐요.', 'pr-github': 'Pull Request 화면에서는 제목, 합칠 방향, 설명, 바뀐 줄을 차례로 확인하고 합쳐요.', 'sc-adjacent': '바로 붙은 두 줄을 각자 고치면 다른 줄이어도 충돌이 나요.', 'sc-delete': '한쪽이 지운 파일을 다른 쪽이 고치면 modify/delete 충돌이 나요.', 'rs-delete': 'deleted by them이면 git rm으로 지우거나 git add로 남긴 뒤 커밋해요.', 'sc-addadd': '두 브랜치가 같은 이름의 새 파일을 따로 만들면 add/add 충돌이 나요.', 'sc-pull': 'pull 설정이 없으면 갈라진 상태에서 pull이 fatal로 멈춰요.', 'pull-config': 'git config --global pull.rebase false를 한 번 쳐 두면 pull이 merge로 합쳐요.', 'rs-pull': '설정한 뒤 다시 pull하면 시나리오 1과 같은 충돌 표시가 나와요.', 'sc-pr': 'PR을 올린 사이 main이 같은 줄을 바꾸면 PR 화면에 충돌이 떠요.', 'cheatsheet': '오늘 배운 명령을 충돌 풀기, 충돌 종류, GitHub 세 묶음으로 모았어요.'}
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
 '<p style="font-size:28px;font-weight:700;color:#8FB3FF;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 터미널과 Git 4강</p>',
 f'<h1{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.1;color:#F6F5F1">충돌 풀고<br>Pull Request로<br>합치기</h1>',
 '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">같은 줄을 고쳤을 때 고르는 법,<br>팀과 합치는 순서</p>']
# decorative graph on the right
y0, y1 = 560, 400
cov += [hline(1100, 1760, y0, "#5B7BC0"), conn(1260, y0, 1380, y1, "#4E9E70"), hline(1380, 1540, y1, "#4E9E70"), conn(1540, y1, 1660, y0, "#4E9E70")]
for x in (1100, 1260, 1660, 1760):
    cov.append(node(x, y0, "#8FB3FF", 24, "merge" if x == 1660 else "n"))
for x in (1380, 1540):
    cov.append(node(x, y1, "#7FD18B", 24))
cov += [pill(1540, y1 - 72, "feature/login-title", "green"), pill(1760, y0 + 44, "main", "main")]
cov += ['<aside>두 브랜치가 같은 곳을 고쳤을 때 나는 충돌을 풀고, 브랜치를 GitHub에 올려 Pull Request로 합쳐요. 3강(브랜치 만들고 합치기)에서 쓰던 hello-git 저장소로 이어서 실습해요. 그래프 보는 법은 3강과 같아요.</aside>', '</section>']
W("cover", "\n".join(cov))

# ---------- toc ----------
parts = [("Warning", "#A33131", "충돌 풀기", "3강에서 이어서, 표시 읽고 고치기", "3–10쪽"),
         ("Cloud", "#5A3BB8", "GitHub에서 함께", "push · Pull Request · pull", "11–21쪽"),
         ("Warning", "#8A5200", "충돌 시나리오", "다섯 가지 상황", "22–33쪽"),
         ("Wrench", "#1E3F8F", "막힐 때와 요약", "무엇으로 되돌릴까, 안 지워지는 브랜치", "34–36쪽")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:#1D2330;font-family:{SANS};padding:96px 128px;display:flex;flex-direction:column;gap:40px">',
     '<h2 style="font-size:64px;font-weight:700;line-height:1.15;color:#1D2330">오늘의 순서</h2>',
     f'<div{STAGGER(1, 90)} style="display:grid;grid-template-columns:repeat(2,1fr);column-gap:64px;flex:1">']
for i, (ic, c, h, sub, pg) in enumerate(parts, 1):
    t.append(f'<div style="display:flex;flex-direction:row;gap:28px;align-items:flex-start;border-top:2px solid {HAIR};padding:36px 0 0 0">'
             f'<p style="width:64px;flex:none;font-size:72px;font-weight:900;line-height:1.2;margin-top:-14px;color:{c}">{i}</p>'
             f'<div style="display:flex;flex-direction:column;gap:14px"><h3 style="font-size:44px;font-weight:700;line-height:1.2;color:#1D2330">{h}</h3>'
             f'<p style="font-size:30px;line-height:1.4;color:#4A5262">{sub}</p><p style="font-size:26px;color:#9AA0AB">{pg}</p></div></div>')
t += ['</div>', '<p style="font-size:26px;color:#4A5262">마지막 36쪽은 한 장 요약이에요.</p>',
      '<aside>1부와 2부는 3강의 커밋 그래프가 이어서 자라는 이야기예요. 3부는 충돌이 나는 다른 상황을 따로 모았어요. 시나리오 2, 3, 4는 README 실습 3에서 새 연습 폴더를 만들어 해 보고, 5와 6은 보기만 해요.</aside>', '</section>']
W("toc", "\n".join(t))

# ---------- conflict-read ----------
c = [sec("conflict-read", "#ECEAE3"), head("충돌 풀기", "충돌 표시 읽는 법", "#A33131")]
lines = [("<<<<<<< HEAD", "#F28B82"), ("# 로그인 페이지", "#8FB3FF"), ("=======", "#F28B82"), ("# 로그인하기", "#7FD18B"), (">>>>>>> feature/login-title", "#F28B82"), ("아이디", "#D8DEE9"), ("비밀번호", "#D8DEE9")]
c.append(f'<div style="position:absolute;left:96px;top:260px;width:760px;height:600px;background:#1B2029;border-radius:24px"></div>')
c.append(f'<p style="position:absolute;left:136px;top:290px;width:600px;font-size:24px;color:#9AA3B5">login.md</p>')
for i, (tx, col) in enumerate(lines):
    c.append(f'<p style="position:absolute;left:136px;top:{350 + i*64}px;width:680px;font-family:{MONO};font-size:36px;font-weight:700;line-height:1.4;color:{col}">{tx}</p>')
notes = [(0, 1, "#2459C9", "지금 내 브랜치(main) 내용"), (3, 4, "#1F8A4C", "합치려는 브랜치(feature/login-title) 내용")]
for k, (a, b, col, txt) in enumerate(notes):
    y1, y2 = 350 + a*64, 350 + b*64 + 50
    c.append(f'<div data-build-in="fade order {k+1}" style="position:absolute;left:880px;top:{y1}px;width:10px;height:{y2-y1}px;background:{col};border-radius:5px"></div>')
    c.append(f'<p data-build-in="fade order {k+1}" style="position:absolute;left:912px;top:{(y1+y2)//2 - 20}px;width:420px;font-size:28px;font-weight:700;color:{col}">{txt}</p>')
c.append(f'<div data-build-in="rise order 3" style="position:absolute;left:1360px;top:260px;width:464px;height:600px;border-left:2px solid #C9C5BA;padding:8px 0 8px 40px;display:flex;flex-direction:column;gap:22px">'
         f'<h3 style="font-size:32px;font-weight:700;color:#1D2330">푸는 순서</h3>'
         f'<p style="font-size:26px;line-height:1.4;color:#1D2330"><span style="color:#A33131">1</span> 남길 내용으로 고치기<br><span style="color:#6A7180">둘 다 남겨도 돼요</span></p>'
         f'<p style="font-size:26px;line-height:1.4;color:#1D2330"><span style="color:#A33131">2</span> 표시 세 줄 지우고 저장</p>'
         f'<p style="font-family:{MONO};font-size:26px;line-height:1.4;color:#1D2330"><span style="color:#A33131;font-family:{SANS}">3</span> git add login.md</p>'
         f'<p style="font-family:{MONO};font-size:26px;line-height:1.4;color:#1D2330"><span style="color:#A33131;font-family:{SANS}">4</span> git commit -m "..."</p></div>')
c.append('<p style="position:absolute;left:96px;top:900px;width:1728px;font-size:26px;font-weight:700;color:#A33131">&lt;&lt;&lt;&lt;&lt;&lt;&lt;, =======, &gt;&gt;&gt;&gt;&gt;&gt;&gt; 줄이 남은 채로 커밋하지 않아요.</p>')
c.append('<aside>HEAD는 지금 서 있는 브랜치예요. 위쪽이 내 것, 아래쪽이 가져오려는 것이에요. VS Code로 열면 Accept Current Change(내 것), Accept Incoming Change(가져온 것), Accept Both Changes(둘 다) 버튼이 떠서 클릭으로 골라도 돼요. 고른 뒤에도 저장하고 add, commit 하는 건 똑같아요.</aside></section>')
W("conflict-read", "\n".join(c))

# ---------- pr-flow ----------
f = [sec("pr-flow"), head("GitHub에서 함께", "팀에서는 이 순서로 일해요", "#6B47D6")]
steps = [("Link", "git checkout<br>-b feature/<br>login-button", "브랜치 만들기", "#2459C9", "#F0F5FE", "#5B8DEF"),
         ("Code", "add, commit", "작업하고 커밋", "#2459C9", "#F0F5FE", "#5B8DEF"),
         ("Cloud", "git push origin<br>feature/<br>login-button", "브랜치 올리기", "#2459C9", "#F0F5FE", "#5B8DEF"),
         ("Chat", "Pull Request", "합쳐 달라고 요청", "#5A3BB8", "#F6F2FE", "#9A7BF0"),
         ("Users", "리뷰 → Merge", "확인하고 합치기", "#5A3BB8", "#F6F2FE", "#9A7BF0"),
         ("Home", "git checkout main<br>git fetch origin<br>git pull origin main", "내 main 맞추기", "#2459C9", "#F0F5FE", "#5B8DEF")]
f.append('<div style="position:absolute;left:126px;top:425px;width:1668px;height:6px;background:#C9C5BA;border-radius:3px"></div>')
for i, (ic, cmd, lab, col, bg, bd) in enumerate(steps):
    L = 96 + i * 292
    f.append(f'<p data-build-in="rise order {(1, 1, 1, 2, 2, 3)[i]}"{DIM("flow")} style="position:absolute;left:{L}px;top:398px;width:60px;height:60px;font-size:32px;font-weight:900;line-height:60px;text-align:center;color:#FFFFFF;background:{col};border-radius:30px">{i+1}</p>')
    f.append(f'<div data-build-in="rise order {(1, 1, 1, 2, 2, 3)[i]}"{DIM("flow")} style="position:absolute;left:{L}px;top:500px;width:260px;display:flex;flex-direction:column;gap:16px">'
             f'<p style="font-size:32px;font-weight:700;line-height:1.3;color:#1D2330">{lab}</p>'
             f'<p style="font-family:{MONO};font-size:24px;line-height:1.45;font-weight:700;color:{col}">{cmd}</p></div>')
for L, w_, col, name in ((96, 844, "#5B8DEF", "내 컴퓨터"), (972, 552, "#9A7BF0", "GitHub 웹사이트"), (1556, 268, "#5B8DEF", "내 컴퓨터")):
    f.append(f'<div style="position:absolute;left:{L}px;top:316px;width:{w_}px;height:4px;background:{col};border-radius:2px"></div>')
    f.append(f'<p style="position:absolute;left:{L}px;top:264px;width:{w_}px;font-size:28px;font-weight:700;color:{"#5A3BB8" if "GitHub" in name else "#1E3F8F"}">{name}</p>')
f.append('<p style="position:absolute;left:96px;top:900px;width:1728px;font-size:32px;font-weight:700;color:#1D2330">main에는 직접 push하지 않아요. 6번을 마치면 다음 브랜치는 1번부터 다시 시작해요.</p>')
f.append('<aside>Pull Request(PR)는 "내 브랜치를 main에 합쳐 주세요"라는 요청서예요. 팀원이 바뀐 코드를 보고 의견을 남긴 뒤 합쳐요. 혼자 하는 프로젝트에서도 PR로 합치면 무엇을 언제 바꿨는지 기록이 깔끔하게 남아요.</aside></section>')
W("pr-flow", "\n".join(f))

# ---------- pr-github ----------
g = [sec("pr-github"), head("GitHub에서 함께", "Pull Request 화면에서 할 일", "#6B47D6")]
g.append('<div style="position:absolute;left:96px;top:260px;width:1100px;height:602px;background:#FFFFFF;border:2px solid #D0D7DE;border-radius:20px"></div>')
g.append(f'<p id="pr-title" style="position:absolute;left:136px;top:296px;width:1020px;font-size:36px;font-weight:700;color:#1D2330">feat: 로그인 버튼 추가 <span style="color:#6A7180">#1</span></p>')
g.append(f'<div id="pr-base" style="position:absolute;left:136px;top:366px;width:1020px;display:flex;flex-direction:row;gap:12px;align-items:center">'
         f'<p style="font-size:24px;font-weight:700;color:#FFFFFF;background:#1F8A4C;padding:4px 16px;border-radius:20px">Open</p>'
         f'<p style="font-family:{MONO};font-size:24px;color:#1D2330;background:#DCE7FB;padding:4px 12px;border-radius:8px">main</p>'
         f'<p style="font-size:26px;color:#6A7180">←</p>'
         f'<p style="font-family:{MONO};font-size:24px;color:#1D2330;background:#FBEBD3;padding:4px 12px;border-radius:8px">feature/login-button</p></div>')
g.append('<div id="pr-desc" style="position:absolute;left:136px;top:440px;width:1020px;height:150px;background:#F6F8FA;border:2px solid #D0D7DE;border-radius:12px;padding:20px 24px;display:flex;flex-direction:column;gap:8px">'
         '<p style="font-size:24px;font-weight:700;color:#1D2330">설명</p><p style="font-size:24px;color:#4A5262">login.md에 로그인 버튼 줄을 넣었어요.</p></div>')
g.append(f'<div id="pr-files" style="position:absolute;left:136px;top:614px;width:1020px;height:120px;background:#F6F8FA;border:2px solid #D0D7DE;border-radius:12px;padding:20px 24px;display:flex;flex-direction:column;gap:8px">'
         f'<p style="font-size:24px;font-weight:700;color:#1D2330">Files changed</p><p style="font-family:{MONO};font-size:24px;color:#1A7340">+ 로그인 버튼</p></div>')
g.append('<div id="pr-btns" style="position:absolute;left:136px;top:762px;width:1020px;display:flex;flex-direction:row;gap:16px;align-items:center">'
         '<p style="font-size:26px;font-weight:700;color:#FFFFFF;background:#1F8A4C;padding:12px 24px;border-radius:10px">Merge pull request</p>'
         '<p style="font-size:26px;color:#6A7180">→</p>'
         '<p style="font-size:26px;font-weight:700;color:#FFFFFF;background:#1F8A4C;padding:12px 24px;border-radius:10px">Confirm merge</p>'
         '<p style="font-size:26px;color:#6A7180">→</p>'
         '<p style="font-size:26px;font-weight:700;color:#1D2330;background:#F6F8FA;border:2px solid #D0D7DE;padding:10px 22px;border-radius:10px">Delete branch</p></div>')
anns = [(296, "제목: 커밋 메시지처럼 타입: 요약"), (366, "어디로 ← 무엇을 합치는지"), (440, "무엇을 왜 바꿨는지"), (614, "바뀐 줄 확인, 댓글로 리뷰"), (762, "차례로 눌러 합치고, 브랜치 삭제")]
for i, (y, txt) in enumerate(anns):
    g.append(f'<div data-build-in="fade order {i+1}" style="position:absolute;left:1236px;top:{y}px;width:588px;display:flex;flex-direction:row;gap:14px;align-items:center">'
             f'<p style="width:44px;height:44px;flex:none;font-size:26px;font-weight:900;line-height:44px;text-align:center;color:#FFFFFF;background:#6B47D6;border-radius:22px">{i+1}</p>'
             f'<p style="font-size:26px;font-weight:700;color:#1D2330">{txt}</p></div>')
g += [spot(k + 1, target=t, pad=10, r=12, dim=0.5) for k, t in enumerate(["pr-title", "pr-base", "pr-desc", "pr-files", "pr-btns"])] + [spot_off(6)]
g.append('<p style="position:absolute;left:96px;top:904px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:#1D2330">이 화면은 Compare &amp; pull request를 누르고, 제목을 확인한 뒤 Create pull request를 누르면 나와요.</p>')
g.append('<aside>push 하면 GitHub 저장소 화면 위쪽에 Compare &amp; pull request 버튼이 떠요. 누르고 제목을 확인한 뒤 Create pull request를 누르면 이 화면이 나와요. 화면 모양은 GitHub 업데이트에 따라 조금 다를 수 있어요. Merge pull request를 누르면 Confirm merge 버튼이 나와요. Confirm merge까지 눌러야 GitHub 안에서 merge 커밋이 생기고, 내 컴퓨터에는 다음 장처럼 pull로 받아요.</aside></section>')
W("pr-github", "\n".join(g))

# ---------- strategy ----------
s = [sec("strategy"), head("GitHub에서 함께 · 브랜치 전략", "우리는 GitHub Flow로 일해요", "#6B47D6")]
ym, yu = 500, 370
s.append(hline(160, 1760, ym, BLL))
br = [(300, 560, "feature/login", "green", GR, GRL), (720, 980, "fix/12-login-error", "orange", OR, ORL), (1140, 1440, "docs/login-guide", "green", GR, GRL)]
for k, (a, b, name, kind, col, light) in enumerate(br):
    s += [conn(a, ym, a + 90, yu, light), hline(a + 90, b - 90, yu, light), conn(b - 90, yu, b, ym, light)]
    s += [node(a + 90, yu, col, 18), node(b - 90, yu, col, 18), node(b, ym, BL, 20, "merge")]
    s.append(pill((a + b) // 2, yu - 62, name, kind))
for x in (160, 300, 720, 1140, 1760):
    s.append(node(x, ym, BL, 20))
s.append(pill(1760, ym + 36, "main", "main"))
rules = [("main은 늘 동작하는 상태.<br>직접 커밋하지 않아요", "Lock"), ("일 하나 = 브랜치 하나.<br>이름은 타입/하는 일", "Link"),
         ("작게 자주 Pull Request", "Chat"), ("merge 뒤 브랜치는 지워요", "CheckCircle")]
s.append(f'<div style="position:absolute;left:96px;top:640px;width:1728px;display:flex;flex-direction:row;gap:48px;border-top:2px solid {HAIR};padding-top:32px">')
for i, (txt, ic) in enumerate(rules):
    s.append(f'<div style="flex:1;display:flex;flex-direction:row;gap:16px">'
             f'<p style="font-size:30px;font-weight:900;line-height:1.4;color:#5A3BB8">{i+1}</p>'
             f'<p style="font-size:30px;font-weight:700;line-height:1.4;color:#1D2330">{txt}</p></div>')
s.append('</div>')
s.append('<p style="position:absolute;left:96px;top:916px;width:1728px;font-size:26px;color:#4A5262">Git Flow(develop, release 브랜치를 따로 두는 방식)는 배포 일정이 복잡한 회사에서 써요. 처음엔 GitHub Flow면 충분해요.</p>')
s.append('<aside>GitHub Flow는 main 하나와 짧게 쓰고 지우는 작업 브랜치로만 일하는 방식이에요. 갈래가 길어질수록 main과 멀어져 충돌이 커지니, 하루 이틀 안에 합칠 수 있는 크기로 나눠요. GitHub 저장소 설정에서 main 브랜치 보호(Branch protection)를 켜면 main에 직접 push를 막고 PR로만 합치게 할 수 있어요.</aside></section>')
W("strategy", "\n".join(s))

# ---------- errors ----------
# (x, y, w, h) of each error block for the pen box, measured in the built HTML. Change the error text, measure again.
ERR_BOX = {("err-unmerged", 0): (154, 363, 1612, 174)}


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

errpage("err-unmerged", "막힐 때 · 브랜치 지우기", "브랜치가 안 지워져요",
        [("Lock", "아직 합치지 않은 커밋이 있음", "$ git branch -d feature/login<br>error: the branch 'feature/login' is not fully merged<br>hint: If you are sure you want to delete it, run 'git branch -D feature/login'",
          "지우면 그 커밋을 잃을 수 있어서 Git이 멈췄어요", ["git checkout main", "git merge feature/login", "git branch -d feature/login"])],
        "-d는 합치지 않은 커밋이 있으면 지우지 않고 멈춰요. 이 안내를 끄는 법을 알려 주는 hint 줄은 뺐어요. git 버전이 낮으면 hint: 없이 나와요. 먼저 main에 합친 뒤 지워요. 합치지 않고 버리는 방법은 9강에서 다뤄요. GitHub에서 PR을 merge했는데도 이 에러가 나면, 먼저 git checkout main 후 git pull origin main으로 내 main을 최신으로 맞추고 다시 지워 봐요.")

# ---------- cheatsheet ----------
ch = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:#1D2330;font-family:{SANS};padding:112px 128px;display:flex;flex-direction:column;gap:40px">',
      '<h2 style="font-size:64px;font-weight:700;line-height:1.15;color:#1D2330">한 장 요약</h2>', '<div style="display:flex;flex-direction:row;gap:24px;flex:1">']
cards = [("충돌 풀기", "#A33131", "#FFFFFF", "#1D2330", "파일에서 고르기<br>표시 세 줄 지우기<br>git add 파일<br>git commit -m &quot;...&quot;<br><br>막히면<br>git merge --abort"),
         ("충돌 종류", "#8A5200", "#FFFFFF", "#1D2330", "content<br>같은 줄, 옆 줄<br><br>modify/delete<br>git rm 또는 git add<br><br>add/add<br>같은 이름 새 파일"),
         ("GitHub과 함께", "#F6F5F1", "#1D2330", "#F2C46D", "git push origin 이름<br>→ Pull Request<br>→ Merge<br>git checkout main<br>git fetch origin<br>git pull origin main")]
for k, (h, hc, bg, tc, body) in enumerate(cards):
    hc, tc = ("#5A3BB8", "#1D2330") if bg == "#1D2330" else (hc, tc)
    bd = "" if k == 0 else f"border-left:2px solid {HAIR};"
    ch.append(f'<div style="flex:1;display:flex;flex-direction:column;gap:16px;{bd}padding:8px 28px">'
              f'<h3 style="font-size:36px;font-weight:700;color:{hc}">{h}</h3>'
              f'<p style="font-family:{MONO};font-size:28px;line-height:1.8;color:{tc}">{body}</p></div>')
ch += ['</div>', f'<p style="font-size:28px;font-weight:700;color:#1D2330">pull 설정은 처음 한 번: <span style="color:#5A3BB8">git config --global pull.rebase false</span> · main에는 직접 커밋하지 않기</p>',
       '<aside>수업 끝에 이 장을 띄워 두고, 충돌 메시지를 하나씩 읽어 주며 무엇부터 할지 학생이 직접 말해 보게 해요. 다음 강의에서는 합치기 전에 무엇이 바뀌는지 git diff로 미리 봐요.</aside>', '</section>']
W("cheatsheet", "\n".join(ch))

# ---------- shared pieces for the conflict pages ----------
RED = "#A33131"
LINE_ST = {"o": "color:#1D2330", "g": "color:#1A7340;background:#DDF2E5", "b": "color:#1E3F8F;background:#DCE7FB",
           "x": "color:#9AA0AB;text-decoration:line-through"}
TERM_ST = {"$": "#F2C46D", "o": "#D8DEE9", "r": "#F28B82", "g": "#7FD18B", "h": "#9AA3B5"}
MARK_ST = {"m": "#F28B82", "b": "#8FB3FF", "g": "#7FD18B", "o": "#D8DEE9"}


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


def errbox(order, i):
    """Red pen box around terminal line i of the last term()."""
    x, y, w, h = term.boxes[i]
    return box(order, round(x - 10), round(y - 2), round(w + 20), round(h + 4), RED)


def markers(L, top, w, h, fname, lines, size=34):
    o = [f'<div style="position:absolute;left:{L}px;top:{top}px;width:{w}px;height:{h}px;background:#1B2029;border-radius:22px;padding:28px 36px;display:flex;flex-direction:column;gap:6px">']
    o.append(f'<p style="font-size:24px;color:#9AA3B5">{fname}</p>')
    for text, k in lines:
        o.append(f'<p style="font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.4;white-space:nowrap;color:{MARK_ST[k]}">{text}</p>')
    o.append('</div>')
    return "".join(o)


def arrow(L, top):
    return f'<x-shape kind="arrow-right" style="position:absolute;left:{L}px;top:{top}px;width:72px;height:64px;background:#C3C8D2"></x-shape>'


def takeaway(text, top=900, color="#1D2330", order=None):
    o = f" order {order}" if order else ""
    return f'<p data-build-in="rise{o}" style="position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{color}">{text}</p>'


def hint(text, top):
    """Small line under the takeaway: where to try the page, or that it is only for reading."""
    return f'<p style="position:absolute;left:96px;top:{top}px;width:1728px;font-size:26px;line-height:1.4;color:#4A5262">{text}</p>'


def page(i, eyebrow, title, body, aside, color=RED, bg="#F6F5F1"):
    W(i, "\n".join([sec(i, bg), head(eyebrow, title, color)] + body + [f'<aside>{aside}</aside></section>']))


def scen(i, eyebrow, title, left, right, lines, take, aside, err=1, jolt=None, more=None):
    """Two file cards and the terminal, then the error line gets a red box, then the takeaway.
    jolt: index of a failing line that shakes on the first click (shake: once a deck).
    more: small line under the takeaway, on screen from the start."""
    t = term(96, 610, 1728, lines, build=1, ids={jolt: f"{i}-jolt"} if jolt is not None else None)
    n = term.last + 1
    body = [filecard(96, 250, 840, 320, *left), filecard(984, 250, 840, 320, *right), t]
    if jolt is not None:
        body.append(shake(n, f"{i}-jolt"))
        n += 1
    body += [errbox(n, err), takeaway(take, order=n + 1)]
    if more:
        body.append(hint(more, 966))
    page(i, eyebrow, title, body, aside)


# ---------- conflict-when ----------
cases = [("CheckCircle", "#1A7340", "#F1FAF4", "#4DB57A", "다른 파일을 고침", "알아서 합쳐요"),
         ("CheckCircle", "#1A7340", "#F1FAF4", "#4DB57A", "같은 파일, 멀리 떨어진 줄", "알아서 합쳐요"),
         ("Warning", RED, "#FBE4E2", "#E07A7A", "같은 줄, 바로 옆 줄", "충돌: 사람이 골라요"),
         ("Warning", RED, "#FBE4E2", "#E07A7A", "한쪽은 지우고, 한쪽은 고침", "충돌: 사람이 골라요")]
cw = [vrule(959, 280, 560)]
for g, (ic, col, head_) in enumerate([("CheckCircle", "#1A7340", "Git이 알아서 합쳐요"), ("Warning", RED, "충돌: 사람이 골라요")]):
    L = 96 + g * 912
    cw.append(f'<div data-build-in="rise order {g+1}" style="position:absolute;left:{L}px;top:290px;width:816px;display:flex;flex-direction:row;gap:18px;align-items:center">'
              f'<x-icon name="{ic}" style="width:56px;height:56px;color:{col}"></x-icon><p style="font-size:40px;font-weight:700;color:{col}">{head_}</p></div>')
    for j in range(2):
        k = 2 * g + j
        cw.append(f'<p data-build-in="rise order {g+1}" style="position:absolute;left:{L}px;top:{430 + j*180}px;width:816px;font-size:44px;font-weight:700;line-height:1.3;color:#1D2330;'
                  f'border-top:2px solid {HAIR};padding-top:40px">{cases[k][4]}</p>')
cw.append(takeaway("충돌은 Git이 고를 수 없는 곳만 사람에게 물어보는 거예요.", 916, order=3))
page("conflict-when", "충돌 풀기", "충돌은 언제 나요?", cw,
     "양쪽 브랜치가 같은 곳을 다르게 고쳤을 때만 충돌이 나요. 다른 파일이나 멀리 떨어진 줄은 Git이 알아서 합쳐요. 바로 옆 줄도 한 덩어리로 봐서 충돌이 나요(시나리오 2). 충돌은 고장이 아니에요.")

# ---------- abort ----------
ab = [term(96, 250, 1728, [("$", "git merge --abort"), ("$", "git status"), ("o", "On branch main"), ("g", "nothing to commit, working tree clean"),
                           ("$", "git merge feature/login-title"), ("r", "CONFLICT (content): Merge conflict in login.md"),
                           ("o", "Automatic merge failed; fix conflicts and then commit the result.")], size=34, build=1)]
ab += [errbox(term.last + 1, 3).replace(RED, GR), takeaway("merge --abort는 합치기 전 모습으로 돌려놔요. 다시 합치면 같은 충돌이 나와요.", 916, order=term.last + 2)]
page("abort", "충돌 풀기", "헷갈리면 merge 전으로 돌아가요", ab,
     "충돌을 풀다 꼬였거나 지금 풀 시간이 없으면 git merge --abort를 쳐요. 출력은 없고, git status가 깨끗해져요. pull 하다 난 충돌도 똑같이 git merge --abort로 돌아가요. 화면은 앞에서 멈춘 feature/login-title 충돌을 그만둔 모습이에요. 다음 장에서 풀 수 있게 다시 합쳐서 같은 충돌을 냈어요. 출력 중 Auto-merging 줄은 뺐어요.")

# ---------- 시나리오 2: 바로 옆 줄 ----------
EBS = "충돌 시나리오"
scen("sc-adjacent", EBS + " 2 · 바로 옆 줄", "다른 줄인데도 충돌이 나요",
     ("main", "main", "login.md", [("아이디", "o"), ("비밀번호 (8자 이상)", "b")]),
     ("feature/login-email", "green", "login.md", [("이메일", "g"), ("비밀번호", "o")]),
     [("$", "git merge feature/login-email"), ("r", "CONFLICT (content): Merge conflict in login.md"), ("o", "Automatic merge failed; fix conflicts and then commit the result.")],
     "붙어 있는 줄을 각자 고치면 Git은 한 덩어리로 봐요.",
     "main은 둘째 줄에 (8자 이상) 안내를 붙였고, feature/login-email은 첫째 줄 아이디를 이메일로 바꿨어요. 서로 다른 줄이지만 바로 붙어 있어서 Git이 어떻게 섞을지 정하지 못해요. 출력 중 Auto-merging 줄은 뺐어요. 시나리오 2, 3, 4(22–27쪽)는 README 실습 3에 준비부터 해결까지 명령이 있어요. hello-git에는 feature/login-email이 없어서, 화면의 merge만 치면 not something we can merge가 나와요.",
     more="시나리오 2, 3, 4는 README 실습 3에서 새 연습 폴더를 만들어 직접 해 봐요.")
page("rs-adjacent", EBS + " 2 · 바로 옆 줄", "둘 다 남기면 돼요", [
    markers(96, 250, 800, 440, "login.md (충돌 표시)", [("&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD", "m"), ("아이디", "b"), ("비밀번호 (8자 이상)", "b"), ("=======", "m"),
                                                    ("이메일", "g"), ("비밀번호", "g"), ("&gt;&gt;&gt;&gt;&gt;&gt;&gt; feature/login-email", "m")], size=32),
    arrow(920, 440),
    filecard(1016, 250, 808, 440, "main", "main", "고친 login.md", [("이메일", "g"), ("비밀번호 (8자 이상)", "b")], ' data-build-in="fade order 1"'),
    term(96, 714, 1728, [("$", "git add login.md"), ("$", 'git commit -m "fix: 로그인 입력 충돌 해결"'), ("o", "[main a7c76b5] fix: 로그인 입력 충돌 해결")], build=2),
    takeaway("양쪽에서 바뀐 줄을 하나씩 가져와 합치고, 표시 세 줄은 지워요.", 920, order=3)],
    "위 덩어리는 main의 두 줄, 아래 덩어리는 feature/login-email의 두 줄이에요. 둘 다 살리려면 바뀐 줄만 골라 이메일, 비밀번호 (8자 이상)으로 만들어요. 고친 뒤 add, commit은 시나리오 1과 같아요.")

# ---------- 시나리오 3: 지움 vs 고침 ----------
scen("sc-delete", EBS + " 3 · 지움 vs 고침", "한쪽은 파일을 지우고, 한쪽은 고쳤어요",
     ("main", "main", "old-login.md", [("임시 로그인 화면", "o"), ("아이디", "b")]),
     ("chore/remove-old-login", "orange", "old-login.md", [("파일 삭제", "x")]),
     [("$", "git merge chore/remove-old-login"), ("r", "CONFLICT (modify/delete): old-login.md deleted in chore/remove-old-login and modified in HEAD."),
      ("o", "Automatic merge failed; fix conflicts and then commit the result.")],
     "파일 안에 충돌 표시가 없어요. 지울지 남길지만 정하면 돼요.",
     "main은 old-login.md에 아이디 한 줄을 더했고, chore/remove-old-login은 old-login.md를 지웠어요(git rm). CONFLICT 줄 끝의 Version HEAD of old-login.md left in tree.는 화면 폭 때문에 뺐어요. main 쪽 old-login.md가 폴더에 남아 있다는 뜻이에요.")
choice = lambda L, ic, col, bg, bd, h, cmd, out, k: (
    f'<div data-build-in="rise order {k}" style="position:absolute;left:{L}px;top:520px;width:840px;height:300px;border-top:4px solid {bd};padding:32px 0;display:flex;flex-direction:column;gap:16px">'
    f'<div style="display:flex;flex-direction:row;gap:16px;align-items:center"><x-icon name="{ic}" style="width:44px;height:44px;color:{col}"></x-icon><p style="font-size:34px;font-weight:700;color:{col}">{h}</p></div>'
    f'<p style="font-family:{MONO};font-size:32px;font-weight:700;color:#1D2330">{cmd}</p>'
    f'<p style="font-family:{MONO};font-size:32px;font-weight:700;color:#1D2330">{out}</p></div>')
page("rs-delete", EBS + " 3 · 지움 vs 고침", "지울지 남길지 골라요", [
    term(96, 250, 1728, [("$", "git status"), ("o", "Unmerged paths:"), ("h", '  (use "git add/rm &lt;file&gt;..." as appropriate to mark resolution)'),
                         ("r", "&#160;&#160;&#160;&#160;deleted by them: old-login.md")]),
    underline(1, 128 + round(4 * 16.8), 128 + round(19 * 16.8), round(term.boxes[3][1] + term.boxes[3][3] + 2), OR),
    choice(96, "Warning", RED, "#FBE4E2", "#E07A7A", "지우기로 하면", "git rm old-login.md", 'git commit -m "..."', 2),
    choice(984, "CheckCircle", "#1A7340", "#F1FAF4", "#4DB57A", "남기기로 하면", "git add old-login.md", 'git commit -m "..."', 3),
    takeaway("deleted by them은 합치려는 브랜치(them)가 지웠다는 뜻이에요.", 880, order=4)],
    "git status 앞뒤 안내 줄은 뺐어요. 이번 실습에서는 git rm old-login.md로 지우기를 골랐고 출력은 rm 'old-login.md'였어요. 이어서 git commit -m \"chore: 옛 로그인 화면 삭제 반영\"을 하면 [main 7e68b90] chore: 옛 로그인 화면 삭제 반영이 나와요. 내가 지운 쪽이면 deleted by us로 보여요.")

# ---------- 시나리오 4: 같은 이름 새 파일 ----------
scen("sc-addadd", EBS + " 4 · 같은 이름 새 파일", "둘 다 signup.md를 새로 만들었어요",
     ("main", "main", "signup.md (새 파일)", [("- 전화번호", "b")]),
     ("feature/signup", "green", "signup.md (새 파일)", [("- 이메일", "g")]),
     [("$", "git merge feature/signup"), ("r", "CONFLICT (add/add): Merge conflict in signup.md"), ("o", "Automatic merge failed; fix conflicts and then commit the result.")],
     "처음부터 내용이 달라서, 파일 전체가 충돌 표시로 묶여요.",
     "두 사람이 회원가입 항목 파일을 같은 이름으로 따로 만든 상황이에요. git status에는 both added: signup.md로 나와요. 출력 중 Auto-merging 줄은 뺐어요.")
page("rs-addadd", EBS + " 4 · 같은 이름 새 파일", "목록이면 둘 다 살려요", [
    markers(96, 250, 800, 340, "signup.md (충돌 표시)", [("&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD", "m"), ("- 전화번호", "b"), ("=======", "m"), ("- 이메일", "g"),
                                                    ("&gt;&gt;&gt;&gt;&gt;&gt;&gt; feature/signup", "m")]),
    arrow(920, 390),
    filecard(1016, 250, 808, 340, "main", "main", "고친 signup.md", [("- 이메일", "g"), ("- 전화번호", "b")], ' data-build-in="fade order 1"'),
    term(96, 640, 1728, [("$", "git add signup.md"), ("$", 'git commit -m "fix: 회원가입 항목 합치기"'), ("o", "[main 23d0c5f] fix: 회원가입 항목 합치기")], build=2),
    takeaway("푸는 방법은 시나리오 1과 같아요. 고르고, 표시 지우고, add, commit.", 880, order=3)],
    "회원가입 항목처럼 둘 다 필요한 내용이면 두 줄을 모두 남겨요. 한쪽만 맞는 내용이면 그쪽만 남겨요.")

# ---------- 시나리오 5: pull 할 때 ----------
EBP = EBS + " 5 · pull 할 때"
scen("sc-pull", EBP, "팀원이 먼저 같은 줄을 push했어요",
     ("origin/main", "origin", "GitHub의 login.md (팀원)", [("# Login", "g"), ("아이디", "o")]),
     ("main", "main", "내 login.md", [("# 로그인하기", "b"), ("아이디", "o")]),
     [("$", "git push origin main"), ("r", " ! [rejected]        main -&gt; main (fetch first)"),
      ("$", "git pull origin main"), ("r", "fatal: Need to specify how to reconcile divergent branches.")],
     "갈라진 상태에서 pull하면 어떻게 합칠지 정해 달라며 멈춰요.",
     "push가 거절돼서 pull했더니 fatal로 멈췄어요. 내 main과 GitHub main에 서로 모르는 커밋이 하나씩 있어서예요. 출력 중 error, hint 줄과 From 줄은 뺐어요. git 2.33.1부터 이렇게 멈춰요. 시나리오 5와 6(28–32쪽)은 보기만 하는 장이에요. 팀원이 GitHub에 먼저 올려야 나는 충돌이라 터미널과 Git 7강에서 팀 레포로 해 봐요. 다음 장의 설정만 지금 한 번 쳐 둬요.", err=3, jolt=1,
     more="시나리오 5와 6은 보기만 해요. 터미널과 Git 7강에서 팀원과 직접 해 봐요.")
page("pull-config", EBP, "처음 한 번만 설정해요", [
    f'<div style="position:absolute;left:96px;top:250px;width:1728px;height:180px;background:#1D2330;border-radius:24px;display:flex;flex-direction:row;align-items:center;padding:0 48px">'
    f'<p style="font-family:{MONO};font-size:48px;font-weight:700;color:#F2C46D">git config --global pull.rebase false</p></div>',
    f'<div{STAGGER(1, 160)} style="position:absolute;left:96px;top:520px;width:1728px;height:300px;display:flex;flex-direction:row;gap:24px;align-items:center">'
    + "".join(f'<div style="flex:1;display:flex;flex-direction:column;gap:16px;padding:0 0 0 {0 if k == 0 else 40}px;justify-content:center">'
              f'<p style="font-family:{MONO};font-size:64px;font-weight:700;color:{c}">{a}</p><p style="font-size:32px;color:#4A5262">{b}</p></div>'
              for k, (a, b, c) in enumerate([("git pull", "pull은 두 단계예요", "#1D2330"), ("= fetch", "GitHub 커밋을 받아 오고", "#6B47D6"),
                                              ("+ merge", "내 main과 합쳐요", "#2459C9")]))
    + '</div>',
    underline(2, 144 + round(20 * 28.8), 144 + round(37 * 28.8), 380, OR),
    takeaway("pull.rebase false는 pull할 때 merge로 합치라는 뜻이에요. 설정한 뒤 다시 pull해요.", 916, order=3)],
    "출력은 없어요. --global이라 내 컴퓨터의 모든 저장소에 한 번에 적용돼요. rebase는 9강에서 다른 합치는 방법과 비교해 봐요. 2강의 처음 설정(user.name, user.email)과 같이 해 두면 좋아요.")
page("rs-pull", EBP, "다시 pull하면 익숙한 충돌이에요", [
    term(96, 250, 860, [("$", "git pull origin main"), ("r", "CONFLICT (content): Merge conflict in login.md")], size=26),
    markers(96, 400, 860, 320, "login.md (충돌 표시)", [("&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD", "m"), ("# 로그인하기", "b"), ("=======", "m"), ("# Login", "g"),
                                                    ("&gt;&gt;&gt;&gt;&gt;&gt;&gt; 82b872cd8ac7e79ce6c6eb09ee3531e9108dff77", "m")], size=26),
    underline(1, 132 + round(8 * 15.6), 132 + round(48 * 15.6), 400 + 28 + 34 + 6 + 4 * 42 + 38, OR),
    term(980, 250, 844, [("$", 'printf "# 로그인하기\\n아이디\\n" &gt; login.md'), ("$", "git add login.md"), ("$", 'git commit -m "fix: 팀원과 로그인 제목 충돌 해결"'), ("$", "git push origin main"),
                          ("g", "   82b872c..1ebdd15  main -&gt; main")], size=26, build=2),
    takeaway("pull 충돌은 아래쪽 이름이 브랜치 대신 커밋 해시예요. 푸는 법은 같아요.", 780, order=3)],
    "GitHub에서 받아 온 커밋은 브랜치 이름이 없어서 &gt;&gt;&gt;&gt;&gt;&gt;&gt; 뒤에 해시가 나와요. 위쪽 HEAD가 내 것, 아래쪽이 팀원 것이에요. printf는 충돌 표시를 지운 두 줄로 파일을 새로 쓰는 명령이고, 에디터로 고쳐도 돼요. 이어서 add, commit, push를 하면 이번엔 올라가요. pull, commit, push 출력 일부는 뺐어요.")

# ---------- 시나리오 6: PR 충돌 ----------
EBR = EBS + " 6 · Pull Request"
pr = ['<div style="position:absolute;left:96px;top:250px;width:1728px;height:600px;background:#FFFFFF;border:2px solid #D0D7DE;border-radius:20px"></div>',
      f'<p style="position:absolute;left:144px;top:290px;width:1600px;font-size:38px;font-weight:700;color:#1D2330">feat: 로그인 제목 바꾸기 <span style="color:#6A7180">#2</span></p>',
      f'<div style="position:absolute;left:144px;top:364px;width:1600px;display:flex;flex-direction:row;gap:12px;align-items:center">'
      f'<p style="font-size:26px;font-weight:700;color:#FFFFFF;background:#1F8A4C;padding:4px 16px;border-radius:20px">Open</p>'
      f'<p style="font-family:{MONO};font-size:26px;color:#1D2330;background:#DCE7FB;padding:4px 12px;border-radius:8px">main</p>'
      f'<p style="font-size:28px;color:#6A7180">←</p>'
      f'<p style="font-family:{MONO};font-size:26px;color:#1D2330;background:#DDF2E5;padding:4px 12px;border-radius:8px">feature/login-title</p></div>',
      f'<div data-build-in="fade order 1" style="position:absolute;left:144px;top:450px;width:1632px;height:340px;background:#FFF8F0;border:2px solid #E4C08A;border-radius:14px;padding:32px 36px;display:flex;flex-direction:column;justify-content:center;gap:28px">'
      f'<div style="display:flex;flex-direction:row;gap:16px;align-items:center"><x-icon name="Warning" style="width:44px;height:44px;color:#B26A00"></x-icon>'
      f'<p style="font-size:34px;font-weight:700;color:#1D2330">This branch has conflicts that must be resolved</p></div>'
      f'<p style="font-family:{MONO};font-size:28px;color:#4A5262">Conflicting files: login.md</p>'
      f'<p style="font-size:28px;font-weight:700;color:#9AA0AB;background:#F0F1F3;border-radius:10px;padding:10px 24px;width:330px">Merge pull request</p></div>',
      zoom(2, 144, 450, 1632, 340),
      underline(2, 252, 1044, 576, RED),
      zoom_off(3),
      takeaway("내가 PR을 올린 사이 main이 같은 줄을 바꿨어요. Merge 버튼이 막혀요.", 900, order=3),
      hint("이 시나리오도 보기만 해요. 터미널과 Git 7강에서 팀원과 직접 해 봐요.", 966)]
page("sc-pr", EBR, "PR 화면에 충돌이 떠요", pr,
     "feature/login-title을 push하고 PR을 만들었는데, 그 사이 팀원이 main의 같은 줄을 # 로그인 페이지로 바꿔 합쳤어요. GitHub 화면 문구와 모양은 업데이트에 따라 조금 다를 수 있어요. GitHub에서 Resolve conflicts 버튼으로 웹에서 풀 수도 있지만, 수업에서는 내 컴퓨터에서 푸는 법을 써요. feature/login-title은 1부에서 지웠고 PR도 없어서 32쪽 명령은 hello-git에서 되지 않아요. 순서만 보고, 터미널과 Git 7강에서 팀 레포로 해 봐요.")
page("rs-pr", EBR, "내 브랜치에서 main을 받아 풀고, 다시 push", [
    term(96, 250, 1728, [("$", "git checkout feature/login-title"), ("$", "git pull origin main"), ("r", "CONFLICT (content): Merge conflict in login.md"),
                         ("$", 'printf "# 로그인하기\\n아이디\\n비밀번호\\n" &gt; login.md'), ("$", "git add login.md"), ("$", 'git commit -m "fix: main과 로그인 제목 충돌 해결"'),
                         ("$", "git push origin feature/login-title"), ("g", "   c7149cd..8feb440  feature/login-title -&gt; feature/login-title")], size=32, build=1),
    errbox(1, 2),
    takeaway("push하면 PR 화면이 다시 Merge 할 수 있는 상태로 바뀌어요.", 916, order=2)],
    "main을 내 브랜치로 먼저 가져와서 충돌을 풀어요. 그래서 checkout feature/login-title 다음에 pull origin main이에요. 받는 쪽이 feature/login-title이라는 점이 merge와 같아요. printf는 충돌 표시를 지운 세 줄로 파일을 새로 쓰는 명령이고, 에디터로 고쳐도 돼요. checkout, pull, commit 출력 일부는 뺐어요.")

# ---------- conflict-sum ----------
rows = [("CONFLICT (content)", "같은 줄, 옆 줄", "고르고, 표시 지우고, add, commit"),
        ("CONFLICT (modify/delete)", "지움 vs 고침", "git rm 또는 git add, commit"),
        ("CONFLICT (add/add)", "같은 이름 새 파일", "고르고, 표시 지우고, add, commit"),
        ("fatal: Need to specify how to reconcile ...", "갈라진 채 pull", "git config --global pull.rebase false"),
        ("This branch has conflicts ...", "PR 충돌", "내 브랜치에서 pull origin main, 풀고 push")]
cs = [f'<div style="position:absolute;left:96px;top:250px;width:1728px;display:flex;flex-direction:column">',
      '<div style="display:flex;flex-direction:row;gap:24px;padding:0 8px 14px 8px;border-bottom:2px solid #9AA0AB">'
      + "".join(f'<p style="{w_}font-size:24px;font-weight:700;color:#6A7180">{t}</p>' for w_, t in (("width:720px;flex:none;", "메시지"), ("width:280px;flex:none;", "상황"), ("", "푸는 법"))) + '</div>']
cs.append(f'<div{STAGGER(1, 120)} style="display:flex;flex-direction:column">')
for k, (msg, sit, fix) in enumerate(rows):
    cs.append(f'<div style="display:flex;flex-direction:row;gap:24px;align-items:center;border-bottom:2px solid {HAIR};padding:26px 8px">'
              f'<p style="width:720px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{RED}">{msg}</p>'
              f'<p style="width:280px;flex:none;font-size:28px;font-weight:700;color:#1D2330">{sit}</p>'
              f'<p style="font-size:28px;color:#4A5262">{fix}</p></div>')
cs.append('</div></div>')
cs.append(takeaway("CONFLICT로 멈춘 merge는 커밋하기 전이면 git merge --abort로 돌아갈 수 있어요.", 900, order=2))
page("conflict-sum", EBS, "메시지로 충돌 종류를 알아봐요", cs,
     "메시지 첫 단어만 봐도 무엇을 할지 알 수 있어요. 충돌을 푼 뒤에는 git status로 남은 충돌 파일이 없는지 확인하고 커밋해요.")

# ---------- 되돌리기 ----------
UC = "#8A5200"
uw = [("충돌이 나서 merge가 멈췄어요", "git merge --abort", "합치기 전으로 돌아가요", "#3A4150"),
      ("커밋했는데 아직 push 전이에요", "git reset HEAD~1", "고친 내용은 작업 폴더에 남아요", "#1A7340"),
      ("merge를 끝냈고, 아직 push 전이에요", "git reset --hard HEAD~1", "git status가 깨끗한지 먼저 봐요", UC),
      ("push까지 했어요", "git revert 커밋", "merge 커밋이면 팀에 먼저 알려요", RED)]
wb = [f'<div{STAGGER(1, 120)} style="position:absolute;left:96px;top:250px;width:1728px;display:flex;flex-direction:column;border-top:2px solid {HAIR}">']
for k, (sit, cmd, tip, col) in enumerate(uw):
    wb.append(f'<div style="display:flex;flex-direction:row;gap:32px;align-items:center;border-bottom:2px solid {HAIR};padding:22px 8px">'
              f'<p style="width:620px;flex:none;font-size:32px;font-weight:700;color:#1D2330">{sit}</p>'
              f'<div style="display:flex;flex-direction:column;gap:8px"><p style="font-family:{MONO};font-size:32px;font-weight:700;color:{col}">{cmd}</p>'
              f'<p style="font-size:26px;color:#4A5262">{tip}</p></div></div>')
wb.append('</div>')
wb.append(takeaway("기준은 하나예요. push 전이면 reset, push 후면 revert.", 900, order=2))
page("undo-when", "막힐 때 · 되돌리기 정리", "언제 무엇으로 되돌릴까?", wb,
     "일반 커밋은 기본값 --mixed가 가장 안전해요. 고친 내용이 파일에 남아요. merge를 되돌릴 땐 --hard가 깔끔해요. 브랜치에 작업이 그대로 있으니 다시 merge하면 되기 때문이에요. 단, 작업 폴더에 커밋하지 않은 변경이 있으면 같이 지워지니 git status부터 봐요. push한 일반 커밋은 2강에서 배운 git revert로 되돌려요. push한 merge 커밋을 되돌리는 방법은 이 과정에서 다루지 않으니 강사나 팀과 먼저 이야기해요.",
     color=UC)

print("pages ok")
