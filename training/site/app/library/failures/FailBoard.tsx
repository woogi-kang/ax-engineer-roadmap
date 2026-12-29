"use client";
import { useEffect, useRef, useState } from "react";
import { ChevronDown, ChevronRight, Search } from "lucide-react";

type Item = { id: string; out: string[]; home: string; causes: string[]; q: string; row: React.ReactNode };
type Cause = { code: string; t: string; n: number };
type Opt = { value: string; label: string };

/** 왼쪽 막대(멈춘 원인)를 누르면 오른쪽에 그 원인의 사례만 보여요. 고른 값은 주소 뒤 ?키=값에 남아요. */
export default function FailBoard({ items, causes, outs, shown = 9 }: { items: Item[]; causes: Cause[]; outs: Opt[]; shown?: number }) {
  const first = causes[0].code;
  const [cause, setCause] = useState(first);
  const [out, setOut] = useState("all");
  const [home, setHome] = useState("all");
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const ready = useRef(false);

  useEffect(() => {
    ready.current = false;
    const sp = new URLSearchParams(location.search);
    const has = (k: string, list: string[]) => (list.includes(sp.get(k) ?? "") ? sp.get(k)! : "all");
    const o = has("out", outs.map((x) => x.value));
    const h = has("home", ["kr", "abroad"]);
    const c = has("cause", causes.map((x) => x.code));
    const w = sp.get("q") ?? "";
    setOut(o);
    setHome(h);
    setQ(w);
    setOpen(o !== "all" || h !== "all" || w !== "");
    setCause(c !== "all" ? c : sp.get("cause") === "all" || o !== "all" || h !== "all" || w ? "all" : first);
  }, [causes, outs, first]);

  useEffect(() => {
    if (!ready.current) {
      ready.current = true;
      return;
    }
    const u = new URL(location.href);
    const extra = out !== "all" || home !== "all" || q.trim();
    for (const [k, v] of [["out", out], ["home", home], ["q", q.trim() || "all"]]) {
      if (v === "all") u.searchParams.delete(k);
      else u.searchParams.set(k, v);
    }
    // 처음 화면은 첫 원인을 골라 둔 상태라서 주소에 적지 않아요
    if ((cause === first && !extra) || (cause === "all" && extra)) u.searchParams.delete("cause");
    else u.searchParams.set("cause", cause);
    history.replaceState(history.state, "", u);
  }, [cause, out, home, q, first]);

  const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const rest = (x: Item) => (out === "all" || x.out.includes(out)) && (home === "all" || x.home === home) && words.every((w) => x.q.toLowerCase().includes(w));
  const ok = (x: Item) => rest(x) && (cause === "all" || x.causes.includes(cause));
  const n = items.filter(ok).length;
  const max = causes[0].n;
  const few = causes.length - shown;
  // 처음 골라 둔 원인 그대로 다른 조건을 고르면 전체에서 찾아요
  const widen = () => cause === first && out === "all" && home === "all" && !q.trim() && setCause("all");
  const reset = () => {
    setCause("all");
    setOut("all");
    setHome("all");
    setQ("");
  };
  const name = causes.find((c) => c.code === cause)?.t;

  return (
    <div className="lb-two">
      <section aria-labelledby="why-h">
        <div className="sh">
          <h2 id="why-h">왜 멈췄을까요?</h2>
          <button type="button" className="lf-more" aria-expanded={open} onClick={() => setOpen(!open)}>
            자세히 고르기
            <ChevronDown aria-hidden="true" />
          </button>
        </div>
        <div className="lf-deep" hidden={!open}>
          <label className="search-in">
            <Search aria-hidden="true" />
            <input
              type="search"
              value={q}
              onChange={(e) => {
                widen();
                setQ(e.target.value);
              }}
              placeholder="회사나 업무로 찾기"
              aria-label="회사나 업무로 찾기"
            />
          </label>
          <select className="sel" aria-label="원인" value={cause} onChange={(e) => setCause(e.target.value)}>
            <option value="all">원인 전체</option>
            {causes.map((c) => (
              <option key={c.code} value={c.code}>
                {c.t}
              </option>
            ))}
          </select>
          <select
            className="sel"
            aria-label="결과"
            value={out}
            onChange={(e) => {
              widen();
              setOut(e.target.value);
            }}
          >
            <option value="all">결과 전체</option>
            {outs.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          <select
            className="sel"
            aria-label="국내와 해외"
            value={home}
            onChange={(e) => {
              widen();
              setHome(e.target.value);
            }}
          >
            <option value="all">국내와 해외 전체</option>
            <option value="kr">국내</option>
            <option value="abroad">해외</option>
          </select>
        </div>
        <ul className="lb-bars">
          {causes.slice(0, shown).map((c) => (
            <li key={c.code}>
              <button type="button" className="lb-bar" aria-pressed={cause === c.code} data-dim={cause !== "all" && cause !== c.code ? "" : undefined} onClick={() => setCause(cause === c.code ? "all" : c.code)}>
                <span>{c.t}</span>
                <i>
                  <i style={{ width: `${((c.n / max) * 100).toFixed(1)}%` }} />
                </i>
                <b>{items.filter((x) => rest(x) && x.causes.includes(c.code)).length}</b>
              </button>
            </li>
          ))}
        </ul>
        <p className="lb-hint">
          나머지 {["", "한", "두", "세", "네", "다섯", "여섯"][few] ?? few} 원인은 한 건씩이에요. 막대를 누르면 그 원인만 보이고, 한 사례에 원인이 여럿일 수 있어요.
        </p>
      </section>
      <section aria-labelledby="fail-h">
        <h2 id="fail-h" aria-live="polite">
          {name ?? "실패 사례"} {n}건
        </h2>
        <ul className="rows" id="fail-list">
          {items.map((x) => (
            <li key={x.id} id={x.id} data-item="" hidden={!ok(x)}>
              {x.row}
            </li>
          ))}
        </ul>
        {!n && <p className="lb-hint">맞는 사례가 없어요.</p>}
        {(cause !== "all" || n < items.length) && (
          <button type="button" className="lb-more" onClick={reset}>
            {items.length}건 모두 보기
            <ChevronRight aria-hidden="true" />
          </button>
        )}
      </section>
    </div>
  );
}
