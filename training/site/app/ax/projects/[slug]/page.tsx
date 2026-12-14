import { readFile } from "node:fs/promises";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronRight, Download } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import AxReportLab from "@/components/AxReportLab";
import AxSupportLab from "@/components/AxSupportLab";
import AxIntranetLab from "@/components/AxIntranetLab";
import { projects, lessons, axNumber } from "@/lib/ax";
import { getChapter } from "@/lib/content";
import { projectText } from "@/lib/study";
import "../../study.css";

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
  const {slug, title, summary} = project;
  const [intro, solution] = await projectText(slug);
  const to = (n: number) => ({href: `/ax/projects/${projects[n].slug}/`, title: projects[n].title});
  const prev = i > 0 ? {label: "이전 프로젝트", ...to(i - 1)} : {label: "이전", href: "/ax/#projects", title: "프로젝트 목록"};
  const next = i < projects.length - 1 ? {label: "다음 프로젝트", ...to(i + 1)} : {label: "다음", href: "/cases/", title: "다른 업무에 적용하기"};
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/#projects"], [`프로젝트 ${axNumber(i)}`]]} title={title} lede={summary}
        acts={<a className="btn pri" href="#files"><Download aria-hidden />실습 파일 받기</a>} />
      <article className="ax-project">
        <div className="prose" dangerouslySetInnerHTML={{__html: intro}} />
        <div id="practice">{await experiment(slug)}</div>
        <div className="prose" dangerouslySetInnerHTML={{__html: solution}} />
      </article>
      <section className="sec" id="files">
        <SecHead title="실습 파일" />
        <p className="ax-note">직접 실행하려면 아래 파일을 모두 같은 폴더에 저장하세요.</p>
        <div className="ax-files">
          {project.files.map(file => <a className="btn" key={file} href={`/ax/${slug}/${file}`} download={file}><Download aria-hidden />{file}</a>)}
        </div>
      </section>
      <section className="sec">
        <SecHead title="함께 볼 수업" />
        <nav className="rows" aria-label="함께 볼 수업">
          {slug === "intranet" && (
            <Link className="row" href="/ax/lab/">
              <span className="tx"><strong>우리 회사에 맞는 AI 설계하기</strong><span>설계 실습</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          )}
          {lessons.map((l, j) => l.project === slug && (
            <Link className="row" key={l.slug} href={`/ax/${l.slug}/`}>
              <span className="tx"><strong>{l.title}</strong><span>AX 엔지니어링 {axNumber(j)}강</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          ))}
          {project.basics.map(dir => {
            const c = getChapter(dir);
            return (
              <Link className="row" key={dir} href={`/chapters/${dir}/`}>
                <span className="tx"><strong>{c.title}</strong><span>개발 기초 {c.no}강</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            );
          })}
        </nav>
      </section>
      <nav className="pn ax-pager" aria-label="이전, 다음 프로젝트">
        <Link href={prev.href}><span><small>{prev.label}</small><b>{prev.title}</b></span></Link>
        <Link className="r" href={next.href}><span><small>{next.label}</small><b>{next.title}</b></span></Link>
      </nav>
    </div>
  );
}
