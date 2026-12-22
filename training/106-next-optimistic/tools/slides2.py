# Slides of deck 106, part 5 to the end, then the table of contents and deck.json. Run through gen.py.
P5, P6, P7, P8 = "5. 실패하면 되돌리기", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"


def ovl_img(shot, x, y, w, y0, y1, attrs=""):
    crop = (210, y0 * 2, 1310, y1 * 2)
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    return (f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.14)">', h)


# =====================================================================================================================
# Part 5: failure
# =====================================================================================================================
o = [sec("fail1")] + head(P5, "Server Action에서 일부러 throw해서 실패를 만들어요")
FA = F("fail:app/admin/actions.ts")
a0 = idx(FA, "export async function toggleSoldOut")
e1 = ed("app/admin/actions.ts", FA[a0:a0 + 7], a0 + 1, 96, 196, 1728, 24)
o.append(e1.html())
iT = e1.find("throw new Error")
o.append(e1.tint(1, iT, 1, ERRC, 0.32))
x_, y_, w_, h_ = e1.band(iT + 1, 2)
o.append(f'<div{fade(2)} style="position:absolute;left:{x_:.0f}px;top:{y_:.0f}px;width:{w_:.0f}px;height:{h_:.0f}px;background:rgba(31,31,31,0.55)"></div>')
o.append(tag(max(e1.end(iT + 1), e1.end(iT + 2)) + 40, (e1.cy(iT + 1) + e1.cy(iT + 2)) / 2, "실행되지 않아 흐리게 보여요", "#9AA3B2", 2, 24))
FLG = dev("fail")
kd = next(k for k, l in enumerate(FLG) if "digest" in l)
FSH = FLG[:3] + ["  … (코드 여섯 줄)"] + FLG[kd:]
rows = rows_of(FSH)
rows[3] = ("dim", rows[3][1])
TY = e1.top + e1.h + 40
tt_, th_, tl_ = term(96, TY, 1728, trunc(rows, 1728, 21), 21, "터미널 · npm run dev", rise(3))
o.append(tt_)
o.append(tint(3, 112, tl_(1) - 16, 1696, 64, "#FF7B72", 0.16))
pl = next(k for k, l in enumerate(FSH) if "POST /admin" in l)
xw = word_x(96, FSH[pl], "500", 21)
o.append(box(4, xw - 6, tl_(pl) - 17, tw("500", 21) + 12, 34, ERRC, 4, 8))
o.append(tag(96 + 24 + tw(FSH[pl], 21) + 40, tl_(pl), "응답은 500", "#FF7B72", 4, 26))
o.append(why("throw는 함수를 그 자리에서 멈추고 오류를 부른 쪽으로 넘겨요", 5))
W("fail1", o, "실패도 직접 만들어 봐요. toggleSoldOut의 지연 줄 다음에 throw new Error(\"일부러 낸 저장 실패예요\")를 넣어요. throw를 만나면 함수가 그 자리에서 멈추니, 아래의 toggleMenuSoldOut과 updateTag 두 줄은 실행되지 않아 VS Code에서 흐리게 보여요. 라떼를 누르면 터미널에 ⨯ Error와 오류가 난 줄(actions.ts 53번 줄), digest 번호가 찍히고, 요청은 POST /admin 500으로 끝나요. 터미널 가운데의 코드 여섯 줄은 슬라이드에서만 줄였어요. 확인이 끝나면 throw 줄을 지워요." + TERM + DLY)

# fail2: 500 and an untouched menus.json
o = [sec("fail2")] + head(P5, "응답은 500이고, menus.json은 그대로예요")
RF = req("fail")
fl = unmoji(RF["resp"]).strip().split("\n")
eline = next(l for l in fl if l.startswith("1:E"))
eshort = eline[:eline.index(',"stack"')] + ",…}"
NETS = [("General", [("Request Method", "POST"), ("Status Code", f'<span style="color:#C5221F;font-weight:700">500 Internal Server Error</span>')]),
        ("Response Headers", [("content-type", e(RF["respHeaders"].get("content-type", ""))), ("x-action-revalidated", '<span style="color:#9AA0A6">(없어요)</span>')]),
        ("Response", [e(fl[0]), e(eshort[:eshort.index('"message"')]), "&#160;&#160;" + f'<span style="background:rgba(163,49,49,.14);border-radius:4px">{e(eshort[eshort.index(chr(34) + "message"):])}</span>'])]
np_, nph, nys = netpanel(96, 196, 900, f"POST /admin   {RF['status']}   {sec_(RF['start'])} ~ {sec_(RF['end'])}", NETS, rise(1), 20, 300)
o.append(np_)
o.append(tag(96, 196 + nph + 44, "updateTag까지 가지 못해서 캐시를 지운 표시가 없어요", SUB, 2, 24, lead=False))
JL = [l.replace(' , "image": "/images/americano.jpg"}', ' … }').replace(' , "image": "/images/latte.jpg"}', ' … }').replace(' , "image": "/images/mocha.jpg"}', ' … }').replace(' , "image": "/images/greentea.jpg"}', ' … }') for l in F("data/menus.json")]
assert [2, True] in SC["fail"]["json"] and F("data/menus.json")[2].count('"soldOut": true') == 1
e2 = Ed(1040, 196, 784, JL, fname="menus.json", fs=16, path="next-cafe › data", tid="jf", attrs=rise(3))
o.append(e2.html())
o.append(e2.tint(3, 2, 1, FILEC, 0.30))
o.append(tag(1040, e2.top + e2.h + 44, "라떼는 처음처럼 true예요", FILEC, 3, 26, lead=False))
o.append(note(96, 820, 1728, "500을 받은 브라우저는 await toggleSoldOut(id)에서 오류를 다시 던져요. 그래서 catch로 넘어가요.", INK, 28, rise(4)))
W("fail2", o, "실패했을 때 브라우저가 받은 응답이에요. 상태는 500이고, 성공할 때 있던 x-action-revalidated 머리글이 없어요. updateTag까지 가지 못해서 캐시를 지우지 않았기 때문이에요. 개발 서버의 응답에는 digest와 함께 오류 글 일부러 낸 저장 실패예요가 실려 와요. menus.json의 라떼는 처음과 같은 soldOut: true예요. 저장하기 전에 멈췄으니까요. 브라우저에서는 await toggleSoldOut(id)가 이 오류를 다시 던지고, 버튼 코드의 catch로 넘어가요." + NET + " menus.json의 image 칸은 슬라이드에서만 … 로 줄였어요.")

# fail3: the button goes back by itself
o = [sec("fail3")] + head(P5, "props가 그대로라서, 버튼은 저절로 품절로 돌아가요")
FW = 900
y = 200
F0, F1, F2 = ev_t("fail", 0), ev_t("fail", 1), ev_t("fail", 2)
for k, (shot, when, c) in enumerate([("fail_0", "누르기 전", INK), ("fail_1", "1.00초 · 판매 중으로 먼저 바뀌어요", OPT), ("fail_2", "3.20초 · 품절로 돌아오고 안내가 떠요", ERRC)]):
    h_, hh = frame(96, y, FW, shot, 1, when, c, None if k == 0 else k, tid=f"ff{k}", x1=566)
    o.append(h_)
    y += hh + 34
o.append(shake(3, "ff2"))
CF = FL[idx(FL, "      try {"):idx(FL, "      try {") + 5]
e1 = ed("components/SoldOutToggle.tsx", CF, idx(FL, "      try {") + 1, 1040, 220, 784, 20)
o.append(e1.html())
o.append(e1.tint(4, e1.find("} catch {"), 2, ERRC, 0.30))
o.append(note(1040, e1.top + e1.h + 30, 784, f"{sec_(F1)}에 catch가 안내를 넣고, {sec_(F2)}에 transition이 끝나 optimistic 값이 사라져요.", INK, 26, rise(4)))
o.append(caption(y + 10, "되돌리는 코드는 없어요. 기다림이 끝나면 그때의 props(품절)를 그릴 뿐이에요", 5, INK, 28))
W("fail3", o, "throw를 넣은 채로 끝 모양 버튼의 라떼를 눌렀어요. 누르자마자 판매 중으로 바뀌고 저장하는 중이 떠요. 서버가 500을 돌려준 뒤 " + f"{sec_(F1)}에 catch가 setError로 안내 문장을 넣었고, {sec_(F2)}에 transition이 끝나면서 optimistic 값이 사라졌어요. 그때의 props는 서버가 바꾸지 못한 품절 그대로라서 버튼은 저절로 품절로 돌아와요. 우리가 쓴 것은 안내 문장 한 줄뿐이고, 되돌리는 코드는 쓰지 않았어요. catch가 없으면 오류가 화면 밖으로 터져서 Next.js 오류 화면이 떠요." + SHOT + DLY)

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "12강의 메뉴 추가 폼과 13강의 품절 버튼")
MF = F("components/MenuForm.tsx")
SB = F("components/SubmitButton.tsx")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:30px;font-weight:900;color:{FORMC}", "12강 · 메뉴 추가 폼"))
o.append(p(f"position:absolute;left:984px;top:190px;font-size:30px;font-weight:900;color:{OPT}", "13강 · 품절 버튼"))
m0 = idx(MF, "export default function MenuForm")
e1 = ed("components/MenuForm.tsx", MF[m0:m0 + 5], m0 + 1, 96, 250, 840, 20)
o.append(e1.html())
s0 = idx(SB, "export default function")
e2 = ed("components/SubmitButton.tsx", SB[s0:s0 + 2], s0 + 1, 96, e1.top + e1.h + 24, 840, 20)
o.append(e2.html())
e3 = ed("components/SoldOutToggle.tsx", FL[f0:f0 + 16], f0 + 1, 984, 250, 840, 18, lh=1.32)
o.append(e3.html())
o.append(e1.tint(1, e1.find("useActionState"), 1, FORMC, 0.30))
o.append(e1.tint(1, e1.find("<form action"), 1, FORMC, 0.30))
o.append(e2.tint(1, e2.find("useFormStatus"), 1, FORMC, 0.30))
o.append(e3.tint(2, e3.find("useOptimistic(soldOut)"), 2, OPT, 0.30))
o.append(e3.tint(2, e3.find("startTransition(async"), 2, OPT, 0.30))
RW = [("보내는 것", "폼의 FormData 전체", "메뉴 번호 하나 (id)"),
      ("부르는 곳", "<form action={formAction}>", "onClick={toggle}"),
      ("기다리는 표시", "useFormStatus의 pending", "useTransition의 isPending"),
      ("결과", "state (메시지와 오류)", "먼저 그린 값, 실패하면 catch")]
TY0 = e2.top + e2.h + 40
for k, (a_, b_, c_) in enumerate(RW):
    yy = TY0 + k * 60
    o.append(f'<div{rise(3)}{DELAY(k * 70)} style="position:absolute;left:96px;top:{yy}px;width:840px;height:54px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:200px;font-size:24px;color:{SUB}", e(a_)) + p(f"flex:1;font-size:24px;font-weight:700;color:{FORMC}", e(b_)) + '</div>')
    o.append(f'<div{rise(4)}{DELAY(k * 70)} style="position:absolute;left:984px;top:{max(yy, e3.top + e3.h + 40 + k * 60)}px;width:840px;height:54px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:200px;font-size:24px;color:{SUB}", e(a_)) + p(f"flex:1;font-size:24px;font-weight:700;color:{OPT}", e(c_)) + '</div>')
W("cmp1", o, "12강에서 만든 메뉴 추가 폼과 오늘 만든 품절 버튼을 나란히 봐요. 폼은 useActionState가 준 formAction을 form의 action에 넘기고, 입력 칸 전체가 FormData로 가요. 기다리는 표시는 폼 안의 자식 버튼이 useFormStatus로 읽고, 결과는 state로 받아 메시지와 오류를 그려요. 품절 버튼은 폼이 없어서 onClick에서 메뉴 번호 하나만 넘겨 Server Action을 불러요. 기다리는 표시는 useTransition의 isPending이고, 결과는 서버를 기다리지 않고 useOptimistic으로 먼저 그려요. 실패는 catch에서 다뤄요." + EDIT)

# cmp2: the HTML before JavaScript runs
o = [sec("cmp2")] + head(P6, "폼에는 숨은 칸이 있고, 품절 버튼은 그냥 버튼이에요")
AH = RES["adminHtml"]
fm = AH[AH.index("<form"):AH.index("</form>") + 7]
hid = re.findall(r'<input type="hidden" name="([^"]+)"', fm)
aid = re.search(r'&quot;id&quot;:&quot;([0-9a-f]+)&quot;', fm).group(1)
SRC1 = ['<form action="" encType="multipart/form-data" method="POST">'] + [f'  <input type="hidden" name="{h}" …/>' for h in hid] + \
       ['  <input name="name" placeholder="메뉴 이름" …/>', '  <input name="price" placeholder="가격" …/>', '  <button class="…">메뉴 추가</button>', '</form>']
li2 = re.findall(r"<li [^>]*>.*?</li>", AH)[1]
btn = re.search(r'<button class="([^"]+)">([^<]+)</button>', li2)
SRC2 = ['<li class="flex gap-4 …">', '  <span class="w-40 font-bold">라떼</span>', '  <span>5000<!-- -->원</span>', '  <span class="flex items-center gap-2">',
        f'    <button class="… {" ".join(btn.group(1).split()[-2:])}">', f'      {btn.group(2)}', '    </button>', '  </span>', '</li>']
assert "라떼" in li2 and "5000<!-- -->원" in li2
s1, sh1 = srcview(96, 196, 1000, SRC1, "view-source:" + ADMIN, rise(1), 21, marks=[(1 + k, f'name="{h}"', FORMC, 2) for k, h in enumerate(hid[:1])])
o.append(s1)
o.append(tag(96, 196 + sh1 + 44, "JS가 오기 전에도 이 폼은 POST로 보낼 수 있어요", FORMC, 2, 26, lead=False))
s2, sh2 = srcview(1150, 196, 674, SRC2, "view-source:" + ADMIN, rise(3), 21, marks=[(4, "<button", OPT, 4)])
o.append(s2)
o.append(tag(1150, 196 + sh2 + 44, "onClick이 HTML에 없어요", OPT, 4, 26, lead=False, w=674))
o.append(note(1150, 196 + sh2 + 100, 674, "JS가 붙어야 누를 수 있어요. 관리 화면 버튼이니 괜찮아요.", SUB, 24, rise(5)))
W("cmp2", o, "서버가 보낸 /admin의 HTML을 봤어요. 메뉴 추가 폼에는 Next.js가 넣은 숨은 칸 " + f"{len(hid)}개({', '.join(hid)})가 있어요. 그 안에 createMenu를 가리키는 번호가 들어 있어서, 자바스크립트가 아직 오지 않았어도 폼을 POST로 보낼 수 있어요. 품절 버튼은 그냥 <button>이에요. onClick은 자바스크립트가 붙어야 생기니, 페이지가 다 뜨기 전에는 눌러도 아무 일이 없어요. 사장님만 쓰는 관리 화면 버튼이라 괜찮지만, 손님이 쓰는 입력은 12강처럼 폼으로 만드는 편이 좋아요. 긴 class와 value는 슬라이드에서만 …로 줄였어요.")

# cmp3: the four hooks
o = [sec("cmp3")] + head(P6, "기다리는 동안 쓰는 훅 넷, 어디에 무엇을 쓸까요")
HR = [(f'<span style="color:{FORMC};font-family:{MONO};font-weight:700">useActionState</span>', "폼의 action", "[state, formAction]", "메뉴 추가 결과 문장 (12강)"),
      (f'<span style="color:{FORMC};font-family:{MONO};font-weight:700">useFormStatus</span>', "폼 안의 자식", "{ pending }", "추가하는 중... 버튼 (12강)"),
      (f'<span style="color:{PEND};font-family:{MONO};font-weight:700">useTransition</span>', "아무 함수나", "[isPending, startTransition]", "저장하는 중 (13강)"),
      (f'<span style="color:{OPT};font-family:{MONO};font-weight:700">useOptimistic</span>', "transition 안", "[보여 줄 값, 바꾸는 함수]", "누른 순간 바뀌는 버튼 (13강)")]
o.append(table(96, 210, 1728, [("훅", 400), ("쓰는 곳", 300), ("돌려주는 값", 560), ("next-cafe에서", 468)],
               [[a, e(b), f'<span style="font-family:{MONO};font-size:24px">{e(c)}</span>', e(d)] for a, b, c, d in HR], 1, 110, 74, 27))
o.append(caption(210 + 74 + 4 * 110 + 60, "폼이면 12강의 둘, 폼이 아닌 버튼이면 13강의 둘을 써요", 2, INK, 32))
o.append(note(96, 210 + 74 + 4 * 110 + 130, 1728, "useOptimistic은 혼자 쓰지 않아요. startTransition 안이나 폼의 action 안에서 set해요.", SUB, 26, rise(3)))
W("cmp3", o, "기다리는 동안 쓰는 훅 넷을 한 표에 모았어요. useActionState와 useFormStatus는 폼에 붙어요. 폼의 action으로 결과를 받고, 폼 안의 자식 버튼이 보내는 중인지 읽어요. useTransition은 폼이 없어도 아무 함수를 감싸 isPending을 줘요. useOptimistic은 보여 줄 값을 먼저 바꾸는 훅이라, 그 값을 바꾸는 일은 startTransition 안이나 폼의 action 안에서 해요. 그래서 폼이면 12강의 둘, 폼이 아닌 버튼이면 13강의 둘을 함께 쓰는 경우가 많아요.")

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
o = [sec("er1")] + head(P7, "\"use client\"를 빼먹으면 useOptimistic을 쓸 수 없어요")
im, ih = ovl_img("noclient", 96, 196, 860, 98, 552, rise(1))
o.append(im)
NC = F("noclient:components/SoldOutToggle.tsx")
e1 = ed("components/SoldOutToggle.tsx", NC[0:2], 1, 1010, 230, 814, 22)
o.append(e1.html())
o.append(e1.boxw(2, 0, "useOptimistic", ERRC))
o.append(tag(1010, e1.top + e1.h + 40, "첫 줄에 \"use client\"가 없어요", ERRC, 2, 26, lead=False))
e2 = ed("components/SoldOutToggle.tsx", FL[0:3], 1, 1010, e1.top + e1.h + 110, 814, 22)
o.append(e2.html().replace("<div style=\"position:absolute", "<div" + rise(3) + " style=\"position:absolute", 1))
o.append(e2.tint(3, 0, 1, GR, 0.35))
o.append(tag(1010, e2.top + e2.h + 40, "고친 모양", GR, 3, 26, lead=False))
o.append(why("useOptimistic과 useTransition은 브라우저에서 도는 훅이라 Client Component에서만 써요", 4))
W("er1", o, "SoldOutToggle.tsx 맨 위의 \"use client\"를 지우고 /admin을 열었더니 개발 서버가 Build Error 화면을 띄웠어요. You're importing a module that depends on `useOptimistic` into a React Server Component module이에요. \"use client\"가 없으면 이 파일은 서버 컴포넌트가 되는데, useOptimistic, useState, useTransition은 브라우저에서 화면을 다시 그리는 훅이라 서버 컴포넌트에서는 쓸 수 없어요. 터미널에도 같은 오류가 세 훅마다 찍혀요. 첫 줄에 \"use client\";를 다시 쓰면 돼요." + OVL + EDIT)

# er2: importing the data file into the button
o = [sec("er2")] + head(P7, "버튼에서 data/menus.ts를 바로 부르면 build가 막혀요")
im, ih = ovl_img("direct", 96, 196, 860, 98, 512, rise(1))
o.append(im)
DR = F("direct:components/SoldOutToggle.tsx")
e1 = ed("components/SoldOutToggle.tsx", DR[3:4], 4, 1010, 210, 814, 19)
o.append(e1.html())
o.append(e1.tint(2, 0, 1, ERRC, 0.35))
DL = SC["direct"]["dev"]
L1 = next(l for l in DL.split("\n") if 'depends on "cacheLife"' in l).strip()
L2 = next(l for l in DL.split("\n") if "does not support external modules" in l).strip()
tt_, th_, tl_ = term(1010, e1.top + e1.h + 30, 814, trunc([("err", L1), ("err", L2.lstrip("- "))], 814, 17), 17, "터미널 · npm run dev", rise(3))
o.append(tt_)
o.append(tag(1010, e1.top + e1.h + 30 + th_ + 40, "파일을 읽는 코드가 브라우저로 가려 했어요", ERRC, 3, 24, lead=False, w=814))
e2 = ed("components/SoldOutToggle.tsx", FL[3:4], 4, 1010, e1.top + e1.h + 30 + th_ + 100, 814, 19)
o.append(e2.html().replace("<div style=\"position:absolute", "<div" + rise(4) + " style=\"position:absolute", 1))
o.append(e2.tint(4, 0, 1, GR, 0.35))
o.append(tag(1010, e2.top + e2.h + 40, "Server Action을 import해요", GR, 4, 24, lead=False))
o.append(why("\"use server\" 파일의 함수만 버튼에서 불러도 서버에서 실행돼요", 5))
W("er2", o, "버튼 파일이 Server Action 대신 data/menus.ts의 toggleMenuSoldOut을 바로 import하면 어떻게 될까요? \"use client\" 파일이 import한 파일은 모두 브라우저로 가는 코드가 돼요. 그래서 data/menus.ts의 \"use cache\", cacheLife, cacheTag, node:fs/promises가 브라우저 쪽에 들어가려다 막혀요. 화면에는 It is not allowed to define inline \"use cache\" annotated functions in Client Components가 뜨고, 터미널에는 cacheLife와 cacheTag 오류, node:fs/promises를 넣을 수 없다는 오류가 이어져요. 버튼에서는 \"use server\" 파일의 toggleSoldOut을 import해요. 그러면 브라우저에는 서버로 요청을 보내는 작은 함수만 가요." + OVL + TERM)

# er3: the server's error text disappears in production
o = [sec("er3")] + head(P7, "서버 오류 글을 그대로 보여 주면, 배포한 뒤에는 사라져요")
MS = F("msg:components/SoldOutToggle.tsx")
c0 = idx(MS, "} catch (e)")
e1 = ed("components/SoldOutToggle.tsx", MS[c0:c0 + 2], c0 + 1, 96, 196, 1000, 22)
o.append(e1.html())
o.append(e1.boxw(1, 1, "(e as Error).message", ERRC))
CW = 840
YC = 196 + e1.h + 40
h_, hdv = frame(96, YC, CW, "msgdev_1", 1, "npm run dev", SRV, 2, x1=720)
o.append(h_)
h_, hpr = frame(984, YC, CW, "msgprod_1", 1, "next build 뒤 next start", ERRC, 3, x1=720, extra=32)
o.append(h_)
CH = max(hdv, hpr)
RD, RP = req("msgdev"), req("msgprod")
dl = next(l for l in unmoji(RD["resp"]).split("\n") if l.startswith("1:E"))
pl_ = next(l for l in unmoji(RP["resp"]).split("\n") if l.startswith("1:E"))
TY = 196 + e1.h + 40 + CH + 40
tt_, th_, tl_ = term(96, TY, 1728, trunc([("out", "dev 응답   " + dl[:dl.index(',"stack"')] + ",…}"), ("err", "운영 응답  " + pl_)], 1728, 22), 22, "응답 본문 (Network 탭에서 옮겨 적음)", rise(4))
o.append(tt_)
o.append(why("배포한 서버는 서버 오류 글을 브라우저로 보내지 않아요", 5))
W("er3", o, "catch에서 서버가 던진 오류 글(e.message)을 그대로 보여 주면 어떻게 될까요? npm run dev에서는 일부러 낸 저장 실패예요가 그대로 떠요. 같은 코드를 next build로 만들고 next start로 띄운 운영 서버에서는 응답에 digest 번호만 오고, 화면에는 Minified React error #441이라는 영어 문장이 떠요. 운영 서버는 서버 오류의 글을 브라우저로 보내지 않아서 비밀번호나 파일 경로 같은 것이 새지 않게 막아요. 사장님에게 보여 줄 안내는 catch에서 우리가 정한 문장으로 써요." + SHOT + " 운영 화면은 next build 뒤 next start로 띄워서 찍었어요." + NET)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P8, "그사이 지워진 메뉴를 누르면, 버튼이 돌아오고 안내가 떠요")
G0, G1, G2 = ev_t("gone", 0), ev_t("gone", 1), ev_t("gone", 2)
FW = 900
h_, hh = frame(96, 200, FW, "gone_0", 4, "누르기 전 · 다른 창에서 시즌 메뉴를 지웠어요", INK, None, x1=584)
o.append(h_)
h_, hh2 = frame(96, 200 + hh + 30, FW, "gone_1", 4, f"1.50초 · {sec_(G0)}에 품절로 바뀌었다가 {sec_(G2)}에 돌아왔어요", ERRC, 1, x1=584)
o.append(h_)
GL = dev("gone")
kd = next(k for k, l in enumerate(GL) if "digest" in l)
GS = GL[:3] + ["  … (코드 여섯 줄)"] + GL[kd:]
rows = rows_of(GS)
rows[3] = ("dim", rows[3][1])
TY = 200 + hh + 30 + hh2 + 40
tt_, th_, tl_ = term(96, TY, 900, trunc(rows, 900, 19), 19, "터미널 · npm run dev", rise(2))
o.append(tt_)
o.append(tint(3, 112, tl_(1) - 14, 868, 28, "#FF7B72", 0.18))
JG = [l.replace(' , "image": "/images/americano.jpg"}', ' … }').replace(' , "image": "/images/latte.jpg"}', ' … }').replace(' , "image": "/images/mocha.jpg"}', ' … }').replace(' , "image": "/images/greentea.jpg"}', ' … }') for l in F("data/menus.json")]
e2 = Ed(1040, 200, 784, JG, fname="menus.json", fs=16, path="next-cafe › data", attrs=rise(4))
o.append(e2.html())
o.append(tag(1040, e2.top + e2.h + 44, "99번은 이미 없어요", FILEC, 4, 26, lead=False))
o.append(note(1040, e2.top + e2.h + 100, 784, "새로고침하면 지금 목록이 보여요.", SUB, 26, rise(5)))
W("rt1", o, "관리 화면을 열어 둔 사이 다른 창에서 시즌 메뉴(99번)를 지웠다고 해 봐요. 내 화면에는 아직 시즌 메뉴가 판매 중으로 남아 있어요. 그걸 누르면 " + f"{sec_(G0)}에 품절로 먼저 바뀌고, 서버의 toggleMenuSoldOut이 없는 메뉴예요: 99 오류를 던져 POST /admin 500이 돼요. {sec_(G2)}에 버튼이 판매 중으로 돌아오고 서버에 저장하지 못해서 되돌렸어요가 떠요. 5파트에서 일부러 만든 실패와 같은 길이에요. 새로고침하면 시즌 메뉴가 빠진 지금 목록이 보여요. menus.json을 편집기에서 지웠다면 서버에 옛 목록의 메모가 남아 있어요. 그때는 /api/revalidate/menus를 먼저 열고 새로고침해요. 이 장면은 지연 줄을 지운 끝 모양에서 찍었어요. 터미널 가운데 코드 여섯 줄은 슬라이드에서만 줄였어요." + SHOT + TERM)

# rt2: the customer's page
o = [sec("rt2")] + head(P8, "모카를 품절로 바꾸면, 손님 /menu에도 바로 보여요")
M0, M1 = ev_t("mocha", 0), ev_t("mocha", 1)
h_, hh = frame(96, 210, 900, "mocha_1", 2, f"관리 화면 · {sec_(M0)}에 품절, {sec_(M1)}에 저장 끝", OPT, 1)
o.append(h_)
ML = dev("mocha", "POST /admin", "GET /menu", drop=("[browser]", "Read more", "GET /admin"))
tt_, th_, tl_ = termw(96, 210 + hh + 50, 900, ML, 20, attrs=rise(2))
o.append(tt_)
pl = next(k for k, l in enumerate(ML) if "POST /admin" in l)
xw = word_x(96, ML[pl], "61ms", 20)
o.append(box(3, xw - 6, tl_(pl) - 16, tw("61ms", 20) + 12, 32, SRV, 4, 8))
o.append(tag(96, 210 + hh + 50 + th_ + 40, "지연 줄을 지우면 금방 끝나요", SRV, 3, 26, lead=False))
mw = 680
mh = int(mw * 980 / 1360)
bm = f'<div{rise(4)} style="position:absolute;left:1144px;top:210px;width:{mw}px;height:{mh + BAR}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
bm += (f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
       + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
       + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", "localhost:3000/menu") + '</div>')
bm += f'<img src="{img_uri(os.path.join(SHOTS, "mocha_menu.png"))}" style="position:absolute;left:0;top:{BAR}px;width:{mw}px;height:{mh}px"></div>'
o.append(bm)
o.append(tag(1144, 210 + BAR + mh + 44, "새로고침하면 품절과 오늘은 품절이에요", FILEC, 4, 26, lead=False, w=680))
o.append(why("updateTag(\"menus\")가 getMenus()의 캐시를 지워서 /menu도 새로 읽어요", 5))
W("rt2", o, "실습 확인이 끝나면 throw 줄, 지연 줄, console.log 두 줄을 지워 처음 모양으로 돌려요. 그다음 모카를 눌러 봤어요. " + f"{sec_(M0)}에 품절로 바뀌고 {sec_(M1)}에 저장하는 중이 사라졌어요. 터미널에는 POST /admin 200 in 61ms가 찍혀요. 손님용 /menu를 새로고침하면 모카 카드에도 품절과 오늘은 품절이에요가 보여요. toggleSoldOut의 updateTag(\"menus\")가 getMenus()의 캐시를 지웠기 때문이에요(7강, 11강). 오른쪽은 그때 /menu에서 모카 카드만 찍은 화면이에요." + SHOT + TERM)

# rt3: why bother at 61 ms
o = [sec("rt3")] + head(P8, "지연을 빼면 61ms인데, 그래도 먼저 보여 주는 까닭")
S0, S1 = ev_t("slownet", 0), ev_t("slownet", 1)
O0, O1 = ev_t("opt", 0), ev_t("opt", 1)
CASES = [("내 컴퓨터", "지연 줄 없음", M0, M1, SRV), ("느린 네트워크", "요청마다 0.6초 늦게", S0, S1, OR), ("느린 서버", "실습의 2초 지연", O0, O1, ERRC)]
for k, (t1, t2, a, b, c) in enumerate(CASES):
    x = 96 + k * 590
    o.append(p(f"position:absolute;left:{x}px;top:210px;font-size:32px;font-weight:900;color:{c}", t1, rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:258px;font-size:24px;color:{SUB}", t2, rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:316px;font-size:24px;font-weight:700;color:{OPT}", "버튼이 바뀐 때", rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:354px;font-size:72px;font-weight:900;line-height:1.45;color:{OPT}", f"{a / 1000:.2f}초", rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:468px;font-size:24px;font-weight:700;color:{PEND}", "저장이 끝난 때", rise(1 + k)))
    o.append(p(f"position:absolute;left:{x}px;top:506px;font-size:72px;font-weight:900;line-height:1.45;color:{PEND}", f"{b / 1000:.2f}초", COUNT(1 + k, 1000)))
h_, hh = frame(96, 660, 820, "slownet_1", 0, "느린 네트워크 · 0.30초", OR, 4)
o.append(h_)
o.append(note(980, 680, 844, "어디서 열든 누른 결과는 바로 보이고, 기다리는 시간은 네트워크와 서버가 정해요. 손님 휴대폰이나 가게 와이파이는 내 컴퓨터보다 느려요.", INK, 28, rise(5)))
W("rt3", o, "지연 줄을 지운 내 컴퓨터에서는 저장까지 " + f"{M1 / 1000:.2f}초라 차이가 잘 안 느껴져요. 그래도 먼저 보여 주는 까닭은 기다리는 시간을 내가 정할 수 없기 때문이에요. 브라우저 쪽에서만 요청마다 0.6초를 늦춰 보니 버튼은 {S0 / 1000:.2f}초에 바뀌고 저장은 {S1 / 1000:.2f}초에 끝났어요. 실습의 2초 서버에서는 {O0 / 1000:.2f}초와 {O1 / 1000:.2f}초였어요. 어느 쪽이든 누른 결과는 바로 보이고, 기다리는 시간은 네트워크와 서버가 정해요. 0.6초 지연은 Chromium의 네트워크 설정을 이 데모 스크립트에서만 바꾼 것이고 실습 코드에는 없어요. 서버 로그는 POST /admin 200 in 29ms였어요." + SHOT)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지나 장면이 보이면 여기를 봐요")
TR = [("눌러도 2초 동안 그대로 (POST … in 2.3s)", "버튼이 props만 그려요", "useOptimistic으로 먼저 그려요"),
      ("두 번 눌렀더니 처음 값으로", "서버가 두 번 다 저장했어요", "optimisticSoldOut을 뒤집어요"),
      ("depends on `useOptimistic` … Server Component", "\"use client\"가 없어요", "첫 줄에 \"use client\";"),
      ("inline \"use cache\" … in Client Components", "버튼이 data/menus.ts를 import", "actions.ts의 toggleSoldOut을"),
      ("node:fs/promises … external modules", "같은 원인이에요", "위와 같아요"),
      ("⨯ Error … POST /admin 500", "Server Action이 throw했어요", "catch에서 안내, 버튼은 돌아와요"),
      ("Minified React error #441", "운영 서버는 오류 글을 안 보내요", "catch에서 정한 문장을 띄워요")]
rows_ = []
for a_, b_, c_ in TR:
    rows_.append(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:720px;font-family:{MONO};font-size:22px;font-weight:700;color:{ERRC};word-break:break-word;padding-right:20px;box-sizing:border-box", e(a_))
                 + p(f"width:500px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "품절 버튼을 만들다 막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 둘은 1파트와 4파트, 가운데 셋은 7파트, 아래 둘은 5파트와 7파트에서 본 장면이에요. 그사이 지워진 메뉴를 눌렀을 때의 없는 메뉴예요: 99도 500과 같은 길로 버튼이 돌아와요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("폼 없이 버튼에서 저장해요", "onClick에서 Server Action", "toggleSoldOut(id)", SRV),
       ("기다리는 중이라고 알려요", "useTransition", "isPending → 저장하는 중", PEND),
       ("누른 결과를 먼저 보여요", "useOptimistic", "transition 안에서 set", OPT),
       ("두 번 누를 때도 맞게", "보이는 값을 뒤집기", "!optimisticSoldOut", OPT),
       ("실패를 알려요", "try와 catch", "우리가 정한 안내 문장", ERRC),
       ("입력 칸이 있는 폼이면", "12강의 useActionState", "useFormStatus와 함께", FORMC)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:560px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 폼이 없는 버튼에서는 onClick에서 Server Action을 함수처럼 불러요. 기다리는 중이라는 표시는 useTransition의 isPending으로, 누른 결과는 useOptimistic으로 먼저 보여 줘요. 두 번 누를 때는 지금 보이는 값을 뒤집어야 누른 대로 보여요. 실패하면 버튼은 저절로 돌아오니, catch에서 안내 문장만 넣어요. 입력 칸이 있는 폼이면 12강의 useActionState와 useFormStatus를 써요. TanStack Query의 낙관적 업데이트는 18강에서 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "품절 버튼 끝 모양의 뼈대")
SKEL = ['"use client";',
        'const [optimisticSoldOut, setOptimisticSoldOut] = useOptimistic(soldOut);',
        'const [isPending, startTransition] = useTransition();',
        '',
        'function toggle() {',
        '  setError("");',
        '  startTransition(async () => {',
        '    setOptimisticSoldOut(!optimisticSoldOut);',
        '    try {',
        '      await toggleSoldOut(id);',
        '    } catch {',
        '      setError("서버에 저장하지 못해서 되돌렸어요");',
        '    }',
        '  });',
        '}']
o.append(p(f"position:absolute;left:96px;top:196px;width:1040px;padding:26px 30px;box-sizing:border-box;border-radius:16px;background:#F6F5F1;font-family:{MONO};font-size:21px;line-height:1.6;white-space:pre", light("\n".join(SKEL))))
CB = [("Server Action", "\"use server\" 파일 · id 하나 · updateTag(\"menus\")"),
      ("버튼 파일", "\"use client\" · actions.ts에서 import"),
      ("기다리는 표시", "{isPending && <span>저장하는 중</span>}"),
      ("먼저 그리기", "optimisticSoldOut으로 글자와 색"),
      ("하지 않기", "transition 밖에서 set\n!soldOut 뒤집기\ne.message 그대로 보여 주기")]
y = 196
for a_, b_ in CB:
    hh = 50 + 34 * (b_.count("\n") + 1)
    o.append(f'<div style="position:absolute;left:1180px;top:{y}px;width:644px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:180px;flex:none;font-size:22px;font-weight:700;color:{SUB}", e(a_))
             + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:34px;color:{RED if a_ == '하지 않기' else INK};white-space:pre-wrap;word-break:keep-all", e(b_)) + '</div>')
    y += hh
W("cheatsheet", o, "끝 모양 버튼의 뼈대와 기억할 것을 한 장에 모았어요. 왼쪽은 SoldOutToggle의 toggle 함수까지예요. 오른쪽은 파일마다 지킬 것과 하지 말아야 할 세 가지예요. transition 밖에서 set하지 않고, props인 soldOut을 뒤집지 않고, 서버 오류 글을 그대로 보여 주지 않아요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SRV, "가장 작은 예제", "min1", "min3"), ("Clock", PEND, "하나씩 보기: useTransition", "tr1", "tr4"),
         ("Star", OPT, "먼저 보여 주기: useOptimistic", "op1", "op5"), ("Warning", ERRC, "실패하면 되돌리기", "fail1", "fail3"), ("Activity", FORMC, "비교하기", "cmp1", "cmp3"),
         ("Wrench", RED, "오류와 함정", "er1", "er3"), ("Users", FILEC, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "why3", "big", "min1", "min2", "min3", "tr1", "tr2", "tr3", "tr4", "op1", "op2", "op3", "op4", "op5",
        "fail1", "fail2", "fail3", "cmp1", "cmp2", "cmp3", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:64px;font-size:64px;font-weight:700;line-height:1.35;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 12강의 품절 글자를 버튼으로 바꾸면 생기는 답답함과 큰 그림이에요. 2파트는 onClick에서 Server Action을 부르는 가장 작은 버튼과 서버 로그, 응답을 봐요. 3파트는 useTransition으로 저장하는 중을 띄우고, 4파트는 useOptimistic으로 누른 결과를 먼저 보여 줘요. 5파트는 일부러 실패를 만들어 버튼이 돌아오는 것을 봐요. 6파트는 12강의 폼과 비교하고, 7파트는 자주 나는 오류 셋, 8파트는 지워진 메뉴, 손님 화면, 빠른 서버에서도 쓰는 까닭이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "낙관적 업데이트 (useOptimistic)", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
