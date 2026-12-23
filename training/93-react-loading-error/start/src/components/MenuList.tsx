import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import SearchBox from "./SearchBox";
import type { Menu } from "../data/menu";

const categories = ["전체", "커피", "차", "디저트"];
const activeBtn = "rounded-full bg-amber-700 px-4 py-1 font-bold text-white";
const idleBtn = "rounded-full bg-amber-200 px-4 py-1 font-bold text-amber-900";

type MenuListProps = {
  onAdd: (menu: Menu) => void;
};

function MenuList({ onAdd }: MenuListProps) {
  const [menus, setMenus] = useState<Menu[]>([]);
  const [keyword, setKeyword] = useState("");
  const [category, setCategory] = useState("전체");
  const [hideSold, setHideSold] = useState(false);
  const [maxPrice, setMaxPrice] = useState(10000);

  const shown = menus.filter((m) => {
    const matchName = m.name.includes(keyword.trim());
    const matchCategory = category === "전체" || m.category === category;
    const matchSold = !hideSold || !m.soldOut;
    const matchPrice = m.price <= maxPrice;
    return matchName && matchCategory && matchSold && matchPrice;
  });
  const picks = menus.filter((m) => !m.soldOut && m.price <= 4500);

  function reset() {
    setKeyword("");
    setCategory("전체");
    setHideSold(false);
    setMaxPrice(10000);
  }

  useEffect(() => {
    async function loadMenus() {
      const res = await fetch("/api/menus.json", { cache: "no-cache" });
      const data = await res.json();
      setMenus(data);
    }

    loadMenus();
  }, []);

  useEffect(() => {
    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";
  }, [keyword]);

  return (
    <section>
      <p className="mx-auto mt-4 max-w-sm rounded-xl bg-amber-100 px-4 py-2 text-center font-bold text-amber-900">
        오늘의 추천: {picks.map((m) => m.name).join(", ")}
      </p>
      <SearchBox keyword={keyword} onSearch={setKeyword} />
      <div className="mt-4 flex justify-center gap-2">
        {categories.map((c) => (
          <button
            key={c}
            className={category === c ? activeBtn : idleBtn}
            onClick={() => setCategory(c)}
          >
            {c}
          </button>
        ))}
      </div>
      <div className="mt-3 flex justify-center gap-2">
        <button
          className={maxPrice === 10000 ? activeBtn : idleBtn}
          onClick={() => setMaxPrice(10000)}
        >
          전체 가격
        </button>
        <button
          className={maxPrice === 5000 ? activeBtn : idleBtn}
          onClick={() => setMaxPrice(5000)}
        >
          5000원 이하
        </button>
      </div>
      <label className="mt-4 flex items-center justify-center gap-2 text-amber-900">
        <input
          type="checkbox"
          checked={hideSold}
          onChange={(e) => setHideSold(e.target.checked)}
        />
        품절 빼기
      </label>
      <p className="mt-4 text-center text-amber-700">{shown.length}개</p>
      <button
        className="mx-auto mt-4 block rounded-lg border border-amber-300 px-4 py-1 text-amber-900"
        onClick={reset}
      >
        조건 지우기
      </button>
      {shown.length === 0 && (
        <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>
      )}
      {shown.map((m) => (
        <MenuCard
          key={m.id}
          id={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
          onAdd={() => onAdd(m)}
        />
      ))}
    </section>
  );
}

export default MenuList;
