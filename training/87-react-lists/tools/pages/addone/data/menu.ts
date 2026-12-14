export type Menu = {
  id: number;
  name: string;
  price: number;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500 },
  { id: 2, name: "라떼", price: 5000 },
  { id: 3, name: "모카", price: 5500 },
  { id: 4, name: "녹차", price: 4800 },
];
