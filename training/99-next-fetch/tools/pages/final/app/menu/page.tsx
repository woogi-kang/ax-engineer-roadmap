import MenuCard from "@/components/MenuCard";
import Notice from "@/components/Notice";
import type { Menu } from "@/data/menus";

export default async function MenuPage() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  if (!res.ok) {
    throw new Error(`메뉴 서버 응답 오류: ${res.status}`);
  }
  const menus: Menu[] = await res.json();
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
