"use client";

import { useActionState } from "react";
import { addOrder } from "@/app/orders/actions";
import type { Menu } from "@/data/menus";

type OrderFormProps = {
  menus: Menu[];
};

export default function OrderForm({ menus }: OrderFormProps) {
  const [state, action, pending] = useActionState(addOrder, { message: "" });

  return (
    <form action={action} className="mt-8 flex items-center gap-3">
      <select
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        name="menu_id"
      >
        {menus.map((m) => (
          <option key={m.id} value={m.id}>
            {m.name}
          </option>
        ))}
      </select>
      <input
        className="w-20 rounded-lg border border-amber-300 bg-white px-4 py-2"
        name="qty"
        type="number"
        min={1}
        defaultValue={1}
      />
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        disabled={pending}
      >
        주문 넣기
      </button>
      {state.message && (
        <p className="font-bold text-red-700">{state.message}</p>
      )}
    </form>
  );
}
