import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { getMenus } from "@/data/menus";
import OrderForm from "./OrderForm";
import ReceiptForm from "./ReceiptForm";
import Receipts from "./Receipts";

export default async function OrdersPage() {
  const supabase = await createClient();
  const { data: auth } = await supabase.auth.getClaims();
  if (!auth) {
    redirect("/login");
  }

  const { data: orders } = await supabase
    .from("orders")
    .select("id, menu_id, qty")
    .order("id");
  const menus = await getMenus();

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">내 주문</h1>
      <OrderForm menus={menus} />
      <ul className="mt-6">
        {orders?.map((o) => (
          <li
            key={o.id}
            className="border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            {menus.find((m) => m.id === o.menu_id)?.name} {o.qty}잔
          </li>
        ))}
      </ul>
      <h2 className="mt-10 text-2xl font-bold text-amber-900">영수증</h2>
      <ReceiptForm />
      <Receipts userId={auth.claims.sub} />
    </main>
  );
}
