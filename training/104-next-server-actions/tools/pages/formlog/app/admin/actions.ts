"use server";

import { updateTag } from "next/cache";
import { addMenu } from "@/data/menus";

export async function createMenu(formData: FormData) {
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  console.log(formData.get("name"), typeof formData.get("price"));
  console.log(formData.get("size"));
  console.log(Object.fromEntries(formData));
  await addMenu(name, price);
  updateTag("menus");
}
