# Slides of FastAPI 13강, part 5 to the end, the order, the toc and deck.json. Run through gen.py after slides1.py.

# =====================================================================================================================
# Part 5: the admin, and my orders
# =====================================================================================================================
P5 = "5. 관리자만, 내 주문만"
o = [sec("get_admin")] + head(P5, "상품을 고치는 세 주소에 get_admin을 붙여요")
a_, b_ = fn_range(AUTH, "def get_admin")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 27)
o.append(ed.html())
o.append(ed.under(1, 2, "status_code=403", RED))
o.append(tag(ed.end(0) + 40, ed.cy(0), "get_user가 먼저 돌아요", lt(CLI), 1, 25))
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
o.append(why("돌려받은 고객을 함수 안에서 쓰지 않으니 매개변수 대신 dependencies에 적어요.", 4))
W("get_admin", o, "get_admin은 get_user가 찾은 고객을 받아 isAdmin을 봐요. 관리자가 아니면 403이에요. products.py에서는 auth의 get_admin을 불러오고, POST, PUT, DELETE 세 줄에 dependencies를 더해요. 경로 함수 안의 코드는 한 글자도 바꾸지 않아요. GET 두 개는 그대로 둬요. 상품 목록은 누구나 보니까요. 고객 정보를 함수 안에서 써야 하면 user=Depends(get_user)처럼 매개변수에 적어요. 다음 장의 주문이 그 모양이에요. 아래 두 창은 바뀐 줄만 모은 거라 줄 번호가 실제와 달라요.")

o = [sec("boss")] + head(P5, "관리자는 데이터베이스에서 정하고, 토큰은 그대로예요")
A1, A3 = SC["admin1"], SC["admin3"]
rows = [("cmd", A1[1]["cmd"]), ("err", first(A1[1])), ("out", last(A1[1])), ("cmd", A1[2]["cmd"]), ("out", last(A1[2]))]
t1 = T(96, 196, 1728, rows, 24, "터미널 · 고객 haneul, 그리고 boss 가입")
o.append(t1.html())
o.append(t1.box(1, 1, "403 Forbidden", RED))
o.append(t1.under(2, 3, '"isAdmin": true', RED))
o.append(t1.box(2, 4, '"isAdmin":false', SRV))
o.append(tag(t1.xs(4, t1.lines[4][1]) + 40, t1.y(4), "가입할 때 적어 보낸 값은 버려요", lt(SRV), 2, 25))
rows = [("cmd", A3[0]["cmd"]), ("err", first(A3[0])), ("cmd", A3[1]["cmd"]), ("out", last(A3[1])), ("cmd", A3[2]["cmd"]), ("ok", first(A3[2]))]
t2 = T(96, t1.top + t1.h + 30, 1728, rows, 24, "터미널 · boss로 로그인한 토큰 $BOSS", fade(3))
o.append(t2.html())
i_ = t2.find("UPDATE 1")
o.append(t2.mark(4, t2.find("UPDATE users"), "is_admin = true", OR))
o.append(t2.box(5, len(t2.lines) - 1, "204 No Content", SRV))
o.append(tag(t2.xs(len(t2.lines) - 1, t2.lines[-1][1]) + 40, t2.y(len(t2.lines) - 1), "같은 토큰인데 이제 돼요. 요청마다 표를 읽으니까요", lt(SRV), 5, 25))
o.append(why("API로 관리자가 되는 길을 만들지 않으면, 그 길이 뚫릴 일도 없어요.", 6))
W("boss", o, "고객 haneul의 토큰으로 DELETE를 보내면 403이에요. boss로 가입하면서 본문에 isAdmin을 true로 적어 봤어요. UserIn 모델에 없는 칸이라 버려지고 false로 저장돼요. 그래서 boss의 토큰도 처음에는 403이에요. 관리자는 psql의 UPDATE로 정해요. 데이터베이스에 들어올 수 있는 사람만 할 수 있는 일이에요. 그러고 나서 같은 토큰으로 다시 보내면 204예요. 토큰을 새로 받지 않아도 되는 까닭은, 관리자인지를 토큰이 아니라 표에서 읽기 때문이에요. 반대로 false로 바꾸면 바로 다음 요청부터 403이에요." + REALN + PSQLN)

o = [sec("orders")] + head(P5, "주문에는 토큰에서 찾은 고객 번호를 넣어요")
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
o.append(tag(e2.end(len(e2.lines) - 1) + 40, e2.cy(len(e2.lines) - 1), "토큰에서 온 번호", lt(CLI), 4, 25))
o.append(why("WHERE를 빼면 로그인은 했어도 남의 주문이 보여요. 로그인만으로는 권한이 생기지 않아요.", 5))
W("orders", o, "주문 두 함수에는 user=Depends(get_user)를 매개변수로 적어요. 고객 정보를 함수 안에서 쓰기 때문이에요. 목록은 WHERE user_id로 자기 것만 꺼내요. 관리자면 모든 주문을 돌려줘요. 주문을 만들 때는 INSERT에 user_id 칸이 늘었고, 값은 토큰에서 찾은 고객의 id예요. WHERE 한 줄을 빠뜨리는 실수가 실제 서비스에서 자주 나는 사고예요. 로그인을 붙였는데 남의 주문이 보여요. 그래서 이 약속은 다음 파트에서 테스트로 적어 둬요.")

o = [sec("mine")] + head(P5, "본문에 남의 번호를 적어도, 주문은 토큰 주인의 것이에요")
OD = SC["orders"]
rows = [("cmd", OD[2]["cmd"]), ("out", last(OD[2])), ("cmd", OD[6]["cmd"])] + kinds(clean(OD[6]["out"]))
t1 = T(96, 196, 1728, rows, 24, "터미널 · 2번 고객 bada", min_fs=22)
o.append(t1.html())
i_ = t1.find('"userId": 1')
o.append(t1.box(1, i_, '"userId": 1', RED))
o.append(tag(t1.xs(t1.find('{"id":2'), t1.lines[t1.find('{"id":2')][1]) + 40, t1.y(t1.find('{"id":2')), "1번 고객인 척 보냈어요", lt(RED), 1, 25))
i_ = t1.find("  2 |       3")
o.append(t1.mark(2, i_, "|       2 |", SRV))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 60, t1.y(i_), "그래도 user_id는 2, bada의 주문이에요", lt(SRV), 2, 25))
rows = []
for r in OD[3:6]:
    rows += [("cmd", r["cmd"]), ("out", last(r))]
t2 = T(96, t1.top + t1.h + 28, 1728, rows, 24, "터미널 · 같은 주소, 다른 토큰", fade(3))
o.append(t2.html())
for k, (t_, c_) in enumerate((("haneul은 1번 주문만", CLI), ("bada는 2번 주문만", MAG), ("boss는 둘 다", OR))):
    o.append(tag(t2.xs(k * 2, t2.lines[k * 2][1]) + 40, t2.y(k * 2), t_, lt(c_), 3, 25))
o.append(caption(t2.top + t2.h + 26, "9강 my-shop의 주문 버튼은 토큰을 보내지 않아서, 이제 401이에요", 4, SUB, 30))
W("mine", o, "bada가 본문에 userId 1을 적어 haneul인 척 주문했어요. OrderIn에 없는 칸이라 버려지고, 표에는 토큰에서 찾은 2번이 들어가요. 누구인지는 고객이 적어 보낸 값으로 정하지 않아요. 아래는 같은 GET /orders를 세 토큰으로 보낸 결과예요. 고객은 자기 주문만, 관리자는 둘 다 봐요. 한 가지 달라진 점이 있어요. 9강에서 만든 my-shop 화면의 주문 버튼은 토큰을 보내지 않아서 이제 401을 받아요. 화면에 로그인을 붙이려면 토큰을 브라우저 어디에 둘지부터 정해야 해서 이번에는 다루지 않아요." + REALN + PSQLN)

# =====================================================================================================================
# Part 6: tests
# =====================================================================================================================
P6 = "6. 깨진 테스트 고치기"


def tlines(name):
    return [l for l in clean(SC[name][0]["out"]).split("\n")]


def trows(ls):
    out = []
    for l in ls:
        k = "err" if l.startswith(("FAILED", "E  ", "ERROR", ">")) or " failed" in l else "ok" if re.search(r"=+ \d+ passed", l) or l.endswith("PASSED") else "dim" if l.startswith("(") else "out"
        out.append((k, l))
    return out


br = tlines("t_broken")
o = [sec("broken")] + head(P6, "12강 테스트를 돌리면 14개 중 11개가 401로 실패해요")
sm = [l.replace("\\ube44\\uc2f8\\uc694", "\\ube44…") for l in br if l.startswith("FAILED")]
rows = [("cmd", "uv run pytest")] + trows([re.sub(r" {3,}\[", "  [", l) for l in br if re.match(r"test_\w+\.py [.FE]+", l)] + ["(실패 11개의 자세한 화면은 줄였어요)"] + sm + [br[-1].strip("= ") if br[-1].strip() else br[-2].strip("= ")])
t1 = T(96, 196, 1180, rows, 25, "터미널 · shop-api")
o.append(t1.html())
o.append(t1.lsp(1, 1, 2, OR))
o.append(lspot_off(2))
for k in range(t1.find("FAILED"), t1.find("FAILED") + 11):
    o.append(t1.mark(2, k, "assert 401", RED))
o.append(note_box(1320, 210, 504, b("통과한 3개", SRV) + "<br>GET /products를 보내는 테스트예요. 로그인 없이 되는 게 맞아요", SRV, 1, 29))
o.append(note_box(1320, 420, 504, b("실패한 11개", RED) + "<br>모두 401이에요. 토큰 없이 상품을 등록하거나 주문하는 자리예요", RED, 2, 29))
o.append(note_box(1320, 640, 504, b("이 목록이 할 일이에요", OR) + "<br>어디에 토큰을 붙여야 하는지 테스트가 짚어 줬어요", OR, 3, 29))
W("broken", o, "로그인을 붙이고 12강의 테스트를 그대로 돌렸어요. 14개 중 11개가 실패해요. 겁낼 일은 아니에요. 맨 아래 요약을 보면 11개가 모두 401을 받았어요. 우리가 일부러 바꾼 동작이에요. 이제 상품 등록과 주문에는 토큰이 필요한데 테스트가 토큰을 보내지 않아요. 통과한 3개는 상품 목록을 보는 테스트라 그대로예요. 파이썬 19강에서 실패하면 약속을 보고 함수와 테스트 중 누가 틀렸는지 정한다고 했어요. 이번에는 약속이 바뀌었으니 테스트를 고쳐요. 한글이 든 이름은 pytest가 다른 글자로 바꿔 찍어서 뒤를 줄였어요." + TESTN)

o = [sec("conftest")] + head(P6, "conftest.py에 로그인한 고객과 관리자를 준비해요")
CF = F["s191/conftest.py"]
a_ = next(k for k, l in enumerate(CF) if l.startswith("def login")) + 1
ed = PYED(96, 196, 1160, CF, a_, len(CF), 25, fname="conftest.py")
o.append(ed.html())
G = [("login", "가입하고 로그인해서, 헤더 딕셔너리를 돌려줘요", TOK, ed.find("def login"), 4), ("customer", "고객 하늘의 헤더예요", CLI, ed.find("def customer") - 1, 3), ("admin", "가입한 뒤 표에서 관리자로 바꿔요", OR, ed.find("def admin") - 1, 5)]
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
o.append(caption(e2.top + e2.h + 20, "주문 테스트에는 customer, 상품을 고치는 테스트에는 admin. 다시 돌리면 " + b(tlines("t_fixed")[-1].strip("= ").split(" in ")[0], SRV), 5, size=30))
W("conftest", o, "12강에서 만든 conftest.py에 준비를 더해요. login은 보통 함수예요. 이름을 받아 가입하고 로그인한 뒤 Authorization 헤더를 딕셔너리로 돌려줘요. customer는 고객의 헤더, admin는 관리자의 헤더예요. admin는 API로 만들 수 없으니 표를 직접 바꿔요. client와 conn이 같은 연결이라 테스트가 끝나면 가입한 고객도 ROLLBACK돼요. 그다음 테스트에 customer나 admin를 매개변수로 적고, 요청에 headers를 붙여요. 주인이 있는 약속으로 바꾸는 거라 기대하는 상태 코드는 건드리지 않아요. 고친 뒤 14개가 모두 통과했어요." + TESTN)

o = [sec("newtests")] + head(P6, "막혀야 하는 요청을 테스트 9개로 적어 둬요")
TA = F["s191/test_auth.py"]
a_, b_ = fn_range(TA, "def test_customer_cannot_change_products")
ed = PYED(96, 196, 1728, TA, a_, b_, 27, fname="test_auth.py")
o.append(ed.html())
o.append(ed.tint(1, 2, 3, OR, 0.18))
ta = [re.sub(r" {3,}\[", "  [", l) for l in tlines("t_auth") if "PASSED" in l]
t1 = T(96, ed.top + ed.h + 26, 1100, [("cmd", "uv run pytest test_auth.py -v")] + trows([l.split("  [")[0] for l in ta]) + trows([tlines("t_auth")[-1].strip("= ")]), 25, "터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(note_box(1240, t1.top + 6, 584, b("401이어야 해요", RED) + "<br>토큰 없음, 틀린 비밀번호, 없는 이름, 지난 토큰, 다른 키의 토큰", RED, 3, 28))
o.append(note_box(1240, t1.top + 186, 584, b("새지 않아야 해요", MAG) + "<br>응답과 표에 비밀번호가 그대로 없어요", MAG, 3, 28))
o.append(note_box(1240, t1.top + 326, 584, b("남의 것은 안 돼요", OR) + "<br>고객은 상품을 못 고치고, 자기 주문만 봐요", OR, 3, 28))
W("newtests", o, "이번 파트에서 가장 오래 남는 파일이에요. 되는 것을 확인하는 테스트는 많이 쓰는데, 막혀야 하는 것을 확인하는 테스트는 빠뜨리기 쉬워요. 위의 테스트는 고객의 토큰으로 상품을 등록하고, 고치고, 지워 봐요. 셋 다 403이어야 해요. 나머지 여덟 개도 오늘 손으로 해 본 장면이에요. 기한이 지난 토큰은 30분을 기다리지 않고, 지난 시각을 넣은 토큰을 만들어 보내요. 전부 돌리면 23개가 통과해요. 두 테스트가 동시에 돌 때의 문제나 HTTPS는 이 테스트로 확인하지 못해요." + TESTN)

o = [sec("hole")] + head(P6, "get_admin 하나를 빠뜨리면 테스트가 바로 알려 줘요")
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
o.append(tag(t1.xs(t1.find("assert 204 == 403"), t1.lines[t1.find("assert 204 == 403")][1]) + 40, t1.y(t1.find("assert 204 == 403")), "막혀야 하는데 지워졌어요", lt(RED), 3, 27))
o.append(caption(t1.top + t1.h + 32, "새 주소를 만들 때마다 막혀야 하는 요청도 하나 적어요", 4, size=34))
W("hole", o, "DELETE 줄에서 dependencies를 지우고 돌려 봤어요. 고객이 볼펜을 지웠고 204가 왔어요. 403을 기다리던 테스트가 실패해요. 23개 중 하나만 빨간색이라 어디가 뚫렸는지도 바로 보여요. 테스트가 없었다면 앱은 멀쩡해 보여요. 관리자도 지울 수 있고 오류도 나지 않으니까요. 권한은 빠뜨려도 조용해서, 막혀야 하는 요청을 테스트로 적어 두는 거예요. 확인한 뒤에는 지운 부분을 되돌려요." + TESTN)

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
P7 = "7. 자주 나는 오류"


def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


o = [sec("e_key")] + head(P7, "SECRET_KEY가 없거나 짧으면 서버가 켜지지 않아요")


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
o.append(note_box(96, t2.top + t2.h + 34, 1728, b("이 화면을 붙여 넣을 때는 input_value를 지워요. ", RED) + ".env에 적은 비밀번호나 키가 그대로 찍히기도 해요. 질문 글이나 AI 대화에 올리기 전에 한 번 봐요.", RED, 4, 30))
o.append(fix(t2.top + t2.h + 160, m("openssl rand -hex 32", SRV) + "로 만든 값을 .env의 SECRET_KEY에 적어요", 5))
W("e_key", o, "settings.py에 칸을 더했는데 .env에 값이 없으면 서버가 켜지지 않아요. 11강에서 본 것처럼, 켜질 때 바로 아는 편이 첫 고객이 로그인할 때 아는 것보다 나아요. 맨 아래 줄부터 읽어요. secret_key가 없다는 말이에요. 아래 창은 짧은 키를 넣었을 때예요. 32자보다 짧다고 알려 줘요. 여기서 조심할 것이 있어요. input_value에는 .env에서 읽은 값이 찍혀요. 짧은 키는 통째로 보이고, .env에 적은 줄에 따라 데이터베이스 비밀번호가 보이기도 해요. 질문 글에 붙여 넣기 전에 지워요." + REALN)

o = [sec("e_bearer")] + head(P7, "Bearer를 빼먹으면 맞는 토큰도 401이에요")
r5 = me[4]
t1 = T(96, 196, 1728, [("cmd", r5["cmd"]), ("err", first(r5)), ("out", last(r5)), ("cmd", me[1]["cmd"]), ("ok", first(me[1])), ("out", last(me[1]))], 30, "터미널 · 고객")
o.append(t1.html())
o.append(t1.box(1, 0, "$TOKEN", RED))
o.append(t1.box(2, 3, "Bearer $TOKEN", SRV))
yy = t1.top + t1.h + 50
o.append(table(96, yy, 1728, [("401의 detail", 640), ("어디서 막혔나요", 480), ("볼 곳", 608)],
               [["Not authenticated", "get_token", "헤더 이름, Bearer와 빈칸, $TOKEN이 비었는지"], ["다시 로그인해 주세요", "get_user", "기한 30분, SECRET_KEY를 바꿨는지, 탈퇴했는지"], ["이름이나 비밀번호가 달라요", "POST /token", "username과 password 값"]],
               28, 96, attrs=STAGGER(3, 110), colors={(0, 0): RED, (1, 0): RED, (2, 0): RED}, mono_cols=(1,)))
o.append(fix(yy + 400, "같은 401이라도 " + m("detail", SRV) + "을 읽으면 어느 문에서 막혔는지 알아요", 4))
W("e_bearer", o, "토큰은 맞는데 Bearer를 빼먹으면 401이에요. get_token이 헤더에서 Bearer로 시작하는 값만 꺼내기 때문이에요. 401은 세 군데에서 나고 문구가 서로 달라요. Not authenticated는 토큰을 못 찾은 것, 다시 로그인해 주세요는 토큰이 틀렸거나 지난 것, 이름이나 비밀번호가 달라요는 로그인 자체가 실패한 거예요. 터미널을 새로 열면 TOKEN 변수가 비어 있어요. 이때도 Not authenticated예요. SECRET_KEY를 바꾸면 예전 키로 만든 토큰은 모두 못 써요. 헤더는 줄였어요." + REALN)

os_ = tlines("t_oldsql")
o = [sec("e_sql")] + head(P7, "서버는 되는데 테스트만 실패하면 shop_test를 봐요")
el_ = next(l for l in os_ if "UndefinedTable" in l and l.startswith("E  "))
t1 = T(96, 196, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)"), ("err", el_), ("dim", "(중간 화면은 줄였어요)"), ("err", os_[-1].strip("= "))], 28, "터미널 · shop_test에 새 shop.sql을 안 넣었을 때")
o.append(t1.html())
o.append(t1.box(1, 2, 'relation "users" does not exist', RED))
so = SC["old_code"][0]
sl = [l for l in so["server"] if "NotNullViolation" in l]
t2 = T(96, t1.top + t1.h + 34, 1728, [("cmd", so["cmd"]), ("err", first(so)), ("dim", "(서버 터미널)"), ("err", sl[0])], 24, "터미널 · 표만 새것이고 코드는 12강일 때", fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find('column "user_id"'), 'column "user_id"', RED))
o.append(fix(t2.top + t2.h + 40, "두 데이터베이스에 " + m("shop.sql", SRV) + "을 넣고, 코드 파일까지 모두 고친 다음 서버를 켜요", 3))
W("e_sql", o, "새 shop.sql을 shop_demo에만 넣으면 서버는 잘 도는데 테스트가 무더기로 실패해요. users 표가 없다는 UndefinedTable이에요. 테스트는 shop_test를 쓰니까 거기에도 넣어요. 아래는 순서가 반대인 경우예요. 표는 새것인데 orders.py를 아직 고치지 않았어요. 12강 코드는 user_id를 넣지 않아서 NOT NULL에 걸리고 500이 나요. 표와 코드는 같이 바뀌어야 해요. 실제 서비스에서는 이 순서를 정하는 일이 배포에서 까다로운 부분이에요." + REALN + TESTN)

# =====================================================================================================================
# Part 8: before production
# =====================================================================================================================
P8 = "8. 운영에 쓰기 전에"
o = [sec("brute")] + head(P8, "100번 틀려도 101번째 로그인을 그냥 받아 줘요")
BR = SC["brute"]
t1 = T(96, 196, 1728, [("cmd", BR[0]["cmd"]), ("err", last(BR[0])), ("cmd", BR[1]["cmd"]), ("ok", first(BR[1]))], 27, "터미널 · 비밀번호를 하나씩 넣어 보는 사람", min_fs=26)
o.append(t1.html())
i_ = t1.find("100 401")
o.append(t1.box(1, i_, "100 401", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "틀린 답 100번. 아무도 막지 않았어요", lt(RED), 1, 28))
o.append(tag(t1.xs(len(t1.lines) - 1, t1.lines[-1][1]) + 40, t1.y(len(t1.lines) - 1), "101번째에 맞혔어요", lt(RED), 2, 28))
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, b("흔한 비밀번호부터 넣어 봐요") + "<br>Argon2가 한 번을 느리게 만들지만, 횟수를 막지는 않아요. 자주 쓰는 비밀번호라면 금방 맞아요.", RED, 3, 30))
o.append(note_box(990, yy, 834, b("서버도 힘들어요") + "<br>로그인 한 번에 메모리 64MiB를 써요. 요청을 한꺼번에 보내면 메모리가 모자랄 수 있어요.", OR, 3, 30))
o.append(caption(yy + 230, "이름과 IP마다 횟수를 세고, 많이 틀리면 잠시 429로 돌려보내야 해요", 4, size=34))
W("brute", o, "이 서버가 막지 못하는 것도 직접 봐요. 비밀번호를 100번 틀리게 보냈더니 401이 100번 왔고, 바로 이어 맞는 비밀번호를 보내니 200이에요. 시도 횟수를 세지 않으니까요. Argon2는 해시가 새어 나갔을 때 맞혀 보는 속도를 늦춰 줘요. 로그인 주소로 직접 넣어 보는 것은 시도 제한으로 막아요. 429 Too Many Requests가 이럴 때 쓰는 번호예요. 메모리가 모자란다는 이야기는 설정값으로 계산한 설명이고, 실제로 서버를 무너뜨려 보지는 않았어요. 이 명령은 내 컴퓨터의 연습 서버에만 보내요. 남의 서버에 보내면 안 돼요. seq는 1부터 100까지 세고, uniq -c는 같은 줄이 몇 번 나왔는지 세요." + REALN)

o = [sec("stolen")] + head(P8, "토큰이 새면, 로그아웃해도 30분은 막지 못해요")
X0, X1, yL = 200, 1720, 470
def tx(mn): return X0 + (X1 - X0) * mn / 34
o.append(arrow(X0 - 60, yL, X1 + 60, yL, GRAY, None, 5, 18))
o.append(f'<div{WIPE(1)} style="position:absolute;left:{tx(0):.0f}px;top:{yL - 34}px;width:{tx(30) - tx(0):.0f}px;height:68px;border-radius:10px;background:{TOK};opacity:.25"></div>')
o.append(p(f"position:absolute;left:{tx(0):.0f}px;top:{yL - 86}px;font-size:28px;font-weight:700;color:{TOK}", "토큰이 통하는 30분", fade(1)))
for mn, t_, d_, c_, od, up in ((0, "14:00", "로그인", TOK, 1, False), (8, "14:08", "토큰이 새어 나감", RED, 2, False), (17, "14:17", "로그아웃<br>(브라우저에서 토큰을 지움)", CLI, 3, False), (30, "14:30", "exp, 이제 401", SRV, 4, False)):
    o.append(f'<div{fade(od)} style="position:absolute;left:{tx(mn) - 14:.0f}px;top:{yL - 14}px;width:28px;height:28px;border-radius:50%;background:{c_};border:5px solid #FFFFFF;box-sizing:border-box;box-shadow:0 0 0 3px {c_}"></div>')
    o.append(p(f"position:absolute;left:{tx(mn):.0f}px;top:{yL + 160 if mn == 8 and False else yL + 50}px;transform:translateX(-50%);text-align:center;font-size:28px;line-height:1.45;color:{INK};white-space:nowrap", f'<b style="color:{c_}">{t_}</b><br>{d_}', fade(od)))
o.append(f'<div{WIPE(3)} style="position:absolute;left:{tx(17):.0f}px;top:{yL - 150}px;width:{tx(30) - tx(17):.0f}px;height:52px;border-radius:10px;background:{RED}"></div>')
o.append(p(f"position:absolute;left:{tx(17):.0f}px;top:{yL - 144}px;width:{tx(30) - tx(17):.0f}px;text-align:center;font-size:27px;font-weight:700;color:#FFFFFF", "로그아웃했지만 훔친 토큰은 돼요", fade(3)))
o.append(note_box(96, 720, 830, b("서버에는 토큰 목록이 없어요") + "<br>서명과 기한만 봐요. 로그아웃했다는 사실을 알 방법이 없어요.", RED, 5, 30))
o.append(note_box(990, 720, 834, b("그래서 기한을 짧게 잡아요") + "<br>하루로 늘리면 새어 나간 토큰도 하루 동안 통해요. 급하면 SECRET_KEY를 바꿔 모든 토큰을 끊어요.", TOK, 5, 30))
o.append(caption(930, "http로 보내면 토큰과 비밀번호가 그대로 보여요. 인터넷에 올릴 때는 꼭 HTTPS예요", 6, size=32))
W("stolen", o, "토큰은 가진 사람을 그대로 믿는 팔찌라고 했어요. 14시에 로그인했고 14시 8분에 토큰이 새었다고 해 봐요. 14시 17분에 로그아웃해도 브라우저가 토큰을 지웠을 뿐, 서버는 그 사실을 몰라요. 훔친 사람은 14시 30분까지 계속 써요. 비밀번호를 바꾸는 기능을 만들어도 이미 나간 토큰은 그대로 통해요. 막으려면 서버가 목록을 가져야 해요. 끊은 토큰의 목록이나 로그인 목록이에요. Next.js 20강의 서명 쿠키도 같은 한계가 있었어요. SECRET_KEY를 바꾸면 모든 고객이 한꺼번에 로그아웃돼요. 시간은 설명하려고 정한 값이고 실행 결과는 아니에요.")

o = [sec("missing")] + head(P8, "이 코드만으로는 운영에 쓰지 않아요")
MS = [("로그인 시도 제한", "100번 틀려도 계속 받아요", "이름과 IP마다 횟수를 세고 429"), ("HTTPS", "http면 비밀번호와 토큰이 보여요", "배포할 때 HTTPS만 열기"),
      ("토큰 끊기", "로그아웃해도 30분 동안 통해요", "서버의 로그인 목록이나 끊은 토큰 목록"), ("비밀번호 규칙", "8자면 cafe1234도 돼요", "2단계 인증이 없으면 15자부터, 새어 나간 비밀번호 거르기"),
      ("가입한 이름 숨기기", "가입 주소가 이미 있는 이름이라고 알려요", "이메일로 확인하고 같은 답 보내기"), ("비밀번호 재설정", "잊으면 다시 들어올 길이 없어요", "이메일 확인과 한 번만 쓰는 링크")]
o.append(table(96, 190, 1728, [("없는 것", 380), ("지금은", 620), ("더 필요한 것", 728)], [[e(c) for c in r] for r in MS], 28, 94, attrs=STAGGER(1, 100), colors={(r, 0): RED for r in range(6)}))
o.append(note_box(96, 870, 1728, b("실제 서비스라면 로그인은 맡기는 편이 나아요. ", SRV) + "Supabase Auth나 Firebase Auth가 이 표의 일을 많이 해 줘요. 내 주문인지 확인하는 일은 그때도 우리 코드에 남아요.", SRV, 2, 30))
W("missing", o, "오늘 만든 로그인은 원리를 배우는 연습용이에요. 운영에 쓰려면 이 표의 일이 더 필요해요. 비밀번호 규칙은 OWASP Authentication Cheat Sheet를 봤어요. 2단계 인증이 없으면 15자보다 짧은 비밀번호는 약하다고 적혀 있어요. 우리 코드의 8자는 연습하기 편하게 줄인 값이에요. 2026년 12월 23일에 확인했어요. 토큰을 브라우저 어디에 둘지, 소셜 로그인, 리프레시 토큰도 따로 배울 일이에요. Supabase 3강과 Firebase 3강에서 로그인을 맡기는 방법을 배워요. 다만 어느 서비스를 써도 누구의 주문인지 확인하는 WHERE나 규칙은 우리가 적어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("401 Not authenticated", "토큰이 없거나 Bearer를 빼먹었어요", '-H "Authorization: Bearer $TOKEN"'), ("401 다시 로그인해 주세요", "기한 30분이 지났거나 키를 바꿨어요", "POST /token으로 새 토큰 받기"),
       ("403 관리자만 할 수 있어요", "로그인은 됐지만 관리자가 아니에요", "psql에서 is_admin 확인"), ("422 body.username Field required", "로그인을 JSON으로 보냈어요", '-d "username=…" -d "password=…"'),
       ("ValidationError … secret_key", ".env에 키가 없거나 짧아요", "openssl rand -hex 32"), ('UndefinedTable: relation "users"', "새 shop.sql을 안 넣었어요", "shop_demo와 shop_test에 넣기"),
       ("NotNullViolation … user_id", "orders.py가 아직 12강 코드예요", "INSERT에 user_id 넣기")]
o.append(table(96, 196, 1728, [("보이는 것", 640), ("원인", 540), ("해결", 548)], [[e(c) for c in r] for r in TRB], 25, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 401과 403은 상태 코드로 먼저 나누고, 401은 detail 문구로 어디서 막혔는지 찾아요. 아래 세 줄은 준비가 덜 된 경우예요. 키, 표, 코드 중 하나가 아직 12강 모양이에요. 서버 터미널이나 pytest 화면의 맨 아래부터 읽어요.")

o = [sec("recap")] + head(PW_, "누구인지 묻고, 해도 되는지 묻고, 테스트로 남겨요")
RCP = [("GET /products", "누구나", "그대로"), ("POST · PUT · DELETE /products", "누구나", "dependencies=[Depends(get_admin)]"), ("POST /orders", "누구나", 'user=Depends(get_user), user["id"] 저장'), ("GET /orders", "모두의 주문", "WHERE user_id = %s"),
       ("비밀번호", "없음", "Argon2 해시만 저장"), ("테스트", "14개", "23개. 막혀야 할 요청까지")]
o.append(table(96, 196, 1728, [("", 560), ("12강", 340), ("13강", 828)], [[e(c) for c in r] for r in RCP], 27, 80, attrs=STAGGER(1, 80), colors={(r, 2): SRV for r in range(1, len(RCP))}, mono_cols=(0, 2)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:790px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "고객이 주문 하나를 보는 GET /orders/{order_id}를 더해 보세요. 남의 주문 번호면 404를 보내고, 막히는지 확인하는 테스트도 하나 적어요.") + '</div>')
W("recap", o, "12강과 나란히 놓아 봤어요. 상품 목록을 보는 요청은 그대로이고, 나머지는 누구인지와 해도 되는지를 묻게 됐어요. 비밀번호는 해시만 남기고, 테스트는 막혀야 할 요청까지 적어 23개가 됐어요. 14강에서는 주문을 지우지 않고 표를 바꾸는 방법을 배워요. 혼자 해 볼 거리도 하나 남겨요. 주문 하나를 보는 주소를 더해 보세요. 남의 번호면 403 대신 404를 보내면, 그 번호의 주문이 있다는 것도 알려 주지 않아요. 테스트를 먼저 적고 시작하면 더 좋아요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "누구나 상품을 지워요", "open", "flow"), ("Settings", MAG, "비밀번호를 해시로 저장하기", "tables", "signup"),
         ("Link", TOK, "로그인하면 토큰 주기", "secret", "form"), ("Search", CLI, "토큰으로 고객 찾기", "get_user", "docs"),
         ("Star", OR, "관리자만, 내 주문만", "get_admin", "mine"), ("Activity", SRV, "깨진 테스트 고치기", "broken", "hole"),
         ("Code", RED, "자주 나는 오류", "e_key", "e_sql"), ("Lightbulb", TEAL, "운영에 쓰기 전에", "brute", "missing")]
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("아무나 상품을 지우는 장면에서 시작해 막히는 자리마다 하나씩 붙여요. 1파트는 서버가 묻지 않는 두 질문, 2파트는 비밀번호를 해시로 저장하는 일이에요. 3파트에서 로그인하면 토큰을 주고, 4파트에서 그 토큰으로 누구인지 찾아요. 5파트는 관리자와 내 주문, 6파트는 로그인을 붙여 깨진 테스트예요. 7파트는 자주 나는 오류, 8파트는 이 코드를 운영에 그대로 쓰면 안 되는 까닭이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T06:00:00Z"}, "lists": "js", "title": "로그인과 권한", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
