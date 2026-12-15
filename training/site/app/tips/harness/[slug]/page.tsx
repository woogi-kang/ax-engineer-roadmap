import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronRight } from "lucide-react";
import LessonTools from "@/components/LessonTools";
import { PageHead, SecHead } from "@/components/ui";
import { advanced, axNumber, lessons } from "@/lib/ax";
import { rehypeLesson } from "@/lib/lesson";
import { renderMarkdown } from "@/lib/markdown";
import "@/components/lesson.css";
import "../../tips.css";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => advanced.map(({slug}) => ({slug}));
const find = (slug: string) => advanced.find(h => h.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props) {
  const {title, summary} = find((await params).slug);
  return {title, description: summary};
}
export default async function Deep({params}: Props) {
  const lesson = find((await params).slug);
  const i = advanced.indexOf(lesson);
  const prev = i > 0 ? {href: `/tips/harness/${advanced[i - 1].slug}/`, title: `${axNumber(i - 1)} · ${advanced[i - 1].title}`} : null;
  const next = i + 1 < advanced.length
    ? {href: `/tips/harness/${advanced[i + 1].slug}/`, title: `${axNumber(i + 1)} · ${advanced[i + 1].title}`}
    : {href: "/ax/projects/support/", title: "문의 분류 실험"};
  const related = lessons.map((l, j) => ({...l, no: axNumber(j)})).filter(l => l.extra === lesson.slug);
  const md = await readFile(path.join(process.cwd(), "content", "harness", `${lesson.slug}.md`), "utf8");
  const html = await renderMarkdown(md, (h) => h, [rehypeLesson]);
  return (
    <>
      <PageHead
        crumb={[["실전 심화", "/tips/"], ["에이전트 심화", "/tips/#harness"]]}
        eyebrow={axNumber(i)}
        title={lesson.title}
        lede={lesson.summary}
      />
      <article className="prose lesson harness-text" dangerouslySetInnerHTML={{__html: html}}/>
      <LessonTools />
      <section className="sec">
        <SecHead title="관련 AX 수업" />
        <ul className="rows">
          {related.map(l => (
            <li key={l.slug}>
              <Link className="row" href={`/ax/${l.slug}/`}>
                <span className="no">{l.no}</span>
                <span className="tx"><b>{l.title}</b></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          ))}
          <li>
            <Link className="row" href="/extras/agent-harness/">
              <span className="no" aria-hidden />
              <span className="tx"><b>번외 강의: AI 에이전트 하네스 만들기</b><span>개념 배경</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
          {lesson.slug === "operations" && (
            <li>
              <Link className="row" href="/ax/projects/support/#files">
                <span className="no" aria-hidden />
                <span className="tx"><b>반품 문의와 평가 파일 받기</b><span>이 강의 실습 파일</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          )}
        </ul>
      </section>
      <nav className="pn" aria-label="이전, 다음 강의">
        {prev ? (
          <Link href={prev.href}><span><small>이전</small><b>{prev.title}</b></span></Link>
        ) : <span className="empty" />}
        <Link className="r" href={next.href}><span><small>다음</small><b>{next.title}</b></span></Link>
      </nav>
    </>
  );
}
