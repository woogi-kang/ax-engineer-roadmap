"use client";

import { useState } from "react";
import styles from "./Ingestion.module.css";

type Article = { no: string; title: string; body: string; source: string; readers: string; from: string };

// labs/06-enterprise-rag/data/company_policies.json의 TR-02·TR-07·TR-08 문장을 조항 세 개로 묶은 가상 규정이에요.
const articles: Article[] = [
  {
    no: "제1조",
    title: "(식비)",
    body: "국내 출장 식비는 하루 3만 원까지 지급합니다. 영수증은 출장 종료 후 7일 이내에 제출해야 합니다.",
    source: "TR-02",
    readers: "staff, support, finance",
    from: "2026-06-01",
  },
  {
    no: "제2조",
    title: "(숙박비)",
    body: "국내 출장 숙박비는 1박당 12만 원까지 지원합니다. 성수기 초과는 사전 팀장 승인이 필요합니다.",
    source: "TR-07",
    readers: "staff, support, finance",
    from: "2026-01-01",
  },
  {
    no: "제3조",
    title: "(철도)",
    body: "국내 출장 철도 이동은 일반실이 원칙이며, 편도 3시간 이상 구간에서 일반실 매진 시에만 특실을 허용합니다.",
    source: "TR-08",
    readers: "staff, finance",
    from: "2026-01-01",
  },
];

type Query = { label: string; keywords: string[]; need: string[] };

const queries: Query[] = [
  { label: "국내 출장 숙박비는 1박에 얼마까지예요?", keywords: ["국내", "출장", "숙박비", "1박", "원까지"], need: ["12만 원까지"] },
  { label: "성수기에 숙박비를 넘기면 누구 승인이 필요해요?", keywords: ["성수기", "숙박비", "초과", "승인"], need: ["숙박비", "팀장 승인"] },
  { label: "출장 때 기차 특실은 언제 탈 수 있어요?", keywords: ["철도", "특실", "일반실", "매진"], need: ["특실을 허용합니다"] },
];

const SIZE = 12;

type Chunk = { label: string; text: string; meta: string };

const ARTICLE_CHUNKS: Chunk[] = articles.map((a) => ({
  label: `${a.no} ${a.title}`,
  text: `${a.no} ${a.title} ${a.body}`,
  meta: `${a.source} · 열람 ${a.readers} · 시행 ${a.from}`,
}));

function splitFixed(): Chunk[] {
  const words = articles.flatMap((a, i) =>
    `${a.no} ${a.title} ${a.body}`.split(" ").map((w) => ({ w, art: i })),
  );
  const chunks: Chunk[] = [];
  for (let start = 0; start < words.length; start += SIZE) {
    const part = words.slice(start, start + SIZE);
    const text = part.map((p) => p.w).join(" ");
    const spans = part
      .map((p) => articles[p.art].no)
      .filter((no, i, all) => all.indexOf(no) === i);
    const meta =
      spans.length > 1
        ? `${spans.join("·")}에 걸쳐 있어 열람 권한과 시행일을 하나로 붙일 수 없어요`
        : text.startsWith(spans[0])
          ? `${spans[0]} 앞부분`
          : `${spans[0]} 중간부터 시작해 조항 제목이 없어요`;
    chunks.push({
      label: `조각 ${chunks.length + 1} · ${start + 1}–${start + part.length}번째 어절`,
      text,
      meta,
    });
  }
  return chunks;
}

const FIXED_CHUNKS = splitFixed();

function Marked({ text, keys }: { text: string; keys: string[] }) {
  const pattern = new RegExp(`(${keys.join("|")})`, "g");
  return (
    <>
      {text.split(pattern).map((part, i) =>
        keys.includes(part) ? <mark key={i}>{part}</mark> : <span key={i}>{part}</span>,
      )}
    </>
  );
}

type Mode = "fixed" | "article";

export default function Ingestion() {
  const [mode, setMode] = useState<Mode>("fixed");
  const [qi, setQi] = useState(0);
  const query = queries[qi];
  const chunks = mode === "fixed" ? FIXED_CHUNKS : ARTICLE_CHUNKS;
  const scores = chunks.map((c) => query.keywords.filter((k) => c.text.includes(k)).length);
  const best = scores.indexOf(Math.max(...scores));
  const top = chunks[best];
  const missing = query.need.filter((n) => !top.text.includes(n));

  return (
    <div className={styles.visual}>
      <div className={styles.group}>
        <span className={styles.caption} id="ing-mode">나누는 방식</span>
        <div className={styles.buttons} role="group" aria-labelledby="ing-mode">
          <button type="button" aria-pressed={mode === "fixed"} onClick={() => setMode("fixed")}>
            고정 길이 ({SIZE}어절씩)
          </button>
          <button type="button" aria-pressed={mode === "article"} onClick={() => setMode("article")}>
            조항 단위
          </button>
        </div>
      </div>

      <div className={styles.group}>
        <span className={styles.caption} id="ing-query">질문</span>
        <div className={styles.buttons} role="group" aria-labelledby="ing-query">
          {queries.map((q, i) => (
            <button type="button" key={q.label} aria-pressed={i === qi} onClick={() => setQi(i)}>
              {q.label}
            </button>
          ))}
        </div>
        <p className={styles.keys}>검색 핵심어: {query.keywords.join(" · ")}</p>
      </div>

      <ol className={styles.chunks} aria-label="청크 목록과 점수">
        {chunks.map((c, i) => (
          <li key={c.label} data-top={i === best}>
            <div className={styles.head}>
              <strong>{c.label}</strong>
              <span>
                핵심어 {scores[i]}/{query.keywords.length}
                {i === best ? " · 가져옴" : ""}
              </span>
            </div>
            <p className={styles.text}>
              <Marked text={c.text} keys={query.keywords} />
            </p>
            <small className={styles.meta}>{c.meta}</small>
          </li>
        ))}
      </ol>

      <div className={styles.outcome} data-ok={missing.length === 0} role="status" aria-atomic="true">
        <strong>가져온 청크: {top.label}</strong>
        <p>
          {missing.length === 0
            ? "답에 필요한 문장이 한 청크에 다 들어 있어요."
            : `답에 필요한 부분이 이 청크에 없어요. 빠진 부분: ${missing.join(", ")}`}
        </p>
      </div>

      <small className={styles.foot}>
        점수는 질문 핵심어가 청크 글자에 몇 개 들어 있는지 센 단순 계산이에요. 실제 검색기(단어 빈도로 점수를 매기는 BM25, 의미가 가까운 글을 찾는 벡터 검색)와는 계산이 달라요. 조항 문장은 labs/06-enterprise-rag의 TR-02·TR-07·TR-08을 묶은 가상 규정이에요.
      </small>
    </div>
  );
}
