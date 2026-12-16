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
  title: "소식",
  description: DESC,
  keywords: ["AX Engineer Roadmap 업데이트", "릴리스 노트", "새 강의 공개", "커리큘럼 변경 사항"],
});

export default function UpdatesPage() {
  const items = news();
  // 새 강의는 단계 안 순서("파이썬 프로그래밍 1") 대신 강의 제목과 과목 배지를 보여 줘요.
  const byHref = new Map(load().chapters.map((c) => [`/chapters/${c.dir}/`, c]));
  const updateItems = items.filter((n) => n.kind === "update");
  const chapterItems = items.filter((n) => n.kind === "chapter");
  const latestChapterDate = chapterItems[0]?.date;
  const recentChapters = latestChapterDate ? chapterItems.filter((n) => n.date === latestChapterDate) : [];
  const earlierChapters = latestChapterDate ? chapterItems.filter((n) => n.date !== latestChapterDate) : [];
  const oldestEarlierDate = earlierChapters.at(-1)?.date;
  const newestEarlierDate = earlierChapters[0]?.date;

  const renderChapterRow = (n: NewsItem) => {
    const c = byHref.get(n.href);
    return (
      <li key={n.href}>
        <Link className="row" href={n.href}>
          <time className="no" dateTime={n.date}>{n.date}</time>
          <span className="tx">
            <b>{c ? plainInline(c.title) : n.title}</b>
            <span>{plainInline(n.summary)}</span>
          </span>
          <span className="meta"><span className="badge">{c?.stageTitle ?? "새 강의"}</span></span>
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
      <PageHead title="소식" lede="사이트 기능과 커리큘럼 변경 사항, 날짜별 새 강의 공개 내역을 남겨요." />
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
        <span className="count">업데이트 {updateItems.length}건 · 새 강의 {chapterItems.length}강</span>
      </div>
      <div id="news-list">
        <section data-f="update" aria-labelledby="updates-heading">
          <SecHead
            title={<span id="updates-heading">주요 업데이트</span>}
            right={<span className="cnt">{updateItems.length}건</span>}
          />
          <ul className="rows">
            {updateItems.map((n) => (
              <li key={n.href}>
                <Link className="row" href={n.href}>
                  <time className="no" dateTime={n.date}>{n.date}</time>
                  <span className="tx">
                    <b>{plainInline(n.title)}</b>
                    <span>{plainInline(n.summary)}</span>
                  </span>
                  <span className="meta"><span className="badge ac">업데이트</span></span>
                  <ChevronRight className="go" aria-hidden />
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section className="sec" data-f="chapter" aria-labelledby="chapters-heading">
          <SecHead
            title={<span id="chapters-heading">새 강의</span>}
            right={<span className="cnt">{chapterItems.length}강</span>}
          />
          <ul className="rows">
            {recentChapters.map(renderChapterRow)}
          </ul>
          {earlierChapters.length > 0 && (
            <details className="more" style={{ maxWidth: "none" }}>
              <summary>
                <ChevronRight aria-hidden="true" />
                이전 새 강의 {earlierChapters.length}강 더 보기
                {oldestEarlierDate && newestEarlierDate ? ` (${oldestEarlierDate} ~ ${newestEarlierDate})` : ""}
              </summary>
              <div>
                <ul className="rows">
                  {earlierChapters.map(renderChapterRow)}
                </ul>
              </div>
            </details>
          )}
        </section>
      </div>
    </>
  );
}
