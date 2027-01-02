"use client";
import { useEffect, useState } from "react";

/** 템플릿 화면 오른쪽의 "이 글의 차례". 읽는 자리를 파랗게 표시해요. */
export default function LibToc({ items }: { items: { id: string; t: string }[] }) {
  const [on, setOn] = useState(items[0]?.id ?? "");
  useEffect(() => {
    let frame = 0;
    const mark = () => {
      let id = items[0]?.id ?? "";
      for (const x of items) if ((document.getElementById(x.id)?.getBoundingClientRect().top ?? 1e9) < 160) id = x.id;
      setOn(id);
    };
    const scroll = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(mark);
    };
    mark();
    addEventListener("scroll", scroll, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      removeEventListener("scroll", scroll);
    };
  }, [items]);
  return (
    <nav className="lb-toc" aria-label="이 글의 차례">
      <b>이 글의 차례</b>
      {items.map((x) => (
        <a key={x.id} href={`#${encodeURIComponent(x.id)}`} aria-current={x.id === on ? "true" : undefined}>
          {x.t}
        </a>
      ))}
    </nav>
  );
}
