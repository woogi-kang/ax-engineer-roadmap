# Slides of deck 91, part 4 to the end, the table of contents and deck.json. Run through gen.py.

P4 = "4. 장바구니에 붙이기"
want = ["cover", "toc", "why", "why2", "big", "smallest", "missing", "stronly", "objstr", "json", "apptab", "deps", "strict",
        "save", "erased", "loadfx", "order", "lazy", "lazyok", "vs", "eobj", "enull", "ebroken", "etry", "ekey",
        "xclear", "xsearch", "where", "trouble", "recap", "cheatsheet"]
BX, BW = 1290, 534


# ---------- save: one effect, the drawer follows every click ----------
o = [sec("save")] + head(P4, "cart가 바뀔 때마다 서랍에 저장해요")
es = ed("save_only", "App.tsx", a=7, b=13, top=200, w=1080, fs=30)
o.append(es.html())
i_e = es.find("useEffect(() => {")
o.append(es.tint(1, i_e, 3, EFF, 0.24))
o.append(dtag(es, i_e, "9강의 effect를 하나 더해요", EFF, 1, 24))
i_s = es.find("localStorage.setItem")
o.append(es.boxw(2, i_s, "JSON.stringify(cart)", DRAWER))
i_d = es.find("[cart]")
o.append(es.boxw(3, i_d, "[cart]", MEM))
o.append(dtag(es, i_d, "cart가 바뀔 때만", MEM, 3, 24))
o.append(tag(96, es.top + es.h + 40, "JSON.stringify(cart): 배열을 글자로 바꿔서 넣어요 (자바스크립트 7강)", DRAWER, 2, 28, lead=False))
SY0 = 300
bsv = Browser(1264, 200, 560, "save_added", h_css=700, y0=SY0)
o.append(bsv.html())
o.append(sat_label(1264, 168 - 6, "메뉴 카드의 담기 버튼", GRAY, fade(4), 22))
BTN = [b["rect"] for b in dom("save_added")["button"] if b["text"].strip() == "담기"]
DRY = es.top + es.h + 100
vals = [short(s["cart"], 40) for s in ADDED]
o.append(drawer(96, DRY, 1080, [("cart", ADDED[-1]["cart"])], 4, 24, tid="sv-dr", ids={0: "sv-val"}, starts={0: "(아직 비어 있어요)"}))
clicks = [BTN[0], BTN[0], BTN[2]]
for k, r in enumerate(clicks):
    cxp, cyp = bsv.pt(r[0] + r[2] / 2, r[1] + r[3] / 2)
    o.append(cursor(5 + k, cxp, cyp))
    o.append(text(5 + k, "sv-val", html.escape(ADDED[k]["cart"], quote=True)))
o.append(cursor_off(8))
o.append(why("담기, 빼기, 비우기마다 저장하는 줄을 쓰지 않아도, cart가 바뀌면 effect가 알아서 저장해요.", 8))
W("save", o, "먼저 저장부터 해요. App에 useEffect를 하나 더하고, 안에서 localStorage.setItem으로 cart를 넣어요. 서랍은 글자만 받으니까 JSON.stringify로 JSON 글자로 바꿔서 넣어요. 대괄호에는 cart를 적어서, cart가 바뀔 때마다 실행해요. 오른쪽에서 아메리카노 담기를 두 번, 모카 담기를 한 번 눌러 볼게요. 누를 때마다 아래 서랍의 cart 값이 바로 바뀌어요. 서랍의 값은 누를 때마다 Application 탭에서 읽은 실제 값이에요. 담기, 빼기, 비우기 함수마다 저장하는 줄을 따로 쓰지 않아도 돼요." + PRET + SHOT + APPT)

# ---------- save then F5: erased ----------
o = [sec("erased")] + head(P4, "저장만 하고 F5를 누르면, 서랍까지 비어요")
br = Browser(96, 200, 760, "save_reload", h_css=330)
o.append(br.html())
o.append(box(4, *br.rect(bar("save_reload"), 6), RED, 5, 14))
o.append(keycap(96, 200 + br.h + 40, "F5", 1, 30))
o.append(sat_label(206, 200 + br.h + 56, "3잔을 담고 새로고침했어요", GRAY, fade(1), 26))
EX = 960
esteps = [("1", "페이지가 처음부터 다시 열려요", "App이 다시 불려요", INK),
          ("2", "cart의 처음 값은 []", "useState<CartItem[]>([])", MEM),
          ("3", "저장 effect가 처음 한 번 실행돼요", 'setItem("cart", "[]")', RED)]
for k, (n, t1, t2, c) in enumerate(esteps):
    y = 210 + k * 130
    o.append(f'<div{rise(k + 1)}{DIM("er")} style="position:absolute;left:{EX}px;top:{y}px;width:864px;display:flex;flex-direction:row;gap:26px;align-items:flex-start">'
             f'<p style="flex:none;width:58px;height:58px;border-radius:50%;background:{c};color:#FFFFFF;font-size:30px;font-weight:900;line-height:58px;text-align:center">{n}</p>'
             f'<div style="display:flex;flex-direction:column;gap:8px">' + p(f"font-size:34px;font-weight:700;line-height:1.3;color:{INK}", e(t1)) + p(f"font-family:{MONO};font-size:26px;color:{c}", e(t2)) + '</div></div>')
DY3 = 640
o.append(drawer(EX, DY3, 864, [("cart", short(FULL, 30))], 1, 28, tid="er-dr", ids={0: "er-val"}, starts={0: short(FULL, 30)}))
o.append(text(3, "er-val", "[]"))
o.append(sat_label(EX, DY3 - 40, "서랍", DRAWER, fade(1), 24))
o.append(tag(EX, DY3 + 190, "모아 둔 3잔을 [] 로 덮어썼어요", RED, 3, 30, lead=False))
o.append(p(f"position:absolute;left:96px;top:{200 + br.h + 130}px;width:760px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "서랍에서 꺼내 오는 코드가 없어서예요. 불러오기를 꼭 같이 만들어요.", fade(4)))
W("erased", o, "저장은 잘 되는데, 여기서 새로고침하면 어떻게 될까요? 장바구니는 0잔이에요. 서랍을 열어 보면 더 큰 일이 났어요. 페이지가 처음부터 다시 열리면 cart는 처음 값인 빈 배열로 시작해요. 그리고 저장 effect는 처음 그린 뒤에도 한 번 실행돼요. 그래서 빈 배열을 서랍에 덮어써요. 모아 둔 3잔이 서랍에서도 사라졌어요. 꺼내 오는 코드가 없으니 생긴 일이에요. 불러오기를 꼭 같이 만들어야 해요." + SHOT + APPT)

# ---------- load effect (the class way) ----------
o = [sec("loadfx")] + head(P4, "불러오기를 effect로 만들어 봐요 (수업 방식)")
el = ed("load_effect", "App.tsx", a=7, b=20, top=200, w=1060, fs=27)
o.append(el.html())
i_l = el.find("useEffect(() => {")
i_l2 = el.find("useEffect(() => {", 1)
o.append(el.lsp(1, i_l, 6, EFF))
o.append(dtag(el, i_l + 1, "서랍에서 꺼내서", DRAWER, 1, 24))
o.append(dtag(el, i_l + 3, "있으면 state에 넣어요", EFF, 2, 24))
o.append(dtag(el, i_l + 5, "처음 한 번만", EFF, 2, 24))
o.append(el.lsp(3, i_l2, 3, GRAY))
o.append(dtag(el, i_l2, "저장 effect는 그대로", GRAY, 3, 24))
o.append(lspot_off(4))
bl = Browser(1250, 200, 574, "le_reload", h_css=330)
o.append(bl.html())
o.append(box(5, *bl.rect(bar("le_reload"), 6), RED, 5, 14))
o.append(keycap(1250, 200 + bl.h + 36, "F5", 4, 28))
o.append(sat_label(1350, 200 + bl.h + 50, "3잔을 담고 새로고침", GRAY, fade(4), 24))
o.append(drawer(1250, 200 + bl.h + 130, 574, [("cart", "[]")], 5, 28))
o.append(tag(1250, 200 + bl.h + 340, "또 0잔, 서랍도 [] 예요", RED, 5, 32, lead=False))
o.append(why("처음 한 번 꺼내려고 대괄호를 비웠는데(9강)도 비었어요. 다음 장에서 한 줄씩 따라가요.", 6))
W("loadfx", o, "수업에서 한 방식대로 불러오기를 effect로 만들어 봐요. 대괄호가 빈 effect 안에서 getItem으로 꺼내고, 값이 있으면 JSON.parse로 되돌려 setCart에 넣어요. 저장 effect는 그 아래에 그대로 둬요. 코드는 맞아 보여요. 그런데 3잔을 담고 새로고침하면 또 0잔이고, 서랍의 값도 빈 배열이에요. 개발 서버에서 실제로 일어난 결과예요. 왜 그런지 다음 장에서 한 줄씩 따라가요." + PRET + SHOT + APPT)

# ---------- why it fails: run the two effects line by line ----------
o = [sec("order")] + head(P4, "두 effect가 실행되는 순서를 따라가 봐요")
eo = ed("load_effect", "App.tsx", a=7, b=20, top=200, w=980, fs=23)
o.append(eo.html())
ln_get = eo.find("localStorage.getItem")
ln_set = eo.find("setCart(JSON.parse")
ln_save = eo.find("localStorage.setItem")
lh = eo.fs * eo.lh
runbar = lambda k, i: run(k, eo.left + eo.gut - 10, eo.ly(i), eo.w - eo.gut, lh)
RX = 1130
o.append(p(f"position:absolute;left:{RX}px;top:206px;width:694px;font-size:32px;font-weight:900;color:{MEM}", "첫 번째 실행", ' id="od-pass" data-start="첫 번째 실행"'))
o.append(nbox(RX, 270, 694, 140, "cart (state)", MEM, None, None, fs=28, tid="od-cartbox"))
o.append(p(f"position:absolute;left:{RX}px;top:356px;width:694px;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{MEM}", "[]", ' id="od-cart" data-start="[]"'))
o.append(drawer(RX, 450, 694, [("cart", "[]")], None, 26, tid="od-dr", ids={0: "od-val"}, starts={0: short(FULL, 24)}))
steps_o = [(1, ln_get, None, None), (2, ln_set, "od-cart", "[] (3잔은 다음 그림에)"), (3, ln_save, "od-val", "[]"),
           (5, ln_get, None, None), (6, ln_set, "od-cart", "[]"), (7, ln_save, "od-val", "[]")]
for k, i, tgt, val in steps_o:
    o.append(runbar(k, i))
    if tgt:
        o.append(text(k, tgt, val))
o.append(text(4, "od-pass", "StrictMode가 한 번 더"))
o.append(run_off(8))
LOGS = [c for c in SH["le_log"]["console"]]
k_r = max(i for i, c in enumerate(LOGS) if c["type"] == "reload")
after_ = [c["text"] for c in LOGS[k_r + 1:] if c["type"] == "log"][:4]
cy0 = 200 + eo.h + 40
o.append(sat_label(96, cy0 - 4, "같은 코드에 console.log를 넣고 새로고침했을 때 찍힌 앞의 네 줄", GRAY, fade(1), 22))
for j, (t_, k_) in enumerate(zip(after_, [1, 3, 5, 7])):
    c_ = RED if j else EFF
    o.append(f'<div{rise(k_)} style="position:absolute;left:96px;top:{cy0 + 36 + j * 48}px;width:980px;height:42px;box-sizing:border-box;border-left:6px solid {c_};background:#FFFFFF;padding:0 16px;display:flex;align-items:center">'
             + p(f"font-family:{MONO};font-size:21px;color:{INK};white-space:nowrap;overflow:hidden", e(t_)) + '</div>')
o.append(tag(RX, 660, "두 번째로 꺼낼 때는 이미 [] 예요", RED, 7, 30, lead=False))
o.append(p(f"position:absolute;left:{RX}px;top:716px;width:694px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "setCart는 다음 그림을 예약할 뿐이라, 같은 순간의 저장 effect는 아직 [] 를 봐요.", fade(8)))
W("order", o, "개발 서버에서 일어난 일을 한 줄씩 따라가요. 첫 번째 실행에서 불러오기 effect가 서랍에서 3잔이 든 글자를 꺼내요. setCart로 3잔을 넣지만, 이건 다음 그림을 예약하는 것이라 지금 cart는 아직 빈 배열이에요. 이어서 같은 순간에 저장 effect가 실행되고, 지금 cart인 빈 배열을 서랍에 넣어요. 3잔이 덮어써졌어요. 그다음 StrictMode가 effect를 한 번 더 실행해요. 이번에 꺼낸 값은 방금 덮어쓴 빈 배열이에요. 그래서 3잔이 돌아오지 않아요. 왼쪽 아래는 같은 코드에 console.log를 넣고 새로고침했을 때 실제로 찍힌 줄 가운데 앞의 네 줄이에요. 첫 줄은 3잔 글자를 읽었고, 그 뒤로는 모두 빈 배열이에요." + PRET + CONS)

# ---------- lazy initial ----------
o = [sec("lazy")] + head(P4, "처음 값 자리에서 서랍을 읽어요")
elz = ed("lazy", "App.tsx", a=7, b=16, top=200, w=1120, fs=30)
o.append(elz.html())
i0 = elz.find("useState<CartItem[]>(() => {")
o.append(elz.boxw(1, i0, "() => {", OR))
o.append(dtag(elz, i0 + 3, "값 대신 함수를 줘요", OR, 1, 24))
i1 = elz.find("localStorage.getItem")
o.append(elz.tint(2, i1, 2, DRAWER, 0.24))
o.append(dtag(elz, i1 + 1, "없으면 []", EFF, 2, 24))
i2 = elz.find("useEffect")
o.append(elz.tint(3, i2, 3, GRAY, 0.18))
o.append(dtag(elz, i2, "저장은 그대로", GRAY, 3, 24))
LX = 1290
o.append(sat_label(LX, 200, "처음 값을 주는 두 가지", INK, fade(4), 24))
o.append(chip(LX, 244, "useState(값)", MEM, rise(4), 26))
o.append(p(f"position:absolute;left:{LX}px;top:306px;width:534px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "그 값을 처음 값으로 써요", fade(4)))
o.append(chip(LX, 384, "useState(() => 값)", OR, rise(5), 26))
o.append(p(f"position:absolute;left:{LX}px;top:446px;width:534px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "처음 그릴 때 함수를 한 번 불러서, 돌려준 값을 처음 값으로 써요", fade(5)))
o.append(f'<div{rise(6)} style="position:absolute;left:{LX}px;top:590px;width:534px;box-sizing:border-box;border-left:8px solid {EFF};padding:6px 0 6px 24px">'
         + p(f"font-size:30px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", "첫 그림부터 cart가 3잔이에요")
         + p(f"margin-top:10px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "그래서 저장 effect가 처음 실행될 때도 3잔을 넣어요. 덮어써도 같은 값이에요.") + '</div>')
FY3 = elz.top + elz.h + 60
fl3 = [("처음 그릴 때 함수 실행", OR), ("서랍에서 3잔", DRAWER), ("첫 그림부터 3잔", EFF), ("저장 effect도 3잔", EFF)]
fx = 96
for k, (t_, c_) in enumerate(fl3):
    o.append(chip(fx, FY3, e(t_), c_, rise(6), 24, mono=False))
    w_ = tw(t_, 24) + 44
    if k < len(fl3) - 1:
        o.append(arrow(fx + w_ + 8, FY3 + 28, fx + w_ + 44, FY3 + 28, GRAY, 6, 4, 12))
    fx += w_ + 56
o.append(why("처음 값을 서랍에서 바로 정하면, 저장 effect보다 먼저 읽게 돼서 순서 문제가 없어요.", 7))
W("lazy", o, "고치는 방법은 처음 값 자리에서 서랍을 읽는 거예요. useState에 값 대신 함수를 줄 수 있어요. 그러면 처음 그릴 때 그 함수를 한 번만 불러서, 돌려준 값을 처음 값으로 써요. 함수 안에서 getItem으로 꺼내고, 있으면 JSON.parse로 되돌리고, 없으면 빈 배열을 돌려줘요. 이러면 첫 그림부터 cart가 3잔이에요. 저장 effect가 처음 실행될 때도 3잔을 넣으니까 덮어써도 같은 값이에요. 자바스크립트 4강과 6강에서 본 것처럼 함수를 값으로 넘기는 모양이에요." + PRET)

# ---------- lazy result: compare ----------
o = [sec("lazyok")] + head(P4, "F5를 눌러도 3잔이 그대로예요")
CW = 1000
bA = Browser(0, 0, CW, "le_reload", h_css=300)
bB = Browser(0, 0, CW, "lazy_reload", h_css=300)
o.append(compare("cmp-lz", 96, 210, CW, bA.h, bA.html(), bB.html(), 50))
o.append(sat_label(96, 210 + bA.h + 20, "◀ effect로 읽기", RED, "", 26))
o.append(p(f"position:absolute;left:{96 + CW - 400}px;top:{210 + bA.h + 20}px;width:400px;text-align:right;font-size:26px;font-weight:700;color:{EFF}", "처음 값 함수로 읽기 ▶"))
o.append(p(f"position:absolute;left:96px;top:{210 + bA.h + 80}px;width:{CW}px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "가운데 막대를 끌어 보세요. 둘 다 3잔을 담고 F5를 누른 화면이에요.", fade(1)))
o.append(sat_label(1170, 206, "F5 뒤 서랍 · effect로 읽기", RED, fade(2), 26))
o.append(drawer(1170, 250, 654, [("cart", "[]")], 2, 24))
o.append(sat_label(1170, 440, "F5 뒤 서랍 · 처음 값 함수로 읽기", EFF, fade(3), 26))
o.append(drawer(1170, 484, 654, [("cart", FULL)], 3, 22))
W("lazyok", o, "두 방식으로 3잔을 담고 새로고침한 화면을 겹쳐 놓았어요. 가운데 막대를 끌어서 비교해 보세요. 왼쪽 effect로 읽기는 0잔이고 서랍도 빈 배열이에요. 오른쪽 처음 값 함수로 읽기는 3잔 그대로이고, 서랍에도 아메리카노 2잔과 모카 1잔이 남아 있어요. 개발 서버의 StrictMode에서도 같은 결과예요. 저장 effect는 그대로 두고, 불러오기만 처음 값 자리로 옮겼어요. 이게 오늘의 완성 모양이에요." + SHOT + APPT)

# ---------- compare the two ways over time ----------
o = [sec("vs")] + head(P4, "언제 읽는지가 달라요")
TX0, TW_ = 520, 1300
o.append(p(f"position:absolute;left:{TX0}px;top:214px;width:420px;font-size:28px;font-weight:700;color:{SUB}", "처음 그림"))
o.append(p(f"position:absolute;left:{TX0 + 440}px;top:214px;width:420px;font-size:28px;font-weight:700;color:{SUB}", "effect 실행"))
o.append(p(f"position:absolute;left:{TX0 + 880}px;top:214px;width:420px;font-size:28px;font-weight:700;color:{SUB}", "다음 그림"))
o.append(arrow(TX0, 268, TX0 + TW_, 268, GRAY, None, 3, 16))
rows_v = [("effect로 읽기", RED, ["cart = []", "읽기 + 저장([]) 같이", "개발 서버: 0잔"], 1),
          ("처음 값 함수로", EFF, ["읽어서 cart = 3잔", "저장(3잔)", "3잔 그대로"], 3)]
for k, (t_, c_, cells, od) in enumerate(rows_v):
    y = 320 + k * 240
    o.append(p(f"position:absolute;left:96px;top:{y + 40}px;width:400px;font-size:34px;font-weight:900;color:{c_}", e(t_), rise(od)))
    for j, cell in enumerate(cells):
        bad = c_ == RED and j > 0
        o.append(f'<div{rise(od + (1 if j else 0))} style="position:absolute;left:{TX0 + j * 440}px;top:{y}px;width:400px;height:150px;box-sizing:border-box;border-radius:16px;background:{"#FBEDED" if bad else "#FFFFFF"};border:3px solid {c_ if (bad or c_ == EFF) else LINE};display:flex;align-items:center;justify-content:center;padding:0 20px">'
                 + p(f"font-family:{MONO};font-size:27px;font-weight:700;text-align:center;color:{c_ if j else INK};word-break:keep-all", e(cell)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:830px;width:1728px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "effect로 읽으면 저장 effect와 같은 순간에 실행돼요. 저장과 같이 쓸 때는 <b>처음 값 함수</b>로 읽어요.", fade(5)))
W("vs", o, "두 방식을 시간 순서로 나란히 놓았어요. effect로 읽으면 처음 그림은 빈 배열이고, effect가 실행될 때 읽기와 저장이 같은 순간에 일어나요. 그래서 개발 서버에서는 빈 배열이 서랍을 덮어써서 0잔이 됐어요. 처음 값 함수로 읽으면 처음 그림부터 3잔이고, 저장 effect도 3잔을 넣어요. 수업에서 effect로 불러오기를 연습한 것도 좋은 연습이에요. 저장 effect와 같이 쓸 때는 처음 값 함수가 더 안전해요." + PRET)

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
P5 = "5. 자주 나는 오류와 함정"

# e_object
o = [sec("eobj")] + head(P5, "stringify를 빼먹으면 TypeScript가 먼저 알려 줘요")
msg, code, _, ln, col = tsc_msg("e_object")
a_, b_ = rng("e_object", "App.tsx", "useEffect(() => {", "[cart]);")
ee1 = ed("e_object", "App.tsx", a=a_, b=b_, top=200, w=1130, fs=30, h=400, squig={0: "__"})
sq = [i for i, l in enumerate(ee1.lines) if "setItem" in l][0]
o.append(ee1.html())
o.append(squigly(ee1, sq, "cart", 1))
o.append(hover(ee1.left + 330, ee1.ly(sq + 1) + 10, 760, msg, code, 1))
o.append(tag(96, 650, "배열을 setItem에 그냥 줬어요. 둘째 자리는 글자여야 해요", INK, 2, 30, lead=False))
o.append(p(f"position:absolute;left:96px;top:710px;width:1130px;font-size:28px;line-height:1.6;color:{SUB};word-break:keep-all", "고치기: <b>JSON.stringify(cart)</b>로 글자로 바꿔서 넣어요.", fade(4)))
bo = Browser(BX - 40, 200, BW + 40, "e_object", h_css=300)
o.append(bo.html())
o.append(tag(BX - 40, 200 + bo.h + 40, "검사를 무시하고 실행하면 서랍에 이런 글자가 들어가요", RED, 3, 24, lead=False))
o.append(apptab(BX - 40, 200 + bo.h + 80, BW + 40, SH["e_object"]["ls"], 20, rise(3)))
W("eobj", o, "setItem의 둘째 자리에 cart를 그대로 넣으면 VS Code가 빨간 밑줄을 그어요. CartItem 배열은 글자 자리에 줄 수 없다는 뜻이에요. TypeScript를 쓰면 이 실수를 코드를 실행하기 전에 알려 줘요. 검사를 무시하고 그냥 실행하면 서랍에는 object Object 글자가 들어가요. 오른쪽 Application 표가 그 모습이에요. 배열 안에 객체가 두 개 있어서 object Object가 쉼표로 이어져 있어요. 고치는 방법은 JSON.stringify로 글자로 바꿔서 넣는 거예요." + TSC + APPT + CLIP)

# e_null
o = [sec("enull")] + head(P5, "서랍이 비었을 때 null을 parse하면 멈춰요")
msg, code, _, ln, col = tsc_msg("e_null")
a_, b_ = rng("e_null", "App.tsx", "const [cart, setCart]", "});")
en = ed("e_null", "App.tsx", a=a_, b=b_, top=200, w=1130, fs=30, h=400, squig={0: "__"})
o.append(en.html())
o.append(squigly(en, 1, 'localStorage.getItem("cart")'))
o.append(hover(en.left + 200, en.ly(2) + 12, 820, msg, code, 1))
rows = con_rows("e_null", "e_null")
o.append(tag(96, 650, "그대로 실행하면 첫 방문에서 화면이 멈춰요", RED, 2, 28, lead=False))
o.append(console(96, 700, 1130, rows, 24, rise(2)))
bn = Browser(BX - 40, 200, BW + 40, "e_null", h_css=300)
o.append(bn.html())
o.append(sat_label(BX + 150, 200 + 56 + 120, "빈 화면", GRAY, fade(2)))
o.append(tag(BX - 40, 200 + bn.h + 50, "고치기: 없을 때를 위한 [] 를 준비해요", EFF, 3, 26, lead=False))
o.append(p(f"position:absolute;left:{BX - 40}px;top:{200 + bn.h + 100}px;width:{BW + 40}px;font-family:{MONO};font-size:24px;line-height:1.5;color:{INK}", "saved ? JSON.parse(saved) : []", fade(3)))
W("enull", o, "getItem이 돌려주는 값은 글자 또는 null이에요. 그런데 JSON.parse는 글자만 받아요. VS Code가 string 또는 null은 string 자리에 줄 수 없다고 알려 줘요. 이 경고를 무시하고 실행하면, 처음 오는 손님은 서랍이 비어 있어서 null이 parse로 들어가요. 결과로 cart가 null이 되고, cart.reduce를 부르는 순간 Cannot read properties of null 오류가 나면서 화면이 멈춰요. 고치는 방법은 값이 있는지 먼저 보고, 없으면 빈 배열을 쓰는 거예요." + TSC + CONS + SHOT)

# e_broken
o = [sec("ebroken")] + head(P5, "서랍 값이 망가져 있으면 화면이 하얗게 비어요")
rows = con_rows("e_broken", "e_broken")
bb2 = Browser(96, 200, 520, "e_broken", h_css=300)
o.append(bb2.html())
o.append(sat_label(96 + 190, 200 + 56 + 110, "빈 화면", GRAY, fade(1)))
o.append(console(660, 200, 1164, rows, 26, rise(2)))
ATY = 200 + 48 + len(rows) * 58 + 50
o.append(apptab(660, ATY, 1164, SH["e_broken"]["ls"], 26, rise(3), hl="cart"))
o.append(tag(96, 200 + bb2.h + 50, "앞에서 잘못 저장해 둔 값이 남아 있어요", RED, 3, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:{200 + bb2.h + 110}px;width:520px;font-size:28px;line-height:1.6;color:{SUB};word-break:keep-all", "코드를 고쳐도 서랍의 옛 값이 그대로라서 계속 멈춰요.", fade(4)))
FXY = ATY + apph(SH["e_broken"]["ls"], 26) + 60
o.append(chip(660, FXY, "지우기", DRAWER, rise(5), 26, mono=False))
o.append(p(f"position:absolute;left:820px;top:{FXY + 4}px;width:1000px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "Application 탭에서 줄을 골라 Delete, 또는 Console에서 <b>localStorage.removeItem(\"cart\")</b>", fade(5)))
o.append(chip(660, FXY + 120, "막기", EFF, rise(6), 26, mono=False))
o.append(p(f"position:absolute;left:820px;top:{FXY + 124}px;width:1000px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "읽는 코드를 <b>try / catch</b>로 감싸요 (다음 장)", fade(6)))
W("ebroken", o, "앞에서 stringify 없이 저장했던 값이 서랍에 남아 있다고 해 볼게요. 이 값을 불러오는 코드가 JSON.parse를 부르면 object Object는 올바른 JSON이 아니라는 SyntaxError가 나요. 화면은 하얗게 비어요. 무서운 건 코드를 고쳐도 서랍에 옛 값이 그대로 남아서 계속 멈춘다는 거예요. 이럴 때는 F12 Application 탭에서 값을 지우거나, 값이 깨져 있어도 앱이 멈추지 않게 try catch로 막아 줘요. 바로 다음 장이에요." + CONS + APPT + SHOT)

# e_try
o = [sec("etry")] + head(P5, "깨진 값은 try / catch로 막아요 (자바스크립트 10강)")
a_, b_ = rng("e_try", "App.tsx", "const [cart, setCart]", "});")
et = ed("e_try", "App.tsx", a=a_, b=b_, top=200, w=1130, fs=26)
o.append(et.html())
it = et.find("try {")
o.append(et.tint(1, it, 4, EFF, 0.22))
o.append(dtag(et, it + 1, "읽다가 오류가 나면", EFF, 1, 24))
ic = et.find("catch")
o.append(et.tint(2, ic + 1, 1, OR, 0.30))
o.append(dtag(et, ic + 1, "빈 장바구니로 시작해요", OR, 2, 24))
bt = Browser(BX - 40, 200, BW + 40, "e_try", h_css=330)
o.append(bt.html())
o.append(box(3, *bt.rect(bar("e_try"), 6), EFF, 5, 14))
o.append(tag(BX - 40, 200 + bt.h + 36, "깨진 값이 있어도 열려요", EFF, 3, 28, lead=False))
o.append(apptab(BX - 40, 200 + bt.h + 86, BW + 40, SH["e_try"]["ls"], 20, rise(4)))
o.append(tag(96, et.top + et.h + 50, "서랍이 깨져 있어도 앱이 열리고, 저장 effect가 새로 저장하면서 고쳐져요", INK, 4, 28, lead=False))
o.append(drawer(96, et.top + et.h + 110, 1130, [("cart", "[]")], 4, 26, tid="et-dr", ids={0: "et-val"}, starts={0: "[object Object]"}))
o.append(text(5, "et-val", "[]"))
o.append(why("서랍은 브라우저 안이라 손님이 직접 고칠 수도 있어요. 읽는 쪽이 늘 깨졌을 때를 대비해요.", 6))
W("etry", o, "자바스크립트 10강에서 배운 try catch를 그대로 가져와요. 서랍에서 읽고 parse하는 줄을 try로 감싸요. 값이 깨져서 오류가 나면 catch로 가서 빈 배열을 돌려줘요. 그러면 깨진 값이 있어도 앱이 열려요. 열린 뒤에는 저장 effect가 빈 배열을 새로 저장하면서 깨진 값이 저절로 고쳐져요. 서랍은 브라우저 안에 있어서 손님이 개발자 도구로 직접 고칠 수도 있어요. 그래서 읽는 쪽은 값이 깨져 있을 때를 늘 생각해 둬요." + PRET + SHOT + APPT)

# e_key
o = [sec("ekey")] + head(P5, "이름 한 글자 오타는 오류 없이 값을 잃어요")
ek = edr("e_key", "App.tsx", "const [cart, setCart]", "[cart]);", top=200, w=1130, fs=26)
o.append(ek.html())
ik = ek.find('getItem("carts")')
o.append(ek.boxw(1, ik, '"carts"', RED))
o.append(dtag(ek, ik, "꺼낼 때 이름이 달라요", RED, 1, 24))
isk = ek.find('setItem("cart"')
o.append(ek.boxw(2, isk, '"cart"', EFF))
o.append(dtag(ek, isk, "저장할 때 이름", EFF, 2, 24))
bk = Browser(BX - 40, 200, BW + 40, "e_key", h_css=330)
o.append(bk.html())
o.append(box(3, *bk.rect(bar("e_key"), 6), RED, 5, 14))
o.append(tag(BX - 40, 200 + bk.h + 36, "오류 없이 0잔이 돼요", RED, 3, 28, lead=False))
o.append(apptab(BX - 40, 200 + bk.h + 86, BW + 40, SH["e_key"]["ls"], 20, rise(4)))
o.append(tag(96, ek.top + ek.h + 50, "없는 이름은 null이라서 오류가 안 나요. 그래서 저장하는 effect가 [] 로 덮어써요", INK, 4, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:{ek.top + ek.h + 110}px;width:1130px;font-size:28px;line-height:1.6;color:{SUB};word-break:keep-all", "고치기: 이름을 상수 한 곳에 적고 저장과 불러오기가 같이 써요.", fade(4)))
W("ekey", o, "불러오는 줄에서 이름을 carts로 잘못 적었다고 해 볼게요. 서랍에 그런 이름이 없으니 getItem은 null을 돌려주고, 빈 배열로 시작해요. 오류가 하나도 안 나요. 게다가 저장 effect가 빈 배열을 cart 이름으로 덮어써서, 모아 둔 3잔까지 지워져요. 오른쪽 Application 표에서 cart가 대괄호만 남은 걸 볼 수 있어요. 이름이 틀려도 알려 주지 않으니, 저장과 불러오기에 같은 이름을 쓰도록 한 곳에 적어 두는 습관을 들여요. 문제가 생기면 Application 탭부터 열어 봐요." + PRET + SHOT + APPT)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"
o = [sec("xclear")] + head(P6, "비우기를 누르면 빈 배열이 저장돼요")
a_, b_ = rng("lazy", "App.tsx", "function handleClear", "}")
xc = ed("lazy", "App.tsx", a=a_, b=b_, top=200, w=900, fs=28)
o.append(xc.html())
o.append(xc.tint(1, 1, 1, MEM, 0.28))
o.append(dtag(xc, 1, "state만 비워요", MEM, 1, 26))
o.append(p(f"position:absolute;left:96px;top:{xc.top + xc.h + 40}px;width:1000px;font-size:30px;line-height:1.6;color:{INK};word-break:keep-all", "저장 effect가 알아서 서랍에도 <b>[]</b>를 저장해요. 비우기 함수에 저장 줄을 또 쓰지 않아요.", fade(2)))
# shift: put second browser right of the code
bx = Browser(1100, 200, 720, "lazy_clear", h_css=330)
o.append(bx.html())
o.append(box(3, *bx.rect(bar("lazy_clear"), 6), EFF, 5, 14))
o.append(tag(1100, 200 + bx.h + 36, "비우기 → 새로고침해도 0잔", EFF, 3, 28, lead=False))
o.append(apptab(1100, 200 + bx.h + 86, 720, SH["lazy_clear"]["ls"], 22, rise(4)))
o.append(p(f"position:absolute;left:96px;top:{xc.top + xc.h + 190}px;width:1000px;font-size:28px;line-height:1.6;color:{SUB};word-break:keep-all", "비우기 함수에서 <b>removeItem(\"cart\")</b>를 불러도 저장 effect가 다시 []를 넣어요. 이름까지 빼려면 저장 effect에서 장바구니가 비었을 때 removeItem을 불러요.", fade(5)))
FY4 = xc.top + xc.h + 300
fl4 = [("비우기 클릭", INK), ("setCart([])", MEM), ("저장 effect", EFF), ('"[]" 저장', DRAWER)]
fx = 96
for k, (t_, c_) in enumerate(fl4):
    o.append(chip(fx, FY4, e(t_), c_, rise(6), 24, mono=k in (1, 3)))
    w_ = tw(t_, 24) + 44
    if k < len(fl4) - 1:
        o.append(arrow(fx + w_ + 8, FY4 + 28, fx + w_ + 50, FY4 + 28, GRAY, 6, 4, 12))
    fx += w_ + 62
W("xclear", o, "비우기 버튼은 setCart를 빈 배열로 바꿔요. 그러면 cart가 바뀌었으니 저장 effect가 알아서 서랍에도 빈 배열 글자를 저장해요. 그래서 비우기 함수 안에 저장하는 줄을 또 쓰지 않아도 돼요. 오른쪽은 3잔을 담고 비우기를 누른 뒤 새로고침한 화면이에요. 장바구니는 0잔이고 서랍에는 빈 배열이 있어요. 비우기 함수에 removeItem을 적어도 cart 이름은 남아요. 저장 effect가 바로 이어서 빈 배열을 다시 넣기 때문이에요. 이름까지 빼고 싶으면 저장 effect에서 장바구니가 비었는지 보고, 비었으면 setItem 대신 removeItem을 불러요." + PRET + SHOT + APPT)

o = [sec("xsearch")] + head(P6, "검색어도 같은 방법으로 기억해요")
a_, b_ = rng("ex_search", "components/MenuList.tsx", "const [keyword", "[keyword]);")
xs = ed("ex_search", "components/MenuList.tsx", a=a_, b=b_, top=200, w=1130, fs=26)
o.append(xs.html())
ix = xs.find('localStorage.getItem("keyword")')
o.append(xs.boxw(1, ix, 'localStorage.getItem("keyword") ?? ""', DRAWER))
o.append(dtag(xs, ix, "없으면 빈 글자", DRAWER, 1, 22))
iw = xs.find('localStorage.setItem("keyword"')
o.append(xs.tint(2, iw - 1, 3, EFF, 0.22))
o.append(dtag(xs, iw, "stringify 필요 없어요", EFF, 2, 22))
bs = Browser(BX - 40, 200, BW + 40, "ex_search_full", h_css=560)
o.append(bs.html())
inp = dom("ex_search_full")["input"][0]["rect"]
o.append(box(3, *bs.rect(inp, 6), DRAWER, 5, 12))
o.append(tag(BX - 40, 200 + bs.h + 36, "새로고침 뒤: 검색칸과 3잔이 그대로", EFF, 3, 26, lead=False))
o.append(p(f"position:absolute;left:96px;top:{xs.top + xs.h + 40}px;width:1130px;font-size:28px;line-height:1.6;color:{SUB};word-break:keep-all", "<b>shown</b> 줄은 11강에서 만든 그대로 두고 나머지만 옮겨요. 글자는 이미 글자라서 JSON을 거치지 않아요. 비었을 때를 위한 <b>??</b>는 자바스크립트 11강에서 배운 그대로예요.", fade(4)))
o.append(sat_label(96, xs.top + xs.h + 150, "서랍에 이름이 둘이에요", DRAWER, fade(5), 24))
o.append(drawer(96, xs.top + xs.h + 190, 1130, [("keyword", "모"), ("cart", short(FULL, 44))], 5, 24))
W("xsearch", o, "검색어도 새로고침하면 사라지니까 같은 방법으로 기억할 수 있어요. 처음 값은 getItem으로 읽고, 없으면 자바스크립트 11강에서 배운 ??로 빈 글자를 써요. 검색어는 이미 글자라서 JSON을 거칠 필요가 없어요. 저장은 keyword가 바뀔 때 실행되는 effect에서 setItem으로 해요. 화면의 shown 줄은 이름만 거르는 짧은 모양이라, 그대로 옮기면 11강에서 만든 분류와 품절, 가격 조건이 사라져요. 오른쪽은 모카 검색어 모를 입력하고 새로고침한 화면이에요. 검색칸에 글자가 남아 있고 장바구니도 3잔이에요. 서랍에 이름만 다르게 붙이면 여러 값을 따로 기억할 수 있어요." + PRET + SHOT + CLIP)

# what localStorage is not
o = [sec("where")] + head(P6, "어디에 둘까요: state, localStorage, 서버")
hd = ["", "state (메모리)", "localStorage", "서버 (다음 챕터)"]
rows_ = [("새로고침", "사라져요", "남아요", "남아요"), ("다른 기기", "안 보여요", "안 보여요", "보여요"), ("넣을 수 있는 것", "무엇이든", "글자만", "서버가 정해요"), ("어울리는 값", "버튼, 입력 중인 글자", "장바구니, 검색어, 설정", "주문, 회원, 메뉴")]
cx = [96, 520, 940, 1360]
cw = [400, 400, 400, 460]
cc = [INK, MEM, DRAWER, TEAL]
for j, t in enumerate(hd):
    o.append(p(f"position:absolute;left:{cx[j]}px;top:210px;width:{cw[j]}px;font-size:32px;font-weight:900;color:{cc[j]}", t, rise(1)))
for i, r in enumerate(rows_):
    y = 290 + i * 130
    o.append(f'<div{rise(2 + i)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:116px;border-top:2px solid {LINE}"></div>')
    for j, t in enumerate(r):
        o.append(p(f"position:absolute;left:{cx[j]}px;top:{y + 34}px;width:{cw[j] - 20}px;font-size:{30 if j else 28}px;font-weight:{700 if j == 0 else 400};color:{INK if j == 0 else cc[j]};word-break:keep-all", t, rise(2 + i)))
o.insert(3, f'<div{fade(6)} style="position:absolute;left:{cx[2] - 24}px;top:196px;width:{cw[2] + 8}px;height:620px;border-radius:16px;background:#FFF1DC;border:3px solid {DRAWER}"></div>')
o.append(tag(96, 870, "서버에서 받는 방법은 다음 챕터에서 배워요(13강)", INK, 7, 30, lead=False))
W("where", o, "값을 어디에 둘지 한 장으로 비교해요. state는 메모리라서 새로고침하면 사라지지만 무엇이든 넣을 수 있어요. localStorage는 새로고침해도 남지만 글자만 넣을 수 있고, 내 브라우저에만 있어요. 장바구니, 검색어, 설정 같은 내 화면의 값에 어울려요. 서버는 다른 기기에서도 보이고, 주문이나 회원 정보처럼 여러 사람이 같이 보는 값에 어울려요. 서버에서 데이터를 받아 오는 방법은 다음 챕터에서 배워요.")

# trouble
o = [sec("trouble")] + head("막힐 때", "이런 모습이면 이렇게 봐요")
tr = [("새로고침하면 비어요", "읽는 코드가 있나요? 처음 값 자리에서 읽어요", "lazy"),
      ("서랍 값까지 [] 가 돼요", "저장 effect가 처음 값을 덮어썼어요. 처음 값 함수를 써요", "erased"),
      ("[object Object]가 보여요", "setItem에 JSON.stringify(cart)로 넣어요", "eobj"),
      ("첫 방문에서 화면이 멈춰요", "getItem이 null일 수 있어요. saved ? ... : []", "enull"),
      ("SyntaxError ... is not valid JSON", "서랍에 깨진 값이 있어요. try / catch와 Application 탭", "etry"),
      ("오류는 없는데 값이 안 남아요", "저장과 불러오기의 이름이 같은지 봐요", "ekey")]
for i, (a1, b1, ref) in enumerate(tr):
    y = 210 + i * 125
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:104px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {LINE};display:flex;flex-direction:row;align-items:center;padding:0 32px;gap:40px">'
             + p(f"width:640px;flex:none;font-size:30px;font-weight:700;color:{RED}", e(a1)) + p(f"flex:1;font-size:28px;color:{INK};word-break:keep-all", e(b1))
             + p(f"flex:none;font-size:26px;font-weight:700;color:{GRAY}", f"{want.index(ref) + 1}쪽") + '</div>')
W("trouble", o, "막힐 때 이 표를 봐요. 새로고침하면 비어요: 읽는 코드가 있는지, 처음 값 자리에서 읽는지 확인해요. 서랍 값까지 빈 배열이 돼요: 저장 effect가 처음 값을 덮어쓴 거예요. object Object가 보여요: stringify를 빠뜨렸어요. 첫 방문에서 멈춰요: 없을 때 null이에요. is not valid JSON: 서랍에 깨진 값이 있어요. 오류 없이 안 남아요: 이름 오타를 의심해요. 어느 경우든 Application 탭을 먼저 열어서 서랍에 실제로 무엇이 있는지 봐요.")

# recap
o = [sec("recap")] + head("정리", "저장은 effect, 불러오기는 처음 값, 서랍은 글자만")
rc = [(DRAWER, "setItem / getItem / removeItem", "이름과 글자 한 짝을 넣고, 꺼내고, 빼요"), (DRAWER, "JSON.stringify / JSON.parse", "배열과 객체는 글자로 바꿔 넣고 되돌려 꺼내요"),
      (EFF, "useEffect(저장, [cart])", "cart가 바뀔 때마다 서랍에 저장해요"), (EFF, "useState(() => 읽기)", "처음 값은 처음 그리기 전에 서랍에서 꺼내요"),
      (RED, "null과 깨진 값", "saved ? parse : [] 와 try / catch로 막아요"), (TEAL, "다음은 서버", "13강에서 서버의 메뉴를 fetch로 받아 와요")]
for i, (c, a1, b1) in enumerate(rc):
    y = 210 + i * 125
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:104px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;padding:0 32px;gap:40px">'
             + p(f"width:760px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(a1)) + p(f"flex:1;font-size:28px;color:{INK};word-break:keep-all", e(b1)) + '</div>')
W("recap", o, "오늘 배운 것을 여섯 줄로 정리해요. 서랍에는 setItem, getItem, removeItem으로 넣고 꺼내고 빼요. 배열과 객체는 JSON.stringify와 JSON.parse로 글자와 오가요. 저장은 cart가 바뀔 때 실행되는 useEffect에 맡겨요. 불러오기는 처음 값 자리에서 함수로 서랍을 읽어요. 서랍이 비었거나 깨져 있을 때를 늘 생각해요. 다음 챕터에서는 서버에서 메뉴를 받아 와요.")

# cheat sheet
o = [sec("cheatsheet")] + head("한 장 요약", "장바구니 저장과 불러오기 한 번에 보기")
ck = (ST["lazy"]["files"]["App.tsx"].rstrip("\n").split("\n"))
a_, b_ = rng("lazy", "App.tsx", "const [cart, setCart]", "[cart]);")
ec = ed("lazy", "App.tsx", a=a_, b=b_, top=200, w=1130, fs=28)
o.append(ec.html())
i_a = ec.find("useState<CartItem[]>(() => {")
o.append(ec.tint(1, i_a, 4, DRAWER, 0.18))
o.append(dtag(ec, i_a, "불러오기", DRAWER, 1, 26))
i_b = ec.find("useEffect")
o.append(ec.tint(2, i_b, 3, EFF, 0.22))
o.append(dtag(ec, i_b + 1, "저장하기", EFF, 2, 26))
cs = [("서랍에 넣기", 'localStorage.setItem("cart", 글자)'), ("꺼내기 (없으면 null)", 'localStorage.getItem("cart")'), ("빼기", 'localStorage.removeItem("cart")'),
      ("객체 → 글자", "JSON.stringify(cart)"), ("글자 → 객체", "JSON.parse(saved)")]
for i, (a1, b1) in enumerate(cs):
    y = 220 + i * 120
    o.append(p(f"position:absolute;left:1300px;top:{y}px;width:520px;font-size:26px;font-weight:700;color:{SUB}", e(a1), rise(3 + i)))
    o.append(p(f"position:absolute;left:1300px;top:{y + 38}px;width:520px;font-family:{MONO};font-size:21px;line-height:1.4;color:{INK};word-break:break-all", light(b1), rise(3 + i)))
W("cheatsheet", o, "오늘 만든 코드를 한 장에 모았어요. 위쪽 useState 처음 값 함수가 불러오기고, 아래쪽 useEffect가 저장하기예요. 오른쪽은 서랍의 다섯 가지 줄이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요." + PRET)

# ---------- order and toc ----------
PARTS = [("Lightbulb", MEM, "왜 필요한가", "why", "big"), ("Key", DRAWER, "서랍 쓰는 법 (Console)", "smallest", "apptab"),
         ("Activity", EFF, "useEffect 다시 보기", "deps", "strict"), ("Database", MAG, "장바구니에 붙이기", "save", "vs"),
         ("Warning", RED, "오류와 함정", "eobj", "ekey"), ("Star", TEAL, "실제 상황", "xclear", "where")]
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "서랍 쓰는 법", "start": "smallest"}
SECTIONS["p3"] = {"description": "useEffect 다시 보기", "start": "deps"}
SECTIONS["p4"] = {"description": "장바구니에 붙이기", "start": "save"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "eobj"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "xclear"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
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
    rng_ = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng_}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 새로고침하면 장바구니가 비는 장면에서 시작해서, state와 브라우저 서랍의 차이를 봐요. 2파트는 Console에서 setItem, getItem, removeItem을 쳐 보고, 글자만 들어가는 서랍에 JSON.stringify와 parse로 배열을 넣는 법을 봐요. 3파트는 9강의 useEffect를 다시 보고, 개발 서버가 effect를 두 번 실행한다는 것을 확인해요. 4파트는 장바구니 저장과 불러오기를 붙이고, effect로 불러올 때의 함정과 처음 값 함수를 봐요. 5파트는 자주 나는 오류, 6파트는 비우기와 검색어 저장, 어디에 둘지 비교예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T05:00:00Z"}, "lists": "js", "title": "localStorage에 데이터 저장하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
