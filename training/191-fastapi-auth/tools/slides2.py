# Slides of FastAPI 13강, part 5 to the end, the order, the toc and deck.json. Run through gen.py after slides1.py.

# =====================================================================================================================
# Part 5: the admin, and my orders
# =====================================================================================================================
P5 = "5. 관리자와 고객의 권한 나누기"
o = [sec("get_admin")] + head(P5, "상품을 바꾸는 세 요청에 get_admin 추가하기")
a_, b_ = fn_range(AUTH, "def get_admin")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 27)
o.append(ed.html())
o.append(ed.under(1, 2, "status_code=403", RED))
o.append(tag(ed.end(0) + 40, ed.cy(0), "get_user가 먼저 실행돼요", lt(CLI), 1, 25))
om = F["s190/products.py"]
chg = [k for k, l in enumerate(PRODUCTS) if "dependencies=[Depends(get_admin)]" in l]
old = [k for k, l in enumerate(om) if l.startswith(("@router.post", "@router.put", "@router.delete"))]
imp = next(k for k, l in enumerate(PRODUCTS) if l.startswith("from auth"))
e1 = PYED(96, ed.top + ed.h + 28, 1728, [], 1, 3, 26, fname="products.py · 12강", lines=[om[k] for k in old], attrs=fade(2))
o.append(e1.html())
e2 = PYED(96, e1.top + e1.h + 28, 1728, [], 1, 4, 26, fname="products.py · 13강", lines=[PRODUCTS[imp]] + [PRODUCTS[k] for k in chg], attrs=fade(3))
o.append(e2.html())
for k in range(1, 4):
    o.append(e2.under(3, k, "dependencies=[Depends(get_admin)]", OR))
o.append(why("함수 안에서 사용자 정보를 쓰지 않을 때는 매개변수 대신 dependencies에 적어요.", 4))
W("get_admin", o, "get_admin은 get_user에서 찾은 사용자의 isAdmin을 확인하고, 관리자가 아니면 403을 보내요. products.py에서는 auth의 get_admin을 import하고 POST, PUT, DELETE의 데코레이터에 dependencies를 추가해요. 경로 함수 안의 코드는 바꾸지 않아요. 상품 목록은 누구나 봐야 하니 GET 두 개도 그대로 둬요. 함수 안에서 사용자 정보가 필요하면 user=Depends(get_user)처럼 매개변수에 적어요. 24쪽의 주문 함수가 그 경우예요. 아래 두 창에는 바뀐 줄만 모아서 줄 번호가 실제와 달라요.")

o = [sec("boss")] + head(P5, "관리자로 바꾸면 쓰던 토큰에도 바로 적용돼요")
A1, A3 = SC["admin1"], SC["admin3"]
rows = [("cmd", A1[1]["cmd"]), ("err", first(A1[1])), ("out", last(A1[1])), ("cmd", A1[2]["cmd"]), ("out", last(A1[2]))]
t1 = T(96, 196, 1728, rows, 24, "터미널 · haneul의 토큰으로 삭제, boss 가입")
o.append(t1.html())
o.append(t1.box(1, 1, "403 Forbidden", RED))
o.append(t1.under(2, 3, '"isAdmin": true', RED))
o.append(t1.box(2, 4, '"isAdmin":false', SRV))
o.append(tag(t1.xs(4, t1.lines[4][1]) + 40, t1.y(4), "본문에 적은 isAdmin은 무시해요", lt(SRV), 2, 25))
rows = [("cmd", A3[0]["cmd"]), ("err", first(A3[0])), ("cmd", A3[1]["cmd"]), ("out", last(A3[1])), ("cmd", A3[2]["cmd"]), ("ok", first(A3[2]))]
t2 = T(96, t1.top + t1.h + 30, 1728, rows, 24, "터미널 · boss로 로그인한 토큰 $BOSS", fade(3))
o.append(t2.html())
i_ = t2.find("UPDATE 1")
o.append(t2.mark(4, t2.find("UPDATE users"), "is_admin = true", OR))
o.append(t2.box(5, len(t2.lines) - 1, "204 No Content", SRV))
o.append(tag(t2.xs(len(t2.lines) - 1, t2.lines[-1][1]) + 40, t2.y(len(t2.lines) - 1), "토큰은 그대로인데 이번에는 삭제됐어요", lt(SRV), 5, 25))
o.append(why("API에 관리자로 바꾸는 기능이 없으면 고객이 요청을 고쳐서 관리자가 될 수 없어요.", 6))
W("boss", o, "고객 haneul의 토큰으로 DELETE를 보내면 403을 받아요. boss로 가입할 때 본문에 isAdmin을 true로 적어 봤지만, UserIn 모델에 없는 필드라서 무시되고 false로 저장됐어요. 그래서 boss의 토큰으로 보낸 첫 DELETE도 403이에요. 관리자는 psql에서 UPDATE로 지정해요. 데이터베이스에 접속할 수 있는 사람만 할 수 있는 작업이에요. 그다음 같은 토큰으로 DELETE를 다시 보내면 204가 와요. 요청마다 users 테이블에서 관리자인지 확인하므로 토큰을 새로 받을 필요가 없어요. 반대로 is_admin을 false로 바꾸면 다음 요청부터 403을 받아요.")

o = [sec("orders")] + head(P5, "주문에는 토큰에서 찾은 사용자 번호를 저장해요")
a_, b_ = fn_range(ORDERS, "def read_orders")
a2, b2 = fn_range(ORDERS, "def create_order")
ed = PYED(96, 196, 1728, ORDERS, a_, b_, 27, fname="orders.py")
o.append(ed.html())
o.append(ed.boxw(1, 1, "user=Depends(get_user)", CLI))
o.append(ed.under(2, ed.find("WHERE user_id"), "WHERE user_id = %s", CLI))
o.append(tag(ed.end(ed.find('if user["isAdmin"]')) + 40, ed.cy(ed.find('if user["isAdmin"]')), "관리자는 모든 주문을 봐요", lt(OR), 2, 25))
i_ = next(k for k, l in enumerate(ORDERS) if "INSERT INTO orders" in l)
e2 = PYED(96, ed.top + ed.h + 30, 1728, ORDERS, i_, b2, 27, fname="orders.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.boxw(3, 1, "user_id", CLI))
o.append(e2.boxw(3, len(e2.lines) - 1, 'user["id"]', CLI))
o.append(tag(e2.end(len(e2.lines) - 1) + 40, e2.cy(len(e2.lines) - 1), "토큰에서 찾은 번호", lt(CLI), 4, 25))
o.append(why("WHERE를 빼면 로그인한 고객 누구나 모든 주문을 봐요. 로그인 확인만으로는 부족해요.", 5))
W("orders", o, "주문 함수 두 개는 함수 안에서 사용자 정보를 쓰므로 매개변수에 user=Depends(get_user)를 적어요. 목록을 조회할 때 관리자에게는 모든 주문을 보내고, 고객에게는 WHERE user_id로 찾은 자기 주문만 보내요. 주문을 저장할 때는 INSERT에 user_id 열을 추가하고 토큰에서 찾은 사용자의 id를 넣어요. 로그인 기능이 있어도 WHERE 조건을 빠뜨리면 다른 고객의 주문이 모두 나와요. 실제 서비스에서도 자주 나는 사고라서, 다음 파트에서 이 규칙을 테스트로 적어 둬요.")

o = [sec("mine")] + head(P5, "본문에 남의 번호를 적어도 토큰의 사용자로 저장돼요")
OD = SC["orders"]
rows = [("cmd", OD[2]["cmd"]), ("out", last(OD[2])), ("cmd", OD[6]["cmd"])] + kinds(clean(OD[6]["out"]))
t1 = T(96, 196, 1728, rows, 24, "터미널 · 2번 사용자 bada의 토큰", min_fs=22)
o.append(t1.html())
i_ = t1.find('"userId": 1')
o.append(t1.box(1, i_, '"userId": 1', RED))
o.append(tag(t1.xs(t1.find('{"id":2'), t1.lines[t1.find('{"id":2')][1]) + 40, t1.y(t1.find('{"id":2')), "본문에 1번이라고 적었어요", lt(RED), 1, 25))
i_ = next(k for k, (_, l) in enumerate(t1.lines) if re.match(r"  2 \| +3 \|", l))
o.append(t1.mark(2, i_, "|       2 |", SRV))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 60, t1.y(i_), "user_id에는 bada의 번호 2가 저장돼요", lt(SRV), 2, 25))
rows = []
for r in OD[3:6]:
    rows += [("cmd", r["cmd"]), ("out", last(r))]
t2 = T(96, t1.top + t1.h + 28, 1728, rows, 24, "터미널 · 같은 주소, 다른 토큰", fade(3))
o.append(t2.html())
for k, (t_, c_) in enumerate((("haneul은 1번 주문만", CLI), ("bada는 2번 주문만", MAG), ("관리자 boss는 모든 주문", OR))):
    o.append(tag(t2.xs(k * 2, t2.lines[k * 2][1]) + 40, t2.y(k * 2), t_, lt(c_), 3, 25))
o.append(caption(t2.top + t2.h + 26, "9강 my-shop의 주문 버튼은 토큰을 보내지 않아서 이제 401을 받아요", 4, SUB, 30))
W("mine", o, "bada가 본문에 userId를 1로 적어 haneul의 이름으로 주문하려고 했어요. OrderIn에 없는 필드라서 무시되고, 테이블에는 토큰에서 찾은 2번이 저장됐어요. 본문은 보내는 사람이 마음대로 적을 수 있으니, 누구의 주문인지는 토큰으로만 정해요. 아래는 GET /orders를 세 사람의 토큰으로 보낸 결과예요. 고객은 자기 주문만, 관리자는 두 주문을 모두 받아요. 9강에서 만든 my-shop 화면은 토큰을 보내지 않아서 이제 주문 버튼을 누르면 401을 받아요. 화면에 로그인을 추가하려면 토큰을 브라우저 어디에 저장할지부터 정해야 해서 이 강의에서는 다루지 않아요.")

# =====================================================================================================================
# Part 6: tests
# =====================================================================================================================
P6 = "6. 실패한 테스트 고치기"


def tlines(name):
    return [l for l in clean(SC[name][0]["out"]).split("\n")]


def trows(ls):
    out = []
    for l in ls:
        k = "err" if l.startswith(("FAILED", "E  ", "ERROR", ">")) or " failed" in l else "ok" if re.search(r"=+ \d+ passed", l) or l.endswith("PASSED") else "dim" if l.startswith("(") else "out"
        out.append((k, l))
    return out


br = tlines("t_broken")
o = [sec("broken")] + head(P6, "12강 테스트 14개 중 11개가 401로 실패해요")
sm = [l.replace("\\ube44\\uc2f8\\uc694", "\\ube44…") for l in br if l.startswith("FAILED")]
rows = [("cmd", "uv run pytest")] + trows([re.sub(r" {3,}\[", "  [", l) for l in br if re.match(r"test_\w+\.py [.FE]+", l)] + ["(실패 11개의 자세한 화면은 줄였어요)"] + sm + [br[-1].strip("= ") if br[-1].strip() else br[-2].strip("= ")])
t1 = T(96, 196, 1180, rows, 25, "터미널 · shop-api")
o.append(t1.html())
o.append(t1.lsp(1, 1, 2, OR))
o.append(lspot_off(2))
for k in range(t1.find("FAILED"), t1.find("FAILED") + 11):
    o.append(t1.mark(2, k, "assert 401", RED))
o.append(note_box(1320, 210, 504, b("통과한 3개", SRV) + "<br>상품을 조회하는 테스트예요. 로그인하지 않아도 되는 요청이라 그대로 통과해요", SRV, 1, 29))
o.append(note_box(1320, 420, 504, b("실패한 11개", RED) + "<br>토큰 없이 상품을 바꾸거나 주문해서 모두 401을 받았어요", RED, 2, 29))
o.append(note_box(1320, 640, 504, b("고칠 곳", OR) + "<br>이 목록에 나온 테스트에 토큰을 추가하면 돼요", OR, 3, 29))
W("broken", o, "로그인을 추가하고 12강의 테스트를 그대로 실행했더니 14개 중 11개가 실패했어요. 맨 아래 요약을 보면 11개가 모두 401을 받았어요. 상품 등록과 주문에 토큰이 필요하도록 바꿨는데 테스트에서는 토큰을 보내지 않기 때문이에요. 통과한 3개는 상품을 조회하는 테스트라서 결과가 같아요. 파이썬 19강에서는 테스트가 실패하면 정해 둔 규칙을 보고 함수와 테스트 중 어느 쪽을 고칠지 정했어요. 이번에는 규칙이 바뀌었으니 테스트를 고쳐요. pytest에서는 한글이 든 테스트 이름이 유니코드 번호로 나와서 뒷부분을 줄였어요.")

o = [sec("conftest")] + head(P6, "로그인한 고객과 관리자를 준비하는 fixture")
CF = F["s191/conftest.py"]
a_ = next(k for k, l in enumerate(CF) if l.startswith("def login")) + 1
ed = PYED(96, 196, 1160, CF, a_, len(CF), 25, fname="conftest.py")
o.append(ed.html())
G = [("login", "가입하고 로그인한 뒤 헤더 딕셔너리를 반환해요", TOK, ed.find("def login"), 4), ("customer", "고객 하늘의 토큰이 든 헤더예요", CLI, ed.find("def customer") - 1, 3), ("admin", "가입한 뒤 DB에서 관리자로 바꿔요", OR, ed.find("def admin") - 1, 5)]
for k, (nm, d_, c_, l_, n_) in enumerate(G):
    o.append(ed.lsp(k + 1, l_, n_, c_))
    o.append(note_box(1300, ed.ly(l_), 524, m(nm, c_) + "<br>" + f'<span style="font-size:27px">{d_}</span>', c_, k + 1, 30))
o.append(lspot_off(4))
TO, TN = F["s190/test_orders.py"], F["s191/test_orders.py"]
i_, j_ = TO.index("def test_create_order(client):"), TN.index("def test_create_order(client, customer):")
e2 = PYED(96, ed.top + ed.h + 26, 1728, TN, j_ + 1, j_ + 2, 27, fname="test_orders.py", attrs=fade(4))
o.append(e2.html())
o.append(e2.boxw(5, 0, "customer", CLI))
o.append(e2.under(5, 1, "headers=customer", CLI))
o.append(caption(e2.top + e2.h + 20, "주문 테스트에는 customer, 상품을 바꾸는 테스트에는 admin을 써요. 다시 실행하면 " + b(tlines("t_fixed")[-1].strip("= ").split(" in ")[0], SRV), 5, size=30))
W("conftest", o, "12강에서 만든 conftest.py에 함수 하나와 fixture 두 개를 추가해요. login은 일반 함수예요. 이름을 받아 가입하고 로그인한 뒤 Authorization 헤더를 딕셔너리로 반환해요. customer는 고객의 헤더, admin은 관리자의 헤더를 준비하는 fixture예요. 관리자로 바꾸는 API는 없으니 admin에서는 테이블을 직접 수정해요. client와 conn이 같은 연결을 쓰기 때문에 가입한 사용자도 테스트가 끝나면 ROLLBACK돼요. 테스트의 매개변수에 customer나 admin을 적고 요청에 headers를 추가해요. 요청이 성공하거나 실패하는 조건은 그대로라서 기대하는 상태 코드는 바꾸지 않아요. 고친 뒤 14개가 모두 통과했어요.")

o = [sec("newtests")] + head(P6, "거절해야 하는 요청을 확인하는 테스트 9개")
TA = F["s191/test_auth.py"]
a_, b_ = fn_range(TA, "def test_customer_cannot_change_products")
ed = PYED(96, 196, 1728, TA, a_, b_, 27, fname="test_auth.py")
o.append(ed.html())
o.append(ed.tint(1, 2, 3, OR, 0.18))
ta = [re.sub(r" {3,}\[", "  [", l) for l in tlines("t_auth") if "PASSED" in l]
t1 = T(96, ed.top + ed.h + 26, 1100, [("cmd", "uv run pytest test_auth.py -v")] + trows([l.split("  [")[0] for l in ta]) + trows([tlines("t_auth")[-1].strip("= ")]), 25, "터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(note_box(1240, t1.top + 6, 584, b("401을 받아야 하는 요청", RED) + "<br>토큰 없음, 틀린 비밀번호, 없는 이름, 만료된 토큰, 다른 키의 토큰", RED, 3, 28))
o.append(note_box(1240, t1.top + 186, 584, b("비밀번호 저장", MAG) + "<br>응답과 테이블에 비밀번호 원문이 남지 않아요", MAG, 3, 28))
o.append(note_box(1240, t1.top + 326, 584, b("고객의 권한", OR) + "<br>상품을 바꿀 수 없고, 자기 주문만 조회해요", OR, 3, 28))
W("newtests", o, "성공하는 요청만 테스트하면 권한 확인을 빠뜨려도 모두 통과해요. 그래서 거절해야 하는 요청도 테스트로 적어요. 위의 테스트에서는 고객의 토큰으로 상품을 등록하고, 수정하고, 삭제해요. 세 요청 모두 403을 받아야 통과해요. 나머지 여덟 개에서는 로그인 실패, 이름 중복, 비밀번호 저장, 만료된 토큰, 자기 주문 조회를 확인해요. 만료된 토큰은 30분을 기다리지 않고 지난 시각을 넣어 만들어요. 12강 테스트와 함께 실행하면 23개가 통과해요. 여러 요청이 동시에 들어올 때 생기는 문제나 HTTPS 설정은 이 테스트로 확인하지 못해요.")

o = [sec("hole")] + head(P6, "get_admin 하나를 빠뜨리면 실패하는 테스트")
hd = [k for k, l in enumerate(PRODUCTS) if l.startswith("@router.delete")][0]
ed = PYED(96, 196, 1728, [], hd + 1, hd + 2, 29, fname="products.py", lines=['@router.delete("/{product_id}", status_code=204)', PRODUCTS[hd + 1]])
o.append(ed.html())
o.append(tag(ed.end(0) + 40, ed.cy(0), "dependencies가 빠졌어요", lt(RED), 1, 27))
ho = tlines("t_hole")
i_ = next(k for k, l in enumerate(ho) if l.startswith(">"))
body_ = [l[:104] + "…" if len(l) > 104 else l for l in ho[i_ - 3:i_ + 3]]
rows = [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)")] + trows(body_) + trows([l for l in ho if l.startswith("FAILED")] + [ho[-1].strip("= ")])
t1 = T(96, ed.top + ed.h + 28, 1728, rows, 28, "터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(t1.box(3, t1.find("assert 204 == 403"), "assert 204 == 403", RED))
o.append(tag(t1.xs(t1.find("assert 204 == 403"), t1.lines[t1.find("assert 204 == 403")][1]) + 40, t1.y(t1.find("assert 204 == 403")), "403을 받아야 하는데 삭제됐어요", lt(RED), 3, 27))
o.append(caption(t1.top + t1.h + 32, "새 주소를 만들 때는 거절해야 하는 요청의 테스트도 함께 적어요", 4, size=34))
W("hole", o, "DELETE의 데코레이터에서 dependencies를 지우고 테스트를 실행했어요. 고객의 토큰으로 볼펜이 삭제되고 204가 와서, 403이어야 하는 테스트가 실패했어요. 23개 중 하나만 실패했고, 오류가 난 줄에 delete 요청이 나와 있어서 고칠 곳을 바로 찾을 수 있어요. 이 테스트가 없으면 관리자의 삭제는 평소처럼 되고 오류도 나지 않아서, 권한 확인이 빠진 줄 모르고 배포하게 돼요. 확인한 뒤에는 지운 부분을 되돌려요.")

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
P7 = "7. 자주 나는 오류"


def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


o = [sec("e_key")] + head(P7, "SECRET_KEY가 없거나 짧으면 서버가 시작되지 않아요")


def tail_err(name):
    ls = [l.rstrip() for l in clean(SC[name][0]["out"]).split("\n")]
    i = max(k for k, l in enumerate(ls) if l.startswith("ValidationError"))
    return ls[i:i + 3]


t1 = T(96, 196, 1728, [("cmd", "uv run fastapi dev"), ("dim", "(위쪽 화면은 줄였어요)")] + [("err" if k < 2 else "out", l) for k, l in enumerate(tail_err("e_key"))], 25, "서버 터미널 · .env에 SECRET_KEY가 없을 때")
o.append(t1.html())
o.append(t1.box(1, t1.find("secret_key"), "secret_key", RED))
o.append(t1.mark(2, t1.find("input_value"), "input_value", OR))
t2 = T(96, t1.top + t1.h + 28, 1728, [("cmd", "uv run fastapi dev"), ("dim", "(위쪽 화면은 줄였어요)")] + [("err" if k < 2 else "out", l) for k, l in enumerate(tail_err("e_short"))], 25, "서버 터미널 · SECRET_KEY=cafe1234일 때", fade(3))
o.append(t2.html())
o.append(t2.box(3, t2.find("at least 32 characters"), "at least 32 characters", RED))
o.append(note_box(96, t2.top + t2.h + 34, 1728, b("이 화면을 다른 곳에 붙여 넣기 전에 input_value를 지우세요. ", RED) + ".env에 적은 비밀번호나 키가 그대로 나오기도 해요. 질문 글이나 AI 대화에 올릴 때도 마찬가지예요.", RED, 4, 30))
o.append(fix(t2.top + t2.h + 160, m("openssl rand -hex 32", SRV) + "로 만든 값을 .env의 SECRET_KEY에 적어요", 5))
W("e_key", o, "settings.py에 secret_key를 추가했는데 .env에 값이 없으면 서버가 시작되지 않아요. 11강에서 본 것처럼, 고객이 로그인하다가 오류를 만나기 전에 서버를 시작할 때 알게 돼요. 메시지는 끝부분부터 읽어요. 위 창에는 secret_key가 없다고, 아래 창에는 32자보다 짧다고 나와 있어요. input_value에는 .env에서 읽은 값이 나와요. 짧은 키는 전체가 보이고, .env의 내용에 따라 데이터베이스 비밀번호가 보이기도 해요. 질문 글에 붙여 넣기 전에 이 부분을 지우세요.")

o = [sec("e_bearer")] + head(P7, "Bearer를 빠뜨리면 올바른 토큰도 401을 받아요")
r5 = me[4]
t1 = T(96, 196, 1728, [("cmd", r5["cmd"]), ("err", first(r5)), ("out", last(r5)), ("cmd", me[1]["cmd"]), ("ok", first(me[1])), ("out", last(me[1]))], 30, "요청을 보내는 터미널")
o.append(t1.html())
o.append(t1.box(1, 0, "$TOKEN", RED))
o.append(t1.box(2, 3, "Bearer $TOKEN", SRV))
yy = t1.top + t1.h + 50
o.append(table(96, yy, 1728, [("401의 detail", 640), ("401을 보낸 곳", 480), ("확인할 것", 608)],
               [["Not authenticated", "get_token", "헤더 이름, Bearer와 빈칸, 비어 있는 $TOKEN"], ["다시 로그인해 주세요", "get_user", "30분 만료, 바뀐 SECRET_KEY, 탈퇴한 사용자"], ["이름이나 비밀번호가 달라요", "POST /token", "username과 password 값"]],
               28, 96, attrs=STAGGER(3, 110), colors={(0, 0): RED, (1, 0): RED, (2, 0): RED}, mono_cols=(1,)))
o.append(fix(yy + 400, "응답의 " + m("detail", SRV) + "을 읽고 401을 보낸 곳부터 확인해요", 4))
W("e_bearer", o, "올바른 토큰을 보내도 Bearer를 빠뜨리면 401을 받아요. get_token에서는 Bearer로 시작하는 값만 토큰으로 읽기 때문이에요. 이 API에서 401을 보내는 곳은 세 군데이고 안내가 서로 달라요. Not authenticated는 헤더에서 토큰을 찾지 못했다는 뜻이고, 다시 로그인해 주세요는 토큰이 잘못됐거나 만료됐다는 뜻이에요. 이름이나 비밀번호가 달라요는 로그인에 실패했을 때 나와요. 터미널을 새로 열면 TOKEN 변수가 비어 있어서 Not authenticated를 받아요. SECRET_KEY를 바꾸면 예전 키로 만든 토큰은 모두 쓸 수 없어요.")

os_ = tlines("t_oldsql")
o = [sec("e_sql")] + head(P7, "서버는 정상인데 테스트만 실패하면 shop_test를 확인해요")
el_ = next(l for l in os_ if "UndefinedTable" in l and l.startswith("E  "))
t1 = T(96, 196, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)"), ("err", el_), ("dim", "(중간 화면은 줄였어요)"), ("err", os_[-1].strip("= "))], 28, "터미널 · shop_test에 새 shop.sql을 실행하지 않았을 때")
o.append(t1.html())
o.append(t1.box(1, 2, 'relation "users" does not exist', RED))
so = SC["old_code"][0]
sl = [l for l in so["server"] if "NotNullViolation" in l]
t2 = T(96, t1.top + t1.h + 34, 1728, [("cmd", so["cmd"]), ("err", first(so)), ("dim", "(서버 터미널)"), ("err", sl[0])], 24, "터미널 · 테이블은 13강, 코드는 12강일 때", fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find('column "user_id"'), 'column "user_id"', RED))
o.append(fix(t2.top + t2.h + 40, "두 데이터베이스에서 " + m("shop.sql", SRV) + "을 실행하고, 코드도 모두 고친 다음 서버를 실행해요", 3))
W("e_sql", o, "새 shop.sql을 shop_demo에서만 실행하면 서버는 정상인데 테스트가 많이 실패해요. UndefinedTable은 shop_test에 users 테이블이 없다는 뜻이에요. 테스트는 shop_test를 쓰니 여기에서도 shop.sql을 실행해요. 아래는 테이블만 새로 만들고 orders.py를 아직 고치지 않았을 때의 결과예요. 12강 코드에서는 user_id를 저장하지 않아서 NOT NULL 규칙에 걸리고 500이 나요. 테이블을 바꿨으면 코드도 함께 바꿔야 해요. 이미 운영하는 서비스라면 테이블과 코드 가운데 무엇을 먼저 배포할지도 정해야 해요.")

# =====================================================================================================================
# Part 8: before production
# =====================================================================================================================
P8 = "8. 운영하기 전에 필요한 것"
o = [sec("brute")] + head(P8, "비밀번호를 100번 틀려도 101번째 로그인이 성공해요")
BR = SC["brute"]
t1 = T(96, 196, 1728, [("cmd", BR[0]["cmd"]), ("err", last(BR[0])), ("cmd", BR[1]["cmd"]), ("ok", first(BR[1]))], 27, "터미널 · 비밀번호를 하나씩 넣어 보는 사람", min_fs=26)
o.append(t1.html())
i_ = t1.find("100 401")
o.append(t1.box(1, i_, "100 401", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "100번 모두 401. 횟수 제한이 없어요", lt(RED), 1, 28))
o.append(tag(t1.xs(len(t1.lines) - 1, t1.lines[-1][1]) + 40, t1.y(len(t1.lines) - 1), "101번째 요청에서 로그인 성공", lt(RED), 2, 28))
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, b("흔한 비밀번호부터 시도해요") + "<br>Argon2는 한 번 비교하는 시간을 늘릴 뿐 횟수를 제한하지 않아요. 흔한 비밀번호는 금방 알아내요.", RED, 3, 30))
o.append(note_box(990, yy, 834, b("서버 메모리도 부족해져요") + "<br>로그인 한 번에 메모리 64MiB를 써요. 요청이 한꺼번에 들어오면 메모리가 모자랄 수 있어요.", OR, 3, 30))
o.append(caption(yy + 230, "이름과 IP마다 실패한 횟수를 세고, 많이 틀리면 잠시 동안 429를 보내야 해요", 4, size=34))
W("brute", o, "틀린 비밀번호를 100번 보냈더니 401이 100번 왔고, 곧바로 올바른 비밀번호를 보내자 200이 왔어요. 실패한 횟수를 세지 않기 때문이에요. Argon2는 해시가 유출됐을 때 비밀번호를 대입해 보는 속도를 늦춰요. 로그인 주소로 비밀번호를 계속 보내는 시도는 횟수를 제한해서 막아야 하고, 제한을 넘은 요청에는 429 Too Many Requests를 보내요. 17강에서 Redis로 이 제한을 만들어요. 메모리가 모자랄 수 있다는 설명은 설정값 64MiB로 계산한 것이고, 서버가 멈출 때까지 시험해 보지는 않았어요. seq 1 100은 1부터 100까지 숫자를 만들고, uniq -c는 같은 줄이 몇 번 나왔는지 세요. 이 명령은 내 컴퓨터의 연습 서버에만 보내세요.")

o = [sec("stolen")] + head(P8, "유출된 토큰은 로그아웃해도 만료될 때까지 유효해요")
X0, X1, yL = 200, 1720, 470
def tx(mn): return X0 + (X1 - X0) * mn / 34
o.append(arrow(X0 - 60, yL, X1 + 60, yL, GRAY, None, 5, 18))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{tx(0):.0f}px;top:{yL - 34}px;width:{tx(30) - tx(0):.0f}px;height:68px;border-radius:10px;background:{TOK};opacity:.25"></div>')
o.append(p(f"position:absolute;left:{tx(0):.0f}px;top:{yL - 86}px;font-size:28px;font-weight:700;color:{TOK}", "토큰이 유효한 30분", fade(1)))
for mn, t_, d_, c_, od, up in ((0, "14:00", "로그인", TOK, 1, False), (8, "14:08", "토큰이 유출됨", RED, 2, False), (17, "14:17", "로그아웃<br>(브라우저에서 토큰을 지움)", CLI, 3, False), (30, "14:30", "만료, 이후 401", SRV, 4, False)):
    o.append(f'<div{fade(od)} style="position:absolute;left:{tx(mn) - 14:.0f}px;top:{yL - 14}px;width:28px;height:28px;border-radius:50%;background:{c_};border:5px solid #FFFFFF;box-sizing:border-box;box-shadow:0 0 0 3px {c_}"></div>')
    o.append(p(f"position:absolute;left:{tx(mn):.0f}px;top:{yL + 160 if mn == 8 and False else yL + 50}px;transform:translateX(-50%);text-align:center;font-size:28px;line-height:1.45;color:{INK};white-space:nowrap", f'<b style="color:{c_}">{t_}</b><br>{d_}', fade(od)))
o.append(f'<div{WIPE(3)} style="position:absolute;left:{tx(17):.0f}px;top:{yL - 150}px;width:{tx(30) - tx(17):.0f}px;height:52px;border-radius:10px;background:{RED}"></div>')
o.append(p(f"position:absolute;left:{tx(17):.0f}px;top:{yL - 144}px;width:{tx(30) - tx(17):.0f}px;text-align:center;font-size:27px;font-weight:700;color:#FFFFFF", "로그아웃한 뒤에도 유효해요", fade(3)))
o.append(note_box(96, 720, 830, b("서버에는 토큰 목록이 없어요") + "<br>서명과 만료 시각만 확인하니 로그아웃했는지 알 수 없어요.", RED, 5, 30))
o.append(note_box(990, 720, 834, b("유효 시간은 짧게 정해요") + "<br>하루로 늘리면 유출된 토큰도 하루 동안 유효해요. 급하면 SECRET_KEY를 바꿔 모든 토큰을 무효로 만들어요.", TOK, 5, 30))
o.append(caption(930, "http로 보내면 중간에서 토큰과 비밀번호를 읽을 수 있어요. 배포할 때는 HTTPS를 쓰세요", 6, size=32))
W("stolen", o, "14시에 로그인한 고객의 토큰이 14시 8분에 유출됐어요. 고객이 14시 17분에 로그아웃하면 브라우저에서만 토큰이 지워지고 서버에는 기록이 남지 않아요. 토큰을 훔친 사람은 14시 30분까지 그 고객으로 요청을 보낼 수 있어요. 비밀번호를 바꾸는 기능을 만들어도 이미 발급한 토큰은 만료될 때까지 유효해요. 바로 막으려면 로그인 목록이나 무효로 만든 토큰의 목록을 서버에 저장해야 해요. Next.js 20강의 서명한 쿠키에도 같은 문제가 있었어요. SECRET_KEY를 바꾸면 모든 사용자가 한꺼번에 로그아웃돼요. 그림의 시각은 설명을 위해 정한 값이고 실행 결과가 아니에요.")

o = [sec("missing")] + head(P8, "이 코드에 없는 기능과 운영에 필요한 것")
MS = [("로그인 시도 제한", "100번 틀려도 계속 시도할 수 있어요", "이름과 IP마다 횟수를 세고 429 보내기"), ("HTTPS", "http에서는 비밀번호와 토큰이 노출돼요", "배포할 때 HTTPS만 허용하기"),
      ("토큰 무효화", "로그아웃해도 30분 동안 유효해요", "로그인 목록이나 무효로 만든 토큰 목록 저장"), ("비밀번호 규칙", "8자인 cafe1234로도 가입돼요", "2단계 인증이 없으면 15자 이상, 유출된 비밀번호 거절"),
      ("가입한 이름 숨기기", "가입할 때 이미 있는 이름이라고 알려요", "이메일로 확인하고 늘 같은 응답 보내기"), ("비밀번호 재설정", "잊어버리면 로그인할 방법이 없어요", "이메일로 한 번만 쓰는 링크 보내기")]
o.append(table(96, 190, 1728, [("없는 기능", 380), ("지금 상태", 620), ("운영에 필요한 것", 728)], [[e(c) for c in r] for r in MS], 28, 94, attrs=STAGGER(1, 100), colors={(r, 0): RED for r in range(6)}))
o.append(note_box(96, 870, 1728, b("실제 서비스에서는 인증 서비스를 쓰는 편이 안전해요. ", SRV) + "Supabase Auth나 Firebase Auth에 이 표의 기능이 많이 들어 있어요. 누구의 주문인지 확인하는 코드는 그때도 직접 써요.", SRV, 2, 30))
W("missing", o, "이 강의에서 만든 로그인은 원리를 익히는 연습용이에요. 운영하려면 표의 기능이 더 필요해요. OWASP Authentication Cheat Sheet에는 2단계 인증이 없을 때 15자보다 짧은 비밀번호는 약하다고 나와 있어요(2026년 12월 23일 확인). 우리 코드의 8자는 연습하기 편하게 줄인 값이에요. 토큰을 브라우저 어디에 저장할지, 소셜 로그인, 리프레시 토큰은 이 강의에서 다루지 않아요. Supabase 3강과 Firebase 3강에서는 인증 서비스로 로그인을 만들어요. 어떤 서비스를 쓰더라도 누구의 주문인지 확인하는 WHERE 조건이나 보안 규칙은 직접 작성해야 해요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "오류와 해결 방법")
TRB = [("401 Not authenticated", "토큰이 없거나 Bearer를 빠뜨렸어요", '-H "Authorization: Bearer $TOKEN"'), ("401 다시 로그인해 주세요", "30분이 지났거나 키를 바꿨어요", "POST /token으로 새 토큰 받기"),
       ("403 관리자만 할 수 있어요", "로그인한 사용자가 관리자가 아니에요", "psql에서 is_admin 확인"), ("422 body.username Field required", "로그인을 JSON으로 보냈어요", '-d "username=…" -d "password=…"'),
       ("ValidationError … secret_key", ".env에 키가 없거나 짧아요", "openssl rand -hex 32"), ('UndefinedTable: relation "users"', "새 shop.sql을 실행하지 않았어요", "shop_demo와 shop_test에서 실행"),
       ("NotNullViolation … user_id", "orders.py가 아직 12강 코드예요", "INSERT에 user_id 추가")]
o.append(table(96, 196, 1728, [("메시지", 640), ("원인", 540), ("해결", 548)], [[e(c) for c in r] for r in TRB], 25, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "이 강의에서 만난 오류를 모았어요. 401을 받으면 detail을 읽고 어느 함수에서 보낸 응답인지 찾아요. 403이면 토큰은 정상이니 is_admin을 확인해요. 아래 세 줄은 비밀 키, 테이블, 코드 가운데 하나를 아직 13강에 맞게 바꾸지 않았을 때 나와요. 서버 터미널이나 pytest 출력의 맨 아래부터 읽으면 메시지를 찾기 쉬워요.")

o = [sec("recap")] + head(PW_, "12강과 13강의 쇼핑몰 API 비교")
RCP = [("GET /products", "누구나", "그대로"), ("POST · PUT · DELETE /products", "누구나", "dependencies=[Depends(get_admin)]"), ("POST /orders", "누구나", 'user=Depends(get_user), user["id"] 저장'), ("GET /orders", "모든 주문", "WHERE user_id = %s"),
       ("비밀번호", "없음", "Argon2 해시만 저장"), ("테스트", "14개", "23개. 거절해야 하는 요청 포함")]
o.append(table(96, 196, 1728, [("", 560), ("12강", 340), ("13강", 828)], [[e(c) for c in r] for r in RCP], 27, 80, attrs=STAGGER(1, 80), colors={(r, 2): SRV for r in range(1, len(RCP))}, mono_cols=(0, 2)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:790px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "주문 하나를 조회하는 GET /orders/{order_id}를 추가해 보세요. 다른 고객의 주문 번호면 404를 보내고, 이 요청을 확인하는 테스트도 하나 적어요.") + '</div>')
W("recap", o, "상품 조회는 12강과 같고, 상품을 바꾸는 요청은 관리자만, 주문은 로그인한 사용자만 보낼 수 있게 됐어요. 비밀번호는 해시만 저장하고, 테스트는 거절해야 하는 요청까지 더해 23개가 됐어요. 이번에는 shop.sql을 다시 실행하면서 주문이 모두 지워졌어요. 14강에서는 주문을 지우지 않고 테이블을 바꿔요. 직접 해 보기로 주문 하나를 조회하는 주소를 만들어 보세요. 다른 고객의 주문 번호에 403을 보내면 그 번호의 주문이 있다는 사실이 드러나요. 404를 보내면 있는지 없는지 알 수 없어요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "로그인이 필요한 이유", "open", "flow"), ("Settings", MAG, "비밀번호를 해시로 저장하기", "tables", "signup"),
         ("Link", TOK, "로그인하고 토큰 발급하기", "secret", "form"), ("Search", CLI, "토큰으로 사용자 찾기", "get_user", "docs"),
         ("Star", OR, "관리자와 고객의 권한 나누기", "get_admin", "mine"), ("Activity", SRV, "실패한 테스트 고치기", "broken", "hole"),
         ("Code", RED, "자주 나는 오류", "e_key", "e_sql"), ("Lightbulb", TEAL, "운영하기 전에 필요한 것", "brute", "missing")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng = f"{page[a_]}–{page[b_]}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽에는 오류 해결 표와 12강과의 비교가 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 로그인 없이 상품을 지워 보고, 서버가 확인해야 할 두 가지를 정해요. 2파트에서는 비밀번호를 해시로 저장하고, 3파트에서는 로그인한 사용자에게 토큰을 발급해요. 4파트에서 토큰으로 사용자를 찾은 다음, 5파트에서 관리자와 고객이 할 수 있는 일을 나눠요. 6파트에서는 로그인을 추가한 뒤 실패한 테스트를 고치고 새 테스트를 추가해요. 7파트는 자주 나는 오류, 8파트는 이 코드를 운영하기 전에 더 필요한 기능이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T06:00:00Z"}, "lists": "js", "title": "로그인과 권한", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
