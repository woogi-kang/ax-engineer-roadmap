"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 호출하지 않아요. 모델의 답이 필요한 문제는 tools/out에 저장한 실제 결과와 src/reviews.py의 글을 그대로 써요.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P2, P3, P4, P5, P6, P7 = "2. 역할과 지시", "3. 자료와 구분 표시", "4. 출력 형식", "5. 예시 넣기", "6. 비교와 오류", "7. 실제 상황"
C = []


def cell(id, page, part, title, code, **kw):
    C.append({"id": id, "chain": id, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n")) for k, v in kw.items()}})


def out(name):
    return (HERE / "out" / name).read_text(encoding="utf-8")


REV = (HERE.parent / "src" / "reviews.py").read_text(encoding="utf-8")
REVIEWS = re.findall(r'^    "(.*)",$', REV.split("REVIEWS = [")[1].split("]")[0], re.M)
EXAMPLES = 'EXAMPLES = """' + REV.split('EXAMPLES = """')[1].split('"""')[0] + '"""'
PROMPT_V1 = REV[REV.index("def prompt_v1"):REV.index('\n\n\nEXAMPLES')].replace("    # 1번: 역할, 지시, 자료, 출력 형식으로 나눠 쓰기\n", "")
V1, V2 = out("141-01.txt").split("===== 프롬프트 1번 =====")[1].split("===== 프롬프트 2번 =====")
LINES1 = [line.rstrip() for line in V1.splitlines() if line.startswith(("분류:", "이유:"))]
LABEL1, LABEL2 = re.findall(r"분류: (\S+)", V1), re.findall(r"분류: (\S+)", V2)
REASON2 = [r.strip() for r in re.findall(r"이유: (.+)", V2)]
NO_FORMAT = [block.split("\n")[1].strip() for block in out("141-03.txt").strip().split("\n\n")]
assert len(REVIEWS) == len(LABEL1) == len(LABEL2) == len(REASON2) == len(NO_FORMAT) == 5

# ---- 역할과 지시
NAMES = '''
PARTS = ["[역할]", "[지시]", "[자료]", "[출력 형식]"]

prompt = """[지시]
고객 리뷰를 읽고 좋음, 나쁨, 섞임 중 하나로 나눠요.

[자료]
<review>
포장이 꼼꼼했어요.
</review>"""

for name in PARTS:
    print(name, "있어요" if name in prompt else "빠졌어요")
'''
cell("r2a", 5, P2, "빠진 두 부분을 채워요", NAMES,
     fix=NAMES.replace('"""[지시]', '"""[역할]\n당신은 리뷰 정리 담당이에요.\n\n[지시]').replace('</review>"""', '</review>\n\n[출력 형식]\n분류: (좋음|나쁨|섞임)"""'),
     wrong=[NAMES.replace('"""[지시]', '"""[역할]\n당신은 리뷰 정리 담당이에요.\n\n[지시]')],
     hint="네 줄이 모두 '있어요'가 되게 프롬프트를 채워 보세요. 코드에서는 이름이 있는지만 확인하니, 안에 적을 내용은 5쪽과 6쪽을 보고 정해요.")

# ---- 자료와 구분 표시
cell("r3a", 8, P3, "리뷰를 바꿔 가며 모델이 받을 글을 출력해요", PROMPT_V1 + f'\n\n\nprint(prompt_v1("{REVIEWS[0]}"))')

# ---- 출력 형식
COUNT = '''
counts = {"좋음": 0, "나쁨": 0, "섞임": 0}
for line in answers.splitlines():
    if line.startswith("분류:"):
        counts[line[3:].strip()] += 1
print(counts)
'''
cell("r4a", 11, P4, "1번 프롬프트의 실제 답에서 분류를 세요", 'answers = """' + "\n".join(LINES1) + '"""\n' + COUNT)

UNKNOWN = '''
answers = """분류: 좋음
이유: 친절
분류: 긍정
이유: 종이
분류: 나쁨
이유: 포장"""

counts = {"좋음": 0, "나쁨": 0, "섞임": 0, "확인 필요": 0}
for line in answers.splitlines():
    if line.startswith("분류:"):
        label = line[3:].strip()
        counts[label] += 1  # 이 줄 앞을 고쳐요
print(counts)
'''
ADD = "        counts[label] += 1  # 이 줄 앞을 고쳐요"
cell("r4b", 11, P4, "정하지 않은 값이 와도 멈추지 않게 해요", UNKNOWN,
     fix=UNKNOWN.replace(ADD, '        if label not in counts:\n            label = "확인 필요"\n        counts[label] += 1'),
     wrong=[UNKNOWN.replace(ADD, "        if label in counts:\n            counts[label] += 1")],
     hint="모델이 '긍정'이라고 답해서 KeyError로 멈춰요. counts에 없는 값이 오면 '확인 필요'의 개수가 하나 늘게 고쳐 보세요.")

# ---- 예시 넣기
SPLIT = EXAMPLES + '''

prompt = """[지시]
좋음, 나쁨, 섞임 중 하나로 나눠요.

[자료]
<review>
그냥 무난했어요.
</review>"""

head, tail = prompt.split("[자료]")
new_prompt = head + EXAMPLES + tail  # 이 줄을 고쳐요

for line in new_prompt.split("\\n"):
    if line.startswith("["):
        print(line)  # 대괄호 이름만 출력해요
'''
cell("r5a", 12, P5, "예시를 넣은 다음에도 [자료]가 남게 해요", SPLIT,
     fix=SPLIT.replace("EXAMPLES + tail", 'EXAMPLES + "\\n[자료]" + tail'),
     wrong=[SPLIT.replace("head + EXAMPLES + tail", 'head + "[자료]" + EXAMPLES + tail')],
     hint="예시를 넣으니 [자료]라는 이름이 사라졌어요. [지시], [예시], [자료] 순서로 출력되게 고쳐 보세요.")

cell("r5b", 13, P5, "이유에서 리뷰에 없는 낱말을 찾아요",
     "RESULTS = [  # 2번 프롬프트의 실제 답에 나온 이유\n" + "".join(f'    ("{r}", "{w}"),\n' for r, w in zip(REVIEWS, REASON2)) + ''']

# 찾은 낱말이 모두 틀린 것은 아니에요. 뜻이 맞는지는 리뷰를 읽고 정해요
for review, reason in RESULTS:
    missing = [word for word in reason.split(", ") if word not in review]
    print(reason, "→", missing)
''')

# ---- 비교와 오류
cell("r6a", 15, P6, "분류가 바뀐 리뷰만 골라 읽어요",
     "REVIEWS = [\n" + "".join(f'    "{r}",\n' for r in REVIEWS) + "]\n" + f'''V1 = {LABEL1!r}  # 1번
V2 = {LABEL2!r}  # 2번, 예시를 더했어요
NO_FORMAT = {NO_FORMAT!r}  # 1번에서 출력 형식을 뺐어요


def changed(name, a, b):
    count = 0
    for review, x, y in zip(REVIEWS, a, b):
        if x != y:
            print(f"{{x}} → {{y}} · {{review}}")
            count += 1
    print(f"{{name}}: {{count}}개 바뀌었어요")


changed("1번과 2번", V1, V2)
changed("1번과 출력 형식을 뺀 프롬프트", V1, NO_FORMAT)
'''.replace("'", '"'))

# ---- 실제 상황
EXTRA = (HERE / "gen_slides_extra.py").read_text(encoding="utf-8")
PRODUCT = re.search(r"<product>\n(.*?)\n</product>", EXTRA, re.S)[1].replace("\n", " / ")
ANSWER = out("141-04.txt").strip()
CHECK = f'''
product = "{PRODUCT}"
answer = "{ANSWER}"  # 모델의 실제 답이에요. 고쳐 써요

print("30자 안이에요" if len(answer) <= 30 else "너무 길어요")
print("해요체예요" if answer.endswith("요.") else "해요체가 아니에요")
for word in ["자연", "향기", "수제", "친환경"]:
    if word in answer and word not in product:
        print("자료에 없는 말:", word)
'''
cell("r7a", 17, P7, "모델이 쓴 상품 소개를 자료에 맞게 고쳐요", CHECK,
     fix=CHECK.replace(ANSWER, "한지 표지에 재생 종이 속지를 넣었어요."),
     wrong=[CHECK.replace(ANSWER, "자연을 담은 한지 스프링노트예요."), CHECK.replace(ANSWER, "한지 표지에 재생 종이 속지를 넣었습니다.")],
     hint="자료에 없는 말이 나오지 않게 answer를 고쳐 써 보세요. 코드에서는 낱말 네 개만 확인하니, 다른 말은 product와 직접 비교해요.")

build(HERE, "모델의 답은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 결과예요. 출력은 tools/practice.py의 코드를 CPython으로 실행해 얻었고, 모델은 호출하지 않아요.", C)
