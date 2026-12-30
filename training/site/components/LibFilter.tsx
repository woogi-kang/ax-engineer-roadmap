"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { ChevronDown, Search } from "lucide-react";

export type LibOpt = { value: string; label: string };
export type LibGroup = {
  /** 주소 뒤 ?키=값의 키이자, 칸의 data-키 이름 */
  key: string;
  label: string;
  options: LibOpt[];
  /** chips: 단추 줄, fold: "자세히 고르기"에 접어 두는 고르기 상자, toggle: 안내 줄 오른쪽의 켜고 끄는 단추(options 첫 값) */
  kind?: "chips" | "fold" | "toggle";
};

/**
 * 사례·자료 목록의 거르기. 단추 줄 끝의 "자세히 고르기"를 펼치면 찾기 칸과 고르기 상자가 나와요.
 * 묶음 여러 개와 찾기 칸을 같이 써요(모두 맞는 칸만 보여요).
 * target 안의 칸에는 data-<키>="값 값"과 찾을 글자 data-q를 달아요.
 * 고른 값은 주소 뒤 ?키=값에 남아서 링크로 나눌 수 있어요.
 */
export default function LibFilter({ target, groups, search, note, unit = "건" }: { target: string; groups: LibGroup[]; search?: string; note?: string; unit?: string }) {
  const empty = useMemo(() => Object.fromEntries(groups.map((g) => [g.key, "all"])), [groups]);
  const [open, setOpen] = useState(false);
  const [v, setV] = useState<Record<string, string>>(empty);
  const [q, setQ] = useState("");
  const [shown, setShown] = useState<number | null>(null);
  const [total, setTotal] = useState(0);
  const initialized = useRef(false);
  const of = (k: LibGroup["kind"]) => groups.filter((g) => (g.kind ?? "chips") === k);
  const chipKeys = of("chips").map((g) => g.key);

  useEffect(() => {
    initialized.current = false;
    const sp = new URLSearchParams(location.search);
    const next: Record<string, string> = {};
    for (const g of groups) {
      const x = sp.get(g.key);
      if (next[g.key] && next[g.key] !== "all") continue;
      next[g.key] = x && g.options.some((o) => o.value === x) ? x : "all";
    }
    setV(next);
    setQ(sp.get("q") ?? "");
    if (sp.get("q") || groups.some((g) => g.kind === "fold" && next[g.key] !== "all" && !groups.some((c) => (c.kind ?? "chips") === "chips" && c.key === g.key))) setOpen(true);
  }, [groups]);

  const dirty = q.trim() !== "" || groups.some((g) => v[g.key] !== "all");

  useEffect(() => {
    if (!initialized.current) {
      initialized.current = true;
      return;
    }
    const box = document.querySelector<HTMLElement>(target);
    if (!box) return;
    const items = box.querySelectorAll<HTMLElement>("[data-item]");
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    items.forEach((el) => {
      const ok =
        groups.every((g) => v[g.key] === "all" || (el.dataset[g.key] ?? "").split(" ").includes(v[g.key])) &&
        words.every((w) => (el.dataset.q ?? el.textContent ?? "").toLowerCase().includes(w));
      el.hidden = !ok;
      if (ok) n++;
    });
    // 조건을 고르면 "더 보기"로 접어 둔 줄까지 모두 살펴요.
    box.toggleAttribute("data-dirty", dirty);
    box.setAttribute("data-shown", String(n));
    setShown(n);
    setTotal(items.length);
    const u = new URL(location.href);
    for (const g of groups) {
      if (v[g.key] === "all") u.searchParams.delete(g.key);
      else u.searchParams.set(g.key, v[g.key]);
    }
    if (q.trim()) u.searchParams.set("q", q.trim());
    else u.searchParams.delete("q");
    history.replaceState(history.state, "", u);
  }, [v, q, target, groups, dirty]);

  const set = (k: string, x: string) => setV((o) => ({ ...o, [k]: x }));
  const deep = of("fold").length > 0 || !!search;

  return (
    <div className="lf">
      <div className="lf-top">
        {of("chips").map((g) => (
          <div key={g.key} className="fchips" role="group" aria-label={g.label}>
            <button type="button" aria-pressed={v[g.key] === "all"} onClick={() => set(g.key, "all")}>
              전체
            </button>
            {g.options.map((o) => (
              <button key={o.value} type="button" aria-pressed={v[g.key] === o.value} onClick={() => set(g.key, o.value)}>
                {o.label}
              </button>
            ))}
          </div>
        ))}
        {deep && (
          <button type="button" className="lf-more" aria-expanded={open} onClick={() => setOpen(!open)}>
            자세히 고르기
            <ChevronDown aria-hidden="true" />
          </button>
        )}
      </div>
      {deep && (
        <div className="lf-deep" hidden={!open}>
          {search && (
            <label className="search-in">
              <Search aria-hidden="true" />
              <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder={search} aria-label={search} />
            </label>
          )}
          {of("fold").map((g) => (
            <select key={g.key + g.label} className="sel" aria-label={g.label} value={v[g.key]} onChange={(e) => set(g.key, e.target.value)}>
              <option value="all">{g.label} 전체</option>
              {g.options.map((o) => (
                <option key={o.value} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          ))}
        </div>
      )}
      {(note || of("toggle").length > 0) && (
        <div className="lf-note">
          <span>{note}</span>
          {of("toggle").map((g) => {
            const o = g.options[0];
            const on = v[g.key] === o.value;
            return (
              <button key={g.key} type="button" className="lf-x" aria-pressed={on} onClick={() => set(g.key, on ? "all" : o.value)}>
                {on ? "모두 보기" : o.label}
              </button>
            );
          })}
        </div>
      )}
      <p className={dirty ? "lf-count" : "sr-only"} role="status">
        {shown !== null && `${total}${unit} 가운데 ${shown}${unit}`}
        {shown === 0 && ". 맞는 사례가 없어요."}
        {dirty && chipKeys.length > 0 && (q.trim() || groups.some((g) => v[g.key] !== "all")) && (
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
      </p>
    </div>
  );
}
