"""Generates every slide of "앱을 이미지로 묶기" (AWS와 GCP 5강) and slides/deck.json.

Story: the cafe API runs on my computer only because uv, Python, the packages, the database and the .env are all there.
Part 1 shows what the other computer lacks and which Dockerfile line runs when. Part 2 builds the shortest image and finds
that nobody outside can reach it (127.0.0.1 inside a container). Part 3 finds the password inside the image, keeps it out,
and gives the values at start with compose. Part 4 turns a 4.6 second rebuild into 0.3 seconds by copying the list first.
Part 5 checks the port, the CPU and the registry before the cloud. Part 6 lets an agent write the Dockerfile and checks it.

Real output: tools/demo.py (196-01..14, Docker 29.10.2, Compose 5.8.1, linux/amd64), the agent's file (196-15) and the
failed build of a run without rules (196-16), Claude Code 2.1.358 with qwen3-4b-32k, all on 2026-12-28. ECR, Artifact
Registry, PORT and linux/amd64 on Cloud Run come from the official documents listed in the README.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the Dockerfile, the terminal, or one drawing of the container
2. labels sit on the thing (the address in the log, .env in the file list, the CACHED lines)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all of lessons 1~12 (tools/clouddeck.py): AWS orange, GCP blue, my computer teal, network purple,
   correct green, leaks and errors red, the agent magenta, files slate
5. a comparison changes one thing (dev and run, the image with and without .env, the same edit with two copy orders)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "앱을 이미지로 묶기", 5)
O = lambda k: read_out(HERE, k)  # noqa: E731
RUNN = " 출력은 Docker 29.10.2로 실제로 받은 결과예요. 걸린 시간과 이미지 ID는 컴퓨터마다 달라요."
RUNA = " Claude Code 2.1.358을 qwen3 4B 로컬 모델로 돌려 실제로 받은 결과예요."
P1, P2, P3, P4, P5, P6 = "1. 들어가기", "2. 첫 이미지", "3. 비밀 값과 데이터베이스", "4. 빠르게 다시 만들기", "5. 올리기 전에", "6. 에이전트에게 맡기면"
FIRST = 'FROM astral/uv:python3.15-trixie-slim\nWORKDIR /app\nCOPY . .\nRUN uv sync --locked --no-dev\nCMD ["uv", "run", "--no-dev", "fastapi", "dev", "main.py"]'


def big(rows, w, room, top=46, keep=(), low=20):
    """The largest font at which the rows, broken at spaces, stay inside room px. Returns (rows, fs)."""
    for fs in range(top - top % 5, low - 1, -5):  # multiples of 5: a mono letter is a whole number of px, so marks sit exactly
        r = flow(rows, w, fs, keep)
        if 52 + 16 + len(r) * fs * 1.5 + 18 <= room and all(tw(("$ " if k == "cmd" else "") + t, fs) <= w - 52 for k, t in r):
            return r, fs
    raise ValueError("rows do not fit")


def term(sid, rows, y=200, room=640, title="터미널", keep=(), x=96, w=1728, top=46):
    """A terminal as large as its text allows; the rows spread (line height up to 1.8) to fill the room."""
    r, fs = big(rows, w, room, top, keep)
    return Term(x, y, w, r, fs=fs, title=title, sid=sid, lh=max(1.5, min(1.8, (room - 86) / (len(r) * fs))))


def below(t, gap=46):
    return t.top + t.h + gap


def build_rows(k, want):
    """The numbered steps of a recorded build. The run of blanks before the seconds is shortened (README does the same)."""
    rows = []
    for l in O(k).split("\n"):
        l = re.sub(r"\s{2,}(\d+\.\d+s)$", r"    \1", re.sub(r"\s{2,}docker:default$", "", l))
        if l.startswith("$ "):
            rows.append(("cmd", l[2:]))
        elif any(w in l for w in want):
            rows.append(("ok" if "CACHED" in l else "out", l.strip() if l.startswith("[+]") else l))
    return rows


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (name, col) in enumerate((("main.py", "#5FD3D9"), ("fastapi, psycopg", "#A9C1DA"), ("python 3.15, uv", "#A9C1DA"), ("리눅스", "#A9C1DA"))):
    art.append(f'<div{rise(1)}{DELAY((3 - k) * 110)} style="position:absolute;left:1180px;top:{300 + k * 112}px;width:560px;height:96px;box-sizing:border-box;border:3px solid {col};'
               f'border-radius:14px;background:#252C3A;display:flex;align-items:center;justify-content:center"><p style="font-family:{MONO};font-size:32px;font-weight:700;color:{col}">{name}</p></div>')
art.append(outline(2, 1150, 270, 620, 500, "#7EE787", 5, 24))
art.append(p(f"position:absolute;left:1150px;top:790px;width:620px;text-align:center;font-family:{MONO};font-size:36px;font-weight:700;color:#7EE787", "cafe-api", fade(2)))
d.cover(["앱을 이미지로", "묶기"], ["카페 API와 실행 환경을 한 덩어리로 묶어서", "어느 컴퓨터에서나 똑같이 켜요"], art,
        "지난 강의에서 서버에 들어가는 법을 배웠어요. 이제 카페 API를 올릴 차례인데, 서버에 들어가 파이썬과 패키지를 하나씩 까는 방법은 쓰지 않을 거예요. 앱과 앱이 도는 환경을 통째로 묶어서 가져가요. 그 덩어리가 이미지예요. 오늘은 Dockerfile 몇 줄로 이미지를 만들고, 만든 뒤에 만나는 문제 네 가지를 하나씩 고쳐요. 밖에서 안 열리고, 비밀번호가 딸려 가고, 데이터베이스를 못 찾고, 고칠 때마다 느려요. 클라우드 계정은 필요 없어요.")

# =====================================================================================================================
# part 1
# =====================================================================================================================
o = d.page("hook", P1, "내 컴퓨터에서는 되는데 새 서버에는 아무것도 없어요")
HAVE = [("카페 API 코드", "main.py 외"), ("uv와 파이썬", "3.15"), ("패키지", "uv.lock"), ("데이터베이스", "my-pg"), ("비밀 값", ".env")]
o.append(p(f"position:absolute;left:96px;top:206px;font-size:40px;font-weight:900;color:{ME}", "내 컴퓨터"))
o.append(p(f"position:absolute;left:1204px;top:206px;font-size:40px;font-weight:900;color:{NET}", "새 서버", fade(1)))
o.append(f'<div style="position:absolute;left:96px;top:280px;width:900px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:104px;border-top:2px solid {LINE};display:flex;align-items:center">' + p(f"width:460px;font-size:38px;font-weight:700;color:{INK}", a)
                   + p(f"font-family:{MONO};font-size:34px;color:{ME}", b) + '</div>' for a, b in HAVE) + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:1204px;top:280px;width:620px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:104px;border-top:2px solid {LINE};display:flex;align-items:center">' + p(f"font-size:38px;font-weight:700;color:{ERR}", "없어요") + '</div>' for _ in HAVE) + '</div>')
o.append(caption(850, "앞의 셋은 이미지에 넣고, 뒤의 둘은 켤 때 이어 줘요.", 2, size=38))
o.append(f'<div{WIPE(2)} style="position:absolute;left:60px;top:284px;width:12px;height:304px;border-radius:6px;background:{OK}"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:60px;top:596px;width:12px;height:200px;border-radius:6px;background:{NET}"></div>')
d.save("hook", o, "FastAPI 과목에서 카페 API를 만들었고, 내 컴퓨터에서는 잘 돌아요. 그런데 왜 도는지 세어 보면 다섯 가지가 갖춰져 있어서예요. 코드, uv와 파이썬, 패키지, 켜 둔 데이터베이스, 그리고 .env의 비밀 값이에요. 새 서버에는 하나도 없어요. 손으로 하나씩 깔면 버전이 조금씩 달라지고, 서버가 두 대면 두 번 해야 해요. 그래서 나눠요. 위의 셋은 어디서나 똑같아야 하니 이미지에 넣어요. 아래 둘은 내 컴퓨터와 클라우드에서 달라야 하니 넣지 않고 켤 때 이어 줘요. 오늘 강의는 이 구분 하나를 지켜 가는 이야기예요.", part=("p1", "들어가기"))

o = d.page("when", P1, "다섯 줄 가운데 CMD만 켤 때 실행돼요")
R = [["FROM", "시작할 이미지를 골라요", "만들 때"], ["WORKDIR", "이미지 안에서 일할 폴더를 정해요", "만들 때"], ["COPY", "내 파일을 이미지에 넣어요", "만들 때"],
     ["RUN", "명령을 실행하고 결과를 이미지에 남겨요", "만들 때"], ["CMD", "켤 때 실행할 명령을 적어 둬요", "켤 때"]]
o.append(table(96, 210, 1728, [("줄", 380), ("하는 일", 948), ("언제", 400)], R, fs=36, rowh=112, mono_cols=(0,), attrs=STAGGER(1, 80),
               colors={(r, 0): DATA for r in range(4)} | {(r, 2): DATA for r in range(4)} | {(4, 0): OK, (4, 2): OK}))
o.append(outline(2, 76, 210 + 100 + 112 * 4 + 6, 1768, 104, OK, 5, 14))
o.append(caption(910, "만들 때는 한 번, 켤 때는 컨테이너를 켤 때마다예요.", 2, size=36))
d.save("when", o, "Dockerfile에는 낯선 낱말이 나오지만 오늘 쓰는 것은 다섯 개예요. 가장 중요한 칸은 오른쪽이에요. 위의 넷은 이미지를 만들 때 한 번 실행되고 결과가 이미지에 남아요. CMD는 만들 때 실행되지 않아요. 켤 때 이 명령을 실행하라고 적어 두기만 해요. 질문 하나 할게요. 패키지를 까는 명령은 RUN에 적을까요, CMD에 적을까요? RUN이에요. CMD에 적으면 켤 때마다 다시 깔아요. 반대로 서버를 켜는 명령을 RUN에 적으면 이미지를 만들다가 서버가 켜져서 끝나지 않아요.")

# =====================================================================================================================
# part 2
# =====================================================================================================================
o = d.page("first_file", P2, "다섯 줄이면 카페 API가 이미지가 돼요")
c = Code(96, 200, 1728, FIRST, title="Dockerfile", lang="txt", fs=40, sid="first_file", lh=1.9)
o.append(c.html())
for k, (i, txt, col) in enumerate(((0, "uv와 파이썬 3.15", DATA), (1, "이미지 안의 작업 폴더", DATA), (2, "앞은 내 폴더, 뒤는 /app", ME), (3, "uv.lock 그대로, 개발용은 빼고", DATA))):
    o.append(c.lsp(k + 1, i))
    o.append(c.tag(k + 1, i, txt, col, size=32))
o.append(c.lsp(5, 4))
o.append(lspot_off(6))
o.append(caption(200 + c.h + 50, "파일 이름은 Dockerfile이고 확장자는 없어요.", 6, size=36))
d.save("first_file", o, "가장 짧은 Dockerfile이에요. 첫 줄은 uv와 파이썬이 이미 들어 있는 이미지에서 시작한다는 뜻이에요. 둘째 줄은 이제부터 /app 폴더에서 일하겠다는 거예요. 셋째 줄에는 점이 두 개예요. 앞 점은 내 컴퓨터의 지금 폴더, 뒤 점은 이미지 안의 지금 폴더, 그러니까 /app이에요. 넷째 줄은 패키지를 깔아요. locked는 uv.lock에 적힌 버전 그대로 깔고 맞지 않으면 멈추라는 뜻이고, no dev는 pytest처럼 개발할 때만 쓰는 패키지를 빼요. 마지막 줄은 켤 때 실행할 명령이에요. 지금은 dev로 적었어요. 이 한 낱말이 곧 문제를 만들어요. 미리 말하지 말고 다음 장에서 만나게 해 주세요.", part=("p2", "첫 이미지"))

o = d.page("build", P2, "docker build가 위에서부터 한 줄씩 실행해요")
rows = build_rows("196-01-build", ("CACHED [2/4]", "[3/4]", "[4/4]")) + rows_of(O("196-02-image"))
t = term("build", rows, top=40, room=620)
o.append(t.html())
o.append(t.mark(1, 0, "-t cafe-api", OK))
o.append(t.tag(1, 0, "이름은 cafe-api, 마지막 점은 지금 폴더", OK, size=32))
o.append(t.mark(1, 0, ".", ME))
o.append(t.mark(3, None, "RUN uv sync --locked --no-dev", DATA))
o.append(t.mark(4, None, "386MB", NET))
o.append(caption(below(t), "코드는 작아도 파이썬과 패키지가 들어가서 386MB예요.", 4, size=35))
d.save("build", o, "docker build로 만들어요. t 다음이 이미지 이름이고, 맨 끝의 점은 지금 폴더를 재료로 쓰라는 뜻이에요. 점을 빼먹는 실수가 아주 많아요. 출력에서 대괄호 안의 숫자가 Dockerfile의 줄 순서예요. 넷 가운데 네 번째에서 패키지를 깔아요. CACHED는 지난번에 만든 것을 그대로 썼다는 표시예요. 4파트에서 다시 봐요. 다 만들어지면 이미지 목록에 cafe-api가 보여요. 크기는 386메가바이트예요. 코드는 몇 킬로바이트인데 파이썬과 패키지가 대부분이에요. 화면에는 필요한 줄만 옮기고 줄 끝의 빈칸을 줄였어요." + RUNN)

o = d.page("dev_fail", P2, "서버는 켜졌다는데 밖에서는 안 열려요")
L3 = O("196-03-dev").split("\n")
rows = [("cmd", "docker run -d --name cafe -p 8000:8000 cafe-api")] + rows_of(O("196-03-dev"))
t = term("dev_fail", rows, top=42, room=560)
o.append(t.html())
o.append(t.under(1, None, "Connection reset by peer", ERR))
o.append(t.mark(2, None, "http://127.0.0.1:8000", NET))
o.append(caption(below(t, 56), "-p 8000:8000도 제대로 줬어요. 그러면 무엇이 막았을까요?", 3, size=40))
o.append(note(96, below(t, 56) + 90, 1700, "기록에 답이 있어요. 서버가 듣고 있는 주소를 봐요.", SUB, 34, rise(4)))
d.save("dev_fail", o, "컨테이너를 켜고 불러 봤더니 연결이 끊겼어요. 기록을 보면 서버는 분명히 돌고 있어요. 포트도 8000번을 8000번에 이어 줬어요. 여기서 멈추고 학생들에게 물어봐요. 무엇이 막았을까요? 방화벽이라고 답하는 사람이 많아요. 단서는 기록의 주소예요. 127.0.0.1에서 듣고 있어요. 이 주소는 늘 자기 자신이라는 뜻이에요. 그러면 컨테이너 안에서 자기 자신은 누구일까요? 다음 장에서 그림으로 봐요." + RUNN)

o = d.page("loopback", P2, "컨테이너 안의 127.0.0.1은 컨테이너 자신이에요")
for y, cmd_, addr, col, k, ok in ((230, "fastapi dev", "127.0.0.1", ERR, 1, False), (570, "fastapi run", "0.0.0.0", OK, 2, True)):
    o.append(nbox(96, y + 40, 300, 170, "내 브라우저", ME, order=k, fs=34, mono=False))
    o.append(f'<div{rise(k)} style="position:absolute;left:820px;top:{y}px;width:1004px;height:250px;box-sizing:border-box;border:4px dashed {GRAY};border-radius:24px"></div>')
    o.append(tag(850, y + 34, "컨테이너", GRAY, k, size=26, lead=False))
    o.append(nbox(1340, y + 60, 440, 150, cmd_, col, addr, order=k, fs=36))
    o.append(arrow(410, y + 130, 810 if not ok else 1328, y + 130, col, k, 7, 24, wipe=True))
    o.append(label(610, y + 78, "8000", NET, k, size=30))
    o.append(p(f"position:absolute;left:{850 if not ok else 870}px;top:{y + 158}px;font-size:32px;font-weight:700;color:{col};white-space:nowrap", "안에서 온 요청만 받아요" if not ok else "어디서 온 요청이든 받아요", fade(k)))
o.append(caption(870, "Dockerfile 마지막 줄의 dev를 run으로 바꿔요.", 3, size=40))
d.save("loopback", o, "컨테이너는 자기만의 네트워크를 가진 작은 컴퓨터예요. 그래서 컨테이너 안의 127.0.0.1은 내 컴퓨터가 아니라 그 컨테이너 자신이에요. fastapi dev는 개발용이라 자기 자신에게서 온 요청만 받아요. 내 컴퓨터에서 직접 켤 때는 안전해서 좋았어요. 컨테이너에서는 밖에서 온 요청이 문 앞까지 갔다가 끊겨요. fastapi run은 서비스용이라 0.0.0.0에서 들어요. 어느 쪽에서 온 요청이든 받는다는 뜻이에요. 그러면 인터넷 전체에 열리는 걸까요? 아니에요. 밖으로 이어지는 문은 여전히 docker run의 p 옵션과 클라우드의 설정이 정해요. 고칠 것은 마지막 줄의 낱말 하나예요.")

o = d.page("run_ok", P2, "낱말 하나를 바꾸자 첫 주소가 답해요")
b_ = f'"fastapi", <span style="color:{ERR}">"dev"</span>, "main.py"'
a_ = f'"fastapi", <span{MARK(1)} style="color:{OK};background:rgba(31,138,76,.16);padding:0 8px;border-radius:8px">"run"</span>, "main.py"'
o.append(p(f"position:absolute;left:96px;top:210px;font-family:{MONO};font-size:44px;font-weight:700;color:{SUB};text-decoration:line-through", b_))
o.append(p(f"position:absolute;left:96px;top:290px;font-family:{MONO};font-size:44px;font-weight:700;color:{INK}", a_))
rows = [("cmd", "docker build -t cafe-api ."), ("cmd", "docker rm -f cafe"), ("cmd", "docker run -d --name cafe -p 8000:8000 cafe-api")] + rows_of(O("196-04-run").replace("curl -s", "curl"))
t = term("run_ok", rows, y=390, top=38, room=470)
o.append(f'<div{rise(2)}>{t.html()}</div>')
o.append(t.mark(3, None, '{"message":"우리 카페 API예요"}', OK))
o.append(t.mark(3, None, "http://0.0.0.0:8000", OK))
o.append(caption(below(t, 36), "Dockerfile을 고쳤으면 이미지를 다시 만들고 컨테이너도 새로 켜요.", 4, size=35))
d.save("run_ok", o, "dev를 run으로 바꿨어요. 여기서 많이 하는 실수가 Dockerfile만 고치고 컨테이너를 다시 켜는 거예요. 컨테이너는 이미 만들어진 이미지로 켜지니 아무것도 안 바뀌어요. 다시 만들고, 옛 컨테이너를 지우고, 새로 켜요. 이번에는 우리 카페 API예요가 돌아왔고, 기록의 주소도 0.0.0.0이에요. 첫 문제를 고쳤어요. 이제 메뉴를 불러 볼까요?" + RUNN)

# =====================================================================================================================
# part 3
# =====================================================================================================================
o = d.page("db_err", P3, "메뉴를 부르니 데이터베이스를 못 찾아요")
rows = rows_of(O("196-05-db").replace("curl -s", "curl"))
t = term("db_err", rows, top=40, room=520, keep=['"127.0.0.1", port 5432'])
o.append(t.html())
o.append(t.mark(1, None, '"127.0.0.1", port 5432', ERR))
o.append(caption(below(t, 50), "또 127.0.0.1이에요. DSN의 localhost가 컨테이너 자신을 가리켜요.", 2, size=38))
o.append(p(f"position:absolute;left:96px;top:{below(t, 140)}px;font-family:{MONO};font-size:40px;font-weight:700;color:{INK};white-space:pre", f'DSN="host=<span style="color:{ERR}">localhost</span> port=5432 …"', rise(3)))
o.append(tag(1010, below(t, 140) + 30, "그런데 이 값은 어떻게 이미지에 들어갔을까요?", ERR, 4, size=32))
d.save("db_err", o, "첫 주소는 답하는데 메뉴를 부르면 500이에요. 기록을 보면 127.0.0.1의 5432번에 연결하지 못했다고 해요. 앞 장과 같은 까닭이에요. DSN에 host가 localhost라고 적혀 있으니, 앱은 컨테이너 안에서 PostgreSQL을 찾아요. 거기에는 없어요. 내 컴퓨터에 my-pg가 켜져 있어도 결과는 같아요. 그런데 이상한 점이 하나 있어요. 우리는 docker run에 DSN을 준 적이 없어요. 앱은 이 값을 어디서 읽었을까요? 학생들이 먼저 말하게 기다려 봐요. 화면에는 기록에서 필요한 두 줄만 옮겼어요." + RUNN, part=("p3", "비밀 값과 데이터베이스"))

o = d.page("secret", P3, "COPY . .가 비밀번호 파일까지 넣었어요")
t = term("secret", rows_of(O("196-07-secret")), top=42, room=460)
o.append(t.html())
o.append(t.mark(1, None, "password=cafe1234", ERR))
o.append(t.mark(1, None, "여러분이_만든_64글자", ERR))
o.append(caption(below(t, 50), "이미지를 받은 사람은 누구나 이 한 줄로 읽어요.", 2, size=40))
o.append(note(96, below(t, 50) + 90, 1700, f'<b style="font-family:{MONO}">.gitignore</b>에 적어 둔 것은 소용없어요. Docker는 <b style="font-family:{MONO};color:{OK}">.dockerignore</b>를 봐요.', INK, 36, rise(3)))
o.append(note(96, below(t, 50) + 170, 1700, "이미 저장소에 올렸다면 비밀번호와 키부터 바꿔요. 옛 이미지가 남아 있어요.", ERR, 34, rise(4)))
d.save("secret", o, "이미지 안의 .env를 읽어 봤어요. 비밀번호와 비밀 키가 그대로 나와요. COPY 점 점은 폴더의 모든 것을 넣으니까요. 이 이미지를 저장소에 올리면 받는 사람 누구나 똑같이 읽을 수 있어요. .gitignore에 적어 뒀으니 안전하다고 생각하기 쉬운데, 그 파일은 Git만 봐요. Docker는 .dockerignore를 봐요. 그리고 하나 더 중요한 게 있어요. 이미 올린 뒤에 알았다면 파일을 빼고 다시 올리는 것으로는 모자라요. 옛 이미지와 누군가 받아 간 이미지가 남아 있어요. 비밀번호와 키를 바꾸는 것이 먼저예요. 비밀 키 자리의 글자는 화면용으로 바꿔 적은 거예요." + RUNN)

o = d.page("ignore", P3, ".dockerignore에 적은 파일은 이미지에 안 들어가요")
c = Code(96, 200, 620, src(HERE, "project", ".dockerignore"), title=".dockerignore", lang="txt", fs=35, sid="ignore")
o.append(c.html())
o.append(c.mark(1, 2, ".env", ERR))
o.append(c.mark(1, 0, ".venv", DATA))
o.append(note(96, 200 + c.h + 30, 620, ".venv는 내 컴퓨터용이라 빼요. 이미지 안에서 uv sync가 새로 만들어요.", INK, 30, fade(2)))
FA = [l for l in O("196-06-files").split("\n")[1:]]
FB = [l for l in O("196-10-ignore").split("\n")[1:]]
for x, head, files, k in ((790, "적기 전", FA, 0), (1330, "적은 뒤", FB, 3)):
    show = [f for f in files if f.startswith(".") or f in ("Dockerfile", "main.py", "settings.py", "uv.lock")]
    rows = [("cmd", "docker run … ls -A")] + [("err" if f == ".env" else "out", f) for f in show] + [("dim", f"… ({len(files) - len(show)}줄 줄였어요)")]
    t = Term(x, 200, 494, rows, fs=30, title=head, sid="ignore")
    o.append(f'<div{rise(k) if k else ""}>{t.html()}</div>')
    if k == 0:
        o.append(t.mark(1, t.find(".env"), ".env", ERR))
    else:
        o.append(t.box(4, t.find(".dockerignore"), ".dockerignore", OK))
o.append(caption(860, "이미지를 다시 만들면 .env가 목록에서 사라져요. 이름만 적은 .env.example은 남아도 돼요.", 4, size=34))
d.save("ignore", o, "내용은 다섯 줄이에요. .env와, 이름이 .env로 끝나는 파일을 모두 빼요. .venv도 빼요. 내 컴퓨터에 맞춰 깔린 패키지 폴더라서 리눅스 이미지 안에서는 맞지 않을 수 있어요. 오른쪽이 적기 전과 적은 뒤의 파일 목록이에요. .env가 없어졌어요. .venv는 여전히 보이는데, 이건 이미지 안에서 uv sync가 새로 만든 거예요. 목록에서 바뀌지 않은 코드 파일은 줄였어요. 앞으로 이미지를 올리기 전에는 늘 이 명령으로 안을 들여다봐요. 들어가면 안 되는 것이 있는지 눈으로 보는 게 가장 빨라요." + RUNN)

o = d.page("noenv", P3, "앱이 안 켜지는 것은 원하던 결과예요")
t = term("noenv", rows_of(O("196-10b-noenv")), top=42, room=560)
o.append(t.html())
o.append(t.mark(1, None, "2 validation errors for Settings", ERR))
o.append(t.box(2, t.find("dsn"), "dsn", ERR))
o.append(t.box(2, t.find("secret_key"), "secret_key", ERR))
o.append(caption(below(t, 50), "값이 이미지에 없다는 증거예요. 이제 켤 때 주면 돼요.", 3, size=40))
o.append(why("같은 이미지에 다른 값을 줘서 내 컴퓨터와 클라우드에서 함께 써요", 4))
d.save("noenv", o, "다시 켜 봤더니 앱이 바로 멈춰요. dsn과 secret_key가 없다고 해요. 고장처럼 보이지만 이게 원하던 결과예요. 값이 이미지에 없다는 뜻이니까요. FastAPI 11강에서 만든 settings.py 덕분에, 값이 없으면 켜지는 순간 이름까지 짚어서 알려 줘요. 손님이 메뉴를 부를 때 터지는 것보다 훨씬 나아요. 설정을 이미지 밖에 두면 좋은 점이 있어요. 내 컴퓨터에서는 연습용 데이터베이스 주소를, 클라우드에서는 진짜 주소를 줘요. 이미지는 하나예요. 이미지를 바꾸지 않았으니 내가 시험한 것과 손님이 쓰는 것이 똑같아요." + RUNN)

o = d.page("compose", P3, "앱과 데이터베이스에 값을 따로 주고 함께 켜요")
Y = [l[2:] for l in src(HERE, "project", "compose.yaml").split("\n")]
c1 = Code(96, 200, 780, "\n".join(Y[1:10]), title="compose.yaml · 앱", lang="txt", fs=30, sid="compose")
c2 = Code(900, 200, 924, "\n".join(Y[11:20]), title="compose.yaml · 데이터베이스", lang="txt", fs=24, sid="compose", lh=1.937)
o += [c1.html(), c2.html()]
o.append(c1.mark(1, c1.find("env_file"), "api.env", ME))
o.append(c2.mark(1, c2.find("env_file"), "db.env", ME))
o.append(c1.mark(3, c1.find("condition"), "service_healthy", OK))
o.append(c2.mark(3, c2.find("healthcheck"), "healthcheck", OK))
o.append(c2.mark(2, 0, "db", NET))
ty = 200 + max(c1.h, c2.h) + 34
o.append(p(f"position:absolute;left:96px;top:{ty}px;font-family:{MONO};font-size:34px;font-weight:700;color:{INK};white-space:pre", f'DSN=host=<span style="color:{NET}">db</span> dbname=shop_demo user=postgres password=…', rise(2)))
o.append(tag(1190, ty + 26, "주소 자리에 서비스 이름", NET, 2, size=32))
o.append(note(96, ty + 76, 1728, f'<b style="color:{OK}">service_healthy</b> 데이터베이스가 요청을 받을 수 있을 때까지 앱을 켜지 않고 기다려요', INK, 32, rise(3)))
o.append(note(96, ty + 140, 1728, "앱 코드는 한 글자도 고치지 않았어요. settings.py가 .env 대신 환경 변수를 읽어요.", SUB, 32, rise(4)))
d.save("compose", o, "값을 파일 두 개에 나눠 적어요. api.env는 앱이 볼 값, db.env는 데이터베이스가 볼 값이에요. env_file은 파일의 줄을 환경 변수로 넣어 줘요. DSN의 host가 이제 localhost가 아니라 db예요. 같은 compose 안에서는 서비스 이름이 곧 주소라서, 오른쪽의 db를 찾아가요. healthcheck는 데이터베이스에게 2초마다 준비됐는지 물어요. 앱의 depends_on에 service_healthy를 적으면, 준비됐다는 답이 올 때까지 앱을 켜지 않아요. 이걸 빼면 앱이 먼저 켜져서 연결에 실패할 수 있어요. 데이터베이스 볼륨 줄은 메뉴 표를 만드는 SQL을 처음 한 번 실행하게 해요. 주의할 것이 하나 있어요. api.env에는 따옴표를 쓰지 않아요. docker run은 따옴표까지 값으로 넘겨요. 두 파일 모두 .gitignore에도 더해요.")

o = d.page("compose_ok", P3, "메뉴가 나오고 데이터베이스는 밖에서 안 보여요")
rows = [("cmd", "docker compose up -d --build")] + rows_of(O("196-11-compose"))[-4:] + rows_of(O("196-12-menus").replace("curl -s", "curl"))
rows = [(k, s) for k, s in rows]
t = term("compose_ok", rows, top=38, room=620, keep=["'table {{.Service}}\\t{{.Status}}\\t{{.Ports}}'"] + re.findall(r"\[?\{.*?\}[,\]]?", O("196-12-menus")))
o.append(t.html())
o.append(t.mark(1, None, "(healthy)", OK))
o.append(t.mark(1, None, "0.0.0.0:8000->8000/tcp", OK))
i = next(i for i, (_, l) in enumerate(t.rows) if l.startswith("db "))
o.append(t.mark(2, i, "5432/tcp", NET))
o.append(t.tag(2, i, "화살표가 없어요", NET, size=30))
o.append(t.mark(3, None, "아메리카노", OK))
o.append(caption(below(t, 44), "클라우드에서도 이렇게 둬요. 데이터베이스는 앱만 부를 수 있어요.", 4, size=36))
d.save("compose_ok", o, "compose로 함께 켰더니 메뉴 네 개가 나와요. 두 번째와 세 번째 문제를 고쳤어요. 상태를 보면 db가 healthy이고, 그 뒤에 앱이 켜졌어요. 앱에는 화살표가 있어서 내 컴퓨터의 8000번으로 들어갈 수 있어요. db에는 화살표가 없어요. 지난 강의의 club-web과 같은 모양이에요. 앱만 안쪽에서 부를 수 있고, 밖에서는 안 보여요. 클라우드의 데이터베이스도 이렇게 두는 게 기본이에요. 7강에서 관리형 데이터베이스로 바꿀 때 이 host 자리만 바꿔요." + RUNN)

# =====================================================================================================================
# part 4
# =====================================================================================================================
o = d.page("slow", P4, "인사말 한 글자를 고쳤는데 패키지를 다시 깔아요")
rows = build_rows("196-08-slow", ("[+]", "[2/4]", "[3/4]", "[4/4]"))
t = term("slow", rows, top=44, room=480)
o.append(t.html())
o.append(t.mark(1, None, "4.6s", ERR))
o.append(t.box(2, None, "COPY . .", OR))
i = t.find("[4/4]")
o.append(t.mark(3, i, "RUN uv sync --locked --no-dev", ERR))
o.append(caption(below(t, 50), "이미지는 층으로 쌓여요. 한 줄이 바뀌면 그 줄부터 아래를 모두 다시 만들어요.", 2, size=36))
o.append(note(96, below(t, 50) + 84, 1728, "main.py가 바뀌면 COPY . .가 바뀐 것이고, 그 아래의 uv sync도 다시 해요.", SUB, 34, rise(3)))
d.save("slow", o, "마지막 문제는 속도예요. main.py의 인사말 한 글자만 고치고 다시 만들었어요. 패키지는 하나도 안 바뀌었는데 uv sync를 다시 해요. 이미지는 줄마다 한 층씩 쌓이고, Docker는 바뀌지 않은 층을 다시 써요. 그런데 한 층이 바뀌면 그 위에 쌓인 층은 모두 새로 만들어요. 우리는 코드 전체를 복사하는 줄 다음에 패키지를 깔아요. 그래서 코드가 한 글자만 바뀌어도 패키지까지 다시예요. 그러면 순서를 어떻게 바꾸면 될까요? 패키지를 까는 데 꼭 필요한 파일이 무엇인지 생각해 보게 해요. 이 앱은 작아서 4.6초지만 패키지가 많은 앱에서는 몇 분이 돼요. 여기 만드는 시간에는 이미지로 내보내는 시간도 들어 있어요." + RUNN, part=("p4", "빠르게 다시 만들기"))

o = d.page("reorder", P4, "잘 안 바뀌는 목록을 먼저, 코드는 나중에 복사해요")
old = [("from", "FROM astral/uv:python3.15-trixie-slim"), ("wd", "WORKDIR /app"), ("copy", "COPY . ."), ("run", "RUN uv sync --locked --no-dev"), ("cmd", 'CMD ["uv", "run", "--no-dev", "fastapi", "run", "main.py"]')]
new = old[:2] + [("list", "COPY pyproject.toml uv.lock .")] + [old[3], old[2], old[4]]


def morph(rows, attrs, tid):
    col = {"copy": "#F2B66D", "list": "#7EE787"}
    return (f'<div id="{tid}"{attrs} style="position:absolute;left:96px;top:200px;width:1728px;height:520px;box-sizing:border-box;padding:40px 44px;border-radius:16px;background:{ED_BG}">'
            + "".join(f'<div style="height:72px;display:flex;align-items:center;font-family:{MONO};font-size:39px;color:{col.get(k, "#D4D4D4")};white-space:pre">' + tok(k, e(l), "white-space:pre") + '</div>' for k, l in rows) + '</div>')


o.append(morph(old, MORPH_FROM(), "df_a"))
o.append(morph(new, MORPH(1, "df_a"), "df_b"))
for i, txt, col in ((2, "패키지 목록만. 거의 안 바뀌어요", "#7EE787"), (4, "코드. 자주 바뀌어요", "#F2B66D")):
    o.append(tag(1010 if i == 2 else 420, 200 + 40 + 72 * i + 36, txt, col, 2, size=32))
o.append(caption(770, "줄을 하나 더했을 뿐인데, 코드가 바뀌어도 패키지 층은 그대로예요.", 3, size=38))
o.append(why("하루에 수십 번 다시 만드는 동안 기다리지 않아요", 4))
d.save("reorder", o, "패키지를 까는 데 필요한 파일은 두 개뿐이에요. pyproject.toml과 uv.lock이에요. 그래서 이 둘만 먼저 복사하고 패키지를 깔아요. 나머지 코드는 그다음에 복사해요. 이제 main.py를 고치면 바뀌는 층은 COPY 점 점부터예요. 그 위의 패키지 층은 그대로 써요. 규칙은 한 문장이에요. 잘 안 바뀌는 것을 위에, 자주 바뀌는 것을 아래에 둬요. 패키지를 새로 더하면 uv.lock이 바뀌니 그때는 다시 깔아요. 그건 맞는 동작이에요. 누르면 두 줄의 자리가 바뀌는 모습을 볼 수 있어요.")

o = d.page("fast", P4, "같은 한 글자를 고치고 0.3초에 끝나요")
rows = build_rows("196-09-fast", ("[+]", "[2/5]", "[3/5]", "[4/5]", "[5/5]"))
t = term("fast", rows, top=40, room=460)
o.append(t.html())
o.append(t.mark(1, None, "CACHED [4/5] RUN uv sync --locked --no-dev", OK))
o.append(t.mark(1, None, "0.3s", OK))
by = below(t, 56)
o.append(bar(420, by, 1150, 66, ERR, 2, label_="고치기 전", value="4.6초", fs=36))
o.append(bar(420, by + 96, 75, 66, OK, 3, label_="고친 뒤", value="0.3초", fs=36))
o.append(caption(by + 210, "CACHED는 지난번에 만든 층을 그대로 썼다는 표시예요.", 3, size=36))
d.save("fast", o, "순서를 바꾼 Dockerfile로 한 번 만들고, 인사말을 다시 고쳐서 또 만들었어요. 이번에는 uv sync 줄 앞에 CACHED가 붙었어요. 다시 깔지 않았다는 뜻이에요. 전체 시간이 4.6초에서 0.3초로 줄었어요. 이미지로 내보내는 시간도 함께 줄었어요. 패키지 층을 새로 내보낼 일이 없으니까요. 시간은 컴퓨터마다 다르지만 어느 줄에 CACHED가 붙는지는 똑같아요. 만드는 게 느리다고 느껴지면 CACHED가 어디서 끊기는지부터 봐요." + RUNN)

# =====================================================================================================================
# part 5
# =====================================================================================================================
o = d.page("port", P5, "클라우드가 PORT로 정해 준 포트에서 들어요")
rows = [("cmd", "docker run -d --name cafe -p 9000:8080 -e PORT=8080 --env-file api.env cafe-api")] + rows_of(O("196-13-port").replace("curl -s", "curl"))
t = term("port", rows, top=42, room=560)
o.append(t.html())
o.append(t.mark(1, None, "PORT=8080", GCP))
o.append(t.mark(2, None, "http://0.0.0.0:8080", GCP))
o.append(t.mark(3, t.find("9000/"), "9000", ME))
o.append(caption(below(t, 50), "Cloud Run이 이렇게 알려 줘요. fastapi run은 이 값을 스스로 읽어요.", 4, size=38))
o.append(note(96, below(t, 50) + 86, 1700, "포트를 코드에 8000으로 박아 두면 Cloud Run의 기본 설정으로는 켜지지 않아요.", SUB, 34, rise(4)))
d.save("port", o, "올리기 전에 볼 것이 세 가지 있어요. 첫째는 포트예요. Cloud Run은 컨테이너에게 몇 번에서 들을지를 PORT라는 환경 변수로 알려 줘요. 우리가 정하는 게 아니라 받아 쓰는 거예요. 내 컴퓨터에서 흉내 내 봤어요. PORT를 8080으로 줬더니 서버가 8080번에서 들어요. 코드는 고치지 않았어요. fastapi run이 이 변수를 읽어 주기 때문이에요. 바깥 포트는 9000으로 줬어요. p 옵션은 앞이 내 컴퓨터, 뒤가 컨테이너예요. 이 순서를 헷갈리는 사람이 많으니 한 번 더 짚어요." + RUNN, part=("p5", "올리기 전에"))

o = d.page("arch", P5, "이미지는 만든 컴퓨터의 CPU에 맞춰져요")
t = Term(96, 200, 1728, rows_of(O("196-14-arch")), fs=35, title="터미널", sid="arch")
o.append(t.html())
o.append(t.mark(1, 1, "linux/amd64", OK))
y0 = below(t, 60)
o.append(table(96, y0, 1728, [("어디서", 860), ("CPU", 868)], [["Intel, AMD 컴퓨터에서 만들면", "linux/amd64"], ["M 시리즈 Mac에서 만들면", "linux/arm64"], ["Cloud Run이 받는 것", "linux/amd64"]],
               fs=36, rowh=86, mono_cols=(1,), colors={(0, 1): OK, (1, 1): ERR, (2, 1): GCP}, attrs=STAGGER(2, 80)))
o.append(p(f"position:absolute;left:96px;top:{y0 + 370}px;font-family:{MONO};font-size:40px;font-weight:700;color:{OK};white-space:nowrap", "docker build --platform linux/amd64 -t cafe-api .", rise(3)))
o.append(tag(1310, y0 + 400, "Mac이라면 이렇게", OK, 3, size=32))
d.save("arch", o, "둘째는 CPU 종류예요. 이미지 안에는 그 CPU용 프로그램이 들어 있어요. 이 화면은 amd64 컴퓨터에서 만든 결과예요. M 시리즈 Mac에서 만들면 arm64가 나와요. 내 Mac에서는 잘 켜지는데 Cloud Run에 올리면 켜지지 않는 까닭이 여기 있어요. Cloud Run은 linux amd64 이미지를 받아요. ECS는 작업 정의에 적은 CPU와 이미지의 CPU를 맞추면 돼요. 그래서 올릴 이미지는 platform 옵션을 붙여 만들어요. Mac에서는 다른 CPU를 흉내 내며 만들어서 시간이 더 걸려요. 수업에서 Mac을 쓰는 사람은 자기 이미지가 무엇인지 지금 확인해 보게 해요." + RUNN)

o = d.page("registry", P5, "이미지는 저장소에 올려야 클라우드가 가져가요")
Y = 300
o.append(nbox(96, Y, 400, 220, "내 컴퓨터", ME, "cafe-api", order=1, fs=38, mono=False))
o.append(nbox(760, Y, 400, 220, "이미지 저장소", DATA, "이름과 버전으로 보관", order=2, fs=38, mono=False))
o.append(nbox(1424, Y, 400, 220, "클라우드 서버", NET, "이미지를 받아 켜요", order=3, fs=38, mono=False))
o.append(arrow(506, Y + 110, 750, Y + 110, ME, 2, 6, 20, wipe=True))
o.append(arrow(1170, Y + 110, 1414, Y + 110, NET, 3, 6, 20, wipe=True))
o.append(label(628, Y + 60, "docker push", ME, 2, size=28))
o.append(label(1292, Y + 60, "가져가기", NET, 3, size=28, mono=False))
o.append(p(f"position:absolute;left:96px;top:610px;font-size:46px;font-weight:700;color:{AWS}", "AWS · ECR", rise(4)))
o.append(p(f"position:absolute;left:760px;top:610px;font-size:46px;font-weight:700;color:{GCP}", "GCP · Artifact Registry", rise(4)))
o.append(caption(740, "이름만 다르고 올리는 명령은 같아요. 명령은 6강에서 읽어 봐요.", 4, size=38))
o.append(why("서버마다 파일을 보내지 않고 이름 하나로 같은 이미지를 켜요", 5))
d.save("registry", o, "셋째는 이미지를 두는 곳이에요. 지금 이미지는 내 컴퓨터에만 있어요. 클라우드가 가져가려면 중간에 저장소가 필요해요. 코드를 GitHub에 올리는 것과 같은 자리예요. AWS에서는 ECR, GCP에서는 Artifact Registry라고 불러요. 하는 일은 같고 올리는 명령도 docker push로 같아요. 여기서 .dockerignore를 왜 먼저 했는지 다시 떠올려요. 저장소에 올린 이미지는 권한이 있는 사람이 모두 받을 수 있어요. 올리기 전에 안에 무엇이 들었는지 보는 습관이 여기서 값을 해요. 올리는 명령은 다음 강의에서 읽어 봐요.")

# =====================================================================================================================
# part 6
# =====================================================================================================================
o = d.page("agent_two", P6, "규칙을 적어 주자 세 번 모두 빌드됐어요")
N = O("196-16-agent-norules").split("\n")
bad = [l for l in N if l and not l.startswith("#")]
bad = bad[:bad.index("[빌드] 1 Dockerfile:11") if "[빌드] 1 Dockerfile:11" in bad else len(bad)]
err = next(l for l in N if l.startswith("ERROR"))
c1 = Code(96, 200, 850, "\n".join(l for l in bad if not l.startswith("[")), title="규칙 없이 부탁 (한 번)", lang="txt", fs=25, sid="agent_two", lh=2.1)
good = O("196-15-agent").split("\n")
c2 = Code(974, 200, 850, "\n".join(good), title="규칙을 적어 주고 (세 번)", lang="txt", fs=22, sid="agent_two", lh=2.12)
o += [c1.html(), f'<div{rise(2)}>{c2.html()}</div>']
o.append(c1.mark(1, 0, "python:3.13-slim", ERR))
o.append(c1.tag(1, 0, "uv가 없어요", ERR, size=26))
o.append(c1.mark(1, c1.find("RUN uv"), "RUN uv sync", ERR))
o.append(c2.mark(3, 0, "astral/uv:python3.15-trixie-slim", OK))
o.append(c2.mark(3, c2.find("COPY pyproject"), "COPY pyproject.toml uv.lock", OK))
yy = 200 + max(c1.h, c2.h) + 40
o.append(p(f"position:absolute;left:96px;top:{yy}px;width:850px;font-size:38px;font-weight:700;color:{ERR}", "빌드가 멈췄어요 (exit code: 127)", fade(1)))
o.append(p(f"position:absolute;left:974px;top:{yy}px;width:850px;font-size:38px;font-weight:700;color:{OK}", "세 번 모두 첫 주소가 답했어요", fade(3)))
o.append(caption(yy + 100, "에이전트는 두 경우 모두 \"만들었다\"고 답했어요.", 4, size=38))
d.save("agent_two", o, "Dockerfile을 지우고 Claude Code에게 맡겨 봤어요. 왼쪽은 규칙 없이 부탁한 결과예요. 모양은 그럴듯해요. 그런데 첫 줄의 이미지에는 uv가 없어서 uv sync에서 멈췄어요. 127은 명령을 못 찾았다는 번호예요. 작은 연습 앱으로 한 번 시험한 거예요. 오른쪽은 이 강의에서 배운 것을 CLAUDE.md에 다섯 줄로 적어 주고 받은 결과예요. 어느 이미지에서 시작할지, 무엇을 먼저 복사할지, 무엇으로 켤지를 적었어요. 세 번 부탁해서 세 번 모두 빌드됐고 카페 API가 답했어요. 눈여겨볼 것은 아래 문장이에요. 멈춘 쪽도 잘된 쪽도 에이전트의 답은 똑같이 만들었다였어요. 답만 읽으면 구분할 수 없어요. 왼쪽 화면에서는 주석 줄을 뺐어요." + RUNA, part=("p6", "에이전트에게 맡기면"))

o = d.page("three", P6, "에이전트가 쓴 Dockerfile은 세 가지를 직접 확인해요")
Q3 = [("1", "빌드가 되나요?", "docker build -t cafe-api .", DATA), ("2", "밖에서 답하나요?", "curl http://localhost:8000/", NET), ("3", "들어가면 안 되는 파일이 있나요?", "docker run --rm cafe-api ls -A", ERR)]
for k, (n, q, cm, col) in enumerate(Q3):
    y = 220 + k * 190
    o.append(f'<div{rise(k + 1)}{DIM("three")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:170px;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:110px;font-size:72px;font-weight:900;color:{col}", n) + p(f"width:700px;font-size:42px;font-weight:700;color:{INK}", q)
             + p(f"font-family:{MONO};font-size:38px;font-weight:700;color:{col};white-space:nowrap", cm) + '</div>')
o.append(caption(830, "읽고 쓰는 도구만 줘서, 에이전트는 이미지를 만들거나 올리지 못해요.", 4, size=36))
o.append(why("\"만들었어요\"라는 답이 아니라 내 화면의 결과로 끝내요", 5))
d.save("three", o, "사람이 확인할 것은 세 가지예요. 빌드가 되는지, 밖에서 답하는지, 들어가면 안 되는 파일이 있는지예요. 오늘 우리가 겪은 문제와 순서가 같아요. 셋 다 명령 한 줄이라 1분이면 끝나요. 하나라도 건너뛰면 어떻게 될까요? 2번을 건너뛰면 127.0.0.1에서 듣는 이미지를 올리고, 3번을 건너뛰면 비밀번호가 든 이미지를 올려요. 둘 다 빌드는 잘돼요. 도구도 좁혀 줬어요. 이 실습에서 에이전트가 받은 것은 Read와 Write뿐이에요. 파일은 쓰지만 이미지를 만들거나 저장소에 올리지는 못해요. 올리는 권한을 어떻게 나눌지는 11강에서 다뤄요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Connection reset by peer", "앱이 컨테이너 안의 127.0.0.1에서만 들어요", "fastapi run으로 0.0.0.0에서"],
           ['"127.0.0.1", port 5432 failed', "localhost가 컨테이너 자신을 가리켜요", "DSN의 host를 서비스 이름으로"],
           ["2 validation errors for Settings", "환경 변수를 안 줬어요", "--env-file api.env, env_file"],
           ["Extra inputs are not permitted", ".env에 앱이 모르는 이름이 있어요", "데이터베이스 값은 db.env로"],
           ["port is already allocated", "8000번을 다른 컨테이너가 써요", "docker ps로 찾거나 -p 8001:8000"],
           ["uv: not found", "시작 이미지에 uv가 없어요", "FROM astral/uv:…"]],
          "오늘 만난 오류를 모았어요. 위의 두 줄은 겉모습이 달라도 까닭이 같아요. 컨테이너 안의 127.0.0.1은 컨테이너 자신이에요. 셋째 줄은 반가운 오류예요. 비밀 값이 이미지에 없다는 뜻이니까요. 넷째 줄은 데이터베이스용 이름을 앱의 .env에 함께 적었을 때 나와요. 마지막 두 줄은 화면에 띄우지 않은 표준 문구예요. 고친 뒤에도 그대로라면 이미지를 다시 만들었는지부터 봐요.",
          cols=(("메시지", 640), ("원인", 580), ("해결", 508)), fs=27, rowh=112)
d.recap([("앱을 묶을 때", "docker build", "docker build -t cafe-api .", DATA),
         ("밖에서 부르게 할 때", "0.0.0.0", 'CMD ["uv", "run", "--no-dev", "fastapi", "run", …]', NET),
         ("비밀 값을 빼둘 때", ".dockerignore", ".env와 *.env", ERR),
         ("값을 켤 때 줄 때", "env_file", "docker run --env-file api.env", ME),
         ("다시 만들기가 느릴 때", "목록 먼저 COPY", "COPY pyproject.toml uv.lock .", OK),
         ("Mac에서 올릴 때", "--platform", "docker build --platform linux/amd64 …", GCP)],
        "다음 강의에서는 서버를 여러 개로 늘려 보고, Cloud Run과 ECS의 배포 명령을 읽어요.",
        "오늘 쓴 것을 언제 쓰는지로 봐요. 이미지에는 어디서나 같아야 하는 것만 넣고, 달라지는 값은 켤 때 줘요. 이 한 가지를 지키면 같은 이미지를 내 컴퓨터, 동료의 컴퓨터, 클라우드에서 켤 수 있어요. 다음 강의에서는 클라우드에 올리는 명령을 읽어요. 그런데 컨테이너를 여러 개로 늘리면 메모리에 적어 둔 값이 서로 달라지는 일이 생겨요. 그 문제부터 봐요. 끝나면 docker rm과 docker compose down으로 지워요.")
d.cheatsheet("Dockerfile과 이미지 명령",
             ("Dockerfile", DATA, [("FROM", "시작할 이미지"), ("WORKDIR", "이미지 안의 작업 폴더"), ("COPY 내것 이미지것", "만들 때 파일을 넣어요"), ("RUN", "만들 때 실행하고 결과를 남겨요"),
                                   ("CMD", "켤 때 실행할 명령"), (".dockerignore", "넣지 않을 파일 목록")]),
             ("명령", ME, [("docker build -t 이름 .", "지금 폴더로 이미지를 만들어요"), ("--platform linux/amd64", "클라우드의 CPU에 맞춰요"), ("--env-file 파일", "환경 변수를 파일로 줘요"),
                         ("compose up -d --build", "다시 만들고 모두 켜요"), ("run --rm 이미지 ls -A", "이미지 안의 파일을 봐요"), ("docker logs 이름", "왜 안 되는지 읽어요")]),
             "왼쪽은 Dockerfile의 줄, 오른쪽은 터미널 명령이에요. 순서는 잘 안 바뀌는 것이 위, 자주 바뀌는 것이 아래예요. 올리기 전에는 늘 이미지 안의 파일을 한 번 봐요.", kw=(320, 350))

PARTS = [("Lightbulb", ME, "들어가기", "hook", "when"), ("Code", DATA, "첫 이미지", "first_file", "run_ok"), ("Lock", ERR, "비밀 값과 데이터베이스", "db_err", "compose_ok"),
         ("Activity", OK, "빠르게 다시 만들기", "slow", "fast"), ("Cloud", GCP, "올리기 전에", "port", "registry"), ("Tool", AGENT, "에이전트에게 맡기면", "agent_two", "three")]
WANT = ["cover", "toc", "hook", "when", "first_file", "build", "dev_fail", "loopback", "run_ok", "db_err", "secret", "ignore", "noenv", "compose", "compose_ok",
        "slow", "reorder", "fast", "port", "arch", "registry", "agent_two", "three", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 새 서버에 없는 다섯 가지와 Dockerfile의 줄이 언제 실행되는지예요. 2파트에서 첫 이미지를 만들고, 밖에서 안 열리는 까닭을 찾아요. 3파트에서는 이미지에 딸려 간 비밀번호를 빼고 데이터베이스와 함께 켜요. 4파트는 다시 만드는 시간을 줄여요. 5파트는 클라우드에 올리기 전에 볼 세 가지, 6파트는 에이전트가 쓴 Dockerfile을 확인하는 방법이에요.")
