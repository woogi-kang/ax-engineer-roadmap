import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import type { Menu } from "../data/menu";

type MenuListProps = {
  onAdd: () => void;
};

function MenuList({ onAdd }: MenuListProps) {
  const [menus, setMenus] = useState<Menu[]>([]);
  const [keyword, setKeyword] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const shown = menus.filter((m) => m.name.includes(keyword));

  useEffect(() => {
    async function loadMenus() {
      const res = await fetch("/api/menus.json");
      console.log("4. 서버 답이 왔어요:", res.status);
      if (!res.ok) {
        throw new Error(`서버 응답 오류: ${res.status}`);
      }
      const data = await res.json();
      setMenus(data);
    }

    try {
      console.log("1. try 안에서 loadMenus를 불러요");
      loadMenus();
      console.log("2. loadMenus() 부르기가 끝났어요");
    } catch (err) {
      console.error(err);
      setError("메뉴를 불러오지 못했어요");
    } finally {
      console.log("3. finally: loading을 꺼요");
      setLoading(false);
    }
  }, []);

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
      {loading && <p className="mt-6 text-center text-lg text-amber-700">메뉴를 불러오는 중이에요…</p>}
      {error && <p className="mx-auto mt-6 max-w-sm rounded-xl bg-red-50 p-4 text-center font-bold text-red-700">{error}</p>}
      {!loading && !error && shown.length === 0 && <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>}
      {shown.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} onAdd={onAdd} />
      ))}
    </section>
  );
}

export default MenuList;
