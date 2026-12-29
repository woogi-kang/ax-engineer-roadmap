import type { Metadata } from "next";
import fs from "node:fs";
import path from "node:path";
import { glossary } from "@/lib/search";
import { load } from "@/lib/content";
import { strip, topicBySlug } from "@/lib/roadmap";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, definedTermSetJsonLd, pageMeta } from "@/lib/seo";
import Glossary, { type TermGroup } from "./Glossary";
import "./glossary.css";

const DESC = "AX 용어가 업무에서 뜻하는 것과 꼭 물을 질문, 이어서 볼 로드맵 주제와 강의를 한눈에 정리한 비개발자·실무자용 AX 용어 사전이에요.";

export const metadata: Metadata = pageMeta({
  path: "/glossary/",
  title: "AX 용어 사전",
  description: DESC,
  keywords: ["AX 용어 사전", "AI 용어 정리", "RAG 뜻", "MCP 뜻", "Eval 뜻", "LLM 용어", "에이전트 뜻"],
});

type Links = { groups: { key: string; title: string; terms: [string, string][] }[]; terms: Record<string, { topics?: string[]; chapters?: string[] }> };

export default function GlossaryPage() {
  const links = JSON.parse(fs.readFileSync(path.join(process.cwd(), "content", "glossary-links.json"), "utf8")) as Links;
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const raw = new Map(glossary().map((g) => [g.term, g]));
  const placed = links.groups.flatMap((g) => g.terms.map(([t]) => t));
  for (const k of [...placed, ...Object.keys(links.terms)]) if (!raw.has(k)) throw new Error(`glossary-links.json: 용어 안내에 없는 용어 ${k}`);
  for (const k of raw.keys()) if (!placed.includes(k)) throw new Error(`glossary-links.json groups에 용어를 넣어 주세요: ${k}`);

  const groups: TermGroup[] = links.groups.map((g) => ({
    key: g.key,
    title: g.title,
    terms: g.terms.map(([term, mean]) => {
      const x = raw.get(term)!;
      const l = links.terms[term] ?? {};
      return {
        id: x.id,
        name: strip(term).replace(/\s*\(.*\)$/, ""),
        full: strip(term),
        mean,
        ask: strip(x.ask),
        q: strip(`${x.term} ${mean} ${x.mean} ${x.ask}`).replace(/`/g, "").toLowerCase(),
        links: [
          ...(l.chapters ?? []).map((n) => ({ href: `/chapters/${byNo.get(n)!.dir}/`, title: byNo.get(n)!.title, sub: byNo.get(n)!.label })),
          ...(l.topics ?? []).map((slug) => ({ href: `/roadmap/${slug}/`, title: topicBySlug(slug).t.replace(/^P\d · /, ""), sub: `로드맵 ${topicBySlug(slug).stage}단계` })),
        ],
      };
    }),
  }));

  return (
    <div className="glossary-guide">
      <JsonLd
        data={[
          breadcrumbJsonLd([["용어 사전", "/glossary/"]]),
          definedTermSetJsonLd({
            name: "AX Engineer Roadmap 용어 사전",
            description: DESC,
            path: "/glossary/",
            terms: [...raw.values()].map((x) => ({ id: x.id, name: strip(x.term), description: strip(x.mean) })),
          }),
        ]}
      />
      <Glossary groups={groups} />
    </div>
  );
}
