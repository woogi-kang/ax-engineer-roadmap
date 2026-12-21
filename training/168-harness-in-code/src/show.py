from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock, UserMessage


def show(message) -> None:
    """SDK가 주는 메시지를 166강 show_run.py와 같은 모양으로 찍어요."""
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, ToolUseBlock):
                print(f"[도구] {block.name} {block.input}")
    elif isinstance(message, UserMessage) and isinstance(message.content, list):
        for block in message.content:
            content = getattr(block, "content", None)
            if content is not None:
                if isinstance(content, list):
                    content = " ".join(part.get("text", "") for part in content)
                print("[결과]", str(content).strip().replace("\n", " / ")[:120])
    elif isinstance(message, ResultMessage):
        print("[답]", (message.result or "").strip())
        print(f"[기록] 모델 호출 {message.num_turns}번")
