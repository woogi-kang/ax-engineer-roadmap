"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("million", "grown", "주문 100만 건에서 목록 조회하기", [step("many", 0, "관리자의 목록이에요. 주문이 네 건일 때는 7ms였어요."), step("many", 1, "고객 한 명의 목록은 혼자 열면 32ms예요.")]),
    cell("crowd", "crowd", "고객 50명으로 부하 테스트 하기", [step("load_before", 0, "가운데 고객은 응답 시간의 중간값이에요. 내 컴퓨터에서 실행한 서버에만 보내세요.")]),
    cell("scan", "explain", "user_id로 찾는 조회의 실행 계획", [step("scan", 0, "Seq Scan, Rows Removed by Filter, Execution Time을 찾아보세요.")]),
    cell("pkey", "pkey", "기본 키로 찾는 조회의 실행 계획", [step("pkey", 0, "기본 키에는 인덱스가 자동으로 생겨서 Index Scan이 나와요.")]),
    cell("create", "create", "인덱스를 만들고 다시 조회하기", [step("create", 0, "100만 행에 인덱스를 만드는 데 1초도 걸리지 않았어요."), step("index", 0, "같은 조회인데 Bitmap Index Scan이 나오고 Rows Removed가 없어졌어요."), step("load_after", 0, "고객 50명의 중간값이 724ms에서 430ms로 줄었어요.")]),
    cell("done", "done", "대부분의 행이 맞는 조건으로 찾기", [step("status_count", 0, "주문 100만 건 가운데 접수는 34건이에요."), step("done", 0, "인덱스가 있어도 테이블을 처음부터 읽어요. 완료된 주문이 많아서 이 방법이 더 빨라요.")]),
    cell("before", "before", "OFFSET과 번호 조건 비교하기", [step("offset900000", 0, "건너뛸 90만 행도 하나씩 읽어요."), step("before", 0, "같은 스무 건을 기본 키 인덱스에서 바로 찾아요.")]),
    cell("page", "use", "두 건씩 이어서 받기", [step("page_curl", 0, "마지막 주문의 id를 확인해요."), step("page_curl", 1, "그 id를 before에 적으면 다음 두 건이 와요."), step("page_curl", 2, "limit이 100을 넘으면 422가 와요.")]),
    cell("two", "two", "열 두 개를 묶은 인덱스 만들기", [step("newbie_one", 0, "주문이 없는 새 고객은 스무 건을 채우지 못해 100만 행을 모두 읽어요."), step("two_cols", 0), step("two_cols", 1), step("newbie_two", 0, "이 고객의 주문이 인덱스에 없으니 바로 끝나요.")]),
    cell("count", "loop", "요청 하나에 나간 SQL 세기", [step("loop", 1, "for 문에서 상품 이름을 하나씩 조회했을 때예요."), step("joined", 1, "JOIN으로 바꾼 뒤예요.")]),
])
