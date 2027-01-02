"use client";
import { Fragment, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { inertBehind } from "@/lib/inert-behind";
import { BookA, Briefcase, ChartColumn, CodeXml, FolderOpen, Hand, House, Newspaper, Search, Workflow, type LucideIcon } from "lucide-react";

/** a는 제목, b는 요약에 나온 도구의 다른 이름(lib/search-alias.ts). 거기에 적힌 것처럼 찾아요 */
type Item = { t: string; s: string; h: string; k?: string; a?: string; b?: string };

/** 주소로 묶음과 아이콘을 정해요. 위에서부터 먼저 맞는 것을 써요. */
const GROUPS: [string, string, LucideIcon][] = [
  ["/roadmap/", "로드맵", Workflow],
  ["/ax/projects/", "AX 실무 과제", Briefcase],
  ["/ax/", "AX 엔지니어링", Workflow],
  ["/tips/", "실전 심화", Hand],
  ["/extras/", "실전 심화", Hand],
  ["/glossary/", "용어", BookA],
  ["/chapters/", "개발 기초", CodeXml],
  ["/lectures/", "개발 기초", CodeXml],
  ["/library/jobs/", "채용 현황", ChartColumn],
  ["/library/", "사례·자료", FolderOpen],
  ["/cases/", "사례·자료", FolderOpen],
  ["/updates/", "소식", Newspaper],
];
const groupOf = (h: string): [string, LucideIcon] => {
  const g = GROUPS.find(([p]) => h.startsWith(p));
  return g ? [g[1], g[2]] : ["바로 가기", House];
};

/** 제목에서 찾은 말을 표시해요 */
function Hit({ text, words }: { text: string; words: string[] }) {
  if (!words.length) return text;
  const parts = text.split(new RegExp(`(${words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "gi"));
  return parts.map((x, i) => (i % 2 ? <mark key={i}>{x}</mark> : x));
}

const norm = (s: string) => s.toLowerCase().replace(/\s+/g, " ");
const titleOf = (x: Item) => norm(x.a ? `${x.t} ${x.a}` : x.t);

/** 찾기 창. data-search가 붙은 버튼, / 키, Ctrl(⌘)+K로 열어요. 목록은 처음 열 때 /search.json에서 받아요. */
export default function SearchDialog() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [items, setItems] = useState<Item[] | null>(null);
  const [on, setOn] = useState(0);
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const unlock = useRef(() => {});
  const router = useRouter();

  const show = useCallback((initialQuery = "") => {
    setOpen(true);
    setQ(initialQuery);
    setOn(0);
    if (!items)
      fetch("/search.json")
        .then((r) => r.json())
        .then(setItems)
        .catch(() => setItems([]));
  }, [items]);

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const initial = params.get("q")?.trim();
    if (initial) show(initial);
  }, [show]);

  useEffect(() => {
    const click = (e: MouseEvent) => {
      if ((e.target as HTMLElement).closest("[data-search]")) {
        e.preventDefault();
        show();
      }
    };
    const key = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable;
      if ((e.key === "/" && !typing) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")) {
        e.preventDefault();
        show();
      }
    };
    addEventListener("click", click);
    addEventListener("keydown", key);
    return () => {
      removeEventListener("click", click);
      removeEventListener("keydown", key);
    };
  }, [show]);

  useEffect(() => {
    const box = dialog.current;
    if (!open || !box) return;
    const overflow = document.body.style.overflow;
    box.showModal();
    unlock.current = inertBehind(box);
    input.current?.focus();
    document.body.style.overflow = "hidden";
    return () => {
      unlock.current();
      box.close();
      document.body.style.overflow = overflow;
    };
  }, [open]);

  const words = useMemo(() => norm(q).trim().split(" ").filter(Boolean), [q]);
  const hits = useMemo(() => {
    if (!items) return [];
    if (!words.length) return items.filter((x) => ["/start/", "/roadmap/", "/lectures/", "/ax/", "/tips/", "/cases/", "/glossary/"].includes(x.h));
    const scored: [number, Item][] = [];
    for (const x of items) {
      const t = titleOf(x);
      const all = t + " " + norm(`${x.k ?? ""} ${x.s} ${x.b ?? ""}`);
      if (!words.every((w) => all.includes(w))) continue;
      scored.push([words.every((w) => t.includes(w)) ? (t.startsWith(words[0]) ? 0 : 1) : 2, x]);
    }
    const top = scored.sort((a, b) => a[0] - b[0]).slice(0, 40).map((x) => x[1]);
    // 제목에 있는 것은 같은 묶음끼리 모으고, 글 안에만 있는 것은 맨 끝에 한데 둬요
    const inTitle = top.filter((x) => words.every((w) => titleOf(x).includes(w)));
    const order = [...new Set(inTitle.map((x) => groupOf(x.h)[0]))];
    return [...order.flatMap((g) => inTitle.filter((x) => groupOf(x.h)[0] === g)), ...top.filter((x) => !inTitle.includes(x))];
  }, [items, words]);

  useEffect(() => {
    list.current?.querySelector(".on")?.scrollIntoView({ block: "nearest" });
  }, [on]);

  if (!open) return null;
  const dismiss = () => {
    unlock.current(); // 먼저 풀어야 열기 전에 있던 단추로 초점이 돌아가요
    dialog.current?.close();
    setOpen(false);
    if (document.activeElement === document.body)
      [...document.querySelectorAll<HTMLElement>("[data-search]")].find((x) => x.offsetParent || x.getClientRects().length)?.focus({ preventScroll: true });
  };
  const go = (h: string) => {
    setOpen(false);
    router.push(h);
  };
  return (
    <dialog ref={dialog} className="dlg" aria-label="찾기" onCancel={dismiss}
      onMouseDown={(e) => e.target === e.currentTarget && dismiss()}
      onKeyDown={(e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          dismiss();
        }
      }}>
      <div className="dlg-box">
        <div className="dlg-in">
          <Search aria-hidden="true" />
          <input
            ref={input}
            type="search"
            value={q}
            placeholder="주제, 챕터, 명령어, 사례, 용어 찾기"
            aria-label="찾을 말"
            aria-controls="dlg-list"
            onChange={(e) => {
              setQ(e.target.value);
              setOn(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "ArrowDown") {
                e.preventDefault();
                setOn((n) => Math.min(n + 1, hits.length - 1));
              } else if (e.key === "ArrowUp") {
                e.preventDefault();
                setOn((n) => Math.max(n - 1, 0));
              } else if (e.key === "Enter" && hits[on]) go(hits[on].h);
            }}
          />
          <button type="button" className="dlg-x" tabIndex={-1} onClick={dismiss}>닫기</button>
        </div>
        <p className="sr-only" role="status">{q && items ? `${hits.length}개 찾았어요` : ""}</p>
        <div className="dlg-list" id="dlg-list" ref={list} role="listbox">
          {!items && <p className="dlg-empty">목록을 불러오고 있어요</p>}
          {items && !hits.length && <p className="dlg-empty">찾는 내용이 없어요. 다른 말로 찾아 보세요.</p>}
          {hits.map((x, j) => {
            const [group, Icon] = groupOf(x.h);
            const headOf = (y: Item) => (!words.length ? "자주 찾는 곳" : words.every((w) => titleOf(y).includes(w)) ? groupOf(y.h)[0] : "글 안에 나와요");
            const head = j === 0 || headOf(hits[j - 1]) !== headOf(x) ? headOf(x) : "";
            return (
              <Fragment key={x.h + j}>
                {head && <p className="dlg-group">{head}</p>}
                <a
                  href={x.h}
                  role="option"
                  aria-selected={j === on}
                  className={j === on ? "dlg-item on" : "dlg-item"}
                  onMouseEnter={() => setOn(j)}
                  onClick={(e) => {
                    e.preventDefault();
                    go(x.h);
                  }}
                >
                  <Icon aria-hidden="true" />
                  <span>
                    <b><Hit text={x.t} words={words} /></b>
                    <small>{group === "용어" && x.k ? x.k : x.s}</small>
                  </span>
                  {j === on && <kbd>Enter</kbd>}
                </a>
              </Fragment>
            );
          })}
        </div>
        <p className="dlg-tip">위아래 화살표로 고르고 Enter로 열어요</p>
      </div>
    </dialog>
  );
}
