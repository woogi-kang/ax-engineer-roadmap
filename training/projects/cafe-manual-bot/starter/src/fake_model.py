"""가짜 모델이에요. AI가 아니라, 사람이 질문마다 미리 적어 둔 답을 그대로 돌려줘요.

진짜 모델 없이도 찾기, 출처, 확인 코드가 맞는지 시험하려고 만들었어요. 부를 때마다 같은 답이 와요.
- 매뉴얼에 답이 있는 질문: 받은 자료에 필요한 말이 있으면 정해 둔 답과 그 자료의 id를 돌려줘요.
  없으면 "없음" 문장으로 답해요.
- 매뉴얼에 답이 없는 질문: 자료를 받으면 지어낸 답에 첫 자료의 id를 달아요. 지어내는 모델 흉내예요.
"""

import json

NO_ANSWER = "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요."

# 질문: (자료에 있어야 하는 말, 정해 둔 답)
REPLIES = {
    "체험 한 번에 얼마예요?": ("35,000원", "하루 체험은 한 사람에 35,000원이에요."),
    "초등학생도 물레 돌릴 수 있어요?": ("3학년", "물레는 초등학교 3학년부터 쓸 수 있어요."),
    "만든 컵은 언제 찾으러 가요?": ("4주", "만든 날부터 4주쯤 지나면 찾아갈 수 있어요."),
    "굽다가 깨지면 어떻게 해요?": ("다시 만들", "같은 크기로 한 번 다시 만들 수 있어요."),
    "택배비는 얼마예요?": ("6,000원", "택배는 한 상자에 6,000원이에요."),
    "당일에 취소해도 환불돼요?": ("돌려드리지 않", "체험은 당일에 취소하면 돌려드리지 않아요."),
    "월요일에 가도 돼요?": ("쉬어요", "월요일은 쉬어요."),
    "컵을 전자레인지에 돌려도 돼요?": ("금색", "네, 금색 유약을 바른 그릇만 빼고 돌려도 돼요."),
}

# 매뉴얼에 없는 질문에 지어낸 답이에요. 사실이 아니에요
MADE_UP = {
    "주차할 곳 있어요?": "네, 공방 앞에 두 대까지 세울 수 있어요.",
    "유약만 따로 살 수 있어요?": "네, 유약은 한 병에 8,000원이에요.",
}


def fake_chat(prompt: str) -> str:
    """프롬프트에서 자료와 질문을 읽어, 정해 둔 답을 JSON 글자로 돌려줘요."""
    if '<doc id="' not in prompt or "[질문]" not in prompt:
        raise ValueError('프롬프트에 <doc id="파일#번호"> 자료나 [질문] 칸이 없어요')
    question = prompt.split("[질문]")[1].strip()
    docs = []
    for part in prompt.split('<doc id="')[1:]:
        docs.append((part.split('"')[0], part.split(">", 1)[1].split("</doc>")[0]))

    if question in MADE_UP:
        return to_json(MADE_UP[question], [docs[0][0]])
    if question in REPLIES:
        needed, reply = REPLIES[question]
        for doc_id, content in docs:
            if needed in content:
                return to_json(reply, [doc_id])
    if NO_ANSWER in prompt:
        return to_json(NO_ANSWER, [])
    # "없음" 문장을 정해 주지 않으면 답이 제멋대로 와요
    return to_json("관련 정보가 자료에 없어요.", [])


def wrong_chat(prompt: str) -> str:
    """받은 자료에 없는 출처를 적는 고장 난 모델 흉내예요. answer()가 check()를 부르는지 볼 때 써요."""
    return to_json("하루 체험은 한 사람에 35,000원이에요.", ["studio.md#99"])


def to_json(answer: str, sources: list[str]) -> str:
    return json.dumps({"answer": answer, "sources": sources}, ensure_ascii=False)


# check()를 시험하는 답이에요. 가져온 조각이 studio.md#1, classes.md#2일 때 (받은 답, 나와야 하는 문제 수)
GIVEN = ["studio.md#1", "classes.md#2"]
SAMPLES = [
    (to_json("월요일은 쉬어요.", ["studio.md#1"]), 0),
    (to_json("월요일은 쉬어요.", ["studio.md#9"]), 1),
    (to_json("월요일은 쉬어요.", []), 1),
    (to_json(NO_ANSWER, []), 0),
    (to_json(NO_ANSWER + " 아마 열 거예요.", ["studio.md#1"]), 1),
    (to_json("월요일은 쉬어요. sources: studio.md#1", ["studio.md#1"]), 1),
    (to_json("월요일에도 열어요.", ["studio.md#1"]), 0),
]
