import { BLOG_FEED, postHref, posts } from "@/lib/blog";
import { rssResponse } from "@/lib/rss";
import { SITE_NAME } from "@/lib/seo";

export const dynamic = "force-static";

export function GET() {
  return rssResponse({
    title: `블로그 · ${SITE_NAME}`,
    description: "강의에 넣지 않은 뉴스, 팁, 후기예요.",
    self: BLOG_FEED,
    home: "/blog/",
    items: posts()
      .slice(0, 60)
      .map((p) => ({ title: p.title, href: postHref(p), date: p.date, category: p.category, summary: p.summary })),
  });
}
