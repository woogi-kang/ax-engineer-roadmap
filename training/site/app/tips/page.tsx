import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { Cover, extraCoverSrc, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { advanced, axNumber, projects } from "@/lib/ax";
import { load } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./tips.css";

const DESC = "개발 기초의 번외 강의와, AI 에이전트를 팀에서 운영하는 에이전트 심화 강의를 한곳에 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/tips/",
  title: "실전 심화 · AI 에이전트 하네스와 팀 운영",
  description: DESC,
  keywords: ["AI 에이전트 운영", "AI 에이전트 하네스", "승인 훅", "스킬 설계", "AX 심화 강의"],
});

export default function TipsPage() {
  const { extras } = load();
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([["실전 심화", "/tips/"]]),
          collectionPageJsonLd({
            name: "실전 심화 · 번외 및 에이전트 운영 강의",
            description: DESC,
            path: "/tips/",
            items: [
              ...extras.map((e) => ({ name: e.title, path: `/extras/${e.dir}/` })),
              ...advanced.map((a) => ({ name: a.title, path: `/tips/harness/${a.slug}/` })),
            ],
          }),
        ]}
      />
      <PageHead
        title="실전 심화"
        lede="개발 기초를 보충하는 번외 강의와, 팀 단위 AI 에이전트 운영 심화 강의를 나눠서 모았어요."
      />
      <section id="extras">
        <SecHead title="기초 보충 · 번외 강의" />
        <p className="tips-lede">개발 기초 수업을 들으며 자주 막히는 터미널 환경과 에이전트 하네스 개념을 보충하는 슬라이드 강의예요.</p>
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
        <SecHead title="팀 운영 · 에이전트 심화" />
        <p className="tips-lede">팀에서 쓰는 AI 에이전트의 규칙·스킬, 승인 훅, 데이터·도구 권한, 오안내 측정과 복구 기준을 순서대로 설계해요.</p>
        <ul className="rows" aria-label="에이전트 심화 강의">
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
      <section className="sec" id="data">
        <SecHead title="실습에 쓰는 데이터" />
        <ul className="rows">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="row" href={`/ax/projects/${p.slug}/`}>
                <span className="tx">
                  <b>{p.title}</b>
                  <span>{p.summary}</span>
                </span>
                <span className="meta">{p.files.join(" · ")}</span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
