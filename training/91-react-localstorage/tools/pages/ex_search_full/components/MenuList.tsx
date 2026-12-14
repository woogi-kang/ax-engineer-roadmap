import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import SearchBox from "./SearchBox";
import { menus } from "../data/menu";

type MenuListProps = {
  onAdd: (id: number) => void;
};

function MenuList({ onAdd }: MenuListProps) {
  const [keyword, setKeyword] = useState(() => localStorage.getItem("keyword") ?? "");
  const shown = menus.filter((m) => m.name.includes(keyword));

  useEffect(() => {
    localStorage.setItem("keyword", keyword);
  }, [keyword]);

  useEffect(() => {
    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";
  }, [keyword]);

  return (
    <section>
      <SearchBox keyword={keyword} onSearch={setKeyword} />
      {shown.length === 0 && <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>}
      {shown.map((m) => (
        <MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} onAdd={onAdd} />
      ))}
    </section>
  );
}

export default MenuList;
