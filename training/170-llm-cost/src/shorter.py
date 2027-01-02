from usage import LOG, PRICES, ask, cost

review = "주문하고 일주일을 기다렸어요."
answers = []
answers.append(ask("당신은 '우리 문구' 관리자예요. 리뷰에 답글을 써요.", review, "그냥"))
answers.append(ask("당신은 '우리 문구' 관리자예요. 리뷰에 해요체 두 문장으로 답글을 써요.", review, "두 문장"))
answers.append(ask("당신은 '우리 문구' 관리자예요. 리뷰에 해요체 두 문장으로 답글을 써요.", review, "상한 30", num_predict=30))

for n, row in enumerate(LOG):
    dollars = cost(row["input"], row["output"], "Sonnet 5.5") * 10_000
    print(f"{row['label']:<6} 입력 {row['input']:>3} 출력 {row['output']:>3}  1만 번이면 Sonnet {dollars:>6.2f}달러")
    print("       답:", answers[n].replace("\n", " ")[:70])
