"""Generates every slide of "컨테이너로 배포하기" (AWS와 GCP 6강) and slides/deck.json.

Story: the same address was called six times and the visit count jumped back and forth. Part 1 shows that and what a
container service does for an image. Part 2 scales a small counter to three servers and starts it again, so memory and
files inside a server lose their place. Part 3 measures the first answer of a server that was off. Part 4 reads the two
deploy commands side by side. Part 5 chooses. Part 6 lets an agent only read the code before a deploy, and a person
checks its claims against part 2.

Real output: tools/demo.sh (tools/out/197-01..04.txt) with Docker Compose and nginx:alpine on 2026-12-28; 197-agent.txt is
the third of three runs of Claude Code 2.1.358 with qwen3-4b-32k on the same day. The two deploy commands were read in the
documents and not run.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: one terminal, one command or one diagram
2. labels sit on the thing (which server answered, the flag of the command)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks: AWS orange, GCP blue, my computer teal, network purple, correct green, lost
   values and errors red, agent magenta, data slate
5. a comparison changes one thing (one server and three servers, an off server and a running one)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "컨테이너로 배포하기", 6)
O = lambda k: read_out(HERE, "197-" + k)  # noqa: E731
CURL = ("cmd", "curl http://localhost:8000/")
RUNN = " 출력은 2026년 12월 28일에 내 컴퓨터의 Docker로 실제로 받은 결과예요. 서버 이름은 켤 때마다 달라요."
DOCS = " 이 명령은 공식 문서로 확인했고, 카페 API로는 돌려 보지 않았어요."
SV = {"302a": ME, "02d4": NET, "b357": DATA}


def term(rows, y=200, max_h=660, hi=50, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h. Font sizes are multiples of 5, so marks stay on their words."""
    for fs in range(hi, 19, -5):
        out = flow(rows, w, fs, keep)
        if 86 + len(out) * fs * 1.5 <= max_h or fs == 20:
            return Term(x, y, w, out, fs=fs, title=title, sid=sid)


def node(x, y, w, h, title, col, sub=None, order=None, fs=38, sfs=30, mono=False, attrs="", tid=None):
    if sw(title, fs, True) > w - 24 or (sub and sw(sub, sfs) > w - 24):
        warn("node", f"'{title}' may not fit {w}px")
    idt = f' id="{tid}"' if tid else ""
    s = (f'<div{idt}{rise(order)}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;'
         f'border:4px solid {col};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px;padding:0 10px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;line-height:1.3;color:{col};white-space:nowrap", e(title)))
    if sub:
        s += p(f"font-size:{sfs}px;line-height:1.35;color:{SUB};white-space:nowrap", e(sub))
    return s + '</div>'


def big(x, y, text, col=INK, order=None, fs=44, w=None, attrs=""):
    ww = f"width:{w}px;word-break:keep-all" if w else "white-space:nowrap"
    return p(f"position:absolute;left:{x}px;top:{y}px;{ww};font-size:{fs}px;font-weight:900;line-height:1.35;color:{col}", text, (rise(order) if order else "") + attrs)


def colored(t, order, texts):
    """One tint a row, in the color of the server that answered."""
    return [t.mark(order, i, f'"{s_}"', SV[s_]) for i, r in enumerate(t.rows) for s_ in SV if f'"{s_}"' in r[1] and i in texts]


# cover ---------------------------------------------------------------------------------------------------------------
art = [f'<div style="position:absolute;left:1330px;top:270px;width:260px;height:110px;box-sizing:border-box;border-radius:16px;border:3px solid #C4B2FF;background:#252C3A;display:flex;align-items:center;justify-content:center"><p style="font-size:40px;font-weight:700;color:#C4B2FF">https 주소</p></div>']
for k in range(3):
    x = 1130 + k * 230
    art.append(arrow(1460, 392, x + 95, 540, "#C4B2FF", 1 + (k > 0), 5, 16))
    art.append(f'<div{rise(1 + (k > 0))}{DELAY(k * 90)} style="position:absolute;left:{x}px;top:556px;width:190px;height:150px;box-sizing:border-box;border-radius:16px;border:3px solid #5FD3D9;background:#252C3A;display:flex;align-items:center;justify-content:center">'
               f'<p style="font-size:38px;font-weight:700;color:#5FD3D9">서버 {k + 1}</p></div>')
d.cover(["컨테이너로", "배포하기"], ["이미지를 주면 켜 주고 늘려 줘요.", "대신 앱이 지킬 약속이 있어요"], art,
        "5강에서 앱을 이미지로 묶었어요. 오늘은 그 이미지를 클라우드에 맡기면 무슨 일이 일어나는지 봐요. 손님이 몰리면 서버가 여러 대로 늘고, 손님이 없으면 꺼지기도 해요. 오른쪽 그림처럼 주소는 하나인데 뒤의 서버는 여러 대예요. 편하지만, 서버가 한 대일 때는 몰랐던 문제가 생겨요. 진짜로 배포하기 전에 내 컴퓨터의 Docker로 같은 일을 먼저 겪어 봐요. 계정과 카드는 필요 없어요.")

# part 1 --------------------------------------------------------------------------------------------------------------
L2 = O("02").split("\n")
o = d.page("hook", "1. 들어가기", "같은 주소를 여섯 번 불렀더니 방문 횟수가 왔다 갔다 해요")
t = term([CURL] + [("out", l) for l in L2], max_h=640, hi=50, title="터미널 · curl을 여섯 번 쳤어요", sid="hook")
o.append(t.html())
nums = [re.search(r'"memory":\d+', l)[0] for l in L2]
for k, n_ in enumerate(nums):
    o.append(t.mark(1, k + 1, n_, OR))
o.append(caption(200 + t.h + 50, "1, 1, 4, 5, 2, 2. 앱에는 오류가 하나도 없었어요.", 2, size=44))
d.save("hook", o, "방문 횟수를 세는 아주 작은 앱이에요. 부를 때마다 1씩 늘어야 하죠. 그런데 여섯 번 불렀더니 1, 1, 4, 5, 2, 2가 나왔어요. 오류 메시지는 하나도 없었어요. 방문 횟수라서 웃고 넘어가지만, 이게 장바구니나 로그인이라면 손님은 새로고침할 때마다 장바구니가 비었다 찼다 하는 걸 보게 돼요. 무슨 일이 있었던 걸까요? 힌트는 맨 앞의 server 칸이에요. 오늘 이 화면을 직접 만들어 보고, 까닭을 찾아요." + RUNN, part=("p1", "들어가기"))

o = d.page("give", "1. 들어가기", "이미지를 주면 켜기, 주소, 늘리기를 대신 해 줘요")
o.append(node(96, 300, 330, 170, "이미지", ME, "5강에서 만든 것", fs=46))
o.append(arrow(442, 385, 556, 385, ME, 1, 7, 22, wipe=True))
o.append(node(572, 215, 720, 340, "컨테이너 서비스", INK, None, 1, fs=50))
o.append(label(750, 497, "ECS Express Mode", AWS, 1, 30, mono=False, bg="#FFFFFF"))
o.append(label(1120, 497, "Cloud Run", GCP, 1, 30, mono=False, bg="#FFFFFF"))
o.append(arrow(1308, 385, 1422, 385, NET, 2, 7, 22, wipe=True))
o.append(node(1438, 300, 386, 170, "https 주소", NET, "손님은 여기로 와요", 2, fs=46))
G = [["손님이 없으면", "기본 한 대가 늘 켜져 있어요", "0대로 줄어요"], ["같이 생기는 것", "로드 밸런서", "없어요"]]
o.append(pairs(96, 620, 1728, G, 3, "다른 점", 36, 92, 0.24))
d.save("give", o, "가상 컴퓨터를 빌리면 운영체제를 업데이트하고, 앱을 켜 두고, 죽으면 다시 켜는 일을 내가 해요. 컨테이너 서비스는 이미지만 받고 그 일을 대신해요. 켜 주고, https 주소를 붙여 주고, 손님이 몰리면 여러 대로 늘려요. AWS는 ECS Express Mode, GCP는 Cloud Run이에요. 1강 표에서 짝이었죠. 그런데 아래 두 줄이 달라요. Cloud Run은 손님이 없으면 서버를 0대로 줄여요. ECS Express Mode는 기본으로 한 대가 늘 켜져 있고, 요청을 나눠 줄 로드 밸런서도 같이 생겨요. 2강에서 본, 있는 동안 요금이 나가는 그 로드 밸런서예요. 이 차이가 12강 견적에서 크게 나와요.")

o = d.page("contract", "1. 들어가기", "앱이 지킬 약속은 세 가지예요")
C3 = [("0.0.0.0에서 들어요", "127.0.0.1은 컨테이너 안에서만 들려요. 5강의 fastapi run이 해 줘요", OK, "5강에서 했어요"), ("정해 준 포트로 들어요", "Cloud Run은 PORT로 알려 줘요. ECS는 80번이고, 다르면 적어 줘요", OK, "5강에서 했어요"),
      ("서버 안에 아무것도 남기지 않아요", "서버는 언제든 꺼지고, 여러 대로 늘어요", ERR, "오늘 해요")]
for k, (h_, s_, c_, w_) in enumerate(C3):
    y = 225 + k * 215
    o.append(badge(96, y + 4, k + 1, c_, k + 1, 84))
    o.append(big(220, y - 6, h_, INK, k + 1, 52))
    o.append(p(f"position:absolute;left:220px;top:{y + 76}px;font-size:36px;color:{SUB};white-space:nowrap", s_, rise(k + 1)))
    o.append(p(f"position:absolute;left:1390px;top:{y + 2}px;width:434px;text-align:right;font-size:36px;font-weight:900;color:{c_}", w_, fade(k + 1)))
o.append(why("클라우드가 서버를 마음대로 켜고 끌 수 있어야 대신 늘려 줄 수 있어요", 4))
d.save("contract", o, "대신 맡아 주는 만큼 앱도 약속을 지켜야 해요. 첫째, 0.0.0.0에서 들어야 해요. 127.0.0.1에서 들으면 컨테이너 밖에서는 안 들려요. 둘째, 정해 준 포트로 들어야 해요. Cloud Run은 PORT라는 환경 변수로 번호를 알려 주고, ECS는 80번으로 보내니 다르면 적어 줘요. 이 두 가지는 5강에서 fastapi run과 PORT로 이미 고쳤어요. 오늘 볼 것은 셋째예요. 서버 안에 아무것도 남기지 않아요. 서버는 언제든 꺼지고 여러 대로 늘기 때문이에요. 말로 들으면 당연해 보이는데, 코드에서는 놓치기 쉬워요. 직접 봐요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("code", "2. 서버가 여러 대로 늘면", "visits.py는 메모리와 파일 두 곳에 방문 횟수를 세요")
c = Code(96, 200, 1728, src(HERE, "project", "visits.py", a=7, b=18), title="visits.py", lang="py", fs=30, sid="code", lh=1.5)
o.append(c.html())
o.append(c.mark(1, 1, "count = 0", OR))
o.append(c.mark(1, 8, "count += 1", OR))
o.append(c.tag(1, 8, "메모리에 세요", OR, size=30))
o.append(c.mark(2, 2, '"/tmp/visits.txt"', DATA))
o.append(c.mark(2, 10, "BOX.write_text(str(saved))", DATA))
o.append(c.tag(2, 10, "파일에 세요", DATA, size=30))
o.append(c.mark(3, 11, 'os.uname().nodename[:4]', NET))
o.append(caption(200 + c.h + 34, "server는 답한 컨테이너의 이름이에요. 앞 네 글자만 보여 줘요.", 3, color=NET, size=36))
d.save("code", o, "오늘 쓸 앱이에요. 부를 때마다 방문 횟수를 두 곳에 세요. 하나는 count라는 변수, 그러니까 메모리예요. 다른 하나는 tmp 폴더의 visits.txt 파일이에요. 파일이 있으면 읽어서 1을 더하고 없으면 1부터 시작해요. 많은 사람이 변수는 위험해도 파일에 저장하면 괜찮다고 생각해요. 정말 그런지 같이 세어 봐요. 돌려주는 값 맨 앞에는 답한 컨테이너의 이름을 넣었어요. 누가 답했는지 보려고요. 실습 폴더의 compose.yaml에는 이 앱과, 앞에서 요청을 나눠 주는 door가 있어요. door는 nginx이고, 클라우드에서는 로드 밸런서가 하는 일이에요.", part=("p2", "서버가 여러 대로 늘면"))

o = d.page("one", "2. 서버가 여러 대로 늘면", "한 대일 때는 메모리도 파일도 맞아요")
t = term([("cmd", "docker compose up -d --build"), CURL] + [("out", l) for l in O("01").split("\n")], max_h=520, hi=50, title="터미널 · curl은 세 번 쳤어요", sid="one")
o.append(t.html())
for k in range(3):
    o.append(t.mark(1, 2 + k, f'"memory":{k + 1}', OK))
    o.append(t.mark(1, 2 + k, f'"file":{k + 1}', OK))
o += [t.mark(2, 2 + k, '"302a"', ME) for k in range(3)]
o.append(caption(200 + t.h + 60, "세 번 모두 302a가 답했어요. 이제 이 서버를 세 대로 늘리고 여섯 번 불러요.", 2, size=40))
o.append(caption(200 + t.h + 140, "숫자가 4, 5, 6으로 이어질까요? 메모리와 파일 가운데 하나라도 맞을까요?", 3, color=ERR, size=40))
d.save("one", o, "먼저 한 대일 때예요. docker compose up으로 앱 하나와 door를 켜고 세 번 불렀어요. 1, 2, 3. 메모리로 세든 파일로 세든 맞아요. 노트북에서 개발할 때는 늘 이 모습이라서 문제가 있다는 걸 알 수가 없어요. server 칸을 보면 세 번 모두 302a가 답했어요. 이제 세 대로 늘려 볼 거예요. 넘기기 전에 예상해 봐요. 다음 숫자는 이어질까요? 파일에 센 숫자는 맞을까요?" + RUNN)

o = d.page("three", "2. 서버가 여러 대로 늘면", "서버마다 자기 메모리와 자기 파일에 따로 세고 있어요")
rows = [("cmd", "docker compose up -d --scale app=3"), CURL] + [("out", l) for l in L2]
t = term(rows, max_h=430, hi=30, title="터미널 · curl은 여섯 번 쳤어요", sid="three", w=1728)
o.append(t.html())
o += colored(t, 1, range(2, 8))
o.append(t.mark(1, 0, "--scale app=3", ME))
y = 200 + t.h + 40
for k, (s_, v_, n_) in enumerate((("302a", "5", "아까 3번 + 이번 2번"), ("02d4", "2", "이번 2번"), ("b357", "2", "이번 2번"))):
    x = 96 + k * 592
    o.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:{x}px;top:{y}px;width:544px;height:226px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:5px solid {SV[s_]};padding:20px 32px">'
             + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{SV[s_]}", s_)
             + p(f"margin-top:6px;font-size:36px;font-weight:700;color:{INK}", f"메모리 {v_} &#160; 파일 {v_}")
             + p(f"margin-top:6px;font-size:30px;color:{SUB}", n_) + '</div>')
o.append(caption(y + 250, "모두 9번인데, 9라고 답하는 서버는 하나도 없어요.", 3, color=ERR, size=40))
d.save("three", o, "scale app=3을 붙여서 같은 서버를 세 대로 늘렸어요. 새 서버가 켜지게 5초쯤 기다렸다가, 2초씩 쉬면서 여섯 번 불렀어요. 쉬지 않고 부르면 한 서버만 답할 수도 있어요. 첫 장에서 본 그 화면이에요. 이제 server 칸의 색을 봐요. 답하는 서버가 매번 달라요. 302a는 아까 세 번에 이어서 4, 5라고 답했고, 새로 생긴 02d4와 b357은 각자 1부터 세고 있어요. 파일은 어떨까요? 파일 숫자도 메모리와 똑같이 어긋났어요. 컨테이너마다 파일도 따로 가지고 있기 때문이에요. 다 합치면 아홉 번 불렀는데 9라고 답하는 서버는 없어요. 메모리에 두든 파일에 두든, 서버 안에 두면 이렇게 돼요." + RUNN)

o = d.page("restart", "2. 서버가 여러 대로 늘면", "새 버전을 배포하면 모두 1로 돌아가요")
rows = [("cmd", "docker compose up -d --force-recreate --scale app=1"), CURL] + [("out", O("03"))]
t = term(rows, max_h=400, hi=45, sid="restart")
o.append(t.html())
o.append(t.mark(1, 0, "--force-recreate", OR))
o.append(t.mark(2, 2, '"8804"', NET))
o.append(t.box(2, 2, '"memory":1', ERR))
o.append(t.box(2, 2, '"file":1', ERR))
y = 200 + t.h + 70
o.append(node(96, y, 480, 190, "302a", GRAY, "메모리 5, 파일 5", 3, fs=46, mono=True, sfs=34))
o.append(arrow(600, y + 95, 800, y + 95, ERR, 3, 7, 22))
o.append(big(832, y + 6, "컨테이너와 함께", INK, 3, 46))
o.append(big(832, y + 78, "없어졌어요", ERR, 3, 60))
o.append(node(1344, y, 480, 190, "8804", NET, "메모리 1, 파일 1", 3, fs=46, mono=True, sfs=34))
o.append(caption(y + 250, "배포, 오류, 손님이 없어 줄어드는 것까지 서버가 바뀌는 일은 자주 있어요.", 4, size=38))
d.save("restart", o, "이번에는 새 버전을 배포했다고 쳐요. force-recreate는 컨테이너를 새로 만들어 켜요. 한 번 불렀더니 서버 이름이 8804로 바뀌었고, 메모리도 파일도 1이에요. 지금까지 센 아홉 번이 모두 사라졌어요. 컨테이너가 없어질 때 그 안의 파일도 같이 없어져요. Docker와 데이터베이스 과목에서 볼륨 없이 PostgreSQL을 지웠을 때와 같은 일이에요. 클라우드에서는 이런 일이 훨씬 자주 일어나요. 새로 배포할 때, 앱이 죽어서 다시 켤 때, 손님이 없어서 줄일 때마다예요. 그래서 남아야 하는 값은 서버 밖에 둬야 해요." + RUNN)

o = d.page("where", "2. 서버가 여러 대로 늘면", "남아야 하는 값은 서버 밖에 둬요")
W = [["주문, 회원", "데이터베이스", "7강"], ["사진, 첨부 파일", "객체 저장소", "7강"], ["로그인", "토큰이나 데이터베이스", "FastAPI 13강"], ["잠깐 쓰고 버리는 파일", "서버 안에 둬도 괜찮아요", ""]]
o.append(table(96, 210, 1728, [("값", 620), ("둘 곳", 768), ("배우는 곳", 340)], W, fs=44, rowh=138, attrs=STAGGER(1, 90), colors={(0, 1): DATA, (1, 1): DATA, (2, 1): DATA, (3, 1): OK}))
o.append(caption(920, "\"이 서버가 지금 없어져도 괜찮은가?\"를 값마다 물어봐요.", 2, size=42))
d.save("where", o, "값마다 둘 곳이 달라요. 주문이나 회원처럼 표로 다루는 값은 데이터베이스에 둬요. 사진이나 첨부 파일은 객체 저장소에 둬요. AWS의 S3, GCP의 Cloud Storage예요. 둘 다 다음 강의에서 해요. 로그인은 FastAPI 13강처럼 토큰을 쓰거나 데이터베이스에 둬요. 토큰은 손님이 들고 다니니까 어느 서버가 받아도 확인할 수 있어요. 받은 파일을 잠깐 풀어 보는 것처럼 요청 하나 안에서 끝나는 파일은 서버 안에 둬도 괜찮아요. 헷갈리면 이렇게 물어봐요. 이 서버가 지금 없어져도 괜찮은가?")

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("cold", "3. 첫 손님은 기다려요", "꺼져 있던 서버의 첫 답은 약 200배 늦었어요")
f1, f2 = (int(re.search(r"(\d+)밀리초", l)[1]) for l in O("04").split("\n"))
t = term([("cmd", "docker compose down"), ("cmd", "bash first.sh")] + [("out", l) for l in O("04").split("\n")], max_h=340, hi=40, sid="cold")
o.append(t.html())
o.append(t.mark(1, 2, f"{f1}밀리초", ERR))
o.append(t.mark(1, 3, f"{f2}밀리초", OK))
y = 200 + t.h + 60
for k, (n_, v_, c_) in enumerate((("첫 답", f1, ERR), ("두 번째 답", f2, OK))):
    yy = y + k * 100
    o.append(p(f"position:absolute;left:96px;top:{yy + 8}px;font-size:38px;font-weight:700;color:{INK}", n_))
    wd = max(1100 * v_ / f1, 6)
    o.append(f'<div{WIPE(2)} style="position:absolute;left:360px;top:{yy}px;width:{wd:.0f}px;height:70px;border-radius:8px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{360 + wd + 24:.0f}px;top:{yy + 6}px;font-size:40px;font-weight:900;color:{c_}", f"{v_ / 1000:.1f}초" if v_ > 1000 else f"{v_ / 1000:.2f}초", fade(2)))
o.append(caption(y + 230, "컨테이너를 켜는 시간을 첫 손님이 기다렸어요. 이것을 콜드 스타트라고 불러요.", 3, size=40))
d.save("cold", o, "Cloud Run처럼 0대로 줄어드는 서비스에서는 하나 더 겪는 일이 있어요. 아무도 없던 새벽에 첫 손님이 오면, 서버가 꺼져 있으니 컨테이너를 켜는 것부터 시작해요. first.sh는 꺼진 상태에서 첫 답까지 걸린 시간을 재요. 첫 답은 2558밀리초, 약 2.6초예요. 두 번째 답은 12밀리초였어요. 약 200배예요. 이것을 콜드 스타트, 차갑게 식은 상태에서 시작한다고 불러요. 클라우드에서는 이미지를 가져오는 시간이 더해질 수 있고, 켜질 때 모델 파일처럼 큰 것을 읽는 앱은 더 오래 걸려요. 이미지가 클수록 가져오는 시간이 길어져요." + RUNN, part=("p3", "첫 손님은 기다려요"))

o = d.page("min", "3. 첫 손님은 기다려요", "한 대를 늘 켜 두면 빨라지고, 대신 요금이 계속 나가요")
MN = [("기다리게 둬요", "0대까지 줄어요", "손님이 가끔 오는 서비스, 연습", "첫 손님이 몇 초 기다려요", "손님이 없으면 요금도 멈춰요", OK),
      ("한 대를 늘 켜 둬요", "--min-instances 1", "첫 화면이 늦으면 안 되는 서비스", "바로 답해요", "손님이 없어도 요금이 나가요", OR)]
for k, (h_, v_, w_, a_, b_, c_) in enumerate(MN):
    x = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:215px;width:844px;height:520px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:5px solid {c_}"></div>')
    o.append(p(f"position:absolute;left:{x + 44}px;top:250px;font-size:52px;font-weight:900;color:{c_}", h_, fade(k + 1)))
    o.append(p(f"position:absolute;left:{x + 44}px;top:340px;font-family:{MONO if k else SANS};font-size:36px;font-weight:700;color:{GCP if k else SUB}", v_, fade(k + 1)))
    for j, s_ in enumerate((w_, a_, b_)):
        o.append(p(f"position:absolute;left:{x + 44}px;top:{440 + j * 86}px;font-size:38px;color:{INK};white-space:nowrap", s_, fade(k + 1)))
o.append(caption(800, "ECS Express Mode는 처음부터 오른쪽이에요. 그래서 첫 손님은 빠르고 요금은 늘 나가요.", 3, color=AWS, size=38))
d.save("min", o, "해결은 간단해요. 한 대를 늘 켜 두면 돼요. Cloud Run에서는 배포할 때 min-instances 1을 적어요. 대신 손님이 없어도 요금이 나가요. 그러니 어느 쪽이 맞는지는 서비스마다 달라요. 동아리 모집 페이지처럼 가끔 오는 곳이라면 첫 손님이 몇 초 기다리게 두고 요금을 아껴요. 결제 화면처럼 늦으면 손님이 떠나는 곳이라면 한 대를 켜 둬요. ECS Express Mode는 기본으로 한 대가 켜져 있으니 처음부터 오른쪽이에요. 이 차이가 12강 견적에서 금액으로 보여요.")

# part 4 --------------------------------------------------------------------------------------------------------------
GCMD = "gcloud run deploy cafe-api \\\n  --image asia-northeast3-docker.pkg.dev/프로젝트_ID/cafe/cafe-api:1 \\\n  --region asia-northeast3 \\\n  --set-secrets DSN=cafe-dsn:1,SECRET_KEY=cafe-key:1 \\\n  --allow-unauthenticated"
o = d.page("gcloud", "4. 진짜 배포 명령", "Cloud Run은 이미지, 리전, 비밀 값, 부를 사람을 정해요")
c = Code(96, 200, 1728, GCMD, title="GCP Cloud Run", lang="sh", fs=40, sid="gcloud")
o.append(c.html())
o.append(c.mark(1, 1, "asia-northeast3-docker.pkg.dev/프로젝트_ID/cafe/cafe-api:1", ME))
o.append(c.mark(2, 2, "asia-northeast3", NET))
o.append(c.mark(3, 3, "--set-secrets", DATA))
o.append(c.mark(4, 4, "--allow-unauthenticated", ERR))
y = 200 + c.h + 44
o.append(big(96, y, f'<span style="color:{ME}">이미지 주소</span> 리전 / 프로젝트 / 저장소 / 이름:버전', INK, 1, 38))
o.append(big(96, y + 76, f'<span style="color:{NET}">리전</span> 서울. 손님과 가까운 곳이에요', INK, 2, 38))
o.append(big(96, y + 152, f'<span style="color:{DATA}">비밀 값</span> 금고에서 꺼내 환경 변수로 넣어요. 없으면 5강의 이미지는 안 켜져요', INK, 3, 38))
o.append(big(96, y + 228, f'<span style="color:{ERR}">누구나 부르기</span> 빼면 구글 계정의 권한이 있는 사람만 불러요', INK, 4, 38))
o.append(caption(y + 318, "관리용 API라면 마지막 줄을 빼요.", 5, color=ERR, size=40))
d.save("gcloud", o, "이제 진짜 배포 명령을 읽어요. 계정이 있어야 해서 오늘은 치지 않아요. gcloud run deploy 다음에 서비스 이름을 적고, 이미지 주소를 줘요. 주소는 리전, 프로젝트, 저장소, 이름과 버전 순서예요. 끝의 1은 저장소에 올릴 때 붙이는 버전 번호예요. 리전은 서울이에요. 그다음 줄은 비밀 값이에요. 5강의 이미지는 DSN과 SECRET_KEY가 없으면 켜지지 않게 만들었죠. 비밀 금고에 넣어 둔 값을 환경 변수로 넣어 줘요. 금고는 8강에서 배워요. 마지막 줄이 중요해요. allow-unauthenticated는 로그인하지 않은 사람도 부를 수 있게 열어요. 손님이 보는 서비스라면 필요하지만, 튜토리얼을 따라 붙여 넣다가 관리용 API까지 열어 버리는 일이 많아요. 빼면 구글 계정에 권한이 있는 사람만 부를 수 있어요." + DOCS, part=("p4", "진짜 배포 명령"))

o = d.page("runscr", "4. 진짜 배포 명령", "화면에서 배포해도 이미지, 이름, 리전을 물어요")
s = Pic(HERE, "gcp-run-form", 96, 180, 1020, "GCP · Cloud Run 컨테이너 배포", GCP)
g = Pic(HERE, "gcp-run-config", 1220, 180, 520, "GCP · 처음 구성", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 6, 184, 542, 234, ERR))
o.append(g.box(2, 6, 160, 302, 187, NET))
o.append(g.box(2, 6, 216, 302, 243, NET))
o.append(points(96, 740, 1020, [("처음 리전은 벨기에였어요. 서울로 바꿔요", "asia-northeast3을 고르지 않으면 손님의 요청이 유럽까지 다녀와요.", ERR)], 1, 42, 34))
o.append(caption(912, "쉬는 동안 0대까지 줄고, 컨테이너는 8080번에서 요청을 기다려야 해요.", 2, color=NET, size=34))
d.save("runscr", o, "같은 배포를 콘솔에서 하면 이 화면이에요. 이미지 주소, 서비스 이름, 리전을 물어요. 방금 명령에 적은 것과 같아요. 리전 칸을 봐요. 처음에 벨기에가 골라져 있었어요. 그냥 넘어가면 서울 손님의 요청이 유럽까지 다녀와요. 오른쪽은 아무것도 안 바꿨을 때의 구성이에요. 자동 확장이 0에서 20개까지예요. 3파트에서 본 첫 손님이 기다리는 까닭이 이 0이에요. 포트는 8080이라 컨테이너도 8080번에서 기다려야 해요. 여기까지는 만들기 전이라 요금이 없어요." + SEEN)

o = d.page("rundone", "4. 진짜 배포 명령", "Cloud Run 배포가 끝나면 주소가 하나 나와요")
s = Pic(HERE, "gcp-run-made", 96, 180, 1240, "GCP · 배포가 끝난 화면", GCP)
g = Pic(HERE, "gcp-run-page", 96, 540, 900, "그 주소를 브라우저로 연 화면", GCP)
o += [s.html(), g.html(2)]
o.append(s.box(1, 204, 10, 750, 44, GCP))
o.append(points(1070, 600, 754, [("세 줄이 모두 완료됨이에요", "서비스를 만들고, 버전을 만들고, 손님을 그 버전으로 보내요.", OK), ("주소를 알면 누구나 열어요", "누구나 부르게 열었기 때문이에요. 관리용이면 열지 않아요.", ERR)], 2, 42, 34, 40))
d.save("rundone", o, "연습용 프로젝트에서 진짜로 배포해 봤어요. 우리 카페 API 대신 구글이 연습용으로 주는 이미지를 넣었어요. 서비스 생성, 버전 생성, 트래픽 라우팅이 차례로 완료되고 https로 시작하는 주소가 나와요. 도메인도 인증서도 따로 안 만들었는데 바로 열려요. 아래가 그 주소를 연 화면이에요. 회색은 프로젝트 번호와 ID라서 가렸어요. 버전은 앞에서 본 gcloud 명령으로 다시 배포할 때마다 하나씩 늘어요. 문제가 생기면 앞 버전으로 손님을 돌려보낼 수 있어요." + SEEN2)

ACMD = """aws ecs create-express-gateway-service \\
  --service-name cafe-api \\
  --primary-container \\
    '{"image":"계정번호.dkr.ecr.ap-northeast-2.amazonaws.com/cafe-api:1","containerPort":8000}' \\
  --execution-role-arn arn:aws:iam::계정번호:role/ecsTaskExecutionRole \\
  --infrastructure-role-arn arn:aws:iam::계정번호:role/ecsInfrastructureRoleForExpressServices \\
  --health-check-path /"""
o = d.page("aws", "4. 진짜 배포 명령", "ECS는 역할 두 개와 살아 있는지 물어볼 주소도 적어요")
c = Code(96, 200, 1728, ACMD, title="AWS ECS Express Mode", lang="sh", fs=25, sid="aws", lh=1.6)
o.append(c.html())
o.append(c.mark(1, 3, "계정번호.dkr.ecr.ap-northeast-2.amazonaws.com/cafe-api:1", ME))
o.append(c.mark(2, 4, "--execution-role-arn", AWS))
o.append(c.mark(2, 5, "--infrastructure-role-arn", AWS))
o.append(c.mark(3, 6, "--health-check-path /", NET))
y = 200 + c.h + 46
o.append(big(96, y, f'<span style="color:{AWS}">역할 두 개</span> 이미지와 비밀 값을 가져올 권한, 로드 밸런서를 만들 권한을 ECS에 빌려줘요', INK, 2, 36))
o.append(big(96, y + 78, f'<span style="color:{NET}">살아 있는지 묻는 주소</span> ECS가 여기를 불러서 200이 오면 살아 있다고 봐요', INK, 3, 36))
o.append(big(96, y + 156, f'<span style="color:{DATA}">비밀 값</span> primary-container의 중괄호 안에 secrets로 더 적어요', INK, 4, 36))
o.append(caption(y + 256, "로그인이나 데이터베이스가 필요한 주소를 적으면, 멀쩡한 서버도 계속 다시 켜요.", 5, color=ERR, size=38))
d.save("aws", o, "같은 일을 ECS Express Mode에서 하면 이래요. 길어 보이지만 이미지 주소와 이름은 방금과 같아요. 다른 것은 두 가지예요. 하나는 역할 두 개예요. 1강에서 AWS의 역할은 잠깐 빌려 쓰는 신분이라고 했죠. 첫째 역할은 저장소의 이미지와 금고의 비밀 값을 가져올 권한, 둘째 역할은 로드 밸런서를 만들 권한이에요. 내가 할 일을 ECS가 대신하니까 그 권한을 빌려주는 거예요. 다른 하나는 health check path예요. ECS는 정한 주소를 계속 불러 보고 200이 오면 살아 있다고 봐요. 여기에 로그인이 필요한 주소를 적으면 401이 돌아가고, ECS는 멀쩡한 서버를 죽었다고 생각해서 계속 다시 켜요. 배포가 안 끝날 때 자주 보는 까닭이에요. FastAPI 19강의 /health처럼 데이터베이스까지 확인하는 주소도 적지 마세요. 데이터베이스가 멈추면 앱 서버는 멀쩡한데도 ECS가 계속 새것으로 바꿔요. 여기에는 서버만 확인하는 /를 적고, /health는 담당자에게 알리는 알람에 써요. 비밀 값도 줘야 해요. 화면에는 길어서 뺐고, 교안의 명령에는 secrets까지 적혀 있어요. 비밀 값을 꺼낼 권한은 기본 정책에 없어서 첫째 역할에 직접 더해요." + DOCS)

o = d.page("ecsscr", "4. 진짜 배포 명령", "ECS 화면에서는 역할 두 개를 새로 만들 수 있어요")
s = Pic(HERE, "aws-ecs", 96, 180, 1180, "AWS · ECS Express Mode", AWS)
o.append(s.html())
o.append(s.box(1, 4, 194, 526, 298, AWS))
o.append(s.box(2, 4, 302, 664, 395, AWS))
o.append(points(1330, 260, 494, [("Task execution role", "이미지와 비밀 값을 가져올 권한이에요.", AWS), ("Infrastructure role", "로드 밸런서를 만들 권한이에요.", AWS), ("CPU는 x86_64", "5강처럼 linux/amd64로 만든 이미지를 넣어요.", INK)], 1, 40, 34, 52))
d.save("ecsscr", o, "ECS Express Mode를 콘솔에서 열면 이 화면이에요. 맨 위에 이미지 주소가 있고, 아래에 역할 두 개가 있어요. 방금 명령에서 본 그 두 역할이에요. Task execution role은 이미지를 가져오는 권한, Infrastructure role은 로드 밸런서를 만드는 권한이에요. 콘솔에서는 새 역할 만들기를 고르면 이름까지 알아서 지어 줘요. CPU 종류는 x86_64가 기본이에요. 이대로 두고 맥에서 만든 ARM 이미지를 넣으면 안 켜지니 5강에서 배운 대로 amd64로 만들어요." + SEEN)

o = d.page("ecsdone", "4. 진짜 배포 명령", "ECS는 명령 하나로 열다섯 가지를 만들었어요")
s = Pic(HERE, "aws-ecs-made", 96, 180, 900, "AWS · 배포한 서비스의 Resources", AWS)
o.append(s.html())
o.append(s.box(1, 4, 437, 830, 475, ERR))
o.append(points(1080, 250, 744, [("돈은 로드 밸런서에서도 나가요", "손님이 없어도 켜 둔 시간만큼 붙어요.", ERR), ("지운 뒤에도 남는 것이 있어요", "클러스터, 작업 정의, 로그 그룹, 역할은 따로 지웠어요.", INK), ("첫 배포는 거절될 수 있어요", "ECS를 처음 쓰는 계정이었어요. 같은 명령을 다시 치니 됐어요.", AWS)], 1, 42, 34, 56))
d.save("ecsdone", o, "AWS에서도 진짜로 배포해 봤어요. 여기서도 카페 API 대신 연습용 공개 이미지를 넣었어요. 배포 명령 하나로 만들어진 것이 열다섯 가지예요. 마지막 한 줄은 화면 아래에 있어서 안 보여요. 우리가 부탁한 서비스 말고도 로드 밸런서, 보안 그룹 두 개, 인증서, 로그 그룹, 경보가 같이 생겼어요. Cloud Run에서는 안 보이던 것들이 여기서는 내 계정에 그대로 보여요. 그래서 끝낼 때도 다르게 챙겨요. 빨간 상자의 로드 밸런서는 손님이 없어도 시간마다 요금이 붙어요. 늘 켜져 있는 컨테이너 한 대도 같아요. 서비스를 지우니 로드 밸런서는 몇 분 뒤에 같이 없어졌어요. 클러스터와 작업 정의, 로그 그룹, 역할은 남아서 하나씩 지웠어요. 하나 더 있어요. ECS를 처음 쓰는 계정에서는 첫 명령이 역할을 못 쓴다는 오류로 끝났어요. ECS가 쓸 역할이 그때 막 만들어진 거라, 잠시 뒤 같은 명령을 다시 치니 됐어요." + SEEN2)

o = d.page("regscr", "4. 진짜 배포 명령", "이미지를 두는 곳은 ECR과 Artifact Registry예요")
s = Pic(HERE, "aws-ecr", 96, 180, 840, "AWS · ECR의 Create private repository", AWS)
g = Pic(HERE, "gcp-artifact", 984, 180, 840, "GCP · Artifact Registry의 저장소 만들기", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 12, 80, 366, 114, ERR))
o.append(g.box(2, 6, 56, 526, 106, GCP))
o.append(caption(836, "ECR 주소의 맨 앞은 내 계정 번호예요. 질문 글에 화면을 올릴 때 가려요.", 1, color=ERR, size=36))
o.append(caption(900, "Artifact Registry는 Docker 말고 다른 꾸러미도 담아서 형식부터 골라요.", 2, size=36))
d.save("regscr", o, "배포 명령에 적은 이미지 주소가 어디서 나오는지 봐요. 왼쪽은 AWS의 이미지 저장소 ECR이에요. 저장소 이름 앞에 붙은 긴 주소가 있죠. 회색으로 가린 맨 앞자리가 계정 번호예요. 비밀번호는 아니지만 아무 데나 올릴 것도 아니라서, 질문 글에 화면을 올릴 때는 가려요. 오른쪽은 GCP의 Artifact Registry예요. Docker 이미지 말고도 파이썬이나 npm 꾸러미를 담을 수 있어서 형식을 먼저 골라요. 그 아래에서 리전을 정하는데, 배포할 곳과 같은 리전으로 해요." + SEEN)

o = d.page("match", "4. 진짜 배포 명령", "길이는 달라도 정하는 것은 거의 같아요")
M = [["이미지", '--primary-container', "--image"], ["앱이 듣는 포트", "containerPort", "PORT로 알려 줘요"], ["리전", "aws 프로필의 region", "--region"], ["누가 부를 수 있나", "앱이나 로드 밸런서에서", "--allow-unauthenticated"],
     ["빌려줄 권한", "역할 두 개", "적지 않아도 돼요"]]
o.append(table(96, 210, 1728, [("정할 것", 440), ("AWS ECS Express Mode", 660), ("GCP Cloud Run", 628)], M, fs=36, rowh=118, attrs=STAGGER(1, 80),
               colors={(r, 1): AWS for r in range(5)} | {(r, 2): GCP for r in range(5)}))
o.append(caption(940, "끝나면 서비스를 지우고, AWS에서는 로드 밸런서까지 없어졌는지 봐요.", 2, color=ERR, size=38))
d.save("match", o, "두 명령에서 짝이 되는 곳을 나란히 놓았어요. 이미지는 둘 다 줘요. 포트는 AWS에서는 containerPort로 내가 알려 주고, Cloud Run에서는 거꾸로 PORT라는 환경 변수로 나에게 알려 줘요. 리전은 AWS에서는 3강에서 만든 프로필에 들어 있어서 명령에 안 보여요. 누가 부를 수 있는지는 Cloud Run만 배포 명령에서 정해요. 역할은 AWS에서만 직접 적어요. 배포를 해 봤다면 끝낼 때도 챙겨요. 서비스를 지우고, AWS에서는 같이 생긴 로드 밸런서까지 없어졌는지 목록을 다시 조회해요. 2강에서 정한 네 줄이에요.")

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("choose", "5. 무엇을 고르나요", "손님이 오는 모양과 이미 쓰는 곳을 보고 골라요")
CH = [("손님이 가끔 와요", "Cloud Run", "0대로 줄어서 쉬는 동안 요금이 없어요", GCP), ("회사가 AWS를 써요", "ECS Express Mode", "권한과 네트워크가 이미 있어요", AWS),
      ("Next.js 화면만 올려요", "Vercel", "Next.js 과목에서 배운 방법으로 충분해요", INK), ("운영체제까지 만져야 해요", "가상 컴퓨터", "3강과 4강에서 배운 방법이에요", DATA)]
for k, (a_, b_, s_, c_) in enumerate(CH):
    y = 215 + k * 172
    if k:
        o.append(f'<div style="position:absolute;left:96px;top:{y - 24}px;width:1728px;height:2px;background:{LINE}"></div>')
    o.append(big(96, y + 24, a_, INK, k + 1, 42, attrs=DIM("ch")))
    o.append(big(760, y, b_, c_, k + 1, 48, attrs=DIM("ch")))
    o.append(p(f"position:absolute;left:760px;top:{y + 72}px;font-size:34px;color:{SUB};white-space:nowrap", s_, rise(k + 1) + DIM("ch")))
o.append(caption(920, "앱 코드는 어느 쪽이든 같아요. 이미지로 묶어 두면 나중에 옮길 수 있어요.", 5, size=38))
d.save("choose", o, "그럼 무엇을 고를까요. 손님이 가끔 온다면 Cloud Run이에요. 쉬는 동안 0대로 줄어서 요금이 없어요. 회사가 이미 AWS를 쓴다면 ECS Express Mode예요. 권한과 네트워크, 청구서가 이미 거기 있으니까요. Next.js 화면만 올린다면 Next.js 과목에서 배운 Vercel로 충분해요. 운영체제에 프로그램을 직접 깔아야 한다면 3강의 가상 컴퓨터예요. 한 가지 좋은 점은, 이미지로 묶어 두면 앱 코드를 거의 안 고치고 옮길 수 있다는 거예요. 그래서 처음부터 완벽하게 고르려고 애쓰지 않아도 돼요.", part=("p5", "무엇을 고르나요"))

o = d.page("lambda", "5. 무엇을 고르나요", "Lambda는 짧고 가끔 도는 일 하나에 맞아요")
LB = [("맞는 일", OK, ["올라온 사진을 작게 줄이기", "매일 밤 한 번 오래된 예약 지우기"]), ("컨테이너가 편한 일", OR, ["주소가 여러 개인 웹 API", "켜질 때 큰 파일을 읽는 앱"])]
for k, (h_, c_, L_) in enumerate(LB):
    x = 96 + k * 884
    o.append(p(f"position:absolute;left:{x}px;top:230px;font-size:52px;font-weight:900;color:{c_}", h_, rise(k + 1)))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:{x}px;top:320px;width:780px;height:6px;background:{c_}"></div>')
    for j, s_ in enumerate(L_):
        o.append(p(f"position:absolute;left:{x}px;top:{380 + j * 120}px;font-size:46px;color:{INK};white-space:nowrap", s_, rise(k + 1) + DELAY(120 * (j + 1))))
o.append(note(96, 720, 1728, f'<b style="color:{AWS}">AWS</b> Lambda &#160;·&#160; <b style="color:{GCP}">GCP</b> Cloud Run functions', INK, 44, rise(3)))
o.append(caption(840, "2026년 10월에 웹 서버를 그대로 올리는 Lambda Web Functions가 나왔어요. 나올 때는 Node.js만 됐어요.", 4, size=34))
d.save("lambda", o, "1강 표에 함수 하나만 실행하는 칸이 있었어요. AWS는 Lambda, GCP는 Cloud Run functions예요. 서버를 켜 두지 않고 일이 생길 때만 함수 하나를 실행해요. 사진이 올라오면 작게 줄이기, 매일 밤 한 번 정리하기처럼 짧고 가끔 도는 일에 잘 맞아요. 우리 카페 API처럼 주소가 여러 개인 웹 서버는 컨테이너가 편해요. 이미 만든 앱을 고치지 않고 그대로 올리니까요. 2026년 10월에 AWS가 웹 서버를 그대로 올리는 Lambda Web Functions를 내놨지만, 나올 때는 Node.js만 됐어요. 이런 소식은 자주 바뀌니 쓰기 전에 공식 문서를 봐요.")

# part 6 --------------------------------------------------------------------------------------------------------------
o = d.page("ask", "6. 에이전트에게 점검 맡기기", "배포는 맡기지 않고, 배포 전 점검만 맡겨요")
for k, (h_, s_, c_, m_) in enumerate((("배포하기", "손님이 보는 화면이 바뀌고 요금이 생겨요", ERR, "사람이 해요"), ("코드 읽고 문제 찾기", "읽기만 하니 바뀌는 것이 없어요", OK, "맡겨요"))):
    y = 215 + k * 150
    o.append(big(96, y, h_, INK, k + 1, 48))
    o.append(p(f"position:absolute;left:96px;top:{y + 68}px;font-size:34px;color:{SUB}", s_, rise(k + 1)))
    o.append(p(f"position:absolute;left:1300px;top:{y + 14}px;width:524px;text-align:right;font-size:52px;font-weight:900;color:{c_}", m_, fade(k + 1)))
rows = [("cmd", 'claude -p "visits.py를 읽고, 서버가 여러 대로 늘거나 다시 켜지면 틀어지는 값을 찾아 줄 번호와 함께 알려 주세요." \\'),
        ("cmd2", "  --model qwen3-4b-32k --tools Read --allowedTools Read \\"), ("cmd2", "  --output-format stream-json --verbose | uv run show_run.py")]
t = Term(96, 545, 1728, [r for r in flow(rows[:1], 1728, 30)] + rows[1:], fs=30, title="터미널", sid="ask")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(4, None, "--tools Read --allowedTools Read", AGENT))
o.append(caption(545 + t.h + 36, "답을 보기 전에 나부터 적어 봐요. visits.py에서 틀어지는 값은 몇 번 줄에 있나요?", 5, size=38))
d.save("ask", o, "배포 명령을 에이전트가 직접 치게 하지 않아요. 배포는 손님이 보는 화면을 바꾸고 요금을 만들어요. 되돌리기도 번거로워요. 대신 배포하기 전에 코드를 읽고 문제를 찾는 일을 맡겨요. 도구는 Read 하나만 열었어요. 파일을 고치지도, 명령을 치지도 못해요. 방금 우리가 겪은 문제를 에이전트도 코드만 읽고 찾을 수 있을까요? 답을 보기 전에 여러분이 먼저 적어 봐요. 틀어지는 값이 무엇이고 몇 번 줄인가요? 내 답이 있어야 에이전트의 답이 맞는지 알 수 있어요.", part=("p6", "에이전트에게 점검 맡기기"))

A = O("agent").split("\n")
a1 = next(l for l in A if "중복되어 증가" in l)
a2 = next(l for l in A if "메모리에만 관리" in l)
o = d.page("answer", "6. 에이전트에게 점검 맡기기", "그럴듯한 답인데 두 문장이 모두 틀렸어요")
rows = [("dim", A[0]), ("out", '[도구] Read {"file_path": "…/visits.py"}'), ("dim", "…"), ("out", a1), ("dim", "…"), ("out", a2), ("dim", "…"), ("dim", A[-1])]
t = term(rows, max_h=690, hi=40, title="Claude Code와 qwen3 4B · 긴 답에서 두 문장만 옮겼어요", keep=["동일한 `visits.txt` 파일을", "메모리에만 관리**하고,"], sid="answer")
o.append(t.html())
o.append(t.mark(2, None, "동일한 `visits.txt` 파일을", ERR))
o.append(t.mark(3, None, "메모리에만 관리", ERR))
o.append(caption(200 + t.h + 40, "2파트의 화면 두 개로 이 문장이 틀렸다는 것을 보일 수 있어요. 어느 화면일까요?", 4, size=38))
d.save("answer", o, "세 번 돌린 가운데 세 번째 답이에요. 아주 길어서 두 문장만 옮겼어요. 첫 문장은 각 서버가 같은 visits.txt 파일을 읽고 늘리니까 횟수가 중복되어 늘어난대요. 둘째 문장은 고치는 방법으로 횟수를 메모리에만 두래요. 말투는 자신 있고, 처음 보는 사람은 고개를 끄덕일 거예요. 그런데 둘 다 틀렸어요. 우리는 이미 직접 돌려 봤으니 증거가 있어요. 2파트의 어느 화면이 이 문장을 반박할까요? 앞으로 넘겨서 찾아봐요. Claude Code에 로컬 모델을 붙여 받은 결과이고, 다른 모델이라면 답이 다를 수 있어요.")

o = d.page("check", "6. 에이전트에게 점검 맡기기", "직접 돌려 본 결과가 에이전트의 답을 가려내요")
CK = [("\"같은 파일을 읽는다\"", "302a는 5, 02d4는 2였어요. 파일도 따로예요", "세 대로 늘린 화면"), ("\"메모리에만 둔다\"", "다시 켰더니 메모리도 1로 돌아갔어요", "다시 켠 화면")]
for k, (q_, a_, w_) in enumerate(CK):
    y = 215 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:44px;font-weight:900;color:{AGENT}", q_, rise(k + 1)))
    o.append(p(f"position:absolute;left:760px;top:{y}px;font-size:42px;font-weight:700;color:{INK};white-space:nowrap", a_, rise(k + 1)))
    o.append(p(f"position:absolute;left:760px;top:{y + 66}px;font-size:32px;color:{SUB}", w_, rise(k + 1)))
c = Code(96, 610, 1130, "    count += 1\n    saved = int(BOX.read_text()) + 1 if BOX.exists() else 1", title="visits.py 15~16번 줄", lang="py", fs=30, sid="check")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(4, 0, "count", ERR))
o.append(c.mark(4, 1, "saved", ERR))
o.append(big(1280, 640, "틀어지는 값은", INK, 4, 42))
o.append(big(1280, 704, "count와 saved 두 개", ERR, 4, 46))
o.append(caption(880, "세 번 모두 16번 줄은 짚었지만, count까지 줄 번호로 짚은 것은 한 번이었어요.", 5, size=38))
d.save("check", o, "첫 문장은 세 대로 늘린 화면이 반박해요. 302a의 파일은 5인데 02d4의 파일은 2였어요. 같은 파일이라면 숫자가 같았겠죠. 둘째 문장은 다시 켠 화면이 반박해요. 메모리도 1로 돌아갔어요. 정답은 15번 줄의 count와 16번 줄의 saved, 두 개예요. 세 번 돌렸을 때 16번 줄은 세 번 모두 짚었지만, count까지 줄 번호로 짚은 것은 한 번이었어요. 그러니 에이전트의 점검은 볼 곳을 좁혀 주는 데까지만 써요. 맞는지는 scale app=3으로 직접 돌려서 확인해요. 명령 한 줄이면 되는 확인이에요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["Container failed to start", "PORT에서 안 듣거나 비밀 값이 없어요", "기록을 보고 PORT와 환경 변수를 봐요"], ["exec format error", "이미지의 CPU 종류가 달라요", "--platform linux/amd64로 다시 만들어요"],
           ["켜졌다 꺼지기를 되풀이해요", "묻는 주소가 200을 안 줘요", "로그인 없이 답하는 주소로 바꿔요"], ["새로고침하면 로그인이 풀려요", "로그인이 한 서버의 메모리에 있어요", "토큰이나 데이터베이스로 옮겨요"]],
          "배포에서 가장 많이 만나는 네 가지예요. 첫 줄은 Cloud Run이 컨테이너를 켰는데 정한 포트에서 답이 없을 때 나와요. 까닭은 두 가지예요. 정한 포트에서 안 듣거나, DSN 같은 값을 안 줘서 앱이 켜지다 멈춘 거예요. 기록을 열면 어느 쪽인지 나와요. 둘째 줄은 Apple 칩 Mac에서 만든 이미지를 그대로 올렸을 때예요. 셋째 줄은 health check 주소를 의심해요. 넷째 줄은 오늘 내내 본 문제예요. 한 대일 때는 안 보이다가 서버가 늘어나는 날 나타나요.",
          cols=(("메시지·증상", 600), ("원인", 560), ("해결", 568)), fs=30, rowh=140)
d.recap([("여러 대로 늘려 볼 때", "--scale", "docker compose up -d --scale app=3", ME), ("값을 둘 곳을 정할 때", "서버 밖", "데이터베이스, 객체 저장소, 토큰", DATA), ("첫 답이 늦을 때", "한 대 켜 두기", "gcloud run deploy … --min-instances 1", GCP),
         ("손님이 가끔 올 때", "Cloud Run", "gcloud run deploy 이름 --image 이미지", GCP), ("회사가 AWS를 쓸 때", "ECS Express Mode", "aws ecs create-express-gateway-service", AWS), ("배포하기 전에", "읽기만 하는 점검", "claude -p … --tools Read", AGENT)],
        "다음 강의에서는 서버 밖에 둘 곳을 만들어요. 파일은 S3와 Cloud Storage에, 주문은 관리형 데이터베이스에 맡겨요.",
        "오늘 쓴 것을 언제 쓰는지로 모았어요. 배포하기 전에 세 대로 늘려 보면 어긋나는 값이 바로 보여요. 남아야 하는 값은 서버 밖에 두고, 첫 답이 늦으면 한 대를 켜 둘지 요금과 견줘서 정해요. 고르는 것은 손님이 오는 모양과 회사가 쓰는 곳이에요. 다음 강의에서는 오늘 서버 밖에 두자고 한 값들을 실제로 옮겨 봐요.")
d.cheatsheet("컨테이너로 배포하기 한 장", ("명령", ME, [("--scale app=3", "같은 서버를 세 대로 늘려요"), ("--force-recreate", "서버를 새로 만들어 켜요"), ("gcloud run deploy", "Cloud Run에 배포해요"), ("--min-instances 1", "한 대를 늘 켜 둬요"),
                                              ("aws ecs create-…", "ECS Express Mode에 배포해요"), ("--health-check-path", "살아 있는지 물어볼 주소")]),
             ("약속과 낱말", NET, [("0.0.0.0", "컨테이너 밖에서도 들려요"), ("PORT", "Cloud Run이 알려 주는 포트 번호"), ("콜드 스타트", "꺼진 서버가 켜질 때까지 첫 손님이 기다려요"), ("로드 밸런서", "요청을 여러 서버로 나눠요"),
                             ("서버 안의 값", "언제든 사라지고 서버마다 달라요"), ("서버 밖의 값", "데이터베이스, 객체 저장소")]),
             "왼쪽은 오늘 나온 명령이에요. aws ecs create 다음의 이름은 create-express-gateway-service예요. 길어서 줄였어요. 오른쪽은 약속과 낱말이에요. 한 줄만 기억한다면 서버 안의 값은 언제든 사라진다는 거예요. 새 기능을 만들 때마다 이 값을 어디에 두는지 물어봐요.", kw=(340, 330))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "contract"), ("Activity", ERR, "서버가 여러 대로 늘면", "code", "where"), ("Search", NET, "첫 손님은 기다려요", "cold", "min"), ("Cloud", GCP, "진짜 배포 명령", "gcloud", "match"),
         ("Settings", AWS, "무엇을 고르나요", "choose", "lambda"), ("Chat", AGENT, "에이전트에게 점검 맡기기", "ask", "check")]
d.finish(["cover", "toc", "hook", "give", "contract", "code", "one", "three", "restart", "where", "cold", "min", "gcloud", "runscr", "rundone", "aws", "ecsscr", "ecsdone", "regscr", "match", "choose", "lambda", "ask", "answer", "check", "trouble", "recap", "cheatsheet"], PARTS,
         "1파트에서 왔다 갔다 하는 방문 횟수와 컨테이너 서비스가 해 주는 일을 봐요. 2파트에서 서버를 세 대로 늘리고 다시 켜면서 까닭을 찾아요. 3파트는 첫 손님이 기다리는 시간을 재요. 4파트에서 두 회사의 배포 명령을 나란히 읽고, 5파트에서 골라요. 6파트는 배포 전 점검을 에이전트에게 맡기고, 그 답을 우리가 돌려 본 결과로 확인해요.")
