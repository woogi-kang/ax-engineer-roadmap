import json
from pathlib import Path

from langchain_core.tracers.base import BaseTracer


class LocalTracer(BaseTracer):
    """LangSmith가 화면에 보여 주는 실행 기록을 내 컴퓨터에 모아요."""

    def __init__(self, anonymizer=None) -> None:
        super().__init__()
        self.traces = []
        self.anonymizer = anonymizer

    def _persist_run(self, run) -> None:  # 맨 바깥 실행 하나가 끝날 때마다 호출돼요.
        self.traces.append(run)


def tokens(run) -> str:
    message = run.outputs["generations"][0][0]["message"]["kwargs"]
    usage = message.get("usage_metadata", {})
    return f" 토큰 {usage.get('input_tokens')}+{usage.get('output_tokens')}"


def show(run, depth: int = 0) -> None:
    ms = (run.end_time - run.start_time).total_seconds() * 1000
    extra = tokens(run) if run.run_type == "llm" else ""
    print("  " * depth + f"{run.name} [{run.run_type}] {ms:.0f}ms{extra}")
    for child in run.child_runs:
        show(child, depth + 1)


def save(tracer: LocalTracer, path: Path) -> None:
    """실행 기록을 한 줄에 하나씩 JSON으로 저장해요. 가리기 함수가 있으면 먼저 가려요."""
    rows = []
    for root in tracer.traces:
        todo = [root]
        while todo:
            run = todo.pop(0)
            row = {"name": run.name, "type": run.run_type, "inputs": run.inputs, "outputs": run.outputs}
            if tracer.anonymizer:
                row = tracer.anonymizer(row)
            rows.append(json.dumps(row, ensure_ascii=False, default=str))
            todo.extend(run.child_runs)
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
