import type { Metadata } from "next";
import Link from "next/link";
import { load } from "@/lib/content";
import { roadmap } from "@/lib/roadmap";
import { topicChapters, links } from "@/lib/links";
import { chapterLogo, type LogoKey } from "@/lib/logos";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import RoadmapExplorer, { type RoadmapStageView } from "./RoadmapExplorer";
import "./roadmap.css";

export const metadata: Metadata = pageMeta({
  path: "/roadmap/",
  title: "AX 엔지니어 5단계 학습 로드맵",
  description:
    "AX 엔지니어 5단계 로드맵과 상황별 학습 경로를 안내해요. 직무 이해, 기술 7영역, 업무 전환 8단계, 프로젝트 5개, 업무 사례 15개로 이어져요.",
  keywords: [
    "AX 엔지니어 로드맵",
    "AI 엔지니어 로드맵",
    "AI 엔지니어 커리큘럼",
    "LLM 학습 순서",
    "AI 에이전트 로드맵",
    "업무 전환 8단계",
  ],
});

export default function RoadmapPage() {
  const r = roadmap();
  const allChapters = load().chapters;
  const byNo = new Map(allChapters.map((c) => [c.no, c]));
  const logos = (nos: string[]): LogoKey[] => [...new Set(nos.map((n) => chapterLogo(n, byNo.get(n)!.track)))];
  const linkIndex = links();

  const stages: RoadmapStageView[] = r.stages.map((s) => ({
    no: s.no,
    title: s.title,
    lede: s.lede,
    checks: s.checks,
    topics: s.topics.map((t) => ({
      slug: t.slug,
      n: t.n,
      kind: t.kind,
      title: t.t,
      desc: t.q,
      logos: logos(topicChapters(t.slug)),
      soon: linkIndex.byTopic[t.slug]?.soon,
    })),
  }));

  const cases = r.cases.map((c) => ({
    id: c.id,
    title: c.t,
    area: c.area,
    industry: c.industry,
    diff: c.diff,
    runnable: c.runnable,
  }));

  return (
    <div className="rm">
      <JsonLd
        data={[
          breadcrumbJsonLd([["로드맵", "/roadmap/"]]),
          courseJsonLd({
            name: "AX 엔지니어 5단계 학습 로드맵",
            description:
              "직무 이해, 기술 7영역, 업무 전환 8단계, 실습 프로젝트 5개, 업무 사례 15개로 이어지는 AX 엔지니어 표준 로드맵이에요.",
            path: "/roadmap/",
            items: r.topics.map((t) => ({ name: t.t, path: `/roadmap/${t.slug}/` })),
          }),
        ]}
      />
      <header className="rm-head">
        <div>
          <span className="eyebrow">5-STAGE LEARNING ROADMAP</span>
          <h1>내 목표에 맞춰 읽는 5단계 로드맵</h1>
          <p className="rm-sub">
            위에서 내 상황을 고르면 왼쪽 5단계 중 꼭 봐야 할 단계가 표시되고, 오른쪽에서 바로 실행할 순서로 정리돼요.
          </p>
        </div>
        <nav className="rm-head-pills" aria-label="관련 안내">
          <Link className="badge" href="/start/">
            시작 안내
          </Link>
          <Link className="badge" href="/ax/">
            AX 허브
          </Link>
          <Link className="badge" href="/lectures/">
            기초 {allChapters.length}강 연결
          </Link>
        </nav>
      </header>

      <RoadmapExplorer stages={stages} cases={cases} />
    </div>
  );
}
