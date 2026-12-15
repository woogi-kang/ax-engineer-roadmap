"use client";

import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import type { Menu } from "@/data/menus";

export default function MenuList() {
  const [menus, setMenus] = useState<Menu[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadMenus() {
      try {
        const res = await fetch("http://localhost:8000/api/menus.json");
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
  }, []);

  return (
    <div className="mt-6 space-y-3">
      {loading && <p className="text-xl text-amber-700">메뉴를 불러오는 중이에요…</p>}
      {error && <p className="text-xl font-bold text-red-700">{error}</p>}
      {menus.map((m) => (
        <MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </div>
  );
}
