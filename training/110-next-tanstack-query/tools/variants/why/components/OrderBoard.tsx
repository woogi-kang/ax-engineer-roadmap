"use client";

import { useEffect, useState } from "react";
import type { Order } from "@/data/orders";

export default function OrderBoard() {
  const [orders, setOrders] = useState<Order[]>([]);

  useEffect(() => {
    fetch("/api/orders")
      .then((res) => res.json())
      .then((data) => setOrders(data));
  }, []);

  return (
    <div className="mt-6">
      {orders.length === 0 && (
        <p className="mt-4 text-lg text-amber-700">아직 주문이 없어요</p>
      )}
      <ul className="mt-4 space-y-3">
        {orders.map((o) => (
          <li
            key={o.id}
            className="flex items-center gap-4 rounded-xl border border-amber-200 bg-white p-4 text-lg text-amber-900"
          >
            <span className="text-2xl font-bold">{o.id}번</span>
            <span className="flex-1">
              {o.customer} 님 ·{" "}
              {o.items.map((i) => `${i.name} ${i.qty}잔`).join(", ")}
            </span>
            <span
              className={`rounded-full px-3 py-1 text-sm font-bold ${
                o.status === "완료"
                  ? "bg-green-100 text-green-800"
                  : "bg-amber-100 text-amber-800"
              }`}
            >
              {o.status}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
