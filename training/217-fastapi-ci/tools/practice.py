"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("leak", "leak", "병합한 코드에서 내 주문 조회하기", [step("leak", 0, "haneul이 주문한 것은 1번 하나예요. 2번과 3번은 다른 사람의 주문이에요.")]),
    cell("early", "ready", "컨테이너를 시작하고 바로 접속하기", [step("early", 0, "컨테이너는 시작됐지만 PostgreSQL은 아직 접속을 받지 못해요.")]),
    cell("up", "up", "새 이미지 실행하기", [step("up", 0, "서버와 작업자 컨테이너가 함께 실행돼요."), step("up", 2, "데이터베이스까지 연결됐어요."), step("up", 3, "첫 화면에 새 버전의 문구가 나와요.")]),
    cell("back", "back", "이전 이미지로 되돌리기", [step("back", 0, "TAG에는 이전 커밋의 번호를 적어요."), step("back", 1, "이전 버전의 문구가 다시 나와요.")]),
])
