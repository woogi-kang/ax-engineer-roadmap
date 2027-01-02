from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult


class MemoryExporter(SpanExporter):
    """끝난 구간(span)을 목록에 모아요. 아래 show_trace()가 이 목록을 읽어서 출력해요."""

    def __init__(self) -> None:
        self.spans = []

    def export(self, spans) -> SpanExportResult:
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS


exporter = MemoryExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("shop-rag")


def show_trace(trace_id: int) -> None:
    """한 요청의 구간들을 시작한 순서대로, 부모 아래에 들여 써서 출력해요."""
    spans = sorted([s for s in exporter.spans if s.context.trace_id == trace_id], key=lambda s: s.start_time)
    depth = {}
    for span in spans:
        parent = span.parent.span_id if span.parent else None
        depth[span.context.span_id] = depth.get(parent, -1) + 1
        ms = (span.end_time - span.start_time) / 1_000_000
        attrs = ", ".join(f"{key}={value}" for key, value in span.attributes.items())
        status = "" if span.status.is_ok else f"  [오류] {span.status.description}"
        print("  " * depth[span.context.span_id] + f"{span.name} {ms:,.0f}ms  {attrs}{status}")
