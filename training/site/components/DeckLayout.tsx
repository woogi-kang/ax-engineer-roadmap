"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { ChevronDown, Download, Expand, ExternalLink } from "lucide-react";
import { Inline } from "./lesson/Inline";

type Props = {
  src: string;
  pdf: string;
  title: string;
  slides: { n: number; title: string; note?: string }[];
  /** 구성 표의 묶음. 목차는 묶음의 첫 쪽으로 가요 */
  parts: { name: string; from: number; to: number }[];
  /** 제목 바로 아래의 탭 줄. 슬라이드도 탭 하나예요. */
  tabs: React.ReactNode;
  children: React.ReactNode;
};

// 표지 제목을 클릭 전에도 읽을 수 있게 해요. 발표용 원본과 플레이어의 단계는 그대로 둬요.
function showCoverTitle(frame: HTMLIFrameElement | null) {
  const doc = frame?.contentDocument;
  if (!doc?.head || doc.getElementById("embedded-cover") || !doc.querySelector('#cover h1[data-build-in="slam order 1"]')) return;
  const style = doc.createElement("style");
  style.id = "embedded-cover";
  style.textContent = '#cover h1[data-build-in="slam order 1"].pending.slam { opacity: .86 !important; transform: scale(.96) !important; transform-origin: left; }';
  doc.head.appendChild(style);
}

export default function DeckLayout({ src, pdf, title, slides, parts, tabs, children }: Props) {
  const frame = useRef<HTMLIFrameElement>(null);
  const pending = useRef<number | null>(null);
  const [current, setCurrent] = useState(1);

  const go = useCallback((n: number, stay = false) => {
    const el = frame.current;
    if (!el?.contentWindow || !Number.isInteger(n) || n < 1 || n > slides.length) return;
    // 로딩 중에 고른 쪽도 플레이어가 준비되면 열어요.
    pending.current = n;
    try {
      // Pages may redirect a deck to its extensionless URL. Update only its fragment.
      const currentUrl = el.contentWindow.location;
      if (currentUrl.pathname === src || currentUrl.pathname === src.replace(/\.html$/, "")) {
        currentUrl.replace(currentUrl.pathname + currentUrl.search + "#" + n);
        pending.current = null;
      }
    } catch {
      el.src = src + "#" + n;
    }
    setCurrent(n);
    if (stay) return;
    // 슬라이드 탭이 닫혀 있으면 먼저 열어요. 덱은 탭이 처음 보일 때 받아요(loading="lazy").
    window.dispatchEvent(new CustomEvent("chapter-tab", { detail: "slides" }));
    requestAnimationFrame(() => requestAnimationFrame(() => {
      el.scrollIntoView({ block: "center" });
      el.focus({ preventScroll: true });
    }));
  }, [slides.length, src]);

  useEffect(() => {
    try { sessionStorage.setItem("slides-fs-tip", "1"); } catch { /* 저장소를 막은 브라우저 */ }
    showCoverTitle(frame.current);
    const fromHash = () => {
      const hit = /^#slide-(\d+)$/.exec(location.hash);
      if (hit) go(Number(hit[1]));
    };
    const jump = (event: Event) => go((event as CustomEvent<number>).detail);
    const fullscreen = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey || e.key.toLowerCase() !== "f") return;
      const target = e.target;
      if (target instanceof HTMLElement && (target.isContentEditable || target.matches("input, textarea, select"))) return;
      const el = frame.current;
      if (!document.fullscreenEnabled || !el || el.getBoundingClientRect().bottom <= 0) return;
      e.preventDefault();
      if (document.fullscreenElement) void document.exitFullscreen().catch(() => {});
      else void el.requestFullscreen().then(() => el.contentWindow?.focus()).catch(() => {});
    };
    // 덱 내부에서 장을 넘기면 replaceState로 쪽 번호를 바꿔 hashchange가 발생하지 않아요.
    const timer = window.setInterval(() => {
      if (document.hidden || pending.current !== null) return;
      try {
        const n = Number(frame.current?.contentWindow?.location.hash.slice(1));
        if (Number.isInteger(n) && n > 0 && n <= slides.length) setCurrent(n);
      } catch { /* 덱 밖으로 이동했을 때는 주소를 읽지 않아요. */ }
    }, 400);
    window.addEventListener("hashchange", fromHash);
    window.addEventListener("deck-go", jump);
    window.addEventListener("keydown", fullscreen);
    fromHash();
    return () => {
      window.clearInterval(timer);
      window.removeEventListener("hashchange", fromHash);
      window.removeEventListener("deck-go", jump);
      window.removeEventListener("keydown", fullscreen);
    };
  }, [go, slides.length]);

  return (
    <div className="chapter-reading" onClick={(event) => {
      if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      const link = event.target instanceof Element && event.target.closest<HTMLAnchorElement>('a[href^="#slide-"]');
      if (!link) return;
      event.preventDefault();
      history.replaceState(history.state, "", link.hash);
      go(Number(link.hash.slice("#slide-".length)));
    }}>
      {/* 플레이어의 "전체 화면(F)" 안내가 표지 제목을 가려서, 이미 본 것으로 적어 두고 아래에 단추를 둬요. */}
      <script dangerouslySetInnerHTML={{ __html: 'try{sessionStorage.setItem("slides-fs-tip","1")}catch(e){}' }} />
      {tabs}
      <div id="panel-slides" role="tabpanel" aria-labelledby="tab-slides" hidden>
        <div className="player slide-box" id="player">
          <iframe ref={frame} src={src} loading="lazy" title={title + " 슬라이드"} allow="fullscreen; clipboard-write" allowFullScreen
            onLoad={e => {
              showCoverTitle(e.currentTarget);
              if (pending.current !== null) go(pending.current);
            }} />
        </div>
        <div className="deck-nav">
          <button type="button" className="btn" disabled={current === 1} onClick={() => go(current - 1, true)}>이전</button>
          <span aria-live="polite">{current} / {slides.length}</span>
          <button type="button" className="btn pri" disabled={current === slides.length} onClick={() => go(current + 1, true)}>다음</button>
        </div>
        <div className="deck-actions">
          <button type="button" title="키보드에서는 F" onClick={() => {
            const el = frame.current;
            if (el?.requestFullscreen) void el.requestFullscreen().then(() => el.contentWindow?.focus()).catch(() => window.open(src, "_blank", "noopener"));
            else window.open(src, "_blank", "noopener");
          }}><Expand aria-hidden />크게 보기</button>
          <a href={src} target="_blank" rel="noopener"><ExternalLink aria-hidden />새 창</a>
          <a href={pdf} target="_blank" rel="noopener"><Download aria-hidden />PDF 받기</a>
        </div>
        {slides.some((s) => s.note) && (
          <details className="deck-notes" open>
            <summary>발표자 노트<ChevronDown aria-hidden /></summary>
            <p>{slides[current - 1]?.note || "이 쪽에는 노트가 없어요."}</p>
          </details>
        )}
        {parts.length > 0 && (
          <nav className="deck-toc" aria-label="슬라이드 목차">
            <h2>목차</h2>
            <ul className="rows">
              {parts.map((s) => {
                const on = current >= s.from && current <= s.to;
                return (
                  <li key={s.from}>
                    <a className="row" href={"#slide-" + s.from} data-n={s.from} aria-current={on || undefined}>
                      <span className="n">{s.from}</span>
                      <b><Inline>{s.name}</Inline></b>
                      {on && <span className="now">보는 중</span>}
                    </a>
                  </li>
                );
              })}
            </ul>
          </nav>
        )}
      </div>
      {children}
    </div>
  );
}
