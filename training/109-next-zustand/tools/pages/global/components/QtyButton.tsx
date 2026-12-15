"use client";

import { useCartStore } from "@/stores/cart-store";

type QtyButtonProps = {
  id: number;
  name: string;
  price: number;
};

export default function QtyButton({ id, name, price }: QtyButtonProps) {
  const qty = useCartStore(
    (s) => s.items.find((i) => i.menuId === id)?.qty ?? 0,
  );
  const add = useCartStore((s) => s.add);
  const remove = useCartStore((s) => s.remove);
  console.log(`QtyButton ${name} 그려요`);

  return (
    <div className="mt-4 flex items-center">
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => remove(id)}
      >
        −
      </button>
      <span className="mx-4 text-xl font-bold text-amber-900">{qty}잔</span>
      <button
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        onClick={() => add({ id, name, price })}
      >
        +
      </button>
      <span className="ml-auto text-lg font-bold text-amber-900">
        {qty * price}원
      </span>
    </div>
  );
}
