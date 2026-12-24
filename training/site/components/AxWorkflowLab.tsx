"use client";

import { useState } from "react";
import styles from "./AxAgentLab.module.css";

// 「워크플로우 설계」 강의 Tier 1 세 상황을 작은 가상 주문 시스템으로 계산해요. 결과는 고정 문구가 아니라 아래 규칙에서 나와요.
type Server = { remember: boolean; online: boolean; created: string[]; keys: Map<string, string> };
type Step = { text: string; bad?: boolean };
type Outcome = { state: string; ok: boolean; note: string; steps: Step[]; created: number };

function makeServer(remember: boolean, online = true): Server {
  const server: Server = { remember, online, created: [], keys: new Map() };
  // 첫 요청: 서버는 B-71을 저장했지만 응답이 네트워크에서 끊겼어요.
  submit(server, "K1");
  return server;
}

function submit(server: Server, key: string) {
  const known = server.remember ? server.keys.get(key) : undefined;
  if (known) return { receipt: known, replayed: true };
  const receipt = `B-${71 + server.created.length}`;
  server.created.push(receipt);
  if (server.remember) server.keys.set(key, receipt);
  return { receipt, replayed: false };
}

const retryActions = [
  { id: "lookup", label: "K1로 처리 결과부터 조회하기" },
  { id: "same", label: "같은 K1로 다시 보내기" },
  { id: "new", label: "새 번호 K2로 다시 보내기" },
  { id: "fail", label: "실패로 처리하고 고객에게 알리기" },
] as const;
type RetryAction = (typeof retryActions)[number]["id"];

function retry(action: RetryAction, remember: boolean, online: boolean): Outcome {
  const server = makeServer(remember, online);
  const steps: Step[] = [{ text: "K1 전송 → 서버가 B-71 저장 → 응답 유실" }];
  if (action === "fail") {
    steps.push({ text: "앱이 ‘접수 실패’로 기록하고 고객에게 알려요", bad: true });
    return { state: "잘못된 안내", ok: false, created: server.created.length, steps,
      note: "응답을 못 받았을 뿐 서버에는 B-71이 있어요. 고객은 접수되지 않았다는 틀린 안내를 받아요." };
  }
  if (!server.online) {
    if (action === "lookup") {
      steps.push({ text: "5초 뒤 K1 조회 → 점검 중" }, { text: "15초 뒤 K1 조회 → 점검 중" },
        { text: "결과 미확인 유지 · K1과 마지막 조회 시각을 담당자에게 넘겨요" });
      return { state: "결과 미확인 · 담당자 인계", ok: true, created: server.created.length, steps,
        note: "점검 중에는 접수됐는지 확인할 수 없어요. 조회가 될 때까지 새로 접수하지 않아요." };
    }
    if (action === "same" && server.remember) {
      steps.push({ text: "K1 전송 → 점검 중이라 대기열에 남아요" });
      return { state: "결과 미확인 · 중복 없음", ok: true, created: server.created.length, steps,
        note: "점검이 끝나면 저장된 B-71이 돌아와 중복은 없어요. 다만 결과를 알기 전이니 고객에게 접수됐다고 안내하지 않아요." };
    }
    steps.push({ text: `${action === "same" ? "K1" : "K2"} 전송 → 점검 중이라 대기열에 남아요`, bad: true });
    return { state: "중복 위험", ok: false, created: server.created.length, steps,
      note: "점검이 끝나면 앞선 요청과 새 요청이 각각 처리될 수 있어요. 조회만 다시 시도해요." };
  }
  if (action === "lookup") {
    const found = server.remember ? server.keys.get("K1") : undefined;
    steps.push(found
      ? { text: `K1 조회 → ${found} · 승인한 상품·수량과 같아요` }
      : { text: "K1 조회 → 서버에 기록이 없어 결과를 알 수 없어요", bad: true });
    return found
      ? { state: "COMPLETED", ok: true, created: server.created.length, steps, note: `${found}을 고객에게 안내해요. 새로 보낼 필요가 없어요.` }
      : { state: "결과 미확인", ok: false, created: server.created.length, steps, note: "서버가 동작 번호를 저장하지 않으면 조회로도 확인할 수 없어요. 서버가 K1과 결과를 먼저 저장해야 해요." };
  }
  const { receipt, replayed } = submit(server, action === "same" ? "K1" : "K2");
  steps.push({ text: `${action === "same" ? "K1" : "K2"} 재전송 → ${receipt}${replayed ? " (replayed=True)" : " 새 접수"}`, bad: !replayed });
  return replayed
    ? { state: "COMPLETED", ok: true, created: server.created.length, steps, note: "서버가 K1의 결과를 기억해 B-71을 그대로 돌려줬어요." }
    : { state: "중복 접수", ok: false, created: server.created.length, steps,
      note: action === "same"
        ? "앱이 같은 번호를 지켜도 서버가 K1을 저장하지 않으면 중복을 막을 수 없어요."
        : "응답을 못 받았다고 새 번호를 만들면 서버는 다른 요청으로 처리해요." };
}

// 승인 버전 대조: 상태 확인과 변경을 한 문장으로 묶은 조건부 UPDATE와 같은 규칙이에요.
// WHERE에는 ‘승인한 버전’을 넣어요. 저장된 요청 버전이 그 사이 바뀌었으면 0행이에요.
function claim(row: { state: string; approved_version: number; request_version: number }, approved: number) {
  return row.state === "APPROVED" && row.approved_version === approved && row.request_version === approved ? 1 : 0;
}

function RetryLab() {
  const [online, setOnline] = useState(true);
  const [remember, setRemember] = useState(true);
  const [action, setAction] = useState<RetryAction>();
  const out = action ? retry(action, remember, online) : undefined;
  return (
    <section className={styles.lab} aria-label="응답 유실과 재시도 실습">
      <h3>실습 1. 응답이 끊긴 뒤 다시 눌러도 될까요?</h3>
      <p className={styles.ask}>대리 반품 요청 R05를 승인하고 동작 번호 K1로 접수를 보냈어요. 주문 시스템은 접수 번호 B-71을 저장했지만 응답이 끊겼어요.</p>
      <fieldset className={styles.guards}>
        <legend>주문 시스템 상태</legend>
        <label><input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} />서버가 K1과 결과(B-71)를 함께 저장해요</label>
        <label><input type="checkbox" checked={!online} onChange={(e) => setOnline(!e.target.checked)} />지금 주문 시스템이 점검 중이에요</label>
      </fieldset>
      <div className="ax-presets" role="group" aria-label="다음 행동">
        {retryActions.map((a) => (
          <button key={a.id} type="button" aria-pressed={a.id === action} onClick={() => setAction(a.id)}>{a.label}</button>
        ))}
      </div>
      <div className={styles.result} data-bad={out ? !out.ok : false} role="status" aria-atomic="true">
        {out ? (
          <><strong>{out.state} · 접수 생성 {out.created}회</strong><span>{out.note}</span></>
        ) : (
          <><strong>다음 행동을 골라 보세요.</strong><span>고르기 전에 현재 상태, 다음 행동, 판단 근거를 한 줄씩 적어 봐요.</span></>
        )}
      </div>
      {out && (
        <ol className={styles.log} aria-label="처리 기록">
          {out.steps.map((s, i) => <li key={i} data-bad={!!s.bad}>{s.text}</li>)}
        </ol>
      )}
    </section>
  );
}

function VersionLab() {
  const [edited, setEdited] = useState(true);
  const [reapproved, setReapproved] = useState(false);
  const requestVersion = edited ? 2 : 1;
  const approvedVersion = reapproved ? requestVersion : 1;
  const rows = claim({ state: "APPROVED", approved_version: approvedVersion, request_version: requestVersion }, approvedVersion);
  const sql = `-- 저장된 행: approved_version = ${approvedVersion}, request_version = ${requestVersion}
UPDATE returns SET state = 'IN_PROGRESS'
WHERE ticket_id = 'R06' AND state = 'APPROVED'
  AND approved_version = ${approvedVersion} AND request_version = ${approvedVersion}
RETURNING action_id;`;
  return (
    <section className={styles.lab} aria-label="승인 버전 대조 실습">
      <h3>실습 2. 승인한 뒤 고객이 주소를 바꾸면요?</h3>
      <p className={styles.ask}>회수지 변경 요청 R06(동작 번호 K3)을 버전 1(강남구)로 승인했어요. 실행 직전에 상태를 바꾸는 조건부 UPDATE가 승인 버전과 요청 버전을 함께 확인해요.</p>
      <fieldset className={styles.guards}>
        <legend>요청과 승인</legend>
        <label><input type="checkbox" checked={edited} onChange={(e) => { setEdited(e.target.checked); setReapproved(false); }} />실행 전에 고객이 주소를 마포구로 바꿨어요 (요청 버전 2)</label>
        <label><input type="checkbox" checked={reapproved} disabled={!edited} onChange={(e) => setReapproved(e.target.checked)} />상담원이 새 주소를 확인하고 다시 승인했어요</label>
      </fieldset>
      <pre className={styles.sql}><code>{sql}</code></pre>
      <div className={styles.result} data-bad={rows === 0} role="status" aria-atomic="true">
        <strong>{rows}행 · {rows ? "회수지 변경 진행" : "실행 차단 · PENDING_APPROVAL로 되돌림"}</strong>
        <span>{rows
          ? `승인 버전과 요청 버전이 같아요(버전 ${requestVersion}). 한 행을 돌려받은 호출자만 이 요청의 동작 번호 K3으로 요청을 보내요.`
          : "버전 1 승인으로는 바뀐 요청을 실행할 수 없어요. 주문 시스템에 보내지 않고 다시 승인받아요."}</span>
      </div>
    </section>
  );
}

type Draft = { ticket: string; recipient: string; revision: number; kind: string; text: string };
const GUIDE = "앱에서 내 주문을 열고 상품을 선택한 뒤 ‘반품 신청’을 눌러 주세요.";
const base: Draft = { ticket: "R08", recipient: "고객 가", revision: 1, kind: "안내", text: GUIDE };

// 실전 심화 「승인 절차와 도구 호출 훅 설계하기」의 check()와 같은 순서예요.
function check(draft: Draft, approved: Draft | null, sent: Set<string>) {
  if (draft.kind !== "안내" || !draft.text.trim()) return "담당자 검토";
  if (!approved || (Object.keys(draft) as (keyof Draft)[]).some((k) => draft[k] !== approved[k])) return "승인 필요";
  if (sent.has(draft.ticket)) return "이미 발송";
  return "발송 조건 충족";
}

function SnapshotLab() {
  const [approved, setApproved] = useState(true);
  const [changed, setChanged] = useState(false);
  const [sent, setSent] = useState(false);
  const [copied, setCopied] = useState(true);
  const draft: Draft = changed ? { ...base, revision: 2, text: "반품을 접수했어요." } : base;
  // 복사하면 승인 시점 값이 남고, 복사하지 않으면 지금 초안을 그대로 가리켜요.
  const record = !approved ? null : copied ? base : draft;
  const result = check(draft, record, new Set(sent ? ["R08"] : []));
  const trap = result === "발송 조건 충족" && changed;
  const note = result === "승인 필요"
    ? (approved ? "승인 뒤 revision이 1에서 2로 바뀌어 이전 승인은 무효예요. ‘반품을 접수했어요.’는 실제 접수 여부를 확인할 수 없으니 반려해요."
      : "아직 아무도 이 초안을 확인하지 않았어요.")
    : result === "이미 발송" ? "같은 문의에 첫 안내를 두 번 보내지 않아요."
      : trap ? "승인 기록이 초안 자체를 가리켜 바뀐 문장까지 승인된 것처럼 보여요. 승인 시점 값을 복사해 저장해야 해요."
        : "승인한 수신 대상과 문구가 현재 초안과 같아요.";
  return (
    <section className={styles.lab} aria-label="승인 기록 대조 실습">
      <h3>실습 3. 검토가 끝난 뒤 초안이 바뀌면요?</h3>
      <p className={styles.ask}>문의 R08에 보낼 반품 안내 초안이에요. 발송 직전에 분류와 문구, 승인 기록, 발송 이력을 차례로 확인해요.</p>
      <fieldset className={styles.guards}>
        <legend>초안 R08의 상태</legend>
        <label><input type="checkbox" checked={approved} onChange={(e) => setApproved(e.target.checked)} />상담원이 초안을 승인했어요</label>
        <label><input type="checkbox" checked={changed} onChange={(e) => setChanged(e.target.checked)} />승인 뒤 모델이 문장을 바꿨어요</label>
        <label><input type="checkbox" checked={sent} onChange={(e) => setSent(e.target.checked)} />R08 안내를 이미 발송했어요</label>
        <label><input type="checkbox" checked={copied} disabled={!approved} onChange={(e) => setCopied(e.target.checked)} /><span>승인 시점 값을 복사해 저장했어요 (<code>draft.copy()</code>)</span></label>
      </fieldset>
      <div className={styles.result} data-bad={result !== "발송 조건 충족" || trap} role="status" aria-atomic="true">
        <strong>check() → {result}</strong>
        <span>{note}</span>
      </div>
      <dl className={styles.handoff} aria-label="초안과 승인 기록">
        <div><dt>현재 초안</dt><dd>revision {draft.revision} · {draft.text}</dd></div>
        <div><dt>승인 기록</dt><dd>{record ? `revision ${record.revision} · ${record.text}${copied ? "" : " (초안과 같은 객체)"}` : "없음"}</dd></div>
      </dl>
    </section>
  );
}

export default function AxWorkflowLab() {
  return (
    <div>
      <RetryLab />
      <VersionLab />
      <SnapshotLab />
      <p className="ax-note">가상 주문 시스템과 승인 기록으로 연습해요. 실제 주문 시스템에 연결하거나 메시지를 보내지 않아요.</p>
    </div>
  );
}
