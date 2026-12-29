import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { CourseRow, CourseStrip, type RowChapter } from "@/components/CourseParts";
import JsonLd from "@/components/JsonLd";
import { Checks, Fold } from "@/components/Parts";
import { Logo, SecHead } from "@/components/ui";
import startPaths from "@/content/start-paths.json";
import display from "@/content/course-display.json";
import { load, type Chapter } from "@/lib/content";
import { courseIntro, slugOf, stageOf } from "@/lib/course";
import { chapterLogo } from "@/lib/logos";
import { breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "../lectures.css";

type Params = { params: Promise<{ course: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return load().stages.map((s) => ({ course: slugOf(s) }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const s = stageOf((await params).course);
  const { title, desc } = courseIntro(s);
  return pageMeta({ path: s.href, title, description: desc, keywords: [`${s.short} 강의`, `${s.short} 무료 강의`, s.title, s.areaTitle] });
}

/** 브라우저 쪽 조각에는 줄을 그리는 데 쓰는 값만 넘겨요. */
const row = ({ dir, title, trackKey, level, keyword }: Chapter): RowChapter => ({ dir, title, trackKey, level, keyword });

export default async function CoursePage({ params }: Params) {
  const { areas, stages, chapters } = load();
  const s = stageOf((await params).course);
  const area = areas.find((a) => a.id === s.areaId)!;
  const { intro, can, before, beforeText, faq, desc } = courseIntro(s);
  // 과목이 많은 분야(tab이 있는 분야)는 띠에서 칸 하나로 묶어요
  const tabs = areas.flatMap((a) => a.tab
    ? [{ ...a.tab, href: a.stages[0].href, on: a === area }]
    : a.stages.map((x) => ({ short: x.short, logo: x.logo, href: x.href, on: x === s })));
  // 옆 칸: 이 과목이 처음 순서에 있으면 그 순서를, 같은 분야에 과목이 더 있으면 그 과목들을 보여요
  const path = startPaths.paths.new.chapters.map((no) => chapters.find((c) => c.no === no)!);
  const here = path.find((c) => c.stageNo === s.no);
  const [prev, next] = [stages[s.no - 2], stages[s.no]];
  return (
    <div className="course-page" data-view="course">
      <JsonLd
        data={[
          breadcrumbJsonLd([["개발 기초", "/lectures/"], [s.title, s.href]]),
          courseJsonLd({
            name: `${s.title} 무료 강의`,
            description: desc,
            path: s.href,
            items: s.groups.flatMap((g) => g.chapters).map((c) => ({ name: `${c.seq}강 ${c.title}`, path: `/chapters/${c.dir}/` })),
          }),
        ]}
      />
      <CourseStrip tabs={tabs} />
      <div className="course-two">
        <div className="stage-main">
          <header className="stage-h">
            <Logo k={s.logo} size={56} />
            <div>
              <h1 className="stage-t">{s.title}</h1>
              <p>{s.count}강, {s.line}</p>
            </div>
          </header>
          <p className="course-intro">{intro}</p>

          {s.groups.map((g) => (
            <section className="ch-group" id={`group-${g.from}`} key={g.from}>
              <h2>{s.groups.length > 1 ? g.title : "강의"}</h2>
              <ul>{g.chapters.map((c) => <li key={c.dir}><CourseRow c={row(c)} /></li>)}</ul>
            </section>
          ))}

          <section className="sec">
            <SecHead title="마치면 이런 일을 해요" />
            <Checks items={can} />
          </section>

          {s.project && (
            <section className="sec">
              <SecHead title="혼자 만들어 보는 미니 프로젝트" />
              <ul className="rows">
                <li>
                  <Link className="row" href={`/lectures/projects/${s.project.dir}/`}>
                    <span className="tx"><b>{s.project.title}</b><span>{(display.projectGoals as Record<string, string>)[s.project.dir] ?? s.project.goal}</span></span>
                    <span className="lv" data-lv={s.project.level}>{s.project.level}</span>
                    <ChevronRight className="go" aria-hidden />
                  </Link>
                </li>
              </ul>
            </section>
          )}

          <section className="sec">
            <SecHead title="먼저 알면 좋아요" />
            <p className="sec-sub">{beforeText}</p>
            {before.length > 0 && (
              <ul className="rows">
                {before.map((b) => (
                  <li key={b.no}>
                    <Link className="row" href={b.href}>
                      <span className="ib"><Logo k={b.logo} size={28} /></span>
                      <span className="tx"><b>{b.title}</b><span>{b.line}</span></span>
                      <ChevronRight className="go" aria-hidden />
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="sec">
            <SecHead title="자주 묻는 질문" />
            <div className="folds course-faq">
              {faq.map(({ q, a, from }) => (
                <Fold key={q} title={q}>
                  <p>{a}</p>
                  <Link href={`/chapters/${from.dir}/`}>{from.label}에서 자세히 보기</Link>
                </Fold>
              ))}
            </div>
          </section>

          <nav className="pn" aria-label="이전, 다음 과목">
            {prev ? <Link href={prev.href}><span><small>이전 과목</small><b>{prev.title}</b></span></Link> : <span className="empty" />}
            {next && <Link className="r" href={next.href}><span><small>다음 과목</small><b>{next.title}</b></span></Link>}
          </nav>
        </div>

        <aside className="stage-side">
          {here && (
            <nav className="side-card" aria-label="처음이라면 이 순서로">
              <b>처음이라면 이 순서로</b>
              <ol className="side-path">
                {path.map((c) => (
                  <li key={c.dir}><Link href={`/chapters/${c.dir}/`} className={c === here ? "on" : undefined}><Logo k={chapterLogo(c.no, c.track, c.dir)} size={30} />{c.title.replace(/ \([^()]*\)$/, "")}</Link></li>
                ))}
              </ol>
            </nav>
          )}
          {area.stages.length > 1 && (
            <nav className="side-card" aria-label={`${area.title} 과목`}>
              <b>{area.title}</b>
              <ul>
                {area.stages.map((x) => (
                  <li key={x.no}><Link href={x.href} aria-current={x === s ? "true" : undefined}><Logo k={x.logo} size={24} />{x.title}</Link></li>
                ))}
              </ul>
            </nav>
          )}
        </aside>
      </div>
    </div>
  );
}
