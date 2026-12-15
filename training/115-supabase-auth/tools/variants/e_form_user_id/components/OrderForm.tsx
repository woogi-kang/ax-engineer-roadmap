"use client";

import Link from "next/link";
import { useActionState, useEffect } from "react";
import { placeOrder, type OrderFormState } from "@/app/cart/actions";
import { useCartStore } from "./CartStoreProvider";

const initialState: OrderFormState = { message: "" };

export default function OrderForm({ userId }: { userId: string }) {
  const items = useCartStore((s) => s.items);
  const clear = useCartStore((s) => s.clear);
  const [state, formAction, pending] = useActionState(placeOrder, initialState);

  useEffect(() => {
    if (state.orderId) {
      clear();
    }
  }, [state.orderId, clear]);

  if (state.orderId) {
    return (
      <div className="mt-6">
        <p className="text-xl font-bold text-amber-900">{state.message}</p>
        <Link
          href="/orders"
          className="mt-2 inline-block text-amber-800 underline"
        >
          주문 현황 보기
        </Link>
      </div>
    );
  }

  return (
    <form action={formAction} className="mt-6 space-y-3">
      <input type="hidden" name="user_id" value={userId} />
      <input
        type="hidden"
        name="items"
        value={JSON.stringify(
          items.map((i) => ({ menuId: i.menuId, qty: i.qty })),
        )}
      />
      <input
        name="customer"
        placeholder="주문하는 분 이름"
        defaultValue={state.customer}
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
      />
      {state.errors?.customer && (
        <p className="text-sm text-red-700">{state.errors.customer[0]}</p>
      )}
      {state.errors?.items && (
        <p className="text-sm text-red-700">{state.errors.items[0]}</p>
      )}
      <button
        disabled={pending}
        className="ml-3 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
      >
        {pending ? "주문하는 중..." : "주문하기"}
      </button>
      {state.message && !state.errors && (
        <p className="text-red-700">{state.message}</p>
      )}
    </form>
  );
}
