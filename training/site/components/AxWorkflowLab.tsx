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
