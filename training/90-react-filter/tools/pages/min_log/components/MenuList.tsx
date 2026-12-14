import { useState } from "react";
import { menus } from "../data/menu";
import MenuCard from "./MenuCard";

const categories = ["전체", "커피", "차", "디저트"];
const activeBtn = "rounded-full bg-amber-700 px-4 py-1 font-bold text-white";
const idleBtn = "rounded-full bg-amber-200 px-4 py-1 font-bold text-amber-900";

export default function MenuList() {
  const [category, setCategory] = useState("전체");

  const shown = menus.filter((m) => category === "전체" || m.category === category);
  console.log("MenuList를 그려요:", category, shown.length);

  return (
    <section>
      <div className="mt-4 flex justify-center gap-2">
        {categories.map((c) => (
          <button key={c} className={category === c ? activeBtn : idleBtn} onClick={() => setCategory(c)}>
            {c}
          </button>
        ))}
      </div>
      {shown.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
