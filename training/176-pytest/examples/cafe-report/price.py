def pay(total):
    if total < 0:
        raise ValueError("금액은 0 이상이어야 해요")
    if total >= 50000:
        return total - 5000
    if total >= 10000:
        return total - 1000
    return total
