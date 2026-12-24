"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { Search } from "lucide-react";

export type LibOpt = { value: string; label: string; icon?: React.ReactNode };
export type LibGroup = {
  /** 주소 뒤 ?키=값의 키이자, 칸의 data-키 이름 */
  key: string;
  label: string;
  options: LibOpt[];
  /** chips: 칩 줄, select: 고르기 상자(값이 많을 때), toggle: 켜고 끄는 칩 하나(options 첫 값), fold: 접어 두는 고르기 상자 */
  kind?: "chips" | "select" | "toggle" | "fold";
};

/**
 * 사례·자료 화면의 거르기 줄(DESIGN.md 4절 .filters). 찾기 칸 → 칩 → 고르기 상자 → 결과 개수 순서로 한 줄에 둬요.
 * 묶음 여러 개와 찾기 칸을 같이 써요(모두 맞는 칸만 보여요).
 * target 안의 칸에는 data-<키>="값 값"과 찾을 글자 data-q를 달아요.
 * 고른 값은 주소 뒤 ?키=값에 남아서 링크로 나눌 수 있어요.
 */
export default function LibFilter({ target, groups, search, unit = "개" }: { target: string; groups: LibGroup[]; search?: string; unit?: string }) {
  const empty = useMemo(() => Object.fromEntries(groups.map((g) => [g.key, "all"])), [groups]);
  const [foldOpen, setFoldOpen] = useState(false);
  const [v, setV] = useState<Record<string, string>>(empty);
  const [q, setQ] = useState("");
  const [shown, setShown] = useState<number | null>(null);
  const [total, setTotal] = useState(0);
  const initialized = useRef(false);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    initialized.current = false;
    const sp = new URLSearchParams(location.search);
    const next: Record<string, string> = {};
    for (const g of groups) {
      const x = sp.get(g.key);
      next[g.key] = x && g.options.some((o) => o.value === x) ? x : "all";
    }
    setV(next);
    setQ(sp.get("q") ?? "");
  }, [groups]);

  useEffect(() => {
    if (!initialized.current) {
      initialized.current = true;
      return;
    }
    const box = document.querySelector(target);
    if (!box) return;
    const items = box.querySelectorAll<HTMLElement>("[data-item]");
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    const on = new Set<string>();
    items.forEach((el) => {
      const ok =
        groups.every((g) => v[g.key] === "all" || (el.dataset[g.key] ?? "").split(" ").includes(v[g.key])) &&
        words.every((w) => (el.dataset.q ?? el.textContent ?? "").toLowerCase().includes(w));
      el.hidden = !ok;
      if (ok) {
        n++;
        el.querySelectorAll("a").forEach((a) => on.add(a.pathname));
      }
    });
    // 위쪽 그림에도 고른 조건을 표시해요. 막대는 고른 것만, 네모는 목록에 남은 사례만 진하게 보여요.
    document.querySelectorAll<HTMLElement>("[data-filter-key][data-filter-value]").forEach((el) => {
      const cur = v[el.dataset.filterKey!];
      if (cur === undefined) return;
      el.toggleAttribute("data-dim", cur !== "all" && cur !== el.dataset.filterValue);
      const own = el.dataset.filterKey!;
      const bar = el.querySelector<HTMLElement>(".lb-track i");
      const num = el.querySelector(":scope > b");
      if (bar && num) {
        const c = [...items].filter((it) => groups.every((g) => (g.key === own ? el.dataset.filterValue! : v[g.key]) === "all" || (it.dataset[g.key] ?? "").split(" ").includes(g.key === own ? el.dataset.filterValue! : v[g.key]))).length;
        el.dataset.full ??= `${parseInt(num.textContent ?? "1", 10)}/${bar.style.width}`;
        const [full, width] = el.dataset.full.split("/");
        bar.style.width = `${(parseFloat(width) * c) / Number(full)}%`;
        num.textContent = `${c}개`;
      }
      if (cur === el.dataset.filterValue) el.setAttribute("aria-current", "true");
      else el.removeAttribute("aria-current");
    });
    document.querySelectorAll<HTMLAnchorElement>("a[data-mirror]").forEach((a) => a.toggleAttribute("data-dim", !on.has(a.pathname)));
    setShown(n);
    setTotal(items.length);
    box.setAttribute("data-shown", String(n));
    const u = new URL(location.href);
    for (const g of groups) {
      if (v[g.key] === "all") u.searchParams.delete(g.key);
      else u.searchParams.set(g.key, v[g.key]);
    }
    if (q.trim()) u.searchParams.set("q", q.trim());
    else u.searchParams.delete("q");
    history.replaceState(history.state, "", u);
  }, [v, q, target, groups]);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      const el = (e.target as HTMLElement).closest<HTMLElement>("[data-filter-key][data-filter-value]");
      if (!el) return;
      const k = el.dataset.filterKey;
      const val = el.dataset.filterValue;
      if (!k || !val) return;
      const group = groups.find((g) => g.key === k);
      if (!group || !group.options.some((o) => o.value === val)) return;
      e.preventDefault();
      setV((o) => ({ ...o, [k]: val }));
      box.current?.scrollIntoView({ behavior: "smooth", block: "start" });
      box.current?.querySelector<HTMLElement>(".count")?.focus({ preventScroll: true });
    };
    document.addEventListener("click", onClick);
    return () => document.removeEventListener("click", onClick);
  }, [groups, target]);

  const set = (k: string, x: string) => setV((o) => ({ ...o, [k]: x }));
  const dirty = q.trim() !== "" || groups.some((g) => v[g.key] !== "all");
  const of = (k: LibGroup["kind"]) => groups.filter((g) => (g.kind ?? "chips") === k);

  const pick = (g: LibGroup) => (
    <select key={g.key} className="sel" aria-label={g.label} value={v[g.key]} onChange={(e) => set(g.key, e.target.value)} data-on={v[g.key] !== "all" ? "" : undefined}>
      <option value="all">{g.label} 전체</option>
      {g.options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>
  );

  return (
    <div className="filters lf" ref={box}>
      {search && (
        <label className="search-in">
          <Search aria-hidden="true" />
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder={search} aria-label={search} />
        </label>
      )}
      {of("chips").map((g) => (
        <div key={g.key} className="fchips" role="group" aria-label={g.label}>
          <button type="button" aria-pressed={v[g.key] === "all"} onClick={() => set(g.key, "all")}>
            전체
          </button>
          {g.options.map((o) => (
            <button key={o.value} type="button" aria-pressed={v[g.key] === o.value} onClick={() => set(g.key, o.value)}>
              {o.icon}
              {o.label}
            </button>
          ))}
        </div>
      ))}
      {of("toggle").map((g) => {
        const o = g.options[0];
        const on = v[g.key] === o.value;
        return (
          <div key={g.key} className="fchips" role="group" aria-label={g.label}>
            <button type="button" aria-pressed={on} onClick={() => set(g.key, on ? "all" : o.value)}>
              {o.icon}
              {o.label}
            </button>
          </div>
        );
      })}
      {of("select").map(pick)}
      {of("fold").length > 0 && (
        <details className="lf-fold" open={foldOpen || of("fold").some((g) => v[g.key] !== "all")} onToggle={(e) => setFoldOpen(e.currentTarget.open)}>
          <summary>자세히 고르기</summary>
          <div>{of("fold").map(pick)}</div>
        </details>
      )}
      <span className="count" aria-live="polite" tabIndex={-1}>
        {shown !== null && (shown === total ? `${total}${unit}` : `${total}${unit} 중 ${shown}${unit}`)}
        {shown === 0 && " · 맞는 사례가 없어요"}
        {dirty && (
          <button
            type="button"
            className="lf-x"
            onClick={() => {
              setV(empty);
              setQ("");
            }}
          >
            조건 지우기
          </button>
        )}
      </span>
    </div>
  );
}
