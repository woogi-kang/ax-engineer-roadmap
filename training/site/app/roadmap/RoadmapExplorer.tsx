"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Activity, Bot, Briefcase, Check, ChartNoAxesColumn, ChevronRight, ClipboardCheck, Compass, Flag, Layers, ListChecks, MessageSquareCode, Plug, Shield, UserRound, Workflow, Wrench, type LucideIcon } from "lucide-react";
import { stageShort } from "@/lib/site";

export type RoadmapTopicView = {
  slug: string;
  n: number;
  kind: "doc" | "area" | "step" | "project";
  title: string;
  desc?: string;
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

/** 다섯 단계의 그림. 브라우저 쪽이라 쓰는 아이콘만 골라 불러요. */
const STAGE_ICON: LucideIcon[] = [Compass, Layers, Workflow, Flag, Briefcase];
const TOPIC_ICON: Record<string, LucideIcon> = {
  "role-model": UserRound, "ax-engineer-role-review": Briefcase, "competency-map": ListChecks, "proficiency-levels": ChartNoAxesColumn,
  "software-and-api": Plug, "llm-foundations": MessageSquareCode, "agent-systems": Bot, "tools-and-mcp": Wrench,
  "evaluation-and-testing": ClipboardCheck, "production-operations": Activity, "security-and-privacy": Shield,
};

/** 줄 하나. 그림이 없으면 순서 번호를 넣어요. */
function Row({ href, slug, n, title, desc, badge }: { href: string; slug?: string; n: number | string; title: string; desc?: string; badge?: string }) {
  const Icon = slug ? TOPIC_ICON[slug] : undefined;
  return (
    <Link className="row" href={href}>
      <span className="ib">{Icon ? <Icon aria-hidden /> : <b>{n}</b>}</span>
      <span className="tx"><b>{title}</b>{desc && <span>{desc}</span>}</span>
      {badge && <span className="badge ok">{badge}</span>}
      <ChevronRight className="go" aria-hidden />
    </Link>
  );
}

type GoalKey = "all" | "beginner" | "dev" | "onprem" | "team";

type GoalConfig = {
  key: GoalKey;
  title: string;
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
    title: "순서대로 다 볼래요",
    summary: "직무 이해부터 업무 사례까지 차례로 봐요.",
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
    title: "개발이 처음이에요",
    summary: "터미널과 파이썬 기초를 익힌 뒤, 주문 파일에서 결제 금액을 계산하는 자동화를 만들어요.",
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
    title: "AI 적용이 막막해요",
    summary: "개발 경험이 있다면 2단계는 건너뛰고 업무 분석, 모델 평가, 문의 처리 자동화를 봐요.",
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
    title: "데이터를 밖으로 못 보내요",
    summary: "로컬 LLM을 쓰고, 직원 권한과 시행일에 맞는 문서만 찾는 사내 검색을 설계해요.",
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
    title: "팀에서 에이전트를 운영해요",
    summary: "승인받을 지점을 정하고, 실패 사례를 기준으로 언제 멈추고 되돌릴지 정해요.",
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
      ["워크플로", "/ax/workflow/"],
      ["하네스 설정", "/tips/#harness"],
      ["운영 검증", "/ax/operations/"],
      ["업무 사례", "/cases/"],
      ["로드맵 4~5단계", "#stage-4"],
    ],
    isStudyPath: true,
  },
];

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

  /** 아래쪽 버튼으로 넘어가면 새 단계의 제목부터 보이게 초점도 함께 옮겨요. */
  function openNext(no: number) {
    selectStage(no);
    requestAnimationFrame(() => {
      const title = document.querySelector<HTMLElement>(`#stage-${no} h3`);
      title?.focus({ preventScroll: true });
      title?.scrollIntoView({ block: "start" });
    });
  }

  return (
    <>
      <div className="fchips rm-goals" id="personas" role="group" aria-label="내 상황">
        {GOALS.map((g) => (
          <button key={g.key} type="button" className={g.isStudyPath ? "study-path" : undefined} aria-pressed={goalKey === g.key} onClick={() => selectGoal(g)}>
            {g.title}
          </button>
        ))}
      </div>

      <nav className="rm-route" id="stages" aria-label="로드맵 5단계">
        {stages.map((s) => {
          const Icon = STAGE_ICON[s.no - 1];
          return (
            <button key={s.no} type="button" className={goal.dimStages.includes(s.no) ? "is-skip" : undefined} aria-current={activeStage === s.no ? "step" : undefined} onClick={() => selectStage(s.no)}>
              <span className="rm-node"><Icon aria-hidden /></span>
              <b>{stageShort(s.title)}</b>
              {goal.isStudyPath && <span className="rm-tag">{goal.tags[s.no].label}</span>}
            </button>
          );
        })}
      </nav>

      <div className="rm-path" aria-live="polite">
        {goal.isStudyPath && <p>{goal.summary}</p>}
        {goal.isStudyPath && (
          <ol aria-label="추천 순서">
            {goal.steps.map(([label, href]) => (
              <li key={href}>
                {href.startsWith("#stage-") ? (
                  <a href={href} onClick={(e) => { e.preventDefault(); selectStage(Number(href.replace("#stage-", ""))); }}>
                    {label}
                  </a>
                ) : (
                  <Link href={href}>{label}</Link>
                )}
              </li>
            ))}
          </ol>
        )}
      </div>

      <div>
        <div className="rm-detail">
          {stages.map((s) => {
            const nextStage = s.no + 1;
            return (
              <section key={s.no} id={`stage-${s.no}`} className="rm-stage-panel" hidden={activeStage !== s.no}>
                <div className="rm-main">
                  <h3 tabIndex={-1}>{s.title}</h3>
                  <p className="rm-lede">{s.lede}</p>
                  <ol className="rows">
                    {s.no === 5
                      ? cases.map((c, idx) => (
                          <li key={c.id} hidden={!showAllCases && idx >= 6}>
                            <Row href={`/library/cases/${c.id}/`} n={idx + 1} title={c.title} desc={`${c.area}, 난이도 ${c.diff}`} badge={c.runnable ? "실행 예제" : undefined} />
                          </li>
                        ))
                      : s.topics.map((t) => (
                          <li key={t.slug}>
                            <Row href={`/roadmap/${t.slug}/`} slug={t.slug} n={t.kind === "project" ? `P${t.n}` : t.n} title={t.title.replace(/^P\d · /, "")} desc={t.desc} />
                          </li>
                        ))}
                  </ol>
                  {s.no === 5 && cases.length > 6 && (
                    <button type="button" className="btn" onClick={() => setShowAllCases((v) => !v)}>
                      {showAllCases ? "6개만 보기" : `나머지 ${cases.length - 6}개 보기`}
                    </button>
                  )}
                </div>

                <aside className="rm-exit">
                  <h4>다음 단계로 넘어가려면</h4>
                  <ul>
                    {s.checks.map((c) => (
                      <li key={c}><Check aria-hidden />{c}</li>
                    ))}
                  </ul>
                  {s.no < 5 && (
                    <button type="button" className="btn" onClick={() => openNext(nextStage)}>
                      {nextStage}단계 보기
                    </button>
                  )}
                </aside>
              </section>
            );
          })}
        </div>
      </div>
    </>
  );
}
