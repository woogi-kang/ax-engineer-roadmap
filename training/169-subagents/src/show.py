from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock, UserMessage


def show(message) -> None:
    """SDK가 주는 메시지를 show_run.py와 같은 모양으로 찍어요. 서브에이전트 안의 일에는 (서브)를 붙여요."""
    sub = "  (서브) " if getattr(message, "parent_tool_use_id", None) else ""
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, ToolUseBlock):
                print(f"{sub}[도구] {block.name} {block.input}")
    elif isinstance(message, UserMessage) and isinstance(message.content, list):
        for block in message.content:
            content = getattr(block, "content", None)
            if content is not None:
                if isinstance(content, list):
                    content = " ".join(part.get("text", "") for part in content)
                print(f"{sub}[결과]", str(content).strip().replace("\n", " / ")[:120])
    elif isinstance(message, ResultMessage):
        print("[답]", (message.result or "").strip())
        print(f"[기록] 모델 호출 {message.num_turns}번")
