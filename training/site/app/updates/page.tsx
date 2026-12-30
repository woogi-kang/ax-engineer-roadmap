import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load, news } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { updateView } from "@/lib/updates-view";
import { Fold } from "@/components/Parts";
import { Ic, Logo, PageHead, SecHead } from "@/components/ui";
import FilterChips from "@/components/FilterChips";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./updates.css";

const DESC = "사이트와 커리큘럼의 주요 업데이트 노트와 날짜별 새 강의 공개 내역을 모아 보여 줘요.";

export const metadata: Metadata = pageMeta({
  path: "/updates/",
  title: "새 강의와 업데이트 소식",
  description: DESC,
  keywords: ["AX Engineer Roadmap 업데이트", "릴리스 노트", "새 강의 공개", "커리큘럼 변경 사항"],
});

const KINDS = [{ value: "lesson", label: "강의" }, { value: "lab", label: "실습" }, { value: "screen", label: "화면" }];

export default function UpdatesPage() {
  const items = news();
  const { updates, chapters } = load();
  const byHref = new Map(chapters.map((c) => [`/chapters/${c.dir}/`, c]));
  const list = items.filter((n) => n.kind === "update").map((n) => {
    const u = updates.find((x) => `/updates/${x.dir}/` === n.href)!;
    return { ...n, view: updateView(u.dir, u.title) };
  });
  const months = [...Map.groupBy(list, (n) => n.date.slice(0, 7))];
  const thisYear = list[0]?.date.slice(0, 4);
  const lessons = items.filter((n) => n.kind === "chapter").map((n) => ({ ...n, c: byHref.get(n.href)! }));

  return (
    <div className="up">
      <JsonLd
        data={[
          breadcrumbJsonLd([["소식", "/updates/"]]),
          collectionPageJsonLd({
            name: "AX Engineer Roadmap 소식 · 업데이트",
            description: DESC,
            path: "/updates/",
            items: list.map((u) => ({ name: plainInline(u.title), path: u.href })),
          }),
        ]}
      />
      <PageHead title="소식" lede="새 강의와 달라진 화면을 알려요." />
      <div className="filters">
        <FilterChips target="#news-list" label="소식 종류" param="kind" options={KINDS} />
      </div>
      <div id="news-list">
        {months.map(([month, rows]) => (
          <section className="up-group" key={month} data-f={[...new Set(rows.flatMap((n) => n.view.kind))].join(" ")}>
            <SecHead title={`${month.startsWith(thisYear) ? "" : `${month.slice(0, 4)}년 `}${Number(month.slice(5))}월`} />
            <ul className="rows">
              {rows.map((n) => (
                <li key={n.href} data-f={n.view.kind.join(" ")}>
                  <Link className="row" href={n.href}>
                    <time className="up-day" dateTime={n.date}>{n.date.slice(8)}</time>
                    <span className="ib">{n.view.logo ? <Logo k={n.view.logo} size={28} /> : <Ic n={n.view.icon!} />}</span>
                    <span className="tx"><b>{n.view.title}</b></span>
                    <ChevronRight className="go" aria-hidden />
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
        <section className="sec" data-f="lesson">
          <SecHead title="강의마다 올라온 날" />
          <div className="folds">
            {[...Map.groupBy(lessons, (n) => n.c.stageTitle)].map(([subject, rows]) => (
              <Fold key={subject} title={<>{subject} <small className="up-count">{rows.length}강</small></>}>
                <ul className="rows up-lessons">
                  {rows.map((n) => (
                    <li key={n.href}>
                      <Link className="row" href={n.href}>
                        <span className="tx"><b>{plainInline(n.c.title)}</b><span>{plainInline(n.summary)}</span></span>
                        <time dateTime={n.date}>{`${Number(n.date.slice(5, 7))}월 ${Number(n.date.slice(8))}일`}</time>
                      </Link>
                    </li>
                  ))}
                </ul>
              </Fold>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
