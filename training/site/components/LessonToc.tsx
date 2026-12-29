"use client";
import { useEffect, useState } from "react";

type Item = { id: string; text: string; sub: boolean };
// 탭이 없는 글(실전 심화)은 .rd-doc 안의 제목을 모아요
const SHOWN = ":is(.chapter-reading [role='tabpanel']:not([hidden]), .rd-doc)";

/** 실습 제목은 번호 칸(.step-n)과 글이 붙어 있어서 "1. 제목"으로 떼어 적어요. */
const label = (h: HTMLElement) => {
  const no = h.querySelector(".step-n")?.textContent ?? "";
  const text = (h.textContent ?? "").trim();
  return no && text.startsWith(no) ? `${no}. ${text.slice(no.length).trim()}` : text;
};

/** 넓은 화면 오른쪽의 "이 글의 차례". 지금 열린 탭의 제목을 모으고, 읽는 자리를 파랗게 표시해요. */
export default function LessonToc() {
  const [items, setItems] = useState<Item[]>([]);
  const [on, setOn] = useState("");

  useEffect(() => {
    const collect = () => {
      const heads = [...document.querySelectorAll<HTMLElement>(`${SHOWN} :is(h2, h3)[id]`)]
        // 접힌 칸 안의 제목과 화면에서 숨긴 제목은 빼요
        .filter((h) => !h.closest("details:not([open])") && !h.matches(".lesson-hide"));
      // 맨 끝의 "이어서 볼 것"만 큰 제목이면 나머지를 들여 쓰지 않아요
      const mixed = heads.slice(0, -1).some((h) => h.tagName === "H2");
      setItems(heads.map((h) => ({ id: h.id, text: label(h), sub: mixed && h.tagName === "H3" })));
    };
    const mark = () => {
      const heads = [...document.querySelectorAll<HTMLElement>(`${SHOWN} :is(h2, h3)[id]`)].filter((h) => h.offsetParent && !h.matches(".lesson-hide"));
      let id = heads[0]?.id ?? "";
      for (const h of heads) if (h.getBoundingClientRect().top < 160) id = h.id;
      setOn(id);
    };
    let frame = 0;
    const scroll = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(mark);
    };
    const refresh = () => {
      collect();
      mark();
    };
    refresh();
    addEventListener("chapter-tab-shown", refresh);
    addEventListener("scroll", scroll, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      removeEventListener("chapter-tab-shown", refresh);
      removeEventListener("scroll", scroll);
    };
  }, []);

  return (
    <aside className="rd-toc">
      {items.length > 1 && (
        <nav aria-label="이 글의 차례">
          <b>이 글의 차례</b>
          {items.map((x) => (
            <a key={x.id} href={`#${encodeURIComponent(x.id)}`} className={x.sub ? "sub" : undefined} aria-current={x.id === on ? "true" : undefined}>
              {x.text}
            </a>
          ))}
        </nav>
      )}
    </aside>
  );
}
