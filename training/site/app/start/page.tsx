import type { Metadata } from "next";
import fs from "node:fs";
import path from "node:path";
import Link from "next/link";
import { load } from "@/lib/content";
import { roadmap, readRm, strip, sections, mapRoadmapLink, topicBySlug } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { START } from "@/lib/home";
import { More, PageHead } from "@/components/ui";
import StartPaths from "@/components/StartPaths";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "./start.css";

export const metadata: Metadata = pageMeta({
  path: "/start/",
  title: "AX 엔지니어 시작하기 · 경험별 학습 경로",
  description: "AX 엔지니어 지망생, 업무에 AI 자동화를 쓰고 싶은 실무자, 개발자, 취업 준비생이 어디서 시작하면 좋을지 안내해요.",
  keywords: ["AX 엔지니어 시작하기", "AI 자동화 입문", "비전공자 AI 로드맵", "개발자 AX 전환", "AX 취업 준비"],
});

const GOAL = { new: "매뉴얼을 찾아 답하는 도우미 만들기", dev: "요청을 분류하는 AI 서비스 만들기", biz: "정산 요청에서 빠진 증빙 찾기", run: "완성된 예제부터 실행하기" } as const;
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

/** 노선 위의 역 하나 */
function Stop({ href, title, sub }: { href: string; title: string; sub?: string }) {
  return (
    <Link className="stop" href={href}>
      <b>{title}</b>
      <span className="ds">{sub}</span>
    </Link>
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
      <PageHead title="어디서 시작할까요" lede="지금 상황과 가까운 것을 고르면 첫 강의부터 첫 결과물까지 순서를 보여 줘요." />

      <StartPaths options={paths.map(({ key, st }) => ({ key, label: st.label, hint: st.hint }))}>
        {paths.map(({ key, c, s, row, det, detHtml, cs }) => (
          <div key={key}>
            <h2>{GOAL[key]}</h2>
            <p className="st-who">첫 결과물은 {s.first}예요.</p>
            {key !== "run" && (
              <p>
                <Link className="btn pri" href={key === "new" ? "/extras/dev-setup/" : c.chapters[0] ? `/chapters/${byNo.get(c.chapters[0])!.dir}/` : `/roadmap/${c.topics[0]}/`}>첫 순서부터 시작하기</Link>
              </p>
            )}

            {key === "run" && (
              <div className="st-run">
                <p>저장소 맨 위 폴더에서 이 명령을 쳐요.</p>
                <pre className="st-cmd">
                  <code>{runCmd}</code>
                </pre>
              </div>
            )}

            <ol className="line">
              {cs && (
                <li className="is-proj">
                  <Stop href={`/library/cases/${cs.id}/`} title={cs.t} sub="실행할 업무 사례" />
                </li>
              )}
              {key === "new" && (
                <li>
                  <Stop href="/extras/dev-setup/" title="개발 환경 준비하기" sub="컴퓨터에 아무것도 없을 때" />
                </li>
              )}
              {c.chapters.map((n) => {
                const ch = byNo.get(n)!;
                return (
                  <li key={n}>
                    <Stop href={`/chapters/${ch.dir}/`} title={ch.title} sub={`${ch.stageTitle} ${ch.seq}강`} />
                  </li>
                );
              })}
              {c.topics.map((slug) => {
                const t = topicBySlug(slug);
                return (
                  <li key={slug} className={t.stage === 4 ? "is-proj" : "st-doc"}>
                    <Stop href={`/roadmap/${slug}/`} title={t.t} sub={t.stage === 4 ? "실습 과제" : `로드맵 ${t.stage}단계`} />
                  </li>
                );
              })}
            </ol>

            <More label="왜 이 순서인가요">
              {c.chaptersWhy && <p>{c.chaptersWhy}</p>}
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
          </div>
        ))}
      </StartPaths>

      <ul className="st-also">
        <li>수업을 듣고 있다면 <Link href="/lectures/">강의 목록</Link>에서 오늘 강의를 찾아요.</li>
        <li>모르는 말은 <Link href="/glossary/">용어 사전</Link>에서 찾아요.</li>
        <li>취업을 준비한다면 <Link href="/library/jobs/">채용 현황</Link>에서 요구하는 기술을 함께 봐요.</li>
      </ul>
    </div>
  );
}
