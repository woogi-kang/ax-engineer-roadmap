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
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "./start.css";

export const metadata: Metadata = pageMeta({
  path: "/start/",
  title: "AX 엔지니어 시작하기 · 경험별 학습 경로",
  description: "AX 엔지니어 지망생, 업무에 AI 자동화를 쓰고 싶은 실무자, 개발자, 취업 준비생이 어디서 시작하면 좋을지 안내해요.",
  keywords: ["AX 엔지니어 시작하기", "AI 자동화 입문", "비전공자 AI 로드맵", "개발자 AX 전환", "AX 취업 준비"],
});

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
      <JsonLd data={breadcrumbJsonLd([["시작하기", "/start/"]])} />
      <PageHead
        title="처음 오셨나요"
        lede="업무에 AI를 붙여 반복되는 일을 자동화하는 법을 배우는 곳이에요. 지금 경험에 맞는 시작점을 고르면 첫 실습과 이어서 볼 강의를 바로 안내해요."
      />
      <section className="sec st-for" aria-labelledby="where">
        <h2 id="where">어디서 시작할까요</h2>
        <p className="st-who">지금 내 상황과 가장 가까운 항목을 고르세요. 취업을 준비한다면 실습 결과물을 쌓고 <Link href="/library/jobs/">채용 현황</Link>에서 요구 기술을 함께 확인해요.</p>
        <ul className="rows st-pick" aria-label="시작점 선택">
          {START.map(({ key, href, label, hint }) => (
            <Row key={key} href={href} title={label} sub={hint} />
          ))}
        </ul>
        <p className="callout st-p1">
          어느 길이든 첫 실습은 같아요. <Link href="/roadmap/01-safe-assistant/">P1 · 안전한 보조 도구 →</Link>
        </p>
        <p className="callout st-p1">
          컴퓨터에 아무것도 깔려 있지 않아도 괜찮아요. 무엇을 언제 깔면 되는지부터 봐요. <Link href="/extras/dev-setup/">개발 환경 한 번에 준비하기 →</Link>
        </p>
      </section>

      <section className="sec" aria-labelledby="how-connect">
        <h2 id="how-connect">로드맵과 AX 엔지니어링 수업은 이렇게 이어져요</h2>
        <p className="st-who">기준 문서를 차례로 확인하려면 로드맵을, 도해와 브라우저 실습으로 먼저 익히려면 AX 엔지니어링 수업을 열어요.</p>
        <ul className="rows st-pick">
          <Row
            href="/roadmap/"
            title="로드맵 · 5단계 기준 프레임워크"
            sub="직무 이해, 기술 7영역, 업무 전환 8단계, 실습 프로젝트 5개, 업무 사례 15개와 통과 기준을 순서대로 정리해요."
          />
          <Row
            href="/ax/"
            title="AX 엔지니어링 · 도해·실습·코드 랩"
            sub="로드맵 핵심 주제를 10개 도해 강의, 3개 브라우저 프로젝트, 아키텍처 설계 실습, 한국형 AX 워크벤치, GitHub 코드 랩(labs/·skills/·capstone/)으로 익혀요."
          />
        </ul>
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
                  return <Row key={n} href={`/chapters/${ch.dir}/`} no={String(ch.seq)} title={ch.title} sub={ch.stageTitle} />;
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
        원본: 로드맵 레포 <a href={ghBlob("README.ko.md")}>README.ko.md &quot;나에게 맞는 시작점&quot;</a>, <a href={ghBlob(ENTRY)}>{ENTRY}</a>
      </p>
    </div>
  );
}
