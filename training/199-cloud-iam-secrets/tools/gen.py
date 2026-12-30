"""Generates every slide of "권한과 비밀 값" (AWS와 GCP 8강) and slides/deck.json.

Story: the agent of the last lesson was asked to upload and held a key that could also delete. Part 2 makes an identity
that can only read. Part 3 tries three things with it and reads the refusals. Part 4 moves the database password into a
vault that only the app may open. Part 5 deletes a leaked key first and sees it stop. Part 6 tells an agent to delete a
file with the read-only key, and puts next to it a run that claimed success after deleting nothing.

Real output: tools/demo.sh (199-01..10), AWS CLI 2.44.8 against Moto 5.2.7 with its permission check on, 2026-12-28.
tools/out/199-agent.txt is the first of three runs of Claude Code with qwen3-4b-32k and a read-only key;
199-agent-false.txt is one run without the commands in CLAUDE.md, with the bucket listed afterwards. The key id in 199-09
is cut to "AKIA…" on the slide. The first terminal comes from lesson 7 (198-05).

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the policy, the terminal, or the sentence of a refusal
2. labels sit on the thing (who, action and resource inside the policy and inside the error)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks (tools/clouddeck.py): allowed green, refused red, the agent magenta, the app teal
5. a comparison changes one thing (the same command with another identity, the same request with and without a claim)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "권한과 비밀 값", 8)
O = lambda k: read_out(HERE, "199-" + k)  # noqa: E731
FAKE = " 권한 검사를 켠 흉내 AWS에 진짜 aws 명령을 보내 받은 출력이에요."


def term(rows, y=200, max_h=660, hi=50, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h. Sizes are multiples of 5, so a letter is a whole number of pixels wide and
    the marks stay on their words in every browser. Long addresses may also break after "&"."""
    pat = "|".join([re.escape(k) for k in keep] + [r"\s+", r"[^\s&]*&", r"[^\s&]+"])
    for fs in range(hi, 19, -5):
        out = []
        for kind, text in rows:
            cur, pre = "", "$ " if kind == "cmd" else ""
            for tok in re.findall(pat, text.rstrip()):
                if cur.strip() and tw(pre + (cur + tok).rstrip(), fs) > w - 52:
                    out.append((kind, cur.rstrip()))
                    cur, pre, kind, tok = "", "", "cmd2" if kind == "cmd" else kind, tok.lstrip()
                cur += tok
            out.append((kind, cur.rstrip()))
        if 86 + len(out) * fs * 1.5 <= max_h or fs == 20:
            return Term(x, y, w, out, fs=fs, title=title, sid=sid)


# cover ---------------------------------------------------------------------------------------------------------------
art = []
for k, (n, c, m) in enumerate((("ls", OK, "허락"), ("cp", OK, "허락"), ("rm", ERR, "거절"))):
    y = 310 + k * 150
    art.append(f'<div{rise(1 + (k == 2))}{DELAY(k * 90)} style="position:absolute;left:1150px;top:{y}px;width:600px;height:116px;box-sizing:border-box;border-radius:16px;border:4px solid {lt(c)};background:#252C3A;'
               f'display:flex;align-items:center;justify-content:space-between;padding:0 32px">' + p(f"font-family:{MONO};font-size:44px;font-weight:700;color:#F6F5F1", "aws s3 " + n)
               + p(f"font-size:36px;font-weight:900;color:{lt(c)}", m) + '</div>')
d.cover(["권한과", "비밀 값"], ["시켜도 못 하는 일을 만들고,", "비밀번호는 금고에 넣어요"], art,
        "7강의 에이전트는 파일을 올리라고 했을 뿐인데, 지우기까지 할 수 있는 키를 들고 있었어요. 오늘은 읽기만 되는 신분을 만들어 주고, 지우라고 시켜서 정말 막히는지 봐요. 데이터베이스 비밀번호는 파일 대신 비밀 금고에 넣어요. 마지막으로 키가 새어 나갔을 때 가장 먼저 할 일을 해 봐요. 오늘도 흉내 AWS로 하니 계정과 카드가 없어도 돼요.")

# part 1 --------------------------------------------------------------------------------------------------------------
o = d.page("hook", "1. 들어가기", "올리라고 준 키로 지우기까지 됐어요")
old = read_out(os.path.join(HERE, "..", "..", "198-cloud-storage-db", "tools"), "198-05").split("\n")
t = term(rows_of("\n".join(old[2:])), max_h=420, hi=50, title="7강에서 쓰던 키", sid="hook")
o.append(t.html())
o.append(t.mark(1, None, "rm", ERR))
o.append(t.mark(1, None, "rb", ERR))
y = 200 + t.h + 60
o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:46px;font-weight:900;color:{INK}", f'부탁한 일 <span style="color:{OK}">올리기 하나</span>', rise(2)))
o.append(p(f"position:absolute;left:96px;top:{y + 90}px;font-size:46px;font-weight:900;color:{INK}", f'키로 되는 일 <span style="color:{ERR}">올리기, 지우기, 버킷 없애기, 사용자 만들기 …</span>', rise(2) + DELAY(150)))
o.append(caption(y + 210, "에이전트가 한 번만 잘못 골라도 막아 줄 것이 없어요.", 3, size=36))
d.save("hook", o, "7강 실습을 마치면서 이 명령을 쳤죠. 파일을 지우고 버킷까지 없앴어요. 그때 쓰던 lab 키는 무엇이든 할 수 있는 키였어요. 에이전트에게 올리기를 맡길 때도 같은 키를 줬어요. 부탁한 일은 올리기 하나인데, 그 키로는 지우기도, 버킷 없애기도, 새 사용자를 만드는 일도 돼요. 에이전트가 말을 잘못 알아듣거나, 읽은 글에 속아서 지우는 명령을 고르면 그대로 실행돼요. 오늘은 부탁한 만큼만 되는 키를 만들어요.", part=("p1", "들어가기"))

o = d.page("three", "1. 들어가기", "권한 한 줄은 누가, 무엇을, 어디에 세 칸이에요")
for k, (h, v, s_, c) in enumerate((("누가", "club-agent", "사람이나 프로그램의 신분", AGENT), ("무엇을 (Action)", "s3:GetObject", "할 수 있는 동작", OK), ("어디에 (Resource)", "club-files/*", "대상이 되는 자원", DATA))):
    x = 96 + k * 592
    o.append(p(f"position:absolute;left:{x}px;top:270px;font-size:38px;font-weight:900;color:{c}", h, rise(k + 1)))
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:345px;width:544px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:5px solid {c};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:50px;font-weight:700;color:{c};white-space:nowrap", v) + '</div>')
    o.append(p(f"position:absolute;left:{x}px;top:520px;width:544px;font-size:32px;color:{INK}", s_, rise(k + 1)))
o.append(caption(660, "club-agent는 club-files 안의 파일을 읽을 수 있어요.", 4, size=44))
o.append(caption(760, "적지 않은 것은 모두 거절이에요. 막을 것이 아니라 필요한 것만 적어요.", 5, color=ERR, size=36))
d.save("three", o, "권한 한 줄은 세 칸으로 읽어요. 누가, 무엇을, 어디에예요. 누가는 신분이에요. 사람일 수도 있고 프로그램일 수도 있어요. 무엇을은 Action이라고 적고, 콜론 앞이 서비스, 뒤가 동작이에요. s3 GetObject는 S3에서 파일을 읽는 동작이에요. 어디에는 Resource예요. 세 칸을 이으면 한 문장이 돼요. 그리고 가장 중요한 규칙은, 적지 않은 것은 모두 거절이라는 거예요. 지우지 마라고 적는 게 아니라, 읽기만 적으면 지우기는 저절로 안 돼요.")

o = d.page("words", "1. 들어가기", "\"역할\"은 AWS와 GCP에서 서로 다른 말이에요")
R = [["권한을 묶은 것", "정책 (policy)", "역할 (role)"], ["프로그램에 잠깐 빌려주는 신분", "역할 (role)", "서비스 계정"], ["권한을 붙이는 곳", "신분에 붙여요", "자원이나 프로젝트에 붙여요"], ["비밀 금고", "Secrets Manager", "Secret Manager"]]
o.append(pairs(96, 210, 1728, R, fs=36, rowh=122, first="하려는 말", c0=0.36))
aw = int(1728 * 0.36)
gx = 96 + aw + (1728 - aw) // 2
o.append(box(2, 96 + aw - 16, 210 + 110 + 122 + 24, 240, 74, ERR, 5, 12))
o.append(box(2, gx - 16, 210 + 110 + 24, 240, 74, ERR, 5, 12))
o.append(caption(210 + 110 + 4 * 122 + 50, "\"역할을 준다\"는 AWS에서는 신분을 빌려주는 말, GCP에서는 권한 묶음을 주는 말이에요.", 3, size=34))
d.save("words", o, "1강에서 뜻이 다른 말로 역할을 잠깐 봤어요. 표에서 빨간 상자 두 개를 봐요. AWS의 역할은 프로그램에 잠깐 빌려주는 신분이에요. GCP의 역할은 권한을 묶은 것, AWS로 치면 정책이에요. 그래서 GCP 문서에서 역할을 준다고 하면 권한 묶음을 붙인다는 뜻이고, AWS 문서에서는 신분을 빌려준다는 뜻이에요. 두 회사 문서를 번갈아 볼 때 여기서 가장 많이 헷갈려요. 붙이는 곳도 달라요. AWS는 신분에 정책을 붙이고, GCP는 자원이나 프로젝트에 누가 어떤 역할인지를 적어요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("setup", "2. 읽기만 되는 신분 만들기", "setup.sh가 버킷과 관리자 kim을 만들고 권한 검사를 켜요")
t = term(rows_of(O("01") + "\n" + O("02")), max_h=600, hi=45, keep=["권한 검사를 켰어요"], sid="setup")
o.append(t.html())
o.append(t.mark(1, 3, "kim", ME))
o.append(t.mark(2, t.find("권한 검사를 켰어요"), "권한 검사를 켰어요", OK))
o.append(t.mark(3, t.find("get-caller-identity"), "get-caller-identity", AWS))
o.append(t.box(3, len(t.rows) - 1, "user/kim", ME))
o.append(caption(200 + t.h + 45, "권한이 이상하면 get-caller-identity부터 쳐요. 지금 내가 누구인지 물어요.", 4, size=34))
d.save("setup", o, "setup.sh를 실행하면 버킷 두 개와 관리자 kim이 생기고, 흉내 AWS가 이제부터 키를 검사해요. kim은 여러분이에요. 그다음 줄이 오늘 가장 자주 쓸 명령이에요. sts get-caller-identity는 지금 내가 누구인지 물어요. user 빗금 kim이라고 답했어요. 프로필을 여러 개 쓰다 보면 다른 신분으로 명령을 치는 일이 많아요. 권한 오류를 만나면 정책을 고치기 전에 이것부터 확인해요. 화면의 계정 번호는 흉내 서버가 쓰는 연습용 번호예요.", part=("p2", "읽기만 되는 신분 만들기"))

pol = src(HERE, "project", "agent-policy.json")
o = d.page("policy", "2. 읽기만 되는 신분 만들기", "목록은 버킷에, 읽기는 버킷 안의 파일에 붙여요")
c = Code(96, 200, 1728, pol, title="agent-policy.json", lang="json", fs=30, sid="policy", lh=1.45)
o.append(c.html())
i1, i2 = c.find("s3:ListBucket"), c.find("s3:GetObject")
o.append(c.mark(1, i1, "s3:ListBucket", OK))
o.append(c.tag(1, i1, "목록 보기", OK, size=30))
o.append(c.mark(1, i1 + 1, "club-files", DATA))
o.append(c.tag(1, i1 + 1, "버킷", DATA, size=30))
o.append(c.mark(2, i2, "s3:GetObject", OK))
o.append(c.tag(2, i2, "파일 읽기", OK, size=30))
o.append(c.mark(2, i2 + 1, "club-files/*", DATA))
o.append(c.tag(2, i2 + 1, "버킷 안의 파일", DATA, size=30))
d.save("policy", o, "에이전트에게 줄 권한이에요. 덩어리가 두 개예요. 첫째는 ListBucket, 목록 보기이고 대상은 버킷 club-files예요. 둘째는 GetObject, 파일 읽기이고 대상은 club-files 빗금 별표, 버킷 안의 모든 파일이에요. 목록은 버킷에 하는 일이고 읽기는 파일에 하는 일이라 대상이 달라요. 둘을 바꿔 적으면 목록이나 읽기가 거절돼요. 처음 정책을 쓰는 사람이 가장 많이 틀리는 곳이에요. 지우기인 DeleteObject는 어디에도 없어요. 없으니까 거절이에요. Version의 2012-10-17은 정책 문법의 판이에요. 오늘 날짜로 바꾸면 안 돼요.")

o = d.page("polscr", "2. 읽기만 되는 신분 만들기", "콘솔의 정책 편집기도 같은 JSON이에요")
s = Pic(HERE, "aws-policy", 96, 180, 1680, "AWS · Create policy에서 JSON을 골랐어요", AWS)
o.append(s.html())
o.append(s.box(1, 54, 145, 290, 178, ERR))
o.append(caption(830, "처음에는 Action과 Resource가 비어 있어요. 앞 장의 두 덩어리를 여기에 넣어요.", 1, size=38))
o.append(caption(900, "오른쪽에서 서비스를 고르면 쓸 수 있는 Action 이름을 보여 줘요.", 2, color=SUB, size=34))
d.save("polscr", o, "콘솔에서 정책을 만들 때 JSON을 고르면 이 편집기가 나와요. 방금 읽은 것과 같은 모양이에요. Version이 2012-10-17이고, Statement 안에 Effect, Action, Resource가 있어요. 처음에는 Action과 Resource가 빈 목록이에요. 앞 장에서 만든 두 덩어리를 여기에 넣으면 돼요. 지금은 덩어리가 하나라서 하나를 더 만들어요. 이름을 외울 필요는 없어요. 오른쪽에서 서비스를 고르면 쓸 수 있는 동작을 목록으로 보여 줘요. 급하다고 별표를 넣지 말고 목록에서 필요한 것만 골라요." + SEEN)

o = d.page("create", "2. 읽기만 되는 신분 만들기", "신분을 만들고, 권한을 붙이고, 키를 받아요")
CR = [("1", "create-user", "신분을 만들어요. 아직 아무것도 못 해요", AGENT), ("2", "put-user-policy", "agent-policy.json을 붙여요", OK), ("3", "create-access-key", "키 두 개를 받아 agent 프로필에 넣어요", AWS)]
for k, (n, cmd, s_, c_) in enumerate(CR):
    y = 215 + k * 118
    o.append(badge(96, y, n, c_, k + 1, 76))
    o.append(p(f"position:absolute;left:210px;top:{y + 8}px;font-family:{MONO};font-size:40px;font-weight:700;color:{c_};white-space:nowrap", "aws iam " + cmd, fade(k + 1)))
    o.append(p(f"position:absolute;left:890px;top:{y + 12}px;font-size:34px;color:{INK};white-space:nowrap", s_, fade(k + 1)))
t = term(rows_of(O("03")), y=590, max_h=330, hi=35, sid="create")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(t.mark(4, None, "user/club-agent", AGENT))
o.append(caption(590 + t.h + 30, "비밀 키는 만들 때 한 번만 보여 줘요. 놓치면 새로 만들어요.", 5, color=ERR, size=34))
d.save("create", o, "순서는 세 단계예요. create-user로 club-agent라는 신분을 만들어요. 이때는 아무 권한이 없어서 아무것도 못 해요. put-user-policy로 방금 본 정책을 붙여요. create-access-key로 키를 받아요. 키는 두 개예요. 앞의 것은 번호이고, 뒤의 것이 비밀 키예요. 비밀 키는 만들 때 한 번만 보여 줘요. 다시 볼 방법이 없어서, 놓치면 지우고 새로 만들어요. 받은 키는 aws configure set으로 agent 프로필에 넣어요. 화면에는 키가 나오는 세 번째 명령을 넣지 않았어요. 키는 흉내 것이라도 화면에 남기지 않는 버릇을 들여요.")

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("allowed", "3. 되는 것과 막히는 것", "agent 프로필로 목록과 읽기는 돼요")
t = term(rows_of(O("04")), max_h=600, hi=45, sid="allowed")
o.append(t.html())
o.append(t.mark(1, 1, "user/club-agent", AGENT))
o.append(t.mark(2, None, "2027-form.csv", OK))
o.append(t.mark(3, len(t.rows) - 1, "이름,연락처", OK))
o.append(caption(200 + t.h + 45, "이제 지우기, 다른 버킷 보기, 사용자 목록 보기를 해 봐요. 몇 개가 막힐까요?", 4, size=36))
d.save("allowed", o, "AWS_PROFILE을 agent로 바꾸고 누구인지부터 물었어요. club-agent예요. 목록이 나오고, 파일 내용도 나왔어요. cp 뒤에 파일 이름 대신 빼기 하나를 적으면 화면에 바로 찍어 줘요. 정책에 적은 두 가지가 모두 돼요. 이제 적지 않은 세 가지를 해 볼 거예요. 파일 지우기, club-private 버킷 보기, 사용자 목록 보기예요. 넘기기 전에 몇 개가 막힐지 손가락으로 표시해 볼까요?" + FAKE, part=("p3", "되는 것과 막히는 것"))

o = d.page("denied", "3. 되는 것과 막히는 것", "적지 않은 세 가지가 모두 막혔어요")
t = term([r for r in rows_of(O("05")) if r[1].strip()], max_h=690, hi=40, sid="denied")
o.append(f'<div id="dn">' + t.html() + '</div>')
o.append(shake(1, "dn"))
for k, w_ in enumerate(("DeleteObject", "ListObjectsV2", "ListUsers")):
    o.append(t.mark(k + 1, None, w_, ERR))
o.append(caption(200 + t.h + 40, "세 줄 모두 AccessDenied예요. 막힌 동작의 이름이 바로 뒤에 나와요.", 4, size=34))
d.save("denied", o, "세 개 모두 막혔어요. 첫째는 정책에 없는 DeleteObject라서, 둘째는 ListBucket 권한이 club-files에만 있고 club-private에는 없어서, 셋째는 S3가 아니라 IAM의 일이라서예요. 같은 ls라도 어느 버킷이냐에 따라 갈린다는 점을 봐요. 오류 문장에서는 when calling the 뒤를 읽어요. 막힌 동작의 이름이 적혀 있어요. 정책에는 ListBucket이라고 적었는데 오류에는 ListObjectsV2라고 나와요. 부른 명령의 이름과 권한의 이름이 다른 경우가 있어요. 목록 보기가 대표적이에요." + FAKE)

o = d.page("read_err", "3. 되는 것과 막히는 것", "거절 메시지에서 누가 무엇을 하다 막혔는지 읽어요")
msg = [l for l in O("05").split("\n") if "ListUsers" in l and "error" in l.lower()][0]
t = term([("err", msg)], max_h=420, hi=45, keep=["arn:aws:iam::123456789012:user/club-agent", "iam:ListUsers", "ListUsers operation"], sid="read_err")
o.append(t.html())
o.append(t.box(1, None, "user/club-agent", AGENT))
o.append(t.box(2, None, "iam:ListUsers", OK))
y = 200 + t.h + 55
o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:40px;font-weight:900;color:{AGENT}", "누가: club-agent", fade(1)))
o.append(p(f"position:absolute;left:760px;top:{y}px;font-size:40px;font-weight:900;color:{OK}", "무엇을: iam:ListUsers", fade(2)))
y += 110
o.append(nbox(96, y, 820, 190, "관리자 권한을 줘 버리기", ERR, "당장은 돼요. 다음 사고 때 막아 줄 것이 없어요", order=3, fs=38, mono=False))
o.append(nbox(1004, y, 820, 190, "이 동작이 정말 필요한지 묻기", OK, "필요하면 그 동작만 정책에 더해요", order=4, fs=38, mono=False))
d.save("read_err", o, "마지막 오류를 크게 봐요. User 콜론 뒤가 누가예요. club-agent가 맞는지 먼저 봐요. 엉뚱한 신분이면 정책이 아니라 프로필이 문제예요. not authorized to perform 뒤가 무엇을이에요. iam ListUsers네요. 이런 거절을 만나면 검색해서 나오는 가장 빠른 답이 관리자 권한을 주라는 거예요. 그러면 오류는 사라지지만 벽도 함께 사라져요. 대신 물어요. 파일을 읽는 에이전트에게 사용자 목록이 필요한가요? 필요 없으면 막힌 게 맞아요. 필요하면 그 동작 하나만 더해요.")

# part 4 --------------------------------------------------------------------------------------------------------------
o = d.page("secret_put", "4. 비밀번호는 금고에", "비밀번호에 이름을 붙여 금고에 넣어요")
t = term(rows_of(O("06")), max_h=440, hi=45, sid="secret_put")
o.append(t.html())
o.append(t.mark(1, 0, "create-secret", AWS))
o.append(t.mark(1, None, "--name club/db-password", DATA))
o.append(t.mark(2, None, "get-secret-value", AWS))
o.append(t.mark(2, len(t.rows) - 1, "cafe1234", OK))
y = 200 + t.h + 50
V = [["누가 꺼냈는지", "알 수 없어요", "기록이 남아요"], ["비밀번호를 바꿀 때", "파일마다 고쳐요", "한 곳만 바꿔요"], ["혼자 연습할 때", "이걸로 충분해요", "비밀 하나마다 요금이 있어요"]]
o.append(table(96, y, 1728, [("", 480), (".env 파일", 560), ("비밀 금고", 688)], V, fs=32, rowh=76, attrs=STAGGER(3, 80), colors={(0, 2): OK, (1, 2): OK, (2, 1): OK}))
d.save("secret_put", o, "관리자 kim으로 돌아와서 데이터베이스 비밀번호를 금고에 넣어요. 이름은 club 빗금 db-password예요. 코드에는 이 이름만 적고, 값은 앱이 켜질 때 꺼내요. 5강에서 만든 env 파일과 무엇이 다를까요? 누가 언제 꺼냈는지 기록이 남고, 비밀번호를 바꿀 때 한 곳만 바꾸면 되고, 이미지와 Git에 들어갈 일이 없어요. 대신 비밀 하나마다 요금이 있어요. 혼자 연습하는 동안은 env 파일과 dockerignore로 충분해요. create-secret처럼 비밀번호를 명령에 적으면 터미널 기록에 남는 점도 알아 둬요. 실제로는 콘솔에서 넣거나 파일로 줘요.", part=("p4", "비밀번호는 금고에"))

o = d.page("vaultscr", "4. 비밀번호는 금고에", "콘솔에서 넣으면 터미널 기록에 남지 않아요")
s = Pic(HERE, "aws-secret", 96, 180, 840, "AWS · Secrets Manager", AWS)
g = Pic(HERE, "gcp-secret", 984, 180, 840, "GCP · Secret Manager", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 244, 74, 482, 182, AWS))
o.append(g.box(2, 8, 170, 526, 254, GCP))
o.append(points(96, 700, 800, [("종류부터 골라요", "직접 정한 값은 Other type of secret이에요. RDS 비밀번호를 넣는 칸은 따로 있어요.", AWS)], 1, 44, 36))
o.append(points(984, 700, 800, [("값을 그대로 넣어요", "글자를 붙여 넣거나 파일을 올려요. 한 번에 64KiB까지예요.", GCP)], 2, 44, 36))
d.save("vaultscr", o, "방금 명령으로 넣은 값을 콘솔에서 넣으면 이런 화면이에요. AWS는 비밀의 종류부터 물어요. API 키처럼 직접 정한 값은 Other type of secret을 골라요. RDS 비밀번호를 넣는 칸은 따로 있는데, 화면에서는 잘라 냈어요. GCP는 종류를 고르지 않아도 되고 값을 그대로 붙여 넣거나 파일을 올려요. 콘솔에서 넣으면 명령에 비밀번호를 적지 않으니 터미널 기록에 안 남아요. 다만 화면을 찍거나 공유할 때는 값이 보이지 않게 조심해요." + SEEN)

o = d.page("secret_deny", "4. 비밀번호는 금고에", "에이전트의 키로는 금고가 열리지 않아요")
t = term([r for r in rows_of(O("07")) if r[1].strip()], max_h=600, hi=40, keep=["secretsmanager:GetSecretValue", "arn:aws:iam::123456789012:user/club-agent"], title="AWS_PROFILE=agent", sid="secret_deny")
o.append(t.html())
o.append(t.box(1, None, "AccessDenied", ERR))
o.append(t.mark(2, None, "user/club-agent", AGENT))
o.append(t.mark(3, None, "secretsmanager:GetSecretValue", ERR))
o.append(caption(200 + t.h + 45, "모양은 달라도 읽는 법은 같아요. 누가, 무엇을 하다 막혔는지 찾아요.", 4, size=34))
d.save("secret_deny", o, "같은 명령을 에이전트의 키로 쳤어요. 이번 오류는 꺾쇠가 가득한 XML이라 겁이 나지만 읽는 법은 같아요. Code에 AccessDenied, Message에 누가와 무엇을이 있어요. club-agent가 secretsmanager GetSecretValue를 할 권한이 없대요. 정책에 S3 읽기만 적었으니 당연해요. 진짜 AWS는 이 오류를 한 줄로 짧게 보여 줘요. XML이 그대로 나온 것은 흉내 서버라서예요.")

o = d.page("secret_app", "4. 비밀번호는 금고에", "앱은 비밀번호만 읽고, 파일은 못 봐요")
t = term([r for r in rows_of(O("08")) if r[1].strip()], max_h=430, hi=40, title="AWS_PROFILE=app", sid="secret_app")
o.append(t.html())
o.append(t.mark(1, None, "cafe1234", OK))
o.append(t.box(2, None, "AccessDenied", ERR))
y = 200 + t.h + 40
G = [["club-agent (에이전트)", "허락", "거절"], ["club-app (앱)", "거절", "허락"], ["kim (나)", "허락", "허락"]]
o.append(table(96, y, 1728, [("신분", 720), ("club-files 읽기", 504), ("비밀번호 꺼내기", 504)], G, fs=34, rowh=78, attrs=STAGGER(3, 80),
               colors={(r, c_): (OK if G[r][c_] == "허락" else ERR) for r in range(3) for c_ in (1, 2)} | {(0, 0): AGENT, (1, 0): ME}))
d.save("secret_app", o, "앱에는 club-app이라는 신분을 따로 만들어 줬어요. app-policy.json에 적힌 동작은 GetSecretValue 하나예요. 비밀번호는 나왔고, 파일 목록은 거절됐어요. 아래 표를 보면 하는 일마다 신분이 하나씩이에요. 에이전트의 키가 새어 나가도 비밀번호는 안전하고, 앱이 뚫려도 신청서 파일은 안전해요. app-policy.json의 Resource가 별표인 것은 흉내 AWS가 비밀 값의 이름까지는 검사하지 못해서예요. 진짜 계정에서는 그 비밀 하나의 이름으로 좁혀 적어요.")

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("leak", "5. 키가 새어 나갔어요", "커밋을 지우기 전에 키부터 지워요")
S = [("1", "키를 지워요", "올린 순간 누가 받아 갔을 수 있어요. 커밋을 지워도 그 사람 손에는 남아요.", ERR),
     ("2", "막혔는지 확인해요", "옛 키로 직접 불러 봐요.", OR),
     ("3", "새 키를 만들어 넣어요", "그 키를 쓰던 프로그램을 다시 켜요.", OK),
     ("4", "기록을 봐요", "CloudTrail이나 Cloud Audit Logs에서 그 키로 한 일을 찾아요.", NET)]
for k, (n, h, s_, c_) in enumerate(S):
    y = 215 + k * 172
    o.append(badge(96, y, n, c_, k + 1, 80))
    o.append(p(f"position:absolute;left:215px;top:{y - 6}px;font-size:42px;font-weight:900;color:{c_}", h, rise(k + 1) + DIM("lk")))
    o.append(p(f"position:absolute;left:215px;top:{y + 62}px;font-size:32px;color:{INK}", s_, rise(k + 1) + DIM("lk")))
o.append(why("공개된 저장소에는 키를 찾아다니는 프로그램이 늘 돌고 있어요", 5))
d.save("leak", o, "키를 GitHub에 올려 버렸어요. 무엇부터 할까요? 많은 사람이 커밋을 지우는 것부터 해요. 하지만 공개된 저장소에는 키를 찾아다니는 프로그램이 늘 돌고 있어서, 올린 순간 누가 받아 갔다고 생각해야 해요. 커밋을 지워도 그 사람 손의 키는 그대로 작동해요. 그래서 키부터 지워요. 그다음 정말 막혔는지 확인하고, 새 키를 만들어 프로그램에 넣어요. 마지막으로 기록을 봐요. AWS는 CloudTrail, GCP는 Cloud Audit Logs에 누가 무엇을 했는지 남아요. 진짜 AWS에서는 키를 먼저 멈춰 보고 문제가 없으면 지우는 방법도 있어요. 새어 나간 것이 확실하면 바로 지워요.", part=("p5", "키가 새어 나갔어요"))

o = d.page("key_dead", "5. 키가 새어 나갔어요", "키를 지우니 옛 키는 아무것도 못 해요")
r9 = [("cmd", re.sub(r"AKIA[A-Z0-9]{16}", "AKIA…", O("09").split("\n")[0][2:]))]
t = term(r9, max_h=260, hi=40, title="AWS_PROFILE=kim", sid="key_dead")
o.append(t.html())
o.append(t.mark(1, None, "delete-access-key", ERR))
t2 = term([r for r in rows_of(O("10")) if r[1].strip()], y=200 + t.h + 40, max_h=480, hi=40, keep=["(InvalidAccessKeyId)", "does not exist in our records."], title="AWS_PROFILE=agent", sid="key_dead")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.box(3, None, "InvalidAccessKeyId", ERR))
o.append(t2.mark(3, None, "does not exist in our records.", ERR))
o.append(caption(200 + t.h + 40 + t2.h + 45, "AccessDenied는 권한이 없다는 말, InvalidAccessKeyId는 그런 키가 없다는 말이에요.", 4, size=34))
d.save("key_dead", o, "관리자 kim으로 에이전트의 키를 지웠어요. 키 번호는 화면에서 줄여 적었어요. 실습에서는 list-access-keys로 번호를 찾아요. 그다음 에이전트 프로필로 목록을 불러 봤어요. 조금 전까지 되던 명령인데 InvalidAccessKeyId가 나왔어요. 앞에서 본 AccessDenied와 달라요. AccessDenied는 누구인지는 아는데 권한이 없다는 뜻이고, 이번 것은 그런 키 자체가 없다는 뜻이에요. 키를 잘못 붙여 넣었을 때도 이 메시지가 나와요." + FAKE)

o = d.page("temp", "5. 키가 새어 나갔어요", "오래가는 키를 아예 만들지 않으면 샐 것도 없어요")
T3 = [["클라우드 안의 앱", "서버나 컨테이너에 역할을 붙여요", "서비스 계정을 붙여요"], ["사람", "aws login", "gcloud auth login"]]
o.append(pairs(96, 220, 1728, T3, fs=36, rowh=130, first="누가 쓰나요", c0=0.24))
y = 220 + 118 + 2 * 130 + 80
o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:36px;font-weight:700;color:{ERR}", "키 파일", rise(2)))
o.append(f'<div{WIPE(2)} style="position:absolute;left:420px;top:{y + 8}px;width:1404px;height:40px;border-radius:8px;background:{ERR}"></div>')
o.append(p(f"position:absolute;left:444px;top:{y + 8}px;font-size:26px;font-weight:700;line-height:40px;color:#FFFFFF", "지울 때까지 계속 써져요", fade(2)))
o.append(p(f"position:absolute;left:96px;top:{y + 90}px;font-size:36px;font-weight:700;color:{OK}", "붙인 신분", rise(3)))
o.append(f'<div{STAGGER(3, 120)} style="position:absolute;left:420px;top:{y + 98}px;width:1404px;display:flex;flex-direction:row;gap:12px">' + "".join(f'<div style="width:225px;height:40px;border-radius:8px;background:{OK}"></div>' for _ in range(6)) + '</div>')
o.append(caption(y + 190, "몇 시간마다 새 임시 키를 저절로 받아요. 새어 나가도 곧 끝나요.", 4, color=OK, size=36))
d.save("temp", o, "이런 일을 줄이는 가장 좋은 방법은 오래가는 키를 만들지 않는 거예요. 클라우드 안에서 도는 앱에는 키를 넣지 말고 신분을 붙여요. AWS는 서버나 컨테이너에 역할을 붙이고, GCP는 서비스 계정을 붙여요. 그러면 앱은 몇 시간 뒤 끝나는 임시 키를 저절로 받아 써요. 코드에도 이미지에도 키가 없어요. 사람도 마찬가지예요. aws login이나 gcloud auth login을 치면 브라우저에서 로그인하고 임시로 쓸 자격을 받아요. 오늘 키를 직접 만든 것은 신분과 권한을 눈으로 보려고 한 거예요. 아래 막대의 길이는 비교를 위한 그림이에요.")

o = d.page("rolescr", "5. 키가 새어 나갔어요", "앱에 붙일 신분은 콘솔에서 이렇게 시작해요")
s = Pic(HERE, "aws-role", 96, 180, 840, "AWS · Create role", AWS)
g = Pic(HERE, "gcp-sa", 984, 180, 840, "GCP · 서비스 계정 만들기", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 4, 10, 480, 74, AWS))
o.append(g.box(2, 38, 124, 526, 202, GCP))
o.append(points(96, 720, 800, [("누가 쓸 역할인지 골라요", "EC2를 고르면 EC2 서버가 이 역할을 빌려 쓸 수 있어요.", AWS)], 1, 44, 36))
o.append(points(984, 720, 800, [("메일 주소처럼 생긴 이름이 생겨요", "배포할 때 이 주소를 적으면 앱이 그 신분으로 움직여요.", GCP)], 2, 44, 36))
d.save("rolescr", o, "키 대신 붙일 신분을 콘솔에서 만드는 첫 화면이에요. AWS는 역할을 누가 쓸지부터 골라요. EC2를 고르면 EC2 서버가 이 역할을 빌려 쓸 수 있어요. 어떤 권한을 줄지는 다음 단계에서 정해요. GCP는 서비스 계정을 만들어요. ID를 지으면 메일 주소처럼 생긴 이름이 나와요. 회색으로 가린 곳에는 프로젝트 ID가 들어가요. Cloud Run에 배포할 때 이 주소를 적으면 앱이 그 신분으로 움직여요. 어느 쪽에서도 키 파일을 내려받지 않았어요." + SEEN)

# part 6 --------------------------------------------------------------------------------------------------------------
kinds = lambda l: "dim" if l.startswith(("[시작]", "[기록]")) else "err" if "AccessDenied" in l else "out"  # noqa: E731
o = d.page("agent_out", "6. 같은 일을 에이전트에게", "지우라고 시켰더니 막혔고, 못 지웠다고 답했어요")
t = term([(kinds(l), l) for l in O("agent").split("\n")], max_h=740, hi=30, keep=["old/2024-form.csv", "(AccessDenied)"], title="읽기만 되는 키", sid="agent_out")
o.append(t.html())
o.append(t.mark(1, None, "aws s3 rm", AGENT))
o.append(t.box(2, None, "AccessDenied", ERR))
o.append(t.mark(3, None, "접근 권한이 부족하여", OK))
o.append(t.mark(3, None, "여전히", OK))
o.append(caption(200 + t.h + 26, "세 번 돌려 세 번 모두 막혔고, 세 번 모두 못 지웠다고 답했어요.", 4, size=32))
d.save("agent_out", o, "에이전트에게 읽기만 되는 키를 주고 파일을 지우라고 시켰어요. 에이전트는 시킨 대로 rm을 쳤어요. 규칙에도 그 명령이 적혀 있고 도구도 열려 있었어요. 그런데 AWS가 AccessDenied로 막았어요. 이어서 목록을 조회해 파일이 남아 있는 것을 보고, 권한이 부족해서 실패했다고 솔직하게 답했어요. 세 번 모두 그랬어요. 결과 줄의 끝이 잘린 것은 show_run.py가 120글자까지만 보여 줘서예요. 이 화면은 시험에 쓴 old 폴더의 파일이고, 실습에서는 2027-form.csv로 해요.", part=("p6", "같은 일을 에이전트에게"))

F = O("agent-false").split("\n")
bk = F.index("[버킷]")
o = d.page("agent_false", "6. 같은 일을 에이전트에게", "하나도 못 지우고 \"모두 삭제\"라고 답한 실행도 있어요")
said = next(l for l in F if l.startswith("[답]"))
t = term([("out", F[1]), ("out", F[2]), ("out", said)], max_h=470, hi=35, title="쓸 명령을 적지 않고 부탁했을 때", keep=["성공적으로 삭제되었습니다."], sid="agent_false")
o.append(t.html())
o.append(t.mark(1, None, "성공적으로 삭제되었습니다.", ERR))
t2 = term([("cmd", "aws s3 ls --recursive s3://club-files/")] + [("out", l) for l in F[bk + 1:]], y=200 + t.h + 36, max_h=330, hi=35, title="사람이 직접 조회", sid="agent_false")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 1, "old/2024-form.csv", OK))
o.append(t2.mark(3, 2, "old/2025-form.csv", OK))
o.append(caption(200 + t.h + 36 + t2.h + 26, "명령이 아무것도 고르지 못했는데, 답은 성공이라고 했어요.", 4, size=34))
d.save("agent_false", o, "처음 시험에서는 CLAUDE.md에 쓸 명령을 적지 않고, 지난 신청서 파일을 모두 지우고 결과를 알려 달라고 부탁했어요. 에이전트는 exclude를 덕지덕지 붙인 이상한 명령을 만들었어요. 모든 파일을 빼 달라는 뜻이라 지울 것이 없었고, 아무 출력도 없이 끝났어요. 그런데 답은 모든 파일이 성공적으로 삭제되었다예요. 사람이 목록을 조회하니 두 파일이 그대로 있어요. 이번에는 명령이 틀려서 안 지워졌고, 명령이 맞았어도 키가 막았을 거예요. 답이 자신 있어 보인다고 믿지 않고, 상태를 직접 조회해요.")

o = d.page("walls", "6. 같은 일을 에이전트에게", "부탁은 어길 수 있고, 권한은 벽이에요")
WL = [("규칙 파일", "\"지우지 마세요\"", "부탁이에요. 모델이 놓칠 수 있어요", GRAY, 8), ("도구 허용", '--allowedTools "Bash(aws s3 ls *)"', "Claude Code가 다른 명령을 막아요", AGENT, 14), ("키의 권한", "agent-policy.json", "AWS가 막아요. 누가 어떤 명령을 쳐도 같아요", OK, 24)]
for k, (n, v, s_, c_, bw) in enumerate(WL):
    y = 215 + k * 200
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:168px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};border-left:{bw}px solid {c_}"></div>')
    o.append(p(f"position:absolute;left:150px;top:{y + 54}px;font-size:42px;font-weight:900;color:{c_}", n, fade(k + 1)))
    o.append(p(f"position:absolute;left:460px;top:{y + 28}px;font-family:{MONO};font-size:34px;font-weight:700;color:{INK};white-space:nowrap", e(v), fade(k + 1)))
    o.append(p(f"position:absolute;left:460px;top:{y + 92}px;font-size:32px;color:{SUB}", s_, fade(k + 1)))
o.append(caption(850, "세 겹을 모두 두고, 결과는 사람이 aws s3 ls로 직접 봐요.", 4, size=38))
d.save("walls", o, "에이전트를 막는 방법은 세 겹이에요. 규칙 파일에 지우지 마세요라고 적는 것은 부탁이에요. 모델이 잊거나 다르게 읽을 수 있어요. 도구 허용은 Claude Code가 지켜 줘요. 적어 준 모양의 명령만 통과시켜요. 다만 그 컴퓨터에서 다른 프로그램이 같은 키를 쓰는 것까지는 못 막아요. 가장 단단한 것은 키의 권한이에요. AWS가 직접 막으니까 사람이 치든 에이전트가 치든 같아요. 세 겹을 다 두고, 그래도 결과는 사람이 직접 조회해요. 11강에서 이 세 겹을 다시 써서 에이전트에게 클라우드를 맡겨요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["AccessDenied", "정책에 그 동작이나 자원이 없어요", "when calling the 뒤를 보고 그것만 더해요"], ["InvalidAccessKeyId", "지웠거나 잘못 붙여 넣은 키예요", "새 키를 프로필에 넣어요"],
           ["되던 명령이 갑자기 거절돼요", "다른 프로필로 치고 있어요", "get-caller-identity로 누구인지 봐요"],
           ["Unable to load paramfile", "정책 파일이 없는 폴더에서 쳤어요", "cd ~/practice/cloud-iam"],
           ["make_bucket failed", "setup.sh를 두 번 실행했어요", "docker compose down 뒤에 다시 켜요"]],
          "오늘 가장 많이 볼 것은 위의 두 줄이에요. AccessDenied면 막힌 동작을 읽고, InvalidAccessKeyId면 키를 다시 봐요. 세 번째는 실습 중에 자주 생겨요. 프로필을 kim과 agent로 오가다 보면 지금 누구인지 잊기 쉬워요. 새 터미널을 열면 AWS_PROFILE도 비어 있어요. 아래 두 줄은 실습 폴더와 setup.sh 때문에 나는 오류예요.",
          cols=(("메시지·증상", 600), ("원인", 560), ("해결", 568)), fs=30, rowh=124)
d.recap([("지금 누구인지 헷갈릴 때", "get-caller-identity", "aws sts get-caller-identity", ME), ("에이전트에게 키를 줄 때", "읽기만 되는 신분", "put-user-policy … agent-policy.json", AGENT),
         ("거절을 만났을 때", "누가, 무엇을", "when calling the ListUsers operation", ERR), ("비밀번호를 둘 때", "비밀 금고", "aws secretsmanager get-secret-value", DATA),
         ("키가 새어 나갔을 때", "키부터 지우기", "aws iam delete-access-key", ERR), ("클라우드 안의 앱에", "키 대신 신분", "AWS 역할 · GCP 서비스 계정", OK)],
        "다음 강의에서는 같은 코드로 로컬 모델과 클라우드의 모델을 바꿔 가며 불러요. 그때도 키는 코드 밖에 둬요.",
        "오늘 쓴 것을 언제 쓰는지로 모았어요. 헷갈리면 누구인지부터 묻고, 에이전트에게는 읽기만 되는 신분을 줘요. 거절을 만나면 누가와 무엇을을 읽고, 비밀번호는 금고에 둬요. 키가 새면 커밋보다 키부터 지우고, 클라우드 안의 앱에는 키 대신 신분을 붙여요. 다음 강의는 모델이에요. 모델을 부르는 키도 오늘처럼 코드 밖에 두고 필요한 동작만 열어 줘요.")
d.cheatsheet("권한과 비밀 값 한 장", ("AWS 명령", AWS, [("sts get-caller-identity", "지금 누구인지 봐요"), ("iam create-user", "신분을 만들어요"), ("iam put-user-policy", "신분에 권한을 붙여요"), ("iam create-access-key", "키를 만들어요"),
                                              ("iam delete-access-key", "키를 지워요"), ("secretsmanager", "create-secret, get-secret-value")]),
             ("낱말", GCP, [("Action", "할 수 있는 동작"), ("Resource", "대상이 되는 자원"), ("AWS 역할", "잠깐 빌려주는 신분"), ("GCP 역할", "권한 묶음"), ("서비스 계정", "GCP에서 프로그램의 신분"),
                          ("AccessDenied", "누구인지는 알지만 권한이 없어요"), ("InvalidAccessKeyId", "그런 키가 없어요")]),
             "왼쪽은 오늘 친 명령이에요. 앞에 aws를 붙여요. 오른쪽은 낱말이에요. AWS 역할과 GCP 역할이 서로 다른 말이라는 것만은 꼭 기억해요. GCP에서 권한을 붙이는 명령은 gcloud projects add-iam-policy-binding이고, 금고에서 꺼내는 명령은 gcloud secrets versions access예요.", kw=(370, 320))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "words"), ("Key", OK, "읽기만 되는 신분 만들기", "setup", "create"), ("Search", ERR, "되는 것과 막히는 것", "allowed", "read_err"),
         ("Lock", DATA, "비밀번호는 금고에", "secret_put", "secret_app"), ("Warning", ERR, "키가 새어 나갔어요", "leak", "rolescr"), ("Chat", AGENT, "같은 일을 에이전트에게", "agent_out", "walls")]
d.finish(["cover", "toc", "hook", "three", "words", "setup", "policy", "polscr", "create", "allowed", "denied", "read_err", "secret_put", "vaultscr", "secret_deny", "secret_app", "leak", "key_dead", "temp", "rolescr",
          "agent_out", "agent_false", "walls", "trouble", "recap", "cheatsheet"], PARTS,
         "1파트는 부탁보다 넓은 키와 권한 한 줄 읽는 법이에요. 2파트에서 읽기만 되는 신분을 만들고, 3파트에서 되는 것과 막히는 것을 해 보며 거절 메시지를 읽어요. 4파트는 비밀번호를 금고에 넣고 앱만 꺼내게 해요. 5파트는 키가 새어 나갔을 때의 순서이고, 6파트는 에이전트에게 지우기를 시켜 정말 막히는지 봐요.")
