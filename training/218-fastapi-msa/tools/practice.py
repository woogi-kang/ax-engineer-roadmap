"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step as step_


def step(scene, i=0, note=None, cwd="~/shop-msa/apps/shop-api"):
    return step_(scene, i, note, cwd)


practice(__file__, [
    cell("each", "each", "상품마다 물으면 얼마나 걸릴까", [step("join", 0, "나누기 전이에요. SQL 한 번이에요."), step("each", 0, "상품 30개라 30번 다녀와요."), step("once", 0, "번호를 모아 한 번만 다녀와요.")]),
    cell("safe", "safe", "사진 서버를 끄고 상품 목록 열기", [step("off", 0, "고치기 전이에요. 화면 전체를 못 줘요."), step("safe", 0, "고친 뒤예요. 사진만 비어요.")]),
    cell("orphan", "orphan", "상품을 지우고 남은 사진 찾기", [step("orphan", 0, "상품은 잘 지워졌어요."), step("orphan", 1, "사진 서버는 아무 소식도 못 들었어요.", "~/shop-msa/apps/photo-api")]),
    cell("apart", "apart", "사진 스무 장을 보내면서 상품 목록 열기", [step("apart", 0, "사진 서버는 꺼졌는데 상품 목록은 다 떴어요."), step("deploy_apart", 0, "사진 서버를 껐다 켜는 동안에도 그대로예요.")]),
])
