"""이 챕터의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

진짜 모델은 부르지 않아요. 숨은 칸이 ollama 패키지와 같은 이름의 흉내 모듈을 만들고, tools/out에 적힌 실제 응답을 돌려줘요.
서버가 꺼진 경우와 모델 이름이 틀린 경우의 오류 이름과 문장도 기록 그대로예요.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P3, P4, P5, P6, P7 = "3 · messages", "4 · 응답 꺼내기", "5 · options", "6 · 함수와 오류", "7 · 실제 상황"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


# 139-08(통째로 찍은 응답)의 답, 토큰 수, 시간
WHOLE = (HERE / "out" / "139-08.txt").read_text(encoding="utf-8")
LATTE = WHOLE.split("content='")[1].split("', thinking")[0]
SHORT = (HERE / "out" / "139-09.txt").read_text(encoding="utf-8").split("\n")[0]
FAKE = f'''
import sys
import types


class ResponseError(Exception):
    def __init__(self, error, status_code=-1):
        super().__init__(error)
        self.error, self.status_code = error, status_code

    def __str__(self):
        return f"{{self.error}} (status code: {{self.status_code}})"


class Message:
    def __init__(self, role, content):
        self.role, self.content = role, content


class ChatResponse:
    def __init__(self, content, n_in, n_out, ns, why):
        self.message = Message("assistant", content)
        self.prompt_eval_count, self.eval_count = n_in, n_out
        self.total_duration, self.done_reason = ns, why


ollama = types.ModuleType("ollama")
ollama.ResponseError, ollama.on = ResponseError, True


def chat(model, messages, options=None):
    if not ollama.on:
        raise ConnectionError("Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible. https://ollama.com/download")
    if model != "qwen3:4b-instruct-2507-q4_K_M":
        raise ResponseError(f"model '{{model}}' not found", 404)
    for m in messages:
        if set(m) != {{"role", "content"}} or m["role"] not in ("system", "user", "assistant"):
            raise ValueError("이 연습 칸에서는 role과 content를 담은 딕셔너리만 받아요")
    limit = (options or {{}}).get("num_predict", 53)
    if limit == 10:
        return ChatResponse({SHORT!r}, 20, 10, None, "length")
    if limit < 53:
        raise ValueError("이 연습 칸에는 10토큰에서 끊긴 답과 끝까지 쓴 답(53토큰)만 기록돼 있어요")
    return ChatResponse({LATTE!r}, 20, 53, 23362810980, "stop")


ollama.chat = chat
sys.modules["ollama"] = ollama
'''
MODEL = 'MODEL = "qwen3:4b-instruct-2507-q4_K_M"\n'


def fake(chain):
    cell(f"{chain}0", chain, 10, P4, "기록한 응답을 돌려주는 흉내 ollama", FAKE, hidden=True)


# ---- messages
fake("a")
MSG = f'''
import ollama

{MODEL}
response = ollama.chat(
    model=MODEL,
    messages=["라떼를 한 문장으로 소개해 주세요."],
)
print(response.message.content)
'''
cell("a1", "a", 8, P3, "질문을 role과 content에 담기", MSG,
     fix=MSG.replace('["라떼를 한 문장으로 소개해 주세요."]', '[{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}]'),
     wrong=[MSG.replace('["라떼를 한 문장으로 소개해 주세요."]', '{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}'),
            MSG.replace('["라떼를 한 문장으로 소개해 주세요."]', '[{"role": "me", "content": "라떼를 한 문장으로 소개해 주세요."}]')],
     hint="고쳐 보는 칸이에요. 리스트 안에 누가 한 말인지와 내용을 담은 딕셔너리를 넣어요. 답 문장이 나오면 돼요. 답은 수업 때 받은 응답을 그대로 돌려줘요.")

# ---- 응답 꺼내기
fake("b")
ASK1 = 'response = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}])\n'
PEEK = f'''
import ollama

{MODEL}
{ASK1}
print("읽은 토큰", response.eval_count)
print("쓴 토큰", response.prompt_eval_count)
print("걸린 시간", response.total_duration, "초")
'''
PEEK_FIX = PEEK.replace('"읽은 토큰", response.eval_count', '"읽은 토큰", response.prompt_eval_count').replace(
    '"쓴 토큰", response.prompt_eval_count', '"쓴 토큰", response.eval_count').replace("response.total_duration,", "round(response.total_duration / 1_000_000_000, 1),")
cell("b1", "b", 11, P4, "토큰 수와 초를 제자리에 찍기", PEEK, fix=PEEK_FIX,
     wrong=[PEEK_FIX.replace("1_000_000_000", "1_000_000"), PEEK.replace("response.total_duration,", "round(response.total_duration / 1_000_000_000, 1),")],
     hint="고쳐 보는 칸이에요. 두 토큰 수가 뒤바뀌었고 시간은 나노초예요. 읽은 토큰 20, 쓴 토큰 53, 걸린 시간 23.4 초가 나오면 돼요.")
ATTR = f'''
import ollama

{MODEL}
{ASK1}
print(response.content)
'''
cell("b2", "b", 12, P4, "답 글자 꺼내기", ATTR, fix=ATTR.replace("response.content", "response.message.content"),
     wrong=[ATTR.replace("response.content", "response.message"), ATTR.replace("response.content", "message.content")],
     hint="고쳐 보는 칸이에요. AttributeError가 나요. 답 글자는 한 단계 더 안쪽에 있어요.")

# ---- options
fake("c")
CUT = f'''
import ollama

{MODEL}
response = ollama.chat(
    model=MODEL,
    messages=[{{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}}],
    options={{"temperature": 0, "num_predict": 10}},
)
if response.done_reason == "stop":
    print("답이 잘렸어요. num_predict를 늘려요")
print(response.message.content)
'''
cell("c1", "c", 14, P5, "잘린 답을 알아채기", CUT, fix=CUT.replace('== "stop"', '== "length"'),
     wrong=[CUT.replace('"num_predict": 10', '"num_predict": 100'), CUT.replace("response.done_reason", "response.eval_count")],
     hint="고쳐 보는 칸이에요. done_reason에 어떤 값이 오면 잘린 답인지 조건을 고쳐요. 안내 문장과 끊긴 답이 함께 나오면 돼요.")

# ---- 함수와 오류
fake("d")
OFF = f'''
import ollama

ollama.on = False   # 연습용 스위치: 서버가 꺼진 것처럼 해요
{MODEL}

def ask(question):
    try:
        response = ollama.chat(model=MODEL, messages=[{{"role": "user", "content": question}}])
    except ollama.ResponseError as error:
        return f"모델이 요청을 받지 못했어요: {{error.error}}"
    return response.message.content


for menu in ["아메리카노", "바닐라 라떼"]:
    print(menu, "|", ask(f"{{menu}}를 한 줄로 소개해 주세요."))
'''
CATCH = '    except ConnectionError:\n        return "Ollama 서버가 꺼져 있어요."\n'
cell("d1", "d", 17, P6, "서버가 꺼져도 끝까지 돌게 하기", OFF, fix=OFF.replace("    except ollama.ResponseError", CATCH + "    except ollama.ResponseError"),
     wrong=[OFF.replace("    except ollama.ResponseError", CATCH.replace("ConnectionError", "ValueError") + "    except ollama.ResponseError"),
            OFF.replace("ollama.ResponseError as error", "Exception as error").replace("error.error", "error")],
     hint="고쳐 보는 칸이에요. 서버가 꺼졌을 때 나는 오류도 잡아 \"Ollama 서버가 꺼져 있어요.\"를 돌려줘요. 두 메뉴 모두 안내가 나오면 돼요.")
fake("e")
NAME = f'''
import ollama

MODEL = "qwen9:4b"

try:
    response = ollama.chat(model=MODEL, messages=[{{"role": "user", "content": "안녕"}}])
    print(response.message.content)
except ConnectionError:
    print("서버를 켜 주세요")
except ollama.ResponseError as error:
    print(response.error)
'''
cell("e1", "e", 16, P6, "틀린 모델 이름을 안내하기", NAME, fix=NAME.replace("response.error", "error.error"),
     wrong=[NAME.replace("response.error", "error"), NAME.replace("response.error", "ollama.error")],
     hint="고쳐 보는 칸이에요. chat()이 실패해서 response에는 아무것도 담기지 않았어요. model 'qwen9:4b' not found만 나오게 고쳐요.")

# ---- 실제 상황
BILL = '''
# 수업에서 메뉴 세 개를 물었을 때의 [읽은 토큰, 쓴 토큰]이에요.
used = {"아메리카노": [40, 22], "바닐라 라떼": [41, 17], "레몬 에이드": [40, 19]}

total = 0
for menu, (n_in, n_out) in used.items():
    total += n_out
print("모두", total, "토큰")
'''
cell("f1", "f", 20, P7, "읽은 토큰까지 더한 영수증", BILL, fix=BILL.replace("total += n_out", "total += n_in + n_out"),
     wrong=[BILL.replace("total += n_out", "total += n_in"), BILL.replace("total += n_out", "total = n_in + n_out")],
     hint="고쳐 보는 칸이에요. 클라우드 모델은 읽은 토큰에도 돈을 받아요. 모두 179 토큰이 나오면 돼요.")

build(HERE, "답, 토큰 수, 오류 문장은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 기록이에요. 흉내 ollama 모듈이 기록을 돌려주고, 출력은 tools/practice.py의 맞는 답을 실제 파이썬(CPython 3.14)으로 실행한 값이에요.", C)
