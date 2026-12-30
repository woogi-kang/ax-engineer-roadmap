"use client";
import { useEffect, useState } from "react";
import { ChevronDown, ChevronRight } from "lucide-react";

/** /ax/ 목록의 파트 하나. 휴대폰에서는 제목을 눌러 강의를 펼치고, 넓은 화면에서는 늘 펼쳐져 있어요. */
export default function AxPart({ id, title, start, head, children }: { id: string; title: string; start?: boolean; head: React.ReactNode; children: React.ReactNode }) {
  const [open, setOpen] = useState(!!start);
  useEffect(() => {
    const on = () => {
      const h = decodeURIComponent(location.hash.slice(1));
      const el = h ? document.getElementById(h) : null;
      if (el && document.getElementById(id)?.contains(el)) setOpen(true);
    };
    on();
    addEventListener("hashchange", on);
    return () => removeEventListener("hashchange", on);
  }, [id]);
  const C = open ? ChevronDown : ChevronRight;
  return (
    <section className="ax-part" id={id} data-open={open}>
      <header>
        {head}
        <button type="button" aria-expanded={open} aria-controls={`${id}-list`} aria-label={`${title} 강의 ${open ? "접기" : "펼치기"}`} onClick={() => setOpen(!open)}><C aria-hidden="true" /></button>
      </header>
      <ul id={`${id}-list`}>{children}</ul>
    </section>
  );
}
