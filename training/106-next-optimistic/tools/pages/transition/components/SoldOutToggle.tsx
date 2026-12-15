"use client";

import { useTransition } from "react";
import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  const [isPending, startTransition] = useTransition();

  function toggle() {
    startTransition(async () => {
      await toggleSoldOut(id);
    });
  }

  return (
    <span className="flex items-center gap-2">
      <button
        onClick={toggle}
        className={`rounded-full px-3 py-1 text-sm font-bold ${
          soldOut ? "bg-red-100 text-red-700" : "bg-green-100 text-green-800"
        }`}
      >
        {soldOut ? "품절" : "판매 중"}
      </button>
      {isPending && <span className="text-sm text-gray-500">저장하는 중</span>}
    </span>
  );
}
