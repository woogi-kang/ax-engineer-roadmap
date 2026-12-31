"""문제가 있는 새 버전인데도 오류를 한 건도 보지 못할 확률을 계산해요."""

for rate in (0.125, 0.01):
    for count in (2, 60, 300):
        print(f"오류율 {rate:.1%}인 버전에 요청 {count}건을 보냈을 때: {(1 - rate) ** count:.1%}")
