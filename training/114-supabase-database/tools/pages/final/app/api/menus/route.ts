import { getMenus } from "@/data/menus";

export async function GET() {
  const menus = await getMenus();
  return Response.json(menus.filter((m) => !m.sold_out));
}
