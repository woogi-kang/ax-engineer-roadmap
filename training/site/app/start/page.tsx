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

export const metadata: Metadata = { title: "시작하기", description: "AX 엔지니어 지망생, 업무에 AI 자동화를 쓰고 싶은 실무자, 개발자, 취업 준비생이 어디서 시작하면 좋을지 안내해요." };

/** 이 사이트를 쓰는 사람. 각 줄은 그 사람이 먼저 볼 곳으로 이어져요. */
const FOR = [
  { href: "/roadmap/", title: "AX 엔지니어를 준비하는 분", sub: "이 직무가 하는 일부터 실무 프로젝트까지 다섯 단계로 따라가요." },
  { href: "/start/#biz", title: "업무에 AI 자동화를 쓰고 싶은 실무자", sub: "기획, 마케팅, 운영, 고객 응대처럼 직군이 달라도 내 업무를 나누고 자동화할 범위부터 정해요." },
  { href: "/start/#dev", title: "AI 기능을 맡게 된 개발자", sub: "이미 쓰는 코드 위에 AI 결과 평가, 승인 절차, 에이전트 운영을 더해요." },
  { href: "/library/jobs/", title: "취업을 준비하는 분", sub: "실습 결과물을 포트폴리오로 쌓고, 회사들이 찾는 기술을 채용 현황에서 확인해요." },
];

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
      <PageHead
        title="처음 오셨나요"
        lede="업무에 AI를 붙여 반복되는 일을 자동화하는 법을 배우는 곳이에요. 직무 이해부터 실무 프로젝트까지 순서대로 정리했어요."
      />
      <section className="sec st-for" aria-labelledby="for">
        <h2 id="for">이런 분을 위해 만들었어요</h2>
        <ul className="rows">
          {FOR.map(({ href, title, sub }) => (
            <Row key={href} href={href} title={title} sub={sub} />
          ))}
        </ul>
      </section>

      <section className="sec" aria-labelledby="where">
        <h2 id="where">어디서 시작할까요</h2>
        <p className="st-who">지금 내 상황에 맞는 항목을 고르면 첫 실습과 이어서 볼 강의를 안내해요.</p>
        <ul className="rows st-pick" aria-label="시작점 선택">
          {START.map(({ key, href, label, hint }) => (
            <Row key={key} href={href} title={label} sub={hint} />
          ))}
        </ul>
        <p className="callout st-p1">
          어느 길이든 첫 실습은 같아요. <Link href="/roadmap/01-safe-assistant/">P1 · 안전한 보조 도구 →</Link>
        </p>
      </section>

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
