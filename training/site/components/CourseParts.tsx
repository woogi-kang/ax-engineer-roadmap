"use client";
// 개발 기초 목록(/lectures/)과 과목 화면(/lectures/<과목>/)이 같이 쓰는 조각이에요.
import Link from "next/link";
import { useEffect, useRef } from "react";
import { LEVELS } from "@/lib/meta";
import { plainInline } from "@/lib/inline";
import { DARK_LOGOS, LOGOS, logoSrc, type LogoKey } from "@/lib/logos";

/** components/ui.tsx의 Logo와 같은 모양이에요. ui.tsx는 아이콘 전체를 불러서 브라우저 쪽에서는 따로 그려요. 옆에 이름이 있어서 대체 글은 비워요. */
export function Mark({ k, size }: { k: LogoKey; size: number }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img className={`lg${DARK_LOGOS.includes(k) ? " dk" : ""} lg-${k}`} src={logoSrc(k)} alt="" title={LOGOS[k].title}
      width={size} height={size} style={{ "--s": `${size}px` } as React.CSSProperties} />
  );
}

export type StripTab = { href: string; short: string; logo: LogoKey; on: boolean };
/** 과목을 바꾸는 띠. 지금 과목이 가운데 오게 밀어 둬요. */
export function CourseStrip({ tabs }: { tabs: StripTab[] }) {
  const nav = useRef<HTMLElement>(null);
  useEffect(() => {
    const now = nav.current?.querySelector<HTMLElement>("[aria-current]");
    if (now && nav.current) nav.current.scrollLeft = now.offsetLeft - (nav.current.clientWidth - now.offsetWidth) / 2;
  }, []);
  return (
    <nav className="course-strip" ref={nav} aria-label="과목 바꾸기">
      {tabs.map((t) => (
        <Link key={t.href} href={t.href} aria-current={t.on ? "true" : undefined}>
          <Mark k={t.logo} size={30} />
          {t.short}
        </Link>
      ))}
    </nav>
  );
}

export type RowChapter = { dir: string; title: string; trackKey: string; level: keyof typeof LEVELS; keyword?: string };
/** 강의 줄. 앞의 작은 그림은 scripts/lesson-thumbs.mjs가 한 파일에 모아 둬요. */
export function CourseRow({ c }: { c: RowChapter }) {
  return (
    <Link className="ch-row" data-track={c.trackKey} data-level={LEVELS[c.level]} href={`/chapters/${c.dir}/`}>
      <svg className="ch-pic" width="72" height="48" viewBox="0 0 72 48" aria-hidden="true"><use href={`/img/lesson-thumbs.svg#${c.dir}`} /></svg>
      <span className="ch-t">
        <b>{plainInline(c.title).replace("미니 프로젝트: ", "").replace(/ \(__.*__\)$/, "")}</b>
        {c.keyword && <span className="kw">{c.keyword}</span>}
      </span>
      <span className="lv" data-lv={c.level}>{c.level}</span>
    </Link>
  );
}
