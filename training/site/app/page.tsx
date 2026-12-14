import Link from "next/link";
import { ArrowRight, BookOpen, Workflow, Wrench } from "lucide-react";
import { ProjectList } from "@/components/AxCourseLinks";
import { SecHead } from "@/components/ui";
import { news } from "@/lib/content";
import { stageCount } from "@/lib/home";
import { roadmap } from "@/lib/roadmap";
import { stageShort } from "@/lib/site";
import "./pathways.css";

const paths = [
  { href: "/lectures/", title: "개발 기초", icon: BookOpen, text: "파이썬과 SQL로 데이터를 다루고 React로 웹 앱을 만들어요." },
  { href: "/ax/", title: "AX 엔지니어링", icon: Workflow, text: "반복 업무를 분석하고 자동화한 뒤 얼마나 나아졌는지 검증해요." },
  { href: "/tips/harness/", title: "실전 심화", icon: Wrench, text: "에이전트의 스킬과 훅을 설정하고 팀의 승인 절차를 연결해요." },
];

export default function Home() {
  return (
    <div className="ax-study pathways-home">
      <div className="study-hero" id="start">
        <h1>AI/AX 엔지니어를 꿈꾸는<br />당신을 위한 <em>무료 로드맵</em></h1>
        <Link className="course-link" href="/roadmap/">
          내 경험에 맞는 시작점 찾기 <ArrowRight size={16} aria-hidden />
        </Link>
      </div>
      <nav className="study-paths learning-paths" aria-label="교육 과정">
        {paths.map(({ href, title, icon: Icon, text }) => (
          <Link href={href} key={href}>
            <Icon size={23} strokeWidth={1.7} aria-hidden />
            <strong>{title} <ArrowRight size={17} aria-hidden /></strong>
            <span>{text}</span>
          </Link>
        ))}
      </nav>
      <h2 className="study-section">직접 해결해 볼 업무</h2>
      <ProjectList />

      <h2 className="study-section">로드맵 5단계</h2>
      <ol className="pathways-steps">
        {roadmap().stages.map((stage) => (
          <li key={stage.no}>
            <Link href={`/roadmap/#stage-${stage.no}`}>
              <span>{stage.no}</span>
              <strong>{stageShort(stage.title)}</strong>
              <small>{stageCount(stage.no)}</small>
            </Link>
          </li>
        ))}
      </ol>

      <nav className="pathways-resources" aria-label="학습 자료">
        <Link href="/start/">처음 오셨나요?</Link>
        <Link href="/glossary/">용어 사전</Link>
        <Link href="/tips/">심화 강의와 꿀팁</Link>
        <Link href="/cases/">사례·자료</Link>
        <Link href="/library/jobs/">채용 현황</Link>
      </nav>
      <section className="sec" id="news">
        <SecHead title="소식" right={<Link href="/updates/">모두 보기 <ArrowRight aria-hidden /></Link>} />
        <ul className="news">
          {news().slice(0, 3).map((n) => (
            <li key={n.href}>
              <Link href={n.href}>
                <time dateTime={n.date}>{n.date}</time>
                <span>{n.title}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
