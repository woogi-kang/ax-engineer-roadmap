"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("million", "grown", "주문 100만 건에서 목록 열기", [step("many", 0, "사장님의 목록이에요. 줄이 네 개일 때는 7ms였어요."), step("many", 1, "손님 한 명의 목록은 혼자 열면 빨라 보여요.")]),
    cell("crowd", "crowd", "손님 50명 보내기", [step("load_before", 0, "내 컴퓨터에서 켠 서버에만 해요. 가운데 손님이 기다린 시간을 봐요.")]),
    cell("scan", "explain", "어떻게 찾았는지 묻기", [step("scan", 0, "Seq Scan, Rows Removed by Filter, Execution Time을 찾아요.")]),
    cell("pkey", "pkey", "번호로 찾을 때 묻기", [step("pkey", 0, "기본 키에는 인덱스가 저절로 생겨요.")]),
    cell("create", "create", "인덱스 만들고 다시 묻기", [step("create", 0, "만드는 데 1초도 안 걸려요."), step("index", 0, "같은 조회인데 Index라는 말이 보여요."), step("load_after", 0, "손님 50명을 다시 보냈어요.")]),
    cell("done", "done", "흔한 값 찾기", [step("status_count", 0, "거의 모든 주문이 완료예요."), step("done", 0, "인덱스가 있어도 표를 처음부터 읽어요. 이쪽이 더 빨라서예요.")]),
    cell("before", "before", "OFFSET과 before 견주기", [step("offset900000", 0, "90만 줄을 세면서 버려요."), step("before", 0, "같은 자리를 번호로 바로 찾아요.")]),
    cell("page", "use", "두 건씩 이어 받기", [step("page_curl", 0, "마지막 번호를 기억해요."), step("page_curl", 1, "그 번호를 before에 적었어요."), step("page_curl", 2, "너무 많이 달라고 하면 422예요.")]),
    cell("two", "two", "두 칸을 묶은 인덱스", [step("newbie_one", 0, "주문이 없는 새 손님이 가장 느려요."), step("two_cols", 0), step("two_cols", 1), step("newbie_two", 0, "자리가 비어 있으니 바로 끝나요.")]),
    cell("count", "loop", "요청 한 번에 나간 SQL 세기", [step("loop", 1, "for로 메뉴 이름을 물을 때예요."), step("joined", 1, "JOIN으로 바꾼 뒤예요.")]),
])
