import type { Metadata } from "next";
import fs from "node:fs";
import path from "node:path";
import { Fragment } from "react";
import Link from "next/link";
import { load } from "@/lib/content";
import { roadmap, readRm, topicBySlug } from "@/lib/roadmap";
import { START } from "@/lib/home";
import { chapterLogo, type LogoKey } from "@/lib/logos";
import { Ic, Logo, PageHead, type IconName } from "@/components/ui";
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

type PathCfg = { case?: string; topics: string[]; chapters: string[]; result: string };
const COUNT = ["", "한", "두", "세", "네", "다섯"];

/** 순서의 한 자리: 동그란 칸에 도구 로고나 아이콘, 옆에 이름과 한 줄 설명 */
function Stop({ href, title, sub, logo, icon }: { href?: string; title: string; sub: React.ReactNode; logo?: LogoKey; icon?: IconName }) {
  const inner = (
    <>
      <span className="st-dot">{logo ? <Logo k={logo} size={26} /> : <Ic n={icon ?? "layers"} />}</span>
      <span className="st-tx"><b>{title}</b><small>{sub}</small></span>
    </>
  );
  return href ? <Link className="st-stop" href={href}>{inner}</Link> : <div className="st-stop">{inner}</div>;
}

export default function StartPage() {
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const { lessons, paths } = JSON.parse(fs.readFileSync(path.join(process.cwd(), "content", "start-paths.json"), "utf8")) as { lessons: Record<string, [string, string]>; paths: Record<string, PathCfg> };
  const runCmd = /## 실행[\s\S]*?```bash\n([^\n]+)\n```/.exec(readRm("case-studies/beauty-d2c-voc/RUNBOOK.md"))?.[1] ?? "";
  const keys = ["new", "dev", "biz", "run"] as const;
  return (
    <div className="start-guide">
      <JsonLd data={breadcrumbJsonLd([["시작하기", "/start/"]])} />
      <PageHead title="시작하기" lede="가장 가까운 것을 하나 골라 주세요." />

      <StartPaths options={keys.map((key) => ({ key, label: START.find((x) => x.key === key)!.label }))}>
        {keys.map((key) => {
          const p = paths[key];
          const cs = p.case ? roadmap().cases.find((x) => x.id === p.case) : undefined;
          const stops = p.chapters.map((no) => ({ ch: byNo.get(no)!, text: lessons[no] }));
          return (
            <div key={key}>
              <h2>{key === "run" ? "실행부터 첫 결과물까지" : "첫 강의부터 첫 결과물까지"}</h2>
              {key === "run" && (
                <div className="st-run">
                  <p>저장소 맨 위 폴더에서 이 명령을 쳐요.</p>
                  <pre className="st-cmd"><code>{runCmd}</code></pre>
                </div>
              )}
              <ol className="st-line">
                {cs && <li><Stop href={`/library/cases/${cs.id}/`} title={cs.t} sub="실행할 업무 사례" icon="play" /></li>}
                {stops.map(({ ch, text }) => (
                  <li key={ch.no}><Stop href={`/chapters/${ch.dir}/`} title={text[0]} sub={text[1]} logo={chapterLogo(ch.no, ch.track, ch.dir)} /></li>
                ))}
                <li>
                  <Stop
                    title={`로드맵 주제 ${COUNT[p.topics.length]} 개`}
                    sub={p.topics.map((slug, i) => (
                      <Fragment key={slug}>
                        {i > 0 && ", "}
                        <Link href={`/roadmap/${slug}/`}>{topicBySlug(slug).t.replace(/^P\d · /, "")}</Link>
                      </Fragment>
                    ))}
                  />
                </li>
                <li className="is-end"><Stop title="첫 결과물" sub={p.result} icon="flag" /></li>
              </ol>
              <Link className="btn pri big st-go" href={`/chapters/${stops[0].ch.dir}/`}>첫 강의 열기</Link>
            </div>
          );
        })}
      </StartPaths>
    </div>
  );
}
