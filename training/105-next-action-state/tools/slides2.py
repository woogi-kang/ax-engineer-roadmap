# Slides of deck 105, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8 = "5. 제출 중 버튼 막기", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"
WAIT = "await new Promise((resolve) => setTimeout(resolve, 2000));"

# =====================================================================================================================
# Part 5: block the button while sending
# =====================================================================================================================
o = [sec("double")] + head(P5, "보내는 동안 한 번 더 누르면 같은 메뉴가 두 번 저장돼요")
bd = Browser(96, 196, 780, "s104_double", ADMIN, h_css=hcss("s104_double", 20))
o.append(bd.html())
r1, r2 = el("s104_double", "li", "바닐라라떼", 0), el("s104_double", "li", "바닐라라떼", 1)
o.append(box(2, *bd.rect([r1[0], r1[1], r1[2], r2[1] + r2[3] - r1[1]], 6), ERRC, 5, 10))
DL = devlines(RES["doubleLog"], ("POST /admin", "└─ ƒ createMenu"))
drow = rows_of(DL)
td, tdh, tdl = term(920, 196, 904, trunc(drow, 904, 19), 19, "npm run dev", rise(1))
o.append(td)
o.append(tint(1, 936, tdl(0) - 15, 872, 30, "#E3B341", 0.22))
o.append(tint(1, 936, tdl(2) - 15, 872, 30, "#E3B341", 0.22))
o.append(tag(920, 196 + tdh + 44, "2초 걸리는 액션이 두 번 돌았어요", AC, 1, 27, lead=False))
o.append(light_card(920, 196 + tdh + 100, 904, WAIT, 21, fade(1), "actions.ts 맨 앞에 잠깐 넣은 줄"))
o.append(tag(96, 196 + bd.h + 46, "104의 버튼은 보내는 중에도 그대로 눌려요", ERRC, 2, 28, lead=False))
W("double", o, "보내는 데 시간이 걸리면 어떻게 될까요? 104 액션 맨 앞에 2초 기다리는 줄을 잠깐 넣고, 메뉴 추가를 빠르게 두 번 눌러요. 104의 버튼은 보내는 동안에도 그대로 눌리니 POST가 두 번 가고, 액션도 두 번 돌아요. 목록에 바닐라라떼가 두 줄 생겨요. 손님이 많은 가게에서 느린 와이파이로 누르면 실제로 생기는 일이에요. 그래서 보내는 동안은 버튼을 막아요. 다음 장에서 막는 버튼을 만들어요. 확인했으면 두 번째 바닐라라떼는 menus.json에서 지워요." + TERM + " 샌드박스에서만 나는 글꼴 경고 줄은 뺐어요." + SHOT + PORTN)

o = [sec("submit")] + head(P5, "useFormStatus로 보내는 동안 버튼을 막는 SubmitButton을 만들어요")
es_ = ed("final", SB, left=96, top=196, w=1000, fs=24)
o.append(es_.html())
L_IM = es_.find("react-dom")
o.append(es_.boxw(1, L_IM, '"react-dom"', FC))
o.append(tag(96, 196 + es_.h + 40, "react가 아니라 react-dom에서 가져와요", FC, 1, 26, lead=False))
L_US = es_.find("useFormStatus();")
o.append(es_.lsp(2, L_US, 1, AC))
L_DI = es_.find("disabled={pending}")
o.append(es_.lsp(3, L_DI, 4, AC))
o.append(lspot_off(4))
CY = 196
BX, BW = 1140, 684
bp = Browser(BX, CY, BW, "slow_pending", ADMIN, h_css=66, y0=152, attrs=rise(4), css_w=600)
o.append(bp.html())
o.append(box(4, *bp.rect(el("slow_pending", "button"), 6), AC, 5, 8))
o.append(tag(BX, CY + bp.h + 36, "보내는 2초 동안: 회색, 눌리지 않아요", AC, 4, 25, lead=False))
bdn = Browser(BX, CY + bp.h + 86, BW, "slow_done", ADMIN, h_css=100, y0=152, attrs=rise(5), css_w=600)
o.append(bdn.html())
o.append(tag(BX, CY + bp.h + 86 + bdn.h + 36, "끝나면 다시 메뉴 추가", FC, 5, 25, lead=False))
o.append(light_card(BX, CY + bp.h + 86 + bdn.h + 80, BW, "<form action={formAction}>\n  …\n  <SubmitButton />", 22, fade(5), "MenuForm.tsx · form 안에 둬요"))
o.append(why("버튼만 보내는 중인지 알면 되니 form 상태를 읽는 훅을 버튼 컴포넌트에서 불러요", 5))
W("submit", o, "버튼을 components/SubmitButton.tsx로 나눠요. 이 파일도 훅을 쓰니 'use client'로 시작해요. useFormStatus는 react가 아니라 react-dom에서 가져와요. 부르면 pending을 꺼낼 수 있는데, 자기를 감싼 form이 보내는 중이면 true예요. 버튼의 disabled에 pending을 넣고, 글자도 추가하는 중...으로 바꿔요. disabled:bg-gray-400은 막힌 동안 버튼을 회색으로 칠하는 Tailwind 클래스예요. MenuForm에서는 원래 버튼 자리에 SubmitButton을 둬요. 2초 기다리기를 넣고 누르면 버튼이 회색으로 바뀌고 눌리지 않아요. 끝나면 메시지가 뜨고 버튼이 돌아와요. 확인했으면 기다리기 줄은 지워요." + PRET + SHOT + " 오른쪽 아래 코드는 form 안의 다른 줄을 …로 줄였어요." + PORTN)

o = [sec("child")] + head(P5, "useFormStatus는 감싼 form만 봐서 버튼을 form 안에 둬요")
OX, OY, OW, OH = 96, 210, 1080, 690
o.append(f'<div style="position:absolute;left:{OX}px;top:{OY}px;width:{OW}px;height:{OH}px;box-sizing:border-box;border-radius:20px;border:4px solid {FC};background:#FFFFFF"></div>')
o.append(head_lab(OX + 34, OY + 26, "MenuForm", FC))
o.append(mono_line(OX + 34, OY + 80, "useActionState(createMenu, initialState)", STC, 24))
FX, FY, FW, FH = OX + 60, OY + 160, OW - 120, 480
o.append(f'<div{rise(1)} style="position:absolute;left:{FX}px;top:{FY}px;width:{FW}px;height:{FH}px;box-sizing:border-box;border-radius:16px;border:4px dashed {AC};background:#FFF8EC"></div>')
o.append(mono_line(FX + 30, FY + 24, "<form action={formAction}>", AC, 26, fade(1)))
o.append(p(f"position:absolute;left:{FX + 30}px;top:{FY + 100}px;width:300px;height:60px;box-sizing:border-box;border-radius:10px;border:2px solid {LINE};background:#FFFFFF;padding:0 16px;font-size:24px;line-height:56px;color:{GRAY}", "메뉴 이름", fade(1)))
o.append(p(f"position:absolute;left:{FX + 350}px;top:{FY + 100}px;width:200px;height:60px;box-sizing:border-box;border-radius:10px;border:2px solid {LINE};background:#FFFFFF;padding:0 16px;font-size:24px;line-height:56px;color:{GRAY}", "가격", fade(1)))
SX_, SY_, SW_, SH_ = FX + 30, FY + 210, FW - 60, 230
o.append(f'<div{rise(2)} id="sbox" style="position:absolute;left:{SX_}px;top:{SY_}px;width:{SW_}px;height:{SH_}px;box-sizing:border-box;border-radius:14px;border:4px solid {FC};background:#EEF3FF"></div>')
o.append(head_lab(SX_ + 26, SY_ + 22, "<SubmitButton />", FC, fade(2)))
o.append(mono_line(SX_ + 26, SY_ + 86, "const { pending } = useFormStatus();", AC, 24, fade(2)))
o.append(p(f"position:absolute;left:{SX_ + 26}px;top:{SY_ + 146}px;width:220px;height:56px;border-radius:10px;background:#9CA3AF;font-size:22px;font-weight:900;line-height:56px;text-align:center;color:#FFFFFF", "추가하는 중...", fade(2)))
o.append(arrow(SX_ + SW_ - 120, SY_ + 10, SX_ + SW_ - 120, FY + 40, AC, 3, 5, 18))
o.append(label(SX_ + SW_ - 120, FY + 160, "위쪽 form을 봐요", AC, 3, 24, mono=False, bg="#FFF8EC"))
RX2 = 1230
o.append(head_lab(RX2, 210, "MenuForm에서 바로 부르면", ERRC, fade(4)))
o.append(light_card(RX2, 262, 594, "const { pending } = useFormStatus();\n…\nreturn <form action={formAction}>…", 20, fade(4)))
o.append(p(f"position:absolute;left:{RX2}px;top:450px;width:594px;font-size:27px;font-weight:700;line-height:1.5;color:{ERRC};word-break:keep-all", "이 form은 MenuForm이 그리는 아래쪽이에요. 위에는 form이 없어서 pending이 늘 false예요", fade(4)))
o.append(p(f"position:absolute;left:{RX2}px;top:640px;width:594px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "같은 컴포넌트에서 막고 싶으면 useActionState의 셋째 값 pending을 써요", fade(5)))
o.append(mono_line(RX2, 760, "const [state, formAction, pending]", STC, 24, fade(5)))
W("child", o, "왜 버튼을 따로 떼어야 할까요? useFormStatus는 자기를 그리는 컴포넌트보다 위쪽에 있는 form을 찾아서 그 상태를 알려 줘요. SubmitButton은 MenuForm이 그린 form 안에 있으니, 위를 올려다보면 form이 있어요. 그래서 보내는 동안 pending이 true가 돼요. 반대로 MenuForm에서 바로 useFormStatus를 부르면, form은 MenuForm이 return으로 그리는 아래쪽이에요. 위에는 form이 없으니 pending이 늘 false예요. 오류도 나지 않아서 알아채기 어려워요. 7파트에서 실제로 확인해요. 같은 컴포넌트 안에서 막고 싶다면 2파트에서 쓴 useActionState의 셋째 값 pending을 쓰면 돼요. 이 그림은 컴포넌트가 겹친 모양을 설명하려고 그린 그림이에요.")

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "104 폼과 105 폼을 나란히 놓아 봐요")
CMP = [("폼이 있는 곳", "app/admin/page.tsx (서버)", "MenuForm.tsx ('use client')"),
       ("액션 모양", "createMenu(formData)", "createMenu(prevState, formData)"),
       ("돌려주는 값", "없음", "{ message, errors?, values? }"),
       ("값 검사", "브라우저 required뿐", "서버에서 Zod safeParse"),
       ("결과 알림", "목록이 바뀌는 것뿐", "메시지와 칸 아래 오류"),
       ("보내는 중 버튼", "그대로 눌려요", "useFormStatus로 막아요"),
       ("JS 없을 때 숨은 칸", "$ACTION_ID_… 한 칸", "$ACTION_REF_1 등 네 칸")]
rows_ = [f'<div style="height:72px;display:flex;flex-direction:row;align-items:center;background:#EFECE4">'
         + p(f"width:400px;padding-left:24px;font-size:26px;font-weight:700;color:{SUB}", "")
         + p(f"width:620px;font-size:30px;font-weight:900;color:{GRAY}", "104") + p(f"flex:1;font-size:30px;font-weight:900;color:{FC}", "105") + '</div>']
for k, (a_, b_, c_) in enumerate(CMP):
    rows_.append(f'<div style="height:94px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:400px;padding-left:24px;font-size:27px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:620px;font-family:{SANS if re.search('[가-힣]', b_) else MONO};font-size:{26 if re.search('[가-힣]', b_) else 24}px;color:{GRAY}", e(b_))
                 + p(f"flex:1;font-family:{SANS if re.search('[가-힣]', c_) else MONO};font-size:{26 if re.search('[가-힣]', c_) else 24}px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tint(2, 1104, 196 + 72 + 3 * 96 + 2, 720, 94, ZC, 0.14))
o.append(tag(96, 196 + 72 + 7 * 96 + 50, "가장 큰 차이는 값 검사가 서버로 옮겨 간 거예요", ZC, 2, 28, lead=False))
W("cmp1", o, "104와 105를 나란히 놓았어요. 폼은 서버 컴포넌트인 page.tsx에서 'use client'의 MenuForm으로 옮겼어요. 액션은 prevState를 하나 더 받고, 결과를 돌려줘요. 검사는 브라우저의 required에서 서버의 Zod로 옮겼고, 결과는 메시지와 칸 아래 오류로 보여요. 버튼은 보내는 동안 막혀요. JS 없이 보낼 때 실리는 숨은 칸도 useActionState 모양의 네 칸으로 바뀌었어요. 이 가운데 가장 중요한 줄은 값 검사예요. 서버에서 검사해야 curl 같은 요청도 막을 수 있어요.")

o = [sec("cmp2")] + head(P6, "검사는 두 곳, pending은 두 가지예요")
HX = [96, 980]
CW = 844
o.append(head_lab(96, 196, "검사하는 곳", INK))
o.append(card(HX[0], 246, CW, 290, p(f"font-size:30px;font-weight:900;color:{FC}", "브라우저 · required, type=\"number\"") + p(f"margin-top:16px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "보내기 전에 바로 알려 줘서 빨라요") + p(f"margin-top:8px;font-size:26px;line-height:1.5;color:{ERRC};word-break:keep-all", "curl이나 JS 없는 요청은 거치지 않아요"), 1, FC))
o.append(card(HX[1], 246, CW, 290, p(f"font-size:30px;font-weight:900;color:{ZC}", "서버 · Zod safeParse") + p(f"margin-top:16px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "어떤 길로 와도 반드시 거쳐요") + p(f"margin-top:8px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "다녀와야 해서 조금 늦게 알려요. 저장은 여기서 막아요"), 2, ZC))
o.append(head_lab(96, 590, "pending", INK, fade(3)))
o.append(card(HX[0], 640, CW, 290, p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{STC}", "useActionState의 셋째 값") + p(f"margin-top:16px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "form을 그리는 컴포넌트(MenuForm)에서 써요") + p(f"margin-top:8px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "그 액션이 도는 동안 true"), 3, STC))
o.append(card(HX[1], 640, CW, 290, p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{AC}", "useFormStatus().pending") + p(f"margin-top:16px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "form 안의 자식 컴포넌트(SubmitButton)에서 써요") + p(f"margin-top:8px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "감싼 form이 보내는 동안 true"), 4, AC))
W("cmp2", o, "검사는 두 곳에서 할 수 있어요. 브라우저의 required와 type=number는 보내기 전에 바로 알려 줘서 편해요. 하지만 curl이나 JS 없는 요청은 이 검사를 거치지 않아요. 서버의 Zod 검사는 어떤 길로 와도 반드시 거쳐요. 그래서 저장을 막는 검사는 서버에 두고, 브라우저 검사는 편의로 더해요. 오늘은 서버 검사를 눈으로 보려고 브라우저 검사를 뺐어요. pending도 두 가지예요. useActionState의 셋째 값은 form을 그리는 컴포넌트에서 쓰고, useFormStatus의 pending은 form 안의 자식 컴포넌트에서 써요. 버튼을 다른 화면에서도 다시 쓰려면 SubmitButton처럼 나누는 쪽이 편해요.")

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P7, "액션 모양이 그대로면 TS2769, 돌리면 formData.get 오류가 나요")
OL = F("oldsig", MF)
i_h = next(i for i, l in enumerate(OL) if "useActionState(createMenu" in l)
eo = ed("oldsig", MF, left=96, top=196, w=1728, fs=24, a=i_h, b=i_h + 1, squig={0: "createMenu"})
o.append(eo.html())
eo2 = ed("oldsig", A2, left=96, top=196 + eo.h + 24, w=860, fs=21, a=9, b=12)
o.append(eo2.html())
o.append(eo2.boxw(1, 0, "createMenu(formData: FormData)", ERRC, pad=7))
BO = RES["buildOld"]["out"].split("\n")
i_e = next(i for i, l in enumerate(BO) if "error TS2769" in l)
msg = [BO[i_e].split(": ", 1)[1], "  … Types of parameters 'formData' and 'state' are incompatible.", "    Type 'MenuFormState' is missing the following properties", "    from type 'FormData': append, delete, get, getAll, and 7 more."]
o.append(hover(990, 196 + eo.h + 24, 834, "\n".join(msg), "ts(2769) · " + BO[i_e].split(":")[0], 2, 19))
OSL = devlines(RES["oldsigLog"], ("⨯ TypeError", "at createMenu (app", "POST /admin 500", "createMenu({"))
OSL = list(dict.fromkeys(OSL))
orow = rows_of(OSL)
TY1 = 196 + eo.h + 24 + 240
to_, toh_, tol_ = term(96, TY1, 1728, trunc(orow, 1728, 21), 21, "npm run dev", rise(3))
o.append(to_)
o.append(tag(96, TY1 + toh_ + 40, "첫째 칸에 지난번 state가 들어와서 get이 없어요", ERRC, 3, 26, lead=False))
o.append(tag(96, TY1 + toh_ + 88, "createMenu(prevState, formData)로 바꿔요", OKC, 4, 26, lead=False))
W("er1", o, "useActionState에 104 모양의 createMenu(formData)를 그대로 넘기면 어떻게 될까요? VS Code와 npm run build는 TS2769로 알려 줘요. useActionState는 첫째 칸에 state를 넣어 부르는데, 액션의 첫째 칸은 FormData라서 모양이 안 맞는다는 뜻이에요. 타입 오류를 무시하고 dev에서 눌러 보면 서버 터미널에 TypeError: formData.get is not a function이 찍히고 POST가 500이 돼요. 첫째 칸 formData에 실제로는 지난번 state 객체가 들어왔기 때문이에요. 브라우저에는 Next.js 오류 화면이 떠요. 액션을 (prevState, formData) 두 칸으로 바꾸면 둘 다 사라져요." + " 말풍선의 메시지는 npm run build가 찍은 실제 TS2769 메시지에서 첫 줄과 마지막 원인 두 줄을 옮겼고, 편집기 모양은 VS Code를 따라 그린 그림이에요." + TERM + " 같은 오류의 코드 조각 줄과 글꼴 경고 줄은 뺐어요.")

o = [sec("er2")] + head(P7, "'use client'를 빠뜨리면 build가 useActionState를 쓸 수 없다고 멈춰요")
en = ed("nouse", MF, left=96, top=196, w=1728, fs=24, a=0, b=4)
o.append(en.html())
o.append(en.boxw(1, 0, 'import { useActionState } from "react";', ERRC))
o.append(tag(96 + en.w - 600, en.cy(0), "", ERRC))
BN = RES["buildNoUse"]["out"].split("\n")
a_ = next(i for i, l in enumerate(BN) if l.startswith("./components/MenuForm.tsx"))
b_ = next(i for i, l in enumerate(BN) if "./app/admin/page.tsx" in l)
NL = [l for l in BN[a_:b_ + 1] if l.strip()]
NL = [("> Build error occurred")] + NL
nrow = []
for l in NL:
    if l.startswith("Error:"):
        cut = l.find(". This API")
        nrow.append(("err", l[:cut + 1]))
        nrow.append(("err", "  " + l[cut + 2:l.find(" To fix")]))
        nrow.append(("err", "  " + l[l.find("To fix"):]))
    else:
        nrow.append(("err" if l.startswith(">") and "Build" in l else ("dim" if l.startswith("    Learn") else "out"), l))
tn, tnh, tnl = term(96, 196 + en.h + 30, 1728, trunc(nrow, 1728, 20), 20, "npm run build", rise(2))
o.append(tn)
ii = [i for i, (k, l) in enumerate(nrow) if "To fix" in l][0]
o.append(tint(3, 112, tnl(ii) - 15, 1696, 30, "#7EE787", 0.18))
o.append(tag(96 + 1728 - 560, en.cy(0) - 2, "첫 줄에 \"use client\"; 가 없어요", ERRC, 1, 26, lead=False))
W("er2", o, "MenuForm.tsx 첫 줄의 'use client'를 빠뜨리면 이 파일은 서버 컴포넌트가 돼요. 서버 컴포넌트에서는 useActionState 같은 훅을 쓸 수 없어서 npm run build가 멈춰요. 메시지는 useActionState에 기대는 모듈을 서버 컴포넌트로 가져왔다고 해요. 어느 파일의 몇째 줄인지와, 파일에 'use client'를 표시하라는 고치는 법까지 알려 줘요. 아래 Import trace는 admin/page.tsx가 이 파일을 가져왔다는 길이에요. 첫 줄에 \"use client\";를 적으면 돼요. dev에서도 같은 내용이 오류 화면에 떠요." + TERM + " 긴 오류 한 줄은 세 줄로 나눠 보여 줘요. 샌드박스에서만 나는 글꼴 오류 덩어리와 아래 at 줄은 뺐어요.")

o = [sec("er3")] + head(P7, "coerce 없는 z.number()와 Zod 3 예제는 Zod 4에서 막혀요")
o.append(head_lab(96, 196, "z.number()만 쓰면", ERRC))
o.append(light_card(96, 246, 844, "price: z.number().int().positive(),", 23, "", "actions.ts · coerce를 뺀 모양"))
nc = RES["zod"]["nocoerce"].strip()
tz1, tz1h, _ = term(96, 420, 844, trunc([("cmd", "node zod-demo.cjs nocoerce"), ("err", nc)], 844, 20), 20, "4500을 넣어도", rise(1))
o.append(tz1)
o.append(tag(96, 420 + tz1h + 44, "폼 값은 늘 글자 \"4500\"이라 막혀요", ERRC, 1, 26, lead=False))
o.append(tag(96, 420 + tz1h + 92, "z.coerce.number()로 바꿔요", OKC, 2, 26, lead=False))
Z3 = RES["zod3"]["src"].rstrip("\n").split("\n")
o.append(head_lab(1000, 196, "Zod 3 예제를 붙이면", ERRC, fade(3)))
ez3 = Ed(1000, 246, 824, Z3, fname="zod-old.ts", fs=21, squig={4: "invalid_type_error"}, path="next-cafe › lib › zod-old.ts", attrs=rise(3))
o.append(ez3.html())
z3m = RES["zod3"]["tsc"]["out"].split("\n")
o.append(hover(1000, 246 + ez3.h + 16, 824, "No overload matches this call.\n'invalid_type_error' does not exist in type\n'$ZodStringParams'.", "ts(2769)", 3, 20))
o.append(tag(1000, 246 + ez3.h + 230, "Zod 4는 { error: \"…\" }로 적어요", OKC, 4, 26, lead=False))
W("er3", o, "Zod에서 자주 만나는 함정 둘이에요. 왼쪽은 coerce를 뺀 z.number()예요. 폼 값은 4500이라고 적어도 글자라서, 숫자를 기다리는 z.number()는 Invalid input: expected number, received string으로 막아요. 어떤 가격을 넣어도 저장이 안 돼요. z.coerce.number()로 바꿔요. 오른쪽은 인터넷에 많은 Zod 3 예제예요. Zod 3은 오류 문구를 invalid_type_error나 required_error로 적었고, 칸별 오류도 error.flatten()으로 꺼냈어요. Zod 4에서는 이 이름이 없어서 TypeScript가 TS2769로 알려 줘요. Zod 4는 { error: \"문구\" }로 적고 z.flattenError()로 꺼내요. 예제를 가져올 때는 package.json의 zod 버전을 먼저 봐요." + " 왼쪽 출력은 zod-demo.cjs의 nocoerce를 실제로 돌린 줄이에요." + TSC + " 시험용 파일 lib/zod-old.ts는 확인한 뒤 지웠어요.")

o = [sec("er4")] + head(P7, "defaultValue가 없으면 오류가 난 뒤 적은 값이 사라져요")
HB4 = 250
bn = Browser(96, 250, 844, "nodefault_err", ADMIN, h_css=190, y0=80, css_w=600)
by_ = Browser(980, 250, 844, "final_case2", ADMIN, h_css=190, y0=80, attrs=rise(3), css_w=600)
o.append(head_lab(96, 196, "defaultValue 없이", ERRC))
o.append(head_lab(980, 196, "defaultValue={state.values?.price}", OKC, fade(3)))
o.append(bn.html())
o.append(by_.html())
o.append(box(1, *bn.rect([40, 164, 374, 42], 3), ERRC, 4, 8))
o.append(tag(96, 250 + bn.h + 40, "바닐라라떼, 사천오백을 보냈는데 칸이 비었어요", ERRC, 1, 26, lead=False))
o.append(card(96, 250 + bn.h + 90, 844, 130, p(f"font-size:27px;line-height:1.5;color:{INK};word-break:keep-all", "React 19는 액션이 끝나면 폼 칸을 처음 값(defaultValue)으로 되돌려요"), 2))
o.append(box(4, *by_.rect([40, 164, 374, 42], 3), OKC, 4, 8))
o.append(tag(980, 250 + by_.h + 40, "오류 때 돌려준 values가 칸에 다시 들어가요", OKC, 4, 26, lead=False))
o.append(light_card(980, 250 + by_.h + 90, 844, "return { message, errors, values };\n<input defaultValue={state.values?.name} />", 22, fade(4)))
W("er4", o, "오류 문구는 떴는데 적은 바닐라라떼와 사천오백이 사라졌어요. React 19는 form의 action이 끝나면 폼 칸을 처음 값, 곧 defaultValue로 되돌려요. 성공했을 때 칸이 비는 것도 이 때문이에요. 그런데 오류일 때 칸이 비면 처음부터 다시 적어야 해서 불편해요. 그래서 액션은 실패할 때 적은 값을 values로 돌려주고, 칸은 defaultValue={state.values?.name}처럼 그 값을 처음 값으로 써요. 그러면 오류 뒤에도 적은 값이 남아요. 성공하면 values를 안 돌려주니 칸이 비어요. values가 없을 때를 위해 물음표를 붙여요." + SHOT + " 왼쪽은 MenuForm에서 defaultValue 두 줄만 뺀 모양이에요." + PORTN)

o = [sec("er5")] + head(P7, "같은 컴포넌트의 useFormStatus는 오류 없이 늘 false예요")
SM = F("same", MF)
i_s1 = next(i for i, l in enumerate(SM) if "const [state" in l)
e5 = ed("same", MF, left=96, top=196, w=1060, fs=22, a=i_s1 - 1, b=i_s1 + 5)
o.append(e5.html())
o.append(e5.boxw(1, e5.find("useFormStatus()"), "useFormStatus()", AC))
i_b = next(i for i, l in enumerate(SM) if "<button disabled" in l)
e5b = ed("same", MF, left=96, top=196 + e5.h + 20, w=1060, fs=22, a=i_b, b=i_b + 1)
o.append(e5b.html())
o.append(e5b.boxw(1, 0, "disabled={pending}", AC))
ts_, tsh_, tsl_ = term(96, 196 + e5.h + e5b.h + 50, 1060, [("cmd", "npx tsc --noEmit"), ("cmd", "echo $?"), ("ok", "0")], 22, "next-cafe", rise(2))
o.append(ts_)
o.append(tag(96, 196 + e5.h + e5b.h + 50 + tsh_ + 40, "타입 오류도 build 오류도 없어요", SUB, 2, 25, lead=False))
b5 = Browser(1200, 196, 624, "same_pending", ADMIN, h_css=66, y0=152, attrs=rise(3), css_w=560)
o.append(b5.html())
o.append(ring(4, *b5.rect(el("same_pending", "button"), 4), ERRC, 5))
o.append(tag(1200, 196 + b5.h + 50, "보내는 2초 동안에도 메뉴 추가", ERRC, 4, 25, lead=False))
o.append(tag(1200, 196 + b5.h + 96, "버튼을 SubmitButton으로 나눠요", OKC, 5, 25, lead=False))
W("er5", o, "5파트의 함정을 직접 확인해요. MenuForm 안에서 useFormStatus를 바로 부르고 버튼의 disabled에 pending을 넣었어요. npx tsc --noEmit은 아무것도 찍지 않고 0으로 끝나요. build도 지나가요. 그런데 2초 기다리기를 넣고 눌러 보면, 보내는 동안에도 버튼이 메뉴 추가 그대로이고 막히지 않아요. useFormStatus가 위쪽의 form을 찾는데, MenuForm 위에는 form이 없기 때문이에요. 오류가 없으니 더 위험해요. 버튼을 SubmitButton으로 나눠 form 안에 두거나, useActionState의 pending을 써요." + PRET + " echo $?는 바로 앞 명령이 끝난 번호를 보여 줘요. 0은 문제없이 끝났다는 뜻이에요. 같은 프로젝트에서 tsc를 돌린 실제 결과예요." + SHOT + " 버튼에는 className이 없어 회색 기본 모양이에요." + PORTN)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
o = [sec("cases")] + head(P8, "빈 이름, 음수, 글자, 소수를 넣으면 칸마다 다른 문구가 떠요")
CS = [("final_case0", "메뉴 이름을"), ("final_case1", "가격은 0원"), ("final_case2", "가격은 숫자로"), ("final_case3", "가격은 원 단위")]
for k, (st, t_) in enumerate(CS):
    x = 96 + (k % 2) * 884
    y = 200 + (k // 2) * 376
    bb_ = Browser(x, y, 844, st, ADMIN, h_css=200, y0=80, attrs=rise(k + 1) if k else "")
    o.append(bb_.html())
    o.append(box(k + 1, *bb_.rect(el(st, "p", t_), 5), ERRC, 4, 8))
o.append(caption(960, "메시지는 모두 \"입력한 내용을 확인해 주세요\"이고, 적은 값은 칸에 그대로 남아요", 5, SUB, 28))
W("cases", o, "이제 /admin에서 네 가지 틀린 값을 하나씩 넣어 봐요. 이름을 비우고 4500을 보내면 이름 칸 아래에 메뉴 이름을 적어 주세요가 떠요. 바닐라라떼에 -500이면 가격은 0원보다 커야 해요, 사천오백이면 가격은 숫자로 적어 주세요, 4500.5면 가격은 원 단위 정수로 적어 주세요가 떠요. 버튼 아래 메시지는 모두 입력한 내용을 확인해 주세요예요. 적은 값은 values와 defaultValue 덕분에 칸에 남아 있어서, 틀린 칸만 고쳐 다시 보내면 돼요. 목록에는 아무것도 추가되지 않아요." + SHOT + PORTN)

o = [sec("blocked")] + head(P8, "1파트의 curl을 다시 보내도 이제는 저장되지 않아요")
AH = [l for l in RES["finalForm"] if 'type="hidden"' in l]
sv_, svh_ = srcview(96, 196, 1728, AH, "localhost:3000/admin · 페이지 HTML의 숨은 칸 네 개", "", 20)
o.append(sv_)
o.append(tag(96, 196 + svh_ + 36, "이 네 칸의 값을 그대로 옮겨 빈 이름과 -500을 보내요", SUB, 1, 25, lead=False))
BR = [("cmd", 'curl … --form-string "name=" --form-string "price=-500" | grep -o …'), ("err", RES["attack"][0]), ("err", RES["attack"][1]),
      ("cmd", 'grep -c "\\"id\\"" data/menus.json'), ("out", str(RES["attackCount"]))]
tb_, tbh_, tbl_ = term(96, 196 + svh_ + 80, 1728, trunc(BR, 1728, 22), 22, "next-cafe", rise(2))
o.append(tb_)
o.append(tint(3, 112, tbl_(4) - 17, 1696, 33, "#7EE787", 0.22))
o.append(tag(96, 196 + svh_ + 80 + tbh_ + 44, "오류 두 줄이 오고, menus.json의 메뉴는 네 개 그대로예요", OKC, 3, 27, lead=False))
o.append(tag(96, 196 + svh_ + 80 + tbh_ + 96, "1파트에서는 200으로 저장됐던 요청이에요. 검사가 서버에 있어서 막혀요", ZC, 4, 27, lead=False))
W("blocked", o, "1파트에서 curl로 빈 이름과 -500을 보내 저장되는 것을 봤죠. 이제 같은 요청을 다시 보내요. 숨은 칸은 useActionState 모양으로 바뀌었으니, 페이지 HTML에서 네 칸의 값을 그대로 옮겨요. 응답에는 이름 칸과 가격 칸의 오류 문구 두 줄이 들어 있어요. grep -c로 menus.json의 id 줄을 세면 4예요. 아무것도 저장되지 않았어요. 브라우저를 거치지 않은 요청도 서버의 Zod 검사는 꼭 지나야 하니까요. id 값과 $ACTION_KEY는 컴퓨터마다 달라요." + " curl 줄은 머리글과 숨은 칸 네 개를 …로 줄였어요. 전체 명령은 README에 있어요." + TERM + " 숨은 칸 화면은 curl로 받은 실제 HTML을 view-source처럼 그렸어요." + PORTN)

o = [sec("trim")] + head(P8, "\"&#160;&#160;바닐라라떼&#160;&#160;\"로 보내도 빈칸을 잘라 숫자 가격으로 저장돼요")
bt = Browser(96, 196, 900, "final_ok", ADMIN, h_css=hcss("final_ok", 20))
o.append(bt.html())
o.append(box(1, *bt.rect(el("final_ok", "p", "바닐라라떼"), 6), STC, 4, 8))
o.append(box(1, *bt.rect(el("final_ok", "li", "바닐라라떼"), 6), OKC, 5, 10))
TJ = RES["finalOkJson"].split("\n")
i5 = next(i for i, l in enumerate(TJ) if '"id": 5' in l)
JR = [("cmd", "tail -n 8 data/menus.json")] + [("out", l) for l in TJ[i5 - 1:]]
tj_, tjh_, tjl_ = term(1040, 196, 784, JR, 24, "next-cafe", rise(2))
o.append(tj_)
o.append(tint(3, 1056, tjl_(3) - 18, 752, 36, "#7EE787", 0.22))
o.append(tint(3, 1056, tjl_(4) - 18, 752, 36, "#7EE787", 0.22))
o.append(tag(1040, 196 + tjh_ + 44, "이름은 잘리고, 가격은 따옴표 없는 숫자", OKC, 3, 26, lead=False))
o.append(light_card(1040, 196 + tjh_ + 100, 784, "addMenu(result.data.name, result.data.price)", 22, fade(4), "values가 아니라 검사를 마친 값을 저장해요"))
W("trim", o, "마지막으로 이름 앞뒤에 빈칸을 넣은 바닐라라떼와 5200을 보내요. 바닐라라떼 메뉴를 추가했어요가 뜨고, 목록 맨 아래에 바닐라라떼가 생겨요. menus.json을 열면 이름은 앞뒤 빈칸이 잘린 바닐라라떼이고, 가격은 따옴표 없는 숫자 5200이에요. 액션이 폼에서 꺼낸 values가 아니라 검사를 마친 result.data를 저장하기 때문이에요. trim이 잘라 주고 coerce가 숫자로 바꿔 줬어요. 확인했으면 바닐라라떼는 menus.json에서 지워요." + SHOT + TERM + PORTN)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("빈 이름, -500, null이 저장됨", "검사가 브라우저 required뿐", "액션 안에서 safeParse"),
      ("error TS2769 · formData.get is not a function", "createMenu(formData) 모양 그대로", "(prevState, formData)로"),
      ("depends on `useActionState` … Server Component", "MenuForm에 'use client'가 없어요", "첫 줄에 \"use client\";"),
      ("expected number, received string", "coerce 없는 z.number()", "z.coerce.number()"),
      ("'invalid_type_error' does not exist", "Zod 3 예제를 붙였어요", "{ error: \"…\" }"),
      ("has no exported member 'useFormStatus'", "react에서 가져왔어요", "react-dom에서 가져와요"),
      ("오류 뒤 적은 값이 사라짐", "React 19가 칸을 되돌려요", "values와 defaultValue"),
      ("보내는 중에도 버튼이 눌림", "form을 그리는 곳에서 useFormStatus", "SubmitButton으로 나눠요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{SANS if re.search('[가-힣]', a_) else MONO};font-size:{25 if re.search('[가-힣]', a_) else 22}px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:520px;font-size:25px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:25px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "폼을 만들다 막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 첫 줄은 1파트, 둘째부터 다섯째 줄은 7파트에서 본 장면이에요. 여섯째 줄은 useFormStatus를 react에서 가져올 때 tsc가 Module \"react\" has no exported member useFormStatus라고 알려 주는 경우예요. 마지막 두 줄은 7파트의 defaultValue와 같은 컴포넌트 함정이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("액션의 결과를 화면에 보여 줘요", "useActionState(액션, 처음 state)", "[state, formAction, pending]", STC),
       ("useActionState에 액션을 넘겨요", "createMenu(prevState, formData)", "return한 값이 다음 state", AC),
       ("서버에서 값을 검사해요", "MenuSchema.safeParse(values)", "trim · min · coerce · int · positive", ZC),
       ("칸마다 오류를 보여 줘요", "z.flattenError(error).fieldErrors", "state.errors?.name[0]", ERRC),
       ("보내는 동안 버튼을 막아요", "useFormStatus() in SubmitButton", "form 안의 자식에서", FC),
       ("오류 뒤에도 적은 값을 남겨요", "values + defaultValue", "React 19는 칸을 되돌려요", STC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:580px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:640px;font-family:{MONO};font-size:25px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 액션이 돌려준 결과를 화면에 그리려면 'use client' 컴포넌트에서 useActionState를 써요. 그러려면 액션은 prevState와 formData 두 칸을 받고 결과를 return해요. 값 검사는 서버에서 Zod 스키마의 safeParse로 하고, 칸별 오류는 z.flattenError로 꺼내 칸 아래에 그려요. 보내는 동안은 form 안의 SubmitButton에서 useFormStatus로 버튼을 막아요. 오류 뒤에도 적은 값을 남기려면 values를 돌려주고 defaultValue에 넣어요. 저장하기 전에 화면에 먼저 보여 주는 useOptimistic은 106에서 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "결과와 오류를 보여 주는 폼의 줄들")
CA = [("액션", "export async function createMenu(\n  prevState: MenuFormState,\n  formData: FormData,\n): Promise<MenuFormState>"),
      ("검사", "const result = MenuSchema.safeParse(values);\nif (!result.success) return {\n  message, values,\n  errors: z.flattenError(result.error).fieldErrors };"),
      ("스키마", "name: z.string().trim().min(1, \"…\"),\nprice: z.coerce.number({ error: \"…\" })\n  .int(\"…\").positive(\"…\"),")]
CB = [("폼", "\"use client\";\nconst [state, formAction] =\n  useActionState(createMenu, initialState);\n<form action={formAction}>\n<input defaultValue={state.values?.name} />"),
      ("버튼", "import { useFormStatus } from \"react-dom\";\nconst { pending } = useFormStatus();\n<button disabled={pending}>"),
      ("설치", "npm install zod")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:186px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 240
    for k, (a_, b_) in enumerate(rows):
        hh = 52 + 38 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:110px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:21px;line-height:38px;color:{INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "서버 · actions.ts", AC, CA, 830)
o += sheet(990, "브라우저 · MenuForm, SubmitButton", FC, CB, 834)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 서버의 actions.ts예요. 액션은 prevState와 formData를 받고 MenuFormState를 돌려줘요. safeParse로 검사해서 실패하면 메시지, 적은 값, 칸별 오류를 돌려줘요. 스키마는 이름과 가격 규칙 두 줄이에요. 오른쪽은 브라우저예요. MenuForm은 'use client'로 시작해 useActionState를 부르고, form에 formAction을 넣고, 칸에 defaultValue를 줘요. SubmitButton은 react-dom의 useFormStatus로 버튼을 막아요. 문구 자리는 …로 줄였어요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", FC, "가장 작은 예제", "min1", "min3"), ("Search", STC, "하나씩 보기", "three", "hidden"),
         ("Verified", ZC, "Zod로 서버에서 검사", "zod", "flat"), ("Clock", AC, "제출 중 버튼 막기", "double", "child"), ("Activity", FC, "비교하기", "cmp1", "cmp2"),
         ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", OKC, "실제 상황", "cases", "trim")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "three", "init", "prev", "hidden", "zod", "schema", "name", "price", "safe", "flat",
        "double", "submit", "child", "cmp1", "cmp2", "er1", "er2", "er3", "er4", "er5", "cases", "blocked", "trim", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 말이 없는 104 폼과 curl로 저장되는 틀린 값, 그리고 큰 그림이에요. 2파트는 액션이 메시지를 돌려주고 MenuForm이 useActionState로 그리는 가장 작은 예제예요. 3파트는 세 값, 처음 state와 타입, prevState, 숨은 칸을 하나씩 봐요. 4파트는 Zod를 넣어 서버에서 검사하고 칸마다 오류를 보여 줘요. 5파트는 보내는 동안 버튼을 막아요. 6파트는 104와 비교하고, 7파트는 자주 나는 오류와 함정 다섯, 8파트는 틀린 값 넣어 보기, curl 막기, 빈칸 잘라 저장하기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "Next.js 12: useActionState로 결과와 오류 보여 주기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
