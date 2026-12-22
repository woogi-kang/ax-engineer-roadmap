import type { OrderStatus, OrderSummary } from "@/data/orders";

export async function fetchOrders(): Promise<OrderSummary[]> {
  const res = await fetch("/api/orders");
  if (!res.ok) {
    throw new Error(`주문 목록 응답 오류: ${res.status}`);
  }
  return res.json();
}

export async function patchOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<OrderSummary> {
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
