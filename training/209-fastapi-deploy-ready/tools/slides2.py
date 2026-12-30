# Slides of FastAPI 19강, part 5 to the end. Run through gen.py after slides1.py.

def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


def heads(r, *keep):
    """The status line, the headers named in keep and the body of a curl -i."""
    ls = clean(r["out"]).split("\n")
    body = [l for l in ls[1:] if l.strip() and not re.match(r"[a-z-]+: ", l)]
    return [("cmd", r["cmd"]), ("err" if re.search(r" [45]\d\d ", ls[0]) else "ok", ls[0])] + [("hdr", l) for l in ls[1:] if l.split(":")[0] in keep] + [("out", l) for l in body]


def info(l):
    """uvicorn's own line, whose level bar fastapi run draws narrow in this terminal."""
    return re.sub(r"^\s*▕\s*", "INFO  ", srow(l))


# =====================================================================================================================
# Part 5: the day the database is off
# =====================================================================================================================
P5 = "5. 데이터베이스가 꺼진 날"
HL = SC["health"]
o = [sec("off")] + head(P5, "서버는 켜져 있는데 고객은 상품을 못 봐요")
t1 = T(96, 200, 1728, heads(HL[2]), 30, "다른 터미널 · 데이터베이스가 꺼진 동안")
o.append(t1.html())
o.append(t1.mark(1, 1, "200 OK", SRV))
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "첫 화면은 멀쩡해요", lt(SRV), 1, 28))
yy = t1.top + t1.h + 60
o.append(nbox(96, yy + 40, 330, 150, "고객", CLI, "상품을 열어요", 2, fs=34))
o.append(nbox(760, yy + 40, 400, 150, "쇼핑몰 API", SRV, "켜져 있어요", 2, fs=34))
o.append(f'<div{fade(2)}>' + cyl(1480, yy + 20, 344, 190, "PostgreSQL", GRAY, "꺼졌어요", fill="#ECEEF2") + '</div>')
o.append(arrow(446, yy + 115, 744, yy + 115, CLI, 2, 6, 20))
o.append(arrow(1176, yy + 115, 1464, yy + 115, RED, 2, 6, 20, dash=True))
o.append(note_box(96, yy + 290, 1728, "컴퓨터가 켜졌는지, 프로그램이 도는지만 보면 " + b("괜찮은 서버", SRV) + "예요. 고객에게 답할 수 있는지는 물어봐야 알아요.", RED, 3, 32))
o.append(caption(yy + 390, "서버가 스스로 자기 상태를 답하는 주소를 만들어요. 이름은 보통 /health예요", 4, size=36))
W("off", o, "데이터베이스가 꺼져도 우리 서버는 켜져 있어요. 첫 주소인 /는 데이터베이스를 쓰지 않으니 200이에요. 밖에서 보면 아무 문제 없는 서버예요. 그런데 상품을 여는 고객은 모두 500을 받아요. 서버가 켜져 있다는 것과 일할 수 있다는 것은 다른 말이에요. 그래서 많은 서버가 상태를 알려 주는 주소를 하나 둬요. 이름은 정해진 규칙이 아니라 관례예요. /health나 /healthz를 자주 써요." + REALN)

o = [sec("health")] + head(P5, "가장 짧은 SQL을 보내 보고, 안 되면 503으로 답해요")
ed = PYED(96, 190, 1120, HEALTH, 1, len(HEALTH), 26, fname="health.py")
o.append(ed.html())
o.append(ed.lsp(1, ed.find("with pool.connection"), 2, CONN))
o.append(ed.lsp(2, ed.find("except"), 2, RED))
o.append(ed.lsp(3, ed.find('return {"status"'), 1, SRV))
o.append(lspot_off(4))
o.append(note_box(1260, 214, 564, m("SELECT 1", DB) + "<br>표를 읽지 않고 숫자 1만 돌려받아요. 연결이 살아 있는지만 봐요", CONN, 1, 28))
o.append(note_box(1260, 394, 564, m("timeout=2", OR) + "<br>상품은 5초를 기다리지만, 상태는 2초 안에 답해요", OR, 1, 28))
o.append(note_box(1260, 574, 564, b("503 Service Unavailable", RED) + "<br>서버가 지금은 일할 수 없다는 상태 코드예요", RED, 2, 28))
o.append(note_box(96, ed.top + ed.h + 40, 1728, m("main.py", PUR) + "에는 " + m("import health", PUR) + "와 " + m("app.include_router(health.router)", PUR) + " 두 줄을 더해요.", PUR, 4, 30))
o.append(why("번호표 없이 바로 물어요. 고객이 몰려 줄이 길 때도 상태는 빨리 답해야 해요.", 5))
W("health", o, "health.py는 풀에서 연결을 하나 꺼내 SELECT 1을 보내요. 표를 읽지 않는 가장 짧은 SQL이라 자주 물어도 부담이 없어요. 연결을 못 얻으면 PoolTimeout, 연결은 있는데 보내다 실패하면 psycopg의 Error예요. 둘 다 잡아서 503으로 바꿔요. 500은 우리 코드가 예상 못 한 오류이고, 503은 지금은 일할 수 없으니 나중에 오라는 뜻이에요. 기다리는 시간은 2초로 짧게 잡았어요. 묻는 쪽도 오래 기다려 주지 않거든요. Redis나 배송 회사는 확인하지 않아요. 없어도 상품을 보고 주문할 수 있기 때문이에요. 다만 Redis가 꺼진 동안의 주문은 영수증 메일이 빠져요. 그래서 cache.py의 경고를 보고 얼른 켜야 해요. 하나 꺼졌다고 서버 전체를 쉬게 하면 손해예요. 무엇이 없으면 장사를 못 하는지로 정해요.")

o = [sec("ask_health")] + head(P5, "사람 대신 클라우드가 몇 초마다 물어보고 움직여요")
t1 = T(96, 196, 850, heads(HL[0]), 26, "데이터베이스가 켜졌을 때")
t2 = T(974, 196, 850, heads(HL[1]), 26, "꺼졌을 때", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.mark(1, 1, "200 OK", SRV)); o.append(t2.mark(1, 1, "503 Service Unavailable", RED))
yy = t1.top + t1.h + 70
o.append(nbox(96, yy + 80, 400, 150, "살펴보는 쪽", PUR, "클라우드, 감시 도구", 2, fs=32))
o.append(arrow(516, yy + 125, 800, yy + 60, PUR, 2, 6, 20)); o.append(arrow(516, yy + 185, 800, yy + 250, PUR, 2, 6, 20))
o.append(p(f"position:absolute;left:520px;top:{yy + 134}px;width:260px;text-align:center;font-size:26px;font-weight:700;color:{PUR}", "GET /health", fade(2)))
o.append(nbox(820, yy, 330, 120, "서버 1", SRV, "200", 2, fs=30)); o.append(nbox(820, yy + 190, 330, 120, "서버 2", RED, "503", 2, fs=30))
o.append(note_box(1200, yy + 14, 624, b("고객을 계속 보내요", SRV), SRV, 3, 31))
o.append(note_box(1200, yy + 180, 624, b("고객을 보내지 않고 알림을 보내요", RED) + "<br>서비스에 따라 껐다 켜기도 해요", RED, 3, 31))
o.append(caption(yy + 370, "상태 코드로 답하면 프로그램이 읽어요. 글자로만 적으면 사람만 읽어요", 4, size=34))
W("ask_health", o, "이 주소는 사람보다 프로그램이 더 자주 봐요. 클라우드에 올리면 상태를 물어볼 주소를 적는 칸이 있어요. 몇 초마다 GET /health를 보내서 200이면 고객을 보내고, 503이 몇 번 이어지면 그 서버로는 보내지 않거나 새로 켜요. 그래서 상태 코드가 중요해요. 200으로 답하면서 본문에만 문제가 있다고 적으면 프로그램은 멀쩡하다고 읽어요. 다만 데이터베이스가 꺼져서 모든 서버가 503이면 서버를 다시 켜도 나아지지 않아요. 클라우드마다 설정이 달라서, 살아 있는지 묻는 주소와 일할 수 있는지 묻는 주소를 나누기도 해요. 여기서는 하나로 시작해요. 날짜 같은 헤더는 줄였어요." + REALN)

bn, bc = answers("back_no_check", 0), answers("back_check", 0)
o = [sec("back")] + head(P5, "데이터베이스가 돌아왔을 때, 끊긴 연결을 고객에게 주지 않아요")
t0 = T(96, 190, 1728, [("cmd", "docker restart my-pg")], 27, "다른 터미널 · 풀의 연결 열 개가 모두 끊겨요")
o.append(t0.html())
t1 = T(96, t0.top + t0.h + 26, 850, load_rows("back_no_check", 0), 25, "check를 안 적은 풀", fade(1))
t2 = T(974, t0.top + t0.h + 26, 850, load_rows("back_check", 0), 25, "check=ConnectionPool.check_connection", fade(2))
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, 1, f"500 {bn['500']}번", RED)); o.append(t2.box(2, 1, f"200 {bc['200']}번", SRV))
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, b("풀은 끊긴 줄 몰라요", RED) + "<br>상대가 전화를 끊어도 수화기만 들고 있으면 몰라요. 열 명이 죽은 연결을 받아 500이에요.", RED, 1, 30))
o.append(note_box(974, yy, 850, b("건네기 전에 물어봐요", SRV) + "<br>죽은 연결은 버리고 새로 열어요. 고객이 몰릴 때는 모르고 지나가요.", SRV, 2, 30))
o.append(caption(yy + 210, "연결을 오래 갖고 있으면 생기는 일이에요. 요청마다 새로 열 때는 없던 문제예요", 3, size=33))
W("back", o, f"데이터베이스를 껐다 켜면 풀이 갖고 있던 연결은 모두 끊겨요. 업데이트하느라 잠깐 껐다 켜는 일은 실제로 자주 있어요. check를 안 적으면 풀은 끊긴 줄 모르고 건네줘요. 연결 열 개만큼 {bn['500']}번이 500이었어요. check를 적으면 건네기 전에 살아 있는지 물어봐요. 죽은 연결은 버리고 새로 열어서, 같은 시험에서 {bc['200']}번이 모두 200이에요. 물어보는 시간은 아주 짧아요. 완벽하지는 않아요. 고객이 한 명씩 오면 죽은 연결을 차례로 만나요. 재 보니 처음 두 명은 5초 뒤 500을 받고 세 번째부터 돌아왔어요. /health도 503이 세 번 나온 뒤 200이었어요. 그래도 저절로 돌아와요. 서버를 다시 켜지 않아도 된다는 점이 중요해요." + REALN)

# =====================================================================================================================
# Part 6: what changes away from home
# =====================================================================================================================
P6 = "6. 배포한 곳에서 달라지는 것"
o = [sec("proxy")] + head(P6, "고객과 우리 서버 사이에 문지기 서버가 하나 더 있어요")
yy = 300
o.append(nbox(96, yy, 400, 170, "고객", CLI, "203.0.113.7", fs=36))
o.append(nbox(760, yy, 400, 170, "프록시", PUR, "nginx, 클라우드의 입구", fs=36))
o.append(nbox(1424, yy, 400, 170, "쇼핑몰 API", SRV, "fastapi run", fs=36))
o.append(arrow(516, yy + 85, 744, yy + 85, CLI, 1, 7, 22)); o.append(arrow(1180, yy + 85, 1408, yy + 85, OR, 1, 7, 22))
o.append(p(f"position:absolute;left:506px;top:{yy + 20}px;width:244px;text-align:center;font-size:30px;font-weight:700;color:{CLI}", "https", fade(1)))
o.append(p(f"position:absolute;left:1170px;top:{yy + 20}px;width:244px;text-align:center;font-size:30px;font-weight:700;color:{OR}", "http", fade(1)))
o.append(note_box(96, 200, 1728, "Docker 3강에서 nginx를 앞에 세웠어요. 배포한 곳에서는 거의 늘 이런 문지기가 있고, https도 문지기가 맡아요.", PUR, None, 30))
o.append(card(96, 560, 844, 250, RED, "우리 서버가 헷갈리는 두 가지", "고객의 주소가 모두 문지기 주소로 보여요.<br>https로 왔는데 http로 온 줄 알아요.", 2, 31))
o.append(card(980, 560, 844, 250, PUR, "문지기가 쪽지를 붙여 줘요", m("X-Forwarded-For", PUR) + " 원래 고객의 주소<br>" + m("X-Forwarded-Proto", PUR) + " 원래 쓴 방식(https)", 3, 31))
o.append(caption(870, "우리 서버가 이 쪽지를 읽으면 기록에 진짜 고객이 남고, 주소도 https로 만들어요", 4, size=34))
W("proxy", o, "배포하면 고객이 우리 서버에 바로 닿지 않아요. 앞에 프록시라는 문지기 서버가 있어요. Docker 3강에서 nginx로 해 본 리버스 프록시예요. 클라우드에서는 직접 켜지 않아도 입구에 이미 있어요. https의 암호를 푸는 일도 문지기가 해요. 그래서 우리 서버에는 http로 와요. 두 가지가 헷갈려요. 기록에 남는 주소가 모두 문지기 주소가 되고, 우리 서버가 만드는 주소가 http로 시작해요. 문지기는 원래 정보를 헤더에 적어 보내요. 이름이 X-Forwarded로 시작해요. 203.0.113.7은 설명서에 쓰라고 정해 둔 예시 주소예요.")

px, pn = SC["proxy"], SC["proxy_no"]
loc = lambda r: next(l for l in clean(r["out"]).split("\n") if l.startswith("location"))
short = lambda r: re.sub(r" -H 'X-Forwarded-For: (\S+)' -H 'X-Forwarded-Proto: https'", "", r["cmd"])
o = [sec("forwarded")] + head(P6, "쪽지를 읽으면 https 주소와 고객 주소가 제대로 나와요")
t1 = T(96, 190, 1728, [("cmd", px[0]["cmd"]), ("hdr", loc(px[0]))], 27, "다른 터미널 · 쪽지 없이")
o.append(t1.html())
o.append(t1.under(1, 1, "http://", RED))
t2 = T(96, t1.top + t1.h + 22, 1728, [("cmd", px[1]["cmd"]), ("hdr", loc(px[1]))], 27, "다른 터미널 · 문지기 흉내를 내서 쪽지를 붙이기", fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, "https://", SRV))
t3 = S_(96, t2.top + t2.h + 22, 1728, [srow(px[0]["server"][0]), srow(px[1]["server"][0])], 27, "서버 터미널", fade(3))
o.append(t3.html())
o.append(t3.box(3, 0, "127.0.0.1", RED)); o.append(t3.box(3, 1, "203.0.113.7", SRV))
o.append(note_box(96, t3.top + t3.h + 44, 1728, "주소 끝에 " + m("/", OR) + "를 붙이면 FastAPI가 " + m("location", CLI) + "으로 바른 주소를 알려 줘요. 이때 http로 알려 주면 https 화면에서 막혀요.", OR, 4, 31))
o.append(caption(t3.top + t3.h + 150, "fastapi run은 이 쪽지를 읽을 준비가 되어 있어요. 우리가 쓸 코드는 없어요", 5, size=33))
W("forwarded", o, "문지기 없이도 curl로 쪽지를 붙여 볼 수 있어요. /products/처럼 끝에 빗금이 붙은 주소로 물으면 FastAPI는 307과 함께 바른 주소를 location에 적어 줘요. 쪽지가 없으면 http로 시작하는 주소예요. https로 연 화면에서 http 주소로 가라고 하면 브라우저가 막아요. 배포하고 나서 갑자기 생기는 문제로 유명해요. 쪽지를 붙이니 https로 바뀌었어요. 서버 기록의 고객 주소도 127.0.0.1에서 203.0.113.7로 바뀌었어요. localhost:8000은 우리가 curl에 적은 주소라 그대로예요. 다른 헤더와 날짜는 줄였어요." + REALN)

o = [sec("trust")] + head(P6, "아무나 붙인 쪽지는 믿지 않아요")
t1 = T(96, 190, 1728, [("cmd", "uv run fastapi run --forwarded-allow-ips 10.0.0.9")], 28, "서버 터미널 · 10.0.0.9가 문지기라고 알려 주기")
o.append(t1.html())
o.append(t1.under(1, 0, "10.0.0.9", PUR))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", pn[0]["cmd"]), ("hdr", loc(pn[0]))], 27, "다른 터미널 · 127.0.0.1에서 쪽지를 붙여 보내면", fade(1))
o.append(t2.html())
o.append(t2.box(1, 1, "http://", RED))
o.append(tag(t2.xs(1, t2.lines[1][1]) + 40, t2.y(1), "쪽지를 읽지 않았어요", lt(RED), 1, 27))
RW = [["처음 값", m("127.0.0.1", CLI), "같은 컴퓨터의 문지기만 믿어요"], ["문지기가 다른 컴퓨터", m("--forwarded-allow-ips 10.0.0.9", PUR), "그 주소에서 온 쪽지만 믿어요"], ["클라우드가 입구를 대신할 때", m('--forwarded-allow-ips "*"', OR), "문지기를 거치지 않고는 못 들어올 때만"]]
o.append(table(96, t2.top + t2.h + 40, 1728, [("이런 때", 460), ("믿는 주소", 640), ("뜻", 628)], RW, 29, 96, attrs=STAGGER(2, 120)))
o.append(why("누구나 헤더를 적을 수 있어요. 믿어 버리면 주소를 속여 요청 제한이나 기록을 피해 가요.", 3))
W("trust", o, "헤더는 누구나 적을 수 있어요. 방금 우리도 curl로 붙였어요. 아무 쪽지나 믿으면 고객이 자기 주소를 마음대로 적어요. 주소로 횟수를 세는 제한이나 기록이 쓸모없어져요. 그래서 fastapi run은 처음에 같은 컴퓨터인 127.0.0.1에서 온 쪽지만 믿어요. 문지기가 다른 컴퓨터에 있으면 그 주소를 --forwarded-allow-ips로 알려 줘요. 별표는 누구든 믿는다는 뜻이라, 클라우드처럼 문지기를 거치지 않고는 우리 서버에 닿을 수 없을 때만 써요. FORWARDED_ALLOW_IPS라는 환경 변수로 적어도 돼요. 우리 17강의 로그인 제한은 이름으로 세서 주소를 속여도 피할 수 없어요. 근거는 설치된 uvicorn 0.58.0의 코드예요." + REALN)

oi, ok_ = SC["off_int"][0], SC["off_kill"][0]
o = [sec("graceful")] + head(P6, "꺼지라고 해도 하던 요청은 끝내고 꺼져요")
t1 = T(96, 196, 1728, [("cmd", oi["cmd"]), ("out", clean(oi["out"]))], 27, "다른 터미널 · 2초 걸리는 요청을 보내고, 바로 서버에서 Ctrl+C")
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 30, t1.y(1), "답이 왔어요", lt(SRV), 3, 27))
sv = [info(l) for l in oi["server"]]
t2 = S_(96, t1.top + t1.h + 26, 1728, sv, 25, "서버 터미널", fade(1))
o.append(t2.html())
o.append(t2.under(1, t2.find("Shutting down"), "Shutting down", RED))
o.append(t2.under(2, t2.find("Waiting for connections"), "Waiting for connections to close", OR))
o.append(t2.box(3, t2.find("GET /delivery-fees 200"), "200 " + re.search(r"200 (\d+ms)", " ".join(sv)).group(1), SRV))
o.append(note_box(96, t2.top + t2.h + 44, 1728, "새 고객은 받지 않고, " + b("받아 둔 요청", SRV) + "만 마친 다음 풀을 닫고 꺼져요. 새 코드를 올릴 때마다 서버가 꺼지니, 이 차례가 없으면 그때마다 고객 몇 명이 끊겨요.", OR, 4, 31))
W("graceful", o, "배포는 한 번 하고 끝이 아니에요. 코드를 고칠 때마다 옛 서버를 끄고 새 서버를 켜요. 그 순간에 요청하던 고객은 어떻게 될까요? 새벽배송이 늦는 날처럼 2초 걸리는 요청을 보내고 바로 Ctrl+C를 눌렀어요. 서버는 Shutting down이라고 적고도 연결이 끝나기를 기다렸어요. 답을 보낸 다음에야 켜질 때 만든 것들을 닫고 꺼졌어요. 그래서 풀을 닫는 코드가 요청 뒤에 돌아요. 기다리는 중에 Ctrl+C를 한 번 더 누르면 바로 꺼져요. 16강의 출고 화면처럼 오래 이어지는 연결이 있으면 그 연결이 끝날 때까지 기다려요. 우리 출고 화면은 10초마다 끊었다 다시 이으니 길어도 10초예요. 시각의 날짜는 줄이고, 왼쪽의 등급 표시는 INFO로 옮겨 적었어요." + REALN)

o = [sec("signals")] + head(P6, "부탁하는 신호와 강제로 끄는 신호가 달라요")
RW = [["내가 " + m("Ctrl+C", CLI), m("SIGINT", CLI), "하던 요청을 마치고 꺼져요", "답을 받아요"], ["클라우드, " + m("docker stop", CLI), m("SIGTERM", SRV), "하던 요청을 마치고 꺼져요", "답을 받아요"], ["기다리다 지치면", m("SIGKILL", RED), "그 자리에서 사라져요", m("Empty reply", RED)]]
o.append(table(96, 196, 1728, [("누가 끄나요", 480), ("보내는 신호", 330), ("서버는", 520), ("요청하던 고객", 398)], RW, 31, 104, attrs=STAGGER(1, 130)))
t1 = T(96, 636, 1060, [("cmd", ok_["cmd"]), ("err", clean(ok_["out"]))], 28, "다른 터미널 · 강제로 껐을 때", fade(2))
o.append(t1.html())
o.append(t1.under(2, 1, "Empty reply", RED))
o.append(note_box(1200, 644, 624, b("기다려 주는 시간이 있어요", OR) + "<br>" + m("docker stop", CLI) + "은 10초예요. 그 안에 못 끝내면 강제로 꺼요", OR, 2, 29))
o.append(note_box(96, 860, 1728, "그래서 요청 하나가 오래 걸리면 안 돼요. 긴 일은 18강의 " + m("worker.py", SRV) + "에 맡겨요. 하다 꺼져도 다시 줄에 세워요.", SRV, 3, 31))
o.append(why("Windows에는 이런 신호가 없어 Ctrl+C로만 확인해요. 클라우드의 서버는 거의 Linux예요.", 4))
W("signals", o, "프로그램을 끄라는 말은 신호로 와요. Ctrl+C는 SIGINT, docker stop과 대부분의 클라우드는 SIGTERM이에요. 둘 다 부탁이라 서버가 하던 일을 마칠 수 있어요. 이 교안을 만들며 둘 다 보내 봤고 결과가 같았어요. SIGKILL은 부탁이 아니라 바로 없애는 거라 프로그램이 아무것도 못 해요. 고객은 빈 답이라는 오류를 받아요. docker stop은 SIGTERM을 보내고 10초를 기다린 뒤 SIGKILL을 보내요. 클라우드도 기다려 주는 시간이 정해져 있고 서비스마다 달라요. 그래서 요청 하나는 짧게 끝나야 하고, 긴 일은 18강의 작업 큐로 보내요. Windows에는 이런 신호가 없어서 Ctrl+C로 확인하면 돼요. 근거는 Docker 공식 저장소의 docker stop 설명서이고 2026년 12월 28일에 봤어요." + REALN)

wk = took("workers", 0)
o = [sec("workers")] + head(P6, f"서버를 네 개 켜면 1초에 {wk[1]}번까지 답해요")
wl = [l for l in clean(SC["workers_on"][0]["out"]).split("\n") if "process [" in l]
t1 = S_(96, 196, 850, [re.sub(r"^\s*▕\s*", "INFO  ", l) for l in wl], 26, "uv run fastapi run --workers 4")
o.append(t1.html())
t2 = T(974, 196, 850, load_rows("workers", 0), 26, "다른 터미널 · 150명, 1,500번", fade(1))
o.append(t2.html())
o.append(t2.box(1, 2, f"{wk[1]}번", SRV))
yy = max(t1.top + t1.h, t2.top + t2.h) + 60
mx = float(wk[1])
for k, (nm, v, c_) in enumerate((("고치기 전", bf[1], RED), ("풀과 번호표", af[1], CLI), ("서버 네 개", wk[1], SRV))):
    y_ = yy + k * 92
    o.append(p(f"position:absolute;left:96px;top:{y_ + 8}px;width:240px;font-size:30px;font-weight:700;color:{c_};white-space:nowrap", nm, fade(2)))
    o.append(f'<div{WIPE(2)}{DELAY(k * 250)} style="position:absolute;left:350px;top:{y_}px;width:{1080 * float(v) / mx:.0f}px;height:64px;border-radius:12px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{350 + 1080 * float(v) / mx + 20:.0f}px;top:{y_ + 4}px;font-size:36px;font-weight:900;color:{c_};white-space:nowrap", f"1초에 {v}번", fade(2)))
o.append(note_box(96, yy + 310, 1728, "프로세스 네 개가 같은 8000번에서 고객을 나눠 받아요. 15강에서 본 대로 " + b("프로세스는 코어 수만큼", MAG) + " 도움이 돼요.", MAG, 3, 31))
W("workers", o, f"--workers 4를 붙이면 같은 서버가 네 개 켜져요. 부모 프로세스 하나가 넷을 돌보고, 하나가 죽으면 새로 켜요. 같은 시험에서 1초에 답한 요청이 {af[1]}번에서 {wk[1]}번으로 늘었어요. 코드는 한 글자도 안 바꿨어요. 파이썬 프로세스 하나는 한 번에 코어 하나만 쓰니, 요청을 풀고 JSON을 만드는 계산이 네 코어로 나뉜 거예요. 15강의 프로세스 이야기와 같아요. 이 컴퓨터는 코어가 네 개이고 요청을 보내는 load.py와 데이터베이스도 같은 컴퓨터에서 돌아서 네 배까지는 안 나와요. 코어 수보다 많이 켜도 더 빨라지지 않아요. 쿠버네티스나 클라우드가 서버 수를 직접 늘려 주는 곳에서는 --workers 없이 하나씩 켜기도 해요." + REALN + TIMEN)

wu = SC["workers_used"][0]
o = [sec("four")] + head(P6, "서버가 네 개면 풀도 네 개, 번호표도 네 벌이에요")
for k in range(4):
    x_ = 96 + k * 290
    o.append(f'<div{rise(1)} style="position:absolute;left:{x_}px;top:200px;width:270px;height:230px;box-sizing:border-box;border:4px solid {SRV};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_}px;top:220px;width:270px;text-align:center;font-size:28px;font-weight:700;color:{SRV}", f"서버 {k + 1}", fade(1)))
    o.append(f'<div{fade(1)}>' + customers(x_ + 48, 278, 180, 10, CONN, None, 26, 11) + '</div>')
    o.append(p(f"position:absolute;left:{x_}px;top:372px;width:270px;text-align:center;font-size:25px;color:{CONN};font-weight:700", "연결 10개", fade(1)))
o.append(p(f"position:absolute;left:1270px;top:236px;width:554px;font-size:32px;line-height:1.4;color:{INK};font-weight:700", "서버 수 × 풀 크기", fade(2)))
o.append(p(f"position:absolute;left:1270px;top:290px;width:554px;font-size:72px;font-weight:900;color:{OR};white-space:nowrap", "4 × 10 = 40개", fade(2)))
t1 = T(96, 460, 1728, [("cmd", wu["cmd"])] + kinds(clean(wu["out"]))[2:3], 24, "다른 터미널 · 데이터베이스에 열린 연결 세기", fade(2))
o.append(t1.html())
o.append(t1.box(2, 1, "40", OR))
RW = [["데이터베이스 연결", "모두 더해 100개보다 적게", "worker.py의 풀도 함께 더해요"], ["변수에 담아 둔 값", "서버마다 따로예요", "Redis나 데이터베이스에 둬요"], ["16강의 대화방", "17강에서 Redis로 옮겼어요", "어느 서버로 들어와도 만나요"]]
o.append(table(96, t1.top + t1.h + 36, 1728, [("여러 개가 되면", 500), ("이렇게 돼요", 600), ("그래서", 628)], RW, 29, 78, attrs=STAGGER(3, 120), colors={(0, 1): OR, (1, 1): RED, (2, 1): SRV}))
W("four", o, "프로세스는 메모리를 나눠 쓰지 않으니 풀도 번호표도 서버마다 따로 생겨요. 네 개에 열 개씩, 모두 40개예요. 세어 보니 정말 40이에요. 데이터베이스가 받는 100개 안에 들어와야 해요. 관리자 몫 3개, worker.py가 여는 연결, 우리가 psql로 들어가는 연결도 빼야 하니 넉넉히 남겨요. 서버를 열 개로 늘리면 풀 크기를 줄여야 하는 식이에요. 또 하나, 파이썬 변수에 담아 둔 값은 서버마다 달라요. 어떤 요청은 1번, 다음 요청은 3번 서버로 가니 방문자 수를 변수로 세면 숫자가 왔다 갔다 해요. 우리 앱은 17강에서 캐시와 대화방을, 18강에서 작업 큐를 Redis로 옮겨 두어서 여러 개를 켜도 괜찮아요. 풀은 처음에 연결 네 개를 열고 바쁠 때 열 개까지 늘려요. 40은 부하 시험 뒤에 센 숫자예요." + REALN)

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"
def pline(scene):
    return next(l for l in SC[scene][0]["server"] if l.startswith("psycopg_pool.PoolClosed"))
o = [sec("closed")] + head(P7, "풀이 닫혀 있다는 두 가지 오류는 여는 자리를 봐요")
MS, MO = F["d/main_no_scope"], F["d/main_no_open"]
i1 = next(k for k, l in enumerate(MS) if l.startswith("app = FastAPI")) + 1
i2 = next(k for k, l in enumerate(MO) if l.startswith("app = FastAPI")) + 1
e1 = PYED(96, 190, 1728, MS, i1, i1, 28, fname="main.py")
o.append(e1.html())
o.append(e1.boxw(1, 0, "Depends(open_pool)", RED))
o.append(tag(e1.end(0) + 40, e1.cy(0), 'scope="lifespan"을 빼먹었어요', lt(RED), 1, 27))
t1 = S_(96, e1.top + e1.h + 14, 1728, [pline("e_no_scope")], 25, "서버 터미널 · 첫 요청만 되고 둘째부터", fade(1))
o.append(t1.html())
o.append(t1.under(1, 0, "already been opened/closed", RED))
e2 = PYED(96, t1.top + t1.h + 40, 1728, MO, i2, i2, 28, fname="main.py", attrs=fade(2))
o.append(e2.html())
o.append(tag(e2.end(0) + 40, e2.cy(0), "open_pool을 아예 안 적었어요", lt(RED), 2, 27))
t2 = S_(96, e2.top + e2.h + 14, 1728, [pline("e_no_open")], 25, "서버 터미널 · 첫 요청부터", fade(2))
o.append(t2.html())
o.append(t2.under(2, 0, "is not open yet", RED))
o.append(fix(t2.top + t2.h + 34, m('FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])', SRV) + "로 한 번만 열어요", 3))
o.append(p(f"position:absolute;left:96px;top:{t2.top + t2.h + 92:.0f}px;width:1728px;font-size:29px;color:{INK}", m("worker.py", CONN) + "는 FastAPI가 아니라서 " + m("with pool:", CONN) + "을 직접 적어요. 빼먹으면 둘째 오류가 나요", rise(4)))
W("closed", o, "풀에서 만나는 오류는 대부분 여는 자리의 문제예요. scope를 빼먹으면 첫 요청에서 풀을 열고 요청이 끝날 때 닫아요. 풀은 한 번 닫으면 다시 열 수 없으니 둘째 요청부터 모두 실패해요. 첫 요청이 성공해서 헷갈리기 쉬워요. already been opened/closed라는 글자가 보이면 scope를 확인해요. is not open yet는 아무도 열지 않았다는 말이에요. main.py에 open_pool이 있는지 봐요. worker.py도 데이터베이스를 쓰지만 FastAPI 앱이 아니라서 켜질 때 도는 의존성이 없어요. 그래서 반복문을 with pool: 안에 넣었어요. 고객은 두 경우 모두 문의 번호가 적힌 500을 받아요." + REALN)

o = [sec("size")] + head(P7, "풀 크기는 이 순서로 정하고, 재 보고 바꿔요")
QS = [("1", "데이터베이스가 몇 개까지 받나요?", "SHOW max_connections로 100, 관리자 몫 3개를 빼요", OR), ("2", "연결을 여는 프로그램이 몇 개인가요?", "서버 네 개와 worker 하나면 다섯", SRV),
      ("3", "나눈 값보다 작게 시작해요", "97 ÷ 5는 19. 우리는 여유를 두고 10으로 시작해요", CONN), ("4", "부하 시험으로 확인해요", "500이 없는지, 느린 5%가 몇 ms인지 봐요", CLI)]
for k, (n_, q, a, c) in enumerate(QS):
    yy = 196 + k * 150
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:132px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:28px">'
             + p(f"width:56px;flex:none;font-size:50px;font-weight:900;color:{c}", n_) + p(f"width:700px;flex:none;font-size:33px;font-weight:700;color:{INK};word-break:keep-all", q) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", a) + '</div>')
o.append(note_box(96, 820, 1728, b("느린 5%를 봐요. ", OR) + "평균은 빠른 고객에 가려져요. 백 명 가운데 가장 오래 기다린 다섯 명이 떠나는 고객이에요.", OR, 5, 32))
o.append(caption(910, "풀이 크다고 빨라지지 않아요. 데이터베이스도 코어 수만큼만 한꺼번에 일해요", 6, SUB, 31))
W("size", o, "풀 크기에 정답은 없지만 넘으면 안 되는 선은 있어요. 데이터베이스가 받는 수를, 연결을 여는 프로그램 수로 나눈 값이에요. 우리는 100에서 관리자 몫 3을 빼고 다섯으로 나누면 19이고, psql로 들어가 볼 자리까지 남겨 10으로 시작했어요. 정한 다음에는 재 봐요. load.py의 마지막 줄인 느린 5%는 요청을 빠른 순서로 세웠을 때 95%가 끝난 자리의 시간이에요. 다른 자료에서는 p95라고 적어요. 평균만 보면 몇 명이 아주 오래 기다린 것을 놓쳐요. 풀을 키운다고 꼭 빨라지지는 않아요. 데이터베이스도 코어 수만큼만 같은 순간에 일하니, 나머지는 안에서 줄을 서요. 부하 시험은 내 컴퓨터나 허락받은 시험용 서버에만 해요. 클라우드에서는 요금이 나올 수도 있어요.")

o = [sec("checklist")] + head(P7, "배포하기 전에 이 여덟 가지를 확인해요")
CK = [(".env가 git에 없어요", "git ls-files .env를 치면 아무것도 안 나와요", RED), ("비밀번호와 SECRET_KEY가 새 값이에요", "수업용 cafe1234를 쓰지 않아요", RED), ("ALLOW_ORIGIN이 진짜 화면 주소예요", "https로 시작하는 주소로 바꿔요", CLI), ("/docs를 누구에게 보일지 정했어요", "숨기려면 FastAPI(docs_url=None, …)", CLI),
      ("/health가 200이에요", "데이터베이스를 끄면 503인지도 봐요", SRV), ("연결 수를 더해 봤어요", "서버 수 × 풀 크기 + worker", OR), ("기록에 비밀이 안 남아요", "토큰, 비밀번호, 요청 본문은 적지 않아요", PUR), ("테스트가 모두 통과해요", "uv run pytest로 48 passed", SRV)]
for k, (t_, d_, c_) in enumerate(CK):
    x_, y_ = 96 + (k % 2) * 876, 196 + (k // 2) * 178
    o.append(f'<div{rise(k // 2 + 1)} style="position:absolute;left:{x_}px;top:{y_}px;width:852px;height:160px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:26px;padding:0 32px">'
             f'<div style="width:52px;height:52px;flex:none;box-sizing:border-box;border:5px solid {c_};border-radius:12px"></div><div style="flex:1;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:32px;font-weight:700;color:{INK};word-break:keep-all", e(t_)) + p(f"font-size:27px;color:{SUB};word-break:keep-all", e(d_)) + '</div></div>')
W("checklist", o, "배포 버튼을 누르기 전에 볼 목록이에요. 위의 두 줄이 가장 중요해요. .env가 한 번이라도 GitHub에 올라갔다면 지워도 기록에 남으니, 그 안의 비밀번호와 키를 새로 만들어요. SECRET_KEY가 새면 누구나 관리자 토큰을 만들 수 있어요. ALLOW_ORIGIN은 지금 localhost:5173이라 배포한 화면에서는 막혀요. /docs는 주소와 요청 모양을 모두 보여 줘요. 배우는 서비스라면 열어 둬도 되지만, 숨기려면 FastAPI를 만들 때 docs_url, redoc_url, openapi_url을 None으로 적어요. 나머지는 오늘 만든 것들이에요. 비밀번호 같은 값은 배포한 곳의 환경 변수나 비밀 보관함에 넣어요. 클라우드 과목에서 해 봐요.")

o = [sec("next")] + head(P7, "코드는 준비됐어요. 남은 일은 올리는 일이에요")
LF = [["다른 컴퓨터에서 어떻게 똑같이 켜나요?", "지금은 uv와 코드를 직접 옮겨야 해요", "Dockerfile로 이미지 만들기"], ["https는 누가 해 주나요?", "우리 서버는 http로만 답해요", "클라우드의 입구와 인증서"], ["비밀번호는 어디에 두나요?", ".env 파일이 내 컴퓨터에 있어요", "비밀 보관함과 환경 변수"], ["기록과 /health는 누가 보나요?", "내가 터미널을 보고 있어요", "기록 모아 보기와 알림"]]
o.append(table(96, 200, 1728, [("질문", 640), ("지금은", 560), ("클라우드 과목에서", 528)], [[e(c) for c in r] for r in LF], 30, 116, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(4)}))
o.append(note_box(96, 830, 1728, "오늘 끝낸 " + m("~/shop-api", SRV) + "가 클라우드 과목의 출발점이에요. " + b("코드를 GitHub에 올려 두면", RC) + " 거기서 바로 이어 써요.", RC, 2, 32))
W("next", o, "오늘은 코드만 준비했어요. 실제로 인터넷에 올리는 일은 클라우드 과목에서 해요. 우리 앱을 이미지로 만드는 Dockerfile, https를 위한 인증서, 비밀번호를 넣어 두는 보관함, 기록을 모아 보는 화면이 남아 있어요. 오늘 만든 것이 그대로 쓰여요. SIGTERM에 하던 일을 마치는 것, /health로 답하는 것, 화면에 기록을 찍는 것은 어느 클라우드에서나 물어보는 약속이에요. 서버 여러 대에 고객을 나눠 보내는 일이나 쿠버네티스는 이 과정에서 다루지 않아요. 끝낸 코드는 커밋해서 GitHub에 올려 둬요. .env가 빠졌는지 먼저 확인해요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("too many clients already", "요청마다 연결을 새로 열어요", "풀 쓰기, 서버 수 × 크기 세기"),
       ("couldn't get a connection after 5.00 sec", "번호표가 없거나 데이터베이스가 꺼졌어요", "Depends(wait_turn), /health 보기"),
       ("PoolClosed … cannot be reused", "닫힌 풀을 다시 열었어요", 'scope="lifespan", open_pool 바꾸기'),
       ("is not open yet", "아무도 풀을 열지 않았어요", "main.py의 dependencies"),
       ("배송비가 200인데 빈 목록이에요", "배송 서버가 꺼졌거나 자리가 모자라요", "경고가 PoolTimeout이면 자리 늘리기"),
       ("고쳤는데 그대로예요", "fastapi run은 다시 켜지지 않아요", "Ctrl+C로 끄고 다시 켜기"),
       ("location이 http://로 시작해요", "문지기의 쪽지를 안 읽어요", "--forwarded-allow-ips")]
o.append(table(96, 196, 1728, [("보이는 것", 660), ("원인", 540), ("해결", 528)], [[e(c) for c in r] for r in TRB], 26, 94, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 장면을 한 표에 모았어요. 위의 네 줄은 서버 터미널이나 테스트 화면의 마지막 줄에서 찾아요. couldn't get a connection은 원인이 둘이에요. curl로 /health를 불러서 503이면 데이터베이스가 꺼진 것이고, 200이면 번호표를 빼먹은 곳이 있는지 봐요. 여섯째 줄은 오늘 가장 자주 만나요. dev에 익숙해서 저장만 하고 기다리게 되거든요.")

o = [sec("recap")] + head(PW_, "혼자 쓰던 서버가 고객을 받을 서버가 됐어요")
RCP = [("고객 150명", f"{an['500'] + an['ReadError']}번 실패", "0번, 1초에 " + af[1] + "번", "풀 + 번호표"), ("배송비 100명", f"{ce[1]:.1f}초", f"{co[1]:.1f}초", "요청 도구 하나, 자리 300개"), ("오류가 났을 때", "Internal Server Error", "문의 번호와 서버 기록", "logs.py"),
       ("데이터베이스가 꺼지면", "고객이 알려 줘요", "/health가 503", "health.py"), ("서버를 끌 때", "잘 몰랐어요", "하던 요청을 마쳐요", "SIGTERM")]
o.append(table(96, 190, 1728, [("이런 때", 420), ("전에는", 420), ("이제는", 440), ("쓴 것", 448)], [[e(c) for c in r] for r in RCP], 29, 92, attrs=STAGGER(1, 100), colors={**{(r, 1): RED for r in range(5)}, **{(r, 2): SRV for r in range(5)}}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:180px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "1초보다 오래 걸린 요청만 WARNING으로 남겨 보세요. 답은 그대로이고 등급만 달라져요. 배송비를 새벽배송이 늦는 서버에 물으면 확인할 수 있어요.") + '</div>')
W("recap", o, "쇼핑몰 API가 고객을 받을 준비를 마쳤어요. 고객이 몰려도 번호표를 들고 차례로 들어가고, 문제가 생기면 번호로 찾을 수 있어요. 데이터베이스가 꺼지면 서버가 스스로 알리고, 꺼질 때는 하던 요청을 마쳐요. 해 보기는 logs.py의 마지막 log.info를 고치는 일이에요. ms가 1000보다 크면 log.warning, 아니면 log.info를 부르면 돼요. 기록이 많아지면 이렇게 눈여겨볼 줄을 골라 두는 편이 도움이 돼요. FastAPI 과목은 여기까지예요. 3강에서 인사말 하나로 시작한 서버가 여기까지 왔어요. 다음은 클라우드 과목에서 이 서버를 인터넷에 올려요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "고객 150명이 오자 500이 나가요", "crowd", "each"), ("Link", CONN, "연결을 미리 열어 돌려 쓰기", "pool", "fixed"),
         ("Star", PUR, "켜질 때 한 번 만들어 같이 쓰기", "shared", "newtests"), ("Search", OR, "서버에 기록 남기기", "line", "inquiry"),
         ("Database", DB, "데이터베이스가 꺼진 날", "off", "back"), ("Cloud", CLI, "배포한 곳에서 달라지는 것", "proxy", "four"),
         ("Lightbulb", TEAL, "실제 상황", "closed", "next")]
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
    f.write("\n".join(t) + "\n<aside>" + e("고객 150명이 몰려서 서버가 멈추는 장면에서 시작해요. 1파트에서 까닭을 찾고, 2파트에서 연결 풀과 번호표로 고쳐요. 3파트는 서버가 켜질 때 한 번 만들어 같이 쓰는 것과, 그래서 달라지는 테스트예요. 4파트에서 기록을 남기고, 5파트에서 데이터베이스가 꺼진 날을 준비해요. 6파트는 배포한 곳에서 달라지는 것들이에요. 앞의 문지기 서버, 꺼질 때의 신호, 여러 개로 켜기를 봐요. 7파트는 자주 나는 오류와 배포 전 점검표예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "배포 준비", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
