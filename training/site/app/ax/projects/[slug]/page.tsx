import { readFile } from "node:fs/promises";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Download, Network, BookOpen } from "lucide-react";
import AxReportLab from "@/components/AxReportLab";
import AxSupportLab from "@/components/AxSupportLab";
import AxIntranetLab from "@/components/AxIntranetLab";
import { Entry, PageLabel, Sequence } from "@/components/AxCourseLinks";
import { projects, lessons, axNumber } from "@/lib/ax";
import { getChapter } from "@/lib/content";
import { projectText } from "@/lib/study";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => projects.map(({slug}) => ({slug}));
const find = (slug: string) => projects.find(p => p.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props) {
  const {title, summary} = find((await params).slug);
  return {title, description: summary};
}

async function experiment(slug: string) {
  if (slug === "support") return <AxSupportLab />;
  if (slug === "intranet") return <AxIntranetLab />;
  const rows = (await readFile("public/ax/report/orders.csv", "utf8")).trim().split(/\r?\n/).slice(1).map(row => {
    const [date, order, status, amount] = row.split(",");
    return {date, order, status, amount: Number(amount)};
  });
  return <AxReportLab rows={rows}/>;
}

export default async function Project({params}: Props) {
  const project = find((await params).slug);
  const i = projects.indexOf(project);
  const {slug, title} = project;
  const [intro, solution] = await projectText(slug);
  const to = (n: number) => ({href: `/ax/projects/${projects[n].slug}/`, title: projects[n].title});
  return (
    <div className="ax-study">
      <PageLabel href="/ax/#projects" area="AX 엔지니어링" label={`프로젝트 ${axNumber(i)}`} />
      <h1 className="page-title">{title}</h1>
      <nav className="study-actions" aria-label="프로젝트 바로가기">
        <a className="course-link" href="#practice">화면에서 실습하기 ↓</a>
        <a className="course-link" href="#files">파일 받기 <Download size={15} /></a>
      </nav>
      <article>
        <div className="prose" dangerouslySetInnerHTML={{__html: intro}} />
        <div id="practice">{await experiment(slug)}</div>
        <div className="prose" dangerouslySetInnerHTML={{__html: solution}} />
      </article>
      <h2 className="study-section" id="files">실습 파일</h2>
      <p>직접 실행하려면 아래 파일을 모두 같은 폴더에 저장하세요.</p>
      <div className="study-files">
        {project.files.map(file => <a className="btn" key={file} href={`/ax/${slug}/${file}`} download={file}><Download size={15}/>{file}</a>)}
      </div>
      <h2 className="study-section">함께 볼 수업</h2>
      <div className="study-list">
        {slug === "intranet" && <Entry icon={Network} title="우리 회사에 맞는 AI 설계하기" href="/ax/lab/"/>}
        {lessons.map((l, j) => l.project === slug && <Entry key={l.slug} label={`AX ${axNumber(j)}`} title={l.title} href={`/ax/${l.slug}/`} />)}
      </div>
      <nav className="study-basics" aria-label="연결된 개발 기초">
        <span><BookOpen size={16} />개발 기초</span>
        {project.basics.map(dir => <Link href={`/chapters/${dir}/`} key={dir}>{getChapter(dir).title}</Link>)}
      </nav>
      <Sequence prev={i > 0 ? to(i-1) : {href: "/ax/",title: "프로젝트 목록"}}
        next={i < projects.length - 1 ? to(i+1) : {href: "/library/",title: "다른 업무에 적용하기"}} />
    </div>
  );
}
