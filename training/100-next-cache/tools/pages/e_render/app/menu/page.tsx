import MenuCard from "@/components/MenuCard";
import Notice from "@/components/Notice";
import { getMenus } from "@/data/menus";
import { revalidateTag } from "next/cache";

export default async function MenuPage() {
  revalidateTag("menus", { expire: 0 });
  const list = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
        <Notice />
        {list.map((m) => (
          <MenuCard
            key={m.id}
            id={m.id}
            name={m.name}
            price={m.price}
            soldOut={m.soldOut}
          />
        ))}
      </div>
    </main>
  );
}
