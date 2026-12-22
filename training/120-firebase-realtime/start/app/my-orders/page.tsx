import type { Metadata } from "next";
import MyOrders from "@/components/MyOrders";

export const metadata: Metadata = {
  title: "내 주문",
};

export default function MyOrdersPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">내 주문</h1>
      <MyOrders />
    </main>
  );
}
