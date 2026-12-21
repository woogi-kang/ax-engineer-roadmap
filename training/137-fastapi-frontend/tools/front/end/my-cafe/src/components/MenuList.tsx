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
  const [tryCount, setTryCount] = useState(0);
  const shown = menus.filter((m) => m.name.includes(keyword));

  useEffect(() => {
    async function loadMenus() {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch("/api/menus");
        if (!res.ok) {
          throw new Error(`서버 응답 오류: ${res.status}`);
        }
        const data = await res.json();
        setMenus(data);
      } catch (err) {
        console.error(err);
        setError("메뉴를 불러오지 못했어요");
      } finally {
        setLoading(false);
      }
    }

    loadMenus();
  }, [tryCount]);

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
      {loading && (
        <p className="mt-6 text-center text-lg text-amber-700">
          메뉴를 불러오는 중이에요…
        </p>
      )}
      {error && (
        <div className="mx-auto mt-6 max-w-sm rounded-xl bg-red-50 p-4 text-center font-bold text-red-700">
          <p>{error}</p>
          <button
            className="mt-3 rounded-full bg-red-700 px-5 py-2 text-white"
            onClick={() => setTryCount(tryCount + 1)}
          >
            다시 시도
          </button>
        </div>
      )}
      {!loading && !error && shown.length === 0 && (
        <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>
      )}
      {shown.map((m) => (
        <MenuCard
          key={m.id}
          id={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
          onAdd={onAdd}
        />
      ))}
    </section>
  );
}

export default MenuList;
