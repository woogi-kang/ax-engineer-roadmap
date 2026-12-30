"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("leak", "leak", "병합한 코드로 내 주문 보기", [step("leak", 0, "haneul이 시킨 것은 1번 하나예요.")]),
    cell("early", "ready", "켜자마자 물어보기", [step("early", 0, "컨테이너는 떴는데 안은 아직 준비 중이에요.")]),
    cell("up", "up", "새 이미지 켜기", [step("up", 0, "서버와 작업자가 함께 켜져요."), step("up", 2, "데이터베이스까지 닿았어요."), step("up", 3, "새 판의 글자예요.")]),
    cell("back", "back", "앞의 이미지로 되돌리기", [step("back", 0, "번호는 커밋 번호예요."), step("back", 1, "앞 판의 글자가 돌아왔어요.")]),
])
