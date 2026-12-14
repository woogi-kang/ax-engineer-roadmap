import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  const available = menus.filter((m) => !m.soldOut);

  return (
    <section>
      <p className="mt-6 text-center text-lg font-bold text-amber-900">
        {available.length === 0
          ? "오늘은 모두 품절이에요"
          : `지금 주문할 수 있는 메뉴 ${available.length}개`}
      </p>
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
