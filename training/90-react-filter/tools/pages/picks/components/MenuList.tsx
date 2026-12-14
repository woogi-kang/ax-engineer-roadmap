import { useState } from "react";
import { menus } from "../data/menu";
import MenuCard from "./MenuCard";

const categories = ["전체", "커피", "차", "디저트"];
const activeBtn = "rounded-full bg-amber-700 px-4 py-1 font-bold text-white";
const idleBtn = "rounded-full bg-amber-200 px-4 py-1 font-bold text-amber-900";

export default function MenuList() {
  const [keyword, setKeyword] = useState("");
  const [category, setCategory] = useState("전체");
  const [hideSold, setHideSold] = useState(false);

  const shown = menus.filter((m) => {
    const matchName = m.name.includes(keyword.trim());
    const matchCategory = category === "전체" || m.category === category;
    const matchSold = !hideSold || !m.soldOut;
    return matchName && matchCategory && matchSold;
  });
  const picks = menus.filter((m) => !m.soldOut && m.price <= 4500);

  return (
    <section>
      <p className="mx-auto mt-4 max-w-sm rounded-xl bg-amber-100 px-4 py-2 text-center font-bold text-amber-900">
        오늘의 추천: {picks.map((m) => m.name).join(", ")}
      </p>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
        placeholder="메뉴 찾기"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      <div className="mt-4 flex justify-center gap-2">
        {categories.map((c) => (
          <button key={c} className={category === c ? activeBtn : idleBtn} onClick={() => setCategory(c)}>
            {c}
          </button>
        ))}
      </div>
      <label className="mt-4 flex items-center justify-center gap-2 text-amber-900">
        <input type="checkbox" checked={hideSold} onChange={(e) => setHideSold(e.target.checked)} />
        품절 빼기
      </label>
      <p className="mt-4 text-center text-amber-700">{shown.length}개</p>
      {shown.length === 0 && <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>}
      {shown.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
