import json

from shop_tools import get_hours, get_price

for t in [get_price, get_hours]:
    print("이름:", t.name)
    print("설명:", t.description.splitlines()[0])
    print("입력:", json.dumps(t.args, ensure_ascii=False))
    print()

print("직접 호출해 보기:", get_price.invoke({"product": "스프링노트"}))
