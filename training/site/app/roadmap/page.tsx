import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load } from "@/lib/content";
import { roadmap } from "@/lib/roadmap";
import { topicChapters, links } from "@/lib/links";
import { chapterLogo, type LogoKey } from "@/lib/logos";
import { Diff, Logos, More, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./roadmap.css";

export const metadata: Metadata = pageMeta({
  path: "/roadmap/",
  title: "AX 엔지니어 5단계 학습 로드맵",
  description: "AX 엔지니어 5단계 로드맵과 상황별 학습 경로를 안내해요. 직무 이해, 기술 7영역, 업무 전환 8단계, 프로젝트 5개, 업무 사례 15개로 이어져요.",
  keywords: ["AX 엔지니어 로드맵", "AI 엔지니어 로드맵", "AI 엔지니어 커리큘럼", "LLM 학습 순서", "AI 에이전트 로드맵", "업무 전환 8단계"],
});

const paths = [
  { title: "개발이 처음이에요", goal: "로드맵 1~2단계와 P1 준비 · 주문 파일에서 결제 금액을 계산하는 프로그램을 만들어요.",
    steps: [["터미널", "/chapters/01-linux-terminal/"], ["파이썬 설치", "/chapters/09-python-uv/"], ["파이썬 기초", "/chapters/12-python-basics/"], ["보고서 자동화", "/ax/projects/report/"], ["로드맵 1단계", "#stage-1"]] },
  { title: "개발은 해 봤는데 어디에 AI를 써야 할지 모르겠어요", goal: "로드맵 2~3단계 중심 · 반품 문의를 분류하고 잘못된 안내 없이 얼마나 시간을 아낄 수 있는지 재요.",
    steps: [["AX의 역할", "/ax/role/"], ["업무 분석", "/ax/analysis/"], ["모델 평가", "/ax/models/"], ["문의 처리", "/ax/projects/support/"], ["로드맵 3단계", "#stage-3"]] },
  { title: "회사 데이터를 외부에 보낼 수 없어요", goal: "로드맵 2단계 보안·3단계 데이터 중심 · 직원별로 열람 가능한 규정을 찾고 내부에서 처리할 방법을 결정해요.",
    steps: [["로컬 LLM", "/ax/local/"], ["기업 환경 설계", "/ax/lab/"], ["사내 지식 검색", "/ax/projects/intranet/"], ["보안·데이터 기준", "/roadmap/security-and-privacy/"]] },
  { title: "팀에서 에이전트를 운영하고 싶어요", goal: "로드맵 3~5단계 운영 중심 · 어떤 동작에 승인을 받을지 정하고 문제가 생기면 자동화를 중단해요.",
    steps: [["워크플로우", "/ax/workflow/"], ["하네스 설정", "/tips/#harness"], ["운영 검증", "/ax/operations/"], ["업무 사례", "/cases/"], ["로드맵 4~5단계", "#stage-4"]] },
];

export default function RoadmapPage() {
  const r = roadmap();
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const logos = (nos: string[]): LogoKey[] => [...new Set(nos.map((n) => chapterLogo(n, byNo.get(n)!.track)))];
  return (
    <div className="rm">
      <JsonLd
        data={[
          breadcrumbJsonLd([["로드맵", "/roadmap/"]]),
          courseJsonLd({
            name: "AX 엔지니어 5단계 학습 로드맵",
            description: "직무 이해, 기술 7영역, 업무 전환 8단계, 실습 프로젝트 5개, 업무 사례 15개로 이어지는 AX 엔지니어 표준 로드맵이에요.",
            path: "/roadmap/",
            items: r.topics.map((t) => ({ name: t.t, path: `/roadmap/${t.slug}/` })),
          }),
        ]}
      />
      <PageHead
        title="학습 로드맵"
        lede="아래 5단계 기준 로드맵을 먼저 훑거나, 내 상황에 맞는 경로로 바로 들어가세요. 도해와 브라우저 실습은 AX 엔지니어링 수업과 이어져요."
      />
      <nav className="rm-jump" aria-label="학습 경로">
        <Link href="/start/">처음 시작하는 분께</Link>
        <Link href="/ax/">도해·실습 수업 (AX 엔지니어링)</Link>
        <a href="#stages">로드맵 5단계 보기</a>
      </nav>

      <section className="sec rm-paths">
        <SecHead title="상황별 경로" />
        {paths.map((path) => (
          <div className="rm-path study-path" key={path.title}>
            <h3>{path.title}</h3>
            <p>{path.goal}</p>
            <ol>
              {path.steps.map(([title, href], i) => (
                <li key={href}>
                  {i > 0 && <ChevronRight aria-hidden />}
                  {href.startsWith("#") ? <a href={href}>{title}</a> : <Link href={href}>{title}</Link>}
                </li>
              ))}
            </ol>
          </div>
        ))}
      </section>

      <section className="sec">
        <h2 id="stages">AX 엔지니어 로드맵</h2>
        <p className="lede">
          다섯 단계를 차례로 따라가요. 기준 문서와 통과 기준은 여기서 확인하고, 도해와 실행 실습은{" "}
          <Link href="/ax/">AX 엔지니어링</Link>에서 이어서 해요. 주제 옆의 로고는 먼저 익힐 기초 강의를 가리켜요.
        </p>
        <nav className="rm-jump" aria-label="단계 바로 가기">
          {r.stages.map((s) => (
            <a href={`#stage-${s.no}`} key={s.no}>
              {s.no}단계
            </a>
          ))}
        </nav>
        {r.stages.map((s) => (
          <section key={s.no} className="rm-stage" id={`stage-${s.no}`}>
            <h3>
              <span className="rm-sno">{s.no}단계</span> {s.title}
            </h3>
            <ul className="rows">
              {s.no === 5
                ? r.cases.map((c) => (
                    <li key={c.id}>
                      <Link className="row" href={`/library/cases/${c.id}/`}>
                        <span className="tx">
                          <b>{c.t}</b>
                          <span>{c.area}</span>
                        </span>
                        <span className="meta">
                          {c.runnable && <span className="badge ok">실행 예제</span>}
                          <Diff v={c.diff} />
                        </span>
                        <ChevronRight className="go" aria-hidden />
                      </Link>
                    </li>
                  ))
                : s.topics.map((t) => {
                    const nos = topicChapters(t.slug);
                    const soon = links().byTopic[t.slug]?.soon;
                    return (
                      <li key={t.slug}>
                        <Link className="row" href={`/roadmap/${t.slug}/`}>
                          <span className="no">
                            {s.no}.{t.n}
                          </span>
                          <span className="tx">
                            <b>{t.t}</b>
                            {t.q && <span>{t.q}</span>}
                          </span>
                          {nos.length ? (
                            <span className="meta">
                              <Logos ks={logos(nos)} size={22} />
                            </span>
                          ) : t.kind === "area" ? (
                            <span className="meta">강의 준비 중{soon ? `: ${soon}` : ""}</span>
                          ) : null}
                          <ChevronRight className="go" aria-hidden />
                        </Link>
                      </li>
                    );
                  })}
            </ul>
            <More label={s.checks.length ? "단계 설명과 점검 질문" : "단계 설명"}>
              <p>{s.lede}</p>
              {s.checks.length > 0 && (
                <ul className="rm-checks">
                  {s.checks.map((c) => (
                    <li key={c}>{c}</li>
                  ))}
                </ul>
              )}
            </More>
          </section>
        ))}
      </section>
    </div>
  );
}
