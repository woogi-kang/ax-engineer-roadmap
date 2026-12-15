"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchOrders } from "@/lib/order-api";

export default function OrderCount() {
  const { data } = useQuery({
    queryKey: ["orders"],
    queryFn: fetchOrders,
    refetchInterval: 5000,
  });

  return (
    <p className="mt-2 text-lg text-gray-600">주문 {data?.length ?? 0}건</p>
  );
}
