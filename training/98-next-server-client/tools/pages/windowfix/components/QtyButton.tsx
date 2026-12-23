"use client";

import { useEffect, useState } from "react";

type QtyButtonProps = {
  price: number;
};

export default function QtyButton({ price }: QtyButtonProps) {
  const [qty, setQty] = useState(0);

  useEffect(() => {
    const saved = window.localStorage.getItem("qty");
    setQty(Number(saved ?? 0));
  }, []);

  function save(next: number) {
    setQty(next);
    window.localStorage.setItem("qty", String(next));
  }

  function minus() {
    if (qty > 0) {
      save(qty - 1);
    }
  }

  return (
    <div className="mt-4 flex items-center">
      <button className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white" onClick={() => minus()}>
        −
      </button>
      <span className="mx-4 text-xl font-bold text-amber-900">{qty}잔</span>
      <button className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white" onClick={() => save(qty + 1)}>
        +
      </button>
      <span className="ml-auto text-lg font-bold text-amber-900">{qty * price}원</span>
    </div>
  );
}
