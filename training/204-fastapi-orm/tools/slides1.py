# Slides of FastAPI 14강, cover to part 4. Run through gen.py, which defines the helpers.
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


def colhead(x, y, text, color, order=None, size=28):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, fade(order) if order else "")


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 14강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:96px;font-weight:900;line-height:1.14;color:#F6F5F1">표 변경 기록과<br>ORM</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주문을 남긴 채로 표에 열을 더하고<br>SQL 대신 파이썬 클래스로 읽고 써요</p>']
for k, (t_, s_, c_) in enumerate((("tables.py", "표를 적은 파이썬 클래스", "#5BC48A"), ("add_memo.py", "표를 바꾸는 순서를 적은 파일", "#A48BF0"))):
    cov.append(nbox(1190, 210 + k * 250, 560, 150, t_, c_, s_, 2 + k, fill="#252C3A", subc="#C9D2E3"))
    cov.append(arrow(1470, 372 + k * 250, 1470, 448 + k * 250, "#8B95A8", 3 + k, 5, 20))
cov.append(cyl(1190, 710, 560, 190, "orders", "#E0A872", "주문 3개는 그대로, 열만 하나 늘어요", fade(4), fill="#252C3A", subc="#C9D2E3"))
W("cover", cov, "오늘은 주문을 지우지 않고 표를 바꿔요. 지금까지는 표가 바뀔 때마다 shop.sql을 다시 넣었고, 그때마다 상품과 주문이 처음으로 돌아갔어요. 표를 파이썬 클래스로 적어 두면, 바뀐 곳을 찾아 표를 바꾸는 파일을 만들어 주는 도구를 쓸 수 있어요. 클래스로 표를 다루는 도구가 SQLAlchemy이고, 표를 바꾸는 파일을 관리하는 도구가 Alembic이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1
# =====================================================================================================================
P1 = "1. 표를 다시 만들면 주문이 사라져요"
WI = SC["wipe"]
o = [sec("wipe")] + head(P1, "표를 바꾸려고 shop.sql을 다시 넣으면 주문이 모두 사라져요")
r1 = [("cmd", WI[1]["cmd"])] + kinds(clean(WI[1]["out"]))
t1 = T(96, 190, 1728, r1, 24, "터미널")
o.append(t1.html())
o.append(t1.box(1, t1.find("(3 rows)"), "(3 rows)", GR))
r2 = [("cmd", WI[2]["cmd"])] + kinds(clean(WI[2]["out"]))[:4] + [("dim", "(아래 3줄은 줄였어요)"), ("cmd", WI[3]["cmd"])] + kinds(clean(WI[3]["out"]))
t2 = T(96, t1.top + t1.h + 22, 1728, r2, 24, "터미널", attrs=fade(2))
o.append(t2.html())
o.append(t2.mark(2, t2.find("DROP TABLE"), "DROP TABLE", RED))
o.append(tag(t2.xs(t2.find("DROP TABLE"), "DROP TABLE") + 40, t2.y(t2.find("DROP TABLE")), "표를 지우고 새로 만들어요", lt(RED), 2, 26))
i_ = t2.find("(0 rows)")
o.append(t2.box(3, i_, "(0 rows)", RED))
o.append(tag(t2.xs(i_, "(0 rows)") + 40, t2.y(i_), "고객이 넣은 주문 3개가 없어졌어요", lt(RED), 3, 26))
W("wipe", o, "표를 바꾸려고 shop.sql을 다시 넣으면 주문이 모두 사라져요. shop.sql의 맨 위는 DROP TABLE 세 줄이라 표를 지우고 새로 만들어요. 연습할 때는 괜찮았지만 고객이 쓰는 쇼핑몰에서는 하면 안 되는 일이에요. 쇼핑몰에서 주문마다 요청 사항을 받기로 했다고 해 봐요. orders 표에 열이 하나 더 필요해요. 주문을 남긴 채로 열만 더할 방법을 오늘 찾아요. 여기서 넣은 shop.sql은 13강의 파일 그대로예요. 열을 더해서 넣어도 DROP TABLE은 똑같이 실행돼요. 이 장면은 오늘 새로 만드는 연습용 데이터베이스 orm_demo에서 했어요." + PSQLN)

AL = SC["alter"]
o = [sec("alter")] + head(P1, "ALTER TABLE은 주문을 남겨요. 그런데 한 곳에만 쳤어요")
t1 = T(96, 190, 1728, [("cmd", AL[0]["cmd"])] + kinds(clean(AL[0]["out"])) + [("cmd", AL[1]["cmd"])] + kinds(clean(AL[1]["out"])), 25, "터미널")
o.append(t1.html())
o.append(t1.under(1, 0, "ALTER TABLE orders ADD COLUMN memo", OR))
i_ = t1.find("(3 rows)")
o.append(tag(t1.xs(i_, "(3 rows)") + 40, t1.y(i_), "주문은 그대로, 열만 늘었어요", lt(GR), 1, 26))
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", AL[2]["cmd"])] + kinds(clean(AL[2]["out"])), 25, "터미널", attrs=fade(2))
o.append(t2.html())
o.append(t2.box(2, t2.find("does not exist"), 'column "memo" does not exist', RED))
o.append(tag(t2.xs(1, t2.lines[1][1]) + 40, t2.y(1), "테스트용 DB에는 열이 없어요", lt(RED), 2, 26))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 1728, b("손으로 친 명령은 어디에도 남지 않아요. ", RED) + "동료의 컴퓨터, 테스트용 DB, 서비스 서버의 DB에 누가 무엇을 쳤는지 알 수 없어요.", RED, 3, 32))
W("alter", o, "SQL 과목에서 배운 ALTER TABLE을 쓰면 주문을 남긴 채로 열을 더해요. 문제는 그다음이에요. 데이터베이스는 하나가 아니에요. 서버가 쓰는 것, 테스트가 쓰는 것, 동료 컴퓨터에 있는 것, 서비스 서버에 있는 것이 따로예요. 터미널에 한 번 치고 지나간 명령은 기록이 없어서, 어느 DB에 무엇을 했는지 곧 헷갈려요. 코드는 Git으로 바뀐 기록이 남는데 표는 그렇지 않은 거예요. 이 ALTER TABLE을 따라 쳤다면 orm.sql을 다시 넣고 다음으로 가요. 열이 남아 있으면 뒤에서 클래스와 표가 다르다고 나와요." + PSQLN)

o = [sec("plan")] + head(P1, "표를 바꾸는 순서도 코드처럼 파일로 남겨요")
for k, (x, t_, s_, c_) in enumerate(((96, "tables.py", "표를 파이썬 클래스로 적어요", GR), (700, "versions/", "표를 바꾸는 파일이 차례로 쌓여요", MIG))):
    o.append(nbox(x, 300, 460, 190, t_, c_, s_, k + 1, fs=38))
o.append(arrow(566, 395, 690, 395, GRAY, 2, 6, 22))
o.append(label(628, 350, "비교", GRAY, 2, 26, mono=False))
for k, (nm, s_) in enumerate((("orm_demo", "서버가 써요"), ("orm_test", "테스트가 써요"), ("동료와 서비스 DB", "나중에 생겨요"))):
    yy = 190 + k * 170
    o.append(cyl(1400, yy, 424, 144, nm, DB, s_, fade(3)))
    o.append(arrow(1170, 395, 1388, yy + 76, MIG, 3, 5, 20, wipe=True))
o.append(label(1262, 250, "같은 파일을 차례로", MIG, 3, 24, mono=False))
o.append(table(96, 730, 1728, [("오늘 쓰는 도구", 420), ("하는 일", 1308)], [[m("SQLAlchemy", GR), "표의 한 줄을 파이썬 객체 하나로 읽고 써요. 이런 도구를 ORM이라고 불러요"], [m("Alembic", MIG), "클래스와 실제 표를 비교해 변경 파일을 만들고, DB마다 어디까지 했는지 적어 둬요"]], 28, 82, attrs=STAGGER(4, 110)))
W("plan", o, "표를 바꾸는 명령을 파일로 적어 Git에 남기고, 모든 DB에 같은 순서로 실행하는 것이 오늘의 답이에요. 이런 파일을 마이그레이션이라고 불러요. 도구는 두 개예요. SQLAlchemy는 표를 파이썬 클래스로 적게 해 줘요. 표의 한 줄이 파이썬 객체 하나가 되는 도구를 ORM이라고 해요. Alembic은 그 클래스와 실제 표를 비교해서 바꿀 곳을 파일로 적어 주고, DB마다 어느 파일까지 실행했는지 기억해요. SQLAlchemy는 파이썬에서 가장 많이 쓰는 ORM이라 회사 코드에서도 자주 만나요. FastAPI 공식 문서의 예제는 SQLModel이라는 도구를 써요. SQLAlchemy 위에 Pydantic을 얹은 것이라, 세션과 select와 Alembic을 쓰는 방법은 오늘 배우는 것과 거의 같고 표를 적는 모양이 달라요. 설명용 그림이에요.")

# =====================================================================================================================
# Part 2
# =====================================================================================================================
P2 = "2. 표를 파이썬 클래스로 적기"
o = [sec("copy")] + head(P2, "쇼핑몰 API는 그대로 두고, 복사본에서 바꿔요")
for k, (f_, st_, c_, d1, d2, od) in enumerate((("~/shop-api", "SQL을 직접 써요. 15강도 여기서 이어 가요", GRAY, "shop_demo", "shop_test", 1), ("~/shop-orm", "오늘 바꾸는 복사본이에요", GR, "orm_demo", "orm_test", 2))):
    yy = 200 + k * 270
    o.append(nbox(96, yy, 620, 200, f_, c_, st_, od, fs=38))
    o.append(cyl(900, yy, 400, 200, d1, DB if k else GRAY, "서버가 써요", fade(od)))
    o.append(cyl(1424, yy, 400, 200, d2, DB if k else GRAY, "테스트가 써요", fade(od)))
    o.append(arrow(726, yy + 100, 870, yy + 100, c_, od, 6, 22))
o.append(box(3, 880, 450, 964, 240, OR, 5, 18))
o.append(table(96, 750, 1728, [("새 데이터베이스", 420), ("처음 넣는 것", 1308)], [[m("orm_demo", DB), "orm.sql. 표 3개에 상품 4개, haneul과 boss, haneul의 주문 3개가 들어 있어요"], [m("orm_test", DB), "아무것도 안 넣어요. 표가 하나도 없는 DB에서 시작해요"]], 28, 78, attrs=STAGGER(3, 110)))
W("copy", o, "~/shop-api는 고치지 않고, 폴더를 복사한 ~/shop-orm에서 오늘 일을 해요. 15강부터는 SQL을 직접 쓰는 ~/shop-api로 돌아가요. 데이터베이스도 따로 만들어요. 같은 표를 두 폴더가 함께 쓰면, 오늘 열을 더한 순간 앞 강의의 코드가 다르게 움직일 수 있어서예요. orm_demo에는 주문이 이미 들어 있는 쇼핑몰을, orm_test에는 빈 DB를 준비해요. 이미 쓰던 DB와 새 DB, 두 경우를 다 겪어 보려고 일부러 다르게 시작해요. 설명용 그림이에요.")

NV, UA = SC["newvenv"], SC["uv_add"][0]
o = [sec("setup")] + head(P2, "복사한 .venv는 지우고 새로 만든 다음, 두 패키지를 더해요")
OVH = SC["oldvenv"][0]
t0 = T(96, 190, 1728, [("cmd", OVH["cmd"]), ("out", clean(OVH["out"]))], 26)
o.append(t0.html())
o.append(t0.box(1, 1, "/Users/haneul/shop-api/.venv", RED))
o.append(tag(t0.xs(1, t0.lines[1][1]) + 40, t0.y(1), "복사했는데 옛 폴더를 가리켜요", lt(RED), 1, 27))
sy = [l for l in clean(NV[1]["out"]).split("\n") if l.strip()]
ul = [l for l in clean(UA["out"]).split("\n") if l.strip()]
t1 = T(96, t0.top + t0.h + 26, 1728, [("cmd", "cd ~/shop-orm"), ("cmd", "rm -rf .venv"), ("cmd", "uv sync")] + [("dim", l) for l in sy[1:2]] + [("dim", l) for l in sy if l.startswith("Installed")] + [("dim", "(아래 71줄은 줄였어요)"), ("cmd", UA["cmd"])] + [("ok" if l.startswith(" +") else "dim", l) for l in ul], 25, attrs=fade(2))
o.append(t1.html())
for nm, tx, c_ in (("sqlalchemy==", "표를 클래스로", GR), ("alembic==", "표 변경 파일", MIG)):
    i_ = t1.find(nm)
    o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), tx, lt(c_), 3, 25))
o.append(why(m(".venv") + " 안의 명령에는 만들 때의 폴더 주소가 적혀 있어요. 그래서 복사하지 않고 " + m("uv sync") + "로 다시 만들어요.", 4))
W("setup", o, "폴더를 복사하면 .venv도 따라오는데, 그 안의 명령은 옛 폴더를 가리켜요. .venv/bin/fastapi의 첫 줄을 보면 /Users/haneul/shop-api가 적혀 있어요. 이대로 새 패키지를 넣고 서버를 켜면 옛 폴더의 파이썬이 돌아서, 방금 넣은 sqlalchemy가 없다고 나와요. 이 오류는 7파트에서 다시 봐요. .venv를 지우고 uv sync를 치면 uv.lock에 적힌 그대로 새로 만들어 줘요. 그다음 sqlalchemy와 alembic을 더해요. 덱 화면의 파일 목록은 리눅스와 Mac의 폴더 모양이에요. Windows에서는 bin 대신 Scripts예요." + REALN)

SQL191 = F["s191/shop.sql"]
a_ = next(k for k, l in enumerate(SQL191) if l.startswith("CREATE TABLE products")) + 1
TRYL = F["try_orm.py"]
c0 = next(k for k, l in enumerate(TRYL) if l.startswith("class Base"))   # Base and ProductRow, up to price
o = [sec("class")] + head(P2, "CREATE TABLE의 한 줄이 클래스의 한 줄이 돼요")
e1 = PYED(96, 250, 800, SQL191, a_, a_ + 5, 26, fname="shop.sql", lang="SQL", folder="shop-api")
e2 = PYED(960, 250, 864, TRYL, c0 + 1, c0 + 10, 26, fname="try_orm.py")
o += [colhead(96, 196, "지금까지", DB), colhead(960, 196, "오늘", GR), e1.html(), e2.html()]
o.append(note_box(96, e1.top + e1.h + 36, 800, m("models.py", TEAL) + "의 Product는 JSON의 모양이고 값을 검사해요. " + m("ProductRow", GR) + "는 표의 모양이고 검사하지 않아요.", GR, 5, 28))
for od, l1, w1, l2, w2, c_ in ((1, 0, "products", 5, '"products"', OR), (2, 2, "name text NOT NULL", 8, "name: Mapped[str]", CLI), (3, 3, "price integer NOT NULL", 9, "price: Mapped[int]", MAG), (4, 1, "PRIMARY KEY", 7, "primary_key=True", MIG)):
    o.append(e1.boxw(od, l1, w1, c_))
    o.append(e2.boxw(od, l2, w2, c_))
yy = e2.top + e2.h + 30
o.append(table(96, yy, 1728, [("파이썬", 620), ("뜻", 1108)], [["class Base(DeclarativeBase)", "표 클래스의 부모예요. Base를 물려받은 클래스가 표로 등록돼요"], ["name: Mapped[str]", "비워 둘 수 없는 열이에요. Mapped[str | None]이라고 적으면 비워도 되는 열이 돼요"], ["mapped_column(…)", "기본 키나 외래 키처럼 더 적을 것이 있는 열에만 붙여요"]], 27, 72, attrs=STAGGER(5, 100), mono_cols=(0,)))
W("class", o, "표 하나가 클래스 하나, 열 하나가 속성 하나예요. 왼쪽은 shop.sql의 products 표이고 오른쪽은 같은 표를 SQLAlchemy로 적은 모양이에요. Base는 표 클래스들의 부모이고, 파일에 한 번만 적어요. 다음 장에서 전체를 봐요. Mapped 안의 파이썬 형식을 보고 SQLAlchemy가 열의 형식을 정해요. 5강부터 쓴 Pydantic 모델과 닮았지만 하는 일이 달라요. models.py의 Pydantic 모델은 고객과 주고받는 JSON의 모양이고 값을 검사해요. 이 클래스는 표의 모양이고 값을 검사하지 않아요. 클래스 이름을 ProductRow라고 지은 까닭은 models.py에 이미 응답용 Product가 있어서예요. Row는 표의 한 줄이라는 뜻이에요. id는 새 상품 객체를 만드는 순간에는 None이고, INSERT할 때 데이터베이스가 번호를 정해 줘요. 품절 열과 가격 검사는 두 장 뒤에 더해요. 여기서는 가장 작은 모양만 봐요.")

o = [sec("try")] + head(P2, "번호로 상품 하나를 꺼내면, SQL은 SQLAlchemy가 만들어 보내요")
e1 = PYED(96, 190, 1010, TRYL, 1, len(TRYL), 21, fname="try_orm.py")
o.append(e1.html())
tr = [l for l in clean(SC["try"][0]["out"]).split("\n") if l.strip()]
j = next(k for k, l in enumerate(tr) if "SELECT products.id" in l)
cut = lambda l: re.sub(r"^\S+ \S+ INFO sqlalchemy\.engine\.Engine ", "", l)
rows = [("cmd", SC["try"][0]["cmd"]), ("dim", f"(위 {j}줄은 줄였어요)")] + [("req", cut(l)) for l in tr[j:j + 3]] + [("dim", re.sub(r"\[.*?\]", "값", cut(tr[j + 3]))), ("ok", tr[j + 4]), ("dim", cut(tr[j + 5]))]
t1 = T(1130, 190, 694, rows, 22)
o.append(t1.html())
i_ = next(k for k, l in enumerate(TRYL) if "session.get" in l)
o.append(e1.lsp(1, i_, 1, OR))
o.append(t1.box(1, t1.find("WHERE"), "WHERE products.id", OR))
o.append(e1.lsp(2, i_ + 1, 1, GR))
o.append(t1.box(2, t1.find("스프링노트"), t1.lines[t1.find("스프링노트")][1], GR))
o.append(lspot_off(3))
yy = t1.top + t1.h + 40
o.append(note_box(1130, yy, 694, m("product.name", GR) + "처럼 점으로 읽어요. 앞에서는 " + m('product["name"]') + "으로 읽었어요.", GR, 2, 29))
o.append(note_box(1130, yy + 160, 694, m("echo=True", OR) + "를 적으면 보낸 SQL이 터미널에 나와요. 배울 때와 이상할 때만 켜요.", OR, 3, 29))
o.append(caption(yy + 330, "ORM을 써도 데이터베이스가 받는 것은 SQL이에요", 4, size=30, x=1130, w=694))
W("try", o, "session.get에 클래스와 번호를 주면 그 줄이 객체로 돌아와요. 오른쪽이 실제로 보낸 SQL이에요. 우리가 쓰던 SELECT와 WHERE가 그대로 있어요. 값 1은 SQL에 붙이지 않고 따로 보내요. 8강에서 %s로 하던 일을 SQLAlchemy가 대신해요. SQL 인젝션도 같은 방법으로 막혀요. ORM을 써도 데이터베이스가 받는 것은 SQL이에요. echo=True를 켜 두면 언제든 확인할 수 있어요. 화면에서는 줄마다 앞에 붙는 날짜와 이름을 줄였고, 위쪽의 접속 준비 줄도 줄였어요. 돌리기 전에 .env의 DSN부터 11쪽의 주소로 바꿔요. 13강의 주소를 그대로 두면 Could not parse SQLAlchemy URL이라는 오류가 나요. try_orm.py는 보고 나서 지워요." + REALN)

FT = F["first/tables.py"]
o = [sec("tables")] + head(P2, "shop.sql의 약속을 빠짐없이 옮기면 표가 똑같아져요")
n_ = next(k for k, l in enumerate(FT) if l.startswith("class UserRow")) - 2
e1 = PYED(96, 190, 1728, FT, 1, n_, 25)
o.append(e1.html())
for od, w_, tx, c_ in ((1, "CheckConstraint(\"price > 0\")", "CHECK (price > 0)", MAG), (2, "Identity(always=True)", "GENERATED ALWAYS AS IDENTITY", MIG), (3, "mapped_column(Text)", "text 형식. 안 적으면 varchar가 돼요", CLI)):
    i_ = e1.find(w_)
    o.append(e1.boxw(od, i_, w_, c_))
    o.append(tag(e1.end(i_) + (20 if od == 2 else 36), e1.cy(i_), tx, lt(c_), od, 23 if od == 2 else 25))
i_ = e1.find('"sold_out"')
o.append(e1.under(4, i_, '"sold_out"', OR))
o.append(e1.under(4, i_, 'server_default=text("false")', GR))
yy = e1.top + e1.h + 34
o.append(note_box(96, yy, 830, m("soldOut", OR) + "은 파이썬에서 쓰는 이름, " + m("sold_out", OR) + "은 표의 열 이름이에요. 이름을 이어 주면 응답 모델까지 그대로 통해요.", OR, 4, 28))
o.append(note_box(994, yy, 830, m("server_default", GR) + "는 데이터베이스가 넣는 값, " + m("default", GR) + "는 파이썬이 넣는 값이에요. 5파트에서 이 차이로 오류가 나요.", GR, 5, 28))
W("tables", o, "tables.py는 받아서 읽어 보는 파일이에요. 앞 장의 작은 클래스에 shop.sql의 약속을 더했어요. CHECK는 CheckConstraint, 자동 번호는 Identity, 글자 열은 Text예요. price처럼 더 적을 것이 없는 열은 Mapped[int]로 끝나요. Text를 안 적으면 SQLAlchemy는 글자 열을 varchar로 만들어요. 쓰는 데 문제는 없지만 shop.sql의 text와 달라져요. soldOut은 파이썬과 JSON에서 쓰는 이름이고 sold_out은 표의 이름이라, mapped_column의 맨 앞에 표의 이름을 적어 이어 줘요. 대문자 Text는 열의 형식이고, 소문자 text는 SQL 조각을 그대로 적을 때 쓰는 함수예요. server_default에 접수처럼 글자를 적으면 글자 값이 되고, false 같은 SQL의 말은 text로 감싸요. CheckConstraint 뒤의 쉼표는 빼면 안 돼요. (maxPrice,)처럼 하나만 든 튜플을 만드는 쉼표예요. users와 orders도 같은 방법이라 화면에는 products만 실었어요. 이 클래스로 만든 DB와 shop.sql로 만든 DB의 표 정의를 pg_dump로 뽑아 비교했더니 똑같았어요.")

DBN, DBO = F["s204/db.py"], F["s191/db.py"]
o = [sec("session")] + head(P2, "요청마다 접속 하나 대신, 세션 하나를 빌려줘요")
g0 = next(k for k, l in enumerate(DBO) if l.startswith("def get_conn"))
e1 = PYED(96, 250, 900, DBO, g0 + 1, g0 + 3, 24, fname="db.py", min_fs=18, folder="shop-api")
e2 = PYED(1030, 250, 794, DBN, 1, len(DBN), 26, fname="db.py")
o += [colhead(96, 196, "13강 · SQL을 직접", DB), colhead(1030, 196, "오늘 · db.py 전체", GR), e1.html(), e2.html()]
i_ = e2.find("create_engine(settings.dsn)")
o.append(e2.boxw(1, i_, "engine", OR))
o.append(e2.boxw(2, e2.find("Session(engine) as"), "Session(engine)", GR))
o.append(e2.boxw(2, e2.find("yield session"), "yield session", GR))
yy = e1.top + e1.h + 34
o.append(note_box(96, yy, 890, b("engine", OR) + "은 데이터베이스로 가는 길이에요. 서버가 켜질 때 하나만 만들고, 접속 몇 개를 열어 두고 돌려써요.", OR, 1, 28))
o.append(note_box(96, yy + 128, 890, b("Session", GR) + "은 요청 하나 동안의 작업대예요. 꺼낸 객체를 올려 두고, 바뀐 것을 모았다가 " + m("commit()", GR) + " 때 한꺼번에 보내요.", GR, 2, 28))
yy = e2.top + e2.h + 44
o.append(colhead(96, yy, ".env · 주소도 이렇게 바꿔요", CLI, 3))
e3 = PYED(96, yy + 52, 1728, [], 1, 1, 30, lines=["DSN=postgresql+psycopg://postgres:cafe1234@localhost:5432/orm_demo"], fname=".env", attrs=fade(3), lang="ENV")
o.append(e3.html())
o.append(e3.boxw(3, 0, "postgresql+psycopg", CLI))
o.append(e3.boxw(3, 0, "orm_demo", OR))
W("session", o, "db.py는 접속을 빌려주던 함수에서 세션을 빌려주는 함수로 바뀌어요. engine은 앱에 하나예요. 접속을 몇 개 열어 두고 돌려써서 요청마다 새로 접속하지 않아요. 접속을 돌려쓰는 이야기는 19강에서 자세히 해요. Session은 요청마다 새로 만드는 작업대예요. 꺼낸 객체를 지켜보다가 바뀐 속성만 SQL로 만들어 보내요. 8강의 get_conn은 함수가 끝나면 저절로 저장했는데, 세션은 commit을 불러야만 저장해요. .env의 DSN도 모양이 달라요. SQLAlchemy는 주소 하나로 적고, 앞의 postgresql+psycopg는 psycopg로 접속하라는 뜻이에요. 비밀번호에 @나 /가 있으면 주소가 깨지니 %40처럼 바꿔 적어요. FastAPI 공식 문서는 Annotated로 SessionDep이라는 이름을 만들어 쓰는데, 하는 일은 같아요. 앞 강의와 모양을 맞추려고 Depends를 그대로 썼어요.")

# =====================================================================================================================
# Part 3
# =====================================================================================================================
P3 = "3. SQL과 나란히 보기"
AP = SC["api"]


def body_of(code, head):
    """A function's lines below its def, one indent less, so both sides stay large enough to read."""
    a, z = fn_range(code, head)
    k = next(i for i in range(a - 1, z) if code[i].startswith("def ")) + 1
    return [l[4:] for l in code[k:z]]


def pair(sid, title, fn, scene_i, fs=(24, 24), y=190, log_fs=22, keep=None, title2="서버 터미널 · 실제로 보낸 SQL", order=1, split=(830, 864), clip=(None, None)):
    """The body of the old function on the left and the new one on the right, the SQL the server sent below."""
    out = [sec(sid)] + head(P3, title)
    ea = PYED(96, y, split[0], [], 1, 1, fs[0], lines=body_of(OLD_PRODUCTS, "def " + fn), fname=f"13강 · {fn}()", folder="shop-api", min_fs=clip[0] or 18, clip=bool(clip[0]))
    eb = PYED(96 + 1728 - split[1], y, split[1], [], 1, 1, fs[1], lines=body_of(PRODUCTS, "def " + fn), fname=f"오늘 · {fn}()", min_fs=clip[1] or 18, clip=bool(clip[1]))
    out += [ea.html(), eb.html()]
    rows = sqllog(AP[scene_i]["server"])
    if keep:
        rows = keep(rows)
    t = T(96, y + max(ea.h, eb.h) + 24, 1728, rows, log_fs, title2, attrs=fade(order), min_fs=17)
    out.append(t.html())
    return out, ea, eb, t


o, ea, eb, t1 = pair("select", "select는 SELECT, where는 WHERE예요", "read_products", 1, log_fs=25, split=(980, 724))
o.append(ea.boxw(2, ea.find("sql = "), "WHERE price <= %s", OR))
o.append(eb.boxw(2, eb.find("query.where"), "ProductRow.price <= maxPrice", OR))
o.append(t1.box(2, t1.find("WHERE"), "products.price <= %(price_1)s::INTEGER", OR))
o.append(eb.boxw(3, eb.find("session.scalars"), "session.scalars(query).all()", GR))
o.append(tag(eb.cx(eb.find("session.scalars"), eb.lines[eb.find("session.scalars")]) + 14, eb.cy(eb.find("session.scalars")), "이때 보내요", lt(GR), 3, 22))
yy = t1.top + t1.h + 36
o.append(note_box(96, yy, 830, "SQL이 두 벌이던 " + m("if") + "가 한 벌로 줄었어요. 조건이 있을 때만 " + m("where") + "를 덧붙여요.", OR, 4, 28))
o.append(note_box(960, yy, 864, "열 이름이 글자가 아니라 속성이라, 틀리게 적으면 SQL을 보내기 전에 파이썬이 알려 줘요.", GR, 4, 28))
W("select", o, "select(ProductRow)는 문장을 만들기만 하고, session.scalars에 넘겨야 실제로 보내요. scalars는 줄마다 ProductRow 객체 하나씩만 꺼내 달라는 말이에요. session.execute를 쓰면 객체가 한 칸짜리 줄에 담겨서 나와요. 왼쪽 13강 코드는 maxPrice가 있을 때와 없을 때의 SQL을 따로 적었어요. 오른쪽은 query를 만들어 두고 필요할 때 where를 덧붙여요. 조건이 셋, 넷으로 늘어나면 차이가 커져요. ProductRow.price <= maxPrice는 파이썬에서 바로 계산하는 비교가 아니라 WHERE 조건을 만드는 식이에요. .all()은 전부, .first()는 첫 줄 하나예요. 아래 창은 curl로 maxPrice=4800을 보냈을 때 서버가 보낸 SQL이에요. 코드는 함수의 안쪽만 실었고, 줄마다 앞에 붙는 날짜와 이름은 줄였어요." + REALN)

o = [sec("get")] + head(P3, "번호로 찾기는 session.get 한 줄이고, 없으면 None이에요")
a, z = fn_range(PRODUCTS, "def find_product")
e1 = PYED(96, 190, 1728, PRODUCTS, a, z, 28, fname="products.py")
o.append(e1.html())
o.append(e1.boxw(1, 1, "session.get(ProductRow, product_id)", OR))
o.append(tag(e1.end(1) + 40, e1.cy(1), "기본 키로 한 줄 찾기", lt(OR), 1, 27))
o.append(e1.boxw(2, 2, "product is None", RED))
a, z = fn_range(PRODUCTS, "def read_product(")
e2 = PYED(96, e1.top + e1.h + 24, 1728, PRODUCTS, a, z, 28, fname="products.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.boxw(4, 1, "-> Product", RESP))
o.append(tag(e2.end(1) + 40, e2.cy(1), "응답은 Product 모양으로 나가요", lt(RESP), 4, 25))
t1 = T(96, e2.top + e2.h + 24, 1728, [("cmd", AP[2]["cmd"])] + kinds(clean(AP[2]["out"])) + [("cmd", AP[3]["cmd"])] + no_headers(kinds(clean(AP[3]["out"]))), 26, "터미널 · 고객", attrs=fade(5))
t1 = T(96, e2.top + e2.h + 24, 1728, [r for r in t1.lines if r[1].strip()], 26, "터미널 · 고객", attrs=fade(5)); BOXES.pop(-2)
o.append(t1.html())
W("get", o, "session.get은 기본 키로 한 줄을 찾아 주고, 없으면 None을 돌려줘요. 404를 보내는 코드는 우리가 적어요. 보기, 고치기, 지우기 세 곳에서 똑같이 쓰니까 find_product라는 함수로 뺐어요. 앞에 밑줄이나 데코레이터가 없는 보통 함수예요. read_product는 ProductRow 객체를 그대로 돌려주는데, 반환 타입이 Product라서 FastAPI가 속성을 읽어 Product 모양의 JSON으로 바꿔요. 6강에서 배운 응답 모델이 여기서도 나갈 칸을 정해요. 그래서 반환 타입을 꼭 적어요. UserRow를 반환 타입 없이 돌려주면 password_hash까지 JSON에 그대로 나가는 것을 직접 확인했어요. 404 응답의 헤더는 줄였어요." + REALN)

o, ea, eb, t1 = pair("insert", "add로 올리고, commit으로 저장하고, refresh로 다시 읽어요", "create_product", 4, log_fs=22, clip=(20, None), split=(780, 924))
for od, w_, needle, c_ in ((1, "session.add(product)", None, GRAY), (2, "session.commit()", "INSERT INTO", OR), (3, "session.refresh(product)", "SELECT products.id", CLI)):
    o.append(eb.boxw(od + 1, eb.find(w_), w_, c_))
    if od == 1:
        o.append(tag(eb.end(eb.find(w_)) + 24, eb.cy(eb.find(w_)), "아직 안 보내요", lt(c_), 2, 23))
    if needle:
        i_ = t1.find(needle)
        o.append(t1.mark(od + 1, i_, needle, c_))
o.append(t1.box(3, t1.find("COMMIT"), "COMMIT", GR))
i_ = t1.find("201")
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "저장한 다음에 응답이 나가요", lt(GR), 5, 24))
o.append(note_box(96, t1.top + t1.h + 30, 1728, "저장이 실패하면 고객도 오류를 받아요. 8강의 방식은 응답을 먼저 보내서, 저장이 실패해도 201이 나갈 수 있었어요.", GR, 5, 28))
W("insert", o, "넣기는 세 단계예요. add는 세션에 올려 두기만 하고 SQL을 보내지 않아요. commit을 부르는 순간 INSERT와 COMMIT이 나가요. id는 INSERT의 RETURNING으로 이미 받았어요. commit을 하면 객체에 담아 둔 값이 비워져서, refresh로 그 줄을 다시 읽어요. 13강은 RETURNING으로 모든 칸을 한 번에 받았으니 SQL이 한 번 더 나가는 셈이에요. 로그의 ::VARCHAR는 값을 보낼 때 붙는 표시이고, 열의 형식은 그대로 text예요. 순서도 봐요. 로그에서 COMMIT이 201보다 먼저예요. 8강의 get_conn은 응답을 보낸 뒤에 저장이 끝나서, 저장이 실패해도 고객은 201을 받을 수 있었어요. 지금은 경로 함수 안에서 commit을 부르니 저장이 끝난 다음에 응답이 나가요. ProductRow는 Pydantic 모델이 아니라서 값을 검사하지 않아요. 검사는 body를 받을 때 ProductIn이 이미 했어요. 코드는 함수의 안쪽만 실었고, 로그인한 관리자를 찾는 SELECT와 날짜는 줄였어요." + REALN)

o, ea, eb, t1 = pair("update", "속성을 바꾸고 commit하면, 바뀐 열만 UPDATE해요", "replace_product", 5, log_fs=22, clip=(20, None),
                     keep=lambda rows: rows[:next(k for k, r in enumerate(rows) if r[1] == "COMMIT") + 1])
o.append(eb.tint(2, eb.find("product.name = "), 3, OR, 0.25))
i_ = t1.find("UPDATE products")
o.append(t1.box(3, i_, "SET price=%(price)s::INTEGER", OR))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "이름과 품절은 그대로라 안 보내요", lt(OR), 3, 24))
yy = t1.top + t1.h + 34
o.append(note_box(96, yy, 1728, "세션은 꺼냈을 때의 값을 기억해요. 가격만 5,500원에서 5,800원으로 달라져서 " + m("SET", OR) + "에는 " + m("price", OR) + " 하나만 있어요.", OR, 4, 29))
W("update", o, "고치기에는 UPDATE라는 말이 안 나와요. 표에서 꺼낸 객체의 속성에 새 값을 넣고 commit하면 돼요. 세션이 꺼냈을 때 값과 지금 값을 비교해서 달라진 열만 UPDATE로 만들어요. 요청에는 이름도 품절도 들어 있었지만 필통의 이름은 그대로라 SQL에는 가격만 있어요. 대신 고치기 전에 SELECT가 한 번 나가요. 13강은 UPDATE 한 번으로 끝냈어요. 한 번에 많은 줄을 고칠 때는 이 차이가 커져서, 그때는 SQL의 UPDATE를 직접 쓰는 편이 나아요. 관리자를 찾는 SELECT와 commit 다음의 refresh 부분, 날짜는 화면에서 줄였어요." + REALN)

o, ea, eb, t1 = pair("delete", "주문이 있는 상품을 지우면 IntegrityError가 나요", "delete_product", 6, log_fs=22, clip=(20, 20),
                     keep=lambda rows: [r for r in rows if not r[1].startswith("BEGIN")][-4:])
o.append(ea.boxw(2, ea.find("ForeignKeyViolation"), "psycopg.errors.ForeignKeyViolation", RED))
o.append(eb.boxw(2, eb.find("except IntegrityError"), "IntegrityError", RED))
o.append(eb.under(3, eb.find("session.commit()"), "session.commit()", OR))
o.append(tag(eb.end(eb.find("session.commit()")) + 26, eb.cy(eb.find("session.commit()")), "이 줄에서 DELETE가 나가요", lt(OR), 3, 22))
i_ = t1.find("ROLLBACK")
o.append(t1.box(4, i_, "ROLLBACK", RED))
o.append(tag(t1.xs(i_, "ROLLBACK") + 40, t1.y(i_), "지우지 않고 되돌렸어요", lt(RED), 4, 24))
yy = t1.top + t1.h + 34
o.append(note_box(96, yy, 1728, m("IntegrityError", RED) + "는 외래 키, 겹친 이름, NOT NULL, CHECK처럼 표의 약속을 어긴 오류를 모두 묶은 이름이에요.", RED, 5, 29))
W("delete", o, "스프링노트에는 주문이 있어서 데이터베이스가 지우지 못하게 해요. 8강에서는 psycopg의 ForeignKeyViolation을 잡았는데, SQLAlchemy는 그 오류를 IntegrityError로 감싸서 보내요. try로 감싸는 줄도 달라졌어요. delete는 세션에 표시만 하고, DELETE가 실제로 나가는 곳은 commit이에요. 그래서 commit을 try 안에 넣어요. IntegrityError는 여러 오류를 묶은 이름이라, 한 함수에서 두 가지가 날 수 있으면 e.orig로 원래 오류를 보고 나눠요. 지금은 외래 키 하나뿐이라 그대로 써요. 화면은 DELETE /products/1을 보냈을 때예요. 관리자와 상품을 찾는 SELECT 두 개와 날짜는 줄였어요." + REALN)

o = [sec("when")] + head(P3, "ORM이 SQL보다 나은 자리와 아닌 자리가 있어요")
WH = [("한 줄을 찾고, 넣고, 고치기", "짧고 안전해요. 객체로 다뤄요", "열 이름과 %s를 매번 적어요", 1), ("조건이 붙었다 빠지는 목록", "where를 덧붙이면 돼요", "글자를 이어 붙여야 해요", 1),
      ("표가 바뀔 때", "클래스를 고치면 변경 파일을 만들어 줘요", "ALTER TABLE을 직접 적어요", 1), ("상품별 매출 합계 같은 집계", "되지만 읽기 어려워져요", "GROUP BY가 더 잘 읽혀요", 2),
      ("많은 줄을 한꺼번에 고치기", "한 줄씩 꺼내면 SQL이 많아져요", "UPDATE 한 번이에요", 2), ("배울 것", "SQL도 알고 ORM도 알아야 해요", "SQL만 알면 돼요", 2)]
o.append(table(96, 190, 1728, [("하는 일", 560), ("SQLAlchemy (ORM)", 600), ("SQL 직접", 568)], [[e(c) for c in r[:3]] for r in WH], 28, 92, attrs=STAGGER(1, 100), colors={(r, WH[r][3]): GR for r in range(6)}))
o.append(note_box(96, 860, 1728, b("한 앱에서 섞어 써도 돼요. ", GR) + "세션에서 " + m('session.execute(text("SELECT …"))') + "로 SQL을 그대로 보낼 수 있어요. 쇼핑몰 정도의 앱이면 둘 중 무엇을 골라도 괜찮아요.", GR, 2, 30))
W("when", o, "ORM은 SQL을 몰라도 되게 해 주는 도구가 아니에요. 한 줄씩 다루는 일과 조건이 바뀌는 목록은 ORM이 편하고, 집계나 한꺼번에 고치기는 SQL이 나아요. 느릴 때 무엇이 나가는지 보려면 결국 SQL을 읽어야 해요. 그래서 이 과목은 SQL을 먼저 배우고 ORM을 나중에 배워요. 회사에서는 이미 고른 방식을 따르면 돼요. 표의 초록 글씨는 그 일에 더 어울리는 쪽이에요. 의견이 갈리는 부분이라, 여러 프로젝트를 겪으며 스스로 판단해도 좋아요. orders.py와 auth.py도 같은 방법으로 바꿔요. orders.py는 실습에서 직접 고치고 auth.py는 받아요. 성능 이야기는 재지 않은 설명이에요.")

# =====================================================================================================================
# Part 4
# =====================================================================================================================
P4 = "4. 표를 만드는 파일"
o = [sec("init")] + head(P4, "alembic init이 폴더를 만들고, env.py만 우리 것으로 바꿔요")
t1 = T(96, 190, 620, [("cmd", SC["init"][0]["cmd"])], 25)
o.append(t1.html())
FL = [("alembic.ini", "Alembic의 설정이에요. 그대로 둬요", GRAY), ("migrations/env.py", "어느 DB와 어느 클래스를 볼지 적어요", OR), ("migrations/script.py.mako", "새 파일의 틀이에요. 그대로 둬요", GRAY), ("migrations/versions/", "변경 파일이 쌓이는 곳이에요. 아직 비었어요", MIG)]
yy = t1.top + t1.h + 30
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:{yy}px;width:620px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:138px;display:flex;flex-direction:column;justify-content:center;gap:6px;border-top:2px solid {LINE}">' + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(n)) + p(f"font-size:27px;color:{INK};word-break:keep-all", d) + '</div>' for n, d, c in FL) + '</div>')
EN = F["s204/migrations/env.py"]
e1 = PYED(760, 190, 1064, EN, 1, len(EN), 24, fname="env.py", attrs=fade(2))
o.append(e1.html())
o.append(e1.boxw(3, e1.find("import tables"), "import tables", GR))
o.append(e1.boxw(3, e1.find("from db"), "from db import engine", OR))
o.append(e1.under(4, e1.find("tables.Base.metadata"), "tables.Base.metadata", GR))
yy = e1.top + e1.h + 28
o.append(note_box(760, yy, 1064, "서버와 같은 " + m("engine", OR) + "을 써서 " + m(".env") + "의 주소 하나만 맞으면 돼요. " + m("alembic.ini") + "에 비밀번호를 적지 않아요.", OR, 4, 28))
W("init", o, "alembic init migrations를 치면 설정 파일 하나와 migrations 폴더가 생겨요. 고칠 파일은 env.py 하나예요. 처음 들어 있는 80줄쯤을 오른쪽 내용으로 바꿔요. 실습에서는 받은 파일로 덮어써요. import tables가 있어야 표 클래스가 Base에 등록돼요. 등록된 클래스가 없으면 Alembic은 클래스 쪽에 표가 하나도 없다고 보고, 있는 표를 지우자는 파일을 만들어요. 접속은 db.py의 engine을 그대로 써요. 원래는 alembic.ini의 sqlalchemy.url에 주소를 적는데, 그 파일은 Git에 올라가니 비밀번호를 적지 않아요. ini 파일에서는 % 기호도 따로 처리해야 해서 번거로워요. 그 줄은 예시 주소가 적힌 채로 두어도 쓰지 않아요. SQL만 뽑아 보는 --sql 기능은 이 짧은 env.py에서 뺐어요. 파일을 만들었다는 화면은 줄였어요." + ALEMN)

o = [sec("rev1")] + head(P4, "빈 데이터베이스와 비교하면, 표 3개를 만드는 파일이 나와요")
CK = alem("check")
t1 = T(96, 190, 1728, CK, 28)
o.append(t1.html())
o.append(tag(t1.xs(len(t1.lines) - 1, t1.lines[-1][1]) + 40, t1.y(len(t1.lines) - 1), "orm_demo의 표와 클래스가 똑같아요", lt(GR), 1, 26))
R1 = alem("rev1")
rows = [("cmd", "TEST_DSN=postgresql+psycopg://postgres:cafe1234@localhost:5432/orm_test")] + [(k, re.sub(r"^INFO  \[alembic\.autogenerate\.compare\.tables\] ", "", l)) for k, l in R1]
t2 = T(96, t1.top + t1.h + 30, 1728, rows, 28, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(3, 1, "DSN=$TEST_DSN", OR))
o.append(t2.under(4, 1, "--autogenerate", MIG))
i_ = t2.find("Detected added table 'products'")
o.append(tag(t2.xs(i_, t2.lines[i_][1]) + 60, t2.y(i_ + 1), "클래스에는 있고 orm_test에는 없는 표", lt(MIG), 4, 26))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 830, "앞에 " + m("DSN=…", OR) + "을 붙이면 그 명령 한 번만 다른 DB를 봐요. 11강에서 배운 대로 환경 변수가 " + m(".env") + "를 이겨요.", OR, 3, 29))
o.append(note_box(960, yy, 864, "따옴표 안의 " + m("create tables", MIG) + "는 파일 이름에 붙어요. 무엇을 바꾸는지 짧은 영어로 적어요.", MIG, 4, 29))
W("rev1", o, "alembic check는 클래스와 실제 표가 같은지 비교해 줘요. orm_demo는 다를 것이 없다고 나와요. 클래스를 shop.sql대로 잘 적었다는 확인이에요. 첫 파일은 표가 없는 orm_test와 비교해서 만들어요. 지금 orm_demo와 비교하면 다른 곳이 없어서 빈 파일이 나와요. revision은 변경 파일 하나를 만들라는 말이고, --autogenerate는 비교해서 내용을 채우라는 말이에요. 이 명령은 파일만 만들어요. 표는 아직 바뀌지 않았어요. TEST_DSN은 이 터미널에서만 쓰는 이름이라 새로 열면 다시 적어요. INFO로 시작하는 준비 줄은 줄였어요. 남은 줄도 앞의 INFO와 대괄호는 뺐어요. 여러분 화면에는 함께 보여요." + ALEMN)

M1 = F["s204/migrations/versions/86887ad32c57_create_tables.py"]
o = [sec("file")] + head(P4, "실행하기 전에 파일을 읽어요. 올리기와 내리기가 짝이에요")
g = lambda s_: next(k for k, l in enumerate(M1) if l.startswith(s_))
u0, d0 = g("def upgrade"), g("def downgrade")
ls = M1[g("revision:"):g("revision:") + 2] + [""] + [M1[u0]] + M1[u0 + 3:u0 + 11] + ["    # users와 orders도 같은 모양이에요", ""] + [M1[d0]] + M1[d0 + 3:d0 + 6]
e1 = PYED(96, 190, 1728, [], 1, 1, 24, lines=ls, fname="86887ad32c57_create_tables.py", min_fs=20)
o.append(e1.html())
i_ = e1.find("revision: str")
o.append(e1.boxw(1, i_, "'86887ad32c57'", MIG))
o.append(tag(e1.end(i_) + 40, e1.cy(i_), "이 파일의 번호. 만들 때마다 달라요", lt(MIG), 1, 25))
o.append(e1.boxw(1, i_ + 1, "= None", MIG))
o.append(tag(e1.end(i_ + 1) + 40, e1.cy(i_ + 1), "바로 앞 파일의 번호. 첫 파일이라 없어요", lt(MIG), 1, 25))
i_ = e1.find("def upgrade")
o.append(e1.under(2, i_, "upgrade", GR))
o.append(tag(e1.end(i_) + 40, e1.cy(i_), "올릴 때: 표를 만들어요", lt(GR), 2, 25))
i_ = e1.find("def downgrade")
o.append(e1.under(3, i_, "downgrade", RED))
o.append(tag(e1.end(i_) + 40, e1.cy(i_), "내릴 때: 거꾸로 지워요. 안에 든 줄도 사라져요", lt(RED), 3, 25))
W("file", o, "만들어진 파일은 실행하기 전에 사람이 읽어요. 자동으로 만든 파일은 초안이에요. Alembic 문서도 만들어진 내용을 늘 손으로 확인하고 고쳐야 한다고 적었어요. revision은 이 파일의 번호이고 down_revision은 바로 앞 파일의 번호예요. 이 두 줄로 파일들이 한 줄로 이어져요. 번호는 무작위라 여러분의 화면과 달라요. upgrade에는 op.create_table이 표마다 하나씩 있어요. shop.sql의 CREATE TABLE과 한 줄씩 견줘 보세요. orders를 맨 나중에 만들고 맨 먼저 지우는 까닭은 products와 users를 가리키는 외래 키 때문이에요. 화면은 users와 orders 부분, 파일 위쪽의 import와 자동으로 붙은 주석을 줄인 모양이고 줄 번호도 다시 매겼어요. Alembic 문서는 2026년 12월 30일에 확인했어요.")

DT = SC["dt"]
o = [sec("empty")] + head(P4, "빈 데이터베이스는 upgrade head 한 줄로 표가 다 생겨요")
rows = alem("up_test")
rows = [(k, l.replace("INFO  [alembic.runtime.migration] ", "")) for k, l in rows]
t1 = T(96, 190, 1728, rows + [("cmd", DT[0]["cmd"])] + [r for r in kinds(clean(DT[0]["out"]))[1:] if "rows)" not in r[1]] + [("cmd", DT[1]["cmd"])] + [r for r in kinds(clean(DT[1]["out"])) if "row)" not in r[1]], 23)
o.append(t1.html())
o.append(t1.under(1, 0, "upgrade head", MIG))
o.append(tag(t1.xs(0, t1.lines[0][1]) + 40, t1.y(0), "맨 끝 파일까지 차례로 실행", lt(MIG), 1, 25))
i_ = t1.find("alembic_version |")
o.append(t1.box(2, i_, "alembic_version", OR))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 60, t1.y(i_), "Alembic이 만든 표. 어디까지 했는지 적어 둬요", lt(OR), 2, 25))
o.append(t1.box(3, len(t1.lines) - 1, "86887ad32c57", OR))
tl_ = [l for l in clean(SC["t23"][0]["out"]).split("\n") if l.strip()]
t2 = T(96, t1.top + t1.h + 20, 1728, [("cmd", DT[2]["cmd"]), ("out", clean(DT[2]["out"])), ("cmd", "uv run pytest"), ("ok", tl_[-1].strip("= "))], 23, attrs=fade(4))
o.append(t2.html())
o.append(t2.box(4, 3, "23 passed", GR))
o.append(tag(t2.xs(3, t2.lines[3][1]) + 40, t2.y(3), "13강의 테스트가 ORM 코드에서도 그대로 통과해요", lt(GR), 4, 25))
W("empty", o, "upgrade head는 아직 실행하지 않은 파일을 맨 끝까지 차례로 실행하라는 말이에요. head는 맨 끝 파일이에요. 표 네 개가 생겼는데 셋은 우리 표이고 하나는 alembic_version이에요. 그 안에는 마지막으로 실행한 파일의 번호 한 줄이 들어 있어요. 다음에 upgrade를 치면 이 번호 뒤의 파일만 실행해요. 변경 파일은 표만 만들고 상품은 넣지 않으니, 테스트가 쓰는 상품 4개는 products.sql로 넣어요. pytest를 돌리면 13강 테스트 23개가 그대로 통과해요. 테스트는 주소와 응답만 보니까, 안쪽 코드가 SQL에서 ORM으로 바뀐 것을 몰라요. 코드를 크게 바꿀 때 테스트가 이렇게 도와줘요." + ALEMN + TESTN)

DU, ST = SC["dup"][0], SC["stamp"]
o = [sec("stamp")] + head(P4, "이미 표가 있는 DB에는 실행하지 말고, 했다고 적어만 둬요")
du = clean(DU["out"]).split("\n")
el = next(l for l in du if "DuplicateTable" in l and l.startswith("sqlalchemy"))
t1 = T(96, 190, 1728, [("cmd", DU["cmd"]), ("dim", "(위쪽 화면은 줄였어요)"), ("err", el)], 25)
o.append(t1.html())
o.append(t1.box(1, t1.find("already exists"), 'relation "products" already exists', RED))
o.append(note_box(96, t1.top + t1.h + 30, 1728, m("orm_demo") + "의 표는 " + m("orm.sql") + "로 이미 만들었어요. Alembic은 그것을 모르고 처음부터 만들려고 했어요.", RED, 1, 30))
rows = [(k, l.replace("INFO  [alembic.runtime.migration] ", "")) for k, l in alem("stamp") + alem("stamp", 1)]
t2 = T(96, t1.top + t1.h + 120, 1728, rows, 27, attrs=fade(2))
o.append(t2.html())
o.append(t2.under(2, 0, "stamp head", MIG))
o.append(tag(t2.xs(0, t2.lines[0][1]) + 50, t2.y(0), "표는 건드리지 않고 번호만 적어요", lt(MIG), 2, 27))
i_ = t2.find("(head)")
o.append(t2.box(3, i_, "(head)", GR))
o.append(tag(t2.xs(i_, t2.lines[i_][1]) + 40, t2.y(i_), "맨 끝까지 한 것으로 돼 있어요", lt(GR), 3, 27))
yy = t2.top + t2.h + 44
o.append(table(96, yy, 1728, [("DB의 상태", 620), ("쓸 명령", 460), ("하는 일", 648)], [["표가 하나도 없어요 (orm_test)", "alembic upgrade head", "파일을 차례로 실행하고 번호를 적어요"], ["표가 이미 있고 클래스와 같아요 (orm_demo)", "alembic stamp head", "번호만 적어요. 먼저 check로 같은지 봐요"]], 28, 82, attrs=STAGGER(4, 110), mono_cols=(1,), colors={(0, 1): MIG, (1, 1): MIG}))
W("stamp", o, "쓰던 DB에 Alembic을 처음 들일 때는 stamp를 써요. orm_demo에서 upgrade head를 치면 products 표가 이미 있다는 오류가 나요. 표는 그대로이고 주문도 무사해요. 실패하면 하던 일을 되돌리기 때문이에요. stamp head는 파일을 실행하지 않고 alembic_version에 번호만 적어요. 이제 orm_demo도 첫 파일까지 한 상태가 됐어요. stamp는 확인 없이 적기만 하니, 클래스와 표가 정말 같은지 check로 먼저 봐요. 앞 장에서 이미 봤어요. 이제 두 DB가 같은 자리에서 출발해요. INFO로 시작하는 준비 줄과 긴 오류의 위쪽은 줄였어요." + ALEMN)
