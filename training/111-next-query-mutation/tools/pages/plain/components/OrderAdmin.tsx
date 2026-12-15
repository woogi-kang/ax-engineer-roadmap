"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchOrders, patchOrderStatus } from "@/lib/order-api";

export default function OrderAdmin() {
  const { data = [] } = useQuery({
    queryKey: ["orders"],
    queryFn: fetchOrders,
  });

  return (
    <ul className="mt-6 space-y-3">
      {data.map((o) => (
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
              onClick={() => patchOrderStatus(o.id, "완료")}
              className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
            >
              완료로 바꾸기
            </button>
          )}
        </li>
      ))}
    </ul>
  );
}
