import psycopg

from eval_set import EVAL_SET, FOUND_SAMPLES, RIGHT_SAMPLES
from fake_model import fake_chat
from rag import NOT_FOUND, Answer, answer, names
from search import DSN, keyword_search, word_search


def found(rows: list[tuple], source: str, words: list[str]) -> bool:
    """찾은 조각 가운데 정답 파일이면서 필수 낱말이 하나라도 든 조각이 있나요?"""
    for chunk_id, name, no, content in rows:
        if name == source and [w for w in words if w in content]:
            return True
    return False


def right(result: Answer, source: str, words: list[str]) -> bool:
    """답이 맞나요? 답이 없는 질문은 정해 둔 "없음" 문장과 똑같아야 맞아요."""
    if not source:
        return result.answer == NOT_FOUND
    cited = [name.split("#")[0] for name in result.sources]
    hit = [w for w in words if w in result.answer]
    return source in cited and len(hit) > 0


# 여기부터는 받은 그대로 써요. 7단계에서 맨 아래에 한 줄만 더해요.
def evaluate(conn, label: str, find, chat=fake_chat) -> None:
    """질문 10개를 모두 물어 찾기, 없음, 답하기를 따로 세요."""
    hit = none_ok = correct = 0
    print(f"== {label} ==")
    for question, source, words in EVAL_SET:
        rows = find(conn, question)
        result, problems = answer(conn, question, find, chat)
        ok = right(result, source, words)
        if ok:
            correct += 1
        if source and found(rows, source, words):
            hit += 1
        if not source and ok:
            none_ok += 1
        print(f"{'O' if ok else 'X'} {question} | {result.answer} | 찾은 조각: {', '.join(names(rows)) or '(없음)'}")
        for problem in problems:
            print("  [확인 필요]", problem)
    total = len([row for row in EVAL_SET if row[1]])
    print(f"찾기 {hit}/{total} · 없음 {none_ok}/{len(EVAL_SET) - total} · 답하기 {correct}/{len(EVAL_SET)}")
    print()


if __name__ == "__main__":
    passed = 0
    for rows, source, words, expected in FOUND_SAMPLES:
        if found(rows, source, words) == expected:
            passed += 1
    for text, sources, source, words, expected in RIGHT_SAMPLES:
        if right(Answer(answer=text, sources=sources), source, words) == expected:
            passed += 1
    print(f"채점기 시험 {passed}/{len(FOUND_SAMPLES) + len(RIGHT_SAMPLES)}")

    with psycopg.connect(DSN) as conn:
        count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
        print(f"조각 {count}개, 질문 {len(EVAL_SET)}개")
        print()
        evaluate(conn, "낱말로 찾기", word_search)
        evaluate(conn, "글자로 찾기", keyword_search)
