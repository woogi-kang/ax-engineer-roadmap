"use client";
import { useEffect } from "react";

/** 주소의 # 뒤가 접힌 줄이거나 접힌 줄 안에 있으면 그 줄을 펼치고 그 자리로 가요. */
export default function HashFold() {
  useEffect(() => {
    const open = () => {
      const id = decodeURIComponent(location.hash.slice(1));
      const el = id ? document.getElementById(id) : null;
      if (!el) return;
      let box = el.closest("details");
      if (!box) return;
      for (; box; box = box.parentElement?.closest("details") ?? null) box.open = true;
      requestAnimationFrame(() => el.scrollIntoView({ block: "start" }));
    };
    open();
    addEventListener("hashchange", open);
    return () => removeEventListener("hashchange", open);
  }, []);
  return null;
}
