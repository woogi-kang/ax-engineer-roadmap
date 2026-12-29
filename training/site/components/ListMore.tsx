"use client";
import { useEffect, useState } from "react";

/** 처음에는 앞의 몇 건만 보이는 목록의 "더 보기". 숨긴 줄은 목록의 data-rest로 CSS가 감춰요. */
export default function ListMore({ target, rest }: { target: string; rest: number }) {
  const [open, setOpen] = useState(false);
  useEffect(() => {
    const box = document.querySelector<HTMLElement>(target);
    if (!box) return;
    // 숨긴 줄을 가리키는 주소(#번호)로 오면 바로 펼쳐요
    const id = decodeURIComponent(location.hash.slice(1));
    const el = id && document.getElementById(id);
    if (el && box.contains(el) && el.matches("[data-late]")) {
      setOpen(true);
      requestAnimationFrame(() => el.scrollIntoView());
    }
  }, [target]);
  useEffect(() => {
    document.querySelector<HTMLElement>(target)?.toggleAttribute("data-all", open);
  }, [open, target]);
  if (open) return null;
  return (
    <button
      type="button"
      className="btn lb-b48 lb-list-more"
      onClick={() => {
        setOpen(true);
        requestAnimationFrame(() => document.querySelector<HTMLElement>(`${target} [data-late] a`)?.focus({ preventScroll: true }));
      }}
    >
      {rest}건 더 보기
    </button>
  );
}
