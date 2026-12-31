// 소식의 짧은 이름, 거르기 값, 그림(content/updates-view.json)을 읽어요.
import data from "@/content/updates-view.json";
import type { LogoKey } from "./logos";

export type UpdateRow = { title: string; sub: string; href: string; logo?: LogoKey; icon?: string };
export type UpdateView = {
  title: string;
  kind: string[];
  logo?: LogoKey;
  icon?: string;
  picture?: string;
  rows?: UpdateRow[];
  start?: { text: string; label: string; href: string };
};
/** 아직 적지 않은 소식은 원래 제목으로 보여 줘요 */
export const updateView = (dir: string, title: string): UpdateView =>
  (data.updates as Record<string, UpdateView>)[dir] ?? { title: title.replace(/`/g, ""), kind: ["screen"], icon: "megaphone" };
/** "2026-12-23" → "2026년 12월 23일" */
export const dateKo = (d: string) => `${d.slice(0, 4)}년 ${Number(d.slice(5, 7))}월${d.length > 7 ? ` ${Number(d.slice(8))}일` : ""}`;
