import type { Metadata } from "next";
import fs from "node:fs";
import path from "node:path";
import Link from "next/link";
import { glossary } from "@/lib/search";
import { load } from "@/lib/content";
import { ghBlob, readRm, strip, topicBySlug, ROADMAP_URL } from "@/lib/roadmap";
import { renderMarkdown } from "@/lib/markdown";
import { chapterLogo } from "@/lib/logos";
import { ChevronRight } from "lucide-react";
import { Logo, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, definedTermSetJsonLd, pageMeta } from "@/lib/seo";
import GlossaryTools from "./GlossaryTools";
import "./glossary.css";

const DESC = "AX 용어가 업무에서 뜻하는 것과 꼭 물을 질문, 이어서 볼 로드맵 주제와 강의를 한눈에 정리한 비개발자·실무자용 AX 용어 사전이에요.";

export const metadata: Metadata = pageMeta({
  path: "/glossary/",
  title: "AX 용어 사전",
  description: DESC,
  keywords: ["AX 용어 사전", "AI 용어 정리", "RAG 뜻", "MCP 뜻", "Eval 뜻", "LLM 용어", "에이전트 뜻"],
});

type GLinks = { terms: Record<string, { topics?: string[]; chapters?: string[] }>; codes: Record<string, { href?: string; repo?: string }> };
const SRC = "start-here/non-developer-glossary.md";
const isKo = (s: string) => /^[가-힣]/.test(s);

export default async function GlossaryPage() {
  const gl = JSON.parse(fs.readFileSync(path.join(process.cwd(), "content", "glossary-links.json"), "utf8")) as GLinks;
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const inline = async (s: string) => (await renderMarkdown(s)).replace(/^<p>|<\/p>\n?$/g, "");
  const raw = glossary();
  for (const k of Object.keys(gl.terms)) if (!raw.some((g) => g.term === k)) throw new Error(`glossary-links.json: 용어 안내에 없는 용어 ${k}`);
  const rows = (
    await Promise.all(
      raw.map(async (x) => ({
        ...x,
        plain: strip(x.term),
        g: isKo(strip(x.term)) ? "ko" : "en",
        termH: await inline(x.term),
        meanH: await inline(x.mean),
        askH: await inline(x.ask),
        q: strip(`${x.term} ${x.mean} ${x.ask}`).replace(/`/g, ""),
        link: gl.terms[x.term] ?? {},
      })),
    )
  ).sort((a, b) => Number(b.plain === "AX") - Number(a.plain === "AX") || (a.g === b.g ? a.plain.localeCompare(b.plain, a.g === "ko" ? "ko" : "en") : a.g === "ko" ? -1 : 1));

  /* 로드맵 코드: 원문 절 "로드맵 코드 한눈에 보기"에서 읽어요 */
  const md = readRm(SRC);
  const codeBlock = md.split("## 로드맵 코드 한눈에 보기")[1]?.split("\n## ")[0] ?? "";
  const codeRows = codeBlock
    .split("\n")
    .filter((l) => /^\|/.test(l) && !/^\|[\s|:-]+\|$/.test(l))
    .slice(1)
    .map((l) => l.slice(1, -1).split(" | ").map((c) => c.trim().replace(/^\|\s*/, "")));
  const codeNote = strip(codeBlock.split("\n\n").map((p) => p.trim()).filter((p) => p && !p.startsWith("|")).join(" "));
  const codes = await Promise.all(
    codeRows.map(async ([c, mean, ask]) => {
      const key = c.replace(/`/g, "");
      const l = gl.codes[key];
      const href = l?.href ?? (l?.repo ? `${ROADMAP_URL}/tree/main/${l.repo}` : undefined);
      return { key, isCode: c.includes("`"), cH: await inline(c), mean: strip(mean), ask: strip(ask), href };
    }),
  );

  return (
    <div className="glossary-guide">
      <JsonLd
        data={[
          breadcrumbJsonLd([["용어 사전", "/glossary/"]]),
          definedTermSetJsonLd({
            name: "AX Engineer Roadmap 용어 사전",
            description: DESC,
            path: "/glossary/",
            terms: rows.map((x) => ({
              id: x.id,
              name: x.plain,
              description: strip(x.mean),
            })),
          }),
        ]}
      />
      <PageHead title="용어 사전" lede="강의와 자료에 나오는 말을 풀어 썼어요." />
      <GlossaryTools total={rows.length} />
      <dl className="gl-list" id="glo">
        {rows.map((x) => (
          <div key={x.id} id={x.id} className="gl-item" data-g={x.g} data-q={x.q}>
            <dt dangerouslySetInnerHTML={{ __html: x.termH }} />
            <dd className="gl-mean" dangerouslySetInnerHTML={{ __html: x.meanH }} />
            <dd className="gl-ask">
              <span className="sr-only">꼭 물을 질문: </span>
              <span dangerouslySetInnerHTML={{ __html: x.askH }} />
            </dd>
            {(x.link.topics?.length || x.link.chapters?.length) && (
              <dd className="gl-links">
                {x.link.topics?.map((slug) => {
                  const t = topicBySlug(slug);
                  return (
                    <Link key={slug} className="gl-topic" href={`/roadmap/${slug}/`}>
                      <span>{t.stage}단계</span>
                      {t.t}
                    </Link>
                  );
                })}
                {x.link.chapters?.map((n) => {
                  const c = byNo.get(n)!;
                  return (
                    <Link key={n} className="gl-topic" href={`/chapters/${c.dir}/`} title={c.label}>
                      <Logo k={chapterLogo(n, c.track)} size={18} />
                      {c.title}
                    </Link>
                  );
                })}
              </dd>
            )}
          </div>
        ))}
      </dl>

      <section className="sec">
        <SecHead title="로드맵 코드" />
        <ul className="rows gl-codes">
          {codes.map((c) => {
            const inner = (
              <>
                <span className="no">{c.isCode ? <span dangerouslySetInnerHTML={{ __html: c.cH.replace(/<\/?code>/g, "") }} /> : c.key}</span>
                <span className="tx">
                  <b>{c.mean}</b>
                  <span>{c.ask}</span>
                </span>
              </>
            );
            return (
              <li key={c.key}>
                {c.href ? (
                  <a className="row" href={c.href} {...(/^https?:/.test(c.href) ? { target: "_blank", rel: "noopener" } : {})}>
                    {inner}
                    <ChevronRight className="go" aria-hidden />
                  </a>
                ) : (
                  <div className="row">{inner}</div>
                )}
              </li>
            );
          })}
        </ul>
        {codeNote && <p className="gl-note">{codeNote}</p>}
      </section>

      <p className="note gl-src">
        원본: <a href={ghBlob(SRC)}>{SRC}</a> (로드맵 레포, MIT). 용어와 이어지는 주제, 강의는 이 사이트가 붙였어요.
      </p>
    </div>
  );
}
