"use client";
import { useEffect, useState } from "react";

type Item = { id: string; text: string; sub: boolean };
// 개발 기초는 열린 탭의 제목을, 탭이 없는 글(실전 심화의 .rd-doc)은 글의 제목을, AX 강의(.ax-lesson)는 큰 제목만 모아요
const HEADS = ".chapter-reading [role='tabpanel']:not([hidden]) :is(h2, h3)[id], .rd-doc :is(h2, h3)[id], .ax-lesson h2[id]";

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
      const heads = [...document.querySelectorAll<HTMLElement>(HEADS)]
        // 접어 두는 칸 안의 제목은 빼요
        .filter((h) => !h.closest("details"));
      // 큰 제목(h2) 아래의 작은 제목만 들여 써요. 숨긴 "핵심 개념" 아래는 그대로 둬요.
      let inside = false;
      setItems(heads.flatMap((h) => {
        const hidden = h.matches(".lesson-hide, [data-toc=off]");
        if (h.tagName === "H2") inside = !hidden;
        return hidden ? [] : [{ id: h.id, text: label(h), sub: inside && h.tagName === "H3" }];
      }));
    };
    const mark = () => {
      const heads = [...document.querySelectorAll<HTMLElement>(HEADS)].filter((h) => h.offsetParent && !h.closest("details") && !h.matches(".lesson-hide, [data-toc=off]"));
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
