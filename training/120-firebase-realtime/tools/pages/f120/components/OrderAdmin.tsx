"use client";

import { useEffect, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { collection, onSnapshot, orderBy, query } from "firebase/firestore";
import { db } from "@/lib/firebase/client";
import { patchOrderStatus } from "@/lib/order-api";
import type { Order } from "@/data/orders";

export default function OrderAdmin() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    // 새 주문이 들어오거나 상태가 바뀌면 바로 다시 그려요
    const q = query(collection(db, "orders"), orderBy("id", "desc"));
    return onSnapshot(
      q,
      (snap) => setOrders(snap.docs.map((d) => d.data() as Order)),
      (e) => setError(e.message),
    );
  }, []);

  // 상태 바꾸기는 그대로 서버(Admin SDK)가 해요. 화면은 onSnapshot이 알아서 바꿔요
  const mutation = useMutation({
    mutationFn: (id: number) => patchOrderStatus(id, "완료"),
  });

  if (error) {
    return <p className="mt-6 text-red-700">{error}</p>;
  }

  return (
    <ul className="mt-6 space-y-3">
      {orders.map((o) => (
        <li
          key={o.id}
          className="flex items-center gap-4 rounded-xl border border-amber-200 bg-white p-4 text-lg text-amber-900"
        >
          <span className="text-2xl font-bold">{o.id}번</span>
          <span className="flex-1">
            {o.customer} 님 · {o.total}원
          </span>
          {o.status === "완료" ? (
            <span className="font-bold text-green-800">완료</span>
          ) : (
            <button
              disabled={mutation.isPending && mutation.variables === o.id}
              onClick={() => mutation.mutate(o.id)}
              className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
            >
              {mutation.isPending && mutation.variables === o.id
                ? "바꾸는 중"
                : "완료로 바꾸기"}
            </button>
          )}
        </li>
      ))}
    </ul>
  );
}
