import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronRight } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import AxQuiz from "@/components/AxQuiz";
import AxSlideDeck from "@/components/AxSlideDeck";
import ChapterTabs, { type ChapterTab } from "@/components/ChapterTabs";
import MermaidRenderer from "@/components/MermaidRenderer";
import { advanced, axNumber, lessons, projects } from "@/lib/ax";
import { axSlides } from "@/lib/ax-slides";
import { lessonText } from "@/lib/study";
import LessonGraphic from "@/components/visuals/LessonGraphic";
import "@/components/lesson.css";
import "../study.css";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => lessons.map(({slug}) => ({slug}));
const find = (slug: string) => lessons.find(l => l.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props) {
  const {title, summary} = find((await params).slug);
  return {title, description: summary};
}

export default async function Lesson({params}: Props) {
  const lesson = find((await params).slug);
  const i = lessons.indexOf(lesson);
  const no = axNumber(i);
  const [intro, theoryHtml, practiceHtml] = await lessonText(lesson.slug);
  const slides = axSlides[lesson.slug] ?? [];
  const project = projects.find(p => p.slug === lesson.project)!;
  const extra = advanced.find(h => h.slug === lesson.extra);
  const to = (n: number) => ({href: `/ax/${lessons[n].slug}/`, title: `${axNumber(n)} · ${lessons[n].title}`});
  const prev = i ? {label: "이전 강의", ...to(i - 1)} : {label: "이전", href: "/ax/", title: "강의 목록"};
  const next = i + 1 < lessons.length ? {label: "다음 강의", ...to(i + 1)} : {label: "다음", href: "/ax/#projects", title: "실무 실습 보기"};
  const practiceLinks = [
    ...(["local", "enterprise"].includes(lesson.slug) ? [{href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기", meta: "설계 시뮬레이터"}] : []),
    {href: `/ax/projects/${project.slug}/`, title: project.title, meta: "브라우저 실무 실습"},
    ...(extra ? [{href: `/tips/harness/${extra.slug}/`, title: extra.title, meta: "실전 심화"}] : []),
  ];

  const tabs: ChapterTab[] = [
    { id: "theory", label: "이론 정리", hash: "theory", matchHashes: ["theory", "lesson"] },
    { id: "practice", label: "실무 · 실습", hash: "practice", matchHashes: ["practice", "practice-next"] },
    { id: "quiz", label: "확인 문제", hash: "check", count: 1, matchHashes: ["check", "quiz"] },
  ];

  return (
    <div className="ax-study">
      <PageHead
        crumb={[["AX 엔지니어링", "/ax/#lessons"], [`${no}강`]]}
        title={lesson.title}
        lede={lesson.adds}
      />

      {slides.length > 0 && (
        <AxSlideDeck slug={lesson.slug} no={no} title={lesson.title} slides={slides} />
      )}

      <ChapterTabs tabs={tabs} />

      <div id="panel-theory" role="tabpanel" aria-labelledby="tab-theory">
        <article className="ax-reading" id="theory">
          <div className="ax-intro" dangerouslySetInnerHTML={{ __html: intro }}/>
          <LessonGraphic slug={lesson.slug} />
          <div className="prose" dangerouslySetInnerHTML={{ __html: theoryHtml }}/>
        </article>
      </div>

      <div id="panel-practice" role="tabpanel" aria-labelledby="tab-practice">
        <section className="sec ax-practice-panel" id="practice-next">
          <SecHead title="바로 해 보는 실무 실습" />
          <nav className="rows" aria-label="이어서 실습하기">
            {practiceLinks.map(p => (
              <Link className="row" key={p.href} href={p.href}>
                <span className="tx"><strong>{p.title}</strong><span>{p.meta}</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            ))}
          </nav>
          {practiceHtml && (
            <div className="prose ax-practice-prose" dangerouslySetInnerHTML={{ __html: practiceHtml }} />
          )}
        </section>
      </div>

      <div id="panel-quiz" role="tabpanel" aria-labelledby="tab-quiz">
        <AxQuiz key={lesson.slug} quiz={lesson.quiz}/>
      </div>

      <MermaidRenderer dep={lesson.slug} />

      <nav className="pn ax-pager" aria-label="이전, 다음 강의">
        <Link href={prev.href}><span><small>{prev.label}</small><b>{prev.title}</b></span></Link>
        <Link className="r" href={next.href}><span><small>{next.label}</small><b>{next.title}</b></span></Link>
      </nav>
    </div>
  );
}
