import type { Order } from "@/data/orders";
import type { OrderStatus } from "@/rules/order";

export async function fetchOrders(): Promise<Order[]> {
  const res = await fetch("/api/orders");
  if (!res.ok) {
    throw new Error(`주문 목록 응답 오류: ${res.status}`);
  }
  return res.json();
}

export async function patchOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<Order> {
  const res = await fetch(`/api/orders/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) {
    throw new Error(`주문 상태 변경 오류: ${res.status}`);
  }
  return res.json();
}
