"use client";

import { useOptimistic, useState, useTransition } from "react";
import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  const [optimisticSoldOut, setOptimisticSoldOut] = useOptimistic(soldOut);
  const [isPending, startTransition] = useTransition();
  const [error, setError] = useState("");

  function toggle() {
    setError("");
    startTransition(async () => {
      setOptimisticSoldOut(!optimisticSoldOut);
      try {
        await toggleSoldOut(id);
      } catch (e) {
        setError((e as Error).message);
      }
    });
  }

  return (
    <span className="flex items-center gap-2">
      <button
        onClick={toggle}
        className={`rounded-full px-3 py-1 text-sm font-bold ${
          optimisticSoldOut
            ? "bg-red-100 text-red-700"
            : "bg-green-100 text-green-800"
        }`}
      >
        {optimisticSoldOut ? "품절" : "판매 중"}
      </button>
      {isPending && <span className="text-sm text-gray-500">저장하는 중</span>}
      {error && <span className="text-sm text-red-700">{error}</span>}
    </span>
  );
}
