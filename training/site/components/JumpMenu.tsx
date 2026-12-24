"use client";

import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import "./jump-menu.css";

type Item = { el: HTMLElement; text: string };

/** 휴대폰에서 긴 화면을 볼 때만 나오는 목차 버튼. 지금 보이는 제목을 모아 바로 옮겨 가요. */
export default function JumpMenu() {
  const path = usePathname();
  const box = useRef<HTMLDialogElement>(null);
  const [on, setOn] = useState(false);
  const [items, setItems] = useState<Item[]>([]);

  useEffect(() => {
    // 읽어 내려갈 때는 글을 가리지 않게 숨기고, 위로 올리면 보여 줘요.
    let last = scrollY;
    const check = () => {
      const d = scrollY - last;
      if (Math.abs(d) < 8 && d !== 0) return;
      last = scrollY;
      setOn(d < 0 && innerWidth <= 720 && scrollY > innerHeight && document.documentElement.scrollHeight > innerHeight * 5);
    };
    check();
    addEventListener("scroll", check, { passive: true });
    return () => removeEventListener("scroll", check);
  }, [path]);

  const open = () => {
    const pick = (q: string) =>
      [...document.querySelectorAll<HTMLElement>(q)]
        .filter((el) => el.offsetParent && el.innerText.trim())
        .map((el) => ({ el, text: el.innerText.replace(/\s+/g, " ").trim() }));
    let found = pick("#main h2, #main .proj-steps h3");
    if (found.length < 4) found = pick("#main h2, #main h3");
    setItems(found);
    box.current?.showModal();
  };
  const go = (el: HTMLElement | null) => {
    box.current?.close();
    if (!el) return scrollTo({ top: 0 });
    el.tabIndex = -1;
    el.focus({ preventScroll: true });
    el.scrollIntoView({ block: "start" });
  };

  return (
    <>
      {on && <button type="button" className="jump-btn" onClick={open}>목차</button>}
      <dialog ref={box} className="jump-dlg" aria-label="이 화면의 목차" onClick={(e) => e.target === e.currentTarget && box.current?.close()}>
        <div>
          <button type="button" onClick={() => go(null)}>맨 위로</button>
          {items.map((x, i) => (
            <button type="button" key={i} onClick={() => go(x.el)}>{x.text}</button>
          ))}
          <button type="button" className="x" onClick={() => box.current?.close()}>닫기</button>
        </div>
      </dialog>
    </>
  );
}
