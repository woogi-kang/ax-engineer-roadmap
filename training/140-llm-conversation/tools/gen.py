"""Generates every slide of "대화 이어 가기" (LLM API와 프롬프팅 3강) and slides/deck.json.

Story: we tell the model our name and ask it back, and it answers with its own name. Part 1 shows why (every request is
read alone) and the big picture (our code stacks the talk in a list and sends it again). Part 2 is the three roles:
talk() stacks user and assistant, the order assistant gets the name back but adds up wrong, and a missing system rule.
Part 3 counts what stacking costs (prompt_eval_count 111, 170, 217; 33, 146, 456 without the rule) and meets the
4096-token window of 1강. Part 4 cuts the list with trim() and KEEP, and shows what KEEP 2 forgets. Part 5 compares
with a chat app and shows two mistakes (a role name typo, not stacking the answer). Part 6 is two real jobs: a drink
that is not on the menu, and shrinking a talk to a one-line summary.

Every terminal line is real: tools/gen_responses.py (README answers, 140-01..04) and tools/gen_slides_extra.py
(140-05..08) ran ollama (Python) 0.6.5 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, temperature 0, seed 7.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, framing, annotations, motion,
teaching, verify, review read for this deck):
1. one focal object a slide: the editor, the terminal or one diagram; the rest is a satellite
2. terms sit on the code as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide, the same as 1~2강: the customer's words (user) orange, the model's answer
   (assistant) teal, token counts blue, settings (KEEP, temperature) magenta, errors red; the system rule is slate
5. a comparison changes one thing (with and without the rule, KEEP 6 and 2, with and without the assistant line)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "대화 이어 가기", subject="LLM API와 프롬프팅", n=3)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, TOK, ERR, SET, SYS = OR, TEAL, BL, RED, MAG, SLATE
ROLEC = {"system": SYS, "user": Q, "assistant": A}
RUNN = " 출력은 ollama 파이썬 패키지 0.6.5와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요."


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def wordwrap(line, fs, width):
    """Breaks one long output line at spaces so that no word is cut in two (a terminal would cut anywhere)."""
    out, cur = [], ""
    for w in line.split(" "):
        if cur and tw(cur + " " + w, fs) > width - 52:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    return out + [cur]


def turns(text):
    """Turns of a talk output: [(customer, answer lines, tokens)]. An answer may hold blank lines."""
    out, cur = [], None
    for l in text.split("\n"):
        if l.startswith("손님: "):
            cur = [l[4:], [], None]
        elif cur and l.startswith("[이번에 읽은 토큰"):
            cur[2] = int(l.split()[-1].strip("]"))
            while cur[1] and not cur[1][-1].strip():
                cur[1].pop()
            out.append(tuple(cur))
            cur = None
        elif cur:
            cur[1].append(l.rstrip())
    return out


def pills(x, y, roles, order=None, fs=24, gap=10, attrs="", labels=None):
    """A row of message pills (system, user, assistant) in their role colors. Returns (html, right edge)."""
    o, cx = [], x
    for k, r in enumerate(roles):
        t = labels[k] if labels else r
        w = tw(t, fs) + 32
        c = ROLEC.get(r.split()[0], GRAY)
        o.append(p(f"position:absolute;left:{cx:.0f}px;top:{y}px;width:{w:.0f}px;box-sizing:border-box;padding:6px 0;text-align:center;border-radius:10px;background:{c};"
                   f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap", e(t), (rise(order) if order else "") + attrs))
        cx += w + gap
    return "".join(o), cx - gap


CHAT = src("chat.py")
FORGET = src("forget.py")
T2, T3, T4 = turns(O("140-02")), turns(O("140-03")), turns(O("140-04"))

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, roles in enumerate((["system", "user"], ["system", "user", "assistant", "user"], ["system", "user", "assistant", "user", "assistant", "user"])):
    h, _ = pills(1120, 330 + k * 140, roles, order=1 + k, fs=44, gap=14, labels=[{"system": "S", "user": "U", "assistant": "A"}[r] for r in roles])
    art.append(h)
d.cover(["대화", "이어 가기"], ["모델은 기억하지 않아요.", "우리 코드가 쌓아서 다시 보내요"], art,
        "오늘은 모델과 대화를 이어 가요. 오른쪽 그림의 한 줄이 모델에 한 번 보내는 리스트예요. S는 system 규칙, U는 손님 말, A는 모델의 답이에요. 턴이 지날수록 줄이 길어져요. 모델이 앞의 말을 기억하는 게 아니라, 우리 코드가 지금까지의 말을 모두 다시 보내기 때문이에요. 오늘은 이 리스트를 쌓고, 그 값을 재고, 너무 길어지면 잘라요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("forget", "1. 들어가기", "방금 이름을 말했는데 모델은 자기 이름을 대답해요")
lines = [w for l in O("140-01").split("\n") for w in wordwrap(l, 42, 1728)]
t1 = Term(96, 200, 1728, [("cmd", "uv run forget.py")] + out_rows("\n".join(lines), "ai"), fs=42, title="터미널", sid="forget")
o.append(t1.html())
o.append(t1.mark(1, 1, "지민이", Q))
o.append(t1.mark(2, t1.find("저는 Qwen"), "저는 Qwen(通義千問)입니다.", ERR))
o.append(caption(200 + t1.h + 50, "첫 질문에서 \"지민이에요\"라고 했는데, 두 번째 질문 \"제 이름이 뭐였죠?\"에는 모델 자기 이름을 말해요.", 3))
d.save("forget", o, "두 질문을 차례로 보냈어요. 첫 질문은 안녕하세요, 저는 지민이에요. 모델이 지민이라고 반갑게 인사해요. 두 번째 질문은 제 이름이 뭐였죠? 그런데 모델은 저는 Qwen이라고 자기 이름을 말해요. 지민이라는 말을 들은 적이 없으니, 질문을 모델의 이름을 묻는 말로 알아들은 거예요. 채팅 앱에서는 앞의 말을 기억하는 것 같았는데 왜 이럴까요? 오늘 첫 질문이에요. 답에 붙은 이모지는 모델이 쓴 그대로예요." + RUNN, part=("p1", "들어가기"))

o = d.page("forget_code", "1. 들어가기", "once()는 부를 때마다 새 리스트를 보내요")
c = Code(96, 200, 1100, FORGET, title="forget.py", fs=22, sid="forget_code", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find('messages=[{"role"'), '[{"role": "user", "content": text}]', Q))
for k, txt in enumerate(("안녕하세요, 저는 지민이에요.", "제 이름이 뭐였죠?")):
    y = 230 + k * 300
    o.append(p(f"position:absolute;left:1236px;top:{y}px;font-size:24px;font-weight:700;color:{GRAY};white-space:nowrap", f"{k + 1}번째 요청", fade(2 + k)))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:1236px;top:{y + 44}px;width:588px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFFFFF;border:3px solid {Q}">'
             + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{Q}", "user") + p(f"margin-top:6px;font-size:28px;color:{INK};white-space:nowrap", e(txt)) + '</div>')
o.append(tag(1236, 230 + 300 + 44 + 170, "지민은 이 요청 어디에도 없어요", ERR, 3))
o.append(caption(200 + c.h + 40, "서버는 요청 하나하나를 처음 보는 일로 받아요. 앞 요청에서 들은 말은 남지 않아요.", 4))
d.save("forget_code", o, "forget.py의 once 함수를 보면 까닭이 보여요. 부를 때마다 messages에 user 말 하나만 담은 새 리스트를 만들어 보내요. 오른쪽이 서버가 실제로 받은 두 요청이에요. 두 번째 요청에는 제 이름이 뭐였죠? 한 줄뿐이에요. 지민이라는 말은 첫 요청에만 있었고, 서버와 모델은 요청과 요청 사이에 아무것도 적어 두지 않아요. 그래서 모델은 매번 처음 만난 사람처럼 답해요. 2강의 ask 함수도 이렇게 매번 새 리스트를 보냈어요." + RUNN)

o = d.page("big", "1. 들어가기", "기억은 우리 코드가 리스트에 쌓아 다시 보내는 거예요")
ROWS = [["system", "user 1"], ["system", "user 1", "assistant 1", "user 2"], ["system", "user 1", "assistant 1", "user 2", "assistant 2", "user 3"]]
for k, roles in enumerate(ROWS):
    y = 240 + k * 185
    o.append(p(f"position:absolute;left:96px;top:{y + 4}px;width:110px;font-size:36px;line-height:1.45;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1 + k)))
    h, right = pills(220, y, roles, order=1 + k, fs=34)
    o.append(h)
    o.append(arrow(right + 20, y + 30, right + 110, y + 30, GRAY, 1 + k, 4, 14))
    o.append(p(f"position:absolute;left:{right + 126:.0f}px;top:{y + 5}px;font-family:{MONO};font-size:34px;line-height:1.45;font-weight:700;color:{A};white-space:nowrap", e(f"assistant {k + 1}"), fade(1 + k)))
o.append(caption(800, "서버에 보내는 리스트가 턴마다 길어져요. 모델이 쓴 답도 assistant로 넣어 다시 보내요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 1턴에는 system 규칙과 손님의 첫 말을 보내요. 모델이 답 1을 쓰면 우리 코드가 그 답을 assistant로 리스트에 넣어 둬요. 2턴에는 규칙, 손님 말 1, 답 1, 손님 말 2를 통째로 보내요. 3턴에는 여섯 칸이 가요. 모델은 매번 리스트 전체를 처음부터 읽으니, 앞의 말이 리스트에 있으면 아는 것처럼 답해요. 그래서 기억은 모델이 아니라 우리 코드의 리스트에 있어요. 2파트에서 이 리스트를 쌓는 코드를 봐요.")

# =====================================================================================================================
# part 2: 세 역할
# =====================================================================================================================
TALK = CHAT[CHAT.index("def talk"):CHAT.index('\n\n\nif __name__')]
o = d.page("talk", "2. 세 역할", "talk()는 손님 말과 모델 답을 둘 다 쌓아요")
c = Code(96, 200, 1728, TALK, title="chat.py", fs=26, sid="talk", path="~/llm-cafe")
o.append(c.html())
o.append(c.lsp(1, c.find('history.append({"role": "user"'), 1))
o.append(c.lsp(2, c.find("response = ollama.chat"), 5))
o.append(c.lsp(3, c.find('history.append({"role": "assistant"'), 1))
o.append(lspot_off(4))
o.append(c.mark(4, c.find('"role": "user"'), '"user"', Q))
o.append(c.mark(4, c.find('"role": "assistant"'), '"assistant"', A))
o.append(c.tag(4, c.find('"role": "assistant"'), "받은 답을 그대로 쌓아요", A))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 20}px;width:1728px;font-size:28px;color:{GRAY}", "전체 코드는 README 실습 2에 있어요. trim은 4파트에서 만드니, 지금은 messages=history로 둬요."))
o.append(why("받은 답을 assistant로 쌓아야 다음 요청에 앞의 대화가 같이 가요", 4))
d.save("talk", o, "chat.py의 talk 함수예요. 한 줄씩 볼게요. 먼저 손님 말을 role user로 history에 붙여요. 그다음 history를 trim으로 줄여서 ollama.chat에 보내요. trim은 4파트에서 봐요. 답이 오면 그 글자를 role assistant로 history에 또 붙여요. history는 함수 밖에서 만든 리스트라서, 파이썬 프로그래밍 9강에서 본 것처럼 함수 안에서 붙인 말이 밖에도 남아요. 그래서 다음 talk를 부를 때 앞의 말이 모두 같이 가요.", part=("p2", "세 역할"))

o = d.page("chat_run", "2. 세 역할", "세 번째 턴에도 지민이라는 이름이 리스트에 남아 있어요")
rows = [("cmd", "uv run chat.py")]
for cu, an, tk in T2:
    rows += [("you", "손님: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
t = Term(96, 200, 1728, rows, fs=34, title="터미널", sid="chat_run")
o.append(t.html())
o.append(t.mark(1, 1, "지민이에요", Q))
o.append(t.box(2, t.find("지민이에요.", 1), "지민", lt(A)))
for k in range(3):
    o.append(t.mark(3, t.find("[이번에 읽은 토큰", k), str(T2[k][2]), TOK))
o.append(caption(200 + t.h + 40, "모델은 그대로인데, 첫 말이 리스트에 같이 가니까 이름을 알아요.", 4))
d.save("chat_run", o, "talk를 세 번 불렀어요. 손님 말은 주황, 모델 답은 청록이에요. 첫 턴에 지민이라고 했고, 세 번째 턴에 제 이름이 뭐였죠?라고 물었더니 이번에는 지민이 나와요. 첫 말이 세 번째 요청의 리스트에도 들어 있어서예요. 파란 숫자는 턴마다 읽은 토큰이에요. 111, 170, 217로 늘어요. 이 숫자는 3파트에서 다시 봐요. 그런데 답을 잘 읽어 보면 맞지 않는 곳이 두 군데 있어요. 다음 장에서 봐요." + RUNN)

o = d.page("chat_wrong", "2. 세 역할", "이름은 남았지만 합계와 누가 누구인지는 틀렸어요")
rows_ = [[e(T2[1][0]), e(T2[1][1][0].removeprefix("도우미: ")), "라떼 4,500원 + 레몬 에이드 5,000원 = 9,500원"],
         [e(T2[2][0]), e(T2[2][1][0].removeprefix("도우미: ")), "손님 이름은 지민이에요 (말하는 사람이 바뀌었어요)"]]
o.append(table(96, 220, 1728, [("손님 말", 520), ("모델 답", 600), ("맞는 답", 608)], rows_, fs=34, rowh=200, colors={(0, 1): ERR, (1, 1): ERR, (0, 2): GR, (1, 2): GR}, attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 200) + 50, "기억하게 하는 일과 맞게 답하게 하는 일은 따로예요. 돈 계산은 5강에서 코드로 해요.", 2))
d.save("chat_wrong", o, "앞 장의 답에서 두 군데가 틀렸어요. 라떼 하나와 레몬 에이드 하나는 시스템 규칙의 가격으로 9,500원인데, 모델은 5,500원이라고 했어요. 1강에서 본 것처럼 모델은 숫자를 한 자리씩 고르니 셈을 자주 틀려요. 세 번째 답은 제 이름은 지민이에요예요. 이름은 기억했지만, 손님의 제 이름을 모델 자신의 이름처럼 말했어요. 리스트에 쌓으면 앞의 말을 볼 수는 있지만, 맞게 읽고 맞게 계산하는 건 다른 문제예요. 맞게 답하게 하는 방법은 4강부터 다루고, 돈 계산은 5강에서 코드로 해요. 내 컴퓨터에서 돌리면 합계가 9,500원으로 맞게 나오기도 해요. 그때는 이름 쪽만 짚고, 맞은 합계도 코드로 계산한 값은 아니라고 말해요.")

SYSLINE = 'SYSTEM = "' + CHAT.split('SYSTEM = "')[1].split('"\n')[0] + '"'
o = d.page("system", "2. 세 역할", "system 규칙이 없으면 우리 카페 도우미인 줄 몰라요")
c = Code(96, 200, 1728, SYSLINE, title="chat.py", fs=21, sid="system")
o.append(c.html())
o.append(c.mark(1, 0, "'우리 카페'의 주문 도우미", SYS, alpha=0.5))
ty = 200 + c.h + 30
r1 = [("you", "손님: " + T2[0][0])] + [("ai", l) for l in T2[0][1]] + [("dim", f"[이번에 읽은 토큰 {T2[0][2]}]")]
r2 = [("you", "손님: " + T3[0][0])] + [("ai", l.rstrip()) for l in T3[0][1]] + [("dim", f"[이번에 읽은 토큰 {T3[0][2]}]")]
t1 = Term(96, ty, 1728, r1, fs=28, title="규칙 있음 · 1턴", sid="system")
t2 = Term(96, ty + t1.h + 24, 1728, r2, fs=28, title='규칙 없음 · {"role": "system", "content": ""}', sid="system")
o += [f'<div{rise(1)}>' + t1.html() + '</div>', f'<div{rise(2)}>' + t2.html() + '</div>']
o.append(t1.mark(3, 1, "9,000원", A))
o.append(t2.mark(3, t2.find("도움을 드릴 수는 없어요"), "커피를 주문하는 데 도움을 드릴 수는 없어요.", ERR))
d.save("system", o, "맨 위가 chat.py의 시스템 규칙이에요. 우리 카페의 주문 도우미라는 역할, 메뉴 세 개와 가격, 해요체로 두 문장 안이라는 말투와 길이를 적었어요. 규칙이 있을 때 첫 턴은 라떼 두 잔 9,000원이라고 두 문장으로 답해요. content를 빈 글자로 바꾸고 같은 말을 보냈더니, 자기는 주문을 도울 수 없으니 카페에 가서 말하라고 해요. 모델은 리스트에 적힌 것만 알아요. 그래서 대화 내내 지킬 규칙은 role system으로 리스트 맨 앞에 한 번 둬요. 규칙이 없는 답에 붙은 이모지도 모델이 쓴 그대로예요." + RUNN)

# =====================================================================================================================
# part 3: 쌓을수록 늘어나는 토큰
# =====================================================================================================================
o = d.page("tokens", "3. 쌓을수록 늘어나는 토큰", "턴마다 읽는 토큰이 111, 170, 217로 늘어요")
SC = 5.4
for k, (cu, an, tk) in enumerate(T2):
    y = 220 + k * 205
    o.append(p(f"position:absolute;left:96px;top:{y + 18}px;width:200px;font-size:32px;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1 + k)))
    o.append(bar(300, y, tk * SC, 84, TOK, 1 + k, value=str(tk), fs=32))
    h, _ = pills(300, y + 98, ROWS[k], fs=28, order=1 + k)
    o.append(h)
o.append(caption(850, "답이 짧아도 앞의 말을 모두 다시 읽어서, 턴이 지날수록 한 번에 읽는 양이 커져요.", 4))
d.save("tokens", o, "chat.py가 턴마다 찍은 prompt_eval_count를 막대로 옮겼어요. 1턴은 규칙과 손님 말 하나라 111토큰이에요. 규칙이 길어서 짧은 말 하나에도 100토큰이 넘어요. 2턴은 170, 3턴은 217이에요. 막대 아래 칸이 그 턴에 보낸 리스트예요. 1강에서 본 것처럼 읽는 토큰이 늘면 답이 늦게 나오고, 클라우드 모델이라면 요금도 늘어요. 대화가 길어지면 이 막대가 계속 자라요." + RUNN, part=("p3", "쌓을수록 늘어나는 토큰"))

o = d.page("tokens_long", "3. 쌓을수록 늘어나는 토큰", "답이 길면 다음 턴에 읽을 토큰이 더 빨리 늘어요")
for k in range(3):
    y = 230 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y + 30}px;width:200px;font-size:32px;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1)))
    o.append(bar(520, y, T2[k][2] * 2.5, 56, TOK, 1, label_="규칙 있음", value=str(T2[k][2]), fs=28))
    o.append(bar(520, y + 72, T3[k][2] * 2.5, 56, GRAY, 2, label_="규칙 없음", value=str(T3[k][2]), fs=28))
o.append(caption(820, "규칙 없는 답은 이모지와 목록을 붙여 한 번에 10줄 넘게 써요. 그 답을 다음 턴이 모두 다시 읽어요.", 3))
d.save("tokens_long", o, "같은 세 턴을 규칙 없이 돌린 결과와 나란히 놓았어요. 1턴은 규칙이 없으니 33토큰으로 더 적어요. 그런데 2턴 146, 3턴 456으로 훨씬 빨리 늘어요. 규칙 없는 모델은 가격 짐작과 이모지, 목록을 붙여 길게 답했고, 그 긴 답이 assistant로 쌓여 다음 턴에 다시 읽히기 때문이에요. 해요체로 두 문장 안이라는 규칙 한 줄이 답 길이를 묶어서 리스트도 천천히 자라요. 시스템 규칙은 내용만이 아니라 비용도 정해요." + RUNN)

o = d.page("window", "3. 쌓을수록 늘어나는 토큰", "리스트가 4096토큰을 넘으면 넘친 만큼은 모델이 못 봐요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:290px;width:1728px;height:160px;border-radius:16px;display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;height:100%;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("system", 184, SYS), ("user 1", 150, Q), ("assistant 1", 220, A), ("user 2", 150, Q), ("assistant 2", 220, A), ("…", 224, GRAY),
                                    ("user 40", 180, Q), ("assistant 40", 220, A), ("user 41", 180, Q))) + '</div>')
# the window keeps the system rule (x 96..280) and the newest messages (x 800..1824); the oldest three (520px) fell out
# (Ollama v0.40.25 server/routes.go truncateNativeChatMessages, checked 2026-12-22)
o.append(outline(1, 90, 280, 196, 180, SET, width=6, r=18))
o.append(outline(1, 794, 280, 1036, 180, SET, width=6, r=18))
o.append(p(f"position:absolute;left:96px;top:222px;font-size:30px;font-weight:700;color:{SET};white-space:nowrap", "CONTEXT 4096 안에 남는 말: system 규칙과 최근 말", fade(1)))
o.append(f'<div{rise(2)} style="position:absolute;left:280px;top:490px;width:520px;height:150px;box-sizing:border-box;border-radius:16px;border:4px dashed {ERR};display:flex;align-items:center;justify-content:center">'
         + p(f"font-size:34px;font-weight:700;color:{ERR};white-space:nowrap", "빠진 말: 지민이라는 이름") + '</div>')
o.append(tag(834, 565, "오래된 말부터 빼고, 뺐다고 알려 주지 않아요", ERR, 2, size=34))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:710px;width:1728px;box-sizing:border-box;padding:36px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {SET}">'
         + p(f"font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", "얼마나 남길지는 우리가 먼저 정해요. 규칙과 최근 말만 보내면 읽는 토큰도 줄어요. 4파트의 trim()이 그 일을 해요.") + '</div>')
d.save("window", o, "1강에서 ollama ps의 CONTEXT 칸이 4096이었어요. 모델이 한 번에 볼 수 있는 토큰 수예요. 컴퓨터에 따라 더 크게 열리기도 하니 내 값은 ollama ps로 봐요. 턴마다 50토큰쯤 늘어나니, 이대로 수십 턴을 이어 가면 리스트가 이 창을 넘어요. 그러면 Ollama가 system 규칙과 마지막 말은 남기고 오래된 말부터 빼요. 뺐다고 알려 주지도 않아요. 손님 이름은 첫 말에 있었으니 이름부터 사라져요. 그래서 창이 넘칠 때까지 기다리지 않고, 얼마나 남길지 우리 코드로 정해요. 빼는 순서는 Ollama 0.40.25의 소스 코드에서 2026년 12월 22일에 확인했어요. 이튿날 창을 512토큰으로 줄이고 넘겨 보니 system 규칙은 지켰지만 첫 말의 이름은 몰랐어요. 띠의 칸 수와 40턴은 흐름을 보여 주려고 그린 그림이에요.")

# =====================================================================================================================
# part 4: 잘라 내기
# =====================================================================================================================
TRIM = CHAT[CHAT.index("KEEP = 6"):CHAT.index("\n\n\ndef talk")]
o = d.page("trim", "4. 잘라 내기", "trim()은 시스템 규칙과 최근 KEEP개만 남겨요")
c = Code(96, 200, 1728, TRIM, title="chat.py", fs=32, sid="trim", path="~/llm-cafe")
o.append(c.html())
li = c.find("return [history[0]]")
o.append(c.under(1, li, "[history[0]]", SYS))
o.append(c.under(2, li, "history[1:][-KEEP:]", SET))
o.append(c.mark(2, 0, "KEEP = 6", SET))
gy = 200 + c.h + 84
full = ["system", "user 1", "assistant 1", "user 2", "assistant 2", "user 3", "assistant 3", "user 4"]
h, right = pills(96, gy, full, fs=34, order=1)
o.append(h)
o.append(p(f"position:absolute;left:96px;top:{gy - 52}px;font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", "history (말 8개)", fade(1)))
h2, _ = pills(96, gy + 150, ["system", "assistant 1", "user 2", "assistant 2", "user 3", "assistant 3", "user 4"], fs=34, order=3)
o.append(h2)
o.append(p(f"position:absolute;left:96px;top:{gy + 98}px;font-size:28px;font-weight:700;color:{SET};white-space:nowrap", "trim(history) · 규칙 1개 + 최근 6개", fade(3)))
x_u1 = 96 + tw("system", 34) + 32 + 10
o.append(f'<div{fade(3)} style="position:absolute;left:{x_u1:.0f}px;top:{gy + 27}px;width:{tw("user 1", 34) + 32:.0f}px;height:6px;background:{ERR};box-shadow:0 0 0 2px #FFFFFF;transform:rotate(-8deg)"></div>')
d.save("trim", o, "trim은 두 조각을 이어 붙여요. history[0]은 맨 앞의 시스템 규칙이에요. history[1:]은 규칙 뒤의 말들이고, 거기에 [-KEEP:]을 붙이면 끝에서 KEEP개만 남아요. 파이썬 프로그래밍 2강에서 본 슬라이싱이에요. 아래 그림은 말이 8개 쌓였을 때예요. 규칙은 그대로 두고, 나머지 일곱 개 중 최근 여섯 개만 남아서 user 1이 빠져요. 규칙을 따로 떼어 남기니까 아무리 잘라도 규칙은 사라지지 않아요. 원본 history는 그대로이고 보내는 리스트만 줄어요. 아래 칸은 슬라이싱 결과를 보여 주려고 그린 그림이에요.", part=("p4", "잘라 내기"))

o = d.page("keep2", "4. 잘라 내기", "KEEP을 2로 줄이면 첫 말이 잘려 이름을 잊어요")
rows = [("cmd", "uv run chat.py   # KEEP = 2")]
for cu, an, tk in T4:
    rows += [("you", "손님: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
t = Term(96, 200, 1728, rows, fs=32, title="터미널", sid="keep2")
o.append(t.html())
o.append(t.box(1, t.find("모르겠어요"), "제 이름은 모르겠어요.", ERR))
gy = 200 + t.h + 50
o.append(p(f"position:absolute;left:96px;top:{gy + 5}px;font-size:30px;line-height:1.45;font-weight:700;color:{INK};white-space:nowrap", "3턴에 보낸 리스트", fade(2)))
h, _ = pills(380, gy, ["system", "assistant 2", "user 3"], fs=30, order=2)
o.append(h)
o.append(tag(960, gy + 27, "user 1(지민이에요)이 빠졌어요", ERR, 3, size=30))
d.save("keep2", o, "chat.py의 KEEP을 6에서 2로 바꿔 돌렸어요. 세 번째 턴의 답이 제 이름은 모르겠어요예요. 아래가 3턴에 실제로 보낸 리스트예요. 규칙 뒤로 최근 두 개, 직전의 모델 답과 지금 손님 말만 남아서 지민이에요가 든 첫 말이 잘렸어요. 2턴 답도 레몬 에이드 하나만 5,000원이라고 해요. 라떼 두 잔 주문이 든 말이 이미 빠졌기 때문이에요. KEEP을 얼마로 둘지는 대화가 얼마나 앞의 말을 쓰는지 보고 정해요." + RUNN)

o = d.page("keep_cmp", "4. 잘라 내기", "많이 자를수록 토큰은 줄지만 잊는 것도 늘어요")
for k in range(3):
    y = 230 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y + 30}px;width:200px;font-size:32px;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1)))
    o.append(bar(520, y, T2[k][2] * SC, 56, TOK, 1, label_="KEEP 6", value=str(T2[k][2]), fs=28))
    o.append(bar(520, y + 72, T4[k][2] * SC, 56, SET, 2, label_="KEEP 2", value=str(T4[k][2]), fs=28))
o.append(tag(520 + 136 * SC + 140, 230 + 2 * 190 + 100, "이름을 몰라요", ERR, 3))
o.append(caption(820, "1턴은 자를 것이 없어 같고, 3턴에서 81토큰 차이가 나요. 그 81토큰 안에 이름이 있었어요.", 3))
d.save("keep_cmp", o, "KEEP 6과 KEEP 2의 읽은 토큰을 나란히 놓았어요. 1턴은 아직 자를 말이 없어서 둘 다 111이에요. 2턴부터 갈라져서 3턴에는 217과 136이에요. 81토큰을 아꼈지만 그 대신 손님 이름을 잃었어요. 자르기는 토큰과 기억을 맞바꾸는 일이에요. 주문 도우미처럼 짧은 대화는 넉넉히 남기고, 길게 이어지는 상담은 6파트처럼 앞의 대화를 요약해서 줄이는 방법도 있어요." + RUNN)

# =====================================================================================================================
# part 5: 비교와 오류  (filled below from 140-05, 140-06)
# =====================================================================================================================
o = d.page("app", "5. 비교와 오류", "채팅 앱도 화면 뒤에서 대화 리스트를 다시 보내요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:210px;width:1000px;height:640px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:2px solid {LINE};padding:28px">'
         + p(f"font-size:22px;font-weight:700;color:{GRAY}", "채팅 앱 화면")
         + "".join(f'<div style="margin-top:18px;display:flex;flex-direction:row;justify-content:{"flex-end" if who == "u" else "flex-start"}">'
                   f'<p style="max-width:860px;padding:12px 20px;border-radius:16px;background:{Q if who == "u" else "#EAF6F7"};color:{"#FFFFFF" if who == "u" else INK};font-size:32px;line-height:1.4;white-space:nowrap">{e(txt)}</p></div>'
                   for cu, an, _ in T2 for who, txt in (("u", cu), ("a", an[0].removeprefix("도우미: "))))
         + '</div>')
o.append(arrow(1120, 530, 1250, 530, GRAY, 2, 5, 16))
o.append(p(f"position:absolute;left:1280px;top:220px;font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", "앱이 서버에 보내는 것", fade(2)))
for k, r in enumerate(["system", "user 1", "assistant 1", "user 2", "assistant 2", "user 3"]):
    h, _ = pills(1280, 285 + k * 95, [r], fs=34, order=2)
    o.append(h)
o.append(caption(890, "화면에는 말풍선만 보이고 규칙과 리스트는 안 보여요. 하는 일은 talk()와 같아요.", 3))
d.save("app", o, "매일 쓰는 채팅 앱과 비교해요. 왼쪽 같은 화면에서는 모델이 대화를 기억하는 것처럼 보여요. 하지만 대부분의 채팅 앱도 뒤에서는 오늘 만든 talk처럼 지금까지의 말을 리스트로 쌓아 다시 보내요. 화면에 안 보이는 시스템 규칙도 맨 앞에 붙어 있어요. 대화가 아주 길어지면 앱이 앞부분을 자르거나 요약하는 것도 같아요. 그래서 긴 대화 끝에서는 처음 말한 내용을 잊기도 해요. 왼쪽 말풍선은 2파트에서 받은 실제 대화를 옮겼고, 오른쪽 리스트는 그림이에요.", part=("p5", "비교와 오류"))

X5 = O("140-05").split("\n")
o = d.page("e_role", "5. 비교와 오류", "role에 없는 이름을 쓰면 오류 없이 그 말이 사라져요")
BOT = 'messages = [\n    {"role": "system", "content": SYSTEM},\n    {"role": "bot", "content": "라떼 두 잔 주세요."},\n]'
c = Code(96, 200, 1728, BOT, title="role 이름을 bot으로 적은 리스트", fs=30, sid="e_role")
o.append(c.html())
o.append(c.mark(1, 2, '"bot"', ERR))
ty = 200 + c.h + 30
t = Term(96, ty, 1728, [("ai", X5[1]), ("dim", X5[0])], fs=32, title="터미널 · 위 리스트를 보낸 결과", sid="e_role")
o.append(t.html())
o.append(t.box(2, 0, "중 선택해 주세요!", ERR))
o.append(t.mark(2, 1, X5[0].split()[-1].strip("]"), TOK))
X9 = {l.split(":")[0]: int(l.split()[-1].strip("]")) for l in O("140-09").split("\n")}
NB = int(X5[0].split()[-1].strip("]"))
by = ty + t.h + 50
for k, (lab, n, col) in enumerate((("user로 보냄", X9["user로 보냄"], Q), ("bot으로 보냄", NB, ERR), ("system만 보냄", X9["system만 보냄"], SYS))):
    o.append(bar(420, by + k * 72, n * 11, 54, col, 3, label_=lab, value=f"{n}토큰", fs=30))
d.save("e_role", o, f"role에 user 대신 bot이라고 적어 보냈어요. Ollama는 오류를 내지 않는데, 모델은 라떼 두 잔 주문에는 답하지 않고 메뉴 셋 중에 고르라고만 해요. 읽은 토큰을 보면 까닭이 보여요. 같은 말을 user로 보내면 {X9['user로 보냄']}토큰인데, bot으로 보내면 {NB}토큰이에요. 시스템 규칙만 보낸 {X9['system만 보냄']}토큰과 같아요. 모델에게 보낼 글을 만들 때 모르는 역할 이름의 말은 통째로 빠졌다는 뜻이에요. 모델은 규칙만 읽고 답한 거예요. role은 system, user, assistant 셋 중 하나로 써요." + RUNN)

T6 = turns(O("140-06"))
sent6 = O("140-06").strip().split("\n")[-1]
o = d.page("e_noanswer", "5. 비교와 오류", "모델 답을 쌓지 않으면 손님 말만 이어져서 앞 질문에 또 답해요")
c = Code(96, 200, 1728, '    answer = response.message.content\n    # history.append({"role": "assistant", "content": answer})  <- 이 줄을 뺐어요\n\n    # 맨 아래, talk()를 세 번 부른 뒤에 한 줄 더해요\n    print("보낸 역할:", *(m["role"] for m in history))', title="chat.py · 바꾼 두 곳", fs=22, sid="e_noanswer")
o.append(c.html())
o.append(c.mark(1, 1, '# history.append({"role": "assistant", "content": answer})', ERR, alpha=0.3))
rows = [("cmd", "uv run chat.py")]
for cu, an, tk in T6:
    rows += [("you", "손님: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
rows += [("out", sent6)]
ty = 200 + c.h + 24
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 26), title="터미널", sid="e_noanswer")
o.append(t.html())
o.append(t.box(2, t.find("모르겠어요. 지민이예요"), "제 이름은 모르겠어요. 지민이예요.", ERR))
o.append(t.mark(3, t.find("4,500 + 5,000"), "라떼 하나와 레몬 에이드 하나는 4,500 + 5,000 = 9,500원이에요.", ERR, alpha=0.3))
o.append(t.mark(4, len(t.rows) - 1, "system user user user", Q))
d.save("e_noanswer", o, "talk에서 assistant를 쌓는 줄을 주석으로 막고, 맨 아래에 리스트의 역할을 찍는 한 줄을 더해서 돌렸어요. 오류는 없고, 2턴은 오히려 9,500원으로 맞게 답했어요. 문제는 3턴이에요. 이름을 묻자 모르겠다고 했다가 지민이라고 하고, 묻지도 않은 합계를 또 말해요. 마지막 줄처럼 리스트에는 system 뒤로 손님 말만 세 개 이어져 있어서, 모델은 아직 답을 못 받은 질문이 쌓였다고 보고 앞 질문까지 한꺼번에 답한 거예요. 모델이 앞에서 무엇이라고 답했는지 모르니 앞뒤가 맞지 않는 대화가 돼요. 받은 답은 꼭 assistant로 쌓아요." + RUNN)

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
T7 = turns(O("140-07"))
o = d.page("x_menu", "6. 실제 상황", "메뉴에 없는 녹차 라떼는 없다고 하지만 말이 꼬였어요")
rows = []
for cu, an, tk in T7:
    rows += [("you", "손님: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
t = Term(96, 200, 1728, rows, fs=37, title="터미널 · chat.py의 talk()로 두 턴", sid="x_menu")
o.append(t.html())
o.append(t.mark(1, 1, "메뉴에 없어요. 아메리카노, 라떼, 레몬 에이드만 있어요.", A, alpha=0.3))
o.append(t.box(2, 1, "해요체는", ERR))
o.append(t.mark(3, t.find("4,000원"), "4,000원", A))
o.append(caption(200 + t.h + 50, "규칙 덕분에 메뉴 밖의 주문은 막았어요. 손님에게 바로 보이는 문장은 그래도 사람이 한 번 읽어요.", 4))
d.save("x_menu", o, "주문 도우미에게 메뉴에 없는 녹차 라떼를 주문했어요. 시스템 규칙에 메뉴가 셋뿐이라고 적어서, 모델은 메뉴에 없다고 하고 있는 메뉴 세 개를 알려 줘요. 여기까지는 좋아요. 그런데 문장이 해요체로 말해보면으로 시작하고, 녹차 라떼 자리에 해요체라는 말이 들어갔어요. 규칙에 적힌 해요체라는 낱말을 메뉴 이름처럼 써 버린 거예요. 작은 모델은 이런 실수를 해요. 이어서 아메리카노로 바꾸자 4,000원이라고 맞게 답해요. 대화가 이어지니까 그럼이 무엇을 가리키는지 알아들었어요." + RUNN, part=("p6", "실제 상황"))

X8 = O("140-08").split("\n")
o = d.page("x_summary", "6. 실제 상황", "대화를 요약해 줄이면 틀린 합계도 같이 남아요")
rows = [("out", X8[0])] + [("you", X8[1]), ("ai", X8[2]), ("dim", X8[3]), ("dim", X8[4])]
t = Term(96, 200, 1728, rows, fs=40, title="터미널 · 맛보기", sid="x_summary")
o.append(t.html())
o.append(t.mark(1, 0, "5,500원", ERR))
o.append(t.box(2, 2, "제 이름은 모르겠어요.", ERR))
o.append(t.mark(3, 3, X8[3].split()[-1].strip("]"), TOK))
gy = 200 + t.h + 60
o.append(bar(400, gy, T2[2][2] * 6, 80, TOK, 4, label_="말 6개 그대로", value=str(T2[2][2]), fs=28))
o.append(bar(400, gy + 105, int(X8[3].split()[-1].strip("]")) * 6, 80, TOK, 4, label_="요약 한 줄", value=X8[3].split()[-1].strip("]"), fs=28))
d.save("x_summary", o, f"대화가 길어질 때 쓰는 다른 방법을 맛보기로 해 봤어요. 2파트의 두 턴을 모델에게 한 문장으로 요약하게 하고, 그 요약을 시스템 규칙 뒤에 붙여서 말 두 개짜리 리스트로 보냈어요. 읽은 토큰은 {T2[2][2]}에서 {X8[3].split()[-1].strip(']')}로 줄었어요. 그런데 요약에 모델이 앞에서 틀린 5,500원이 그대로 들어갔어요. 이름도 요약에 있는데 이번에도 제 이름을 모델 자신의 이름으로 알아듣고 모르겠다고 해요. 요약은 틀린 내용까지 굳혀서 남겨요. 요약 방법은 LangChain과 LangGraph 과목의 메모리에서 제대로 다뤄요." + RUNN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([[f'<span style="font-family:{SANS}">{r_[0]}</span>', *r_[1:]] for r_ in [["두 번째 질문부터 앞 내용을 몰라요", "매번 새 리스트를 만들었어요", "history 하나에 쌓고 talk()에 넘겨요"],
           ["앞 질문에 또 답하고 앞뒤가 안 맞아요", "assistant 답을 history에 안 쌓았어요", "받은 답을 role assistant로 append"],
           ["오류는 없는데 손님 말을 무시해요", "role에 bot처럼 없는 이름을 썼어요", "system, user, assistant 중 하나로"],
           ["규칙을 자꾸 어기고 답이 길어요", "시스템 규칙이 없거나 잘렸어요", "trim()이 history[0]을 늘 남기는지 확인"],
           ["대화가 길수록 느려져요", "쌓인 말을 매번 다시 읽어요", "KEEP을 정해 오래된 말부터 잘라요"]]],
          "오늘 만난 증상을 한 표에 모았어요. 대화 코드의 실수는 대부분 오류 메시지가 없어요. 그래서 증상으로 찾아요. 이상하면 보낸 리스트의 role을 한 줄로 찍어 보세요. 5파트에서 본 system user user user처럼 바로 보여요.", fs=28, rowh=112)
d.recap([("규칙을 정해요", "system", '{"role": "system", "content": SYSTEM}', SYS),
         ("손님 말을 쌓아요", "user", 'history.append({"role": "user", ...})', Q),
         ("모델 답을 쌓아요", "assistant", 'history.append({"role": "assistant", ...})', A),
         ("비용을 봐요", "prompt_eval_count", "response.prompt_eval_count", TOK),
         ("오래된 말을 잘라요", "trim(), KEEP", "[history[0]] + history[1:][-KEEP:]", SET)],
        "다음 강의에서는 한 번 보내는 프롬프트 안을 역할, 지시, 자료, 출력 형식 네 칸으로 나눠 써요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 대화 내내 지킬 규칙은 system으로 맨 앞에 한 번 둬요. 손님 말은 user, 받은 답은 assistant로 history에 차례로 쌓아요. 쌓을수록 prompt_eval_count가 늘어나니 그 값을 보며 비용을 재요. 너무 길어지면 trim으로 규칙은 남기고 오래된 말부터 잘라요. 다음 강의에서는 한 번 보내는 글 자체를 잘 쓰는 방법을 배워요.")
d.cheatsheet("대화를 이어 가는 코드",
             ("세 역할", SYS, [("system", "대화 내내 지킬 규칙, 맨 앞에 한 번"), ("user", "사람이 한 말"), ("assistant", "모델이 한 말, 받은 답 그대로"),
                            ("history.append()", "말 하나를 리스트 끝에 붙여요"), ("messages=history", "쌓인 리스트를 통째로 보내요"), ("없는 role 이름", "오류 없이 그 말이 빠져요")]),
             ("길이와 비용", TOK, [("prompt_eval_count", "이번 요청에서 읽은 토큰"), ("CONTEXT 4096", "넘치면 오래된 말부터 빠져요"), ("history[0]", "시스템 규칙, 늘 남겨요"),
                                ("history[1:][-KEEP:]", "최근 KEEP개만"), ("KEEP을 줄이면", "토큰은 줄고 잊는 것은 늘어요"), ("요약해서 줄이기", "틀린 내용도 같이 남아요")]),
             "왼쪽은 세 역할과 리스트를 쌓는 코드, 오른쪽은 길이와 비용을 다루는 방법이에요. 4강부터는 이 리스트 안에 넣을 글을 잘 쓰는 방법을 배워요.", kw=(330, 330))

PARTS = [("Lightbulb", Q, "들어가기", "forget", "big"), ("Chat", A, "세 역할", "talk", "system"), ("Activity", TOK, "쌓을수록 늘어나는 토큰", "tokens", "window"),
         ("Settings", SET, "잘라 내기", "trim", "keep_cmp"), ("Warning", ERR, "비교와 오류", "app", "e_noanswer"), ("Star", A, "실제 상황", "x_menu", "x_summary")]
WANT = ["cover", "toc", "forget", "forget_code", "big", "talk", "chat_run", "chat_wrong", "system", "tokens", "tokens_long", "window", "trim", "keep2", "keep_cmp",
        "app", "e_role", "e_noanswer", "x_menu", "x_summary", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 이름을 잊는 모델과 그 까닭, 큰 그림이에요. 2파트는 talk로 user와 assistant를 쌓고 system 규칙을 둬요. 3파트는 쌓을수록 늘어나는 토큰과 컨텍스트 창이에요. 4파트는 trim과 KEEP으로 잘라 내요. 5파트는 채팅 앱과 비교하고, role 이름 오타와 답을 안 쌓은 실수를 봐요. 6파트는 메뉴에 없는 주문과 요약해서 줄이기예요.")
