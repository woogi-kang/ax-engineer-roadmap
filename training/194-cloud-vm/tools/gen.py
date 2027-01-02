"""Generates every slide of "가상 컴퓨터 빌리기" (AWS와 GCP 3강) and slides/deck.json.

Story: a server was stopped, and a disk and an address are still being rented. Part 1 shows that and the five things to
choose. Part 2 points the real aws command at a fake AWS on this computer and starts a server. Part 3 opens port 80 and
attaches an address that does not change. Part 4 stops and terminates the server and finds what is left. Part 5 puts the
gcloud commands next to the aws ones. Part 6 lets an agent only look, and a person checks its answer.

Real output: tools/demo.sh (tools/out/194-01..12.txt), AWS CLI 2.44.8 against motoserver/moto (5.2.7 dev) on 2026-12-28;
194-20-agent.txt is a run of Claude Code with qwen3 4B on the same day. The gcloud commands were read in the documents and
not run. The border line and the title that --output table draws are cut from 194-02 and 194-04.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: one terminal, one table or one diagram
2. labels sit on the thing (the state in the output, the port on the door)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks: AWS orange, GCP blue, my computer teal, network and addresses purple, running and
   correct green, what keeps charging red, agent magenta, disks and data slate
5. a comparison changes one thing (the same three commands after stop and after terminate)
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "가상 컴퓨터 빌리기", 3)
O = lambda k: rows_of(read_out(HERE, k))  # noqa: E731
RUNN = " 출력은 2026년 12월 28일에 AWS CLI 2.44.8로 흉내 AWS에서 실제로 받은 결과예요. 번호는 켤 때마다 달라요."
VM = "i-8e0aeb66a734b4cd0"
IP = "127.48.49.125"


def grid(rows):
    """Drops the title box that --output table draws around the rows."""
    return [r for r in rows if not (r[1].startswith("---") or "Describe" in r[1] and r[0] != "cmd")]


def node(x, y, w, h, title, col, sub=None, order=None, fs=36, attrs="", fill="#FFFFFF", sfs=28):
    if sw(title, fs, True) > w - 24 or (sub and sw(sub, sfs) > w - 24):
        warn("node", f"'{title}' may not fit {w}px")
    s = (f'<div{rise(order)}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};'
         f'border:4px solid {col};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:10px;padding:0 10px">'
         + p(f"font-size:{fs}px;font-weight:700;line-height:1.3;color:{col};white-space:nowrap", e(title)))
    if sub:
        s += p(f"font-size:{sfs}px;line-height:1.35;color:{SUB};white-space:nowrap", e(sub))
    return s + '</div>'


def term(rows, y, fs, title, sid, keep=(), x=96, w=1728):
    return Term(x, y, w, flow(rows, w, fs, keep), fs=fs, title=title, sid=sid)


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (n, c_, s_) in enumerate((("켜기", "#7EE787", "run-instances"), ("끄기", "#F2B66D", "stop-instances"), ("지우기", "#FF8A80", "terminate-instances"))):
    y = 290 + k * 160
    art.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:1100px;top:{y}px;width:690px;height:124px;box-sizing:border-box;border-radius:14px;border:3px solid {c_};'
               f'background:#252C3A;display:flex;align-items:center;gap:28px;padding:0 32px"><p style="width:140px;font-size:38px;font-weight:700;color:{c_}">{n}</p>'
               f'<p style="font-family:{MONO};font-size:32px;color:#F6F5F1">{s_}</p></div>')
d.cover(["가상 컴퓨터", "빌리기"], ["컴퓨터 한 대를 켜고, 문을 열고,", "남는 것 없이 돌려줘요"], art,
        "3강부터는 명령을 직접 쳐요. 오늘은 클라우드에서 컴퓨터 한 대를 빌려 봐요. AWS는 이 컴퓨터를 EC2 인스턴스라 부르고, GCP는 Compute Engine VM이라 불러요. 켜고, 방화벽을 열고, 바뀌지 않는 주소를 붙이고, 끄고, 지워요. 오른쪽의 끄기와 지우기가 어떻게 다른지가 오늘 가장 중요한 부분이에요. 내 컴퓨터에 켠 흉내 AWS를 쓰니 계정도 카드도 필요 없어요. 흉내 서버라서 접속은 못 해요. 접속은 4강에서 해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
S9 = O("194-09")
o = d.page("hook", "1. 들어가기", "서버를 껐는데 두 가지가 남았어요")
t = term(S9, 200, 35, "터미널 · 서버를 끄고 디스크와 주소를 조회했어요", "hook")
o.append(t.html())
o.append(t.mark(1, None, "stopping", OK, alpha=0.39))
o.append(t.box(2, None, "vol-e11e79db83fb094ed", ERR))
o.append(t.box(2, None, IP, ERR))
o.append(caption(200 + t.h + 50, "컴퓨터 값은 멈췄지만 디스크 8GB와 주소 하나는 계속 빌리고 있어요.", 3, size=40))
d.save("hook", o, "오늘 배울 명령을 먼저 결과부터 봐요. 첫 명령으로 서버를 껐어요. stopping, 끄는 중이라고 나와요. 이제 요금이 안 나갈까요? 디스크를 조회했더니 8기가바이트짜리 디스크가 아직 쓰는 중이라고 나와요. 주소를 조회했더니 공인 IP도 하나 남아 있어요. 2강에서 본 새는 돈이 바로 이거예요. 명령은 지금 이해하지 못해도 괜찮아요. 오늘 하나씩 쳐 보고, 마지막에는 아무것도 안 남을 때까지 돌려줘요." + RUNN, part=("p1", "들어가기"))

FIVE = [["크기(CPU와 메모리)", "인스턴스 유형 t3.micro", "머신 유형 e2-micro"], ["시작할 운영체제", "AMI", "이미지"], ["디스크", "EBS 볼륨", "Persistent Disk, Hyperdisk"],
        ["방화벽", "보안 그룹", "VPC 방화벽 규칙"], ["바뀌지 않는 주소", "탄력적 IP", "고정 외부 IP"]]
o = d.page("choose", "1. 들어가기", "컴퓨터를 켤 때 고를 것은 다섯 가지예요")
o.append(pairs(96, 210, 1728, FIVE, 1, "고를 것", 38, 122, 0.3))
o.append(why("두 회사의 만들기 화면이 달라 보여도 같은 다섯 칸을 채우는 일이에요", 2))
d.save("choose", o, "컴퓨터를 켤 때 고르는 것은 다섯 가지예요. 크기는 CPU와 메모리를 얼마나 쓸지예요. AWS는 인스턴스 유형, GCP는 머신 유형이라고 해요. 시작할 운영체제는 디스크에 미리 깔려 있을 리눅스예요. AWS는 AMI, GCP는 이미지라고 해요. 디스크는 파일을 담는 곳이고, 방화벽은 밖에서 들어오는 요청 가운데 무엇을 받을지예요. 마지막은 바뀌지 않는 주소예요. 따로 붙이지 않으면 서버를 껐다 켤 때 주소가 바뀔 수 있어요. 두 회사의 만들기 화면은 많이 달라 보이지만, 결국 이 다섯 칸을 채워요. 이름은 표에서 찾으면 돼요.")

o = d.page("launchscr", "1. 들어가기", "만들기 화면은 고른 것을 옆에 모아 보여 줘요")
s = Pic(HERE, "aws-summary", 96, 180, 720, "AWS · Launch an instance", AWS)
g = Pic(HERE, "gcp-price", 860, 180, 560, "GCP · 인스턴스 만들기", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 10, 209, 235, 252, AWS))
o.append(g.box(2, 6, 34, 160, 86, ERR))
o.append(points(1466, 250, 358, [("AWS는 t3.micro", "주소를 뺀 네 칸이 보여요. 디스크는 8GB예요.", AWS), ("GCP는 e2-medium", "vCPU 2개, 메모리 4GB예요. 한 달 25.46달러예요.", ERR)], 1, 36, 32, 60))
o.append(caption(905, "GCP 화면의 처음 리전은 아이오와예요. 만들기 전에 리전과 크기부터 바꿔요.", 3, size=36))
d.save("launchscr", o, "방금 배운 다섯 칸을 진짜 콘솔에서 찾아봐요. 왼쪽은 AWS에서 서버를 만들 때 오른쪽에 뜨는 요약이에요. 이미지, 인스턴스 유형, 방화벽, 디스크가 차례로 보여요. 바뀌지 않는 주소는 여기에 없어요. 필요하면 따로 빌려요. 오른쪽은 GCP의 예상 가격이에요. GCP는 처음에 e2-medium이 골라져 있어요. 표에서 본 e2-micro보다 커서 한 달 내내 켜면 25.46달러예요. 리전도 아이오와로 되어 있어요. 그대로 만들면 생각보다 크고 먼 서버가 켜지니 리전과 크기부터 바꿔요. 이 화면은 만들기를 누르기 전이라 요금이 안 나가요." + SEEN)

# =====================================================================================================================
# part 2: 흉내 AWS에서 켜기
# =====================================================================================================================
o = d.page("fake", "2. 흉내 AWS에서 켜기", "진짜 aws 명령이 내 컴퓨터의 흉내 AWS로 가요")
o.append(node(96, 230, 420, 200, "aws 명령", ME, "진짜 프로그램이에요", fs=44))
o.append(node(1130, 230, 694, 200, "흉내 AWS (Moto)", ME, "내 컴퓨터의 컨테이너, 요금 없음", 1, fs=44))
o.append(arrow(530, 330, 1112, 330, ME, 1, 7, 22, wipe=True))
o.append(label(820, 330, "localhost:5055", ME, 1, 30))
o.append(node(1130, 480, 694, 130, "진짜 AWS", GRAY, None, fs=40))
o.append(arrow(420, 440, 1112, 545, GRAY, 2, 4, 16, dash=True))
o.append(label(790, 497, "가지 않아요", GRAY, 2, 30, mono=False))
t = Term(96, 660, 1728, O("194-01"), fs=30, title="터미널", sid="fake")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(4, None, "endpoint_url = http://localhost:5055", ME))
o.append(t.tag(4, 1, "이 이름표를 고른 동안만", ME, size=28))
d.save("fake", o, "실습 준비예요. docker compose up으로 흉내 AWS를 켜면 내 컴퓨터의 5055번에서 AWS처럼 답하는 서버가 떠요. 이름은 Moto예요. aws 명령은 진짜 AWS가 만든 프로그램 그대로 써요. 설정 파일에 lab이라는 이름표를 만들고, 그 안에 endpoint_url을 적었어요. 이 줄 때문에 명령이 진짜 AWS가 아니라 내 컴퓨터로 가요. 터미널에서 export AWS_PROFILE=lab을 치면 그 터미널에서는 계속 이 이름표를 써요. 새 터미널을 열면 다시 쳐야 해요. 이미 AWS 계정이 있는 사람은 특히 이 줄을 빼먹지 않아요. 키는 아무 글자나 괜찮아요." + RUNN, part=("p2", "흉내 AWS에서 켜기"))

o = d.page("ami", "2. 흉내 AWS에서 켜기", "먼저 시작할 운영체제 이미지를 찾아요")
rows = grid(O("194-02"))
t = term(rows, 200, 30, "터미널", "ami", ["--owners amazon", "--filters 'Name=name,Values=al2023-ami-2023*x86_64'", "--query 'Images[].[ImageId,Name]'"])
o.append(t.html())
o.append(t.mark(1, None, "al2023-ami-2023*x86_64", PUR))
o.append(t.mark(2, None, "ami-03104fb5221da4a51", AWS, alpha=0.39))
y = 200 + t.h + 50
o.append(note(96, y, 1728, f'<b style="color:{PUR}">--filters</b> 이름이 이 모양인 것만 &#160;·&#160; <b>--owners amazon</b> 아마존이 올린 것만 &#160;·&#160; <b style="color:{INK}">--query</b> 여러 칸 가운데 볼 칸만', INK, 36, rise(1)))
o.append(caption(y + 80, "이 번호가 켤 때 쓸 운영체제예요. al2023은 Amazon Linux 2023이에요.", 2, size=36))
d.save("ami", o, "서버를 켜려면 어떤 운영체제로 시작할지 정해야 해요. AWS에서는 그 이미지를 AMI라고 불러요. describe-images로 찾는데, 그냥 치면 천 개가 넘게 나와요. owners amazon은 아마존이 올린 것만 보겠다는 뜻이에요. 빼면 누군가 비슷한 이름으로 올린 이미지가 섞일 수 있어요. filters로 이름이 al2023으로 시작하는 것만 고르고, query로 번호와 이름 두 칸만 봐요. AWS 명령은 거의 모두 이 두 옵션을 써요. filters는 줄을 고르고 query는 칸을 골라요. 세 개가 나왔는데 리눅스 커널 버전이 달라요. 첫 번째 번호를 써요. 표의 위쪽 제목 줄은 자리가 모자라 뺐어요." + RUNN)

o = d.page("run", "2. 흉내 AWS에서 켜기", "run-instances로 켜고 describe-instances로 확인해요")
rows = O("194-03") + grid(O("194-04"))
t = term(rows, 200, 30, "터미널", "run", ["--image-id ami-03104fb5221da4a51", "--instance-type t3.micro", "'ResourceType=instance,Tags=[{Key=Name,Value=club-web}]'", "--output text", "--output table", "--query 'Instances[0].[InstanceId,State.Name]'"])
o.append(t.html())
o.append(t.mark(1, None, "ami-03104fb5221da4a51", AWS, alpha=0.39))
o.append(t.mark(1, None, "t3.micro", AWS, alpha=0.39))
o.append(t.mark(1, None, "Value=club-web", AWS, alpha=0.39))
o.append(t.mark(2, None, "pending", OR, alpha=0.39))
o.append(t.tag(2, t.find("pending"), "켜는 중", OR, size=30))
o.append(t.mark(3, None, "running", OK, alpha=0.39))
o.append(t.tag(3, t.find("running"), "켜졌어요", OK, size=30))
o.append(caption(200 + t.h + 50, "i-로 시작하는 번호가 이 서버의 이름표예요. 앞으로 모든 명령에 이 번호를 써요.", 4, size=36))
d.save("run", o, "run-instances로 서버를 켜요. 방금 찾은 이미지 번호, 크기, 그리고 이름을 줬어요. 이름은 태그로 붙여요. 2강에서 이름 없음으로 나온 자원이 왜 문제였는지 기억나죠. 답으로 서버 번호와 pending이 왔어요. 켜는 중이라는 뜻이에요. describe-instances로 다시 보면 running, 켜졌고 공인 IP도 생겼어요. 클라우드 명령은 이렇게 부탁과 확인이 따로예요. 켜 달라고 부탁한 답이 켜졌다는 뜻은 아니에요. 화면의 번호는 여러분 화면에 나온 것으로 바꿔 쳐요. 책에 있는 번호를 그대로 치면 그런 서버가 없다는 오류가 나요." + RUNN)

# =====================================================================================================================
# part 3: 방화벽과 주소
# =====================================================================================================================
o = d.page("door", "3. 방화벽과 주소", "새 보안 그룹은 밖에서 들어오는 요청을 모두 막아요")
o.append(node(1230, 300, 594, 400, "club-web", DATA, "서버", fs=52, sfs=32))
for k, (pt, wt, op) in enumerate((("80", "웹 화면", True), ("22", "서버에 들어가기", False), ("5432", "데이터베이스", False))):
    y = 250 + k * 180
    col = OK if op else RED
    o.append(p(f"position:absolute;left:96px;top:{y + 4}px;{'font-family:' + MONO};font-size:64px;font-weight:700;color:{INK}", pt))
    o.append(p(f"position:absolute;left:300px;top:{y + 20}px;font-size:38px;color:{SUB}", wt))
    o.append(arrow(700, y + 50, 1060, y + 50, RED, 1, 6, 20))
    o.append(p(f"position:absolute;left:1086px;top:{y + 8}px;font-size:56px;font-weight:900;color:{RED}", "✕", fade(1)))
    if op:
        o.append(f'<div{fade(2)} style="position:absolute;left:690px;top:{y}px;width:460px;height:100px;background:{GROUND}"></div>')
        o.append(arrow(700, y + 50, 1212, 390, OK, 2, 9, 26))
        o.append(label(930, y - 4, "누구나", OK, 2, 34, mono=False))
o.append(caption(820, "웹 화면의 80번만 누구에게나 열어요. 22번과 5432번은 이렇게 열면 안 돼요.", 3, size=38))
d.save("door", o, "서버가 켜졌지만 아직 아무도 못 들어와요. 새로 만든 보안 그룹은 밖에서 들어오는 요청을 모두 막아요. 포트는 서버의 문 번호예요. 80번은 웹 화면, 22번은 서버에 들어가 명령을 치는 문, 5432번은 PostgreSQL의 문이에요. 신청 페이지는 누구나 봐야 하니 80번은 누구에게나 열어요. 하지만 22번이나 5432번을 누구에게나 열면 전 세계에서 비밀번호를 맞혀 보러 와요. 열린 22번을 찾아다니는 프로그램이 인터넷에 많아요. 22번을 안전하게 여는 방법은 4강에서 따로 배워요.", part=("p3", "방화벽과 주소"))

o = d.page("sg", "3. 방화벽과 주소", "0.0.0.0/0은 누구나라는 뜻이에요")
rows = O("194-05") + O("194-06")
t = term(rows, 200, 30, "터미널", "sg", ["--group-name club-web", "--description 'club web'", "--group-id sg-c3d88ae1a0a024459", "--query 'SecurityGroups[0].IpPermissions[].[FromPort,IpRanges[0].CidrIp]'", "--output text", "--port 80", "--cidr 0.0.0.0/0", "--groups sg-c3d88ae1a0a024459", "--query Return"])
o.append(t.html())
o.append(t.mark(1, t.find("sg-c3d88ae1a0a024459"), "sg-c3d88ae1a0a024459", AWS, alpha=0.39))
o.append(t.tag(1, t.find("sg-c3d88ae1a0a024459"), "새 보안 그룹의 번호", AWS))
o.append(t.mark(2, None, "--port 80", OK, alpha=0.39))
o.append(t.mark(2, None, "--cidr 0.0.0.0/0", ERR, alpha=0.39))
i80 = next(i for i, r in enumerate(t.rows) if r[1].startswith("80"))
o.append(t.rows_band(3, i80, i80, OK, 0.4))
o.append(t.tag(3, i80, "80번을 누구에게나", OK))
im = t.find("modify-instance-attribute")
o.append(t.mark(4, im, "modify-instance-attribute", AWS, alpha=0.39))
o.append(caption(200 + t.h + 40, "만들고, 규칙을 더하고, 마지막 명령으로 서버에 붙여요. 붙이지 않으면 아무 일도 안 일어나요.", 4, size=34))
d.save("sg", o, "보안 그룹은 세 단계예요. 첫 명령으로 빈 보안 그룹을 만들면 sg로 시작하는 번호가 나와요. 둘째 명령으로 들어오는 규칙을 하나 더해요. 프로토콜은 tcp, 포트는 80, cidr은 0.0.0.0/0이에요. cidr은 어느 주소에서 오는 요청을 받을지 적는 칸이고, 0.0.0.0/0은 모든 주소라는 뜻이에요. 셋째 명령으로 규칙이 들어갔는지 확인해요. 마지막 명령이 중요해요. 만든 보안 그룹을 서버에 붙여요. AWS에서 방화벽은 서버에 붙이는 것이라고 했죠. 규칙만 만들고 붙이지 않으면 문은 계속 닫혀 있어요. 마지막 명령은 성공하면 아무것도 나오지 않아요." + RUNN)

o = d.page("sgscr", "3. 방화벽과 주소", "새 보안 그룹은 들어오는 규칙이 비어 있어요")
s = Pic(HERE, "aws-sg", 96, 180, 1460, "AWS · Create security group", AWS)
o.append(s.html())
o.append(s.box(1, 12, 18, 300, 100, OK))
o.append(s.box(2, 797, 316, 912, 345, NET))
o.append(caption(858, "들어오는 문은 Add rule로 하나씩 더하고, 나가는 문은 처음부터 모두 열려 있어요.", 2, size=36))
d.save("sgscr", o, "같은 일을 콘솔에서 하면 이 화면이에요. 위쪽 Inbound rules가 들어오는 규칙인데 하나도 없다고 나와요. 그래서 새 보안 그룹을 붙인 서버에는 아무도 못 들어와요. Add rule을 누르면 방금 명령으로 넣은 포트와 주소 범위를 고르는 칸이 생겨요. 아래쪽 Outbound rules는 서버가 밖으로 나가는 규칙이에요. 이건 처음부터 0.0.0.0/0으로 모두 열려 있어요. 서버가 업데이트를 내려받으려면 필요하니까요." + SEEN)

o = d.page("eip", "3. 방화벽과 주소", "탄력적 IP를 붙이면 서버 주소가 그 주소로 바뀌어요")
rows = O("194-07") + grid(O("194-08"))
t = term(rows, 200, 30, "터미널", "eip", ["--query '[PublicIp,AllocationId]'", "--allocation-id eipalloc-04ac4bc2acde19509", "--query AssociationId", "--output text", "--output table"])
o.append(t.html())
o.append(t.mark(1, None, IP, NET, alpha=0.39))
o.append(t.tag(1, t.find(IP), "빌린 주소와 그 번호", NET))
o.append(t.mark(2, None, "associate-address", AWS, alpha=0.39))
o.append(t.box(3, t.find(IP, 1), IP, NET))
o.append(caption(200 + t.h + 46, "켤 때 받은 54.214.197.47은 사라졌어요. 이제 서버를 껐다 켜도 주소가 그대로예요.", 4, size=36))
d.save("eip", o, "켤 때 받은 공인 IP는 서버를 껐다 켜면 바뀔 수 있어요. 도메인을 연결했거나 친구에게 주소를 알려 줬다면 곤란하죠. 그래서 바뀌지 않는 주소를 따로 빌려요. allocate-address가 빌리는 명령이에요. 앞이 주소, 뒤가 그 주소의 번호예요. associate-address로 서버에 붙이고 다시 조회하면 서버의 주소가 방금 빌린 것으로 바뀌어 있어요. 흉내 서버라서 127로 시작하는 주소를 줬어요. 진짜 AWS에서는 다른 주소가 나와요. 이 주소는 서버와 따로 빌린 것이라, 돌려주는 것도 따로 해야 해요. 다음 파트에서 확인해요." + RUNN)

# =====================================================================================================================
# part 4: 끄기와 지우기
# =====================================================================================================================
o = d.page("term", "4. 끄기와 지우기", "지웠더니 디스크는 같이 없어지고 주소는 남았어요")
t = term(O("194-10"), 200, 35, "터미널 · 서버를 지우고 다시 조회했어요", "term")
o.append(t.html())
o.append(t.mark(1, None, "terminate-instances", ERR, alpha=0.39))
iv = t.find("describe-volumes")
o.append(t.rows_band(2, iv, next(i for i in range(iv + 1, len(t.rows)) if t.rows[i][0] == "cmd") - 1, OK, 0.22))
o.append(t.box(3, None, IP, ERR))
o.append(t.tag(3, t.find(IP), "아직 빌리고 있어요", ERR, size=30))
o.append(caption(200 + t.h + 50, "디스크 명령 아래에 아무것도 없으면 남은 디스크가 없다는 뜻이에요.", 2, color=OK, size=38))
d.save("term", o, "이번에는 지워요. terminate-instances예요. 끄기와 달리 컴퓨터를 돌려주는 명령이라 되돌릴 수 없어요. 답은 shutting-down이에요. 첫 장과 똑같은 조회 명령 두 개를 쳤어요. 디스크 명령은 아무것도 돌려주지 않았어요. 서버를 켤 때 같이 만든 디스크는 기본 설정에서 함께 지워져요. 그런데 주소는 그대로 남아 있어요. 따로 빌린 것이니까요. 서버를 지웠다고 끝내면 이 주소 값이 달마다 나가요. AWS 콘솔의 인스턴스 목록만 보면 비어 있어서 더 놓치기 쉬워요." + RUNN, part=("p4", "끄기와 지우기"))

LEFT_ = [["컴퓨터", "요금이 멈춰요", "없어져요"], ["처음 디스크", "요금이 나가요", "기본 설정에서는 같이 지워져요"], ["따로 붙인 디스크", "요금이 나가요", "남아요"], ["고정 IP", "요금이 나가요", "남아요"]]
o = d.page("left", "4. 끄기와 지우기", "지워도 남는 것은 따로 붙인 디스크와 고정 IP예요")
o.append(table(96, 220, 1728, [("자원", 520), ("끄면", 560), ("지우면", 648)], LEFT_, fs=42, rowh=138, attrs=STAGGER(1, 90),
               colors={(0, 1): OK, (0, 2): OK, (1, 1): ERR, (1, 2): OK, (2, 1): ERR, (3, 1): ERR, (2, 2): ERR, (3, 2): ERR}))
o.append(caption(934, "두 회사 모두 그래요. 빌린 순서대로 하나씩 돌려줘요.", 2, size=38))
d.save("left", o, "끄기와 지우기를 표로 정리했어요. 끄면 컴퓨터 요금만 멈추고 나머지 세 줄은 계속 나가요. 지우면 컴퓨터와 처음 디스크는 없어져요. 처음 디스크는 설정을 바꾸면 남기도 하니 꼭 확인해요. 따로 붙인 디스크와 고정 IP는 서버를 지워도 남아요. 따로 빌렸으니 따로 돌려줘야 해요. 며칠 쉬었다가 다시 쓸 서버라면 끄고, 다 쓴 서버라면 지워요. AWS와 GCP 모두 이 표대로예요. 공식 문서로 2026년 12월 28일에 확인했어요.")

o = d.page("release", "4. 끄기와 지우기", "주소까지 돌려주고, 비었는지 다시 조회해요")
t = term(O("194-11"), 210, 35, "터미널", "release", ["--allocation-id eipalloc-04ac4bc2acde19509"])
o.append(t.html())
o.append(t.mark(1, None, "release-address", AWS, alpha=0.39))
o.append(p(f"position:absolute;left:96px;top:{210 + t.h + 60}px;width:1728px;font-size:64px;font-weight:900;color:{OK}", "아무것도 안 나오면 다 돌려준 거예요", rise(2)))
o.append(caption(210 + t.h + 190, "2강에서 정한 네 줄 가운데 세 번째예요. 지웠다는 말로 끝내지 않고 목록을 봐요.", 3, size=38))
d.save("release", o, "남은 주소를 돌려줘요. release-address에 주소의 번호를 줘요. 주소 자체가 아니라 eipalloc으로 시작하는 번호예요. 성공하면 아무것도 나오지 않아요. 그래서 한 번 더 조회해요. 목록이 비어 있으면 정말 다 돌려준 거예요. 2강에서 정한 끝낼 때 네 줄 가운데 세 번째 줄을 지금 한 거예요. 명령이 조용히 끝난 것과 정말 없어진 것은 다른 이야기라서, 꼭 눈으로 확인해요." + RUNN)

o = d.page("ipscr", "4. 끄기와 지우기", "콘솔에서도 빌린 주소의 목록을 열어 확인해요")
s = Pic(HERE, "aws-eip", 96, 180, 1400, "AWS · Elastic IP addresses", AWS)
o.append(s.html())
o.append(s.box(1, 450, 104, 742, 131, OK))
g = Pic(HERE, "gcp-ip", 96, 520, 960, "GCP · 외부 고정 IP 주소 예약", GCP)
o.append(g.html(2))
o.append(g.box(3, 8, 94, 526, 156, ERR))
o.append(points(1120, 590, 704, [("AWS는 이 리전에 없다는 뜻이에요", "다른 리전도 썼다면 리전을 바꿔서 또 봐요.", OK), ("GCP는 안 붙인 주소가 더 비싸요", "빌리는 화면에서 알려 줘요. AWS는 붙여도 안 붙여도 값이 같아요.", ERR)], 2, 40, 34, 50))
d.save("ipscr", o, "콘솔에서 확인하는 방법이에요. 위는 AWS의 탄력적 IP 목록이에요. No Elastic IP addresses found in this Region, 이 리전에는 빌린 주소가 없다는 뜻이에요. 끝의 in this Region이 중요해요. 다른 리전에서도 실습했다면 리전을 바꿔 가며 확인해요. 아래는 GCP에서 고정 IP를 빌리는 화면이에요. 노란 칸에 서버나 부하 분산기에 붙이지 않은 주소는 시간당 값이 더 비싸다고 적혀 있어요. AWS는 붙인 주소와 안 붙인 주소의 값이 같아요. 서버를 지우고 주소만 남겨 두는 게 가장 아까운 경우예요." + SEEN)

# =====================================================================================================================
# part 5: GCP에서는
# =====================================================================================================================
GC = [["켜기", "run-instances", "instances create club-web"], ["목록", "describe-instances", "instances list"], ["80번 열기", "authorize-security-group-ingress", "firewall-rules create allow-http --allow tcp:80"],
      ["주소 빌리기", "allocate-address", "addresses create club-ip"], ["끄기", "stop-instances", "instances stop club-web"], ["지우기", "terminate-instances", "instances delete club-web"]]
o = d.page("gcloud", "5. GCP에서는", "GCP는 번호 대신 내가 지은 이름으로 불러요")
o.append(table(96, 200, 1728, [("하는 일", 250), ("aws ec2 …", 640), ("gcloud compute …", 838)], GC, fs=30, rowh=104, mono_cols=(1, 2), attrs=STAGGER(1, 70),
               colors={(r, 1): AWS for r in range(6)} | {(r, 2): GCP for r in range(6)}))
o.append(caption(938, "켤 때는 영역과 크기도 줘요. --zone asia-northeast3-a --machine-type e2-micro", 2, size=32))
d.save("gcloud", o, "같은 순서를 GCP에서 하면 이렇게 돼요. gcloud는 계정이 있어야 해서 읽기만 해요. 왼쪽은 aws ec2 다음에 오는 말, 오른쪽은 gcloud compute 다음에 오는 말이에요. 가장 눈에 띄는 차이는 이름이에요. AWS는 i로 시작하는 번호로 서버를 부르고, GCP는 내가 지은 club-web이라는 이름으로 불러요. GCP는 말의 순서도 달라요. 무엇을, 어떻게 할지 순서로 적어서 instances create, instances list처럼 읽혀요. 자리가 모자라서 켤 때 주는 영역과 크기는 아래에 따로 적었어요. 이 명령은 문서로 확인했고 여기서 돌려 보지는 않았어요.", part=("p5", "GCP에서는"))

o = d.page("fw", "5. GCP에서는", "GCP에서 80번을 열면 다른 서버까지 열릴 수 있어요")
c = Code(96, 200, 1728, "gcloud compute firewall-rules create allow-http --allow tcp:80\ngcloud compute firewall-rules create allow-http --allow tcp:80 --target-tags web", title="대상을 정하지 않은 규칙과 정한 규칙", lang="sh", fs=30, sid="fw")
o.append(c.html())
o.append(c.mark(2, 1, "--target-tags web", OK, alpha=0.39))
y = 200 + c.h + 40
for k, (nm, col, n2, c2) in enumerate((("첫째 줄", ERR, "열려요", ERR), ("둘째 줄", OK, "닫혀 있어요", OK))):
    x = 96 + k * 884
    o.append(p(f"position:absolute;left:{x}px;top:{y}px;font-size:36px;font-weight:900;color:{col}", nm, fade(k + 1)))
    o.append(node(x, y + 64, 395, 190, "club-web", OK, "web 태그, 열려요", k + 1, fs=42, sfs=32))
    o.append(node(x + 415, y + 64, 395, 190, "old-test", c2, n2, k + 1, fs=42, sfs=32))
o.append(caption(y + 300, "AWS 보안 그룹은 붙인 서버에만, GCP 규칙은 네트워크 전체에 들어요. 태그로 좁혀요.", 3, size=36))
d.save("fw", o, "1강에서 본 방화벽의 차이가 명령에서 어떻게 보이는지 봐요. AWS에서는 규칙을 만들고 서버에 붙였어요. 그래서 붙인 서버에만 들었어요. GCP의 규칙은 네트워크에 만들어요. 첫째 줄처럼 대상을 적지 않으면 그 네트워크의 모든 서버에 80번이 열려요. 잊고 있던 old-test 서버까지요. 둘째 줄처럼 target-tags를 적으면 web이라는 태그가 붙은 서버에만 들어요. GCP에서 문을 열 때는 태그를 같이 적는 습관을 들여요. 이 명령도 문서로 확인한 것이에요.")

o = d.page("fwscr", "5. GCP에서는", "기본 네트워크에는 22번을 여는 규칙이 이미 있어요")
s = Pic(HERE, "gcp-fw", 96, 180, 880, "GCP · 방화벽 규칙 세부정보에서 두 곳만 잘랐어요", GCP)
o.append(s.html())
o.append(s.box(2, 168, 146, 246, 178, ERR))
o.append(s.box(2, 4, 214, 60, 244, ERR))
o.append(points(1050, 290, 774, [("내가 만든 규칙이 아니에요", "프로젝트의 기본 네트워크에 처음부터 들어 있어요.", INK), ("누구나 22번을 두드릴 수 있어요", "서버를 켜는 순간부터 열려 있는 셈이에요.", ERR), ("4강에서 좁혀요", "이 규칙을 지우고 IAP로 들어가는 방법을 배워요.", OK)], 1, 42, 34, 56))
d.save("fwscr", o, "GCP 콘솔에서 방화벽 규칙 하나를 열어 봤어요. 이름은 default-allow-ssh예요. 내가 만든 게 아니라 기본 네트워크에 처음부터 들어 있는 규칙이에요. 소스 IP 범위가 0.0.0.0/0이고 포트가 tcp:22예요. 누구나 22번에 들어오기를 시도할 수 있다는 뜻이에요. 앞에서 GCP의 규칙은 네트워크 전체에 든다고 했죠. 그래서 이 네트워크에 켜는 서버는 켜는 순간부터 22번이 열려 있어요. AWS의 새 보안 그룹이 모두 막힌 채 시작하는 것과 반대예요. 4강에서 이 문을 닫고 들어가는 방법을 배워요." + SEEN)

o = d.page("which", "5. GCP에서는", "서버 한 대만 켤 때는 고를 까닭이 거의 없어요")
for k, (h_, s_) in enumerate((("팀이 이미 쓰는 쪽", "물어볼 사람이 있고, 계정과 권한이 준비돼 있어요"), ("함께 쓸 기능이 있는 쪽", "데이터베이스나 모델이 있는 곳에 서버도 둬요"), ("서버 관리가 목적이 아니라면", "6강의 컨테이너부터 봐요. 운영체제 업데이트를 안 해도 돼요"))):
    y = 240 + k * 200
    o.append(badge(96, y + 6, k + 1, ME, k + 1, 76))
    o.append(p(f"position:absolute;left:210px;top:{y}px;width:1610px;font-size:52px;font-weight:700;line-height:1.35;color:{INK}", h_, rise(k + 1) + DIM("wh")))
    o.append(p(f"position:absolute;left:210px;top:{y + 80}px;width:1610px;font-size:38px;color:{SUB}", s_, rise(k + 1) + DIM("wh")))
o.append(caption(870, "크기별 값은 12강에서 같은 표로 견줘요.", 4, size=36))
d.save("which", o, "그럼 어느 쪽을 고를까요. 서버 한 대를 켜는 일만 놓고 보면 두 회사가 거의 같아요. 그래서 다른 것을 보고 골라요. 팀이나 학교가 이미 쓰는 쪽이면 물어볼 사람이 있고 계정과 권한도 준비돼 있어요. 데이터베이스나 모델을 한쪽에서 쓰고 있다면 서버도 같은 곳에 두는 게 빠르고 값도 덜 들어요. 그리고 한 가지 더 물어봐요. 정말 서버가 필요한가요? 운영체제를 업데이트하고 관리하는 게 목적이 아니라면 6강의 컨테이너 서비스부터 보는 게 나아요. 값은 12강에서 한 표에 놓고 견줘요.")

# =====================================================================================================================
# part 6: 에이전트에게 조회만
# =====================================================================================================================
o = d.page("rules", "6. 에이전트에게 조회만", "쓸 명령을 규칙 파일에 그대로 적어 줘요")
c = Code(96, 200, 1728, "\n".join(["# 쓸 수 있는 명령", "", "- 서버 목록: `aws ec2 describe-instances --query \"Reservations[]…\" --output text`", "- 공인 IP 목록: `aws ec2 describe-addresses --query \"Addresses[]…\" --output text`"]),
         title="CLAUDE.md의 뒷부분 (query는 줄였어요)", lang="md", fs=30, sid="rules")
o.append(c.html())
o.append(c.mark(1, 2, "describe-instances", OK))
o.append(c.mark(1, 3, "describe-addresses", OK))
t = Term(96, 200 + c.h + 40, 1728, [("cmd", 'claude -p "서버 목록과 공인 IP 목록을 조회해서, 꺼진 서버의 이름과 안 쓰는 공인 IP를 알려 주세요." \\'),
                                     ("cmd2", '  --model qwen3-4b-32k --tools Bash --allowedTools "Bash(aws ec2 describe-*)" \\'), ("cmd2", "  --output-format stream-json --verbose | uv run show_run.py")], fs=30, title="터미널", sid="rules")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(2, None, '"Bash(aws ec2 describe-*)"', AGENT, alpha=0.39))
o.append(caption(200 + c.h + 40 + t.h + 36, "describe로 시작하는 명령만 열었어요. 켜기와 지우기는 부탁해도 못 해요.", 3, color=AGENT, size=36))
d.save("rules", o, "같은 일을 에이전트에게 맡겨 봐요. 처음에는 조회만 맡겨요. AI 에이전트와 하네스 과목에서 쓴 방법 그대로예요. 두 군데에 울타리를 쳤어요. 하나는 CLAUDE.md예요. 쓸 명령을 그대로 적어 줬어요. 화면에는 query가 길어서 줄였고, 실습 폴더의 파일에는 다 있어요. 다른 하나는 allowedTools예요. aws ec2 describe로 시작하는 명령만 열었어요. 규칙 파일은 부탁이고, 허용 목록은 잠금이에요. 부탁은 어길 수 있지만 잠금은 못 넘어요. 명령을 적지 않고 부탁했을 때는 명령을 한 번도 치지 않고 치는 방법만 설명했어요. 작은 로컬 모델일수록 명령을 적어 주는 효과가 커요.", part=("p6", "에이전트에게 조회만"))

AG = [l.replace("\t", "   ") for l in read_out(HERE, "194-20-agent").split("\n")]
o = d.page("agent", "6. 에이전트에게 조회만", "두 번 조회하고 두 가지를 맞게 찾았어요")
t = term([("out", l) for l in AG], 200, 30, "터미널 · Claude Code와 qwen3 4B", "agent", ['--query "Reservations[].Instances[].[InstanceId,Tags[0].Value,State.Name]"', '--query "Addresses[].[PublicIp,AllocationId,InstanceId]"', "i-1f8a54a5254403ae7   old-test   stopped", "127.123.185.228   eipalloc-072f2479561a55eb3"])
o.append(t.html())
o.append(t.mark(1, None, "stopped", ERR, alpha=0.39))
i_ip = t.find("127.123.185.228")
o.append(t.mark(1, i_ip, "127.123.185.228", ERR, alpha=0.39))
o.append(t.rows_band(2, t.find("[답]"), t.find("안 쓰는 공인 IP"), AGENT, 0.3))
o.append(caption(200 + t.h + 40, "세 번 돌려 세 번 모두 맞았어요.", 3, color=OK, size=38))
d.save("agent", o, "흉내 AWS에 서버 두 대와 주소 두 개를 미리 만들어 뒀어요. 에이전트는 서버 목록과 주소 목록을 조회했어요. 첫 결과에서 old-test가 stopped, 꺼져 있어요. 둘째 결과에서는 앞의 주소에만 서버 번호가 붙어 있고, 뒤의 주소에는 없어요. 답도 old-test와 그 주소예요. 세 번 돌려서 세 번 모두 맞았어요. 서버 번호와 주소는 켤 때마다 달라서 여러분 화면과는 달라요. 출력은 2026년 12월 28일에 Claude Code와 로컬 모델 qwen3 4B로 받은 결과예요.")

o = d.page("check", "6. 에이전트에게 조회만", "확인과 지우기는 사람이 해요")
rows = [r for r in O("194-12")][2:]
t = term(rows, 200, 35, "터미널 · 사람이 같은 목록을 조회했어요", "check", ["--output text"])
o.append(t.html())
o.append(t.mark(1, None, "stopped", ERR, alpha=0.39))
o.append(t.tag(1, t.find("stopped"), "꺼진 서버는 old-test", OK, size=32))
y = 200 + t.h + 50
for k, (a_, b_, col) in enumerate((("에이전트", "조회하고, 의심스러운 것을 골라 줘요", AGENT), ("사람", "같은 명령으로 맞춰 보고, 지우는 명령을 직접 쳐요", ME))):
    o.append(p(f"position:absolute;left:96px;top:{y + k * 92}px;width:240px;font-size:44px;font-weight:900;color:{col}", a_, rise(k + 2)))
    o.append(p(f"position:absolute;left:350px;top:{y + k * 92 + 4}px;width:1470px;font-size:38px;color:{INK}", b_, rise(k + 2)))
o.append(caption(y + 220, "다 했으면 docker compose down으로 흉내 AWS를 꺼요. 안에 만든 것도 모두 사라져요.", 4, size=34))
d.save("check", o, "에이전트의 답이 맞는지 사람이 같은 목록을 조회해서 확인해요. 꺼진 서버는 old-test, 답과 같아요. 맨 윗줄의 terminated는 앞에서 지운 서버예요. 지운 서버는 한동안 목록에 이렇게 남아 있다가 사라져요. 이 화면은 실습을 이어서 했을 때라 앞의 서버가 보이고, 흉내 AWS를 새로 켜면 두 줄만 나와요. 에이전트는 조회하고 후보를 골라 주는 일까지 해요. 지우는 명령은 사람이 쳐요. 11강에서 이 나눔을 권한으로 잠그는 방법까지 배워요. 다 했으면 흉내 AWS를 꺼요." + RUNN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Could not connect to the endpoint URL: …", "흉내 AWS가 꺼졌어요", "docker compose up -d로 다시 켜요"], ["You must specify a region", "새 터미널이라 lab 프로필이 빠졌어요", "export AWS_PROFILE=lab을 다시 쳐요"],
           ["The instance ID … does not exist", "교안의 번호를 그대로 쳤거나 컨테이너를 다시 켰어요", "describe-instances로 내 번호를 봐요"]],
          "막히면 이 세 줄부터 봐요. 첫 줄은 흉내 AWS가 꺼져 있을 때예요. 둘째 줄은 새 터미널을 열었을 때 가장 많이 만나요. export는 그 터미널에서만 살아 있어요. 셋째 줄은 화면의 번호를 그대로 옮겨 쳤을 때 나와요. 서버 번호와 주소 번호는 켤 때마다 새로 정해져요. 메시지의 말줄임표 자리에는 주소나 번호가 나와요. 세 메시지는 AWS CLI의 표준 문구이고, 이 덱에서 따로 재현하지는 않았어요.",
          cols=(("메시지", 720), ("원인", 500), ("해결", 508)), fs=28, rowh=160)
d.recap([("서버를 켤 때", "run-instances", "--image-id … --instance-type t3.micro", AWS), ("상태를 볼 때", "describe-instances", "--query로 볼 칸만", AWS), ("문을 열 때", "보안 그룹", "만들고, 규칙을 더하고, 서버에 붙여요", NET),
         ("주소를 고정할 때", "탄력적 IP", "allocate-address, release-address", NET), ("잠깐 쉴 때, 다 썼을 때", "stop, terminate", "디스크와 주소를 다시 조회해요", RED), ("에이전트에게 맡길 때", "describe-*만", '--allowedTools "Bash(aws ec2 describe-*)"', AGENT)],
        "다음 강의에서는 SSH 키를 만들어 서버에 들어가고, 22번을 안전하게 여는 방법을 배워요.",
        "오늘 쓴 명령을 언제 쓰는지로 봐요. 켜기, 조회, 문 열기, 주소 붙이기, 끄기와 지우기예요. 명령의 철자는 잊어도 괜찮아요. 켤 때 다섯 가지를 고르고, 지운 뒤에 디스크와 주소를 다시 조회한다는 순서를 기억해요. 에이전트에게는 조회 명령만 열어 줘요. 다음 강의에서는 접속할 수 있는 서버를 하나 켜 놓고 SSH로 들어가 봐요.")
d.cheatsheet("가상 컴퓨터 명령과 낱말",
             ("aws ec2 …", AWS, [("run-instances", "서버를 켜요"), ("describe-instances", "서버 목록과 상태"), ("authorize-security-group-ingress", "들어오는 규칙을 더해요"), ("allocate-address", "고정 IP를 빌려요"),
                                 ("release-address", "고정 IP를 돌려줘요"), ("stop-instances", "꺼요. 디스크와 IP는 남아요"), ("terminate-instances", "지워요. 되돌릴 수 없어요")]),
             ("낱말", GCP, [("AMI, 이미지", "시작할 운영체제"), ("t3.micro, e2-micro", "컴퓨터의 크기"), ("보안 그룹", "서버에 붙이는 방화벽 (AWS)"), ("방화벽 규칙", "네트워크에 만드는 방화벽 (GCP)"),
                          ("탄력적 IP", "바뀌지 않는 주소"), ("0.0.0.0/0", "누구나"), ("endpoint_url", "명령을 보낼 곳")]),
             "왼쪽은 aws ec2 뒤에 붙는 명령, 오른쪽은 오늘 배운 낱말이에요. 보안 그룹과 방화벽 규칙은 하는 일은 같지만 붙는 자리가 달라요.", kw=(470, 290))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "launchscr"), ("Cloud", ME, "흉내 AWS에서 켜기", "fake", "run"), ("Lock", NET, "방화벽과 주소", "door", "eip"),
         ("Warning", RED, "끄기와 지우기", "term", "ipscr"), ("Search", GCP, "GCP에서는", "gcloud", "which"), ("Tool", AGENT, "에이전트에게 조회만", "rules", "check")]
WANT = ["cover", "toc", "hook", "choose", "launchscr", "fake", "ami", "run", "door", "sg", "sgscr", "eip", "term", "left", "release", "ipscr", "gcloud", "fw", "fwscr", "which", "rules", "agent", "check", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서 껐는데 남은 두 가지를 먼저 보고, 켤 때 고르는 다섯 가지를 배워요. 2파트에서 흉내 AWS에 서버를 켜고, 3파트에서 80번을 열고 고정 주소를 붙여요. 4파트에서는 지우고 나서 무엇이 남는지 확인하고 모두 돌려줘요. 5파트는 같은 일을 GCP에서 하는 명령, 6파트는 에이전트에게 조회만 맡기는 방법이에요.")
