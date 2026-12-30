# Slides of FastAPI 17강, part 5 to the end. Run through gen.py after slides1.py.

def tlines(scene):
    """pytest's screen without colors, one line each."""
    return [l.rstrip() for l in clean(SC[scene][0]["out"]).split("\n")]


def trows(ls):
    """Colors for pytest lines."""
    out = []
    for l in ls:
        k = "dim" if l.startswith("(") else "err" if l.startswith(("E ", "FAILED")) or "failed" in l else "ok" if "passed" in l or "PASSED" in l else "out"
        out.append((k, l))
    return out


def med(xs):
    return sorted(xs)[len(xs) // 2]


# =====================================================================================================================
# Part 5: counting logins
# =====================================================================================================================
P5 = "5. 로그인 시도 제한하기"
g = SC["guess_free"][0]
o = [sec("guess")] + head(P5, "틀린 비밀번호를 몇 번이든 보낼 수 있는 로그인 API")
t1 = T(96, 196, 1728, [("cmd", g["cmd"])] + [("err", " ".join(clean(g["out"]).split()))], 27, "다른 터미널 · 틀린 비밀번호로 10번", min_fs=27)
o.append(t1.html())
o.append(t1.under(1, len(t1.lines) - 1, t1.lines[-1][1], RED))
yy = t1.top + t1.h + 50
o.append(card(96, yy, 844, 300, RED, "제한이 없을 때", "401을 받아도 다음 비밀번호를 바로 보낼 수 있어요. 프로그램을 쓰면 밤새 계속 보내요. 다른 사이트에서 유출된 비밀번호를 차례로 넣어 보기도 해요", 1, 38, 29))
o.append(card(980, yy, 844, 300, SRV, "제한을 추가하면", "같은 아이디로는 1분에 5번까지만 받아요. 여섯 번째부터는 비밀번호를 확인하지 않고 " + m("429 Too Many Requests", OR) + "를 보내요. 요청이 너무 많다는 상태 코드예요", 2, 38, 29))
o.append(caption(yy + 350, "횟수는 Redis에 저장해요. 서버가 두 개여도 " + b("합쳐서", RDC) + " 세야 해요", 3, size=36))
W("guess", o, "지금 로그인 API에는 횟수 제한이 없어요. 틀린 비밀번호를 10번 보내면 401이 10번 돌아올 뿐이에요. 사람은 몇 번 틀리면 그만두지만 프로그램은 멈추지 않아요. 비밀번호가 짧거나 다른 사이트에서 유출된 것과 같으면 결국 맞을 수 있어요. 그래서 같은 아이디로 짧은 시간에 너무 많이 시도하면 막아요. 상태 코드 429는 Too Many Requests, 요청이 너무 많다는 뜻이에요. 횟수를 파이썬 변수에 저장하면 서버마다 따로 세서, 서버가 두 개일 때 10번까지 시도할 수 있어요. 그래서 횟수도 Redis에 저장해요. 화면의 for 명령은 같은 curl을 10번 실행하고 상태 코드만 출력해요. 결과는 한 줄로 이어 적었어요.")

C2 = F["v/cache2"]
o = [sec("countup")] + head(P5, "횟수 증가와 만료 시간 설정을 묶어서 보내기")
a_, z_ = rng(C2, "def count_up")
ed = PYED(96, 190, 1000, C2, a_, z_, 30, fname="cache.py")
o.append(ed.html())
i1, i2, i3, i4 = 1, 2, 3, 4
o.append(ed.lsp(1, 1, 1, RDC)); o.append(ed.lsp(2, 2, 1, SRV)); o.append(ed.lsp(3, 3, 1, OR)); o.append(ed.lsp(4, 4, 1, CLI)); o.append(lspot_off(5))
x_ = 1150
for k, (t_, d_, c_) in enumerate(((m("pipeline", RDC), "명령을 모아서 한 번에 보내요", RDC), (m("incr", SRV), "이 키의 값을 1 늘려요", SRV), (m("expire(…, nx=True)", OR), "만료 시간이 없을 때만 정해요. 60초는 첫 시도부터 재요", OR), (m("execute()[0]", CLI), "두 명령의 결과 중 첫 번째, 늘어난 횟수예요", CLI))):
    o.append(note_box(x_, 200 + k * 118, 674, t_ + "<br>" + d_, c_, k + 1, 27))
yy = 690
o.append(table(96, yy, 1728, [("코드", 720), ("생기는 문제", 1008)],
               [["incr만 실행하고 expire 전에 서버가 꺼지면", "만료 시간이 없는 횟수가 남아요. 다음 시도 전까지 지워지지 않아요"], ["nx=True를 빼면", "시도할 때마다 60초가 새로 시작해서, 계속 시도하면 풀리지 않아요"]], 29, 78, attrs=fade(5), colors={(0, 1): RED, (1, 1): RED}))
W("countup", o, "cache.py에 횟수를 세는 함수를 추가해요. incr로 1을 늘리고 expire로 만료 시간을 정하는데, 두 명령을 pipeline으로 묶어요. pipeline은 명령을 모아 두었다가 execute를 호출할 때 한꺼번에 보내요. redis 패키지의 pipeline은 기본 설정에서 묶은 명령을 함께 처리해서 중간에 끊기지 않아요. 따로 보내면 incr만 실행되고 expire 전에 서버가 꺼질 수 있어요. 그러면 만료 시간이 없는 횟수가 남아요. 우리 코드에서는 다음 시도 때 만료 시간이 정해지지만, 횟수가 1일 때만 expire를 호출하는 코드라면 그 고객은 계속 막혀요. nx=True는 만료 시간이 아직 없을 때만 정하라는 뜻이에요. 첫 시도에서 60초로 정하고 그 뒤로는 바꾸지 않으므로, 60초가 지나면 키가 지워지고 다시 0부터 세요. execute는 명령마다 결과를 하나씩 담은 리스트를 반환해요. 첫 번째가 incr의 결과예요.")

o = [sec("login")] + head(P5, "비밀번호를 확인하기 전에 세고, 맞으면 횟수를 지워요")
AU = AUTH
a_, z_ = rng(AU, '@router.post("/token")', '    return {"access_token"')
k1, k2, k3 = at(AU, '    sql = "SELECT id, password_hash'), at(AU, "    if row is None or"), at(AU, "    forget(tries)")
ed = PYED(96, 184, 1728, None, 0, 0, 25, fname="auth.py", lines=cut(AU, (a_, k1), "    …", (k2 - 1, k2 + 1), "            …", (k3, z_)))
o.append(ed.html())
i1, i2, i3, i4 = ed.find("tries = f"), ed.find("count_up"), ed.find("Retry-After"), ed.find("forget(tries)")
o.append(ed.boxw(1, i1, 'f"login:{form.username}"', RDC))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "아이디마다 따로 세요", lt(PUR), 1, 26))
o.append(ed.boxw(2, i2, "count_up(tries, 60) > 5", OR))
o.append(tag(ed.end(i2) + 40, ed.cy(i2), "1분 안에 여섯 번째부터", lt(OR), 2, 26))
o.append(ed.under(3, i3, '"Retry-After": "60"', CLI))
o.append(tag(ed.end(i3) + 40, ed.cy(i3), "60초 뒤에 다시 시도하라는 헤더", lt(CLI), 3, 26))
o.append(ed.boxw(4, i4, "forget(tries)", SRV))
o.append(tag(ed.end(i4) + 40, ed.cy(i4), "성공하면 횟수 삭제", lt(SRV), 4, 26))
o.append(why("비밀번호 확인은 일부러 느리게 만든 계산이라, 막을 요청이면 계산하기 전에 끝내요.", 5))
W("login", o, "auth.py의 login 함수에 두 부분을 추가해요. 첫 부분에서는 비밀번호를 확인하기 전에 횟수를 세요. 키는 login: 뒤에 로그인 아이디를 붙여 만들어서 아이디마다 따로 세요. 쌍점은 키를 종류별로 구분하려고 쓰는 관례이고 문법은 아니에요. 다섯 번을 넘으면 바로 429를 보내요. Retry-After는 몇 초 뒤에 다시 시도하면 되는지 알려 주는 표준 헤더예요. 실제로 남은 시간은 60초보다 짧을 수 있지만 가장 긴 값을 적었어요. 둘째 부분에서는 비밀번호가 맞으면 횟수를 지워요. 그래야 두 번 틀리고 로그인한 고객이 다음에 다시 다섯 번까지 시도할 수 있어요. 13강에서 본 것처럼 비밀번호 확인은 일부러 느리게 만든 계산이라, 막을 요청에서 이 계산을 건너뛰면 서버의 부담도 줄어요. 맨 위에는 from cache import count_up, forget을 추가해요. 바뀌지 않은 줄은 줄였어요.")

lr = SC["limit"][0]
o = [sec("six")] + head(P5, "여섯 번째 시도부터 429, 로그인에 성공하면 횟수 초기화")
cd = clean(lr["out"]).split()
t1 = T(96, 190, 560, [("cmd", "for n in $(seq 7); do …")] + codes("limit", 0), 28, "다른 터미널 · 7번 틀리기")
o.append(t1.html())
o.append(t1.box(1, 6, "429", OR))
o.append(tag(t1.xs(6, "429") + 34, t1.y(6), "여섯 번째", lt(OR), 1, 26))
t2 = T(690, 190, 1134, rows_of("limit_redis"), 28, "다른 터미널 · redis-cli", fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, '"7"', RDC)); o.append(t2.under(2, 3, t2.lines[3][1], OR))
hd = [l for l in clean(SC["limit_right"][0]["out"]).split("\n")]
t3 = T(690, t2.top + t2.h + 20, 1134, [("err", hd[0]), ("hdr", next(l for l in hd if l.lower().startswith("retry-after"))), ("out", hd[-1])], 28, "맞는 비밀번호로 보낸 요청 · 막힌 동안에는 확인하지 않아요", fade(3))
o.append(t3.html())
o.append(t3.box(3, 0, "429", RED))
rs = SC["reset"]
t4 = T(96, 690, 1728, [("cmd", "for n in $(seq 4); do …"), ("err", " ".join(clean(rs[0]["out"]).split())), ("cmd", rs[1]["cmd"]), ("ok", clean(rs[1]["out"]))], 25, "1분 뒤 · 네 번 틀린 다음 성공", fade(4))
o.append(t4.html())
o.append(note_box(96, t4.top + t4.h + 20, 1728, "네 번 틀린 뒤 " + m("200", SRV) + "으로 성공하면 " + m("get login:haneul", RDC) + "이 " + m("(nil)", RDC) + "이에요. 다시 다섯 번까지 시도할 수 있어요", SRV, 4, 28))
W("six", o, "틀린 비밀번호를 일곱 번 보냈더니 다섯 번은 401, 여섯 번째부터 429예요. Redis의 login:haneul 키에는 7이 저장돼 있고 남은 시간도 보여요. 이 상태에서는 맞는 비밀번호를 보내도 429예요. 횟수가 5를 넘으면 비밀번호를 확인하지 않기 때문이에요. 고객이 이유를 알 수 있게 잠시 뒤에 다시 로그인해 달라는 안내를 함께 보내요. 1분이 지나면 키가 만료돼서 다시 로그인할 수 있어요. 아래 화면은 만료된 뒤 네 번 틀리고 다섯 번째에 맞는 비밀번호를 보낸 결과예요. 200이 오고 Redis의 횟수가 지워졌어요. for 명령은 앞에서 쓴 것과 비슷해서 줄여 적었고, 헤더도 필요한 것만 남겼어요.")

o = [sec("notstop")] + head(P5, "로그인 횟수 제한으로 막는 시도와 못 막는 시도")
NS = [["한 아이디에 비밀번호를 계속 넣기", "1분에 5번까지로 줄어요", "그래도 하루면 7,200번이라 흔한 비밀번호는 뚫릴 수 있어요"],
      ["아이디를 바꿔 가며 한두 번씩 넣기", "못 막아요", "아이디마다 따로 세요. IP 주소로도 함께 세야 해요"],
      ["관리자 아이디로 일부러 틀리기", "관리자가 로그인 못 해요", "아이디만 알면 누구나 1분씩 막을 수 있어요"],
      ["Redis가 꺼진 동안", "못 막아요", "6파트에서 제한 없이 받기로 정해요"]]
o.append(table(96, 196, 1728, [("시도", 560), ("지금 코드에서는", 440), ("알아 둘 점", 728)], NS, 28, 108, attrs=STAGGER(1, 130), colors={(0, 1): SRV, (1, 1): RED, (2, 1): RED, (3, 1): RED}))
o.append(note_box(96, 760, 1728, b("다른 방법과 함께 써요. ") + "13강의 여덟 글자 이상 비밀번호를 그대로 쓰고, 이메일 인증 번호도 더해요.", RC, 5, 32))
o.append(caption(880, "비밀번호를 계속 넣어 보는 속도를 " + b("1분에 5번", OR) + "으로 줄이는 제한이에요", 6, size=38))
W("notstop", o, "한 아이디에 비밀번호를 계속 넣는 시도는 1분에 5번으로 줄어요. 5번씩 60분, 24시간이면 하루에 7,200번이에요. 제한이 없을 때보다 훨씬 적지만 1234 같은 비밀번호는 여전히 위험해요. 아이디를 바꿔 가며 한두 번씩 넣는 시도는 막지 못해요. 이런 시도는 요청을 보낸 IP 주소로도 함께 세서 막아요. 프록시 뒤에서 고객의 실제 주소를 확인하는 방법은 19강에서 다뤄요. 셋째 줄은 횟수를 제한하면서 새로 생긴 문제예요. 관리자의 아이디를 아는 사람이 일부러 틀리면 관리자가 1분 동안 로그인하지 못해요. 그래서 막는 시간을 짧게 잡았어요. 규모가 큰 서비스에서는 아이디와 IP를 함께 세거나 캡차 같은 추가 확인을 넣어요.")

# =====================================================================================================================
# Part 6: when things go wrong
# =====================================================================================================================
P6 = "6. Redis 장애와 자주 하는 실수"
of = SC["off500"]
sv = of[0]["server"]
o = [sec("off")] + head(P6, "Redis가 꺼지자 상품 목록과 로그인이 모두 500이에요")
t1 = T(96, 196, 700, [("cmd", "docker stop my-redis"), ("cmd", of[0]["cmd"]), ("err", clean(of[0]["out"]).split("\n")[0]), ("out", clean(of[0]["out"]).split("\n")[-1])], 27, "다른 터미널")
o.append(t1.html())
o.append(t1.box(1, 2, "500", RED))
last_ = next(l for l in reversed(sv) if "ConnectionError" in l)
t2 = S_(820, 196, 1004, [sv[0], sv[1], f"(중간 {len(sv) - 3}줄은 줄였어요)", last_], 23, "서버 터미널", fade(2), min_fs=23)
o.append(t2.html())
o.append(t2.box(2, t2.find("ConnectionError"), "redis.exceptions.ConnectionError", RED))
yy = max(t1.top + t1.h, t2.top + t2.h) + 44
o.append(note_box(96, yy, 1728, b("로그인도 500이에요. ", RED) + "Redis를 호출하는 줄에서 오류가 나서 비밀번호가 맞아도 로그인하지 못해요", RED, 3, 31))
RQ = [["상품 목록", "데이터베이스에서 읽으면 돼요", "조금 느려져도 응답할 수 있어요", "계속 응답해요"], ["로그인", "횟수를 셀 수 없어요", "모두 막거나, 잠깐 제한 없이 받거나", "제한 없이 받아요"], ["문의 대화방", "메시지를 전달할 수 없어요", "다른 방법이 없어요", "연결을 끊어요"]]
o.append(table(96, yy + 84, 1728, [("기능", 300), ("Redis가 없으면", 480), ("선택할 수 있는 방법", 588), ("이 강의의 선택", 360)], RQ, 28, 84, attrs=STAGGER(4, 130), colors={(0, 3): SRV, (1, 3): OR, (2, 3): RED}))
W("off", o, "캐시를 추가하면서 장애가 날 수 있는 곳도 하나 늘었어요. Redis를 종료하자 데이터베이스는 정상인데도 상품 목록이 500이에요. 서버 터미널의 마지막 줄에는 redis.exceptions.ConnectionError가 보여요. 로그인도 같은 이유로 500이에요. 캐시는 사본이니, Redis가 꺼졌으면 캐시에 값이 없을 때처럼 데이터베이스에서 읽으면 돼요. 로그인은 횟수를 셀 수 없으니 모두 막을지, 잠깐 제한 없이 받을지 정해야 해요. 이 쇼핑몰에서는 관리자와 고객이 모두 로그인하지 못하는 문제가 더 크다고 보고 제한 없이 받기로 했어요. 은행이라면 반대로 정할 수도 있어요. 7파트에서 만들 대화방은 메시지가 Redis를 거쳐 가므로 Redis 없이는 쓸 수 없어요. 헤더와 오류의 가운데 부분은 줄였어요.")

gu = SC["guard"]
o = [sec("guard")] + head(P6, "except를 추가해서 Redis 없이도 응답하기")
a_, z_ = rng(CACHE, "def load", "    return None if saved")
ed = PYED(96, 184, 844, CACHE, a_, z_, 25, fname="cache.py")
o.append(ed.html())
o.append(ed.tint(1, 1, 4, OR, 0.22))
a2, z2 = rng(CACHE, "def count_up")
e2 = PYED(980, 184, 844, CACHE, a2, z2, 25, fname="cache.py", attrs=fade(2))
o.append(e2.html())
o.append(e2.boxw(2, e2.find("return 0"), "return 0", RED))
o.append(tag(e2.end(e2.find("return 0")) + 30, e2.cy(e2.find("return 0")), "못 세면 0을 반환", lt(RED), 2, 25))
yy = max(ed.top + ed.h, e2.top + e2.h) + 24
t1 = T(96, yy, 1100, [("cmd", "docker stop my-redis"), ("cmd", TIMED_ := gu[0]["cmd"]), ("ok", clean(gu[2]["out"])), ("cmd", "for n in $(seq 7); do …"), ("err", " ".join(clean(gu[-1]["out"]).split()))], 20, "다른 터미널", fade(3))
o.append(t1.html())
o.append(t1.box(3, t1.find("200  "), "200", SRV))
o.append(note_box(1240, yy + 10, 584, m("redis.RedisError", OR) + "<br>연결 실패와 시간 초과를 모두 포함해요. 이 오류만 잡아요", OR, 1, 27))
o.append(note_box(1240, yy + 150, 584, b("일곱 번 모두 401", RED) + "<br>Redis가 꺼진 동안에는 횟수 제한이 없어서 429도 없어요", RED, 3, 27))
o.append(caption(yy + t1.h + 26, m("save", RDC) + "와 " + m("forget", RDC) + "에도 try를 넣고, 오류가 나면 아무것도 하지 않아요", 4, size=30))
W("guard", o, "cache.py의 네 함수에 try와 except를 추가해요. load는 오류가 나면 None을 반환해요. 캐시에 값이 없을 때와 같은 결과라서 products.py는 고치지 않아도 데이터베이스에서 읽어 응답해요. count_up은 0을 반환해서 제한이 걸리지 않아요. redis.RedisError는 redis 패키지의 오류를 모두 포함하는 클래스예요. except만 적으면 Redis와 상관없는 실수까지 숨기므로 이 클래스만 잡아요. 앞에서 본 DataError도 여기에 포함돼요. 그래서 리스트를 그대로 저장하는 실수를 하면 오류 없이 접속만 100번으로 늘어요. Redis를 종료한 채로 상품 목록을 조회하면 200이고 100분의 1초쯤 걸려요. 틀린 비밀번호 일곱 번은 모두 401이에요. 오류를 잡아 넘기면 Redis가 꺼진 것을 아무도 모를 수 있어서, 19강에서 로그를 남겨요. forget도 오류를 잡아 넘겨요. Redis가 잠깐 끊긴 사이에 가격을 바꾸면 길게는 60초 동안 옛 가격이 보일 수 있어요.")

rd, rn = FACTS["retry_default"], FACTS["retry_none"]
pd_, po_ = float(re.search(r"([\d.]+)초", clean(SC["pause_default"][0]["out"])).group(1)), float(re.search(r"([\d.]+)초", clean(SC["pause_ours"][0]["out"])).group(1))
o = [sec("retry")] + head(P6, f"기본 설정으로 연결하면 꺼진 Redis를 {min(rd):.0f}초에서 {max(rd):.0f}초까지 기다려요")
i_ = next(k for k, l in enumerate(CACHE) if l.startswith("store ="))
ed = PYED(96, 190, 1728, CACHE, i_ + 1, i_ + 3, 25, fname="cache.py")
o.append(ed.html())
o.append(ed.boxw(1, 1, "socket_timeout=1", CLI))
o.append(ed.boxw(2, 1, "retry=None", OR))
y0_ = ed.top + ed.h + 34
o.append(p(f"position:absolute;left:96px;top:{y0_}px;font-size:29px;font-weight:700;color:{INK}", "Redis가 꺼졌을 때 상품 목록의 응답 시간, 다섯 번 측정", fade(2)))
mx = max(rd)
for k, v in enumerate(rd):
    w_ = 1040 * v / 10
    o.append(f'<div{WIPE(2)}{DELAY(k * 90)} style="position:absolute;left:560px;top:{y0_ + 56 + k * 42}px;width:{w_:.0f}px;height:32px;border-radius:7px;background:{RED}"></div>')
    o.append(p(f"position:absolute;left:{560 + w_ + 16:.0f}px;top:{y0_ + 54 + k * 42}px;font-size:25px;font-weight:700;color:{RED};white-space:nowrap", f"{v:.1f}초", fade(2)))
o.append(p(f"position:absolute;left:96px;top:{y0_ + 116}px;width:440px;font-size:28px;line-height:1.45;font-weight:700;color:{RED}", m("redis.Redis(host=…)", RED) + "<br>기본값 그대로", fade(2)))
yb = y0_ + 56 + 5 * 42 + 26
o.append(f'<div{WIPE(3)} style="position:absolute;left:560px;top:{yb}px;width:8px;height:32px;border-radius:4px;background:{SRV}"></div>')
o.append(p(f"position:absolute;left:590px;top:{yb - 2}px;font-size:25px;font-weight:700;color:{SRV}", f"다섯 번 모두 {max(rn):.2f}초 이내", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{yb - 4}px;width:440px;font-size:28px;font-weight:700;color:{SRV}", m("retry=None", SRV), fade(3)))
o.append(note_box(96, yb + 66, 830, b("기본값은 10번 다시 시도해요", RED) + "<br>쉬었다가 다시 연결하고, 쉬는 시간은 매번 달라요. 상품 목록은 읽을 때와 저장할 때 두 번 연결해요", RED, 4, 28))
o.append(note_box(990, yb + 66, 834, m("socket_timeout=1", CLI) + f"<br>실행 중인데 응답이 없을 때 1초만 기다려요. 멈춘 상태로 재니 {pd_:.0f}초에서 {po_:.0f}초로 줄었어요", CLI, 4, 28))
o.append(why("캐시가 없어도 데이터베이스에서 읽을 수 있으니 오래 기다릴 필요가 없어요.", 5))
W("retry", o, f"except를 추가해도 연결 설정에 따라 응답이 오래 걸릴 수 있어요. redis 패키지에서 redis.Redis(host=…)로 연결하면 실패했을 때 10번 다시 시도하는 것이 기본값이고, 시도 사이에 쉬는 시간도 조금씩 늘어요. 다섯 번 재니 상품 목록 한 번에 {min(rd):.1f}초에서 {max(rd):.1f}초가 걸렸어요. 상태 코드는 200이라 시간을 재지 않으면 찾기 어려워요. 쉬는 시간은 매번 다르게 정해져서 잴 때마다 결과가 달라요. 우리가 쓰는 from_url은 redis {PK['redis']}에서 다시 시도하지 않아요. 하지만 연결을 만드는 방법이나 버전에 따라 달라지지 않게 retry=None을 적어 둬요. socket_timeout=1은 Redis가 실행 중인데 응답하지 않는 경우에 필요해요. docker pause로 멈춰 놓고 재니 기본값은 {pd_:.1f}초, 1초로 정하면 {po_:.1f}초였어요. 읽을 때와 저장할 때 두 번 기다려서 정한 시간의 두 배예요. 멈춘 상태의 시간은 한 번씩만 쟀어요.")

sh_ = SC["shape"]
sv = sh_[0]["server"]
o = [sec("shape")] + head(P6, "모델에 필드를 추가하자 캐시의 옛 목록 때문에 500이 나요")
MN = F["v/models_new"]
a_, z_ = rng(MN, "class Product(BaseModel)")
ed = PYED(96, 190, 700, MN, a_, a_ + 5, 27, fname="models.py")
o.append(ed.html())
o.append(ed.boxw(1, 5, "isNew: bool", OR))
k_ = next(k for k, l in enumerate(sv) if l.startswith("fastapi.exceptions.ResponseValidationError"))
cut_ = lambda l: l if len(l) < 76 else l[:74] + "…"
t1 = S_(830, 190, 994, [sv[0], f"(중간 {k_ - 1}줄은 줄였어요)", cut_(sv[k_]), cut_(sv[k_ + 1].strip())] + ([f"(아래 {len(sv) - k_ - 2}줄은 줄였어요)"] if len(sv) - k_ - 2 else []), 23, "서버 터미널", fade(1), min_fs=20)
o.append(t1.html())
i_ = t1.find("'missing'")
o.append(t1.box(1, i_, "'missing'", RED))
yy = max(ed.top + ed.h, t1.top + t1.h) + 34
o.append(note_box(96, yy, 1728, "코드에는 틀린 곳이 없어요. 모델을 바꾸기 전에 저장한 " + b("isNew가 없는 목록", RED) + "이 캐시에 남아 있어서 나는 오류예요", RED, 2, 31))
r_ = [("cmd", "docker exec my-redis redis-cli del products"), ("out", re.search(r"\d+", clean(SC["shape_redis"][0]["out"])).group(0)), ("cmd", sh_[1]["cmd"]), ("out", first_product(clean(sh_[1]["out"])))]
t2 = T(96, yy + 90, 1728, r_, 25, "다른 터미널 · shop-api", fade(3))
o.append(t2.html())
o.append(t2.box(3, 3, '"isNew":false', SRV))
o.append(note_box(96, t2.top + t2.h + 30, 1728, b("고치기: ", SRV) + "모델을 바꿀 때 키도 " + m('"products:2"', SRV) + "처럼 바꿔요. 옛 서버와 새 서버가 서로의 캐시를 읽지 않아요", SRV, 4, 31))
W("shape", o, "캐시를 쓰는 서버에서 모델을 바꿔 배포한 직후에 자주 나는 오류예요. 신상품을 표시하려고 Product에 isNew를 추가하고 SQL도 고쳤는데 상품 목록이 500이에요. 서버 터미널에는 ResponseValidationError와 missing, isNew가 보여요. 응답을 검사했더니 있어야 할 필드가 없다는 뜻이에요. Redis에는 모델을 바꾸기 전에 저장한 목록이 남아 있기 때문이에요. 60초가 지나면 만료되지만 그동안 모든 고객이 오류를 봐요. 급하면 키를 지우고, 배포할 때는 키를 products:2처럼 바꿔요. 새 코드는 새 키만 읽으므로 오류가 나지 않아요. 여기서는 redis-cli 명령을 한 줄로 실행했어요. 이렇게 실행하면 (integer) 없이 숫자만 나와요. 확인한 뒤 isNew는 되돌렸어요.")

o = [sec("nocache")] + head(P6, "캐시에 저장하면 안 되는 데이터 구분하기")
NC = [["상품 목록", "네", "네. 60초", "저장해요"], ["고객센터 운영 시간, 공지", "네", "네. 10분", "저장해요"], ["내 주문 목록", "아니요. 사람마다 달라요", "아니요", "저장 안 해요"], ["주문을 받을 때의 가격과 재고", "네", "아니요. 금액이 틀려요", "저장 안 해요"], ["로그인한 사람의 정보", "아니요", "아니요. 권한이 남아요", "저장 안 해요"]]
o.append(table(96, 190, 1728, [("데이터", 520), ("모두에게 같은 응답인가요?", 500), ("조금 전 값이어도 되나요?", 428), ("캐시에", 280)], NC, 29, 88, attrs=STAGGER(1, 120), colors={(0, 3): SRV, (1, 3): SRV, (2, 3): RED, (3, 3): RED, (4, 3): RED}))
ed = PYED(96, 730, 900, ['orders = load("orders")', "if orders is None:", "    …"], 1, 3, 27, fname="wrong_orders.py", attrs=fade(2))
o.append(ed.html())
o.append(ed.boxw(2, 0, '"orders"', RED))
o.append(note_box(1040, 742, 784, b("키에 회원 번호가 없어요", RED) + "<br>하늘이 먼저 조회하면 바다에게 하늘의 주문이 보여요. 오류도 나지 않아요", RED, 2, 31))
W("nocache", o, "캐시에 저장하기 전에 표의 두 질문을 확인해요. 하나라도 아니요라면 저장하지 않는 쪽이 안전해요. 가장 위험한 것은 사람마다 다른 응답이에요. 내 주문 목록을 orders라는 키 하나에 저장하면, 먼저 조회한 하늘의 주문이 60초 동안 모두에게 보여요. 오류가 나지 않아서 고객이 알려 주기 전에는 모를 수 있어요. 화면의 코드는 설명하려고 적은 틀린 예예요. 꼭 저장해야 한다면 orders:3처럼 키에 회원 번호를 넣어요. 다만 내 주문 목록은 자주 바뀌고 한 사람만 조회해서 캐시로 줄어드는 접속이 적어요. 로그인한 사람의 정보를 저장하면 관리자 권한을 뺀 사람이 한동안 관리자로 남아요. 상품 목록의 가격과 재고는 60초 늦어도 괜찮지만, 주문을 받을 때는 데이터베이스의 값을 써요. 10분은 예로 든 시간이에요.")

# =====================================================================================================================
# Part 7: two servers
# =====================================================================================================================
P7 = "7. 서버 두 개를 실행할 때"
tr_ = lambda s: [("cmd", SC[s][0]["cmd"])] + [("err" if "없음." in l else "ok", l) for l in clean(SC[s][0]["out"]).split("\n")]
o = [sec("split")] + head(P7, "서버를 하나 더 실행하면 문의 대화방이 나뉘어요")
t1 = T(96, 190, 860, [("cmd", "uv run fastapi dev --port 8001")], 28, "세 번째 터미널 · 두 번째 서버")
o.append(t1.html())
o.append(t1.under(1, 0, "--port 8001", OR))
t2 = T(96, t1.top + t1.h + 22, 1728, tr_("two_old"), 28, "다른 터미널 · 고객은 8000번, 관리자는 8001번", fade(2))
o.append(t2.html())
o.append(t2.box(2, 2, "없음. 2초를 기다렸어요", RED))
yy = t2.top + t2.h + 50
for x_, nm, who, c in ((330, "8000번 서버", "고객", CLI), (1010, "8001번 서버", "관리자", OR)):
    o.append(f'<div{fade(3)} style="position:absolute;left:{x_}px;top:{yy}px;width:580px;height:250px;box-sizing:border-box;border:4px solid {SRV};border-radius:20px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_ + 28}px;top:{yy + 16}px;font-size:28px;font-weight:700;color:{SRV}", nm, fade(3)))
    o.append(p(f"position:absolute;left:{x_ + 28}px;top:{yy + 72}px;width:524px;height:140px;box-sizing:border-box;border:3px dashed {c};border-radius:14px;padding:20px 24px;font-family:{MONO};font-size:27px;line-height:1.6;color:{INK}", f"rooms = {{<br>&#160;&#160;1: [{who}의 소켓] }}", fade(3)))
o.append(pill(960, yy + 125, "✕", RED, 3, 34))
o.append(caption(yy + 290, "같은 1번 대화방인데 " + m("rooms", RED) + "가 파이썬 변수라 서버마다 따로 있어요. 5쪽과 같은 문제예요", 4, size=33))
W("split", o, "고객이 늘어서 서버를 하나 더 실행했어요. 같은 폴더에서 포트만 8001로 바꿔 실행하면 돼요. 실습 파일 two_rooms.py에서는 고객이 8000번, 관리자가 8001번으로 같은 대화방에 연결해요. 고객이 메시지를 하나 보내면 두 사람이 받은 메시지를 각각 출력해요. 고객은 자기 메시지를 돌려받았지만 관리자는 2초를 기다려도 받지 못했어요. 16강에서 만든 rooms는 파이썬 딕셔너리예요. 8000번 서버의 rooms에는 고객의 소켓만, 8001번 서버의 rooms에는 관리자의 소켓만 있어요. 상품 목록을 변수에 저장했을 때와 같은 문제예요. 이번에는 값을 저장하는 대신 다른 서버로 메시지를 전달해야 해요.")

ps = SC["pubsub"]
def subs(t): return [l for l in clean(t).split("\n") if l.strip() and not l.startswith("Reading messages")]
o = [sec("pubsub")] + head(P7, "publish한 메시지는 구독 중인 모두에게 바로 전달돼요")
t1 = T(96, 190, 844, [("rcmd", PROMPT + " " + ps[0]["cmd"])] + [("out", l) for l in subs(ps[0]["out"])] + [("ok", l) for l in subs(ps[0]["heard"])], 27, "첫 번째 redis-cli · 구독하는 쪽")
o.append(t1.html())
t2 = T(980, 190, 844, [("rcmd", PROMPT + " " + ps[1]["cmd"]), ("out", clean(ps[1]["out"])), ("rcmd", PROMPT + " " + ps[2]["cmd"]), ("out", clean(ps[2]["out"]))], 27, "두 번째 redis-cli · 발행하는 쪽", fade(1))
o.append(t2.html())
o.append(t2.under(1, 0, "chat:1", RDC)); o.append(t1.box(1, 6, '"hello"', SRV))
o.append(t2.box(2, 3, "(integer) 0", RED))
o.append(note_box(980, t2.top + t2.h + 24, 844, "결과는 " + b("메시지를 받은 구독자 수", RDC) + "예요. 구독자가 없으면 0이고, 메시지는 " + b("사라져요", RED), RED, 2, 29))
yy = max(t1.top + t1.h, t2.top + t2.h + 130) + 40
for x_, nm, c_, sb in ((96, "고객", CLI, "8000번"), (470, "8000번 서버", SRV, "publish"), (930, "Redis", RDC, "chat:1"), (1390, "8001번 서버", SRV, "subscribe")):
    w_ = 200 if x_ == 96 else 280
    o.append(nbox(x_, yy, w_, 110, nm, c_, sb, 3, fs=28))
o.append(nbox(1390 + 330, yy, 104, 110, "관리자", OR, None, 3, fs=24))
for a, z in ((300, 464), (754, 924), (1214, 1384), (1674, 1716)):
    o.append(arrow(a, yy + 55, z, yy + 55, RDC, 4, 6, 18))
o.append(caption(yy + 146, "각 서버는 자기에게 연결된 소켓으로만 보내요. 8000번 서버도 같은 채널을 구독해서 고객에게 다시 보내요", 4, size=29))
W("pubsub", o, "Redis의 pub/sub는 메시지를 전달하는 기능이에요. subscribe로 채널을 구독하고, publish로 채널에 메시지를 보내요(발행). 채널은 메시지를 주고받는 이름이에요. redis-cli를 두 개 실행해 보면 한쪽에서 publish한 메시지가 다른 쪽에 바로 나와요. publish의 결과는 메시지를 받은 구독자 수예요. 구독자가 없는 chat:2에 보내면 0이고, 그 메시지는 어디에도 저장되지 않아서 나중에 구독해도 받지 못해요. 값을 저장하는 set과 다른 점이에요. 대화방에서는 서버마다 대화방 이름의 채널을 구독하고, 고객의 메시지를 받은 서버가 publish해요. 그러면 구독 중인 모든 서버가 메시지를 받아 자기에게 연결된 소켓으로 보내요. 처음에 나오는 Reading messages 줄은 줄였어요.")

o = [sec("passon")] + head(P7, "create_task로 Redis와 고객의 메시지를 함께 기다리기")
a_, z_ = rng(CHAT, "async def pass_on", "        await socket.close(1011")
ed = PYED(96, 180, 1108, CHAT, a_, z_, 25, fname="chat.py", lh=1.35)
o.append(ed.html())
i_ = next(k for k, l in enumerate(CHAT) if "create_task" in l)
e2 = PYED(96, ed.top + ed.h + 16, 1108, CHAT, i_ + 1, i_ + 1, 25, fname="chat.py", attrs=fade(2))
o.append(e2.html())
o.append(ed.boxw(1, ed.find("listen()"), "channel.listen()", RDC))
o.append(e2.boxw(2, 0, "asyncio.create_task", CLI))
o.append(ed.boxw(1, ed.find("except"), "except RedisError", RED))
o.append(note_box(1236, 190, 588, b("Redis 메시지를 소켓으로 전달", RDC) + "<br>메시지가 오면 소켓으로 보내요. Redis 연결이 끊기면 소켓도 닫아서 고객에게 알려요", RDC, 1, 28))
o.append(note_box(1236, e2.top + 4, 588, m("create_task", CLI) + "<br>작업을 시작하고 바로 다음 줄을 실행해요. 끝날 때까지 기다리지 않아요", CLI, 2, 28))
yy = e2.top + e2.h + 50
L0, LW = 96, 1728
for k, (nm, c, words) in enumerate((("pass_on", RDC, ["관리자 메시지를 기다리는 중", "보내기", "기다리는 중", "보내기", "기다리는 중"]), ("while True", CLI, ["고객 메시지 대기 중", "publish", "기다리는 중", "", ""]))):
    y_ = yy + 52 + k * 96
    o.append(p(f"position:absolute;left:96px;top:{y_ + 12}px;width:230px;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", nm, fade(3)))
    segs = ((0, 560, 0), (560, 170, 1), (730, 330, 0), (1060, 170, 1), (1230, 260, 0)) if k == 0 else ((0, 300, 0), (300, 190, 1), (490, 1000, 0))
    for j, (sx, sw, on) in enumerate(segs):
        o.append(f'<div{fade(3)} style="position:absolute;left:{334 + sx}px;top:{y_}px;width:{sw - 6}px;height:68px;box-sizing:border-box;border-radius:10px;{"background:" + c if on else "background:#E9EBF0;border:2px dashed #9AA3B2"};display:flex;align-items:center;justify-content:center">'
                 + p(f"font-size:24px;font-weight:700;color:{'#FFFFFF' if on else SUB};white-space:nowrap", words[j]) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:29px;font-weight:700;color:{INK}", "소켓 하나에서 두 작업을 함께 실행해요", fade(3)))
o.append(note_box(96, yy + 266, 1728, b("await만 쓰면 둘 중 하나만 기다려요. ", RED) + m("gather", SUB) + "는 모두 끝나야 다음 줄로 가서 끝나지 않는 작업에는 맞지 않아요", RED, 4, 30))
W("passon", o, "대화방을 처리하는 함수는 두 가지를 함께 기다려야 해요. 고객이 소켓으로 보내는 메시지와, Redis로 들어오는 다른 사람의 메시지예요. 어느 쪽이 먼저 올지는 알 수 없어요. pass_on은 구독 중인 채널에 메시지가 오면 소켓으로 보내는 함수예요. listen은 메시지가 올 때마다 하나씩 반환하고 스스로 끝나지 않아요. 처음에는 구독을 시작했다는 알림이 오기 때문에 type이 message인 것만 보내요. async for는 다음 값이 올 때까지 기다리면서 하나씩 꺼내는 반복문이에요. Redis와의 연결이 끊기면 RedisError가 나요. 이 오류를 처리하지 않으면 pass_on만 끝나서, 소켓은 연결돼 있는데 메시지가 오지 않아요. 그래서 소켓을 닫아 고객이 다시 접속하게 해요. 1011은 서버 쪽 문제로 닫는다는 코드예요. pass_on을 await로 호출하면 그 줄에서 계속 기다리느라 고객이 보낸 메시지를 받지 못해요. 그래서 asyncio.create_task로 시작해요. create_task는 작업을 이벤트 루프에 등록하고, 끝나기를 기다리지 않고 다음 줄을 실행해요. 15강의 gather는 여러 작업이 모두 끝나기를 기다리므로 끝나지 않는 작업에는 맞지 않아요. create_task가 반환한 값은 변수에 저장해요. 나중에 작업을 취소할 때 쓰고, 저장하지 않으면 작업이 끝나기 전에 파이썬이 정리해 버릴 수 있어요. 아래 막대는 설명하려고 그린 그림이에요.")

o = [sec("talk")] + head(P7, "받은 메시지는 publish하고, 연결이 끊기면 작업을 취소해요")
i_ = next(k for k, l in enumerate(CHAT) if l.startswith('    room = f"chat:'))
ed = PYED(96, 184, 1728, CHAT, i_ + 1, len(CHAT), 25, fname="chat.py")
o.append(ed.html())
i1, i2, i3, i4 = ed.find("subscribe"), ed.find("create_task"), ed.find("store.publish"), ed.find("hearing.cancel()")
for od_, i_, w_, c_, t_ in ((1, i1, "channel.subscribe(room)", RDC, "먼저 채널을 구독하고"), (2, i2, "asyncio.create_task(pass_on(channel, socket))", CLI, "Redis 메시지는 따로 전달하고"), (3, i3, "store.publish", OR, None), (4, i4, "hearing.cancel()", RED, "소켓이 닫히면 작업 취소")):
    o.append(ed.boxw(od_, i_, w_, c_))
    if t_:
        o.append(tag(ed.end(i_) + 36, ed.cy(i_), t_, lt(c_), od_, 26))
yy = ed.top + ed.h + 26
o.append(note_box(96, yy, 830, m("async def", OR) + " 안이라서 " + m("redis.asyncio", CLI) + "의 Redis를 써요. 함수 이름은 같고 앞에 " + m("await", CLI) + "를 붙여요", CLI, 2, 28))
o.append(note_box(990, yy, 834, "소켓에 직접 보내던 " + m("rooms", RED) + "와 " + m("send_all", RED) + "은 지웠어요. 내가 보낸 메시지도 Redis를 거쳐 돌아와요", RED, 3, 28))
W("talk", o, "chat.py의 뒷부분이에요. 토큰을 확인하는 앞부분은 16강과 같아요. 채널 이름은 chat: 뒤에 고객 번호를 붙여요. 먼저 subscribe로 구독하고, create_task로 pass_on을 시작해요. 그다음에는 고객의 메시지를 받아 publish하는 일을 반복해요. 메시지를 받은 서버가 소켓에 직접 보내지는 않아요. 같은 서버도 채널을 구독하고 있어서 내가 보낸 메시지도 Redis를 거쳐 돌아와요. 그래서 rooms와 send_all을 지웠어요. 고객이 연결을 끊으면 WebSocketDisconnect가 나고, finally에서 cancel로 pass_on 작업을 취소해요. 취소하지 않으면 닫힌 소켓에 계속 보내려고 해요. cache.py의 함수는 def 함수에서 호출하니 redis.Redis를 쓰고, 여기는 async def라서 redis.asyncio의 Redis를 써요. 15강에서 본 것처럼 async def 안에서 블로킹 함수를 호출하면 다른 요청까지 멈춰요. 소켓마다 Redis 연결을 두 개까지 써요. 구독에 하나, publish할 때 하나예요. 수천 명이 접속하는 서비스라면 서버마다 구독을 하나만 두고 소켓에 나눠 보내는 방식으로 바꿔요. Redis가 꺼져 있으면 대화방에 연결하지 못해요.")

o = [sec("joined")] + head(P7, "8000번의 고객과 8001번의 관리자가 같은 대화방을 써요")
t1 = T(96, 196, 1728, tr_("two_new"), 30, "다른 터미널 · 서버 두 개를 실행한 상태")
o.append(t1.html())
o.append(t1.box(1, 2, "haneul: 언제 배송돼요?", SRV))
r_ = [("cmd", SC["two_product"][0]["cmd"]), ("out", clean(SC["two_product"][0]["out"]))] + list_rows("two_product", 1) + list_rows("two_product", 2)
t2 = T(96, t1.top + t1.h + 24, 1728, r_, 23, "다른 터미널 · 가격은 8000번에서만 바꿨어요", fade(2), min_fs=23)
o.append(t2.html())
o.append(t2.box(3, t2.find('"price":4900', 1), '"price":4900', SRV))
o.append(t2.box(3, t2.find('"price":4900', 2), '"price":4900', SRV))
yy = t2.top + t2.h + 36
o.append(note_box(96, yy, 1728, b("5쪽에서 옛 가격이 나온 8001번도 이제 4,900원이에요. ", SRV) + "같은 Redis를 쓰니 8000번에서 지우면 8001번도 새로 읽어요", SRV, 3, 31))
o.append(caption(yy + 120, "로그인 횟수도 함께 세요. 8000번에서 세 번, 8001번에서 두 번 틀리면 Redis의 값은 " + b(FACTS["two_login"], OR) + "예요", 4, size=33))
W("joined", o, "chat.py를 바꾸고 같은 two_rooms.py를 실행하니 관리자도 메시지를 받았어요. 고객의 메시지가 8000번 서버, Redis, 8001번 서버를 거쳐 관리자에게 전달됐어요. 브라우저에서도 확인할 수 있어요. 창 하나는 localhost:8000/chat, 다른 하나는 localhost:8001/chat을 열고 아이디와 대화방 번호를 넣으세요. 아래 화면은 1파트에서 변수에 저장했을 때 옛 가격이 나왔던 요청을 다시 보낸 결과예요. 가격은 8000번에서만 바꿨는데 8001번에서도 새 가격이 나와요. 두 서버가 같은 캐시를 읽기 때문이에요. 로그인 횟수도 두 서버의 시도를 합쳐서 세요. 서버를 늘리기 전에는 파이썬 변수에 저장해 둔 데이터가 있는지부터 확인해요. 화면의 목록은 첫 상품만 남기고 줄였어요.")

CF = F["s207/conftest.py"]
o = [sec("tests")] + head(P7, "테스트는 Redis의 1번 데이터베이스를 쓰고 매번 비워요")
i_ = next(k for k, l in enumerate(CF) if '"redis_url"' in l)
ed = PYED(96, 176, 1728, CF, i_ + 1, i_ + 4, 25, fname="conftest.py")
o.append(ed.html())
o.append(ed.boxw(1, 0, "localhost:6379/1", RDC))
o.append(tag(ed.end(0) + 30, ed.cy(0), "앱이 쓰는 0번은 그대로", lt(PUR), 1, 26))
o.append(ed.under(2, 2, "store.flushdb()", OR))
o.append(tag(ed.end(2) + 30, ed.cy(2), "1번만 비워요", lt(OR), 2, 26))
tn = [re.sub(r"\s+\[ *\d+%\]", "", l).replace("test_cache.py::", "") for l in tlines("t_new") if "::" in l]
t1 = T(96, ed.top + ed.h + 14, 1000, [("cmd", "uv run pytest test_cache.py -v")] + trows(tn), 24, "다른 터미널 · 출력 중 다섯 줄", fade(3))
o.append(t1.html())
o.append(note_box(1140, t1.top + 10, 684, b("데이터베이스만 고쳤는데 옛 값") + "이 나오면 캐시에서 읽은 응답이에요", RDC, 3, 28))
o.append(note_box(1140, t1.top + 124, 684, b("Redis가 꺼진 상황", OR) + "은 1번 포트로 만들어요. 쓰는 프로그램이 없는 포트라 연결이 바로 실패해요", OR, 3, 28))
tm = tlines("t_mut")
fl = next(l for l in tm if l.startswith("FAILED"))
t2 = T(96, t1.top + t1.h + 14, 1728, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]) + [("dim", '(clear_products에서 forget("products")를 지우고 다시 실행)'), ("cmd", "uv run pytest")] + trows([fl if len(fl) < 120 else fl[:116] + "…", tm[-1].strip("= ")]), 23, "다른 터미널 · shop-api", fade(4), min_fs=20)
o.append(t2.html())
o.append(t2.box(4, 1, "41 passed", SRV))
W("tests", o, "Redis 서버 하나에는 번호가 붙은 데이터베이스가 16개 있고, 주소 끝의 숫자로 골라요. 앱은 0번, 테스트는 1번을 써요. PostgreSQL의 데이터베이스를 shop_demo와 shop_test로 나눈 것과 같아요. 테스트마다 시작할 때 flushdb로 1번 데이터베이스를 비워요. 비우지 않으면 앞 테스트에서 센 로그인 횟수가 남아서 다음 테스트가 429를 받아요. flushall은 모든 데이터베이스를 비우니 쓰지 마세요. 첫 번째 테스트는 상품 목록을 한 번 조회한 다음 데이터베이스의 가격을 직접 바꿔요. 그래도 처음 가격이 나오면 캐시에서 읽은 응답이에요. 세 번째 테스트는 아무 프로그램도 쓰지 않는 1번 포트로 연결해서 Redis가 꺼진 상황을 만들어요. 16강까지의 36개에 5개를 더해 41개예요. clear_products에서 캐시를 지우는 줄을 빼면 test_change_clears_cache가 실패해요. 다만 커밋하기 전에 지우는 실수는 이 테스트로 찾지 못해요. 테스트에서는 연결 하나를 같이 쓰고 커밋하지 않기 때문이에요. 그 실수는 race.py로 확인했어요.")

o = [sec("left")] + head(P7, "Redis를 추가한 뒤에도 남은 일")
LF = [["영수증 메일 때문에 주문이 3초 걸려요", "주문을 처리하면서 메일도 보내요", "18강 작업 큐. 같은 Redis를 이어서 써요"],
      ["다시 접속하면 앞의 대화가 없어요", "publish한 메시지는 저장되지 않아요", "messages 테이블을 만들어 저장해요"],
      ["Redis가 꺼져도 알 방법이 없어요", "except에서 기록 없이 넘어가요", "19강 배포 준비. except에 로그 남기기"],
      ["고객 150명이 한꺼번에 조회해요", "캐시가 비면 모두 데이터베이스에서 읽어요", "19강의 연결 풀"]]
o.append(table(96, 196, 1728, [("상황", 560), ("지금 코드", 620), ("해결 방법", 548)], [[e(c) for c in r] for r in LF], 29, 116, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(4)}))
o.append(note_box(96, 790, 1728, b("배포할 때는 Redis에 비밀번호를 걸고 외부 접속을 막아요. ", RED) + "비밀번호 없이 인터넷에 열린 Redis는 누구나 데이터를 읽고 지울 수 있어요. 비밀번호를 넣은 주소는 " + m("REDIS_URL", RDC) + "로 받아요.", RED, 2, 31))
W("left", o, "영수증 메일을 보내는 일처럼 오래 걸리는 일은 작업 큐에 저장해 두고 나중에 처리해요. 18강에서 이 강의의 Redis를 이어서 쓰며 직접 만들어요. 대화방 메시지는 그 순간 구독 중인 사람에게만 전달돼요. 지난 대화를 보여 주려면 PostgreSQL에 저장해야 해요. except에서 기록 없이 넘어가면 Redis가 며칠 동안 꺼져 있어도 알 수 없어요. 19강에서 로그 남기는 방법을 배우면 이 except에도 한 줄씩 넣어요. 캐시가 막 지워진 순간에 고객이 몰리면 요청 여러 개가 함께 데이터베이스에서 읽어요. 상품이 네 개인 지금은 문제가 없지만, 조회가 아주 많은 서비스에서는 요청 하나만 데이터베이스에서 읽고 나머지는 기다리게 하는 방법을 더 써요. 배포할 때는 보안도 확인해요. 비밀번호 없는 Redis를 인터넷에 열어 두면 안 돼요. 클라우드에서는 같은 네트워크 안에서만 접속하게 하고 비밀번호를 걸어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "오류 해결 표")
TRB = [("redis.exceptions.ConnectionError", "Redis가 꺼져 있어요", "docker start my-redis"),
       ("바꾼 가격이 안 보여요", "캐시를 안 지웠거나 커밋 전에 지웠어요", "clear_products를 맨 앞에"),
       ("DataError: Invalid input of type", "리스트를 그대로 저장했어요", "json.dumps(products)"),
       ("ResponseValidationError … missing", "캐시에 옛 모델의 목록이 남았어요", "redis-cli del products"),
       ("캐시를 써도 접속이 줄지 않아요", "Depends(get_conn)이 남아 있어요", "with connect() as conn:"),
       ("맞는 비밀번호인데 429예요", "1분에 다섯 번을 넘겼어요", "60초 기다리기"),
       ("redis_url … Extra inputs", "settings.py에 redis_url이 없어요", "settings.py부터 고치기")]
o.append(table(96, 190, 1728, [("증상", 640), ("원인", 560), ("해결", 528)], [[e(c) for c in r] for r in TRB], 26, 96, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "둘째 줄과 다섯째 줄은 오류가 나지 않아서 직접 재야 알 수 있어요. 옛 가격이 남는지는 race.py로, 접속 횟수는 count.py로 확인해요. 응답이 이상하면 redis-cli에서 ttl과 get으로 무엇이 저장돼 있는지부터 봐요. del로 키를 지우고 다시 요청하면 캐시 때문인지 바로 알 수 있어요. 마지막 줄은 .env에 REDIS_URL을 먼저 적었을 때 나는 오류예요. 우리 설정은 모르는 이름이 있으면 서버를 시작하지 않아요.")

o = [sec("recap")] + head(PW_, "원본은 데이터베이스에, 잠깐 쓸 값은 Redis에")
RCP = [("상품 목록", "set … ex 60, get", f"접속 100번이 {n1}번", "데이터베이스에서 읽기"), ("바뀐 가격", "커밋한 다음에 delete", "옛 가격이 5번에서 0번으로", "60초 뒤에 만료"),
       ("로그인 횟수", "incr와 expire를 묶어서", "여섯 번째부터 429", "제한 없이 받기"), ("문의 대화방", "publish, subscribe", "두 서버가 같은 대화방", "대화방 연결 불가")]
o.append(table(96, 196, 1728, [("기능", 300), ("Redis에서 쓴 명령", 500), ("확인한 결과", 480), ("Redis가 꺼지면", 448)], [[e(c) for c in r] for r in RCP], 29, 104, attrs=STAGGER(1, 100), colors={(r, 1): RDC for r in range(4)}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:740px;width:1728px;height:190px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "배송비 GET /delivery-fees도 30초만 캐시에 저장해 보세요. 택배사 세 곳이 모두 응답했을 때만 저장해야 해요. 한 곳이 빠진 목록을 저장하면 어떤 일이 생길지 먼저 적고 시작하세요.") + '</div>')
W("recap", o, "원본은 항상 데이터베이스에 두고, Redis에는 잠깐 쓸 값만 저장해요. 상품 목록은 60초 동안 저장하고, 상품이 바뀌면 커밋한 다음에 지워요. 로그인은 횟수를 세어 여섯 번째 시도부터 막아요. 대화방은 publish와 subscribe로 두 서버를 연결해요. 표의 마지막 열에는 Redis가 꺼졌을 때 기능마다 어떻게 처리하는지 적었어요. 혼자 해 볼 문제는 배송비 저장하기예요. read_fees는 async def라서 cache.py의 load를 그대로 호출하면 짧은 시간이지만 다른 요청을 막아요. asyncio.to_thread로 감싸거나 redis.asyncio를 쓰세요. 새벽배송이 늦어 두 곳만 있는 목록을 저장하면 30초 동안 모든 고객에게 두 곳만 보여요. 18강에서는 오래 걸리는 일을 작업 큐에 맡겨요.")

# ---------- order and toc ----------
PARTS = [("Activity", RED, "캐시가 필요한 이유", "every", "where"), ("Chat", RDC, "Redis 명령어 익히기", "run", "json"),
         ("Clock", SRV, "상품 목록 60초 저장하기", "aside", "conn"), ("Warning", OR, "가격을 바꾼 뒤 캐시 지우기", "stale", "zero"),
         ("Lock", CLI, "로그인 시도 제한하기", "guess", "notstop"), ("Code", RED, "Redis 장애와 자주 하는 실수", "off", "nocache"),
         ("Link", TEAL, "서버 두 개를 실행할 때", "split", "left")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng_ = f"{page[a_]}–{page[b_]}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng_}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 오류 해결 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 상품 목록을 조회할 때마다 데이터베이스에 접속하는 횟수를 재요. 2파트에서 Redis 명령을 직접 실행해 보고, 3파트에서 상품 목록을 60초 동안 저장해요. 4파트에서는 가격을 바꿨는데 옛 가격이 다시 저장되는 문제를 만들어 보고 고쳐요. 이 강의에서 가장 어려운 부분이에요. 5파트는 로그인 시도 제한, 6파트는 Redis가 꺼졌을 때의 처리와 자주 하는 실수예요. 7파트에서는 서버를 두 개 실행하고 16강의 대화방을 Redis로 연결해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "Redis로 캐시와 요청 제한", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
