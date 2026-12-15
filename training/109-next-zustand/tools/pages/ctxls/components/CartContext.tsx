"use client";

import { createContext, useContext, useState } from "react";

type CartItem = { menuId: number; name: string; price: number; qty: number };

type CartContextValue = {
  items: CartItem[];
  add: (menu: { id: number; name: string; price: number }) => void;
  remove: (menuId: number) => void;
};

const CartContext = createContext<CartContextValue | undefined>(undefined);

export function CartProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<CartItem[]>(() => {
    if (typeof window === "undefined") {
      return [];
    }
    const saved = localStorage.getItem("cart");
    return saved ? JSON.parse(saved) : [];
  });

  function add(menu: { id: number; name: string; price: number }) {
    setItems((prev) => {
      const found = prev.find((i) => i.menuId === menu.id);
      if (found) {
        return prev.map((i) =>
          i.menuId === menu.id ? { ...i, qty: i.qty + 1 } : i,
        );
      }
      return [
        ...prev,
        { menuId: menu.id, name: menu.name, price: menu.price, qty: 1 },
      ];
    });
  }

  function remove(menuId: number) {
    setItems((prev) =>
      prev
        .map((i) => (i.menuId === menuId ? { ...i, qty: i.qty - 1 } : i))
        .filter((i) => i.qty > 0),
    );
  }

  return (
    <CartContext.Provider value={{ items, add, remove }}>
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const cart = useContext(CartContext);
  if (!cart) {
    throw new Error("useCart는 CartProvider 안에서만 쓸 수 있어요");
  }
  return cart;
}
