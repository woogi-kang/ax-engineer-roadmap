"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { ArrowRight, ChevronDown, ChevronRight, LayoutGrid, List, Search, X } from "lucide-react";
import { LEVELS } from "@/lib/meta";
import { useLectureFilter } from "@/app/lectures/LectureFilter";
import TechnologyMark from "./TechnologyMark";
import type { Extra, Stage } from "@/lib/content";
import { plainInline, renderInline } from "@/lib/inline";
import { matchesChapter, matchesExtra, subjects } from "@/lib/catalog";
import { chapterLogos, extraLogos } from "@/lib/logos";

type Props = { stages: Stage[]; extras: Extra[]; fresh: string[] };

/** 스크롤 중인 단계의 소주제만 목차에 펼쳐요. */
function StageNav({ stages, open, jump }: {
  stages: Stage[]; open: boolean; jump: React.MouseEventHandler<HTMLAnchorElement>;
}) {
  const [current, setCurrent] = useState("stage-1");
  const nav = useRef<HTMLElement>(null);
  useEffect(() => {
    const menu = nav.current;
    const active = menu?.querySelector<HTMLElement>("[aria-current]");
    if (!menu || !active || menu.scrollHeight <= menu.clientHeight) return;
    // 작은 데스크톱에서도 마지막 단계로 가면 해당 목차가 보이도록 메뉴 안에서만 이동해요.
    const parent = menu.getBoundingClientRect();
    const item = active.getBoundingClientRect();
    if (item.bottom > parent.bottom) menu.scrollTop += item.bottom - parent.bottom;
    if (item.top < parent.top) menu.scrollTop -= parent.top - item.top;
  }, [current]);
  useEffect(() => {
    const results = document.querySelector<HTMLElement>(".catalog-results");
    if (!results) return;
    const sections = results.getElementsByClassName("stage");
    const update = () => {
      let active = sections[0]?.id ?? "";
      for (const section of sections) {
        if (section.getBoundingClientRect().top > window.innerHeight * 0.35) break;
        active = section.id;
      }
      // 끝부분의 짧은 단락은 화면 위까지 스크롤되지 않을 수도 있어요.
      if (window.scrollY > 0 && window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1) {
        const target = results.querySelector(":target")?.closest(".stage");
        active = target && target.getBoundingClientRect().bottom > 100 ? target.id : sections[sections.length - 1]?.id ?? "";
      }
      setCurrent(active);
    };
    update();
    window.addEventListener("scroll", update, { passive: true });
    const observer = new ResizeObserver(update);
    observer.observe(results);
    window.addEventListener("hashchange", update);
    return () => {
      window.removeEventListener("scroll", update);
      observer.disconnect();
      window.removeEventListener("hashchange", update);
    };
  }, []);
  return (
    <nav ref={nav} id="stage-links" className="catalog-nav" data-open={open} aria-label="학습 순서">
      <h2>학습 순서</h2>
      {stages.map((s) => {
        const id = `stage-${s.no}`;
        const active = current === id;
        return (
          <div key={id}>
            <a className="road-step" href={`#${id}`} onClick={jump} aria-current={active ? "location" : undefined}>
              <span>{s.no}</span>{s.title}
            </a>
            {active && s.groups.length > 1 && <div className="catalog-subtopics">
              {s.groups.map((g) => <a key={g.from} href={`#group-${g.from}`} onClick={jump}>{g.title}</a>)}
            </div>}
          </div>
        );
      })}
      <a href="#extras" onClick={jump} aria-current={current === "extras" ? "location" : undefined}><span>+</span>기초 보충</a>
      <Link className="catalog-next" href="/ax/">AX 엔지니어링 <ArrowRight size={16} aria-hidden /></Link>
    </nav>
  );
}

export default function CurriculumList({ stages, extras, fresh }: Props) {
  const { subject, level, search, apply, reset: clearFilters } = useLectureFilter();
  const [closed, setClosed] = useState<number[]>([]);
  const [menu, setMenu] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const query = search.trim().toLowerCase();
  const filtered = !!query || subject !== "all" || level !== "all";
  const visible = stages.map((stage) => {
    const groups = stage.groups.map((g) => ({
      ...g,
      chapters: g.chapters.filter((c) =>
        (level === "all" || String(LEVELS[c.level]) === level) && matchesChapter(c, subject, query)
      ),
    })).filter((g) => g.chapters.length);
    return { ...stage, groups, count: groups.reduce((n, g) => n + g.chapters.length, 0) };
  }).filter((stage) => stage.count);
  const supplements = level === "all" ? extras.filter((e) => matchesExtra(e, subject, query)) : [];
  const count = visible.reduce((n, stage) => n + stage.count, 0);

  function reset() {
    clearFilters();
    setClosed([]);
  }
  function jump(event: React.MouseEvent<HTMLAnchorElement>) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    // 브라우저가 앵커로 이동하기 전에 대상 강의를 다시 표시해요.
    flushSync(() => {
      reset();
      setMenu(false);
    });
  }

  return (
    <div className="lecture-catalog">
      <div className="catalog-head">
        <h1 className="page-title">개발 기초</h1>
        <span className="catalog-count" role="status">{filtered ? `결과 ${count + supplements.length}개` : `총 ${count}강 · 보충 ${supplements.length}개`}</span>
        <button type="button" className="catalog-menu" aria-expanded={menu} aria-controls="stage-links" onClick={() => setMenu(!menu)}>
          <List size={17} aria-hidden /> 목차
        </button>
        <select className="catalog-level" value={level} aria-label="난이도" onChange={(e) => { apply({ level: e.target.value }); setClosed([]); }}>
          <option value="all">모든 난이도</option>
          {Object.entries(LEVELS).map(([label, value]) => <option value={value} key={value}>{label}</option>)}
        </select>
        <div className="catalog-search">
          <Search size={19} aria-hidden />
          <input ref={input} type="search" aria-label="강의명, 기술명, 강의 번호 검색" placeholder="강의명·기술·번호 검색"
            value={search} onChange={(e) => { apply({ search: e.target.value }); setClosed([]); }} />
          {search && <button type="button" aria-label="검색어 지우기" onClick={() => { apply({ search: "" }); setClosed([]); input.current?.focus(); }}><X size={18} /></button>}
        </div>
      </div>
      <div className="catalog-layout">
        <div className="catalog-topics" role="group" aria-label="과목별 강의">
          {subjects.map(({ key, name, logo }) => (
            <button key={key} type="button" aria-pressed={subject === key || (subject === "web" && key === "html")}
              onClick={() => { apply({ subject: subject === key ? "all" : key }); setClosed([]); }}>
              {logo ? <TechnologyMark tools={[logo]} decorative /> : <LayoutGrid strokeWidth={1.8} aria-hidden />}
              {subject === "web" && key === "html" ? "웹" : name}
            </button>
          ))}
        </div>
        <StageNav stages={stages} open={menu} jump={jump} />
        <div className="catalog-results" id="lec-list">
          {visible.map((s) => {
            const isClosed = closed.includes(s.no);
            return (
              <section className="stage" data-stage={s.no} id={`stage-${s.no}`} key={s.no}>
                <h2>
                  <button className="stage-tg" type="button" aria-expanded={!isClosed} aria-controls={`chapters-${s.no}`}
                    onClick={() => setClosed(isClosed ? closed.filter((n) => n !== s.no) : [...closed, s.no])}>
                    <span>{s.no}단계</span>{s.title}<small>{s.count}강</small><ChevronDown size={20} aria-hidden />
                  </button>
                </h2>
                <div className="stage-body" id={`chapters-${s.no}`} hidden={isClosed}>
                  {s.groups.map((g) => (
                    <div key={g.title} id={`group-${g.from}`} className="chapter-group" role="group" aria-label={g.title}>
                      {g.chapters.map((c) => (
                        <Link className="ch-row" data-track={c.trackKey} data-level={LEVELS[c.level]} key={c.dir} href={`/chapters/${c.dir}/`}>
                          <span className="ch-number">{c.no}<span>강</span></span>
                          <TechnologyMark tools={chapterLogos(c.no, c.track, c.dir)} />
                          <span className="ch-copy">
                            <strong>{plainInline(c.title)}{fresh.includes(c.dir) && <span className="new-dot">새 강의</span>}</strong>
                            <span dangerouslySetInnerHTML={{ __html: renderInline(c.shortGoal ?? c.goal) }} />
                          </span>
                          <span className={`lvl l${LEVELS[c.level]}`}><i /><i /><i />{c.level}</span>
                          <ChevronRight size={17} aria-hidden />
                        </Link>
                      ))}
                    </div>
                  ))}
                </div>
              </section>
            );
          })}
          {!count && !supplements.length && <div className="catalog-empty">
            <p>조건에 맞는 강의가 없어요.</p>
            <button type="button" className="btn secondary" onClick={reset}>전체 강의 보기</button>
          </div>}
          {supplements.length > 0 && <section className="stage" id="extras">
            <h2 id="tips">기초 보충</h2>
            <div className="stage-body">
              {supplements.map((e) => (
                <Link className="ch-row extra-row" key={e.dir} href={`/extras/${e.dir}/`}>
                  <span className="ch-number">+</span>
                  <TechnologyMark tools={extraLogos(e.dir)} />
                  <span className="ch-copy">
                    <strong>{e.title}</strong>
                    <span>관련 강의 {e.relatedChapters.map((r) => r.no + "강").join(" · ")}</span>
                  </span>
                  <ChevronRight size={17} aria-hidden />
                </Link>
              ))}
            </div>
          </section>}
        </div>
      </div>
    </div>
  );
}
