import { news } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { absUrl, DEFAULT_DESCRIPTION, SITE_NAME } from "@/lib/seo";

export const dynamic = "force-static";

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

export function GET() {
  const items = news().slice(0, 60);
  const lastBuild = items[0]?.date ? rfc822(items[0].date) : new Date().toUTCString();
  const selfUrl = absUrl("/feed.xml");
  const homeUrl = absUrl("/");

  const xmlItems = items
    .map((item) => {
      const link = absUrl(item.href);
      const title = escapeXml(plainInline(item.title));
      const desc = escapeXml(plainInline(item.summary));
      const category = escapeXml(item.tag);
      return [
        "    <item>",
        `      <title>${title}</title>`,
        `      <link>${link}</link>`,
        `      <guid isPermaLink="true">${link}</guid>`,
        `      <pubDate>${rfc822(item.date)}</pubDate>`,
        `      <category>${category}</category>`,
        `      <description>${desc}</description>`,
        "    </item>",
      ].join("\n");
    })
    .join("\n");

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapeXml(SITE_NAME)}</title>
    <link>${homeUrl}</link>
    <description>${escapeXml(DEFAULT_DESCRIPTION)}</description>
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
