# Slides of deck 114, part 4 to the end, toc and deck.json. Run through gen.py after slides.py.

def cell(*parts):
    """A table cell: plain text pieces and ('code', s) pieces."""
    out = []
    for x in parts:
        if isinstance(x, tuple):
            out.append(f'<span style="font-family:{MONO};font-size:0.88em;color:{x[2] if len(x) > 2 else INK}">{e(x[1])}</span>')
        else:
            out.append(e(x))
    return "".join(out)


# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "Next.js 19강의 파일 저장과 2강의 Postgres 저장을 함수별로 비교해요")
ROWS = [[cell("getMenus"), cell(("c", "readFile"), " 후 ", ("c", "JSON.parse")), cell(("c", "select … order by id", DATC), " 후 ", ("c", "toMenu"))],
        [cell("addMenu"), cell("전체를 읽고 ", ("c", "Math.max"), "로 id를 정해 파일을 다시 써요"), cell(("c", "insert … values ($1, $2)", DATC), ", id는 DB가 매겨요")],
        [cell("toggleMenuSoldOut"), cell(("c", "find"), "로 찾아 뒤집고 파일을 다시 써요"), cell(("c", "update … where id = $1", DATC), " 한 문장")],
        [cell("두 사람이 동시에 추가"), cell("늦게 쓴 쪽이 앞의 추가를 덮을 수 있어요"), cell("DB가 한 줄씩 차례로 넣어요")],
        [cell("서버가 여러 대"), cell("서버마다 파일이 따로예요"), cell("모두 같은 표를 봐요")],
        [cell("품절 이름"), cell(("c", "soldOut"), " 하나"), cell("DB는 ", ("c", "sold_out"), ", 앱은 ", ("c", "soldOut"))]]
o.append(table(96, 200, [("", 400), ("Next.js 19강 · data/menus.json", 620), ("2강 · Supabase Postgres", 708)], ROWS, 26, 104, colors={0: INK}))
W("cmp1", o, "함수 세 개를 나란히 놓았어요. 이름과 하는 일은 같고 방법만 달라요. getMenus는 파일을 읽어 JSON.parse하던 것을 select로 바꾸고 toMenu로 옮겨 담아요. addMenu는 전체를 읽고 가장 큰 id에 1을 더해 파일을 다시 쓰던 것을 insert 한 문장으로 바꿨고, id는 DB가 매겨요. toggleMenuSoldOut도 update 한 문장이에요. 차이는 아래 세 줄에서 커져요. 파일 방식은 두 사람이 거의 동시에 추가하면 둘 다 같은 파일을 읽고 각자 다시 써서 먼저 쓴 메뉴가 사라질 수 있어요. 데이터베이스는 이런 동시 요청을 차례로 처리해요. 서버가 여러 대여도 모두 같은 표를 봐요. 대신 SQL 이름과 앱 이름이 달라서 toMenu로 옮겨 담는 일이 하나 늘었어요.")

o = [sec("cmp2")] + head(P4, "표에 닿는 길은 두 가지예요. 이 과정은 표를 서버의 pg로만 다뤄요")
ROWS = [[cell("어디서"), cell("Next 서버 (", ("c", "lib/db.ts"), ")"), cell("브라우저나 서버에서 HTTP로")],
        [cell("무엇으로"), cell(("c", "DATABASE_URL", DATC), " (DB 비밀번호가 들어 있어요)"), cell("프로젝트 URL + ", ("c", "publishable", SBC), " 키")],
        [cell("누구로 들어가나"), cell(("c", "postgres"), " 역할"), cell(("c", "anon"), " 역할 (로그인하면 ", ("c", "authenticated"), ")")],
        [cell("RLS"), cell("건너뛰어요. 권한 검사는 서버 코드가 해요"), cell("정책을 따라요. 권한이 있어도 정책이 없으면 ", ("c", "[]", ERRC))],
        [cell("이 과정에서"), cell("2강부터 표를 읽고 쓰는 일 모두"), cell(("c", "supabase-js", SBC), "로 3강 Auth, 4강 Storage만")]]
o.append(table(96, 200, [("", 330), ("서버의 pg", 680), ("Data API · supabase-js", 718)], ROWS, 26, 108, colors={0: INK}))
o.append(caption(890, "pg 쪽 열이 오늘 만든 길이에요. 오른쪽 열은 3강과 4강에서 로그인과 파일에만 써요", 2, SUB, 28))
W("cmp2", o, "Supabase의 표에 닿는 길은 두 가지예요. 왼쪽은 오늘 만든 길이에요. Next 서버의 lib/db.ts가 DATABASE_URL로 Postgres에 직접 붙어요. 이 문자열에는 데이터베이스 비밀번호가 들어 있어서 서버에만 둬요. 들어가는 사용자는 postgres 역할이고 RLS를 건너뛰어서, 누가 메뉴를 추가하거나 품절을 바꿀 수 있는지는 서버 코드가 정해요. 오른쪽은 Data API 길이에요. 프로젝트 URL과 publishable 키로 HTTP 요청을 보내고, 그 요청은 anon 역할로 들어가 RLS 정책을 따라요. supabase-js는 이 길을 쓰기 쉽게 감싼 라이브러리예요. 이 과정은 표를 읽고 쓰는 일을 모두 pg로 하고, supabase-js는 3강의 로그인과 4강의 파일 올리기에만 써요. 두 길을 섞으면 권한을 두 군데서 관리해야 해서 하나로 정했어요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "DATABASE_URL 줄이 없으면 lib/db.ts가 바로 알려 줘요")
h_, bh, pt = bshot(96, 196, 740, "err-nourl.png", (0, 92, 560, 500), URL_MENU, tid="ov1")
o.append(h_)
o.append(shake(1, "ov1"))
NU = rd("dev-nourl.log").rstrip("\n").split("\n")
TL = ([("err", NU[9]), ("out", NU[10]), ("dim", loc(next(l for l in NU if l.startswith(" GET /menu 500"))))]
      + [("dim", "(.env.local에 DATABASE_URL 줄을 다시 넣고 저장)"), ("warn", "  Reload env: .env.local"), ("out", "DB에서 메뉴를 읽어요"), ("ok", next(l for l in NU if l.startswith(" GET /menu 200")))])
th, tth, tcy = term(880, 196, 944, TL, 18, title="npm run dev")
o.append(th)
o.append(tint(1, 880 + 20, tcy(0) - 14, 900, 28, ERRC, 0.25))
o.append(tint(2, 880 + 20, tcy(4) - 14, 330, 28, DATC, 0.30))
o.append(tint(2, 880 + 20, tcy(6) - 14, 260, 28, GR, 0.30))
o.append(note(880, 196 + tth + 34, 944, "처음 넣는 값은 dev를 끄지 않아도 돼요. 아직 Pool을 만든 적이 없어서 다음 요청이 새 값으로 만들어요.", INK, 26, rise(3)))
W("er1", o, ".env.local에서 DATABASE_URL 줄을 빼고 /menu를 열면 Next의 오류 화면이 떠요. Runtime Error 아래 문구가 lib/db.ts에서 던진 DATABASE_URL이 없어요. .env.local을 확인하세요.이고, 7번째 줄 throw를 가리켜요. 터미널에도 같은 문구와 lib/db.ts:7:9가 찍히고 GET /menu는 500이에요. 원인은 대개 셋이에요. 줄을 안 넣었거나, 이름을 DATABASE_URI처럼 다르게 적었거나, .env.local이 아닌 다른 파일에 넣은 경우예요. 줄을 다시 넣고 저장하면 Reload env가 뜨고, 다음 요청에서 DB에서 메뉴를 읽어요가 찍히며 200으로 돌아와요. 아직 Pool이 만들어진 적이 없어서 끄고 켜지 않아도 새 값을 써요." + SHOT + TERM)

o = [sec("er2")] + head(P5, "비밀번호가 틀리면 28P01, 고친 뒤에는 dev를 다시 켜요")
WP = rd("dev-wrongpw.log").rstrip("\n").split("\n")
i = next(k for k, l in enumerate(WP) if l.startswith("⨯ error"))
TL = [("err", WP[i]), ("out", WP[i + 1])] + [("out", l) for l in WP if l.strip().startswith(("severity:", "code:", "routine:"))][:3]
th, tth, tcy = term(96, 196, 1040, TL, 22, title="npm run dev")
o.append(th)
o.append(tint(1, 96 + 20, tcy(3) - 16, 220, 32, ERRC, 0.30))
h_, bh, pt = bshot(1184, 196, 640, "err-wrongpw.png", (0, 0, 560, 220), URL_MENU)
o.append(h_)
STEPS = [(".env.local의 비밀번호를 고쳐요", None), ("Ctrl+C로 dev 서버를 꺼요", "Control+C"), ("npm run dev로 다시 켜요", None)]
for k, (t, kc) in enumerate(STEPS):
    yy = 560 + k * 100
    o.append(badge(96, yy, k + 1, NXS, 2))
    o.append(p(f"position:absolute;left:170px;top:{yy + 6}px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(t), fade(2)))
o.append(note(1184, 560, 640, "dev가 켜진 채 값만 바꾸면 Reload env는 떠도 <b>이미 만든 Pool</b>이 옛 비밀번호를 계속 써요.", INK, 26, rise(3)))
o.append(note(1184, 720, 640, "비밀번호에 @, :, / 같은 글자가 있으면 퍼센트 인코딩해요. @는 %40이에요.", SUB, 24, rise(4)))
W("er2", o, "DATABASE_URL의 비밀번호를 틀리게 적고 dev를 켜면 /menu에 error.tsx의 메뉴를 불러오지 못했어요가 떠요. 터미널에는 Postgres가 돌려준 password authentication failed for user postgres가 찍히고, getMenus의 pool.query 줄을 가리켜요. code의 28P01이 비밀번호 인증 실패를 뜻하는 Postgres 오류 번호예요. 고칠 때는 순서가 중요해요. lib/db.ts는 Pool을 globalThis에 걸어 두기 때문에 dev가 켜진 채 값만 고치면 Reload env는 떠도 이미 만든 Pool이 옛 값으로 계속 붙어요. 반대로 맞는 비밀번호를 쓰다가 틀리게 바꿔도 dev를 다시 켜기 전까지는 잘 돌아가서 헷갈려요. 그래서 연결 문자열을 바꾸면 Ctrl+C로 끄고 npm run dev로 다시 켜요. 또 getMenus는 use cache라서 이미 캐시된 메뉴가 있으면 한동안 오류 없이 옛 메뉴가 보일 수 있어요. 비밀번호에 @나 :처럼 주소에 쓰이는 글자가 있으면 퍼센트 인코딩해야 해요." + SHOT + TERM)

o = [sec("er3")] + head(P5, "클라이언트 컴포넌트가 lib/db를 부르면 빌드가 멈춰요")
E = ed(rd("KioskBoard-bad.tsx").rstrip("\n").split("\n")[:14], 96, 196, 860, 21, "KioskBoard.tsx", path="next-cafe › components › KioskBoard.tsx", squig={4: '"@/lib/db"'})
o.append(E.html())
o.append(E.lsp(1, 0))
o.append(E.lsp(2, 4))
SO = rd("build-serveronly.log").rstrip("\n").split("\n")
first = next(l for l in SO if l.startswith("Error: You're importing"))
wrap = [first[:62], first[62:124], first[124:186]]
TL = ([("cmd", "npm run build"), ("err", next(l for l in SO if "Turbopack build failed" in l)), ("out", "./lib/db.ts:1:1")]
      + [("err", w) for w in wrap if w] + [("out", "> 1 | import \"server-only\";")]
      + [("dim", "Client Component Browser:"), ("out", "    ./lib/db.ts [Client Component Browser]"), ("out", "    ./components/KioskBoard.tsx [Client Component Browser]"),
         ("out", ""), ("out", "./node_modules/pg/lib/connection.js:122:17"), ("err", "Error: Module not found: Can't resolve 'net'")])
th, tth, tcy = term(1000, 196, 824, TL, 18, title="터미널 · next-cafe")
o.append(f'<div{rise(3)}>{th}</div>')
o.append(note(96, 196 + E.h + 30, 860, f'고치기: 클라이언트 컴포넌트는 지금처럼 {mono("/api/menus", NXS)}를 fetch해요. 표를 읽는 일은 서버가 해요.', INK, 26, rise(4)))
W("er3", o, "키오스크 화면의 KioskBoard는 use client가 붙은 클라이언트 컴포넌트예요. 여기서 lib/db의 pool을 바로 불러 select를 보내면 어떻게 될까요. npm run build가 Turbopack build failed로 멈춰요. 첫 오류는 lib/db.ts 1번째 줄의 import server-only를 가리켜요. server-only에 기대는 모듈을 클라이언트 컴포넌트로 가져왔다는 뜻이고, 아래 Import traces가 KioskBoard.tsx를 거쳐 들어왔다고 알려 줘요. 그 뒤로 pg가 쓰는 net, tls, fs 같은 Node 모듈을 브라우저용으로 찾지 못했다는 Module not found가 이어져요. 브라우저는 데이터베이스에 직접 붙을 수 없고, 붙을 수 있다 해도 DATABASE_URL을 브라우저에 보내야 해서 안 돼요. server-only 한 줄이 이 실수를 빌드에서 바로 잡아 줘요. 클라이언트 컴포넌트는 지금 코드처럼 /api/menus를 fetch하고, 그 Route Handler가 서버에서 getMenus를 불러요." + TERM + " 첫 오류 문장은 한 줄로 길게 나와서 창 너비에 맞게 나눠 옮겼어요. 오류 9개 가운데 앞부분만 옮겼어요.")

o = [sec("er4")] + head(P5, "NEXT_PUBLIC_을 붙이면 비밀번호가 브라우저 파일에 들어가요")
eh, ehh, ecy = envbox(96, 196, 1000, ["# 이렇게 하면 안 돼요", "NEXT_PUBLIC_DATABASE_URL=" + DBURL_LOCAL], 19)
o.append(eh)
LK = rd("KioskBoard-leak.tsx").rstrip("\n").split("\n")
E = ed(LK[8:11], 96, 196 + ehh + 24, 1000, 22, "KioskBoard.tsx", path="next-cafe › components › KioskBoard.tsx", start=9)
o.append(E.html())
o.append(E.boxw(1, 1, "process.env.NEXT_PUBLIC_DATABASE_URL", ERRC))
BL_ = rd("build-leak.log").rstrip("\n").split("\n")
TL = [("cmd", "npm run build"), ("ok", next(l for l in BL_ if "Compiled successfully" in l)), ("dim", "  (빌드는 문제없이 끝나요)"),
      ("cmd", "grep -o 'postgresql://[^\"]*' .next/static/chunks/*.js")] + [("err", w) for w in (lambda s: [s[:58], s[58:]])(loc(rd("leak-cmd.txt").strip()))]
th, tth, tcy = term(96, 196 + ehh + 24 + E.h + 30, 1000, TL, 20, title="터미널 · next-cafe")
o.append(f'<div{rise(2)}>{th}</div>')
o.append(tint(3, 96 + 20, tcy(4) - 15, 950, 60, ERRC, 0.25))
o.append(note(1140, 220, 684, f'{mono(".next/static", ERRC)} 아래 파일은 브라우저가 내려받는 코드예요.', INK, 30, rise(3)))
o.append(note(1140, 380, 684, "개발자 도구만 열면 누구나 사용자, 비밀번호, 주소를 읽어요. 빌드 오류도 경고도 없어요.", SUB, 28, rise(3)))
o.append(note(1140, 620, 684, f'고치기: 이름은 {mono("DATABASE_URL", DATC)} 하나만 쓰고, 이미 올렸다면 DB 비밀번호를 바꿔요.', INK, 28, rise(4)))
W("er4", o, "Next.js 9강에서 배운 규칙을 데이터베이스로 확인해 봐요. .env.local에 같은 연결 문자열을 NEXT_PUBLIC_DATABASE_URL로 넣고, 클라이언트 컴포넌트에서 console.log로 찍게 했어요. npm run build는 아무 경고 없이 성공해요. 그런데 .next/static/chunks의 자바스크립트 파일에서 postgresql://을 찾으면 사용자, 비밀번호, 주소가 담긴 문자열이 그대로 나와요. NEXT_PUBLIC_이 붙은 값은 빌드할 때 코드 안에 글자로 박히고, .next/static은 브라우저가 내려받는 파일이에요. 배포하면 누구나 개발자 도구로 읽을 수 있어요. 이 문자열이 있으면 RLS를 건너뛰는 postgres 역할로 표를 지우거나 고칠 수 있어요. 연결 문자열에는 NEXT_PUBLIC_을 붙이지 않고, 실수로 올렸다면 Supabase 대시보드에서 데이터베이스 비밀번호를 바꿔요." + TERM + " grep 결과는 한 줄로 나와서 나눠 옮겼고, 비밀번호는 가렸어요. 포트는 기본값 54322로 바꿔 적었어요.")

o = [sec("er5")] + head(P5, "값을 SQL에 이어 붙이면 손님이 SQL을 바꿀 수 있어요")
E = ed(rd("try2.mjs").rstrip("\n").split("\n"), 96, 196, 1000, 21, "try2.mjs")
o.append(E.html())
o.append(E.tint(1, 5, 1, ERRC, 0.30))
o.append(E.tint(3, 10, 1, GR, 0.25))
T2 = rows_of(rd("try2.txt"), "out", [("이어붙이기", "err"), ("$1", "ok")])
th, tth, tcy = term(1140, 196, 684, [("cmd", "node --env-file=.env.local try2.mjs")] + T2, 20, title="터미널")
o.append(th)
o.append(tint(2, 1140 + 20, tcy(2) - 15, 260, 30, ERRC, 0.30))
o.append(tint(3, 1140 + 20, tcy(3) - 15, 180, 30, GR, 0.30))
E3 = ed(rd("try3.mjs").rstrip("\n").split("\n")[3:6], 1140, 196 + tth + 30, 684, 20, "try3.mjs", start=4)
o.append(f'<div{rise(4)}>{E3.html()}</div>')
T3 = rd("try3.txt").rstrip("\n").split("\n")
TL = [("cmd", "node --env-file=.env.local try3.mjs"), ("err", next(l for l in T3 if l.startswith("error:")))] + [("out", l) for l in T3 if l.strip().startswith(("code:", "position:"))]
th3, tth3, tcy3 = term(1140, 196 + tth + 30 + E3.h + 20, 684, TL, 20, title="터미널")
o.append(f'<div{rise(4)}>{th3}</div>')
o.append(why("값은 언제나 $1 자리로 따로 넘겨요. 문자열로 이어 붙이지 않아요"))
W("er5", o, "$1 대신 템플릿 문자열로 값을 이어 붙이면 어떻게 될까요. try2.mjs에서 손님이 이름 칸에 따옴표가 섞인 글자를 쳤다고 해 봤어요. 이어 붙인 SQL을 찍어 보면 where name = '' or '1'='1'이 돼서 조건이 늘 참이에요. 그래서 이름이 맞는 메뉴가 없는데도 네 줄이 다 와요. 손님이 친 글자가 SQL의 일부가 된 거예요. 이걸 SQL 인젝션이라고 불러요. 같은 글자를 $1로 넘기면 pg가 값으로만 보내서 그런 이름은 없으니 0줄이에요. 나쁜 뜻이 없어도 문제가 돼요. try3.mjs처럼 할머니's 라떼를 이어 붙이면 이름 속 작은따옴표가 SQL 문자열을 끊어서 syntax error, 오류 번호 42601이 나요. 값은 언제나 $1, $2 자리로 따로 넘겨요." + TERM)

o = [sec("er6")] + head(P5, "node로 직접 실행할 때 --env-file을 빠뜨리면 5432로 붙어요")
NE = rd("try-noenv.txt").rstrip("\n").split("\n")
TL = ([("cmd", "node try.mjs"), ("err", next(l for l in NE if l.startswith("Error:")))] + [("out", l) for l in NE if l.strip().startswith(("code:", "address:", "port:"))]
      + [("out", ""), ("cmd", "node --env-file=.env.local try.mjs"), ("ok", rd("try1.txt").split("\n")[0])])
th, tth, tcy = term(96, 196, 1000, TL, 24, title="터미널 · next-cafe")
o.append(th)
o.append(tint(1, 96 + 20, tcy(4) - 18, 200, 36, ERRC, 0.30))
o.append(tint(2, 96 + 20, tcy(7) - 18, 60, 36, GR, 0.35))
o.append(note(1140, 220, 684, f'{mono("DATABASE_URL", DATC)}이 비어 있으면 pg는 기본값인 이 컴퓨터의 5432번으로 붙어요.', INK, 30, rise(1)))
o.append(note(1140, 420, 684, "로컬 Supabase의 DB는 54322번이라 5432번에는 아무도 없어서 거절돼요.", SUB, 28, rise(1)))
o.append(note(1140, 600, 684, f'{mono("next dev", NXS)}는 .env.local을 저절로 읽지만, {mono("node", NXS)}는 {mono("--env-file", GR)}을 줘야 읽어요.', INK, 28, rise(2)))
W("er6", o, "try.mjs를 node try.mjs로만 실행하면 connect ECONNREFUSED 127.0.0.1:5432가 나요. 연결을 거절당했다는 뜻이에요. node는 .env.local을 스스로 읽지 않아서 process.env.DATABASE_URL이 비어 있고, 그러면 pg는 기본값인 이 컴퓨터의 5432번 포트로 붙어요. 로컬 Supabase의 데이터베이스는 54322번이라 5432번에는 받아 줄 서버가 없어요. --env-file=.env.local을 붙이면 다시 4가 나와요. npm run dev와 npm run build는 Next가 .env.local을 읽어 주니 이 문제가 없어요. Docker와 데이터베이스 6강에서 띄운 Postgres가 아직 5432번에 켜져 있다면 거절 대신 비밀번호 오류나 표가 없다는 오류가 날 수 있어요. 어느 쪽이든 먼저 DATABASE_URL이 읽혔는지 봐요." + TERM)

# =====================================================================================================================
# Part 6: real world
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "클라우드 값은 Connect 창의 Transaction pooler 문자열을 써요")
_cp = os.path.join(SHOTS, "cloud-connect-pooler.png")
o.append(f'<img src="{img_uri(_cp, (0, 280, 835, 925))}" style="position:absolute;left:96px;top:196px;width:760px;height:587px;border-radius:12px;'
         f'box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">')
PARTS_ = [("postgresql://", "연결 문자열의 시작", GRAY), ("postgres.[PROJECT-REF]", "사용자 · postgres. 뒤에 프로젝트 ID", NXS), (":[YOUR-PASSWORD]", "1강에서 만든 DB 비밀번호로 바꿔요", ERRC),
          ("@aws-[INDEX]-[REGION].pooler.supabase.com", "풀러 주소 · 지역마다 달라요", SBC), (":6543", "Transaction 모드 포트", DATC), ("/postgres", "데이터베이스 이름", GRAY)]
for k, (t, lab, c) in enumerate(PARTS_):
    yy = 210 + k * 112
    o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:910px;top:{yy}px;width:914px">'
             + p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{c};white-space:nowrap", e(t))
             + (p(f"font-size:23px;color:{SUB};margin-top:6px;white-space:nowrap", e(lab)) if lab else "") + '</div>')
o.append(note(96, 870, 1728, f'비밀번호의 대괄호까지 지우고 넣어요. @, :, / 같은 글자가 있으면 퍼센트 인코딩해요. 맨 뒤에 {mono("?uselibpqcompat=true&sslmode=require", SBC)}를 붙이면 연결을 암호화해요.', INK, 26, rise(6)))
o.append(why("Vercel 같은 서버리스는 짧은 연결을 많이 열어서 6543번 풀러를 써요"))
W("rt1", o, "배포할 때는 운영용으로 따로 만든 클라우드 프로젝트의 연결 문자열을 써요. 연습용과 모양은 같고 프로젝트 ID와 비밀번호가 달라요. Supabase 대시보드에서 프로젝트를 열고 위쪽의 Connect를 누르면 연결 방법이 몇 가지 나와요. 이 과정은 Transaction pooler 문자열을 써요. 모양을 나눠 보면 사용자가 postgres 뒤에 점과 프로젝트 ID를 붙인 모양이에요. 풀러가 여러 프로젝트를 함께 받아서 사용자 이름으로 어느 프로젝트인지 구분해요. 비밀번호 자리는 1강에서 프로젝트를 만들 때 정한 데이터베이스 비밀번호로 바꾸고, 대괄호도 지워요. 주소는 지역마다 다른 풀러 주소이고 포트는 6543이에요. 서버리스 환경은 요청마다 짧은 연결을 많이 여는데, 풀러가 그 연결들을 적은 수의 진짜 DB 연결에 나눠 태워 줘요. 비밀번호에 주소에 쓰이는 글자가 있으면 퍼센트 인코딩해요. 비밀번호 자리의 이름은 화면에 따라 [YOUR-DATABASE-PASSWORD]처럼 다르게 보일 수 있어요. 왼쪽은 실제 Connect 창이고 프로젝트 ID는 가렸어요. 창 가운데의 Transaction pooler uses IPv6 by default 안내는 전용 풀러 이야기예요. 우리가 쓰는 건 그 아래 Shared pooler라고 적힌 공유 풀러 문자열이고, 공유 풀러는 IPv4로 붙어서 IPv4 애드온 없이 써요. Supabase는 암호화하지 않은 연결도 기본으로 받고, pg는 따로 적지 않으면 암호화 없이 연결해요. 그래서 문자열 맨 뒤에 uselibpqcompat=true와 sslmode=require를 붙여요. 붙이기 전과 후를 로컬 Postgres에서 조회한 결과는 README 실습 8에 있어요.")

o = [sec("rt2")] + head(P6, "Direct, Session, Transaction: 무료 플랜의 Direct는 IPv6만 돼요")
ROWS = [[cell("주소"), cell(("c", "db.[REF].supabase.co:5432")), cell(("c", "[POOLER-HOST]:5432")), cell(("c", "[POOLER-HOST]:6543", DATC))],
        [cell("사용자"), cell(("c", "postgres")), cell(("c", "postgres.[REF]")), cell(("c", "postgres.[REF]"))],
        [cell("네트워크"), cell("IPv6 (IPv4는 유료 애드온)"), cell("IPv4"), cell("IPv4")],
        [cell("맞는 곳"), cell("늘 켜 둔 서버, IPv6가 되는 곳"), cell("IPv4만 되는 곳의 늘 켜 둔 서버"), cell("서버리스, 짧은 연결이 많은 곳")],
        [cell("prepared statement"), cell("돼요"), cell("돼요"), cell("공유 풀러에서는 안 돼요")]]
o.append(table(96, 200, [("", 300), ("Direct", 476), ("Session pooler", 476), ("Transaction pooler", 476)], ROWS, 25, 110, colors={0: INK}))
o.append(tint(2, 96 + 300 + 952 - 10, 200, 486, 60 + 5 * 112, DATC, 0.10, 12))
o.append(caption(900, "next-cafe는 Vercel에 배포하니 Transaction pooler, 6543번이에요", 2, INK, 30))
W("rt2", o, "Connect 창의 세 가지 연결을 비교해요. Direct는 데이터베이스에 바로 붙는 길인데 IPv6 주소만 있어요. IPv4 주소는 유료 애드온을 붙여야 생겨서, IPv6가 안 되는 집 공유기나 일부 서버에서는 붙지 않아요. Session pooler와 Transaction pooler는 Supabase의 공유 풀러를 거치는 길이고, 공유 풀러는 IPv4로 붙어요. 그래서 IPv6가 안 되는 곳에서도 써요. Session 모드는 연결 하나가 끝날 때까지 DB 연결 하나를 붙잡고, Transaction 모드는 SQL 한 묶음이 끝나면 DB 연결을 돌려줘요. 그래서 요청마다 잠깐 붙었다 떨어지는 서버리스에 Transaction 모드가 맞아요. next-cafe는 Next.js 10강에서 Vercel에 배포했으니 6543번 Transaction pooler를 써요. 대신 공유 풀러의 Transaction 모드는 prepared statement를 지원하지 않아요. 이건 뒤에서 봐요. 표의 내용은 Supabase 공식 문서의 데이터베이스 연결 안내를 따랐어요.")

o = [sec("rt3")] + head(P6, ".env.example에는 이름과 모양만, 비밀번호는 자리만 적어요")
DF = rd("env-example-diff.txt").rstrip("\n").split("\n")[5:]
TL = [("cmd", "git diff .env.example")] + [("ok" if l.startswith("+") else ("dim" if l.startswith("@@") else "out"), l) for l in DF]
th, tth, tcy = term(96, 196, 1728, TL, 22, title="터미널 · next-cafe")
o.append(th)
for k, l in enumerate(DF):
    if l.startswith("+") and len(l) > 1:
        o.append(tint(1, 96 + 20, tcy(k + 1) - 16, min(1680, tw(l, 22) + 10), 32, GR, 0.18))
o.append(note(96, 196 + tth + 40, 1728, f'Next.js 9강에서 정한 대로 {mono(".env.local", DATC)}은 올리지 않고 {mono(".env.example", GR)}만 올려요. 팀원은 이 파일을 복사해 자리만 채워요.', INK, 30, rise(2)))
o.append(note(96, 196 + tth + 140, 1728, f'{mono("cp .env.example .env.local", INK)} 뒤에 [PROJECT-REF], [YOUR-PASSWORD], [POOLER-HOST]를 Connect 창 값으로 바꿔요.', SUB, 28, rise(3)))
W("rt3", o, "Next.js 9강에서 .env*는 .gitignore로 막고 .env.example만 올리기로 했어요. 오늘 DATABASE_URL을 새로 썼으니 .env.example에도 같은 이름을 적어요. 값은 Transaction pooler 모양 그대로 두고 프로젝트 ID, 비밀번호, 풀러 주소는 대괄호 자리 표시로 남겨요. 주석에 서버에서만 읽고 NEXT_PUBLIC_을 붙이지 않는다고 적어 두면 다음 사람이 실수하지 않아요. 새로 합류한 팀원은 이 파일을 .env.local로 복사하고 자리만 채우면 돼요. git diff로 보면 .env.example에 네 줄만 늘었어요." + TERM)

o = [sec("rt4")] + head(P6, "사장님 확인을 넣기 전에는 배포하지 않아요")
o.append(f'<img src="{img_uri(os.path.join(SHOTS, "vercel-env.png"))}" style="position:absolute;left:96px;top:196px;width:820px;height:560px;border-radius:12px;'
         'box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">')
BN = rd("build-nourl.log").rstrip("\n").split("\n")
TL = [("cmd", "npm run build  (DATABASE_URL 없이)"), ("err", next(l for l in BN if l.startswith("Error: Failed to collect configuration"))),
      ("err", next(l for l in BN if "[cause]" in l).strip()), ("err", "> Build error occurred"), ("err", next(l for l in BN if l.startswith("Error: Failed to collect page data")))]
th, tth, tcy = term(960, 196, 864, TL, 17, title="터미널 · next-cafe")
o.append(f'<div{rise(1)}>{th}</div>')
BO = rd("build-ok.log").rstrip("\n").split("\n")
g0 = next(k for k, l in enumerate(BO) if "(0/20)" in l)
TL2 = [("cmd", "npm run build")] + [("ok" if "DB에서" in l else "out", l) for l in BO[g0:g0 + 3]] + [("dim", "  …")] + [("out", l) for l in BO if "/admin " in l or "/api/menus " in l]
th2, tth2, tcy2 = term(960, 196 + tth + 26, 864, TL2, 17, title="터미널 · next-cafe")
o.append(f'<div{rise(2)}>{th2}</div>')
o.append(tint(2, 960 + 20, tcy2(2) - 13, 300, 52, GR, 0.25))
o.append(caption(800, "getMenus는 빌드할 때 미리 페이지를 만들면서 DB를 읽어요. 그래서 빌드 환경에도 값이 있어야 해요", 3, INK, 28, 96, 820))
o.append(f'<div{rise(4)} style="position:absolute;left:960px;top:{196 + tth + 26 + tth2 + 34}px;width:864px;box-sizing:border-box;padding:22px 28px;border-radius:14px;background:#FFFFFF;border:4px solid {ERRC}">'
         + p(f"font-size:28px;font-weight:700;line-height:1.45;color:{ERRC};word-break:keep-all", "지금 배포하면 주소를 아는 누구나 /admin에서 메뉴를 지워요")
         + p(f"margin-top:6px;font-size:25px;line-height:1.45;color:{INK};word-break:keep-all", "3강에서 사장님 확인을 넣은 뒤에, 운영용 프로젝트의 문자열을 Production에 넣고 배포해요") + '</div>')
W("rt4", o, "먼저 말해 둘게요. 지금 이 앱은 배포하지 않아요. /admin에 로그인 확인이 없는데 이제 메뉴는 모두가 함께 보는 데이터베이스에 있고 삭제 버튼도 있어요. 배포하면 주소를 아는 누구나 메뉴를 더하고 지울 수 있어요. 3강에서 사장님 확인을 넣고, 쿠키 없는 curl이 막히는 것을 본 뒤에 배포해요. 이 장은 그때 할 일을 미리 봐요. Next.js 10강에서 본 Environment Variables 화면에 DATABASE_URL을 넣어요. 이때 .env.local의 문자열을 그대로 넣지 않아요. 지금 쓰는 프로젝트는 연습용이라, 배포한 사이트가 같은 프로젝트를 쓰면 내 컴퓨터에서 메뉴를 지울 때 손님 화면에서도 사라져요. 운영용 Supabase 프로젝트를 하나 더 만들어 SQL Editor에서 db/menus.sql을 다시 실행하고, 그 프로젝트의 Transaction pooler 문자열을 Production에 넣어요. Preview에는 연습용 문자열을 넣어요. 무료 플랜은 켜 둔 프로젝트가 2개까지라 둘이면 한도가 차요. 왼쪽은 그 화면을 다시 그린 그림이고 값은 예시예요. 저장한 값은 다음 배포부터 쓰이니 저장한 뒤 다시 배포해요. 이 값이 실행할 때만 필요한 게 아니에요. 오른쪽 위는 DATABASE_URL 없이 npm run build를 한 결과예요. 페이지 정보를 모으는 단계에서 lib/db.ts의 오류로 빌드가 멈춰요. 아래는 값이 있을 때예요. 정적 페이지를 만드는 동안 DB에서 메뉴를 읽어요가 두 번 찍혀요. getMenus에 use cache를 붙여서 빌드 때 메뉴를 미리 읽어 /admin과 /api/menus를 만들어 두고, 1시간마다 다시 만들어요. 그래서 Vercel에서는 빌드 환경에서도 DATABASE_URL을 읽을 수 있어야 해요. 값을 넣지 않은 동안에는 push해도 빌드가 멈춰서 이 앱이 배포되지 않아요." + TERM)

o = [sec("rt5")] + head(P6, "Transaction 풀러에서는 이름 붙인 prepared statement를 피해요")
EX = ["// 이 과정의 코드: 이름 없이 보내요", 'await pool.query("select * from menus where id = $1", [id]);', "",
      "// name을 붙이면 DB 연결에 문장을 저장해 두고 다시 써요", "await pool.query({", '  name: "menu-by-id",', '  text: "select * from menus where id = $1",', "  values: [id],", "});"]
E = ed(EX, 96, 196, 1100, 24, "example.ts", path="예시 코드")
o.append(E.html())
o.append(E.tint(1, 1, 1, GR, 0.22))
o.append(E.tint(2, 4, 5, ERRC, 0.22))
o.append(note(1240, 220, 584, "Transaction 모드는 SQL 묶음마다 다른 DB 연결을 빌려 써요.", INK, 28, rise(2)))
o.append(note(1240, 390, 584, "앞 요청에서 저장한 문장이 다음 연결에는 없을 수 있어서, 공유 풀러는 prepared statement를 지원하지 않아요.", SUB, 26, rise(3)))
o.append(note(1240, 640, 584, f'pg는 {mono("name", ERRC)}을 줄 때만 이름 붙인 문장을 만들어요. 이 과정의 코드는 {mono("name", ERRC)}을 쓰지 않아요.', INK, 28, rise(4)))
W("rt5", o, "Transaction pooler를 쓸 때 알아 둘 점이 하나 있어요. Supabase 문서는 공유 풀러의 Transaction 모드가 prepared statement를 지원하지 않는다고 적어요. prepared statement는 SQL을 DB 연결에 미리 저장해 두고 이름으로 다시 부르는 기능이에요. Transaction 모드에서는 SQL 묶음마다 다른 DB 연결을 빌려 써서, 앞에서 저장한 문장이 다음 연결에는 없을 수 있어요. pg에서는 pool.query에 name을 준 객체를 넘길 때 이름 붙인 문장이 만들어져요. 이 과정의 코드처럼 SQL 문자열과 값 배열만 넘기면 이름을 붙이지 않아요. 나중에 ORM이나 다른 라이브러리를 쓰면 그 라이브러리의 풀러 설정 안내를 먼저 찾아봐요. 이 장의 코드는 차이를 보여 주려고 쓴 예시이고, 클라우드 풀러에서 직접 실행한 결과는 아니에요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 장면이 보이면 이렇게 고쳐요")
TR = [("DATABASE_URL이 없어요. .env.local을 확인하세요.", "줄이 없거나 이름이 달라요", "줄을 넣고 저장해요"),
      ("password authentication failed (28P01)", "비밀번호가 틀렸어요", "고친 뒤 dev를 다시 켜요"),
      ("connect ECONNREFUSED 127.0.0.1:5432", "node가 .env.local을 안 읽었어요", "node --env-file=.env.local"),
      ("You're importing a module that depends on \"server-only\" into a React Client Component module.", "클라이언트 컴포넌트가 lib/db를 불렀어요", "/api/menus를 fetch해요"),
      ("품절인데 주문 버튼이 보여요", "sold_out을 soldOut으로 안 옮겼어요", "toMenu를 거쳐요"),
      ("permission denied for table menus (42501)", "Data API에 표 권한이 없어요", "정상이에요. 표는 pg로 읽어요"),
      ("Data API가 [ ]를 돌려줘요", "권한은 있고 RLS 정책이 없어요", "정상이에요. 표는 pg로 읽어요"),
      ("빌드에서 Failed to collect page data", "빌드 환경에 DATABASE_URL이 없어요", "3강 뒤에 Vercel에 넣어요")]
rows_ = []
for a_, b_, c_ in TR:
    rows_.append(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;flex:none;padding-right:24px;box-sizing:border-box;font-family:{MONO};font-size:21px;font-weight:700;color:{ERRC};word-break:break-word", e(a_))
                 + p(f"width:520px;flex:none;font-size:25px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:25px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽에서 지금 보이는 문구를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 네 줄은 5파트에서 직접 낸 오류이고, 품절 줄은 2파트, Data API 두 줄은 3파트, 빌드 줄은 6파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("메뉴를 여러 서버가 같이 써야 해요", "Postgres 표", "db/menus.sql을 SQL Editor에서 Run", SBC),
       ("Node에서 Postgres에 붙어요", "pg + server-only", "npm install pg server-only", NXS),
       ("연결 정보를 둬요", ".env.local", "DATABASE_URL=postgresql://…", DATC),
       ("연결을 나눠 써요", "lib/db.ts의 Pool 하나", "globalThis에 걸어 둬요", NXS),
       ("값을 SQL에 넣어요", "$1, $2 자리", "pool.query(sql, [name, price])", GR),
       ("DB 이름과 앱 이름이 달라요", "toMenu", "soldOut: row.sold_out", DATC),
       ("배포해요 (3강 뒤에)", "Transaction pooler", "Vercel Production에 운영용 프로젝트 값", SBC)]
rows_ = []
for when, what, code_, c in RCP:
    rows_.append(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:600px;flex:none;font-size:29px;color:{INK}", e(when))
                 + p(f"width:460px;flex:none;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 메뉴를 여러 서버가 같이 써야 하면 파일 대신 Postgres 표에 둬요. 표는 db/menus.sql로 만들고 RLS를 켜 둬요. Node에서는 pg로 붙고, 서버 전용 파일에는 server-only를 붙여요. 연결 정보는 .env.local의 DATABASE_URL에 두고 NEXT_PUBLIC_을 붙이지 않아요. lib/db.ts에서 Pool 하나를 만들어 globalThis에 걸어 두고 나눠 써요. 값은 $1, $2 자리로 따로 넘기고, DB 이름과 앱 이름이 다르면 toMenu에서 옮겨 담아요. 지금은 /admin을 누구나 열 수 있으니 아직 배포하지 않아요. 3강에서 사장님 확인을 넣은 뒤에 운영용 프로젝트를 따로 만들고, 그 프로젝트의 Transaction pooler 문자열을 Vercel의 Production에 넣어요. 3강에서는 손님이 가입하고 로그인하게 하고, 그때 처음으로 supabase-js를 써요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "Supabase Postgres를 pg로 붙일 때 쓰는 것")
CA = [("설치", "npm install pg server-only\nnpm install -D @types/pg"),
      (".env.local", "DATABASE_URL=postgresql://postgres.[PROJECT-REF]:…@…:6543/postgres"),
      ("lib/db.ts", 'import "server-only";\nexport const pool = globalForDb.pool ?? new Pool({ connectionString, max: 5 });'),
      ("SQL", 'pool.query<MenuRow>("select … from menus order by id")\npool.query("insert … values ($1, $2) returning …", [name, price])\npool.query("update … set sold_out = not sold_out where id = $1 …", [id])'),
      ("스크립트", "node --env-file=.env.local try.mjs")]
CB = [("배포", "운영용 프로젝트를 따로 만들기\nConnect > Transaction pooler, 포트 6543\n끝에 ?uselibpqcompat=true&sslmode=require\n3강 뒤에 Vercel의 Production에 넣기"),
      ("RLS", "켜고 정책 없음\nData API로는 못 읽고, pg는 다 읽어요"),
      ("하지 않기", "NEXT_PUBLIC_DATABASE_URL\n클라이언트 컴포넌트에서 lib/db\n사장님 확인 없이 배포하기\n값을 SQL에 이어 붙이기\nTransaction 풀러에서 name 붙인 문장")]


def sheet(x, title, color, rows, w):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for a_, b_ in rows:
        hh = 52 + 30 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:23px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:17px;line-height:30px;color:{INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "붙이고 읽고 쓰기", NXS, CA, 1060)
o += sheet(1210, "배포와 주의", SBC, CB, 614)
W("cheatsheet", o, "오늘 쓴 것을 한 장에 모았어요. 왼쪽은 설치 명령, .env.local 한 줄, lib/db.ts의 핵심 두 줄, 세 함수의 SQL, 스크립트 실행법이에요. 오른쪽은 배포할 때의 연결 문자열 모양, RLS를 켜고 정책을 두지 않은 효과, 하지 않을 다섯 가지예요. 배포는 3강에서 사장님 확인을 넣은 뒤에 운영용 프로젝트를 따로 만들어서 해요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", SBC, "가장 작은 예제", "min1", "min8"), ("Search", DATC, "하나씩 보기", "p3add", "p3rls"),
         ("Clock", NXS, "비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er6"), ("Star", BRW, "실제 상황", "rt1", "rt5")]
for key, desc, start in [("intro", "들어가기", "cover"), ("p1", "왜 필요한가", "why"), ("p2", "가장 작은 예제", "min1"), ("p3", "하나씩 보기", "p3add"),
                         ("p4", "비교", "cmp1"), ("p5", "오류와 함정", "er1"), ("p6", "실제 상황", "rt1"), ("wrap", "정리", "trouble")]:
    SECTIONS[key] = {"description": desc, "start": start}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "min5", "min6", "min7", "min8",
        "p3add", "p3toggle", "p3pages", "p3del", "p3global", "p3rls", "cmp1", "cmp2", "er1", "er2", "er3", "er4", "er5", "er6",
        "rt1", "rt2", "rt3", "rt4", "rt5", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 Next.js 19강의 menus.json이 왜 배포하면 모자란지와 오늘 만들 길의 큰 그림이에요. 2파트는 SQL Editor로 표를 만들고, pg를 설치하고, DATABASE_URL을 넣고, 작은 스크립트와 lib/db.ts, data/menus.ts의 getMenus까지 가장 짧은 길로 가요. 3파트는 메뉴 추가와 품절, 바뀐 파일, Pool 개수, Data API와 pg의 차이를 하나씩 봐요. 4파트는 파일 저장과 DB 저장, 표에 닿는 두 길을 비교해요. 5파트는 자주 하는 실수 여섯 가지를 직접 내 보고, 6파트는 클라우드 연결 문자열과, 배포를 3강 뒤로 미루는 까닭을 봐요. 끝에는 막힐 때 볼 표, 정리, 한 장 요약이 있어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T06:00:00Z"}, "lists": "js", "title": "데이터베이스 사용하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
for f_ in os.listdir(OUT):
    if f_.endswith(".html") and f_[:-5] not in ORDER:
        os.remove(os.path.join(OUT, f_))
        print("removed old slide", f_)
print(len(ORDER), "slides")
for name, what in PENDING:
    print("pending shot:", name, "·", what)
