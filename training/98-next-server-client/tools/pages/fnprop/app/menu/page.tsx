import MenuCard from "@/components/MenuCard";
import { getMenus } from "@/data/menus";

export default async function MenuPage() {
  const list = await getMenus();
  function handleAdd() {
    console.log("담았어요");
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
        {list.map((m) => (
          <MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} onAdd={handleAdd} />
        ))}
      </div>
    </main>
  );
}
