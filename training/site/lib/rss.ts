// RSS 2.0 파일을 만들어요. 소식(/feed.xml)과 블로그(/blog/feed.xml)가 같이 써요.
import { absUrl } from "./seo";

export type RssItem = { title: string; href: string; date: string; category: string; summary: string };

function escapeXml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&apos;");
}

function rfc822(dateStr: string): string {
  const d = new Date(`${dateStr}T00:00:00+09:00`);
  return Number.isNaN(d.getTime()) ? new Date().toUTCString() : d.toUTCString();
}

export function rssResponse(opts: { title: string; description: string; self: string; home: string; items: RssItem[] }): Response {
  const items = opts.items;
  const lastBuild = items[0]?.date ? rfc822(items[0].date) : new Date().toUTCString();
  const selfUrl = absUrl(opts.self);
  const homeUrl = absUrl(opts.home);

  const xmlItems = items
    .map((item) => {
      const link = absUrl(item.href);
      return [
        "    <item>",
        `      <title>${escapeXml(item.title)}</title>`,
        `      <link>${link}</link>`,
        `      <guid isPermaLink="true">${link}</guid>`,
        `      <pubDate>${rfc822(item.date)}</pubDate>`,
        `      <category>${escapeXml(item.category)}</category>`,
        `      <description>${escapeXml(item.summary)}</description>`,
        "    </item>",
      ].join("\n");
    })
    .join("\n");

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapeXml(opts.title)}</title>
    <link>${homeUrl}</link>
    <description>${escapeXml(opts.description)}</description>
    <language>ko</language>
    <lastBuildDate>${lastBuild}</lastBuildDate>
    <atom:link href="${selfUrl}" rel="self" type="application/rss+xml" />
${xmlItems}
  </channel>
</rss>
`;

  return new Response(xml, {
    headers: {
      "Content-Type": "application/rss+xml; charset=utf-8",
    },
  });
}
