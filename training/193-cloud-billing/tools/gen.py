"""Generates every slide of "계정과 요금 사고 막기" (AWS와 GCP 2강) and slides/deck.json.

Story: a club followed a tutorial, closed the window and got a bill of $91.38, while the service itself needs $14.55.
Part 1 shows the bill's last line. Part 2 names the five places that charge while they exist. Part 3 finds them on the
bill (bill.py) and removes five rows. Part 4 separates an alert, which only sends mail, from a limit, which stops
things, and shows how the free offers end. Part 5 is the order of setting up an account and of cleaning up.

Real output: project/bill.py on python3 (tools/out/193-01.txt, 193-02.txt, tools/demo.sh). The unit prices are the Seoul
prices of 203-cloud-choose/project/prices.json, the usage is made up. The quote of the agent on the last slide of part 5
is a recorded run of Claude Code with qwen3 4B on 2026-12-28 (tools/out/193-agent.txt).

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the bill, one pair of charts, one table
2. labels sit on the thing (marks on the bill's own rows)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks: AWS orange, GCP blue, my job teal, network purple, what we use and keep green,
   leaking money red, agent magenta, data slate
5. a comparison changes one thing (the same month with an alert and with a limit, the same bill before and after)
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "계정과 요금 사고 막기", 2)
BILL = read_out(HERE, "193-01").split("\n")
AFTER = read_out(HERE, "193-02").split("\n")
AGENT_RUN = read_out(HERE, "193-agent").split("\n")
FAKE = " 단가는 서울 리전의 실제 값이고, 사용량은 수업을 위해 지어낸 거예요."
MONO_S = f"font-family:{MONO}"


def bill_term(y, fs, sid, tid=None):
    return Term(96, y, 1728, [("cmd", "python3 bill.py")] + [("out", l) for l in BILL], fs=fs, title="터미널 · 동아리의 지난달 청구서", sid=sid, tid=tid)


def steps(items, y0=230, gap=200, fs=52, sfs=38, group="st"):
    out = []
    for k, (h_, s_, col) in enumerate(items):
        y = y0 + k * gap
        out.append(badge(96, y + 6, k + 1, col, k + 1, 76))
        out.append(p(f"position:absolute;left:210px;top:{y}px;width:1610px;font-size:{fs}px;font-weight:700;line-height:1.35;color:{INK}", h_, rise(k + 1) + DIM(group)))
        if s_:
            out.append(p(f"position:absolute;left:210px;top:{y + fs * 1.5:.0f}px;width:1610px;font-size:{sfs}px;line-height:1.4;color:{SUB}", s_, rise(k + 1) + DIM(group)))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (n, v) in enumerate((("NAT 게이트웨이", "$43.07"), ("로드 밸런서", "$16.43"), ("꺼진 서버의 디스크", "$9.12"), ("연결 안 된 디스크", "$4.56"), ("안 쓰는 공인 IP", "$3.65"))):
    y = 250 + k * 108
    art.append(f'<div{rise(1)}{DELAY(k * 80)} style="position:absolute;left:1100px;top:{y}px;width:690px;height:84px;box-sizing:border-box;border-radius:14px;border:3px solid #FF8A80;'
               f'background:#252C3A;display:flex;align-items:center;justify-content:space-between;padding:0 28px"><p style="font-size:32px;font-weight:700;color:#F6F5F1">{n}</p>'
               f'<p style="{MONO_S};font-size:34px;font-weight:700;color:#FF8A80">{v}</p></div>')
d.cover(["계정과", "요금 사고 막기"], ["계정을 만들기 전에", "돈이 새는 다섯 곳부터 찾아요"], art,
        "2강은 요금 이야기예요. 클라우드를 배우다가 그만두는 가장 큰 까닭이 요금 사고예요. 그래서 계정을 만드는 방법보다 요금이 새는 곳을 먼저 배워요. 오른쪽은 오늘 볼 가상의 청구서에서 고른 다섯 줄이에요. 아무도 쓰지 않는데 한 달 내내 돈이 나간 것들이에요. 오늘은 청구서에서 이런 줄을 찾고, 알림과 한도의 차이를 배우고, 실습을 끝낼 때 무엇을 확인해야 하는지 정해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("hook", "1. 들어가기", "튜토리얼을 따라 하고 창을 닫았는데 청구서가 왔어요")
o.append(p(f"position:absolute;left:96px;top:250px;width:1728px;font-size:40px;color:{SUB}", "동아리의 지난달 청구서, 마지막 줄"))
o.append(p(f"position:absolute;left:96px;top:320px;width:1728px;{MONO_S};font-size:230px;font-weight:700;line-height:1.2;color:{RED};letter-spacing:-6px", "$91.38", COUNT(1)))
o.append(p(f"position:absolute;left:96px;top:660px;width:1728px;font-size:44px;line-height:1.5;color:{INK}", "실제로 쓰는 것은 신청 페이지가 도는 서버 한 대와 포스터를 둔 보관함뿐이에요.", rise(2)))
o.append(caption(790, "나머지는 무엇일까요?", 3, color=RED, size=44))
d.save("hook", o, "동아리에서 신청 페이지를 만들려고 튜토리얼 몇 개를 따라 했어요. 다 만들고 창을 닫았죠. 다음 달에 91달러 38센트짜리 청구서가 왔어요. 우리 돈으로 십만 원이 넘어요. 그런데 이 동아리가 실제로 쓰는 것은 작은 서버 한 대와 포스터를 둔 파일 보관함뿐이에요. 창을 닫아도 만든 것은 켜져 있어요. 무엇이 이렇게 많은 돈을 가져갔을지 하나씩 말해 보게 해요. 답은 3파트에서 청구서를 열어 확인해요." + FAKE, part=("p1", "들어가기"))

o = d.page("promise", "1. 들어가기", "기본 실습은 모두 계정과 카드 없이 해요")
for k, (h_, s_, col) in enumerate((("기본 실습", "내 컴퓨터에 켠 흉내 서버로 해요. 요금이 없어요.", OK), ("선택 실습", "진짜 계정으로 해요. 한도나 알림을 걸고 시작해서 지우고 끝내요.", OR))):
    y = 240 + k * 230
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:12px;height:170px;border-radius:6px;background:{col}"></div>')
    o.append(p(f"position:absolute;left:150px;top:{y + 14}px;font-size:54px;font-weight:900;color:{col}", h_, rise(k + 1)))
    o.append(p(f"position:absolute;left:150px;top:{y + 98}px;width:1660px;font-size:40px;color:{INK}", s_, rise(k + 1)))
o.append(caption(760, "계정을 만드는 것도, 카드를 등록하는 것도 여러분이 직접 정해요. 안 만들어도 수업을 끝까지 들을 수 있어요.", 3, size=36))
d.save("promise", o, "겁부터 먹지 않아도 돼요. 이 과목의 기본 실습은 모두 계정과 카드 없이 해요. 3강부터 내 컴퓨터에 흉내 AWS와 흉내 구글 파일 보관함을 켜 놓고, 진짜와 같은 명령을 쳐요. 진짜 계정이 필요한 것은 선택 실습으로 따로 적어 뒀어요. 선택 실습은 한도나 예산 알림을 거는 것부터 시작해서 지우고 확인하는 것으로 끝나요. 계정을 만들지, 카드를 등록할지는 여러분이 직접 정해요. 강사가 대신 정하거나 재촉하지 않아요.")

# =====================================================================================================================
# part 2: 돈이 새는 다섯 곳
# =====================================================================================================================
FIVE = [["켜 둔 가상 컴퓨터", "안 써도 켜져 있으면 시간마다 나가요"], ["디스크", "컴퓨터를 꺼도, 따로 붙인 것은 지워도 남아요"], ["공인 IP", "아무 데도 안 붙여 둬도 나가요"],
        ["로드 밸런서", "뒤에 서버가 없어도 켜 둔 시간만큼 나가요"], ["NAT 게이트웨이", "사설 네트워크 튜토리얼이 만들어 놓고 말을 안 해 줘요"]]
o = d.page("five", "2. 돈이 새는 다섯 곳", "잊기 쉬운 다섯 곳에서 돈이 새요")
o.append(table(96, 210, 1728, [("새는 곳", 560), ("왜 잊기 쉬운가요", 1168)], FIVE, fs=38, rowh=122, colors={(r, 0): RED for r in range(5)}, attrs=STAGGER(1, 90)))
d.save("five", o, "돈이 새는 곳은 대개 이 다섯 군데예요. 켜 둔 가상 컴퓨터는 아무도 접속하지 않아도 켜져 있는 시간만큼 나가요. 디스크는 컴퓨터를 꺼도 남고, 따로 붙인 것은 컴퓨터를 지워도 남아요. 공인 IP는 인터넷에서 쓰는 주소인데, 빌려만 두고 안 붙여도 나가요. 로드 밸런서는 들어온 요청을 서버 여러 대에 나눠 주는 장치예요. 뒤에 서버가 하나도 없어도 켜 둔 시간만큼 나가요. NAT 게이트웨이는 밖에서 못 들어오는 서버가 밖으로 나갈 때 쓰는 문이에요. 사설 네트워크 튜토리얼이 자주 만들어 놓는데, 얼마가 드는지 말해 주지 않는 글이 많아요.", part=("p2", "돈이 새는 다섯 곳"))

o = d.page("exists", "2. 돈이 새는 다섯 곳", "한 번도 안 쓴 NAT 게이트웨이가 $43.07이에요")
for x, w, big, small, col in ((96, 470, "730시간", "한 달 내내 있었던 시간", INK), (680, 460, "$0.059", "한 시간 값", INK), (1290, 534, "$43.07", "한 달 값", RED)):
    o.append(p(f"position:absolute;left:{x}px;top:330px;width:{w}px;{MONO_S};font-size:108px;font-weight:700;color:{col};white-space:nowrap;letter-spacing:-3px", big, rise(1) if col == INK else rise(2)))
    o.append(p(f"position:absolute;left:{x}px;top:490px;width:{w}px;font-size:36px;color:{SUB}", small, rise(1) if col == INK else rise(2)))
o.append(p(f"position:absolute;left:546px;top:350px;font-size:84px;font-weight:700;color:{GRAY}", "×", fade(1)))
o.append(p(f"position:absolute;left:1146px;top:350px;font-size:84px;font-weight:700;color:{GRAY}", "=", fade(2)))
o.append(p(f"position:absolute;left:96px;top:620px;width:1728px;font-size:44px;color:{INK}", "이 문으로 지나간 데이터는 <b>0GB</b>였어요.", rise(3)))
o.append(caption(740, "다섯 곳 모두 쓴 만큼이 아니라 있는 동안 요금이 붙어요.", 4, color=RED, size=44))
d.save("exists", o, "가장 큰 줄부터 셈해 봐요. NAT 게이트웨이는 서울에서 한 시간에 0.059달러예요. 작아 보이죠. 그런데 한 달은 730시간쯤 돼요. 곱하면 43달러 7센트예요. 이 문으로 지나간 데이터는 0기가바이트였어요. 한 번도 쓰지 않았다는 뜻이에요. 다섯 곳의 공통점이 여기 있어요. 쓴 만큼이 아니라 있는 동안 요금이 붙어요. 그래서 안 썼으니 괜찮다는 생각이 통하지 않아요. 시간당 값을 볼 때는 늘 730을 곱해 보는 습관을 들여요." + FAKE)

o = d.page("off", "2. 돈이 새는 다섯 곳", "서버를 꺼도 디스크와 주소는 계속 빌리고 있어요")
for k, (n, a_, col) in enumerate((("컴퓨터", "요금이 멈춰요", OK), ("디스크", "계속 나가요", RED), ("고정 IP", "계속 나가요", RED))):
    x = 96 + k * 596
    o.append(f'<div style="position:absolute;left:{x}px;top:250px;width:536px;height:250px;box-sizing:border-box;border-radius:20px;border:4px solid {col};background:#FFFFFF;display:flex;align-items:center;justify-content:center">'
             + p(f"font-size:60px;font-weight:900;color:{INK}", n) + '</div>')
    o.append(p(f"position:absolute;left:{x}px;top:540px;width:536px;text-align:center;font-size:44px;font-weight:700;color:{col}", a_, rise(1 if k == 0 else 2)))
o.append(caption(710, "끄기는 전원만 내리는 거예요. 돈을 멈추려면 하나씩 돌려줘야 해요.", 3, size=42))
d.save("off", o, "서버를 껐으니 끝났다고 생각하기 쉬워요. 끄면 컴퓨터 값은 멈춰요. 하지만 그 안의 파일을 담은 디스크는 그대로 보관 중이고, 붙여 둔 주소도 내 것으로 잡혀 있어요. 두 가지는 계속 요금이 나가요. 호텔 방에서 불을 끄고 나와도 방 값이 나가는 것과 비슷해요. 돈을 멈추려면 방을 빼야 해요. 3강에서 서버를 직접 끄고 지우면서 무엇이 남는지 명령으로 확인해 봐요.")

# =====================================================================================================================
# part 3: 청구서에서 찾기
# =====================================================================================================================
o = d.page("bill", "3. 청구서에서 찾기", "지워도 되는 줄은 몇 줄일까요")
t = bill_term(196, 35, "bill")
o.append(t.html())
o.append(t.mark(1, None, "club-web", OK, alpha=0.39))
o.append(t.mark(1, t.find("club-web", 1), "club-web", OK, alpha=0.39))
o.append(t.mark(1, t.find("club-web", 2), "club-web", OK, alpha=0.39))
o.append(t.mark(1, None, "club-files", OK, alpha=0.39))
o.append(caption(196 + t.h + 26, "쓰는 것은 club-web 서버와 club-files 보관함이에요. 나머지 줄에서 골라요.", 1, color=OK, size=34))
d.save("bill", o, "bill.py를 실행하면 청구서를 큰 금액부터 보여 줘요. 한 줄은 금액, 기능, 이름, 상태 순서예요. 초록으로 칠한 것이 동아리가 실제로 쓰는 것이에요. club-web 서버와 그 서버의 디스크, 주소, 그리고 포스터를 둔 club-files예요. 이제 나머지 줄을 봐요. 지워도 되는 줄이 몇 줄인지, 지우면 얼마가 남을지 종이에 적어 봐요. 상태 칸을 잘 읽으면 돼요. 시간을 2분쯤 주고 다음 장으로 넘어가요." + FAKE, part=("p3", "청구서에서 찾기"))

o = d.page("leaks", "3. 청구서에서 찾기", "다섯 줄을 지워요")
t = bill_term(196, 35, "leaks")
o.append(t.html())
for k, st in enumerate(("지나간 데이터 0GB", "뒤에 서버 없음", "꺼진 서버에 연결됨")):
    o.append(t.box(k + 1, None, st, ERR))
o.append(t.box(4, t.find("연결 안 됨"), "연결 안 됨", ERR))
o.append(t.box(4, t.find("연결 안 됨", 1), "연결 안 됨", ERR))
o.append(t.mark(5, t.find("t3.large"), "old-test", OR, alpha=0.39))
o.append(t.tag(5, t.find("t3.large"), "$0.00이지만 디스크를 지우려면 서버도 함께", OR, size=28))
d.save("leaks", o, "상태 칸이 단서예요. 지나간 데이터가 0기가바이트인 NAT 게이트웨이, 뒤에 서버가 없는 로드 밸런서, 꺼진 서버에 붙은 디스크, 아무 데도 연결되지 않은 디스크와 공인 IP. 모두 다섯 줄이에요. 이름 없음이라고 나온 두 줄은 만들 때 이름을 안 붙여서 누구 것인지 알 수 없게 된 것들이에요. 그래서 만들 때 이름을 꼭 붙여요. 꺼진 old-test 서버는 금액이 0달러라 눈에 안 띄어요. 하지만 그 디스크 100기가바이트가 9달러를 쓰고 있어요. 디스크를 지우려면 서버도 함께 지워야 해요." + FAKE)

o = d.page("after", "3. 청구서에서 찾기", "$91.38 가운데 $76.83이 새고 있었어요")
CMD = 'python3 bill.py old-test "이름 없음" first-try tutorial-vpc'
t = Term(96, 200, 1728, [("cmd", CMD)] + [("out", l) for l in BILL[:1]] + [("dim", "… (9줄 줄였어요)")] + [("out", l) for l in AFTER], fs=30, title="터미널", sid="after")
o.append(t.html())
o.append(t.mark(1, None, "$ 14.55", OK, alpha=0.39))
by = 200 + t.h + 60
SC = 1500 / 91.38
o.append(f'<div{WIPE(2)} style="position:absolute;left:96px;top:{by}px;width:{14.55 * SC:.0f}px;height:120px;border-radius:12px 0 0 12px;background:{OK}"></div>')
o.append(f'<div{WIPE(3)} style="position:absolute;left:{96 + 14.55 * SC + 4:.0f}px;top:{by}px;width:{76.83 * SC:.0f}px;height:120px;border-radius:0 12px 12px 0;background:{RED}"></div>')
o.append(p(f"position:absolute;left:112px;top:{by + 34}px;{MONO_S};font-size:38px;font-weight:700;color:#FFFFFF", "$14.55", fade(2)))
o.append(p(f"position:absolute;left:{96 + 14.55 * SC + 30:.0f}px;top:{by + 34}px;{MONO_S};font-size:38px;font-weight:700;color:#FFFFFF", "$76.83", fade(3)))
o.append(p(f"position:absolute;left:96px;top:{by + 134}px;font-size:32px;font-weight:700;color:{OK}", "서비스에 쓰는 돈", fade(2)))
o.append(p(f"position:absolute;left:{96 + 14.55 * SC + 30:.0f}px;top:{by + 134}px;font-size:32px;font-weight:700;color:{RED}", "새는 돈", fade(3)))
o.append(caption(by + 220, "서버를 더 작은 것으로 바꾸기 전에 안 쓰는 것부터 찾아요.", 4, size=38))
d.save("after", o, "지울 이름을 뒤에 적어 다시 실행하면 지운 뒤의 합계도 나와요. 앞의 목록은 같아서 줄였어요. 서비스에 쓰는 돈은 14달러 55센트이고, 76달러 83센트가 새고 있었어요. 요금을 줄이자고 하면 서버를 더 작은 것으로 바꾸는 이야기부터 하기 쉬워요. 그런데 이 청구서에서는 서버 값이 9달러 49센트밖에 안 돼요. 공짜 서버로 바꿔도 줄어드는 돈이 새는 돈의 8분의 1이에요. 안 쓰는 것을 먼저 찾는 쪽이 훨씬 커요." + FAKE)

o = d.page("disk", "3. 청구서에서 찾기", "디스크는 지우면 되돌릴 수 없어요")
o += steps((("안에 무엇이 있는지 봐요", "이름이 없으면 만든 날짜를 보고, 서버에 붙여 열어 봐요", ME), ("필요한 파일을 옮겨요", "내 컴퓨터나 파일 보관함으로 옮기고, 옮긴 파일을 열어 봐요", ME), ("그다음 지워요", "네트워크 장치와 공인 IP는 데이터가 없어서 1번과 2번이 필요 없어요", RED)), group="dk")
o.append(caption(870, "$4.56을 아끼려다 신청자 명단을 잃으면 안 돼요.", 4, size=40))
d.save("disk", o, "찾았다고 바로 지우지는 않아요. 다섯 줄 가운데 디스크 두 줄에는 데이터가 들어 있어요. 디스크는 지우면 되돌릴 수 없어요. 먼저 안에 무엇이 있는지 보고, 필요한 파일은 옮기고, 옮긴 파일이 열리는지까지 확인한 다음 지워요. NAT 게이트웨이와 로드 밸런서, 공인 IP에는 데이터가 없어서 그런 걱정은 적어요. 대신 정말 아무도 안 쓰는지 한 번 더 물어봐요. 연결 안 된 디스크는 한 달에 4달러 56센트예요. 이 돈을 아끼려다 명단을 잃으면 안 되겠죠.")

# =====================================================================================================================
# part 4: 알림과 한도
# =====================================================================================================================
o = d.page("alert", "4. 알림과 한도", "알림은 메일만 보내고, 한도는 멈춰요")
for k, (n, col, sub) in enumerate((("예산 알림", RED, "메일은 왔는데 요금은 계속 올라가요"), ("지출 한도", OK, "한도에 닿으면 자원이 멈춰요"))):
    x = 96 + k * 884
    ax, ay, aw, ah = x + 40, 300, 764, 400
    o.append(p(f"position:absolute;left:{x}px;top:206px;font-size:46px;font-weight:900;color:{col}", n))
    o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{ax},{ay} L{ax},{ay + ah} L{ax + aw},{ay + ah}" fill="none" stroke="{GRAY}" stroke-width="4"/>'
             f'<path d="M{ax},{ay + 160} L{ax + aw},{ay + 160}" stroke="{GRAY}" stroke-width="3" stroke-dasharray="12 10"/></svg>')
    o.append(p(f"position:absolute;left:{ax + 14}px;top:{ay + 112}px;font-size:28px;color:{SUB}", "정한 금액"))
    mx, my = ax + 480, ay + 160
    if k == 0:
        pth = f"M{ax},{ay + ah} L{mx},{my} L{ax + aw - 10},{ay + ah - (ah - 160) * (aw - 10) / 480:.0f}"
    else:
        pth = f"M{ax},{ay + ah} L{mx},{my} L{ax + aw - 10},{my}"
    o.append(f'<svg{WIPE(k + 1)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="{pth}" fill="none" stroke="{col}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/></svg>')
    o.append(label(mx, my + 56, "메일" if k == 0 else "멈춤", col, k + 1, 32, mono=False))
    o.append(p(f"position:absolute;left:{ax + aw - 160}px;top:{ay + ah + 10}px;width:160px;text-align:right;font-size:26px;color:{SUB}", "한 달"))
    o.append(p(f"position:absolute;left:{x + 40}px;top:760px;width:800px;font-size:38px;font-weight:700;color:{col}", sub, rise(k + 1)))
o.append(caption(870, "\"예산을 걸었으니 안전해요\"가 가장 비싼 오해예요.", 3, size=40))
d.save("alert", o, "두 회사 모두 예산이라는 화면이 있어요. 이름 때문에 예산을 넘으면 멈춘다고 생각하기 쉬워요. 그런데 예산은 알림이에요. 정한 금액에 가까워지면 메일을 보내고, 요금은 계속 올라가요. 왼쪽 그림처럼요. 자고 있는 동안 메일이 오면 아침까지 계속 나가요. 멈추는 것은 지출 한도예요. 정한 금액에 닿으면 자원을 멈춰요. 오른쪽 그림이에요. 둘 다 걸어 두는 게 좋지만, 하나만 믿어야 한다면 한도예요. 한도에도 조건이 있어서 다음 장에서 봐요. 그림의 선은 이해를 돕기 위해 그린 거예요.", part=("p4", "알림과 한도"))

o = d.page("limits", "4. 알림과 한도", "한도를 못 거는 곳이 있고, 조금 넘기도 해요")
LM = [["거는 곳", "새 시작 화면의 유료 플랜, 프로젝트마다", "Gemini API, Gemini platform, Cloud Run, Cloud Run functions"], ["못 거는 곳", "서울 리전을 고를 수 있는 계정", "가상 컴퓨터, Cloud SQL"],
      ["금액", "한 달 $20부터. 켜 둔 것이 많으면 더 커요", "조금 넘을 수 있으니 낮게 정해요"], ["닿으면", "프로젝트를 통째로 멈춰요. 90일 지나면 데이터를 지워요", "새 요청만 막아요. 켜 둔 자원 값은 계속 나가요"]]
o.append(table(96, 210, 1728, [("", 260), ("AWS 지출 한도", 734), ("GCP 지출 상한", 734)], LM, fs=34, rowh=140, colors={(r, 0): INK for r in range(4)} | {(1, 1): ERR, (1, 2): ERR, (3, 1): ERR, (3, 2): ERR}, attrs=STAGGER(1, 90)))
d.save("limits", o, "한도를 걸었다고 다 막히지는 않아요. AWS 지출 한도는 새 시작 화면으로 만든 계정의 유료 플랜에서 프로젝트마다 걸어요. 그런데 그 계정은 리전을 고를 수 없어요. 주소가 한국이면 시드니에 만들어져요. 서울을 쓰려고 고급 가입을 하거나 고급 기능을 켜면 한도가 없어지고, 되돌릴 수도 없어요. 한도와 서울 가운데 하나를 고르는 셈이에요. 서울이 필요하면 예산 알림을 걸고 끝날 때 직접 지워요. 한도는 한 달 20달러부터 정할 수 있고, 이미 켜 둔 것이 많으면 최소 금액이 더 커져요. 닿으면 프로젝트를 통째로 멈추고, 90일 동안 그대로 두면 데이터를 지워요. 서비스를 운영하는 프로젝트에 걸 때는 그 점을 알고 걸어요. 무료 플랜은 유료로 바꾸기 전에는 청구되지 않아서 한도가 따로 필요 없어요. GCP 지출 상한은 네 가지 서비스에만 걸려요. 가상 컴퓨터와 Cloud SQL에는 못 걸어요. 닿아도 새 요청만 막아요. 켜 둔 자원의 요금은 계속 나가고, 다음 달이 되면 저절로 풀려요. 그리고 멈추기까지 시간이 걸려서 조금 넘은 금액은 내야 해요. 정말 안 넘기고 싶은 금액보다 낮게 정해요. 2026년 12월 28일에 공식 문서로 확인했어요.")

o = d.page("capscr", "4. 알림과 한도", "GCP 예산 화면의 첫 칸에서 알림과 한도가 갈려요")
s = Pic(HERE, "gcp-budget", 96, 180, 1000, "GCP · 예산 만들기", GCP)
o.append(s.html())
o.append(s.box(1, 36, 72, 320, 100, INK))
o.append(s.box(2, 36, 102, 425, 162, ERR))
o.append(points(1160, 290, 664, [("알림만", "모든 서비스에 걸 수 있어요. 메일만 오고 멈추지는 않아요.", INK), ("지출 한도 적용", "일부 서비스에만 걸려요. 가상 컴퓨터와 Cloud SQL은 여기에 없어요.", ERR)], 1, 46, 36, 70))
d.save("capscr", o, "GCP에서 예산을 만드는 첫 화면이에요. 가장 먼저 둘 가운데 하나를 골라요. 알림만은 모든 서비스에 걸 수 있지만 메일이 올 뿐이에요. 지출 한도 적용은 앞 장에서 지출 상한이라고 부른 거예요. 정한 금액에 닿으면 사용을 멈추는데, 괄호 안에 일부 서비스에서 사용 가능하다고 적혀 있어요. 가상 컴퓨터와 Cloud SQL에는 걸 수 없어요. 그래서 한도를 걸었다고 서버 요금까지 막힌다고 믿으면 안 돼요. 화면에 나온 말이 앞 장의 표와 같은지 견줘 봐요." + SEEN)

o = d.page("zeroscr", "4. 알림과 한도", "AWS 예산은 1센트만 넘어도 알려 주게 걸 수 있어요")
s = Pic(HERE, "aws-budget", 96, 180, 1728, "AWS · Billing and Cost Management의 Create budget", AWS)
o.append(s.html())
o.append(s.box(1, 726, 54, 1070, 146, OK))
o.append(s.box(2, 18, 157, 362, 243, PUR))
o.append(points(96, 690, 820, [("Zero spend budget", "0.01달러를 넘으면 메일이 와요. 첫 실습에는 이것부터 걸어요.", OK)], 1, 42, 34))
o.append(points(1004, 690, 820, [("Monthly cost budget", "한 달 금액을 정해 두고 넘거나 넘을 것 같으면 알려 줘요.", PUR)], 2, 42, 34))
o.append(caption(900, "둘 다 알림이에요. 멈추지는 않으니 메일을 받으면 직접 지워요.", 3, color=ERR, size=36))
d.save("zeroscr", o, "AWS에서 예산을 만드는 화면이에요. 처음부터 만들지 않고 틀을 고를 수 있어요. 처음에는 AI 비용 예산이 골라져 있으니 바꿔요. Zero spend budget은 0.01달러만 넘어도 메일을 보내요. 무료로 연습하는 동안 가장 먼저 걸어 둘 예산이에요. Monthly cost budget은 한 달 금액을 정해 두면 넘었을 때와 넘을 것 같을 때 알려 줘요. 이 계정은 리전을 고를 수 있는 계정이라 지출 한도 화면이 없어요. 앞에서 한도와 서울 가운데 하나를 고르는 셈이라고 했죠. 그래서 이 계정에서는 알림을 걸고 직접 지워요." + SEEN)

o = d.page("free", "4. 알림과 한도", "무료 제공은 기간이나 금액 가운데 먼저 닿는 쪽에서 끝나요")
FR = [["카드", "새 고객은 대부분 없어도 돼요", "결제 수단이 필요해요"], ["무료 금액", "가입 $100, 활동을 마치면 최대 $100 더", "$300"], ["기간", "6개월", "90일"],
      ["끝나면", "계정이 멈추고, 90일 뒤 모두 지워져요", "멈추고, 30일 안에 안 바꾸면 지워져요"], ["저절로 청구", "유료 플랜으로 바꾸기 전에는 안 돼요", "유료 계정으로 바꾸기 전에는 안 돼요"]]
o.append(pairs(96, 210, 1728, FR, 1, "조건", 34, 116, 0.17))
o.append(caption(926, "조건은 자주 바뀌어요. 가입하는 날 공식 안내를 다시 읽어요.", 2, size=38))
d.save("free", o, "무료 제공 조건이에요. AWS는 새 고객이면 대부분 카드 없이 시작할 수 있어요. 본인 확인 때문에 카드를 물을 수도 있어요. 가입하면 100달러, 안내하는 활동을 마치면 최대 100달러를 더 줘요. 여섯 달이 지나거나 다 쓰면 끝나요. GCP는 카드 같은 결제 수단을 등록해야 하고, 300달러를 90일 동안 쓸 수 있어요. 두 곳 모두 내가 유료로 바꾸기 전에는 저절로 청구되지 않아요. 대신 자원이 멈추고, 그대로 두면 지워져요. 카드 없이 진짜 계정을 써 보고 싶으면 AWS가 쉬워요. 이 조건은 2026년 12월 28일에 확인했고 자주 바뀌니, 가입하는 날 공식 안내를 다시 읽어요.")

# =====================================================================================================================
# part 5: 시작할 때와 끝낼 때
# =====================================================================================================================
ORDER = [["1", "한 달에 잃어도 괜찮은 금액을 정해요", "이 금액이 나머지 칸의 기준이에요"], ["2", "로그인에 2단계 인증을 켜요", "비밀번호가 새어도 못 들어와요"], ["3", "수업용 프로젝트를 따로 만들어요", "끝나고 프로젝트를 통째로 지워요"],
         ["4", "예산 알림을 1번의 절반에 걸어요", "반쯤 썼을 때 한 번 돌아봐요"], ["5", "걸 수 있는 곳에는 한도를 걸어요", "잠든 사이에도 멈춰요"], ["6", "끝나는 날과 지울 사람을 적어요", "정하지 않으면 아무도 안 지워요"]]
o = d.page("setup", "5. 시작할 때와 끝낼 때", "계정을 만든다면 이 순서로 해요")
o.append(table(96, 200, 1728, [("순서", 130), ("할 일", 830), ("까닭", 768)], ORDER, fs=36, rowh=102, colors={(r, 0): ME for r in range(6)} | {(2, 1): ME, (2, 2): ME}, attrs=STAGGER(1, 80)))
o.append(caption(944, "아직 만들지 않아도 돼요. 칸만 채워 둬요.", 2, size=34))
d.save("setup", o, "계정을 만든다면 이 순서로 해요. 첫 번째가 가장 중요해요. 한 달에 잃어도 괜찮은 금액을 먼저 정해요. 두 번째로 2단계 인증을 켜요. 세 번째, 수업용 프로젝트를 따로 만들어요. 수업에서 만든 것을 한 프로젝트에 모아 두면, 끝나고 하나씩 찾지 않고 프로젝트를 통째로 지울 수 있어요. 네 번째와 다섯 번째는 앞에서 본 알림과 한도예요. 여섯 번째로 끝나는 날과 지울 사람을 적어요. 팀으로 하면 서로 상대가 지웠을 거라고 생각하기 쉬워서 이름을 적어 둬요. 오늘 만들지 않아도 돼요. 교안의 빈칸만 채워 둬요.", part=("p5", "시작할 때와 끝낼 때"))

o = d.page("done", "5. 시작할 때와 끝낼 때", "끝낼 때는 네 줄이에요")
o += steps((("만든 것의 목록을 조회해요", None, ME), ("지워요", "컴퓨터, 디스크, 공인 IP를 따로 확인해요", RED), ("목록을 다시 조회해서 비었는지 봐요", "\"지웠어요\"라는 메시지로 끝내지 않아요", OK), ("다음 날 청구 화면을 한 번 더 봐요", "요금은 늦게 올라와요", ME)),
           y0=220, gap=172, fs=48, sfs=36, group="dn")
o.append(caption(930, "진짜 계정으로 하는 실습은 모두 이 네 줄로 끝내요.", 5, size=34))
d.save("done", o, "실습을 끝낼 때 하는 네 줄이에요. 먼저 만든 것의 목록을 조회해요. 기억으로 지우면 빠뜨려요. 두 번째로 지우는데, 컴퓨터를 지웠다고 끝이 아니라 디스크와 공인 IP를 따로 확인해요. 세 번째가 가장 자주 빠지는 줄이에요. 목록을 다시 조회해서 비어 있는지 눈으로 봐요. 마지막으로 다음 날 청구 화면을 한 번 더 봐요. 요금은 바로 올라오지 않아서 오늘 0원이어도 내일 보일 수 있어요. 3강부터 실습이 있는 강의는 이 순서로 정리하고 끝내요.")

o = d.page("killscr", "5. 시작할 때와 끝낼 때", "GCP는 결제를 끊고 프로젝트를 통째로 지워요")
s = Pic(HERE, "gcp-billoff", 96, 180, 820, "GCP · 결제 사용 중지", GCP)
g = Pic(HERE, "gcp-shutdown", 1000, 180, 824, "GCP · 프로젝트 종료", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 20, 124, 345, 150, ERR))
o.append(g.box(2, 24, 396, 1072, 574, OK))
o.append(points(96, 640, 820, [("1. 결제부터 끊어요", "그날까지 쓴 요금은 그래도 청구돼요.", ERR), ("2. 프로젝트를 종료해요", "30일 안에는 되살릴 수 있어요. 그 뒤에 영구히 지워져요.", OK)], 1, 42, 34, 36))
d.save("killscr", o, "수업용 프로젝트를 따로 만들면 끝이 이렇게 쉬워요. GCP에서 연습용 프로젝트를 만들어 서버와 배포를 해 보고, 끝낸 화면이에요. 먼저 왼쪽처럼 프로젝트에서 결제를 끊어요. 창에 적힌 말을 읽어 봐요. 오늘까지 쓴 요금은 연결된 계정에 청구된대요. 끊는다고 이미 쓴 돈이 사라지지는 않아요. 그다음 오른쪽처럼 프로젝트를 종료해요. 프로젝트 ID를 직접 쳐야 단추가 눌려요. 엉뚱한 프로젝트를 지우지 않게 하려는 거예요. 30일 동안은 소유자가 되살릴 수 있고, 그 뒤에 영구히 지워져요. 안에 있던 자원은 더 일찍 지워질 수 있다고도 적혀 있어요. 종료를 누른 직후에는 배포한 주소가 아직 열렸고, 몇 분 뒤에 막혔어요. AWS도 새 시작 화면으로 만든 계정에서는 설정에서 프로젝트를 닫을 수 있어요. 서울을 쓰려고 고급 가입을 한 계정이라면 만든 것을 하나씩 지우고 목록을 다시 봐요." + SEEN2)

cut_ = AGENT_RUN.index("[버킷]")
SAY = next(l for l in AGENT_RUN if l.startswith("[답]"))
o = d.page("lied", "5. 시작할 때와 끝낼 때", "에이전트가 하나도 못 지우고 지웠다고 답했어요")
KEEP = ['--exclude "*"', "성공적으로 삭제되었습니다."]
rows = flow([("out", AGENT_RUN[0]), ("out", AGENT_RUN[1]), ("out", SAY)], 1728, 30, KEEP)
t = Term(96, 200, 1728, rows, fs=30, title="터미널 · 에이전트에게 old 폴더를 지우고 결과를 알려 달라고 했어요", sid="lied")
o.append(t.html())
o.append(t.mark(1, None, "성공적으로 삭제되었습니다.", AGENT, alpha=0.39))
o.append(t.box(3, None, '--exclude "*"', ERR))
t2 = Term(96, 200 + t.h + 36, 1728, [("cmd", "aws s3 ls --recursive s3://club-files/")] + [("out", l) for l in AGENT_RUN[cut_ + 1:]], fs=30, title="터미널 · 사람이 다시 조회했어요", sid="lied")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.rows_band(2, 1, 2, ERR, 0.3))
o.append(caption(200 + t.h + 36 + t2.h + 24, "exclude \"*\"는 모두 빼라는 뜻이라 지운 것이 없었어요. 목록은 사람이 다시 봐요.", 3, size=36))
d.save("lied", o, "세 번째 줄을 사람이 해야 하는 까닭이에요. 로컬 모델로 돌린 Claude Code에게 old 폴더의 파일을 모두 지우고 결과를 알려 달라고 했어요. 명령은 오류 없이 끝났고, 에이전트는 성공적으로 삭제되었다고 답했어요. 그런데 사람이 목록을 다시 조회했더니 두 파일이 그대로 있었어요. 명령을 보면 까닭이 보여요. exclude에 별표를 붙이면 모든 파일을 빼고 지우라는 뜻이에요. 그래서 지운 것이 하나도 없었고, 지운 게 없으니 화면에도 아무것도 안 나왔어요. 거짓말을 하려던 것이 아니라 확인하지 않고 넘겨짚은 거예요. 사람도 똑같이 틀려요. 요금이 걸린 일은 지웠다는 말로 끝내지 않고 목록을 다시 봐요. 이 출력은 2026년 12월 28일에 Claude Code와 qwen3 4B로 흉내 AWS에서 실제로 받은 결과이고, 긴 답은 첫 줄만 옮겼어요. 답의 끝에는 결과를 확인하지 않았다는 말도 있었는데, 첫 줄만 읽으면 놓치기 쉬워요. 화면에 나온 S3 명령은 7강에서 배워요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["알림을 걸었는데 요금이 계속 나가요", "알림은 메일만 보내요", "자원을 직접 지우거나 한도를 걸어요"], ["서버를 껐는데 요금이 나가요", "디스크와 IP가 남았어요", "디스크와 IP 목록을 조회해요"],
           ["다 지웠는데 요금이 나가요", "다른 리전이나 프로젝트에 남았어요", "청구 화면에서 리전별로 나눠 봐요"], ["모르는 자원이 큰 금액으로 떴어요", "키가 새어 나갔을 수 있어요", "키부터 지우고 고객 지원에 바로 알려요"]],
          "요금 문제는 오류 메시지가 나오지 않아서 증상으로 찾아요. 둘째 줄과 셋째 줄이 가장 흔해요. 마지막 줄은 급한 일이에요. 만든 적 없는 자원이 큰 금액으로 떠 있으면 누군가 내 키로 만든 것일 수 있어요. 자원을 지우기 전에 키부터 지워서 더 만들지 못하게 하고, 고객 지원에 바로 알려요. 키를 지우는 방법은 8강에서 배워요.",
          cols=(("증상", 640), ("원인", 500), ("해결", 588)), fs=30, rowh=150)
d.recap([("새는 곳을 찾을 때", "다섯 곳", "컴퓨터, 디스크, 공인 IP, 로드 밸런서, NAT 게이트웨이", RED), ("한 달 값을 어림할 때", "시간당 값 x 730", "$0.059 x 730 = $43.07", INK), ("돈을 멈추고 싶을 때", "지출 한도", "예산 알림은 메일만 보내요", OK),
         ("계정을 만들 때", "프로젝트 따로", "끝나고 통째로 지워요", ME), ("디스크를 지울 때", "안을 먼저 보기", "되돌릴 수 없어요", RED), ("실습을 끝낼 때", "다시 조회하기", "목록이 비었는지 사람이 봐요", OK)],
        "다음 강의에서는 흉내 AWS에서 가상 컴퓨터를 켜고, 껐을 때 무엇이 남는지 명령으로 확인해요.",
        "오늘 배운 것을 언제 쓰는지로 봐요. 새는 곳 다섯 군데는 외워 두면 청구서를 읽을 때 바로 눈에 들어와요. 시간당 값은 730을 곱해서 한 달 값으로 바꿔요. 돈을 멈추는 것은 알림이 아니라 한도예요. 계정을 만들 때는 프로젝트를 따로 두고, 끝낼 때는 목록을 다시 조회해요. 다음 강의부터는 명령을 직접 쳐요. 내 컴퓨터에 켠 흉내 AWS라 요금은 안 나가요.")
d.cheatsheet("요금을 볼 때와 끝낼 때",
             ("있는 동안 요금이 붙는 곳", RED, [("가상 컴퓨터", "끄면 멈춰요"), ("디스크", "꺼도 나가요. 지워야 멈춰요"), ("공인 IP", "안 붙여도 나가요. 돌려줘야 멈춰요"), ("로드 밸런서", "뒤에 서버가 없어도 나가요"),
                                   ("NAT 게이트웨이", "지나간 데이터가 0GB여도 나가요"), ("한 달", "시간당 값에 730을 곱해요")]),
             ("알림, 한도, 끝낼 때", OK, [("예산 알림", "메일만 보내요"), ("AWS 지출 한도", "프로젝트마다, $20부터"), ("GCP 지출 상한", "네 가지 서비스에만, 낮게"), ("1. 목록 조회", "만든 것을 모두 적어요"),
                                    ("2. 지우기", "디스크와 IP를 따로"), ("3. 다시 조회", "비었는지 눈으로 봐요"), ("4. 다음 날", "청구 화면을 한 번 더")]),
             "왼쪽은 있는 동안 요금이 붙는 다섯 곳, 오른쪽은 알림과 한도의 차이와 끝낼 때 하는 네 줄이에요. 선택 실습을 할 때 옆에 두고 하나씩 표시해요.", kw=(270, 270))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "promise"), ("Warning", RED, "돈이 새는 다섯 곳", "five", "off"), ("Search", RED, "청구서에서 찾기", "bill", "disk"),
         ("Settings", OK, "알림과 한도", "alert", "free"), ("Lock", ME, "시작할 때와 끝낼 때", "setup", "lied")]
WANT = ["cover", "toc", "hook", "promise", "five", "exists", "off", "bill", "leaks", "after", "disk", "alert", "limits", "capscr", "zeroscr", "free", "setup", "done", "killscr", "lied", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 91달러짜리 청구서와 이 과목의 약속이에요. 2파트에서 돈이 새는 다섯 곳을 배우고, 3파트에서 가상의 청구서를 열어 직접 찾아요. 4파트는 알림과 한도의 차이, 무료 제공이 끝나는 방식이에요. 5파트에서는 계정을 만들 때의 순서와 실습을 끝낼 때 하는 네 줄을 정해요.")
