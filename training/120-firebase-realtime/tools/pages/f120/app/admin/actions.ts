"use server";

import { updateTag } from "next/cache";
import { z } from "zod";
import { addMenu, deleteMenu, MENU_IMAGES, toggleMenuSoldOut } from "@/data/menus";
import { requireAdmin } from "@/lib/auth";

const MenuSchema = z.object({
  name: z.string().trim().min(1, "메뉴 이름을 적어 주세요"),
  price: z.coerce
    .number({ error: "가격은 숫자로 적어 주세요" })
    .int("가격은 원 단위 정수로 적어 주세요")
    .positive("가격은 0원보다 커야 해요"),
  image: z.enum(MENU_IMAGES, "사진을 골라 주세요"),
});

export type MenuFormState = {
  message: string;
  errors?: {
    name?: string[];
    price?: string[];
    image?: string[];
  };
  values?: {
    name: string;
    price: string;
    image: string;
  };
};

export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {
  await requireAdmin();
  const values = {
    name: String(formData.get("name") ?? ""),
    price: String(formData.get("price") ?? ""),
    image: String(formData.get("image") ?? ""),
  };
  const result = MenuSchema.safeParse(values);

  if (!result.success) {
    return {
      message: "입력한 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      values,
    };
  }

  const menu = await addMenu(result.data.name, result.data.price, result.data.image);
  updateTag("menus");
  return { message: `${menu.name} 메뉴를 추가했어요` };
}

export async function toggleSoldOut(id: number) {
  await requireAdmin();
  await toggleMenuSoldOut(id);
  updateTag("menus");
}

export async function removeMenu(id: number) {
  await requireAdmin();
  await deleteMenu(id);
  updateTag("menus");
}
