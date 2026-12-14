"use client";
import { useEffect, useRef, useState } from "react";
import { usePathname } from "next/navigation";
import { Menu, X } from "lucide-react";

/** 전체 목차를 열고 닫아요. 화면을 옮기거나 Esc를 누르면 닫혀요. */
export default function NavToggle() {
  const [open, setOpen] = useState(false);
  const trigger = useRef<HTMLButtonElement>(null);
  const path = usePathname();
  useEffect(() => setOpen(false), [path]);
  useEffect(() => {
    if (!open) return;
    const body = document.querySelector<HTMLElement>(".shell > .body");
    const desktop = matchMedia("(min-width: 961px)");
    const resize = () => {
      if (desktop.matches && body?.querySelector(".chapter-reading")) setOpen(false);
    };
    const dismiss = () => {
      setOpen(false);
      trigger.current?.focus({ preventScroll: true });
    };
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") dismiss();
    };
    const click = (e: MouseEvent) => {
      if (!(e.target instanceof Element)) return;
      if (e.target.closest(".scrim")) dismiss();
      else if (e.target.closest("a[href], [data-search]")) setOpen(false);
    };
    const focus = (e: FocusEvent) => {
      if (e.target instanceof Element && e.target.closest(".dlg")) setOpen(false);
    };
    document.documentElement.dataset.nav = "open";
    if (body) body.inert = true;
    desktop.addEventListener("change", resize);
    addEventListener("focusin", focus);
    addEventListener("keydown", key);
    addEventListener("click", click);
    return () => {
      delete document.documentElement.dataset.nav;
      if (body) body.inert = false;
      desktop.removeEventListener("change", resize);
      removeEventListener("focusin", focus);
      removeEventListener("keydown", key);
      removeEventListener("click", click);
    };
  }, [open]);
  return (
    <button ref={trigger} className="icon-btn mtg" type="button" aria-label={open ? "목차 닫기" : "목차 열기"} aria-expanded={open} aria-controls="side" onClick={() => setOpen(!open)}>
      {open ? <X aria-hidden="true" /> : <Menu aria-hidden="true" />}
    </button>
  );
}
