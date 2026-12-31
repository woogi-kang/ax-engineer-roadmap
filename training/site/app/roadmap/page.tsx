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

/** 단계마다 화면에 쓰는 짧은 한 줄과 넘어가는 기준. 긴 설명은 주제 문서에 있어요. */
const STAGE_KO: Record<number, { lede: string; checks: string[] }> = {
  1: { lede: "맡는 일과 회사마다 다른 역할을 살펴봐요.", checks: ["AX 엔지니어가 하는 일과 혼자 정하지 않는 일을 나눠 설명해요", "공고 하나를 골라 발굴, 구현, 운영, 지원 가운데 어디에 무게가 있는지 말해요"] },
  2: { lede: "더 단순한 방식으로 충분하면 그 방식을 써요.", checks: ["규칙, 검색, 초안, 승인, 에이전트 가운데 무엇이 필요한지 근거를 들어 골라요", "정상, 경계, 실패 입력으로 평가 세트를 만들어 다시 돌려요"] },
  3: { lede: "한 업무를 고르고 운영하기까지 여덟 단계로 나아가요.", checks: ["고른 업무의 지금 흐름, 기다리는 곳, 예외, 인수인계를 그려요", "없앨 단계, 사람이 판단할 단계, AI가 도울 단계를 나눠요"] },
  4: { lede: "P1부터 차례로 범위를 넓혀요.", checks: ["코드와 함께 평가, 승인, 실패, 복구 기록을 남겨요", "실제 조직에 접근할 수 없으면 공개 시뮬레이션으로 끝까지 해 봐요"] },
  5: { lede: "내 업무와 닮은 사례를 골라 승인 지점과 실패 대응을 견줘요.", checks: [] },
};

export default function RoadmapPage() {
  const r = roadmap();

  const stages: RoadmapStageView[] = r.stages.map((s) => ({
    no: s.no,
    title: s.title,
    lede: STAGE_KO[s.no].lede,
    checks: STAGE_KO[s.no].checks,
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
