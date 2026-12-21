import json

# ollama 패키지가 함수를 모델에게 보낼 설명(JSON 스키마)으로 바꾸는 안쪽 함수예요.
# 이름 앞의 _는 "패키지 안에서 쓰는 것"이라는 표시라, 버전이 바뀌면 이름이 달라질 수 있어요.
from ollama._utils import convert_function_to_tool

from cafe_tools import get_price

tool = convert_function_to_tool(get_price)
print(json.dumps(tool.model_dump(exclude_none=True), ensure_ascii=False, indent=2))
