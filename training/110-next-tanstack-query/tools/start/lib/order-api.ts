import type { Order } from "@/data/orders";

export async function fetchOrders(): Promise<Order[]> {
  const res = await fetch("/api/orders");
  if (!res.ok) {
    throw new Error(`주문 목록 응답 오류: ${res.status}`);
  }
  return res.json();
}
