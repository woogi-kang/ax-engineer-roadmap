# Slides of 1강, part 4 to the end, then the table of contents and deck.json. Run through gen.py after slides1.py.

# =====================================================================================================================
# Part 4: the second door
# =====================================================================================================================
P4 = "4. 입구를 하나 더 붙이기"
o = [sec("phone")] + head(P4, "전화 입구는 순서 파일을 부르고 한 줄로 답해요")
a_, z_ = rng(PH, "PHONE_USER", "    return order")
ed = PYED(96, 190, 900, PH, a_, z_, 26, fname="phone_order.py")
a2 = next(k for k, l in enumerate(PH) if l.startswith("if __name__")) + 1
e2 = PYED(1020, 190, 804, PH, a2, len(PH), 26, fname="phone_order.py", min_fs=17)
o.append(ed.html()); o.append(e2.html())
o.append(ed.boxw(1, ed.find("place_order"), "place_order", FLOW))
o.append(ed.tint(2, ed.find("jobs = []"), 4, OR, 0.28)); o.append(ed.tint(2, ed.find("for add"), 2, OR, 0.28))
o.append(e2.tint(3, e2.find("except OrderError"), 2, RULE, 0.30))
yy = e2.top + e2.h + 40
o.append(note_box(1020, yy, 804, b("웹과 같은 함수", FLOW) + "<br>규칙도 저장도 다시 안 짜요", FLOW, 1, 29))
o.append(note_box(1020, yy + 124, 804, b("나중에 할 일", OR) + "<br>모아 뒀다가 연결이 닫힌 뒤에 해요. 그때는 주문이 저장돼 있어요", OR, 2, 29))
o.append(note_box(1020, yy + 248, 804, b("전화 입구의 말", RULE) + "<br>400 대신 까닭 한 줄을 찍어요", RULE, 3, 29))
o.append(why("HTTPException도 Depends도 없어요. 이 파일에는 FastAPI의 이름이 안 나와요.", 4))
W("phone", o, "처음에 하고 싶던 전화 주문이에요. phone_order.py는 연결을 빌려 place_order를 부르고, 모아 둔 작업을 줄 세워요. later 함수는 받은 것을 목록에 넣기만 해요. 별표는 몇 개가 와도 묶어서 받는다는 뜻이에요. with connect 블록이 끝날 때 COMMIT되니, for가 그 바깥에 있어야 해요. 아래쪽 for의 add, *args는 첫 칸을 함수로, 나머지를 인자로 꺼내는 모양이에요. PHONE_USER는 전화로 받은 주문이 누구 이름으로 남는지 정해요. 진짜 가게라면 단골의 회원 번호를 받아도 돼요.")

o = [sec("doors")] + head(P4, "전화로도 웹으로도 같은 규칙에 걸리고, 영수증도 줄을 서요")
t1 = T(96, 196, 850, out_rows("phone", 0) + out_rows("phone", 1), 27, "전화 입구")
qty_cmd = lambda q: f"주문 보내기 {q}"
t2 = T(974, 196, 850, [("dim", "(curl로 라떼 한 잔)"), ("err", clean(SC["web"][1]["out"])), ("dim", "(curl로 모카 두 잔)"), ("ok", clean(SC["web"][2]["out"]))], 27, "웹 입구", min_fs=19)
o.append(t1.html()); o.append(t2.html())
o.append(t1.under(1, 1, "라떼는 품절이에요", RULE)); o.append(t2.under(1, 1, "라떼는 품절이에요", RULE))
yy = max(t1.top + t1.h, t2.top + t2.h) + 30
q1 = T(96, yy, 850, out_rows("phone", 2), 24, "전화 주문 뒤", fade(2))
q2 = T(974, yy, 850, out_rows("web_queue", 0), 24, "웹 주문까지 받은 뒤", fade(3))
o.append(q1.html()); o.append(q2.html())
o.append(q1.box(2, 1, "1", SRV)); o.append(q2.box(3, 1, "2", SRV))
yy = q1.top + q1.h + 44
o.append(table(96, yy, 1728, [("전화 주문", 560), ("처음에 create_order를 불렀을 때", 600), ("이제", 568)],
               [["품절이면", "오류 화면 일곱 줄", "까닭 한 줄"], ["영수증 작업", "0개", "1개"]], 30, 84, colors={(0, 1): RED, (1, 1): RED, (0, 2): SRV, (1, 2): SRV}, attrs=STAGGER(4, 120)))
W("doors", o, "두 입구가 같은 규칙과 같은 순서를 지나가요. 라떼는 어느 쪽으로 넣어도 품절이고 까닭도 똑같아요. 모카는 양쪽 다 저장되고 영수증 작업이 하나씩 늘어요. 전화 주문 뒤에 하나, 웹 주문까지 받으니 둘이에요. 18강의 worker를 켜면 이 작업들을 꺼내 가요. 웹 쪽은 로그인해서 받은 토큰을 붙여 curl로 보냈고, 명령이 길어서 화면에는 답만 옮겼어요. 라떼를 주문하는 전체 명령은 해설의 6단계에 있고, 번호와 잔 수만 바꾸면 모카예요." + REALN)

o = [sec("fifty")] + head(P4, "그런데 전화로 50잔을 넣으니 데이터베이스가 거절해요")
r_ = out_rows("fifty", 0, 5)
t1 = T(96, 196, 1728, [r_[0]] + r_[1:], 24, "터미널 · cafe-layers")
o.append(t1.html())
i_ = t1.find("CheckViolation")
o.append(t1.under(1, i_, "orders_qty_check", STORE))
yy = t1.top + t1.h + 28
t2 = T(96, yy, 1728, [("dim", "(curl로 모카 50잔)"), ("err", clean(SC["web"][3]["out"]))], 23, "웹에서는 422로 막아요", fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, '"le":10', DOOR))
yy = t2.top + t2.h + 44
o.append(note_box(96, yy, 830, b("한 번에 10잔까지", RULE) + "<br>가게의 규칙인데 " + m("order_rules.py", RULE) + "에는 없어요", RED, 3, 31))
o.append(note_box(974, yy, 850, b("어디 있었나요", OR) + "<br>웹 입구의 " + m("OrderIn", DOOR) + "과 표의 " + m("CHECK", STORE) + "에 있어요", OR, 3, 31))
o.append(caption(yy + 170, "입구가 하나일 때는 이 빈자리가 안 보였어요", 4, size=36))
W("fifty", o, "잔 수 규칙을 빠뜨린 것이 새 입구에서 드러났어요. 전화로 모카 50잔을 넣으면 품절도 아니고 없는 메뉴도 아니라서 check_order를 지나가요. 표를 만들 때 적은 CHECK가 막아 줘서 저장은 안 됐지만, 사장님이 보는 것은 긴 오류 화면이에요. 웹에서 멀쩡했던 까닭은 OrderIn의 le=10이 입구에서 먼저 막았기 때문이에요. 규칙 하나가 웹의 검사에 숨어 있었던 셈이에요. 입구가 하나일 때는 티가 안 나요." + REALN)

o = [sec("locks")] + head(P4, "같은 10잔이라도 자리마다 맡은 일이 달라요")
LK = [("입구", "Field(ge=1, le=…)", "잘못 적은 요청을 빨리 돌려보내요", "422, /docs에도 보여요", DOOR), ("규칙", "check_order(…)", "어느 입구로 와도 가게의 규칙을 지켜요", "까닭을 우리 말로 알려 줘요", RULE),
      ("저장", "CHECK (qty BETWEEN 1 AND 10)", "코드가 틀려도 이상한 값은 안 들어가요", "마지막 자물쇠예요", STORE)]
for k, (t_, code_, d_, s_, c_) in enumerate(LK):
    y_ = 200 + k * 178
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y_}px;width:1728px;height:156px;box-sizing:border-box;border-radius:18px;background:{"#EAF5EE" if k == 1 else "#FFFFFF"};border:4px solid {c_};display:flex;flex-direction:row;align-items:center;padding:0 40px;gap:36px">'
             + p(f"width:120px;flex:none;font-size:40px;font-weight:900;color:{c_}", t_) + p(f"width:560px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(code_))
             + p(f"flex:1;font-size:31px;line-height:1.45;color:{INK};word-break:keep-all", d_ + f'<br><span style="font-size:27px;color:{SUB}">{s_}</span>') + '</div>')
o.append(note_box(96, 760, 1728, "세 곳에 모두 있어도 돼요. " + b("규칙의 주인은 가운데", RULE) + "이고, 입구는 그 숫자를 불러 써요. 표의 숫자는 SQL이라 따로 고쳐야 해요.", RULE, 4, 32))
o.append(caption(880, "가운데가 비어 있어서 50잔이 마지막 자물쇠까지 갔어요", 5, size=35))
W("locks", o, "같은 숫자가 세 곳에 있는 것이 꼭 나쁜 중복은 아니에요. 맡은 일이 달라요. 입구의 검사는 엉뚱한 요청을 빨리 돌려보내고 /docs에도 1에서 10이라고 적어 줘요. 규칙은 어느 입구로 와도 지나가는 자리예요. 저장의 CHECK는 코드가 틀렸을 때 이상한 값이 표에 남지 않게 하는 마지막 자물쇠예요. 문제는 가운데가 비어 있던 거예요. 숫자를 바꿀 때 잊지 않도록 입구는 규칙 파일의 숫자를 불러 쓰게 할 거예요. 표의 숫자를 바꾸려면 ALTER TABLE이 필요하고, 이 강의에서는 바꾸지 않아요.")

o = [sec("qty")] + head(P4, "잔 수를 규칙에 넣으려니 순서 파일도 고쳐야 해요")
e1 = PYED(96, 190, 1000, RULES, 1, len(RULES), 26, fname="order_rules.py")
o.append(e1.html())
o.append(e1.boxw(1, e1.find("def check_order"), "qty", OR)); o.append(e1.tint(1, 0, 1, OR, 0.28)); o.append(e1.tint(1, e1.find("if not 1 <= qty"), 2, OR, 0.28))
i_ = next(k for k, l in enumerate(SV) if "check_order(" in l and "import" not in l) + 1
e2 = PYED(1130, 190, 694, SV, i_, i_, 24, fname="order_service.py", min_fs=20)
o.append(e2.html())
o.append(e2.boxw(2, 0, "qty", OR))
MD = F["end/models.py"]
j_ = next(k for k, l in enumerate(MD) if "MAX_QTY)" in l) + 1
e3 = PYED(1130, e2.top + e2.h + 24, 694, MD, j_, j_, 24, fname="models.py", min_fs=17)
o.append(e3.html())
o.append(e3.boxw(3, 0, "MAX_QTY", OR))
o.append(note_box(1130, e3.top + e3.h + 30, 694, "입구의 " + m("le=10", DOOR) + "도 규칙의 숫자를 불러 써요. 이제 숫자는 파이썬에서 한 곳이에요", DOOR, 3, 29))
yy = e1.top + e1.h + 30
t1 = T(96, yy, 1728, out_rows("fifty_fixed", 0), 27, "터미널 · cafe-layers", fade(4))
o.append(t1.html())
W("qty", o, "규칙 두 줄을 더하는데 순서 파일까지 고쳐야 했어요. check_order가 잔 수를 안 받게 만들어 두었기 때문이에요. 규칙 파일에 qty를 더하고, 부르는 쪽에서도 넘겨 줘야 해요. 한쪽만 고치면 TypeError가 나요. models.py는 le=10을 le=MAX_QTY로 바꿨어요. 입구가 안쪽의 숫자를 불러 쓰는 것이라 방향도 맞아요. 이제 전화로 50잔을 넣으면 까닭 한 줄이 나와요." + REALN)

o = [sec("pass_all")] + head(P4, "규칙이 볼 만한 값은 처음부터 다 넘겨요")
for k, (sig, t_, n_, c_, files) in enumerate((("check_order(menu, menu_id)", "잔 수 규칙을 더하면", "2", RED, ["order_rules.py", "order_service.py"]), ("check_order(menu, menu_id, qty)", "“모카는 3잔까지”를 더하면", "1", SRV, ["order_rules.py"]))):
    x_ = 96 + k * 878
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x_}px;top:200px;width:850px;height:500px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {c_};padding:34px 40px;display:flex;flex-direction:column;gap:20px">'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(sig)) + p(f"font-size:31px;color:{INK}", t_)
             + p(f"font-size:110px;font-weight:900;line-height:1.05;color:{c_}", n_ + '<span style="font-size:44px">개 파일</span>')
             + "".join(p(f"font-family:{MONO};font-size:29px;font-weight:700;color:{RULE if 'rules' in f_ else FLOW}", f_) for f_ in files) + '</div>')
o.append(note_box(96, 750, 1728, "규칙을 고치는 일이 " + b("한 파일에서 끝나게", RULE) + " 나눠야 나눈 보람이 있어요. 파일만 많고 늘 함께 고쳐야 하면 더 불편해요.", RULE, 3, 33))
o.append(caption(880, "3강에서는 작은 모델에게 이 두 모양을 고치게 하고, 몇 번 맞히는지 세어 봐요", 4, size=34))
W("pass_all", o, "나누는 자리가 틀리면 나누기 전보다 불편해요. 잔 수를 안 받는 모양은 잔 수 규칙을 더할 때 두 파일을 함께 고쳐야 했어요. 이제 잔 수를 받으니 모카는 3잔까지 같은 규칙은 order_rules.py만 고치면 돼요. 그렇다고 주문의 모든 것을 넘기라는 말은 아니에요. 메뉴와 잔 수처럼 주문 규칙이 늘 보는 값을 넘겨요. 값이 많아지면 묶어서 하나로 넘겨도 좋아요. 3강에서는 로컬 모델에게 같은 부탁을 하면서 이 차이를 숫자로 봐요.")

# =====================================================================================================================
# Part 5: tests
# =====================================================================================================================
P5 = "5. 규칙만 시험하고 방향 지키기"
TR, TL = F["end/test_order_rules.py"], F["end/test_layers.py"]
o = [sec("ruletest")] + head(P5, "규칙 시험은 메뉴 딕셔너리만 있으면 돼요")
a_ = next(k for k, l in enumerate(TR) if l.startswith("MOCHA")) + 1
ed = PYED(96, 190, 1120, TR, a_, len(TR), 24, fname="test_order_rules.py", lh=1.42)
o.append(ed.html())
o.append(ed.tint(1, 0, 2, OR, 0.28))
o.append(ed.tint(2, ed.find("(None, 99"), 4, RULE, 0.28))
o.append(ed.boxw(3, ed.find("pytest.raises"), "match=reason", FLOW))
o.append(note_box(1270, 206, 554, b("가짜 메뉴", OR) + "<br>서버, 로그인, 데이터베이스가 없어요", OR, 1, 30))
o.append(note_box(1270, 392, 554, b("한 줄에 한 경우", RULE) + "<br>0잔과 11잔처럼 경계 바로 밖을 골라요", RULE, 2, 30))
o.append(note_box(1270, 578, 554, m("pytest.raises", FLOW) + "<br>오류가 나야 통과해요. " + m("match", FLOW) + "는 까닭까지 봐요", FLOW, 3, 30))
o.append(why("웹 시험으로 하면 줄마다 회원 가입, 로그인, 주문을 되풀이해요.", 4))
W("ruletest", o, "규칙 시험에는 준비할 것이 거의 없어요. 모카와 라떼를 딕셔너리로 적고 check_order에 넣어요. parametrize는 12강에서 쓴 것으로, 표의 한 줄이 시험 하나가 돼요. 잔 수는 0과 11을 넣었어요. 규칙이 1부터 10이니 경계 바로 밖이 틀리기 쉬운 자리예요. pytest.raises는 안쪽에서 그 오류가 나야 통과라는 뜻이에요. 규칙이 늘면 이 목록에 한 줄씩 더하면 돼요.")

f1, f2 = sorted(FACTS["time_rules"])[1], sorted(FACTS["time_orders"])[1]
o = [sec("fast")] + head(P5, f"규칙 시험 다섯 개는 {f1:.2f}초, 웹 주문 시험 일곱 개는 {f2:.1f}초예요")
t1 = T(96, 196, 850, out_rows("time_rules"), 24, "규칙만")
t2 = T(974, 196, 850, out_rows("time_orders"), 24, "웹을 거쳐서", fade(1))
o.append(t1.html()); o.append(t2.html())
yy = t1.top + t1.h + 60
o.append(p(f"position:absolute;left:96px;top:{yy + 10}px;font-size:31px;font-weight:700;color:{RULE}", "규칙 시험")); o.append(p(f"position:absolute;left:96px;top:{yy + 120}px;font-size:31px;font-weight:700;color:{DOOR}", "웹 주문 시험"))
sc_ = 1180 / f2
o.append(f'<div{WIPE(2)} style="position:absolute;left:380px;top:{yy}px;width:{max(8, f1 * sc_):.0f}px;height:72px;border-radius:8px;background:{RULE}"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:380px;top:{yy + 110}px;width:{f2 * sc_:.0f}px;height:72px;border-radius:12px;background:{DOOR}"></div>')
o.append(p(f"position:absolute;left:{380 + max(8, f1 * sc_) + 20:.0f}px;top:{yy + 8}px;font-size:36px;font-weight:900;color:{RULE};white-space:nowrap", f"{f1:.2f}초", fade(2)))
o.append(p(f"position:absolute;left:{380 + f2 * sc_ + 20:.0f}px;top:{yy + 118}px;font-size:36px;font-weight:900;color:{DOOR};white-space:nowrap", f"{f2:.1f}초", fade(2)))
yy += 240
o.append(note_box(96, yy, 830, b("왜 이렇게 차이 나나요?", OR) + "<br>웹 시험은 매번 회원을 만들고 로그인해요.<br>비밀번호를 일부러 느리게 섞어요", OR, 3, 30))
o.append(note_box(974, yy, 850, b("그래도 둘 다 있어야 해요", SRV) + "<br>규칙은 촘촘히, 웹 시험은 입구가 규칙을 잘 부르는지 몇 개만 봐요", SRV, 4, 30))
W("fast", o, "규칙 시험은 저장할 때마다 돌려도 될 만큼 짧아요. 숫자는 세 번 재서 가운데 값이고, 다른 일이 함께 도는 컴퓨터에서 쟀으니 비율만 봐 주세요. pytest가 적는 것은 시험이 돈 시간이에요. conftest.py가 앱을 불러오느라, 명령을 치고 끝나기까지는 규칙 시험도 1초 가까이 걸려요. 웹 주문 시험이 느린 가장 큰 까닭은 로그인이에요. 13강에서 배운 것처럼 비밀번호를 섞는 계산을 일부러 느리게 만들었고, 시험마다 회원을 새로 만들어요. 웹 시험을 없애라는 말은 아니에요. 규칙이 맞아도 입구가 규칙을 안 부르면 소용이 없으니까요. 규칙의 여러 경우는 규칙 시험으로, 입구마다 한두 경우는 웹 시험으로 봐요." + TESTN)

BADR = F["bad/order_rules.py"]
o = [sec("drift")] + head(P5, "누가 규칙 파일에 HTTPException을 넣어도 웹 시험은 통과해요")
ed = PYED(96, 190, 1240, BADR, 1, 14, 23, fname="order_rules.py", lh=1.42)
o.append(ed.html())
o.append(ed.tint(1, 0, 1, RED, 0.34)); o.append(ed.tint(1, ed.find("raise HTTPException"), 1, RED, 0.34))
o.append(note_box(1390, 210, 434, b("편해서 넣은 두 줄", RED) + "<br>웹에서는 똑같이 400이 나가요", RED, 1, 30))
t1 = T(96, ed.top + ed.h + 24, 850, out_rows("t_bad_orders"), 24, "웹 주문 시험", fade(2))
o.append(t1.html())
o.append(t1.box(2, len(t1.lines) - 1, "7 passed", SRV))
bd = out_rows("phone_bad", 0)
t2 = T(974, ed.top + ed.h + 24, 850, [bd[0], ("dim", "(위쪽은 줄였어요)"), ("err", bd[-1][1])], 24, "전화 입구", fade(3), min_fs=17)
o.append(t2.html())
o.append(note_box(96, t2.top + t2.h + 36, 1728, "전화 입구는 처음 장면으로 돌아갔어요. " + b("웹 시험만 돌리면", RED) + " 이 고장을 놓쳐요. 사람도 에이전트도 그래요.", RED, 4, 32))
W("drift", o, "방향이 깨져도 웹에서는 티가 안 나요. 품절일 때 규칙 파일에서 HTTPException을 바로 던지면 orders.py가 바꿔 줄 필요도 없어 보이고, 웹 손님이 받는 답도 똑같아요. 그래서 품절을 보는 시험까지 웹 주문 시험 일곱 개가 그대로 통과해요. 전화 입구는 OrderError만 받으니 다시 오류 화면이 나와요. 급하게 고치다 보면 누구나 이렇게 돼요. 앞에서 만든 규칙 시험은 품절 한 줄이 실패해서 알려 줘요. 하지만 시험에 적어 두지 않은 경우에 넣었다면 규칙 시험도 지나가요. 그래서 경우가 아니라 방향을 보는 시험을 하나 더 만들어요." + REALN)

o = [sec("layertest")] + head(P5, "import 줄을 읽어서 방향을 확인하는 시험이에요")
ed = PYED(96, 190, 1728, TL, 6, len(TL), 23, fname="test_layers.py", lh=1.2)
o.append(ed.html())
i0 = ed.find("FORBIDDEN = {"); i1 = ed.find("def read_imports"); i2 = ed.find("@pytest")
o.append(ed.lsp(1, i0, 5, RULE)); o.append(ed.lsp(2, i1, 8, FLOW)); o.append(ed.lsp(3, i2, 3, SRV)); o.append(lspot_off(4))
yy = ed.top + ed.h + 26
for k, (t_, d_, c_) in enumerate(((m("FORBIDDEN", RULE), "파일마다 부르면 안 되는 이름이에요", RULE), (m("ast.parse", FLOW), "코드를 실행하지 않고 import만 골라요", FLOW), (m("& … == set()", SRV), "겹치는 이름이 없어야 통과예요", SRV))):
    o.append(note_box(96 + k * 582, yy, 556, t_ + "<br>" + d_, c_, k + 1, 27))
o.append(why("글자로 찾으면 주석에 적힌 import에도 걸려요. ast는 진짜 import만 골라 줘요.", 5))
W("layertest", o, "규칙 파일이 무엇을 불러오는지 읽어서 금지 목록과 비교해요. ast는 파이썬에 들어 있는 도구로, 코드를 실행하지 않고 문법대로 쪼개 줘요. import 문과 from 문을 찾아 이름만 모아요. &는 두 집합에서 겹치는 것을 고르고, 비어 있으면 통과예요. 이 파일은 외우지 않고 받아서 써요. 고칠 곳은 위쪽의 FORBIDDEN뿐이에요. 이 시험은 파일에 직접 적힌 import만 봐요. db.py가 Depends 때문에 FastAPI를 불러오는 것까지는 따라가지 않아요. order_rules.py는 아무것도 안 불러서 그럴 일이 없어요. import-linter라는 도구도 있지만 폴더로 묶인 패키지만 봐서, 파일이 낱개로 있는 우리 앱에는 이쪽이 맞아요.")

o = [sec("broken")] + head(P5, "이제 방향이 깨지면 빨간 줄이 까닭을 알려 줘요")
bt = out_rows("t_bad")
keep = [bt[0]] + [("dim", "(가운데는 줄였어요)")] + [x for x in bt if x[1].startswith(("E       Assert", "E         'fastapi'"))] + [bt[-1]]
t1 = T(96, 196, 1728, keep, 28, "규칙 파일에 HTTPException을 넣은 채로")
o.append(t1.html())
o.append(t1.box(1, t1.find("{'fastapi'}"), "{'fastapi'}", RED))
t2 = T(96, t1.top + t1.h + 30, 1728, out_rows("t_end"), 28, "두 줄을 되돌린 뒤", fade(2))
o.append(t2.html())
o.append(t2.box(2, len(t2.lines) - 1, "56 passed", SRV))
yy = t2.top + t2.h + 50
o.append(note_box(96, yy, 830, b("규칙 시험도 함께 실패해요", OR) + "<br>품절을 시험에 적어 둔 덕이에요.<br>안 적어 둔 경우는 그냥 지나가요", OR, 3, 31))
o.append(note_box(974, yy, 850, b("방향 시험은 경우를 안 가려요", RULE) + "<br>import만 봐서, 적어 둔 경우가 없어도 잡아요.<br>어느 파일인지도 알려 줘요", RULE, 4, 31))
W("broken", o, "방향을 어기면 시험이 바로 알려 줘요. 겹치는 이름에 fastapi가 있다고 나와요. 이때 전체를 돌리면 두 개가 실패해요. 규칙 시험의 품절 한 줄도 OrderError를 기다리다 실패하거든요. 둘은 맡은 일이 달라요. 규칙 시험은 적어 둔 경우만 보고, 방향 시험은 적어 두지 않은 경우라도 import가 있으면 잡아요. 규칙 파일의 두 줄을 되돌리면 56개가 모두 통과해요. 원래 48개에 규칙 시험 다섯 개와 방향 시험 세 개가 더해진 수예요. 문서에 부탁을 적어 두면 읽은 사람만 지키지만, 시험은 돌릴 때마다 확인해요. 3강에서는 이 시험을 훅에 걸어서, 에이전트가 파일을 고칠 때마다 저절로 돌게 할 거예요." + TESTN)

# =====================================================================================================================
# Part 6: when to split
# =====================================================================================================================
P6 = "6. 언제 나누고 언제 그냥 둘까요"
tot = LN["orders.py"] + LN["order_rules.py"] + LN["order_service.py"] + LN["order_store.py"]
o = [sec("cost")] + head(P6, f"공짜는 아니에요. 파일은 하나에서 넷, 줄은 {LN['before']}에서 {tot}가 됐어요")
sc_ = 1240 / tot
o.append(p(f"position:absolute;left:96px;top:226px;font-size:31px;font-weight:700;color:{INK}", "나누기 전"))
o.append(f'<div style="position:absolute;left:330px;top:206px;width:{LN["before"] * sc_:.0f}px;height:84px;border-radius:12px;background:{SUB};display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:#FFFFFF", "orders.py") + '</div>')
o.append(p(f"position:absolute;left:{330 + LN['before'] * sc_ + 22:.0f}px;top:222px;font-size:38px;font-weight:900;color:{SUB};white-space:nowrap", f"{LN['before']}줄"))
o.append(p(f"position:absolute;left:96px;top:356px;font-size:31px;font-weight:700;color:{INK}", "나눈 뒤", fade(1)))
x_ = 330
for f_, c_ in (("orders.py", DOOR), ("order_rules.py", RULE), ("order_service.py", FLOW), ("order_store.py", STORE)):
    w_ = LN[f_] * sc_
    o.append(f'<div{WIPE(1)} style="position:absolute;left:{x_:.0f}px;top:336px;width:{w_ - 6:.0f}px;height:84px;border-radius:12px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", str(LN[f_])) + '</div>')
    x_ += w_
o.append(p(f"position:absolute;left:{x_ + 16:.0f}px;top:352px;font-size:38px;font-weight:900;color:{COST};white-space:nowrap", f"{tot}줄", fade(1)))
o.append(legend(330, 440, [("입구", DOOR), ("규칙", RULE), ("순서", FLOW), ("저장", STORE)]))
o.append(card(96, 530, 844, 300, SRV, "얻은 것", "입구가 늘어도 규칙은 한 곳이에요<br>규칙 시험은 서버 없이 바로 끝나요<br>규칙이 어디 있는지 찾지 않아요", 2, 31, 36))
o.append(card(980, 530, 844, 300, COST, "드는 비용", "주문을 이해하려면 파일 네 개를 열어요<br>값 하나를 더할 때 여러 파일을 지나가요<br>방향을 지키는 시험도 돌봐야 해요", 3, 31, 36))
o.append(caption(870, "입구가 하나뿐이었다면 나누지 않는 편이 읽기 쉬웠을 거예요", 4, size=36))
W("cost", o, f"나누면 줄이 늘어요. 전화 입구를 빼고 세어도 {LN['before']}줄이 {tot}줄이 됐어요. 네 파일을 오가며 읽어야 하고, 주문에 메모 칸 하나를 더하면 모델, 입구, 순서, 저장을 모두 고쳐요. 대신 규칙이 한 곳에 있어서 입구가 늘어도 다시 안 짜요. 그래서 나눌지 말지는 이 둘을 견주어 정해요. 전화 주문이 필요 없었다면 19강의 모양이 더 나아요. FastAPI 11강에서 파일을 기능별로 나눌 때 여기까지 나누지 않은 까닭도 이거예요.")

o = [sec("menus")] + head(P6, "메뉴는 나누지 않아요. 넘겨주기만 하는 함수가 생겨요")
MN = F["start/menus.py"]
a_, z_ = rng(MN, '@router.get("/{menu_id}")', "    return menu")
e1 = PYED(96, 250, 850, MN, a_, z_, 24, fname="menus.py", min_fs=15)
PASS = ["def find_menu(conn, menu_id):", "    return menu_store.find_menu(conn, menu_id)", "", "", "def find_menus(conn):", "    return menu_store.find_menus(conn)"]
e2 = PYED(974, 250, 850, PASS, 1, 6, 24, fname="menu_service.py", min_fs=17, attrs=rise(1))
o.append(p(f"position:absolute;left:96px;top:196px;font-size:31px;font-weight:900;color:{SRV}", "지금 그대로 두기"))
o.append(p(f"position:absolute;left:974px;top:196px;font-size:31px;font-weight:900;color:{RED}", "이렇게는 안 해요", rise(1)))
o.append(e1.html()); o.append(e2.html())
o.append(e2.under(2, 1, "menu_store.find_menu(conn, menu_id)", RED)); o.append(e2.under(2, 5, "menu_store.find_menus(conn)", RED))
yy = max(e1.top + e1.h, e2.top + e2.h) + 44
o.append(note_box(96, yy, 830, b("따로 떼어 낼 규칙이 없어요", SRV) + "<br>메뉴를 읽고, 넣고, 고치고, 지우는 일이에요", SRV, 2, 30))
o.append(note_box(974, yy, 850, b("받아서 그대로 넘겨요", RED) + "<br>하는 일이 없는 함수예요. 읽는 사람만 한 번 더 들어가요", RED, 2, 30))
o.append(caption(yy + 190, "모양을 맞추려고 나누지 않아요. “가격은 하루에 한 번만” 같은 규칙이 생기면 그때 나눠요", 3, size=33))
W("menus", o, "모든 파일을 똑같이 나눌 필요는 없어요. menus.py는 메뉴를 읽고 넣고 고치고 지워요. 색을 칠해 보면 거의 파랑과 갈색이에요. 주문이 있는 메뉴를 못 지우는 것은 표의 외래 키가 지켜 줘요. menus.py는 그 오류를 웹의 말로 바꾸기만 해요. 여기에 순서 파일을 만들면 오른쪽처럼 받아서 그대로 넘기는 함수만 늘어요. 오른쪽 코드는 비교하려고 적어 본 것이고 우리 앱에는 없어요. 주문의 목록 보기도 규칙이 없어서 순서 파일을 거치지 않고 저장 파일을 바로 불렀어요. 나중에 메뉴에도 규칙이 생기면 그때 떼어도 늦지 않아요.")

o = [sec("views")] + head(P6, "어디까지 나눌지는 자료마다 말이 달라요")
VW = [["클린 아키텍처 원래 글", "네 겹 그림은 예시예요. 의존 방향이 규칙이에요", "방향"], ["FastAPI 공식 문서", "라우터와 의존성 파일을 나누는 데까지만 말해요", "우리 11강"], ["FastAPI 공식 풀스택 템플릿", "라우터에서 바로 조회하는 곳이 많아요", "19강 모양"],
      ["fastapi-best-practices", "기능별 폴더로 나누고, 그 안에 service.py를 둬요", "순서 파일"], ["책 Architecture Patterns with Python", "단순히 넣고 빼는 앱이면 저장소 패턴이 필요 없대요", "메뉴"]]
o.append(table(96, 196, 1728, [("어디", 560), ("권하는 모양", 868), ("이 강의에서", 300)], [[e(c) for c in r] for r in VW], 30, 110, attrs=STAGGER(1, 110), colors={(0, 2): RULE, (1, 2): DOOR, (2, 2): DOOR, (3, 2): FLOW, (4, 2): STORE}))
o.append(note_box(96, 884, 1728, "공식 템플릿이 안 나눴다고 틀린 것도, 책이 나눴다고 맞는 것도 아니에요. " + b("우리 앱에 규칙과 입구가 몇 개인지", RULE) + "부터 세요.", RULE, 2, 32))
W("views", o, "검색해 보면 서로 다른 말을 하는 글을 만나게 돼요. 2026년 12월 30일에 직접 읽어 본 다섯 곳이에요. 클린 아키텍처를 처음 쓴 로버트 마틴의 글은 겹의 수보다 방향을 말해요. FastAPI를 만든 사람의 풀스택 템플릿은 라우터에서 바로 데이터베이스를 조회하는 곳이 많아요. 우리 19강과 비슷한 모양이에요. 회원 쪽은 crud.py라는 저장 파일도 거쳐요. 널리 읽히는 fastapi-best-practices는 기능별 폴더에 service.py를 두라고 해요. 책은 저장소 패턴을 길게 가르치면서도 단순한 앱이면 필요 없다고 적었어요. 우리 앱의 형편을 보고 고르면 돼요.")

o = [sec("strict")] + head(P6, "더 엄격하게 나눌 수도 있지만, 여기서 멈춰요")
ed = PYED(96, 196, 860, SV, 1, 3, 30, fname="order_service.py")
o.append(ed.html())
o.append(ed.tint(1, 0, 2, OR, 0.30))
o.append(note_box(1010, 206, 814, b("순서가 저장과 Redis를 직접 불러요", OR) + "<br>엄격한 모양은 여기도 뒤집어서, 순서가 바깥 이름을 하나도 모르게 해요", OR, 1, 30))
o.append(table(96, 430, 1728, [("", 420), ("이 강의", 620), ("더 엄격한 모양", 688)],
               [["모르게 하는 곳", b("규칙", RULE) + "만", "규칙과 순서"], ["필요한 것", "파일과 함수", "Protocol, 의존성 주입, 저장소 클래스"], ["좋은 때", "규칙이 자주 바뀌고 저장소는 하나일 때", "저장소를 정말 바꾸거나 여럿일 때"]], 30, 96, attrs=STAGGER(2, 120)))
o.append(note_box(96, 850, 1728, "나중에 필요하면 그때 뒤집어도 돼요. " + b("규칙을 떼어 놓은 것", RULE) + "이 가장 큰 걸음이고, 나머지는 그 위에 얹는 일이에요.", RULE, 3, 32))
W("strict", o, "우리 순서 파일은 클린 아키텍처를 끝까지 지킨 모양이 아니에요. order_service.py는 저장 파일과 작업 줄을 이름으로 직접 불러와요. 엄격하게는 순서 파일이 '주문을 저장해 줄 누군가'라는 약속만 알고, 진짜 저장소는 바깥에서 넣어 줘요. 파이썬에서는 Protocol로 그 약속을 적어요. 카페 앱에서 그렇게 하면 파일이 더 늘고, 얻는 것은 저장소를 가짜로 바꾸기 쉽다는 점 정도예요. 우리는 테스트용 데이터베이스가 이미 있어요. 그래서 규칙만 지키고 멈춰요. 이름을 알아 두면 다른 프로젝트에서 만났을 때 왜 그렇게 했는지 읽을 수 있어요.")

o = [sec("orm")] + head(P6, "14강을 다시 한다면 어디까지 고쳤을까요?")
o.append(note_box(96, 200, 1728, "14강에서 psycopg의 SQL을 SQLAlchemy로 바꿀 때, " + m("orders.py", DOOR) + "와 " + m("menus.py", DOOR) + "의 함수 안쪽을 모두 고쳤어요.", STORE, None, 32))
o.append(p(f"position:absolute;left:96px;top:320px;font-size:32px;font-weight:900;color:{SUB}", "19강의 모양"))
o.append(p(f"position:absolute;left:1000px;top:320px;font-size:32px;font-weight:900;color:{INK}", "지금 모양", fade(1)))
def fbox(x, y, w, t, c, hit, od=None):
    at = fade(od) if od else ""
    look = f"background:{c};color:#FFFFFF" if hit else f"background:#FFFFFF;color:{SUB}"
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:92px;box-sizing:border-box;border-radius:14px;border:4px solid {c if hit else LINE};{look};display:flex;flex-direction:row;align-items:center;justify-content:space-between;padding:0 30px">'
            + p(f"font-family:{MONO};font-size:29px;font-weight:700;color:inherit", t) + p("font-size:26px;font-weight:700;color:inherit", "고쳐요" if hit else "그대로") + '</div>')
o.append(fbox(96, 380, 824, "orders.py", RED, True))
for k, (t_, hit) in enumerate((("orders.py", False), ("order_rules.py", False), ("order_service.py", False), ("order_store.py", True))):
    o.append(fbox(1000, 380 + k * 106, 824, t_, STORE, hit, 1))
o.append(note_box(96, 520, 824, b("웹, 규칙, SQL이 한 함수에", RED) + "<br>SQL만 바꾸려 해도 규칙 줄 사이를 고쳐요. 테스트가 없으면 규칙을 건드렸는지 알기 어려워요", RED, 2, 30))
o.append(note_box(96, 850, 1728, "그려 본 그림이에요. " + b("같은 이름의 함수가 같은 모양을 돌려줄 때", STORE) + " 그래요. 연결을 여는 " + m("db.py", STORE) + "는 어느 쪽이든 고쳐요.", STORE, 3, 31))
W("orm", o, "이미 해 본 일에 대어 보면 저장 칸의 쓸모가 보여요. 14강에서는 SQL을 SQLAlchemy로 바꾸면서 라우터 함수 안쪽을 고쳤어요. 저장 파일이 따로 있었다면 order_store.py의 네 함수 속만 바꾸고 이름과 돌려주는 모양은 그대로 둘 수 있어요. 이 장은 그려 본 것이고 이 강의에서 실제로 옮기지는 않았어요. SQLAlchemy는 딕셔너리 대신 객체를 돌려주니 규칙이 menu[\"soldOut\"]으로 읽던 모양을 맞추는 일도 필요해요. 2강에서는 Next.js 앱의 메뉴 저장을 FastAPI로 진짜 바꿔 봐요. 그때 몇 파일을 고치는지 세어 봐요.")

o = [sec("decide")] + head(P6, "이런 때 나누고, 이런 때 그냥 둬요")
DC = [["전화, 메신저, 관리자 화면처럼 입구가 하나 더 생겼어요", "나눠요", "같은 규칙을 두 번 짜게 돼요"], ["할인, 재고, 포장처럼 규칙이 자꾸 늘어요", "규칙만 떼요", "규칙 시험이 짧아져요. 저장은 그대로 둬도 돼요"], ["넣고 빼기만 하는 화면이에요", "그냥 둬요", "넘겨주기만 하는 함수가 생겨요"],
      ["이번 주에 써 보고 버릴지 정하는 앱이에요", "그냥 둬요", "나누는 시간보다 써 보는 시간이 먼저예요"], ["다음 달에 메신저 주문을 받을지도 몰라요", "아직 둬요", "정말 생기면 테스트를 돌리며 옮겨요"]]
o.append(table(96, 196, 1728, [("이런 때", 800), ("이렇게", 260), ("까닭", 668)], [[e(c) for c in r] for r in DC], 30, 112, attrs=STAGGER(1, 130), colors={(0, 1): RULE, (1, 1): RULE, (2, 1): SUB, (3, 1): SUB, (4, 1): SUB}))
o.append(note_box(96, 890, 1728, "나중에 옮길 수 있게 해 주는 것은 폴더 구조가 아니라 " + b("테스트", SRV) + "예요. 오늘도 48개가 있어서 겁내지 않고 옮겼어요.", SRV, 2, 32))
W("decide", o, "실제로 만나는 다섯 가지 상황이에요. 가장 분명한 신호는 입구가 하나 더 생기는 거예요. 같은 규칙을 다른 파일에 다시 적고 있다면 떼어 낼 때예요. 규칙이 자꾸 느는 때는 규칙 파일만 먼저 떼도 충분해요. 네 파일을 한꺼번에 만들 필요가 없어요. 마지막 줄은 많이들 미리 나누는 경우인데, 생길지 모르는 입구를 위해 지금부터 값을 치르지 않아요. 테스트가 있으면 필요해진 날 옮길 수 있어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [('database "layers_demo" does not exist', "데이터베이스를 안 만들었어요", "createdb 두 줄부터"),
       ("HTTPException: 400: 라떼는 품절이에요", "터미널에서 create_order를 불렀어요", "place_order 부르기"),
       ("violates check constraint \"orders_qty_check\"", "규칙이 잔 수를 안 봐요", "check_order에 잔 수 더하기"),
       ("check_order() takes 2 … but 3 were given", "부르는 쪽만 qty를 넘겨요", "order_rules.py도 고치기"),
       ("assert {'fastapi'} == set()", "안쪽 파일이 웹을 불러와요", "그 import를 입구로 옮기기"),
       ("영수증 작업이 0개예요", "later에 모으기만 했어요", "with 바깥에서 add(*args)")]
o.append(table(96, 196, 1728, [("보이는 것", 720), ("원인", 520), ("해결", 488)], [[e(c) for c in r] for r in TRB], 27, 108, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만날 수 있는 오류를 한 표에 모았어요. 첫 줄은 준비할 때 가장 자주 나와요. 이 강의는 원래 쓰던 shop_demo를 건드리지 않으려고 데이터베이스 이름을 따로 써요. 셋째 줄은 규칙이 비어 있을 때 표의 CHECK가 막아 준 모습이에요. 넷째 줄은 잔 수를 더할 때 두 파일 중 하나만 고치면 나와요. 다섯째 줄은 방향 시험이 알려 주는 말이에요. 어느 파일인지는 그 위의 test_inside_does_not_import_outside 옆 대괄호에 적혀 있어요.")

o = [sec("recap")] + head(PW_, "규칙에서는 화살표가 나가지 않아요")
o.append(zone(96, 210, 300, 210, "입구", DOOR, "받고, 맡기고,<br>자기 말로 답해요", None, None, tfs=34)); o.append(zone(520, 210, 300, 210, "순서", FLOW, "주문 하나를<br>처리하는 차례", None, None, tfs=34))
o.append(zone(944, 210, 300, 210, "규칙", RULE, "import가<br>없어요", None, None, "#EAF5EE", tfs=34)); o.append(zone(1524, 210, 300, 210, "저장", STORE, "SQL만 있어요", None, None, tfs=34))
o += [arrow(404, 315, 510, 315, DOOR, None, 6, 22), arrow(828, 315, 934, 315, FLOW, None, 6, 22)]
o.append(svgpath("rc", "M670,430 L670,470 L1674,470 L1674,436"))
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M670,430 L670,470 L1674,470 L1674,440" fill="none" stroke="{FLOW}" stroke-width="6"/><path d="M1660,456 L1674,434 L1688,456" fill="none" stroke="{FLOW}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
o.append(table(96, 510, 1728, [("오늘 한 일", 620), ("전에는", 520), ("이제는", 588)],
               [["전화로 품절 메뉴 주문", "HTTPException 오류 화면", "까닭 한 줄"], ["전화 주문의 영수증", "작업 0개", "웹과 똑같이 1개"], ["방향이 깨졌을 때", "웹 시험은 몰라요", "test_layers.py가 알려 줘요"]], 29, 76, attrs=STAGGER(1, 100), colors={**{(r, 1): RED for r in range(3)}, **{(r, 2): SRV for r in range(3)}}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:850px;width:1728px;height:130px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.45;color:{INK};word-break:keep-all", "“녹차는 2잔부터 주문할 수 있어요”를 더해 보세요. 고칠 파일은 몇 개인가요? 다음 강의에서는 Next.js 앱의 규칙을 한곳에 모아요.") + '</div>')
W("recap", o, "규칙으로 들어오는 화살표는 있어도 나가는 화살표는 없어요. 이 그림 하나를 기억하면 돼요. 순서에서 저장으로 가는 화살표는 우리가 일부러 남겨 둔 느슨한 곳이에요. 해 보기는 녹차 규칙이에요. order_rules.py에 두 줄을 더하고 test_order_rules.py에 한 줄을 더하면 전화와 웹이 함께 막혀요. 다 해 봤으면 되돌려 두세요. 3강이 이 강의 끝의 코드에서 시작해요. 2강에서는 Next.js 카페 앱에서 같은 문제를 만나요. 주문이 들어오는 길이 둘인데 한쪽만 고쳐서 다른 길로 99잔이 들어와요. 화면이 있는 앱에서 입구와 규칙과 저장이 무엇인지 찾아봐요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "전화 주문을 받아 보니", "ask", "big"), ("Star", RULE, "규칙부터 떼어 내기", "rulefile", "steps48"), ("Database", STORE, "SQL과 순서 옮기기", "store", "map"),
         ("Link", DOOR, "입구를 하나 더 붙이기", "phone", "pass_all"), ("Search", FLOW, "규칙만 시험하고 방향 지키기", "ruletest", "broken"), ("Lightbulb", COST, "언제 나누고 언제 그냥 둘까요", "cost", "decide")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 220 + (i % 3) * 180
    rng_ = f"{page[a_]}–{page[b_]}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:150px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:60px;font-size:60px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:46px;height:46px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:35px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:27px;color:{GRAY}">{rng_}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:810px;width:1728px;font-size:30px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요. FastAPI 19강을 끝낸 코드를 시작 파일로 받아서, 원래 앱은 그대로 두고 새 폴더에서 해요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("전화 주문을 받아 보다 막히는 장면에서 시작해요. 1파트에서 주문 함수에 네 가지 일이 섞여 있는 것을 색으로 봐요. 2파트에서 규칙을, 3파트에서 SQL과 순서를 옮기고, 옮길 때마다 테스트를 돌려요. 4파트에서 전화 입구를 붙이다가 규칙 하나를 빠뜨린 것을 찾아요. 5파트는 규칙만 시험하기와 방향을 지키는 시험이에요. 6파트에서는 나누면 드는 비용이 얼마인지, 언제 안 나누는지 얘기해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-30T03:00:00Z"}, "lists": "js", "title": "규칙을 웹에서 떼어 내기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
