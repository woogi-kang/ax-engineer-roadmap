"use client";

import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  return (
    <button
      onClick={() => toggleSoldOut(id)}
      className={`rounded-full px-3 py-1 text-sm font-bold ${
        soldOut ? "bg-red-100 text-red-700" : "bg-green-100 text-green-800"
      }`}
    >
      {soldOut ? "품절" : "판매 중"}
    </button>
  );
}
