import type { Metadata } from "next";
import fs from "node:fs";
import path from "node:path";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load } from "@/lib/content";
import { roadmap, readRm, strip, sections, mapRoadmapLink, ghBlob, topicBySlug } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { START } from "@/lib/home";
import { More, PageHead, SecHead } from "@/components/ui";
import "./start.css";

export const metadata: Metadata = { title: "시작하기", description: "지금 나와 가까운 길을 골라 처음 할 일과 이어서 볼 주제, 강의를 봐요." };

type PathCfg = { start: number; route?: number; case?: string; topics: string[]; chapters: string[]; chaptersWhy?: string };
const ENTRY = "learning-paths/entry-routes.md";

function entryRoutes() {
  const md = readRm(ENTRY);
  const block = md.split("## 내 경험과 가까운 경로")[1]?.split("\n## ")[0] ?? "";
  const rows = block
    .split("\n")
    .filter((l) => /^\|/.test(l) && !/^\|[\s|:-]+\|$/.test(l))
    .slice(1)
    .map((l) => l.slice(1, -1).split(" | ").map((c) => strip(c.replace(/^\|\s*/, ""))));
  const detail = sections(md).filter((s) => /^\d\. /.test(s.title));
  return { rows, detail };
}

/** 줄 목록의 한 줄 */
function Row({ href, title, sub, no }: { href: string; title: string; sub?: string; no?: string }) {
  return (
    <li>
      <Link className="row" href={href}>
        {no && <span className="no">{no}</span>}
        <span className="tx">
          <b>{title}</b>
          {sub && <span>{sub}</span>}
        </span>
        <ChevronRight className="go" aria-hidden />
      </Link>
    </li>
  );
}

export default async function StartPage() {
  const r = roadmap();
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const cfg = JSON.parse(fs.readFileSync(path.join(process.cwd(), "content", "start-paths.json"), "utf8")).paths as Record<string, PathCfg>;
  const { rows, detail } = entryRoutes();
  const runbook = readRm("case-studies/beauty-d2c-voc/RUNBOOK.md");
  const runCmd = /## 실행[\s\S]*?```bash\n([^\n]+)\n```/.exec(runbook)?.[1] ?? "";
  const keys = ["new", "dev", "biz", "run"] as const;
  const paths = await Promise.all(
    keys.map(async (key) => {
      const c = cfg[key];
      const st = START.find((x) => x.key === key)!;
      const s = r.start[c.start];
      const row = c.route !== undefined ? rows[c.route] : undefined;
      const det = c.route !== undefined ? detail[c.route] : undefined;
      const detHtml = det ? await renderRoadmapMd(ENTRY, det.body) : "";
      const cs = c.case ? r.cases.find((x) => x.id === c.case) : undefined;
      return { key, c, st, s, row, det, detHtml, cs };
    }),
  );
  return (
    <div className="start-guide">
      <PageHead title="어디서 시작할까요?" lede="지금 내 상황에 맞는 항목을 골라 보세요. 첫 실습과 이어서 볼 강의를 안내해요." />
      <ul className="rows" aria-label="시작점 선택">
        {START.map(({ key, href, label, hint }) => (
          <Row key={key} href={href} title={label} sub={hint} />
        ))}
      </ul>
      <p className="callout st-p1">
        어느 길이든 첫 실습은 같아요. <Link href="/roadmap/01-safe-assistant/">P1 · 안전한 보조 도구 →</Link>
      </p>

      {paths.map(({ key, c, st, s, row, det, detHtml, cs }) => (
        <section key={key} id={key} className="sec st-path">
          <h2>{st.label}</h2>
          <p className="st-who">{s.who}</p>

          <ol className="st-steps">
            {row && (
              <li>
                <small>먼저 채울 것</small>
                <span>{row[1]}</span>
              </li>
            )}
            {row && (
              <li>
                <small>시작할 실습</small>
                <span>{row[2]}</span>
              </li>
            )}
            {key === "run" && (
              <li>
                <small>로드맵 레포 맨 위 폴더에서 실행</small>
                <pre className="st-cmd">
                  <code>{runCmd}</code>
                </pre>
              </li>
            )}
            <li>
              <small>첫 결과물</small>
              <span>{s.first}</span>
            </li>
          </ol>

          {cs && (
            <div className="st-sub">
              <SecHead as="h3" title="실행할 업무 사례" />
              <ul className="rows">
                <Row href={`/library/cases/${cs.id}/`} title={cs.t} sub={cs.runnable ? `${cs.area} · 실행 예제` : cs.area} />
              </ul>
            </div>
          )}

          {c.chapters.length > 0 && (
            <div className="st-sub">
              <SecHead as="h3" title="먼저 익힐 기초 강의" />
              {c.chaptersWhy && <p className="st-why">{c.chaptersWhy}</p>}
              <ul className="rows">
                {c.chapters.map((n) => {
                  const ch = byNo.get(n)!;
                  return <Row key={n} href={`/chapters/${ch.dir}/`} no={ch.no} title={ch.title} sub={ch.stageTitle} />;
                })}
              </ul>
            </div>
          )}

          {c.topics.length > 0 && (
            <div className="st-sub">
              <SecHead as="h3" title="이어서 볼 로드맵 주제" />
              <ul className="rows">
                {c.topics.map((slug) => {
                  const t = topicBySlug(slug);
                  return <Row key={slug} href={`/roadmap/${slug}/`} title={t.t} sub={`${t.stage}단계`} />;
                })}
              </ul>
            </div>
          )}

          <More label="자세히 보기">
            {det && <div className="prose st-det" dangerouslySetInnerHTML={{ __html: detHtml }} />}
            <p className="st-links">
              {s.goLinks.map((l) => {
                const h = mapRoadmapLink("README.md", l.href);
                const ext = /^https?:/.test(h);
                return (
                  <a key={l.href} href={h} {...(ext ? { target: "_blank", rel: "noopener" } : {})}>
                    {l.t}
                  </a>
                );
              })}
            </p>
          </More>
        </section>
      ))}

      <p className="note st-src">
        원본: 로드맵 레포 <a href={ghBlob("README.md")}>README &quot;나에게 맞는 시작점&quot;</a>, <a href={ghBlob(ENTRY)}>{ENTRY}</a>
      </p>
    </div>
  );
}
