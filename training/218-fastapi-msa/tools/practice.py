"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step as step_


def step(scene, i=0, note=None, cwd="~/shop-msa/apps/shop-api"):
    return step_(scene, i, note, cwd)


practice(__file__, [
    cell("each", "each", "요청 횟수에 따라 달라지는 조회 시간", [step("join", 0, "분리하기 전이에요. SQL 한 번으로 조회해요."), step("each", 0, "상품이 30개라서 사진 서버에 30번 요청해요."), step("once", 0, "상품 번호를 모아 한 번만 요청해요.")]),
    cell("safe", "safe", "사진 서버를 종료하고 상품 화면 열기", [step("off", 0, "고치기 전에는 사진 서버만 꺼져도 상품 정보까지 볼 수 없어요."), step("safe", 0, "고친 뒤에는 상품 정보가 나오고 photoIds만 비어 있어요.")]),
    cell("orphan", "orphan", "상품을 삭제하고 남은 사진 찾기", [step("orphan", 0, "상품은 삭제됐어요."), step("orphan", 1, "사진 서버에는 삭제한 상품의 사진 두 장이 남아 있어요.", "~/shop-msa/apps/photo-api")]),
    cell("apart", "apart", "사진 20장을 올리면서 상품 목록 요청하기", [step("apart", 0, "사진 서버가 꺼져서 업로드는 모두 실패했지만 상품 목록은 모두 성공했어요."), step("deploy_apart", 0, "사진 서버를 다시 시작하는 동안에도 상품 목록은 실패하지 않아요.")]),
])
