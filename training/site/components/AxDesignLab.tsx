"use client";

import Link from "next/link";
import { useState } from "react";
import { Check, Cloud, FileSearch, Server, X } from "lucide-react";
import Fold from "./ax/Fold";
import { Field, Switch, labStyles } from "./ax/controls";
import styles from "./AxDesignLab.module.css";

type Input = { draft: boolean; budget: number; daily: number; seconds: number; personal: boolean; api: boolean; gpu: boolean };

const presets: { label: string; values: Input }[] = [
  {
    label: "보안 우선 사내 문의",
    values: { draft: true, budget: 50, daily: 500, seconds: 3, personal: true, api: false, gpu: true },
  },
  {
    label: "저예산 파일럿",
    values: { draft: true, budget: 10, daily: 100, seconds: 3, personal: false, api: true, gpu: false },
  },
  {
    label: "요청이 많은 자동화",
    values: { draft: true, budget: 200, daily: 3000, seconds: 3, personal: false, api: true, gpu: true },
  },
  {
    label: "개인정보가 있는 초안",
    values: { draft: true, budget: 50, daily: 500, seconds: 3, personal: true, api: true, gpu: false },
  },
];

/** 처음에는 첫 상황을 펼쳐 둬요 */
const initial = presets[0].values;
const sameInput = (a: Input, b: Input) =>
  a.draft === b.draft && a.budget === b.budget && a.daily === b.daily &&
  a.seconds === b.seconds && a.personal === b.personal && a.api === b.api && a.gpu === b.gpu;
const switches = [
  ["personal", "개인정보가 들어가요"],
  ["api", "외부 API를 써도 돼요"],
  ["gpu", "사내 GPU가 있어요"],
] as const;

const limits = [
  { name: "budget", label: "월 예산", unit: "만 원", options: [0, 5, 8, 10, 20, 30, 35, 50, 100, 200] },
  { name: "daily", label: "하루 요청", unit: "건", options: [50, 100, 200, 500, 1000, 1500, 2000, 3000, 5000] },
  { name: "seconds", label: "최대 응답 시간", unit: "초", options: [0.1, 0.2, 0.5, 1, 1.5, 2, 2.5, 3, 5] },
] as const;

type Route = {
  id: "search" | "api" | "gpu";
  label: string;
  cost: number;
  seconds: number;
  reasons: string[];
};

const format = (n: number) => n.toLocaleString("ko-KR");

function simulate(input: Input) {
  const base = 50_000;
  const search: Route = { id: "search", label: "문서 검색", cost: base, seconds: 0.2, reasons: [] };
  const routes = [search];
  if (input.draft) {
    const api: Route = {
      id: "api", label: "외부 API", cost: base + input.daily * 30 * 10, seconds: 2.5, reasons: [],
    };
    const gpu: Route = { id: "gpu", label: "사내 모델", cost: base + 300_000, seconds: 1.5, reasons: [] };
    if (input.personal) api.reasons.push("개인정보를 밖으로 보낼 수 없어요");
    if (!input.api) api.reasons.push("외부 API를 쓰지 않기로 했어요");
    if (!input.gpu) gpu.reasons.push("돌릴 사내 GPU가 없어요");
    if (input.daily > 2000) gpu.reasons.push("하루 2,000건까지만 처리할 수 있어요");
    routes.push(api, gpu);
  }
  for (const route of routes) {
    if (route.cost > input.budget * 10_000) route.reasons.push(`월 ${format(route.cost / 10_000)}만 원이라 예산을 넘어요`);
    if (route.seconds > input.seconds) route.reasons.push(`${route.seconds}초가 걸려서 너무 늦어요`);
  }

  const drafts = routes.filter((r) => r.id !== "search" && !r.reasons.length);
  drafts.sort((a, b) => a.cost - b.cost || a.seconds - b.seconds);
  const selected: Route | undefined = drafts[0] ?? (search.reasons.length ? undefined : search);
  let reason = "사내에서 원문만 찾을 때는 외부 API와 GPU를 쓰지 않아요.";
  if (!selected) {
    reason = "검색만 해도 월 5만 원이 들고 0.2초가 걸려요. 조건을 바꿀 때까지 담당자가 직접 처리해요.";
  } else if (input.draft && selected.id === "search") {
    reason = "초안 생성은 보류해요. 담당자가 검색된 원문을 읽고 답변을 작성해요.";
  } else if (drafts.length === 1) {
    if (selected.id === "gpu") {
      if (input.personal) reason = "이 회사는 개인정보 반출을 금지해요. 질문과 문서를 사내에서만 처리해요.";
      else if (!input.api) reason = "외부 API를 쓸 수 없어서 사내 GPU로 초안을 작성해요.";
      else reason = "외부 API는 월 예산이나 응답 시간 조건을 벗어나요.";
    } else if (!input.gpu) reason = "사내 GPU가 없어 외부 API로 초안을 작성해요.";
    else if (input.daily > 2000) reason = "이 회사의 GPU 한 대로는 하루 요청을 모두 처리하기 어려워요.";
    else reason = "사내 모델 운영비는 월 예산을 넘어가요.";
  } else if (drafts.length === 2) {
    const savings = drafts[1].cost - drafts[0].cost;
    reason = savings
      ? `${drafts[1].label}보다 매달 ${format(savings)}원을 아낄 수 있어요.`
      : "월 비용이 같아서 응답 시간이 더 짧은 사내 모델을 골랐어요.";
  }
  return { routes, selected, reason };
}

const ICON = { search: FileSearch, api: Cloud, gpu: Server };
const HEAD = { gpu: "이 조건이면 사내 모델이 맞아요", api: "이 조건이면 외부 API가 맞아요", search: "이 조건이면 문서 검색만 해요" };

export default function AxDesignLab({ children }: { children?: React.ReactNode }) {
  const [input, setInput] = useState(initial);
  const { routes, selected, reason } = simulate(input);
  const steps = ["직원이 질문해요"];
  if (selected) {
    steps.push("볼 수 있는 문서에서만 찾아요");
    if (selected.id === "search") steps.push("찾은 원문을 보여 줘요");
    else steps.push(selected.id === "api" ? "외부 API가 답을 써요" : "사내 모델이 답을 써요", "초안과 출처를 함께 보여 줘요");
  }
  if (!selected || (input.draft && selected.id === "search")) steps.push("담당자가 직접 답해요");

  // 고른 방법, 다른 방법, 원문 검색, 못 쓰는 방법 순서예요
  const rank = (r: Route) => (r === selected ? 0 : r.reasons.length ? 3 : r.id === "search" ? 2 : 1);
  const cards = [...routes].sort((a, b) => rank(a) - rank(b));

  return (
    <div className={styles.wrap}>
      <div className="fchips ax-chips" role="group" aria-label="상황 예시">
        {presets.map((preset) => (
          <button key={preset.label} type="button" aria-pressed={sameInput(input, preset.values)} onClick={() => setInput(preset.values)}>
            {preset.label}
          </button>
        ))}
      </div>
      <div className={styles.cols}>
        <div className={labStyles.form}>
          {limits.map(({ name, label, unit, options }) => (
            <Field key={name} label={label} value={input[name]} onChange={(v) => setInput({ ...input, [name]: v })}
              options={(options as readonly number[]).map((v) => [v, v === 0 ? "0원" : format(v) + unit] as const)} />
          ))}
          <div className={labStyles.switches}>
            {switches.map(([name, label]) => (
              <Switch key={name} label={label} on={input[name]} disabled={!input.draft} onChange={(v) => setInput({ ...input, [name]: v })} />
            ))}
          </div>
        </div>
        <section className={styles.out} aria-live="polite">
          <h2>{selected ? HEAD[selected.id] : "이 조건이면 담당자가 직접 처리해요"}</h2>
          <ul>
            {cards.map((r) => {
              const Icon = ICON[r.id];
              const no = r.reasons.length > 0;
              const only = !no && r.id === "search" && input.draft;
              return (
                <li key={r.id} data-best={r === selected && !only} data-no={no || only}>
                  <div className={styles.name}>
                    <Icon aria-hidden="true" />
                    <b>{r.label}</b>
                    <span data-tone={no ? "warn" : only ? undefined : "ok"}>
                      {no ? <X aria-hidden="true" /> : !only && <Check aria-hidden="true" />}
                      {no ? "쓸 수 없어요" : only ? "원문만 찾아요" : "쓸 수 있어요"}
                    </span>
                  </div>
                  {no ? <p>{r.reasons[0]}</p> : (
                    <>
                      <i className={styles.bar} aria-hidden="true"><i style={{ width: `${Math.min(100, (r.cost / (input.budget * 10_000)) * 100)}%` }} /></i>
                      <div className={styles.cost}><span>월 {format(r.cost / 10_000)}만 원</span><span>{r.seconds}초</span></div>
                    </>
                  )}
                </li>
              );
            })}
          </ul>
          {cards.some((r) => !r.reasons.length) && <p className={styles.key}>막대는 월 예산 {format(input.budget)}만 원 가운데 쓰는 만큼이에요.</p>}
        </section>
      </div>
      {children}
      <div>
        <Fold title="왜 이 방법인가요?">
          <p>{reason}</p>
          {routes.some((r) => r.reasons.length > 0) && (
            <ul>{routes.filter((r) => r.reasons.length).map((r) => <li key={r.id}>{r.label}: {r.reasons.join(", ")}</li>)}</ul>
          )}
          <p>질문은 이 순서로 처리돼요.</p>
          <ol>{steps.map((s) => <li key={s}>{s}</li>)}</ol>
          <div className={styles.kind}>
            <Field label="필요한 결과" value={input.draft ? "draft" : "search"} options={[["draft", "답변 초안"], ["search", "원문 검색"]] as const}
              onChange={(v) => setInput({ ...input, draft: v === "draft" })} />
          </div>
        </Fold>
        <Fold title="비용과 응답 시간은 이렇게 정했어요">
          <p>실습용으로 정한 값이에요. 사내 검색은 월 5만 원이에요. 외부 API를 쓰면 한 달 30일 동안 요청마다 10원을 더해요.
            사내 모델은 가진 GPU 한 대로 하루 2,000건까지 처리하고 월 30만 원을 더 쓴다고 봐요.
            이미 산 GPU라 구입비나 대여비는 뺐어요. <Link href="/ax/local/">로컬 LLM과 인프라</Link> 4절은 GPU 월 비용과 운영비를 모두 넣고
            API 단가도 다르게 잡아서, 사내 모델이 더 싸지는 요청 수가 여기와 달라요.</p>
          <p>응답 시간은 검색부터 결과가 나올 때까지예요. 초안을 만들 수 있는 방법 가운데 비용이 적은 쪽을 골라요.
            실제로 쓰기 전에는 문서마다 누가 볼 수 있는지와 밖으로 내보내도 되는 범위를 확인하고, 요청이 몰릴 때의 응답 시간과 답변 품질을 재 보세요.</p>
        </Fold>
      </div>
    </div>
  );
}
