import { redirect } from "next/navigation";
import OrderForm from "@/components/OrderForm";
import { getMenus } from "@/data/menus";
import { createClient } from "@/lib/supabase/server";

export default async function OrdersPage() {
  const supabase = await createClient();
  const { data: auth } = await supabase.auth.getClaims();
  if (!auth?.claims) {
    redirect("/login");
  }

  const { data: orders, error } = await supabase
    .from("orders")
    .select("id, menu_id, qty")
    .order("id");
  if (error) {
    throw new Error(error.message);
  }
  const menus = await getMenus();
  const nameOf = (id: number) => menus.find((m) => m.id === id)?.name;

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">내 주문</h1>
      <ul className="mt-6 space-y-2 text-xl text-amber-900">
        {orders.map((o) => (
          <li key={o.id}>
            {nameOf(o.menu_id)} {o.qty}잔
          </li>
        ))}
      </ul>
      {orders.length === 0 && (
        <p className="mt-6 text-lg text-amber-700">아직 주문이 없어요</p>
      )}
      <OrderForm menus={menus.filter((m) => !m.sold_out)} />
    </main>
  );
}
