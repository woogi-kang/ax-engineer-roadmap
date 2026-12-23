# Part 2 extra: the two bodies of an arrow function (69 review), asked for by the instructor on 2026-12-08.
# Outputs: tools/arrow/*.js run with Node.js v22.23.5 (`node main.js`), formatted with Prettier 3.8.1.
S_ = '<span style="color:#98C379">'
U_ = '<span style="color:#7F848E">'
Y_ = '<span style="color:#E5C07B">'
PR_ = "<span style='color:#89D185'>$</span> node main.js"


def nstr(*xs):
    return "[ " + ", ".join(f"{S_}'{x}'</span>" for x in xs) + " ]"


ARROW_MAIN = open(os.path.join(HERE, "arrow", "main.js")).read().rstrip("\n").split("\n")
ARROW_OBJ = open(os.path.join(HERE, "arrow", "obj.js")).read().rstrip("\n").split("\n")
ARROW_RED = open(os.path.join(HERE, "arrow", "red.js")).read().rstrip("\n").split("\n")

# --- A: => value vs => { return value }
o = [sec("arrowbody")] + head(P2, "화살표 뒤에 값을 바로 두면 돌려주고, { }로 열면 return을 적어요")
ea = Ed(96, 196, 1000, ARROW_MAIN[6:], fname="main.js", fs=26, start=7, path="js-basics › main.js")
o.append(ea.html())
o.append(ea.tint(1, 0, 1, GR, 0.25))
o.append(tag(ea.end(0) + 30, ea.cy(0), "짧게: 바로 돌려줘요", GR, 1, 24))
o.append(ea.tint(2, 1, 3, BL, 0.30))
o.append(tag(ea.end(2) + 30, ea.cy(2), "풀어서: return으로 돌려줘요", "#6CB6FF", 2, 24))
o.append(ea.tint(3, 4, 3, RED, 0.30))
o.append(tag(ea.end(5) + 30, ea.cy(5), "return이 없어요", "#FF7B72", 3, 24))
o.append(term(1140, 196, 684, [PR_, nstr("아메리카노", "라떼", "모카"), nstr("아메리카노", "라떼", "모카"),
                               f"[ {U_}undefined</span>, {U_}undefined</span>, {U_}undefined</span> ]"], 24, rise(1)))
o.append(box(3, 1150, 245 + 3 * 37.2 - 4, 560, 44, RED, 4, 8))
o.append(note(1140, 420, 684, "a와 b는 같은 배열이에요. c는 함수가 아무것도 돌려주지 않아서 칸마다 undefined가 담겼어요.", SUB, 24, rise(3)))
JY = ea.top + ea.h + 50
o.append(fixline(96, JY, 830, "{menus.map((m) => (\n  <MenuCard key={m.id} … />\n))}", 4, GR, "JSX에서 짧게: ( )는 여러 줄을 묶는 괄호", 24))
o.append(fixline(994, JY, 830, "{menus.map((m) => {\n  return <MenuCard key={m.id} … />;\n})}", 4, BL, "JSX에서 풀어서: return을 꼭 적어요", 24))
o.append(why("한 줄로 값이 나오면 짧게 써서 return을 빼먹을 일을 없애요.", 5))
W("arrowbody", o, "map에 넘기는 화살표 함수는 몸통을 두 가지로 쓸 수 있어요. 자바스크립트 4강에서 배운 내용이에요. 화살표 뒤에 값을 바로 두면 그 값을 돌려줘요. a가 이 모양이에요. 화살표 뒤를 중괄호로 열면 여러 줄을 쓸 수 있는 대신, 돌려줄 값을 return으로 적어야 해요. b가 이 모양이고 결과는 a와 같아요. c처럼 중괄호를 열고 return을 빼면 함수가 아무것도 돌려주지 않아요. 그래서 칸마다 undefined가 담긴 배열이 나와요. JSX에서도 같아요. 카드가 여러 줄이면 소괄호로 묶어서 바로 돌려주고, 중괄호로 열었다면 return을 적어요. React에서 return을 빼먹으면 카드가 하나도 안 나와요. 5파트에서 실제 화면으로 봐요." + " 출력은 Node.js로 node main.js를 실제로 실행한 결과예요. 코드는 Prettier 3.8.1로 정리했어요.")

# --- B: returning an object needs ({ })
o = [sec("arrowobj")] + head(P2, "객체를 바로 돌려줄 때는 ({ })로 감싸요")
eo = Ed(96, 196, 1000, ARROW_OBJ[5:], fname="main.js", fs=28, start=6, path="js-basics › main.js")
o.append(eo.html())
o.append(eo.tint(1, 0, 3, RED, 0.30))
o.append(tag(eo.end(1) + 30, eo.cy(1), "몸통의 { }로 읽었어요", "#FF7B72", 1, 24))
o.append(eo.tint(2, 3, 1, GR, 0.25))
o.append(term(1140, 196, 684, [PR_, f"[ {U_}undefined</span>, {U_}undefined</span> ]", f"[ {{ name: {S_}'아메리카노'</span> }}, {{ name: {S_}'라떼'</span> }} ]"], 22, rise(1)))
o.append(box(1, 1150, 245 + 1 * 34, 330, 36, RED, 4, 8))
o.append(box(2, 1150, 245 + 2 * 34, 610, 36, GR, 4, 8))
OY = eo.top + eo.h + 50
o.append(note(96, OY, 1000, "{ name: m.name }만 적으면 JS는 { }를 객체가 아니라 함수 몸통으로 읽어요. 저장하면 Prettier가 줄을 나눠서 몸통이라는 게 보여요. 몸통에는 return이 없으니 undefined예요.", INK, 26, rise(3)))
o.append(fixline(96, OY + 170, 1000, "menus.map((m) => ({ name: m.name }))", 4, GR, "객체는 소괄호로 한 번 더", 26))
o.append(note(1140, 420, 684, "자바스크립트 5강의 오류와 함정에서 본 ({ })예요. 카드(JSX)를 돌려줄 때는 이 문제가 없어요.", SUB, 24, rise(4)))
W("arrowobj", o, "화살표 뒤에 객체를 바로 두고 싶을 때 함정이 하나 있어요. 자바스크립트 5강에서 본 내용이에요. 중괄호로 시작하면 JS는 그것을 객체가 아니라 함수 몸통으로 읽어요. 저장하면 Prettier가 중괄호 안을 다음 줄로 내려서 몸통이라는 게 드러나요. 몸통에 return이 없으니 결과는 undefined 두 개예요. 객체를 바로 돌려줄 때는 소괄호로 한 번 더 감싸요. 그러면 객체가 담긴 배열이 나와요. MenuCard처럼 JSX를 돌려줄 때는 꺾쇠로 시작하니 이 문제가 없어요." + " 출력은 Node.js로 node main.js를 실제로 실행한 결과예요. 7~9번째 줄은 Prettier 3.8.1이 정리한 모양이에요.")

# --- C: reduce, and when to use which
o = [sec("arrowwhen")] + head(P2, "계산이 여러 줄이면 풀어서 써요. reduce도 같아요")
er = Ed(96, 196, 1000, ARROW_RED[6:], fname="main.js", fs=26, start=7, path="js-basics › main.js")
o.append(er.html())
o.append(er.tint(1, 0, 1, GR, 0.25))
o.append(tag(er.end(1) + 30, er.cy(1), "↑ 더하기 하나라 짧게", GR, 1, 24, lead=False))
o.append(er.tint(2, 3, 6, BL, 0.30))
o.append(tag(er.end(5) + 30, er.cy(5), "if가 들어가요: 풀어서", "#6CB6FF", 2, 24))
o.append(term(96, er.top + er.h + 30, 1000, [PR_, f"{Y_}15000</span>", f"{Y_}10000</span>"], 24, rise(2)))
o.append(sat_label(96, er.top + er.h + 30 + 190, "품절인 라떼 5000원을 빼고 더해서 10000원이에요 (자바스크립트 6강의 reduce)", GRAY, rise(2), 22))
WH = [("한 줄로 값이 나와요", "(m) => m.price", GR),
      ("JSX가 여러 줄이에요", "(m) => (\n  <MenuCard … />\n)", GR),
      ("객체를 바로 돌려줘요", "(m) => ({ name: m.name })", GR),
      ("if나 const가 필요해요", "(m) => {\n  …\n  return 값;\n}", BL)]
yy = 200
for k, (when, code, c) in enumerate(WH):
    nlines = code.count("\n") + 1
    hh = 70 + nlines * 34
    o.append(f'<div{rise(3)}{DELAY(k * 80)} style="position:absolute;left:1140px;top:{yy}px;width:684px;height:{hh}px;box-sizing:border-box;border-top:2px solid {LINE};padding-top:12px">'
             + p(f"font-size:24px;font-weight:700;color:{INK}", e(when))
             + p(f"margin-top:6px;font-family:{MONO};font-size:23px;line-height:34px;white-space:pre;color:{c}", light(code)) + '</div>')
    yy += hh + 14
W("arrowwhen", o, "언제 어느 쪽을 쓸지 정리해요. 자바스크립트 6강의 reduce로 메뉴 가격을 더해 볼게요. 더하기 하나로 끝나면 짧게 써요. sum + m.price가 바로 돌려줄 값이에요. 품절 메뉴는 빼고 더하려면 if가 필요해요. if는 값이 아니라 문장이라서 짧은 모양에 못 넣어요. 그래서 중괄호로 열고, 품절이면 sum을 그대로, 아니면 더한 값을 return해요. 결과는 15000과 10000이에요. 오른쪽 표처럼 한 줄로 값이 나오면 짧게, JSX가 여러 줄이면 소괄호로 묶고, 객체는 소괄호로 감싸고, if나 const가 필요하면 풀어서 return을 적어요." + " 출력은 Node.js로 node main.js를 실제로 실행한 결과예요.")
