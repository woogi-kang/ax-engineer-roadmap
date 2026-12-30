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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">상품은 관리자만 고치고<br>주문은 내 것만 봐요</p>']
cov.append(nbox(1430, 400, 340, 280, "쇼핑몰 API", "#5BC48A", "누구예요? 해도 돼요?", 2, fill="#252C3A", subc="#C9D2E3"))
for yy, t_, c_, r_, o_ in ((300, "DELETE /products/4", "#C74B4B", "401", 3), (540, "DELETE + 고객 토큰", "#D08A2E", "403", 4), (780, "DELETE + 관리자 토큰", "#2F9E5B", "204", 5)):
    cov.append(arrow(1190, yy, 1420, 540 + (yy - 540) * 0.35, c_, o_, 5, 20))
    cov.append(dot(1010, yy, t_, c_, fade(o_), 24))
    cov.append(p(f"position:absolute;left:{1250}px;top:{yy - 62 if yy < 700 else yy + 6}px;font-family:{MONO};font-size:34px;font-weight:700;color:{lt(RED) if r_ == '401' else lt(OR) if r_ == '403' else lt(GR)}", r_, fade(o_)))
W("cover", cov, "오늘은 쇼핑몰 API에 로그인을 붙여요. 지금은 주소만 알면 누구나 상품을 지워요. 오늘이 끝나면 토큰 없이 온 요청은 401, 고객의 토큰으로 온 요청은 403, 관리자의 토큰으로 온 요청만 204가 돼요. 주문도 로그인한 고객이 자기 것만 봐요. 12강에서 만든 테스트가 고칠 곳을 알려 줘요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: anyone deletes a product
# =====================================================================================================================
P1 = "1. 누구나 상품을 지워요"
o = [sec("open")] + head(P1, "주소만 알면 누구나 상품을 지우고 값을 바꿔요")
rows = crows("open", "curl -i -X DELETE") + crows("open", "curl -X PUT") + crows("open", "curl localhost:8000/products") + crows("open", "curl localhost:8000/orders")
t1 = T(96, 196, 1728, [r for r in rows if r[1].strip()], 27, "터미널 · 고객", min_fs=24)
o.append(t1.html())
o.append(t1.box(1, 1, "204 No Content", RED))
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "가위가 지워졌어요", lt(RED), 1, 26))
o.append(t1.box(2, t1.find('"price":100'), '"price":100', RED))
o.append(tag(t1.xs(t1.find('"price":100'), t1.lines[t1.find('"price":100')][1]) + 40, t1.y(t1.find('"price":100')), "4,500원이 100원", lt(RED), 2, 26))
i_ = t1.find("/orders")
o.append(tag(t1.xs(i_ + 1, t1.lines[i_ + 1][1]) + 40, t1.y(i_ + 1), "다른 고객의 주문도 보여요", lt(RED), 3, 26))
o.append(caption(t1.top + t1.h + 40, "12강 테스트 14개는 모두 통과해요. 막아야 한다고 적은 테스트가 없으니까요", 4, size=34))
W("open", o, "12강을 마친 서버에 고객이 DELETE를 보냈어요. 204, 가위가 상품에서 사라졌어요. PUT으로 스프링노트를 100원으로 바꾸는 것도 되고, GET /orders로 다른 고객의 주문까지 봐요. 서버는 요청을 보낸 사람이 누구인지 한 번도 묻지 않았어요. 12강에서 만든 테스트 14개는 지금도 모두 통과해요. 테스트는 적어 둔 것만 확인하고, 아무나 지우면 안 된다는 약속은 아직 적지 않았어요. DELETE 응답의 헤더는 줄였어요." + REALN)

o = [sec("who")] + head(P1, "서버가 물어야 할 것은 두 가지예요")
for k, (q, c, name, code_, body_, fn) in enumerate((("누구예요?", CLI, "로그인", "401", "누구인지 몰라요. 로그인하고 다시 보내요", "get_user"), ("이걸 해도 돼요?", OR, "권한", "403", "누구인지는 알지만 허락되지 않은 일이에요", "get_admin"))):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:210px;width:844px;height:470px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px;padding:36px 44px;display:flex;flex-direction:column;gap:20px">'
             + p(f"font-size:30px;font-weight:700;color:{c}", f"{k + 1}. {name}") + p(f"font-size:60px;font-weight:900;color:{INK}", q)
             + p(f"font-family:{MONO};font-size:64px;font-weight:700;color:{RED};margin-top:12px", code_) + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", body_)
             + p(f"font-size:26px;color:{SUB}", "오늘 만들 함수 " + m(fn, c)) + '</div>')
o.append(table(96, 720, 1728, [("요청", 700), ("누가 보내도 돼요?", 1028)], [["GET /products", "누구나. 상품 목록은 로그인 없이 봐요"], ["POST · PUT · DELETE /products", "관리자만"], ["GET · POST /orders", "로그인한 고객. 목록은 자기 것만"]], 27, 68, attrs=STAGGER(3, 100), mono_cols=(0,), colors={(1, 1): OR, (2, 1): CLI}))
W("who", o, "로그인과 권한은 다른 질문이에요. 로그인은 누구인지, 권한은 이걸 해도 되는지를 물어요. 누구인지 모르면 401, 누구인지 알지만 안 되면 403이에요. Next.js 20강을 들었다면 거기서 나눈 두 문과 같아요. 건너뛰었어도 괜찮아요. 오늘 하나씩 다시 만들어요. 아래 표가 오늘 정한 약속이에요. 상품 목록은 누구나 보고, 상품을 고치는 세 요청은 관리자만, 주문은 로그인한 고객만 보내요.")

o = [sec("flow")] + head(P1, "비밀번호는 로그인할 때 한 번, 그다음은 토큰을 보내요")
cx = [260, 960, 1660]
for x, nm, c_, sb in ((cx[0], "curl", CLI, "고객"), (cx[1], "FastAPI", SRV, "auth.py"), (cx[2], "users 표", DB, "shop_demo")):
    o.append(nbox(x - 165, 196, 330, 110, nm, c_, sb, None, fs=32))
    o.append(f'<div style="position:absolute;left:{x - 2}px;top:306px;width:4px;height:620px;background:{LINE}"></div>')
SEQ = [(0, 1, "POST /token  이름과 비밀번호", REQ, 1, False), (1, 2, "이름으로 해시 찾기", DB, 1, False), (1, 0, "토큰 (30분짜리)", TOK, 2, True),
       (0, 1, "GET /orders  +  토큰", REQ, 3, False), (1, 2, "토큰의 번호로 고객 찾기", DB, 3, False), (1, 0, "내 주문만", RESP, 4, True)]
for k, (a_, b_, t_, c_, od, ds) in enumerate(SEQ):
    yy = 380 + k * 92 + (30 if k > 2 else 0)
    s_ = 1 if b_ > a_ else -1
    o.append(arrow(cx[a_] + 10 * s_, yy, cx[b_] - 12 * s_, yy, c_, od, 5, 18, dash=ds))
    o.append(label((cx[a_] + cx[b_]) / 2, yy - 28, t_, c_, od, 26, mono=False))
o.append(caption(960, "토큰은 놀이공원 팔찌처럼 써요. 표를 산 뒤에는 팔찌만 보여 줘요", 5, SUB, 30))
W("flow", o, "로그인은 두 단계예요. 먼저 POST /token에 이름과 비밀번호를 보내요. 서버는 users 표에서 그 이름의 해시를 찾아 비교하고, 맞으면 30분짜리 토큰을 줘요. 그다음 요청부터는 비밀번호 대신 토큰을 붙여 보내요. 서버는 토큰에 적힌 고객 번호로 누구인지 알아내요. 놀이공원에서 표를 한 번 산 뒤 팔찌만 보여 주는 것과 비슷해요. 팔찌를 주운 사람도 들어갈 수 있다는 점까지 닮았어요. 이 이야기는 8파트에서 다시 해요. 설명용 그림이에요.")

# =====================================================================================================================
# Part 2: users table and passwords
# =====================================================================================================================
P2 = "2. 비밀번호를 해시로 저장하기"
o = [sec("tables")] + head(P2, "users 표가 생기고, 주문에 user_id가 붙어요")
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
for k, (t_, tx, c_) in enumerate((("name UNIQUE", "같은 이름으로 두 번 가입하지 못해요", DB), ("password_hash", "비밀번호가 아니라 해시를 넣는 칸이에요", MAG), ("is_admin", "관리자 표시예요. 처음에는 모두 false예요", OR), ("user_id", "누구의 주문인지 적어요. 비워 둘 수 없어요", CLI))):
    yy = 206 + k * 138
    od = (1, 1, 2, 3)[k]
    o.append(p(f"position:absolute;left:{x_}px;top:{yy}px;width:584px;font-family:{MONO};font-size:30px;font-weight:700;color:{c_}", t_, fade(od)))
    o.append(p(f"position:absolute;left:{x_}px;top:{yy + 46}px;width:584px;font-size:27px;line-height:1.4;color:{INK};word-break:keep-all", tx, fade(od)))
o.append(note_box(96, 880, 1728, b("이 파일을 넣으면 앞에서 만든 상품과 주문이 지워져요. ", RED) + "맨 위 DROP TABLE 세 줄이 표를 지우고 새로 만들어요. 예전 주문에는 누구 것인지가 없어서, 연습에서는 처음부터 다시 시작해요.", RED, 4, 30))
W("tables", o, "새 shop.sql에는 표가 하나 늘었어요. users 표의 name은 UNIQUE라서 같은 이름이 둘 생기지 않아요. password_hash에는 비밀번호가 아니라 해시를 넣어요. is_admin은 관리자인지 적는 칸이고 처음 값은 false예요. orders에는 user_id가 붙었어요. NOT NULL이라 주인 없는 주문은 들어가지 않아요. 이 파일을 넣으면 앞 강의에서 만든 상품과 주문은 지워져요. 실제 서비스에서는 표를 지우지 않고 ALTER TABLE로 열을 더하고, 예전 주문의 주인을 어떻게 할지 먼저 정해요.")

o = [sec("load")] + head(P2, "표는 두 데이터베이스에 넣고, 패키지 두 개를 더해요")
L_ = SC["load"]
lo = kinds(clean(L_[1]["out"]))
rows = [("cmd", "cd ~/shop-api"), ("cmd", L_[0]["cmd"]), ("cmd", L_[1]["cmd"]), ("dim", f"(위 {len(lo) - 4}줄은 줄였어요)")] + lo[-4:] + [("cmd", L_[2]["cmd"]), ("dim", "(위와 같은 화면이에요)")]
t1 = T(96, 196, 1728, rows, 25, "터미널 · shop-api")
o.append(t1.html())
o.append(t1.under(1, t1.find("-d shop_demo"), "shop_demo", DB))
o.append(t1.under(1, t1.find("-d shop_test"), "shop_test", OR))
o.append(tag(t1.xs(t1.find("-d shop_test"), t1.lines[t1.find("-d shop_test")][1]) + 30, t1.y(t1.find("-d shop_test")), "테스트가 쓰는 DB에도 넣어요", lt(OR), 1, 25))
u_ = SC["uv_add"][0]
ul = [l for l in clean(u_["out"]).split("\n") if l.strip()]
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", u_["cmd"])] + [("ok" if l.startswith(" +") else "dim", l) for l in ul if "cffi" not in l and "pycparser" not in l], 24, "터미널 · shop-api", fade(2))
o.append(t2.html())
o.append(t2.box(3, t2.find("pwdlib=="), l_ := t2.lines[t2.find("pwdlib==")][1].strip(), MAG))
o.append(tag(t2.xs(t2.find("pwdlib=="), t2.lines[t2.find("pwdlib==")][1]) + 40, t2.y(t2.find("pwdlib==")), "비밀번호 해시", lt(MAG), 3, 25))
o.append(t2.box(3, t2.find("pyjwt=="), t2.lines[t2.find("pyjwt==")][1].strip(), TOK))
o.append(tag(t2.xs(t2.find("pyjwt=="), t2.lines[t2.find("pyjwt==")][1]) + 40, t2.y(t2.find("pyjwt==")), "토큰 만들고 확인하기", lt(TOK), 3, 25))
W("load", o, "새 shop.sql은 두 데이터베이스에 모두 넣어요. shop_demo는 서버가, shop_test는 12강의 테스트가 써요. 하나를 빼먹으면 서버는 되는데 테스트만 실패해요. 패키지는 두 개를 더해요. pwdlib은 비밀번호를 해시로 바꾸고 비교해요. 대괄호의 argon2는 해시 방식 이름이고, 대괄호 때문에 큰따옴표로 감싸요. pyjwt는 토큰을 만들고 확인해요. FastAPI 공식 문서가 쓰는 조합이에요. 받기는 같은 파일을 연습용 서버에 올려 실제로 받았어요." + PSQLN)

o = [sec("plain")] + head(P2, "비밀번호를 그대로 저장하면, 표를 본 사람이 모두 알게 돼요")
k_ = next(i for i, l in enumerate(AUTH) if "return conn.execute(sql, (body.name, password_hash.hash" in l)
ed = PYED(96, 196, 1728, AUTH, k_ + 1, k_ + 1, 30, lines=[AUTH[k_].replace("password_hash.hash(body.password)", "body.password")])
o.append(ed.html())
o.append(ed.boxw(1, 0, "body.password", RED))
r_ = SC["plain"]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", r_[0]["cmd"].replace("-i ", "", 1)), ("out", clean(r_[0]["out"]).split("\n")[-1]), ("cmd", r_[1]["cmd"].replace("-i ", "", 1)), ("out", clean(r_[1]["out"]).split("\n")[-1])], 24, "터미널 · 고객", fade(2))
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 28, 1728, [("cmd", r_[2]["cmd"])] + kinds(clean(r_[2]["out"])), 27, "터미널 · shop-api", fade(3))
o.append(t2.html())
o.append(t2.mark(4, t2.find("shop-pass-1"), "shop-pass-1", RED))
o.append(t2.mark(4, t2.find("shop-pass-1", 1), "shop-pass-1", RED))
o.append(tag(t2.xs(t2.find("shop-pass-1"), t2.lines[t2.find("shop-pass-1")][1]) + 50, t2.y(t2.find("shop-pass-1")) + 20, "둘이 같은 비밀번호라는 것까지 보여요", lt(RED), 4, 27))
o.append(caption(t2.top + t2.h + 28, "같은 비밀번호를 메일이나 은행에도 썼다면 거기까지 열려요", 5, size=32))
W("plain", o, "아는 대로 하면 가입할 때 받은 비밀번호를 그대로 INSERT해요. 두 고객이 가입했고 응답에는 비밀번호가 없어요. 그런데 psql로 표를 열면 글자 그대로 보여요. 데이터베이스를 볼 수 있는 동료, 새어 나간 백업 파일을 주운 사람도 똑같이 봐요. 사람들은 비밀번호를 여러 곳에 같이 쓰기 때문에 피해가 우리 문구에서 끝나지 않아요. 이 장면은 보여 주려고 한 줄을 바꿔 돌린 거예요. 따라 치지 않아요." + REALN + PSQLN)

o = [sec("hash")] + head(P2, "해시는 되돌릴 수 없어서, 비교만 해요")
tl = CODE["try_hash"].rstrip("\n").split("\n")
ed = PYED(96, 180, 1728, tl, 1, len(tl), 23, fname="try_hash.py")
o.append(ed.html())
hl_ = clean(SC["hash"][0]["out"]).split("\n")
hl_ = [l for l in hl_ if l.strip()]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", SC["hash"][0]["cmd"])] + [("out", l) for l in hl_], 25, "터미널 · shop-api", fade(1))
o.append(t1.html())
o.append(ed.lsp(1, 3, 4, MAG))
o.append(tag(t1.xs(3, "False") + 40, t1.y(3), "같은 비밀번호인데 두 해시가 달라요", lt(MAG), 2, 26))
o.append(ed.lsp(3, 8, 1, SRV))
o.append(tag(t1.xs(4, "True") + 40, t1.y(4), "맞는 비밀번호", lt(SRV), 3, 26))
o.append(ed.lsp(4, 9, 1, RED))
o.append(tag(t1.xs(5, "False") + 40, t1.y(5), "틀린 비밀번호", lt(RED), 4, 26))
o.append(lspot_off(5))
o.append(why("해시에서 비밀번호를 꺼내는 함수는 없어요. 로그인할 때 받은 값을 다시 계산해 비교해요.", 5))
W("hash", o, "해시는 비밀번호를 되돌릴 수 없는 글자로 바꾼 값이에요. PasswordHash.recommended()는 pwdlib이 권하는 설정을 골라 줘요. 같은 비밀번호로 두 번 만들었는데 글자가 달라요. 만들 때마다 무작위 소금이 섞이기 때문이에요. 그래서 ==로는 비교할 수 없고 verify를 써요. verify는 저장한 해시에서 소금을 꺼내 받은 비밀번호로 다시 계산해 봐요. 맞으면 True, 틀리면 False예요. 해시 글자는 실행할 때마다 달라요. try_hash.py는 보고 나서 지워요.")

o = [sec("anatomy")] + head(P2, "해시 한 줄에는 방식, 비용, 소금, 결과가 들어 있어요")
hs = hl_[0]
pt = hs.split("$")[1:]
cols_ = [CLI, GRAY, OR, SRV, MAG]
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:120px;border-radius:16px;background:{TERM_BG};display:flex;align-items:center;justify-content:center">'
         + p(f"font-family:{MONO};font-size:28px;white-space:nowrap;color:#8B949E", "".join('$' + f'<span style="color:{lt(c)};font-weight:700">{e(t)}</span>' for t, c in zip(pt, cols_))) + '</div>')
DESC = [(pt[0], "해시 방식 이름이에요. 비밀번호용이라 일부러 느려요", CLI), (pt[2], "메모리 64MiB, 3번 반복, 4갈래. 한 번 맞혀 볼 때마다 이만큼 써요", OR),
        (pt[3], "소금. 사람마다 다른 무작위 글자라 같은 비밀번호도 해시가 달라요", SRV), (pt[4][:22] + "…", "비밀번호와 소금을 함께 계산한 결과예요", MAG)]
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:96px;top:370px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:560px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(t)) + p(f"flex:1;font-size:32px;color:{INK};word-break:keep-all", e(d)) + '</div>' for t, d, c in DESC) + '</div>')
o.append(caption(880, "sha256은 빨라서 흔한 비밀번호를 잔뜩 넣어 보기 쉬워요. 그래서 비밀번호에는 쓰지 않아요", 2, SUB, 32))
W("anatomy", o, "해시 한 줄을 달러 기호로 나누면 다섯 칸이에요. 맨 앞은 방식 이름 argon2id, v=19는 규격 버전이에요. 다음 칸은 비용이에요. 메모리 65536KiB, 그러니까 64MiB를 쓰고 3번 반복해요. OWASP가 적은 최소값은 메모리 19MiB와 2번 반복이라, 기본 설정이 그보다 무거워요. 다음은 소금, 마지막이 결과예요. 소금은 숨기지 않아도 돼요. 사람마다 달라서 미리 계산한 표를 한꺼번에 쓰지 못하게 하는 역할이에요. sha256 같은 빠른 해시는 파일 확인에는 좋지만 비밀번호에는 약해요. 기준은 OWASP Password Storage Cheat Sheet이고 2026년 12월 23일에 확인했어요.")

o = [sec("signup")] + head(P2, "POST /users는 해시만 저장하고, 응답에도 비밀번호를 넣지 않아요")
a_, b_ = fn_range(AUTH, "def create_user")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 25)
o.append(ed.html())
i_ = ed.find("password_hash.hash")
o.append(ed.under(1, i_, "password_hash.hash(body.password)", MAG))
o.append(ed.boxw(2, 1, "-> User", RESP))
o.append(tag(ed.end(1) + 40, ed.cy(1), "User 모델에는 id, name, isAdmin만 있어요", lt(RESP), 2, 24))
i_ = ed.find("except UniqueViolation")
o.append(ed.tint(3, i_, 2, RED, 0.22))
o.append(tag(ed.end(i_) + 40, ed.cy(i_), "이름이 겹치면 500 대신 400", lt(RED), 3, 24))
c_, o_, _ = cmdout("signup", "curl -i -X POST localhost:8000/users")
c4, o4, _ = cmdout("signup", "curl -i -X POST localhost:8000/users", 2)
pr = row_of("signup", "docker exec")
rows = [("cmd", c_), ("ok", o_.split("\n")[0]), ("out", o_.split("\n")[-1]), ("cmd", c4), ("err", o4.split("\n")[0]), ("out", o4.split("\n")[-1])]
t1 = T(96, ed.top + ed.h + 22, 1728, rows, 22, "터미널 · 고객", fade(4))
o.append(t1.html())
o.append(p(f"position:absolute;left:96px;top:{t1.top + t1.h + 22:.0f}px;width:1728px;font-size:27px;font-weight:700;color:{SUB}", "psql로 users를 열면 이제 password_hash 칸이 모두 " + m("$argon2id$…", MAG) + "로 시작해요", fade(5)))
W("signup", o, "가입 함수예요. INSERT에 들어가는 값은 password_hash.hash가 만든 해시뿐이에요. 응답 모델 User에는 비밀번호 칸이 없어서, 실수로 돌려주려고 해도 빠져요. 같은 이름으로 가입하면 데이터베이스가 UniqueViolation을 내요. 8강에서 외래 키 오류를 잡은 것처럼 except로 받아 400을 보내요. 먼저 SELECT로 있는지 보고 넣으면 두 사람이 동시에 가입할 때 틈이 생겨요. UNIQUE에 맡기면 틈이 없어요. 비밀번호가 8자보다 짧거나 128자보다 길면 5강에서 본 422예요. 긴 값도 해시하느라 서버가 일을 해서 상한을 둬요. 이때 응답의 input에 보낸 비밀번호가 그대로 들어 있으니, 422 응답을 기록에 남기지 않아요. 헤더는 줄였어요." + REALN)

# =====================================================================================================================
# Part 3: login gives a token
# =====================================================================================================================
P3 = "3. 로그인하면 토큰 주기"
o = [sec("secret")] + head(P3, "토큰에 서명할 비밀 키를 만들어 .env에 넣어요")
sk = clean(SC["secret"][0]["out"]).strip()
t1 = T(96, 184, 1728, [("cmd", SC["secret"][0]["cmd"]), ("out", sk)], 27, "터미널 · shop-api")
o.append(t1.html())
o.append(tag(t1.xs(1, sk) + 30, t1.y(1), "이 키는 쓰지 마세요", lt(RED), 1, 26))
ed = PYED(96, t1.top + t1.h + 28, 1728, [], 1, 3, 27, fname=".env", lang="ENV",
          lines=['DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"', "SECRET_KEY=" + sk, "ALLOW_ORIGIN=http://localhost:5173"])
o.append(ed.html())
o.append(ed.boxw(2, 1, "SECRET_KEY", TOK))
ST = F["s191/settings.py"]
i_ = next(k for k, l in enumerate(ST) if l.startswith("class Settings"))
e2 = PYED(96, ed.top + ed.h + 28, 1728, ST, i_ + 1, i_ + 6, 27, fname="settings.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.under(3, e2.find("secret_key"), "secret_key: str = Field(min_length=32)", TOK))
o.append(tag(e2.end(e2.find("secret_key")) + 30, e2.cy(e2.find("secret_key")), "없거나 32자보다 짧으면 서버가 안 켜져요", lt(TOK), 3, 24))
o.append(why("키를 아는 사람은 누구의 토큰이든 만들어요. 코드나 Git에 적지 않고 .env에만 둬요.", 4))
W("secret", o, "토큰에는 서명을 붙여요. 서명은 서버만 아는 비밀 키로 계산해요. 키는 사람이 지어내지 않고 openssl rand -hex 32로 만들어요. 32바이트, 256비트짜리 무작위 값이 64글자로 나와요. HS256 서명에 맞는 길이예요. 화면의 키는 수업용으로 한 번 만들고 버린 거예요. 여러분 컴퓨터에서 직접 만든 값을 넣으세요. 11강에서 만든 .env에 한 줄을 더하고 settings.py에도 칸을 만들어요. .env.example에는 이름만 적어요. min_length=32는 글자 수만 봐요. cafe1234를 네 번 적어도 통과하니, 꼭 명령으로 만든 값을 써요. Windows는 Git Bash에 openssl이 들어 있어요. Windows에서는 직접 실행해 보지 못했어요.")

o = [sec("make_token")] + head(P3, "토큰에는 고객 번호와 끝나는 시각만 넣어요")
a_, b_ = fn_range(AUTH, "def make_token")
ed = PYED(96, 196, 1728, AUTH, a_, b_, 32)
o.append(ed.html())
o.append(ed.lsp(1, 1, 1, OR))
o.append(ed.lsp(2, 2, 1, CLI))
o.append(ed.lsp(3, 3, 1, TOK))
o.append(lspot_off(4))
NT = [("end", "지금 시각에 30분을 더해요. timezone.utc는 세계 기준 시각이라 서버가 어느 나라에 있어도 같아요", OR),
      ("sub", "누구의 토큰인지 적는 칸이에요. 고객 번호를 글자로 바꿔 넣어요", CLI),
      ("exp", "끝나는 시각이에요. pyjwt가 확인할 때 이 칸을 보고 지났으면 막아요", OR),
      ("HS256", "비밀 키로 계산하는 서명 방식이에요", TOK)]
o.append(f'<div style="position:absolute;left:96px;top:{ed.top + ed.h + 40}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div{rise((1, 2, 2, 3)[k])} style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">' + p(f"width:230px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", t) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", d) + '</div>' for k, (t, d, c) in enumerate(NT)) + '</div>')
o.append(why("관리자인지는 토큰에 넣지 않아요. 요청마다 표에서 읽어야 권한을 거둔 순간 막혀요.", 5))
W("make_token", o, "토큰을 만드는 함수는 세 줄이에요. 첫 줄은 끝나는 시각이에요. datetime.now에 timedelta 30분을 더해요. 둘째 줄은 담을 내용이에요. sub는 subject, 누구의 토큰인지 적는 약속된 이름이고 글자여야 해서 str로 바꿔요. exp는 expiration, 끝나는 시각이에요. 셋째 줄이 비밀 키로 서명해서 긴 글자 하나로 만들어요. 이름이나 관리자 표시는 넣지 않았어요. 토큰에 적어 두면 표에서 권한을 거둬도 토큰이 끝날 때까지 남기 때문이에요.")

o = [sec("jwt")] + head(P3, "JWT의 가운데 칸은 키 없이도 누구나 읽어요")
fk = FACT["token"]
hh, pp, ss = fk["token"].split(".")
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:140px;border-radius:16px;background:{TERM_BG};display:flex;align-items:center;justify-content:center">'
         + p(f"width:1660px;font-family:{MONO};font-size:27px;line-height:1.6;word-break:break-all;text-align:center;font-weight:700;color:#8B949E", f'<span style="color:{lt(GRAY)}">{hh}</span>.<span style="color:{lt(CLI)}">{pp}</span>.<span style="color:{lt(TOK)}">{ss}</span>') + '</div>')
for k, (t_, bd, d_, c_) in enumerate((("머리", json.dumps(fk["header"]), "서명 방식", GRAY), ("내용", json.dumps(fk["payload"]), "고객 번호와 끝나는 시각", CLI), ("서명", ss[:20] + "…", "앞의 두 칸을 비밀 키로 계산한 값", TOK))):
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:{96 + k * 584}px;top:366px;width:560px;height:190px;box-sizing:border-box;border-top:6px solid {c_};background:#FFFFFF;border-radius:0 0 14px 14px;padding:22px 26px;display:flex;flex-direction:column;gap:12px">'
             + p(f"font-size:28px;font-weight:900;color:{c_}", t_) + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{INK};white-space:nowrap", e(bd)) + p(f"font-size:25px;color:{SUB}", d_) + '</div>')
tl = CODE["try_token"].rstrip("\n").split("\n")
ed = PYED(96, 590, 1728, [], 1, 4, 25, fname="try_token.py", lines=[tl[0], tl[1], 'token = "' + hh[:12] + "…" + ss[-6:] + '"', tl[3]], attrs=fade(2))
o.append(ed.html())
pk_ = [l for l in clean(SC["peek"][0]["out"]).split("\n") if l.strip()][-1]
t1 = T(96, ed.top + ed.h + 20, 1728, [("cmd", SC["peek"][0]["cmd"]), ("out", pk_)], 25, "터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(tag(t1.xs(1, pk_) + 40, t1.y(1), "비밀 키 없이 읽었어요. 비밀번호나 전화번호는 넣지 않아요", lt(RED), 3, 25))
W("jwt", o, "이런 모양의 토큰을 JWT라고 불러요. 점 두 개로 나뉜 세 칸이에요. 머리는 서명 방식, 내용은 고객 번호와 끝나는 시각, 마지막이 서명이에요. 앞의 두 칸은 암호가 아니라 글자를 다른 모양으로 옮겨 적은 거예요. 그래서 비밀 키 없이도 읽혀요. 아래 코드는 서명을 확인하지 않고 내용만 꺼냈어요. 눈으로 볼 때만 쓰고, 서버에서는 verify_signature를 끄지 않아요. 서명은 고친 것을 알아챌 뿐 내용을 가리지 않아요. try_token.py의 토큰 글자는 길어서 가운데를 줄여 보였어요. exp의 숫자는 1970년부터 센 초예요.")

o = [sec("login")] + head(P3, "POST /token은 해시를 비교하고 토큰을 돌려줘요")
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
t1 = T(96, ed.top + ed.h + 24, 1728, [("cmd", c_), ("ok", o_.split("\n")[0]), ("out", o_.split("\n")[-1])], 23, "터미널 · 고객", fade(5))
o.append(t1.html())
W("login", o, "로그인 함수예요. OAuth2PasswordRequestForm은 username과 password라는 이름으로 온 폼을 읽어 줘요. OAuth2라는 규격이 정한 이름이에요. 이름으로 고객을 찾고, 저장한 해시와 받은 비밀번호를 verify로 비교해요. 다르면 401이에요. WWW-Authenticate 헤더는 토큰으로 로그인하라고 알려 주는 표시예요. 맞으면 make_token이 만든 토큰을 access_token이라는 이름으로 돌려줘요. token_type은 bearer, 이 토큰을 가진 사람을 믿겠다는 뜻이에요. curl의 -d를 두 번 쓰면 폼 두 칸이 돼요. 헤더는 줄였어요." + REALN)

md, mp = FACT["ms_dummy"], FACT["ms_plain"]
o = [sec("same")] + head(P3, "이름이 틀려도, 비밀번호가 틀려도 같은 답을 보내요")
r1, r2 = cmdout("login", "curl -i -X POST localhost:8000/token", 1), cmdout("login", "curl -i -X POST localhost:8000/token", 2)
rows = [("cmd", r1[0]), ("err", r1[1].split("\n")[0]), ("out", r1[1].split("\n")[-1]), ("cmd", r2[0]), ("err", r2[1].split("\n")[0]), ("out", r2[1].split("\n")[-1])]
t1 = T(96, 196, 1728, rows, 25, "터미널 · 고객")
o.append(t1.html())
o.append(t1.under(1, 0, "shop-pass-2", RED))
o.append(t1.under(1, 3, "nobody", RED))
o.append(tag(t1.xs(5, t1.lines[5][1]) + 40, t1.y(5), "어느 쪽이 틀렸는지 알려 주지 않아요", lt(OR), 1, 26))
yb = t1.top + t1.h + 40
o.append(p(f"position:absolute;left:96px;top:{yb}px;width:1728px;font-size:30px;font-weight:900;color:{INK}", "답이 오는 시간 (15번 보낸 중간값)", fade(2)))
sc_ = 900 / max(md["known"], mp["known"], md["unknown"])
for k, (nm, d_, od) in enumerate((("없는 이름이면 바로 돌려보낼 때", mp, 2), ("DUMMY_HASH와 비교할 때", md, 3))):
    y_ = yb + 64 + k * 160
    o.append(p(f"position:absolute;left:96px;top:{y_ + 26}px;width:460px;font-size:28px;font-weight:700;color:{INK};word-break:keep-all", nm, fade(od)))
    for j, (lb, key, c_) in enumerate((("있는 이름", "known", GRAY), ("없는 이름", "unknown", RED if k == 0 else SRV))):
        o.append(p(f"position:absolute;left:580px;top:{y_ + j * 56}px;width:140px;font-size:25px;color:{SUB}", lb, fade(od)))
        o.append(f'<div{WIPE(od)} style="position:absolute;left:720px;top:{y_ + j * 56}px;width:{d_[key] * sc_:.0f}px;height:38px;border-radius:6px;background:{c_}"></div>')
        o.append(p(f"position:absolute;left:{736 + d_[key] * sc_:.0f}px;top:{y_ + j * 56}px;font-family:{MONO};font-size:26px;font-weight:700;color:{c_}", f"{d_[key]:.0f}ms", fade(od)))
o.append(why("시간이 다르면 어떤 이름이 가입했는지 알아낼 수 있어요. 없는 이름에도 해시를 한 번 비교해요.", 4))
W("same", o, f"이름이 틀렸다고 알려 주면, 이름을 바꿔 가며 보내서 가입한 사람을 찾을 수 있어요. 그래서 두 경우의 상태 코드와 문구가 똑같아요. 시간도 단서예요. 이름이 없을 때 해시 계산을 건너뛰면 답이 눈에 띄게 빨리 와요. 재 보니 있는 이름은 {mp['known']:.0f}밀리초, 없는 이름은 {mp['unknown']:.0f}밀리초였어요. auth.py는 서버가 켜질 때 DUMMY_HASH를 하나 만들어 두고, 없는 이름이면 그 해시와 비교해요. 그러면 {md['known']:.0f}밀리초와 {md['unknown']:.0f}밀리초로 비슷해져요. 숫자는 컴퓨터마다 달라요. 다만 가입 주소는 이미 있는 이름이라고 알려 줘요. 이름을 완전히 숨기려면 가입도 바꿔야 해요. 8파트 표에 적어 뒀어요." + REALN)

o = [sec("form")] + head(P3, "로그인 요청만 폼으로 보내요")
r3 = cmdout("login", "curl -i -X POST localhost:8000/token", 3)
t1 = T(96, 196, 1728, [("cmd", r3[0]), ("err", r3[1].split("\n")[0]), ("out", r3[1].split("\n")[-1])], 27, "터미널 · 고객", min_fs=23)
o.append(t1.html())
o.append(t1.box(1, t1.find("422 Unp"), "422 Unprocessable Content", RED))
o.append(t1.under(1, 0, "-H \"Content-Type: application/json\"", RED))
yy = t1.top + t1.h + 44
o.append(table(96, yy, 1728, [("", 360), ("POST /users", 684), ("POST /token", 684)],
               [["본문 모양", '{"name": "haneul", …}', "username=haneul&amp;password=…"], ["Content-Type", "application/json", "application/x-www-form-urlencoded"], ["이름 칸", "name", "username"], ["curl", "-H … -d '{…}'", '-d "username=…" -d "password=…"']],
               27, 84, attrs=STAGGER(2, 100), mono_cols=(1, 2), colors={(0, 2): REQ, (1, 2): REQ, (2, 2): REQ, (3, 2): REQ}))
o.append(why("OAuth2 규격이 폼과 username이라는 이름을 정했어요. 규격대로 만들면 /docs의 로그인 창이 그대로 돼요.", 3))
W("form", o, "가입하던 습관대로 JSON을 보내면 422예요. username과 password가 없다는 오류가 와요. 보냈는데 없다고 하는 까닭은, 이 주소가 JSON이 아니라 폼을 읽기 때문이에요. 폼은 HTML의 form이 보내던 이름=값 모양이에요. curl은 -H 없이 -d만 쓰면 폼으로 보내요. 칸 이름도 username이에요. 규격이 정한 모양이라 우리가 바꾸지 않아요. 헤더는 줄였어요." + REALN)

# =====================================================================================================================
# Part 4: who is this
# =====================================================================================================================
P4 = "4. 토큰으로 고객 찾기"
o = [sec("get_user")] + head(P4, "get_user는 서명을 확인하고, 표에서 고객을 찾아요")
a_, b_ = fn_range(AUTH, "def get_user")
ed = PYED(96, 190, 1728, AUTH, a_, b_, 24)
o.append(ed.html())
NT = [(0, 1, TOK, "get_token이 Authorization 헤더에서 Bearer 뒤의 글자만 꺼내 줘요"), (1, 6, RED, "서명이 다르거나, 기한이 없거나 지났으면 pyjwt가 오류를 내요. 그러면 401이에요"),
      (7, 2, DB, "토큰에 적힌 번호로 users 표에서 고객을 읽어요"), (9, 2, RED, "그사이 탈퇴한 고객이면 토큰이 맞아도 401이에요")]
for k, (l_, n_, c_, t_) in enumerate(NT):
    o.append(ed.lsp(k + 1, l_, n_, c_))
    o.append(f'<div{rise(k + 1)}{DIM("gu")} style="position:absolute;left:96px;top:{ed.top + ed.h + 14 + k * 58}px;width:1728px;height:54px;display:flex;flex-direction:row;align-items:center;gap:22px">'
             + p(f"width:46px;height:46px;flex:none;border-radius:50%;background:{c_};color:#FFFFFF;font-size:25px;font-weight:900;line-height:46px;text-align:center", str(k + 1)) + p(f"font-size:28px;color:{INK}", t_) + '</div>')
o.append(lspot_off(5))
o.append(why('algorithms=["HS256"]은 토큰이 적어 온 방식 대신 우리가 정한 방식만 믿겠다는 뜻이에요.', 5))
W("get_user", o, "토큰을 받아 고객을 돌려주는 함수예요. 첫 줄의 get_token은 OAuth2PasswordBearer로 만든 의존성이에요. Authorization 헤더에서 Bearer 뒤의 글자를 꺼내고, 헤더가 없으면 바로 401을 보내요. jwt.decode는 비밀 키로 서명을 다시 계산해 맞춰 보고 기한도 확인해요. 어느 쪽이든 어긋나면 InvalidTokenError라서 한 번에 잡아요. algorithms를 우리가 적는 까닭은, 토큰의 머리 칸을 고객이 고칠 수 있기 때문이에요. options의 require는 exp와 sub가 꼭 있어야 한다는 뜻이에요. 이 칸이 없으면 exp를 빠뜨린 토큰이 끝나지 않고 계속 통해요. 우리 키로 exp 없이 만든 토큰을 보내 보니 401이었어요. 그다음 표에서 고객을 읽어요. 토큰만 믿지 않고 매번 표를 보기 때문에, 탈퇴한 고객은 바로 막혀요.")

o = [sec("chain")] + head(P4, "의존성이 다른 의존성을 불러요")
o.append(nbox(96, 300, 330, 150, "요청", REQ, "Authorization: Bearer …", None, fs=32))
BX = [(520, "get_token", TOK, "글자 꺼내기", "헤더 없음 401"), (860, "get_user", CLI, "고객 찾기", "토큰 틀림 401"), (1200, "get_admin", OR, "관리자인지", "고객 403"), (1540, "경로 함수", SRV, "delete_product", "")]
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
o.append(caption(ed.top + ed.h + 24, "앞에서 막히면 뒤는 돌지 않아요. 경로 함수는 통과한 요청만 받아요", 5, size=30))
W("chain", o, "8강에서 conn=Depends(get_conn)이 연결을 빌려줬어요. 의존성 함수도 자기 칸에 Depends를 쓸 수 있어요. get_admin은 get_user를, get_user는 get_token과 get_conn을 불러요. FastAPI가 맨 안쪽부터 차례로 돌려요. 어느 하나가 HTTPException을 내면 거기서 끝나고 경로 함수는 시작하지 않아요. 그래서 확인하는 코드를 경로 함수마다 다시 쓰지 않아도 돼요. 코드 줄은 auth.py에서 세 줄만 모아 보였고 줄 번호는 실제와 달라요. 설명용 그림이에요.")

o = [sec("tries")] + head(P4, "고친 토큰과 기한이 지난 토큰은 401이에요")
me = SC["me"]
def last(r): return [l for l in clean(r["out"]).split("\n") if l.strip()][-1]
def first(r): return clean(r["out"]).split("\n")[0]
rows, at_ = [], []
for r in me[:4]:
    at_.append(len(rows))
    rows += [("cmd", r["cmd"]), ("ok" if " 200 " in first(r) else "err", first(r)), ("out", last(r))]
t1 = T(96, 196, 1100, rows, 24, "터미널 · 고객")
o.append(t1.html())
RT = [("토큰 없이", "get_token이 막았어요", RED), ("받은 토큰", "1번 고객 haneul이에요", SRV),
      ("가운데 칸의 sub를 1에서 2로", "서명은 그대로라 다시 계산한 값과 달라요", RED), ("exp가 1분 전", "서명은 맞지만 기한이 지났어요", RED)]
for k, (h_, d_, c_) in enumerate(RT):
    yy = t1.ly(at_[k])
    o.append(note_box(1236, yy, 588, b(h_, c_) + "<br>" + f'<span style="font-size:26px">{e(d_)}</span>', c_, k + 1, 29))
o.append(caption(t1.top + t1.h + 36, "토큰을 쓰는 법은 " + m('-H "Authorization: Bearer 토큰"', TOK) + " 한 줄이에요", 5, size=32))
W("tries", o, "GET /users/me는 get_user가 찾은 고객을 그대로 돌려줘요. 네 가지로 보내 봤어요. 토큰이 없으면 Not authenticated예요. 이 문구는 FastAPI가 정한 거예요. 받은 토큰을 붙이면 haneul이 와요. 세 번째는 토큰의 가운데 칸을 고쳐 2번 고객인 척했어요. 내용이 바뀌면 서명도 달라져야 하는데 비밀 키가 없어서 새로 계산하지 못해요. 그래서 401이에요. 네 번째는 기한이 1분 지난 토큰이에요. 30분을 기다리는 대신 수업용 키로 지난 시각을 넣어 만들었어요. $TOKEN은 터미널에 넣어 둔 변수예요. TOKEN=받은토큰 하고 한 번 적어 두면 돼요. 헤더는 줄였어요." + REALN)

OUTD = os.path.join(HERE, "out")
o = [sec("docs")] + head(P4, "/docs의 Authorize 버튼으로도 로그인해요")
for k, (fn_, x_) in enumerate((("authorize.png", 96), ("logged.png", 984))):
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x_}px;top:196px;width:840px;height:581px;border-radius:14px;overflow:hidden;border:2px solid {LINE};background:#FFFFFF">'
             f'<img src="{img_uri(os.path.join(OUTD, fn_))}" style="{"position:absolute;left:-105px;top:-71px;width:1045px;height:721px" if k == 0 else "width:836px;height:577px"};display:block"></div>')
zx = 836 / 1100
o.append(outline(1, 88 + (266 * zx - 84) * 1.25, 196 + (342 * zx - 57) * 1.25, 230 * zx * 1.25 + 16, 100 * zx * 1.25 + 10, OR, 5, 10))
o.append(outline(2, 984 + 920 * zx, 196 + 197 * zx, 152 * zx, 34 * zx, SRV, 5, 10))
o.append(outline(2, 984 + 1008 * zx, 196 + 618 * zx, 30 * zx, 32 * zx, OR, 5, 10))
o.append(p("position:absolute;left:96px;top:800px;width:840px;font-size:29px;line-height:1.45;color:" + INK, "1. username과 password만 채우고 Authorize를 눌러요. client 칸 두 개는 비워 둬요", fade(1)))
o.append(p("position:absolute;left:984px;top:800px;width:840px;font-size:29px;line-height:1.45;color:" + INK, "2. 자물쇠가 잠기면 이제 Try it out이 토큰을 붙여 보내요. 자물쇠가 없는 주소는 누구나 써요", fade(2)))
o.append(why('OAuth2PasswordBearer(tokenUrl="token")에 적은 주소로 이 창이 로그인 요청을 보내요.', 3))
W("docs", o, "브라우저로 localhost:8000/docs를 열면 오른쪽 위에 Authorize 버튼이 생겼어요. 누르면 이름과 비밀번호를 적는 창이 나와요. client_id와 client_secret은 이번에 쓰지 않으니 비워 둬요. 로그인하면 자물쇠가 잠긴 모양으로 바뀌고, 그 뒤로 Try it out은 토큰을 붙여 보내요. 주소 옆 자물쇠로 어떤 요청에 로그인이 필요한지도 한눈에 보여요. GET /products에는 자물쇠가 없어요. 새로 고침하면 다시 로그인해야 해요. 화면은 끝 코드 서버의 /docs를 실제로 찍은 거예요.")
