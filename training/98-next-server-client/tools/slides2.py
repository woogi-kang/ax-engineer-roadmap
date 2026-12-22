# Slides of deck 98, part 4 to the cheatsheet, then toc and deck.json. Run through gen.py after slides.py.

# =====================================================================================================================
# Part 4: where to draw the line
# =====================================================================================================================
o = [sec("b1")] + head(P4, "그럼 페이지 맨 위에 붙이면 될까요? 4강의 await가 걸려요")
e8 = ed("pageclient", "app/menu/page.tsx", a=0, b=8, left=96, top=196, w=860, fs=25)
o.append(e8.html())
o.append(e8.tint(1, 0, 1, CLI, 0.35))
o.append(tag(e8.end(0) + 30, e8.cy(0), "페이지 전체를 클라이언트로", CLI, 1, 26))
i_a = e8.find("async")
o.append(e8.boxw(2, i_a, "async", ERR))
o.append(e8.boxw(2, e8.find("await"), "await getMenus()", ERR))
OW8 = 1728
h8, img8 = ov(96, 640, OW8, "pageclientov", attrs=rise(3), h_max=300)
o.append(img8)
o.append(ovbox(3, "pageclientov", 96, 640, OW8, (44, 188, 1835, 280), ERR))
o.append(tline(1000, 220, "async 컴포넌트는 서버 컴포넌트만 될 수 있어요", ERR, 3, 28, w=824))
o.append(f'<div{rise(4)} style="position:absolute;left:1000px;top:330px;width:824px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;line-height:1.5;color:{INK}", "페이지를 통째로 보내면 서버에서 하던 일(데이터 기다리기, 파일 읽기)까지 잃어요. "
             + hl("버튼만 떼어 내요", CLI)) + '</div>')
W("b1", o, "버튼 하나 때문에 MenuCard를 클라이언트로 만들었어요. 그럼 아예 페이지 맨 위에 use client를 붙이면 편하지 않을까요? 4강에서 메뉴 페이지는 async 함수였고 await getMenus()로 메뉴를 기다렸어요. 여기에 use client를 붙이면 Console Error가 나요. MenuPage는 async 클라이언트 컴포넌트인데, 지금은 서버 컴포넌트만 async일 수 있다는 내용이에요. 원래 서버용으로 쓴 파일에 실수로 use client를 붙였을 때 자주 난다고까지 적혀 있어요. 페이지를 통째로 보내면 서버에서 하던 일을 잃어요. 그래서 경계는 가능한 한 아래, 버튼에 그어요." + PRET + OVL)

# b2: the tree
o = [sec("b2")] + head(P4, "눌리는 부분만 떼어 내 QtyButton으로 만들어요")
NODES = [("layout.tsx", 860, 200, SRV, 1), ("menu/page.tsx", 860, 340, SRV, 1), ("Notice", 380, 500, SRV, 2),
         ("MenuCard × 4", 1140, 500, SRV, 2), ("QtyButton", 1140, 680, CLI, 3)]
for nm, x, y, c, od in NODES:
    o.append(nbox(x, y, 400, 96, nm, c, None, od, fs=28, dash=(c == CLI)))
for (x1, y1, x2, y2, od) in [(1060, 296, 1060, 336, 1), (1000, 436, 640, 496, 2), (1120, 436, 1300, 496, 2), (1340, 596, 1340, 676, 3)]:
    o.append(arrow(x1, y1, x2, y2, GRAY, od, 4, 14))
o.append(label(1660, 548, "카드 모양, 이름, 가격", SRV, 2, 24, mono=False))
o.append(label(1660, 728, "− 잔 수 +, 합계", CLI, 3, 24, mono=False))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:820px;width:1728px;height:100px;display:flex;flex-direction:row;align-items:center;gap:60px">'
         + p(f"font-size:30px;font-weight:700;color:{SRV}", "■ 서버 컴포넌트: 4개 파일")
         + p(f"font-size:30px;font-weight:700;color:{CLI}", "■ 클라이언트 컴포넌트: QtyButton 하나") + '</div>')
W("b2", o, "페이지를 컴포넌트 나무로 그려 봐요. layout과 메뉴 페이지가 맨 위에 있고, 그 아래에 공지 Notice와 카드 MenuCard 네 장이 있어요. 카드에서 브라우저가 필요한 건 빼기, 잔 수, 더하기, 합계뿐이에요. 이 부분만 떼어 QtyButton이라는 컴포넌트로 만들고 여기에만 use client를 붙여요. 카드 모양과 이름, 가격은 그대로 서버 컴포넌트로 둬요. React 6강에서 컴포넌트를 나눴던 것처럼, 이번에는 어디에서 실행될지를 기준으로 나눠요.")

# b3: the split code
o = [sec("b3")] + head(P4, "MenuCard는 그대로 서버에, QtyButton만 \"use client\"")
eq = ed("good", "components/QtyButton.tsx", a=0, b=17, left=96, top=196, w=780, fs=21)
o.append(eq.html())
o.append(eq.tint(1, 0, 1, CLI, 0.35))
o.append(eq.lsp(2, eq.find("price }")))
em = ed("good", "components/MenuCard.tsx", a=11, b=29, left=916, top=196, w=760, fs=20)
o.append(em.html().replace('<div style="position:absolute;left:916px', '<div' + rise(2) + ' style="position:absolute;left:916px', 1))
i_q = em.find("<QtyButton")
o.append(em.tint(3, i_q, 1, PROP, 0.35))
o.append(tag(em.end(i_q) + 20, em.cy(i_q), "price를 props로", PROP, 3, 22))
o.append(lspot_off(4))
bg = Browser(1716, 196, 108, "good2", h_css=300)
bg2 = Browser(96, 196 + eq.h + 24, 780, "good2", h_css=158, y0=218)
o.append(bg2.html().replace('<div style="position:absolute;left:96px', '<div' + fade(4) + ' style="position:absolute;left:96px', 1))
o.append(box(4, *bg2.rect(el("good2", "span", "9000원"), 6), CLI, 5, 10))
o.append(tline(916, 196 + em.h + 30, "MenuCard에는 \"use client\"가 없어요. 서버 컴포넌트가 클라이언트 컴포넌트를 품었어요", SRV, 4, 26, w=760))
W("b3", o, "왼쪽이 새로 만든 QtyButton.tsx예요. 맨 위에 use client가 있고, React 9강의 useState와 빼기, 더하기를 그대로 옮겼어요. 가격을 props로 받아 잔 수와 곱한 합계도 보여 줘요. 오른쪽 MenuCard에는 use client가 없어요. 수량 칸 자리에 QtyButton을 넣고 price를 React 7강처럼 props로 넘겨요. 서버 컴포넌트가 클라이언트 컴포넌트를 품는 모양이에요. 왼쪽 아래는 아메리카노를 두 잔 담은 실제 화면이고 합계 9000원이 나와요." + PRET + SHOT + CLIP)

# b4: what crosses the line: code of QtyButton only, props as data
o = [sec("b4")] + head(P4, "브라우저로 가는 건 QtyButton 코드와 price 값뿐이에요")
mods_a = [m for m in re.findall(r'\[project\]/([^\\"]+) \[app-client\]', SH["useclient0"]["source"]) if not m.startswith("node_modules")]
mods_b = [m for m in re.findall(r'\[project\]/([^\\"]+) \[app-client\]', SH["good0"]["source"]) if not m.startswith("node_modules")]
for k, (t_, mods, c, od) in enumerate([("MenuCard 전체에 \"use client\"", mods_a, GRAY, 1), ("QtyButton에만 \"use client\"", mods_b, CLI, 2)]):
    x = 96 + k * 600
    o.append(card(x, 196, 560, 300, p(f"font-size:26px;font-weight:900;color:{c}", e(t_))
                  + p(f"margin-top:6px;font-size:22px;color:{GRAY}", "브라우저가 받은 내 파일")
                  + "".join(p(f"margin-top:14px;font-family:{MONO};font-size:24px;font-weight:700;color:{CLI if ('MenuCard' in m or 'QtyButton' in m) else INK}", e(m)) for m in mods), rise(od), border=c))
src = SH["good0"]["source"]
k1 = src.index('{\\"price\\":4500}')
frag = src[k1 - 60:k1 + 18].replace('\\"', '"')
o.append(p(f"position:absolute;left:96px;top:560px;font-size:26px;font-weight:900;color:{PROP}", "서버가 보낸 화면 정보 속 QtyButton 자리 (소스 보기에서)", fade(3)))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:610px;width:1160px;box-sizing:border-box;padding:24px 28px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};font-family:{MONO};font-size:24px;line-height:1.5;color:{INK};white-space:pre;overflow:hidden">'
         + e("…" + frag + "…").replace(e('{"price":4500}'), f'<span style="background:{PROP}33;color:{PROP};font-weight:700;border-radius:4px;padding:0 4px">{e(chr(123) + chr(34) + "price" + chr(34) + ":4500" + chr(125))}</span>') + '</div>')
o.append(tline(96, 740, "props는 자바스크립트 7강의 JSON처럼 글자로 바꿀 수 있는 값으로 건너가요", PROP, 4, 28))
o.append(card(1300, 196, 524, None, p(f"font-size:26px;font-weight:900;color:{INK}", "props로 넘길 수 있는 값")
              + p(f"margin-top:14px;font-size:26px;line-height:1.6;color:{INK}", "숫자, 글자, true/false, null<br>배열, 객체(안에도 이 값들)")
              + p(f"margin-top:20px;font-size:26px;font-weight:900;color:{ERR}", "못 넘기는 값")
              + p(f"margin-top:10px;font-size:26px;line-height:1.6;color:{INK}", "함수 (다음 장)"), rise(4)))
W("b4", o, "경계를 옮기면 브라우저로 가는 양이 줄어요. MenuCard 전체에 use client를 붙였을 때는 소스 보기에 MenuCard.tsx가 브라우저로 왔어요. QtyButton에만 붙이면 QtyButton.tsx만 와요. MenuCard의 코드는 서버에 남아요. 서버가 보낸 화면 정보에서 QtyButton 자리를 찾으면 price 4500이 자바스크립트 7강의 JSON과 같은 모양으로 적혀 있어요. 서버에서 브라우저로 건너가는 props는 이렇게 글자로 바꿀 수 있는 값이어야 해요. 숫자, 글자, 참거짓, null, 배열과 객체는 되고 함수는 안 돼요. 4강의 error.tsx는 원래 use client 파일이라 양쪽 목록에 다 있어요." + CLIP)

# b5: a function prop from server to client fails
o = [sec("b5")] + head(P4, "React 10강처럼 함수를 props로 넘기면 서버에서 막혀요")
OWf = 1728
hf, imgf = ov(96, 196, OWf, "fnpropov", attrs=rise(3), h_max=370)
o.append(imgf)
o.append(ovbox(3, "fnpropov", 96, 196, OWf, (834, 238, 1272, 282), ERR))
EY = 196 + hf + 50
ef = ed("fnprop", "app/menu/page.tsx", a=3, b=8, left=96, top=EY, w=840, fs=22)
eg = ed("fnprop", "app/menu/page.tsx", a=17, b=22, left=984, top=EY, w=840, fs=22)
o.append(ef.html())
o.append(eg.html())
o.append(ef.lsp(1, ef.find("function handleAdd"), 3))
o.append(eg.lsp(2, eg.find("onAdd={handleAdd}")))
o.append(lspot_off(3))
o.append(tline(96, EY + max(ef.h, eg.h) + 36, "page.tsx(서버)가 \"use client\" MenuCard에 함수를 넘겼어요. 함수는 브라우저로 못 보내요. " + hl("React 10강의 함수 props는 클라이언트 컴포넌트끼리", CLI) + " 써요", INK, 4, 27, w=1728))
W("b5", o, "React 10강에서는 부모가 만든 함수를 props로 넘겨 자식에서 불렀어요. 같은 일을 서버 컴포넌트인 page.tsx에서 해 봐요. handleAdd를 만들고 use client가 붙은 MenuCard에 onAdd로 넘겨요. 그러면 다시 Event handlers cannot be passed to Client Component props가 나와요. 표시된 곳이 onAdd에 넘긴 handleAdd 함수예요. 함수는 서버에서 실행될 코드라서 글자로 바꿔 브라우저로 보낼 수 없어요. React 10강처럼 함수를 넘기는 일은 부모도 자식도 클라이언트 컴포넌트일 때 해요." + PRET + OVL)

# b6: a client Fold holds the server Notice through children
o = [sec("b6")] + head(P4, "React 7강의 children으로 넘기면 서버 컴포넌트를 품을 수 있어요")
eF = ed("fold", "components/Fold.tsx", a=0, b=21, left=96, top=196, w=780, fs=20)
ep = ed("fold", "app/menu/page.tsx", a=10, b=14, left=920, top=196, w=904, fs=24)
o.append(ep.html())
i_n = ep.find("<Notice")
o.append(ep.tint(1, i_n, 1, SRV, 0.35))
o.append(ep.tint(1, ep.find("<Fold>"), 1, CLI, 0.30))
o.append(ep.tint(1, ep.find("</Fold>"), 1, CLI, 0.30))
o.append(tag(ep.end(i_n) + 24, ep.cy(i_n), "서버 컴포넌트", SRV, 1, 24))
o.append(eF.html().replace(f'<div style="position:absolute;left:96px;top:{eF.top}px', '<div' + rise(2) + f' style="position:absolute;left:96px;top:{eF.top}px', 1))
o.append(eF.tint(2, 0, 1, CLI, 0.30))
i_c = eF.find("{open && children}")
o.append(eF.tint(3, i_c, 1, PROP, 0.40))
o.append(tag(eF.end(i_c) + 20, eF.cy(i_c), "받은 그대로 놓기만", PROP, 3, 22))
BY = ep.top + ep.h + 36
bf0 = Browser(920, BY, 430, "fold0", h_css=400)
bf1 = Browser(1394, BY, 430, "fold1", h_css=400)
o.append(bf0.html())
o.append(bf1.html().replace('<div style="position:absolute;left:1394px', '<div' + rise(4) + ' style="position:absolute;left:1394px', 1))
bt = el("fold0", "button", "공지 펼치기")
o.append(cursor(4, *bf0.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)))
o.append(cursor_off(5))
o.append(box(5, *bf1.rect(el("fold1", "p", "이번 주"), 6), SRV, 5, 10))
o.append(tline(920, BY + bf0.h + 22, "Notice는 서버에서 파일을 읽은 결과로 들어와요", SRV, 5, 26, w=904))
o.append(why("Fold가 Notice를 import하지 않고 children으로 받으면, Notice는 서버 컴포넌트로 남아요.", 6))
W("b6", o, "공지를 펼치고 접는 Fold를 만들어요. 펼침 여부를 기억해야 하니 use client가 필요해요. 그런데 안에 넣을 Notice는 fs로 파일을 읽는 서버 컴포넌트예요. 이때 React 7강에서 배운 children을 써요. page.tsx에서 Fold 태그 사이에 Notice를 넣으면 Notice는 서버에서 실행되고, 그 결과만 Fold의 children으로 들어가요. Fold는 받은 children을 open이 true일 때 놓기만 해요. 오른쪽처럼 공지 펼치기를 누르면 서버가 파일에서 읽은 공지가 나와요." + PRET + SHOT + CLIP)

# b7: importing Notice inside Fold drags it into the browser
o = [sec("b7")] + head(P4, "Fold 안에서 Notice를 import하면 Notice도 브라우저로 끌려가요")
eF2 = ed("foldimport", "components/Fold.tsx", a=0, b=20, left=96, top=196, w=780, fs=21)
o.append(eF2.html())
i_i = eF2.find("import Notice")
o.append(eF2.boxw(1, i_i, 'import Notice from "./Notice";', ERR))
o.append(eF2.boxw(1, eF2.find("<Notice />"), "<Notice />", ERR))
OWi = 900
hi, imgi = ov(924, 196, OWi, "foldimport", attrs=rise(2), h_max=1100)
o.append(imgi)
o.append(ovbox(2, "foldimport", 924, 196, OWi, (44, 188, 556, 234), ERR))
o.append(ovbox(3, "foldimport", 924, 196, OWi, (136, 758, 922, 824), CLI))
o.append(tline(96, eF2.top + eF2.h + 30, "\"use client\" 파일이 import한 것은 모두 브라우저용이 돼요. 브라우저에는 fs가 없어요", ERR, 3, 26, w=780))
W("b7", o, "children 대신 Fold 안에서 Notice를 직접 import하면 어떻게 될까요? Build Error가 나요. Module not found, fs를 찾을 수 없다는 내용이에요. 아래 Import traces를 보면 Notice.tsx 옆에 Client Component Browser라고 적혀 있어요. 12쪽에서 본 것처럼 use client 파일이 import한 모듈은 모두 브라우저로 가는 묶음에 들어가요. Notice도 브라우저용이 됐는데 브라우저에는 fs가 없어서 멈췄어요. 서버 컴포넌트를 클라이언트 컴포넌트 안에 두려면 import하지 말고 children으로 받아요." + PRET + OVL + CLIP)

# b8: decide
o = [sec("b8")] + head(P4, "컴포넌트마다 이 질문 하나로 정해요")
Q = [("useState · useEffect를 쓰나요?", "React 9강"), ("onClick · onChange를 붙이나요?", "자바스크립트 9강"), ("window · localStorage를 쓰나요?", "React 12강")]
for k, (q, ch) in enumerate(Q):
    y = 220 + k * 150
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:96px;top:{y}px;width:860px;height:120px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};display:flex;align-items:center;padding:0 30px;gap:20px">'
             + p(f"flex:1;font-size:32px;font-weight:700;color:{INK}", e(q)) + p(f"font-size:24px;color:{GRAY}", ch) + '</div>')
o.append(f'<div{fade(1)} style="position:absolute;left:986px;top:220px;width:8px;height:420px;border-radius:4px;background:{LINE}"></div>')
o.append(arrow(1000, 340, 1180, 340, CLI, 2, 6, 20))
o.append(label(1090, 300, "하나라도 예", CLI, 2, 26, mono=False))
o.append(nbox(1200, 250, 624, 180, "\"use client\"", CLI, "가능한 한 작은 조각으로 떼어 내요", 2, fs=34))
o.append(arrow(1000, 600, 1180, 600, SRV, 3, 6, 20))
o.append(label(1090, 560, "모두 아니요", SRV, 3, 26, mono=False))
o.append(nbox(1200, 510, 624, 180, "아무것도 안 적어요", SRV, "서버 컴포넌트 (기본값)", 3, fs=34))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:760px;width:1728px;box-sizing:border-box;padding:26px 34px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;line-height:1.55;color:{INK}", "서버 컴포넌트 안에 클라이언트 컴포넌트를 넣어요. 반대로 넣을 땐 children으로 받아요. "
             + "넘기는 props는 글자로 바꿀 수 있는 값만 돼요") + '</div>')
W("b8", o, "컴포넌트를 만들 때마다 세 가지를 물어요. useState나 useEffect를 쓰는지, onClick이나 onChange 같은 이벤트를 붙이는지, window나 localStorage 같은 브라우저 물건을 쓰는지예요. 하나라도 예라면 use client를 붙이되 가능한 한 작은 조각으로 떼어 내요. 모두 아니라면 아무것도 적지 않아요. 기본값이 서버 컴포넌트예요. 그리고 오늘 본 규칙 셋을 같이 기억해요. 서버 컴포넌트 안에 클라이언트 컴포넌트를 넣고, 반대일 땐 children으로 받고, props는 글자로 바꿀 수 있는 값만 넘겨요.")

# b9: compare with Vite
o = [sec("b9")] + head(P4, "React 3~14강의 Vite와 나란히 보면")
CMP = [("컴포넌트가 실행되는 곳", "모두 브라우저", "기본은 서버, \"use client\"는 서버와 브라우저"),
       ("처음 받은 HTML", "빈 <div id=\"root\">", "메뉴가 다 그려진 HTML"),
       ("console.log", "브라우저 Console", "서버 컴포넌트는 터미널"),
       ("useState · onClick", "어디서나", "\"use client\" 파일에서만"),
       ("파일 읽기(fs)", "못 해요", "서버 컴포넌트에서 바로"),
       ("브라우저로 가는 코드", "App.tsx부터 전부", "\"use client\" 파일만")]
o.append(p(f"position:absolute;left:640px;top:200px;font-size:28px;font-weight:900;color:{GRAY}", "Vite + React (React 3~14강)", fade(1)))
o.append(p(f"position:absolute;left:1140px;top:200px;font-size:28px;font-weight:900;color:{SRV}", "Next.js (5강)", fade(1)))
rows_ = []
for a_, b_, c_ in CMP:
    rows_.append(f'<div style="height:110px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:544px;flex:none;font-size:28px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:500px;flex:none;font-size:27px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:27px;font-weight:700;color:{SRV}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(2, 90)} style="position:absolute;left:96px;top:256px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("b9", o, "React 3강부터 14강까지 쓴 Vite 프로젝트와 비교해 정리해요. Vite에서는 모든 컴포넌트가 브라우저에서 실행됐고, 처음 받은 HTML은 빈 root div였어요. console.log는 늘 브라우저 Console에 찍혔고 useState와 onClick은 어디서나 썼어요. 대신 파일을 읽는 일은 못 했어요. Next.js에서는 기본이 서버 컴포넌트라서 HTML에 메뉴가 다 그려져 오고, 서버 컴포넌트의 console.log는 터미널에 찍혀요. useState와 onClick은 use client 파일에서만 쓰고, 브라우저로 가는 코드도 그 파일들뿐이에요.")

# =====================================================================================================================
# Part 5: traps
# =====================================================================================================================
o = [sec("e1")] + head(P5, "import 아래에 적으면 Prettier가 괄호로 감싸고 오류가 나요")
ea = ed("after", "components/QtyButton.tsx", a=0, b=9, left=96, top=196, w=820, fs=25)
o.append(ea.html())
o.append(ea.boxw(1, 1, '("use client");', ERR))
o.append(tag(ea.end(1) + 30, ea.cy(1), "저장하자 괄호가 생겼어요", ERR, 1, 26))
OWa = 860
ha, imga = ov(964, 196, OWa, "after", attrs=rise(2), h_max=560)
o.append(imga)
o.append(ovbox(2, "after", 964, 196, OWa, (44, 188, 1708, 234), ERR))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{ea.top + ea.h + 40}px;width:820px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;line-height:1.5;color:{INK}", "고치기: " + hl("\"use client\";", CLI) + "를 파일 맨 첫 줄로 옮겨요. import보다 위, 주석 말고는 아무것도 앞에 두지 않아요") + '</div>')
W("e1", o, "use client를 import 아래에 적고 저장했어요. Prettier가 이 줄을 괄호로 감싸요. 맨 위가 아니면 지시어가 아니라 그냥 글자 하나짜리 문장이 되기 때문이에요. Next.js도 Build Error로 use client 지시어는 다른 문장보다 앞에 있어야 한다고 알려 줘요. 맨 첫 줄로 옮기면 괄호도 사라지고 오류도 없어져요. 앞에 둘 수 있는 건 주석뿐이에요." + PRET + OVL)

o = [sec("e2")] + head(P5, "철자가 틀리면 아무 말 없이 서버 컴포넌트가 돼요")
et = ed("typo", "components/QtyButton.tsx", a=0, b=9, left=96, top=196, w=820, fs=25)
o.append(et.html())
o.append(et.boxw(1, 0, '"use clinet";', ERR))
o.append(tag(et.end(0) + 30, et.cy(0), "n과 e가 바뀌었어요", ERR, 1, 26))
OWt = 860
ht, imgt = ov(964, 196, OWt, "typo", attrs=rise(2), h_max=480)
o.append(imgt)
o.append(ovbox(2, "typo", 964, 196, OWt, (44, 188, 1890, 280), ERR))
o.append(tline(964, 196 + ht + 26, "1장과 같은 useState 오류예요. 철자 오류라고는 안 알려 줘요", ERR, 3, 26, w=860))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{et.top + et.h + 40}px;width:820px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;line-height:1.5;color:{INK}", "\"use client\"를 붙였는데도 이 오류가 나면<br>" + hl("철자와 따옴표", CLI) + "부터 봐요") + '</div>')
W("e2", o, "use client의 철자를 use clinet로 잘못 적었어요. 이 줄은 오류가 나지 않아요. Next.js가 모르는 문장이라 그냥 지나쳐요. 그래서 파일은 서버 컴포넌트로 남고, 1장에서 본 useState 오류가 그대로 나요. 화면에는 철자를 틀렸다는 말이 없어요. use client를 붙였는데도 useState 오류가 나면 철자부터 확인해요." + PRET + OVL)

o = [sec("e3")] + head(P5, "window는 서버에 없어요: React 12강의 localStorage는 useEffect 안으로")
ew = ed("window", "components/QtyButton.tsx", a=8, b=11, left=96, top=196, w=900, fs=24)
o.append(ew.html())
o.append(ew.boxw(1, 1, "window.localStorage", ERR))
tlw = term_lines("window", n=4)
tw_ = Term(96, ew.top + ew.h + 30, 900, [(l, tk(l)) for l in tlw], fs=21, attrs=rise(1))
o.append(tw_.html())
o.append(tline(96, tw_.top + tw_.h + 20, "\"use client\"인데도 서버가 첫 HTML을 그릴 때 실행돼서 서버 터미널에 나요", ERR, 2, 24, w=900))
ex = ed("windowfix", "components/QtyButton.tsx", a=8, b=20, left=1040, top=196, w=784, fs=24)
o.append(ex.html().replace('<div style="position:absolute;left:1040px', '<div' + rise(3) + ' style="position:absolute;left:1040px', 1))
i_e = ex.find("useEffect")
o.append(ex.tint(3, i_e, 4, GR, 0.25))
o.append(tag(1040, ex.top + ex.h + 40, "useEffect는 브라우저에서 화면을 그린 다음에만 실행돼요(React 9강)", GR, 4, 24, lead=False, w=784))
o.append(tag(1040, ex.top + ex.h + 96, "−와 +는 save를 불러 잔 수를 저장해요. 새로고침해도 남아요", GR, 4, 24, lead=False, w=784))
o.append(tag(1040, ex.top + ex.h + 168, "npm run lint는 14번 줄을 오류로 알려요. 저장한 값은 브라우저에만 있어서 첫 화면을 그린 뒤에 한 번 더 그려요", GRAY, 4, 24, lead=False, w=784))
W("e3", o, "React 12강처럼 localStorage에 저장한 잔 수를 처음 값으로 읽으려고 함수 몸통에서 window.localStorage를 불렀어요. QtyButton은 use client인데도 터미널에 ReferenceError, window is not defined가 나요. 13쪽에서 본 것처럼 클라이언트 컴포넌트도 첫 HTML은 서버에서 그리는데, 서버에는 window가 없기 때문이에요. 브라우저 화면은 Recoverable Error로 다시 그려지지만 오류는 남아요. localStorage 읽기를 React 9강의 useEffect 안으로 옮기면 해결돼요. useEffect는 브라우저에서 화면을 그린 다음에만 실행되니까요. 저장하는 줄도 있어야 해요. save는 잔 수를 바꾸면서 localStorage에도 적어요. 빼기와 더하기가 setQty 대신 save를 불러요. 카드 세 장이 같은 이름 qty를 써서 새로고침하면 세 장이 같은 잔 수로 보여요. npm run lint를 치면 useEffect 안에서 바로 setQty를 부른 줄이 react-hooks/set-state-in-effect 오류로 나와요. 화면을 한 번 더 그리게 되니 다른 방법이 있는지 보라는 규칙이에요. 여기서는 서버가 저장한 값을 모르니 까닭을 알고 그대로 둬요. 검사를 건너뛰는 줄은 README의 문제 해결에 있어요." + PRET + TERM)

o = [sec("e4")] + head(P5, "오류 문장으로 바로 찾아가요")
MSG = [("You're importing a module that depends on `useState` into a React Server Component module.", "서버 컴포넌트에서 useState", "버튼 부분을 떼어 \"use client\""),
       ("Event handlers cannot be passed to Client Component props.", "서버에서 onClick이나 함수 props", "\"use client\" 안으로 옮기기"),
       ("<MenuPage> is an async Client Component.", "async 페이지에 \"use client\"", "페이지에서 지우고 버튼만 떼기"),
       ("Module not found: Can't resolve 'fs'", "\"use client\" 파일이 서버 파일을 import", "children으로 받기"),
       ("The \"use client\" directive must be placed before other expressions.", "import 아래에 적었어요", "맨 첫 줄로"),
       ("window is not defined", "몸통에서 window, localStorage", "useEffect 안으로")]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "오류 문장", fade(1)))
o.append(p(f"position:absolute;left:936px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "까닭", fade(1)))
o.append(p(f"position:absolute;left:1436px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "고치기", fade(1)))
rows_ = []
for a_, b_, c_ in MSG:
    rows_.append(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:840px;flex:none;padding-right:24px;box-sizing:border-box;font-family:{MONO};font-size:21px;line-height:1.4;color:{ERR}", e(a_))
                 + p(f"width:500px;flex:none;padding-right:20px;box-sizing:border-box;font-size:25px;line-height:1.35;color:{INK}", e(b_))
                 + p(f"flex:1;font-size:25px;line-height:1.35;font-weight:700;color:{CLI}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(2, 90)} style="position:absolute;left:96px;top:240px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tline(96, 960, "\"use client\"를 붙였는데 useState 오류가 그대로면 따옴표 안 철자부터 봐요", GRAY, 3, 24))
W("e4", o, "오늘 만난 오류 문장을 한 표에 모았어요. 빨간 창의 첫 문장을 왼쪽 칸에서 찾고, 까닭과 고치는 법을 보면 돼요. useState 오류는 버튼 부분을 떼어 use client를 붙여요. Event handlers 오류는 onClick이나 함수 props를 use client 안으로 옮겨요. async Client Component는 페이지에서 use client를 지우고 버튼만 떼어요. fs를 못 찾는 오류는 import 대신 children으로 받아요. 지시어 위치 오류는 맨 첫 줄로 옮기고, window is not defined는 useEffect 안으로 옮겨요. 붙였는데도 useState 오류가 그대로면 철자를 봐요.")

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("r1")] + head(P6, "검색칸: 메뉴는 서버가 받고, 거르기는 브라우저가 해요")
es = ed("search", "app/menu/page.tsx", a=4, b=9, left=96, top=196, w=860, fs=22)
o.append(es.html())
o.append(es.tint(1, es.find("await"), 1, SRV, 0.30))
o.append(es.tint(1, es.find("<MenuSearch"), 1, PROP, 0.35))
o.append(tag(96, es.top + es.h + 34, "page.tsx는 서버에서 메뉴를 받아 props로 넘겨요", SRV, 1, 24, lead=False))
eS = ed("search", "components/MenuSearch.tsx", a=0, b=12, left=96, top=es.top + es.h + 70, w=860, fs=21)
o.append(eS.html().replace(f'<div style="position:absolute;left:96px;top:{eS.top}px', '<div' + rise(2) + f' style="position:absolute;left:96px;top:{eS.top}px', 1))
o.append(eS.tint(2, 0, 1, CLI, 0.35))
o.append(eS.lsp(3, eS.find("menus.filter")))
o.append(lspot_off(4))
bs0 = Browser(1010, 196, 400, "search0", h_css=430)
bs1 = Browser(1424, 196, 400, "search1", h_css=430)
o.append(bs0.html())
o.append(bs1.html().replace('<div style="position:absolute;left:1424px', '<div' + rise(4) + ' style="position:absolute;left:1424px', 1))
o.append(tline(1010, 196 + bs0.h + 24, "'카'를 치면 아메리카노와 모카만 남아요(React 11강의 filter)", CLI, 4, 26, w=814))
W("r1", o, "React 11강에서 만든 검색을 Next.js로 옮겨요. 메뉴 페이지는 그대로 서버 컴포넌트예요. 4강처럼 await getMenus()로 메뉴를 받아 MenuSearch에 menus props로 넘겨요. 메뉴 배열은 객체의 배열이라 글자로 바꿀 수 있어서 넘길 수 있어요. MenuSearch는 입력칸의 글자를 useState로 기억하니 use client가 필요해요. React 11강처럼 filter와 includes로 걸러 보여 줘요. 오른쪽은 카를 쳤을 때의 실제 화면이에요. 데이터는 서버에서, 손님이 만지는 부분은 브라우저에서 하는 모양이에요." + PRET + SHOT + CLIP)

o = [sec("r2")] + head(P6, "4강의 error.tsx에 \"use client\"가 있던 까닭")
ee = ed("errnouse", "app/menu/error.tsx", a=0, b=12, left=96, top=196, w=860, fs=23)
o.append(ee.html())
o.append(ee.boxw(1, ee.find("onClick"), "onClick={() => retry()}", CLI))
o.append(tag(96, ee.top + ee.h + 40, "\"use client\"를 지워 봤어요. 버튼과 onClick을 빼도 같은 오류가 나요", GRAY, 1, 24, lead=False))
OWe = 830
he, imge = ov(996, 196, OWe, "errnouse", attrs=rise(2), h_max=380)
o.append(imge)
o.append(ovbox(2, "errnouse", 996, 196, OWe, (44, 188, 1890, 232), ERR))
o.append(f'<div{rise(3)} style="position:absolute;left:996px;top:{196 + he + 40}px;width:828px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;line-height:1.5;color:{INK}", "오류를 받아 대신 그리는 일은 브라우저에서도 해서 " + hl("늘 클라이언트 컴포넌트", CLI) + "예요. Next.js가 먼저 알려 줘요") + '</div>')
W("r2", o, "4강에서 만든 error.tsx는 맨 위에 use client가 있었어요. 그 까닭을 이제 알 수 있어요. use client를 지우고 저장하면 Build Error가 나요. error.tsx는 Client Component여야 하니 use client를 맨 위에 추가하라는 내용이에요. 오류를 받아 대신 그리는 일은 브라우저에서도 해야 해요. 그래서 Next.js는 error.tsx를 늘 클라이언트 컴포넌트로 만들게 해요. 다시 시도 버튼을 빼고 글만 남겨도 똑같이 Build Error가 나요." + PRET + OVL)

o = [sec("r3")] + head(P6, "지금까지 만든 파일을 둘로 나눠 보면")
FILES = [("app/layout.tsx", SRV, "위쪽 메뉴 막대"), ("app/page.tsx", SRV, "첫 화면 글"), ("app/about/page.tsx", SRV, "소개 글 (지도도 같아요)"), ("app/menu/page.tsx", SRV, "await getMenus()"),
         ("app/menu/loading.tsx", SRV, "기다리는 동안 글"), ("app/not-found.tsx", SRV, "없는 주소 안내"), ("components/MenuCard.tsx", SRV, "카드 모양"),
         ("components/Notice.tsx", SRV, "fs로 공지 읽기"), ("app/menu/error.tsx", CLI, "다시 시도 버튼"), ("components/QtyButton.tsx", CLI, "− 잔 수 +")]
for k, (f_, c, why_) in enumerate(FILES):
    col = 0 if c == SRV else 1
    idx = k if c == SRV else k - 8
    x = 96 if col == 0 else 1120
    y = 250 + idx * 92
    o.append(f'<div{rise(1 + col)}{DELAY(idx * 60)} style="position:absolute;left:{x}px;top:{y}px;width:{940 if col == 0 else 704}px;height:76px;box-sizing:border-box;border-left:8px solid {c};background:#FFFFFF;border-radius:0 12px 12px 0;display:flex;align-items:center;padding:0 24px;gap:20px">'
             + p(f"flex:1;font-family:{MONO};font-size:25px;font-weight:700;color:{c}", e(f_)) + p(f"font-size:23px;color:{SUB}", e(why_)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{SRV}", "서버 컴포넌트 (아무것도 안 적음)", fade(1)))
o.append(p(f"position:absolute;left:1120px;top:196px;font-size:28px;font-weight:900;color:{CLI}", "\"use client\"", fade(2)))
o.append(f'<div{rise(3)} style="position:absolute;left:1120px;top:470px;width:704px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFF8EE;border:2px solid {CLI}">'
         + p(f"font-size:28px;line-height:1.5;color:{INK}", "이 중 2개만 브라우저로 가요.<br>둘 다 " + hl("누르는 버튼", CLI) + "이 있어요") + '</div>')
W("r3", o, "오늘까지 만든 next-cafe 파일을 서버와 클라이언트로 나눠 봐요. layout, 홈과 소개 페이지, 메뉴 페이지, loading과 not-found, MenuCard, Notice는 모두 아무것도 적지 않은 서버 컴포넌트예요. 화면을 그리기만 하고 누르는 것이 없어요. use client가 붙은 건 error.tsx와 QtyButton 둘뿐이에요. 둘 다 브라우저에서 눌러야 하는 버튼이 있어요. 대부분을 서버에 두고 버튼만 브라우저로 보내는 것이 Next.js에서 컴포넌트를 나누는 기본 모양이에요. 4강에서 만든 app/about/map/page.tsx도 서버 컴포넌트예요. 자리가 모자라 소개 줄에 같이 적었어요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("화면을 그리기만 해요", "그대로 두기", "서버 컴포넌트 (기본값)", SRV),
       ("파일이나 서버 데이터를 읽어요", "서버 컴포넌트에서", "readFileSync · await getMenus()", SRV),
       ("누르고, 치고, 기억해요", "작게 떼어 \"use client\"", "useState · onClick · useEffect", CLI),
       ("서버에서 클라이언트로 값을 넘겨요", "props (글자로 바꿀 수 있는 값)", "<QtyButton price={price} />", PROP),
       ("클라이언트 안에 서버 컴포넌트를 둬요", "children으로 받기", "<Fold><Notice /></Fold>", PROP),
       ("브라우저 물건을 써요", "useEffect 안에서", "window.localStorage.getItem(…)", CLI)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:600px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:520px;font-size:30px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tline(96, 930, "다음 6강에서는 서버 컴포넌트에서 데이터를 받아요", GRAY, 2, 26))
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 화면을 그리기만 하는 컴포넌트는 그대로 두면 서버 컴포넌트예요. 파일이나 서버 데이터를 읽는 일도 서버 컴포넌트에서 해요. 누르고, 치고, 기억해야 하는 부분만 작게 떼어 use client를 붙여요. 서버에서 클라이언트로는 글자로 바꿀 수 있는 값만 props로 넘기고, 클라이언트 안에 서버 컴포넌트를 두려면 children으로 받아요. window나 localStorage는 useEffect 안에서 써요. 다음 6강에서는 서버 컴포넌트에서 데이터를 받아 오는 방법을 더 자세히 봐요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "서버 컴포넌트와 \"use client\"를 쓸 때 보는 줄")
CA = [("서버 (기본)", "export default async function MenuPage() {\n  const list = await getMenus();\n  return <MenuCard … />;\n}"),
      ("파일 읽기", 'import { readFileSync } from "fs";\nconst text = readFileSync("data/notice.txt", "utf8");'),
      ("children", "<Fold>\n  <Notice />\n</Fold>")]
CB = [("클라이언트", '"use client";\n\nimport { useState } from "react";\n\nexport default function QtyButton() {\n  const [qty, setQty] = useState(0);\n  …\n}'),
      ("브라우저 물건", 'useEffect(() => {\n  const saved = window.localStorage.getItem("qty");\n}, []);'),
      ("하지 않기", 'import 아래의 "use client"\nasync 페이지에 "use client"\n서버에서 함수를 props로')]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", e(title))]
    y = 250
    for a_, b_ in rows:
        hh = 60 + 31 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:170px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", light(b_) if a_ != "하지 않기" else e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "서버 컴포넌트", SRV, CA)
o += sheet(984, "클라이언트 컴포넌트", CLI, CB)
W("cheatsheet", o, "서버 컴포넌트와 use client를 쓸 때 보는 줄을 한 장에 모았어요. 왼쪽은 서버 컴포넌트예요. 아무것도 적지 않고, async로 데이터를 기다리거나 fs로 파일을 읽을 수 있어요. 클라이언트 컴포넌트를 감쌀 때는 children으로 넣어요. 오른쪽은 클라이언트 컴포넌트예요. 맨 첫 줄에 use client를 적고 useState를 써요. 브라우저 물건은 useEffect 안에서 써요. 맨 아래는 하지 말아야 할 세 가지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERR, "왜 필요한가", "why", "big"), ("Cloud", SRV, "서버 컴포넌트", "s1", "s5"), ("Play", CLI, "'use client'", "c1", "c4"),
         ("Tool", PROP, "경계를 어디에 긋나요", "b1", "b9"), ("Warning", ERR, "오류와 함정", "e1", "e4"), ("Star", GR, "실제 상황", "r1", "r3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "서버 컴포넌트", "start": "s1"}
SECTIONS["p3"] = {"description": "'use client'", "start": "c1"}
SECTIONS["p4"] = {"description": "경계를 어디에 긋나요", "start": "b1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "e1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "r1"}
SECTIONS["wrap"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why", "why2", "big", "s1", "s2", "s3", "s4", "s5", "c1", "c2", "c3", "c4",
        "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "e1", "e2", "e3", "e4", "r1", "r2", "r3", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("recap", 0)}–{page.get("cheatsheet", 0)}쪽은 정리와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 React 9강의 수량 버튼을 옮겼을 때 나는 오류와 큰 그림이에요. 2파트는 기본값인 서버 컴포넌트가 무엇을 하고 무엇을 못 하는지 봐요. 3파트는 use client 한 줄이 하는 일과, 클라이언트 컴포넌트도 처음에는 서버에서 그린다는 것을 봐요. 4파트는 경계를 어디에 그을지 정해요. 5파트는 자주 하는 실수, 6파트는 검색칸과 4강의 error.tsx예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T03:00:00Z"}, "lists": "js", "title": "서버 컴포넌트와 클라이언트 컴포넌트", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
