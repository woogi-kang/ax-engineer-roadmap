from pydantic import BaseModel

from llm import ask

review = "포장 테이프가 너무 많아서 상자를 뜯기 힘들었어요."
WRITER = "당신은 '우리 문구' 관리자예요. 리뷰에 사과하고 고칠 점 하나를 약속하는 답글을 해요체 두 문장으로 써요."


class Review(BaseModel):
    good: bool
    feedback: str


def rule_check(text: str) -> list[str]:
    """코드로 잡을 수 있는 규칙은 코드로 봐요."""
    problems = []
    sentences = [s for s in text.replace("!", ".").split(".") if s.strip()]
    if len(sentences) > 2:
        problems.append(f"문장이 {len(sentences)}개예요. 두 문장으로 줄여요.")
    if any(s.strip().endswith("니다") for s in sentences):
        problems.append("'~습니다'가 있어요. 모든 문장을 '~해요'로 끝내요.")
    return problems


draft = ask(WRITER, review)
passed = False
for round_no in range(1, 4):
    print(f"[{round_no}회] {draft}")
    problems = rule_check(draft)
    if not problems:
        judged = Review.model_validate_json(ask(
            "쇼핑몰 답글을 평가해요. 사과와 구체적인 고칠 점이 모두 있으면 good은 true, 아니면 무엇이 빠졌는지 feedback에 써요.",
            f"리뷰: {review}\n답글: {draft}", schema=Review))
        if judged.good:
            print("  통과")
            passed = True
            break
        problems = [judged.feedback]
    print("  고칠 점:", " / ".join(problems))
    if round_no < 3:  # 마지막 검사 뒤에는 다시 쓰지 않아요
        draft = ask(WRITER, f"리뷰: {review}\n지난 답글: {draft}\n고칠 점: {' '.join(problems)}\n고친 답글만 써요.")

if not passed:
    print("세 번 검사해도 통과하지 못해서 사람에게 넘겨요.")
