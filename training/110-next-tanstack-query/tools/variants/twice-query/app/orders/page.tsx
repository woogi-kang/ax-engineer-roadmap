import type { Metadata } from "next";
import OrderBoard from "@/components/OrderBoard";
import OrderCount from "@/components/OrderCount";

export const metadata: Metadata = {
  title: "주문 현황",
};

export default function OrdersPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 현황</h1>
      <OrderCount />
      <OrderBoard />
    </main>
  );
}
