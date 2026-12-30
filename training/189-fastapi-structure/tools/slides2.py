# Slides of FastAPI 11강, part 5 to the recap. Run through gen.py after slides1.py.
P5 = "5. 비밀번호를 .env로"
ENVL = L(CODE["env"])


def vline(lines):
    """Where the last line block of a refused start begins (the framed traceback above it is left out)."""
    return next(k for k, l in enumerate(lines) if l.startswith("ValidationError"))


def ENV_ED(x, y, w, lines, fs=26, fname=".env", attrs="", start=1):
    """The .env file in the editor: names light blue, values orange like a string."""
    ed = Ed(x, y, w, lines, fname, fs, start, None, attrs, folder="shop-api", lang="ENV", min_fs=16)
    return ed


o = [sec("secret")] + head(P5, "db.py에는 컴퓨터마다 달라질 값이 코드와 함께 적혀 있어요")
e1 = PYED(96, 196, 1728, DB1, 4, 4, 32, fname="db.py")
o.append(e1.html())
o.append(e1.boxw(1, 0, "host=localhost port=5432", OR, 4))
o.append(e1.boxw(2, 0, "password=cafe1234", RED, 4))
cols = [("", 420), ("내 컴퓨터", 400), ("lee의 컴퓨터", 420), ("배포한 서버", 488)]
o.append(table(96, 370, 1728, cols, [["경로 함수와 SQL", "같아요", "같아요", "같아요"], ["DB 주소", "localhost, 5432", "localhost, 5433", "서버의 DB 주소"], ["비밀번호", "cafe1234", "lee가 정한 값", "운영 비밀번호"]], 28, 88, attrs=STAGGER(3, 120),
               colors={(1, 1): OR, (1, 2): OR, (1, 3): OR, (2, 1): RED, (2, 2): RED, (2, 3): RED}))
o.append(big_label(96, 740, 1728, "코드에 적어 두면 컴퓨터마다 db.py를 고쳐야 해요", OR, 4, 32))
o.append(big_label(96, 800, 1728, "GitHub에 올리면 레포를 볼 수 있는 사람이 모두 비밀번호를 봐요", RED, 5, 32))
W("secret", o, "파일은 나눴지만 db.py의 네 번째 줄에 비밀번호가 그대로 있어요. 이 줄은 다른 줄과 성격이 달라요. 경로 함수와 SQL은 어느 컴퓨터에서든 같아야 하는데, 데이터베이스 주소와 비밀번호는 컴퓨터마다 달라요. 코드에 적어 두면 lee는 받을 때마다 db.py를 고쳐야 하고, 그 고친 줄이 Git에 섞여 올라와요. 그리고 레포를 볼 수 있는 사람은 모두 비밀번호를 볼 수 있어요. 그래서 코드는 코드대로, 값은 값대로 나눠요. 표는 설명용이에요. lee와 서버의 값은 예로 든 거예요.")

o = [sec("uv_add")] + head(P5, "pydantic-settings를 내 프로젝트의 재료로 적어 둬요")
UA = SC["step_settings"][0]
t1 = T(96, 196, 800, [("cmd", UA["cmd"])] + [("out", l) for l in clean(UA["out"]).split("\n") if l.strip()], 30, "터미널 · shop-api")
o.append(t1.html())
pj = L(clean(SC["pyproject"][0]["out"]))
t2 = T(936, 196, 888, [("cmd", "cat pyproject.toml")] + [("out", l) for l in pj], 28, "터미널 · shop-api", fade(1))
o.append(t2.html())
o.append(t2.mark(2, t2.find("pydantic-settings"), '"pydantic-settings>=2.16.4"', PUR))
o.append(big_label(96, t1.top + t1.h + 40, 800, "새로 받은 패키지가 없어요. fastapi[standard]에 이미 딸려 와 있었어요", SUB, 3, 30))
o.append(why("직접 import하는 패키지를 적어 두면, fastapi가 빼더라도 우리 코드는 그대로 돌아요.", 4))
W("uv_add", o, "설정을 읽는 도구는 pydantic-settings예요. uv add로 넣었는데 새로 설치한 줄이 없어요. fastapi[standard]를 넣을 때 이미 딸려 와 있었거든요. 그래도 uv add를 쳐요. 우리 코드가 직접 import하는 패키지니까요. pyproject.toml에 적어 두지 않으면, 나중에 fastapi[standard]가 이 패키지를 빼는 순간 이유도 모르고 ModuleNotFoundError를 만나요. 적어 두면 uv가 계속 챙겨요. 걸린 시간은 컴퓨터마다 달라요." + REALN)

o = [sec("settings")] + head(P5, "BaseSettings는 칸에 맞는 값을 .env에서 찾아 채워요")
ST = END["settings.py"]
e1 = PYED(96, 196, 1100, ST, 1, len(ST), 29, fname="settings.py")
o.append(e1.html())
i_c, i_m, i_d, i_a, i_s = (e1.find(t) for t in ("class Settings", "model_config", "dsn: str", "allow_origin", "settings = "))
o.append(e1.boxw(1, i_c, "BaseSettings", PUR, 4))
RT = 1230
LB = [(1, i_c, "BaseModel처럼 칸을 적어요", PUR), (2, i_m, "어느 파일을 읽을지", OR), (3, i_d, "기본값이 없어서 꼭 있어야 해요", RED), (4, i_a, "없으면 이 기본값을 써요", GR), (5, i_s, "파일을 불러올 때 한 번 만들어요", SLATE)]
for od, i, t_, c in LB:
    o.append(tag(RT, e1.cy(i), t_, c, od, 27))
    o.append(e1.lsp(od, i, 1, c))
o.append(lspot_off(6))
OV = SC["override"]
t1 = T(96, e1.top + e1.h + 30, 1728, [("cmd", OV[0]["cmd"]), ("out", clean(OV[0]["out"]))], 26, "터미널 · shop-api", fade(6))
o.append(t1.html())
o.append(why("한 군데서 읽고 검사하면, 빠지거나 틀린 값을 서버를 켤 때 바로 알아요.", 7))
W("settings", o, "settings.py를 만들어요. BaseSettings는 5강의 BaseModel과 쓰는 법이 같아요. 칸 이름과 타입을 적으면 값을 검사해 줘요. 다른 점은 값을 어디서 가져오느냐예요. BaseModel은 고객이 보낸 본문에서, BaseSettings는 환경 변수와 .env 파일에서 가져와요. model_config의 env_file이 읽을 파일 이름이에요. dsn은 기본값이 없어서 꼭 있어야 하고, allow_origin은 없으면 기본값을 써요. 마지막 줄에서 Settings()를 만들 때 파일을 읽고 검사해요. 다른 파일은 from settings import settings로 만들어 둔 값을 불러다 써요. 테스트나 요청마다 설정을 새로 만들어야 할 때는 lru_cache와 Depends를 쓰는 방법도 있는데, 이름만 알아 둬요." + REALN)

o = [sec("dotenv")] + head(P5, ".env의 이름은 settings.py의 칸 이름과 짝이 맞아야 해요")
e1 = ENV_ED(96, 196, 1728, ENVL, 28)
o.append(e1.html())
sl = ST[i_d:i_a + 1]
e2 = PYED(96, e1.top + e1.h + 110, 1728, ST, i_d + 1, i_a + 1, 30, fname="settings.py")
o.append(e2.html())
for k, (a, b, c) in enumerate((("DSN", "dsn", RED), ("ALLOW_ORIGIN", "allow_origin", GR))):
    o.append(e1.boxw(1 + k, k, a, c, 4))
    o.append(e2.boxw(1 + k, k, b, c, 4))
o.append(big_label(96, e1.top + e1.h + 32, 1728, "대문자와 소문자는 구별하지 않아요. .env에는 대문자로 적는 관례가 있어요", SUB, 3, 28))
yb = e2.top + e2.h + 40
RUL = [("= 양쪽에 빈칸을 두지 않아요", "DSN=…"), ("빈칸이 든 값은 큰따옴표로 감싸요", 'DSN="host=localhost port=5432 …"'), ("한 줄에 하나씩 적어요", "이름=값")]
o.append(table(96, yb, 1728, [(".env 적는 법", 800), ("모양", 928)], [[e(a), e(b)] for a, b in RUL], 27, 68, attrs=fade(4), mono_cols=(1,)))
W("dotenv", o, "비밀번호는 이제 .env에 적어요. 한 줄에 이름=값 하나씩이에요. DSN은 settings.py의 dsn 칸으로, ALLOW_ORIGIN은 allow_origin 칸으로 들어가요. 대소문자는 구별하지 않아서 .env에는 관례대로 대문자로 적어요. DSN 값에는 빈칸이 들어 있으니 큰따옴표로 감싸요. .env는 VS Code에서 새 파일로 만들어요. 터미널에서 echo로 만들면 비밀번호가 명령 기록에 남아요. 화면의 cafe1234는 연습용 컨테이너의 비밀번호예요. 실제로 쓰는 데이터베이스에는 이 값을 쓰지 마세요.")

o = [sec("use")] + head(P5, "db.py와 main.py는 값 대신 settings에서 꺼내 써요") + [strip(4)]
DBE, ME = END["db.py"], END["main.py"]
e1 = PYED(96, 190, 1010, DBE, 1, len(DBE), 21, fname="db.py")
o.append(e1.html())
o.append(e1.tint(1, e1.find("from settings"), 1, PUR, 0.3))
o.append(e1.boxw(1, e1.find("settings.dsn"), "settings.dsn", PUR, 4))
i0 = next(k for k, l in enumerate(ME) if l.startswith("import products"))
i1 = next(k for k, l in enumerate(ME) if "allow_origin" in l)
e2 = PYED(1136, 190, 688, ME, i0 + 1, i1 + 1, 23)
o.append(e2.html())
o.append(e2.tint(2, e2.find("from settings"), 1, PUR, 0.3))
o.append(e2.boxw(2, e2.find("settings.allow_origin"), "settings.allow_origin", PUR, 4))
ts = log_term("settings", 96, max(e1.top + e1.h, e2.top + e2.h) + 18, 1090, 3, 20)
o.append(ts.html())
o.append(big_label(1230, ts.top + 30, 594, "비밀번호가 코드에서 사라졌는데 답은 그대로예요. 여기까지가 끝 모양이에요", GR, 4, 32))
W("use", o, "마지막으로 두 파일이 settings를 쓰게 바꿔요. db.py에서는 DSN 줄을 지우고 settings.dsn을 넣어요. main.py에서는 CORS의 출처 자리에 settings.allow_origin을 넣어요. 저장 순서는 .env, settings.py, db.py, main.py예요. .env를 저장할 때는 서버가 다시 켜지지 않아요. fastapi dev는 파이썬 파일만 지켜보거든요. curl 세 줄은 이번에도 200, 404, 400이고 본문도 7쪽과 같아요. 여섯 파일이 모두 생겼고, 코드 어디에도 비밀번호가 없어요." + REALN)

o = [sec("start")] + head(P5, ".env가 없으면 서버가 켜지지 않고, 빠진 이름을 알려 줘요")
EM = SC["e_missing"][0]["server"]
i_v = vline(EM)
ts = S_(96, 196, 1728, [f"(위 {i_v}줄은 줄였어요)"] + EM[i_v:], 25)
o.append(ts.html())
o.append(ts.box(1, ts.find("ValidationError"), "1 validation error for Settings", RED))
i_n = next(k for k, (_, t) in enumerate(ts.lines) if t.strip() == "dsn")
o.append(ts.box(2, i_n, "dsn", PUR, pad=4))
o.append(tag(ts.xs(i_n, "dsn") + 40, ts.y(i_n), "빠진 칸 이름", lt(PUR), 2, 26))
o.append(table(96, ts.top + ts.h + 50, 1728, [("DB 비밀번호 설정이 잘못됐을 때", 620), ("서버", 360), ("언제 아나요", 748)],
               [["8강: 코드에 적은 DSN이 틀림", "켜져요", "고객이 요청을 보내 500을 받을 때"], ["11강: .env에 DSN이 없음", "안 켜져요", "서버를 켜는 순간"]], 29, 84, attrs=STAGGER(3, 120), colors={(0, 2): RED, (1, 2): GR}))
o.append(caption(850, "이름이 있는지까지만 봐요. 비밀번호가 맞는지는 첫 요청에서 알아요", 4, SUB, 28))
W("start", o, ".env를 잠시 치우고 서버를 켜 봤어요. 서버가 켜지지 않고 ValidationError가 나요. 5강에서 고객이 보낸 본문이 모델과 안 맞으면 422가 났죠. 이번에는 설정이 Settings와 안 맞은 거예요. dsn 아래에 Field required라고, 어느 칸이 비었는지 알려 줘요. 8강에서는 DSN이 틀려도 서버가 켜지고, 고객이 요청을 보낸 뒤에야 500이 났어요. 빠진 설정은 서버를 켤 때 바로 아는 편이 나아요. 다만 BaseSettings는 값이 있는지와 타입만 봐요. 비밀번호가 맞는지는 데이터베이스에 연결하는 첫 요청에서 알아요." + REALN)

o = [sec("override")] + head(P5, "같은 이름의 환경 변수가 있으면 .env보다 먼저 써요")
t1 = T(96, 196, 1728, [("cmd", OV[0]["cmd"]), ("out", clean(OV[0]["out"])), ("dim", ""), ("cmd", OV[1]["cmd"]), ("out", clean(OV[1]["out"]))], 28, "터미널 · shop-api")
o.append(t1.html())
o.append(t1.under(1, t1.find("ALLOW_ORIGIN="), "ALLOW_ORIGIN=http://localhost:3000", OR))
o.append(t1.box(2, len(t1.lines) - 1, "http://localhost:3000", GR))
PR = [("1", "환경 변수", "배포한 서버에서 넣는 값", OR), ("2", ".env 파일", "내 컴퓨터에서 쓰는 값", PUR), ("3", "settings.py의 기본값", "둘 다 없을 때 쓰는 값", GR)]
y0 = t1.top + t1.h + 56
for k, (n_, a, b, c) in enumerate(PR):
    x = 96 + k * 592
    o.append(f'<div{rise(3)}{DELAY(k * 120)} style="position:absolute;left:{x}px;top:{y0}px;width:544px;height:210px;box-sizing:border-box;border-top:6px solid {c};padding-top:24px">'
             + p(f"font-size:60px;font-weight:900;line-height:1;color:{c}", n_) + p(f"margin-top:18px;font-size:32px;font-weight:700;color:{INK}", e(a)) + p(f"margin-top:8px;font-size:26px;color:{SUB}", e(b)) + '</div>')
o.append(caption(y0 + 250, "앞 번호에서 찾으면 뒤는 보지 않아요. 배포할 때 코드도 .env도 고치지 않고 값만 바꿔요", 4, size=30))
W("override", o, "환경 변수는 파이썬 프로그래밍 18강에서 배웠어요. 명령 앞에 ALLOW_ORIGIN을 붙여 실행하니 .env에 5173이 적혀 있어도 3000이 나와요. BaseSettings는 환경 변수를 먼저 보고, 없으면 .env를, 그것도 없으면 코드에 적은 기본값을 써요. 배포하는 서비스는 대개 관리 화면에서 환경 변수를 넣게 해 줘요. 그래서 서버에는 .env 파일을 올리지 않아도 돼요. 반대로, .env를 고쳤는데 값이 안 바뀌면 터미널에 같은 이름의 환경 변수가 남아 있는지 봐요. 앞에 붙이는 방법은 Mac 터미널과 Windows Git Bash에서 같아요." + REALN)

G = SC["git"]
o = [sec("ignore")] + head(P5, ".env는 Git에서 빼고, .env.example에 이름만 남겨요")
sb, sa = L(clean(G["status_before"]["out"])), L(clean(G["status_after"]["out"]))
t1 = T(96, 196, 560, [("cmd", G["status_before"]["cmd"])] + [("out", l) for l in sb], 25, "터미널 · shop-api")
o.append(t1.html())
o.append(t1.box(1, next(k for k, l in enumerate(t1.lines) if l[1].endswith(" .env")), "?? .env", RED, pad=4))
e1 = Ed(686, 196, 480, [".venv", ".env"], ".gitignore", 27, 10, None, fade(2), folder="shop-api", lang="ENV")
o.append(e1.html())
o.append(e1.boxw(2, 1, ".env", PUR, 4))
o.append(tag(686, e1.top + e1.h + 44, "맨 아래에 한 줄을 더해요", PUR, 2, 27, lead=False))
t2 = T(1196, 196, 628, [("cmd", G["status_after"]["cmd"])] + [("out", l) for l in sa], 25, "터미널 · shop-api", fade(3))
o.append(t2.html())
yb = max(t1.top + t1.h, t2.top + t2.h) + 36
EX = L(CODE["end"][".env.example"])
e2 = ENV_ED(96, yb, 1728, EX, 27, ".env.example", fade(4))
o.append(e2.html())
o.append(e2.boxw(5, 0, "여기에_비밀번호", PUR, 4))
o.append(why(".env.example을 올려 두면, 받은 사람이 어떤 값을 채워야 하는지 알아요.", 6))
W("ignore", o, ".env를 만들었으면 커밋하기 전에 .gitignore부터 봐요. uv init이 만든 .gitignore에는 .env가 없어요. git status에 .env가 보이면 git add 한 번에 비밀번호가 올라가요. .gitignore 맨 아래에 .env 한 줄을 더하면 목록에서 사라져요. 위의 .venv는 가상환경 폴더예요. 글자가 비슷하니 헷갈리지 않게 봐요. 대신 .env.example을 만들어 올려요. 이름과 모양은 그대로 두고 비밀번호 자리만 비운 파일이에요. 새로 받은 사람은 이 파일을 .env로 복사해서 자기 값을 채워요. 설정 칸을 하나 더하면 .env.example에도 같이 더해요. 물음표 두 개는 Git이 아직 모르는 새 파일, M은 고친 파일이에요." + GITN)

# =====================================================================================================================
# Part 6: errors
# =====================================================================================================================
P6 = "6. 자주 나는 오류"


def fixline(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", e("고치기: " + text), rise(order))


o = [sec("e_include")] + head(P6, "include_router를 빼먹으면 오류 없이 켜지고, 요청만 404예요")
MX = [l for l in ME if l != "app.include_router(orders.router)"]
i0 = next(k for k, l in enumerate(MX) if l.startswith("import products"))
i1 = next(k for k, l in enumerate(MX) if l.startswith("app.include_router"))
e1 = PYED(96, 196, 780, MX, i0 + 1, i1 + 1, 25)
o.append(e1.html())
o.append(e1.under(1, 1, "import orders", OR))
o.append(tag(e1.end(1) + 30, e1.cy(1), "불러오긴 했어요", lt(OR), 1, 24))
o.append(tag(e1.end(e1.find("products.router")) + 24, e1.cy(e1.find("products.router")), "주문이 없어요", lt(RED), 1, 24))
rows = crows("e_include", "curl localhost:8000/products/1") + crows("e_include", "curl -i localhost:8000/orders")
tc = T(906, 196, 918, [r for r in rows if r[1] != ""], 25, "터미널 · 고객", fade(2))
o.append(tc.html())
o.append(tc.box(2, tc.find("404"), "404 Not Found", RED))
o.append(tc.under(3, tc.find('"Not Found"'), '{"detail":"Not Found"}', RED))
o.append(big_label(906, tc.top + tc.h + 36, 918, "코드에 적은 404라면 “9번 상품은 없어요”처럼 우리가 쓴 말이 와요. Not Found는 그런 주소가 없다는 FastAPI의 말이에요", SUB, 4, 27))
o.append(fixline(max(e1.top + e1.h, 700) + 40, "app.include_router(orders.router)를 더해요. /docs에 주문 묶음이 보이면 붙은 거예요", 5))
W("e_include", o, "라우터를 만들고 붙이는 줄을 빼먹었을 때예요. 서버는 아무 오류 없이 켜져요. import orders가 있어서 파일도 문제없이 읽어요. 그런데 주문 주소는 404예요. 같은 404라도 본문이 달라요. 없는 상품을 찾았을 때는 우리가 detail에 쓴 말이 오고, 주소 자체가 없으면 FastAPI가 Not Found라고 답해요. Not Found를 보면 include_router와 prefix부터 봐요. /docs를 열면 어떤 경로가 붙어 있는지 한눈에 보여요. 헤더는 줄였어요." + REALN)

o = [sec("e_prefix")] + head(P6, "prefix에도 경로에도 /products를 적으면 주소가 /products/products예요")
TW = L(CODE["twice"])
e1 = PYED(96, 196, 1728, TW, i_rt + 1, i_rt + 5, 30, fname="products.py")
o.append(e1.html())
o.append(e1.boxw(1, 0, "/products", RED, 3)); o.append(e1.boxw(1, 3, "/products", RED, 3))
EP = SC["e_prefix"]
tc = T(96, e1.top + e1.h + 28, 1728, [r for r in crows("e_prefix", "curl -i localhost:8000/products") if r[1] != ""] + crows("e_prefix", "curl localhost:8000/products/products"), 27, "터미널 · 고객", fade(2), min_fs=22)
o.append(tc.html())
o.append(tc.box(2, 1, "404 Not Found", RED))
i_t = tc.find("/products/products")
o.append(tc.mark(3, i_t, "/products/products", OR))
o.append(tag(tc.xs(i_t, tc.lines[i_t][1]) + 30, tc.y(i_t), "여기에 가 있어요", lt(OR), 3, 25))
o.append(fixline(tc.top + tc.h + 40, '함수 위에는 뒷부분만 적어요. @router.get("")', 4))
W("e_prefix", o, "@app을 @router로 바꾸면서 경로의 /products를 지우지 않은 경우예요. prefix의 /products와 이어 붙어서 실제 주소가 /products/products가 돼요. 전에 쓰던 /products는 404예요. 서버는 문제없이 켜지니 curl을 보내기 전에는 몰라요. 옮길 때마다 같은 curl을 보내는 까닭이 이거예요. 서버 터미널의 startup complete만 보고 넘어가면 놓쳐요." + REALN)

o = [sec("e_name")] + head(P6, ".env의 이름이 틀리면 빠진 이름과 모르는 이름을 같이 알려 줘요")
e1 = ENV_ED(96, 196, 1728, [ENVL[0].replace("DSN=", "DB_DSN=")], 28)
o.append(e1.html())
o.append(e1.boxw(1, 0, "DB_DSN", RED, 4))
EN = SC["e_name"][0]["server"]
i_v = vline(EN)
ts = S_(96, e1.top + e1.h + 28, 1728, [f"(위 {i_v}줄은 줄였어요)"] + EN[i_v:], 23, attrs=fade(2))
o.append(ts.html())
i_n = next(k for k, (_, t) in enumerate(ts.lines) if t.strip() == "dsn")
i_x = next(k for k, (_, t) in enumerate(ts.lines) if t.strip() == "db_dsn")
o.append(ts.box(3, i_n, "dsn", PUR, pad=4)); o.append(tag(ts.xs(i_n, "dsn") + 40, ts.y(i_n), "기다린 이름", lt(PUR), 3, 24))
o.append(ts.box(4, i_x, "db_dsn", RED, pad=4)); o.append(tag(ts.xs(i_x, "db_dsn") + 40, ts.y(i_x), "settings.py에 없는 이름", lt(RED), 4, 24))
o.append(fixline(ts.top + ts.h + 30, ".env의 이름을 settings.py의 칸 이름과 같게 적어요", 5))
o.append(big_label(96, ts.top + ts.h + 92, 1728, "이 오류는 .env의 값까지 보여 줘요. 화면을 질문 글에 붙이기 전에 비밀번호를 지워요", RED, 6, 28))
W("e_name", o, ".env에 DSN 대신 DB_DSN이라고 적었어요. 오류가 두 개 나요. 첫째는 dsn 칸이 비었다는 Field required, 둘째는 db_dsn이 뭔지 모르겠다는 Extra inputs are not permitted예요. BaseSettings는 .env에 settings.py에 없는 이름이 있으면 거절해요. 그래서 다른 도구가 쓰는 값을 .env에 한 줄 더해도 서버가 안 켜져요. 그럴 때는 settings.py에 칸을 더해요. 오류 문구의 input_value를 보세요. .env에 적은 값이 그대로 찍혀요. 도움을 구하려고 화면을 붙여 넣기 전에 비밀번호를 지우는 버릇을 들여요. 위쪽 줄은 줄였어요." + REALN)

o = [sec("e_folder")] + head(P6, "다른 폴더에서 켜면 .env가 있어도 못 찾아요")
EF = SC["e_folder"][0]["server"]
i_v = vline(EF)
rows = [("cmd", "cd ~"), ("cmd", "source shop-api/.venv/bin/activate"), ("cmd", "fastapi dev shop-api/main.py"), ("dim", f"(위 {i_v}줄은 줄였어요)")] + [(logkind(l), l) for l in EF[i_v:]]
tc = T(96, 196, 1100, rows, 24, "서버 터미널", min_fs=20)
o.append(tc.html())
o.append(tc.under(1, 0, "cd ~", OR))
o.append(tc.box(2, tc.find("ValidationError"), "1 validation error for Settings", RED))
FL = [("~", "여기서 .env를 찾아요", OR, 0), ("shop-api", "", INK, 1), (".env", "실제 자리", PUR, 2), ("main.py", "", GRAY, 2), ("settings.py", "", GRAY, 2)]
o.append(f'<div{fade(3)} style="position:absolute;left:1250px;top:196px;width:574px;height:360px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}"></div>')
for k, (n_, t_, c, d) in enumerate(FL):
    o.append(p(f"position:absolute;left:{1286 + d * 40}px;top:{222 + k * 62}px;font-family:{MONO};font-size:29px;font-weight:700;color:{c};white-space:nowrap", e(n_) + (f'<span style="font-family:{SANS};font-size:25px">&#160;&#160;← {t_}</span>' if t_ else ""), fade(3)))
yb = max(tc.top + tc.h, 560) + 40
o.append(big_label(96, yb, 1728, 'env_file=".env"는 명령을 친 폴더에서 찾아요. settings.py가 있는 폴더가 아니에요', INK, 4, 30))
o.append(fixline(yb + 62, "cd ~/shop-api로 옮긴 뒤 uv run fastapi dev로 켜요", 5))
o.append(table(96, yb + 140, 1728, [("명령을 친 폴더", 620), ("찾는 파일", 620), ("서버", 488)],
               [["~", "~/.env", "없어서 안 켜져요"], ["~/shop-api", "~/shop-api/.env", "켜져요"]], 27, 76, attrs=fade(5), colors={(0, 2): RED, (1, 2): SRV}, mono_cols=(0, 1)))
W("e_folder", o, ".env는 분명히 있는데 Field required가 나올 때가 있어요. 서버를 켠 폴더를 봐요. env_file에 적은 .env는 지금 터미널이 있는 폴더에서 찾아요. 홈 폴더에서 가상환경을 켜고 shop-api/main.py를 지정하면 main.py는 찾지만 .env는 홈 폴더에서 찾아요. VS Code에서 한 단계 위 폴더를 열어 두고 터미널을 쓸 때 자주 생겨요. pwd로 폴더를 확인하고 shop-api로 옮겨 켜요. Windows Git Bash라면 켜는 파일이 .venv/Scripts/activate예요." + REALN)

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"
o = [sec("x_lee")] + head(P7, "팀원 lee가 레포를 받으면, .env를 만들고 나서 서버를 켜요")
LF = G["lee_fail"]["server"]
i_v = vline(LF)
ls_out = [l for l in L(clean(G["ls"]["out"])) if l.strip()]
t1 = T(96, 196, 1728, [("cmd", "ls -a")] + [("out", re.sub(r"\t+", "   ", l)) for l in ls_out] + [("cmd", "uv run fastapi dev"), ("dim", f"(위 {i_v}줄은 줄였어요)")] + [(logkind(l), l) for l in LF[i_v:i_v + 3]], 24, "터미널 · lee의 shop-api")
o.append(t1.html())
i_e = t1.find(".env.example")
o.append(t1.mark(1, i_e, ".env.example", PUR))
o.append(t1.box(2, t1.find("ValidationError"), "1 validation error for Settings", RED))
ok = G["lee_ok"][0]; np_ = G["lee_nopw"][0]
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", G["cp"]["cmd"]), ("dim", "(VS Code에서 .env를 열어 비밀번호를 적고 저장한 뒤, 서버를 다시 켜요)"), ("cmd", ok["cmd"]), ("out", clean(ok["out"]))], 25, "터미널 · lee의 shop-api", fade(3))
o.append(t2.html())
o.append(t2.under(3, 0, "cp .env.example .env", PUR))
o.append(t2.mark(4, len(t2.lines) - 1, clean(ok["out"]), GR))
o.append(caption(t2.top + t2.h + 34, "비밀번호는 레포가 아니라 팀이 쓰는 비밀번호 관리 도구로 전해요", 5, SUB, 30))
W("x_lee", o, "lee가 레포를 받아서 켜는 장면이에요. ls -a로 보면 .env.example은 있는데 .env는 없어요. Git에 올리지 않았으니까요. 그대로 켜면 ValidationError가 나고, dsn이 필요하다고 알려 줘요. .env.example을 .env로 복사하고 비밀번호 자리를 채우면 켜져요. 복사만 하고 채우지 않으면 서버는 켜지지만 첫 요청이 500이고, 서버 기록에 8강에서 본 password authentication failed가 찍혀요. 비밀번호는 메신저나 이슈에 붙이지 말고 팀이 쓰는 비밀번호 관리 도구로 전해요. 데이터베이스는 lee의 컴퓨터에도 my-pg와 shop.sql로 준비돼 있어야 해요. 출력은 한 컴퓨터에서 레포를 따로 복제해 얻었어요." + REALN)

o = [sec("x_origin")] + head(P7, "화면 주소가 5174로 바뀌면 .env 한 줄을 고치고 서버를 다시 켜요")
OG = SC["origin"]
q = [r for r in OG if "cmd" in r]
def acao(r):
    ls = clean(r["out"]).split("\n")
    st = next(l for l in ls if l.startswith("HTTP/"))
    h = [l for l in ls if l.startswith("access-control-allow-origin")]
    return [("ok", st)] + [("hdr", l) for l in h]
CC = q[1]["cmd"]
tA = T(96, 196, 1728, [("cmd", CC)] + acao(q[1]), 25, "터미널 · 고객 · 고치기 전")
o.append(tA.html())
o.append(tag(tA.xs(1, tA.lines[1][1]) + 30, tA.y(1), "허락 표시가 없어요", lt(RED), 1, 25))
e1 = ENV_ED(96, tA.top + tA.h + 24, 1728, ["ALLOW_ORIGIN=http://localhost:5174"], 26, ".env", fade(2), start=2)
o.append(e1.html())
o.append(e1.boxw(2, 0, "5174", PUR, 4))
tB = T(96, e1.top + e1.h + 24, 849, [("cmd", CC)] + acao(q[2]), 21, "저장만 했을 때", fade(3))
tC = T(975, tB.top, 849, [("cmd", q[3]["cmd"])] + acao(q[3]), 21, "Ctrl+C로 끄고 다시 켰을 때", fade(4))
o += [tB.html(), tC.html()]
o.append(tag(96, tC.top + tC.h + 44, "아직 없어요", RED, 3, 27, lead=False))
o.append(tC.box(4, len(tC.lines) - 1, "access-control-allow-origin: http://localhost:5174", GR))
o.append(tag(975, tC.top + tC.h + 44, "허락 표시가 붙었어요", GR, 4, 27, lead=False))
o.append(caption(tC.top + tC.h + 104, "fastapi dev는 파이썬 파일만 지켜봐요. .env를 고친 뒤에는 서버를 껐다 켜요", 5, size=30))
W("x_origin", o, "5173번을 다른 프로그램이 쓰고 있으면 Vite가 5174번으로 켜져요. 그러면 9강에서 본 CORS 오류가 다시 나요. 허락한 출처가 5173이니까요. 예전에는 main.py를 고쳤지만 이제 .env의 ALLOW_ORIGIN만 고쳐요. 그런데 저장만 해서는 바뀌지 않아요. fastapi dev는 파이썬 파일이 바뀔 때만 서버를 다시 켜고, .env는 서버가 켜질 때 한 번 읽어요. Ctrl+C로 끄고 다시 켜면 허락 표시가 붙어요. 확인이 끝나면 5173으로 되돌려요. 다른 헤더와 본문은 줄였어요." + REALN)

o = [sec("x_history")] + head(P7, "이미 커밋한 비밀번호는 .env로 옮겨도 기록에 남아요")
LG = L(clean(G["log"]["out"]))
t1 = T(96, 196, 1728, [("cmd", G["log"]["cmd"])] + [("out", l) for l in LG] + [("cmd", G["grep_now"]["cmd"])] + ([("out", clean(G["grep_now"]["out"]))] if clean(G["grep_now"]["out"]).strip() else []), 27, "터미널 · shop-api")
o.append(t1.html())
i_g = t1.find("grep cafe1234")
o.append(tag(t1.xs(i_g, t1.lines[i_g][1]) + 30, t1.y(i_g), "지금 코드에는 없어요", lt(GR), 1, 26))
t2 = T(96, t1.top + t1.h + 28, 1728, [("cmd", G["show"]["cmd"])] + [("out", l) for l in L(clean(G["show"]["out"]))], 27, "터미널 · shop-api", fade(2))
o.append(t2.html())
o.append(t2.box(3, 1, "password=cafe1234", RED))
o.append(tag(96, t2.top + t2.h + 44, "첫 커밋을 열면 그대로 보여요", RED, 3, 28, lead=False))
yb = t2.top + t2.h + 110
for k, (t_, c) in enumerate((("비밀번호를 바꿔요. 옛 값이 기록에 있어도 쓸 수 없게 돼요", GR), (".env와 .gitignore로 새 값이 올라가지 않게 해요", PUR))):
    o.append(badge(96, yb + k * 74, k + 1, c, 4, 50))
    o.append(p(f"position:absolute;left:168px;top:{yb + k * 74 + 4}px;font-size:31px;line-height:42px;font-weight:700;color:{INK};white-space:nowrap", e(t_), fade(4)))
W("x_history", o, "비밀번호가 든 main.py를 이미 커밋했다면 어떻게 될까요? 지금 파일에서 찾으면 cafe1234가 없어요. grep이 아무것도 찍지 않았어요. 그런데 git show로 첫 커밋을 열면 그대로 보여요. Git은 지난 모습을 모두 간직하니까요. GitHub에 올렸다면 레포를 받은 사람은 누구나 볼 수 있어요. 기록을 고치는 방법도 있지만, 이미 누가 받아 갔는지는 알 수 없어요. 그래서 먼저 할 일은 비밀번호를 바꾸는 거예요. 옛 비밀번호가 쓸모없어지면 기록에 남아 있어도 괜찮아요. 우리 my-pg는 내 컴퓨터에서만 쓰는 연습용이라 그대로 둬도 돼요. 커밋 해시는 컴퓨터마다 달라요." + GITN)

o = [sec("x_rotate")] + head(P7, "비밀번호를 바꿔도 코드는 그대로 두고 .env만 고쳐요")
RO = SC["rotate"]
t1 = T(96, 196, 1728, [("cmd", RO[0]["cmd"]), ("out", clean(RO[0]["out"]))], 24, "터미널 · 읽기만, 따라 치지 않아요")
o.append(t1.html())
o.append(t1.box(1, 1, "ALTER ROLE", GR))
c1 = no_headers([("cmd", RO[1]["cmd"])] + kinds(clean(RO[1]["out"]).rstrip("\n")))
t2 = T(96, t1.top + t1.h + 26, 849, [r for r in c1 if r[1]], 24, "터미널 · .env가 옛 비밀번호일 때", fade(2))
o.append(t2.html())
o.append(t2.box(2, 1, "500 Internal Server Error", RED))
pe = next(l for l in RO[1]["server"] if "password authentication failed" in l)
c2 = no_headers([("cmd", RO[2]["cmd"])] + kinds(clean(RO[2]["out"]).rstrip("\n")))
t3 = T(975, t2.top, 849, [r for r in c2 if r[1]], 24, "터미널 · .env를 고치고 다시 켰을 때", fade(4))
o.append(t3.html())
o.append(t3.box(4, 1, "200 OK", GR))
ts = S_(96, max(t2.top + t2.h, t3.top + t3.h) + 26, 1728, [pe], 22, attrs=fade(3))
o.append(ts.html())
o.append(ts.under(3, len(ts.lines) - 1 if len(ts.lines) > 1 and "password authentication failed" in ts.lines[-1][1] else 0, "password authentication failed", RED) if any("password authentication failed" in t for _, t in ts.lines) else "")
o.append(caption(ts.top + ts.h + 40, "고친 곳은 데이터베이스와 .env 두 군데예요. 파이썬 파일은 하나도 열지 않았어요", 5, size=32))
o.append(caption(ts.top + ts.h + 96, "실습에서는 cafe1234를 그대로 써요. 12강과 13강도 이 값으로 이어져요", 6, SUB, 27))
W("x_rotate", o, "앞 장에서 말한 비밀번호 바꾸기를 직접 해 본 화면이에요. psql에서 ALTER USER로 postgres의 비밀번호를 바꾸면 ALTER ROLE이라고 답해요. .env가 옛 값이면 요청이 500이고, 서버 기록에 password authentication failed가 찍혀요. .env의 비밀번호를 새 값으로 고치고 서버를 다시 켜면 200이에요. 파이썬 코드는 한 줄도 고치지 않았어요. 새 값은 이 장면에서만 쓴 연습용이에요. 화면에 나온 값은 실제로 쓰지 마세요. 명령에 비밀번호를 적으면 터미널 기록에 남으니, 실제로는 psql 안에서 \\password를 치고 입력해요. 이 장은 읽기만 하고, 실습용 my-pg는 cafe1234로 둬요." + REALN)

# ---------- /docs a teammate can work from: words, examples, the 404 (tools/polish.py) ----------
POLN = (f" 답은 {POL['versions']['uv']}, {POL['versions']['python']}, FastAPI {POL['versions']['fastapi']}에서 실제로 받았고, /docs는 그 서버의 openapi.json을"
        f" Swagger UI {POL['versions']['swagger_ui']}에 넣었을 때 나온 글자로 다시 그린 재구성 그림이에요.")
PDOC, PCODE = POL["docs"], {k: {f: L(t) for f, t in v.items()} for k, v in POL["code"].items()}
SWC = {"GET": ("#61AFFE", "#EBF3FB"), "POST": ("#49CC90", "#E8F6F0")}


def asks(k):
    """park's three questions at the top right; the one this slide answers is filled."""
    out = []
    for i, t_ in enumerate(("무엇을 주나요?", "무엇을 보내나요?", "없으면 뭐가 오나요?")):
        look = f"background:{TEAL};color:#FFFFFF;border:3px solid {TEAL}" if i == k else (f"background:#FFFFFF;color:{TEAL};border:3px solid {TEAL}" if i < k else f"background:#FFFFFF;color:#6A7180;border:3px solid {LINE}")
        out.append(p(f"padding:4px 16px;border-radius:999px;{look};font-size:20px;font-weight:700;white-space:nowrap", f"{i + 1} {t_}"))
    return ('<div style="position:absolute;right:96px;top:44px;display:flex;flex-direction:row;align-items:center;gap:12px">'
            + p(f"font-size:20px;font-weight:700;color:{SUB};white-space:nowrap", "화면을 만드는 park") + "".join(out) + '</div>')


def swop(x, y, w, h, method, path_, summary, inner="", attrs="", sumid=None):
    """One operation of Swagger UI: the colored bar with its summary, and what is open below it."""
    c, bg = SWC[method]
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:2px solid {c};border-radius:10px;background:#FFFFFF;overflow:hidden">'
            f'<div style="height:64px;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 16px;background:{bg}">'
            + p(f"width:96px;padding:7px 0;border-radius:5px;background:{c};text-align:center;font-family:Arial,sans-serif;font-size:21px;font-weight:700;color:#FFFFFF", method)
            + p(f"font-family:{MONO};font-size:25px;font-weight:700;color:#3B4151;white-space:nowrap", e(path_))
            + p(f"font-size:25px;color:#3B4151;white-space:nowrap", e(summary), f' id="{sumid}"' if sumid else "") + f'</div>{inner}</div>')


def exval(x, y, w, text_, color, order=None, fs=28, label_="Example Value"):
    """Swagger UI's dark Example Value box with its label above. Changed lines are painted with color."""
    ls = text_.split("\n")
    h = int(len(ls) * fs * 1.45 + 40)
    BOXES.append((CUR[0], "example " + label_, x, y, w, h + 40, max(tw(l, fs) for l in ls) + 48))
    rows = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:{fs * 1.45:.1f}px;white-space:pre;color:{color.get(i, '#FFFFFF')}", e(l)) for i, l in enumerate(ls))
    return (f'<div{fade(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h + 40}px">'
            + p("height:40px;font-family:Arial,sans-serif;font-size:21px;font-weight:700;color:#3B4151;line-height:30px", label_)
            + f'<div style="height:{h}px;box-sizing:border-box;padding:20px 24px;border-radius:8px;background:#333333">{rows}</div></div>'), y + 40 + h


REDRAWN = lambda y, t_="/docs는 재구성 그림": p(f"position:absolute;right:96px;top:{y}px;font-size:20px;font-weight:700;color:{GRAY}", t_)

o = [sec("d_words")] + head(P7, "park가 /docs만 봐도 알게, 이 주소가 하는 일을 적어요") + [asks(0)]
B, A = PDOC["before"]["read_product"], PDOC["words"]["read_product"]
o.append(swop(96, 196, 1728, 68, "GET", "/products/{product_id}", B["summary"], sumid="sum0"))
o.append(tag(680, 230, "함수 이름 read_product에서 온 말이에요", RED, 1, 26))
W1 = PCODE["words"]["products.py"]
a_, b_ = fn_range(W1, "def read_product(")
a_ = next(k for k, l in enumerate(W1) if l == "@router.get(") + 1
e1 = PYED(96, 296, 1728, W1, a_, a_ + 5, 32, fname="products.py")
o.append(e1.html())
i_s, i_d = e1.find("summary="), e1.find("description=")
o.append(e1.tint(2, i_s, 1, GR, 0.25))
o.append(tag(e1.end(i_s) + 30, e1.cy(i_s), "제목 자리", lt(GR), 2, 25))
o.append(e1.tint(3, i_d, 1, TEAL, 0.30))
o.append(tag(e1.end(i_d) + 30, e1.cy(i_d), "펼치면 보이는 설명", lt(TEAL), 3, 25))
ya = e1.top + e1.h + 36
inner = p(f"margin:24px 22px 0;font-size:27px;line-height:1.5;color:#3B4151", e(A["description"]))
o.append(swop(96, ya, 1728, 160, "GET", "/products/{product_id}", A["summary"], inner, fade(4), sumid="sum1"))
o.append(REDRAWN(ya + 176))
o.append(why("화면을 만드는 사람은 파이썬 코드를 열지 않고 /docs만 보고 어느 주소를 부를지 골라요.", 5))
W("d_words", o, "summary와 description에 적은 말이 /docs의 제목과 설명으로 나와요. 화면을 만드는 park가 우리 /docs를 열고 세 가지를 물어요. 무엇을 주나요, 무엇을 보내나요, 없으면 뭐가 오나요. 이 장부터 세 장에 걸쳐 하나씩 답을 적어요. 먼저 상품 하나를 주는 GET /products/{product_id}예요. 지금 제목은 Read Product예요. 함수 이름 read_product를 띄어쓰기로 바꾼 말이라 품절 상품도 나오는지, 번호는 어디서 얻는지 알 수 없어요. @router.get의 괄호 안에 summary와 description을 더해요. summary는 접힌 줄에 보이는 제목, description은 펼쳤을 때 나오는 설명이에요. 괄호가 길어져서 한 줄에 하나씩 적었어요. 함수 이름과 본문은 그대로예요. 주소만 봐도 아는 말은 빼고, 품절 상품도 나온다는 것처럼 코드를 열어야 아는 사실을 적어요. 설명이 길면 함수 첫 줄에 큰따옴표 세 개로 적는 방법도 있는데, 이름만 알아 둬요. docstring이라고 해요." + POLN)

o = [sec("d_example")] + head(P7, "examples를 적으면 본문 예시가 우리 상품으로 바뀌어요") + [asks(1)]
X1 = PCODE["examples"]["models.py"]
i_c = next(k for k, l in enumerate(X1) if l.startswith("class ProductIn"))
e1 = PYED(96, 196, 1728, X1, i_c + 1, i_c + 4, 30, fname="models.py")
o.append(e1.html())
o.append(e1.boxw(1, 1, 'examples=["젤펜세트"]', MAG, 4))
o.append(e1.boxw(1, 2, "examples=[5500]", MAG, 4))
yb = e1.top + e1.h + 30
o.append(p(f"position:absolute;left:96px;top:{yb}px;font-size:28px;font-weight:700;color:{GRAY}", "적기 전 · POST /products"))
o.append(p(f"position:absolute;left:975px;top:{yb}px;font-size:28px;font-weight:700;color:{MAG}", "적은 뒤 · POST /products", fade(2)))
s0, y0 = exval(96, yb + 50, 849, PDOC["before"]["create_product"]["body"], {})
s1, y1 = exval(975, yb + 50, 849, PDOC["examples"]["create_product"]["body"], {1: "#F29AC6", 2: "#F29AC6"}, 2)
o += [s0, s1]
o.append(caption(y1 + 28, "예시는 문서에만 보여요. name을 빼고 보내면 전처럼 422가 와요", 3, size=30))
o.append(REDRAWN(y1 + 40))
o.append(why("Try it out을 누르면 이 예시가 본문 칸에 먼저 들어가서, 값만 고쳐 바로 보내 봐요.", 4))
W("d_example", o, "본문에 무엇을 넣을지는 examples로 알려 줘요. 이번에는 본문을 받는 POST /products예요. 5강에서 본 대로 /docs는 타입을 보고 예시를 지어내요. 글자 칸은 string, 0보다 큰 가격은 1이에요. 모양은 맞지만 가격을 원으로 적는지 천 원으로 적는지 알 수 없어요. models.py의 ProductIn에서 name과 price의 Field에 examples를 더해요. 예시는 여러 개 적을 수 있어서 대괄호로 감싸요. /docs는 그중 첫 번째를 보여 줘요. gt=0 같은 검사는 그대로 남아요. examples는 기본값이 아니에요. name을 빼고 보내면 젤펜세트가 채워지지 않고 422가 와요. 직접 보내서 확인했어요. soldOut은 기본값 false가 이미 예시로 나와서 그대로 둬요." + POLN)

o = [sec("d_error")] + head(P7, "raise로 보내는 404는 문서에 없어요. responses에 적어요") + [asks(2)]
E1 = PCODE["errors"]["models.py"]
i_e = next(k for k, l in enumerate(E1) if l.startswith("class ErrorBody"))
e1 = PYED(96, 190, 1000, E1, i_e + 1, i_e + 2, 25, fname="models.py")
o.append(e1.html())
o.append(tag(1130, e1.top + 40, "적기 전 /docs에는 200과 422뿐이에요", RED, None, 26, lead=False))
o.append(tag(1130, e1.top + 88, "9번을 물으면 404가 오는데도요", SUB, None, 26, lead=False))
o.append(tag(1130, e1.top + 138, "products.py의 from models 줄에 ErrorBody도 더해요", MAG, 1, 26, lead=False))
E2 = PCODE["errors"]["products.py"]
a_ = next(k for k, l in enumerate(E2) if l == "@router.get(") + 1
e2 = PYED(96, e1.top + e1.h + 18, 1728, E2, a_, a_ + 6, 23, fname="products.py")
o.append(e2.html())
i_r = e2.find("responses=")
o.append(e1.boxw(1, 0, "ErrorBody", MAG, 4))
o.append(e2.tint(2, i_r, 1, OR, 0.22))
o.append(e2.boxw(2, i_r, "ErrorBody", MAG, 4))
RS = PDOC["errors"]["read_product"]["responses"]
yr = e2.top + e2.h + 18
rh = {"200": 46, "404": 128, "422": 46}
o.append(f'<div{fade(3)} style="position:absolute;left:96px;top:{yr}px;width:1150px;height:{sum(rh.values()) + 4}px;box-sizing:border-box;border:2px solid #D8DCE3;border-radius:10px;background:#FFFFFF"></div>')
y_ = yr + 2
for r_ in RS:
    hot = r_["code"] == "404"
    if hot:
        o.append(tint(3, 98, y_, 1146, rh["404"], "#F2B66D", 0.22, 0))
    o.append(p(f"position:absolute;left:124px;top:{y_ + 7}px;font-family:Arial,sans-serif;font-size:25px;line-height:32px;font-weight:{700 if hot else 400};color:#3B4151", r_["code"], fade(3)))
    o.append(p(f"position:absolute;left:224px;top:{y_ + 7}px;font-size:25px;line-height:32px;font-weight:{700 if hot else 400};color:#3B4151;white-space:nowrap", e(r_["description"]), fade(3)))
    if hot:
        ls = r_["example"].split("\n")
        o.append(f'<div{fade(3)} style="position:absolute;left:660px;top:{y_ + 9}px;width:560px;height:110px;box-sizing:border-box;padding:10px 22px;border-radius:8px;background:#333333">'
                 + "".join(p(f"font-family:{MONO};font-size:23px;line-height:30px;white-space:pre;color:#FFFFFF", e(l)) for l in ls) + '</div>')
    y_ += rh[r_["code"]]
BOXES.append((CUR[0], "responses", 96, yr, 1150, y_ - yr, 0))
o.append(big_label(1290, yr + 6, 534, "responses는 문서에만 쓰여요.<br>404는 함수 안의 raise가 보내요", INK, 4, 29))
o.append(REDRAWN(yr + 188))
o.append(why("없는 번호를 물었을 때 올 답을 알면, 화면에 “없는 상품이에요”를 미리 만들어 둘 수 있어요.", 5))
W("d_error", o, "문서에 저절로 안 생기는 답은 responses에 적어요. 다시 GET /products/{product_id}로 돌아왔어요. FastAPI는 반환 타입을 보고 200을, 매개변수의 타입을 보고 422를 적어요. 함수 안에서 raise로 보내는 404는 읽지 못해요. 6강에서 잠깐 말한 자리예요. models.py 맨 아래에 오류 본문의 모양 ErrorBody를 만들어요. HTTPException의 답은 detail 한 칸이니 칸도 하나예요. products.py에서는 from models import에 ErrorBody를 더하고, responses에 번호 404와 모양, 설명을 적어요. 이제 park는 없는 번호를 물었을 때 무엇이 오는지 알아요. 다만 responses는 문서에 적는 말일 뿐이에요. 함수에서 if product is None과 raise 두 줄을 지워도 문서에는 404가 그대로 남아요. 코드를 고치면 이 줄도 같이 고쳐요. 세 군데를 다 고친 뒤 curl 세 줄을 다시 보냈고, 답은 7쪽과 한 글자도 다르지 않았어요. 이 줄들은 남겨 둬도 다음 강의가 그대로 돌아가요. 다음 강의 화면에는 이 줄이 없어서 줄 번호만 조금 달라요." + POLN)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
cols = [("보이는 것", 690), ("원인", 540), ("해결", 498)]
TRB = [("NameError: name 'app' is not defined", "옮긴 함수에 @app이 남았어요", "@router로 바꾸기"),
       ("ImportError … circular import", "products.py가 main.py를 불러와요", "main 대신 db, models에서"),
       ("ModuleNotFoundError: … 'models'", "main.py를 먼저 저장했어요", "models.py를 저장하기"),
       ('404 {"detail":"Not Found"}', "라우터가 안 붙었거나 주소가 겹쳤어요", "include_router, prefix 보기"),
       ("307 Temporary Redirect", '"" 자리에 "/"를 적었어요', '@router.get("")'),
       ("dsn … Field required", ".env가 없거나 다른 폴더예요", "cd ~/shop-api, 이름 확인"),
       ("Extra inputs are not permitted", "settings.py에 없는 이름이 있어요", "칸 이름과 같게"),
       (".env를 고쳤는데 그대로", "켤 때 한 번만 읽어요", "Ctrl+C 뒤 다시 켜기")]
o.append(table(96, 190, 1728, cols, [[e(c) for c in r] for r in TRB], 25, 88, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 막힘을 한 표에 모았어요. 위의 세 줄은 서버가 켜지지 않는 오류예요. 서버 터미널의 맨 아래 줄을 봐요. 가운데 두 줄은 서버는 켜졌는데 주소가 달라진 경우라 curl을 보내야 알아요. 아래 세 줄은 설정 문제예요. 어느 폴더에서 켰는지, 이름이 같은지, 고친 뒤 다시 켰는지를 차례로 봐요.")

o = [sec("recap")] + head(PW, "무엇을 고칠지 정하면, 열 파일이 정해져요")
cols = [("고칠 일", 760), ("여는 파일", 480), ("까닭", 488)]
RCP = [("상품 검색 조건 더하기", "products.py", "상품 경로와 SQL", GR), ("주문 수량 한도 줄이기", "models.py", "요청의 모양과 범위", MAG), ("상품 답에 표의 열 하나 더 넣기", "db.py, models.py", "읽을 열과 응답 모델", DB),
       ("DB 비밀번호, 화면 주소 바꾸기", ".env", "컴퓨터마다 다른 값", PUR), ("리뷰 기능 더하기", "reviews.py, main.py", "새 라우터와 붙이기", SLATE)]
o.append(table(96, 190, 1728, cols, [[e(a), e(b), e(c)] for a, b, c, _ in RCP], 29, 92, attrs=STAGGER(1, 90), colors={(k, 1): r[3] for k, r in enumerate(RCP)}, mono_cols=(1,)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:800px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "12강에서는 오늘 여섯 번 되풀이한 curl 세 줄을 테스트로 바꿔요. uv run pytest 한 번이면 답이 그대로인지 알아요.") + '</div>')
W("recap", o, "이제 고칠 일을 떠올리면 열 파일이 정해져요. 상품 검색 조건은 products.py, 주문 수량 한도는 models.py, 비밀번호는 .env예요. 새 기능이 생기면 라우터 파일을 하나 만들고 main.py에 import와 include_router 두 줄을 더해요. 오늘 만든 코드가 하는 일은 9강과 똑같아요. 달라진 건 자리예요. 오늘은 옮기기 전에 한 번, 한 단계마다 한 번씩 같은 curl 세 줄을 손으로 보냈어요. 다음 12강에서는 이 확인을 pytest로 바꿔서 명령 한 번으로 돌려요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RED, "왜 파일을 나누나요", "onefile", "circular"), ("Search", SLATE, "큰 그림", "six", "check"),
         ("Archive", DB, "모델과 연결 옮기기", "models", "db"), ("Link", GR, "라우터로 함수 옮기기", "router", "docs"),
         ("Key", PUR, "비밀번호를 .env로", "secret", "ignore"), ("Warning", RED, "자주 나는 오류", "e_include", "e_folder"),
         ("Star", TEAL, "실제 상황", "x_lee", "d_error")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "onefile", "move", "circular", "six", "check", "models", "order", "db", "router", "prefix", "slash", "menus", "include", "orders", "docs",
        "secret", "uv_add", "settings", "dotenv", "use", "start", "override", "ignore", "e_include", "e_prefix", "e_name", "e_folder",
        "x_lee", "x_origin", "x_history", "x_rotate", "d_words", "d_example", "d_error", "trouble", "recap"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("recap", 0)}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("3파트부터 5파트까지가 손으로 옮기는 부분이에요. 1파트는 배운 대로 함수를 옮겨 보다 막히는 장면, 2파트는 여섯 파일의 그림과 옮길 때마다 쓸 curl 세 줄이에요. 3파트에서 모델과 데이터베이스 연결을, 4파트에서 상품과 주문 함수를 옮기고, 5파트에서 비밀번호를 .env로 빼요. 6파트는 자주 나는 오류, 7파트는 팀원이 레포를 받을 때와 비밀번호를 바꿀 때, 그리고 화면을 만드는 팀원이 볼 /docs를 다듬을 때예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T06:00:00Z"}, "lists": "js", "title": "파일 나누기와 설정", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
