import type { Metadata } from "next";
import CartList from "@/components/CartList";
import OrderForm from "@/components/OrderForm";
import { createClient } from "@/lib/supabase/server";

export const metadata: Metadata = {
  title: "장바구니",
};

export default async function CartPage() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">장바구니</h1>
      <CartList />
      <OrderForm userId={data?.claims?.sub ?? ""} />
    </main>
  );
}
