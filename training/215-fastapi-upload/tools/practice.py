"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("samples", "json", "연습용 사진 만들기", [step("add", 0, "사진을 여는 Pillow를 더해요."), step("samples", 0, "진짜처럼 큰 사진 하나와 이상한 파일 셋이에요.")]),
    cell("first", "first", "사진 한 장 올리기", [step("first", 0, "-F는 폼으로, @는 파일을 읽어서 보내라는 뜻이에요. BOSS에는 관리자 토큰이 들어 있어요.")]),
    cell("evil", "evil", "이름에 ../ 적어 보내기", [step("evil", 0, "이름은 꼭 ../hello.txt로만 해요."), step("evil", 2, "files 폴더 밖에 생겼어요.")]),
    cell("bad", "open", "사진이 아닌 것 올리기", [step("refused", 0, "글자 파일이에요."), step("refused", 2, "반만 남은 사진이에요."), step("refused", 1, "17KB인데 1억 4,400만 화소예요.")]),
    cell("big", "limit", "토큰 없이 300MB 보내기", [step("big_before", 0, "401인데 300MB를 다 보냈어요."), step("big_after", 0, "max_body_size를 적고 서버를 다시 켠 뒤예요.")]),
    cell("table", "sql", "사진 표 더하기", [step("table", 0, "이미 있는 표와 주문은 그대로예요.")]),
    cell("good", "seen", "올린 사진 확인하기", [step("good", 0, "사진 번호가 돌아와요."), step("good", 2, "1번 상품의 사진 목록이에요."), step("good", 3, "작아진 WebP가 와요.")]),
    cell("sweep", "sweep", "상품을 지우고 남은 파일 치우기", [step("product", 1, "사진이 있는 상품을 지워요. 답은 비어 있어요."), step("product", 2, "파일은 그대로 남아 있어요."), step("product", 3, "0은 방금 만든 파일도 치우라는 뜻이에요. 실제로는 빼고 써요.")]),
    cell("nginx", "nginx", "nginx를 거쳐 올리기", [step("nginx_small", 0, "nginx는 처음부터 1MB까지만 받아요."), step("nginx_big", 0, "client_max_body_size 10m을 적은 뒤예요.")]),
])
