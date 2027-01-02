"""Generates every slide of "대화 이어 가기" (LLM API와 프롬프팅 3강) and slides/deck.json.

Story: we tell the model our name and ask it back, and it answers with its own name. Part 1 shows why (every request is
read alone) and the big picture (our code stacks the messages in a list and sends it again). Part 2 is the three roles:
talk() stacks user and assistant, the order assistant gets the name back, and the same code run twice gives two different
totals (9,500 and 5,000); then a missing system rule. Part 3 counts what stacking costs (prompt_eval_count 109, 186, 254;
35, 272, 840 without the rule) and meets the 4096-token window of 1강. Part 4 cuts the list with trim() and KEEP, and
shows what KEEP 2 loses. Part 5 compares with a chat app and shows two mistakes (a role name typo, not stacking the
answer). Part 6 is two real jobs: a product that is not on the list, and shrinking a talk to a one-line summary.

Every terminal line is real: tools/gen_responses.py (140-01..04, 140-10) and tools/gen_slides_extra.py (140-05..09) ran
ollama (Python) 0.6.5 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, temperature 0, seed 7, on a Linux server
with 4 CPUs (GitHub Actions, 2027-01-02).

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
RUNN = " 오늘 화면의 답은 모두 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 2027년 1월 2일에 실제로 받은 결과예요. 실행할 때마다 답의 글자는 조금 달라질 수 있어요."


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
        if l.startswith("고객: "):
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
T2, T3, T4, T10 = turns(O("140-02")), turns(O("140-03")), turns(O("140-04")), turns(O("140-10"))
assert [[x[2] for x in T] for T in (T2, T3, T4)] == [[109, 186, 254], [35, 272, 840], [109, 154, 130]]  # 화면 글과 노트에 적은 수

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, roles in enumerate((["system", "user"], ["system", "user", "assistant", "user"], ["system", "user", "assistant", "user", "assistant", "user"])):
    h, _ = pills(1120, 330 + k * 140, roles, order=1 + k, fs=44, gap=14, labels=[{"system": "S", "user": "U", "assistant": "A"}[r] for r in roles])
    art.append(h)
d.cover(["대화", "이어 가기"], ["주고받은 메시지를 쌓아서", "요청마다 함께 보내요"], art,
        "오늘은 모델과 대화를 이어 가요. 오른쪽 그림에서 한 줄이 모델에 한 번 보내는 리스트예요. S는 system 규칙, U는 고객의 메시지, A는 모델의 답이에요. 아래로 갈수록 줄이 길어지죠. 모델 서버는 앞의 요청을 보관하지 않아서, 우리 코드가 지금까지의 메시지를 매번 함께 보내야 해요. 이 리스트를 쌓고, 읽는 토큰을 재고, 너무 길어지면 자르는 코드까지 만들어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("forget", "1. 들어가기", "방금 이름을 말했는데 \"저는 Qwen입니다\"라고 답해요")
lines = [w for l in O("140-01").split("\n") for w in wordwrap(l, 42, 1728)]
t1 = Term(96, 200, 1728, [("cmd", "uv run forget.py")] + out_rows("\n".join(lines), "ai"), fs=42, title="터미널", sid="forget")
o.append(t1.html())
o.append(t1.mark(1, 1, "지민이", Q))
o.append(t1.mark(2, t1.find("저는 Qwen"), "저는 Qwen(通義千問)입니다.", ERR))
o.append(caption(200 + t1.h + 50, "\"저는 지민이에요\"라고 인사한 다음 \"제 이름이 뭐였죠?\"라고 물었어요.", 3))
d.save("forget", o, "상품 화면에 붙일 주문 도우미를 시험하려고 메시지 두 개를 차례로 보냈어요. 안녕하세요, 저는 지민이에요라고 인사하니 모델도 지민이라고 반갑게 답해요. 이어서 제 이름이 뭐였죠?라고 물었더니 저는 Qwen입니다라고 해요. 두 번째 요청에는 지민이라는 글자가 없어서, 모델 자신의 이름을 묻는 질문으로 읽은 거예요. 채팅 앱에서는 앞의 말을 잘 이어받는데 왜 여기서는 안 될까요? 답에 섞인 중국어와 이모지도 모델이 쓴 그대로예요." + RUNN, part=("p1", "들어가기"))

o = d.page("forget_code", "1. 들어가기", "once()는 호출할 때마다 새 리스트를 보내요")
c = Code(96, 200, 1100, FORGET, title="forget.py", fs=22, sid="forget_code", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find('messages=[{"role"'), '[{"role": "user", "content": text}]', Q))
for k, txt in enumerate(("안녕하세요, 저는 지민이에요.", "제 이름이 뭐였죠?")):
    y = 230 + k * 300
    o.append(p(f"position:absolute;left:1236px;top:{y}px;font-size:24px;font-weight:700;color:{GRAY};white-space:nowrap", f"{k + 1}번째 요청", fade(2 + k)))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:1236px;top:{y + 44}px;width:588px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFFFFF;border:3px solid {Q}">'
             + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{Q}", "user") + p(f"margin-top:6px;font-size:28px;color:{INK};white-space:nowrap", e(txt)) + '</div>')
o.append(tag(1236, 230 + 300 + 44 + 170, "이 요청에는 지민이라는 글자가 없어요", ERR, 3))
o.append(caption(200 + c.h + 40, "서버는 요청을 하나씩 따로 처리해요. 앞 요청의 내용은 다음 요청에 남지 않아요.", 4))
d.save("forget_code", o, "forget.py의 once 함수에 이유가 있어요. 호출할 때마다 messages에 user 메시지 하나만 담은 새 리스트를 만들어 보내요. 오른쪽이 서버가 받은 두 요청이에요. 두 번째 요청에는 제 이름이 뭐였죠? 한 줄뿐이죠. 지민이라는 글자는 첫 요청에만 있었고, 서버는 요청과 요청 사이에 아무것도 저장해 두지 않아요. 2강에서 만든 ask 함수도 똑같이 매번 새 리스트를 보냈어요. 질문 하나로 끝나는 일이라면 이 방식으로 충분해요.")

o = d.page("big", "1. 들어가기", "지금까지의 메시지를 리스트에 쌓아 매번 다시 보내요")
ROWS = [["system", "user 1"], ["system", "user 1", "assistant 1", "user 2"], ["system", "user 1", "assistant 1", "user 2", "assistant 2", "user 3"]]
for k, roles in enumerate(ROWS):
    y = 240 + k * 185
    o.append(p(f"position:absolute;left:96px;top:{y + 4}px;width:110px;font-size:36px;line-height:1.45;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1 + k)))
    h, right = pills(220, y, roles, order=1 + k, fs=34)
    o.append(h)
    o.append(arrow(right + 20, y + 30, right + 110, y + 30, GRAY, 1 + k, 4, 14))
    o.append(p(f"position:absolute;left:{right + 126:.0f}px;top:{y + 5}px;font-family:{MONO};font-size:34px;line-height:1.45;font-weight:700;color:{A};white-space:nowrap", e(f"assistant {k + 1}"), fade(1 + k)))
o.append(caption(800, "턴마다 리스트가 두 개씩 길어져요. 모델이 쓴 답도 assistant로 넣어서 다시 보내요.", 4))
d.save("big", o, "고객의 메시지 하나와 그 답을 묶어 한 턴이라고 할게요. 1턴에는 system 규칙과 고객의 첫 메시지를 보내요. 모델이 답하면 우리 코드가 그 답을 assistant로 리스트에 넣어요. 2턴에는 규칙, 질문 1, 답 1, 질문 2를 함께 보내고, 3턴에는 모두 여섯 개를 보내요. 모델은 매번 리스트를 처음부터 읽어요. 앞의 메시지가 리스트에 있으면 그 내용을 보고 답할 수 있는 거죠. 2파트에서 이 리스트를 쌓는 코드를 만들어요.")

# =====================================================================================================================
# part 2: 세 역할
# =====================================================================================================================
TALK = CHAT[CHAT.index("def talk"):CHAT.index('\n\n\nif __name__')]
o = d.page("talk", "2. 세 역할", "talk()는 고객의 메시지와 모델의 답을 모두 쌓아요")
c = Code(96, 200, 1728, TALK, title="chat.py", fs=26, sid="talk", path="~/llm-shop")
o.append(c.html())
o.append(c.lsp(1, c.find('history.append({"role": "user"'), 1))
o.append(c.lsp(2, c.find("response = ollama.chat"), 5))
o.append(c.lsp(3, c.find('history.append({"role": "assistant"'), 1))
o.append(lspot_off(4))
o.append(c.mark(4, c.find('"role": "user"'), '"user"', Q))
o.append(c.mark(4, c.find('"role": "assistant"'), '"assistant"', A))
o.append(c.tag(4, c.find('"role": "assistant"'), "받은 답을 그대로 넣어요", A))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 20}px;width:1728px;font-size:28px;color:{GRAY}", "전체 코드는 README 실습 2번에 있어요. trim은 4파트에서 만들어요. 지금은 messages=history로 실행해요."))
o.append(why("모델의 답까지 넣어야 다음 질문이 무엇을 가리키는지 알 수 있어요", 4))
d.save("talk", o, "chat.py의 talk 함수를 위에서부터 볼게요. 먼저 고객의 메시지를 role user로 history에 넣어요. 그다음 history를 ollama.chat에 보내요. 화면에는 trim이 있는데 4파트에서 만드니까 지금은 history를 그대로 보낸다고 생각하면 돼요. 답이 오면 role assistant로 history에 넣어요. history는 함수 밖에서 만든 리스트예요. 파이썬 프로그래밍 9강에서 본 것처럼 함수 안에서 append하면 밖의 리스트도 바뀌어요. 그래서 talk를 다시 호출할 때 앞의 메시지가 모두 들어 있어요.", part=("p2", "세 역할"))

o = d.page("chat_run", "2. 세 역할", "세 번째 질문에는 지민이라는 이름으로 답해요")
rows = [("cmd", "uv run chat.py")]
for cu, an, tk in T2:
    rows += [("you", "고객: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
t = Term(96, 200, 1728, rows, fs=34, title="터미널", sid="chat_run")
o.append(t.html())
o.append(t.mark(1, 1, "지민이에요", Q))
o.append(t.box(2, t.find("지민이예요"), "지민", lt(A)))
for k in range(3):
    o.append(t.mark(3, t.find("[이번에 읽은 토큰", k), str(T2[k][2]), TOK))
o.append(caption(200 + t.h + 40, "첫 메시지가 세 번째 요청에도 들어 있어서 이름을 답했어요.", 4))
d.save("chat_run", o, "talk를 세 번 호출했어요. 주황이 고객의 메시지, 청록으로 표시한 것이 모델의 답이에요. 첫 턴에 지민이라고 말했고, 세 번째 턴에 이름을 묻자 지민이예요라고 답해요. 첫 메시지가 세 번째 요청에도 들어 있었기 때문이에요. 파란 숫자는 턴마다 읽은 토큰이고 109, 186, 254로 늘어요. 3파트에서 다시 볼게요. 꼭 쓰실 거예요라는 어색한 말도 세 번 모두 나왔어요. 모델의 답도 쌓여서 다음 요청에 들어가니, 첫 답의 말투가 뒤의 답까지 이어지기 쉬워요.")

o = d.page("chat_wrong", "2. 세 역할", "같은 코드를 다시 실행하니 합계가 달라졌어요")
ans_ = lambda T: [e(T[1][1][0].removeprefix("도우미: ")), e(" ".join(l.removeprefix("도우미: ").strip() for l in T[2][1]))]  # noqa: E731
rows_ = [["첫 번째 실행"] + ans_(T2), ["두 번째 실행"] + ans_(T10)]
assert "9,500원" in rows_[0][1] and "5,000원" in rows_[1][1]
o.append(table(96, 220, 1728, [("chat.py", 300), (e(T2[1][0]), 714), (e(T2[2][0]), 714)], rows_, fs=34, rowh=200, colors={(0, 1): GR, (1, 1): ERR}, attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 200) + 50, "맞는 합계는 4,500원 + 5,000원 = 9,500원이에요. 금액은 코드로 계산해요.", 2))
d.save("chat_wrong", o, "chat.py를 고치지 않고 한 번 더 실행했어요. 이름은 두 번 모두 지민이라고 답했어요. 그런데 합계가 달라졌죠. 첫 번째는 9,500원으로 맞았고, 두 번째는 5,000원이라고 했어요. 스프링노트와 볼펜의 가격은 system 규칙에 적혀 있었고 temperature와 seed도 같았어요. 메시지를 쌓으면 앞의 내용을 읽을 수는 있지만 계산까지 맞는다는 보장은 없어요. 한 번 맞았다고 믿지 말고, 금액은 코드로 계산해요. 5강에서 모델에게는 상품과 개수만 받고 합계를 코드로 구해요.")

SYSLINE = 'SYSTEM = "' + CHAT.split('SYSTEM = "')[1].split('"\n')[0] + '"'
o = d.page("system", "2. 세 역할", "system 규칙이 없으면 무엇을 파는 곳인지 몰라요")
c = Code(96, 200, 1728, SYSLINE, title="chat.py", fs=21, sid="system")
o.append(c.html())
o.append(c.mark(1, 0, "'우리 문구'의 주문 도우미", SYS, alpha=0.5))
ty = 200 + c.h + 30
r1 = [("you", "고객: " + T2[0][0])] + [("ai", l) for l in T2[0][1]] + [("dim", f"[이번에 읽은 토큰 {T2[0][2]}]")]
r2 = [("you", "고객: " + T3[0][0])] + [("ai", w) for l in T3[0][1][:2] for w in wordwrap(l.rstrip(), 28, 1728)] + [("dim", f"… ({len(T3[0][1]) - 2}줄 줄였어요)"), ("dim", f"[이번에 읽은 토큰 {T3[0][2]}]")]
t1 = Term(96, ty, 1728, r1, fs=28, title="규칙 있음 · 1턴", sid="system")
t2 = Term(96, ty + t1.h + 24, 1728, r2, fs=28, title='규칙 없음 · {"role": "system", "content": ""}', sid="system")
o += [f'<div{rise(1)}>' + t1.html() + '</div>', f'<div{rise(2)}>' + t2.html() + '</div>']
o.append(t1.mark(3, 1, "9,000원", A))
o.append(t2.mark(3, t2.find("물리적인 제품이 아니고"), "물리적인 제품이 아니고, 온라인 서비스", ERR))
d.save("system", o, "맨 위가 chat.py의 system 규칙이에요. 우리 문구의 주문 도우미라는 역할, 상품 세 개와 가격, 말투와 길이를 적었어요. 규칙이 있을 때는 스프링노트 두 개가 9,000원이라고 답해요. content를 빈 문자열로 바꾸고 같은 메시지를 보냈더니, 스프링노트는 물리적인 제품이 아니고 온라인 서비스라서 줄 수 없다고 해요. 우리가 무엇을 파는 쇼핑몰인지 어디에도 적혀 있지 않으니까요. 대화 내내 지킬 규칙은 role system으로 리스트 맨 앞에 한 번 둬요. 규칙이 없는 답은 길어서 뒷부분을 줄였어요.")

# =====================================================================================================================
# part 3: 쌓을수록 늘어나는 토큰
# =====================================================================================================================
o = d.page("tokens", "3. 쌓을수록 늘어나는 토큰", "턴마다 읽는 토큰이 109, 186, 254로 늘어요")
SC = 5.4
for k, (cu, an, tk) in enumerate(T2):
    y = 220 + k * 205
    o.append(p(f"position:absolute;left:96px;top:{y + 18}px;width:200px;font-size:32px;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1 + k)))
    o.append(bar(300, y, tk * SC, 84, TOK, 1 + k, value=str(tk), fs=32))
    h, _ = pills(300, y + 98, ROWS[k], fs=28, order=1 + k)
    o.append(h)
o.append(caption(850, "질문이 짧아도 앞의 메시지를 모두 다시 읽어서 턴마다 70토큰쯤 늘어나요.", 4))
d.save("tokens", o, "chat.py가 턴마다 출력한 prompt_eval_count를 막대로 그렸어요. 1턴은 규칙과 첫 메시지라서 109토큰이에요. 짧은 주문 한 줄인데도 100토큰이 넘는 건 규칙이 길기 때문이에요. 2턴은 186, 3턴은 254예요. 막대 아래가 그 턴에 보낸 리스트예요. 읽는 토큰이 늘면 답이 늦게 나와요. 클라우드 API는 읽은 토큰에도 요금을 매기니까, 세 턴의 요금은 이 세 막대를 모두 더해서 계산해요.", part=("p3", "쌓을수록 늘어나는 토큰"))

o = d.page("tokens_long", "3. 쌓을수록 늘어나는 토큰", "답이 길면 다음 턴에 읽을 토큰이 더 빨리 늘어요")
for k in range(3):
    y = 230 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y + 30}px;width:200px;font-size:32px;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1)))
    o.append(bar(520, y, T2[k][2] * 1.3, 56, TOK, 1, label_="규칙 있음", value=str(T2[k][2]), fs=28))
    o.append(bar(520, y + 72, T3[k][2] * 1.3, 56, GRAY, 2, label_="규칙 없음", value=str(T3[k][2]), fs=28))
o.append(caption(820, f"규칙이 없을 때 두 번째 답은 {len(T3[1][1])}줄이었어요. 세 번째 턴에는 이 답도 모두 다시 읽어요.", 3))
d.save("tokens_long", o, "같은 세 메시지를 규칙 없이 보낸 결과와 비교했어요. 1턴에서는 규칙이 없는 쪽이 35토큰으로 더 적어요. 그런데 2턴은 272, 3턴은 840으로 규칙이 있을 때를 훌쩍 넘어요. 규칙이 없는 모델은 제목과 목록, 이모지를 붙여 길게 답했고, 그 긴 답이 assistant로 쌓여 다음 턴에 다시 들어갔어요. 답을 두 문장으로 정해 두면 다음 턴에 읽을 토큰도 줄어요.")

o = d.page("window", "3. 쌓을수록 늘어나는 토큰", "4096토큰이 넘으면 오래된 메시지부터 빠져요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:290px;width:1728px;height:160px;border-radius:16px;display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;height:100%;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:28px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("system", 184, SYS), ("user 1", 150, Q), ("assistant 1", 220, A), ("user 2", 150, Q), ("assistant 2", 220, A), ("…", 224, GRAY),
                                    ("user 40", 180, Q), ("assistant 40", 220, A), ("user 41", 180, Q))) + '</div>')
# the window keeps the system rule (x 96..280) and the newest messages (x 800..1824); the oldest three (520px) fell out
# (Ollama v0.40.25 server/routes.go truncateNativeChatMessages, checked 2026-12-22)
o.append(outline(1, 90, 280, 196, 180, SET, width=6, r=18))
o.append(outline(1, 794, 280, 1036, 180, SET, width=6, r=18))
o.append(p(f"position:absolute;left:96px;top:222px;font-size:30px;font-weight:700;color:{SET};white-space:nowrap", "CONTEXT 4096 안에 남는 것: system 규칙과 최근 메시지", fade(1)))
o.append(f'<div{rise(2)} style="position:absolute;left:280px;top:490px;width:520px;height:150px;box-sizing:border-box;border-radius:16px;border:4px dashed {ERR};display:flex;align-items:center;justify-content:center">'
         + p(f"font-size:34px;font-weight:700;color:{ERR};white-space:nowrap", "빠진 메시지: 이름과 첫 주문") + '</div>')
o.append(tag(834, 565, "메시지를 빼도 오류나 안내가 없어요", ERR, 2, size=34))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:710px;width:1728px;box-sizing:border-box;padding:36px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {SET}">'
         + p(f"font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", "창이 넘치기 전에 무엇을 보낼지 직접 정해요. 4파트의 trim()은 규칙과 최근 메시지만 보내요.") + '</div>')
d.save("window", o, "1강에서 ollama ps의 CONTEXT 열에 4096이 나왔어요. 모델이 한 번에 읽을 수 있는 토큰 수이고, 그래픽 메모리가 큰 컴퓨터에서는 더 크게 열려요. 턴마다 70토큰쯤 늘어나니 수십 번 주고받으면 이 창을 넘어요. 그때 Ollama는 system 규칙과 마지막 메시지를 남기고 오래된 메시지부터 빼요. 오류나 안내가 나오지 않아서 모르고 지나치기 쉬워요. 이름과 첫 주문은 맨 앞에 있으니 가장 먼저 빠지죠. 그래서 창이 넘치기 전에 무엇을 보낼지 우리 코드로 정해요. 빼는 순서는 Ollama 0.40.25의 소스 코드에서 2026년 12월 22일에 확인했어요. 띠의 개수와 41번째 메시지는 설명하려고 그린 예예요.")

# =====================================================================================================================
# part 4: 잘라 내기
# =====================================================================================================================
TRIM = CHAT[CHAT.index("KEEP = 6"):CHAT.index("\n\n\ndef talk")]
o = d.page("trim", "4. 잘라 내기", "trim()은 시스템 규칙과 최근 KEEP개만 남겨요")
c = Code(96, 200, 1728, TRIM, title="chat.py", fs=32, sid="trim", path="~/llm-shop")
o.append(c.html())
li = c.find("return [history[0]]")
o.append(c.under(1, li, "[history[0]]", SYS))
o.append(c.under(2, li, "history[1:][-KEEP:]", SET))
o.append(c.mark(2, 0, "KEEP = 6", SET))
gy = 200 + c.h + 84
full = ["system", "user 1", "assistant 1", "user 2", "assistant 2", "user 3", "assistant 3", "user 4"]
h, right = pills(96, gy, full, fs=34, order=1)
o.append(h)
o.append(p(f"position:absolute;left:96px;top:{gy - 52}px;font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", "history (메시지 8개)", fade(1)))
h2, _ = pills(96, gy + 150, ["system", "assistant 1", "user 2", "assistant 2", "user 3", "assistant 3", "user 4"], fs=34, order=3)
o.append(h2)
o.append(p(f"position:absolute;left:96px;top:{gy + 98}px;font-size:28px;font-weight:700;color:{SET};white-space:nowrap", "trim(history) · 규칙 1개 + 최근 6개", fade(3)))
x_u1 = 96 + tw("system", 34) + 32 + 10
o.append(f'<div{fade(3)} style="position:absolute;left:{x_u1:.0f}px;top:{gy + 27}px;width:{tw("user 1", 34) + 32:.0f}px;height:6px;background:{ERR};box-shadow:0 0 0 2px #FFFFFF;transform:rotate(-8deg)"></div>')
d.save("trim", o, "trim은 리스트 두 개를 이어 붙여요. history[0]은 맨 앞의 시스템 규칙이에요. history[1:]은 규칙 뒤의 메시지들이고, 여기에 [-KEEP:]을 붙이면 끝에서 KEEP개만 남아요. 파이썬 프로그래밍 2강에서 배운 슬라이싱이에요. 아래는 메시지가 여덟 개일 때예요. 규칙은 그대로 두고 나머지 일곱 개 가운데 최근 여섯 개를 남기니 user 1이 빠져요. 규칙을 따로 떼어 붙이기 때문에 KEEP을 줄여도 규칙은 남아요. history에는 대화가 모두 그대로 있고 보내는 리스트만 짧아져요.", part=("p4", "잘라 내기"))

o = d.page("keep2", "4. 잘라 내기", "KEEP을 2로 줄이면 이름이 든 첫 메시지가 빠져요")
rows = [("cmd", "uv run chat.py   # KEEP = 2")]
for cu, an, tk in T4:
    rows += [("you", "고객: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
t = Term(96, 200, 1728, rows, fs=32, title="터미널", sid="keep2")
o.append(t.html())
o.append(t.box(1, t.find("모르겠어요"), "제 이름은 모르겠어요.", ERR))
gy = 200 + t.h + 50
o.append(p(f"position:absolute;left:96px;top:{gy + 5}px;font-size:30px;line-height:1.45;font-weight:700;color:{INK};white-space:nowrap", "3턴에 보낸 리스트", fade(2)))
h, _ = pills(380, gy, ["system", "assistant 2", "user 3"], fs=30, order=2)
o.append(h)
o.append(tag(960, gy + 27, "이름과 첫 주문이 든 user 1이 빠졌어요", ERR, 3, size=30))
d.save("keep2", o, "KEEP을 6에서 2로 바꿔 실행했어요. 세 번째 질문에 제 이름은 모르겠어요라고 답하죠. 아래가 3턴에 보낸 리스트예요. 규칙 뒤로 직전 답과 이번 질문만 남아서, 지민이에요가 든 첫 메시지가 빠졌어요. 스프링노트 두 개를 주문한 메시지는 2턴부터 빠져 있었고, 그때 합계도 볼펜 하나 값인 5,000원으로 나왔어요. KEEP은 고객이 앞의 내용을 얼마나 다시 꺼내는지 보고 정해요.")

o = d.page("keep_cmp", "4. 잘라 내기", "124토큰을 줄인 대신 이름을 답하지 못해요")
SC2 = 4.4
for k in range(3):
    y = 230 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y + 30}px;width:200px;font-size:32px;font-weight:700;color:{INK}", f"{k + 1}턴", fade(1)))
    o.append(bar(520, y, T2[k][2] * SC2, 56, TOK, 1, label_="KEEP 6", value=str(T2[k][2]), fs=28))
    o.append(bar(520, y + 72, T4[k][2] * SC2, 56, SET, 2, label_="KEEP 2", value=str(T4[k][2]), fs=28))
o.append(tag(520 + T4[2][2] * SC2 + 110, 230 + 2 * 190 + 100, "이름을 답하지 못해요", ERR, 3))
o.append(caption(820, f"3턴에서 {T2[2][2] - T4[2][2]}토큰이 줄었어요. 빠진 메시지 안에 이름이 있었어요.", 3))
d.save("keep_cmp", o, "KEEP이 6일 때와 2일 때 읽은 토큰이에요. 1턴에는 자를 메시지가 없어서 둘 다 109예요. 3턴에는 254와 130으로 124토큰이 차이 나요. 그만큼 덜 읽었지만 고객의 이름은 답하지 못했어요. 주문 상담처럼 몇 번 주고받고 끝나는 대화는 넉넉히 남기고, 길게 이어지는 상담은 오래된 메시지를 빼거나 요약해요. 이름이나 주문 번호처럼 계속 필요한 값은 대화에서 찾지 말고 데이터베이스에서 읽어 규칙 뒤에 붙이면 잘려 나가지 않아요.")

# =====================================================================================================================
# part 5: 비교와 오류  (filled below from 140-05, 140-06)
# =====================================================================================================================
o = d.page("app", "5. 비교와 오류", "채팅 앱도 화면 뒤에서 대화 리스트를 다시 보내요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:210px;width:1000px;height:640px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:2px solid {LINE};padding:28px">'
         + p(f"font-size:22px;font-weight:700;color:{GRAY}", "채팅 앱 화면")
         + "".join(f'<div style="margin-top:18px;display:flex;flex-direction:row;justify-content:{"flex-end" if who == "u" else "flex-start"}">'
                   f'<p style="max-width:860px;padding:12px 20px;border-radius:16px;background:{Q if who == "u" else "#EAF6F7"};color:{"#FFFFFF" if who == "u" else INK};font-size:32px;line-height:1.4;white-space:nowrap">{e(txt)}</p></div>'
                   for cu, an, _ in T2 for who, txt in (("u", cu), ("a", an[-1 if "이름" in cu else 0].removeprefix("도우미: "))))
         + '</div>')
o.append(arrow(1120, 530, 1250, 530, GRAY, 2, 5, 16))
o.append(p(f"position:absolute;left:1280px;top:220px;font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", "앱이 서버에 보내는 것", fade(2)))
for k, r in enumerate(["system", "user 1", "assistant 1", "user 2", "assistant 2", "user 3"]):
    h, _ = pills(1280, 285 + k * 95, [r], fs=34, order=2)
    o.append(h)
o.append(caption(890, "화면에는 말풍선만 보이지만, 요청에는 규칙과 앞의 메시지가 함께 들어가요.", 3))
d.save("app", o, "매일 쓰는 채팅 앱과 비교해 볼게요. 왼쪽 화면만 보면 모델이 대화를 모두 기억하는 것 같아요. 하지만 앱도 대개 오늘 만든 talk처럼 지금까지의 메시지를 모아 요청마다 함께 보내요. 화면에 보이지 않는 system 규칙도 맨 앞에 들어가요. 회사에서는 이 리스트를 변수에 두지 않고 대화 번호를 붙여 데이터베이스에 저장해요. 그래야 서버를 다시 켜도 대화가 남아요. 개인정보가 함께 쌓이니 며칠 보관할지도 정해야 하고요. 말풍선은 2파트에서 받은 답을 한 줄씩 옮겼어요.", part=("p5", "비교와 오류"))

X5 = O("140-05").split("\n")
o = d.page("e_role", "5. 비교와 오류", "role을 잘못 적으면 오류 없이 그 메시지가 빠져요")
BOT = 'messages = [\n    {"role": "system", "content": SYSTEM},\n    {"role": "bot", "content": "스프링노트 두 개 주세요."},\n]'
c = Code(96, 200, 1728, BOT, title="role 이름을 bot으로 적은 리스트", fs=30, sid="e_role")
o.append(c.html())
o.append(c.mark(1, 2, '"bot"', ERR))
ty = 200 + c.h + 30
t = Term(96, ty, 1728, [("ai", l.rstrip()) for l in X5[1:]] + [("dim", X5[0])], fs=32, title="터미널 · 위 리스트를 보낸 결과", sid="e_role")
o.append(t.html())
o.append(t.mark(2, 0, "형광펜으로 쓰는 순간", ERR))
o.append(t.mark(2, len(t.rows) - 1, X5[0].split()[-1].strip("]"), TOK))
X9 = {l.split(":")[0]: int(l.split()[-1].strip("]")) for l in O("140-09").split("\n")}
NB = int(X5[0].split()[-1].strip("]"))
by = ty + t.h + 50
for k, (lab, n, col) in enumerate((("user로 보냄", X9["user로 보냄"], Q), ("bot으로 보냄", NB, ERR), ("system만 보냄", X9["system만 보냄"], SYS))):
    assert NB == X9["system만 보냄"]
    o.append(bar(420, by + k * 72, n * 11, 54, col, 3, label_=lab, value=f"{n}토큰", fs=30))
d.save("e_role", o, f"role에 user 대신 bot이라고 적어 보냈어요. Ollama는 오류를 내지 않아요. 그런데 스프링노트 두 개를 주문했는데도 모델은 광고 문구 같은 글을 썼어요. 읽은 토큰에서 이유를 찾을 수 있어요. 같은 메시지를 user로 보내면 {X9['user로 보냄']}토큰인데, bot으로 보내면 {NB}토큰이에요. 시스템 규칙만 보냈을 때와 같은 수죠. 모르는 역할의 메시지가 모델에 전달되지 않은 거예요. role은 system, user, assistant 가운데 하나로 적고, 답이 이상하면 읽은 토큰도 함께 확인해요.")

T6 = turns(O("140-06"))
sent6 = O("140-06").strip().split("\n")[-1]
o = d.page("e_noanswer", "5. 비교와 오류", "모델의 답을 쌓지 않으면 바꾼 주문을 잘못 계산해요")
c = Code(96, 200, 1728, '    answer = response.message.content\n    # history.append({"role": "assistant", "content": answer})  <- 이 줄을 뺐어요\n\n    # 맨 아래, talk()를 세 번 호출한 다음에 한 줄 더해요\n    print("보낸 역할:", *(m["role"] for m in history))', title="chat.py · 바꾼 두 곳", fs=22, sid="e_noanswer")
o.append(c.html())
o.append(c.mark(1, 1, '# history.append({"role": "assistant", "content": answer})', ERR, alpha=0.3))
rows = [("cmd", "uv run chat.py")]
for cu, an, tk in T6[:2]:
    rows += [("you", "고객: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
rows += [("dim", "… (세 번째 질문과 답 4줄 줄였어요)"), ("out", sent6)]
ty = 200 + c.h + 24
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 25), title="터미널", sid="e_noanswer")
o.append(t.html())
o.append(t.box(2, t.find("14,000원"), "총 금액은 14,000원이에요.", ERR))
o.append(t.tag(3, t.find("14,000원"), "스프링노트 하나와 볼펜 하나는 9,500원이에요", ERR, size=24))
o.append(t.mark(4, len(t.rows) - 1, "system user user user", Q))
d.save("e_noanswer", o, "talk에서 assistant를 쌓는 줄을 주석으로 막고, 맨 아래에 리스트의 역할을 출력하는 줄을 더해 실행했어요. 오류는 나지 않아요. 그런데 하나는 볼펜으로 바꾼다는 말을 추가 주문으로 계산해서 14,000원이라고 답했어요. 스프링노트 하나와 볼펜 하나는 9,500원이죠. 마지막 줄을 보면 system 뒤로 user만 세 번 이어져요. 고객이 앞의 답을 듣고 한 말인지 모델은 알 수 없어요. 대화가 이상할 때는 이렇게 보낸 역할을 한 줄로 출력해 보면 빠진 답을 바로 찾을 수 있어요.")

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
T7 = turns(O("140-07"))
o = d.page("x_menu", "6. 실제 상황", "팔지 않는 상품을 주문해도 없다고 답하지 않아요")
rows = []
for cu, an, tk in T7:
    rows += [("you", "고객: " + cu)] + [("ai", l) for l in an] + [("dim", f"[이번에 읽은 토큰 {tk}]")]
t = Term(96, 200, 1728, rows, fs=37, title="터미널 · chat.py의 talk()로 두 턴", sid="x_product")
o.append(t.html())
o.append(t.mark(1, 0, "미니 스프링노트", Q))
o.append(t.box(2, t.find("미니 스프링노트", 1), "미니 스프링노트", ERR))
o.append(t.mark(3, t.find("4,000원"), "4,000원", A))
o.append(caption(200 + t.h + 50, "규칙에 상품이 세 개뿐이라고 적어도 막지 못했어요. 파는 상품인지는 데이터베이스에서 확인해요.", 4))
d.save("x_menu", o, "상품 목록에 없는 미니 스프링노트를 주문해 봤어요. system 규칙에 형광펜, 스프링노트, 볼펜뿐이라고 적었지만 모델은 없다고 답하지 않아요. 오히려 미니 스프링노트가 하루를 밝히는 첫걸음이라며 파는 상품처럼 말해요. 이 답을 본 고객은 주문이 된 줄 알겠죠. 이어서 형광펜으로 바꾸자 4,000원이라고 맞게 답했어요. 규칙을 적는 것만으로는 부족해요. 주문을 받기 전에 파는 상품인지, 재고가 있는지는 코드로 데이터베이스를 확인해야 해요.", part=("p6", "실제 상황"))

X8 = O("140-08").split("\n")
o = d.page("x_summary", "6. 실제 상황", "요약하면 토큰은 줄지만 답이 틀릴 수 있어요")
rows = [("out", X8[0])] + [("you", X8[1]), ("ai", X8[2]), ("dim", X8[3]), ("dim", X8[4])]
t = Term(96, 200, 1728, rows, fs=40, title="터미널 · 앞의 두 턴을 한 문장으로 요약", sid="x_summary")
o.append(t.html())
o.append(t.mark(1, 0, "9,500원", A))
o.append(t.box(2, t.find("우리 문구"), "제 이름은 '우리 문구'예요.", ERR))
o.append(t.mark(3, t.find("읽은 토큰"), X8[3].split()[-1].strip("]"), TOK))
gy = 200 + t.h + 60
o.append(bar(400, gy, T2[2][2] * 4.8, 80, TOK, 4, label_="모두 보내기", value=str(T2[2][2]), fs=28))
o.append(bar(400, gy + 105, int(X8[3].split()[-1].strip("]")) * 4.8, 80, TOK, 4, label_="요약 보내기", value=X8[3].split()[-1].strip("]"), fs=28))
d.save("x_summary", o, f"대화가 길 때 쓰는 다른 방법을 시험해 봤어요. 앞의 두 턴을 모델에게 한 문장으로 요약하게 하고, 그 요약을 system 규칙 뒤에 붙여 보냈어요. 읽은 토큰이 {T2[2][2]}에서 {X8[3].split()[-1].strip(']')}로 줄었죠. 요약에는 이름과 주문, 합계가 모두 맞게 들어갔어요. 그런데 이름을 묻자 제 이름은 우리 문구라고 해요. 요약이 맞아도 그다음 답이 맞는지는 따로 확인해야 해요. 요약이 틀리면 뒤의 답도 모두 틀린 내용을 보고 나오니, 이름과 금액이 맞는지 먼저 검사하고요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([[f'<span style="font-family:{SANS}">{r_[0]}</span>', *r_[1:]] for r_ in [["두 번째 질문부터 앞의 내용을 몰라요", "요청마다 새 리스트를 만들었어요", "history 하나를 talk()에 계속 넘겨요"],
           ["바꾼 주문을 추가 주문으로 계산해요", "모델의 답을 쌓지 않았어요", "받은 답을 role assistant로 넣어요"],
           ["주문했는데 엉뚱한 글이 와요", "role에 bot처럼 없는 이름을 썼어요", "system, user, assistant 중 하나로 고쳐요"],
           ["규칙을 지키지 않고 답이 길어요", "시스템 규칙이 없거나 잘렸어요", "trim()이 history[0]을 남기는지 확인해요"],
           ["대화가 길수록 답이 늦어요", "쌓인 메시지를 모두 다시 읽어요", "KEEP을 정해 오래된 메시지를 빼요"]]],
          "대화 코드의 실수는 오류 메시지가 없을 때가 많아서 증상으로 찾아요. 가장 먼저 할 일은 보낸 리스트의 role을 한 줄로 출력하는 거예요. user가 연달아 나오면 답을 쌓지 않은 거고, 모르는 이름이 있으면 그 메시지가 빠진 거예요. 그다음 읽은 토큰이 예상한 만큼 늘었는지 봐요.", fs=28, rowh=112)
d.recap([("대화 내내 지킬 규칙", "system", '{"role": "system", "content": SYSTEM}', SYS),
         ("고객의 메시지를 넣을 때", "user", 'history.append({"role": "user", ...})', Q),
         ("모델의 답을 받은 직후", "assistant", 'history.append({"role": "assistant", ...})', A),
         ("대화가 얼마나 길어졌는지 볼 때", "prompt_eval_count", "response.prompt_eval_count", TOK),
         ("오래된 메시지를 뺄 때", "trim(), KEEP", "[history[0]] + history[1:][-KEEP:]", SET)],
        "다음 강의에서는 요청 하나에 적는 글을 역할, 지시, 자료, 출력 형식의 네 부분으로 나눠 써요.",
        "질문 하나로 끝나는 일이면 새 리스트를 보내면 되고, 이어지는 대화라면 오늘 만든 talk를 써요. 규칙은 system으로 맨 앞에 한 번, 고객의 메시지는 user, 받은 답은 assistant로 넣어요. 대화가 길어지는지는 prompt_eval_count로 확인하고, 길어지면 trim으로 규칙과 최근 메시지만 보내요. 이름, 주문 번호, 금액처럼 틀리면 안 되는 값은 데이터베이스와 코드에서 가져와요. 다음 강의에서는 한 번에 보내는 글을 어떻게 적을지 배워요.")
d.cheatsheet("대화를 이어 가는 코드",
             ("세 역할", SYS, [("system", "대화 내내 지킬 규칙, 맨 앞에 한 번"), ("user", "고객이 보낸 메시지"), ("assistant", "모델이 쓴 답, 받은 그대로"),
                            ("history.append()", "메시지 하나를 리스트 끝에 추가"), ("messages=history", "쌓인 메시지를 모두 보내기"), ("없는 role 이름", "오류 없이 그 메시지가 빠져요")]),
             ("길이와 비용", TOK, [("prompt_eval_count", "이번 요청에서 읽은 토큰"), ("CONTEXT 4096", "넘치면 오래된 메시지부터 빠져요"), ("history[0]", "시스템 규칙, 항상 남겨요"),
                                ("history[1:][-KEEP:]", "최근 메시지 KEEP개"), ("KEEP을 줄이면", "토큰은 줄고 빠지는 내용은 늘어요"), ("요약해서 보내기", "이름과 금액이 맞는지 검사해요")]),
             "왼쪽은 세 역할과 리스트를 쌓는 코드, 오른쪽은 길이를 확인하고 줄이는 방법이에요. 실습할 때 이 장을 옆에 띄워 두면 좋아요.", kw=(330, 330))

PARTS = [("Lightbulb", Q, "들어가기", "forget", "big"), ("Chat", A, "세 역할", "talk", "system"), ("Activity", TOK, "쌓을수록 늘어나는 토큰", "tokens", "window"),
         ("Settings", SET, "잘라 내기", "trim", "keep_cmp"), ("Warning", ERR, "비교와 오류", "app", "e_noanswer"), ("Star", A, "실제 상황", "x_menu", "x_summary")]
WANT = ["cover", "toc", "forget", "forget_code", "big", "talk", "chat_run", "chat_wrong", "system", "tokens", "tokens_long", "window", "trim", "keep2", "keep_cmp",
        "app", "e_role", "e_noanswer", "x_menu", "x_summary", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 모델이 방금 들은 이름을 모르는 이유를 찾아요. 2파트에서 talk 함수로 메시지를 쌓고 system 규칙을 적고, 3파트에서 읽는 토큰이 얼마나 느는지 재요. 4파트에서는 trim으로 오래된 메시지를 빼요. 5파트는 채팅 앱과 비교하고 오류 없이 틀리는 실수 두 가지를 봐요. 6파트에서는 팔지 않는 상품을 주문받았을 때와 대화를 요약해 보냈을 때를 시험해요.")
