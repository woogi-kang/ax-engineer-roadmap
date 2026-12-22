"""Generates every slide of the CSS responsive deck (11강) and slides/deck.json.

Story: chapter 63 ended with the profile page (김하늘) in a grid: header, main with a card grid of 3, aside on the right.
Opened on a phone it is a tiny 980px page shrunk to fit; with the viewport line it is readable but squeezed and cut.
Part 1: the two phone scenes, the big picture (one HTML, one CSS, rules that switch on by window width) and the smallest
@media. Part 2: the viewport line and F12's device toolbar. Part 3: units (%, rem, em, vh) and img max-width.
Part 4: @media one piece at a time, phone first, the range syntax and min-width, the profile at 600px and 900px,
auto-fit without @media, where to put a breakpoint, chapters 61-64 side by side. Part 5: four mistakes that change only
the picture. Part 6: the finished profile at three widths, 카페 하루 and the span 2 trap. Then trouble, recap, cheat sheet.

Every browser and phone picture is a real Chromium screenshot (tools/shots.js; phones use Chromium's phone mode at
390 x 844 like F12's device toolbar). Every number on a slide (window width, page width, grid columns, font sizes) is read
from the browser and kept in tools/out/shots.log.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, choreography, verify, review read for this deck):
1. one hero per slide: the phone, the browser window or the editor; the rest small and quiet (framing.md rule 1)
2. terms are labelled on the picture with leader tags, not in cards (annotations.md: a leader explains one visible thing)
3. say it once: the notes carry the explanation, the slide keeps one caption at most (craft.md, Restraint)
4. a comparison changes one thing (teaching.md, Making a comparison): same page, one rule or one window width
5. one color per window width on every slide: phone blue, 600px green, 900px purple (craft.md, Color and looks)
6. real chrome only where it helps: VS Code dark editor, a browser bar with the Live Preview address, a phone with an
   address bar (craft.md, Chrome and devices)
7. results stay on screen: the last build of a slide is the payoff and holds (motion.md, Story; the PDF shows it)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage: python3 tools/gen.py slides
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

B = BOXES
PROF = "127.0.0.1:3000/index.html"
CAFE_URL = "127.0.0.1:3000/index.html"
# one color per window width, every slide
PH, TB, PC = BL, GR, PUR
PHBG, TBBG, PCBG = "#E5ECFA", "#E6F4EC", "#ECE7F8"
REAL = " 브라우저 화면은 실제 Chromium으로 연 캡처예요."
PHN = " 휴대폰 화면은 Chromium의 휴대폰 모드(390 × 844, F12 기기 툴바와 같은 방식)로 찍었어요."
FONTN = " 리눅스에서 찍어서 맑은 고딕 대신 나눔고딕으로 보여요."
FONTM = " 글꼴은 맑은 고딕 대신 나눔고딕으로 찍었어요."  # shots taken outside Linux with NanumGothic
WHY_TOP = 958


def log(name):
    return re.search(rf"^{re.escape(name)}: (.*)$", SHOTS_LOG, re.M).group(1)


def why(text, order=None, w=None):
    """The "왜 이렇게 쓰나요?" line: same place on every slide, bottom left (the bottom-right corner is the copyright's)."""
    at = rise(order) if order else ""
    ws = f"width:{w}px;" if w else "max-width:1560px;"
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:{WHY_TOP}px;{ws}height:76px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};border-left:10px solid {CSSC};display:flex;flex-direction:row;align-items:center;gap:22px;padding:0 30px 0 24px">'
            + p(f"font-size:26px;font-weight:900;color:{CSSC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:27px;line-height:1.35;color:{INK};word-break:keep-all;white-space:nowrap", text) + '</div>')


PH_BAR = 58
PH_BEZ = 14


class Phone:
    """A phone showing css px y0.. of a phone screenshot (390 css px wide), scaled so the screen is w wide."""
    def __init__(self, left, top, w, h, shot, y0=0, tid=None, attrs="", url="127.0.0.1:3000", cw=390):
        self.left, self.top, self.w, self.h, self.shot, self.y0, self.cw = left, top, w, h, shot, y0, cw
        self.s = (w - 2 * PH_BEZ) / cw
        self.tid, self.attrs, self.url = tid, attrs, url

    def X(self, x):
        return self.left + PH_BEZ + x * self.s

    def Y(self, y):
        return self.top + PH_BEZ + PH_BAR + (y - self.y0) * self.s

    def box(self, b, pad=0):
        x, y, w, h = b
        return (self.X(x) - pad, self.Y(y) - pad, w * self.s + 2 * pad, h * self.s + 2 * pad)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        sw = self.w - 2 * PH_BEZ
        sh = self.h - 2 * PH_BEZ - PH_BAR
        b64 = crop_b64(self.shot, self.y0, self.y0 + sh / self.s, self.cw)
        bar = (f'<div style="position:absolute;left:{PH_BEZ}px;top:{PH_BEZ}px;width:{sw}px;height:{PH_BAR}px;background:#F1F3F4;border-radius:30px 30px 0 0;display:flex;align-items:center;padding:0 16px">'
               f'<div style="flex:1;height:38px;border-radius:19px;background:#FFFFFF;display:flex;align-items:center;padding:0 18px">'
               + p(f"font-family:{SANS};font-size:19px;color:#4A5262;white-space:nowrap", e(self.url)) + '</div></div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:#1D2330;border-radius:44px;overflow:hidden;box-shadow:0 18px 40px rgba(29,35,48,0.16)">'
                + bar + f'<div style="position:absolute;left:{PH_BEZ}px;top:{PH_BEZ + PH_BAR}px;width:{sw}px;height:{sh}px;overflow:hidden;background:#FFFFFF;border-radius:0 0 30px 30px">'
                f'<img src="data:image/png;base64,{b64}" style="position:absolute;left:0;top:0;width:{sw}px"></div></div>')


def wchip(text, color, bg, fs=26, attrs=""):
    return chip(text, color, bg, fs, attrs)


def at(x, y, inner, attrs=""):
    return f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px">{inner}</div>'


def fix(left, top, bad, good, order, size=30, w=1728):
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70)
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:{GRBG};border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", e(good)) + '</div>')


def css_lines(stage, *pats):
    """The rules of a stage file whose first line contains one of pats, in file order (a @media block whole)."""
    ln = cssfile(stage)
    out = []
    i = 0
    while i < len(ln):
        l = ln[i]
        if l.strip().endswith("{") and not l.startswith(" ") and any(pt in l for pt in pats):
            depth, j = 0, i
            while True:
                depth += ln[j].count("{") - ln[j].count("}")
                if depth == 0:
                    break
                j += 1
            out += ln[i:j + 1]
            i = j + 1
        else:
            i += 1
    return out


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · HTML과 CSS 11강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.22;color:#F6F5F1;width:800px;padding-bottom:16px">반응형 화면<br>만들기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4;width:860px">휴대폰, 태블릿, 컴퓨터에서<br>한 페이지가 알맞게 바뀌어요</p>']
br = Br(1000, 150, 860, 500, "s5-1280", PROF, 0, tid="cov-pc", cw=1280)
cov.append(br.html().replace(f'id="cov-pc"', f'id="cov-pc"{rise(2)}', 1))
tb = Br(1060, 590, 440, 380, "s5-700", PROF, 0, tid="cov-tb", cw=700)
cov.append(tb.html().replace(f'id="cov-tb"', f'id="cov-tb"{rise(3)}', 1))
ph = Phone(1580, 480, 240, 500, "s5-phone", 0, tid="cov-ph")
cov.append(ph.html().replace(f'id="cov-ph"', f'id="cov-ph"{rise(4)}', 1))
cov.append(shine(5, "cov-h1"))
W("cover", cov, "같은 페이지가 휴대폰, 태블릿, 컴퓨터에서 각자 알맞은 모양으로 바뀌어요. 10강에서 grid로 만든 프로필 페이지는 컴퓨터에서는 좋지만 휴대폰에서는 글자가 깨알만 하게 보여요. 오늘은 head에 한 줄, style.css에 규칙 몇 개를 더해서 창 폭에 맞게 바뀌는 페이지로 만들어요. 오른쪽 세 화면은 오늘 끝낸 페이지를 실제 Chromium으로 찍은 거예요." + PHN)
ORDER.append("toc")

# ---------- setup ----------
o = [sec("setup")] + head("들어가기", "10강까지 만든 profile 폴더를 이어서 고쳐요", WEB)
TREE = [("profile/", INK, 0, True, None), (".vscode/", GRAY, 1, True, "1강 실행 설정"), ("images/", GRAY, 1, True, None), ("me.png", GRAY, 2, False, "3강 사진"),
        ("index.html", WEB, 1, False, "head에 한 줄 더해요"), ("style.css", WEB, 1, False, "오늘 고칠 파일")]
for i, (n_, c_, d, folder, t_) in enumerate(TREE):
    y = 230 + i * 84
    s_ = ("▸ " if folder else "") + n_
    o.append(p(f"position:absolute;left:{96 + d * 56}px;top:{y}px;font-family:{MONO};font-size:34px;font-weight:700;line-height:64px;color:{c_};white-space:nowrap", e(s_), (rise(1) + DELAY(i * 60)) if i else ""))
    if t_:
        o.append(tag(96 + d * 56 + tw(s_, 34) + 30, y + 32, t_, WEB if c_ == WEB else GRAY, 1, 28))
STEPS = [("VS Code에서 profile 폴더 열기", "1강"), ("index.html을 Live Preview로 띄우기", "127.0.0.1:3000"), ("F5로 Chrome 창 열기", "1강의 launch.json, F12를 쓰려고요"),
         ("F12의 기기 툴바로 휴대폰 크기 보기", "2파트에서 배워요")]
for i, (t_, s2) in enumerate(STEPS):
    y = 240 + i * 160
    o.append(f'<div{rise(2 + i)} style="position:absolute;left:1010px;top:{y}px;width:810px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + num(i + 1, WEB, 40) + '<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(t_)) + p(f"font-size:24px;color:{GRAY}", e(s2)) + '</div></div>')
o.append(caption("기본 규칙은 한 칸으로 고치고, 두 칸과 세 칸은 @media로 옮겨요.", 940, 6))
W("setup", o, "10강까지 만든 profile 폴더를 그대로 써요. VS Code에서 폴더를 열고 index.html을 Live Preview로 띄워 둬요. 휴대폰 크기로 보려면 개발자 도구가 필요해서, 1강에서 만든 launch.json으로 F5를 눌러 Chrome 창을 열어요. 오늘은 index.html의 head에 한 줄을 더하고, 나머지는 모두 style.css에서 고쳐요. 9강의 flex와 10강의 grid 규칙은 지우지 않아요. 기본값만 휴대폰에 맞게 한 칸으로 고치고, 두 칸과 세 칸은 @media 안으로 옮겨요.")

# ---------- why: the phone shrinks the page ----------
o = [sec("why")] + head("왜 필요한가", "10강에서 만든 페이지를 휴대폰으로 열면 글자가 깨알만 해요", CSSC)
br = Br(96, 200, 1060, 660, "why-pc", PROF, 0, tid="br-why", cw=1280)
o.append(br.html())
o.append(label(96, 880, "컴퓨터 창 1280px", PC, 30))
ph = Phone(1290, 200, 380, 800, "why-phone", 0, tid="ph-why", attrs=rise(1))
o.append(ph.html())
o.append(ring(2, round(ph.X(0)), round(ph.Y(170)), round(270 * ph.s), round(90 * ph.s), RED, 5))
o.append(tag(1290 + 380 + 20, round(ph.Y(215)), "본문 글자", RED, 2, 28, w=150))
o.append(zoom(3, round(ph.X(0)), round(ph.Y(140)), round(390 * ph.s), round(160 * ph.s)))
o.append(zoom_off(4))
o.append(caption("휴대폰은 이 페이지를 980px 넓이로 그린 다음 화면에 맞게 통째로 줄여요.", 970, 4, 96, 1100))
W("why", o, "10강에서 grid로 만든 프로필이에요. 왼쪽 컴퓨터 창에서는 카드 세 장과 오른쪽 aside가 보기 좋아요. 그런데 같은 파일을 휴대폰으로 열면 오른쪽처럼 페이지 전체가 작게 줄어서 글자를 읽으려면 손가락으로 확대해야 해요. 휴대폰 브라우저는 따로 말이 없으면 페이지를 980px 넓이로 그린 뒤 화면 폭 390px에 맞게 줄이기 때문이에요. 실제로 이 휴대폰 화면의 창 폭을 읽으면 980이 나와요." + REAL + PHN + FONTN)

# ---------- why 2: viewport alone squeezes ----------
o = [sec("why2")] + head("왜 필요한가", "head에 한 줄을 넣으면 글자는 커지는데 칸이 찌그러져요", CSSC)
ph1 = Phone(96, 200, 400, 820, "why-phone-vp", 0, tid="ph-why2a")
o.append(ph1.html())
cv = B["why-phone-vp-full"]
ca = cv["article"][0]
ph2 = Phone(560, 200, 400, 820, "why-phone-vp-full", ca[1] - 120, tid="ph-why2b", attrs=rise(2))
o.append(ph2.html())
ax, ay, aw, ah = ph1.box(cv["intro"][0])
o.append(box(1, round(ax + 210 * ph1.s), round(ay), round(100 * ph1.s), round(ah), RED, 5, 10))
asx, asy, asw, ash = ph1.box(cv["aside"][0])
o.append(box(1, round(ph1.X(330)), round(asy - 4), round(ph1.left + ph1.w - PH_BEZ - ph1.X(330) - 4), round(ash + 8), OR, 5, 10))
cs = [ph2.box(a) for a in cv["article"][:3]]
o.append(box(2, round(cs[0][0] - 6), round(cs[0][1] - 6), round(cs[2][0] + cs[2][2] - cs[0][0] + 12), round(cs[0][3] + 12), PUR, 5, 10))
cols = re.search(r'"\.cards":\{"cols":"([^"]+)"', log("why-phone-vp")).group(1).split()
pw = re.search(r"page (\d+) wide", log("why-phone-vp")).group(1)
PTS = [(RED, "소개 글이 한 줄에 두세 글자씩 끊겨요", 1), (OR, f"aside가 화면 밖으로 밀려서 옆으로 밀어야 보여요 (페이지 폭 {pw}px)", 1),
       (PUR, f"카드 세 칸이 {round(float(cols[0][:-2]))}px, {round(float(cols[1][:-2]))}px, {round(float(cols[2][:-2]))}px로 좁아요", 2)]
for i, (c_, t_, od) in enumerate(PTS):
    o.append(f'<div{rise(od)}{DELAY(i * 120)} style="position:absolute;left:1030px;top:{250 + i * 170}px;width:790px;display:flex;flex-direction:row;align-items:center;gap:24px">'
             + num(i + 1, c_, 40) + p(f"font-size:32px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", e(t_)) + '</div>')
o.append(p(f"position:absolute;left:1030px;top:780px;width:790px;font-size:30px;line-height:1.5;color:{SUB};word-break:keep-all", "컴퓨터용 칸 수를 휴대폰에서도 그대로 쓰고 있어서예요. 창 폭마다 칸 수를 바꾸는 규칙이 필요해요.", rise(3)))
W("why2", o, "1강에서 Emmet이 넣어 줬다가 지운 viewport 줄을 head에 다시 넣으면 휴대폰이 페이지를 390px 넓이 그대로 그려요. 글자는 커져서 읽을 만해졌어요. 대신 컴퓨터에 맞춘 칸 나누기가 그대로라서 문제가 셋 생겨요. 소개 글이 사진 옆 좁은 틈에 끼어 두세 글자씩 끊기고, 260px로 정한 aside는 화면 밖으로 밀려나요. 공부 일기 카드 세 장은 한 장이 100px도 안 돼요. 칸 수를 창 폭에 맞게 바꾸는 방법이 오늘 배울 미디어 쿼리예요." + REAL + PHN + FONTN)

# ---------- big picture ----------
o = [sec("big")] + head("큰 그림", "같은 HTML과 같은 CSS인데, 창 폭에 맞는 규칙이 켜져요", CSSC)
RX0, RX1, RY = 140, 1780, 870
sc = (RX1 - RX0) / 1280
o.append(f'<div style="position:absolute;left:{RX0}px;top:{RY}px;width:{RX1 - RX0}px;height:6px;background:#C9CED8;border-radius:3px"></div>')
for v, c_ in [(0, GRAY), (600, TB), (900, PC), (1280, GRAY)]:
    x = RX0 + v * sc
    o.append(f'<div style="position:absolute;left:{x - 3:.0f}px;top:{RY - 14}px;width:6px;height:34px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{x - 80:.0f}px;top:{RY + 30}px;width:160px;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{c_}", f"{v}px"))
BANDS = [(0, 600, PH, PHBG, "기본 규칙: 카드 1칸"), (600, 900, TB, TBBG, "600px 이상: 카드 2칸"), (900, 1280, PC, PCBG, "900px 이상: 3칸 + aside")]
for i, (a_, b_, c_, bg, t_) in enumerate(BANDS):
    x1, x2 = RX0 + a_ * sc + 8, RX0 + b_ * sc - 8
    o.append(f'<div{WIPE(i + 1)} style="position:absolute;left:{x1:.0f}px;top:{RY - 64}px;width:{x2 - x1:.0f}px;height:44px;border-radius:10px;background:{bg};border:2px solid {c_}"></div>')
    o.append(p(f"position:absolute;left:{x1:.0f}px;top:{RY - 60}px;width:{x2 - x1:.0f}px;text-align:center;font-size:24px;font-weight:700;line-height:36px;color:{c_};white-space:nowrap", e(t_), rise(i + 1)))
ph = Phone(250, 196, 270, 580, "s5-phone", 0, tid="big-ph", attrs=rise(1))
o.append(ph.html())
tb = Br(720, 196, 480, 580, "s5-700", PROF, 0, tid="big-tb", cw=700)
o.append(tb.html().replace('id="big-tb"', f'id="big-tb"{rise(2)}', 1))
pc = Br(1260, 196, 560, 580, "s5-1280", PROF, 0, tid="big-pc", cw=1280)
o.append(pc.html().replace('id="big-pc"', f'id="big-pc"{rise(3)}', 1))
o.append(f'<div id="big-h" style="position:absolute;left:{RX0 + 700 * sc - 24:.0f}px;top:{RY - 21}px;width:48px;height:48px;border-radius:50%;background:{CSSC};color:#FFFFFF;font-size:24px;font-weight:900;line-height:48px;text-align:center;cursor:ew-resize;touch-action:none">&#8646;</div>')
o.append(f'<p id="big-t" style="position:absolute;left:{RX0}px;top:{RY + 88}px;width:{RX1 - RX0}px;text-align:center;font-size:28px;font-weight:700;line-height:1.35;color:{INK};white-space:nowrap">동그란 손잡이를 끌어 창 폭을 바꿔 보세요</p>')
o.append("""<script type="text/slide-js">const h=sec.querySelector('#big-h'),t=sec.querySelector('#big-t'),P=['big-ph','big-tb','big-pc'].map(i=>sec.querySelector('#'+i));
const X0=%d,K=%s,first=t.textContent,T=['기본 규칙만 켜져서 카드 1칸','기본 규칙 + 600px 규칙, 카드 2칸','기본 규칙 + 600px 규칙 + 900px 규칙, 카드 3칸과 aside'];
const put=w=>{h.style.left=(X0+w*K-24)+'px';};
const set=w=>{w=Math.round(Math.max(320,Math.min(1280,w)));put(w);const k=w>=900?2:w>=600?1:0;P.forEach((e,i)=>e.style.filter=i===k?'':'grayscale(1) opacity(.3)');t.textContent='창 '+w+'px: '+T[k];};
let on=false;const at=e=>{const S=sec.getBoundingClientRect();return ((e.clientX-S.left)/(S.width/1920)-X0)/K;};
h.addEventListener('pointerdown',e=>{on=true;h.setPointerCapture(e.pointerId);e.stopPropagation();});
h.addEventListener('touchstart',e=>e.stopPropagation(),{passive:true});
h.addEventListener('pointermove',e=>{if(on)set(at(e));});h.addEventListener('pointerup',()=>on=false);
return {enter(){on=false;put(700);P.forEach(e=>e.style.filter='');t.textContent=first;}};</script>""" % (RX0, sc))
W("big", o, "오늘의 큰 그림이에요. HTML 파일 하나, style.css 하나로 세 화면을 만들어요. 아래 막대는 창 폭이에요. 휴대폰처럼 600px보다 좁으면 기본 규칙만 써서 카드가 한 줄에 한 장이에요. 600px부터는 카드 두 장, 900px부터는 세 장에 오른쪽 aside까지 놓여요. 600과 900이라는 숫자는 이 페이지에 맞게 고른 값이고, 고르는 법은 4파트에서 봐요. 막대 위 동그란 손잡이를 끌면 그 폭에서 켜지는 규칙과 화면이 같이 바뀌어요. 599px과 600px, 899px과 900px에서 멈춰 보세요. 위 세 화면은 같은 파일을 창 폭만 바꿔서 실제로 찍은 거예요." + REAL + PHN + FONTN)

# ---------- smallest @media ----------
o = [sec("smallest")] + head("가장 작은 예제", "@media 안의 규칙은 창이 600px 이상일 때만 켜져요", CSSC)
SM = ["p {", "  font-size: 28px;", "}", "@media (width >= 600px) {", "  body {", "    background-color: #e5ecfa;", "  }", "}"]
ed = Ed(96, 196, 760, SM, fname="smallest.html", fs=34, nums=list(range(1, 9)), tid="ed-small", lh=1.5, folder="practice", lang="css")
o.append(ed.html())
o.append(lspot(1, 96, 196, 760, ed.h, ed.ly(3), 34 * 1.5 * 5, ED_BG, CSSC))
b1 = Br(930, 196, 890, 330, "small-599", "127.0.0.1:3000/smallest.html", 0, tid="br-s599", cw=599)
b2 = Br(930, 580, 890, 330, "small-600", "127.0.0.1:3000/smallest.html", 0, tid="br-s600", cw=600)
o.append(b1.html())
o.append(b2.html().replace('id="br-s600"', f'id="br-s600"{rise(2)}', 1))
o.append(at(1500, 200 + 330 - 60, wchip("창 599px", GRAY, "#FFFFFF", 26)))
o.append(at(1500, 584 + 330 - 60, wchip("창 600px", BL, "#FFFFFF", 26), rise(2)))
o.append(tag(96, 720, "599px: 조건이 거짓이라 { } 안을 건너뛰어요", GRAY, 2, 30, lead=False))
o.append(tag(96, 790, "600px: 조건이 참이라 배경이 파래져요", BL, 3, 30, lead=False))
o.append(lspot_off(4))
o.append(why("@media를 쓰면 휴대폰용 페이지를 따로 만들지 않고 파일 하나로 폭마다 모양을 바꿔요.", 4))
W("smallest", o, "가장 짧은 미디어 쿼리예요. @media 뒤 괄호에 조건을 쓰고, 중괄호 안에 평소처럼 규칙을 써요. 조건 width >= 600px은 창 폭이 600px 이상이라는 뜻이에요. 오른쪽 위는 창을 599px로, 아래는 600px로 연 화면이에요. 1px 차이로 배경색 규칙이 켜지고 꺼져요. 창을 손으로 줄였다 늘려 보면 600을 지나는 순간 바로 바뀌어요." + REAL + FONTN)

# ---------- viewport line ----------
o = [sec("viewport")] + head("viewport와 기기 툴바", "viewport 줄은 휴대폰에게 화면 폭 그대로 그리라고 알려 줘요", CSSC)
HD = ["<head>", '  <meta charset="UTF-8" />', '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />', "  <title>김하늘의 프로필</title>", '  <link rel="stylesheet" href="style.css" />', "</head>"]
ed = Ed(96, 196, 1728, HD, fname="index.html", fs=30, nums=[3, 4, 5, 6, 7, 8], tid="ed-vp", lh=1.5, folder="profile", lang="html")
o.append(ed.html())
o.append(lspot(1, 96, 196, 1728, ed.h, ed.ly(2), 45, ED_BG, CSSC))
x0 = ed.left + ed.gut
l2 = HD[2]
k1 = l2.index('name=')
k2 = l2.index('width=device-width')
k3 = l2.index('initial-scale')
yb = ed.ly(3) + 6
o.append(underline(2, round(ed.cx(2, l2[:k2])), round(ed.cx(2, l2[:k2 + 18])), round(ed.ly(2) + 44), OR, 5))
o.append(underline(3, round(ed.cx(2, l2[:k3])), round(ed.cx(2, l2[:k3 + 17])), round(ed.ly(2) + 44), TEAL, 5))
# what the phone does, with and without
DY = 570
o.append(p(f"position:absolute;left:96px;top:{DY}px;font-size:30px;font-weight:700;color:{RED}", "줄이 없으면", rise(2)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{DY + 60}px;width:520px;height:210px;border:3px dashed {RED};border-radius:12px;background:#FBEAEA"></div>')
o.append(p(f"position:absolute;left:96px;top:{DY + 284}px;width:520px;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{RED}", "980px로 그려요", rise(2)))
o.append(arrow(80, "#C9CED8", rise(2), f"position:absolute;left:640px;top:{DY + 150}px"))
o.append(f'<div{rise(2)} style="position:absolute;left:740px;top:{DY + 60}px;width:110px;height:210px;border:6px solid #1D2330;border-radius:18px;background:#FFFFFF;overflow:hidden"><div style="margin:12px;height:56px;border-radius:4px;background:#FBEAEA;border:2px dashed {RED}"></div></div>')
o.append(p(f"position:absolute;left:690px;top:{DY + 284}px;width:220px;text-align:center;font-size:26px;font-weight:700;color:{RED}", "줄여서 보여 줘요", rise(2)))
o.append(p(f"position:absolute;left:1000px;top:{DY}px;font-size:30px;font-weight:700;color:{OR}", "width=device-width", rise(2)))
o.append(f'<div{rise(2)} style="position:absolute;left:1000px;top:{DY + 60}px;width:170px;height:320px;border:8px solid #1D2330;border-radius:26px;background:#FFFFFF;overflow:hidden"><div style="margin:14px;height:200px;border-radius:6px;background:{PHBG};border:2px solid {PH}"></div></div>')
o.append(p(f"position:absolute;left:1240px;top:{DY + 100}px;width:580px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "기기 폭(이 휴대폰은 390px)으로 그려요. 그래서 @media의 width도 390이 돼요.", rise(2)))
o.append(p(f"position:absolute;left:1240px;top:{DY + 270}px;width:580px;font-size:28px;line-height:1.5;color:{TEAL};word-break:keep-all", "initial-scale=1.0은 처음 열 때 1배로 보여 달라는 뜻이에요.", rise(3)))
o.append(lspot_off(4))
o.append(why("viewport 줄이 없으면 휴대폰이 컴퓨터 폭으로 그려서 @media 조건도 컴퓨터처럼 읽혀요.", 4))
W("viewport", o, "viewport 줄은 휴대폰 브라우저에게 페이지를 기기 폭 그대로 그리라고 알려 줘요. 1강에서 느낌표와 Tab으로 뼈대를 만들 때 들어 있던 줄인데, 그때는 필요 없어서 지웠어요. 이제 다시 넣어요. width=device-width가 기기 폭으로 그리라는 부분이고, initial-scale=1.0은 처음에 확대도 축소도 하지 말라는 뜻이에요. MDN은 width=device-width만 적어도 된다고 안내해요. Emmet이 적어 주는 줄을 그대로 써도 똑같이 동작해요. 줄이 없으면 휴대폰이 980px로 그린 뒤 줄여서, 창 폭을 묻는 @media도 980으로 판단해요. 이 장의 휴대폰 그림은 슬라이드에 직접 그렸어요.")

# ---------- F12 device toolbar ----------
o = [sec("devtools")] + head("viewport와 기기 툴바", "F12의 기기 툴바로 컴퓨터에서 휴대폰 크기를 미리 봐요", CSSC)
# a drawn Chrome window with DevTools docked right; the page area is a real phone-mode screenshot
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:740px;border-radius:14px;background:#FFFFFF;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)"></div>')
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:56px;background:#E9EBEF;border-radius:14px 14px 0 0;display:flex;align-items:center;gap:10px;padding:0 20px">'
         + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#EC6A5E", "#F4BF4F", "#61C554"))
         + f'<div style="margin-left:16px;width:700px;height:36px;border-radius:18px;background:#FFFFFF;display:flex;align-items:center;padding:0 20px">' + p(f"font-size:21px;color:#4A5262", "127.0.0.1:3000/index.html") + '</div></div>')
# device toolbar row
TBY = 252
o.append(f'<div id="dt-bar" style="position:absolute;left:96px;top:{TBY}px;width:1160px;height:56px;background:#F1F3F4;border-bottom:2px solid #DADCE0;display:flex;align-items:center;justify-content:center;gap:22px">'
         + p(f"font-size:22px;color:#3C4043", "Dimensions: Responsive ▾") + p(f"font-family:{MONO};font-size:22px;color:#3C4043;background:#FFFFFF;border:1px solid #DADCE0;padding:2px 10px", "390")
         + p(f"font-size:22px;color:#5F6368", "×") + p(f"font-family:{MONO};font-size:22px;color:#3C4043;background:#FFFFFF;border:1px solid #DADCE0;padding:2px 10px", "844") + p(f"font-size:22px;color:#3C4043", "100% ▾") + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:{TBY + 56}px;width:1160px;height:628px;background:#E8EAED;border-radius:0 0 0 14px"></div>')
phshot = crop_b64("s5-phone", 0, 590 * 390 / 242, 390)
o.append(f'<div id="dt-page" style="position:absolute;left:{96 + (1160 - 242) // 2}px;top:{TBY + 56 + 14}px;width:242px;height:600px;overflow:hidden;background:#FFFFFF;box-shadow:0 0 0 1px #C4C7C5"><img src="data:image/png;base64,{phshot}" style="width:242px"></div>')
# drag handle on the right edge of the device
o.append(f'<div style="position:absolute;left:{96 + (1160 + 242) // 2 + 6}px;top:{TBY + 56 + 250}px;width:14px;height:100px;border-radius:7px;background:#BDC1C6"></div>')
# devtools panel
o.append(f'<div style="position:absolute;left:1256px;top:{TBY}px;width:568px;height:684px;background:#FFFFFF;border-left:2px solid #DADCE0;border-radius:0 0 14px 0"></div>')
o.append(f'<div style="position:absolute;left:1256px;top:{TBY}px;width:568px;height:56px;background:#F1F3F4;border-bottom:2px solid #DADCE0;display:flex;align-items:center;gap:18px;padding:0 16px">'
         + f'<div id="dt-icon" style="width:40px;height:40px;border-radius:8px;background:#D2E3FC;display:flex;align-items:center;justify-content:center"><div style="width:14px;height:24px;border:3px solid #1A73E8;border-radius:3px"></div></div>'
         + p(f"font-size:22px;color:#1A73E8;font-weight:700", "Elements") + p(f"font-size:22px;color:#5F6368", "Console") + p(f"font-size:22px;color:#5F6368", "Sources") + '</div>')
for i in range(7):
    o.append(f'<div style="position:absolute;left:{1290 + (i % 3) * 24}px;top:{TBY + 90 + i * 46}px;width:{[300, 220, 340, 260, 200, 320, 240][i]}px;height:14px;border-radius:7px;background:#E8EAED"></div>')
o.append(cursor(1, target="dt-icon"))
o.append(keys(1, 1300, 640, "Ctrl+Shift+M"))
o.append(p(f"position:absolute;left:1300px;top:720px;font-size:24px;color:{SUB}", "Mac은 Cmd+Shift+M", rise(1)))
o.append(cursor_off(2))
o.append(spot(2, target="dt-bar", pad=6, r=8))
o.append(spot(3, 96 + (1160 - 242) // 2, TBY + 70, 242 + 40, 600, pad=10, r=10))
o.append(spot_off(4))
o.append(caption("휴대폰 모양 아이콘을 누르면 위에 폭과 높이 칸이 생겨요. 숫자를 바꾸거나 오른쪽 손잡이를 끌어요.", 960, 4, 96, 1728))
W("devtools", o, "컴퓨터에서 휴대폰 크기를 보려면 F12를 누르고 왼쪽 위의 휴대폰 모양 아이콘을 눌러요. 단축키는 Windows가 Ctrl+Shift+M, Mac이 Cmd+Shift+M이에요. 그러면 페이지 위에 Dimensions 줄이 생겨요. Responsive로 두고 폭 칸에 390을 넣으면 요즘 휴대폰 크기예요. 목록에서 iPhone 같은 기기 이름을 골라도 돼요. 페이지 오른쪽 손잡이를 끌면 폭이 바뀌면서 @media 규칙이 켜지고 꺼지는 게 보여요. Live Preview 미리보기 창에서는 이 도구가 바로 안 보여서 F5로 연 Chrome에서 해요. 개발자 도구 창은 슬라이드에 그린 그림이고, 가운데 페이지만 실제 캡처예요." + PHN + FONTN)

# ---------- units map ----------
o = [sec("units")] + head("크기 단위", "px 말고도 기준에 따라 커지고 작아지는 단위가 있어요", CSSC)
UN = [("px", GRAY, "CSS가 쓰는 기본 길이. 기준을 안 따라가요", "border: 2px", "고정"),
      ("%", TB, "부모 상자 폭의 몇 %", "width: 50%", "부모"),
      ("rem", PH, "html 글자 크기(보통 16px)의 몇 배", "font-size: 1.25rem", "html 글자"),
      ("em", OR, "그 태그 글자 크기의 몇 배", "padding: 0.5em", "그 태그 글자"),
      ("vw · vh", PC, "창 폭 · 창 높이의 1%", "min-height: 50vh", "창")]
for j, h_ in enumerate(["단위", "뜻", "예", "무엇을 따라가요"]):
    o.append(p(f"position:absolute;left:{[96, 380, 1060, 1530][j]}px;top:206px;font-size:26px;font-weight:700;color:{GRAY}", h_))
for i, (u, c_, d, ex, base) in enumerate(UN):
    y = 262 + i * 136
    at_ = rise(1) + DELAY(i * 90)
    o.append(f'<div{at_} style="position:absolute;left:96px;top:{y}px;width:1728px;height:116px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 30}px;font-family:{MONO};font-size:40px;font-weight:700;color:{c_};white-space:nowrap", e(u), at_))
    o.append(p(f"position:absolute;left:380px;top:{y + (14 if u == 'em' else 34)}px;width:650px;font-size:32px;font-weight:700;color:{INK};word-break:keep-all", e(d), at_))
    if u == "em":  # font-size is the one place where em looks at the parent
        o.append(p(f"position:absolute;left:380px;top:{y + 62}px;width:650px;font-size:26px;font-weight:400;color:{SUB};word-break:keep-all", "font-size에 쓰면 부모 글자 크기의 몇 배", at_))
    o.append(p(f"position:absolute;left:1060px;top:{y + 36}px;font-family:{MONO};font-size:28px;font-weight:700;color:{c_};white-space:nowrap", e(ex), at_))
    o.append(at(1530, y + 32, wchip(base, c_, "#FFFFFF", 28), at_))
o.append(caption("px는 8강까지 써 온 단위예요. 나머지 넷은 무엇을 기준으로 재느냐가 달라요.", 960, 2))
W("units", o, "CSS 크기 단위는 기준이 무엇이냐로 나눠요. px는 CSS가 쓰는 기본 길이라서 부모나 창이 바뀌어도 같은 값이에요. 퍼센트는 부모 상자 폭을 따라가요. rem은 html 태그의 글자 크기, 보통 16px을 1로 봐요. em은 그 태그의 글자 크기를 1로 봐요. 그래서 글자가 20px인 태그에 padding 0.5em을 주면 10px이에요. font-size에 쓴 em만 부모 글자 크기를 따라가요. vw와 vh는 창 폭과 창 높이의 1%예요. 다음 장부터 하나씩 실제 화면으로 봐요.")

# ---------- img max-width ----------
o = [sec("img")] + head("크기 단위", "max-width: 100%를 주면 그림이 화면 밖으로 안 나가요", CSSC)
p1 = Phone(96, 196, 340, 730, "img-fixed", 0, tid="ph-img1")
p2 = Phone(520, 196, 340, 730, "img-fit", 0, tid="ph-img2", attrs=rise(2))
o.append(p1.html())
o.append(p2.html())
IM = [".photo {", "  width: 600px;", "  max-width: 100%;", "  height: auto;", "}"]
ed = Ed(940, 196, 880, IM, fname="style.css", fs=36, nums=list(range(1, 6)), tid="ed-img", lh=1.5, folder="practice")
o.append(ed.html())
o.append(tint(2, ed.left + ed.gut, ed.ly(2), 560, 2 * 54, GR, 0.28))
o.append(tag(940, 620, "왼쪽: width 600px만 줬어요. 화면 390px보다 커서 잘려요", RED, 1, 28, lead=False, w=880))
o.append(tag(940, 720, "오른쪽: 담긴 칸의 100%를 넘지 않아요", GR, 2, 28, lead=False, w=880))
o.append(tag(940, 800, "height: auto는 줄어든 만큼 높이도 같이 줄여요", GR, 3, 28, lead=False, w=880))
o.append(why("max-width로 상한만 정하면 넓은 화면에서는 600px, 좁은 화면에서는 화면 폭이 돼요.", 4))
W("img", o, "그림에 width 600px을 주면 390px 휴대폰에서는 화면보다 커서 오른쪽이 잘리고 페이지가 옆으로 밀려요. max-width 100%를 더하면 그림이 들어 있는 칸의 폭을 넘지 않아요. 넓은 화면에서는 600px까지 커지고 좁은 화면에서는 칸 폭에 맞춰 줄어요. height auto는 줄어든 비율만큼 높이도 같이 줄여서 그림이 찌그러지지 않게 해요. 3강에서 width만 적으면 비율이 유지된다고 한 것과 같은 이유예요. 프로필에서는 img 태그 전체에 이 두 줄을 줘요." + REAL + PHN + FONTN)

# ---------- percent ----------
o = [sec("percent")] + head("크기 단위", "%는 부모 상자 폭을 따라 늘었다 줄었다 해요", CSSC)
bpc = Br(96, 196, 1100, 330, "pct-900", "127.0.0.1:3000/percent.html", 0, tid="br-pct", cw=900)
o.append(bpc.html())
pp = Phone(1300, 196, 400, 760, "pct-390", 0, tid="ph-pct", attrs=rise(2))
o.append(pp.html())
bx = B["pct-900"]["box"]
x1, y1, w1, h1 = bpc.box(bx[1])
o.append(dim_h(x1, x1 + w1, y1 + h1 + 30, f"{bx[1][2]:.0f}px", TB, rise(1), 26))
bxp = B["pct-390"]["box"]
x2, y2, w2, h2 = pp.box(bxp[1])
o.append(dim_h(x2, x2 + w2, y2 + h2 + 30, f"{bxp[1][2]:.0f}px", TB, rise(2), 26))
o.append(label(96, 600, "창 900px", GRAY, 30))
o.append(p(f"position:absolute;left:96px;top:680px;width:1100px;font-size:32px;line-height:1.5;color:{INK};word-break:keep-all", f"width: 300px은 어디서나 300px이에요. width: 50%는 부모(body 안쪽)의 절반이라 창 900px에서 {bx[1][2]:.0f}px, 휴대폰에서 {bxp[1][2]:.0f}px이에요.", rise(3)))
o.append(caption("8강의 max-width와 같이 쓰면 넓을 때는 상한에서 멈추고 좁을 때는 따라 줄어요.", 960, 4, 96, 1100))
W("percent", o, f"퍼센트는 부모 상자 폭을 기준으로 재요. 같은 페이지를 900px 창과 390px 휴대폰에서 열었어요. 위 상자는 300px로 고정이라 휴대폰에서도 300px이에요. 휴대폰 화면보다 작아서 잘리지는 않지만 칸이 남아요. 아래 상자는 50%라서 부모 폭의 절반을 차지해요. 900px 창에서는 {bx[1][2]:.0f}px, 휴대폰에서는 {bxp[1][2]:.0f}px이에요. 숫자는 브라우저에서 실제로 읽은 값이에요." + REAL + PHN + FONTN)

# ---------- rem ----------
o = [sec("rem")] + head("크기 단위", "rem은 브라우저 글꼴 크기를 따라가요", CSSC)
RM = [".a {", "  font-size: 16px;", "}", ".b {", "  font-size: 1rem;", "}", ".c {", "  font-size: 2rem;", "}"]
ed = Ed(96, 196, 600, RM, fname="rem.html", fs=32, nums=list(range(1, 10)), tid="ed-rem", lh=1.45, folder="practice")
o.append(ed.html())
r1 = Br(760, 196, 900, 360, "rem-16", "127.0.0.1:3000/rem.html", 0, tid="br-rem16", cw=700)
r2 = Br(760, 580, 900, 360, "rem-20", "127.0.0.1:3000/rem.html", 0, tid="br-rem20", cw=700)
o.append(r1.html())
o.append(r2.html().replace('id="br-rem20"', f'id="br-rem20"{rise(1)}', 1))
o.append(at(1330, 196 + 76, wchip("글꼴 크기: 보통 (16px)", GRAY, "#FFFFFF", 24)))
o.append(at(1330, 580 + 76, wchip("글꼴 크기: 크게 (20px)", PH, "#FFFFFF", 24), rise(1)))
fz16 = re.search(r'"p":\[([^\]]+)\]', log("rem-16")).group(1).replace('"', "").split(",")
fz20 = re.search(r'"p":\[([^\]]+)\]', log("rem-20")).group(1).replace('"', "").split(",")
for k, bb in enumerate(B["rem-20"]["p"]):
    x_, y_, w_, h_ = r2.box(bb)
    c_ = GRAY if k == 0 else PH
    o.append(p(f"position:absolute;left:{r2.X(230) if k < 2 else r2.X(400):.0f}px;top:{y_ + h_ / 2 - 18:.0f}px;font-family:{MONO};font-size:26px;font-weight:700;color:{c_};white-space:nowrap", f"{fz16[k]} → {fz20[k]}", rise(2) + DELAY(k * 120)))
o.append(ring(3, round(r2.X(220)), round(r2.box(B["rem-20"]["p"][0])[1] - 8), 270, 56, RED, 5))
o.append(p(f"position:absolute;left:96px;top:740px;width:600px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "px로 적은 글자만 그대로예요. 글자를 크게 보는 사람에게도 안 커져요.", rise(3)))
o.append(why("글자 크기를 rem으로 적으면 브라우저 글꼴 크기를 키운 사람에게 글자도 같이 커져요.", 4))
W("rem", o, "rem은 html 태그의 글자 크기를 1로 봐요. 보통은 16px이라 1rem이 16px, 2rem이 32px이에요. 눈이 나빠서 Chrome 설정의 모양에서 글꼴 크기를 크게로 바꾼 사람은 html 글자가 20px이 돼요. 아래 창이 그 설정으로 연 화면이에요. rem으로 적은 글자는 20px과 40px으로 같이 커졌지만 16px로 적은 첫 줄은 그대로예요. 그래서 글자 크기는 rem으로 적는 걸 권해요. 글꼴 크기 설정은 Chrome이 저장하는 값과 같은 방법으로 바꿔서 찍었어요." + REAL + FONTN)

# ---------- em trap ----------
o = [sec("em")] + head("크기 단위", "font-size에 쓴 em은 부모 글자를 따라가서 겹치면 점점 커져요", CSSC)
emw = 820
e1 = Br(96, 196, emw, 470, "em", "127.0.0.1:3000/em.html", 0, tid="br-em", cw=700)
e2 = Br(1004, 196, emw, 470, "rem-li", "127.0.0.1:3000/rem-li.html", 0, tid="br-reml", cw=700)
o.append(e1.html())
o.append(e2.html().replace('id="br-reml"', f'id="br-reml"{rise(3)}', 1))
liem = re.search(r'"li":\[([^\]]+)\]', log("em")).group(1).replace('"', "").split(",")
lirem = re.search(r'"li":\[([^\]]+)\]', log("rem-li")).group(1).replace('"', "").split(",")
ITEMS = ["파이썬", "pandas", "DataFrame"]
for k in range(3):
    o.append(f'<div{rise(1 + (k > 0))}{DELAY(k * 150)} style="position:absolute;left:96px;top:{720 + k * 66}px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:240px;font-size:28px;color:{SUB}", e(ITEMS[k])) + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{OR if k else INK}", e(liem[k])) + '</div>')
    o.append(f'<div{rise(3)}{DELAY(k * 150)} style="position:absolute;left:1004px;top:{720 + k * 66}px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:240px;font-size:28px;color:{SUB}", e(ITEMS[k])) + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{PH}", e(lirem[k])) + '</div>')
o.append(at(96, 676, wchip("li { font-size: 1.2em; }", OR, "#F7EEDD", 26)))
o.append(at(1004, 676, wchip("li { font-size: 1.2rem; }", PH, PHBG, 26), rise(3)))
o.append(caption("목록 안의 목록은 부모 li가 이미 1.2배라 또 1.2배가 돼요. 글자 크기는 rem이 안전해요.", 960, 4))
W("em", o, "font-size에 쓴 em은 부모의 글자 크기를 1로 봐요. 4강에서 만든 목록 안의 목록에 li 1.2em을 주면 바깥 li는 16의 1.2배인 19.2px이에요. 안쪽 li는 부모 li가 이미 19.2px이라 다시 1.2배가 돼서 23.04px, 그 안은 27.648px로 점점 커져요. 오른쪽처럼 rem으로 바꾸면 늘 html 기준이라 셋 다 19.2px이에요. padding이나 width에 쓴 em은 부모가 아니라 그 태그의 글자 크기를 따라가요. 그래서 em은 버튼 안쪽 여백처럼 글자 크기에 맞춰 같이 커져야 하는 곳에만 써요. padding 0.5em은 글자 16px 버튼에서 8px, 24px 버튼에서 12px이에요." + REAL + FONTN)

# ---------- vh ----------
o = [sec("vh")] + head("크기 단위", "vh는 창 높이를 따라가서 첫 화면을 꽉 채울 때 써요", CSSC)
VH = [".hero {", "  min-height: 50vh;", "  background-color: #f1dfc4;", "}"]
ed = Ed(96, 196, 720, VH, fname="vh.html", fs=34, nums=[1, 2, 3, 4], tid="ed-vh", lh=1.5, folder="practice")
o.append(ed.html())
bv = Br(880, 196, 940, 600, "vh-pc", "127.0.0.1:3000/vh.html", 0, tid="br-vh", cw=1280)
o.append(bv.html())
hv = B["vh-pc"]["hero"][0]
x_, y_, w_, h_ = bv.box(hv)
o.append(dim_v(x_ + w_ - 60, y_, y_ + h_, f"{hv[3]:.0f}px", PC, rise(1), 26, side="l"))
o.append(at(880, 820, wchip("창 1280 × 800: 높이 800의 50%", PC, "#FFFFFF", 26), rise(1)))
hp = B["vh-phone"]["hero"][0]
o.append(p(f"position:absolute;left:96px;top:520px;width:720px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", f"같은 규칙을 휴대폰(높이 844)에서 열면 {hp[3]:.0f}px이에요. 1vh는 창 높이의 1%, 1vw는 창 폭의 1%예요.", rise(2)))
o.append(p(f"position:absolute;left:96px;top:700px;width:720px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "글이 많아 칸이 넘치면 더 커지도록 height 대신 min-height를 써요.", rise(3)))
W("vh", o, "vh는 창 높이의 1%예요. min-height 50vh를 주면 창 높이의 절반만큼은 꼭 차지해요. 1280 곱하기 800 창에서는 400px, 높이 844인 휴대폰에서는 422px이에요. 첫 화면을 꽉 채우는 큰 띠를 만들 때 써요. height로 고정하면 글이 길 때 띠 밖으로 넘쳐서 min-height로 줘요. 이 예제는 8강처럼 * { box-sizing: border-box; }를 걸어 둬서 안쪽 여백까지 합친 높이예요. vw는 같은 방식으로 창 폭의 1%예요. 글자 크기를 vw로 주면 휴대폰에서 너무 작아져서 글자에는 rem을 써요." + REAL + FONTN)

# ---------- units on the profile ----------
o = [sec("units-pick")] + head("크기 단위", "프로필에는 그림에 max-width, 글자에 rem을 줬어요", CSSC)
F2 = cssfile("s2")
i1 = F2.index("/* 11강: 그림이 화면보다 커지지 않게 */")
lines = [l for l in F2[i1:] if l.strip()]
UPN = [k + 1 for k, l in enumerate(F2) if k >= i1 and l.strip()]
ed = Ed(96, 196, 760, lines, fname="style.css", fs=28, nums=UPN, gutter=78, tid="ed-up", lh=1.42, folder="profile")
o.append(ed.html())
CALC = [("h1", "44px", "2.5rem", "40px"), ("h2", "30px", "1.75rem", "28px"), (".hello", "22px", "1.25rem", "20px")]
for j, h_ in enumerate(["", "10강까지", "11강", "보통 설정에서"]):
    o.append(p(f"position:absolute;left:{[940, 1120, 1340, 1600][j]}px;top:210px;font-size:24px;font-weight:700;color:{GRAY}", h_))
for i, (s_, a_, b_, c_) in enumerate(CALC):
    y = 270 + i * 90
    at_ = rise(1) + DELAY(i * 100)
    o.append(f'<div{at_} style="position:absolute;left:940px;top:{y}px;width:880px;height:76px;border-top:2px solid {LINE}"></div>')
    for j, (v, col) in enumerate([(s_, INK), (a_, GRAY), (b_, PH), (c_, PH)]):
        o.append(p(f"position:absolute;left:{[940, 1120, 1340, 1600][j]}px;top:{y + 18}px;font-family:{MONO};font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(v), at_))
o.append(p(f"position:absolute;left:940px;top:560px;width:880px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "px를 16으로 나누면 rem이에요. 휴대폰에서 제목이 덜 크게 조금 줄였어요.", rise(2)))
PICK = [("글자 크기", "rem", PH), ("그림 폭", "max-width: 100%", TB), ("상자 폭", "% 와 8강의 max-width", TB), ("첫 화면 띠 높이", "vh", PC), ("테두리 굵기", "px", GRAY)]
for i, (k, v, c_) in enumerate(PICK):
    o.append(f'<div{rise(3)}{DELAY(i * 80)} style="position:absolute;left:940px;top:{650 + i * 58}px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:260px;font-size:28px;color:{INK}", e(k)) + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{c_}", e(v)) + '</div>')
W("units-pick", o, "프로필 style.css 맨 아래에 두 묶음을 더해요. 첫 묶음은 모든 img에 max-width 100%와 height auto를 줘서 사진이 화면 밖으로 나가지 않게 해요. 둘째 묶음은 제목과 인사말 글자 크기를 rem으로 바꿔요. px 값을 16으로 나누면 rem 값이에요. 44px을 그대로 옮기면 2.75rem인데, 휴대폰에서 제목이 너무 커서 2.5rem, 40px로 조금 줄였어요. 오른쪽 아래는 어디에 어떤 단위를 쓰는지 정리한 표예요. 테두리처럼 늘 같아야 하는 건 px로 둬요.")

# ---------- @media anatomy ----------
o = [sec("anatomy")] + head("미디어 쿼리", "@media는 조건이 참일 때만 안의 규칙을 켜는 상자예요", CSSC)
AN = ["@media (width >= 600px) {", "  .cards {", "    grid-template-columns: repeat(2, 1fr);", "  }", "}"]
ed = Ed(96, 196, 1100, AN, fname="style.css", fs=40, nums=list(range(1, 6)), tid="ed-an", lh=1.6, folder="profile")
o.append(ed.html())
o.append(box(1, round(ed.cx(0, "")) - 4, round(ed.ly(0)) + 2, round(tw("@media", 40)) + 8, 60, PC, 5, 8))
o.append(box(2, round(ed.cx(0, "@media ")) - 4, round(ed.ly(0)) + 2, round(tw("(width >= 600px)", 40)) + 8, 60, OR, 5, 8))
o.append(box(3, round(ed.cx(1, "")) + 4, round(ed.ly(1)) + 2, round(tw("    grid-template-columns: repeat(2, 1fr);", 40)) + 24, round(3 * 64) - 4, TB, 5, 8))
o.append(tag(1240, ed.cy(0) - 40, "@media: 화면에 대한 조건이 따라와요", PC, 1, 30, lead=False, w=600))
o.append(tag(1240, ed.cy(0) + 60, "(조건): 창 폭이 600px 이상인가요?", OR, 2, 30, lead=False, w=600))
o.append(tag(1240, ed.cy(2), "{ } 안: 8강, 10강에서 쓰던 규칙 그대로", TB, 3, 30, lead=False, w=600))
# box in a box picture
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:620px;width:1100px;height:300px;border:4px solid {OR};border-radius:18px;background:#FBF3E4"></div>')
o.append(p(f"position:absolute;left:126px;top:640px;font-family:{MONO};font-size:28px;font-weight:700;color:{OR}", "@media (width >= 600px)", rise(4)))
o.append(f'<div{rise(4)} style="position:absolute;left:160px;top:710px;width:980px;height:170px;border:4px solid {TB};border-radius:14px;background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:190px;top:730px;font-family:{MONO};font-size:28px;font-weight:700;color:{TB}", ".cards { 규칙 }", rise(4)))
o.append(p(f"position:absolute;left:190px;top:790px;width:920px;font-size:28px;line-height:1.5;color:{INK}", "조건이 거짓이면 바깥 상자째 건너뛰어요", rise(4)))
o.append(p(f"position:absolute;left:1240px;top:640px;width:580px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "파이썬 프로그래밍 17강에서 본 상자 안의 상자예요. 닫는 중괄호도 두 개예요.", rise(4)))
W("anatomy", o, "미디어 쿼리를 세 부분으로 읽어요. @media는 화면에 대한 조건을 붙이겠다는 표시예요. 괄호 안이 조건이고, width >= 600px은 창 폭이 600px 이상이냐는 질문이에요. 중괄호 안에는 8강과 10강에서 쓰던 규칙을 그대로 넣어요. 조건이 참이면 안의 규칙이 켜지고, 거짓이면 상자째 건너뛰어요. 규칙이 상자 안의 상자라서 닫는 중괄호가 두 개 필요해요. 파이썬 프로그래밍 17강에서 본 들여쓰기 상자와 같은 모양이에요.")

# ---------- mobile first ----------
o = [sec("mobile-first")] + head("미디어 쿼리", "휴대폰 모양을 먼저 쓰고, 넓은 화면 규칙을 아래에 더해요", CSSC)
LAY = [("기본 규칙 (@media 없이)", PH, PHBG, 0, "휴대폰: 모든 칸이 한 줄"), ("@media (width >= 600px)", TB, TBBG, 600, "태블릿: 카드 2칸, 소개 가로"), ("@media (width >= 900px)", PC, PCBG, 900, "컴퓨터: 카드 3칸, 오른쪽 aside")]
for i, (t_, c_, bg, st, d) in enumerate(LAY):
    y = 230 + i * 150
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:860px;height:120px;border-radius:14px;border:3px solid {c_};background:{bg};display:flex;flex-direction:column;justify-content:center;padding:0 30px;gap:4px">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c_};white-space:nowrap", e(t_)) + p(f"font-size:26px;color:{INK}", e(d)) + '</div>')
    x1 = 1040 + st * 740 / 1280
    o.append(f'<div{WIPE(i + 1)} style="position:absolute;left:{x1:.0f}px;top:{y + 38}px;width:{1780 - x1:.0f}px;height:44px;border-radius:8px;background:{c_}"></div>')
o.append(f'<div style="position:absolute;left:1040px;top:700px;width:740px;height:6px;background:#C9CED8"></div>')
for v in (0, 600, 900, 1280):
    x = 1040 + v * 740 / 1280
    o.append(p(f"position:absolute;left:{x - 60:.0f}px;top:716px;width:120px;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{GRAY}", f"{v}px"))
o.append(p(f"position:absolute;left:1040px;top:770px;width:780px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "막대는 그 규칙이 켜지는 창 폭이에요. 넓은 창일수록 규칙이 위에 쌓여요.", rise(4)))
o.append(p(f"position:absolute;left:96px;top:700px;width:860px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "아래에 적은 규칙이 이겨요(7강). 그래서 넓은 화면 규칙을 아래로 둬요.", rise(4)))
o.append(why("휴대폰 모양을 먼저 쓰면 기본은 단순한 한 줄이고, 넓을 때 바꿀 것만 더하면 돼요.", 5))
W("mobile-first", o, "MDN은 휴대폰 모양부터 쓰는 순서를 권해요. @media 없이 적은 기본 규칙은 모든 창에서 켜져 있어요. 그래서 기본 규칙을 휴대폰 모양, 칸 하나로 써요. 그 아래에 600px 이상, 900px 이상 규칙을 차례로 더해요. 오른쪽 막대처럼 창이 넓을수록 켜지는 규칙이 위로 쌓여요. 같은 태그에 규칙이 여러 개면 7강에서 배운 대로 아래에 적은 규칙이 이겨서, 넓은 화면 규칙이 기본 규칙을 덮어써요. 반대로 컴퓨터 모양을 먼저 쓰고 좁은 화면을 고치는 방식도 있지만 오늘은 휴대폰 먼저로 맞춰요.")

# ---------- range syntax and min-width ----------
o = [sec("range")] + head("미디어 쿼리", "옛 글의 min-width와 오늘 쓰는 width >=는 같은 뜻이에요", CSSC)
RG = [("(width >= 600px)", "(min-width: 600px)", "창 폭이 600px 이상"), ("(width <= 599px)", "(max-width: 599px)", "창 폭이 599px 이하"), ("(600px <= width < 900px)", "(min-width: 600px) and (max-width: 899px)", "600 이상 900 미만")]
for j, h_ in enumerate(["오늘 쓰는 모양", "옛 모양 (검색하면 많이 나와요)", "뜻"]):
    o.append(p(f"position:absolute;left:{[96, 680, 1440][j]}px;top:220px;font-size:26px;font-weight:700;color:{GRAY}", h_))
for i, (a_, b_, d) in enumerate(RG):
    y = 280 + i * 150
    at_ = rise(1 + i)
    o.append(f'<div{at_} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 40}px;font-family:{MONO};font-size:30px;font-weight:700;color:{PH};white-space:nowrap", e(a_), at_))
    o.append(p(f"position:absolute;left:680px;top:{y + 42}px;width:740px;font-family:{MONO};font-size:27px;font-weight:700;color:{GRAY};line-height:1.45", e(b_), at_))
    o.append(p(f"position:absolute;left:1440px;top:{y + 40}px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(d), at_))
o.append(p(f"position:absolute;left:96px;top:760px;width:1728px;font-size:28px;line-height:1.55;color:{SUB};word-break:keep-all", "부등호 모양은 Chrome, Edge, Safari, Firefox 모두 2023년부터 읽어요. 이 덱은 MDN 문서처럼 부등호 모양으로 적어요.", rise(4)))
o.append(why("부등호로 쓰면 이상과 이하를 수학처럼 바로 읽을 수 있어서 min과 max를 헷갈리지 않아요.", 5))
W("range", o, "검색하면 min-width 콜론 600px처럼 적은 글이 훨씬 많이 나와요. 오래 써 온 모양이에요. min-width는 창 폭의 최소가 600이라는 뜻이라 width >= 600px과 같아요. max-width는 최대라서 width <= 이에요. 두 조건을 한 번에 쓰려면 옛 모양은 and로 이어야 하는데, 부등호 모양은 600px <= width < 900px처럼 한 줄로 적어요. 지금 MDN 문서는 부등호 모양으로 설명하고, 2023년부터 주요 브라우저가 모두 읽어요. 남의 코드에서 min-width를 보면 같은 뜻으로 읽으면 돼요.")

# ---------- step: phone rules ----------
o = [sec("phone-base")] + head("미디어 쿼리", "먼저 10강의 칸 수를 휴대폰에 맞게 한 칸으로 바꿔요", CSSC)
A0 = css_lines("s0", ".cards {")
A3 = css_lines("s3", ".cards {")
A0h = "<br>".join(csyn(l) for l in A0)
A3h = "<br>".join(csyn(l) for l in A3)
o.append(f'<div id="m-a"{MORPH_FROM()} style="position:absolute;left:96px;top:196px;width:820px;height:300px;background:{ED_BG};border-radius:16px;padding:34px 36px"><p style="font-family:{MONO};font-size:30px;line-height:1.6;color:#CCCCCC;white-space:pre">'
         + A0h.replace('<span style="color:#CE9178">repeat(3,</span>&#160;<span style="color:#B5CEA8">1fr)</span>', tok("v", '<span style="color:#CE9178">repeat(3,</span>&#160;<span style="color:#B5CEA8">1fr)</span>')) + '</p></div>')
o.append(f'<div id="m-b"{MORPH(1, "m-a")} style="position:absolute;left:96px;top:196px;width:820px;height:300px;background:{ED_BG};border-radius:16px;padding:34px 36px"><p style="font-family:{MONO};font-size:30px;line-height:1.6;color:#CCCCCC;white-space:pre">'
         + A3h.replace('<span style="color:#B5CEA8">1fr</span>', tok("w", '<span style="color:#B5CEA8;background:rgba(31,138,76,0.35)">1fr</span>')) + '</p></div>')
o.append(p(f"position:absolute;left:96px;top:540px;width:780px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "같은 방법으로 body의 칸도 한 칸(header, main, aside, footer 차례)으로, .intro는 세로(column)로 바꿔요.", rise(2)))
o.append(p(f"position:absolute;left:96px;top:700px;width:780px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "휴대폰은 좋아졌지만 컴퓨터도 한 칸이에요. 다음 장부터 넓은 창 규칙을 더해요.", rise(4)))
p3 = Phone(960, 196, 340, 800, "s3-phone", 0, tid="ph-pb", attrs=rise(3))
o.append(p3.html())
b3 = Br(1360, 196, 460, 560, "s3-1280", PROF, 1190, tid="br-pb", cw=1280)
o.append(b3.html().replace('id="br-pb"', f'id="br-pb"{rise(4)}', 1))
o.append(label(1360, 780, "컴퓨터 1280px: 카드가 한 줄에 1장", RED, 26, rise(4)))
W("phone-base", o, "휴대폰 먼저로 바꾸는 첫 단계예요. 10강에서 .cards에 준 repeat 3, 1fr을 1fr 하나로 바꿔요. 칸이 하나라 카드가 한 줄에 한 장씩 쌓여요. body의 grid도 칸을 하나로 하고, areas를 header, main, aside, footer가 위에서 아래로 쌓이는 모양으로 바꿔요. 9강에서 가로로 놓은 소개 사진과 글은 flex-direction column으로 세로로 쌓아요. 가운데 휴대폰 화면이 보기 좋아졌어요. 대신 오른쪽 컴퓨터 화면도 카드가 한 장씩이라 휑해요. 오른쪽 창은 공부 일기부터 그 아래 aside까지 내려서 찍었어요. 이제 넓은 창 규칙을 더해요." + REAL + PHN + FONTM)

# ---------- step: 600 ----------
o = [sec("at600")] + head("미디어 쿼리", "600px 이상에서는 카드 2칸, 소개는 가로로 놓아요", CSSC)
M6 = css_lines("s4", "@media (width >= 600px)")
ed = Ed(96, 196, 840, M6, fname="style.css", fs=28, start=cssfile("s4").index("@media (width >= 600px) {") + 1, tid="ed-600", lh=1.5, folder="profile")
o.append(ed.html())
o.append(lspot(1, 96, 196, 840, ed.h, ed.ly(1), 42 * 4, ED_BG, TB))
o.append(lspot(2, 96, 196, 840, ed.h, ed.ly(5), 42 * 3, ED_BG, TB))
o.append(lspot_off(3))
b4 = Br(980, 196, 840, 780, "s4-700", PROF, 0, tid="br-600", cw=700)
o.append(b4.html())
bb = B["s4-700"]
x_, y_, w_, h_ = b4.box(bb["intro"][0])
o.append(box(1, round(x_ - 6), round(y_ - 6), round(w_ + 12), round(min(h_, 300) + 12), TB, 5, 10))
o.append(at(1640, 210 + 62, wchip("창 700px", TB, "#FFFFFF", 26)))
c4 = re.search(r'"\.cards":\{"cols":"([^"]+)"', log("s4-700")).group(1)
o.append(p(f"position:absolute;left:96px;top:{196 + ed.h + 40}px;width:820px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", f"창 700px에서 카드 칸은 {c4.replace('px', '').replace(' ', 'px, ')}px 두 칸이에요. 아래 공부 일기에서 보여요.", rise(2)))
W("at600", o, "600px 이상 규칙이에요. 중괄호 안에 규칙 두 개가 들어 있어요. 첫째, .intro를 다시 가로(row)로 놓고 세로 가운데에 맞춰요. 둘째, 카드 칸을 repeat 2, 1fr, 같은 너비 두 칸으로 바꿔요. 오른쪽은 창을 700px로 연 화면이에요. 사진과 소개 글이 나란히 놓였어요. 이 창에서 카드 칸은 브라우저가 실제로 계산한 값으로 318px 두 칸이에요." + REAL + FONTN)

# ---------- step: 900 ----------
o = [sec("at900")] + head("미디어 쿼리", "900px 이상에서는 10강의 3칸과 오른쪽 aside를 되살려요", CSSC)
M9 = css_lines("s5", "@media (width >= 900px)")
ed = Ed(96, 196, 820, M9, fname="style.css", fs=28, start=cssfile("s5").index("@media (width >= 900px) {") + 1, tid="ed-900", lh=1.45, folder="profile")
o.append(ed.html())
b5 = Br(980, 196, 840, 780, "s5-1280-full", PROF, 380, tid="br-900", cw=1280)
o.append(b5.html())
bb = B["s5-1280-full"]
x_, y_, w_, h_ = b5.box(bb["aside"][0])
o.append(box(2, round(x_ - 6), round(y_ - 6), round(w_ + 12), round(h_ + 12), PC, 5, 10))
cards = bb["article"][:3]
c0 = b5.box(cards[0])
c2 = b5.box(cards[2])
o.append(lspot(1, 96, 196, 820, ed.h, ed.ly(1), 28 * 1.45 * 3, ED_BG, PC))
o.append(lspot(2, 96, 196, 820, ed.h, ed.ly(4), 28 * 1.45 * 7, ED_BG, PC))
o.append(lspot_off(3))
o.append(at(980, 196 + 780 + 14, wchip("창 1280px", PC, "#FFFFFF", 26)))
o.append(p(f"position:absolute;left:96px;top:{196 + ed.h + 40}px;width:820px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "10강에서 쓴 값을 그대로 옮겨 왔어요. 이제 넓은 창에서만 켜져요.", rise(3)))
W("at900", o, "900px 이상 규칙이에요. 카드는 세 칸으로, body는 10강처럼 1fr과 260px 두 칸에 header가 위, main과 aside가 가운데, footer가 아래인 areas로 바꿔요. 값은 10강에서 쓴 것을 그대로 옮겨 왔어요. 달라진 건 자리예요. 기본 규칙이 아니라 @media 상자 안에 들어가서 900px 이상에서만 켜져요. 오른쪽은 1280px 창에서 공부 일기 근처를 보여 줘요. 600px 규칙의 2칸을 900px 규칙의 3칸이 아래에서 덮어썼어요." + REAL + FONTN)

# ---------- auto-fit ----------
o = [sec("autofit")] + head("미디어 쿼리", "카드 칸 수는 @media 없이 auto-fit으로도 바꿀 수 있어요", CSSC)
AF = [".menu-list {", "  display: grid;", "  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));", "  gap: 16px;", "}"]
ed = Ed(96, 196, 1728, AF, fname="style.css", fs=32, nums=list(range(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stages/cafe-autofit.css")).read().split("\n").index(".menu-list {") + 1, 200))[:5], tid="ed-af", lh=1.5, folder="cafe-site")
o.append(ed.html())
l2 = AF[2]
o.append(underline(1, round(ed.cx(2, l2[:l2.index("auto-fit")])), round(ed.cx(2, l2[:l2.index("auto-fit") + 8])), round(ed.ly(2) + 46), OR, 5))
o.append(underline(2, round(ed.cx(2, l2[:l2.index("minmax")])), round(ed.cx(2, l2[:l2.index("1fr))") + 4])), round(ed.ly(2) + 46), TB, 5))
o.append(tag(1300, ed.cy(0), "auto-fit: 들어가는 만큼 칸을 만들어요", OR, 1, 28, lead=False))
o.append(tag(1300, ed.cy(4) + 4, "minmax: 칸은 200px보다 좁아지지 않아요", TB, 2, 28, lead=False))
SH = [("fit-phone", 390, "휴대폰 390px", PH), ("fit-700", 700, "창 700px", TB), ("fit-1280", 1280, "창 1280px", PC)]
mt = B["fit-700"]["menu"][0][1] - 20
for i, (n_, cw, lab, c_) in enumerate(SH):
    x = 96 + i * 590
    if cw == 390:
        ph_ = Phone(x + 120, 550, 320, 380, n_, B[n_]["menu"][0][1] - 60, tid="af-" + str(i), attrs=rise(3))
        o.append(ph_.html())
    else:
        b_ = Br(x, 550, 560, 380, n_, CAFE_URL, B[n_]["menu"][0][1] - 20, tid="af-" + str(i), cw=cw)
        o.append(b_.html().replace(f'id="af-{i}"', f'id="af-{i}"{rise(3)}', 1))
    cc = len(re.search(r'"\.menu-list":\{"cols":"([^"]+)"', log(n_)).group(1).split())
    o.append(at(x, 950, wchip(f"{lab}: {cc}칸", c_, "#FFFFFF", 26), rise(3)))
W("autofit", o, "10강에서 미뤄 둔 방법이에요. 카페 하루 메뉴 목록에 repeat auto-fit, minmax 200px 1fr을 주면 @media를 쓰지 않아도 칸 수가 바뀌어요. minmax는 한 칸이 200px보다 좁아지지 않고 남는 자리는 1fr로 나눈다는 뜻이고, auto-fit은 그 조건으로 들어가는 만큼 칸을 만들라는 뜻이에요. 휴대폰에서 1칸, 700px에서 3칸, 1280px에서도 3칸이에요. 1280px에서 3칸인 건 오른쪽 aside가 자리를 차지해서 메뉴 칸이 4칸을 넣기에는 좁아서예요. 카드 목록처럼 같은 것을 늘어놓을 때 편해요. 대신 몇 px에서 바뀔지 정확히 정하기 어렵고, 페이지 틀처럼 aside 자리를 옮기는 일은 못 해서 그때는 @media를 써요." + REAL + PHN + FONTN)

# ---------- choosing a breakpoint ----------
o = [sec("breakpoint")] + head("미디어 쿼리", "기기 이름이 아니라 내용이 깨지는 폭에서 나눠요", CSSC)
bb = B["err-reverse-700"]
bk = Br(96, 196, 1000, 760, "err-reverse-700", PROF, max(0, bb["intro"][0][1] - 120), tid="br-bk", cw=700)
o.append(bk.html())
o.append(at(96, 196 + 760 + 14, wchip("창 700px", RED, "#FFFFFF", 26)))
x_, y_, w_, h_ = bk.box(bb["intro"][0])
o.append(ring(1, round(x_ - 12), round(y_ - 12), round(w_ + 24), round(min(h_, 330) + 24), RED, 5))
cols9 = re.search(r'"\.cards":\{"cols":"([^"]+)"', log("err-reverse-700")).group(1).split()
STEPS2 = [("창을 넓은 쪽부터 천천히 줄여요", "F12 기기 툴바의 손잡이"), ("글이 끊기거나 칸이 찌그러지는 폭을 찾아요", f"이 창에서 카드 한 칸 {float(cols9[0][:-2]):.0f}px"), ("그 폭에 @media를 걸어요", "이 페이지는 900px과 600px")]
for i, (t_, s2) in enumerate(STEPS2):
    o.append(f'<div{rise(2 + i)} style="position:absolute;left:1160px;top:{230 + i * 170}px;width:660px;display:flex;flex-direction:row;align-items:center;gap:24px">'
             + num(i + 1, CSSC, 40) + '<div style="display:flex;flex-direction:column;gap:6px">' + p(f"font-size:30px;font-weight:700;color:{INK};word-break:keep-all", e(t_)) + p(f"font-size:24px;color:{GRAY}", e(s2)) + '</div></div>')
o.append(p(f"position:absolute;left:1160px;top:760px;width:660px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "휴대폰 기종은 해마다 바뀌어요. 내 페이지가 깨지는 폭은 내 페이지만 알아요.", rise(5)))
W("breakpoint", o, "600과 900은 어떻게 골랐을까요? MDN은 기기 크기에 맞추지 말고 내용이 깨지기 시작하는 곳에서 나누라고 해요. 왼쪽은 900px 이상 규칙이 700px 창에서도 켜진 화면이에요. 카드 한 칸이 112px밖에 안 되고 소개 글이 좁은 틈에 끼어요. 이렇게 창을 넓은 쪽부터 천천히 줄이다가 글이 끊기거나 칸이 찌그러지는 폭을 찾고, 그 폭에 @media를 걸어요. 이 페이지에서는 900px 아래에서 aside 자리가 모자라고, 600px 아래에서 카드 두 칸이 좁아져서 그 두 숫자를 골랐어요." + REAL + FONTN)

# ---------- compare with 61-63 ----------
o = [sec("compare")] + head("앞에서 배운 것과 비교", "8~10강의 속성을 그대로 쓰고, 11강은 언제 켤지를 정해요", CSSC)
CP = [("8강", "max-width: 720px", "넓어지지 않게 한계를 정해요", "모든 창에서 같아요", GRAY),
      ("9강", "flex-direction: row", "가로로 놓아요", "모든 창에서 같아요", GRAY),
      ("10강", "repeat(3, 1fr)", "칸을 3개로 나눠요", "모든 창에서 같아요", GRAY),
      ("11강", "@media (width >= 900px) { ... }", "위의 값을 창 폭에 따라 바꿔요", "900px 이상에서만", CSSC)]
for j, h_ in enumerate(["챕터", "예", "하는 일", "언제 켜져요"]):
    o.append(p(f"position:absolute;left:{[96, 250, 960, 1500][j]}px;top:220px;font-size:26px;font-weight:700;color:{GRAY}", h_))
for i, (ch, ex, d, wh, c_) in enumerate(CP):
    y = 280 + i * 140
    at_ = rise(1 if i < 3 else 2)
    o.append(f'<div{at_} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;border-top:2px solid {LINE};{"background:#EAF0FB;" if i == 3 else ""}"></div>')
    o.append(p(f"position:absolute;left:110px;top:{y + 36}px;font-family:{MONO};font-size:34px;font-weight:700;color:{c_}", ch, at_))
    o.append(p(f"position:absolute;left:250px;top:{y + 38}px;font-family:{MONO};font-size:28px;font-weight:700;color:{c_ if i == 3 else INK};white-space:nowrap", e(ex), at_))
    o.append(p(f"position:absolute;left:960px;top:{y + 38}px;font-size:28px;color:{INK};white-space:nowrap", e(d), at_))
    o.append(p(f"position:absolute;left:1500px;top:{y + 38}px;font-size:28px;font-weight:700;color:{c_};white-space:nowrap", e(wh), at_))
o.append(caption("@media 안에서는 새 속성을 배우지 않았어요. 아는 속성을 언제 켤지만 정했어요.", 960, 3))
W("compare", o, "앞 챕터와 비교해 봐요. 8강의 max-width, 9강의 flex-direction, 10강의 grid 칸 나누기는 모두 창 폭과 상관없이 늘 같은 값이었어요. 11강의 @media는 새로운 모양을 만드는 속성이 아니라, 이미 아는 속성을 어느 창 폭에서 켤지 정하는 상자예요. 그래서 @media 안에 들어간 규칙은 모두 8강에서 10강까지 본 것들이에요. 새로 배운 속성은 단위와 viewport 줄뿐이에요.")

# ---------- errors ----------
def errframe(sid, title, code, notes_unused=None, edw=760, fs=28, start=1):
    o = [sec(sid)] + head("자주 나는 오류와 함정", title, RED)
    ed = Ed(96, 196, edw, code, fname="style.css", fs=fs, start=start, tid="ed-" + sid, lh=1.45, folder="profile")
    o.append(ed.html())
    return o, ed


# no viewport line
o = [sec("e-novp")] + head("자주 나는 오류와 함정", "@media를 다 썼는데 휴대폰에서 컴퓨터 화면이 작게 나와요", RED)
HD2 = ["<head>", '  <meta charset="UTF-8" />', "  <title>김하늘의 프로필</title>", '  <link rel="stylesheet" href="style.css" />', "</head>"]
ed = Ed(96, 196, 820, HD2, fname="index.html", fs=27, nums=[3, 4, 5, 6, 7], tid="ed-novp", lh=1.5, folder="profile", lang="html")
o.append(ed.html())
o.append(f'<div{rise(1)} style="position:absolute;left:{ed.left + ed.gut}px;top:{ed.ly(2) - 3:.0f}px;width:680px;height:6px;border-radius:3px;background:{RED}"></div>')
o.append(p(f"position:absolute;left:96px;top:{196 + ed.h + 30}px;width:820px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "휴대폰이 980px로 그리니까 (width >= 900px)가 참이 돼서 컴퓨터 모양이 켜져요.", rise(2)))
o.append(fix(96, 760, "(viewport 줄 없음)", '<meta name="viewport" ... />', 3, 26, 1000))
pn = Phone(1220, 196, 380, 800, "err-novp", 0, tid="ph-novp")
o.append(pn.html())
o.append(caption("오류 메시지는 없어요. F12 기기 툴바에서는 멀쩡해 보일 수도 있으니 진짜 휴대폰으로도 열어 봐요.", 960, 4, 96, 1100))
W("e-novp", o, "@media 규칙을 다 넣었는데 휴대폰에서 컴퓨터 모양이 작게 보이면 head에 viewport 줄이 있는지 봐요. 줄이 없으면 휴대폰은 980px 넓이로 그리고, 980은 900 이상이라 컴퓨터 규칙이 켜져요. 오른쪽은 완성한 style.css에서 viewport 줄만 뺀 화면이에요. 카드 세 칸과 aside가 그대로 나와요. 오류 메시지는 없어요. head에 viewport 줄을 넣으면 고쳐져요." + REAL + PHN + FONTN)

# order
EO = ["@media (width >= 900px) {", "  .cards {", "    grid-template-columns: repeat(3, 1fr);", "  }", "}", "", "...", ".cards {", "  display: grid;", "  grid-template-columns: 1fr;", "  gap: 16px;", "}"]
o, ed = errframe("e-order", "@media를 맨 위에 쓰면 컴퓨터에서도 안 바뀌어요", EO, fs=26, edw=800)
bw = round(tw(EO[2], 26)) + 16
o.append(box(1, round(ed.left + ed.gut) - 6, round(ed.ly(0)), bw, round(5 * 26 * 1.45), OR, 5, 8))
o.append(box(2, round(ed.left + ed.gut) - 6, round(ed.ly(7)), bw, round(5 * 26 * 1.45), RED, 5, 8))
o.append(at(ed.left + ed.gut + 300, ed.ly(4) - 2, chip("위: 3칸", OR, "#FFFFFF", 24), fade(1)))
o.append(at(ed.left + ed.gut + 300, ed.ly(11) - 2, chip("아래: 1칸이 이겨요", RED, "#FFFFFF", 24), fade(2)))
be = Br(940, 196, 880, 740, "err-order-1280", PROF, 1180, tid="br-eo", cw=1280)
o.append(be.html())
o.append(at(940 + 880 - 220, 210 + 62, wchip("창 1280px", RED, "#FFFFFF", 26)))
o.append(fix(96, 870, "@media를 위에", "@media는 기본 규칙 아래에", 3, 26, 840))
W("e-order", o, "@media를 style.css 맨 위에 적으면 넓은 창에서도 카드가 한 칸이에요. 조건은 참이라 3칸 규칙이 켜지긴 해요. 그런데 아래에 기본 규칙 .cards 1fr이 또 있어서, 7강에서 배운 대로 나중에 적은 규칙이 이겨요. 오류 메시지는 없어요. @media 묶음은 늘 기본 규칙보다 아래, 파일 맨 끝에 둬요. 오른쪽 창은 공부 일기 카드까지 내려서 찍었어요." + REAL + FONTM)

# unit
EU = ["@media (width >= 600px) {", "  ...", "}", "@media (width >= 900) {", "  .cards {", "    grid-template-columns: repeat(3, 1fr);", "  }", "  ...", "}"]
o, ed = errframe("e-unit", "숫자에 px를 빼면 그 @media가 통째로 꺼져요", EU, fs=26, edw=800)
l3 = EU[3]
o.append(ring(1, round(ed.cx(3, l3[:l3.index("900")]) - 8), round(ed.ly(3)), round(tw("900)", 26)) + 16, 42, RED, 5))
o.append(fix(96, 700, "(width >= 900)", "(width >= 900px)", 2, 28, 820))
be = Br(940, 196, 880, 740, "err-unit-1280", PROF, 1120, tid="br-eu", cw=1280)
o.append(be.html())
o.append(at(940 + 880 - 220, 210 + 62, wchip("창 1280px", RED, "#FFFFFF", 26)))
ce = re.search(r'"\.cards":\{"cols":"([^"]+)"', log("err-unit-1280")).group(1).split()
o.append(p(f"position:absolute;left:96px;top:800px;width:820px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", f"1280px 창인데 카드가 {len(ce)}칸이고 aside가 아래로 내려갔어요. 600px 규칙만 켜진 모양이에요.", rise(3)))
W("e-unit", o, "넓은 창인데 600px 모양에서 멈추면 900 뒤에 px가 있는지 봐요. 길이에는 단위가 꼭 필요해요. 단위가 없으면 브라우저가 그 조건을 읽지 못하고 그 @media 상자를 통째로 꺼요. 오류 메시지는 없어서 화면만 보고 찾아야 해요. 오른쪽은 1280px 창인데도 카드가 두 칸이고 aside가 맨 아래로 내려간 화면이에요." + REAL + FONTM)

# reversed
ER = ["@media (width <= 900px) {", "  .cards {", "    grid-template-columns: repeat(3, 1fr);", "  }", "  ...", "}"]
o, ed = errframe("e-reverse", "부등호를 거꾸로 쓰면 좁은 창에서 3칸이 켜져요", ER, fs=26, edw=800)
l0 = ER[0]
o.append(ring(1, round(ed.cx(0, l0[:l0.index("<=")]) - 6), round(ed.ly(0)), round(tw("<=", 26)) + 12, 42, RED, 5))
o.append(fix(96, 560, "(width <= 900px)", "(width >= 900px)", 2, 28, 820))
r7 = Br(940, 196, 420, 600, "err-reverse-700", PROF, 1120, tid="br-er7", cw=700)
r12 = Br(1400, 196, 420, 600, "err-reverse-1280", PROF, 566, tid="br-er12", cw=1280)
o.append(r7.html())
o.append(r12.html())
o.append(at(940, 820, wchip("창 700px: 좁은데 카드 3칸", RED, "#FFFFFF", 24)))
o.append(at(1400, 820, wchip("창 1280px: 넓은데 카드 2칸", RED, "#FFFFFF", 24)))
o.append(p(f"position:absolute;left:96px;top:680px;width:820px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", ">=는 이상(넓을 때), <=는 이하(좁을 때)예요. 휴대폰 먼저로 쓰면 늘 >=예요.", rise(3)))
W("e-reverse", o, "부등호 방향을 거꾸로 쓰면 넓은 창과 좁은 창의 모양이 뒤바뀌어요. width <= 900px은 900px 이하, 좁을 때 켜지는 조건이에요. 그래서 700px 창에서 3칸과 aside가 켜져 찌그러지고, 1280px 창에서는 600px 규칙만 남아 2칸이에요. 휴대폰 먼저로 쓰면 아래에 더하는 규칙은 늘 넓을 때라서 >=만 써요. 옛 모양으로 바꿔 읽으면 min-width가 >=, max-width가 <=예요. 두 창 모두 공부 일기 카드가 보이게 내려서 찍었어요." + REAL + FONTM)

# ---------- real: profile at three widths ----------
o = [sec("x-profile")] + head("실제 상황", "프로필 페이지 하나가 세 화면에 맞게 바뀌어요", CSSC)
xp = Phone(96, 196, 360, 740, "s5-phone", 0, tid="xp-ph")
o.append(xp.html())
xt = Br(500, 196, 560, 740, "s5-700-full", PROF, 0, tid="xp-tb", cw=700)
o.append(xt.html().replace('id="xp-tb"', f'id="xp-tb"{rise(1)}', 1))
xc = Br(1100, 196, 720, 740, "s5-1280-full", PROF, 0, tid="xp-pc", cw=1280)
o.append(xc.html().replace('id="xp-pc"', f'id="xp-pc"{rise(2)}', 1))
for (x, w_, t_, c_, od) in [(96, 360, "휴대폰: 기본 규칙", PH, 0), (500, 560, "700px: + 600px 규칙", TB, 1), (1100, 720, "1280px: + 900px 규칙", PC, 2)]:
    o.append(at(x, 952, wchip(t_, c_, "#FFFFFF", 24), rise(od) if od else ""))
W("x-profile", o, "수업 과제 프로필 페이지를 세 화면에서 연 모습이에요. 휴대폰에서는 기본 규칙만 켜져서 사진 아래 글, 카드 한 장씩, 그 아래 aside 순서로 쌓여요. 700px에서는 600px 규칙이 더해져 사진과 글이 나란히 놓이고 카드가 두 칸이에요. 1280px에서는 900px 규칙까지 켜져서 10강과 같은 모양이에요. HTML은 head의 viewport 한 줄만 더했고, 나머지는 style.css 맨 아래 규칙이에요. 전체 파일은 examples/profile/style.css에 있어요." + REAL + PHN + FONTN)

# ---------- real: cafe span 2 trap ----------
o = [sec("x-span")] + head("실제 상황", "카페 하루의 span 2 카드는 @media 안으로 옮겨요", CSSC)
t1 = Phone(96, 196, 360, 820, "cafe-trap-phone", B["cafe-trap-phone"]["menu"][0][1] - 80, tid="xs-a")
t2 = Phone(500, 196, 360, 820, "cafe-phone", B["cafe-phone"]["menu"][0][1] - 80, tid="xs-b", attrs=rise(3))
o.append(t1.html())
o.append(t2.html())
tc = re.search(r'"\.menu-list":\{"cols":"([^"]+)"', log("cafe-trap-phone")).group(1).split()
TL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stages/cafe-trap.css")).read().split("\n")
FL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stages/cafe-s1.css")).read().split("\n")
SP = [".menu-list {", "  ...", "  grid-template-columns: 1fr;", "  ...", "}", ".pick {", "  grid-column: span 2;", "}"]
ed = Ed(940, 196, 880, SP, fname="style.css", fs=28, nums=[TL.index(".menu-list {") + 1, "", TL.index(".menu-list {") + 3, "", TL.index(".menu-list {") + 5] + [TL.index(".pick {") + k for k in (1, 2, 3)], gutter=78, tid="ed-sp", lh=1.35, folder="cafe-site")
o.append(ed.html())
o.append(ring(1, round(ed.cx(6, "  ")) - 8, round(ed.ly(6)), round(tw("grid-column: span 2;", 28)) + 16, 42, RED, 5))
o.append(p(f"position:absolute;left:940px;top:{196 + ed.h + 24}px;width:880px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", f"칸이 1개인데 2칸을 차지하라고 하니 grid가 칸을 하나 더 만들어요. 메뉴 칸이 {round(float(tc[0][:-2]))}px와 {round(float(tc[1][:-2]))}px로 어긋나요.", rise(2)))
SP2 = ["@media (width >= 600px) {", "  ...", "  .pick {", "    grid-column: span 2;", "  }", "}"]
ed2 = Ed(940, 196 + ed.h + 140, 880, SP2, fname="style.css", fs=26, nums=[FL.index("@media (width >= 600px) {") + 1, ""] + [FL.index("  .pick {") + k for k in (1, 2, 3)] + [FL.index("  .pick {") + 4], gutter=92, tid="ed-sp2", lh=1.35, folder="cafe-site", attrs=rise(3))
o.append(ed2.html())
W("x-span", o, "카페 하루는 10강에서 오늘의 추천 카드에 grid-column span 2를 줘서 두 칸을 차지하게 했어요. 휴대폰 먼저로 메뉴 칸을 1fr 하나로 바꾸면 문제가 생겨요. 칸이 하나뿐인데 두 칸을 차지하라고 하니 grid가 보이지 않는 칸을 하나 더 만들어요. 그래서 왼쪽처럼 메뉴 칸이 122px와 204px로 폭이 어긋나고, 좁은 왼쪽 칸에서는 아메리카노와 초코라테 이름이 두 줄로 끊겨요. 오류 메시지는 없어요. span 2 규칙을 600px 이상 @media 안으로 옮기면 휴대폰에서는 한 칸, 넓은 창에서만 두 칸을 차지해요. 가운데가 고친 화면이에요." + REAL + PHN + FONTN)

# ---------- real: cafe three widths ----------
o = [sec("x-cafe")] + head("실제 상황", "카페 하루도 같은 두 숫자로 맞췄어요", CSSC)
cp = Phone(96, 196, 360, 740, "cafe-phone", 0, tid="xc-ph")
o.append(cp.html())
ct = Br(500, 196, 560, 740, "cafe-700", CAFE_URL, 0, tid="xc-tb", cw=700)
o.append(ct.html().replace('id="xc-tb"', f'id="xc-tb"{rise(1)}', 1))
cc = Br(1100, 196, 720, 740, "cafe-1280", CAFE_URL, 0, tid="xc-pc", cw=1280)
o.append(cc.html().replace('id="xc-pc"', f'id="xc-pc"{rise(2)}', 1))
hx, hy, hw, hh = cp.box(B["cafe-phone"]["header"][0])
o.append(box(3, round(hx), round(hy), round(hw), round(hh), PH, 5, 10))
hx, hy, hw, hh = ct.box(B["cafe-700"]["header"][0])
o.append(box(3, round(hx), round(hy), round(hw), round(hh), TB, 5, 10))
for (x, w_, t_, c_, od) in [(96, 360, "휴대폰: 이름 아래 메뉴", PH, 0), (500, 560, "700px: 머리 한 줄, 메뉴 2칸", TB, 1), (1100, 720, "1280px: 3칸 + 행사 안내", PC, 2)]:
    o.append(at(x, 952, wchip(t_, c_, "#FFFFFF", 24), rise(od) if od else ""))
W("x-cafe", o, "카페 하루 첫 페이지도 프로필과 같은 600과 900으로 맞췄어요. 9강에서 header를 flex와 space-between으로 이름 왼쪽, 메뉴 오른쪽에 놓았는데, 휴대폰에서는 좁아서 flex-direction column으로 이름 아래에 메뉴를 놓아요. 600px부터는 다시 한 줄이고 메뉴는 두 칸, 오늘의 추천은 두 칸을 차지해요. 900px부터 세 칸과 오른쪽 행사 안내예요. 전체 규칙은 examples/cafe-site/style.css에 있어요." + REAL + PHN + FONTN)

# ---------- closing ----------
o = [sec("trouble")] + head("정리", "막히면 이 표를 봐요", CSSC)
TR = [("휴대폰에서 페이지가 통째로 작아요", "viewport 줄이 없어요", '<meta name="viewport" ...>'), ("그림이 화면 밖으로 나가요", "그림 폭이 화면보다 넓어요", "img { max-width: 100%; }"), ("휴대폰에서 옆으로 밀려요", "세 칸이나 260px 열이 그대로예요", "기본 열은 1fr 하나로"),
      ("넓은 창인데 @media가 안 먹어요", "@media가 기본 규칙보다 위에 있어요", "@media는 맨 아래"), ("한 @media만 통째로 안 켜져요", "숫자에 단위가 빠졌어요", "(width >= 900px)"),
      ("좁은 창과 넓은 창이 뒤바뀌어요", "부등호가 거꾸로예요", "휴대폰 먼저는 >="), ("휴대폰에서 칸이 둘로 찌그러져요", "1칸 grid에 span 2가 남았어요", "span은 @media 안에")]
for j, h_ in enumerate(["이렇게 보이면", "이래서예요", "이렇게 고쳐요"]):
    o.append(p(f"position:absolute;left:{[96, 700, 1300][j]}px;top:200px;font-size:28px;font-weight:700;color:{GRAY}", h_))
for i, (a, b, c) in enumerate(TR):
    y = 250 + i * 98
    o.append(f'<div{rise(1)}{DELAY(i * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:88px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 26}px;width:580px;font-size:29px;font-weight:700;color:{RED};word-break:keep-all", e(a), rise(1) + DELAY(i * 80)))
    o.append(p(f"position:absolute;left:700px;top:{y + 26}px;width:570px;font-size:28px;color:{INK};word-break:keep-all", e(b), rise(1) + DELAY(i * 80)))
    o.append(p(f"position:absolute;left:1300px;top:{y + 26}px;width:520px;font-family:{MONO};font-size:26px;font-weight:700;color:{GR};word-break:keep-all", e(c), rise(1) + DELAY(i * 80)))
W("trouble", o, "막히면 이 표를 봐요. 모두 오류 메시지 없이 화면만 이상한 경우예요. 휴대폰에서 페이지가 통째로 작으면 viewport 줄을 봐요. 그림이 화면 밖으로 나가면 그림에 max-width 100%를 줘요. 페이지가 옆으로 밀리면 칸을 봐요. 260px 열이나 카드 세 칸은 max-width로는 줄지 않아서, 기본 규칙의 열을 1fr 하나로 바꾸고 여러 칸은 @media 안에 둬요. 넓은 창에서 @media가 안 먹으면 순서를, 한 묶음만 안 켜지면 단위를, 모양이 뒤바뀌면 부등호를 봐요. 휴대폰에서 칸이 둘로 찌그러지면 span이 남았는지 봐요. 그리고 F12 기기 툴바로 폭을 바꿔 가며 확인해요.")

o = [sec("recap")] + head("정리", "오늘 쓴 것을 언제 쓰는지 한 장에 모았어요", CSSC)
RC = [("viewport 줄", PH, "휴대폰이 기기 폭으로 그리게 해요", '<meta name="viewport" ...>'), ("max-width: 100%", TB, "그림이 칸보다 커지지 않아요", "img { max-width: 100%; }"),
      ("rem", PH, "글자 크기. 브라우저 설정을 따라가요", "font-size: 1.25rem;"), ("vh", PC, "창 높이를 따라가는 띠", "min-height: 50vh;"),
      ("@media", CSSC, "창 폭에 따라 규칙을 켜요", "@media (width >= 600px) { }"), ("auto-fit", OR, "@media 없이 카드 칸 수 바꾸기", "repeat(auto-fit, minmax(200px, 1fr))")]
for i, (k, c, d, ex) in enumerate(RC):
    y = 206 + i * 122
    o.append(f'<div{rise(1)}{DELAY(i * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:104px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:300px;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(k))
             + p(f"flex:1;font-size:29px;color:{INK};word-break:keep-all", e(d))
             + p(f"width:700px;font-family:{MONO};font-size:26px;font-weight:700;color:{c};background:#FFFFFF;border:2px solid {LINE};border-radius:10px;padding:8px 18px;white-space:nowrap", e(ex)) + '</div>')
o.append(caption("다음 12강에서는 지금까지 쌓은 style.css를 정리하고 마우스를 올렸을 때 모양을 더해 페이지를 완성해요.", 975, 2))
W("recap", o, "오늘 쓴 것을 언제 쓰는지 정리해요. viewport 줄은 HTML마다 head에 한 번 넣어요. 그림에는 max-width 100%, 글자 크기에는 rem, 첫 화면 띠 높이에는 vh를 써요. 창 폭에 따라 칸 수나 배치를 바꿀 때는 @media를 기본 규칙 아래에 적어요. 카드처럼 같은 것을 늘어놓을 때는 auto-fit도 쓸 수 있어요. 다음 12강에서는 7강부터 쌓아 온 style.css를 정리하고 페이지를 완성해요.")

o = [sec("cheatsheet")] + head("한 장 요약", "휴대폰 먼저 쓰는 CSS 뼈대", CSSC)
SHEET = ["/* 1. 기본 규칙: 휴대폰 */", "img {", "  max-width: 100%;", "  height: auto;", "}", ".cards {", "  display: grid;", "  grid-template-columns: 1fr;", "}", "",
         "/* 2. 태블릿 */", "@media (width >= 600px) {", "  .cards {", "    grid-template-columns: repeat(2, 1fr);", "  }", "}", "",
         "/* 3. 컴퓨터 */", "@media (width >= 900px) {", "  .cards {", "    grid-template-columns: repeat(3, 1fr);", "  }", "}"]
ed = Ed(96, 190, 940, SHEET, fname="style.css", fs=23, nums=list(range(1, len(SHEET) + 1)), tid="ed-sheet", lh=1.3, folder="profile", h=830)
o.append(ed.html())
HD3 = ['<meta name="viewport"', '  content="width=device-width, initial-scale=1.0" />']
ed3 = Ed(1090, 190, 730, HD3, fname="index.html", fs=21, nums=[4, 5], tid="ed-sheet2", lh=1.5, folder="profile", lang="html")
o.append(ed3.html())
o.append(p(f"position:absolute;left:1090px;top:{190 + ed3.h + 20}px;width:730px;font-size:26px;color:{SUB}", "head에 늘 넣는 한 줄", ""))
for i, (k, v, c_) in enumerate([("@media는", "기본 규칙 아래에", CSSC), ("조건은", "(width >= 숫자px)", PH), ("숫자는", "내용이 깨지는 폭", TB), ("확인은", "F12 기기 툴바", PC)]):
    o.append(f'<div style="position:absolute;left:1090px;top:{480 + i * 110}px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:180px;font-size:30px;color:{INK}", e(k)) + p(f"font-family:{MONO if '(' in v else SANS};font-size:30px;font-weight:700;color:{c_}", e(v)) + '</div>')
W("cheatsheet", o, "오늘 쓴 규칙을 복사해서 쓸 수 있게 한 장에 모았어요. 새 페이지를 만들면 head에 viewport 줄을 넣고, style.css는 휴대폰 모양부터 써요. 그 아래 600px과 900px @media에 바꿀 것만 더해요. 숫자는 이 페이지에 맞춘 값이라 내 페이지가 깨지는 폭을 F12 기기 툴바로 찾아서 바꿔요.")

# ---------- order and toc ----------
want = ["cover", "toc", "setup", "why", "why2", "big", "smallest",
        "viewport", "devtools",
        "units", "img", "percent", "rem", "em", "vh", "units-pick",
        "anatomy", "mobile-first", "range", "phone-base", "at600", "at900", "autofit", "breakpoint", "compare",
        "e-novp", "e-order", "e-unit", "e-reverse",
        "x-profile", "x-span", "x-cafe", "trouble", "recap", "cheatsheet"]
assert sorted(want) == sorted(ORDER), (set(want) ^ set(ORDER))
ORDER[:] = want
SECTIONS.update({"intro": {"description": "들어가기", "start": "cover"}, "p1": {"description": "왜 필요한가와 큰 그림", "start": "why"}, "p2": {"description": "viewport와 기기 툴바", "start": "viewport"},
                 "p3": {"description": "크기 단위", "start": "units"}, "p4": {"description": "미디어 쿼리", "start": "anatomy"}, "p5": {"description": "오류와 함정", "start": "e-novp"},
                 "p6": {"description": "실제 상황", "start": "x-profile"}, "end": {"description": "정리", "start": "trouble"}})
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [("Lightbulb", BL, "왜 필요한가와 큰 그림", "why", "smallest"), ("Archive", OR, "viewport와 기기 툴바", "viewport", "devtools"), ("Code", PUR, "크기 단위", "units", "units-pick"),
          ("Book", TEAL, "미디어 쿼리", "anatomy", "compare"), ("Warning", RED, "오류와 함정", "e-novp", "e-reverse"), ("Star", GR, "실제 상황", "x-profile", "x-cafe")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.3;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b) in enumerate(parts_):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    t.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{page[a]}–{page[b]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["setup"]}쪽은 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 휴대폰으로 연 10강 페이지가 왜 깨지는지와 큰 그림을 보고, 2파트에서 viewport 줄과 F12 기기 툴바를 배워요. 3파트는 %, rem, em, vh 같은 크기 단위, 4파트는 @media로 휴대폰 먼저 쓰는 법이에요. 5파트는 화면만 이상한 오류 넷, 6파트는 프로필과 카페 하루를 세 화면에 맞춰 완성해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-20T09:00:00Z"}, "lists": "css", "title": "반응형 화면 만들기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
