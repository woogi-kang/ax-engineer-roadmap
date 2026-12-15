"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchOrders } from "@/lib/order-api";

export default function OrderBoard() {
  const { data, isPending, isError, dataUpdatedAt } = useQuery({
    queryKey: ["orders"],
    queryFn: fetchOrders,
    refetchInterval: 5000,
  });

  if (isPending) {
    return (
      <p className="mt-6 text-lg text-amber-700">주문을 불러오는 중이에요</p>
    );
  }
  if (isError) {
    return (
      <p className="mt-6 text-lg text-red-700">주문을 불러오지 못했어요</p>
    );
  }

  return (
    <div className="mt-6">
      <p className="text-sm text-gray-500">
        {new Date(dataUpdatedAt).toLocaleTimeString("ko-KR")}에 받아 왔어요
      </p>
      {data.length === 0 && (
        <p className="mt-4 text-lg text-amber-700">아직 주문이 없어요</p>
      )}
      <ul className="mt-4 space-y-3">
        {data.map((o) => (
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
