import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load, news } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { PageHead } from "@/components/ui";
import FilterChips from "@/components/FilterChips";

export const metadata: Metadata = { title: "소식" };

export default function UpdatesPage() {
  const items = news();
  // 새 강의는 단계 안 순서("파이썬 프로그래밍 1") 대신 강의 제목만 보여 줘요.
  const byHref = new Map(load().chapters.map((c) => [`/chapters/${c.dir}/`, c]));
  return (
    <>
      <PageHead title="소식" lede="새 강의가 올라오거나 슬라이드 보는 방법이 바뀌면 여기에 남겨요." />
      <div className="filters">
        <FilterChips
          target="#news-list"
          label="소식 종류"
          param="kind"
          options={[
            { value: "update", label: "업데이트", count: items.filter((n) => n.kind === "update").length },
            { value: "chapter", label: "새 강의", count: items.filter((n) => n.kind === "chapter").length },
          ]}
        />
      </div>
      <ul className="rows" id="news-list">
        {items.map((n) => {
          const c = n.kind === "chapter" ? byHref.get(n.href) : undefined;
          return (
            <li key={n.href} data-f={n.kind}>
              <Link className="row" href={n.href}>
                <time className="no" dateTime={n.date}>{n.date}</time>
                <span className="tx">
                  <b>{c ? plainInline(c.title) : n.title}</b>
                  <span>{plainInline(n.summary)}</span>
                </span>
                <span className="meta"><span className="badge">{n.kind === "update" ? "업데이트" : "새 강의"}</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          );
        })}
      </ul>
    </>
  );
}
