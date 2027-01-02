"""Generates every slide of "로컬 LLM은 언제 쓰나요" (로컬 LLM 시작하기 1강) and slides/deck.json.

Story: the internet is off, curl fails, and a model on this computer still answers. Part 1 shows that scene and the five
places a model can run. Part 2 installs Ollama and asks the first question. Part 3 goes offline on purpose and shows what
still needs the internet (pull, :cloud). Part 4 picks a place by five questions. Part 5 is errors and a wrong answer
(a closing notice that asks customers to visit). Part 6 is three real jobs.

Every terminal line is real: tools/gen_responses.py ran Ollama 0.40.25 on an M1 Max with qwen3:4b-instruct-2507-q4_K_M.
The offline lines came from a server whose outside connections were blocked (README, 강사용).

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide; words sit on the object as tags; the
slide keeps one caption line and the notes explain; one color a role: local teal, cloud purple, errors red, a value to
check orange, done green. Highlights come from tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "로컬 LLM은 언제 쓰나요", subject="로컬 LLM 시작하기", n=1, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
LOC, CLD, ERR, VAL, OK = TEAL, PUR, RED, OR, GR
M = "qwen3:4b-instruct-2507-q4_K_M"
ASK = f'ollama run {M} "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."'


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.6, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def ai(text):
    return [("ai", l) for l in text.split("\n")]


# ===== cover
art = [p(f"position:absolute;left:1130px;top:300px;width:600px;height:330px;box-sizing:border-box;border-radius:20px;background:#252C3A;border:4px solid #5FD3D9;display:flex;flex-direction:column;justify-content:center;align-items:center;"
         f"font-size:34px;font-weight:700;line-height:1.6;color:#DCE6FF;white-space:pre", e("모델 파일 2.5GB"), rise(1)),
       p("position:absolute;left:1070px;top:630px;width:720px;height:26px;border-radius:0 0 22px 22px;background:#3A4356", "", rise(1)),
       p("position:absolute;left:1130px;top:200px;width:600px;text-align:center;font-size:30px;font-weight:700;color:#FF8A80", "인터넷 끊김", fade(2)),
       p("position:absolute;left:1070px;top:690px;width:720px;text-align:center;font-size:32px;font-weight:700;color:#7EE787", "그래도 답이 나와요", rise(3))]
d.cover(["로컬 LLM은", "언제 쓰나요"], ["모델을 내 컴퓨터에서 실행해 보고", "업무마다 실행할 곳을 정해요"], art,
        "오늘은 언어 모델을 내 컴퓨터에 받아서 써 봐요. 챗봇 사이트에 질문을 입력하면 그 글이 인터넷을 거쳐 모델 회사의 서버로 가요. 로컬 모델은 파일을 한 번 받아 두면 내 컴퓨터에서 답을 만들기 때문에 인터넷이 끊겨도 쓸 수 있어요. 먼저 Ollama를 설치해서 질문해 보고, 어떤 업무를 내 컴퓨터에서 하고 어떤 업무를 클라우드에 보낼지 다섯 가지 질문으로 정해요.")

# ===== part 1
o = d.page("offline", "1. 들어가기", "인터넷을 끊어도 받아 둔 모델은 답해요")
rows = [("cmd", "curl -sS -m 5 -I https://ollama.com"), ("err", O("180-06")), ("out", ""), ("cmd", ASK)] + ai(O("180-07"))
t = term("offline", rows, fs=34, lh=1.8)
o += [t.html(), t.mark(1, t.find("Could not"), "Could not resolve host", ERR), t.mark(2, len(t.rows) - 1, O("180-07"), LOC)]
o.append(caption(200 + t.h + 60, "위는 외부 주소에 접속하지 못했다는 오류이고, 아래는 같은 상태에서 내 컴퓨터의 모델이 쓴 답이에요.", 3))
d.save("offline", o, "인터넷을 막아 놓고 두 가지를 해 봤어요. 먼저 curl로 ollama.com에 접속했더니 주소를 찾지 못했다는 오류가 나왔어요. 인터넷이 정말 끊긴 거예요. 이 상태에서 모델에 안내문을 써 달라고 했는데도 답이 나왔어요. 질문을 외부로 보내지 않고 내 컴퓨터에서 답을 만든 거예요. 고객 전화번호가 든 메모를 다른 회사 서버로 보낼 수 없는 업무라면 이 방식을 써 볼 만해요. 답을 읽어 보면 안내문으로 쓸 수는 없어요. 작은 모델이 내는 틀린 답은 5파트에서 다시 볼게요. 오늘 화면에 나오는 출력은 Ollama 0.40.25와 qwen3 4b 모델로 실제로 받은 결과예요. 여러분 컴퓨터에서는 답이 조금 다를 수 있어요.", part=("p1", "들어가기"))

o = d.page("where", "1. 들어가기", "챗봇 사이트에는 질문을 보내고, 로컬에서는 모델을 받아 와요")
for y, c, a_, b_, cap in ((230, CLD, "질문 글", "모델 회사의 서버", "질문이 외부로 나가요"), (580, LOC, "모델 파일 2.5GB", "내 컴퓨터의 모델", "받은 뒤에는 질문이 밖으로 나가지 않아요")):
    n = 1 if c == CLD else 2
    left, right = ("내 컴퓨터", "클라우드") if c == CLD else ("Ollama 라이브러리", "내 컴퓨터")
    o.append(nbox(96, y, 480, 200, left, GRAY if c == LOC else INK, order=n, fs=36, mono=False))
    o.append(nbox(1344, y, 480, 200, right, c, b_, order=n, fs=36, mono=False))
    o.append(arrow(596, y + 100, 1324, y + 100, c, n, 6, 22, wipe=True))
    o.append(label(960, y + 60, a_, c, n, 30, mono=False))
    o.append(p(f"position:absolute;left:596px;top:{y + 122}px;width:728px;text-align:center;font-size:28px;font-weight:700;color:{c}", cap, fade(n)))
d.save("where", o, "챗봇 사이트를 쓸 때와 로컬 모델을 쓸 때 인터넷으로 무엇이 오가는지 비교한 그림이에요. 위쪽 챗봇 사이트에서는 내가 쓴 질문이 모델 회사의 서버로 가고, 그 서버에 있는 큰 모델이 답을 만들어 보내요. 아래쪽이 오늘 해 볼 로컬 방식이에요. Ollama 라이브러리는 Ollama에서 쓸 수 있는 모델을 모아 둔 목록이에요. 여기서 모델 파일을 한 번 받으면 그다음부터 질문과 답은 내 컴퓨터 안에서만 오가요. LLM은 주어진 글에 이어질 글을 만드는 모델이라는 것만 알면 돼요. 원리는 다음 과목인 LLM API와 프롬프팅 1강에서 배워요.")

o = d.page("five", "1. 들어가기", "모델을 실행하는 다섯 곳")
PL = [("클라우드 API", "모델 회사의 서버", CLD, "쓴 만큼 요금"), ("회사 서버", "그래픽 카드가 있는 서버", SLATE, "여러 직원이 함께"), ("내 PC", "노트북, 데스크톱", LOC, "오늘 쓰는 방식"),
      ("휴대폰", "앱이나 운영체제 안", SLATE, "작은 모델만"), ("브라우저", "웹 페이지 안", SLATE, "설치 없이")]
for k, (h_, s_, c, cap) in enumerate(PL):
    x = 96 + k * 352
    o.append(nbox(x, 330, 320, 220, h_, c, s_, order=1, fs=36, mono=False, attrs=DELAY(k * 90), fill="#EAF6FA" if c == LOC else "#FFFFFF"))
    o.append(p(f"position:absolute;left:{x}px;top:570px;width:320px;text-align:center;font-size:28px;font-weight:700;color:{c}", cap, fade(1)))
o.append(p(f"position:absolute;left:96px;top:240px;font-size:28px;font-weight:700;color:{GRAY}", "외부 서버"))
o.append(p(f"position:absolute;left:1424px;top:240px;width:400px;text-align:right;font-size:28px;font-weight:700;color:{GRAY}", "내 기기"))
o.append(arrow(400, 262, 1530, 262, GRAY, None, 4, 16))
o.append(caption(700, "오른쪽으로 갈수록 질문을 외부로 보낼 일이 줄고, 실행할 수 있는 모델도 작아져요.", 2))
o.append(caption(766, "휴대폰과 브라우저는 로컬 모델 골라 쓰기 4강에서 다뤄요.", 2, color=GRAY, size=26))
d.save("five", o, "모델을 실행하는 곳은 크게 다섯 곳이에요. 맨 왼쪽 클라우드 API는 모델 회사의 서버에 질문을 보내고 쓴 만큼 요금을 내는 방식이에요. 회사 서버는 그래픽 카드가 있는 서버를 우리 회사가 사거나 빌려서 여러 직원이 함께 써요. 가운데가 오늘 쓸 내 PC예요. 휴대폰은 앱이나 운영체제에 들어 있는 작은 모델을 쓰고, 브라우저는 웹 페이지 안에서 작은 모델을 실행해서 따로 설치할 것이 없어요. 오른쪽으로 갈수록 질문을 외부로 보낼 일이 줄지만, 기기의 메모리도 작아져서 큰 모델은 실행하지 못해요. 업무마다 어디를 고르면 좋은지는 4파트에서 배워요.")

# ===== part 2
o = d.page("install", "2. 설치하고 질문하기", "Ollama를 설치하고 서버를 켜 둬요")
t1 = term("install", [("cmd", "brew install ollama"), ("cmd", "brew services start ollama")], y=200, fs=36, title="macOS 터미널", lh=1.8)
t2 = term("install", [("cmd2", "winget install --id Ollama.Ollama -e")], y=200 + t1.h + 30, fs=36, title="Windows PowerShell", lh=1.8)
y3 = 200 + t1.h + t2.h + 60
t3 = term("install", [("cmd", "ollama --version"), ("ok", O("180-01"))], y=y3, fs=36, title="설치 확인", lh=1.8)
o += [t1.html(), t2.html(), f'<div{rise(2)}>' + t3.html() + '</div>', t1.tag(1, 1, "서버를 계속 켜 둬요", LOC), t3.mark(3, 1, "0.40.25", OK)]
o.append(why("Ollama 서버가 켜져 있어야 모델을 받고 질문할 수 있어요", 3))
d.save("install", o, "Ollama는 모델 파일을 받아서 실행해 주는 프로그램이에요. macOS에서는 Homebrew로 설치하고 brew services start로 서버를 켜요. Windows에서는 PowerShell에서 winget으로 설치하면 서버도 자동으로 켜져요. 서버라고 해도 내 컴퓨터에서 실행되는 프로그램이에요. 터미널에 ollama 명령을 입력하면 이 서버가 모델을 메모리에 올려서 답을 만들어요. 그래서 서버를 계속 켜 둬야 해요. 설치가 끝나면 버전을 확인하세요. 화면보다 높은 버전이어도 괜찮아요.", part=("p2", "설치하고 질문하기"))

o = d.page("pull", "2. 설치하고 질문하기", "ollama pull로 모델 파일 받기")
rows = [("cmd", f"ollama pull {M}")] + [("ok" if l == "success" else "out", l) for l in O("180-02").split("\n")]
t = term("pull", rows, fs=38, lh=1.8)
o += [t.html(), t.under(1, 0, M, LOC), t.box(2, len(rows) - 1, "success", OK)]
cy = 200 + t.h + 60
o.append(caption(cy, "약 2.5GB라서 처음 받을 때는 몇 분 걸려요. 다 받으면 인터넷 없이 질문할 수 있어요.", 3))
o.append(caption(cy + 66, "이름 읽는 법은 다음 강의에서 배워요. 오늘은 복사해서 쓰세요.", 3, color=GRAY, size=26))
d.save("pull", o, "ollama pull 뒤에 모델 이름을 적으면 파일을 받아요. 이 과정에서 계속 쓸 모델은 qwen3 4b이고 크기는 약 2.5GB예요. 처음 받을 때는 진행 막대가 나오고 몇 분 걸려요. 화면은 이미 받은 컴퓨터에서 다시 실행한 결과라서 짧아요. 마지막 줄에 success가 나오면 다 받은 거예요. 이름에 크기, 용도, 압축 방식이 모두 들어 있어서 길어요. 읽는 법은 다음 강의에서 배워요. 교실에서 여러 명이 한꺼번에 받으면 느려지니 아직 안 받은 분은 지금 바로 시작하세요.")

o = d.page("run", "2. 설치하고 질문하기", "ollama run 뒤에 모델 이름과 질문 적기")
t = term("run", [("cmd", ASK)] + ai(O("180-03")), fs=30, lh=1.9)
o += [t.html(), t.mark(1, 0, M, LOC), t.under(2, 0, '"내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."', VAL), t.rows_band(3, t.find("내일은 가게가 쉰다는"), len(t.rows) - 1, LOC)]
cy = 200 + t.h + 50
o.append(caption(cy, "질문을 빼고 이름까지만 입력하면 대화 화면이 열려요. 끝낼 때는 /bye를 입력해요.", 4))
o.append(why("큰따옴표로 묶어야 빈칸이 있는 질문이 잘리지 않아요", 4))
d.save("run", o, "ollama run 다음에 모델 이름을 적고, 질문은 큰따옴표로 묶어 적어요. 답이 모두 나오면 명령도 끝나요. 한 문장으로 써 달라고 했는데 앞에 설명이 한 줄 붙었어요. 작은 모델은 이렇게 요청한 조건을 지키지 못할 때가 있어요. 내용에도 이상한 곳이 있는데, 5파트에서 다시 읽어 볼게요. 질문을 빼고 모델 이름까지만 입력하면 대화 화면이 열려서 이어서 질문할 수 있어요. 끝낼 때는 슬래시 바이를 입력해요.")

o = d.page("ls_ps", "2. 설치하고 질문하기", "ls는 디스크의 모델, ps는 메모리의 모델")
t1 = term("ls_ps", [("cmd", "ollama ls")] + [("out", l) for l in O("180-04").split("\n")], fs=30, lh=1.7, title="터미널 · 디스크에 있는 것")
y2 = 200 + t1.h + 36
t2 = term("ls_ps", [("cmd", "ollama ps")] + [("out", l) for l in O("180-05").split("\n")], y=y2, fs=30, lh=1.7, title="터미널 · 메모리에 있는 것")
o += [t1.html(), t2.html(), t1.mark(1, 2, "2.5 GB", LOC), t2.mark(2, 2, "3.2 GB", VAL), t2.box(3, 2, "4 minutes from now", GRAY)]
o.append(caption(y2 + t2.h + 44, "5분 동안 질문하지 않으면 메모리에서 자동으로 내려가요. 디스크의 파일은 그대로 남아요.", 3))
d.save("ls_ps", o, "디스크에 받아 둔 모델은 ollama ls로, 메모리에 올라와 있는 모델은 ollama ps로 봐요. 디스크의 파일은 2.5GB인데 메모리는 3.2GB를 쓰고 있어요. 왜 더 쓰는지는 3강에서 계산해 봐요. ps의 맨 오른쪽 UNTIL에는 모델이 언제 메모리에서 내려가는지 나와요. 따로 정하지 않으면 마지막으로 질문한 뒤 5분이 지났을 때 내려가요. 바로 내리고 싶으면 ollama stop 뒤에 모델 이름을 적으면 돼요. CONTEXT는 모델이 한 번에 읽을 수 있는 글의 길이예요. SIZE와 CONTEXT는 컴퓨터마다 달라요.")

# ===== part 3
o = d.page("try_off", "3. 인터넷 없이 질문하기", "와이파이를 끄고 같은 질문을 다시 해 보세요")
ST = [("1", "와이파이를 꺼요", "메뉴 막대나 작업 표시줄에서"), ("2", "curl로 끊겼는지 확인해요", "오류가 나와야 해요"), ("3", "ollama run으로 질문해요", "내 컴퓨터가 답을 만들어요"), ("4", "와이파이를 다시 켜요", "다음 실습에 필요해요")]
for k, (n, a_, b_) in enumerate(ST):
    y = 210 + k * 176
    o.append(f'<div{rise(k + 1)}>' + badge(96, y + 24, n, LOC, None, 84) + p(f"position:absolute;left:230px;top:{y + 8}px;font-size:46px;font-weight:700;color:{INK};white-space:nowrap", a_)
             + p(f"position:absolute;left:230px;top:{y + 76}px;font-size:30px;color:{SUB};white-space:nowrap", b_) + '</div>')
t = term("try_off", [("cmd", "curl -sS -m 5 -I https://ollama.com"), ("err", O("180-06"))], x=980, y=340, w=844, fs=28, lh=1.9)
o += [f'<div{rise(2)}>' + t.html() + '</div>']
d.save("try_off", o, "이번에는 직접 인터넷을 끊고 질문해 보세요. 모델을 다 받았는지 먼저 확인하고 시작하세요. 와이파이를 끄고, 랜선이 꽂혀 있으면 랜선도 빼요. curl을 실행했을 때 오른쪽과 같은 오류가 나오면 인터넷이 끊긴 거예요. 이제 아까 한 질문을 다시 해요. 답이 나오면 내 컴퓨터가 만든 답이에요. 끝나면 와이파이를 다시 켜 주세요. 회사 컴퓨터라서 인터넷을 끄기 어려우면 3쪽의 결과로 대신해도 돼요.", part=("p3", "인터넷 없이 질문하기"))

o = d.page("still", "3. 인터넷 없이 질문하기", "새 모델을 받을 때는 인터넷이 필요해요")
rows = [("cmd", "ollama pull qwen3:0.6b")] + [("err", O("180-08"))]
t = Term(96, 200, 1728, rows, fs=30, lh=1.7, sid="still")
o += [t.html(), t.mark(1, t.find("no such host"), "no such host", ERR)]
y = 200 + t.h + 70
o.append(table(96, y, 1728, [("인터넷 없이 할 수 있는 일", 864), ("인터넷이 필요한 일", 864)], [["받아 둔 모델에 질문하기", "새 모델 받기 (pull)"], ["받아 둔 모델 목록 보기 (ls)", "Ollama 새 버전 설치"], ["모델 지우기 (rm)", "이름에 cloud가 붙은 모델에 질문하기"]], fs=32, rowh=92, colors={(2, 1): CLD}, attrs=STAGGER(2)))
d.save("still", o, "인터넷이 끊긴 상태에서 새 모델을 받으려고 하면 이 오류가 나요. 끝에 있는 no such host는 모델을 받을 서버의 주소를 찾지 못했다는 뜻이에요. 그래서 인터넷이 없는 곳에서 쓸 모델은 미리 받아 둬야 해요. 표의 오른쪽 맨 아래를 보면, Ollama에서 쓰는 모델인데도 이름에 cloud가 붙어 있으면 인터넷이 필요하다고 되어 있어요. 이유는 다음 장에서 볼게요.")

o = d.page("cloud", "3. 인터넷 없이 질문하기", "이름에 cloud가 붙은 모델은 외부 서버에서 실행돼요")
rows = [("cmd", "ollama run gpt-oss:20b-cloud 안녕"), ("err", O("180-09"))]
t = term("cloud", rows, fs=32, lh=1.8, title="터미널 · 클라우드 기능을 끈 서버")
o += [t.html(), t.mark(1, 0, "-cloud", CLD), t.mark(2, 1, "ollama cloud is disabled", ERR)]
y = 200 + t.h + 50
o.append(caption(y, "질문이 Ollama 회사의 서버로 가요. 고객 정보를 다루는 컴퓨터에서는 이 기능을 꺼 둬요.", 3))
c = Code(96, y + 80, 1728, '{\n  "disable_ollama_cloud": true\n}', title="server.json", lang="json", fs=34, path="~/.ollama", sid="cloud")
o += [f'<div{rise(4)}>' + c.html() + '</div>', c.mark(4, 1, "true", OK)]
o.append(why("실수로 클라우드 모델을 골라도 질문이 외부로 나가지 않아요", 4))
d.save("cloud", o, "Ollama로 실행하는 모델이 모두 로컬 모델은 아니에요. 이름에 cloud가 붙은 모델은 Ollama 회사의 서버에서 실행돼요. 명령이 똑같이 ollama run이라서 이름을 보지 않으면 구분할 수 없어요. 고객 정보처럼 외부로 보내면 안 되는 자료를 다룬다면 클라우드 기능을 꺼 두세요. 홈 폴더의 .ollama 폴더에 server.json 파일을 만들고 이 세 줄을 적은 다음 Ollama를 다시 켜요. 파일이 이미 있으면 가운데 줄만 추가해요. 위쪽 오류는 클라우드 기능을 끈 서버에서 나온 메시지예요.")

# ===== part 4
o = d.page("ask5", "4. 실행할 곳 정하기", "실행할 곳을 정하는 다섯 가지 질문")
QS = [["회사 밖으로 보내도 되는 자료인가요?", "안 되면 내 PC나 회사 서버"], ["인터넷이 없어도 작동해야 하나요?", "그렇다면 내 PC, 휴대폰, 브라우저"], ["작은 모델의 답으로 충분한가요?", "부족하면 클라우드 API의 큰 모델"], ["몇 명이 하루에 몇 번 쓰나요?", "여러 명이 동시에 쓰면 회사 서버나 클라우드"], ["요금과 기기값 중 무엇이 부담되나요?", "종일 쓴다면 요금을 기기값과 비교"]]
o.append(table(96, 196, 1728, [("질문", 800), ("답에 따라 고르는 곳", 928)], QS, fs=36, rowh=120, attrs=STAGGER(1, 90), colors={(k, 0): INK for k in range(5)}))
o.append(caption(930, "위에서부터 차례로 답해요. 앞에서 정해졌으면 뒤 질문은 참고만 해요.", 2, color=LOC))
d.save("ask5", o, "모델을 어디에서 실행할지는 이 다섯 가지 질문에 위에서부터 답하면서 정해요. 첫째는 자료를 회사 밖으로 보내도 되는지예요. 회사 규칙이나 계약 때문에 안 된다면 클라우드는 후보에서 빠져요. 둘째는 인터넷이 없는 곳에서도 작동해야 하는지예요. 셋째는 작은 모델의 답으로 충분한지인데, 짐작하지 말고 실제 업무의 글을 넣어 보고 정해요. 넷째는 몇 명이 얼마나 자주 쓰는지예요. 여러 명이 동시에 쓰면 노트북 한 대로는 부족해요. 다섯째는 비용이에요. 클라우드는 쓴 만큼 요금을 내고, 로컬은 기기값과 전기료를 내면서 직접 관리도 해야 해요. 가끔 쓰는 업무라면 클라우드 요금이 적게 나올 때가 많아요.", part=("p4", "실행할 곳 정하기"))

o = d.page("vs", "4. 실행할 곳 정하기", "내 PC와 클라우드 API 비교")
R = [["질문이 가는 곳", "내 컴퓨터 안", "그 회사의 서버"], ["인터넷", "모델을 받은 뒤에는 없어도 돼요", "항상 필요해요"], ["모델 크기", "내 메모리에 들어가는 것만", "내 PC에서 실행하지 못하는 것도"], ["비용", "기기값, 전기료, 관리 시간", "쓴 만큼 요금"], ["속도", "내 컴퓨터 성능에 따라", "인터넷과 그 회사 서버에 따라"], ["모델이 바뀌는 때", "내가 새로 받을 때", "그 회사가 바꾸거나 없앨 때"]]
o.append(table(96, 200, 1728, [("", 360), ("내 PC (로컬)", 684), ("클라우드 API", 684)], R, fs=32, rowh=112, attrs=STAGGER(1, 80), colors={(0, 1): LOC, (1, 1): LOC, (2, 2): CLD}))
d.save("vs", o, "질문을 밖으로 보낼 수 없을 때 내 PC를 고르고, 큰 모델이 필요할 때 클라우드를 골라요. 표에서 색으로 칠한 곳이 그 이유예요. 로컬이라고 공짜는 아니에요. 메모리가 넉넉한 컴퓨터를 사야 하고, 전기료가 들고, 업데이트도 직접 해야 해요. 속도는 내 컴퓨터의 성능과 클라우드 서버의 상태에 따라 달라서 어느 쪽이 항상 빠르다고 말할 수 없어요. 마지막 줄은 놓치기 쉬워요. 받아 둔 모델 파일은 내가 지우기 전까지 그대로 있지만, 클라우드의 모델은 회사가 새 버전으로 바꾸거나 없앨 수 있어요.")

o = d.page("safe", "4. 실행할 곳 정하기", "로컬 모델을 써도 직접 관리할 것")
o.append(nbox(96, 230, 640, 560, "", LOC, order=None))
o.append(p(f"position:absolute;left:96px;top:250px;width:640px;text-align:center;font-size:34px;font-weight:700;color:{LOC}", "내 컴퓨터"))
for k, (a_, b_) in enumerate((("모델", "답을 만들어요"), ("입력 기록", "~/.ollama/history"), ("내가 만든 프로그램", "로그 파일, 저장한 답"))):
    o.append(nbox(136, 330 + k * 148, 560, 124, a_, INK if k == 0 else VAL, b_, order=None if k == 0 else 1, fs=32, mono=False))
for k, (h_, s_) in enumerate((("파일을 볼 수 있는 사람", "컴퓨터를 함께 쓰는 사람도 입력 기록을 열어 볼 수 있어요"), ("서버에 접속할 수 있는 범위", "기본은 내 컴퓨터뿐이에요. 외부에 열면 비밀번호 없이 접속돼요"), ("프로그램이 남기는 로그", "고객 이름과 전화번호가 로그 파일에 쌓일 수 있어요"))):
    y = 270 + k * 180
    o.append(f'<div{rise(2 + k)}>' + p(f"position:absolute;left:820px;top:{y}px;width:1004px;font-size:38px;font-weight:700;color:{VAL}", h_) + p(f"position:absolute;left:820px;top:{y + 60}px;width:1004px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", s_) + '</div>')
o.append(caption(850, "질문이 외부로 나가지 않아도, 내 컴퓨터에 남는 기록은 직접 관리해야 해요.", 5))
d.save("safe", o, "로컬 모델을 쓴다고 고객 정보 관리가 끝나지는 않아요. ollama run의 대화 화면에 입력한 글은 홈 폴더의 .ollama/history 파일에 남아요. 컴퓨터를 여러 명이 함께 쓰면 다른 사람도 그 파일을 열어 볼 수 있어요. Ollama 서버는 기본으로 내 컴퓨터에서 온 요청만 받아요. 설정을 바꿔 외부에 열면 접속한 사람이 비밀번호 없이 쓸 수 있으니 열지 마세요. 나중에 모델을 쓰는 프로그램을 만들 때도 고객 이름과 전화번호를 로그에 그대로 출력하지 않도록 해요.")

# ===== part 5
o = d.page("trap", "5. 오류와 틀린 답", "쉬는 날인데 찾아와 달라고 쓴 안내문")
ans = O("180-03").split("\n")[-1]
t = term("trap", [("you", "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."), ("ai", ans)], fs=42, lh=2.0, title="질문과 모델의 답")
o += [t.html(), t.ring(1, 1, "찾아오시면 감사하겠습니다.", ERR)]
y = 200 + t.h + 60
o.append(caption(y, "문장은 자연스럽지만 뜻이 틀렸어요. 고객이 쉬는 날에 찾아올 수 있어요.", 2, size=36))
o.append(caption(y + 90, "같은 질문을 여러 번 해 보고, 고객에게 보내는 글은 직원이 읽은 다음 보내요.", 3, size=36, color=LOC))
d.save("trap", o, "2파트에서 받은 답을 다시 읽어 보면 앞뒤가 맞지 않아요. 내일은 가게가 쉰다고 해 놓고 찾아와 달라고 인사해요. 이 모델은 노트북에서 실행할 수 있는 작은 모델이에요. 큰 모델도 틀리지만 작은 모델은 이런 실수가 더 잦아요. 같은 요청을 세 번 했더니 바로 쓸 수 있는 답은 한 번만 나왔어요. 4파트의 세 번째 질문이 작은 모델의 답으로 충분하냐는 것이었죠. 실제 업무의 글을 여러 번 넣어 보고 답하세요. 부족하면 사람이 고쳐 쓰거나 더 큰 모델을 써요.", part=("p5", "오류와 틀린 답"))

o = d.page("e_server", "5. 오류와 틀린 답", "could not connect: Ollama 서버가 꺼져 있을 때")
t = term("e_server", [("cmd", f"ollama run {M} 안녕"), ("err", O("180-11"))], fs=34, lh=1.9)
o += [t.html(), t.mark(1, 1, "could not connect", ERR)]
y = 200 + t.h + 50
t2 = term("e_server", [("cmd", "brew services start ollama")], y=y, x=96, w=844, fs=32, lh=1.9, title="macOS")
o += [f'<div{rise(2)}>' + t2.html() + '</div>', f'<div{rise(2)}>' + nbox(980, y, 844, t2.h, "시작 메뉴에서 Ollama 실행", LOC, "Windows는 앱을 켜면 서버도 켜져요", fs=34, mono=False) + '</div>']
o.append(caption(y + t2.h + 50, "ollama 명령은 서버에 요청만 보내요. 서버가 꺼져 있으면 답을 받지 못해요.", 3))
d.save("e_server", o, "이 오류는 Ollama 서버가 꺼져 있을 때 나와요. 답을 만드는 것은 서버라서, 서버가 꺼져 있으면 ollama 명령을 입력해도 연결할 곳이 없어요. 오류 메시지에 나온 ollama serve로도 서버를 켤 수 있지만, 그 터미널 창을 계속 열어 둬야 해요. macOS에서는 설치할 때처럼 brew services start를 실행하고, Windows에서는 시작 메뉴에서 Ollama를 켜세요. 그다음 같은 질문을 다시 보내면 돼요.")

o = d.page("e_model", "5. 오류와 틀린 답", "file does not exist: 모델 이름을 잘못 적었을 때")
t = term("e_model", [("cmd", "ollama run qwen3:4c 안녕"), ("err", O("180-12")), ("out", ""), ("cmd", "ollama ls")] + [("out", l) for l in O("180-04").split("\n")], fs=34, lh=1.8)
o += [t.html(), t.box(1, 0, "4c", ERR), t.mark(2, 1, "file does not exist", ERR), t.mark(3, len(t.rows) - 1, M, OK)]
o.append(caption(200 + t.h + 60, "ollama ls에 나온 이름을 그대로 복사해서 써요.", 3))
d.save("e_model", o, "이 오류는 그 이름의 모델이 없을 때 나와요. qwen3:4b를 qwen3:4c로 잘못 적었어요. 받아 둔 모델 가운데 그 이름이 없으면 ollama run은 먼저 Ollama 라이브러리에서 내려받으려고 해요. 그런데 라이브러리에도 없는 이름이라 file does not exist가 나왔어요. 내 파일이 지워졌다는 뜻은 아니에요. ollama ls를 실행해서 이름을 복사해 쓰세요. 잘못 적은 이름이 실제로 있는 모델이면 큰 파일을 받기 시작해요. 진행 막대가 나오면 Ctrl+C로 멈추고 이름부터 확인하세요.")

# ===== part 6
def job(sid, title, facts, pick, color, whyline, note, part=None):
    o = d.page(sid, "6. 업무에 적용하기", title)
    o.append(table(96, 200, 1060, [("질문", 420), ("이 업무에서는", 640)], facts, fs=32, rowh=112, attrs=STAGGER(1, 90)))
    o.append(f'<div{rise(2)}>' + nbox(1240, 260, 584, 260, pick, color, fs=48, mono=False) + '</div>')
    o.append(p(f"position:absolute;left:1240px;top:550px;width:584px;font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", whyline, rise(3)))
    d.save(sid, o, note, part=part)


job("j_memo", "상담 메모 요약은 내 PC에서 해요", [["회사 밖으로 보내도 되나요", "고객 전화번호가 있어서 안 돼요"], ["인터넷", "사무실이라 상관없어요"], ["작은 모델로 충분한가요", "두 줄로 줄인 글을 상담원이 고쳐요"], ["몇 명이 쓰나요", "상담원 한 명"], ["비용", "이미 있는 노트북을 써요"]], "내 PC", LOC, "첫 번째 질문에서 클라우드가 빠졌어요. 줄인 글은 상담원이 읽고 저장해요.",
    "첫 번째 업무는 상담 메모 요약이에요. 상담원이 통화 메모를 두 줄로 줄이고 싶어 해요. 메모에는 고객 전화번호가 있고, 이 쇼핑몰은 고객 정보를 회사 밖으로 보내지 않기로 했어요. 그래서 첫 번째 질문에서 클라우드가 빠져요. 쓰는 사람이 한 명이고 모델이 줄인 글을 상담원이 읽고 고치니, 작은 모델로도 시험해 볼 만해요. 실제 회사에서는 모델에 어떤 정보를 넣고 어디로 보내는지 적어서 개인정보 담당자에게 먼저 확인받으세요.", part=("p6", "업무에 적용하기"))
job("j_shop", "인터넷이 자주 끊기는 행사장에서 상품 설명하기", [["회사 밖으로 보내도 되나요", "공개한 상품 설명이라 괜찮아요"], ["인터넷", "행사장이라 자주 끊겨요"], ["작은 모델로 충분한가요", "상품 열 개로 먼저 시험해요"], ["몇 명이 쓰나요", "노트북 한 대"], ["비용", "이틀만 써요"]], "내 PC", LOC, "두 번째 질문에서 정해졌어요. 모델은 사무실에서 미리 받아 가요.",
    "두 번째 업무는 주말 문구 행사장에서 상품을 설명하는 일이에요. 상품 설명은 이미 공개한 글이라 외부로 보내도 괜찮아요. 그런데 행사장은 인터넷이 자주 끊겨서, 클라우드를 쓰면 끊길 때마다 고객이 기다려야 해요. 그래서 노트북에 모델을 받아 가요. 행사장에 도착해서 받으려고 하면 앞에서 본 no such host 오류가 날 수 있어요. 출발하기 전에 와이파이를 끄고 한 번 실행해 보세요. 가격처럼 틀리면 안 되는 값은 모델에 묻지 않고 상품 데이터에서 읽어요.")
job("j_mix", "회사 이름을 가리고 큰 모델로 쓰는 제안서 초안", [["회사 밖으로 보내도 되나요", "상대 회사 이름만 안 돼요"], ["인터넷", "사무실이라 항상 있어요"], ["작은 모델로 충분한가요", "글의 앞뒤가 자주 어긋났어요"], ["몇 명이 쓰나요", "한 명이 한 달에 두세 번"], ["비용", "가끔 쓰니 요금이 적어요"]], "나눠 쓰기", CLD, "이름은 내 PC에서 가리고, 가린 글만 클라우드에 보내요.",
    "세 번째 업무는 제휴 제안서 초안을 쓰는 일이에요. 글이 길어서 작은 모델로 써 보면 앞뒤가 자주 어긋나요. 한 달에 두세 번만 쓰니 클라우드 요금도 많이 나오지 않아요. 다만 상대 회사의 이름은 밖으로 보낼 수 없어요. 그래서 내 컴퓨터에서 이름을 가린 다음, 가린 글만 클라우드에 보내요. 이름이 모두 가려졌는지는 보내기 전에 사람이 확인해요. 세 업무의 조건은 연습하려고 지은 예예요. 실제로는 여러분 회사의 규칙을 먼저 확인하세요.")

d.trouble([["could not connect to ollama server", "Ollama 서버가 꺼져 있어요", "brew services start ollama, Windows는 앱 실행"],
           ["pull model manifest: file does not exist", "모델 이름을 잘못 적었어요", "ollama ls에 나온 이름을 복사해요"],
           ["dial tcp: lookup … no such host", "인터넷 없이 새 모델을 받으려고 했어요", "인터넷이 되는 곳에서 미리 받아요"],
           ["ollama cloud is disabled", "클라우드 기능을 끄고 cloud 모델을 골랐어요", "이름에 cloud가 없는 모델을 써요"],
           ["model '…' not found", "지우려는 모델이 목록에 없어요", "ollama ls로 이름을 확인해요"],
           ["컴퓨터가 느려졌어요", "모델이 메모리를 쓰고 있어요", "ollama stop 모델이름"]],
          "오늘 나온 오류를 메시지로 찾아보는 표예요. 실습하다 막히면 맨 위 두 줄부터 확인하세요. 서버가 꺼졌거나 이름을 잘못 적었을 때예요. 마지막 줄은 오류 메시지가 없는 경우예요. 모델이 메모리를 몇 GB 쓰고 있어서 컴퓨터가 느려진 거예요. 5분 동안 질문하지 않으면 자동으로 내려가고, ollama stop을 실행하면 바로 내려가요.", fs=26, rowh=104)
d.recap([("모델을 처음 받을 때", "ollama pull", "ollama pull 모델이름", LOC), ("질문할 때", "ollama run", 'ollama run 모델이름 "질문"', LOC), ("받아 둔 모델을 볼 때", "ollama ls", "디스크에 있는 파일과 크기", LOC),
         ("메모리를 볼 때", "ollama ps", "메모리에 올라온 모델과 쓰는 크기", LOC), ("메모리에서 내릴 때", "ollama stop", "ollama stop 모델이름", LOC), ("파일을 지울 때", "ollama rm", "ollama rm 모델이름", ERR)],
        "모델 이름에서 크기와 압축 방식을 읽고, Hugging Face에서 찾은 모델을 Ollama로 실행해요.",
        "오늘 쓴 명령을 상황별로 모았어요. 모델은 pull로 받고 run으로 질문해요. 디스크에 있는 모델은 ls로, 메모리에 올라온 모델은 ps로 봐요. stop은 메모리에서만 내리고 파일은 남겨요. rm은 파일을 지우니 다시 쓰려면 또 받아야 해요. 다음 강의에서는 오늘 복사해서 쓴 긴 모델 이름을 읽고, 새 모델을 직접 골라 받아요.")
d.cheatsheet("로컬 LLM 시작하기", ("명령", LOC, [("ollama --version", "설치 확인"), ("ollama pull 이름", "모델 파일 받기. 인터넷이 필요해요"), ("ollama run 이름", "대화 화면 열기. 끝낼 때 /bye"), ('ollama run 이름 "질문"', "한 번 질문하고 끝내기"), ("ollama ls", "디스크에 받아 둔 모델"), ("ollama ps", "메모리에 올라온 모델"), ("ollama stop 이름", "메모리에서 내리기"), ("ollama rm 이름", "파일 지우기")]),
             ("실행할 곳 정하기", VAL, [("자료", "외부로 보낼 수 없으면 내 PC나 회사 서버"), ("인터넷", "없어도 작동해야 하면 내 PC, 휴대폰, 브라우저"), ("답의 품질", "실제 업무의 글을 여러 번 넣어 보고 정해요"), ("사용량", "여러 명이 함께 쓰면 회사 서버나 클라우드"), ("비용", "요금을 기기값, 전기료, 관리 시간과 비교해요"), ("cloud 이름", "Ollama 회사의 서버에서 실행돼요"), ("내 컴퓨터", "입력 기록과 로그를 누가 볼 수 있는지 확인해요"), ("실무에서", "어떤 정보를 어디로 보내는지 적어 확인받아요")]),
             "오늘 내용을 한 장으로 모았어요. 왼쪽에는 명령을, 오른쪽에는 모델을 실행할 곳을 정할 때 확인할 것을 적었어요. 오른쪽 맨 아래는 회사에서 더 해야 하는 일이에요. 어떤 정보를 어느 회사로 보내고 그 회사가 얼마나 보관하는지 적어서 담당자에게 확인받아요. 클라우드 API를 쓴다면 보낸 글을 학습에 쓰는지도 함께 확인하세요.", kw=(370, 210))

ORDER = ["cover", "toc", "offline", "where", "five", "install", "pull", "run", "ls_ps", "try_off", "still", "cloud", "ask5", "vs", "safe", "trap", "e_server", "e_model", "j_memo", "j_shop", "j_mix", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", LOC, "들어가기", "offline", "five"), ("Tool", BL, "설치하고 질문하기", "install", "ls_ps"), ("Lock", PUR, "인터넷 없이 질문하기", "try_off", "cloud"), ("Search", OR, "실행할 곳 정하기", "ask5", "safe"), ("Warning", RED, "오류와 틀린 답", "trap", "e_model"), ("Settings", GR, "업무에 적용하기", "j_memo", "j_mix")],
         "오늘은 여섯 파트로 진행해요. 먼저 인터넷이 끊겨도 모델이 답하는 것을 보고, Ollama를 설치해서 직접 질문해요. 와이파이를 끄고 같은 질문을 다시 한 다음, 모델을 실행할 곳을 정하는 다섯 가지 질문을 배워요. 마지막에는 자주 나는 오류를 해결하고, 배운 질문을 업무 세 가지에 적용해 봐요.")
