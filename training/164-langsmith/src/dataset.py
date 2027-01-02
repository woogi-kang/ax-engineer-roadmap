# LangSmith 데이터셋과 같은 모양이에요. inputs는 그래프에 넣을 값, outputs는 기대하는 답이에요.
DATASET = [
    {"inputs": {"review": "상담원이 친절해요!"}, "outputs": {"label": "좋음"}},
    {"inputs": {"review": "주문하고 일주일을 기다렸어요."}, "outputs": {"label": "나쁨"}},
    {"inputs": {"review": "스프링노트는 튼튼한데 배송이 너무 느려요."}, "outputs": {"label": "섞임"}},
    {"inputs": {"review": "스탬프가 귀여워서 또 샀어요."}, "outputs": {"label": "좋음"}},
    {"inputs": {"review": "설명서가 없어서 불편했지만 바인더 품질은 최고예요."}, "outputs": {"label": "섞임"}},
    {"inputs": {"review": "가격이 좀 비싸네요."}, "outputs": {"label": "나쁨"}},
    {"inputs": {"review": "포장 테이프가 너무 많아서 뜯기가 힘들었어요."}, "outputs": {"label": "나쁨"}},
    {"inputs": {"review": "색은 예쁜데 잉크가 너무 번져요."}, "outputs": {"label": "섞임"}},
]
