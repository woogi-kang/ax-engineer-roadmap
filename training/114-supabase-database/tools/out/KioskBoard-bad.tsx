"use client";

import { useEffect, useState } from "react";
import type { Menu } from "@/data/menus";
import { pool } from "@/lib/db";

export default function KioskBoard() {
  const [menus, setMenus] = useState<Menu[]>([]);

  useEffect(() => {
    async function load() {
      const { rows } = await pool.query("select id, name, price from menus");
      setMenus(rows);
    }

    load();
  }, []);

  return (
    <ul className="mt-6 space-y-2 text-xl text-amber-900">
      {menus.map((m) => (
        <li key={m.id}>
          {m.name} {m.price}원
        </li>
      ))}
    </ul>
  );
}
