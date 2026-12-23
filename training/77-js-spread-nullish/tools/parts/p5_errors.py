# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
P5 = "5. 오류와 함정"


def err_slide(sid, name, title, ring, fix_lines, fix_note, notes, section=None, prettier=None, err_line=4, fs_ed=28, prettier_dy=150):
    fold_err(name)
    o = [sec(sid)] + head(P5, title, RED)
    ed = eds(name, 96, 196, 1000, fs_ed)
    o.append(ed.html())
    con = Term(96, ed.top + ed.h + 24, 1000, term_rows(name), 20, lh=1.36)
    o.append(con.html())
    ER = len(con.rows) - 1
    o.append(ed.ringw(1, *ring))
    o.append(box(1, con.left + 10, con.ly(ER, err_line) - 4, con.w - 20, con.lh + 8, RED, 4, 8))
    fx = Ed(1140, 240, 684, fix_lines, fs=24, attrs=rise(2))
    o.append(p(f"position:absolute;left:1140px;top:196px;font-size:26px;font-weight:700;color:{GR}", "이렇게 고쳐요", rise(2)))
    o.append(fx.html())
    y = fx.top + fx.h + 30
    o.append(note(1140, y, 684, fix_note, INK, 26, rise(3)))
    if prettier:
        o.append(note(1140, y + prettier_dy, 684, prettier, GRAY, 22, rise(3)))
    W(sid, o, notes, section)
    return ed, fx


err_slide("e-rest", "erest", "...menus는 매개변수 맨 뒤에만 적을 수 있어요", (0, "function receipt(", "...menus", RED),
          ["function receipt(name, ...menus) {", "  console.log(name, menus);", "}", 'receipt("하늘", "라떼", "모카");'],
          "나머지 매개변수는 남은 값을 모두 가져가요. 뒤에 매개변수가 또 있으면 받을 값이 남지 않아서 JS가 실행 전에 막아요.",
          prettier="저장할 때 Prettier도 SyntaxError: Rest element must be last element를 띄우고 줄을 정리하지 않아요.",
          notes="...menus 뒤에 name을 적었더니 SyntaxError: Rest parameter must be last formal parameter가 나요. 나머지 매개변수는 남은 인자를 모두 가져가니 뒤에 다른 매개변수가 있으면 받을 값이 없어요. 그래서 실행하기 전에 오류가 나고, 한 줄도 실행되지 않아요. 저장할 때 Prettier도 같은 이유로 오류를 띄우고 줄을 정리하지 않아요. 따로 받을 값은 앞에 적고, 점 세 개는 맨 뒤에 하나만 적어요." + REAL + " 오류 아래 Node 안쪽 at 줄은 한 줄만 남기고 줄였어요. Prettier 메시지는 Prettier 3.8.1을 실제로 실행한 결과예요.",
          section=("p5", "오류와 함정"))

# ---- e-shallow
o = [sec("e-shallow")] + head(P5, "펼치기는 한 겹만 복사해요. 안쪽 객체는 같이 바뀌어요", RED)
ed, con = pair("eshallow", 1000, 28, 26, top=196)
o.append(ed.html())
o.append(con.html())
o.append(ed.lsp(1, 2, bar=RED))
o.append(box(2, con.left + 6, con.ry(1) + 2, con.w - 12, con.ys[1][1] - 4, RED, 4, 8))
o.append(lspot_off(3))
YS = 580
b1, rb, _ = objbox(96, YS, 380, "base", [("menu", '"라떼"'), ("extra", "●")], BL, 26, 60)
o.append(b1)
b2, rm, _ = objbox(560, YS, 380, "mine", [("menu", '"라떼"'), ("extra", "●")], SPR, 26, 60, box_attrs=fade(1))
o.append(b2)
IX, IY, IW, IH = 340, 820, 360, 110
o.append(f'<div{fade(1)} style="position:absolute;left:{IX}px;top:{IY}px;width:{IW}px;height:{IH}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px dashed {RED};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
         + p(f"font-size:22px;font-weight:700;color:{GRAY}", "안쪽 객체 하나") + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", '{ syrup: <span id="syr">2</span> }') + '</div>')
DOTX = int(380 * 0.42) + 20 + 9
o.append(link(1, 96 + DOTX, rb(1) + 50, IX + 120, IY - 6, RED, 4))
o.append(link(1, 560 + DOTX, rm(1) + 50, IX + 240, IY - 6, RED, 4))
o.append(tag(IX + IW + 30, IY + IH / 2, "둘 다 이 객체를 가리켜요", RED, 2, 28))
o.append(pulse(3, "syr"))
o.append(p(f"position:absolute;left:1140px;top:{YS}px;font-size:26px;font-weight:700;color:{GR}", "이렇게 고쳐요", rise(4)))
fx = Ed(1140, YS + 44, 684, ["const mine = {", "  ...base,", "  extra: { ...base.extra },", "};"], fs=26, attrs=rise(4))
o.append(fx.html())
o.append(note(1140, YS + 44 + fx.h + 24, 684, "안쪽 객체도 펼쳐서 새로 만들면 mine만 바뀌어요.", INK, 26, rise(4)))
W("e-shallow", o, "{ ...base }는 겉의 객체만 새로 만들어요. 값이 또 객체라면 그 안쪽 객체는 복사하지 않고 같은 것을 같이 가리켜요. 그래서 mine.extra.syrup을 2로 바꾸면 base.extra도 2가 돼요. 오류가 나지 않아서 알아차리기 어려워요. 안쪽 객체까지 따로 바꾸려면 그 칸도 { ...base.extra }처럼 펼쳐서 새로 만들어요. 객체 안의 객체를 통째로 복사하는 다른 방법은 오늘 다루지 않아요." + REAL + PRET)

# ---- e-opt: ?. in the wrong place
fold_err("eopt")
o = [sec("e-opt")] + head(P5, "?.는 없을 수 있는 값 바로 뒤에 붙여야 해요", RED)
ed = eds("eopt", 96, 196, 1000, 28)
o.append(ed.html())
con = Term(96, ed.top + ed.h + 24, 1000, term_rows("eopt"), 20, lh=1.36)
o.append(con.html())
o.append(box(1, con.left + 10, con.ly(0) - 4, 200, con.lh + 8, GR, 4, 8))
o.append(ed.ringw(2, 2, "console.log(sea?.address", ".city", RED))
o.append(box(2, con.left + 10, con.ly(1, 4) - 4, con.w - 20, con.lh + 8, RED, 4, 8))
RWS = [("sea?.address?.city", "address가 없으니 뒤의 .city를 건너뛰어요", "undefined", GR, 1), ("sea?.address.city", "sea는 있어요. 없는 건 address예요", "TypeError", RED, 2)]
for k, (c_, m_, r_, col, od) in enumerate(RWS):
    y = 300 + k * 190
    o.append(f'<div{rise(od)} style="position:absolute;left:1140px;top:{y}px;width:684px;box-sizing:border-box;border-left:8px solid {col};padding:8px 0 8px 24px;display:flex;flex-direction:column;gap:8px">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{col}", e(c_)) + p(f"font-size:26px;color:{INK}", e(m_)) + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{col}", "→ " + e(r_)) + '</div>')
o.append(note(1140, 720, 684, "?.는 바로 앞의 값이 없는지만 봐요. 없으면 뒤에 이어진 점을 모두 건너뛰어요. sea는 있어서 그냥 지나갔고, 없는 address 뒤에는 ?.가 없어서 TypeError가 났어요.", INK, 26, rise(3)))
W("e-opt", o, "?.를 아무 데나 붙이면 안 돼요. sea?.address.city에서 물음표는 sea 뒤에 있어요. ?.는 바로 앞의 값이 없는지만 보고, 없을 때는 뒤에 이어진 점과 호출을 모두 건너뛰어요. 그런데 sea는 있으니 건너뛰지 않고 address까지 꺼내요. 그 address가 undefined라서 .city에서 TypeError가 나요. 비어 있을 수 있는 건 address이니 address 뒤에 ?.를 붙여야 해요. 오류의 reading 'city'를 보면 어디 앞이 비었는지 알 수 있어요. sea.address?.city.length처럼 점이 더 이어져도 address가 없으면 city도 length도 꺼내지 않아요. 그래서 오류 없이 undefined예요." + REAL + " 오류 아래 Node 안쪽 at 줄은 한 줄만 남기고 줄였어요." + PRET)

# ---- e-mix
err_slide("e-mix", "emix", "|| 와 ?? 를 괄호 없이 섞어 쓰면 SyntaxError예요", (1, "const qty = order.qty || order.count ", "??", RED),
          ["const order = { qty: 0 };", "const qty = order.qty ?? order.count ?? 1;", "console.log(qty);"],
          "모두 ?? 로 이으면 0이 그대로 나와요. 괄호로 묶은 (order.qty || order.count) ?? 1은 오류는 없어도 0을 1로 바꿔요. 괄호는 빈 글자나 0도 버리고 싶어서 || 가 꼭 필요할 때만 써요.",
          prettier_dy=200,
          prettier="저장할 때 Prettier도 Nullish coalescing operator(??) requires parens when mixing with logical operators를 띄워요.",
          notes="|| 와 ?? 를 괄호 없이 한 식에 섞으면 SyntaxError: Unexpected token '??'가 나요. 어느 쪽을 먼저 계산할지 사람마다 다르게 읽을 수 있어서 JS가 아예 막아 둔 거예요. 고칠 때는 먼저 모두 ?? 로 이어요. order.qty가 없으면 order.count, 그것도 없으면 1이에요. qty가 0이면 0이 그대로 나와요. 괄호로 묶기만 하면 오류는 사라지지만 || 가 0을 없는 값으로 봐서 1이 나와요. 4파트에서 본 그 함정이에요. 별명이 빈 글자일 때 이름을 쓰는 것처럼 || 가 꼭 필요하면 (m.nick || m.name) ?? \"손님\"처럼 괄호로 묶어요. 저장할 때 Prettier도 괄호가 필요하다는 오류를 띄워요." + REAL + " 오류 아래 Node 안쪽 at 줄은 한 줄만 남기고 줄였어요. Prettier 메시지는 Prettier 3.8.1을 실제로 실행한 결과예요.")
