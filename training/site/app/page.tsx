import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { SecHead } from "@/components/ui";
import { projects } from "@/lib/ax";
import { news } from "@/lib/content";
import { roadmap } from "@/lib/roadmap";
import { stageShort } from "@/lib/site";
import "./pathways.css";

const paths = [
  { href: "/lectures/", title: "개발 기초", text: "파이썬과 SQL로 데이터를 다루고 React로 웹 앱을 만들어요." },
  { href: "/ax/", title: "AX 엔지니어링", text: "회사에 합류해 첫 과제를 고르고 업무가 얼마나 나아졌는지 검증해요." },
  { href: "/tips/", title: "실전 심화", text: "에이전트의 스킬과 훅을 설정하고 팀의 승인 절차를 연결해요." },
];

export default function Home() {
  return (
    <div className="home">
      <header className="home-hero" id="start">
        <h1>AI/AX 엔지니어가 되기 위한 무료 로드맵</h1>
        <Link className="home-start" href="/roadmap/">
          내 경험에 맞는 시작점 찾기 <ChevronRight aria-hidden />
        </Link>
        <nav className="home-more" aria-label="함께 볼 곳">
          <Link href="/start/">처음이라면</Link>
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
          {news()
            .slice(0, 3)
            .map((n) => (
              <li key={n.href}>
                <Link className="row" href={n.href}>
                  <time className="no" dateTime={n.date}>
                    {n.date}
                  </time>
                  <span className="tx">
                    <b>{n.title}</b>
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
