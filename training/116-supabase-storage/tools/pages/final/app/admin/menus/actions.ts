"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export async function uploadPhoto(prev: string | null, formData: FormData) {
  const supabase = await createClient();
  const id = Number(formData.get("id"));
  const file = formData.get("photo") as File;
  if (!file || file.size === 0) {
    return "사진 파일을 골라 주세요";
  }

  // 파일 이름은 우리가 정해요. 메뉴 번호 + 올린 시각 + 확장자.
  const ext = file.name.split(".").pop();
  const path = `${id}-${Date.now()}.${ext}`;

  const { error } = await supabase.storage
    .from("menu-images")
    .upload(path, file);
  if (error) {
    return error.message;
  }

  const { error: dbError } = await supabase
    .from("menus")
    .update({ image_path: path })
    .eq("id", id);
  if (dbError) {
    return dbError.message;
  }

  revalidatePath("/admin/menus");
  revalidatePath("/menu");
  return null;
}
