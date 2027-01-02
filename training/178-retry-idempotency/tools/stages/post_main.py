if __name__ == "__main__":
    key = str(uuid.uuid4())
    print("키:", key)
    print(post_order(key, {"productId": 1, "qty": 2}))
    print(post_order(str(uuid.uuid4()), {"productId": 9, "qty": 2}))
