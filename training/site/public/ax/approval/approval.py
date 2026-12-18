"""반품 접수 승인과 재시도 실습 (AX 엔지니어링 08강).

승인 기록 대조와 같은 동작 번호(K1) 재시도를 표준 라이브러리만으로 확인해요.
네트워크를 사용하지 않아요.
"""

import argparse

GUIDE = "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요."


def check(draft, approved, sent):
    if draft["kind"] != "안내" or not draft["text"].strip():
        return "담당자 검토"
    if approved is None or draft != approved:
        return "승인 필요"
    if draft["ticket"] in sent:
        return "이미 발송"
    return "발송 조건 충족"


class OrderSystem:
    """가상의 주문 시스템이에요. remember=False면 동작 번호를 저장하지 않아요."""

    def __init__(self, remember=True):
        self.remember = remember
        self.results = {}
        self.created = 0

    def submit(self, key, ticket):
        # 같은 동작 번호가 다시 오면 저장해 둔 결과를 그대로 돌려줘요.
        if self.remember and key in self.results:
            return self.results[key], True
        self.created += 1
        receipt = "B-71" if self.created == 1 else "B-71과 다른 새 접수"
        if self.remember:
            self.results[key] = receipt
        return receipt, False


def approval_demo():
    draft = {
        "ticket": "R08", "recipient": "고객 가", "revision": 1,
        "kind": "안내", "text": GUIDE,
    }
    approved = draft.copy()
    print("[승인 기록 대조]")
    print(" ", check(draft, approved, set()))
    print(" ", check(draft, approved, {"R08"}))
    draft.update(revision=2, text="반품을 접수했어요.")
    print(" ", check(draft, approved, set()))


def retry_demo(remember, new_key):
    system = OrderSystem(remember)
    system.submit("K1", "R05")  # 서버는 B-71을 커밋했지만 응답이 끊겼어요.
    retry_key = "새 번호" if new_key else "K1"
    receipt, replayed = system.submit(retry_key, "R05")
    label = "새 번호" if new_key else "같은 K1"
    print("[재시도]")
    print(f"  {label}로 다시 보냄 → {receipt} (replayed={replayed})")
    print(f"  접수 생성 호출 {system.created}회")
    if system.created == 1:
        print("  통과 · 같은 반품은 한 번만 접수됐어요.")
    else:
        print("  중단 · 같은 반품이 두 번 접수됐어요.")


def main():
    parser = argparse.ArgumentParser(description="승인 기록 대조와 재시도 결과를 확인해요.")
    parser.add_argument("--new-key", action="store_true", help="응답이 끊긴 뒤 새 번호로 다시 보내요")
    parser.add_argument("--no-store", action="store_true", help="주문 시스템이 동작 번호를 저장하지 않아요")
    args = parser.parse_args()
    approval_demo()
    retry_demo(not args.no_store, args.new_key)


if __name__ == "__main__":
    main()
