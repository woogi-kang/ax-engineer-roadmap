"use client";

import Link from "next/link";
import { useState } from "react";
import { ArrowRight, Cloud, FileText, MessageSquare, RotateCcw, Search, Server, UserRound } from "lucide-react";
import styles from "./AxDesignLab.module.css";

const initial = { draft: true, budget: 50, daily: 500, seconds: 3, personal: false, api: true, gpu: true };
type Input = typeof initial;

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
    label: "고트래픽 자동화",
    values: { draft: true, budget: 200, daily: 3000, seconds: 3, personal: false, api: true, gpu: true },
  },
  {
    label: "개인정보 포함 초안",
    values: { draft: true, budget: 50, daily: 500, seconds: 3, personal: true, api: true, gpu: false },
  },
];

const sameInput = (a: Input, b: Input) =>
  a.draft === b.draft && a.budget === b.budget && a.daily === b.daily &&
  a.seconds === b.seconds && a.personal === b.personal && a.api === b.api && a.gpu === b.gpu;
const switches = [
  ["personal", "개인정보 포함", "질문에 이름이나 전화번호가 들어가요"],
  ["api", "외부 API 허용", "다른 회사의 AI에 질문을 보내요"],
  ["gpu", "사내 GPU 보유", "회사 컴퓨터로 AI를 돌려요"],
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
const estimate = (r: Route) => `월 ${format(r.cost)}원 · ${r.seconds}초`;

function simulate(input: typeof initial) {
  const base = 50_000;
  const search: Route = { id: "search", label: "문서 검색", cost: base, seconds: 0.2, reasons: [] };
  const routes = [search];
  if (input.draft) {
    const api: Route = {
      id: "api", label: "외부 API", cost: base + input.daily * 30 * 10, seconds: 2.5, reasons: [],
    };
    const gpu: Route = { id: "gpu", label: "사내 모델", cost: base + 300_000, seconds: 1.5, reasons: [] };
    if (!input.api) api.reasons.push("외부 API 사용 금지");
    if (input.personal) api.reasons.push("실습 정책상 개인정보 반출 금지");
    if (!input.gpu) gpu.reasons.push("실습용 GPU 없음");
    if (input.daily > 2000) gpu.reasons.push("하루 2,000건 초과");
    routes.push(api, gpu);
  }
  for (const route of routes) {
    if (route.cost > input.budget * 10_000) route.reasons.push("예산 초과");
    if (route.seconds > input.seconds) route.reasons.push("시간 초과");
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

/** 값 막대와 한도 선. 선을 넘으면 붉은색이에요. */
function Gauge({ label, text, value, limit, max }: { label: string; text: string; value: number; limit: number; max: number }) {
  return (
    <span className={styles.gauge} data-over={value > limit}>
      <span>{label}</span>
      <i aria-hidden="true"><i style={{ width: `${(value / max) * 100}%` }} /><u style={{ left: `${(limit / max) * 100}%` }} /></i>
      <b>{text}</b>
    </span>
  );
}

export default function AxDesignLab() {
  const [input, setInput] = useState(initial);
  const { routes, selected, reason } = simulate(input);
  const steps = [{ icon: MessageSquare, text: "사내 질문" }];
  if (selected) {
    steps.push({ icon: Search, text: "권한 내 검색" });
    if (selected.id === "search") steps.push({ icon: FileText, text: "원문 확인" });
    else {
      steps.push({ icon: selected.id === "api" ? Cloud : Server, text: selected.label });
      steps.push({ icon: FileText, text: "초안과 출처" });
    }
  }
  if (!selected || (input.draft && selected.id === "search")) steps.push({ icon: UserRound, text: "담당자 처리" });

  const maxCost = Math.max(input.budget * 10_000, ...routes.map((r) => r.cost)) * 1.05;
  const maxSec = Math.max(input.seconds, ...routes.map((r) => r.seconds)) * 1.05;

  return (
    <div className={styles.lab}>
      <div className={styles.heading}>
        <h2>운영 조건</h2>
        <button className={styles.reset} type="button" onClick={() => setInput(initial)}>
          <RotateCcw size={15} aria-hidden="true" /> 초기화
        </button>
      </div>
      <div className="ax-presets" role="group" aria-label="상황 예시">
        {presets.map((preset) => (
          <button
            key={preset.label}
            type="button"
            aria-pressed={sameInput(input, preset.values)}
            onClick={() => setInput(preset.values)}
          >
            {preset.label}
          </button>
        ))}
      </div>
      <div className={styles.fields}>
        <label>
          필요한 결과
          <select value={input.draft ? "draft" : "search"}
            onChange={(e) => setInput({ ...input, draft: e.target.value === "draft" })}>
            <option value="draft">답변 초안</option>
            <option value="search">원문 검색</option>
          </select>
        </label>
        {limits.map(({ name, label, unit, options }) => (
          <label key={name}>
            {label}
            <select value={input[name]} onChange={(e) => setInput({ ...input, [name]: Number(e.target.value) })}>
              {options.map((value) => <option key={value} value={value}>{value === 0 ? "0원" : format(value) + unit}</option>)}
            </select>
          </label>
        ))}
      </div>
      <div className={styles.checks}>
        {switches.map(([name, label, hint]) => (
          <label key={name}>
            <input type="checkbox" checked={input[name]} disabled={!input.draft}
              onChange={(e) => setInput({ ...input, [name]: e.target.checked })} />
            <span>{label}<small>{hint}</small></span>
          </label>
        ))}
      </div>

      <div className={styles.result}>
        <div role="status" aria-atomic="true">
          <div className={styles.heading}>
            <h2>{selected ? selected.label : "자동화 보류"}</h2>
            {selected && <span>{estimate(selected)}</span>}
          </div>
          <p>{reason}</p>
        </div>
        <ol className={styles.flow} aria-label="요청 처리 순서" key={steps.map((s) => s.text).join("-")}>
          {steps.map(({ icon: Icon, text }, index) => (
            <li key={text}>
              {index > 0 && <ArrowRight size={16} className={styles.connector} aria-hidden="true" />}
              <Icon size={21} aria-hidden="true" />
              {text}
            </li>
          ))}
        </ol>
      </div>
      {(input.draft || !selected) && <dl className={styles.routes}>
        {routes.map((route) => (
          <div key={route.id}>
            <dt>{route.label}</dt>
            <dd className={styles.gauges}>
              <Gauge label="월 비용" text={`${format(route.cost / 10_000)}만 원`} value={route.cost} limit={input.budget * 10_000} max={maxCost} />
              <Gauge label="응답" text={`${route.seconds}초`} value={route.seconds} limit={input.seconds} max={maxSec} />
            </dd>
            <dd className={route.reasons.length ? styles.blocked : undefined}>
              {route.reasons.length ? `제외 · ${route.reasons.join(", ")}`
                : route === selected ? "선택" : route.id === "search" ? "원문만 제공" : "대안"}
            </dd>
          </div>
        ))}
      </dl>}
      {(input.draft || !selected) && <p className={styles.key}>검은 선이 위에서 고른 월 예산과 최대 응답 시간이에요.</p>}
      <details className={styles.assumptions}>
        <summary>비용과 응답 시간은 실습용 가정이에요</summary>
        <p>사내 검색은 월 5만 원이에요. 외부 API를 쓰면 한 달 30일 동안 요청당 10원을 더해요.
          사내 모델은 보유한 GPU 한 대로 하루 2,000건까지 처리하고 월 30만 원을 더 쓴다고 가정해요.
          이미 산 GPU라 구입비나 대여비는 뺐어요. <Link href="/ax/local/">로컬 LLM과 인프라</Link> 4절은 GPU 월 비용과 운영비를 모두 넣고
          API 단가도 다르게 잡아서, 사내 모델이 더 싸지는 요청 수가 여기와 달라요.</p>
        <p>응답 시간은 검색부터 결과 표시까지 걸리는 시간이에요. 초안을 만들 수 있는 방식 중 비용이 적은 쪽을 우선해요.
          실제 적용 전에는 문서별 접근 권한과 반출 범위를 확인하고, 동시 요청이 몰릴 때도 응답 시간과 답변 품질을 측정하세요.</p>
      </details>
    </div>
  );
}
