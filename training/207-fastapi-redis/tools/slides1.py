# Slides of FastAPI 17강, cover to part 4. Run through gen.py, which defines the helpers.

def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


def secs(scene, i):
    """The seconds a timed line printed, in order."""
    return [float(x) for x in re.findall(r"([\d.]+)초", clean(SC[scene][i]["out"]))]


def rows_of(scene, a=0, z=None, kind="out"):
    """[cmd] + output rows of steps a..z of a scene. A redis-cli step gets its prompt."""
    out = []
    for r in SC[scene][a:z]:
        out.append(("rcmd", PROMPT + " " + r["cmd"]) if r.get("redis") else ("cmd", r["cmd"]))
        out += [(kind, l) for l in clean(r["out"]).split("\n") if l.strip()]
    return out


def first_product(line):
    """A product list cut after its first product (the notes say the rest was left out)."""
    return line[:line.index("},") + 2] + " …"


def list_rows(scene, i):
    r = SC[scene][i]
    return [("cmd", r["cmd"]), ("out", first_product(clean(r["out"])))]


def codes(scene, i):
    """A loop's status codes, one row each, colored by the code."""
    return [("ok" if c == "200" else "warn" if c == "429" else "err", c) for c in clean(SC[scene][i]["out"]).split()]


def rng(code, start, end=None):
    """(first, last) line numbers from the line that starts with start to the one that starts with end (or the last line)."""
    a = next(k for k, l in enumerate(code) if l.startswith(start))
    z = len(code) - 1 if end is None else next(k for k, l in enumerate(code) if k >= a and l.startswith(end))
    return a + 1, z + 1


def big(x, y, w, num, unit, text, color, order=None, size=88):
    """One measured number, large, with a line under it."""
    n = p(f"font-size:{size}px;font-weight:900;line-height:1.1;color:{color};white-space:nowrap", f'{num}<span style="font-size:{size * 0.45:.0f}px">{unit}</span>')
    at = rise(order) if order else ""
    return f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;display:flex;flex-direction:column;gap:6px">{n}' + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", text) + '</div>'


def card(x, y, w, h, color, title, text, order=None, tsize=36, size=28):
    """A white card with a colored top edge: a title and a few lines."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-top:8px solid {color};background:#FFFFFF;border-radius:0 0 16px 16px;padding:28px 34px;display:flex;flex-direction:column;gap:14px">'
            + p(f"font-size:{tsize}px;font-weight:900;color:{color};word-break:keep-all;line-height:1.35", title) + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def lane(x, y, w, text, color, sub=None):
    """The head of a column in a sequence drawing."""
    return (f'<div style="position:absolute;left:{x - w // 2}px;top:{y}px;width:{w}px;height:78px;box-sizing:border-box;border-radius:14px;background:{color};display:flex;flex-direction:column;align-items:center;justify-content:center">'
            + p("font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap", text) + (p("font-size:20px;color:#FFFFFF;white-space:nowrap", sub) if sub else "") + '</div>')


def vline(x, y1, y2, color=LINE):
    return f'<div style="position:absolute;left:{x - 2}px;top:{y1}px;width:4px;height:{y2 - y1}px;background:{color}"></div>'


def step_on(x1, x2, y, text, color, order, size=25, dash=False):
    """An arrow between two columns with its text on top."""
    mid = (x1 + x2) / 2
    return arrow(x1, y, x2, y, color, order, 5, 18, dash=dash) + p(f"position:absolute;left:{mid:.0f}px;top:{y - size * 1.75:.0f}px;transform:translateX(-50%);font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, fade(order))


def pill(x, y, text, color, order=None, size=26, fg="#FFFFFF", bg=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:8px 20px;border-radius:12px;background:{bg or color};border:3px solid {color};font-size:{size}px;font-weight:700;color:{fg};white-space:nowrap", text, fade(order) if order else "")


def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 17강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.16;color:#F6F5F1">Redis로<br>캐시와<br>요청 제한</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">자주 읽는 응답은 잠깐 저장해 두고<br>너무 잦은 로그인 시도는 막아요</p>']
for k, (key, val, life, c_) in enumerate((("products", "상품 네 개", "47초", "#8E6FE0"), ("login:haneul", "3", "52초", "#D08A2E"), ("chat:1", "언제 배송돼요?", "바로 전달", "#2F9E5B"))):
    yy = 330 + k * 160
    cov.append(f'<div{rise(k + 2)} style="position:absolute;left:980px;top:{yy}px;width:812px;height:128px;box-sizing:border-box;border-radius:18px;background:#2A3142;border-left:12px solid {c_};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:24px">'
               + p(f"width:290px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:#FFFFFF;white-space:nowrap", key) + p("flex:1;font-size:32px;color:#C9D2E3;white-space:nowrap", val)
               + p("flex:none;font-size:28px;font-weight:700;color:#9FB6D0;white-space:nowrap", life) + '</div>')
W("cover", cov, "상품 목록처럼 자주 읽는 데이터를 Redis라는 저장소에 잠깐 저장해 두고, 데이터베이스에 접속하는 횟수를 줄여요. 로그인은 시도한 횟수를 세어서 1분에 다섯 번까지만 받아요. 서버를 두 개 실행하면 메시지가 전달되지 않는 문의 대화방도 Redis로 연결해요. 화면의 세 줄은 이 강의에서 Redis로 다룰 데이터예요. 상품 목록과 로그인 횟수는 키 하나에 값 하나로 저장하고 만료 시간을 정해요. 대화방 메시지는 저장하지 않고 바로 전달해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the same answer, asked again and again
# =====================================================================================================================
P1 = "1. 캐시가 필요한 이유"
OM = F["s206/products.py"]
c0 = secs("count_db", 0)[0]
o = [sec("every")] + head(P1, "상품 목록을 100번 조회하면 데이터베이스에도 100번 접속해요")
a_, z_ = rng(OM, '@router.get("")', "    return conn.execute(sql, (maxPrice,))")
ed = PYED(96, 196, 1728, OM, a_, z_, 27)
o.append(ed.html())
o.append(ed.boxw(1, 1, "conn=Depends(get_conn, scope=\"function\")", DB))
o.append(ed.under(2, 3, "SELECT", DB))
t1 = T(96, ed.top + ed.h + 28, 900, rows_of("count_db"), 30, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 2, "100번", RED))
o.append(big(1060, t1.top + 8, 360, "100", "번", "상품 목록 요청", CLI, 3))
o.append(big(1440, t1.top + 8, 384, "100", "번", "데이터베이스 접속", RED, 3))
o.append(caption(t1.top + t1.h + 44, "상품 네 개가 담긴 응답은 100번 모두 같았어요", 4, size=36))
W("every", o, f"상품 목록 API는 요청을 받을 때마다 데이터베이스에 새로 접속해서 같은 목록을 읽어요. 실습 파일 count.py는 상품 목록을 정한 횟수만큼 요청하고, 그동안 데이터베이스에 몇 번 접속했는지 PostgreSQL의 통계에서 읽어 와요. 100번 요청하는 데 {c0:.2f}초쯤 걸렸고, 응답이 모두 같은데도 접속은 100번이었어요. 고객이 적을 때는 이대로도 문제가 없어요. 하지만 할인 행사로 고객이 몰리면 접속 수가 먼저 한계에 닿아요. PostgreSQL은 기본 설정에서 동시에 100개까지만 접속을 받아요." + REALN)

o = [sec("same")] + head(P1, "하루에 한두 번 바뀌는 상품 목록을 온종일 조회해요")
x0, x1, yy = 160, 1760, 420
def hx(h): return x0 + (x1 - x0) * (h - 8) / 14
o.append(f'<div style="position:absolute;left:{x0}px;top:{yy}px;width:{x1 - x0}px;height:6px;background:{INK}"></div>')
for h in range(8, 23, 2):
    o.append(p(f"position:absolute;left:{hx(h):.0f}px;top:{yy + 24}px;transform:translateX(-50%);font-size:26px;font-weight:700;color:{SUB}", f"{h}시"))
import random
R_ = random.Random(17)
ticks = sorted(R_.uniform(8.1, 21.9) for _ in range(60)) + [R_.gauss(12.4, .5) for _ in range(50)] + [R_.gauss(18.2, .5) for _ in range(40)]
o.append(f'<div{fade(1)} style="position:absolute;left:0;top:0;width:1920px;height:{yy}px">' + "".join(f'<div style="position:absolute;left:{hx(h):.0f}px;top:{yy - 64}px;width:4px;height:58px;background:{CLI};opacity:.55"></div>' for h in ticks) + '</div>')
o.append(p(f"position:absolute;left:{x0}px;top:{yy - 150}px;font-size:30px;font-weight:700;color:{CLI}", "파란 선: 고객이 상품 목록을 조회한 순간", fade(1)))
for h, t_ in ((8.6, "품절 표시"), (15.0, "가격 변경")):
    o.append(f'<div{fade(2)} style="position:absolute;left:{hx(h) - 5:.0f}px;top:{yy - 90}px;width:10px;height:100px;background:{OR}"></div>')
    o.append(p(f"position:absolute;left:{hx(h):.0f}px;top:{yy + 72}px;transform:translateX({'-12%' if h < 9 else '-50%'});font-size:28px;font-weight:700;color:{OR};white-space:nowrap", t_, fade(2)))
for k, (q, a, c) in enumerate((("모두에게 같은 응답인가요?", "네. 누가 조회해도 상품 목록은 같아요", CLI), ("조금 전 값이어도 되나요?", "네. 1분쯤 늦게 바뀌어도 괜찮아요", OR), ("자주 조회하나요?", "네. 요청이 가장 많은 주소예요", SRV))):
    o.append(card(96 + k * 584, 580, 560, 230, c, q, a, k + 3, 34, 30))
o.append(caption(872, "셋 다 " + b("네", SRV) + "라면 응답을 잠깐 저장해 두고 다시 써요. 이 사본을 " + b("캐시", RDC) + "라고 해요", 6, size=36))
W("same", o, "관리자는 아침에 품절을 표시하고 가끔 가격을 바꾸는 정도인데, 고객은 온종일 상품 목록을 조회해요. 파란 선은 고객이 조회한 순간, 주황 선은 관리자가 상품을 바꾼 순간이에요. 실제로 잰 기록이 아니라 설명하려고 그린 그림이에요. 상품이 바뀌지 않은 동안에는 응답도 같으니, 한 번 읽은 결과를 저장해 두고 다시 쓰면 돼요. 이 사본이 캐시예요. 캐시에 저장하기 전에는 세 가지를 확인해요. 모두에게 같은 응답인지, 조금 전 값이어도 괜찮은지, 자주 조회하는지예요. 상품 목록은 세 가지에 모두 맞아요. 내 주문 목록은 사람마다 달라서 첫 조건에 맞지 않아요. 저장하면 안 되는 데이터는 6파트에서 다시 정리해요.")

o = [sec("where")] + head(P1, "파이썬 변수에 저장하면 서버마다 응답이 달라져요")
VM = F["v/products_var"]
a_, z_ = rng(VM, 'saved = {}', '        return saved["products"]')
ed = PYED(96, 184, 1728, VM, a_, z_, 24)
o.append(ed.html())
o.append(ed.boxw(1, 0, "saved = {}", OR))
o.append(tag(ed.end(0) + 40, ed.cy(0), "상품 목록을 저장하는 변수", lt(OR), 1, 27))
r_ = [("cmd", SC["var"][0]["cmd"]), ("out", clean(SC["var"][0]["out"]))] + list_rows("var", 1) + list_rows("var", 2)
t1 = T(96, ed.top + ed.h + 16, 1728, r_, 22, "다른 터미널 · 8000번과 8001번에서 서버를 하나씩 실행 중", fade(2), min_fs=22)
o.append(t1.html())
o.append(t1.box(2, t1.find('"price":4900', 1), '"price":4900', SRV))
o.append(t1.box(2, t1.find('"price":4500'), '"price":4500', RED))
yy = t1.top + t1.h + 20
o.append(note_box(96, yy, 830, b("8001번은 옛 가격이에요. ", RED) + "변수는 서버마다 따로 있어서 8000번에서 비워도 8001번에는 남아요", RED, 3, 29))
o.append(note_box(990, yy, 834, b("서버를 다시 켜면 사라져요. ", OR) + "만료 시간도 직접 계산해야 해서 서버 밖에 저장해요", OR, 3, 29))
W("where", o, "가장 간단한 방법은 파이썬 변수에 저장하는 거예요. 서버가 하나뿐이면 이 방법도 괜찮지만, 하나 더 실행하면 문제가 생겨요. 8000번 서버에서 가격을 4,900원으로 바꾸고 변수도 비웠는데, 8001번 서버는 자기 변수에 저장한 4,500원을 계속 응답해요. 두 서버는 서로 다른 프로세스라서 변수를 함께 쓰지 못해요. 고객이 늘면 서버를 여러 개 실행하게 되니, 모든 서버가 함께 읽는 곳에 저장해야 해요. Redis는 이 용도로 많이 쓰는 저장소예요. 화면의 목록은 첫 상품만 남기고 줄였어요.")

# =====================================================================================================================
# Part 2: Redis by hand
# =====================================================================================================================
P2 = "2. Redis 명령어 익히기"
o = [sec("run")] + head(P2, "Redis는 키와 값을 메모리에 저장하는 서버예요")
rr = SC["run"]
t1 = T(96, 196, 1728, [("cmd", rr[0]["cmd"]), ("out", rr[0]["out"]), ("cmd", rr[1]["cmd"]), ("ok", rr[1]["out"])], 30, "터미널")
o.append(t1.html())
o.append(t1.under(1, 0, "-p 6379:6379", OR))
o.append(t1.under(1, 0, "redis:8", RDC))
o.append(t1.box(2, 3, "PONG", SRV))
o.append(tag(t1.xs(3, "PONG") + 40, t1.y(3), "실행 중이면 PONG이 와요", lt(SRV), 2, 28))
yy = t1.top + t1.h + 44
for x_, nm, c_, rows_, sub in ((96, "PostgreSQL", DB, ["테이블과 행, SQL", "디스크에 저장해요", "원본 데이터"], "my-pg · 5432번"), (990, "Redis", RDC, ["키 하나에 값 하나", "메모리에 저장해서 응답이 빨라요", "사라져도 되는 사본"], "my-redis · 6379번")):
    o.append(f'<div{rise(3)} style="position:absolute;left:{x_}px;top:{yy}px;width:834px;height:330px;box-sizing:border-box;border:4px solid {c_};border-radius:20px;background:#FFFFFF;padding:28px 40px;display:flex;flex-direction:column;gap:12px">'
             + f'<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between">' + p(f"font-size:40px;font-weight:900;color:{c_}", nm) + p(f"font-size:26px;font-weight:700;color:{SUB}", sub) + '</div>'
             + "".join(p(f"font-size:32px;line-height:1.55;color:{INK}", t) for t in rows_) + '</div>')
o.append(caption(yy + 366, "원본은 데이터베이스에 두고, Redis에는 " + b("사라져도 다시 만들 수 있는 값", RDC) + "만 저장해요", 4, size=33))
W("run", o, "Redis는 키와 값을 메모리에 저장하는 서버예요. 컴퓨터에 설치하지 않고 8강의 PostgreSQL처럼 컨테이너로 실행해요. 6379는 Redis의 기본 포트예요. 처음 실행하면 이미지를 내려받는 줄이 더 나오고, 긴 글자는 컨테이너 번호라 사람마다 달라요. ping을 보내 PONG이 오면 실행 중인 거예요. PostgreSQL은 데이터를 테이블로 정리해 디스크에 저장하고, Redis는 메모리에 저장해서 빨리 응답해요. 원본은 계속 데이터베이스에 두고 Redis에는 사라져도 다시 만들 수 있는 값만 저장해요. 이 명령으로 만든 Redis에는 비밀번호가 없어요. 회사나 학교 와이파이처럼 여러 사람이 쓰는 네트워크라면 6379 앞에 127.0.0.1:을 붙여서 내 컴퓨터에서만 접속하게 하세요. 종료할 때는 docker stop my-redis, 다시 실행할 때는 docker start my-redis를 입력해요.")

hh = rows_of("hello")
o = [sec("hello")] + head(P2, "set, get, del로 값을 저장하고 읽고 지우기")
t1 = T(96, 196, 960, [("cmd", "docker exec -it my-redis redis-cli")] + hh, 28, "다른 터미널 · redis-cli")
o.append(t1.html())
o.append(t1.under(1, 1, "note", OR)); o.append(t1.under(1, 1, "4500", SRV))
o.append(t1.box(2, t1.find('"4900"'), '"4900"', SRV))
o.append(t1.box(3, t1.find("(nil)"), "(nil)", RED))
o.append(note_box(1120, t1.y(1) - 30, 704, b("키", OR) + "와 " + b("값", SRV) + "을 저장해요<br>키는 " + m("note", OR) + ", 값은 " + m("4500", SRV) + "이에요", OR, 1, 31))
o.append(note_box(1120, t1.y(5) - 24, 704, b("같은 키에 다시 저장하면 덮어써요") + "<br>앞에 저장한 값은 남지 않아요", SRV, 2, 31))
o.append(note_box(1120, t1.y(9) - 10, 704, m("(nil)", RED) + "은 " + b("값이 없다", RED) + "는 뜻이에요<br>파이썬에서는 None을 받아요", RED, 3, 31))
o.append(caption(t1.top + t1.h + 40, "끝낼 때는 exit를 입력해요", 4, SUB, 30))
W("hello", o, "redis-cli는 Redis에 명령을 직접 보내는 프로그램이에요. 컨테이너 안에 들어 있어서 docker exec으로 실행해요. 줄 앞에 127.0.0.1:6379>가 보이면 redis-cli가 명령을 기다리는 상태예요. set 뒤에 키와 값을 적어 저장하고, get 뒤에 키를 적어 읽어요. 키와 값을 짝지어 저장하는 방식은 파이썬 딕셔너리와 비슷해요. 숫자를 저장해도 결과에는 따옴표가 붙어요. Redis는 값을 문자열로 반환하기 때문이에요. del의 (integer) 1은 키 하나를 지웠다는 뜻이고, 없는 키를 읽으면 (nil)이 나와요. redis-cli에서 한글 값을 읽으면 \\xec 같은 글자로 보이는데, 값은 그대로 있고 화면에 표시하는 방식만 달라요.")

o = [sec("life")] + head(P2, "ex로 만료 시간을 정하면 Redis가 값을 지워요")
t1 = T(96, 196, 860, rows_of("life"), 30, "다른 터미널 · redis-cli")
o.append(t1.html())
o.append(t1.box(1, 0, "ex 5", OR))
o.append(t1.box(3, t1.find("(nil)"), "(nil)", RED))
o.append(note_box(1020, t1.y(0) - 26, 804, m("ex 5", OR) + "는 " + b("5초 뒤에 삭제", OR) + "하라는 뜻이에요", OR, 1, 30))
o.append(note_box(1020, t1.y(2) + 10, 804, m("ttl", RDC) + "은 남은 시간을 초 단위로 보여 줘요", RDC, 2, 30))
o.append(note_box(1020, t1.y(6) - 10, 804, "del을 하지 않아도 5초 뒤에 사라졌어요", RED, 3, 30))
yy = 740
o.append(p(f"position:absolute;left:96px;top:{yy - 60}px;font-size:29px;font-weight:700;color:{INK}", "note 키가 남아 있는 시간", fade(2)))
for k in range(5):
    o.append(f'<div{fade(2)}{DELAY(k * 260)} style="position:absolute;left:{96 + k * 250}px;top:{yy}px;width:238px;height:84px;border-radius:12px;background:{RDC};opacity:{1 - k * 0.16:.2f};display:flex;align-items:center;justify-content:center">' + p("font-size:30px;font-weight:700;color:#FFFFFF", f"{5 - k}초 남음") + '</div>')
o.append(f'<div{fade(3)} style="position:absolute;left:{96 + 5 * 250}px;top:{yy}px;width:478px;height:84px;box-sizing:border-box;border-radius:12px;border:4px dashed {RED};display:flex;align-items:center;justify-content:center">' + p(f"font-size:30px;font-weight:700;color:{RED}", "없음 (nil)") + '</div>')
o.append(caption(880, "캐시에는 항상 만료 시간을 정해요. 지우는 코드가 빠져도 " + b("그 시간까지만", OR) + " 옛 값이 남아요", 4, size=36))
W("life", o, "Redis는 키마다 만료 시간을 정할 수 있어서 캐시로 쓰기 좋아요. set 뒤에 ex와 초를 적으면 그 시간이 지난 뒤 Redis가 키를 지워요. ex는 EXPIRE의 앞 두 글자예요. 남은 시간은 ttl로 확인하고, ttl은 time to live의 줄임말이에요. 2초 뒤에 다시 확인하니 숫자가 줄었고, 5초가 지나니 get의 결과가 (nil)이에요. ttl의 결과가 -1이면 만료 시간이 없는 키, -2면 이미 없는 키예요. 가격을 바꾼 뒤 캐시를 지우는 코드가 빠졌을 때 만료 시간이 없으면 누가 지울 때까지 옛 가격이 나와요. 60초로 정해 두면 길어도 60초 뒤에는 새 가격이 나와요. 그래서 캐시에 저장하는 값에는 항상 만료 시간을 정해요.")

o = [sec("incr")] + head(P2, "incr은 읽기, 더하기, 쓰기를 한 번에 처리해요")
t1 = T(96, 190, 800, rows_of("incr"), 26, "다른 터미널 · redis-cli")
o.append(t1.html())
o.append(t1.under(1, 0, "incr visits", RDC))
o.append(note_box(960, t1.y(0) - 26, 864, "없던 키면 " + m("0", RDC) + "에서 시작해서 1을 더하고, 더한 값을 반환해요", RDC, 1, 30))
o.append(note_box(960, t1.y(6) - 26, 864, m("expire", OR) + "는 이미 있는 키에 만료 시간을 정해요", OR, 1, 30))
yy = t1.top + t1.h + 34
for k, (t_, c, rows_, res_) in enumerate((("get과 set으로 나눠 세면", RED, ["서버 1이 3을 읽어요", "서버 2도 3을 읽어요", "둘 다 4를 저장해요"], "두 번 늘렸는데 4예요"), ("incr로 세면", SRV, ["서버 1의 incr로 4가 돼요", "서버 2의 incr로 5가 돼요"], "두 번 늘려서 5예요"))):
    x_ = 96 + k * 884
    o.append(f'<div{rise(k + 2)} style="position:absolute;left:{x_}px;top:{yy}px;width:844px;height:302px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px;padding:18px 36px;display:flex;flex-direction:column;gap:8px">'
             + p(f"font-size:32px;font-weight:900;color:{c}", t_) + "".join(p(f"font-size:28px;line-height:1.45;color:{INK}", r) for r in rows_) + p(f"margin-top:8px;font-size:32px;font-weight:900;color:{c}", res_) + '</div>')
W("incr", o, "횟수를 셀 때는 incr을 써요. 값을 1 늘리고, 늘어난 값을 바로 반환하는 명령이에요. 없던 키면 0에서 시작해요. 파이썬에서 값을 읽고 더해서 다시 저장하면, 서버 두 개가 같은 숫자를 읽고 같은 숫자를 저장해서 한 번이 빠질 수 있어요. 재고를 셀 때도 똑같은 문제가 생겨요. Redis는 명령을 한 번에 하나씩 처리하므로 incr을 두 서버가 함께 보내도 두 번 다 반영돼요. 5파트에서 로그인 시도 횟수를 셀 때 이 명령을 써요. expire의 결과 (integer) 1은 만료 시간을 정했다는 뜻이에요.")

TR = F["v/try_redis"]
o = [sec("py")] + head(P2, "파이썬에서 Redis 명령 호출하기")
t0 = T(96, 190, 860, [("cmd", SC["uv_add"][0]["cmd"])], 28, "터미널 · shop-api")
o.append(t0.html())
ed = PYED(96, t0.top + t0.h + 22, 860, TR, 1, len(TR), 28, fname="try_redis.py")
o.append(ed.html())
o.append(ed.boxw(1, 2, "decode_responses=True", OR))
o.append(ed.under(2, 3, "ex=60", RDC))
t1 = T(96, ed.top + ed.h + 22, 860, rows_of("try_redis"), 28, "터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, "'4500'", RED))
o.append(note_box(1010, ed.top + 10, 814, m("decode_responses=True", OR) + "<br>응답을 문자열로 바꿔요. 빼면 " + m("b'4500'", OR) + " 같은 바이트로 와요", OR, 1, 29))
o.append(note_box(1010, ed.top + 160, 814, b("redis-cli의 명령과 이름이 같아요") + "<br>" + m("set", RDC) + ", " + m("get", RDC) + ", " + m("ttl", RDC) + ", " + m("incr", RDC) + ", " + m("expire", RDC) + ". 삭제만 " + m("delete", RDC) + "예요", RDC, 2, 29))
o.append(note_box(1010, t1.top + 20, 814, b("숫자 4500을 저장해도 문자열로 나와요", RED) + "<br>set에는 문자열과 숫자만 넣을 수 있어서 상품 목록은 먼저 바꿔야 해요", RED, 3, 29))
W("py", o, "파이썬 패키지 이름도 redis예요. uv add redis로 설치하고 try_redis.py를 만들어 실행해 봐요. redis.Redis()에 주소를 적지 않으면 내 컴퓨터의 6379번 포트에 연결해요. 함수 이름은 redis-cli의 명령과 거의 같아요. del은 파이썬 예약어라서 delete를 써요. decode_responses=True는 받은 값을 문자열로 바꾸는 옵션이에요. 이 옵션을 빼면 앞에 b가 붙은 바이트로 받아서, 같은 글자인 문자열과 비교해도 다르다고 나와요. 숫자 4500을 저장했는데 따옴표가 붙은 문자열로 나왔으니, 계산에 쓰려면 int로 바꿔야 해요. repr은 따옴표까지 출력하려고 썼어요.")

TL, TB = F["v/try_list"], F["v/try_list_bad"]
o = [sec("json")] + head(P2, "목록은 JSON 문자열로 바꿔서 저장해요")
i_ = next(k for k, l in enumerate(TB) if l.startswith("products ="))
e1 = PYED(96, 176, 1728, TB, i_ + 1, i_ + 3, 23, fname="try_list.py")
o.append(e1.html())
x_ = e1.cx(2, 'store.set("products", ')
o.append(box(1, x_ - 5, e1.ly(2) + 3, tw("products", e1.fs) + 10, e1.fs * 1.5 - 6, RED, 4, 8))
bad_ = clean(SC["try_list_bad"][0]["out"]).split("\n")
t1 = T(96, e1.top + e1.h + 14, 1728, [("cmd", SC["try_list_bad"][0]["cmd"]), ("dim", f"(위의 {len(bad_) - 1}줄은 줄였어요)"), ("err", bad_[-1])], 23, "터미널 · shop-api", fade(1))
o.append(t1.html())
i_ = next(k for k, l in enumerate(TL) if l.startswith("store.set"))
e2 = PYED(96, t1.top + t1.h + 24, 1728, TL, i_ + 1, i_ + 2, 23, fname="try_list.py", attrs=fade(2))
o.append(e2.html())
o.append(e2.boxw(2, 0, "json.dumps(products)", RDC))
o.append(e2.boxw(2, 1, "json.loads", SRV))
t2 = T(96, e2.top + e2.h + 14, 1728, rows_of("try_list"), 23, "터미널 · shop-api", fade(2))
o.append(t2.html())
yy = t2.top + t2.h + 24
o.append(note_box(96, yy, 830, m("json.dumps", RDC) + ": JSON 문자열로 바꿔요. 저장할 때 써요", RDC, 3, 29))
o.append(note_box(990, yy, 834, m("json.loads", SRV) + ": 파이썬 리스트로 바꿔요. 읽을 때 써요", SRV, 3, 29))
W("json", o, "리스트를 그대로 넣으면 DataError가 나요. 바이트, 문자열, 정수, 소수로 먼저 바꾸라는 오류예요. 그래서 파이썬에 들어 있는 json 모듈을 써서 JSON 문자열로 바꾼 다음 저장해요. dumps는 파이썬 값을 JSON 문자열로 바꾸고, loads는 JSON 문자열을 파이썬 값으로 바꿔요. API가 목록을 JSON으로 바꿔 응답하는 것과 같은 변환이에요. 읽을 때 loads를 빠뜨리면 리스트가 아니라 긴 문자열 하나를 받아요. Redis에는 리스트나 해시 같은 자료형도 있지만 이 강의에서는 문자열만 쓰고, 리스트는 18강에서 써요. 오류 화면의 위쪽은 줄였어요.")

# =====================================================================================================================
# Part 3: keep the list for 60 seconds
# =====================================================================================================================
P3 = "3. 상품 목록 60초 저장하기"
o = [sec("aside")] + head(P3, "Redis를 먼저 조회하고, 없으면 데이터베이스에서 읽어요")
o.append(nbox(96, 430, 240, 150, "고객", CLI, "GET /products", None, fs=36))
o.append(nbox(560, 430, 340, 150, "쇼핑몰 API", SRV, "read_products", None, fs=36))
o.append(cyl(1330, 200, 380, 230, "Redis", RDC, "products, 60초"))
o.append(cyl(1330, 620, 380, 230, "PostgreSQL", DB, "products 테이블"))
o.append(arrow(346, 505, 550, 505, CLI, 1, 6, 20))
o.append(arrow(910, 470, 1320, 310, RDC, 1, 6, 20))
o.append(label(1100, 372, "1. 캐시 조회", RDC, 1, 28, False))
o.append(arrow(910, 550, 1320, 730, DB, 2, 6, 20))
o.append(label(1090, 660, "2. 없으면 SELECT", DB, 2, 28, False))
o.append(arrow(1520, 612, 1520, 440, OR, 3, 6, 20, dash=True))
o.append(label(1520, 526, "3. 60초 저장", OR, 3, 28, False))
o.append(note_box(96, 660, 760, b("캐시가 비어 있으면", DB) + "<br>1, 2, 3을 모두 실행해요", DB, 3, 31))
o.append(note_box(96, 790, 760, b("캐시에 있으면", RDC) + "<br>1에서 끝나고 데이터베이스에 접속하지 않아요", RDC, 4, 31))
o.append(caption(930, "이 방식을 " + b("cache-aside", RDC) + "라고 해요. 캐시를 읽고 채우는 일을 우리 코드가 맡아요", 5, size=33))
W("aside", o, "먼저 Redis를 조회해요. 상품 목록이 있으면 그대로 응답하고 끝나요. 없으면 데이터베이스에서 읽고, 60초 뒤에 만료되도록 Redis에 저장한 다음 응답해요. 그 60초 안에 들어온 요청은 첫 단계에서 끝나요. aside는 옆이라는 뜻이에요. 데이터베이스 옆에 캐시를 두고, 캐시를 읽고 채우는 일을 애플리케이션 코드가 맡는 방식이라 cache-aside라고 불러요. 웹 서비스에서 많이 쓰는 방식이에요. 60초는 우리가 정한 값이에요. 길게 잡으면 데이터베이스 접속이 더 줄고, 짧게 잡으면 옛 값이 빨리 사라져요.")

C1 = F["v/cache1"]
o = [sec("cachepy")] + head(P3, "cache.py에 읽기, 저장, 삭제 함수 모으기")
ed = PYED(96, 170, 1080, C1, 1, len(C1), 22, fname="cache.py", lh=1.4)
o.append(ed.html())
i1, i2, i3, i4 = ed.find("store ="), ed.find("def load"), ed.find("def save"), ed.find("def forget")
o.append(ed.lsp(1, i1, 1, RDC)); o.append(ed.lsp(2, i2, 3, SRV)); o.append(ed.lsp(3, i3, 2, OR)); o.append(ed.lsp(4, i4, 2, RED)); o.append(lspot_off(5))
x_ = 1220
o.append(note_box(x_, ed.ly(i1) - 60, 604, b("연결은 store 하나를 같이 써요", RDC) + "<br>주소는 " + m("settings.redis_url", RDC) + "이에요", RDC, 1, 28))
o.append(note_box(x_, ed.ly(i2) - 14, 604, m("load", SRV) + "<br>없으면 " + m("None", SRV) + ", 있으면 파이썬 값으로 바꿔서 반환해요", SRV, 2, 28))
o.append(note_box(x_, ed.ly(i3) - 6, 604, m("save", OR) + "<br>JSON 문자열로 바꾸고 만료 시간을 정해요", OR, 3, 28))
o.append(note_box(x_, ed.ly(i4) - 6, 604, m("forget", RED) + "<br>키를 지워요. 4파트에서 써요", RED, 4, 28))
ST = F["s207/settings.py"]
k_ = at(ST, "    redis_url")
e2 = PYED(96, ed.top + ed.h + 14, 1080, ST, k_, k_, 23, fname="settings.py", attrs=fade(5))
o.append(e2.html())
o.append(note_box(x_, e2.top + 40, 604, "맨 뒤의 " + m("/0", PUR) + "은 Redis의 0번 데이터베이스예요", PUR, 5, 28))
W("cachepy", o, "Redis를 쓰는 코드는 cache.py에 모으고, products.py에서는 load, save, forget만 호출해요. from_url은 주소 한 줄로 연결을 만드는 함수예요. PostgreSQL의 DSN처럼 settings.py에 기본값을 적고, 다른 Redis를 쓸 때는 .env의 REDIS_URL로 바꿔요. settings.py에 없는 이름이 .env에 있으면 서버가 시작되지 않으니, settings.py를 먼저 고친 다음 .env에 적어요. store는 cache.py를 불러올 때 한 번 만들고 모든 요청이 같이 써요. 실제 연결은 첫 명령을 보낼 때 열고, 연결을 모아 두고 다시 쓰는 일은 redis 패키지가 처리해요. load가 반환하는 None은 캐시에 값이 없다는 뜻이에요. redis-cli로 저장된 문자열을 보면 한글이 \\uc2a4처럼 보여요. json.dumps가 한글을 이렇게 바꾸고 json.loads가 원래 글자로 되돌려요. 이 코드는 Redis가 꺼진 경우를 처리하지 않아요. 6파트에서 고쳐요.")

MK = F["v/products_keep"]
o = [sec("read")] + head(P3, "read_products에서 캐시를 먼저 조회하기")
a_, z_ = rng(MK, '@router.get("")', "    return products")
ed = PYED(96, 190, 1728, MK, a_, z_, 27)
o.append(ed.html())
i1, i2, i3 = ed.find('load("products")'), ed.find("if products is None"), ed.find("save(")
o.append(ed.boxw(1, i1, 'load("products")', RDC))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "1. 캐시 조회", lt(PUR), 1, 27))
o.append(ed.boxw(2, i2, "if products is None", DB))
o.append(tag(ed.end(i2) + 40, ed.cy(i2), "2. 없을 때만 데이터베이스에 접속해요", lt(DB), 2, 27))
o.append(ed.boxw(3, i3, 'save("products", products, 60)', OR))
o.append(tag(ed.end(i3) + 40, ed.cy(i3), "3. 60초 저장", lt(OR), 3, 27))
yy = ed.top + ed.h + 36
o.append(note_box(96, yy, 830, b("maxPrice가 있으면 캐시를 쓰지 않아요") + "<br>5,000원 이하, 4,800원 이하처럼 값마다 응답이 달라서 데이터베이스에서 읽어요", RC, 4, 29))
o.append(note_box(990, yy, 834, b("바뀐 import 두 줄") + "<br>" + m("from cache import load, save", RDC) + "<br>" + m("from db import PRODUCT_COLS, connect, get_conn", DB), RC, 4, 27))
W("read", o, "두 장 앞에서 본 cache-aside의 순서를 코드로 옮겼어요. load로 캐시를 조회하고, None일 때만 데이터베이스에 접속해서 읽은 다음 save로 60초 동안 저장해요. 캐시에 있으면 if 안의 세 줄을 건너뛰고 바로 반환해요. 반환하는 값은 파이썬 리스트라서 FastAPI가 전처럼 Product 모델로 검사해서 응답해요. maxPrice를 적은 요청은 값마다 응답이 달라서 캐시에 저장하지 않았어요. 저장하려면 products:5000처럼 키에 값을 넣어야 하고, 가격이 바뀔 때도 이런 키를 모두 찾아 지워야 해요. 자주 쓰지 않는 요청이라 데이터베이스에서 읽는 편이 간단해요. conn=Depends(get_conn)을 지우고 함수 안에서 connect()를 호출한 이유는 두 장 뒤에서 접속 횟수를 재며 확인해요.")

c1 = secs("count_redis", 0)[0]
n1 = int(re.search(r"접속 (\d+)번", clean(SC["count_redis"][0]["out"])).group(1))
o = [sec("saved")] + head(P3, f"상품 목록 100번 조회에 데이터베이스 접속은 {n1}번이에요")
t1 = T(96, 196, 844, rows_of("count_db"), 30, "캐시를 쓰기 전")
t2 = T(980, 196, 844, rows_of("count_redis"), 30, "캐시를 쓴 뒤", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, 2, "100번", RED)); o.append(t2.box(1, 2, f"{n1}번", SRV))
yy = t1.top + t1.h + 60
def barrow(y, nm, v, mx, c, txt, order):
    w_ = max(8, 1180 * v / mx)
    return (p(f"position:absolute;left:96px;top:{y + 12}px;width:320px;font-size:30px;font-weight:700;color:{INK}", nm)
            + f'<div{WIPE(order)} style="position:absolute;left:420px;top:{y}px;width:{w_:.0f}px;height:64px;border-radius:10px;background:{c}"></div>'
            + p(f"position:absolute;left:{420 + w_ + 20:.0f}px;top:{y + 8}px;font-size:34px;font-weight:900;color:{c};white-space:nowrap", txt, fade(order)))
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:28px;font-weight:700;color:{SUB}", "100번 조회하는 데 걸린 시간"))
o.append(barrow(yy + 50, "캐시 없음", c0, c0, RED, f"{c0:.2f}초", 2))
o.append(barrow(yy + 136, "캐시 사용", c1, c0, SRV, f"{c1:.2f}초", 2))
o.append(note_box(96, yy + 260, 1728, b("접속 횟수가 크게 줄었어요. ", SRV) + "조회가 열 배로 늘어도 데이터베이스에서는 60초에 한 번쯤만 읽어요", SRV, 3, 32))
o.append(caption(yy + 370, "줄어든 접속은 주문 저장처럼 데이터베이스가 꼭 필요한 요청에 써요", 4, size=34))
W("saved", o, f"같은 count.py를 다시 실행하니 접속이 100번에서 {n1}번으로 줄었어요. 첫 요청만 데이터베이스에서 읽었어요. 시간도 {c0:.2f}초에서 {c1:.2f}초로 줄었어요. 상품이 네 개뿐이라 원래도 빨라서, 요청 하나로 보면 100분의 1초쯤 차이예요. 시간보다는 접속이 줄어든 효과가 커요. 이제 조회가 늘어도 데이터베이스 접속은 거의 늘지 않아요. 캐시를 넣기 전에는 count.py처럼 먼저 재 보고, 정말 느리거나 자주 조회하는 곳에만 넣어요. 필요 없는 곳에 넣으면 옛 값이 나올 수 있는 곳만 늘어요. 캐시가 비어 있는 순간에 요청 여러 개가 함께 들어오면 모두 데이터베이스에서 읽을 수 있어서, 실제 서비스에서는 60초에 한 번보다 많을 수 있어요.")

MC = F["v/products_conn"]
cc = secs("count_conn", 0)[0]
o = [sec("conn")] + head(P3, "Depends(get_conn)이 남아 있으면 캐시를 써도 100번 접속해요")
a_, i_ = at(MC, '@router.get("")'), at(MC, '    products = load("products")')
ed = PYED(96, 190, 1728, None, 0, 0, 27, lines=cut(MC, (a_, a_ + 1), "    …", (i_, i_ + 4)))
o.append(ed.html())
o.append(ed.boxw(1, 1, 'conn=Depends(get_conn, scope="function")', RED))
o.append(ed.under(1, ed.find("load("), 'load("products")', RDC))
t1 = T(96, ed.top + ed.h + 26, 844, rows_of("count_conn"), 30, "캐시에 저장했는데도", fade(2))
o.append(t1.html())
o.append(t1.box(2, 2, "100번", RED))
o.append(note_box(1000, t1.top + 16, 824, b("의존성은 함수보다 먼저 실행돼요", RED) + "<br>캐시를 조회하기 전에 데이터베이스에 접속하고, 쓰지 않은 채 닫아요", RED, 2, 31))
o.append(fix(t1.top + t1.h + 34, "캐시에 없을 때만 함수 안에서 " + m("with connect() as conn:", SRV) + "으로 접속해요", 3))
W("conn", o, f"경로 함수의 매개변수에 conn=Depends(get_conn)을 그대로 두면 캐시에서 읽어도 접속은 100번이에요. 시간도 {cc:.2f}초로 캐시를 쓰기 전과 비슷해요. FastAPI는 경로 함수를 호출하기 전에 의존성을 먼저 실행해요. 이번 요청이 캐시에서 끝날지 미리 알 수 없으니 항상 접속부터 해요. 응답은 맞게 나오기 때문에 접속 횟수를 세어 봐야 알 수 있어요. 그래서 이 함수에서만 connect()를 직접 호출해요. with를 쓰면 다 읽은 뒤 연결을 닫아요. 다른 경로 함수는 항상 데이터베이스가 필요하니 Depends를 그대로 둬요.")

# =====================================================================================================================
# Part 4: the old price
# =====================================================================================================================
P4 = "4. 가격을 바꾼 뒤 캐시 지우기"
left_ = re.search(r"\d+", clean(SC["stale_redis"][0]["out"])).group(0)
o = [sec("stale")] + head(P4, "가격을 4,900원으로 바꿔도 상품 목록에는 4,500원이 나와요")
r_ = [("cmd", SC["stale"][0]["cmd"]), ("out", clean(SC["stale"][0]["out"]))] + list_rows("stale", 1)
t1 = T(96, 196, 1728, r_, 26, "다른 터미널 · shop-api", min_fs=26)
o.append(t1.html())
o.append(t1.box(1, t1.find('"price":4900'), '"price":4900', SRV))
o.append(t1.box(2, t1.find('"price":4500'), '"price":4500', RED))
t2 = T(96, t1.top + t1.h + 26, 700, rows_of("stale_redis"), 30, "다른 터미널 · redis-cli", fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, left_, OR))
o.append(note_box(860, t2.top + 14, 964, f"캐시에 저장한 목록은 {left_}초 뒤에 만료돼요.<br>그동안 조회한 고객은 모두 " + b("4,500원", RED) + "을 봐요", OR, 3, 32))
o.append(caption(t2.top + t2.h + 60, "고객은 4,500원을 보고 주문했는데 주문 금액은 4,900원이에요", 4, size=38))
o.append(caption(t2.top + t2.h + 130, "가격을 바꿀 때 캐시도 지우되, 지우는 시점을 잘 골라야 해요", 5, RC, 34))
W("stale", o, f"캐시를 쓰면서 새로 생긴 문제예요. 가격을 바꾸는 요청은 성공했고 데이터베이스에도 4,900원이 저장됐어요. 하지만 상품 목록에는 Redis에 저장해 둔 4,500원이 나와요. ttl을 확인하니 {left_}초가 남았어요. 길어도 60초 뒤에는 새 가격이 나오지만, 가격이 바뀌는 시점을 우리 코드가 알고 있으니 그때 캐시를 지우면 바로 반영돼요. 지울 때는 cache.py의 forget을 호출해요. 다만 호출하는 위치를 잘못 잡으면 옛 가격이 다시 저장돼요. 명령에 쓴 BOSS에는 관리자 토큰이 들어 있어요. 화면의 목록은 첫 상품만 남기고 줄였어요.")

ME, DS = F["v/products_early"], F["v/db_slow"]
o = [sec("early")] + head(P4, "UPDATE 바로 다음에 지우면 옛 가격이 다시 저장돼요")
a_ = at(ME, '@router.put("/{product_id}"')
k_ = at(ME[a_:], "    values =") + a_
ed = PYED(96, 180, 1728, None, 0, 0, 24, lines=cut(ME, (a_, a_ + 1), "    …", (k_, k_ + 2), "    …"))
o.append(ed.html())
i1 = ed.find('forget("products")')
o.append(ed.boxw(1, i1, 'forget("products")', OR))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "UPDATE 다음에 바로 삭제", lt(OR), 1, 27))
a_, z_ = rng(DS, "def get_conn")
e2 = PYED(96, ed.top + ed.h + 14, 900, DS, a_, z_, 23, fname="db.py", attrs=fade(2), lh=1.4)
o.append(e2.html())
o.append(e2.boxw(2, 3, "time.sleep(1)", RED))
o.append(note_box(1050, e2.top + 20, 774, b("커밋을 일부러 1초 늦춰요", RED) + "<br>yield 다음에서 쉬는 만큼 커밋이 늦어져요. 확인한 뒤에는 이 줄을 지워요", RED, 2, 28))
t1 = T(96, e2.top + e2.h + 14, 900, rows_of("race_early_slow"), 25, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 2, "5번", RED))
o.append(note_box(1050, t1.top + 6, 774, m("race.py", CLI) + "는 가격을 바꾸는 동안 상품 목록을 계속 조회하는 파일이에요. " + b("다섯 번 모두 옛 가격", RED) + "이 남았어요", RED, 3, 28))
re_ = FACTS["race_early"]
o.append(caption(t1.top + t1.h + 16, "커밋을 늦추지 않으면 600번에 0번이거나 1번이라 개발 중에는 찾기 어려워요", 4, size=32))
W("early", o, f"UPDATE를 실행하고 바로 다음 줄에서 캐시를 지우는 코드예요. 이 위치에서 지우면 옛 가격이 캐시에 다시 저장돼요. 이유는 다음 장의 그림에서 설명해요. 실습 파일 race.py는 관리자가 가격을 바꾸는 동안 고객 세 명의 조회를 계속 보내고, 바꾼 뒤에 다시 조회해서 옛 가격이 나온 횟수를 세요. 문제가 잘 나타나게 db.py에서 커밋을 1초 늦췄어요. 데이터베이스가 바빠서 커밋이 늦어진 상황과 같아요. 다섯 번 바꿨는데 다섯 번 모두 옛 가격이 남았어요. 늦추는 줄을 빼고 200번씩 세 번 실행하니 옛 가격이 남은 횟수는 {', '.join(map(str, re_))}번이었고, 다른 날에는 600번에 한 번도 나오지 않았어요. 개발할 때는 거의 보이지 않다가 고객이 많은 날에 가끔 생기는 문제라서, 커밋을 늦춰 항상 나타나게 만든 다음 고쳐요. 함수의 가운데 줄은 줄였어요.")

o = [sec("putback")] + head(P4, "커밋 전에 들어온 조회가 옛 가격을 캐시에 저장하는 순서")
XA, XR, XD, XG = 330, 800, 1240, 1650
for x_, nm, c_, sb in ((XA, "관리자의 PUT", SRV, "replace_product"), (XR, "Redis", RDC, "products"), (XD, "PostgreSQL", DB, "products 테이블"), (XG, "고객의 GET", CLI, "read_products")):
    o.append(vline(x_, 270, 850)); o.append(lane(x_, 192, 300, nm, c_, sb))
o.append(step_on(XA, XD, 336, "UPDATE 4,900원. 아직 커밋 전", DB, 1))
o.append(step_on(XA, XR, 410, 'forget("products")', OR, 2))
o.append(step_on(XG, XR, 484, "캐시 조회, 없음", RDC, 3))
o.append(step_on(XG, XD, 558, "상품 목록 SELECT", CLI, 3))
o.append(pill(1445, 616, "커밋 전이라 4,500원이에요", RED, 3, 26))
o.append(step_on(XG, XR, 700, "4,500원을 60초 저장", RED, 4))
o.append(step_on(XA, XD, 780, "커밋(commit). 이제 4,900원", DB, 5))
o.append(pill(XR, 840, "Redis에는 4,500원", RED, 5, 28))
o.append(note_box(96, 906, 1728, "커밋하기 전의 값은 " + b("그 접속에서만", DB) + " 보이고 다른 접속은 옛 값을 읽어요. 그래서 " + b("커밋한 다음에", OR) + " 지워야 해요", OR, 6, 32))
W("putback", o, "위에서 아래로 시간이 흘러요. 관리자의 PUT 요청이 UPDATE를 실행하고 곧바로 캐시를 지웠어요. get_conn은 경로 함수가 끝난 다음에 커밋하기 때문에 이때는 아직 커밋하기 전이에요. 그 사이에 고객이 상품 목록을 조회하면 캐시가 비어 있어서 데이터베이스에서 읽어요. 데이터베이스는 커밋하지 않은 값을 다른 접속에 보여 주지 않으므로 고객의 요청은 4,500원을 읽고, 그 값을 캐시에 60초 동안 저장해요. 그다음에야 관리자의 요청이 커밋해요. 결국 데이터베이스는 4,900원, Redis는 4,500원이 돼요. 8강에서 배운 것처럼 커밋은 with 블록이 끝날 때 실행돼요. 캐시는 그 커밋이 끝난 다음에 지워야 해요.")

CM = PRODUCTS
o = [sec("after")] + head(P4, "의존성이 끝나는 순서를 이용해 커밋 다음에 지우기")
a_, z_ = rng(CM, "def clear_products", "change =")
ed = PYED(96, 180, 1080, CM, a_, z_, 24)
o.append(ed.html())
o.append(ed.boxw(1, 1, "yield", OR))
o.append(tag(ed.end(1) + 40, ed.cy(1), "경로 함수가 끝난 뒤 실행", lt(OR), 1, 25))
o.append(ed.under(1, 2, 'forget("products")', OR))
o.append(ed.under(2, 5, "Depends(clear_products, scope=\"function\")", RED))
k_ = at(CM, '@router.put("/{product_id}"')
e2 = PYED(96, ed.top + ed.h + 12, 1080, CM, k_, k_, 24, attrs=fade(2))
o.append(e2.html())
o.append(note_box(1230, 196, 594, m("yield", OR) + " 다음 줄은 경로 함수가 끝난 뒤에 실행돼요. 8강의 " + m("get_conn", DB) + "과 같아요", OR, 1, 28))
o.append(note_box(1230, 350, 594, b("맨 앞에 적어요", RED) + "<br>" + m("get_admin", SRV) + "보다 먼저 시작해야 커밋보다 나중에 끝나요", RED, 2, 28))
o.append(note_box(1230, 500, 594, "상품을 바꾸는 POST, PUT, DELETE에 모두 " + m("change", RC) + "를 써요", RC, 2, 28))
yy = 640
for k, (t_, c, x_, w_, y_, h_) in enumerate((("clear_products", OR, 96, 1728, yy, 320), ("get_conn", DB, 330, 1130, yy + 60, 210), ("replace_product", SRV, 640, 480, yy + 116, 104))):
    o.append(f'<div{fade(3)}{DELAY(k * 300)} style="position:absolute;left:{x_}px;top:{y_}px;width:{w_}px;height:{h_}px;box-sizing:border-box;border:5px solid {c};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_ + 22}px;top:{y_ + 10}px;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", t_, fade(3)))
o.append(p(f"position:absolute;left:662px;top:{yy + 166}px;font-size:26px;color:{INK}", "UPDATE 4,900원", fade(3)))
o.append(pill(1290, yy + 165, "1. 커밋(commit)", DB, 4, 28))
o.append(pill(1640, yy + 165, "2. 캐시 지우기", OR, 5, 28))
o.append(arrow(1428, yy + 165, 1512, yy + 165, INK, 5, 5, 18))
W("after", o, "커밋보다 늦게 실행되는 위치에서 캐시를 지워야 해요. yield가 있는 의존성은 경로 함수가 끝난 뒤에 yield 다음 줄을 실행하고, 의존성이 여러 개면 나중에 시작한 것부터 끝나요. 그림에서는 바깥 상자일수록 먼저 시작해서 나중에 끝나요. clear_products를 맨 앞에 적으면 가장 먼저 시작하고, get_admin이 쓰는 get_conn은 그다음에 시작해요. 끝날 때는 get_conn이 먼저 커밋하고, 그다음에 clear_products가 캐시를 지워요. 두 의존성의 순서를 바꾸면 캐시를 먼저 지우고 나중에 커밋해서 앞 장의 문제가 다시 생겨요. scope=\"function\"은 응답을 보내기 전에 끝내라는 뜻이에요. 16강의 get_conn에도 같은 옵션을 썼어요. 이 옵션이 없으면 응답을 받은 관리자가 곧바로 상품 목록을 조회했을 때 아직 옛 가격일 수 있어요. POST, PUT, DELETE에 같은 의존성을 적어야 해서 목록을 change라는 변수에 담았어요.")

od = FACTS["order"]
o = [sec("zero")] + head(P4, "커밋한 다음에 지우자 옛 가격이 남은 횟수가 0번이 됐어요")
rows_ = [[m("change = [clear_products, get_admin]", SRV), ", ".join(od["right"][2:]).replace("저장", "커밋").replace("지움", "삭제"), f"{FACTS['race_end_slow'][0]}번 / 5번"],
         [m("change = [get_admin, clear_products]", RED), ", ".join(od["swapped"][2:]).replace("저장", "커밋").replace("지움", "삭제"), f"{FACTS['race_swapped'][0]}번 / 5번"],
         [m('UPDATE 아래에 forget("products")', RED), "삭제, 커밋", f"{FACTS['race_early_slow'][0]}번 / 5번"]]
o.append(table(96, 190, 1728, [("지우는 위치", 760), ("끝나는 순서", 640), ("옛 가격이 남은 횟수", 328)], rows_, 29, 92, attrs=STAGGER(1, 200), colors={(0, 2): SRV, (1, 2): RED, (2, 2): RED}))
t1 = T(96, 590, 860, rows_of("race_end_slow"), 28, "고친 코드도 커밋을 1초 늦춘 채로 실행", fade(2))
o.append(t1.html())
o.append(t1.box(2, 2, "0번", SRV))
o.append(note_box(1010, 596, 814, b("옛 가격이 남을 가능성은 아직 있어요", OR) + "<br>커밋 직전에 4,500원을 읽은 요청이 삭제한 뒤에 저장하는 경우예요. 그때도 60초 뒤에는 만료돼요", OR, 3, 29))
o.append(caption(850, b("커밋한 뒤 삭제", SRV) + "로 바로 반영하고, 그래도 남은 옛 값은 " + b("60초 뒤에 만료", OR) + "돼요", 4, size=38))
W("zero", o, "캐시를 지우는 위치 세 곳을 같은 방법으로 비교했어요. 모두 db.py에서 커밋을 1초 늦춘 결과예요. 커밋한 다음에 지운 코드만 0번이에요. 둘째 줄은 의존성 두 개의 순서만 바꿨는데도 다섯 번 모두 옛 가격이 남았어요. 끝나는 순서는 두 의존성에 print를 넣어 확인했어요. 고친 코드에서도 옛 가격이 남을 수는 있어요. 고객의 요청이 4,500원을 읽은 뒤 잠깐 늦어지고, 그 사이에 커밋과 삭제가 끝나고, 그다음에 4,500원을 캐시에 저장하는 경우예요. 실험에서는 나오지 않았지만 생길 수 있는 일이라 60초 만료 시간을 그대로 둬요. 1초라도 틀리면 안 되는 값은 캐시에 저장하지 않아요. 주문 금액을 계산할 때의 가격은 지금처럼 데이터베이스에서 읽어요.")
