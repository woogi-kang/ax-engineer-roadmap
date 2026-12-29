"use client";
import { useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChevronRight, Menu, Search, X } from "lucide-react";
import { FOOTER_LINKS, MENU, menuOf } from "@/lib/site";
import ThemeToggle from "./ThemeToggle";

/** 좁은 화면(960px 이하)의 메뉴. 햄버거 버튼으로 열고, 다른 화면으로 가거나 Esc를 누르면 닫혀요. */
export default function MobileMenu() {
  const path = usePathname() || "/";
  const cur = menuOf(path);
  const box = useRef<HTMLDialogElement>(null);
  const close = () => box.current?.close();
  useEffect(() => box.current?.close(), [path]);
  return (
    <>
      <button className="icon-btn mm-open" type="button" aria-label="메뉴 열기" aria-haspopup="dialog" onClick={() => box.current?.showModal()}>
        <Menu aria-hidden="true" />
      </button>
      <dialog ref={box} className="mm" aria-label="메뉴">
        <div className="mm-top">
          <button className="icon-btn" type="button" data-search aria-label="찾기" onClick={close}>
            <Search aria-hidden="true" />
          </button>
          <button className="icon-btn" type="button" aria-label="메뉴 닫기" onClick={close}>
            <X aria-hidden="true" />
          </button>
        </div>
        <nav aria-label="전체 메뉴">
          <ul className="mm-main">
            {MENU.map(([k, title, href]) => (
              <li key={k}>
                <Link href={href} aria-current={k === cur ? (path === href ? "page" : "location") : undefined} onClick={close}>
                  {title}
                  <ChevronRight aria-hidden="true" />
                </Link>
              </li>
            ))}
          </ul>
          <ul className="mm-sub">
            {FOOTER_LINKS.map(([title, href]) => (
              <li key={href}>
                <Link href={href} onClick={close}>{title}</Link>
              </li>
            ))}
          </ul>
        </nav>
        <ThemeToggle knob />
      </dialog>
    </>
  );
}
