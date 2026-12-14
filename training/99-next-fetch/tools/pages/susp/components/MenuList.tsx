import MenuCard from "./MenuCard";
import type { Menu } from "@/data/menus";

export default async function MenuList() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  const menus: Menu[] = await res.json();
  return (
    <div className="space-y-3">
      {menus.map((m) => (
        <MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </div>
  );
}
