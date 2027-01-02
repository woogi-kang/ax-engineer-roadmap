from pathlib import Path

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
CARD = Path(__file__).with_name("manager_card.md").read_text(encoding="utf-8")
LOG = Path("interview.md")  # 묻고 답한 대화를 여기에 남겨요


def ask(history: list[dict], question: str) -> str:
    history.append({"role": "user", "content": question})
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": CARD}] + history,
        options={"temperature": 0.3, "seed": 7, "num_ctx": 8192, "num_predict": 200},
    )
    answer = response.message.content.strip()
    history.append({"role": "assistant", "content": answer})
    return answer


def main():
    print("단체 주문 담당 이수진 님이 왔어요. 빈 줄에서 Enter를 치면 끝나요.")
    history = []
    while True:
        question = input("나: ").strip()
        if question == "":
            break
        answer = ask(history, question)
        print(f"담당자: {answer}")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"나: {question}\n담당자: {answer}\n\n")
    print(f"{len(history) // 2}번 물었어요. 대화는 {LOG}에 있어요.")


if __name__ == "__main__":
    main()
