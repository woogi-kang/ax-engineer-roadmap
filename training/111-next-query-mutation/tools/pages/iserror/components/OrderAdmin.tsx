"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchOrders, patchOrderStatus } from "@/lib/order-api";

export default function OrderAdmin() {
  const queryClient = useQueryClient();
  const { data = [] } = useQuery({
    queryKey: ["orders"],
    queryFn: fetchOrders,
  });

  const mutation = useMutation({
    mutationFn: (id: number) => patchOrderStatus(id, "완료"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["orders"] }),
  });

  return (
    <ul className="mt-6 space-y-3">
      {mutation.isError && (
        <li className="text-lg font-bold text-red-700">
          {mutation.variables}번 주문을 바꾸지 못했어요. 새로고침해 보세요
        </li>
      )}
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
