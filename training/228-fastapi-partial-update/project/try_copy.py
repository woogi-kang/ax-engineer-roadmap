from copy import copy, deepcopy

base = {"mail": True, "kinds": ["주문 접수"]}

same = base
shallow = copy(base)
deep = deepcopy(base)

shallow["mail"] = False
shallow["kinds"].append("할인 소식")

print("base   ", base)
print("same   ", same)
print("shallow", shallow)
print("deep   ", deep)
