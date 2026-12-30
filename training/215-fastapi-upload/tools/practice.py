"""Writes practice.json from tools/out/res.json. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import cell, practice, step

practice(__file__, [
    cell("samples", "json", "연습용 사진 만들기", [step("add", 0, "사진을 열고 줄일 때 쓸 Pillow를 추가해요."), step("samples", 0, "정상 사진 한 장과 잘못된 파일 세 개가 생겨요.")]),
    cell("first", "first", "사진 한 장 올리기", [step("first", 0, "-F는 폼으로 보내는 옵션이고, @ 뒤에는 보낼 파일의 경로를 적어요. BOSS 변수에는 관리자 토큰을 저장해 뒀어요.")]),
    cell("evil", "evil", "파일 이름을 ../로 바꿔 보내기", [step("evil", 0, "이름은 꼭 ../hello.txt로만 적으세요."), step("evil", 2, "files 폴더 밖에 저장됐어요.")]),
    cell("bad", "open", "잘못된 파일 세 개 올리기", [step("refused", 0, "확장자만 png인 텍스트 파일이에요."), step("refused", 2, "절반만 있는 사진이에요."), step("refused", 1, "파일은 17KB인데 1억 4,400만 화소예요.")]),
    cell("big", "limit", "토큰 없이 300MB 보내기", [step("big_before", 0, "401로 거절됐지만 300MB를 모두 보냈어요."), step("big_after", 0, "max_body_size를 추가하고 서버를 다시 실행한 뒤의 결과예요.")]),
    cell("table", "sql", "photos 테이블 추가하기", [step("table", 0, "이미 있던 테이블과 주문은 바뀌지 않아요.")]),
    cell("good", "seen", "올린 사진 확인하기", [step("good", 0, "응답에 사진 번호가 있어요."), step("good", 2, "1번 상품에 등록된 사진 목록이에요."), step("good", 3, "작게 줄인 WebP 사진을 받아요.")]),
    cell("sweep", "sweep", "상품을 삭제한 뒤 남은 파일 지우기", [step("product", 1, "사진을 올린 5번 상품을 삭제해요. 응답 본문은 비어 있어요."), step("product", 2, "사진 파일은 그대로 남아 있어요."), step("product", 3, "0을 붙이면 방금 만든 파일도 지워요. 실제로 쓸 때는 0을 빼요.")]),
    cell("nginx", "nginx", "nginx를 거쳐 올리기", [step("nginx_small", 0, "nginx는 기본으로 1MB까지만 받아요."), step("nginx_big", 0, "nginx.conf에 client_max_body_size 10m을 추가한 뒤의 결과예요.")]),
])
