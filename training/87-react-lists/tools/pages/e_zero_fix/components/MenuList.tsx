import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  const soldOutCount = menus.filter((m) => m.soldOut).length;

  return (
    <section>
      {soldOutCount > 0 && (
        <p className="mt-6 text-center text-lg font-bold text-amber-900">품절 메뉴 {soldOutCount}개</p>
      )}
      {menus.map((m) => (
        <MenuCard
          key={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
        />
      ))}
    </section>
  );
}

export default MenuList;
