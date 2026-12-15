"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export type OrderState = { message: string };

export async function addOrder(
  prev: OrderState,
  formData: FormData,
): Promise<OrderState> {
  const supabase = await createClient();

  const { error } = await supabase.from("orders").insert({
    menu_id: Number(formData.get("menu_id")),
    qty: Number(formData.get("qty")),
  });
  if (error) {
    return { message: error.message };
  }
  revalidatePath("/orders");
  return { message: "" };
}
