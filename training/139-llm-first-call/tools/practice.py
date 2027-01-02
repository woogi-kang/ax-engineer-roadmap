"""이 강의의 실습 코드예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 만들어요)

모델은 호출하지 않아요. 숨은 셀이 ollama 패키지와 이름이 같은 모듈을 만들고, tools/out에 저장한 실제 응답을 반환해요.
서버가 꺼졌을 때와 모델 이름이 틀렸을 때의 오류 이름과 메시지도 기록한 그대로예요.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P3, P4, P5, P6, P7 = "3 · messages에 질문 담기", "4 · 응답에서 값 꺼내기", "5 · options 정하기", "6 · 함수와 오류 처리", "7 · 업무에 적용하기"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


# 139-08(응답 전체를 출력한 기록)의 답, 토큰 수, 시간
WHOLE = (HERE / "out" / "139-08.txt").read_text(encoding="utf-8")
NOTE = WHOLE.split("content='")[1].split("', thinking")[0]
N_IN, N_OUT, NS = (int(re.search(rf"(?<!prompt_)\b{k}=(\d+)" if k == "eval_count" else rf"{k}=(\d+)", WHOLE)[1]) for k in ("prompt_eval_count", "eval_count", "total_duration"))
assert (N_IN, N_OUT, NS) == (23, 40, 2955840879)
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
            raise ValueError("role과 content를 담은 딕셔너리를 리스트에 넣어 주세요")
    limit = (options or {{}}).get("num_predict", {N_OUT})
    if limit == 10:
        return ChatResponse({SHORT!r}, {N_IN}, 10, None, "length")
    if limit < {N_OUT}:
        raise ValueError("10토큰에서 잘린 답과 끝까지 쓴 답({N_OUT}토큰)만 기록돼 있어요")
    return ChatResponse({NOTE!r}, {N_IN}, {N_OUT}, {NS}, "stop")


ollama.chat = chat
sys.modules["ollama"] = ollama
'''
MODEL = 'MODEL = "qwen3:4b-instruct-2507-q4_K_M"\n'


def fake(chain):
    cell(f"{chain}0", chain, 10, P4, "기록해 둔 응답을 반환하는 연습용 ollama", FAKE, hidden=True)


# ---- messages
fake("a")
MSG = f'''
import ollama

{MODEL}
response = ollama.chat(
    model=MODEL,
    messages=["스프링노트를 한 문장으로 소개해 주세요."],
)
print(response.message.content)
'''
cell("a1", "a", 8, P3, "질문을 role과 content에 담기", MSG,
     fix=MSG.replace('["스프링노트를 한 문장으로 소개해 주세요."]', '[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}]'),
     wrong=[MSG.replace('["스프링노트를 한 문장으로 소개해 주세요."]', '{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}'),
            MSG.replace('["스프링노트를 한 문장으로 소개해 주세요."]', '[{"role": "me", "content": "스프링노트를 한 문장으로 소개해 주세요."}]')],
     hint="질문을 문자열로 넣어서 오류가 나요. role과 content를 담은 딕셔너리로 바꿔서 모델의 답이 나오게 하세요. 답은 강의에서 받아 둔 것이 나와요.")

# ---- 응답에서 값 꺼내기
fake("b")
ASK1 = 'response = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}])\n'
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
cell("b1", "b", 11, P4, "토큰 수와 걸린 시간 바르게 출력하기", PEEK, fix=PEEK_FIX,
     wrong=[PEEK_FIX.replace("1_000_000_000", "1_000_000"), PEEK.replace("response.total_duration,", "round(response.total_duration / 1_000_000_000, 1),")],
     hint="읽은 토큰과 쓴 토큰이 서로 바뀌었고, 시간은 나노초 그대로예요. 읽은 토큰 23, 쓴 토큰 40, 걸린 시간 3.0 초가 나오게 고치세요.")
ATTR = f'''
import ollama

{MODEL}
{ASK1}
print(response.content)
'''
cell("b2", "b", 12, P4, "응답에서 답 꺼내기", ATTR, fix=ATTR.replace("response.content", "response.message.content"),
     wrong=[ATTR.replace("response.content", "response.message"), ATTR.replace("response.content", "message.content")],
     hint="AttributeError가 나요. 답은 response 안의 message에 들어 있어요.")

# ---- options
fake("c")
CUT = f'''
import ollama

{MODEL}
response = ollama.chat(
    model=MODEL,
    messages=[{{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}}],
    options={{"temperature": 0, "num_predict": 10}},
)
if response.done_reason == "stop":
    print("답이 잘렸어요. num_predict를 늘려 주세요")
print(response.message.content)
'''
cell("c1", "c", 14, P5, "잘린 답 찾아내기", CUT, fix=CUT.replace('== "stop"', '== "length"'),
     wrong=[CUT.replace('"num_predict": 10', '"num_predict": 100'), CUT.replace("response.done_reason", "response.eval_count")],
     hint="길이 제한에 걸려 잘린 답인데 안내가 나오지 않아요. 답이 잘리면 done_reason에 어떤 값이 나오는지 떠올리고 조건을 고치세요.")

# ---- 함수와 오류 처리
fake("d")
OFF = f'''
import ollama

ollama.on = False   # 서버가 꺼진 상황을 만드는 연습용 설정이에요
{MODEL}

def ask(question):
    try:
        response = ollama.chat(model=MODEL, messages=[{{"role": "user", "content": question}}])
    except ollama.ResponseError as error:
        return f"모델이 요청을 받지 못했어요: {{error.error}}"
    return response.message.content


for product in ["형광펜", "바인더"]:
    print(product, "|", ask(f"{{product}} 소개를 한 줄로 써 주세요."))
'''
CATCH = '    except ConnectionError:\n        return "Ollama 서버가 꺼져 있어요."\n'
cell("d1", "d", 17, P6, "서버가 꺼져도 끝까지 실행하기", OFF, fix=OFF.replace("    except ollama.ResponseError", CATCH + "    except ollama.ResponseError"),
     wrong=[OFF.replace("    except ollama.ResponseError", CATCH.replace("ConnectionError", "ValueError") + "    except ollama.ResponseError"),
            OFF.replace("ollama.ResponseError as error", "Exception as error").replace("error.error", "error")],
     hint="서버가 꺼졌을 때 나는 오류를 처리하지 않아서 첫 상품에서 멈춰요. except를 하나 더해 \"Ollama 서버가 꺼져 있어요.\"를 반환하게 하세요.")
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
cell("e1", "e", 16, P6, "없는 모델 이름 알려 주기", NAME, fix=NAME.replace("response.error", "error.error"),
     wrong=[NAME.replace("response.error", "error"), NAME.replace("response.error", "ollama.error")],
     hint="chat()이 실패해서 response 변수가 만들어지지 않았어요. 오류 객체에서 메시지를 꺼내 model 'qwen9:4b' not found가 나오게 고치세요.")

# ---- 업무에 적용하기
BILL = '''
# 상품 세 개의 소개를 받을 때 쓴 [읽은 토큰, 쓴 토큰]이에요.
used = {"형광펜": [38, 14], "바인더": [38, 18], "볼펜": [38, 15]}

total = 0
for product, (n_in, n_out) in used.items():
    total += n_out
print("모두", total, "토큰")
'''
cell("f1", "f", 20, P7, "읽은 토큰과 쓴 토큰의 합계 구하기", BILL, fix=BILL.replace("total += n_out", "total += n_in + n_out"),
     wrong=[BILL.replace("total += n_out", "total += n_in"), BILL.replace("total += n_out", "total = n_in + n_out")],
     hint="쓴 토큰만 더하고 있어요. 클라우드 모델은 읽은 토큰에도 요금을 매겨요. 둘을 함께 더해서 161 토큰이 나오게 고치세요.")

build(HERE, "답, 토큰 수, 오류 메시지는 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 기록이에요. 연습용 ollama 모듈이 기록을 반환하고, 출력은 tools/practice.py의 맞는 답을 CPython 3.13으로 실행한 값이에요.", C)
