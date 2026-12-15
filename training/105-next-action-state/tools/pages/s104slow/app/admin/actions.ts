"use server";

import { updateTag } from "next/cache";
import { addMenu } from "@/data/menus";

export async function createMenu(formData: FormData) {
  await new Promise((resolve) => setTimeout(resolve, 2000));
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  await addMenu(name, price);
  updateTag("menus");
}
