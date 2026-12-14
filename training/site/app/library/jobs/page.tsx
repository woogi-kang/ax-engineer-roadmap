import type { Metadata } from "next";
import Link from "next/link";
import { ChevronDown } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library } from "@/lib/library";
import { libCounts } from "@/lib/home";
import { Crumb } from "@/components/ui";
import LibTiles from "@/components/LibTiles";
import Jobs from "./Jobs";
import styles from "./jobs.module.css";
import "../library.css";

export const metadata: Metadata = { title: "채용 현황" };

export default async function JobsPage() {
  const { hiring, hiringMd, ROLE_KO, TAG_KO } = library();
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
    <div className={styles.page}>
      <Crumb items={[["사례와 자료", "/cases/"], ["채용 현황"]]} />
      {months.length ? (
        <Jobs months={months} roles={ROLE_KO} tags={TAG_KO} counts={libCounts()}>
          <nav aria-label="채용 관련 자료">
            <a href={ghBlob(src)}>수집 기준</a>
            <a href={ghBlob("research/hiring-signals.md")}>공고로 보는 AX 직무 해설</a>
            <Link href="/roadmap/#stage-1">로드맵 1단계</Link>
            <a href={ghBlob("LICENSE")}>자료 이용 조건</a>
          </nav>
          <div className="doc">
            {await Promise.all(topics.map(async ([title, md]) => (
              <details key={title}>
                <summary>{title}<ChevronDown aria-hidden="true" /></summary>
                <div className="in prose" dangerouslySetInnerHTML={{ __html: await renderRoadmapMd(src, md) }} />
              </details>
            )))}
          </div>
        </Jobs>
      ) : (
        <>
          <h1>채용 현황</h1>
          <LibTiles on="jobs" />
          <p className="soonbox">아직 모은 달이 없어요.</p>
        </>
      )}
    </div>
  );
}
