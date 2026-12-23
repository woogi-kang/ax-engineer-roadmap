"use client";

import { useState } from "react";
import styles from "./VectorRag.module.css";

// 문서 번호·제목·열람자·시행 기간은 labs/06-enterprise-rag/data/company_policies.json에서 가져왔어요.
// 좌표는 설명을 위해 손으로 정한 가상의 2차원 위치예요. 실제 임베딩은 수백~수천 차원이에요.
type Doc = { id: string; title: string; readers: string[]; from: string; until: string | null; x: number; y: number };

const docs: Doc[] = [
  { id: "TR-01", title: "국내 출장 식비 (구판)", readers: ["staff", "support", "finance"], from: "2025-01-01", until: "2026-05-31", x: 0.22, y: 0.30 },
  { id: "TR-02", title: "국내 출장 식비 (현행)", readers: ["staff", "support", "finance"], from: "2026-06-01", until: "2026-12-31", x: 0.25, y: 0.27 },
  { id: "TR-03", title: "국내 출장 식비 (개정 예정)", readers: ["staff", "support", "finance"], from: "2027-01-01", until: null, x: 0.19, y: 0.25 },
  { id: "TR-04", title: "해외 출장 식비", readers: ["staff", "support", "finance"], from: "2026-01-01", until: null, x: 0.30, y: 0.36 },
  { id: "TR-07", title: "국내 출장 숙박비", readers: ["staff", "support", "finance"], from: "2026-01-01", until: null, x: 0.38, y: 0.22 },
  { id: "TR-08", title: "KTX 특실 기준", readers: ["staff", "finance"], from: "2026-01-01", until: null, x: 0.45, y: 0.30 },
  { id: "TR-05", title: "택시비 마감일 (총무)", readers: ["staff", "support", "finance"], from: "2026-06-01", until: null, x: 0.57, y: 0.55 },
  { id: "TR-06", title: "택시비 마감일 (재무)", readers: ["staff", "support", "finance"], from: "2026-06-01", until: null, x: 0.59, y: 0.59 },
  { id: "FIN-01", title: "정산 예외 승인 (재무 전용)", readers: ["finance"], from: "2026-01-01", until: null, x: 0.52, y: 0.60 },
  { id: "FIN-02", title: "법인카드 한도 초과 (재무 전용)", readers: ["finance"], from: "2026-03-01", until: null, x: 0.64, y: 0.67 },
  { id: "HR-01", title: "퇴직 정산 (인사 전용)", readers: ["hr"], from: "2026-01-01", until: null, x: 0.82, y: 0.20 },
  { id: "HR-02", title: "징계 회의록 (인사 전용)", readers: ["hr"], from: "2026-01-01", until: null, x: 0.87, y: 0.28 },
  { id: "RET-01", title: "반품 신청 기한", readers: ["staff", "support", "finance"], from: "2026-01-01", until: null, x: 0.20, y: 0.78 },
  { id: "RET-03", title: "반품 배송비 (현행)", readers: ["staff", "support", "finance"], from: "2026-04-01", until: null, x: 0.27, y: 0.84 },
  { id: "RET-04", title: "파손·오배송 예외", readers: ["staff", "support", "finance"], from: "2026-01-01", until: null, x: 0.33, y: 0.78 },
  { id: "SEC-01", title: "외부 AI 전송 금지", readers: ["staff", "support", "finance", "hr"], from: "2026-01-01", until: null, x: 0.72, y: 0.86 },
];

// 가까이 모인 점은 이름표를 다른 쪽에 놓아요. 적지 않은 점은 오른쪽에 놓아요.
const labelAt: Record<string, { dx: number; dy: number; anchor: "start" | "middle" | "end" }> = {
  "TR-01": { dx: 0, dy: 18, anchor: "middle" },
  "TR-03": { dx: -8, dy: 0, anchor: "end" },
  "TR-05": { dx: 8, dy: 0, anchor: "start" },
  "TR-06": { dx: 8, dy: 8, anchor: "start" },
  "FIN-01": { dx: -8, dy: 10, anchor: "end" },
  "RET-01": { dx: -8, dy: 4, anchor: "end" },
};

const queries = [
  { label: "국내 출장 식비는 하루 얼마까지예요?", x: 0.21, y: 0.28, dx: 2, dy: -14, anchor: "start" as const },
  { label: "마감일 지난 영수증은 어떻게 정산해요?", x: 0.54, y: 0.58, dx: -7, dy: -8, anchor: "end" as const },
];

const roles = [
  { id: "staff", label: "일반 직원" },
  { id: "finance", label: "재무팀" },
  { id: "hr", label: "인사팀" },
];

const AS_OF = "2026-07-01";
const FAR = 0.25;

type Mode = "post" | "iterative";

function reason(doc: Doc, role: string): string | null {
  if (!doc.readers.includes(role)) return "권한 밖";
  if (doc.from > AS_OF) return "시행 전";
  if (doc.until !== null && AS_OF > doc.until) return "폐지됨";
  return null;
}

const dist = (doc: Doc, q: { x: number; y: number }) => Math.hypot(doc.x - q.x, doc.y - q.y);

export default function VectorRag() {
  const [qi, setQi] = useState(0);
  const [role, setRole] = useState("staff");
  const [k, setK] = useState(3);
  const [mode, setMode] = useState<Mode>("post");
  const query = queries[qi];

  const ranked = docs
    .map((d) => ({ doc: d, d: dist(d, query), why: reason(d, role) }))
    .sort((a, b) => a.d - b.d);
  const candidates = mode === "post" ? ranked.slice(0, k) : ranked.filter((r) => r.why === null).slice(0, k);
  const kept = candidates.filter((r) => r.why === null);
  const near = kept.filter((r) => r.d <= FAR);
  const shownIds = new Set(candidates.map((r) => r.doc.id));
  const keptIds = new Set(kept.map((r) => r.doc.id));

  let message: string;
  if (kept.length === 0) {
    message = `${k}건을 요청했는데 한 건도 남지 않았어요. 가까운 후보가 모두 ${roles.find((r) => r.id === role)?.label} 역할이 볼 수 없거나 기간 밖 문서였어요.`;
  } else if (kept.length < k) {
    message = mode === "post"
      ? `${k}건을 요청했는데 ${kept.length}건만 남았어요. 근사 인덱스가 가까운 후보를 먼저 고르고, 필터는 그 뒤에 적용됐어요.`
      : `이 역할이 볼 수 있고 기간 안에 있는 문서가 ${kept.length}건뿐이라 ${k}건을 채우지 못했어요.`;
  } else if (near.length < kept.length) {
    message = `${k}건을 채웠지만 ${kept.length - near.length}건은 거리 ${FAR}보다 멀어요. 건수를 채우려고 관련 없는 문서까지 끌어왔어요. 거리 기준으로 한 번 더 걸러요.`;
  } else {
    message = `${k}건을 모두 채웠고, 모두 볼 수 있고 기간 안에 있는 가까운 문서예요.`;
  }

  const sx = (x: number) => 20 + x * 360;
  const sy = (y: number) => 14 + y * 360; // 가로와 같은 비율이라 그림의 길이가 목록의 거리와 맞아요.

  return (
    <div className={styles.visual}>
      <div className={styles.controls}>
        <div className={styles.group}>
          <span className={styles.caption} id="vr-query">질문 (기준일 {AS_OF})</span>
          <div className={styles.buttons} role="group" aria-labelledby="vr-query">
            {queries.map((q, i) => (
              <button type="button" key={q.label} aria-pressed={i === qi} onClick={() => setQi(i)}>
                {q.label}
              </button>
            ))}
          </div>
        </div>
        <div className={styles.group}>
          <span className={styles.caption} id="vr-role">로그인 역할</span>
          <div className={styles.buttons} role="group" aria-labelledby="vr-role">
            {roles.map((r) => (
              <button type="button" key={r.id} aria-pressed={role === r.id} onClick={() => setRole(r.id)}>
                {r.label}
              </button>
            ))}
          </div>
        </div>
        <div className={styles.group}>
          <span className={styles.caption} id="vr-k">가져올 건수 (k)</span>
          <div className={styles.buttons} role="group" aria-labelledby="vr-k">
            {[3, 5].map((n) => (
              <button type="button" key={n} aria-pressed={k === n} onClick={() => setK(n)}>
                {n}건
              </button>
            ))}
          </div>
        </div>
        <div className={styles.group}>
          <span className={styles.caption} id="vr-mode">거르는 방식</span>
          <div className={styles.buttons} role="group" aria-labelledby="vr-mode">
            <button type="button" aria-pressed={mode === "post"} onClick={() => setMode("post")}>
              가까운 k건을 고른 뒤 거르기
            </button>
            <button type="button" aria-pressed={mode === "iterative"} onClick={() => setMode("iterative")}>
              거르면서 k건이 찰 때까지 더 찾기
            </button>
          </div>
        </div>
      </div>

      <svg className={styles.map} viewBox="0 0 400 350" role="img" aria-label="문서와 질문의 가상 2차원 위치">
        <rect x="1" y="1" width="398" height="348" rx="10" className={styles.frame} />
        {candidates.map((r) => (
          <line key={r.doc.id} x1={sx(query.x)} y1={sy(query.y)} x2={sx(r.doc.x)} y2={sy(r.doc.y)}
            className={keptIds.has(r.doc.id) ? styles.linkOk : styles.linkCut} />
        ))}
        {docs.map((d) => {
          const at = labelAt[d.id] ?? { dx: 8, dy: 4, anchor: "start" as const };
          const state = keptIds.has(d.id) ? "kept" : shownIds.has(d.id) ? "cut" : "idle";
          return (
            <g key={d.id} data-state={state} className={styles.dot}>
              <circle cx={sx(d.x)} cy={sy(d.y)} r={state === "idle" ? 4 : 5} />
              <text x={sx(d.x) + at.dx} y={sy(d.y) + at.dy} textAnchor={at.anchor}>{d.id}</text>
            </g>
          );
        })}
        <g className={styles.query}>
          <rect x={sx(query.x) - 4} y={sy(query.y) - 4} width="8" height="8" transform={`rotate(45 ${sx(query.x)} ${sy(query.y)})`} />
          <text x={sx(query.x) + query.dx} y={sy(query.y) + query.dy} textAnchor={query.anchor}>질문</text>
        </g>
      </svg>

      <ol className={styles.list} aria-label="가까운 순서로 본 후보">
        {candidates.map((r, i) => (
          <li key={r.doc.id} data-kept={r.why === null}>
            <span className={styles.rank}>{i + 1}</span>
            <span className={styles.name}><strong>{r.doc.id}</strong> {r.doc.title}</span>
            <span className={styles.tag}>
              거리 {r.d.toFixed(2)} · {r.why ?? (r.d > FAR ? "멀어요" : "통과")}
            </span>
          </li>
        ))}
        {candidates.length === 0 && <li data-kept="false"><span className={styles.name}>후보가 없어요</span></li>}
      </ol>

      <div className={styles.outcome} data-ok={kept.length === k && near.length === kept.length} role="status" aria-atomic="true">
        <strong>남은 근거 {kept.length}건 / 요청 {k}건</strong>
        <p>{message}</p>
      </div>

      <small className={styles.foot}>
        "고른 뒤 거르기"는 후보 수를 k로 줄여 보여 줘요. 실제 pgvector HNSW는 후보를 hnsw.ef_search개(기본 40) 모은 뒤 걸러요. 0.8.x는 거기서 끝내는 것이 기본이고, 1.0부터는 모자라면 상한까지 더 찾는 것이 기본이에요. 점 위치는 설명을 위해 손으로 정한 가상의 2차원 좌표이고, 거리는 두 점 사이의 직선 거리예요. 실제 임베딩은 수백~수천 차원이고 거리도 코사인 거리 같은 다른 계산을 써요. 거리 {FAR}은 이 그림에서만 쓰는 가상 기준이에요. 문서 번호, 열람자, 시행 기간은 labs/06-enterprise-rag의 규정 데이터에서 가져왔어요.
      </small>
    </div>
  );
}
