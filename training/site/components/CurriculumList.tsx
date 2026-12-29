"use client";
import Link from "next/link";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { ChevronRight, Flag, Plug, Search, X } from "lucide-react";
import { LEVELS } from "@/lib/meta";
import { useLectureFilter } from "@/app/lectures/LectureFilter";
import type { Area, Chapter, Extra, Stage } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { matchesChapter, matchesExtra, subjects } from "@/lib/catalog";
import { DARK_LOGOS, LOGOS, logoSrc, type LogoKey } from "@/lib/logos";

/** 처음 온 사람에게 권하는 순서(content/start-paths.json의 new) */
export type PathStop = { dir: string; title: string; logo: LogoKey; stageNo: number };
type Props = { areas: Area[]; extras: Extra[]; fresh: string[]; path: PathStop[]; projects: number };

// 화면은 네 가지예요. 과목 고르기(all), 과목 하나(#stage-N), 번외 강의(#extras), 찾은 결과(results).
// 강의 줄은 모두 HTML에 넣어 두고 지금 화면에 맞는 것만 보여요.
// scripts/check-build.mjs와 qa-interact.cjs가 catalog-topics, ch-row, stage, stage-t 이름으로 찾아요.
type View = { kind: "all" | "results" | "extras" } | { kind: "course"; no: number };

/** components/ui.tsx의 Logo와 같은 모양이에요. ui.tsx는 아이콘 전체를 불러서 브라우저 쪽에서는 따로 그려요. 옆에 이름이 있어서 대체 글은 비워요. */
function Mark({ k, size }: { k: LogoKey; size: number }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img className={`lg${DARK_LOGOS.includes(k) ? " dk" : ""} lg-${k}`} src={logoSrc(k)} alt="" title={LOGOS[k].title}
      width={size} height={size} style={{ "--s": `${size}px` } as React.CSSProperties} />
  );
}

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

/** 과목을 바꾸는 띠. 과목이 많은 분야(tab이 있는 분야)는 칸 하나로 묶어요. */
function CourseStrip({ areas, no }: { areas: Area[]; no: number }) {
  const nav = useRef<HTMLElement>(null);
  useEffect(() => {
    const now = nav.current?.querySelector<HTMLElement>("[aria-current]");
    if (now && nav.current) nav.current.scrollLeft = now.offsetLeft - (nav.current.clientWidth - now.offsetWidth) / 2;
  }, [no]);
  const tabs = areas.flatMap((a) => a.tab
    ? [{ ...a.tab, no: a.stages[0].no, on: a.stages.some((s) => s.no === no) }]
    : a.stages.map((s) => ({ short: s.short, logo: s.logo, no: s.no, on: s.no === no })));
  return (
    <nav className="course-strip" ref={nav} aria-label="과목 바꾸기">
      {tabs.map((t) => (
        <a key={t.no} href={`#stage-${t.no}`} aria-current={t.on ? "true" : undefined}>
          <Mark k={t.logo} size={30} />
          {t.short}
        </a>
      ))}
    </nav>
  );
}

function Row({ c, fresh }: { c: Chapter; fresh: boolean }) {
  return (
    <Link className="ch-row" data-track={c.trackKey} data-level={LEVELS[c.level]} href={`/chapters/${c.dir}/`}>
      <span className="no">{c.seq}</span>
      <b>{plainInline(c.title)}{fresh && <span className="badge ok">새 강의</span>}</b>
      {c.keyword && <span className="kw">{c.keyword}</span>}
      <span className="lv" data-lv={c.level}>{c.level}</span>
    </Link>
  );
}

/** 과목 옆 칸. 이 과목이 처음 순서에 있으면 그 순서를, 같은 분야에 과목이 더 있으면 그 과목들을 보여요. */
function Beside({ s, area, path }: { s: Stage; area: Area; path: PathStop[] }) {
  return (
    <aside className="stage-side">
      {path.some((p) => p.stageNo === s.no) && (
        <nav className="side-card" aria-label="처음이라면 이 순서로">
          <b>처음이라면 이 순서로</b>
          <ol className="side-path">
            {path.map((p) => (
              <li key={p.dir}><Link href={`/chapters/${p.dir}/`} className={p.stageNo === s.no ? "on" : undefined}><Mark k={p.logo} size={28} />{p.title}</Link></li>
            ))}
          </ol>
        </nav>
      )}
      {area.stages.length > 1 && (
        <nav className="side-card" aria-label={`${area.title} 과목`}>
          <b>{area.title}</b>
          <ul>
            {area.stages.map((x) => (
              <li key={x.no}><a href={`#stage-${x.no}`} aria-current={x.no === s.no ? "true" : undefined}><Mark k={x.logo} size={24} />{x.title}</a></li>
            ))}
          </ul>
        </nav>
      )}
    </aside>
  );
}

export default function CurriculumList({ areas, extras, fresh, path, projects }: Props) {
  const { subject, level, search, on, apply, reset } = useLectureFilter();
  const [hash, setHash] = useHash();
  const input = useRef<HTMLInputElement>(null);
  const stages = areas.flatMap((a) => a.stages);
  const group = /^group-/.test(hash) ? stages.find((s) => s.groups.some((g) => `group-${g.from}` === hash)) : undefined;
  const course = group ?? stages.find((s) => `stage-${s.no}` === hash);
  const view: View = course ? { kind: "course", no: course.no }
    : hash === "extras" || hash === "tips" ? { kind: "extras" }
    : { kind: on ? "results" : "all" };

  useEffect(() => {
    if (/^group-/.test(hash)) document.getElementById(hash)?.scrollIntoView();
  }, [hash]);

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
  const results = view.kind === "results";
  const found = new Map(stages.map((s) => [s.no, results ? s.groups.reduce((n, g) => n + g.chapters.filter((c) => hit(c, s)).length, 0) : 0]));
  const count = [...found.values()].reduce((n, k) => n + k, 0);
  const supplements = results ? (level === "all" ? extras.filter((e) => matchesExtra(e, subject, query)) : []) : extras;
  const picked = subject === "web" ? "웹" : subjects.find((s) => s.key === subject)?.name;
  const home = view.kind === "all" || results;

  return (
    <div className="lecture-catalog" data-view={view.kind} onClick={go}>
      {view.kind === "course" && <CourseStrip areas={areas} no={view.no} />}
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

      <div className="catalog-topics" hidden={view.kind !== "all"}>
        {areas.map((a) => (
          <section className="area" id={`area-${a.id}`} key={a.id}>
            <div className="area-h">
              <h2>{a.title}</h2>
              <p>{a.count}강</p>
            </div>
            <ul>
              {a.stages.map((s) => (
                <li key={s.no}>
                  <a className="course" href={`#stage-${s.no}`}>
                    <Mark k={s.logo} size={32} />
                    <span><b>{s.title}</b><small>{s.count}강</small></span>
                  </a>
                </li>
              ))}
            </ul>
          </section>
        ))}
        <section className="catalog-after">
          <h2>과목이 끝나면</h2>
          <ul className="rows">
            <li><Link className="row" href="/lectures/projects/"><span className="ib"><Flag aria-hidden /></span><span className="tx"><b>미니 프로젝트 {projects}개</b><span>배운 것을 한 번에 써 봐요</span></span><ChevronRight className="go" aria-hidden /></Link></li>
            <li><a className="row" href="#extras"><span className="ib"><Plug aria-hidden /></span><span className="tx"><b>번외 강의 {extras.length}개</b><span>개발 환경 준비, React 원리처럼 곁들여 보는 강의예요</span></span><ChevronRight className="go" aria-hidden /></a></li>
          </ul>
        </section>
      </div>

      <div className="catalog-results" id="lec-list">
        {areas.flatMap((a) => a.stages.map((s) => {
          const open = view.kind === "course" && view.no === s.no;
          const after = stages[s.no];
          return (
            <section className="stage" data-stage={s.no} id={`stage-${s.no}`} key={s.no} hidden={!open && !found.get(s.no)}>
              <div className="stage-main">
                <header className="stage-h">
                  <Mark k={s.logo} size={results ? 26 : 48} />
                  <div>
                    <h2 className="stage-t" tabIndex={-1}>{results ? <a href={`#stage-${s.no}`}>{s.title}</a> : s.title}</h2>
                    {!results && <p>{s.count}강, {s.summary}</p>}
                  </div>
                </header>
                {s.groups.map((g) => {
                  const list = results ? g.chapters.filter((c) => hit(c, s)) : g.chapters;
                  return list.length > 0 && (
                    <div className="ch-group" id={`group-${g.from}`} key={g.from}>
                      {!results && s.groups.length > 1 && <h3>{g.title}</h3>}
                      <ul>{list.map((c) => <li key={c.dir}><Row c={c} fresh={fresh.includes(c.dir)} /></li>)}</ul>
                    </div>
                  );
                })}
                {!results && s.project && (
                  <div className="ch-group">
                    <h3>과목이 끝나면</h3>
                    <Link className="ch-row proj-row" href={`/lectures/projects/${s.project.dir}/`}>
                      <Flag aria-hidden />
                      <b>{s.project.title}</b>
                      <span className="kw">{s.project.hours}시간</span>
                      <span className="lv" data-lv={s.project.level}>{s.project.level}</span>
                    </Link>
                  </div>
                )}
                {open && (after
                  ? <a className="stage-next" href={`#stage-${after.no}`}>다음 과목은 <b>{after.title}</b><ChevronRight aria-hidden /></a>
                  : <Link className="stage-next" href="/ax/">다음은 <b>AX 엔지니어링</b><ChevronRight aria-hidden /></Link>)}
              </div>
              {open && <Beside s={s} area={a} path={path} />}
            </section>
          );
        }))}
        {results && !count && !supplements.length && <div className="catalog-empty">
          <p>조건에 맞는 강의가 없어요.</p>
          <button type="button" className="btn" onClick={reset}>과목 고르기로</button>
        </div>}
        <section className="stage" id="extras" hidden={view.kind !== "extras" && !(results && supplements.length)}>
          <div className="stage-main">
            {view.kind === "extras" && <nav className="crumb" aria-label="현재 위치"><a href="#">개발 기초</a><ChevronRight aria-hidden /><span aria-current="page">번외 강의</span></nav>}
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
