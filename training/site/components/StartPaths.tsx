"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { BookA, Briefcase, ChevronRight, CodeXml, Play, Search, Sprout, type LucideIcon } from "lucide-react";

const ICONS: Record<string, LucideIcon> = { new: Sprout, dev: CodeXml, biz: Briefcase, run: Play };

/** 시작점 고르기. 고른 길 하나만 펼쳐요. 주소의 #new, #dev 같은 값으로도 열려요. */
export default function StartPaths({ options, children }: { options: { key: string; label: string }[]; children: React.ReactNode[] }) {
  const [on, setOn] = useState(options[0].key);
  useEffect(() => {
    const sync = () => {
      const k = location.hash.slice(1);
      if (options.some((o) => o.key === k)) setOn(k);
    };
    sync();
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, [options]);
  return (
    <div className="st-paths">
      <div className="st-left">
        <div className="st-choose" role="group" aria-label="지금 내 상황">
          {options.map((o) => {
            const Icon = ICONS[o.key];
            return (
              <button key={o.key} type="button" aria-pressed={on === o.key} onClick={() => { setOn(o.key); history.replaceState(history.state, "", `#${o.key}`); }}>
                <Icon aria-hidden />
                {o.label}
              </button>
            );
          })}
        </div>
        <ul className="rows st-also">
          <li><Link className="row" href="/glossary/"><BookA aria-hidden /><span>용어부터 볼래요</span><ChevronRight className="go" aria-hidden /></Link></li>
          <li><Link className="row" href="/lectures/"><Search aria-hidden /><span>강의를 직접 고를래요</span><ChevronRight className="go" aria-hidden /></Link></li>
        </ul>
      </div>
      {options.map((o, i) => (
        <section key={o.key} id={o.key} className="st-path" hidden={on !== o.key} aria-label={o.label}>
          {children[i]}
        </section>
      ))}
    </div>
  );
}
