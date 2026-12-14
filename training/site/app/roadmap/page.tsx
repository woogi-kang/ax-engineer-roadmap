import type { Metadata } from "next";
import Link from "next/link";
import { load } from "@/lib/content";
import { roadmap } from "@/lib/roadmap";
import { topicChapters, links } from "@/lib/links";
import { chapterLogo, type LogoKey } from "@/lib/logos";
import { ArrowRight } from "lucide-react";
import { stageCount } from "@/lib/home";
import { Diff, Ic, Logos, More } from "@/components/ui";
import "./roadmap.css";

export const metadata: Metadata = { title: "로드맵" };

const paths = [
  { title: "개발이 처음이에요", goal: "주문 파일에서 결제 금액을 계산하는 프로그램을 만들어요.",
    steps: [["터미널", "/chapters/01-linux-terminal/"], ["파이썬 설치", "/chapters/09-python-uv/"], ["파이썬 기초", "/chapters/12-python-basics/"], ["보고서 자동화", "/ax/projects/report/"]] },
  { title: "개발은 해 봤는데 어디에 AI를 써야 할지 모르겠어요", goal: "반품 문의를 분류하고 잘못된 안내 없이 얼마나 시간을 아낄 수 있는지 재요.",
    steps: [["AX의 역할", "/ax/role/"], ["업무 분석", "/ax/analysis/"], ["모델 평가", "/ax/models/"], ["문의 처리", "/ax/projects/support/"]] },
  { title: "회사 데이터를 외부에 보낼 수 없어요", goal: "직원별로 열람 가능한 규정을 찾고 내부에서 처리할 방법을 결정해요.",
    steps: [["로컬 LLM", "/ax/local/"], ["기업 환경 설계", "/ax/lab/"], ["사내 지식 검색", "/ax/projects/intranet/"]] },
  { title: "팀에서 에이전트를 운영하고 싶어요", goal: "어떤 동작에 승인을 받을지 정하고 문제가 생기면 자동화를 중단해요.",
    steps: [["워크플로우", "/ax/workflow/"], ["하네스 설정", "/tips/harness/"], ["운영 검증", "/ax/operations/"], ["업무 사례", "/cases/"]] },
];

export default function RoadmapPage() {
  const r = roadmap();
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const logos = (nos: string[]): LogoKey[] => [...new Set(nos.map((n) => chapterLogo(n, byNo.get(n)!.track)))];
  return (
    <div className="pathways-roadmap">
      <h1>학습 로드맵</h1>
      <p className="lede">지금 내 상황과 가까운 경로를 고르세요. 이미 아는 부분은 건너뛰어도 돼요.</p>
      <nav className="rm-jump" aria-label="학습 경로">
        <Link href="/start/">처음 시작하는 분께</Link>
        <a href="#stages">로드맵 5단계 보기 <ArrowRight size={15} aria-hidden /></a>
      </nav>
      {paths.map((path) => (
        <section className="study-path" key={path.title}>
          <h2>{path.title}</h2>
          <p>{path.goal}</p>
          <ol>
            {path.steps.map(([title, href], i) => (
              <li key={href}>
                {i > 0 && <ArrowRight size={14} aria-hidden />}
                <Link href={href}>{title}</Link>
              </li>
            ))}
          </ol>
        </section>
      ))}
      <h2 id="stages">AX 엔지니어 로드맵</h2>
      <p className="lede">다섯 단계를 차례로 따라가요. 주제 옆의 로고는 먼저 익힐 기초 강의를 가리켜요.</p>
      <nav className="rm-jump" aria-label="단계 바로 가기">
        {r.stages.map((s) => <a href={`#stage-${s.no}`} key={s.no}>{s.no}단계</a>)}
      </nav>
      {r.stages.map((s) => (
        <section key={s.no} className="stage" id={`stage-${s.no}`}>
          <div className="th">
            <div>
              <span className="eyebrow">
                {s.no}단계 · {stageCount(s.no)}
              </span>
              <h3>{s.title}</h3>
            </div>
          </div>
          <div className="rm-topics">
            {s.no === 5
              ? r.cases.map((c) => (
                  <Link key={c.id} className="tp" href={`/library/cases/${c.id}/`}>
                    <span className="hd">
                      <b>{c.t}</b>
                    </span>
                    <span className="rm-cf">
                      <Diff v={c.diff} />
                      <span className="muted">{c.area}</span>
                      {c.runnable && (
                        <span className="run">
                          <Ic n="play" />
                          실행 예제
                        </span>
                      )}
                    </span>
                  </Link>
                ))
              : s.topics.map((t) => {
                  const nos = topicChapters(t.slug);
                  const soon = links().byTopic[t.slug]?.soon;
                  return (
                    <Link key={t.slug} className="tp" href={`/roadmap/${t.slug}/`}>
                      <span className="hd">
                        <span className="rm-num">{s.no}.{t.n}</span>
                        <b>{t.t}</b>
                      </span>
                      {t.kind === "project" && t.q && <small className="rm-q">{t.q}</small>}
                      {nos.length ? <Logos ks={logos(nos)} size={22} /> : t.kind === "area" ? <span className="soon">강의 준비 중{soon ? `: ${soon}` : ""}</span> : null}
                    </Link>
                  );
                })}
          </div>
          <More label={s.checks.length ? "단계 설명과 점검 질문" : "단계 설명"}>
            <p>{s.lede}</p>
            {s.checks.map((c) => (
              <p key={c} style={{ display: "flex", gap: 8 }}>
                <Ic n="circle-check" />
                <span>{c}</span>
              </p>
            ))}
          </More>
        </section>
      ))}
    </div>
  );
}
