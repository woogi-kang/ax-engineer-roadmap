import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  return (
    <section>
      {menus.map((m, index) => (
        <MenuCard key={index} name={m.name} price={m.price} />
      ))}
    </section>
  );
}

export default MenuList;
