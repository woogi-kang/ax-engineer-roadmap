"use client";

import Link from "next/link";
import { useCartStore } from "./CartStoreProvider";

export default function CartCount() {
  const count = useCartStore((s) => s.items.reduce((sum, i) => sum + i.qty, 0));
  console.log(`CartCount 그려요: ${count}잔`);

  return (
    <Link href="/cart" className="ml-auto">
      장바구니 {count}잔
    </Link>
  );
}
