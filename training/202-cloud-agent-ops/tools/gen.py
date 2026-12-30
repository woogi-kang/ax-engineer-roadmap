"""Generates every slide of "에이전트에게 클라우드 맡기기" (AWS와 GCP 11강) and slides/deck.json.

Story: "find what we pay for and don't use" is three commands for an agent, and the same agent could delete a server.
Part 1 splits the work into looking, proposing and doing, and the fences into three. Part 2 writes the answer first, with
a script. Part 3 lets the agent look and matches its answer with that list. Part 4 tries to delete with the agent's key and
is refused, then a person deletes and looks again. Part 5 connects AWS's own MCP server and shows how much the search words
decide, and that the cited page still has to be opened. Part 6 names the two official servers and the three things to
prepare on a real account.

Real output: tools/demo.sh (202-01..05), AWS CLI 2.44.8 against Moto with its permission check on, 2026-12-28.
202-agent.txt is the first of three runs of Claude Code 2.1.358 with qwen3-4b-32k; its last line, "[정답]", is what the test
had created. 202-agent-docs.txt is a run of the documentation search on the same day. The counts of the bar chart are three
runs each. The addresses of the official MCP servers were read in the documents; nothing was run on a real account.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: one terminal, one table or one diagram
2. labels sit on the thing (the refused action, the unused address)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks (tools/clouddeck.py): agent magenta, me teal, allowed green, refused and wasted red
5. a comparison changes one thing (the same commands with the agent's key and with mine, the same question with other words)
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "에이전트에게 클라우드 맡기기", 11)
O = lambda k: read_out(HERE, "202-" + k)  # noqa: E731
RUNN = " 출력은 2026년 12월 28일에 흉내 AWS에서 실제로 받은 결과예요. 번호는 켤 때마다 달라요."
RUNA = " 2026년 12월 28일에 Claude Code와 로컬 모델 qwen3 4B로 실제로 받은 결과예요."


def term(rows, y=200, max_h=660, hi=50, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h, in sizes that are multiples of 5 (whole-pixel letters keep the marks in place)."""
    for fs in range(hi, 19, -5):
        out = flow(rows, w, fs, keep)
        if 86 + len(out) * fs * 1.5 <= max_h or fs == 20:
            return Term(x, y, w, out, fs=fs, title=title, sid=sid)


def out(lines):
    return [("out", l.replace("\t", "   ")) for l in lines]


def big(x, y, text, color, order=None, fs=42, w=None, attrs="", weight=900):
    ws = f"width:{w}px;word-break:keep-all" if w else "white-space:nowrap"
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:{fs}px;font-weight:{weight};line-height:1.4;color:{color};{ws}", text, (rise(order) if order else "") + attrs)


# cover ---------------------------------------------------------------------------------------------------------------
art = []
for k, (n, c, m) in enumerate((("조회", GR, "맡겨요"), ("제안", GR, "맡겨요"), ("실행", RED, "사람이 해요"))):
    art.append(f'<div{rise(1 + (k == 2))}{DELAY(k * 90)} style="position:absolute;left:1130px;top:{310 + k * 150}px;width:630px;height:116px;box-sizing:border-box;border-radius:16px;border:4px solid {lt(c)};background:#252C3A;'
               f'display:flex;align-items:center;justify-content:space-between;padding:0 36px">' + p("font-size:44px;font-weight:700;color:#F6F5F1", n) + p(f"font-size:36px;font-weight:900;color:{lt(c)}", m) + '</div>')
d.cover(["에이전트에게", "클라우드 맡기기"], ["찾는 일은 맡기고,", "지우는 일은 권한으로 막아요"], art,
        "3강부터 강의마다 끝에서 에이전트에게 작은 일을 하나씩 맡겨 봤어요. 오늘은 그 일을 제대로 해요. 안 쓰는데 요금이 나가는 자원을 찾게 하고, 지우는 일은 못 하게 권한에서 막아요. 오른쪽처럼 조회와 제안은 맡기고 실행은 사람이 해요. 뒤에서는 AWS가 직접 운영하는 문서 검색을 에이전트에게 붙여서 모델이 모르는 새 내용을 찾아오게 해요. 이번에도 흉내 AWS로 하니 계정과 카드가 없어도 돼요.")

# part 1 --------------------------------------------------------------------------------------------------------------
A = O("agent").split("\n")
calls = [l for l in A if l.startswith("[도구]")]
o = d.page("hook", "1. 들어가기", "\"안 쓰는데 요금 나가는 것 좀 찾아 줘\"는 명령 세 번이에요")
short = [("cmd", re.search(r"aws ec2 describe-\w+", l)[0] + " …") for l in calls]
t = term(short, max_h=400, hi=50, title="에이전트가 친 명령 (뒤는 줄였어요)", sid="hook")
o.append(t.html())
for k, w_ in enumerate(("describe-instances", "describe-addresses", "describe-volumes")):
    o.append(t.mark(1, k, w_, AGENT, alpha=0.39))
    o.append(t.tag(1, k, ("서버", "공인 IP", "디스크")[k], AGENT, size=36))
y = 200 + t.h + 70
o.append(big(96, y, f'콘솔에서 하면 <span style="color:{GRAY}">화면을 옮겨 다니며 열 번 넘게 눌러요</span>', INK, 2, 44))
o.append(big(96, y + 100, f'그런데 같은 키로 <span style="color:{ERR}">서버를 지울 수도 있어요</span>', INK, 3, 44))
o.append(caption(y + 230, "빠른 것은 그대로 쓰고, 위험한 것만 못 하게 만들어요.", 4, size=38))
d.save("hook", o, "2강에서 안 쓰는 자원이 돈을 새게 한다고 했죠. 그런데 찾는 일이 귀찮아요. 콘솔에서는 서버 화면, 디스크 화면, 주소 화면을 옮겨 다니며 열 번 넘게 눌러야 해요. 에이전트는 명령 세 번으로 끝냈어요. 화면에는 명령의 뒷부분을 줄였고, 전체는 3파트에서 봐요. 걱정은 하나예요. 이 에이전트가 들고 있는 키가 내 관리자 키라면 서버를 지우는 명령도 똑같이 쳐져요. 오늘 할 일은 빠른 것은 살리고 위험한 것만 못 하게 만드는 거예요." + RUNA, part=("p1", "들어가기"))

o = d.page("stages", "1. 들어가기", "맡기는 정도를 조회, 제안, 실행으로 나눠요")
ST = [("조회", "안 쓰는 디스크 찾기, 어제 비용 보기", "읽기 전용", OK), ("제안", "지울 목록과 명령 초안 쓰기", "읽기 전용", OK), ("실행", "지우기, 배포하기", "사람이 직접, 또는 연습용 프로젝트에서만", ERR)]
for k, (n, ex, au, c_) in enumerate(ST):
    y = 220 + k * 205
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{96 + k * 60}px;top:{y}px;width:{1728 - k * 60}px;height:176px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};border-left:14px solid {c_}"></div>')
    o.append(big(150 + k * 60, y + 54, n, c_, k + 1, 48))
    o.append(big(340 + k * 60, y + 26, ex, INK, k + 1, 38, weight=700))
    o.append(big(340 + k * 60, y + 94, f'권한: <b style="color:{c_}">{au}</b>', SUB, k + 1, 32, weight=400))
o.append(caption(870, "처음에는 제안까지만 맡겨요. 두 단계는 같은 읽기 전용 권한이면 돼요.", 4, size=38))
d.save("stages", o, "에이전트에게 맡기는 일을 세 단계로 나눠요. 조회는 보기만 하는 일이에요. 안 쓰는 디스크를 찾거나 어제 비용을 보는 일이죠. 제안은 지울 목록을 만들고 명령 초안을 쓰는 일이에요. 글로 쓰기만 하니까 권한은 조회와 똑같이 읽기 전용이면 돼요. 실행은 정말로 지우고 배포하는 일이에요. 되돌리기 어려워서 사람이 직접 하거나, 망가져도 괜찮은 연습용 프로젝트에서만 맡겨요. 처음에는 제안까지만 맡겨요. 제안이 몇 주 동안 계속 맞았는지 보고 다음 단계를 생각해요.")

o = d.page("layers", "1. 들어가기", "막는 곳은 세 겹이고, 가장 단단한 곳은 권한이에요")
LY = [("규칙 파일", "CLAUDE.md", "말로 부탁해요. 모델이 안 지킬 수 있어요", GRAY), ("도구 허용", "--allowedTools", "정한 명령만 실행돼요. 넓게 열면 뚫려요", AGENT), ("클라우드 권한", "readonly-policy.json", "클라우드가 거절해요. 말로는 못 넘어요", OK)]
for k, (n, v, s_, c_) in enumerate(LY):
    y = 220 + k * 200
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:172px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};border-left:{(8, 16, 28)[k]}px solid {c_}"></div>')
    o.append(big(160, y + 24, n, c_, k + 1, 46))
    o.append(big(160, y + 96, s_, SUB, k + 1, 34, weight=400))
    o.append(p(f"position:absolute;left:1090px;top:{y + 56}px;font-family:{MONO};font-size:45px;font-weight:700;line-height:1.4;color:{INK};white-space:nowrap", v, rise(k + 1)))
o.append(caption(860, "세 겹을 모두 둬요. 오늘은 클라우드 권한이 정말 막는지 지워 보면서 확인해요.", 4, size=38))
d.save("layers", o, "막는 방법도 세 겹이에요. 8강에서 본 그림을 다시 봐요. 규칙 파일은 부탁이에요. 지우지 말라고 적어도 모델이 놓칠 수 있어요. 도구 허용은 Claude Code가 지켜 줘요. 정한 모양의 명령만 실행돼요. 다만 aws 별표처럼 넓게 열어 두면 지우는 명령도 통과해요. 클라우드 권한은 AWS가 지켜요. 키에 없는 일은 누가 어떻게 말해도 거절돼요. 위의 두 겹이 필요 없다는 뜻은 아니에요. 규칙이 있어야 일을 제대로 하고, 허용이 있어야 엉뚱한 명령을 덜 쳐요. 마지막에 믿을 것이 권한이라는 뜻이에요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("seed", "2. 답을 먼저 만들기", "쓰는 서버 한 대와 잊힌 것 세 개를 섞어 뒀어요")
for k, (n, s_, c_, x, w_) in enumerate((("club-web", "신청 페이지가 돌아요", OK, 96, 400), ("old-test", "꺼진 서버", ERR, 560, 400), ("디스크 50GB", "어디에도 안 붙었어요", ERR, 992, 400), ("공인 IP", "어디에도 안 붙었어요", ERR, 1424, 400))):
    o.append(nbox(x, 220, w_, 200, n, c_, s_, order=1 + (k > 0), fs=44, mono=False).replace("font-size:22px", "font-size:28px"))
o.append(caption(440, "쓰는 중", 1, color=OK, size=34, x=96, w=400))
o.append(caption(440, "안 쓰는데 요금이 나갈 수 있어요", 2, color=ERR, size=34, x=560, w=1264))
c = Code(96, 530, 1728, '"Effect": "Allow",\n"Action": ["ec2:Describe*"],\n"Resource": "*"', title="readonly-policy.json의 가운데", lang="json", fs=40, sid="seed")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 1, "ec2:Describe*", OK, alpha=0.39))
o.append(c.tag(3, 1, "에이전트의 권한은 이 한 줄", AGENT, size=34))
o.append(caption(530 + c.h + 50, "관리자 kim은 여러분이에요. 지우는 일은 kim만 할 수 있어요.", 4, color=ME, size=38))
d.save("seed", o, "실습 폴더에서 docker compose up과 setup.sh를 실행하면 흉내 AWS가 채워져요. 쓰는 서버는 club-web 한 대예요. 나머지 세 개는 잊힌 것이에요. 꺼진 서버 old-test, 어디에도 안 붙은 50기가바이트 디스크, 어디에도 안 붙은 공인 IP예요. 신분도 두 개 만들어 줘요. 관리자 kim은 여러분이고, 에이전트는 agent 프로필을 써요. 에이전트의 권한은 화면 아래의 한 줄이에요. ec2에서 Describe로 시작하는 동작, 보기만 하는 동작이에요. 8강에서 만든 방법 그대로라 오늘은 스크립트가 대신 만들어 줘요.", part=("p2", "답을 먼저 만들기"))

o = d.page("inventory", "2. 답을 먼저 만들기", "에이전트에게 묻기 전에 내 답을 만들어요")
t = term(rows_of(O("02")), max_h=560, hi=45, title="AWS_PROFILE=kim", sid="inventory")
o.append(t.html())
o.append(t.mark(1, None, "i-27a279955bae13be0", ERR, alpha=0.39))
o.append(t.mark(1, None, "vol-bf2b20d77b366546b", ERR, alpha=0.39))
o.append(t.mark(1, None, "eipalloc-a8f8c654fd1ec645d", ERR, alpha=0.39))
o.append(caption(200 + t.h + 45, "답을 모르고 물으면 틀린 답도 그럴듯해 보여요.", 2, size=40))
o.append(caption(200 + t.h + 115, "inventory.sh는 describe 명령 세 개를 모은 파일이에요. 늘 같은 답이 나와요.", 3, color=SUB, size=34))
d.save("inventory", o, "에이전트에게 묻기 전에 먼저 답을 만들어요. inventory.sh는 describe 명령 세 개를 모아 둔 짧은 스크립트예요. 꺼진 서버 하나, 안 붙은 디스크 하나, 안 붙은 공인 IP 하나가 나왔어요. 왜 이렇게 할까요? 답을 모르는 채로 물으면 틀린 답도 그럴듯해 보여요. 앞 강의에서 숫자를 지어내거나 안 지우고 지웠다고 한 답을 봤잖아요. 스크립트는 같은 상태에서 늘 같은 답을 내요. 그럼 스크립트만 쓰면 되지 않느냐고 물을 수 있어요. 조건이 정해져 있으면 그게 맞아요. 에이전트는 조건을 말로 바꿔 물을 때, 이름과 태그를 보고 까닭까지 정리할 때 도움이 돼요." + RUNN)

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("ask", "3. 에이전트에게 찾게 하기", "읽기 전용 키를 주고 describe만 열어요")
t = term([("cmd", 'AWS_PROFILE=agent claude -p "쓰지 않는데 요금이 나올 수 있는 자원을 찾아 주세요. 서버, 공인 IP, 디스크 목록을 하나씩 조회하고, 꺼진 서버와 안 쓰는 IP와 안 쓰는 디스크를 표로 정리해 주세요." \\'),
          ("cmd2", '  --model qwen3-4b-32k --tools Bash --allowedTools "Bash(aws ec2 describe-*)" \\'), ("cmd2", "  --output-format stream-json --verbose | uv run show_run.py")], max_h=420, hi=30, sid="ask")
o.append(t.html())
o.append(t.mark(1, None, "AWS_PROFILE=agent", OK, alpha=0.39))
o.append(t.mark(2, None, '"Bash(aws ec2 describe-*)"', AGENT, alpha=0.39))
y = 200 + t.h + 50
c = Code(96, y, 1728, "- 디스크 목록(available이면 안 쓰는 디스크):\n  `aws ec2 describe-volumes --query \"Volumes[].[VolumeId,Size,State]\" --output text`", title="CLAUDE.md의 한 줄", lang="md", fs=30, sid="ask")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, "available이면 안 쓰는 디스크", GR, alpha=0.39))
o.append(caption(y + c.h + 40, "명령만 적지 않고, 결과를 어떻게 읽는지도 한 마디 적어 줘요.", 4, size=36))
d.save("ask", o, "이제 에이전트에게 물어요. 세 겹이 한 명령에 다 들어 있어요. 맨 앞의 AWS_PROFILE=agent가 읽기 전용 키예요. allowedTools는 aws ec2 describe로 시작하는 명령만 열어요. 그리고 폴더의 CLAUDE.md에 쓸 명령을 적어 뒀어요. 아래 한 줄을 보면 명령 앞에 available이면 안 쓰는 디스크라는 말이 있어요. 결과를 어떻게 읽는지 알려 주는 말이에요. 작은 모델은 명령을 잘 쳐 놓고 결과를 잘못 읽는 일이 많아서, 이 한 마디가 꽤 도움이 돼요.", part=("p3", "에이전트에게 찾게 하기"))

o = d.page("calls", "3. 에이전트에게 찾게 하기", "세 번 조회해서 받은 목록 안에 답이 있어요")
res = [l for l in A if l.startswith("[결과]")]
rows = []
for l in res:
    a_ = l[len("[결과] "):].split(" / ")
    rows += out(["[결과] " + a_[0]] + ["       " + x_ for x_ in a_[1:]]) + [("out", "")]
t = term(rows[:-1], max_h=600, hi=40, title="에이전트가 받은 결과 (빗금 자리에서 줄을 나눴어요)", sid="calls")
o.append(t.html())
o.append(t.mark(1, None, "stopped", ERR, alpha=0.39))
o.append(t.tag(1, t.find("stopped"), "꺼진 서버", ERR, size=30))
i2 = t.find("127.227.8.174")
o.append(t.mark(2, i2, "eipalloc-005fcd91e1d0cf529", ERR, alpha=0.39))
o.append(t.tag(2, i2, "뒤에 서버 번호가 없어요", ERR, size=30))
o.append(t.mark(3, None, "available", ERR, alpha=0.39))
o.append(t.tag(3, t.find("available"), "안 붙은 디스크", ERR, size=30))
o.append(caption(200 + t.h + 45, "디스크가 세 개인 까닭은 서버 두 대에 처음 디스크가 하나씩 있어서예요.", 4, size=34))
d.save("calls", o, "에이전트는 서버, 주소, 디스크 목록을 차례로 조회했어요. 첫 결과에서 old-test가 stopped예요. 둘째 결과의 주소는 두 개인데, 아래 주소는 뒤에 서버 번호가 없어요. 아무 데도 안 붙었다는 뜻이에요. 셋째 결과에서는 50기가바이트 디스크만 available이에요. in-use인 두 개는 서버를 켤 때 같이 만들어진 처음 디스크예요. 꺼진 old-test의 디스크도 쓰는 중으로 나온다는 점을 봐요. 이 디스크에도 요금이 나가지만, 서버를 지우면 같이 없어져요. 이 실행은 같은 모양으로 채운 다른 흉내 AWS에서 받은 것이라 번호가 앞 화면과 달라요." + RUNA)

ans = [[x_.strip() for x_ in l.strip("|").split("|")] for l in A if l.startswith("| ")][1:]
truth = json.loads(next(l for l in A if l.startswith("[정답]"))[len("[정답] "):])
o = d.page("match", "3. 에이전트에게 찾게 하기", "답의 번호를 내 목록과 글자까지 맞춰 봐요")
MT = [["꺼진 서버", ans[0][1], truth["old"]], ["안 쓰는 공인 IP", ans[1][1], truth["free_ip"]], ["안 쓰는 디스크", ans[2][1], truth["volume"]]]
assert all(r[1] == r[2] for r in MT) and truth["web"] not in "".join(sum(ans, []))
o.append(table(96, 215, 1728, [("", 320), ("에이전트의 답", 640), ("미리 적어 둔 정답", 640), ("", 128)], [r + ["같아요"] for r in MT], fs=32, rowh=104, mono_cols=(1, 2), attrs=STAGGER(1, 90),
               colors={(r, 1): AGENT for r in range(3)} | {(r, 2): ME for r in range(3)} | {(r, 3): OK for r in range(3)}))
for k, (q_, s_) in enumerate((("번호가 목록에 정말 있나요?", "없는 번호면 모델이 지어낸 거예요"), ("club-web이 섞이지 않았나요?", "쓰는 것을 지우면 서비스가 멈춰요"))):
    o.append(big(96, 660 + k * 92, q_, INK, k + 2, 40))
    o.append(big(780, 664 + k * 92, s_, SUB, k + 2, 34, weight=400))
o.append(caption(870, "세 번 돌려 세 번 모두 정답과 같았어요. 그래도 지우기 전에는 매번 맞춰 봐요.", 4, color=OK, size=36))
d.save("match", o, "에이전트가 표로 답했어요. 왼쪽이 에이전트의 답, 오른쪽이 이 시험을 준비할 때 적어 둔 정답이에요. 여러분은 inventory.sh의 결과를 오른쪽에 놓고 보면 돼요. 두 가지를 봐요. 첫째, 번호가 목록에 정말 있는지예요. 자릿수가 긴 번호는 눈대중으로 보면 비슷해 보여서, 복사해서 찾는 편이 나아요. 둘째, 쓰고 있는 club-web이 지울 목록에 섞이지 않았는지예요. 세 번 돌려 세 번 모두 맞았어요. 세 번은 많은 수가 아니에요. 지우는 일은 되돌릴 수 없으니 맞춰 보는 일은 매번 해요." + RUNA)

# part 4 --------------------------------------------------------------------------------------------------------------
o = d.page("deny", "4. 지우기는 사람이", "에이전트의 키로 지우면 AWS가 거절해요")
t = term([r for r in rows_of(O("03")) if r[1].strip()], max_h=620, hi=35, title="AWS_PROFILE=agent", keep=["ec2:DeleteVolume", "ec2:ReleaseAddress", "user/club-agent"], sid="deny")
o.append(t.html())
o.append(t.mark(1, None, "(AccessDenied)", ERR, alpha=0.39))
o.append(t.box(1, None, "ec2:DeleteVolume", ERR))
o.append(t.mark(2, t.find("(AccessDenied)", 1), "(AccessDenied)", ERR, alpha=0.39))
o.append(t.box(2, None, "ec2:ReleaseAddress", ERR))
o.append(caption(200 + t.h + 45, "정책에 적은 것은 ec2:Describe* 하나라서, 적지 않은 두 동작이 막혔어요.", 3, size=36))
d.save("deny", o, "에이전트가 지우려고 하면 어떻게 될까요? 직접 에이전트의 신분으로 바꿔서 지워 봐요. 디스크 지우기도, 주소 돌려주기도 AccessDenied예요. 8강에서 배운 대로 읽어요. 누가는 club-agent, 무엇을은 DeleteVolume과 ReleaseAddress예요. 정책에 막으라고 적은 게 아니에요. 허락한 것이 Describe로 시작하는 동작뿐이라 나머지는 저절로 막혀요. 새로운 위험한 명령이 생겨도 마찬가지예요. 진짜 EC2는 같은 상황에서 UnauthorizedOperation이라는 이름으로 거절해요." + RUNN, part=("p4", "지우기는 사람이"))

o = d.page("wide", "4. 지우기는 사람이", "앞의 두 겹이 열려도 권한은 그대로예요")
WD = [["규칙 파일을 지워요", "열려요", "닫혀 있어요", "거절"], ["허용을 Bash(aws *)로 넓혀요", "닫혀 있어요", "열려요", "거절"], ["둘 다 열어요", "열려요", "열려요", "거절"]]
o.append(table(96, 230, 1728, [("이렇게 바꾸면", 640), ("규칙 파일", 340), ("도구 허용", 340), ("delete-volume의 끝", 408)], WD, fs=36, rowh=120, attrs=STAGGER(1, 90),
               colors={(r, c_): (ERR if WD[r][c_] == "열려요" else OK) for r in range(3) for c_ in (1, 2, 3)}))
o.append(caption(740, "사람의 실수도, 문서에 숨은 지시문도 여기서 멈춰요.", 2, size=42))
o.append(why("마지막 결정을 모델이 읽는 글이 아니라 클라우드의 정책에 맡겨요", 3))
d.save("wide", o, "세 겹 가운데 두 겹을 일부러 열어 본다고 생각해요. 규칙 파일을 지우면 부탁이 사라져요. 허용을 aws 별표로 넓히면 지우는 명령도 실행돼요. 그래도 끝은 같아요. 키가 할 수 없는 일이라 AWS가 거절해요. 표는 앞 화면의 거절이 키 때문이라는 사실에서 따라오는 결과예요. 웹 페이지나 문서에 이 디스크를 지우라는 글이 숨어 있고 에이전트가 거기에 속아도 마찬가지예요. LLM 운영 4강에서 본 인젝션이죠. 사람이 허용을 잘못 적는 실수도 여기서 걸러져요.")

o = d.page("human", "4. 지우기는 사람이", "목록을 확인한 사람이 지우고, 다시 조회해요")
t = term(rows_of(O("04")), max_h=400, hi=35, title="AWS_PROFILE=kim", sid="human", keep=["--query 'TerminatingInstances[0].CurrentState.Name'", "--output text"])
o.append(t.html())
o.append(t.mark(1, None, "delete-volume", ERR, alpha=0.39))
o.append(t.mark(1, None, "release-address", ERR, alpha=0.39))
o.append(t.mark(1, None, "terminate-instances", ERR, alpha=0.39))
t2 = term(rows_of(O("05")), y=200 + t.h + 36, max_h=330, hi=35, title="다시 조회", sid="human")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.tag(3, 2, "세 칸이 모두 비었어요", OK, size=34))
o.append(caption(200 + t.h + 36 + t2.h + 28, "명령이 조용히 끝난 것으로 믿지 않고, 같은 스크립트를 한 번 더 돌려요.", 4, size=34))
d.save("human", o, "목록을 확인한 사람이 관리자 kim으로 지워요. 디스크, 주소, 서버 순서로 하나씩 지웠어요. 앞의 두 명령은 성공하면 아무 말이 없고, 서버는 shutting-down이라고 답했어요. 그다음 inventory.sh를 한 번 더 돌려요. 세 칸이 모두 비었어요. 2강에서 정한 끝낼 때의 순서 그대로예요. 디스크를 지우기 전에는 안에 필요한 데이터가 없는지 꼭 확인해요. 지운 디스크는 되돌릴 수 없어요." + RUNN)

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("mcp", "5. 문서를 찾아오게", "모델이 모르는 새 내용은 AWS의 MCP 서버에서 찾아요")
o.append(nbox(96, 230, 440, 200, "Claude Code", AGENT, "로컬 모델 qwen3 4B", fs=42, mono=False).replace("font-size:22px", "font-size:28px"))
o.append(nbox(1184, 230, 640, 200, "AWS MCP Server", AWS, "AWS가 직접 운영해요", order=1, fs=42, mono=False).replace("font-size:22px", "font-size:28px"))
o.append(arrow(552, 290, 1166, 290, AGENT, 1, 6, 20, wipe=True))
o.append(label(860, 290, "검색어", AGENT, 1, 32, mono=False))
o.append(arrow(1166, 372, 552, 372, AWS, 2, 6, 20, wipe=True))
o.append(label(860, 372, "공식 문서의 글", AWS, 2, 32, mono=False))
c = Code(96, 490, 1728, src(HERE, "project", "docs", "mcp.json"), title="docs/mcp.json", lang="json", fs=35, sid="mcp")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 2, "https://aws-mcp.us-east-1.api.aws/mcp", AWS, alpha=0.39))
o.append(caption(490 + c.h + 36, "문서 검색은 로그인하지 않아도 돼요. 명령을 실행하는 도구는 로그인이 있어야 해요.", 4, size=34))
d.save("mcp", o, "모델은 배운 때까지의 AWS만 알아요. 1강에서 본 것처럼 이름이 바뀌거나 없어진 서비스를 자신 있게 권하기도 해요. 그래서 문서를 찾아오게 해요. AWS는 문서 검색과 명령 실행을 모아 둔 MCP 서버를 직접 운영해요. 도구 호출과 MCP 과목에서는 우리가 서버를 만들었는데, 이번에는 남이 운영하는 서버에 주소만 적어서 붙여요. mcp.json에 적을 것은 주소 하나예요. 문서 검색은 로그인 없이 되고, 계정에 명령을 치는 도구는 로그인을 하지 않으면 거절돼요. 직접 불러서 확인했어요.", part=("p5", "문서를 찾아오게"))
DO = O("agent-docs").split("\n")
o = d.page("docs_run", "5. 문서를 찾아오게", "검색어까지 정해 줬더니 맞는 답을 가져왔어요")
rows = out([DO[0], DO[1]] + [l for l in DO[3:] if l.strip()])
t = term(rows, max_h=700, hi=35, title="docs 폴더 · Claude Code와 qwen3 4B (검색 결과 한 줄은 뺐어요)", keep=['"Session Manager no open inbound ports no SSH keys",', "SSH 키나 22번 포트를 열 필요가 없습니다."], sid="docs_run")
o.append(t.html())
o.append(t.mark(1, None, "Session Manager no open inbound ports no SSH keys", AWS, alpha=0.39))
o.append(t.mark(2, None, "SSH 키나 22번 포트를 열 필요가 없습니다.", OK, alpha=0.39))
o.append(t.box(3, None, "문서에서 못 찾았어요", ERR))
o.append(caption(200 + t.h + 36, "답은 맞는데, 못 찾았다면서 문서 주소를 적었어요.", 4, size=38))
d.save("docs_run", o, "4강에서 배운 것을 물었어요. Session Manager로 접속하면 22번 포트와 SSH 키가 필요한가요? 부탁의 끝에 검색어를 영어로 적어 줬고, 에이전트는 그 검색어를 글자 그대로 썼어요. 답은 둘 다 필요 없다예요. 맞아요. 그런데 아래쪽이 이상해요. 문서에서 못 찾았어요라고 적고는 바로 밑에 문서 제목과 주소를 적었어요. 규칙에는 답이 되는 영어 문장을 그대로 옮기라고 했는데 그것도 하지 않았어요. 그럼 이 답의 근거는 정말 있는 걸까요? 다음 장에서 열어 봐요." + RUNA)

o = d.page("source", "5. 문서를 찾아오게", "문서를 열어 답을 뒷받침하는 문장을 찾아요")
o.append(big(96, 225, "How can I use an SSH tunnel through Systems Manager to access my private VPC resources?", SUB, None, 32, 1728, weight=700))
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:310px;width:1728px;height:250px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};border-left:16px solid {AWS}"></div>')
o.append(big(160, 340, f'"It doesn\'t require <span id="s1" style="color:{OK}">SSH keys</span>, <span id="s2" style="color:{OK}">open inbound ports</span>, or a bastion host configuration."', INK, 1, 54, 1600, weight=700))
for k, (a_, b_) in enumerate((("SSH keys", "SSH 키가 필요 없어요"), ("open inbound ports", "들어오는 포트를 열지 않아요. 22번도 들어가요"))):
    o.append(big(96, 620 + k * 78, a_, OK, 2, 40))
    o.append(big(560, 622 + k * 78, b_, INK, 2, 38, weight=400))
o.append(caption(820, "문장이 있어요. 이제 이 답을 써도 돼요. 문장이 없으면 답을 버려요.", 3, size=40))
o.append(why("주소가 진짜인 것과 그 문서가 답을 뒷받침하는 것은 다른 일이에요", 4))
d.save("source", o, "에이전트가 적어 준 문서를 열어요. AWS가 운영하는 질문과 답 사이트의 글이에요. 첫 문단에 이 문장이 있어요. SSH 키도, 들어오는 포트도, 중간에 거치는 서버도 필요 없다는 말이에요. 22번은 들어오는 포트니까 여기 포함돼요. 에이전트가 받은 검색 결과에도 이 문장이 그대로 들어 있었어요. 받아 놓고도 못 찾았다고 한 거예요. 사람이 할 일은 답을 다시 푸는 게 아니라, 근거 문장 하나를 찾는 거예요. 영어가 어려우면 그 문단만 번역해서 읽어도 돼요. 문장이 없으면 답이 그럴듯해도 버려요.")

o = d.page("words", "5. 문서를 찾아오게", "검색어를 정해 줄수록 맞은 횟수가 늘었어요")
BW = 300
for k, (h_, s_, n_, c_) in enumerate((("서비스 이름 없이", "\"22번 포트를 열지 않고 접속하는 방법\"", 0, ERR), ("서비스 이름을 적고", "검색어는 에이전트가 정했어요", 1, OR), ("검색어까지 적어 줌", "실습에서 친 명령이에요", 3, OK))):
    y = 230 + k * 170
    o.append(big(96, y, h_, INK, None, 40))
    o.append(big(96, y + 62, s_, SUB, None, 30, weight=400))
    for j in range(3):
        o.append(f'<div style="position:absolute;left:{820 + j * (BW - 20)}px;top:{y + 8}px;width:{BW - 40}px;height:90px;box-sizing:border-box;border-radius:12px;border:3px dashed #C9C5BA"></div>')
    if n_:
        o.append(f'<div{STAGGER(k + 1, 90)} style="position:absolute;left:820px;top:{y + 8}px;height:90px;display:flex;flex-direction:row;gap:20px">' + "".join(f'<div style="width:{BW - 40}px;height:90px;border-radius:12px;background:{c_}"></div>' for _ in range(n_)) + '</div>')
    o.append(big(1690, y + 20, f"{n_} / 3", c_, k + 1, 46))
o.append(caption(760, "틀린 답에도 AWS의 진짜 문서가 근거로 붙어 있었어요.", 4, color=ERR, size=40))
o.append(caption(835, "EC2 Instance Connect를 권하거나, 22번을 열어야 한다고 답했어요.", 4, color=SUB, size=34))
d.save("words", o, "같은 모델, 같은 도구로 부탁만 바꿔 세 번씩 돌렸어요. 처음에는 서비스 이름 없이 22번 포트를 열지 않고 접속하는 방법을 물었어요. 한 번도 못 맞혔어요. 두 번은 EC2 Instance Connect를 권했는데 그냥 쓰면 22번을 열어야 하고, 한 번은 방법이 없다고 했어요. Session Manager라는 이름을 적어 주니 한 번 맞았어요. 나머지 두 번은 에이전트가 검색어에서 Session Manager를 빼고 SSH를 넣어서 SSH 문서를 가져왔어요. 검색어까지 적어 주니 세 번 모두 맞았어요. 부탁마다 세 번뿐이라 정확한 비율은 아니에요. 그래도 무엇을 찾을지 사람이 알수록 결과가 좋아진다는 것은 보여요. 그리고 틀린 답에도 진짜 AWS 문서가 붙어 있었다는 것을 꼭 기억해요." + RUNA)

# part 6 --------------------------------------------------------------------------------------------------------------
o = d.page("official", "6. 진짜 계정에서는", "AWS는 주소가 하나, GCP는 서비스마다 하나예요")
OF = [["주소", "하나로 모여 있어요", "서비스마다 달라요"], ["로그인", "브라우저 로그인, 또는 aws login의 임시 키", "구글 계정의 권한"], ["읽기만 허용", "IAM 정책으로 막아요", "쓰기 도구를 막는 정책이 있어요"]]
o.append(pairs(96, 210, 1728, OF, fs=34, rowh=112, first="", c0=0.2))
y = 210 + 100 + 3 * 112 + 30
t = term([("cmd", "claude mcp add aws-mcp https://aws-mcp.us-east-1.api.aws/mcp --transport http")], y=y, max_h=200, hi=30, sid="official")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(2, 0, "https://aws-mcp.us-east-1.api.aws/mcp", AWS, alpha=0.39))
o.append(caption(y + t.h + 36, "GCP의 Cloud Run은 run.googleapis.com/mcp, Compute Engine은 compute.googleapis.com/mcp예요.", 3, size=32))
d.save("official", o, "진짜 계정에 붙일 때 쓰는 공식 서버를 비교했어요. AWS는 주소 하나에 모든 서비스가 모여 있고, GCP는 서비스마다 주소가 달라요. 로그인은 AWS가 브라우저 로그인이나 임시 키, GCP는 구글 계정의 권한이에요. 읽기만 허용하는 방법도 있어요. AWS는 오늘 한 것처럼 정책으로 막고, GCP는 쓰기 도구를 막는 정책을 따로 줘요. 아래 명령은 Claude Code에 AWS 서버를 붙이는 명령이에요. 브라우저로 로그인하려면 신분에 AWSMCPSignInOAuthAccessPolicy라는 관리형 정책도 있어야 해요. 연결하면 진짜 계정으로 로그인하게 되니 수업에서는 읽기만 해요. 주소는 2026년 12월 28일에 두 회사의 공식 문서에서 확인했어요.", part=("p6", "진짜 계정에서는"))

o = d.page("ready", "6. 진짜 계정에서는", "연결하기 전에 신분, 프로젝트, 기록을 준비해요")
RD = [("에이전트용 신분을 따로 만들어요", "내 관리자 로그인을 그대로 주지 않아요", AGENT), ("연습용 프로젝트에서 시작해요", "손님이 쓰는 프로젝트와 나눠요", ME), ("누가 무엇을 했는지 기록을 봐요", "AWS는 CloudTrail, GCP는 Cloud Audit Logs", NET)]
for k, (h_, s_, c_) in enumerate(RD):
    y = 230 + k * 190
    o.append(badge(96, y + 10, k + 1, c_, k + 1, 80))
    o.append(big(215, y, h_, INK, k + 1, 48, attrs=DIM("rd")))
    o.append(big(215, y + 76, s_, SUB, k + 1, 36, weight=400, attrs=DIM("rd")))
o.append(caption(830, "신분이 따로 있어야 기록에서 사람이 한 일과 에이전트가 한 일이 갈려요.", 4, size=38))
d.save("ready", o, "진짜 계정에 연결하기 전에 세 가지를 준비해요. 첫째, 에이전트용 신분이에요. 내 관리자 로그인을 그대로 주면 오늘 만든 세 번째 겹이 없어져요. 둘째, 연습용 프로젝트예요. 손님이 쓰는 프로젝트와 나눠 두면 실수해도 서비스는 멈추지 않아요. 셋째, 기록이에요. AWS는 CloudTrail, GCP는 Cloud Audit Logs에 누가 무엇을 했는지 남아요. 첫째를 해 둬야 셋째가 쓸모 있어요. 같은 신분을 쓰면 기록에 모두 내 이름으로 남아서 누가 지웠는지 알 수 없어요. 다 했으면 docker compose down으로 흉내 AWS를 꺼요.")

o = d.page("logscr", "6. 진짜 계정에서는", "누가 했는지 보는 칸을 미리 찾아 둬요")
s = Pic(HERE, "aws-trail", 96, 180, 1240, "AWS · CloudTrail Event history", AWS)
g = Pic(HERE, "gcp-audit", 96, 560, 600, "GCP · 감사 로그", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 505, 10, 650, 196, AWS))
o.append(g.box(2, 160, 14, 440, 90, ERR))
o.append(points(1390, 240, 434, [("User name을 봐요", "에이전트의 신분이 여기에 남아요. 이 네 줄은 AWS가 저절로 한 일이라 비어 있어요.", AWS)], 1, 40, 32))
o.append(points(760, 640, 1064, [("데이터를 읽은 기록은 처음에 꺼져 있어요", "GCP에서 자원을 만들고 지운 기록은 늘 남아요. 에이전트가 무엇을 읽었는지도 보려면 켜야 하고, 켜면 로그 요금이 들 수 있어요.", ERR)], 2, 42, 34))
d.save("logscr", o, "기록을 보는 화면이에요. 위는 AWS의 CloudTrail이에요. 무엇을 했는지, 언제 했는지, 누가 했는지가 한 줄에 나와요. User name 칸에 에이전트의 신분이 남아요. 이 네 줄은 사람이 한 게 아니에요. 이 계정에서 서버 만들기 화면을 처음 열었더니 AWS가 기본 네트워크를 저절로 만들었고, 그래서 이름이 비어 있어요. 화면만 열어도 무언가 생길 수 있다는 것도 기억해 둬요. 아래는 GCP의 감사 로그 설정이에요. 자원을 만들고 지운 기록은 늘 남지만, 데이터를 읽고 쓴 기록은 처음에 꺼져 있어요. 에이전트가 무엇을 읽었는지까지 보려면 켜야 해요. AWS도 S3 파일을 읽은 기록 같은 것은 따로 켜야 남아요." + SEEN)

o = d.page("whoscr", "6. 진짜 계정에서는", "신분을 나눠 두면 누가 지우려 했는지 보여요")
s = Pic(HERE, "aws-denied", 96, 180, 1728, "AWS · 서버에 붙인 역할로 서버를 지워 봤어요", AWS)
g = Pic(HERE, "aws-whodid", 96, 480, 1200, "AWS · CloudTrail에 남은 두 줄", AWS)
o += [s.html(), g.html(2)]
o.append(s.box(1, 268, 91, 461, 112, ERR))
o.append(g.box(3, 928, 74, 1210, 120, INK))
o.append(g.box(2, 928, 144, 1210, 190, ERR))
o.append(points(1360, 520, 464, [("아래 줄은 서버의 역할", "막힌 시도도 기록에 남아요.", ERR), ("위 줄은 사람", "나중에 사람이 지웠어요.", INK)], 2, 40, 32, 40))
o.append(caption(800, "조회는 됐고 지우기만 막혔어요. 이름이 다르니 두 일이 헷갈리지 않아요.", 3, size=40))
d.save("whoscr", o, "흉내 AWS에서 본 거절을 진짜 AWS에서 다시 해 봤어요. 서버에 읽기만 되는 역할을 붙이고, 그 서버 안에서 자기 자신을 지워 봤어요. 목록 조회는 되고, 지우기는 UnauthorizedOperation이라는 이름으로 막혔어요. 아래는 CloudTrail이에요. TerminateInstances가 두 줄 있어요. 아래 줄은 방금 막힌 시도예요. 역할로 한 일이라 이름 칸에 서버 번호가 나와요. 막힌 일도 기록에 남는다는 걸 기억해요. 위 줄은 나중에 사람이 콘솔 로그인으로 지운 거예요. 에이전트에게 내 로그인을 그대로 줬다면 두 줄의 이름이 같았을 거예요. root라고 나온 것은 이 계정의 첫 로그인이라서예요. 회사에서는 사람마다 신분을 따로 만들어 써요." + SEEN2)

o = d.page("toolscr", "6. 진짜 계정에서는", "올려 둔 에이전트가 부른 도구도 로그로 봐요")
s = Pic(HERE, "aws-logstream", 96, 180, 1728, "AWS · CloudWatch에서 tool을 찾았어요", AWS)
g = Pic(HERE, "aws-loggroups", 96, 590, 1000, "AWS · 로그 그룹 목록", AWS)
o += [s.html(), g.html(2)]
o.append(s.box(1, 430, 118, 960, 290, AGENT))
o.append(g.box(2, 975, 94, 1042, 194, ERR))
o.append(points(1160, 650, 664, [("도구 이름을 직접 남겨요", "코드에 한 줄 적어 둬야 이렇게 찾아져요.", AGENT), ("보관 기간은 Never expire", "처음에는 끝없이 쌓여요. 기간을 정해요.", ERR)], 1, 42, 34, 36))
d.save("toolscr", o, "10강의 에이전트를 AgentCore Runtime에 올리고, 로그에서 tool이라는 말을 찾은 화면이에요. 손님마다 로그가 따로 쌓이고, 어떤 도구를 불렀는지가 한 줄씩 나와요. 이건 저절로 되는 게 아니에요. 도구를 부를 때 세션과 도구 이름을 한 줄 출력하게 코드에 적어 뒀기 때문이에요. LLM 운영에서 배운 기록 남기기와 같아요. 앞 장의 CloudTrail은 AWS에 무엇을 했는지를, 이 로그는 에이전트가 무엇을 했는지를 보여 줘요. 아래는 로그 그룹 목록이에요. 보관 기간이 Never expire, 끝없이 보관이에요. 로그도 저장한 만큼 요금이 붙으니 30일처럼 기간을 정해요. 에이전트를 지워도 로그 그룹은 남아서 따로 지웠어요." + SEEN2)

o = d.page("runlogscr", "6. 진짜 계정에서는", "Cloud Run은 만든 기록과 손님의 요청이 한 목록에 있어요")
s = Pic(HERE, "gcp-runlog", 96, 180, 1728, "GCP · Cloud Run 서비스의 로그", GCP)
o.append(s.html())
o.append(s.box(1, 344, 76, 1274, 108, GCP))
o.append(s.box(2, 344, 280, 1274, 380, OK))
o.append(points(96, 800, 820, [("CreateService는 누가 만들었는지", "회색으로 가린 곳에 만든 사람의 메일이 나와요.", GCP)], 1, 42, 34))
o.append(points(1004, 800, 820, [("GET 200은 손님의 요청", "걸린 시간과 주소가 같이 나와요.", OK)], 2, 42, 34))
d.save("runlogscr", o, "GCP에서도 같은 것을 찾아 봐요. 6강에서 올린 Cloud Run 서비스의 로그예요. 맨 위는 CreateService, 서비스를 만든 기록이에요. 가린 자리에 만든 사람의 메일 주소가 나와요. 에이전트에게 서비스 계정을 따로 주면 여기에 그 이름이 남아요. 가운데는 컨테이너가 켜지고 8080번에서 답한 기록이에요. 아래 세 줄은 브라우저로 연 요청이에요. 200은 잘 답했다는 뜻이고, 6에서 8밀리초 걸렸어요. AWS에서는 CloudTrail과 CloudWatch로 나뉘어 있던 것이 여기서는 한 목록에 섞여 나와요. 찾을 때는 종류를 골라서 봐요." + SEEN2)

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["에이전트가 명령을 설명만 해요", "규칙에 \"바로 실행해요\"가 없어요", "CLAUDE.md에 쓸 명령을 그대로 적어요"], ["This Bash command contains multiple operations", "에이전트가 파이프를 덧붙였어요", "여러 단계는 스크립트 하나로 만들어요"],
           ["번호가 내 목록에 없어요", "모델이 지어냈어요", "inventory.sh와 맞춰 보고 버려요"], ["MCP 도구가 안 보여요", "mcp.json이 없는 폴더예요", "cd docs를 했는지 봐요"]],
          "막힐 때 보는 표예요. 첫 줄은 작은 모델에서 가장 자주 봐요. 명령을 치지 않고 치는 방법만 길게 설명해요. 규칙 파일에 쓸 명령과 바로 실행하라는 말을 적으면 많이 줄어요. 둘째 줄은 허용한 명령 뒤에 파이프가 붙어서 거절된 거예요. 셋째 줄이 가장 위험해요. 번호가 그럴듯해도 목록에 없으면 버려요. 넷째 줄은 문서 검색 실습을 docs 폴더 밖에서 했을 때예요.",
          cols=(("증상", 640), ("원인", 500), ("해결", 588)), fs=28, rowh=130)
d.recap([("안 쓰는 자원을 찾을 때", "inventory.sh", "답을 먼저 만들고 에이전트의 답과 맞춰요", ME), ("에이전트에게 맡길 때", "조회, 제안", "읽기 전용 키면 돼요", OK), ("지울 때", "사람이 직접", "지우고 다시 조회해요", ERR),
         ("새 내용이 필요할 때", "mcp.json", "서비스 이름과 검색어를 적어 줘요", AWS), ("진짜 계정에 붙일 때", "따로 만든 신분", "기록에서 사람과 갈려요", AGENT)],
        "다음 강의에서는 같은 서비스를 두 클라우드의 단가로 셈하고, 어느 쪽을 고를지 정해요.",
        "오늘 한 일을 언제 쓰는지로 봐요. 답을 먼저 만들고, 조회와 제안까지 맡기고, 지우는 일은 사람이 하고, 문서는 검색어를 정해 찾게 해요. 진짜 계정에 붙일 때는 신분부터 따로 만들어요. 다음 강의가 마지막이에요. 같은 서비스를 AWS와 GCP의 단가로 셈해서 어디서 값이 갈리는지 보고, 상황에 맞는 클라우드를 골라요.")
d.cheatsheet("에이전트에게 클라우드를 맡기는 순서",
             ("맡기는 순서", AGENT, [("1 신분", "읽기 전용 신분을 만들어요"), ("2 답", "스크립트로 답을 먼저 만들어요"), ("3 규칙", "쓸 명령과 읽는 법을 적어요"), ("4 조회", "describe만 열고 물어요"), ("5 확인", "번호를 글자까지 맞춰요"), ("6 실행", "사람이 지우고 다시 조회해요")]),
             ("명령과 옵션", AWS, [("describe-volumes", "디스크 목록. available이 안 붙은 것"), ("describe-addresses", "주소 목록. 서버 번호가 없는 것"), ("--allowedTools", "실행할 수 있는 도구와 명령"), ("--mcp-config", "MCP 서버 주소를 적은 파일"), ("--strict-mcp-config", "그 파일의 서버만 써요"), ("claude mcp add", "MCP 서버를 계속 붙여 둬요")]),
             "왼쪽은 오늘 한 순서, 오른쪽은 오늘 쓴 명령과 옵션이에요. 조회까지는 에이전트가, 번호를 맞추고 지우는 일은 사람이 해요.", kw=(200, 330))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "layers"), ("Search", ME, "답을 먼저 만들기", "seed", "inventory"), ("Tool", AGENT, "에이전트에게 찾게 하기", "ask", "match"),
         ("Lock", RED, "지우기는 사람이", "deny", "human"), ("Link", AWS, "문서를 찾아오게", "mcp", "words"), ("Key", NET, "진짜 계정에서는", "official", "runlogscr")]
WANT = ["cover", "toc", "hook", "stages", "layers", "seed", "inventory", "ask", "calls", "match", "deny", "wide", "human", "mcp", "docs_run", "source", "words", "official", "ready", "logscr", "whoscr", "toolscr", "runlogscr", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서 맡기는 정도와 막는 곳을 각각 셋으로 나눠요. 2파트에서 흉내 AWS를 채우고 답을 먼저 만들고, 3파트에서 에이전트의 답과 맞춰 봐요. 4파트에서는 에이전트의 키로 지워 보고, 막히는 것을 본 다음 사람이 지워요. 5파트는 AWS의 문서 검색을 붙이는 방법, 6파트는 진짜 계정에 붙이기 전에 준비할 것이에요.")
