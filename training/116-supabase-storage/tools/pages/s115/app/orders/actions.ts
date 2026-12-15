"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export async function addOrder(prev: string | null, formData: FormData) {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const { error } = await supabase.from("orders").insert({
    user_id: data?.claims.sub,
    menu_id: Number(formData.get("menu_id")),
    qty: Number(formData.get("qty")),
  });
  if (error) {
    return error.message;
  }
  revalidatePath("/orders");
  return null;
}
