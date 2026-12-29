// 강의 화면(/chapters/, /extras/)의 틀이에요. 위에 짙은 강의 띠, 왼쪽에 과목 목차, 가운데 글, 오른쪽에 이 글의 차례를 놓아요.
import Link from "next/link";
import { ArrowLeft, ArrowRight, ChevronDown, ChevronRight, List, Search } from "lucide-react";
import type { LogoKey } from "@/lib/logos";
import LessonToc from "./LessonToc";
import SideToggle from "./SideToggle";
import { Logo } from "./ui";
import "./reading-frame.css";

export type ReadingLink = { href: string; title: string };
export type ReadingCourse = {
  title: string;
  logo?: LogoKey;
  /** 묶음이 하나뿐이면 접지 않고 바로 늘어놓아요 */
  groups: { title: string; items: ReadingLink[] }[];
  project?: ReadingLink;
};

function LessonBar({ crumb, short, list, prev, next }: { crumb: ReadingLink[]; short: string; list: string; prev?: ReadingLink; next?: ReadingLink }) {
  return (
    <div className="rd-bar">
      <SideToggle controls="side-course" />
      <Link className="rd-home" href="/" aria-label="첫 화면">
        <span aria-hidden="true" />
      </Link>
      <nav className="rd-crumb" aria-label="현재 위치">
        {crumb.map((c) => (
          <span key={c.title}>
            <Link href={c.href}>{c.title}</Link>
            <ChevronRight aria-hidden="true" />
          </span>
        ))}
        <b aria-current="page">{short}</b>
      </nav>
      <div className="rd-go">
        <button className="rd-search" type="button" data-search aria-label="찾기" title="찾기 (/)">
          <Search aria-hidden="true" />
        </button>
        {prev && <Link href={prev.href} title={prev.title}><ArrowLeft aria-hidden="true" /><span>이전 강의</span></Link>}
        <Link href={list}><List aria-hidden="true" /><span>목록</span></Link>
        {next && <Link href={next.href} title={next.title}><ArrowRight aria-hidden="true" /><span>다음 강의</span></Link>}
      </div>
    </div>
  );
}

function Items({ items, here }: { items: ReadingLink[]; here: string }) {
  return (
    <ul>
      {items.map((x) => (
        <li key={x.href}>
          <Link href={x.href} aria-current={x.href === here ? "page" : undefined}>{x.title}</Link>
        </li>
      ))}
    </ul>
  );
}

/** 강의 제목. 로고는 제목 첫 줄에 맞추고, 난이도는 제목 옆에 색 글자로 적어요. */
export function LessonHead({ icon, title, level, lede }: { icon?: React.ReactNode; title: string; level?: string; lede?: React.ReactNode }) {
  return (
    <header className="rd-head">
      {icon}
      <div>
        <h1>{title}</h1>
        {level && <span className="lv" data-lv={level}>{level}</span>}
        {lede && <p className="lede">{lede}</p>}
      </div>
    </header>
  );
}

/** 글 끝의 이전 강의, 다음 강의 */
export function LessonPager({ prev, next }: { prev?: ReadingLink; next?: ReadingLink }) {
  if (!prev && !next) return null;
  return (
    <nav className="pn" aria-label="이전, 다음 강의">
      {prev ? <Link href={prev.href}><span><small>이전 강의</small><b>{prev.title}</b></span></Link> : <span className="empty" />}
      {next && <Link className="r" href={next.href}><span><small>다음 강의</small><b>{next.title}</b></span></Link>}
    </nav>
  );
}

export default function ReadingFrame({ here, short, crumb, list, prev, next, course, children }: {
  /** 지금 강의 주소 */
  here: string;
  /** 띠에 적는 짧은 이름, "1강 변수와 자료형" */
  short: string;
  crumb: ReadingLink[];
  /** 목록 버튼이 여는 주소 */
  list: string;
  prev?: ReadingLink;
  next?: ReadingLink;
  course: ReadingCourse;
  children: React.ReactNode;
}) {
  const count = course.groups.reduce((sum, g) => sum + g.items.length, 0);
  return (
    <div className="rd">
      <LessonBar crumb={crumb} short={short} list={list} prev={prev} next={next} />
      <nav className="rd-side" id="side-course" aria-label={`${course.title} 목차`}>
        <div className="rd-course">
          {course.logo && <Logo k={course.logo} size={28} />}
          <b>{course.title}</b>
          <small>{count}강</small>
        </div>
        {course.groups.length === 1 ? (
          <Items items={course.groups[0].items} here={here} />
        ) : (
          course.groups.map((g) => (
            <details key={g.title} open={g.items.some((x) => x.href === here)}>
              <summary>
                <span>{g.title}</span>
                <small>{g.items.length}</small>
                <ChevronDown aria-hidden="true" />
              </summary>
              <Items items={g.items} here={here} />
            </details>
          ))
        )}
        {course.project && (
          <Link className="rd-project" href={course.project.href}>과목 마무리 프로젝트<ChevronRight aria-hidden="true" /></Link>
        )}
      </nav>
      <div className="rd-main">{children}</div>
      <LessonToc key={here} />
    </div>
  );
}
