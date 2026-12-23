"use client";

import { useState } from "react";
import styles from "./GraphRag.module.css";

// TR-·RET- 문장은 labs/06-enterprise-rag/data/company_policies.json의 문장을 줄여 옮겼어요.
// SYS-01~03은 이 도해를 위해 만든 가상 문서예요.
const docs: { id: string; text: string }[] = [
  { id: "TR-02", text: "국내 출장 식비는 하루 3만 원까지 지급합니다." },
  { id: "TR-07", text: "국내 출장 숙박비는 1박당 12만 원까지 지원합니다. 성수기 초과는 사전 팀장 승인이 필요합니다." },
  { id: "TR-08", text: "국내 출장 철도 이동은 일반실이 원칙이며, 편도 3시간 이상 구간에서 일반실 매진 시에만 특실을 허용합니다." },
  { id: "RET-01", text: "단순 변심 반품은 상품 수령일로부터 7일 이내에 마이페이지에서 직접 접수할 수 있습니다." },
  { id: "RET-03", text: "단순 변심 반품 시 편도 배송비 3,000원이 환불 금액에서 차감됩니다." },
  { id: "RET-04", text: "상품 파손 또는 오배송이 확인된 경우 반품 배송비는 전액 회사 부담입니다." },
  { id: "SYS-01", text: "법인카드 사용 내역은 매일 밤 경비 시스템으로 자동 전송됩니다." },
  { id: "SYS-02", text: "경비 시스템은 재무팀이 운영하며, 장애 접수는 IT 서비스데스크가 받습니다." },
  { id: "SYS-03", text: "IT 서비스데스크는 평일 9시부터 18시까지 내선 1234로 연락할 수 있습니다." },
];

type Node = { id: string; label: string; x: number; y: number; group: number; match?: string[] };
const nodes: Node[] = [
  { id: "trip", label: "국내 출장", x: 70, y: 46, group: 0, match: ["국내 출장"] },
  { id: "meal", label: "식비 하루 3만 원", x: 40, y: 112, group: 0 },
  { id: "lodge", label: "숙박비 1박 12만 원", x: 100, y: 160, group: 0, match: ["숙박비"] },
  { id: "lead", label: "팀장 승인", x: 100, y: 226, group: 0 },
  { id: "rail", label: "철도 일반실 원칙", x: 30, y: 196, group: 0 },
  { id: "ret", label: "단순 변심 반품", x: 210, y: 46, group: 1, match: ["반품"] },
  { id: "days", label: "수령 후 7일", x: 165, y: 120, group: 1 },
  { id: "fee", label: "편도 3,000원", x: 250, y: 120, group: 1 },
  { id: "dmg", label: "파손·오배송", x: 190, y: 190, group: 1 },
  { id: "co", label: "회사 부담", x: 245, y: 232, group: 1 },
  { id: "card", label: "법인카드 내역", x: 350, y: 40, group: 2, match: ["법인카드"] },
  { id: "sys", label: "경비 시스템", x: 350, y: 100, group: 2, match: ["경비 시스템"] },
  { id: "fin", label: "재무팀", x: 300, y: 160, group: 2 },
  { id: "desk", label: "IT 서비스데스크", x: 375, y: 168, group: 2 },
  { id: "ext", label: "내선 1234", x: 375, y: 232, group: 2 },
];

const edges: { a: string; b: string; rel: string; doc: string }[] = [
  { a: "trip", b: "meal", rel: "식비 한도", doc: "TR-02" },
  { a: "trip", b: "lodge", rel: "숙박비 한도", doc: "TR-07" },
  { a: "lodge", b: "lead", rel: "초과 승인", doc: "TR-07" },
  { a: "trip", b: "rail", rel: "철도 기준", doc: "TR-08" },
  { a: "ret", b: "days", rel: "신청 기한", doc: "RET-01" },
  { a: "ret", b: "fee", rel: "배송비", doc: "RET-03" },
  { a: "ret", b: "dmg", rel: "예외", doc: "RET-04" },
  { a: "dmg", b: "co", rel: "배송비", doc: "RET-04" },
  { a: "card", b: "sys", rel: "자동 전송", doc: "SYS-01" },
  { a: "sys", b: "fin", rel: "운영", doc: "SYS-02" },
  { a: "sys", b: "desk", rel: "장애 접수", doc: "SYS-02" },
  { a: "desk", b: "ext", rel: "연락처", doc: "SYS-03" },
];

const communities = [
  { name: "출장 경비", summary: "국내 출장의 식비·숙박비·철도 이용 기준을 정하고, 숙박비 초과는 팀장 승인을 받아요." },
  { name: "반품", summary: "단순 변심 반품의 신청 기한과 배송비, 파손·오배송일 때 회사가 배송비를 내는 예외를 다뤄요." },
  { name: "경비 시스템 운영", summary: "법인카드 내역이 경비 시스템으로 들어오고, 재무팀이 운영하며 장애는 IT 서비스데스크가 받아요." },
];

const questions = [
  { label: "국내 출장 숙박비는 1박에 얼마까지예요?", kind: "한 문서에 답이 있는 질문", keys: ["국내", "출장", "숙박비", "1박"], need: ["12만 원"] },
  { label: "법인카드 내역이 안 들어와요. 장애는 어디에 어떻게 접수해요?", kind: "관계를 여러 번 따라가야 하는 질문", keys: ["법인카드", "내역", "장애", "접수"], need: ["IT 서비스데스크", "내선 1234"] },
  { label: "우리 문서들은 크게 어떤 주제로 나뉘어요?", kind: "문서 전체를 훑어야 하는 질문", keys: ["규정", "주제"], need: ["출장", "반품", "경비 시스템"] },
];

type Mode = "vector" | "local" | "global";
const modes: { id: Mode; label: string; index: string; query: string }[] = [
  { id: "vector", label: "벡터 검색 (가까운 2건)", index: "문서 9건마다 임베딩을 한 번씩 만들어요.", query: "질문과 가장 비슷한 문서 2건을 가져와요." },
  { id: "local", label: "관계 따라가기", index: "문서 9건마다 LLM이 엔티티와 관계를 뽑고, 엔티티마다 임베딩을 만들어요.", query: "질문에 나온 엔티티에서 출발해 정한 단계만큼 관계를 따라가며 원문을 모아요." },
  { id: "global", label: "그래프 글로벌 검색", index: "관계 따라가기와 같은 추출에 더해, 묶음(커뮤니티) 3개마다 LLM이 요약을 미리 써요.", query: "커뮤니티 요약 3개마다 부분 답을 만들고 하나로 합쳐요." },
];

function followEdges(question: string, hops: number) {
  const start = nodes.filter((n) => n.match?.some((m) => question.includes(m))).map((n) => n.id);
  const seen = new Set(start);
  const used = new Set<number>();
  let frontier = [...start];
  for (let hop = 0; hop < hops; hop++) {
    const next: string[] = [];
    edges.forEach((e, i) => {
      for (const [from, to] of [[e.a, e.b], [e.b, e.a]]) {
        if (frontier.includes(from)) {
          used.add(i);
          if (!seen.has(to)) { seen.add(to); next.push(to); }
        }
      }
    });
    frontier = next;
  }
  return { start, nodes: seen, edges: used };
}

// 좁은 화면에서는 가로와 세로를 바꿔 커뮤니티를 위아래로 쌓아요.
const wide = (n: Node) => ({ x: n.x, y: n.y });
const tall = (n: Node) => ({
  x: 44 + ((n.y - 40) / 192) * 252,
  y: n.group * 150 + 46 + (n.x - n.group * 140 - 6) * 0.72,
});

function Graph({ narrow, global, lit, start, edgeOn }: {
  narrow: boolean;
  global: boolean;
  lit: Set<string>;
  start: string[];
  edgeOn: Set<number>;
}) {
  const at = narrow ? tall : wide;
  return (
    <svg
      className={narrow ? styles.graphTall : styles.graph}
      viewBox={narrow ? "0 0 340 446" : "0 0 420 260"}
      role="img"
      aria-label="문서 9건에서 뽑은 엔티티와 관계 그래프"
    >
      {communities.map((c, i) => (
        <g key={c.name} className={styles.community} data-on={global}>
          {narrow
            ? <rect x="2" y={i * 150 + 18} width="336" height="122" rx="10" />
            : <rect x={6 + i * 140} y="18" width="128" height="236" rx="10" />}
          <text x={narrow ? 170 : 70 + i * 140} y={narrow ? i * 150 + 12 : 12} textAnchor="middle">{c.name}</text>
        </g>
      ))}
      {edges.map((e, i) => {
        const a = at(nodes.find((n) => n.id === e.a)!);
        const b = at(nodes.find((n) => n.id === e.b)!);
        return <line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} className={styles.edge} data-on={edgeOn.has(i)} />;
      })}
      {nodes.map((n) => {
        const p = at(n);
        return (
          <g key={n.id} className={styles.node} data-on={lit.has(n.id)} data-start={start.includes(n.id)}>
            <circle cx={p.x} cy={p.y} r="5" />
            <text x={p.x} y={p.y - 9} textAnchor="middle">{n.label}</text>
          </g>
        );
      })}
    </svg>
  );
}

export default function GraphRag() {
  const [qi, setQi] = useState(1);
  const [mode, setMode] = useState<Mode>("vector");
  const [hops, setHops] = useState(3);
  const q = questions[qi];
  const m = modes.find((x) => x.id === mode)!;

  let picked: string[] = [];
  let evidence = "";
  let note = "";
  let graph = { start: [] as string[], nodes: new Set<string>(), edges: new Set<number>() };
  if (mode === "vector") {
    const scored = docs.map((d) => ({ d, s: q.keys.filter((k) => d.text.includes(k)).length }));
    const top = [...scored].sort((a, b) => b.s - a.s).slice(0, 2);
    picked = top.map((t) => t.d.id);
    evidence = top.map((t) => t.d.text).join(" ");
    if (top.every((t) => t.s === 0)) note = "질문과 겹치는 단어가 있는 문서가 없어 앞 순서 두 건이 그대로 왔어요. 벡터 검색은 문서 전체 범위를 모르고 가까운 몇 건만 봐요.";
  } else if (mode === "local") {
    graph = followEdges(q.label, hops);
    const docIds = new Set([...graph.edges].map((i) => edges[i].doc));
    picked = docs.filter((d) => docIds.has(d.id)).map((d) => d.id);
    evidence = docs.filter((d) => docIds.has(d.id)).map((d) => d.text).join(" ");
    if (graph.start.length === 0) note = "질문에 그래프의 엔티티 이름이 없어 출발점을 못 정했어요. 실제 도구는 엔티티 설명의 임베딩으로 출발점을 찾지만, 주제 전체를 묻는 질문에는 출발점 하나가 맞지 않아요.";
  } else {
    picked = communities.map((c) => c.name);
    evidence = communities.map((c) => `${c.name}: ${c.summary}`).join(" ");
  }
  const missing = q.need.filter((n) => !evidence.includes(n));

  return (
    <div className={styles.visual}>
      <div className={styles.group}>
        <span className={styles.caption} id="gr-q">질문</span>
        <div className={styles.buttons} role="group" aria-labelledby="gr-q">
          {questions.map((x, i) => (
            <button type="button" key={x.label} aria-pressed={i === qi} onClick={() => setQi(i)}>
              {x.label}
            </button>
          ))}
        </div>
        <p className={styles.kind}>{q.kind}</p>
      </div>
      <div className={styles.group}>
        <span className={styles.caption} id="gr-m">검색 방식</span>
        <div className={styles.buttons} role="group" aria-labelledby="gr-m">
          {modes.map((x) => (
            <button type="button" key={x.id} aria-pressed={x.id === mode} onClick={() => setMode(x.id)}>
              {x.label}
            </button>
          ))}
        </div>
      </div>
      {mode === "local" && (
        <div className={styles.group}>
          <span className={styles.caption} id="gr-h">따라갈 단계</span>
          <div className={`${styles.buttons} ${styles.hops}`} role="group" aria-labelledby="gr-h">
            {[1, 2, 3].map((n) => (
              <button type="button" key={n} aria-pressed={n === hops} onClick={() => setHops(n)}>{n}단계</button>
            ))}
          </div>
          <p className={styles.kind}>단계를 줄이면 어느 문서가 빠질지 먼저 예상한 다음 눌러요. GraphRAG 로컬 검색은 1단계예요.</p>
        </div>
      )}

      {[false, true].map((narrow) => (
        <Graph key={String(narrow)} narrow={narrow} global={mode === "global"} lit={graph.nodes} start={graph.start} edgeOn={graph.edges} />
      ))}

      <dl className={styles.steps}>
        <div><dt>색인할 때</dt><dd>{m.index}</dd></div>
        <div><dt>답할 때</dt><dd>{m.query}</dd></div>
      </dl>

      <div className={styles.picked}>
        <strong>모델에 건넨 근거</strong>
        {mode === "global" ? (
          <ul>{communities.map((c) => <li key={c.name}><b>{c.name}</b> {c.summary}</li>)}</ul>
        ) : picked.length ? (
          <ul>{docs.filter((d) => picked.includes(d.id)).map((d) => <li key={d.id}><b>{d.id}</b> {d.text}</li>)}</ul>
        ) : (
          <p>건넨 근거가 없어요.</p>
        )}
      </div>

      <div className={styles.outcome} data-ok={missing.length === 0} role="status" aria-atomic="true">
        <strong>{missing.length === 0 ? "답에 필요한 내용이 근거에 다 있어요" : `빠진 내용: ${missing.join(", ")}`}</strong>
        <p>
          {note || (missing.length === 0
            ? mode === "local" && qi === 0 ? "답은 나오지만 식비와 철도 문서까지 같이 들어와서, 벡터 검색보다 근거가 길어요." : "이 질문에는 이 방식으로 근거를 다 모을 수 있어요."
            : mode === "local" ? `${hops}단계 안에 답이 적힌 문서까지 닿지 못했어요. 단계를 늘리면 근거도 함께 늘어나요.`
            : mode === "global" ? "커뮤니티 요약은 줄인 글이라 금액이나 연락처 같은 세부 값이 빠질 수 있어요." : "질문과 겹치는 단어가 없는 문서는 관계로 이어져 있어도 가져오지 못했어요. 실제 임베딩에서도 질문과 뜻이 먼 문서는 같은 이유로 빠져요.")}
        </p>
      </div>

      <small className={styles.foot}>
        벡터 검색 대신 질문 핵심어({q.keys.join(" · ")})가 문서에 몇 개 들어 있는지 세는 단순 계산을 써요. 그래프와 커뮤니티 요약은 LLM이 뽑았다고 가정하고 손으로 적은 예시예요. 실제 GraphRAG 로컬 검색은 출발 엔티티를 기본 10개까지 골라서 이 도해보다 넓게 시작해요. TR-·RET- 문장은 labs/06-enterprise-rag의 규정 데이터를 줄여 옮겼고, SYS-01~03은 이 도해를 위해 만든 가상 문서예요.
      </small>
    </div>
  );
}
