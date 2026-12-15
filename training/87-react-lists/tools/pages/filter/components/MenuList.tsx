import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  return (
    <section>
      {menus
        .filter((m) => !m.soldOut)
        .map((m) => (
          <MenuCard key={m.id} name={m.name} price={m.price} />
        ))}
    </section>
  );
}

export default MenuList;
