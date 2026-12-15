"use server";

import { updateTag } from "next/cache";
import { redirect } from "next/navigation";
import { addMenu } from "@/data/menus";

export async function createMenu(formData: FormData) {
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  const menu = await addMenu(name, price);
  redirect(`/menu/${menu.id}`);
  updateTag("menus");
}
