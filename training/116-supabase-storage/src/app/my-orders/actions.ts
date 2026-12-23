"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export async function uploadReceipt(prev: string | null, formData: FormData) {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    return "로그인하고 올려 주세요";
  }
  const file = formData.get("receipt");
  if (!(file instanceof File) || file.size === 0) {
    return "영수증 파일을 골라 주세요";
  }

  // 첫 폴더는 내 아이디예요. 정책이 이 폴더만 허락해요.
  const ext = file.name.split(".").pop();
  const path = `${userId}/${Date.now()}.${ext}`;

  const { error } = await supabase.storage.from("receipts").upload(path, file);
  if (error) {
    return error.message;
  }
  revalidatePath("/my-orders");
  return null;
}
