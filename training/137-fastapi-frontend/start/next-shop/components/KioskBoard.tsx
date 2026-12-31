"use client";

import { useEffect, useState } from "react";
import type { Product } from "@/data/products";

export default function KioskBoard() {
  const [products, setProducts] = useState<Product[]>([]);

  useEffect(() => {
    async function load() {
      const res = await fetch("/api/products");
      setProducts(await res.json());
    }

    load();
  }, []);

  return (
    <ul className="mt-6 space-y-2 text-xl text-amber-900">
      {products.map((p) => (
        <li key={p.id}>
          {p.name} {p.price}원
        </li>
      ))}
    </ul>
  );
}
