"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("bad", "onebad", "사진 열 장에 텍스트 파일 하나 섞어 보내기", [step("one_bad", 0, "정상인 사진 열 장도 저장되지 않아요."), step("one_bad", 2, "테이블은 비어 있는데 파일은 열 개가 남았어요.")]),
    cell("each", "each", "파일마다 결과 받기", [step("each", 0, "열 장은 저장되고 note.png에만 오류가 나와요.")]),
    cell("compare", "threads", "세 가지 방법으로 크기 줄이기", [step("compare", 0, "코어가 네 개보다 적으면 이만큼 빨라지지 않아요.")]),
    cell("howmany", "howmany", "동시에 보내는 수 바꾸기", [step("together1", 0, "한 장의 응답을 받은 뒤 다음 장을 보내요."), step("together4", 0, "동시에 네 장까지 보내요."), step("together20", 0, "스무 장을 동시에 보내도 네 장일 때와 비슷해요.")]),
    cell("status", "status", "status 열 추가하기", [step("status", 0, "이미 저장된 사진의 상태는 모두 완료가 돼요.")]),
    cell("worker", "workline", "작업자를 실행하고 파일 섞어 보내기", [step("accept", 1, "작업자를 실행하기 전이라 줄이는 중으로 나와요."), step("ready", 0, "작업자를 실행하고 다시 조회하면 완료로 나와요."), step("mixed", 0, "텍스트 파일은 바로 400으로 거절되고, 뒷부분이 잘린 사진은 접수된 뒤 실패로 바뀌어요.")]),
    cell("workers", "workers", "작업자 수를 바꿔 다시 재기", [step("workers1", 0, "작업자가 하나일 때예요."), step("workers4", 0, "a, b, c, d 네 개를 실행했을 때예요.")]),
])
