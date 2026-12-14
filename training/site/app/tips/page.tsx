import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { Cover, extraCoverSrc, PageHead, SecHead } from "@/components/ui";
import { advanced, axNumber } from "@/lib/ax";
import { load } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import "./tips.css";

export const metadata = { title: "실전 심화", description: "AI 에이전트를 팀에서 운영하는 법과 개발 기초의 번외 강의를 모았어요." };

export default function TipsPage() {
  const { extras } = load();
  return (
    <>
      <PageHead title="실전 심화" lede="개발 기초에 덧붙이는 번외 강의와, AI 에이전트를 팀에서 운영하는 에이전트 심화 강의를 골라요." />
      <section id="extras">
        <SecHead title="번외 강의" />
        <div className="tips-extras">
          {extras.map((e) => (
            <Link key={e.dir} className="card" href={`/extras/${e.dir}/`}>
              <Cover src={extraCoverSrc(e.dir)} />
              <div className="bd">
                <b>{e.title}</b>
                <span className="clamp2">{plainInline(e.summary)}</span>
                <small>관련 강의 {e.relatedChapters.map((c) => `${c.no}강`).join(", ")}</small>
              </div>
            </Link>
          ))}
        </div>
      </section>
      <section className="sec" id="harness">
        <SecHead title="에이전트 심화" />
        <ul className="rows">
          {advanced.map((lesson, i) => (
            <li key={lesson.slug}>
              <Link className="row" href={`/tips/harness/${lesson.slug}/`}>
                <span className="no">{axNumber(i)}</span>
                <span className="tx"><b>{lesson.title}</b><span>{lesson.summary}</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
