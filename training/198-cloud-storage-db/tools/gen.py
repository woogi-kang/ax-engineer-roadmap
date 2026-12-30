"""Generates every slide of "파일과 데이터베이스 맡기기" (AWS와 GCP 7강) and slides/deck.json.

Story: a container that is removed takes the poster and the orders inside it along. Part 2 puts the poster into S3, sees
a 403 without a key, and hands out an address that lives ten minutes. Part 3 does the same with Cloud Storage and pairs
the commands. Part 4 moves the cafe database with pg_dump, changes only the host in DSN, and turns the old database off
to prove the move. Part 5 sorts what a managed database does for you from what stays your job. Part 6 gives the upload to
an agent and checks two things by hand.

Real output: tools/demo.sh (198-01..08) and tools/demo_db.sh (198-10..13), AWS CLI 2.44.8 and Google Cloud SDK 594.0.0
against Moto 5.2.7 and fake-gcs-server, PostgreSQL 18, 2026-12-28. tools/out/198-agent.txt is the third of three runs of
Claude Code with qwen3-4b-32k (file photo.txt); the access key id in its address is cut to "…".

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the table, or the drawing of the two databases
2. labels sit on the thing (the expiry inside the address, the host inside DSN)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks (tools/clouddeck.py): AWS orange, GCP blue, my own job teal
5. a comparison changes one thing (the same poster to S3 and Cloud Storage, the same app with another host)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "파일과 데이터베이스 맡기기", 7)
O = lambda k: read_out(HERE, "198-" + k)  # noqa: E731
FAKE = " 진짜 aws 명령을 내 컴퓨터의 흉내 AWS에 보내 받은 출력이에요."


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
art = [f'<div{rise(1)} style="position:absolute;left:1180px;top:270px;width:560px;height:200px;box-sizing:border-box;border-radius:16px;border:3px dashed #6A7180"></div>',
       p(f"position:absolute;left:1210px;top:286px;font-size:28px;color:#8B93A5", "컨테이너", fade(1)),
       p(f"position:absolute;left:1210px;top:350px;font-family:{MONO};font-size:44px;font-weight:700;color:#8B93A5;text-decoration:line-through", "poster.txt", fade(1)),
       f'<div{rise(2)} style="position:absolute;left:1180px;top:560px;width:560px;height:110px;box-sizing:border-box;border-radius:16px;border:4px solid {lt(AWS)};background:#252C3A"></div>',
       p(f"position:absolute;left:1210px;top:588px;font-family:{MONO};font-size:36px;font-weight:700;color:{lt(AWS)}", "s3://club-files", fade(2)),
       f'<div{rise(2)}{DELAY(120)} style="position:absolute;left:1180px;top:700px;width:560px;height:110px;box-sizing:border-box;border-radius:16px;border:4px solid {lt(GCP)};background:#252C3A"></div>',
       p(f"position:absolute;left:1210px;top:728px;font-family:{MONO};font-size:36px;font-weight:700;color:{lt(GCP)}", "gs://club-files", fade(2) + DELAY(120))]
d.cover(["파일과", "데이터베이스", "맡기기"], ["컨테이너를 지워도 남아야 하는 것은", "컨테이너 밖에 둬요"], art,
        "6강에서 컨테이너는 언제든 지워지고 새로 만들어진다는 것을 봤어요. 그 안에 저장한 사진과 주문도 함께 사라져요. 오늘은 남아야 하는 것을 컨테이너 밖에 맡겨요. 파일은 S3와 Cloud Storage에, 표는 관리형 데이터베이스에 둬요. 두 저장소는 내 컴퓨터에 흉내 서버로 켜서 계정도 카드도 필요 없어요.")

# part 1 --------------------------------------------------------------------------------------------------------------
o = d.page("hook", "1. 들어가기", "컨테이너를 새로 만들면 안에 둔 포스터도 사라져요")
o.append(nbox(96, 260, 520, 500, "", GRAY, order=None))
o.append(p(f"position:absolute;left:136px;top:290px;font-size:32px;font-weight:700;color:{GRAY}", "지금 도는 컨테이너"))
o.append(chip(136, 390, "poster.txt", DATA, fs=36, tid="poster"))
o.append(chip(136, 500, "주문 12건", DATA, fs=36, mono=False))
o.append(note(136, 640, 440, "앱이 안에 저장했어요", size=28))
o.append(arrow(650, 470, 770, 470, ERR, 1, 6, 22))
o.append(label(710, 420, "교체", ERR, 1, size=34, mono=False))
o.append(nbox(810, 260, 440, 500, "", GRAY, order=1))
o.append(p(f"position:absolute;left:850px;top:290px;font-size:32px;font-weight:700;color:{GRAY}", "새 컨테이너", fade(1)))
o.append(p(f"position:absolute;left:850px;top:400px;font-size:48px;font-weight:700;color:{ERR}", "비어 있어요", fade(1)))
o.append(nbox(1384, 260, 440, 230, "객체 저장소", OK, "사진, 포스터, 백업", order=2, fs=38, mono=False))
o.append(nbox(1384, 530, 440, 230, "데이터베이스", OK, "주문, 회원", order=2, fs=38, mono=False, attrs=DELAY(120)))
o.append(arrow(1262, 510, 1368, 375, OK, 3, 5, 18))
o.append(arrow(1262, 510, 1368, 645, OK, 3, 5, 18))
o.append(caption(830, "남아야 하는 것은 밖에 두고, 컨테이너는 언제 지워도 괜찮게 만들어요.", 3, size=34))
d.save("hook", o, "6강에서 본 장면이에요. 앱이 포스터와 주문을 컨테이너 안에 저장했어요. 새 이미지로 교체하는 순간 컨테이너가 새로 만들어지고, 안은 비어 있어요. 배포할 때마다 데이터가 사라지는 셈이에요. 그래서 남아야 하는 것은 컨테이너 밖에 맡겨요. 사진과 포스터 같은 파일은 객체 저장소에, 주문과 회원처럼 서로 이어진 표는 데이터베이스에 둬요. 새 컨테이너는 같은 곳을 바라보기만 하면 돼요. 그림의 주문 12건은 설명하려고 지어낸 숫자예요.", part=("p1", "들어가기"))

o = d.page("where", "1. 들어가기", "무엇을 맡기느냐에 따라 자리가 달라요")
W = [["파일 (객체 저장소)", "S3", "Cloud Storage", "사진, 포스터, 백업"], ["PostgreSQL, MySQL", "RDS, Aurora", "Cloud SQL, AlloyDB", "주문, 회원처럼 이어진 표"],
     ["문서 데이터베이스", "DynamoDB", "Firestore", "열쇠 하나로 빨리 찾는 값"], ["서버 디스크", "EBS", "Persistent Disk", "서버 한 대가 쓰는 파일"]]
o.append(table(96, 210, 1728, [("맡길 것", 440), ("AWS", 330), ("GCP", 420), ("알맞은 때", 538)], W, fs=34, rowh=122, attrs=STAGGER(1, 80),
               colors={(r, 1): AWS for r in range(4)} | {(r, 2): GCP for r in range(4)}))
o.append(outline(2, 80, 324, 1760, 236, ME, 5, 14))
o.append(caption(210 + table_h(W, 122) + 50, "오늘은 위의 두 줄을 직접 해 봐요.", 2, color=ME, size=34))
d.save("where", o, "맡길 것을 네 가지로 나눴어요. 파일은 객체 저장소에 둬요. AWS는 S3, GCP는 Cloud Storage예요. 표는 관리형 PostgreSQL이나 MySQL에 둬요. RDS와 Cloud SQL이 짝이에요. 문서 데이터베이스는 Firebase 과목에서 본 Firestore와 AWS의 DynamoDB예요. 서버 디스크는 3강에서 서버와 같이 빌린 그 디스크예요. 서버 한 대에 붙어 있어서 컨테이너 여러 대가 나눠 쓰기에는 맞지 않아요. 오늘은 위의 두 줄, 파일과 PostgreSQL을 해요.")

o = d.page("bucket", "1. 들어가기", "버킷은 파일을 담는 통이고, 폴더는 이름의 일부예요")
fs = 75
parts_ = [("s3://", GRAY), ("club-files", AWS), ("/", GRAY), ("photos/poster.txt", DATA)]
x = 150
pos = []
for s_, c in parts_:
    o.append(p(f"position:absolute;left:{x:.0f}px;top:340px;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{c};white-space:pre", s_))
    pos.append((x, tw(s_, fs)))
    x += tw(s_, fs)
for k, (o_, t1, t2, c) in {1: (1, "버킷", "전 세계에서 하나뿐인 이름", AWS), 3: (2, "객체 이름", "빗금까지 통째로 이름이에요", DATA)}.items():
    bx, bw = pos[k]
    o.append(f'<div{WIPE(o_)} style="position:absolute;left:{bx:.0f}px;top:455px;width:{bw:.0f}px;height:8px;border-radius:4px;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{bx:.0f}px;top:495px;font-size:46px;font-weight:900;color:{c}", t1, fade(o_)))
    o.append(p(f"position:absolute;left:{bx:.0f}px;top:570px;width:760px;font-size:34px;color:{INK}", t2, fade(o_)))
o.append(caption(740, "GCP에서는 앞이 gs://로 바뀌어요. 뒤는 같아요.", 3, size=36))
o.append(note(96, 810, 1700, "club-files 같은 쉬운 이름은 실제로는 누가 이미 쓰고 있어요. 동아리 이름과 날짜를 붙여 겹치지 않게 지어요.", size=30, attrs=rise(3)))
d.save("bucket", o, "주소를 읽어 봐요. 앞의 club-files가 버킷이에요. 파일을 담는 통이고, 이름은 전 세계에서 하나뿐이어야 해요. AWS도 GCP도 마찬가지예요. 그 뒤의 photos 빗금 poster.txt는 폴더와 파일처럼 보이지만, 객체 저장소에는 진짜 폴더가 없어요. 빗금까지 통째로 파일 이름이에요. 그래서 빈 폴더를 따로 만들 일도 없어요. 콘솔은 보기 편하라고 빗금에서 나눠 폴더처럼 그려 줄 뿐이에요. 오늘 쓰는 흉내 서버는 이름이 겹치는 것까지는 흉내 내지 않아요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("s3_up", "2. S3에 올리기", "버킷을 만들고, 복사하고, 목록을 봐요")
t = term(rows_of(O("01")), max_h=560, hi=50, sid="s3_up")
o.append(t.html())
o.append(t.mark(1, 0, "mb", AWS))
o.append(t.mark(2, None, "cp", AWS))
o.append(t.mark(3, t.find("--recursive"), "ls", AWS))
o.append(t.box(4, len(t.rows) - 1, "photos/poster.txt", OK))
o.append(caption(200 + t.h + 45, "mb는 make bucket이에요. cp와 ls는 터미널 1강에서 쓰던 그 뜻이에요.", 4, size=32))
d.save("s3_up", o, "세 명령이에요. mb는 make bucket, 버킷을 만들어요. cp는 복사예요. 내 컴퓨터의 poster.txt를 버킷 안의 photos/poster.txt로 올려요. ls는 목록이에요. --recursive를 붙이면 빗금 안쪽까지 모두 보여 줘요. 마지막 줄에 날짜, 크기 27바이트, 이름이 나왔어요. 명령이 성공했다고 끝내지 않고 이렇게 목록으로 확인해요." + FAKE, part=("p2", "S3에 올리기"))

o = d.page("s3_403", "2. S3에 올리기", "주소를 알아도 키가 없으면 403이에요")
t = term(rows_of(O("02")), max_h=360, hi=50, sid="s3_403")
o.append(f'<div id="deny">' + t.html() + '</div>')
o.append(t.box(1, len(t.rows) - 1, "403", ERR))
o.append(shake(1, "deny"))
y = 200 + t.h + 60
o.append(nbox(96, y, 820, 190, "버킷을 통째로 공개", ERR, "누구나, 언제까지나, 모든 파일을 봐요", order=2, fs=40, mono=False))
o.append(nbox(1004, y, 820, 190, "기한이 있는 주소", OK, "받은 사람이, 정한 시간까지, 파일 하나를 봐요", order=3, fs=40, mono=False))
o.append(caption(y + 240, "새 버킷은 비공개로 만들어져요. 그대로 두고 필요한 사람에게만 열어요.", 3, size=32))
d.save("s3_403", o, "파일 주소를 키 없이 불러 봤어요. curl의 -w는 상태 코드만 찍어 달라는 뜻이에요. 403, 권한이 없다는 답이 왔어요. 새 버킷은 공개되지 않은 채로 만들어져요. 이때 버킷을 통째로 공개로 바꾸는 사람이 많은데, 그러면 앞으로 올릴 신청자 명단까지 누구나 볼 수 있어요. 대신 볼 사람에게 기한이 있는 주소를 만들어 줘요. 파일 하나만, 정한 시간까지만 열려요." + FAKE)

o = d.page("s3scr", "2. S3에 올리기", "버킷을 만들 때 공개 막기가 처음부터 켜져 있어요")
s = Pic(HERE, "aws-s3-block", 96, 180, 1728, "AWS · Create bucket의 Block Public Access", AWS)
o.append(s.html())
o.append(s.box(1, 5, 4, 196, 28, OK))
o.append(points(96, 760, 1728, [("이 체크를 풀고 싶어지면 먼저 멈춰요", "포스터 한 장을 보여 주려고 버킷을 통째로 열 필요는 없어요. 다음 장의 기한 있는 주소를 써요.", ERR)], 2, 46, 38))
d.save("s3scr", o, "버킷을 콘솔에서 만들 때 나오는 칸이에요. Block all public access, 공개 접근 모두 막기가 처음부터 켜져 있어요. 아래 네 줄은 막는 방법을 넷으로 나눈 것인데, 맨 위를 켜 두면 모두 켜져요. 403을 없애려고 이 체크를 풀고 싶어질 때가 있어요. 풀면 앞으로 올릴 파일까지 공개될 길이 열려요. 신청자 명단이 있는 버킷이라면 큰일이에요. 한 사람에게 파일 하나를 보여 주는 일은 다음 장의 기한 있는 주소로 해요." + SEEN)

pre = O("03").split("\n")[1].split("?")[0] + "?…"
o = d.page("presign", "2. S3에 올리기", "presign은 600초 동안만 열리는 주소를 만들어요")
sig = [("cmd", O("03").split("\n")[0][2:]), ("out", O("03").split("\n")[1])]
t = term(sig, max_h=470, hi=35, sid="presign")
o.append(t.html())
o.append(t.mark(1, None, "--expires-in 600", AWS))
o.append(t.box(2, None, "X-Amz-Expires=600", OK))
o.append(t.box(3, None, "X-Amz-Signature=", NET))
y = 200 + t.h + 50
o.append(f'<div{STAGGER(4, 90)} style="position:absolute;left:96px;top:{y}px;width:1728px;display:flex;flex-direction:column;gap:18px">'
         + p(f"font-size:32px;color:{INK}", f'<b style="color:{OK}">Expires</b>&#160;&#160;몇 초 뒤에 닫히는지 적혀 있어요. 명령으로 만들면 길어도 7일이에요.')
         + p(f"font-size:32px;color:{INK}", f'<b style="color:{NET}">Signature</b>&#160;&#160;내 키로 한 서명이에요. 주소의 글자를 하나라도 고치면 맞지 않아요.')
         + p(f"font-size:32px;color:{INK}", f'<b style="color:{ERR}">조심</b>&#160;&#160;받은 사람이 다시 넘길 수 있어요. 기한은 짧게 줘요.') + '</div>')
d.save("presign", o, "presign은 파일을 바꾸지 않아요. 주소만 만들어요. 뒤에 붙은 긴 글을 읽어 보면, X-Amz-Expires가 600이에요. 600초, 10분이에요. X-Amz-Signature는 내 키로 한 서명이에요. 누가 600을 6000으로 고쳐도 서명이 맞지 않아서 진짜 S3는 거절해요. 이 주소를 받은 사람은 다른 사람에게도 넘길 수 있어요. 누가 보는지 가려 주는 게 아니라 시간을 줄여 주는 거예요. 그래서 기한은 필요한 만큼만 짧게 줘요. 주소에 보이는 credential의 test는 흉내 서버에 쓰는 가짜 키예요.")

o = d.page("presign_open", "2. S3에 올리기", "같은 파일인데 기한 있는 주소로는 열려요")
t = term(rows_of(O("04")), max_h=300, hi=50, sid="presign_open")
o.append(t.html())
o.append(t.mark(1, None, "동아리 모집 포스터", OK))
y = 200 + t.h + 110
o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:14px;border-radius:7px;background:{LINE}"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:96px;top:{y}px;width:1100px;height:14px;border-radius:7px;background:{OK}"></div>')
o.append(p(f"position:absolute;left:96px;top:{y - 56}px;font-size:32px;font-weight:700;color:{OK}", "주소를 만든 때", fade(2)))
o.append(p(f"position:absolute;left:1100px;top:{y - 56}px;font-size:32px;font-weight:700;color:{ERR}", "600초 뒤", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{y + 40}px;font-size:40px;font-weight:700;color:{OK}", "포스터가 보여요", fade(2)))
o.append(p(f"position:absolute;left:1210px;top:{y + 40}px;font-size:40px;font-weight:700;color:{ERR}", "403, 새 주소가 필요해요", fade(3)))
o.append(caption(y + 170, "흉내 서버는 기한이 지나도 열어 줘요. 막히는 화면은 진짜 계정에서만 나와요.", 4, size=32))
o.append(note(96, y + 230, 1700, "주소는 따옴표로 감싸요. 안에 &amp;가 있어서 따옴표가 없으면 중간에서 잘려요.", size=30, attrs=rise(4)))
d.save("presign_open", o, "앞에서 403이 나온 바로 그 파일이에요. 이번에는 기한이 있는 주소로 불렀더니 포스터 내용이 나왔어요. 파일은 여전히 비공개이고, 이 주소만 통과해요. 600초가 지나면 같은 주소가 403이 돼요. 다만 우리가 쓰는 흉내 서버는 기한을 검사하지 않아서 10분이 지나도 열려요. 실습하다가 왜 아직 열리지 하고 놀라지 마세요. 주소를 직접 붙여 넣을 때는 꼭 따옴표로 감싸요. 주소 안의 앤드 기호를 터미널이 명령을 나누는 기호로 읽거든요.")

o = d.page("expscr", "2. S3에 올리기", "진짜 S3에서는 기한이 끝난 주소가 막혀요")
s = Pic(HERE, "aws-expired", 96, 180, 1130, "AWS · 10초짜리 주소를 두 번 불렀어요", AWS)
o.append(s.html())
o.append(s.box(1, 10, 34, 210, 66, OK))
o.append(s.box(2, 10, 174, 575, 206, ERR))
o.append(points(1290, 250, 534, [("처음에는 열렸어요", "비공개 파일인데 내용이 나왔어요.", OK), ("조금 뒤에는 막혔어요", "같은 주소, 같은 파일이에요.", ERR), ("13초 늦었어요", "Expires는 끝난 시각, ServerTime은 부른 시각이에요.", INK)], 1, 42, 34, 50))
o.append(caption(800, "AccessDenied라고 권한부터 넓히지 않아요. 아래 Message에 까닭이 적혀 있어요.", 3, color=ERR, size=38))
d.save("expscr", o, "흉내 서버가 못 보여 준 장면을 진짜 S3에서 찍었어요. 이번에는 기한을 10초로 짧게 줬어요. 첫 번째는 파일 내용이 나왔고, 조금 기다렸다 같은 주소를 불렀더니 AccessDenied예요. 이 이름만 보면 권한이 잘못된 줄 알기 쉬워요. 그 아래 Message를 읽어요. Request has expired, 기한이 끝났다는 뜻이에요. 끝난 시각과 부른 시각도 같이 알려 줘요. 13초 늦었네요. 해결은 정책을 고치는 게 아니라 새 주소를 만드는 거예요. 두 번째 명령의 sed는 긴 답을 줄마다 나눠 보려고 붙였어요." + SEEN2)

o = d.page("s3_rb", "2. S3에 올리기", "버킷은 비워야 지워져요")
t = term(rows_of(O("05")), max_h=560, hi=45, keep=["An error occurred (BucketNotEmpty)", "The bucket you tried to delete is not empty"], sid="s3_rb")
o.append(t.html())
o.append(t.mark(1, None, "BucketNotEmpty", ERR))
o.append(t.mark(2, None, "delete:", OK))
o.append(t.mark(3, len(t.rows) - 1, "remove_bucket: club-files", OK))
o.append(caption(200 + t.h + 45, "통을 버리다 안의 파일까지 잃지 않게 한 번 막아 줘요.", 3, size=34))
o.append(why("파일을 먼저 지우게 해서, 무엇을 지우는지 한 번 더 보게 해요", 4))
d.save("s3_rb", o, "실습을 끝낼 때는 만든 것을 지워요. rb는 remove bucket이에요. 그런데 첫 줄에서 BucketNotEmpty 오류가 났어요. 안에 파일이 남아 있어서예요. rm으로 파일을 지운 다음 다시 하면 지워져요. 귀찮아 보이지만 고마운 오류예요. 버킷 하나를 지우려다 안에 있던 사진 수천 장을 잃는 일을 막아 주거든요. 오류 이름을 읽으면 무엇을 해야 하는지 알 수 있어요." + FAKE)

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("gcs_env", "3. Cloud Storage에 올리기", "gcloud도 내 컴퓨터의 흉내 서버를 보게 해요")
c = Code(96, 210, 1728, "export CLOUDSDK_CORE_PROJECT=club-demo\nexport CLOUDSDK_AUTH_DISABLE_CREDENTIALS=true\nexport CLOUDSDK_API_ENDPOINT_OVERRIDES_STORAGE=http://localhost:4443/",
         title="이 터미널에서만", lang="sh", fs=40, sid="gcs_env")
o.append(c.html())
for k, (tx, co) in enumerate((("어느 프로젝트인지", GCP), ("로그인 정보를 쓰지 않아요", GCP), ("보낼 곳을 내 컴퓨터로", OK))):
    o.append(c.lsp(k + 1, k, 1, lt(co)))
o.append(lspot_off(4))
y = 210 + c.h + 60
L = [["프로젝트", "명령마다 붙는 이름이에요. AWS의 계정 번호 자리와 비슷해요"], ["로그인", "흉내 서버는 신분을 묻지 않아요. 진짜 GCP에서는 이 줄을 빼요"], ["보낼 곳", "aws의 endpoint_url과 같은 일을 해요"]]
o.append(table(96, y, 1728, [("줄", 260), ("하는 일", 1468)], L, fs=32, rowh=92, colors={(0, 0): GCP, (1, 0): GCP, (2, 0): OK}, attrs=STAGGER(4, 80)))
d.save("gcs_env", o, "이번에는 GCP예요. 3강에서 aws 명령에 lab 프로필을 만들어 줬죠. gcloud는 환경 변수 세 개로 같은 일을 해요. 첫 줄은 프로젝트 이름이에요. GCP는 모든 자원이 프로젝트 안에 들어가서 이름이 꼭 필요해요. 둘째 줄은 로그인 정보를 쓰지 말라는 뜻이에요. 셋째 줄이 중요해요. 저장소로 가는 명령을 내 컴퓨터의 4443번으로 돌려요. export로 넣은 값은 이 터미널에만 있어서, 새 터미널을 열면 다시 쳐야 해요.", part=("p3", "Cloud Storage에 올리기"))

o = d.page("gcs_up", "3. Cloud Storage에 올리기", "명령 이름만 바뀌고 순서는 S3와 같아요")
g = [r for r in rows_of(O("06") + "\n" + O("07").split("\n  ")[0] + "\n" + O("08")) if r[1].strip()]
t = term(g, max_h=580, hi=45, sid="gcs_up")
o.append(t.html())
o.append(t.mark(1, 0, "gs://club-files", GCP))
o.append(t.mark(1, 0, "--location=asia-northeast3", NET))
o.append(t.mark(2, None, "gcloud storage cp", GCP))
o.append(t.mark(3, len(t.rows) - 1, "동아리 모집 포스터", OK))
o.append(caption(200 + t.h + 45, "asia-northeast3은 서울이에요. 버킷을 어디에 둘지 만들 때 정하고, 나중에 쉽게 못 바꿔요.", 4, size=32))
d.save("gcs_up", o, "같은 포스터를 Cloud Storage에 올려요. buckets create로 버킷을 만들고, cp로 올리고, ls로 목록을 보고, cat으로 내용을 읽었어요. S3에서 한 순서 그대로예요. 다른 점은 버킷을 만들 때 --location으로 서울을 골라 준 거예요. AWS에서는 프로필에 적어 둔 리전을 썼어요. 손님이 한국에 있으면 저장소도 서울에 둬요. 진짜 gcloud 명령을 흉내 서버 fake-gcs-server에 보내 받은 출력이에요.")

o = d.page("pair_cmd", "3. Cloud Storage에 올리기", "네 가지 일의 명령을 나란히 놓으면 짝이 보여요")
R = [["버킷 만들기", "aws s3 mb s3://이름", "gcloud storage buckets create gs://이름"], ["올리기", "aws s3 cp", "gcloud storage cp"], ["목록 보기", "aws s3 ls", "gcloud storage ls"],
     ["기한 있는 주소", "aws s3 presign", "gcloud storage sign-url"]]
o.append(table(96, 210, 1728, [("하는 일", 320), ("AWS", 520), ("GCP", 888)], R, fs=33, rowh=112, mono_cols=(1, 2), attrs=STAGGER(1, 80),
               colors={(r, 1): AWS for r in range(4)} | {(r, 2): GCP for r in range(4)}))
y = 210 + table_h(R, 112)
o.append(outline(2, 80, y - 116, 1760, 116, OR, 4, 14))
o.append(caption(y + 40, "sign-url은 서비스 계정으로만 서명해요.", 2, size=36))
o.append(note(96, y + 100, 1700, "서비스 계정은 사람이 아니라 프로그램에 주는 신분이에요. 8강에서 다시 봐요.", size=32, attrs=rise(2)))
d.save("pair_cmd", o, "오늘 쓴 명령을 짝지었어요. aws s3가 gcloud storage로, s3 콜론이 gs 콜론으로 바뀌었을 뿐이에요. 한쪽을 배우면 다른 쪽은 찾아보며 쓸 수 있어요. 마지막 줄은 조금 달라요. presign은 내가 쓰는 키로 바로 서명하지만, sign-url은 서비스 계정이라는 신분으로만 서명해요. 서비스 계정은 사람이 아니라 프로그램에 주는 신분이에요. 다음 강의에서 다뤄요. sign-url은 여기서 돌려 보지 않고 문서로 확인했어요.")

# part 4 --------------------------------------------------------------------------------------------------------------
def dbs(o, on, order=None, old_off=False):
    """The drawing of the move: the app on the left, the old database on top, the new one below. on = which one DSN points at."""
    o.append(nbox(96, 330, 380, 200, "카페 API", ME, "앱 코드는 그대로", fs=38, mono=False))
    o.append(nbox(1284, 220, 540, 170, "local-db", GRAY if old_off else ME, "꺼 뒀어요" if old_off else "지금 쓰는 데이터베이스", fs=38, tid="old"))
    o.append(nbox(1284, 470, 540, 170, "cloud-db", OK, "새로 빌린 데이터베이스", fs=38, tid="new"))
    y = 305 if on == "local-db" else 555
    o.append(arrow(490, 430, 1268, y, ME if on == "local-db" else OK, order, 6, 22, wipe=bool(order)))
    o.append(label(880, (430 + y) / 2, f"host={on}", ME if on == "local-db" else OK, order, size=32))


o = d.page("db_two", "4. 데이터베이스 옮기기", "앱은 DSN의 host에 적힌 데이터베이스만 봐요")
dbs(o, "local-db")
dsn = next(l for l in src(HERE, "project", "compose.db.yaml").split("\n") if "DSN:" in l).strip()
c = Code(96, 720, 1728, dsn, title="compose.db.yaml", lang="yml", fs=30, sid="db_two")
o.append(c.html())
o.append(c.mark(1, 0, "${DB_HOST:-local-db}", ME))
o.append(caption(720 + c.h + 30, "DB_HOST를 주지 않으면 local-db예요. 이 한 단어만 바꿔 이사해요.", 1, size=32))
d.save("db_two", o, "카페 API와 데이터베이스 두 대를 켰어요. local-db는 지금 쓰는 것이고, cloud-db는 클라우드에서 새로 빌린 것이라고 칠게요. 앱은 DSN이라는 연결 글에 적힌 host만 봐요. compose 파일에 DB_HOST 콜론 빼기 local-db라고 적은 곳은, DB_HOST라는 환경 변수가 있으면 그 값을, 없으면 local-db를 쓰라는 뜻이에요. 그래서 이사할 때 고칠 곳은 이 한 단어예요. 5강에서 앱의 설정을 코드 밖에 둔 덕분이에요.", part=("p4", "데이터베이스 옮기기"))

o = d.page("db_empty", "4. 데이터베이스 옮기기", "새 메뉴는 옛 데이터베이스에만 있어요")
t = term(rows_of(O("10")), max_h=600, hi=45, keep=["-c '\\dt'"], sid="db_empty")
o.append(t.html())
o.append(t.mark(1, None, "local-db", ME))
o.append(t.mark(1, None, "('쑥라떼', 5800)", DATA))
o.append(t.mark(2, t.find("쑥라떼", 2), "쑥라떼", OK))
o.append(t.box(3, None, "Did not find any tables.", ERR))
o.append(caption(200 + t.h + 45, "쑥라떼를 표시로 넣었어요. 이사가 끝났는데 쑥라떼가 보이면 데이터까지 옮겨 간 거예요.", 4, size=32))
d.save("db_empty", o, "옮기기 전에 표시를 하나 남겨요. 옛 데이터베이스에 쑥라떼를 넣고, API로 불러 메뉴에 나오는 것을 봤어요. 새 데이터베이스에는 표가 하나도 없어요. 역슬래시 dt는 표 목록을 보는 명령인데, Did not find any tables라고 답했어요. 이렇게 표시를 넣어 두면 이사가 끝난 뒤 옛 데이터를 보고 있는지, 새 데이터를 보고 있는지 바로 알 수 있어요.")

o = d.page("db_dump", "4. 데이터베이스 옮기기", "pg_dump로 뽑고, 새 데이터베이스에 넣어요")
for x, n, s_, c in ((96, "local-db", "표와 데이터", ME), (690, "backup.sql", "SQL 글로 된 파일", DATA), (1284, "cloud-db", "같은 표, 같은 데이터", OK)):
    o.append(nbox(x, 200, 540, 130, n, c, s_, fs=36))
o.append(arrow(644, 265, 682, 265, ME, 1, 6, 16))
o.append(arrow(1238, 265, 1276, 265, OK, 2, 6, 16))
t = term(rows_of(O("11").rstrip()), y=370, max_h=500, hi=35, keep=["> backup.sql", "< backup.sql"], sid="db_dump")
o.append(t.html())
o.append(t.mark(1, None, "pg_dump", ME))
o.append(t.mark(1, None, "> backup.sql", DATA))
o.append(t.mark(2, None, "< backup.sql", OK))
o.append(t.mark(3, None, "count(*)", OR))
o.append(t.mark(3, next(i for i, r in enumerate(t.rows) if r[1].strip() == "5"), "5", OK))
o.append(caption(370 + t.h + 26, "처음 메뉴 네 개에 쑥라떼까지 다섯 줄이에요.", 3, size=32))
d.save("db_dump", o, "pg_dump는 표를 만드는 문장과 데이터를 SQL 글로 뽑아 줘요. 꺾쇠 오른쪽 방향으로 backup.sql 파일에 담았어요. 다음 줄은 반대 방향이에요. 그 파일을 새 데이터베이스의 psql에 흘려 넣어요. 마지막으로 줄 수를 세었더니 5예요. 처음 메뉴 네 개에 쑥라떼까지 맞아요. backup.sql은 그냥 글자 파일이라 열어서 읽어 볼 수도 있고, 회원 정보가 있으면 그대로 다 들어 있어요. Git에 올리지 않고 다 쓰면 지워요.")

o = d.page("db_switch", "4. 데이터베이스 옮기기", "옛 데이터베이스를 꺼도 쑥라떼가 나와요")
dbs(o, "cloud-db", 1, old_off=True)
rows = rows_of(O("12")) + rows_of(O("13"))
full = rows[-1][1]
rows[-1] = ("out", '[{"id":1,…}, … ,' + full[full.index('{"id":5'):])
t = term(rows, y=690, max_h=300, hi=35, sid="db_switch")
o.append(t.html())
o.append(t.mark(1, 0, "DB_HOST=cloud-db", OK))
o.append(t.mark(2, 1, "stop local-db", ERR))
o.append(t.mark(3, len(t.rows) - 1, '"name":"쑥라떼"', OK))
d.save("db_switch", o, "앱을 다시 켜면서 DB_HOST만 cloud-db로 줬어요. 그리고 정말 옮겨 갔는지 확인하려고 옛 데이터베이스를 꺼 버렸어요. 그래도 메뉴가 나오고 다섯 번째에 쑥라떼가 있어요. 화면에는 자리가 모자라 앞의 네 개를 줄여 적었어요. 앱 코드도 이미지도 한 글자 바꾸지 않았어요. RDS나 Cloud SQL로 옮길 때도 순서가 같아요. 실제 서비스에서는 하나를 더 생각해요. 백업을 뽑은 뒤에 들어온 주문은 새 데이터베이스에 없어요. 앱을 잠깐 멈추거나, 두 데이터베이스를 맞춰 주는 이전 도구를 써요.")

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("managed", "5. 맡기면 달라지는 것", "백업과 업데이트는 맡기고, 표와 권한은 내가 봐요")
M = [["백업", "내가 해요", "정해 두면 매일 해 줘요"], ["보안 업데이트", "내가 해요", "정한 시간에 해 줘요"], ["표 설계, 느린 쿼리", "내가 해요", "내가 해요"], ["누가 접속하나", "내가 정해요", "내가 정해요"]]
o.append(table(96, 210, 1728, [("일", 480), ("컨테이너로 직접", 560), ("RDS, Cloud SQL", 688)], M, fs=36, rowh=118, attrs=STAGGER(1, 80),
               colors={(0, 2): OK, (1, 2): OK, (2, 2): ME, (3, 2): ME}))
y = 210 + table_h(M, 118) + 45
o.append(caption(y, "꺼 둬도 디스크 값은 나가요. RDS는 7일이 지나면 저절로 다시 켜져요.", 2, color=ERR, size=36))
o.append(note(96, y + 62, 1700, "연습으로 만들었다면 끄지 말고 지워요. Cloud SQL은 꺼 둔 동안 디스크와 IP 값이 나가요.", size=32, attrs=rise(2)))
d.save("managed", o, "관리형 데이터베이스라고 다 해 주는 것은 아니에요. 백업과 보안 업데이트는 맡아 줘요. 하지만 표를 어떻게 나눌지, 느린 쿼리를 어떻게 고칠지, 누가 접속할 수 있는지는 그대로 내 몫이에요. 1강에서 데이터와 권한은 어느 칸에서나 내 몫이라고 했던 것과 같아요. 요금은 켜 둔 시간만큼 나가요. 2강에서 본 새는 돈이 여기에도 있어요. RDS를 꺼 두면 컴퓨터 값은 멈추지만 디스크 값은 나가고, 7일이 지나면 저절로 다시 켜져요. 그래서 연습이 끝나면 끄지 말고 지워요.", part=("p5", "맡기면 달라지는 것"))

o = d.page("dbscr", "5. 맡기면 달라지는 것", "AWS 화면에는 Aurora가 먼저 골라져 있어요")
s = Pic(HERE, "aws-rds", 96, 180, 1240, "AWS · Create database", AWS)
g = Pic(HERE, "gcp-sql", 96, 520, 1240, "GCP · Cloud SQL 인스턴스 만들기", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 502, 6, 756, 154, OK))
o.append(g.box(2, 292, 42, 584, 204, OK))
o.append(points(1392, 240, 432, [("PostgreSQL을 다시 골라요", "Aurora는 요금 계산이 다른 엔진이에요.", OK), ("GCP는 엔진 셋이에요", "버전도 바로 보여요. 내 컴퓨터에서 쓴 버전과 맞춰요.", GCP), ("고르기만 해요", "만들면 켜 둔 시간만큼 요금이 나가요.", ERR)], 1, 38, 32, 50))
d.save("dbscr", o, "관리형 데이터베이스를 만드는 첫 화면이에요. AWS는 Aurora PostgreSQL이 먼저 골라져 있어요. Aurora는 AWS가 따로 만든 엔진이에요. PostgreSQL처럼 쓰지만 요금 계산이 달라요. 우리가 이야기한 RDS PostgreSQL을 쓰려면 오른쪽의 PostgreSQL을 다시 골라요. GCP의 Cloud SQL은 엔진이 셋이고 쓸 수 있는 버전이 같이 나와요. 내 컴퓨터에서 쓰던 버전과 맞추면 옮길 때 문제가 적어요. 서비스를 만들면 켜 둔 시간만큼 요금이 나가니 여기서는 고르는 화면까지만 봐요." + SEEN)

o = d.page("choose", "5. 맡기면 달라지는 것", "파일은 저장소에, 표는 PostgreSQL부터, 둘은 가까이에")
C3 = [("1", "사진은 데이터베이스에 넣지 않아요", "객체 저장소에 두고, 표에는 파일 이름만 적어요.", DATA),
      ("2", "표가 서로 이어지면 PostgreSQL부터 골라요", "RDS로도 Cloud SQL로도 옮길 수 있어요. DynamoDB와 Firestore는 옮기려면 앱을 고쳐야 해요.", ME),
      ("3", "앱과 데이터베이스는 같은 회사, 같은 리전에 둬요", "떨어뜨리면 느리고, 밖으로 나가는 전송 요금이 붙어요.", NET)]
for k, (n, h, s_, c) in enumerate(C3):
    y = 225 + k * 215
    o.append(badge(96, y, n, c, k + 1, 84))
    o.append(p(f"position:absolute;left:220px;top:{y - 6}px;font-size:42px;font-weight:900;color:{c}", h, rise(k + 1) + DIM("ch")))
    o.append(p(f"position:absolute;left:220px;top:{y + 66}px;width:1560px;font-size:32px;line-height:1.45;color:{INK};word-break:keep-all", s_, rise(k + 1) + DIM("ch")))
o.append(why("나중에 옮길 수 있는 쪽을 먼저 고르면 틀려도 덜 아파요", 4))
d.save("choose", o, "고르는 순서 세 가지예요. 첫째, 사진과 첨부 파일은 데이터베이스에 넣지 않아요. 저장소에 두고 표에는 photos/poster.txt 같은 이름만 적어요. 둘째, 표가 서로 이어지면 PostgreSQL부터 골라요. 방금 본 것처럼 pg_dump로 옮길 수 있어서 AWS와 GCP 어느 쪽으로도 갈 수 있어요. DynamoDB와 Firestore는 상대 쪽에 같은 것이 없어서 앱 코드를 고쳐야 해요. 셋째, 앱과 데이터베이스는 같은 회사, 같은 리전에 둬요. 요청 한 번에 쿼리를 여러 번 하니, 거리가 멀면 그만큼 느려져요.")

# part 6 --------------------------------------------------------------------------------------------------------------
o = d.page("agent_rules", "6. 같은 일을 에이전트에게", "쓸 명령 세 줄을 CLAUDE.md에 그대로 적어요")
c = Code(96, 200, 1728, src(HERE, "project", "CLAUDE.md"), title="CLAUDE.md", lang="md", fs=30, sid="agent_rules")
o.append(c.html())
o.append(c.lsp(1, 2, 3, lt(AGENT)))
o.append(c.lsp(2, 8, 3, lt(AWS)))
o.append(lspot_off(3))
o.append(caption(200 + c.h + 45, "적지 않으면 명령을 치지 않고 방법만 설명하는 일이 많았어요.", 3, size=34))
d.save("agent_rules", o, "이번에는 같은 일을 에이전트에게 맡겨요. Claude Code를 로컬 모델로 돌리고, 규칙은 CLAUDE.md에 적어요. 위쪽은 일하는 방법이에요. 설명하지 말고 바로 실행하고, 명령이 돌려준 값만 보고 답하라고 했어요. 아래쪽은 쓸 수 있는 명령 세 줄이에요. 목록, 올리기, 기한 있는 주소예요. 작은 모델은 명령을 스스로 떠올리는 일을 잘 못해서, 그대로 적어 주는 쪽이 훨씬 잘돼요.", part=("p6", "같은 일을 에이전트에게"))

o = d.page("agent_out", "6. 같은 일을 에이전트에게", "세 번 모두 올리고, 10분짜리 주소를 만들었어요")
A = O("agent").split("\n")
keepk = ["s3://club-files/photos/photo.txt", "--expires-in 600"]
t = term([("dim" if l.startswith(("[시작]", "[기록]")) else "out", l) for l in A], max_h=690, hi=30, keep=keepk, sid="agent_out")
o.append(t.html())
o.append(t.mark(1, None, "aws s3 cp", AGENT))
o.append(t.mark(1, None, "aws s3 presign", AGENT))
o.append(t.mark(2, None, "성공적으로 업로드했습니다", OK))
o.append(t.mark(3, None, "X-Amz-Expires=600", OK))
o.append(caption(200 + t.h + 30, "올린 파일은 시험용 photo.txt예요. 주소에 든 키 번호는 …로 줄였어요.", 3, size=30))
d.save("agent_out", o, "부탁은 이랬어요. photo.txt를 photos/photo.txt로 올리고, 10분 동안만 열리는 주소를 만들어 주세요. 에이전트가 도구를 두 번 불렀어요. 한 번은 올리기, 한 번은 주소 만들기예요. 600초도 맞게 넣었어요. 세 번 돌려 세 번 모두 성공했고, 이 화면은 세 번째 결과예요. 실습에서는 poster.txt로 해요. 화면의 점 세 개는 주소가 길고 키 번호가 들어 있어서 줄인 자리예요.")

o = d.page("agent_check", "6. 같은 일을 에이전트에게", "사람은 파일과 기한 두 가지를 직접 봐요")
t = term([("cmd", "aws s3 ls s3://club-files --recursive"), ("out", O("01").split("\n")[-1])], max_h=230, hi=50, sid="agent_check")
o.append(t.html())
o.append(t.mark(1, 1, "photos/poster.txt", OK))
o.append(caption(200 + t.h + 40, "1. 정말 올라갔나요? 목록에서 봐요. 이 목록은 1절에서 받은 화면이에요.", 1, color=OK, size=36))
y = 200 + t.h + 120
o.append(caption(y, "2. 기한이 맞나요? 주소에서 X-Amz-Expires=600을 찾아요.", 2, color=OK, size=36))
y += 100
c = Code(96, y, 1728, '--allowedTools "Bash(aws s3 *)"', title="실행할 때 준 허용", lang="sh", fs=40, sid="agent_check")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, "aws s3 *", ERR))
o.append(c.tag(3, 0, "rm도 rb도 되는 허용이에요", ERR, size=30))
o.append(caption(y + c.h + 40, "8강에서 못 지우는 키로 바꿔요.", 3, size=34))
d.save("agent_check", o, "에이전트가 성공했다고 말해도 두 가지는 사람이 봐요. 첫째, 목록을 직접 조회해서 파일이 있는지 봐요. 둘째, 주소 안에서 X-Amz-Expires를 찾아 부탁한 10분인지 봐요. 그리고 하나가 마음에 걸려요. 우리가 준 허용은 aws s3로 시작하는 모든 명령이에요. 올리기만 부탁했지만 지우기도, 버킷 없애기도 할 수 있어요. 규칙에는 안 적었지만 막혀 있지는 않아요. 다음 강의에서 아예 못 지우는 키로 바꿔 줘요. 화면의 목록은 1절에서 poster.txt를 올렸을 때 받은 출력이에요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["BucketNotEmpty", "버킷에 파일이 남았어요", "파일을 먼저 지워요"], ["BucketAlreadyExists", "다른 사람이 쓰는 버킷 이름이에요", "이름에 동아리와 날짜를 붙여요"],
           ["주소를 불렀는데 403", "비공개 파일이거나 기한이 지났어요", "presign으로 새 주소를 만들어요"],
           ['relation "menus" does not exist', "새 데이터베이스에 표를 안 넣었어요", "backup.sql을 넣어요"],
           ["Could not connect to the endpoint URL", "흉내 서버가 꺼졌어요", "docker compose up -d"]],
          "막히면 메시지에서 이 단어를 찾아요. BucketNotEmpty는 오늘 직접 만난 오류예요. BucketAlreadyExists는 진짜 계정에서 흔해요. 흉내 서버에서는 나오지 않아요. 403은 대부분 정상이에요. 비공개 파일을 그냥 불렀거나 기한이 지난 거니까, 공개로 바꾸지 말고 새 주소를 만들어요. relation does not exist는 표를 안 옮긴 새 데이터베이스에 앱을 붙였을 때 나와요.",
          cols=(("메시지·증상", 700), ("원인", 560), ("해결", 468)), fs=30, rowh=124)
d.recap([("사진과 첨부 파일을 둘 때", "객체 저장소", "aws s3 cp · gcloud storage cp", DATA), ("한 사람에게 잠깐 보여 줄 때", "기한 있는 주소", "aws s3 presign … --expires-in 600", OK),
         ("서로 이어진 표를 둘 때", "관리형 PostgreSQL", "RDS · Cloud SQL", ME), ("데이터를 옮길 때", "pg_dump", "pg_dump … > backup.sql", ME),
         ("앱을 새 데이터베이스에 붙일 때", "DSN의 host", "DB_HOST=cloud-db docker compose up -d", OK)],
        "다음 강의에서는 읽기만 되는 신분을 만들고, 에이전트에게 지우라고 시켜서 정말 막히는지 봐요.",
        "오늘 쓴 것을 언제 쓰는지로 모았어요. 파일은 객체 저장소에, 잠깐 보여 줄 때는 기한 있는 주소로, 표는 관리형 PostgreSQL에 둬요. 옮길 때는 pg_dump로 뽑아 넣고 앱에는 host만 바꿔 줘요. 다음 강의는 권한이에요. 오늘 에이전트가 지우기까지 할 수 있는 키를 들고 있었던 게 마음에 걸렸죠. 읽기만 되는 신분을 만들어서 쥐여 줘요.")
d.cheatsheet("파일과 데이터베이스 명령", ("파일", DATA, [("aws s3 mb", "버킷을 만들어요"), ("aws s3 cp", "올리고 받아요"), ("aws s3 ls", "목록을 봐요"), ("aws s3 presign", "기한 있는 주소를 만들어요"),
                                              ("gcloud storage cp", "Cloud Storage에 올려요"), ("gcloud storage ls", "Cloud Storage 목록"), ("aws s3 rb", "빈 버킷을 지워요")]),
             ("데이터베이스", ME, [("pg_dump", "표와 데이터를 SQL 글로 뽑아요"), ("psql < backup.sql", "뽑은 파일을 넣어요"), ("\\dt", "표 목록을 봐요"), ("DSN의 host", "앱이 바라볼 데이터베이스"),
                            ("RDS, Cloud SQL", "백업과 업데이트를 맡아 줘요"), ("DynamoDB, Firestore", "옮기려면 앱을 고쳐야 해요")]),
             "왼쪽은 파일, 오른쪽은 데이터베이스 명령이에요. 실습이 끝나면 docker compose down을 두 번 쳐요. 흉내 서버와 데이터베이스가 compose 파일 두 개로 나뉘어 있어서예요.", kw=(290, 310))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "bucket"), ("Cloud", AWS, "S3에 올리기", "s3_up", "s3_rb"), ("Cloud", GCP, "Cloud Storage에 올리기", "gcs_env", "pair_cmd"),
         ("Database", ME, "데이터베이스 옮기기", "db_two", "db_switch"), ("Settings", NET, "맡기면 달라지는 것", "managed", "choose"), ("Chat", AGENT, "같은 일을 에이전트에게", "agent_rules", "agent_check")]
d.finish(["cover", "toc", "hook", "where", "bucket", "s3_up", "s3_403", "s3scr", "presign", "presign_open", "expscr", "s3_rb", "gcs_env", "gcs_up", "pair_cmd", "db_two", "db_empty", "db_dump", "db_switch",
          "managed", "dbscr", "choose", "agent_rules", "agent_out", "agent_check", "trouble", "recap", "cheatsheet"], PARTS,
         "1파트는 컨테이너 안의 파일이 사라지는 장면과, 무엇을 어디에 맡기는지예요. 2파트는 S3에 포스터를 올리고 기한 있는 주소로 열어요. 3파트는 같은 일을 Cloud Storage에 해요. 4파트는 앱을 그대로 둔 채 데이터베이스만 옮겨요. 5파트는 맡겨도 내 몫인 일이고, 6파트는 올리기를 에이전트에게 맡기고 사람이 확인해요.")
