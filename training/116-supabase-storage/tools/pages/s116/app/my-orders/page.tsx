import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { getMyOrders } from "@/data/orders";
import { createClient } from "@/lib/supabase/server";
import ReceiptForm from "./ReceiptForm";
import Receipts from "./Receipts";

export const metadata: Metadata = {
  title: "내 주문",
};

export default async function MyOrdersPage() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    redirect("/login");
  }

  const orders = await getMyOrders(userId);

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">내 주문</h1>
      {orders.length === 0 ? (
        <p className="mt-6 text-lg text-amber-700">아직 주문이 없어요</p>
      ) : (
        <ul className="mt-6 space-y-2 text-xl text-amber-900">
          {orders.map((o) => (
            <li key={o.id}>
              {o.id}번 · {o.items.map((i) => `${i.name} ${i.qty}잔`).join(", ")}{" "}
              · {o.total}원 · {o.status}
            </li>
          ))}
        </ul>
      )}
      <h2 className="mt-10 text-2xl font-bold text-amber-900">영수증</h2>
      <ReceiptForm />
      <Receipts userId={userId} />
    </main>
  );
}
