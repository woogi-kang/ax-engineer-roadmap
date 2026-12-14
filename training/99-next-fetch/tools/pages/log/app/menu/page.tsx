import MenuCard from "@/components/MenuCard";
import Notice from "@/components/Notice";
import type { Menu } from "@/data/menus";

export default async function MenuPage() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  const menus: Menu[] = await res.json();
  console.log("메뉴", menus.length, "개를 받았어요");
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
        <Notice />
        {menus.map((m) => (
          <MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
        ))}
      </div>
    </main>
  );
}
