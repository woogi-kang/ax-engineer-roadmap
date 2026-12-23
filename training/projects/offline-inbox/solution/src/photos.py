from model import ask_photo
from sort_inbox import DATA

# 사람이 눈으로 보고 적은 정답이에요. True면 찢어지거나 구멍이 났어요
ANSWERS = {
    "box1.png": False,
    "box2.png": True,
    "box3.png": False,
    "box4.png": True,
    "box5.png": False,
    "box6.png": True,
}


def judge(p):
    if p >= 0.9:
        return "찢어짐"
    if p <= 0.05:
        return "멀쩡함"
    return "직원 확인"


if __name__ == "__main__":
    for name, torn in ANSWERS.items():
        p = ask_photo(DATA / "photos" / name)
        print(f"{name} {p:.4f} {judge(p)} (정답 {'찢어짐' if torn else '멀쩡함'})")
