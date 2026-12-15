"use client";

import { useActionState } from "react";
import type { Menu } from "@/data/menus";
import { addOrder } from "./actions";

export default function OrderForm({ menus }: { menus: Menu[] }) {
  const [error, action, pending] = useActionState(addOrder, null);

  return (
    <form action={action} className="mt-6 flex gap-3">
      <select
        name="menu_id"
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
      >
        {menus.map((m) => (
          <option key={m.id} value={m.id}>
            {m.name}
          </option>
        ))}
      </select>
      <input
        name="qty"
        type="number"
        defaultValue={1}
        className="w-20 rounded-lg border border-amber-300 bg-white px-4 py-2"
      />
      <button
        disabled={pending}
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
      >
        주문하기
      </button>
      {error && <p className="font-bold text-red-700">{error}</p>}
    </form>
  );
}
