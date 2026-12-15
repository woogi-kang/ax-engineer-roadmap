import type { Metadata } from "next";
import OrderAdmin from "@/components/OrderAdmin";

export const metadata: Metadata = {
  title: "주문 관리",
  robots: {
    index: false,
  },
};

export default function AdminOrdersPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 관리</h1>
      <OrderAdmin />
    </main>
  );
}
