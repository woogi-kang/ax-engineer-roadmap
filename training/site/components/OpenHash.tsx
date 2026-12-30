"use client";
import { useEffect } from "react";

/** 주소 뒤 #이름이 접힌 줄 안을 가리키면 그 줄을 펼치고 그 자리로 가요. */
export default function OpenHash() {
  useEffect(() => {
    const go = () => {
      const id = decodeURIComponent(location.hash.slice(1));
      const el = id && document.getElementById(id);
      const box = el && el.closest("details");
      if (!el || !box || box.open) return;
      box.open = true;
      el.scrollIntoView();
    };
    go();
    addEventListener("hashchange", go);
    return () => removeEventListener("hashchange", go);
  }, []);
  return null;
}
