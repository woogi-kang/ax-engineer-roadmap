"use client";

import { useState } from "react";
import styles from "./AgentFrameworks.module.css";

// 프레임워크 칸은 LangChain·LangGraph·LangSmith 공식 문서(확인일 2026-12-19)에 적힌 기능만 썼어요.
type Feature = { id: string; label: string; direct: string; framework: string; tool: "LangChain" | "LangGraph" | "LangSmith" | "직접"; own?: boolean };

const features: Feature[] = [
  { id: "loop", label: "도구 호출 루프", tool: "LangChain",
    direct: "while 루프 30줄 남짓. 보낸 프롬프트와 응답이 모두 보여요.",
    framework: "create_agent가 루프를 돌려요. 모델 호출 횟수는 ModelCallLimitMiddleware, 도구 실행 횟수는 ToolCallLimitMiddleware로 제한해요." },
  { id: "swap", label: "공급사를 바꿔 가며 비교", tool: "LangChain",
    direct: "공급사마다 tool_use와 function_call 형식을 따로 맞춰요.",
    framework: "같은 코드에서 모델 이름만 바꿔요. 다만 공급사 전용 기능은 문서마다 지원 여부를 확인해요." },
  { id: "short", label: "대화 기록을 이어 붙이기 (단기 메모리)", tool: "LangGraph",
    direct: "대화마다 messages를 DB에 저장하고 길어지면 직접 잘라요.",
    framework: "체크포인터가 thread_id마다 저장해요. 긴 대화는 trim_messages나 SummarizationMiddleware로 줄여요." },
  { id: "pause", label: "승인에서 멈췄다가 며칠 뒤 이어 가기", tool: "LangGraph",
    direct: "「워크플로우 설계」처럼 상태 테이블과 재개 함수를 짜요.",
    framework: "interrupt()로 멈추고 Command(resume=...)로 이어 가요. 재개하면 노드가 처음부터 다시 돌아요." },
  { id: "durable", label: "서버가 다시 시작돼도 진행 상태 유지", tool: "LangGraph",
    direct: "상태를 SQLite나 PostgreSQL에 쓰고 복구 함수를 짜요.",
    framework: "PostgresSaver 같은 영속 체크포인터를 붙여요. InMemorySaver는 재시작하면 사라져요." },
  { id: "long", label: "사용자별로 오래 기억하기 (장기 메모리)", tool: "LangGraph",
    direct: "별도 테이블에 저장·검색·삭제 기능을 짜요.",
    framework: "Store에 네임스페이스와 키로 저장하고 검색해요. 출처·정정·삭제 규칙은 직접 정해요." },
  { id: "trace", label: "단계별 추적과 평가셋 실험", tool: "LangSmith",
    direct: "OpenTelemetry로 처리 단계(span)를 남기고 평가 스크립트를 따로 돌려요.",
    framework: "LANGSMITH_TRACING으로 추적하고 client.evaluate()로 실험을 비교해요. LangChain 없이도 써요." },
  { id: "idem", label: "같은 접수를 두 번 보내지 않기", tool: "직접", own: true,
    direct: "멱등성 키 K1과 서버 쪽 중복 검사를 짜요.",
    framework: "프레임워크가 해 주지 않아요. 직접 짠 것을 그대로 써요." },
  { id: "auth", label: "다른 고객 주문 막기", tool: "직접", own: true,
    direct: "도구 서버가 호출자와 주문 주인을 대조해요.",
    framework: "프레임워크가 해 주지 않아요. 고객 번호는 도구 인자 대신 런타임 맥락으로 넘겨 모델에게 숨겨요." },
];

export default function AgentFrameworks() {
  const [on, setOn] = useState<Set<string>>(new Set(["loop", "pause", "idem"]));
  const toggle = (id: string) => {
    const next = new Set(on);
    if (next.has(id)) next.delete(id); else next.add(id);
    setOn(next);
  };
  const picked = features.filter((f) => on.has(f.id));
  const tools = new Set(picked.map((f) => f.tool).filter((t) => t !== "직접"));
  const own = picked.filter((f) => f.own).length;
  const needsGraph = picked.some((f) => f.tool === "LangGraph");
  const onlyLoop = on.has("loop") && picked.every((f) => f.id === "loop" || f.own);
  const onlyOwn = picked.every((f) => f.own);
  const onlyTrace = on.has("trace") && picked.every((f) => f.id === "trace" || f.own);

  let verdict: string;
  if (picked.length === 0) verdict = "기능을 하나 이상 골라 보세요.";
  else if (onlyOwn) verdict = "고른 기능은 모두 프레임워크가 해 주지 않는 일이에요. 어느 방식을 고르든 직접 짜요. 도구 호출 루프나 상태 저장이 필요한지부터 더 골라 보세요.";
  else if (onlyLoop) verdict = "도구 호출 루프만 필요해요. 직접 API로 짜도 코드가 짧고, 모델에 무엇이 들어갔는지 모두 보여요.";
  else if (needsGraph) verdict = "멈췄다 이어 가기나 상태 저장이 필요해요. LangGraph의 체크포인터와 interrupt가 맞는 자리예요. 「워크플로우 설계」처럼 상태 테이블을 직접 둬도 돼요."
    + (own ? " 어느 쪽이든 위 표에서 ‘어느 쪽이든 직접’이라고 적힌 줄은 남아요." : "");
  else if (onlyTrace) verdict = "추적과 평가만 필요해요. 직접 짠 코드에 LangSmith를 붙이거나 OpenTelemetry로 남기면 돼요. 루프를 LangChain으로 옮기지 않아도 돼요.";
  else if (on.has("swap")) verdict = "같은 코드로 여러 모델을 비교하는 일이 중심이에요. LangChain이 공급사마다 다른 메시지 형식을 맞춰 줘요. 두 곳만 비교한다면 직접 API로 형식을 맞춰도 돼요.";
  else verdict = "도구 호출 루프와 추적이 필요해요. 직접 짠 루프에 LangSmith나 OpenTelemetry를 붙여도 되고, LangChain으로 옮겨도 돼요.";

  return (
    <div className={styles.visual}>
      <span className={styles.caption} id="af-features">우리 업무에 필요한 기능</span>
      <div className={styles.buttons} role="group" aria-labelledby="af-features">
        {features.map((f) => (
          <button type="button" key={f.id} aria-pressed={on.has(f.id)} onClick={() => toggle(f.id)}>{f.label}</button>
        ))}
      </div>

      <div className={styles.table} role="table" aria-label="직접 짤 때와 프레임워크를 쓸 때">
        <div className={styles.head} role="row">
          <span role="columnheader">기능</span>
          <span role="columnheader">직접 API로 짤 때</span>
          <span role="columnheader">프레임워크를 쓸 때</span>
        </div>
        {picked.map((f) => (
          <div className={styles.row} role="row" key={f.id} data-own={f.own ?? false}>
            <span role="cell"><strong>{f.label}</strong><em>{f.tool === "직접" ? "어느 쪽이든 직접" : f.tool}</em></span>
            <span role="cell">{f.direct}</span>
            <span role="cell">{f.framework}</span>
          </div>
        ))}
      </div>

      <div className={styles.outcome} role="status" aria-atomic="true">
        <strong>고른 기능 {picked.length}개 · 쓰게 될 도구 {tools.size ? [...tools].join(", ") : "없음"} · 어느 쪽이든 직접 짜는 것 {own}개</strong>
        <p>{verdict}</p>
      </div>

      <small className={styles.foot}>
        프레임워크를 쓰면 의존성 버전도 같이 관리해요. LangChain 1.0(PyPI 2025-10-17)에서 에이전트 생성 함수가 create_agent로 바뀌고 예전 체인은 langchain-classic으로 옮겨졌어요. 어느 쪽이 낫다는 판정이 아니라 각 방식에서 짤 것을 나눠 보는 도해예요.
      </small>
    </div>
  );
}
