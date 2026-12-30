"use client";

import { sumItems } from "@/rules/order";
import { useCartStore } from "./CartStoreProvider";

export default function CartList() {
  const items = useCartStore((s) => s.items);
  const remove = useCartStore((s) => s.remove);
  const clear = useCartStore((s) => s.clear);
  const total = sumItems(items);

  if (items.length === 0) {
    return (
      <p className="mt-6 text-lg text-amber-700">장바구니가 비어 있어요</p>
    );
  }

  return (
    <div className="mt-6">
      <ul className="space-y-2">
        {items.map((i) => (
          <li
            key={i.menuId}
            className="flex border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            <span className="flex-1">
              {i.name} {i.qty}잔
            </span>
            <span>{i.price * i.qty}원</span>
            <button
              className="ml-4 text-base text-amber-800 underline"
              onClick={() => remove(i.menuId)}
            >
              빼기
            </button>
          </li>
        ))}
      </ul>
      <p className="mt-4 text-right text-xl font-bold text-amber-900">
        합계 {total}원
      </p>
      <button
        className="mt-4 rounded-lg border border-amber-700 px-4 py-2 text-amber-800"
        onClick={() => clear()}
      >
        비우기
      </button>
    </div>
  );
}
