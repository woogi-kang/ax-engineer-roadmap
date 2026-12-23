import json
import sys
from pathlib import Path
from typing import Literal

import ollama
import psycopg
from pgvector.psycopg import register_vector
from pydantic import BaseModel

from eval_set import EVAL_SET
from rag import MODEL, NOT_FOUND, answer
from search import DSN, search


class Grounded(BaseModel):
    label: Literal["예", "아니요"]
    reason: str


def judge(rows: list[tuple], reply: str) -> Grounded:
    """답의 내용이 모두 자료에 있는지 모델에게 판정을 받아요(LLM 심판)."""
    docs = "\n".join(f"<doc>\n{content}\n</doc>" for source, no, content, distance in rows)
    prompt = f"""[지시]
아래 [답]의 내용이 모두 [자료]에 적혀 있으면 예, 자료에 없는 내용이 하나라도 있으면 아니요로 판정해요.
말투나 표현이 달라도 뜻이 같으면 자료에 있는 거예요.

[자료]
{docs}

[답]
{reply}"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=Grounded.model_json_schema(),
        options={"temperature": 0, "seed": 7, "num_predict": 500},
    )
    if response.done_reason == "length":  # 판정이 끝나지 않으면 사람이 보게 "아니요"로 남겨요
        return Grounded(label="아니요", reason="판정이 500토큰에서 잘렸어요")
    return Grounded.model_validate_json(response.message.content)


none_total = none_ok = 0
has_total = cited_ok = 0
grounded_total = grounded_ok = 0
flagged = 0
records = []

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    for question, gold in EVAL_SET:
        result, problems = answer(conn, question)
        marks = []
        if gold:
            has_total += 1
            if gold in result.sources:
                cited_ok += 1
                marks.append("출처 O")
            else:
                marks.append(f"출처 X(정답 {gold})")
        else:
            none_total += 1
            if result.answer == NOT_FOUND:
                none_ok += 1
                marks.append("없음 O")
            else:
                marks.append("없음 X")
        if result.answer != NOT_FOUND:
            grounded_total += 1
            verdict = judge(search(conn, question), result.answer)
            if verdict.label == "예":
                grounded_ok += 1
            marks.append(f"근거 {verdict.label}")
        if problems:
            flagged += 1
            marks.append(f"확인 필요 {len(problems)}")
        print(f"{question} | {result.answer} | {' · '.join(marks)}")
        records.append({"question": question, "answer": result.answer, "marks": marks})

print()
print(f"정답 조각을 출처로 단 답: {cited_ok}/{has_total}")
print(f"매뉴얼에 없는 질문에 '없음'으로 답함: {none_ok}/{none_total}")
print(f"심판이 근거 있다고 본 답: {grounded_ok}/{grounded_total}")
print(f"check()가 확인 필요로 잡은 답: {flagged}/{len(EVAL_SET)}")

if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
