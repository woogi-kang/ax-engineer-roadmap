import { createStore } from "zustand/vanilla";
import { persist } from "zustand/middleware";

export type CartItem = {
  menuId: number;
  name: string;
  price: number;
  qty: number;
};

export type CartState = {
  items: CartItem[];
};

export type CartActions = {
  add: (menu: { id: number; name: string; price: number }) => void;
  remove: (menuId: number) => void;
  clear: () => void;
};

export type CartStore = CartState & CartActions;

export const createCartStore = () => {
  return createStore<CartStore>()(
    persist(
      (set) => ({
        items: [],
        add: (menu) =>
          set((state) => {
            const found = state.items.find((i) => i.menuId === menu.id);
            if (found) {
              return {
                items: state.items.map((i) =>
                  i.menuId === menu.id ? { ...i, qty: i.qty + 1 } : i,
                ),
              };
            }
            return {
              items: [
                ...state.items,
                { menuId: menu.id, name: menu.name, price: menu.price, qty: 1 },
              ],
            };
          }),
        remove: (menuId) =>
          set((state) => ({
            items: state.items
              .map((i) => (i.menuId === menuId ? { ...i, qty: i.qty - 1 } : i))
              .filter((i) => i.qty > 0),
          })),
        clear: () => set({ items: [] }),
      }),
      { name: "cart", skipHydration: true },
    ),
  );
};
