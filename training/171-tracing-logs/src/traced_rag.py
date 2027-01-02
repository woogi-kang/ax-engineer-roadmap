import json
import time
import uuid

import ollama
import psycopg
from opentelemetry import trace
from pgvector import Vector
from pgvector.psycopg import register_vector
from pydantic import ValidationError

from rag import MODEL, NOT_FOUND, Answer, build_prompt, check
from search import DSN, EMBED_MODEL
from telemetry import show_trace, tracer

LOG_FILE = "requests.jsonl"


def answer(conn, question: str, model: str = MODEL) -> dict:
    """RAG 5강의 answer()를 단계마다 구간으로 나눠 시간을 재요."""
    request_id = uuid.uuid4().hex[:8]
    record = {"request_id": request_id, "question_chars": len(question), "model": model}  # 질문 글자는 남기지 않아요
    start = time.perf_counter()
    with tracer.start_as_current_span("rag.answer") as root:
        root.set_attribute("request.id", request_id)
        try:
            with tracer.start_as_current_span("embed"):
                vector = ollama.embed(model=EMBED_MODEL, input=question).embeddings[0]
            with tracer.start_as_current_span("db.search") as span:
                rows = conn.execute(
                    "SELECT source, no, content, embedding <=> %s AS distance FROM chunks ORDER BY distance LIMIT 3",
                    (Vector(vector),),
                ).fetchall()
                span.set_attribute("rows", len(rows))
            with tracer.start_as_current_span("llm.generate") as span:
                response = ollama.chat(
                    model=model,
                    messages=[{"role": "user", "content": build_prompt(question, rows)}],
                    format=Answer.model_json_schema(),
                    options={"temperature": 0, "seed": 7, "num_predict": 500},
                )
                span.set_attribute("tokens.input", response.prompt_eval_count)
                span.set_attribute("tokens.output", response.eval_count)
            with tracer.start_as_current_span("validate") as span:
                if response.done_reason == "length":  # 같은 글자를 되풀이하면 500토큰에서 잘려요
                    result, problems = Answer(answer=NOT_FOUND, sources=[]), ["답이 끝나지 않아 500토큰에서 잘랐어요"]
                else:
                    result = parse(response.message.content)
                    problems = check(result, [f"{source}#{no}" for source, no, _, _ in rows])
                span.set_attribute("problems", len(problems))
            record.update(status="ok", sources=result.sources, problems=problems,
                          tokens_in=response.prompt_eval_count, tokens_out=response.eval_count)
        except Exception as error:  # 실패해도 기록은 남겨요
            root.record_exception(error)
            root.set_status(trace.Status(trace.StatusCode.ERROR, type(error).__name__))
            record.update(status="error", error=f"{type(error).__name__}: {str(error)[:80]}")
        record["latency_ms"] = round((time.perf_counter() - start) * 1000)
        record["trace_id"] = format(root.get_span_context().trace_id, "032x")[:12]
        trace_id = root.get_span_context().trace_id

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    show_trace(trace_id)
    return record


def parse(text: str) -> Answer:
    """모델의 답을 읽어요. 깨진 답이면 답 글자를 뺀 오류로 바꿔요."""
    try:
        return Answer.model_validate_json(text)
    except ValidationError as error:
        raise ValueError(f"답이 약속한 모양이 아니에요 ({error.errors()[0]['type']})") from None


if __name__ == "__main__":
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        for question in ["송장 번호는 어디서 봐요?", "선물 포장도 해 주나요?"]:
            print(f"== {question}")
            print(json.dumps(answer(conn, question), ensure_ascii=False))
            print()
        print("== 받지 않은 모델로 보낸 요청")
        print(json.dumps(answer(conn, "생일인 달에 할인이 있나요?", model="qwen3:14b"), ensure_ascii=False))
