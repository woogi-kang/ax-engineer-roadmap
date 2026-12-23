from cut import CUT
from model import RECORDED
from sort_inbox import sort_all

OTHER = RECORDED["other"]  # {문의: qwen3 4B가 고른 분류}

if __name__ == "__main__":
    for split in ["연습", "채점"]:
        rows = sort_all(split)
        # 6단계: d3와 qwen3가 맞힌 수를 각각 세서 찍어요
        # 6단계: 둘이 다르게 고른 문의를 찍어요. 정답과 d3의 확률도 함께 적어요
