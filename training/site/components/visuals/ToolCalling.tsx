"use client";

import { useState } from "react";
import styles from "./ToolCalling.module.css";

// 반품·수거 데이터는 labs/07-agents-and-mcp/solution/mcp_server.py의 가상 데이터에서 가져왔어요.
// 메시지 모양은 Anthropic 도구 사용 문서와 OpenAI 함수 호출 문서(확인일 2026-12-19)를 따랐고, id 값은 설명용이에요.
type Provider = "anthropic" | "openai";
type Who = "user" | "model" | "app";
type Step = { who: Who; text: string; anthropic: string; openai: string; model?: boolean; tool?: number; error?: boolean };

const j = (v: unknown) => JSON.stringify(v, null, 2);
const s = (v: unknown) => JSON.stringify(v);

const RETURNS = [{ return_id: "C", order_id: "O-22", item: "네이비 니트", status: "수거 예정" }];
const PICKUP = { return_id: "C", order_id: "O-22", carrier: "CJ대한통운", scheduled_date: "2026-07-04", window: "오후 1시~4시" };
const FEE = { topic: "shipping_fee", summary: "단순 변심 반품 시 편도 배송비 3,000원이 환불 금액에서 차감됩니다." };
const PACK = { topic: "packaging", summary: "상품 택을 유지한 상태로 원래 포장 또는 안전 박스에 담아 주세요." };

const ask = (q: string): Step => ({
  who: "user", text: q,
  anthropic: j({ role: "user", content: q }),
  openai: j({ role: "user", content: q }),
});

const call = (text: string, id: string, name: string, input: object): Step => ({
  who: "model", model: true, text,
  anthropic: j({ stop_reason: "tool_use", content: [{ type: "tool_use", id: `toolu_${id}`, name, input }] }),
  openai: j({ output: [{ type: "function_call", call_id: `call_${id}`, name, arguments: s(input) }] }),
});

const result = (text: string, id: string, payload: object, error = false, ran = 1): Step => ({
  who: "app", tool: ran, error, text,
  anthropic: j({ role: "user", content: [{ type: "tool_result", tool_use_id: `toolu_${id}`, content: s(payload), ...(error ? { is_error: true } : {}) }] }),
  openai: j([{ type: "function_call_output", call_id: `call_${id}`, output: s(payload) }]),
});

const answer = (text: string, reply: string): Step => ({
  who: "model", model: true, text,
  anthropic: j({ stop_reason: "end_turn", content: [{ type: "text", text: reply }] }),
  openai: j({ output: [{ type: "message", role: "assistant", content: [{ type: "output_text", text: reply }] }] }),
});

const scenarios: { label: string; steps: Step[] }[] = [
  {
    label: "정상 두 단계",
    steps: [
      ask("주문 O-22 반품은 언제 수거해요?"),
      call("반품 목록 조회를 요청해요. 실행은 하지 않아요.", "01", "list_returns", { order_id: "O-22" }),
      result("앱이 서버에서 조회하고, 결과를 다음 요청에 붙여요.", "01", RETURNS),
      call("목록에서 찾은 반품 C의 수거 일정을 요청해요.", "02", "get_pickup_status", { return_id: "C" }),
      result("앱이 수거 일정을 조회해 붙여요.", "02", PICKUP),
      answer("두 결과를 읽고 답을 써요. 도구 호출이 없어 루프가 끝나요.", "반품 C(네이비 니트)는 7월 4일 오후 1시~4시에 CJ대한통운이 수거해요."),
    ],
  },
  {
    label: "도구 오류 뒤 고치기",
    steps: [
      ask("주문 O-22 반품은 언제 수거해요?"),
      call("반품 목록을 건너뛰고 주문 번호를 return_id에 넣었어요.", "01", "get_pickup_status", { return_id: "O-22" }),
      result("앱이 형식 오류로 판단해 실행하지 않고, 고칠 방법을 담은 오류 결과를 돌려줘요.", "01",
        { error: "return_id에 주문 번호가 들어왔어요. list_returns 결과의 return_id를 넣어 주세요." }, true, 0),
      call("오류 메시지를 읽고 반품 목록부터 요청해요.", "02", "list_returns", { order_id: "O-22" }),
      result("앱이 목록을 조회해 붙여요.", "02", RETURNS),
      call("이번에는 반품 ID C로 수거 일정을 요청해요.", "03", "get_pickup_status", { return_id: "C" }),
      result("앱이 수거 일정을 조회해 붙여요.", "03", PICKUP),
      answer("답을 써요.", "반품 C(네이비 니트)는 7월 4일 오후 1시~4시에 CJ대한통운이 수거해요."),
    ],
  },
  {
    label: "병렬 호출",
    steps: [
      ask("반품 배송비랑 포장 방법을 알려 주세요."),
      {
        who: "model", model: true, text: "서로 기다릴 필요 없는 두 조회를 한 응답에 함께 요청해요.",
        anthropic: j({ stop_reason: "tool_use", content: [
          { type: "tool_use", id: "toolu_01", name: "get_policy_summary", input: { topic: "shipping_fee" } },
          { type: "tool_use", id: "toolu_02", name: "get_policy_summary", input: { topic: "packaging" } },
        ] }),
        openai: j({ output: [
          { type: "function_call", call_id: "call_01", name: "get_policy_summary", arguments: s({ topic: "shipping_fee" }) },
          { type: "function_call", call_id: "call_02", name: "get_policy_summary", arguments: s({ topic: "packaging" }) },
        ] }),
      },
      {
        who: "app", tool: 2, text: "두 도구를 실행하고, 결과 두 개를 한 메시지에 모아 붙여요. id로 짝을 맞춰요.",
        anthropic: j({ role: "user", content: [
          { type: "tool_result", tool_use_id: "toolu_01", content: s(FEE) },
          { type: "tool_result", tool_use_id: "toolu_02", content: s(PACK) },
        ] }),
        openai: j([
          { type: "function_call_output", call_id: "call_01", output: s(FEE) },
          { type: "function_call_output", call_id: "call_02", output: s(PACK) },
        ]),
      },
      answer("두 결과로 답을 써요.", "단순 변심 반품은 편도 배송비 3,000원이 환불 금액에서 빠져요. 상품 택을 그대로 두고 원래 포장이나 안전 박스에 담아 주세요."),
    ],
  },
];

const whoLabel: Record<Who, string> = { user: "사용자", model: "모델", app: "앱 코드" };
const whoSubject: Record<Who, string> = { user: "사용자가", model: "모델이", app: "앱 코드가" };

export default function ToolCalling() {
  const [si, setSi] = useState(0);
  const [provider, setProvider] = useState<Provider>("anthropic");
  const [step, setStep] = useState(0);
  const { steps } = scenarios[si];
  const current = steps[step];
  const shown = steps.slice(0, step + 1);
  const modelCalls = shown.filter((x) => x.model).length;
  const tools = shown.reduce((n, x) => n + (x.tool ?? 0), 0);
  const errors = shown.filter((x) => x.error).length;
  const done = step === steps.length - 1;

  const pick = (i: number) => { setSi(i); setStep(0); };

  return (
    <div className={styles.visual}>
      <div className={styles.controls}>
        <div>
          <span className={styles.caption} id="tc-scenario">상황</span>
          <div className={styles.buttons} role="group" aria-labelledby="tc-scenario">
            {scenarios.map((x, i) => (
              <button type="button" key={x.label} aria-pressed={si === i} onClick={() => pick(i)}>{x.label}</button>
            ))}
          </div>
        </div>
        <div>
          <span className={styles.caption} id="tc-provider">메시지 모양</span>
          <div className={styles.buttons} role="group" aria-labelledby="tc-provider">
            <button type="button" aria-pressed={provider === "anthropic"} onClick={() => setProvider("anthropic")}>Anthropic Messages API</button>
            <button type="button" aria-pressed={provider === "openai"} onClick={() => setProvider("openai")}>OpenAI Responses API</button>
          </div>
        </div>
      </div>

      <ol className={styles.timeline} aria-label="지금까지 오간 메시지">
        {shown.map((x, i) => (
          <li key={i} data-who={x.who} data-current={i === step} data-error={x.error ?? false}>
            <span className={styles.who}>{whoLabel[x.who]}</span>
            <span>{x.text}</span>
          </li>
        ))}
      </ol>

      <div className={styles.nav}>
        <button type="button" onClick={() => setStep(0)} disabled={step === 0}>처음</button>
        <button type="button" onClick={() => setStep(step - 1)} disabled={step === 0}>이전</button>
        <button type="button" className={styles.primary} onClick={() => setStep(step + 1)} disabled={done}>다음 단계</button>
        <span className={styles.count}>{step + 1} / {steps.length}</span>
      </div>

      <pre className={styles.json} tabIndex={0} aria-label={`${whoSubject[current.who]} 보내는 내용`}><code>{provider === "anthropic" ? current.anthropic : current.openai}</code></pre>

      <div className={styles.outcome} data-ok={done && errors === 0} role="status" aria-atomic="true">
        <strong>모델 호출 {modelCalls}번 · 도구 실행 {tools}번 · 모델에게 돌아간 오류 {errors}건</strong>
        <p>{done
          ? "응답에 도구 호출이 없어서 루프가 끝났어요. 모델은 한 번도 도구를 직접 실행하지 않았어요."
          : current.who === "user"
            ? "사용자 질문이 도구 정의 목록과 함께 첫 요청으로 가요."
            : current.who === "model"
              ? "모델 응답이에요. 도구 호출이 있으면 앱 코드가 검사하고 실행할 차례예요."
              : "앱 코드가 보내는 내용이에요. 다음 단계에서 모델이 이걸 읽어요."}</p>
      </div>

      <small className={styles.foot}>
        메시지는 각 공급사 문서의 필드 이름을 따라 줄여 적었어요. 모델 이름, 토큰 수 같은 나머지 필드는 뺐고 id 값은 설명용이에요. 반품과 수거 데이터는 labs/07-agents-and-mcp의 가상 데이터예요.
      </small>
    </div>
  );
}
