import type { Metadata } from "next";
import { connection } from "next/server";
import {
  dehydrate,
  HydrationBoundary,
  QueryClient,
} from "@tanstack/react-query";
import OrderAdmin from "@/components/OrderAdmin";
import { getOrders } from "@/data/orders";

export const metadata: Metadata = {
  title: "주문 관리",
  robots: {
    index: false,
  },
};

export default async function AdminOrdersPage() {
  await connection();
  const queryClient = new QueryClient();
  await queryClient.prefetchQuery({
    queryKey: ["admin-orders"],
    queryFn: getOrders,
  });

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 관리</h1>
      <HydrationBoundary state={dehydrate(queryClient)}>
        <OrderAdmin />
      </HydrationBoundary>
    </main>
  );
}
