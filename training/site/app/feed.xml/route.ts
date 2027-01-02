import { news } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { rssResponse } from "@/lib/rss";
import { DEFAULT_DESCRIPTION, SITE_NAME } from "@/lib/seo";

export const dynamic = "force-static";

export function GET() {
  return rssResponse({
    title: SITE_NAME,
    description: DEFAULT_DESCRIPTION,
    self: "/feed.xml",
    home: "/",
    items: news()
      .slice(0, 60)
      .map((item) => ({ title: plainInline(item.title), href: item.href, date: item.date, category: item.tag, summary: plainInline(item.summary) })),
  });
}
