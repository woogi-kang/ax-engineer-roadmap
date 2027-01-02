"use client";
import Link from "next/link";
import { useLayoutEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { ChevronRight, Flag, Plug, Search, Wrench, X } from "lucide-react";
import { LEVELS } from "@/lib/meta";
import { useLectureFilter } from "@/app/lectures/LectureFilter";
import type { Area, Chapter, Extra, Stage } from "@/lib/content";
import { matchesChapter, matchesExtra, subjects } from "@/lib/catalog";
import { CourseRow, Mark } from "./CourseParts";

type Props = { areas: Area[]; extras: Extra[]; projects: number; cases: number };

// 화면은 세 가지예요. 과목 고르기(all), 번외 강의(#extras), 찾은 결과(results). 과목 하나는 app/lectures/[course]/에 따로 있어요.
// 강의 줄은 모두 HTML에 넣어 두고 지금 화면에 맞는 것만 보여요.
// scripts/check-build.mjs와 qa-interact.cjs가 catalog-topics, ch-row, stage, stage-t 이름으로 찾아요.
type View = "all" | "results" | "extras";

/** 주소의 # 뒤를 읽어요. 뒤로 가기는 popstate로, 머리글 메뉴의 이동은 navigation으로 알아채요. */
function useHash() {
  const [hash, setHash] = useState("");
  useLayoutEffect(() => {
    const read = () => setHash(decodeURIComponent(location.hash.slice(1)));
    read();
    const nav = (window as unknown as { navigation?: EventTarget }).navigation;
    addEventListener("hashchange", read);
    addEventListener("popstate", read);
    nav?.addEventListener("currententrychange", read);
    return () => {
      removeEventListener("hashchange", read);
      removeEventListener("popstate", read);
      nav?.removeEventListener("currententrychange", read);
    };
  }, []);
  return [hash, setHash] as const;
}

export default function CurriculumList({ areas, extras, projects, cases }: Props) {
  const { subject, level, search, on, apply, reset } = useLectureFilter();
  const [hash, setHash] = useHash();
  const input = useRef<HTMLInputElement>(null);
  const stages = areas.flatMap((a) => a.stages);
  const view: View = hash === "extras" || hash === "tips" ? "extras" : on ? "results" : "all";

  // 과목 화면이 따로 생기기 전의 주소(/lectures/#stage-2, #group-17)를 그 과목으로 보내요.
  useLayoutEffect(() => {
    if (!/^(stage|group)-/.test(hash)) return;
    const list = areas.flatMap((a) => a.stages);
    const course = list.find((s) => `stage-${s.no}` === hash);
    const group = list.find((s) => s.groups.some((g) => `group-${g.from}` === hash));
    if (course) location.replace(course.href);
    else if (group) location.replace(`${group.href}#${hash}`);
  }, [hash, areas]);

  /** 이 화면 안의 # 링크. 브라우저에 맡기면 Next.js가 모르는 기록이 남아서, 강의를 열었다가 뒤로 올 때 화면이 안 바뀌어요. */
  function go(event: React.MouseEvent) {
    const link = (event.target as Element).closest<HTMLAnchorElement>('a[href^="#"]');
    if (!link || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const to = link.getAttribute("href")!.slice(1);
    history.pushState(null, "", to ? `#${to}` : location.pathname);
    flushSync(() => {
      setHash(to);
      if (!to) reset();
    });
    scrollTo({ top: 0 });
    // 누른 링크가 숨으니 새 화면의 제목으로 초점을 옮겨요
    document.querySelector<HTMLElement>(to ? `#${to} .stage-t` : ".lecture-catalog h1")?.focus({ preventScroll: true });
  }

  const query = search.trim().toLowerCase();
  const hit = (c: Chapter, s: Stage) => (level === "all" || String(LEVELS[c.level]) === level) && matchesChapter(c, subject, query, s.logo);
  const results = view === "results";
  const found = new Map(stages.map((s) => [s.no, results ? s.groups.reduce((n, g) => n + g.chapters.filter((c) => hit(c, s)).length, 0) : 0]));
  const count = [...found.values()].reduce((n, k) => n + k, 0);
  const supplements = results ? (level === "all" ? extras.filter((e) => matchesExtra(e, subject, query)) : []) : extras;
  const picked = subject === "web" ? "웹" : subjects.find((s) => s.key === subject)?.name;
  const home = view !== "extras";

  return (
    <div className="lecture-catalog" data-view={view} onClick={go}>
      <header className={home ? "ph" : "sr-only"}>
        <h1 tabIndex={-1}>개발 기초</h1>
        <p className="lede">배울 과목을 골라 주세요. 위에서 아래가 듣는 순서예요.</p>
      </header>

      <div className="filters" hidden={!home}>
        <label className="search-in">
          <Search aria-hidden />
          <input ref={input} type="search" aria-label="강의 이름, 기술 이름, 강의 번호로 찾기" placeholder="강의 이름이나 기술로 찾기"
            value={search} onChange={(e) => apply({ search: e.target.value })} />
          {search && <button type="button" className="clear" aria-label="검색어 지우기" onClick={() => { apply({ search: "" }); input.current?.focus(); }}><X aria-hidden /></button>}
        </label>
        {results && <>
          {subject !== "all" && <button type="button" className="picked" aria-label={`${picked}만 보기 풀기`} onClick={() => apply({ subject: "all" })}>{picked} <X aria-hidden /></button>}
          <select className="sel" value={level} aria-label="난이도" onChange={(e) => apply({ level: e.target.value })}>
            <option value="all">모든 난이도</option>
            {Object.entries(LEVELS).map(([label, value]) => <option value={value} key={value}>{label}</option>)}
          </select>
          <button type="button" className="btn" onClick={reset}>과목 고르기로</button>
        </>}
        <span className="count" role="status">{results ? `${count}강${supplements.length ? ` · 번외 ${supplements.length}개` : ""}` : ""}</span>
      </div>

      <div className="catalog-topics" hidden={view !== "all"}>
        {areas.map((a) => (
          <section className="area" id={`area-${a.id}`} key={a.id}>
            <div className="area-h">
              <h2>{a.title}</h2>
              <p>{a.count}강</p>
            </div>
            <ul>
              {a.stages.map((s) => (
                <li key={s.no}>
                  <Link className="course" href={s.href}>
                    <Mark k={s.logo} size={32} />
                    <span><b>{s.title}</b><small>{s.count}강</small></span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
        <section className="catalog-after">
          <h2>과목이 끝나면</h2>
          <ul className="rows">
            <li><Link className="row" href="/lectures/projects/"><Flag className="lead" aria-hidden /><span className="tx"><b>미니 프로젝트 {projects}개</b><span>배운 것을 한 번에 써 봐요</span></span><ChevronRight className="go" aria-hidden /></Link></li>
            <li><Link className="row" href="/lectures/cases/"><Wrench className="lead" aria-hidden /><span className="tx"><b>문제 해결 사례 {cases}편</b><span>실무에서 생기는 성능 문제를 재현하고 고쳐요</span></span><ChevronRight className="go" aria-hidden /></Link></li>
            <li><a className="row" href="#extras"><Plug className="lead" aria-hidden /><span className="tx"><b>번외 강의 {extras.length}개</b><span>개발 환경 준비, React 원리처럼 곁들여 보는 강의예요</span></span><ChevronRight className="go" aria-hidden /></a></li>
          </ul>
        </section>
      </div>

      <div className="catalog-results" id="lec-list">
        {stages.map((s) => (
          <section className="stage" data-stage={s.no} key={s.no} hidden={!found.get(s.no)}>
            <div className="stage-main">
              <header className="stage-h">
                <Mark k={s.logo} size={26} />
                <div>
                  <h2 className="stage-t"><Link href={s.href}>{s.title}</Link></h2>
                </div>
              </header>
              {s.groups.map((g) => {
                const list = results ? g.chapters.filter((c) => hit(c, s)) : g.chapters;
                return list.length > 0 && (
                  <div className="ch-group" key={g.from}>
                    <ul>{list.map((c) => <li key={c.dir}><CourseRow c={c} /></li>)}</ul>
                  </div>
                );
              })}
            </div>
          </section>
        ))}
        {results && !count && !supplements.length && <div className="catalog-empty">
          <p>조건에 맞는 강의가 없어요.</p>
          <button type="button" className="btn" onClick={reset}>과목 고르기로</button>
        </div>}
        <section className="stage" id="extras" hidden={view !== "extras" && !(results && supplements.length)}>
          <div className="stage-main">
            {view === "extras" && <nav className="crumb" aria-label="현재 위치"><a href="#">개발 기초</a><ChevronRight aria-hidden /><span aria-current="page">번외 강의</span></nav>}
            <header className="stage-h"><div><h2 className="stage-t" tabIndex={-1}>번외 강의</h2></div></header>
            <ul className="rows">
              {supplements.map((e) => (
                <li key={e.dir}>
                  <Link className="row" href={`/extras/${e.dir}/`}>
                    <span className="tx"><b>{e.title}</b><span>{e.relatedChapters.map((r) => r.label).join(", ")}</span></span>
                    <ChevronRight className="go" aria-hidden />
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>
      </div>
    </div>
  );
}
