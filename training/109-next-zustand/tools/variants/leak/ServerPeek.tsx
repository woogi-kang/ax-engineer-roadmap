"use client";

import { useCartStore } from "@/stores/cart-store";

// 실험: 서버에서 store를 읽고 써 봐요
export default function ServerPeek({ add }: { add: boolean }) {
  if (typeof window === "undefined") {
    if (add) {
      useCartStore.getState().add({ id: 3, name: "모카", price: 5500 });
    }
    const count = useCartStore
      .getState()
      .items.reduce((sum, i) => sum + i.qty, 0);
    console.log(`서버 store에 든 잔: ${count}`);
  }
  return null;
}
