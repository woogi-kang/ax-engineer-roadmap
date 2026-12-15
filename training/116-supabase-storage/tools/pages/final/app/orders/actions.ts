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

export async function uploadReceipt(prev: string | null, formData: FormData) {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const file = formData.get("receipt") as File;
  if (!file || file.size === 0) {
    return "영수증 파일을 골라 주세요";
  }

  // 첫 폴더는 내 아이디예요. 정책이 이 폴더만 허락해요.
  const ext = file.name.split(".").pop();
  const path = `${data?.claims.sub}/${Date.now()}.${ext}`;

  const { error } = await supabase.storage.from("receipts").upload(path, file);
  if (error) {
    return error.message;
  }
  revalidatePath("/orders");
  return null;
}
