"""Generates every slide of "에이전트를 클라우드에 올리기" (AWS와 GCP 10강) and slides/deck.json.

Story: "그럼 1년이면 얼마예요?" only makes sense if somebody remembers what was asked before. Part 1 shows why an agent is
not just another web API. Part 2 reads a small agent that keeps the promise of AgentCore Runtime. Part 3 packs it into an
image and reaches the model outside the container. Part 4 lets two guests talk to it and restarts it. Part 5 chooses a
place for the agent and for its memory. Part 6 decides what to check with a script and what to ask an agent for, with three
questions the notice does not answer.

Real output: tools/demo.sh (tools/out/201-01..05.txt), Ollama 0.40.26 with qwen3:4b-instruct-2507-q4_K_M, 2026-12-28, run
twice with the same text. AgentCore Runtime was used once for livescr (2026-12-30); GCP Agent runtime was only read in the documents.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: one conversation, one piece of code or one diagram
2. labels sit on the thing (used: [] next to the answer, the session name on the request)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks (tools/clouddeck.py); guest kim teal, guest lee purple, the agent magenta
5. a comparison changes one thing (the same sentence from two guests, the same guest before and after a restart)
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "에이전트를 클라우드에 올리기", 10)
KIM, LEE = ME, NET
RUNN = " 답은 qwen3 4B가 실제로 한 답이에요."
J = lambda k: [json.loads(l) for l in read_out(HERE, "201-" + k).split("\n") if l.startswith("{")]  # noqa: E731
kim1, kim2, lee1 = J("02")
forgot = J("03")[0]
park, new, refund = J("05")


def term(rows, y=200, max_h=660, hi=50, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h, in sizes that are multiples of 5 (the marks stay on their words)."""
    pat = "|".join([re.escape(k) for k in keep] + [r"\s+", r"\S+"])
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


def big(x, y, text, color, order=None, size=40, mono=False, w=None):
    ws = f"width:{w}px;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x}px;top:{y}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.4;color:{color}", text, fade(order) if order else "")


def ask(x, y, w, who, text, color, order=None, fs=36):
    """A guest's question: a filled bubble."""
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:16px 30px;border-radius:20px;background:{color}">'
            + p(f"font-size:{fs}px;font-weight:700;line-height:1.4;color:#FFFFFF;word-break:keep-all", f'<span style="font-family:{MONO};font-weight:700">{e(who)}</span>&#160; {e(text)}') + '</div>')


def ans(x, y, w, a, order=None, fs=34, color=AGENT, bad=(), good=()):
    """The agent's real answer with its used list under it. bad/good: phrases painted red/green."""
    t = e(a["response"])
    for ws, c in ((bad, ERR), (good, OK)):
        for w_ in ws:
            assert e(w_) in t, w_
            t = t.replace(e(w_), f'<span style="color:{c};font-weight:900">{e(w_)}</span>')
    u = json.dumps(a["used"], ensure_ascii=False)
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:18px 30px 20px 30px;border-radius:20px;background:#FFFFFF;border:4px solid {color}">'
            + p(f"font-size:{fs}px;font-weight:500;line-height:1.45;color:{INK};word-break:keep-all", t)
            + p(f"margin-top:10px;font-family:{MONO};font-size:25px;font-weight:700;color:{SUB}", f'"used": {e(u)}') + '</div>')


# cover ---------------------------------------------------------------------------------------------------------------
art = [f'<div{rise(1)} style="position:absolute;left:1110px;top:270px;width:560px;box-sizing:border-box;padding:24px 34px;border-radius:24px;background:{KIM}">' + p("font-size:40px;font-weight:700;color:#FFFFFF", "회비 얼마예요?") + '</div>',
       f'<div{rise(1)}{DELAY(150)} style="position:absolute;left:1260px;top:400px;width:520px;box-sizing:border-box;padding:24px 34px;border-radius:24px;border:4px solid {lt(AGENT)};background:#252C3A">' + p("font-size:40px;font-weight:700;color:#F6F5F1", "3만 원입니다") + '</div>',
       f'<div{rise(2)} style="position:absolute;left:1110px;top:530px;width:560px;box-sizing:border-box;padding:24px 34px;border-radius:24px;background:{KIM}">' + p("font-size:40px;font-weight:700;color:#FFFFFF", "그럼 1년이면요?") + '</div>',
       f'<div{rise(2)}{DELAY(150)} style="position:absolute;left:1260px;top:660px;width:520px;box-sizing:border-box;padding:24px 34px;border-radius:24px;border:4px dashed {lt(AGENT)};background:#252C3A">' + p("font-size:40px;font-weight:700;color:#F6F5F1", "…") + '</div>']
d.cover(["에이전트를", "클라우드에", "올리기"], ["대화를 기억하고 도구를 쓰는 앱을", "이미지로 묶어 켜 봐요"], art,
        "모집 질문에 답하는 에이전트를 만들었어요. 웹 API처럼 컨테이너에 넣어 올리면 될 것 같죠. 그런데 오른쪽 대화를 봐요. 그럼 1년이면요라는 말은 앞의 대화를 모르면 답할 수 없어요. 에이전트는 대화가 이어지고, 한 번 답하는 데 오래 걸리고, 손님마다 기억이 섞이면 안 돼요. 오늘은 작은 에이전트를 이미지로 묶어 내 컴퓨터에서 켜 보고, 6강의 컨테이너로 충분한지 에이전트 전용 자리가 필요한지 골라요.")

# part 1 --------------------------------------------------------------------------------------------------------------
o = d.page("hook", "1. 들어가기", "\"그럼 1년이면 얼마예요?\"에 답하려면 앞 대화가 있어야 해요")
o.append(ask(96, 240, 900, "kim", "회비 얼마예요?", KIM, None, 44))
o.append(ans(300, 365, 1100, kim1, None, 44))
o.append(ask(96, 590, 900, "kim", "그럼 1년이면 얼마예요?", KIM, 1, 44))
o.append(big(1050, 602, "무엇이 1년이라는 걸까요?", ERR, 2, 40))
o.append(caption(780, "회비라는 말이 질문에 없어요. 누군가 앞의 두 줄을 들고 있어야 해요.", 3, size=42))
d.save("hook", o, "kim이 회비를 물었고 에이전트가 답했어요. 이어서 그럼 1년이면 얼마예요라고 물어요. 이 한 문장만 떼어 놓고 보면 무엇의 1년인지 알 수 없어요. 앞의 두 줄을 함께 봐야 회비 이야기라는 것을 알아요. 지금까지 만든 웹 API는 요청 하나를 받아 답하고 잊어도 됐어요. 에이전트는 대화를 들고 있어야 해요. 그런데 6강에서 서버는 언제든 꺼지고 여러 대로 늘어난다고 배웠어요. 그럼 대화는 어디에 둘까요? 오늘의 질문이에요." + RUNN, part=("p1", "들어가기"))

o = d.page("four", "1. 들어가기", "에이전트는 웹 API와 네 가지가 달라요")
FO = [["대화가 이어져요", "손님마다 따로 도는 자리(세션)"], ["모델을 여러 번 불러 오래 걸려요", "중간에 끊기지 않는 긴 실행 시간"], ["대부분 모델의 답을 기다려요", "기다리는 동안 요금이 덜 나오는 곳"], ["도구로 바깥일을 해요", "에이전트만의 신분과 좁은 권한"]]
o.append(table(96, 215, 1728, [("에이전트는", 800), ("그래서 필요한 것", 928)], FO, fs=40, rowh=138, attrs=STAGGER(1, 90), colors={(r, 1): AGENT for r in range(4)}))
o.append(caption(215 + table_h(FO, 138) + 44, "네 가지가 모두 작으면 6강의 컨테이너로 충분해요.", 2, size=38))
d.save("four", o, "에이전트가 보통의 웹 API와 다른 점 네 가지예요. 첫째, 대화가 이어져요. 그래서 손님마다 따로 도는 자리가 필요하고, 이 자리를 세션이라고 불러요. 둘째, 답 하나를 만들려고 모델을 여러 번 불러요. 몇 분씩 걸리기도 해서 중간에 연결을 끊는 서버면 곤란해요. 셋째, 그 시간의 대부분은 모델의 답을 기다리는 시간이에요. 아무것도 안 하는데 요금이 그대로 나가면 아깝죠. 넷째, 도구로 바깥일을 해요. 8강처럼 에이전트만의 신분과 좁은 권한이 있어야 해요. 이 네 가지가 모두 작은 서비스라면 새 서비스를 배울 까닭이 없어요.")

o = d.page("pair", "1. 들어가기", "두 클라우드 모두 에이전트 전용 자리를 팔아요")
R = [["이름", "AgentCore Runtime", "Agent runtime (옛 Agent Engine)"], ["줘야 하는 것", "약속을 지키는 이미지나 코드", "에이전트 코드나 이미지"], ["손님 나누기", "세션마다 작은 가상 컴퓨터", "세션을 저장해 두고 이어 줘요"], ["요금이 안 붙는 때", "모델을 기다리는 동안의 CPU", "다음 질문을 기다리는 동안"], ["오래 두는 기억", "AgentCore Memory", "Memory Bank"]]
o.append(pairs(96, 205, 1728, R, 1, "", 34, 122, 0.22))
o.append(caption(205 + 110 + 5 * 122 + 26, "LangGraph로 만든 에이전트도 두 곳에 모두 올릴 수 있어요.", 2, size=34))
d.save("pair", o, "두 회사 모두 에이전트를 올리는 자리를 따로 만들었어요. AWS는 Bedrock AgentCore의 Runtime이고, GCP는 Agent runtime이에요. GCP 쪽은 Agent Engine이라는 이름으로 적힌 글이 아직 많아요. AgentCore Runtime은 정해 둔 약속을 지키는 이미지나 코드를 주면 돼요. 약속은 다음 파트에서 봐요. 손님을 나누는 방식이 조금 달라요. AWS는 세션마다 작은 가상 컴퓨터를 따로 주고, 한 세션은 8시간까지예요. 따로 정하지 않으면 15분 동안 말이 없을 때 그 전에 끝나요. GCP는 세션을 저장해 두고 이어 줘요. 요금은 기다리는 시간을 어떻게 셈하는지가 달라요. 자세한 조건은 자주 바뀌니 쓰기 전에 요금 페이지를 다시 봐요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("contract", "2. 에이전트 읽기", "약속은 주소 두 개와 8080번 포트예요")
o.append(nbox(96, 330, 380, 260, "AgentCore Runtime", AWS, "또는 내 컴퓨터의 curl", fs=34, mono=False))
o.append(nbox(1100, 230, 724, 460, "", AGENT, None))
o.append(big(1140, 250, "컨테이너 · 8080번", AGENT, None, 34))
for k, (m, pth, s_, c_) in enumerate((("GET", "/ping", "살아 있어요?", OK), ("POST", "/invocations", "질문이에요", AGENT))):
    y = 330 + k * 180
    o.append(arrow(500, y + 65, 1130, y + 65, c_, k + 1, 7, 22, wipe=True))
    o.append(label(810, y + 65, m, c_, k + 1, 30))
    o.append(nbox(1150, y, 624, 130, pth, c_, s_, order=k + 1, fs=44))
o.append(caption(750, "두 주소만 답하면 안에서 무엇으로 만들었는지는 묻지 않아요.", 3, size=40))
o.append(why("약속이 웹 주소라서 FastAPI로도 되고, 내 컴퓨터에서도 똑같이 시험해요", 4))
d.save("contract", o, "AgentCore Runtime이 정해 둔 약속이에요. 컨테이너는 8080번 포트에서 듣고, 주소 두 개에 답해요. ping은 살아 있는지 물어보는 곳이에요. invocations는 질문을 받는 곳이고요. 6강에서 ECS가 살아 있는지 물어볼 주소를 적었던 것과 같은 일이에요. 약속만 지키면 안에서 LangGraph를 쓰든 파이썬 몇 줄로 쓰든 상관없어요. 우리는 이미 아는 FastAPI로 만들어요. 약속이 평범한 웹 주소라는 것이 큰 장점이에요. 클라우드에 올리기 전에 curl로 똑같이 시험해 볼 수 있어요.", part=("p2", "에이전트 읽기"))

agent = src(HERE, "project", "agent.py")
AL = agent.split("\n")
i0 = next(i for i, l in enumerate(AL) if l.startswith('@app.post("/invocations")'))
i1 = next(i for i, l in enumerate(AL) if "for _ in range(4)" in l)
o = d.page("session", "2. 에이전트 읽기", "손님을 나누는 곳은 이 한 줄이에요")
code = "\n".join([next(l for l in AL if l.startswith("sessions:")), ""] + AL[i0:i0 + 3])
code = code.replace('[{"role": "system", "content": SYSTEM}]', "[…]")   # cut for width, said in the notes
c = Code(96, 200, 1728, code, title="agent.py", lang="py", fs=30, sid="session")
o.append(c.html())
o.append(c.mark(1, c.find("sessions.setdefault"), "sessions.setdefault(x_amzn_bedrock_agentcore_runtime_session_id", LEE, alpha=0.39))
o.append(c.tag(2, 0, "서버의 메모리에 있는 사전이에요", ERR, size=32))
y = 200 + c.h + 40
o.append(big(96, y, "sessions", INK, 3, 40, mono=True))
for k, (n, c_, t_) in enumerate((("kim", KIM, "회비 얼마예요? · 3만 원입니다 · 그럼 1년이면 …"), ("lee", LEE, "그럼 1년이면 얼마예요?"))):
    yy = y + 75 + k * 105
    o.append(chip(96, yy, n, c_, rise(3), fs=36, fill=True))
    o.append(big(270, yy + 6, t_, INK, 3, 36))
o.append(caption(y + 305, "요청 머리에 붙어 온 세션 이름마다 대화를 따로 모아요.", 4, size=36))
d.save("session", o, "agent.py에서 손님을 나누는 줄이에요. 요청의 머리에 세션 이름이 붙어 와요. X Amzn으로 시작하는 긴 이름인데, AgentCore Runtime이 정한 이름이에요. FastAPI는 이 머리를 함수의 인자로 받아 줘요. setdefault는 사전에 그 이름이 있으면 꺼내고, 없으면 새 대화를 만들어요. 대괄호 속 점 세 개는 시스템 프롬프트가 들어가는 자리인데 길어서 줄였어요. 그래서 kim의 대화와 lee의 대화가 따로 쌓여요. 빨간 글씨도 봐요. 이 사전은 서버의 메모리에 있어요. 6강을 떠올리면 벌써 걱정되는 점이 있죠. 4파트에서 확인해요.")

o = d.page("loop", "2. 에이전트 읽기", "도구를 부르는 횟수에 끝을 정해 둬요")
body = "\n".join(l[4:] for l in AL[i1:])
for long_ in ("model=MODEL, messages=messages, tools=[TOOL], temperature=0", '{"role": "tool", "tool_call_id": call.id, "content": NOTICE.get(item, "공고에 없어요")}', '"response": "답을 끝내지 못했어요", "status": "error", "used": used', "json.loads(call.function.arguments)"):
    assert long_ in body
    body = body.replace(long_, "…")   # cut for width, said in the notes
c = Code(96, 200, 1728, body, title="agent.py · invoke 안쪽", lang="py", fs=30, sid="loop", lh=1.6)
o.append(c.html())
o.append(c.mark(1, 0, "range(4)", ERR, alpha=0.39))
o.append(c.tag(1, 0, "네 번까지만", ERR, size=32))
q_ = c.find("if not reply.tool_calls")
o.append(c.lsp(2, q_, 2))
o.append(c.tag(2, q_, "도구를 안 부르면 답이 나온 거예요", OK, size=32))
u_ = c.find("used.append(item)")
o.append(c.lsp(3, u_, 2))
o.append(c.tag(3, u_, "무엇을 찾아봤는지 적어요", AGENT, size=32))
o.append(lspot_off(4))
o.append(caption(200 + c.h + 40, "used는 답을 믿을지 정할 때 봐요. 비어 있으면 공고를 안 보고 답한 거예요.", 4, size=36))
d.save("loop", o, "도구 호출과 MCP에서 만든 루프와 같은 모양이에요. 모델을 부르고, 도구를 부르겠다고 하면 도구를 돌려 결과를 넣고, 다시 모델을 불러요. 긴 줄은 점 세 개로 줄여 적었어요. 다른 점 두 가지만 봐요. range 4는 끝이에요. 모델이 도구를 계속 부르기만 하면 요금이 끝없이 나가니 네 번이면 멈추고 답을 끝내지 못했다고 해요. 클라우드에 올리면 이 숫자가 곧 돈이에요. used는 어떤 항목을 찾아봤는지 모은 목록이에요. 답과 함께 돌려줘요. 곧 볼 실제 답에서 이 목록이 큰 힌트가 돼요.")

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("image", "3. 묶어서 켜기", "Dockerfile은 5강과 같고 포트만 8080이에요")
c = Code(96, 200, 1728, src(HERE, "project", "Dockerfile"), title="Dockerfile", lang="txt", fs=35, sid="image")
o.append(c.html())
o.append(c.mark(1, None, '"--port", "8080"', AGENT, alpha=0.39))
CM = [("cmd", "docker build -t recruit-agent ."), ("cmd", "docker run -d --name agent -p 8080:8080 --env-file local.env recruit-agent"), ("cmd", "curl http://localhost:8080/ping"), ("out", read_out(HERE, "201-01").strip())]
t = term(CM, y=200 + c.h + 36, max_h=310, hi=35, sid="image")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(3, None, "--env-file local.env", ME, alpha=0.39))
o.append(t.mark(4, None, "Healthy", OK, alpha=0.39))
d.save("image", o, "Dockerfile은 5강에서 만든 것과 같아요. 목록을 먼저 복사하고, 설치하고, 코드를 복사해요. 달라진 것은 마지막 줄의 포트예요. 약속이 8080이라서 8080에서 들어요. 아래 명령도 익숙하죠. 이미지를 만들고, 켜고, ping을 불러요. env-file은 9강에서 쓴 것과 같은 세 줄이에요. 모델의 주소, 키, 이름을 밖에서 줘요. 켜지는 데 5초쯤 걸려서, 바로 부르면 Connection reset by peer가 나와요. 잠깐 뒤에 다시 쳐요. Healthy가 돌아왔으니 살아 있어요. 다만 이건 서버가 켜졌다는 뜻이지 모델까지 닿는다는 뜻은 아니에요. 다음 장에서 그 차이를 봐요.", part=("p3", "묶어서 켜기"))

o = d.page("host", "3. 묶어서 켜기", "컨테이너 안의 localhost는 컨테이너 자신이에요")
o.append(f'<div style="position:absolute;left:96px;top:215px;width:1728px;height:400px;box-sizing:border-box;border-radius:20px;border:4px dashed {ME}"></div>')
o.append(big(126, 228, "내 컴퓨터", ME, None, 34))
o.append(nbox(180, 310, 560, 240, "agent 컨테이너", AGENT, None, fs=42, mono=False))
o.append(nbox(1240, 310, 520, 240, "Ollama", ME, "11434번", fs=48))
o.append(arrow(760, 380, 1220, 380, OK, 2, 7, 22, wipe=True))
o.append(label(990, 340, "host.docker.internal", OK, 2, 30))
o.append(f'<svg{fade(1)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{ERR}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M760,470 C 900,470 900,540 760,540"/><path d="M782,526 L760,540 L782,554"/></g></svg>')
o.append(big(900, 482, "localhost", ERR, 1, 34, mono=True))
t = term([("out", src(HERE, "project", "local.env").split("\n")[0])], y=655, max_h=170, hi=45, title="local.env", sid="host")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(3, 0, "host.docker.internal", OK, alpha=0.39))
o.append(caption(655 + t.h + 30, "9강의 local.env와 다른 곳은 이 한 줄이에요.", 4, size=36))
d.save("host", o, "9강의 local.env에는 주소가 localhost였어요. 그대로 쓰면 안 돼요. localhost는 나 자신이라는 뜻이라, 컨테이너 안에서는 컨테이너 자신을 가리켜요. 빨간 화살표처럼 자기에게 돌아와요. 거기에는 Ollama가 없어요. host.docker.internal은 컨테이너가 자기를 켠 컴퓨터를 부르는 이름이에요. Docker Desktop에서는 이 이름이 저절로 돼요. 클라우드에 올리면 이 자리에 9강의 Bedrock이나 Gemini platform 주소가 들어가요.")

o = d.page("conn", "3. 묶어서 켜기", "주소가 틀려도 ping은 멀쩡해요")
E4 = read_out(HERE, "201-04").split("\n")
rows = [("cmd", "curl http://localhost:8080/ping"), ("ok", read_out(HERE, "201-01").strip()), ("cmd", "curl -X POST http://localhost:8080/invocations … -d '{\"prompt\": \"회비 얼마예요?\"}'"), ("err", E4[0]), ("cmd", "docker logs agent"), ("err", E4[1])]
t = term(rows, max_h=600, hi=35, keep=["'{\"prompt\": \"회비 얼마예요?\"}'"], title="MODEL_URL을 http://localhost:11434/v1로 켰을 때", sid="conn")
o.append(t.html())
o.append(t.mark(1, None, "Healthy", OK, alpha=0.39))
o.append(t.box(2, None, "Internal Server Error", ERR))
o.append(t.box(3, None, "Connection error.", ERR))
o.append(caption(200 + t.h + 45, "답에는 까닭이 없어요. 까닭은 docker logs의 맨 끝에 있어요.", 4, size=40))
o.append(caption(200 + t.h + 135, "올린 뒤에는 ping만 보지 말고 질문을 한 번 해 봐요.", 5, color=ERR, size=38))
d.save("conn", o, "일부러 주소를 localhost로 두고 켜 봤어요. ping은 Healthy예요. 서버는 켜져 있으니까요. 그런데 질문을 보내면 Internal Server Error예요. 5강과 6강에서 본 것처럼 답에는 까닭이 안 나와요. docker logs를 보면 맨 끝에 Connection error, 모델에 연결하지 못했다고 적혀 있어요. 화면에는 그 한 줄만 옮겼어요. 여기서 배울 것은 두 가지예요. 오류의 까닭은 기록에서 찾고, 배포한 뒤에는 ping만 보고 끝내지 않아요. 질문을 하나 보내서 답이 오는지까지 봐요. curl 명령의 가운데는 자리가 모자라 점 세 개로 줄였어요.")

# part 4 --------------------------------------------------------------------------------------------------------------
o = d.page("two", "4. 두 손님과 기억", "같은 말을 해도 손님마다 다른 대화예요")
for k, (n, c_) in enumerate((("세션 kim", KIM), ("세션 lee", LEE))):
    o.append(big(96 + k * 884, 200, n, c_, None, 36))
o.append(ask(96, 262, 844, "kim", "회비 얼마예요?", KIM, None, 34))
o.append(ans(96, 350, 844, kim1, None, 34))
o.append(ask(96, 520, 844, "kim", "그럼 1년이면 얼마예요?", KIM, 1, 34))
o.append(ans(96, 608, 844, kim2, 1, 34, good=("6만 원",)))
o.append(ask(980, 520, 844, "lee", "그럼 1년이면 얼마예요?", LEE, 2, 34))
o.append(ans(980, 608, 844, lee1, 2, 34, bad=("12만 원",)))
o.append(big(980, 380, "앞의 대화가 없어요", SUB, 2, 36))
o.append(caption(852, "lee에게는 kim의 대화가 보이지 않아요. 세션이 잘 나뉘었어요.", 3, size=38))
d.save("two", o, "kim이 두 번 묻고, lee가 앞의 이야기 없이 두 번째와 똑같은 말을 해요. kim의 두 번째 답을 봐요. 회비 이야기인 줄 알고 6만 원이라고 했어요. used가 비어 있으니 공고를 다시 찾지도 않았어요. 앞의 대화에서 이어받은 거예요. lee는 달라요. 앞의 대화가 없으니 그럼이 무엇인지 몰라서 used에 회비가 있는 것처럼 새로 찾아봤어요. kim의 대화가 lee에게 새지 않았다는 뜻이에요. 그런데 금액이 이상하죠? 빨간 글자는 다음 장에서 봐요." + RUNN, part=("p4", "두 손님과 기억"))

o = d.page("wrong", "4. 두 손님과 기억", "세션을 나눴다고 답이 맞는 것은 아니에요")
o.append(ans(96, 215, 1728, lee1, None, 44, bad=("4학기", "12만 원"), good=("한 학기 회비는 3만 원",)))
rows = [["한 학기 회비는 3만 원", "공고에 있어요", OK], ["1년은 4학기", "공고에 없어요. 모델이 지어냈어요", ERR], ["12만 원", "틀린 셈이에요. 두 학기면 6만 원이에요", ERR]]
for k, (a_, b_, c_) in enumerate(rows):
    y = 500 + k * 95
    o.append(big(96, y, a_, INK, k + 1, 40))
    o.append(big(760, y, b_, c_, k + 1, 40))
o.append(caption(820, "used에 회비가 있어도 답의 나머지까지 공고에서 온 것은 아니에요.", 4, size=38))
d.save("wrong", o, "lee의 답을 크게 봐요. 한 학기 회비가 3만 원이라는 것은 공고에서 찾은 사실이에요. 그런데 1년을 4학기로 셈했어요. 공고 어디에도 없는 말이에요. 그래서 12만 원이 됐어요. 같은 모델이 kim에게는 두 학기로 셈해 6만 원이라고 했으니, 손님에 따라 답이 갈린 거예요. 도구를 불렀다는 것은 재료를 가져왔다는 뜻이지 요리가 맞다는 뜻은 아니에요. 이런 답을 줄이려면 1년 회비를 공고에 넣거나, 셈은 모델 대신 코드가 하게 해요. 답이 자료에서 나왔는지 확인하는 법은 RAG 5강에서 배웠어요." + RUNN)

o = d.page("forget", "4. 두 손님과 기억", "서버를 다시 켜면 잊고, 잊었다는 말도 안 해요")
t = term([("cmd", "docker restart agent")], max_h=170, hi=45, sid="forget")
o.append(t.html())
y = 200 + t.h + 34
o.append(ask(96, y, 1000, "kim", "제가 방금 뭘 물어봤죠?", KIM, 1, 40))
o.append(ans(96, y + 110, 1728, forgot, 2, 40, bad=("모집 기간, 회비, 또는 모임 관련 내용",)))
o.append(caption(y + 390, "kim은 회비를 물었어요. 모델은 \"기억나지 않는다\" 대신 그럴듯한 말을 지어냈어요.", 3, size=38))
o.append(caption(y + 480, "대화는 sessions 사전에 있었고, 서버와 함께 사라졌어요.", 4, color=ERR, size=36))
d.save("forget", o, "컨테이너를 다시 켰어요. 새 버전을 배포한 것과 같아요. kim이 같은 세션 이름으로 방금 뭘 물어봤는지 물어요. kim이 물은 것은 회비였어요. 그런데 답은 모집 기간, 회비, 또는 모임 관련 내용이에요. 잊은 거예요. sessions 사전은 메모리에 있었으니 서버와 함께 사라졌어요. 6강의 방문 횟수가 1로 돌아간 것과 같은 일이에요. 더 나쁜 것은 모른다고 하지 않은 거예요. 시스템 프롬프트에 적힌 것과 도구 설명을 보고 그럴듯하게 지어냈어요. 손님은 기억하는 줄 알아요. 그러니 화면만 보고는 고장을 못 알아채요." + RUNN)

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("many", "5. 어디에 둘까요", "서버가 여러 대면 대화가 갈라져요")
o.append(big(96, 210, "대화를 메모리에 두면", ERR, None, 38))
o.append(big(980, 210, "대화를 밖에 두면", OK, 2, 38))
for side, (x, c_) in enumerate(((96, ERR), (980, OK))):
    od = side + 1
    o.append(nbox(x, 430, 190, 110, "kim", KIM, order=od, fs=40))
    for k in range(3):
        y = 290 + k * 140
        o.append(nbox(x + 380, y, 210, 110, f"서버 {k + 1}", AGENT, order=od, fs=34, mono=False))
        o.append(arrow(x + 200, 485, x + 368, y + 55, c_, od, 4, 14))
        if side == 0:
            o.append(big(x + 610, y + 30, ("회비 얼마예요?", "그럼 1년이면?", "?")[k], SUB, od, 30))
        else:
            o.append(arrow(x + 600, y + 55, x + 660, 485 + (k - 1) * 50, OK, od, 4, 14))
o.append(nbox(980 + 670, 400, 174, 170, "DB", DATA, "대화", order=2, fs=40))
o.append(caption(760, "같은 손님이 매번 다른 서버를 만나면, 어느 서버도 대화를 다 알지 못해요.", 3, size=38))
d.save("many", o, "다시 켜는 것만 문제가 아니에요. 6강에서 손님이 몰리면 서버가 세 대로 늘었죠. 왼쪽을 봐요. kim의 첫 질문은 서버 1이, 두 번째는 서버 2가 받아요. 서버 2는 회비 이야기를 몰라요. 그러면 lee처럼 앞의 대화 없이 답해요. 오른쪽처럼 대화를 데이터베이스에 두면 어느 서버가 받아도 같은 대화를 꺼내 이어 가요. 6강의 답과 똑같아요. 남아야 하는 값은 서버 밖에 둬요. 이 장은 구조를 보여 주는 그림이고, 세 대로 늘리는 것은 6강 실습에서 이미 해 봤어요.", part=("p5", "어디에 둘까요"))

o = d.page("memory", "5. 어디에 둘까요", "기억을 두는 곳은 세 가지예요")
M3 = [("1", "대화를 데이터베이스에 저장해요", "LangGraph의 체크포인터가 하던 일이에요. 지금 쓰는 컨테이너 그대로예요.", DATA), ("2", "에이전트 전용 자리에 맡겨요", "AgentCore는 기본으로 15분 동안 말이 없으면 비워요. Agent runtime은 저장해 둬요.", AGENT),
      ("3", "며칠 뒤에도 필요한 것만 기억 서비스에 넣어요", "모두 넣으면 틀린 기억과 개인 정보도 함께 쌓여요.", OR)]
for k, (n, h, s_, c_) in enumerate(M3):
    y = 225 + k * 205
    o.append(badge(96, y + 6, n, c_, k + 1, 84))
    o.append(p(f"position:absolute;left:220px;top:{y - 6}px;font-size:44px;font-weight:900;color:{c_}", h, rise(k + 1) + DIM("mm")))
    o.append(p(f"position:absolute;left:220px;top:{y + 68}px;font-size:34px;color:{INK}", s_, rise(k + 1) + DIM("mm")))
o.append(caption(870, "1번과 2번은 이번 대화를 위한 기억, 3번은 다음 주를 위한 기억이에요.", 4, size=38))
d.save("memory", o, "방법은 세 가지예요. 첫째는 대화를 데이터베이스에 저장하는 거예요. LangChain과 LangGraph에서 배운 체크포인터가 바로 이 일을 해요. 이미 데이터베이스가 있다면 가장 단순해요. 둘째는 전용 자리에 맡기는 거예요. AgentCore는 같은 세션 이름이면 같은 자리로 보내 줘서 메모리에 있던 대화가 이어져요. 다만 따로 정하지 않으면 15분 동안 말이 없을 때 세션이 끝나고 메모리도 비워져요. Agent runtime은 세션을 저장해 두고 이어 줘요. 오래 남길 대화는 따로 저장해요. 셋째는 기억 서비스예요. 이 손님은 채식을 한다처럼 며칠 뒤에도 쓸모 있는 것만 골라 넣어요. 아까 본 4학기처럼 틀린 말까지 넣으면 다음 대화도 틀려져요.")

o = d.page("pick", "5. 어디에 둘까요", "대화가 길고 위험할수록 전용 자리가 필요해요")
PK = [["질문 하나에 답 하나로 끝나요", "6강의 컨테이너"], ["대화가 짧고 데이터베이스가 이미 있어요", "컨테이너와 데이터베이스"], ["대화가 길고 손님마다 파일과 도구를 따로 써요", "AgentCore Runtime, Agent runtime"], ["손님이 준 코드를 에이전트가 실행해요", "세션마다 나뉜 실행 환경이 꼭 필요해요"]]
o.append(table(96, 215, 1728, [("상황", 900), ("고를 것", 828)], PK, fs=37, rowh=130, attrs=STAGGER(1, 80), colors={(0, 1): ME, (1, 1): DATA, (2, 1): AGENT, (3, 1): ERR}))
o.append(caption(215 + table_h(PK, 130) + 46, "자리 값보다 토큰 값이 훨씬 클 때가 많아요. 한 대화의 토큰 수부터 재요.", 2, size=38))
d.save("pick", o, "위에서부터 읽다가 맞는 줄에서 멈춰요. 질문 하나에 답 하나면 6강의 컨테이너로 충분해요. 대화가 짧고 데이터베이스가 있으면 대화를 거기에 저장해요. 대화가 길고 손님마다 파일이나 도구를 따로 써야 하면 전용 자리를 볼 때예요. 마지막 줄은 조심해요. 손님이 준 코드를 돌리는 에이전트라면 한 손님의 코드가 다른 손님의 파일을 볼 수 없게 실행 환경이 나뉘어 있어야 해요. 고르기 전에 숫자도 재요. 에이전트는 모델을 여러 번 불러서 자리 값보다 토큰 값이 훨씬 클 때가 많아요. LLM 운영 1강에서 한 것처럼 한 대화에 토큰을 얼마나 쓰는지부터 봐요.")

o = d.page("before", "5. 어디에 둘까요", "올리기 전에 세 가지를 봐요")
B3 = [("이미지의 CPU 종류", "AgentCore Runtime은 기본이 ARM이에요. 5강의 --platform으로 맞춰요", OR), ("신분", "에이전트만의 역할이나 서비스 계정을 주고, 도구가 쓰는 권한만 붙여요", OK), ("끝", "도구를 부르는 횟수와 시간에 한도를 둬요. 다 쓰면 지우고 목록을 다시 봐요", ERR)]
for k, (h, s_, c_) in enumerate(B3):
    y = 235 + k * 195
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:96px;top:{y}px;width:12px;height:140px;border-radius:6px;background:{c_}"></div>')
    o.append(big(145, y + 2, h, c_, k + 1, 46))
    o.append(big(145, y + 78, s_, INK, k + 1, 36))
o.append(caption(850, "Cloud Run에 올릴 때는 5강처럼 linux/amd64예요. 자리마다 물어봐요.", 4, size=36))
d.save("before", o, "올리기 전에 세 가지를 봐요. 첫째는 이미지의 CPU 종류예요. 5강에서 클라우드에 올릴 이미지는 amd64로 만들라고 했죠. AgentCore Runtime은 기본이 ARM이라 반대예요. 맥에서 그냥 만든 이미지가 여기서는 맞을 수 있어요. 외우지 말고 올릴 곳의 문서에서 확인해요. 둘째는 신분이에요. 사람의 관리자 키를 주지 않고 에이전트만의 신분을 만들어요. 8강 그대로예요. 셋째는 끝이에요. 도구를 네 번까지만 부르게 한 것처럼 횟수와 시간에 한도를 둬요. 실습이 끝나면 지우고, 지워졌는지 목록을 다시 조회해요. 하나 더 있어요. AgentCore의 세션 이름은 33글자 이상이어야 해요. kim처럼 짧은 이름은 거절해요.")

o = d.page("runtimescr", "5. 어디에 둘까요", "두 콘솔 모두 에이전트를 올리는 칸이 따로 있어요")
s = Pic(HERE, "aws-agentcore", 96, 180, 840, "AWS · Bedrock AgentCore", AWS)
g = Pic(HERE, "gcp-agent", 984, 180, 840, "GCP · Agent runtime의 배포 화면", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 4, 160, 561, 298, AWS))
o.append(g.box(2, 256, 4, 390, 40, GCP))
o.append(points(96, 720, 800, [("Create a runtime agent", "오늘 만든 것처럼 내가 짠 에이전트를 올리는 곳이에요.", AWS)], 1, 44, 36))
o.append(points(984, 720, 800, [("에이전트 배포", "지원하는 프레임워크로 만든 에이전트를 올려요. 목록을 먼저 확인해요.", GCP)], 2, 44, 36))
d.save("runtimescr", o, "올리는 화면이 어디 있는지만 봐요. AWS는 Bedrock AgentCore의 첫 화면이에요. 위의 harness agent는 AWS가 준비한 틀로 만드는 것이고, 아래 runtime agent가 오늘처럼 내가 짠 코드를 올리는 곳이에요. GCP는 Gemini platform의 배포 화면이에요. 위쪽의 에이전트 배포를 눌러 올려요. 지원하는 프레임워크 목록을 먼저 확인하라고 적혀 있어요. 아직 아무것도 올리지 않은 화면이라 요금이 없어요. 올리면 쓴 만큼 나가니 실습 뒤에는 지우고 목록이 비었는지 봐요." + SEEN)

o = d.page("livescr", "5. 어디에 둘까요", "진짜로 올려 보니 대화가 세션마다 나뉘어요")
s = Pic(HERE, "aws-memory", 96, 180, 1728, "AWS · AgentCore Runtime에 올린 에이전트에게 물었어요", AWS)
g = Pic(HERE, "aws-lifetime", 96, 565, 680, "AWS · 올린 에이전트의 설정", AWS)
o += [s.html(), g.html(2)]
o.append(s.box(1, 22, 101, 940, 131, OK))
o.append(s.box(2, 22, 155, 1176, 186, ERR))
o.append(g.box(3, 38, 28, 215, 138, AWS))
o.append(points(850, 640, 974, [("park은 choi의 말을 몰라요", "모른다고 하지 않고, 묻지 않은 모집 기간을 답했어요.", ERR), ("15분 쉬면 세션이 끝나요", "바꾸지 않으면 길어도 8시간이에요. 오래 남길 대화는 밖에 둬요.", AWS)], 2, 42, 34, 40))
d.save("livescr", o, "오늘 만든 에이전트와 같은 규칙의 작은 에이전트를 AgentCore Runtime에 진짜로 올려 봤어요. choi가 회비를 묻고, 방금 뭘 물었는지 다시 물었어요. 회비를 물었다고 맞게 답해요. park은 처음 온 손님인데 같은 말을 물었어요. 답은 모집 기간이에요. choi의 대화가 새지 않은 것은 잘된 일이에요. 하지만 물어본 적 없다고 말하지 않고 묻지 않은 것을 답했어요. 날짜는 공고에 있는 맞는 내용이지만 질문의 답이 아니에요. 모른다고 말하지 않는 버릇은 4파트에서 본 것과 같아요. 자리를 바꿔도 모델의 버릇은 안 바뀌어요. 한국어로 물었는데 영어로 답한 줄도 있어요. 답할 언어는 시스템 프롬프트에 적어 줘요. 아래는 설정이에요. 15분 동안 말이 없으면 세션이 끝나고, 길어도 8시간이에요. 그 뒤에는 앞의 대화를 잊어요." + SEEN2)

# part 6 --------------------------------------------------------------------------------------------------------------
o = d.page("script", "6. 같은 일을 에이전트에게", "답이 정해진 확인은 에이전트에게 맡기지 않아요")
for k, (h, c_, its, tail) in enumerate((("답이 정해진 일", OK, ("ping이 Healthy인가요?", "질문에 답이 오나요?", "포트가 8080인가요?"), "명령 두 줄짜리 스크립트"), ("답이 정해지지 않은 일", AGENT, ("공고에 없는 질문 열 개를 만들어요", "답 가운데 어색한 말을 찾아요", "손님이 헷갈릴 말을 골라요"), "에이전트에게"))):
    x = 96 + k * 884
    o.append(big(x, 215, h, c_, k + 1, 46))
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:300px;width:844px;height:6px;border-radius:3px;background:{c_}"></div>')
    for j, t_ in enumerate(its):
        o.append(p(f"position:absolute;left:{x}px;top:{340 + j * 95}px;font-size:40px;line-height:1.4;color:{INK}", t_, rise(k + 1) + DELAY(j * 80)))
    o.append(big(x, 660, tail, c_, k + 1, 42))
o.append(caption(800, "스크립트는 늘 같은 답을 주고, 요금이 없고, 몇 초면 끝나요.", 3, size=40))
d.save("script", o, "이제 이 강의의 일을 에이전트에게 맡겨 볼까요? 이미지가 약속을 지키는지 점검하는 일을 맡길 수도 있어요. 그런데 ping을 부르고 질문을 한 번 해 보면 끝나는 일이에요. 답이 정해져 있는 확인은 스크립트가 나아요. 늘 같은 답을 주고 요금도 없으니까요. 에이전트에게는 답이 정해지지 않은 일을 맡겨요. 예를 들어 모집 공고에 없는 질문 열 개를 만들어 달라고 해요. 사람이 혼자 생각하면 비슷한 질문만 떠오르거든요. 그 질문을 우리 에이전트에게 던져서 지어내는지 봐요. 다음 장에서 세 개를 던져 봐요.", part=("p6", "같은 일을 에이전트에게"))

o = d.page("unknown", "6. 같은 일을 에이전트에게", "공고에 없는 것을 물었더니 하나는 지어냈어요")
Q3 = [("차를 가져가도 되나요?", park, "모른다고 했어요", OK, (), ("명시되어 있지 않습니다",)), ("신입생만 들어갈 수 있어요?", new, "모른다고 했어요", OK, (), ("제공되지 않았습니다",)), ("중간에 그만두면 회비 돌려줘요?", refund, "공고에 없는 규칙이에요", ERR, ("회비가 돌려지지 않습니다",), ())]
y = 200
for k, (q_, a_, v_, c_, bad, good) in enumerate(Q3):
    o.append(ask(96, y + 14, 520, "", q_, KIM, k + 1, 32))
    o.append(ans(640, y, 860, a_, k + 1, 28, bad=bad, good=good, color=c_))
    o.append(big(1524, y + 34, v_, c_, k + 1, 28, w=300))
    y += 232 if k < 2 else 0
o.append(caption(890, "세 답의 말투가 똑같아요. 읽어서는 어느 것이 지어낸 말인지 몰라요.", 4, size=38))
d.save("unknown", o, "공고에는 모집 기간, 회비, 모임 세 가지만 있어요. 없는 것 세 가지를 물었어요. 차를 가져가도 되느냐는 질문에는 공고에 없다고 했어요. 신입생만 되느냐는 질문에도 정보가 없다고 했어요. 그런데 환불을 물었더니 돌려주지 않는다고 잘라 말했어요. 공고에 없는 규칙을 만들어 낸 거예요. 회비 항목을 찾아봤으니 used에는 회비가 있어요. 그래서 used만 봐서는 걸러지지 않아요. 손님은 이 말을 동아리의 규칙으로 믿어요. 이런 질문이 나오면 환불 규칙을 공고에 넣거나, 공고에 없으면 운영진에게 넘기게 고쳐요. 질문 하나하나는 서로 다른 세션으로 보냈어요." + RUNN)

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["Internal Server Error", "컨테이너가 모델에 닿지 못했어요", "docker logs 끝과 MODEL_URL을 봐요"], ["앞에서 한 말을 몰라요", "세션 이름이 다르거나 서버가 다시 켜졌어요", "같은 이름을 보내고 대화를 밖에 저장해요"],
           ["공고에 없는 말을 해요", "모델이 빈 곳을 지어냈어요", "used와 공고를 함께 보고, 없으면 넘겨요"], ["exec format error", "이미지의 CPU 종류가 달라요", "올릴 곳에 맞춰 --platform으로 만들어요"],
           ["port is already allocated", "8080번을 다른 것이 써요", "docker ps로 찾아 끄거나 번호를 바꿔요"]],
          "첫 줄은 오늘 직접 본 거예요. 답에는 까닭이 없으니 기록을 봐요. 둘째 줄은 세션 이름부터 확인해요. 이름이 한 글자만 달라도 다른 손님이에요. 셋째 줄은 오류가 안 나서 더 위험해요. 공고에 없는 질문을 미리 던져 봐야 알아요. 넷째 줄은 5강과 6강에서 본 메시지이고, 마지막 줄은 지난 실습을 안 끄고 왔을 때 나와요.",
          cols=(("메시지·증상", 520), ("원인", 590), ("해결", 618)), fs=30, rowh=124)
d.recap([("에이전트를 묶을 때", "주소 두 개", "GET /ping · POST /invocations · 8080", AWS), ("컨테이너에서 내 컴퓨터로", "host.docker.internal", "MODEL_URL=http://host.docker.internal:11434/v1", ME), ("손님을 나눌 때", "세션 이름", "sessions.setdefault(세션 이름, …)", LEE),
         ("다시 켜도 이어질 때", "대화는 밖에", "데이터베이스에 저장해요", DATA), ("답을 믿을지 볼 때", "used와 공고", '"used": ["회비"]', AGENT), ("올린 뒤", "질문 한 번", "ping만 보고 끝내지 않아요", ERR)],
        "다음 강의에서는 자리를 바꿔요. 에이전트에게 클라우드를 맡기고, 어디까지 하게 할지 정해요.",
        "오늘 한 일을 언제 쓰는지로 모았어요. 묶을 때는 주소 두 개와 8080번이에요. 컨테이너 안에서는 localhost 대신 host.docker.internal을 써요. 손님은 세션 이름으로 나누고, 대화는 서버 밖에 둬요. 답을 볼 때는 used와 공고를 함께 보고, 올린 뒤에는 질문을 꼭 한 번 해 봐요. 다음 강의에서는 반대로 에이전트가 우리 클라우드에서 안 쓰는 것을 찾아요.")
d.cheatsheet("에이전트 올리기 한 장", ("명령과 약속", AGENT, [("GET /ping", "살아 있는지 봐요"), ("POST /invocations", "질문을 보내요. 본문은 prompt"), ("Session-Id 머리", "손님을 나누는 이름이에요"), ("docker logs agent", "오류의 까닭을 찾아요"), ("docker restart agent", "다시 켜서 기억이 남는지 봐요"), ("docker rm -f agent", "다 쓰면 지워요")]),
             ("낱말", GCP, [("AgentCore Runtime", "AWS의 에이전트 전용 자리"), ("Agent runtime", "GCP의 것. 옛 Agent Engine"), ("세션", "한 손님의 이어지는 대화"), ("AgentCore Memory", "AWS의 기억 서비스"), ("Memory Bank", "GCP의 기억 서비스"), ("used", "이번 답에서 찾아본 항목")]),
             "왼쪽은 약속과 명령이에요. 머리의 정확한 이름은 X Amzn Bedrock AgentCore Runtime Session Id로 길어서 줄여 적었어요. README의 명령에서 복사해요. 오른쪽은 낱말이에요. 세션은 이번 대화의 기억이고, 기억 서비스는 다음에 또 쓸 기억이라는 차이만 구분하면 돼요.", kw=(350, 330))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "pair"), ("Code", AGENT, "에이전트 읽기", "contract", "loop"), ("Tool", ME, "묶어서 켜기", "image", "conn"), ("Chat", LEE, "두 손님과 기억", "two", "forget"),
         ("Database", DATA, "어디에 둘까요", "many", "livescr"), ("Search", AGENT, "같은 일을 에이전트에게", "script", "unknown")]
d.finish(["cover", "toc", "hook", "four", "pair", "contract", "session", "loop", "image", "host", "conn", "two", "wrong", "forget", "many", "memory", "pick", "before", "runtimescr", "livescr", "script", "unknown", "trouble", "recap", "cheatsheet"], PARTS,
         "1파트에서 에이전트가 웹 API와 다른 점을 봐요. 2파트에서 작은 에이전트의 코드를 읽고, 3파트에서 이미지로 묶어 켜요. 4파트가 오늘의 가운데예요. 두 손님이 같은 말을 하고, 서버를 다시 켜면 무슨 일이 생기는지 봐요. 5파트에서 대화를 어디에 둘지 고르고, 6파트에서 공고에 없는 것을 물어 지어내는지 확인해요.")
