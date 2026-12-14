import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

type MenuListProps = {
  onAdd: (id: number) => void;
};

function MenuList({ onAdd }: MenuListProps) {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.name.includes(keyword));

  useEffect(() => {
    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";
  }, [keyword]);

  return (
    <section>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
        placeholder="메뉴 찾기"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      {shown.length === 0 && <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>}
      {shown.map((m) => (
        <MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} onAdd={onAdd} />
      ))}
    </section>
  );
}

export default MenuList;
