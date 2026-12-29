import type { Metadata } from "next";
import fs from "node:fs";
import path from "node:path";
import Link from "next/link";
import { load } from "@/lib/content";
import { roadmap, readRm, strip, sections, mapRoadmapLink, topicBySlug } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { START } from "@/lib/home";
import { chapterLogo, type LogoKey } from "@/lib/logos";
import { STAGE_IC } from "@/lib/site";
import { Ic, Logo, More, PageHead, type IconName } from "@/components/ui";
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

/** 순서의 한 자리: 동그란 칸에 도구 로고나 아이콘, 옆에 이름 */
function Stop({ href, title, sub, logo, icon }: { href: string; title: string; sub?: string; logo?: LogoKey; icon?: IconName }) {
  return (
    <Link className="st-stop" href={href}>
      <span className="st-dot">{logo ? <Logo k={logo} size={26} /> : <Ic n={icon ?? "layers"} />}</span>
      <span className="st-tx"><b>{title}</b><small>{sub}</small></span>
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
      <PageHead title="시작하기" lede="가장 가까운 것을 하나 골라 주세요." />

      <StartPaths options={paths.map(({ key, st }) => ({ key, label: st.label }))}>
        {paths.map(({ key, c, s, row, det, detHtml, cs }) => (
          <div key={key}>
            <h2>{GOAL[key]}</h2>
            {key === "run" && (
              <div className="st-run">
                <p>저장소 맨 위 폴더에서 이 명령을 쳐요.</p>
                <pre className="st-cmd">
                  <code>{runCmd}</code>
                </pre>
              </div>
            )}

            <ol className="st-line">
              {cs && <li><Stop href={`/library/cases/${cs.id}/`} title={cs.t} sub="실행할 업무 사례" icon="play" /></li>}
              {key === "new" && <li><Stop href="/extras/dev-setup/" title="개발 환경 준비하기" sub="컴퓨터에 아무것도 없을 때" logo="terminal" /></li>}
              {c.chapters.map((n) => {
                const ch = byNo.get(n)!;
                return <li key={n}><Stop href={`/chapters/${ch.dir}/`} title={ch.title} sub={ch.label} logo={chapterLogo(ch.no, ch.track, ch.dir)} /></li>;
              })}
              {c.topics.map((slug) => {
                const topic = topicBySlug(slug);
                return <li key={slug}><Stop href={`/roadmap/${slug}/`} title={topic.t.replace(/^P\d · /, "")} sub={topic.stage === 4 ? "실습 과제" : `로드맵 ${topic.stage}단계`} icon={topic.stage === 4 ? "list-checks" : STAGE_IC[topic.stage]} /></li>;
              })}
              <li className="is-end">
                <span className="st-stop">
                  <span className="st-dot"><Ic n="flag" /></span>
                  <span className="st-tx"><b>첫 결과물</b><small>{s.first}</small></span>
                </span>
              </li>
            </ol>

            {key !== "run" && (
              <Link className="btn pri st-go" href={key === "new" ? "/extras/dev-setup/" : c.chapters[0] ? `/chapters/${byNo.get(c.chapters[0])!.dir}/` : `/roadmap/${c.topics[0]}/`}>첫 강의 열기</Link>
            )}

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

    </div>
  );
}
