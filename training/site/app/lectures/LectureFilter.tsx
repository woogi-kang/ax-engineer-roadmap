"use client";
import { useEffect, useState } from "react";
import { subjects, type Subject } from "@/lib/catalog";
import { LEVELS } from "@/lib/meta";

type Filter = { subject: Subject; level: string; search: string };
const defaults: Filter = { subject: "all", level: "all", search: "" };

// 기존 ?track=web 링크는 HTML·CSS와 JavaScript를 모두 보여 줘요.
export function useLectureFilter() {
  const [filter, setFilter] = useState(defaults);
  useEffect(() => {
    function read() {
      const q = new URLSearchParams(location.search);
      const track = q.get("track");
      const subject = track === "web" ? "web" : subjects.find((s) => s.key === track)?.key ?? "all";
      const level = Object.values(LEVELS).map(String).find((v) => v === q.get("level")) ?? "all";
      setFilter({ subject, level, search: q.get("q") ?? "" });
    }
    read();
    window.addEventListener("popstate", read);
    return () => window.removeEventListener("popstate", read);
  }, []);

  function apply(changes: Partial<Filter>) {
    const next = { ...filter, ...changes };
    setFilter(next);
    const url = new URL(location.href);
    for (const [key, value] of [["track", next.subject], ["level", next.level], ["q", next.search]] as const) {
      if (key === "q" ? !value : value === "all") url.searchParams.delete(key);
      else url.searchParams.set(key, value);
    }
    history.replaceState(history.state, "", url);
  }
  const on = filter.subject !== "all" || filter.level !== "all" || filter.search.trim() !== "";
  return { ...filter, on, apply, reset: () => apply(defaults) };
}
