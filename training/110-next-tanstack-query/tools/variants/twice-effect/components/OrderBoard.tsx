"use client";

import { useEffect, useState } from "react";
import type { Order } from "@/data/orders";

export default function OrderBoard() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [updatedAt, setUpdatedAt] = useState(0);

  useEffect(() => {
    async function loadOrders() {
      try {
        const res = await fetch("/api/orders");
        if (!res.ok) {
          throw new Error(`주문 목록 응답 오류: ${res.status}`);
        }
        setOrders(await res.json());
        setUpdatedAt(Date.now());
        setError(false);
      } catch {
        setError(true);
      } finally {
        setLoading(false);
      }
    }
    loadOrders();
    const timer = setInterval(loadOrders, 5000);
    return () => clearInterval(timer);
  }, []);

  if (loading) {
    return (
      <p className="mt-6 text-lg text-amber-700">주문을 불러오는 중이에요</p>
    );
  }
  if (error) {
    return (
      <p className="mt-6 text-lg text-red-700">주문을 불러오지 못했어요</p>
    );
  }

  return (
    <div className="mt-6">
      <p className="text-sm text-gray-500">
        {new Date(updatedAt).toLocaleTimeString("ko-KR")}에 받아 왔어요
      </p>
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
