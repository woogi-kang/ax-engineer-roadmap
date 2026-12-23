"""Generates every slide of "LangChain 기초" (LangChain과 LangGraph 2강) and slides/deck.json.

Story: what we did with ollama.chat() in LLM API와 프롬프팅 2~5강 is done again with LangChain parts, and the answers come
back in one shape whatever company makes the model. Part 1 puts the LLM API 과목 call beside the LangChain call and draws the five
parts of the day. Part 2 is the model and messages (AIMessage, SystemMessage and HumanMessage, usage_metadata beside the
old response fields). Part 3 streams one answer in chunks and adds the chunks back into one message. Part 4 is
ChatPromptTemplate: the blank, the filled messages, prompt | model and batch(). Part 5 is with_structured_output beside
the two steps of LLM API와 프롬프팅 5강, and an order that breaks the schema. Part 6 compares and shows the errors (a wrong
blank name, JSON braces in a template, a missing company package). Part 7 reads the model name from an environment
variable and checks a shared template's blanks.

Every terminal line is real: tools/gen_responses.py (159-01..04, README answers) and tools/gen_slides_extra.py (159-05..14:
the filled template, the KeyError messages, response_metadata, the added chunks, the order past the schema, the missing
package, the chain type, the model from LLM_MODEL, input_variables) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M,
langchain 1.7.0, langchain-core 1.9.5 and langchain-ollama 1.2.0. Code cards are the real files in src/, in
LLM API와 프롬프팅 2강 (139) and 5강 (142), or the snippet in tools/gen_slides_extra.py that made the output.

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
RUNN = " 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0으로 실제로 받은 결과예요."
NORUN = " 모델을 부르지 않는 출력이라 langchain 1.7.0이면 누구나 같게 나와요."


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
             f"display:flex;align-items:center;padding:0 24px;font-family:{MONO};font-size:30px;font-weight:700;color:#F29AC6;white-space:nowrap", e("Item(menu='라떼', qty=2)"), rise(3) + DELAY(120)))
d.cover(["LangChain", "부품 다섯 개"], ["모델, 메시지, 조각, 틀, 구조화 출력을", "한 모양으로 다뤄요"], art,
        "오늘은 LLM API와 프롬프팅 과목에서 ollama 패키지로 한 일을 LangChain 부품으로 다시 해요. 오른쪽 위 칸들은 답을 조각으로 받은 실제 조각이에요. 가운데 줄은 빈칸이 있는 프롬프트 틀, 아래 줄은 검사까지 끝난 주문 객체예요. 하는 일은 LLM API 과목과 같아요. 달라지는 것은 모델 회사가 바뀌어도 코드 모양이 그대로라는 점이에요. 1강에서 본 create_agent가 안에서 쓰는 부품도 이것들이에요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("same_job", "1. 들어가기", "LLM API 과목의 ollama.chat과 하는 일이 같아요")
c1 = Code(96, 200, 1728, src("139-llm-first-call/src/main.py", 5, 10), title="LLM API와 프롬프팅 2강 · main.py", lang="py", fs=22, sid="same_job")
c2 = Code(96, 200 + c1.h + 30, 1728, src(ME + "chat_basics.py", 4, 11), title="chat_basics.py", lang="py", fs=22, sid="same_job")
o += [c1.html(), c2.html()]
o.append(c1.mark(1, 0, "ollama.chat(", SLATE))
o.append(c2.mark(1, 2, "model.invoke(", SLATE))
o.append(c1.mark(2, 2, '{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}', MSG))
o.append(c2.mark(2, 4, 'HumanMessage("라떼를 소개해 주세요.")', MSG))
o.append(c1.mark(3, 5, "response.message.content", A))
o.append(c2.mark(3, 7, "reply.content", A))
o.append(caption(200 + c1.h + 30 + c2.h + 36, "같은 색끼리 같은 일이에요. 모델을 먼저 만들어 두고, 메시지를 객체로 넘기는 것이 달라요.", 4))
d.save("same_job", o, "위는 LLM API와 프롬프팅 2강에서 처음 모델을 부른 코드, 아래는 오늘 볼 LangChain 코드예요. 같은 색끼리 하는 일이 같아요. ollama.chat 자리에 model.invoke가, role과 content를 적은 dict 자리에 HumanMessage가, response.message.content 자리에 reply.content가 왔어요. 다른 점은 모델 객체를 init_chat_model로 먼저 만들어 둔다는 거예요. 그래서 모델 이름과 temperature 같은 설정을 부를 때마다 적지 않아요. 아래 코드는 system 메시지를 하나 더 넣었어요. 질문 글이 조금 다른 것은 두 강의의 예제가 달라서예요.", part=("p1", "들어가기"))

o = d.page("bigpic", "1. 들어가기", "틀을 채우고, 모델에 묻고, 세 가지 모양으로 받아요")
o.append(nbox(96, 420, 300, 150, '{"review": …}', Q, "넣는 값", order=1, fs=28))
o.append(arrow(404, 495, 476, 495, MSG, 1))
o.append(nbox(484, 420, 380, 150, "ChatPromptTemplate", MSG, "틀, 4파트", order=1, fs=26))
o.append(arrow(872, 495, 944, 495, MSG, 2))
o.append(nbox(952, 420, 340, 150, "model", SLATE, "init_chat_model, 2파트", order=2, fs=34))
for k, (title, sub, col, y) in enumerate((("AIMessage", "invoke, 2파트", A, 240), ("조각 여러 개", "stream, 3파트", A, 420), ("Order 객체", "with_structured_output, 5파트", MSG, 600))):
    o.append(arrow(1300, 495, 1400, y + 75, col, 3 + k, wipe=True))
    o.append(nbox(1410, y, 414, 150, title, col, sub, order=3 + k, fs=30, mono=title != "조각 여러 개"))
o.append(caption(830, "다른 회사 모델로 바꿀 때는 가운데 model 칸만 고쳐요. 나머지 칸은 그대로예요.", 5))
d.save("bigpic", o, "오늘 쓸 부품 다섯 개를 한 줄에 놓았어요. 왼쪽부터 손님 리뷰 같은 값을 틀에 넣으면 메시지가 돼요. 그 메시지를 모델에 넣으면 세 가지 모양으로 받을 수 있어요. invoke는 답 하나를 AIMessage로, stream은 조각 여러 개로, with_structured_output은 검사까지 끝난 Pydantic 객체로 줘요. 회색 글씨가 오늘 몇 파트에서 그 칸을 보는지예요. 이 칸들을 잇는 방법이 4파트의 파이프 기호예요.")

# =====================================================================================================================
# part 2: 모델과 메시지
# =====================================================================================================================
o = d.page("run_basic", "2. 모델과 메시지", "invoke의 답은 AIMessage 객체로 와요")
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
d.save("run_basic", o, "chat_basics.py를 실행했어요. invoke가 돌려준 reply는 AIMessage 객체예요. 1강에서 대괄호로 찍은 ai가 바로 이 객체의 type이었어요. 답 글자는 content에, 토큰 수는 usage_metadata에 있어요. system 메시지에서 한 문장으로 해요체로 답하라고 했더니 그대로 따랐어요. LLM API와 프롬프팅 2강의 response.message.content와 같은 자리예요. 토큰 수는 다음 장에서 LLM API 과목 이름과 나란히 봐요." + RUNN, part=("p2", "모델과 메시지"))

o = d.page("messages", "2. 모델과 메시지", "SystemMessage와 HumanMessage가 role 칸을 대신해요")
c = Code(96, 220, 1728, src(ME + "chat_basics.py", 6, 9), title="chat_basics.py", lang="py", fs=26, sid="messages")
o.append(c.html())
o.append(c.mark(1, 1, "SystemMessage", MSG))
o.append(c.tag(1, 1, 'role "system"', MSG))
o.append(c.mark(2, 2, "HumanMessage", Q))
o.append(c.tag(2, 2, 'role "user"', Q))
ry = 220 + c.h + 60
rows_ = [["SystemMessage(\"…\")", '{"role": "system", "content": "…"}', "규칙, 말투"], ["HumanMessage(\"…\")", '{"role": "user", "content": "…"}', "사람의 질문"],
         ["AIMessage", '{"role": "assistant", "content": "…"}', "모델의 답 (invoke가 돌려줘요)"]]
o.append(table(96, ry, 1728, [("LangChain", 460), ("LLM API 과목 dict", 760), ("무엇", 508)], rows_, fs=26, rowh=84, colors={(0, 0): MSG, (1, 0): Q, (2, 0): A}, mono_cols=(0, 1), attrs=STAGGER(3, 80)))
o.append(caption(ry + table_h(rows_, 84) + 40, "질문 하나만 보낼 때는 model.invoke(\"글자\")처럼 글자만 넘겨도 돼요. HumanMessage 하나로 바꿔 보내요.", 4))
d.save("messages", o, "메시지 객체는 LLM API 과목의 dict를 감싼 것이에요. SystemMessage는 role이 system인 dict, HumanMessage는 user인 dict예요. 모델의 답은 AIMessage로 와요. 대화를 이어 가려면 LLM API와 프롬프팅 3강처럼 이 AIMessage를 리스트에 붙이고 다음 HumanMessage를 붙여요. 객체로 쓰면 회사마다 조금씩 다른 메시지 모양을 LangChain이 맞춰 줘요. 질문 하나뿐이면 다음 파트의 stream.py처럼 글자만 넘겨도 돼요.")

meta = [l for l in O("159-08").split("\n") if not any(k in l for k in ("duration", "created_at"))]
o = d.page("usage", "2. 모델과 메시지", "토큰 수는 usage_metadata에 회사와 상관없는 이름으로 와요")
t1 = Term(96, 200, 1728, [("py", "reply.usage_metadata")] + [("out", O("159-01").split("\n")[2].replace("토큰: ", ""))], fs=28, title="파이썬", sid="usage")
o.append(t1.html())
o.append(t1.mark(1, 1, "'input_tokens': 52", SET))
o.append(t1.mark(2, 1, "'output_tokens': 40", SET))
t2 = Term(96, 200 + t1.h + 40, 1728, [("py", "reply.response_metadata")] + out_rows("\n".join(meta)), fs=24, title="파이썬 · 같은 질문을 한 번 더 (시간 줄은 뺐어요)", sid="usage")
o.append(t2.html())
USAGE_MARKS = []
for k, key in enumerate(("prompt_eval_count", "eval_count")):
    hits = [i for i, (_, s_) in enumerate(t2.rows) if s_.startswith(key + ":")]
    if hits:
        o.append(t2.mark(1 + k, hits[0], key, GRAY))
o.append(t2.tag(3, t2.find("prompt_eval_count"), "LLM API 과목에서 본 Ollama의 칸 이름 그대로", GRAY))
o.append(caption(200 + t1.h + 40 + t2.h + 36, "LLM 운영 과목에서 비용을 셀 때는 위 이름만 보면 돼요. 아래 칸은 회사마다 달라요.", 4))
d.save("usage", o, "토큰 수는 usage_metadata에 input_tokens, output_tokens, total_tokens로 와요. 어느 회사 모델이든 이 세 이름이에요. 아래는 같은 질문을 한 번 더 보내고 response_metadata를 찍은 결과예요. 여기에는 LLM API와 프롬프팅 2강에서 본 Ollama의 칸 이름이 그대로 들어 있어요. prompt_eval_count가 input_tokens, eval_count가 output_tokens가 된 거예요. 회사를 바꾸면 아래 칸의 이름은 바뀌지만 위 세 이름은 그대로라서, LLM 운영 과목에서 비용을 셀 때 위만 봐요." + RUNN)

# =====================================================================================================================
# part 3: 스트리밍
# =====================================================================================================================
o = d.page("stream", "3. 스트리밍", "stream은 답이 생기는 대로 조각을 하나씩 줘요")
c = Code(96, 200, 1728, src(ME + "stream.py", 5, 8), title="stream.py", lang="py", fs=28, sid="stream")
o.append(c.html())
o.append(c.mark(1, 1, "model.stream(", A))
xs, y0 = 96, 200 + c.h + 100
o.append(p(f"position:absolute;left:96px;top:{y0 - 54}px;font-size:28px;font-weight:700;color:{SUB}", "uv run stream.py 로 받은 조각", fade(2)))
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
o.append(tag(xs + 14, fy + 52, "끝 신호와 토큰 수를 담은 조각", GRAY, 3, size=32))
o.append(caption(fy + 160, "조각 하나가 대체로 토큰 하나예요. 채팅 화면에서 글자가 한 자씩 나오는 것이 이 조각들이에요.", 4))
d.save("stream", o, "invoke 대신 stream을 부르면 답이 다 만들어질 때까지 기다리지 않고, 생기는 대로 조각을 하나씩 줘요. for 문으로 받으면서 바로 찍어요. 메뉴 세 개를 쉼표로 이어 달라고 했더니 열여섯 조각이 왔어요. 아메리카노가 다섯 조각인 것은 LLM API와 프롬프팅 1강에서 본 토큰 나누기 그대로예요. 끝의 빈 조각 둘은 다 끝났다는 신호와 토큰 수를 담은 마지막 조각이라 글자가 없어요. ollama 패키지라면 ollama.chat에 stream=True를 주는 일이에요. 코드의 flush=True는 조각을 받는 대로 바로 화면에 내보내라는 뜻이에요. 이 값이 없으면 파이썬이 글자를 모았다가 줄이 끝날 때 한꺼번에 보여 줘서 조각으로 온 티가 안 나요." + RUNN, part=("p3", "스트리밍"))

ADD = '''chunks = list(model.stream("아메리카노, 라떼, 레몬 에이드를 쉼표로 이어 한 줄로 적어 주세요."))
total = chunks[0]
for c in chunks[1:]:
    total = total + c'''
o = d.page("chunk_add", "3. 스트리밍", "조각은 AIMessageChunk라서 더하면 답 하나가 돼요")
c = Code(96, 200, 1728, ADD, title="gen_slides_extra.py", lang="py", fs=29, sid="chunk_add")
o.append(c.html())
o.append(c.mark(1, 3, "total + c", A))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("159-09")), fs=37, title="터미널", sid="chunk_add")
o.append(t.html())
o.append(t.mark(2, t.find("첫 조각"), "AIMessageChunk", MSG))
o.append(t.rows_band(3, t.find("더한 글자"), t.find("더한 글자"), A, 0.30))
o.append(t.mark(4, t.find("더한 토큰"), "output_tokens", SET))
d.save("chunk_add", o, "조각 하나하나는 AIMessageChunk라는 객체예요. 이 객체는 더하기 기호로 이어 붙일 수 있어요. 첫 조각에 나머지를 차례로 더하면 글자가 다 이어진 답 하나가 돼요. 마지막 조각에 들어 있던 토큰 수도 더한 결과에 남아요. 그래서 화면에는 조각을 흘려 보여 주고, 다 받은 뒤에는 대화 기록에 답 하나로 저장할 수 있어요." + RUNN)

# =====================================================================================================================
# part 4: 프롬프트 틀
# =====================================================================================================================
o = d.page("template", "4. 프롬프트 틀", "ChatPromptTemplate은 빈칸이 있는 메시지 목록이에요")
c = Code(96, 200, 1728, src(ME + "template.py", 7, 19), title="template.py", lang="py", fs=26, lh=1.7, sid="template")
o.append(c.html())
o.append(c.mark(1, 1, '"system"', MSG))
o.append(c.mark(1, 2, '"human"', MSG))
o.append(c.ring(2, 7, "{review}", Q))
o.append(c.tag(2, 7, "빈칸", Q))
o.append(c.tag(3, 2, "LLM API와 프롬프팅 4강의 네 칸", MSG))
o.append(why("리뷰마다 f-string 함수를 새로 짜지 않고, 틀 하나를 여러 코드에서 같이 써요", 4))
d.save("template", o, "LLM API와 프롬프팅 4강에서 만든 네 칸 프롬프트를 틀로 만들었어요. from_messages에 역할과 글을 짝으로 적은 목록을 넘겨요. system과 human이 LLM API 과목의 role이에요. 테두리 친 중괄호 review가 빈칸이에요. f-string처럼 보이지만 f가 없어요. 틀을 만들 때는 비워 두고, 쓸 때 채워요. 4강에서는 섞임 기준을 6강에서 더했는데, 이 틀에는 처음부터 넣었어요.", part=("p4", "프롬프트 틀"))

o = d.page("filled", "4. 프롬프트 틀", "invoke에 빈칸 값을 주면 메시지 두 개가 채워져요")
c = Code(96, 200, 1728, src(ME + "template.py", 21, 21), title="template.py", lang="py", fs=28, sid="filled")
o.append(c.html())
o.append(c.mark(1, 0, '"라떼는 고소한데 자리가 너무 좁아요."', Q))
rows = out_rows(O("159-05"), "out")
t = Term(96, 200 + c.h + 30, 1728, rows, fs=24, title="채운 메시지", sid="filled")
o.append(t.html())
o.append(t.mark(1, t.find("라떼는 고소한데"), "라떼는 고소한데 자리가 너무 좁아요.", Q))
o.append(t.tag(2, t.find("[system]"), "SystemMessage", MSG))
o.append(t.tag(2, t.find("[human]"), "HumanMessage", MSG))
d.save("filled", o, "틀의 invoke에 빈칸 이름과 값을 dict로 넘기면 빈칸이 채워진 메시지가 나와요. 모델은 아직 부르지 않았어요. 찍어 보면 system 메시지 하나와 human 메시지 하나예요. review 자리에 손님 리뷰가 들어갔어요. 모델에 보내기 전에 이렇게 채운 결과를 찍어 보면, 프롬프트가 생각대로 만들어졌는지 확인할 수 있어요. README의 실행 결과에서 채운 틀: system, human으로 찍힌 것이 이 두 메시지예요." + NORUN)

o = d.page("pipe", "4. 프롬프트 틀", "prompt | model은 틀을 채워 바로 모델에 넘겨요")
c = Code(96, 200, 1728, src(ME + "template.py", 24, 24), title="template.py", lang="py", fs=30, sid="pipe")
o.append(c.html())
o.append(c.mark(1, 0, "|", NODE))
dy = 200 + c.h + 70
o.append(nbox(96, dy, 330, 200, '{"review": …}', Q, "넣는 값", order=2, fs=28))
o.append(arrow(434, dy + 100, 506, dy + 100, MSG, 2))
o.append(nbox(514, dy, 300, 200, "prompt", MSG, "빈칸 채우기", order=2, fs=34))
o.append(arrow(822, dy + 100, 894, dy + 100, MSG, 3))
o.append(nbox(902, dy, 330, 200, "메시지 두 개", MSG, "system, human", order=3, fs=30, mono=False))
o.append(arrow(1240, dy + 100, 1312, dy + 100, SLATE, 3))
o.append(nbox(1320, dy, 220, 200, "model", SLATE, "묻기", order=3, fs=34))
o.append(arrow(1548, dy + 100, 1620, dy + 100, A, 4))
o.append(nbox(1628, dy, 196, 200, "AIMessage", A, None, order=4, fs=24))
t = Term(96, dy + 270, 860, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("159-12").split("\n")], fs=32, title="파이썬", sid="pipe")
o.append(f'<div{rise(5)}>' + t.html() + '</div>')
o.append(tag(1000, dy + 270 + t.h / 2, "앞의 결과를 뒤에 넘기는 한 덩어리", NODE, 5, size=32))
d.save("pipe", o, "세로 막대 기호는 앞의 결과를 뒤에 넘긴다는 뜻이에요. prompt | model은 빈칸 값을 받아 틀을 채우고, 채운 메시지를 모델에 넣어 AIMessage를 받는 한 덩어리가 돼요. 이 덩어리도 invoke, stream, batch를 그대로 써요. 왼쪽 아래는 이렇게 이은 것의 종류예요. RunnableSequence, 차례대로 실행하는 묶음이라는 뜻이에요. 이렇게 잇는 방식을 LCEL이라고 불러요. 이 과목에서는 틀과 모델을 잇는 이 한 줄만 써요." + NORUN)

o = d.page("batch", "4. 프롬프트 틀", "batch로 리뷰 세 개를 한 번에 보내요")
c = Code(96, 200, 1728, src(ME + "template.py", 24, 28), title="template.py", lang="py", fs=25, sid="batch")
o.append(c.html())
o.append(c.mark(1, 2, "chain.batch", NODE))
o.append(c.mark(1, 2, '[{"review": r} for r in reviews]', Q))
t = Term(96, 200 + c.h + 40, 1728, [("cmd", "uv run template.py")] + out_rows(O("159-03")), fs=31, title="터미널", sid="batch")
o.append(t.html())
for k, w in enumerate(("섞임", "나쁨", "좋음")):
    o.append(t.mark(2 + (k > 0), 2 + k, "분류: " + w, A))
o.append(caption(200 + c.h + 40 + t.h + 40, "답은 넣은 순서대로 리스트로 와요. 첫 리뷰처럼 좋은 점과 나쁜 점이 섞인 것도 기준대로 나눴어요.", 4))
d.save("batch", o, "리뷰 여러 개를 나눌 때는 batch에 입력 dict의 리스트를 넘겨요. 답은 넣은 순서와 같은 순서의 AIMessage 리스트로 와요. 그래서 enumerate로 리뷰와 짝을 맞춰 찍었어요. 하나씩 invoke하는 for 문보다 코드가 짧고, 모델 서버가 허락하면 동시에 보내요. Ollama가 요청을 한 번에 몇 개씩 처리하게 켜져 있는지에 따라 빨라지는 정도가 달라요. 세 리뷰를 섞임, 나쁨, 좋음으로 맞게 나눴어요." + RUNN)

# =====================================================================================================================
# part 5: 구조화 출력
# =====================================================================================================================
o = d.page("structured", "5. 구조화 출력", "with_structured_output은 검사까지 끝난 객체를 돌려줘요")
c = Code(96, 196, 1728, src(ME + "structured.py", 7, 20), title="structured.py", lang="py", fs=19, sid="structured")
o.append(c.html())
o.append(c.mark(1, 11, "model.with_structured_output(Order)", MSG))
t = Term(96, 196 + c.h + 26, 1728, [("cmd", "uv run structured.py")] + out_rows(O("159-04")), fs=21, title="터미널", sid="structured")
o.append(t.html())
o.append(t.mark(2, 1, "Order", MSG))
o.append(t.mark(3, 1, "qty=2", A))
o.append(t.mark(3, 1, "option='얼음 적게'", A))
d.save("structured", o, "LLM API와 프롬프팅 5강의 주문 읽기예요. Item과 Order는 5강과 같은 Pydantic 클래스예요. 메뉴는 세 가지 중 하나, 개수는 1부터 20까지예요. 모델에 with_structured_output으로 Order를 주면, 답을 글자가 아니라 Order 객체로 돌려주는 reader가 돼요. 실행하면 라떼 두 잔에 얼음 적게, 레몬 에이드 한 잔이 객체로 왔어요. 바로 item.menu처럼 칸을 꺼내 써요." + RUNN, part=("p5", "구조화 출력"))

o = d.page("vs_format", "5. 구조화 출력", "LLM API와 프롬프팅 5강의 두 단계를 한 줄로 줄여요")
c1 = Code(96, 200, 1728, src("142-structured-output/src/order.py", 27, 35), title="LLM API와 프롬프팅 5강 · order.py", lang="py", fs=25, sid="vs_format")
o.append(c1.html())
o.append(c1.mark(1, 3, "format=Order.model_json_schema()", MSG))
o.append(c1.mark(2, 8, "Order.model_validate_json(raw)", A))
c2 = Code(96, 200 + c1.h + 40, 1728, src(ME + "structured.py", 18, 18), title="structured.py", lang="py", fs=28, sid="vs_format")
o.append(f'<div{rise(3)}>' + c2.html() + '</div>')
o.append(c2.mark(3, 0, "with_structured_output(Order)", MSG))
o.append(caption(200 + c1.h + 40 + c2.h + 40, "검사에 실패했을 때 다시 묻는 for 문은 줄어들지 않아요. 다음 장에서는 검사를 통과한 틀린 답을 봐요.", 4))
d.save("vs_format", o, "5강에서는 두 단계였어요. ollama.chat의 format에 스키마를 넘겨서 모양을 맞추게 하고, 받은 글자를 model_validate_json으로 검사해 객체로 바꿨어요. with_structured_output이 이 두 단계를 한 번에 해요. 스키마를 넘기는 일도, 받은 글자를 검사하는 일도 안에서 해요. 다만 5강의 for 문, 곧 형식이 틀리면 오류를 붙여 한 번 더 묻는 부분은 여기 없어요. 검사에 실패하면 오류가 그대로 우리 코드로 올라와요.")

V10 = O("159-10")
VALID_ERR = V10.startswith("1 validation error") or "ValidationError" in V10 or "validation error" in V10
o = d.page("validation", "5. 구조화 출력", "범위를 넘는 주문은 검사에서 막혀요" if VALID_ERR else "검사를 통과한 객체도 손님 말과 다를 수 있어요")
c = Code(96, 200, 1728, 'reader.invoke("라떼 서른 잔 주세요.")\n' + src(ME + "structured.py", 9, 9).strip(), title="structured.py의 reader로", lang="py", fs=40, lh=1.8, sid="validation")
o.append(c.html())
o.append(c.mark(1, 0, "서른 잔", Q))
o.append(c.mark(1, 1, "le=20", SET))
t = Term(96, 200 + c.h + 40, 1728, out_rows(V10), fs=fit_fs(out_rows(V10), 1728, 44), lh=1.8, title="터미널", sid="validation")
o.append(t.html())
if VALID_ERR:
    o.append(t.box(2, 0, t.rows[0][1].strip(), ERR))
    hit = [i for i, (_, s_) in enumerate(t.rows) if "less than or equal to 20" in s_]
    if hit:
        o.append(t.mark(3, hit[0], "less than or equal to 20", SET))
    o.append(caption(200 + c.h + 40 + t.h + 40, "검사는 해 주지만 다시 묻지는 않아요. LLM API와 프롬프팅 5강의 for 문처럼 오류를 붙여 다시 묻는 코드는 우리가 짜요.", 4))
    VALID_NOTES = ("손님이 라떼 서른 잔을 주문했어요. Item의 qty는 20까지라서 모델이 30을 넣으면 검사에서 걸려요. with_structured_output은 받은 답을 Order로 바꾸다가 오류를 올려 보내요. Ollama에서는 OutputParserException, OpenAI 모델에서는 pydantic의 ValidationError예요. "
                   "메시지에 어느 칸이 왜 틀렸는지 적혀 있어요. 5강에서는 이 오류를 잡아서 오류 글을 붙여 한 번 더 물었어요. 그 부분은 부품이 대신해 주지 않으니 우리가 짜요. "
                   "서른 잔처럼 정말 많은 주문은 다시 물어도 소용없으니, 사람에게 넘기는 길도 같이 만들어 둬요. 화면은 오류 메시지의 앞 세 줄만 보여 줬어요.")
else:
    o.append(t.box(2, 0, "qty=3", ERR, width=4))
    o.append(t.box(3, 0, "option='잔'", ERR, width=4))
    o.append(caption(200 + c.h + 40 + t.h + 40, "모양은 맞아서 검사를 통과했어요. 손님 말과 맞는지는 스키마가 확인하지 않아요.", 4))
    VALID_NOTES = ("손님이 라떼 서른 잔을 주문했어요. qty는 20까지라서 30이 오면 검사에서 걸리는지 보려던 실험이에요. 그런데 오류가 나지 않았어요. "
                   "모델이 서른을 3으로 읽고, 남은 잔이라는 글자를 option에 넣었어요. 메뉴도 맞고 숫자도 1과 20 사이라서 검사는 통과했어요. "
                   "정말 30이 왔다면 Ollama에서는 OutputParserException이 나요. OpenAI 모델이라면 같은 일이 pydantic의 ValidationError로 와서, 다시 묻는 코드는 두 오류를 함께 잡아요. "
                   "스키마는 모양을 맞춰 줄 뿐 손님 말과 맞는지는 확인하지 않아요. 그래서 RAG 과목의 check처럼 내용을 한 번 더 보는 코드와, 큰 주문은 사람에게 넘기는 길이 여전히 필요해요.")
d.save("validation", o, VALID_NOTES + RUNN)

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "LLM API 과목 코드의 자리마다 LangChain 이름이 하나씩 있어요")
rows_ = [['ollama.chat(model="…", messages=[…])', 'init_chat_model("ollama:…").invoke([…])'],
         ["response.message.content", "reply.content"],
         ["prompt_eval_count, eval_count", "reply.usage_metadata"],
         ["stream=True", "model.stream(…)"],
         ["f-string 프롬프트 함수", "ChatPromptTemplate"],
         ["format=스키마 뒤 model_validate_json()", "model.with_structured_output(Order)"]]
o.append(table(96, 210, 1728, [("LLM API 과목 (ollama)", 864), ("LangChain", 864)], rows_, fs=26, rowh=96,
               colors={(i, 1): (A if i in (1, 3) else MSG) for i in range(6)}, mono_cols=(0, 1), attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rows_, 96) + 40, "다른 회사 모델로 옮길 때는 init_chat_model 줄의 회사 글자와 설정, 그리고 패키지를 고쳐요.", 2))
d.save("compare", o, "오늘 본 것을 LLM API 과목 코드와 한 표에 놓았어요. 넷째 줄의 stream=True만 LLM API 과목에서 안 써 본 값이에요. 왼쪽은 ollama 패키지에서만 맞는 이름이고, 오른쪽은 LangChain이 회사마다 맞춰 주는 이름이에요. 하는 일은 줄마다 같아요. 그래서 LLM API 과목에서 배운 내용은 하나도 버리지 않아요. 프롬프트를 어떻게 쓰는지, 왜 검사하는지는 그대로예요. 오른쪽으로 짜 두면 Ollama에서 연습한 코드를 회사의 클라우드 모델로 옮길 때 첫 줄과 패키지만 고쳐요. 첫 줄에서는 회사 글자를 바꾸고, seed처럼 그 회사가 안 받는 설정을 빼요. seed를 남기면 Anthropic은 모델을 부르는 순간 TypeError로 멈춰요.", part=("p6", "비교와 오류"))

o = d.page("e_key", "6. 비교와 오류", "빈칸 이름이 틀리면 missing variables가 나와요")
c = Code(96, 200, 1728, 'prompt.invoke({"text": "라떼는 고소한데 자리가 너무 좁아요."})', title="빈칸 이름을 틀린 코드", lang="py", fs=34, lh=1.7, sid="e_key")
o.append(c.html())
o.append(c.box(1, 0, '"text"', ERR, width=4))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("159-06")), fs=30, lh=1.6, title="터미널", sid="e_key")
o.append(t.html())
o.append(t.mark(2, 0, "missing variables {'review'}", ERR))
o.append(t.mark(3, t.find("Received"), "Received: ['text']", Q))
fx = Code(96, 200 + c.h + 40 + t.h + 40, 1728, 'prompt.invoke({"review": "라떼는 고소한데 자리가 너무 좁아요."})', title="고치기", lang="py", fs=34, lh=1.7, sid="e_key")
o.append(f'<div{rise(4)}>' + fx.html() + '</div>')
o.append(fx.mark(4, 0, '"review"', NODE))
d.save("e_key", o, "틀의 빈칸은 review인데 text라는 이름으로 값을 넘겼어요. 그러면 KeyError가 나고, 메시지에 빠진 빈칸 이름과 받은 이름이 같이 나와요. Expected 뒤가 틀이 원하는 이름, Received 뒤가 우리가 넘긴 이름이에요. 둘을 맞추면 돼요. 이 메시지 뒤에는 중괄호를 두 번 쓰라는 안내와 문서 주소가 이어지는데, 그건 다음 장의 경우예요. 화면은 메시지의 첫 줄만 보여 줬어요." + NORUN)

BAD = "bad = ChatPromptTemplate.from_messages([(\"human\", '리뷰를 나눠요. 예: {\"분류\": \"좋음\"}\\n<review>{review}</review>')])"
GOOD = "good = ChatPromptTemplate.from_messages([(\"human\", '리뷰를 나눠요. 예: {{\"분류\": \"좋음\"}}\\n<review>{review}</review>')])"
b7 = O("159-07").split("\n---\n")
o = d.page("e_brace", "6. 비교와 오류", "틀에 JSON 예시를 넣으면 중괄호를 두 번 써요")
c1 = Code(96, 200, 1728, BAD, title="gen_slides_extra.py · 그대로 넣은 틀", lang="py", fs=23, sid="e_brace")
o.append(c1.html())
o.append(c1.box(1, 0, '{"분류": "좋음"}', ERR))
t1 = Term(96, 200 + c1.h + 24, 1728, out_rows(b7[0]), fs=22, title="터미널", sid="e_brace")
o.append(t1.html())
o.append(t1.mark(1, 0, "missing variables {'\"분류\"'}", ERR))
c2 = Code(96, 200 + c1.h + 24 + t1.h + 40, 1728, GOOD, title="중괄호를 두 번", lang="py", fs=23, sid="e_brace")
o.append(f'<div{rise(2)}>' + c2.html() + '</div>')
o.append(c2.mark(2, 0, "{{", NODE))
o.append(c2.mark(2, 0, "}}", NODE))
t2 = Term(96, 200 + c1.h + 24 + t1.h + 40 + c2.h + 24, 1728, [("out", l) for l in b7[1].split("\n")], fs=26, title="채운 메시지", sid="e_brace")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 0, '{"분류": "좋음"}', A))
d.save("e_brace", o, "틀에서는 중괄호가 빈칸 표시예요. 그래서 출력 형식 예시로 JSON을 그대로 넣으면, 그 안의 분류라는 글자까지 빈칸으로 읽어요. 앞 장과 같은 missing variables 오류가 나는데, 빠졌다는 이름이 이상하게 따옴표 붙은 분류예요. 글자 그대로의 중괄호를 쓰고 싶으면 두 번 겹쳐 써요. 채운 결과에서는 다시 하나로 돌아와요. LLM API와 프롬프팅 5강처럼 JSON 모양을 예시로 보여 줄 때 자주 만나요. 오류 메시지는 첫 줄만 보여 줬어요." + NORUN)

o = d.page("e_pkg", "6. 비교와 오류", "다른 회사 모델은 그 회사 패키지가 있어야 만들어져요")
c = Code(96, 200, 1728, 'init_chat_model("openai:gpt-6.1-terra")', title="회사만 바꾼 코드", lang="py", fs=34, lh=1.7, sid="e_pkg")
o.append(c.html())
o.append(c.mark(1, 0, "openai", SLATE))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("159-11")), fs=28, title="터미널", sid="e_pkg")
o.append(t.html())
o.append(t.box(2, t.find("requires"), "requires the langchain-openai package", ERR))
fx = Code(96, 200 + c.h + 40 + t.h + 40, 1728, "uv add langchain-openai", title="고치기", lang="sh", fs=34, lh=1.7, sid="e_pkg")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(200 + c.h + 40 + t.h + 40 + fx.h + 40, "패키지를 넣은 뒤에는 그 회사의 API 키도 있어야 실제로 불러요. 이 과목은 Ollama로만 실습해요.", 4))
d.save("e_pkg", o, "init_chat_model은 회사 글자를 보고 그 회사의 연결 패키지를 찾아요. openai라고 적었는데 langchain-openai가 없으면 이 ImportError가 나요. 1강에서 anthropic으로 본 것과 같은 모양이에요. 콜론 뒤의 모델 이름은 예시예요. 회사는 옛 모델을 없애기도 하니 쓸 때마다 그 회사 문서에서 지금 있는 이름을 골라요. 메시지가 pip install을 권하지만 우리는 uv add로 넣어요. 패키지만 넣는다고 끝은 아니에요. 그 회사의 API 키를 환경 변수로 줘야 실제로 불러요. 이 과목은 키를 받지 않고 Ollama로만 실습해요." + NORUN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
CONFIG = extra().split("CONFIG = '''")[1].split("'''")[0]
o = d.page("x_config", "7. 실제 상황", "모델 이름을 환경 변수로 빼면 코드를 안 고치고 바꿔요")
c = Code(96, 200, 1728, CONFIG, title="모델 이름을 밖에서 받는 코드", lang="py", fs=27, sid="x_config")
o.append(c.html())
o.append(c.mark(1, 3, 'os.environ["LLM_MODEL"]', SET))
rows = [("dim" if l.startswith("#") else "err" if "Error" in l else "out", l) for l in O("159-13").split("\n")]
t = Term(96, 200 + c.h + 40, 1728, rows, fs=28, title="LLM_MODEL 값을 바꿔 두 번 실행", sid="x_config")
o.append(t.html())
o.append(t.mark(2, 1, "ChatOllama", A))
o.append(t.mark(3, 3, "ChatAnthropic", SLATE))
o.append(caption(200 + c.h + 40 + t.h + 40, "개발할 때는 Ollama, 서비스에서는 회사 모델처럼 자리마다 다른 값을 줘요.", 4))
d.save("x_config", o, "실제 서비스에서는 모델 이름을 코드에 적지 않고 환경 변수로 받는 일이 많아요. 위 코드는 LLM_MODEL 값을 그대로 init_chat_model에 넘겨요. 같은 코드를 값만 바꿔 두 번 실행했어요. ollama 값이면 ChatOllama가 만들어지고, anthropic 값이면 ChatAnthropic을 만들려다 패키지가 없다고 멈춰요. 코드는 한 글자도 안 바꿨어요. 값은 맥과 Git Bash라면 LLM_MODEL=값 uv run 파일 이름처럼 명령 앞에 붙이고, PowerShell이라면 $env:LLM_MODEL에 먼저 넣어요. 안 넣으면 KeyError로 멈춰요. 그리고 이 코드에는 temperature와 seed를 넣지 않았어요. 회사마다 안 받는 설정이 달라서, 값만 바꿔 쓸 코드에는 옮겨 갈 회사들이 모두 받는 설정만 적어요. 내 컴퓨터에서는 Ollama로 연습하고, 서비스 서버에서는 키가 있는 회사 모델로 돌리는 식이에요. 두 줄 모두 모델을 부르지는 않았어요." + NORUN, part=("p7", "실제 상황"))

o = d.page("x_team", "7. 실제 상황", "팀이 같이 쓰는 틀은 빈칸 이름부터 물어봐요")
t = Term(96, 210, 1728, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("159-14").split("\n")], fs=44, title="파이썬", sid="x_team")
o.append(t.html())
o.append(t.mark(1, 1, "'review'", Q))
c = Code(96, 210 + t.h + 40, 1728, src(ME + "template.py", 24, 26), title="template.py", lang="py", fs=32, lh=1.8, sid="x_team")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(2, 2, '"review"', Q))
o.append(caption(210 + t.h + 40 + c.h + 40, "틀은 한 파일에 두고 여러 코드에서 import해요. 빈칸 이름은 input_variables로 확인하고 맞춰요.", 3))
d.save("x_team", o, "팀이 리뷰 분류 틀 하나를 같이 쓴다고 해 봐요. 틀은 한 파일에 두고 필요한 코드에서 불러 써요. 남이 만든 틀을 쓸 때는 어떤 빈칸이 있는지부터 알아야 해요. input_variables를 찍으면 빈칸 이름 목록이 나와요. 이 틀은 review 하나예요. 넘기는 dict의 키를 이 이름에 맞추면 6파트의 missing variables 오류를 만나지 않아요. 틀의 글을 고치면 그 틀을 쓰는 모든 코드의 프롬프트가 같이 바뀌니, LLM API와 프롬프팅 6강처럼 평가셋으로 다시 재 보고 바꿔요." + NORUN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["KeyError: Input to ChatPromptTemplate is missing variables {'review'}", "빈칸 이름과 넘긴 dict 키가 달라요", "prompt.input_variables로 이름 확인"],
           ["missing variables {'\"분류\"'}", "틀 안의 JSON 중괄호를 빈칸으로 읽었어요", "글자 그대로의 중괄호는 {{ }}"],
           ["ImportError: Initializing ChatOpenAI requires the langchain-openai package", "회사 패키지가 없어요", "uv add langchain-openai, 키는 환경 변수로"],
           ["stream()이 한 번에 다 나와요", "출력을 줄 끝에서만 화면에 보여 줘요", "print(…, end=\" \", flush=True)"],
           ["OutputParserException: Failed to parse Order from completion …", "답이 스키마 범위를 넘었어요", "ValidationError(OpenAI)와 함께 잡아 다시 묻기"]],
          "오늘 만난 오류를 한 표에 모았어요. 위 세 줄은 실제로 받은 메시지예요. 넷째 줄은 오류는 아니지만 stream을 처음 쓰면 자주 묻는 증상이에요. 터미널이 줄이 끝날 때까지 글자를 모아 두었다가 보여 줘서 그래요. 마지막 줄은 5파트의 스키마 범위를 답이 넘을 때 Ollama에서 나는 오류예요. OpenAI 모델에서는 같은 일이 pydantic의 ValidationError로 와요. LLM API와 프롬프팅 5강처럼 다시 묻는 코드는 두 오류를 함께 잡고, 다시 물어도 안 되면 사람에게 넘겨요.", fs=25, rowh=118)
d.recap([("모델을 만들어요", "init_chat_model", 'init_chat_model("ollama:모델", temperature=0)', SLATE),
         ("규칙과 질문을 보내요", "메시지 객체", "[SystemMessage(…), HumanMessage(…)]", MSG),
         ("답을 흘려 받아요", "stream", "for chunk in model.stream(…):", A),
         ("같은 틀에 값만 바꿔요", "ChatPromptTemplate", 'from_messages([("human", "…{review}…")])', MSG),
         ("여러 입력을 한 번에", "batch", "(prompt | model).batch([...])", NODE),
         ("객체로 받아요", "구조화 출력", "model.with_structured_output(Order)", MSG)],
        "다음 강의에서는 RAG 과목의 검색을 LangChain으로 옮겨요. 매뉴얼을 pgvector에 넣고 검색기로 꺼내요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 모델은 init_chat_model로 만들고, 메시지 객체로 규칙과 질문을 보내요. 채팅 화면처럼 답을 흘려 보여 줄 때는 stream을 써요. 같은 프롬프트에 값만 바꿔 쓸 때는 틀을 만들고, 여러 입력은 batch로 보내요. 객체가 필요하면 with_structured_output이에요. 다음 강의는 RAG 과목에서 직접 짠 검색을 LangChain 부품으로 옮겨요.")
d.cheatsheet("LangChain 부품과 LLM API 과목 이름",
             ("코드", MSG, [("init_chat_model(\"ollama:…\")", "모델 만들기"), ("model.invoke([…])", "한 번 묻기, AIMessage"), ("reply.usage_metadata", "input_tokens, output_tokens"),
                           ("model.stream(…)", "조각(AIMessageChunk)으로"), ("prompt | model", "틀을 채워 바로 묻기"), ("with_structured_output", "검사까지 끝난 객체")]),
             ("LLM API 과목에서는", GRAY, [("ollama.chat(…)", "model.invoke"), ("role: system/user", "SystemMessage, HumanMessage"), ("eval_count", "output_tokens"),
                                 ("stream=True", "model.stream"), ("f-string 함수", "ChatPromptTemplate, {빈칸}"), ("format= + validate", "with_structured_output")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 LLM API 과목에서 같은 일을 하던 이름이에요. LLM API 과목 코드를 읽을 때와 LangChain 코드를 읽을 때 이 표로 서로 옮겨 봐요.", kw=(420, 330))

PARTS = [("Lightbulb", Q, "들어가기", "same_job", "bigpic"), ("Chat", MSG, "모델과 메시지", "run_basic", "usage"), ("Activity", A, "스트리밍", "stream", "chunk_add"),
         ("Code", MSG, "프롬프트 틀", "template", "batch"), ("Database", MSG, "구조화 출력", "structured", "validation"), ("Warning", ERR, "비교와 오류", "compare", "e_pkg"),
         ("Star", SET, "실제 상황", "x_config", "x_team")]
WANT = ["cover", "toc", "same_job", "bigpic", "run_basic", "messages", "usage", "stream", "chunk_add", "template", "filled", "pipe", "batch",
        "structured", "vs_format", "validation", "compare", "e_key", "e_brace", "e_pkg", "x_config", "x_team", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 LLM API 과목 코드와 나란히 놓고 오늘의 부품 다섯 개를 봐요. 2파트는 모델과 메시지, 3파트는 답을 조각으로 받기, 4파트는 프롬프트 틀과 batch예요. 5파트는 구조화 출력, 6파트는 LLM API 과목과 비교하고 오류를 봐요. 7파트는 모델 이름을 밖에서 받기와 팀이 같이 쓰는 틀이에요.")
