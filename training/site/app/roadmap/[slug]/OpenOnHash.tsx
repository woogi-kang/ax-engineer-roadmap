"use client";
import { useEffect } from "react";
import { usePathname } from "next/navigation";

/** 절 번호와 원문 제목으로 연결한 링크 모두 같은 절을 펼쳐요. */
export default function OpenOnHash() {
  const path = usePathname();
  useEffect(() => {
    const row = document.querySelector<HTMLElement>(".tpc .sibs");
    const current = row?.querySelector<HTMLElement>("a[aria-current]");
    if (!row || !current) return;
    // 가로로 긴 주제 목록만 옮기고 본문과 해시 위치는 유지해요.
    const reveal = () => {
      const box = row.getBoundingClientRect();
      const link = current.getBoundingClientRect();
      if (link.left < box.left || link.right > box.right)
        row.scrollLeft += link.left - box.left - Math.max(0, (box.width - link.width) / 2);
    };
    const observer = new ResizeObserver(reveal);
    observer.observe(row);
    observer.observe(current);
    return () => observer.disconnect();
  }, [path]);

  useEffect(() => {
    const open = () => {
      if (!location.hash) return;
      let id: string;
      try {
        id = decodeURIComponent(location.hash.slice(1));
      } catch {
        return;
      }
      const target = document.getElementById(id);
      const section = target?.closest("details");
      if (!section) return;
      section.open = true;
      const start = target?.tagName === "SUMMARY" ? section : target;
      start?.scrollIntoView({ block: "start" });
    };
    open();
    window.addEventListener("hashchange", open);
    return () => window.removeEventListener("hashchange", open);
  }, []);
  return null;
}
