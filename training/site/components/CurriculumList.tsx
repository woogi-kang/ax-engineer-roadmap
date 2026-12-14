"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { ChevronDown, ChevronRight, Search, X } from "lucide-react";
import { LEVELS } from "@/lib/meta";
import { useLectureFilter } from "@/app/lectures/LectureFilter";
import type { Extra, Stage } from "@/lib/content";
import { plainInline, renderInline } from "@/lib/inline";
import { matchesChapter, matchesExtra, subjects } from "@/lib/catalog";
import { chapterLogos, extraLogos, LOGOS, logoSrc, type LogoKey } from "@/lib/logos";

type Props = { stages: Stage[]; extras: Extra[]; fresh: string[] };

// scripts/check-build.mjs와 qa-interact.cjs가 catalog-topics, ch-row 이름으로 찾아요.
// components/ui.tsx의 Logo와 같은 모양이에요. ui.tsx는 아이콘 전체를 불러서 브라우저 쪽에서는 따로 그려요.
// 어두운 화면에서 바탕과 대비가 낮은 로고만 밝은 바탕을 깔아요(ui.tsx의 DARK와 같은 목록).
const DARK: LogoKey[] = ["nextjs", "github", "terminal", "mysql", "postgresql", "pandas", "nginx"];
function Marks({ ks }: { ks: LogoKey[] }) {
  return (
    <span className="lgs">
      {ks.slice(0, 3).map((k) => (
        // eslint-disable-next-line @next/next/no-img-element
        <img key={k} className={`lg${DARK.includes(k) ? " dk" : ""} lg-${k}`} src={logoSrc(k)} alt={LOGOS[k].title} title={LOGOS[k].title}
          width={20} height={20} style={{ "--s": "20px" } as React.CSSProperties} />
      ))}
    </span>
  );
}

/** 난이도 막대. components/ui.tsx의 Diff와 같은 모양이에요. */
function Level({ name }: { name: keyof typeof LEVELS }) {
  const v = LEVELS[name];
  return (
    <span className="diff" title={`난이도 ${name}`} aria-label={`난이도 ${name}`}>
      {[1, 2, 3].map((k) => <i key={k} className={k <= v ? "on" : ""} />)}
    </span>
  );
}

/** 넓은 화면에서 목록 옆에 붙는 단계 목차예요. 스크롤 중인 단계의 소주제만 펼쳐요. */
function StageNav({ stages, hasExtras, jump }: {
  stages: Stage[]; hasExtras: boolean; jump: React.MouseEventHandler<HTMLAnchorElement>;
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
    <nav ref={nav} id="stage-links" className="catalog-nav" aria-label="학습 순서">
      <h2>학습 순서</h2>
      {stages.map((s) => {
        const id = `stage-${s.no}`;
        const active = current === id;
        return (
          <div key={id}>
            <a href={`#${id}`} onClick={jump} aria-current={active ? "location" : undefined}>
              <span>{s.no}</span>{s.title}
            </a>
            {active && s.groups.length > 1 && <div className="catalog-subtopics">
              {s.groups.map((g) => <a key={g.from} href={`#group-${g.from}`} onClick={jump}>{g.title}</a>)}
            </div>}
          </div>
        );
      })}
      {hasExtras && <a href="#extras" onClick={jump} aria-current={current === "extras" ? "location" : undefined}><span>+</span>번외 강의</a>}
      <Link className="catalog-next" href="/ax/">AX 엔지니어링 <ChevronRight aria-hidden /></Link>
    </nav>
  );
}

export default function CurriculumList({ stages, extras, fresh }: Props) {
  const { subject, level, search, apply, reset: clearFilters } = useLectureFilter();
  const [closed, setClosed] = useState<number[]>([]);
  const input = useRef<HTMLInputElement>(null);
  const query = search.trim().toLowerCase();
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
    flushSync(reset);
  }

  return (
    <div className="lecture-catalog">
      <div className="filters">
        <label className="search-in">
          <Search aria-hidden />
          <input ref={input} type="search" aria-label="강의명, 기술명, 강의 번호 검색" placeholder="강의명·기술·번호 검색"
            value={search} onChange={(e) => { apply({ search: e.target.value }); setClosed([]); }} />
          {search && <button type="button" className="clear" aria-label="검색어 지우기" onClick={() => { apply({ search: "" }); setClosed([]); input.current?.focus(); }}><X aria-hidden /></button>}
        </label>
        <select className="sel" value={level} aria-label="난이도" onChange={(e) => { apply({ level: e.target.value }); setClosed([]); }}>
          <option value="all">모든 난이도</option>
          {Object.entries(LEVELS).map(([label, value]) => <option value={value} key={value}>{label}</option>)}
        </select>
        <span className="count" role="status">{count}강{supplements.length ? ` · 번외 ${supplements.length}개` : ""}</span>
        <div className="fchips subjects catalog-topics" role="group" aria-label="과목">
          {subjects.map(({ key, name }) => (
            <button key={key} type="button" aria-pressed={subject === key || (subject === "web" && key === "html")}
              onClick={() => { apply({ subject: subject === key ? "all" : key }); setClosed([]); }}>
              {subject === "web" && key === "html" ? "웹" : name}
            </button>
          ))}
        </div>
      </div>
      <div className="catalog-layout">
        <StageNav stages={stages} hasExtras={extras.length > 0} jump={jump} />
        <div className="catalog-results" id="lec-list">
          {visible.map((s) => {
            const isClosed = closed.includes(s.no);
            return (
              <section className="stage" data-stage={s.no} id={`stage-${s.no}`} key={s.no}>
                <h2>
                  <button className="stage-tg" type="button" aria-expanded={!isClosed} aria-controls={`chapters-${s.no}`}
                    onClick={() => setClosed(isClosed ? closed.filter((n) => n !== s.no) : [...closed, s.no])}>
                    <span>{s.no}단계</span>{s.title}<ChevronDown aria-hidden />
                  </button>
                </h2>
                <ul className="rows" id={`chapters-${s.no}`} hidden={isClosed}>
                  {s.groups.flatMap((g) => g.chapters.map((c, k) => (
                    <li key={c.dir} id={k === 0 ? `group-${g.from}` : undefined}>
                      <Link className="row ch-row" data-track={c.trackKey} data-level={LEVELS[c.level]} href={`/chapters/${c.dir}/`}>
                        <span className="no">{c.no}</span>
                        <span className="tx">
                          <b>{plainInline(c.title)}{fresh.includes(c.dir) && <span className="badge ok">새 강의</span>}</b>
                          <span dangerouslySetInnerHTML={{ __html: renderInline(c.shortGoal ?? c.goal) }} />
                        </span>
                        <span className="meta"><Marks ks={chapterLogos(c.no, c.track, c.dir)} /><Level name={c.level} /></span>
                        <ChevronRight className="go" aria-hidden />
                      </Link>
                    </li>
                  )))}
                </ul>
              </section>
            );
          })}
          {!count && !supplements.length && <div className="catalog-empty">
            <p>조건에 맞는 강의가 없어요.</p>
            <button type="button" className="btn" onClick={reset}>전체 강의 보기</button>
          </div>}
          {supplements.length > 0 && <section className="stage" id="extras">
            <h2 id="tips">번외 강의</h2>
            <ul className="rows">
              {supplements.map((e) => (
                <li key={e.dir}>
                  <Link className="row" href={`/extras/${e.dir}/`}>
                    <span className="no" aria-hidden />
                    <span className="tx">
                      <b>{e.title}</b>
                      <span>관련 강의 {e.relatedChapters.map((r) => r.no + "강").join(", ")}</span>
                    </span>
                    <span className="meta"><Marks ks={extraLogos(e.dir)} /></span>
                    <ChevronRight className="go" aria-hidden />
                  </Link>
                </li>
              ))}
            </ul>
          </section>}
        </div>
      </div>
    </div>
  );
}
