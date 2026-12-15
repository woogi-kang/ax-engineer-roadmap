import { useState } from "react";
import { menus } from "../data/menu";
import MenuCard from "./MenuCard";

export default function MenuList() {
  const [list, setList] = useState(menus);

  return (
    <section>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
        placeholder="메뉴 찾기"
        onChange={(e) => setList(list.filter((m) => m.name.includes(e.target.value)))}
      />
      {list.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
