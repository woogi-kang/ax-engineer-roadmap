"use client";
import { useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { MENU, menuOf } from "@/lib/site";

/** 머리글 메뉴. 지금 화면이 속한 메뉴에 aria-current를 달아요. */
export default function TopMenu() {
  const path = usePathname() || "/";
  const cur = menuOf(path);
  // 이전 강의 목록에서 공유한 주소도 같은 위치로 연결해요.
  useEffect(() => {
    if (path !== "/") return;
    const follow = () => {
      if (/^#(extras|stage-\d+)$/.test(location.hash)) location.replace("/lectures/" + location.hash);
    };
    follow();
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, [path]);
  return (
    <>
      {MENU.map(([k, t, h]) => (
        <Link key={k} href={h} aria-current={k === cur ? (path === h ? "page" : "location") : undefined}>
          {k === "jobs" ? <>채용<span className="jobs-suffix">&nbsp;현황</span></> : t}
        </Link>
      ))}
    </>
  );
}
