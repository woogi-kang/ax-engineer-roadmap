"""164강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.
LangSmith 계정은 쓰지 않아요. 모두 내 컴퓨터의 LocalTracer와 평가 함수로 받아요.

이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py

결과는 tools/out/164-07.txt~164-10.txt에 저장돼요. 164-05, 164-06은 LangSmith 계정이 있어야 하는 README 칸이라 비워 둬요.

- 164-07 실행 기록 안의 모델 호출(llm) 실행 하나에 남는 정보 (좋은 리뷰, 모델 1번)
- 164-08 분류 프롬프트에 섞임 예시 한 줄을 더한 뒤 같은 데이터셋으로 분류만 다시 채점 (모델 8번)
- 164-09 가리지 않은 예약 문의 기록에서 전화번호가 남은 자리 (모델 1번)
- 164-10 평가 함수가 찾는 키가 출력에 없을 때 (모델 없이)
"""

import json
import sys
import traceback
from pathlib import Path
from typing import Literal

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))

from langchain.chat_models import init_chat_model  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from dataset import DATASET  # noqa: E402
from evaluators import label_match, polite_reply  # noqa: E402
from tracing import LocalTracer, save as save_trace  # noqa: E402

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)


def need(case_id: str) -> bool:
    if (OUT / f"{case_id}.txt").exists():
        print("있어서 건너뛰어요", case_id)
        return False
    return True


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def walk(value, path=""):
    """딕셔너리와 목록 안쪽의 글자를 (경로, 글자)로 모두 꺼내요."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(value, str):
        yield path, value


# 164-07: 모델 호출 실행 하나
if need("164-07"):
    from review_graph import graph

    tracer = LocalTracer()
    graph.invoke({"review": "직원분이 친절해요!"}, {"callbacks": [tracer]})
    todo, llm = [tracer.traces[0]], None
    while todo:
        run = todo.pop(0)
        if run.run_type == "llm":
            llm = run
            break
        todo.extend(run.child_runs)
    message = llm.outputs["generations"][0][0]["message"]["kwargs"]
    lines = [f"name: {llm.name}", f"run_type: {llm.run_type}",
             f"걸린 시간: {(llm.end_time - llm.start_time).total_seconds() * 1000:.0f}ms",
             f"inputs: {json.dumps(llm.inputs, ensure_ascii=False)}",
             f"outputs 글자: {llm.outputs['generations'][0][0]['text']}",
             f"usage_metadata: {message.get('usage_metadata')}"]
    save("164-07", "\n".join(lines))


# 164-08: 섞임 예시를 더한 분류 프롬프트로 다시 채점 (분류만)
class Label(BaseModel):
    label: Literal["좋음", "나쁨", "섞임"]


classifier = model.with_structured_output(Label)


def prompt_v2(review: str) -> str:
    return (
        "카페 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\n"
        "예: 빵은 맛있는데 직원이 불친절해요. → 섞임\n\n"
        f"<review>\n{review}\n</review>"
    )


if need("164-08"):
    # 여덟 개를 한 번에 보내요(2강의 batch). 같은 모델 서버를 여러 사람이 쓸 때 기다리는 시간을 줄여요.
    results = classifier.batch([prompt_v2(ex["inputs"]["review"]) for ex in DATASET], {"max_concurrency": 8})
    lines, score = [], 0
    for example, result in zip(DATASET, results):
        outputs = {"label": result.label}
        match = label_match(outputs, example["outputs"])
        score += match
        lines.append(f"{'O' if match else 'X'}  {example['inputs']['review']}  → {outputs['label']}")
    lines += ["", f"label_match: {score}/{len(DATASET)}"]
    save("164-08", "\n".join(lines))

# 164-09: 가리지 않은 기록에서 전화번호가 남은 자리
if need("164-09"):
    tracer = LocalTracer()
    model.invoke([
        {"role": "system", "content": "당신은 '우리 카페'의 예약 도우미예요. 해요체로 한 문장만 답해요."},
        {"role": "user", "content": "내일 오후 2시에 케이크 하나 예약하고 싶어요. 010-1234-5678로 연락 주세요."},
    ], {"callbacks": [tracer]})
    path = HERE / "traces_plain_extra.jsonl"
    save_trace(tracer, path)
    lines = []
    for row in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(row)
        for where, text in walk({"inputs": row["inputs"], "outputs": row["outputs"]}):
            if "010-1234-5678" in text:
                lines.append(f"{where}: {text}")
    path.unlink()
    save("164-09", "\n".join(lines))

# 164-10: 평가 함수가 찾는 키가 없을 때
if need("164-10"):
    try:
        polite_reply({"label": "좋음"})
    except Exception as error:  # noqa: BLE001
        save("164-10", "".join(traceback.format_exception_only(type(error), error)).strip())
