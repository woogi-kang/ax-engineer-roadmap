"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, ChevronRight } from "lucide-react";
import { LOGOS, logoSrc, type LogoKey } from "@/lib/logos";
import { stageShort } from "@/lib/site";

export type RoadmapTopicView = {
  slug: string;
  n: number;
  kind: "doc" | "area" | "step" | "project";
  title: string;
  desc?: string;
  logos: LogoKey[];
  soon?: string;
};

export type RoadmapCaseView = {
  id: string;
  title: string;
  area: string;
  industry: string;
  diff: number;
  runnable: boolean;
};

export type RoadmapStageView = {
  no: number;
  title: string;
  lede: string;
  checks: string[];
  topics: RoadmapTopicView[];
};

type GoalKey = "all" | "beginner" | "dev" | "onprem" | "team";

type GoalConfig = {
  key: GoalKey;
  code: string;
  title: string;
  hint: string;
  summary: string;
  focusStage: number;
  dimStages: number[];
  tags: Record<number, { label: string; core: boolean }>;
  steps: [string, string][];
  isStudyPath: boolean;
};

const GOALS: GoalConfig[] = [
  {
    key: "all",
    code: "ALL · 표준",
    title: "전체 5단계 보기",
    hint: "처음부터 순서대로",
    summary: "직무 이해(1단계)부터 기술·전환 순서·프로젝트·사례(5단계)까지 표준 로드맵을 차례로 살펴봐요.",
    focusStage: 1,
    dimStages: [],
    tags: {
      1: { label: "필수", core: true },
      2: { label: "필수", core: true },
      3: { label: "필수", core: true },
      4: { label: "필수", core: true },
      5: { label: "확장", core: false },
    },
    steps: [
      ["직무 이해", "#stage-1"],
      ["기술 기초", "#stage-2"],
      ["전환 순서", "#stage-3"],
      ["프로젝트", "#stage-4"],
      ["업무 사례", "#stage-5"],
    ],
    isStudyPath: false,
  },
  {
    key: "beginner",
    code: "TRACK 01",
    title: "개발이 처음이에요",
    hint: "1 · 2 · 4단계 핵심",
    summary: "로드맵 1~2단계와 P1 준비 · 터미널·파이썬 기초를 익혀 주문 파일에서 결제 금액을 계산하는 자동화를 만들어요.",
    focusStage: 2,
    dimStages: [3, 5],
    tags: {
      1: { label: "시작", core: true },
      2: { label: "핵심", core: true },
      3: { label: "참고", core: false },
      4: { label: "추천", core: true },
      5: { label: "참고", core: false },
    },
    steps: [
      ["터미널", "/chapters/01-linux-terminal/"],
      ["파이썬 설치", "/chapters/09-python-uv/"],
      ["파이썬 기초", "/chapters/12-python-basics/"],
      ["보고서 자동화", "/ax/projects/report/"],
      ["로드맵 1단계", "#stage-1"],
    ],
    isStudyPath: true,
  },
  {
    key: "dev",
    code: "TRACK 02",
    title: "AI 적용이 막막해요",
    hint: "1 · 3 · 4단계 핵심",
    summary: "개발 경험이 있다면 2단계 기초는 건너뛰고 1 → 3 → 4단계로 업무 분석·모델 평가·문의 처리 자동화를 집중해요.",
    focusStage: 3,
    dimStages: [2, 5],
    tags: {
      1: { label: "시작", core: true },
      2: { label: "선택", core: false },
      3: { label: "핵심", core: true },
      4: { label: "추천", core: true },
      5: { label: "참고", core: false },
    },
    steps: [
      ["AX의 역할", "/ax/role/"],
      ["업무 분석", "/ax/analysis/"],
      ["모델 평가", "/ax/models/"],
      ["문의 처리", "/ax/projects/support/"],
      ["로드맵 3단계", "#stage-3"],
    ],
    isStudyPath: true,
  },
  {
    key: "onprem",
    code: "TRACK 03",
    title: "외부 전송이 불가해요",
    hint: "2 · 4단계 보안 집중",
    summary: "로드맵 2단계 보안·3단계 데이터 중심 · 로컬 LLM과 권한(ACL)·시행일 필터 RAG로 사내 처리 구조를 설계해요.",
    focusStage: 2,
    dimStages: [1, 5],
    tags: {
      1: { label: "참고", core: false },
      2: { label: "핵심", core: true },
      3: { label: "추천", core: true },
      4: { label: "핵심", core: true },
      5: { label: "참고", core: false },
    },
    steps: [
      ["로컬 LLM", "/ax/local/"],
      ["기업 환경 설계", "/ax/lab/"],
      ["사내 지식 검색", "/ax/projects/intranet/"],
      ["보안·데이터 기준", "/roadmap/security-and-privacy/"],
    ],
    isStudyPath: true,
  },
  {
    key: "team",
    code: "TRACK 04",
    title: "팀 에이전트 운영",
    hint: "3 · 4 · 5단계 운영",
    summary: "로드맵 3~5단계 운영 중심 · 승인 체크포인트와 훅을 정하고, 실패 사례 기준으로 중단·롤백 체계를 갖춰요.",
    focusStage: 4,
    dimStages: [1, 2],
    tags: {
      1: { label: "참고", core: false },
      2: { label: "선택", core: false },
      3: { label: "추천", core: true },
      4: { label: "핵심", core: true },
      5: { label: "핵심", core: true },
    },
    steps: [
      ["워크플로우", "/ax/workflow/"],
      ["하네스 설정", "/tips/#harness"],
      ["운영 검증", "/ax/operations/"],
      ["업무 사례", "/cases/"],
      ["로드맵 4~5단계", "#stage-4"],
    ],
    isStudyPath: true,
  },
];

const KIND_LABELS: Record<RoadmapTopicView["kind"], string> = {
  doc: "기준 문서",
  area: "기술 영역",
  step: "전환 단계",
  project: "실습 과제",
};

const STAGE_SUBS: Record<number, string> = {
  1: "역할 경계 · Non-AI 판단",
  2: "기술 7영역 · 기초 강의 연결",
  3: "기준선 측정 · Eval · HITL",
  4: "브라우저 실습 · 캡스톤",
  5: "업무 설계 15개 · 실행 예제",
};

const DARK_LOGOS = new Set<LogoKey>(["nextjs", "github", "terminal", "mysql", "postgresql", "pandas", "nginx"]);

function MiniLogos({ ks }: { ks: LogoKey[] }) {
  return (
    <span className="lgs">
      {ks.slice(0, 3).map((k) => (
        // eslint-disable-next-line @next/next/no-img-element
        <img
          key={k}
          className={`lg${DARK_LOGOS.has(k) ? " dk" : ""} lg-${k}`}
          src={logoSrc(k)}
          alt={LOGOS[k].title}
          title={LOGOS[k].title}
          width={20}
          height={20}
          style={{ "--s": "20px" } as React.CSSProperties}
        />
      ))}
    </span>
  );
}

export default function RoadmapExplorer({
  stages,
  cases,
}: {
  stages: RoadmapStageView[];
  cases: RoadmapCaseView[];
}) {
  const [goalKey, setGoalKey] = useState<GoalKey>("all");
  const [activeStage, setActiveStage] = useState<number>(1);
  const [showAllCases, setShowAllCases] = useState<boolean>(false);

  const goal = GOALS.find((g) => g.key === goalKey) ?? GOALS[0];

  useEffect(() => {
    const syncFromHash = () => {
      const m = /^#stage-([1-5])$/.exec(window.location.hash);
      if (m) setActiveStage(Number(m[1]));
    };
    syncFromHash();
    window.addEventListener("hashchange", syncFromHash);
    return () => window.removeEventListener("hashchange", syncFromHash);
  }, []);

  function selectGoal(next: GoalConfig) {
    setGoalKey(next.key);
    setActiveStage(next.focusStage);
  }

  function selectStage(no: number) {
    setActiveStage(no);
    if (typeof window !== "undefined") {
      history.replaceState(history.state, "", `#stage-${no}`);
    }
  }

  return (
    <>
      <section className="rm-goal-strip" id="personas" aria-label="상황별 목표 필터">
        {GOALS.map((g) => (
          <button
            key={g.key}
            type="button"
            className={`rm-goal-btn${g.isStudyPath ? " study-path" : ""}`}
            aria-pressed={goalKey === g.key}
            onClick={() => selectGoal(g)}
          >
            <span className="rm-goal-k">{g.code}</span>
            <span className="rm-goal-t">{g.title}</span>
            <span className="rm-goal-m">{g.hint}</span>
          </button>
        ))}
      </section>

      <section className="rm-workspace" id="stages" aria-label="5단계 로드맵 탐색기">
        <nav className="rm-rail" aria-label="로드맵 5단계">
          <div className="rm-rail-cap">
            <span>5단계 전체 구조</span>
            <strong>{goal.code}</strong>
          </div>
          {stages.map((s) => {
            const tag = goal.tags[s.no];
            const dimmed = goal.dimStages.includes(s.no);
            const active = activeStage === s.no;
            return (
              <button
                key={s.no}
                type="button"
                className={`rm-stage-btn${dimmed ? " is-dimmed" : ""}`}
                aria-current={active ? "step" : undefined}
                onClick={() => selectStage(s.no)}
              >
                <span className="rm-stage-num">{String(s.no).padStart(2, "0")}</span>
                <div className="rm-stage-meta">
                  <div className="rm-stage-top">
                    <span className="rm-stage-title">{stageShort(s.title)}</span>
                    {tag && <span className={`badge${tag.core ? " ac" : ""}`}>{tag.label}</span>}
                  </div>
                  <div className="rm-stage-sub">{STAGE_SUBS[s.no] ?? `${s.topics.length}개 주제`}</div>
                </div>
              </button>
            );
          })}
        </nav>

        <div className="rm-detail">
          <div className="rm-context-bar">
            <div className="rm-context-head">
              <span>
                <strong>{goal.title}:</strong> {goal.summary}
              </span>
              <Link className="rm-context-link" href="/ax/">
                AX 엔지니어링 허브 →
              </Link>
            </div>
            <ol className="rm-context-steps" aria-label="추천 이동 순서">
              {goal.steps.map(([label, href], idx) => (
                <li key={href}>
                  {idx > 0 && <ChevronRight aria-hidden="true" />}
                  {href.startsWith("#stage-") ? (
                    <a
                      href={href}
                      onClick={(e) => {
                        e.preventDefault();
                        selectStage(Number(href.replace("#stage-", "")));
                      }}
                    >
                      {label}
                    </a>
                  ) : (
                    <Link href={href}>{label}</Link>
                  )}
                </li>
              ))}
            </ol>
          </div>

          {stages.map((s) => {
            const nextStage = s.no < 5 ? s.no + 1 : 1;
            const firstHref =
              s.no === 5
                ? cases[0]
                  ? `/library/cases/${cases[0].id}/`
                  : "/library/"
                : s.topics[0]
                  ? `/roadmap/${s.topics[0].slug}/`
                  : "/ax/";
            const tag = goal.tags[s.no];

            return (
              <section key={s.no} id={`stage-${s.no}`} className="rm-stage-panel" hidden={activeStage !== s.no}>
                <div className="rm-detail-head">
                  <div className="rm-detail-head-tx">
                    <span className="badge ac num">
                      STAGE 0{s.no} · {tag?.label ?? "단계"}
                    </span>
                    <h3>{s.title}</h3>
                    <p className="rm-detail-lede">{s.lede}</p>
                  </div>
                  <Link className="btn pri" href={firstHref}>
                    이 단계부터 시작 <ArrowRight aria-hidden="true" />
                  </Link>
                </div>

                {s.no === 5 ? (
                  <>
                    <ol className="rm-act-list">
                      {cases.map((c, idx) => (
                        <li key={c.id} hidden={!showAllCases && idx >= 6}>
                          <Link className="rm-act-row" href={`/library/cases/${c.id}/`}>
                            <span className="rm-act-idx">{String(idx + 1).padStart(2, "0")}</span>
                            <span className="rm-act-cat">{c.area}</span>
                            <div className="rm-act-tx">
                              <b>{c.title}</b>
                              <span>
                                {c.industry} · 난이도 {c.diff}
                              </span>
                            </div>
                            <span className="rm-act-meta">
                              {c.runnable && <span className="badge ok">실행 예제</span>}
                            </span>
                            <span className="rm-act-go">열기 →</span>
                          </Link>
                        </li>
                      ))}
                    </ol>
                    <div className="rm-more-wrap">
                      {cases.length > 6 && (
                        <button
                          type="button"
                          className="btn"
                          onClick={() => setShowAllCases((v) => !v)}
                        >
                          {showAllCases ? "주요 6개만 보기" : `전체 ${cases.length}개 업무 사례 펼치기`}
                        </button>
                      )}
                      <Link className="rm-context-link" href="/cases/">
                        사례·자료실 전체 보기 →
                      </Link>
                    </div>
                  </>
                ) : (
                  <ol className="rm-act-list">
                    {s.topics.map((t) => (
                      <li key={t.slug}>
                        <Link className="rm-act-row" href={`/roadmap/${t.slug}/`}>
                          <span className="rm-act-idx">
                            {s.no}.{t.n}
                          </span>
                          <span className="rm-act-cat">{KIND_LABELS[t.kind]}</span>
                          <div className="rm-act-tx">
                            <b>{t.title}</b>
                            {t.desc && <span>{t.desc}</span>}
                          </div>
                          <span className="rm-act-meta">
                            {t.logos.length > 0 ? (
                              <MiniLogos ks={t.logos} />
                            ) : t.kind === "area" ? (
                              <span>준비 중{t.soon ? `: ${t.soon}` : ""}</span>
                            ) : null}
                          </span>
                          <span className="rm-act-go">열기 →</span>
                        </Link>
                      </li>
                    ))}
                  </ol>
                )}

                <div className="rm-exit-box">
                  <div className="rm-exit-tx">
                    <span className="rm-exit-label">
                      <CheckCircle2 size={15} aria-hidden="true" />이 단계의 통과 기준
                    </span>
                    {s.checks.length > 0 ? (
                      <ul className="rm-exit-list">
                        {s.checks.map((c) => (
                          <li key={c}>{c}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="rm-detail-lede">{s.lede}</p>
                    )}
                  </div>
                  <button type="button" className="btn" onClick={() => selectStage(nextStage)}>
                    {s.no < 5 ? `다음 단계 (0${nextStage})` : "1단계로 돌아가기"} →
                  </button>
                </div>
              </section>
            );
          })}
        </div>
      </section>
    </>
  );
}
