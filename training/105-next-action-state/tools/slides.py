# Slides of deck 105, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. Zod로 서버에서 검사"
FONTW = ("⚠ [next]/internal/font", "Warning:", "There was an issue", "Import trace", "Client Component Browser", "Server Component",
         "[next]/internal", "./app/layout.tsx", "Failed to download", "If you are offline", "Using a fallback")


def tlines(text, keep_from=None, keep_to=None, drop=()):
    """Lines of a real output, from the first line holding keep_from to the line holding keep_to (inclusive)."""
    ls = text.split("\n")
    a = next(i for i, l in enumerate(ls) if keep_from in l) if keep_from else 0
    b = next(i for i, l in enumerate(ls) if keep_to in l) + 1 if keep_to else len(ls)
    return [l for l in ls[a:b] if not any(d in l for d in drop)]


def devlines(text, want):
    """Lines of a dev log that hold one of the strings in want (the font warnings of the sandbox drop out)."""
    return [l.rstrip() for l in text.split("\n") if any(w in l for w in want) and not any(d in l for d in FONTW)]


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("⨯") or l.startswith("Error") or "error TS" in l or l.startswith("Failed") or "TypeError" in l) else ("dim" if l.startswith(">") or l.startswith("  └─") else "out"))
        r.append((k, l.replace("\t", "   ")))
    return r


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window (the terminal would wrap it)."""
    room = w - 48
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(l, fs) + pre > room:
            while l and tw(l + "…", fs) + pre > room:
                l = l[:-1]
            l = l + "…"
        out.append((k, l))
    return out


def srcview(x, y, w, lines, url, attrs="", fs=20, marks=(), title=None):
    """The browser's view-source page, light. marks: (line index, text, color, order) tinted on its step. Long lines end in …"""
    lh = fs * 1.6
    room = w - 52 - 40
    rows = []
    for k, l in enumerate(lines):
        if tw(l, fs) > room:
            while l and tw(l + "…", fs) > room:
                l = l[:-1]
            l = l + "…"
        t = e(l).replace(" ", "&#160;")
        t = re.sub(r"(&lt;/?)([a-z0-9]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        t = re.sub(r"(&#160;)([a-zA-Z-]+)(=)", lambda m: m.group(1) + f'<span style="color:#994500">{m.group(2)}</span>' + m.group(3), t)
        for (mi, mt, mc, mo) in marks:
            if mi == k:
                c_ = mc.lstrip("#")
                rgba = f"rgba({int(c_[0:2], 16)},{int(c_[2:4], 16)},{int(c_[4:6], 16)},0.22)"
                et_ = e(mt).replace(" ", "&#160;")
                t = t.replace(et_, f'<span{MARK(mo)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {mc}">{et_}</span>', 1)
        rows.append(p(f"height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", t))
    h = int(BAR + 20 + len(lines) * lh + 18)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", e(url))
            + f'</div><div style="padding:20px 26px 0 26px">' + "".join(rows) + '</div></div>'), h


def head_lab(x, y, text, color, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:26px;font-weight:900;color:{color};white-space:nowrap", e(text), attrs)


def mono_line(x, y, text, color, fs=26, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", e(text), attrs)


def light_card(x, y, w, code, fs=24, attrs="", title=None):
    """Light code card (TSX colors for a light background), lines given as text."""
    t = p(f"font-family:{SANS};font-size:20px;font-weight:700;color:{GRAY};margin-bottom:10px", e(title)) if title else ""
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:20px 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
            + t + p(f"font-family:{MONO};font-size:{fs}px;line-height:1.6;white-space:pre", light(code)) + '</div>')


A2 = "app/admin/actions.ts"
MF = "components/MenuForm.tsx"
SB = "components/SubmitButton.tsx"
ADMIN = "localhost:3000/admin"

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 12강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:84px;font-weight:900;line-height:1.14;color:#F6F5F1">폼 결과와 오류 표시<br>(useActionState)</h1>',
       '<p style="font-size:36px;line-height:1.45;color:#BFC6D4">말이 없던 메뉴 추가 폼이<br>서버에서 검사하고 칸마다 알려 줘요</p>']
CX = 1260
FAKE = [("메뉴 이름", "바닐라라떼", None), ("가격", "-500", "가격은 0원보다 커야 해요")]
cov.append(f'<div{rise(2)} style="position:absolute;left:{CX}px;top:250px;width:540px;height:560px;box-sizing:border-box;border-radius:24px;background:#252C3A;padding:44px 46px">'
           + p("font-size:30px;font-weight:900;color:#F6F5F1;margin-bottom:28px", "가게 관리")
           + "".join(p("font-size:20px;color:#9AA4B8;margin-top:14px", lab) + p(f"margin-top:8px;height:58px;box-sizing:border-box;border-radius:12px;border:3px solid {'#FF8A8A' if er else '#7FA6F2'};padding:0 18px;font-size:26px;line-height:52px;color:#F6F5F1", val)
                     + (p("margin-top:8px;font-size:22px;font-weight:700;color:#FF8A8A", er) if er else "") for lab, val, er in FAKE)
           + p("margin-top:30px;width:200px;height:58px;border-radius:12px;background:#E79A2C;font-size:24px;font-weight:900;line-height:58px;text-align:center;color:#1D2330", "메뉴 추가")
           + '</div>')
W("cover", cov, "11강에서 만든 가게 관리 폼은 메뉴를 넣기는 하지만 아무 말이 없어요. 오늘은 액션이 돌려준 값을 화면에 그리는 useActionState를 배워요. Zod로 서버에서 이름과 가격을 검사하고, 틀린 칸 아래에 오류를 보여 줘요. 보내는 동안은 버튼을 막고, 오류가 나도 적은 값이 남게 해요. 이 덱은 수업 내용을 복습하도록 정리했어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Zod 4.6.7, Node.js 26.14.0이에요. 오른쪽 폼 그림은 오늘 만들 화면을 줄여 그린 그림이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "메뉴 추가를 눌러도 폼은 아무 말이 없어요")
HB = hcss("s104_after", 20)
b1 = Browser(96, 250, 820, "s104_filled", ADMIN, h_css=HB)
b2 = Browser(1004, 250, 820, "s104_after", ADMIN, h_css=HB, attrs=rise(2))
o.append(head_lab(96, 196, "누르기 전", FC))
o.append(head_lab(1004, 196, "누른 뒤", FC, rise(2)))
o.append(b1.html())
o.append(b2.html())
bx, by, bw_, bh_ = b1.rect(el("s104_filled", "button"), 0)
o.append(cursor(1, bx + bw_ / 2, by + bh_ / 2))
o.append(arrow(930, by + bh_ / 2, 990, by + bh_ / 2, FC, 2, 5, 16))
o.append(cursor_off(2))
o.append(box(3, *b2.rect(el("s104_after", "li", "바닐라라떼"), 6), OKC, 5, 10))
o.append(ring(3, *b2.rect(el("s104_after", "button"), 26), ERRC, 5))
o.append(caption(250 + b1.h + 34, "칸은 비었고 버튼 아래도 그대로예요. 맨 아래 새 줄을 찾아야 들어간 줄 알아요", 3, INK, 30))
W("why", o, "11강에서 만든 /admin 폼에 바닐라라떼, 5200을 넣고 메뉴 추가를 눌렀어요. 칸이 비고 목록 맨 아래에 한 줄이 생겼어요. 그런데 폼은 잘 들어갔다는 말도, 무엇이 틀렸다는 말도 하지 않아요. 목록이 길면 새 줄을 찾기도 어려워요. 오늘은 액션이 결과를 돌려주고, 폼이 그 결과를 버튼 아래에 그리게 바꿔요." + SHOT + PORTN)

o = [sec("why2")] + head(P1, "curl로 보내면 빈 이름도, -500도, abc도 그대로 저장돼요")
aid = RES["s104Hidden"][0][0]
TROWS = [("cmd", 'curl … --form-string "name=" --form-string "price=-500"'), ("out", RES["curl104"][0]),
         ("cmd", 'curl … --form-string "name=수상한메뉴" --form-string "price=abc"'), ("out", RES["curl104"][1]),
         ("cmd", "tail -n 15 data/menus.json")] + [("out", l) for l in RES["curl104Tail"].rstrip("\n").split("\n")]
t1, t1h, t1l = term(96, 196, 1010, TROWS, 21, "next-cafe")
o.append(t1)
ix = lambda s, nth=0: [i for i, (k, l) in enumerate(TROWS) if s in l][nth]
o.append(tint(1, 112, t1l(ix('"name": ""')) - 16, 978, 32, "#FF7B72", 0.25))
o.append(tint(1, 112, t1l(ix('"price": -500')) - 16, 978, 32, "#FF7B72", 0.25))
o.append(tint(2, 112, t1l(ix('"price": null')) - 16, 978, 32, "#FF7B72", 0.25))
bb = Browser(1150, 196, 674, "s104_bad", ADMIN, h_css=hcss("s104_bad", 20), attrs=rise(3))
o.append(bb.html())
r5, r6 = el("s104_bad", "li", nth=4), el("s104_bad", "li", nth=5)
o.append(box(3, *bb.rect([r5[0], r5[1], 300, r5[3] * 2], 4), ERRC, 5, 10))
o.append(tag(1150, 196 + bb.h + 44, "이름 없는 -500원, 가격 없는 수상한메뉴", ERRC, 3, 26, lead=False))
o.append(tag(96, 196 + t1h + 44, "브라우저의 required와 type=\"number\"를 거치지 않은 요청이에요", SUB, 4, 26, lead=False))
o.append(tag(96, 196 + t1h + 92, "Server Action은 POST 한 번이면 누구나 부를 수 있어요. 검사는 서버에서 해야 해요", ERRC, 4, 28, lead=False))
W("why2", o, "11강의 폼에는 required와 type=number가 있어서 브라우저에서 누를 때는 빈칸을 막아 줘요. 하지만 그건 브라우저가 화면에서 지키는 약속이에요. 11강에서 본 것처럼 Server Action은 숨은 칸 하나와 POST 요청이면 불려요. curl로 이름은 비우고 가격은 -500을, 또 가격에 abc를 보내면 둘 다 200으로 끝나요. menus.json을 열면 이름이 빈 메뉴와 가격이 null인 메뉴가 저장돼 있어요. Number(\"abc\")는 NaN이고 JSON에는 null로 적혀요. 그래서 값 검사는 서버의 액션 안에서 해야 해요. 확인했으면 두 메뉴는 menus.json에서 지워요." + f" curl 줄은 앞부분(-s -o /dev/null -w, Origin 머리글, 주소, 숨은 칸 {aid}=)을 …로 줄였어요. 숨은 칸 이름의 숫자는 컴퓨터마다 달라요." + TERM + SHOT + PORTN)

# big picture
o = [sec("big")] + head(P1, "폼이 보내면 서버가 검사하고, 돌려준 값(state)이 화면에 그려져요")
LX, LW, RX, RW, TY, BH = 96, 700, 1124, 700, 220, 600
o.append(f'<div style="position:absolute;left:{LX}px;top:{TY}px;width:{LW}px;height:{BH}px;box-sizing:border-box;border-radius:20px;border:4px solid {FC};background:#FFFFFF"></div>')
o.append(head_lab(LX + 34, TY + 26, "브라우저 · MenuForm ('use client')", FC))
o.append(mono_line(LX + 34, TY + 82, "<form action={formAction}>", FC, 26))
for k, (lab, val, er) in enumerate([("메뉴 이름", "바닐라라떼", None), ("가격", "-500", "가격은 0원보다 커야 해요")]):
    yy = TY + 160 + k * 140
    o.append(p(f"position:absolute;left:{LX + 34}px;top:{yy}px;width:420px;height:62px;box-sizing:border-box;border-radius:12px;border:3px solid {'#C9C4B8' if not er else ERRC};padding:0 18px;font-size:26px;line-height:56px;color:{INK}", val))
    o.append(p(f"position:absolute;left:{LX + 470}px;top:{yy + 14}px;font-size:22px;color:{GRAY}", lab))
    if er:
        o.append(p(f"position:absolute;left:{LX + 34}px;top:{yy + 72}px;font-size:24px;font-weight:700;color:{ERRC}", er, fade(4)))
o.append(p(f"position:absolute;left:{LX + 34}px;top:{TY + 430}px;width:190px;height:58px;border-radius:12px;background:#B45309;font-size:24px;font-weight:900;line-height:58px;text-align:center;color:#FFFFFF", "메뉴 추가"))
o.append(p(f"position:absolute;left:{LX + 34}px;top:{TY + 516}px;font-size:26px;font-weight:700;color:{STC}", "입력한 내용을 확인해 주세요", fade(4)))
o.append(f'<div style="position:absolute;left:{RX}px;top:{TY}px;width:{RW}px;height:{BH}px;box-sizing:border-box;border-radius:20px;border:4px solid {AC};background:#FFFFFF"></div>')
o.append(head_lab(RX + 34, TY + 26, 'Next 서버 · actions.ts ("use server")', AC))
o.append(mono_line(RX + 34, TY + 96, "createMenu(prevState, formData)", AC, 26))
o.append(mono_line(RX + 34, TY + 196, "MenuSchema.safeParse(values)", ZC, 26, fade(2)))
o.append(mono_line(RX + 64, TY + 286, "실패 → { message, errors, values }", ERRC, 24, fade(3)))
o.append(mono_line(RX + 64, TY + 346, "성공 → addMenu · updateTag", OKC, 24, fade(3)))
o.append(mono_line(RX + 64 + tw("성공 → ", 24), TY + 396, "{ message }", OKC, 24, fade(3)))
o.append(p(f"position:absolute;left:{RX + 34}px;top:{TY + 470}px;width:{RW - 68}px;font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", "Zod 스키마 한 곳에 이름과 가격 규칙을 적어요", fade(2)))
YP, YR = TY + 120, TY + 470
o.append(arrow(LX + LW + 10, YP, RX - 12, YP, FC, 1, 5, 18))
o.append(label((LX + LW + RX) / 2, YP - 40, "POST · formData", FC, 1, 22))
o.append(svgpath("big-post", f"M{LX + LW + 10},{YP} L{RX - 30},{YP}"))
o.append(dot(RX - 30, YP, "보내요", FC, PATH(1, "big-post", 900), 20))
o.append(arrow(RX - 12, YR, LX + LW + 10, YR, STC, 4, 5, 18))
o.append(label((LX + LW + RX) / 2, YR + 40, "return → state", STC, 4, 22))
o.append(svgpath("big-ret", f"M{RX - 12},{YR} L{LX + LW + 30},{YR}"))
o.append(dot(LX + LW + 30, YR, "state", STC, PATH(4, "big-ret", 900), 20))
o.append(caption(TY + BH + 40, "useActionState가 돌려받은 값을 state로 들고 있다가 화면을 다시 그려요", 5, SUB, 30))
W("big", o, "오늘의 큰 그림이에요. 왼쪽은 브라우저예요. 폼을 'use client' 컴포넌트 MenuForm으로 옮기고, useActionState가 준 formAction을 form의 action에 넣어요. 메뉴 추가를 누르면 폼 내용이 POST로 서버에 가요. 오른쪽 서버에서는 액션 createMenu가 prevState와 formData를 받아요. 그 안에서 Zod 스키마로 이름과 가격을 검사해요. 틀렸으면 메시지와 칸별 오류, 적은 값을 돌려주고, 맞으면 메뉴를 저장하고 성공 메시지를 돌려줘요. 돌려준 값은 브라우저의 state가 되고, 화면은 그 state로 칸 아래 빨간 오류와 메시지를 그려요. 2파트에서 가장 작은 모양부터 만들어요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "액션이 (prevState, formData)를 받고 결과를 return해요")
ea = ed("step2", A2, left=96, top=196, w=1120, fs=23)
o.append(ea.html())
L_TYPE, L_SIG, L_RET = ea.find("export type"), ea.find("export async function"), ea.find("return {")
o.append(ea.lsp(1, L_TYPE, 3, STC))
o.append(tag(1250, ea.cy(L_TYPE + 1), "돌려줄 값의 모양 (타입)", STC, 1, 28))
o.append(ea.lsp(2, L_SIG, 4, AC))
o.append(tag(1250, ea.cy(L_SIG + 1), "첫째 칸: 지난번 state", AC, 2, 24))
o.append(tag(1250, ea.cy(L_SIG + 2), "둘째 칸: 폼 내용", AC, 2, 24))
o.append(ea.lsp(3, L_RET, 1, STC))
o.append(tag(1250, ea.cy(L_RET), "이 객체가 화면의 state가 돼요", STC, 3, 28))
o.append(lspot_off(4))
o.append(sat_label(1250, 210, "11강의 모양: createMenu(formData)", GRAY, "", 24))
o.append(why("return이 없으면 폼은 잘 들어갔는지, 무엇이 틀렸는지 알 길이 없어요"))
W("min1", o, "먼저 app/admin/actions.ts를 고쳐요. 11강의 createMenu는 formData 하나만 받고 아무것도 돌려주지 않았어요. 이제 맨 위에 돌려줄 값의 모양을 MenuFormState 타입으로 정해요. 지금은 message 한 칸이에요. 함수는 두 칸을 받아요. 첫째 칸 prevState에는 지난번에 돌려준 값이, 둘째 칸 formData에는 폼 내용이 들어와요. 끝에서 메시지를 담은 객체를 return해요. addMenu가 돌려준 메뉴의 이름을 써서 바닐라라떼 메뉴를 추가했어요처럼 만들어요. 이 return 값이 다음 장의 폼에서 state가 돼요." + PRET)

o = [sec("min2")] + head(P2, "폼을 'use client'의 MenuForm으로 옮기고 useActionState를 불러요")
FL = F("step2", MF)
i_ret = next(i for i, l in enumerate(FL) if "state.message &&" in l)
m1 = ed("step2", MF, left=96, top=196, w=1150, fs=21, a=0, b=12)
o.append(m1.html())
m2 = ed("step2", MF, left=96, top=196 + m1.h + 22, w=1150, fs=21, a=i_ret, b=i_ret + 5)
o.append(m2.html())
o.append(m1.boxw(1, 0, '"use client"', FC))
o.append(tag(1290, m1.cy(0), "훅은 브라우저 컴포넌트에서만 (5강)", FC, 1, 26))
L_H = next(i for i, l in enumerate(m1.lines) if "useActionState(" in l and "const" in l)
o.append(m1.under(2, L_H, "useActionState(createMenu, initialState)", STC))
o.append(tag(1290, m1.cy(L_H), "useActionState(액션, 처음 state)", STC, 2, 26))
L_F = next(i for i, l in enumerate(m1.lines) if "<form" in l)
o.append(m1.boxw(3, L_F, "action={formAction}", FC, pad=7))
o.append(tag(1290, m1.cy(L_F), "form에는 formAction을 넣어요", FC, 3, 26))
o.append(m2.boxw(4, 2, "{state.message}", STC))
o.append(tag(1290, m2.cy(2), "돌려받은 message를 그려요", STC, 4, 26))
o.append(sat_label(1290, m2.top + 4, "13~33줄의 이름 칸과 가격 칸은 11강 그대로", GRAY, "", 22))
o.append(light_card(1290, 340, 534, "<MenuForm />", 24, fade(4), "app/admin/page.tsx는 이 한 줄만"))
o.append(why("useActionState는 화면에서 쓰는 훅이라 폼을 'use client' 컴포넌트로 옮겨요", 5))
W("min2", o, "폼은 components/MenuForm.tsx로 옮겨요. useActionState는 상태를 들고 있는 훅이라 5강에서 배운 'use client' 컴포넌트에서만 쓸 수 있어요. react에서 useActionState를, actions.ts에서 createMenu와 MenuFormState 타입을 가져와요. useActionState에 액션과 처음 state를 넘기면 세 값을 돌려줘요. form의 action에는 createMenu 대신 formAction을 넣어요. 아래에서는 state.message가 있을 때만 p 태그로 그려요. aria-live는 화면 읽기 프로그램이 바뀐 문장을 읽어 주게 하는 속성이에요. 이름 칸과 가격 칸은 11강 그대로예요. 버튼의 disabled={pending}은 3파트에서 봐요. app/admin/page.tsx는 form 대신 MenuForm 한 줄을 그려요." + PRET + " 가운데 줄(13~33줄, 이름 칸, 가격 칸, 버튼)은 생략했어요.")

o = [sec("min3")] + head(P2, "보내면 액션이 돌려준 문장이 버튼 아래에 떠요")
bo = Browser(96, 196, 1100, "step2_ok", ADMIN, h_css=180, y0=80)
o.append(bo.html())
o.append(box(1, *bo.rect(el("step2_ok", "p", "바닐라라떼"), 8), STC, 5, 10))
o.append(tag(1230, bo.pt(0, el("step2_ok", "p", "바닐라라떼")[1] + 12)[1], "return { message } 그대로", STC, 1, 28))
NJ = RES["step2NoJs"]
nj_i = next(i for i, l in enumerate(NJ) if "aria-live" in l)
sv_lines = [NJ[nj_i - 2], NJ[nj_i - 1], NJ[nj_i]]
sv, svh = srcview(96, 196 + bo.h + 44, 1728, sv_lines, "JS 없이 보낸 요청의 응답 HTML", "", 21, [(2, "바닐라라떼 메뉴를 추가했어요", STC, 3)])
o.append(f'<div{rise(2)}>' + sv + '</div>')
o.append(tag(96, 196 + bo.h + 44 + svh + 40, "JS가 꺼져 있어도 서버가 state를 넣어 다시 그린 HTML을 보내요", SUB, 2, 26, lead=False))
W("min3", o, "바닐라라떼, 5200을 넣고 메뉴 추가를 눌러요. 칸이 비고 버튼 아래에 바닐라라떼 메뉴를 추가했어요가 떠요. 액션이 return한 객체의 message가 그대로 그려진 거예요. 11강에서 JS 없이도 폼이 보내지는 것을 봤죠. 그때도 결과가 보여요. 숨은 칸을 그대로 옮겨 curl로 보내면, 응답 HTML 안에 같은 문장이 든 p 태그가 들어 있어요. 서버가 돌려준 state로 페이지를 다시 그려서 보낸 거예요." + SHOT + " 응답 HTML은 숨은 칸을 복사해 curl로 보낸 실제 응답에서 form 안의 줄을 옮겼어요. 긴 class 줄은 …로 줄였어요." + PORTN)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("three")] + head(P3, "useActionState는 [state, formAction, pending] 세 값을 돌려줘요")
CODE3 = "const [state, formAction, pending] = useActionState(createMenu, initialState);"
fs3 = 32
cc3, cch3, _ = code_card(96, 210, 1728, tsx_lines([CODE3]), fs3, "", title="MenuForm.tsx", path="next-cafe › components")
o.append(cc3)
ly3 = 210 + ED_TABH + ED_PAD + fs3 * 1.55
x0 = 96 + 36
TRIO = [("state", STC, "액션이 마지막에 돌려준 값", "처음에는 initialState", 1), ("formAction", FC, "<form action={…}>에 넣을 액션", "누르면 이걸로 서버에 보내요", 2), ("pending", AC, "액션이 도는 동안 true", "끝나면 다시 false", 3)]
COLX = [96, 690, 1284]
for k, (w_, c, a_, b_, od) in enumerate(TRIO):
    wx = x0 + tw(CODE3[:CODE3.index(w_)], fs3)
    o.append(underline(od, wx, wx + tw(w_, fs3), ly3 + 6, c, 5))
    o.append(arrow(wx + tw(w_, fs3) / 2, ly3 + 20, COLX[k] + 60, 470, c, od, 4, 16))
    o.append(p(f"position:absolute;left:{COLX[k]}px;top:490px;width:540px;font-family:{MONO};font-size:34px;font-weight:700;color:{c}", w_, fade(od)))
    o.append(p(f"position:absolute;left:{COLX[k]}px;top:550px;width:540px;font-size:28px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", e(a_), fade(od)))
    o.append(p(f"position:absolute;left:{COLX[k]}px;top:600px;width:540px;font-size:25px;line-height:1.4;color:{SUB};word-break:keep-all", e(b_), fade(od)))
USE = [("<form action={formAction}>", "formAction", FC), ("<button disabled={pending}>", "pending", AC), ("{state.message}", "state", STC)]
for k, (code_, w_, c) in enumerate(USE):
    cc = c.lstrip("#")
    rgba = f"rgba({int(cc[0:2], 16)},{int(cc[2:4], 16)},{int(cc[4:6], 16)},0.20)"
    html_ = e(code_).replace(e(w_), f'<span{MARK(4)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {c};color:{c}">{e(w_)}</span>', 1)
    o.append(p(f"position:absolute;left:{COLX[k]}px;top:720px;width:540px;box-sizing:border-box;padding:18px 22px;border-radius:12px;background:#FFFFFF;border:2px solid {LINE};font-family:{MONO};font-size:25px;color:{INK};white-space:nowrap", html_))
o.append(sat_label(96, 680, "MenuForm 안에서 쓰는 자리", GRAY, fade(4), 22))
o.append(caption(850, "배열이라 이름은 마음대로 지어도 돼요. 순서가 뜻을 정해요", 5, SUB, 28))
W("three", o, "useActionState가 돌려주는 배열을 하나씩 봐요. 첫째 state는 액션이 마지막에 돌려준 값이에요. 아직 한 번도 안 보냈으면 둘째 인자로 넘긴 initialState예요. 둘째 formAction은 form의 action에 넣을 액션이에요. createMenu를 감싼 것이라서, 이걸로 보내야 돌려준 값이 state에 들어와요. 셋째 pending은 액션이 도는 동안 true예요. 버튼의 disabled에 넣으면 보내는 동안 버튼을 막을 수 있어요. React 9강의 useState처럼 배열을 꺼내 담는 모양이라 이름은 바꿔도 되지만, 순서가 뜻을 정해요.")

o = [sec("init")] + head(P3, "처음 state는 initialState, 모양은 MenuFormState 타입이 정해요")
e1 = ed("step2", A2, left=96, top=196, w=1060, fs=23, a=5, b=14)
o.append(e1.html())
e2 = ed("step2", MF, left=96, top=196 + e1.h + 26, w=1060, fs=23, a=5, b=9)
o.append(e2.html())
o.append(e1.boxw(1, 0, "MenuFormState", STC))
o.append(e2.boxw(1, 0, "MenuFormState", STC))
o.append(e2.boxw(2, 0, '{ message: "" }', STC))
o.append(e1.boxw(3, e1.find("Promise<"), "Promise<MenuFormState>", STC))
SX = 1210
o.append(head_lab(SX, 196, "MenuForm이 들고 있는 state", STC))
o.append(f'<div style="position:absolute;left:{SX}px;top:250px;width:614px;height:150px;box-sizing:border-box;border-radius:16px;border:4px solid {STC};background:#FFFFFF;display:flex;align-items:center;padding:0 28px">'
         f'<p id="stv" data-start="{e(chr(123) + " message: " + chr(34) + chr(34) + " " + chr(125))}" style="font-family:{MONO};font-size:24px;font-weight:700;color:{STC};word-break:break-all;line-height:1.5">{e(chr(123) + " message: " + chr(34) + "바닐라라떼 메뉴를 추가했어요" + chr(34) + " " + chr(125))}</p></div>')
o.append(p(f"position:absolute;left:{SX}px;top:420px;width:614px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "처음 그릴 때는 initialState예요", ' id="st1"'))
o.append(text(4, "stv", "{ message: &quot;바닐라라떼 메뉴를 추가했어요&quot; }"))
o.append(p(f"position:absolute;left:{SX}px;top:470px;width:614px;font-size:25px;font-weight:700;line-height:1.5;color:{STC};word-break:keep-all", "한 번 보낸 뒤에는 액션이 return한 값으로 바뀌어요", fade(4)))
o.append(card(SX, 600, 614, 230, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "타입 하나를 액션의 두 칸, 돌려주는 값, initialState가 같이 써요") + p(f"margin-top:10px;font-size:23px;line-height:1.5;color:{SUB};word-break:keep-all", "모양이 어긋나면 TypeScript가 build 전에 알려 줘요 (React 4강)"), 5, STC))
o.append(why("state 모양을 타입 하나로 정해 두면 폼과 액션이 같은 칸 이름을 쓰는지 TypeScript가 봐 줘요", 5))
W("init", o, "state의 모양은 actions.ts의 MenuFormState 타입이 정해요. React 4강에서 배운 type이에요. 이 타입을 세 군데가 같이 써요. 액션의 첫째 칸 prevState, 액션이 돌려주는 Promise, MenuForm의 initialState예요. 액션은 async라서 돌려주는 값이 Promise로 감싸져요. 처음 화면을 그릴 때 state는 initialState, 곧 message가 빈 글자예요. 빈 글자는 거짓으로 보니 메시지 줄이 안 그려져요. 한 번 보내면 액션이 return한 객체로 바뀌고 화면이 다시 그려져요. 나중에 errors와 values 칸을 더할 때도 이 타입 한 곳만 고치면 돼요." + PRET)

o = [sec("prev")] + head(P3, "prevState에는 지난번에 돌려준 값이 들어와요")
LA = F("step2log", A2)
i_log = next(i for i, l in enumerate(LA) if "console.log" in l)
el_ = ed("step2log", A2, left=96, top=196, w=1150, fs=23, a=i_log - 4, b=i_log + 2)
o.append(el_.html())
o.append(el_.boxw(1, 4, 'console.log("지난번 state:", prevState);', AC))
PL = devlines(RES["prevLog"], ("지난번 state", "POST /admin", "└─ ƒ createMenu"))
prow = rows_of(PL)
tp, tph, tpl = term(96, 196 + el_.h + 40, 1728, prow, 22, "npm run dev", rise(2))
o.append(tp)
ip = [i for i, (k, l) in enumerate(prow) if "지난번 state" in l]
o.append(link(2, el_.end(4) + 14, el_.cy(4), 96 + 24 + tw(prow[ip[0]][1], 22) + 20, tpl(ip[0]), AC))
o.append(tint(3, 112, tpl(ip[1]) - 17, 1696, 33, STC, 0.28))
o.append(tag(1290, el_.cy(4), "이 줄을 넣고 두 번 보내 봐요", AC, 1, 28, lead=False))
o.append(tag(96, 196 + el_.h + 40 + tph + 46, "두 번째에는 첫 번째가 돌려준 메시지가 들어와요. 아래 createMenu 줄도 같은 값을 보여 줘요", STC, 3, 27, lead=False))
W("prev", o, "prevState에 무엇이 들어오는지 직접 찍어 봐요. 액션 첫 줄에 console.log로 prevState를 찍고 바닐라라떼를 두 번 추가해요. 액션은 서버에서 도니까 브라우저 Console이 아니라 npm run dev 터미널에 찍혀요. 첫 번째에는 initialState인 message 빈 글자가 들어와요. 두 번째에는 첫 번째가 돌려준 바닐라라떼 메뉴를 추가했어요가 들어와요. 그 아래 └─ 줄은 Next.js 16.5 dev 서버가 액션 이름과 넘긴 값을 보여 주는 줄이에요. 둘째 값 {}는 formData를 글자로 찍은 모양이에요. 이번 액션은 prevState를 쓰지 않지만, 받는 자리는 꼭 있어야 해요. 확인했으면 console.log 줄은 지워요." + TERM + " 샌드박스에서만 나는 글꼴 경고 줄은 뺐어요." + PRET)

o = [sec("hidden")] + head(P3, "JS 없이 보내도 state는 form의 숨은 칸에 실려 다녀요")
HF = [l for l in RES["step2Form"] if 'type="hidden"' in l]
OKH = [l for l in RES["step2NoJs"] if 'type="hidden"' in l]
s1, s1h = srcview(96, 250, 1728, HF, "처음 받은 /admin HTML · form 안의 숨은 칸", "", 23, [(2, "[{&quot;message&quot;:&quot;&quot;}]", STC, 1)])
o.append(s1)
i_s = 2
o.append(head_lab(96, 200, "GET /admin", FC))
yb = 250 + s1h + 100
o.append(head_lab(96, yb - 42, "바닐라라떼를 보낸 뒤 받은 HTML", STC, rise(2)))
s2, s2h = srcview(96, yb, 1728, [OKH[2]], "응답 HTML · 같은 숨은 칸", rise(2), 23, [(0, "[{&quot;message&quot;:&quot;바닐라라떼 메뉴를 추가했어요&quot;}]", STC, 3)])
o.append(s2)
o.append(tag(96, yb + s2h + 60, "$ACTION_1:1 칸에 prevState가 실려 가고, 응답에는 새 state가 실려 와요", STC, 3, 28, lead=False))
o.append(tag(96, yb + s2h + 112, "11강의 $ACTION_ID_ 한 칸이 useActionState 모양의 네 칸으로 바뀌었어요", SUB, 3, 25, lead=False))
W("hidden", o, "JS가 없으면 브라우저는 state를 들고 있을 수 없어요. 그래서 Next.js는 form 안에 숨은 칸 네 개를 넣어 둬요. $ACTION_1:0은 어느 액션을 부를지, $ACTION_1:1은 지난번 state예요. 처음에는 message가 빈 글자인 initialState가 들어 있어요. JS 없이 보내면 이 칸이 prevState로 액션에 들어가요. 응답으로 온 HTML을 보면 같은 칸에 새 state, 곧 바닐라라떼 메뉴를 추가했어요가 들어 있어요. 다음에 또 보내면 이 값이 prevState가 돼요. 11강에서 본 $ACTION_ID_ 한 칸짜리와 모양이 달라요. id 값과 $ACTION_KEY는 컴퓨터마다 달라요." + " 화면은 curl로 받은 실제 HTML을 view-source처럼 그렸어요. 긴 줄은 …로 줄였어요." + PORTN)

# =====================================================================================================================
# Part 4: Zod
# =====================================================================================================================
o = [sec("zod")] + head(P4, "npm install zod로 서버 검사 도구를 넣어요")
NI = [l for l in capture("npm-install-zod.txt").rstrip("\n").split("\n") if not l.startswith("npm warn")]
while NI and not NI[0].strip():
    NI.pop(0)
nrows = rows_of(NI, "npm install zod")
nrows = [(k, l) for k, l in nrows]
tz, tzh, tzl = term(96, 196, 1060, nrows, 30, "next-cafe")
o.append(tz)
o.append(tint(1, 112, tzl(len(nrows) - 1) - 22, 1028, 44, "#7EE787", 0.18))
PJ = '"dependencies": {\n  "next": "16.5.1",\n  "react": "19.3.1",\n  "react-dom": "19.3.1",\n  "zod": "^4.6.7"\n}'
o.append(f'<div{rise(2)} style="position:absolute;left:1210px;top:196px;width:614px;box-sizing:border-box;padding:24px 30px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-family:{SANS};font-size:20px;font-weight:700;color:{GRAY};margin-bottom:10px", "package.json")
         + p(f"font-family:{MONO};font-size:30px;line-height:1.6;white-space:pre;color:{INK}", e(PJ).replace(e('"zod": "^4.6.7"'), f'<span{MARK(2)} style="background:rgba(15,124,134,0.18);border-radius:4px;box-shadow:0 0 0 3px {ZC};color:{ZC};font-weight:700">{e(chr(34) + "zod" + chr(34) + ": " + chr(34) + "^4.6.7" + chr(34))}</span>')) + '</div>')
o.append(tag(96, 196 + tzh + 60, "앞에 npm warn ERESOLVE 줄이 길게 나와도 마지막이 found 0 vulnerabilities면 괜찮아요", SUB, 3, 25, lead=False))
o.append(tag(96, 196 + tzh + 116, "Zod는 값이 정한 모양인지 검사하고, 틀리면 칸마다 문구를 모아 줘요", ZC, 3, 28, lead=False))
o.append(why("검사 규칙을 if 여러 줄 대신 스키마 한 곳에 적고, 칸마다 오류 문구를 돌려받아요", 4))
W("zod", o, "서버에서 값을 검사할 도구로 Zod를 써요. Zod는 값이 정한 모양인지 검사하는 라이브러리예요. next-cafe 폴더에서 npm install zod를 쳐요. 이 프로젝트는 eslint 도구가 Zod를 이미 받아 두어서 up to date로 빨리 끝나고, package.json의 dependencies에 zod 한 줄이 생겨요. 앞에 npm warn ERESOLVE 줄이 길게 나오는데 eslint 쪽 경고라서 마지막 줄이 found 0 vulnerabilities면 괜찮아요. 숫자는 컴퓨터마다 달라요. Zod 4.6.7을 썼어요." + " 터미널 줄은 npm 10.9.9에서 실제로 찍힌 줄이고, npm warn 줄은 뺐어요. package.json 칸은 11강 프로젝트의 dependencies에 zod 한 줄이 더해진 모양을 옮겼어요.")

o = [sec("schema")] + head(P4, "z.object로 칸마다 규칙과 오류 문구를 적은 스키마를 만들어요")
FA = F("final", A2)
i_sc = next(i for i, l in enumerate(FA) if "const MenuSchema" in l)
es = ed("final", A2, left=96, top=196, w=1200, fs=26, a=0, b=i_sc + 7)
o.append(es.html())
L_IMP = es.find('import { z }')
o.append(es.boxw(1, L_IMP, 'import { z } from "zod";', ZC))
o.append(tag(1330, es.cy(L_IMP), "z 하나로 모든 규칙을 만들어요", ZC, 1, 26))
L_OB = es.find("z.object(")
o.append(es.lsp(2, L_OB, 1, ZC))
o.append(tag(1330, es.cy(L_OB), "칸 이름은 폼의 name과 같게", ZC, 2, 26))
L_NM = es.find("name: z.string()")
o.append(es.lsp(3, L_NM, 1, ZC))
o.append(tag(1330, es.cy(L_NM), "이름: 글자, 앞뒤 빈칸 빼고 1자 이상", ZC, 3, 26))
L_PR = es.find("price: z.coerce")
o.append(es.lsp(4, L_PR, 4, ZC))
o.append(tag(1330, es.cy(L_PR + 1), "가격: 숫자로 바꿔서", ZC, 4, 26))
o.append(tag(1330, es.cy(L_PR + 2), "정수이고", ZC, 4, 26))
o.append(tag(1330, es.cy(L_PR + 3), "0보다 커요", ZC, 4, 26))
o.append(lspot_off(5))
o.append(why("규칙마다 괄호 안에 오류 문구를 적어 두면 틀린 칸에 그 문구가 그대로 돌아와요", 5))
W("schema", o, "actions.ts 맨 위에 스키마를 만들어요. 스키마는 값이 어떤 모양이어야 하는지 적은 설계도예요. zod에서 z를 가져와 z.object에 칸 이름과 규칙을 적어요. 칸 이름은 폼 input의 name과 같은 name, price로 적어요. 이름은 글자여야 하고, 앞뒤 빈칸을 뺀 뒤 한 글자 이상이어야 해요. 가격은 숫자로 바꾼 뒤 정수이고 0보다 커야 해요. 규칙마다 괄호 안에 틀렸을 때 보여 줄 문구를 한국어로 적어요. 다음 두 장에서 이름과 가격 규칙을 하나씩 봐요." + PRET)

o = [sec("name")] + head(P4, "z.string().trim().min(1)은 앞뒤 빈칸을 빼고 한 글자 이상인지 봐요")
o.append(code_card(96, 196, 1728, tsx_lines(['name: z.string().trim().min(1, "메뉴 이름을 적어 주세요"),']), 30, "", title="actions.ts", lang="TS", path="MenuSchema 안")[0])
FLOW = [('"  바닐라라떼  "', '"바닐라라떼"', "통과", OKC, 1), ('" "', '""', "메뉴 이름을 적어 주세요", ERRC, 2)]
for k, (a_, b_, c_, col, od) in enumerate(FLOW):
    y = 420 + k * 190
    o.append(chip(96, y, a_, INK, fade(od), 32))
    o.append(arrow(96 + tw(a_, 32) + 60, y + 30, 640, y + 30, ZC, od, 4, 16))
    o.append(label(560, y - 16, ".trim()", ZC, od, 24))
    o.append(chip(660, y, b_, ZC, fade(od), 32))
    o.append(arrow(660 + tw(b_, 32) + 60, y + 30, 1130, y + 30, ZC, od, 4, 16))
    o.append(label(1040, y - 16, ".min(1)", ZC, od, 24))
    o.append(p(f"position:absolute;left:1150px;top:{y + 4}px;font-size:34px;font-weight:900;color:{col};white-space:nowrap", ("✓ " if col == OKC else "✗ ") + e(c_), fade(od)))
OKL = RES["zod"]["ok"].strip()
tk, tkh, tkl = term(96, 820, 1728, [("cmd", 'node zod-demo.cjs ok'), ("out", OKL)], 24, "safeParse({ name: \"  바닐라라떼  \", price: \"5200\" })", rise(3))
o.append(tk)
o.append(box(4, 96 + 24 + tw(OKL[:OKL.index("name:")], 24) - 12, tkl(1) - 20, tw("name: '바닐라라떼',", 24) - 6, 40, OKC, 4, 6))
W("name", o, "이름 규칙을 읽어 봐요. z.string은 글자여야 한다는 뜻이에요. 폼 값은 늘 글자라서 여기서 막힐 일은 거의 없어요. .trim()은 앞뒤 빈칸을 잘라 내요. .min(1, 문구)는 잘라 낸 뒤 한 글자 이상인지 봐요. 앞뒤에 빈칸이 붙은 바닐라라떼는 빈칸이 잘리고 통과해요. 빈칸 하나만 넣으면 잘라 낸 뒤 빈 글자가 되어 메뉴 이름을 적어 주세요가 나와요. 아래는 스키마만 따로 돌려 본 결과예요. 통과한 값은 빈칸이 잘린 바닐라라떼로 나와요. trim은 검사만 하는 게 아니라 값도 바꿔요." + TERM + " zod-demo.cjs는 이 덱의 tools에 있는 스크립트로, 같은 스키마에 예시 값을 넣어요.")

o = [sec("price")] + head(P4, "z.coerce.number()는 글자를 숫자로 바꾼 뒤 int, positive로 검사해요")
o.append(code_card(96, 196, 1728, tsx_lines(['price: z.coerce.number({ error: "가격은 숫자로 적어 주세요" }).int("…").positive("…"),']), 27, "", title="actions.ts", lang="TS", path="MenuSchema 안 (한 줄로 모은 모양)")[0])
NUM = {}
for l in RES["zod"]["number"].strip().split("\n"):
    m = re.match(r'(".*?") (.*)', l)
    NUM[m.group(1)] = m.group(2)
ZT = {}
for l in RES["zod"]["table"].strip().split("\n"):
    m = re.match(r'(".*?")\s+(.*)', l)
    ZT[m.group(1)] = m.group(2)
ORDERV = ['"4500"', '"-500"', '"4500.5"', '"사천오백"', '"abc"', '"4,500"', '""']
rows_ = [f'<div style="height:62px;display:flex;flex-direction:row;align-items:center;background:#EFECE4;border-top:2px solid {LINE}">'
         + p(f"width:360px;padding-left:24px;font-size:26px;font-weight:700;color:{SUB}", "가격 칸에 적은 값") + p(f"width:420px;font-size:26px;font-weight:700;color:{SUB}", "Number()로 바꾸면") + p(f"flex:1;font-size:26px;font-weight:700;color:{SUB}", "Zod 결과") + '</div>']
for v in ORDERV:
    res_ = ZT[v]
    ok_ = res_.startswith("통과")
    hot = v == '""'
    rows_.append(f'<div{" id=" + chr(34) + "rowempty" + chr(34) if hot else ""} style="height:62px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:rgba(178,106,0,0.10);" if hot else ""}">'
                 + p(f"width:360px;padding-left:24px;font-family:{MONO};font-size:27px;color:{INK}", e(v + ("  (빈칸)" if hot else "")))
                 + p(f"width:420px;font-family:{MONO};font-size:27px;font-weight:700;color:{ERRC if NUM[v] == 'NaN' else (AC if hot else INK)}", e(NUM[v]))
                 + p(f"flex:1;font-size:27px;font-weight:700;color:{OKC if ok_ else ERRC}", e(res_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:340px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(pulse(2, "rowempty"))
o.append(tag(96, 340 + 64 + 7 * 64 + 48, "빈칸은 Number(\"\")가 0이라 \"숫자로\"가 아니라 \"0원보다 커야\"가 나와요", AC, 2, 27, lead=False))
o.append(why("폼 값은 늘 글자라서 z.number()만 쓰면 4500도 막혀요. coerce가 먼저 숫자로 바꿔요", 3))
W("price", o, "가격 규칙이에요. 폼에서 온 값은 4500이라고 적어도 글자 \"4500\"이에요. z.coerce.number()는 검사하기 전에 Number()로 바꿔요. 바꾼 값이 NaN이면 가격은 숫자로 적어 주세요가 나와요. 사천오백, abc, 쉼표가 든 4,500이 여기 걸려요. 숫자가 되면 .int()로 정수인지, .positive()로 0보다 큰지 봐요. 4500.5는 int에서, -500은 positive에서 걸려요. 빈칸은 조심해요. Number(\"\")는 0이라서 숫자로가 아니라 0원보다 커야 해요가 나와요. 저장은 막히니 괜찮고, 따로 알리고 싶으면 README의 문제 해결 표를 봐요. 표의 두 칸은 zod-demo.cjs로 실제로 돌린 값이에요. 위 코드는 문구 두 개를 …로 줄여 한 줄로 모은 모양이에요.")

o = [sec("safe")] + head(P4, "safeParse는 오류를 던지지 않고 success와 data나 error를 돌려줘요")
ZOK = RES["zod"]["ok"].strip()
ZB = RES["zod"]["bad"].strip().split("\n")
o.append(light_card(96, 196, 720, 'MenuSchema.safeParse({\n  name: "  바닐라라떼  ",\n  price: "5200",\n});', 26, "", "통과하는 값"))
o.append(light_card(96, 540, 720, 'const result = MenuSchema.safeParse({\n  name: " ",\n  price: "-500",\n});\nresult.success;\nz.flattenError(result.error).fieldErrors;', 24, fade(2), "틀린 값"))
ta_, tah_, tal_ = term(860, 196, 964, trunc([("out", ZOK)], 964, 22), 22, "결과", rise(1))
o.append(ta_)
tb_rows = [("out", ZB[0]), ("out", ZB[-1])]
tb2, tbh2, tbl2 = term(860, 540, 964, trunc(tb_rows, 964, 21), 21, "결과", rise(2))
o.append(tb2)
o.append(link(1, 816, 290, 876, tal_(0), OKC))
o.append(link(2, 816, 830, 876, tbl2(1), ERRC))
o.append(tag(860, 196 + tah_ + 40, "success: true · data에 다듬은 값 (5200은 숫자)", OKC, 1, 26, lead=False))
o.append(tag(860, 540 + tbh2 + 40, "success: false · error에 칸별 문구", ERRC, 3, 26, lead=False))
o.append(tag(860, 540 + tbh2 + 86, "parse()는 틀리면 ZodError를 던져서 try가 필요해요 (자바스크립트 10강)", SUB, 3, 24, lead=False))
W("safe", o, "스키마로 검사하는 방법은 둘이에요. parse는 틀리면 ZodError를 던져서 자바스크립트 10강에서 배운 try catch가 필요해요. safeParse는 던지지 않고 결과 객체를 돌려줘요. 통과하면 success가 true이고 data에 다듬은 값이 들어 있어요. 이름의 빈칸이 잘렸고 가격은 글자 5200이 아니라 숫자 5200이에요. 틀리면 success가 false이고 error에 무엇이 틀렸는지 들어 있어요. 그 error를 z.flattenError에 넣으면 formErrors와 fieldErrors로 나눠 줘요. fieldErrors에 칸 이름별 문구 배열이 있어요. 액션에서는 if (!result.success)로 나눠서 써요." + TERM + " 결과는 zod-demo.cjs의 ok, bad를 실제로 돌린 출력이에요. bad의 가운데 z.flattenError 전체 출력(formErrors와 fieldErrors) 줄은 빼고 첫 줄과 마지막 줄만 옮겼어요. 코드 칸은 그 스크립트가 하는 일을 줄여 보여 줘요.")

o = [sec("flat")] + head(P4, "z.flattenError(...).fieldErrors로 칸마다 오류를 돌려주고 칸 아래에 그려요")
i_cm = next(i for i, l in enumerate(FA) if "export async function createMenu" in l)
ef = ed("final", A2, left=96, top=196, w=1040, fs=21, a=i_cm, b=len(FA))
o.append(ef.html())
L_SP = ef.find("safeParse")
L_IF = ef.find("if (!result.success)")
L_ER = ef.find("errors: z.flattenError")
L_OK = ef.find("addMenu(result.data")
o.append(ef.lsp(1, L_SP, 1, ZC))
o.append(ef.lsp(2, L_IF, 7, ERRC))
o.append(ef.lsp(3, L_OK, 3, OKC))
o.append(lspot_off(4))
bf = Browser(1180, 196, 644, "final_case4", ADMIN, h_css=184, y0=80, attrs=rise(4), css_w=560)
o.append(bf.html())
for t_ in ("메뉴 이름을", "가격은 0원"):
    o.append(box(5, *bf.rect(el("final_case4", "p", t_), 5), ERRC, 4, 8))
o.append(link(5, 96 + ef.w - 20, ef.cy(L_ER), 1180 + 20, bf.pt(150, el("final_case4", "p", "메뉴 이름을")[1] + 10)[1], ERRC))
o.append(light_card(1180, 196 + bf.h + 30, 644, "{state.errors?.name && (\n  <p className=\"… text-red-700\">\n    {state.errors.name[0]}\n  </p>\n)}", 21, fade(4), "MenuForm.tsx · 이름 칸 아래"))
o.append(tag(1180, ef.cy(L_OK), "성공: 다듬은 result.data로 저장", OKC, 3, 24))
W("flat", o, "액션 안에서 스키마를 써요. 폼 값을 글자로 꺼내 values에 담고 safeParse해요. 실패하면 일찍 return해요. message에는 입력한 내용을 확인해 주세요를, errors에는 z.flattenError로 꺼낸 fieldErrors를, values에는 적은 값을 담아요. values는 7파트에서 쓰는 칸이에요. 성공하면 values가 아니라 검사를 마친 result.data로 저장해요. 그래야 잘린 이름과 숫자 가격이 저장돼요. MenuFormState 타입에는 errors와 values 칸을 물음표로 더해요. MenuForm은 state.errors?.name &&로 그 칸이 틀렸는지 먼저 보고, 첫 문구를 빨간 글씨로 그려요. 가격만 틀리면 errors에 name이 없어요. 그때 state.errors?.name[0]으로 읽으면 화면이 멈추니, 한 줄로 적을 때는 물음표를 두 번 써서 state.errors?.name?.[0]으로 적어요. 이름에 빈칸 하나, 가격을 비우고 보내면 두 칸 아래에 문구가 하나씩 떠요. 서버 검사를 눈으로 보려고 MenuForm에서 required와 type=number는 뺐어요." + SHOT + PRET + " 오른쪽 아래 코드는 className을 …로 줄였어요.")
