// 챕터 README에서 학습 목표, 구성(파트와 쪽), 절을 꺼내요.
import fs from "node:fs";
import path from "node:path";
import { ROOT } from "./content";

export type Part = { name: string; from: number; to: number; desc: string };

function readmeOf(relDir: string) {
  return fs.readFileSync(path.join(ROOT, relDir, "README.md"), "utf8");
}
const sect = (md: string, name: string) => (md.split(/^## /m).find((x) => x.startsWith(name)) ?? "").split("\n").slice(1).join("\n").trim();
const rows = (md: string) =>
  md
    .split("\n")
    .filter((l) => l.startsWith("|"))
    .slice(2)
    .map((l) => l.split("|").slice(1, -1).map((x) => x.trim()));

export function chapterInfo(relDir: string) {
  const md = readmeOf(relDir);
  const goals = sect(md, "학습 목표")
    .split("\n")
    .filter((l) => l.startsWith("- "))
    .map((l) => l.slice(2));
  const parts: Part[] = rows(sect(md, "구성"))
    .filter((r) => r.length >= 2 && /\d/.test(r[1]))
    .map(([name, range, desc = ""]) => {
      const [a, b] = range.split(/[–~-]/).map((x) => parseInt(x, 10));
      return { name: name.replace(/^\d+\s*(?:\.|·)\s*/, ""), from: a, to: b || a, desc };
    });
  return { goals, parts };
}

