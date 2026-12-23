"""Generates every slide of "로컬 LLM은 언제 쓰나요" (로컬 LLM 시작하기 1강) and slides/deck.json.

Story: the internet is off, curl fails, and a model on this computer still answers. Part 1 shows that scene and the five
places a model can run. Part 2 installs Ollama and asks the first question. Part 3 goes offline on purpose and shows what
still needs the internet (pull, :cloud). Part 4 picks a place by five questions. Part 5 is errors and the quality trap
(a closing notice that thanks visitors for coming). Part 6 is three real jobs.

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
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요."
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
       p("position:absolute;left:1070px;top:690px;width:720px;text-align:center;font-size:32px;font-weight:700;color:#7EE787", "그래도 답해요", rise(3))]
d.cover(["로컬 LLM은", "언제 쓰나요"], ["내 컴퓨터에 모델을 받아 묻고", "어디서 돌릴지 이유를 들어 골라요"], art,
        "오늘은 언어 모델을 내 컴퓨터에 받아서 써 봐요. 챗봇 사이트는 질문이 인터넷을 건너 그 회사 서버로 가요. 로컬 모델은 파일을 받아 두면 내 컴퓨터가 직접 답을 만들어요. 그래서 인터넷이 끊겨도 답해요. 설치하고 물어본 다음, 어떤 일을 내 컴퓨터에 맡기고 어떤 일을 클라우드에 맡길지 다섯 가지 질문으로 정해요.")

# ===== part 1
o = d.page("offline", "1. 들어가기", "인터넷이 끊겼는데 모델은 답했어요")
rows = [("cmd", "curl -sS -m 5 -I https://ollama.com"), ("err", O("180-06")), ("out", ""), ("cmd", ASK)] + ai(O("180-07"))
t = term("offline", rows, fs=34, lh=1.8)
o += [t.html(), t.mark(1, t.find("Could not"), "Could not resolve host", ERR), t.mark(2, len(t.rows) - 1, O("180-07"), LOC)]
o.append(caption(200 + t.h + 60, "위는 바깥 주소로 나가지 못했다는 오류예요. 아래는 같은 때에 내 컴퓨터의 모델이 쓴 답이에요.", 3))
d.save("offline", o, "바깥 인터넷을 막아 놓고 두 가지를 해 봤어요. 첫 줄은 ollama.com에 접속해 보는 curl이에요. 주소를 찾지 못했다는 오류가 나요. 인터넷이 안 되는 게 맞아요. 바로 아래에서 모델에게 안내문을 부탁했더니 답이 나왔어요. 질문이 바깥으로 나가지 않고 내 컴퓨터 안에서 처리됐다는 뜻이에요. 답 문장이 조금 어색한 것도 보이죠. 이 이야기는 5파트에서 다시 해요. 인터넷은 시험용 Ollama 서버의 바깥 연결만 막아서 끊었어요." + RUNN, part=("p1", "들어가기"))

o = d.page("where", "1. 들어가기", "챗봇 사이트는 질문을 보내고, 로컬 모델은 파일을 받아 와요")
for y, c, a_, b_, cap in ((230, CLD, "질문 글", "회사 서버의 모델", "질문이 내 컴퓨터를 떠나요"), (580, LOC, "모델 파일 2.5GB", "내 컴퓨터의 모델", "한 번 받으면 질문은 안에 남아요")):
    n = 1 if c == CLD else 2
    left, right = ("내 컴퓨터", "클라우드") if c == CLD else ("Ollama 라이브러리", "내 컴퓨터")
    o.append(nbox(96, y, 480, 200, left, GRAY if c == LOC else INK, order=n, fs=36, mono=False))
    o.append(nbox(1344, y, 480, 200, right, c, b_, order=n, fs=36, mono=False))
    o.append(arrow(596, y + 100, 1324, y + 100, c, n, 6, 22, wipe=True))
    o.append(label(960, y + 60, a_, c, n, 30, mono=False))
    o.append(p(f"position:absolute;left:596px;top:{y + 122}px;width:728px;text-align:center;font-size:28px;font-weight:700;color:{c}", cap, fade(n)))
d.save("where", o, "두 방식은 오가는 것이 달라요. 위는 챗봇 사이트예요. 내가 쓴 질문 글이 인터넷을 건너 회사 서버로 가고, 거기 있는 큰 모델이 답을 만들어 보내요. 아래는 오늘 할 로컬 방식이에요. Ollama라는 프로그램이 모델 파일을 한 번 받아 와요. 그 뒤로는 질문도 답도 내 컴퓨터 안에서 오가요. LLM은 글을 이어 쓰는 모델이라고만 알아 둬요. 어떻게 이어 쓰는지는 다음 과목 LLM API와 프롬프팅 1강에서 봐요.")

o = d.page("five", "1. 들어가기", "모델을 돌리는 자리는 다섯 곳이에요")
PL = [("클라우드 API", "회사 서버", CLD, "사용한 만큼 요금"), ("우리 서버", "회사가 빌리거나 산 GPU", SLATE, "여러 사람이 함께"), ("내 PC", "노트북, 데스크톱", LOC, "오늘 하는 것"),
      ("휴대폰", "앱이나 운영체제 안", SLATE, "작은 모델만"), ("브라우저", "웹 페이지 안", SLATE, "설치 없이")]
for k, (h_, s_, c, cap) in enumerate(PL):
    x = 96 + k * 352
    o.append(nbox(x, 330, 320, 220, h_, c, s_, order=1, fs=36, mono=False, attrs=DELAY(k * 90), fill="#EAF6FA" if c == LOC else "#FFFFFF"))
    o.append(p(f"position:absolute;left:{x}px;top:570px;width:320px;text-align:center;font-size:28px;font-weight:700;color:{c}", cap, fade(1)))
o.append(p(f"position:absolute;left:96px;top:240px;font-size:28px;font-weight:700;color:{GRAY}", "내 기기에서 멀어요"))
o.append(p(f"position:absolute;left:1424px;top:240px;width:400px;text-align:right;font-size:28px;font-weight:700;color:{GRAY}", "손안의 기기예요"))
o.append(arrow(400, 262, 1530, 262, GRAY, None, 4, 16))
o.append(caption(700, "오른쪽으로 갈수록 자료가 밖으로 덜 나가고, 돌릴 수 있는 모델은 작아져요.", 2))
o.append(caption(766, "휴대폰과 브라우저는 로컬 모델 골라 쓰기 4강에서 해요.", 2, color=GRAY, size=26))
d.save("five", o, "모델을 돌리는 자리는 크게 다섯 곳이에요. 왼쪽 클라우드 API는 다른 회사 서버에 맡기고 쓴 만큼 돈을 내요. 우리 서버는 회사가 그래픽 카드가 든 서버를 빌리거나 사서 여러 사람이 함께 써요. 가운데가 오늘 하는 내 PC예요. 휴대폰은 앱이나 운영체제에 든 작은 모델이고, 브라우저는 웹 페이지 안에서 돌아가요. 오른쪽으로 갈수록 자료가 밖으로 나갈 일이 줄지만, 기기가 작아서 큰 모델은 못 돌려요. 어느 자리가 늘 좋은 것은 아니에요. 4파트에서 고르는 질문을 봐요.")

# ===== part 2
o = d.page("install", "2. 설치하고 묻기", "Ollama를 설치하고 서버를 켜 둬요")
t1 = term("install", [("cmd", "brew install ollama"), ("cmd", "brew services start ollama")], y=200, fs=36, title="macOS 터미널", lh=1.8)
t2 = term("install", [("cmd2", "winget install --id Ollama.Ollama -e")], y=200 + t1.h + 30, fs=36, title="Windows PowerShell", lh=1.8)
y3 = 200 + t1.h + t2.h + 60
t3 = term("install", [("cmd", "ollama --version"), ("ok", O("180-01"))], y=y3, fs=36, title="설치 확인", lh=1.8)
o += [t1.html(), t2.html(), f'<div{rise(2)}>' + t3.html() + '</div>', t1.tag(1, 1, "뒤에서 계속 도는 서버", LOC), t3.mark(3, 1, "0.40.25", OK)]
o.append(why("모델 파일을 받고, 올리고, 묻는 일을 명령 하나로 맡길 수 있어요", 3))
d.save("install", o, "Ollama는 모델 파일을 받아서 실행해 주는 프로그램이에요. macOS는 Homebrew로 설치하고, brew services start로 서버를 켜 둬요. Windows는 PowerShell에서 winget으로 설치하면 서버가 저절로 켜져요. 서버는 뒤에서 계속 돌면서 모델을 메모리에 올리고 답을 만들어요. 우리가 치는 ollama 명령은 그 서버에 부탁을 보내요. 설치가 끝나면 버전을 확인해요. 여러분 화면의 버전이 더 높아도 괜찮아요.", part=("p2", "설치하고 묻기"))

o = d.page("pull", "2. 설치하고 묻기", "ollama pull로 모델 파일을 한 번 받아요")
rows = [("cmd", f"ollama pull {M}")] + [("ok" if l == "success" else "out", l) for l in O("180-02").split("\n")]
t = term("pull", rows, fs=38, lh=1.8)
o += [t.html(), t.under(1, 0, M, LOC), t.box(2, len(rows) - 1, "success", OK)]
cy = 200 + t.h + 60
o.append(caption(cy, "약 2.5GB라 처음에는 몇 분 걸려요. 인터넷이 필요한 일은 여기까지예요.", 3))
o.append(caption(cy + 66, "이름이 긴 까닭은 다음 강의에서 조각조각 읽어 봐요. 오늘은 복사해서 써요.", 3, color=GRAY, size=26))
d.save("pull", o, "ollama pull 뒤에 모델 이름을 적으면 파일을 받아요. 이 과정에서 계속 쓸 모델은 qwen3 4b예요. 크기가 약 2.5GB라 처음 받을 때는 진행 막대가 나오고 몇 분 걸려요. 화면은 이미 받은 컴퓨터에서 다시 친 결과라 짧아요. success가 나오면 다 받은 거예요. 이름이 길죠. 만든 곳, 크기, 용도, 압축 방식이 한 이름에 들어 있어서 그래요. 다음 강의에서 하나씩 읽어요. 수업 전에 집이나 사무실에서 미리 받아 두면 좋아요." + RUNN)

o = d.page("run", "2. 설치하고 묻기", "ollama run 뒤에 모델 이름과 질문을 적어요")
t = term("run", [("cmd", ASK)] + ai(O("180-03")), fs=30, lh=1.9)
o += [t.html(), t.mark(1, 0, M, LOC), t.under(2, 0, '"내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."', VAL), t.rows_band(3, t.find("내일은 가게가 쉰다는"), len(t.rows) - 1, LOC)]
cy = 200 + t.h + 50
o.append(caption(cy, "질문을 빼고 이름까지만 치면 대화 화면이 열려요. 나올 때는 /bye를 쳐요.", 4))
o.append(why("질문을 큰따옴표로 묶어야 빈칸이 있어도 한 덩어리로 넘어가요", 4))
d.save("run", o, "ollama run 다음에 모델 이름, 그다음에 큰따옴표로 묶은 질문을 적어요. 답을 찍고 바로 끝나요. 한 문장으로 써 달라고 했는데 앞에 설명을 한 줄 붙였어요. 작은 모델은 부탁을 이렇게 조금씩 어기기도 해요. 질문을 빼고 모델 이름까지만 치면 대화 화면이 열려서 이어서 물을 수 있어요. 그 화면에서 나올 때는 슬래시 바이를 쳐요." + RUNN)

o = d.page("ls_ps", "2. 설치하고 묻기", "ls는 받아 둔 파일, ps는 지금 메모리에 올라온 모델이에요")
t1 = term("ls_ps", [("cmd", "ollama ls")] + [("out", l) for l in O("180-04").split("\n")], fs=30, lh=1.7, title="터미널 · 디스크에 있는 것")
y2 = 200 + t1.h + 36
t2 = term("ls_ps", [("cmd", "ollama ps")] + [("out", l) for l in O("180-05").split("\n")], y=y2, fs=30, lh=1.7, title="터미널 · 메모리에 있는 것")
o += [t1.html(), t2.html(), t1.mark(1, 2, "2.5 GB", LOC), t2.mark(2, 2, "3.2 GB", VAL), t2.box(3, 2, "4 minutes from now", GRAY)]
o.append(caption(y2 + t2.h + 44, "5분 동안 안 쓰면 메모리에서 저절로 내려가요. 파일은 디스크에 그대로 남아요.", 3))
d.save("ls_ps", o, "ollama ls는 디스크에 받아 둔 모델 목록이에요. 파일이 2.5GB예요. ollama ps는 지금 메모리에 올라와 답할 준비가 된 모델이에요. 여기는 3.2GB로 파일보다 커요. 왜 더 큰지는 3강에서 셈해 봐요. 맨 오른쪽 칸은 언제 메모리에서 내려갈지예요. 기본은 마지막으로 쓴 뒤 5분이에요. 지금 바로 내리고 싶으면 ollama stop 뒤에 모델 이름을 적어요. 여러분 화면의 숫자는 컴퓨터마다 달라요." + RUNN)

# ===== part 3
o = d.page("try_off", "3. 인터넷 없이 묻기", "와이파이를 끄고 같은 질문을 다시 해요")
ST = [("1", "와이파이를 꺼요", "메뉴 막대나 작업 표시줄에서"), ("2", "curl로 끊긴 걸 확인해요", "오류가 나와야 맞아요"), ("3", "ollama run으로 물어요", "답이 나오면 로컬이에요"), ("4", "와이파이를 다시 켜요", "잊기 쉬워요")]
for k, (n, a_, b_) in enumerate(ST):
    y = 210 + k * 176
    o.append(f'<div{rise(k + 1)}>' + badge(96, y + 24, n, LOC, None, 84) + p(f"position:absolute;left:230px;top:{y + 8}px;font-size:46px;font-weight:700;color:{INK};white-space:nowrap", a_)
             + p(f"position:absolute;left:230px;top:{y + 76}px;font-size:30px;color:{SUB};white-space:nowrap", b_) + '</div>')
t = term("try_off", [("cmd", "curl -sS -m 5 -I https://ollama.com"), ("err", O("180-06"))], x=980, y=340, w=844, fs=28, lh=1.9)
o += [f'<div{rise(2)}>' + t.html() + '</div>']
d.save("try_off", o, "직접 해 볼 차례예요. 모델을 다 받은 뒤에 해요. 와이파이를 끄고, curl로 바깥에 못 나가는 것부터 확인해요. 오른쪽 오류가 나와야 제대로 끊긴 거예요. 랜선이 꽂혀 있으면 랜선도 빼요. 그다음 아까 그 질문을 다시 해요. 답이 나오면 지금 이 답은 내 컴퓨터가 만든 거예요. 끝나면 와이파이를 다시 켜요. 회사 컴퓨터라 네트워크를 끄기 어려우면 첫 장의 화면으로 대신해요.", part=("p3", "인터넷 없이 묻기"))

o = d.page("still", "3. 인터넷 없이 묻기", "새 모델 받기는 인터넷이 있어야 해요")
rows = [("cmd", "ollama pull qwen3:0.6b")] + [("err", O("180-08"))]
t = Term(96, 200, 1728, rows, fs=30, lh=1.7, sid="still")
o += [t.html(), t.mark(1, t.find("no such host"), "no such host", ERR)]
y = 200 + t.h + 70
o.append(table(96, y, 1728, [("인터넷 없이 돼요", 864), ("인터넷이 필요해요", 864)], [["받아 둔 모델에 묻기", "새 모델 받기 (pull)"], ["받아 둔 모델 목록 보기 (ls)", "Ollama 새 버전 설치"], ["모델 지우기 (rm)", "이름에 cloud가 붙은 모델에 묻기"]], fs=32, rowh=92, colors={(2, 1): CLD}, attrs=STAGGER(2)))
d.save("still", o, "인터넷이 끊긴 채로 아직 안 받은 모델을 받으려고 하면 이런 오류가 나요. 끝의 no such host는 받을 곳의 주소를 찾지 못했다는 말이에요. 인터넷이 없는 곳에서 쓰려면 미리 받아 두어야 해요. 아래 표에서 오른쪽 맨 아래 줄을 보세요. Ollama로 실행해도 이름에 cloud가 붙은 모델은 인터넷이 필요해요. 다음 장에서 봐요.")

o = d.page("cloud", "3. 인터넷 없이 묻기", "이름에 cloud가 붙으면 Ollama로 실행해도 로컬이 아니에요")
rows = [("cmd", "ollama run gpt-oss:20b-cloud 안녕"), ("err", O("180-09"))]
t = term("cloud", rows, fs=32, lh=1.8, title="터미널 · 클라우드 기능을 끈 서버")
o += [t.html(), t.mark(1, 0, "-cloud", CLD), t.mark(2, 1, "ollama cloud is disabled", ERR)]
y = 200 + t.h + 50
o.append(caption(y, "질문이 Ollama 회사 서버로 가는 모델이에요. 밖에 보내면 안 되는 자료라면 기능 자체를 꺼 둬요.", 3))
c = Code(96, y + 80, 1728, '{\n  "disable_ollama_cloud": true\n}', title="server.json", lang="json", fs=34, path="~/.ollama", sid="cloud")
o += [f'<div{rise(4)}>' + c.html() + '</div>', c.mark(4, 1, "true", OK)]
o.append(why("실수로 클라우드 모델 이름을 쳐도 질문이 나가지 않아요", 4))
d.save("cloud", o, "오늘 가장 헷갈리기 쉬운 부분이에요. Ollama에는 내 컴퓨터에서 도는 모델과 Ollama 회사 서버에서 도는 모델이 함께 있어요. 이름에 cloud가 붙은 쪽은 회사 서버에서 돌아요. 명령은 똑같이 ollama run이라 로컬로 착각하기 쉬워요. 밖에 보내면 안 되는 자료를 다루는 컴퓨터라면 클라우드 기능을 꺼 둬요. 홈 폴더의 .ollama 폴더에 server.json 파일을 만들고 이 세 줄을 넣은 뒤 Ollama를 다시 켜요. 이미 파일이 있으면 이 줄만 더해요. 위 오류는 클라우드 기능을 끈 서버에 물었을 때 실제로 나온 메시지예요.")

# ===== part 4
o = d.page("ask5", "4. 자리 고르기", "다섯 가지를 차례로 물어요")
QS = [["밖에 보내도 되는 자료인가요?", "안 되면 내 PC나 우리 서버"], ["인터넷이 없어도 돼야 하나요?", "그렇다면 내 PC, 휴대폰, 브라우저"], ["작은 모델의 답으로 충분한가요?", "모자라면 클라우드 API의 큰 모델"], ["하루에 몇 번, 몇 명이 쓰나요?", "여러 명이 함께면 우리 서버나 클라우드"], ["요금과 기기값 중 무엇이 부담인가요?", "가끔이면 요금, 온종일이면 기기값과 견줘요"]]
o.append(table(96, 196, 1728, [("질문", 800), ("답에 따라", 928)], QS, fs=36, rowh=120, attrs=STAGGER(1, 90), colors={(k, 0): INK for k in range(5)}))
o.append(caption(930, "첫 질문에서 막히면 나머지는 볼 필요가 없어요.", 2, color=LOC))
d.save("ask5", o, "모델을 어디서 돌릴지 정할 때 이 다섯 가지를 위에서부터 물어요. 첫째, 이 자료를 밖에 보내도 되는지예요. 회사 규칙이나 계약에서 안 된다고 하면 클라우드는 후보에서 빠져요. 둘째, 인터넷이 없는 곳에서도 돌아야 하는지예요. 셋째, 작은 모델의 답으로 충분한지예요. 이건 짐작하지 말고 직접 물어보고 정해요. 넷째, 쓰는 사람과 횟수예요. 내 노트북은 한 번에 한 사람 몫이에요. 다섯째, 돈이에요. 클라우드는 쓴 만큼 내고, 로컬은 기기값과 전기료, 관리하는 시간이 들어요.", part=("p4", "자리 고르기"))

o = d.page("vs", "4. 자리 고르기", "내 PC와 클라우드는 잘하는 일이 달라요")
R = [["질문이 가는 곳", "내 컴퓨터 안", "그 회사의 서버"], ["인터넷", "받은 뒤에는 없어도 돼요", "늘 필요해요"], ["모델 크기", "내 메모리에 들어가는 것만", "내 PC에 못 올리는 큰 모델도"], ["돈", "기기값, 전기료, 관리 시간", "쓴 만큼 요금"], ["빠르기", "내 컴퓨터에 달렸어요", "인터넷과 그 회사 서버에 달렸어요"], ["모델이 바뀌는 때", "내가 새로 받을 때", "회사가 바꾸거나 없앨 때"]]
o.append(table(96, 200, 1728, [("", 360), ("내 PC (로컬)", 684), ("클라우드 API", 684)], R, fs=32, rowh=112, attrs=STAGGER(1, 80), colors={(0, 1): LOC, (1, 1): LOC, (2, 2): CLD}))
d.save("vs", o, "두 자리를 나란히 놓고 봐요. 색이 진한 칸이 그쪽을 고르는 가장 흔한 까닭이에요. 자료를 밖에 보내지 않아야 하거나 인터넷이 없어도 돼야 하면 내 PC예요. 어려운 일이라 큰 모델이 필요하면 클라우드예요. 로컬이 공짜는 아니에요. 메모리가 넉넉한 컴퓨터를 사야 하고, 돌리는 동안 전기를 쓰고, 업데이트도 직접 해요. 빠르기도 어느 쪽이 늘 낫다고 말할 수 없어요. 맨 아래 줄은 놓치기 쉬워요. 받아 둔 모델 파일은 내가 지우기 전까지 그대로라, 어제와 같은 모델로 내일도 일해요.")

o = d.page("safe", "4. 자리 고르기", "로컬이라고 저절로 안전하지는 않아요")
o.append(nbox(96, 230, 640, 560, "", LOC, order=None))
o.append(p(f"position:absolute;left:96px;top:250px;width:640px;text-align:center;font-size:34px;font-weight:700;color:{LOC}", "내 컴퓨터"))
for k, (a_, b_) in enumerate((("모델", "답을 만들어요"), ("입력 기록", "~/.ollama/history"), ("내가 만든 프로그램", "로그 파일, 저장한 답"))):
    o.append(nbox(136, 330 + k * 148, 560, 124, a_, INK if k == 0 else VAL, b_, order=None if k == 0 else 1, fs=32, mono=False))
for k, (h_, s_) in enumerate((("파일을 볼 수 있는 사람", "컴퓨터를 함께 쓰면 기록도 함께 보여요"), ("서버를 열어 둔 범위", "기본은 내 컴퓨터에서만 접속돼요. 밖에 열면 누구나 물을 수 있어요"), ("프로그램이 남기는 것", "고객 이름이 로그 파일에 그대로 쌓일 수 있어요"))):
    y = 270 + k * 180
    o.append(f'<div{rise(2 + k)}>' + p(f"position:absolute;left:820px;top:{y}px;width:1004px;font-size:38px;font-weight:700;color:{VAL}", h_) + p(f"position:absolute;left:820px;top:{y + 60}px;width:1004px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", s_) + '</div>')
o.append(caption(850, "질문이 밖으로 안 나가는 것까지가 로컬의 몫이에요. 안쪽은 직접 챙겨요.", 5))
d.save("safe", o, "로컬 모델을 쓰면 질문이 다른 회사 서버로 가지 않아요. 하지만 그것으로 끝은 아니에요. ollama run의 대화 화면에서 친 말은 홈 폴더의 .ollama/history 파일에 남아요. 컴퓨터를 여럿이 쓰면 그 파일도 볼 수 있어요. Ollama 서버는 기본으로 내 컴퓨터에서만 접속을 받아요. 설정을 바꿔 바깥에 열면 비밀번호 없이 누구나 물을 수 있으니 열지 않아요. 나중에 직접 만들 프로그램도 마찬가지예요. 고객 이름과 전화번호를 로그에 그대로 적으면 자료가 다른 파일로 새는 거예요.")

# ===== part 5
o = d.page("trap", "5. 오류와 함정", "쉬는 날 안내문이 와 달라고 인사해요")
ans = O("180-03").split("\n")[-1]
t = term("trap", [("you", "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."), ("ai", ans)], fs=42, lh=2.0, title="질문과 모델의 답")
o += [t.html(), t.ring(1, 1, "찾아오시면 감사하겠습니다.", ERR)]
y = 200 + t.h + 60
o.append(caption(y, "글은 매끄러운데 뜻이 틀렸어요. 쉬는 날에 찾아오면 문이 닫혀 있어요.", 2, size=36))
o.append(caption(y + 90, "작은 모델은 이런 실수를 더 자주 해요. 손님에게 나가는 글은 사람이 읽고 보내요.", 3, size=36, color=LOC))
d.save("trap", o, "2파트에서 받은 답을 다시 읽어 봐요. 내일은 가게가 쉬어요, 찾아오시면 감사하겠습니다. 문장은 매끄러운데 앞뒤가 안 맞아요. 쉬는 날인데 찾아와 달라고 해요. 이 모델은 노트북에서 돌아가는 작은 모델이에요. 큰 모델도 틀리지만 작은 모델은 이런 실수가 더 잦아요. 그래서 네 번째 파트의 셋째 질문, 작은 모델의 답으로 충분한가요를 꼭 직접 확인해요. 충분하지 않으면 사람이 고쳐 쓰거나 더 큰 모델을 써요." + RUNN, part=("p5", "오류와 함정"))

o = d.page("e_server", "5. 오류와 함정", "could not connect는 서버가 꺼져 있다는 말이에요")
t = term("e_server", [("cmd", f"ollama run {M} 안녕"), ("err", O("180-11"))], fs=34, lh=1.9)
o += [t.html(), t.mark(1, 1, "could not connect", ERR)]
y = 200 + t.h + 50
t2 = term("e_server", [("cmd", "brew services start ollama")], y=y, x=96, w=844, fs=32, lh=1.9, title="macOS")
o += [f'<div{rise(2)}>' + t2.html() + '</div>', f'<div{rise(2)}>' + nbox(980, y, 844, t2.h, "시작 메뉴에서 Ollama 실행", LOC, "Windows는 앱을 켜면 서버도 켜져요", fs=34, mono=False) + '</div>']
o.append(caption(y + t2.h + 50, "명령은 부탁만 하고, 답은 뒤에서 도는 서버가 만들어요.", 3))
d.save("e_server", o, "ollama 명령은 뒤에서 도는 서버에 부탁을 보내요. 서버가 꺼져 있으면 연결할 수 없다는 오류가 나요. 오류 문장은 ollama serve를 치라고 하는데, 그 명령은 터미널 창 하나를 계속 차지해요. macOS는 설치할 때처럼 brew services start를 치고, Windows는 시작 메뉴에서 Ollama 앱을 켜요. 그다음 같은 질문을 다시 보내요.")

o = d.page("e_model", "5. 오류와 함정", "file does not exist는 그런 이름의 모델이 없다는 말이에요")
t = term("e_model", [("cmd", "ollama run qwen3:4c 안녕"), ("err", O("180-12")), ("out", ""), ("cmd", "ollama ls")] + [("out", l) for l in O("180-04").split("\n")], fs=34, lh=1.8)
o += [t.html(), t.box(1, 0, "4c", ERR), t.mark(2, 1, "file does not exist", ERR), t.mark(3, len(t.rows) - 1, M, OK)]
o.append(caption(200 + t.h + 60, "받아 둔 이름을 ls로 보고 그대로 복사해요.", 3))
d.save("e_model", o, "모델 이름을 qwen3:4c로 잘못 쳤어요. ollama run은 받아 둔 모델에 그 이름이 없으면 먼저 받으려고 해요. 받을 곳에도 그런 이름이 없어서 file does not exist가 나와요. 내 파일이 없어졌다는 뜻이 아니에요. ollama ls로 받아 둔 이름을 보고 그대로 복사해서 써요. 이름을 틀렸는데 우연히 있는 모델이면 갑자기 큰 파일을 받기 시작하니, 진행 막대가 나오면 Ctrl+C로 멈추고 이름을 확인해요.")

# ===== part 6
def job(sid, title, facts, pick, color, whyline, note, part=None):
    o = d.page(sid, "6. 실제 상황", title)
    o.append(table(96, 200, 1060, [("물어볼 것", 420), ("이 일에서는", 640)], facts, fs=32, rowh=112, attrs=STAGGER(1, 90)))
    o.append(f'<div{rise(2)}>' + nbox(1240, 260, 584, 260, pick, color, fs=48, mono=False) + '</div>')
    o.append(p(f"position:absolute;left:1240px;top:550px;width:584px;font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", whyline, rise(3)))
    d.save(sid, o, note, part=part)


job("j_memo", "상담 메모 요약은 내 PC에서 해요", [["밖에 보내도 되나요", "전화번호가 있어 안 돼요"], ["인터넷", "있어도 되고 없어도 돼요"], ["작은 모델로 충분한가요", "두 줄 요약은 사람이 읽고 고쳐요"], ["몇 명이 쓰나요", "상담 직원 한 명"], ["돈", "이미 있는 노트북이에요"]], "내 PC", LOC, "첫 질문에서 클라우드가 빠졌어요. 요약은 직원이 확인하고 저장해요.",
    "첫 번째 일이에요. 상담 직원이 통화 메모를 두 줄로 줄이고 싶어 해요. 메모에는 손님 전화번호가 있고, 이 가게는 손님 정보를 밖에 보내지 않기로 했어요. 첫 질문에서 클라우드가 빠져요. 쓰는 사람이 한 명이고 요약은 직원이 읽고 고치니 작은 모델로도 해 볼 만해요. 그래서 내 PC예요. 실제 회사에서는 개인정보를 어떻게 다룰지 담당자에게 먼저 확인해요.", part=("p6", "실제 상황"))
job("j_shop", "행사장 계산대 도우미는 인터넷이 없어도 돌아야 해요", [["밖에 보내도 되나요", "메뉴 설명이라 괜찮아요"], ["인터넷", "행사장이라 자주 끊겨요"], ["작은 모델로 충분한가요", "메뉴 열 개 설명이면 시험해 봐요"], ["몇 명이 쓰나요", "계산대 한 대"], ["돈", "이틀만 써요"]], "내 PC", LOC, "두 번째 질문이 정했어요. 모델은 가게에서 미리 받아 가요.",
    "두 번째 일은 주말 행사장이에요. 자료는 메뉴 설명이라 밖에 보내도 돼요. 하지만 행사장 인터넷이 자주 끊겨요. 끊길 때마다 멈추면 손님이 기다려요. 그래서 노트북에 모델을 받아서 가요. 행사장에 가서 받으려고 하면 앞에서 본 no such host를 만나요. 가기 전에 와이파이를 끄고 한 번 돌려 봐요. 가격처럼 틀리면 안 되는 값은 모델에게 묻지 않고 표에서 읽어요.")
job("j_mix", "제휴 제안서 초안은 큰 모델에 맡기고 이름은 빼고 보내요", [["밖에 보내도 되나요", "상대 회사 이름만 빼면 돼요"], ["인터넷", "사무실이라 늘 있어요"], ["작은 모델로 충분한가요", "해 보니 앞뒤가 자주 안 맞았어요"], ["몇 명이 쓰나요", "한 달에 두세 번"], ["돈", "가끔이라 요금이 적어요"]], "섞어 쓰기", CLD, "이름은 내 PC에서 가리고, 가린 글만 클라우드에 보내요.",
    "세 번째 일은 제휴 제안서 초안이에요. 길고 앞뒤가 맞아야 하는 글이라 작은 모델로는 모자란다고 가정했어요. 한 달에 두세 번이라 클라우드 요금도 크지 않아요. 걸리는 것은 상대 회사 이름이에요. 이름을 내 컴퓨터에서 가리고 가린 글만 클라우드에 보내면 두 자리를 섞어 쓸 수 있어요. 가리는 일은 모델에게만 맡기지 않고, 보내기 전에 사람이 확인해요. 세 일의 조건은 자리를 고르는 연습을 하려고 지은 예예요. 여러분 회사의 규칙이 먼저예요.")

d.trouble([["could not connect to ollama server", "Ollama 서버가 꺼져 있어요", "brew services start ollama, Windows는 앱 실행"],
           ["pull model manifest: file does not exist", "모델 이름에 오타가 있어요", "ollama ls의 이름을 복사해요"],
           ["dial tcp: lookup … no such host", "인터넷이 끊긴 채 새 모델을 받아요", "인터넷이 있는 곳에서 미리 받아요"],
           ["ollama cloud is disabled", "클라우드 기능을 끈 채 cloud 모델을 불러요", "cloud가 없는 이름을 써요"],
           ["model '…' not found", "지우려는 모델이 목록에 없어요", "ollama ls로 이름을 확인해요"],
           ["컴퓨터가 느려졌어요", "모델이 메모리에 올라와 있어요", "ollama stop 모델이름"]],
          "오늘 만난 오류를 메시지로 찾는 표예요. 가장 자주 보는 것은 맨 위 두 줄이에요. 서버가 꺼졌거나 이름이 틀렸거나예요. 마지막 줄은 오류는 아니지만 자주 물어봐요. 모델이 메모리를 몇 GB 쓰고 있어서 그래요. 5분 기다리면 저절로 내려가고, ollama stop을 치면 바로 내려가요.", fs=26, rowh=104)
d.recap([("모델을 처음 받을 때", "ollama pull", "ollama pull 모델이름", LOC), ("바로 물어볼 때", "ollama run", 'ollama run 모델이름 "질문"', LOC), ("받아 둔 모델을 볼 때", "ollama ls", "디스크에 있는 파일과 크기", LOC),
         ("메모리를 볼 때", "ollama ps", "올라온 모델과 내려갈 시각", LOC), ("메모리에서 내릴 때", "ollama stop", "ollama stop 모델이름", LOC), ("파일을 지울 때", "ollama rm", "ollama rm 모델이름", ERR)],
        "모델 이름에 든 크기와 압축 방식을 읽고, Hugging Face에서 찾은 모델을 Ollama로 실행해요.",
        "오늘 쓴 명령을 언제 쓰는지로 모았어요. pull로 받고 run으로 물어요. ls는 디스크, ps는 메모리예요. stop은 메모리에서만 내리고 파일은 남겨요. rm은 파일을 지워서 다시 쓰려면 또 받아야 해요. 다음 강의에서는 오늘 복사해 쓴 긴 모델 이름을 읽고, 모델이 모여 있는 곳에서 직접 골라 받아요.")
d.cheatsheet("로컬 LLM 시작하기", ("명령", LOC, [("ollama --version", "설치 확인"), ("ollama pull 이름", "모델 파일 받기. 인터넷이 필요해요"), ("ollama run 이름", "대화 화면. 나올 때 /bye"), ('ollama run 이름 "질문"', "한 번 묻고 끝"), ("ollama ls", "받아 둔 모델"), ("ollama ps", "메모리에 올라온 모델"), ("ollama stop 이름", "메모리에서 내리기"), ("ollama rm 이름", "파일 지우기")]),
             ("자리 고르기", VAL, [("자료", "밖에 못 보내면 내 PC나 우리 서버"), ("인터넷", "없어도 돼야 하면 내 PC, 휴대폰, 브라우저"), ("품질", "작은 모델로 직접 시험해 보고 정해요"), ("사람과 횟수", "여러 명이 함께면 서버나 클라우드"), ("돈", "요금, 기기값, 전기료, 관리 시간"), ("cloud 이름", "Ollama로 실행해도 회사 서버에서 돌아요"), ("안쪽 관리", "기록 파일, 로그, 서버를 여는 범위")]),
             "한 장 요약이에요. 왼쪽은 명령, 오른쪽은 어디서 돌릴지 고를 때 볼 것들이에요. 수업이 끝나고 다시 볼 때 이 장부터 열어요.", kw=(370, 210))

ORDER = ["cover", "toc", "offline", "where", "five", "install", "pull", "run", "ls_ps", "try_off", "still", "cloud", "ask5", "vs", "safe", "trap", "e_server", "e_model", "j_memo", "j_shop", "j_mix", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", LOC, "들어가기", "offline", "five"), ("Tool", BL, "설치하고 묻기", "install", "ls_ps"), ("Lock", PUR, "인터넷 없이 묻기", "try_off", "cloud"), ("Search", OR, "자리 고르기", "ask5", "safe"), ("Warning", RED, "오류와 함정", "trap", "e_model"), ("Settings", GR, "실제 상황", "j_memo", "j_mix")],
         "오늘은 여섯 파트예요. 인터넷이 끊겨도 답하는 장면으로 시작해서, Ollama를 설치하고 직접 물어봐요. 와이파이를 끄고 다시 해 본 다음, 어디서 돌릴지 고르는 다섯 가지 질문을 배워요. 마지막에는 자주 나는 오류와 실제 일 세 가지를 봐요.")
