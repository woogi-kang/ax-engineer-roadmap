"use client";
import { useEffect } from "react";

/** 절 번호와 원문 제목으로 연결한 링크 모두 같은 절을 펼쳐요. */
export default function OpenOnHash() {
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
