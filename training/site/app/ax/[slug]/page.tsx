import { notFound } from "next/navigation";
import { Network, Wrench, FolderOpen } from "lucide-react";
import { Entry, PageLabel, Sequence } from "@/components/AxCourseLinks";
import AxQuiz from "@/components/AxQuiz";
import { advanced, axNumber, lessons, projects } from "@/lib/ax";
import { lessonText } from "@/lib/study";
import LessonGraphic from "@/components/visuals/LessonGraphic";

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
  const [intro, body] = await lessonText(lesson.slug);
  const project = projects.find(p => p.slug === lesson.project)!;
  const extra = advanced.find(h => h.slug === lesson.extra);
  const to = (n: number) => ({href: `/ax/${lessons[n].slug}/`, title: `${axNumber(n)} · ${lessons[n].title}`});
  return (
    <div className="ax-study">
      <PageLabel area="AX 엔지니어링" href="/ax/#lessons" label={`AX ${axNumber(i)}`} />
      <h1 className="page-title">{lesson.title}</h1>
      <article className="ax-reading">
        <div className="ax-intro" dangerouslySetInnerHTML={{ __html: intro }}/>
        <LessonGraphic slug={lesson.slug} />
        <div className="prose" dangerouslySetInnerHTML={{ __html: body }}/>
      </article>
      <AxQuiz key={lesson.slug} quiz={lesson.quiz}/>
      <h2 className="study-section">이어서 실습하기</h2>
      <div className="study-list">
        {["local","enterprise"].includes(lesson.slug) && <Entry icon={Network} title="우리 회사에 맞는 AI 설계하기" href="/ax/lab/"/>}
        <Entry icon={FolderOpen} title={project.title} href={`/ax/projects/${project.slug}/`} />
        {extra && <Entry icon={Wrench} title={extra.title} href={`/tips/harness/${extra.slug}/`} />}
      </div>
      <Sequence prev={i ? to(i-1) : {href: "/ax/", title: "강의 목록"}}
        next={i+1 < lessons.length ? to(i+1) : {href: "/ax/#projects", title: "프로젝트 선택"}} />
    </div>
  );
}
