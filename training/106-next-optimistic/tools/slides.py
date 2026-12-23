# Slides of deck 106, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기: useTransition", "4. 먼저 보여 주기: useOptimistic"
ADMIN = "localhost:3000/admin"
PORT = " 캡처는 같은 컴퓨터의 다른 포트에서 띄웠고, 주소는 실습과 같은 localhost:3000으로 적었어요."


def C(s):
    """TSX colors for a code fragment (fresh JS state)."""
    return TSX().line(s)


def tx(x1, x2, unit, ms):
    return x1 + (x2 - x1 - 20) * ms / unit


def vmark(x, y1, y2, text, color, order=None, top=True, fs=22, side=False):
    """A dashed upright line at a moment of the time line, with its label above (or below)."""
    at = fade(order) if order else ""
    s = (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
         f'<path d="M{x:.0f},{y1:.0f} L{x:.0f},{y2:.0f}" stroke="{color}" stroke-width="4" stroke-dasharray="10 8" fill="none"/></svg>')
    if not text:
        return s
    if side:
        return s + p(f"position:absolute;left:{x + 14:.0f}px;top:{y2 - fs * 1.5 - 6:.0f}px;font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", text, at)
    ty = y1 - fs - 14 if top else y2 + 8
    return s + p(f"position:absolute;left:{x:.0f}px;top:{ty:.0f}px;transform:translateX(-50%);font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", text, at)


def lane(x, y, text, color, fs=22):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:250px;font-size:{fs}px;font-weight:700;line-height:1.3;color:{color};word-break:keep-all", text)


def tline(scene, needle):
    return next(homepath(l) for l in SC[scene]["dev"].split("\n") if needle in l)


def termw(x, y, w, lines, fs=21, title="터미널 · npm run dev", attrs=""):
    return term(x, y, w, trunc(rows_of(lines), w, fs), fs, title, attrs)


def word_x(term_x, text, word, fs):
    """x of a word inside a terminal line (24 px padding)."""
    return term_x + 24 + tw(text[:text.index(word)], fs)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 13강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:84px;font-weight:900;line-height:1.3;color:#F6F5F1">낙관적 업데이트<br>(useOptimistic)</h1>',
       '<p style="width:880px;font-size:36px;line-height:1.45;color:#BFC6D4;word-break:keep-all">품절 버튼을 누른 순간 바꿔 보여 주고,<br>저장은 서버 답이 오면 맞춰요</p>']
CY = 250
for k, (shot, when, c) in enumerate([("opt_0", "누르기 전", "#AEB9C9"), ("opt_1", "0.30초 · 누르자마자", "#6FD3DB"), ("opt_2", "2.60초 · 서버 답 뒤", "#7FA6F2")]):
    h_, hh = frame(1150, CY + k * 210, 660, shot, 1, when, c, 2 + k, fs=28)
    cov.append(h_)
W("cover", cov, "오늘은 12강까지 만든 next-cafe의 관리 화면에 품절 버튼을 달아요. 버튼은 폼이 아니라서 onClick 안에서 Server Action을 불러요. 서버가 느리면 눌러도 한참 그대로인 문제를 useTransition과 useOptimistic으로 풀어요. 오른쪽 세 줄은 끝 모양 버튼으로 라떼의 품절을 눌렀을 때 실제로 찍은 화면이에요. 누르자마자 판매 중으로 바뀌고 저장하는 중이 떴다가, 서버 답이 오면 저장하는 중만 사라져요. 이 덱은 수업 내용을 복습하도록 정리했어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Node.js 26.14.0이에요." + SHOT + DLY)
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "12강의 관리 화면에는 품절이 글자로만 있어요")
bw = Browser(96, 210, 860, "s105", url=ADMIN, h_css=470, tid="b105")
o.append(bw.html())
L105 = F("105:app/admin/page.tsx")
e1 = ed("app/admin/page.tsx", L105[18:28], 19, 1010, 210, 814, 22, tid="ed105")
o.append(e1.html())
i26 = e1.find("m.soldOut &&")
o.append(e1.lsp(1, i26, bar=PROPS))
o.append(tag(1010, e1.top + e1.h + 46, "soldOut이 true일 때만 빨간 글자를 그려요", PROPS, 1, 26, lead=False))
rx, ry, rw, rh = bw.rect((288, 292, 36, 26), 4)
o.append(cursor(2, rx + rw / 2, ry + rh / 2))
o.append(ring(3, rx, ry, rw, rh, RED, 5))
o.append(tag(rx + rw + 44, ry + rh / 2, "눌러도 아무 일이 없어요", RED, 3, 28))
o.append(caption(bw.top + bw.h + 40, "판매 중으로 되돌리려면 menus.json 파일을 열어 직접 고쳐야 해요", 4, FILEC, 28, w=860))
W("why", o, "12강까지 만든 /admin이에요. 위에는 메뉴 추가 폼이 있고, 아래 목록에는 라떼 옆에 품절 글자만 있어요. 오른쪽 코드처럼 soldOut이 true일 때만 빨간 글자를 그리니, 판매 중인 메뉴 옆은 비어 있고 품절 글자는 눌러도 아무 일이 없어요. 라떼가 다시 들어왔을 때 판매 중으로 돌리려면 data/menus.json을 열어 soldOut을 고쳐야 해요. 오늘은 이 자리를 눌러서 바꾸는 버튼으로 만들어요." + SHOT + PORT)

# why2: the plain button waits for the server
o = [sec("why2")] + head(P1, "버튼으로 바꿨더니, 눌러도 2.4초 동안 그대로예요")
FW = 800
y = 214
ids = []
for k, (shot, when, c) in enumerate([("naive_0", "0초 · 라떼의 품절을 눌러요", INK), ("naive_1", "1.00초", INK), ("naive_2", "2.60초", PROPS)]):
    h_, hh = frame(96, y, FW, shot, 1, when, c, None if k == 0 else 1 + k, tid=f"n{k}")
    o.append(h_)
    ids.append((y, hh))
    y += hh + 34
s_ = rscale(FW)
o.insert(len(o), cursor(1, 96 + (314 - RX0) * s_, ids[0][0] + 44 + 30 * s_))
NA = ev_t("naive")
o.append(p(f"position:absolute;left:1000px;top:226px;font-size:28px;font-weight:700;color:{SUB}", "버튼이 바뀐 때"))
o.append(p(f"position:absolute;left:1000px;top:270px;font-size:120px;font-weight:900;line-height:1.45;color:{PROPS}", f"{NA / 1000:.2f}초", COUNT(4, 1400)))
NL = dev("naive")
tt_, th_, tl_ = termw(1000, 520, 824, NL, 20, attrs=rise(4))
o.append(tt_)
pl = next(k for k, l in enumerate(NL) if "POST /admin" in l)
xw = word_x(1000, NL[pl], "2.3s", 20)
o.append(box(5, xw - 6, tl_(pl) - 17, tw("2.3s", 20) + 12, 34, SRV, 4, 8))
o.append(tag(1000, 520 + th_ + 46, "서버가 2초 기다리고 저장한 뒤에야 답이 와요", SRV, 5, 26, lead=False))
W("why2", o, "12강의 품절 글자를 버튼으로 바꾸고 눌러 봤어요. 버튼은 서버 컴포넌트가 넘긴 soldOut 값을 그대로 그리고, 누르면 Server Action으로 menus.json을 고쳐요. 실습에서는 느린 서버를 흉내 내려고 Server Action에 2초 지연을 넣었어요. 0초에 라떼의 품절을 눌렀는데 1초가 지나도 그대로이고, " + f"{NA / 1000:.2f}초가 되어서야 판매 중으로 바뀌었어요. 터미널에는 POST /admin 200 in 2.3s가 찍혀요. 2초를 기다리고 파일을 고치고 새 목록을 그리는 데 그만큼 걸렸고, 브라우저는 그 답을 받은 뒤에야 버튼을 바꿔요. 그동안 화면에는 아무 표시가 없어요." + SHOT + TERM + DLY + PORT)

# why3: a second click undoes the first
o = [sec("why3")] + head(P1, "안 눌린 줄 알고 한 번 더 누르면, 라떼는 끝까지 품절이에요")
FW = 760
y = 214
for k, (shot, when) in enumerate([("naive2_1", "1.20초"), ("naive2_2", "3.20초"), ("naive2_3", "5.20초")]):
    h_, hh = frame(96, y, FW, shot, 1, when, PROPS, 1 + k)
    o.append(h_)
    y += hh + 30
o.append(tag(96, y + 30, "0초와 0.7초에 두 번 눌렀는데, 화면은 내내 품절이에요", PROPS, 3, 26, lead=False))
# requests on a time line, right
X1, X2, UNIT = 960, 1824, 5200
AY = 560
o.append(axis(X1, X2, AY, [(0, "0초"), (2000, "2초"), (4000, "4초"), (5200, "5.2초")], 4, unit_ms=UNIT))
R1, R2 = req("naive2", 0), req("naive2", 1)
o.append(lane(X1, 236, "보낸 요청", SRV))
o.append(bar(tx(X1, X2, UNIT, R1["start"]), tx(X1, X2, UNIT, R1["end"]), 290, 54, SRV, f"첫 번째 POST {sec_(R1['start'])}~{sec_(R1['end'])}", 4))
o.append(bar(tx(X1, X2, UNIT, R2["start"]), tx(X1, X2, UNIT, R2["end"]), 360, 54, SRV, f"두 번째 POST {sec_(R2['start'])}~", 4, attrs=DELAY(300)))
o.append(vmark(tx(X1, X2, UNIT, 700), 440, AY - 14, "0.7초에 또 누름", INK, 4, fs=22, side=True))
JL = F("data/menus.json")
cj, cjh, cjl = code_card(X1, 640, 864, [C(JL[2].replace(' , "image": "/images/latte.jpg"}', ' … }'))], 22, rise(5), title="menus.json", lang="{ }", path="5.2초 뒤 data › menus.json")
o.append(cj)
o.append(tag(X1, 640 + cjh + 44, "판매 중으로 바꾸려다 처음과 같은 품절로 끝나요", FILEC, 5, 26, lead=False))
W("why3", o, "버튼이 2초 넘게 그대로라서 안 눌린 줄 알고 0.7초에 한 번 더 눌렀어요. Next.js는 한 화면에서 Server Action을 한 번에 하나씩 보내서, 두 번째 요청은 첫 답이 온 " + f"{sec_(R2['start'])}에 출발했어요. 서버는 두 번 다 저장했으니 라떼는 판매 중이 됐다가 다시 품절이 돼서, menus.json은 처음과 같은 soldOut: true로 끝났어요. 이번 실행에서 화면은 첫 답이 와도 바뀌지 않았고, 5.2초 동안 내내 품절이었어요. 점장이 판매 중으로 바꾸려던 라떼가 그대로 품절이에요. 오른쪽 막대는 Chromium이 그때 보낸 두 요청의 시작과 끝이에요." + SHOT + DLY)

# big picture
o = [sec("big")] + head(P1, "먼저 바꿔 보여 주고, 서버 답이 오면 맞춰요")
COLS = [(96, "누른 순간", "0초", OPT), (700, "기다리는 동안", "0초 ~ 2초", PEND), (1304, "서버 답이 오면", "2초 뒤", SRV)]
for k, (x, t1, t2, c) in enumerate(COLS):
    o.append(p(f"position:absolute;left:{x}px;top:214px;font-size:34px;font-weight:900;color:{c}", t1, rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:264px;font-family:{MONO};font-size:24px;color:{SUB}", t2, rise(1 + k)))
o.append(arrow(96, 330, 1824, 330, GRAY, 1, 4, 16, wipe=True))
W1 = 540
h_, hh = row_img("opt_1", 1, 96, 380, W1, attrs=rise(1))
o.append(h_)
s1 = rscale(W1)
o.append(rbox(1, 96, 380, W1, "판매 중", OPT))
o.append(tag(96, 380 + hh + 50, "useOptimistic이 준 값으로 판매 중을 그려요", OPT, 1, 26, lead=False, w=540))
h_, hh = row_img("opt_1", 1, 700, 380, W1, attrs=rise(2))
o.append(h_)
o.append(rbox(2, 700, 380, W1, "저장하는 중", PEND))
o.append(tag(700, 380 + hh + 50, "isPending이 true라서 저장하는 중을 띄워요", PEND, 2, 26, lead=False, w=540))
o.append(p(f"position:absolute;left:1304px;top:370px;font-size:26px;font-weight:900;color:{SRV}", "성공", rise(3)))
h_, hh = row_img("opt_2", 1, 1304, 410, W1, attrs=rise(3))
o.append(h_)
o.append(tag(1304, 410 + hh + 40, "새 props도 판매 중이라 그대로 이어져요", SRV, 3, 24, lead=False, w=520))
o.append(p(f"position:absolute;left:1304px;top:640px;font-size:26px;font-weight:900;color:{ERRC}", "실패", rise(4)))
h_, hh = row_img("fail_2", 1, 1304, 680, W1, x1=566, attrs=rise(4))
o.append(h_)
o.append(tag(1304, 680 + hh + 40, "props는 옛 값 품절이라 저절로 돌아가요", ERRC, 4, 24, lead=False, w=520))
o.append(caption(860, "기다리는 동안만 쓰는 값이라, 되돌리는 코드를 따로 쓰지 않아요", 5, INK, 30, w=1100))
W("big", o, "오늘의 큰 그림이에요. 누른 순간에는 useOptimistic이 준 값으로 버튼을 먼저 바꿔 그려요. 서버를 기다리는 동안에는 useTransition의 isPending이 true라서 저장하는 중을 띄워요. 서버 답이 오면 두 갈래예요. 성공하면 서버가 보낸 새 목록의 props도 판매 중이라 화면이 그대로 이어져요. 실패하면 props는 옛 값 품절 그대로라서, 기다림이 끝나는 순간 버튼이 저절로 품절로 돌아가요. useOptimistic의 값은 기다리는 동안만 쓰이기 때문에 되돌리는 코드를 따로 쓰지 않아도 돼요. 세 칸의 줄은 끝 모양 버튼으로 찍은 실제 화면이에요(성공 2.60초, 실패 3.20초)." + SHOT)

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "버튼의 onClick에서 Server Action을 불러요")
NV = F("naive:components/SoldOutToggle.tsx")[:21]
e1 = ed("components/SoldOutToggle.tsx", NV, 1, 96, 196, 1000, 21, tid="edn")
o.append(e1.html())
AC = F("app/admin/actions.ts")
a0 = idx(AC, "export async function toggleSoldOut")
e2 = ed("app/admin/actions.ts", AC[a0:a0 + 4], a0 + 1, 1150, 196, 674, 22, tid="eda")
o.append(e2.html())
MT = F("data/menus.ts")
m0 = idx(MT, "export async function toggleMenuSoldOut")
e3 = ed("data/menus.ts", MT[m0:m0 + 10], m0 + 1, 1150, e2.top + e2.h + 40, 674, 18, tid="edm")
o.append(e3.html())
iC = e1.find("onClick")
o.append(e1.lsp(1, iC, bar=SRV))
o.append(link(2, 1100, e1.cy(iC), 1146, e2.cy(1) + 14, SRV, 5))
o.append(e2.tint(2, 1, 2, SRV, 0.25))
o.append(e3.tint(3, e3.find("menu.soldOut = !menu.soldOut"), 2, FILEC, 0.28))
iS = e1.find('{soldOut ? "품절"')
o.append(e1.lsp(4, iS, bar=PROPS))
o.append(label(e1.end(iS) + 190, e1.cy(iS), "← 서버가 준 props를 그려요", PROPS, 4, 24, mono=False, bg="#FFFFFF"))
o.append(why("폼이 없으니 action 대신 onClick에서 함수처럼 불러요", 5))
W("min1", o, "가장 작은 모양이에요. data/menus.ts에 toggleMenuSoldOut을 더해 메뉴 하나의 soldOut을 뒤집어 저장해요. 없는 번호면 없는 메뉴예요 오류를 던져요. app/admin/actions.ts에는 Server Action toggleSoldOut을 더해요. 폼에서 부르지 않으니 FormData 대신 메뉴 번호 하나만 받고, 저장한 뒤 updateTag(\"menus\")로 목록 캐시를 지워요. components/SoldOutToggle.tsx는 \"use client\" 파일이고, 버튼의 onClick에서 toggleSoldOut(id)를 함수처럼 불러요. 버튼 글자와 색은 서버 컴포넌트가 넘긴 soldOut props를 그대로 그려요. app/admin/page.tsx에서는 품절 글자 줄을 <SoldOutToggle id={m.id} soldOut={m.soldOut} />로 바꿔요." + EDIT)

# min2: the 2 s delay and the log
o = [sec("min2")] + head(P2, "일부러 2초 늦추고, 서버 로그를 봐요")
NA_ = F("naive:app/admin/actions.ts")
a0 = idx(NA_, "export async function toggleSoldOut")
e1 = ed("app/admin/actions.ts", NA_[a0:a0 + 7], a0 + 1, 96, 196, 1300, 25)
o.append(e1.html())
iD = e1.find("setTimeout")
o.append(e1.tint(1, iD, 1, OR, 0.25))
o.append(tag(1420, e1.cy(iD), "확인이 끝나면 지울 줄", OR, 1, 26))
NL = dev("naive")
TY = e1.top + e1.h + 50
tt_, th_, tl_ = termw(96, TY, 1300, NL, 24)
o.append(tt_)
i0, i1 = e1.find("품절 바꾸기 시작"), e1.find("품절 바꾸기 끝")
o.append(e1.tint(2, i0, 1, GR, 0.30))
o.append(e1.tint(2, i1, 1, GR, 0.30))
lh_ = tl_(1) - tl_(0)
o.append(tint(2, 112, tl_(0) - lh_ / 2, 1268, lh_ * 2, GR, 0.30))
o.append(tag(1420, tl_(0) + lh_ / 2, "console.log가 찍은 두 줄", GR, 2, 26))
pl = next(k for k, l in enumerate(NL) if "POST /admin" in l)
xw = word_x(96, NL[pl], "2.3s", 24)
o.append(box(3, xw - 6, tl_(pl) - 19, tw("2.3s", 24) + 12, 38, SRV, 4, 8))
o.append(tag(1420, tl_(pl), "요청 하나에 걸린 시간", SRV, 3, 26))
fl = len(NL) - 1
o.append(tag(1420, tl_(fl), "Server Action 이름과 인자", SRV, 4, 26))
ml = next(k for k, l in enumerate(NL) if l.startswith("menus.json"))
o.append(tag(1420, tl_(ml), "updateTag 뒤 목록을 다시 읽어요", FILEC, 5, 26))
W("min2", o, "느린 서버를 흉내 내려고 toggleSoldOut에 2초 지연을 넣고 앞뒤로 console.log를 찍어요. 확인이 끝나면 지울 줄들이에요. 라떼를 누르면 터미널에 품절 바꾸기 시작과 끝이 찍히고, updateTag(\"menus\") 때문에 캐시가 지워져서 menus.json을 다시 읽어요. 그다음 POST /admin 200 in 2.3s가 요청 하나에 걸린 시간이고, 그 밑의 ƒ toggleSoldOut(2) in 2026ms는 Next.js 16이 개발 서버에서 찍어 주는 Server Action 이름, 인자, 걸린 시간이에요." + TERM + DLY)

# min3: one response carries the new list
o = [sec("min3")] + head(P2, "요청 하나에 답 하나, 그 답에 새 목록이 실려 와요")
RQ = req("naive")
row2 = re.search(r'\["\$","\$L\w+",null,\{"id":2,"soldOut":false\}[^\]]*\]', RQ["resp"]).group(0)
NETS = [("Request Headers", [("accept", e(RQ["headers"]["accept"])), ("content-type", e(RQ["headers"]["content-type"])),
                             ("next-action", f'<span style="background:rgba(36,89,201,.16);border-radius:4px">{e(RQ["headers"]["next-action"])}</span>')]),
        ("Payload", [f'<span style="background:rgba(36,89,201,.16);border-radius:4px">{e(RQ["body"])}</span>']),
        ("Response Headers", [("content-type", e(RQ["respHeaders"]["content-type"])), ("x-action-revalidated", f'<span style="background:rgba(178,106,0,.18);border-radius:4px">{e(RQ["respHeaders"]["x-action-revalidated"])}</span>')]),
        ("Response 중 라떼 한 줄", [e(row2[:row2.index("{")]) + f'<span{MARK(4)} style="border-radius:4px;box-shadow:0 0 0 3px {PROPS}">' + e(row2[row2.index("{"):row2.index("}") + 1]) + '</span>' + f'<span style="color:#5F6368">{e(row2[row2.index("}") + 1:])}</span>'])]
np_, nph, nys = netpanel(96, 196, 1180, f"POST /admin   {RQ['status']}   {sec_(RQ['start'])} ~ {sec_(RQ['end'])}", NETS, rise(1), 21, 300)
o.append(np_)
o.append(tag(1310, nys[2], "toggleSoldOut을 가리키는 번호", SRV, 2, 26))
o.append(tag(1310, nys[3], "toggleSoldOut(2)의 인자", SRV, 2, 26))
o.append(tag(1310, nys[5], "updateTag로 캐시를 지웠어요", FILEC, 3, 26))
o.append(tag(1310, nys[6], "새 목록 속 라떼 버튼의 props", PROPS, 4, 26))
o.append(caption(196 + nph + 40, "이 답이 와야 props가 바뀌니, 그전까지 버튼은 옛 값 그대로예요", 5, INK, 30, w=1500))
W("min3", o, "버튼을 누를 때 브라우저가 보낸 요청이에요. 주소는 지금 페이지인 /admin이고, next-action 머리글에 toggleSoldOut을 가리키는 번호가, 본문에 인자 [2]가 들어 있어요. 서버는 함수를 실행하고, updateTag(\"menus\") 덕분에 /admin을 새 목록으로 다시 그려 같은 응답에 실어 보내요. 응답 머리글 x-action-revalidated: 1이 캐시를 지웠다는 표시예요. 응답 안에는 라떼 버튼의 새 props {\"id\":2,\"soldOut\":false}가 있어요. 브라우저는 이 응답을 받은 뒤에야 버튼을 바꿔요. 그래서 서버가 2초 걸리면 버튼도 2초 넘게 그대로였어요." + NET + PORT)

# =====================================================================================================================
# Part 3: useTransition
# =====================================================================================================================
o = [sec("tr1")] + head(P3, "startTransition으로 Server Action 부르기를 감싸요")
A1 = [C("<button") + " " + tok("oc", C("onClick={")) + tok("arw", C("() => ")) + tok("call", C("toggleSoldOut(id)")) + tok("cl", C("}>"))]
A2 = [tok("st", C("const [isPending, startTransition] = useTransition();")), "",
      tok("fn", C("function toggle() {")),
      "&#160;&#160;" + tok("sw", C("startTransition(async () => {")),
      "&#160;&#160;&#160;&#160;" + tok("aw", C("await ")) + tok("call", C("toggleSoldOut(id)")) + C(";"),
      "&#160;&#160;" + tok("swe", C("});")),
      tok("fne", C("}")), "",
      C("<button") + " " + tok("oc", C("onClick={")) + tok("tg", C("toggle")) + tok("cl", C("}>"))]
c1, h1_, _ = code_card(96, 210, 1240, A1, 34, ' id="trm1"' + MORPH_FROM(), title="SoldOutToggle.tsx", path="next-cafe › components › SoldOutToggle.tsx")
c2, h2_, lc = code_card(96, 210, 1240, A2, 34, MORPH(1, "trm1"), title="SoldOutToggle.tsx", path="next-cafe › components › SoldOutToggle.tsx")
o.append(c1)
o.append(c2)
o.append(tag(1370, lc(3), "이 안의 일이 끝날 때까지", PEND, 2, 28))
o.append(tag(1370, lc(0), "그동안 true", PEND, 3, 28))
o.append(tag(1370, lc(8), "onClick에는 toggle을 넘겨요", INK, 4, 28))
o.append(note(96, 210 + h2_ + 40, 1240, 'import { useTransition } from "react"; 한 줄도 더해요. 버튼 글자는 아직 props(soldOut)를 그려요.', SUB, 26, rise(4)))
o.append(why("Server Action은 async라서 transition 안에서 await로 끝을 기다려요", 5))
W("tr1", o, "먼저 useTransition을 붙여요. useTransition은 isPending과 startTransition 두 값을 줘요. 버튼을 누르면 toggle 함수가 startTransition에 async 함수를 넘기고, 그 안에서 await toggleSoldOut(id)로 Server Action이 끝나기를 기다려요. React는 넘긴 함수가 끝날 때까지 isPending을 true로 둬요. onClick에는 화살표 함수 대신 toggle을 넘겨요. 버튼 글자는 아직 soldOut props를 그리니, 누른 순간 버튼이 바뀌지는 않아요." + EDIT)

# tr2: isPending on the screen
o = [sec("tr2")] + head(P3, "isPending이 true인 동안 저장하는 중을 보여요")
TL = F("transition:components/SoldOutToggle.tsx")
t0 = idx(TL, "return (")
e1 = ed("components/SoldOutToggle.tsx", TL[t0:t0 + 13], t0 + 1, 96, 196, 1060, 26)
o.append(e1.html())
iP = e1.find("isPending &&")
iS = e1.find('{soldOut ? "품절"')
o.append(e1.lsp(1, iP, bar=PEND))
FW = 640
h_, hh = frame(1184, 214, FW, "trans_0", 1, "누르기 전", INK, None)
o.append(h_)
h_, hh2 = frame(1184, 214 + hh + 40, FW, "trans_1", 1, "누르고 1.00초", INK, 1)
o.append(h_)
s2 = rscale(FW)
Y2 = 214 + hh + 40 + 44
o.append(rbox(2, 1184, Y2, FW, "저장하는 중/품절", PEND))
o.append(tag(1184, Y2 + hh2 - 44 + 40, "저장하는 중이 떴어요", PEND, 2, 26, lead=False))
o.append(e1.lsp(3, iS, bar=PROPS))
o.append(rbox(4, 1184, Y2, FW, "품절", PROPS))
o.append(tag(1184, Y2 + hh2 - 44 + 90, "버튼은 props라서 아직 품절이에요", PROPS, 4, 26, lead=False))
o.append(why("버튼 옆 span은 isPending이 true일 때만 그려져요", 5))
W("tr2", o, "return 안에서 버튼 옆에 {isPending && <span>저장하는 중</span>}을 더했어요. 라떼의 품절을 누르면 transition이 시작되고 isPending이 true가 되어 저장하는 중이 떠요. 오른쪽 아래 줄은 누르고 1초 뒤에 찍은 실제 화면이에요. 저장하는 중은 보이지만 버튼은 여전히 품절이에요. 버튼 글자는 soldOut props를 그리고, props는 서버 답이 와야 바뀌기 때문이에요. 기다리는 중이라는 것은 알릴 수 있게 됐지만, 누른 결과를 보여 주지는 못해요." + SHOT + EDIT)

# tr3: timeline
o = [sec("tr3")] + head(P3, "0.03초에 저장하는 중, 2.32초에 버튼이 바뀌어요")
FW = 540
for k, (shot, when) in enumerate([("trans_0", "누르기 전"), ("trans_1", "1.00초"), ("trans_2", "2.60초")]):
    h_, hh = frame(96 + k * 604, 210, FW, shot, 1, when, INK, None if k == 0 else 1)
    o.append(h_)
X1, X2, UNIT = 380, 1824, 2600
AY = 840
T0, T1 = ev_t("trans", 0), ev_t("trans", 1)
o.append(axis(X1, X2, AY, [(0, "0초"), (1000, "1초"), (2000, "2초"), (T1, sec_(T1)), (2600, "2.6초")], 2, unit_ms=UNIT))
RQ = req("trans")
o.append(lane(96, 470, "보낸 요청", SRV))
o.append(bar(tx(X1, X2, UNIT, RQ["start"]), tx(X1, X2, UNIT, RQ["end"]), 466, 46, SRV, f"POST /admin {sec_(RQ['start'])}~{sec_(RQ['end'])}", 2))
o.append(lane(96, 560, "isPending", PEND))
o.append(bar(tx(X1, X2, UNIT, T0), tx(X1, X2, UNIT, T1), 556, 46, PEND, "true · 저장하는 중", 3))
o.append(lane(96, 650, "버튼 글자", PROPS))
o.append(bar(tx(X1, X2, UNIT, 0), tx(X1, X2, UNIT, T1), 646, 46, "#E4E1DA", "품절 (옛 props)", 4, tc=PROPS))
o.append(bar(tx(X1, X2, UNIT, T1), tx(X1, X2, UNIT, 2600), 646, 46, PROPS, "판매 중", 4))
o.append(vmark(tx(X1, X2, UNIT, T1), 720, AY - 14, "", PROPS, 5))
o.append(p(f"position:absolute;left:96px;top:930px;font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", "서버 로그  " + e(tline("trans", "POST /admin").strip()), fade(5)))
W("tr3", o, "useTransition을 붙인 버튼으로 라떼를 눌렀을 때의 시간표예요. 0.03초에 isPending이 true가 되어 저장하는 중이 떴어요. 요청은 " + f"{sec_(RQ['start'])}에 나가 {sec_(RQ['end'])}에 돌아왔고, 그 답에 실린 새 props로 {sec_(T1)}에 버튼이 판매 중으로 바뀌면서 저장하는 중이 사라졌어요. 기다린다는 표시는 생겼지만 버튼이 바뀌는 때는 props만 그릴 때와 같아요. 아래 줄은 같은 실행의 서버 로그예요. 시간은 브라우저에서 화면 글자가 바뀐 순간을 잰 값이에요." + SHOT + TERM)

# tr4: one action at a time
o = [sec("tr4")] + head(P3, "Server Action은 한 번에 하나씩 가요")
X1, X2, UNIT = 380, 1824, 5200
AY = 560
o.append(axis(X1, X2, AY, [(0, "0초"), (1000, "1초"), (2000, "2초"), (3000, "3초"), (4000, "4초"), (5200, "5.2초")], 1, unit_ms=UNIT))
R1, R2 = req("trans2", 0), req("trans2", 1)
o.append(lane(96, 250, "보낸 요청", SRV))
o.append(bar(tx(X1, X2, UNIT, R1["start"]), tx(X1, X2, UNIT, R1["end"]), 246, 46, SRV, f"첫 번째 {sec_(R1['start'])}~{sec_(R1['end'])}", 1))
o.append(bar(tx(X1, X2, UNIT, R2["start"]), tx(X1, X2, UNIT, R2["end"]), 306, 46, SRV, f"두 번째 {sec_(R2['start'])}~{sec_(R2['end'])}", 2))
o.append(vmark(tx(X1, X2, UNIT, 700), 380, AY - 14, "0.7초에 또 누름", INK, 2, side=True))
T0, T1 = ev_t("trans2", 0), ev_t("trans2", 1)
o.append(lane(96, 410, "isPending", PEND))
o.append(bar(tx(X1, X2, UNIT, T0), tx(X1, X2, UNIT, T1), 406, 46, PEND, f"저장하는 중 {sec_(T0)}~{sec_(T1)}", 3))
FW = 540
for k, (shot, when) in enumerate([("trans2_1", "1.20초"), ("trans2_2", "3.20초"), ("trans2_3", "5.20초")]):
    h_, hh = frame(96 + k * 604, 660, FW, shot, 1, when, INK, 4)
    o.append(h_)
o.append(caption(660 + hh + 40, "두 번째 요청은 첫 답이 온 뒤에 출발해요. 저장하는 중도 둘 다 끝날 때까지 이어져요", 5, INK, 28))
W("tr4", o, "useTransition 버튼을 0초와 0.7초에 두 번 눌렀어요. 두 번째 누름은 0.7초에 바로 나가지 않고, 첫 답을 받은 " + f"{sec_(R2['start'])}에 출발했어요. Next.js는 한 화면에서 Server Action을 한 번에 하나씩 보내기 때문이에요. isPending은 두 일이 다 끝난 {sec_(T1)}까지 true여서 저장하는 중이 계속 보여요. 서버가 두 번 다 저장해서 라떼는 결국 품절로 끝나고 버튼도 그때 품절을 그려요. 기다린다는 것은 보이지만, 두 번째로 누른 것이 무엇으로 바뀌는지는 여전히 안 보여요." + SHOT + DLY)

# =====================================================================================================================
# Part 4: useOptimistic
# =====================================================================================================================
o = [sec("op1")] + head(P4, "useOptimistic(soldOut)은 두 값을 돌려줘요")
LN = "const [optimisticSoldOut, setOptimisticSoldOut] = useOptimistic(soldOut);"
cc, cch, ccl = code_card(96, 230, 1728, [C(LN)], 34, "", title="SoldOutToggle.tsx", path="next-cafe › components › SoldOutToggle.tsx")
o.append(cc)
FS = 34
def wx(word):
    return 96 + 36 + tw(LN[:LN.index(word)], FS) + tw(word, FS) / 2
y0 = 230 + cch
for word, text, c, k in [("optimisticSoldOut", "화면에 그릴 값", OPT, 1), ("setOptimisticSoldOut", "기다리는 동안 바꾸는 함수", OPT, 2), ("soldOut)", "서버가 준 props", PROPS, 3)]:
    xx = wx(word)
    o.append(arrow(xx, y0 + 90, xx, y0 + 14, c, k, 4, 14))
    o.append(label(xx, y0 + 120, text, c, k, 26, mono=False))
CY0 = y0 + 200
o.append(card(96, CY0, 840, 230, p(f"font-size:28px;font-weight:900;color:{PROPS}", "기다리는 일이 없을 때") + p(f"margin-top:22px;font-family:{MONO};font-size:28px;color:{INK}", "optimisticSoldOut === soldOut") + p(f"margin-top:16px;font-size:24px;color:{SUB}", "props와 늘 같아요"), 4, PROPS))
o.append(card(984, CY0, 840, 230, p(f"font-size:28px;font-weight:900;color:{OPT}", "transition 안에서 set한 뒤") + p(f"margin-top:22px;font-family:{MONO};font-size:28px;color:{INK}", "optimisticSoldOut === 바꾼 값") + p(f"margin-top:16px;font-size:24px;color:{SUB}", "transition이 끝나면 그때의 props로 돌아가요"), 4, OPT))
o.append(why("props는 컴포넌트가 못 바꾸니, 기다리는 동안 대신 그릴 값을 따로 받아요", 5))
W("op1", o, "useOptimistic은 props 대신 잠깐 그릴 값을 만들어요. 인자로 서버가 준 soldOut을 넘기면 두 값을 돌려줘요. optimisticSoldOut은 화면에 그릴 값이고, setOptimisticSoldOut은 기다리는 동안 그 값을 바꾸는 함수예요. 기다리는 일이 없을 때 optimisticSoldOut은 soldOut과 늘 같아요. transition 안에서 set하면 그 transition이 끝날 때까지만 바꾼 값을 보여 주고, 끝나면 그때의 props로 돌아가요. import { useOptimistic } from \"react\"도 더해요. useOptimistic의 두 번째 인자(바꾸는 함수)는 이번에는 쓰지 않아요." + EDIT)

# op2: set inside the transition
o = [sec("op2")] + head(P4, "transition 안에서 먼저 바꾸고, 서버를 기다려요")
FL = F("components/SoldOutToggle.tsx")
f0 = idx(FL, "export default function")
e1 = ed("components/SoldOutToggle.tsx", FL[f0:f0 + 16], f0 + 1, 96, 196, 1060, 24)
o.append(e1.html())
iSet = e1.find("setOptimisticSoldOut(!optimisticSoldOut)")
iAw = e1.find("await toggleSoldOut(id)")
o.append(run(1, *e1.band(iSet)))
FW = 640
h_, hh = frame(1184, 230, FW, "opt_1", 1, "누르고 0.30초", OPT, 1)
o.append(h_)
o.append(tag(1184, 230 + hh + 40, "누르자마자 판매 중", OPT, 1, 26, lead=False))
o.append(run(2, *e1.band(iAw)))
h_, hh2 = frame(1184, 520, FW, "opt_2", 1, "누르고 2.60초", SRV, 2)
o.append(h_)
o.append(tag(1184, 520 + hh2 + 40, "답이 오면 저장하는 중만 사라져요", SRV, 2, 26, lead=False))
o.append(run_off(3))
o.append(e1.lsp(3, e1.find("useOptimistic(soldOut)"), bar=OPT))
o.append(tag(1184, 820, "set은 startTransition 안에서 불러요", OPT, 4, 26, lead=False, w=620))
o.append(why("transition 밖에서 set하면 React가 경고해요. 값이 언제 돌아갈지 보장되지 않아요", 5))
W("op2", o, "toggle 안을 순서대로 따라가요. startTransition에 넘긴 함수가 시작되면 먼저 setOptimisticSoldOut(!optimisticSoldOut)으로 화면에 그릴 값을 뒤집어요. 그래서 누르자마자 버튼이 판매 중으로 바뀌고, 같은 transition 때문에 저장하는 중도 함께 떠요. 그다음 await toggleSoldOut(id)로 서버를 기다려요. 답이 오면 transition이 끝나 optimistic 값은 사라지지만, 새 props도 판매 중이라 버튼은 그대로이고 저장하는 중만 사라져요. setOptimisticSoldOut은 startTransition 안에서 불러야 해요. 밖에서 부르면 React가 콘솔에 경고를 찍어요. 먼저 바꾼 값이 답이 올 때까지 남아 있다고 믿을 수도 없어요." + SHOT + EDIT)

# op3: timeline compared with useTransition alone
o = [sec("op3")] + head(P4, "0.03초에 바뀌고, 2.38초에 저장하는 중만 사라져요")
FW = 540
for k, (shot, when) in enumerate([("opt_0", "누르기 전"), ("opt_1", "0.30초"), ("opt_2", "2.60초")]):
    h_, hh = frame(96 + k * 604, 210, FW, shot, 1, when, OPT if k else INK, None if k == 0 else 1)
    o.append(h_)
X1, X2, UNIT = 380, 1824, 2600
AY = 810
o.append(axis(X1, X2, AY, [(0, "0초"), (1000, "1초"), (2000, "2초"), (2600, "2.6초")], 2, unit_ms=UNIT))
O0, O1 = ev_t("opt", 0), ev_t("opt", 1)
RQ = req("opt")
o.append(lane(96, 420, "보낸 요청", SRV))
o.append(bar(tx(X1, X2, UNIT, RQ["start"]), tx(X1, X2, UNIT, RQ["end"]), 416, 46, SRV, f"POST /admin {sec_(RQ['start'])}~{sec_(RQ['end'])}", 2))
o.append(lane(96, 510, "isPending", PEND))
o.append(bar(tx(X1, X2, UNIT, O0), tx(X1, X2, UNIT, O1), 506, 46, PEND, "true · 저장하는 중", 2))
o.append(lane(96, 600, "버튼 글자", OPT))
o.append(bar(tx(X1, X2, UNIT, O0), tx(X1, X2, UNIT, 2600), 596, 46, OPT, f"판매 중 ({sec_(O0)}부터)", 3))
o.append(lane(96, 690, "useTransition만일 때", GRAY, 20))
T1 = ev_t("trans", 1)
o.append(bar(tx(X1, X2, UNIT, 0), tx(X1, X2, UNIT, T1), 686, 46, "#E4E1DA", "품절", 4, tc=GRAY))
o.append(bar(tx(X1, X2, UNIT, T1), tx(X1, X2, UNIT, 2600), 686, 46, "#B9BEC8", f"{sec_(T1)} 판매 중", 4, tc="#FFFFFF"))
o.append(box(5, X1 - 8, 586, tx(X1, X2, UNIT, T1) - X1 + 12, 156, OPT, 4, 12))
o.append(label((X1 + tx(X1, X2, UNIT, T1)) / 2, 772, "누른 결과가 이만큼 먼저 보여요", OPT, 5, 24, mono=False))
W("op3", o, "끝 모양 버튼의 시간표예요. 라떼를 누르자 " + f"{sec_(O0)}에 버튼이 판매 중으로 바뀌고 저장하는 중이 떴어요. 요청은 {sec_(RQ['start'])}에 나가 {sec_(RQ['end'])}에 돌아왔고, {sec_(O1)}에 transition이 끝나 저장하는 중만 사라졌어요. 버튼은 새 props도 판매 중이라 그대로예요. 맨 아래 회색 줄은 useTransition만 붙였을 때 버튼이 바뀐 때({sec_(T1)})예요. 서버가 걸리는 시간은 같고, 달라진 것은 누른 결과가 보이는 때예요." + SHOT + DLY)

# op4: flip optimisticSoldOut, not soldOut
o = [sec("op4")] + head(P4, "두 번 누를 때는 optimisticSoldOut을 뒤집어요")
CW = 840
for col, (x, scene, code_, c, verdict) in enumerate([(96, "opt2", "setOptimisticSoldOut(!optimisticSoldOut);", OPT, "두 번째 누름도 바로 보여요"),
                                                     (984, "wrong2", "setOptimisticSoldOut(!soldOut);", RED, "두 번째 누름이 4.56초까지 안 보여요")]):
    cc, cch, _ = code_card(x, 196, CW, [C(code_)], 26, rise(1 + 2 * col), title="toggle 안", lang="TSX")
    o.append(cc)
    y = 196 + cch + 26
    for k, (sfx, when) in enumerate([("_1", "0.40초"), ("_2", "1.20초 · 0.7초에 또 누른 뒤"), ("_3", "3.20초"), ("_4", "5.20초")]):
        h_, hh = frame(x, y, 700, scene + sfx, 1, when, INK, 1 + 2 * col, tid=f"{scene}{k}", fs=22)
        o.append(h_)
        if k == 1:
            Y2 = y + 40
        y += hh + 14
    o.append(rbox(2 + 2 * col, x, Y2, 700, "품절" if col == 0 else "판매 중", c))
    o.append(tag(x, y + 30, verdict, c, 2 + 2 * col, 26, lead=False))
W("op4", o, "같은 끝 모양 버튼에서 set하는 값만 바꿔 0초와 0.7초에 두 번 눌러 봤어요. 왼쪽은 화면에 보이는 값 optimisticSoldOut을 뒤집어요. 0.7초에 또 누르자 0.70초에 바로 품절로 바뀌었고, 서버도 두 번 저장해서 4.41초에 끝났을 때 화면과 파일이 같은 품절이에요. 오른쪽은 props인 soldOut을 뒤집어요. 서버 답이 오기 전에는 soldOut이 아직 처음 값 true라서, 두 번째 누름도 다시 false를 set해요. 그래서 4.56초까지 판매 중으로 보이다가 갑자기 품절로 바뀌어요. 두 쪽 다 menus.json은 처음과 같은 품절로 끝났어요. 누를 때마다 지금 보이는 값을 뒤집어야 누른 대로 보여요." + SHOT + DLY)

# op5: the final SoldOutToggle
o = [sec("op5")] + head(P4, "끝 모양 SoldOutToggle")
e0 = ed("components/SoldOutToggle.tsx", FL[2:4], 3, 96, 186, 1728, 20)
o.append(e0.html())
e1 = ed("components/SoldOutToggle.tsx", FL[f0:f0 + 16], f0 + 1, 96, 186 + e0.h + 16, 860, 20)
r0 = idx(FL, "return (")
e2 = ed("components/SoldOutToggle.tsx", FL[r0:r0 + 16], r0 + 1, 984, 186 + e0.h + 16, 840, 20)
o.append(e1.html())
o.append(e2.html())
for ed_, needle, c, k in [(e1, "useOptimistic(soldOut)", OPT, 1), (e1, "setOptimisticSoldOut(!", OPT, 1), (e2, "optimisticSoldOut ? \"품절\"", OPT, 1), (e2, "          optimisticSoldOut", OPT, 1),
                          (e1, "useTransition()", PEND, 2), (e1, "startTransition(async", PEND, 2), (e2, "isPending &&", PEND, 2),
                          (e1, "useState(\"\")", ERRC, 3), (e1, "} catch {", ERRC, 3), (e2, "error &&", ERRC, 3)]:
    i_ = ed_.find(needle)
    o.append(ed_.tint(k, i_, 2 if needle == "} catch {" else 1, c, 0.30))
LY = max(e1.top + e1.h, e2.top + e2.h) + 34
for k, (t, c) in enumerate([("먼저 그릴 값 · useOptimistic", OPT), ("기다리는 표시 · useTransition", PEND), ("실패 안내 · useState와 catch", ERRC)]):
    o.append(chip(96 + k * 560, LY, t, c, fade(k + 1), 24, mono=False))
W("op5", o, "끝 모양 SoldOutToggle이에요. 맨 위 import에 useOptimistic, useState, useTransition을 함께 가져와요. 청록 줄은 useOptimistic이에요. 화면에 그릴 값을 만들고, transition 안에서 뒤집고, 버튼 색과 글자를 그 값으로 그려요. 보라 줄은 useTransition이에요. Server Action 부르기를 감싸고 기다리는 동안 저장하는 중을 띄워요. 빨간 줄은 실패했을 때예요. 누를 때마다 setError(\"\")로 지난 안내를 지우고, Server Action이 오류를 던지면 catch에서 우리가 정한 안내 문장을 넣어요. 실패를 다루는 부분은 다음 파트에서 실제로 실패를 만들어 확인해요." + EDIT)
