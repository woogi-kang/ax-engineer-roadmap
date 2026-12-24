import type { Metadata } from "next";
import Link from "next/link";
import { ChevronDown } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library } from "@/lib/library";
import { PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import Jobs from "./Jobs";
import "../library.css";

const DESC = "국내외 AX 엔지니어·AI 엔지니어·AI 자동화 직무 채용 공고를 확인일순으로 정리하고 직무별 요구 기술과 동향을 분석해요.";

export const metadata: Metadata = pageMeta({
  path: "/library/jobs/",
  title: "AX 엔지니어 채용 현황 · 국내외 공고 분석",
  description: DESC,
  keywords: ["AX 엔지니어 채용 현황", "AI 엔지니어 채용 공고", "AI 전환 직무", "AX 직무 요구 기술", "채용 동향"],
});

export default async function JobsPage() {
  const { hiring, hiringTotal, supplement, hiringMd, ROLE_KO, TAG_KO } = library();
  const src = "research/hiring-monthly/README.md";
  const topics = [
    ["한계", hiringMd.limits],
    ["수집 범위", hiringMd.scope],
    ["직무 범위", hiringMd.roles],
    ["분류와 상태", hiringMd.status],
  ];
  const months = hiring.toReversed().map((m) => ({
    ...m,
    source: ghBlob(`research/hiring-monthly/${m.month}.md`),
  }));
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([["채용 현황", "/library/jobs/"]]),
          collectionPageJsonLd({
            name: "AX/AI 엔지니어 채용 현황",
            description: DESC,
            path: "/library/jobs/",
          }),
        ]}
      />
      <PageHead title="채용 현황" lede="AX 엔지니어, AI 에이전트 개발, FDE(고객사에 들어가 시스템을 만드는 엔지니어) 공고를 달마다 모았어요. 막대를 누르면 아래 목록이 걸러져요." />
      {hiringTotal > 0 ? (
        <Jobs
          months={months}
          supplement={supplement}
          additionsSource={ghBlob("research/hiring-additions.json")}
          roles={ROLE_KO}
          tags={TAG_KO}
        >
          <nav aria-label="채용 관련 자료">
            <a href={ghBlob(src)}>월간 수집 기준</a>
            <a href={ghBlob("research/hiring-signals.md")}>공고로 보는 AX 직무 해설</a>
            <Link href="/roadmap/#stage-1">로드맵 1단계</Link>
            <a href={ghBlob("LICENSE")}>자료 이용 조건</a>
          </nav>
          <div className="doc">
            {await Promise.all(
              topics.map(async ([title, md]) => (
                <details key={title}>
                  <summary>
                    월간 조사 · {title}
                    <ChevronDown aria-hidden="true" />
                  </summary>
                  <div className="in prose" dangerouslySetInnerHTML={{ __html: await renderRoadmapMd(src, md) }} />
                </details>
              )),
            )}
          </div>
        </Jobs>
      ) : (
        <p className="soonbox">아직 모은 달이 없어요.</p>
      )}
    </>
  );
}
