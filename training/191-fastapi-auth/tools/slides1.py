# Slides of FastAPI 13강, cover to part 4. Run through gen.py, which defines the helpers.
FACT = RES["facts"]


def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 13강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:96px;font-weight:900;line-height:1.14;color:#F6F5F1">로그인과 권한</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">상품은 관리자만 고치고<br>고객은 자기 주문만 봐요</p>']
cov.append(nbox(1430, 400, 340, 280, "쇼핑몰 API", "#5BC48A", "로그인과 권한 확인", 2, fill="#252C3A", subc="#C9D2E3"))
for yy, t_, c_, r_, o_ in ((300, "DELETE /products/4", "#C74B4B", "401", 3), (540, "DELETE + 고객 토큰", "#D08A2E", "403", 4), (780, "DELETE + 관리자 토큰", "#2F9E5B", "204", 5)):
    cov.append(arrow(1190, yy, 1420, 540 + (yy - 540) * 0.35, c_, o_, 5, 20))
    cov.append(dot(1010, yy, t_, c_, fade(o_), 24))
    cov.append(p(f"position:absolute;left:{1250}px;top:{yy - 62 if yy < 700 else yy + 6}px;font-family:{MONO};font-size:34px;font-weight:700;color:{lt(RED) if r_ == '401' else lt(OR) if r_ == '403' else lt(GR)}", r_, fade(o_)))
W("cover", cov, "쇼핑몰 API에 로그인을 추가해요. 지금은 주소만 알면 누구나 상품을 지울 수 있어요. 강의를 마치면 같은 DELETE 요청이라도 토큰이 없으면 401, 고객의 토큰이면 403을 보내고, 관리자의 토큰일 때만 상품을 지우고 204를 보내요. 고객은 로그인해서 자기 주문만 봐요. 로그인을 추가하느라 함께 고쳐야 할 곳은 12강에서 만든 테스트로 찾아요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: anyone deletes a product
# =====================================================================================================================
P1 = "1. 로그인이 필요한 이유"
o = [sec("open")] + head(P1, "로그인하지 않아도 상품을 지우고 가격을 바꿔요")
rows = crows("open", "curl -i -X DELETE") + crows("open", "curl -X PUT") + crows("open", "curl localhost:8000/products") + crows("open", "curl localhost:8000/orders")
t1 = T(96, 196, 1728, [r for r in rows if r[1].strip()], 27, "요청을 보내는 터미널", min_fs=24)
o.append(t1.html())
o.append(t1.box(1, 1, "204 No Content", RED))
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "가위가 삭제됐어요", lt(RED), 1, 26))
o.append(t1.box(2, t1.find('"price":100'), '"price":100', RED))
o.append(tag(t1.xs(t1.find('"price":100'), t1.lines[t1.find('"price":100')][1]) + 40, t1.y(t1.find('"price":100')), "4,500원에서 100원으로", lt(RED), 2, 26))
i_ = t1.find("/orders")
o.append(tag(t1.xs(i_ + 1, t1.lines[i_ + 1][1]) + 40, t1.y(i_ + 1), "다른 고객의 주문도 보여요", lt(RED), 3, 26))
o.append(caption(t1.top + t1.h + 40, "이 상태에서도 12강 테스트 14개는 모두 통과해요. 권한을 확인하는 테스트가 없어서예요", 4, size=34))
W("open", o, "12강을 마친 서버에 로그인하지 않고 요청을 보냈어요. DELETE는 204를 받았고 가위가 상품 목록에서 사라졌어요. PUT으로 4,500원이던 스프링노트를 100원으로 바꿨고, GET /orders로는 다른 고객의 주문까지 조회했어요. 서버에는 요청을 보낸 사람이 누구인지 확인하는 코드가 없어요. 이 상태에서도 12강 테스트 14개는 모두 통과해요. 관리자만 지울 수 있다는 규칙을 테스트에 적지 않았기 때문이에요. 이 화면과 뒤의 화면에서는 설명에 필요 없는 응답 헤더를 뺐어요." + REALN)

o = [sec("who")] + head(P1, "서버가 확인할 두 가지, 로그인과 권한")
for k, (q, c, name, code_, body_, fn) in enumerate((("누구인가요?", CLI, "로그인", "401", "누구인지 확인하지 못했어요. 로그인하면 해결돼요", "get_user"), ("해도 되는 일인가요?", OR, "권한", "403", "누구인지는 알지만 권한이 없어요", "get_admin"))):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:210px;width:844px;height:470px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px;padding:36px 44px;display:flex;flex-direction:column;gap:20px">'
             + p(f"font-size:30px;font-weight:700;color:{c}", f"{k + 1}. {name}") + p(f"font-size:60px;font-weight:900;color:{INK}", q)
             + p(f"font-family:{MONO};font-size:64px;font-weight:700;color:{RED};margin-top:12px", code_) + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", body_)
             + p(f"font-size:26px;color:{SUB}", "만들 함수 " + m(fn, c)) + '</div>')
o.append(table(96, 720, 1728, [("요청", 700), ("보낼 수 있는 사람", 1028)], [["GET /products", "누구나. 로그인하지 않아도 상품 목록을 봐요"], ["POST · PUT · DELETE /products", "관리자만"], ["GET · POST /orders", "로그인한 고객. 목록에는 자기 주문만 나와요"]], 27, 68, attrs=STAGGER(3, 100), mono_cols=(0,), colors={(1, 1): OR, (2, 1): CLI}))
W("who", o, "로그인으로는 누구인지 확인하고, 권한으로는 그 사람이 해도 되는 일인지 확인해요. 누구인지 모르면 401, 누구인지 알지만 권한이 없으면 403을 보내요. 401은 다시 로그인하면 해결되지만, 403은 고객이 다시 로그인해도 그대로예요. Next.js 20강에서도 401과 403을 나눠 썼지만, 여기서 처음부터 다시 만드니 그 강의를 듣지 않았어도 괜찮아요. 아래 표는 이 API의 권한 규칙이에요. 상품 목록은 누구나 보고, 상품을 바꾸는 세 요청은 관리자만, 주문은 로그인한 고객만 보내요.")

o = [sec("flow")] + head(P1, "비밀번호는 로그인할 때 한 번, 그 뒤로는 토큰을 보내요")
cx = [260, 960, 1660]
for x, nm, c_, sb in ((cx[0], "curl", CLI, "요청"), (cx[1], "FastAPI", SRV, "auth.py"), (cx[2], "users", DB, "shop_demo")):
    o.append(nbox(x - 165, 196, 330, 110, nm, c_, sb, None, fs=32))
    o.append(f'<div style="position:absolute;left:{x - 2}px;top:306px;width:4px;height:620px;background:{LINE}"></div>')
SEQ = [(0, 1, "POST /token  이름과 비밀번호", REQ, 1, False), (1, 2, "이름으로 해시 찾기", DB, 1, False), (1, 0, "토큰 (30분짜리)", TOK, 2, True),
       (0, 1, "GET /orders  +  토큰", REQ, 3, False), (1, 2, "토큰의 번호로 사용자 찾기", DB, 3, False), (1, 0, "내 주문만", RESP, 4, True)]
for k, (a_, b_, t_, c_, od, ds) in enumerate(SEQ):
    yy = 380 + k * 92 + (30 if k > 2 else 0)
    s_ = 1 if b_ > a_ else -1
    o.append(arrow(cx[a_] + 10 * s_, yy, cx[b_] - 12 * s_, yy, c_, od, 5, 18, dash=ds))
    o.append(label((cx[a_] + cx[b_]) / 2, yy - 28, t_, c_, od, 26, mono=False))
o.append(caption(960, "토큰을 가진 사람은 30분 동안 비밀번호 없이 요청을 보내요", 5, SUB, 30))
W("flow", o, "먼저 POST /token에 이름과 비밀번호를 보내요. 서버는 users 테이블에서 그 이름의 해시를 찾아 비교하고, 맞으면 30분 동안 쓸 수 있는 토큰을 보내요. 그다음 요청부터는 비밀번호 대신 토큰을 헤더에 넣어요. 서버는 토큰에 적힌 번호로 누구의 요청인지 확인해요. users 테이블에는 고객과 관리자가 함께 들어 있어서, 둘을 합쳐 부를 때는 사용자라고 할게요. 토큰만 있으면 누구든 그 사용자로 요청을 보낼 수 있어요. 토큰이 유출됐을 때 어떤 일이 생기는지는 8파트에서 다뤄요. 이 장은 실행 결과가 아니라 설명용 그림이에요.")

# =====================================================================================================================
# Part 2: users table and passwords
# =====================================================================================================================
P2 = "2. 비밀번호를 해시로 저장하기"
o = [sec("tables")] + head(P2, "users 테이블을 만들고 orders에 user_id를 추가해요")
SQLF = F["s191/shop.sql"]
a_ = next(k for k, l in enumerate(SQLF) if l.startswith("CREATE TABLE users")) + 1
b_ = next(k for k, l in enumerate(SQLF) if "DEFAULT '접수'" in l) + 2
ed = PYED(96, 180, 1100, SQLF, a_, b_, 27, fname="shop.sql", lang="SQL")
o.append(ed.html())
o.append(ed.under(1, 2, "UNIQUE", DB))
o.append(ed.boxw(1, 3, "password_hash", MAG))
o.append(ed.boxw(2, 4, "is_admin", OR))
i_ = ed.find("user_id")
o.append(ed.boxw(3, i_, "user_id", CLI))
x_ = 1240
for k, (t_, tx, c_) in enumerate((("name UNIQUE", "같은 이름으로 두 번 가입할 수 없어요", DB), ("password_hash", "비밀번호 대신 해시를 저장하는 열이에요", MAG), ("is_admin", "관리자인지 저장해요. 기본값은 false예요", OR), ("user_id", "주문한 사용자의 번호예요. 비워 둘 수 없어요", CLI))):
    yy = 206 + k * 138
    od = (1, 1, 2, 3)[k]
    o.append(p(f"position:absolute;left:{x_}px;top:{yy}px;width:584px;font-family:{MONO};font-size:30px;font-weight:700;color:{c_}", t_, fade(od)))
    o.append(p(f"position:absolute;left:{x_}px;top:{yy + 46}px;width:584px;font-size:27px;line-height:1.4;color:{INK};word-break:keep-all", tx, fade(od)))
o.append(note_box(96, 880, 1728, b("이 파일을 실행하면 앞에서 만든 상품과 주문이 지워져요. ", RED) + "맨 위에 DROP TABLE이 세 줄 있어요. 예전 주문에는 누가 주문했는지 기록이 없어서, 실습에서는 처음부터 다시 시작해요.", RED, 4, 30))
W("tables", o, "새 shop.sql에는 users 테이블이 추가됐어요. name은 UNIQUE라서 같은 이름을 두 번 저장할 수 없고, password_hash에는 비밀번호 대신 해시를 저장해요. 해시가 무엇인지는 9쪽에서 설명해요. is_admin은 관리자인지 저장하는 열이고 기본값은 false예요. orders에는 user_id 열이 생겼어요. NOT NULL이라서 누가 주문했는지 모르는 주문은 저장되지 않아요. 이 파일을 실행하면 앞 강의에서 만든 상품과 주문이 지워져요. 실제 서비스에서는 테이블을 지우지 않고 ALTER TABLE로 열을 추가해요. 이때 예전 주문의 user_id를 어떻게 채울지 먼저 정해야 해요.")

o = [sec("load")] + head(P2, "두 데이터베이스에서 shop.sql을 실행하고 패키지 설치하기")
L_ = SC["load"]
lo = kinds(clean(L_[1]["out"]))
rows = [("cmd", "cd ~/shop-api"), ("cmd", L_[0]["cmd"]), ("cmd", L_[1]["cmd"]), ("dim", f"(위 {len(lo) - 4}줄은 줄였어요)")] + lo[-4:] + [("cmd", L_[2]["cmd"]), ("dim", "(위와 같은 출력이에요)")]
t1 = T(96, 196, 1728, rows, 25, "터미널 · shop-api")
o.append(t1.html())
o.append(t1.under(1, t1.find("-d shop_demo"), "shop_demo", DB))
o.append(t1.under(1, t1.find("-d shop_test"), "shop_test", OR))
o.append(tag(t1.xs(t1.find("-d shop_test"), t1.lines[t1.find("-d shop_test")][1]) + 30, t1.y(t1.find("-d shop_test")), "테스트용 DB에서도 실행해요", lt(OR), 1, 25))
u_ = SC["uv_add"][0]
ul = [l for l in clean(u_["out"]).split("\n") if l.strip()]
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", u_["cmd"])] + [("ok" if l.startswith(" +") else "dim", l) for l in ul if "cffi" not in l and "pycparser" not in l], 24, "터미널 · shop-api", fade(2))
o.append(t2.html())
o.append(t2.box(3, t2.find("pwdlib=="), l_ := t2.lines[t2.find("pwdlib==")][1].strip(), MAG))
o.append(tag(t2.xs(t2.find("pwdlib=="), t2.lines[t2.find("pwdlib==")][1]) + 40, t2.y(t2.find("pwdlib==")), "비밀번호 해시", lt(MAG), 3, 25))
o.append(t2.box(3, t2.find("pyjwt=="), t2.lines[t2.find("pyjwt==")][1].strip(), TOK))
o.append(tag(t2.xs(t2.find("pyjwt=="), t2.lines[t2.find("pyjwt==")][1]) + 40, t2.y(t2.find("pyjwt==")), "토큰 발급과 확인", lt(TOK), 3, 25))
W("load", o, "새 shop.sql은 두 데이터베이스에서 모두 실행해요. shop_demo는 서버가, shop_test는 12강의 테스트가 써요. shop_test를 빠뜨리면 서버는 정상인데 테스트만 실패해요. 패키지는 두 개를 설치해요. pwdlib은 비밀번호를 해시로 바꾸고 비교할 때, pyjwt는 토큰을 발급하고 확인할 때 써요. FastAPI 공식 문서에서도 두 패키지를 함께 써요. 대괄호 안의 argon2는 해시 방식의 이름이에요. 터미널에서는 대괄호가 다른 뜻으로 쓰일 수 있어서 큰따옴표로 감싸요. 파일을 받는 화면은 같은 파일을 연습용 서버에 올려 받은 결과예요.")

o = [sec("plain")] + head(P2, "입력받은 비밀번호를 저장하면 테이블에 글자 그대로 남아요")
k_ = next(i for i, l in enumerate(AUTH) if "return conn.execute(sql, (body.name, password_hash.hash" in l)
ed = PYED(96, 196, 1728, AUTH, k_ + 1, k_ + 1, 30, lines=[AUTH[k_].replace("password_hash.hash(body.password)", "body.password")])
o.append(ed.html())
o.append(ed.boxw(1, 0, "body.password", RED))
r_ = SC["plain"]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", r_[0]["cmd"].replace("-i ", "", 1)), ("out", clean(r_[0]["out"]).split("\n")[-1]), ("cmd", r_[1]["cmd"].replace("-i ", "", 1)), ("out", clean(r_[1]["out"]).split("\n")[-1])], 24, "요청을 보내는 터미널", fade(2))
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 28, 1728, [("cmd", r_[2]["cmd"])] + kinds(clean(r_[2]["out"])), 27, "터미널 · shop-api", fade(3))
o.append(t2.html())
o.append(t2.mark(4, t2.find("shop-pass-1"), "shop-pass-1", RED))
o.append(t2.mark(4, t2.find("shop-pass-1", 1), "shop-pass-1", RED))
o.append(tag(t2.xs(t2.find("shop-pass-1"), t2.lines[t2.find("shop-pass-1")][1]) + 50, t2.y(t2.find("shop-pass-1")) + 20, "두 고객의 비밀번호가 같다는 것도 드러나요", lt(RED), 4, 27))
o.append(caption(t2.top + t2.h + 28, "같은 비밀번호를 메일이나 은행에도 썼다면 그 계정까지 위험해져요", 5, size=32))
W("plain", o, "가입할 때 받은 비밀번호를 그대로 INSERT했을 때의 결과예요. 두 고객이 가입했고 응답에는 비밀번호가 없어요. 하지만 psql로 테이블을 조회하면 입력한 글자가 그대로 나와요. 데이터베이스에 접속하는 동료나 유출된 백업 파일을 얻은 사람도 같은 화면을 봐요. 여러 사이트에 같은 비밀번호를 쓰는 사람이 많아서 피해가 다른 서비스의 계정으로 이어지기도 해요. 결과를 보여 주려고 한 줄만 바꿔 실행한 코드이니 따라 입력하지 마세요.")

o = [sec("hash")] + head(P2, "해시는 되돌릴 수 없어서 verify로 비교해요")
tl = CODE["try_hash"].rstrip("\n").split("\n")
ed = PYED(96, 180, 1728, tl, 1, len(tl), 23, fname="try_hash.py")
o.append(ed.html())
hl_ = clean(SC["hash"][0]["out"]).split("\n")
hl_ = [l for l in hl_ if l.strip()]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", SC["hash"][0]["cmd"])] + [("out", l) for l in hl_], 25, "터미널 · shop-api", fade(1))
o.append(t1.html())
o.append(ed.lsp(1, 3, 4, MAG))
o.append(tag(t1.xs(3, "False") + 40, t1.y(3), "비밀번호가 같아도 두 해시가 달라요", lt(MAG), 2, 26))
o.append(ed.lsp(3, 8, 1, SRV))
o.append(tag(t1.xs(4, "True") + 40, t1.y(4), "올바른 비밀번호", lt(SRV), 3, 26))
o.append(ed.lsp(4, 9, 1, RED))
o.append(tag(t1.xs(5, "False") + 40, t1.y(5), "틀린 비밀번호", lt(RED), 4, 26))
o.append(lspot_off(5))
o.append(why("해시에서 비밀번호를 알아내는 함수는 없어요. 로그인할 때 받은 값을 다시 계산해서 비교해요.", 5))
W("hash", o, "해시는 원래 비밀번호로 되돌릴 수 없게 계산한 값이에요. PasswordHash.recommended()를 쓰면 pwdlib이 권장하는 설정으로 해시를 만들어요. 같은 비밀번호로 두 번 만들었는데 결과가 달라요. 해시를 만들 때마다 솔트라는 무작위 값을 섞기 때문이에요. ==로 비교하면 늘 False라서 verify를 써요. verify는 저장한 해시에서 솔트를 꺼내, 받은 비밀번호와 함께 다시 계산해요. 결과가 같으면 True, 다르면 False예요. 직접 실행하면 화면과 다른 해시가 나와요. try_hash.py는 확인한 뒤에 지워요.")

o = [sec("anatomy")] + head(P2, "해시 한 줄에 들어 있는 방식, 비용, 솔트, 결과")
hs = hl_[0]
pt = hs.split("$")[1:]
cols_ = [CLI, GRAY, OR, SRV, MAG]
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:120px;border-radius:16px;background:{TERM_BG};display:flex;align-items:center;justify-content:center">'
         + p(f"font-family:{MONO};font-size:28px;white-space:nowrap;color:#8B949E", "".join('$' + f'<span style="color:{lt(c)};font-weight:700">{e(t)}</span>' for t, c in zip(pt, cols_))) + '</div>')
DESC = [(pt[0], "해시 방식의 이름이에요. 비밀번호용이라 일부러 느리게 계산해요", CLI), (pt[2], "메모리 64MiB, 3번 반복, 병렬 4. 한 번 계산할 때 드는 비용이에요", OR),
        (pt[3], "솔트. 해시마다 다른 무작위 값이라 비밀번호가 같아도 해시가 달라요", SRV), (pt[4][:22] + "…", "비밀번호와 솔트를 함께 계산한 결과예요", MAG)]
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:96px;top:370px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:560px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(t)) + p(f"flex:1;font-size:32px;color:{INK};word-break:keep-all", e(d)) + '</div>' for t, d, c in DESC) + '</div>')
o.append(caption(880, "sha256은 계산이 빨라서 흔한 비밀번호를 많이 대입해 보기 쉬워요. 비밀번호에는 쓰지 마세요", 2, SUB, 32))
W("anatomy", o, "해시 한 줄은 달러 기호로 다섯 부분으로 나뉘어요. 맨 앞의 argon2id는 방식 이름이고 v=19는 규격 버전이에요. 세 번째는 계산에 드는 비용이에요. 메모리 65536KiB, 곧 64MiB를 쓰고 3번 반복해요. 웹 보안 단체 OWASP가 권하는 최솟값은 메모리 19MiB와 2번 반복이라서, pwdlib의 기본 설정이 더 많은 비용을 써요. 네 번째가 솔트, 마지막이 결과예요. 솔트는 숨기지 않아도 돼요. 해시마다 솔트가 달라서, 공격자가 흔한 비밀번호의 해시를 미리 계산해 두고 여러 사용자에게 한꺼번에 쓸 수 없어요. sha256은 파일이 바뀌었는지 확인할 때는 알맞지만 비밀번호를 저장하기에는 너무 빨라요. 기준은 OWASP Password Storage Cheat Sheet에서 2026년 12월 23일에 확인했어요.")

o = [sec("signup")] + head(P2, "가입할 때 해시만 저장하고 응답에서도 비밀번호를 빼요")
a_, b_ = fn_range(AUTH, "def create_user")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 25)
o.append(ed.html())
i_ = ed.find("password_hash.hash")
o.append(ed.under(1, i_, "password_hash.hash(body.password)", MAG))
o.append(ed.boxw(2, 1, "-> User", RESP))
o.append(tag(ed.end(1) + 40, ed.cy(1), "응답에는 id, name, isAdmin만 들어가요", lt(RESP), 2, 24))
i_ = ed.find("except UniqueViolation")
o.append(ed.tint(3, i_, 2, RED, 0.22))
o.append(tag(ed.end(i_) + 40, ed.cy(i_), "이름이 겹치면 400으로 응답", lt(RED), 3, 24))
c_, o_, _ = cmdout("signup", "curl -i -X POST localhost:8000/users")
c4, o4, _ = cmdout("signup", "curl -i -X POST localhost:8000/users", 2)
pr = row_of("signup", "docker exec")
rows = [("cmd", c_), ("ok", o_.split("\n")[0]), ("out", o_.split("\n")[-1]), ("cmd", c4), ("err", o4.split("\n")[0]), ("out", o4.split("\n")[-1])]
t1 = T(96, ed.top + ed.h + 22, 1728, rows, 22, "요청을 보내는 터미널", fade(4))
o.append(t1.html())
o.append(p(f"position:absolute;left:96px;top:{t1.top + t1.h + 22:.0f}px;width:1728px;font-size:27px;font-weight:700;color:{SUB}", "psql로 users를 조회하면 password_hash 값이 모두 " + m("$argon2id$…", MAG) + "로 시작해요", fade(5)))
W("signup", o, "가입 함수예요. 비밀번호는 password_hash.hash로 해시를 만들어 INSERT해요. 응답 모델 User에 비밀번호 필드가 없어서, SQL에서 실수로 해시를 가져와도 응답에서는 빠져요. 같은 이름으로 가입하면 데이터베이스에서 UniqueViolation 오류가 나요. 8강에서 외래 키 오류를 처리한 것처럼 except로 잡아 400을 보내요. SELECT로 이름이 있는지 먼저 확인하고 저장하면, 두 사람이 동시에 가입할 때 둘 다 확인을 통과할 수 있어요. UNIQUE로 막으면 한 명만 저장돼요. 비밀번호가 8자보다 짧거나 128자보다 길면 5강에서 본 422를 보내요. 길이를 128자까지로 정한 것은 아주 긴 값을 해시하느라 서버가 자원을 쓰지 않게 하려는 거예요. 422 응답의 input에는 고객이 보낸 비밀번호가 그대로 들어 있으니 로그에 남기지 마세요.")

# =====================================================================================================================
# Part 3: login gives a token
# =====================================================================================================================
P3 = "3. 로그인하고 토큰 발급하기"
o = [sec("secret")] + head(P3, "토큰에 서명할 비밀 키를 만들어 .env에 추가하기")
sk = clean(SC["secret"][0]["out"]).strip()
t1 = T(96, 184, 1728, [("cmd", SC["secret"][0]["cmd"]), ("out", sk)], 27, "터미널 · shop-api")
o.append(t1.html())
o.append(tag(t1.xs(1, sk) + 30, t1.y(1), "공개된 키예요. 쓰지 마세요", lt(RED), 1, 26))
ed = PYED(96, t1.top + t1.h + 28, 1728, [], 1, 3, 27, fname=".env", lang="ENV",
          lines=['DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"', "SECRET_KEY=" + sk, "ALLOW_ORIGIN=http://localhost:5173"])
o.append(ed.html())
o.append(ed.boxw(2, 1, "SECRET_KEY", TOK))
ST = F["s191/settings.py"]
i_ = next(k for k, l in enumerate(ST) if l.startswith("class Settings"))
e2 = PYED(96, ed.top + ed.h + 28, 1728, ST, i_ + 1, i_ + 6, 27, fname="settings.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.under(3, e2.find("secret_key"), "secret_key: str = Field(min_length=32)", TOK))
o.append(tag(e2.end(e2.find("secret_key")) + 30, e2.cy(e2.find("secret_key")), "없거나 32자보다 짧으면 실행 오류", lt(TOK), 3, 24))
o.append(why("키를 아는 사람은 누구의 토큰이든 만들 수 있어요. Git에 올리지 말고 .env에만 적어요.", 4))
W("secret", o, "서버가 발급한 토큰인지 확인하려고 토큰에 서명을 붙여요. 서명은 서버만 아는 비밀 키로 계산해요. 키는 직접 지어내지 말고 openssl rand -hex 32로 만드세요. 32바이트, 256비트 길이의 무작위 값이 64글자로 나와요. 다음 장에서 쓸 서명 방식 HS256에 알맞은 길이예요. 화면의 키는 촬영용으로 한 번 쓰고 버렸으니 각자 만든 값을 넣어요. 11강에서 만든 .env에 한 줄을 추가하고, settings.py의 Settings에도 secret_key를 추가해요. .env.example에는 이름만 적어요. min_length=32는 글자 수만 확인해서 cafe1234를 네 번 이어 적은 값도 통과해요. 그러니 명령으로 만든 값을 쓰세요. Windows에서는 Git Bash에 openssl이 들어 있지만, 직접 실행해서 확인하지는 못했어요.")

o = [sec("make_token")] + head(P3, "토큰에는 사용자 번호와 만료 시각만 넣어요")
a_, b_ = fn_range(AUTH, "def make_token")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 32)
o.append(ed.html())
o.append(ed.lsp(1, 1, 1, OR))
o.append(ed.lsp(2, 2, 1, CLI))
o.append(ed.lsp(3, 3, 1, TOK))
o.append(lspot_off(4))
NT = [("end", "지금 시각에 30분을 더해요. timezone.utc를 쓰면 서버가 어느 나라에 있어도 같은 시각이에요", OR),
      ("sub", "누구의 토큰인지 나타내요. 사용자 번호를 문자열로 바꿔 넣어요", CLI),
      ("exp", "만료 시각이에요. 이 시각이 지난 토큰을 확인하면 pyjwt에서 오류가 나요", OR),
      ("HS256", "비밀 키로 서명을 계산하는 방식이에요", TOK)]
o.append(f'<div style="position:absolute;left:96px;top:{ed.top + ed.h + 40}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise((1, 2, 2, 3)[k])} style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:230px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", t) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for k, (t, d, c) in enumerate(NT)) + '</div>')
o.append(why("관리자인지는 토큰에 넣지 않아요. 요청마다 테이블에서 읽어야 권한을 바꾼 즉시 적용돼요.", 5))
W("make_token", o, "토큰을 만드는 함수의 본문은 세 줄이에요. 첫 줄에서 지금 시각에 30분을 더해 만료 시각을 구해요. 둘째 줄은 토큰에 넣을 내용이에요. sub는 subject의 줄임말로 누구의 토큰인지 나타내고, 규격에서 문자열로 정해 두어서 str로 바꿔요. exp는 expiration, 만료 시각이에요. 셋째 줄에서 비밀 키로 서명해 긴 문자열 하나로 만들어요. 관리자인지는 넣지 않았어요. 토큰에 적어 두면 테이블에서 관리자 권한을 없애도 토큰이 만료될 때까지 관리자로 처리되기 때문이에요.")

o = [sec("jwt")] + head(P3, "JWT의 내용은 비밀 키가 없어도 읽을 수 있어요")
fk = FACT["token"]
hh, pp, ss = fk["token"].split(".")
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:140px;border-radius:16px;background:{TERM_BG};display:flex;align-items:center;justify-content:center">'
         + p(f"width:1660px;font-family:{MONO};font-size:27px;line-height:1.6;word-break:break-all;text-align:center;font-weight:700;color:#8B949E", f'<span style="color:{lt(GRAY)}">{hh}</span>.<span style="color:{lt(CLI)}">{pp}</span>.<span style="color:{lt(TOK)}">{ss}</span>') + '</div>')
for k, (t_, bd, d_, c_) in enumerate((("헤더", json.dumps(fk["header"]), "서명 방식", GRAY), ("내용", json.dumps(fk["payload"]), "사용자 번호와 만료 시각", CLI), ("서명", ss[:20] + "…", "앞의 두 부분을 비밀 키로 계산한 값", TOK))):
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:{96 + k * 584}px;top:366px;width:560px;height:190px;box-sizing:border-box;border-top:6px solid {c_};background:#FFFFFF;border-radius:0 0 14px 14px;padding:22px 26px;display:flex;flex-direction:column;gap:12px">'
             + p(f"font-size:28px;font-weight:900;color:{c_}", t_) + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{INK};white-space:nowrap", e(bd)) + p(f"font-size:25px;color:{SUB}", d_) + '</div>')
tl = CODE["try_token"].rstrip("\n").split("\n")
ed = PYED(96, 590, 1728, [], 1, 4, 25, fname="try_token.py", lines=[tl[0], tl[1], 'token = "' + hh[:12] + "…" + ss[-6:] + '"', tl[3]], attrs=fade(2))
o.append(ed.html())
pk_ = [l for l in clean(SC["peek"][0]["out"]).split("\n") if l.strip()][-1]
t1 = T(96, ed.top + ed.h + 20, 1728, [("cmd", SC["peek"][0]["cmd"]), ("out", pk_)], 25, "터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(tag(t1.xs(1, pk_) + 40, t1.y(1), "비밀 키 없이 읽은 내용이에요. 비밀번호나 전화번호는 넣지 마세요", lt(RED), 3, 25))
W("jwt", o, "이런 형식의 토큰을 JWT(JSON Web Token)라고 해요. 점 두 개로 나뉜 세 부분이 헤더, 내용, 서명이에요. 헤더에는 서명 방식이, 내용에는 사용자 번호와 만료 시각이 들어 있어요. 이 두 부분은 암호화하지 않고 Base64라는 방식으로 표기만 바꾼 것이라서 비밀 키가 없어도 읽을 수 있어요. 서명으로는 내용을 고쳤는지 확인할 수 있지만 내용을 숨기지는 못해요. 아래 코드는 서명을 확인하지 않고 내용만 꺼내요. 토큰을 들여다볼 때만 쓰고, 서버 코드에서는 verify_signature를 끄지 마세요. try_token.py의 토큰은 길어서 가운데를 줄였어요. exp의 숫자는 1970년 1월 1일부터 지난 시간을 초로 센 값이에요.")

o = [sec("login")] + head(P3, "POST /token에서 해시를 비교하고 토큰을 발급해요")
a_, b_ = fn_range(AUTH, "def login")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 26)
o.append(ed.html())
o.append(ed.boxw(1, 1, "OAuth2PasswordRequestForm", REQ))
i_ = ed.find("verify(")
o.append(ed.under(2, i_, "password_hash.verify(form.password, saved)", MAG))
i_ = ed.find("raise HTTPException")
o.append(ed.tint(3, i_ - 1, 6, RED, 0.18))
i_ = ed.find("make_token(")
o.append(ed.under(4, i_, 'make_token(row["id"])', TOK))
c_, o_, _ = cmdout("login", "curl -i -X POST localhost:8000/token")
t1 = T(96, ed.top + ed.h + 24, 1728, [("cmd", c_), ("ok", o_.split("\n")[0]), ("out", o_.split("\n")[-1])], 20, "요청을 보내는 터미널", fade(5), min_fs=20)
o.append(t1.html())
W("login", o, "로그인 함수예요. OAuth2PasswordRequestForm을 쓰면 폼으로 온 username과 password를 읽어요. 두 이름은 로그인과 토큰 발급 방식을 정한 OAuth2 규격에 나와 있어요. 이름으로 사용자를 찾고, 받은 비밀번호를 저장된 해시와 verify로 비교해요. 다르면 401을 보내고, WWW-Authenticate 헤더로 토큰이 필요하다고 알려요. 맞으면 make_token으로 만든 토큰을 access_token이라는 이름으로 보내요. token_type의 bearer는 이 토큰을 가진 사람을 그 사용자로 인정한다는 뜻이에요. curl에 -d를 두 번 쓰면 폼 필드 두 개를 보내요.")

md, mp = FACT["ms_dummy"], FACT["ms_plain"]
o = [sec("same")] + head(P3, "이름이 틀려도 비밀번호가 틀려도 같은 응답을 보내요")
r1, r2 = cmdout("login", "curl -i -X POST localhost:8000/token", 1), cmdout("login", "curl -i -X POST localhost:8000/token", 2)
rows = [("cmd", r1[0]), ("err", r1[1].split("\n")[0]), ("out", r1[1].split("\n")[-1]), ("cmd", r2[0]), ("err", r2[1].split("\n")[0]), ("out", r2[1].split("\n")[-1])]
t1 = T(96, 196, 1728, rows, 25, "요청을 보내는 터미널")
o.append(t1.html())
o.append(t1.under(1, 0, "shop-pass-2", RED))
o.append(t1.under(1, 3, "nobody", RED))
o.append(tag(t1.xs(5, t1.lines[5][1]) + 40, t1.y(5), "어느 쪽이 틀렸는지 알 수 없어요", lt(OR), 1, 26))
yb = t1.top + t1.h + 40
o.append(p(f"position:absolute;left:96px;top:{yb}px;width:1728px;font-size:30px;font-weight:900;color:{INK}", "응답 시간 (15번 보낸 중간값)", fade(2)))
sc_ = 900 / max(md["known"], mp["known"], md["unknown"])
for k, (nm, d_, od) in enumerate((("없는 이름이면 바로 401을 보낼 때", mp, 2), ("DUMMY_HASH와 비교할 때", md, 3))):
    y_ = yb + 64 + k * 160
    o.append(p(f"position:absolute;left:96px;top:{y_ + 26}px;width:460px;font-size:28px;font-weight:700;color:{INK};word-break:keep-all", nm, fade(od)))
    for j, (lb, key, c_) in enumerate((("있는 이름", "known", GRAY), ("없는 이름", "unknown", RED if k == 0 else SRV))):
        o.append(p(f"position:absolute;left:580px;top:{y_ + j * 56}px;width:140px;font-size:25px;color:{SUB}", lb, fade(od)))
        o.append(f'<div{WIPE(od)} style="position:absolute;left:720px;top:{y_ + j * 56}px;width:{d_[key] * sc_:.0f}px;height:38px;border-radius:6px;background:{c_}"></div>')
        o.append(p(f"position:absolute;left:{736 + d_[key] * sc_:.0f}px;top:{y_ + j * 56}px;font-family:{MONO};font-size:26px;font-weight:700;color:{c_}", f"{d_[key]:.0f}ms", fade(od)))
o.append(why("응답 시간이 다르면 가입한 이름을 알아낼 수 있어요. 없는 이름도 해시를 한 번 비교해요.", 4))
W("same", o, f"없는 이름이라고 알려 주면, 이름을 바꿔 가며 요청해서 누가 가입했는지 알아낼 수 있어요. 그래서 두 경우에 같은 상태 코드와 같은 안내를 보내요. 응답 시간도 단서가 돼요. 없는 이름일 때 해시 계산을 건너뛰면, 있는 이름은 {mp['known']:.0f}밀리초, 없는 이름은 {mp['unknown']:.0f}밀리초가 걸렸어요. auth.py에서는 서버를 시작할 때 DUMMY_HASH를 하나 만들어 두고, 없는 이름이면 이 해시와 비교해요. 고친 뒤에는 {md['known']:.0f}밀리초와 {md['unknown']:.0f}밀리초로 비슷해졌어요. 숫자는 컴퓨터마다 달라요. 다만 가입할 때는 이미 있는 이름이라고 알려 줘요. 가입한 이름을 완전히 숨기려면 가입 방법도 바꿔야 해서 35쪽 표에 적어 뒀어요.")

o = [sec("form")] + head(P3, "로그인 요청의 본문은 JSON 대신 폼이에요")
r3 = cmdout("login", "curl -i -X POST localhost:8000/token", 3)
t1 = T(96, 196, 1728, [("cmd", r3[0]), ("err", r3[1].split("\n")[0]), ("out", r3[1].split("\n")[-1])], 27, "요청을 보내는 터미널", min_fs=23)
o.append(t1.html())
o.append(t1.box(1, t1.find("422 Unp"), "422 Unprocessable Content", RED))
o.append(t1.under(1, 0, "-H \"Content-Type: application/json\"", RED))
yy = t1.top + t1.h + 44
o.append(table(96, yy, 1728, [("", 360), ("POST /users", 684), ("POST /token", 684)],
               [["본문 형식", '{"name": "haneul", …}', "username=haneul&amp;password=…"], ["Content-Type", "application/json", "application/x-www-form-urlencoded"], ["이름 필드", "name", "username"], ["curl", "-H … -d '{…}'", '-d "username=…" -d "password=…"']],
               27, 84, attrs=STAGGER(2, 100), mono_cols=(1, 2), colors={(0, 2): REQ, (1, 2): REQ, (2, 2): REQ, (3, 2): REQ}))
o.append(why("폼과 username은 OAuth2 규격이 정한 형식이에요. 규격을 따르면 /docs의 로그인 창도 쓸 수 있어요.", 3))
W("form", o, "가입할 때처럼 JSON을 보내면 422를 받아요. 분명히 보냈는데 username과 password가 없다고 나와요. 이 주소에서는 본문을 폼으로 읽기 때문이에요. 폼은 HTML의 form 태그가 보내는 이름=값 형식이에요. curl에서 -H를 빼고 -d만 쓰면 폼으로 보내요. 필드 이름은 가입할 때 쓴 name과 달리 username이에요. OAuth2 규격에 정해진 이름이라 그대로 따라요.")

# =====================================================================================================================
# Part 4: who is this
# =====================================================================================================================
P4 = "4. 토큰으로 사용자 찾기"
o = [sec("get_user")] + head(P4, "get_user에서 서명을 확인하고 사용자를 찾아요")
a_, b_ = fn_range(AUTH, "def get_user")
ed = PYED(96, 190, 1728, AUTH, a_, b_, 24)
o.append(ed.html())
NT = [(0, 1, TOK, "get_token에서 Authorization 헤더의 Bearer 뒤에 있는 토큰을 꺼내요"), (1, 6, RED, "서명이 다르거나, 만료 시각이 없거나 지났으면 pyjwt에서 오류가 나고 401을 보내요"),
      (7, 2, DB, "토큰에 적힌 번호로 users 테이블에서 사용자를 찾아요"), (9, 2, RED, "그사이 탈퇴한 사용자라면 올바른 토큰이어도 401을 보내요")]
for k, (l_, n_, c_, t_) in enumerate(NT):
    o.append(ed.lsp(k + 1, l_, n_, c_))
    o.append(f'<div{rise(k + 1)}{DIM("gu")} style="position:absolute;left:96px;top:{ed.top + ed.h + 14 + k * 58}px;width:1728px;height:54px;display:flex;flex-direction:row;align-items:center;gap:22px">'
             + p(f"width:46px;height:46px;flex:none;border-radius:50%;background:{c_};color:#FFFFFF;font-size:25px;font-weight:900;line-height:46px;text-align:center", str(k + 1)) + p(f"font-size:28px;color:{INK}", t_) + '</div>')
o.append(lspot_off(5))
o.append(why('서명 방식을 algorithms=["HS256"]으로 고정하면 토큰 헤더에 적힌 방식은 쓰지 않아요.', 5))
W("get_user", o, "토큰을 받아 사용자를 반환하는 함수예요. 첫 줄의 get_token은 OAuth2PasswordBearer로 만든 의존성이에요. Authorization 헤더에서 Bearer 뒤의 토큰을 꺼내고, 헤더가 없으면 바로 401을 보내요. jwt.decode에서는 비밀 키로 서명을 다시 계산해 비교하고 만료 시각도 확인해요. 어느 쪽이 틀려도 InvalidTokenError에 속하는 오류라서 except 하나로 잡아요. 토큰의 헤더는 보내는 사람이 고칠 수 있으니, 서명 방식은 algorithms에 직접 적어요. options의 require에는 토큰에 꼭 있어야 하는 이름을 적어요. exp를 빼면 만료 시각이 없는 토큰을 기한 없이 쓸 수 있어요. 우리 키로 exp 없이 만든 토큰을 보내 보니 401을 받았어요. 마지막으로 users 테이블을 조회해요. 요청마다 조회하기 때문에 탈퇴한 사용자의 요청은 바로 거절해요.")

o = [sec("chain")] + head(P4, "의존성은 안쪽부터 차례로 실행돼요")
o.append(nbox(96, 300, 330, 150, "요청", REQ, "Authorization: Bearer …", None, fs=32))
BX = [(520, "get_token", TOK, "토큰 꺼내기", "헤더 없음 401"), (860, "get_user", CLI, "사용자 찾기", "잘못된 토큰 401"), (1200, "get_admin", OR, "관리자 확인", "고객 403"), (1540, "경로 함수", SRV, "delete_product", "")]
for k, (x_, nm, c_, sb, er) in enumerate(BX):
    o.append(nbox(x_, 300, 284, 150, nm, c_, sb, k + 1, fs=29))
    o.append(arrow((436 if k == 0 else x_ - 52), 375, x_ - 8, 375, c_, k + 1, 5, 16))
    if er:
        o.append(arrow(x_ + 142, 456, x_ + 142, 536, RED, k + 1, 4, 14, dash=True))
        o.append(p(f"position:absolute;left:{x_}px;top:548px;width:284px;text-align:center;font-size:28px;font-weight:700;color:{RED}", er, fade(k + 1)))
o.append(nbox(860, 196, 284, 70, "get_conn", CONN, None, 2, fs=26))
o.append(arrow(1002, 268, 1002, 294, CONN, 2, 4, 12))
ls = [AUTH[next(k for k, l in enumerate(AUTH) if l.startswith("get_token ="))], AUTH[next(k for k, l in enumerate(AUTH) if l.startswith("def get_user"))], AUTH[next(k for k, l in enumerate(AUTH) if l.startswith("def get_admin"))]]
ed = PYED(96, 640, 1728, [], 1, 3, 30, lines=ls)
o.append(ed.html())
o.append(ed.under(2, 1, "Depends(get_token)", TOK))
o.append(ed.under(3, 2, "Depends(get_user)", CLI))
o.append(caption(ed.top + ed.h + 24, "한 곳에서 오류가 나면 뒤의 함수는 실행되지 않아요. 경로 함수는 모두 통과한 요청만 처리해요", 5, size=30))
W("chain", o, "8강에서는 경로 함수의 매개변수에 conn=Depends(get_conn)을 적었어요. 의존성 함수의 매개변수에도 Depends를 쓸 수 있어요. get_admin에는 get_user가 필요하고, get_user에는 get_token과 get_conn이 필요해요. FastAPI는 가장 안쪽 의존성부터 차례로 실행해요. 중간에 HTTPException이 나면 거기서 응답을 보내고 경로 함수는 실행하지 않아요. 확인하는 코드를 한 번만 작성하고 여러 경로 함수에 Depends로 연결하면 돼요. 아래 코드는 auth.py에서 세 줄만 모은 것이라 줄 번호가 실제와 달라요. 실행 결과가 아니라 설명용 그림이에요.")

o = [sec("tries")] + head(P4, "고친 토큰과 만료된 토큰은 401을 받아요")
me = SC["me"]
def last(r): return [l for l in clean(r["out"]).split("\n") if l.strip()][-1]
def first(r): return clean(r["out"]).split("\n")[0]
rows, at_ = [], []
for r in me[:4]:
    at_.append(len(rows))
    rows += [("cmd", r["cmd"]), ("ok" if " 200 " in first(r) else "err", first(r)), ("out", last(r))]
t1 = T(96, 196, 1100, rows, 24, "요청을 보내는 터미널")
o.append(t1.html())
RT = [("토큰 없이", "get_token에서 401을 보냈어요", RED), ("발급받은 토큰", "1번 사용자 haneul이에요", SRV),
      ("내용의 sub를 1에서 2로 고침", "서명이 다시 계산한 값과 달라요", RED), ("1분 전에 만료됨", "서명은 맞지만 만료 시각이 지났어요", RED)]
for k, (h_, d_, c_) in enumerate(RT):
    yy = t1.ly(at_[k])
    o.append(note_box(1236, yy, 588, b(h_, c_) + "<br>" + f'<span style="font-size:26px">{e(d_)}</span>', c_, k + 1, 29))
o.append(caption(t1.top + t1.h + 36, "토큰은 " + m('-H "Authorization: Bearer 토큰"', TOK) + " 형식으로 보내요", 5, size=32))
W("tries", o, "GET /users/me는 get_user에서 찾은 사용자를 그대로 반환해요. 토큰을 네 가지로 바꿔 보냈어요. 토큰이 없으면 Not authenticated를 받아요. FastAPI에 미리 정해진 안내예요. 발급받은 토큰을 보내면 haneul의 정보가 와요. 세 번째는 2번 사용자인 것처럼 보내려고 토큰 내용의 sub를 2로 고친 거예요. 내용을 고치면 서명도 새로 계산해야 하는데, 비밀 키가 없으면 계산할 수 없어서 401을 받아요. 네 번째는 만료 시각이 1분 지난 토큰이에요. 30분을 기다리지 않으려고 수업용 키로 지난 시각을 넣어 만들었어요. $TOKEN은 TOKEN=발급받은_토큰으로 터미널에 저장해 둔 변수예요.")

OUTD = os.path.join(HERE, "out")
o = [sec("docs")] + head(P4, "/docs의 Authorize 버튼으로 로그인하기")
for k, (fn_, x_) in enumerate((("authorize.png", 96), ("logged.png", 984))):
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x_}px;top:196px;width:840px;height:581px;border-radius:14px;overflow:hidden;border:2px solid {LINE};background:#FFFFFF">'
             f'<img src="{img_uri(os.path.join(OUTD, fn_))}" style="{"position:absolute;left:-105px;top:-71px;width:1045px;height:721px" if k == 0 else "width:836px;height:577px"};display:block"></div>')
zl, zr = 1045 / 1100, 836 / 1100   # the pictures are 1100 x 760 CSS pixels; the left one is enlarged and cropped to the login box
lx, ly = 98 - 105, 198 - 71        # where the left picture's corner falls on the stage (2px border included)
o.append(outline(1, lx + 266 * zl - 10, ly + 338 * zl - 6, 230 * zl + 20, 100 * zl + 12, OR, 5, 10))    # username and password
o.append(outline(2, 986 + 920 * zr - 6, 198 + 198 * zr - 6, 152 * zr + 12, 34 * zr + 12, SRV, 4, 10))   # Authorize
o.append(outline(2, 986 + 1016.7 * zr - 7, 198 + 626.7 * zr - 7, 14.6 * zr + 14, 18.6 * zr + 14, OR, 4, 8))   # the lock of POST /products
o.append(p("position:absolute;left:96px;top:800px;width:840px;font-size:29px;line-height:1.45;color:" + INK, "1. username과 password만 입력하고 Authorize를 눌러요. client로 시작하는 두 필드는 비워 둬요", fade(1)))
o.append(p("position:absolute;left:984px;top:800px;width:840px;font-size:29px;line-height:1.45;color:" + INK, "2. 자물쇠가 잠기면 Try it out에서 토큰을 함께 보내요. 자물쇠가 없는 주소는 누구나 요청해요", fade(2)))
o.append(why('OAuth2PasswordBearer(tokenUrl="token")에 로그인 주소를 적어 두어서 이 창에서도 로그인돼요.', 3))
W("docs", o, "브라우저에서 localhost:8000/docs를 열면 오른쪽 위에 Authorize 버튼이 있어요. 이 버튼을 누르고 이름과 비밀번호를 입력해요. client_id와 client_secret은 이 강의에서 쓰지 않으니 비워 둬요. 로그인하면 자물쇠가 잠긴 모양으로 바뀌고, 그 뒤로는 Try it out에서 요청에 토큰을 함께 보내요. 로그인이 필요한 주소에는 옆에 자물쇠가 있고, GET /products에는 없어요. 페이지를 새로고침하면 다시 로그인해야 해요. 강의의 완성 코드로 서버를 실행하고 찍은 화면이에요.")
