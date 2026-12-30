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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">자주 묻는 답은 잠깐 적어 두고<br>너무 잦은 시도는 세어서 막아요</p>']
for k, (key, val, life, c_) in enumerate((("products", "상품 네 개", "47초", "#8E6FE0"), ("login:haneul", "3", "52초", "#D08A2E"), ("chat:1", "지금 가도 돼요?", "바로 전달", "#2F9E5B"))):
    yy = 330 + k * 160
    cov.append(f'<div{rise(k + 2)} style="position:absolute;left:980px;top:{yy}px;width:812px;height:128px;box-sizing:border-box;border-radius:18px;background:#2A3142;border-left:12px solid {c_};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:24px">'
               + p(f"width:290px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:#FFFFFF;white-space:nowrap", key) + p("flex:1;font-size:32px;color:#C9D2E3;white-space:nowrap", val)
               + p("flex:none;font-size:28px;font-weight:700;color:#9FB6D0;white-space:nowrap", life) + '</div>')
W("cover", cov, "오늘은 데이터베이스 옆에 Redis라는 작은 저장소를 하나 더 둬요. 상품 목록처럼 자주 묻는 답은 60초만 적어 두고, 로그인 시도는 세어서 너무 잦으면 막아요. 서버를 두 개 켜면 갈라지는 문의 대화방도 Redis로 다시 이어요. 화면의 세 줄은 오늘 Redis에 넣을 것들이에요. 이름 하나에 값 하나이고, 값마다 수명이 있어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the same answer, asked again and again
# =====================================================================================================================
P1 = "1. 같은 답을 매번 물어봐요"
OM = F["s206/products.py"]
c0 = secs("count_db", 0)[0]
o = [sec("every")] + head(P1, "상품 목록을 100번 열면 데이터베이스에도 100번 접속해요")
a_, z_ = rng(OM, '@router.get("")', "    return conn.execute(sql, (maxPrice,))")
ed = PYED(96, 196, 1728, OM, a_, z_, 27)
o.append(ed.html())
o.append(ed.boxw(1, 1, "conn=Depends(get_conn, scope=\"function\")", DB))
o.append(ed.under(2, 3, "SELECT", DB))
t1 = T(96, ed.top + ed.h + 28, 900, rows_of("count_db"), 30, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 2, "100번", RED))
o.append(big(1060, t1.top + 8, 360, "100", "번", "고객이 연 상품 목록", CLI, 3))
o.append(big(1440, t1.top + 8, 384, "100", "번", "데이터베이스 접속", RED, 3))
o.append(caption(t1.top + t1.h + 44, "네 줄짜리 상품 목록은 100번 모두 같았어요", 4, size=36))
W("every", o, f"지금의 상품 주소는 부를 때마다 데이터베이스에 새로 접속해서 같은 목록을 읽어요. count.py는 나눠 드리는 파일이에요. 상품 목록을 정한 횟수만큼 열고, 그동안 데이터베이스에 몇 번 접속했는지 PostgreSQL의 통계에서 읽어요. 100번 여는 데 {c0:.2f}초쯤 걸렸고 접속도 100번이에요. 쇼핑몰 하나라면 이 정도로도 괜찮아요. 그런데 점심시간에 고객이 몰리면 접속이 먼저 바닥나요. PostgreSQL은 기본으로 100명까지만 동시에 받아요. 같은 답을 매번 새로 물을 필요가 있는지 다음 장에서 따져 봐요." + REALN + TIMEN)

o = [sec("same")] + head(P1, "상품은 하루에 한두 번 바뀌는데 하루 종일 물어요")
x0, x1, yy = 160, 1760, 420
def hx(h): return x0 + (x1 - x0) * (h - 8) / 14
o.append(f'<div style="position:absolute;left:{x0}px;top:{yy}px;width:{x1 - x0}px;height:6px;background:{INK}"></div>')
for h in range(8, 23, 2):
    o.append(p(f"position:absolute;left:{hx(h):.0f}px;top:{yy + 24}px;transform:translateX(-50%);font-size:26px;font-weight:700;color:{SUB}", f"{h}시"))
import random
R_ = random.Random(17)
ticks = sorted(R_.uniform(8.1, 21.9) for _ in range(60)) + [R_.gauss(12.4, .5) for _ in range(50)] + [R_.gauss(18.2, .5) for _ in range(40)]
o.append(f'<div{fade(1)} style="position:absolute;left:0;top:0;width:1920px;height:{yy}px">' + "".join(f'<div style="position:absolute;left:{hx(h):.0f}px;top:{yy - 64}px;width:4px;height:58px;background:{CLI};opacity:.55"></div>' for h in ticks) + '</div>')
o.append(p(f"position:absolute;left:{x0}px;top:{yy - 150}px;font-size:30px;font-weight:700;color:{CLI}", "파란 선: 고객이 상품 목록을 연 순간", fade(1)))
for h, t_ in ((8.6, "오늘의 품절 표시"), (15.0, "가격 바꾸기")):
    o.append(f'<div{fade(2)} style="position:absolute;left:{hx(h) - 5:.0f}px;top:{yy - 90}px;width:10px;height:100px;background:{OR}"></div>')
    o.append(p(f"position:absolute;left:{hx(h):.0f}px;top:{yy + 72}px;transform:translateX({'-12%' if h < 9 else '-50%'});font-size:28px;font-weight:700;color:{OR};white-space:nowrap", t_, fade(2)))
for k, (q, a, c) in enumerate((("모두에게 같은 답인가요?", "네. 누가 열어도 상품 목록은 같아요", CLI), ("잠깐 옛 답이어도 되나요?", "네. 1분쯤 늦게 바뀌어도 괜찮아요", OR), ("자주 묻나요?", "네. 가장 많이 여는 주소예요", SRV))):
    o.append(card(96 + k * 584, 580, 560, 230, c, q, a, k + 3, 34, 30))
o.append(caption(872, "셋 다 " + b("네", SRV) + "라면 답을 잠깐 적어 두고 다시 써요. 이것을 " + b("캐시", RDC) + "라고 불러요", 6, size=36))
W("same", o, "상품은 아침에 품절을 표시하고 가끔 가격을 바꾸는 정도인데, 고객은 하루 종일 상품 목록을 열어요. 파란 선이 고객, 주황 선이 관리자가 바꾼 순간이에요. 설명용 그림이에요. 바뀌지 않은 동안에는 매번 같은 답이 나와요. 이럴 때 답을 한 번 적어 두고 다시 쓰는 것을 캐시라고 해요. 아무거나 적어 두면 안 돼요. 세 가지를 물어요. 모두에게 같은 답인지, 잠깐 옛 답이어도 되는지, 자주 묻는지예요. 상품 목록은 셋 다 네예요. 내 주문 목록은 첫 질문에서 아니요라 적어 두지 않아요. 6파트에서 다시 봐요.")

o = [sec("where")] + head(P1, "파이썬 변수에 적어 두면 서버마다 답이 달라져요")
VM = F["v/products_var"]
a_, z_ = rng(VM, 'saved = {}', '        return saved["products"]')
ed = PYED(96, 184, 1728, VM, a_, z_, 24)
o.append(ed.html())
o.append(ed.boxw(1, 0, "saved = {}", OR))
o.append(tag(ed.end(0) + 40, ed.cy(0), "이 변수에 적어 두면 될까요?", lt(OR), 1, 27))
r_ = [("cmd", SC["var"][0]["cmd"]), ("out", clean(SC["var"][0]["out"]))] + list_rows("var", 1) + list_rows("var", 2)
t1 = T(96, ed.top + ed.h + 16, 1728, r_, 22, "다른 터미널 · 서버를 8000번과 8001번에 하나씩 켰어요", fade(2), min_fs=22)
o.append(t1.html())
o.append(t1.box(2, t1.find('"price":4900', 1), '"price":4900', SRV))
o.append(t1.box(2, t1.find('"price":4500'), '"price":4500', RED))
yy = t1.top + t1.h + 20
o.append(note_box(96, yy, 830, b("8001번은 옛 가격이에요. ", RED) + "변수는 서버마다 따로 있어서, 8000번이 지워도 8001번은 몰라요", RED, 3, 29))
o.append(note_box(990, yy, 834, b("서버를 다시 켜면 비어요. ", OR) + "언제까지 쓸지도 직접 세어야 해요. 그래서 서버 밖에 둬요", OR, 3, 29))
W("where", o, "가장 먼저 떠오르는 방법은 파이썬 변수에 담아 두는 거예요. 서버가 하나뿐이면 이렇게도 돼요. 그런데 서버를 하나 더 켜 보면 문제가 보여요. 8000번에서 가격을 4,900원으로 바꾸고 변수도 비웠는데, 8001번은 자기 변수에 담아 둔 4,500원을 계속 보여 줘요. 두 서버는 서로 다른 프로그램이라 변수를 나눠 쓰지 못해요. 고객이 많아져서 서버를 늘리는 일은 흔해요. 그래서 모든 서버가 함께 보는 곳에 적어 둬요. 그 자리에 많이 쓰는 것이 Redis예요. 목록은 첫 상품만 남기고 줄였어요." + REALN)

# =====================================================================================================================
# Part 2: Redis by hand
# =====================================================================================================================
P2 = "2. Redis와 인사하기"
o = [sec("run")] + head(P2, "Redis는 이름표를 붙여 값을 적어 두는 메모장이에요")
rr = SC["run"]
t1 = T(96, 196, 1728, [("cmd", rr[0]["cmd"]), ("out", rr[0]["out"]), ("cmd", rr[1]["cmd"]), ("ok", rr[1]["out"])], 30, "터미널")
o.append(t1.html())
o.append(t1.under(1, 0, "-p 6379:6379", OR))
o.append(t1.under(1, 0, "redis:8", RDC))
o.append(t1.box(2, 3, "PONG", SRV))
o.append(tag(t1.xs(3, "PONG") + 40, t1.y(3), "켜져 있으면 PONG이라고 답해요", lt(SRV), 2, 28))
yy = t1.top + t1.h + 44
for x_, nm, c_, rows_, sub in ((96, "PostgreSQL", DB, ["표와 줄, SQL", "디스크에 남아요", "여기가 진짜 값"], "my-pg · 5432번"), (990, "Redis", RDC, ["이름 하나에 값 하나", "메모리에 두고 금방 답해요", "사라져도 되는 사본"], "my-redis · 6379번")):
    o.append(f'<div{rise(3)} style="position:absolute;left:{x_}px;top:{yy}px;width:834px;height:330px;box-sizing:border-box;border:4px solid {c_};border-radius:20px;background:#FFFFFF;padding:28px 40px;display:flex;flex-direction:column;gap:12px">'
             + f'<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between">' + p(f"font-size:40px;font-weight:900;color:{c_}", nm) + p(f"font-size:26px;font-weight:700;color:{SUB}", sub) + '</div>'
             + "".join(p(f"font-size:32px;line-height:1.55;color:{INK}", t) for t in rows_) + '</div>')
o.append(caption(yy + 366, "데이터베이스를 대신하지 않아요. 옆에 하나 더 두고 " + b("잃어버려도 되는 것", RDC) + "만 적어요", 4, size=33))
W("run", o, "Redis는 이름표를 붙여 값을 적어 두는 저장소예요. 설치하지 않고 8강의 PostgreSQL처럼 컨테이너로 켜요. 6379는 Redis가 기본으로 쓰는 포트예요. 처음에는 이미지를 내려받는 줄이 더 나와요. 긴 글자는 컨테이너 번호라 사람마다 달라요. ping을 보내 PONG이 오면 켜진 거예요. PostgreSQL은 표에 담아 디스크에 남기고, Redis는 메모리에 두고 금방 답해요. 진짜 값은 여전히 데이터베이스에 있어요. Redis에는 사라져도 다시 만들 수 있는 것만 적어요. 이 명령에는 비밀번호가 없어요. 쇼핑몰 와이파이처럼 남과 함께 쓰는 곳이라면 6379 앞에 127.0.0.1:을 붙여서 내 컴퓨터에서만 들어오게 켜요. 끌 때는 docker stop my-redis, 다시 켤 때는 docker start my-redis예요." + REALN)

hh = rows_of("hello")
o = [sec("hello")] + head(P2, "set으로 적고 get으로 읽고 del로 지워요")
t1 = T(96, 196, 960, [("cmd", "docker exec -it my-redis redis-cli")] + hh, 28, "다른 터미널 · redis-cli")
o.append(t1.html())
o.append(t1.under(1, 1, "note", OR)); o.append(t1.under(1, 1, "4500", SRV))
o.append(t1.box(2, t1.find('"4900"'), '"4900"', SRV))
o.append(t1.box(3, t1.find("(nil)"), "(nil)", RED))
o.append(note_box(1120, t1.y(1) - 30, 704, b("이름(키)", OR) + "과 " + b("값", SRV) + "을 적어요<br>" + m("note", OR) + "라는 이름표에 " + m("4500", SRV) + "을 붙였어요", OR, 1, 31))
o.append(note_box(1120, t1.y(5) - 24, 704, b("같은 이름에 다시 적으면 덮어써요") + "<br>먼저 있던 값은 남지 않아요", SRV, 2, 31))
o.append(note_box(1120, t1.y(9) - 10, 704, m("(nil)", RED) + "은 " + b("없다", RED) + "는 뜻이에요<br>파이썬에서는 None으로 받아요", RED, 3, 31))
o.append(caption(t1.top + t1.h + 40, "나갈 때는 exit를 쳐요", 4, SUB, 30))
W("hello", o, "redis-cli는 Redis에 직접 말을 거는 프로그램이에요. 컨테이너 안에 들어 있어서 docker exec으로 불러요. 앞에 127.0.0.1:6379>가 보이면 그 안이에요. set 이름 값으로 적고 get 이름으로 읽어요. 파이썬의 딕셔너리와 비슷해요. 이름을 키라고도 불러요. 숫자를 적어도 따옴표가 붙어 나와요. Redis는 값을 글자로 돌려줘요. del의 (integer) 1은 한 개를 지웠다는 뜻이고, 없는 이름을 읽으면 (nil)이에요. SQL도 표도 없어요. 여기에 한글을 적으면 \\xec 같은 글자로 보여요. 고장이 아니라 redis-cli가 그렇게 보여 주는 거예요." + REALN)

o = [sec("life")] + head(P2, "ex로 수명을 정하면 때가 됐을 때 스스로 지워져요")
t1 = T(96, 196, 860, rows_of("life"), 30, "다른 터미널 · redis-cli")
o.append(t1.html())
o.append(t1.box(1, 0, "ex 5", OR))
o.append(t1.box(3, t1.find("(nil)"), "(nil)", RED))
o.append(note_box(1020, t1.y(0) - 26, 804, m("ex 5", OR) + "는 " + b("5초 뒤에 지워 주세요", OR) + "예요", OR, 1, 30))
o.append(note_box(1020, t1.y(2) + 10, 804, m("ttl", RDC) + "은 남은 수명을 초로 알려 줘요", RDC, 2, 30))
o.append(note_box(1020, t1.y(6) - 10, 804, "아무도 지우지 않았는데 사라졌어요", RED, 3, 30))
yy = 740
o.append(p(f"position:absolute;left:96px;top:{yy - 60}px;font-size:29px;font-weight:700;color:{INK}", "note의 5초", fade(2)))
for k in range(5):
    o.append(f'<div{fade(2)}{DELAY(k * 260)} style="position:absolute;left:{96 + k * 250}px;top:{yy}px;width:238px;height:84px;border-radius:12px;background:{RDC};opacity:{1 - k * 0.16:.2f};display:flex;align-items:center;justify-content:center">' + p("font-size:30px;font-weight:700;color:#FFFFFF", f"{5 - k}초 남음") + '</div>')
o.append(f'<div{fade(3)} style="position:absolute;left:{96 + 5 * 250}px;top:{yy}px;width:478px;height:84px;box-sizing:border-box;border-radius:12px;border:4px dashed {RED};display:flex;align-items:center;justify-content:center">' + p(f"font-size:30px;font-weight:700;color:{RED}", "없음 (nil)") + '</div>')
o.append(caption(880, "캐시에는 늘 수명을 정해요. 지우는 것을 깜빡해도 " + b("그 시간만큼만", OR) + " 옛 답이에요", 4, size=36))
W("life", o, "Redis가 캐시에 잘 맞는 까닭은 값마다 수명을 정할 수 있어서예요. set 뒤에 ex와 초를 적으면 그 시간이 지난 뒤 스스로 지워져요. ex는 EXPIRE의 앞 글자예요. ttl로 남은 시간을 봐요. time to live의 줄임말이에요. 2초 뒤에 다시 물으니 숫자가 줄었고, 5초가 지나니 (nil)이에요. ttl이 -1이면 수명이 없는 값, -2면 이미 없는 값이에요. 수명은 안전망이에요. 가격이 바뀌었는데 캐시를 지우는 코드가 빠졌다면, 수명이 없으면 영원히 옛 가격이고 60초면 60초만 옛 가격이에요. 그래서 캐시로 쓰는 값에는 언제나 수명을 정해요." + REALN)

o = [sec("incr")] + head(P2, "incr은 읽고 더해서 적는 일을 한 번에 해요")
t1 = T(96, 190, 800, rows_of("incr"), 26, "다른 터미널 · redis-cli")
o.append(t1.html())
o.append(t1.under(1, 0, "incr visits", RDC))
o.append(note_box(960, t1.y(0) - 26, 864, "없던 이름이면 " + m("0", RDC) + "에서 시작해서 1을 더하고, 더한 값을 알려 줘요", RDC, 1, 30))
o.append(note_box(960, t1.y(6) - 26, 864, m("expire", OR) + "는 이미 있는 값에 수명을 붙여요", OR, 1, 30))
yy = t1.top + t1.h + 34
for k, (t_, c, rows_, res_) in enumerate((("get으로 읽고 set으로 적으면", RED, ["서버 1이 3을 읽어요", "서버 2도 3을 읽어요", "둘 다 4를 적어요"], "두 번 왔는데 4예요"), ("incr 두 번이면", SRV, ["서버 1의 incr이 4로 만들어요", "서버 2의 incr이 5로 만들어요"], "두 번 왔으니 5예요"))):
    x_ = 96 + k * 884
    o.append(f'<div{rise(k + 2)} style="position:absolute;left:{x_}px;top:{yy}px;width:844px;height:302px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px;padding:18px 36px;display:flex;flex-direction:column;gap:8px">'
             + p(f"font-size:32px;font-weight:900;color:{c}", t_) + "".join(p(f"font-size:28px;line-height:1.45;color:{INK}", r) for r in rows_) + p(f"margin-top:8px;font-size:32px;font-weight:900;color:{c}", res_) + '</div>')
W("incr", o, "횟수를 셀 때는 incr을 써요. 값을 1 늘리고, 늘어난 값을 바로 돌려줘요. 없던 이름이면 0에서 시작해요. 읽고 더해서 다시 적는 일을 파이썬에서 나눠 하면, 서버 두 개가 같은 숫자를 읽고 같은 숫자를 적어서 한 번이 사라질 수 있어요. 재고를 셀 때 겪는 문제와 같아요. Redis는 명령을 한 번에 하나씩 처리하니 incr은 섞이지 않아요. 5파트에서 로그인 시도를 셀 때 이걸 써요. expire 뒤의 (integer) 1은 수명을 붙였다는 뜻이에요." + REALN)

TR = F["v/try_redis"]
o = [sec("py")] + head(P2, "파이썬에서도 같은 이름의 함수로 불러요")
t0 = T(96, 190, 860, [("cmd", SC["uv_add"][0]["cmd"])], 28, "터미널 · shop-api")
o.append(t0.html())
ed = PYED(96, t0.top + t0.h + 22, 860, TR, 1, len(TR), 28, fname="try_redis.py")
o.append(ed.html())
o.append(ed.boxw(1, 2, "decode_responses=True", OR))
o.append(ed.under(2, 3, "ex=60", RDC))
t1 = T(96, ed.top + ed.h + 22, 860, rows_of("try_redis"), 28, "터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 1, "'4500'", RED))
o.append(note_box(1010, ed.top + 10, 814, m("decode_responses=True", OR) + "<br>답을 글자로 바꿔 줘요. 빼면 " + m("b'4500'", OR) + "처럼 바이트로 와요", OR, 1, 29))
o.append(note_box(1010, ed.top + 160, 814, b("redis-cli와 이름이 같아요") + "<br>" + m("set", RDC) + ", " + m("get", RDC) + ", " + m("ttl", RDC) + ", " + m("incr", RDC) + ", " + m("expire", RDC) + ". 지우기만 " + m("delete", RDC) + "예요", RDC, 2, 29))
o.append(note_box(1010, t1.top + 20, 814, b("4500을 넣었는데 글자로 나와요", RED) + "<br>Redis는 숫자와 글자만 받고, 줄 때는 글자예요. 그러면 상품 목록은 어떻게 넣을까요?", RED, 3, 29))
W("py", o, "파이썬 패키지 이름도 redis예요. uv add redis로 넣고 try_redis.py를 만들어 돌려 봐요. redis.Redis()는 아무것도 안 적으면 내 컴퓨터의 6379번에 연결해요. redis-cli에서 친 명령과 함수 이름이 거의 같아서 새로 외울 것이 적어요. del은 파이썬이 이미 쓰는 단어라 delete예요. decode_responses=True는 받은 답을 글자로 바꿔 주는 옵션이에요. 이 옵션이 없으면 앞에 b가 붙은 바이트로 와서 비교할 때 틀리기 쉬워요. 숫자 4500을 넣었는데 따옴표가 붙은 글자로 나온 것도 봐 둬요. 계산에 쓰려면 int로 바꿔야 해요. repr은 따옴표까지 보여 주려고 썼어요." + REALN)

TL, TB = F["v/try_list"], F["v/try_list_bad"]
o = [sec("json")] + head(P2, "목록은 JSON 글자로 바꿔서 넣어요")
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
o.append(note_box(96, yy, 830, m("json.dumps", RDC) + ": 파이썬 목록을 글자로 바꿔요. 넣을 때 써요", RDC, 3, 29))
o.append(note_box(990, yy, 834, m("json.loads", SRV) + ": 글자를 다시 목록으로 바꿔요. 읽을 때 써요", SRV, 3, 29))
W("json", o, "상품 목록을 그대로 넣으면 DataError가 나요. 목록은 받을 수 없으니 바이트, 글자, 정수, 소수로 먼저 바꾸라는 말이에요. 그래서 JSON 글자로 바꿔서 넣어요. json은 파이썬에 들어 있는 모듈이고, dumps는 글자로 내보내기, loads는 글자에서 읽어 오기예요. API가 목록을 JSON으로 바꿔 고객에게 보내는 일과 같아요. 읽을 때 loads를 빼먹으면 목록이 아니라 긴 글자 하나를 받게 돼요. Redis에는 목록이나 해시 같은 다른 모양도 있어요. 오늘은 글자 하나로 충분해요. 다른 모양은 18강에서 써요. 오류 화면의 위쪽은 줄였어요." + REALN)

# =====================================================================================================================
# Part 3: keep the list for 60 seconds
# =====================================================================================================================
P3 = "3. 상품을 60초 담아 두기"
o = [sec("aside")] + head(P3, "먼저 Redis를 보고, 없을 때만 데이터베이스에 물어요")
o.append(nbox(96, 430, 240, 150, "고객", CLI, "GET /products", None, fs=36))
o.append(nbox(560, 430, 340, 150, "쇼핑몰 API", SRV, "read_products", None, fs=36))
o.append(cyl(1330, 200, 380, 230, "Redis", RDC, "products, 60초"))
o.append(cyl(1330, 620, 380, 230, "PostgreSQL", DB, "진짜 상품 표"))
o.append(arrow(346, 505, 550, 505, CLI, 1, 6, 20))
o.append(arrow(910, 470, 1320, 310, RDC, 1, 6, 20))
o.append(label(1100, 372, "1. 있어요?", RDC, 1, 28, False))
o.append(arrow(910, 550, 1320, 730, DB, 2, 6, 20))
o.append(label(1090, 660, "2. 없으면 읽기", DB, 2, 28, False))
o.append(arrow(1520, 612, 1520, 440, OR, 3, 6, 20, dash=True))
o.append(label(1520, 526, "3. 60초 담아 두기", OR, 3, 28, False))
o.append(note_box(96, 660, 760, b("첫 고객만 끝까지 가요", DB) + "<br>1, 2, 3을 모두 거쳐요", DB, 3, 31))
o.append(note_box(96, 790, 760, b("다음 고객은 1에서 끝나요", RDC) + "<br>60초 동안은 데이터베이스를 부르지 않아요", RDC, 4, 31))
o.append(caption(930, "이 방식을 " + b("cache-aside", RDC) + "라고 불러요. 우리 코드가 옆에 둔 캐시를 직접 챙겨요", 5, size=33))
W("aside", o, "캐시를 쓰는 순서는 세 걸음이에요. 먼저 Redis에 있는지 봐요. 있으면 그대로 답하고 끝이에요. 없으면 데이터베이스에서 읽고, 고객에게 답하기 전에 Redis에 60초 담아 둬요. 그러면 60초 안에 온 다음 고객은 첫 걸음에서 끝나요. aside는 옆이라는 뜻이에요. 캐시가 알아서 채워지는 게 아니라, 우리 코드가 옆에 둔 캐시를 들여다보고 채워요. 웹에서 많이 쓰는 방식이에요. 60초는 우리가 고른 숫자예요. 길면 데이터베이스가 더 쉬고, 짧으면 옛 답이 빨리 사라져요.")

C1 = F["v/cache1"]
o = [sec("cachepy")] + head(P3, "cache.py에 담기, 읽기, 지우기를 모아 둬요")
ed = PYED(96, 170, 1080, C1, 1, len(C1), 22, fname="cache.py", lh=1.4)
o.append(ed.html())
i1, i2, i3, i4 = ed.find("store ="), ed.find("def load"), ed.find("def save"), ed.find("def forget")
o.append(ed.lsp(1, i1, 1, RDC)); o.append(ed.lsp(2, i2, 3, SRV)); o.append(ed.lsp(3, i3, 2, OR)); o.append(ed.lsp(4, i4, 2, RED)); o.append(lspot_off(5))
x_ = 1220
o.append(note_box(x_, ed.ly(i1) - 60, 604, b("store 하나를 같이 써요", RDC) + "<br>주소는 " + m("settings.redis_url", RDC) + "이에요", RDC, 1, 28))
o.append(note_box(x_, ed.ly(i2) - 14, 604, m("load", SRV) + "<br>없으면 " + m("None", SRV) + ", 있으면 파이썬 값으로 바꿔서 줘요", SRV, 2, 28))
o.append(note_box(x_, ed.ly(i3) - 6, 604, m("save", OR) + "<br>JSON 글자로 바꾸고 수명을 함께 정해요", OR, 3, 28))
o.append(note_box(x_, ed.ly(i4) - 6, 604, m("forget", RED) + "<br>이름표째 지워요. 4파트에서 써요", RED, 4, 28))
ST = F["s207/settings.py"]
k_ = at(ST, "    redis_url")
e2 = PYED(96, ed.top + ed.h + 14, 1080, ST, k_, k_, 23, fname="settings.py", attrs=fade(5))
o.append(e2.html())
o.append(note_box(x_, e2.top + 40, 604, "맨 뒤의 " + m("/0", PUR) + "은 0번 칸이라는 뜻이에요", PUR, 5, 28))
W("cachepy", o, "Redis와 말하는 코드는 cache.py 한 파일에 모아요. 상품 파일은 load, save, forget만 알면 돼요. from_url은 주소 한 줄로 연결하는 함수예요. PostgreSQL의 DSN처럼 settings.py에 기본값을 적고, 다른 곳이면 .env의 REDIS_URL로 바꿔요. 순서가 있어요. settings.py를 먼저 고치고 .env에 적어요. 우리 설정은 모르는 이름이 .env에 있으면 서버가 켜지지 않아요. store는 파일을 읽을 때 한 번 만들고 모두가 같이 써요. 이때는 아직 연결하지 않고 첫 명령에서 연결해요. 연결을 모아 뒀다가 다시 쓰는 일도 redis 패키지가 해 줘요. load에서 None은 캐시에 없다는 뜻이에요. redis-cli로 담긴 글자를 보면 한글이 \\uc544처럼 보여요. json.dumps가 한글을 그렇게 적고, json.loads가 되돌려요. 아직 Redis가 꺼졌을 때는 생각하지 않았어요. 6파트에서 고쳐요.")

MK = F["v/products_keep"]
o = [sec("read")] + head(P3, "read_products가 데이터베이스보다 Redis를 먼저 봐요")
a_, z_ = rng(MK, '@router.get("")', "    return products")
ed = PYED(96, 190, 1728, MK, a_, z_, 27)
o.append(ed.html())
i1, i2, i3 = ed.find('load("products")'), ed.find("if products is None"), ed.find("save(")
o.append(ed.boxw(1, i1, 'load("products")', RDC))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "1. Redis에 있어요?", lt(PUR), 1, 27))
o.append(ed.boxw(2, i2, "if products is None", DB))
o.append(tag(ed.end(i2) + 40, ed.cy(i2), "2. 없을 때만 데이터베이스에 접속해요", lt(DB), 2, 27))
o.append(ed.boxw(3, i3, 'save("products", products, 60)', OR))
o.append(tag(ed.end(i3) + 40, ed.cy(i3), "3. 60초 담아 둬요", lt(OR), 3, 27))
yy = ed.top + ed.h + 36
o.append(note_box(96, yy, 830, b("maxPrice가 있으면 담지 않아요") + "<br>5,000원 이하, 4,800원 이하처럼 답이 갈라져요. 드물게 쓰니 그때그때 물어요", RC, 4, 29))
o.append(note_box(990, yy, 834, b("바뀐 import 두 줄") + "<br>" + m("from cache import load, save", RDC) + "<br>" + m("from db import PRODUCT_COLS, connect, get_conn", DB), RC, 4, 27))
W("read", o, "세 걸음을 그대로 옮긴 코드예요. load로 먼저 보고, None일 때만 데이터베이스에 접속해서 읽고, save로 60초 담아요. 있으면 가운데 네 줄을 건너뛰고 바로 돌려줘요. 돌려주는 값은 파이썬 목록이라 FastAPI가 지금까지처럼 Product 모양으로 확인해서 보내요. maxPrice를 적은 요청은 값마다 답이 달라서 캐시에 담지 않았어요. 담으려면 products:5000처럼 이름에 값을 넣어야 하고, 지울 때도 모두 찾아 지워야 해요. 드물게 쓰는 요청에 그만한 수고를 들이지 않아요. conn=Depends(get_conn)이 사라지고 connect()가 함수 안으로 들어온 것도 보이죠. 까닭은 두 장 뒤에서 재 봐요.")

c1 = secs("count_redis", 0)[0]
n1 = int(re.search(r"접속 (\d+)번", clean(SC["count_redis"][0]["out"])).group(1))
o = [sec("saved")] + head(P3, f"상품 목록 100번에 데이터베이스 접속은 {n1}번이에요")
t1 = T(96, 196, 844, rows_of("count_db"), 30, "고치기 전")
t2 = T(980, 196, 844, rows_of("count_redis"), 30, "Redis에 담은 뒤", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, 2, "100번", RED)); o.append(t2.box(1, 2, f"{n1}번", SRV))
yy = t1.top + t1.h + 60
def barrow(y, nm, v, mx, c, txt, order):
    w_ = max(8, 1180 * v / mx)
    return (p(f"position:absolute;left:96px;top:{y + 12}px;width:320px;font-size:30px;font-weight:700;color:{INK}", nm)
            + f'<div{WIPE(order)} style="position:absolute;left:420px;top:{y}px;width:{w_:.0f}px;height:64px;border-radius:10px;background:{c}"></div>'
            + p(f"position:absolute;left:{420 + w_ + 20:.0f}px;top:{y + 8}px;font-size:34px;font-weight:900;color:{c};white-space:nowrap", txt, fade(order)))
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:28px;font-weight:700;color:{SUB}", "100번 여는 데 걸린 시간"))
o.append(barrow(yy + 50, "매번 묻기", c0, c0, RED, f"{c0:.2f}초", 2))
o.append(barrow(yy + 136, "Redis에 담기", c1, c0, SRV, f"{c1:.2f}초", 2))
o.append(note_box(96, yy + 260, 1728, b("더 중요한 것은 시간보다 횟수예요. ", SRV) + "고객이 열 배로 늘어도 데이터베이스는 60초에 한 번쯤만 상품을 읽어요", SRV, 3, 32))
o.append(caption(yy + 370, "주문처럼 꼭 데이터베이스가 해야 할 일에 접속을 남겨 줘요", 4, size=34))
W("saved", o, f"같은 count.py를 다시 돌리니 접속이 100번에서 {n1}번으로 줄었어요. 첫 고객만 데이터베이스까지 갔어요. 시간도 {c0:.2f}초에서 {c1:.2f}초로 줄었어요. 쇼핑몰 상품은 네 줄이라 원래도 빨라서, 한 고객이 느끼는 차이는 100분의 1초쯤이에요. 그래도 해 볼 만한 까닭은 횟수예요. 고객이 늘어도 데이터베이스가 하는 일은 거의 그대로예요. 캐시를 넣기 전에 정말 느리거나 많이 부르는 곳인지 이렇게 먼저 재 봐요. 안 바쁜 곳에 캐시를 넣으면 옛 답이 나올 자리만 늘어요. 고객이 같은 순간에 몰리면 캐시가 비어 있는 짧은 동안 여러 명이 함께 데이터베이스에 갈 수 있어서 딱 한 번은 아닐 수 있어요." + REALN + TIMEN)

MC = F["v/products_conn"]
cc = secs("count_conn", 0)[0]
o = [sec("conn")] + head(P3, "Depends(get_conn)을 남겨 두면 담아 놓고도 100번 접속해요")
a_, i_ = at(MC, '@router.get("")'), at(MC, '    products = load("products")')
ed = PYED(96, 190, 1728, None, 0, 0, 27, lines=cut(MC, (a_, a_ + 1), "    …", (i_, i_ + 4)))
o.append(ed.html())
o.append(ed.boxw(1, 1, 'conn=Depends(get_conn, scope="function")', RED))
o.append(ed.under(1, ed.find("load("), 'load("products")', RDC))
t1 = T(96, ed.top + ed.h + 26, 844, rows_of("count_conn"), 30, "Redis에 담았는데도", fade(2))
o.append(t1.html())
o.append(t1.box(2, 2, "100번", RED))
o.append(note_box(1000, t1.top + 16, 824, b("의존성은 함수보다 먼저 돌아요", RED) + "<br>Redis를 보기도 전에 데이터베이스 접속을 끝내 놓아요. 쓰지도 않고 닫아요", RED, 2, 31))
o.append(fix(t1.top + t1.h + 34, "없을 때만 " + m("with connect() as conn:", SRV) + "으로 함수 안에서 접속해요", 3))
W("conn", o, f"조용한 실수 하나를 봐요. 함수의 괄호에 conn=Depends(get_conn)을 그대로 두면 캐시에서 답을 찾아도 접속은 100번이에요. 시간도 {cc:.2f}초로 고치기 전과 비슷해요. 의존성은 함수가 시작하기 전에 준비돼요. FastAPI는 이번 요청이 Redis에서 끝날지 미리 알 수 없으니 일단 접속해요. 답은 맞게 나와서 눈으로는 모르고, 세어 봐야 보여요. 그래서 이 함수만 connect()를 직접 불러요. with를 쓰면 다 읽고 나서 닫아 줘요. 다른 함수들은 늘 데이터베이스가 필요하니 Depends 그대로 둬요." + REALN + TIMEN)

# =====================================================================================================================
# Part 4: the old price
# =====================================================================================================================
P4 = "4. 고친 가격이 안 보여요"
left_ = re.search(r"\d+", clean(SC["stale_redis"][0]["out"])).group(0)
o = [sec("stale")] + head(P4, "가격을 4,900원으로 바꿨는데 상품 목록은 4,500원이에요")
r_ = [("cmd", SC["stale"][0]["cmd"]), ("out", clean(SC["stale"][0]["out"]))] + list_rows("stale", 1)
t1 = T(96, 196, 1728, r_, 26, "다른 터미널 · shop-api", min_fs=26)
o.append(t1.html())
o.append(t1.box(1, t1.find('"price":4900'), '"price":4900', SRV))
o.append(t1.box(2, t1.find('"price":4500'), '"price":4500', RED))
t2 = T(96, t1.top + t1.h + 26, 700, rows_of("stale_redis"), 30, "다른 터미널 · redis-cli", fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, left_, OR))
o.append(note_box(860, t2.top + 14, 964, f"담아 둔 목록이 앞으로 {left_}초를 더 살아요.<br>그동안 연 고객은 모두 " + b("4,500원", RED) + "으로 알아요", OR, 3, 32))
o.append(caption(t2.top + t2.h + 60, "고객은 4,500원을 보고 주문했는데 계산대에서는 4,900원이에요", 4, size=38))
o.append(caption(t2.top + t2.h + 130, "가격이 바뀐 순간에 담아 둔 목록을 지워야 해요. 언제 지울까요?", 5, RC, 34))
W("stale", o, f"캐시를 넣으면 새로 생기는 문제예요. 가격을 바꾸는 요청은 잘 됐고 데이터베이스도 4,900원이에요. 그런데 상품 목록은 Redis에 담아 둔 4,500원을 보여 줘요. ttl을 보니 {left_}초가 남았어요. 최대 60초면 저절로 고쳐지지만, 값이 바뀌었다는 걸 우리가 아는 순간이 있으니 그때 지우면 돼요. cache.py의 forget이 그 일을 해요. 문제는 어느 자리에서 지우느냐예요. 가장 자연스러워 보이는 자리에 함정이 있어요. BOSS에는 관리자 토큰이 들어 있어요. 목록은 첫 상품만 남기고 줄였어요." + REALN)

ME, DS = F["v/products_early"], F["v/db_slow"]
o = [sec("early")] + head(P4, "UPDATE 바로 아래에서 지우면 옛 가격이 다시 담겨요")
a_ = at(ME, '@router.put("/{product_id}"')
k_ = at(ME[a_:], "    values =") + a_
ed = PYED(96, 180, 1728, None, 0, 0, 24, lines=cut(ME, (a_, a_ + 1), "    …", (k_, k_ + 2), "    …"))
o.append(ed.html())
i1 = ed.find('forget("products")')
o.append(ed.boxw(1, i1, 'forget("products")', OR))
o.append(tag(ed.end(i1) + 40, ed.cy(i1), "바꿨으니 지워요", lt(OR), 1, 27))
a_, z_ = rng(DS, "def get_conn")
e2 = PYED(96, ed.top + ed.h + 14, 900, DS, a_, z_, 23, fname="db.py", attrs=fade(2), lh=1.4)
o.append(e2.html())
o.append(e2.boxw(2, 3, "time.sleep(1)", RED))
o.append(note_box(1050, e2.top + 20, 774, b("저장이 1초 늦는 날을 흉내 내요", RED) + "<br>yield 아래에서 쉬면 그만큼 저장(commit)이 늦어져요. 확인하고 지울 줄이에요", RED, 2, 28))
t1 = T(96, e2.top + e2.h + 14, 900, rows_of("race_early_slow"), 25, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(t1.box(3, 2, "5번", RED))
o.append(note_box(1050, t1.top + 6, 774, m("race.py", CLI) + "는 관리자가 가격을 바꾸는 동안 고객 셋이 상품 목록을 계속 여는 파일이에요. " + b("다섯 번 모두 옛 가격", RED) + "이 남았어요", RED, 3, 28))
re_ = FACTS["race_early"]
o.append(caption(t1.top + t1.h + 16, f"늦추는 줄을 빼면 600번에 0번이거나 1번이에요. 가끔 나와서 더 찾기 어려워요", 4, size=32))
W("early", o, f"가장 자연스러운 자리는 UPDATE 바로 아래예요. 그런데 이 자리에서 지우면 옛 가격이 다시 담겨요. 까닭은 다음 장에서 그림으로 봐요. race.py는 나눠 드리는 파일이에요. 관리자가 가격을 바꾸는 동안 고객 셋이 상품 목록을 계속 열고, 바꾼 뒤에 다시 열어서 옛 가격인지 세요. 눈에 잘 보이도록 db.py에서 저장을 1초 늦췄어요. 데이터베이스가 바쁜 날을 흉내 낸 거예요. 함수의 가운데 줄은 줄였어요. 다섯 번 바꿨는데 다섯 번 모두 옛 가격이 남았어요. 늦추는 줄을 빼고 200번씩 세 번 돌리니 {', '.join(map(str, re_))}번이었어요. 600번에 한 번도 안 나온 날도 있었어요. 개발할 때는 거의 못 만나다가 고객이 많은 날 한 번 나오고, 다시 해 보면 멀쩡해요. 이런 문제는 늦추어서 크게 만들어 놓고 고쳐요." + REALN)

o = [sec("putback")] + head(P4, "저장이 끝나기 전에 온 고객이 옛 가격을 다시 담아요")
XA, XR, XD, XG = 330, 800, 1240, 1650
for x_, nm, c_, sb in ((XA, "관리자의 PUT", SRV, "replace_product"), (XR, "Redis", RDC, "products"), (XD, "PostgreSQL", DB, "products 표"), (XG, "고객의 GET", CLI, "read_products")):
    o.append(vline(x_, 270, 850)); o.append(lane(x_, 192, 300, nm, c_, sb))
o.append(step_on(XA, XD, 336, "UPDATE 4,900원. 아직 저장 전", DB, 1))
o.append(step_on(XA, XR, 410, 'forget("products")', OR, 2))
o.append(step_on(XG, XR, 484, "있어요? 없어요", RDC, 3))
o.append(step_on(XG, XD, 558, "상품 주세요", CLI, 3))
o.append(pill(1445, 616, "저장 전이라 4,500원이에요", RED, 3, 26))
o.append(step_on(XG, XR, 700, "4,500원을 60초 담기", RED, 4))
o.append(step_on(XA, XD, 780, "저장(commit). 이제 4,900원", DB, 5))
o.append(pill(XR, 840, "Redis에는 4,500원", RED, 5, 28))
o.append(note_box(96, 906, 1728, "저장되기 전의 값은 " + b("나만", DB) + " 보여요. 다른 접속은 commit 전까지 옛 값을 읽어요. 그래서 " + b("저장된 다음에", OR) + " 지워야 해요", OR, 6, 32))
W("putback", o, "위에서 아래로 시간이 흘러요. 관리자의 PUT이 UPDATE를 하고 곧바로 Redis를 지워요. 아직 저장은 안 됐어요. get_conn은 함수가 끝난 다음에 commit하거든요. 그 사이에 고객이 상품 목록을 열면 Redis가 비어 있으니 데이터베이스에 가요. 데이터베이스는 저장되지 않은 값을 다른 접속에 보여 주지 않아요. 그래서 고객은 4,500원을 읽고, 친절하게 Redis에 60초 담아 둬요. 그다음에 관리자의 저장이 끝나요. 이제 데이터베이스는 4,900원, Redis는 4,500원이에요. 지우기는 했는데 너무 일찍 지운 거예요. 8강에서 with가 끝날 때 저장된다고 한 것을 떠올려요. 저장이 끝난 다음에 지워야 해요.")

CM = PRODUCTS
o = [sec("after")] + head(P4, "먼저 시작한 의존성이 나중에 끝나는 점을 이용해요")
a_, z_ = rng(CM, "def clear_products", "change =")
ed = PYED(96, 180, 1080, CM, a_, z_, 24)
o.append(ed.html())
o.append(ed.boxw(1, 1, "yield", OR))
o.append(tag(ed.end(1) + 40, ed.cy(1), "요청을 처리하고 돌아와서", lt(OR), 1, 25))
o.append(ed.under(1, 2, 'forget("products")', OR))
o.append(ed.under(2, 5, "Depends(clear_products, scope=\"function\")", RED))
k_ = at(CM, '@router.put("/{product_id}"')
e2 = PYED(96, ed.top + ed.h + 12, 1080, CM, k_, k_, 24, attrs=fade(2))
o.append(e2.html())
o.append(note_box(1230, 196, 594, m("yield", OR) + " 아래는 요청을 처리한 뒤에 돌아요. 8강의 " + m("get_conn", DB) + "과 같은 모양이에요", OR, 1, 28))
o.append(note_box(1230, 350, 594, b("맨 앞에 적어요", RED) + "<br>" + m("get_admin", SRV) + "보다 먼저 시작해야 저장보다 나중에 끝나요", RED, 2, 28))
o.append(note_box(1230, 500, 594, "가격을 바꾸는 POST, PUT, DELETE에 모두 " + m("change", RC) + "를 써요", RC, 2, 28))
yy = 640
for k, (t_, c, x_, w_, y_, h_) in enumerate((("clear_products", OR, 96, 1728, yy, 320), ("get_conn", DB, 330, 1130, yy + 60, 210), ("replace_product", SRV, 640, 480, yy + 116, 104))):
    o.append(f'<div{fade(3)}{DELAY(k * 300)} style="position:absolute;left:{x_}px;top:{y_}px;width:{w_}px;height:{h_}px;box-sizing:border-box;border:5px solid {c};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:{x_ + 22}px;top:{y_ + 10}px;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", t_, fade(3)))
o.append(p(f"position:absolute;left:662px;top:{yy + 166}px;font-size:26px;color:{INK}", "UPDATE 4,900원", fade(3)))
o.append(pill(1290, yy + 165, "1. 저장(commit)", DB, 4, 28))
o.append(pill(1640, yy + 165, "2. 캐시 지우기", OR, 5, 28))
o.append(arrow(1428, yy + 165, 1512, yy + 165, INK, 5, 5, 18))
W("after", o, "저장보다 늦게 도는 자리가 필요해요. FastAPI에는 마침 맞는 자리가 있어요. yield가 있는 의존성은 yield 아래를 요청이 끝난 뒤에 돌리는데, 여러 개면 나중에 시작한 것부터 끝나요. 그림의 상자처럼 바깥 상자가 먼저 열리고 나중에 닫혀요. clear_products를 맨 앞에 적으면 가장 먼저 시작하고, get_admin이 부르는 get_conn이 그 안에서 시작해요. 끝날 때는 get_conn이 먼저 저장하고, 그다음에 clear_products가 지워요. 순서를 바꿔 적으면 먼저 지우고 나중에 저장해서 앞 장의 문제가 그대로예요. scope=\"function\"은 답을 보내기 전에 끝내라는 뜻이에요. 16강의 연결과 같은 까닭이에요. 이것이 없으면 답을 받은 관리자가 곧바로 상품 목록을 열었을 때 아직 옛 가격일 수 있어요. change는 목록 하나를 변수에 담은 것뿐이에요. 세 주소에 같은 것을 적으려고 이름을 붙였어요.")

od = FACTS["order"]
o = [sec("zero")] + head(P4, "저장된 다음에 지웠더니 옛 가격이 한 번도 안 남았어요")
rows_ = [[m("change = [clear_products, get_admin]", SRV), " → ".join(od["right"][2:]).replace(" → ", ", "), f"{FACTS['race_end_slow'][0]}번 / 5번"],
         [m("change = [get_admin, clear_products]", RED), ", ".join(od["swapped"][2:]), f"{FACTS['race_swapped'][0]}번 / 5번"],
         [m('UPDATE 아래에 forget("products")', RED), "지움, 저장", f"{FACTS['race_early_slow'][0]}번 / 5번"]]
o.append(table(96, 190, 1728, [("지우는 자리", 760), ("끝날 때의 순서", 640), ("옛 가격이 남은 횟수", 328)], rows_, 29, 92, attrs=STAGGER(1, 200), colors={(0, 2): SRV, (1, 2): RED, (2, 2): RED}))
t1 = T(96, 590, 860, rows_of("race_end_slow"), 28, "고친 코드도 저장을 1초 늦춘 채로 돌렸어요", fade(2))
o.append(t1.html())
o.append(t1.box(2, 2, "0번", SRV))
o.append(note_box(1010, 596, 814, b("그래도 아주 좁은 틈이 남아요", OR) + "<br>저장 직전에 4,500원을 읽은 고객이 느려서, 지운 다음에야 담는 경우예요. 그때도 60초 뒤에는 사라져요", OR, 3, 29))
o.append(caption(850, "지우기는 " + b("바로 보이게", SRV) + ", 수명은 " + b("놓쳐도 60초만", OR) + ". 둘을 같이 써요", 4, size=38))
W("zero", o, f"세 자리를 같은 방법으로 견줬어요. 모두 db.py에서 저장을 1초 늦춰 틈을 크게 벌렸어요. 저장한 다음 지운 코드만 0번이에요. 가운데 줄은 의존성 두 개의 순서만 바꾼 거예요. 한 줄 안에서 앞뒤가 바뀌었을 뿐인데 다섯 번 모두 옛 가격이 남았어요. 가운데 칸은 두 의존성에 print를 넣어 찍은 순서예요. 완벽하지는 않아요. 고객이 4,500원을 읽은 직후에 멈칫하고, 그 사이에 저장과 지우기가 끝나고, 그다음에 고객이 4,500원을 담으면 또 옛 가격이 남아요. 우리 실험에서는 나오지 않았지만 없다고 할 수는 없어요. 그래서 60초 수명을 그대로 둬요. 1초도 틀리면 안 되는 값이라면 캐시에 담지 않아요. 주문을 받을 때의 가격 계산은 지금처럼 데이터베이스에서 해요." + REALN)
