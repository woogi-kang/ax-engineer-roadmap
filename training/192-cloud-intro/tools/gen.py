"""Generates every slide of "클라우드는 무엇을 빌려주나요" (AWS와 GCP 1강) and slides/deck.json.

Story: two students write "S3에 올리고 ECS로 켰어요" and "Cloud Storage에 올리고 Cloud Run으로 켰어요", and nobody notices that
they did the same thing. Part 1 shows that, then why a server cannot live on a laptop. Part 2 names nine jobs once and
puts the AWS and GCP names next to them, then four words that look the same and mean something else. Part 3 is regions
and zones. Part 4 is how much to hand over and what stays mine every time. Part 5 uses the job names: labels for a club
sign-up service, the IAM trap, and what to do with a name that no longer exists.

Sources: no commands in this lesson. Names were read on 2026-12-28 in Google's AWS/Azure/GCP comparison, the Vertex AI name
change page, the Bedrock Agents Classic and App Runner notices, and the VPC pages of both (links in README, 강사용).

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: one table or one diagram
2. labels sit on the thing (the firewall on the server or on the network, the region around its zones)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks: AWS orange, GCP blue, my computer and my job teal, network and places purple,
   correct green, trouble red, agent magenta, data slate
5. a comparison changes one thing (the same job with two names, the same four boxes with the line moving down)
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "클라우드는 무엇을 빌려주나요", 1)


def node(x, y, w, h, title, col, sub=None, order=None, fs=32, attrs="", fill="#FFFFFF", sfs=28):
    """Like nbox(), with a line under the title that is large enough for the back row."""
    if sw(title, fs, True) > w - 24 or (sub and sw(sub, sfs) > w - 24):
        warn("node", f"'{title}' may not fit {w}px")
    s = (f'<div{rise(order)}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};'
         f'border:4px solid {col};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:10px;padding:0 10px">'
         + p(f"font-size:{fs}px;font-weight:700;line-height:1.3;color:{col};white-space:nowrap", e(title)))
    if sub:
        s += p(f"font-size:{sfs}px;line-height:1.35;color:{SUB};white-space:nowrap", e(sub))
    return s + '</div>'


def region(x, y, w, h, col, order=None, fill="transparent", dash=False, attrs=""):
    """An empty frame that holds other boxes."""
    at = (rise(order) if order else "") + attrs
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:22px;'
            f'border:4px {"dashed" if dash else "solid"} {col};background:{fill}"></div>')


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (a, b) in enumerate((("EC2", "Compute Engine"), ("S3", "Cloud Storage"), ("RDS", "Cloud SQL"), ("Bedrock", "Gemini platform"))):
    y = 270 + k * 130
    art.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:1080px;top:{y}px;width:260px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid #F2B66D;'
               f'background:#252C3A;display:flex;align-items:center;justify-content:center"><p style="font-size:32px;font-weight:700;color:#F2B66D">{a}</p></div>')
    art.append(p(f"position:absolute;left:1362px;top:{y + 18}px;font-size:40px;font-weight:700;color:#F6F5F1", "=", fade(2)))
    art.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:1410px;top:{y}px;width:380px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid #8FB3FF;'
               f'background:#252C3A;display:flex;align-items:center;justify-content:center"><p style="font-size:32px;font-weight:700;color:#8FB3FF">{b}</p></div>')
d.cover(["클라우드는", "무엇을", "빌려주나요"], ["이름을 외우지 않고 맡기는 일로 나눠서", "AWS와 GCP를 함께 읽어요"], art,
        "AWS와 GCP 과목의 첫 시간이에요. 클라우드 공부를 시작하면 서비스 이름이 수백 개 쏟아져요. 그런데 오른쪽처럼 짝을 지어 보면, 이름만 다르고 맡기는 일은 같은 것이 대부분이에요. 오늘은 이름을 외우지 않아요. 무슨 일을 맡기는지 먼저 나누고, 거기에 AWS 이름과 GCP 이름을 붙여요. 그러면 처음 보는 이름을 만나도 자리를 찾을 수 있어요. 오늘은 명령을 치지 않아요. 종이 한 장이면 돼요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("hook", "1. 들어가기", "두 사람이 한 일은 같아요")
B1 = "포스터 사진은 S3에 올리고, 신청 API는 ECS로 켰어요. 명단은 RDS에 있어요."
B2 = "포스터 사진은 Cloud Storage에 올리고, 신청 API는 Cloud Run으로 켰어요. 명단은 Cloud SQL에 있어요."
b1, h1 = bubble(96, 220, 820, B1, "AWS로 만든 민지", AWS, 1, 36)
b2, h2 = bubble(1004, 220, 820, B2, "GCP로 만든 준호", GCP, 2, 36)
o += [b1, b2]
y0 = 220 + max(h1, h2) + 60
for k, (job, a, g) in enumerate((("파일 보관", "S3", "Cloud Storage"), ("컨테이너 켜기", "ECS", "Cloud Run"), ("PostgreSQL 관리", "RDS", "Cloud SQL"))):
    y = y0 + k * 110
    o.append(p(f"position:absolute;left:360px;top:{y}px;width:300px;text-align:right;font-family:{MONO};font-size:44px;font-weight:700;color:{AWS}", a, fade(3)))
    o.append(p(f"position:absolute;left:690px;top:{y + 4}px;width:380px;text-align:center;font-size:38px;font-weight:700;color:{INK}", job, fade(3)))
    o.append(p(f"position:absolute;left:1100px;top:{y}px;width:460px;font-family:{MONO};font-size:44px;font-weight:700;color:{GCP}", g, fade(3)))
d.save("hook", o, "동아리 신청 서비스를 만든 두 사람의 글이에요. 민지는 AWS로, 준호는 GCP로 만들었어요. 글만 읽으면 서로 다른 기술을 쓴 것 같아요. 그런데 가운데에 무슨 일을 맡겼는지 적어 보면 같은 일 세 가지예요. 파일을 보관하고, 컨테이너를 켜고, PostgreSQL을 관리해요. AWS가 더 많이 알려져 있어서 많은 분이 S3나 EC2를 기능의 이름으로 알고 있어요. 하지만 그건 한 회사의 상품 이름이에요. 이 과목에서는 기능을 먼저 배우고 상품 이름은 짝으로 붙여요. 두 사람은 지어낸 인물이에요.", part=("p1", "들어가기"))

o = d.page("laptop", "1. 들어가기", "노트북을 덮으면 손님은 주문을 못 해요")
o.append(node(96, 370, 420, 230, "손님", SLATE, "밤 11시에 주문해요", fs=40))
o.append(node(1160, 230, 664, 220, "내 노트북", RED, "덮으면 꺼지고, 집 밖에서는 못 찾아요", 1, fs=40))
o.append(node(1160, 530, 664, 220, "빌린 컴퓨터", OK, "꺼지지 않고, 누구나 아는 주소가 있어요", 2, fs=40))
o.append(arrow(530, 440, 1140, 350, RED, 1, 6, 20, dash=True))
o.append(arrow(530, 530, 1140, 630, OK, 2, 6, 20, wipe=True))
o.append(label(835, 395, "답이 없어요", RED, 1, 30, mono=False))
o.append(label(835, 580, "주문이 들어가요", OK, 2, 30, mono=False))
o.append(caption(830, "클라우드는 꺼지지 않는 컴퓨터와 그 위의 기능을 시간 단위로 빌려주는 곳이에요.", 3, size=36))
d.save("laptop", o, "지금까지 만든 카페 API는 내 노트북에서 돌았어요. 노트북을 덮거나 와이파이를 바꾸면 손님은 아무 답도 못 받아요. 서비스에는 꺼지지 않는 컴퓨터와 누구나 찾아올 수 있는 주소가 필요해요. 직접 컴퓨터를 사서 건물에 두는 회사도 있어요. 클라우드는 그런 컴퓨터를 이미 많이 켜 두고, 필요한 만큼 시간 단위로 빌려줘요. 컴퓨터뿐 아니라 파일 보관, 데이터베이스 관리, 모델 부르기 같은 일도 함께 빌려줘요.")

o = d.page("used", "1. 들어가기", "Vercel과 Supabase로 클라우드를 이미 써 봤어요")
for k, (n, sub, col) in enumerate((("Vercel", "화면을 켜 줬어요 (Next.js 10강)", INK), ("Supabase", "데이터베이스를 맡아 줬어요 (Supabase 1강)", INK))):
    o.append(node(96 + k * 884, 230, 844, 230, n, ME, sub, 1, fs=48, attrs=DELAY(k * 90)))
    o.append(arrow(518 + k * 884, 474, 518 + k * 884, 584, GRAY, 2, 5, 18))
o.append(node(96, 598, 1728, 210, "다른 클라우드의 컴퓨터", SLATE, "두 회사도 컴퓨터를 빌려서 그 위에 서비스를 만들어요", 2, fs=44))
o.append(caption(864, "이 과목에서는 아래층에서 직접 빌려 봐요.", 3, size=34))
d.save("used", o, "사실 여러분은 클라우드를 이미 써 봤어요. Next.js 과목에서 Vercel에 화면을 올렸고, Supabase에 데이터베이스를 맡겼어요. 두 회사는 다른 클라우드의 컴퓨터를 빌려서 그 위에 쓰기 편한 서비스를 만들어 팔아요. 그래서 쓰기는 쉽고, 대신 고를 수 있는 것은 적어요. 이 과목에서는 한 층 아래로 내려가요. 컴퓨터를 직접 빌리고, 주소를 붙이고, 권한을 나눠 봐요. 아래층을 알면 위층 서비스를 고를 때도 무엇을 대신해 주는지 보여요.")

# =====================================================================================================================
# part 2: 무슨 일을 맡기나요
# =====================================================================================================================
J1 = [["컴퓨터 한 대", "EC2", "Compute Engine"], ["컨테이너만 주면 켜 주기", "ECS Express Mode", "Cloud Run"], ["함수 하나만 실행", "Lambda", "Cloud Run functions"],
      ["파일 보관", "S3", "Cloud Storage"], ["PostgreSQL 관리", "RDS, Aurora", "Cloud SQL, AlloyDB"]]
o = d.page("jobs1", "2. 무슨 일을 맡기나요", "앱을 돌리고 데이터를 두는 일 다섯 가지예요")
o.append(pairs(96, 210, 1728, J1, 1, "맡기는 일", 36, 118, 0.36))
o.append(why("일을 먼저 알면 어느 회사 문서를 읽어도 찾을 말이 정해져요", 2))
d.save("jobs1", o, "맡기는 일이 아홉 가지 있어요. 먼저 앱을 돌리고 데이터를 두는 다섯 가지예요. 첫 줄은 컴퓨터를 통째로 빌리는 일이에요. AWS는 EC2, GCP는 Compute Engine이라고 불러요. 3강에서 해요. 둘째와 셋째 줄은 컴퓨터를 신경 쓰지 않고 내 앱만 주는 방법이에요. 컨테이너를 주면 켜 주는 쪽은 6강에서 다루고, 함수 하나만 실행하는 쪽도 그때 견줘요. 넷째 줄 파일 보관과 다섯째 줄 PostgreSQL 관리는 7강이에요. 표는 왼쪽 칸부터 읽어요. 이름이 기억나지 않아도 왼쪽 칸의 말로 검색하면 돼요.", part=("p2", "무슨 일을 맡기나요"))

J2 = [["누가 무엇을 할 수 있나", "IAM", "IAM"], ["비밀 값", "Secrets Manager", "Secret Manager"], ["모델 빌려 쓰기", "Bedrock", "Gemini platform"], ["에이전트 실행", "Bedrock AgentCore", "Agent runtime"]]
o = d.page("jobs2", "2. 무슨 일을 맡기나요", "권한과 비밀 값, 모델과 에이전트도 맡겨요")
o.append(pairs(96, 210, 1728, J2, 1, "맡기는 일", 36, 118, 0.36))
o.append(note(96, 850, 1728, "Azure도 같은 일을 해요. 컴퓨터는 Virtual Machines, 컨테이너는 Container Apps, 파일은 Blob Storage예요.", SUB, 30, rise(2)))
d.save("jobs2", o, "나머지 네 가지예요. 첫 줄은 권한이에요. 이름까지 IAM으로 같지만 움직이는 방식은 조금 달라요. 8강에서 해요. 비밀 값은 한 글자 차이예요. AWS는 Secrets에 s가 있고 GCP는 Secret이에요. 아래 두 줄이 요즘 많이 쓰는 기능이에요. 모델을 빌려 쓰는 곳이 Bedrock과 Gemini platform이고, 내가 만든 에이전트를 올려 두는 곳이 Bedrock AgentCore와 Agent runtime이에요. 9강과 10강에서 다뤄요. Azure도 같은 일을 해요. 이 과목에서는 이름만 보고 지나가요.")

FF = [["역할(role)", "권한이 붙은 신분을 잠깐 빌려 써요", "권한 묶음을 사람이나 앱에 붙여요"], ["프로젝트", "새 시작 화면에서 계정 하나를 담는 단위예요", "모든 자원이 들어가는 기본 단위예요"],
      ["VPC(사설 네트워크)", "리전 하나 안에 있어요", "전 세계에 걸쳐 있어요"], ["방화벽", "서버에 붙여요", "네트워크에 만들어요"]]
o = d.page("friends", "2. 무슨 일을 맡기나요", "말은 같은데 뜻이 다른 네 가지예요")
o.append(pairs(96, 210, 1728, FF, 1, "말", 32, 130, 0.22))
o.append(caption(890, "이 네 가지는 이름이 같아서 더 헷갈려요. 나머지 차이는 강의마다 따로 적어요.", 2, size=32))
d.save("friends", o, "이름이 비슷하다고 똑같지는 않아요. 특히 이 네 말은 두 회사가 같은 말을 쓰는데 뜻이 달라요. 역할부터 볼게요. AWS의 역할은 권한이 붙은 신분이에요. 사람이나 앱이 그 신분을 잠깐 빌려 써요. GCP의 역할은 권한을 모아 둔 묶음이에요. 그 묶음을 사람이나 앱에 붙여요. 프로젝트는 GCP에서는 모든 자원이 들어가는 기본 단위인데, AWS에서는 새 시작 화면에서 계정 하나를 담는 단위예요. VPC는 AWS에서는 리전 하나 안에, GCP에서는 전 세계에 걸쳐 있어요. 방화벽은 그림이 있어야 이해가 쉬우니 다음 장에서 봐요.")

o = d.page("projscr", "2. 무슨 일을 맡기나요", "GCP 콘솔은 프로젝트부터 골라요")
s = Pic(HERE, "gcp-project", 96, 180, 1160, "GCP · 위쪽의 프로젝트 이름을 누르면 나와요", GCP)
o.append(s.html())
o.append(s.box(2, 4, 196, 789, 230, GCP))
o.append(points(1320, 250, 504, [("한 줄이 프로젝트 하나예요", "서버도 권한도 요금도 프로젝트 안에 들어가요.", INK), ("체크 표시가 지금 보는 곳이에요", "다른 프로젝트의 서버는 이 상태에서 안 보여요.", GCP), ("이름과 ID는 달라요", "명령에는 ID를 적어요.", INK)], 1, 38, 32))
d.save("projscr", o, "방금 표에 나온 프로젝트를 진짜 GCP 콘솔에서 봐요. 콘솔 위쪽의 프로젝트 이름을 누르면 이 목록이 떠요. 유형 칸에 프로젝트라고 적힌 줄이 프로젝트 하나예요. 둘째 줄의 조직은 회사가 프로젝트를 묶는 단위인데, 개인 계정에는 없어요. 서버도, 권한도, 요금도 모두 프로젝트 안에 들어가요. 왼쪽 체크 표시가 지금 보고 있는 프로젝트예요. 오른쪽의 ID는 이름과 달라요. 이름은 겹쳐도 되지만 ID는 전 세계에서 하나뿐이고, gcloud 명령에는 ID를 적어요." + SEEN)

o = d.page("firewall", "2. 무슨 일을 맡기나요", "방화벽을 AWS는 서버에, GCP는 네트워크에 둬요")
for k, (nm, col) in enumerate((("AWS 보안 그룹", AWS), ("GCP 방화벽 규칙", GCP))):
    x = 96 + k * 884
    o.append(p(f"position:absolute;left:{x}px;top:204px;font-size:38px;font-weight:900;color:{col}", nm))
    o.append(region(x, 280, 844, 500, NET, dash=True))
    o.append(p(f"position:absolute;left:{x + 28}px;top:298px;font-size:28px;font-weight:700;color:{NET}", "네트워크"))
    for j, s_ in enumerate(("club-web", "old-test")):
        o.append(node(x + 70 + j * 370, 440, 330, 190, s_, DATA, "서버", fs=40))
o.append(outline(1, 96 + 50, 418, 370, 234, AWS, 8, 24))
o.append(tag(96 + 50, 706, "이 서버에만 들어요", AWS, 1, 34, lead=False))
o.append(outline(2, 980, 280, 844, 500, GCP, 8, 24))
o.append(tag(980 + 70, 706, "정하지 않으면 두 서버 모두에 들어요", GCP, 2, 34, lead=False))
o.append(caption(850, "GCP에서는 태그를 붙여 규칙을 들을 서버를 골라요.", 3, size=34))
d.save("firewall", o, "점선 상자가 네트워크이고 안에 서버가 두 대 있어요. AWS에서 방화벽 역할을 하는 보안 그룹은 서버에 붙여요. club-web에 80번을 여는 보안 그룹을 붙이면 그 서버에만 들어요. old-test는 그대로 막혀 있어요. GCP의 방화벽 규칙은 네트워크에 만들어요. 대상을 정하지 않으면 네트워크 안의 모든 서버가 그 규칙을 들어요. 그래서 GCP에서는 서버에 태그를 붙이고, 규칙에 그 태그를 적어서 대상을 좁혀요. AWS에 익숙한 사람이 GCP에서 80번을 열었다가 다른 서버까지 열리는 일이 이 차이 때문이에요. 3강에서 규칙을 직접 만들어 봐요.")

# =====================================================================================================================
# part 3: 리전과 영역
# =====================================================================================================================
o = d.page("region", "3. 리전과 영역", "서울 리전 안에 영역이 여러 개 있어요")
for k, (nm, code_, zs, col) in enumerate((("AWS", "ap-northeast-2", ("ap-northeast-2a", "ap-northeast-2b", "ap-northeast-2c"), AWS), ("GCP", "asia-northeast3", ("asia-northeast3-a", "asia-northeast3-b", "asia-northeast3-c"), GCP))):
    x = 96 + k * 884
    o.append(region(x, 220, 844, 580, col))
    o.append(p(f"position:absolute;left:{x + 36}px;top:244px;font-size:32px;font-weight:700;color:{SUB}", f"{nm} 서울 리전"))
    o.append(p(f"position:absolute;left:{x + 36}px;top:290px;font-family:{MONO};font-size:46px;font-weight:700;color:{col}", code_))
    o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:{x + 36}px;top:390px;width:772px;display:flex;flex-direction:column;gap:24px">'
             + "".join(f'<div style="height:106px;box-sizing:border-box;border-radius:14px;border:3px solid {NET};background:#FFFFFF;display:flex;align-items:center;padding:0 28px">'
                       f'<p style="font-family:{MONO};font-size:34px;font-weight:700;color:{NET}">{z}</p></div>' for z in zs) + '</div>')
o.append(caption(856, "영역은 전기와 네트워크가 나뉜 데이터센터 묶음이에요. AWS는 가용 영역이라고 불러요.", 2, size=34))
d.save("region", o, "리전은 데이터센터가 모인 지역이에요. 서울은 AWS에서 ap-northeast-2, GCP에서 asia-northeast3이에요. 숫자가 다르니 섞어 쓰지 않게 조심해요. 리전 안에는 영역이 여러 개 있어요. 영역은 전기와 네트워크가 나뉜 데이터센터 묶음이라, 한 영역에 문제가 생겨도 다른 영역은 돌게 만들어 뒀어요. 이름을 보면 리전 이름 끝에 글자가 하나 붙어요. AWS는 바로 붙이고, GCP는 하이픈을 넣고 붙여요. 서버를 켤 때 리전과 영역을 고르게 돼요. AWS에서는 이 영역을 가용 영역이라고 불러요.", part=("p3", "리전과 영역"))

o = d.page("pick", "3. 리전과 영역", "리전은 세 가지를 보고 골라요")
for k, (q_, a_) in enumerate((("손님과 가까운가요", "손님이 한국에 있으면 서울부터 골라요"), ("쓰려는 기능이 그 리전에 있나요", "새 모델은 서울에 늦게 올 때가 있어요"),
                              ("데이터를 한국 안에 둬야 하나요", "그렇다면 다른 두 가지보다 먼저 봐요"))):
    y = 230 + k * 200
    o.append(badge(96, y + 18, k + 1, NET, k + 1, 76))
    o.append(p(f"position:absolute;left:210px;top:{y}px;width:1600px;font-size:52px;font-weight:700;color:{INK}", q_, rise(k + 1) + DIM("pick")))
    o.append(p(f"position:absolute;left:210px;top:{y + 80}px;width:1600px;font-size:38px;color:{SUB}", a_, rise(k + 1) + DIM("pick")))
o.append(tag(96, 850, "AWS의 새 시작 화면은 리전을 못 골라요. 주소가 한국이면 시드니예요", AWS, 4, 34, lead=False))
o.append(tag(96, 915, "GCP의 무료 가상 컴퓨터는 미국 리전에서만 돼요", GCP, 4, 34, lead=False))
d.save("pick", o, "리전을 고를 때는 세 가지를 봐요. 첫째, 손님과 가까운지예요. 멀수록 답이 늦게 와요. 손님이 한국에 있으면 서울부터 골라요. 둘째, 쓰려는 기능이 그 리전에 있는지예요. 같은 회사라도 리전마다 쓸 수 있는 기능이 달라요. 새로 나온 모델은 서울에 없을 때가 있어요. 9강에서 서울과 도쿄에 같은 모델을 불러 보고, 실제로 답하는지 확인해요. 셋째, 데이터를 한국 안에 둬야 하는지예요. 병원이나 관공서 일이라면 이 조건이 가장 먼저예요. 가입 방법도 리전을 가려요. AWS는 새 시작 화면으로 가입하면 리전을 고르는 곳이 없고, 주소가 한국이면 시드니로 정해져요. 서울을 쓰려면 고급 가입을 해요. 2강에서 지출 한도와 함께 다시 봐요. 무료 등급도 리전을 가려요. GCP의 무료 가상 컴퓨터는 미국 리전에서만 돼요.")

o = d.page("wrongregion", "3. 리전과 영역", "만든 서버가 안 보이면 리전부터 확인해요")
o.append(region(96, 250, 800, 500, AWS))
o.append(p(f"position:absolute;left:132px;top:272px;font-family:{MONO};font-size:36px;font-weight:700;color:{AWS}", "ap-northeast-2 (서울)"))
o.append(node(266, 410, 460, 210, "club-web", OK, "여기에 만들었어요", 1, fs=42))
o.append(region(1024, 250, 800, 500, GRAY, dash=True))
o.append(p(f"position:absolute;left:1060px;top:272px;font-family:{MONO};font-size:36px;font-weight:700;color:{GRAY}", "us-east-1 (미국 버지니아 북부)"))
o.append(p(f"position:absolute;left:1024px;top:480px;width:800px;text-align:center;font-size:42px;font-weight:700;color:{RED}", "인스턴스가 없어요", rise(2)))
o.append(tag(1060, 690, "지금 보고 있는 화면", GRAY, 2, 30, lead=False))
o.append(caption(810, "콘솔은 고른 리전의 것만 보여 줘요. GCP에서는 프로젝트도 함께 확인해요.", 3, size=36))
d.save("wrongregion", o, "처음 콘솔을 쓰는 사람이 가장 많이 놀라는 장면이에요. 분명히 서버를 만들었는데 다음 날 보니 목록이 비어 있어요. 지워진 게 아니라 다른 리전을 보고 있는 거예요. AWS 콘솔은 위쪽에서 고른 리전의 서버만 보여 줘요. 서울에 만들고 미국 화면을 보면 비어 있어요. GCP에서는 프로젝트가 기본 단위라, 다른 프로젝트를 보고 있어도 비어 보여요. 이 문제는 요금과도 이어져요. 안 보이는 리전에 켜 둔 서버도 요금은 나가요. 그래서 청구 화면에서 리전별로 나눠 보는 습관이 필요해요. 이 그림은 상황을 설명하려고 그린 거예요.")

o = d.page("regionscr", "3. 리전과 영역", "AWS는 오른쪽 위에서 지금 보는 리전을 확인해요")
s = Pic(HERE, "aws-region", 96, 180, 540, "AWS · 리전 고르는 곳", AWS)
o.append(s.html())
o.append(s.box(1, 8, 353, 306, 380, AWS))
o.append(s.box(2, 8, 295, 306, 322, OK))
o.append(points(740, 270, 1084, [("지금은 시드니를 보고 있어요", "서울에 만든 서버는 이 화면에 나오지 않아요.", AWS), ("서울의 이름은 ap-northeast-2예요", "명령과 설정 파일에는 이 이름을 적어요.", OK),
                                 ("이 칸이 없는 계정도 있어요", "새 시작 화면으로 가입하면 리전이 정해져 있어서 고르는 곳이 안 보여요. 2강에서 다시 봐요.", INK)], 1, 46, 36, 60))
d.save("regionscr", o, "AWS 콘솔에서 리전을 고르는 곳이에요. 오른쪽 위 계정 이름 옆에 있어요. 파란 글씨가 지금 보고 있는 리전이에요. 이 계정은 처음 들어갔을 때 시드니로 되어 있었어요. 여기서 서버 목록을 열면 서울에 만든 서버는 안 나와요. 서울의 이름은 ap-northeast-2예요. 명령을 칠 때는 이 이름을 적어요. 새 시작 화면으로 가입한 계정은 리전이 정해져 있어서 이 칸이 안 보일 수 있어요. 어떤 가입을 고를지는 2강에서 이야기해요." + SEEN)

# =====================================================================================================================
# part 4: 어디까지 맡기나요
# =====================================================================================================================
COLS = [("가상 컴퓨터", "EC2, Compute Engine"), ("컨테이너", "ECS, Cloud Run"), ("함수", "Lambda"), ("완성된 서비스", "Vercel, Supabase")]
LAY = ["건물, 전기, 기계", "운영체제", "실행 환경", "앱", "데이터와 권한"]
MINE = [4, 3, 2, 2]   # how many layers from the bottom are mine
o = d.page("stack", "4. 어디까지 맡기나요", "오른쪽으로 갈수록 클라우드가 더 많이 해 줘요")
for j, l in enumerate(LAY):
    o.append(p(f"position:absolute;left:96px;top:{348 + j * 100}px;width:290px;font-size:30px;font-weight:700;color:{INK}", l))
for k, (n, ex) in enumerate(COLS):
    x = 400 + k * 360
    o.append(p(f"position:absolute;left:{x}px;top:208px;width:340px;text-align:center;font-size:34px;font-weight:700;color:{INK}", n))
    o.append(p(f"position:absolute;left:{x}px;top:262px;width:340px;text-align:center;font-size:24px;color:{SUB}", ex))
    for j in range(5):
        me = j >= 5 - MINE[k]
        word = "내가 해요" if me else "클라우드"
        if k == 3 and j == 3:
            word = "설정만 해요"
        o.append(f'<div{fade(k + 1)} style="position:absolute;left:{x}px;top:{326 + j * 100}px;width:340px;height:86px;border-radius:12px;box-sizing:border-box;'
                 f'background:{ME if me else "#FFFFFF"};border:3px solid {ME if me else LINE};display:flex;align-items:center;justify-content:center">'
                 f'<p style="font-size:28px;font-weight:700;color:{"#FFFFFF" if me else SUB}">{word}</p></div>')
o.append(caption(866, "많이 맡길수록 할 일은 줄고, 고를 수 있는 것도 줄어요.", 5, size=34))
d.save("stack", o, "같은 앱이라도 어디까지 맡길지 고를 수 있어요. 왼쪽 가상 컴퓨터는 건물과 전기, 기계까지만 클라우드가 맡고, 운영체제 업데이트부터는 내 일이에요. 컨테이너로 가면 운영체제와 켜고 끄는 일을 클라우드가 가져가요. 나는 앱과 실행 환경을 이미지로 묶어서 줘요. 함수는 실행 환경까지 맡기고 코드만 줘요. Vercel이나 Supabase처럼 완성된 서비스는 거의 다 맡아 주고, 나는 설정만 해요. 실제로는 Vercel에 내 코드를 올리지만 켜고 돌리는 일은 모두 Vercel이 해요. 이 그림에서 청록색이 줄어드는 만큼 편해지지만, 고칠 수 있는 것도 함께 줄어요. 맨 아래 줄을 한번 보세요.", part=("p4", "어디까지 맡기나요"))

o = d.page("mine", "4. 어디까지 맡기나요", "데이터와 권한은 어느 칸에서나 내 몫이에요")
for k, (what, res) in enumerate((("파일 보관함을 공개로 열었어요", "신청자 명단을 누구나 내려받아요"), ("비밀번호를 GitHub에 올렸어요", "모르는 사람이 내 데이터베이스에 들어와요"), ("모든 권한이 있는 키를 앱에 넣었어요", "키 하나가 새면 계정 전체가 열려요"))):
    y = 230 + k * 195
    o.append(node(96, y, 760, 150, what, ME, None, k + 1, fs=40, attrs=DIM("mine")))
    o.append(arrow(872, y + 70, 996, y + 70, RED, k + 1, 6, 20))
    o.append(p(f"position:absolute;left:1020px;top:{y + 46}px;width:804px;font-size:38px;font-weight:700;color:{RED};word-break:keep-all", res, rise(k + 1) + DELAY(150)))
o.append(caption(850, "클라우드는 기계가 고장 난 일은 책임지지만, 내가 연 문은 닫아 주지 않아요.", 4, size=36))
d.save("mine", o, "앞 장에서 맨 아래 줄은 네 칸이 모두 청록색이었어요. 데이터와 권한은 아무리 많이 맡겨도 내 몫이에요. 실제로 자주 나는 사고 세 가지를 봐요. 파일 보관함을 공개로 열어 두면 신청자 명단을 누구나 내려받을 수 있어요. 비밀번호를 GitHub에 올리면 자동으로 찾아다니는 프로그램이 금방 가져가요. 모든 권한이 있는 키를 앱에 넣어 두면, 그 키 하나가 샜을 때 계정 전체가 열려요. 클라우드 회사는 자기 건물과 기계에는 책임을 지지만, 내가 연 문은 닫아 주지 않아요. 7강에서 보관함을 막는 법을, 8강에서 권한을 작게 나누는 법을 배워요.")

# =====================================================================================================================
# part 5: 이름표 붙이기
# =====================================================================================================================
L5 = [["신청 화면과 API를 컨테이너로 켜요", "ECS Express Mode", "Cloud Run"], ["포스터 사진을 보관해요", "S3", "Cloud Storage"], ["신청자 명단을 PostgreSQL에 저장해요", "RDS", "Cloud SQL"],
      ["데이터베이스 비밀번호를 숨겨요", "Secrets Manager", "Secret Manager"], ["\"회비 얼마예요?\"에 모델이 답해요", "Bedrock", "Gemini platform"]]
o = d.page("labels", "5. 이름표 붙이기", "동아리 신청 서비스에 이름표를 붙여요")
W0, W1, W2 = 780, 474, 474
o.append(table(96, 210, 1728, [("하는 일", W0), ("AWS", W1), ("GCP", W2)], [[r[0], "&#160;", "&#160;"] for r in L5], fs=36, rowh=116))
for r, row in enumerate(L5):
    y = 210 + 104 + r * 116 + 32
    o.append(p(f"position:absolute;left:{96 + W0}px;top:{y}px;font-size:36px;font-weight:700;color:{AWS};white-space:nowrap", row[1], fade(1) + DELAY(r * 60)))
    o.append(p(f"position:absolute;left:{96 + W0 + W1}px;top:{y}px;font-size:36px;font-weight:700;color:{GCP};white-space:nowrap", row[2], fade(2) + DELAY(r * 60)))
d.save("labels", o, "이 과목에서 계속 만들 동아리 신청 서비스예요. 처음에는 왼쪽 칸만 보여요. 오른쪽 두 칸을 종이에 적어 보고 넘겨요. 앞의 표를 보지 않고 몇 개나 적었나요? 신청 화면과 API는 컨테이너로 켜니까 ECS Express Mode와 Cloud Run이에요. 사진은 S3와 Cloud Storage, 명단은 RDS와 Cloud SQL이에요. 비밀번호는 Secrets Manager와 Secret Manager, 모델은 Bedrock과 Gemini platform이에요. 틀렸다면 이름 말고 일을 먼저 떠올렸는지 봐요. 일을 맞게 나눴다면 이름은 표에서 찾으면 돼요.", part=("p5", "이름표 붙이기"))

o = d.page("iamtrap", "5. 이름표 붙이기", "\"운영진만 명단을 보게 해요\"는 IAM의 일이 아니에요")
for k, (nm, who, what, col, tail) in enumerate((("IAM", "개발자와 앱", "서버, 보관함, 비밀 값을 다뤄요", NET, "클라우드 문을 지켜요"), ("앱의 로그인", "서비스의 손님과 운영진", "신청하고 명단을 봐요", ME, "앱 안의 문을 지켜요"))):
    x = 96 + k * 884
    o.append(p(f"position:absolute;left:{x}px;top:216px;font-size:48px;font-weight:900;color:{col}", nm, rise(k + 1)))
    o.append(node(x, 310, 844, 170, who, col, None, k + 1, fs=46))
    o.append(arrow(x + 422, 494, x + 422, 584, col, k + 1, 6, 20))
    o.append(node(x, 598, 844, 190, what, col, tail, k + 1, fs=38))
o.append(caption(850, "손님이 만 명이어도 IAM 사용자를 만 명 만들지 않아요. FastAPI 13강의 로그인이 이 일을 해요.", 3, size=32))
d.save("iamtrap", o, "이름표 문제에 일부러 뺀 줄이 하나 있어요. 운영진만 명단을 보게 해요예요. 권한 이야기라 IAM이라고 답하기 쉬운데, 아니에요. IAM은 클라우드의 자원을 다루는 사람과 앱의 권한이에요. 누가 서버를 켜고, 어떤 앱이 비밀 값을 읽는지를 정해요. 서비스에 가입한 손님이 무엇을 볼 수 있는지는 앱이 정해요. FastAPI 13강에서 만든 로그인과 역할이 그 일을 해요. 손님이 만 명이라고 IAM 사용자를 만 명 만들지 않아요. 두 문은 자리가 달라요. 클라우드 바깥 문과 앱 안쪽 문이에요.")

o = d.page("renamed", "5. 이름표 붙이기", "2026년에도 이름은 계속 바뀌었어요")
RN = [["Vertex AI", "Gemini platform", "중간에 Gemini Enterprise Agent Platform이었어요"], ["Agent Engine", "Agent runtime", "블로그 글에는 옛 이름이 남아 있어요"],
      ["Agents for Amazon Bedrock", "Bedrock Agents Classic", "새 고객은 못 써요"], ["AWS App Runner", "ECS Express Mode를 권해요", "새 고객은 못 써요"]]
o.append(table(96, 220, 1728, [("예전 이름", 560), ("지금", 560), ("알아 둘 것", 608)], RN, fs=34, rowh=128,
               colors={(0, 1): GCP, (1, 1): GCP, (2, 1): AWS, (3, 1): AWS}, attrs=STAGGER(1, 80)))
o.append(caption(890, "이름만 바뀐 것도 있고, 새 고객을 안 받는 것도 있어요.", 2, size=36))
d.save("renamed", o, "블로그에서 Vertex AI의 Agent Engine에 배포했다는 글을 보고 콘솔을 열었더니 그 이름이 없어요. 구글이 2026년에 이름을 두 번 바꿨기 때문이에요. Vertex AI는 Gemini Enterprise Agent Platform을 거쳐 Gemini platform이 됐고, Agent Engine은 Agent runtime이 됐어요. AWS도 마찬가지예요. Agents for Amazon Bedrock은 Bedrock Agents Classic이라는 이름으로 남아서 새 고객을 받지 않고, App Runner도 새 고객을 받지 않아요. AWS는 대신 ECS Express Mode를 권해요. 이 표는 2026년 12월 28일에 공식 문서에서 확인했어요. 여러분이 볼 때는 또 바뀌었을 수 있어요. 그래서 다음 장의 순서가 필요해요.")

o = d.page("find", "5. 이름표 붙이기", "처음 보는 이름은 이 순서로 확인해요")
for k, (h_, s_, col) in enumerate((("무슨 일을 맡기는지 한 문장으로 적어요", "\"에이전트를 올려 두고 실행해 주는 곳\"", ME), ("구글의 비교표에서 짝을 찾아요", "AWS, Azure, GCP 이름이 나란히 있어요", GCP),
                                   ("공식 문서 맨 위의 알림을 읽어요", "\"새 고객을 받지 않아요\", \"이름이 바뀌었어요\"가 있는지 봐요", RED))):
    y = 230 + k * 200
    o.append(badge(96, y + 18, k + 1, col, k + 1, 76))
    o.append(p(f"position:absolute;left:210px;top:{y}px;width:1600px;font-size:52px;font-weight:700;color:{INK}", h_, rise(k + 1) + DIM("find")))
    o.append(p(f"position:absolute;left:210px;top:{y + 80}px;width:1600px;font-size:38px;color:{SUB}", s_, rise(k + 1) + DIM("find")))
o.append(caption(870, "에이전트에게 물어봤더라도 세 번째는 사람이 해요. 모델은 배운 때까지의 이름만 알아요.", 4, size=34, color=AGENT))
d.save("find", o, "처음 보는 서비스 이름을 만나면 이 순서로 해요. 먼저 무슨 일을 맡기는 곳인지 한 문장으로 적어요. 문장을 적을 수 없으면 아직 문서를 덜 읽은 거예요. 다음으로 구글의 비교표에서 짝을 찾아요. AWS, Azure, GCP 이름이 한 줄에 있어서 이미 아는 이름과 견줄 수 있어요. 마지막으로 공식 문서 맨 위를 봐요. 새 고객을 받지 않거나 이름이 바뀌었으면 거기에 적혀 있어요. 에이전트에게 물어보면 앞의 두 가지는 잘해 줄 때가 많아요. 하지만 세 번째는 꼭 사람이 해요. 모델은 배운 때까지의 이름만 알아서, 없어진 서비스를 자신 있게 권하기도 해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["콘솔에 만든 자원이 안 보여요", "다른 리전이나 다른 프로젝트를 보고 있어요", "화면 위쪽의 리전(AWS)과 프로젝트(GCP)를 확인해요"],
           ["글에 나온 서비스가 콘솔에 없어요", "이름이 바뀌었거나 새 고객을 안 받아요", "공식 문서에서 지금 이름을 찾아요"],
           ["원하는 모델이나 사양이 목록에 없어요", "그 리전에 아직 없어요", "지원 리전 표를 보고 리전을 바꿀지 정해요"]],
          "명령이 없는 강의라 오류 메시지 대신 증상을 모았어요. 첫 줄이 가장 흔해요. 만든 것이 사라졌다고 다시 만들면 안 보이는 리전의 것까지 두 배로 요금이 나가니, 만들기 전에 리전과 프로젝트부터 확인해요. 둘째 줄은 이름이 바뀐 경우이고, 셋째 줄은 서울에 아직 없는 기능을 찾을 때 만나요.",
          cols=(("메시지·증상", 600), ("원인", 560), ("해결", 568)), fs=28, rowh=150)
d.recap([("서버를 통째로 빌릴 때", "EC2 = Compute Engine", "3강", ME), ("앱만 주고 싶을 때", "ECS = Cloud Run", "6강", ME), ("파일을 둘 때", "S3 = Cloud Storage", "7강", ME),
         ("자원을 다룰 사람을 정할 때", "IAM = IAM", "8강. 손님의 로그인은 앱이 해요", NET), ("모델을 빌릴 때", "Bedrock = Gemini platform", "9강", ME), ("이름을 못 찾을 때", "일, 비교표, 공식 문서", "이 순서로, 마지막은 사람이", OK)],
        "다음 강의에서는 계정을 만들기 전에, 요금이 새는 다섯 곳을 가상의 청구서에서 찾아요.",
        "오늘 배운 짝을 다시 봐요. 왼쪽 칸을 보고 가운데 이름을 말할 수 있으면 충분해요. IAM은 이름이 같지만 역할이라는 말의 뜻이 달랐어요. 이름을 못 찾을 때는 일을 적고, 비교표를 보고, 공식 문서를 읽어요. 다음 강의에서는 아직 계정을 만들지 않아요. 먼저 요금이 어디서 새는지 가상의 청구서로 배워요.")
d.cheatsheet("이름 짝과 자리 낱말",
             ("AWS와 GCP의 짝", ME, [("컴퓨터", "EC2 · Compute Engine"), ("컨테이너", "ECS Express Mode · Cloud Run"), ("함수", "Lambda · Cloud Run functions"), ("파일", "S3 · Cloud Storage"),
                                ("PostgreSQL", "RDS, Aurora · Cloud SQL, AlloyDB"), ("비밀 값", "Secrets Manager · Secret Manager"), ("모델", "Bedrock · Gemini platform"), ("에이전트", "Bedrock AgentCore · Agent runtime")]),
             ("낱말", NET, [("리전", "데이터센터가 모인 지역"), ("영역", "전기와 네트워크가 나뉜 묶음"), ("서울 (AWS)", "ap-northeast-2"), ("서울 (GCP)", "asia-northeast3"),
                          ("IAM", "자원을 다루는 사람과 앱의 권한"), ("역할 (AWS)", "잠깐 빌려 쓰는 신분"), ("역할 (GCP)", "붙여 주는 권한 묶음"), ("내 몫", "데이터와 권한은 늘 내가")]),
             "왼쪽은 AWS와 GCP의 짝이고 앞이 AWS, 뒤가 GCP예요. 오른쪽은 자리와 권한에 쓰는 낱말이에요. 이 장만 인쇄해 두고 3강부터 옆에 놓고 봐요.", kw=(220, 260))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "used"), ("Cloud", BL, "무슨 일을 맡기나요", "jobs1", "firewall"), ("Search", NET, "리전과 영역", "region", "regionscr"),
         ("Settings", ME, "어디까지 맡기나요", "stack", "mine"), ("Key", OK, "이름표 붙이기", "labels", "find")]
WANT = ["cover", "toc", "hook", "laptop", "used", "jobs1", "jobs2", "friends", "projscr", "firewall", "region", "pick", "wrongregion", "regionscr", "stack", "mine",
        "labels", "iamtrap", "renamed", "find", "trouble", "recap", "cheatsheet"]
page = d.finish(WANT, PARTS, "1파트에서는 두 사람이 다른 이름으로 같은 일을 한 글을 읽고, 왜 컴퓨터를 빌리는지 봐요. 2파트는 맡기는 일 아홉 가지에 두 회사의 이름을 붙이고, 뜻이 다른 말 네 가지를 짚어요. 3파트는 리전과 영역, 4파트는 어디까지 맡기고 무엇이 내 몫인지예요. 5파트에서는 동아리 신청 서비스에 직접 이름표를 붙이고, 없어진 이름을 만났을 때 확인하는 순서를 배워요.")
