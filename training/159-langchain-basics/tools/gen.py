"""Generates every slide of "LangChain 기초" (LangChain과 LangGraph 2강) and slides/deck.json.

Story: what we did with ollama.chat() in LLM API와 프롬프팅 2~5강 is done again with LangChain, so that changing the model
company means changing the model line. Part 1 puts the ollama call beside the LangChain call and draws the five features of
the day. Part 2 is the model and messages (AIMessage, SystemMessage and HumanMessage, usage_metadata beside the raw response
fields). Part 3 streams one answer in chunks and adds the chunks back into one message. Part 4 is ChatPromptTemplate: the
variable, the filled messages, prompt | model and batch() (the model gets two of three reviews wrong, batch keeps the order).
Part 5 is with_structured_output beside the two steps of LLM API와 프롬프팅 5강, and an order for 30 notebooks that passes the
schema as 26 items of one. Part 6 compares and shows the errors (a wrong variable name, JSON braces in a template, a missing
company package). Part 7 reads the model name from an environment variable and checks a shared template's variables.

Every terminal line is real: tools/gen_responses.py (159-01..04, README answers) and tools/gen_slides_extra.py (159-05..14:
the filled template, the KeyError messages, response_metadata, the added chunks, the order of thirty, the missing package, the
chain type, the model from LLM_MODEL, input_variables) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain
1.7.0, langchain-core 1.9.5 and langchain-ollama 1.2.0 on 2027-01-02. Code cards are the real files in src/, in LLM API와
프롬프팅 2강 (139) and 5강 (142), or the snippet in tools/gen_slides_extra.py that made the output.

Colors (shared with LangChain과 LangGraph 1·3~7강): user input orange OR, model answer teal TEAL, messages and prompt template
blue BL, tools and tool calls purple PUR, graph state and nodes green GR, errors red RED, settings and middleware magenta MAG.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the code, the terminal or one diagram; the second panel is smaller and quieter
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above), and the old line and the new line that do the same job share a color
5. a comparison changes one thing (ollama.chat and model.invoke with the same question, a template before and after filling)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LangChain 기초", subject="LangChain과 LangGraph", n=2)
O = lambda k: read_out(HERE, k)  # noqa: E731
TRAIN = os.path.join(HERE, "..", "..")
Q, A, MSG, TOOL, NODE, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG
RUNN = " 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0으로 실행한 결과예요."  # 3쪽에서 한 번만 말해요


def src(path, a=None, b=None):
    """Lines a..b (1-based, inclusive) of a real file, path relative to training/."""
    with open(os.path.join(TRAIN, path), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    return "\n".join(lines[(a or 1) - 1:b or len(lines)])


def extra():
    """The text of tools/gen_slides_extra.py, to show the snippet that made an output."""
    with open(os.path.join(HERE, "gen_slides_extra.py"), encoding="utf-8") as f:
        return f.read()


ME = "159-langchain-basics/src/"
CHUNKS = re.findall(r"'((?:[^'\\]|\\.)*)'", O("159-02"))

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, tk in enumerate(CHUNKS[:6]):
    x = 1120 + k * 112
    art.append(p(f"position:absolute;left:{x}px;top:300px;width:96px;height:72px;box-sizing:border-box;border-radius:12px;background:#252C3A;border:3px solid #5FD3D9;"
                 f"display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:32px;font-weight:700;color:#DCE6FF;white-space:pre", e(tk), rise(2) + DELAY(k * 80)))
art.append(p(f"position:absolute;left:1120px;top:460px;width:660px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid #8FB3FF;"
             f"display:flex;align-items:center;padding:0 24px;font-family:{MONO};font-size:30px;font-weight:700;color:#8FB3FF;white-space:nowrap", e("<review>{review}</review>"), rise(3)))
art.append(p(f"position:absolute;left:1120px;top:620px;width:660px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid #F29AC6;"
             f"display:flex;align-items:center;padding:0 24px;font-family:{MONO};font-size:30px;font-weight:700;color:#F29AC6;white-space:nowrap", e("Item(product='스프링노트', qty=2)"), rise(3) + DELAY(120)))
d.cover(["LangChain", "기초"], ["모델을 바꿔도 메시지와 프롬프트", "코드는 그대로 써요"], art,
        "개발할 때는 내 컴퓨터의 Ollama를 쓰고, 운영 서버에서는 다른 회사의 모델을 쓰는 경우가 있어요. 그때마다 호출 코드를 고치기는 번거로워서 LangChain을 써요. 오늘은 LLM API와 프롬프팅 과목에서 ollama 패키지로 만든 상품 소개, 리뷰 분류, 주문 읽기를 LangChain으로 옮겨요. 오른쪽 그림은 위에서부터 나눠 받은 답의 조각, 리뷰를 넣을 자리가 있는 프롬프트, 검사를 마친 주문 객체예요. 1강에서 쓴 create_agent도 안에서는 이 기능들을 써요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("same_job", "1. 들어가기", "ollama.chat으로 쓴 코드를 LangChain으로 옮겨요")
c1 = Code(96, 200, 1728, src("139-llm-first-call/src/main.py", 5, 10), title="LLM API와 프롬프팅 2강 · main.py", lang="py", fs=22, sid="same_job")
c2 = Code(96, 200 + c1.h + 30, 1728, src(ME + "chat_basics.py", 4, 11), title="chat_basics.py", lang="py", fs=22, sid="same_job")
o += [c1.html(), c2.html()]
o.append(c1.mark(1, 0, "ollama.chat(", SLATE))
o.append(c2.mark(1, 2, "model.invoke(", SLATE))
o.append(c1.mark(2, 2, '{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}', MSG))
o.append(c2.mark(2, 4, 'HumanMessage("스프링노트를 소개해 주세요.")', MSG))
o.append(c1.mark(3, 5, "response.message.content", A))
o.append(c2.mark(3, 7, "reply.content", A))
o.append(caption(200 + c1.h + 30 + c2.h + 36, "같은 색끼리 같은 일을 해요. 아래에서는 모델을 먼저 만들고 메시지도 객체로 넘겨요.", 4))
d.save("same_job", o, "위는 LLM API와 프롬프팅 2강에서 모델을 처음 호출한 코드이고, 아래는 오늘 쓸 LangChain 코드예요. 같은 색끼리 비교해 보세요. ollama.chat은 model.invoke로, role과 content를 적은 딕셔너리는 HumanMessage로, response.message.content는 reply.content로 바뀌었어요. 모델 이름과 temperature는 init_chat_model에 한 번만 적어서, 호출할 때마다 다시 적지 않아요. 아래 코드에는 system 메시지가 하나 더 있고, 두 강의의 예제가 달라서 질문도 조금 달라요. 앞으로 나오는 출력은 모두" + RUNN.replace(" 출력은", ""), part=("p1", "들어가기"))

o = d.page("bigpic", "1. 들어가기", "프롬프트에 값을 넣고 세 가지 방법으로 답을 받아요")
o.append(nbox(96, 420, 300, 150, '{"review": …}', Q, "넣는 값", order=1, fs=28))
o.append(arrow(404, 495, 476, 495, MSG, 1))
o.append(nbox(484, 420, 380, 150, "ChatPromptTemplate", MSG, "메시지 만들기, 4파트", order=1, fs=26))
o.append(arrow(872, 495, 944, 495, MSG, 2))
o.append(nbox(952, 420, 340, 150, "model", SLATE, "init_chat_model, 2파트", order=2, fs=34))
for k, (title, sub, col, y) in enumerate((("AIMessage", "invoke, 2파트", A, 240), ("조각 여러 개", "stream, 3파트", A, 420), ("Order 객체", "with_structured_output, 5파트", MSG, 600))):
    o.append(arrow(1300, 495, 1400, y + 75, col, 3 + k, wipe=True))
    o.append(nbox(1410, y, 414, 150, title, col, sub, order=3 + k, fs=30, mono=title != "조각 여러 개"))
o.append(caption(830, "다른 회사 모델로 바꿀 때는 가운데 model만 고쳐요.", 5))
d.save("bigpic", o, "오늘 쓸 기능을 쓰는 순서대로 그렸어요. 왼쪽의 고객 리뷰를 프롬프트 템플릿에 넣으면 메시지가 되고, 이 메시지를 모델에 보내요. 답을 받는 방법은 세 가지예요. invoke로 호출하면 답 하나를 AIMessage로 받고, stream을 쓰면 여러 조각으로 나눠 받아요. 답을 코드에서 바로 쓰려면 with_structured_output으로 검사를 마친 Pydantic 객체를 받아요. 상자 안의 작은 글씨에 몇 파트에서 배우는지 적어 뒀어요. 다른 회사 모델로 바꿀 때도 가운데 상자만 고치고 양쪽 상자의 코드는 그대로 써요.")

# =====================================================================================================================
# part 2: 모델과 메시지
# =====================================================================================================================
o = d.page("run_basic", "2. 모델과 메시지", "invoke로 질문하면 답이 AIMessage 객체로 와요")
c = Code(96, 200, 1728, src(ME + "chat_basics.py"), title="chat_basics.py", lang="py", fs=20, sid="run_basic")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, [("cmd", "uv run chat_basics.py")] + out_rows(O("159-01")), fs=23, title="터미널", sid="run_basic")
o.append(t.html())
o.append(c.mark(1, 9, "type(reply).__name__", MSG))
o.append(t.mark(1, 1, "AIMessage", MSG))
o.append(c.mark(2, 10, "reply.content", A))
o.append(t.rows_band(2, 2, 2, A, 0.30))
o.append(c.mark(3, 11, "reply.usage_metadata", SET))
o.append(t.rows_band(3, 3, 3, SET, 0.26))
d.save("run_basic", o, "chat_basics.py를 실행하면 invoke가 AIMessage 객체를 반환해요. 1강의 출력에서 대괄호 안에 ai라고 나온 메시지가 이 객체예요. 답은 content에, 토큰 수는 usage_metadata에 들어 있어요. 답의 내용도 읽어 보세요. 해요체 한 문장이라는 규칙은 지켰는데, 공책을 아이디어를 공유하는 플랫폼이라고 소개했어요. 상품 정보를 주지 않고 이름만 물어서 모델이 지어낸 답이에요. 실제 소개 글을 만들 때는 상품 설명도 메시지에 넣어야 해요.", part=("p2", "모델과 메시지"))

o = d.page("messages", "2. 모델과 메시지", "role 대신 SystemMessage와 HumanMessage를 써요")
c = Code(96, 220, 1728, src(ME + "chat_basics.py", 6, 9), title="chat_basics.py", lang="py", fs=26, sid="messages")
o.append(c.html())
o.append(c.mark(1, 1, "SystemMessage", MSG))
o.append(c.tag(1, 1, 'role "system"', MSG))
o.append(c.mark(2, 2, "HumanMessage", Q))
o.append(c.tag(2, 2, 'role "user"', Q))
ry = 220 + c.h + 60
rows_ = [["SystemMessage(\"…\")", '{"role": "system", "content": "…"}', "답변 규칙과 말투"], ["HumanMessage(\"…\")", '{"role": "user", "content": "…"}', "고객의 질문"],
         ["AIMessage", '{"role": "assistant", "content": "…"}', "invoke가 반환한 답"]]
o.append(table(96, ry, 1728, [("LangChain", 460), ("ollama 패키지", 760), ("들어가는 내용", 508)], rows_, fs=26, rowh=84, colors={(0, 0): MSG, (1, 0): Q, (2, 0): A}, mono_cols=(0, 1), attrs=STAGGER(3, 80)))
o.append(caption(ry + table_h(rows_, 84) + 40, "질문 하나만 보낼 때는 model.invoke(\"질문\")처럼 문자열을 넘겨도 돼요.", 4))
d.save("messages", o, "메시지 객체에는 ollama 패키지에서 딕셔너리로 적던 것과 같은 정보가 들어 있어요. SystemMessage는 role이 system인 메시지, HumanMessage는 user인 메시지예요. 모델의 답은 AIMessage로 와요. 대화를 이어 가려면 LLM API와 프롬프팅 3강처럼 이 AIMessage를 목록에 넣고 그 뒤에 다음 HumanMessage를 붙여요. 메시지를 보내는 형식은 회사마다 조금씩 다른데, 객체로 적어 두면 LangChain이 그 회사의 형식에 맞춰 보내요. 질문 하나뿐이면 3파트의 stream.py처럼 문자열만 넘겨요.")

meta = [l for l in O("159-08").split("\n") if not any(k in l for k in ("duration", "created_at"))]
o = d.page("usage", "2. 모델과 메시지", "토큰 수는 어느 회사 모델이든 같은 이름으로 읽어요")
t1 = Term(96, 200, 1728, [("py", "reply.usage_metadata")] + [("out", O("159-01").split("\n")[2].replace("토큰: ", ""))], fs=28, title="파이썬", sid="usage")
o.append(t1.html())
o.append(t1.mark(1, 1, "'input_tokens': 54", SET))
o.append(t1.mark(2, 1, "'output_tokens': 37", SET))
t2 = Term(96, 200 + t1.h + 40, 1728, [("py", "reply.response_metadata")] + out_rows("\n".join(meta)), fs=24, title="파이썬 · 같은 질문을 한 번 더 (시간 줄은 뺐어요)", sid="usage")
o.append(t2.html())
for k, key in enumerate(("prompt_eval_count", "eval_count")):
    hits = [i for i, (_, s_) in enumerate(t2.rows) if s_.startswith(key + ":")]
    if hits:
        o.append(t2.mark(1 + k, hits[0], key, GRAY))
o.append(t2.tag(3, t2.find("prompt_eval_count"), "Ollama가 보낸 이름 그대로", GRAY))
o.append(caption(200 + t1.h + 40 + t2.h + 36, "비용을 계산하는 코드는 위쪽의 usage_metadata를 읽게 해요.", 4))
d.save("usage", o, "위의 usage_metadata에는 토큰 수가 input_tokens, output_tokens, total_tokens로 들어 있어요. 다른 회사 모델로 바꿔도 이 이름은 같아요. 아래에서는 같은 질문을 한 번 더 보내고 response_metadata를 출력했어요. Ollama가 보낸 prompt_eval_count와 eval_count가 그대로 남아 있어요. 회사를 바꾸면 이 이름도 바뀌니, 비용을 계산하는 코드에서는 위쪽을 읽어요. 숫자를 비교하면 위는 37, 아래는 39예요. temperature를 0으로, seed를 7로 고정했는데도 두 번째 답이 조금 달랐어요. 설정을 고정해도 답이 늘 똑같지는 않아요. 비용을 기록하는 방법은 LLM 운영 과목에서 이어서 배워요.")

# =====================================================================================================================
# part 3: 스트리밍
# =====================================================================================================================
o = d.page("stream", "3. 스트리밍", "stream을 쓰면 답을 만들어지는 대로 받아요")
c = Code(96, 200, 1728, src(ME + "stream.py", 5, 8), title="stream.py", lang="py", fs=28, sid="stream")
o.append(c.html())
o.append(c.mark(1, 1, "model.stream(", A))
xs, y0 = 96, 200 + c.h + 100
o.append(p(f"position:absolute;left:96px;top:{y0 - 54}px;font-size:28px;font-weight:700;color:{SUB}", f"uv run stream.py로 받은 {len(CHUNKS)}조각", fade(2)))
for k, tk in enumerate(CHUNKS):
    w = max(tw(tk, 48), 28) + 62
    if xs + w > RIGHT:
        xs, y0 = 96, y0 + 124
    empty = tk == ""
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:{y0}px;height:104px;min-width:{w:.0f}px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#FFFFFF;"
               f"border:3px {'dashed' if empty else 'solid'} {GRAY if empty else A};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:48px;font-weight:700;"
               f"color:{A};white-space:pre", e(tk) if tk else "&#160;", rise(2) + DELAY(k * 45), ))
    if empty and CHUNKS[k - 1] != "":
        first_empty = (xs, y0)
    xs += w + 12
fx, fy = first_empty
END_ = "답이 끝났다는 정보와 토큰 수 ↑"
o.append(tag((fx + xs - 12) / 2 + 16 - sw(END_, 32, True), fy + 140, END_, GRAY, 3, size=32, lead=False))   # the arrow sits under the two empty boxes
o.append(caption(fy + 200, "채팅 화면에서 답이 조금씩 나타나게 할 때 이 조각을 차례로 보여 줘요.", 4))
assert len(CHUNKS) == 13 and CHUNKS[:3] == ["형", "광", "펜"]
d.save("stream", o, "invoke로 호출하면 답이 다 만들어질 때까지 기다려야 해요. stream을 쓰면 만들어진 만큼 바로 오니, for 문으로 받으면서 화면에 출력해요. 상품 세 개를 쉼표로 이어 달라고 했더니 13조각이 왔어요. 형광펜은 세 조각으로 나뉘었어요. LLM API와 프롬프팅 1강에서 본 것처럼 모델이 글을 토큰 단위로 만들기 때문이에요. 마지막 두 조각에는 글이 없고, 답이 끝났다는 정보와 토큰 수가 들어 있어요. ollama 패키지에서는 ollama.chat에 stream=True를 넣어 같은 일을 해요. 코드의 flush=True도 빠뜨리지 마세요. 이 값이 없으면 파이썬이 줄이 끝날 때까지 글자를 모아 둬서, 답이 한꺼번에 나온 것처럼 보여요.", part=("p3", "스트리밍"))

ADD = '''chunks = list(model.stream("형광펜, 스프링노트, 볼펜을 쉼표로 이어 한 줄로 적어 주세요."))
total = chunks[0]
for c in chunks[1:]:
    total = total + c'''
o = d.page("chunk_add", "3. 스트리밍", "받은 조각을 더하면 저장할 답 하나가 돼요")
c = Code(96, 200, 1728, ADD, title="gen_slides_extra.py", lang="py", fs=29, sid="chunk_add")
o.append(c.html())
o.append(c.mark(1, 3, "total + c", A))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("159-09")), fs=37, title="터미널", sid="chunk_add")
o.append(t.html())
o.append(t.mark(2, t.find("첫 조각"), "AIMessageChunk", MSG))
o.append(t.rows_band(3, t.find("더한 글자"), t.find("더한 글자"), A, 0.30))
o.append(t.mark(4, t.find("더한 토큰"), "output_tokens", SET))
d.save("chunk_add", o, "조각은 AIMessageChunk 객체이고 더하기 기호로 이어 붙일 수 있어요. 첫 조각에 나머지를 차례로 더하면 글이 모두 이어진 메시지 하나가 나와요. 마지막 조각에 있던 토큰 수도 더한 결과에 남아요. 채팅 화면에는 조각을 바로 보여 주고, 대화 기록에는 다 더한 답을 저장해요. 반복문이 끝난 뒤의 chunk 변수에는 비어 있는 마지막 조각만 들어 있어서, 그것을 저장하면 답이 사라져요. 출력 토큰은 15개인데 조각은 13개예요. 조각 하나가 토큰 하나와 늘 맞지는 않으니, 토큰을 셀 때는 조각 수 대신 usage_metadata를 봐요.")

# =====================================================================================================================
# part 4: 프롬프트 템플릿
# =====================================================================================================================
o = d.page("template", "4. 프롬프트 템플릿", "ChatPromptTemplate에 나중에 채울 변수를 적어요")
c = Code(96, 200, 1728, src(ME + "template.py", 7, 19), title="template.py", lang="py", fs=26, lh=1.7, sid="template")
o.append(c.html())
o.append(c.mark(1, 1, '"system"', MSG))
o.append(c.mark(1, 2, '"human"', MSG))
o.append(c.ring(2, 7, "{review}", Q))
o.append(c.tag(2, 7, "변수", Q))
o.append(c.tag(3, 2, "LLM API와 프롬프팅 4강의 프롬프트", MSG))
o.append(why("프롬프트를 한 곳에 두고, 여러 프로그램에서 리뷰만 바꿔 넣어요", 4))
d.save("template", o, "LLM API와 프롬프팅 4강에서 만든 리뷰 분류 프롬프트를 템플릿으로 바꿨어요. from_messages에는 메시지의 종류와 글을 짝지은 목록을 넘겨요. 4강의 역할 문장은 system 메시지로 옮기고, 지시와 자료, 출력 형식은 human 메시지에 넣었어요. 테두리로 표시한 중괄호 review가 변수예요. f-string처럼 보이지만 앞에 f가 없어요. f-string에는 그 줄을 실행할 때 바로 값이 들어가고, 템플릿에는 나중에 invoke를 호출할 때 들어가요.", part=("p4", "프롬프트 템플릿"))

o = d.page("filled", "4. 프롬프트 템플릿", "변수에 값을 넣으면 메시지 두 개가 나와요")
c = Code(96, 200, 1728, src(ME + "template.py", 21, 21), title="template.py", lang="py", fs=28, sid="filled")
o.append(c.html())
REVIEW1 = "스프링노트는 튼튼한데 배송이 너무 느려요."
o.append(c.mark(1, 0, f'"{REVIEW1}"', Q))
rows = out_rows(O("159-05"), "out")
t = Term(96, 200 + c.h + 30, 1728, rows, fs=24, title="채워진 메시지", sid="filled")
o.append(t.html())
o.append(t.mark(1, t.find(REVIEW1), REVIEW1, Q))
o.append(t.tag(2, t.find("[system]"), "SystemMessage", MSG))
o.append(t.tag(2, t.find("[human]"), "HumanMessage", MSG))
d.save("filled", o, "템플릿의 invoke에 변수 이름과 값을 딕셔너리로 넘겼어요. 아직 모델은 호출하지 않았고, 모델에 보낼 메시지만 만들어졌어요. system 메시지 하나와 human 메시지 하나이고, review가 있던 자리에 고객 리뷰가 들어갔어요. 답이 이상할 때는 먼저 이 결과를 출력해서 값이 빠지거나 다른 자리에 들어가지 않았는지 확인해요. 모델을 호출하기 전이라 몇 번을 출력해도 비용이 들지 않아요.")

o = d.page("pipe", "4. 프롬프트 템플릿", "prompt | model로 값 채우기와 질문하기를 이어요")
c = Code(96, 200, 1728, src(ME + "template.py", 24, 24), title="template.py", lang="py", fs=30, sid="pipe")
o.append(c.html())
o.append(c.mark(1, 0, "|", NODE))
dy = 200 + c.h + 70
o.append(nbox(96, dy, 330, 200, '{"review": …}', Q, "넣는 값", order=2, fs=28))
o.append(arrow(434, dy + 100, 506, dy + 100, MSG, 2))
o.append(nbox(514, dy, 300, 200, "prompt", MSG, "값 채우기", order=2, fs=34))
o.append(arrow(822, dy + 100, 894, dy + 100, MSG, 3))
o.append(nbox(902, dy, 330, 200, "메시지 두 개", MSG, "system, human", order=3, fs=30, mono=False))
o.append(arrow(1240, dy + 100, 1312, dy + 100, SLATE, 3))
o.append(nbox(1320, dy, 220, 200, "model", SLATE, "질문하기", order=3, fs=34))
o.append(arrow(1548, dy + 100, 1620, dy + 100, A, 4))
o.append(nbox(1628, dy, 196, 200, "AIMessage", A, None, order=4, fs=24))
t = Term(96, dy + 270, 860, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("159-12").split("\n")], fs=32, title="파이썬", sid="pipe")
o.append(f'<div{rise(5)}>' + t.html() + '</div>')
o.append(tag(1000, dy + 270 + t.h / 2, "차례대로 실행하는 묶음이에요", NODE, 5, size=32))
d.save("pipe", o, "세로 막대 기호는 앞의 결과를 뒤에 넘긴다는 뜻이에요. prompt | model로 이으면 리뷰를 받아 템플릿을 채우고, 그 메시지를 모델에 보내서 AIMessage를 받아요. 이렇게 이은 것을 체인이라고 하고, 모델처럼 invoke, stream, batch로 호출해요. 아래에서 체인의 종류를 출력했더니 RunnableSequence가 나왔어요. 차례대로 실행하는 묶음이라는 뜻이에요. LangChain 문서에는 세로 막대로 잇는 문법이 LCEL이라는 이름으로 나와요. 이 과목에서는 템플릿과 모델을 이을 때만 써요.")

o = d.page("batch", "4. 프롬프트 템플릿", "batch로 리뷰 세 개를 한 번에 보내요")
c = Code(96, 200, 1728, src(ME + "template.py", 24, 28), title="template.py", lang="py", fs=25, sid="batch")
o.append(c.html())
o.append(c.mark(1, 2, "chain.batch", NODE))
o.append(c.mark(1, 2, '[{"review": r} for r in reviews]', Q))
t = Term(96, 200 + c.h + 40, 1728, [("cmd", "uv run template.py")] + out_rows(O("159-03")), fs=31, title="터미널", sid="batch")
o.append(t.html())
GOT = [l.rsplit(" ", 1)[1] for l in O("159-03").split("\n")[1:]]
WANTED = ["섞임", "나쁨", "좋음"]
assert GOT == ["나쁨", "섞임", "좋음"]   # the notes and the caption say: the first two are wrong
for k, (got, want) in enumerate(zip(GOT, WANTED)):
    o.append(t.mark(2 + (k > 0), 2 + k, "분류: " + got, A if got == want else ERR))
    if got != want:
        o.append(t.tag(4, 2 + k, f"{want}이어야 해요", ERR))
o.append(caption(200 + c.h + 40 + t.h + 40, "답은 리뷰를 넣은 순서대로 와요. 위의 두 리뷰는 모델이 잘못 분류했어요.", 4))
d.save("batch", o, "batch에 리뷰 세 개를 목록으로 넘기면 모델에 동시에 보내고, 답은 리뷰를 넣은 순서대로 반환해요. 그래서 번호로 리뷰와 답을 짝지었어요. 결과를 보면 첫 리뷰는 섞임, 둘째는 나쁨이어야 하는데 반대로 나왔어요. 답의 순서가 뒤바뀐 것은 아니에요. LLM API와 프롬프팅 4강에서 예시 없는 프롬프트로 한 개씩 보냈을 때도 이 두 리뷰는 나쁨과 섞임이었어요. 코드를 LangChain으로 옮겼다고 분류가 더 정확해지지는 않아요. 4강에서 예시를 넣었을 때도 둘 가운데 첫 리뷰만 고쳐졌으니, 프롬프트를 고친 다음에는 6강처럼 평가해서 확인해요. 세 요청이 실제로 얼마나 동시에 처리되는지는 Ollama의 설정과 메모리에 따라 달라요.")

# =====================================================================================================================
# part 5: 구조화 출력
# =====================================================================================================================
o = d.page("structured", "5. 구조화 출력", "with_structured_output으로 Order 객체를 받아요")
c = Code(96, 196, 1728, src(ME + "structured.py", 7, 20), title="structured.py", lang="py", fs=19, sid="structured")
o.append(c.html())
o.append(c.mark(1, 11, "model.with_structured_output(Order)", MSG))
t = Term(96, 196 + c.h + 26, 1728, [("cmd", "uv run structured.py")] + out_rows(O("159-04")), fs=21, title="터미널", sid="structured")
o.append(t.html())
o.append(t.mark(2, 1, "Order", MSG))
o.append(t.mark(3, 1, "qty=2", A))
o.append(t.mark(3, 1, "option='줄 없는'", A))
d.save("structured", o, "LLM API와 프롬프팅 5강의 주문 읽기를 옮긴 코드예요. Item과 Order는 5강과 같은 Pydantic 클래스예요. 상품은 세 가지 중 하나, 수량은 1개부터 20개까지만 받아요. with_structured_output에 Order를 넘겨 reader를 만들고, 고객의 말로 호출했어요. 그랬더니 줄 없는 스프링노트 두 개와 볼펜 한 개가 Order 객체로 왔어요. 문자열을 나눌 필요 없이 item.product나 item.qty로 값을 꺼내요.", part=("p5", "구조화 출력"))

o = d.page("vs_format", "5. 구조화 출력", "스키마를 보내고 답을 검사하는 일을 한 번에 해요")
c1 = Code(96, 200, 1728, src("142-structured-output/src/order.py", 27, 35), title="LLM API와 프롬프팅 5강 · order.py", lang="py", fs=25, sid="vs_format")
o.append(c1.html())
o.append(c1.mark(1, 3, "format=Order.model_json_schema()", MSG))
o.append(c1.mark(2, 8, "Order.model_validate_json(raw)", A))
c2 = Code(96, 200 + c1.h + 40, 1728, src(ME + "structured.py", 18, 18), title="structured.py", lang="py", fs=28, sid="vs_format")
o.append(f'<div{rise(3)}>' + c2.html() + '</div>')
o.append(c2.mark(3, 0, "with_structured_output(Order)", MSG))
o.append(caption(200 + c1.h + 40 + c2.h + 40, "검사에 실패했을 때 다시 질문하는 반복문은 직접 써야 해요.", 4))
d.save("vs_format", o, "5강에서는 format에 스키마를 넘기고, 받은 글을 model_validate_json으로 검사했어요. with_structured_output을 쓰면 두 가지가 한 번에 끝나요. 하지만 5강의 for 문처럼 다시 질문해 주지는 않아요. 검사에 실패하면 예외가 나니, 한 번 더 질문할지 사람에게 넘길지는 직접 정해서 코드로 써요. 답이 중간에 잘렸을 때도 달라요. 5강의 model_validate_json에 잘린 JSON을 넣으면 바로 오류가 나요. LangChain은 닫히지 않은 괄호를 닫은 다음 검사해서, 어디에서 잘렸는지에 따라 상품이 빠진 주문이 통과하기도 해요. 그래서 include_raw=True로 원래 응답도 받아 done_reason이 length인지 확인해요.")

V10 = O("159-10")
assert V10.startswith("Order items=[") and V10.count("Item(product='스프링노트', qty=1, option='')") == 26
o = d.page("validation", "5. 구조화 출력", "30개를 주문했는데 26개로 읽고도 검사를 통과했어요")
c = Code(96, 200, 1728, 'reader.invoke("스프링노트 서른 개 주세요.")\n' + src(ME + "structured.py", 9, 9).strip(), title="structured.py의 reader로", lang="py", fs=40, lh=1.8, sid="validation")
o.append(c.html())
o.append(c.mark(1, 0, "서른 개", Q))
o.append(c.mark(1, 1, "le=20", SET))
one = "Item(product='스프링노트', qty=1, option='')"
rows = [("out", "Order items=[" + one + ","), ("out", "             " + one + ","), ("dim", "             … (같은 항목 23개는 줄였어요)"), ("out", "             " + one + "]")]
t = Term(96, 200 + c.h + 40, 1728, rows, fs=34, lh=1.7, title="터미널", sid="validation")
o.append(t.html())
for i in (0, 1, 3):
    o.append(t.mark(2, i, "qty=1", ERR))
o.append(t.tag(3, 2, "모두 26개", ERR))
o.append(caption(200 + c.h + 40 + t.h + 40, "한 항목의 수량만 제한해서 오류가 나지 않아요. 큰 주문은 고객에게 확인받아요.", 4))
d.save("validation", o, "고객이 스프링노트 서른 개를 주문했어요. 한 항목의 수량은 20개까지라서 오류가 날 것 같은데, 1개짜리 항목이 26번 들어간 주문이 왔어요. Ollama는 스키마를 벗어난 값을 쓰지 못하게 막아서, 모델이 30이라고 적지 못하고 1개짜리 항목을 되풀이한 거예요. 항목마다 수량이 1이고 항목 수는 제한하지 않아서 검사는 통과했어요. 화면에서는 같은 항목 23개를 줄였어요. 이대로 발송하면 고객은 네 개를 덜 받게 돼요. 형식 검사만 믿지 말고, 읽은 주문을 고객에게 보여 주고 확인받거나 큰 수량은 상담원에게 넘겨요. 검사에 실패할 때 나는 예외는 Ollama에서는 OutputParserException, OpenAI 모델에서는 ValidationError라서 둘을 함께 잡아요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "ollama 코드와 LangChain 코드를 나란히 비교해요")
rows_ = [['ollama.chat(model="…", messages=[…])', 'init_chat_model("ollama:…").invoke([…])'],
         ["response.message.content", "reply.content"],
         ["prompt_eval_count, eval_count", "reply.usage_metadata"],
         ["stream=True", "model.stream(…)"],
         ["f-string을 쓴 프롬프트 함수", "ChatPromptTemplate"],
         ["format=스키마, model_validate_json()", "model.with_structured_output(Order)"]]
o.append(table(96, 210, 1728, [("ollama 패키지", 864), ("LangChain", 864)], rows_, fs=26, rowh=96,
               colors={(i, 1): (A if i in (1, 3) else MSG) for i in range(6)}, mono_cols=(0, 1), attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rows_, 96) + 40, "모델을 바꿀 때 왼쪽은 모두 고치고, 오른쪽은 모델을 만드는 줄과 패키지를 고쳐요.", 2))
d.save("compare", o, "같은 일을 하는 코드를 한 줄에 놓았어요. 왼쪽 이름은 ollama 패키지에서만 쓰고, 오른쪽 이름은 다른 회사 모델에서도 써요. 모델을 바꿀 때는 첫 줄의 회사와 모델 이름, 설치할 패키지를 고쳐요. 그 회사가 받지 않는 설정도 빼야 해요. seed를 남겨 두면 Anthropic 모델은 호출할 때 TypeError로 멈춰요. 모델 하나만 쓰고 호출하는 곳도 한두 군데라면 왼쪽처럼 회사 패키지를 바로 써도 충분해요.", part=("p6", "비교와 오류"))

o = d.page("e_key", "6. 비교와 오류", "변수 이름이 다르면 missing variables가 나와요")
c = Code(96, 200, 1728, f'prompt.invoke({{"text": "{REVIEW1}"}})', title="변수 이름을 틀린 코드", lang="py", fs=34, lh=1.7, sid="e_key")
o.append(c.html())
o.append(c.box(1, 0, '"text"', ERR, width=4))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("159-06")), fs=30, lh=1.6, title="터미널", sid="e_key")
o.append(t.html())
o.append(t.mark(2, 0, "missing variables {'review'}", ERR))
o.append(t.mark(3, t.find("Received"), "Received: ['text']", Q))
fx = Code(96, 200 + c.h + 40 + t.h + 40, 1728, f'prompt.invoke({{"review": "{REVIEW1}"}})', title="고친 코드", lang="py", fs=34, lh=1.7, sid="e_key")
o.append(f'<div{rise(4)}>' + fx.html() + '</div>')
o.append(fx.mark(4, 0, '"review"', NODE))
d.save("e_key", o, "템플릿의 변수는 review인데 text라는 이름으로 값을 넘겼어요. 메시지의 Expected는 템플릿에 있는 변수 이름이고, Received는 우리가 넘긴 이름이에요. 둘을 비교해서 넘기는 쪽을 review로 고쳐요. 실제 메시지는 더 길고 뒤에 중괄호를 두 번 쓰라는 안내가 이어져요. 중괄호 때문에 나는 오류는 다음 장에서 볼게요. 화면에는 첫 줄만 보여 줬어요.")

BAD = "bad = ChatPromptTemplate.from_messages([(\"human\", '리뷰를 나눠요. 예: {\"분류\": \"좋음\"}\\n<review>{review}</review>')])"
GOOD = "good = ChatPromptTemplate.from_messages([(\"human\", '리뷰를 나눠요. 예: {{\"분류\": \"좋음\"}}\\n<review>{review}</review>')])"
b7 = O("159-07").split("\n---\n")
o = d.page("e_brace", "6. 비교와 오류", "JSON 예시의 중괄호는 두 번 적어요")
c1 = Code(96, 200, 1728, BAD, title="gen_slides_extra.py · 그대로 넣은 코드", lang="py", fs=23, sid="e_brace")
o.append(c1.html())
o.append(c1.box(1, 0, '{"분류": "좋음"}', ERR))
t1 = Term(96, 200 + c1.h + 24, 1728, out_rows(b7[0]), fs=22, title="터미널", sid="e_brace")
o.append(t1.html())
o.append(t1.mark(1, 0, "missing variables {'\"분류\"'}", ERR))
c2 = Code(96, 200 + c1.h + 24 + t1.h + 40, 1728, GOOD, title="중괄호를 두 번 적은 코드", lang="py", fs=23, sid="e_brace")
o.append(f'<div{rise(2)}>' + c2.html() + '</div>')
o.append(c2.mark(2, 0, "{{", NODE))
o.append(c2.mark(2, 0, "}}", NODE))
t2 = Term(96, 200 + c1.h + 24 + t1.h + 40 + c2.h + 24, 1728, [("out", l) for l in b7[1].split("\n")], fs=26, title="채워진 메시지", sid="e_brace")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 0, '{"분류": "좋음"}', A))
d.save("e_brace", o, "템플릿은 중괄호 안의 글자를 변수 이름으로 읽어요. 그래서 출력 형식을 알려 주려고 JSON 예시를 그대로 넣으면 예시 안의 분류까지 변수로 읽어요. 앞 장과 같은 missing variables 오류지만 이름에 따옴표까지 붙어 있어요. 이런 이름이 보이면 JSON 예시를 먼저 의심해 보세요. 글자로 쓸 중괄호는 두 번 겹쳐 적어요. 아래 결과처럼 모델이 받는 글에는 중괄호가 하나만 남아요. 오류 메시지는 첫 줄만 보여 줬어요.")

o = d.page("e_pkg", "6. 비교와 오류", "다른 회사 모델을 쓰려면 그 회사 패키지를 설치해요")
c = Code(96, 200, 1728, 'init_chat_model("openai:gpt-6.1-terra")', title="회사와 모델 이름만 바꾼 코드", lang="py", fs=34, lh=1.7, sid="e_pkg")
o.append(c.html())
o.append(c.mark(1, 0, "openai", SLATE))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("159-11")), fs=28, title="터미널", sid="e_pkg")
o.append(t.html())
o.append(t.box(2, t.find("requires"), "requires the langchain-openai package", ERR))
fx = Code(96, 200 + c.h + 40 + t.h + 40, 1728, "uv add langchain-openai", title="고치는 명령", lang="sh", fs=34, lh=1.7, sid="e_pkg")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(200 + c.h + 40 + t.h + 40 + fx.h + 40, "API 키도 환경 변수로 넣어야 모델을 호출해요. 이 과목에서는 Ollama만 써요.", 4))
d.save("e_pkg", o, "init_chat_model은 콜론 앞의 이름을 보고 어느 패키지를 쓸지 정해요. openai라고 적었는데 langchain-openai를 설치하지 않아서 ImportError가 났어요. 메시지는 pip install을 안내하지만 우리 프로젝트는 uv를 쓰니 uv add로 설치해요. 설치한 다음에는 그 회사의 API 키도 환경 변수로 넣어야 해요. 콜론 뒤의 모델 이름은 예시예요. 오래된 모델은 종료되기도 하니, 쓸 때마다 그 회사의 문서에서 지금 있는 이름을 확인하세요. 이 과목의 실습은 API 키 없이 Ollama로 해요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
CONFIG = extra().split("CONFIG = '''")[1].split("'''")[0]
o = d.page("x_config", "7. 실제 상황", "모델 이름을 환경 변수로 받으면 코드를 고치지 않아요")
c = Code(96, 200, 1728, CONFIG, title="모델 이름을 환경 변수로 받는 코드", lang="py", fs=27, sid="x_config")
o.append(c.html())
o.append(c.mark(1, 3, 'os.environ["LLM_MODEL"]', SET))
rows = [("dim" if l.startswith("#") else "err" if "Error" in l else "out", l) for l in O("159-13").split("\n")]
t = Term(96, 200 + c.h + 40, 1728, rows, fs=28, title="LLM_MODEL 값을 바꿔 두 번 실행", sid="x_config")
o.append(t.html())
o.append(t.mark(2, 1, "ChatOllama", A))
o.append(t.mark(3, 3, "ChatAnthropic", SLATE))
o.append(caption(200 + c.h + 40 + t.h + 40, "회사에서는 모델 줄에 제한 시간도 적어, 응답 없는 서버를 끝없이 기다리지 않게 해요.", 4))
d.save("x_config", o, "운영 서버와 내 컴퓨터가 다른 모델을 쓰면 모델 이름을 환경 변수로 받아요. 같은 코드를 LLM_MODEL 값만 바꿔 두 번 실행했어요. 첫 번째는 ChatOllama가 만들어졌고, 두 번째는 ChatAnthropic을 만들려다 패키지가 없어서 멈췄어요. 두 번 모두 모델 객체만 만들고 호출하지는 않았어요. macOS와 Git Bash에서는 명령 앞에 LLM_MODEL=값을 적고, PowerShell에서는 $env:LLM_MODEL에 먼저 넣어요. 여기에는 temperature와 seed를 적지 않았어요. 모델마다 받는 설정이 달라서, 이름만 바꿔 쓸 코드에는 어느 모델이나 받는 설정만 남겨요. 실제 서비스라면 제한 시간도 정해요. Ollama 모델은 client_kwargs에 timeout을 넣고, 다른 회사 모델은 timeout을 바로 적어요. 시간 안에 답이 오지 않으면 Ollama 모델에서는 httpx의 ReadTimeout 오류가 나요. 실패한 요청을 다시 보내는 횟수도 달라요. ChatOllama는 다시 보내지 않고, ChatOpenAI와 ChatAnthropic은 두 번까지 다시 보내요.", part=("p7", "실제 상황"))

o = d.page("x_team", "7. 실제 상황", "함께 쓰는 템플릿은 변수 이름부터 확인해요")
t = Term(96, 210, 1728, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("159-14").split("\n")], fs=44, title="파이썬", sid="x_team")
o.append(t.html())
o.append(t.mark(1, 1, "'review'", Q))
c = Code(96, 210 + t.h + 40, 1728, src(ME + "template.py", 24, 26), title="template.py", lang="py", fs=30, lh=1.8, sid="x_team")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(2, 2, '"review"', Q))
o.append(caption(210 + t.h + 40 + c.h + 40, "input_variables에 나온 이름을 딕셔너리의 키로 써요.", 3))
d.save("x_team", o, "팀에서 리뷰 분류 템플릿을 함께 쓸 때는 파일 하나에 두고 필요한 프로그램에서 import해요. 다른 사람이 만든 템플릿을 쓸 때는 input_variables를 출력해서 어떤 변수를 채워야 하는지 확인해요. 이 템플릿에는 review 하나가 있으니 딕셔너리의 키도 review로 맞춰요. 템플릿의 글을 고치면 그 템플릿을 쓰는 프로그램의 답도 모두 달라져요. 고친 다음에는 LLM API와 프롬프팅 6강처럼 정답이 있는 리뷰로 다시 평가해요. 리뷰가 수백 개로 늘면 batch의 config에 max_concurrency를 넣어 동시에 보낼 수를 정하고, return_exceptions=True로 실패한 리뷰만 따로 골라요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["KeyError: Input to ChatPromptTemplate is missing variables {'review'}", "변수 이름과 넘긴 딕셔너리의 키가 달라요", "prompt.input_variables로 이름 확인하기"],
           ["missing variables {'\"분류\"'}", "JSON 예시의 중괄호를 변수로 읽었어요", "글자로 쓸 중괄호는 {{ }}로 적기"],
           ["ImportError: Initializing ChatOpenAI requires the langchain-openai package", "회사 패키지를 설치하지 않았어요", "uv add langchain-openai, API 키 준비하기"],
           ["stream()을 썼는데 답이 한꺼번에 나와요", "파이썬이 줄이 끝날 때까지 출력을 모아 뒀어요", "print(…, end=\" \", flush=True)"],
           ["OutputParserException: Failed to parse Order from completion …", "답이 Order의 조건에 맞지 않아요", "ValidationError와 함께 잡아 다시 질문하기"]],
          "오늘 나온 문제를 표로 모았어요. 위의 세 줄은 오류 메시지로 바로 찾을 수 있고, 넷째 줄은 오류 없이 나타나는 증상이에요. 마지막 줄의 예외는 Ollama 모델에서 답이 스키마에 맞지 않을 때 나요. OpenAI 모델에서는 같은 상황에 Pydantic의 ValidationError가 나니, 다시 질문하는 코드에서 두 예외를 함께 잡아요. 몇 번 다시 질문해도 안 되면 사람에게 넘겨요.", fs=25, rowh=118)
d.recap([("모델 객체를 만들 때", "init_chat_model", 'init_chat_model("ollama:모델", temperature=0)', SLATE),
         ("규칙과 질문을 보낼 때", "메시지 객체", "[SystemMessage(…), HumanMessage(…)]", MSG),
         ("답을 나눠 보여 줄 때", "stream", "for chunk in model.stream(…):", A),
         ("값만 바꿔 질문할 때", "ChatPromptTemplate", 'from_messages([("human", "…{review}…")])', MSG),
         ("입력이 여러 개일 때", "batch", "(prompt | model).batch([...])", NODE),
         ("답을 코드에서 쓸 때", "구조화 출력", "model.with_structured_output(Order)", MSG)],
        "RAG 과목에서 직접 만든 검색과 답변 코드를 LangChain으로 옮기고, 결과가 같은지 비교해요.",
        "오늘 배운 기능을 언제 쓰는지 정리했어요. 모델은 init_chat_model로 만들고 규칙과 질문은 메시지 객체로 보내요. 채팅 화면에서 답을 조금씩 보여 줄 때는 stream을 써요. 같은 프롬프트에 리뷰만 바꿔 넣을 때는 템플릿, 리뷰가 여러 개일 때는 batch를 써요. 답을 코드에서 계산하거나 저장하려면 with_structured_output으로 객체를 받아요. 다음 강의에서는 RAG 과목의 검색과 답변 코드를 LangChain으로 옮겨요.")
d.cheatsheet("LangChain 코드와 ollama 패키지 코드",
             ("LangChain", MSG, [("init_chat_model(\"ollama:…\")", "모델 객체 만들기"), ("model.invoke([…])", "질문하고 AIMessage 받기"), ("reply.usage_metadata", "input_tokens, output_tokens"),
                           ("model.stream(…)", "AIMessageChunk로 나눠 받기"), ("prompt | model", "값을 채워 바로 질문하기"), ("with_structured_output", "검사한 객체로 받기")]),
             ("ollama 패키지", GRAY, [("ollama.chat(…)", "model.invoke"), ("role: system/user", "SystemMessage, HumanMessage"), ("eval_count", "output_tokens"),
                                 ("stream=True", "model.stream"), ("f-string 함수", "ChatPromptTemplate"), ("format= + validate", "with_structured_output")]),
             "왼쪽은 오늘 쓴 코드이고, 오른쪽은 ollama 패키지로 쓴 코드를 LangChain으로 옮길 때 찾아볼 이름이에요. 앞 과목에서 만든 코드를 옮겨 볼 때 옆에 두고 보세요.", kw=(420, 330))

PARTS = [("Lightbulb", Q, "들어가기", "same_job", "bigpic"), ("Chat", MSG, "모델과 메시지", "run_basic", "usage"), ("Activity", A, "스트리밍", "stream", "chunk_add"),
         ("Code", MSG, "프롬프트 템플릿", "template", "batch"), ("Database", MSG, "구조화 출력", "structured", "validation"), ("Warning", ERR, "비교와 오류", "compare", "e_pkg"),
         ("Star", SET, "실제 상황", "x_config", "x_team")]
WANT = ["cover", "toc", "same_job", "bigpic", "run_basic", "messages", "usage", "stream", "chunk_add", "template", "filled", "pipe", "batch",
        "structured", "vs_format", "validation", "compare", "e_key", "e_brace", "e_pkg", "x_config", "x_team", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 ollama 패키지로 쓴 코드와 비교하면서 오늘 쓸 기능을 확인해요. 2파트에서는 모델에 메시지를 보내고, 3파트에서는 답을 나눠 받아요. 4파트에서 리뷰 분류 프롬프트를 템플릿으로 만들고, 5파트에서 주문을 객체로 받아요. 6파트에서는 옮길 때 자주 나는 오류를 고쳐요. 7파트에서는 모델 이름을 환경 변수로 받고, 팀이 함께 쓰는 템플릿을 확인해요.")
