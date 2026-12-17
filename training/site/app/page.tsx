import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { projects } from "@/lib/ax";
import { load, news } from "@/lib/content";
import { libCounts } from "@/lib/home";
import { roadmap } from "@/lib/roadmap";
import { CORE_KEYWORDS, courseJsonLd, pageMeta } from "@/lib/seo";
import { stageShort } from "@/lib/site";
import "./pathways.css";

export const metadata: Metadata = pageMeta({
  path: "/",
  description: "AI/AX 엔지니어 5단계 로드맵, 개발 기초 강의, AX 엔지니어링 실습, 업무 사례와 공개 자료를 로그인 없이 무료로 브라우저에서 바로 학습할 수 있어요.",
  keywords: CORE_KEYWORDS,
});

const paths = [
  { href: "/lectures/", title: "개발 기초", text: "파이썬과 SQL로 데이터를 다루고 React로 웹 앱을 만들어요." },
  { href: "/ax/", title: "AX 엔지니어링", text: "반복 업무를 분석하고 자동화한 뒤 얼마나 나아졌는지 검증해요." },
  { href: "/tips/", title: "실전 심화", text: "에이전트의 스킬과 훅을 설정하고 팀의 승인 절차를 연결해요." },
];

export default function Home() {
  const { chapters } = load();
  const counts = libCounts();
  const caseTotal = counts.cases + counts.public + counts.failures;
  const allNews = news();
  const latestUpdates = allNews.filter((n) => n.kind === "update").slice(0, 2);
  const latestChapter = allNews.find((n) => n.kind === "chapter");
  const featuredNews = [
    ...(latestChapter ? [latestChapter] : []),
    ...latestUpdates,
  ].sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : a.kind === b.kind ? 0 : a.kind === "update" ? -1 : 1));

  return (
    <div className="home">
      <JsonLd
        data={courseJsonLd({
          name: "AI/AX 엔지니어 5단계 무료 로드맵",
          description: `개발 기초 ${chapters.length}강, AX 실습 프로젝트 ${projects.length}개, 업무·공개·실패 사례 ${caseTotal}건을 5단계 로드맵으로 엮은 무료 공개 커리큘럼이에요.`,
          path: "/",
          items: [
            { name: "5단계 학습 로드맵", path: "/roadmap/" },
            { name: "개발 기초 강의", path: "/lectures/" },
            { name: "AX 엔지니어링 10강", path: "/ax/" },
            { name: "실전 심화", path: "/tips/" },
            { name: "사례·자료", path: "/cases/" },
          ],
        })}
      />
      <header className="home-hero" id="start">
        <h1>AI/AX 엔지니어가 되기 위한 무료 로드맵</h1>
        <p className="lede">
          로그인 없이 무료로 브라우저에서 바로 실행해요. 개발 기초 {chapters.length}강, AX 실습 프로젝트 {projects.length}개,
          업무·공개·실패 사례 {caseTotal}건을 5단계 로드맵으로 엮었어요.
        </p>
        <Link className="home-start" href="/roadmap/">
          5단계 로드맵 전체 보기 <ChevronRight aria-hidden />
        </Link>
        <nav className="home-more" aria-label="함께 볼 곳">
          <Link href="/start/">경험별 시작점 안내</Link>
          <Link href="/glossary/">용어 사전</Link>
          <Link href="/cases/">사례·자료</Link>
          <Link href="/library/jobs/">채용 현황</Link>
        </nav>
      </header>

      <nav className="home-paths" aria-label="교육 과정">
        {paths.map(({ href, title, text }) => (
          <Link href={href} key={href}>
            <strong>
              {title} <ChevronRight aria-hidden />
            </strong>
            <span>{text}</span>
          </Link>
        ))}
      </nav>

      <section className="sec">
        <SecHead title="직접 해결해 볼 업무" />
        <ul className="rows" aria-label="AX 프로젝트">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="row" href={`/ax/projects/${p.slug}/`}>
                <span className="tx">
                  <b>{p.title}</b>
                  <span>{p.summary}</span>
                </span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          ))}
          <li>
            <Link className="row" href="/ax/workbench/">
              <span className="tx">
                <b>한국형 AX 문서·공공 API 워크벤치</b>
                <span>HWPX 최신본·열람 권한(ACL), PMS/ERP, 공공 API 교차 검토와 HITL 승인을 체험해요.</span>
              </span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        </ul>
      </section>

      <section className="sec">
        <SecHead title="로드맵 단계" />
        <ol className="home-steps">
          {roadmap().stages.map((stage) => (
            <li key={stage.no}>
              <Link href={`/roadmap/#stage-${stage.no}`}>
                <span className="no">{stage.no}</span>
                <b>{stageShort(stage.title)}</b>
              </Link>
            </li>
          ))}
        </ol>
      </section>

      <section className="sec" id="news">
        <SecHead
          title="소식"
          right={
            <Link href="/updates/">
              모두 보기 <ChevronRight aria-hidden />
            </Link>
          }
        />
        <ul className="rows">
          {featuredNews.map((n) => (
            <li key={n.href}>
              <Link className="row" href={n.href}>
                <time className="no" dateTime={n.date}>
                  {n.date}
                </time>
                <span className="tx">
                  <b>{n.title}</b>
                </span>
                <span className="meta">
                  <span className="badge">{n.tag}</span>
                </span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
