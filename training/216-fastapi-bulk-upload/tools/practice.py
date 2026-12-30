"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("bad", "onebad", "이상한 파일 하나 섞어 보내기", [step("one_bad", 0, "멀쩡한 열 장도 함께 실패해요."), step("one_bad", 2, "표는 비었는데 파일은 남았어요.")]),
    cell("each", "each", "파일마다 결과 받기", [step("each", 0, "note.png만 오류예요.")]),
    cell("compare", "threads", "세 가지 방법으로 줄여 보기", [step("compare", 0, "코어가 적으면 덜 빨라져요.")]),
    cell("howmany", "howmany", "한꺼번에 보내는 수 바꾸기", [step("together1", 0, "한 장씩 차례로 보내요."), step("together4", 0, "네 장씩이면 빨라져요."), step("together20", 0, "스무 장을 한꺼번에 보내도 거의 그대로예요.")]),
    cell("status", "status", "상태 칸 더하기", [step("status", 0, "있던 사진은 모두 완료가 돼요.")]),
    cell("worker", "workline", "작업자를 켜고 섞어 보내기", [step("accept", 1, "작업자를 켜기 전이에요."), step("ready", 0, "작업자를 켠 뒤예요."), step("mixed", 0, "글자 파일은 바로 400, 반쪽 사진은 나중에 실패예요.")]),
    cell("workers", "workers", "작업자를 늘려 다시 재기", [step("workers1", 0, "작업자 하나일 때예요."), step("workers4", 0, "a, b, c, d 넷을 켰을 때예요.")]),
])
