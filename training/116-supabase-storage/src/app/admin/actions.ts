"use server";

import { updateTag } from "next/cache";
import { z } from "zod";
import { addMenu, deleteMenu, toggleMenuSoldOut } from "@/data/menus";
import { getUserId, isAdmin } from "@/lib/auth";
import { createClient } from "@/lib/supabase/server";

const MenuSchema = z.object({
  name: z.string().trim().min(1, "메뉴 이름을 적어 주세요"),
  price: z.coerce
    .number({ error: "가격은 숫자로 적어 주세요" })
    .int("가격은 원 단위 정수로 적어 주세요")
    .positive("가격은 0원보다 커야 해요"),
});

export type MenuFormState = {
  message: string;
  errors?: {
    name?: string[];
    price?: string[];
  };
  values?: {
    name: string;
    price: string;
  };
};

export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {
  if (!isAdmin(await getUserId())) throw new Error("사장님만 할 수 있어요");
  const values = {
    name: String(formData.get("name") ?? ""),
    price: String(formData.get("price") ?? ""),
  };
  const result = MenuSchema.safeParse(values);

  if (!result.success) {
    return {
      message: "입력한 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      values,
    };
  }

  // 사진은 골랐을 때만 올려요. 안 고르면 Next.js 19강처럼 기본 사진을 써요.
  let image: string | undefined;
  const photo = formData.get("photo");
  if (photo instanceof File && photo.size > 0) {
    const supabase = await createClient();
    // 파일 이름은 코드가 정해요. 올린 시각 + 원래 확장자.
    const ext = photo.name.split(".").pop();
    const path = `${Date.now()}.${ext}`;
    const { error } = await supabase.storage
      .from("menu-images")
      .upload(path, photo);
    if (error) {
      return { message: `사진을 못 올렸어요: ${error.message}`, values };
    }
    image = supabase.storage.from("menu-images").getPublicUrl(path).data
      .publicUrl;
  }

  const menu = await addMenu(result.data.name, result.data.price, image);
  updateTag("menus");
  return { message: `${menu.name} 메뉴를 추가했어요` };
}

export async function toggleSoldOut(id: number) {
  if (!isAdmin(await getUserId())) throw new Error("사장님만 할 수 있어요");
  await toggleMenuSoldOut(id);
  updateTag("menus");
}

export async function removeMenu(id: number) {
  if (!isAdmin(await getUserId())) throw new Error("사장님만 할 수 있어요");
  await deleteMenu(id);
  updateTag("menus");
}
