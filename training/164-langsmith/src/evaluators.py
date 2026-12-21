# LangSmith 평가 함수와 같은 모양이에요. 인자 이름(outputs, reference_outputs)으로 값을 받아요.


def label_match(outputs: dict, reference_outputs: dict) -> bool:
    """분류가 기대한 답과 같은지 봐요."""
    return outputs["label"] == reference_outputs["label"]


def polite_reply(outputs: dict) -> bool:
    """답글이 해요체인지 봐요. "~습니다", "~니다"로 끝나는 문장이 있으면 실패예요."""
    for sentence in outputs["reply"].replace("!", ".").split("."):
        if sentence.strip().endswith("니다"):
            return False
    return True
