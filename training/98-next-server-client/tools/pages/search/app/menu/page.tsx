import MenuSearch from "@/components/MenuSearch";
import { getMenus } from "@/data/menus";

export default async function MenuPage() {
  const list = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <MenuSearch menus={list} />
    </main>
  );
}
