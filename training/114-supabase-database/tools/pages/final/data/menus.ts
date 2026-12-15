import { createClient } from "@/lib/supabase/server";

export type Menu = {
  id: number;
  name: string;
  price: number;
  sold_out: boolean;
};

export async function getMenus(keyword = ""): Promise<Menu[]> {
  const supabase = await createClient();
  let query = supabase.from("menus").select("id, name, price, sold_out");
  if (keyword) {
    query = query.ilike("name", `%${keyword}%`);
  }
  const { data, error } = await query.order("id");
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}

export async function getMenu(id: number): Promise<Menu | null> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("menus")
    .select("id, name, price, sold_out")
    .eq("id", id)
    .maybeSingle();
  if (error) {
    throw new Error(`메뉴를 읽지 못했어요: ${error.message}`);
  }
  return data;
}
