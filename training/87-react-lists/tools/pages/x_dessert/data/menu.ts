export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
  { id: 4, name: "녹차", price: 4800, soldOut: false },
];

export const desserts: Menu[] = [
  { id: 101, name: "치즈케이크", price: 6000, soldOut: false },
  { id: 102, name: "쿠키", price: 3000, soldOut: false },
];
