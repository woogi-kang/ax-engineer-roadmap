import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  return (
    <section>
      {menus.map((m) => {
        <MenuCard
          key={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
        />
      })}
    </section>
  );
}

export default MenuList;
