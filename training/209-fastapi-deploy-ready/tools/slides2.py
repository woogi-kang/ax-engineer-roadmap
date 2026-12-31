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
P5 = "5. 데이터베이스 상태 확인하기"
HL = SC["health"]
o = [sec("off")] + head(P5, "서버는 실행 중인데 상품을 조회하면 500이 나와요")
t1 = T(96, 200, 1728, heads(HL[2]), 30, "2번 터미널 · 데이터베이스가 꺼진 동안")
o.append(t1.html())
o.append(t1.mark(1, 1, "200 OK", SRV))
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "/는 정상이에요", lt(SRV), 1, 28))
yy = t1.top + t1.h + 60
o.append(nbox(96, yy + 40, 330, 150, "고객", CLI, "상품을 조회해요", 2, fs=34))
o.append(nbox(760, yy + 40, 400, 150, "쇼핑몰 API", SRV, "실행 중이에요", 2, fs=34))
o.append(f'<div{fade(2)}>' + cyl(1480, yy + 20, 344, 190, "PostgreSQL", GRAY, "꺼졌어요", fill="#ECEEF2") + '</div>')
o.append(arrow(446, yy + 115, 744, yy + 115, CLI, 2, 6, 20))
o.append(arrow(1176, yy + 115, 1464, yy + 115, RED, 2, 6, 20, dash=True))
o.append(note_box(96, yy + 290, 1728, "프로그램이 실행 중인지만 확인하면 " + b("정상", SRV) + "으로 보여요. 상품을 조회할 수 있는지는 데이터베이스까지 확인해야 알아요.", RED, 3, 32))
o.append(caption(yy + 390, "서버의 상태를 알려 주는 주소를 만들어요. 이름은 보통 /health로 지어요", 4, size=36))
W("off", o, "데이터베이스가 꺼져도 쇼핑몰 서버는 계속 실행돼요. 첫 주소인 /는 데이터베이스를 쓰지 않아서 200으로 응답하기 때문에, 이 주소만 확인하면 문제를 알 수 없어요. 하지만 상품을 조회한 고객은 모두 500을 받아요. 그래서 요청을 처리할 수 있는 상태인지 알려 주는 주소를 따로 만드는 서버가 많아요. 영어로 헬스 체크(health check)라고 해요. 이름이 정해져 있지는 않고 /health나 /healthz를 자주 써요.")

o = [sec("health")] + head(P5, "health.py: SELECT 1을 보내 보고, 실패하면 503")
ed = PYED(96, 190, 1120, HEALTH, 1, len(HEALTH), 26, fname="health.py")
o.append(ed.html())
o.append(ed.lsp(1, ed.find("with pool.connection"), 2, CONN))
o.append(ed.lsp(2, ed.find("except"), 2, RED))
o.append(ed.lsp(3, ed.find('return {"status"'), 1, SRV))
o.append(lspot_off(4))
o.append(note_box(1260, 214, 564, m("SELECT 1", DB) + "<br>테이블을 읽지 않고 숫자 1만 받아서, 연결되는지만 확인해요", CONN, 1, 28))
o.append(note_box(1260, 394, 564, m("timeout=2", OR) + "<br>상품 조회는 5초까지 기다리지만, 상태는 2초까지만 기다려요", OR, 1, 28))
o.append(note_box(1260, 574, 564, b("503 Service Unavailable", RED) + "<br>서버가 지금 요청을 처리할 수 없다는 상태 코드예요", RED, 2, 28))
o.append(note_box(96, ed.top + ed.h + 40, 1728, m("main.py", PUR) + "에는 " + m("import health", PUR) + "와 " + m("app.include_router(health.router)", PUR) + " 두 줄을 추가해요.", PUR, 4, 30))
o.append(why("세마포어를 거치지 않아요. 요청이 몰려도 서버의 상태는 빨리 알려야 해요.", 5))
W("health", o, "health.py는 풀에서 연결을 하나 빌려 SELECT 1을 보내요. 테이블을 읽지 않는 짧은 SQL이라 자주 실행해도 부담이 작아요. 연결을 얻지 못하면 PoolTimeout이, 연결을 얻은 뒤 SQL을 보내다 실패하면 psycopg의 Error가 나요. 둘 다 잡아서 503으로 응답해요. 500은 코드에서 예상하지 못한 오류가 났다는 뜻이고, 503은 지금은 처리할 수 없으니 나중에 다시 요청하라는 뜻이에요. 확인하는 쪽도 오래 기다리지 않기 때문에 제한 시간을 2초로 짧게 정했어요. Redis와 택배사는 확인하지 않아요. 꺼져 있어도 상품을 조회하고 주문할 수 있기 때문이에요. 다만 Redis가 꺼져 있는 동안 들어온 주문은 영수증 메일이 나가지 않으니, cache.py의 경고를 보면 바로 다시 실행해야 해요. 꺼지면 서비스를 할 수 없는 것만 /health에서 확인하세요.")

o = [sec("ask_health")] + head(P5, "클라우드가 몇 초마다 /health를 확인해요")
t1 = T(96, 196, 850, heads(HL[0]), 25, "데이터베이스가 실행 중일 때")
t2 = T(974, 196, 850, heads(HL[1]), 25, "데이터베이스를 종료했을 때", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.mark(1, 1, "200 OK", SRV)); o.append(t2.mark(1, 1, "503 Service Unavailable", RED))
yy = t1.top + t1.h + 70
o.append(nbox(96, yy + 80, 400, 150, "확인하는 쪽", PUR, "클라우드, 모니터링 도구", 2, fs=32))
o.append(arrow(516, yy + 125, 800, yy + 60, PUR, 2, 6, 20)); o.append(arrow(516, yy + 185, 800, yy + 250, PUR, 2, 6, 20))
o.append(p(f"position:absolute;left:520px;top:{yy + 134}px;width:260px;text-align:center;font-size:26px;font-weight:700;color:{PUR}", "GET /health", fade(2)))
o.append(nbox(820, yy, 330, 120, "서버 1", SRV, "200", 2, fs=30)); o.append(nbox(820, yy + 190, 330, 120, "서버 2", RED, "503", 2, fs=30))
o.append(note_box(1200, yy + 14, 624, b("고객의 요청을 계속 보내요", SRV), SRV, 3, 31))
o.append(note_box(1200, yy + 180, 624, b("요청을 보내지 않고 담당자에게 알려요", RED) + "<br>서버를 새로 켜는 서비스에는 " + m("/", SRV) + "를 적어요", RED, 3, 31))
o.append(caption(yy + 370, "확인하는 프로그램은 본문이 아니라 상태 코드를 보고 판단해요", 4, size=34))
W("ask_health", o, "/health에는 주로 프로그램이 요청을 보내요. 클라우드에 배포할 때 상태를 확인할 주소를 설정해 두면, 몇 초마다 GET /health를 보내요. 200이 오면 고객의 요청을 그 서버로 보내고, 503이 몇 번 이어지면 그 서버로 보내지 않고 담당자에게 알려요. 상태 코드로 판단하기 때문에, 200으로 응답하면서 본문에만 문제가 있다고 적으면 정상인 서버로 처리돼요. AWS의 ECS처럼 상태 확인에 실패한 서버를 새로 켜는 서비스도 있어요. 이런 서비스에 /health를 적으면, 데이터베이스가 꺼졌을 때 멀쩡한 쇼핑몰 서버까지 계속 새로 켜요. 서버를 새로 켜도 데이터베이스는 돌아오지 않아요. 그래서 서버를 새로 켤지 정하는 확인에는 데이터베이스를 쓰지 않는 /를 적고, /health는 요청을 보낼지 정하거나 담당자에게 알리는 데 써요. 날짜 같은 헤더는 화면에서 뺐어요.")

bn, bc = answers("back_no_check", 0), answers("back_check", 0)
o = [sec("back")] + head(P5, "데이터베이스가 다시 켜지면 끊긴 연결부터 걸러요")
t0 = T(96, 190, 1728, [("cmd", "docker restart my-pg")], 27, "2번 터미널 · 풀의 연결 10개가 모두 끊겨요")
o.append(t0.html())
t1 = T(96, t0.top + t0.h + 26, 850, load_rows("back_no_check", 0), 25, "check를 설정하지 않은 풀", fade(1))
t2 = T(974, t0.top + t0.h + 26, 850, load_rows("back_check", 0), 25, "check=ConnectionPool.check_connection", fade(2))
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, 1, f"500 {bn['500']}번", RED)); o.append(t2.box(2, 1, f"200 {bc['200']}번", SRV))
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, b("끊긴 연결을 그대로 빌려줘요", RED) + "<br>풀은 연결이 끊긴 것을 바로 알지 못해요. 끊긴 연결을 받은 요청 10개가 500으로 실패했어요.", RED, 1, 30))
o.append(note_box(974, yy, 850, b("빌려주기 전에 확인해요", SRV) + "<br>끊긴 연결은 버리고 새로 열어요. 같은 테스트에서 실패한 요청이 없었어요.", SRV, 2, 30))
o.append(caption(yy + 210, "요청마다 연결을 새로 열 때는 없던 문제예요. 풀을 쓰면 check도 함께 설정하세요", 3, size=33))
W("back", o, f"데이터베이스를 다시 시작하면 풀에 있던 연결은 모두 끊겨요. 데이터베이스를 업데이트하느라 잠깐 종료하는 일은 실제로도 자주 있어요. check를 설정하지 않으면 풀은 끊긴 연결을 그대로 빌려줘요. 연결 10개만큼 {bn['500']}번이 500이었어요. check를 설정하면 빌려주기 전에 연결을 확인하고, 끊긴 연결은 버리고 새로 열어요. 같은 테스트에서 {bc['200']}번이 모두 200이었어요. 확인하는 시간은 아주 짧아요. 요청이 한 건씩 들어올 때는 check가 있어도 끊긴 연결을 차례로 만나요. 직접 재 보니 처음 두 건은 5초 뒤 500을 받고 세 번째부터 정상이었어요. /health도 503이 세 번 나온 뒤 200으로 돌아왔어요. 이때도 쇼핑몰 서버를 다시 시작할 필요는 없었어요.")

# =====================================================================================================================
# Part 6: what changes away from home
# =====================================================================================================================
P6 = "6. 배포 환경에서 달라지는 것"
o = [sec("proxy")] + head(P6, "배포하면 고객의 요청이 프록시를 거쳐서 와요")
yy = 300
o.append(nbox(96, yy, 400, 170, "고객", CLI, "203.0.113.7", fs=36))
o.append(nbox(760, yy, 400, 170, "프록시", PUR, "nginx, 클라우드의 입구", fs=36))
o.append(nbox(1424, yy, 400, 170, "쇼핑몰 API", SRV, "fastapi run", fs=36))
o.append(arrow(516, yy + 85, 744, yy + 85, CLI, 1, 7, 22)); o.append(arrow(1180, yy + 85, 1408, yy + 85, OR, 1, 7, 22))
o.append(p(f"position:absolute;left:506px;top:{yy + 20}px;width:244px;text-align:center;font-size:30px;font-weight:700;color:{CLI}", "https", fade(1)))
o.append(p(f"position:absolute;left:1170px;top:{yy + 20}px;width:244px;text-align:center;font-size:30px;font-weight:700;color:{OR}", "http", fade(1)))
o.append(note_box(96, 200, 1728, "Docker 3강에서 앞에 둔 nginx가 프록시예요. 배포 환경에는 대부분 프록시가 있고, https 암호화도 프록시가 처리해요.", PUR, None, 30))
o.append(card(96, 560, 844, 250, RED, "프록시 때문에 달라지는 정보", "로그의 IP 주소가 모두 프록시의 주소예요.<br>https로 온 요청도 http로 처리돼요.", 2, 31))
o.append(card(980, 560, 844, 250, PUR, "프록시가 원래 정보를 헤더에 적어요", m("X-Forwarded-For", PUR) + " 고객의 IP 주소<br>" + m("X-Forwarded-Proto", PUR) + " 고객이 쓴 방식(https)", 3, 31))
o.append(caption(870, "서버가 이 헤더를 읽으면 로그에 고객의 IP 주소가 남고, 응답에 적는 주소도 https로 시작해요", 4, size=34))
W("proxy", o, "배포하면 고객의 요청은 우리 서버로 바로 오지 않고 프록시를 먼저 거쳐요. Docker 3강에서 nginx로 만든 리버스 프록시와 같은 역할이에요. 클라우드에서는 직접 실행하지 않아도 앞에 프록시가 있어요. https 암호를 푸는 일도 프록시가 하기 때문에 우리 서버에는 http로 요청이 와요. 그래서 두 가지가 달라져요. 로그에는 모든 요청이 프록시의 주소에서 온 것으로 남고, 우리 서버가 만드는 주소는 http로 시작해요. 프록시는 원래 정보를 X-Forwarded로 시작하는 헤더에 적어 보내요. 203.0.113.7은 설명서의 예시에 쓰도록 정해진 주소예요.")

px, pn = SC["proxy"], SC["proxy_no"]
loc = lambda r: next(l for l in clean(r["out"]).split("\n") if l.startswith("location"))
short = lambda r: re.sub(r" -H 'X-Forwarded-For: (\S+)' -H 'X-Forwarded-Proto: https'", "", r["cmd"])
o = [sec("forwarded")] + head(P6, "X-Forwarded 헤더가 있으면 https 주소로 안내해요")
t1 = T(96, 190, 1728, [("cmd", px[0]["cmd"]), ("hdr", loc(px[0]))], 27, "2번 터미널 · 헤더 없이 보낸 요청")
o.append(t1.html())
o.append(t1.under(1, 1, "http://", RED))
t2 = T(96, t1.top + t1.h + 22, 1728, [("cmd", px[1]["cmd"]), ("hdr", loc(px[1]))], 27, "2번 터미널 · 프록시가 붙이는 헤더를 직접 적은 요청", fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, "https://", SRV))
t3 = S_(96, t2.top + t2.h + 22, 1728, [srow(px[0]["server"][0]), srow(px[1]["server"][0])], 27, "서버 터미널", fade(3))
o.append(t3.html())
o.append(t3.box(3, 0, "127.0.0.1", RED)); o.append(t3.box(3, 1, "203.0.113.7", SRV))
o.append(note_box(96, t3.top + t3.h + 44, 1728, "주소 끝에 " + m("/", OR) + "가 있으면 FastAPI가 " + m("location", CLI) + "에 올바른 주소를 적어 응답해요. 여기에 http 주소가 있으면 https 화면에서 막혀요.", OR, 4, 31))
o.append(caption(t3.top + t3.h + 150, "fastapi run이 이 헤더를 읽어서, 코드를 따로 쓰지 않아도 돼요", 5, size=33))
W("forwarded", o, "프록시가 없어도 curl로 같은 헤더를 붙여 확인할 수 있어요. /products/처럼 끝에 빗금이 있는 주소로 요청하면 FastAPI는 307로 응답하면서 올바른 주소를 location 헤더에 적어요. X-Forwarded-Proto가 없을 때는 http로 시작하는 주소가 나와요. https로 연 화면에서 http 주소로 이동하라고 하면 브라우저가 막기 때문에, 개발할 때는 없던 오류가 배포한 뒤에 생겨요. 헤더를 붙이면 https로 바뀌어요. 서버 로그의 IP 주소도 127.0.0.1에서 203.0.113.7로 바뀌었어요. localhost:8000은 curl에 적은 주소라서 그대로예요. 다른 헤더와 날짜는 화면에서 뺐어요.")

o = [sec("trust")] + head(P6, "믿을 수 있는 프록시가 붙인 헤더만 읽어요")
t1 = T(96, 190, 1728, [("cmd", "uv run fastapi run --forwarded-allow-ips 10.0.0.9")], 30, "서버 터미널 · 믿을 프록시의 주소를 10.0.0.9로 설정")
o.append(t1.html())
o.append(t1.under(1, 0, "10.0.0.9", PUR))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", pn[0]["cmd"]), ("hdr", loc(pn[0]))], 27, "2번 터미널 · 127.0.0.1에서 헤더를 붙여 보낸 요청", fade(1))
o.append(t2.html())
o.append(t2.box(1, 1, "http://", RED))
o.append(tag(t2.xs(1, t2.lines[1][1]) + 40, t2.y(1), "헤더를 무시했어요", lt(RED), 1, 27))
RW = [["기본값", m("127.0.0.1", CLI), "같은 컴퓨터에 있는 프록시만 믿어요"], ["프록시가 다른 컴퓨터에 있을 때", m("--forwarded-allow-ips 10.0.0.9", PUR), "10.0.0.9에서 온 헤더만 믿어요"], ["모든 요청이 프록시를 거칠 때", m('--forwarded-allow-ips "*"', OR), "서버에 바로 접속할 수 없을 때만 써요"]]
o.append(table(96, t2.top + t2.h + 40, 1728, [("상황", 460), ("믿는 주소", 640), ("설명", 628)], RW, 29, 96, attrs=STAGGER(2, 120)))
o.append(why("헤더는 누구나 적을 수 있어서, 모두 믿으면 고객이 자기 IP 주소를 속일 수 있어요.", 3))
W("trust", o, "헤더는 요청을 보내는 사람이 마음대로 적을 수 있어요. 방금도 curl로 직접 붙였어요. 모든 헤더를 믿으면 고객이 자기 IP 주소를 속일 수 있어요. 그러면 IP 주소별로 요청 횟수를 제한해도 피해 갈 수 있고, 로그에 남은 주소도 믿을 수 없어요. 그래서 fastapi run은 기본값으로 같은 컴퓨터인 127.0.0.1에서 온 헤더만 읽어요. 프록시가 다른 컴퓨터에 있으면 그 주소를 --forwarded-allow-ips에 적어요. 별표는 모든 주소를 믿는다는 뜻이에요. 클라우드처럼 프록시를 거치지 않으면 서버에 접속할 수 없을 때만 쓰세요. FORWARDED_ALLOW_IPS 환경 변수로 설정해도 돼요. 17강에서 만든 로그인 제한은 아이디로 횟수를 세기 때문에 주소를 속여도 피할 수 없어요. 설치된 uvicorn 0.58.0의 코드에서 확인한 내용이에요.")

oi, ok_ = SC["off_int"][0], SC["off_kill"][0]
o = [sec("graceful")] + head(P6, "종료 신호를 받아도 처리 중인 요청에는 응답해요")
t1 = T(96, 196, 1728, [("cmd", oi["cmd"]), ("out", clean(oi["out"]))], 27, "2번 터미널 · 2초 걸리는 요청을 보내고 바로 서버에서 Ctrl+C를 눌렀을 때")
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 30, t1.y(1), "응답이 왔어요", lt(SRV), 3, 27))
sv = [info(l) for l in oi["server"]]
t2 = S_(96, t1.top + t1.h + 26, 1728, sv, 25, "서버 터미널", fade(1))
o.append(t2.html())
o.append(t2.under(1, t2.find("Shutting down"), "Shutting down", RED))
o.append(t2.under(2, t2.find("Waiting for connections"), "Waiting for connections to close", OR))
o.append(t2.box(3, t2.find("GET /delivery-fees 200"), "200 " + re.search(r"200 (\d+ms)", " ".join(sv)).group(1), SRV))
o.append(note_box(96, t2.top + t2.h + 44, 1728, "새 요청은 받지 않고, " + b("처리 중인 요청", SRV) + "을 마친 다음 풀을 닫고 종료해요. 이 순서를 지키지 않으면 배포할 때마다 응답을 받지 못하는 고객이 생겨요.", OR, 4, 31))
W("graceful", o, "코드를 고쳐 배포할 때마다 실행 중인 서버를 종료하고 새 서버를 실행해요. 종료하는 순간에 처리 중이던 요청이 어떻게 되는지 확인했어요. 새벽배송만 늦게 응답하게 설정하고, 2초 걸리는 배송비 요청을 보낸 뒤 바로 Ctrl+C를 눌렀어요. 서버는 Shutting down을 출력한 뒤에도 연결이 끝나기를 기다렸다가 응답을 보냈어요. 그다음 시작할 때 만든 것들을 닫고 종료했어요. 풀을 닫는 코드는 처리 중인 요청이 모두 끝난 뒤에 실행돼요. 기다리는 중에 Ctrl+C를 한 번 더 누르면 바로 종료돼요. 16강의 출고 화면처럼 오래 이어지는 연결이 있으면 그 연결이 끝날 때까지 기다려요. 우리 출고 화면은 10초마다 연결을 끊고 다시 이어서 길어도 10초예요. 화면에서 시각의 날짜는 뺐고, 왼쪽의 등급 표시는 INFO로 바꿔 적었어요.")

o = [sec("signals")] + head(P6, "종료를 요청하는 신호와 강제 종료하는 신호")
RW = [["직접 누른 " + m("Ctrl+C", CLI), m("SIGINT", CLI), "처리 중인 요청을 마치고 종료", "응답을 받아요"], ["클라우드, " + m("docker stop", CLI), m("SIGTERM", SRV), "처리 중인 요청을 마치고 종료", "응답을 받아요"], ["제한 시간이 지났을 때", m("SIGKILL", RED), "바로 강제 종료", m("Empty reply", RED)]]
o.append(table(96, 196, 1728, [("종료하는 방법", 480), ("보내는 신호", 330), ("서버의 동작", 520), ("요청한 고객", 398)], RW, 31, 104, attrs=STAGGER(1, 130)))
t1 = T(96, 636, 1060, [("cmd", ok_["cmd"]), ("err", clean(ok_["out"]))], 28, "2번 터미널 · 강제 종료했을 때", fade(2))
o.append(t1.html())
o.append(t1.under(2, 1, "Empty reply", RED))
o.append(note_box(1200, 644, 624, b("기다리는 시간이 정해져 있어요", OR) + "<br>" + m("docker stop", CLI) + "은 10초를 기다린 뒤 강제 종료해요", OR, 2, 29))
o.append(note_box(96, 860, 1728, "10초 넘게 걸리는 일은 요청 안에서 처리하지 말고 18강의 작업 큐에 넣어요. " + m("worker.py", SRV) + "는 중단된 작업을 다시 처리해요.", SRV, 3, 31))
o.append(why("Windows에는 이 신호가 없어서 Ctrl+C로만 확인해요. 클라우드 서버는 대부분 Linux예요.", 4))
W("signals", o, "운영체제는 프로그램에 종료하라는 신호를 보내요. Ctrl+C는 SIGINT를, docker stop과 대부분의 클라우드는 SIGTERM을 보내요. 두 신호를 받은 프로그램은 처리 중인 일을 마치고 종료할 수 있어요. 둘 다 보내 봤고 결과가 같았어요. SIGKILL은 프로그램에 정리할 시간을 주지 않고 운영체제가 바로 종료해요. 이때 고객은 응답 내용이 없다는 Empty reply 오류를 받아요. docker stop은 SIGTERM을 보내고 10초를 기다린 뒤에도 실행 중이면 SIGKILL을 보내요. 클라우드도 기다리는 시간이 정해져 있고 서비스마다 달라요. 그래서 오래 걸리는 일은 요청 안에서 처리하지 않고 18강의 작업 큐에 넣어요. Docker 공식 저장소의 docker stop 설명서에서 2026년 12월 28일에 확인했어요.")

wk = took("workers", 0)
o = [sec("workers")] + head(P6, f"서버 프로세스를 네 개 실행하면 1초에 {wk[1]}번 처리해요")
wl = [l for l in clean(SC["workers_on"][0]["out"]).split("\n") if "process [" in l]
t1 = S_(96, 196, 850, [re.sub(r"^\s*▕\s*", "INFO  ", l) for l in wl], 26, "uv run fastapi run --workers 4")
o.append(t1.html())
t2 = T(974, 196, 850, load_rows("workers", 0), 26, "2번 터미널 · 150명, 1,500번", fade(1))
o.append(t2.html())
o.append(t2.box(1, 2, f"{wk[1]}번", SRV))
yy = max(t1.top + t1.h, t2.top + t2.h) + 60
mx = float(wk[1])
for k, (nm, v, c_) in enumerate((("고치기 전", bf[1], RED), ("풀, 세마포어", af[1], CLI), ("서버 네 개", wk[1], SRV))):
    y_ = yy + k * 92
    o.append(p(f"position:absolute;left:96px;top:{y_ + 8}px;width:240px;font-size:30px;font-weight:700;color:{c_};white-space:nowrap", nm, fade(2)))
    o.append(f'<div{WIPE(2)}{DELAY(k * 250)} style="position:absolute;left:350px;top:{y_}px;width:{1080 * float(v) / mx:.0f}px;height:64px;border-radius:12px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{350 + 1080 * float(v) / mx + 20:.0f}px;top:{y_ + 4}px;font-size:36px;font-weight:900;color:{c_};white-space:nowrap", f"1초에 {v}번", fade(2)))
o.append(note_box(96, yy + 310, 1728, "프로세스 네 개가 8000번 포트로 들어온 요청을 나눠 처리해요. " + b("CPU 코어 수까지만", MAG) + " 늘리세요. 더 늘려도 빨라지지 않아요.", MAG, 3, 31))
W("workers", o, f"--workers 4를 붙이면 같은 서버가 프로세스 네 개로 실행돼요. 부모 프로세스가 네 개를 관리하고, 하나가 꺼지면 새로 실행해요. 같은 부하 테스트에서 1초에 처리한 요청이 {af[1]}번에서 {wk[1]}번으로 늘었어요. 코드는 바꾸지 않았어요. 파이썬 프로세스 하나는 한 번에 코어 하나로만 계산하는데, 요청을 해석하고 JSON을 만드는 계산을 코어 네 개로 나눴기 때문이에요. 15강에서 계산을 프로세스로 나눴을 때와 같은 원리예요. load.py와 데이터베이스도 같은 컴퓨터의 코어를 써서 네 배까지 늘지는 않아요. 쿠버네티스나 클라우드가 서버 수를 직접 늘리는 환경에서는 --workers 없이 하나씩 실행하기도 해요.")

wu = SC["workers_used"][0]
o = [sec("four")] + head(P6, "서버가 네 개면 연결 풀과 세마포어도 네 개씩 생겨요")
for k in range(4):
    x_ = 96 + k * 290
    o.append(f'<div{rise(1)} style="position:absolute;left:{x_}px;top:200px;width:270px;height:230px;box-sizing:border-box;border:4px solid {SRV};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_}px;top:220px;width:270px;text-align:center;font-size:28px;font-weight:700;color:{SRV}", f"서버 {k + 1}", fade(1)))
    o.append(f'<div{fade(1)}>' + customers(x_ + 48, 278, 180, 10, CONN, None, 26, 11) + '</div>')
    o.append(p(f"position:absolute;left:{x_}px;top:372px;width:270px;text-align:center;font-size:25px;color:{CONN};font-weight:700", "연결 10개", fade(1)))
o.append(p(f"position:absolute;left:1270px;top:236px;width:554px;font-size:32px;line-height:1.4;color:{INK};font-weight:700", "서버 수 × 풀 크기", fade(2)))
o.append(p(f"position:absolute;left:1270px;top:290px;width:554px;font-size:72px;font-weight:900;color:{OR};white-space:nowrap", "4 × 10 = 40개", fade(2)))
t1 = T(96, 460, 1728, [("cmd", wu["cmd"])] + kinds(clean(wu["out"]))[2:3], 24, "2번 터미널 · 데이터베이스에 열린 연결 수 조회", fade(2))
o.append(t1.html())
o.append(t1.box(2, 1, "40", OR))
RW = [["데이터베이스 연결", "서버 수만큼 늘어요", "worker.py까지 더해 100개 미만으로 정해요"], ["변수에 저장한 값", "서버마다 달라요", "Redis나 데이터베이스에 저장해요"], ["16강의 대화방", "17강에서 Redis로 연결했어요", "어느 서버에 접속해도 함께 대화해요"]]
o.append(table(96, t1.top + t1.h + 36, 1728, [("확인할 것", 500), ("서버가 여러 개일 때", 600), ("할 일", 628)], RW, 29, 78, attrs=STAGGER(3, 120), colors={(0, 1): OR, (1, 1): RED, (2, 1): SRV}))
W("four", o, "프로세스는 메모리를 함께 쓰지 않기 때문에 풀과 세마포어도 서버마다 따로 생겨요. 서버 네 개가 연결을 10개씩 열어 모두 40개이고, 데이터베이스에서 조회한 값도 40이에요. 이 합이 데이터베이스가 받는 100개를 넘으면 안 돼요. 관리자용 3개, worker.py가 여는 연결, psql로 접속하는 연결까지 생각해서 여유를 남겨요. 서버를 열 개로 늘리면 풀 크기를 줄여야 해요. 파이썬 변수에 저장한 값도 서버마다 달라요. 첫 요청은 1번 서버로, 다음 요청은 3번 서버로 갈 수 있어서, 방문자 수를 변수로 세면 응답할 때마다 숫자가 달라져요. 우리 앱은 17강에서 캐시와 대화방을, 18강에서 작업 큐를 Redis에 저장하게 바꿔서 서버를 여러 개 실행해도 괜찮아요. 풀은 처음에 연결 네 개를 열고 요청이 많으면 10개까지 늘려요. 40은 부하 테스트를 한 뒤에 조회한 값이에요.")

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"
def pline(scene):
    return next(l for l in SC[scene][0]["server"] if l.startswith("psycopg_pool.PoolClosed"))
o = [sec("closed")] + head(P7, "풀이 열려 있지 않을 때 나는 오류 두 가지")
MS, MO = F["d/main_no_scope"], F["d/main_no_open"]
i1 = next(k for k, l in enumerate(MS) if l.startswith("app = FastAPI")) + 1
i2 = next(k for k, l in enumerate(MO) if l.startswith("app = FastAPI")) + 1
e1 = PYED(96, 190, 1728, MS, i1, i1, 30, fname="main.py")
o.append(e1.html())
o.append(e1.boxw(1, 0, "Depends(open_pool)", RED))
o.append(tag(e1.end(0) + 40, e1.cy(0), 'scope="lifespan"이 없어요', lt(RED), 1, 27))
t1 = S_(96, e1.top + e1.h + 14, 1728, [pline("e_no_scope")], 25, "서버 터미널 · 두 번째 요청부터 나는 오류", fade(1))
o.append(t1.html())
o.append(t1.under(1, 0, "already been opened/closed", RED))
e2 = PYED(96, t1.top + t1.h + 40, 1728, MO, i2, i2, 30, fname="main.py", attrs=fade(2))
o.append(e2.html())
o.append(tag(e2.end(0) + 40, e2.cy(0), "open_pool이 없어요", lt(RED), 2, 27))
t2 = S_(96, e2.top + e2.h + 14, 1728, [pline("e_no_open")], 25, "서버 터미널 · 첫 번째 요청부터 나는 오류", fade(2))
o.append(t2.html())
o.append(t2.under(2, 0, "is not open yet", RED))
o.append(fix(t2.top + t2.h + 34, m('FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])', SRV) + "처럼 적어요", 3))
o.append(p(f"position:absolute;left:96px;top:{t2.top + t2.h + 92:.0f}px;width:1728px;font-size:29px;color:{INK}", m("worker.py", CONN) + "는 FastAPI 앱이 아니라서 " + m("with pool:", CONN) + "을 직접 적어요. 빠뜨리면 두 번째 오류가 나요", rise(4)))
W("closed", o, "풀에서 나는 오류는 대부분 풀을 여는 코드를 확인하면 해결돼요. scope를 적지 않으면 첫 번째 요청에서 풀을 열고 그 요청이 끝날 때 닫아요. 풀은 한 번 닫으면 다시 열 수 없으니 두 번째 요청부터 모두 실패해요. 첫 번째 요청은 성공하기 때문에 원인을 찾기 어려워요. already been opened/closed가 보이면 scope부터 확인하세요. is not open yet은 풀을 여는 코드가 실행되지 않았다는 뜻이에요. main.py에 open_pool이 있는지 확인해요. worker.py도 데이터베이스를 쓰지만 FastAPI 앱이 아니라서 시작할 때 실행되는 의존성이 없어요. 그래서 반복문을 with pool: 안에 넣었어요. 두 경우 모두 고객은 문의 번호가 적힌 500을 받아요.")

o = [sec("size")] + head(P7, "풀 크기는 계산으로 정하고 부하 테스트로 확인해요")
QS = [("1", "데이터베이스가 받는 연결 수 확인", "SHOW max_connections의 100에서 관리자용 3개를 빼요", OR), ("2", "연결하는 프로그램 수 세기", "서버 네 개와 작업자 하나, 모두 다섯 개", SRV),
      ("3", "나눈 값보다 작게 정하기", "97 ÷ 5는 19이고, 여유를 두고 10으로 시작해요", CONN), ("4", "부하 테스트로 확인하기", "500이 없는지, 느린 5%가 몇 ms인지 확인해요", CLI)]
for k, (n_, q, a, c) in enumerate(QS):
    yy = 196 + k * 150
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:132px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:28px">'
             + p(f"width:56px;flex:none;font-size:50px;font-weight:900;color:{c}", n_) + p(f"width:700px;flex:none;font-size:33px;font-weight:700;color:{INK};word-break:keep-all", q) + p(f"flex:1;font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", a) + '</div>')
o.append(note_box(96, 820, 1728, b("느린 5%도 확인해요. ", OR) + "평균만 보면 100명 중 가장 오래 기다린 5명이 몇 초를 기다렸는지 알 수 없어요.", OR, 5, 32))
o.append(caption(910, "풀을 키워도 데이터베이스가 동시에 계산하는 수는 CPU 코어 수까지예요", 6, SUB, 31))
W("size", o, "풀 크기는 데이터베이스가 받는 연결 수를 연결하는 프로그램 수로 나눈 값보다 작아야 해요. 100에서 관리자용 3을 빼고 다섯으로 나누면 19예요. psql로 접속할 연결까지 남겨 두려고 10으로 시작했어요. 정한 다음에는 부하 테스트로 확인해요. load.py의 마지막 줄에 나오는 느린 5%는 응답 시간을 짧은 순서로 늘어놓았을 때 95% 지점의 값이에요. 다른 자료에서는 p95라고 적어요. 평균만 보면 몇 명이 아주 오래 기다린 것을 놓쳐요. 풀을 키운다고 꼭 빨라지지는 않아요. 데이터베이스도 CPU 코어 수만큼만 동시에 계산하고 나머지는 차례를 기다려요. 부하 테스트는 내 컴퓨터나 허락받은 테스트용 서버에만 하세요. 클라우드에서는 요금이 나올 수도 있어요.")

o = [sec("checklist")] + head(P7, "배포하기 전에 확인할 여덟 가지")
CK = [(".env가 git에 없어요", "git ls-files .env를 실행했을 때 출력이 없어요", RED), ("비밀번호와 SECRET_KEY를 새로 만들었어요", "수업에서 쓴 cafe1234는 쓰지 않아요", RED), ("ALLOW_ORIGIN이 배포한 화면의 주소예요", "https로 시작하는 주소로 바꿔요", CLI), ("/docs를 공개할지 정했어요", "숨기려면 FastAPI(docs_url=None, …)", CLI),
      ("/health가 200이에요", "데이터베이스를 종료하면 503인지도 확인해요", SRV), ("전체 연결 수를 계산했어요", "서버 수 × 풀 크기 + 작업자의 풀 크기", OR), ("로그에 비밀 값이 없어요", "토큰, 비밀번호, 요청 본문은 적지 않아요", PUR), ("테스트가 모두 통과해요", "uv run pytest로 48 passed", SRV)]
for k, (t_, d_, c_) in enumerate(CK):
    x_, y_ = 96 + (k % 2) * 876, 196 + (k // 2) * 178
    o.append(f'<div{rise(k // 2 + 1)} style="position:absolute;left:{x_}px;top:{y_}px;width:852px;height:160px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:26px;padding:0 32px">'
             f'<div style="width:52px;height:52px;flex:none;box-sizing:border-box;border:5px solid {c_};border-radius:12px"></div><div style="flex:1;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:32px;font-weight:700;color:{INK};word-break:keep-all", e(t_)) + p(f"font-size:27px;color:{SUB};word-break:keep-all", e(d_)) + '</div></div>')
W("checklist", o, "배포하기 전에 하나씩 확인할 목록이에요. 위의 두 가지가 가장 중요해요. .env가 한 번이라도 GitHub에 올라갔다면 파일을 지워도 기록에 남으니, 안에 있던 비밀번호와 키를 새로 만들어요. SECRET_KEY가 알려지면 누구나 관리자 토큰을 만들 수 있어요. ALLOW_ORIGIN은 지금 localhost:5173이라서 그대로 두면 배포한 화면의 요청이 막혀요. /docs는 모든 주소와 요청 형식을 보여 줘요. 연습용 서비스라면 공개해도 되고, 숨기려면 FastAPI를 만들 때 docs_url, redoc_url, openapi_url을 None으로 적어요. 아래 네 가지는 오늘 고친 코드로 확인해요. 비밀번호 같은 값은 배포한 환경의 환경 변수나 비밀 보관함에 저장해요. 클라우드 과목에서 해 봐요.")

o = [sec("next")] + head(P7, "배포할 때 남은 일은 클라우드 과목에서 해요")
LF = [["다른 컴퓨터에서 똑같이 실행하기", "uv와 코드를 직접 옮겨야 해요", "Dockerfile로 이미지 만들기"], ["https로 접속하기", "서버가 http로만 응답해요", "클라우드의 프록시와 인증서"], ["비밀번호 보관하기", ".env 파일이 내 컴퓨터에 있어요", "비밀 보관함과 환경 변수"], ["로그와 /health 확인하기", "터미널을 직접 봐야 해요", "로그 모아 보기와 알림"]]
o.append(table(96, 200, 1728, [("남은 일", 640), ("지금", 560), ("클라우드 과목에서 할 일", 528)], [[e(c) for c in r] for r in LF], 30, 116, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(4)}))
o.append(note_box(96, 830, 1728, "클라우드 과목에서 배우는 방법은 " + m("~/shop-api", SRV) + "에도 쓸 수 있어요. " + b("코드를 GitHub에 올려 두세요.", RC), RC, 2, 32))
W("next", o, "오늘은 코드를 준비했고, 인터넷에 올리는 일은 클라우드 과목에서 해요. 우리 앱을 이미지로 만드는 Dockerfile, https에 필요한 인증서, 비밀번호를 저장하는 보관함, 로그를 모아 보는 화면을 거기서 만들어요. 그 과목은 따로 준비한 예제 앱으로 진행하고, 같은 방법으로 오늘 만든 코드도 배포할 수 있어요. 클라우드에 올리는 서버는 대부분 SIGTERM을 받으면 처리 중인 요청을 마치고, 상태를 확인하는 요청에 응답하고, 로그를 터미널에 출력해야 해요. 요청을 여러 컴퓨터에 나눠 보내는 방법이나 쿠버네티스는 이 과정에서 다루지 않아요. 완성한 코드는 커밋해서 GitHub에 올려 두세요. 올리기 전에 .env가 빠졌는지 먼저 확인해요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "오류가 났을 때 확인하는 표")
TRB = [("too many clients already", "요청마다 연결을 새로 열어요", "풀 쓰기, 서버 수 × 풀 크기 계산"),
       ("couldn't get a connection after 5.00 sec", "wait_turn이 없거나 데이터베이스가 꺼졌어요", "Depends(wait_turn), /health 확인"),
       ("PoolClosed … cannot be reused", "닫힌 풀을 다시 열었어요", 'scope="lifespan", open_pool 확인'),
       ("is not open yet", "풀을 여는 코드가 실행되지 않았어요", "main.py의 dependencies"),
       ("배송비가 200인데 빈 목록이에요", "배송비 서버가 꺼졌거나 연결이 모자라요", "경고가 PoolTimeout이면 연결 늘리기"),
       ("고쳤는데 그대로예요", "fastapi run은 저장해도 그대로 실행돼요", "Ctrl+C로 종료하고 다시 실행"),
       ("location이 http://로 시작해요", "프록시가 붙인 헤더를 읽지 않았어요", "--forwarded-allow-ips")]
o.append(table(96, 196, 1728, [("증상", 660), ("원인", 540), ("해결", 528)], [[e(c) for c in r] for r in TRB], 26, 94, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 본 오류를 한 표에 모았어요. 위의 네 줄은 서버 터미널이나 테스트 결과의 마지막 줄에서 찾아요. couldn't get a connection은 원인이 두 가지예요. curl로 /health에 요청해서 503이면 데이터베이스가 꺼진 것이고, 200이면 wait_turn을 거치지 않는 경로가 있는지 확인해요. 코드를 고쳤는데 결과가 그대로라면 서버를 다시 실행했는지 먼저 확인하세요. fastapi dev와 달리 fastapi run은 파일을 저장해도 다시 시작하지 않아요.")

o = [sec("recap")] + head(PW_, "고치기 전과 후에 달라진 것")
RCP = [("고객 150명이 1,500번 요청", f"{an['500'] + an['ReadError']}번 실패", "0번, 1초에 " + af[1] + "번", "풀 + 세마포어"), ("배송비 100명", f"{ce[1]:.1f}초", f"{co[1]:.1f}초", "AsyncClient 하나, 연결 300개"), ("오류가 났을 때", "Internal Server Error", "문의 번호와 로그", "logs.py"),
       ("데이터베이스가 꺼졌을 때", "고객 문의로 알아요", "/health가 503", "health.py"), ("서버를 종료할 때", "확인하지 않았어요", "처리 중인 요청을 마쳐요", "SIGTERM")]
o.append(table(96, 190, 1728, [("상황", 420), ("고치기 전", 420), ("고친 뒤", 440), ("사용한 것", 448)], [[e(c) for c in r] for r in RCP], 29, 92, attrs=STAGGER(1, 100), colors={**{(r, 1): RED for r in range(5)}, **{(r, 2): SRV for r in range(5)}}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:180px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "1초보다 오래 걸린 요청만 WARNING으로 남겨 보세요. 응답은 그대로이고 로그의 등급만 달라져요. fee_server.py 10을 실행하고 배송비를 조회하면 확인할 수 있어요.") + '</div>')
W("recap", o, "고객이 몰려도 요청이 실패하지 않고, 문제가 생기면 문의 번호로 로그를 찾을 수 있어요. 데이터베이스가 꺼지면 /health가 503으로 알리고, 서버를 종료할 때는 처리 중인 요청을 마쳐요. 해 보기는 logs.py의 마지막 log.info를 고치는 문제예요. ms가 1000보다 크면 log.warning을, 아니면 log.info를 호출해요. 등급을 나눠 두면 로그가 많아져도 느린 요청만 골라 볼 수 있어요. 3강에서 인사말 하나로 시작한 서버를 배포할 수 있게 됐어요. 다음 강의에서는 주문이 100만 건 쌓였을 때 느려지는 조회를 고치고, 이 서버를 인터넷에 올리는 일은 클라우드 과목에서 해요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "150명이 동시에 요청하면 나는 오류", "crowd", "each"), ("Link", CONN, "연결 풀과 세마포어 넣기", "pool", "fixed"),
         ("Star", PUR, "서버가 시작할 때 한 번만 만들기", "shared", "newtests"), ("Search", OR, "요청마다 로그 남기기", "line", "inquiry"),
         ("Database", DB, "데이터베이스 상태 확인하기", "off", "back"), ("Cloud", CLI, "배포 환경에서 달라지는 것", "proxy", "four"),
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽에는 오류 해결 표와 고치기 전후를 비교한 표가 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 고객 150명이 동시에 요청할 때 실패하는 원인을 찾고, 2파트에서는 연결 풀과 세마포어로 고쳐요. 3파트에서는 AsyncClient도 서버가 시작할 때 한 번만 만들고, 여기에 맞춰 테스트를 고쳐요. 4파트에서는 요청마다 로그를 남기고, 5파트에서는 데이터베이스가 꺼졌을 때 503으로 알려 주는 주소를 만들어요. 6파트에서는 프록시, 종료 신호, 서버 프로세스 여러 개처럼 배포 환경에서 달라지는 것을 실험해요. 7파트에는 자주 나는 오류와 배포 전 점검표가 있어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "배포 준비", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
