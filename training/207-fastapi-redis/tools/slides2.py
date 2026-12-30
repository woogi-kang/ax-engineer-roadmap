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
P5 = "5. 로그인 횟수 세기"
g = SC["guess_free"][0]
o = [sec("guess")] + head(P5, "틀린 비밀번호를 몇 번이고 넣어 볼 수 있어요")
t1 = T(96, 196, 1728, [("cmd", g["cmd"])] + [("err", " ".join(clean(g["out"]).split()))], 27, "다른 터미널 · 틀린 비밀번호로 10번", min_fs=27)
o.append(t1.html())
o.append(t1.under(1, len(t1.lines) - 1, t1.lines[-1][1], RED))
yy = t1.top + t1.h + 50
o.append(card(96, yy, 844, 300, RED, "지금은", "401을 받으면 다음 비밀번호를 넣으면 돼요. 사람 손으로는 몇 번이지만, 프로그램은 밤새 쉬지 않고 넣어요. 다른 곳에서 새어 나간 비밀번호 목록을 차례로 넣어 보기도 해요", 1, 38, 29))
o.append(card(980, yy, 844, 300, SRV, "이렇게 바꿔요", "같은 이름으로는 1분에 5번까지만 받아요. 여섯 번째부터는 비밀번호를 확인하지도 않고 " + m("429 Too Many Requests", OR) + "를 보내요. 너무 많이 보냈다는 상태 코드예요", 2, 38, 29))
o.append(caption(yy + 350, "세는 자리는 Redis예요. 서버가 두 개여도 " + b("같은 숫자", RDC) + "를 세야 하니까요", 3, size=36))
W("guess", o, "로그인 주소에는 횟수 제한이 없어요. 틀린 비밀번호를 10번 넣어도 401만 10번 돌아와요. 사람이라면 몇 번 하다 말지만 프로그램은 멈추지 않아요. 비밀번호가 짧거나 다른 사이트에서 새어 나간 것이라면 언젠가 맞아요. 그래서 같은 이름으로 짧은 시간에 너무 많이 시도하면 막아요. 상태 코드 429는 Too Many Requests, 요청이 너무 많다는 뜻이에요. 파이썬 변수에 세면 서버마다 따로 세서, 서버가 두 개면 10번까지 넣을 수 있어요. 그래서 이것도 Redis에 세요. 명령의 for 줄은 같은 curl을 10번 되풀이하고 상태 코드만 찍어요. 숫자는 한 줄로 이어 적었어요." + REALN)

C2 = F["v/cache2"]
o = [sec("countup")] + head(P5, "세기와 수명 붙이기를 묶어서 한 번에 보내요")
a_, z_ = rng(C2, "def count_up")
ed = PYED(96, 190, 1000, C2, a_, z_, 30, fname="cache.py")
o.append(ed.html())
i1, i2, i3, i4 = 1, 2, 3, 4
o.append(ed.lsp(1, 1, 1, RDC)); o.append(ed.lsp(2, 2, 1, SRV)); o.append(ed.lsp(3, 3, 1, OR)); o.append(ed.lsp(4, 4, 1, CLI)); o.append(lspot_off(5))
x_ = 1150
for k, (t_, d_, c_) in enumerate(((m("pipeline", RDC), "명령을 모아 뒀다가 한 묶음으로 보내요", RDC), (m("incr", SRV), "이 이름의 횟수를 1 늘려요", SRV), (m("expire(…, nx=True)", OR), "수명이 없을 때만 붙여요. 첫 시도에서만 60초가 정해져요", OR), (m("execute()[0]", CLI), "두 명령의 답 목록에서 첫째, 늘어난 횟수예요", CLI))):
    o.append(note_box(x_, 200 + k * 118, 674, t_ + "<br>" + d_, c_, k + 1, 27))
yy = 690
o.append(table(96, yy, 1728, [("이렇게 쓰면", 720), ("생기는 일", 1008)],
               [["incr만 하고 expire 전에 서버가 꺼지면", "수명이 없는 횟수가 남아요. 다음 시도가 올 때까지 지워지지 않아요"], ["nx=True를 빼면", "시도할 때마다 60초가 새로 시작해서, 계속 두드리면 끝나지 않아요"]], 29, 78, attrs=fade(5), colors={(0, 1): RED, (1, 1): RED}))
W("countup", o, "cache.py에 횟수를 세는 함수를 더해요. incr로 1을 늘리고 expire로 수명을 붙이는데, 두 명령을 pipeline으로 묶어요. pipeline은 명령을 모아 두었다가 execute에서 한꺼번에 보내요. redis 패키지의 pipeline은 기본으로 두 명령을 함께 처리해서 중간에 끊기지 않아요. 따로 보내면 incr만 되고 expire 전에 서버가 꺼질 수 있어요. 그러면 수명이 없는 숫자가 남아요. 우리 코드는 다음 시도에서 nx=True가 수명을 붙여 주지만, 첫 번째일 때만 expire를 부르는 코드였다면 그 고객은 계속 막혀요. 묶어 보내면 그런 틈이 처음부터 없어요. nx=True는 수명이 아직 없을 때만 붙이라는 뜻이에요. 첫 시도에서 60초가 정해지고, 그 뒤로는 늘어나지 않아요. 그래서 60초가 지나면 저절로 0부터 다시 세요. execute는 명령마다 답을 하나씩 담은 목록을 줘요. 첫째가 incr의 답이에요.")

o = [sec("login")] + head(P5, "비밀번호를 확인하기 전에 세고, 맞으면 지워요")
AU = AUTH
a_, z_ = rng(AU, '@router.post("/token")', '    return {"access_token"')
k1, k2, k3 = at(AU, '    sql = "SELECT id, password_hash'), at(AU, "    if row is None or"), at(AU, "    forget(tries)")
ed = PYED(96, 184, 1728, None, 0, 0, 25, fname="auth.py", lines=cut(AU, (a_, k1), "    …", (k2 - 1, k2 + 1), "            …", (k3, z_)))
o.append(ed.html())
i1, i2, i3, i4 = ed.find("tries = f"), ed.find("count_up"), ed.find("Retry-After"), ed.find("forget(tries)")
o.append(ed.boxw(1, i1, 'f"login:{form.username}"', RDC))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "이름마다 따로 세요", lt(PUR), 1, 26))
o.append(ed.boxw(2, i2, "count_up(tries, 60) > 5", OR))
o.append(tag(ed.end(i2) + 40, ed.cy(i2), "1분에 여섯 번째부터", lt(OR), 2, 26))
o.append(ed.under(3, i3, '"Retry-After": "60"', CLI))
o.append(tag(ed.end(i3) + 40, ed.cy(i3), "길어도 60초 뒤에 다시 해 보라는 헤더", lt(CLI), 3, 26))
o.append(ed.boxw(4, i4, "forget(tries)", SRV))
o.append(tag(ed.end(i4) + 40, ed.cy(i4), "맞았으니 0부터 다시", lt(SRV), 4, 26))
o.append(why("비밀번호 확인은 일부러 느리게 만든 계산이에요. 막을 요청이라면 그 계산도 하지 않아요.", 5))
W("login", o, "auth.py의 login에 두 군데를 더해요. 앞쪽에서는 비밀번호를 확인하기 전에 세요. 이름표는 login: 뒤에 고객이 넣은 이름을 붙여서, 이름마다 따로 세요. 쌍점은 이름을 묶어 보이려는 관례예요. 특별한 문법은 아니에요. 다섯 번이 넘으면 바로 429를 보내고 끝내요. Retry-After는 몇 초 뒤에 다시 해 보라고 알려 주는 정해진 헤더예요. 실제로 남은 시간은 60초보다 짧을 수 있어서 넉넉하게 적은 값이에요. 뒤쪽에서는 비밀번호가 맞으면 세던 숫자를 지워요. 그래야 두 번 틀리고 들어온 고객의 횟수가 남지 않아요. 13강에서 본 것처럼 비밀번호 확인은 일부러 느린 계산이라, 막힌 요청에서 그 계산을 건너뛰는 것도 서버에 도움이 돼요. 맨 위 import에 from cache import count_up, forget이 들어가요. 바뀌지 않은 줄은 줄였어요.")

lr = SC["limit"][0]
o = [sec("six")] + head(P5, "여섯 번째부터 429예요. 맞는 비밀번호로 들어오면 0이 돼요")
cd = clean(lr["out"]).split()
t1 = T(96, 190, 560, [("cmd", "for n in $(seq 7); do …")] + codes("limit", 0), 28, "다른 터미널 · 7번 틀리기")
o.append(t1.html())
o.append(t1.box(1, 6, "429", OR))
o.append(tag(t1.xs(6, "429") + 34, t1.y(6), "여섯 번째", lt(OR), 1, 26))
t2 = T(690, 190, 1134, rows_of("limit_redis"), 28, "다른 터미널 · redis-cli", fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, '"7"', RDC)); o.append(t2.under(2, 3, t2.lines[3][1], OR))
hd = [l for l in clean(SC["limit_right"][0]["out"]).split("\n")]
t3 = T(690, t2.top + t2.h + 20, 1134, [("err", hd[0]), ("hdr", next(l for l in hd if l.lower().startswith("retry-after"))), ("out", hd[-1])], 28, "맞는 비밀번호를 넣었어요. 막힌 동안에는 확인하지 않아요", fade(3))
o.append(t3.html())
o.append(t3.box(3, 0, "429", RED))
rs = SC["reset"]
t4 = T(96, 690, 1728, [("cmd", "for n in $(seq 4); do …"), ("err", " ".join(clean(rs[0]["out"]).split())), ("cmd", rs[1]["cmd"]), ("ok", clean(rs[1]["out"]))], 25, "1분 뒤 · 네 번 틀리고 맞게 넣기", fade(4))
o.append(t4.html())
o.append(note_box(96, t4.top + t4.h + 20, 1728, "네 번 틀린 뒤 " + m("200", SRV) + "으로 들어오면 " + m("get login:haneul", RDC) + "이 " + m("(nil)", RDC) + "이에요. 다음에 또 다섯 번을 쓸 수 있어요", SRV, 4, 28))
W("six", o, "일곱 번 틀려 보니 다섯 번은 401, 여섯 번째부터 429예요. Redis에는 login:haneul이라는 이름으로 7이 적혀 있고 남은 수명이 보여요. 그 상태에서 맞는 비밀번호를 넣어도 429예요. 숫자가 5를 넘었으면 비밀번호를 보지 않으니까요. 진짜 고객이라면 답답할 수 있어서 안내 문구에 잠시 뒤에 다시 하라고 적었어요. 1분이 지나면 저절로 풀려요. 아래는 다시 시작해서 네 번 틀리고 다섯 번째에 맞게 넣은 결과예요. 200이 오고 Redis의 숫자가 지워졌어요. 되풀이하는 명령은 앞 장과 같아서 줄여 적었어요. 헤더도 필요한 것만 남겼어요." + REALN)

o = [sec("notstop")] + head(P5, "이 방법이 막는 것과 못 막는 것이 있어요")
NS = [["한 이름에 비밀번호를 계속 넣기", "1분에 5번까지로 줄어요", "그래도 하루면 7,200번이에요. 흔한 비밀번호는 막지 못해요"],
      ["이름을 바꿔 가며 한두 번씩 넣기", "못 막아요", "이름마다 따로 세요. 보낸 곳(IP)으로도 세는 방법이 있어요"],
      ["관리자 이름으로 일부러 틀리기", "관리자가 못 들어와요", "이름만 알면 누구나 1분씩 막을 수 있어요"],
      ["Redis가 꺼진 동안", "못 막아요", "다음 파트에서 그렇게 정해요"]]
o.append(table(96, 196, 1728, [("이런 시도", 560), ("지금 코드는", 440), ("알아 둘 것", 728)], NS, 28, 108, attrs=STAGGER(1, 130), colors={(0, 1): SRV, (1, 1): RED, (2, 1): RED, (3, 1): RED}))
o.append(note_box(96, 760, 1728, b("그래서 하나만 믿지 않아요. ") + "13강의 여덟 글자 비밀번호, 오늘의 횟수 제한, 이메일로 받은 숫자 확인을 겹쳐 써요.", RC, 5, 32))
o.append(caption(880, "완전히 막는 게 아니라 " + b("많이 느리게", OR) + " 만드는 일이에요", 6, size=38))
W("notstop", o, "이 코드가 해 주는 일을 정직하게 적어 봐요. 한 이름에 계속 넣는 시도는 1분에 5번으로 줄어요. 5번 곱하기 60분 곱하기 24시간이면 하루에 7,200번이에요. 끝없이 넣던 것보다는 훨씬 적지만, 1234 같은 비밀번호는 여전히 위험해요. 이름을 바꿔 가며 한두 번씩 넣는 시도는 못 막아요. 이때는 보낸 곳의 IP 주소로도 함께 세요. 프록시 뒤에서 고객의 진짜 주소를 알아보는 방법은 19강에서 다뤄요. 세 번째 줄은 새로 생긴 문제예요. 관리자의 이름을 아는 사람이 일부러 틀리면 관리자가 1분 동안 못 들어와요. 그래서 막는 시간을 길게 잡지 않았어요. 큰 서비스는 이름과 IP를 함께 세거나, 그림 맞추기 같은 확인을 끼워 넣어요.")

# =====================================================================================================================
# Part 6: when things go wrong
# =====================================================================================================================
P6 = "6. Redis가 꺼졌을 때와 흔한 실수"
of = SC["off500"]
sv = of[0]["server"]
o = [sec("off")] + head(P6, "Redis를 껐더니 데이터베이스는 멀쩡한데 500이에요")
t1 = T(96, 196, 700, [("cmd", "docker stop my-redis"), ("cmd", of[0]["cmd"]), ("err", clean(of[0]["out"]).split("\n")[0]), ("out", clean(of[0]["out"]).split("\n")[-1])], 27, "다른 터미널")
o.append(t1.html())
o.append(t1.box(1, 2, "500", RED))
last_ = next(l for l in reversed(sv) if "ConnectionError" in l)
t2 = S_(820, 196, 1004, [sv[0], sv[1], f"(중간 {len(sv) - 3}줄은 줄였어요)", last_], 23, "서버 터미널", fade(2), min_fs=23)
o.append(t2.html())
o.append(t2.box(2, t2.find("ConnectionError"), "redis.exceptions.ConnectionError", RED))
yy = max(t1.top + t1.h, t2.top + t2.h) + 44
o.append(note_box(96, yy, 1728, b("로그인도 500이에요. ", RED) + "Redis를 부르는 줄에서 멈춰서 맞는 비밀번호를 넣어도 못 들어와요", RED, 3, 31))
RQ = [["상품 목록", "데이터베이스에 물으면 돼요", "조금 느려질 뿐이에요", "계속해요"], ["로그인", "횟수를 못 세요", "모두 못 들어오거나, 잠깐 제한이 없거나", "제한 없이 받아요"], ["문의 대화방", "말을 전할 곳이 없어요", "다른 길이 없어요", "끊겨요"]]
o.append(table(96, yy + 84, 1728, [("기능", 300), ("Redis가 없으면", 480), ("고를 수 있는 것", 588), ("우리가 정한 것", 360)], RQ, 28, 84, attrs=STAGGER(4, 130), colors={(0, 3): SRV, (1, 3): OR, (2, 3): RED}))
W("off", o, "캐시를 넣고 나서 약한 고리가 하나 늘었어요. Redis를 끄니 상품 목록이 500이에요. 데이터베이스는 켜져 있는데도요. 서버 터미널 맨 아래에 redis.exceptions.ConnectionError가 보여요. 로그인도 같은 까닭으로 500이에요. 캐시는 없어도 되는 사본이니, 꺼졌으면 없는 셈 치고 데이터베이스로 가는 편이 맞아요. 로그인은 골라야 해요. 세지 못하니 모두 막을지, 잠깐 제한 없이 받을지예요. 쇼핑몰에서는 관리자가 못 들어오는 쪽이 더 곤란해서 받기로 했어요. 은행이라면 반대로 고를 수 있어요. 대화방은 7파트에서 만들어요. 이건 Redis가 길이라서 없으면 못 써요. 헤더와 오류의 가운데는 줄였어요." + REALN)

gu = SC["guard"]
o = [sec("guard")] + head(P6, "except를 더하면 상품과 로그인은 Redis 없이도 답해요")
a_, z_ = rng(CACHE, "def load", "    return None if saved")
ed = PYED(96, 184, 844, CACHE, a_, z_, 25, fname="cache.py")
o.append(ed.html())
o.append(ed.tint(1, 1, 4, OR, 0.22))
a2, z2 = rng(CACHE, "def count_up")
e2 = PYED(980, 184, 844, CACHE, a2, z2, 25, fname="cache.py", attrs=fade(2))
o.append(e2.html())
o.append(e2.boxw(2, e2.find("return 0"), "return 0", RED))
o.append(tag(e2.end(e2.find("return 0")) + 30, e2.cy(e2.find("return 0")), "못 셌으면 0번", lt(RED), 2, 25))
yy = max(ed.top + ed.h, e2.top + e2.h) + 24
t1 = T(96, yy, 1100, [("cmd", "docker stop my-redis"), ("cmd", TIMED_ := gu[0]["cmd"]), ("ok", clean(gu[2]["out"])), ("cmd", "for n in $(seq 7); do …"), ("err", " ".join(clean(gu[-1]["out"]).split()))], 24, "다른 터미널", fade(3))
o.append(t1.html())
o.append(t1.box(3, t1.find("200  "), "200", SRV))
o.append(note_box(1240, yy + 10, 584, m("redis.RedisError", OR) + "<br>연결 실패와 늦은 답을 모두 묶는 이름이에요. 이것만 잡아요", OR, 1, 27))
o.append(note_box(1240, yy + 150, 584, b("일곱 번 모두 401", RED) + "<br>꺼진 동안에는 429가 없어요. 알고 정한 일이에요", RED, 3, 27))
o.append(caption(yy + t1.h + 26, m("save", RDC) + "와 " + m("forget", RDC) + "도 같은 모양이고, 오류가 나면 아무것도 하지 않아요", 4, size=30))
W("guard", o, "cache.py의 네 함수에 try와 except를 더해요. load는 오류가 나면 None을 돌려줘요. 캐시에 없는 것과 똑같으니 상품 코드는 그대로 두면 돼요. 데이터베이스로 가서 답해요. count_up은 0을 돌려줘서 제한이 걸리지 않아요. redis.RedisError는 redis 패키지의 오류를 모두 묶는 이름이에요. except만 적으면 Redis와 상관없는 실수까지 숨겨서 이 이름만 잡아요. 다만 앞에서 본 DataError도 이 이름에 묶여요. 목록을 그대로 넣는 실수를 하면 오류 없이 접속만 100번이 돼요. 끈 채로 상품 목록을 열면 200이고 100분의 1초쯤이에요. 틀린 비밀번호 일곱 번은 모두 401이에요. 꺼진 동안에는 제한이 없다는 뜻이고, 우리가 고른 결과예요. 조용히 넘어간 만큼 아무도 모를 수 있어요. 오류를 기록으로 남기는 일은 19강에서 해요. forget도 조용히 넘어가요. Redis가 잠깐 끊긴 사이에 가격을 바꾸면 최대 60초 옛 가격이 보일 수 있어요." + REALN + TIMEN)

rd, rn = FACTS["retry_default"], FACTS["retry_none"]
pd_, po_ = float(re.search(r"([\d.]+)초", clean(SC["pause_default"][0]["out"])).group(1)), float(re.search(r"([\d.]+)초", clean(SC["pause_ours"][0]["out"])).group(1))
o = [sec("retry")] + head(P6, f"기본값으로 연결하면 꺼진 Redis를 {min(rd):.0f}초에서 {max(rd):.0f}초까지 붙들어요")
i_ = next(k for k, l in enumerate(CACHE) if l.startswith("store ="))
ed = PYED(96, 190, 1728, CACHE, i_ + 1, i_ + 3, 28, fname="cache.py")
o.append(ed.html())
o.append(ed.boxw(1, 1, "socket_timeout=1", CLI))
o.append(ed.boxw(2, 1, "retry=None", OR))
y0_ = ed.top + ed.h + 34
o.append(p(f"position:absolute;left:96px;top:{y0_}px;font-size:29px;font-weight:700;color:{INK}", "Redis가 꺼졌을 때 상품 목록 한 번 여는 시간, 다섯 번", fade(2)))
mx = max(rd)
for k, v in enumerate(rd):
    w_ = 1040 * v / 10
    o.append(f'<div{WIPE(2)}{DELAY(k * 90)} style="position:absolute;left:560px;top:{y0_ + 56 + k * 42}px;width:{w_:.0f}px;height:32px;border-radius:7px;background:{RED}"></div>')
    o.append(p(f"position:absolute;left:{560 + w_ + 16:.0f}px;top:{y0_ + 54 + k * 42}px;font-size:25px;font-weight:700;color:{RED};white-space:nowrap", f"{v:.1f}초", fade(2)))
o.append(p(f"position:absolute;left:96px;top:{y0_ + 116}px;width:440px;font-size:28px;line-height:1.45;font-weight:700;color:{RED}", m("redis.Redis(host=…)", RED) + "<br>기본값 그대로", fade(2)))
yb = y0_ + 56 + 5 * 42 + 26
o.append(f'<div{WIPE(3)} style="position:absolute;left:560px;top:{yb}px;width:8px;height:32px;border-radius:4px;background:{SRV}"></div>')
o.append(p(f"position:absolute;left:590px;top:{yb - 2}px;font-size:25px;font-weight:700;color:{SRV}", f"다섯 번 모두 {max(rn):.2f}초 안쪽", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{yb - 4}px;width:440px;font-size:28px;font-weight:700;color:{SRV}", m("retry=None", SRV), fade(3)))
o.append(note_box(96, yb + 66, 830, b("기본값은 10번 더 해 봐요", RED) + f"<br>조금씩 쉬면서 다시 연결해요. 상품 목록은 읽기와 담기로 두 번 부르니 두 배예요. 쉬는 시간은 매번 달라요", RED, 4, 28))
o.append(note_box(990, yb + 66, 834, m("socket_timeout=1", CLI) + f"<br>켜져 있는데 답이 없을 때 1초만 기다려요. 멈춰 놓고 재니 {pd_:.0f}초가 {po_:.0f}초가 됐어요", CLI, 4, 28))
o.append(why("캐시가 없으면 데이터베이스에 바로 물어보면 돼요. 오래 매달릴 까닭이 없어요.", 5))
W("retry", o, f"except를 넣어도 안심하기는 일러요. redis 패키지에서 redis.Redis(host=…)로 연결하면 실패했을 때 10번 더 해 보는 것이 기본값이에요. 그 사이사이 쉬는 시간이 조금씩 늘어요. 다섯 번 재니 상품 목록 한 번에 {min(rd):.1f}초에서 {max(rd):.1f}초가 걸렸어요. 답은 200이라 더 알아채기 어려워요. 쉬는 시간은 일부러 매번 다르게 정해져서 잴 때마다 달라요. 우리가 쓰는 from_url은 지금 판인 redis {PK['redis']}에서는 다시 시도하지 않아요. 그래도 어느 쪽으로 만들든, 판이 바뀌든 같게 하려고 retry=None을 적어 둬요. socket_timeout=1은 다른 경우를 막아요. Redis가 켜져 있는데 답을 안 하는 때예요. docker pause로 멈춰 놓고 재니 기본값은 {pd_:.1f}초, 1초로 정하면 {po_:.1f}초였어요. 읽기와 담기로 두 번 기다려서 두 배예요. 멈춘 시험은 한 번씩만 쟀어요." + REALN)

sh_ = SC["shape"]
sv = sh_[0]["server"]
o = [sec("shape")] + head(P6, "모델에 칸을 더하면 담아 둔 옛 목록 때문에 500이 나요")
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
o.append(note_box(96, yy, 1728, "데이터베이스의 답에는 새 칸이 있는데, Redis에 담긴 목록은 " + b("고치기 전의 모양", RED) + "이에요. 코드만 보면 틀린 곳이 없어요", RED, 2, 31))
r_ = [("cmd", "docker exec my-redis redis-cli del products"), ("out", re.search(r"\d+", clean(SC["shape_redis"][0]["out"])).group(0)), ("cmd", sh_[1]["cmd"]), ("out", first_product(clean(sh_[1]["out"])))]
t2 = T(96, yy + 90, 1728, r_, 26, "다른 터미널 · shop-api", fade(3))
o.append(t2.html())
o.append(t2.box(3, 3, '"isNew":false', SRV))
o.append(note_box(96, t2.top + t2.h + 30, 1728, b("고치기: ", SRV) + "모양을 바꾼 날에는 이름도 " + m('"products:2"', SRV) + "처럼 바꿔요. 옛 서버와 새 서버가 서로의 목록을 읽지 않아요", SRV, 4, 31))
W("shape", o, "캐시를 쓰면 배포한 날에 한 번쯤 만나는 오류예요. 신상품 표시를 하려고 Product에 isNew를 더하고 SQL도 고쳤어요. 그런데 상품 목록이 500이에요. 서버 터미널에는 ResponseValidationError와 missing, 그리고 isNew가 보여요. 응답을 검사하는데 있어야 할 칸이 없다는 말이에요. Redis에 고치기 전 모양의 목록이 남아 있어서예요. 60초가 지나면 저절로 풀리지만 그동안 모든 고객이 오류를 봐요. 급하면 지우면 되고, 더 좋은 방법은 이름을 products:2처럼 바꾸는 거예요. 새 코드는 새 이름만 읽어요. 여기서는 redis-cli를 한 줄로 불렀어요. 이렇게 부르면 (integer) 없이 숫자만 나와요. 확인한 뒤 isNew는 되돌렸어요." + REALN)

o = [sec("nocache")] + head(P6, "담아 두면 안 되는 것부터 가려요")
NC = [["상품 목록", "네", "네. 60초", "담아요"], ["쇼핑몰 여는 시간, 공지", "네", "네. 10분", "담아요"], ["내 주문 목록", "아니요. 사람마다 달라요", "아니요", "담지 않아요"], ["주문을 받을 때의 가격과 재고", "네", "아니요. 돈이 틀려요", "데이터베이스에서"], ["로그인한 사람의 정보", "아니요", "아니요. 권한이 남아요", "담지 않아요"]]
o.append(table(96, 190, 1728, [("무엇을", 520), ("모두에게 같은 답인가요?", 500), ("잠깐 옛 답이어도 되나요?", 428), ("그래서", 280)], NC, 29, 88, attrs=STAGGER(1, 120), colors={(0, 3): SRV, (1, 3): SRV, (2, 3): RED, (3, 3): RED, (4, 3): RED}))
ed = PYED(96, 730, 900, ['orders = load("orders")', "if orders is None:", "    …"], 1, 3, 27, fname="wrong_orders.py", attrs=fade(2))
o.append(ed.html())
o.append(ed.boxw(2, 0, '"orders"', RED))
o.append(note_box(1040, 742, 784, b("이름표에 누구 것인지가 없어요", RED) + "<br>하늘이 먼저 열면 바다에게 하늘의 주문이 보여요. 오류도 안 나요", RED, 2, 31))
W("nocache", o, "캐시를 배우면 여기저기 넣고 싶어져요. 넣기 전에 표의 두 질문을 물어요. 하나라도 아니요면 담지 않는 쪽이 안전해요. 가장 위험한 것은 사람마다 다른 답이에요. 내 주문 목록을 orders라는 이름 하나에 담으면, 먼저 연 하늘의 주문이 60초 동안 모두에게 보여요. 오류가 없어서 고객이 알려 주기 전에는 몰라요. 아래 코드는 설명하려고 적은 틀린 예예요. 꼭 담아야 한다면 이름에 번호를 넣어 orders:3처럼 나누지만, 자주 바뀌고 한 사람만 보는 값이라 얻는 것이 적어요. 로그인한 사람의 정보를 담으면 관리자에서 뺀 사람이 한동안 관리자로 남아요. 가격과 재고도 상품 목록에는 60초 늦은 값이 괜찮지만, 주문을 받는 순간에는 데이터베이스의 값을 써요. 10분은 예로 든 숫자예요.")

# =====================================================================================================================
# Part 7: two servers
# =====================================================================================================================
P7 = "7. 서버가 두 개일 때"
tr_ = lambda s: [("cmd", SC[s][0]["cmd"])] + [("err" if "없음." in l else "ok", l) for l in clean(SC[s][0]["out"]).split("\n")]
o = [sec("split")] + head(P7, "서버를 하나 더 켜면 문의 대화방이 반으로 갈라져요")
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
o.append(caption(yy + 290, "같은 1번 방인데 " + m("rooms", RED) + "는 파이썬 변수라 서버마다 따로 있어요. 1파트에서 본 문제와 같아요", 4, size=33))
W("split", o, "고객이 많아져 서버를 하나 더 켰어요. 같은 폴더에서 포트만 8001로 바꿔 켜면 돼요. two_rooms.py는 나눠 드리는 파일이에요. 고객은 8000번으로, 관리자는 8001번으로 같은 대화방에 들어가서, 고객이 한마디 하고 각자 들은 것을 찍어요. 고객은 자기 말을 돌려받았는데 관리자는 2초를 기다려도 아무것도 못 들었어요. 16강의 rooms는 파이썬 딕셔너리예요. 8000번의 rooms에는 고객만, 8001번의 rooms에는 관리자만 있어요. 가격을 변수에 담았을 때와 같은 문제예요. 두 서버가 함께 보는 곳이 필요해요. 이번에는 값을 담아 두는 게 아니라 말을 전해야 해요." + REALN)

ps = SC["pubsub"]
def subs(t): return [l for l in clean(t).split("\n") if l.strip() and not l.startswith("Reading messages")]
o = [sec("pubsub")] + head(P7, "subscribe한 모두에게 publish한 말이 바로 가요")
t1 = T(96, 190, 844, [("rcmd", PROMPT + " " + ps[0]["cmd"])] + [("out", l) for l in subs(ps[0]["out"])] + [("ok", l) for l in subs(ps[0]["heard"])], 27, "첫 번째 redis-cli · 듣는 쪽")
o.append(t1.html())
t2 = T(980, 190, 844, [("rcmd", PROMPT + " " + ps[1]["cmd"]), ("out", clean(ps[1]["out"])), ("rcmd", PROMPT + " " + ps[2]["cmd"]), ("out", clean(ps[2]["out"]))], 27, "두 번째 redis-cli · 말하는 쪽", fade(1))
o.append(t2.html())
o.append(t2.under(1, 0, "chat:1", RDC)); o.append(t1.box(1, 6, '"hello"', SRV))
o.append(t2.box(2, 3, "(integer) 0", RED))
o.append(note_box(980, t2.top + t2.h + 24, 844, "답은 " + b("들은 사람 수", RDC) + "예요. 듣는 사람이 없으면 0이고, 그 말은 " + b("사라져요", RED), RED, 2, 29))
yy = max(t1.top + t1.h, t2.top + t2.h + 130) + 40
for x_, nm, c_, sb in ((96, "고객", CLI, "8000번"), (470, "8000번 서버", SRV, "publish"), (930, "Redis", RDC, "chat:1"), (1390, "8001번 서버", SRV, "subscribe")):
    w_ = 200 if x_ == 96 else 280
    o.append(nbox(x_, yy, w_, 110, nm, c_, sb, 3, fs=28))
o.append(nbox(1390 + 330, yy, 104, 110, "관리자", OR, None, 3, fs=24))
for a, z in ((300, 464), (754, 924), (1214, 1384), (1674, 1716)):
    o.append(arrow(a, yy + 55, z, yy + 55, RDC, 4, 6, 18))
o.append(caption(yy + 146, "서버는 자기 소켓만 챙기고, 서버 사이는 Redis가 이어요. 8000번 서버도 같은 방을 듣고 고객에게 돌려줘요", 4, size=29))
W("pubsub", o, "Redis에는 말을 전하는 기능도 있어요. subscribe는 이 이름을 듣겠다는 뜻이고, publish는 이 이름으로 말하겠다는 뜻이에요. 이름은 채널이라고 불러요. 방송 채널과 비슷해요. redis-cli를 두 개 켜고 해 보면, 한쪽에서 publish한 말이 다른 쪽에 바로 떠요. publish의 답은 들은 사람 수예요. 아무도 안 듣는 chat:2에 말하니 0이고, 그 말은 어디에도 남지 않아요. 나중에 들어온 사람은 못 들어요. set과 다른 점이에요. 대화방에서는 서버마다 방 이름을 subscribe해 두고, 고객의 말을 받은 서버가 publish해요. 그러면 모든 서버가 듣고 각자 자기 소켓에 보내요. 읽기를 안내하는 Reading messages 줄은 줄였어요." + REALN)

o = [sec("passon")] + head(P7, "듣는 일과 받는 일을 create_task로 함께 돌려요")
a_, z_ = rng(CHAT, "async def pass_on", "        await socket.close(1011")
ed = PYED(96, 180, 1080, CHAT, a_, z_, 23, fname="chat.py")
o.append(ed.html())
i_ = next(k for k, l in enumerate(CHAT) if "create_task" in l)
e2 = PYED(96, ed.top + ed.h + 16, 1080, CHAT, i_ + 1, i_ + 1, 25, fname="chat.py", attrs=fade(2))
o.append(e2.html())
o.append(ed.boxw(1, ed.find("listen()"), "channel.listen()", RDC))
o.append(e2.boxw(2, 0, "asyncio.create_task", CLI))
o.append(ed.boxw(1, ed.find("except"), "except RedisError", RED))
o.append(note_box(1220, 190, 604, b("Redis에서 들은 말을 소켓으로", RDC) + "<br>말이 올 때까지 기다렸다가 오면 보내요. Redis가 끊기면 소켓도 닫아서 고객에게 알려요", RDC, 1, 28))
o.append(note_box(1220, e2.top + 4, 604, m("create_task", CLI) + "<br>시작만 해 두고 바로 다음 줄로 가요. 끝나기를 기다리지 않아요", CLI, 2, 28))
yy = e2.top + e2.h + 50
L0, LW = 96, 1728
for k, (nm, c, words) in enumerate((("pass_on", RDC, ["관리자 말을 기다리는 중", "보내기", "기다리는 중", "보내기", "기다리는 중"]), ("while True", CLI, ["고객 말을 기다리는 중", "publish", "기다리는 중", "", ""]))):
    y_ = yy + 52 + k * 96
    o.append(p(f"position:absolute;left:96px;top:{y_ + 12}px;width:230px;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", nm, fade(3)))
    segs = ((0, 560, 0), (560, 170, 1), (730, 330, 0), (1060, 170, 1), (1230, 260, 0)) if k == 0 else ((0, 300, 0), (300, 190, 1), (490, 1000, 0))
    for j, (sx, sw, on) in enumerate(segs):
        o.append(f'<div{fade(3)} style="position:absolute;left:{334 + sx}px;top:{y_}px;width:{sw - 6}px;height:68px;box-sizing:border-box;border-radius:10px;{"background:" + c if on else "background:#E9EBF0;border:2px dashed #9AA3B2"};display:flex;align-items:center;justify-content:center">'
                 + p(f"font-size:24px;font-weight:700;color:{'#FFFFFF' if on else SUB};white-space:nowrap", words[j]) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:29px;font-weight:700;color:{INK}", "한 소켓에서 두 가지를 함께 기다려요", fade(3)))
o.append(note_box(96, yy + 266, 1728, b("await만 쓰면 둘 중 하나밖에 못 기다려요. ", RED) + m("gather", SUB) + "는 다 끝나야 다음 줄로 가니 여기에 안 맞아요", RED, 4, 30))
W("passon", o, "대화방의 서버는 두 가지를 함께 기다려야 해요. 고객이 소켓으로 보내는 말과, Redis로 들어오는 다른 사람의 말이에요. 어느 쪽이 먼저 올지 몰라요. pass_on은 Redis를 듣다가 말이 오면 소켓으로 보내는 함수예요. listen은 말이 올 때마다 하나씩 주고, 스스로 끝나지 않아요. 첫 답은 듣기 시작했다는 알림이라 type이 message인 것만 보내요. async for는 기다리면서 하나씩 꺼내는 for예요. Redis와의 연결이 끊기면 RedisError가 나요. 잡지 않으면 이 함수만 조용히 끝나서, 대화방은 열려 있는데 아무 말도 안 들려요. 그래서 소켓을 닫아 고객이 다시 들어오게 해요. 1011은 서버 쪽에 문제가 생겼다는 번호예요. 이 함수를 그냥 await하면 그 자리에서 영원히 멈춰요. 고객 말을 기다리는 동안 관리자 말이 와도 못 전해요. 그래서 asyncio.create_task로 시작만 해 둬요. 이 줄은 처음 나와요. 일을 이벤트 루프에 올려놓고 바로 다음 줄로 가요. 15강의 gather는 여러 일이 다 끝나기를 기다렸다가 답을 모으는 도구라 끝나지 않는 일에는 맞지 않아요. 돌려받은 값은 변수에 담아 둬요. 나중에 멈출 때 쓰고, 담지 않으면 파이썬이 중간에 치워 버릴 수도 있어요. 막대는 설명용이에요.")

o = [sec("talk")] + head(P7, "받은 말은 publish하고, 나갈 때 듣던 일을 멈춰요")
i_ = next(k for k, l in enumerate(CHAT) if l.startswith('    room = f"chat:'))
ed = PYED(96, 184, 1728, CHAT, i_ + 1, len(CHAT), 27, fname="chat.py")
o.append(ed.html())
i1, i2, i3, i4 = ed.find("subscribe"), ed.find("create_task"), ed.find("store.publish"), ed.find("hearing.cancel()")
for od_, i_, w_, c_, t_ in ((1, i1, "channel.subscribe(room)", RDC, "먼저 듣기 시작하고"), (2, i2, "asyncio.create_task(pass_on(channel, socket))", CLI, "들은 말은 옆에서 전하고"), (3, i3, "store.publish", OR, None), (4, i4, "hearing.cancel()", RED, "소켓이 닫히면 멈춰요")):
    o.append(ed.boxw(od_, i_, w_, c_))
    if t_:
        o.append(tag(ed.end(i_) + 36, ed.cy(i_), t_, lt(c_), od_, 26))
yy = ed.top + ed.h + 26
o.append(note_box(96, yy, 830, m("redis.asyncio", CLI) + "의 Redis를 써요. 이름은 같고 앞에 " + m("await", CLI) + "를 붙여요. " + m("async def", OR) + " 안이라서요", CLI, 2, 28))
o.append(note_box(990, yy, 834, "소켓에 직접 보내던 " + m("rooms", RED) + "와 " + m("send_all", RED) + "은 지웠어요. 내 말도 Redis를 거쳐 돌아와요", RED, 3, 28))
W("talk", o, "chat.py의 뒷부분이에요. 토큰을 확인하는 앞부분은 16강과 같아요. 방 이름은 chat:에 고객 번호를 붙여요. 먼저 subscribe로 듣기 시작하고, pass_on을 create_task로 옆에서 돌려요. 그다음에는 고객의 말을 기다렸다가 publish하기를 되풀이해요. 받은 서버가 직접 소켓에 보내지 않아요. 내 서버도 같은 방을 듣고 있으니 내 말도 Redis를 거쳐 돌아와요. 그래서 rooms와 send_all이 필요 없어졌어요. 고객이 나가면 WebSocketDisconnect가 나고, finally에서 듣던 일을 cancel로 멈춰요. 안 멈추면 닫힌 소켓에 계속 보내려 해요. 상품의 cache.py는 def에서 쓰는 보통 redis이고, 여기는 async def라서 redis.asyncio를 써요. 15강에서 본 것처럼 async def 안에서 비켜 주지 않는 도구를 쓰면 모두가 멈춰요. 소켓마다 Redis 연결을 많으면 두 개 써요. 듣는 것 하나, 말할 때 하나예요. 수천 명이 함께 들어오는 방이라면 서버마다 하나만 듣고 나눠 보내는 방식으로 바꿔요. Redis가 꺼져 있으면 이 방은 열리지 않아요.")

o = [sec("joined")] + head(P7, "고객은 8000번, 관리자는 8001번인데 대화가 이어져요")
t1 = T(96, 196, 1728, tr_("two_new"), 30, "다른 터미널 · 두 서버를 켠 채로")
o.append(t1.html())
o.append(t1.box(1, 2, "haneul: 지금 가도 돼요?", SRV))
r_ = [("cmd", SC["two_product"][0]["cmd"]), ("out", clean(SC["two_product"][0]["out"]))] + list_rows("two_product", 1) + list_rows("two_product", 2)
t2 = T(96, t1.top + t1.h + 24, 1728, r_, 23, "다른 터미널 · 가격은 8000번에서만 바꿨어요", fade(2), min_fs=23)
o.append(t2.html())
o.append(t2.box(3, t2.find('"price":4900', 1), '"price":4900', SRV))
o.append(t2.box(3, t2.find('"price":4900', 2), '"price":4900', SRV))
yy = t2.top + t2.h + 36
o.append(note_box(96, yy, 1728, b("1파트에서 틀렸던 8001번 상품 목록도 이제 4,900원이에요. ", SRV) + "두 서버가 같은 Redis를 보니 8000번이 지우면 8001번도 새로 읽어요", SRV, 3, 31))
o.append(caption(yy + 120, f"로그인 횟수도 마찬가지예요. 8000번에서 세 번, 8001번에서 두 번 틀리니 Redis에는 " + b(FACTS["two_login"], OR), 4, size=33))
W("joined", o, "chat.py를 바꾸고 같은 two_rooms.py를 돌리니 관리자도 들었어요. 고객의 말이 8000번 서버, Redis, 8001번 서버를 거쳐 관리자에게 갔어요. 브라우저로도 해 볼 수 있어요. 한 창은 localhost:8000/chat, 다른 창은 localhost:8001/chat을 열고 이름과 방 번호를 넣어요. 아래는 1파트에서 변수로 했을 때 틀렸던 장면이에요. 가격은 8000번에서만 바꿨는데 8001번에서도 새 가격이 보여요. 목록을 담아 둔 곳이 하나라서예요. 로그인 횟수도 같은 숫자를 함께 세요. 서버를 늘릴 때는 파이썬 변수에 담아 둔 것이 없는지부터 찾아봐요. 목록은 첫 상품만 남기고 줄였어요." + REALN)

CF = F["s207/conftest.py"]
o = [sec("tests")] + head(P7, "테스트는 Redis의 1번 칸을 쓰고, 시작할 때마다 비워요")
i_ = next(k for k, l in enumerate(CF) if '"redis_url"' in l)
ed = PYED(96, 176, 1728, CF, i_ + 1, i_ + 4, 24, fname="conftest.py")
o.append(ed.html())
o.append(ed.boxw(1, 0, "localhost:6379/1", RDC))
o.append(tag(ed.end(0) + 30, ed.cy(0), "0번 칸은 건드리지 않아요", lt(PUR), 1, 26))
o.append(ed.under(2, 2, "store.flushdb()", OR))
o.append(tag(ed.end(2) + 30, ed.cy(2), "이 칸만 비워요", lt(OR), 2, 26))
tn = [re.sub(r"\s+\[ *\d+%\]", "", l).replace("test_cache.py::", "") for l in tlines("t_new") if "::" in l]
t1 = T(96, ed.top + ed.h + 14, 1000, [("cmd", "uv run pytest test_cache.py -v")] + trows(tn), 24, "다른 터미널 · 나온 줄 중 다섯 줄", fade(3))
o.append(t1.html())
o.append(note_box(1140, t1.top + 10, 684, b("데이터베이스를 몰래 고쳐도 옛 값") + "이 나오면 캐시에서 온 답이에요", RDC, 3, 28))
o.append(note_box(1140, t1.top + 124, 684, b("Redis를 끄지 않고 끈 척", OR) + "해요. 아무도 없는 1번 포트로 연결하면 바로 실패해요", OR, 3, 28))
tm = tlines("t_mut")
fl = next(l for l in tm if l.startswith("FAILED"))
t2 = T(96, t1.top + t1.h + 14, 1728, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]) + [("dim", '(clear_products에서 forget("products")를 지우고 다시)'), ("cmd", "uv run pytest")] + trows([fl if len(fl) < 120 else fl[:116] + "…", tm[-1].strip("= ")]), 23, "다른 터미널 · shop-api", fade(4), min_fs=20)
o.append(t2.html())
o.append(t2.box(4, 1, "41 passed", SRV))
W("tests", o, "Redis 하나에는 번호가 붙은 칸이 16개 있고, 주소 끝의 숫자로 골라요. 우리 앱은 0번, 테스트는 1번을 써요. 데이터베이스를 shop_demo와 shop_test로 나눈 것과 같아요. 테스트마다 시작할 때 flushdb로 1번 칸을 비워요. 안 비우면 앞 테스트에서 센 로그인 횟수가 남아서 다음 테스트가 429를 받아요. flushall은 모든 칸을 비우니 쓰지 않아요. 첫 테스트는 상품 목록을 한 번 연 다음 데이터베이스의 가격을 직접 고쳐요. 그래도 처음 가격이 나오면 캐시에서 온 답이에요. 세 번째 테스트는 Redis가 꺼진 상황을 흉내 내려고 아무도 듣지 않는 포트 번호 1로 연결해요. 16강까지의 36개에 5개를 더해 41개예요. clear_products에서 지우는 줄을 빼면 test_change_clears_cache가 바로 실패해요. 다만 이 테스트들은 저장보다 먼저 지우는 실수를 잡지 못해요. 테스트에서는 연결 하나를 같이 쓰고 저장하지 않아서예요. 그건 race.py로 확인했어요." + TESTN)

o = [sec("left")] + head(P7, "Redis로 다 된 것 같아도 아직 남은 일이 있어요")
LF = [["영수증을 보내느라 주문이 3초 걸려요", "주문 안에서 보내면 고객이 기다려요", "18강 작업 큐. 오늘의 Redis를 그대로 써요"],
      ["나갔다 들어오면 앞의 대화가 없어요", "publish한 말은 남지 않아요", "8강처럼 messages 표를 만들어요"],
      ["Redis가 꺼져도 아무도 몰라요", "except가 조용히 넘어가요", "19강 배포 준비. except에 기록 남기기"],
      ["고객 150명이 한꺼번에 와요", "캐시가 비면 모두 데이터베이스로 가요", "19강의 연결 풀"]]
o.append(table(96, 196, 1728, [("이런 때", 560), ("지금 코드는", 620), ("어떻게", 548)], [[e(c) for c in r] for r in LF], 29, 116, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(4)}))
o.append(note_box(96, 790, 1728, b("Redis에는 비밀번호를 걸고 밖에서 못 들어오게 해요. ", RED) + "내 컴퓨터에서 연습할 때는 없이 켰지만, 인터넷에 열린 Redis는 금방 누군가 들어와요. 배포할 때는 주소에 비밀번호를 넣어 " + m("REDIS_URL", RDC) + "로 받아요.", RED, 2, 31))
W("left", o, "오늘 배운 것으로 풀리지 않는 일들이에요. 영수증 보내기처럼 오래 걸리는 일은 적어 두고 나중에 처리하는 작업 큐가 맞아요. 18강에서 오늘 켠 Redis로 직접 만들어요. 대화방의 말은 그 순간 듣는 사람에게만 가요. 지난 대화를 보여 주려면 PostgreSQL에 저장해야 해요. except로 조용히 넘긴 일은 기록이 없으면 며칠이 지나도 몰라요. 19강에서 기록 남기는 법을 배우면 이 except에도 한 줄씩 넣어요. 캐시가 막 지워진 순간에 고객이 몰리면 모두 함께 데이터베이스로 가요. 쇼핑몰에서는 괜찮지만 큰 곳에서는 한 명만 쇼핑몰 하는 방법을 더 써요. 마지막으로 보안이에요. 비밀번호 없는 Redis를 인터넷에 열어 두면 안 돼요. 클라우드에서는 같은 네트워크 안에서만 닿게 두고 비밀번호를 걸어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("redis.exceptions.ConnectionError", "Redis가 꺼져 있어요", "docker start my-redis"),
       ("바꾼 가격이 안 보여요", "캐시를 안 지웠거나 너무 일찍 지웠어요", "clear_products를 맨 앞에"),
       ("DataError: Invalid input of type", "목록을 그대로 넣었어요", "json.dumps(products)"),
       ("ResponseValidationError … missing", "담아 둔 목록이 옛 모양이에요", "redis-cli del products"),
       ("담았는데 접속이 줄지 않아요", "Depends(get_conn)이 남아 있어요", "with connect() as conn:"),
       ("맞는 비밀번호인데 429예요", "1분에 다섯 번을 넘겼어요", "60초 기다리기"),
       ("redis_url … Extra inputs", ".env가 settings.py보다 앞섰어요", "settings.py에 redis_url")]
o.append(table(96, 190, 1728, [("보이는 것", 640), ("원인", 560), ("해결", 528)], [[e(c) for c in r] for r in TRB], 26, 96, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 장면을 한 표에 모았어요. 둘째 줄과 다섯째 줄은 오류 없이 조용한 문제예요. 가격은 race.py로, 접속은 count.py로 재 보면 보여요. 이상하다 싶으면 redis-cli에서 ttl과 get으로 무엇이 담겨 있는지부터 봐요. 캐시를 의심할 때는 del로 지우고 다시 해 보면 금방 가려져요. 마지막 줄은 .env에 REDIS_URL을 먼저 적었을 때예요. 우리 설정은 모르는 이름이 있으면 서버를 켜지 않아요.")

o = [sec("recap")] + head(PW_, "진짜 값은 데이터베이스에, 잠깐 쓸 것은 Redis에")
RCP = [("상품 목록", "set … ex 60, get", f"접속 100번이 {n1}번", "없는 셈 치고 데이터베이스로"), ("바뀐 가격", "저장한 다음에 delete", "5번 중 5번 틀리던 것이 0번", "60초 뒤에 저절로"),
       ("로그인 횟수", "incr와 expire를 묶어서", "여섯 번째부터 429", "제한 없이 받기"), ("문의 대화방", "publish, subscribe", "두 서버가 한 방으로", "대화방이 안 열려요")]
o.append(table(96, 196, 1728, [("무엇을", 300), ("Redis에서 쓴 것", 500), ("오늘 확인한 것", 480), ("Redis가 꺼지면", 448)], [[e(c) for c in r] for r in RCP], 29, 104, attrs=STAGGER(1, 100), colors={(r, 1): RDC for r in range(4)}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:740px;width:1728px;height:190px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "배송비 GET /delivery-fees도 30초만 담아 보세요. 세 곳이 모두 답했을 때만 담아야 해요. 한 곳이 늦어서 빠진 목록을 담으면 어떤 일이 생기는지 먼저 적고 시작해요.") + '</div>')
W("recap", o, "진짜 값은 늘 데이터베이스에 있고, Redis에는 잠깐 쓸 것만 둬요. 상품은 60초 담아 두고, 바뀌면 저장한 다음에 지워요. 로그인은 세어서 여섯 번째부터 막아요. 대화방은 publish와 subscribe로 두 서버를 이어요. 마지막 칸이 중요해요. Redis가 꺼졌을 때 어떻게 할지를 기능마다 정해 뒀어요. 혼자 해 볼 거리는 배송비예요. read_fees는 async def라서 cache.py의 load를 그대로 부르면 잠깐이지만 줄을 막아요. asyncio.to_thread로 감싸거나 redis.asyncio를 써요. 새벽배송이 늦어 두 곳만 남은 목록을 담으면 30초 동안 모두가 두 곳만 봐요. 18강에서는 오래 걸리는 일을 작업 큐에 맡겨요.")

# ---------- order and toc ----------
PARTS = [("Activity", RED, "같은 답을 매번 물어봐요", "every", "where"), ("Chat", RDC, "Redis와 인사하기", "run", "json"),
         ("Clock", SRV, "상품을 60초 담아 두기", "aside", "conn"), ("Warning", OR, "고친 가격이 안 보여요", "stale", "zero"),
         ("Lock", CLI, "로그인 횟수 세기", "guess", "notstop"), ("Code", RED, "Redis가 꺼졌을 때와 흔한 실수", "off", "nocache"),
         ("Link", TEAL, "서버가 두 개일 때", "split", "left")]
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("상품 목록을 열 때마다 데이터베이스에 묻는 장면에서 시작해요. 2파트에서 Redis에 직접 말을 걸어 보고, 3파트에서 상품을 60초 담아 둬요. 4파트는 오늘의 고비예요. 가격을 고쳤는데 옛 가격이 다시 담기는 문제를 크게 만들어 놓고 고쳐요. 5파트는 로그인 횟수 제한, 6파트는 Redis가 꺼졌을 때와 흔한 실수예요. 7파트에서는 서버를 두 개 켜고 16강의 대화방을 다시 이어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "Redis로 캐시와 요청 제한", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
