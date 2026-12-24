"use client";

import { tabKeys } from "@/lib/tab-keys";
import { useEffect, useState } from "react";
import "./chapter-tabs.css";

export type ChapterTab = {
  id: string;
  label: string;
  hash: string;
  count?: number;
  matchHashes: string[];
};

/** 슬라이드 아래 탭 버튼별로 수업 영역(#panel-*)을 전환해 보여 줘요.
 *  해시(#practice, #quiz 등)로 들어오거나 본문 앵커를 누르면 해당 탭이 자동으로 열려요. */
export default function ChapterTabs({ tabs }: { tabs: ChapterTab[] }) {
  const [active, setActive] = useState(tabs[0]?.id ?? "lesson");
  const [showAll, setShowAll] = useState(false);

  const findTabForHash = (rawHash: string) => {
    const h = decodeURIComponent(rawHash.replace(/^#/, ""));
    if (!h) return null;
    for (const tab of tabs) {
      if (tab.matchHashes.includes(h)) return tab.id;
    }
    const target = document.getElementById(h);
    if (!target) return null;
    const panel = target.closest("[id^='panel-']");
    if (panel) {
      const id = panel.id.replace(/^panel-/, "");
      if (tabs.some((t) => t.id === id)) return id;
    }
    return null;
  };

  useEffect(() => {
    const syncFromHash = () => {
      const matched = findTabForHash(window.location.hash);
      if (matched) {
        setShowAll(false);
        setActive(matched);
      }
    };
    syncFromHash();
    window.addEventListener("hashchange", syncFromHash);
    return () => window.removeEventListener("hashchange", syncFromHash);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tabs]);

  useEffect(() => {
    for (const tab of tabs) {
      const el = document.getElementById(`panel-${tab.id}`);
      if (!el) continue;
      el.hidden = !showAll && tab.id !== active;
    }
  }, [active, showAll, tabs]);

  const select = (tab: ChapterTab) => {
    setShowAll(false);
    setActive(tab.id);
    if (typeof window !== "undefined") {
      history.replaceState(null, "", `#${tab.hash}`);
      // 읽던 자리가 탭 줄보다 아래면 새 영역의 처음이 보이게 올려요
      requestAnimationFrame(() => {
        const bar = document.getElementById("study");
        const panel = document.getElementById(`panel-${tab.id}`);
        if (!bar || !panel) return;
        const over = panel.getBoundingClientRect().top - bar.getBoundingClientRect().bottom;
        if (over < 0) window.scrollBy({ top: over - 16, behavior: "instant" });
      });
    }
  };

  return (
    <nav id="study" className="tabs lesson-links" role="tablist" onKeyDown={tabKeys} aria-label="수업 영역 선택">
      {tabs.map((tab) => {
        const selected = !showAll && active === tab.id;
        return (
          <button
            key={tab.id}
            type="button"
            role="tab"
            id={`tab-${tab.id}`}
            aria-selected={selected}
            aria-controls={`panel-${tab.id}`}
            className="lesson-tab"
            onClick={() => select(tab)}
          >
            <span>{tab.label}</span>
            {typeof tab.count === "number" && <small className="lesson-tab-n">{tab.count}</small>}
          </button>
        );
      })}
      <button
        type="button"
        className="lesson-tab lesson-tab-all"
        aria-pressed={showAll}
        onClick={() => setShowAll((v) => !v)}
      >
        {showAll ? "탭으로 보기" : "전체 펼치기"}
      </button>
    </nav>
  );
}
