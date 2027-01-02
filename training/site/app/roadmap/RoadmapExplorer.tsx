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

/** 내 상황을 고르면 먼저 볼 단계가 켜져요. 이름은 시작하기 화면의 길과 같아요. */
const GOALS = [
  { key: "new", title: "개발이 처음이에요", stage: 1 },
  { key: "dev", title: "개발 경험이 있어요", stage: 2 },
  { key: "biz", title: "업무는 잘 알아요", stage: 3 },
  { key: "run", title: "코드부터 돌려 볼래요", stage: 4 },
] as const;

export default function RoadmapExplorer({
  stages,
  cases,
}: {
  stages: RoadmapStageView[];
  cases: RoadmapCaseView[];
}) {
  const [goalKey, setGoalKey] = useState<string | null>("dev");
  const [activeStage, setActiveStage] = useState<number>(2);
  const [showAllCases, setShowAllCases] = useState<boolean>(false);

  useEffect(() => {
    const syncFromHash = () => {
      const m = /^#stage-([1-5])$/.exec(window.location.hash);
      if (!m) return;
      setActiveStage(Number(m[1]));
      setGoalKey(GOALS.find((g) => g.stage === Number(m[1]))?.key ?? null);
    };
    syncFromHash();
    window.addEventListener("hashchange", syncFromHash);
    return () => window.removeEventListener("hashchange", syncFromHash);
  }, []);

  function selectStage(no: number) {
    setActiveStage(no);
    setGoalKey(GOALS.find((g) => g.stage === no)?.key ?? null);
    history.replaceState(history.state, "", `#stage-${no}`);
  }

  /** 아래쪽 버튼으로 넘어가면 새 단계의 제목부터 보이게 초점도 함께 옮겨요. */
  function openNext(no: number) {
    selectStage(no);
    requestAnimationFrame(() => {
      const title = document.querySelector<HTMLElement>(`#stage-${no} h2`);
      title?.focus({ preventScroll: true });
      title?.scrollIntoView({ block: "start" });
    });
  }

  return (
    <>
      <div className="fchips rm-goals" id="personas" role="group" aria-label="내 상황">
        {GOALS.map((g) => (
          <button key={g.key} type="button" aria-pressed={goalKey === g.key} onClick={() => selectStage(g.stage)}>
            {g.title}
          </button>
        ))}
      </div>

      <div className="rm-rail">
      <nav className="rm-route" id="stages" aria-label="로드맵 5단계">
        {stages.map((s) => {
          const Icon = STAGE_ICON[s.no - 1];
          return (
            <button key={s.no} type="button" aria-current={activeStage === s.no ? "step" : undefined} onClick={() => selectStage(s.no)}>
              <span className="rm-node"><Icon aria-hidden /></span>
              <b>{stageShort(s.title).split(" ").map((w) => <span key={w}>{w} </span>)}</b>
            </button>
          );
        })}
      </nav>
      </div>

      <div>
        <div className="rm-detail">
          {stages.map((s) => {
            const nextStage = s.no + 1;
            return (
              <section key={s.no} id={`stage-${s.no}`} className="rm-stage-panel" hidden={activeStage !== s.no}>
                <div className="rm-main">
                  <h2 tabIndex={-1}>{stageShort(s.title)}</h2>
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

                {s.checks.length > 0 && <aside className="rm-exit">
                  <h3>다음 단계로 넘어가려면</h3>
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
                </aside>}
              </section>
            );
          })}
        </div>
      </div>
    </>
  );
}
