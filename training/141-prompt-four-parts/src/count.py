from reviews import REVIEWS, classify, prompt_v1

# 1번 프롬프트로 받은 답 다섯 개를 문자열 하나로 이어요
answers = "\n".join(classify(prompt_v1(review)) for review in REVIEWS)

counts = {"좋음": 0, "나쁨": 0, "섞임": 0}
for line in answers.splitlines():
    if line.startswith("분류:"):
        counts[line[3:].strip()] += 1
print(counts)
