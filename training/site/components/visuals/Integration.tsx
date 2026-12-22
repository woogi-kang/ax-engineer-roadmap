"use client";

import { useState } from "react";
import { BadgeCheck, KeyRound, RotateCcw, ShieldCheck, Wrench } from "lucide-react";
import s from "./Integration.module.css";

// 가상 예시예요. 주문과 반품 값은 labs/07-agents-and-mcp/solution/mcp_server.py의 메모리 데이터와 같아요.
const orders = {
  "O-17": { owner: "C-100", returns: "A 검정 셔츠 수거 대기 · B 검정 셔츠 수거 대기" },
  "O-99": { owner: "C-200", returns: "Z 울 코트 수거 완료" },
} as const;
type OrderId = keyof typeof orders;

const callers = [
  { id: "none", label: "토큰 없음", who: "누구인지 알 수 없어요", logCaller: "-", onBehalf: "-", scope: "" },
  { id: "svc", label: "상담 앱 토큰", who: "서비스 계정 svc-ax-desk · 고객 C-100 위임", logCaller: "svc-ax-desk", onBehalf: "C-100", scope: "C-100 주문 읽기" },
  { id: "personal", label: "담당자 개인 키", who: "담당자 개인 계정 · 전체 주문 읽기", logCaller: "personal-kim", onBehalf: "*", scope: "전체 주문 읽기" },
] as const;
type CallerId = (typeof callers)[number]["id"];

// 확인 결과를 저장해 두는 시간과 토큰을 회수한 뒤 지난 시간(분)이에요. 회수 직전에 확인한 결과가 저장돼 있다고 봐요.
const cacheMinutes = [0, 5, 15] as const;
const elapsedMinutes = [0, 4, 5, 14, 15] as const;

type Verdict = {
  stop: 0 | 1 | 2 | 3 | 4; // 0 인증에서 멈춤, 1 인가에서 멈춤, 2 실행됨, 3 권한이 넓어서 위험, 4 회수된 토큰이 통과
  title: string;
  detail: string;
  decision: string;
};

function decide(caller: CallerId, revoked: boolean, cached: boolean, order: OrderId): Verdict {
  const owner = orders[order].owner;
  const stale: Verdict = {
    stop: 4, title: "조회 성공 · 회수된 토큰이 통과했어요",
    detail: "서버가 회수 전에 저장한 확인 결과를 다시 썼어요. 저장 시간이 끝나야 막혀요.", decision: "ALLOW (cached · 회수된 토큰)",
  };
  if (caller === "none") {
    return { stop: 0, title: "인증 실패", detail: "토큰이 없어서 서버가 호출자를 확인하지 못했어요. 도구는 실행하지 않아요.", decision: "DENY unauthenticated" };
  }
  if (revoked && !cached) {
    return { stop: 0, title: "인증 실패 · 회수된 토큰", detail: "같은 토큰이지만 회수 목록에 올라 있어요. 어제 통과한 호출도 지금은 막혀요.", decision: "DENY token_revoked" };
  }
  if (caller === "svc") {
    if (owner !== "C-100") {
      return { stop: 1, title: "인가 거부 · -32003 forbidden", detail: `${order}의 주인은 ${owner}예요. 위임받은 고객 C-100의 주문이 아니라서 서버가 막아요.`, decision: "DENY -32003 forbidden" };
    }
    if (revoked) return stale;
    return { stop: 2, title: "조회 성공", detail: orders[order].returns, decision: "ALLOW" };
  }
  if (revoked) return stale;
  return {
    stop: 3,
    title: owner === "C-100" ? "조회 성공 · 그래도 위험해요" : "조회 성공 · 다른 고객 주문이 열렸어요",
    detail: owner === "C-100"
      ? "결과는 맞지만 로그에는 고객 대신 담당자 한 사람이 남아요. 이 사람이 퇴사하면 연결이 함께 끊겨요."
      : `${owner}의 반품 Z가 보여요. 개인 키의 권한이 넓어서 소유권 확인을 건너뛰었어요. 다른 고객의 정보가 열린 가장 위험한 경우예요.`,
    decision: owner === "C-100" ? "ALLOW (personal_key)" : "ALLOW (personal_key · 다른 고객)",
  };
}

const stages = [
  { icon: KeyRound, label: "인증", sub: "누구인가" },
  { icon: ShieldCheck, label: "인가", sub: "이 주문을 볼 수 있나" },
  { icon: Wrench, label: "실행", sub: "list_returns" },
];

function stageState(stop: Verdict["stop"], i: number) {
  if (stop === 0) return i === 0 ? "fail" : "skip";
  if (stop === 1) return i === 0 ? "pass" : i === 1 ? "fail" : "skip";
  if (stop === 3) return i === 1 ? "warn" : "pass";
  if (stop === 4) return i === 0 ? "warn" : "pass";
  return "pass";
}

type Line = { n: number; caller: string; onBehalf: string; order: OrderId; decision: string };

export default function Integration() {
  const [caller, setCaller] = useState<CallerId>("svc");
  const [revoked, setRevoked] = useState<Record<string, boolean>>({});
  const [cache, setCache] = useState<(typeof cacheMinutes)[number]>(0);
  const [elapsed, setElapsed] = useState<(typeof elapsedMinutes)[number]>(0);
  const [last, setLast] = useState<{ order: OrderId; verdict: Verdict } | null>(null);
  const [log, setLog] = useState<Line[]>([]);

  const current = callers.find((c) => c.id === caller)!;
  const isRevoked = Boolean(revoked[caller]);

  function call(order: OrderId) {
    const verdict = decide(caller, isRevoked, elapsed < cache, order);
    setLast({ order, verdict });
    setLog((prev) => [...prev, { n: (prev[prev.length - 1]?.n ?? 0) + 1, caller: current.logCaller, onBehalf: current.onBehalf, order, decision: verdict.decision }].slice(-5));
  }

  function pickCaller(id: CallerId) {
    setCaller(id);
    setLast(null);
  }

  return (
    <div className={s.demo}>
      <div className={s.row}>
        <span className={s.label} id="int-caller">호출자</span>
        <div className={s.seg} role="group" aria-labelledby="int-caller">
          {callers.map((c) => (
            <button type="button" key={c.id} aria-pressed={caller === c.id} onClick={() => pickCaller(c.id)}>{c.label}</button>
          ))}
        </div>
      </div>
      <p className={s.who}>
        {current.who}
        {caller !== "none" && (
          <button type="button" className={s.revoke} aria-pressed={isRevoked} onClick={() => { setRevoked((r) => ({ ...r, [caller]: !isRevoked })); setElapsed(0); setLast(null); }}>
            {isRevoked ? "회수됨 · 되돌리기" : "이 토큰 회수하기"}
          </button>
        )}
      </p>

      <div className={s.row}>
        <span className={s.label} id="int-cache">확인 결과 저장</span>
        <div className={s.seg} role="group" aria-labelledby="int-cache">
          {cacheMinutes.map((m) => (
            <button type="button" key={m} aria-pressed={cache === m} onClick={() => { setCache(m); setLast(null); }}>{m === 0 ? "안 함" : `${m}분`}</button>
          ))}
        </div>
      </div>
      {isRevoked && (
        <div className={s.row}>
          <span className={s.label} id="int-elapsed">회수한 뒤</span>
          <div className={`${s.seg} ${s.five}`} role="group" aria-labelledby="int-elapsed">
            {elapsedMinutes.map((m) => (
              <button type="button" key={m} aria-pressed={elapsed === m} onClick={() => { setElapsed(m); setLast(null); }}>{m}분</button>
            ))}
          </div>
        </div>
      )}

      <div className={s.row}>
        <span className={s.label} id="int-order">list_returns 호출</span>
        <div className={s.calls} role="group" aria-labelledby="int-order">
          {(Object.keys(orders) as OrderId[]).map((id) => (
            <button type="button" key={id} onClick={() => call(id)}>
              <strong>{id}</strong>
              <span>주인 {orders[id].owner}</span>
            </button>
          ))}
        </div>
      </div>

      <ol className={s.stages} aria-hidden="true">
        {stages.map(({ icon: Icon, label, sub }, i) => (
          <li key={label} data-state={last ? stageState(last.verdict.stop, i) : "idle"}>
            <Icon size={20} strokeWidth={1.8} />
            <strong>{label}</strong>
            <span>{sub}</span>
          </li>
        ))}
      </ol>

      <div role="status" aria-atomic="true" className={s.result} data-stop={last?.verdict.stop ?? "idle"}>
        {last ? (
          <>
            <strong>{last.order} · {last.verdict.title}</strong>
            <span>{last.verdict.detail}</span>
          </>
        ) : (
          <span>호출자를 고르고 주문 버튼을 눌러 보세요. 토큰을 회수한 뒤 같은 버튼을 다시 눌러 보세요.</span>
        )}
      </div>

      <div className={s.logHead}>
        <span><BadgeCheck size={16} /> 감사 로그 (최근 5줄, 토큰 값은 남기지 않아요)</span>
        {log.length > 0 && (
          <button type="button" onClick={() => { setLog([]); setLast(null); }}><RotateCcw size={14} /> 비우기</button>
        )}
      </div>
      <pre className={s.log} aria-label="감사 로그">
        {log.length === 0
          ? "아직 호출이 없어요"
          : log.map((l) => `call-${l.n} caller=${l.caller} on_behalf=${l.onBehalf} tool=list_returns target=${l.order} ${l.decision}`).join("\n")}
      </pre>
    </div>
  );
}
