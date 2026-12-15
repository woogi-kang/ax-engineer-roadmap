import { useState } from "react";
import { menus } from "../data/menu";
import MenuCard from "./MenuCard";

export default function MenuList() {
  const [keyword, setKeyword] = useState("");
  const [shown, setShown] = useState(menus);

  function handleSearch(text: string) {
    setKeyword(text);
    setShown(menus.filter((m) => m.name.includes(keyword)));
  }


  return (
    <section>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
        placeholder="메뉴 찾기"
        value={keyword}
        onChange={(e) => handleSearch(e.target.value)}
      />
      {shown.length === 0 && <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>}
      {shown.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
