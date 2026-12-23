"use client";

import Link from "next/link";
import { useActionState, useEffect, useState } from "react";
import { onAuthStateChanged } from "firebase/auth";
import { auth } from "@/lib/firebase/client";
import { placeOrder, type OrderFormState } from "@/app/cart/actions";
import { useCartStore } from "./CartStoreProvider";

const initialState: OrderFormState = { message: "" };

export default function OrderForm() {
  const items = useCartStore((s) => s.items);
  const clear = useCartStore((s) => s.clear);
  // 잘못된 예: 로그인한 사람의 uid를 숨은 칸에 담아 보내요
  const [uid, setUid] = useState("");
  useEffect(() => onAuthStateChanged(auth, (u) => setUid(u?.uid ?? "")), []);
  const [state, formAction, pending] = useActionState(sendOrder, initialState);

  async function sendOrder(prevState: OrderFormState, formData: FormData) {
    const next = await placeOrder(prevState, formData);
    if (next.orderId) clear();
    return next;
  }

  if (state.orderId && items.length === 0) {
    return (
      <div className="mt-6">
        <p className="text-xl font-bold text-amber-900">{state.message}</p>
        <Link
          href="/my-orders"
          className="mt-2 inline-block text-amber-800 underline"
        >
          내 주문 보기
        </Link>
      </div>
    );
  }

  return (
    <form action={formAction} className="mt-6 space-y-3">
      <input
        type="hidden"
        name="items"
        value={JSON.stringify(
          items.map((i) => ({ menuId: i.menuId, qty: i.qty })),
        )}
      />
      <input type="hidden" name="userId" value={uid} />
      {state.errors?.items && (
        <p className="text-sm text-red-700">{state.errors.items[0]}</p>
      )}
      <button
        disabled={pending}
        className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
      >
        {pending ? "주문하는 중..." : "주문하기"}
      </button>
      {state.message && !state.errors && !state.orderId && (
        <p className="text-red-700">{state.message}</p>
      )}
      {state.needLogin && (
        <Link href="/login" className="inline-block text-amber-800 underline">
          로그인하러 가기
        </Link>
      )}
    </form>
  );
}
