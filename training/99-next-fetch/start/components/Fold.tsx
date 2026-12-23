"use client";

import { useState } from "react";
import type { ReactNode } from "react";

type FoldProps = {
  children: ReactNode;
};

export default function Fold({ children }: FoldProps) {
  const [open, setOpen] = useState(false);

  return (
    <div>
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => setOpen(!open)}
      >
        {open ? "공지 접기" : "공지 펼치기"}
      </button>
      {open && children}
    </div>
  );
}
