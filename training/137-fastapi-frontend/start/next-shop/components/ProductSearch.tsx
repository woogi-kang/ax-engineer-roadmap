"use client";

import { useState } from "react";
import type { Product } from "@/data/products";

type ProductSearchProps = {
  products: Product[];
};

export default function ProductSearch({ products }: ProductSearchProps) {
  const [keyword, setKeyword] = useState("");
  const shown = products.filter((p) => p.name.includes(keyword));

  return (
    <div>
      <input
        className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="상품 이름으로 찾기"
      />
      <ul className="mt-4">
        {shown.map((p) => (
          <li
            key={p.id}
            className="border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            {p.name} {p.price}원
          </li>
        ))}
      </ul>
    </div>
  );
}
