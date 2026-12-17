"use client";

import { useEffect, useState } from "react";
import type { Menu } from "@/data/menus";
import { adminDb } from "@/lib/firebase/admin";

export default function KioskBoard() {
  const [menus, setMenus] = useState<Menu[]>([]);

  useEffect(() => {
    async function load() {
      const snap = await adminDb.collection("menus").orderBy("id").get();
      setMenus(snap.docs.map((doc) => doc.data() as Menu));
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
