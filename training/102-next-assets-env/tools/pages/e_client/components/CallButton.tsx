"use client";

import { useState } from "react";

export default function CallButton() {
  const [open, setOpen] = useState(false);

  return (
    <div className="mt-6">
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => {
          console.log("브라우저에서 읽은 값:", process.env.SHOP_PHONE);
          setOpen(true);
        }}
      >
        전화번호 보기
      </button>
      {open && (
        <p className="mt-2 text-xl text-amber-900">
          전화: {process.env.SHOP_PHONE}
        </p>
      )}
    </div>
  );
}
