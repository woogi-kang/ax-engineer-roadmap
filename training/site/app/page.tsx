import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import JsonLd from "@/components/JsonLd";
import RouteMap, { type Route } from "@/components/RouteMap";
import { SecHead } from "@/components/ui";
import { advanced, lessons, parts, projects } from "@/lib/ax";
import { load, news } from "@/lib/content";
import { libCounts } from "@/lib/home";
import { CORE_KEYWORDS, courseJsonLd, pageMeta } from "@/lib/seo";
import "./home.css";

export const metadata: Metadata = pageMeta({
  path: "/",
  description:
    "AI/AX 엔지니어 5단계 로드맵, 개발 기초 강의, AX 엔지니어링 실습, 업무 사례와 공개 자료를 로그인 없이 무료로 브라우저에서 바로 학습할 수 있어요.",
  keywords: CORE_KEYWORDS,
});

export default function Home() {
  const { chapters, areas } = load();
  const counts = libCounts();
  const caseTotal = counts.cases + counts.public + counts.failures;
  const all = news();
  const latest = [...all.filter((n) => n.kind === "update").slice(0, 3), ...all.filter((n) => n.kind === "chapter").slice(0, 1)].sort((a, b) => b.date.localeCompare(a.date));

  const routes: Route[] = [
    {
      href: "/lectures/",
      name: "개발 기초",
      note: `터미널부터 AI 엔지니어링까지 ${chapters.length}강이에요. 개발이 처음이면 여기서 시작해요.`,
      stops: areas.map((a) => ({ href: `/lectures/#area-${a.id}`, name: a.title, sub: a.stages.length > 3 ? `${a.stages[0].title}부터 ${a.stages.at(-1)!.title}까지 ${a.stages.length}과목` : a.stages.map((s) => s.title).join(", ") })),
    },
    {
      href: "/ax/",
      name: "AX 엔지니어링",
      note: `회사 업무에 AI를 붙이는 순서대로 ${lessons.length}강이에요. 파이썬을 안다면 여기부터 봐도 돼요.`,
      stops: parts.map((p) => ({ href: `/ax/#part-${p.id}`, name: p.title })),
    },
    {
      href: "/tips/",
      name: "실전 심화",
      note: "팀에서 에이전트를 같이 쓸 때 필요한 설정이에요.",
      stops: advanced.map((a) => ({ href: `/tips/harness/${a.slug}/`, name: a.title })),
    },
  ];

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
            { name: `AX 엔지니어링 ${lessons.length}강`, path: "/ax/" },
            { name: "실전 심화", path: "/tips/" },
            { name: "사례·자료", path: "/cases/" },
          ],
        })}
      />

      <header className="home-head">
        <h1>업무에 AI를 붙이는 엔지니어가 되는 길</h1>
        <p className="lede">AX는 회사 업무에 AI를 붙여 일하는 방식을 바꾸는 일이에요. 개발 기초부터 AX 실무까지 무료 강의로 배워요. 로그인 없이 브라우저에서 코드를 바로 실행해요.</p>
        <p className="home-go">
          <Link className="btn pri" href="/start/">시작점 찾기</Link>
          <Link className="home-try" href="/chapters/12-python-basics/">파이썬 첫 강의 보기</Link>
        </p>
      </header>

      <RouteMap routes={routes} className="home-paths" />

      <section className="sec">
        <SecHead title="직접 해 보는 실무 과제" />
        <ul className="rows">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="row home-task" href={`/ax/projects/${p.slug}/`}>
                <b>{p.title}</b>
                <span>{p.summary}</span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <div className="home-end">
        <section id="news">
          <SecHead title="소식" right={<Link href="/updates/">모두 보기 <ChevronRight aria-hidden="true" /></Link>} />
          <ul className="news">
            {latest.map((n) => (
              <li key={n.href}>
                <Link href={n.href}>
                  <time dateTime={n.date}>{n.date.slice(5).replace("-", ".")}</time>
                  <span>{n.title}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
        <section>
          <SecHead title="참고할 자료" />
          <ul className="home-refs">
            <li><Link href="/roadmap/"><b>5단계 로드맵</b><span>단계마다 할 수 있어야 하는 일</span></Link></li>
            <li><Link href="/cases/"><b>사례 {caseTotal}개</b><span>업무 설계, 공개 도입, 실패와 중단</span></Link></li>
            <li><Link href="/library/jobs/"><b>채용 현황</b><span>월별 AX·에이전트·FDE 공고</span></Link></li>
            <li><Link href="/glossary/"><b>용어 사전</b><span>모르는 말 찾아보기</span></Link></li>
          </ul>
        </section>
      </div>
    </div>
  );
}
