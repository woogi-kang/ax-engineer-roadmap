# Slides of FastAPI 14강, part 5 to the recap, and slides/deck.json. Run through gen.py after slides1.py.
def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


def runs(rows):
    """alembic rows without the logger's name."""
    return [(k, l.replace("INFO  [alembic.runtime.migration] ", "").replace("INFO  [alembic.autogenerate.compare.tables] ", "").replace("INFO  [alembic.autogenerate.compare.columns] ", "")) for k, l in rows]


def errline(scene, nth, needle):
    return next(l for l in clean(SC[scene][nth]["out"]).split("\n") if needle in l and l.startswith("sqlalchemy"))


def mig_body(lines):
    """upgrade and downgrade of a migration file without the comments Alembic adds."""
    a = next(k for k, l in enumerate(lines) if l.startswith("def upgrade"))
    return [l for l in lines[a:] if '"""' not in l and "###" not in l]


# =====================================================================================================================
# Part 5
# =====================================================================================================================
P5 = "5. 주문에 요청 사항 더하기"
o = [sec("memo")] + head(P5, "클래스에 한 줄을 더하면, 변경 파일은 명령이 만들어요")
BT = F["bad/tables.py"]
i0 = next(k for k, l in enumerate(BT) if l.startswith("    qty:"))
e1 = PYED(96, 190, 1728, BT, i0, i0 + 3, 26)
o.append(e1.html())
o.append(e1.lsp(1, 3, 1, OR))
o.append(tag(e1.end(3) + 40, e1.cy(3), "얼음 빼 주세요 같은 요청 사항", lt(OR), 1, 25))
t1 = T(96, e1.top + e1.h + 20, 1728, runs(alem("rev2")), 24, attrs=fade(2))
o.append(t1.html())
o.append(t1.box(2, t1.find("Detected"), "added column 'orders.memo'", MIG))
AM = F["bad/add_memo.py"]
bl = mig_body(AM)
dr = next(l for l in AM if l.startswith("down_revision"))
e2 = PYED(96, t1.top + t1.h + 20, 1728, [], 1, 1, 23, lines=[dr, ""] + [x for l in bl if l for x in (["", l] if l.startswith("def downgrade") else [l])], fname="ace397a3e6e1_add_memo.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.boxw(3, 0, "'86887ad32c57'", MIG))
o.append(tag(e2.end(0) + 40, e2.cy(0), "앞 파일 뒤에 이어져요", lt(MIG), 3, 25))
o.append(e2.boxw(4, e2.find("add_column"), "nullable=False", RED))
W("memo", o, "이제 쇼핑몰이 주문마다 요청 사항을 받아요. tables.py의 OrderRow에 memo 한 줄을 더하고 revision --autogenerate를 쳐요. Alembic이 orders에 memo 열이 늘었다고 알아채고 파일을 만들었어요. ALTER TABLE을 직접 적지 않아도 돼요. 파일을 열어 읽어 봐요. down_revision에 첫 파일의 번호가 있어서 그 뒤에 이어져요. add_column은 ADD COLUMN과 같고, nullable=False는 NOT NULL이라는 뜻이에요. 내릴 때는 열을 지워요. 클래스에 적은 default는 파일에 나오지 않아요. 여기에 다음 장의 함정이 있어요. models.py의 OrderIn과 Order, orders.py에도 memo를 한 줄씩 더해요. 화면에서는 파일의 자동 주석과 INFO 준비 줄을 줄였어요." + ALEMN)

NN = SC["notnull"]
o = [sec("notnull")] + head(P5, "빈 표에서는 됐는데, 주문이 있는 표에서는 막혔어요")
t1 = T(96, 190, 1728, runs(alem("notnull")), 26)
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "주문이 0개라 통과", lt(GR), 1, 26))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", NN[1]["cmd"]), ("dim", "(위쪽 화면은 줄였어요)"), ("err", errline("notnull", 1, "NotNull"))] + runs(alem("notnull", 2)), 26, attrs=fade(2))
o.append(t2.html())
o.append(t2.box(2, 2 + len([1 for k, l in t2.lines if k == "werr"]) if "contains null values" not in t2.lines[2][1] else 2, "contains null values", RED))
o.append(t2.under(4, len(t2.lines) - 1, "86887ad32c57", MIG))
o.append(tag(t2.xs(len(t2.lines) - 1, t2.lines[-1][1]) + 40, t2.y(len(t2.lines) - 1), "번호는 그대로. 반만 바뀐 상태로 남지 않아요", lt(MIG), 4, 26))
yy = t2.top + t2.h + 34
o.append(table(96, yy, 1100, [("id", 160), ("qty", 160), ("status", 240), ("memo", 540)], [["1", "2", "접수", "무엇을 적죠?"], ["2", "1", "접수", "무엇을 적죠?"], ["3", "3", "접수", "무엇을 적죠?"]], 28, 66, attrs=fade(3), colors={(r, 3): RED for r in range(3)}))
o.append(note_box(1240, yy + 40, 584, "이미 있던 주문 3개에는 memo 값이 없어요. 비워 둘 수 없는 열인데 채울 값을 안 알려 줘서 거절했어요.", RED, 3, 29))
W("notnull", o, "같은 파일인데 orm_test에서는 되고 orm_demo에서는 NotNullViolation이 나요. 차이는 이미 들어 있는 주문이에요. 열을 더하는 순간 데이터베이스는 있던 줄 세 개의 memo에도 무언가를 넣어야 해요. NOT NULL이라 비워 둘 수 없고, 무엇을 넣을지는 아무도 알려 주지 않았어요. tables.py에 적은 default는 SQLAlchemy가 새 주문을 INSERT할 때만 쓰는 값이라 데이터베이스는 몰라요. 그래서 테스트용 DB만 보고 배포하면 서비스에서 처음 실패해요. 다행히 PostgreSQL은 표를 바꾸는 명령도 되돌릴 수 있어서, 실패하면 처음 상태로 돌아가요. current를 보면 번호가 첫 파일 그대로예요. MySQL은 표를 바꾸는 명령을 이렇게 되돌리지 못해요." + ALEMN)

o = [sec("default")] + head(P5, "있던 주문에 넣을 값을 server_default로 알려 줘요")
t1 = T(96, 190, 1728, runs(alem("down")), 25)
o.append(t1.html())
o.append(t1.under(1, 0, "downgrade -1", RED))
o.append(tag(t1.xs(0, t1.lines[0][1]) + 40, t1.y(0), "한 칸 내려요. 고친 파일로 다시 올리려고요", lt(RED), 1, 25))
gl = next(l for l in F["s204/migrations/versions/ace397a3e6e1_add_memo.py"] if "add_column" in l)
bl_ = next(l for l in AM if "add_column" in l)
y0 = t1.top + t1.h + 28
o.append(colhead(96, y0, "변경 파일 · 더하기 전과 뒤", MIG, 2))
e1 = PYED(96, y0 + 50, 1728, [], 1, 1, 27, lines=[bl_, gl], fname="ace397a3e6e1_add_memo.py", attrs=fade(2))
o.append(e1.html())
o.append(e1.tint(2, 0, 1, RED, 0.20))
o.append(e1.tint(2, 1, 1, GR, 0.20))
o.append(e1.boxw(3, 1, "server_default=''", GR))
y1 = e1.top + e1.h + 28
o.append(colhead(96, y1, "tables.py · 클래스도 같이 고쳐요", GR, 4))
ml = next(k for k, l in enumerate(TABLES) if l.startswith("    memo:"))
bm = next(l for l in BT if l.startswith("    memo:"))
e2 = PYED(96, y1 + 50, 1728, [], 1, 1, 27, lines=[bm, TABLES[ml]], attrs=fade(4))
o.append(e2.html())
o.append(e2.tint(4, 0, 1, RED, 0.20))
o.append(e2.tint(4, 1, 1, GR, 0.20))
o.append(e2.boxw(4, 1, 'server_default=""', GR))
o.append(why("파일만 고치면 클래스와 표가 달라져요. " + m("check") + "는 기본값의 차이를 알려 주지 않으니 둘을 함께 고쳐요.", 5))
W("default", o, "있던 줄에 넣을 값을 server_default로 적어 줘요. 여기서는 빈 글자예요. 먼저 orm_test에는 고치기 전 파일이 이미 들어가 있으니 downgrade -1로 한 칸 내려요. 그다음 변경 파일의 add_column 줄에 server_default를 더하고, tables.py에서는 default를 server_default로 바꿔요. 이제 데이터베이스가 빈 글자를 넣으니 default는 없어도 돼요. 아직 다른 사람에게 나누지 않은 파일이라 고쳐도 돼요. 이미 동료나 서비스에서 실행한 파일은 고치지 않고 새 파일을 더해요. Alembic은 기본값의 차이를 처음 설정에서는 비교하지 않아요. compare_server_default를 켜야 봐요. 그래서 둘을 손으로 함께 고쳐요. 빈 글자를 넣어도 되는지는 데이터마다 달라요. 어떤 열은 우선 NULL을 허락하고, 값을 채운 다음 NOT NULL로 바꾸는 세 단계로 나눠요. 화면에서는 두 파일의 앞뒤 줄을 나란히 놓으려고 두 줄만 실었어요." + ALEMN)

UB, RW, MM = SC["up_both"], SC["rows"], SC["memo"]
o = [sec("apply")] + head(P5, "두 데이터베이스가 같은 파일로 바뀌고, 주문 3개도 그대로예요")
t1 = T(96, 190, 1728, runs(alem("up_both")) + runs(alem("up_both", 1)) + [("cmd", RW[0]["cmd"])] + kinds(clean(RW[0]["out"])), 22)
o.append(t1.html())
i_ = t1.find("(3 rows)")
o.append(t1.box(1, i_, "(3 rows)", GR))
o.append(tag(t1.xs(i_, "(3 rows)") + 40, t1.y(i_), "있던 주문은 남고 memo는 빈 글자로 채워졌어요", lt(GR), 1, 25))
rows = [("cmd", MM[0]["cmd"]), ("out", clean(MM[0]["out"]))]
t2 = T(96, t1.top + t1.h + 22, 1728, rows, 23, "터미널 · 고객", attrs=fade(2), min_fs=23)
o.append(t2.html())
o.append(t2.mark(2, len(t2.lines) - 1, "얼음 빼 주세요", OR))
tl_ = [l for l in clean(SC["t24"][0]["out"]).split("\n") if l.strip()]
t3 = T(96, t2.top + t2.h + 22, 1728, [("cmd", "uv run pytest"), ("ok", tl_[-1].strip("= "))], 24, attrs=fade(3))
o.append(t3.html())
o.append(t3.box(3, 1, "24 passed", GR))
o.append(tag(t3.xs(1, t3.lines[1][1]) + 40, t3.y(1), "요청 사항 테스트가 하나 늘었어요", lt(GR), 3, 25))
W("apply", o, "고친 파일로 두 DB를 모두 올렸어요. 명령은 같고 앞의 DSN만 달라요. orm_demo의 주문 3개가 그대로 있고 memo 칸이 빈 글자로 채워졌어요. 처음 장면과 비교해 보세요. shop.sql을 다시 넣었을 때는 0개였어요. 새 주문에는 요청 사항이 들어가요. 테스트에는 memo를 보내고 그대로 돌아오는지 보는 것을 하나 더해서 24개가 됐어요. 코드가 memo를 읽기 전에 표부터 올려야 해요. 순서가 바뀌면 어떻게 되는지는 7파트에서 봐요. INFO 준비 줄은 줄였어요." + ALEMN + TESTN)

HI = SC["history"]
o = [sec("history")] + head(P5, "어떤 순서로 바뀌어 왔는지, 이 DB는 어디까지 왔는지 물어요")
X = [250, 890, 1614]
for k, (t_, s_, c_) in enumerate((("빈 DB", "base", GRAY), ("create tables", "86887ad32c57", MIG), ("add memo", "ace397a3e6e1 (head)", MIG))):
    o.append(nbox(X[k] - 154 if k == 0 else X[k] - 210, 220, 308 if k == 0 else 420, 120, t_, c_, s_, None, fs=32))
o.append(arrow(414, 256, 670, 256, GR, 1, 6, 20)); o.append(arrow(1110, 256, 1394, 256, GR, 1, 6, 20))
o.append(arrow(1394, 306, 1112, 306, RED, 1, 6, 20)); o.append(arrow(670, 306, 414, 306, RED, 1, 6, 20))
o.append(p(f"position:absolute;left:96px;top:364px;font-size:28px;font-weight:700;color:{GR}", "오른쪽으로 upgrade", fade(1)))
o.append(p(f"position:absolute;left:420px;top:364px;font-size:28px;font-weight:700;color:{RED}", "왼쪽으로 downgrade", fade(1)))
rows = runs(alem("history")) + runs(alem("history", 1)) + runs(alem("history", 2))
t1 = T(96, 430, 1728, rows, 28, attrs=fade(2))
o.append(t1.html())
for od, n_, tx, c_ in ((2, "alembic history", "파일이 이어진 순서. 위가 최근이에요", MIG), (3, "alembic current", "이 DB가 지금 있는 자리", OR), (4, "alembic check", "클래스에 아직 파일로 안 만든 변경이 있나요?", GR)):
    i_ = t1.find(n_)
    o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 50, t1.y(i_), tx, lt(c_), od, 27))
o.append(caption(t1.top + t1.h + 36, "migrations 폴더도 코드와 함께 커밋해요. 표가 바뀐 기록이 Git에 남아요", 5, size=34))
W("history", o, "변경 파일은 한 줄로 이어져 있고, DB마다 그 줄의 어디에 있는지가 달라요. upgrade는 오른쪽으로, downgrade는 왼쪽으로 가요. history는 파일이 이어진 순서를 보여 줘요. DB와 상관없이 폴더에 있는 파일 이야기예요. current는 이 DB가 어디까지 왔는지, check는 클래스에 아직 파일로 안 만든 변경이 남았는지 봐요. migrations 폴더는 tables.py와 같은 커밋에 넣어요. downgrade는 연습용 DB에서 파일을 고칠 때 편하지만, 서비스에서는 거의 쓰지 않아요. add memo를 내리면 고객이 적은 요청 사항이 열과 함께 사라져요. 되돌려야 하면 새 변경 파일을 하나 더 만드는 쪽이 안전해요. 위 그림은 설명용이에요." + ALEMN)

# =====================================================================================================================
# Part 6
# =====================================================================================================================
P6 = "6. 이름을 바꿀 때"
o = [sec("rename")] + head(P6, "memo를 request로 바꿨더니, 더하고 지우는 파일이 나왔어요")
e1 = PYED(96, 190, 1728, [], 1, 1, 26, lines=[TABLES[ml], TABLES[ml].replace("memo", "request", 1)])
o.append(e1.html())
o.append(e1.tint(1, 0, 1, RED, 0.20)); o.append(e1.tint(1, 1, 1, GR, 0.20))
t1 = T(96, e1.top + e1.h + 24, 1728, runs(alem("rename")), 25, attrs=fade(2))
o.append(t1.html())
rn = mig_body(F["bad/rename.py"])
e2 = PYED(96, t1.top + t1.h + 24, 1728, [], 1, 1, 26, lines=rn[:rn.index("def downgrade() -> None:")][:3], fname="94d4d23a9dfb_rename_memo.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.boxw(4, e2.find("drop_column"), "op.drop_column('orders', 'memo')", RED))
o.append(tag(e2.end(e2.find("drop_column")) + 40, e2.cy(e2.find("drop_column")), "요청 사항이 든 열을 지워요", lt(RED), 4, 26))
o.append(caption(e2.top + e2.h + 34, "Alembic은 앞뒤 모양만 비교해요. 이름을 바꿨는지, 지우고 새로 만들었는지는 몰라요", 5, size=33))
W("rename", o, "열 이름을 바꾸면 자동으로 만든 파일이 위험해져요. 요청 사항 열의 이름을 request로 고치고 파일을 만들었어요. request 열을 더하고 memo 열을 지우는 두 줄이 나왔어요. 이름만 바꾸고 싶었던 것인데, Alembic이 볼 수 있는 것은 전에는 memo가 있었고 지금은 request가 있다는 사실뿐이에요. Alembic 문서도 이름 바꾸기는 알아채지 못하고 더하기와 지우기로 나온다고 적었어요. 이대로 실행하면 어떻게 되는지 다음 장에서 봐요. orm_demo의 복사본에서 해 봤어요. 실습에서는 파일을 읽어 보기만 하고 지워요. INFO 준비 줄은 줄였어요." + ALEMN)

o = [sec("lost")] + head(P6, "그대로 실행하면 내용이 사라지고, alter_column이면 남아요")
al_ = next(l for l in F["good/rename.py"] if "alter_column" in l)
two = [l for l in rn[:3] if "column" in l]
def tbl_rows(scene):
    return [r for r in kinds(clean(SC[scene][0]["out"]))]
for k, (ti, c_, ls, sc_, od) in enumerate((("만들어진 그대로", RED, two, "rename_lost2", 1), ("고친 파일", GR, [al_], "rename_ok2", 2))):
    x = 96 + k * 880
    o.append(colhead(x, 190, ti, c_, od, 32))
    ed = PYED(x, 244, 848, [], 1, 1, 20, lines=[l.strip().replace(", sa.Column('request', sa.Text(), server_default='', nullable=False)", ", sa.Column('request', …)").replace("new_column_name=", "new_column_name=") for l in ls] + (["# 왼쪽의 두 줄을 이 한 줄로 바꿨어요"] if k else []), fname="upgrade()", attrs=fade(od), min_fs=18)
    o.append(ed.html())
    t_ = T(x, ed.top + ed.h + 24, 848, [("cmd", "… -c 'SELECT * FROM orders'")] + tbl_rows(sc_), 23, attrs=fade(od), title="orm_demo의 복사본")
    o.append(t_.html())
    for w_ in ("얼음 빼 주세요", "포장해 주세요"):
        if k:
            o.append(t_.mark(od, t_.find(w_), w_, GR))
    if not k:
        o.append(t_.box(od, t_.find("request"), "request", RED))
        tl0 = t_
yy = t_.top + t_.h + 34
o.append(note_box(96, yy, 848, "주문 4개는 남았지만 고객이 적은 말은 모두 빈 글자가 됐어요. 오류도 나지 않아요.", RED, 1, 30))
o.append(note_box(976, yy, 848, "이름만 바뀌고 내용은 그대로예요. 내리는 쪽도 이름을 되돌리는 한 줄로 고쳐요.", GR, 2, 30))
o.append(caption(yy + 130, "줄 수가 같아서 더 늦게 알아채요. 그래서 실행하기 전에 파일을 읽어요", 3, size=33))
W("lost", o, "만들어진 파일을 그대로 실행하면 요청 사항이 모두 빈 글자가 돼요. 오류도 없고 주문 수도 4개 그대로라, 고객이 얼음을 빼 달라고 한 것을 아무도 모른 채 지나가요. 2번 주문에는 견줘 보려고 요청 사항을 미리 적어 뒀어요. 오른쪽은 두 줄을 op.alter_column 한 줄로 바꾼 파일이에요. 이름만 바뀌고 내용은 남았어요. downgrade도 이름을 거꾸로 바꾸는 한 줄로 고쳐요. 두 결과는 같은 데이터를 담은 복사본 두 개에서 하나씩 실행해서 얻었어요. 서비스 중인 앱에서 이름을 바꾸면 옛 코드가 잠깐 memo를 찾다가 실패할 수 있어요. 이름은 꼭 필요할 때만 바꿔요. 왼쪽 파일은 화면에 맞추려고 괄호 안을 줄였고 psql 명령의 앞부분도 줄였어요." + ALEMN + PSQLN)

o = [sec("review")] + head(P6, "자동으로 만든 파일이 놓치는 것은 내가 채워요")
RV = [("표와 열을 더하고 지우기", "알아채요", "drop이 보이면 정말 지울 것인지 확인해요", GR), ("비워도 되는지 (nullable)", "알아채요", "있던 줄에 빈 값이 없는지 먼저 봐요", GR), ("이름 바꾸기", "더하기와 지우기로 나와요", "op.alter_column이나 op.rename_table로 고쳐요", RED),
      ("server_default", "처음 설정에서는 안 봐요", "파일과 클래스에 함께 적어요", RED), ("CHECK 조건", "처음 설정에서는 못 알아채요", "op.create_check_constraint를 직접 적어요", RED), ("있던 줄의 값 바꾸기", "하지 않아요", "op.execute로 UPDATE를 적어요", RED)]
o.append(table(96, 190, 1728, [("바꾼 것", 480), ("--autogenerate는", 520), ("내가 할 일", 728)], [[e(c) for c in r[:3]] for r in RV], 28, 94, attrs=STAGGER(1, 100), colors={(r, 1): RV[r][3] for r in range(6)}))
o.append(note_box(96, 880, 1728, b("자동으로 만든 파일은 초안이에요. ", MIG) + "읽고, 테스트용 DB에 먼저 올리고, 테스트를 돌린 다음 다른 DB에 올려요.", MIG, 2, 31))
W("review", o, "autogenerate가 잘하는 것과 못하는 것을 나눠 두면 읽을 곳이 정해져요. 표와 열이 생기고 없어지는 것, 비워도 되는지는 알아채요. 이름 바꾸기는 더하기와 지우기로 나오고, 기본값은 처음 설정에서는 비교하지 않아요. CHECK 조건을 새로 넣거나 바꾼 것도 알아채지 못해서 손으로 적어요. 이름을 붙인 CHECK가 생기고 없어지는 것은 설정을 더하면 찾아 주지만, 조건의 내용이 바뀐 것은 그래도 몰라요. 이미 들어 있는 값을 바꾸는 일은 아예 하지 않아요. AI에게 변경 파일을 맡겨도 확인할 곳은 같아요. drop이 있는지, 있던 줄은 어떻게 되는지를 봐요. 기준은 Alembic 1.20 문서의 Auto Generating Migrations이고 2026년 12월 30일에 확인했어요. CHECK와 기본값은 우리 문구에서도 바꿔 보고 check가 아무 말도 하지 않는 것을 봤어요.")

# =====================================================================================================================
# Part 7
# =====================================================================================================================
P7 = "7. 자주 나는 오류"
BH = SC["behind"][0]
o = [sec("e_behind")] + head(P7, "코드는 새것인데 표가 옛것이면 500이 나요")
hb = clean(BH["out"]).split("\n")
t1 = T(96, 190, 1728, [("cmd", BH["cmd"]), ("err", hb[0]), ("out", hb[-1])], 27, "터미널 · 고객")
o.append(t1.html())
sv = [clean(str(l)) for l in BH["server"]]
i_ = next(k for k, l in enumerate(sv) if l.startswith("psycopg.errors"))
t2 = S_(96, t1.top + t1.h + 26, 1728, ["(중간 화면은 줄였어요)"] + sv[i_:i_ + 3], 26, attrs=fade(1))
o.append(t2.html())
o.append(t2.box(2, 1, "column orders.memo does not exist", RED))
yy = t2.top + t2.h + 46
o.append(fix(yy, m("uv run alembic upgrade head", SRV) + "로 표를 올려요. 변경 파일을 아직 안 만들었으면 " + m("revision", SRV) + "부터 해요", 3))
o.append(note_box(96, yy + 90, 1728, "ORM은 클래스에 적힌 열을 모두 SELECT해요. 그래서 " + m("memo", OR) + "를 쓰지 않는 주소라도 orders를 읽으면 모두 실패해요.", OR, 4, 30))
o.append(caption(yy + 190, "Git에서 동료의 코드를 받은 다음에도 upgrade head를 쳐요", 5, size=34))
W("e_behind", o, "tables.py에 memo를 더하고 표를 안 올리면 주문을 읽는 모든 요청이 500이에요. 서버 터미널의 UndefinedColumn이 orders.memo가 없다고 알려 줘요. 13강에서 본 표와 코드가 어긋난 오류와 같은 종류예요. 이번에는 고치는 방법이 명령 한 줄이에요. 동료가 변경 파일을 더한 코드를 git pull origin main으로 받았을 때도 같은 오류가 나요. 코드를 받은 다음에는 uv sync와 alembic upgrade head를 함께 치는 습관을 들여요. 헤더와 긴 오류의 가운데는 줄였어요." + REALN)

TG, LO = SC["behind_rev"][0], SC["lost"][0]
o = [sec("e_target")] + head(P7, "Alembic이 거절할 때는 DB의 번호와 파일을 견줘요")
t1 = T(96, 190, 1728, runs(alem("behind_rev")), 27)
o.append(t1.html())
i_ = t1.find("FAILED")
o.append(t1.box(1, i_, "Target database is not up to date.", RED))
o.append(note_box(96, t1.top + t1.h + 26, 1728, "아직 실행하지 않은 파일이 있어요. 비교할 DB가 옛 모양이라 새 파일을 만들지 못해요.", RED, 1, 29))
o.append(p(f"position:absolute;left:96px;top:{t1.top + t1.h + 92}px;font-size:31px;font-weight:700;color:{SRV}", "고치기: 먼저 " + m("uv run alembic upgrade head", SRV) + "를 치고 다시 만들어요", rise(2)))
y1 = t1.top + t1.h + 178
t2 = T(96, y1, 1728, [("cmd", "uv run alembic current")] + runs(alem("lost"))[1:], 27, attrs=fade(3))
o.append(t2.html())
o.append(t2.box(3, t2.find("FAILED"), "Can't locate revision identified by '94d4d23a9dfb'", RED))
o.append(note_box(96, t2.top + t2.h + 26, 1728, "DB에는 그 번호까지 실행했다고 적혀 있는데, versions 폴더에 그 파일이 없어요. 실행한 파일을 지웠거나 동료의 파일을 아직 안 받았어요.", RED, 3, 29))
o.append(p(f"position:absolute;left:96px;top:{t2.top + t2.h + 98}px;font-size:31px;font-weight:700;color:{SRV}", "고치기: Git에서 그 파일을 되살려요. 지우려면 downgrade로 내린 다음 파일을 지워요", rise(4)))
W("e_target", o, "두 오류 모두 DB에 적힌 번호와 폴더의 파일이 어긋났다는 말이에요. 위는 폴더에 실행하지 않은 파일이 남아 있는데 새 파일을 만들려고 한 경우예요. upgrade head부터 하면 돼요. 아래는 반대예요. DB는 어떤 파일까지 실행했다고 적혀 있는데 그 파일이 폴더에 없어요. 실행한 파일을 지웠을 때 자주 나요. 파일을 지우고 싶으면 downgrade로 먼저 내리고 지워요. 순서를 바꾸면 내리는 방법이 적힌 파일이 없어서 내리지 못해요. 급하다고 alembic_version을 손으로 고치지 않아요. 표의 모양과 번호가 어긋나면 그 뒤로 계속 꼬여요. 다시 만들어도 되는 연습용 DB라면 지우고 처음부터 upgrade head를 하는 편이 빨라요. INFO 준비 줄은 줄였어요. 아래 화면은 복사본 DB에서 봤고 주소를 적은 부분은 뺐어요." + ALEMN)

NC = SC["nocommit"]
o = [sec("e_commit")] + head(P7, "commit을 빼먹으면 200이 오고, 표는 그대로예요")
a, z = fn_range(PRODUCTS, "def replace_product")
cl = [l for l in PRODUCTS[a - 1:z] if "commit" not in l and "refresh" not in l]
e1 = PYED(96, 190, 1728, [], 1, 1, 26, lines=cl, fname="products.py")
o.append(e1.html())
i_ = e1.find("return product")
o.append(tag(e1.end(i_) + 40, e1.cy(i_), "앞에 session.commit()이 없어요", lt(RED), 1, 26))
rows = []
for r in NC:
    rows += [("cmd", r["cmd"]), ("out", clean(r["out"]))]
t1 = T(96, e1.top + e1.h + 26, 1728, rows, 25, "터미널 · 고객", attrs=fade(2), min_fs=24)
o.append(t1.html())
h_ = [k for k, (kk, l) in enumerate(t1.lines) if '"price":5' in l and kk != "cmd"]
o.append(t1.box(2, h_[0], '"price":5800', OR))
o.append(tag(t1.xs(h_[0], t1.lines[h_[0]][1]) + 40, t1.y(h_[0]), "바뀐 것처럼 보여요", lt(OR), 2, 26))
o.append(t1.box(3, h_[1], '"price":5500', RED))
o.append(tag(t1.xs(h_[1], t1.lines[h_[1]][1]) + 40, t1.y(h_[1]), "다시 읽으면 옛 가격이에요", lt(RED), 3, 26))
o.append(fix(t1.top + t1.h + 40, m("session.commit()", SRV) + "을 넣어요. 테스트에서도 고친 다음 다시 읽어서 확인해요", 4))
W("e_commit", o, "commit을 빼먹은 코드는 오류 없이 틀려요. PUT의 응답은 5800이에요. 메모리에 있는 객체의 가격은 바뀌었으니까요. 그런데 표에는 저장하지 않아서 다시 읽으면 5500이에요. 요청이 끝나면 세션이 닫히면서 바꾸던 것을 버려요. 8강의 get_conn은 저절로 저장했기 때문에 옮겨 오면서 자주 빠뜨려요. PUT의 응답만 보는 테스트는 이 실수를 못 잡아요. 고친 다음 GET으로 다시 읽어 봐야 해요. 이 장면은 보여 주려고 두 줄을 지우고 돌린 거예요. 줄 번호는 다시 매겼어요." + REALN)

OV = SC["oldvenv"][1]
ov = [l for l in clean(OV["out"]).split("\n")]
o = [sec("e_venv")] + head(P7, "분명히 넣은 패키지가 없다고 하면, 어느 폴더의 것인지 봐요")
pth = next(l for l in ov if "shop-api/.venv" in l)
pth = pth.strip("│ ").strip()
last_ = next(l for l in reversed(ov) if l.startswith("ModuleNotFoundError"))
t1 = T(96, 190, 1728, [("cmd", UA["cmd"]), ("ok", " + sqlalchemy==" + PK["sqlalchemy"]), ("dim", "(다른 줄은 줄였어요)"), ("cmd", OV["cmd"]), ("dim", "(위쪽 화면은 줄였어요)"), ("out", pth), ("dim", "(중간 화면은 줄였어요)"), ("err", last_)], 26, "서버 터미널 · ~/shop-orm")
o.append(t1.html())
i_ = t1.find("shop-api/.venv")
o.append(t1.box(1, i_, "/Users/haneul/shop-api/.venv", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 40, t1.y(i_), "옛 폴더의 파이썬", lt(RED), 1, 26))
o.append(t1.box(1, t1.find("ModuleNotFoundError"), "No module named 'sqlalchemy'", RED))
yy = t1.top + t1.h + 50
o.append(fix(yy, m("rm -rf .venv", SRV) + "로 지우고 " + m("uv sync", SRV) + "로 다시 만들어요", 2))
o.append(note_box(96, yy + 90, 1728, "가상 환경은 언제든 지우고 다시 만들 수 있어요. 무엇을 넣을지는 " + m("pyproject.toml") + "과 " + m("uv.lock") + "에 적혀 있으니까요.", GR, 3, 30))
o.append(caption(yy + 180, "폴더를 옮기거나 이름을 바꾼 다음에도 똑같이 새로 만들어요", 4, size=34))
W("e_venv", o, "2파트에서 .venv를 지운 까닭이 이 화면이에요. 복사한 .venv를 그대로 두고 uv add를 하면 새 폴더에 잘 들어가요. 그런데 서버를 켜는 fastapi 명령의 첫 줄에는 옛 폴더의 파이썬이 적혀 있어서, 옛 폴더의 패키지만 찾아요. 오류에 나온 경로를 읽으면 바로 알 수 있어요. shop-orm에서 켰는데 shop-api의 .venv가 나와요. 폴더를 옮기거나 이름을 바꿨을 때도 같은 오류가 나요. 이 화면은 main.py 맨 위에 import sqlalchemy를 넣고 돌린 결과예요." + REALN)

# =====================================================================================================================
# Part 8
# =====================================================================================================================
P8 = "8. 함께 쓰고 배포할 때"
FR = SC["fresh"]
o = [sec("fresh")] + head(P8, "새 동료는 빈 데이터베이스에서 한 줄로 같은 표를 만들어요")
t1 = T(96, 190, 1728, [("cmd", "git pull origin main"), ("cmd", "uv sync"), ("cmd", "uv run alembic upgrade head")] + runs(alem("fresh"))[1:] + [("cmd", SC["fresh_dt"][0]["cmd"])] + [r for r in kinds(clean(SC["fresh_dt"][0]["out"]))[1:] if "rows)" not in r[1]], 26, "터미널 · 새 동료의 컴퓨터")
o.append(t1.html())
i_ = t1.find("Running upgrade")
o.append(t1.mark(1, i_, "create tables", MIG))
o.append(t1.mark(1, i_ + 1, "add memo", MIG))
o.append(tag(t1.xs(i_ + 1, t1.lines[i_ + 1][1]) + 40, t1.y(i_ + 1), "우리가 겪은 순서 그대로", lt(MIG), 1, 26))
yy = t1.top + t1.h + 40
o.append(table(96, yy, 1728, [("", 300), ("shop.sql 하나로 할 때", 700), ("변경 파일로 할 때", 728)], [["새 DB", "파일을 넣으면 돼요", "upgrade head"], ["쓰던 DB", "다시 넣으면 주문이 사라져요", "upgrade head. 남은 파일만 실행해요"]], 29, 78, attrs=STAGGER(2, 110), colors={(1, 1): RED, (0, 2): GR, (1, 2): GR}))
W("fresh", o, "새 동료의 DB는 비어 있어요. 코드를 받고 upgrade head를 치면 두 파일이 차례로 실행돼서 우리와 같은 표가 돼요. 이미 쓰던 DB에서는 같은 명령이 남은 파일만 실행해요. 상태가 달라도 치는 명령이 같아요. 그래서 다음부터 shop.sql은 표를 만드는 데 쓰지 않아요. 둘 다 고치면 언젠가 어긋나거든요. 처음에 넣을 상품처럼 데이터만 담은 파일은 따로 둬요. 두 사람이 같은 날 변경 파일을 하나씩 만들면 끝이 두 개가 돼서 upgrade head가 거절해요. alembic heads로 보고 alembic merge로 합치거나, 한쪽 파일을 다시 만들어요. 위 화면의 alembic 출력은 빈 DB orm_new에서 얻었고, git pull origin main과 uv sync는 순서를 보여 주려고 적었어요. pull이 Need to specify how to reconcile divergent branches로 멈추면 git config --global pull.rebase false를 한 번 치고 다시 받아요." + ALEMN + PSQLN)

o = [sec("deploy")] + head(P8, "배포할 때는 표를 먼저 올리고, 그다음 새 코드를 켜요")
ST_ = [("1", "백업", "서비스 DB를 따로 저장해요", GRAY), ("2", "alembic upgrade head", "한 번만 실행해요", MIG), ("3", "새 코드로 서버 켜기", "memo를 읽고 써요", GR)]
for k, (n_, t_, s_, c_) in enumerate(ST_):
    x = 96 + k * 600
    o.append(nbox(x, 230, 528, 190, f"{n_}. {t_}", c_, s_, k + 1, fs=32))
    if k:
        o.append(arrow(x - 66, 325, x - 10, 325, GRAY, k + 1, 6, 20))
o.append(note_box(96, 480, 830, b("2번이 먼저인 까닭") + "<br>열이 하나 더 있어도 옛 코드는 잘 돌아요. 반대로 새 코드가 먼저 켜지면 7파트의 500이 나요.", MIG, 4, 30))
o.append(note_box(990, 480, 834, b("서버를 켤 때마다 실행하지 않아요") + "<br>서버를 여러 대 켜면 같은 파일을 동시에 실행하려고 해요. 켜기 전에 따로 한 번만 해요.", OR, 4, 30))
o.append(table(96, 690, 1728, [("바꾸는 것", 520), ("안전한 순서", 1208)], [["열 더하기", "표를 올리고, 새 코드를 켜요. server_default가 있으면 옛 코드의 INSERT도 통과해요"], ["열 지우기", "그 열을 안 쓰는 코드를 먼저 켜고, 다음 배포에서 지워요"]], 28, 92, attrs=STAGGER(5, 110)))
W("deploy", o, "배포 순서는 표가 먼저, 코드가 나중이에요. memo 열이 생겨도 옛 코드는 그 열을 모르고 지나가요. INSERT에 memo가 없어도 server_default가 채워 줘요. 반대로 코드를 먼저 켜면 없는 열을 찾다가 500이 나요. 열을 지울 때는 거꾸로예요. 쓰지 않는 코드부터 켜고 나중에 지워요. FastAPI 공식 문서도 서비스에서는 앱을 켜기 전에 도는 별도의 스크립트로 변경 파일을 실행하라고 적었어요. 표가 크면 열을 바꾸는 동안 다른 요청이 기다릴 수 있으니, 고객이 적은 시간에 해요. 배포 자체는 19강과 클라우드 과목에서 배워요. 이 장은 설명이고 실제 서비스에 배포해 본 결과는 아니에요. FastAPI 문서는 SQL (Relational) Databases 쪽을 2026년 12월 30일에 확인했어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("UndefinedColumn … does not exist", "표를 아직 안 올렸어요", "alembic upgrade head"), ("DuplicateTable … already exists", "이미 표가 있는 DB예요", "check로 보고 alembic stamp head"),
       ("NotNullViolation … null values", "있던 줄에 넣을 값이 없어요", "server_default를 파일과 클래스에"), ("Target database is not up to date", "실행 안 한 파일이 있어요", "alembic upgrade head"),
       ("Can't locate revision", "실행한 파일이 폴더에 없어요", "Git에서 파일 되살리기"), ("200인데 저장이 안 돼요", "commit을 빼먹었어요", "session.commit()"),
       ("No module named 'sqlalchemy'", "복사한 .venv예요", "rm -rf .venv 다음 uv sync")]
o.append(table(96, 196, 1728, [("보이는 것", 660), ("원인", 480), ("해결", 588)], [[e(c) for c in r] for r in TRB], 26, 94, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 앞의 다섯은 표, 클래스, 변경 파일, DB의 번호 가운데 무엇이 뒤처졌는지의 문제예요. alembic current로 DB가 어디 있는지, alembic check로 클래스와 표가 같은지 보면 대부분 풀려요. commit을 빼먹은 것은 오류가 나지 않으니 테스트로 잡아요. 오류가 길게 나오면 맨 아래에서 위로 읽어요.")

o = [sec("recap")] + head(PW_, "클래스를 고치고, 파일을 만들고, 읽고, 올려요")
for k, (t_, s_, c_) in enumerate((("tables.py 고치기", "클래스에 한 줄", GR), ("revision", "--autogenerate -m", MIG), ("파일 읽기", "drop과 있던 줄 보기", RED), ("upgrade head", "테스트용 DB부터", OR))):
    x = 96 + k * 444
    o.append(nbox(x, 200, 396, 140, t_, c_, s_, k + 1, fs=30))
    if k:
        o.append(arrow(x - 44, 270, x - 6, 270, GRAY, k + 1, 6, 18))
RCP = [("상품 읽기", "conn.execute(\"SELECT …\")", "session.scalars(select(ProductRow))"), ("저장", "함수가 끝나면 저절로", "session.commit()"), ("표 바꾸기", "shop.sql 다시 넣기", "alembic upgrade head"), ("있던 주문", "모두 사라져요", "그대로 남아요"), ("테스트", "23개", "24개. 요청 사항까지")]
o.append(table(96, 390, 1728, [("", 380), ("13강", 620), ("14강", 728)], [[e(c) for c in r] for r in RCP], 27, 68, attrs=STAGGER(5, 80), colors={(r, 2): SRV for r in range(len(RCP))}, mono_cols=(1, 2)))
o.append(f'<div{rise(6)} style="position:absolute;left:96px;top:826px;width:1728px;height:140px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "users 표에 비워도 되는 phone 열을 더해 보세요. 이번에는 server_default가 없어도 될지 먼저 적어 보고 실행해요.") + '</div>')
W("recap", o, "표를 바꾸는 일이 네 단계로 정리됐어요. 클래스를 고치고, 파일을 만들고, 읽고, 테스트용 DB부터 올려요. 아래 표는 13강과 바뀐 곳이에요. 고객이 보는 주소와 응답은 그대로이고, 표를 바꿔도 주문이 남아요. 해 볼 거리는 phone 열이에요. 비워도 되는 열이면 있던 줄에 NULL이 들어갈 수 있으니 기본값이 필요한지 생각해 보세요. 다음 15강은 다시 ~/shop-api에서, 여러 요청이 한꺼번에 올 때를 다뤄요. 오늘 만든 ~/shop-orm은 지우지 말고 두었다가 견줘 보세요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "표를 다시 만들면 주문이 사라져요", "wipe", "plan"), ("Code", GR, "표를 파이썬 클래스로 적기", "copy", "session"),
         ("Search", OR, "SQL과 나란히 보기", "select", "when"), ("Archive", MIG, "표를 만드는 파일", "init", "stamp"),
         ("Star", CLI, "주문에 요청 사항 더하기", "memo", "history"), ("Tool", MAG, "이름을 바꿀 때", "rename", "review"),
         ("Activity", RED, "자주 나는 오류", "e_behind", "e_venv"), ("Lightbulb", TEAL, "함께 쓰고 배포할 때", "fresh", "deploy")]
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
    f.write("\n".join(t) + "\n<aside>" + e("표를 다시 만들었더니 주문이 사라지는 장면에서 시작해요. 2파트에서 표를 파이썬 클래스로 옮기고, 3파트에서 앞 강의의 SQL과 나란히 놓고 봐요. 4파트는 표를 만드는 첫 파일이에요. 5파트에서 주문이 들어 있는 표에 요청 사항 열을 더하다가 한 번 막히고, 6파트에서는 열 이름을 바꾸다가 내용이 사라지는 함정을 봐요. 7파트는 자주 나는 오류, 8파트는 동료와 함께 쓰거나 배포할 때의 순서예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "표 변경 기록과 ORM", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
