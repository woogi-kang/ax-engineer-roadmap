"""반품 접수 재시도와 승인 대조 실습 (AX 엔지니어링 「워크플로우 설계」).

표준 라이브러리만 써요. 네트워크와 실제 주문 시스템을 쓰지 않아요.
1) 응답이 끊긴 뒤 같은 동작 번호(K1)로 다시 보내기
2) 승인 버전과 요청 버전을 함께 확인하는 조건부 UPDATE
3) 승인 시점의 초안을 복사해 두고 발송 직전에 대조하기
"""

import argparse
import sqlite3

GUIDE = "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요."


class OrderSystem:
    """가상의 주문 시스템이에요. remember=False면 동작 번호를 저장하지 않아요."""

    def __init__(self, remember=True):
        self.remember = remember
        self.results = {}
        self.created = []

    def submit(self, key):
        # 같은 동작 번호가 다시 오면 저장해 둔 결과를 그대로 돌려줘요.
        if self.remember and key in self.results:
            return self.results[key], True
        receipt = f"B-{71 + len(self.created)}"
        self.created.append(receipt)
        if self.remember:
            self.results[key] = receipt
        return receipt, False


def retry_demo(remember, new_key):
    system = OrderSystem(remember)
    system.submit("K1")  # 서버는 B-71을 저장했지만 응답이 끊겼어요.
    key = "K2" if new_key else "K1"
    receipt, replayed = system.submit(key)
    print("[재시도]")
    print(f"  {key}로 다시 보냄 → {receipt} (replayed={replayed})")
    print(f"  접수 생성 {len(system.created)}회")
    if len(system.created) == 1:
        print("  통과 · 같은 반품은 한 번만 접수됐어요.")
    else:
        print("  중단 · 같은 반품이 두 번 접수됐어요.")


def version_demo():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE returns (ticket_id TEXT, state TEXT, approved_version INT, request_version INT, action_id TEXT)")
    # R06은 R05와 다른 일이라 동작 번호도 따로 정했어요.
    db.execute("INSERT INTO returns VALUES ('R06', 'APPROVED', 1, 1, 'K3')")
    db.execute("UPDATE returns SET request_version = 2 WHERE ticket_id = 'R06'")  # 승인 뒤 주소가 바뀌었어요.
    # 바뀐 행 수(rowcount)로 실행권을 판정해요. RETURNING을 지원하지 않는 오래된 SQLite에서도 돌아가요.
    cur = db.execute(
        "UPDATE returns SET state = 'IN_PROGRESS' "
        "WHERE ticket_id = 'R06' AND state = 'APPROVED' "
        "AND approved_version = 1 AND request_version = 1"
    )
    print("[승인 버전]")
    print(f"  버전 1 승인으로 실행 → {cur.rowcount}행")


def check(draft, approved, sent):
    if draft["kind"] != "안내" or not draft["text"].strip():
        return "담당자 검토"
    if approved is None or draft != approved:
        return "승인 필요"
    if draft["ticket"] in sent:
        return "이미 발송"
    return "발송 조건 충족"


def snapshot_demo():
    draft = {"ticket": "R08", "recipient": "고객 가", "revision": 1, "kind": "안내", "text": GUIDE}
    approved = draft.copy()  # 승인 시점의 값을 따로 저장해요.
    print("[승인 기록 대조]")
    print(" ", check(draft, approved, set()))
    print(" ", check(draft, approved, {"R08"}))
    draft.update(revision=2, text="반품을 접수했어요.")
    print(" ", check(draft, approved, set()))


def main():
    parser = argparse.ArgumentParser(description="재시도와 승인 대조 결과를 확인해요.")
    parser.add_argument("--new-key", action="store_true", help="응답이 끊긴 뒤 새 번호 K2로 다시 보내요")
    parser.add_argument("--no-store", action="store_true", help="주문 시스템이 동작 번호를 저장하지 않아요")
    args = parser.parse_args()
    retry_demo(not args.no_store, args.new_key)
    version_demo()
    snapshot_demo()


if __name__ == "__main__":
    main()
