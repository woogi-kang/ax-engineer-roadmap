"use client";
import { useEffect, useRef, useState } from "react";

const EVT = "project-steps";
const keyOf = (dir: string) => `project-steps:${dir}`;

function read(dir: string, n: number): number[] {
  try {
    const v = JSON.parse(localStorage.getItem(keyOf(dir)) || "[]");
    return Array.isArray(v) ? v.filter((x) => typeof x === "number" && x >= 1 && x <= n) : [];
  } catch {
    return [];
  }
}

/** 단계 카드의 "이 단계를 마쳤어요" 칸. 누른 단계는 이 브라우저에만 남아요(localStorage). */
export function StepDone({ dir, n, total }: { dir: string; n: number; total: number }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    const sync = () => setOn(read(dir, total).includes(n));
    sync();
    window.addEventListener(EVT, sync);
    return () => window.removeEventListener(EVT, sync);
  }, [dir, n, total]);
  const toggle = () => {
    const cur = read(dir, total);
    const next = cur.includes(n) ? cur.filter((x) => x !== n) : [...cur, n].sort((a, b) => a - b);
    try {
      localStorage.setItem(keyOf(dir), JSON.stringify(next));
    } catch {
      /* 저장할 수 없는 브라우저에서도 화면에서는 바뀌어요 */
    }
    setOn(!on);
    window.dispatchEvent(new Event(EVT));
  };
  return (
    <label className="proj-stepdone">
      <input type="checkbox" checked={on} onChange={toggle} />
      <span>완료 기준을 모두 확인했어요</span>
    </label>
  );
}

type Item = { id: string; label: string; step?: number };

/** 오른쪽 진행 패널. 지금 보는 칸을 켜 주고, 마친 단계 수를 막대로 보여 줘요. */
export default function ProjectProgress({ dir, items, total }: { dir: string; items: Item[]; total: number }) {
  const [done, setDone] = useState<number[]>([]);
  const nav = useRef<HTMLDetailsElement>(null);
  // 좁은 화면에서는 접어 두고, 필요할 때 펼쳐요
  useEffect(() => { if (matchMedia("(max-width: 900px)").matches && nav.current) nav.current.open = false; }, []);
  const [cur, setCur] = useState(items[0]?.id ?? "");
  useEffect(() => {
    const sync = () => setDone(read(dir, total));
    sync();
    window.addEventListener(EVT, sync);
    return () => window.removeEventListener(EVT, sync);
  }, [dir, total]);
  useEffect(() => {
    // 화면 위쪽(머리글 아래)을 지난 마지막 칸을 지금 보는 칸으로 켜요
    let raf = 0;
    const pick = () => {
      raf = 0;
      let id = items[0]?.id ?? "";
      for (const i of items) {
        const el = document.getElementById(i.id);
        if (el && el.getBoundingClientRect().top < 160) id = i.id;
      }
      setCur(id);
    };
    const onScroll = () => { if (!raf) raf = requestAnimationFrame(pick); };
    pick();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("hashchange", onScroll);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("hashchange", onScroll);
      if (raf) cancelAnimationFrame(raf);
    };
  }, [items]);
  const pct = total ? Math.round((done.length / total) * 100) : 0;
  return (
    <aside className="proj-rail" aria-label="진행">
      <div className="proj-rail-card">
        <b>내 진행</b>
        <div className="proj-bar" role="progressbar" aria-valuemin={0} aria-valuemax={total} aria-valuenow={done.length} aria-label="마친 단계">
          <i style={{ width: `${pct}%` }} />
        </div>
        <small>
          {total}단계 중 {done.length}단계 마쳤어요 · 이 브라우저에만 남아요
        </small>
        <details className="proj-nav" ref={nav} open>
          <summary>단계 목록</summary>
        <ol className="proj-toc">
          {items.map((i) => (
            <li key={i.id} className={[i.step && done.includes(i.step) ? "d" : "", cur === i.id ? "cur" : ""].join(" ").trim() || undefined}>
              <a href={`#${i.id}`} aria-current={cur === i.id ? "location" : undefined}>
                {i.label}
              </a>
            </li>
          ))}
        </ol>
        </details>
      </div>
    </aside>
  );
}
