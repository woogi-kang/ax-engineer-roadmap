// 강의 화면(/chapters/, /extras/)의 틀이에요. 위에 짙은 강의 띠, 왼쪽에 과목 목차, 가운데 글, 오른쪽에 이 글의 차례를 놓아요.
import { Fragment } from "react";
import Link from "next/link";
import { ChevronDown, ChevronRight, Search } from "lucide-react";
import type { LogoKey } from "@/lib/logos";
import LessonToc from "./LessonToc";
import ThemeToggle from "./ThemeToggle";
import { Logo } from "./ui";
import "./reading-frame.css";

export type ReadingLink = { href: string; title: string };
export type ReadingCourse = {
  title: string;
  logo?: LogoKey;
  /** 로고가 없는 과정(AX 엔지니어링)의 선 그림. 이걸 쓰면 강의 수를 적지 않아요 */
  icon?: React.ReactNode;
  /** 목차 아래에 따로 묶는 링크(실무 과제) */
  more?: { title: string; items: ReadingLink[] };
  /** 묶음이 하나뿐이거나 강의가 열 편보다 적으면 접지 않고 바로 늘어놓아요 */
  groups: { title: string; items: ReadingLink[] }[];
};

export type LessonBarProps = {
  /** 띠에 적는 짧은 이름, "1강 변수와 자료형" */
  short: string;
  /** 휴대폰 띠에 적는 이름, "파이썬 1강" */
  mini: string;
  crumb: ReadingLink[];
  /** 목록 버튼이 여는 주소 */
  list: string;
  prev?: ReadingLink;
  next?: ReadingLink;
};

/** 강의 띠. back이면 전체 화면 실습 위의 띠라서, 강의 이름과 목록이 읽던 강의로 돌아가요(PracticeScreen이 눌림을 받아요). */
export function LessonBar({ crumb, short, mini, list, prev, next, back }: LessonBarProps & { back?: boolean }) {
  const cut = mini.lastIndexOf(" ");
  const lesson = (text: React.ReactNode) => (back ? <a href="#lesson" data-practice-close title="강의로 돌아가기">{text}</a> : text);
  return (
    <div className="rd-bar">
      <Link className="rd-home" href="/" aria-label="첫 화면">
        <span aria-hidden="true" />
      </Link>
      <nav className="rd-crumb" aria-label="현재 위치">
        {crumb.map((c) => (
          <Fragment key={c.title}>
            <Link href={c.href}>{c.title}</Link>
            <ChevronRight aria-hidden="true" />
          </Fragment>
        ))}
        <b aria-current="page">{lesson(short)}</b>
      </nav>
      {/* 자리가 모자라면 과목 이름만 줄이고 "3강"은 남겨요 */}
      <b className="rd-mini">{lesson(cut < 0 ? mini : <><span>{mini.slice(0, cut)}</span> {mini.slice(cut + 1)}</>)}</b>
      <div className="rd-go">
        {/* 전체 화면 실습 위의 띠에는 두지 않아요. 여기서는 강의로 돌아가기만 해요 */}
        {!back && (
          <div className="rd-tool">
            <button type="button" data-search aria-label="찾기" title="찾기 (/)"><Search aria-hidden="true" /></button>
            <ThemeToggle icon />
          </div>
        )}
        {prev && <Link className="rd-prev" href={prev.href} title={prev.title}>이전 강의</Link>}
        {back ? lesson("목록") : <Link href={list}>목록</Link>}
        {next && <Link className="rd-next" href={next.href} title={next.title}><span className="t">다음 강의</span><ChevronRight aria-hidden="true" /></Link>}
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

/** 강의 제목. 과목 로고와 이름만 둬요. 난이도와 한 줄 설명은 목록에서 보고 들어와요. */
export function LessonHead({ icon, title }: { icon?: React.ReactNode; title: string }) {
  return (
    <header className="rd-head">
      {icon}
      <h1>{title}</h1>
    </header>
  );
}

/** 글 끝의 이전 강의, 다음 강의. 다음 강의에 그림(pic)이 있으면 그림과 함께 다음 강의만 크게 보여요. */
export function LessonPager({ prev, next, pic }: { prev?: ReadingLink; next?: ReadingLink; pic?: string }) {
  if (!prev && !next) return null;
  if (next && pic) {
    return (
      <nav className="pn-next" aria-label="이전, 다음 강의">
        <Link className="pn-go" href={next.href}>
          <svg width="72" height="48" viewBox="0 0 72 48" aria-hidden="true"><use href={`/img/lesson-thumbs.svg#${pic}`} /></svg>
          <span><small>다음 강의</small><b>{next.title}</b></span>
          <i className="btn pri" aria-hidden="true">이어서 보기</i>
          <ChevronRight aria-hidden="true" />
        </Link>
        {/* 휴대폰 띠에는 이전 강의가 없어서 여기에 둬요 */}
        {prev && <Link className="pn-back" href={prev.href}>이전 강의: {prev.title}</Link>}
      </nav>
    );
  }
  return (
    <nav className="pn" aria-label="이전, 다음 강의">
      {prev ? <Link href={prev.href}><span><small>이전 강의</small><b>{prev.title}</b></span></Link> : <span className="empty" />}
      {next && <Link className="r" href={next.href}><span><small>다음 강의</small><b>{next.title}</b></span></Link>}
    </nav>
  );
}

export default function ReadingFrame({ here, short, mini, crumb, list, prev, next, course, children }: {
  /** 지금 강의 주소 */
  here: string;
  course: ReadingCourse;
  children: React.ReactNode;
} & LessonBarProps) {
  const count = course.groups.reduce((sum, g) => sum + g.items.length, 0);
  return (
    <div className="rd">
      <LessonBar crumb={crumb} short={short} mini={mini} list={list} prev={prev} next={next} />
      <nav className="rd-side" id="side-course" aria-label={`${course.title} 목차`}>
        <div className="rd-course">
          {course.logo && <Logo k={course.logo} size={28} />}
          {course.icon}
          <b>{course.title}</b>
          {course.icon ? null : <small>{count}강</small>}
        </div>
        {course.groups.length === 1 || count < 10 ? (
          <Items items={course.groups.flatMap((g) => g.items)} here={here} />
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
        {course.more && course.more.items.length > 0 && (
          <div className="rd-more">
            <b>{course.more.title}</b>
            <Items items={course.more.items} here={here} />
          </div>
        )}
      </nav>
      <div className="rd-main">{children}</div>
      <LessonToc key={here} />
    </div>
  );
}
