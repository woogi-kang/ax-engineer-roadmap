"use client";
import { useEffect, useState } from "react";

/** 시작점 고르기. 고른 길 하나만 펼쳐요. 주소의 #new, #dev 같은 값으로도 열려요. */
export default function StartPaths({ options, children }: { options: { key: string; label: string; hint: string }[]; children: React.ReactNode[] }) {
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
      <div className="st-choose" role="group" aria-label="지금 내 상황">
        {options.map((o) => (
          <button key={o.key} type="button" aria-pressed={on === o.key} onClick={() => { setOn(o.key); history.replaceState(history.state, "", `#${o.key}`); }}>
            <b>{o.label}</b>
            <span>{o.hint}</span>
          </button>
        ))}
      </div>
      {options.map((o, i) => (
        <section key={o.key} id={o.key} className="st-path" hidden={on !== o.key} aria-label={o.label}>
          {children[i]}
        </section>
      ))}
    </div>
  );
}
