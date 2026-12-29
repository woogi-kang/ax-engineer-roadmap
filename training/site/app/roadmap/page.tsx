import type { Metadata } from "next";
import { roadmap } from "@/lib/roadmap";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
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

/** README의 표 설명 가운데 처음 온 사람이 읽기 어려운 것만 풀어 써요. */
const DESC_KO: Record<string, string> = {
  "proficiency-levels": "입문부터 팀을 이끄는 수준까지 네 단계를 가르는 기준",
  "competency-map": "맡은 일을 해내는 데 필요한 능력 여덟 가지",
  "software-and-api": "기존 시스템에 안전하게 잇기",
  "llm-foundations": "모델의 한계와 비용 알기",
  "agent-systems": "맡길 때와 멈출 때 정하기",
  "tools-and-mcp": "제안과 실행 사이에 승인 두기",
  "evaluation-and-testing": "바꾸기 전과 후를 같은 문제로 재기",
  "production-operations": "품질과 장애를 보고 되돌리기",
  "security-and-privacy": "데이터와 권한을 단계마다 막기",
};

export default function RoadmapPage() {
  const r = roadmap();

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
      desc: DESC_KO[t.slug] ?? t.q,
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
      <PageHead title="로드맵" lede="내 상황을 누르면 먼저 볼 단계가 켜져요." />

      <RoadmapExplorer stages={stages} cases={cases} />
    </div>
  );
}
