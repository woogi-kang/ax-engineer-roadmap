"""Generates every slide of "SSH로 서버에 들어가기" (AWS와 GCP 4강) and slides/deck.json.

Story: the server of lesson 3 says running, but it has no screen and no keyboard. Part 1 shows the two checks of an SSH
connection. Part 2 makes a key pair, meets the first "Permission denied", gets in, and breaks the key file's permission on
purpose. Part 3 shortens the command with ~/.ssh/config and sends a file. Part 4 opens a web server that has no open port
through a tunnel, after the server first refuses it. Part 5 rebuilds the server (the fingerprint changes) and closes port 22
with Session Manager or IAP. Part 6 gives the server to an agent: a wide permission gives an invented disk number, one
script gives the right one three times out of three.

Real output: tools/demo.sh (195-01..12, OpenSSH 9.6p1, linuxserver/openssh-server, Docker Compose 5.8.1) and two agent runs
(195-13, 195-14, Claude Code 2.1.358 with qwen3-4b-32k), all on 2026-12-28. The hook reads lesson 3's 194-04.
Cloud commands (cloud, door) come from the official documents listed in the README; nobody ran them here.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the config file, or one drawing of the way in
2. labels sit on the thing (the wrong permission bits, the refused pipe, the closed port)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all of lessons 1~12 (tools/clouddeck.py): AWS orange, GCP blue, my computer teal, network purple,
   correct green, refusals and errors red, the agent magenta
5. a comparison changes one thing (the same key at 600 and 644, the same tunnel before and after one server setting,
   the same question with a wide and a one-command permission)
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "SSH로 서버에 들어가기", 4)
O = lambda k: read_out(HERE, k)  # noqa: E731
RUNN = " 출력은 OpenSSH 9.6과 linuxserver/openssh-server 컨테이너로 실제로 받은 결과예요. 지문과 이름은 켤 때마다 달라요."
RUNA = " Claude Code 2.1.358을 qwen3 4B 로컬 모델로 돌려 실제로 받은 결과예요."
P1, P2, P3, P4, P5, P6 = "1. 들어가기", "2. 키로 들어가기", "3. 이름과 파일", "4. 터널", "5. 바뀐 서버, 닫은 문", "6. 에이전트에게 맡기면"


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


def cmd(*lines):
    return [("cmd", l) for l in lines]


def out(text):
    return [r for r in rows_of(text)]


def below(t, gap=46):
    return t.top + t.h + gap


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [f'<div{rise(1)} style="position:absolute;left:1120px;top:360px;width:260px;height:180px;box-sizing:border-box;border:4px solid #5FD3D9;border-radius:18px;background:#252C3A;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px">'
       + p("font-size:32px;font-weight:700;color:#5FD3D9", "내 터미널") + p(f"font-family:{MONO};font-size:24px;color:#DCE6FF", "ssh club") + '</div>',
       f'<div{rise(1)}{DELAY(120)} style="position:absolute;left:1560px;top:360px;width:260px;height:180px;box-sizing:border-box;border:4px solid #C4B2FF;border-radius:18px;background:#252C3A;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px">'
       + p("font-size:32px;font-weight:700;color:#C4B2FF", "서버") + p(f"font-family:{MONO};font-size:24px;color:#DCE6FF", "student@") + '</div>',
       arrow(1392, 450, 1548, 450, "#7EE787", 2, 6, 20, wipe=True),
       p(f"position:absolute;left:1120px;top:590px;width:700px;text-align:center;font-family:{MONO};font-size:34px;font-weight:700;color:#7EE787", "club-key", fade(3))]
d.cover(["SSH로 서버에", "들어가기"], ["모니터 없는 컴퓨터에", "키 하나로 들어가요"], art,
        "3강에서 가상 컴퓨터를 빌렸어요. 그 컴퓨터는 데이터센터에 있어서 모니터도 키보드도 없어요. 오늘은 내 터미널에서 키 하나로 그 안에 들어가요. 파일도 보내고, 밖에서 안 보이는 화면도 열어 봐요. 마지막에는 요즘 왜 이 문을 닫아 두는지, 에이전트에게 서버를 맡길 때 무엇만 열어 줄지 정해요. 서버는 내 컴퓨터에 컨테이너로 켜니까 클라우드 계정이 없어도 돼요.")

# =====================================================================================================================
# part 1
# =====================================================================================================================
o = d.page("hook", P1, "서버는 켜졌는데 모니터도 키보드도 없어요")
L = read_out(os.path.join(HERE, "..", "..", "194-cloud-vm", "tools"), "194-04").split("\n")
t = Term(96, 230, 1728, [("out", l) for l in L[3:6]], fs=40, title="3강에서 켠 서버 · aws ec2 describe-instances", sid="hook")
o.append(t.html())
o.append(t.mark(1, 1, "running", OK))
o.append(t.mark(2, 1, "54.214.197.47", NET))
o.append(caption(below(t, 60), "이 주소로 들어가서 앱을 깔고, 기록을 읽고, 고쳐야 해요.", 2, size=36))
o.append(p(f"position:absolute;left:96px;top:{below(t, 170):.0f}px;font-family:{MONO};font-size:88px;font-weight:700;color:{ME}", "ssh 사용자@주소", rise(3)))
o.append(tag(960, below(t, 170) + 66, "내 터미널의 글자를 서버로 보내 줘요", ME, 3, size=34))
d.save("hook", o, "3강에서 서버를 켠 직후에 본 목록이에요. 상태는 running이고 공인 IP도 있어요. 그런데 이 컴퓨터 앞에 앉을 수는 없어요. 데이터센터 어딘가의 기계 안에 있으니까요. 앱을 깔거나 기록을 읽으려면 들어가는 길이 있어야 해요. 그 길이 SSH예요. 내 터미널에서 친 글자를 암호로 싸서 서버로 보내고, 서버의 대답을 다시 가져와요. 여러분이라면 누구나 이 주소로 들어오게 둘까요? 그래서 서로 확인하는 순서가 필요해요. 이 표는 3강의 흉내 AWS가 준 결과라 실제로는 들어갈 수 없는 주소예요. 오늘 들어갈 서버는 컨테이너로 켜요.", part=("p1", "들어가기"))

o = d.page("checks", P1, "들어가기 전에 서로 한 번씩 확인해요")
o.append(nbox(96, 330, 420, 330, "내 컴퓨터", ME, order=1, fs=38, mono=False))
o.append(nbox(1404, 330, 420, 330, "서버", NET, order=1, fs=38, mono=False))
o.append(arrow(1390, 410, 530, 410, NET, 2, 6, 22, wipe=True))
o.append(label(960, 350, "1. 지문: 지난번 그 서버예요", NET, 2, size=34, mono=False))
o.append(arrow(530, 580, 1390, 580, ME, 3, 6, 22, wipe=True))
o.append(label(960, 520, "2. 키: 등록된 그 사람이에요", ME, 3, size=34, mono=False))
o.append(tag(96, 720, "known_hosts에 적힌 지문과 견줘요", NET, 2, size=28, lead=False))
o.append(tag(1404, 720, "공개 키와 짝이 맞는지 봐요", ME, 3, size=28, lead=False))
o.append(caption(830, "비밀번호와 달리 개인 키는 내 컴퓨터를 떠나지 않아요.", 4, size=36))
d.save("checks", o, "접속할 때 확인은 두 번 해요. 먼저 내가 서버를 확인해요. 서버마다 지문이 있어서, 지난번에 저장해 둔 지문과 같은지 봐요. 누가 중간에서 가짜 서버를 세워 두면 여기서 걸려요. 다음은 서버가 나를 확인해요. 서버에는 내 공개 키가 등록돼 있고, 내 컴퓨터의 개인 키가 그 짝인지 확인해요. 비밀번호는 서버로 보내야 확인할 수 있지만, 개인 키는 보내지 않고도 짝인지 증명할 수 있어요. 오늘 만나는 오류는 거의 다 이 두 확인 가운데 하나에서 나와요. 오류를 만나면 1번에서 막혔는지 2번에서 막혔는지부터 물어봐요.")

# =====================================================================================================================
# part 2
# =====================================================================================================================
o = d.page("keygen", P2, "명령 한 번에 파일 두 개가 생겨요")
L1, L2 = O("195-01").split("\n"), O("195-02").split("\n")
rows = cmd('ssh-keygen -t ed25519 -f ~/.ssh/club-key -N "" -C "club"') + [("out", l) for l in L1[1:3]] + cmd("ls -l ~/.ssh/club-key ~/.ssh/club-key.pub") + [("out", l) for l in L2[:2]]
t = term("keygen", rows, top=35)
o.append(t.html())
i1, i2 = t.find("kim staff 387"), t.find("kim staff  86")
o.append(t.mark(1, i1, "club-key", ERR))
o.append(t.tag(1, i1, "개인 키", ERR, size=30))
o.append(t.mark(2, i2, "club-key.pub", OK))
o.append(t.tag(2, i2, "공개 키", OK, size=30))
o.append(t.box(3, i1, "-rw-------", OK))
o.append(caption(below(t), "개인 키는 처음부터 나만 읽을 수 있게(-rw-------) 만들어져요.", 3, size=34))
o.append(note(96, below(t) + 70, 1728, "-N \"\"은 암호 없는 키예요. 실제 서버의 키에는 암호를 걸어요.", SUB, 30, rise(4)))
d.save("keygen", o, "ssh-keygen은 키를 만드는 명령이에요. t는 종류이고 ed25519는 요즘 많이 쓰는 짧은 키예요. f는 파일 이름, C는 나중에 알아볼 메모예요. 실행하면 파일 두 개가 생겨요. club-key가 개인 키, 끝에 pub이 붙은 것이 공개 키예요. ls로 보면 권한이 달라요. 개인 키는 앞이 r w 다음에 모두 하이픈이에요. 주인만 읽고 쓸 수 있다는 뜻이에요. 대문자 N 다음의 빈 따옴표는 키 파일에 암호를 걸지 않는다는 뜻인데, 연습이라 편하게 했어요. 실제 서버의 키에는 암호를 걸어야 노트북을 잃어버려도 시간을 벌어요. 같은 이름의 키가 이미 있으면 덮어쓸지 물어요. 그때는 n을 누르고 다른 이름을 써요." + RUNN, part=("p2", "키로 들어가기"))

o = d.page("where", P2, "서버에는 공개 키만 둬요")
for x, name, col, sub, k in ((96, "club-key", ERR, "개인 키", 1), (1004, "club-key.pub", OK, "공개 키", 2)):
    o.append(nbox(x, 230, 820, 210, name, col, None, order=k, fs=52))
    o.append(tag(x, 480, sub, col, k, size=40, lead=False))
o.append(note(96, 540, 820, "내 컴퓨터에만 둬요. 메신저로 보내지도, GitHub에 올리지도 않아요. 가진 사람이 곧 나예요.", INK, 34, fade(1)))
o.append(note(1004, 540, 820, "서버에 등록해요. 남이 봐도 이것만으로는 들어갈 수 없어요. 여러 서버에 같은 것을 둬도 돼요.", INK, 34, fade(2)))
o.append(caption(790, "새어 나갔다면 서버에서 그 공개 키를 지우고, 새 한 쌍을 만들어요.", 3, size=36))
o.append(why("비밀번호를 서버마다 만들고 외우지 않아도 돼요", 4))
d.save("where", o, "두 파일이 갈 곳은 정해져 있어요. 개인 키는 내 컴퓨터에만 있어요. 이 파일을 가진 사람은 서버가 보기에 나예요. 그래서 동료에게 급하다고 보내지도 않고, 저장소에 올리지도 않아요. 동료가 들어와야 하면 동료의 공개 키를 받아서 서버에 더해요. 공개 키는 이름 그대로 남이 봐도 괜찮아요. 자물쇠를 나눠 주는 것과 비슷해요. 자물쇠를 많이 가져도 열쇠가 없으면 열지 못해요. 혹시 개인 키가 새어 나갔으면 파일을 지우는 것으로는 안 돼요. 서버에 등록한 공개 키를 지워야 그 키로 못 들어와요. 여기서 물어봐요. 노트북이 두 대면 키를 복사할까요, 한 쌍 더 만들까요? 한 쌍 더 만드는 쪽이 하나만 잃어버렸을 때 지우기 쉬워요.")

o = d.page("servers", P2, "연습 서버 두 대 가운데 하나만 문이 있어요")
rows = cmd("docker compose up -d", "docker compose ps --format 'table {{.Name}}\\t{{.Ports}}'") + [("out", l) for l in O("195-03").split("\n")]
t = term("servers", rows, top=44)
o.append(t.html())
o.append(t.mark(1, None, "127.0.0.1:2222->2222/tcp", OK))
i = t.find("club-web")
o.append(t.mark(2, i, "80/tcp", ERR))
o.append(t.tag(2, i, "화살표가 없어요. 내 브라우저에서는 못 열어요", ERR, size=32))
o.append(caption(below(t, 60), "진짜 클라우드 서버는 22번을 써요. 여기서는 내 컴퓨터의 22번과 겹치지 않게 2222번이에요.", 3, size=33))
o.append(note(96, below(t, 60) + 80, 1700, "club-web은 4파트에서 터널로 열어요.", SUB, 32, rise(3)))
d.save("servers", o, "실습 폴더의 compose 파일이 컨테이너 두 개를 켜요. club-server는 SSH를 받는 서버이고, 켜질 때 내 공개 키를 넣어 줬어요. 화살표가 있으니 내 컴퓨터의 2222번으로 들어온 요청이 서버로 가요. club-web은 웹 서버인데 화살표가 없어요. 80번에서 듣고는 있지만 밖으로 이어 준 문이 없다는 뜻이에요. 실제 회사에서도 관리 화면이나 데이터베이스는 이렇게 안쪽에만 둬요. 이 서버를 어떻게 여는지는 4파트에서 봐요. 포트 앞의 127.0.0.1은 내 컴퓨터에서만 들어올 수 있게 묶어 둔 거예요." + RUNN)

o = d.page("first", P2, "키를 말하지 않으면 서버까지 가고도 못 들어가요")
L4 = O("195-04").split("\n")
rows = cmd("ssh -p 2222 student@localhost whoami") + [("out", l) for l in L4[:-1]] + [("err", L4[-1])]
t = term("first", rows, room=610, keep=["yes", "(publickey,keyboard-interactive)."])
o.append(t.html())
o.append(t.mark(1, None, "ED25519 key fingerprint", NET))
o.append(t.box(2, t.find("Are you sure"), "yes", OK) if "yes" in t.rows[t.find("Are you sure")][1] else "")
o.append(t.mark(3, None, "Permission denied", ERR))
yy = below(t, 36)
o.append(tag(96, yy + 24, "처음 보는 서버라 지문을 보여 주고 물어요. 방금 내가 켰으니 yes예요", NET, 1, size=31, lead=False))
o.append(tag(96, yy + 80, "Permission denied는 서버에 닿았다는 뜻이기도 해요. 안 맞은 것은 키예요", ERR, 3, size=31, lead=False))
d.save("first", o, "먼저 키를 말하지 않고 들어가 봐요. 서버가 처음이라 지문을 보여 주고 맞는지 물어요. 클라우드 서버라면 콘솔이나 서버 로그에 나온 지문과 견줘요. 지금은 방금 내 손으로 켠 서버라 yes를 쳐요. 그러면 지문이 known_hosts 파일에 저장되고, 다음부터는 묻지 않아요. 마지막 줄이 Permission denied예요. 실망스러워 보이지만 좋은 소식도 있어요. 서버까지는 갔다는 뜻이에요. 서버는 켜졌는데 듣는 프로그램이 없으면 Connection refused, 서버가 꺼졌거나 방화벽에 막혔다면 한참 뒤에 timed out이 나와요. 앞 장의 두 확인 가운데 1번은 지났고 2번에서 막혔어요. 괄호 안의 publickey는 공개 키 방식을 받는다는 뜻이에요." + RUNN)

o = d.page("login", P2, "키를 알려 주면 서버가 student라고 답해요")
rows = cmd("ssh -p 2222 -i ~/.ssh/club-key student@localhost whoami") + [("out", O("195-05"))]
t = Term(96, 220, 1728, rows, fs=45, title="터미널", sid="login")
o.append(t.html())
for k, (w_, c_, txt) in enumerate((("-p 2222", NET, "포트"), ("-i ~/.ssh/club-key", ME, "개인 키"), ("student@localhost", NET, "사용자@주소"), ("whoami", OK, "서버에서 할 일"))):
    o.append(t.mark(k + 1, 0, w_, c_))
    x, y, ww, h = t.word(0, w_)
    o.append(p(f"position:absolute;left:{x + ww / 2:.0f}px;top:{t.top + t.h + 30}px;transform:translateX(-50%);font-size:32px;font-weight:700;color:{c_};white-space:nowrap", txt, fade(k + 1)))
o.append(caption(580, "뒤에 명령을 붙이면 그 명령만 실행하고 나와요.", 5, size=38))
o.append(caption(660, "명령을 빼면 서버 안에 머물고, exit로 나와요.", 5, size=38))
o.append(why("이 한 줄이면 데이터센터의 컴퓨터를 내 터미널처럼 써요", 6))
d.save("login", o, "이번에는 i로 개인 키를 알려 줬어요. 한 조각씩 읽어요. p는 포트예요. 기본값이 22번이라 진짜 서버에서는 대개 안 써요. i는 어느 키를 쓸지예요. 골뱅이 앞은 서버 안의 사용자 이름, 뒤는 주소예요. 맨 뒤의 whoami는 서버에서 실행할 명령이에요. 답이 student예요. 내 컴퓨터의 이름이 아니라 서버 안의 사용자 이름이 나왔으니 서버에서 실행된 게 맞아요. 뒤의 명령을 빼고 치면 프롬프트가 서버의 것으로 바뀌고, 그 안에서 계속 일할 수 있어요. 나올 때는 exit예요. 학생들이 자주 헷갈려요. 지금 내가 어느 컴퓨터에 있는지 모르겠으면 hostname을 쳐요." + RUNN)

o = d.page("perm", P2, "남도 읽을 수 있는 키는 ssh가 쓰지 않아요")
L6 = O("195-06").split("\n")
rows = cmd("chmod 644 ~/.ssh/club-key", "ssh -p 2222 -i ~/.ssh/club-key student@localhost whoami") + [("err", l) for l in L6[1:2]] + [("out", l) for l in L6[3:6]] + [("err", l) for l in L6[6:]]
t = term("perm", rows, room=600)
o.append(t.html())
o.append(t.mark(1, None, "644", ERR))
o.append(t.mark(2, None, "Permissions 0644", ERR))
o.append(t.mark(2, None, "This private key will be ignored.", ERR))
o.append(t.under(3, None, "Permission denied", OR))
yy = below(t, 40)
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-family:{MONO};font-size:46px;font-weight:700;color:{OK}", "chmod 600 ~/.ssh/club-key", rise(4)))
o.append(tag(1010, yy + 34, "나만 읽게 되돌려요", OK, 4, size=34))
d.save("perm", o, "일부러 고장 내 봐요. 키 파일을 644, 그러니까 남도 읽을 수 있게 바꾸고 다시 들어가요. 치기 전에 결과를 예상해 볼까요? 키는 똑같은 키인데 거절당해요. 가운데 줄에 This private key will be ignored, 이 키는 무시한다고 적혀 있어요. ssh 프로그램이 스스로 안 쓴 거예요. 남이 이미 읽어 갔을지 모르는 키니까요. 마지막 줄은 앞에서 본 Permission denied와 똑같아요. 그래서 마지막 줄만 읽으면 까닭을 놓쳐요. 위에서부터 읽어야 해요. 클라우드 콘솔에서 내려받은 키 파일에서 정말 자주 만나요. chmod 600으로 되돌리면 끝이에요. 화면에서는 골뱅이로 그린 테두리 두 줄을 뺐어요. Windows Git Bash에서는 이 경고가 안 나올 수 있어요." + RUNN)

# =====================================================================================================================
# part 3
# =====================================================================================================================
o = d.page("config", P3, "접속 정보에 club이라는 이름을 붙여요")
cfg = "Host club\n  HostName localhost\n  Port 2222\n  User student\n  IdentityFile ~/.ssh/club-key"
before = p(f"position:absolute;left:96px;top:206px;font-family:{MONO};font-size:36px;font-weight:700;color:{SUB};white-space:nowrap", "ssh -p 2222 -i ~/.ssh/club-key student@localhost")
o.append(before)
c = Code(96, 290, 1100, cfg, title="~/.ssh/config", lang="txt", fs=35, sid="config")
o.append(c.html())
for k, (i, w_, col, txt) in enumerate(((1, "localhost", NET, "주소"), (2, "2222", NET, "-p"), (3, "student", NET, "골뱅이 앞"), (4, "~/.ssh/club-key", ME, "-i"))):
    o.append(c.mark(1, i, w_, col))
    o.append(tag(1230, c.y(i), txt, col, 1, size=32, mono=txt.startswith("-")))
yy = 290 + c.h + 50
o.append(c.mark(2, 0, "club", OK))
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-family:{MONO};font-size:64px;font-weight:700;color:{OK}", "ssh club", rise(2)))
o.append(tag(460, yy + 48, "이제 이것만 쳐요", OK, 2, size=36))
d.save("config", o, "앞의 긴 명령을 매번 치면 틀리기 쉬워요. 홈 폴더의 .ssh 안에 config라는 파일을 만들어 적어 둬요. Host 다음이 내가 부를 이름이에요. 그 아래 네 줄이 주소, 포트, 사용자, 키예요. 위의 명령과 한 조각씩 짝이 맞아요. 이제 ssh club만 치면 나머지는 이 파일에서 읽어요. 서버가 여러 대면 Host 묶음을 아래에 계속 더해요. 파일이 이미 있으면 지우지 말고 맨 아래에 붙여요. 이 파일에는 키의 자리만 적고 키의 내용은 넣지 않아요. 에이전트에게 서버를 맡길 때도 이 짧은 이름이 도움이 돼요. 허용할 명령을 한 줄로 적기 쉬우니까요.", part=("p3", "이름과 파일"))

o = d.page("scp", P3, "scp로 파일을 보내고 서버에서 실행해요")
L8, L7 = O("195-08").split("\n"), O("195-07").split("\n")
rows = cmd("ssh club hostname") + [("out", L7[0])] + cmd("scp status.sh club:status.sh", "ssh club sh status.sh") + [("out", l) for l in L8[1:]]
t = term("scp", rows, top=46, room=480)
o.append(t.html())
o.append(t.tag(1, 1, "내 컴퓨터가 아니라 컨테이너의 이름", NET, size=30))
i = t.find("scp ")
o.append(t.mark(2, i, "status.sh", ME))
o.append(t.mark(2, i, "club:", NET))
o.append(t.tag(2, i, "콜론 앞이 서버, 뒤가 서버 안의 자리", NET, size=30))
o.append(t.rows_band(3, t.find("디스크"), t.find("켜진 시간"), OK, 0.25))
o.append(caption(below(t, 50), "status.sh는 디스크와 켜진 시간만 골라 두 줄로 보여 줘요. 6파트에서 다시 써요.", 3, size=34))
o.append(note(96, below(t, 50) + 74, 1728, "콜론을 빼먹으면 내 컴퓨터 안에서 파일 하나를 복사할 뿐이에요.", SUB, 31, rise(4)))
d.save("scp", o, "ssh club hostname이 뜻 모를 글자를 돌려줬어요. 컨테이너의 이름이에요. 내 컴퓨터 이름이 아니니 서버에서 실행된 거예요. 파일을 보낼 때는 scp예요. cp와 똑같이 앞이 원본, 뒤가 갈 곳인데 갈 곳에 서버 이름과 콜론이 붙어요. 콜론이 없으면 club이라는 이름이 들어간 파일이 내 폴더에 생길 뿐이에요. 거꾸로 서버의 파일을 가져올 때는 앞뒤를 바꿔요. 보낸 status.sh는 디스크를 몇 퍼센트 쓰는지와 켜진 시간만 보여 주는 짧은 스크립트예요. 디스크 40퍼센트, 45분이라고 나왔어요. 컨테이너는 바깥 컴퓨터의 시계를 같이 써서 켜진 시간은 Docker가 도는 컴퓨터의 값이에요. 이 스크립트를 에이전트에게 맡기는 장에서 다시 써요." + RUNN)

# =====================================================================================================================
# part 4
# =====================================================================================================================
o = d.page("tunnel", P4, "내 8080번을 서버 안쪽의 80번으로 이어요")
o.append(p(f"position:absolute;left:96px;top:204px;font-family:{MONO};font-size:52px;font-weight:700;white-space:pre;color:{INK}",
           f'ssh -N -L <span style="color:{ME}">8080</span>:<span style="color:{DATA}">web:80</span> <span style="color:{NET}">club</span>'))
Y = 400
o.append(nbox(96, Y, 380, 200, "내 컴퓨터", ME, "localhost:8080", order=1, fs=36, mono=False))
o.append(f'<div{rise(1)} style="position:absolute;left:800px;top:{Y - 60}px;width:1024px;height:320px;box-sizing:border-box;border:4px dashed {GRAY};border-radius:24px"></div>')
o.append(tag(830, Y - 88, "밖에서 안 보이는 안쪽 네트워크", GRAY, 1, size=28, lead=False))
o.append(nbox(860, Y, 360, 200, "club-server", NET, "2222번이 열려 있어요", order=1, fs=34))
o.append(nbox(1420, Y, 360, 200, "club-web", DATA, "80번은 안에서만 보여요", order=1, fs=34))
o.append(arrow(486, Y + 100, 850, Y + 100, NET, 2, 12, 26, wipe=True))
o.append(arrow(1230, Y + 100, 1410, Y + 100, DATA, 3, 6, 20, wipe=True))
o.append(label(660, Y + 46, "SSH", NET, 2, size=30))
o.append(label(1320, Y + 46, "web:80", DATA, 3, size=28))
o.append(svgpath("way", f"M286,{Y + 150} L1600,{Y + 150}"))
o.append(dot(1600, Y + 168, "GET /", OK, PATH(4, "way"), fs=24))
o.append(caption(730, "web이라는 이름은 내 컴퓨터가 아니라 서버가 찾아가요.", 4, size=36))
o.append(why("데이터베이스와 관리 화면을 인터넷에 열지 않고도 내 브라우저에서 봐요", 5))
d.save("tunnel", o, "club-web은 밖에서 안 보이지만 club-server에서는 web이라는 이름으로 보여요. 그러면 서버에게 대신 보내 달라고 하면 돼요. L은 내 컴퓨터의 문을 하나 여는 옵션이에요. 콜론으로 나눈 맨 앞 8080이 내 컴퓨터에서 열 번호예요. 그다음 web 콜론 80은 서버가 대신 찾아갈 곳이에요. N은 명령은 실행하지 않고 통로만 열겠다는 뜻이에요. 브라우저가 localhost 8080으로 요청을 보내면, 이미 열려 있는 SSH 접속 속으로 서버까지 가고, 서버가 web의 80번에 전해 줘요. 가장 많이 틀리는 곳은 가운데 이름이에요. 여기에 적은 주소는 서버 자리에서 본 주소예요. localhost라고 적으면 내 컴퓨터가 아니라 서버 자신이에요. 실무에서는 밖으로 닫아 둔 데이터베이스를 내 도구로 볼 때 가장 많이 써요.", part=("p4", "터널"))

o = d.page("blocked", P4, "이 서버는 처음에 터널을 거절해요")
L9 = O("195-09").split("\n")
ta = Term(96, 200, 1728, cmd("curl http://localhost:8080") + [("err", L9[0])], fs=40, title="새 터미널", sid="blocked")
tb = Term(96, 200 + ta.h + 40, 1728, cmd("ssh -N -L 8080:web:80 club") + [("err", L9[2])], fs=40, title="터널을 연 터미널", sid="blocked")
o += [ta.html(), f'<div{rise(2)}>{tb.html()}</div>']
o.append(ta.under(1, 1, "Connection reset by peer", ERR))
o.append(tb.mark(3, 1, "administratively prohibited", ERR))
o.append(caption(below(tb, 44), "까닭은 다른 터미널에 있어요. 관리자가 금지해 뒀다는 뜻이에요.", 3, size=36))
o.append(note(96, below(tb, 44) + 76, 1700, f'서버 설정 <b style="font-family:{MONO};color:{ERR}">AllowTcpForwarding no</b>', INK, 34, rise(4)))
d.save("blocked", o, "터널을 열어 두고 새 터미널에서 불러 봤더니 연결이 끊겼어요. curl의 말만 보면 까닭을 알 수 없어요. 이럴 때는 통로의 다른 쪽을 봐요. 터널을 연 터미널에 administratively prohibited, 관리자가 금지했다고 나왔어요. 이 서버는 터널을 막아 두고 켜지는 서버예요. 터널이 열리면 이 서버에 들어올 수 있는 사람이 안쪽의 다른 서버까지 볼 수 있으니, 필요 없으면 막아 두는 것이 맞아요. 여기서 얻을 습관은 하나예요. 한쪽 메시지가 모호하면 다른 쪽 기록을 봐요. 앞으로 컨테이너와 클라우드에서도 계속 이렇게 찾아요." + RUNN)

o = d.page("opened", P4, "설정 한 줄을 열자 안쪽 화면이 나와요")
rows = cmd("docker compose exec server sed -i 's/^AllowTcpForwarding no/AllowTcpForwarding yes/' /config/sshd/sshd_config", "docker compose restart server", "ssh -N -L 8080:web:80 club")
ta = term("opened", rows, room=420, top=38, title="터널을 여는 터미널", keep=["'s/^AllowTcpForwarding no/AllowTcpForwarding yes/'"])
o.append(ta.html())
o.append(ta.mark(1, None, "Forwarding no", ERR))
o.append(ta.mark(1, None, "Forwarding yes", OK))
tb = Term(96, below(ta, 40), 1728, cmd("curl http://localhost:8080") + [("out", O("195-10"))], fs=40, title="새 터미널", sid="opened")
o.append(f'<div{rise(2)}>{tb.html()}</div>')
o.append(tb.mark(3, 1, "Welcome to nginx!", OK))
o.append(caption(below(tb, 44), "web의 포트는 여전히 닫혀 있어요. 터널을 연 사람만, 열어 둔 동안만 봐요.", 4, size=36))
d.save("opened", o, "지금은 내가 서버 관리자이니 설정을 직접 열어요. sed는 파일의 글자를 바꾸는 명령이에요. 윈도우의 Git Bash에서는 export MSYS_NO_PATHCONV=1을 먼저 쳐야 주소가 바뀌지 않아요. no를 yes로 바꾸고 서버를 다시 켰어요. 다시 터널을 열고 부르니 nginx의 환영 화면이 와요. 브라우저에서 localhost 8080을 열어도 돼요. 그 사이 club-web의 포트는 한 번도 밖으로 열지 않았어요. 터널을 닫으면 다시 안 보여요. 다 봤으면 터널을 연 터미널에서 Ctrl C를 눌러요. 화면에는 답에서 제목 줄만 옮겼어요. 회사 서버에서는 이 설정을 마음대로 바꾸지 말고 관리자에게 부탁해요." + RUNN)

# =====================================================================================================================
# part 5
# =====================================================================================================================
o = d.page("changed", P5, "서버를 새로 만들면 저장한 지문과 달라져요")
L11 = O("195-11").split("\n")
rows = cmd("docker compose rm -sf server", "docker compose up -d", "ssh club whoami") + [("err", L11[1]), ("out", L11[3]), ("dim", "…"), ("err", L11[-1])]
t = term("changed", rows, top=42, room=520)
o.append(t.html())
o.append(t.mark(1, None, "REMOTE HOST IDENTIFICATION HAS CHANGED!", ERR))
o.append(t.box(1, None, "rm -sf server", NET))
yy = below(t, 40)
o.append(tag(96, yy + 24, "내가 새로 만들었어요", OK, 2, size=34, lead=False))
o.append(p(f"position:absolute;left:560px;top:{yy}px;font-family:{MONO};font-size:36px;font-weight:700;color:{OK};white-space:nowrap", 'ssh-keygen -R "[localhost]:2222"', fade(2)))
o.append(tag(96, yy + 96, "새로 만든 적이 없어요", ERR, 3, size=34, lead=False))
o.append(p(f"position:absolute;left:560px;top:{yy + 72}px;font-size:34px;font-weight:700;color:{ERR};white-space:nowrap", "지우지 말고 서버 관리자에게 먼저 물어요", fade(3)))
d.save("changed", o, "서버를 지우고 새로 켠 뒤 들어가면 무서운 경고가 나와요. 원격 서버의 신분이 바뀌었다, 누군가 나쁜 짓을 하고 있을 수 있다고 해요. 첫 확인, 그러니까 지문에서 걸린 거예요. 주소는 그대로인데 새 서버가 새 지문을 만들었으니 당연해요. 클라우드에서 서버를 지우고 다시 만들면서 같은 주소를 붙이면 똑같이 만나요. 내가 새로 만든 게 확실하면 옛 지문을 지우고 다시 들어가요. 새로 만든 적이 없는데 이 경고가 나오면 멈춰요. 가짜 서버로 이어진 것일 수 있어요. 인터넷의 해결 글은 거의 다 지우는 명령만 알려 줘요. 그 명령을 치기 전에 물어볼 것은 하나예요. 내가 서버를 바꿨나? 화면에서는 가운데 줄들을 줄였어요." + RUNN, part=("p5", "바뀐 서버, 닫은 문"))

o = d.page("cloud", P5, "클라우드에서도 원리는 같고 명령이 달라요")
R = [["키", "서버를 만들 때 키 페어를 골라요", "접속하면 대신 만들어 등록해요"],
     ["사용자 이름", "이미지마다 달라요. ec2-user, ubuntu", "gcloud는 내 컴퓨터의 이름을 써요"],
     ["22번을 열고", "ssh -i 키 ec2-user@공인IP", "gcloud compute ssh 서버이름"],
     ["22번을 닫고", "aws ssm start-session --target 서버ID", "gcloud compute ssh 서버이름 --tunnel-through-iap"]]
o.append(pairs(96, 200, 1728, R, fs=29, rowh=130, first="", c0=0.14))
o.append(outline(2, 76, 200 + 118 + 130 * 3 + 6, 1768, 130, OK, 5, 14))
o.append(caption(880, "마지막 줄은 문을 인터넷에 열지 않고 들어가는 방법이에요.", 2, size=36))
d.save("cloud", o, "실제 클라우드에서도 오늘 배운 키와 지문이 그대로 나와요. AWS는 서버를 만들 때 키 페어를 고르고, 개인 키 파일을 한 번만 내려받게 해 줘요. 앞에서 본 chmod 600이 바로 그때 필요해요. 사용자 이름은 이미지마다 달라서, Amazon Linux는 ec2-user, Ubuntu는 ubuntu예요. 이름이 틀려도 Permission denied가 나오니 키만 의심하지 말아요. GCP는 gcloud compute ssh가 키를 만들어 등록하는 일까지 대신해 줘요. 사용자 이름은 내 컴퓨터의 이름을 써요. 브라우저로 접속하거나 OS Login을 켜면 구글 계정에서 정해져요. 셋째 줄은 22번 문을 열고 들어가는 방법, 넷째 줄은 닫아 둔 채로 들어가는 방법이에요. 다음 장에서 넷째 줄이 왜 있는지 봐요. 이 명령들은 계정이 있어야 해서 여기서는 읽기만 해요. 공식 문서로 2026년 12월 28일에 확인했어요.")

o = d.page("keyscr", P5, "콘솔의 기본값 두 개는 바꾸고 만들어요")
s = Pic(HERE, "aws-key", 96, 180, 1080, "AWS · Create key pair", AWS)
o.append(s.html())
o.append(s.box(1, 300, 24, 578, 102, OK))
g = Pic(HERE, "aws-ssh-open", 96, 680, 1080, "AWS · Network settings", AWS)
o.append(g.html(2))
o.append(g.box(2, 298, 32, 582, 84, ERR))
o.append(points(1240, 270, 584, [("ED25519로 바꿔요", "처음에는 RSA가 골라져 있어요. 오늘 만든 키는 ED25519예요.", OK)], 1, 44, 34))
o.append(points(1240, 700, 584, [("Anywhere를 내 IP로 좁혀요", "처음에는 22번이 누구에게나 열린 채로 만들어져요.", ERR)], 2, 44, 34))
d.save("keyscr", o, "EC2에서 서버를 만들 때 나오는 두 칸이에요. 위는 키 페어를 만드는 창이에요. 처음에는 RSA가 골라져 있어요. 우리가 만든 것과 같은 ED25519로 바꿔요. 파일 형식은 맥, 리눅스, 윈도우의 기본 ssh에서 쓰는 pem 그대로 두면 돼요. 아래는 네트워크 설정이에요. SSH를 허용하는 칸이 이미 켜져 있고, 주소는 Anywhere, 0.0.0.0/0이에요. 그대로 만들면 전 세계에 22번이 열려요. 3강에서 직접 만든 보안 그룹은 비어 있었죠. 이 화면이 대신 만들어 주는 그룹에는 SSH 규칙이 처음부터 들어가요. My IP로 바꾸면 지금 내 주소에서만 들어올 수 있어요. 카페에 가거나 이사하면 주소가 바뀌니 그때는 다시 고쳐요." + SEEN)

o = d.page("door", P5, "22번 문을 닫고 계정의 권한으로 들어가요")
for x, head, col, lines, k in ((96, "22번을 인터넷에 열면", ERR, ["누구나 문을 두드려 볼 수 있어요", "서버마다 키를 넣고 빼야 해요", "퇴사한 사람의 키가 남기 쉬워요"], 1),
                               (1004, "닫고 권한으로 들어가면", OK, ["문이 인터넷에 안 보여요", "계정의 권한 한 곳에서 정해요", "권한을 빼면 모든 서버에 못 들어가요"], 2)):
    o.append(p(f"position:absolute;left:{x}px;top:216px;font-size:44px;font-weight:900;color:{col}", head, fade(k)))
    o.append(f'<div{STAGGER(k, 90)} style="position:absolute;left:{x}px;top:310px;width:820px;display:flex;flex-direction:column">'
             + "".join(f'<div style="height:96px;border-top:2px solid {LINE};display:flex;align-items:center">' + p(f"font-size:36px;color:{INK}", l) + '</div>' for l in lines) + '</div>')
o.append(p(f"position:absolute;left:1004px;top:640px;font-size:36px;font-weight:700;color:{AWS}", "AWS · Session Manager", rise(3)))
o.append(p(f"position:absolute;left:1004px;top:700px;font-size:36px;font-weight:700;color:{GCP}", "GCP · IAP", rise(3)))
o.append(caption(810, "GCP의 기본 네트워크는 22번이 열려 있어요. 그 규칙부터 지우거나 좁혀요.", 4, size=36))
o.append(why("들어갈 사람을 서버마다가 아니라 계정 한 곳에서 정해요", 5))
d.save("door", o, "22번을 인터넷 전체에 열어 두면 전 세계 어디서든 문을 두드려 볼 수 있어요. 구글 문서도 SSH를 공용 인터넷에 바로 열지 말라고 권해요. 문을 안 열고도 들어가는 방법이 있어요. AWS의 Session Manager는 서버에 붙인 역할과 내 IAM 권한으로 들어가요. 키도 22번도 필요 없고, 내 컴퓨터에 AWS CLI와 플러그인을 깔아요. GCP의 IAP는 구글이 먼저 내 계정과 권한을 확인하고, 구글의 주소 범위에서만 22번으로 이어 줘요. 그래서 방화벽에는 그 범위만 열어요. 하나 조심할 것이 있어요. GCP의 기본 네트워크에는 22번을 누구에게나 여는 규칙이 처음부터 있어요. 그 규칙을 지우거나 좁혀야 정말 닫혀요. 둘 다 좋은 점은 사람을 관리하는 곳이 한 곳이라는 거예요. 누가 그만두면 서버를 돌며 키를 찾지 않고 권한만 빼요. 클라우드가 아닌 서버이거나 아직 준비가 안 됐다면 22번을 내 IP에만 열어요. 0.0.0.0/0으로는 열지 않아요.")

o = d.page("doorscr", P5, "Session Manager는 22번을 닫아 둔 서버에도 들어가요")
s = Pic(HERE, "aws-connect", 96, 180, 1728, "AWS · 서버의 Connect 화면", AWS)
g = Pic(HERE, "aws-ssm", 96, 625, 960, "AWS · 브라우저에 열린 터미널", AWS)
o += [s.html(), g.html(2)]
o.append(s.box(1, 756, 24, 1126, 172, AWS))
o.append(points(1130, 690, 694, [("문도 키도 없어요", "들어오는 규칙이 하나도 없는 서버예요. 서버의 역할과 내 계정의 권한으로 들어갔어요.", OK), ("이름은 ssm-user예요", "ec2-user가 아니라서 홈 폴더도 달라요.", INK)], 2, 42, 34, 36))
d.save("doorscr", o, "앞 장에서 말한 방법을 진짜 서버로 해 봤어요. 서울 리전에 작은 서버를 켜고, 보안 그룹에는 들어오는 규칙을 하나도 안 넣었어요. 키 페어도 안 만들었어요. 콘솔에서 서버를 고르고 Connect를 누르면 위 화면이에요. 들어가는 방법이 넷이고, 세 번째가 Session Manager예요. 설명에도 키와 열린 포트가 필요 없다고 적혀 있어요. 아래쪽에 Online이라고 나오면 들어갈 수 있어요. 이게 안 나오면 서버에 역할이 안 붙은 경우가 많아요. 아래는 Connect를 눌러 브라우저에 열린 터미널이에요. whoami를 치면 ssm-user가 나와요. SSH로 들어갈 때 쓰던 ec2-user와 다른 사용자라서 파일 권한도 달라요." + SEEN2)

o = d.page("gcpscr", P5, "GCP는 서버 목록의 SSH 단추로도 들어가요")
s = Pic(HERE, "gcp-vmlist", 96, 180, 1728, "GCP · VM 인스턴스", GCP)
g = Pic(HERE, "gcp-auth", 96, 535, 700, "GCP · 누르면 먼저 묻는 창", GCP)
o += [s.html(), g.html(2)]
o.append(s.box(1, 1254, 160, 1352, 202, GCP))
o.append(points(930, 600, 894, [("키는 구글이 만들어 넣어요", "내 컴퓨터에 키 파일이 없어도 브라우저에서 터미널이 열려요.", GCP), ("내 계정으로 들어가도 되는지 물어요", "허락한 뒤에 구글 비밀번호를 한 번 더 묻기도 해요.", INK)], 2, 42, 34, 40))
o.append(caption(960, "외부 IP로 들어가면 22번을 넓게 열어야 해요. IAP 범위만 열려면 외부 IP 없이 만들어요.", 3, color=ERR, size=34))
d.save("gcpscr", o, "GCP는 서버 목록 오른쪽에 SSH 단추가 있어요. 누르면 새 창이 뜨고, 브라우저에서 이 서버에 들어가도 되는지 물어요. 허락하면 구글이 잠깐 쓸 키를 만들어 서버에 넣고 터미널을 열어 줘요. 우리가 연습한 키 만들기와 등록을 대신해 주는 거예요. 찍을 때는 허락한 뒤에 구글 비밀번호를 한 번 더 물어서 터미널 화면은 넣지 않았어요. AWS의 Session Manager와 다른 점이 하나 있어요. 이 방법은 22번으로 들어가요. 구글 문서를 보면 외부 IP로 들어갈 때는 22번을 인터넷 전체에 열어 둬야 해요. 외부 IP가 없는 서버는 IAP로 이어 줘서 IAP의 주소 범위만 열면 돼요. 외부 IP는 회색으로 가렸어요." + SEEN2)

# =====================================================================================================================
# part 6
# =====================================================================================================================
o = d.page("agent_wide", P6, "거절당한 에이전트가 디스크 숫자를 지어냈어요")
A = O("195-13-agent-wide").split("\n")
kind = lambda l: "ok" if l.startswith("[도구]") else "err" if "requires approval" in l else "cmd2" if l.startswith("[답]") else "dim" if l.startswith("[기록]") else "out"  # noqa: E731
t = term("agent_wide", [(kind(l), l) for l in A[1:]], room=610, top=38, title="서버 명령을 모두 허용하고 디스크 사용률을 물었어요", keep=["18G / 100G (18%)", "awk '{print $5 \" \" $4}'"])
o.append(t.html())
o.append(t.mark(1, None, "| awk", AGENT))
o.append(t.mark(2, None, "requires approval", ERR))
o.append(t.box(3, None, "18G / 100G (18%)", ERR))
o.append(caption(below(t, 44), "실제로는 40% 안팎이었어요. 거절됐다는 말도 하지 않았어요. 세 번 돌려 세 번 다 틀렸어요.", 4, size=34))
d.save("agent_wide", o, "이제 서버 상태 확인을 Claude Code에게 맡겨요. 서버에서 하는 명령을 모두 허용하고, 규칙 파일에 df와 uptime을 적어 뒀어요. 에이전트가 df 뒤에 awk를 덧붙였어요. 글자를 자르는 명령인데 허락 목록에 없어서 거절됐어요. 그러니 디스크 값은 한 번도 받지 못했어요. 그런데 답에는 18기가, 18퍼센트라고 자신 있게 적었어요. 진짜는 40퍼센트 안팎이었어요. 켜진 시간은 맞아서 더 속기 쉬워요. 같은 부탁을 세 번 했는데 세 번 모두 틀렸어요. 규칙에는 돌려주지 않은 값은 모름이라고 적으라고 써 뒀어요. 말로 시킨 규칙만으로는 막지 못했어요. 여러분이라면 무엇을 바꿀까요? 규칙을 더 길게 쓸까요?" + RUNA, part=("p6", "에이전트에게 맡기면"))

o = d.page("narrow", P6, "명령을 스크립트 하나로 묶고 그것만 허용해요")
c1 = Code(96, 200, 1728, src(HERE, "project", "status.sh"), title="status.sh · 서버에 둬요", lang="sh", fs=30, sid="narrow")
o.append(c1.html())
o.append(c1.mark(1, 1, "awk", AGENT))
o.append(c1.tag(1, 1, "자르고 붙이는 일은 여기서 끝내요", OK, size=30))
c2 = Code(96, 200 + c1.h + 36, 1728, '--allowedTools "Bash(ssh club *)"\n--allowedTools "Bash(ssh club sh status.sh)"', title="에이전트에게 준 허락", lang="sh", fs=40, sid="narrow")
o.append(f'<div{rise(2)}>{c2.html()}</div>')
o.append(c2.mark(2, 0, "ssh club *", ERR))
o.append(c2.tag(2, 0, "처음", ERR, size=32))
o.append(c2.mark(3, 1, "ssh club sh status.sh", OK))
o.append(c2.tag(3, 1, "고친 뒤", OK, size=32))
o.append(caption(200 + c1.h + 36 + c2.h + 44, "에이전트는 읽고 전하기만 해요. 틀릴 자리가 없어졌어요.", 4, size=36))
d.save("narrow", o, "규칙을 더 길게 쓰지 않았어요. 틀릴 자리를 없앴어요. 디스크 값을 자르고 시간을 다듬는 일은 사람이 만든 status.sh가 해요. awk도 이 안에 있어요. 3파트에서 scp로 서버에 보낸 그 파일이에요. 그리고 허락을 ssh club 별표에서 이 명령 하나로 좁혔어요. 별표는 서버의 모든 명령이라 지우는 명령도 들어가요. 지금 필요한 것은 상태 보기뿐이니 그것만 열어요. 규칙 파일 CLAUDE.md에도 이 명령만 적어요. 작은 모델일수록 고를 것이 적을 때 잘해요. 큰 모델을 쓰더라도 서버에서 무엇을 할 수 있는지는 이렇게 좁혀 둬요.")

o = d.page("agent_ok", P6, "같은 부탁이 세 번 모두 맞았어요")
B = O("195-14-agent-script").split("\n")
t = term("agent_ok", [(kind(l), l) for l in B if l], room=520, top=46, title="ssh club sh status.sh만 허용했어요")
o.append(t.html())
i, j = t.find("[결과]"), t.find("[답]")
o.append(t.mark(1, i, "44%", OK))
o.append(t.mark(1, j, "44%", OK))
o.append(t.mark(2, i, "1:44", NET))
o.append(t.mark(2, None, "1시간 44분", NET))
o.append(caption(below(t, 50), "답의 숫자마다 [결과]에 같은 숫자가 있는지 봐요. 없으면 지어낸 숫자예요.", 3, size=36))
o.append(note(96, below(t, 50) + 80, 1700, "그다음 사람이 같은 명령을 한 번 더 쳐 봐요: ssh club sh status.sh", SUB, 32, rise(4)))
d.save("agent_ok", o, "같은 모델, 같은 부탁이에요. 이번에는 결과에 44퍼센트와 1시간 44분이 있고, 답에도 똑같은 숫자가 있어요. 세 번 돌려 세 번 모두 결과와 답이 같았어요. 확인하는 방법도 간단해요. 답에 나온 숫자를 하나씩 짚어서 결과 줄에 있는지 봐요. 앞 장의 18퍼센트는 결과 어디에도 없었어요. 그래도 마지막에는 사람이 같은 명령을 한 번 쳐 봐요. 에이전트 화면이 아니라 서버에게 직접 묻는 거예요. 앞으로 모든 강의의 에이전트 실습이 이렇게 끝나요." + RUNA + " 디스크 값이 앞의 40퍼센트와 다른 것은 그사이 컴퓨터가 더 쓴 거예요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Permission denied (publickey…)", "키나 사용자 이름이 달라요", "-i로 키를, 골뱅이 앞의 이름을 확인"],
           ["Permissions 0644 … are too open", "개인 키를 남도 읽을 수 있어요", "chmod 600 키파일"],
           ["HOST IDENTIFICATION HAS CHANGED!", "저장한 지문과 서버 지문이 달라요", "내가 새로 만들었을 때만 ssh-keygen -R"],
           ["administratively prohibited", "서버가 터널을 막아 뒀어요", "관리자가 AllowTcpForwarding을 열어요"],
           ["Connection refused", "그 포트에서 듣는 프로그램이 없어요", "서버가 켜졌는지, 포트가 맞는지"],
           ["Connection timed out", "방화벽이나 주소에서 막혔어요", "3강의 방화벽 규칙과 공인 IP"]],
          "오류를 만나면 어디까지 갔는지부터 물어요. Permission denied와 지문 경고는 서버까지 닿은 거예요. refused는 컴퓨터에는 닿았는데 듣는 프로그램이 없는 것이고, timed out은 아무 답도 못 받은 거예요. 뒤의 둘은 키를 바꿔도 소용없어요. refused와 timed out은 오늘 실습에서 만들지 않은 표준 문구예요. 나머지 네 개는 오늘 화면에서 본 메시지예요.",
          cols=(("메시지", 640), ("원인", 520), ("해결", 568)), fs=27, rowh=112)
d.recap([("서버에 들어갈 때", "ssh -i 키", "ssh -p 2222 -i ~/.ssh/club-key student@localhost", ME),
         ("자주 들어가는 서버", "~/.ssh/config", "Host club", ME),
         ("파일을 보낼 때", "scp", "scp status.sh club:status.sh", NET),
         ("안쪽 화면을 볼 때", "ssh -L", "ssh -N -L 8080:web:80 club", NET),
         ("새 클라우드 서버", "22번 닫기", "Session Manager, IAP", OK),
         ("에이전트에게 맡길 때", "명령 하나만", '--allowedTools "Bash(ssh club sh status.sh)"', AGENT)],
        "다음 강의에서는 카페 API를 이미지 하나로 묶어요. 서버에 들어가 하나씩 깔지 않아도 돼요.",
        "오늘 쓴 것을 언제 쓰는지로 봐요. 처음 들어갈 때는 키를 직접 말하고, 자주 가는 서버에는 이름을 붙여요. 파일은 scp로 보내고, 밖으로 안 연 화면은 터널로 봐요. 클라우드에 새 서버를 만든다면 22번을 닫는 방법부터 골라요. 에이전트에게는 명령 하나만 열어 줘요. 서버에 들어가 파이썬과 패키지를 하나씩 까는 일은 금방 지겨워져요. 다음 강의에서는 앱과 실행 환경을 통째로 묶어서, 들어가지 않고 배포할 준비를 해요. 끝나면 docker compose down으로 연습 서버를 지워요.")
d.cheatsheet("SSH 명령과 낱말",
             ("명령", ME, [("ssh-keygen -t ed25519", "키 한 쌍을 만들어요"), ("ssh 이름 명령", "서버에서 명령 하나만 실행"), ("scp 파일 이름:자리", "파일을 서버로 보내요"),
                         ("ssh -N -L 내포트:대상:포트", "터널을 열어요. 끝에 서버 이름"), ("ssh-keygen -R \"[주소]:포트\"", "저장한 지문을 지워요"), ("chmod 600 키파일", "나만 읽게 해요")]),
             ("낱말", NET, [("개인 키", "내 컴퓨터에만 둬요"), ("공개 키 .pub", "서버에 등록해요"), ("known_hosts", "저장한 서버 지문 목록"), ("터널", "SSH 접속 속으로 지나가는 길"),
                          ("Session Manager", "AWS에서 22번 없이"), ("IAP", "GCP에서 구글이 먼저 확인")]),
             "왼쪽은 오늘 친 명령, 오른쪽은 낱말이에요. 22번을 닫고 들어가는 명령 두 개는 교안의 명령어 요약에도 있어요. 시험을 본다면 이 두 가지를 물을게요. 어느 키를 서버에 두나요? 지문 경고를 만나면 무엇부터 확인하나요?", kw=(400, 270))

PARTS = [("Lightbulb", NET, "들어가기", "hook", "checks"), ("Key", ME, "키로 들어가기", "keygen", "perm"), ("Settings", ME, "이름과 파일", "config", "scp"),
         ("Link", NET, "터널", "tunnel", "opened"), ("Lock", OK, "바뀐 서버, 닫은 문", "changed", "gcpscr"), ("Tool", AGENT, "에이전트에게 맡기면", "agent_wide", "agent_ok")]
WANT = ["cover", "toc", "hook", "checks", "keygen", "where", "servers", "first", "login", "perm", "config", "scp", "tunnel", "blocked", "opened",
        "changed", "cloud", "keyscr", "door", "doorscr", "gcpscr", "agent_wide", "narrow", "agent_ok", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 모니터 없는 서버와 두 번의 확인이에요. 2파트는 키를 만들어 들어가고, 일부러 고장 내 봐요. 3파트는 접속에 이름을 붙이고 파일을 보내요. 4파트는 밖에서 안 보이는 화면을 터널로 열어요. 5파트는 서버를 새로 만들었을 때의 경고와, 22번 문을 닫는 방법이에요. 6파트는 에이전트에게 서버 상태를 물었다가 지어낸 숫자를 받고, 고쳐서 다시 묻는 이야기예요.")
