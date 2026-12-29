"use client";
import { useEffect, useState } from "react";
import "./parts.css";

/** 오른쪽의 "이 글의 차례". 절 이름을 받아서 늘어놓고, 읽는 자리를 파랗게 표시해요. */
export default function PageToc({ items }: { items: { id: string; text: string }[] }) {
  const [on, setOn] = useState(items[0]?.id);
  useEffect(() => {
    let frame = 0;
    const mark = () => {
      let id = items[0]?.id;
      for (const x of items) if ((document.getElementById(x.id)?.getBoundingClientRect().top ?? Infinity) < 160) id = x.id;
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
  if (items.length < 2) return null;
  return (
    <nav className="ptoc" aria-label="이 글의 차례">
      <b>이 글의 차례</b>
      {items.map((x) => (
        <a key={x.id} href={`#${x.id}`} aria-current={x.id === on ? "true" : undefined}>{x.text}</a>
      ))}
    </nav>
  );
}
