import type { MetadataRoute } from "next";
import { getMenus } from "@/data/menus";
import { siteUrl } from "@/data/site";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const menus = await getMenus();
  const menuPages = menus.map((m) => ({
    url: `${siteUrl}/menu/${m.id}`,
  }));

  return [
    { url: siteUrl },
    { url: `${siteUrl}/menu` },
    { url: `${siteUrl}/about` },
    ...menuPages,
  ];
}
