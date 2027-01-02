import json
import math

# curl로 받은 answer.json에서 첫 토큰의 후보와 확률을 출력해요.
with open("answer.json", encoding="utf-8") as f:
    data = json.load(f)

first = data["logprobs"][0]
print("고른 토큰:", repr(first["token"]))
for cand in first["top_logprobs"]:
    # logprob은 확률에 로그를 씌운 값이에요. math.exp로 다시 확률로 바꿔요.
    print(f"  {repr(cand['token']):>6}  {math.exp(cand['logprob']):.1%}")
