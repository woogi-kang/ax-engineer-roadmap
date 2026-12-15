import { menus, coffeeMenus } from "../data/menu";
import MenuCard from "./MenuCard";

export default function MenuList() {
  return (
    <section>
      <h2 className="mt-6 text-center text-xl font-bold text-amber-900">전체</h2>
      {menus.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
      <h2 className="mt-6 text-center text-xl font-bold text-amber-900">커피만</h2>
      {coffeeMenus.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
