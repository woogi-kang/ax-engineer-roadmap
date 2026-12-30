import type { Metadata } from "next";
import Link from "next/link";
import FilterChips from "@/components/FilterChips";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
import { BLOG_FEED, CATEGORIES, postHref, posts } from "@/lib/blog";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import { Cover, KindDate, Mark, Together } from "./BlogParts";
import "@/components/parts.css";
import "./blog.css";

const DESC = "강의에 넣지 않은 AI·개발 뉴스, 바로 써 볼 팁, 직접 써 본 기술 후기를 모았어요. 글은 공개 레포에서 누구나 고치고 제안할 수 있어요.";

export const metadata: Metadata = pageMeta({
  path: "/blog/",
  title: "블로그",
  description: DESC,
  keywords: ["AX Engineer Roadmap 블로그", "AI 개발 뉴스", "개발 팁", "기술 후기"],
  feed: { url: BLOG_FEED, title: "블로그 RSS" },
});

const KINDS = CATEGORIES.map((c) => ({ value: c, label: c, count: posts().filter((p) => p.category === c).length }));

export default function BlogPage() {
  const all = posts();
  const [first, ...rest] = all;
  return (
    <div className="bl">
      <JsonLd
        data={[
          breadcrumbJsonLd([["블로그", "/blog/"]]),
          collectionPageJsonLd({
            name: "AX Engineer Roadmap 블로그",
            description: DESC,
            path: "/blog/",
            items: all.map((p) => ({ name: p.title, path: postHref(p) })),
          }),
        ]}
      />
      <PageHead title="블로그" lede="강의에 넣지 않은 뉴스, 팁, 후기를 올려요." />
      {rest.length > 0 && (
        <div className="filters">
          <FilterChips target="#blog-list" label="글 분류" param="kind" options={KINDS} />
        </div>
      )}
      <div id="blog-list" className={rest.length ? "has-rest" : undefined}>
        <Link className="bl-lead" href={postHref(first)} data-f={first.category}>
          <Cover p={first} />
          <span className="bl-tx">
            <KindDate p={first} />
            <strong>{first.title}</strong>
            <span>{first.summary}</span>
          </span>
        </Link>
        {rest.length > 0 ? (
          <div className="two bl-two">
            <ul className="rows">
              {rest.map((p) => (
                <li key={p.slug} data-f={p.category}>
                  <Link className="bl-row" href={postHref(p)}>
                    <span className="bl-th"><Mark p={p} size={40} /></span>
                    <span className="bl-tx">
                      <KindDate p={p} />
                      <strong>{p.title}</strong>
                      <span>{p.summary}</span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
            <Together />
          </div>
        ) : (
          <Together wide />
        )}
      </div>
    </div>
  );
}
