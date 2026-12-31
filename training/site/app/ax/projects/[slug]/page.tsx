import type { Metadata } from "next";
import { readFile } from "node:fs/promises";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Crumb, Ic, Logo, PageHead } from "@/components/ui";
import Fold from "@/components/ax/Fold";
import HashFold from "@/components/ax/HashFold";
import { StudyHtml } from "@/components/ax/figures";
import LessonTools from "@/components/LessonTools";
import AxReportLab from "@/components/AxReportLab";
import AxSupportLab from "@/components/AxSupportLab";
import AxIntranetLab from "@/components/AxIntranetLab";
import AxAgentLab from "@/components/AxAgentLab";
import AxWorkflowLab from "@/components/AxWorkflowLab";
import { RetrySequence } from "@/components/StudyFigures";
import JsonLd from "@/components/JsonLd";
import { projects, lessons, parts } from "@/lib/ax";
import { getChapter } from "@/lib/content";
import { chapterLogo } from "@/lib/logos";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { projectText } from "@/lib/study";
import "@/components/lesson.css";
import "@/components/chapter-reading.css";
import "../../study.css";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => projects.map(({slug}) => ({slug}));
const find = (slug: string) => projects.find(p => p.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props): Promise<Metadata> {
  const {slug, title, summary} = find((await params).slug);
  return pageMeta({
    path: `/ax/projects/${slug}/`,
    title: `${title} · AX 실습 프로젝트`,
    description: joinDescription([summary, "실습 파일을 내려받아 따라 해 보는 무료 AX 실습 프로젝트예요."]),
    type: "article",
    section: "AX 실무 실습",
    keywords: [title, "AX 실습 프로젝트", "브라우저 AI 실습", "업무 자동화 예제"],
  });
}

async function orders() {
  return (await readFile("public/ax/report/orders.csv", "utf8")).trim().split(/\r?\n/).slice(1).map(row => {
    const [date, order, status, amount] = row.split(",");
    return {date, order, status, amount: Number(amount)};
  });
}
async function experiment(slug: string) {
  if (slug === "support") return <AxSupportLab />;
  if (slug === "intranet") return <AxIntranetLab />;
  if (slug === "tools") return <AxAgentLab />;
  if (slug === "approval") return <AxWorkflowLab />;
  return <AxReportLab rows={await orders()} />;
}

/** 옆 칸에 적는 짧은 강의 이름 */
const BASIC: Record<string, string> = { "09-python-uv": "파이썬 개발 환경", "39-sql-aggregate": "묶어서 세기" };
const FILE_ICON: Record<string, string> = { csv: "file-spreadsheet", json: "file-braces" };

export default async function Project({params}: Props) {
  const project = find((await params).slug);
  const i = projects.indexOf(project);
  const {slug, title, summary} = project;
  const { before, after } = await projectText(slug);
  const open = after.filter(s => !s.fold);
  const folds = [...before, ...after].filter(s => s.fold);
  const related = lessons.filter(l => l.project === slug);
  // 첫 과제 앞에는 그 파트의 마지막 강의를 둬요
  const first = lessons.filter(l => l.part === parts.find(p => p.projects.includes(slug))!.id).at(-1)!;
  const prev = i > 0 ? {href: `/ax/projects/${projects[i - 1].slug}/`, title: projects[i - 1].title} : {href: `/ax/${first.slug}/`, title: first.title};
  const next = i < projects.length - 1 ? {href: `/ax/projects/${projects[i + 1].slug}/`, title: projects[i + 1].title} : {href: "/cases/", title: "다른 업무에 적용하기"};
  const only = project.files.length === 1 ? project.files[0] : undefined;
  return (
    <div className="ax-study">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["AX 엔지니어링", "/ax/"],
            [title, `/ax/projects/${slug}/`],
          ]),
          learningResourceJsonLd({
            name: title,
            description: summary,
            path: `/ax/projects/${slug}/`,
            isPartOfName: "AX 엔지니어링 실무 실습",
            isPartOfPath: "/ax/#projects",
            keywords: [title, "AX 실습 프로젝트", "브라우저 실습"],
          }),
        ]}
      />
      <Crumb items={[["AX 엔지니어링", "/ax/"], ["실무 과제", "/ax/#projects"]]} />
      <div className="ax-project">
      <PageHead title={title} lede={summary} />
      <aside className="ax-files" id="files" aria-label="실습 파일과 먼저 볼 강의">
        <a className="btn pri" href={only ? `/ax/${slug}/${only}` : `/decks/ax/${slug}.zip`} download={only ?? `${slug}.zip`}>실습 파일 받기</a>
        <ul className="fl">
          {project.files.map(file => (
            <li key={file}>
              <a href={`/ax/${slug}/${file}`} download={file}>
                {file.endsWith(".py") ? <Logo k="python" size={20} /> : <Ic n={FILE_ICON[file.split(".").pop()!]} />}
                {file}
              </a>
            </li>
          ))}
        </ul>
        <div className="ls">
          <b>먼저 볼 강의</b>
          <ul>
            {project.basics.map(dir => {
              const c = getChapter(dir);
              return <li key={dir}><Link href={`/chapters/${dir}/`}><Logo k={chapterLogo(c.no, c.track, c.dir)} size={20} />{BASIC[dir] ?? c.title.replace(/ \([^()]*\)$/, "")}</Link></li>;
            })}
          </ul>
        </div>
      </aside>
      <div className="ax-body">
        <section className="ax-sec lesson" id="practice">
          <h2 className="sub" id={before[0].id} dangerouslySetInnerHTML={{ __html: before[0].title }} />
          <StudyHtml html={before[0].html} />
          {await experiment(slug)}
        </section>
        {open.map(s => (
          <section className="ax-sec lesson" key={s.id}>
            <h2 className={s.html.startsWith("<p>") ? "sub" : undefined} id={s.id} dangerouslySetInnerHTML={{ __html: s.title }} />
            <StudyHtml html={s.html} />
          </section>
        ))}
        <div className="ax-folds">
          {slug === "report" && <Fold title="조건을 하나씩 꺼 보기"><AxReportLab rows={await orders()} toggles /></Fold>}
          {folds.map(s => (
            <Fold key={s.id} id={s.id} html={s.title}>
              <div className="lesson">
                {slug === "approval" && s.title.startsWith("첫 번째 실습") && <RetrySequence />}
                <StudyHtml html={s.html} />
              </div>
            </Fold>
          ))}
          <Fold title="함께 볼 AX 강의">
            <ul>
              {slug === "intranet" && <li><Link href="/ax/lab/">우리 회사에 맞는 AI 고르기</Link></li>}
              {related.map(l => <li key={l.slug}><Link href={`/ax/${l.slug}/`}>{l.title}</Link></li>)}
            </ul>
          </Fold>
        </div>
        <nav className="pn" aria-label="이전, 다음">
          <Link href={prev.href}><span><small>이전</small><b>{prev.title}</b></span></Link>
          <Link className="r" href={next.href}><span><small>다음</small><b>{next.title}</b></span></Link>
        </nav>
      </div>
      </div>
      <LessonTools />
      <HashFold />
    </div>
  );
}
