"use server";

import { updateTag } from "next/cache";
import { addMenu } from "@/data/menus";

export type MenuFormState = {
  message: string;
};

export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {
  console.log("지난번 state:", prevState);
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  const menu = await addMenu(name, price);
  updateTag("menus");
  return { message: `${menu.name} 메뉴를 추가했어요` };
}
