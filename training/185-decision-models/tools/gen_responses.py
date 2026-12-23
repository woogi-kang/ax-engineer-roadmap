"""185강의 출력을 실제로 받아요. 결과는 tools/out/185-NN.txt에 담겨요. 실행: python3 tools/gen_responses.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture  # noqa: E402

c = Capture(__file__)
real_sh = c.sh
c.sh = lambda case_id, *a, **k: real_sh(case_id, *a, **k) if not ONLY or case_id in ONLY else None
SRC = str(c.here.parent / "src")
UV = "uv run --no-project --python 3.13 --with ollama==0.6.5 python "
ONLY = sys.argv[1:]
T = "카드가 두 번 결제됐어요. 하나 취소해 주세요."
c.sh("185-01", "ollama show d3:2b")
c.sh("185-02", f"ollama run d3:2b '{T}' --ask '환불이나 취소를 바라나요?'")
c.sh("185-03", f"ollama run d3:2b '{T}' --ask '어느 담당에게 보낼까요?' --choice 배송='배송 상태, 도착 예정일' --choice 교환='다른 물건으로 바꾸기' --choice 결제='결제 오류, 환불'")
c.sh("185-04", f"ollama run d3:2b '{T}' --ask '얼마나 급한가요?' --level '내일 답해도 돼요' --level '오늘 안에 답해요' --level '지금 바로 답해요'")
c.sh("185-05", UV + "classify.py", cwd=SRC)
c.sh("185-06", UV + "threshold.py", cwd=SRC)
c.sh("185-07", UV + "route.py", cwd=SRC)
c.sh("185-08", UV + "photo.py", cwd=SRC)
c.sh("185-09", "ollama run d3:2b '라떼를 한 문장으로 소개해 주세요.'")
c.sh("185-10", "ollama run qwen3:4b-instruct-2507-q4_K_M '안녕하세요' --ask '인사말인가요?'")
c.sh("185-11", f"ollama run d3:2b '바닐라 라떼 원두는 몇 그램 넣어요?' --ask '어느 담당에게 보낼까요?' --choice 배송='배송 상태, 도착 예정일' --choice 교환='다른 물건으로 바꾸기' --choice 결제='결제 오류, 환불'")
c.sh("185-12", f"ollama run d3:2b '바닐라 라떼 원두는 몇 그램 넣어요?' --ask '어느 담당에게 보낼까요?' --choice 배송='배송 상태, 도착 예정일' --choice 교환='다른 물건으로 바꾸기' --choice 결제='결제 오류, 환불' --choice 기타='위 셋에 해당하지 않음'")
c.sh("185-13", "ollama run d3:2b '커피 4,500원 두 잔과 쿠키 3,000원 한 개를 샀어요.' --ask '모두 얼마인가요?' --choice a='10,500원' --choice b='12,000원' --choice c='13,500원' --choice d='15,000원'")
c.sh("185-14", UV + "three.py", cwd=SRC)
c.sh("185-15", UV + """-c "
import ollama
ollama.systemone(model='qwen3:4b-instruct-2507-q4_K_M', state='안녕', questions={'q': {'type': 'noul', 'instructions': '인사말인가요?'}})" 2>&1 | tail -1""")
c.sh("185-16", "ollama pull d3:2b", last=2)
c.sh("185-17", UV + "classify2.py", cwd=SRC)
c.sh("185-18", UV + "holdout.py", cwd=SRC)
