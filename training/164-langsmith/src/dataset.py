# LangSmith 데이터셋과 같은 모양이에요. inputs는 그래프에 넣을 값, outputs는 기대하는 답이에요.
DATASET = [
    {"inputs": {"review": "직원분이 친절해요!"}, "outputs": {"label": "좋음"}},
    {"inputs": {"review": "주문하고 20분을 기다렸어요."}, "outputs": {"label": "나쁨"}},
    {"inputs": {"review": "라떼는 고소한데 자리가 너무 좁아요."}, "outputs": {"label": "섞임"}},
    {"inputs": {"review": "케이크가 맛있어서 또 왔어요."}, "outputs": {"label": "좋음"}},
    {"inputs": {"review": "빨대가 없어서 불편했지만 커피 맛은 최고예요."}, "outputs": {"label": "섞임"}},
    {"inputs": {"review": "가격이 좀 비싸네요."}, "outputs": {"label": "나쁨"}},
    {"inputs": {"review": "음악 소리가 너무 커서 대화가 힘들었어요."}, "outputs": {"label": "나쁨"}},
    {"inputs": {"review": "뷰는 예쁜데 커피가 너무 써요."}, "outputs": {"label": "섞임"}},
]
