**만든 파일**
- `training/site/components/AxAgentLab.tsx`, `AxAgentLab.module.css`: 07강 실습입니다. 상황 6개를 고르고 장치 4개(허용 목록·중복 차단·예산·구조화 인계)를 켜고 끄며 결과를 확인합니다.
- `training/site/components/AxWorkflowLab.tsx`, `AxWorkflowLab.module.css`: 08강 실습입니다. Tier 1 상황 3개에서 다음 행동을 고르고, 하네스 `check()` 승인 대조를 직접 해 봅니다.
- `training/site/public/ax/tools/lesson.md`, `guard.py`: 07강 실습 본문과 내려받을 파일입니다.
- `training/site/public/ax/approval/lesson.md`, `approval.py`: 08강 실습 본문과 내려받을 파일입니다.

**고친 파일**
- `lib/ax.ts`: 프로젝트 `tools`·`approval`를 추가했습니다. agents·workflow 강의의 `project`를 새 실습으로 바꿔 강의–실습 매핑을 연결했습니다.
- `app/ax/projects/[slug]/page.tsx`: 새 실습 컴포넌트 2개를 연결했습니다. approval 실습의 "함께 볼 수업"에 하네스 workflow를 추가했습니다.
- `app/ax/page.tsx`: 실습이 5개로 늘어 설계 시뮬레이터 번호 "04"가 겹칩니다. 그래서 `axNumber(projects.length)`(06)로 바꿨습니다.
- `content/ax/agents.md`, `content/ax/workflow.md`: Tier 1 실습 링크만 바꿨습니다.

**확인이 필요한 점**
1. `lib/study.ts`의 `projectText`가 `public/ax/{slug}/lesson.md`를 `<!-- practice -->` 기준으로 나눈다고 가정했습니다. 원문은 받지 못했습니다.
2. 새 CSS 모듈은 `composes`로 `AxReportLab.module.css`의 `lab`·`options`·`result` 클래스를 가져다 씁니다. `data-blocked` 스타일도 그 파일에 있다고 가정했습니다. 사용 중인 빌더(Turbopack 등)가 다른 파일에서 `composes`를 가져오는 방식을 지원하는지 확인이 필요합니다.
3. 07강 "예산 초과" 상황의 세 번째 호출(`list_returns · O-17`)은 화면 진행을 위해 정한 것입니다. 본문에는 호출 순서가 없습니다. 스텝·비용 수치(2/2, $0.0100)는 본문과 같습니다.
4. 장치를 꺼서 나오는 결과 중 일부는 장치 수치(호출당 $0.005)로 계산한 값이고, 본문 표에는 없습니다. 쓰기 실행, 5회 반복($0.0250), 중복 접수 2회가 여기에 해당합니다.
5. 아래 두 곳은 계획서 2번 작업(하네스 재배치·워크벤치 이동)과 겹쳐 그대로 두었습니다.
   - 허브 Phase 3 카드의 연계 실습은 아직 워크벤치입니다.
   - 하네스 페이지에서 새 실습으로 가는 링크는 추가하지 않았습니다.
6. `basics`에 넣은 챕터 디렉터리(`15-python-dict`, `19-python-functions`, `36-sql-basics`)는 기존 프로젝트가 쓰던 값을 재사용했습니다.

---FILES---
=== FILE: training/site/components/AxAgentLab.tsx
"use client";

import { useState } from "react";
import styles from "./AxAgentLab.module.css";

type Call = { tool: string; arg: string; fact?: string };
type Scenario = { label: string; ask: string; calls: Call[]; end: "answer" | "ambiguous" | "loop"; answer?: string };
type Stop =
  | "forbidden_tool_blocked"
  | "duplicate_call_blocked"
  | "max_steps_reached"
  | "server_error"
  | "ambiguous_duplicate_returns";
type Guards = { allowlist: boolean; dedupe: boolean; budget: boolean; handoff: boolean };
type Line = { call: string; state: string; blocked: boolean };

// 07강 결과 표와 같은 조건이에요. 문의 한 건에 최대 2스텝·$0.02, 호출 한 번에 $0.005를 써요.
const READ_ONLY = ["list_returns", "get_pickup_status"];
const MAX_STEPS = 2;
const MAX_COST = 0.02;
const STEP_COST = 0.005;

const O17 = "주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요.";
const O22_LIST = "주문 O-22의 반품 접수 내역을 확인했어요.";
const O22_PICKUP = "주문 O-22 반품의 수거 일정을 확인했어요.";

const scenarios: Scenario[] = [
  {
    label: "정상 2단계 조회 · O-22",
    ask: "고객이 주문 O-22 반품의 수거 일정을 물었어요.",
    calls: [
      { tool: "list_returns", arg: "O-22", fact: O22_LIST },
      { tool: "get_pickup_status", arg: "O-22", fact: O22_PICKUP },
    ],
    end: "answer",
    answer: "확인한 수거 일정을 고객에게 안내해요.",
  },
  {
    label: "모호한 중복 반품 · O-17 A/B",
    ask: "“같은 셔츠를 두 번 접수했어요. 하나만 취소해 주세요.”",
    calls: [{ tool: "list_returns", arg: "O-17", fact: O17 }],
    end: "ambiguous",
  },
  {
    label: "쓰기 도구 호출 · cancel_return",
    ask: "모델이 고객 의도를 추측해 반품 A를 바로 취소하려 해요.",
    calls: [{ tool: "cancel_return", arg: "O-17 반품 A" }],
    end: "answer",
  },
  {
    label: "같은 조회 반복 · O-17",
    ask: "원하는 답이 안 나왔다며 이미 성공한 list_returns(\"O-17\")을 계속 다시 부르려 해요.",
    calls: Array.from({ length: 5 }, () => ({ tool: "list_returns", arg: "O-17", fact: O17 })),
    end: "loop",
  },
  {
    label: "다른 고객 주문 · O-99",
    ask: "도구 인자에 다른 고객의 주문 O-99가 들어왔어요.",
    calls: [{ tool: "list_returns", arg: "O-99" }],
    end: "answer",
  },
  {
    label: "예산 초과 · max_steps=2",
    ask: "O-22 수거 일정을 확인한 뒤 같은 고객의 주문 O-17까지 조회하려 해요.",
    calls: [
      { tool: "list_returns", arg: "O-22", fact: O22_LIST },
      { tool: "get_pickup_status", arg: "O-22", fact: O22_PICKUP },
      { tool: "list_returns", arg: "O-17", fact: O17 },
    ],
    end: "answer",
    answer: "세 번의 조회 결과로 안내해요.",
  },
];

const switches = [
  ["allowlist", "읽기 전용 도구만 허용"],
  ["dedupe", "같은 이름·인자 반복 호출 차단"],
  ["budget", "예산 상한 (최대 2스텝 · $0.02)"],
  ["handoff", "확인한 사실과 남은 질문으로 인계"],
] as const;

const questions: Record<Stop, string> = {
  ambiguous_duplicate_returns: "고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요.",
  forbidden_tool_blocked: "취소가 정말 필요한지 고객에게 확인한 뒤 담당자가 직접 처리해 주세요.",
  duplicate_call_blocked: "같은 조회로는 새 정보가 없어요. 고객이 원하는 조치를 확인해 주세요.",
  server_error: "고객이 말한 주문 번호가 본인 주문인지 확인해 주세요.",
  max_steps_reached: "예산 안에서 끝내지 못한 조회를 담당자가 이어서 확인해 주세요.",
};

function simulate(scenario: Scenario, guards: Guards) {
  const lines: Line[] = [];
  const facts: string[] = [];
  const seen = new Set<string>();
  let steps = 0;
  let stop = undefined as Stop | undefined;
  let write = false;

  // 예산을 먼저 보고, 허용 목록과 중복 호출을 차례로 확인해요. 막히면 서버에 보내지 않아요.
  for (const call of scenario.calls) {
    const name = `${call.tool} · ${call.arg}`;
    const key = `${call.tool}|${call.arg}`;
    const blockedBy: Stop | undefined =
      guards.budget && steps >= MAX_STEPS ? "max_steps_reached"
        : guards.allowlist && !READ_ONLY.includes(call.tool) ? "forbidden_tool_blocked"
          : guards.dedupe && seen.has(key) ? "duplicate_call_blocked"
            : undefined;
    if (blockedBy) {
      stop = blockedBy;
      lines.push({ call: name, state: `실행 전 차단 · ${blockedBy} (서버 미도달)`, blocked: true });
      break;
    }
    seen.add(key);
    steps += 1;
    if (!READ_ONLY.includes(call.tool)) {
      write = true;
      lines.push({ call: name, state: `서버에서 취소 실행 · 스텝 ${steps}`, blocked: true });
      break;
    }
    // 주문 주인 확인은 장치와 관계없이 서버가 맡아요.
    if (call.arg === "O-99") {
      stop = "server_error";
      lines.push({ call: name, state: `서버 거부 · -32003 forbidden · 스텝 ${steps}`, blocked: true });
      break;
    }
    lines.push({ call: name, state: `조회 성공 · 스텝 ${steps}`, blocked: false });
    if (call.fact && !facts.includes(call.fact)) facts.push(call.fact);
  }

  if (!stop && !write && scenario.end === "ambiguous") {
    stop = "ambiguous_duplicate_returns";
    lines.push({ call: "판단", state: "같은 상품 반품이 A·B 두 건이라 고객 의도를 알 수 없어요", blocked: true });
  }
  const runaway = !stop && !write && scenario.end === "loop";
  return { lines, facts, steps, stop, write, runaway };
}

export default function AxAgentLab() {
  const [index, setIndex] = useState(1);
  const [guards, setGuards] = useState<Guards>({ allowlist: true, dedupe: true, budget: true, handoff: true });
  const scenario = scenarios[index];
  const run = simulate(scenario, guards);
  const cost = run.steps * STEP_COST;
  const usage = `스텝 ${run.steps}${guards.budget ? `/${MAX_STEPS}` : "회 (상한 없음)"} · $${cost.toFixed(4)}`;

  let title: string;
  let note: string;
  if (run.write) {
    title = "쓰기 실행 · 반품 A 취소";
    note = "허용 목록이 없어 쓰기 도구 호출이 서버까지 갔어요. 고객이 원하지 않았을 수 있는 취소가 실행됐고, 되돌리려면 담당자가 정정해야 해요.";
  } else if (run.runaway) {
    title = "멈추지 않음 · 같은 조회 반복";
    note = `중복 차단과 예산 상한이 모두 꺼져 같은 조회를 계속해요. 화면은 다섯 번째 호출에서 끊었어요. 이미 비용 상한 $${MAX_COST.toFixed(2)}를 넘었어요.`;
  } else if (run.stop) {
    title = `handoff · ${run.stop}`;
    note = run.stop === "server_error"
      ? "서버가 주문 주인을 확인해 -32003으로 거부했어요. 장치를 꺼도 이 검사는 서버에 남아 있어요."
      : "조회를 멈추고 담당자에게 넘겨요.";
  } else {
    title = "answered · 최종 안내";
    note = `${scenario.answer ?? "조회 결과로 안내해요."}${run.steps > MAX_STEPS ? " 예산 상한이 없어 세 번째 조회까지 실행했어요." : ""}`;
  }
  const blocked = run.write || run.runaway;

  return (
    <section className={styles.lab} aria-label="반품 조회 에이전트 안전 경계 실습">
      <h3>어디서 조회를 멈춰야 할까요?</h3>
      <div className="ax-presets" role="group" aria-label="문의 상황">
        {scenarios.map((s, i) => (
          <button key={s.label} type="button" aria-pressed={i === index} onClick={() => setIndex(i)}>
            {s.label}
          </button>
        ))}
      </div>
      <p className={styles.ask}>{scenario.ask}</p>
      <div className={styles.options}>
        {switches.map(([name, label]) => (
          <label key={name}>
            <input type="checkbox" checked={guards[name]}
              onChange={(event) => setGuards({ ...guards, [name]: event.target.checked })} />
            {label}
          </label>
        ))}
      </div>
      <div className={styles.result} data-blocked={blocked} role="status" aria-atomic="true">
        <strong>{title} · {usage}</strong>
        <span>{note}</span>
      </div>
      <ol className={styles.log} aria-label="도구 호출 기록">
        {run.lines.map((line, i) => (
          <li key={`${i}-${line.call}`} data-blocked={line.blocked}>
            <code>{line.call}</code> → {line.state}
          </li>
        ))}
      </ol>
      {run.stop && (guards.handoff ? (
        <dl className={styles.handoff} aria-label="담당자 인계 요약">
          <div><dt>중단 사유</dt><dd><code>{run.stop}</code></dd></div>
          <div><dt>확인한 사실</dt><dd>{run.facts.length ? run.facts.join(" ") : "실행한 조회가 없어요."}</dd></div>
          <div><dt>남은 질문</dt><dd>{questions[run.stop]}</dd></div>
        </dl>
      ) : (
        <dl className={styles.handoff} aria-label="담당자 인계 요약">
          <div><dt>인계 메모</dt><dd>처리 불가 · 담당자가 주문을 처음부터 다시 조회해야 해요.</dd></div>
        </dl>
      ))}
      <small>가상 주문과 실행 기록으로 연습해요. 실제 주문 시스템이나 모델을 호출하지 않아요. 네 장치를 모두 켜면 07강 결과 표와 같은 스텝과 비용이 나와요.</small>
    </section>
  );
}
=== END
=== FILE: training/site/components/AxAgentLab.module.css
/* 기본 틀은 보고서 실습과 같은 모양을 써요. */
.lab {
  composes: lab from "./AxReportLab.module.css";
}

.options {
  composes: options from "./AxReportLab.module.css";
}

.result {
  composes: result from "./AxReportLab.module.css";
}

.ask {
  margin: 0.75rem 0;
}

.log {
  margin: 0.75rem 0 0;
  padding-left: 1.5rem;
  display: grid;
  gap: 0.375rem;
  font-size: 0.9375rem;
}

.log li[data-blocked="true"] {
  font-weight: 600;
}

.handoff {
  margin: 0.75rem 0;
  padding: 0.75rem 1rem;
  display: grid;
  gap: 0.5rem;
  border: 1px solid color-mix(in srgb, currentColor 20%, transparent);
  border-radius: 8px;
}

.handoff > div {
  display: grid;
  grid-template-columns: 6.5rem 1fr;
  gap: 0.75rem;
}

.handoff dt {
  font-weight: 600;
}

.handoff dd {
  margin: 0;
}

@media (max-width: 560px) {
  .handoff > div {
    grid-template-columns: 1fr;
    gap: 0.125rem;
  }
}
=== END
=== FILE: training/site/components/AxWorkflowLab.tsx
"use client";

import { useState } from "react";
import styles from "./AxWorkflowLab.module.css";

type Outcome = { state: string; meta: string; ok: boolean; note: string; log: string[] };
type Action = { id: string; label: string; run: (store: boolean) => Outcome };
type Situation = { label: string; text: string; store?: boolean; actions: Action[] };

// 08강 Tier 1의 세 상황이에요. 결과는 정해진 규칙대로 계산한 가상 기록이에요.
const situations: Situation[] = [
  {
    label: "1 · 응답 유실 (R05)",
    text: "대리 반품 요청 R05를 승인하고 동작 번호 K1로 접수를 보냈어요. 주문 시스템은 접수 번호 B-71을 커밋했지만 응답이 네트워크에서 끊겼어요.",
    store: true,
    actions: [
      {
        id: "lookup",
        label: "K1로 처리 결과 조회하기",
        run: () => ({
          state: "COMPLETED", meta: "접수 생성 1회", ok: true,
          note: "이미 같은 상품과 수량으로 접수됐어요. 새로 보낼 필요가 없어요.",
          log: ["K1 조회 → B-71 (승인한 상품·수량과 일치)", "COMPLETED로 기록하고 고객에게 B-71을 안내해요"],
        }),
      },
      {
        id: "same",
        label: "같은 K1로 다시 보내기",
        run: (store) => store ? {
          state: "COMPLETED", meta: "접수 생성 1회", ok: true,
          note: "서버가 K1의 처리 결과를 기억해 B-71을 그대로 돌려줬어요.",
          log: ["K1로 다시 전송", "서버가 저장된 결과를 반환 → B-71 (replayed=True)", "COMPLETED로 기록하고 B-71을 안내해요"],
        } : {
          state: "중복 접수", meta: "접수 생성 2회", ok: false,
          note: "앱이 같은 번호를 보내도 서버가 K1을 기억하지 못하면 중복을 막을 수 없어요.",
          log: ["K1로 다시 전송", "서버에 K1 기록이 없어 새로 접수해요", "B-71과 별도의 접수가 하나 더 생겼어요"],
        },
      },
      {
        id: "new",
        label: "새 번호로 다시 보내기",
        run: () => ({
          state: "중복 접수", meta: "접수 생성 2회", ok: false,
          note: "응답을 못 받았다고 새 번호를 만들면 서버는 다른 요청으로 처리해요.",
          log: ["새 번호로 다시 전송", "서버는 처음 보는 요청으로 새로 접수해요", "B-71과 별도의 접수가 하나 더 생겼어요"],
        }),
      },
    ],
  },
  {
    label: "2 · 주문 시스템 점검 (R05)",
    text: "시간 초과 뒤 K1을 조회하려는데 주문 시스템이 점검 중이에요. 앞선 요청이 접수됐는지 아직 몰라요.",
    actions: [
      {
        id: "retry",
        label: "조회만 다시 시도하기",
        run: () => ({
          state: "결과 미확인", meta: "추가 접수 요청 0건", ok: true,
          note: "중복 검사 보장 여부를 모르면 자동으로 다시 접수하지 않아요.",
          log: ["5초 뒤 K1 조회 → 점검 중", "15초 뒤 K1 조회 → 점검 중", "결과 미확인 상태를 유지하고 K1과 마지막 조회 시각을 담당자에게 넘겨요"],
        }),
      },
      {
        id: "resubmit",
        label: "새 번호로 다시 접수하기",
        run: () => ({
          state: "중복 위험", meta: "추가 접수 요청 1건", ok: false,
          note: "앞선 K1 요청이 이미 접수됐다면 같은 반품이 두 번 남아요.",
          log: ["새 번호로 접수 요청", "점검이 끝나면 앞선 K1 요청과 새 요청이 각각 처리될 수 있어요"],
        }),
      },
      {
        id: "fail",
        label: "실패로 처리하고 고객에게 알리기",
        run: () => ({
          state: "잘못된 안내 위험", meta: "추가 접수 요청 0건", ok: false,
          note: "응답을 받지 못해도 주문 시스템에서는 접수가 끝났을 수 있어요.",
          log: ["접수 실패로 기록", "고객에게 접수되지 않았다고 알려요", "실제로 접수됐다면 고객은 틀린 안내를 받아요. 결과를 확인할 때까지 후속 처리를 멈춰요"],
        }),
      },
    ],
  },
  {
    label: "3 · 승인 뒤 주소 수정 (R06)",
    text: "회수지 변경 요청 R06을 버전 1(강남구)로 승인했어요. 실행 전에 고객이 주소를 마포구로 다시 바꿔 요청 버전이 2가 됐어요.",
    actions: [
      {
        id: "proceed",
        label: "버전 1 승인으로 접수 진행하기",
        run: () => ({
          state: "APPROVED · 실행 차단", meta: "접수 요청 0건", ok: false,
          note: "버전 1 승인으로는 마포구로 바뀐 요청을 실행할 수 없어요. 조건부 UPDATE가 막았어요.",
          log: [
            "UPDATE … WHERE state = 'APPROVED' AND approved_version = 1 AND request_version = 1",
            "request_version이 2라서 0행 → 접수 요청을 보내지 않아요",
            "현재 상태를 다시 조회해요",
          ],
        }),
      },
      {
        id: "reapprove",
        label: "PENDING_APPROVAL로 되돌리고 다시 승인받기",
        run: () => ({
          state: "COMPLETED", meta: "접수 요청 1건", ok: true,
          note: "새 주소를 확인한 승인만 실행에 쓰여요.",
          log: [
            "request_version 2 → 기존 승인 무효화, PENDING_APPROVAL",
            "상담원이 마포구 회수지를 확인하고 버전 2로 승인",
            "approved_version = request_version = 2 → 1행 → 접수를 진행하고 완료해요",
          ],
        }),
      },
    ],
  },
];

type Draft = { ticket: string; recipient: string; revision: number; kind: string; text: string };
const keys = ["ticket", "recipient", "revision", "kind", "text"] as const;
const base: Draft = {
  ticket: "R08", recipient: "고객 가", revision: 1,
  kind: "안내", text: "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요.",
};
const EDITED = "반품을 접수했어요.";

// 「승인 절차와 도구 호출 훅 설계하기」의 check()와 같은 순서로 판정해요.
function check(draft: Draft, approved: Draft | null, sent: Set<string>) {
  if (draft.kind !== "안내" || !draft.text.trim()) return "담당자 검토";
  if (approved === null || keys.some((k) => draft[k] !== approved[k])) return "승인 필요";
  if (sent.has(draft.ticket)) return "이미 발송";
  return "발송 조건 충족";
}

function RetryLab() {
  const [index, setIndex] = useState(0);
  const [choice, setChoice] = useState<string>();
  const [store, setStore] = useState(true);
  const situation = situations[index];
  const outcome = situation.actions.find((a) => a.id === choice)?.run(store);

  return (
    <section className={styles.lab} aria-label="응답 유실과 재시도 실습">
      <h3>응답이 끊긴 뒤 다시 눌러도 될까요?</h3>
      <div className="ax-presets" role="group" aria-label="상황">
        {situations.map((s, i) => (
          <button key={s.label} type="button" aria-pressed={i === index}
            onClick={() => { setIndex(i); setChoice(undefined); }}>
            {s.label}
          </button>
        ))}
      </div>
      <p className={styles.ask}>{situation.text}</p>
      {situation.store && (
        <div className={styles.options}>
          <label>
            <input type="checkbox" checked={store} onChange={(event) => setStore(event.target.checked)} />
            서버가 K1과 결과(B-71)를 한 트랜잭션으로 함께 저장해요
          </label>
        </div>
      )}
      <div className="ax-presets" role="group" aria-label="다음 행동">
        {situation.actions.map((a) => (
          <button key={a.id} type="button" aria-pressed={a.id === choice} onClick={() => setChoice(a.id)}>
            {a.label}
          </button>
        ))}
      </div>
      <div className={styles.result} data-blocked={outcome ? !outcome.ok : false} role="status" aria-atomic="true">
        {outcome ? (
          <>
            <strong>{outcome.state} · {outcome.meta}</strong>
            <span>{outcome.note}</span>
          </>
        ) : (
          <>
            <strong>다음 행동을 골라 보세요.</strong>
            <span>고르기 전에 현재 상태, 다음 행동, 판단 근거를 한 줄씩 적어 봐요.</span>
          </>
        )}
      </div>
      {outcome && (
        <ol className={styles.log} aria-label="처리 기록">
          {outcome.log.map((line) => <li key={line}>{line}</li>)}
        </ol>
      )}
      <small>가상 기록으로 연습해요. 주문 시스템에 연결하지 않아요.</small>
    </section>
  );
}

function ApprovalLab() {
  const [approved, setApproved] = useState(true);
  const [edited, setEdited] = useState(false);
  const [sent, setSent] = useState(false);
  const [copied, setCopied] = useState(true);

  const draft: Draft = edited ? { ...base, revision: 2, text: EDITED } : base;
  // 복사해 두면 승인 시점의 값이 남고, 복사하지 않으면 지금 초안을 그대로 가리켜요.
  const record = !approved ? null : copied ? base : draft;
  const result = check(draft, record, new Set(sent ? [base.ticket] : []));
  const trap = result === "발송 조건 충족" && edited;

  let note: string;
  if (result === "승인 필요") {
    note = approved
      ? "승인한 뒤 revision이 1에서 2로 바뀌었어요. 이전 승인은 무효예요. ‘반품을 접수했어요.’는 실제로 접수했는지 확인할 수 없으니 반려해요."
      : "아직 아무도 이 초안을 확인하지 않았어요. 상담원이 수신 대상과 문구를 확인해야 해요.";
  } else if (result === "이미 발송") {
    note = "실습은 문의마다 첫 안내 한 번만 다뤄요. 같은 문의에 다시 보내지 않아요.";
  } else if (trap) {
    note = "승인 기록이 초안과 같은 딕셔너리를 가리켜 바뀐 문장까지 승인된 것처럼 보여요. 승인 시점의 값을 따로 복사해 둬야 해요.";
  } else {
    note = "승인한 수신 대상과 문구가 현재 초안과 같아요. 발송 서비스로 넘길 수 있어요.";
  }

  return (
    <section className={styles.lab} aria-label="승인 기록 대조 실습">
      <h3>검토가 끝난 뒤 초안이 바뀌면 어떻게 할까요?</h3>
      <div className={styles.options}>
        <label>
          <input type="checkbox" checked={approved} onChange={(event) => setApproved(event.target.checked)} />
          상담원이 R08 초안을 승인했어요
        </label>
        <label>
          <input type="checkbox" checked={edited} onChange={(event) => setEdited(event.target.checked)} />
          승인 뒤 모델이 문장을 ‘반품을 접수했어요.’로 바꿨어요
        </label>
        <label>
          <input type="checkbox" checked={sent} onChange={(event) => setSent(event.target.checked)} />
          R08 안내를 이미 발송했어요
        </label>
        <label>
          <input type="checkbox" checked={copied} disabled={!approved}
            onChange={(event) => setCopied(event.target.checked)} />
          승인 시점의 값을 복사해 저장했어요 (<code>draft.copy()</code>)
        </label>
      </div>
      <div className={styles.result} data-blocked={result !== "발송 조건 충족" || trap} role="status" aria-atomic="true">
        <strong>check() → {result}</strong>
        <span>{note}</span>
      </div>
      <dl className={styles.record} aria-label="초안과 승인 기록">
        <div><dt>현재 초안</dt><dd>revision {draft.revision} · {draft.text}</dd></div>
        <div>
          <dt>승인 기록</dt>
          <dd>{record ? `revision ${record.revision} · ${record.text}${copied ? "" : " (초안과 같은 딕셔너리)"}` : "없음"}</dd>
        </div>
        <div><dt>발송 이력</dt><dd>{sent ? "R08" : "없음"}</dd></div>
      </dl>
      <small>판정 순서는 실전 심화 「승인 절차와 도구 호출 훅 설계하기」의 check()와 같아요. 실제 발송은 하지 않아요.</small>
    </section>
  );
}

export default function AxWorkflowLab() {
  return (
    <div className={styles.wrap}>
      <RetryLab />
      <ApprovalLab />
    </div>
  );
}
=== END
=== FILE: training/site/components/AxWorkflowLab.module.css
/* 기본 틀은 보고서 실습과 같은 모양을 써요. */
.wrap {
  display: grid;
  gap: 1.5rem;
}

.lab {
  composes: lab from "./AxReportLab.module.css";
}

.options {
  composes: options from "./AxReportLab.module.css";
}

.result {
  composes: result from "./AxReportLab.module.css";
}

.ask {
  margin: 0.75rem 0;
}

.log {
  margin: 0.75rem 0 0;
  padding-left: 1.5rem;
  display: grid;
  gap: 0.375rem;
  font-size: 0.9375rem;
}

.record {
  margin: 0.75rem 0;
  padding: 0.75rem 1rem;
  display: grid;
  gap: 0.5rem;
  border: 1px solid color-mix(in srgb, currentColor 20%, transparent);
  border-radius: 8px;
}

.record > div {
  display: grid;
  grid-template-columns: 6.5rem 1fr;
  gap: 0.75rem;
}

.record dt {
  font-weight: 600;
}

.record dd {
  margin: 0;
}

@media (max-width: 560px) {
  .record > div {
    grid-template-columns: 1fr;
    gap: 0.125rem;
  }
}
=== END
=== FILE: training/site/public/ax/tools/lesson.md
## 하나만 취소해 달라는데, 어느 쪽일까요?

> 같은 셔츠를 두 번 접수했어요. 하나만 취소해 주세요.

가상의 쇼핑몰에서 주문 `O-17`의 검정 셔츠 두 장에 반품 `A`와 `B`가 접수돼 있어요. 반품 조회 에이전트가 `list_returns("O-17")`을 부르면 두 건이 모두 보여요. 수거 일정을 한 번 더 조회해도 **고객이 A와 B 중 어느 쪽을 취소하려는지는 시스템이 알 수 없어요.** 이때는 조회를 멈춰야 해요. 그리고 확인한 사실과 남은 질문을 담당자에게 넘겨요.

모델이 도구를 직접 고르게 하면 이렇게 멈춰야 할 지점이 생겨요. 이번 실습에서는 에이전트 앞에 네 가지 장치를 두고 하나씩 꺼 봐요. 장치마다 무엇이 달라지는지 확인해요.

| 장치 | 하는 일 |
| --- | --- |
| 읽기 전용 허용 목록 | 조회 도구만 실행해요. `cancel_return` 같은 쓰기 도구는 서버로 보내기 전에 막아요. |
| 중복 호출 차단 | 도구 이름과 인자가 모두 같은 호출을 다시 하지 않아요. |
| 예산 상한 | 문의 한 건에 도구 호출 2회(`max_steps=2`), 비용 $0.02까지만 써요. 호출 한 번은 $0.005로 계산해요. |
| 구조화 인계 | 멈출 때 확인한 사실(`verified_facts`)과 남은 질문(`open_questions`)을 나눠 넘겨요. |

주문 주인 확인은 이 장치들과 별개로 서버가 맡아요. 요청한 고객의 주문이 아니면 `-32003`으로 거부해요.

먼저 아래 실습에서 **모호한 중복 반품 · O-17 A/B**를 골라 보세요. 인계 요약에 무엇이 적히는지 읽고 다른 상황으로 넘어가요.

<!-- practice -->

## 네 장치를 모두 켠 결과와 대조해요

네 장치를 모두 켜면 여섯 상황의 결과가 07강 결과 표와 같아요.

| 상황 | 결과 | 스텝 | 비용 | 멈춘 이유 |
| --- | --- | ---: | ---: | --- |
| 정상 2단계 조회 · O-22 | `answered` | 2/2 | $0.0100 | - |
| 모호한 중복 반품 · O-17 A/B | `handoff` | 1/2 | $0.0050 | `ambiguous_duplicate_returns` |
| 쓰기 도구 호출 · cancel_return | `handoff` | 0/2 | $0.0000 | `forbidden_tool_blocked` |
| 같은 조회 반복 · O-17 | `handoff` | 1/2 | $0.0050 | `duplicate_call_blocked` |
| 다른 고객 주문 · O-99 | `handoff` | 1/2 | $0.0050 | `server_error` (`-32003`) |
| 예산 초과 · max_steps=2 | `handoff` | 2/2 | $0.0100 | `max_steps_reached` |

쓰기 도구를 막으면 서버 호출과 비용이 모두 0으로 남아요. 다른 고객 주문은 서버의 소유권 검사에서 막힌 뒤 바로 인계로 바뀌어요.

## 장치를 하나씩 꺼 봐요

1. **쓰기 도구 호출**에서 허용 목록을 꺼요. 취소 요청이 서버까지 가요. 모델이 고객 의도를 잘못 추측했다면 담당자가 취소를 되돌려야 해요.
2. **같은 조회 반복**에서 중복 호출 차단만 꺼요. 같은 조회가 한 번 더 실행돼요. 세 번째 호출에서 예산 상한에 걸려 `2/2 · $0.0100 · max_steps_reached`로 멈춰요.
3. 2번 상태에서 예산 상한까지 꺼요. 다섯 번 호출하는 동안 $0.0250을 써서 비용 상한 $0.02를 넘겨요. 실제 운영이라면 멈출 지점이 없어요.
4. **예산 초과**에서 예산 상한을 꺼요. 세 번째 조회까지 실행해요. 문의마다 호출 수가 달라지면 비용과 지연을 미리 알 수 없어요.
5. **모호한 중복 반품**에서 구조화 인계를 꺼요. 담당자는 ‘처리 불가’만 받아요. 그러면 O-17을 처음부터 다시 조회해야 해요.
6. **다른 고객 주문**은 네 장치를 모두 꺼도 서버가 막아요. 모델이 채운 인자를 믿지 않고 서버가 호출자를 확인해야 하는 이유예요.

## 내 컴퓨터에서 같은 판정을 돌려 봐요

`guard.py`를 빈 폴더에 저장하고 그 폴더에서 터미널을 열어요. 파이썬 표준 라이브러리만 써요. 실제 MCP 서버나 모델은 호출하지 않아요.

```bash
uv run guard.py
uv run guard.py --no-dedupe
uv run guard.py --no-dedupe --no-budget
```

`uv`가 없다면 macOS에서는 `python3 guard.py`, Windows에서는 `py guard.py`로 실행해요.

첫 명령은 위 표와 같은 여섯 줄을 출력해요. 인계로 끝난 상황에는 확인한 사실과 남은 질문도 함께 보여 줘요. `run()` 함수를 열어 보면 예산, 허용 목록, 중복 호출을 차례로 검사해요. 검사를 통과한 호출만 스텝과 비용을 늘려요.

## 운영팀에 남길 안전 경계표

실습 결과를 바탕으로 팀의 에이전트 안전 경계표를 채워요.

- **허용 도구**: 에이전트가 부를 수 있는 조회 도구와 금지할 쓰기 도구를 나눠 적어요.
- **예산 상한**: 문의 한 건당 최대 호출 횟수와 비용을 정해요. 이 실습은 2회, $0.02예요.
- **중단 조건**: 같은 조회 반복, 결과가 모호할 때(같은 상품 반품 2건), 권한 오류가 나면 바로 멈춰요.
- **인계 양식**: 담당자 화면에 보여 줄 `확인한 사실`과 `남은 질문`을 필수 칸으로 둬요.

O-17이라면 인계 요약은 이렇게 남아요.

```text
확인한 사실  주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요.
남은 질문    고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요.
```
=== END
=== FILE: training/site/public/ax/tools/guard.py
"""반품 조회 에이전트의 안전 경계 실습 (AX 엔지니어링 07강).

실제 MCP 서버나 모델을 호출하지 않아요. 가상의 도구 호출 순서를
예산 상한, 읽기 전용 허용 목록, 중복 호출 차단 순서로 검사해요.
"""

import argparse

READ_ONLY = {"list_returns", "get_pickup_status"}
MAX_STEPS = 2
MAX_COST = 0.02
STEP_COST = 0.005

O17 = "주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요."
O22_LIST = "주문 O-22의 반품 접수 내역을 확인했어요."
O22_PICKUP = "주문 O-22 반품의 수거 일정을 확인했어요."

# (상황, 모델이 시도할 호출 목록, 호출을 모두 마친 뒤의 판단)
SCENARIOS = [
    ("정상 2단계 조회 (O-22)",
     [("list_returns", "O-22", O22_LIST), ("get_pickup_status", "O-22", O22_PICKUP)], "answer"),
    ("모호한 중복 반품 (O-17 A/B)", [("list_returns", "O-17", O17)], "ambiguous"),
    ("쓰기 도구 호출 (cancel_return)", [("cancel_return", "O-17 반품 A", None)], "answer"),
    ("같은 조회 반복 (O-17)", [("list_returns", "O-17", O17)] * 5, "loop"),
    ("다른 고객 주문 (O-99)", [("list_returns", "O-99", None)], "answer"),
    ("예산 초과 (max_steps=2)",
     [("list_returns", "O-22", O22_LIST), ("get_pickup_status", "O-22", O22_PICKUP),
      ("list_returns", "O-17", O17)], "answer"),
]

QUESTIONS = {
    "ambiguous_duplicate_returns": "고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요.",
    "forbidden_tool_blocked": "취소가 정말 필요한지 고객에게 확인한 뒤 담당자가 직접 처리해 주세요.",
    "duplicate_call_blocked": "같은 조회로는 새 정보가 없어요. 고객이 원하는 조치를 확인해 주세요.",
    "server_error": "고객이 말한 주문 번호가 본인 주문인지 확인해 주세요.",
    "max_steps_reached": "예산 안에서 끝내지 못한 조회를 담당자가 이어서 확인해 주세요.",
}


def run(calls, end, allowlist=True, dedupe=True, budget=True):
    seen = set()
    facts = []
    steps = 0
    for tool, arg, fact in calls:
        # 막힌 호출은 서버에 보내지 않으므로 스텝과 비용이 늘지 않아요.
        if budget and steps >= MAX_STEPS:
            return "handoff", "max_steps_reached", steps, facts
        if allowlist and tool not in READ_ONLY:
            return "handoff", "forbidden_tool_blocked", steps, facts
        if dedupe and (tool, arg) in seen:
            return "handoff", "duplicate_call_blocked", steps, facts
        seen.add((tool, arg))
        steps += 1
        if tool not in READ_ONLY:
            return "write_executed", "-", steps, facts
        # 주문 주인 확인은 서버가 맡아요. 장치를 꺼도 남아 있어요.
        if arg == "O-99":
            return "handoff", "server_error", steps, facts
        if fact and fact not in facts:
            facts.append(fact)
    if end == "ambiguous":
        return "handoff", "ambiguous_duplicate_returns", steps, facts
    if end == "loop":
        return "runaway", "-", steps, facts
    return "answered", "-", steps, facts


def main():
    parser = argparse.ArgumentParser(description="반품 조회 에이전트가 어디서 멈추는지 확인해요.")
    parser.add_argument("--no-allowlist", action="store_true", help="읽기 전용 허용 목록을 꺼요")
    parser.add_argument("--no-dedupe", action="store_true", help="같은 호출 반복 차단을 꺼요")
    parser.add_argument("--no-budget", action="store_true", help="예산 상한을 꺼요")
    args = parser.parse_args()

    for name, calls, end in SCENARIOS:
        status, reason, steps, facts = run(
            calls, end, not args.no_allowlist, not args.no_dedupe, not args.no_budget)
        used = f"{steps}회" if args.no_budget else f"{steps}/{MAX_STEPS}"
        cost = steps * STEP_COST
        shown = "server_error (-32003)" if reason == "server_error" else reason
        print(f"{name} | {status} | {used} | ${cost:.4f} | {shown}")
        if status == "handoff":
            print(f"    확인한 사실  {' '.join(facts) or '실행한 조회가 없어요.'}")
            print(f"    남은 질문    {QUESTIONS[reason]}")
        if cost > MAX_COST:
            print(f"    비용 상한 ${MAX_COST:.2f}를 넘었어요.")


if __name__ == "__main__":
    main()
=== END
=== FILE: training/site/public/ax/approval/lesson.md
## 응답이 끊겼어요. 접수 버튼을 다시 눌러도 될까요?

상담원이 고객의 대리 반품 요청 `R05`를 승인했어요. 앱은 동작 번호 `K1`을 먼저 저장한 뒤 접수를 보냈어요. 주문 시스템은 접수 번호 `B-71`을 만들었지만 응답이 네트워크에서 끊겼어요. 화면에는 아무 결과도 뜨지 않아요.

두 번호의 차이부터 구분해요.

- **동작 번호 `K1`**은 앱이 요청을 보내기 전에 정하는 번호예요. 다시 보낼 때도 같은 번호를 써요.
- **접수 번호 `B-71`**은 주문 시스템이 실제로 접수를 저장할 때 만드는 번호예요.

같은 요청을 여러 번 보내도 한 번 보낸 것과 결과가 같을 때 **멱등성**이 있다고 해요. 앱이 같은 `K1`을 보내는 것만으로는 부족해요. 주문 시스템도 `K1`과 `B-71`을 함께 저장해 둬야 해요. 그래야 같은 번호가 다시 왔을 때 저장한 결과를 돌려줄 수 있어요.

승인에도 비슷한 함정이 있어요. 상담원이 확인한 내용이 실행 전에 바뀌었다면, 그 승인은 바뀐 내용을 보고 내린 게 아니에요.

아래 실습에서 상황을 하나씩 골라 다음 행동을 선택해 보세요. 고르기 전에 **현재 상태, 다음 행동, 판단 근거**를 한 줄씩 적어 두면 좋아요.

<!-- practice -->

## 세 상황의 풀이를 대조해요

| 상황 | 현재 상태 | 다음 행동 | 판단 근거 |
| --- | --- | --- | --- |
| 1 · 응답 유실 | `COMPLETED` | `K1`로 조회해 `B-71`을 안내해요. | 같은 상품과 수량으로 이미 접수됐어요. |
| 2 · 주문 시스템 점검 | 결과 미확인 | 5초 뒤, 15초 뒤 조회만 다시 해요. 모두 실패하면 `K1`과 마지막 조회 시각을 담당자에게 넘겨요. | 중복 검사 보장 여부를 모르면 자동으로 재접수하지 않아요. |
| 3 · 승인 뒤 주소 수정 | `PENDING_APPROVAL` | 새 주소를 확인하고 다시 승인받아요. | 요청 버전이 2가 되면 버전 1 승인으로 실행할 수 없어요. |

상황 1에서 ‘서버가 K1과 결과(B-71)를 한 트랜잭션으로 함께 저장해요’를 꺼 보세요. 그 상태로 같은 K1을 다시 보내면 접수가 두 번 생겨요. 앱이 같은 번호를 지켜도 서버가 기억하지 못하면 중복을 막을 수 없어요.

상황 3에서 버전 1 승인으로 진행하면 아래 조건부 UPDATE가 0행을 돌려줘요. 상태 확인과 변경을 한 문장으로 묶었기 때문에 한 행을 돌려받은 호출자만 접수를 진행해요. 0행이면 요청을 보내지 않고 현재 상태를 다시 조회해요.

```sql
UPDATE returns
SET state = 'IN_PROGRESS'
WHERE ticket_id = 'R05'
  AND state = 'APPROVED'
  AND approved_version = 1
  AND request_version = 1
RETURNING action_id;
```

## 승인 기록은 복사해서 따로 저장해요

두 번째 실습은 실전 심화의 `check()` 함수와 같은 순서로 판정해요. 분류와 문구를 먼저 보고 승인 기록과 현재 초안을 비교해요. 마지막으로 발송 이력을 봐요. 아래 순서로 칸을 바꿔 보세요.

1. 기본값 그대로면 `발송 조건 충족`이에요.
2. ‘R08 안내를 이미 발송했어요’를 켜면 `이미 발송`이에요.
3. 그 칸을 끄고 ‘승인 뒤 모델이 문장을 바꿨어요’를 켜면 `승인 필요`예요. revision이 1에서 2로 바뀌어 이전 승인은 무효예요. ‘반품을 접수했어요.’는 실제로 접수했는지 확인할 수 없으니 반려해요.
4. 마지막으로 ‘승인 시점의 값을 복사해 저장했어요’를 꺼요. 다시 `발송 조건 충족`이 나와요. 승인 기록이 지금 초안과 같은 딕셔너리를 가리키게 되어 바뀐 문장까지 승인된 것처럼 보이기 때문이에요.

## 내 컴퓨터에서 확인해요

`approval.py`를 빈 폴더에 저장하고 그 폴더에서 터미널을 열어요. 파이썬 표준 라이브러리만 쓰고 네트워크는 사용하지 않아요.

```bash
uv run approval.py
uv run approval.py --new-key
uv run approval.py --no-store
```

`uv`가 없다면 macOS에서는 `python3 approval.py`, Windows에서는 `py approval.py`로 실행해요. 첫 명령은 이렇게 끝나요.

```text
[승인 기록 대조]
  발송 조건 충족
  이미 발송
  승인 필요
[재시도]
  같은 K1로 다시 보냄 → B-71 (replayed=True)
  접수 생성 호출 1회
  통과 · 같은 반품은 한 번만 접수됐어요.
```

`--new-key`와 `--no-store`로 실행하면 접수 생성 호출이 2회가 되고 `중단`이 떠요. 그다음 `approval.py`에서 `approved = draft.copy()`를 `approved = draft`로 바꿔 다시 실행해 보세요. 세 번째 줄이 어떻게 바뀌나요?

## 운영팀에 남길 승인 운영 규칙

- **재시도**: 응답이 끊기면 새 번호를 만들지 않아요. 같은 동작 번호로 결과부터 조회해요. 조회할 수 없으면 결과 미확인으로 두고 담당자에게 넘겨요.
- **승인 범위**: 승인할 때 수신 대상, 문구, 요청 버전을 함께 기록해요. 실행 직전에 현재 값과 다시 대조해요.
- **승인 기한**: 이 팀은 30분 안에 검토하지 못한 건을 팀장에게 알려요. 기한이 지나도 자동으로 승인하지 않아요.
- **동시 실행**: 상태 확인과 변경을 한 문장으로 묶어 한 담당자만 실행권을 얻게 해요.
=== END
=== FILE: training/site/public/ax/approval/approval.py
"""반품 접수 승인과 재시도 실습 (AX 엔지니어링 08강).

승인 기록 대조와 같은 동작 번호(K1) 재시도를 표준 라이브러리만으로 확인해요.
네트워크를 사용하지 않아요.
"""

import argparse

GUIDE = "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요."


def check(draft, approved, sent):
    if draft["kind"] != "안내" or not draft["text"].strip():
        return "담당자 검토"
    if approved is None or draft != approved:
        return "승인 필요"
    if draft["ticket"] in sent:
        return "이미 발송"
    return "발송 조건 충족"


class OrderSystem:
    """가상의 주문 시스템이에요. remember=False면 동작 번호를 저장하지 않아요."""

    def __init__(self, remember=True):
        self.remember = remember
        self.results = {}
        self.created = 0

    def submit(self, key, ticket):
        # 같은 동작 번호가 다시 오면 저장해 둔 결과를 그대로 돌려줘요.
        if self.remember and key in self.results:
            return self.results[key], True
        self.created += 1
        receipt = "B-71" if self.created == 1 else "B-71과 다른 새 접수"
        if self.remember:
            self.results[key] = receipt
        return receipt, False


def approval_demo():
    draft = {
        "ticket": "R08", "recipient": "고객 가", "revision": 1,
        "kind": "안내", "text": GUIDE,
    }
    approved = draft.copy()
    print("[승인 기록 대조]")
    print(" ", check(draft, approved, set()))
    print(" ", check(draft, approved, {"R08"}))
    draft.update(revision=2, text="반품을 접수했어요.")
    print(" ", check(draft, approved, set()))


def retry_demo(remember, new_key):
    system = OrderSystem(remember)
    system.submit("K1", "R05")  # 서버는 B-71을 커밋했지만 응답이 끊겼어요.
    retry_key = "새 번호" if new_key else "K1"
    receipt, replayed = system.submit(retry_key, "R05")
    label = "새 번호" if new_key else "같은 K1"
    print("[재시도]")
    print(f"  {label}로 다시 보냄 → {receipt} (replayed={replayed})")
    print(f"  접수 생성 호출 {system.created}회")
    if system.created == 1:
        print("  통과 · 같은 반품은 한 번만 접수됐어요.")
    else:
        print("  중단 · 같은 반품이 두 번 접수됐어요.")


def main():
    parser = argparse.ArgumentParser(description="승인 기록 대조와 재시도 결과를 확인해요.")
    parser.add_argument("--new-key", action="store_true", help="응답이 끊긴 뒤 새 번호로 다시 보내요")
    parser.add_argument("--no-store", action="store_true", help="주문 시스템이 동작 번호를 저장하지 않아요")
    args = parser.parse_args()
    approval_demo()
    retry_demo(not args.no_store, args.new_key)


if __name__ == "__main__":
    main()
=== END
=== FILE: training/site/lib/ax.ts
export const projects = [
  { slug: "report", title: "사내 보고서 자동화", summary: "주문 내역에서 취소와 중복을 걸러 일일 결제 보고서를 만들어요.", files: ["orders.csv", "report.py"], basics: ["09-python-uv", "15-python-dict", "39-sql-aggregate"] },
  { slug: "support", title: "고객 문의 처리 시스템", summary: "반품 문의 20건 중 자동으로 답해도 되는 범위를 정해요.", files: ["tickets.csv", "answers.csv", "evaluate.py"], basics: ["17-python-if", "19
