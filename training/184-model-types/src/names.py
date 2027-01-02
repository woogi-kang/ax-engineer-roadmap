import receipt

HINT = ' name에는 수량을 빼고 품목 이름만 적어요. 예: "가위 3"은 name이 가위, qty가 3이에요.'
PHOTOS = ["img/receipt_shop.png", "img/receipt_refund.png"]


def show(title):
    print(title)
    for path in PHOTOS:
        for item in receipt.read_receipt(path).items:
            print(f"  {item.name} / {item.qty}개")


show("고치기 전")
receipt.PROMPT += HINT
show("예시를 넣은 뒤")
