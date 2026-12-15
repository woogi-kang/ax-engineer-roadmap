import { createClient } from "@/lib/supabase/server";

export type Menu = {
  id: number;
  name: string;
  price: number;
  sold_out: boolean;
  image_path: string | null;
  image_url: string | null;
};

type Row = Omit<Menu, "image_url">;

async function withImageUrl(rows: Row[]): Promise<Menu[]> {
  const supabase = await createClient();
  return rows.map((m) => ({
    ...m,
    // 주소만 만들어요. 네트워크 요청은 없어요.
    image_url: m.image_path
      ? supabase.storage.from("menu-images").getPublicUrl(m.image_path).data
          .publicUrl
      : null,
  }));
}

export async function getMenus(): Promise<Menu[]> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("menus")
    .select("id, name, price, sold_out, image_path")
    .order("id");
  if (error) {
    throw new Error(error.message);
  }
  return withImageUrl(data);
}

export async function getMenu(id: number): Promise<Menu | null> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("menus")
    .select("id, name, price, sold_out, image_path")
    .eq("id", id)
    .maybeSingle();
  if (error) {
    throw new Error(error.message);
  }
  if (!data) {
    return null;
  }
  const [menu] = await withImageUrl([data]);
  return menu;
}
