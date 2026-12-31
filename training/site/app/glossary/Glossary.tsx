"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ChevronRight, Search, X } from "lucide-react";

type Term = { id: string; name: string; full: string; mean: string; ask: string; q: string; links: { href: string; title: string; sub: string }[] };
export type TermGroup = { key: string; title: string; terms: Term[] };

/** 처음 열었을 때 옆 칸에 보여 줄 용어 */
const FIRST = "RAG";

function RagPicture() {
  return (
    <svg className="gl-pic" viewBox="0 0 286 96" role="img" aria-label="관련 문서를 찾아 모델에 함께 줘요">
      <rect className="a" x="2" y="26" width="78" height="44" rx="8" />
      <rect className="b" x="206" y="26" width="78" height="44" rx="8" />
      <path d="M88 48h108M188 41l8 7l-8 7" />
      <text x="41" y="53">문서</text>
      <text x="245" y="53">모델</text>
      <text className="on" x="142" y="34">찾아서 함께</text>
    </svg>
  );
}

function Detail({ t }: { t: Term }) {
  return (
    <>
      {t.name === FIRST ? <RagPicture /> : <p className="gl-ask"><span>업무에 쓰기 전에 물어봐요</span>{t.ask}</p>}
      {t.links.length > 0 && (
        <ul className="rows gl-links">
          {(t.name === FIRST ? t.links.slice(0, 1) : t.links).map((l) => (
            <li key={l.href}>
              <Link className="row" href={l.href}>
                <span className="tx"><b>{l.title}</b><span>{l.sub}</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

/** 묶음별 용어 목록. 용어를 누르면 질문과 이어서 볼 곳이 옆 칸에(좁은 화면은 바로 아래에) 나와요. */
export default function Glossary({ groups }: { groups: TermGroup[] }) {
  const [g, setG] = useState("all");
  const [q, setQ] = useState("");
  const [sel, setSel] = useState("");
  const input = useRef<HTMLInputElement>(null);
  const all = groups.flatMap((x) => x.terms);
  useEffect(() => {
    const s = new URLSearchParams(location.search);
    const k = s.get("g");
    if (k && groups.some((x) => x.key === k)) setG(k);
    if (s.get("q")) setQ(s.get("q")!);
    const sync = () => {
      const id = decodeURIComponent(location.hash.slice(1));
      if (groups.some((x) => x.terms.some((t) => t.id === id))) setSel(id);
    };
    sync();
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, [groups]);

  function filter(next: { g?: string; q?: string }) {
    const [ng, nq] = [next.g ?? g, next.q ?? q];
    setG(ng);
    setQ(nq);
    const u = new URL(location.href);
    if (ng === "all") u.searchParams.delete("g");
    else u.searchParams.set("g", ng);
    if (nq.trim()) u.searchParams.set("q", nq.trim());
    else u.searchParams.delete("q");
    history.replaceState(history.state, "", u);
  }

  const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const hit = (x: TermGroup, t: Term) => (g === "all" || g === x.key) && words.every((w) => t.q.includes(w));
  const none = !groups.some((x) => x.terms.some((t) => hit(x, t)));
  const card = all.find((t) => t.id === sel) ?? all.find((t) => t.name === FIRST)!;

  return (
    <div className="gl">
      <div className="gl-main">
        <header className="ph"><h1>용어 사전</h1></header>
        <label className="search-in">
          <Search aria-hidden="true" />
          <input ref={input} type="search" aria-label="용어 안에서 찾기" aria-controls="glo" value={q} onChange={(e) => filter({ q: e.target.value })} placeholder="용어나 뜻으로 찾기" enterKeyHint="search" />
          {q && (
            <button type="button" className="clear" onClick={() => { filter({ q: "" }); input.current?.focus(); }} aria-label="검색어 지우기">
              <X aria-hidden="true" />
            </button>
          )}
        </label>
        <div className="fchips" role="group" aria-label="용어 거르기">
          {[{ key: "all", title: "전체" }, ...groups].map((x) => (
            <button key={x.key} type="button" aria-controls="glo" aria-pressed={g === x.key} onClick={() => filter({ g: x.key })}>
              {x.title}
            </button>
          ))}
        </div>
        <p className="gl-none" role="status">{none && "맞는 용어가 없어요. 다른 말로 찾아 보세요."}</p>
        <div id="glo">
          {groups.map((x) => (
            <section key={x.key} hidden={!x.terms.some((t) => hit(x, t))}>
              <h2>{x.title}</h2>
              <dl className="gl-list">
                {x.terms.map((t) => (
                  <div key={t.id} id={t.id} className="gl-item" data-g={x.key} hidden={!hit(x, t)}>
                    <dt>
                      <button type="button" aria-pressed={card.id === t.id} onClick={() => { setSel(t.id); history.replaceState(history.state, "", `#${t.id}`); }}>{t.name}</button>
                    </dt>
                    <dd className="gl-mean">{t.mean}</dd>
                    {sel === t.id && <dd className="gl-more"><Detail t={t} /></dd>}
                  </div>
                ))}
              </dl>
            </section>
          ))}
        </div>
      </div>
      <aside className="gl-card" aria-label={`${card.full} 더 보기`} aria-live="polite">
        <h2>{card.full}</h2>
        <p>{card.mean}</p>
        <Detail t={card} />
      </aside>
    </div>
  );
}
