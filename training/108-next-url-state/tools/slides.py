# Slides of deck 108, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 입력칸이 주소를 바꾸게"
D = RES["dev108"]
V = RES["variants"]
FILES = RES["files108"]
PAGE = F(FILES, "app/menu/page.tsx")
FILT = F(FILES, "components/MenuFilter.tsx")
LH = 'localhost:3000'


def cout(c):
    """(cmd, output lines) of a recorded curl."""
    return disp(c["cmd"]), outl(c["out"])


def addr(x, y, parts, fs=40, order=None, attrs=""):
    """An address drawn as colored pieces: parts = [(text, color)]."""
    at = (rise(order) if order else "") + attrs
    inner = "".join(f'<span style="color:{c}">{e(t)}</span>' for t, c in parts)
    return p(f"position:absolute;left:{x}px;top:{y}px;padding:14px 30px;border-radius:40px;background:#FFFFFF;border:3px solid {LINE};font-family:{MONO};font-size:{fs}px;font-weight:700;white-space:nowrap;box-shadow:0 6px 18px rgba(29,35,48,.08)", inner, at)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 15강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.3;color:#F6F5F1">URL로 검색 상태<br>관리하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">검색어와 정렬을 주소에 두면<br>새로 고쳐도, 친구에게 보내도 같아요</p>']
CX = 1180
cov.append(p(f"position:absolute;left:{CX}px;top:200px;padding:16px 30px;border-radius:40px;background:#252C3A;border:3px solid #B9A6F2;font-family:{MONO};font-size:34px;font-weight:700;color:#F6F5F1;white-space:nowrap",
             f'/menu<span style="color:#B9A6F2">?q=라&amp;sort=price-asc</span>', rise(2)))
for k, (t, c, sub_) in enumerate([("app/menu/page.tsx", "#7FA6F2", "await searchParams → 거르고 정렬"), ("MenuFilter", "#8FD3A8", "router.replace로 주소만 바꿔요")]):
    cov.append(nbox(CX, 400 + k * 260, 600, 150, t, c, sub_, 3 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(CX + 300, 300, CX + 300, 390, "#B9A6F2", 3, 5, 20))
cov.append(arrow(CX + 300, 660, CX + 300, 560, "#8FD3A8", 4, 5, 20))
W("cover", cov, "오늘은 메뉴판의 검색어와 정렬을 주소 뒤쪽에 둬요. React 11강에서 useState로 만든 검색은 새로 고치면 사라졌어요. 주소에 두면 서버의 page가 searchParams로 읽어 걸러서 그리고, 브라우저의 MenuFilter는 router.replace로 주소만 바꿔요. 14강까지 만든 next-cafe를 이어서 고쳐요. 이 덱은 수업 내용을 복습하도록 정리했어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "useState에 둔 검색어는 새로 고치면 사라져요")
b1 = Browser(96, 236, 640, "vus_typed", url=LH + "/menu", h_css=560, attrs=' id="ust"')
b2 = Browser(1184, 236, 640, "vus_reload", url=LH + "/menu", h_css=560, attrs=rise(2))
o.append(p(f"position:absolute;left:96px;top:190px;font-size:26px;font-weight:900;color:{MEM}", "입력칸에 라를 쳤어요"))
o.append(b1.html())
o.append(box(1, *b1.rect(SP["vus_typed"]["dom"]["input"][0]["rect"], 6), MEM, 5, 10))
o.append(arrow(760, 520, 1160, 520, GRAY, 2, 5, 20))
o.append(label(960, 480, "새로 고침 (F5)", INK, 2, 28, mono=False))
o.append(p(f"position:absolute;left:1184px;top:190px;font-size:26px;font-weight:900;color:{ERRC}", "칸은 비고 메뉴는 다시 넷", fade(2)))
o.append(b2.html())
o.append(box(3, *b2.rect(SP["vus_reload"]["dom"]["input"][0]["rect"], 6), ERRC, 5, 10))
o.append(tag(96, 236 + b1.h + 44, "주소창은 둘 다 /menu예요. 검색어는 브라우저 메모리(useState)에만 있었어요", MEM, 3, 28, lead=False))
W("why", o, "5강에서 만든 MenuSearch(useState 검색)를 /menu에 붙여 봤어요. 입력칸에 라를 치면 라떼만 남아요. 그런데 새로 고치면 입력칸은 비고 메뉴 넷이 다시 나와요. 검색어는 useState, 즉 이 탭의 메모리에만 있었고, 새로 고치면 페이지가 처음부터 다시 그려지면서 처음 값인 빈 글자로 돌아가요. 주소창은 두 화면 모두 /menu라서 주소만 보고는 무엇을 검색했는지 알 수 없어요." + SHOT + TYPED)

o = [sec("send")] + head(P1, "친구에게 /menu?q=라를 보내도, 14강의 메뉴판은 넷을 다 보여 줘요")
o.append(p(f"position:absolute;left:96px;top:236px;width:520px;padding:24px 30px;border-radius:24px 24px 24px 6px;background:#FFE94A;font-size:30px;line-height:1.5;color:{INK};box-shadow:0 6px 18px rgba(29,35,48,.12)",
           f'라떼 여기 있어요<br><span style="font-family:{MONO};font-size:26px;color:{URLC};text-decoration:underline">{LH}/menu?q=라</span>', rise(1)))
bs = Browser(760, 196, 560, "v107_ra", url=LH + "/menu?q=라", h_css=650, attrs=rise(2))
o.append(bs.html())
cmd, lines = cout(V["s107"]["curl"]["ra"])
tt, tth, ttl = term(96, 520, 600, trunc(rows_of(lines, "curl … --data-urlencode \"q=라\" | grep …"), 600, 22), 22, "14강 모양 · 받은 메뉴 이름", rise(3))
o.append(tt)
for i in range(4):
    o.append(tint(4, 112, ttl(i + 1) - 16, 568, 32, "#FF7B72", 0.16))
o.append(tag(96, 520 + tth + 44, "q=라를 받고도 넷 다 그려요", ERRC, 4, 28, lead=False))
o.append(strip(1400, 236, 424, "v107_ra", fade(5), "아래로 내리면", SUB)[0])
o.append(caption(950, "14강의 page는 주소 뒤쪽(?q=라)을 읽지 않아요", 5, ERRC, 30, x=760, w=1064))
W("send", o, "이번에는 주소를 써 봐요. 14강 모양 그대로 주소 뒤에 ?q=라를 붙여 친구에게 보냈어요. 친구가 열면 메뉴 넷이 다 나와요. curl로 받은 HTML에서 메뉴 이름만 골라도 아메리카노, 라떼, 모카, 녹차 넷이에요. HTML과 CSS 5강에서 본 것처럼 주소 뒤 ?이름=값은 서버까지 가요. 그런데 14강의 page는 그 값을 읽는 코드가 없어요. 받기는 했는데 모른 척한 거예요. 오늘은 page가 이 값을 읽게 해요." + SHOT + STRIP + TERM + " curl 명령은 길어서 가운데를 …로 줄였어요. 전체 명령은 30쪽에 있어요.")

# big picture
o = [sec("big")] + head(P1, "주소가 상태를 들어요. 바꾸는 건 브라우저, 그리는 건 서버예요")
o.append(addr(560, 210, [("/menu", INK), ("?q=라&sort=price-asc", URLC)], 44, 1, ' id="bigaddr"'))
o.append(label(1460, 246, "주소 = 상태", URLC, 1, 30, mono=False))
o.append(p(f"position:absolute;left:96px;top:380px;font-size:28px;font-weight:900;color:{CLI}", "브라우저 · MenuFilter", fade(2)))
o.append(nbox(96, 430, 420, 140, "입력칸, 정렬 상자", CLI, "onChange", 2, fs=32))
o.append(nbox(620, 430, 520, 140, "router.replace(주소)", CLI, "주소만 바꿔요", 3, fs=32))
o.append(arrow(522, 500, 612, 500, CLI, 3, 5, 18))
o.append(arrow(880, 424, 880, 300, URLC, 3, 5, 18))
o.append(p(f"position:absolute;left:96px;top:640px;font-size:28px;font-weight:900;color:{SRV}", "서버 · app/menu/page.tsx", fade(4)))
o.append(nbox(620, 690, 520, 150, "await searchParams", SRV, "{ q: '라', sort: 'price-asc' }", 4, fs=32))
o.append(nbox(1240, 690, 584, 150, "filter · sort → HTML", SRV, "라떼만, 낮은 가격순", 5, fs=32))
o.append(arrow(1146, 765, 1232, 765, SRV, 5, 5, 18))
o.append(svgpath("big-p", "M1300,300 L1300,620 L880,620 L880,646"))
o.append(arrow(1300, 300, 1300, 600, URLC, 4, 5, 18, dash=True))
o.append(dot(880, 646, "요청", URLC, PATH(4, "big-p", 1600), 22))
o.append(nbox(96, 690, 420, 150, "새로 고침 · 새 탭", URLC, "친구에게 보낸 주소", 6, fs=30))
o.append(arrow(522, 765, 612, 765, URLC, 6, 5, 18))
o.append(caption(890, "어디서 들어오든 같은 주소면 같은 화면이에요", 6, SUB, 30))
W("big", o, "오늘의 큰 그림이에요. 맨 위 주소가 상태예요. 브라우저 쪽의 MenuFilter는 입력칸과 정렬 상자가 바뀌면 router.replace로 주소만 바꿔요. 메뉴를 거르는 일은 하지 않아요. 주소가 바뀌면 서버의 app/menu/page.tsx가 다시 실행되고, await searchParams로 q와 sort를 꺼내 filter와 sort를 한 뒤 HTML을 보내요. 새로 고침, 새 탭, 친구에게 보낸 주소도 똑같이 이 서버 길로 들어와요. 그래서 어디서 들어오든 같은 주소면 같은 화면이 나와요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "page가 searchParams를 받아 await로 꺼내고 거르기만 하면 돼요")
i0 = next(i for i, l in enumerate(PAGE) if "export default async function" in l)
i1 = next(i for i, l in enumerate(PAGE) if "menus.filter" in l)
em = ed(PAGE[i0:i1 + 1], "app/menu/page.tsx", left=96, top=196, w=1728, fs=30, start=i0 + 1)
o.append(em.html())
o.append(em.under(1, 0, "{ searchParams }", URLC))
o.append(tag(96, em.top + em.h + 46, "1  주소 뒤쪽을 받는 칸", URLC, 1, 28, lead=False))
o.append(em.lsp(2, 1, 1, SRV))
o.append(tag(620, em.top + em.h + 46, "2  await로 q와 sort를 꺼내요", SRV, 2, 28, lead=False))
o.append(em.lsp(3, 2, 1, SRV))
o.append(em.lsp(4, len(em.lines) - 1, 1, SRV))
o.append(lspot_off(5))
o.append(tag(1180, em.top + em.h + 46, "3  이름에 검색어가 든 것만", SRV, 4, 28, lead=False))
o.append(em.tint(5, len(em.lines) - 1, 1, SRV, 0.18))
o.append(why("PageProps<\"/menu\">는 Next.js가 주소마다 만들어 주는 타입이라 import하지 않아요", 6))
W("min1", o, "app/menu/page.tsx를 고쳐요. 함수의 매개변수 자리에서 searchParams를 받아요. 6강에서 page를 async로 만든 것과 같은 자리예요. searchParams는 바로 쓸 수 없고 await로 꺼내요. 꺼낸 q가 글자일 때만 검색어로 쓰고, 아니면 빈 글자로 둬요. 그다음 React 11강에서 배운 filter와 includes로 이름에 검색어가 든 메뉴만 남겨요. 빈 글자는 모든 이름에 들어 있어서 검색어가 없으면 넷이 다 남아요. 타입 PageProps<\"/menu\">는 Next.js가 폴더 구조를 보고 만들어 주는 타입이라 import하지 않아도 돼요." + " 코드는 tools/start의 실제 파일이에요.")

o = [sec("min2")] + head(P2, "같은 /menu?q=라를 받으면 이제 라떼 하나만 와요")
cmd, lines = cout(D["curl"]["ra"])
tm, tmh, tml = term(96, 236, 1040, trunc(rows_of(lines, "curl -s -G http://localhost:3000/menu --data-urlencode \"q=라\" | grep …"), 1040, 22), 22, "next-cafe · curl")
o.append(tm)
o.append(tint(1, 112, tml(1) - 16, 1008, 33, "#7EE787", 0.18))
o.append(tag(96, 236 + tmh + 44, "14강에서는 이 자리에 넷이 왔어요", GRAY, 1, 26, lead=False))
bb = Browser(1290, 196, 534, "d_ra", url=LH + "/menu?q=라", h_css=770, attrs=rise(2))
o.append(bb.html())
o.append(ring(3, *bb.rect(domr("d_ra", "h2", "라떼"), 10), SRV, 6))
o.append(card(96, 560, 1040, 250, p(f"font-size:28px;line-height:1.55;color:{INK};word-break:keep-all", "주소에 검색어를 실은 건 새로 고침이나 친구가 열 때와 같아요. 서버가 걸러서 HTML을 보냈어요")
         + p(f"margin-top:14px;font-family:{MONO};font-size:24px;color:{SUB}", "curl -G --data-urlencode \"q=라\" → /menu?q=%EB%9D%BC"), 4, SRV))
W("min2", o, "page를 저장하고 4쪽과 같은 명령으로 받아 봐요. 이번에는 라떼 하나만 와요. 브라우저로 같은 주소를 열어도 라떼 카드 하나예요. 위의 입력칸에도 라가 들어 있는데, 그건 4파트에서 만드는 MenuFilter예요. curl의 -G와 --data-urlencode는 한글 검색어를 %로 바꿔 주소 뒤에 붙여 보내요. 까닭은 31쪽에서 봐요." + TERM + SHOT)

o = [sec("min3")] + head(P2, "맞는 메뉴가 없으면 빈 화면 대신 문구를 보여 줘요")
i2 = next(i for i, l in enumerate(PAGE) if "list.length === 0" in l)
ee = ed(PAGE[i2:i2 + 5], "app/menu/page.tsx", left=96, top=196, w=1000, fs=26, start=i2 + 1)
o.append(ee.html())
o.append(ee.under(1, 0, "list.length === 0", SRV))
cmd, lines = cout(D["curl"]["bingsu"])
tb, tbh, tbl = term(96, 196 + ee.h + 40, 1000, trunc(rows_of(lines, "curl -s -G http://localhost:3000/menu --data-urlencode \"q=빙수\" | grep …"), 1000, 20), 20, "받은 HTML의 문구", rise(2))
o.append(tb)
o.append(tag(96, 196 + ee.h + 40 + tbh + 44, "&amp;quot; 는 큰따옴표, &lt;!-- --&gt; 는 React가 글자 조각 사이에 넣는 표시예요", SUB, 2, 24, lead=False))
bn = Browser(1200, 196, 624, "d_bingsu", url=LH + "/menu?q=빙수", h_css=380, attrs=rise(3))
o.append(bn.html())
o.append(box(4, *bn.rect(domr("d_bingsu", "p", "\"빙수\""), 8), SRV, 5, 10))
o.append(tag(1200, 196 + bn.h + 44, "화면에는 \"빙수\"에 맞는 메뉴가 없어요", SRV, 4, 26, lead=False))
o.append(why("JSX 안의 큰따옴표는 &amp;quot;로 적어요. 그냥 쓰면 ESLint가 경고해요", 5))
W("min3", o, "검색어에 맞는 메뉴가 하나도 없으면 아무것도 안 보여서 고장 난 것처럼 보여요. 그래서 list.length가 0일 때 문구를 그려요. React 14강에서 본 빈 상태 처리와 같아요. 빙수로 받아 보면 HTML에 문구가 들어 있어요. &quot;는 큰따옴표이고, <!-- -->는 React가 글자 조각 사이에 넣는 표시예요. 화면에는 큰따옴표로 감싼 빙수와 문구가 한 줄로 보여요." + TERM + SHOT + " curl 명령의 grep 부분은 …로 줄였어요.")

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("shape")] + head(P3, "searchParams의 값은 글자, 배열, undefined 셋 중 하나예요")
runs = V["logsp"]["runs"]


def awaited(run):
    ls = [l for l in run["log"].split("\n") if l.startswith("{")]
    return ls[-1]


SHAPES = [(runs[0]["url"], awaited(runs[0]), "string", "\"라\"", GR), (runs[1]["url"], awaited(runs[1]), "string[]", "[\"라\", \"모\"]", OR), (runs[2]["url"], awaited(runs[2]), "undefined", "q가 없어요", GRAY)]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:24px;color:{SUB}", f'page 맨 위에 <span style="font-family:{MONO};color:{SRV}">console.log(await searchParams)</span>를 넣고 세 주소를 열었어요 (dev 터미널)'))
for k, (u, val, typ, what, c) in enumerate(SHAPES):
    y = 270 + k * 170
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:140px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;padding:0 34px;gap:30px">'
             + p(f"width:520px;font-family:{MONO};font-size:30px;font-weight:700;color:{URLC};white-space:nowrap", e(U(u)))
             + p(f"width:500px;padding:10px 20px;border-radius:10px;background:{TERM_BG};font-family:{MONO};font-size:28px;color:#C9D1D9;white-space:nowrap", e(val))
             + p(f"font-family:{MONO};font-size:32px;font-weight:900;color:{c}", typ)
             + p(f"font-size:26px;color:{SUB}", e(what)) + '</div>')
iq = next(i for i, l in enumerate(PAGE) if "typeof q" in l)
o.append(code_card(96, 790, 1100, [tsx_lines([PAGE[iq].strip()])[0]], 28, rise(4), "page.tsx", path=f"{iq + 1}번 줄")[0])
o.append(tag(1230, 860, "글자일 때만 검색어로, 배열과 undefined는 빈 글자로", SRV, 4, 26, lead=False, w=590))
W("shape", o, "searchParams에는 어떤 값이 들어 있을까요? page 맨 위에 console.log(await searchParams)를 넣고 세 주소를 열어 dev 터미널을 봤어요. ?q=라는 q: '라' 글자예요. ?q=라&q=모처럼 같은 이름이 두 번 오면 q: ['라', '모'] 배열이 돼요. 아무것도 없으면 빈 객체라 q는 undefined예요. 타입도 string | string[] | undefined예요. 그래서 typeof q === \"string\"일 때만 검색어로 쓰고, 나머지는 빈 글자로 둬요. ?q=라&q=모로 열면 검색어가 빈 글자가 되어 넷이 다 나와요. 확인을 위한 console.log 줄은 다시 지워요." + " 세 줄은 그 dev 서버가 실제로 찍은 줄이에요.")

o = [sec("promise")] + head(P3, "searchParams는 Promise라서 await로 꺼내요")
A1 = [tok("l1", S("kw", "const") + " { " + S("var", "q") + ", " + S("var", "sort") + " } = " + S("var", "searchParams") + ";")]
A2 = [tok("l1", S("kw", "const") + " { " + S("var", "q") + ", " + S("var", "sort") + " } = " + f'<span{MARK(2)} style="background:rgba(36,89,201,.45);border-radius:6px">' + S("ctl", "await") + "</span> " + S("var", "searchParams") + ";")]
c1, ch1, _ = code_card(96, 200, 1100, A1, 34, ' id="pr1"' + MORPH_FROM(), path="next-cafe › app › menu › page.tsx")
c2, _, _ = code_card(96, 200, 1100, A2, 34, MORPH(1, "pr1"), path="next-cafe › app › menu › page.tsx")
o += [c1, c2]
PY = 470
o.append(nbox(96, PY, 400, 200, "searchParams", URLC, "Promise", None, fs=34))
o.append(p(f"position:absolute;left:146px;top:{PY + 216}px;width:300px;font-size:24px;color:{SUB};text-align:center;word-break:keep-all", "아직 열지 않은 상자"))
o.append(arrow(510, PY + 100, 690, PY + 100, SRV, 3, 6, 20))
o.append(label(600, PY + 60, "await", SRV, 3, 30))
o.append(nbox(700, PY, 560, 200, "{ q: \"라\", sort: \"price-asc\" }", SRV, "꺼낸 값", 3, fs=30))
o.append(arrow(1270, PY + 100, 1400, PY + 100, SRV, 4, 6, 20))
o.append(nbox(1410, PY, 414, 200, "q, sort", SRV, "이제 쓸 수 있어요", 4, fs=34))
o.append(caption(800, "Next.js가 주소를 읽는 일을 뒤로 미룰 수 있게 Promise로 줘요. 6강의 fetch처럼 await로 기다려요", 5, INK, 30))
o.append(why("await 없이 꺼내면 dev는 조용히 메뉴를 다 보여 주고, build는 멈춰요 (25쪽)", 6))
W("promise", o, "Next.js 15부터 page가 받는 searchParams는 값이 아니라 Promise예요. 6강에서 fetch가 돌려준 Promise를 await로 기다렸죠. 같은 방법으로 await searchParams를 해야 안의 객체가 나와요. Next.js가 주소 뒤쪽을 읽는 일을 꼭 필요할 때까지 미루려고 이렇게 만들었어요. 5파트에서 보는 것처럼 이 덕분에 페이지의 틀은 미리 만들어 두고, 주소를 읽는 부분만 요청이 올 때 만들 수 있어요. await를 빼면 어떻게 되는지는 25쪽에서 봐요.")

o = [sec("sort")] + head(P3, "sort도 주소에서 꺼내 정렬해요. filter가 만든 새 배열이라 원본은 그대로예요")
i3 = next(i for i, l in enumerate(PAGE) if "menus.filter" in l)
es = ed(PAGE[i3:i3 + 6], "app/menu/page.tsx", left=96, top=196, w=1000, fs=26, start=i3 + 1)
o.append(es.html())
o.append(es.boxw(1, 1, '"price-asc"', SRV))
o.append(es.boxw(2, 3, '"price-desc"', SRV))
o.append(tag(96, 196 + es.h + 46, "a.price - b.price는 싼 것부터 (자바스크립트 6강)", SRV, 1, 26, lead=False))
o.append(tag(96, 196 + es.h + 92, "b.price - a.price는 비싼 것부터", SRV, 2, 26, lead=False))
s1, sh1 = strip(1180, 250, 300, "d_type0", fade(3), "/menu", GRAY)
s2, sh2 = strip(1524, 250, 300, "d_asc", fade(4), "?sort=price-asc", URLC)
o += [s1, s2]
o.append(tag(1180, 250 + max(sh1, sh2) + 40, "data/menus.json 순서 → 낮은 가격순", SUB, 4, 24, lead=False))
o.append(why("sort는 배열 자체를 바꿔요. filter가 만든 list를 정렬하니 getMenus()가 준 menus는 그대로예요", 5))
W("sort", o, "정렬도 같은 방식이에요. sort가 price-asc면 자바스크립트 6강에서 배운 (a, b) => a.price - b.price로 싼 것부터, price-desc면 거꾸로 비싼 것부터 정렬해요. 둘 다 아니면 data/menus.json에 적힌 순서 그대로예요. 오른쪽은 /menu와 /menu?sort=price-asc를 실제로 열어 메뉴 이름과 가격 줄만 잘라 붙인 거예요. 4500, 4800, 5000, 5500원 순으로 바뀌었어요. sort는 배열 자체를 바꾸는 메서드인데, filter가 만든 새 배열 list를 정렬하니 getMenus()가 준 menus는 건드리지 않아요." + SHOT + STRIP)

o = [sec("both")] + head(P3, "q와 sort는 &로 이어 한 주소에 같이 실어요")
o.append(addr(96, 200, [("/menu", INK), ("?", GRAY), ("q=카", URLC), ("&", GRAY), ("sort=price-desc", SRV)], 46, None, ' id="addr2"'))
o.append(label(96 + 30 + tw("/menu?", 46) + tw("q=카", 46) / 2, 330, "검색어", URLC, 1, 26, mono=False))
o.append(label(96 + 30 + tw("/menu?q=카&", 46) + tw("sort=price-desc", 46) / 2, 330, "정렬", SRV, 1, 26, mono=False))
o.append(label(96 + 30 + tw("/menu?q=카", 46) + tw("&", 46) / 2, 380, "& 로 잇기 (HTML과 CSS 5강)", GRAY, 1, 24, mono=False))
cmd, lines = cout(D["curl"]["ka"])
tk, tkh, tkl = term(96, 450, 1040, trunc(rows_of(lines, cmd), 1040, 20), 20, "next-cafe · curl", rise(2))
o.append(tk)
o.append(tag(96, 450 + tkh + 44, "카가 든 모카(5500)와 아메리카노(4500)만, 비싼 것부터", SRV, 2, 26, lead=False))
sk, skh = strip(1240, 450, 400, "d_ka_desc", fade(3), "브라우저 화면", SUB)
o.append(sk)
o.append(why("순서는 상관없어요. ?sort=price-desc&q=카도 같은 결과예요", 4))
W("both", o, "검색어와 정렬을 같이 쓰려면 HTML과 CSS 5강에서 본 것처럼 &로 이어요. q=카는 이름에 카가 든 메뉴만, sort=price-desc는 비싼 것부터예요. 받아 보면 모카 5500원, 아메리카노 4500원 둘이 이 순서로 와요. page는 filter로 먼저 거르고 sort로 정렬했으니 두 값이 다 반영됐어요. 이름과 값 쌍은 순서를 바꿔 적어도 같아요." + TERM + SHOT + STRIP)

o = [sec("html")] + head(P3, "받은 HTML에 결과와 입력칸의 value=\"라\"가 이미 들어 있어요")
cmd, lines = cout(D["curl"]["input"])
ti, tih, til = term(96, 236, 1728, trunc(rows_of(lines, cmd), 1728, 22), 22, "next-cafe · curl")
o.append(ti)
o.append(underline(1, 96 + 24 + tw(lines[0][:lines[0].index('value="라"')], 22), 96 + 24 + tw(lines[0][:lines[0].index('value="라"') + len('value="라"')], 22), til(1) + 15, URLC, 4))
bh = Browser(96, 236 + tih + 60, 820, "d_newtab", url=LH + "/menu?q=라&sort=price-asc", h_css=300, attrs=rise(2))
o.append(bh.html())
o.append(box(3, *bh.rect(SP["d_newtab"]["dom"]["input"][0]["rect"], 6), URLC, 5, 10))
o.append(card(1000, 236 + tih + 60, 824, 300, p(f"font-size:28px;line-height:1.55;color:{INK};word-break:keep-all", "서버가 주소를 읽고 다 그린 HTML을 보내요. JS가 실행되기 전에도 라떼와 입력칸의 라가 보여요")
         + p(f"margin-top:14px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "useState 검색은 처음 HTML에 넷이 다 오고, 브라우저가 나중에 걸렀어요"), 4, SRV))
W("html", o, "curl로 받은 HTML을 보면 결과가 어디서 만들어졌는지 알 수 있어요. ?q=라&sort=price-asc로 받으니 입력칸 태그에 value=\"라\"가 이미 들어 있고, 메뉴도 라떼 하나예요. 서버가 주소를 읽고 다 그린 HTML을 보냈다는 뜻이에요. 그래서 JS가 내려오기 전에도 화면이 맞게 보여요. useState 검색은 처음 HTML에 메뉴가 넷 다 오고 브라우저에서 걸렀어요. 입력칸의 처음 값은 4파트의 defaultValue가 넣어 줘요." + TERM + SHOT)

# =====================================================================================================================
# Part 4: the input changes the address
# =====================================================================================================================
o = [sec("filter")] + head(P4, "MenuFilter는 세 hook으로 주소를 읽고 바꿔요")
ef = ed(FILT[:19], "components/MenuFilter.tsx", left=96, top=196, w=1100, fs=25)
o.append(ef.html())
o.append(ef.boxw(1, 0, '"use client";', CLI))
o.append(tag(1230, ef.cy(0), "브라우저에서 도는 컴포넌트 (5강)", CLI, 1, 26))
for k, (needle, word, t) in enumerate([("useSearchParams()", "useSearchParams()", "지금 주소의 ? 뒤쪽 (읽기만)"), ("usePathname()", "usePathname()", "/menu"), ("useRouter()", "useRouter()", "주소를 바꾸는 도구")]):
    li = ef.find(needle)
    o.append(ef.under(2 + k, li, word, CLI))
    o.append(tag(1230, ef.cy(li), t, CLI, 2 + k, 22))
li = ef.find("new URLSearchParams")
o.append(ef.tint(5, li, 1, URLC, 0.22))
o.append(tag(1230, ef.cy(li), "고칠 수 있는 복사본", URLC, 5, 26))
W("filter", o, "components/MenuFilter.tsx를 새로 만들어요. 입력칸과 정렬 상자는 손님의 입력에 반응해야 하니 5강에서 배운 'use client'를 맨 위에 적어요. next/navigation에서 hook 셋을 불러요. useSearchParams는 지금 주소의 ? 뒤쪽을, usePathname은 /menu를, useRouter는 주소를 바꾸는 router를 줘요. 셋 다 브라우저 컴포넌트에서만 쓸 수 있어요. useSearchParams가 준 값은 읽기만 돼서, update 함수에서 new URLSearchParams로 복사본을 만들어 고쳐요." + " 코드는 tools/start의 실제 파일이에요.")

o = [sec("params")] + head(P4, "URLSearchParams의 set은 넣거나 바꾸고, delete는 이름째 지워요")
NP = RES["node"]["params.mjs"]
src = NP["src"].rstrip("\n").split("\n")
outp = NP["out"].rstrip("\n").split("\n")
en = Ed(96, 196, 900, src, fname="params.mjs", fs=26, path="node로 실행")
o.append(en.html())
tn, tnh, tnl = term(1060, 196, 764, [("cmd", "node params.mjs")] + [("out", l) for l in outp], 26, "터미널", rise(1))
o.append(tn)
logs = [i for i, l in enumerate(src) if l.startswith("console.log")]
cols = [GRAY, URLC, URLC, URLC, GRAY]
for k, (li, c) in enumerate(zip(logs, cols)):
    o.append(link(2 + (k // 2), 96 + 900, en.cy(li), 1060, tnl(k + 1), c, 3))
o.append(tag(96, 196 + max(en.h, tnh) + 46, "한글은 %EB%9D%BC처럼 바뀌어요. 주소창은 다시 라로 보여 줘요 (HTML과 CSS 5강)", SUB, 4, 26, lead=False))
o.append(why("빈 값을 delete하면 ?q= 같은 빈 칸이 주소에 남지 않아요", 5))
W("params", o, "update 함수가 쓰는 URLSearchParams를 Node에서 따로 돌려 봐요. get은 값을 꺼내고, 없으면 null이에요. set은 없으면 넣고 있으면 바꿔요. sort를 넣은 뒤 q를 모카로 바꾸면 q만 바뀌고 sort는 남아요. delete는 이름까지 지워서 sort=price-asc만 남아요. toString은 주소 뒤에 붙일 글자를 만들어 주는데, HTML과 CSS 5강에서 본 것처럼 한글은 %로 바꿔요. 입력칸을 비우면 update가 delete를 불러서 ?q= 같은 빈 칸이 남지 않아요." + " 출력은 Node.js 26.14.0에서 실제로 실행한 결과예요.")

o = [sec("replace")] + head(P4, "router.replace로 주소를 바꾸면 서버 page가 다시 실행돼요")
iu = next(i for i, l in enumerate(FILT) if "function update" in l)
eu = ed(FILT[iu:iu + 10], "components/MenuFilter.tsx", left=96, top=196, w=960, fs=24, start=iu + 1)
o.append(eu.html())
lq = eu.find("const query")
o.append(eu.lsp(1, lq, 2, CLI))
o.append(lspot_off(2))
TL = [disp(l.strip()) for l in D["typedLog"]][:5]
steps = ["모", "모카", "낮은 가격순", "칸 비우기", "기본 순서"]
TY = 196 + eu.h + 40
tr_, trh, trl = term(96, TY, 1240, [("dim", "(브라우저에서 입력하며 본 dev 터미널)")] + [("out", re.sub(r" \(next\.js.*\)$", "", l)) for l in TL], 20, "next-cafe · npm run dev", rise(2))
o.append(tr_)
for k, s_ in enumerate(steps):
    o.append(p(f"position:absolute;left:1370px;top:{trl(k + 1) - 15:.0f}px;font-size:22px;line-height:30px;font-weight:700;color:{CLI};white-space:nowrap", "← " + e(s_), fade(2)))
o.append(box(5, 108, trl(5) - 17, 1216, 34, CLI, 3, 8))
EQ = RES["node"]["emptyq.mjs"]["out"].rstrip("\n").split("\n")
BX = 1100
o.append(p(f"position:absolute;left:{BX}px;top:196px;width:724px;font-size:26px;font-weight:900;color:{INK};word-break:keep-all", "두 값을 다 지우면 query는 \"\"예요 (node로 확인)", fade(3)))
for k, (lab, code_, val, c) in enumerate([("고치기 전", "`${pathname}?${params.toString()}`", EQ[1], ERRC), ("지금 코드", "query ? `${pathname}?${query}` : pathname", EQ[2], CLI)]):
    y = 260 + k * 170
    o.append(f'<div{rise(3 + k)} style="position:absolute;left:{BX}px;top:{y}px;width:724px;height:150px;box-sizing:border-box;padding:16px 24px;border-radius:16px;background:#FFFFFF;border:3px solid {c};display:flex;flex-direction:column;gap:8px">'
             + p(f"font-size:24px;font-weight:700;color:{c}", lab)
             + p(f"font-family:{MONO};font-size:20px;color:{INK};white-space:nowrap", e(code_))
             + p(f"font-family:{MONO};font-size:28px;font-weight:900;color:{c}", "→ " + e(val)) + '</div>')
W("replace", o, "update는 복사본을 고친 뒤 router.replace로 주소를 바꿔요. 주소가 바뀌면 Next.js가 서버에 새 주소의 page를 달라고 하고, 서버 page가 새 searchParams로 다시 실행돼요. 오른쪽은 브라우저에서 모, 모카를 치고, 낮은 가격순을 고르고, 칸을 비우고, 기본 순서로 돌린 동안 dev 터미널에 찍힌 줄이에요. 한 번 바꿀 때마다 GET 한 줄이에요. 마지막처럼 두 값을 다 지우면 toString()이 빈 글자예요. 고치기 전 코드는 이때 /menu?처럼 물음표만 남은 주소를 넘겼어요. 지금 코드는 query가 비면 pathname만 넘겨요. 이번 실행(Next.js 16.5.1)에서는 고치기 전 코드도 라우터가 빈 ?를 떼어 주소창에 /menu로 보여 줬지만, 넘기는 주소부터 깔끔하게 만들어 두면 그런 정리에 기대지 않아도 돼요." + TERM + TYPED + " 아래 두 줄은 같은 계산을 Node로 돌린 실제 출력이에요. dev 줄 끝의 (next.js: …) 부분은 줄였어요.")

o = [sec("back")] + head(P4, "push는 글자마다 기록을 쌓고, replace는 지금 칸을 바꿔요")
PB = V["push"]["back"]
RB = D["back"]


def stack(x, title, color, items, hi, order, note_):
    out = [p(f"position:absolute;left:{x}px;top:196px;font-size:32px;font-weight:900;color:{color}", title, fade(order))]
    for k, it in enumerate(items):
        y = 260 + k * 92
        c = color if k == len(items) - 1 else GRAY
        out.append(chip(x, y, e(U(it)), c, rise(order) + DELAY(k * 80), 28, bg="#FFFFFF"))
    out.append(p(f"position:absolute;left:{x}px;top:{260 + len(items) * 92 + 10}px;font-size:24px;color:{SUB}", "↑ 쌓인 기록 (아래가 지금)", fade(order)))
    return out


o += stack(96, "router.push", OR, PB["seq"], None, 1, "")
o += stack(1000, "router.replace", CLI, ["/", "/menu?q=모카"], None, 3, "")
o.append(p(f"position:absolute;left:96px;top:740px;font-size:26px;font-weight:700;color:{INK}", "뒤로 가기를 누를 때마다", fade(2)))
o.append(p(f"position:absolute;left:96px;top:790px;width:860px;font-family:{MONO};font-size:26px;line-height:1.6;color:{OR}", " → ".join(e(U(u)) for u in PB["back"]), fade(2)))
o.append(p(f"position:absolute;left:1000px;top:740px;font-size:26px;font-weight:700;color:{INK}", "뒤로 가기 한 번", fade(4)))
o.append(p(f"position:absolute;left:1000px;top:790px;font-family:{MONO};font-size:26px;color:{CLI}", "→ " + e(U(RB["after"])) + " (메뉴에 오기 전 홈)", fade(4)))
o.append(why("검색칸은 replace예요. 다른 페이지로 옮겨 갈 때는 Link나 push가 어울려요", 5))
W("back", o, "router에는 주소를 바꾸는 메서드가 둘 있어요. 홈에서 메뉴를 누르고 모, 모카를 쳤어요. push로 바꾸면 글자마다 기록이 한 칸씩 쌓여서, 뒤로 가기를 누를 때마다 /menu?q=모, /menu, 홈으로 한 칸씩 돌아가요. 손님은 글자가 하나씩 지워지는 걸 보게 돼요. replace는 지금 칸을 바꿔요. 몇 글자를 쳐도 기록은 하나라 뒤로 가기 한 번이면 메뉴에 오기 전 홈으로 가요. 그래서 검색칸에는 replace를 써요." + " 두 줄의 주소는 홈에서 메뉴를 누르고 모, 모카를 친 뒤 실제 Chromium에서 뒤로 가기를 눌러 읽은 주소예요. 쌓인 기록 그림은 그 주소로 그린 그림이에요(replace 쪽에서 /menu 칸은 모카 주소로 바뀌어 있어요).")

o = [sec("default")] + head(P4, "주소의 값을 칸에 채우고, 주소가 바뀌면 칸도 따라가요")
edv = ed(['const q = searchParams.get("q") ?? "";',
          'const input = useRef<HTMLInputElement>(null);',
          '',
          'useEffect(() => {',
          '  if (input.current && input.current !== document.activeElement) {',
          '    input.current.value = q;',
          '  }',
          '}, [q]);',
          '',
          '<input ref={input} defaultValue={q} />',
          '<select value={searchParams.get("sort") ?? ""}>'], "components/MenuFilter.tsx", left=96, top=196, w=1040, fs=22, path="next-cafe › components › MenuFilter.tsx · 칸을 채우는 줄만")
o.append(edv.html())
o.append(edv.under(1, 9, "defaultValue={q}", URLC))
o.append(edv.under(1, 10, 'value={searchParams.get("sort") ?? ""}', URLC))
o.append(edv.tint(4, 3, 5, CLI, 0.22))
yt = 196 + edv.h + 34
o.append(p(f"position:absolute;left:96px;top:{yt}px;font-size:26px;font-weight:700;color:{INK};white-space:nowrap", "라를 친 채 메뉴 링크를 눌러 /menu로 가면", fade(3)))
for k, (a_, b_, c, n) in enumerate([("defaultValue만 있을 때", "입력칸에 라가 남아요", ERRC, 3), ("useEffect를 더하면", "입력칸도 비워져요", CLI, 4)]):
    o.append(f'<div{rise(n)} style="position:absolute;left:96px;top:{yt + 50 + k * 66}px;width:1040px;height:66px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:420px;flex:none;font-size:26px;color:{SUB}", a_) + p(f"flex:1;font-size:28px;font-weight:700;color:{c}", b_) + '</div>')
bd = Browser(1180, 196, 644, "d_newtab", url=LH + "/menu?q=라&sort=price-asc", h_css=360, attrs=rise(2))
o.append(bd.html())
o.append(box(2, *bd.rect(SP["d_newtab"]["dom"]["input"][0]["rect"], 6), URLC, 5, 10))
o.append(box(2, *bd.rect(SP["d_newtab"]["dom"]["select"][0]["rect"], 6), URLC, 5, 10))
o.append(tag(1180, 196 + bd.h + 44, "새 탭에 주소만 붙여 넣었어요", URLC, 2, 26, lead=False))
o.append(why("치는 중인 칸(document.activeElement)은 건너뛰어요. 친 글자를 덮어쓰지 않아요", 5))
W("default", o, "주소를 새 탭에 붙여 넣으면 입력칸과 정렬 상자에도 그 값이 들어 있어야 해요. 그래서 입력칸은 defaultValue에 주소의 q를 넣어요. 값이 없으면 get이 null을 주니 자바스크립트 11강에서 배운 ?? \"\"로 빈 글자를 넣어요. 그런데 defaultValue는 칸을 처음 만들 때 한 번만 쓰여요. 라를 친 채 메뉴 링크를 눌러 /menu로 가면 메뉴는 넷이 나오는데 입력칸에는 라가 남아요. 그래서 q가 바뀔 때마다 useEffect로 입력칸에 다시 넣어요. useRef는 화면의 그 칸을 가리키는 손잡이예요. 정렬 상자는 고를 때만 바뀌니 value로 주소에 바로 묶어요. 오른쪽은 새 탭에서 /menu?q=라&sort=price-asc를 연 화면이에요." + SHOT)

o = [sec("link")] + head(P4, "Link에 주소를 적으면 검색 결과로 바로 보내요")
LA = [tsx_lines(['<Link href={{ pathname: "/menu", query: { q: "모카" } }}>'])[0], "&#160;&#160;" + tsx_lines(["모카 보러 가기"])[0], tsx_lines(["</Link>"])[0],
      tsx_lines(['<Link href="/menu?sort=price-asc">싼 메뉴부터 보기</Link>'])[0]]
cl, clh, cll = code_card(96, 196, 1100, LA, 25, "", "page.tsx", path="next-cafe › app › page.tsx (className 줄임)")
o.append(cl)
ANC = [disp(l) for l in outl(V["link"]["anchors"])]
ta, tah, tal = term(96, 196 + clh + 30, 1100, trunc([("cmd", "curl -s http://localhost:3000/ | grep …")] + [("out", l) for l in ANC], 1100, 19), 19, "받은 HTML의 a 태그", rise(1))
o.append(ta)
o.append(underline(2, 96 + 24 + tw(ANC[0][:ANC[0].index('href=')], 19), 96 + 24 + tw(ANC[0][:ANC[0].index('">')], 19), tal(1) + 14, URLC, 4))
o.append(tag(96, 196 + clh + 30 + tah + 44, "객체로 적으면 한글을 %로 바꿔 줘요", URLC, 2, 26, lead=False))
o.append(tag(96, 196 + clh + 30 + tah + 100, 'page.tsx 맨 위에 import Link from "next/link"; 줄도 있어야 해요', INK, 2, 26, lead=False))
bl = Browser(1260, 196, 564, "vlink_home", url=LH, h_css=680, attrs=rise(3))
o.append(bl.html())
o.append(box(4, *bl.rect(domr("vlink_home", "a", "모카 보러"), 6), URLC, 5, 8))
o.append(tag(1260, 196 + bl.h + 40, f"누르면 {U(SP['vlink_moka']['url'])}, 모카 하나", URLC, 4, 24, lead=False))
W("link", o, "다른 페이지에서 검색 결과로 바로 보내려면 3강의 Link에 주소를 적어요. 홈의 오늘의 추천 아래에 둘을 붙였어요. app/page.tsx에서 Link를 처음 쓰니 파일 맨 위에 import Link from \"next/link\"; 줄도 더해요. 빠뜨리면 홈이 오류 화면이 돼요. href에 객체로 pathname과 query를 적으면 Next.js가 한글을 %로 바꿔 주소를 만들어 줘요. 글자로 직접 적어도 돼요. 받은 HTML의 a 태그를 보면 /menu?q=%EB%AA%A8%EC%B9%B4와 /menu?sort=price-asc가 들어 있어요. 모카 보러 가기를 누르면 /menu?q=모카로 가서 모카 카드 하나만 나와요." + TERM + SHOT + " 코드 칸은 className을 빼고 줄여 보여 줘요.")
