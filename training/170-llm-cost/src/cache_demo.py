import sys
from pathlib import Path

import ollama

from usage import LOG, MODEL, PRICES, ask

MANUAL = Path(__file__).resolve().parent.parent / "data" / "manual"
files = sorted(MANUAL.glob("*.md"))
if not files:  # 매뉴얼이 없으면 캐시 차이가 안 보여요
    sys.exit(f"매뉴얼을 찾지 못했어요: {MANUAL}\nsrc와 data 폴더를 나란히 뒀는지 확인해요.")
manual = "\n\n".join(path.read_text(encoding="utf-8") for path in files)
SYSTEM = "당신은 '우리 문구' 안내 도우미예요. 아래 매뉴얼만 보고 해요체 한 문장으로 답해요.\n\n" + manual

# 모델을 메모리에서 내려서, 앞서 읽어 둔 것(캐시)이 없는 상태로 시작해요.
ollama.generate(model=MODEL, prompt="", keep_alive=0)

for question in ["송장 번호는 어디서 봐요?", "생일인 달에 할인이 있나요?", "적립금은 언제 사라져요?"]:
    ask(SYSTEM, question, question)

for row in LOG:
    print(f"입력 {row['input']}토큰, 입력 읽기 {row['prompt_seconds']:.2f}초, 전체 {row['seconds']:.1f}초  {row['label']}")

# 클라우드 모델의 프롬프트 캐시: 처음에 앞부분을 캐시에 쓰고(조금 비싸요), 다음부터 싸게 읽어요.
# 질문 부분은 캐시에 들어가지 않지만, 몇 토큰뿐이라 여기서는 입력 전체를 캐시로 계산해요.
first, rest = LOG[0]["input"], sum(row["input"] for row in LOG[1:])
price = PRICES["Sonnet 5.5"]
plain = (first + rest) * price["input"] / 1_000_000
cached = (first * price["cache_write"] + rest * price["cache_read"]) / 1_000_000
print(f"Sonnet 5.5 입력 값(세 번): 캐시 없이 {plain:.5f}달러, 캐시를 읽으면 약 {cached:.5f}달러")
