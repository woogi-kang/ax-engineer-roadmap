# Slides of "React는 내부에서 무엇을 하는가". Run through gen.py, which defines the helpers.
P = ["1. 왜 알아야 하나", "2. 큰 그림", "3. 렌더: 화면 설명서 만들기", "4. 재조정과 key", "5. state는 스냅샷",
     "6. 훅은 순서로 기억해요", "7. effect: 바깥과 맞추기", "8. 오류와 함정", "9. 실제 상황"]
LH = 1.55


def ly(y, i, fs=24, pad=22, lh=LH):
    """Top of line i in a mono_block placed at y."""
    return y + pad + i * fs * lh


def code(x, y, w, src, fs=24, attrs="", title=None, color=None):
    lines = src.strip("\n").split("\n")
    h, s = mono_block(x, y, w, lines, fs, attrs, color=color)
    if title:
        s = p(f"position:absolute;left:{x}px;top:{y - 44}px;font-size:24px;font-weight:700;color:{GRAY};white-space:nowrap", title) + s
    return h, s


def term(x, y, w, lines, fs=23, attrs="", title="터미널", hl=None):
    rows = []
    for k, l in enumerate(lines):
        c = (hl or {}).get(k, "#D4D4D4")
        rows.append(p(f"font-family:{MONO};font-size:{fs}px;line-height:{fs * 1.5:.0f}px;white-space:pre;color:{c}", e(l) if l else "&#160;"))
    h = int(52 + 2 * 18 + len(lines) * fs * 1.5)
    return h, (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#1F1F1F">'
               f'<div style="height:52px;background:#181818;display:flex;align-items:center;padding:0 22px">'
               + p(f"font-size:20px;color:#8B949E", e(title)) + '</div>'
               f'<div style="padding:18px 26px">' + "".join(rows) + '</div></div>')


def table(x, y, widths, rows, fs=26, rowh=78, attrs="", head=INK, colors=None, row_attrs=None, align=None):
    """rows[0] is the header. colors: {(r, c): color}."""
    out = []
    for r, row in enumerate(rows):
        cells = ""
        for c, (w, txt) in enumerate(zip(widths, row)):
            col = (colors or {}).get((r, c), INK if r else "#FFFFFF")
            al = (align or {}).get(c, "left")
            cells += p(f"width:{w}px;flex:none;box-sizing:border-box;padding:0 22px;font-size:{fs}px;font-weight:{700 if r == 0 or c == 0 else 400};color:{col};text-align:{al};line-height:1.35", txt)
        bg = head if r == 0 else ("#FFFFFF" if r % 2 else "#FBFAF7")
        ra = (row_attrs or {}).get(r, "")
        out.append(f'<div{ra} style="height:{rowh}px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;background:{bg};border-bottom:2px solid {LINE}">{cells}</div>')
    h = rowh * len(rows)
    return h, (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{sum(widths)}px;height:{h + 4}px;box-sizing:border-box;border-radius:14px;overflow:hidden;border:2px solid {LINE}">'
               + "".join(out) + '</div>')


def shot(x, y, w, name, h_css, attrs="", tid=None, y0=0, w_css=300):
    """A real Chromium screenshot (560 css px wide, 2x), cropped to w_css x h_css from the top left, scaled to w."""
    s = (w - 28) / w_css
    uri = img_uri(os.path.join(SHOTS, name + ".png"), (0, int(y0 * 2), int(w_css * 2), int((y0 + h_css) * 2)))
    idt = f' id="{tid}"' if tid else ""
    h = int(h_css * s)
    return h, (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h + 28}px;box-sizing:border-box;padding:14px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
               f'<img src="{uri}" style="display:block;width:{w - 28}px;height:{h}px"></div>')


def node(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=26, fill="#FFFFFF", attrs="", mono=True, bw=3):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:12px;background:{fill};border:{bw}px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:2px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        sf = SANS if (re.search("[가-힣]", sub) and not re.search("[=;:]", sub)) else MONO
        s += p(f"font-family:{sf};font-size:{fs - 6}px;color:{SUB};white-space:nowrap", sub)
    return s + '</div>'


def edge(x1, y1, x2, y2, color=GRAY, order=None, width=3, dash=False):
    at = fade(order) if order else ""
    da = ' stroke-dasharray="10 8"' if dash else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round"/></svg>')


def small_tree(x, y, items, color, order=None, ids=None, hl=None, nw=330, nh=64, gap=26, fill="#FFFFFF"):
    """A root div and its three children stacked under it, as React elements or DOM nodes. items: [(title, sub)].
    Returns html and the (x, y) centre of every node."""
    out, cs = [], []
    rx, ry = x, y
    out.append(node(rx, ry, nw, nh, items[0][0], color, items[0][1], order, fill=fill, tid=(ids[0] if ids else None)))
    cs.append((rx + nw / 2, ry + nh / 2))
    for k, (t, s) in enumerate(items[1:]):
        cy = y + (k + 1) * (nh + gap)
        cx = x + 70
        c = (hl or {}).get(k + 1, color)
        out.append(edge(rx + 34, ry + nh, rx + 34, cy + nh / 2, "#B9B4A8", order))
        out.append(edge(rx + 34, cy + nh / 2, cx, cy + nh / 2, "#B9B4A8", order))
        out.append(node(cx, cy, nw - 70, nh, t, c, s, order, fill=fill, tid=(ids[k + 1] if ids else None), bw=3 if c == color else 4))
        cs.append((cx + (nw - 70) / 2, cy + nh / 2))
    return out, cs


def riddle_row(y, n, q, codeline, part, color, order):
    return (f'<div{rise(order)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:128px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
            + p(f"width:56px;flex:none;font-size:56px;font-weight:900;color:{color}", str(n))
            + '<div style="flex:1;display:flex;flex-direction:column;gap:8px">'
            + p(f"font-size:34px;font-weight:700;color:{INK}", e(q))
            + p(f"font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(codeline)) + '</div>'
            + p(f"flex:none;width:170px;text-align:center;padding:8px 0;border-radius:12px;background:#EEF2FA;font-size:25px;font-weight:700;color:{color}", part) + '</div>')


def stage(x, y, w, h, title, sub, color, order=None, tid=None, fs=34, subfs=23):
    return nbox(x, y, w, h, title, color, sub, order, tid=tid, fs=fs, mono=False, subfs=subfs)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 번외</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:84px;font-weight:900;line-height:1.16;color:#F6F5F1">React는 내부에서<br>무엇을 하는가</h1>',
       '<p style="font-size:36px;line-height:1.5;color:#BFC6D4;width:900px">렌더와 커밋, 재조정과 key,<br>state 스냅샷, 훅의 순서, effect</p>']
CX = 1260
for k, (t, s, c) in enumerate([("계기", "state가 바뀌어요", "#A996F0"), ("렌더", "화면 설명서를 새로 써요", "#7FA6F0"), ("커밋", "바뀐 DOM만 고쳐요", "#5BC48A"), ("effect", "바깥과 맞춰요", "#4FC1CB")]):
    y = 170 + k * 190
    cov.append(nbox(CX, y, 500, 130, t, c, s, 2 + k, fs=40, fill="#252C3A", subc="#C9D2E3", mono=False, subfs=24))
    if k:
        cov.append(arrow(CX + 250, y - 54, CX + 250, y - 8, "#8D97AA", 2 + k, 4, 14))
W("cover", cov, "이 번외는 React가 안에서 하는 일을 원리부터 정리해요. React 7강부터 14강까지 props, map, useState, useEffect, fetch를 쓰는 법은 배웠어요. 이번에는 쓰는 법이 아니라 React가 그 코드를 받아서 무엇을 하는지 봐요. 버튼 한 번에 일어나는 계기, 렌더, 커밋, effect 네 단계가 오늘의 뼈대예요. 예제 코드는 원리를 보여 주는 데 필요한 만큼만 짧게 써요.")
ORDER.append("toc")

# =====================================================================================================================
# 1. why
# =====================================================================================================================
o = [sec("w1")] + head(P[0], "우리가 쓴 React 코드에는 DOM을 고치는 줄이 없어요")
h1, c1 = code(96, 300, 840, '''const button = document.querySelector("button");
let count = 0;

button.addEventListener("click", () => {
  count = count + 1;
  button.textContent = `${count}잔`;
});''', 24, title="자바스크립트 9강 이벤트: DOM을 내가 고쳐요")
o.append(c1)
h2, c2 = code(984, 300, 840, '''function Counter() {
  const [count, setCount] = useState(0);

  return (
    <button onClick={() => setCount(count + 1)}>
      {count}잔
    </button>
  );
}''', 24, title="React 9강 useState: 바라는 화면만 적어요")
o.append(c2)
o.append(box(1, 96 + 40, ly(300, 5) - 2, 600, 24 * LH + 4, GR, 4, 8))
o.append(tag(96 + 40, 300 + h1 + 24, "여기서 DOM 글자를 직접 바꿔요", GR, 1, 26, lead=False))
o.append(box(2, 984 + 40, ly(300, 4) - 2, 690, 3 * 24 * LH + 4, BL, 4, 8))
o.append(tag(984 + 40, 300 + h2 + 40, "DOM을 고치는 줄이 없어요. 어떤 모습이어야 하는지만 있어요", BL, 2, 26, lead=False))
o.append(chip(96, 180, "명령형: 어떻게 바꿀지", GR, fade(1), 26, False))
o.append(chip(984, 180, "선언형: 무엇이 보여야 할지", BL, fade(2), 26, False))
o.append(caption(860, "그럼 화면은 누가, 언제, 어떻게 바꿀까요? 그 일을 하는 것이 React예요", 3, color=INK))
W("w1", o, "왼쪽은 자바스크립트 9강에서 배운 방식이에요. 버튼을 찾고, 숫자를 올리고, textContent로 화면 글자를 직접 바꿔요. 무엇을 어떻게 바꿀지 순서대로 명령하니까 명령형이라고 불러요. 오른쪽은 React 9강의 useState예요. 이 코드에는 화면 글자를 바꾸는 줄이 하나도 없어요. 지금 count가 이러면 버튼은 이렇게 보여야 한다는 모습만 적었어요. 이런 방식을 선언형이라고 해요. 그럼 실제 DOM은 누가 언제 어떻게 바꿀까요? 그 일을 React가 대신 해요. 오늘은 React가 그 일을 어떤 순서로 하는지 봐요.")

o = [sec("w2")] + head(P[0], "수업에서 만난 수수께끼 다섯이 한 그림으로 풀려요")
RD = [("set 바로 다음 줄은 아직 옛값이에요", "setCount(count + 1);  console.log(count);   // 0", "5파트", STC),
      ("set을 세 번 불렀는데 1만 올라가요", "setCount(count + 1) × 3   →   1잔", "5파트", STC),
      ("index를 key로 쓰면 입력칸 글자가 엉뚱한 줄로 가요", "{menus.map((m, index) => <p key={index}> … )}", "4파트", KEY),
      ("if 안에 useState를 넣으면 오류가 나요", "if (showMemo) { const [memo] = useState(\"\"); }", "6파트", RED),
      ("개발 중에는 effect가 두 번 돌아요", "effect 0   정리 0   effect 0", "7파트", FX)]
for k, (q, cl, pt, c) in enumerate(RD):
    o.append(riddle_row(206 + k * 140, k + 1, q, cl, pt, c, 1 + k))
o.append(caption(930, "다섯 가지 모두 'React가 언제 무엇을 하는가'를 알면 설명이 돼요", 6, color=BL))
W("w2", o, "수업에서 이런 일을 겪었어요. set을 부른 바로 다음 줄에서 값을 찍으면 옛값이 나왔어요. set을 세 번 불렀는데 1만 올라갔어요. React 8강에서는 index를 key로 쓰면 입력칸 글자가 엉뚱한 줄로 갔어요. 훅을 if 안에 넣으면 오류가 난다는 규칙도 들었어요. React 9강에서는 개발 중에 effect가 두 번 도는 것도 봤어요. 그때마다 이렇게 쓰면 된다고 고치는 법만 배웠어요. 다섯 가지 모두 React가 언제 무엇을 하는지 알면 이유가 보여요. 오른쪽에 적은 파트에서 하나씩 풀어요.")

# =====================================================================================================================
# 2. big picture
# =====================================================================================================================
o = [sec("b1")] + head(P[1], "버튼 한 번에 일어나는 일은 계기, 렌더, 커밋, 그리고 effect예요")
SX, STY, SWD, SH, SG = 96, 300, 300, 200, 57
STG = [("① 계기", "set 함수가 불려요", STC), ("② 렌더", "컴포넌트 함수를<br>다시 불러요", RND), ("③ 커밋", "바뀐 DOM만<br>고쳐요", CMT),
       ("그리기", "브라우저가 화면에 칠해요", GRAY), ("④ effect", "React가 불러 탭 제목 같은 바깥을 맞춰요", FX)]
for k, (t, s, c) in enumerate(STG[:3]):
    x = SX + k * (SWD + SG)
    o.append(stage(x, STY, SWD, SH, t, s, c, 1 + k, tid=f"st{k}"))
    if k:
        o.append(arrow(x - SG + 8, STY + SH / 2, x - 10, STY + SH / 2, GRAY, 1 + k, 5, 16))
# after the commit the road forks: painting and effect have no fixed order (reference/react/useEffect, Caveats)
FKX, FKW, FKH = SX + 3 * (SWD + SG) + 60, 1824 - (SX + 3 * (SWD + SG) + 60), 140
for k, y in ((3, 210), (4, 450)):
    t, s, c = STG[k]
    o.append(stage(FKX, y, FKW, FKH, t, s, c, 4, tid=f"st{k}"))
    o.append(arrow(SX + 2 * (SWD + SG) + SWD + 10, STY + SH / 2, FKX - 12, y + FKH / 2, c, 4, 5, 16))
o.append(p(f"position:absolute;left:{FKX}px;top:381px;width:{FKW}px;text-align:center;font-size:25px;font-weight:700;color:{INK}", "어느 쪽이 먼저인지는 정해져 있지 않아요", fade(5)))
# who does it
for (a, b, txt, c, od) in ((1, 2, "React가 해요", BL, 6),):
    x1, x2 = SX + a * (SWD + SG), SX + b * (SWD + SG) + SWD
    o.append(f'<div{fade(od)} style="position:absolute;left:{x1}px;top:{STY + SH + 24}px;width:{x2 - x1}px;height:14px;border:3px solid {c};border-top:none;border-radius:0 0 10px 10px;box-sizing:border-box"></div>')
    o.append(p(f"position:absolute;left:{x1}px;top:{STY + SH + 50}px;width:{x2 - x1}px;text-align:center;font-size:24px;font-weight:700;color:{c}", txt, fade(od)))
# analogy row
AN = [("주문이 들어와요", STC), ("설계도를 새로 그려요", RND), ("바뀐 곳만 공사해요", CMT), ("문을 열어요", GRAY), ("간판 불을 켜요", FX)]
o.append(p(f"position:absolute;left:96px;top:{STY + SH + 130}px;font-size:24px;font-weight:700;color:{GRAY}", "비유하면", fade(7)))
for k, (t, c) in enumerate(AN):
    x, w_ = (SX + k * (SWD + SG), SWD) if k < 3 else (FKX + (k - 3) * (FKW / 2 + 9), FKW / 2 - 9)
    o.append(p(f"position:absolute;left:{x:.0f}px;top:{STY + SH + 176}px;width:{w_:.0f}px;text-align:center;padding:16px 0;border-radius:12px;background:#FFFFFF;border:2px dashed {c};font-size:26px;font-weight:700;color:{c}", t, fade(7)))
o.append(caption(800, "클릭이나 글자 치기로 바뀌면 effect가 그리기보다 먼저 돌 수 있어요. 그래서 effect에 무거운 일을 넣으면 화면도 늦어요", 8, color=FX, size=29))
o.append(caption(880, "렌더는 계산이고 커밋이 실제 공사예요. 이 구분이 오늘 덱의 뼈대예요", 9, color=INK))
W("b1", o, "버튼 한 번에 React 안팎에서 일어나는 일을 그렸어요. 첫째는 계기예요. set 함수가 불려서 state가 바뀌면 React가 다시 그릴 일이 생겨요. 둘째는 렌더예요. React가 컴포넌트 함수를 다시 불러서 새 화면 설명서를 받아요. 셋째는 커밋이에요. 지난 설명서와 견줘서 바뀐 DOM만 고쳐요. 커밋 다음에는 두 가지 일이 남아요. 브라우저는 고쳐진 DOM을 화면에 칠하고, React는 넷째로 effect를 불러 탭 제목이나 타이머 같은 바깥을 맞춰요. 둘 가운데 어느 쪽이 먼저인지는 정해져 있지 않아요. 클릭이나 글자 치기로 바뀌면 effect가 먼저 돌 수 있어요. 그때 effect에 오래 걸리는 계산을 넣으면 화면도 그만큼 늦게 바뀌어요. React 9강에서 말한 그린 다음은 화면의 HTML을 고친 다음, 곧 커밋 다음이라는 뜻이에요. 비유하면 렌더는 설계도를 새로 그리는 일, 커밋은 바뀐 곳만 실제로 공사하는 일이에요. 설계도는 얼마든지 다시 그려도 되지만 공사는 꼭 필요한 곳만 해요.")

o = [sec("b2")] + head(P[1], "UI = f(state): 화면은 state를 넣으면 나오는 함수의 결과예요")
o.append(p(f"position:absolute;left:96px;top:210px;width:1000px;font-family:{MONO};font-size:72px;font-weight:700;color:{INK}", f'UI = <span style="color:{RND}">f</span>(<span style="color:{STC}">state</span>)', SLAM(1)))
for k, (val, out) in enumerate((("0", "0잔"), ("1", "1잔"))):
    y = 380 + k * 230
    o.append(node(96, y, 300, 130, f"count: {val}", STC, "state", 2 + k, fs=34))
    o.append(arrow(410, y + 65, 500, y + 65, GRAY, 2 + k, 5, 16))
    o.append(node(514, y, 300, 130, "Counter()", RND, "컴포넌트 함수", 2 + k, fs=34))
    o.append(arrow(828, y + 65, 918, y + 65, GRAY, 2 + k, 5, 16))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:932px;top:{y}px;width:200px;height:130px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {LINE};display:flex;align-items:center;justify-content:center">'
             + p(f"padding:10px 22px;border-radius:8px;border:2px solid #8F8F8F;background:#EFEFEF;font-size:32px;color:{INK}", out) + '</div>')
o.append(tag(96, 870, "같은 state를 넣으면 늘 같은 화면이 나와요", INK, 4, 28, lead=False))
# spreadsheet analogy
o.append(p(f"position:absolute;left:1260px;top:300px;font-size:26px;font-weight:700;color:{GRAY}", "엑셀 수식과 같아요", fade(5)))
_, tb = table(1260, 350, [140, 220, 204], [["", "A", "B"], ["1", "잔 수", "금액"], ["2", f'<span style="color:{STC};font-weight:700">3</span>', f'<span style="font-family:{MONO};color:{RND}">=A2*4500</span>'], ["", "", f'<b>13500</b>']], 26, 86, fade(5))
o.append(tb)
o.append(note(1260, 720, 564, "A2만 고치면 B2는 엑셀이 다시 계산해요.<br>B2 칸을 손으로 고치지 않아요.", SUB, 26, fade(6)))
o.append(note(1260, 840, 564, "React에서 A2는 state, B2의 수식은 컴포넌트 함수예요.", INK, 26, fade(6)))
W("b2", o, "React의 생각은 한 줄로 UI = f(state)예요. 화면은 state를 넣으면 나오는 함수의 결과라는 뜻이에요. count가 0이면 Counter 함수는 0잔 버튼을, 1이면 1잔 버튼을 돌려줘요. 같은 state를 넣으면 언제나 같은 화면이 나와요. 엑셀을 떠올리면 쉬워요. B2에 A2 곱하기 4500이라는 수식을 넣어 두면, A2만 바꿔도 B2는 엑셀이 다시 계산해요. B2 칸 글자를 손으로 고치지 않아요. React에서 A2가 state, B2의 수식이 컴포넌트 함수예요. 그래서 우리는 state만 바꾸고, 화면 계산과 반영은 React가 맡아요.")

# =====================================================================================================================
# 3. render
# =====================================================================================================================
PRICE = open(os.path.join(HERE, "out", "price.txt")).read().rstrip("\n").split("\n")
o = [sec("r1")] + head(P[2], "컴포넌트는 화면을 그리지 않고 화면 설명서를 돌려줘요")
hp, cp_ = code(96, 290, 820, '''function Price({ qty }) {
  return <p className="price">{qty * 4500}원</p>;
}

console.log(Price({ qty: 2 }));''', 24, title="price.jsx")
o.append(cp_)
o.append(arrow(560, 290 + hp + 30, 560, 290 + hp + 96, GRAY, 1, 5, 16))
o.append(p(f"position:absolute;left:96px;top:{290 + hp + 110}px;width:820px;font-size:26px;line-height:1.5;color:{SUB}", "함수를 그냥 불러서 무엇이 나오는지 찍었어요.<br>화면에는 아무것도 생기지 않아요.", fade(1)))
ht, tt = term(990, 246, 834, ["$ node price.out.cjs"] + PRICE[:6], 22, rise(1), hl={0: "#8B949E"})
o.append(tt)
TY = 246 + 52 + 18
o.append(spot(2, 1000, TY + 33 * 2 - 4, 820, 33 + 8, pad=10))
o.append(tag(990, 246 + ht + 24, "type: 어떤 태그인지", CMP, 2, 26, lead=False))
o.append(spot(3, 1000, TY + 33 * 5 - 4, 820, 33 + 8, pad=10))
o.append(tag(990, 246 + ht + 70, "props: 속성과 안에 들어갈 글자(9000, '원')", CMP, 3, 26, lead=False))
o.append(spot_off(4))
o.append(caption(860, "JSX는 이런 객체를 만드는 문법이에요. 이 객체를 React 엘리먼트라고 불러요", 4, color=RND))
o.append(why("화면을 바로 고치지 않고 설명서만 돌려주니, React가 받아서 비교하고 필요한 곳만 고칠 수 있어요", 4))
W("r1", o, "렌더가 정확히 무엇인지부터 봐요. Price 컴포넌트를 화면에 올리지 않고 그냥 함수처럼 불러서, 돌려준 값을 Node로 찍었어요. 나온 것은 평범한 자바스크립트 객체예요. type 칸에는 p라는 태그 이름이, props 칸에는 className과 안에 들어갈 9000과 원이 있어요. 컴포넌트는 화면을 그리지 않아요. 이런 모습이어야 한다는 설명서를 돌려줄 뿐이에요. JSX는 이 객체를 편하게 쓰는 문법이고, 이 객체를 React 엘리먼트라고 불러요. 렌더란 React가 컴포넌트 함수를 불러서 이 설명서를 받는 일이에요." + " 출력은 price.jsx를 JSX 변환한 뒤 Node.js v22.23.5에서 react/jsx-runtime 배포용 빌드로 실제로 실행한 결과예요. 개발용 빌드에서는 _owner, _store 칸이 더 보여요.")

o = [sec("r2")] + head(P[2], "가상 DOM은 엘리먼트 객체로 만든 나무예요")
TL = [("div", None), ("h1", '"우리 카페"'), ("p", '"아메리카노 4500원"'), ("button", '"0잔"')]
o.append(p(f"position:absolute;left:96px;top:210px;font-size:30px;font-weight:700;color:{RND}", "React 엘리먼트 나무", fade(1)))
o.append(p(f"position:absolute;left:96px;top:256px;font-size:24px;color:{SUB}", "자바스크립트 객체, 메모리 안에만 있어요", fade(1)))
tr, _c = small_tree(96, 320, [("{ type: 'div' }", None), ("{ type: 'h1' }", None), ("{ type: 'p' }", None), ("{ type: 'button' }", None)], RND, 1, nw=480, nh=84, gap=30)
o += tr
o.append(arrow(640, 520, 790, 520, CMT, 2, 6, 18))
o.append(label(715, 480, "커밋", CMT, 2, 26, mono=False))
o.append(p(f"position:absolute;left:820px;top:210px;font-size:30px;font-weight:700;color:{CMT}", "브라우저 DOM", fade(2)))
o.append(p(f"position:absolute;left:820px;top:256px;font-size:24px;color:{SUB}", "화면에 보이는 진짜 요소", fade(2)))
tr2, _c2 = small_tree(820, 320, [("&lt;div&gt;", None), ("&lt;h1&gt;우리 카페", None), ("&lt;p&gt;아메리카노…", None), ("&lt;button&gt;0잔", None)], CMT, 2, nw=480, nh=84, gap=30)
o += tr2
_, tb = table(1360, 320, [190, 274], [["", "값이 바뀌면"], [f'<span style="color:{RND}">엘리먼트</span>', "새 객체를 만들고<br>옛것은 버려요"], [f'<span style="color:{CMT}">DOM</span>', "자리 계산과 칠하기를<br>다시 해요"]], 25, 130, rise(3))
o.append(tb)
o.append(tag(1360, 760, "객체는 만들고 버려도 싸고,<br>DOM은 고칠 때마다 일이 생겨요", INK, 3, 26, lead=False, w=464))
o.append(caption(870, "그래서 React는 객체 나무로 먼저 계산하고, DOM은 바뀐 곳만 고쳐요", 4, color=INK))
W("r2", o, "렌더할 때마다 컴포넌트들이 돌려준 엘리먼트 객체가 모여 나무 모양이 돼요. 이 객체 나무를 흔히 가상 DOM이라고 불러요. 오른쪽의 브라우저 DOM과 모양은 같지만 성질이 달라요. 엘리먼트는 메모리 안의 작은 객체라서 렌더마다 새로 만들고 버려도 부담이 적어요. DOM은 화면에 보이는 진짜 요소라서, 고치면 브라우저가 글자 자리를 다시 계산하고 다시 칠해야 해요. 그래서 React는 먼저 객체 나무로 새 화면을 계산하고, DOM에는 바뀐 곳만 고쳐요. 객체 나무에서 DOM으로 옮기는 단계가 커밋이에요.")

o = [sec("r3")] + head(P[2], "렌더는 계산만 해요. 같은 입력이면 같은 결과, 바깥은 건드리지 않아요")
o.append(node(96, 330, 260, 110, "props", BL, "부모가 준 값", 1, fs=34))
o.append(node(96, 480, 260, 110, "state", STC, "React가 기억해요", 1, fs=34))
o.append(arrow(370, 385, 560, 450, GRAY, 1, 5, 16))
o.append(arrow(370, 535, 560, 470, GRAY, 1, 5, 16))
o.append(stage(574, 360, 480, 200, "렌더", "컴포넌트 함수 한 번 부르기", RND, 1, fs=44, subfs=24))
o.append(arrow(1068, 460, 1240, 460, GRAY, 1, 5, 16))
o.append(node(1254, 400, 380, 120, "엘리먼트 나무", RND, "화면 설명서", 1, fs=34, mono=False))
o.append(p(f"position:absolute;left:96px;top:650px;font-size:28px;font-weight:700;color:{RED}", "렌더 도중에 하지 않는 일", fade(2)))
NO = [("set 함수 부르기", "렌더가 끝없이 반복돼요", "8파트"), ("DOM 직접 고치기", "React의 커밋과 어긋나요", "3파트"), ("서버 요청, 타이머", "렌더마다 다시 시작돼요", "7파트 effect로")]
for k, (a, b, c) in enumerate(NO):
    x = 96 + k * 584
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x}px;top:700px;width:560px;height:162px;box-sizing:border-box;padding:20px 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};border-left:8px solid {RED};display:flex;flex-direction:column;gap:8px">'
             + p(f"font-size:30px;font-weight:700;color:{INK}", "✕ " + a) + p(f"font-size:24px;color:{SUB}", b) + p(f"font-size:22px;font-weight:700;color:{GRAY}", c) + '</div>')
o.append(caption(900, "React는 렌더를 몇 번이고 다시 부를 수 있어요. 그래서 렌더는 계산만 해야 안전해요", 5, color=INK, size=28))
W("r3", o, "렌더는 props와 state를 받아 엘리먼트 나무를 돌려주는 계산이에요. 같은 props와 state면 언제나 같은 나무가 나와야 해요. 이런 성질을 순수하다고 해요. 렌더 도중에 바깥을 바꾸면 문제가 생겨요. set 함수를 부르면 렌더가 다시 렌더를 불러 끝없이 돌아요. 8파트에서 실제 오류를 봐요. DOM을 직접 고치면 React가 커밋할 때 생각한 모습과 어긋나요. 서버 요청이나 타이머를 렌더 안에서 시작하면 렌더마다 또 시작돼요. 이런 일은 7파트의 effect나 이벤트 함수에서 해요. React는 렌더를 언제든 다시 부를 수 있다고 가정해요. 그래서 렌더는 계산만 해야 안전해요.")

R = RES["commit"]["steps"][1]
mt = R["muts"][0]
o = [sec("r4")] + head(P[2], "커밋: 나무는 통째로 새로 만들었는데, DOM은 글자 하나만 바뀌어요")
hc, cc = code(96, 290, 900, '''function Commit() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  return (
    <div>
      <h1>우리 카페</h1>
      <p>아메리카노 4500원</p>
      <button onClick={() => setCount(count + 1)}>
        {count}잔
      </button>
    </div>
  );
}''', 22, title="버튼을 한 번 눌러요")
o.append(cc)
o.append(box(1, 96 + 30, ly(290, 5, 22) - 2, 860, 22 * LH * 7 + 4, RND, 4, 8))
o.append(tag(96, 290 + hc + 44, "렌더: div, h1, p, button 엘리먼트를 모두 새로 만들어요", RND, 1, 26, lead=False))
hcon, con = console2(1060, 290, 764, logs("commit", 1), 24, 66, rise(2))
o.append(p(f"position:absolute;left:1060px;top:246px;font-size:24px;font-weight:700;color:{GRAY}", "Console", fade(2)))
o.append(con)
dy = 290 + hcon + 90
o.append(p(f"position:absolute;left:1060px;top:{dy - 44}px;font-size:24px;font-weight:700;color:{GRAY}", "DOM에서 실제로 바뀐 곳 (MutationObserver 기록)", fade(3)))
o.append(f'<div{rise(3)} style="position:absolute;left:1060px;top:{dy}px;width:764px;height:120px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};border-top:6px solid {CMT};display:flex;align-items:center;gap:18px">'
         + p(f"font-family:{MONO};font-size:30px;font-weight:900;color:{CMT}", "~")
         + p(f"font-family:{MONO};font-size:27px;color:{INK};white-space:nowrap", f'&lt;button&gt; 글자 <b style="color:{CMP}">"{e(mt["old"])}"</b> → <b style="color:{CMT}">"{e(mt["val"])}"</b>') + '</div>')
o.append(tag(1060, dy + 170, "기록은 이 한 줄뿐이에요. h1과 p는 손대지 않았어요", CMT, 4, 26, lead=False, w=764))
o.append(pulse(4, "r4-dom") if False else "")
W("r4", o, "이번에는 커밋을 실제로 확인해요. 제목, 설명, 버튼이 있는 컴포넌트에서 버튼을 한 번 눌렀어요. Console에 렌더 1이 찍혔으니 함수가 다시 불렸고, div, h1, p, button 엘리먼트가 모두 새로 만들어졌어요. 그런데 페이지에 MutationObserver를 붙여 DOM이 바뀐 곳을 기록해 보니 단 한 줄이었어요. button 안의 글자 0이 1로 바뀐 것뿐이에요. h1과 p는 새 엘리먼트가 만들어졌지만 DOM은 그대로예요. 렌더를 많이 해도 화면이 느려지지 않는 이유가 여기 있어요. 바뀐 곳만 골라내는 방법은 다음 파트의 재조정이에요." + REAL + " DOM 기록은 페이지에 MutationObserver를 붙여 실제로 받은 결과예요.")

# =====================================================================================================================
# 4. reconciliation and key
# =====================================================================================================================
o = [sec("c1")] + head(P[3], "재조정: 지난 나무와 새 나무를 같은 자리끼리 견줘요")
o.append(p(f"position:absolute;left:96px;top:220px;font-size:28px;font-weight:700;color:{GRAY}", "지난 렌더", fade(1)))
ta, ca = small_tree(96, 280, [("div", None), ("h1", '"우리 카페"'), ("p", '"아메리카노 4500원"'), ("button", '"0잔"')], GRAY, 1, nw=520, nh=110, gap=40)
o += ta
o.append(p(f"position:absolute;left:1000px;top:220px;font-size:28px;font-weight:700;color:{RND}", "이번 렌더", fade(1)))
tb_, cb = small_tree(1000, 280, [("div", None), ("h1", '"우리 카페"'), ("p", '"아메리카노 4500원"'), ("button", '"1잔"')], RND, 1, nw=520, nh=110, gap=40, hl={3: CMP})
o += tb_
VERD = [("같은 div, 그대로", GR), ("같은 h1, 같은 글자", GR), ("같은 p, 같은 글자", GR), ("같은 button, 글자만 다름", CMP)]
for k, ((ax, ay), (bx, by)) in enumerate(zip(ca, cb)):
    x1 = 96 + (520 if k == 0 else 520) + 6
    x2 = 1000 + (0 if k == 0 else 70) - 6
    o.append(link(2 + k, x1, ay, x2, by, VERD[k][1], 4))
    o.append(p(f"position:absolute;left:1530px;top:{by - 18}px;font-size:24px;font-weight:700;color:{VERD[k][1]};white-space:nowrap", ("✓ " if k < 3 else "→ ") + VERD[k][0], fade(2 + k)))
o.append(caption(900, "견줘서 다른 곳만 커밋 목록에 올려요. 이번에는 button 글자 하나예요", 6, color=CMP))
W("c1", o, "React가 바뀐 곳을 찾는 방법을 재조정이라고 해요. 지난 렌더에서 받은 나무와 이번 렌더의 새 나무를 위에서부터 같은 자리끼리 견줘요. 맨 위 div는 둘 다 div라서 그대로 둬요. h1과 p는 종류도 글자도 같아요. button은 종류가 같고 글자만 0잔에서 1잔으로 달라요. 그래서 커밋할 일은 button 글자 바꾸기 하나뿐이에요. 앞 장의 MutationObserver 기록이 정확히 이 한 줄이었어요. 다음 장에서 같은 자리에 다른 종류가 오면 어떻게 되는지 봐요.")

T1, T2 = RES["type"]["steps"][0]["vals"], RES["type"]["steps"][1]["vals"]
o = [sec("c2")] + head(P[3], "같은 자리에 같은 종류면 남기고, 다른 종류면 지우고 새로 만들어요")
h_, ca1 = code(96, 290, 900, '''<div className={wide ? "wide" : ""}>
  <input />
</div>''', 24, title="규칙 1: 종류는 그대로, 속성만 바뀌어요")
o.append(ca1)
h2_, ca2 = code(96, 290 + h_ + 110, 900, '''{wide ? (
  <section><input /></section>
) : (
  <div><input /></div>
)}''', 24, title="규칙 2: div가 section으로 바뀌어요")
o.append(ca2)
o.append(underline(2, 96 + 40, 96 + 40 + tw("className", 24) + tw("<div ", 24), ly(290, 0) + 34, GR, 5))
o.append(underline(3, 96 + 40 + tw("  <", 24), 96 + 40 + tw("  <section", 24), ly(290 + h_ + 110, 1) + 34, RED, 5))
o.append(underline(3, 96 + 40 + tw("  <", 24), 96 + 40 + tw("  <div", 24), ly(290 + h_ + 110, 3) + 34, RED, 5))
o.append(p(f"position:absolute;left:1070px;top:246px;font-size:24px;font-weight:700;color:{GRAY}", "두 칸에 '샷 추가'를 치고 넓게를 켰어요", fade(1)))
SC = 322 / 200
hs1, s1 = shot(1070, 290, 350, "type-1", 76, rise(1), w_css=200)
o.append(s1)
o.append(arrow(1428, 290 + hs1 / 2 + 14, 1466, 290 + hs1 / 2 + 14, GRAY, 1, 5, 14))
hs2, s2 = shot(1474, 290, 350, "type-2", 76, rise(1), w_css=200)
o.append(s2)
sy = 290 + 14
o.append(box(2, 1474 + 14 + 8 * SC - 5, sy + 29 * SC - 5, 153 * SC + 10, 21 * SC + 4, GR, 4, 6))
o.append(box(3, 1474 + 14 + 8 * SC - 5, sy + 50 * SC + 1, 153 * SC + 10, 21 * SC + 4, RED, 4, 6))
o.append(tag(1070, 290 + hs1 + 80, f'위 칸(규칙 1): "{T2[0]}" 그대로', GR, 2, 28, lead=False))
o.append(tag(1070, 290 + hs1 + 140, '아래 칸(규칙 2): 비었어요 (예전 input은 지워졌어요)', RED, 3, 28, lead=False))
o.append(caption(880, "종류가 바뀌면 그 아래 나무와 state가 통째로 사라져요", 4, color=INK))
W("c2", o, "재조정의 규칙은 두 가지예요. 첫째, 같은 자리에 같은 종류의 태그나 컴포넌트가 오면 DOM과 state를 남기고 바뀐 속성만 고쳐요. 위 코드처럼 className만 바뀌면 input은 그대로 남아서 친 글자도 남아요. 둘째, 같은 자리에 다른 종류가 오면 옛것을 지우고 새로 만들어요. 아래 코드는 div와 section이 바뀌는데, 그러면 그 안의 input도 새로 만들어져서 친 글자가 사라져요. 실제로 두 칸에 샷 추가를 치고 넓게를 켰더니 아래쪽 칸만 비었어요. 위쪽 칸이 규칙 1, 아래쪽 칸이 규칙 2예요. 종류가 바뀌면 그 아래 나무와 state가 통째로 사라진다는 것을 기억해요." + REAL)

# --- list by position
def list_col(x, y, names, color, order, w=300, h=74, gap=22, memo_at=None, ids=None, idcol=None):
    out, cs = [], []
    for k, n in enumerate(names):
        yy = y + k * (h + gap)
        out.append(node(x, yy, w, h, n, color, None, order, fs=28, mono=False))
        if ids:
            out.append(p(f"position:absolute;left:{x - 92}px;top:{yy + h / 2 - 18}px;width:80px;text-align:right;font-family:{MONO};font-size:24px;font-weight:700;color:{idcol}", ids[k], fade(order)))
        cs.append((x, yy + h / 2))
    return out, cs


o = [sec("c3")] + head(P[3], "key가 순서 번호면, React는 자리 번호로 짝을 지어요")
o.append(p(f"position:absolute;left:200px;top:220px;font-size:26px;font-weight:700;color:{GRAY}", "지난 렌더", fade(1)))
la, pa = list_col(200, 280, ["아메리카노", "라떼"], GRAY, 1, ids=["key 0", "key 1"], idcol=KEY)
o += la
o.append(p(f"position:absolute;left:860px;top:220px;font-size:26px;font-weight:700;color:{RND}", "맨 앞에 녹차를 넣은 렌더", fade(2)))
lb, pb = list_col(860, 280, ["녹차", "아메리카노", "라떼"], RND, 2, ids=["key 0", "key 1", "key 2"], idcol=KEY)
o += lb
for k in range(2):
    o.append(link(3, 650, pa[k][1], 860 - 104, pb[k][1], CMP, 4))
o.append(p(f"position:absolute;left:1180px;top:{pb[0][1] - 18}px;font-size:24px;font-weight:700;color:{CMP};white-space:nowrap", "0번 짝: 글자만 '녹차'로 바꿈", fade(3)))
o.append(p(f"position:absolute;left:1180px;top:{pb[1][1] - 18}px;font-size:24px;font-weight:700;color:{CMP};white-space:nowrap", "1번 짝: 글자만 '아메리카노'로", fade(3)))
o.append(p(f"position:absolute;left:1180px;top:{pb[2][1] - 18}px;font-size:24px;font-weight:700;color:{CMT};white-space:nowrap", "2번: 새로 만듦", fade(3)))
o.append(chip(200 + 310, pa[0][1] - 24, "얼음 적게", STC, fade(1), 22, False, tid="memo0"))
o.append(chip(860 + 310, pb[0][1] + 18, "얼음 적게", STC, fly(4, "memo0"), 22, False))
o.append(tag(200, 640, "입력칸은 0번 자리에 남아서 이제 녹차 옆에 있어요", STC, 4, 27, lead=False))
hk, sk = shot(1440, 520, 384, "keys-index-2", 72, rise(5), w_css=150)
o.append(p(f"position:absolute;left:1440px;top:476px;font-size:22px;font-weight:700;color:{GRAY}", "실제 화면 (key={index})", fade(5)))
o.append(sk)
o.append(caption(880, "아메리카노 옆에 적은 메모가 녹차 옆으로 옮겨 갔어요. React는 순서 번호만 봤으니까요", 6, color=INK, size=28))
W("c3", o, "목록도 같은 규칙으로 견줘요. 그런데 목록은 무엇이 같은 줄인지 알려 줘야 해요. 그 표시가 key예요. key로 순서 번호 index를 주면, React는 0번은 0번끼리, 1번은 1번끼리 짝을 지어요. 맨 앞에 녹차를 넣으면 0번 줄은 아메리카노에서 녹차로 글자만 바뀌었다고 판단하고, 1번 줄도 글자만 바꾸고, 2번은 새로 만들어요. 그래서 아메리카노 줄의 입력칸에 적어 둔 얼음 적게는 0번 자리에 그대로 남아서 녹차 옆에 붙어요. 오른쪽이 실제로 그렇게 된 화면이에요." + REAL)

o = [sec("c4")] + head(P[3], "key가 id면, React는 같은 메뉴끼리 짝을 지어요")
la, pa = list_col(200, 280, ["아메리카노", "라떼"], GRAY, 1, ids=["key 1", "key 2"], idcol=KEY)
o += la
o.append(p(f"position:absolute;left:200px;top:220px;font-size:26px;font-weight:700;color:{GRAY}", "지난 렌더", fade(1)))
lb, pb = list_col(860, 280, ["녹차", "아메리카노", "라떼"], RND, 2, ids=["key 3", "key 1", "key 2"], idcol=KEY)
o += lb
o.append(p(f"position:absolute;left:860px;top:220px;font-size:26px;font-weight:700;color:{RND}", "맨 앞에 녹차를 넣은 렌더", fade(2)))
for k in range(2):
    o.append(link(3, 650, pa[k][1], 860 - 104, pb[k + 1][1], KEY, 4))
o.append(p(f"position:absolute;left:1180px;top:{pb[0][1] - 18}px;font-size:24px;font-weight:700;color:{CMT};white-space:nowrap", "key 3: 새로 만들어 맨 앞에 끼움", fade(3)))
o.append(p(f"position:absolute;left:1180px;top:{pb[1][1] - 18}px;font-size:24px;font-weight:700;color:{KEY};white-space:nowrap", "key 1, 2: 그대로, 자리만 옮김", fade(3)))
o.append(chip(200 + 310, pa[0][1] - 24, "얼음 적게", STC, fade(1), 22, False, tid="memo1"))
o.append(chip(860 + 310, pb[1][1] + 18, "얼음 적게", STC, fly(4, "memo1"), 22, False))
o.append(tag(200, 640, "입력칸이 아메리카노와 함께 움직여요", STC, 4, 27, lead=False))
before = img_uri(os.path.join(SHOTS, "keys-index-2.png"), (0, 0, 300, 144))
after = img_uri(os.path.join(SHOTS, "keys-id-2.png"), (0, 0, 300, 144))
o.append(p(f"position:absolute;left:1333px;top:476px;font-size:22px;font-weight:700;color:{GRAY}", "끌어서 비교: 왼쪽 key={index}, 오른쪽 key={m.id}", fade(5)))
o.append(f'<div{rise(5)} style="position:absolute;left:1350px;top:516px;width:474px;height:256px;box-sizing:border-box;padding:12px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
         + compare("c4cmp", 12, 12, 450, 228, f'<img src="{before}" style="width:450px;height:228px;display:block">', f'<img src="{after}" style="width:450px;height:228px;display:block">', 50).replace("position:absolute;left:12px;top:12px", "position:absolute;left:12px;top:12px") + '</div>')
o.append(caption(880, "key는 '이 줄이 지난번의 어느 줄인가'를 알려 주는 이름이에요", 6, color=KEY))
W("c4", o, "이번에는 key로 메뉴의 id를 줘요. React는 key가 같은 것끼리 짝을 지어요. key 1 아메리카노와 key 2 라떼는 지난 렌더에도 있었으니 그대로 두고 자리만 옮겨요. key 3 녹차만 새로 만들어 맨 앞에 끼워요. 그래서 아메리카노 줄의 입력칸과 그 안의 글자도 아메리카노와 함께 움직여요. 오른쪽 그림은 손잡이를 끌어서 index일 때와 id일 때를 견줘 볼 수 있어요. key는 이 줄이 지난번의 어느 줄인지 알려 주는 이름이에요." + REAL)

o = [sec("c5")] + head(P[3], "key로 쓸 값은 '겹치지 않고, 렌더마다 바뀌지 않는 것'이에요")
_, tb = table(96, 240, [420, 360, 948], [["key로 준 값", "결과", "까닭"],
                                        [f'<span style="font-family:{MONO}">m.id</span>', f'<span style="color:{GR}">좋아요</span>', "같은 메뉴는 렌더가 바뀌어도 같은 key예요"],
                                        [f'<span style="font-family:{MONO}">m.name</span>', f'<span style="color:{GR}">겹치지 않으면 좋아요</span>', "이름이 같은 메뉴가 둘이면 짝이 헷갈려요"],
                                        [f'<span style="font-family:{MONO}">index</span>', f'<span style="color:{OR}">순서가 안 바뀔 때만</span>', "끼우거나 빼거나 정렬하면 다른 줄과 짝이 돼요"],
                                        [f'<span style="font-family:{MONO}">Math.random()</span>', f'<span style="color:{RED}">쓰지 않아요</span>', "렌더마다 새 key라서 모든 줄을 지우고 다시 만들어요"],
                                        ["안 적음", f'<span style="color:{RED}">경고</span>', "React는 index를 쓰고 Console에 key 경고를 띄워요"]], 27, 108, STAGGER(1, 140), colors={(0, 0): "#FFFFFF"})
o.append(tb)
o.append(caption(900, "key는 형제 사이에서만 겹치지 않으면 돼요. 화면 전체에서 유일할 필요는 없어요", 2, color=INK, size=28))
W("c5", o, "key로 쓸 값을 고르는 기준은 두 가지예요. 형제 줄끼리 겹치지 않을 것, 같은 항목이면 렌더가 바뀌어도 같은 값일 것. 데이터의 id가 가장 좋아요. 이름도 겹치지 않으면 쓸 수 있어요. index는 순서가 절대 안 바뀌는 목록에서만 괜찮아요. 끼우거나 빼거나 정렬하면 앞 장처럼 다른 줄과 짝이 돼요. Math.random은 렌더마다 새 값이라서 모든 줄을 지우고 다시 만들어요. key를 안 적으면 React가 index를 쓰고 React 8강에서 본 key 경고를 띄워요. key는 같은 부모 아래 형제 사이에서만 겹치지 않으면 돼요.")

# =====================================================================================================================
# 5. state snapshot and batching
# =====================================================================================================================
o = [sec("s1")] + head(P[4], "state는 함수 밖, React가 컴포넌트마다 들고 있는 칸이에요")
o.append(p(f"position:absolute;left:96px;top:220px;font-size:28px;font-weight:700;color:{GRAY}", "함수 안의 let", fade(1)))
for k in range(3):
    y = 280 + k * 170
    o.append(node(96, y, 380, 130, f"렌더 {k + 1}", RND, "let qty = 0;", 1, fs=30, mono=False))
o.append(tag(96, 820, "부를 때마다 0부터 새로 만들어요", RED, 1, 27, lead=False))
o.append(p(f"position:absolute;left:760px;top:220px;font-size:28px;font-weight:700;color:{STC}", "useState", fade(2)))
for k in range(3):
    y = 280 + k * 170
    o.append(node(760, y, 380, 130, f"렌더 {k + 1}", RND, f"count: {k}", 2, fs=30, mono=False))
    o.append(arrow(1440, 370 + 0 * 0, 1150, y + 65, STC, 3, 4, 14, dash=True))
o.append(f'<div{rise(3)} style="position:absolute;left:1450px;top:300px;width:374px;height:400px;box-sizing:border-box;border-radius:18px;background:#F1ECFB;border:4px solid {STC};padding:26px">'
         + p(f"font-size:28px;font-weight:700;color:{STC}", "React의 기억")
         + p(f"margin-top:6px;font-size:22px;color:{SUB}", "Counter 컴포넌트 칸")
         + f'<div style="margin-top:30px;height:110px;border-radius:12px;background:#FFFFFF;border:3px solid {STC};display:flex;align-items:center;justify-content:center">'
         + p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{STC}", "count: 2") + '</div>'
         + p(f"margin-top:24px;font-size:22px;color:{SUB};line-height:1.5", "set 함수가 이 칸을 바꾸고<br>다음 렌더를 부탁해요") + '</div>')
o.append(tag(760, 820, "useState는 이 칸에서 지금 값을 꺼내 줘요", STC, 3, 27, lead=False))
o.append(caption(900, "렌더는 함수를 다시 부르는 일이라, 기억할 값은 함수 밖에 둬야 해요", 4, color=INK, size=28))
W("s1", o, "렌더는 컴포넌트 함수를 다시 부르는 일이었어요. 함수 안에서 let으로 만든 변수는 부를 때마다 처음부터 새로 만들어져요. 그래서 React 9강에서 let qty를 올려도 다음 렌더에는 다시 0이었어요. useState의 값은 함수 안에 있지 않아요. React가 컴포넌트마다 기억 칸을 따로 두고, 렌더할 때 useState가 그 칸에서 지금 값을 꺼내 줘요. set 함수는 이 칸의 값을 바꾸고 다음 렌더를 부탁하는 함수예요.")

C = RES["counter"]["steps"][1]
o = [sec("s2")] + head(P[4], "한 번의 렌더 안에서 state는 사진처럼 고정돼 있어요")
hc, cc = code(96, 290, 820, '''function Counter() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  function handleClick() {
    setCount(count + 1);
    console.log("클릭 직후", count);
  }

  return <button onClick={handleClick}>{count}잔</button>;
}''', 21)
o.append(cc)
o.append(lspot(1, 96, 290, 820, hc, ly(290, 5, 21) - 2, 21 * LH * 2 + 4, "#FFFFFF", STC))
o.append(cursor(1, 1300, 760))
o.append(cursor_off(2))
hcon, con = console2(990, 246, 834, logs("counter", 1), 26, 70, rise(2))
o.append(con)
o.append(box(3, 994, 246 + 50, 826, 66, RED, 4, 6))
# snapshots
for k, (t, v, c) in enumerate((("렌더 0의 사진", "count = 0", GRAY), ("렌더 1의 사진", "count = 1", STC))):
    x = 990 + k * 430
    o.append(f'<div{rise(4 + k)} style="position:absolute;left:{x}px;top:560px;width:404px;height:200px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {c};padding:20px 24px">'
             + p(f"font-size:24px;font-weight:700;color:{c}", t) + p(f"margin-top:14px;font-family:{MONO};font-size:34px;font-weight:700;color:{INK}", v)
             + p(f"margin-top:14px;font-size:20px;color:{SUB}", "이 렌더의 handleClick도 이 값을 봐요") + '</div>')
o.append(arrow(1400, 660, 1416, 660, STC, 5, 4, 14))
o.append(tag(990, 820, "set은 지금 사진을 고치지 않고, 다음 사진을 부탁해요", STC, 5, 27, lead=False))
W("s2", o, "버튼을 누르면 handleClick이 setCount(count + 1)을 부르고 바로 count를 찍어요. 실제 Console에는 클릭 직후 0이 먼저 찍히고, 그다음 렌더 1이 찍혔어요. set을 불렀는데 왜 0일까요? 렌더 한 번은 그때의 state로 찍은 사진과 같아요. 렌더 0에서 만든 handleClick은 count가 0인 사진 속에 살아요. setCount는 그 사진을 고치지 않고 React에게 count를 1로 한 다음 렌더를 부탁해요. 새 값은 다음 사진인 렌더 1에서 보여요." + REAL)

L_ = RES["later"]["steps"][1]["logs"]
o = [sec("s3")] + head(P[4], "2초 뒤에 찍어도 그 렌더의 사진 속 값이 나와요")
hc, cc = code(96, 290, 820, '''function handleClick() {
  setCount(count + 1);
  setTimeout(() => console.log("2초 뒤", count), 2000);
}''', 23)
o.append(cc)
AX, AY, AW = 160, 650, 1600
o.append(f'<div{fade(1)} style="position:absolute;left:{AX}px;top:{AY}px;width:{AW}px;height:4px;background:{INK}"></div>')
o.append(p(f"position:absolute;left:{AX + AW + 10}px;top:{AY - 18}px;font-size:24px;color:{SUB}", "시간", fade(1)))
for k in range(3):
    x = AX + 40 + k * 130
    o.append(node(x - 50, AY - 170, 120, 70, f"클릭 {k + 1}", STC, None, 1 + k, fs=24, mono=False))
    o.append(p(f"position:absolute;left:{x - 50}px;top:{AY - 90}px;width:120px;text-align:center;font-family:{MONO};font-size:22px;color:{STC}", f"사진: {k}", fade(1 + k)))
    o.append(edge(x + 10, AY - 50, x + 10, AY, STC, 1 + k))
o.append(p(f"position:absolute;left:{AX + 470}px;top:{AY - 150}px;font-size:26px;font-weight:700;color:{INK}", "화면은 3잔", fade(4)))
o.append(p(f"position:absolute;left:{AX + 30}px;top:{AY + 30}px;font-size:24px;color:{GRAY}", "0초", fade(1)))
o.append(p(f"position:absolute;left:{AX + 1080}px;top:{AY + 30}px;font-size:24px;color:{GRAY}", "2초 뒤", fade(5)))
hcon, con = console2(AX + 1000, 260, 600, logs("later", 1), 26, 70, rise(5))
o.append(con)
o.append(arrow(AX + 1180, AY - 20, AX + 1180, 260 + hcon + 20, FX, 5, 4, 14))
o.append(caption(820, "세 함수가 각자 자기 렌더의 사진(0, 1, 2)을 들고 있어요", 6, color=STC))
W("s3", o, "사진이라는 말을 더 확실히 확인해 봐요. 버튼을 누를 때마다 count를 1 올리고, 2초 뒤에 count를 찍게 했어요. 버튼을 빠르게 세 번 누르면 화면은 3잔이 돼요. 그런데 2초 뒤 Console에는 3, 3, 3이 아니라 0, 1, 2가 찍혔어요. 첫 클릭의 함수는 count가 0인 렌더에서, 둘째는 1인 렌더에서, 셋째는 2인 렌더에서 만들어졌기 때문이에요. 함수는 만들어진 렌더의 사진을 계속 들고 있어요. 나중에 찍어도 값이 바뀌지 않아요." + REAL)

o = [sec("s4")] + head(P[4], "set을 여러 번 불러도 렌더는 한 번이에요. 이것을 batching이라고 해요")
hc, cc = code(96, 280, 860, '''function addValue() {
  setCount(count + 1);
  setCount(count + 1);
  setCount(count + 1);
}

function addFn() {
  setCount((c) => c + 1);
  setCount((c) => c + 1);
  setCount((c) => c + 1);
}''', 23)
o.append(cc)
hv, cv = console2(1020, 280, 804, logs("batch", 1), 25, 66, rise(1))
o.append(p(f"position:absolute;left:1020px;top:236px;font-size:24px;font-weight:700;color:{GRAY}", "값으로 +3 누름 (0잔에서)", fade(1)))
o.append(cv)
# queue value
QY = 280 + hv + 40
for k in range(3):
    o.append(node(1020 + k * 200, QY, 180, 66, "0 + 1", STC, None, 2, fs=26))
o.append(arrow(1620, QY + 33, 1680, QY + 33, GRAY, 2, 4, 14))
o.append(node(1694, QY, 130, 66, "1", STC, None, 2, fs=30))
QY2 = QY + 150
hf, cf = console2(1020, QY2, 804, logs("batch", 2), 25, 66, rise(3))
o.append(p(f"position:absolute;left:1020px;top:{QY2 - 44}px;font-size:24px;font-weight:700;color:{GRAY}", "함수로 +3 누름 (1잔에서)", fade(3)))
o.append(cf)
QY3 = QY2 + hf + 40
for k in range(3):
    o.append(node(1020 + k * 200, QY3, 180, 66, f"{k + 1} → {k + 2}", STC, None, 4, fs=26))
o.append(arrow(1620, QY3 + 33, 1680, QY3 + 33, GRAY, 4, 4, 14))
o.append(node(1694, QY3, 130, 66, "4", STC, None, 4, fs=30))
o.append(tag(96, 280 + hc + 50, "두 경우 모두 Console의 렌더는 한 줄이에요", RND, 2, 27, lead=False))
o.append(tag(96, 280 + hc + 100, "값으로: 세 번 다 '0 + 1'을 부탁해서 1", STC, 2, 26, lead=False))
o.append(tag(96, 280 + hc + 145, "함수로: 앞 결과를 받아 이어서 1, 2, 3을 더해 4", STC, 4, 26, lead=False))
o.append(why("앞의 set 결과를 이어받아야 하면 값 대신 함수로 넘겨요", 5))
W("s4", o, "set을 여러 번 부르면 React는 그때마다 렌더하지 않고, 부탁을 줄 세웠다가 이벤트 함수가 끝난 뒤 한 번에 렌더해요. 이것을 batching이라고 해요. 값으로 +3을 누르면 세 줄 모두 지금 사진의 count인 0을 보고 0 + 1을 부탁해요. 그래서 줄을 다 처리해도 1이고, 렌더도 한 번만 찍혔어요. 함수로 넘기면 React가 줄을 처리하면서 앞의 결과를 c로 넘겨줘요. 1에서 2, 2에서 3, 3에서 4가 되고, 이번에도 렌더는 한 번이에요. 앞의 결과를 이어받아야 할 때는 함수로 넘기는 이유예요." + REAL)

o = [sec("s5")] + head(P[4], "정리: set은 '지금 값 바꾸기'가 아니라 '다음 렌더 부탁하기'예요")
_, tb = table(96, 240, [520, 560, 648], [["궁금했던 것", "까닭", "이렇게 해요"],
                                        ["set 다음 줄이 옛값", "지금 렌더의 사진을 보고 있어서", "새 값으로 할 일은 그 값을 변수에 담아 써요"],
                                        ["세 번 불렀는데 1", "세 번 모두 같은 사진의 값을 봐서", "setCount((c) =&gt; c + 1)"],
                                        ["렌더가 한 번만 찍혀요", "이벤트가 끝날 때까지 부탁을 모아요", "그대로 두면 돼요. 렌더가 줄어요"],
                                        ["나중에 찍어도 옛값", "함수가 만들어진 렌더의 사진을 들고 있어서", "최신 값이 필요하면 다음 렌더에서 읽어요"]], 26, 118, STAGGER(1, 140))
o.append(tb)
o.append(caption(900, "렌더 = 그때의 state로 찍은 사진, set = 다음 사진을 찍어 달라는 부탁", 2, color=STC))
W("s5", o, "5파트를 표로 모았어요. set 다음 줄이 옛값인 건 지금 렌더의 사진을 보고 있어서예요. 새 값으로 무언가 해야 하면 새 값을 변수에 담아 그 변수로 해요. 세 번 불렀는데 1만 오르는 건 세 번 모두 같은 사진의 값을 봐서예요. 앞 결과를 이어받으려면 함수로 넘겨요. 렌더가 한 번만 찍히는 건 batching 덕분이고, 그대로 두면 돼요. 나중에 찍어도 옛값인 것도 사진 때문이에요. 렌더는 그때의 state로 찍은 사진, set은 다음 사진을 찍어 달라는 부탁이라고 기억해요.")

# =====================================================================================================================
# 6. hooks order
# =====================================================================================================================
o = [sec("h1")] + head(P[5], "React는 훅을 이름이 아니라 부른 순서로 찾아요")
hc, cc = code(96, 290, 820, '''function Menu() {
  const [name, setName] = useState("라떼");
  const [qty, setQty] = useState(1);
  useEffect(() => { … }, [qty]);
  …
}''', 25)
o.append(cc)
o.append(p(f"position:absolute;left:1060px;top:240px;font-size:28px;font-weight:700;color:{STC}", "React의 기억: Menu 칸", fade(1)))
SL = [("1번", 'useState  "라떼"'), ("2번", "useState  1"), ("3번", "useEffect  [qty]")]
for k, (n, v) in enumerate(SL):
    y = 300 + k * 120
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:1060px;top:{y}px;width:764px;height:96px;box-sizing:border-box;border-radius:12px;background:#F1ECFB;border:3px solid {STC};display:flex;align-items:center;gap:26px;padding:0 26px">'
             + p(f"width:90px;font-size:30px;font-weight:900;color:{STC}", n) + p(f"font-family:{MONO};font-size:28px;color:{INK}", e(v)) + '</div>')
    o.append(arrow(930, ly(290, 1 + k, 25) + 19, 1046, y + 48, STC, 1 + k, 4, 14, dash=True))
o.append(tag(1060, 700, "칸에는 name, qty 같은 이름이 없어요", RED, 4, 27, lead=False))
o.append(caption(820, "렌더마다 훅을 같은 순서로 부르면, 1번 훅은 늘 1번 칸을 받아요", 5, color=INK))
W("h1", o, "useState를 부를 때 우리는 name이나 qty라는 이름을 붙이지만, 그건 구조 분해로 받은 변수 이름일 뿐이에요. React는 그 이름을 몰라요. React가 아는 건 이 컴포넌트에서 몇 번째로 불린 훅인지예요. 첫 번째 useState는 1번 칸, 두 번째는 2번 칸, useEffect는 3번 칸을 받아요. 렌더마다 같은 순서로 부르면 1번 훅은 늘 1번 칸의 값을 받아요. 그래서 순서가 바뀌면 안 돼요. 다음 장에서 순서가 바뀌면 실제로 무슨 일이 나는지 봐요.")

HK = RES["hooks"]["steps"][1]["logs"]
herr = [c for c in HK if c["type"] == "error"][0]["fmt"]
o = [sec("h2")] + head(P[5], "if 안에 훅을 두면 칸이 하나씩 밀려서, 메모 자리에 잔 수가 들어와요")
hc, cc = code(96, 280, 820, '''function Menu({ showMemo }) {
  const [name] = useState("라떼");
  if (showMemo) {
    const [memo] = useState("샷 추가");
    console.log(memo);
  }
  const [qty] = useState(1);
  return <p>{name} {qty}잔</p>;
}''', 23, title="메모 보기를 누르면 showMemo가 true가 돼요")
o.append(cc)
o.append(lspot(1, 96, 280, 820, hc, ly(280, 2, 23) - 2, 23 * LH * 4 + 4, "#FFFFFF", RED))
_, tb = table(96, 280 + hc + 60, [200, 310, 310], [["칸", "지난 렌더", "이번 렌더"], ["1번", "name", "name"], ["2번", "qty  (값 1)", f'<span style="color:{RED}">memo ← 1을 받음</span>'], ["3번", "없음", f'<span style="color:{RED}">qty ← 새 칸</span>']], 24, 64, rise(2))
o.append(tb)
hcon, con = console2(990, 236, 834, [["info", raw("hooks", 1, 0), "", 1]], 26, 66, rise(3))
o.append(con)
o.append(tag(990, 236 + hcon + 36, "'샷 추가'가 아니라 qty의 1이 찍혔어요", RED, 3, 26, lead=False))
ERR_LINES = herr.split("\n")
hl_ = {}
import textwrap
EL = textwrap.wrap(ERR_LINES[0].split(" For more")[0], 66) + [""] + ERR_LINES[2:8]
htm, ct = term(990, 236 + hcon + 80, 834, EL, 18, rise(4), "Console 오류 (React)", hl={0: "#F48771", 1: "#F48771"})
o.append(ct)
o.append(p(f"position:absolute;left:990px;top:{236 + hcon + 80 + htm + 24}px;width:834px;font-family:{MONO};font-size:22px;line-height:1.4;color:{RED};font-weight:700", "Uncaught Error: Rendered more hooks than during the previous render.", fade(5)))
W("h2", o, "훅을 if 안에 넣으면 어떻게 되는지 실제로 돌려 봤어요. 처음에는 showMemo가 false라서 useState를 두 번 불러요. name이 1번 칸, qty가 2번 칸이에요. 메모 보기를 누르면 if 안의 useState까지 세 번 불러요. 이제 두 번째로 불린 memo가 2번 칸을 받는데, 그 칸에는 qty의 값 1이 들어 있어요. 그래서 console.log(memo)에 샷 추가가 아니라 1이 찍혔어요. qty는 3번 칸을 처음 받아요. React는 지난 렌더와 순서가 다르다는 표를 Console에 보여 주고, 훅 개수가 늘었다는 오류로 멈춰요." + REAL + " 오류 메시지는 첫 문장과 순서 표만 옮기고, 긴 줄은 나눠 보여 줘요.")

OX = open(os.path.join(HERE, "out", "oxlint.txt")).read()
oxh = [l for l in OX.split("\n") if "rules-of-hooks" in l][0]
o = [sec("h3")] + head(P[5], "그래서 훅 규칙은 두 줄이에요")
for k, (t, s) in enumerate((("컴포넌트 맨 위에서, 늘 같은 순서로 불러요", "if, for, 함수 안, return 뒤에 두지 않아요"), ("컴포넌트나 use로 시작하는 함수 안에서만 불러요", "평범한 함수나 이벤트 함수 안에서는 부르지 않아요"))):
    y = 250 + k * 200
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};border-left:10px solid {STC};padding:28px 36px;display:flex;flex-direction:column;gap:14px">'
             + p(f"font-size:38px;font-weight:700;color:{INK}", f"{k + 1}. {t}") + p(f"font-size:26px;color:{SUB}", s) + '</div>')
m = re.match(r"(\S+): error (\S+): (.*?) help: (.*)", oxh)
OXL = [m.group(1) + "  " + m.group(2)] + textwrap.wrap(m.group(3), 118) + textwrap.wrap("help: " + m.group(4), 118)
_, ct = term(96, 680, 1728, OXL, 22, rise(3), "oxlint 결과 (긴 줄은 나눠 보여 줘요)", hl={0: "#F48771", **{i: "#9CDCFE" for i in range(len(OXL)) if i >= 1 + len(textwrap.wrap(m.group(3), 118))}})
o.append(ct)
o.append(tag(96, 650, "린터가 이 규칙을 미리 잡아 줘요", GRAY, 3, 24, lead=False))
W("h3", o, "앞 장의 이유로 훅 규칙은 두 줄이에요. 첫째, 훅은 컴포넌트 맨 위에서 늘 같은 순서로 불러요. if나 for 안, return 뒤에 두면 렌더마다 순서가 달라질 수 있어요. 메모가 필요할 때만 쓰고 싶으면 useState는 늘 부르고 화면에 보일지만 if로 정해요. 둘째, 훅은 컴포넌트나 use로 시작하는 함수 안에서만 불러요. 그래야 React가 어느 컴포넌트의 칸인지 알아요. React 2강에서 고른 oxlint에 React 규칙을 켜면 이 실수를 저장하기 전에 잡아 줘요. 아래가 앞 장의 코드를 검사한 실제 출력이에요." + " oxlint 출력은 tools/demo의 코드에 npx oxlint --react-plugin을 실제로 실행한 결과이고, 긴 줄은 끝을 줄였어요.")

# =====================================================================================================================
# 7. effect
# =====================================================================================================================
oxe = [l for l in OX.split("\n") if "set-state-in-effect" in l][0]
o = [sec("e1")] + head(P[6], "effect는 렌더 결과를 React 바깥에 맞춰 놓는 일이에요")
o.append(f'<div{fade(1)} style="position:absolute;left:96px;top:250px;width:760px;height:520px;box-sizing:border-box;border-radius:20px;background:#EEF2FA;border:3px solid {RND};padding:28px"></div>')
o.append(p(f"position:absolute;left:130px;top:274px;font-size:30px;font-weight:700;color:{RND}", "React 안", fade(1)))
o.append(node(150, 360, 200, 100, "state", STC, None, 1, fs=30))
o.append(arrow(360, 410, 420, 410, GRAY, 1, 4, 14))
o.append(node(430, 360, 180, 100, "렌더", RND, None, 1, fs=30, mono=False))
o.append(arrow(620, 410, 660, 410, GRAY, 1, 4, 14))
o.append(node(670, 360, 160, 100, "DOM", CMT, None, 1, fs=30))
o.append(p(f"position:absolute;left:130px;top:520px;width:700px;font-size:25px;line-height:1.5;color:{SUB}", "화면에 보이는 것은 JSX로 적으면<br>React가 알아서 맞춰요", fade(1)))
o.append(f'<div{fade(2)} style="position:absolute;left:1124px;top:250px;width:700px;height:520px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:3px dashed {GRAY};padding:28px"></div>')
o.append(p(f"position:absolute;left:1158px;top:274px;font-size:30px;font-weight:700;color:{GRAY}", "React 바깥", fade(2)))
for k, t in enumerate(("탭 제목 document.title", "타이머 setInterval", "서버 fetch", "localStorage")):
    o.append(p(f"position:absolute;left:1158px;top:{350 + k * 96}px;width:620px;padding:14px 22px;border-radius:12px;background:#F6F5F1;font-size:27px;color:{INK}", e(t), fade(2)))
o.append(arrow(870, 510, 1110, 510, FX, 3, 7, 22))
o.append(label(990, 470, "effect", FX, 3, 30))
o.append(p(f"position:absolute;left:96px;top:820px;font-size:24px;font-weight:700;color:{GRAY}", "oxlint의 React 규칙 설명에도 같은 말이 있어요", fade(4)))
o.append(p(f"position:absolute;left:96px;top:862px;width:1728px;font-family:{MONO};font-size:25px;color:{FX}", '"Effects should synchronize React with external systems."', fade(4)))
o.append(p(f"position:absolute;left:96px;top:906px;font-size:25px;color:{SUB}", "effect는 React를 바깥 시스템과 맞추는 데 써요", fade(4)))
W("e1", o, "effect가 무엇인지 원리로 봐요. 화면에 보이는 것은 JSX로 적으면 React가 렌더와 커밋으로 알아서 맞춰요. 그런데 탭 제목, 타이머, 서버, localStorage는 React가 그리는 화면 바깥이에요. JSX로 적을 수가 없어요. effect는 렌더 결과에 맞춰 이 바깥을 맞춰 놓는 자리예요. 지금 count가 3이면 탭 제목도 3잔이어야 한다, 이렇게요. React 2강에서 고른 oxlint의 React 규칙 설명에도 effect는 React를 바깥 시스템과 맞추는 데 쓴다고 적혀 있어요. 그래서 effect는 바깥과 맞출 일이 있을 때만 써요." + " 영어 문장은 oxlint 1.97.0이 set-state-in-effect 규칙 설명으로 실제로 출력한 글이에요.")

E1 = RES["effect"]["steps"][1]
o = [sec("e2")] + head(P[6], "effect는 커밋 다음에 돌아요. 대괄호 값이 바뀌면 정리부터 해요")
hc, cc = code(96, 280, 820, '''function Effect() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  useEffect(() => {
    console.log("effect", count);
    document.title = `${count}잔`;
    return () => console.log("정리", count);
  }, [count]);
  …
}''', 23, title="0잔에서 버튼을 한 번 눌러요")
o.append(cc)
hcon, con = console2(990, 236, 834, logs("effect", 1), 26, 66, rise(1))
o.append(con)
TY = 236 + hcon + 110
AX, AW = 990, 834
TLN = [("렌더 1", RND, "count 1로 실행"), ("커밋", CMT, "버튼 글자 1잔"), ("정리 0", FX, "지난 effect 정리"), ("effect 1", FX, "탭 제목 1잔")]
for k in range(3):
    o.append(arrow(AX + k * 212 + 200, TY + 50, AX + (k + 1) * 212 - 2, TY + 50, GRAY, 3 + k, 3, 8))
for k, (t, c, s) in enumerate(TLN):
    x = AX + k * 212
    o.append(node(x, TY, 198, 100, t, c, None, 2 + k, fs=26, mono=False))
    o.append(p(f"position:absolute;left:{x}px;top:{TY + 114}px;width:198px;text-align:center;font-size:21px;line-height:1.35;color:{SUB}", s, fade(2 + k)))
# painting comes some time after the commit, before or after the effect: a dashed band, no arrow
o.append(p(f"position:absolute;left:{AX + 2 * 212}px;top:{TY + 164}px;width:410px;box-sizing:border-box;padding:12px 0;text-align:center;border-radius:12px;border:3px dashed {GRAY};background:#FFFFFF;font-size:23px;font-weight:700;color:{GRAY}", "그리기는 이 앞이나 뒤에 와요", fade(6)))
o.append(tag(990, TY + 262, "정리는 지난 렌더의 사진(0)을 들고 있어요", FX, 7, 26, lead=False))
W("e2", o, "effect가 언제 도는지 시간 순서로 봐요. 버튼을 한 번 누르면 Console에 렌더 1, 정리 0, effect 1 순서로 찍혔어요. 먼저 count가 1인 렌더가 돌고, React가 커밋해서 버튼 글자를 1잔으로 고쳐요. 그다음 대괄호 안의 count가 바뀌었으니 effect를 다시 돌려야 해요. 그 전에 지난 effect가 돌려준 정리 함수를 먼저 불러요. 정리 함수는 지난 렌더의 사진을 들고 있어서 0을 찍어요. 마지막으로 새 effect가 count 1로 돌아 탭 제목을 1잔으로 맞춰요. 브라우저가 화면을 칠하는 때는 점선으로 그렸어요. 커밋 다음인 것만 정해져 있고, effect보다 앞일 때도 뒤일 때도 있어요. 작은 예제를 개발 서버에 띄워 Chromium에서 재 보니, 버튼을 누른 20번은 모두 effect가 먼저였고, 페이지를 처음 연 20번 가운데 18번은 그리기가 먼저였어요. effect에서 0.3초 걸리는 계산을 했더니 화면도 0.3초 늦게 바뀌었어요." + REAL)

ES = RES["effect&strict=1"]["steps"][0]
o = [sec("e3")] + head(P[6], "개발 중 StrictMode는 처음에 effect를 한 번 정리하고 다시 돌려 봐요")
hcon, con = console2(96, 280, 860, logs("effect&strict=1", 0), 26, 66, rise(1))
o.append(p(f"position:absolute;left:96px;top:236px;font-size:24px;font-weight:700;color:{GRAY}", "StrictMode를 켜고 처음 열었을 때", fade(1)))
o.append(con)
o.append(box(2, 96 + 4, 280 + 48 + 66 + 2, 852, 66 * 3 - 4, FX, 4, 8))
o.append(tag(96, 280 + hcon + 50, "effect, 정리, effect: 맞춰 놓고, 걷고, 다시 맞춰요", FX, 2, 26, lead=False))
_, tb = table(1040, 280, [250, 534], [["", "StrictMode가 하는 일"], ["렌더", "한 번 더 불러서 결과가 같은지 봐요"], ["effect", "정리했다가 다시 돌려서<br>정리 함수가 제대로인지 봐요"], ["배포", "npm run build 결과에서는<br>한 번씩만 돌아요"]], 25, 118, rise(3))
o.append(tb)
o.append(caption(860, "정리를 빠뜨린 effect는 여기서 두 번 쌓인 모습으로 드러나요. React 9강의 타이머가 그랬어요", 4, color=INK, size=28))
W("e3", o, "개발 서버의 main.tsx는 App을 StrictMode로 감싸요. StrictMode를 켜고 처음 열면 렌더 0이 두 번, 그리고 effect 0, 정리 0, effect 0이 찍혀요. 렌더를 한 번 더 부르는 건 렌더가 순수한지, 같은 입력에 같은 결과가 나오는지 보려는 거예요. effect를 맞춰 놓고 걷었다가 다시 맞추는 건 정리 함수가 제대로 되어 있는지 보려는 거예요. 정리를 잘 해 두면 화면은 한 번 돈 것과 똑같아요. React 9강에서 정리하지 않은 타이머가 1초에 2씩 오른 것이 이 검사에 걸린 모습이에요. 배포용으로 빌드하면 이 검사는 빠지고 한 번씩만 돌아요." + " 이 장만 StrictMode를 켜고 찍었어요. Console 줄은 실제 Chromium이 보낸 그대로예요.")

o = [sec("e4")] + head(P[6], "바깥과 맞출 일이 아니면 effect 대신 렌더나 이벤트 함수에서 해요")
_, tb = table(96, 240, [560, 440, 728], [["하고 싶은 일", "어디서", "예"],
                                        ["state로 다른 값 계산", f'<span style="color:{RND}">렌더 중에 계산</span>', f'<span style="font-family:{MONO};font-size:23px">const shown = menus.filter(…)</span>'],
                                        ["누른 순간 할 일", f'<span style="color:{STC}">이벤트 함수</span>', f'<span style="font-family:{MONO};font-size:23px">onClick={{() =&gt; setCart(…)}}</span>'],
                                        ["화면 밖을 렌더에 맞추기", f'<span style="color:{FX}">effect</span>', f'<span style="font-family:{MONO};font-size:23px">document.title = …</span>'],
                                        ["처음 한 번 서버에서 받기", f'<span style="color:{FX}">effect</span>', f'<span style="font-family:{MONO};font-size:23px">useEffect(() =&gt; {{ load… }}, [])</span>']], 26, 118, STAGGER(1, 140))
o.append(tb)
o.append(caption(880, "React 11강에서 shown을 state에 담지 않고 렌더 중에 계산한 것도 같은 까닭이에요", 2, color=INK, size=28))
W("e4", o, "effect를 어디에 쓰고 어디에 쓰지 않을지 표로 정리했어요. state로 다른 값을 계산하는 일은 렌더 중에 그냥 계산해요. React 11강에서 걸러 낸 목록 shown을 state에 담지 않고 렌더 중에 filter로 만든 게 그 예예요. effect로 계산해서 set을 부르면 렌더가 한 번 더 돌고, 한 박자 늦은 값이 보여요. 버튼을 누른 순간 할 일은 이벤트 함수에서 해요. effect는 탭 제목처럼 화면 밖을 렌더에 맞추거나, 처음 열 때 서버에서 데이터를 받는 일에 써요.")

# =====================================================================================================================
# 8. errors
# =====================================================================================================================
TM = logs("toomany", 0)
oxr = [l for l in OX.split("\n") if "set-state-in-render" in l][0]
o = [sec("p1")] + head(P[7], "렌더 중에 set을 부르면 렌더가 렌더를 불러요")
hc, cc = code(96, 290, 820, '''function TooMany() {
  const [count, setCount] = useState(0);
  setCount(count + 1);
  return <p>{count}잔</p>;
}''', 25)
o.append(cc)
o.append(box(1, 96 + 30, ly(290, 2, 25) - 3, tw("  setCount(count + 1);", 25) + 20, 25 * LH + 6, RED, 4, 8))
o.append(node(1000, 300, 220, 100, "렌더", RND, None, 2, fs=32, mono=False))
o.append(node(1460, 300, 220, 100, "set", STC, None, 2, fs=32))
o.append(arrow(1230, 330, 1450, 330, GRAY, 2, 5, 16))
o.append(arrow(1450, 380, 1230, 380, GRAY, 2, 5, 16))
o.append(p(f"position:absolute;left:1000px;top:420px;width:680px;text-align:center;font-size:24px;color:{SUB}", "렌더가 set을 부르고, set이 다음 렌더를 부탁해요", fade(2)))
hcon, con = console2(96, 620, 1728, TM, 24, 66, rise(3))
o.append(con)
o.append(p(f"position:absolute;left:96px;top:{620 + hcon + 26}px;width:1728px;font-size:26px;color:{INK}", "고치기: set은 이벤트 함수나 effect 안에서 불러요. 계산할 값이면 set 없이 렌더 중에 계산해요", fade(4)))
W("p1", o, "3파트에서 렌더 중에는 set을 부르지 않는다고 했어요. 실제로 부르면 이렇게 돼요. 렌더가 setCount를 부르면 다음 렌더가 예약되고, 그 렌더가 또 setCount를 불러요. React는 이런 끝없는 반복을 막으려고 렌더 횟수에 한도를 두고, 넘으면 Too many re-renders 오류로 멈춰요. React 10강에서 onAdd에 괄호를 붙여 handleAdd()를 넘겼을 때 난 오류와 같은 원리예요. 그 함수가 그리는 동안 불려서 set을 불렀어요. set은 이벤트 함수나 effect 안에서 불러요." + REAL)

PU = RES["push"]["steps"]
o = [sec("p2")] + head(P[7], "push로 고친 배열은 같은 배열이라, React가 바뀌지 않았다고 봐요")
hc, cc = code(96, 280, 820, '''function addPush() {
  cart.push("라떼");
  setCart(cart);
}

function addNew() {
  setCart([...cart, "라떼"]);
}''', 24)
o.append(cc)
# memory picture
o.append(p(f"position:absolute;left:1000px;top:240px;font-size:26px;font-weight:700;color:{GRAY}", "push: 같은 상자에 넣고 같은 상자를 다시 줘요", fade(1)))
o.append(node(1000, 290, 300, 100, "cart (상자 A)", STC, None, 1, fs=26, mono=False))
o.append(arrow(1310, 340, 1430, 340, GRAY, 1, 4, 14))
o.append(node(1440, 290, 384, 100, "setCart(상자 A)", STC, None, 1, fs=26))
o.append(p(f"position:absolute;left:1000px;top:410px;font-size:24px;color:{RED};font-weight:700", "같은 상자네? 렌더하지 않아요", fade(1)))
o.append(p(f"position:absolute;left:1000px;top:500px;font-size:26px;font-weight:700;color:{GRAY}", "새 배열: 새 상자를 만들어 줘요", fade(2)))
o.append(node(1000, 550, 300, 100, "cart (상자 A)", GRAY, None, 2, fs=26, mono=False))
o.append(arrow(1310, 600, 1430, 600, GRAY, 2, 4, 14))
o.append(node(1440, 550, 384, 100, "setCart(상자 B)", STC, None, 2, fs=26))
o.append(p(f"position:absolute;left:1000px;top:670px;font-size:24px;color:{GR};font-weight:700", "다른 상자예요. 렌더해요", fade(2)))
hpu, cpu = console2(96, 690, 820, [["info", "(push로 담기: 아무것도 안 찍힘)", "", 1]] + logs("push", 2), 24, 62, rise(3))
o.append(cpu)
o.append(p(f"position:absolute;left:96px;top:646px;font-size:24px;font-weight:700;color:{GRAY}", "push로 담기, 새 배열로 담기 순서로 누름", fade(3)))
o.append(tag(96, 690 + hpu + 30, "새 배열로 담자 2가 찍혀요. push가 몰래 넣은 라떼가 이제야 보여요", RED, 4, 25, lead=False))
o.append(p(f"position:absolute;left:1000px;top:780px;width:824px;font-size:25px;line-height:1.5;color:{SUB}", "React는 Object.is로 지난 값과 같은지 견줘요. <br>배열과 객체는 안의 내용이 아니라<br>같은 상자인지를 봐요.", fade(5)))
W("p2", o, "React 9강에서 push로 고친 배열은 화면이 그대로라고 배웠어요. 까닭은 set 함수가 하는 비교에 있어요. React는 새 값이 지난 값과 같으면 렌더를 건너뛰어요. 이때 Object.is로 견주는데, 배열과 객체는 안의 내용이 아니라 같은 상자인지를 봐요. push는 같은 상자 A에 라떼를 넣고 같은 상자 A를 다시 넘겨서, React는 바뀐 게 없다고 판단해요. 실제로 push로 담기를 누르면 렌더가 찍히지 않았어요. 그다음 새 배열로 담기를 누르면 새 상자 B라서 렌더가 돌고, 2잔이 찍혔어요. push가 몰래 넣은 라떼가 그제야 화면에 보인 거예요." + REAL)

LP = RES["loop"]["steps"][0]
lp_rows = logs("loop", 0)
o = [sec("p3")] + head(P[7], "대괄호 없는 effect에서 set을 부르면 렌더와 effect가 끝없이 돌아요")
hc, cc = code(96, 280, 820, '''useEffect(() => {
  setCount(count + 1);
});''', 26)
o.append(cc)
o.append(box(1, 96 + 30 + tw("});", 26) + 4, ly(280, 2, 26) - 2, 36, 26 * LH + 4, RED, 4, 6))
o.append(tag(96 + 40 + tw("});", 26) + 40, ly(280, 2, 26) + 20, "대괄호가 없어요: 렌더할 때마다 effect", RED, 1, 26))
CY_ = [("렌더", RND), ("커밋", CMT), ("effect", FX), ("set", STC)]
for k, (t, c) in enumerate(CY_):
    x = 1000 + k * 210
    o.append(node(x, 300, 180, 90, t, c, None, 2, fs=28, mono=t == "set"))
    if k:
        o.append(arrow(x - 26, 345, x - 4, 345, GRAY, 2, 4, 12))
o.append(f'<svg{WIPE(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M1720,395 L1720,440 L1090,440 L1090,400" stroke="{STC}" stroke-width="4" fill="none" stroke-dasharray="10 8"/><path d="M1078,414 L1090,396 L1102,414" stroke="{STC}" stroke-width="4" fill="none"/></svg>')
hcon, con = console2(96, 560, 1728, [[r[0], r[1].split(" but useEffect")[0] + " …", r[2], 1] for r in lp_rows[:1]], 22, 64, rise(3))
o.append(con)
o.append(p(f"position:absolute;left:96px;top:516px;font-size:24px;font-weight:700;color:{GRAY}", f"Console: 1.5초 동안 같은 오류가 {LP.get('logs_total', len(LP['logs'])) - 3}번 넘게 찍혀요", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{560 + hcon + 40}px;width:1728px;font-size:27px;color:{INK}", "고치기: 오류를 찍을 뿐 멈추지 않아요. 대괄호에 언제 다시 돌지 적고 새로고침해요", fade(4)))
W("p3", o, "effect는 대괄호가 없으면 렌더할 때마다 돌아요. 그 effect 안에서 set을 부르면 다음 렌더가 오고, 렌더가 끝나면 effect가 또 돌고, 또 set을 불러요. 렌더, 커밋, effect, set이 끝없이 이어지는 거예요. React는 Maximum update depth exceeded 오류를 찍지만, 28쪽과 달리 멈추지는 않아요. 그대로 두면 계속 돌아서 탭이 느려져요. 실제로 열어 두었더니 1.5초 동안 같은 오류가 천 번 넘게 찍혔어요. 대괄호에 언제 다시 돌지 적고 페이지를 새로 고쳐요. 그 전에 이 값이 정말 effect로 맞출 일인지, 렌더 중에 계산하면 되는 값인지 먼저 봐요." + REAL)

# =====================================================================================================================
# 9. real situations
# =====================================================================================================================
o = [sec("x1 오류 메시지는 앞부분만 옮기고 뒤는 …로 줄였어요.")] + head(P[8], "React 14강의 메뉴 불러오기를 렌더와 effect의 시간표로 읽어요")
AX, AY, AW = 96, 560, 1728
o.append(f'<div{fade(1)} style="position:absolute;left:{AX}px;top:{AY}px;width:{AW}px;height:4px;background:{INK}"></div>')
EV = [("렌더 1", RND, "loading: true<br>menus: []"), ("커밋", CMT, "'불러오는 중'"), ("effect", FX, "fetch 시작"), ("서버 답", GRAY, "응답이 도착"),
      ("set 둘", STC, "setMenus(data)<br>setLoading(false)"), ("렌더 2", RND, "loading: false<br>menus: 4개"), ("커밋", CMT, "메뉴 카드 4장")]
for k, (t, c, s) in enumerate(EV):
    x = AX + k * 248
    o.append(node(x, AY - 190, 220, 110, t, c, None, 1 + k, fs=28, mono=t.startswith("set")))
    o.append(edge(x + 110, AY - 80, x + 110, AY, c, 1 + k))
    o.append(p(f"position:absolute;left:{x}px;top:{AY + 30}px;width:220px;text-align:center;font-family:{MONO};font-size:21px;line-height:1.45;color:{SUB}", s, fade(1 + k)))
o.append(f'<div{fade(5)} style="position:absolute;left:{AX + 4 * 248 - 10}px;top:{AY - 214}px;width:{248 + 220 + 20}px;height:150px;border:3px dashed {STC};border-radius:16px"></div>')
o.append(p(f"position:absolute;left:{AX + 4 * 248}px;top:{AY - 260}px;font-size:24px;font-weight:700;color:{STC}", "batching: set 둘에 렌더 한 번", fade(5)))
o.append(p(f"position:absolute;left:96px;top:250px;width:900px;font-size:26px;line-height:1.5;color:{SUB}", "첫 렌더는 데이터 없이 돌아요. 그래서 loading이 처음부터 true여야 해요.", fade(1)))
o.append(caption(820, "fetch는 커밋 다음 effect에서 시작해요. 그래서 첫 렌더에는 늘 데이터가 없어요", 8, color=FX))
o.append(note(96, 890, 1728, "await 없이 부른 async 함수의 오류를 밖의 try가 왜 못 잡는지는 번외 「JavaScript 런타임과 비동기의 원리」에서 다뤄요.", GRAY, 24, fade(8)))
W("x1", o, "React 14강에서 만든 메뉴 불러오기를 오늘의 그림으로 다시 읽어요. 첫 렌더는 데이터 없이 돌아요. loading은 true, menus는 빈 배열이에요. 커밋으로 화면의 HTML에 불러오는 중 글자가 들어가고, 그다음 effect가 돌아 fetch를 시작해요. 서버가 답하면 setMenus와 setLoading을 부르는데, batching 덕분에 렌더는 한 번만 돌아요. 렌더 2에서 loading은 false, menus는 4개라서 메뉴 카드가 그려져요. fetch는 첫 렌더와 커밋이 끝난 다음에야 시작하니 첫 렌더에는 늘 데이터가 없어요. 그래서 loading을 처음부터 true로 시작했어요. await 없이 부른 async 함수의 오류를 밖의 try가 못 잡은 까닭은 번외 「JavaScript 런타임과 비동기의 원리」에서 다뤄요.")

o = [sec("x2")] + head(P[8], "검색창에 '라' 한 글자를 치면 React 안에서 일어나는 일")
STEPS = [("① 계기", STC, "onChange에서 setKeyword(\"라\")"), ("② 렌더", RND, "MenuList를 다시 불러 filter로 shown 계산. 그 아래 MenuCard도 다시 불러요"),
         ("③ 재조정", CMP, "key로 카드끼리 짝: 라떼는 그대로, 나머지는 빠짐"), ("④ 커밋", CMT, "빠진 카드 DOM만 떼어 내요. 남은 카드와 입력칸은 손대지 않아요"),
         ("⑤ effect", FX, "[keyword]가 바뀌었으니 탭 제목을 '라 찾는 중 - 우리 카페'로")]
for k, (t, c, s) in enumerate(STEPS):
    y = 230 + k * 138
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:116px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};border-left:10px solid {c};display:flex;align-items:center;gap:36px;padding:0 34px">'
             + p(f"width:200px;flex:none;font-size:32px;font-weight:900;color:{c}", t) + p(f"font-size:28px;color:{INK}", e(s)) + '</div>')
o.append(caption(940, "입력칸 글자가 유지되는 건, 입력칸이 같은 자리에 같은 종류로 남아 있어서예요", 6, color=INK, size=28))
W("x2", o, "React 11강의 검색창에 라를 한 글자 쳤을 때 React 안에서 일어나는 일을 오늘 배운 순서로 따라가요. 재조정은 커밋할 곳을 찾는 일인데, 여기서는 칸을 따로 뒀어요. 라가 완성돼 들어왔다고 볼게요. 한글을 직접 치면 ㄹ에서 한 번 더 돌아요. 그때 카드가 모두 빠졌다가 라에서 라떼가 다시 만들어져요. onChange가 setKeyword를 불러 다음 렌더를 부탁해요. React는 MenuList를 다시 불러 filter로 shown을 새로 계산하고 새 엘리먼트 나무를 받아요. 바뀐 state를 가진 컴포넌트와 그 아래 자식들을 다시 부르니까 남은 MenuCard도 함께 불려요. 다시 불러도 결과가 같으면 DOM은 그대로예요. 재조정에서 key로 카드끼리 짝을 지어서, 이름에 라가 든 카드는 그대로 두고 나머지는 빠졌다고 판단해요. 커밋은 빠진 카드의 DOM만 떼어 내요. 남은 카드와 검색창은 손대지 않아서 친 글자와 커서가 그대로예요. 마지막으로 대괄호의 keyword가 바뀌었으니 effect가 탭 제목을 맞춰요. 이 장은 오늘의 원리로 React 11강의 앱을 풀어 쓴 설명이고, 탭 제목 effect는 9강의 예를 붙였다고 보면 돼요.")

o = [sec("recap")] + head("정리", "막혔을 때 떠올릴 그림")
RC_ = [("화면이 안 바뀌어요", "set을 불렀나요? 새 배열, 새 객체를 넘겼나요?", "5 · 8파트"),
       ("값이 한 박자 늦어요", "그 렌더의 사진을 보고 있어요. 함수로 넘기거나 다음 렌더에서 읽어요", "5파트"),
       ("입력칸 글자가 사라지거나 옮겨 가요", "같은 자리에 다른 종류가 왔나요? key가 index인가요?", "4파트"),
       ("훅 순서 오류가 나요", "훅을 if, for, return 뒤에 두지 않았나요?", "6파트"),
       ("effect가 두 번 돌아요", "개발 중 StrictMode예요. 정리 함수를 확인해요", "7파트"),
       ("렌더가 끝없이 돌아요", "렌더 중 set, 대괄호 없는 effect의 set을 찾아요", "8파트")]
for k, (a_, b_, c_) in enumerate(RC_):
    y = 210 + k * 112
    o.append(f'<div{rise(1)}{DELAY(k * 60)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:104px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
             + p(f"width:560px;flex:none;font-size:31px;font-weight:700;color:{INK}", e(a_))
             + p(f"flex:1;font-size:27px;color:{SUB}", e(b_))
             + p(f"width:150px;flex:none;text-align:right;font-size:25px;font-weight:700;color:{RND}", e(c_)) + '</div>')
o.append(caption(910, "다음: 번외 「JavaScript 런타임과 비동기의 원리」에서 코드가 실행되는 순서와 async를 봐요", 2, color=RND, size=28))
W("recap", o, "막혔을 때 떠올릴 그림을 한 장에 모았어요. 화면이 안 바뀌면 set을 불렀는지, 새 배열이나 새 객체를 넘겼는지 봐요. 값이 한 박자 늦으면 그 렌더의 사진을 보고 있다는 걸 떠올려요. 입력칸 글자가 사라지거나 옮겨 가면 같은 자리에 다른 종류가 왔는지, key가 index인지 봐요. 훅 순서 오류는 훅을 조건이나 반복 안에 두었기 때문이에요. effect가 두 번 도는 건 개발 중 StrictMode의 검사예요. 렌더가 끝없이 돌면 렌더 중의 set이나 대괄호 없는 effect의 set을 찾아요. 다음 번외에서는 자바스크립트가 코드를 실행하는 순서와 async의 원리를 봐요.")

# ---------- order and toc ----------
want = ["cover", "toc", "w1", "w2", "b1", "b2", "r1", "r2", "r3", "r4", "c1", "c2", "c3", "c4", "c5", "s1", "s2", "s3", "s4", "s5",
        "h1", "h2", "h3", "e1", "e2", "e3", "e4", "p1", "p2", "p3", "x1", "x2", "recap"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
PARTS = [("Lightbulb", OR, "왜 알아야 하나", "w1", "w2"), ("Globe", INK, "큰 그림: 계기, 렌더, 커밋", "b1", "b2"), ("Play", RND, "렌더: 화면 설명서 만들기", "r1", "r4"),
         ("Search", CMP, "재조정과 key", "c1", "c5"), ("Archive", STC, "state는 스냅샷", "s1", "s5"), ("Key", PUR, "훅은 순서로 기억해요", "h1", "h3"),
         ("Clock", FX, "effect: 바깥과 맞추기", "e1", "e4"), ("Warning", RED, "오류와 함정", "p1", "p3"), ("Star", GR, "실제 상황", "x1", "x2")]
for (ic, c, h, a_, b_) in PARTS:
    SECTIONS[a_] = {"description": h, "start": a_}
SECTIONS["recap"] = {"description": "정리", "start": "recap"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 5) * 884, 210 + (i % 5) * 136
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:118px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:980px;top:{210 + 4 * 136 + 40}px;font-size:28px;color:{SUB}">{page.get("recap", 0)}쪽은 막혔을 때 떠올릴 그림이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 오늘 풀 수수께끼를 모으고, 2파트에서 계기, 렌더, 커밋, effect의 큰 그림을 그려요. 3파트는 렌더가 화면 설명서를 만드는 일이라는 것, 4파트는 지난 설명서와 견주는 재조정과 key예요. 5파트는 state가 렌더마다 찍힌 사진이라는 것과 batching, 6파트는 훅이 순서에 기대는 이유, 7파트는 effect가 바깥과 맞추는 일이라는 것이에요. 8파트에서 자주 나는 함정 셋, 9파트에서 React 14강과 11강의 앱을 오늘의 그림으로 다시 읽어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T12:00:00Z"}, "lists": "js", "title": "React는 내부에서 무엇을 하는가", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
