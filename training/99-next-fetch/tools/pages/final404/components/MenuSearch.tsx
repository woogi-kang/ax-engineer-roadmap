"use client";

import { useState } from "react";
import type { Menu } from "@/data/menus";

type MenuSearchProps = {
  menus: Menu[];
};

export default function MenuSearch({ menus }: MenuSearchProps) {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.name.includes(keyword));

  return (
    <div>
      <input
        className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="메뉴 이름으로 찾기"
      />
      <ul className="mt-4">
        {shown.map((m) => (
          <li
            key={m.id}
            className="border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            {m.name} {m.price}원
          </li>
        ))}
      </ul>
    </div>
  );
}
