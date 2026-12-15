import type { Metadata } from "next";
import { fetchOrders } from "@/lib/order-api";

export const metadata: Metadata = {
  title: "주문 현황",
};

export default async function OrdersPage() {
  const orders = await fetchOrders();

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 현황</h1>
      <p className="mt-6 text-lg">주문 {orders.length}건</p>
    </main>
  );
}
