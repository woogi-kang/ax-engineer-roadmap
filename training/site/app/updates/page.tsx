import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load, news, type NewsItem } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { PageHead, SecHead } from "@/components/ui";
import FilterChips from "@/components/FilterChips";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";

const DESC = "사이트와 커리큘럼의 주요 업데이트 노트와 날짜별 새 강의 공개 내역을 모아 보여 줘요.";

export const metadata: Metadata = pageMeta({
  path: "/updates/",
  title: "새 강의와 업데이트 소식",
  description: DESC,
  keywords: ["AX Engineer Roadmap 업데이트", "릴리스 노트", "새 강의 공개", "커리큘럼 변경 사항"],
});

export default function UpdatesPage() {
  const items = news();
  // 새 강의는 단계 안 순서("파이썬 프로그래밍 1") 대신 강의 제목과 과목 배지를 보여 줘요.
  const byHref = new Map(load().chapters.map((c) => [`/chapters/${c.dir}/`, c]));
  const updateItems = items.filter((n) => n.kind === "update");
  const months = [...Map.groupBy(updateItems, (n) => n.date.slice(0, 7))];
  const chapterItems = items.filter((n) => n.kind === "chapter");
  const latestChapterDate = chapterItems[0]?.date;
  const recentChapters = latestChapterDate ? chapterItems.filter((n) => n.date === latestChapterDate) : [];
  const earlierChapters = latestChapterDate ? chapterItems.filter((n) => n.date !== latestChapterDate) : [];
  const oldestEarlierDate = earlierChapters.at(-1)?.date;
  const newestEarlierDate = earlierChapters[0]?.date;

  const big = new Set(updateItems.slice(0, 3));

  const renderChapterRow = (n: NewsItem) => {
    const c = byHref.get(n.href);
    return (
      <li key={n.href}>
        <Link className="row nw" href={n.href}>
          <time className="no" dateTime={n.date}>{n.date}</time>
          <span className="tx">
            <b>{c ? plainInline(c.title) : n.title}</b>
            <span>{plainInline(n.summary)}</span>
          </span>
          <span className="meta">{c?.stageTitle ?? "새 강의"}</span>
          <ChevronRight className="go" aria-hidden />
        </Link>
      </li>
    );
  };

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([["소식", "/updates/"]]),
          collectionPageJsonLd({
            name: "AX Engineer Roadmap 소식 · 업데이트",
            description: DESC,
            path: "/updates/",
            items: updateItems.map((u) => ({ name: plainInline(u.title), path: u.href })),
          }),
        ]}
      />
      <PageHead title="소식" lede="새로 올라온 강의와 사이트에서 달라진 점이에요." />
      <div className="filters">
        <FilterChips
          target="#news-list"
          label="소식 종류"
          param="kind"
          options={[
            { value: "update", label: "업데이트", count: updateItems.length },
            { value: "chapter", label: "새 강의", count: chapterItems.length },
          ]}
        />
      </div>
      <div id="news-list">
        <section data-f="update" aria-labelledby="updates-heading">
          <SecHead
            title={<span id="updates-heading">주요 업데이트</span>}
          />
          {months.map(([month, list]) => (
            <div className="up-month" key={month}>
              <h3>{`${month.slice(0, 4)}년 ${Number(month.slice(5))}월`}</h3>
              <ul className="rows">
                {list.map((n) => (
                  <li key={n.href}>
                    <Link className="row nw" href={n.href}>
                      <time className="no" dateTime={n.date}>{n.date}</time>
                      <span className="tx">
                        <b>{plainInline(n.title)}</b>
                        {big.has(n) && <span>{plainInline(n.summary)}</span>}
                      </span>
                      <ChevronRight className="go" aria-hidden />
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>

        <section className="sec" data-f="chapter" aria-labelledby="chapters-heading">
          <SecHead
            title={<span id="chapters-heading">{latestChapterDate ? `최근 공개한 강의 ${recentChapters.length}강` : "최근 공개한 강의"}</span>}
          />
          <p className="up-date">{latestChapterDate}</p>
          {[...Map.groupBy(recentChapters, (n) => byHref.get(n.href)?.stageTitle ?? "그 밖의 강의")].map(([subject, list]) => (
            <div className="up-new" key={subject}>
              <h3>{subject} <span>{list.length}강</span></h3>
              <ul className="rows up-same">{list.map(renderChapterRow)}</ul>
            </div>
          ))}
          {earlierChapters.length > 0 && (
            <details className="more" style={{ maxWidth: "none" }}>
              <summary>
                <ChevronRight aria-hidden="true" />
                그 전에 공개한 강의 {earlierChapters.length}강
                {oldestEarlierDate && newestEarlierDate ? ` (${oldestEarlierDate} ~ ${newestEarlierDate})` : ""}
              </summary>
              <div>
                {[...Map.groupBy(earlierChapters, (n) => byHref.get(n.href)?.stageTitle ?? "그 밖의 강의")].map(([subject, list]) => (
                  <details className="more up-subject" key={subject}>
                    <summary>
                      <ChevronRight aria-hidden="true" />
                      {subject} {list.length}강
                    </summary>
                    <div>
                      <ul className="rows">{list.map(renderChapterRow)}</ul>
                    </div>
                  </details>
                ))}
              </div>
            </details>
          )}
        </section>
      </div>
    </>
  );
}
