"use client";

import { useEffect, useState } from "react";
import type { Menu } from "@/data/menus";

export default function KioskBoard() {
  const [menus, setMenus] = useState<Menu[]>([]);

  useEffect(() => {
    console.log("키:", process.env.NEXT_PUBLIC_FIREBASE_PRIVATE_KEY);
    async function load() {
      const res = await fetch("/api/menus");
      setMenus(await res.json());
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
